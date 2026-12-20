import os
import json
import shutil
from pathlib import Path
from bridge import call

def test_basic():
    s = call(reset=True)
    assert s['x'] == -5
    assert s['z'] == 0
    assert s['bones'] >= 5
    assert len(s['animations']) > 0
    assert s['won'] == False
    assert s['hits'] == 0
    assert 'pid' in s

def test_diagonal():
    call(reset=True)
    d = call(x=1, z=1, steps=1)
    dx = d['x'] - (-5)
    dz = d['z'] - 0
    length = (dx**2 + dz**2)**0.5
    assert abs(length - 0.1) < 0.002

def test_repeated_right():
    call(reset=True)
    for i in range(4):
        d = call(x=1, steps=10)
    assert d['hits'] > 0
    assert d['x'] < -2.8
    assert d['won'] == False

def test_walk_and_strafe():
    call(reset=True)
    d = call(x=-1, steps=12)
    d = call(x=-1, steps=12)
    assert d['x'] == -6.5
    for _ in range(3): d = call(z=1, steps=12)
    assert d['z'] == 2.5

def test_invalid():
    call(reset=True)
    try:
        call(x=2)
        assert False, "Should have raised ValueError"
    except ValueError:
        pass

def play(capture):
    call(reset=True)
    results = []
    output_dir = Path(os.environ["PIER_OUTPUT"]) / "frames"
    output_dir.mkdir(parents=True, exist_ok=True)
    for i, (x, z) in enumerate([(0, 1)]*10 + [(1, 0)]*50 + [(0, -1)]*10):
        state = call(x=x, z=z, steps=2, capture=capture)
        results.append((state['x'], state['z'], state['won'], state['hits']))
        if capture:
            src = Path(os.environ["PIER_MAIL"]) / "frame.jpg"
            dst = output_dir / f"{i:03d}.jpg"
            shutil.copy2(src, dst)
    assert state['won']
    # Check terminal freeze by moving again
    frozen = call(x=1, z=1, steps=1)
    assert frozen['x'] == state['x'] and frozen['z'] == state['z']
    return results

def main():
    test_basic()
    test_diagonal()
    test_repeated_right()
    test_walk_and_strafe()
    test_invalid()

    pid_before = call()['pid']
    r1 = play(True)
    call(reload=True)
    r2 = play(False)
    assert r1 == r2
    pid_after = call()['pid']
    assert pid_before == pid_after

    report = {
        "results": r1,
        "pid": pid_before,
        "match": r1 == r2
    }
    report_path = Path(os.environ["PIER_OUTPUT"]) / "report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with open(report_path, 'w') as f:
        json.dump(report, f, indent=2)
    print("70 samples matched across reload")

if __name__ == "__main__":
    main()
