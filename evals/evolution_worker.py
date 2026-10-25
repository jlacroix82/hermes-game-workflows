"""Bridge protected behavioral cases to the bounded evolution engine.

Run directly with request/result file arguments, or call run_demo(output).
No expected outputs are sent to candidate implementations or repair workers.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys

try:
    from . import runner
except ImportError:
    # Direct `python -I /exact/path/evolution_worker.py ...` has no package.
    # Load the sibling by exact path, never an unrelated installed `evals` name.
    _spec = importlib.util.spec_from_file_location("_trusted_triad_runner", Path(__file__).resolve().with_name("runner.py"))
    runner = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(runner)


def _evolution_module():
    try:
        from game_workflows import evolution
        return evolution
    except ImportError:
        source = runner.ROOT / "src" / "game_workflows" / "evolution.py"
        spec = importlib.util.spec_from_file_location("_trusted_game_workflows_evolution", source)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module


def evaluate_request(request: dict, work: Path) -> dict:
    case = request["case"]
    selected = runner.load_cases(case_ids=[case["id"]])
    if len(selected) != 1 or any(case[key] != selected[0][key] for key in ("id", "split", "seed")):
        raise ValueError("Case ID, split and seed must match the frozen corpus")
    config = request["config"]
    if config.get("oracle_sha256") != runner.sha256(runner.ORACLES):
        raise ValueError("Protected oracle differs from the frozen experiment")
    if config.get("runner_sha256") != runner.sha256(Path(runner.__file__)):
        raise ValueError("Evaluator runner differs from the frozen experiment")
    source = Path(request["source_dir"]).resolve(strict=True)
    entry = (source / config.get("candidate_entry", "candidate.py")).resolve(strict=True)
    if not entry.is_relative_to(source) or entry.is_symlink() or not entry.is_file():
        raise ValueError("Candidate entry must be an ordinary contained source file")
    evolution = _evolution_module()
    identity = evolution.source_identity(source, request["artifact"])
    if identity != request["identity"]:
        raise ValueError("Candidate source/artifact differs from the assigned identity")
    timeout = min(float(case["budget"]), float(config.get("timeout_seconds", 5)))
    report = runner.run_suite(work / "behavior-evaluation",
                              candidate_argv=[sys.executable, "-I", "-B", str(entry)],
                              case_ids=[case["id"]], timeout_seconds=timeout,
                              temporary_root=Path(config["scratch_root"]) if config.get("scratch_root") else None)
    if evolution.source_identity(source, request["artifact"]) != identity:
        raise ValueError("Candidate mutated its frozen source or artifact")
    actual = report["cases"][0]
    checks = [{key: check[key] for key in ("id", "passed", "fatal")} for check in actual["checks"]]
    checks.extend({"id": name, "passed": passed, "fatal": True}
                  for name, passed in report["integrity"].items())
    return {"schema_version": 1, "case_id": case["id"],
            "source_sha256": identity["source_sha256"], "artifact_sha256": identity["artifact_sha256"],
            "checks": checks, "metrics": {"score": actual["score"]}}


def run_demo(output: Path) -> dict:
    """A finite original example: improve, reject data loss, reject no progress.

    The CLI may pre-copy examples into output/examples. No input example is edited.
    """
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    if set(p.name for p in output.iterdir()) - {"examples"}:
        raise FileExistsError("Demo output must be fresh (only its copied examples may exist)")
    examples = output / "examples"
    if not examples.exists():
        shutil.copytree(runner.ROOT / "examples", examples)
    initial = examples / "evolution_demo" / "initial"
    protocol = initial / "protocol.py"
    if protocol.exists():
        raise FileExistsError("Demo candidate has already been prepared")
    shutil.copyfile(runner.HERE / "reference_candidate.py", protocol)
    contract = {"schema_version": 1,
                "cases": [{"id": case["id"], "split": case["split"], "seed": case["seed"], "budget": 5}
                          for case in runner.load_cases()],
                "required_checks": ["process-completed", "result-is-json-object", "fixture-inputs-preserved",
                                    "owned-process-exited", "oracle_unchanged", "owned_temp_cleanup"],
                "metrics": {"score": {"direction": "max", "min_delta": 0.001}},
                "config": {"candidate_entry": "candidate.py", "timeout_seconds": 5,
                           "scratch_root": str(output.parent),
                           "oracle_sha256": runner.sha256(runner.ORACLES),
                           "runner_sha256": runner.sha256(Path(runner.__file__))}}
    contract_path = output / "contract.json"
    contract_path.write_text(json.dumps(contract, indent=2) + "\n", encoding="utf-8")
    evaluator = Path(__file__).resolve()
    candidate_worker = evaluator.with_name("demo_candidate.py")
    spec = {"schema_version": 1, "source_dir": str(initial), "artifact": "candidate.py",
            "contract_file": str(contract_path), "allow_local_commands": True,
            "evaluator": {"file": str(evaluator), "command": [sys.executable, "-I", "-B", "{worker}", "{request}", "{result}"]},
            "candidate": {"file": str(candidate_worker), "command": [sys.executable, "-I", "-B", "{worker}", "{request}", "{result}"]},
            "limits": {"max_generations": 3, "max_elapsed_seconds": 180,
                       "worker_timeout_seconds": 20, "max_output_bytes": 1_048_576}}
    spec_path = output / "spec.json"
    spec_path.write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
    evolution = _evolution_module()
    result = evolution.run_evolution(spec_path, output / "runs")
    attempt = Path(result["attempt_dir"])
    receipts = [json.loads(path.read_text(encoding="utf-8"))
                for path in sorted(attempt.glob("generation-*/receipt.json"))]
    actual = [(receipt["accepted"], receipt["reason"]) for receipt in receipts]
    expected = [(True, "measured_improvement"), (False, "check_regression"), (False, "inconclusive")]
    result.update(passed=(actual == expected and result["selected_generation"] == 1),
                  observed_generations=[{"generation": receipt["generation"],
                                         "accepted": receipt["accepted"], "reason": receipt["reason"]}
                                        for receipt in receipts],
                  model_usage=None, engine="not-run",
                  scope="Scripted feedback/heldout/rollback workflow demonstration, not an LLM or Hermes quality measurement.")
    return result


def main() -> int:
    if len(sys.argv) != 3:
        raise ValueError("Expected request and fresh result file arguments")
    request_path, result_path = map(Path, sys.argv[1:])
    if result_path.exists():
        raise FileExistsError("Refusing to overwrite evaluation evidence")
    request = json.loads(request_path.read_text(encoding="utf-8"))
    response = evaluate_request(request, result_path.parent)
    with result_path.open("x", encoding="utf-8") as stream:
        json.dump(response, stream, allow_nan=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
