"""Run reproducible, offline behavioral gates against an actual argv candidate.

Default: pure stdlib reference protocol, not an LLM-quality benchmark.
Engine runs require both a selected binary and explicit allow_engine=True.
"""
from __future__ import annotations

import argparse
import copy
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from typing import Sequence

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ORACLES = HERE / "protected" / "oracles.json"
MAX_OUTPUT_BYTES = 1_048_576
DEFAULT_SECONDS = 5.0


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _argv(value: Sequence[str]) -> list[str]:
    if not value or len(value) > 128 or any(not isinstance(s, str) or not s or "\0" in s for s in value):
        raise ValueError("Candidate argv must be a nonempty list of nonempty strings")
    return list(value)


def _environment(work: Path) -> dict[str, str]:
    # No inherited API keys, model configuration or telemetry credentials.
    env = {key: value for key, value in os.environ.items()
           if key.upper() in {"PATH", "SYSTEMROOT", "WINDIR", "COMSPEC", "PATHEXT"}}
    home = work / "home"
    home.mkdir()
    env.update(HOME=str(home), USERPROFILE=str(home), TMPDIR=str(work), TEMP=str(work),
               TMP=str(work), XDG_DATA_HOME=str(home / "data"),
               XDG_CONFIG_HOME=str(home / "config"), XDG_CACHE_HOME=str(home / "cache"),
               PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    return env


def _stop_owned(process: subprocess.Popen, job=None) -> None:
    # Kill descendants even if the direct child has already exited. These are
    # lifecycle boundaries for trusted workers, not a hostile-code sandbox.
    if job:
        job[0].CloseHandle(job[1])
    if os.name == "posix":
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    elif process.poll() is None:
        process.kill()
    process.wait(timeout=5)


def _execute(command: Sequence[str], request: dict, work: Path, seconds: float,
             *, result_file: Path | None = None) -> dict:
    command = _argv(command)
    if not math.isfinite(seconds) or not 0 < seconds <= 300:
        raise ValueError("Per-case timeout must be finite and in (0, 300]")
    started = time.monotonic()
    stdout, stderr, stdin = work / "stdout.log", work / "stderr.log", work / "request.json"
    stdin.write_text(json.dumps(request, allow_nan=False), encoding="utf-8")
    reason = None
    process = None
    job = None
    cleaned = False
    try:
        if os.name == "nt":
            # Share the engine's suspended-start/kill-on-close job implementation.
            # Load from the repository src tree when the toolkit isn't installed.
            try:
                from game_workflows.evolution import _windows_job
            except ImportError:
                sys.path.insert(0, str(ROOT / "src"))
                try:
                    from game_workflows.evolution import _windows_job
                finally:
                    sys.path.pop(0)
        with stdin.open("rb") as incoming, stdout.open("wb") as outgoing, stderr.open("wb") as errors:
            process = subprocess.Popen(command, stdin=incoming, stdout=outgoing, stderr=errors,
                                       cwd=work, env=_environment(work), shell=False,
                                       start_new_session=(os.name == "posix"),
                                       creationflags=(subprocess.CREATE_NEW_PROCESS_GROUP | 0x08000000 | 0x4)
                                       if os.name == "nt" else 0)
            try:
                if os.name == "nt":
                    job = _windows_job(process)
                    import ctypes
                    from ctypes import wintypes
                    resume = ctypes.WinDLL("ntdll").NtResumeProcess
                    resume.argtypes = [wintypes.HANDLE]
                    resume.restype = wintypes.LONG
                    if resume(wintypes.HANDLE(process._handle)) != 0:
                        raise OSError("Cannot resume owned Windows evaluator")
                while process.poll() is None:
                    if time.monotonic() - started > seconds:
                        reason = "timeout"
                        break
                    if stdout.stat().st_size > MAX_OUTPUT_BYTES or stderr.stat().st_size > MAX_OUTPUT_BYTES:
                        reason = "output_limit"
                        break
                    time.sleep(0.01)
            finally:
                _stop_owned(process, job)
                cleaned = True
        if stdout.stat().st_size > MAX_OUTPUT_BYTES or stderr.stat().st_size > MAX_OUTPUT_BYTES:
            reason = "output_limit"
        data = None
        parse_error = None
        if reason is None and process.returncode == 0:
            try:
                encoded = result_file.read_bytes() if result_file else stdout.read_bytes()
                if len(encoded) > MAX_OUTPUT_BYTES:
                    raise ValueError("JSON result exceeds limit")
                data = json.loads(encoded.decode("utf-8"), parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
                if not isinstance(data, dict):
                    raise ValueError("Result must be a JSON object")
            except (OSError, UnicodeError, ValueError) as error:
                parse_error = str(error)
        return {"completed": reason is None and process.returncode == 0,
                "returncode": process.returncode, "failure": reason,
                "json_error": parse_error, "data": data,
                "elapsed_seconds": time.monotonic() - started,
                "stderr": stderr.read_bytes()[:4096].decode("utf-8", errors="replace"),
                "owned_process_exited": process.poll() is not None,
                "process_tree_scope": "owned POSIX session" if os.name == "posix" else "owned Windows job"}
    except OSError as error:
        return {"completed": False, "returncode": None, "failure": type(error).__name__,
                "json_error": str(error), "data": None,
                "elapsed_seconds": time.monotonic() - started, "stderr": "",
                "owned_process_exited": process is None or process.poll() is not None,
                "process_tree_scope": "owned direct child"}
    finally:
        if process is not None and not cleaned:
            _stop_owned(process)


def load_cases(split: str = "all", case_ids: Sequence[str] | None = None) -> list[dict]:
    if split not in {"all", "training", "heldout"}:
        raise ValueError("Unknown split")
    document = json.loads(ORACLES.read_text(encoding="utf-8"))
    if document["schema_version"] != 1:
        raise ValueError("Unsupported oracle schema")
    all_cases = document["cases"]
    if len({case["id"] for case in all_cases}) != len(all_cases):
        raise ValueError("Duplicate case IDs")
    if case_ids is not None and set(case_ids) - {case["id"] for case in all_cases}:
        raise ValueError("Unknown case selector")
    return [copy.deepcopy(case) for case in all_cases
            if (split == "all" or case["split"] == split)
            and (case_ids is None or case["id"] in case_ids)]


def _lookup(data: dict, path: list) -> object:
    current = data
    for key in path:
        current = current[key]
    return current


def _json_equal(actual: object, expected: object) -> bool:
    """JSON has one number domain; booleans are never numeric stand-ins."""
    if isinstance(actual, bool) or isinstance(expected, bool):
        return type(actual) is type(expected) and actual == expected
    if isinstance(actual, (int, float)) and isinstance(expected, (int, float)):
        return math.isfinite(actual) and math.isfinite(expected) and actual == expected
    if type(actual) is not type(expected):
        return False
    if isinstance(actual, dict):
        return actual.keys() == expected.keys() and all(_json_equal(actual[k], expected[k]) for k in actual)
    if isinstance(actual, list):
        return len(actual) == len(expected) and all(_json_equal(a, b) for a, b in zip(actual, expected))
    return actual == expected


def _check(assertion: dict, data: dict, case: dict) -> dict:
    try:
        actual = _lookup(data, assertion["path"])
        expected = assertion.get("value")
        operation = assertion.get("op", "eq")
        if operation == "manifest":
            expected = [{"path": name,
                         "bytes": len(case["files"][name].encode("utf-8")),
                         "sha256": hashlib.sha256(case["files"][name].encode("utf-8")).hexdigest()}
                        for name in assertion["paths"]]
            passed = _json_equal(actual, expected)
        elif operation == "approx":
            passed = (isinstance(actual, (int, float)) and not isinstance(actual, bool)
                      and math.isfinite(actual)
                      and math.isclose(actual, expected, rel_tol=0, abs_tol=1e-6))
        elif operation == "eq":
            passed = _json_equal(actual, expected)
        else:
            raise ValueError("Unsupported assertion operation")
        detail = None if passed else "Observed value does not satisfy protected assertion"
    except (KeyError, IndexError, TypeError, ValueError):
        passed, detail = False, "Required result field is absent or invalid"
    return {"id": assertion["id"], "passed": bool(passed), "fatal": assertion.get("fatal", True),
            "detail": detail}


def _file_map(path: Path) -> dict[str, str]:
    return {p.relative_to(path).as_posix(): sha256(p) for p in sorted(path.rglob("*")) if p.is_file()}


def _case(case: dict, command: Sequence[str], work: Path, seconds: float,
          *, engine: Path | None = None, engine_prefix: Sequence[str] = ()) -> dict:
    request = copy.deepcopy(case["request"])
    inputs = work / "inputs"
    inputs.mkdir()
    for name, data in case.get("files", {}).items():
        target = inputs / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(data, encoding="utf-8", newline="")
    if request["kind"] == "pipeline":
        request["input_root"] = str(inputs.resolve())
    before = _file_map(inputs)
    if engine is not None:
        project = work / "project"
        shutil.copytree(ROOT / "examples" / "triad_lab", project)
        request_file = work / "engine-request.json"
        request_file.write_text(json.dumps(request), encoding="utf-8")
        result_file = work / "engine-result.json"
        command = [*engine_prefix, str(engine), "--headless", "--path", str(project), "--script",
                   "res://eval_driver.gd", "--", "--request", str(request_file), "--result", str(result_file)]
        execution = _execute(command, request, work / "run", seconds, result_file=result_file)
    else:
        execution = _execute(command, request, work / "run", seconds)
    checks = [{"id": "process-completed", "passed": execution["completed"], "fatal": True},
              {"id": "result-is-json-object", "passed": execution["data"] is not None, "fatal": True},
              {"id": "fixture-inputs-preserved", "passed": before == _file_map(inputs), "fatal": True},
              {"id": "owned-process-exited", "passed": execution["owned_process_exited"], "fatal": True}]
    data = execution["data"]
    checks.extend(_check(assertion, data or {}, case) for assertion in case["assertions"])
    if request["kind"] == "game" and data is not None and isinstance(data.get("save"), dict):
        reload_request = {"kind": "game", "mode": request["mode"], "save": data["save"], "actions": []}
        reload_work = work / "reload"
        reload_work.mkdir()
        if engine is None:
            reload_execution = _execute(command, reload_request, reload_work, seconds)
        else:
            reload_request_file = work / "reload-request.json"
            reload_request_file.write_text(json.dumps(reload_request), encoding="utf-8")
            reload_result_file = work / "reload-result.json"
            reload_command = [*engine_prefix, str(engine), "--headless", "--path", str(project),
                              "--script", "res://eval_driver.gd", "--", "--request",
                              str(reload_request_file), "--result", str(reload_result_file)]
            reload_execution = _execute(reload_command, reload_request, reload_work, seconds,
                                        result_file=reload_result_file)
        passed = (reload_execution["completed"] and reload_execution["data"] is not None
                  and reload_execution["data"].get("save") == data["save"])
        checks.append({"id": "serialized-save-reloads-without-loss", "passed": passed, "fatal": True})
        execution["elapsed_seconds"] += reload_execution["elapsed_seconds"]
    fatal = any(c["fatal"] and not c["passed"] for c in checks)
    return {"id": case["id"], "track": case["track"], "split": case["split"], "seed": case["seed"],
            "checks": checks, "fatal": fatal,
            "score": sum(c["passed"] for c in checks) / len(checks),
            "elapsed_seconds": execution["elapsed_seconds"],
            "failure": execution["failure"], "execution_error": execution["json_error"],
            "returncode": execution["returncode"], "stderr_excerpt": execution["stderr"],
            "model_usage": None}


def run_suite(output: Path, godot: Path | None = None, *, allow_engine: bool = False,
              candidate_argv: Sequence[str] | None = None, split: str = "all",
              case_ids: Sequence[str] | None = None, timeout_seconds: float = DEFAULT_SECONDS,
              engine_command_prefix: Sequence[str] = (), temporary_root: Path | None = None) -> dict:
    """Write a fresh report; never launch an engine unless explicitly requested.

    Engine subprocesses are serialized in this invocation. The caller still owns
    the host-wide launch guard, opt-in, suspension marker and resource policy.
    This evaluator runs trusted commands; it is not an OS sandbox.
    """
    if godot is not None and not allow_engine:
        raise ValueError("Engine execution requires allow_engine=True / --allow-engine")
    if allow_engine and godot is None:
        raise ValueError("Select a Godot binary before opting in")
    if godot is not None and not Path(godot).is_file():
        raise ValueError("Selected Godot binary does not exist")
    cases = load_cases(split, case_ids)
    if not cases:
        raise ValueError("No cases selected")
    command = _argv(candidate_argv or [sys.executable, "-I", "-B", str(HERE / "reference_candidate.py")])
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise FileExistsError("Evaluation output must be a new or empty directory")
    started = time.monotonic()
    oracle_hash = sha256(ORACLES)
    task_hashes = {p.name: sha256(p) for p in sorted((HERE / "tasks").glob("*.md"))}
    results, engine_results = [], []
    temporary_base = Path(temporary_root).resolve(strict=True) if temporary_root else output
    if not temporary_base.is_dir():
        raise ValueError("Temporary root must be an existing directory")
    with tempfile.TemporaryDirectory(prefix=".owned-eval-", dir=temporary_base) as temporary:
        owned = Path(temporary)
        for index, case in enumerate(cases):
            work = owned / ("case-%02d" % index)
            (work / "run").mkdir(parents=True)
            results.append(_case(case, command, work, timeout_seconds))
        if godot is not None:
            for index, case in enumerate(c for c in cases if c["request"]["kind"] == "game"):
                work = owned / ("engine-%02d" % index)
                (work / "run").mkdir(parents=True)
                engine_results.append(_case(case, command, work, max(timeout_seconds, 20),
                                            engine=Path(godot).resolve(), engine_prefix=engine_command_prefix))
    cleanup_passed = not owned.exists()
    oracle_unchanged = sha256(ORACLES) == oracle_hash
    fatal_count = sum(result["fatal"] for result in results)
    engine_passed = bool(engine_results) and all(not c["fatal"] and c["score"] == 1 for c in engine_results)
    report = {"schema_version": 1, "suite": "triad-lab-behavior-v1",
              "created_utc": datetime.now(timezone.utc).isoformat(),
              "oracle_sha256": oracle_hash, "task_sha256": task_hashes,
              "candidate_argv": command, "split": split,
              "budget": {"timeout_seconds_per_process": timeout_seconds, "output_bytes_per_stream": MAX_OUTPUT_BYTES},
              "cases": results, "metrics": {"score": sum(c["score"] for c in results) / len(results),
              "fatal_failures": fatal_count, "evaluated_cases": len(results),
              "elapsed_seconds": time.monotonic() - started, "model_usage": None},
              "integrity": {"oracle_unchanged": oracle_unchanged, "owned_temp_cleanup": cleanup_passed},
              "engine": {"status": "passed" if engine_passed else ("failed" if godot is not None else "not-run"),
                         "binary": str(Path(godot).resolve()) if godot else None,
                         "cases": engine_results,
                         "device_or_visual_acceptance": "not-run"},
              "status": "harness-verified" if (fatal_count == 0 and all(c["score"] == 1 for c in results)
                         and cleanup_passed and oracle_unchanged and (godot is None or engine_passed)) else "failed",
              "scope": "Behavioral adapter/harness evidence. Does not measure LLM skill quality, fun, visual quality or store acceptance."}
    (output / "report.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("evaluate",))
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--godot", type=Path)
    parser.add_argument("--allow-engine", action="store_true")
    parser.add_argument("--candidate-argv-json", help="JSON argv array; executed without a shell")
    parser.add_argument("--engine-launch-prefix-json", default="[]")
    parser.add_argument("--split", choices=("all", "training", "heldout"), default="all")
    parser.add_argument("--timeout-seconds", type=float, default=DEFAULT_SECONDS)
    args = parser.parse_args()
    report = run_suite(args.output, args.godot, allow_engine=args.allow_engine,
                       candidate_argv=json.loads(args.candidate_argv_json) if args.candidate_argv_json else None,
                       split=args.split, timeout_seconds=args.timeout_seconds,
                       engine_command_prefix=_argv(json.loads(args.engine_launch_prefix_json))
                       if args.engine_launch_prefix_json != "[]" else ())
    print(json.dumps({"status": report["status"], "cases": len(report["cases"]),
                      "score": report["metrics"]["score"], "fatal_failures": report["metrics"]["fatal_failures"],
                      "engine": report["engine"]["status"], "report": str(args.output / "report.json")}))
    return 0 if report["status"] == "harness-verified" else 1


if __name__ == "__main__":
    raise SystemExit(main())
