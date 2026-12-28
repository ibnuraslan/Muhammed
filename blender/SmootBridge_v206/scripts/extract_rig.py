"""Extract the MAIN rig (Tripo 01a29ec3, rigged in C27 FortyFruitTree_v201) into its own clean file.
blender -b FortyFruitTree_v201_60fps.blend --python extract_rig.py -- OUT_main_rig.blend"""
import bpy, sys
out = sys.argv[sys.argv.index('--') + 1]
keep = set(bpy.data.collections['Grafter'].objects)
rig = bpy.data.objects['Main_Rig']; root = bpy.data.objects['Grafter_ROOT']
mw = rig.matrix_world.copy(); rig.parent = None; rig.matrix_world = mw
rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
keep.discard(root)
for o in list(bpy.data.objects):
    if o not in keep: bpy.data.objects.remove(o)
for o in keep:
    if o.animation_data: o.animation_data_clear()
    if o.type == 'MESH' and o.data.shape_keys and o.data.shape_keys.animation_data:
        o.data.shape_keys.animation_data_clear()
    if o.type == 'MESH' and o.data.shape_keys:
        for kb in o.data.shape_keys.key_blocks[1:]:
            if not kb.name.startswith('shoulder_corr'): kb.value = 0
for pb in rig.pose.bones:
    for c in list(pb.constraints):
        if c.name in ('IK', 'HandRot'): pb.constraints.remove(c)
    pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
c = bpy.data.collections['Grafter']; c.name = 'Main'
sc = bpy.context.scene
if c.name not in sc.collection.children: sc.collection.children.link(c)
for ch in list(sc.collection.children):
    if ch != c: sc.collection.children.unlink(ch)
for o in list(sc.collection.objects): sc.collection.objects.unlink(o)
for _ in range(4): bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print('RIG_SAVED', out, [o.name for o in bpy.data.objects])
