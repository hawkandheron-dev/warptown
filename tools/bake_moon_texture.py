#!/usr/bin/env python3
"""Builds the sky moon's surface map (assets/processed/moon_surface_2k.jpg) from NASA's CGI Moon Kit.

Inputs (download from https://svs.gsfc.nasa.gov/4720, credit: NASA's Scientific Visualization Studio):
  lroc_color_16bit_srgb_4k.tif   the LROC colour mosaic, 16-bit sRGB
  ldem_4.tif                     LOLA elevation, 4 pixels per degree, float km
What it does: resizes the colour to 2048x1024, bakes crater relief into the colour for this moon's fixed sun (the moon is
tidally locked and the sun's direction relative to it never changes in the game, so baked shading is exact), exaggerates
slopes 1.6x on top of the smaller radius (1,062 km vs 1,737 km), and rolls the map so u = 0 is lunar longitude 0: the
lunar near side faces the giant and the sector sees the far western limb and the Orientale basin.
The sun vector is in the moon's own frame; recompute it if the moon's placement (MOON_PHI) or the star direction changes.
Usage: python3 tools/bake_moon_texture.py lroc_color_16bit_srgb_4k.tif ldem_4.tif out.jpg   (needs numpy, opencv, pillow)"""
import sys, numpy as np, cv2
from PIL import Image
color_path, dem_path, out_path = sys.argv[1:4]
c = cv2.imread(color_path, cv2.IMREAD_UNCHANGED)[..., ::-1]
d = np.asarray(Image.open(dem_path), dtype=np.float64)
H, W = 1024, 2048
col = cv2.resize(c.astype(np.float32) / 65535.0, (W, H), interpolation=cv2.INTER_AREA).astype(np.float64)
dem = cv2.resize(d.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float64)
sun = np.array([-0.1159, 0.309, -0.944]); sun /= np.linalg.norm(sun)    # the star, in the moon's frame (lon 0 faces the giant)
la = (0.5 - (np.arange(H) + 0.5) / H) * np.pi
L = ((np.arange(W) + 0.5) / W) * 2 * np.pi - np.pi
LA, LO = np.meshgrid(la, L, indexing='ij')
n = np.stack([np.cos(LA) * np.cos(LO), np.sin(LA), np.cos(LA) * np.sin(LO)], -1)
east = np.stack([-np.sin(LO), np.zeros_like(LO), np.cos(LO)], -1)
north = np.stack([-np.sin(LA) * np.cos(LO), np.cos(LA), -np.sin(LA) * np.sin(LO)], -1)
R, k = 1062.0, 1.6
dlam, dphi = 2 * np.pi / W, np.pi / H
dh_e = (np.roll(dem, -1, 1) - np.roll(dem, 1, 1)) / (2 * dlam * R * np.maximum(np.cos(LA), 0.05))
dh_n = (np.vstack([dem[:1], dem[:-1]]) - np.vstack([dem[1:], dem[-1:]])) / (2 * dphi * R)
nb = n - k * (dh_e[..., None] * east + dh_n[..., None] * north); nb /= np.linalg.norm(nb, axis=-1, keepdims=True)
ls, lb = (n * sun).sum(-1), (nb * sun).sum(-1)
shade = np.clip(np.where(ls > 0.02, np.clip(lb, 0, None) / np.maximum(ls, 0.02), 1.0), 0.35, 1.8)
lin = np.where(col <= 0.04045, col / 12.92, ((col + 0.055) / 1.055) ** 2.4)
lin = np.clip(lin * shade[..., None], 0, 1)
out = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
out = np.roll(out, W // 2, axis=1)
Image.fromarray((out * 255).round().clip(0, 255).astype(np.uint8)).save(out_path, quality=88, optimize=True, progressive=True)
print('wrote', out_path)
