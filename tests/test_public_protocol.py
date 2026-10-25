"""Execute public examples; never read evaluator-only expected answers."""
from __future__ import annotations
import copy
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "evals" / "protocol"
SCHEMA = json.loads((PROTOCOL / "schema.json").read_text(encoding="utf-8"))
EXAMPLES = json.loads((PROTOCOL / "examples.json").read_text(encoding="utf-8"))["examples"]


def equal(left, right):
    if isinstance(left, bool) or isinstance(right, bool):
        return type(left) is type(right) and left == right
    if isinstance(left, (int, float)) and isinstance(right, (int, float)):
        return math.isfinite(left) and math.isfinite(right) and left == right
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(equal(left[k], right[k]) for k in left)
    if isinstance(left, list):
        return len(left) == len(right) and all(equal(a, b) for a, b in zip(left, right))
    return left == right


def validate(value, schema):
    """Validate precisely the standard JSON Schema keywords our schema uses."""
    if "$ref" in schema:
        child = SCHEMA
        for part in schema["$ref"].removeprefix("#/").split("/"):
            child = child[part]
        validate(value, child)
    if "const" in schema and not equal(value, schema["const"]):
        raise ValueError("Wrong constant")
    if "enum" in schema and not any(equal(value, v) for v in schema["enum"]):
        raise ValueError("Outside enum")
    number = isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)
    types = {"object": isinstance(value, dict), "array": isinstance(value, list),
             "string": isinstance(value, str), "boolean": isinstance(value, bool),
             "number": number, "integer": number and int(value) == value}
    if "type" in schema and not types[schema["type"]]:
        raise ValueError("Wrong JSON type")
    if isinstance(value, dict):
        if set(schema.get("required", [])) - value.keys():
            raise ValueError("Required field absent")
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False and value.keys() - properties.keys():
            raise ValueError("Unexpected field")
        for key, child in properties.items():
            if key in value:
                validate(value[key], child)
    if isinstance(value, list):
        if not schema.get("minItems", 0) <= len(value) <= schema.get("maxItems", math.inf):
            raise ValueError("Wrong array length")
        for child in value:
            validate(child, schema.get("items", {}))
    if isinstance(value, str) and "pattern" in schema and not re.search(schema["pattern"], value):
        raise ValueError("Wrong string format")
    if number and not schema.get("minimum", -math.inf) <= value <= schema.get("maximum", math.inf):
        raise ValueError("Outside numeric range")
    for child in schema.get("allOf", []):
        validate(value, child)
    if "oneOf" in schema:
        matches = 0
        for child in schema["oneOf"]:
            try:
                validate(value, child)
                matches += 1
            except ValueError:
                pass
        if matches != 1:
            raise ValueError("Must match exactly one wire shape")
    if "if" in schema:
        try:
            validate(value, schema["if"])
        except ValueError:
            pass
        else:
            validate(value, schema.get("then", {}))


class PublicProtocolTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix=".public-protocol-", dir=ROOT.parent)
        self.directory = Path(self.temporary.name)

    def tearDown(self):
        self.temporary.cleanup()
        self.assertFalse(self.directory.exists())

    def execute(self, request):
        env = {k: v for k, v in os.environ.items() if k.upper() in {"PATH", "SYSTEMROOT", "WINDIR", "PATHEXT"}}
        env.update(HOME=str(self.directory), USERPROFILE=str(self.directory), TMP=str(self.directory),
                   TEMP=str(self.directory), PYTHONIOENCODING="utf-8")
        result = subprocess.run([sys.executable, "-I", "-B", str(ROOT / "evals" / "reference_candidate.py")],
                                input=json.dumps(request), text=True, encoding="utf-8", capture_output=True,
                                cwd=self.directory, env=env, timeout=5, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_public_examples_execute_against_declared_shapes_and_results(self):
        for index, example in enumerate(EXAMPLES):
            with self.subTest(example=example["id"]):
                request = copy.deepcopy(example["request"])
                if example.get("fixture_files"):
                    inputs = self.directory / str(index)
                    inputs.mkdir()
                    for relative, content in example["fixture_files"].items():
                        path = inputs / relative
                        path.parent.mkdir(parents=True, exist_ok=True)
                        path.write_bytes(content.encode("utf-8"))
                    self.assertEqual(request["input_root"], "${INPUT_ROOT}")
                    request["input_root"] = str(inputs.resolve())
                validate(request, SCHEMA["$defs"][example["request_schema"]])
                observed = self.execute(request)
                validate(observed, SCHEMA["$defs"][example["response_schema"]])
                validate(request, SCHEMA)
                validate(observed, SCHEMA)
                self.assertTrue(equal(observed, example["response"]), example["id"])

    def test_action_action_alias_is_not_a_type_discriminator(self):
        malformed = {"kind": "game", "mode": "puzzle", "actions": [{"action": "start"}]}
        with self.assertRaises(ValueError):
            validate(malformed, SCHEMA["$defs"]["game_request"])

    def test_flattened_management_resources_are_rejected(self):
        example = next(e for e in EXAMPLES if e["id"] == "management-id-once-and-nested-resources")
        malformed = copy.deepcopy(example["response"])
        malformed["state"].update(malformed["state"].pop("resources"))
        with self.assertRaises(ValueError):
            validate(malformed, SCHEMA["$defs"]["management_response"])

    def test_schema_alias_cannot_replace_schema_version(self):
        malformed = copy.deepcopy(EXAMPLES[0]["response"])
        malformed["save"]["schema"] = malformed["save"].pop("schema_version")
        with self.assertRaises(ValueError):
            validate(malformed, SCHEMA["$defs"]["action_response"])

    def test_unknown_saved_session_is_preserved_without_resuming(self):
        observed = self.execute(EXAMPLES[0]["request"])
        self.assertEqual(observed["state"], {"mode": "action", "phase": "title", "feedback": "Ready"})
        self.assertEqual(observed["save"]["session"], {"phase": "playing", "score": 47})
        reloaded = self.execute({"kind": "game", "mode": "management", "save": observed["save"]})
        self.assertEqual(reloaded["save"], observed["save"])
        self.assertEqual(reloaded["state"], {"mode": "management", "phase": "title", "feedback": "Ready"})

    def test_start_while_playing_does_not_reset_resources_or_runs(self):
        observed = self.execute({"kind": "game", "mode": "management", "actions": [
            {"type": "start"}, {"type": "rest", "id": "public-camp"}, {"type": "start"}]})
        validate(observed, SCHEMA["$defs"]["management_response"])
        self.assertEqual(observed["state"]["resources"], {"fuel": 6, "lift": 3, "credits": 0})
        self.assertEqual(observed["state"]["processed"], ["public-camp"])
        self.assertEqual(observed["state"]["feedback"], "Applied")
        self.assertEqual(observed["save"]["lifetime"]["runs"], 1)

    def test_failed_id_can_retry_after_enough_resource_recovery(self):
        actions = [{"type": "start"}, {"type": "rest", "id": "warmup"}]
        actions += [{"type": "haul", "id": name} for name in ("red", "blue", "green", "retry")]
        actions += [{"type": "rest", "id": "refill-A"}, {"type": "haul", "id": "retry"},
                    {"type": "rest", "id": "refill-B"}, {"type": "haul", "id": "retry"}]
        observed = self.execute({"kind": "game", "mode": "management", "actions": actions})
        validate(observed, SCHEMA["$defs"]["management_response"])
        self.assertEqual(observed["state"]["resources"], {"fuel": 0, "lift": 1, "credits": 12})
        self.assertEqual(observed["state"]["processed"], ["warmup", "red", "blue", "green", "refill-A", "refill-B", "retry"])
        self.assertEqual(observed["state"]["phase"], "playing")
        self.assertEqual(observed["state"]["feedback"], "Applied")
        self.assertEqual(observed["save"]["lifetime"]["wins"], 0)

    def test_examples_cover_three_workstreams_and_real_terminal_results(self):
        self.assertEqual({e["request"]["kind"] for e in EXAMPLES}, {"game", "pipeline", "marketing"})
        for phase in ("won", "lost"):
            cases = [e for e in EXAMPLES if e["request"]["kind"] == "game" and e["response"]["state"]["phase"] == phase]
            self.assertTrue(cases)
            for example in cases:
                self.assertEqual(self.execute(example["request"])["state"]["phase"], phase)


if __name__ == "__main__":
    unittest.main()
