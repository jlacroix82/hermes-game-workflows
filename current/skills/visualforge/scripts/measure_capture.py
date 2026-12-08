"""Measure image properties whose meaning is explicit, for reference-vs-candidate work.

Run under an interpreter that has pygame (a project venv with pygame-ce works):
    python measure_capture.py REF.png CAND.png
    python measure_capture.py frames/*.jpg --grid 8x5
    python measure_capture.py sprite.webp --step 1

Prints per file: size, opaque share, mean luma, mean saturation, edge density,
colour-class mass, and (with --grid) a dominant-class map.

These are diagnostics of specific properties. They do not judge art quality and
must not be collapsed into a fidelity score. Always measure the reference's own
artifacts, grouped by surface, before moving a candidate along any axis.
"""
import argparse
import collections
import sys

import pygame


def classify(r, g, b):
    mx, mn = max(r, g, b), min(r, g, b)
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    sat = 0 if mx == 0 else (mx - mn) / mx
    if lum >= 190 and sat < 0.12:
        return 'white'
    if lum < 64:
        return 'dark'
    if b > r + 18 and b > g + 6:
        return 'blue'
    if g > r + 12 and g > b + 12:
        return 'green'
    if r > b + 25 and r >= g - 10:
        return 'warm'
    return 'neutral'


def load(path):
    s = pygame.image.load(path)
    if s.get_bitsize() == 32 or s.get_flags() & pygame.SRCALPHA:
        return s.convert_alpha()
    return s.convert()


def measure(path, step=2, grid=None):
    s = load(path)
    W, H = s.get_size()
    cats = collections.Counter()
    luma = sat = 0.0
    sample = opaque = edges = 0
    prev = None
    for y in range(0, H, step):
        row = []
        for x in range(0, W, step):
            px = s.get_at((x, y))
            r, g, b = px[0], px[1], px[2]
            a = px[3] if len(px) > 3 else 255
            if a < 40:
                continue
            opaque += 1
            luma += 0.299 * r + 0.587 * g + 0.114 * b
            mx, mn = max(r, g, b), min(r, g, b)
            sat += 0 if mx == 0 else (mx - mn) / mx
            cats[classify(r, g, b)] += 1
            sample += 1
            row.append((r // 24, g // 24, b // 24, a // 64))
        if prev:
            for i in range(min(len(row), len(prev))):
                if any(abs(row[i][k] - prev[i][k]) > 1 for k in range(4)):
                    edges += 1
        prev = row
    if not sample:
        return None
    total_slots = ((W + step - 1) // step) * ((H + step - 1) // step)
    out = {
        'size': (W, H),
        'opaque_pct': round(100 * opaque / total_slots),
        'luma': round(luma / sample, 1),
        'sat_pct': round(100 * sat / sample),
        'edges_pct': round(100 * edges / max(1, sample), 1),
        'mass': {k: round(100 * v / sample, 1) for k, v in cats.most_common()},
    }
    if grid:
        nx, ny = grid
        cells = [[collections.Counter() for _ in range(nx)] for _ in range(ny)]
        cw, ch = W / nx, H / ny
        for y in range(0, H, step):
            for x in range(0, W, step):
                px = s.get_at((x, y))
                if len(px) > 3 and px[3] < 40:
                    continue
                j = min(ny - 1, int(y / ch))
                i = min(nx - 1, int(x / cw))
                cells[j][i][classify(px[0], px[1], px[2])] += 1
        out['grid'] = [[c.most_common(1)[0][0][:7] if c else '-' for c in row]
                       for row in cells]
    return out


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('images', nargs='+', help='image paths or globs')
    ap.add_argument('--step', type=int, default=2, help='pixel stride (default 2)')
    ap.add_argument('--grid', default='', help='composition map, e.g. 8x5')
    args = ap.parse_args(argv)

    pygame.init()
    pygame.display.set_mode((32, 32))
    grid = None
    if args.grid:
        nx, ny = args.grid.lower().split('x')
        grid = (int(nx), int(ny))

    for path in args.images:
        try:
            m = measure(path, step=max(1, args.step), grid=grid)
        except Exception as exc:  # unreadable/corrupt file is a finding, not a crash
            print(f'{path}: ERROR {exc}')
            continue
        if not m:
            print(f'{path}: no opaque pixels')
            continue
        print(f"{path}\n  size={m['size']} opaque={m['opaque_pct']}% luma={m['luma']} "
              f"sat={m['sat_pct']}% edges={m['edges_pct']}% mass={m['mass']}")
        for row in m.get('grid', []):
            print('   ', ' | '.join(f'{c:7s}' for c in row))


if __name__ == '__main__':
    main(sys.argv[1:])
