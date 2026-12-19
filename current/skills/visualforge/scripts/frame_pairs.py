"""Pair two Godot capture runs by actual state. Requires Pillow."""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageDraw

def frames(prefix):
    result = {}
    for line in prefix.with_suffix(".log").read_text().splitlines():
        if not line.startswith("FRAME "):
            continue
        # FRAME request_tick rendered_tick phase score lane [branch]
        _, request, tick, phase, score, lane, *extra = line.split()
        branch = extra[0] if extra else ""
        key = (branch, int(tick), phase, int(score), int(lane))
        if len(extra)>1 or key in result or (branch and not branch.replace("-","").isalpha()):
            raise ValueError(f"Ambiguous frame {key}")
        path = prefix.parent / f"{prefix.name}{branch}{int(tick)}.png"
        if path in result.values():
            raise ValueError(f"Reused filename {path}. Give each route its own branch.")
        result[key] = path
    if not result:
        raise ValueError("Empty capture")
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("before","after","out"):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    left,right=frames(a.before),frames(a.after)
    if left.keys()!=right.keys():
        p.error(f"Unmatched states: {left.keys() ^ right.keys()}")
    a.out.mkdir(parents=True,exist_ok=False)
    report=[]
    for k in left:
        stem=f"{k[0]}{k[1]}"
        paths=[left[k],right[k]]
        with Image.open(paths[0]) as b,Image.open(paths[1]) as c:
            if b.size!=c.size:
                raise ValueError(f"Resolution changed at {k}")
            w,h=b.size
            panel=Image.new("RGB",(w*2,h+32),"#0d1323")
            draw=ImageDraw.Draw(panel)
            for i,img in enumerate((b,c)):
                panel.paste(img,(w*i,32))
                draw.text((w*i+12,9),("BEFORE","AFTER")[i]+f"    {k[2]}    TICK {k[1]}    SCORE {k[3]}    LANE {k[4]}",fill="white")
            panel.save(a.out/(stem+".png"))
            report.append(dict(state=k,dimensions=b.size,sha256=[hashlib.sha256(x.read_bytes()).hexdigest() for x in paths]))
    (a.out/"pairs.json").write_text(json.dumps(report,indent=2))
    print(f"{len(report)} paired states")

if __name__=="__main__":
    main()
