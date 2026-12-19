"""Check aligned game recordings and measure motion. Requires OpenCV and NumPy."""
import argparse
import csv
import json
from pathlib import Path
import cv2 as cv
import numpy as np

def read(prefix, states, signals):
    with prefix.with_suffix(".csv").open() as f:
        rows=list(csv.DictReader(f))
    if len(rows)<2 or any(int(r["frame"])!=i for i,r in enumerate(rows)):
        raise ValueError("Expected contiguous zero-based frame numbers")
    cap=cv.VideoCapture(str(prefix.with_suffix(".mp4")))
    fps=cap.get(cv.CAP_PROP_FPS)
    if not cap.isOpened() or fps<=0:
        raise ValueError("Cannot decode recording")
    size=None
    prev=None
    changes=[]
    try:
        for row in rows:
            ok,frame=cap.read()
            if not ok: raise ValueError("Truncated video")
            if size is None: size=frame.shape
            if size!=frame.shape: raise ValueError("Frame size changed")
            gray=cv.cvtColor(cv.resize(frame,(320,180),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
            if prev is not None: changes.append(float(cv.absdiff(gray,prev).mean()))
            prev=gray
        if cap.read()[0]: raise ValueError("Extra frames")
    finally:
        cap.release()
    data=dict(frames=len(rows),fps=fps,shape=size,peak_luma_change=float(max(changes)),
              peak_luma_frame=int(np.argmax(changes))+1)
    for signal in signals:
        values=np.array([float(r[signal]) for r in rows])
        if not np.all(np.isfinite(values)): raise ValueError(signal)
        jumps=np.abs(np.diff(values))
        data[signal]=dict(max_step=float(jumps.max()),at_frame=int(jumps.argmax())+1)
    return [[r[k] for k in states] for r in rows],data

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("before",type=Path)
    p.add_argument("after",type=Path)
    p.add_argument("--states",default="tick,phase,lane,score,shield")
    p.add_argument("--signals",default="x,roll,pitch,cam")
    a=p.parse_args()
    (left,b),(right,c)=[read(f,a.states.split(","),a.signals.split(",")) for f in (a.before,a.after)]
    if any(b[k]!=c[k] for k in ("frames","fps","shape")): p.error("Recording format mismatch")
    for i,(x,y) in enumerate(zip(left,right)):
        if x!=y: p.error(f"Unmatched state at frame {i}: {x} != {y}")
    print(json.dumps(dict(before=b,after=c),indent=2))

if __name__=="__main__":
    main()
