#!/usr/bin/env python3
"""Bake Poly Haven's photoscanned moon rocks (CC0) into the page's window.WT_MOONROCKS block, for the boulders at the Eressea base.

    python3 tools/bake_moon_rocks.py            (from the repo root; needs Node for npx, Pillow and numpy)

Takes the rocks from assets/library/models (fetch them first with tools/fetch_library.py), simplifies each with glTF-Transform
(npx) to a few hundred triangles (the normal map carries the fine relief), and packs:
- geometry like WT_MODELS: positions int16 quantised in the rock's box, normals int8, uvs float32, indices uint16; z mirrored for
  Babylon's left-handed frame (glTF's own winding then faces out; the normal map needs invertNormalMapX, as Babylon's glTF loader
  sets for the same mirroring); scaled so the rock is 1 m across its widest horizontal side, its base at
  y = 0 and centred in x and z (the page scales each instance to a size in metres);
- a 512 px colour map: the lab simulant's slight blue cast neutralised to lunar grey (as tools/bake_regolith.py does for the
  ground) with the scan's ambient occlusion multiplied in, brought to a mean of 0.66 so a sunlit rock sits level with the ground; and a 512 px normal map (OpenGL convention, as in the source).
Then writes (or replaces) <script>window.WT_MOONROCKS = {...};</script> in index.html, after the WT_REGOLITH block.
"""
import json, struct, base64, os, io, subprocess, tempfile, re
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROCKS = [('moon_rock_01', 0.03), ('moon_rock_02', 0.12), ('moon_rock_03', 0.1), ('moon_rock_04', 0.08), ('moon_rock_06', 0.08)]  # (id, share of vertices kept)
TEX = 512
CT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
srgb = lambda l: np.where(l <= 0.0031308, l * 12.92, 1.055 * np.power(np.clip(l, 0, None), 1 / 2.4) - 0.055)

def read_glb(path):
    d = open(path, 'rb').read(); jl = struct.unpack_from('<I', d, 12)[0]; g = json.loads(d[20:20 + jl]); b0 = 20 + jl + 8
    def acc(i):
        a = g['accessors'][i]; bv = g['bufferViews'][a['bufferView']]; dt = CT[a['componentType']]; n = NC[a['type']]
        off = b0 + bv.get('byteOffset', 0) + a.get('byteOffset', 0); isz = np.dtype(dt).itemsize * n; st = bv.get('byteStride') or isz
        if st == isz: return np.frombuffer(d, dt, a['count'] * n, off).reshape(a['count'], n).copy()
        return np.stack([np.frombuffer(d, dt, n, off + k * st) for k in range(a['count'])])  # interleaved attributes
    def img(i):
        bv = g['bufferViews'][g['images'][i]['bufferView']]; o = b0 + bv.get('byteOffset', 0); return Image.open(io.BytesIO(d[o:o + bv['byteLength']]))
    return g, acc, img

def bake(rid, keep, blob):
    tmp = os.path.join(tempfile.mkdtemp(), 'r.glb')
    subprocess.run(['npx', '--yes', '@gltf-transform/cli@4', 'optimize', os.path.join(ROOT, 'assets/library/models', rid + '.glb'), tmp, '--compress', 'false',
                    '--texture-compress', 'false', '--texture-size', str(TEX), '--simplify-ratio', str(keep), '--simplify-error', '0.03', '--join', 'false', '--flatten', 'false'],
                   check=True, capture_output=True)
    g, acc, img = read_glb(tmp)
    node = next(n for n in g['nodes'] if 'mesh' in n and 'LOD' not in n.get('name', '') or n.get('name', '').endswith('LOD0'))  # the most detailed level only
    pr = g['meshes'][node['mesh']]['primitives'][0]; mat = g['materials'][pr['material']]
    pos = acc(pr['attributes']['POSITION']).astype(np.float64); nrm = acc(pr['attributes']['NORMAL']).astype(np.float64)
    uv = acc(pr['attributes']['TEXCOORD_0']).astype(np.float32); idx = acc(pr['indices']).reshape(-1)
    s = node.get('scale', [1, 1, 1]); pos *= s  # rotations on these nodes are identity
    pos[:, 2] *= -1; nrm[:, 2] *= -1  # right-handed glTF -> Babylon's left-handed frame; with z mirrored the original winding faces out (checked by rendering)
    mn, mx = pos.min(0), pos.max(0); pos -= [(mn[0] + mx[0]) / 2, mn[1], (mn[2] + mx[2]) / 2]; pos /= max(mx[0] - mn[0], mx[2] - mn[2])
    mn, mx = pos.min(0), pos.max(0); size = np.maximum(mx - mn, 1e-6)
    def put(arr):
        nonlocal blob
        while len(blob) % 4: blob += b'\0'
        o = len(blob); blob += arr.tobytes(); return o
    q = np.round((pos - mn) / size * 65535 - 32768).clip(-32768, 32767).astype(np.int16)
    nn = np.round(nrm / np.linalg.norm(nrm, axis=1, keepdims=True) * 127).clip(-127, 127).astype(np.int8)
    e = {'name': rid, 'min': [round(float(v), 5) for v in mn], 'size': [round(float(v), 5) for v in size], 'nv': len(pos), 'ni': len(idx),
         'pos': put(q), 'nrm': put(nn), 'uv': put(uv), 'idx': put(idx.astype(np.uint16))}
    pbr = mat['pbrMetallicRoughness']; col = np.asarray(img(g['textures'][pbr['baseColorTexture']['index']]['source']).convert('RGB').resize((TEX, TEX), Image.LANCZOS), np.float64) / 255
    ao = np.asarray(img(g['textures'][pbr['metallicRoughnessTexture']['index']]['source']).convert('RGB').resize((TEX, TEX), Image.LANCZOS), np.float64)[..., 0] / 255 if 'metallicRoughnessTexture' in pbr else 1
    grey = lin(col).mean(-1, keepdims=True) * np.array([1.0, 0.975, 0.94]) * (np.asarray(ao)[..., None] ** 0.7 if np.ndim(ao) else 1)
    grey *= lin(0.66) / grey.mean()  # level with the ground in full sun (its baked texture averages about 0.78 under a 0.6 tint; fresh rock is a shade brighter than weathered soil)
    c8 = (np.clip(srgb(grey), 0, 1) * 255).round().astype(np.uint8); b = io.BytesIO(); Image.fromarray(c8).save(b, 'JPEG', quality=80, optimize=True)
    e['color'] = 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
    nimg = img(g['textures'][mat['normalTexture']['index']]['source']).convert('RGB').resize((TEX, TEX), Image.LANCZOS); b = io.BytesIO(); nimg.save(b, 'JPEG', quality=85, optimize=True)
    e['normal'] = 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
    print(f"{rid}: {e['nv']} vertices, {e['ni'] // 3} triangles, colour {len(e['color']) // 1024} KB, normal {len(e['normal']) // 1024} KB (base64)")
    return e, blob

def main():
    blob = b''; rocks = []
    for rid, keep in ROCKS: e, blob = bake(rid, keep, blob); rocks.append(e)
    data = {'rocks': rocks, 'blob': base64.b64encode(blob).decode()}
    line = '<script>window.WT_MOONROCKS = ' + json.dumps(data, separators=(',', ':')) + '; /* Eressea boulders: Poly Haven moon_rock scans (CC0), built by tools/bake_moon_rocks.py */</script>'
    p = os.path.join(ROOT, 'index.html'); s = open(p, encoding='utf-8').read()
    s, n = re.subn(r'<script>window\.WT_MOONROCKS = .*?</script>', lambda m: line, s, count=1, flags=re.S)
    if not n:
        i = s.index('<script>window.WT_REGOLITH = '); j = s.index('</script>', i) + len('</script>'); s = s[:j] + '\n' + line + s[j:]
    open(p, 'w', encoding='utf-8').write(s); print(f'WT_MOONROCKS: {len(line) / 1e6:.2f} MB in the page')

if __name__ == '__main__': main()
