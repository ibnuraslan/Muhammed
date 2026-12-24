"""ESC-005: bake the queue crowd from the cast_nl rigs (WOMAN, OLDER, SECOND).
blender -b --factory-startup --python bake_crowd.py -- RIG_DIR OUT.blend
Per character: 2 standing poses x 3 shirt colours, near LOD (body/clothes decimated to 30 %, hair kept) and a far LOD (6 %).
All clothes stay non-skin colours (client rule: no naked-looking background figures)."""
import bpy, sys, os, math
from mathutils import Euler
A = sys.argv[sys.argv.index('--') + 1:]
RIGDIR, OUT = A[0], A[1]
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hlib import srgb

for o in list(bpy.data.objects): bpy.data.objects.remove(o)
LIB = bpy.data.collections.new('CROWD_LIB'); bpy.context.scene.collection.children.link(LIB)
COLS = {'Woman': [None, '#2E6FD8', '#2FA36B'], 'Older': [None, '#6A3FB5', '#1FA2A8'], 'Second': [None, '#2E6FD8', '#C8323A']}
POSES = {
    0: {},
    1: {'Neck': (0, 10, 0), 'Head': (4, 14, -3), 'Spine': (0, 0, 3), 'Spine1': (0, -4, 2)},
}

def pose(rig, p):
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0)
        for c in pb.constraints:
            if c.type in ('IK', 'DAMPED_TRACK'): c.influence = 0.0
    for bn, e in p.items():
        pb = rig.pose.bones['mixamorig:' + bn]
        pb.rotation_quaternion = Euler([math.radians(a) for a in e], 'XYZ').to_quaternion()
    bpy.context.view_layer.update()

def bake(meshes, name, ratio, hair_ratio):
    dg = bpy.context.evaluated_depsgraph_get()
    parts = []
    for o in meshes:
        if any(k in o.name for k in ('Tongue', 'Teeth', 'MouthBag')): continue
        ev = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=False, depsgraph=dg)
        me.transform(o.matrix_world)
        ob = bpy.data.objects.new(name + '_' + o.name.split('_')[-1], me); LIB.objects.link(ob)
        r = hair_ratio if 'Hair' in o.name else (1.0 if 'Eye' in o.name or 'Glasses' in o.name else ratio)
        if r < 1.0:
            d = ob.modifiers.new('D', 'DECIMATE'); d.ratio = r
        parts.append(ob)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in parts:
        bpy.context.view_layer.objects.active = ob; ob.select_set(True)
        for m in list(ob.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
        ob.select_set(False)
    for ob in parts: ob.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join(); j = bpy.context.view_layer.objects.active; j.name = name
    for p in j.data.polygons: p.use_smooth = True
    return j

for ch, cols in COLS.items():
    with bpy.data.libraries.load(os.path.join(RIGDIR, ch + '_rig.blend'), link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == ch]
    c = bpy.data.collections[ch]; bpy.context.scene.collection.children.link(c)
    rig = bpy.data.objects[ch + '_Rig']; meshes = [o for o in c.objects if o.type == 'MESH']
    shirt = bpy.data.objects[ch + '_Shirt']; m0 = shirt.material_slots[0].material
    for pi, p in POSES.items():
        pose(rig, p)
        for ci, col in enumerate(cols):
            if col is None:
                m = m0
            else:
                m = m0.copy(); m.name = f'{ch}_Shirt_{ci}'
                for n in m.node_tree.nodes:
                    if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap'):
                        n.inputs['Use Original'].default_value = 0.0
                        n.inputs['Shirt Colour'].default_value = (*srgb(col), 1)
            shirt.material_slots[0].material = m
            bake(meshes, f'Crowd_{ch}_{pi}{ci}', 0.30, 0.55)
            if pi == 0:
                bake(meshes, f'Far_{ch}_{ci}', 0.05, 0.12)
    shirt.material_slots[0].material = m0
    for o in list(c.objects): bpy.data.objects.remove(o)
    bpy.data.collections.remove(c)
for o in LIB.objects:
    o.location = (0, 0, 0)
    print('BAKED', o.name, len(o.data.polygons))
for _ in range(3): bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
