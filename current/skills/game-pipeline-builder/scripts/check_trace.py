"""Compare fixed-length, zero-based TRACE records from independent runs."""
import argparse
from pathlib import Path


def records(path, count):
    rows = []
    with path.open(encoding="utf-8") as log:
        for line in log:
            if not line.startswith("TRACE "):
                continue
            fields = line.split(maxsplit=2)
            if len(fields) != 3 or fields[1] != str(len(rows)):
                raise ValueError(f"{path}: invalid record at tick {len(rows)}")
            rows.append(fields[2].strip())
    if len(rows) != count:
        raise ValueError(f"{path}: expected {count} ticks, found {len(rows)}")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ticks", type=int)
    parser.add_argument("reference", type=Path)
    parser.add_argument("runs", type=Path, nargs="+")
    args = parser.parse_args()
    if args.ticks < 1:
        parser.error("ticks must be positive")
    try:
        expected = records(args.reference, args.ticks)
        for path in args.runs:
            actual = records(path, args.ticks)
            for tick, (left, right) in enumerate(zip(expected, actual)):
                if left != right:
                    parser.error(f"{path}: tick {tick} expected {left!r}, found {right!r}")
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"{len(args.runs) + 1} traces matched across {args.ticks} ticks")


if __name__ == "__main__":
    main()
