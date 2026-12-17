"""Set dressing (client: no empty land): fence + mailbox + flowerbeds + bushes round the house, scattered grass tufts,
more trees, distant neighbour houses, construction props during the build. Collection instances (cheap in Cycles).
blender -b in.blend --python 03c_dress.py -- DRESS.blend OUT.blend"""
import bpy, sys, os, math, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from lib_anim import *
a = sys.argv[sys.argv.index('--') + 1:]; DRESS, OUT = a[0], a[1]
sc = bpy.context.scene
have = set()
if os.path.exists(DRESS):
    with bpy.data.libraries.load(DRESS, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c.isupper() and c != 'DRESS']
    SRC = coll('DRESS_SRC')
    for c in dst.collections:
        if c is None: continue
        SRC.children.link(c); have.add(c.name)
    bpy.context.view_layer.layer_collection.children['DRESS_SRC'].exclude = True
have |= {c.name for c in bpy.data.collections if c.name in ('TREE_A', 'TREE_B', 'FENCE', 'EXCAVATOR', 'BULLDOZER')}
print('DRESS have', sorted(have))
C = coll('DRESSING')
rnd = random.Random(32)

def inst(asset, loc, rz=0.0, s=1.0, hide=None, name=None):
    if asset not in have: return None
    e = bpy.data.objects.new(name or ('D_' + asset), None); e.instance_type = 'COLLECTION'
    e.instance_collection = bpy.data.collections[asset]; C.objects.link(e)
    e.location = loc; e.rotation_euler = (0, 0, math.radians(rz)); e.scale = (s, s, s)
    if hide:
        f_on, f_off = hide
        key_hide(e, 1, f_on > 1)
        if f_on > 1: key_hide(e, f_on, False)
        if f_off: key_hide(e, f_off, True)
    return e

ROADPTS = []
for k in ('CL_BL', 'CL_BR1', 'CL_BRG', 'CL_BR2'):
    o = bpy.data.objects.get(k)
    if o: ROADPTS += [(p.co.x, p.co.y) for p in list(o.data.splines[0].points)[::3]]
def in_road(x, y, margin=14.5):
    """inside the road corridors (trunks |x|<margin beyond the fork, branches round the house)"""
    if abs(y) > 70 and abs(x) < margin: return True
    m2 = margin * margin
    return any((px - x) ** 2 + (py - y) ** 2 < m2 for px, py in ROADPTS)

# ---------------- house plot: picket fence (gate at the path), mailbox, flowerbeds, bushes, hedge
X0, X1, Y0, Y1 = -11.0, 12.5, -9.5, 18.5
def fence_line(p0, p1, gap=None):
    p0, p1 = Vector(p0), Vector(p1); L = (p1 - p0).length; n = max(1, int(L / 2.4))
    d = (p1 - p0) / n; ang = math.degrees(math.atan2(d.y, d.x))
    for i in range(n):
        c = p0 + d * (i + 0.5)
        if gap and abs(c.y - gap[1]) < 1.6 and abs(c.x - gap[0]) < 1.6: continue
        inst('GARDEN_FENCE' if 'GARDEN_FENCE' in have else 'FENCE', (c.x, c.y, 0), ang, 1.0)
fence_line((X1, Y0), (X1, Y1), gap=(X1, 0.0))
fence_line((X0, Y0), (X1, Y0)); fence_line((X0, Y1), (X1, Y1)); fence_line((X0, Y0), (X0, Y1))
inst('MAILBOX', (X1 + 0.6, 1.9, 0), 90)
for y in (-2.0, -3.4, 2.0, 3.4):
    inst('FLOWERBED' if 'FLOWERBED' in have else 'FLOWERS', (7.9, y, 0), 90, 1.0)
for x, y in ((7.6, -6.2), (7.6, 15.0), (-8.6, -6.4), (-8.6, 15.2), (9.6, 8.0), (9.8, -8.0), (-9.6, 4.0), (3.0, -8.2), (-3.0, -8.2)):
    inst(rnd.choice(['BUSH_A', 'BUSH_B']), (x, y, 0), rnd.uniform(0, 360), rnd.uniform(0.8, 1.15))
for i in range(6):
    inst('HEDGE', (-9.0 + i * 3.0, Y1 - 1.0, 0), 0, 1.0)
for x, y in ((-12.5, -12.0), (12.0, 16.0), (-12.0, 19.5)):
    inst(rnd.choice(['TREE_C', 'TREE_D']), (x, y, 0), rnd.uniform(0, 360), rnd.uniform(0.55, 0.7))

for i in range(0, 9):
    y = Y0 + 1.5 + i * 3.2
    if abs(y) > 2.2: inst(rnd.choice(['BUSH_A', 'BUSH_B']), (X1 - 1.0, y, 0), rnd.uniform(0, 360), rnd.uniform(0.7, 1.0))
for x in (-6.0, -1.0, 4.0):
    inst('FLOWERBED', (x, Y0 + 0.9, 0), 0, 1.0)
for x in (-9.5, -4.5, 0.5, 5.5):
    inst(rnd.choice(['BUSH_A', 'BUSH_B']), (x, Y1 - 2.4, 0), rnd.uniform(0, 360), 0.9)
import bmesh as _bm
M_TRACK = bpy.data.materials.get('MAT_soil')
def track(name, p0, p1, w=2.2):
    p0, p1 = Vector((p0[0], p0[1], 0)), Vector((p1[0], p1[1], 0)); d = (p1 - p0); L_ = d.length; d.normalize(); n = Vector((-d.y, d.x, 0))
    bm = _bm.new(); vs = [bm.verts.new(p0 + n * w / 2), bm.verts.new(p1 + n * w / 2), bm.verts.new(p1 - n * w / 2), bm.verts.new(p0 - n * w / 2)]
    bm.faces.new(vs); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C.objects.link(o); o.location.z = 0.012; me.materials.append(M_TRACK)
track('Track_lot', (44, -2), (120, 20)); track('Track_farm', (-45, -30), (-150, -40)); track('Track_n', (40, 60), (90, 160))
# ---------------- countryside: trees, bushes, rocks outside the road corridors
species = [s for s in ('TREE_A', 'TREE_B', 'TREE_C', 'TREE_D') if s in have]
n_t = 0
while n_t < 150:
    x = rnd.uniform(-160, 160); y = rnd.uniform(-260, 220)
    r = math.hypot(x, y - 4)
    if r < 46 or in_road(x, y, 17): continue
    if 40 < x < 60 and -14 < y < 8: continue          # outer lot (S13)
    inst(rnd.choice(species), (x, y, 0), rnd.uniform(0, 360), rnd.uniform(1.05, 1.6)); n_t += 1
    for _ in range(rnd.randint(0, 2)):
        bx, by = x + rnd.uniform(-6, 6), y + rnd.uniform(-6, 6)
        if not in_road(bx, by, 15): inst(rnd.choice(['BUSH_A', 'BUSH_B', 'ROCK']), (bx, by, 0), rnd.uniform(0, 360), rnd.uniform(0.7, 1.3))
for (x, y, rz, k) in ((-62, 34, 75, 'B'), (64, -30, -100, 'A'), (-60, -42, 100, 'A'), (66, 46, -80, 'B'), (-48, -110, 10, 'B'), (52, 120, 200, 'A'),
                      (-95, 45, 30, 'A'), (115, -35, -60, 'B'), (-80, -160, 10, 'B'), (100, 130, 200, 'A'), (-130, 120, 120, 'A'), (140, -170, 80, 'B')):
    inst('NEIGHBOR_HOUSE_' + k, (x, y, 0), rz, 1.0)
inst('BARN', (-150, -40, 0), 70, 1.0)

# ---------------- construction props: visible while building (1-1215), cones/barriers along the trunk front
CON = (1, 1215)
for i, y in enumerate(range(-150, -84, 6)):
    inst('CONE', (9.3, y, 0), 0, 1.0, hide=CON); inst('CONE', (-9.3, y + 3, 0), 0, 1.0, hide=CON)
inst('BARRIER', (0.0, -71.0, 0), 0, 1.0, hide=(1, 650))
inst('BARRIER', (4.5, -71.0, 0), 0, 1.0, hide=(1, 650)); inst('BARRIER', (-4.5, -71.0, 0), 0, 1.0, hide=(1, 650))
inst('SIGN_ROADWORK', (11.5, -125, 0), 90, 1.0, hide=CON); inst('SIGN_ROADWORK', (-11.5, -112, 0), -90, 1.0, hide=CON)
for (x, y) in ((-17, -120), (16, -138), (-18, -150), (36, -30), (-37, 25)):
    inst('DIRT_PILE', (x, y, 0), rnd.uniform(0, 360), rnd.uniform(0.8, 1.2), hide=CON)
inst('SITE_TRAILER', (-24, -96, 0), 90, 1.0, hide=CON)
inst('PORTABLE_TOILET', (-24, -103, 0), 90, 1.0, hide=CON)
inst('GRAVEL_PILE' if 'GRAVEL_PILE' in have else 'PIPES', (19, -110, 0), 30, 1.0, hide=CON)
for o in C.objects:
    if o.animation_data and o.animation_data.action:
        for fc in iter_fcurves(o.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

# ---------------- grass tufts: GN scatter on a ground-hugging plane, excluding house, tunnel, path, road corridors
if 'GRASS_TUFT' in have:
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=60, y_segments=60, size=0.5)
    bmesh.ops.scale(bm, vec=(240, 300, 1), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, -20, 0), verts=bm.verts)   # world coords baked in; object stays at origin
    me = bpy.data.meshes.new('TuftField'); bm.to_mesh(me); bm.free()
    tf = bpy.data.objects.new('TuftField', me); C.objects.link(tf); tf.location = (0, 0, 0.001)
    # drop every face that touches an excluded zone (house, tunnel strip, path, road corridors) -> no tufts there
    bm = bmesh.new(); bm.from_mesh(me)
    def ok(v):
        wx, wy = v.co.x, v.co.y
        return not (-8.5 < wx < 8.5 and -6.5 < wy < 15.5) and not (6 < wx < 46 and abs(wy) < 2.6) and not (abs(wy) <= 60 and in_road(wx, wy, 13.0)) and not (abs(wx) < 9.0 and abs(wy) > 60)
    okv = {v.index: ok(v) for v in bm.verts}
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(okv[v.index] for v in f.verts)], context='FACES')
    bm.to_mesh(me); bm.free()
    vg = tf.vertex_groups.new(name='density'); vg.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
    ng = bpy.data.node_groups.new('TuftScatter', 'GeometryNodeTree')
    I = ng.interface; I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, L = ng.nodes, ng.links; gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    dp = N.new('GeometryNodeDistributePointsOnFaces'); dp.inputs['Density'].default_value = 0.9
    na = N.new('GeometryNodeInputNamedAttribute'); na.data_type = 'FLOAT'; na.inputs['Name'].default_value = 'density'
    L.new(gi.outputs['Geometry'], dp.inputs['Mesh'])
    gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.5
    L.new(na.outputs['Attribute'], gt.inputs[0]); L.new(gt.outputs[0], dp.inputs['Selection'])
    ci = N.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = bpy.data.collections['GRASS_TUFT']; ci.transform_space = 'ORIGINAL'
    ci.inputs['Separate Children'].default_value = False
    ip = N.new('GeometryNodeInstanceOnPoints'); L.new(dp.outputs['Points'], ip.inputs['Points']); L.new(ci.outputs[0], ip.inputs['Instance'])
    def sock(node, name, typ, io='inputs'):
        return next(x for x in getattr(node, io) if x.name == name and x.type == typ and x.enabled)
    rv = N.new('FunctionNodeRandomValue'); rv.data_type = 'FLOAT_VECTOR'
    sock(rv, 'Min', 'VECTOR').default_value = (0, 0, 0); sock(rv, 'Max', 'VECTOR').default_value = (0, 0, 6.28)
    L.new(sock(rv, 'Value', 'VECTOR', 'outputs'), ip.inputs['Rotation'])
    rs = N.new('FunctionNodeRandomValue'); rs.data_type = 'FLOAT'
    sock(rs, 'Min', 'VALUE').default_value = 0.6; sock(rs, 'Max', 'VALUE').default_value = 1.4
    L.new(sock(rs, 'Value', 'VALUE', 'outputs'), ip.inputs['Scale'])
    L.new(ip.outputs[0], go.inputs['Geometry'])
    md = tf.modifiers.new('GN', 'NODES'); md.node_group = ng
    # opening-shot foreground: grass on the not-yet-built trunk corridor (bed front holds at y=-76 until ~f650)
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=8, y_segments=8, size=0.5)
    bmesh.ops.scale(bm, vec=(17.0, 12.5, 1), verts=bm.verts); bmesh.ops.translate(bm, vec=(0, -67.5, 0), verts=bm.verts)
    me2 = bpy.data.meshes.new('TuftPatch'); bm.to_mesh(me2); bm.free()
    tp = bpy.data.objects.new('TuftPatch', me2); C.objects.link(tp); tp.location = (0, 0, 0.001)
    vg2 = tp.vertex_groups.new(name='density'); vg2.add(list(range(len(me2.vertices))), 1.0, 'REPLACE')
    tp.modifiers.new('GN', 'NODES').node_group = ng
    key_hide(tp, 1, False); key_hide(tp, 640, True)
    for fc in iter_fcurves(tp.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
print('DRESS_OK', len(C.objects))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
