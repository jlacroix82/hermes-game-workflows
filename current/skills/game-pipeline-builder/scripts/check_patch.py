"""Check disposable Godot edits against a trusted script snapshot before import."""
import argparse
import re
from pathlib import Path


def methods(source):
    return set(re.findall(r"^(?:static\s+)?func\s+(\w+)", source, re.M))


def check(old, new):
    if not new.strip() or old == new:
        return "empty or unchanged edit"
    lost = sorted(methods(old) - methods(new))
    if len(lost) >= 4 or len(new) < 0.65 * len(old):
        return "excessive deletion, missing " + ", ".join(lost)
    return None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("edited", type=Path)
    args = parser.parse_args()
    error = check(args.snapshot.read_text(encoding="utf-8"), args.edited.read_text(encoding="utf-8"))
    if error:
        parser.error(error)
