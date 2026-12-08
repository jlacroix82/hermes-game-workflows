"""Project-contained file selection, content identities and local record writes."""

import contextlib
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import tempfile
import unicodedata


CHUNK = 1024 * 1024
MAX_JSON = 16 * CHUNK
MAX_FILES = 50000
WINDOWS_NAMES = {"CON", "PRN", "AUX", "NUL", *[f"COM{i}" for i in range(1, 10)],
                 *[f"LPT{i}" for i in range(1, 10)]}


class StudioError(ValueError):
    pass


def plain(value, label):
    if not isinstance(value, str) or not value.strip() or len(value) > 4000:
        raise StudioError(f"{label} must contain 1–4000 characters")
    return value.strip()


def identifier(value, label="ID"):
    if not isinstance(value, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", value):
        raise StudioError(f"{label} must use lowercase letters, digits and hyphens")
    relpath(value)
    return value


def relpath(value):
    if not isinstance(value, str) or not value or len(value) > 1024:
        raise StudioError(f"Invalid relative path: {value!r}")
    parts = value.split("/")
    if any(not part or part in {".", ".."} or part.endswith((" ", "."))
           or part.split(".", 1)[0].upper() in WINDOWS_NAMES
           or any(ord(c) < 32 or c in '<>:"\\|?*' for c in part) for part in parts):
        raise StudioError(f"Invalid relative path: {value!r}")
    return value


def linked(path):
    return path.is_symlink() or getattr(path, "is_junction", lambda: False)()


def contained(root, name):
    path = root
    for part in relpath(name).split("/"):
        path = path / part
        if linked(path):
            raise StudioError(f"Linked path is outside the supported selection: {name}")
    return path


def ignored(name):
    lowered = name.casefold()
    return (lowered in {".git", ".godot", "__pycache__", ".ds_store"}
            or lowered == ".env" or lowered.startswith(".env.")
            or lowered.endswith((".pfx", ".p12", ".key", ".keystore", ".jks")))


def unique_paths(names):
    seen = {}
    for name in names:
        relpath(name)
        # Record each ancestor's spelling, even if it is not a file entry.
        parts = name.split("/")
        for i in range(1, len(parts) + 1):
            prefix = "/".join(parts[:i])
            folded = unicodedata.normalize("NFC", prefix).casefold()
            prior = seen.setdefault(folded, prefix)
            if prefix != prior:
                raise StudioError(f"File names collide on a case-insensitive filesystem: {prior}, {prefix}")


def select_files(root, selections, *, state=False):
    files = set()
    if not isinstance(selections, list) or not selections:
        raise StudioError("Select at least one file or directory")
    for name in selections:
        path = contained(root, name)
        if any(ignored(part) for part in name.split("/")) or (not state and name.split("/")[0].casefold() == ".studio"):
            raise StudioError(f"Selection contains project metadata, a cache or a private key: {name}")
        if path.is_file():
            files.add(name)
        elif path.is_dir():
            for directory, subdirs, filenames in os.walk(path, followlinks=False):
                base = Path(directory)
                subdirs[:] = sorted(d for d in subdirs if not ignored(d) and d.casefold() != ".studio")
                for child in [*(base / d for d in subdirs), *(base / f for f in filenames if not ignored(f))]:
                    if linked(child):
                        raise StudioError(f"Linked path in selection: {child.relative_to(root).as_posix()}")
                for file in filenames:
                    if not ignored(file) and file not in {".write.lock"} and not file.startswith(".pending-"):
                        files.add((base / file).relative_to(root).as_posix())
        else:
            raise StudioError(f"Selected input is missing: {name}")
        if len(files) > MAX_FILES:
            raise StudioError(f"Selection exceeds {MAX_FILES} files")
    unique_paths(files)
    return sorted(files)


def digest_stream(stream):
    digest = hashlib.sha256()
    size = 0
    for block in iter(lambda: stream.read(CHUNK), b""):
        digest.update(block)
        size += len(block)
    return {"bytes": size, "sha256": digest.hexdigest()}


def file_identity(path, *, require_hydrated=True):
    if linked(path) or not path.is_file():
        raise StudioError(f"Expected an ordinary file: {path.name}")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        if not stat.S_ISREG(before.st_mode):
            raise StudioError(f"Expected a regular file: {path.name}")
        if require_hydrated and before.st_size < 1024:
            first = stream.read(1024)
            if first.startswith(b"version https://git-lfs.github.com/spec/v1\n") or first.startswith(b"version https://git-lfs.github.com/spec/v1\r\n"):
                raise StudioError(f"Git LFS file needs its original content: {path.name}")
            stream.seek(0)
        identity = digest_stream(stream)
        after = os.fstat(stream.fileno())
    final = path.stat()
    keys = lambda item: (item.st_size, item.st_mtime_ns, item.st_ctime_ns, item.st_ino, item.st_dev)
    if keys(before) != keys(after) or keys(after) != keys(final) or identity["bytes"] != final.st_size:
        raise StudioError(f"Input changed while hashing: {path.name}")
    return identity


def fingerprint(root, names):
    return {name: file_identity(contained(root, name)) for name in names}


def json_bytes(data):
    return (json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def object_digest(data):
    return hashlib.sha256(json_bytes(data)).hexdigest()


def strict_json(data):
    def keys(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise StudioError(f"Duplicate JSON field: {key}")
            result[key] = value
        return result

    def nonfinite(value):
        raise StudioError(f"Invalid JSON number: {value}")

    return json.loads(data, object_pairs_hook=keys, parse_constant=nonfinite)


def load_object(path):
    if linked(path) or not path.is_file():
        raise StudioError(f"Missing JSON file: {path.name}")
    with path.open("rb") as stream:
        data = stream.read(MAX_JSON + 1)
    if len(data) > MAX_JSON:
        raise StudioError(f"JSON file is too large: {path.name}")
    try:
        result = strict_json(data.decode("utf-8-sig"))
    except (UnicodeDecodeError, ValueError) as error:
        raise StudioError(f"Invalid JSON in {path.name}: {error}") from error
    if not isinstance(result, dict):
        raise StudioError(f"Expected a JSON object in {path.name}")
    return result


def write_new(path, data):
    """Write new records without replacing any existing path."""
    fd, staged = tempfile.mkstemp(prefix=".pending-", dir=path.parent)
    staged = Path(staged)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        promote_file(staged, path)
    finally:
        staged.unlink(missing_ok=True)


def promote_file(staged, path):
    if os.name == "nt":
        os.rename(staged, path)
    else:
        os.link(staged, path)


@contextlib.contextmanager
def writer(state):
    path = state / ".write.lock"
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as error:
        raise StudioError("Another Studio writer is active. Check .studio/.write.lock if a previous writer stopped abruptly.") from error
    try:
        with os.fdopen(fd, "w") as handle:
            handle.write(str(os.getpid()))
        yield
    finally:
        path.unlink()
