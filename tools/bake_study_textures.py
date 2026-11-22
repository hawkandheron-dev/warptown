#!/usr/bin/env python3
"""Embed the textures for the study on Eressea (window.WT_STUDY) from the asset library:

    python3 tools/bake_study_textures.py      (from the repo root; needs Pillow and numpy)

carpet       ambientCG Carpet012 (CC0): colour and normal 512 px (a 1.5 m tile in the page)
ceiling      ambientCG OfficeCeiling005 (CC0): colour 1024 px (a 1.2 m tile)
panel        ambientCG Wood084A (CC0): dark walnut boards for the walls, colour 1024 px, normal 512 px

The library holds them at 2K (assets/library/textures; fetch with tools/fetch_library.py). Writes or replaces
<script>window.WT_STUDY = {...};</script> after the WT_MOONROCKS block.
"""
import os, re, io, base64
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, 'assets/library/textures')

def jpg(path, size, q):
    im = Image.open(path).convert('RGB').resize((size, size), Image.LANCZOS); b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
    print(f'{os.path.basename(path)} -> {size} px, {len(b.getvalue()) // 1024} KB'); return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()

def main():
    d = {'carpet': jpg(f'{LIB}/Carpet012/Carpet012_color.jpg', 512, 82), 'carpetNormal': jpg(f'{LIB}/Carpet012/Carpet012_normal.jpg', 512, 85),
         'ceiling': jpg(f'{LIB}/OfficeCeiling005/OfficeCeiling005_color.jpg', 1024, 82),
         'panel': jpg(f'{LIB}/Wood084A/Wood084A_color.jpg', 1024, 82), 'panelNormal': jpg(f'{LIB}/Wood084A/Wood084A_normal.jpg', 512, 85)}
    line = '<script>window.WT_STUDY = { ' + ', '.join(f'{k}: "{v}"' for k, v in d.items()) + ' }; /* the study on Eressea: ambientCG Carpet012, OfficeCeiling005 and Wood084A (CC0), built by tools/bake_study_textures.py */</script>'
    p = os.path.join(ROOT, 'index.html'); s = open(p, encoding='utf-8').read()
    s, n = re.subn(r'<script>window\.WT_STUDY = .*?</script>', lambda m: line, s, count=1, flags=re.S)
    if not n:
        i = s.index('<script>window.WT_MOONROCKS = '); j = s.index('</script>', i) + len('</script>'); s = s[:j] + '\n' + line + s[j:]
    open(p, 'w', encoding='utf-8').write(s); print(f'WT_STUDY: {len(line) / 1e6:.2f} MB; page {len(s.encode()) / 1e6:.2f} MB')

if __name__ == '__main__': main()
