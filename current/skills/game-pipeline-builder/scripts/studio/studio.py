#!/usr/bin/env python3
"""Local game studio records, project checks and recovery. Python 3.10+."""

import argparse
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import re
import shutil
import socket
import sys
import zipfile

import studio_archive
from studio_files import (CHUNK, StudioError, contained, file_identity, fingerprint,
                          identifier, json_bytes, linked, load_object, object_digest,
                          plain, relpath, select_files, strict_json, write_new, writer)


METHODS = ("source", "headless", "rendered", "package", "device", "human", "restore")
OUTCOMES = ("pass", "fail", "blocked")
SEVERITIES = ("blocker", "high", "normal", "low")
HEX = re.compile(r"[a-f0-9]{64}")


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def root_path(value):
    root = Path(value).resolve(strict=True)
    if not root.is_dir():
        raise StudioError("Select an existing project directory")
    return root


def path_list(values, label, *, empty=False):
    if not isinstance(values, list) or (not values and not empty):
        raise StudioError(f"{label} must be a {'list' if empty else 'nonempty list'} of project paths")
    paths = [relpath(value) for value in values]
    if len(set(paths)) != len(paths):
        raise StudioError(f"Duplicate path in {label}")
    return paths


def records_by_id(records, label):
    if not isinstance(records, list):
        raise StudioError(f"{label} must be a list of records")
    result = {}
    for row in records:
        if not isinstance(row, dict):
            raise StudioError(f"Expected an object in {label}")
        key = identifier(row.get("id"), label)
        if key in result:
            raise StudioError(f"Duplicate {label}: {key}")
        result[key] = row
    return result


def project_config(root):
    config = load_object(contained(root, ".studio/project.json"))
    if type(config.get("schema_version")) is not int or config["schema_version"] != 1:
        raise StudioError("Unsupported studio project format")
    identifier(config.get("id"), "project ID")
    plain(config.get("title"), "project title")
    path_list(config.get("recovery"), "recovery")
    path_list(config.get("asset_roots", []), "asset_roots", empty=True)
    checks = records_by_id(config.get("checks"), "check ID")
    milestones = records_by_id(config.get("milestones"), "milestone ID")
    if not checks or not milestones:
        raise StudioError("Declare at least one check and one milestone")
    for row in checks.values():
        plain(row.get("expect"), "expected result")
        for name in path_list(row.get("inputs"), "check inputs"):
            if name.split("/")[0].casefold() == ".studio" and name not in {".studio/brief.md", ".studio/assets.json"}:
                raise StudioError("A check may bind the Studio brief or asset register, not generated records")
        if row.get("method") not in METHODS:
            raise StudioError(f"Unknown check method for {row['id']}")
    for row in milestones.values():
        plain(row.get("title"), "milestone title")
        needs = row.get("checks")
        if (not isinstance(needs, list) or not needs or not all(isinstance(n, str) and n in checks for n in needs)
                or len(set(needs)) != len(needs)):
            raise StudioError(f"Milestone {row['id']} must name distinct existing checks")
        if type(row.get("asset_review", False)) is not bool:
            raise StudioError("asset_review must be a boolean")
    return config


def init(root, options):
    project_id = identifier(options.id, "project ID")
    title = plain(options.title, "project title")
    include = path_list(options.include, "recovery")
    assets = path_list(options.asset_root, "asset_roots", empty=True)
    if not select_files(root, include):
        raise StudioError("The selected recovery scope is empty")
    if assets:
        select_files(root, assets)
    config = {"schema_version": 1, "id": project_id, "title": title, "recovery": include,
              "asset_roots": assets, "checks": [
                  {"id": "core-loop", "method": "headless", "inputs": include,
                   "expect": "Exercise the actual win, loss or retry behavior defined in the brief."},
                  {"id": "first-session", "method": "human", "inputs": include,
                   "expect": "Observe a fresh player attempt the first objective without explaining the solution."}],
              "milestones": [{"id": "prototype", "title": "Playable proof", "checks": ["core-loop"]},
                             {"id": "slice", "title": "Vertical slice", "checks": ["core-loop", "first-session"],
                              "asset_review": bool(assets)}]}
    state = contained(root, ".studio")
    state.mkdir(mode=0o700)
    write_new(state / "brief.md", (f"# {title}\n\nDescribe the player promise, the repeatable loop, "
                                  "the first objective, target controls and what would make this slice worth continuing.\n").encode("utf-8"))
    write_new(state / "assets.json", json_bytes({"schema_version": 1, "assets": []}))
    write_new(state / "project.json", json_bytes(config))
    return {"ok": True, "project": project_id, "added": str(state)}


def stamp(root, config, check, cache=None):
    names = select_files(root, check["inputs"], state=True)
    if not names:
        raise StudioError("No files matched the check inputs")
    cache = {} if cache is None else cache
    for name in names:
        if name not in cache:
            cache[name] = file_identity(contained(root, name))
    core = {"schema_version": 1, "project": config["id"], "check": check,
            "inputs": {name: cache[name] for name in names}}
    return {"ok": True, **core, "revision": object_digest(core)}


def previous_receipts(root, check_id):
    folder = contained(root, f".studio/receipts/{check_id}")
    if not folder.exists():
        return []
    paths = sorted(folder.glob("*.json"))
    if any(path.name != f"{number:06}.json" for number, path in enumerate(paths, 1)):
        raise StudioError(f"Receipt sequence is incomplete or invalid for {check_id}")
    return paths


def evidence_copy(root, origin, *, expected=None):
    source = Path(origin)
    with source.open("rb") as stream:
        data = stream.read(64 * CHUNK + 1)
    if len(data) > 64 * CHUNK:
        raise StudioError(f"Evidence attachment exceeds 64 MiB: {source.name}")
    if expected is not None:
        report = strict_json(data.decode("utf-8-sig"))
        if not isinstance(report, dict) or report.get("ok") is not expected["ok"]:
            raise StudioError("Machine report ok and recorded outcome must agree")
        if report.get("studio_revision") != expected["studio_revision"]:
            raise StudioError("Machine report belongs to a different Studio input stamp")
    digest = hashlib.sha256(data).hexdigest()
    folder = contained(root, ".studio/evidence")
    folder.mkdir(exist_ok=True)
    target = contained(root, f".studio/evidence/{digest}")
    if target.exists():
        if file_identity(target, require_hydrated=False) != {"bytes": len(data), "sha256": digest}:
            raise StudioError("Existing evidence bytes differ from their address")
    else:
        write_new(target, data)
    return {"name": source.name, "bytes": len(data), "sha256": digest}


def verify_receipt(root, file, config, check):
    record = load_object(file)
    seal = record.pop("receipt_sha256", None)
    if (seal != object_digest(record) or record.get("check_id") != check["id"]
            or record.get("project") != config["id"] or record.get("outcome") not in OUTCOMES
            or not isinstance(record.get("evidence"), list) or not record["evidence"]):
        raise StudioError("Receipt identity or schema is invalid")
    for evidence in record["evidence"]:
        if not isinstance(evidence, dict) or not HEX.fullmatch(str(evidence.get("sha256", ""))):
            raise StudioError("Invalid evidence identity")
        identity = {"bytes": evidence.get("bytes"), "sha256": evidence["sha256"]}
        actual = file_identity(contained(root, ".studio/evidence/" + evidence["sha256"]), require_hydrated=False)
        if actual != identity:
            raise StudioError("Recorded evidence bytes changed")
    return {**record, "receipt_sha256": seal}


def record_check(root, config, check, options):
    supplied = load_object(Path(options.stamp))
    state = contained(root, ".studio")
    with writer(state):
        if stamp(root, config, check) != supplied:
            raise StudioError("Inputs or check expectations changed after the supplied stamp")
        choices = [options.report, *options.attach]
        if len(choices) > 10 or any(linked(Path(item)) or not Path(item).is_file() for item in choices):
            raise StudioError("Provide 1–10 ordinary evidence files")
        automated = check["method"] in {"headless", "package", "restore"}
        expected = {"ok": options.outcome == "pass", "studio_revision": supplied["revision"]} if automated else None
        evidence = [evidence_copy(root, options.report, expected=expected)]
        evidence.extend(evidence_copy(root, item) for item in options.attach)
        if stamp(root, config, check) != supplied:
            raise StudioError("Inputs changed while the receipt was being recorded")
        path = contained(root, f".studio/receipts/{check['id']}")
        path.mkdir(parents=True, exist_ok=True)
        paths = previous_receipts(root, check["id"])
        index = int(paths[-1].stem) + 1 if paths else 1
        if index > 999999:
            raise StudioError("Receipt sequence exceeded its supported range")
        record = {"schema_version": 1, "project": config["id"], "check_id": check["id"], "sequence": index,
                  "revision": supplied["revision"], "inputs": supplied["inputs"],
                  "outcome": options.outcome, "method": check["method"],
                  "recorded_at": now(), "host": socket.gethostname(), "reviewer": plain(options.reviewer, "reviewer"),
                  "summary": plain(options.summary, "summary"), "evidence": evidence}
        record["receipt_sha256"] = object_digest(record)
        dest = path / f"{index:06}.json"
        write_new(dest, json_bytes(record))
    return {"ok": True, "receipt": dest.relative_to(root).as_posix(), **record}


def asset_records(root):
    register = load_object(contained(root, ".studio/assets.json"))
    if register.get("schema_version") != 1:
        raise StudioError("Unsupported asset register format")
    return records_by_id(register.get("assets"), "asset ID")


def asset_identity(root, row):
    for field in ("author", "origin", "license", "recipe"):
        plain(row.get(field), field)
    masters = path_list(row.get("masters"), "masters", empty=True)
    if not masters:
        plain(row.get("master_exception"), "master exception")
    outputs = path_list(row.get("runtime"), "runtime")
    names = [*masters, *outputs, relpath(row.get("license_evidence"))]
    files = fingerprint(root, names)
    return {"asset_sha256": object_digest(row), "files": files}


def review_asset(root, config, options):
    key = identifier(options.asset, "asset ID")
    with writer(contained(root, ".studio")):
        row = asset_records(root).get(key)
        if row is None:
            raise StudioError(f"Unknown asset: {key}")
        identity = asset_identity(root, row)
        decision = {"schema_version": 1, "project": config["id"], "asset": key, **identity,
                    "reviewer": plain(options.reviewer, "asset reviewer"), "basis": plain(options.basis, "rights review basis"),
                    "recorded_at": now()}
        folder = contained(root, f".studio/asset-reviews/{key}")
        folder.mkdir(parents=True, exist_ok=True)
        index = len(list(folder.glob("*.json"))) + 1
        if index > 999999:
            raise StudioError("Asset review sequence exceeded its supported range")
        decision["review_sha256"] = object_digest(decision)
        dest = folder / f"{index:06}.json"
        write_new(dest, json_bytes(decision))
    return {"ok": True, "review_record": dest.relative_to(root).as_posix(), **decision}


def assets_status(root, config):
    rows = asset_records(root)
    roots = config.get("asset_roots", [])
    coverage = set(select_files(root, roots)) if roots else set()
    coverage = {name for name in coverage if not name.endswith((".import", ".uid", "/.gitignore", "/.gdignore"))}
    used = set()
    problems = []
    for key, row in rows.items():
        try:
            outputs = path_list(row.get("runtime"), "runtime")
            if used.intersection(outputs):
                raise StudioError("Runtime path has multiple asset owners")
            used.update(outputs)
            identity = asset_identity(root, row)
            reviews = sorted(contained(root, f".studio/asset-reviews/{key}").glob("*.json"))
            if not reviews:
                raise StudioError("Asset rights review is pending")
            decision = load_object(reviews[-1])
            seal = decision.pop("review_sha256", None)
            if seal != object_digest(decision) or decision.get("project") != config["id"] or decision.get("asset") != key:
                raise StudioError("Asset review identity is invalid")
            if any(decision.get(field) != value for field, value in identity.items()):
                raise StudioError("Asset, master or license evidence changed since review")
        except (StudioError, OSError) as error:
            problems.append({"asset": key, "issue": str(error)})
    unregistered = sorted(coverage - used)
    return {"ok": not problems and not unregistered, "registered": len(rows),
            "covered_runtime_files": len(coverage), "unregistered": unregistered, "problems": problems}


def add_feedback(root, options):
    source = load_object(Path(options.input))
    key = identifier(source.get("id"), "feedback ID")
    if source.get("severity") not in SEVERITIES:
        raise StudioError("Use severity blocker, high, normal or low")
    build = source.get("build_sha256", "")
    if not isinstance(build, str) or not HEX.fullmatch(build):
        raise StudioError("Feedback needs the exact build SHA-256")
    record = {field: plain(source.get(field), field) for field in ("platform", "input_method", "expected", "observed", "reproduction")}
    if type(source.get("assisted")) is not bool:
        raise StudioError("Record whether this observation was assisted")
    record.update(schema_version=1, id=key, build_sha256=build, severity=source["severity"],
                  assisted=source["assisted"], recorded_at=now())
    with writer(contained(root, ".studio")):
        folder = contained(root, ".studio/feedback")
        folder.mkdir(exist_ok=True)
        write_new(contained(root, f".studio/feedback/{key}.json"), json_bytes(record))
    return {"ok": True, "feedback": f".studio/feedback/{key}.json", **record}


def status(root, config):
    checks = {}
    cache = {}
    for check in config["checks"]:
        key = check["id"]
        item = {"method": check["method"], "state": "pending", "attempts": 0}
        checks[key] = item
        try:
            paths = previous_receipts(root, key)
            item["attempts"] = len(paths)
        except (StudioError, OSError) as error:
            item.update(state="invalid", reason=str(error))
            continue
        try:
            current = stamp(root, config, check, cache)
            item["revision"] = current["revision"]
        except (StudioError, OSError) as error:
            item.update(state="stale" if paths else "pending", reason=str(error))
            continue
        if paths:
            try:
                latest = verify_receipt(root, paths[-1], config, check)
                item["latest"] = {k: latest[k] for k in ("outcome", "summary", "reviewer", "recorded_at", "receipt_sha256")}
                item["receipt"] = paths[-1].relative_to(root).as_posix()
                item["state"] = latest["outcome"] if latest["revision"] == current["revision"] else "stale"
                if item["state"] == "stale":
                    old, new = latest["inputs"], current["inputs"]
                    item["changed_paths"] = [name for name in sorted(set(old) | set(new)) if old.get(name) != new.get(name)]
            except (StudioError, OSError, KeyError) as error:
                item.update(state="invalid", reason=str(error))
    assets = assets_status(root, config)
    milestones = {}
    for row in config["milestones"]:
        pending = [check for check in row["checks"] if checks[check]["state"] != "pass"]
        if row.get("asset_review") and not assets["ok"]:
            pending.append("asset register")
        milestones[row["id"]] = {"title": row["title"], "ready": not pending, "pending": pending}
    feedback = [load_object(path) for path in sorted(contained(root, ".studio/feedback").glob("*.json"))]
    feedback.sort(key=lambda item: (SEVERITIES.index(item["severity"]), item["recorded_at"], item["id"]))
    return {"ok": True, "project": config["id"], "title": config["title"], "checks": checks,
            "milestones": milestones, "assets": assets, "feedback": feedback}


def markdown(report):
    def cell(value):
        return str(value).replace("\n", " ").replace("|", "\\|").replace("<", "&lt;")
    rows = [f"# {cell(report['title'])}", "", "| Milestone | State | Pending |", "|---|---|---|"]
    for row in report["milestones"].values():
        rows.append(f"| {cell(row['title'])} | {'Ready' if row['ready'] else 'Pending'} | {cell(', '.join(row['pending']))} |")
    rows.extend(("", "| Check | Method | State | Attempts |", "|---|---|---|---|"))
    for key, row in report["checks"].items():
        rows.append(f"| {key} | {row['method']} | {row['state']} | {row['attempts']} |")
    rows.extend(("", f"Registered assets: {report['assets']['registered']}",
                 f"Unregistered runtime files: {len(report['assets']['unregistered'])}", ""))
    for entry in report["feedback"]:
        rows.append(f"- {cell(entry['id'])} ({cell(entry['severity'])}) — {cell(entry['observed'])}")
    return "\n".join(rows) + "\n"


def doctor(options):
    names = ("python3", "git", "git-lfs", "blender", "godot", "godot4", "ffmpeg", "ffprobe", "node", "chromium", "klad", "hermes")
    paths = {name: shutil.which(name) for name in names}
    for name in ("hermes", "klad"):
        candidate = Path.home() / ".local/bin" / name
        if paths[name] is None and candidate.is_file():
            paths[name] = str(candidate)
    result = {"ok": True, "host": socket.gethostname(), "paths": paths, "python_version": sys.version.split()[0]}
    if options.godot_config:
        config = load_object(Path(options.godot_config))
        environment = config.get("environment", {})
        engine = Path(plain(environment.get("GODOT_EXE"), "configured Godot path"))
        guard = Path(plain(environment.get("GODOT_SKILLS_GUARD"), "configured guard"))
        lock = Path(plain(environment.get("GODOT_SKILLS_LOCK"), "configured lock"))
        actual = file_identity(engine) if engine.is_file() else None
        result["godot"] = {"path": str(engine), "host_matches": config.get("host") == socket.gethostname(),
                           "engine_hash_matches": bool(actual and actual["sha256"] == environment.get("GODOT_SKILLS_ENGINE_SHA256")),
                           "guard_present": guard.is_file(), "shared_lock_present": lock.is_file(),
                           "guard_suspended": (guard.parent / "LOCAL_EXECUTION_SUSPENDED").is_file()}
    return result


def parser():
    app = argparse.ArgumentParser(description=__doc__)
    sub = app.add_subparsers(dest="command", required=True)
    env = sub.add_parser("doctor", help="Locate executables and inspect an optional Godot pin")
    env.add_argument("--godot-config")
    for name in ("init", "status", "gate", "stamp", "record", "assets", "review-asset", "feedback", "snapshot"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--project", default=".")
        if name == "init":
            cmd.add_argument("--id", required=True)
            cmd.add_argument("--title", required=True)
            cmd.add_argument("--include", action="append", required=True)
            cmd.add_argument("--asset-root", action="append", default=[])
        if name == "status":
            cmd.add_argument("--format", choices=("json", "markdown"), default="json")
        if name == "gate":
            cmd.add_argument("--milestone", required=True)
        if name in {"stamp", "record"}:
            cmd.add_argument("--check", required=True)
        if name == "record":
            for argument in ("stamp", "report", "reviewer", "summary"):
                cmd.add_argument("--" + argument, required=True)
            cmd.add_argument("--outcome", required=True, choices=OUTCOMES)
            cmd.add_argument("--attach", action="append", default=[])
        if name == "feedback":
            cmd.add_argument("--input", required=True)
        if name == "review-asset":
            for argument in ("asset", "reviewer", "basis"):
                cmd.add_argument("--" + argument, required=True)
        if name == "snapshot":
            cmd.add_argument("--out", required=True)
    for name in ("verify", "restore"):
        cmd = sub.add_parser(name)
        cmd.add_argument("--archive", required=True)
        cmd.add_argument("--sha256")
        if name == "restore":
            cmd.add_argument("--out", required=True)
    return app


def run(options):
    command = options.command
    if command == "doctor":
        return doctor(options)
    if command in {"verify", "restore"}:
        return studio_archive.verify(options.archive, restore_to=getattr(options, "out", None), expected_sha256=options.sha256)
    root = root_path(options.project)
    if command == "init":
        return init(root, options)
    config = project_config(root)
    if command in {"stamp", "record"}:
        check = records_by_id(config["checks"], "check ID").get(options.check)
        if check is None:
            raise StudioError(f"Unknown check: {options.check}")
        return stamp(root, config, check) if command == "stamp" else record_check(root, config, check, options)
    if command == "assets":
        return assets_status(root, config)
    if command == "review-asset":
        return review_asset(root, config, options)
    if command == "feedback":
        return add_feedback(root, options)
    if command == "snapshot":
        with writer(contained(root, ".studio")):
            return studio_archive.snapshot(root, config, options.out)
    report = status(root, config)
    if command == "gate":
        row = report["milestones"].get(options.milestone)
        if row is None:
            raise StudioError(f"Unknown milestone: {options.milestone}")
        return {"ok": row["ready"], "milestone": options.milestone, **row, "checks": report["checks"]}
    return report


def main():
    options = parser().parse_args()
    try:
        report = run(options)
    except (StudioError, ValueError, OSError, zipfile.BadZipFile, KeyError, TypeError) as error:
        report = {"ok": False, "error": str(error)}
    if options.command == "status" and options.format == "markdown" and report["ok"]:
        print(markdown(report), end="")
    else:
        sys.stdout.buffer.write(json_bytes(report))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
