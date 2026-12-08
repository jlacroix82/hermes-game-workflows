#!/usr/bin/env python3
"""Compile selected GDScript through the authorized engine runner.

Usage: python gd_check.py [PATHS...] [--project DIR] [--addons] [--no-import]
                         [--timeout 180] [--import-timeout 180]
Paths are project-relative or res:// paths. Default is the project, excluding addons.
Imports and script loading execute trusted project initialization. Use a disposable
project copy and the configured guarded runner. Compile acceptance requires every
requested file and the runner summary, zero exit status, and no engine errors.
Adapted from EL4CTEO/godot-skills (MIT; see UPSTREAM-LICENSE.txt).
"""
import argparse
import json
import os
import pathlib
import secrets
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _godotx import emit, godot_or_exit, parse_messages, project_or_exit, res_path, run, runner


def run_metadata(result):
    return {key: result[key] for key in
            ("logs", "engine_sha256", "truncated", "blocked", "runner_failed") if key in result}


def collect(root, paths, addons=False):
    root = pathlib.Path(root).resolve()
    files = set()
    for raw in paths or [str(root)]:
        raw = raw.removeprefix("res://")
        candidate = pathlib.Path(raw)
        candidate = (root / candidate).resolve() if not candidate.is_absolute() else candidate.resolve()
        candidate.relative_to(root)
        if not candidate.exists():
            raise ValueError(f"requested path does not exist: {raw}")
        if candidate.is_file():
            if candidate.suffix != ".gd":
                raise ValueError(f"not a GDScript file: {raw}")
            files.add(candidate)
        elif candidate.is_dir():
            for directory, dirs, names in os.walk(candidate, followlinks=False):
                dirs[:] = [name for name in dirs if not name.startswith(".")
                           and not (name == "addons" and pathlib.Path(directory) == root and not addons)
                           and not (pathlib.Path(directory) / name).is_symlink()]
                for name in names:
                    path = pathlib.Path(directory) / name
                    if path.suffix == ".gd":
                        path.resolve().relative_to(root)
                        files.add(path.resolve())
    return sorted(files)


def engine_errors(result):
    return [message for message in parse_messages(result.get("out", "") + "\n" + result.get("err", ""),
                                                 keep_engine=True)
            if "error" in message["type"]]


def assess(result, expected, run_id):
    """Fail closed on transport failure, incomplete/ambiguous events, or diagnostics."""
    expected = list(expected)
    errors = [{"file": m.get("file"), "line": m.get("line"), "msg": m["msg"]}
              for m in engine_errors(result)]
    protocol = []
    started, completed, summaries = [], [], []
    for line in result.get("out", "").splitlines():
        if not line.startswith(("@@CHECK ", "@@COMPLETE ")):
            continue
        prefix, payload = line.split(" ", 1)
        try:
            item = json.loads(payload)
        except (ValueError, TypeError):
            protocol.append("malformed completion event")
            continue
        if not isinstance(item, dict) or item.get("run_id") != run_id:
            protocol.append("unexpected completion run identity")
            continue
        if prefix == "@@COMPLETE":
            summaries.append(item)
        elif not isinstance(item.get("path"), str):
            protocol.append("invalid completion file path")
        elif item.get("event") == "start":
            started.append(item.get("path"))
        elif item.get("event") == "done":
            completed.append(item)
        else:
            protocol.append("unknown completion event")
    completed_paths = [item.get("path") for item in completed]
    if started != expected:
        protocol.append("start events do not match the ordered requested file list")
    if completed_paths != expected:
        protocol.append("completion events do not match the ordered requested file list")
    if (len(summaries) != 1 or type(summaries[0].get("checked")) is not int
            or summaries[0].get("checked") != len(expected)):
        protocol.append("missing, duplicate or incorrect final completion summary")
    for item in completed:
        if item.get("ok") is not True:
            errors.append({"file": item.get("path"), "line": None,
                           "msg": "failed to load GDScript (compile/dependency error)"})
    if result.get("rc") != 0:
        protocol.append(f"engine runner failed with exit status {result.get('rc')}")
    timeout = bool(result.get("timeout")) or result.get("err", "").startswith("timeout")
    if timeout:
        protocol.append("engine runner timed out")
    checked = len({item.get("path") for item in completed if item.get("path") in expected})
    return {"ok": not errors and not protocol, "requested": len(expected), "checked": checked,
            "successful": len({item.get("path") for item in completed
                               if item.get("path") in expected and item.get("ok") is True}),
            "rc": result.get("rc"), "timeout": timeout, "errors": errors[:100],
            "error_count": len(errors), "protocol_errors": protocol, **run_metadata(result)}


def check(project, paths=None, *, addons=False, no_import=False, timeout=180, import_timeout=180):
    started = time.monotonic()
    root = pathlib.Path(project).resolve()
    files = collect(root, paths or [], addons)
    if not files:
        return {"ok": False, "requested": 0, "checked": 0, "errors": [],
                "error": "no GDScript files selected"}
    exe = godot_or_exit()
    expected = [res_path(root, file) for file in files]
    cache = root / ".godot/global_script_class_cache.cfg"
    newest = max(file.stat().st_mtime for file in files)
    if not no_import and (not cache.is_file() or cache.stat().st_mtime < newest):
        imported = run(["--import"], project=root, timeout=import_timeout, exe=exe)
        if (imported.get("rc") != 0 or engine_errors(imported) or imported.get("timeout")
                or imported.get("err", "").startswith("timeout")):
            return {"ok": False, "requested": len(files), "checked": 0, "stage": "import",
                    "rc": imported.get("rc"), "errors": engine_errors(imported),
                    "timeout": bool(imported.get("timeout")) or imported.get("err", "").startswith("timeout"),
                    "seconds": round(time.monotonic() - started, 3), **run_metadata(imported)}
    run_id = secrets.token_hex(16)
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as handle:
        json.dump({"run_id": run_id, "paths": expected}, handle)
        listing = handle.name
    try:
        result = run(["--script", runner(__file__, "gd_check.gd"), "--", listing],
                     project=root, timeout=timeout, exe=exe)
    finally:
        os.unlink(listing)
    report = assess(result, expected, run_id)
    report["seconds"] = round(time.monotonic() - started, 3)
    return report


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="*")
    parser.add_argument("--project", default=".")
    parser.add_argument("--addons", action="store_true")
    parser.add_argument("--no-import", action="store_true")
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--import-timeout", type=int, default=180)
    options = parser.parse_args(argv)
    if not 1 <= options.timeout <= 600 or not 1 <= options.import_timeout <= 600:
        parser.error("timeouts must be positive and bounded (check and import <=600 seconds)")
    try:
        result = check(project_or_exit(options.project), options.paths, addons=options.addons,
                       no_import=options.no_import, timeout=options.timeout, import_timeout=options.import_timeout)
    except (OSError, ValueError) as error:
        result = {"ok": False, "checked": 0, "error": str(error)}
    emit(result)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
