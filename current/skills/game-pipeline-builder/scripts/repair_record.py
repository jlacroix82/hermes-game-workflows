"""Record a single-script Godot repair trial and protect the external oracle."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project",type=Path)
    parser.add_argument("record",type=Path)
    parser.add_argument("log",type=Path)
    parser.add_argument("--parent",type=Path)
    parser.add_argument("--author",required=True)
    args = parser.parse_args()
    base = args.project.resolve()
    out = args.record.resolve()
    if base == out or base in out.parents:
        parser.error("Keep records outside the project")
    files = ["project.godot","main.tscn","replay.gd","main.gd"]
    hashes = {name:digest(base/name) for name in files}
    for path in sorted((base/"assets").rglob("*.glb")):
        hashes[path.relative_to(base).as_posix()] = digest(path)
    data = {"author":args.author,"inputs":hashes,"log":digest(args.log)}
    if args.parent:
        previous = args.parent/"record.json"
        old = json.loads(previous.read_text())["inputs"]
        changed = sorted(k for k in set(old)|set(hashes) if hashes.get(k)!=old.get(k))
        data.update(parent=digest(previous),changed=changed)
    out.mkdir(parents=True)
    shutil.copyfile(base/"main.gd",out/"main.gd")
    shutil.copyfile(args.log,out/"diagnostics.log")
    (out/"record.json").write_text(json.dumps(data,indent=2))
    if args.parent and changed != ["main.gd"]:
        sys.exit(f"Reject unchanged script or changed controls: {changed}")

if __name__ == "__main__":
    main()
