"""Extract MAIN (the Grafter rig) from the packed C27 file: animation, IK/rotation constraints and the root cleared, rest pose,
collection renamed 'Main'.  blender -b FortyFruitTree_v201_60fps.blend --python extract_main.py -- OUT.blend"""
import bpy, sys
OUT = sys.argv[sys.argv.index('--') + 1]
g = bpy.data.collections['Grafter']
keep = set(g.all_objects)
for o in list(bpy.data.objects):
    if o not in keep: bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.data.collections):
    if c != g: bpy.data.collections.remove(c)
sc = bpy.context.scene
if g.name not in [c.name for c in sc.collection.children]: sc.collection.children.link(g)
g.name = 'Main'
rig = bpy.data.objects['Main_Rig']
for o in g.all_objects:
    o.animation_data_clear()
    if o.type == 'MESH' and o.data.shape_keys: o.data.shape_keys.animation_data_clear()
    if o.type == 'MESH' and o.data.shape_keys:
        for kb in o.data.shape_keys.key_blocks: kb.value = 0.0
for pb in rig.pose.bones:
    for c in list(pb.constraints):
        if c.type in ('IK', 'COPY_ROTATION', 'CHILD_OF', 'DAMPED_TRACK', 'TRACK_TO'): pb.constraints.remove(c)
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
root = bpy.data.objects.get('Grafter_ROOT')
mw = rig.matrix_world.copy()
if root: bpy.data.objects.remove(root, do_unlink=True)
rig.parent = None; rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
print('remaining constraints', [(pb.name, c.type) for pb in rig.pose.bones for c in pb.constraints])
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('MAIN_SAVED', OUT)
