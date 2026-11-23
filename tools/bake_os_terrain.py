#!/usr/bin/env python3
"""Bake real Highland terrain for Dreamscapes from Ordnance Survey's OS Terrain 50 (free, Open Government Licence).

Usage: python3 tools/bake_os_terrain.py terr50_gagg_gb.zip > assets/processed/ds_terrain.js

The zip is the "ASCII Grid and GML (Grid)" download for GB (no registration):
https://api.os.uk/downloads/v1/products/Terrain50/downloads?area=GB&format=ASCII+Grid+and+GML+%28Grid%29&redirect

For each site it finds the summit near the given grid reference, then writes two height grids centred on it, both in
British National Grid metres (a metric grid, so no projection is needed): an inner one at the native 50 m spacing and an
outer one at 100 m reaching far enough for the horizon. Heights are packed as uint16 = round((h + 50) * 10) * 2 + water,
little-endian, base64; water marks the sea and lochs (OS Terrain 50 gives lochs a single flat height).
"""
import base64, io, json, struct, sys, zipfile

SITES = {
    # name: (approx easting, northing of the summit, search radius m, inner half-size m, outer half-size m)
    'buachaille': (222300, 754250, 400, 6000, 32000),   # Stob Dearg, Buachaille Etive Mòr, 1,022 m (NN 223 542)
    'cuillin': (144950, 820780, 400, 6000, 32000),      # Sgùrr Alasdair, Black Cuillin, Skye, 992 m (NG 449 207)
}
LETTERS = 'ABCDEFGHJKLMNOPQRSTUVWXYZ'  # the OS grid alphabet (no I)


def square(e, n):
    """Two-letter 100 km square and the 10 km tile digits for an easting/northing (the standard OS grid formula)."""
    e100, n100 = e // 100000, n // 100000
    l1 = (19 - n100) - (19 - n100) % 5 + (e100 + 10) // 5
    l2 = (19 - n100) * 5 % 25 + e100 % 5
    return (LETTERS[l1] + LETTERS[l2]).lower(), (e % 100000) // 10000, (n % 100000) // 10000


def main(path):
    z = zipfile.ZipFile(path)
    names = {n.split('/')[-1][:4]: n for n in z.namelist() if n.endswith('.zip') and '/data/' in '/' + n}
    cache = {}

    def tile(e, n):
        sq, tx, ty = square(e, n)
        key = f'{sq}{tx}{ty}'
        if key not in cache:
            if key not in names: cache[key] = None   # an all-sea tile is simply absent
            else:
                inner = zipfile.ZipFile(io.BytesIO(z.read(names[key])))
                asc = [m for m in inner.namelist() if m.endswith('.asc')][0]
                lines = inner.read(asc).decode().split('\n')
                hdr = {}
                i = 0
                while not lines[i].strip()[0].isdigit() and not lines[i].strip().startswith('-'):
                    k, v = lines[i].split(); hdr[k.lower()] = float(v); i += 1
                rows = [list(map(float, l.split())) for l in lines[i:] if l.strip()]
                cache[key] = (hdr, rows)
        return cache[key]

    def h(e, n):
        t = tile(int(e), int(n))
        if t is None: return 0.0
        hdr, rows = t
        cs = hdr['cellsize']
        c = int((e - hdr['xllcorner']) // cs); r = int(hdr['nrows']) - 1 - int((n - hdr['yllcorner']) // cs)
        c = min(max(c, 0), int(hdr['ncols']) - 1); r = min(max(r, 0), int(hdr['nrows']) - 1)
        return rows[r][c]

    out = {}
    for name, (e0, n0, rad, inner_half, outer_half) in SITES.items():
        best = max(((h(e, n), e, n) for e in range(e0 - rad, e0 + rad + 1, 25) for n in range(n0 - rad, n0 + rad + 1, 25)))
        hs, es, ns = best
        site = {'summit': [es, ns], 'h0': hs}
        for label, half, step in (('inner', inner_half, 50), ('outer', outer_half, 100)):
            cnt = 2 * half // step + 1
            vals = [[h(es - half + i * step, ns - half + j * step) for i in range(cnt)] for j in range(cnt)]
            buf = bytearray()
            for j in range(cnt):
                for i in range(cnt):
                    v = vals[j][i]
                    flat = 0 < i < cnt - 1 and 0 < j < cnt - 1 and all(abs(vals[j + dj][i + di] - v) < 0.01 for dj in (-1, 0, 1) for di in (-1, 0, 1))
                    water = v <= 0.5 or flat
                    buf += struct.pack('<H', int(round((max(v, -50) + 50) * 10)) * 2 + (1 if water else 0))
            site[label] = {'n': cnt, 'step': step, 'half': half, 'data': base64.b64encode(bytes(buf)).decode()}
        print(f'{name}: summit {hs:.1f} m at E{es} N{ns}', file=sys.stderr)
        out[name] = site
    sys.stdout.write('window.DS_TERRAIN = ' + json.dumps(out, separators=(',', ':')) + ';\n')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'terr50_gagg_gb.zip')
