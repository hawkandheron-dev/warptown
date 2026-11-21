#!/usr/bin/env python3
"""Builds the moon base's ground textures from Poly Haven's Moon collection (CC0): moon_meteor_02 (near ground, 3.2 m tile),
moon_meteor_01 (far ground and the anti-repeat layer), moon_footprints_01 (trails, 2.2 x 3.1 m).

Download each at 2K from polyhaven.com (the "blend" zip has the diffuse, AO and displacement maps used here). The normal
maps are EXR, which this pipeline couldn't read, so relief is rebuilt from the 16-bit displacement PNG instead.
What it does: neutralises the lab simulant's blue cast toward lunar grey, multiplies in the AO, and bakes the relief shading
for the base's fixed sun (elevation 22.6 degrees; the sun vector below is in the base frame: +z toward the giant, +y up).
Image x is the frame's +x and image up is +z, matching the page's planar UVs (u = x / tile, v = z / tile, invertY).
Usage: python3 tools/bake_regolith.py <unzipped dir containing <name>_2k_blend folders> <out dir>"""
import os, sys, numpy as np, cv2
from PIL import Image
src, out_dir = sys.argv[1:3]
nz = lambda v: v / np.linalg.norm(v)
UP = nz(np.array([0.24444, 0.85175, 0.46344])); G = nz(np.array([0.84180, 0.47552, 0.25546])); S = nz(np.array([-0.4785, 0.1143, 0.8706]))
z0 = nz(G - UP * G.dot(UP)); X = nz(np.cross(UP, z0)); Zf = nz(np.cross(X, UP))
L = np.array([S.dot(X), S.dot(UP), S.dot(Zf)])
lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
srgb = lambda l: np.where(l <= 0.0031308, l * 12.92, 1.055 * np.power(np.clip(l, 0, None), 1 / 2.4) - 0.055)
for nm, size_m, relief, W in [('moon_meteor_02', (3.2, 3.2), 0.2, 1024), ('moon_meteor_01', (3.2, 3.2), 0.2, 1024), ('moon_footprints_01', (2.2, 3.1), 0.1, 720)]:
    d = os.path.join(src, f'{nm}_2k_blend', 'textures') + '/'
    diff = cv2.imread(d + f'{nm}_diff_2k.jpg')[..., ::-1].astype(np.float64) / 255
    ao = cv2.imread(d + f'{nm}_ao_2k.jpg', cv2.IMREAD_GRAYSCALE).astype(np.float64) / 255
    h = cv2.imread(d + f'{nm}_disp_2k.png', cv2.IMREAD_UNCHANGED).astype(np.float64) / 65535 * relief   # relief scale is an estimate
    H = int(round(W * diff.shape[0] / diff.shape[1]))
    diff, ao, h = [cv2.resize(a, (W, H), interpolation=cv2.INTER_AREA) for a in (diff, ao, h)]
    dx, dz = size_m[0] / W, size_m[1] / H
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * dx); gz = -(np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * dz)
    n = np.stack([-gx, np.ones_like(h), -gz], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    shade = np.clip((n @ L) / L[1], 0.12, 2.2)
    g = lin(diff).mean(-1, keepdims=True) * np.array([1.0, 0.975, 0.94])
    s_ = srgb(g * (ao[..., None] ** 0.7) * shade[..., None]); s_ = s_ * (0.78 / s_.mean())
    Image.fromarray((np.clip(s_, 0, 1) * 255).round().astype(np.uint8)).save(os.path.join(out_dir, f'{nm}_baked.jpg'), quality=84, optimize=True, progressive=True)
    print('wrote', nm)
