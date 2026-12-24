"""Extract the Grafter rig (Tripo 01a29ec3, Mixamo skeleton, 22 face keys) from the packed C27 file into a clean rig.blend:
animation cleared, film IK/HandRot constraints stripped (char.add_ik re-adds them), rig recentred on the hips.
blender -b --factory-startup --python extract_rig.py -- C27.blend OUT_rig.blend"""
import bpy, sys
A = sys.argv[sys.argv.index('--') + 1:]
src, out = A
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(src, link=False) as (s, d):
    d.collections = ['Grafter']
c = bpy.data.collections['Grafter']; c.name = 'Main'
bpy.context.scene.collection.children.link(c)
for o in list(c.objects):
    if o.name == 'Grafter_ROOT': bpy.data.objects.remove(o)
rig = bpy.data.objects['Main_Rig']
for o in c.objects:
    o.animation_data_clear()
    if o.type == 'MESH' and o.data.shape_keys:
        o.data.shape_keys.animation_data_clear()
        for k in o.data.shape_keys.key_blocks: k.value = 0.0
mw = rig.matrix_world.copy(); rig.parent = None; rig.matrix_world = mw
for pb in rig.pose.bones:
    for cn in list(pb.constraints):
        if cn.type == 'IK' or cn.name == 'HandRot': pb.constraints.remove(cn)
    pb.location = (0, 0, 0); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.update()
h = rig.matrix_world @ rig.pose.bones['mixamorig:Hips'].head
rig.location.x -= h.x; rig.location.y -= h.y
print('RIG at', tuple(rig.location), 'rot', tuple(rig.rotation_euler), 'scale', tuple(rig.scale))
for m in bpy.data.materials: print('MAT', m.name, [n.name for n in m.node_tree.nodes][:14] if m.use_nodes else '')
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
