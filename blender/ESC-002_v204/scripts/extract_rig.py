"""Extract MAIN (the Grafter, Tripo 01a29ec3) from the packed C27 file into a clean rig file.
blender -b FortyFruitTree_v201_60fps.blend --python extract_rig.py -- OUT.blend"""
import bpy, sys
out = sys.argv[sys.argv.index('--') + 1]
keep = set(bpy.data.collections['Grafter'].all_objects)
root = bpy.data.objects['Grafter_ROOT']
for o in list(bpy.data.objects):
    if o not in keep: bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.data.collections):
    if c.name != 'Grafter': bpy.data.collections.remove(c)
g = bpy.data.collections['Grafter']; g.name = 'Main'
if g.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(g)
rig = bpy.data.objects['Main_Rig']
for o in keep:
    if o.animation_data: o.animation_data_clear()
    if o.type == 'MESH' and o.data.shape_keys and o.data.shape_keys.animation_data: o.data.shape_keys.animation_data_clear()
    if o.type == 'MESH' and o.data.shape_keys:
        for k in o.data.shape_keys.key_blocks: k.value = 0.0
for pb in rig.pose.bones:
    for c in list(pb.constraints):
        if c.type == 'IK' or c.name == 'HandRot' or (getattr(c, 'target', None) is not None and c.target.name.startswith(('IK_', 'Pole_'))):
            pb.constraints.remove(c)
    pb.location = (0, 0, 0); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
rig.parent = None; rig.matrix_world.identity() if False else None
bpy.data.objects.remove(root, do_unlink=True)
rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
bpy.context.view_layer.update()
hips = rig.matrix_world @ rig.pose.bones['mixamorig:Hips'].head
foot = min((rig.matrix_world @ v.co).z for v in bpy.data.objects['Main_Footwear'].data.vertices)
print('HIPS', tuple(round(x, 3) for x in hips), 'FOOT_MIN_Z', round(foot, 4))
print('REMAINING_CONS', [(pb.name, [c.type for c in pb.constraints]) for pb in rig.pose.bones if pb.constraints])
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print('SAVED', out)
