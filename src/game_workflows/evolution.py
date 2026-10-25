"""Bounded, evidence-driven candidate evaluation for trusted local Python workers.

This coordinates experiments; it is deliberately NOT a code execution sandbox.
Workers must already be trusted and authorized to run on the selected host.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time
import uuid
from typing import Any


class EvolutionError(ValueError):
    """An invalid contract, changed input, or untrustworthy result."""


def _json(path: Path) -> Any:
    def pairs(items: list[tuple[str, Any]]) -> dict:
        result: dict = {}
        for key, value in items:
            if key in result:
                raise EvolutionError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result
    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs,
                          parse_constant=lambda value: (_ for _ in ()).throw(
                              EvolutionError(f"Non-finite JSON number: {value}")))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise EvolutionError(f"Unreadable JSON: {path.name}: {exc}") from exc


def _bytes(value: Any) -> bytes:
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def _hash(path: Path) -> str:
    if path.is_symlink() or not path.is_file():
        raise EvolutionError(f"Expected ordinary file: {path}")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def source_identity(root: Path, artifact: str) -> dict:
    """Hash the entire source tree and exact artifact, refusing symbolic links."""
    if root.is_symlink() or not root.is_dir():
        raise EvolutionError("Expected an ordinary source directory")
    root = root.resolve(strict=True)
    digest = hashlib.sha256()
    count = 0
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise EvolutionError("Symbolic links are unsupported in candidate trees")
        if path.is_file():
            digest.update(path.relative_to(root).as_posix().encode() + b"\0")
            digest.update(bytes.fromhex(_hash(path)))
            count += 1
    if not isinstance(artifact, str) or not artifact:
        raise EvolutionError("artifact must be a nonempty relative path")
    item = Path(artifact)
    if item.is_absolute() or ".." in item.parts or not item.parts:
        raise EvolutionError("artifact must be a contained relative file")
    return {"source_sha256": digest.hexdigest(), "artifact_sha256": _hash(root / item),
            "file_count": count}


def _atomic_json(path: Path, value: Any) -> None:
    temporary = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
    try:
        with temporary.open("xb") as stream:
            stream.write(_bytes(value))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def _keys(value: Any, required: set[str], optional: set[str] | None = None) -> None:
    if not isinstance(value, dict) or not required <= value.keys() or \
            value.keys() - required - (optional or set()):
        raise EvolutionError(f"Expected fields {sorted(required)}, got {list(value) if isinstance(value, dict) else type(value).__name__}")


def _number(value: Any, name: str, minimum: float = 0) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or \
            not math.isfinite(value) or value < minimum:
        raise EvolutionError(f"Invalid {name}")
    return float(value)


def _path(value: str, base: Path) -> Path:
    if not isinstance(value, str) or not value:
        raise EvolutionError("Expected a nonempty path")
    try:
        return (base / value).resolve(strict=True)
    except OSError as exc:
        raise EvolutionError(f"Input path unavailable: {value}") from exc


def _load(spec_path: Path) -> tuple[dict, dict, dict]:
    spec = _json(spec_path)
    _keys(spec, {"schema_version", "source_dir", "artifact", "contract_file", "evaluator",
                 "candidate", "limits", "allow_local_commands"}, {"resume_from"})
    if type(spec["schema_version"]) is not int or spec["schema_version"] != 1 or spec["allow_local_commands"] is not True:
        raise EvolutionError("schema_version=1 and explicit allow_local_commands=true required")
    base = spec_path.resolve().parent
    for key in ("source_dir", "contract_file"):
        spec[key] = str(_path(spec[key], base))
    for role in ("evaluator", "candidate"):
        worker = spec[role]
        _keys(worker, {"file", "command"})
        worker["file"] = str(_path(worker["file"], base))
        argv = worker["command"]
        if not isinstance(argv, list) or not all(isinstance(arg, str) for arg in argv) or len(argv) < 4:
            raise EvolutionError("Worker command must be an argv list")
        if not Path(argv[0]).is_absolute() or Path(argv[0]).resolve() != Path(sys.executable).resolve():
            raise EvolutionError("Only this Python interpreter is supported; use a trusted Python adapter")
        try:
            index = next(i for i, arg in enumerate(argv) if arg in ("{worker}", worker["file"]))
        except StopIteration as exc:
            raise EvolutionError("Command must name its frozen worker file") from exc
        if index < 1 or any(arg not in ("-I", "-B", "-u") for arg in argv[1:index]):
            raise EvolutionError("Unsupported interpreter flags; -c, -m and shells are forbidden")
        if sorted(argv[index + 1:]) != ["{request}", "{result}"]:
            raise EvolutionError("Worker arguments must be exactly {request} and {result}")
    limits = spec["limits"]
    _keys(limits, {"max_generations", "max_elapsed_seconds", "worker_timeout_seconds", "max_output_bytes"})
    if type(limits["max_generations"]) is not int or not 1 <= limits["max_generations"] <= 100:
        raise EvolutionError("max_generations must be 1..100")
    for key in ("max_elapsed_seconds", "worker_timeout_seconds"):
        _number(limits[key], key, .01)
    if type(limits["max_output_bytes"]) is not int or not 1024 <= limits["max_output_bytes"] <= 100_000_000:
        raise EvolutionError("max_output_bytes must be 1024..100000000")
    contract = _json(Path(spec["contract_file"]))
    _keys(contract, {"schema_version", "cases", "metrics", "config", "required_checks"})
    if type(contract["schema_version"]) is not int or contract["schema_version"] != 1 or not isinstance(contract["config"], dict):
        raise EvolutionError("Invalid contract version/config")
    if not isinstance(contract["cases"], list) or not contract["cases"]:
        raise EvolutionError("Cases required")
    ids = set()
    for case in contract["cases"]:
        _keys(case, {"id", "split", "seed", "budget"})
        if not isinstance(case["id"], str) or not case["id"] or case["id"] in ids or \
                case["split"] not in ("training", "heldout") or type(case["seed"]) is not int:
            raise EvolutionError("Invalid/duplicate case ID, split or seed")
        _number(case["budget"], "case budget", .01)
        ids.add(case["id"])
    if {case["split"] for case in contract["cases"]} != {"training", "heldout"}:
        raise EvolutionError("Separate training and heldout cases required")
    checks = contract["required_checks"]
    if not isinstance(checks, list) or not checks or not all(isinstance(x, str) and x for x in checks) or len(checks) != len(set(checks)):
        raise EvolutionError("Unique nonempty required_checks required")
    if not isinstance(contract["metrics"], dict) or not contract["metrics"]:
        raise EvolutionError("At least one declared metric required")
    for name, metric in contract["metrics"].items():
        if not isinstance(name, str) or not name:
            raise EvolutionError("Metric names must be nonempty strings")
        _keys(metric, {"direction", "min_delta"})
        if metric["direction"] not in ("max", "min"):
            raise EvolutionError("Metric direction must be max/min")
        _number(metric["min_delta"], "min_delta")
    identity = source_identity(Path(spec["source_dir"]), spec["artifact"])
    semantic_spec = {k: v for k, v in spec.items() if k != "resume_from"}
    frozen = {"spec_sha256": hashlib.sha256(_bytes(semantic_spec)).hexdigest(),
              "contract_sha256": _hash(Path(spec["contract_file"])),
              "evaluator_sha256": _hash(Path(spec["evaluator"]["file"])),
              "candidate_worker_sha256": _hash(Path(spec["candidate"]["file"])),
              "original_source": identity}
    return spec, contract, frozen


def _guard(spec: dict, frozen: dict) -> None:
    current = {"contract_sha256": _hash(Path(spec["contract_file"])),
               "evaluator_sha256": _hash(Path(spec["evaluator"]["file"])),
               "candidate_worker_sha256": _hash(Path(spec["candidate"]["file"])),
               "original_source": source_identity(Path(spec["source_dir"]), spec["artifact"])}
    if any(current[key] != frozen[key] for key in current):
        raise EvolutionError("Frozen contract, evaluator, worker or original source drifted")


def _windows_job(process: subprocess.Popen) -> tuple[Any, Any]:
    """A kill-on-close job also owns grandchildren after the worker exits."""
    import ctypes
    from ctypes import wintypes as wt
    class Basic(ctypes.Structure):
        _fields_ = [("process_time", ctypes.c_longlong), ("job_time", ctypes.c_longlong),
                    ("flags", wt.DWORD), ("minimum", ctypes.c_size_t), ("maximum", ctypes.c_size_t),
                    ("active", wt.DWORD), ("affinity", ctypes.c_size_t), ("priority", wt.DWORD), ("scheduling", wt.DWORD)]
    class IO(ctypes.Structure):
        _fields_ = [(name, ctypes.c_ulonglong) for name in ("read_ops", "write_ops", "other_ops", "read_bytes", "write_bytes", "other_bytes")]
    class Extended(ctypes.Structure):
        _fields_ = [("basic", Basic), ("io", IO), ("process_memory", ctypes.c_size_t),
                    ("job_memory", ctypes.c_size_t), ("peak_process", ctypes.c_size_t), ("peak_job", ctypes.c_size_t)]
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateJobObjectW.restype = wt.HANDLE
    kernel.SetInformationJobObject.argtypes = [wt.HANDLE, ctypes.c_int, ctypes.c_void_p, wt.DWORD]
    kernel.AssignProcessToJobObject.argtypes = [wt.HANDLE, wt.HANDLE]
    kernel.CloseHandle.argtypes = [wt.HANDLE]
    job = kernel.CreateJobObjectW(None, None)
    info = Extended()
    info.basic.flags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    if not job or not kernel.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info)) or \
            not kernel.AssignProcessToJobObject(job, wt.HANDLE(process._handle)):
        if job:
            kernel.CloseHandle(job)
        process.kill()
        process.wait()
        raise EvolutionError("Cannot establish owned Windows process cleanup")
    return kernel, job


def _worker(worker: dict, request: dict, directory: Path, limits: dict, deadline: float) -> dict:
    directory.mkdir()
    request_path, result_path = directory / "request.json", directory / "result.json"
    _atomic_json(request_path, request)
    substitutions = {"{worker}": worker["file"], "{request}": str(request_path), "{result}": str(result_path)}
    argv = [substitutions.get(arg, arg) for arg in worker["command"]]
    remaining = min(limits["worker_timeout_seconds"], deadline - time.time())
    if remaining <= 0:
        raise EvolutionError("Attempt wall-clock budget exhausted")
    env = {k: v for k, v in os.environ.items() if k in ("PATH", "SystemRoot", "WINDIR", "COMSPEC", "LD_LIBRARY_PATH")}
    private = directory / "private"
    private.mkdir()
    env.update({"HOME": str(private), "USERPROFILE": str(private), "TMP": str(private),
                "TEMP": str(private), "TMPDIR": str(private), "XDG_CONFIG_HOME": str(private / "config"),
                "XDG_DATA_HOME": str(private / "data"), "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"})
    started = time.monotonic()
    reason = None
    job = None
    stdout_path, stderr_path = directory / "stdout.txt", directory / "stderr.txt"
    with stdout_path.open("xb") as out, stderr_path.open("xb") as err:
        process = subprocess.Popen(argv, cwd=private, env=env, stdin=subprocess.DEVNULL,
                                   stdout=out, stderr=err, start_new_session=os.name != "nt",
                                   creationflags=(subprocess.CREATE_NEW_PROCESS_GROUP | 0x08000000 | 0x4) if os.name == "nt" else 0)
        try:
            if os.name == "nt":
                job = _windows_job(process)
                import ctypes
                from ctypes import wintypes
                resume_process = ctypes.WinDLL("ntdll").NtResumeProcess
                resume_process.argtypes = [wintypes.HANDLE]
                resume_process.restype = wintypes.LONG
                if resume_process(wintypes.HANDLE(process._handle)) != 0:
                    raise EvolutionError("Cannot resume owned Windows worker")
            while process.poll() is None:
                if time.monotonic() - started >= remaining:
                    reason = "timeout"
                    break
                if stdout_path.stat().st_size + stderr_path.stat().st_size > limits["max_output_bytes"]:
                    reason = "output_limit"
                    break
                time.sleep(.02)
        finally:
            if job:
                job[0].CloseHandle(job[1])
            elif os.name != "nt":
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            elif process.poll() is None:
                process.kill()
            process.wait(timeout=5)
    receipt = {"exit_code": process.returncode, "reason": reason,
               "elapsed_seconds": time.monotonic() - started, "owned_process_cleanup": True}
    _atomic_json(directory / "process.json", receipt)
    if stdout_path.stat().st_size + stderr_path.stat().st_size > limits["max_output_bytes"]:
        reason = "output_limit"
        receipt["reason"] = reason
        _atomic_json(directory / "process.json", receipt)
    if reason or process.returncode != 0:
        raise EvolutionError(f"Worker failed: {reason or 'exit ' + str(process.returncode)}")
    if result_path.exists() and result_path.stat().st_size > limits["max_output_bytes"]:
        raise EvolutionError("Result exceeds output limit")
    return _json(result_path)


def _validate_result(result: dict, case: dict, identity: dict, contract: dict) -> None:
    _keys(result, {"schema_version", "case_id", "source_sha256", "artifact_sha256", "checks", "metrics"})
    if type(result["schema_version"]) is not int or result["schema_version"] != 1 or result["case_id"] != case["id"] or \
            any(result[key] != identity[key] for key in ("source_sha256", "artifact_sha256")):
        raise EvolutionError("Evaluation is not bound to the exact case/source/artifact")
    if not isinstance(result["checks"], list) or not result["checks"]:
        raise EvolutionError("Actual boolean checks required")
    ids = set()
    for check in result["checks"]:
        _keys(check, {"id", "passed", "fatal"})
        if not isinstance(check["id"], str) or not check["id"] or check["id"] in ids or \
                type(check["passed"]) is not bool or type(check["fatal"]) is not bool:
            raise EvolutionError("Malformed actual check")
        ids.add(check["id"])
    if not set(contract["required_checks"]) <= ids:
        raise EvolutionError("Required checks are missing")
    if not isinstance(result["metrics"], dict) or result["metrics"].keys() != contract["metrics"].keys():
        raise EvolutionError("Declared metric set differs")
    for value in result["metrics"].values():
        _number(value, "metric", -sys.float_info.max)


def _evaluate(source: Path, target: Path, spec: dict, contract: dict, frozen: dict, deadline: float) -> dict:
    target.mkdir()
    identity = source_identity(source, spec["artifact"])
    results = []
    for index, case in enumerate(contract["cases"]):
        _guard(spec, frozen)
        request = {"schema_version": 1, "source_dir": str(source), "artifact": spec["artifact"],
                   "identity": identity, "case": case, "config": contract["config"]}
        result = _worker(spec["evaluator"], request, target / f"case-{index:03}", spec["limits"], deadline)
        _guard(spec, frozen)
        if source_identity(source, spec["artifact"]) != identity:
            raise EvolutionError("Evaluator changed source/artifact during evaluation")
        _validate_result(result, case, identity, contract)
        results.append(result)
    return {"identity": identity, "results": results}


def _decision(baseline: dict, candidate: dict, contract: dict) -> tuple[bool, str]:
    for before, after in zip(baseline["results"], candidate["results"], strict=True):
        old = {check["id"]: check for check in before["checks"]}
        new = {check["id"]: check for check in after["checks"]}
        if old.keys() != new.keys() or any(old[key]["fatal"] != new[key]["fatal"] for key in old):
            return False, "check_contract_changed"
        if any(not check["passed"] and (check["fatal"] or old[key]["passed"]) for key, check in new.items()):
            return False, "check_regression"
        for name, metric in contract["metrics"].items():
            direction = 1 if metric["direction"] == "max" else -1
            if direction * (after["metrics"][name] - before["metrics"][name]) < 0:
                return False, "metric_regression"
    improved = False
    for metric_name, metric in contract["metrics"].items():
        direction = 1 if metric["direction"] == "max" else -1
        delta = sum(direction * (after["metrics"][metric_name] - before["metrics"][metric_name])
                    for before, after in zip(baseline["results"], candidate["results"], strict=True)) / len(contract["cases"])
        improved |= delta > 0 and delta >= metric["min_delta"]
    return (True, "measured_improvement") if improved else (False, "inconclusive")


def _promote(attempt: Path, proposal: dict) -> None:
    pointer = attempt / "proposal.json"
    old = _json(pointer) if pointer.exists() else None
    if old:
        _atomic_json(attempt / "previous-proposal.json", old)
    try:
        _atomic_json(pointer, proposal)
        if _json(pointer) != proposal:
            raise EvolutionError("Promotion readback mismatch")
    except Exception:
        if old:
            _atomic_json(pointer, old)
            if _json(pointer) != old:
                raise EvolutionError("Rollback readback failed")
        else:
            pointer.unlink(missing_ok=True)
        raise


def rollback_proposal(attempt: Path) -> dict:
    """Restore the previous internal proposal; never overwrites source/release files."""
    previous = _json(attempt / "previous-proposal.json")
    if source_identity(Path(previous["source_dir"]), previous["artifact"]) != previous["identity"]:
        raise EvolutionError("Rollback source/artifact identity changed")
    _promote(attempt, previous)
    return previous


def _selected_identity(selected: dict, attempt: Path, artifact: str) -> None:
    _keys(selected, {"generation", "source_dir", "artifact", "identity", "evaluation"})
    path = Path(selected["source_dir"]).resolve()
    if attempt.resolve() not in path.parents or selected["artifact"] != artifact or \
            source_identity(path, artifact) != selected["identity"]:
        raise EvolutionError("Selected source/artifact drifted or escaped attempt")


def _receipt_file(attempt: Path, relative: str) -> Path:
    path = (attempt / relative).resolve()
    if attempt.resolve() not in path.parents:
        raise EvolutionError("Receipt escaped attempt")
    return path


def _save_checkpoint(attempt: Path, checkpoint: dict) -> None:
    unsigned = {key: value for key, value in checkpoint.items() if key != "checkpoint_sha256"}
    checkpoint["checkpoint_sha256"] = hashlib.sha256(_bytes(unsigned)).hexdigest()
    _atomic_json(attempt / "checkpoint.json", checkpoint)


def run_evolution(spec_path: Path, output_root: Path) -> dict:
    """Execute a finite matched baseline/candidate experiment, or resume its checkpoint."""
    spec_path, output_root = Path(spec_path).resolve(), Path(output_root).resolve()
    spec, contract, frozen = _load(spec_path)
    source = Path(spec["source_dir"])
    if output_root == source or source in output_root.parents:
        raise EvolutionError("Output root cannot be inside source")
    output_root.mkdir(parents=True, exist_ok=True)
    resume = spec.get("resume_from")
    if resume:
        if not isinstance(resume, str) or Path(resume).name != resume or not resume.startswith("attempt-"):
            raise EvolutionError("resume_from must name one contained attempt directory")
        attempt = output_root / resume
        checkpoint = _json(attempt / "checkpoint.json")
        _keys(checkpoint, {"schema_version", "started_at", "frozen", "next_generation", "receipts",
                           "selected", "checkpoint_sha256"}, {"training_feedback"})
        unsigned = {key: value for key, value in checkpoint.items() if key != "checkpoint_sha256"}
        if checkpoint.get("checkpoint_sha256") != hashlib.sha256(_bytes(unsigned)).hexdigest():
            raise EvolutionError("Checkpoint content is corrupt")
        if checkpoint["frozen"] != frozen:
            raise EvolutionError("Checkpoint invalidated by changed contract/spec/evaluator/source")
        for receipt in checkpoint["receipts"]:
            _keys(receipt, {"path", "sha256"})
            file = _receipt_file(attempt, receipt["path"])
            if _hash(file) != receipt["sha256"]:
                raise EvolutionError("Checkpoint receipt is corrupt")
            contents = _json(file)
            if "evaluation" in contents and _hash(_receipt_file(attempt, contents["evaluation"])) != contents["evaluation_sha256"]:
                raise EvolutionError("Evaluation receipt is corrupt")
        selected = checkpoint["selected"]
        _selected_identity(selected, attempt, spec["artifact"])
        if _json(attempt / "proposal.json") != selected:
            raise EvolutionError("Checkpoint/proposal mismatch")
    else:
        attempt = output_root / ("attempt-" + time.strftime("%Y%m%dT%H%M%S", time.gmtime()) + "-" + uuid.uuid4().hex[:12])
        attempt.mkdir()
        _atomic_json(attempt / "frozen-inputs.json", frozen)
        _atomic_json(attempt / "spec.json", spec)
        _atomic_json(attempt / "contract.json", contract)
        baseline_source = attempt / "baseline-source"
        shutil.copytree(source, baseline_source)
        if source_identity(baseline_source, spec["artifact"]) != frozen["original_source"]:
            raise EvolutionError("Baseline copy readback mismatch")
        checkpoint = {"schema_version": 1, "started_at": time.time(), "frozen": frozen,
                      "next_generation": 1, "receipts": [], "selected": None}
        deadline = checkpoint["started_at"] + spec["limits"]["max_elapsed_seconds"]
        baseline = _evaluate(baseline_source, attempt / "baseline-evaluation", spec, contract, frozen, deadline)
        if any(not check["passed"] and check["fatal"] for item in baseline["results"] for check in item["checks"]):
            raise EvolutionError("Baseline has a fatal check failure; repair the baseline explicitly")
        _atomic_json(attempt / "baseline.json", baseline)
        checkpoint["receipts"].append({"path": "baseline.json", "sha256": _hash(attempt / "baseline.json")})
        selected = {"generation": 0, "source_dir": str(baseline_source), "artifact": spec["artifact"],
                    "identity": baseline["identity"], "evaluation": "baseline.json"}
        checkpoint["selected"] = selected
        _promote(attempt, selected)
        _save_checkpoint(attempt, checkpoint)
    deadline = checkpoint["started_at"] + spec["limits"]["max_elapsed_seconds"]
    selected_eval = _json(_receipt_file(attempt, selected["evaluation"]))
    feedback = checkpoint.get("training_feedback", [item for item, case in zip(selected_eval["results"], contract["cases"], strict=True) if case["split"] == "training"])
    stop = "generation_budget"
    for generation in range(checkpoint["next_generation"], spec["limits"]["max_generations"] + 1):
        if time.time() >= deadline:
            stop = "time_budget"
            break
        _guard(spec, frozen)
        _selected_identity(selected, attempt, spec["artifact"])
        generation_dir = attempt / f"generation-{generation:03}"
        if generation_dir.exists():
            generation_dir = attempt / f"generation-{generation:03}-retry-{uuid.uuid4().hex[:8]}"
        generation_dir.mkdir()
        candidate_source = generation_dir / "source"
        shutil.copytree(selected["source_dir"], candidate_source)
        sanitized = [{"case_id": item["case_id"], "checks": item["checks"], "metrics": item["metrics"]} for item in feedback]
        request = {"schema_version": 1, "generation": generation, "source_dir": str(candidate_source),
                   "artifact": spec["artifact"], "training_feedback": sanitized}
        receipt: dict = {"generation": generation, "accepted": False, "reason": "worker_failure"}
        try:
            result = _worker(spec["candidate"], request, generation_dir / "repair", spec["limits"], deadline)
            _selected_identity(selected, attempt, spec["artifact"])
            _keys(result, {"schema_version", "status", "source_dir", "artifact"})
            if type(result["schema_version"]) is not int or result != {"schema_version": 1, "status": "complete", "source_dir": str(candidate_source), "artifact": spec["artifact"]}:
                raise EvolutionError("Candidate result does not identify the assigned source/artifact")
            _guard(spec, frozen)
            evaluation = _evaluate(candidate_source, generation_dir / "evaluation", spec, contract, frozen, deadline)
            evaluation_path = generation_dir / "evaluation.json"
            _atomic_json(evaluation_path, evaluation)
            receipt["evaluation"] = evaluation_path.relative_to(attempt).as_posix()
            receipt["evaluation_sha256"] = _hash(evaluation_path)
            receipt["accepted"], receipt["reason"] = _decision(selected_eval, evaluation, contract)
            feedback = [item for item, case in zip(evaluation["results"], contract["cases"], strict=True) if case["split"] == "training"]
            if receipt["accepted"]:
                proposal = {"generation": generation, "source_dir": str(candidate_source), "artifact": spec["artifact"],
                            "identity": evaluation["identity"], "evaluation": receipt["evaluation"]}
                _guard(spec, frozen)
                if source_identity(candidate_source, spec["artifact"]) != evaluation["identity"]:
                    raise EvolutionError("Candidate drifted before promotion")
                _promote(attempt, proposal)
                selected = proposal
                selected_eval = evaluation
        except EvolutionError as exc:
            receipt.update(accepted=False, reason="invalid_or_failed", error=str(exc))
            _guard(spec, frozen)  # Input tampering is fatal, never a recoverable experiment.
            _selected_identity(checkpoint["selected"], attempt, spec["artifact"])
        path = generation_dir / "receipt.json"
        _atomic_json(path, receipt)
        checkpoint["receipts"].append({"path": path.relative_to(attempt).as_posix(), "sha256": _hash(path)})
        checkpoint.update(next_generation=generation + 1, selected=selected, training_feedback=feedback)
        _save_checkpoint(attempt, checkpoint)
    _guard(spec, frozen)
    _selected_identity(selected, attempt, spec["artifact"])
    result = {"schema_version": 1, "attempt_dir": str(attempt), "status": "completed", "stop_reason": stop,
              "evaluated_generations": checkpoint["next_generation"] - 1, "selected_generation": selected["generation"],
              "proposal": str(attempt / "proposal.json"), "identity": selected["identity"],
              "scope": "trusted local Python experiment; proposal only; no external promotion"}
    _atomic_json(attempt / "summary.json", result)
    return result
