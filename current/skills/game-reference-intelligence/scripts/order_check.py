"""Resolve screen-position votes for an A/B run and its exact side swap."""
import argparse
import json
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("key", type=Path)
    for name in ("original", "swapped"):
        p.add_argument(name, choices=("A", "B", "?"))
    args = p.parse_args()
    key = json.loads(args.key.read_text())
    if {key[k]["input_number"] for k in "AB"} != {1, 2} or key["A"]["sha256"] == key["B"]["sha256"]:
        p.error("Invalid or duplicate comparison identities")
    if "?" in (args.original, args.swapped) or args.original == args.swapped:
        print(json.dumps({"result": "inconclusive", "reason": "uncertain or conflicting identities"}))
        return 2
    print(json.dumps({"result": "consistent preference", "clip": key[args.original]["sha256"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
