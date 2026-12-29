"""MimePolice v201 stage 2: the film.
blender -b set.blend --python film.py -- ASSETS_DIR RIGS.json OUT.blend
RIGS.json maps role -> rig .blend (collection 'Main' or the cast_nl collection name). Missing roles fall back to the MAIN
rig with a costume (placeholder; listed in the console as PLACEHOLDER so it is never shipped by accident).
Chain: film.py (setup, actors, costumes, props) -> shots.py (performance) -> devices.py (devices, grade) -> camera.py."""
import bpy, bmesh, sys, os, math, random, json
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hlib import *
import actors as AC
import mime_look, hairfix

A_ = sys.argv[sys.argv.index('--') + 1:]
AS, RIGS, OUT = os.path.abspath(A_[0]), json.load(open(A_[1])), os.path.abspath(A_[2])
TEX = os.path.join(os.path.dirname(HERE), 'tex'); GLB = os.path.join(AS, 'glb')
FEND = 2700
V = Vector
rnd = random.Random(3131)
sc = bpy.context.scene; vl = bpy.context.view_layer; OB = bpy.data.objects
sc.frame_start, sc.frame_end = 1, FEND
vl.layer_collection.children['LIB'].exclude = False
C_CH = coll('CHAR'); C_FX = coll('FX'); C_DEV = coll('DEVICES'); C_CARS = bpy.data.collections['CARS']; C_PROPS = bpy.data.collections['PROPS']
C_LIB = bpy.data.collections['LIB']
SH = {1: (1, 119), 2: (120, 246), 3: (247, 373), 4: (374, 692), 5: (693, 918), 6: (919, 1092), 7: (1093, 1195),
      8: (1196, 1380), 9: (1381, 1561), 10: (1562, 1681), 11: (1682, 2015), 12: (2016, 2376), 13: (2377, FEND)}
PARK = (300.0, 300.0)

def img_mat(name, path, alpha=False, emit=0.0, rough=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True)
    L.new(t.outputs['Color'], P.inputs['Base Color']); P.inputs['Roughness'].default_value = rough
    if alpha: L.new(t.outputs['Alpha'], P.inputs['Alpha'])
    if emit:
        L.new(t.outputs['Color'], P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = emit
    return m

def plane(name, w, h, mat, c=C_PROPS, thick=0.0):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    for v in bm.verts: v.co.x *= w; v.co.y *= h
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.uv_layers.new(); uv = me.uv_layers.active.data
    for p in me.polygons:
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co; uv[li].uv = (co.x / w + 0.5, co.y / h + 0.5)
    me.materials.append(mat); o = OB.new(name, me); c.objects.link(o)
    if thick:
        s_ = o.modifiers.new('Sol', 'SOLIDIFY'); s_.thickness = thick
    return o

# ================================================================== actors
def rig_for(role):
    p = RIGS.get(role)
    if p and os.path.exists(p): return p, RIGS.get(role + '_coll', 'Main'), True
    print('PLACEHOLDER', role, '-> MAIN rig copy with costume')
    return RIGS['MAIN'], 'Main', False

def tint_mat(m, hexc, strength=1.0, val=1.0):
    """recolour a cast texture: luminance x colour (folds and shading kept)."""
    if m is None or not m.use_nodes: return
    N = m.node_tree.nodes; L = m.node_tree.links; P = N.get('Principled BSDF')
    if P is None: return
    tex = N.get('TEX_color') or next((n for n in N if n.type == 'TEX_IMAGE'), None)
    if tex is None: return
    bw = N.new('ShaderNodeRGBToBW'); L.new(tex.outputs['Color'], bw.inputs[0])
    mr = N.new('ShaderNodeMapRange'); L.new(bw.outputs[0], mr.inputs['Value']); mr.inputs['From Min'].default_value = 0.05
    mr.inputs['From Max'].default_value = 0.85; mr.inputs['To Min'].default_value = 0.35 * val; mr.inputs['To Max'].default_value = 1.15 * val
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    mx.inputs[6].default_value = (*srgb(hexc), 1); L.new(mr.outputs['Result'], mx.inputs[7])
    mix2 = N.new('ShaderNodeMix'); mix2.data_type = 'RGBA'; mix2.inputs['Factor'].default_value = strength
    L.new(tex.outputs['Color'], mix2.inputs[6]); L.new(mx.outputs[2], mix2.inputs[7]); L.new(mix2.outputs[2], P.inputs['Base Color'])

def mats_like(actor, word):
    out = []
    for o in actor.meshes:
        if word.lower() in o.name.lower():
            out += [m for m in o.data.materials if m]
    return out

def place_on_head(actor, obj, width, lift=0.0, tilt=(0, 0, 0), fwd=0.0):
    """scale obj (origin bottom centre, crown up) to `width`, sit it on the actor's hair top, Child Of the head bone."""
    hair = next((o for o in actor.meshes if 'hair' in o.name.lower()), actor.bodym)
    rig = actor.rig; inv = rig.matrix_world.inverted() @ hair.matrix_world
    hp = [inv @ v.co for v in hair.data.vertices]
    top = max(p.z for p in hp)
    sl = [p for p in hp if p.z > top - 0.06]
    cx = sum(p.x for p in sl) / len(sl); cy = sum(p.y for p in sl) / len(sl)
    vs = [v.co for v in obj.data.vertices]; w0 = max(max(v.x for v in vs) - min(v.x for v in vs), max(v.y for v in vs) - min(v.y for v in vs))
    s_ = width / w0; obj.data.transform(Matrix.Scale(s_, 4))
    obj.parent = rig; obj.parent_type = 'BONE'; obj.parent_bone = AC.P + 'Head'
    vl.update()
    obj.matrix_world = rig.matrix_world @ Matrix.Translation((cx + fwd, cy, top - 0.07 + lift)) @ Euler([math.radians(a) for a in tilt], 'XYZ').to_matrix().to_4x4()

def bake_glb(fname, name, c=C_LIB):
    before = set(OB); bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, fname))
    new = [o for o in OB if o not in before]; vl.update()
    ms = [o for o in new if o.type == 'MESH']
    for o in ms:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    for o in [o for o in new if o.type != 'MESH']: OB.remove(o, do_unlink=True)
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms: link_to(o, c); o.select_set(True)
    vl.objects.active = ms[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(ms) > 1: bpy.ops.object.join()
    o = vl.objects.active; o.name = name
    vs = [v.co for v in o.data.vertices]
    mn = V([min(v[i] for v in vs) for i in range(3)]); mx = V([max(v[i] for v in vs) for i in range(3)])
    o.data.transform(Matrix.Translation(-V(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z)))); o.location = (0, 0, 0)
    return o, mx - mn

ACT = {}
# MAIN = the mime
MAIN = AC.Actor('MAIN', RIGS['MAIN'], C_CH)
for o in MAIN.meshes:      # hairfix/mime_look expect the Main_ prefix
    pass
def main_prefix_swap(a, to_main=True):
    for o in a.meshes:
        o.name = ('Main_' + o.name[len(a.key) + 1:]) if to_main else (a.key + '_' + o.name[len('Main_'):])
        for m in o.data.materials:
            if m: m.name = ('Main_' + m.name[len(a.key) + 1:]) if to_main else (a.key + '_' + m.name[len('Main_'):])
main_prefix_swap(MAIN, True); hairfix.apply(); mime_look.apply(MAIN.rig)
BERET = mime_look.add_beret(MAIN.rig, None, MAIN.coll)
main_prefix_swap(MAIN, False)
ACT['MAIN'] = MAIN

COSTUME = {   # placeholder / overlay costume per role (texture recolours only)
    'SECOND': {'Shirt': '#1E2F55', 'Trousers': '#1B2233', 'Footwear': '#15161A'},
    'OLDER': {'Shirt': '#2F3542', 'Trousers': '#2A2D36'},
    'YOUNG': {'Shirt': '#EFE6D0', 'Trousers': '#B8322E'},
    'WOMAN': {'Shirt': '#C8343A', 'Trousers': '#EDE3CC'},
    'EX1': {'Shirt': '#2E8B57', 'Trousers': '#3B3B44'},
    'EX2': {'Shirt': '#E08A2E', 'Trousers': '#2D3A5A'},
}
for role in ('SECOND', 'OLDER', 'YOUNG', 'WOMAN', 'EX1', 'EX2'):
    src_role = {'EX1': 'YOUNG', 'EX2': 'SECOND'}.get(role, role)
    path, cname, real = rig_for(src_role)
    a = AC.Actor(role, path, C_CH, src_coll=cname); a.real = real
    if not real or role.startswith('EX') or role in ('SECOND', 'OLDER'):
        for part, hexc in COSTUME[role].items():
            for m in mats_like(a, part): tint_mat(m, hexc, 1.0)
    ACT[role] = a
SECOND, OLDER, YOUNG, WOMAN, EX1, EX2 = (ACT[k] for k in ('SECOND', 'OLDER', 'YOUNG', 'WOMAN', 'EX1', 'EX2'))
# OLDER skin reads orange under the warm key: pull the skin texture saturation down a little
for o in [o for a_ in (OLDER, SECOND, YOUNG) if getattr(a_, 'real', False) for o in a_.meshes]:
    for m in o.data.materials:
        if m and 'Skin' in m.name and m.use_nodes:
            N = m.node_tree.nodes; L = m.node_tree.links; P = N.get('Principled BSDF'); t = N.get('TEX_color')
            if P and t and P.inputs['Base Color'].links:
                src = P.inputs['Base Color'].links[0].from_socket
                hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 0.78; hs.inputs['Value'].default_value = 1.04
                L.new(src, hs.inputs['Color']); L.new(hs.outputs['Color'], P.inputs['Base Color'])

# police cap for SECOND (and the library cap for the rain)
LIB_CAP, cap_dim = bake_glb('policehat.glb', 'Lib_Cap')
cap_hero = OB.new('CopCap', LIB_CAP.data.copy()); C_CH.objects.link(cap_hero)
place_on_head(SECOND, cap_hero, 0.27, lift=-0.035, tilt=(0, -4, 0))
# mayor: sash (red-yellow-blue band across the chest) as a thin curved strip parented to Spine2
M_SASH = bpy.data.materials.new('Sash'); M_SASH.use_nodes = True
_n = M_SASH.node_tree.nodes; _l = M_SASH.node_tree.links
_tc = _n.new('ShaderNodeTexCoord'); _sep = _n.new('ShaderNodeSeparateXYZ'); _l.new(_tc.outputs['UV'], _sep.inputs[0])
_cr = _n.new('ShaderNodeValToRGB'); _cr.color_ramp.interpolation = 'CONSTANT'
_cr.color_ramp.elements[0].color = (*srgb('#F2C21B'), 1); _cr.color_ramp.elements[1].position = 0.5; _cr.color_ramp.elements[1].color = (*srgb('#1F4FA8'), 1)
_e3 = _cr.color_ramp.elements.new(0.75); _e3.color = (*srgb('#C8262E'), 1)
_l.new(_sep.outputs['Y'], _cr.inputs['Fac']); _l.new(_cr.outputs['Color'], _n['Principled BSDF'].inputs['Base Color'])
_n['Principled BSDF'].inputs['Sheen Weight'].default_value = 0.5

# ================================================================== cars
LIB_TAXI = OB['Lib_Taxi']; W_ = {k: OB['Lib_TaxiWheel_' + k] for k in ('FL', 'FR', 'RL', 'RR')}
TAXI = OB.new('Taxi', LIB_TAXI.data); C_CARS.objects.link(TAXI)
# steering wheel up 5 cm (its rim sat on the seated driver's lap): the wheel island = faces linked to the face above (0.6, 0.32, 0.5)
import bmesh as _bm
from mathutils.bvhtree import BVHTree as _BVH
_b = _bm.new(); _b.from_mesh(LIB_TAXI.data); _b.faces.ensure_lookup_table()
_seed = [f for f in _b.faces if 0.51 <= f.calc_center_median().x <= 0.68 and 0.17 <= f.calc_center_median().y <= 0.47 and 0.84 <= f.calc_center_median().z <= 0.92]
print('WHEEL_SEED', len(_seed))
_done = set(); _move = set()
for _sf in _seed:
    if _sf.index in _done: continue
    _seen = set(); _st = [_sf]
    while _st:
        _f = _st.pop()
        if _f.index in _seen: continue
        _seen.add(_f.index)
        for _e in _f.edges:
            for _g in _e.link_faces:
                if _g.index not in _seen: _st.append(_g)
    _done |= _seen
    _vs = {v for k in _seen for v in _b.faces[k].verts}
    _x = [v.co.x for v in _vs]; _z = [v.co.z for v in _vs]
    _ok = len(_seen) < 2000 and min(_x) > 0.40 and max(_x) < 0.80 and min(_z) > 0.78 and max(_z) < 1.20
    print('WHEEL_ISL', len(_seen), round(min(_x), 2), round(max(_x), 2), round(min(_z), 2), round(max(_z), 2), _ok)
    if _ok: _move |= _vs
for v in _move: v.co.z += 0.05
_b.to_mesh(LIB_TAXI.data); print('WHEEL_RAISED verts', len(_move))
_b.free()
TAXI_W = {}
for k, w in W_.items():
    o = OB.new('TaxiWheel_' + k, w.data); C_CARS.objects.link(o); o.parent = TAXI; o.location = w.location; TAXI_W[k] = o
    o.rotation_mode = 'XYZ'
# decal on the driver door (+Y side), checker stripe along both sides, roof TAXI sign
M_DECAL = img_mat('DecalCab', os.path.join(TEX, 'decal_cab.png'), alpha=True, rough=0.3)   # v205: fictional cab company (no in-scene logo)
dec = plane('TaxiDecal', 0.78, 0.20, M_DECAL, c=C_CARS); dec.parent = TAXI
dec.location = (0.42, 0.905, 0.72); dec.rotation_euler = (math.radians(90), 0, math.radians(180))
M_CHK = img_mat('Checker', os.path.join(TEX, 'checker.png'), rough=0.35)
for sgn in (1, -1):
    ck_ = plane(f'TaxiChecker{sgn}', 3.0, 0.09, M_CHK, c=C_CARS); ck_.parent = TAXI
    ck_.location = (-0.2, sgn * 0.915, 0.98); ck_.rotation_euler = (math.radians(90), 0, 0 if sgn < 0 else math.radians(180))
# yellow paint for the taxi body
for m in LIB_TAXI.data.materials:
    if m and 'bodycolour' in m.name.lower():
        p = m.node_tree.nodes.get('Principled BSDF')
        if p:
            for l in list(p.inputs['Base Color'].links): m.node_tree.links.remove(l)
            p.inputs['Base Color'].default_value = (*srgb('#F5B800'), 1); p.inputs['Coat Weight'].default_value = 0.8; p.inputs['Roughness'].default_value = 0.25
# v205 PHYSICAL LOGIC: the braking car in S10 needs a visible, properly seated driver. The beetle's cabin is too small
# for any adult body (seat-back to firewall 0.6 m), so the car is a second copy of the sedan body (proven cabin, the
# driver pose there has 0 seat crossings), repainted blue, without the taxi checker/decal.
_d2 = LIB_TAXI.data.copy(); _d2.name = 'Car2Mesh'
for _i, _m in enumerate(_d2.materials):
    if _m and 'bodycolour' in _m.name.lower():
        _mb = _m.copy(); _mb.name = 'Car2Blue'; _p = _mb.node_tree.nodes.get('Principled BSDF')
        _p.inputs['Base Color'].default_value = (*srgb('#2F6DB5'), 1); _d2.materials[_i] = _mb
BEETLE = OB.new('Beetle', _d2); C_CARS.objects.link(BEETLE)
BEETLE_W = {}
for k, w in W_.items():
    o = OB.new('Car2Wheel_' + k, w.data); C_CARS.objects.link(o); o.parent = BEETLE; o.location = w.location; BEETLE_W[k] = o
    o.rotation_mode = 'XYZ'
BMW = OB.new('BMWParked', OB['Lib_BMW'].data); C_CARS.objects.link(BMW)
BMW.location = (-17.5, -3.05, 0.0); BMW.rotation_euler = (0, 0, 0)          # parked at the south kerb (the S4 second bribe)
BEETLE_LEN = 4.0
# beetle forward axis: imported along y -> make it face -X (it drives -X in the +Y lane)
BEETLE_ROT = 0.0                  # v205: sedan body, forward +X local -> yaw 180 drives -X

def car_keys(o, keys, wheels=None, radius=0.33):
    """keys: (frame, x, y, yaw_deg, interp) ; wheels spin from the travelled distance."""
    prev = None; dist = 0.0
    for f, x, y, yaw, it in keys:
        o.location = (x, y, 0.0); o.rotation_euler = (0, 0, math.radians(yaw))
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    for fc in iter_fcurves(o.animation_data.action):
        for k in fc.keyframe_points:
            it = next((kk[4] for kk in keys if kk[0] == int(round(k.co.x))), 'BEZIER')
            k.interpolation = it
    if wheels:
        sc.frame_set(keys[0][0]); last = o.location.copy(); ang = 0.0
        for f in range(keys[0][0], keys[-1][0] + 1, 2):
            sc.frame_set(f); p = o.location.copy(); ang += (p - last).length / radius; last = p
            for w in wheels.values():
                w.rotation_euler = (0, ang, 0); w.keyframe_insert('rotation_euler', frame=f)
        for w in wheels.values(): set_interp(w, 'LINEAR')

# ================================================================== props
M_NOTE = img_mat('Banknote', os.path.join(TEX, 'banknote.png'), rough=0.55)
def note_obj(name):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=8, y_segments=2, size=0.5)
    for v in bm.verts: v.co.x *= 0.156; v.co.y *= 0.070; v.co.z = 0.004 * math.sin(v.co.x * 40)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.uv_layers.new(); uv = me.uv_layers.active.data
    for p in me.polygons:
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co; uv[li].uv = (co.x / 0.156 + 0.5, co.y / 0.070 + 0.5)
    me.materials.append(M_NOTE); o = OB.new(name, me); C_PROPS.objects.link(o)
    s_ = o.modifiers.new('Sol', 'SOLIDIFY'); s_.thickness = 0.0006
    return o
NOTE = note_obj('Note')
NOTE2 = [note_obj(f'NoteFan{i}') for i in range(3)]
M_PAD = img_mat('TicketPad', os.path.join(TEX, 'ticketpad.png'), rough=0.6)
def pad_obj(name):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(0.10, 0.14, 0.018), verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.uv_layers.new(); uv = me.uv_layers.active.data
    for p in me.polygons:
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co; uv[li].uv = (co.x / 0.10 + 0.5, co.y / 0.14 + 0.5)
    me.materials.append(M_PAD); o = OB.new(name, me); C_PROPS.objects.link(o); bevel_all(o, 0.002, 1); return o
PAD_BELT = pad_obj('PadBelt'); PAD_BONNET = pad_obj('PadBonnet'); PAD_PILE = pad_obj('PadPile')
# belt pad: Child Of SECOND's hips, on his right hip, cover out
PAD_BELT.parent = SECOND.rig; PAD_BELT.parent_type = 'BONE'; PAD_BELT.parent_bone = AC.P + 'Hips'; vl.update()
PAD_BELT['local_hint'] = 'hip'
# bonnet pad on the parked BMW (S4c), a note tucked into its cover
PAD_BONNET.location = (-12.7, -3.0, 0.0); PAD_BONNET.rotation_euler = (0, 0, math.radians(20))
NOTE_TUCK = note_obj('NoteTuck')
# cards + crate (S12)
M_CARD = img_mat('CardThumbsDown', os.path.join(TEX, 'card_thumbsdown.png'), rough=0.45)
M_STICK = mat_basic('CardStick', '#C9A26B', 0.6)
def card_obj(name):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(0.26, 0.006, 0.26), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, 0.30 + 0.13), verts=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.uv_layers.new(); uv = me.uv_layers.active.data
    for p in me.polygons:
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            u = co.x / 0.26 + 0.5; v_ = (co.z - 0.30) / 0.26
            uv[li].uv = ((1 - u) if p.normal.y > 0 else u, v_)
    me.materials.append(M_CARD)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.011, radius2=0.011, depth=0.34)
    bmesh.ops.translate(bm, vec=(0, 0, 0.17), verts=bm.verts)
    me2 = bpy.data.meshes.new(name + 'S'); bm.to_mesh(me2); bm.free(); me2.materials.append(M_STICK)
    o = OB.new(name, me); C_PROPS.objects.link(o)
    s = OB.new(name + '_Stick', me2); C_PROPS.objects.link(s); s.parent = o
    bevel_all(o, 0.003, 1)
    return o
CARDS = [card_obj(f'Card{i}') for i in range(10)]
CRATE = OB.new('CardCrate', OB['Lib_Crate'].data.copy()); C_PROPS.objects.link(CRATE)
_bm = bmesh.new(); _bm.from_mesh(CRATE.data); _zt = max(v.co.z for v in _bm.verts)
bmesh.ops.delete(_bm, geom=[f for f in _bm.faces if f.calc_center_median().z > _zt - 0.035], context='FACES'); _bm.to_mesh(CRATE.data); _bm.free()
TABLE = OB.new('MayorTable', OB['Lib_PCrate'].data); C_PROPS.objects.link(TABLE)      # two stacked plastic crates as a stand
TABLE2 = OB.new('MayorTable2', OB['Lib_PCrate'].data); C_PROPS.objects.link(TABLE2)
_pv = [v.co for v in OB['Lib_PCrate'].data.vertices]; PCH = max(v.z for v in _pv) - min(v.z for v in _pv)
print('PCRATE height', PCH)
def dims_of(o):
    vs = [v.co for v in o.data.vertices]; return V([max(v[i] for v in vs) - min(v[i] for v in vs) for i in range(3)])
print('CRATE', dims_of(CRATE), 'TABLE', dims_of(TABLE), 'CAP', cap_dim)

exec(open(os.path.join(HERE, 'shots.py')).read())
