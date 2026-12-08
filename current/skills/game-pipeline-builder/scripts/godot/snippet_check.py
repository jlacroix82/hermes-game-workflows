#!/usr/bin/env python3
"""Compile full GDScript documentation examples in an explicitly disposable fixture.

Usage: python snippet_check.py DOC.md [OTHER.md...] --fixture DIR [--timeout 180]
The selected fixture must contain project.godot and a .godot-skills-disposable
file containing exactly godot-skills-snippet-fixture-v1. Create a fresh isolated
project for this purpose; fixture autoload initialization can execute code.
Only gdscript fenced full scripts with an explicit extends line are supported.
Other languages and partial snippets are not accepted as checked examples.
Source Markdown is never modified. Generated scripts remain under the fixture
for failure inspection. Compilation does not establish behavioral correctness.
"""
import argparse
import json
import os
from pathlib import Path
import re
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _godotx import emit
from gd_check import check

MARKER = "godot-skills-snippet-fixture-v1"
FENCE = re.compile(r"^```gdscript[ \t]*\r?\n(.*?)^```[ \t]*$", re.M | re.S)


def prepare(documents, fixture):
    fixture = Path(fixture).resolve()
    marker = fixture / ".godot-skills-disposable"
    if not (fixture / "project.godot").is_file() or not marker.is_file() or marker.read_text("utf-8").strip() != MARKER:
        raise ValueError("fixture requires project.godot and the explicit disposable-fixture marker")
    snippets = []
    for document in documents:
        path = Path(document).resolve()
        if path.suffix.lower() != ".md" or path.stat().st_size > 2_000_000:
            raise ValueError(f"expected a Markdown document up to 2 MB: {path}")
        for number, match in enumerate(FENCE.finditer(path.read_text("utf-8")), start=1):
            code = match.group(1)
            if not re.search(r"^extends\s+", code, re.M):
                raise ValueError(f"example {number} in {path} is not a full GDScript with explicit extends")
            snippets.append((path, number, code))
    if not 1 <= len(snippets) <= 200:
        raise ValueError("select between 1 and 200 full GDScript examples")
    destination = fixture / ("skills_snippets_" + uuid.uuid4().hex)
    destination.mkdir()
    mapping = []
    for index, (document, number, code) in enumerate(snippets):
        name = f"example_{index:03d}.gd"
        (destination / name).write_text(code, encoding="utf-8")
        mapping.append({"file": "res://" + (destination / name).relative_to(fixture).as_posix(),
                        "source": str(document), "example": number})
    return destination, mapping


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("documents", nargs="+")
    parser.add_argument("--fixture", required=True)
    parser.add_argument("--timeout", type=int, default=180)
    options = parser.parse_args(argv)
    if not 1 <= options.timeout <= 600:
        parser.error("timeout must be between 1 and 600 seconds")
    try:
        directory, examples = prepare(options.documents, options.fixture)
        result = check(Path(options.fixture).resolve(), [str(directory)], timeout=options.timeout)
        result.update(kind="gdscript-example-compilation", examples=examples,
                      generated_directory=str(directory), behavioral_validation=False)
    except (OSError, ValueError) as error:
        result = {"ok": False, "error": str(error)}
    emit(result)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
