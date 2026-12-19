"""Build a private two-clip reference sheet and separate reviewer key."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import secrets
import cv2
import numpy as np


def samples(path):
    if not path.is_file():
        raise ValueError("Expected local file")
    with path.open("rb") as f:
        sha = hashlib.file_digest(f, "sha256").hexdigest()
    cap = cv2.VideoCapture(str(path.resolve()))
    try:
        fps = cap.get(cv2.CAP_PROP_FPS)
        count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if not math.isfinite(fps) or fps <= 0 or not 6 <= count <= 36000:
            raise ValueError("Supply a short video with valid frame rate")
        indices = np.linspace(0, count - 1, 6, dtype=int).tolist()
        frames = []
        for i in range(count):
            ok, frame = cap.read()
            if not ok:
                raise ValueError(f"Missing frame {i}")
            if i in indices:
                h, w = frame.shape[:2]
                scale = min(512 / w, 288 / h)
                thumb = cv2.resize(frame, (max(1, round(w*scale)), max(1, round(h*scale))),
                                   interpolation=cv2.INTER_AREA)
                frames.append((thumb, i / fps))
        if cap.read()[0]:
            raise ValueError("Unexpected extra frame")
        return frames, dict(sha256=sha, frames=count, fps=fps, sample_frames=indices)
    finally:
        cap.release()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("clips", type=Path, nargs=2)
    args = parser.parse_args()
    board = np.full((6*324, 1040, 3), (33, 22, 12), np.uint8)
    key = {}
    order = [0, 1]
    secrets.SystemRandom().shuffle(order)
    for column, src in enumerate(order):
        label = "AB"[column]
        frames, meta = samples(args.clips[src])
        key[label] = dict(input_number=src+1, **meta)
        for row, (frame, t) in enumerate(frames):
            h, w = frame.shape[:2]
            x = 520*column + (520-w)//2
            y = 324*row + 32 + (288-h)//2
            board[y:y+h,x:x+w] = frame
            cv2.putText(board, f"{label}   ~{t:.2f}s", (520*column+8,324*row+23),
                        cv2.FONT_HERSHEY_SIMPLEX, .59, (224,230,205), 1, cv2.LINE_AA)
    if key["A"]["sha256"] == key["B"]["sha256"]:
        parser.error("Identical clips")
    args.out.mkdir(mode=0o700, exist_ok=False)
    if not cv2.imwrite(str(args.out / "board.jpg"), board):
        raise OSError("Could not save sheet")
    (args.out / "private-key.json").write_text(json.dumps(key, indent=2))


if __name__ == "__main__":
    main()
