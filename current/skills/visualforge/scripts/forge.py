"""Generate a static Cube prop and a Sculta module in a fresh work directory."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt")
    parser.add_argument("recipe", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--source", type=Path, help="Reuse a reviewed Cube OBJ")
    parser.add_argument("--faces", type=int, default=9000)
    parser.add_argument("--island-limit", type=int, default=0)
    parser.add_argument("--height", type=float, default=.85)
    args = parser.parse_args()
    if args.faces < 4 or args.height <= 0 or args.island_limit < 0:
        parser.error("Invalid mesh budget, scale or island threshold")
    dest = args.output.resolve()
    if dest.exists():
        parser.error("Choose a fresh output folder")
    dest.parent.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="forge-",dir=dest.parent))
    print("Work and logs",work,flush=True)
    def run(name,command,seconds):
        with (work/(name+".log")).open("w") as log:
            subprocess.run(command,timeout=seconds,stdout=log,stderr=subprocess.STDOUT,check=True)
    run("sculta",[os.environ["SCULTA"],"eval","--scene","--strict","--no-fs","--out",
                  work/"module.glb",args.recipe.resolve()],30)
    source = args.source
    if source is None:
        weights = Path(os.environ["CUBE_WEIGHTS"])
        run("cube",[sys.executable,"-m","cube3d.generate","--config-path",os.environ["CUBE_CONFIG"],
            "--gpt-ckpt-path",weights/"shape_gpt.safetensors","--shape-ckpt-path",weights/"shape_tokenizer.safetensors",
            "--output-dir",work,"--disable-postprocessing","--prompt",args.prompt],480)
        source = work/"output.obj"
    if not source.stat().st_size:
        raise ValueError("Empty Cube output")
    helper = Path(__file__).with_name("forge_blender.py")
    run("blender",["blender","-b","-t","4","--python-exit-code","1","-P",helper,"--",
        source.resolve(),work,str(args.faces),str(args.island_limit),str(args.height)],120)
    files = [work/"module.glb",work/"prop.glb"]
    for file in files:
        if file.read_bytes()[:4]!=b"glTF":
            raise ValueError(file)
    decoder = "cached-obj" if args.source else ("cpu-marching-cubes" if
        "falling back to CPU version" in (work/"cube.log").read_text(errors="replace") else "see-cube-log")
    manifest = dict(decoder=decoder,faces=args.faces,height=args.height,island_limit=args.island_limit,
                    prompt=args.prompt,recipe=digest(args.recipe),source=digest(source),
                    reused=args.source is not None,outputs={p.name:digest(p) for p in files})
    (work/"manifest.json").write_text(json.dumps(manifest,indent=2))
    work.rename(dest)

if __name__=="__main__":
    main()
