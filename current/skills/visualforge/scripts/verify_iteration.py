"""Verify a private, mechanics-preserving video iteration. Python 3.11+."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def video(path):
    """Reject corrupt, empty or truncated captures before hashing."""
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                            "-show_entries", "stream=nb_frames,width,height,avg_frame_rate",
                            "-of", "json", str(path)], capture_output=True, timeout=30)
    if probe.returncode:
        raise ValueError(f"Unreadable clip {path}")
    streams = json.loads(probe.stdout)["streams"]
    if not streams or int(streams[0].get("nb_frames", 0)) < 2:
        raise ValueError(f"Missing frames in {path}")
    decode = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(path),
                             "-map", "0:v:0", "-progress", "pipe:1", "-f", "null", "-"],
                            capture_output=True, timeout=120, text=True)
    frames = [line for line in decode.stdout.splitlines() if line.startswith("frame=")]
    if decode.returncode or not frames or int(frames[-1].split("=")[1]) != int(streams[0]["nb_frames"]):
        raise ValueError(f"Decode failed for {path}")
    return digest(path), streams[0]


def verify(root, ticks):
    def require(condition, message):
        if not condition:
            raise ValueError(message)

    require(ticks > 0, "Supply a positive trace length")
    result = {}
    reference = None
    for name in ("before", "after"):
        folder = root / name
        gate = folder / "gate"
        packs = list((folder / "pack").glob("*.pck"))
        require(len(packs) == 1, "Expected one pack per iteration")
        pack = digest(packs[0])
        require(pack == (gate / "pack.sha256").read_text().strip(), "Pack changed")
        for mode in ("source", "pack"):
            for i in range(3):
                path = gate / f"{mode}{i}.log"
                log = path.read_bytes()
                require(not any(tag in log for tag in (b"ERROR:", b"leaked", b"REPLAY-FAIL")), str(path))
                trace = [line for line in log.splitlines() if line.startswith(b"TRACE ")]
                require(len(trace) == ticks and all(line.startswith(f"TRACE {k} ".encode())
                        for k, line in enumerate(trace)), f"Incomplete trace {path}")
                if reference is None:
                    reference = trace
                require(trace == reference, f"Simulation changed in {path}")
        replay = digest(folder / "replay.gd")
        require(replay == digest(root / "frozen.gd"), "Replay changed")
        sha, stream = video(root / (name + ".mp4"))
        result[name] = dict(pack=pack, replay=replay, video=sha, stream=stream)
    require(result["before"]["stream"] == result["after"]["stream"], "Mismatched streams")
    for key in ("pack", "video"):
        require(result["before"][key] != result["after"][key], "Unchanged " + key)
    for clip, log in (("before-review", "critique"), ("before-review", "refine"), ("review", "decision")):
        sha, _ = video(root / (clip + ".mp4"))
        require("MP4 attached " + sha in (root / (log + ".log")).read_text(errors="replace").splitlines(),
                "Missing attachment evidence for " + log)
        result[log] = sha
    result["ticks"] = ticks
    result["trace"] = hashlib.sha256(b"\n".join(reference)).hexdigest()
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("ticks", type=int)
    args = parser.parse_args()
    print(json.dumps(verify(args.root, args.ticks), indent=2))
