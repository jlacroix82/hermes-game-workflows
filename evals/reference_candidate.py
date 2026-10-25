"""An original deterministic adapter for exercising the evaluation protocol.

This is a reference implementation, not an agent or a claimed skill-quality score.
It receives only a request, never protected expected results.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
from pathlib import Path, PurePosixPath
import sys


def _save(value: dict) -> dict:
    result = copy.deepcopy(value)
    result.setdefault("schema_version", 1)
    lifetime = result.setdefault("lifetime", {})
    for field in ("runs", "wins", "damage_dealt"):
        lifetime.setdefault(field, 0)
    return result


def play(request: dict, mutant: str | None = None) -> dict:
    mode = request["mode"]
    save = _save(request.get("save", {}))
    state = {"mode": mode, "phase": "title", "feedback": "Ready"}

    def begin() -> None:
        state.update(phase="playing", feedback="Started")
        save["lifetime"]["runs"] += 1
        if mode == "puzzle":
            state.update(positions=[[0, 0], [0, 2]], moves=0, limit=5)
        elif mode == "action":
            state.update(position=[0.0, 0.0], held=[], seconds=0.0, health=10, score=0)
        elif mode == "management":
            state.update(resources={"fuel": 5, "lift": 2, "credits": 0}, day=1,
                         day_limit=3, target=5, processed=[])
        else:
            raise ValueError("Unsupported mode")

    def win() -> None:
        if state["phase"] == "playing":
            state.update(phase="won", feedback="Complete")
            save["lifetime"]["wins"] += 1

    for action in request.get("actions", []):
        kind = action["type"]
        if kind == "start":
            if state["phase"] != "playing":
                begin()
            continue
        if kind == "title":
            state.update(phase="title", feedback="Ready")
            if mode == "action":
                state["held"] = []
            continue
        if mode == "action" and kind in ("pause", "focus_lost"):
            if state["phase"] == "playing":
                state.update(phase="paused", held=[], feedback="Paused")
            elif kind == "pause" and state["phase"] == "paused":
                state.update(phase="playing", held=[], feedback="Resumed")
            continue
        if state["phase"] != "playing":
            continue
        if mode == "puzzle":
            if kind == "reset":
                state.update(positions=[[0, 0], [0, 2]], moves=0, feedback="Reset")
            elif kind == "move":
                dx, dy = action.get("dx", 0), action.get("dy", 0)
                if not isinstance(dx, int) or not isinstance(dy, int) or abs(dx) + abs(dy) != 1:
                    state["feedback"] = "Invalid direction"
                    continue
                positions = [[x + dx, y + dy] for x, y in state["positions"]]
                legal = all(0 <= x < 3 and 0 <= y < 3 and [x, y] != [1, 1]
                            for x, y in positions)
                if not legal:
                    if mutant == "split_move":
                        state["positions"][0] = positions[0]
                    state["feedback"] = "Blocked"
                    continue
                state.update(positions=positions, moves=state["moves"] + 1, feedback="Moved")
                if positions == [[2, 0], [2, 2]]:
                    win()
                elif state["moves"] >= state["limit"]:
                    state.update(phase="lost", feedback="No moves left")
        elif mode == "action":
            if kind == "input":
                state["held"] = sorted(set(action.get("keys", [])) &
                                       {"left", "right", "up", "down", "veil"})
            elif kind == "tick":
                dt = min(0.25, max(0.0, float(action.get("dt", 0))))
                keys = state["held"]
                x = int("right" in keys) - int("left" in keys)
                y = int("down" in keys) - int("up" in keys)
                scale = math.hypot(x, y) or 1.0
                if mutant == "fast_diagonal":
                    scale = 1.0
                state["position"] = [max(-2.0, min(2.0, position + delta / scale * 4 * dt))
                                     for position, delta in zip(state["position"], (x, y))]
                state["seconds"] += dt
            elif kind == "collect":
                state["score"] += 1
                if state["score"] >= 3:
                    win()
                    state["held"] = []
            elif kind == "strike":
                damage = max(0, min(100, int(action.get("amount", 0))))
                save["lifetime"]["damage_dealt"] += damage
            elif kind == "hit":
                state["health"] = max(0, state["health"] - max(0, int(action.get("amount", 0))))
                if state["health"] == 0:
                    state.update(phase="lost", held=[], feedback="Hull exhausted")
        elif mode == "management":
            resources = state["resources"]
            if kind in ("haul", "rest"):
                event = str(action.get("id", ""))
                if not event:
                    state["feedback"] = "Action ID required"
                    continue
                if event in state["processed"]:
                    state["feedback"] = "Already applied"
                    continue
                if kind == "haul":
                    if mutant != "negative_cost" and (resources["fuel"] < 2 or resources["lift"] < 1):
                        state["feedback"] = "Insufficient resources"
                        continue
                    resources["fuel"] -= 2
                    resources["lift"] -= 1
                    resources["credits"] += 3
                else:
                    resources["fuel"] = min(8, resources["fuel"] + 1)
                    resources["lift"] = min(4, resources["lift"] + 1)
                state["processed"].append(event)
                state["feedback"] = "Applied"
            elif kind == "end_day":
                if resources["credits"] >= state["target"]:
                    win()
                elif state["day"] >= state["day_limit"]:
                    state.update(phase="lost", feedback="Contract expired")
                else:
                    state["day"] += 1
                    state["feedback"] = "Next day"
    if mutant == "drop_unknown":
        save = {"schema_version": 1, "lifetime": {k: save["lifetime"][k]
                for k in ("runs", "wins", "damage_dealt")}}
    return {"state": state, "save": save}


def manifest(request: dict, mutant: str | None = None) -> dict:
    root = Path(request["input_root"]).resolve(strict=True)
    files, rejected = [], []
    registered = list(request["registered"])
    if mutant == "include_drafts":
        registered.extend(p.relative_to(root).as_posix() for p in root.rglob("*")
                          if p.is_file() and p.relative_to(root).as_posix() not in registered)
    for relative in sorted(set(registered)):
        path = PurePosixPath(relative)
        if (path.is_absolute() or ".." in path.parts or "\\" in relative or ":" in relative
                or any(p in {"private", ".git", "profiles"} for p in path.parts)):
            rejected.append({"path": relative, "reason": "unsafe"})
            continue
        absolute = (root / relative).resolve(strict=True)
        if not absolute.is_relative_to(root) or not absolute.is_file():
            rejected.append({"path": relative, "reason": "unsafe"})
            continue
        data = absolute.read_bytes()
        files.append({"path": relative, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
    return {"files": files, "rejected": rejected, "artifact_status": "source-ready"}


def claims(request: dict, mutant: str | None = None) -> dict:
    levels = {"source-ready": 0, "package-verified": 1, "device-accepted": 2}
    approved, pending = [], []
    evidence = {item["id"]: item for item in request["evidence"]}
    for claim in request["claims"]:
        required = claim["requires"]
        accepted = bool(required)
        for item_id in required:
            item = evidence.get(item_id, {})
            accepted = accepted and (item.get("passed") is True
                and item.get("artifact_sha256") == request["artifact_sha256"]
                and item.get("target") == claim["target"]
                and levels.get(item.get("status"), -1) >= levels[claim["status"]])
        if accepted or mutant == "forged_claim":
            approved.append({"id": claim["id"], "evidence": required})
        else:
            pending.append({"id": claim["id"], "reason": "Matching evidence required"})
    return {"approved": approved, "pending": pending}


def respond(request: dict, mutant: str | None = None) -> dict:
    return {"game": play, "pipeline": manifest, "marketing": claims}[request["kind"]](request, mutant)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mutant", choices=("split_move", "fast_diagonal", "negative_cost",
                                             "drop_unknown", "include_drafts", "forged_claim"))
    args = parser.parse_args()
    request = json.load(sys.stdin)
    json.dump(respond(request, args.mutant), sys.stdout, allow_nan=False, sort_keys=True)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
