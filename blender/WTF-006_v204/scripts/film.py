"""WTF-006 v201: "Doctors Found 30 Keys and 2 Magnets Inside One Man's Stomach".
blender -b base.blend --python film.py -- OUT.blend
base.blend = SUR-001 v201's OR set + cast (scripts/clean.py strips the SUR story). This builds: keys, magnets, the swollen belly,
the X-ray monitor images, the cross-section stage (MAIN's body cut at the midline, oesophagus, stomach, spine, the key pile settled by a
rigid-body drop), the scope + forceps, the tray payoff, acting, devices and the one camera. Timed to the client VO word timestamps
(timing/WTF-006_VO.words.json). Plan: blender/director/plans/WTF-006_PLAN.md (deviations in STATUS.md)."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from slib import *
from char import *
from props import torus, parent_to_bone
OUT = os.path.abspath(sys.argv[sys.argv.index('--') + 1])
FILM = os.path.dirname(HERE); TX = os.path.join(FILM, 'tex')
V = Vector; OB = bpy.data.objects
sc = bpy.context.scene; vl = bpy.context.view_layer
FEND = 1640; sc.frame_start, sc.frame_end = 1, FEND; sc.render.fps = 60; sc['FEND'] = FEND
TOP = sc['TOP']; SC0 = V((0, 40, 0))
C_PR = coll('PROPS'); C_DEV = coll('DEVICES'); C_ST = bpy.data.collections['SET_C']
rnd = random.Random(6)
P_IN, P_OUT = 366, 1216            # last OR frame before the stage / last stage frame
def hide_ranges(o, rr):
    show_ranges(o, rr, FEND)
    for ch in o.children_recursive:
        if ch.type in ('MESH', 'CURVE', 'LIGHT'): show_ranges(ch, rr, FEND)
def obj(name, me, c=C_PR):
    o = OB.new(name, me); c.objects.link(o); return o
def smooth(o):
    for p_ in o.data.polygons: p_.use_smooth = True

MR = OB['MAIN_ROOT']; MRIG = OB['Main_Rig']; MBODY = OB['Main_Body']
OR_ = OB['OLDER_ROOT']; ORIG = OB['Older_Rig']; OBODY = OB['Older_Body']
SR = OB['SECOND_ROOT']; SRIG = OB['Second_Rig']; SBODY = OB['Second_Body']
def T_of(tag):
    T = {}
    rig = {'M': MRIG, 'O': ORIG, 'S': SRIG}[tag]
    for s, S in (('R', 'Right'), ('L', 'Left')):
        fa = rig.pose.bones[P + S + 'ForeArm']; hb = rig.pose.bones[P + S + 'Hand']
        T[s] = (OB[f'{tag}_IKT_{s}'], OB[f'{tag}_IKP_{s}'], fa.constraints['IK'], hb.constraints['HandRot'])
    return T
IKM, IKO, IKS = T_of('M'), T_of('O'), T_of('S')
# v203 (MASTER_CHECKLIST Dec 28): MAIN's hair must read near-black -> darken the base colour, cut the grey sheen
_hm = bpy.data.materials['Main_Hair']; _N = _hm.node_tree.nodes; _L = _hm.node_tree.links; _P = _N['Principled BSDF']
_lk = [l for l in _L if l.to_node == _P and l.to_socket.name == 'Base Color'][0]; _src = _lk.from_socket
_hs = _N.new('ShaderNodeHueSaturation'); _hs.inputs['Value'].default_value = 0.30; _hs.inputs['Saturation'].default_value = 0.85
_L.new(_src, _hs.inputs['Color']); _L.new(_hs.outputs['Color'], _P.inputs['Base Color'])
_P.inputs['Specular IOR Level'].default_value = 0.10; _P.inputs['Sheen Weight'].default_value = 0.05; _P.inputs['Sheen Tint'].default_value = (0.05, 0.04, 0.03, 1)
for o in (OB['O_Mask'], OB['S_Mask']): o.hide_render = True; o.hide_viewport = True
for _n in [o.name for o in OB if o.name.startswith('Logo_')]: OB.remove(OB[_n])   # director audit: no logos on props
for _n in ('Gantry_LightRing', 'Gantry_LightRing2'):   # director final review: no rings (the scanner's glowing light rings)
    if _n in OB: OB.remove(OB[_n])
# rest heights (root at identity)
for r_ in (MR, OR_, SR): r_.matrix_world = Matrix.Identity(4)
vl.update()
def hips_z(rig): return (rig.matrix_world @ rig.pose.bones[P + 'Hips'].head).z
HZ_M = hips_z(MRIG)

# ================================================================== props: keys + magnets
brass = mat_basic('KeyBrass', '#E8B83A', 0.28, 1.0); silver = mat_basic('KeySilver', '#D9DEE4', 0.22, 1.0)
nickel = mat_basic('KeyNickel', '#B9C3CF', 0.3, 1.0); magm = mat_basic('MagnetGrey', '#4A4F57', 0.3, 0.9)
def key_mesh(name, L=0.055, bowR=0.0125, teeth=(0.3, 0.7, 0.45, 0.8, 0.5)):
    bm = bmesh.new()
    # bow: annulus
    n = 28; ro, ri = bowR, bowR * 0.32; top, bot = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        for rr, lst in ((ro, top), (ri, bot)): lst.append(bm.verts.new((math.cos(a) * rr, math.sin(a) * rr, 0)))
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((top[i], top[j], bot[j], bot[i]))
    # blade: from x = bowR*0.7 to L - bowR, height 0.0075, teeth on the top edge
    x0 = bowR * 0.75; x1 = L - bowR; h = 0.0042
    pts = [(x0, -0.0045), (x1 - 0.003, -0.0045), (x1, -0.0015)]
    nt = len(teeth)
    for k in range(nt, -1, -1):
        xa = x0 + (x1 - x0) * (k / (nt + 0.6))
        pts.append((xa + 0.0022, h + 0.0035 * (teeth[k - 1] if k > 0 else 0.6)))
        pts.append((xa, h + 0.0005))
    pts.append((x0, h + 0.0035))
    bm.faces.new([bm.verts.new((x, y, 0)) for x, y in pts])
    ext = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    for v in [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.z += 0.0022
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    bv = obj(name + '_tmp', me); bv.modifiers.new('B', 'BEVEL').width = 0.0005
    return me
KEY_MESHES = [key_mesh('KeyA'), key_mesh('KeyB', 0.050, 0.011, (0.6, 0.3, 0.8, 0.4)), key_mesh('KeyC', 0.058, 0.013, (0.4, 0.9, 0.2, 0.7, 0.6, 0.3))]
for o in [o for o in OB if o.name.endswith('_tmp')]: OB.remove(o)
KEY_MATS = [brass, silver, nickel]
def make_key(name, i, c=C_PR, scale=1.0):
    o = obj(name, KEY_MESHES[i % 3], c); o.scale = (scale,) * 3
    if not o.data.materials: o.data.materials.append(brass)
    o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = KEY_MATS[(i * 7 + i // 3) % 3]
    bv = o.modifiers.new('Bev', 'BEVEL'); bv.width = 0.0005; bv.segments = 2
    return o
def magnet_mesh(name):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.015, depth=0.008); m = bpy.context.active_object
    b = m.modifiers.new('B', 'BEVEL'); b.width = 0.0012; b.segments = 3
    smooth(m); m.data.materials.append(magm); me = m.data; me.name = name; OB.remove(m); return me
MAG_ME = magnet_mesh('Magnet')
def make_magnet(name, c=C_PR):
    o = obj(name, MAG_ME, c); b = o.modifiers.new('B', 'BEVEL'); b.width = 0.0012; b.segments = 3; b.limit_method = 'ANGLE'; return o

# ================================================================== MAIN's swollen belly: one Warp on body + tee (after the armature)
sc.frame_set(1); vl.update()
sp = MRIG.pose.bones[P + 'Spine']
belly_rest = MRIG.matrix_world @ (sp.head + (sp.tail - sp.head) * 0.3)
bodyvs = [OB[n_].matrix_world @ v.co for n_ in ('Main_Body', 'Main_Shirt') for v in OB[n_].data.vertices]
front_x = max(v.x for v in bodyvs if abs(v.z - belly_rest.z) < 0.03 and abs(v.y - belly_rest.y) < 0.05)
BF = OB.new('Belly_From', None); BT = OB.new('Belly_To', None); C_PR.objects.link(BF); C_PR.objects.link(BT)
BF.location = V((front_x - 0.03, belly_rest.y, belly_rest.z)); BT.location = BF.location + V((0.085, 0, 0.0))
for e in (BF, BT): parent_to_bone(e, MRIG, 'Spine')
WARPS = []
for nm in ('Main_Body', 'Main_Shirt'):
    o = OB[nm]; w = o.modifiers.new('Swell', 'WARP'); w.object_from = BF; w.object_to = BT; w.falloff_radius = 0.22
    w.falloff_type = 'SMOOTH'; w.use_volume_preserve = False; w.strength = 1.0; WARPS.append(w)
    ai = [i for i, m in enumerate(o.modifiers) if m.type == 'ARMATURE'][0]
    o.modifiers.move(len(o.modifiers) - 1, ai + 1)
def key_swell(f, v):
    for w in WARPS: w.strength = v; w.keyframe_insert('strength', frame=f)

# ================================================================== X-ray monitor images (stylised: teal field, white bones, glaring keys)
os.makedirs(TX, exist_ok=True)
if not os.path.exists(os.path.join(TX, 'xray_glow.png')): os.system(f'python3 {HERE}/xray.py {TX}')
def img(n): return bpy.data.images.load(os.path.join(TX, n), check_existing=True)
def screen_switch(screen_obj, keys):
    m = screen_obj.data.materials[0]; N = m.node_tree.nodes; L = m.node_tree.links; E = N['E']; MP = N['MAP']
    for n in [n for n in N if n.type == 'TEX_IMAGE' or n.name.startswith('SEL_')]: N.remove(n)
    names = []
    for f, n in keys:
        if n not in names: names.append(n)
    texs = {}
    for n in names:
        t = N.new('ShaderNodeTexImage'); t.image = img(n) if not n.startswith('@') else bpy.data.images[n[1:]]
        t.extension = 'EXTEND'; L.new(MP.outputs[0], t.inputs['Vector']); texs[n] = t
    out = texs[names[0]].outputs['Color']; sels = {}
    for n in names[1:]:
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.name = 'SEL_' + n
        L.new(out, mx.inputs[6]); L.new(texs[n].outputs['Color'], mx.inputs[7]); out = mx.outputs[2]; sels[n] = mx
    L.new(out, E.inputs['Color'])
    for f, n in keys:
        idx = names.index(n)
        for j, nn in enumerate(names[1:], start=1):
            sels[nn].inputs['Factor'].default_value = 1.0 if j == idx else 0.0
            sels[nn].inputs['Factor'].keyframe_insert('default_value', frame=f)
    if m.node_tree.animation_data and m.node_tree.animation_data.action:
        for fc in iter_fcurves(m.node_tree.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
for nm in ('portal_in', 'portal_out'):
    if nm in bpy.data.images: bpy.data.images.remove(bpy.data.images[nm])
    im_ = bpy.data.images.new(nm, 64, 64, float_buffer=True); im_.generated_color = (0.3, 0.6, 0.8, 1)
BOOM_S = OB['BoomMon_Screen']; VIT_S = OB['VitalsMon_Screen']
screen_switch(BOOM_S, [(1, 'xray_empty.png'), (150, 'xray_keys.png'), (296, 'xray_glow.png'),
                       (336, '@portal_in'), (400, 'scope_view.png'), (P_OUT + 1, '@portal_out'), (1290, 'xray_empty.png')])
screen_switch(VIT_S, [(1, 'scope_view.png')])
# the X-ray outline glow fades in/out over ~0.3 s (linear), not a hard switch
_sel = BOOM_S.data.materials[0].node_tree.nodes['SEL_xray_glow.png'].inputs['Factor']
_fc = [fc for fc in iter_fcurves(BOOM_S.data.materials[0].node_tree.animation_data.action) if 'SEL_xray_glow.png' in fc.data_path][0]
for _k in _fc.keyframe_points:
    if int(round(_k.co.x)) == 296: _k.interpolation = 'LINEAR'
_selk = BOOM_S.data.materials[0].node_tree.nodes['SEL_xray_keys.png'].inputs['Factor']
_selk.default_value = 1.0; _selk.keyframe_insert('default_value', frame=296)     # keys stay under the glow fade
_sel.default_value = 0.0; _sel.keyframe_insert('default_value', frame=296)
_sel.default_value = 1.0; _sel.keyframe_insert('default_value', frame=314)
_sel.default_value = 1.0; _sel.keyframe_insert('default_value', frame=335)
for _k in _fc.keyframe_points:
    _k.interpolation = 'LINEAR' if int(round(_k.co.x)) in (296,) else 'CONSTANT'

exec(open(os.path.join(HERE, 'stage.py')).read())
exec(open(os.path.join(HERE, 'perf.py')).read())
exec(open(os.path.join(HERE, 'devices.py')).read())
exec(open(os.path.join(HERE, 'camera.py')).read())
