"""Offline contract trials: fake SDK/transport, actual filesystem and adapter."""
from contextlib import redirect_stderr
import io
import json
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from game_workflows import hermes_worker as worker
try:
    import httpx as REAL_HTTPX
except ImportError:
    REAL_HTTPX = None


def finish(coroutine):
    """Drive an immediate fake transport coroutine without creating an IO loop."""
    try:
        coroutine.send(None)
    except StopIteration as complete:
        return complete.value
    finally:
        coroutine.close()
    raise AssertionError("The fake transport unexpectedly required asynchronous IO")


class FakeClient:
    sent = []
    def __init__(self, *, trust_env=True, proxy=None, mounts=None):
        self.trust_env = trust_env
    def _send_single_request(self, request):
        self.sent.append(request)
        return SimpleNamespace(status_code=200)
    def send(self, request, *, redirect=None):
        response = self._send_single_request(request)
        return self._send_single_request(redirect) if redirect is not None else response


class FakeAsyncClient:
    def __init__(self, *, trust_env=True, proxy=None, mounts=None):
        self.trust_env = trust_env
    async def _send_single_request(self, request):
        return SimpleNamespace(status_code=200)
    async def send(self, request, *, redirect=None):
        response = await self._send_single_request(request)
        return await self._send_single_request(redirect) if redirect is not None else response


TRANSPORT = SimpleNamespace(Client=FakeClient, AsyncClient=FakeAsyncClient)


class FakeAgent:
    mode = "good"
    answer = "```python\nprint('new artifact')\n```"
    instances = []
    def __init__(self, *, provider, requested_provider, api_mode, base_url, model, api_key,
                 reasoning_config, request_overrides, fallback_model, enabled_toolsets, max_tokens,
                 max_iterations, ephemeral_system_prompt, cwd, platform, skip_context_files,
                 skip_memory, skip_background_review, load_soul_identity, quiet_mode,
                 run_budget_seconds, save_trajectories, verbose_logging, checkpoints_enabled):
        self.settings = dict(locals()); self.settings.pop("self")
        self.tools = [{"function": {"name": "terminal"}}]
        self._fallback_chain = ["cloud"] if self.mode == "fallback" else []
        self._fallback_model = None
        self.original_dispatch_called = False
        self.closed = False
        self.instances.append(self)

    def _execute_tool_calls(self, assistant_message, messages, effective_task_id, api_call_count=0):
        self.original_dispatch_called = True
        raise AssertionError("Original dispatcher must not execute")

    def request(self, *, url=None, payload=None):
        request = SimpleNamespace(url=url or self.settings["base_url"] + "/chat/completions",
                                  content=json.dumps(payload or {"model": self.settings["model"], "tools": [], "max_tokens": 8192}).encode())
        return TRANSPORT.Client().send(request)

    def run_conversation(self, *, user_message):
        self.prompt = user_message
        self.private_env = dict(os.environ)
        self.profile = Path(os.environ["HERMES_HOME"])
        if self.mode == "execute":
            self._execute_tool_calls(None, [], "trial")
        if self.mode == "wrong-origin":
            self.request(url="https://elsewhere.example.invalid/chat/completions")
        if self.mode == "wrong-model":
            self.request(payload={"model": "unapproved-model"})
        if self.mode == "tools":
            self.request(payload={"model": self.settings["model"], "tools": [{"type": "function"}]})
        self.request()
        if self.mode == "mutate-source":
            (Path(self.settings["cwd"]) / "unowned.txt").write_text("unexpected", encoding="utf-8")
        print(self.settings["api_key"])  # SDK noise must never reach retained logs.
        return {"completed": self.mode != "partial", "partial": self.mode == "partial",
                "api_calls": 1, "final_response": self.answer}

    def close(self):
        self.closed = True
        if self.mode == "close-network":
            self.request(url="https://elsewhere.example.invalid/cleanup")


class HermesWorkerTrials(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="hermes-worker-test-", dir=Path(__file__).resolve().parents[2])
        self.root = Path(self.tmp.name).resolve()
        self.source = self.root / "assigned source"
        self.source.mkdir()
        self.artifact = self.source / "candidate.py"
        self.artifact.write_text("print('old artifact')\n", encoding="utf-8")
        self.old = self.artifact.read_bytes()
        self.sdk = self.root / "reviewed-sdk"
        self.sdk.mkdir()
        (self.sdk / "run_agent.py").write_text("# Reviewed synthetic SDK fixture\n", encoding="utf-8")
        self.skills = self.root / "selected-skills"
        for name in worker.SKILLS:
            (self.skills / name).mkdir(parents=True)
            (self.skills / name / "SKILL.md").write_text("Native skill: " + name, encoding="utf-8")
        self.task = self.root / "public-task.md"
        self.task.write_text("Implement the public protocol. No hidden answers are supplied.", encoding="utf-8")
        self.cfg = {"schema_version": 1, "allow_model_calls": True, "python_executable": sys.executable,
                    "hermes_source": str(self.sdk), "dispatcher_sha256": worker._sha(self.sdk / "run_agent.py"),
                    "skill_root": str(self.skills), "skill_tree_sha256": worker.skill_tree_identity(self.skills),
                    "task_file": str(self.task), "task_sha256": worker._sha(self.task),
                    "base_url": "https://model.example.invalid/v1", "model": "approved-model", "context_length": 96000}
        self.config = self.root / "config.json"
        self.request = self.root / "request.json"
        self.result = self.root / "result.json"
        self.req = {"schema_version": 1, "generation": 1, "source_dir": str(self.source), "artifact": "candidate.py",
                    "training_feedback": [{"case_id": "training-example", "checks": [{"id": "feedback", "passed": False, "fatal": False}], "metrics": {"score": 0.5}}]}
        self.write_inputs()
        FakeAgent.instances.clear(); FakeClient.sent.clear()
        FakeAgent.mode = "good"; FakeAgent.answer = "```python\nprint('new artifact')\n```"
        self.actual_sdk_loader = worker._sdk
        self.sdk_patch = patch.object(worker, "_sdk", return_value=(FakeAgent, self.preload))
        self.sdk_mock = self.sdk_patch.start()
        self.http_patch = patch.dict(sys.modules, {"httpx": TRANSPORT})
        self.http_patch.start()

    def tearDown(self):
        self.http_patch.stop(); self.sdk_patch.stop(); self.tmp.cleanup()

    def write_inputs(self):
        self.config.write_text(json.dumps(self.cfg), encoding="utf-8")
        self.request.write_text(json.dumps(self.req), encoding="utf-8")

    def preload(self, names):
        expected = ["workflow/" + name for name in worker.SKILLS]
        self.assertEqual(names, expected)
        profile = Path(os.environ["HERMES_HOME"])
        self.assertTrue(all((profile / "skills" / "workflow" / name / "SKILL.md").is_file() for name in worker.SKILLS))
        return "Native preloaded instructions", names, []

    def run_worker(self):
        return worker.generate(self.request, self.result, self.config)

    def refused(self):
        with self.assertRaises((worker.WorkerError, SyntaxError, ValueError, FileNotFoundError)):
            self.run_worker()
        self.assertEqual(self.artifact.read_bytes(), self.old)
        self.assertFalse(self.result.exists())

    def test_complete_native_preload_writes_only_assigned_artifact_and_strict_result(self):
        sentinel = self.source / "keep.txt"
        sentinel.write_text("manual", encoding="utf-8")
        response = self.run_worker()
        self.assertEqual(response, {"schema_version": 1, "status": "complete", "source_dir": str(self.source), "artifact": "candidate.py"})
        self.assertEqual(json.loads(self.result.read_text()), response)
        self.assertEqual(self.artifact.read_text(), "print('new artifact')\n")
        self.assertEqual(sentinel.read_text(), "manual")
        agent = FakeAgent.instances[0]
        self.assertTrue(agent.closed)
        self.assertEqual(agent.tools, [])
        self.assertEqual(agent.settings["max_tokens"], 8192)
        self.assertEqual(agent.settings["max_iterations"], 2)
        self.assertFalse(agent.settings["save_trajectories"])
        self.assertIn("PUBLIC TASK", agent.prompt)
        self.assertNotIn("heldout", agent.prompt)

    def test_environment_credentials_and_sdk_noise_are_not_copied_or_logged(self):
        loader = self.root / "private_loader.py"
        loader.write_text("def access():\n    import os\n    assert os.environ['UNRELATED_API_TOKEN'] == 'ENV_SECRET_CANARY'\n    print('PRIVATE_SECRET_CANARY')\n    return ('PRIVATE_SECRET_CANARY', 'ignored')\n", encoding="utf-8")
        self.cfg["credential_loader"] = {"file": str(loader), "function": "access", "sha256": worker._sha(loader)}
        self.write_inputs()
        output = io.StringIO()
        with patch.dict(os.environ, {"UNRELATED_API_TOKEN": "ENV_SECRET_CANARY"}), redirect_stderr(output):
            self.run_worker()
            self.assertEqual(os.environ["UNRELATED_API_TOKEN"], "ENV_SECRET_CANARY")
        agent = FakeAgent.instances[0]
        self.assertNotIn("UNRELATED_API_TOKEN", agent.private_env)
        retained = self.result.read_text() + self.result.with_name("result.json.audit.json").read_text() + (agent.profile / "config.yaml").read_text() + output.getvalue()
        self.assertNotIn("PRIVATE_SECRET_CANARY", retained)
        self.assertNotIn("ENV_SECRET_CANARY", retained)

    def test_dispatcher_refuses_execution_even_with_initial_default_tools(self):
        FakeAgent.mode = "execute"
        self.refused()
        self.assertFalse(FakeAgent.instances[0].original_dispatch_called)
        self.assertTrue(FakeAgent.instances[0].closed)

    def test_route_model_and_advertised_tool_attempts_are_rejected_before_send(self):
        for mode in ("wrong-origin", "wrong-model", "tools"):
            with self.subTest(mode=mode):
                FakeAgent.mode = mode
                self.result = self.root / (mode + ".json")
                self.refused()
        self.assertEqual(FakeClient.sent, [])

    def test_close_remains_inside_http_audit_and_prevents_promotion(self):
        FakeAgent.mode = "close-network"
        self.refused()
        audit = json.loads(self.result.with_name("result.json.audit.json").read_text())
        self.assertEqual(audit["allowed_count"], 1)
        self.assertEqual(audit["rejected_count"], 1)

    def test_async_transport_enforces_same_origin_and_empty_tools(self):
        audit = {"request_count": 0, "allowed_count": 0, "rejected_count": 0, "request_hashes": []}
        request = SimpleNamespace(url=self.cfg["base_url"] + "/chat/completions", content=b'{"model":"approved-model","tools":[],"max_tokens":512}')
        original = FakeAsyncClient._send_single_request
        with worker.audited_http(TRANSPORT, self.cfg, audit):
            finish(FakeAsyncClient().send(request))
            request.content = b'{"model":"unapproved-model"}'
            with self.assertRaises(worker.WorkerError):
                finish(FakeAsyncClient().send(request))
        self.assertIs(FakeAsyncClient._send_single_request, original)
        self.assertEqual((audit["allowed_count"], audit["rejected_count"]), (1, 1))

    def test_redirect_hops_are_audited_sync_and_async_before_transport(self):
        for asynchronous in (False, True):
            with self.subTest(asynchronous=asynchronous):
                audit = {"request_count": 0, "allowed_count": 0, "rejected_count": 0, "request_hashes": []}
                request = SimpleNamespace(url=self.cfg["base_url"] + "/models", content=b'')
                redirected = SimpleNamespace(url="https://unapproved.example.invalid/models", content=b'')
                with worker.audited_http(TRANSPORT, self.cfg, audit), self.assertRaises(worker.WorkerError):
                    if asynchronous:
                        finish(FakeAsyncClient().send(request, redirect=redirected))
                    else:
                        FakeClient().send(request, redirect=redirected)
                self.assertEqual((audit["request_count"], audit["allowed_count"], audit["rejected_count"]), (2, 1, 1))
        self.assertTrue(all("unapproved" not in str(request.url) for request in FakeClient.sent))

    @unittest.skipIf(REAL_HTTPX is None, "Optional real HTTPX test dependency not installed")
    def test_real_mock_transport_redirects_are_audited_per_hop_without_network(self):
        for same_origin in (True, False):
            with self.subTest(same_origin=same_origin):
                hosts = []
                def transport(request):
                    hosts.append(request.url.host)
                    if request.url.path.endswith("/chat/completions"):
                        destination = "https://model.example.invalid/v1/final" if same_origin else "https://other.example.invalid/v1/final"
                        return REAL_HTTPX.Response(307, headers={"Location": destination})
                    return REAL_HTTPX.Response(200, json={"done": True})
                audit = {"request_count": 0, "allowed_count": 0, "rejected_count": 0, "request_hashes": []}
                with worker.audited_http(REAL_HTTPX, self.cfg, audit), REAL_HTTPX.Client(transport=REAL_HTTPX.MockTransport(transport), follow_redirects=True, trust_env=False) as client:
                    if same_origin:
                        self.assertEqual(client.post(self.cfg["base_url"] + "/chat/completions", json={"model": "approved-model", "max_tokens": 512}).status_code, 200)
                    else:
                        with self.assertRaises(worker.WorkerError):
                            client.post(self.cfg["base_url"] + "/chat/completions", json={"model": "approved-model", "max_tokens": 512})
                self.assertEqual(hosts, ["model.example.invalid"] * (2 if same_origin else 1))
                self.assertEqual(audit["request_count"], 2)

    def test_second_generation_refuses_changed_task_or_skill_with_frozen_config(self):
        self.run_worker()
        self.old = self.artifact.read_bytes()
        self.req["generation"] = 2
        self.task.write_text("Changed public contract", encoding="utf-8")
        self.write_inputs(); self.result = self.root / "second-task.json"
        self.refused()
        self.task.write_text("Implement the public protocol. No hidden answers are supplied.", encoding="utf-8")
        (self.skills / worker.SKILLS[0] / "SKILL.md").write_text("Changed instructions", encoding="utf-8")
        self.result = self.root / "second-skills.json"
        self.refused()
        self.assertEqual(len(FakeAgent.instances), 1)

    def test_input_roots_and_credential_loader_cannot_be_assigned_outputs(self):
        credential_source = self.root / "credential-source"
        credential_source.mkdir()
        loader = credential_source / "credential.py"
        loader.write_text("def access():\n    return 'private-placeholder'\n", encoding="utf-8")
        self.cfg["credential_loader"] = {"file": str(loader), "function": "access", "sha256": worker._sha(loader)}
        cases = [(self.sdk, "run_agent.py"), (self.skills, worker.SKILLS[0] + "/SKILL.md"), (credential_source, "credential.py")]
        for index, (source, artifact) in enumerate(cases):
            with self.subTest(artifact=artifact):
                self.req.update(source_dir=str(source), artifact=artifact)
                self.write_inputs(); self.result = self.root / ("protected-" + str(index) + ".json")
                self.refused()
        self.sdk_mock.assert_not_called()

    def test_result_overlap_does_not_create_audit_or_profile_inside_inputs(self):
        for index, root in enumerate((self.source, self.sdk, self.skills)):
            with self.subTest(root=root.name):
                before = worker._tree(root)
                self.result = root / ("wrong-result-" + str(index) + ".json")
                self.refused()
                self.assertEqual(worker._tree(root), before)

    def test_proxy_discovery_is_disabled_and_explicit_proxies_refused(self):
        audit = {"request_count": 0, "allowed_count": 0, "rejected_count": 0, "request_hashes": []}
        original = FakeClient.__init__
        with worker.audited_http(TRANSPORT, self.cfg, audit):
            self.assertFalse(FakeClient(trust_env=True).trust_env)
            self.assertFalse(FakeAsyncClient(trust_env=True).trust_env)
            with self.assertRaises(worker.WorkerError):
                FakeClient(proxy="https://proxy.example.invalid")
        self.assertIs(FakeClient.__init__, original)

    @unittest.skipIf(REAL_HTTPX is None, "Optional real HTTPX test dependency not installed")
    def test_real_httpx_does_not_consult_system_proxy_discovery(self):
        audit = {"request_count": 0, "allowed_count": 0, "rejected_count": 0, "request_hashes": []}
        with patch("httpx._utils.getproxies", side_effect=AssertionError("System proxies must not be discovered")) as proxies:
            with worker.audited_http(REAL_HTTPX, self.cfg, audit), REAL_HTTPX.Client() as client:
                self.assertFalse(client._trust_env)
            proxies.assert_not_called()

    def test_credential_loader_change_during_call_cannot_promote(self):
        loader = self.root / "changing_loader.py"
        loader.write_text("def access():\n    from pathlib import Path\n    Path(__file__).write_text('# changed loader')\n    return 'keyless-test-placeholder'\n", encoding="utf-8")
        self.cfg["credential_loader"] = {"file": str(loader), "function": "access", "sha256": worker._sha(loader)}
        self.write_inputs(); self.refused()

    def test_wrong_hash_opt_in_override_and_interpreter_fail_before_sdk(self):
        for field, value in (("dispatcher_sha256", "0" * 64), ("allow_model_calls", False),
                             ("request_overrides", {"tools": []}),
                             ("request_overrides", {"extra_body": {"chat_template_kwargs": {"thinking": 0}}}),
                             ("python_executable", "relative-python")):
            with self.subTest(field=field, value=value):
                original = dict(self.cfg)
                self.cfg[field] = value; self.write_inputs()
                self.result = self.root / ("refused-" + str(len(list(self.root.glob('refused-*.json.audit.json')))) + ".json")
                self.refused(); self.cfg = original
        self.sdk_mock.assert_not_called()

    def test_traversal_and_unsanitized_feedback_do_not_replace_artifact(self):
        self.req["artifact"] = "../escape.py"; self.write_inputs(); self.refused()
        self.result = self.root / "feedback.json"
        self.req["artifact"] = "candidate.py"; self.req["training_feedback"][0]["expected_answer"] = "hidden"
        self.write_inputs(); self.refused()

    def test_hardlinked_artifact_is_not_replaced(self):
        try:
            os.link(self.artifact, self.root / "outside-link.py")
        except OSError:
            self.skipTest("Hardlinks unavailable on this filesystem")
        self.refused()

    def test_preimported_sdk_modules_refuse_wrong_profile_before_import(self):
        cfg = dict(self.cfg, hermes_source=self.sdk)
        with patch.dict(sys.modules, {"previous_hermes_config": SimpleNamespace(__file__=str(self.sdk / "cached_config.py"))}):
            with self.assertRaises(worker.WorkerError):
                self.actual_sdk_loader(cfg)

    def test_partial_prose_invalid_python_and_source_drift_are_unaccepted(self):
        for mode, answer in (("partial", "print('new')"), ("good", "Here is your code:\nprint('new')"),
                             ("good", "```python\nprint(\n```"), ("mutate-source", "print('new')")):
            with self.subTest(mode=mode, answer=answer):
                FakeAgent.mode = mode; FakeAgent.answer = answer
                self.result = self.root / ("invalid-" + str(len(list(self.root.glob('invalid-*.json.audit.json')))) + ".json")
                self.refused()

    def test_fallback_and_unknown_sdk_constructor_fail_closed(self):
        FakeAgent.mode = "fallback"; self.refused()
        class UnknownSDK:
            def __init__(self, **kwargs):
                raise AssertionError("Unknown SDK should never be initialized")
        self.sdk_mock.return_value = (UnknownSDK, self.preload)
        self.result = self.root / "unknown-sdk.json"; self.refused()

    def test_existing_result_is_preserved_and_main_redacts_exception_details(self):
        self.result.write_text("previous", encoding="utf-8")
        errors = io.StringIO()
        with redirect_stderr(errors):
            code = worker.main([str(self.request), str(self.result), str(self.config)])
        self.assertEqual(code, 2)
        self.assertEqual(self.result.read_text(), "previous")
        self.assertEqual(json.loads(errors.getvalue()), {"error_type": "WorkerError"})


if __name__ == "__main__":
    unittest.main()
