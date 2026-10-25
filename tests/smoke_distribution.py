"""Run from an installed wheel, outside the checkout; no engine or network."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

def main():
    with tempfile.TemporaryDirectory(prefix="game-workflows-wheel-", dir=os.environ.get("WORKFLOW_TEST_TEMP")) as temp:
        root = Path(temp)
        def run(*args):
            result = subprocess.run([sys.executable, "-m", "game_workflows.cli", *map(str, args)],
                                    cwd=root, capture_output=True, text=True, timeout=90)
            if result.returncode:
                raise RuntimeError(result.stderr + result.stdout)
            return json.loads(result.stdout)
        assert run("doctor")["data_available"]
        run("validate")
        run("evaluate", "--output", root / "evaluation")
        run("demo", "--output", root / "demo")
        profile = root / "Hermes profile"; profile.mkdir()
        assert run("install", "--profile", profile)["action"] == "plan-only"
        receipt = run("install", "--profile", profile, "--execute")
        assert run("rollback", "--profile", profile, "--receipt", receipt["receipt"], "--execute")["action"] == "rolled-back"
        print(json.dumps({"status": "wheel-smoke-passed", "engine_launched": False, "network_used": False}))

if __name__ == "__main__": main()
