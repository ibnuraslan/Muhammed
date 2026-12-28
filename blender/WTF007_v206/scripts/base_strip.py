"""WTF-007 stage 0: a clean base from the CantBlink_v201 package (reuse of our own studio assets).
blender -b CantBlink_v201_60fps.blend --python base_strip.py -- OUT.blend
Keeps: EYE (macro eye model), EXAM (exam room), LIB (furniture library), MAIN + WOMAN rigs (with their IK rigs and face keys),
the compositor grade. Removes: OR, CORR, BED sets, FX props, devices, the camera and EVERY animation (shots are re-authored).
Visibility after the strip = each object's state at a frame where its set was on screen in CantBlink (so statically hidden
asset parts stay hidden)."""
import bpy, sys
from mathutils import Vector
OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene; OB = bpy.data.objects

# 1) record the on-screen visibility per set (frames where that set was rendered in CantBlink)
probe = {'EYE': 50, 'EXAM': 200, 'MAIN': 200, 'WOMAN': 200, 'LIB': 200}
vis = {}
for cn, f in probe.items():
    sc.frame_set(f)
    for o in bpy.data.collections[cn].all_objects:
        vis[o.name] = (o.hide_render, o.hide_viewport)
for o in bpy.data.collections['CHAR'].objects:
    vis[o.name] = (False, False)

# 2) delete unused sets/props
def kill_coll(name):
    c = bpy.data.collections.get(name)
    if not c: return
    for o in list(c.all_objects): bpy.data.objects.remove(o, do_unlink=True)
    for ch in list(c.children_recursive): bpy.data.collections.remove(ch)
    bpy.data.collections.remove(c)
for cn in ('OR', 'CORR', 'BED', 'FX', 'DEVICES'):
    kill_coll(cn)
for o in list(OB):
    if o.type == 'CAMERA': bpy.data.objects.remove(o, do_unlink=True)

# 3) clear every animation
for coll in (bpy.data.objects, bpy.data.materials, bpy.data.cameras, bpy.data.lights, bpy.data.worlds, bpy.data.node_groups,
             bpy.data.shape_keys, bpy.data.curves, bpy.data.meshes, bpy.data.scenes):
    for idb in coll:
        if getattr(idb, 'animation_data', None): idb.animation_data_clear()
        nt = getattr(idb, 'node_tree', None)
        if nt is not None and nt.animation_data: nt.animation_data_clear()
cg = sc.compositing_node_group
if cg and cg.animation_data: cg.animation_data_clear()
for a in list(bpy.data.actions): bpy.data.actions.remove(a)

# 4) restore visibility, rest poses
for o in OB:
    if o.name in vis: o.hide_render, o.hide_viewport = vis[o.name]
for rig in (OB['Main_Rig'], OB['Woman_Rig']):
    for pb in rig.pose.bones:
        pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
        for c in pb.constraints:
            if c.type in ('IK', 'COPY_ROTATION'): c.influence = 0.0
for me in (OB['Main_Body'], OB['Woman_Body']):
    if me.data.shape_keys:
        for kb in me.data.shape_keys.key_blocks[1:]: kb.value = 0.0
# CantBlink-only eye parts (sling, slot, ghost, muscle glow) hidden for good; the cutaway window closed
for o in bpy.data.collections['EYE'].all_objects:
    if any(k in o.name for k in ('Sling', 'Slot', 'Ghost', 'Chev', 'Ring')):
        o.hide_render = True; o.hide_viewport = True
bpy.ops.outliner.orphans_purge(do_recursive=True)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False)
print('BASE_SAVED', OUT, len(OB), 'objects')
print('EYE', [o.name for o in bpy.data.collections['EYE'].all_objects])
print('MAIN', [o.name for o in bpy.data.collections['MAIN'].all_objects])
print('EXAM_SAMPLE', [o.name for o in bpy.data.collections['EXAM'].all_objects if not o.hide_render][:200])
