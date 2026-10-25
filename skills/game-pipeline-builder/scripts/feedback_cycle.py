"""Bounded project feedback ledger. Records evidence identity, not gameplay truth.

No engine/model/network execution, skill installation, or publication. Each fix
is a new attempt; a lesson is a proposal supported by an unchanged verification.
Use --help and the continuous-feedback reference for the JSON contracts.
"""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import stat


def require(ok, message):
    if not ok:
        raise ValueError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def decode_json(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "Duplicate JSON key: " + key)
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique)


def read_json(path):
    return decode_json(Path(path).read_text(encoding="utf-8"))


def text(value, label):
    require(isinstance(value, str) and value.strip() and len(value) <= 10000,
            label + " must be nonempty text")
    return value


def identity(value):
    require(isinstance(value, str) and re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,79}", value), "Invalid ID")
    return value


def linked(path):
    if path.is_symlink():
        return True
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    return getattr(info, "st_reparse_tag", None) == getattr(stat, "IO_REPARSE_TAG_MOUNT_POINT", -1)


def plain(path, project):
    path = Path(path).absolute()
    require(".." not in path.parts and path.is_relative_to(project), "Path outside project")
    for item in (path, *path.parents):
        require(not linked(item), "Linked path refused")
        if item == project:
            break
    return path


def snapshots(names, project):
    require(isinstance(names, list) and 0 < len(names) <= 200, "Provide 1..200 evidence/candidate paths")
    result = {}
    for name in names:
        require(isinstance(name, str) and not Path(name).is_absolute() and "\\" not in name,
                "Paths must be project-relative with forward slashes")
        require(name not in result, "Duplicate file path")
        path = plain(project / name, project)
        require(path.is_file() and path.stat().st_size <= 64 * 1024 * 1024, "Missing or oversize file: " + name)
        raw = path.read_bytes()
        result[name] = {"sha256": digest(raw), "bytes": len(raw)}
    return result


def unchanged(snapshot, project):
    try:
        return snapshots(list(snapshot), project) == snapshot
    except (ValueError, OSError):
        return False


@contextmanager
def locked(root):
    lock = root / ".writer.lock"
    with lock.open("x", encoding="utf-8") as handle:
        handle.write(str(os.getpid()))
    try:
        yield
    finally:
        lock.unlink()


def load(root):
    require(root.is_dir(), "Feedback root missing")
    for item in (root / "config.json", root, *root.parents):
        require(not linked(item), "Linked ledger/config path refused")
    config = read_json(root / "config.json")
    require(config.get("schema") == 1, "Unsupported schema")
    project = Path(config["project_root"])
    require(project.is_absolute() and project.is_dir(), "Recorded project root missing or not absolute")
    require(type(config.get("attempt_limit")) is int and 1 <= config["attempt_limit"] <= 20, "Invalid configured budget")
    plain(root, project)
    plain(root / "config.json", project)
    plain(root / "events.jsonl", project)
    require(all((root / name).stat().st_nlink == 1 for name in ("config.json", "events.jsonl")),
            "Hardlinked ledger/config refused")
    events, previous = [], digest(canonical(config).encode())
    for line in (root / "events.jsonl").read_text(encoding="utf-8").splitlines():
        require(line.strip(), "Partial or blank ledger line; preserve before recovery")
        entry = decode_json(line)
        check = dict(entry)
        claimed = check.pop("sha256", None)
        require(entry.get("previous") == previous and entry.get("sequence") == len(events) + 1,
                "Broken ledger chain")
        require(digest(canonical(check).encode()) == claimed, "Ledger hash mismatch")
        previous = claimed
        events.append(entry)
    return config, project, events


def append(root, events, kind, data):
    entry = {"sequence": len(events) + 1, "previous": events[-1]["sha256"] if events else digest(canonical(read_json(root / "config.json")).encode()),
             "time_utc": datetime.now(timezone.utc).isoformat(), "kind": kind, "data": data}
    entry["sha256"] = digest(canonical(entry).encode())
    with (root / "events.jsonl").open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(canonical(entry) + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    return entry


def find(events, kind, key, value):
    matches = [e["data"] for e in events if e["kind"] == kind and e["data"].get(key) == value]
    require(len(matches) == 1, "Expected one recorded " + kind + ": " + str(value))
    return matches[0]


def fresh_verification(verification, attempt, project, case=None):
    return (unchanged(attempt["candidate"], project) and
            unchanged(attempt["evidence"], project) and
            (case is None or unchanged(case["evidence"], project)) and
            all(unchanged(c["evidence"], project) for c in verification["checks"]))


def record(root, command, data):
    config, project, events = load(root)
    require(isinstance(data, dict), "Input must be an object")
    if command == "observe":
        identity(data.get("case_id"))
        require(not any(e["kind"] == "observe" and e["data"]["case_id"] == data["case_id"] for e in events),
                "Case already exists; do not rewrite the baseline")
        for key in ("expected", "observed", "reproduction"):
            text(data.get(key), key)
        require(data.get("category") in ("game", "input", "fixture", "platform", "runner", "presentation", "marketing"),
                "Classify the observed failure")
        require(isinstance(data.get("scope"), dict) and data["scope"], "Provide concrete scope")
        require(all(isinstance(k, str) and isinstance(v, str) and v.strip() for k, v in data["scope"].items()),
                "Scope fields must be nonempty text")
        gates = data.get("required_gates")
        require(isinstance(gates, list) and gates and len(gates) == len(set(gates)), "Unique required gates needed")
        for gate in gates:
            identity(gate)
        output = {k: data[k] for k in ("case_id", "expected", "observed", "reproduction", "category", "scope", "required_gates")}
        output["evidence"] = snapshots(data.get("evidence"), project)
    elif command == "attempt":
        case = find(events, "observe", "case_id", data.get("case_id"))
        identity(data.get("attempt_id"))
        require(not any(e["kind"] == "attempt" and e["data"]["attempt_id"] == data["attempt_id"] for e in events), "Attempt ID exists")
        attempts = [e["data"] for e in events if e["kind"] == "attempt" and e["data"]["case_id"] == case["case_id"]]
        require(len(attempts) < config["attempt_limit"], "Attempt budget exhausted; checkpoint and return control")
        text(data.get("hypothesis"), "hypothesis")
        if "condition" in data:
            text(data["condition"], "condition")
        require(data.get("outcome") in ("passed", "failed", "blocked"), "Invalid attempt outcome")
        candidate = snapshots(data.get("candidate"), project)
        signature = digest(canonical([data["hypothesis"].strip().casefold(), candidate, data.get("condition", "")]).encode())
        require(not any(a["signature"] == signature for a in attempts), "Identical retry refused; change diagnosis, source, or observed condition")
        output = {k: data[k] for k in ("case_id", "attempt_id", "hypothesis", "outcome")}
        if "condition" in data:
            output["condition"] = data["condition"]
        output.update(candidate=candidate, evidence=snapshots(data.get("evidence"), project), signature=signature)
    elif command == "verify":
        attempt = find(events, "attempt", "attempt_id", data.get("attempt_id"))
        case = find(events, "observe", "case_id", attempt["case_id"])
        require(attempt["outcome"] == "passed", "A failed/blocked attempt cannot be accepted")
        require(not any(e["kind"] == "verify" and e["data"]["attempt_id"] == data["attempt_id"] for e in events), "Verification already exists")
        require(data.get("scope") == case["scope"], "Verification scope must match frozen case")
        require(unchanged(case["evidence"], project), "Preserved failure evidence drifted")
        require(unchanged(attempt["candidate"], project) and unchanged(attempt["evidence"], project), "Candidate or attempt evidence drifted")
        checks = data.get("checks")
        require(isinstance(checks, list) and checks, "Checks required")
        names = [c.get("gate") for c in checks]
        require(len(names) == len(set(names)) and set(case["required_gates"]) <= set(names), "Required acceptance/regression gate missing")
        checked = []
        for check in checks:
            identity(check.get("gate"))
            require(check.get("passed") is True, "All submitted acceptance gates must pass")
            checked.append({"gate": check["gate"], "passed": True, "evidence": snapshots(check.get("evidence"), project)})
        output = {"case_id": case["case_id"], "attempt_id": attempt["attempt_id"], "scope": case["scope"], "checks": checked}
    else:
        require(command == "lesson", "Unknown command")
        identity(data.get("lesson_id"))
        require(not any(e["kind"] == "lesson" and e["data"]["lesson_id"] == data["lesson_id"] for e in events), "Lesson ID exists")
        attempt = find(events, "attempt", "attempt_id", data.get("attempt_id"))
        verification = find(events, "verify", "attempt_id", attempt["attempt_id"])
        case = find(events, "observe", "case_id", attempt["case_id"])
        require(fresh_verification(verification, attempt, project, case), "Verification stale; a lesson cannot use changed evidence")
        require(data.get("scope") == verification["scope"], "Do not generalize beyond the verified scope")
        for key in ("statement", "applies_when", "exceptions", "regression_case", "target_skill"):
            text(data.get(key), key)
        output = {k: data[k] for k in ("lesson_id", "attempt_id", "scope", "statement", "applies_when", "exceptions", "regression_case", "target_skill")}
        output["status"] = "proposal-only; review and behavioral replay required for changed skill"
    entry = append(root, events, command, output)
    return {"recorded": command, "sequence": entry["sequence"], "sha256": entry["sha256"]}


def status(root):
    config, project, events = load(root)
    cases = []
    for event in events:
        if event["kind"] != "observe":
            continue
        case = event["data"]
        attempts = [e["data"] for e in events if e["kind"] == "attempt" and e["data"]["case_id"] == case["case_id"]]
        verified = []
        for attempt in attempts:
            checks = [e["data"] for e in events if e["kind"] == "verify" and e["data"]["attempt_id"] == attempt["attempt_id"]]
            if checks:
                verified.append({"attempt_id": attempt["attempt_id"], "current": fresh_verification(checks[0], attempt, project, case)})
        cases.append({"case_id": case["case_id"], "attempts_remaining": config["attempt_limit"] - len(attempts), "verification": verified})
    lessons = []
    for event in events:
        if event["kind"] == "lesson":
            lesson = event["data"]
            attempt = find(events, "attempt", "attempt_id", lesson["attempt_id"])
            verification = find(events, "verify", "attempt_id", lesson["attempt_id"])
            case = find(events, "observe", "case_id", attempt["case_id"])
            lessons.append({"lesson_id": lesson["lesson_id"], "current": fresh_verification(verification, attempt, project, case)})
    return {"schema": 1, "events": len(events), "cases": cases,
            "lesson_proposals": lessons,
            "limit": "Hash and contract checks only; inspect raw evidence. No gameplay/device success is inferred."}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init")
    init.add_argument("--project-root", type=Path, required=True)
    init.add_argument("--root", type=Path, required=True)
    init.add_argument("--attempt-limit", type=int, default=3)
    for command in ("observe", "attempt", "verify", "lesson", "status"):
        cmd = sub.add_parser(command)
        cmd.add_argument("--root", type=Path, required=True)
        if command != "status":
            cmd.add_argument("--input", type=Path, required=True)
    args = parser.parse_args(argv)
    root = args.root.absolute()
    if args.command == "init":
        project = args.project_root.absolute()
        require(project.is_dir(), "Project missing")
        plain(root, project)
        require(type(args.attempt_limit) is int and 1 <= args.attempt_limit <= 20, "Attempt limit must be 1..20")
        root.mkdir(parents=True, exist_ok=False)
        with (root / "config.json").open("x", encoding="utf-8") as handle:
            json.dump({"schema": 1, "project_root": str(project), "attempt_limit": args.attempt_limit}, handle, indent=2)
        (root / "events.jsonl").touch(exist_ok=False)
        result = {"initialized": str(root), "attempt_limit": args.attempt_limit}
    elif args.command == "status":
        result = status(root)
    else:
        load(root)  # Validate owned paths before creating the writer lock.
        with locked(root):
            result = record(root, args.command, read_json(args.input))
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, KeyError, TypeError) as error:
        raise SystemExit("Feedback record refused: " + str(error))
