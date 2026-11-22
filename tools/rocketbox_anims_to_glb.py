"""Pack Microsoft Rocketbox animations (3ds Max FBX) into one GLB: a bare skeleton plus one glTF animation per clip.

Run with Blender's Python (see tools/rocketbox_to_glb.py):

    bpyenv/bin/python tools/rocketbox_anims_to_glb.py <out.glb> <anim.fbx> [<anim.fbx> ...]

Each clip is named after its file (f_walk_neutral_01.max.fbx -> f_walk_neutral_01). Rocketbox animations all drive the same
80-bone biped ("Bip01 ..."), so in Babylon a clip can be played on any Rocketbox character by copying its animation group onto
that character's nodes, matched by name (AnimationGroup.clone with a target converter that looks nodes up by name).

To make clips portable between characters of different builds, only bone rotations are kept, plus the position of the root
and pelvis (so walks bob and sitting moves the hips down); bone positions and scales elsewhere would stretch a character's limbs
to the proportions of the body the motion was recorded on. Walks and runs are "in place" (Rocketbox's _xy folders: forward
motion removed), so the game moves the character and the clip only animates the body.
"""
import bpy, sys, os

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
out, files = argv[0], argv[1:]
KEEP_LOC = {'Bip01', 'Bip01 Pelvis'}

def fcurves(action):
    """All F-curves of an action (Blender 4.4+ keeps them in layers / strips / channel bags)."""
    if hasattr(action, 'layers') and action.layers:
        return [(cb, fc) for L in action.layers for st in L.strips for cb in st.channelbags for fc in cb.fcurves]
    return [(action, fc) for fc in action.fcurves]

bpy.ops.wm.read_factory_settings(use_empty=True)
base = None; clips = []
for f in files:
    before = set(bpy.data.objects); acts_before = set(bpy.data.actions)
    bpy.ops.import_scene.fbx(filepath=f, use_anim=True)
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == 'ARMATURE')
    act = next((a for a in bpy.data.actions if a not in acts_before and not a.name.startswith('Bip01 Footsteps')), None)
    for a in [a for a in bpy.data.actions if a not in acts_before and a is not act]: bpy.data.actions.remove(a)
    if act is None: print('no action in', f); continue
    act.name = os.path.basename(f).split('.')[0]; act.use_fake_user = True
    for owner, fc in fcurves(act):  # keep rotations everywhere, positions only at the root and pelvis, no scales
        path = fc.data_path; bone = path.split('"')[1] if '"' in path else ''
        if path.endswith('.scale') or (path.endswith('.location') and bone not in KEEP_LOC): owner.fcurves.remove(fc)
    clips.append(act)
    if base is None:
        base = arm; base.name = 'Bip01'
        for o in new:
            if o is not base: bpy.data.objects.remove(o)
    else:
        for o in new: bpy.data.objects.remove(o)
# Put every clip on the base skeleton as an NLA track, so the exporter writes each one as its own animation
base.animation_data_create(); base.animation_data.action = None
for act in clips:
    tr = base.animation_data.nla_tracks.new(); tr.name = act.name
    st = tr.strips.new(act.name, int(act.frame_range[0]), act)
    if hasattr(st, 'action_slot') and act.slots: st.action_slot = act.slots[0]
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_animations=True, export_animation_mode='NLA_TRACKS', export_skins=True,
                          export_yup=True, export_force_sampling=True, export_optimize_animation_size=True, export_def_bones=False)
print(f'{out}: {os.path.getsize(out) / 1e6:.1f} MB, {len(clips)} clips: {", ".join(a.name for a in clips)}')
