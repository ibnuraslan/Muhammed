"""Kitchen/front room inside the real house (front wall x=4.19, door y~0, windows y=1.91 and 3.74),
open window for the camera push, props, interior lights, porch lamp, night emissives.
blender -b asm.blend --python 04_interior.py -- OUT.blend"""
import bpy, bmesh, sys, os, math, json
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from lib_anim import *
OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
C_INT = coll('INTERIOR')
FZ = 0.646

def find(suffix):
    return [o for o in bpy.data.objects if o.name.endswith(suffix)][0]
house = find('HOUSE_body')
house.data = house.data.copy()   # unique mesh: we cut the open window pane out of it

# ---- open the window at y=1.91 (asset-local glass Object_136 centre (2.55, 4.2, 2.1), 0.72 x 2.01): delete glass faces
me = house.data; bm = bmesh.new(); bm.from_mesh(me)
glass_idx = [i for i, m in enumerate(me.materials) if m and 'Glass' in m.name]
kill = [f for f in bm.faces if f.material_index in glass_idx and abs(f.calc_center_median().x - 2.55) < 0.45
        and abs(f.calc_center_median().y - 4.2) < 0.2 and 1.0 < f.calc_center_median().z < 3.2]
bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(me); bm.free()
print('OPEN_WINDOW glass faces removed', len(kill))

# ---- interior walls a clean teal (style: interiors in blue/teal tones), ceiling stays white
for m in me.materials:
    if m and m.name.startswith('PaintedPlaster017_2K_Walls'):
        m2 = m.copy(); m2.name = 'INT_walls_teal'
        p = m2.node_tree.nodes.get('Principled BSDF')
        if p:
            for l in list(p.inputs['Base Color'].links): m2.node_tree.links.remove(l)
            p.inputs['Base Color'].default_value = (*srgb('5FC4CF'), 1); p.inputs['Roughness'].default_value = 0.6
        idx = list(me.materials).index(m); me.materials[idx] = m2

# ---- floor (wood) over the whole house footprint at porch height
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
mesh = bpy.data.meshes.new('INT_floor'); bm.to_mesh(mesh); bm.free()
fl = bpy.data.objects.new('INT_floor', mesh); C_INT.objects.link(fl)
fl.scale = (11.75, 19.3, 1); fl.location = ((-7.6 + 4.15) / 2, (-5.2 + 14.1) / 2, FZ + 0.002)
mw = bpy.data.materials.get('MAT_woodfloor')
if mw: mesh.materials.append(mw)
else: mesh.materials.append(flat('INT_wood', 'B07A4A', 0.45))
# UVs scaled: wood planks via generated coords are fine for the Object-mapped library material

def put(asset, name, loc, rz=0.0, scale=1.0):
    root, objs = copy_asset(asset, name, C_INT)
    if root is None: return None, {}
    root.location = loc; root.rotation_euler = (0, 0, math.radians(rz)); root.scale = (scale,) * 3
    return root, objs
TBL = Vector((1.55, 2.75, FZ))
table, _ = put('KITCHEN_TABLE', 'K_table', TBL, 90.0)          # long side along Y
chair, _ = put('CHAIR', 'K_chair', (0.55, 3.2, FZ), -90.0)
TOP = FZ + 0.85
cups, cobj = put('CUPS', 'K_cups', (TBL.x, TBL.y + 0.2, TOP), 0.0)
# mugs as separate rattle objects (keep the dish set too)
mug0 = cobj.get('CUPS_mug_0'); mug1 = cobj.get('CUPS_mug_1'); dishes = cobj.get('CUPS_dishes')
for o in (mug0, mug1, dishes):
    if o: o.parent = None
if dishes: dishes.matrix_world = Matrix.Translation((TBL.x - 0.05, TBL.y + 0.25, TOP))
if mug0: mug0.matrix_world = Matrix.Translation((TBL.x + 0.25, TBL.y - 0.45, TOP))
if mug1: mug1.matrix_world = Matrix.Translation((TBL.x + 0.05, TBL.y - 0.6, TOP))
# picture frame on the front wall between the windows (inner face x=4.19), facing -X
frame, fobj = put('FRAME', 'K_frame', (4.15, 2.83, 2.45), 90.0)
# box for S12 (logo side) on the table, hidden until morning (f1890)
box, bobj = put('BOX', 'K_box', (TBL.x + 0.15, TBL.y - 0.35, TOP), 90.0)
for o in [box] + list(bobj.values()):
    key_hide(o, 1, True); key_hide(o, 1890, False)
# hide mugs/dishes in the morning (packed)
for o in (mug0, mug1, dishes):
    if o: key_hide(o, 1, False); key_hide(o, 1890, True)
for o in bpy.data.objects:
    if o.animation_data and o.animation_data.action:
        for fc in iter_fcurves(o.animation_data.action):
            if 'hide' in fc.data_path:
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

# ---- lights: warm ceiling key + soft fill (faces lit), porch lamp, window glow at night
def area(name, loc, size, energy, col, rot=(0, 0, 0)):
    bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object; l.name = name
    l.data.size = size; l.data.energy = energy; l.data.color = srgb(col); l.rotation_euler = rot; link(l, C_INT); return l
k1 = area('INT_key', (2.0, 2.2, 3.55), 1.8, 260, 'FFE6C8')
k2 = area('INT_fill', (-1.5, 3.5, 2.2), 2.5, 160, 'FFF4E8', (math.radians(70), 0, math.radians(-110)))
bpy.ops.object.light_add(type='POINT', location=(5.6, 0.0, 3.3)); pl = bpy.context.object; pl.name = 'PORCH_lamp'
pl.data.energy = 0; pl.data.color = srgb('FFD9A0'); pl.data.shadow_soft_size = 0.2; link(pl, C_INT)
for f, e in ((1, 0), (1609, 0), (1612, 120), (1890, 120), (1935, 0)):
    pl.data.energy = e; pl.data.keyframe_insert('energy', frame=f)
for l, day, night in ((k1, 260, 330), (k2, 160, 120)):
    for f, e in ((1, day), (1590, day), (1630, night), (1890, night), (1935, day)):
        l.data.energy = e; l.data.keyframe_insert('energy', frame=f)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('INTERIOR_OK')
