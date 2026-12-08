"""Freeze and enforce an exact, language-independent repair byte scope.

Lifecycle: freeze BEFORE inference; pin the emitted manifest SHA-256 outside the
author's control; check the actual candidate AFTER authoring and BEFORE any
engine/check/build. A pass proves byte scope only, never behavior or safety.

Declarations use canonical relative POSIX paths and base64 byte anchors:
    {"files": [{"path": "main.gd", "mode": "regions", "regions": [
        {"id": "input", "start_anchor_b64": "...", "end_anchor_b64": "..."}
    ]}]}
Only bytes strictly BETWEEN each unique anchor pair may change. Anchors, file
prefix/suffix, gaps and all undeclared files remain byte-exact. Any duplicate or
missing anchor fails; there is no fuzzy matching or language/regex inference.
Whole-file replacement requires mode="whole-file" AND explicit=true. New paths,
deleted paths and path-changing renames fail even if behavior would pass.

The module never edits source trees, invokes tools, or repairs/reverts a failed
candidate. CLI outputs must be new files outside both source trees. Retain failed
candidates and receipts. Scope is a trusted coordinator artifact, not model input
that the model may revise. Source trees must be separate, bounded regular-file
trees without symlinks/junctions, including path ancestors. This is a read-only
scope check, not a security sandbox against concurrent hostile filesystem changes.
Snapshot equality is checked, not operation history; byte-equivalent edits cannot
reveal which editor operation produced them. Permissions/hardlink metadata are
not part of this content scope; later execution must rebind the accepted bytes.

CLI (run only on the approved execution host):
    python guards/protected_patch.py freeze --parent parent --declarations scope-declarations.json --output frozen-scope.json
    python guards/protected_patch.py check --parent parent --candidate candidate --manifest frozen-scope.json --expected-sha256 TRUSTED_LOWERCASE_SHA256 --output candidate-scope-receipt.json
Freeze prints the exact manifest hash. Store that pin in coordinator-owned
admission evidence BEFORE authoring, never accept a model-supplied replacement
pin. Check exits 0 for byte-scope pass, 3 for rejected candidate, 2 for artifact or
output refusal. All source-tree files are inventoried, with no hidden exclusions.
The gate has no build/test/engine callback and no opt-out or automatic patchback.
"""
from __future__ import annotations

import argparse
import base64
import binascii
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
from typing import Any


SCHEMA = 1
KIND = "byte-exact-protected-patch-scope"
DEFAULT_LIMITS = {
    "max_files": 512,
    "max_file_bytes": 8 * 1024 * 1024,
    "max_total_bytes": 64 * 1024 * 1024,
    "max_regions": 64,
    "max_anchor_bytes": 4096,
}
MAX_MANIFEST_BYTES = 4 * 1024 * 1024
REASONS = {
    "INVALID_SCHEMA": "The frozen scope or declaration schema is invalid.",
    "INVALID_PATH": "Use a unique canonical relative POSIX file path.",
    "INVALID_LIMITS": "Snapshot limits must be positive integers within the fixed ceilings.",
    "INVALID_ANCHOR": "An anchor must be nonempty canonical base64 bytes within the bound.",
    "AMBIGUOUS_ANCHOR": "A protected anchor occurs more than once; exact scope is ambiguous.",
    "MISSING_PROTECTED_ANCHOR": "A declared protected anchor is absent.",
    "ANCHOR_ORDER_CHANGED": "Protected anchors are reversed, nested or overlapping.",
    "UNKNOWN_SCOPE_PATH": "An editable scope names a file absent from the frozen parent.",
    "UNSAFE_TREE": "Use separate ordinary-file trees without links or special files.",
    "ROOTS_OVERLAP": "Parent and candidate roots must be separate, non-nested trees.",
    "SNAPSHOT_LIMIT": "The file count, file size or total byte bound was exceeded.",
    "UNSTABLE_FILE": "A source file changed while its snapshot was being read.",
    "IO_ERROR": "A required artifact could not be read as a regular file.",
    "INVALID_MANIFEST_PIN": "Provide the independently frozen manifest SHA-256.",
    "MANIFEST_HASH_MISMATCH": "Actual scope bytes differ from the independently frozen SHA-256.",
    "NONCANONICAL_MANIFEST": "The scope artifact is not the canonical frozen encoding.",
    "PARENT_TREE_CHANGED": "Actual parent files no longer match the frozen parent manifest.",
    "MANIFEST_COMPILE_MISMATCH": "Derived scope boundaries differ from the frozen parent bytes.",
    "CANDIDATE_PATH_SET_CHANGED": "Candidate paths must exactly match the frozen parent path set.",
    "PROTECTED_BYTES_CHANGED": "A byte outside the explicitly editable interiors changed.",
    "OUTPUT_OVERLAP": "Write new scope/receipt artifacts outside the source trees.",
}


class ScopeError(ValueError):
    """Structured diagnostics contain locations and static reasons, never code."""

    def __init__(self, code: str, **location: Any):
        self.diagnostic = {"code": code, "reason": REASONS[code], **location}
        super().__init__(code)


def _require(condition: bool, code: str = "INVALID_SCHEMA", **location: Any) -> None:
    if not condition:
        raise ScopeError(code, **location)


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def encode_manifest(value: dict[str, Any]) -> bytes:
    """Canonical artifact bytes; SHA-256 these actual bytes before inference."""
    return (json.dumps(value, sort_keys=True, separators=(",", ":"),
                       ensure_ascii=True, allow_nan=False) + "\n").encode("ascii")


def _pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in items:
        _require(key not in result)
        result[key] = value
    return result


def _json(raw: bytes) -> dict[str, Any]:
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs,
                           parse_constant=lambda _: (_ for _ in ()).throw(ScopeError("INVALID_SCHEMA")))
    except (UnicodeError, json.JSONDecodeError, RecursionError):
        raise ScopeError("INVALID_SCHEMA") from None
    _require(type(value) is dict)
    return value


def _keys(value: Any, keys: set[str]) -> None:
    _require(type(value) is dict and set(value) == keys)


def _limits(limits: dict[str, int] | None) -> dict[str, int]:
    _require(limits is None or type(limits) is dict, "INVALID_LIMITS")
    result = dict(DEFAULT_LIMITS if limits is None else limits)
    _require(set(result) == set(DEFAULT_LIMITS), "INVALID_LIMITS")
    _require(all(type(result[k]) is int and 0 < result[k] <= DEFAULT_LIMITS[k]
                 for k in result), "INVALID_LIMITS")
    return result


def _path(value: Any) -> str:
    _require(type(value) is str and value and "\\" not in value and ":" not in value
             and "\x00" not in value and all(ord(ch) >= 32 for ch in value), "INVALID_PATH")
    path = PurePosixPath(value)
    _require(not path.is_absolute() and value == path.as_posix()
             and all(part not in {".", ".."} for part in path.parts), "INVALID_PATH")
    # Avoid silently different paths when a scope moves between Linux and Windows.
    _require(all(not part.endswith((".", " ")) and part.split(".", 1)[0].upper()
                 not in {"CON", "PRN", "AUX", "NUL", *{"COM"+str(n) for n in range(1, 10)},
                         *{"LPT"+str(n) for n in range(1, 10)}} for part in path.parts), "INVALID_PATH")
    return value


def anchored_region(region_id: str, start: bytes, end: bytes) -> dict[str, str]:
    """Convenience declaration helper; both exact boundary anchors stay protected."""
    return {"id": region_id, "start_anchor_b64": base64.b64encode(start).decode("ascii"),
            "end_anchor_b64": base64.b64encode(end).decode("ascii")}


def _anchor(value: Any, limit: int) -> bytes:
    _require(type(value) is str and len(value) <= (limit + 2) // 3 * 4, "INVALID_ANCHOR")
    try:
        result = base64.b64decode(value, validate=True)
    except (ValueError, binascii.Error):
        raise ScopeError("INVALID_ANCHOR") from None
    _require(0 < len(result) <= limit and base64.b64encode(result).decode("ascii") == value,
             "INVALID_ANCHOR")
    return result


def _linked(path: Path) -> bool:
    return path.is_symlink() or (hasattr(os.path, "isjunction") and os.path.isjunction(path))


def _ordinary_path(path: Path) -> Path:
    """Check each existing lexical ancestor BEFORE resolving away any links."""
    absolute = path.absolute()
    for part in [*reversed(absolute.parents), absolute]:
        try:
            info = part.stat(follow_symlinks=False)
        except OSError:
            raise ScopeError("IO_ERROR") from None
        _require(not stat.S_ISLNK(info.st_mode) and not _linked(part), "UNSAFE_TREE")
    return absolute


def _snapshot(root: Path, limits: dict[str, int]) -> tuple[dict[str, Any], dict[str, bytes]]:
    root = _ordinary_path(root)
    _require(root.is_dir(), "UNSAFE_TREE")
    contents: dict[str, bytes] = {}
    folded: set[str] = set()
    total = 0

    def visit(folder: Path) -> None:
        nonlocal total
        try:
            children = sorted(folder.iterdir(), key=lambda value: value.name)
        except OSError:
            raise ScopeError("IO_ERROR") from None
        for child in children:
            name = _path(child.relative_to(root).as_posix())
            _require(not _linked(child), "UNSAFE_TREE", path=name)
            try:
                before = child.stat(follow_symlinks=False)
                if stat.S_ISDIR(before.st_mode):
                    visit(child)
                    continue
                _require(stat.S_ISREG(before.st_mode), "UNSAFE_TREE", path=name)
                _require(name.casefold() not in folded, "INVALID_PATH", path=name)
                _require(len(contents) < limits["max_files"] and before.st_size <= limits["max_file_bytes"]
                         and total + before.st_size <= limits["max_total_bytes"], "SNAPSHOT_LIMIT", path=name)
                with child.open("rb") as stream:
                    raw = stream.read(limits["max_file_bytes"] + 1)
                after = child.stat(follow_symlinks=False)
            except OSError:
                raise ScopeError("IO_ERROR", path=name) from None
            _require((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
                     == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)
                     and len(raw) == before.st_size, "UNSTABLE_FILE", path=name)
            _require(len(raw) <= limits["max_file_bytes"], "SNAPSHOT_LIMIT", path=name)
            contents[name] = raw
            folded.add(name.casefold())
            total += len(raw)

    visit(root)
    rows = [{"path": name, "bytes": len(contents[name]), "sha256": _digest(contents[name])}
            for name in sorted(contents)]
    return {"files": rows, "total_bytes": total, "tree_sha256": _digest(encode_manifest({"files": rows}))}, contents


def _position(raw: bytes, token: bytes, path: str, region_id: str, role: str) -> int:
    # bytes.count is non-overlapping; overlapping repeated anchors are ambiguous too.
    first = raw.find(token)
    _require(first >= 0, "MISSING_PROTECTED_ANCHOR", path=path, region_id=region_id, anchor_role=role)
    second = raw.find(token, first + 1)
    _require(second < 0, "AMBIGUOUS_ANCHOR", path=path, region_id=region_id, anchor_role=role)
    return first


def _compile(contents: dict[str, bytes], declarations: dict[str, Any], limits: dict[str, int]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    _keys(declarations, {"files"})
    _require(type(declarations["files"]) is list)
    allowed: dict[str, dict[str, Any]] = {}
    folded: set[str] = set()
    region_count = 0
    for item in declarations["files"]:
        _require(type(item) is dict and type(item.get("mode")) is str
                 and item["mode"] in {"regions", "whole-file"})
        mode = item["mode"]
        _keys(item, {"path", "mode", "explicit"} if mode == "whole-file" else {"path", "mode", "regions"})
        name = _path(item["path"])
        _require(name in contents, "UNKNOWN_SCOPE_PATH", path=name)
        _require(name.casefold() not in folded, "INVALID_PATH", path=name)
        folded.add(name.casefold())
        if mode == "whole-file":
            _require(item["explicit"] is True)
            allowed[name] = {"path": name, "mode": mode, "explicit": True}
            continue
        _require(type(item["regions"]) is list and len(item["regions"]) > 0)
        normalized = []
        ids: set[str] = set()
        for region in item["regions"]:
            _keys(region, {"id", "start_anchor_b64", "end_anchor_b64"})
            rid = region["id"]
            _require(type(rid) is str and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,63}", rid)
                     and rid not in ids)
            ids.add(rid)
            start = _anchor(region["start_anchor_b64"], limits["max_anchor_bytes"])
            end = _anchor(region["end_anchor_b64"], limits["max_anchor_bytes"])
            start_at = _position(contents[name], start, name, rid, "start")
            end_at = _position(contents[name], end, name, rid, "end")
            _require(start_at + len(start) <= end_at, "ANCHOR_ORDER_CHANGED", path=name, region_id=rid)
            normalized.append((start_at, end_at + len(end), dict(region)))
            region_count += 1
            _require(region_count <= limits["max_regions"], "SNAPSHOT_LIMIT", path=name)
        normalized.sort(key=lambda value: value[0])
        for previous, current in zip(normalized, normalized[1:]):
            _require(previous[1] <= current[0], "ANCHOR_ORDER_CHANGED", path=name)
        allowed[name] = {"path": name, "mode": mode, "regions": [value[2] for value in normalized]}

    compiled = []
    for name, raw in sorted(contents.items()):
        item = allowed.get(name, {"path": name, "mode": "protected"})
        regions, protected = [], []
        cursor = 0
        if item["mode"] == "regions":
            for region in item["regions"]:
                start = _anchor(region["start_anchor_b64"], limits["max_anchor_bytes"])
                end = _anchor(region["end_anchor_b64"], limits["max_anchor_bytes"])
                lo = _position(raw, start, name, region["id"], "start") + len(start)
                hi = _position(raw, end, name, region["id"], "end")
                protected.append({"start": cursor, "end": lo, "sha256": _digest(raw[cursor:lo])})
                regions.append({"id": region["id"], "content_start": lo, "content_end": hi})
                cursor = hi
        if item["mode"] != "whole-file":
            protected.append({"start": cursor, "end": len(raw), "sha256": _digest(raw[cursor:])})
        compiled.append({"path": name, "mode": item["mode"], "regions": regions, "protected": protected})
    return {"files": [allowed[name] for name in sorted(allowed)]}, compiled


def freeze_scope(parent_root: str | Path, declarations: dict[str, Any], *, limits: dict[str, int] | None = None) -> dict[str, Any]:
    """Read-only freeze. Caller must retain/pin encode_manifest(result) BEFORE inference."""
    selected = _limits(limits)
    parent, contents = _snapshot(Path(parent_root), selected)
    scope, compiled = _compile(contents, declarations, selected)
    return {"schema_version": SCHEMA, "kind": KIND, "limits": selected, "parent": parent,
            "scope": scope, "compiled": compiled}


def _difference(parent: bytes, candidate: bytes, parent_start: int, candidate_start: int,
                expected: bytes, actual: bytes, path: str, segment: int) -> None:
    if expected == actual:
        return
    offset = next((n for n, (left, right) in enumerate(zip(expected, actual)) if left != right),
                  min(len(expected), len(actual)))
    po, co = parent_start + offset, candidate_start + offset
    raise ScopeError("PROTECTED_BYTES_CHANGED", path=path, protected_segment=segment,
                     parent_byte_offset=po, candidate_byte_offset=co,
                     parent_line=parent.count(b"\n", 0, po) + 1,
                     candidate_line=candidate.count(b"\n", 0, co) + 1)


def validate_candidate(parent_root: str | Path, candidate_root: str | Path, manifest_artifact: bytes,
                       expected_manifest_sha256: str) -> dict[str, Any]:
    """Read-only exact scope gate. A rejected candidate is left entirely intact."""
    report: dict[str, Any] = {"schema_version": SCHEMA, "kind": KIND, "status": "rejected",
        "scope_only": True, "execution_performed": False, "source_mutation_performed": False,
        "expected_manifest_sha256": expected_manifest_sha256, "manifest_sha256": None,
        "candidate_identity_complete": False, "diagnostics": [], "changes": []}
    try:
        _require(type(expected_manifest_sha256) is str and re.fullmatch(r"[0-9a-f]{64}", expected_manifest_sha256), "INVALID_MANIFEST_PIN")
        _require(type(manifest_artifact) is bytes and len(manifest_artifact) <= MAX_MANIFEST_BYTES)
        report["manifest_sha256"] = _digest(manifest_artifact)
        _require(report["manifest_sha256"] == expected_manifest_sha256, "MANIFEST_HASH_MISMATCH")
        frozen = _json(manifest_artifact)
        _keys(frozen, {"schema_version", "kind", "limits", "parent", "scope", "compiled"})
        _require(type(frozen["schema_version"]) is int and frozen["schema_version"] == SCHEMA and frozen["kind"] == KIND)
        _require(encode_manifest(frozen) == manifest_artifact, "NONCANONICAL_MANIFEST")
        limits = _limits(frozen["limits"])
        parent_path, candidate_path = _ordinary_path(Path(parent_root)), _ordinary_path(Path(candidate_root))
        p, c = parent_path.resolve(), candidate_path.resolve()
        _require(p != c and not p.is_relative_to(c) and not c.is_relative_to(p), "ROOTS_OVERLAP")
        candidate, actual_files = _snapshot(candidate_path, limits)
        report["candidate"] = candidate
        report["candidate_identity_complete"] = True
        parent, parent_files = _snapshot(parent_path, limits)
        report["parent"] = parent
        _require(parent == frozen["parent"], "PARENT_TREE_CHANGED")
        scope, compiled = _compile(parent_files, frozen["scope"], limits)
        _require(scope == frozen["scope"] and compiled == frozen["compiled"], "MANIFEST_COMPILE_MISMATCH")
        removed = sorted(set(parent_files) - set(actual_files))
        added = sorted(set(actual_files) - set(parent_files))
        _require(not removed and not added, "CANDIDATE_PATH_SET_CHANGED", added_paths=added, removed_paths=removed)
        allowed = {item["path"]: item for item in scope["files"]}
        for name, original in sorted(parent_files.items()):
            actual = actual_files[name]
            item = allowed.get(name, {"mode": "protected"})
            changed_regions = []
            if item["mode"] == "protected":
                _difference(original, actual, 0, 0, original, actual, name, 0)
            elif item["mode"] == "regions":
                parent_cursor = candidate_cursor = 0
                for index, region in enumerate(item["regions"]):
                    rid = region["id"]
                    start = _anchor(region["start_anchor_b64"], limits["max_anchor_bytes"])
                    end = _anchor(region["end_anchor_b64"], limits["max_anchor_bytes"])
                    plo = _position(original, start, name, rid, "start") + len(start)
                    phi = _position(original, end, name, rid, "end")
                    clo = _position(actual, start, name, rid, "start") + len(start)
                    chi = _position(actual, end, name, rid, "end")
                    _require(candidate_cursor <= clo - len(start) and clo <= chi,
                             "ANCHOR_ORDER_CHANGED", path=name, region_id=rid)
                    _difference(original, actual, parent_cursor, candidate_cursor,
                                original[parent_cursor:plo], actual[candidate_cursor:clo], name, index)
                    if original[plo:phi] != actual[clo:chi]:
                        changed_regions.append({"id": rid, "parent_bytes": phi - plo, "candidate_bytes": chi - clo,
                            "parent_sha256": _digest(original[plo:phi]), "candidate_sha256": _digest(actual[clo:chi])})
                    parent_cursor, candidate_cursor = phi, chi
                _difference(original, actual, parent_cursor, candidate_cursor,
                            original[parent_cursor:], actual[candidate_cursor:], name, len(item["regions"]))
            if original != actual:
                report["changes"].append({"path": name, "mode": item["mode"], "parent_sha256": _digest(original),
                    "candidate_sha256": _digest(actual), "regions": changed_regions})
        report["status"] = "passed"
    except ScopeError as error:
        report["diagnostics"] = [error.diagnostic]
    except (OSError, ValueError, TypeError, KeyError, OverflowError, RecursionError):
        # Never echo exception text: it can contain a source excerpt or private path.
        report["diagnostics"] = [{"code": "INVALID_SCHEMA", "reason": REASONS["INVALID_SCHEMA"]}]
    return report


def _read(path: Path) -> bytes:
    try:
        path = _ordinary_path(path)
        _require(path.is_file() and not _linked(path) and path.stat().st_size <= MAX_MANIFEST_BYTES)
        with path.open("rb") as stream:
            raw = stream.read(MAX_MANIFEST_BYTES + 1)
        _require(len(raw) <= MAX_MANIFEST_BYTES)
        return raw
    except OSError:
        raise ScopeError("IO_ERROR") from None


def _write_fresh(path: Path, raw: bytes, roots: list[Path]) -> None:
    _ordinary_path(path.parent)
    target = path.resolve()
    checked_roots = [_ordinary_path(root).resolve() for root in roots]
    _require(all(target != root and not target.is_relative_to(root) for root in checked_roots), "OUTPUT_OVERLAP")
    _require(path.parent.is_dir() and not path.exists() and not path.is_symlink(), "OUTPUT_OVERLAP")
    with path.open("xb") as stream:
        stream.write(raw)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    freeze = sub.add_parser("freeze", help="freeze exact parent scope before inference")
    freeze.add_argument("--parent", type=Path, required=True)
    freeze.add_argument("--declarations", type=Path, required=True)
    freeze.add_argument("--output", type=Path, required=True)
    check = sub.add_parser("check", help="read-only candidate byte gate; never runs checks or tools")
    check.add_argument("--parent", type=Path, required=True)
    check.add_argument("--candidate", type=Path, required=True)
    check.add_argument("--manifest", type=Path, required=True)
    check.add_argument("--expected-sha256", required=True)
    check.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "freeze":
            raw = encode_manifest(freeze_scope(args.parent, _json(_read(args.declarations))))
            _require(len(raw) <= MAX_MANIFEST_BYTES)
            _write_fresh(args.output, raw, [args.parent])
            print(json.dumps({"status": "frozen-before-inference", "manifest_sha256": _digest(raw),
                              "scope_only": True, "execution_performed": False}))
            return 0
        report = validate_candidate(args.parent, args.candidate, _read(args.manifest), args.expected_sha256)
        _write_fresh(args.output, encode_manifest(report), [args.parent, args.candidate])
        print(json.dumps({"status": report["status"], "manifest_sha256": report["manifest_sha256"],
                          "diagnostics": report["diagnostics"], "scope_only": True, "execution_performed": False}))
        return 0 if report["status"] == "passed" else 3
    except ScopeError as error:
        print(json.dumps({"status": "refused", "diagnostics": [error.diagnostic], "execution_performed": False}))
        return 2
    except OSError:
        print(json.dumps({"status": "refused", "diagnostics": [{"code": "IO_ERROR", "reason": REASONS["IO_ERROR"]}], "execution_performed": False}))
        return 2
    except (ValueError, TypeError, KeyError, OverflowError, RecursionError):
        print(json.dumps({"status": "refused", "diagnostics": [{"code": "INVALID_SCHEMA", "reason": REASONS["INVALID_SCHEMA"]}], "execution_performed": False}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
