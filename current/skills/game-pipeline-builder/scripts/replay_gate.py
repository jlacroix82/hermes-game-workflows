"""Run off-host only on an authorized Godot runner. Supply a fresh evidence folder."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("project", type=Path)
    p.add_argument("ticks", type=int)
    p.add_argument("pack", type=Path)
    p.add_argument("evidence", type=Path)
    p.add_argument("--engine", default="godot")
    a = p.parse_args()
    project, pack, out = [x.resolve() for x in (a.project, a.pack, a.evidence)]
    script = project / "replay.gd"
    engine = shutil.which(a.engine)
    if not engine or not script.is_file() or not pack.is_file() or a.ticks < 1:
        p.error("Require engine, replay.gd, pack and positive tick count")
    if project in out.parents or os.name != "posix":
        p.error("Use an isolated Linux runner and evidence outside the project")
    out.mkdir(parents=True, exist_ok=False)
    with pack.open("rb") as f:
        (out/"pack.sha256").write_text(hashlib.file_digest(f,"sha256").hexdigest())
    logs = []
    for kind, args in [("source", ["--path",str(project)]), ("pack", ["--main-pack",str(pack)])]:
        for i in range(3):
            home = out / (kind + str(i))
            home.mkdir()
            env = dict(os.environ, HOME=str(home), XDG_DATA_HOME=str(home/"data"),
                       XDG_CONFIG_HOME=str(home/"config"), XDG_CACHE_HOME=str(home/"cache"),
                       TMPDIR=str(home))
            log = home.with_suffix(".log")
            with log.open("wb") as stream:
                result = subprocess.run([engine,"--headless","--fixed-fps","60",*args,
                    "--script",str(script)], cwd=home, env=env, timeout=45,
                    stdout=stream, stderr=subprocess.STDOUT)
            data = log.read_text(errors="replace")
            if result.returncode or any(x in data for x in ("ERROR:", "leaked", "REPLAY-FAIL")):
                sys.exit(f"Replay failed, inspect {log}")
            logs.append(log)
    subprocess.run([sys.executable,Path(__file__).with_name("check_trace.py"),
                    str(a.ticks),*logs],check=True)

if __name__ == "__main__":
    main()
