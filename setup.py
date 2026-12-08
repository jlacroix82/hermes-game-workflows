"""Bundle canonical skills and fixtures; no source-tree duplication to maintain."""
from pathlib import Path
import shutil
from setuptools import setup
from setuptools.command.build_py import build_py

class BundleData(build_py):
    def run(self):
        super().run()
        target = Path(self.build_lib) / "game_workflows" / "data"
        # This directory is generated entirely by this command. Reusing an old
        # copy would silently ship files deleted from the canonical fixtures.
        generated_root = Path(self.build_lib).resolve() / "game_workflows"
        if target.is_symlink() or target.resolve().parent != generated_root:
            raise RuntimeError("Unsafe generated bundle destination")
        if target.exists():
            for item in (target, *target.rglob("*")):
                if item.is_symlink() or getattr(item.lstat(), "st_file_attributes", 0) & 0x400:
                    raise RuntimeError("Linked generated bundle paths are unsupported")
            shutil.rmtree(target)
        for name in ("skills", "current", "evals", "examples"):
            source = Path(__file__).parent / name
            if name == "current" and not source.exists():
                continue
            shutil.copytree(source, target / name,
                            dirs_exist_ok=False,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".godot", ".git", ".venv",
                                                         "data", "*.egg-info", "*.log", "*.tmp"))

setup(cmdclass={"build_py": BundleData})
