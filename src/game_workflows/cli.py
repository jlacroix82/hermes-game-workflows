"""Command line entry point. Offline checks are the default."""
from __future__ import annotations
import argparse
import importlib.util
import importlib
import hashlib
import json
from pathlib import Path
import platform
import shutil
import sys
from . import __version__
from .files import Refused, atomic_json, data_root, ordinary

def _eval_module(name):
    # Source checkout and wheel share exactly the same canonical fixture files.
    root = ordinary(data_root() / "evals")
    package_name = "game_workflows._bundled_evals_" + hashlib.sha256(str(root).encode()).hexdigest()[:12]
    if package_name not in sys.modules:
        package_spec = importlib.util.spec_from_file_location(package_name, root / "__init__.py",
                                                             submodule_search_locations=[str(root)])
        package = importlib.util.module_from_spec(package_spec)
        sys.modules[package_name] = package
        package_spec.loader.exec_module(package)
    return importlib.import_module("." + name, package_name)

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("validate", "package"):
        p = sub.add_parser(name); p.add_argument("--root", type=Path)
        if name == "package": p.add_argument("--output", type=Path, required=True)
    sub.add_parser("doctor")
    p = sub.add_parser("verify"); p.add_argument("--archive", type=Path, required=True); p.add_argument("--manifest", type=Path, required=True)
    p = sub.add_parser("install"); p.add_argument("--profile", type=Path, required=True); p.add_argument("--source", type=Path); p.add_argument("--execute", action="store_true")
    p = sub.add_parser("rollback"); p.add_argument("--profile", type=Path, required=True); p.add_argument("--receipt", type=Path, required=True); p.add_argument("--execute", action="store_true")
    p = sub.add_parser("recover"); p.add_argument("--profile", type=Path, required=True); p.add_argument("--execute", action="store_true")
    p = sub.add_parser("evaluate"); p.add_argument("--output", type=Path, required=True); p.add_argument("--godot", type=Path); p.add_argument("--allow-engine", action="store_true")
    p = sub.add_parser("evolve"); p.add_argument("--spec", type=Path, required=True); p.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("demo"); p.add_argument("--output", type=Path, required=True)
    p = sub.add_parser("feedback", add_help=False); p.add_argument("args", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    try:
        if args.command == "doctor":
            result = {"toolkit_version": __version__, "python": platform.python_version(), "platform": platform.system(),
                      "data_available": (data_root() / "skills").is_dir(),
                      "tools_on_path": {name: shutil.which(name) is not None for name in ("hermes", "godot", "blender", "git")},
                      "engine_launched": False, "network_used": False,
                      "note": "Presence only; no engine/model/MCP capability or device acceptance inferred."}
        elif args.command in {"validate", "package", "verify"}:
            from . import repository
            if args.command == "validate": result = repository.validate((args.root or data_root()).absolute())
            elif args.command == "package": result = repository.package((args.root or data_root()).absolute(), args.output.absolute())
            else: result = repository.verify(args.archive, args.manifest)
        elif args.command in {"install", "rollback", "recover"}:
            from . import install
            if args.command == "install": result = install.install(args.profile, args.source, execute=args.execute)
            elif args.command == "rollback": result = install.rollback(args.profile, args.receipt, execute=args.execute)
            else: result = install.recover(args.profile, execute=args.execute)
        elif args.command == "feedback":
            path = data_root() / "skills/game-pipeline-builder/scripts/feedback_cycle.py"
            spec = importlib.util.spec_from_file_location("workflow_feedback", path)
            module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
            return module.main(args.args)
        elif args.command == "evaluate":
            result = _eval_module("runner").run_suite(args.output.absolute(), args.godot, allow_engine=args.allow_engine)
        elif args.command == "evolve":
            from .evolution import run_evolution
            result = run_evolution(args.spec.absolute(), args.output.absolute())
        else:
            output = ordinary(args.output)
            if output.exists(): raise Refused("Demo output must be a new directory")
            output.mkdir(parents=True, exist_ok=False)
            shutil.copytree(data_root() / "examples", output / "examples")
            result = _eval_module("evolution_worker").run_demo(output)
            atomic_json(output / "demo-receipt.json", result)
        print(json.dumps(result, indent=2, allow_nan=False))
        if isinstance(result, dict) and (result.get("passed") is False or result.get("status") == "failed"): return 1
        return 0
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print("Refused: " + str(exc), file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
