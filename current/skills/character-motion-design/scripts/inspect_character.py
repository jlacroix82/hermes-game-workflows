#!/usr/bin/env python3
"""Inventory one trusted, already-imported Godot character scene on an authorized host.

Requires the existing game-pipeline-builder/scripts/godot directory and its guarded
_godotx.run configuration. No import, installation, playback, export or project
write is performed by this helper. Loading/instantiation can execute trusted
project/resource/script initialization; this is not a sandbox or visual review.
"""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import re
import secrets
import sys
import tempfile


PREFIX = "@@CHARACTER_INSPECT "
LIMITS = {"nodes": 2048, "skeletons": 64, "bones": 512, "mixers": 64,
          "clips": 200, "meshes": 128, "diagnostics": 100}
LIMITATIONS = ("Resource inventory only. No playback, skin-weight/deformation, visual, "
               "retargeting, controller, collision or gameplay acceptance. Bounds are "
               "unposed mesh-resource local AABBs, not world or animated bounds. "
               "Bone rest basis columns and the skeleton's Node3D.transform are raw "
               "observations; ancestor transforms and retarget compatibility are not evaluated. "
               "Trusted loading can execute initialization; project dependencies are "
               "not sandboxed or recursively confined by this helper.")


def reject_links(path):
    """Reject a symlink/junction in every existing component, before resolving it."""
    path = Path(path).absolute()
    for component in (path, *path.parents):
        if component.is_symlink() or getattr(component, "is_junction", lambda: False)():
            raise ValueError("Symlinks/junctions are not allowed in selected paths")
    return path.resolve(strict=True)


def selected_scene(project, scene):
    root = reject_links(project)
    if not root.is_dir():
        raise ValueError("--project must select a directory")
    marker = reject_links(root / "project.godot")
    if not marker.is_file():
        raise ValueError("Selected directory has no project.godot file")
    if (not isinstance(scene, str) or not scene.startswith("res://")
            or len(scene) > 2048 or any(ord(c) < 32 for c in scene)):
        raise ValueError("--scene must be a project-local res:// scene path")
    relative = scene[6:]
    parts = relative.split("/")
    if any(part in ("", ".", "..") for part in parts) or "\\" in relative or ":" in relative:
        raise ValueError("Scene traversal, empty components and alternate path syntax are forbidden")
    candidate = reject_links(root.joinpath(*parts))
    candidate.relative_to(root)
    if not candidate.is_file() or candidate.suffix.lower() not in (".tscn", ".scn", ".glb", ".gltf"):
        raise ValueError("Select an existing .tscn, .scn, .glb or .gltf scene")
    return root, "res://" + candidate.relative_to(root).as_posix(), candidate


def load_tools(directory):
    raw = Path(directory)
    if not raw.is_absolute():
        raise ValueError("--godot-tools must be an absolute existing guarded-tools directory")
    root = reject_links(raw)
    if not root.is_dir():
        raise ValueError("--godot-tools must select a directory")
    helper = reject_links(root / "_godotx.py")
    if not helper.is_file():
        raise ValueError("Selected guarded-tools directory has no _godotx.py")
    spec = importlib.util.spec_from_file_location("_character_selected_godot_tools", helper)
    if spec is None or spec.loader is None:
        raise ValueError("Cannot load selected guarded helper")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if not all(callable(getattr(module, name, None)) for name in ("run", "parse_messages")):
        raise ValueError("Selected helper lacks the required guarded-runner interface")
    return module, str(helper), hashlib.sha256(helper.read_bytes()).hexdigest()


def file_hash(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_inventory(item):
    """Check the bounded report shape; this does not judge rig or motion quality."""
    errors = []

    def require(condition, message):
        if not condition and len(errors) < 40:
            errors.append(message)

    def integer(value, minimum=0):
        return type(value) is int and value >= minimum

    def number(value):
        try:
            return type(value) in (int, float) and math.isfinite(value)
        except OverflowError:
            return False

    def string(value):
        return isinstance(value, str) and len(value) <= 2048

    def vector(value):
        return isinstance(value, list) and len(value) == 3 and all(number(v) for v in value)

    def basis_columns(value):
        return isinstance(value, list) and len(value) == 3 and all(vector(column) for column in value)

    require(type(item.get("schema_version")) is int and item.get("schema_version") == 1,
            "unsupported inspection schema")
    require(type(item.get("ok")) is bool and type(item.get("inventory_complete")) is bool,
            "missing inspection completion state")
    require(item.get("limits") == LIMITS, "unexpected inspection limits")
    require(isinstance(item.get("counts"), dict), "missing inventory counts")
    if errors:
        return errors
    counts = item.get("counts", {})
    for name in ("nodes", "bones", "clips"):
        require(integer(counts.get(name)) and counts.get(name, LIMITS[name] + 1) <= LIMITS[name],
                "invalid inventory count: " + name)
    bones = clips = 0
    collections = (("skeletons", "skeletons"), ("animation_mixers", "mixers"),
                   ("meshes", "meshes"), ("diagnostics", "diagnostics"))
    for key, limit in collections:
        require(isinstance(item.get(key), list) and len(item.get(key, [])) <= LIMITS[limit],
                "invalid or excessive collection: " + key)
    if errors:
        return errors
    for skeleton in item["skeletons"]:
        if not isinstance(skeleton, dict):
            require(False, "invalid skeleton record")
            continue
        entries = skeleton.get("bones")
        local_transform = skeleton.get("skeleton_local_transform")
        require(string(skeleton.get("path")) and integer(skeleton.get("bone_count")),
                "invalid skeleton identity/count")
        require(isinstance(local_transform, dict) and vector(local_transform.get("origin"))
                and basis_columns(local_transform.get("basis_columns")),
                "invalid or nonfinite skeleton-local transform")
        require(isinstance(entries, list) and len(entries) <= LIMITS["bones"], "invalid bones list")
        if not isinstance(entries, list) or not integer(skeleton.get("bone_count")):
            continue
        bones += len(entries)
        if item["inventory_complete"]:
            require(len(entries) == skeleton.get("bone_count"), "incomplete skeleton inventory")
        for index, bone in enumerate(entries):
            require(isinstance(bone, dict), "invalid bone record")
            if not isinstance(bone, dict):
                continue
            require(type(bone.get("index")) is int and bone.get("index") == index and string(bone.get("name"))
                    and integer(bone.get("parent"), -1)
                    and bone.get("parent", -2) < skeleton.get("bone_count", 0)
                    and bone.get("parent") != index, "invalid bone identity/parent")
            require(number(bone.get("rest_basis_determinant")) and vector(bone.get("rest_origin"))
                    and basis_columns(bone.get("rest_basis_columns")),
                    "invalid or nonfinite bone rest data")
    for mixer in item["animation_mixers"]:
        if not isinstance(mixer, dict):
            require(False, "invalid animation mixer record")
            continue
        entries = mixer.get("clips")
        require(string(mixer.get("path")) and string(mixer.get("class"))
                and integer(mixer.get("clip_count")) and string(mixer.get("root_motion_track")),
                "invalid animation mixer identity/count")
        require(isinstance(entries, list) and len(entries) <= LIMITS["clips"], "invalid clips list")
        if not isinstance(entries, list):
            continue
        clips += len(entries)
        if item["inventory_complete"]:
            require(len(entries) == mixer.get("clip_count"), "incomplete animation inventory")
        for clip in entries:
            require(isinstance(clip, dict), "invalid clip record")
            if not isinstance(clip, dict):
                continue
            require(string(clip.get("name")) and number(clip.get("length_seconds"))
                    and clip.get("length_seconds", -1) >= 0
                    and type(clip.get("loop_mode")) is int and clip.get("loop_mode") in (0, 1, 2)
                    and integer(clip.get("track_count")), "invalid animation clip data")
    for mesh in item["meshes"]:
        if not isinstance(mesh, dict):
            require(False, "invalid mesh record")
            continue
        require(string(mesh.get("path")) and type(mesh.get("mesh_present")) is bool
                and integer(mesh.get("surface_count")) and integer(mesh.get("skin_bind_count"))
                and string(mesh.get("skeleton_path")) and type(mesh.get("skeleton_resolved")) is bool,
                "invalid mesh identity/binding count")
        bounds = mesh.get("local_bounds")
        require(bounds is None or (isinstance(bounds, dict) and vector(bounds.get("position"))
                                  and vector(bounds.get("size"))), "invalid mesh-local bounds")
    for diagnostic in item["diagnostics"]:
        require(isinstance(diagnostic, dict), "invalid diagnostic record")
        if isinstance(diagnostic, dict):
            require(diagnostic.get("severity") in ("warning", "error")
                    and all(string(diagnostic.get(key)) for key in ("code", "path", "message")),
                    "invalid diagnostic fields")
    require(bones == counts.get("bones") and bones <= LIMITS["bones"], "bone total mismatch")
    require(clips == counts.get("clips") and clips <= LIMITS["clips"], "clip total mismatch")
    require(integer(item.get("diagnostic_count"))
            and item.get("diagnostic_count", -1) >= len(item["diagnostics"]), "diagnostic total mismatch")
    if item.get("ok"):
        require(item.get("inventory_complete") is True and item.get("diagnostic_count") == len(item["diagnostics"])
                and counts.get("nodes", 0) > 0
                and not any(d.get("severity") == "error" for d in item["diagnostics"] if isinstance(d, dict)),
                "inspection success contradicts diagnostics/completion")
    return errors


def assess(result, tools, run_id, scene):
    protocol = []
    reports = []
    for line in result.get("out", "").splitlines():
        if not line.startswith(PREFIX):
            continue
        try:
            payload = json.loads(line[len(PREFIX):], parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))
        except (ValueError, TypeError):
            protocol.append("malformed inspection JSON")
            continue
        if not isinstance(payload, dict) or payload.get("run_id") != run_id or payload.get("scene") != scene:
            protocol.append("inspection request identity mismatch")
            continue
        reports.append(payload)
    if len(reports) != 1:
        protocol.append("expected exactly one complete inspection report")
    inventory = reports[0] if len(reports) == 1 else None
    if inventory is not None:
        protocol.extend(validate_inventory(inventory))
    messages = tools.parse_messages(result.get("out", "") + "\n" + result.get("err", ""), keep_engine=True)
    engine_errors = [message for message in messages if "error" in message.get("type", "")]
    if (type(result.get("rc")) is not int or result.get("rc") != 0 or result.get("timeout")
            or result.get("truncated") or result.get("runner_failed") or result.get("blocked")):
        protocol.append("guarded engine runner did not complete successfully")
    if (not isinstance(result.get("logs"), str) or not result.get("logs")
            or not re.fullmatch(r"[0-9a-f]{64}", str(result.get("engine_sha256", "")))):
        protocol.append("guarded runner log/engine identity is missing")
    metadata = {key: result[key] for key in ("rc", "logs", "engine_sha256", "timeout", "truncated", "blocked",
                                            "runner_failed", "cmd", "seconds") if key in result}
    return {"ok": not protocol and not engine_errors and inventory is not None and inventory.get("ok") is True,
            "inspection": inventory, "protocol_errors": protocol, "engine_errors": engine_errors[:100],
            "engine_error_count": len(engine_errors), "runner": metadata, "limitations": LIMITATIONS,
            "runner_error": result.get("err", "")[-4096:] if result.get("rc") != 0 else None}


def inspect(project, scene, godot_tools, *, trusted_project=False, timeout=60):
    if trusted_project is not True:
        raise ValueError("--trusted-project is required: loading can execute project/resource/script initialization")
    if type(timeout) is not int or not 1 <= timeout <= 180:
        raise ValueError("--timeout must be an integer from 1 to 180 seconds")
    root, selected, scene_file = selected_scene(project, scene)
    source_hash = file_hash(scene_file)
    script = reject_links(Path(__file__).with_suffix(".gd"))
    tools, helper, helper_hash = load_tools(godot_tools)
    run_id = secrets.token_hex(16)
    with tempfile.TemporaryDirectory(prefix="character-inspection-") as directory:
        request = Path(directory) / "request.json"
        request.write_text(json.dumps({"run_id": run_id, "scene": selected}), encoding="utf-8")
        request.chmod(0o600)
        result = tools.run(["--script", str(script), "--", str(request)], project=root,
                           timeout=timeout, headless=True)
    report = assess(result, tools, run_id, selected)
    after_hash = file_hash(scene_file)
    if after_hash != source_hash:
        report["ok"] = False
        report["protocol_errors"].append("selected scene bytes changed during inspection")
    report.update(project=str(root), scene=selected, scene_sha256=source_hash, scene_sha256_after=after_hash,
                  guarded_helper=helper, guarded_helper_sha256=helper_hash,
                  scene_hash_scope="Selected scene file only; dependencies/import products are not hashed.")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True)
    parser.add_argument("--scene", required=True)
    parser.add_argument("--godot-tools", required=True)
    parser.add_argument("--trusted-project", action="store_true")
    parser.add_argument("--timeout", type=int, default=60)
    options = parser.parse_args(argv)
    try:
        report = inspect(options.project, options.scene, options.godot_tools,
                         trusted_project=options.trusted_project, timeout=options.timeout)
    except (OSError, ValueError, RuntimeError, ImportError) as error:
        report = {"ok": False, "stage": "preflight", "error": str(error), "limitations": LIMITATIONS}
    print(json.dumps(report, ensure_ascii=False, allow_nan=False))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
