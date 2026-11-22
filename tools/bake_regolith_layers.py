#!/usr/bin/env python3
"""More ground for the Eressea base, baked like tools/bake_regolith.py and added to the page's window.WT_REGOLITH:

    dust   moon_dusted_03, a 4 m tile of dust over fine rubble, blended into the ground in patches (the ground shader's dust layer)
    track  moon_track_01, one tyre track: the rover's wheel ruts, a strip 0.9 m wide repeating every 4 m along its route
    tread  moon_track_02, a crawler tread: the excavators' rows in the mining field, a strip 1.1 m wide repeating every 4 m

    python3 tools/bake_regolith_layers.py            (from the repo root; needs curl, numpy, Pillow)

Each source comes from Poly Haven (CC0) at 2K: diffuse and AO as JPEG, displacement as 16-bit PNG (the relief). As in
bake_regolith.py: the lab simulant's blue cast is neutralised to lunar grey, AO multiplied in, and relief shading baked for the
base's fixed sun (22.6 degrees up), then the mean brightness set to 0.78 so every layer sits level with the near ground (dust:
0.82, a shade brighter). The dust tile and the two original scans (near, far) are also "flattened": their large-scale light and
dark is removed so that, repeated every few metres, they don't line up into a visible lattice.

Baked shading depends on which way the texture lies on the ground. The dust tile lies like the ground (image x = base +x, image
up = base +z). A strip's image runs across the strip (x) and along it (up), so tracks are baked for the direction of the route
they're laid on: the rover's route (from the field edge toward the plant's hopper) and the field rows (along +x).
"""
import json, os, re, io, base64, subprocess, tempfile
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
nz = lambda v: v / np.linalg.norm(v)
UP = nz(np.array([0.24444, 0.85175, 0.46344])); G = nz(np.array([0.84180, 0.47552, 0.25546])); S = nz(np.array([-0.4785, 0.1143, 0.8706]))
z0 = nz(G - UP * G.dot(UP)); X = nz(np.cross(UP, z0)); Zf = nz(np.cross(X, UP))
SUN = np.array([S.dot(X), S.dot(UP), S.dot(Zf)])  # the star in the base frame (x, up, z)
lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
srgb = lambda l: np.where(l <= 0.0031308, l * 12.92, 1.055 * np.power(np.clip(l, 0, None), 1 / 2.4) - 0.055)
# The page's layout (index.html, the moon base section): FIELD x -380..-200, z -220..-60; the rover runs from the field edge
# (FIELD.x1 - 4, -140) to the hopper (PLANT.x - 30, PLANT.z - 9) = (-150, 31).
ROVER_T = nz(np.array([-150 - (-204), 31 - (-140)], float))

def flatten(a, frac=1 / 6):
    """Remove a tiling texture's large-scale light and dark (a Gaussian blur, sigma = frac of the tile, subtracted; done in the
    frequency domain, which wraps round the tile's edges as tiling does), keeping its grains, pebbles and craterlets. Repeated
    every few metres, those big soft blotches line up into a visible lattice; the ground's large-scale variety comes from the
    vertex-colour patches and the dust mask instead."""
    H, W = a.shape[:2]; fy = np.fft.fftfreq(H)[:, None]; fx = np.fft.fftfreq(W)[None, :]; sig = frac * W
    g = np.exp(-2 * (np.pi * sig) ** 2 * (fx ** 2 + fy ** 2))  # the Gaussian's transform
    low = lambda c: np.real(np.fft.ifft2(np.fft.fft2(c) * g))
    return np.dstack([a[..., c] - low(a[..., c]) + a[..., c].mean() for c in range(a.shape[2])]) if a.ndim == 3 else a - low(a) + a.mean()

def get(url, path):
    subprocess.run(['curl', '-sSL', '--fail', '-m', '600', '-o', path, url], check=True)

def bake(pid, size_m, relief, W, along, crop=None, mean=0.78, flat=False):
    """along: the base-frame (x, z) direction the image's up runs along; image x runs to its right (the strip's normal)."""
    files = json.loads(subprocess.run(['curl', '-sSL', '--fail', f'https://api.polyhaven.com/files/{pid}'], capture_output=True, check=True).stdout)
    tmp = tempfile.mkdtemp(); p = {}
    for k, fmt in (('Diffuse', 'jpg'), ('AO', 'jpg'), ('Displacement', 'png')):
        u = files[k]['2k'][fmt]['url']; p[k] = os.path.join(tmp, os.path.basename(u)); get(u, p[k])
    diff = np.asarray(Image.open(p['Diffuse']).convert('RGB'), np.float64) / 255
    ao = np.asarray(Image.open(p['AO']).convert('L'), np.float64) / 255
    hi = Image.open(p['Displacement']); h = np.asarray(hi, np.float64) / (65535 if np.asarray(hi).max() > 255 else 255) * relief
    if h.ndim == 3: h = h[..., 0]
    Hs, Ws = diff.shape[:2]
    if crop:  # a strip of the texture centred on the track: the column where the relief varies most along the image
        var = np.abs(np.diff(h, axis=0)).mean(0); var = np.convolve(var, np.ones(41) / 41, 'same'); cx = int(np.argmax(var)); half = int(round(crop / size_m[0] * Ws / 2))
        lo = max(0, min(Ws - 2 * half, cx - half)); diff, ao, h = diff[:, lo:lo + 2 * half], ao[:, lo:lo + 2 * half], h[:, lo:lo + 2 * half]
        print(f'{pid}: track centred {cx / Ws * size_m[0]:.2f} m from the left of the {size_m[0]:.0f} m tile'); size_m = (crop, size_m[1])
    Hh = int(round(W * size_m[1] / size_m[0]))  # keep the real proportions: pixels across x metres along / metres across
    rs = lambda a: np.asarray(Image.fromarray(a.astype(np.float32)).resize((W, Hh), Image.LANCZOS), np.float64) if a.ndim == 2 else np.dstack([rs(a[..., c]) for c in range(a.shape[2])])
    diff, ao, h = rs(diff), rs(ao), rs(h)
    dx, dz = size_m[0] / W, size_m[1] / Hh
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * dx); gz = -(np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * dz)  # image rows run down; 'up' is along
    n = np.stack([-gx, np.ones_like(h), -gz], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    t = nz(np.array(along, float)); r = np.array([t[1], -t[0]])  # in the base's x-z plane: image up = t, image x = t turned a quarter to the right
    L = np.array([SUN[0] * r[0] + SUN[2] * r[1], SUN[1], SUN[0] * t[0] + SUN[2] * t[1]])  # the sun in the image's frame (x, up, along)
    shade = np.clip((n @ L) / L[1], 0.12, 2.2)
    g = lin(np.clip(diff, 0, 1)).mean(-1, keepdims=True) * np.array([1.0, 0.975, 0.94])
    s_ = srgb(g * (np.clip(ao, 0, 1)[..., None] ** 0.7) * shade[..., None])
    if flat: s_ = flatten(s_)
    s_ = s_ * (mean / s_.mean())
    b = io.BytesIO(); Image.fromarray((np.clip(s_, 0, 1) * 255).round().astype(np.uint8)).save(b, 'JPEG', quality=82, optimize=True, progressive=True)
    os.makedirs(os.path.join(ROOT, 'assets/processed'), exist_ok=True); open(os.path.join(ROOT, 'assets/processed', f'{pid}_baked.jpg'), 'wb').write(b.getvalue())
    print(f'{pid}: {W} x {Hh} px, {len(b.getvalue()) // 1024} KB')
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()

def main():
    layers = {
        'dust': bake('moon_dusted_03', (4.0, 4.0), 0.12, 1024, (0, 1), mean=0.82, flat=True),  # undisturbed fine regolith is a shade brighter than rubbly ground
        'track': bake('moon_track_01', (2.0, 4.0), 0.08, 192, tuple(ROVER_T), crop=0.9),
        'tread': bake('moon_track_02', (2.0, 4.0), 0.08, 224, (1, 0), crop=1.1),
    }
    p = os.path.join(ROOT, 'index.html'); s = open(p, encoding='utf-8').read()
    i = s.index('window.WT_REGOLITH = {'); j = s.index('</script>', i); block = s[i:j]
    # The two original ground scans (near and far, from tools/bake_regolith.py), flattened in place the same way (it's nearly
    # idempotent, so running this again changes little); assets/processed keeps the copies in step.
    for k, fn in (('near', 'moon_meteor_02_baked.jpg'), ('far', 'moon_meteor_01_baked.jpg')):
        m = re.search(k + r': "data:image/jpeg;base64,([^"]*)"', block); a = np.asarray(Image.open(io.BytesIO(base64.b64decode(m.group(1)))).convert('RGB'), np.float64) / 255
        f = flatten(a); f *= a.mean() / f.mean(); bo = io.BytesIO(); Image.fromarray((np.clip(f, 0, 1) * 255).round().astype(np.uint8)).save(bo, 'JPEG', quality=84, optimize=True, progressive=True)
        open(os.path.join(ROOT, 'assets/processed', fn), 'wb').write(bo.getvalue()); layers[k] = 'data:image/jpeg;base64,' + base64.b64encode(bo.getvalue()).decode(); print(f'{k}: flattened, {len(bo.getvalue()) // 1024} KB')
    for k, v in layers.items():
        block, n = re.subn(r'(\s|\{)' + k + r': "data:image/jpeg;base64,[^"]*"', lambda m: m.group(1) + f'{k}: "{v}"', block)
        if not n: e = block.rindex('}'); block = block[:e].rstrip() + f', {k}: "{v}" ' + block[e:]
    s = s[:i] + block + s[j:]; open(p, 'w', encoding='utf-8').write(s)
    print(f'page size {len(s.encode()) / 1e6:.2f} MB')

if __name__ == '__main__': main()
