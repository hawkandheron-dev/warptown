#!/usr/bin/env python3
"""First-pass masks for Dreamscapes' panoramas, by plain image analysis (no AI): which pixels are sky, water, vegetation.

Usage: python3 tools/make_pano_masks.py [ids...]      (reads assets/dreamscapes/panos.json; writes mask_<file>.png beside each
                                                      panorama and records it in panos.json; existing masks edited in the
                                                      workshop (tools/pano_workshop.html) are kept unless --force)

A mask is a 1024 × 512 PNG: red = sky, green = water, blue = vegetation. Dreamscapes drifts the sky, ripples the water and
sways the vegetation. These are guesses; the workshop is for correcting them by hand.
- Sky: smooth pixels connected to the top of the image, reached by flooding down from the top row. At night (dark images)
  everything above the horizon line counts.
- Water: only for panoramas listed in WATER (where the photo shows open water): smooth pixels below the horizon whose
  colour matches the sky mirrored above them, plus their smooth neighbours, in the band that touches the horizon.
- Vegetation: textured, green-leaning pixels below the sky.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ROOT, 'assets', 'dreamscapes')
W, H = 1024, 512
WATER = {'table_mountain_1', 'lago_disola', 'lakeside', 'lakeside_sunrise', 'lakeside_night', 'small_harbour_sunset', 'spiaggia_di_mondello',
         'blouberg_sunrise_2', 'secluded_beach', 'bell_park_pier', 'shudu_lake', 'umhlanga_sunrise', 'fish_hoek_beach', 'simons_town_rocks',
         'flamingo_pan', 'harties_cliff_view', 'cape_hill', 'winter_lake_01', 'blue_grotto', 'crystal_falls', 'lauter_waterfall', 'sterkspruit_falls',
         'lakeside_dawn'}


def texture(g, r=2):
    """Local detail: the difference between the image and a blurred copy, itself blurred."""
    im = Image.fromarray((g * 255).astype(np.uint8))
    hi = np.abs(g - np.asarray(im.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255)
    return np.asarray(Image.fromarray((np.clip(hi * 4, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255


def flood(allowed, seeds):
    """Pixels of `allowed` connected to any seed (4-neighbour), via PIL's flood fill on a two-colour image."""
    im = Image.fromarray(np.where(allowed, 128, 0).astype(np.uint8)); dr = ImageDraw.Draw(im)
    for (x, y) in seeds:
        if im.getpixel((x, y)) == 128: ImageDraw.floodfill(im, (x, y), 255)
    return np.asarray(im) == 255


def masks(path, key):
    a = np.asarray(Image.open(path).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
    lum = a @ np.array([0.2126, 0.7152, 0.0722], np.float32); tex = texture(lum)
    night = lum[: H // 2].mean() < 0.12
    rows = np.arange(H)[:, None] * np.ones((1, W))
    if night:
        horizon = np.full(W, H // 2)
        for x in range(W):                                   # the horizon: where the column first turns much darker or textured near the middle
            col = lum[H // 4: H // 2 + 40, x]; t = tex[H // 4: H // 2 + 40, x]
            jump = np.where((t > 0.18) | (col < np.median(lum[:H // 4, x]) * 0.5))[0]
            horizon[x] = H // 4 + (jump[0] if len(jump) else H // 4)
        sky = rows < horizon[None, :]
    else:
        smooth = (tex < 0.09) & (lum > 0.25)
        sky = flood(smooth & (rows < H * 0.56), [(x, 2) for x in range(0, W, 8)])
        sky = np.asarray(Image.fromarray((sky * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))) > 127
        # clouds inside the sky are textured and can leave holes: fill each column from the top down to its lowest sky pixel
        # above the horizon band, unless the gap is clearly dark land (a hill silhouette)
        for x in range(W):
            ys = np.where(sky[: int(H * 0.52), x])[0]
            if len(ys): sky[: ys.max() + 1, x] |= lum[: ys.max() + 1, x] > lum[ys.max(), x] * 0.55
    water = np.zeros_like(sky)
    if key in WATER:
        below = (rows > H * 0.5) & (rows < H * 0.97) & ~sky
        mir = np.clip(H - 1 - rows.astype(int), 0, H - 1)
        refl = np.abs(a - a[mir, np.arange(W)[None, :].repeat(H, 0)]).mean(2)  # colour distance to the sky mirrored above
        cand = below & (tex < 0.15) & ((refl < 0.28) | (tex < 0.05)) & (np.abs(a[..., 0] - a[..., 2]) < 0.25)
        seeds = [(x, y) for x in range(0, W, 4) for y in range(H // 2 + 2, H // 2 + 30, 6) if cand[y, x]]
        water = flood(cand, seeds)
        water = np.asarray(Image.fromarray((water * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(5))) > 127
        water &= ~sky
    veg = (~sky) & (~water) & (tex > 0.12) & (a[..., 1] > a[..., 0] * 1.02) & (a[..., 1] > a[..., 2] * 1.02) & (rows < H * 0.8)
    out = np.stack([sky, water, veg], -1).astype(np.uint8) * 255
    return Image.fromarray(out).filter(ImageFilter.GaussianBlur(0.8))


def main():
    args = [x for x in sys.argv[1:] if not x.startswith('--')]; force = '--force' in sys.argv
    cat = json.load(open(os.path.join(D, 'panos.json')))
    for p in cat:
        for f in (p.get('series') or [p]):   # a time-of-day series has a mask per photo
            key = f['file'][5:-4]
            if args and key not in args and p['id'] not in args: continue
            out = 'mask_' + f['file'].replace('.jpg', '.png')
            if os.path.exists(os.path.join(D, out)) and not force and (f.get('maskEdited') or (f is not p and f.get('mask'))): continue
            if not os.path.exists(os.path.join(D, out)) or force or not f.get('mask'):
                masks(os.path.join(D, f['file']), key).save(os.path.join(D, out), optimize=True); print('mask', key, file=sys.stderr)
            f['mask'] = out
    json.dump(cat, open(os.path.join(D, 'panos.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
