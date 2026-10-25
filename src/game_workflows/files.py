"""Small, strict file primitives for owned toolkit outputs."""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path
import stat
import uuid

class Refused(ValueError):
    pass

def ordinary(path: Path, *, mutable: bool = False) -> Path:
    path = Path(path).absolute()
    for item in (path, *path.parents):
        if item.exists() or item.is_symlink():
            info = item.lstat()
            if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
                raise Refused("Linked/reparse paths are unsupported: " + str(item))
    if mutable and path.is_file() and path.stat().st_nlink != 1:
        raise Refused("Hardlinked mutable file is unsupported")
    return path

def read_json(path: Path):
    def pairs(items):
        data = {}
        for key, value in items:
            if key in data:
                raise Refused("Duplicate JSON key: " + key)
            data[key] = value
        return data
    return json.loads(ordinary(path).read_text(encoding="utf-8"), object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(Refused("Nonfinite JSON")))

def json_bytes(data) -> bytes:
    return (json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def atomic_bytes(path: Path, data: bytes) -> None:
    path = Path(path)
    ordinary(path, mutable=True)
    temp = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
    try:
        with temp.open("xb") as stream:
            stream.write(data); stream.flush(); os.fsync(stream.fileno())
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def atomic_json(path: Path, data) -> None:
    atomic_bytes(path, json_bytes(data))

def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with ordinary(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()

def tree(root: Path) -> dict[str, dict]:
    ordinary(root)
    if not root.is_dir():
        raise Refused("Missing directory: " + str(root))
    result = {}
    for path in sorted(root.rglob("*")):
        ordinary(path)
        if path.is_file():
            result[path.relative_to(root).as_posix()] = {"sha256": sha(path), "bytes": path.stat().st_size}
        elif not path.is_dir():
            raise Refused("Special file unsupported")
    return result

def data_root() -> Path:
    source = Path(__file__).resolve().parents[2]
    if ((source / "src/game_workflows/files.py").resolve() == Path(__file__).resolve()
            and (source / "pyproject.toml").is_file()
            and (source / "skills/game-dev-workstream/SKILL.md").is_file()):
        return ordinary(source)
    bundled = Path(__file__).parent / "data"
    if not (bundled / "skills").is_dir():
        raise Refused("Bundled skills missing; reinstall the package")
    return ordinary(bundled)
