#!/usr/bin/env python3
"""Download the asset library listed in assets/library/manifest.json: CC0 textures and models from Poly Haven and ambientCG, and\nmodels from NASA 3D Resources (simplified with glTF-Transform via npx, so Node is needed for those).

    python3 tools/fetch_library.py            fetch anything not already there
    python3 tools/fetch_library.py --force    fetch everything again (e.g. after changing a 'res' in the manifest)
    python3 tools/fetch_library.py moon_01    just these ids

Needs curl, Pillow and numpy. Everything is normalised to one layout so the game can load any material the same way:

    assets/library/textures/<id>/<id>_color.jpg     base colour (sRGB)
                                 <id>_normal.jpg    tangent-space normal, OpenGL convention (+Y up), as glTF and Babylon expect
                                 <id>_arm.jpg       packed: R = ambient occlusion, G = roughness, B = metalness (glTF's layout)
                                 <id>_disp.jpg      height, where the source has one (for parallax or terrain)
                                 <id>_opacity.png   alpha, where the source has one (gratings, cut-outs)
    assets/library/models/<id>.glb                  a single binary glTF with its textures inside

JPEGs are re-saved at quality 85 (normals 90): the sources are near-lossless and about two and a half times bigger, with no
difference you'd see at game scale. To get sharper versions, raise 'res' in the manifest (Poly Haven: 1k/2k/4k/8k; ambientCG:
1K/2K/4K/8K) and run with --force.
"""
import json, os, sys, subprocess, tempfile, zipfile, io, struct, shutil
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, 'assets', 'library')
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36'

def get(url, path=None):
    r = subprocess.run(['curl', '-sSL', '--fail', '--retry', '3', '-m', '600', '-A', UA] + (['-o', path] if path else []) + [url], capture_output=True)
    if r.returncode: raise RuntimeError(f'download failed ({r.returncode}): {url} {r.stderr.decode()[:200]}')
    return r.stdout

def save_jpg(im, path, q=85): im.save(path, quality=q, optimize=True)

def gray(path, default=None, size=None):
    if path is None: return np.full(size[::-1], default, np.uint8)
    im = Image.open(path).convert('I;16' if Image.open(path).mode.startswith('I') else 'L')
    a = np.asarray(im, dtype=np.float32); a = a / (65535 if a.max() > 255 else 255)
    if size and im.size != size: a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize(size, Image.LANCZOS), np.float32) / 255
    return (np.clip(a, 0, 1) * 255).astype(np.uint8)

def write_set(out, tid, color, normal, ao=None, rough=None, metal=None, arm=None, disp=None, opacity=None):
    os.makedirs(out, exist_ok=True)
    c = Image.open(color).convert('RGB'); size = c.size
    save_jpg(c, os.path.join(out, f'{tid}_color.jpg'))
    if normal: save_jpg(Image.open(normal).convert('RGB').resize(size, Image.LANCZOS), os.path.join(out, f'{tid}_normal.jpg'), 90)
    if arm: save_jpg(Image.open(arm).convert('RGB').resize(size, Image.LANCZOS), os.path.join(out, f'{tid}_arm.jpg'))
    else:
        A = np.dstack([gray(ao, 255, size), gray(rough, 200, size), gray(metal, 0, size)])
        save_jpg(Image.fromarray(A), os.path.join(out, f'{tid}_arm.jpg'))
    if disp: save_jpg(Image.fromarray(gray(disp, size=size)), os.path.join(out, f'{tid}_disp.jpg'), 90)
    if opacity: Image.fromarray(gray(opacity, size=size)).save(os.path.join(out, f'{tid}_opacity.png'), optimize=True)

def polyhaven_texture(e, out, tmp):
    files = json.loads(get(f"https://api.polyhaven.com/files/{e['id']}")); r = e['res']
    pick = lambda k: files[k][r]['jpg']['url'] if k in files and r in files[k] else None
    loc = {}
    for k in ('Diffuse', 'nor_gl', 'arm', 'Displacement'):
        u = pick(k)
        if u: loc[k] = os.path.join(tmp, os.path.basename(u)); get(u, loc[k])
    write_set(out, e['id'], loc['Diffuse'], loc.get('nor_gl'), arm=loc.get('arm'), disp=loc.get('Displacement'))

def ambientcg_texture(e, out, tmp):
    z = zipfile.ZipFile(io.BytesIO(get(f"https://ambientcg.com/get?file={e['id']}_{e['res']}-JPG.zip")))
    z.extractall(tmp); names = z.namelist()
    f = lambda key: next((os.path.join(tmp, n) for n in names if n.lower().endswith(f'_{key.lower()}.jpg') or n.lower().endswith(f'_{key.lower()}.png')), None)
    write_set(out, e['id'], f('Color'), f('NormalGL'), ao=f('AmbientOcclusion'), rough=f('Roughness'), metal=f('Metalness'), disp=f('Displacement'), opacity=f('Opacity'))

def pack_glb(gltf_path, out):
    """glTF + .bin + images -> one .glb (images re-saved as JPEG q85, PNG kept where it has alpha)."""
    base = os.path.dirname(gltf_path); g = json.load(open(gltf_path)); blob = bytearray(); views = []
    def add(data):
        while len(blob) % 4: blob.append(0)
        views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(data)}); blob.extend(data); return len(views) - 1
    old = [open(os.path.join(base, b['uri']), 'rb').read() for b in g['buffers']]
    remap = {}
    for i, bv in enumerate(g.get('bufferViews', [])):
        d = old[bv.get('buffer', 0)][bv.get('byteOffset', 0): bv.get('byteOffset', 0) + bv['byteLength']]
        while len(blob) % 4: blob.append(0)
        nv = dict(bv); nv['buffer'] = 0; nv['byteOffset'] = len(blob); blob.extend(d); views.append(nv); remap[i] = len(views) - 1
    for img in g.get('images', []):
        p = os.path.join(base, img.pop('uri')); im = Image.open(p); bio = io.BytesIO()
        if im.mode in ('RGBA', 'LA') and np.asarray(im.convert('RGBA'))[..., 3].min() < 255: im.save(bio, 'PNG', optimize=True); img['mimeType'] = 'image/png'
        else: im.convert('RGB').save(bio, 'JPEG', quality=85, optimize=True); img['mimeType'] = 'image/jpeg'
        img['bufferView'] = add(bio.getvalue())
    for a in g.get('accessors', []):
        if 'bufferView' in a: a['bufferView'] = remap[a['bufferView']]
    g['bufferViews'] = views; g['buffers'] = [{'byteLength': len(blob)}]
    while len(blob) % 4: blob.append(0)
    j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    with open(out, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(blob))); f.write(struct.pack('<II', len(j), 0x4E4F534A)); f.write(j)
        f.write(struct.pack('<II', len(blob), 0x004E4942)); f.write(blob)

def polyhaven_model(e, out, tmp):
    files = json.loads(get(f"https://api.polyhaven.com/files/{e['id']}")); g = files['gltf'][e['res']]['gltf']
    gp = os.path.join(tmp, os.path.basename(g['url'])); get(g['url'], gp)
    for rel, inc in g['include'].items():
        p = os.path.join(tmp, rel); os.makedirs(os.path.dirname(p), exist_ok=True); get(inc['url'], p)
    os.makedirs(os.path.dirname(out), exist_ok=True); pack_glb(gp, out)

def nasa_model(e, out, tmp):
    """NASA 3D Resources: the GLB from GitHub, then glTF-Transform (npx, needs Node) to decode its Draco compression (so Babylon
    needs no decoder from another CDN), simplify CAD-heavy meshes ('simplify' = share of vertices kept), cap textures at 2,048 px
    (kept as WebP, which Babylon reads) and write a plain GLB."""
    from urllib.parse import quote
    src = os.path.join(tmp, 'in.glb'); get('https://raw.githubusercontent.com/nasa/NASA-3D-Resources/master/' + quote(f"3D Models/{e['dir']}/{e['file']}"), src)
    cmd = ['npx', '--yes', '@gltf-transform/cli@4', 'optimize', src, out, '--compress', 'false', '--texture-compress', 'webp', '--texture-size', '2048']
    cmd += ['--simplify-ratio', str(e['simplify']), '--simplify-error', str(e.get('simplify_error', 0.005))] if e.get('simplify', 1) < 1 else ['--simplify', 'false']
    os.makedirs(os.path.dirname(out), exist_ok=True); r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[-400:])
    patch_glb(out, strip_transmission=True)  # NASA's exports mark opaque surfaces fully transmissive (like clear glass): Babylon draws them dark

def patch_glb(path, scale=None, strip_transmission=False):
    """Edit a GLB's JSON in place: wrap the scene in a node scaled to metres; drop glass-like transmission from materials."""
    d = open(path, 'rb').read(); jl = struct.unpack_from('<I', d, 12)[0]; g = json.loads(d[20:20 + jl]); rest = d[20 + jl:]
    if scale and scale != 1:
        for sc in g.get('scenes', []):
            g['nodes'].append({'name': 'scale_to_metres', 'scale': [scale] * 3, 'children': sc['nodes']}); sc['nodes'] = [len(g['nodes']) - 1]
    if strip_transmission:
        for m in g.get('materials', []):
            ex = m.get('extensions', {})  # fully transmissive (1.0) is the export slip; partial values are meant as glass and stay
            if ex.get('KHR_materials_transmission', {}).get('transmissionFactor', 0) >= 0.99: ex.pop('KHR_materials_transmission'); ex.pop('KHR_materials_ior', None)
            if not ex: m.pop('extensions', None)
        used = {k for m in g.get('materials', []) for k in m.get('extensions', {})}
        for k in ('extensionsUsed', 'extensionsRequired'):
            if k in g: g[k] = [x for x in g[k] if x not in ('KHR_materials_transmission', 'KHR_materials_ior') or x in used] or g.pop(k)
    j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(j) + len(rest))); f.write(struct.pack('<II', len(j), 0x4E4F534A)); f.write(j); f.write(rest)

def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; force = '--force' in sys.argv
    man = json.load(open(os.path.join(LIB, 'manifest.json'))); failed = []
    jobs = [('texture', e) for e in man['textures']] + [('model', e) for e in man['models']]
    for kind, e in jobs:
        if args and e['id'] not in args: continue
        out = os.path.join(LIB, 'textures', e['id']) if kind == 'texture' else os.path.join(LIB, 'models', e['id'] + '.glb')
        if os.path.exists(out) and not force: continue
        tmp = tempfile.mkdtemp(prefix='wtlib_')
        try:
            {('texture', 'polyhaven'): polyhaven_texture, ('texture', 'ambientcg'): ambientcg_texture, ('model', 'polyhaven'): polyhaven_model, ('model', 'nasa'): nasa_model}[(kind, e['src'])](e, out, tmp)
            if kind == 'model' and e.get('scale'): patch_glb(out, scale=e['scale'])  # sources not in metres ('note' in the manifest says why)
            size = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(out) for f in fs) if os.path.isdir(out) else os.path.getsize(out)
            print(f"{kind:7} {e['src']:9} {e['id']:34} {size / 1e6:5.1f} MB")
        except Exception as ex:
            failed.append(e['id']); print(f"{kind:7} {e['src']:9} {e['id']:34} FAILED: {ex}")
            if os.path.isdir(out): shutil.rmtree(out)
        finally: shutil.rmtree(tmp, ignore_errors=True)
    if failed: print('failed:', ', '.join(failed)); sys.exit(1)

if __name__ == '__main__': main()
