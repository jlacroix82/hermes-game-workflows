"""Compare two authoring runs with a shared brief and exported replay logs."""
import argparse
from hashlib import sha256
import json
from pathlib import Path


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def trace(path, length):
    data = path.read_bytes()
    if any(tag in data for tag in (b'REPLAY-FAIL', b'ERROR:', b'leaked')):
        raise ValueError(f'Engine diagnostics in {path}')
    rows = [line for line in data.splitlines() if line.startswith(b'TRACE ')]
    if len(rows) != length or any(not row.startswith(f'TRACE {i} '.encode()) for i,row in enumerate(rows)):
        raise ValueError(f'Incomplete trace in {path}')
    return rows


def compare(left, right, ticks, frames):
    if not 0 < frames <= ticks:
        raise ValueError('Invalid frame or tick budget')
    shared = {}
    for rel in ('brief', 'game/project.godot', 'game/main.tscn', 'game/replay.gd'):
        shared[rel] = digest(left/rel)
        if shared[rel] != digest(right/rel):
            raise ValueError(f'Unmatched {rel}')
    if (left/'context').read_bytes().strip() or not (right/'context').read_bytes().strip():
        raise ValueError('Expected empty control context and nonempty guided context')
    expected = trace(left/'final/gate/source0.log', ticks)
    runs = []
    for root in (left,right):
        if (root/'build.request').read_bytes() != (root/'brief').read_bytes() + (root/'context').read_bytes():
            raise ValueError('Unexpected author prompt difference')
        gate = root/'final/gate'
        packs = list((root/'final/pack').glob('*.pck'))
        if len(packs) != 1 or digest(packs[0]) != (gate/'pack.sha256').read_text().strip():
            raise ValueError('Unverified pack')
        for kind in ('source','pack'):
            for i in range(3):
                if trace(gate/f'{kind}{i}.log', ticks) != expected:
                    raise ValueError(f'{root} {kind}{i} differs')
        if trace(root/'movie.log', frames) != expected[:frames]:
            raise ValueError(f'{root} rendered state diverges')
        runs.append(dict(pack=digest(packs[0]), context=digest(root/'context'),
                         movie=digest(root/'game.mp4'), source=digest(root/'game/main.gd')))
    if runs[0]['source'] == runs[1]['source']:
        raise ValueError('Identical scripts require independent provenance review')
    return dict(shared=shared, runs=runs, ticks=ticks, frames=frames,
                trace=sha256(b'\n'.join(expected)).hexdigest())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('control',type=Path)
    parser.add_argument('guided',type=Path)
    parser.add_argument('ticks',type=int)
    parser.add_argument('frames',type=int)
    args = parser.parse_args()
    print(json.dumps(compare(args.control,args.guided,args.ticks,args.frames),indent=2))
