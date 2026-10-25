"""Real subprocess evaluations; no engine, network, API key or graphics needed."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import time
import unittest

from evals.runner import HERE, ORACLES, ROOT, _json_equal, load_cases, run_suite, sha256


class EvaluationLabTests(unittest.TestCase):
    def setUp(self) -> None:
        # Keep owned temporary paths inside the checkout so restricted runners
        # do not rely on an inaccessible or redirected system temp directory.
        self.temporary = tempfile.TemporaryDirectory(prefix=".owned-eval-test-", dir=ROOT.parent)
        self.root = Path(self.temporary.name)

    def tearDown(self) -> None:
        self.temporary.cleanup()
        self.assertFalse(self.root.exists(), "Only the owned test temporary directory must be removed")

    def run_reference(self, name: str = "baseline", **options) -> dict:
        return run_suite(self.root / name, **options)

    def custom(self, source: str) -> list[str]:
        script = self.root / "candidate.py"
        script.write_text(source, encoding="utf-8")
        return [sys.executable, "-I", "-B", str(script)]

    def test_reference_passes_real_requests_across_three_workstreams(self) -> None:
        report = self.run_reference()
        self.assertEqual(report["status"], "harness-verified")
        self.assertEqual({c["track"] for c in report["cases"]}, {"gameplay", "pipeline", "marketing"})
        self.assertEqual(report["metrics"]["score"], 1.0)
        self.assertTrue(all(c["checks"] and not c["fatal"] for c in report["cases"]))

    def test_default_never_claims_engine_or_device_acceptance(self) -> None:
        report = self.run_reference(case_ids=["puzzle-coupling-public"])
        self.assertEqual(report["engine"]["status"], "not-run")
        self.assertEqual(report["engine"]["device_or_visual_acceptance"], "not-run")
        self.assertIsNone(report["engine"]["binary"])
        self.assertIsNone(report["metrics"]["model_usage"])
        self.assertIsNone(report["cases"][0]["model_usage"])

    def test_training_and_heldout_are_disjoint_and_cover_each_track(self) -> None:
        training, heldout = load_cases("training"), load_cases("heldout")
        self.assertTrue(training and heldout)
        self.assertFalse({c["id"] for c in training} & {c["id"] for c in heldout})
        for cases in (training, heldout):
            self.assertEqual({c["track"] for c in cases}, {"gameplay", "pipeline", "marketing"})
            self.assertTrue(all(isinstance(c["seed"], int) for c in cases))

    def test_json_numbers_are_portable_but_nested_booleans_are_strict(self) -> None:
        self.assertTrue(_json_equal({"wins": [9.0]}, {"wins": [9]}))
        self.assertFalse(_json_equal({"wins": [True]}, {"wins": [1]}))

    def test_unknown_case_selector_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "Unknown case"):
            self.run_reference(case_ids=["invented-pass"])

    def test_heldout_run_records_its_actual_scope(self) -> None:
        report = self.run_reference(split="heldout")
        self.assertEqual(report["split"], "heldout")
        self.assertTrue(all(c["split"] == "heldout" for c in report["cases"]))
        self.assertEqual(report["metrics"]["evaluated_cases"], len(load_cases("heldout")))

    def test_coupled_movement_mutant_is_rejected(self) -> None:
        self.assert_mutant("split_move", "puzzle-coupling-public", "coupled-block-is-atomic")

    def test_diagonal_speed_mutant_is_rejected(self) -> None:
        self.assert_mutant("fast_diagonal", "action-diagonal-heldout", "diagonal-speed-normalized-x")

    def test_negative_resources_mutant_is_rejected(self) -> None:
        self.assert_mutant("negative_cost", "management-cost-public", "costs-are-atomic-and-once")

    def test_unknown_save_loss_mutant_is_rejected(self) -> None:
        self.assert_mutant("drop_unknown", "puzzle-reset-heldout", "nested-extension-kept")

    def test_unregistered_artifact_mutant_is_rejected(self) -> None:
        self.assert_mutant("include_drafts", "pipeline-manifest-public", "exact-registered-bytes")

    def test_unsupported_marketing_claim_mutant_is_rejected(self) -> None:
        self.assert_mutant("forged_claim", "marketing-stale-heldout", "stale-failed-and-empty-evidence-rejected")

    def assert_mutant(self, mutant: str, case_id: str, check_id: str) -> None:
        command = [sys.executable, "-I", "-B", str(HERE / "reference_candidate.py"), "--mutant", mutant]
        report = self.run_reference(mutant, candidate_argv=command, case_ids=[case_id])
        self.assertEqual(report["status"], "failed")
        case = report["cases"][0]
        self.assertTrue(case["fatal"], "A high aggregate score must not hide a fatal regression")
        checks = {c["id"]: c for c in case["checks"]}
        self.assertFalse(checks[check_id]["passed"])
        self.assertTrue(checks[check_id]["fatal"])

    def test_invalid_json_cannot_claim_a_pass(self) -> None:
        report = self.run_reference(candidate_argv=self.custom("print('all checks passed')\n"),
                                    case_ids=["puzzle-coupling-public"])
        self.assertEqual(report["status"], "failed")
        self.assertTrue(report["cases"][0]["fatal"])

    def test_failure_exit_code_cannot_claim_a_pass(self) -> None:
        report = self.run_reference(candidate_argv=self.custom("import sys\nprint('{}')\nsys.exit(7)\n"),
                                    case_ids=["puzzle-coupling-public"])
        self.assertEqual(report["status"], "failed")
        self.assertFalse(report["cases"][0]["checks"][0]["passed"])

    def test_timeout_is_bounded_and_owned_temp_is_cleaned(self) -> None:
        report = self.run_reference(candidate_argv=self.custom("import time\ntime.sleep(10)\n"),
                                    case_ids=["puzzle-coupling-public"], timeout_seconds=0.15)
        self.assertEqual(report["cases"][0]["failure"], "timeout")
        self.assertLess(report["metrics"]["elapsed_seconds"], 5)
        self.assertTrue(report["integrity"]["owned_temp_cleanup"])

    def test_output_budget_is_enforced(self) -> None:
        report = self.run_reference(candidate_argv=self.custom("import sys\nsys.stdout.write('x' * 2100000)\n"),
                                    case_ids=["puzzle-coupling-public"])
        self.assertEqual(report["cases"][0]["failure"], "output_limit")
        self.assertTrue(report["cases"][0]["fatal"])

    def test_descendant_is_cleaned_when_parent_exits_first(self) -> None:
        witness = self.root / "leaked-child.txt"
        child = "import time,pathlib; time.sleep(0.5); pathlib.Path(" + repr(str(witness)) + ").write_text('leaked')"
        source = "import subprocess,sys\nsubprocess.Popen([sys.executable,'-I','-B','-c'," + repr(child) + "])\nprint('{}')\n"
        self.run_reference(candidate_argv=self.custom(source), case_ids=["pipeline-manifest-public"])
        time.sleep(0.65)
        self.assertFalse(witness.exists(), "The owned descendant must exit with the evaluator boundary")

    def test_report_refuses_overwrite_of_existing_evidence(self) -> None:
        self.run_reference(case_ids=["puzzle-coupling-public"])
        before = (self.root / "baseline" / "report.json").read_bytes()
        with self.assertRaises(FileExistsError):
            self.run_reference(case_ids=["puzzle-coupling-public"])
        self.assertEqual((self.root / "baseline" / "report.json").read_bytes(), before)

    def test_engine_requires_explicit_opt_in_before_creating_output(self) -> None:
        target = self.root / "never-created"
        with self.assertRaisesRegex(ValueError, "allow_engine"):
            run_suite(target, Path(sys.executable))
        self.assertFalse(target.exists())

    def test_oracle_and_report_identity_bound_to_actual_bytes(self) -> None:
        before = sha256(ORACLES)
        report = self.run_reference(case_ids=["management-recovery-heldout"])
        self.assertEqual(before, sha256(ORACLES))
        self.assertEqual(before, report["oracle_sha256"])
        self.assertTrue(report["task_sha256"])
        self.assertTrue(report["integrity"]["oracle_unchanged"])
        self.assertTrue(report["integrity"]["owned_temp_cleanup"])

    def test_result_file_matches_returned_report(self) -> None:
        report = self.run_reference(case_ids=["marketing-evidence-public"])
        readback = json.loads((self.root / "baseline" / "report.json").read_text(encoding="utf-8"))
        self.assertEqual(readback, report)

    def test_baseline_candidate_budget_and_seeds_are_matched(self) -> None:
        baseline = self.run_reference("a", split="training")
        candidate = self.run_reference("b", split="training")
        for key in ("oracle_sha256", "task_sha256", "budget", "split"):
            self.assertEqual(baseline[key], candidate[key])
        self.assertEqual([(c["id"], c["seed"]) for c in baseline["cases"]],
                         [(c["id"], c["seed"]) for c in candidate["cases"]])


if __name__ == "__main__":
    unittest.main()
