"""Journaled skill installation and explicit process-interruption recovery.

Does not change Hermes configuration or promise recovery from arbitrary power loss.
"""
from __future__ import annotations
import base64
import errno
from contextlib import contextmanager
import hashlib
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
import time
import uuid
from .files import Refused, atomic_bytes, atomic_json, data_root, json_bytes, ordinary, read_json, sha
from .repository import SKILLS

CURRENT_SKILLS = frozenset((*SKILLS, "visualforge", "character-motion-design", "game-design-review", "game-reference-intelligence"))


def _generated_cache(name: str) -> bool:
    """Only Python's immediate bytecode-cache namespace is noncanonical."""
    path = PurePosixPath(name)
    return path.parent.name == "__pycache__" and path.suffix in {".pyc", ".pyo"}


def _canonical_manifest(manifest: dict | None) -> dict | None:
    # Legacy receipts may include pip-generated cache hashes. Normalize for
    # comparison only; the historical receipt/pointer bytes stay unchanged.
    return {name: value for name, value in manifest.items() if not _generated_cache(name)} if manifest is not None else None


def _skill_tree(root: Path) -> dict:
    root = ordinary(root)
    if not root.is_dir():
        raise Refused("Missing skill directory: " + str(root))
    result = {}
    for path in sorted(root.rglob("*")):
        ordinary(path)  # Cache links/reparse points are refused, never concealed.
        if path.is_file():
            name = path.relative_to(root).as_posix()
            if not _generated_cache(name):
                result[name] = {"sha256": sha(path), "bytes": path.stat().st_size}
        elif not path.is_dir():
            raise Refused("Special skill file unsupported")
    return result


def _copy_ignore(directory: str, names: list[str]) -> list[str]:
    directory_path = Path(directory)
    if directory_path.name != "__pycache__":
        return []
    return [name for name in names if Path(name).suffix in {".pyc", ".pyo"}
            and (directory_path / name).is_file()]


def _darwin_identity(pid: int) -> str | None:
    """Use the native BSD-info start timestamp; partial/denied records fail closed.

    Layout/flavor: Apple XNU bsd/sys/proc_info.h, PROC_PIDTBSDINFO (3).
    MAXCOMLEN=16: Apple XNU bsd/sys/param.h. No ps/string parsing fallback.
    """
    import ctypes
    class BsdInfo(ctypes.Structure):
        _fields_ = [("prefix", ctypes.c_uint32 * 12), ("command", ctypes.c_char * 16),
                    ("name", ctypes.c_char * 32), ("counts", ctypes.c_uint32 * 5),
                    ("nice", ctypes.c_int32), ("start_seconds", ctypes.c_uint64),
                    ("start_microseconds", ctypes.c_uint64)]
    if ctypes.sizeof(BsdInfo) != 136 or BsdInfo.start_seconds.offset != 120 or BsdInfo.start_microseconds.offset != 128:
        return "unknown"
    try:
        native = ctypes.CDLL("/usr/lib/libproc.dylib", use_errno=True).proc_pidinfo
        native.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_int]
        native.restype = ctypes.c_int
        info = BsdInfo()
        ctypes.set_errno(0)
        count = native(pid, 3, 0, ctypes.byref(info), ctypes.sizeof(info))
        if count == 0 and ctypes.get_errno() == errno.ESRCH:
            return None
        if (count != ctypes.sizeof(info) or info.prefix[3] != pid or info.start_seconds == 0
                or info.start_microseconds >= 1_000_000):
            return "unknown"
        return f"{info.start_seconds}:{info.start_microseconds}"
    except (OSError, AttributeError):
        return "unknown"


def _process_identity(pid: int) -> str | None:
    if sys.platform == "darwin":
        return _darwin_identity(pid)
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes as wt
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
        kernel.OpenProcess.restype = wt.HANDLE
        kernel.GetProcessTimes.argtypes = [wt.HANDLE] + [ctypes.POINTER(wt.FILETIME)] * 4
        kernel.CloseHandle.argtypes = [wt.HANDLE]
        handle = kernel.OpenProcess(0x1000, False, pid)
        if not handle:
            return None if ctypes.get_last_error() == 87 else "unknown"
        values = [wt.FILETIME() for _ in range(4)]
        try:
            if not kernel.GetProcessTimes(handle, *(ctypes.byref(item) for item in values)):
                return "unknown"
            return str(values[0].dwHighDateTime << 32 | values[0].dwLowDateTime)
        finally:
            kernel.CloseHandle(handle)
    try:
        raw = Path(f"/proc/{pid}/stat").read_text()
        return raw[raw.rfind(")") + 2:].split()[19]
    except FileNotFoundError:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return None
        except PermissionError:
            return "unknown"
        return "unknown"
    except OSError:
        return "unknown"


def _lock_status(state: Path) -> str:
    path = ordinary(state / "install.lock")
    if not path.exists():
        return "none"
    owner_path = ordinary(path / "owner.json")
    if not owner_path.is_file() or {item.name for item in path.iterdir()} != {"owner.json"}:
        return "unknown"
    try:
        owner = read_json(owner_path)
        if (not isinstance(owner, dict) or set(owner) != {"pid", "identity"}
                or type(owner["pid"]) is not int or owner["pid"] <= 0):
            return "unknown"
        actual = _process_identity(owner["pid"])
        return "unknown" if actual == "unknown" else ("active" if actual == owner["identity"] else "stale")
    except (OSError, ValueError):
        return "unknown"


@contextmanager
def lock(root: Path):
    path = ordinary(root / "install.lock")
    try:
        path.mkdir()
    except FileExistsError as exc:
        raise Refused("Installation lock exists; inspect with recover --profile") from exc
    try:
        identity = _process_identity(os.getpid())
        if identity in (None, "unknown"):
            raise Refused("Cannot establish installation writer identity")
        atomic_json(path / "owner.json", {"pid": os.getpid(), "identity": identity})
        yield
    finally:
        (path / "owner.json").unlink(missing_ok=True)
        path.rmdir()


def _rename_once(source: Path, target: Path) -> None:
    """Native atomic exclusion, including a destination created after preflight."""
    if os.name == "nt":
        try:
            source.rename(target)  # Windows rename refuses any existing target.
        except FileExistsError as exc:
            raise Refused("Rename destination appeared before native call") from exc
        return
    import ctypes
    library = ctypes.CDLL(None, use_errno=True)
    try:
        if sys.platform.startswith("linux"):
            native = library.renameat2
            native.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
            native.restype = ctypes.c_int
            result = native(-100, os.fsencode(source), -100, os.fsencode(target), 1)  # RENAME_NOREPLACE
        elif sys.platform == "darwin":
            native = library.renamex_np
            native.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_uint]
            native.restype = ctypes.c_int
            result = native(os.fsencode(source), os.fsencode(target), 4)  # RENAME_EXCL
        else:
            raise Refused("Atomic non-replacing rename unsupported on this platform")
    except AttributeError as exc:
        raise Refused("Native atomic non-replacing rename unavailable; no unsafe fallback") from exc
    if result:
        error = ctypes.get_errno()
        if error in (errno.EEXIST, errno.ENOTEMPTY):
            raise Refused("Rename destination appeared before native call")
        if error in (errno.ENOSYS, errno.EINVAL, errno.ENOTSUP):
            raise Refused("Filesystem does not support atomic non-replacing rename; no unsafe fallback")
        raise OSError(error, os.strerror(error), str(source), str(target))


def _move(source: Path, target: Path) -> None:
    """Bounded transient sharing-denial retry; destination is never overwritten."""
    source, target = ordinary(source), ordinary(target)
    for delay in (.02, .05, .10, .20, .30, None):
        if target.exists():
            raise Refused("Rename destination already exists: " + str(target))
        try:
            _rename_once(source, target)
            return
        except PermissionError:
            if delay is None:
                raise
            time.sleep(delay)


def _current(profile: Path, state: Path, active: Path):
    pointer = ordinary(state / "active.json", mutable=True)
    if not pointer.exists():
        return None
    current = read_json(pointer)
    if not isinstance(current, dict) or current.get("profile") != str(profile):
        raise Refused("Invalid installation pointer")
    if current.get("manifest") is None:
        if current != {"id": None, "profile": str(profile), "manifest": None}:
            raise Refused("Invalid empty installation pointer")
        return None
    identity = current.get("id")
    if not isinstance(identity, str) or not re.fullmatch("[a-f0-9]{32}", identity):
        raise Refused("Invalid installation identity")
    receipt_path = ordinary(state / "attempts" / identity / "receipt.json")
    if (set(current) != {"id", "profile", "manifest", "receipt", "receipt_sha256"}
            or current.get("receipt") != str(receipt_path)
            or current.get("receipt_sha256") != sha(receipt_path)):
        raise Refused("Current installation receipt changed or escaped owned history")
    receipt = read_json(receipt_path)
    if (not isinstance(receipt, dict) or receipt.get("id") != identity
            or receipt.get("profile") != str(profile) or receipt.get("active") != str(active)
            or receipt.get("installed_manifest") != current["manifest"]
            or receipt.get("backup") != str(state / "backups" / identity)):
        raise Refused("Current receipt does not match installation pointer")
    return current


def _restore_pointer(path: Path, previous: bytes | None) -> None:
    ordinary(path, mutable=True)
    if previous is None:
        path.unlink(missing_ok=True)
    else:
        atomic_bytes(path, previous)
        if path.read_bytes() != previous:
            raise Refused("Recovery pointer readback mismatch")


def _fault(stage: str) -> None:
    """Private fault-injection test hook; no environment fault instructions."""


def _encoded(raw: bytes | None) -> str | None:
    return base64.b64encode(raw).decode("ascii") if raw is not None else None


def _decoded(raw: str | None) -> bytes | None:
    try:
        return base64.b64decode(raw, validate=True) if raw is not None else None
    except (ValueError, TypeError) as exc:
        raise Refused("Invalid journal pointer preimage") from exc


def _event(state: Path, journal: dict, stage: str) -> None:
    directory = ordinary(state / "transactions" / journal["id"])
    index = len(list(directory.glob("event-*.json")))
    path = directory / f"event-{index:04}.json"
    if path.exists():
        raise Refused("Journal event already exists")
    journal.update(stage=stage, sequence=index)
    atomic_json(path, journal)
    reference = {"journal": str(path), "sha256": sha(path)}
    atomic_json(state / "pending.json", reference)
    if read_json(state / "pending.json") != reference:
        raise Refused("Pending journal pointer readback failed")
    _fault(stage)


def _begin(state: Path, *, profile: Path, kind: str, install_id: str,
           before: dict | None, after: dict | None, old_pointer: bytes | None,
           new_pointer: dict) -> dict:
    if (state / "pending.json").exists():
        raise Refused("Interrupted transaction exists; use recover --profile")
    identity = uuid.uuid4().hex
    (state / "transactions" / identity).mkdir(parents=True, exist_ok=False)
    journal = {"schema_version": 1, "id": identity, "install_id": install_id,
               "kind": kind, "profile": str(profile), "before_manifest": before,
               "after_manifest": after, "before_pointer": _encoded(old_pointer),
               "after_pointer": _encoded(json_bytes(new_pointer)), "stage": "prepared", "sequence": 0}
    _event(state, journal, "prepared")
    return journal


def _pending(profile: Path, state: Path) -> dict | None:
    pointer = ordinary(state / "pending.json", mutable=True)
    if not pointer.exists():
        return None
    ref = read_json(pointer)
    if not isinstance(ref, dict) or set(ref) != {"journal", "sha256"}:
        raise Refused("Invalid pending journal pointer")
    path = ordinary(Path(ref["journal"]))
    if (not path.is_relative_to(state / "transactions") or path.parent.parent != state / "transactions"
            or not re.fullmatch("event-[0-9]{4}.json", path.name) or sha(path) != ref["sha256"]):
        raise Refused("Pending journal changed or escaped owned history")
    journal = read_json(path)
    fields = {"schema_version", "id", "install_id", "kind", "profile", "before_manifest",
              "after_manifest", "before_pointer", "after_pointer", "stage", "sequence"}
    if (not isinstance(journal, dict) or set(journal) != fields or journal["schema_version"] != 1
            or journal["profile"] != str(profile) or journal["kind"] not in {"install", "rollback"}
            or not isinstance(journal["id"], str) or not re.fullmatch("[a-f0-9]{32}", journal["id"])
            or not isinstance(journal["install_id"], str) or not re.fullmatch("[a-f0-9]{32}", journal["install_id"])
            or path.parent.name != journal["id"]):
        raise Refused("Invalid transaction journal identity/schema")
    _decoded(journal["before_pointer"])
    _decoded(journal["after_pointer"])
    return journal


def _manifest(path: Path) -> dict | None:
    return _skill_tree(ordinary(path)) if path.exists() else None


def _recover_transaction(profile: Path, state: Path, journal: dict, *, own_failure: bool = False) -> dict:
    active = ordinary(profile / "skills/hermes-game-workflows")
    pointer = ordinary(state / "active.json", mutable=True)
    directory = ordinary(state / "transactions" / journal["id"])
    attempt = ordinary(state / "attempts" / journal["install_id"])
    backup = ordinary(state / "backups" / journal["install_id"])
    retained = ordinary(attempt / "rolled-back-installation")
    before, after = _canonical_manifest(journal["before_manifest"]), _canonical_manifest(journal["after_manifest"])
    old_pointer, new_pointer = _decoded(journal["before_pointer"]), _decoded(journal["after_pointer"])
    pointer_bytes = pointer.read_bytes() if pointer.exists() else None
    if pointer_bytes not in (old_pointer, new_pointer) and not own_failure:
        raise Refused("Pointer has unrecognized changes; preserve manual changes before recovery")
    actual = _manifest(active)
    if journal["stage"] == "committed":
        if actual != after or pointer_bytes != new_pointer:
            raise Refused("Committed transaction drifted; recovery will not overwrite it")
        _current(profile, state, active)
        action = "finalized-committed-transaction"
    else:
        if actual is not None and actual not in (before, after):
            raise Refused("Active installation has manual/unrecognized changes; recovery refused")
        if journal["kind"] == "install":
            if before is not None and actual != before and _manifest(backup) != before:
                raise Refused("Identified previous backup missing/drifted; preserve retained history")
            if actual is not None and (before is None or actual != before):
                _event(state, journal, "recovery-retain-candidate")
                _move(active, directory / "retained-candidate")
            if before is not None and not active.exists():
                _event(state, journal, "recovery-restore-backup")
                _move(backup, active)
        else:
            if actual != before and _manifest(retained) != before:
                raise Refused("Identified retained installation missing/drifted")
            if actual is not None and actual != before:
                if backup.exists():
                    if _manifest(backup) != after:
                        raise Refused("Previous backup changed; recovery refused")
                    target = directory / "retained-previous-duplicate"
                else:
                    target = backup
                _event(state, journal, "recovery-return-previous-backup")
                _move(active, target)
            if not active.exists():
                _event(state, journal, "recovery-restore-retained-installation")
                _move(retained, active)
            elif retained.exists():
                if _manifest(retained) != before:
                    raise Refused("Retained installation changed; recovery refused")
                target = backup if before == after and after is not None and not backup.exists() else directory / "retained-installation-duplicate"
                _event(state, journal, "recovery-retain-duplicate")
                _move(retained, target)
            rollback_receipt = attempt / "rollback.json"
            if rollback_receipt.exists():
                _event(state, journal, "recovery-retain-rollback-receipt")
                _move(rollback_receipt, directory / "interrupted-rollback-receipt.json")
        _event(state, journal, "recovery-restore-pointer")
        _restore_pointer(pointer, old_pointer)
        if _manifest(active) != before or (pointer.read_bytes() if pointer.exists() else None) != old_pointer:
            raise Refused("Recovery byte readback failed; retain journal/backup for inspection")
        _current(profile, state, active)
        action = "restored-pretransaction"
    receipt_path = directory / ("recovery-" + uuid.uuid4().hex + ".json")
    receipt = {"schema_version": 1, "action": action, "profile": str(profile),
               "transaction": journal["id"], "kind": journal["kind"], "manifest": _manifest(active),
               "config_changed": False, "scope": "Process-interruption recovery; not a power-loss guarantee"}
    atomic_json(receipt_path, receipt)
    if read_json(receipt_path) != receipt:
        raise Refused("Recovery receipt readback failed")
    ordinary(state / "pending.json", mutable=True).unlink()
    return {"action": action, "receipt": str(receipt_path), "config_changed": False}


def recover(profile: Path, *, execute: bool = False) -> dict:
    """Inspect by default; execute restores only identified owned interrupted work."""
    profile = ordinary(profile)
    if not profile.is_dir():
        raise Refused("Profile must already exist")
    state = ordinary(profile / ".game-workflows")
    journal = _pending(profile, state)
    status = _lock_status(state)
    result = {"action": "recovery-plan-only", "profile": str(profile), "writer_lock": status,
              "pending_transaction": journal["id"] if journal else None,
              "stage": journal["stage"] if journal else None, "config_changed": False}
    if not execute:
        return result
    if status in {"active", "unknown"}:
        raise Refused("Cannot recover an active or unidentifiable writer lock; inspect owner")
    if not state.exists():
        return {**result, "action": "no-pending-transaction"}
    if status == "stale":
        stale = state / "install.lock"
        (stale / "owner.json").unlink()
        stale.rmdir()
    with lock(state):
        journal = _pending(profile, state)
        if journal is None:
            return {**result, "action": "recovered-stale-lock" if status == "stale" else "no-pending-transaction"}
        try:
            return _recover_transaction(profile, state, journal)
        except (OSError, ValueError) as exc:
            raise Refused("Recovery incomplete; identified backup/journal paths retained at "
                          + str(state / "transactions" / journal["id"]) + ": " + str(exc)) from exc


def plan(profile: Path, source: Path | None = None) -> dict:
    profile = ordinary(profile)
    if source is None:
        root = data_root()
        current = root / "current"
        source = current / "skills" if current.exists() else root / "skills"
        expected = CURRENT_SKILLS if current.exists() else frozenset(SKILLS)
    else:
        expected = None
    source = ordinary(source)
    manifest = _skill_tree(source)
    names = {path.parent.name for path in source.glob("*/SKILL.md")}
    if (expected is not None and names != expected) or (
        expected is None and names not in (CURRENT_SKILLS, frozenset(SKILLS))
    ):
        raise Refused("Source must contain the seven current skills or the complete legacy skill set")
    active = ordinary(profile / "skills/hermes-game-workflows")
    state = ordinary(profile / ".game-workflows")
    if (state / "pending.json").exists():
        raise Refused("Interrupted transaction exists; use recover --profile")
    current = _current(profile, state, active)
    if active.exists():
        if current is None:
            raise Refused("Destination contains unowned content; preserve it and choose another profile")
        if _canonical_manifest(current["manifest"]) != _skill_tree(active):
            raise Refused("Installed content drifted; preserve manual changes before updating")
    elif current is not None:
        raise Refused("Installation pointer exists but destination is missing")
    return {"profile": str(profile), "source": str(source), "destination": str(active),
            "files": len(manifest), "manifest": manifest, "previous": current,
            "config_changed": False, "action": "plan-only"}


def _abort(profile: Path, state: Path, failure: BaseException) -> None:
    journal = _pending(profile, state)
    try:
        if journal is not None:
            _recover_transaction(profile, state, journal, own_failure=True)
    except (OSError, ValueError) as recovery_error:
        raise Refused("Automatic recovery incomplete; backup/journal retained. Run recover --profile "
                      + str(profile) + " after inspecting " + str(state) + ": " + str(recovery_error)) from recovery_error
    raise failure


def install(profile: Path, source: Path | None = None, *, execute: bool = False) -> dict:
    proposed = plan(profile, source)
    if not execute:
        return proposed
    profile = Path(proposed["profile"])
    if not profile.is_dir():
        raise Refused("Profile must already exist; verify the intended Hermes home")
    state = ordinary(profile / ".game-workflows")
    state.mkdir(exist_ok=True)
    with lock(state):
        proposed = plan(profile, source)
        active = Path(proposed["destination"])
        active.parent.mkdir(exist_ok=True)
        identity = uuid.uuid4().hex
        attempt = state / "attempts" / identity
        attempt.mkdir(parents=True, exist_ok=False)
        staging = attempt / "staging"
        shutil.copytree(proposed["source"], staging, ignore=_copy_ignore)
        if _skill_tree(staging) != proposed["manifest"] or _skill_tree(Path(proposed["source"])) != proposed["manifest"]:
            raise Refused("Source drift or copy mismatch; staging retained")
        backup = state / "backups" / identity
        receipt_path = attempt / "receipt.json"
        receipt = {"schema_version": 1, "id": identity, "profile": str(profile), "active": str(active),
                   "installed_manifest": proposed["manifest"], "previous": proposed["previous"],
                   "backup": str(backup), "action": "installed", "config_changed": False}
        new_pointer = {"id": identity, "profile": str(profile), "manifest": proposed["manifest"],
                       "receipt": str(receipt_path), "receipt_sha256": hashlib.sha256(json_bytes(receipt)).hexdigest()}
        pointer = ordinary(state / "active.json", mutable=True)
        old_pointer = pointer.read_bytes() if pointer.exists() else None
        journal = _begin(state, profile=profile, kind="install", install_id=identity,
                         before=_canonical_manifest(proposed["previous"]["manifest"]) if proposed["previous"] else None,
                         after=proposed["manifest"], old_pointer=old_pointer, new_pointer=new_pointer)
        try:
            if active.exists():
                backup.parent.mkdir(exist_ok=True)
                _event(state, journal, "moving-previous")
                _move(active, backup)
                _fault("after-moving-previous")
            _event(state, journal, "promoting")
            _move(staging, active)
            _fault("after-promoting")
            if _skill_tree(active) != proposed["manifest"]:
                raise Refused("Promotion readback mismatch")
            _event(state, journal, "writing-receipt")
            atomic_json(receipt_path, receipt)
            _event(state, journal, "writing-pointer")
            atomic_json(pointer, new_pointer)
            _fault("after-writing-pointer")
            if read_json(pointer) != new_pointer or _current(profile, state, active) != new_pointer:
                raise Refused("Installation pointer readback mismatch")
            _event(state, journal, "committed")
            (state / "pending.json").unlink()
        except BaseException as failure:
            _abort(profile, state, failure)
        return {"action": "installed", "receipt": str(receipt_path), "files": len(proposed["manifest"]),
                "destination": str(active), "config_changed": False}


def rollback(profile: Path, receipt_path: Path, *, execute: bool = False) -> dict:
    profile = ordinary(profile)
    state = ordinary(profile / ".game-workflows")
    if (state / "pending.json").exists():
        raise Refused("Interrupted transaction exists; use recover --profile")
    receipt_path = ordinary(receipt_path)
    if not receipt_path.is_relative_to(state / "attempts"):
        raise Refused("Receipt is outside owned installation history")
    receipt = read_json(receipt_path)
    active = ordinary(profile / "skills/hermes-game-workflows")
    pointer = _current(profile, state, active)
    if (pointer is None or receipt.get("profile") != str(profile) or receipt.get("active") != str(active)
            or pointer.get("id") != receipt.get("id") or pointer.get("receipt") != str(receipt_path)
            or pointer.get("receipt_sha256") != sha(receipt_path)):
        raise Refused("Receipt does not identify current installation")
    if _skill_tree(active) != _canonical_manifest(receipt["installed_manifest"]):
        raise Refused("Installed content drifted; rollback would discard manual changes")
    backup = ordinary(Path(receipt["backup"]))
    if backup != state / "backups" / receipt["id"]:
        raise Refused("Invalid backup location")
    previous = receipt["previous"]
    if previous is not None and _skill_tree(backup) != _canonical_manifest(previous["manifest"]):
        raise Refused("Backup drifted")
    if not execute:
        return {"action": "rollback-plan-only", "destination": str(active), "has_previous": previous is not None}
    with lock(state):
        rollback(profile, receipt_path)
        retained, rollback_path = receipt_path.parent / "rolled-back-installation", receipt_path.parent / "rollback.json"
        if retained.exists() or rollback_path.exists():
            raise Refused("Rollback outputs already exist; inspect retained history")
        pointer_path = state / "active.json"
        new_pointer = previous or {"id": None, "profile": str(profile), "manifest": None}
        journal = _begin(state, profile=profile, kind="rollback", install_id=receipt["id"],
                         before=_canonical_manifest(receipt["installed_manifest"]),
                         after=_canonical_manifest(previous["manifest"]) if previous else None,
                         old_pointer=pointer_path.read_bytes(), new_pointer=new_pointer)
        try:
            _event(state, journal, "retaining-installation")
            _move(active, retained)
            _fault("after-retaining-installation")
            if previous is not None:
                _event(state, journal, "restoring-previous")
                _move(backup, active)
                _fault("after-restoring-previous")
                if _skill_tree(active) != _canonical_manifest(previous["manifest"]):
                    raise Refused("Rollback source readback mismatch")
            _event(state, journal, "writing-pointer")
            atomic_json(pointer_path, new_pointer)
            _fault("after-writing-pointer")
            if read_json(pointer_path) != new_pointer or _current(profile, state, active) != previous:
                raise Refused("Rollback pointer readback mismatch")
            rollback_receipt = {"schema_version": 1, "action": "rolled-back", "retained": str(retained),
                                "restored_previous": previous is not None}
            _event(state, journal, "writing-rollback-receipt")
            atomic_json(rollback_path, rollback_receipt)
            if read_json(rollback_path) != rollback_receipt:
                raise Refused("Rollback receipt readback mismatch")
            _event(state, journal, "committed")
            (state / "pending.json").unlink()
        except BaseException as failure:
            _abort(profile, state, failure)
    return {"action": "rolled-back", "restored_previous": previous is not None, "config_changed": False}

