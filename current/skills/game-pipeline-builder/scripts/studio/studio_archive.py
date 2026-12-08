"""Portable, verified recovery snapshots of explicitly selected working files."""

import hashlib
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile
import zipfile

from studio_files import (CHUNK, MAX_FILES, MAX_JSON, StudioError, contained,
                          file_identity, fingerprint, ignored, json_bytes, linked,
                          object_digest, promote_file, select_files, strict_json, unique_paths)


MANIFEST = "studio-snapshot.json"
MAX_BYTES = 32 * 1024**3


def output_path(value):
    path = Path(value).absolute()
    parent = path.parent.resolve(strict=True)
    candidate = parent / path.name
    if candidate.exists() or linked(candidate):
        raise StudioError(f"Output already exists: {candidate}")
    return candidate


def inside(path, root):
    return path == root or root in path.parents


def members(root, selections):
    state_files = select_files(root, [".studio"], state=True)
    names = sorted(set(select_files(root, selections)) | set(state_files))
    if len(names) > MAX_FILES:
        raise StudioError("Snapshot contains too many files")
    unique_paths(names)
    identities = fingerprint(root, names)
    for name, identity in identities.items():
        identity["executable"] = (os.name == "posix" and bool(contained(root, name).stat().st_mode & stat.S_IXUSR))
    if sum(item["bytes"] for item in identities.values()) > MAX_BYTES:
        raise StudioError("Snapshot selection exceeds 32 GiB")
    return identities


def transfer(source, destination, expected, name):
    size = 0
    digest = hashlib.sha256()
    while block := source.read(CHUNK):
        size += len(block)
        if size > expected["bytes"]:
            raise StudioError(f"Unexpected size for {name}")
        digest.update(block)
        if destination is not None:
            destination.write(block)
    if size != expected["bytes"] or digest.hexdigest() != expected["sha256"]:
        raise StudioError(f"Content hash mismatch for {name}")


def snapshot(root, config, out):
    destination = output_path(out)
    if inside(destination, root):
        raise StudioError("Place the recovery archive outside the project directory")
    files = members(root, config["recovery"])
    manifest = {"schema_version": 1, "project": config["id"], "files": files,
                "contents_sha256": object_digest(files)}
    encoded = json_bytes(manifest)
    if len(encoded) > MAX_JSON:
        raise StudioError("Snapshot manifest is too large")
    fd, pending = tempfile.mkstemp(prefix=".pending-studio-", suffix=".zip", dir=destination.parent)
    os.close(fd)
    pending = Path(pending)
    try:
        with zipfile.ZipFile(pending, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=3) as archive:
            archive.writestr(MANIFEST, encoded)
            for name, expected in files.items():
                with contained(root, name).open("rb") as source, archive.open("files/" + name, "w", force_zip64=True) as entry:
                    transfer(source, entry, expected, name)
        if members(root, config["recovery"]) != files:
            raise StudioError("Project files changed during the snapshot")
        result = verify(pending)
        promote_file(pending, destination)
        result["archive"] = str(destination)
        return result
    finally:
        pending.unlink(missing_ok=True)


def archive_manifest(archive):
    items = archive.infolist()
    names = {item.filename for item in items}
    if len(items) != len(names) or len(items) > MAX_FILES + 1 or MANIFEST not in names:
        raise StudioError("Archive contains duplicate, missing or excessive members")
    header = archive.getinfo(MANIFEST)
    if header.file_size > MAX_JSON:
        raise StudioError("Snapshot manifest is too large")
    manifest = strict_json(archive.read(header).decode("utf-8"))
    if not isinstance(manifest, dict) or manifest.get("schema_version") != 1:
        raise StudioError("Unsupported snapshot format")
    files = manifest.get("files")
    if not isinstance(files, dict) or ".studio/project.json" not in files:
        raise StudioError("Snapshot is missing project metadata")
    unique_paths(files)
    expected_names = {"files/" + name for name in files} | {MANIFEST}
    if names != expected_names:
        raise StudioError("Archive members differ from the snapshot manifest")
    total = 0
    for name, expected in files.items():
        parts = name.split("/")
        if any(ignored(part) for part in parts) or any("/".join(parts[:i]) in files for i in range(1, len(parts))):
            raise StudioError(f"Invalid file in snapshot: {name}")
        item = archive.getinfo("files/" + name)
        kind = stat.S_IFMT(item.external_attr >> 16)
        if item.is_dir() or kind not in {0, stat.S_IFREG}:
            raise StudioError(f"Special file in snapshot: {name}")
        if (not isinstance(expected, dict) or type(expected.get("bytes")) is not int or type(expected.get("executable")) is not bool
                or expected["bytes"] < 0 or expected["bytes"] != item.file_size
                or not re.fullmatch(r"[0-9a-f]{64}", str(expected.get("sha256")))):
            raise StudioError(f"Invalid member identity: {name}")
        total += expected["bytes"]
    if total > MAX_BYTES or manifest.get("contents_sha256") != object_digest(files):
        raise StudioError("Archive exceeds the size limit or its manifest identity is invalid")
    return manifest


def verify(value, *, restore_to=None, expected_sha256=None):
    source = Path(value).absolute()
    identity = file_identity(source)
    if expected_sha256 is not None and identity["sha256"] != expected_sha256:
        raise StudioError("Archive SHA-256 does not match the recorded identity")
    destination = output_path(restore_to) if restore_to is not None else None
    with zipfile.ZipFile(source, "r") as archive:
        manifest = archive_manifest(archive)
        for name, expected in manifest["files"].items():
            with archive.open("files/" + name) as entry:
                transfer(entry, None, expected, name)
        if file_identity(source) != identity:
            raise StudioError("Archive changed during verification")
        if destination is not None:
            destination.mkdir(mode=0o700)
            try:
                # The project entrypoint arrives after the rest of the contents.
                paths = sorted(manifest["files"], key=lambda path: path == ".studio/project.json")
                for name in paths:
                    target = contained(destination, name)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    expected = manifest["files"][name]
                    with archive.open("files/" + name) as entry, target.open("xb") as output:
                        transfer(entry, output, expected, name)
                    if os.name == "posix":
                        target.chmod(0o700 if expected["executable"] else 0o600)
                if file_identity(source) != identity:
                    raise StudioError("Archive changed during restore")
            except BaseException:
                # Only clean the directory reserved by this call.
                if destination.parent == destination.resolve().parent and not linked(destination):
                    shutil.rmtree(destination)
                raise
    return {"ok": True, "project": manifest["project"], "archive": str(source),
            "archive_sha256": identity["sha256"], "contents_sha256": manifest["contents_sha256"],
            "files_verified": len(manifest["files"]), "restored_to": str(destination) if destination else None}
