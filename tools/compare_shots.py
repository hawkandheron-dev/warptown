#!/usr/bin/env python3
"""Compare two runs of tools/shots.js (e.g. before and after a change).

    python3 tools/compare_shots.py shots/before shots/after

For each shot in both runs it prints how far the sky stage's bodies moved on the sky (the angle between the old and new
direction from the camera to the giant's centre, the moon's centre and the rings' centre, in degrees, and the change in their
distance), the change in the giant's limb and haze shading (checksums of their baked vertex colours), and the mean pixel
difference of the screenshots. It writes side-by-side images (before | after | difference x4) to <after>/compare/.

Pixel differences aren't expected to be zero even with no change: ships move, views auto-rotate and the clock runs between runs.
The sky numbers are the precise check.
"""
import json, math, os, sys

import numpy as np
from PIL import Image


def ang(a, b):
    if a is None or b is None:
        return None
    la, lb = math.hypot(*a), math.hypot(*b)
    c = max(-1.0, min(1.0, sum(x * y for x, y in zip(a, b)) / (la * lb)))
    return math.degrees(math.acos(c)), lb - la


def main(d0, d1):
    r0, r1 = (json.load(open(os.path.join(d, 'report.json'))) for d in (d0, d1))
    s0 = {s['shot']: s for s in r0['shots']}
    out = os.path.join(d1, 'compare')
    os.makedirs(out, exist_ok=True)
    worst = 0.0
    for s in r1['shots']:
        a = s0.get(s['shot'])
        if not a or a.get('error') or s.get('error'):
            print(f"{s['shot']}: missing or failed in one run")
            continue
        line = [s['shot'] + ':']
        k0, k1 = a.get('sky'), s.get('sky')
        if k0 and k1:
            for key in ('gg', 'moon', 'ring'):
                r = ang(k0.get(key), k1.get(key))
                if r:
                    worst = max(worst, r[0]) if key != 'moon' or k1.get('moonVisible') else worst
                    line.append(f"{key} {r[0]:.6f} deg, {r[1]:+.3f} units")
            if k0.get('moonVisible') != k1.get('moonVisible'):
                line.append(f"MOON VISIBILITY {k0.get('moonVisible')} -> {k1.get('moonVisible')}")
            for key in ('limb', 'haze'):
                if k0.get(key):
                    line.append(f"{key} {100 * (k1[key] - k0[key]) / k0[key]:+.4f}%")
        i0 = np.asarray(Image.open(os.path.join(d0, a['file'])).convert('RGB')).astype(np.int16)
        i1 = np.asarray(Image.open(os.path.join(d1, s['file'])).convert('RGB')).astype(np.int16)
        if i0.shape == i1.shape:
            diff = np.abs(i1 - i0)
            line.append(f"pixels: mean diff {diff.mean():.2f}/255, {100 * (diff.max(axis=2) > 24).mean():.1f}% changed by >24")
            side = np.concatenate([i0, i1, np.minimum(255, diff * 4)], axis=1).astype(np.uint8)
            Image.fromarray(side).save(os.path.join(out, s['file']))
        print('  '.join(line))
    print(f"largest shift of the giant or rings, or of the moon where it's visible: {worst:.6f} degrees")


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
