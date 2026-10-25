"""Validate and package an explicit public repository allowlist."""
from __future__ import annotations
import ast
import hashlib
from pathlib import Path, PurePosixPath
import re
import stat
import zipfile
from .files import Refused, atomic_json, ordinary, read_json, sha, tree

SKILLS = ("game-dev-workstream", "game-pipeline-builder", "game-launch-marketing")
ROOT_FILES = {"README.md", "CONTRIBUTING.md", "SECURITY.md", "SUPPORT.md", "CODE_OF_CONDUCT.md",
              "CHANGELOG.md", "pyproject.toml", "setup.py", "MANIFEST.in", ".gitignore", ".gitattributes", "LICENSE"}
ROOT_DIRS = {"skills", "src", "tests", "docs", "evals", "examples", ".github"}
SKIP_DIRS = {"__pycache__", ".godot", ".git", "data", ".venv"}

def public_files(root: Path) -> dict[str, Path]:
    ordinary(root)
    selected = {}
    for base in sorted(ROOT_FILES | ROOT_DIRS):
        path = root / base
        if not path.exists():
            continue
        ordinary(path)
        items = [path] if path.is_file() else path.rglob("*")
        for item in items:
            rel = item.relative_to(root)
            if any(part in SKIP_DIRS or part.endswith(".egg-info") for part in rel.parts):
                continue
            ordinary(item)
            if item.is_file() and item.suffix not in {".pyc", ".log", ".tmp"}:
                selected[rel.as_posix()] = item
    return dict(sorted(selected.items()))

def validate(root: Path) -> dict:
    files = public_files(root)
    if not files:
        raise Refused("No public source files found")
    errors = []
    for name in SKILLS:
        entry = f"skills/{name}/SKILL.md"
        if entry not in files:
            errors.append("Missing " + entry); continue
        body = files[entry].read_text(encoding="utf-8")
        if not body.startswith("---\n") or f"name: {name}\n" not in body:
            errors.append("Invalid skill name/frontmatter " + entry)
        desc = re.search(r"^description: (.+)$", body, re.M)
        if not desc or len(desc.group(1)) > 1024:
            errors.append("Missing or overlong skill description " + entry)
    for name, path in files.items():
        if path.suffix == ".py":
            try: ast.parse(path.read_text(encoding="utf-8-sig"), filename=name)
            except SyntaxError as exc: errors.append(f"{name}:{exc.lineno}: {exc.msg}")
        if path.suffix == ".json":
            try: read_json(path)
            except (ValueError, OSError) as exc: errors.append(name + ": " + str(exc))
        if path.suffix == ".md":
            text = path.read_text(encoding="utf-8")
            for target in re.findall(r"\]\(([^)\s]+)(?:\s+[^)]*)?\)", text):
                if ":" in target or target.startswith("#") or "{" in target:
                    continue
                target = target.split("#")[0]
                if target and not (path.parent / target).exists():
                    errors.append(name + ": broken link " + target)
        if path.suffix in {".md", ".py", ".json", ".toml", ".yaml", ".yml", ".txt"}:
            text = path.read_text(encoding="utf-8", errors="replace")
            if re.search(r"(?:[A-Z]:[/\\]Users[/\\]|/home/[A-Za-z0-9_.-]+/|192\.168\.50\.|ingest\.[a-z]+\.sentry\.io)", text):
                errors.append(name + ": private host/path fingerprint")
            if re.search(r"(?:ghp_[A-Za-z0-9]{30,}|sk-[A-Za-z0-9]{30,})", text):
                errors.append(name + ": possible credential")
    if errors:
        raise Refused("Repository validation failed:\n" + "\n".join(errors))
    return {"schema_version": 1, "status": "source-validated", "files": len(files), "skills": list(SKILLS),
            "limitations": "Static structure, syntax and targeted privacy checks only; inspect package and behavior separately."}

def package(root: Path, output: Path) -> dict:
    root = ordinary(root)
    validate(root)
    output = ordinary(output)
    manifest_path = output.with_suffix(output.suffix + ".manifest.json")
    if output.exists() or manifest_path.exists():
        raise Refused("Archive or receipt already exists")
    for target in (output, manifest_path):
        if target.is_relative_to(root):
            relative = target.relative_to(root)
            if relative.parts and (relative.parts[0] in ROOT_DIRS or relative.as_posix() in ROOT_FILES):
                raise Refused("Do not place generated archives/receipts inside public source inputs")
    output.parent.mkdir(parents=True, exist_ok=True)
    files = public_files(root)
    manifest = {"schema_version": 1, "files": {name: {"sha256": sha(p), "bytes": p.stat().st_size}
                                               for name, p in files.items()}}
    with zipfile.ZipFile(output, "x", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, path in files.items():
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() != manifest["files"][name]["sha256"]:
                raise Refused("Source changed during packaging")
            archive.writestr(info, raw)
    final_files = public_files(root)
    if final_files.keys() != files.keys() or any(
            sha(path) != manifest["files"][name]["sha256"] or path.stat().st_size != manifest["files"][name]["bytes"]
            for name, path in final_files.items()):
        raise Refused("Source changed during packaging; incomplete archive retained")
    manifest["archive_sha256"] = sha(output)
    atomic_json(manifest_path, manifest)
    verify(output, manifest_path)
    return {"archive": str(output), "manifest": str(manifest_path), "sha256": manifest["archive_sha256"],
            "files": len(files), "status": "archive-readback-verified"}

def verify(archive: Path, manifest: Path) -> dict:
    data = read_json(manifest)
    if (not isinstance(data, dict) or set(data) != {"schema_version", "archive_sha256", "files"}
            or type(data["schema_version"]) is not int or data["schema_version"] != 1
            or not isinstance(data["files"], dict) or not data["files"]
            or not isinstance(data["archive_sha256"], str)
            or not re.fullmatch("[a-f0-9]{64}", data["archive_sha256"])):
        raise Refused("Invalid archive manifest schema")
    for name, expected in data["files"].items():
        if (not isinstance(name, str) or not isinstance(expected, dict)
                or set(expected) != {"bytes", "sha256"} or type(expected["bytes"]) is not int
                or expected["bytes"] < 0 or not isinstance(expected["sha256"], str)
                or not re.fullmatch("[a-f0-9]{64}", expected["sha256"])):
            raise Refused("Invalid archive member manifest")
    if sha(archive) != data["archive_sha256"]:
        raise Refused("Archive SHA256 mismatch")
    with zipfile.ZipFile(archive) as zipped:
        seen = set()
        portable_names = set()
        for item in zipped.infolist():
            path = PurePosixPath(item.filename)
            if (path.is_absolute() or ".." in path.parts or "\\" in item.filename
                    or ":" in item.filename or item.filename in seen or item.is_dir()
                    or path.as_posix() != item.filename or item.filename.casefold() in portable_names
                    or any(part.endswith((".", " ")) for part in path.parts)
                    or any(re.fullmatch(r"(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?", part, re.I) for part in path.parts)):
                raise Refused("Unsafe or duplicate archive member")
            mode = item.external_attr >> 16
            if stat.S_IFMT(mode) not in (0, stat.S_IFREG):
                raise Refused("Special/link archive member")
            if item.filename not in data["files"]:
                raise Refused("Unexpected archive member")
            expected = data["files"][item.filename]
            if item.file_size != expected["bytes"] or item.file_size > 16 * 1024 * 1024:
                raise Refused("Archive member size mismatch or limit")
            raw = zipped.read(item)
            if hashlib.sha256(raw).hexdigest() != expected["sha256"]:
                raise Refused("Archive member hash mismatch")
            seen.add(item.filename)
            portable_names.add(item.filename.casefold())
        if seen != set(data["files"]):
            raise Refused("Missing archive members")
    return {"status": "archive-readback-verified", "files": len(seen), "sha256": data["archive_sha256"]}
