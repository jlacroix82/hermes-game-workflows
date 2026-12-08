#!/usr/bin/env python3
"""Optional Godot scene serialization for trusted disposable project copies.

Derived from EL4CTEO/godot-skills (MIT; UPSTREAM-LICENSE.txt). Procedural scene
construction and ordinary text edits remain valid alternatives.

Usage: python scene_edit.py SPEC.json --project DIR --trusted-spec
       python scene_edit.py '{"scene":"res://x.tscn","root":{"type":"Node"}}' --trusted-spec

Spec: scene is a contained res://*.tscn path. root={type,name,script,props} or
inherits="res://base.tscn" creates a tree. On an existing target either requires
replace_existing:true; ordinary changes use ops instead. Supported operations:
add {parent,type,name,script,props,unique}; instance {parent,scene,name,props};
set {node,props}; script {node,path}; remove {node}; rename {node,name};
move {node,parent,index,keep_global}; connect/disconnect {from,signal,to,method};
group {node,group,remove}. Optional fields use the helper's existing defaults.
For example, preview an existing scene without replacing its children:
{"scene":"res://ship.tscn","dry_run":true,
 "ops":[{"op":"set","node":".","props":{"position":[4,5]}}]}

The engine loads trusted project resources and can execute initialization code,
even with spec.dry_run=true. This is not a sandbox. Use the approved guarded
runner and an isolated project/profile. Dynamic GDScript value expressions are
unsupported. JSON vectors/colors and {"new":"ResourceClass",...} are supported.
The target's parent directory must already exist. A unique sibling candidate is
validated before promotion; failed checks and dry runs leave the target intact.
Dry runs stop before packing/serialization/reload and cannot prove save validity.
Rename/move operations require project-specific reference checks; they do not
rewrite paths in other project files.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _godotx import emit, parse_messages, project_or_exit, run, runner


def safe_res(project, value, *, scene=False):
    """Return a project-contained resource path, rejecting traversal and symlinks."""
    if not isinstance(value, str) or not value.startswith("res://"):
        raise ValueError("resource paths must start with res://")
    tail = value[6:]
    if not tail or "\\" in tail or "\x00" in tail or ":" in tail:
        raise ValueError("invalid resource path")
    parts = tail.split("/")
    if any(part in ("", ".", "..") for part in parts):
        raise ValueError("resource traversal or empty path segment")
    base = Path(project).resolve()
    target = base.joinpath(*parts)
    current = base
    for part in parts:
        current = current / part
        if current.is_symlink():
            raise ValueError("symlink resource paths are unsupported")
    target.resolve().relative_to(base)
    if scene and target.suffix != ".tscn":
        raise ValueError("scene target must end in .tscn")
    return target


def validate_spec(project, spec):
    if not isinstance(spec, dict):
        raise ValueError("spec must be an object")
    if any(key.startswith("_") for key in spec):
        raise ValueError("reserved spec field")
    target = safe_res(project, spec.get("scene"), scene=True)
    if not target.parent.is_dir():
        raise ValueError("scene parent directory must already exist")
    if target.exists() and not target.is_file():
        raise ValueError("scene target is not a regular file")
    if "root" in spec and "inherits" in spec:
        raise ValueError("choose root or inherits, not both")
    if not isinstance(spec.get("replace_existing", False), bool):
        raise ValueError("replace_existing must be boolean")
    if target.exists() and ("root" in spec or "inherits" in spec) and not spec.get("replace_existing", False):
        raise ValueError("root/inherits would replace an existing scene; use ops or explicit replace_existing:true")
    if "inherits" in spec:
        safe_res(project, spec["inherits"], scene=True)
    if not isinstance(spec.get("dry_run", False), bool):
        raise ValueError("dry_run must be boolean")
    root = spec.get("root", {})
    if not isinstance(root, dict) or not isinstance(root.get("props", {}), dict):
        raise ValueError("root and root.props must be objects")
    ops = spec.get("ops", [])
    if not isinstance(ops, list) or any(not isinstance(op, dict) for op in ops):
        raise ValueError("ops must be an array of objects")
    for item in [root, *ops]:
        if not isinstance(item.get("props", {}), dict):
            raise ValueError("props must be an object")
        for key in ("script", "scene"):
            if item.get(key):
                safe_res(project, item[key], scene=key == "scene")
        if item.get("op") == "script" and item.get("path"):
            safe_res(project, item["path"])
        if isinstance(item.get("type"), str) and item["type"].startswith(("res://", "uid://")):
            safe_res(project, item["type"], scene=True)
        for key in ("node", "parent", "from", "to"):
            val = item.get(key, ".")
            if not isinstance(val, str) or val.startswith("/") or ".." in val.split("/"):
                raise ValueError("node paths must stay within the scene root")

    def values(obj):
        if isinstance(obj, dict):
            if "load" in obj:
                safe_res(project, obj["load"])
            for value in obj.values():
                values(value)
        elif isinstance(obj, list):
            for value in obj:
                values(value)
        elif isinstance(obj, str):
            if obj.startswith("res://"):
                safe_res(project, obj)
            elif obj.startswith("uid://"):
                raise ValueError("use explicit contained res:// references instead of UID inputs")
    values(spec)
    return target


def snapshot(path):
    if path.is_symlink():
        raise ValueError("target became a symlink")
    if not path.exists():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


def scene_uid(data):
    match = re.search(rb'^\[gd_scene\s[^\r\n]*\buid="([^"]+)"', data)
    return match.group(1) if match else None


def edit_scene(project, spec):
    project = Path(project).resolve()
    target = validate_spec(project, spec)
    before = snapshot(target)
    original_uid = scene_uid(target.read_bytes()) if before else None
    original_uid_text = original_uid.decode("ascii") if original_uid else ""
    fd, candidate_name = tempfile.mkstemp(prefix=f".{target.stem}.scene-edit-", suffix=".tscn", dir=target.parent)
    os.close(fd)
    candidate = Path(candidate_name)
    prepared = dict(spec)
    prepared["_candidate"] = "res://" + candidate.relative_to(project).as_posix()
    # A freshly created .tscn may not yet have a ResourceLoader UID cache entry.
    # Carry the identity read from the exact original bytes into serialization.
    prepared["_original_uid"] = original_uid_text
    spec_name = None
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as spec_file:
            json.dump(prepared, spec_file)
            spec_name = spec_file.name
        result = run(["--script", runner(__file__, "scene_edit.gd"), "--", spec_name],
                     project=project, timeout=120)
        lines = [line[len("RESULT_JSON "):] for line in result["out"].splitlines()
                 if line.startswith("RESULT_JSON ")]
        response = {"ok": False, "saved": False, "errors": []}
        if len(lines) != 1:
            response["errors"].append("runner must produce exactly one result")
        else:
            try:
                parsed = json.loads(lines[0])
                if (not isinstance(parsed, dict) or not isinstance(parsed.get("errors"), list)
                        or any(not isinstance(error, str) for error in parsed["errors"])):
                    raise ValueError("invalid result schema")
                response.update(parsed)
            except (ValueError, TypeError):
                response["errors"].append("invalid runner result")
        response["saved"] = False
        response["scene"] = spec["scene"]
        for key in ("logs", "engine_sha256"):
            if key in result:
                response[key] = result[key]
        messages = [m for m in parse_messages(result["out"] + "\n" + result["err"], keep_engine=True)
                    if "error" in m["type"]]
        if result["rc"] != 0:
            response["errors"].append(f"engine failed with exit status {result['rc']}")
        if messages:
            response["engine_errors"] = messages[:20]
            response["errors"].append("engine reported errors")
        if response.get("ok") is not True:
            response["errors"].append("scene operation did not succeed")
        if snapshot(target) != before:
            response["errors"].append("target changed during editing; candidate not promoted")
        if spec.get("dry_run", False):
            response["dry_run"] = True
        elif not response["errors"]:
            if not candidate.is_file() or candidate.is_symlink() or not candidate.stat().st_size:
                response["errors"].append("candidate missing or invalid")
            elif response.get("candidate_valid") is not True:
                response["errors"].append("engine did not validate candidate")
            elif original_uid and scene_uid(candidate.read_bytes()) != original_uid:
                response["errors"].append("candidate changed original scene UID")
            else:
                # Coordinator ownership is still required for external writers.
                validate_spec(project, spec)
                if snapshot(target) != before:
                    response["errors"].append("target changed before promotion")
                else:
                    os.replace(candidate, target)
                    response["saved"] = True
                    response["sha256"] = snapshot(target)
        response["ok"] = not response["errors"]
        return response
    finally:
        if spec_name:
            Path(spec_name).unlink(missing_ok=True)
        candidate.unlink(missing_ok=True)


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("spec")
    parser.add_argument("--project", default=".")
    parser.add_argument("--trusted-spec", action="store_true",
                        help="acknowledge trusted project code may execute, including during dry runs")
    opts = parser.parse_args(argv)
    if not opts.trusted_spec:
        emit({"ok": False, "saved": False, "errors": ["--trusted-spec is required; initialization code can execute"]})
        return 2
    try:
        spec = json.loads(opts.spec) if opts.spec.lstrip().startswith("{") else json.loads(Path(opts.spec).read_text("utf-8"))
        result = edit_scene(project_or_exit(opts.project), spec)
    except (OSError, ValueError, TypeError, KeyError) as error:
        emit({"ok": False, "saved": False, "errors": [str(error)]})
        return 2
    emit(result)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
