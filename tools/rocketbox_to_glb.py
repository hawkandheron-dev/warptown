"""Convert a Microsoft Rocketbox avatar (3ds Max FBX + TGA textures) into a web-ready GLB.

Run with Blender's Python (Blender 4.2+ or the `bpy` module from PyPI, e.g. in a venv: `uv venv -p 3.13 bpyenv;
uv pip install bpy`):

    bpyenv/bin/python tools/rocketbox_to_glb.py <avatar folder> <out.glb> [texture size, default 1024]

<avatar folder> is a Rocketbox folder such as Assets/Avatars/Professions/Medical_Female_01 (it holds Export/<name>.fbx and
Textures/). Rocketbox: https://github.com/microsoft/Microsoft-Rocketbox (MIT licence).

What it does:
- imports the FBX (the high-poly mesh, about 8,000 triangles, on the 80-bone 3ds Max biped skeleton "Bip01") and drops the
  footstep helper and the FBX's bind-pose take;
- rebuilds each material from the textures in Textures/ (the FBX's own texture paths point at the artist's machine): colour,
  tangent-space normal map (OpenGL convention, as glTF wants; Rocketbox's Unity importer doesn't flip them either) and a
  roughness map worked out from the specular map (shinier where the specular map is bright);
- the hair/eyelash material (*_opacity) keeps its alpha and is exported as an alpha cut-out (MASK), double-sided;
- resizes textures (colour and roughness as JPEG, normal as JPEG at high quality, opacity as PNG) and exports a GLB with the
  skin, Y up, metres, no animations (those come separately, see tools/rocketbox_anims_to_glb.py).
"""
import bpy, sys, os, json, struct, tempfile
import numpy as np
from PIL import Image

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
src, out = argv[0], argv[1]
size = int(argv[2]) if len(argv) > 2 else 1024
name = os.path.basename(os.path.normpath(src))
texdir = os.path.join(src, 'Textures')
tmp = tempfile.mkdtemp(prefix='rb_')

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(src, 'Export', name + '.fbx'), use_anim=False)
for o in list(bpy.data.objects):
    if o.type == 'EMPTY': bpy.data.objects.remove(o)
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); arm.name = 'Bip01'  # the skeleton's root keeps its biped name, so animation clips find it

def prep(fn, kind):
    """Resize a TGA into the temp folder as JPEG/PNG and load it into Blender."""
    im = Image.open(os.path.join(texdir, fn))
    if kind == 'opacity':
        im = im.convert('RGBA').resize((size, size), Image.LANCZOS); p = os.path.join(tmp, fn[:-4] + '.png'); im.save(p, optimize=True)
    elif kind == 'rough':
        s = np.asarray(im.convert('L'), dtype=np.float32) / 255
        r = np.clip(0.92 - 0.65 * s, 0.25, 0.95)  # bright specular = smooth (skin highlights, glossy shoes); dark = matte cloth
        im = Image.fromarray((r * 255).astype(np.uint8)).resize((size, size), Image.LANCZOS); p = os.path.join(tmp, fn[:-4].replace('specular', 'roughness') + '.jpg'); im.save(p, quality=88)
    else:
        im = im.convert('RGB').resize((size, size), Image.LANCZOS); p = os.path.join(tmp, fn[:-4] + '.jpg'); im.save(p, quality=92 if kind == 'normal' else 88)
    img = bpy.data.images.load(p)
    if kind in ('normal', 'rough'): img.colorspace_settings.name = 'Non-Color'
    return img

masked = []
for m in bpy.data.materials:
    base = m.name.split('.')[0]
    files = {k: base + '_' + k + '.tga' for k in ('color', 'normal', 'specular')}
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    outn = nt.nodes.new('ShaderNodeOutputMaterial'); bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bsdf.outputs['BSDF'], outn.inputs['Surface'])
    bsdf.inputs['Metallic'].default_value = 0.0
    if base.endswith('_opacity'):
        tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = prep(files['color'], 'opacity')
        nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color']); nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
        bsdf.inputs['Roughness'].default_value = 0.6; m.use_backface_culling = False; masked.append(m.name); continue
    if os.path.exists(os.path.join(texdir, files['color'])):
        tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = prep(files['color'], 'color'); nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    if os.path.exists(os.path.join(texdir, files['normal'])):
        tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = prep(files['normal'], 'normal'); nm = nt.nodes.new('ShaderNodeNormalMap')
        nt.links.new(tex.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    if os.path.exists(os.path.join(texdir, files['specular'])):
        tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = prep(files['specular'], 'rough'); nt.links.new(tex.outputs['Color'], bsdf.inputs['Roughness'])
    else: bsdf.inputs['Roughness'].default_value = 0.7

bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_image_format='AUTO', export_animations=False, export_skins=True,
                          export_yup=True, export_apply=False, export_extras=False)

# Hair and eyelashes: an alpha cut-out (sharp, never mis-sorted), drawn from both sides
with open(out, 'rb') as f: data = f.read()
jl = struct.unpack_from('<I', data, 12)[0]; js = json.loads(data[20:20 + jl]); rest = data[20 + jl:]
for mat in js.get('materials', []):
    if mat.get('name') in masked: mat['alphaMode'] = 'MASK'; mat['alphaCutoff'] = 0.4; mat['doubleSided'] = True
js.setdefault('asset', {})['copyright'] = 'Microsoft Rocketbox Avatar Library (MIT licence)'
jb = json.dumps(js, separators=(',', ':')).encode(); jb += b' ' * (-len(jb) % 4)
with open(out, 'wb') as f:
    f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(jb) + len(rest))); f.write(struct.pack('<II', len(jb), 0x4E4F534A)); f.write(jb); f.write(rest)
print(f'{name}: {os.path.getsize(out) / 1e6:.1f} MB, materials {[m.name for m in bpy.data.materials]}, masked {masked}')
