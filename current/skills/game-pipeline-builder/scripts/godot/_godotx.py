"""Guarded headless Godot helpers; adapted from EL4CTEO/godot-skills (MIT).
Selected engine, external guard, shared lock and disposable profile are required.
These settings select execution controls, not permission. See UPSTREAM-LICENSE.txt.
"""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time

ERR_RE = re.compile(r"^(SCRIPT ERROR|ERROR|WARNING|USER ERROR|USER WARNING|SCRIPT WARNING):\s*(.*)$")
AT_RE = re.compile(r"^\s+at:\s*(.*?)\s*\((.*?):(\d+)\)\s*$")
OUTPUT_LIMIT = 2 * 1024 * 1024


def _selected_config():
    selected = os.environ.get("GODOT_SKILLS_CONFIG")
    if not selected:
        return
    path = Path(selected)
    if not path.is_absolute() or not path.is_file() or path.stat().st_size > 32768:
        raise RuntimeError("GODOT_SKILLS_CONFIG must select a small absolute JSON config")
    config = json.loads(path.read_text("utf-8"))
    if config.get("host") != socket.gethostname():
        raise RuntimeError("Selected Godot job config belongs to another host")
    allowed = {"GODOT_EXE", "GODOT_SKILLS_ENGINE_SHA256", "GODOT_SKILLS_GUARD",
               "GODOT_SKILLS_PROFILE", "GODOT_SKILLS_CACHE", "GODOT_SKILLS_LOCK"}
    values = config.get("environment")
    if not isinstance(values, dict) or set(values) != allowed or any(not isinstance(v, str) for v in values.values()):
        raise RuntimeError("Invalid selected Godot job configuration")
    for key, value in values.items():
        os.environ.setdefault(key, value)


def emit(obj, code=None):
    print(json.dumps(obj, separators=(",", ":"), ensure_ascii=False, default=str))
    if code is not None:
        raise SystemExit(code)


def _suspension_check(project=None, cwd=None):
    for item in (Path(__file__), Path.cwd(), Path(project) if project else Path.cwd(), Path(cwd) if cwd else Path.cwd()):
        item = item.resolve()
        for parent in (item, *item.parents):
            for relative in ("tools/qa/LOCAL_EXECUTION_SUSPENDED", "LOCAL_EXECUTION_SUSPENDED"):
                if (parent / relative).is_file():
                    raise RuntimeError("Engine execution suspended: " + str(parent / relative))


def _required_path(name, *, file=False):
    raw = os.environ.get(name)
    if not raw or not Path(raw).is_absolute():
        raise RuntimeError(name + " must select an absolute path")
    path = Path(raw).resolve(strict=True)
    if file and not path.is_file():
        raise RuntimeError(name + " must select a file")
    return path


def find_godot():
    _selected_config()
    raw = os.environ.get("GODOT_EXE", "")
    return str(Path(raw).resolve()) if raw and Path(raw).is_absolute() and Path(raw).is_file() else None


def godot_or_exit():
    try:
        exe = find_godot()
    except (RuntimeError, OSError, ValueError) as error:
        emit({"ok": False, "error": str(error)}, 2)
    if not exe:
        emit({"ok": False, "error": "Set GODOT_EXE to the selected absolute engine path"}, 2)
    return exe


def _hash_stream(source):
    digest = hashlib.sha256()
    for chunk in iter(lambda: source.read(1024 * 1024), b""):
        digest.update(chunk)
    return digest.hexdigest()


def _controls(exe, command, project, cwd=None):
    _suspension_check(project, cwd)
    if os.name != "posix":
        raise RuntimeError("Engine helper execution requires the qualified POSIX runner; text inspection remains portable")
    expected = os.environ.get("GODOT_SKILLS_ENGINE_SHA256", "")
    if not re.fullmatch(r"[0-9a-fA-F]{64}", expected):
        raise RuntimeError("GODOT_SKILLS_ENGINE_SHA256 must pin the selected executable")
    with open(exe, "rb") as source:
        checksum = _hash_stream(source)
    if checksum != expected.lower():
        raise RuntimeError("Selected engine checksum mismatch")
    guard_path = _required_path("GODOT_SKILLS_GUARD", file=True)
    spec = importlib.util.spec_from_file_location("_selected_godot_execution_guard", guard_path)
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(guard_path.parent))
    try:
        spec.loader.exec_module(module)
        module.guard_engine_launch(command, allowed=False, purpose="Hermes Godot technical helper")
    finally:
        sys.path.pop(0)
    profile = _required_path("GODOT_SKILLS_PROFILE")
    if not profile.is_dir() or profile in (Path.home().resolve(), Path.cwd().resolve()):
        raise RuntimeError("Select a separate disposable Godot profile directory")
    if not (profile / ".godot-skills-profile").is_file():
        raise RuntimeError("Disposable profile lacks .godot-skills-profile marker")
    lock_raw = os.environ.get("GODOT_SKILLS_LOCK", "")
    if not lock_raw or not Path(lock_raw).is_absolute() or not Path(lock_raw).parent.is_dir():
        raise RuntimeError("GODOT_SKILLS_LOCK must select the coordinator's shared lock")
    return profile, Path(lock_raw), checksum


def _acquire(lock):
    deadline = time.monotonic() + 5
    while True:
        try:
            if os.name == "nt":
                import msvcrt
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return
        except (BlockingIOError, OSError):
            if time.monotonic() >= deadline:
                raise RuntimeError("Shared engine lock is busy; no engine was launched")
            time.sleep(0.05)


def _stop_group(process):
    if os.name == "nt":
        if process.poll() is None:
            subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                           capture_output=True, timeout=10)
    else:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    if process.poll() is None:
        process.wait(timeout=10)


def run(args, project=None, timeout=120, headless=True, exe=None, cwd=None):
    """Run one guarded, serialized, isolated headless engine with bounded logs."""
    command = []
    launched = False
    try:
        if not headless or not 0 < timeout <= 600:
            raise RuntimeError("Helpers require headless execution and a timeout in (0, 600]")
        selected = exe or find_godot()
        if not selected:
            raise RuntimeError("Set GODOT_EXE to the selected absolute engine path")
        exe = str(Path(selected).resolve(strict=True))
        command = [exe, "--headless", "--audio-driver", "Dummy"]
        if project:
            command += ["--path", str(Path(project).resolve(strict=True))]
        command += [str(arg) for arg in args]
        profile, lock_path, checksum = _controls(exe, command, project, cwd)
        with lock_path.open("a+b") as lock:
            _acquire(lock)
            # Authorization and the pin may have changed while another owner held the lock.
            _controls(exe, command, project, cwd)
            call = Path(tempfile.mkdtemp(prefix="engine-", dir=profile))
            call.chmod(0o700)
            env = os.environ.copy()
            env.pop("GODOT_USER_DATA_DIR", None)
            for name, folder in {"HOME": "home", "USERPROFILE": "home", "APPDATA": "roaming",
                                 "LOCALAPPDATA": "local", "XDG_DATA_HOME": "data",
                                 "XDG_CONFIG_HOME": "config", "XDG_CACHE_HOME": "cache",
                                 "TMPDIR": "tmp", "TMP": "tmp", "TEMP": "tmp"}.items():
                dest = call / folder
                dest.mkdir(exist_ok=True)
                env[name] = str(dest)
            started = time.monotonic()
            timed_out = False
            overflow = threading.Event()
            reader_errors = []
            def collect(stream, destination):
                used = 0
                try:
                    while True:
                        chunk = stream.read(65536)
                        if not chunk:
                            break
                        remaining = max(0, OUTPUT_LIMIT - used)
                        destination.write(chunk[:remaining])
                        used += len(chunk)
                        if used > OUTPUT_LIMIT:
                            overflow.set()
                except Exception as error:
                    reader_errors.append(str(error))
                    overflow.set()
                finally:
                    stream.close()
            with (call / "stdout.log").open("wb") as out, (call / "stderr.log").open("wb") as err:
                process = subprocess.Popen(command, cwd=str(cwd or project or call), env=env,
                                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                           start_new_session=os.name != "nt",
                                           creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0)
                launched = True
                readers = [threading.Thread(target=collect, args=(stream, dest), daemon=True)
                           for stream, dest in ((process.stdout, out), (process.stderr, err))]
                for thread in readers:
                    thread.start()
                try:
                    while process.poll() is None and not overflow.is_set():
                        if time.monotonic() - started >= timeout:
                            timed_out = True
                            break
                        overflow.wait(0.02)
                finally:
                    _stop_group(process)
                    for thread in readers:
                        thread.join(timeout=5)
                    if any(thread.is_alive() for thread in readers):
                        raise RuntimeError("Output readers did not close after owned-process cleanup")
                if reader_errors:
                    raise RuntimeError("Engine log capture failed: " + "; ".join(reader_errors))
            contents = {}
            truncated = overflow.is_set()
            for key, name in (("out", "stdout.log"), ("err", "stderr.log")):
                path = call / name
                size = path.stat().st_size
                truncated = truncated or size > OUTPUT_LIMIT
                with path.open("rb") as source:
                    source.seek(max(0, size - OUTPUT_LIMIT))
                    contents[key] = source.read(OUTPUT_LIMIT).decode("utf-8", "replace")
            rc = 124 if timed_out else (126 if truncated else process.returncode)
            result = {"rc": rc, **contents, "cmd": command, "timeout": timed_out,
                      "truncated": truncated, "logs": str(call), "engine_sha256": checksum,
                      "seconds": round(time.monotonic() - started, 3)}
            if timed_out:
                result["err"] = "timeout after %ss\n" % timeout + result["err"]
            (call / "result.json").write_text(json.dumps({k: v for k, v in result.items() if k not in ("out", "err")}, indent=2))
            return result
    except (RuntimeError, OSError, SystemExit, ValueError, subprocess.TimeoutExpired) as error:
        return {"rc": 125, "out": "", "err": str(error), "cmd": command,
                "blocked": not launched, "launched": launched, "runner_failed": launched}


def version(exe):
    result = run(["--version"], exe=exe, timeout=30)
    if result["rc"]:
        raise RuntimeError(result["err"] or "Engine version check failed")
    lines = result["out"].strip().splitlines()
    if not lines:
        raise RuntimeError("Engine returned no version")
    return lines[-1]


def is_mono(exe):
    return "mono" in version(exe) or "mono" in Path(exe).name.lower()


def find_project(start="."):
    path = Path(start).resolve()
    if path.is_file():
        path = path.parent
    return next((item for item in (path, *path.parents) if (item / "project.godot").is_file()), None)


def project_or_exit(start="."):
    project = find_project(start)
    if project is None:
        emit({"ok": False, "error": "No project.godot at or above " + str(start)}, 2)
    return project


def parse_messages(text, keep_engine=True):
    # Engine C++ locations can also identify real failures; keep them.
    messages, current = [], None
    for line in text.splitlines():
        match = ERR_RE.match(line)
        if match:
            current = {"type": match.group(1).lower().replace(" ", "_"), "msg": match.group(2)}
            messages.append(current)
        else:
            location = AT_RE.match(line)
            if location and current is not None:
                current.update(file=location.group(2), line=int(location.group(3)))
                current = None
    return messages


def cache_dir():
    raw = os.environ.get("GODOT_SKILLS_CACHE")
    if not raw or not Path(raw).is_absolute():
        raise RuntimeError("Set GODOT_SKILLS_CACHE to a selected disposable cache directory")
    path = Path(raw)
    path.mkdir(parents=True, exist_ok=True)
    return path


def res_path(project, path):
    if str(path).startswith("res://"):
        return str(path)
    return "res://" + Path(path).resolve().relative_to(Path(project).resolve()).as_posix()


def runner(script_file, name):
    return str(Path(script_file).resolve().parent / name)

