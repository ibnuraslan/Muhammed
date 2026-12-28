import bpy, sys, os
# blender -b --factory-startup --python extract_rig.py -- C27_PACKAGE.blend OUT_main_rig.blend
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_a = sys.argv[sys.argv.index('--') + 1:]
src, OUTR = _a[0], _a[1]
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
with bpy.data.libraries.load(src, link=False) as (s, d):
    d.collections = ['Grafter']
c = bpy.data.collections['Grafter']; c.name = 'Main'; bpy.context.scene.collection.children.link(c)
for o in list(c.all_objects):
    if o.animation_data: o.animation_data.action = None
    if o.type == 'MESH' and o.data.shape_keys and o.data.shape_keys.animation_data: o.data.shape_keys.animation_data.action = None
    if o.type == 'MESH' and o.data.shape_keys:
        for k in o.data.shape_keys.key_blocks: k.value = 0.0
rig = bpy.data.objects['Main_Rig']
for pb in rig.pose.bones:
    for cn in list(pb.constraints):
        if cn.type == 'IK' or cn.name == 'HandRot': pb.constraints.remove(cn)
    pb.location = (0,0,0); pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=(1,0,0,0); pb.scale=(1,1,1)
root = bpy.data.objects.get('Grafter_ROOT')
rig.parent = None
if root: bpy.data.objects.remove(root)
# stray objects pulled in by constraints
for o in list(bpy.data.objects):
    if o.name not in c.all_objects: bpy.data.objects.remove(o)
import hairfix; hairfix.apply()
print('BONES', len(rig.data.bones), [b.name for b in rig.data.bones][:70])
print('OBJS', [o.name for o in c.all_objects])
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUTR, compress=False)
