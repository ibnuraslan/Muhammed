"""Extract MAIN (the Grafter) from the packed C27 FortyFruitTree_v201 file into a clean rig .blend:
animation cleared, film-added IK/HandRot constraints removed, everything else deleted. Collection 'Main'.
blender -b FortyFruitTree_v201_60fps.blend --python extract_rig.py -- OUT.blend"""
import bpy, sys
OUT = sys.argv[sys.argv.index('--') + 1]
g = bpy.data.collections['Grafter']
keep = set(o for o in g.all_objects if o.name != 'Grafter_ROOT')
for o in list(bpy.data.objects):
    if o not in keep: bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.data.collections):
    if c != g: bpy.data.collections.remove(c)
g.name = 'Main'
for sc in bpy.data.scenes:
    if g.name not in sc.collection.children: sc.collection.children.link(g)
rig = bpy.data.objects['Main_Rig']; rig.parent = None; rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
for o in keep:
    if o.animation_data: o.animation_data_clear()
    if o.type == 'MESH' and o.data.shape_keys and o.data.shape_keys.animation_data: o.data.shape_keys.animation_data_clear()
    if o.type == 'MESH' and o.data.shape_keys:
        for k in o.data.shape_keys.key_blocks: k.value = 0.0
for pb in rig.pose.bones:
    for c in list(pb.constraints):
        if c.name in ('IK', 'HandRot'): pb.constraints.remove(c)
    pb.location = (0, 0, 0); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('RIG_OK', [o.name for o in keep])
