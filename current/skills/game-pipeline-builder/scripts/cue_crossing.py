"""Estimate timing from a manually verified monotonic screen-space cue track."""
import argparse
import json
import math
from pathlib import Path


def crossing(rows, target):
    if len(rows) < 2 or not all(math.isfinite(v) for pair in rows for v in pair):
        raise ValueError("Insufficient samples or nonfinite coordinates")
    direction = 1 if rows[-1][1] > rows[0][1] else -1
    hits = []
    for (i, a), (j, b) in zip(rows, rows[1:]):
        if j != i + 1 or (b-a)*direction < 0:
            raise ValueError("Track must be consecutive and monotonic")
        if a != b and min(a,b) <= target <= max(a,b):
            hits.append(i + (target-a)/(b-a))
    if not hits or hits[0] != hits[-1]:
        raise ValueError("Missing or ambiguous crossing")
    return hits[0]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("track", type=Path)
    p.add_argument("target", type=float)
    p.add_argument("event", type=int)
    p.add_argument("fps", type=float)
    p.add_argument("tolerance", type=float, help="allowed offset in frames")
    a = p.parse_args()
    if not (0 < a.fps < math.inf and 0 <= a.tolerance < math.inf):
        p.error("Invalid fps or tolerance")
    try:
        frame = crossing(json.loads(a.track.read_text()), a.target)
    except (TypeError, ValueError, OSError) as e:
        p.error(str(e))
    offset = frame - a.event
    print(json.dumps(dict(crossing=frame,offset_frames=offset,offset_ms=1000*offset/a.fps)))
    raise SystemExit(int(abs(offset) > a.tolerance))
