#!/usr/bin/env python3
"""Plan, install or verify one owned, hash-locked Blender MCP environment.

This deliberately does not install uv/Python/Blender, edit an MCP configuration,
start an application or accept arbitrary requirements-file directives.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time


OWNER = "isolated-blender-mcp-bootstrap-v1"
RECEIPT = ".bootstrap-accepted.json"
ENV_MARKER = ".bootstrap-owned.json"
ROOT_MARKER = ".bootstrap-root.json"
FIELDS = {
    "schema_version", "owned_root", "environment_name", "uv_executable",
    "python_executable", "requirements_lock", "requirements_sha256",
    "addon_resource", "addon_sha256",
}
PACKAGE = "mcp-for-blender"
VERSION = "2.2.4"


def fail(message: str) -> None:
    raise ValueError(message)


def digest(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest() if hasattr(hashlib, "file_digest") else _digest(handle)


def _digest(handle) -> str:
    value = hashlib.sha256()
    for chunk in iter(lambda: handle.read(1024 * 1024), b""):
        value.update(chunk)
    return value.hexdigest()


def canonical(value) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


def write_new(path: Path, value) -> None:
    with path.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(value, handle, indent=2, sort_keys=True)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())


def normalized(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def locked_packages(path: Path) -> dict[str, str]:
    # uv pip compile --generate-hashes output: comments plus pinned requirements
    # and SHA256 continuations. Refuse includes, editable/URL installs and options.
    logical = []
    current = ""
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        continued = line.endswith("\\")
        current += " " + (line[:-1].strip() if continued else line)
        if not continued:
            logical.append(current.strip())
            current = ""
    if current:
        fail("Requirements lock ends with an incomplete continuation")
    result = {}
    for line in logical:
        match = re.fullmatch(r"([A-Za-z0-9][A-Za-z0-9_.-]*)==([^\s;]+)((?:\s+--hash=sha256:[0-9a-fA-F]{64})+)", line)
        if not match:
            fail("Requirements lock must contain only exact package pins and SHA256 hashes; no directives, URLs or markers")
        name = normalized(match.group(1))
        if name in result:
            fail("Requirements lock has a duplicate package pin: " + name)
        result[name] = match.group(2)
    if result.get(PACKAGE) != VERSION:
        fail("Requirements lock must select mcp-for-blender==2.2.4")
    mcp_pin = re.fullmatch(r"1\.(\d+)(?:\.\d+)?", result.get("mcp", ""))
    if not mcp_pin or int(mcp_pin.group(1)) < 26:
        fail("This bridge recipe requires an explicitly hash-locked stable MCP >=1.26,<2 package")
    if "jsonschema" not in result:
        fail("This recipe includes the probe and requires a hash-locked jsonschema package")
    return result


def absolute_file(value: str, field: str, *, resolve: bool = True) -> Path:
    if not isinstance(value, str) or not value or not Path(value).is_absolute():
        fail(field + " must be an absolute path")
    path = Path(value)
    if not path.is_file():
        fail(field + " must name an existing file")
    # Keep executable symlink argv[0] semantics (for example /snap/bin/uv).
    return path.resolve() if resolve else path.absolute()


def request(path: Path):
    spec = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(spec, dict) or set(spec) != FIELDS:
        fail("Request fields must be exactly: " + ", ".join(sorted(FIELDS)))
    if spec["schema_version"] != 1:
        fail("Unsupported schema_version")
    if not isinstance(spec["environment_name"], str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", spec["environment_name"]):
        fail("environment_name must be one plain versioned directory name")
    if spec["environment_name"] in {".", ".."}:
        fail("Invalid environment_name")
    if spec["environment_name"].endswith(".") or spec["environment_name"].split(".")[0].upper() in {"CON", "PRN", "AUX", "NUL", *("COM"+str(i) for i in range(1,10)), *("LPT"+str(i) for i in range(1,10))}:
        fail("environment_name must also be a portable Windows directory name")
    if not isinstance(spec["owned_root"], str) or not Path(spec["owned_root"]).is_absolute():
        fail("owned_root must be absolute")
    if Path(spec["owned_root"]).is_symlink():
        fail("owned_root cannot be a symlink")
    root = Path(spec["owned_root"]).resolve()
    if root == Path(root.anchor):
        fail("owned_root cannot be a filesystem root")
    env = root / spec["environment_name"]
    if env.is_symlink():
        fail("Environment destination cannot be a symlink")
    uv = absolute_file(spec["uv_executable"], "uv_executable", resolve=False)
    py = absolute_file(spec["python_executable"], "python_executable", resolve=False)
    lock = absolute_file(spec["requirements_lock"], "requirements_lock")
    for key in ("requirements_sha256", "addon_sha256"):
        if not isinstance(spec[key], str) or not re.fullmatch(r"[0-9a-fA-F]{64}", spec[key]):
            fail(key + " must be a SHA256 hex digest")
        spec[key] = spec[key].lower()
    if digest(lock) != spec["requirements_sha256"]:
        fail("Requirements lock SHA256 mismatch")
    addon = spec["addon_resource"]
    if not isinstance(addon, str) or not addon or "\\" in addon or Path(addon).is_absolute() or ".." in addon.split("/"):
        fail("addon_resource must be a distribution-relative POSIX path")
    if addon != "blender_mcp/bundled/addon.py":
        fail("This 2.2.4 recipe accepts only its matching bundled addon")
    packages = locked_packages(lock)
    spec.update(owned_root=str(root), uv_executable=str(uv), python_executable=str(py), requirements_lock=str(lock))
    identity = hashlib.sha256(canonical(spec)).hexdigest()
    return spec, root, env, uv, py, lock, packages, identity


def check_root(root: Path) -> None:
    if not root.exists():
        return
    if not root.is_dir() or root.is_symlink():
        fail("owned_root must be a real directory")
    marker = root / ROOT_MARKER
    if not marker.is_file() or json.loads(marker.read_text(encoding="utf-8")) != {"owner": OWNER, "schema_version": 1}:
        fail("Existing owned_root is unrecognized; select a new dedicated directory")


def read_existing(env: Path, identity: str, lock_sha256: str):
    if not env.exists():
        return None
    if not env.is_dir() or env.is_symlink():
        fail("Existing environment is not an owned directory")
    marker = env / ENV_MARKER
    accepted = env / RECEIPT
    if not marker.is_file() or not accepted.is_file():
        fail("Existing/manual/incomplete destination is not reusable; preserve it and choose a new environment_name")
    owner = json.loads(marker.read_text(encoding="utf-8"))
    receipt = json.loads(accepted.read_text(encoding="utf-8"))
    if owner != {"owner": OWNER, "request_sha256": identity} or receipt.get("owner") != OWNER or receipt.get("request_sha256") != identity or receipt.get("status") != "accepted":
        fail("Existing environment belongs to another or changed request; refusing to overwrite")
    copied_lock = env / ".bootstrap-requirements.txt"
    if not copied_lock.is_file() or digest(copied_lock) != lock_sha256:
        fail("Accepted environment's copied requirements lock changed; refusing to reuse")
    return receipt


def env_python(env: Path) -> Path:
    return env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def stop_owned(child) -> None:
    if os.name == "nt":
        subprocess.run(["taskkill", "/PID", str(child.pid), "/T", "/F"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10, check=False)
    else:
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass


def run(argv: list[str], deadline: float, logs: list[dict], environment: dict) -> str:
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError("Setup deadline exhausted")
    kwargs = {"start_new_session": True} if os.name != "nt" else {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP}
    child = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", env=environment, **kwargs)
    started = time.monotonic()
    try:
        stdout, stderr = child.communicate(timeout=remaining)
    except subprocess.TimeoutExpired:
        stop_owned(child)
        stdout, stderr = child.communicate(timeout=10)
        logs.append({"argv": argv, "timeout": True, "stdout": stdout, "stderr": stderr})
        raise TimeoutError("Owned setup subprocess exceeded its deadline")
    except BaseException:
        stop_owned(child)
        stdout, stderr = child.communicate(timeout=10)
        logs.append({"argv": argv, "interrupted": True, "stdout": stdout, "stderr": stderr})
        raise
    logs.append({"argv": argv, "returncode": child.returncode, "duration_seconds": round(time.monotonic() - started, 3), "stdout": stdout, "stderr": stderr})
    if child.returncode:
        fail("Setup subprocess failed; raw diagnostics are preserved in the failure receipt")
    return stdout


SMOKE = r'''
import hashlib, importlib.metadata as md, json, pathlib, re, sys
import mcp, jsonschema
env = pathlib.Path(sys.prefix).resolve()
assert sys.version_info >= (3,10), "Python >=3.10 required"
def norm(s): return re.sub(r"[-_.]+", "-", s).lower()
def sha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024), b""): h.update(b)
    return h.hexdigest()
inventory=[]
for d in md.distributions():
    name=norm(d.metadata["Name"])
    assert d.files is not None, "Installed distribution lacks file inventory: "+name
    files=[]
    for rel in d.files:
        if str(rel).endswith(".pyc"): continue
        p=pathlib.Path(d.locate_file(rel)).resolve()
        assert p.is_relative_to(env), "Distribution file escapes environment: "+name
        assert p.is_file(), "Installed distribution file is missing: "+str(rel)
        files.append([p.relative_to(env).as_posix(),sha(p)])
    files.sort()
    payload=json.dumps(files,separators=(",",":"),ensure_ascii=True).encode()
    inventory.append({"name":name,"version":d.version,"file_count":len(files),"files_sha256":hashlib.sha256(payload).hexdigest()})
inventory.sort(key=lambda x:x["name"])
assert len({x["name"] for x in inventory})==len(inventory), "Duplicate installed distribution"
d=md.distribution("mcp-for-blender")
addon=pathlib.Path(d.locate_file(sys.argv[1])).resolve()
assert addon.is_relative_to(env) and addon.is_file(), "Missing bundled addon"
assert d.version=="2.2.4", "Unexpected Blender MCP version"
mcp_pin=re.fullmatch(r"1\.(\d+)(?:\.\d+)?",md.version("mcp"))
assert mcp_pin and int(mcp_pin.group(1))>=26, "Bridge requires stable MCP >=1.26,<2"
ep=[e for e in d.entry_points if e.group=="console_scripts"]
assert ep, "Missing bridge console entry point"
print(json.dumps({"python_version":sys.version.split()[0],"inventory":inventory,"addon_resource":sys.argv[1],"addon_sha256":sha(addon),"entry_points":[{"name":e.name,"value":e.value} for e in ep]},sort_keys=True))
'''


def inspect(env: Path, spec: dict, packages: dict, deadline: float, logs: list, environment: dict):
    executable = env_python(env)
    if not executable.is_file():
        fail("Owned environment Python is missing")
    observed = json.loads(run([str(executable), "-I", "-B", "-c", SMOKE, spec["addon_resource"]], deadline, logs, environment))
    actual = {row["name"]: row["version"] for row in observed["inventory"]}
    if actual != packages:
        fail("Installed package inventory differs from the supplied lock")
    if observed["addon_sha256"] != spec["addon_sha256"]:
        fail("Installed bundled addon SHA256 mismatch")
    return observed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("plan", "apply", "verify"))
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--timeout", type=float, default=300)
    args = parser.parse_args()
    if not 1 <= args.timeout <= 1800:
        fail("timeout must be between 1 and 1800 seconds")
    spec, root, env, uv, py, lock, packages, identity = request(args.request)
    check_root(root)
    prior = read_existing(env, identity, spec["requirements_sha256"])
    if args.mode == "plan":
        print(json.dumps({"mode": "plan", "writes": False, "subprocesses": False, "request_sha256": identity, "environment": str(env), "existing_accepted_receipt": prior is not None, "operation": "verify_existing" if prior else "create_new", "packages": packages, "requirements_sha256": spec["requirements_sha256"], "addon_sha256": spec["addon_sha256"]}, indent=2, sort_keys=True))
        return 0
    if args.mode == "verify" and prior is None:
        fail("No accepted environment exists to verify")
    deadline = time.monotonic() + args.timeout
    logs = []
    child_env = dict(os.environ)
    child_env.update(PYTHONDONTWRITEBYTECODE="1", UV_NO_PROGRESS="1", UV_PYTHON_DOWNLOADS="never", BLENDER_MCP_DISABLE_TELEMETRY="1", BLENDER_MCP_SAFE_MODE="1")
    # Verification is offline and read-only: only environment Python and metadata.
    if prior is not None:
        observed = inspect(env, spec, packages, deadline, logs, child_env)
        if observed != prior.get("observed"):
            fail("Accepted installed files, runtime, entry points or addon changed; preserving the environment")
        print(json.dumps({"mode": args.mode, "status": "verified_reuse", "network": False, "environment": str(env), "accepted_receipt": str(env / RECEIPT), "request_sha256": identity}, indent=2, sort_keys=True))
        return 0
    # A new dedicated root is the only unmarked directory this helper creates.
    if not root.exists():
        root.mkdir(parents=True)
        write_new(root / ROOT_MARKER, {"owner": OWNER, "schema_version": 1})
    check_root(root)
    apply_lock = root / ".setup.lock"
    try:
        fd = os.open(str(apply_lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        fail("Another setup owns this root or left an interruption marker; inspect before retrying")
    os.close(fd)
    try:
        if env.exists():
            fail("Destination appeared after planning; refusing to overwrite")
        child_env["UV_CACHE_DIR"] = str(root / ".uv-cache")
        run([str(uv), "--no-config", "venv", "--python", str(py), str(env)], deadline, logs, child_env)
        write_new(env / ENV_MARKER, {"owner": OWNER, "request_sha256": identity})
        # Keep an immutable copy so later source-lock edits cannot be mistaken for
        # the lock that produced this environment.
        copied_lock = env / ".bootstrap-requirements.txt"
        with copied_lock.open("xb") as handle:
            handle.write(lock.read_bytes())
        if digest(copied_lock) != spec["requirements_sha256"]:
            fail("Copied requirements lock changed before installation")
        run([str(uv), "--no-config", "pip", "sync", "--python", str(env_python(env)), "--require-hashes", str(copied_lock)], deadline, logs, child_env)
        observed = inspect(env, spec, packages, deadline, logs, child_env)
        receipt = {"schema_version": 1, "owner": OWNER, "status": "accepted", "created_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "request_sha256": identity, "request": spec, "observed": observed, "setup_processes": logs, "scope": "isolated Python bridge only; no application launch or MCP configuration change"}
        write_new(env / RECEIPT, receipt)
        print(json.dumps({"status": "accepted_new", "environment": str(env), "accepted_receipt": str(env / RECEIPT), "request_sha256": identity}, indent=2, sort_keys=True))
        return 0
    except BaseException as exc:
        # No promotion or accepted receipt occurs on failure. Keep partial owned
        # bytes and diagnostics for review; choose a new name for a later attempt.
        failure = {"owner": OWNER, "status": "failed", "request_sha256": identity, "error": type(exc).__name__ + ": " + str(exc), "setup_processes": logs}
        failure_path = root / ("failure-" + spec["environment_name"] + "-" + str(time.time_ns()) + ".json")
        write_new(failure_path, failure)
        raise
    finally:
        apply_lock.unlink(missing_ok=True)


if __name__ == "__main__":
    def interrupted(signum, frame):
        raise SystemExit(128 + signum)
    signal.signal(signal.SIGTERM, interrupted)
    try:
        raise SystemExit(main())
    except (ValueError, OSError, TimeoutError, json.JSONDecodeError) as error:
        print(json.dumps({"status": "failed", "error": str(error)}, sort_keys=True), file=sys.stderr)
        raise SystemExit(2)
