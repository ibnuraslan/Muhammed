"""Extract the MAIN rig (Tripo 01a29ec3, C27 FortyFruitTree_v201 package) into a clean file.
blender -b --factory-startup --python extract_rig.py -- C27.blend OUT.blend
Animation cleared, IK/HandRot constraints removed (re-added per film), root removed, collection named 'Main'."""
import bpy, sys
A = sys.argv[sys.argv.index('--') + 1:]
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
with bpy.data.libraries.load(A[0], link=False) as (src, dst):
    dst.collections = ['Grafter']
c = bpy.data.collections['Grafter']; c.name = 'Main'; bpy.context.scene.collection.children.link(c)
rig = bpy.data.objects['Main_Rig']
for o in list(c.objects):
    if o.type == 'EMPTY': bpy.data.objects.remove(o)
mw = rig.matrix_world.copy(); rig.parent = None; rig.matrix_world = mw
rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
for o in c.all_objects:
    o.animation_data_clear()
    if o.type == 'MESH' and o.data.shape_keys:
        o.data.shape_keys.animation_data_clear()
        for k in o.data.shape_keys.key_blocks: k.value = 0.0
rig.data.animation_data_clear()
for pb in rig.pose.bones:
    for cn in list(pb.constraints):
        if cn.type == 'IK' or cn.name == 'HandRot': pb.constraints.remove(cn)
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
for o in list(bpy.data.objects):
    if o.users_collection == () or (o.name not in c.all_objects): bpy.data.objects.remove(o)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.context.view_layer.update()
print('HEAD', rig.matrix_world @ rig.pose.bones['mixamorig:Head'].head, 'HIPS', rig.matrix_world @ rig.pose.bones['mixamorig:Hips'].head)
bpy.ops.wm.save_as_mainfile(filepath=A[1], compress=True)
