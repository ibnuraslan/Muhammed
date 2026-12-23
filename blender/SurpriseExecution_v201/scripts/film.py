"""SurpriseExecution v201 (C24) stage 2: the film.
blender -b set.blend --python film.py -- MAIN_RIG.blend JUDGE.blend GUARD_RIG.blend ASSETS_DIR OUT.blend
Characters (MAIN prisoner, OLDER judge, SECOND x2 guards), wardrobe, lights, the calendar devices (cards, shatter, burns,
embers, moon bands, lime/red/cyan devices, re-form, SURPRISE stamp), then perf.py (performance) and cam.py (camera, compositor,
grade, render settings, save). Frames are VO frames at 60 fps (1 + round(sec*60))."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hlib import *
import char as CH

A = sys.argv[sys.argv.index('--') + 1:]
MAIN_RIG, JUDGE_B, GUARD_B, AS, OUT = [os.path.abspath(x) for x in A[:5]]
FEND = 3270
rnd = random.Random(24)
sc = bpy.context.scene; vl = bpy.context.view_layer
sc.frame_start, sc.frame_end = 1, FEND
sc.render.engine = 'CYCLES'; vl.use_pass_object_index = True
OB = bpy.data.objects
V = Vector
C_CH = coll('CHAR'); C_FX = coll('FX'); C_DEV = coll('DEVICES'); C_LT = coll('LIGHTS')
CAL_C = V(sc['CAL_C']); COT_C = V(sc['COT_C']); MAT_TOP = sc['MAT_TOP']; BENCH_TOP = sc['BENCH_TOP']
FONT = bpy.data.fonts.load(os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf'))
LIME, PINK, CYAN, RED, ORANGE, NAVY = '#B6FF3A', '#FF5FB0', '#38E8F0', '#FF3A3A', '#FF8A2A', '#2B3F9E'

# ================================================================== characters
def append_coll(path, cname, newname):
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == cname]
    c = dst.collections[0]; c.name = newname; C_CH.children.link(c)
    return c

class Actor:
    def __init__(self, name, rig, body, root, extra=()):
        self.name, self.rig, self.body, self.root = name, rig, body, root
        self.meshes = [o for o in root.children_recursive if o.type == 'MESH']
        self.IK = CH.add_ik(rig, C_CH)
        for s_ in ('R', 'L'): self.IK[s_][2].pole_angle = 0.0
        self.RK = []          # root keys (f, loc, rot_deg, interp)
        self.BP = {}; self.LG = {}; self.FACE = []

# MAIN: the C27 Grafter rig (hair/skin fix), prison-orange tee + trousers
GROOT, RIGO, BODY = CH.append_grafter(MAIN_RIG, C_CH)
MAIN = Actor('MAIN', RIGO, BODY, GROOT)
m = bpy.data.materials['Main_Shirt']
for n in m.node_tree.nodes:
    if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap'):
        n.inputs['Shirt Colour'].default_value = (*srgb('#E5641C'), 1)
mt = bpy.data.materials['Main_Trousers']; Nt = mt.node_tree.nodes; Lt = mt.node_tree.links
Pt = [n for n in Nt if n.type == 'BSDF_PRINCIPLED'][0]
mx_ = Nt.new('ShaderNodeMix'); mx_.data_type = 'RGBA'; mx_.blend_type = 'MULTIPLY'; mx_.inputs['Factor'].default_value = 1.0
Lt.new(Nt['TEX_color'].outputs['Color'], mx_.inputs[6]); mx_.inputs[7].default_value = (*srgb('#F07A2C'), 1)
Lt.new(mx_.outputs[2], Pt.inputs['Base Color'])

# MAIN skin: albedo x0.6 (measured face V 0.78-0.89 on the preview vs NL-K target 0.55-0.70; F9 'waxy/bleached')
ms_ = bpy.data.materials['Main_Skin']; Ns_ = ms_.node_tree.nodes; Ls_ = ms_.node_tree.links
Ps_ = [n for n in Ns_ if n.type == 'BSDF_PRINCIPLED'][0]
src_ = Ps_.inputs['Base Color'].links[0].from_socket
mk_ = Ns_.new('ShaderNodeMix'); mk_.data_type = 'RGBA'; mk_.blend_type = 'MULTIPLY'; mk_.inputs['Factor'].default_value = 1.0
Ls_.new(src_, mk_.inputs[6]); mk_.inputs[7].default_value = (0.64, 0.58, 0.54, 1.0); Ls_.new(mk_.outputs[2], Ps_.inputs['Base Color'])
# JUDGE (OLDER, rigged here: black cap + robe)
JC = append_coll(JUDGE_B, 'Judge', 'JudgeC')
JRIG = [o for o in JC.objects if o.type == 'ARMATURE'][0]; JBODY = OB['Judge_Body']
JROOT = OB.new('Judge_ROOT', None); C_CH.objects.link(JROOT); JRIG.parent = JROOT
JUDGE = Actor('JUDGE', JRIG, JBODY, JROOT)

# GUARDS (SECOND x2): hoodie recoloured to navy / slate uniform
def guard(tag, hexc):
    c = append_coll(GUARD_B, 'Guard', 'Guard' + tag)
    rig = [o for o in c.objects if o.type == 'ARMATURE'][0]; body = [o for o in c.objects if o.type == 'MESH'][0]
    rig.name = 'Guard%s_Rig' % tag; body.name = 'Guard%s_Body' % tag
    root = OB.new('Guard%s_ROOT' % tag, None); C_CH.objects.link(root); rig.parent = root
    mat = body.data.materials[0].copy(); mat.name = 'Guard%s_Mat' % tag; body.data.materials[0] = mat
    N = mat.node_tree.nodes; L = mat.node_tree.links; P = [n for n in N if n.type == 'BSDF_PRINCIPLED'][0]
    src = P.inputs['Base Color'].links[0].from_socket
    sh = N.new('ShaderNodeSeparateColor'); sh.mode = 'HSV'; L.new(src, sh.inputs[0])
    # mask: saturated red hues (the hoodie), not skin (skin hue ~0.05, lower saturation)
    h1 = N.new('ShaderNodeMath'); h1.operation = 'LESS_THAN'; h1.inputs[1].default_value = 0.025; L.new(sh.outputs[0], h1.inputs[0])
    h2 = N.new('ShaderNodeMath'); h2.operation = 'GREATER_THAN'; h2.inputs[1].default_value = 0.94; L.new(sh.outputs[0], h2.inputs[0])
    hh = N.new('ShaderNodeMath'); hh.operation = 'MAXIMUM'; L.new(h1.outputs[0], hh.inputs[0]); L.new(h2.outputs[0], hh.inputs[1])
    ss = N.new('ShaderNodeMapRange'); L.new(sh.outputs[1], ss.inputs['Value']); ss.inputs['From Min'].default_value = 0.6; ss.inputs['From Max'].default_value = 0.72
    mk0 = N.new('ShaderNodeMath'); mk0.operation = 'MULTIPLY'; L.new(hh.outputs[0], mk0.inputs[0]); L.new(ss.outputs['Result'], mk0.inputs[1])
    tcz = N.new('ShaderNodeTexCoord'); sxz = N.new('ShaderNodeSeparateXYZ'); L.new(tcz.outputs['Object'], sxz.inputs[0])
    lowz = N.new('ShaderNodeMath'); lowz.operation = 'LESS_THAN'; lowz.inputs[1].default_value = 1.50; L.new(sxz.outputs['Z'], lowz.inputs[0])
    back = N.new('ShaderNodeMath'); back.operation = 'LESS_THAN'; back.inputs[1].default_value = -0.02; L.new(sxz.outputs['X'], back.inputs[0])
    zone = N.new('ShaderNodeMath'); zone.operation = 'MAXIMUM'; L.new(lowz.outputs[0], zone.inputs[0]); L.new(back.outputs[0], zone.inputs[1])
    mk = N.new('ShaderNodeMath'); mk.operation = 'MULTIPLY'; L.new(mk0.outputs[0], mk.inputs[0]); L.new(zone.outputs[0], mk.inputs[1])
    # navy: keep the fabric's value detail
    vv = N.new('ShaderNodeMapRange'); L.new(sh.outputs[2], vv.inputs['Value']); vv.inputs['To Min'].default_value = 0.35; vv.inputs['To Max'].default_value = 1.6
    col = N.new('ShaderNodeMix'); col.data_type = 'RGBA'; col.blend_type = 'MULTIPLY'; col.inputs['Factor'].default_value = 1.0
    col.inputs[6].default_value = (*srgb(hexc), 1); L.new(vv.outputs['Result'], col.inputs[7])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mk.outputs[0], mx.inputs['Factor']); L.new(src, mx.inputs[6]); L.new(col.outputs[2], mx.inputs[7])
    L.new(mx.outputs[2], P.inputs['Base Color'])
    # brass badge on the chest (rigid, on the Spine2 bone)
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.028, depth=0.006)
    bd = bpy.context.object; bd.name = 'Guard%s_Badge' % tag; link_to(bd, c)
    bd.data.materials.append(bpy.data.materials.get('Brass') or mat_basic('Brass', '#C99A3E', 0.25, 1.0))
    a = Actor('GUARD' + tag, rig, body, root)
    a.badge = bd
    return a
GA = guard('A', '#1E2A44'); GB = guard('B', '#2E3B4E')
ACTORS = [MAIN, JUDGE, GA, GB]
for a in ACTORS:
    for o in a.meshes: o.pass_index = 0

# ================================================================== world + lights
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (*srgb('#9CC9D4'), 1); bg.inputs['Strength'].default_value = 0.12
def area(name, loc, tgt, size, energy, col='#FFFFFF', shape='SQUARE', sy=None):
    l = OB.new(name, bpy.data.lights.new(name, 'AREA')); C_LT.objects.link(l); l.data.size = size; l.data.energy = energy
    l.data.color = srgb(col); l.location = loc; l.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    if sy: l.data.shape = 'RECTANGLE'; l.data.size_y = sy
    return l
def point(name, loc, energy, col='#FFFFFF', r=0.05):
    l = OB.new(name, bpy.data.lights.new(name, 'POINT')); C_LT.objects.link(l); l.location = loc; l.data.energy = energy
    l.data.color = srgb(col); l.data.shadow_soft_size = r; return l
# courtroom: three windows (warm daylight from the left), cool ceiling fill, warm bench practical
for y in (0.5, 3.5, 6.5):
    area('C_WinLight', (-4.7, y, 2.4), (0, y + 1.0, 1.0), 1.4, 420, '#FFE9CF', 'RECTANGLE', 2.0)
area('C_Fill', (1.5, 3.0, 4.0), (0, 4.0, 0.8), 4.0, 230, '#DCEBFF')
area('C_JudgeKey', (-1.6, 5.0, 2.6), (0, 7.4, 1.6), 1.2, 260, '#FFE2C4')
area('C_DefKey', (-1.4, 3.6, 2.2), (0, 1.6, 1.1), 1.0, 120, '#FFE2C4')
area('C_DefRim', (1.6, 0.2, 2.0), (0, 1.6, 1.2), 0.8, 120, '#BFE4FF')
# cell: window sun (cool before Wednesday, warm Wednesday morning), ceiling fill, warm front key, soft corridor spill
sun = OB.new('CellSun', bpy.data.lights.new('CellSun', 'SUN')); C_LT.objects.link(sun)
sun.data.angle = math.radians(1.5)
sdir = V((1.4, 1.96, -0.55)).normalized(); sun.rotation_euler = (-sdir).to_track_quat('Z', 'Y').to_euler()
for f, e, col in ((1, 3.0, '#DDEBFF'), (2272, 3.0, '#DDEBFF'), (2330, 7.5, '#FFC98A'), (FEND, 7.5, '#FFC98A')):
    sun.data.energy = e; sun.data.color = srgb(col); sun.data.keyframe_insert('energy', frame=f); sun.data.keyframe_insert('color', frame=f)
area('Cell_Ceil', (30.0, 2.0, 2.92), (30.0, 2.0, 0.0), 1.6, 120, '#EAF4FF')
CELL_KEY = area('Cell_Key', (30.9, 1.1, 2.3), (29.9, 3.0, 1.2), 1.1, 230, '#FFE4C8')
area('Cell_KeyL', (28.9, 1.2, 2.2), (30.0, 3.0, 1.0), 0.9, 120, '#FFE9D6')
for f, e in ((1, 230), (2272, 230), (2330, 150), (FEND, 150)):
    CELL_KEY.data.energy = e; CELL_KEY.data.keyframe_insert('energy', frame=f)
BOARD_KEY = area('Cell_BoardKey', (30.35, 3.55, 2.35), (29.85, 2.55, 1.62), 1.0, 0, '#FFE6CC')     # faces him while he faces the board
BOARD_FILL = area('Cell_BoardFill', (29.2, 3.5, 1.4), (29.85, 2.55, 1.6), 0.8, 0, '#DDF6FF')
for f, e, e2 in ((1, 0, 0), (944, 0, 0), (946, 130, 55), (2022, 130, 55), (2023, 0, 0)):
    BOARD_KEY.data.energy = e; BOARD_KEY.data.keyframe_insert('energy', frame=f)
    BOARD_FILL.data.energy = e2; BOARD_FILL.data.keyframe_insert('energy', frame=f)
for l_ in (BOARD_KEY, BOARD_FILL):
    for fc in iter_fcurves(l_.data.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
area('Cor_Spill', (30.0, -1.3, 2.9), (30.0, -1.3, 0.0), 2.0, 80, '#F2F7FF')
for x in (19.5, 24.5, 30.0, 35.5, 40.5):
    area('Cor_Strip', (x, -1.3, 2.88), (x, -1.3, 0.0), 1.2, 150, '#EEF6FF', 'RECTANGLE', 0.3)
area('Cor_FaceKey', (26.5, -2.2, 2.0), (24.0, -1.0, 1.6), 1.0, 0, '#FFE4C8')
area('Cor_MarchKey', (30.6, -2.0, 2.0), (32.6, -1.3, 1.5), 1.2, 260, '#FFE4C8')
area('Cor_MarchFill', (30.6, -0.4, 1.6), (32.6, -1.3, 1.5), 1.0, 120, '#DDEBFF')   # energy keyed in perf (walk-away faces)

# ================================================================== the calendar devices
CARDS = {d: OB['Card_' + d] for d in ('MON', 'TUE', 'WED', 'THU', 'FRI')}
CTEXT = {d: OB['CardText_' + d] for d in CARDS}
IDX = {'MON': 11, 'TUE': 12, 'WED': 13, 'THU': 14, 'FRI': 15}
def card_mat(d):
    """cyan-lit card face: base paper + emission (keyed colour/strength) + burn mask (noise threshold, orange edge, transparent)."""
    m = bpy.data.materials.new('CardMat_' + d); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    N.remove(N['Principled BSDF']); out = N['Material Output']
    P = N.new('ShaderNodeBsdfPrincipled'); P.name = 'CardP'; P.inputs['Base Color'].default_value = (*srgb('#3FB6C8'), 1); P.inputs['Roughness'].default_value = 0.45
    P.inputs['Emission Strength'].default_value = 1.0
    ec = N.new('ShaderNodeRGB'); ec.name = 'EmitCol'; ec.outputs[0].default_value = (*srgb('#22CFE6'), 1)
    es = N.new('ShaderNodeValue'); es.name = 'EmitStr'; es.outputs[0].default_value = 0.0
    em = N.new('ShaderNodeMath'); em.operation = 'MULTIPLY'; L.new(es.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.0
    L.new(ec.outputs[0], P.inputs['Emission Color']); L.new(em.outputs[0], P.inputs['Emission Strength'])
    # burn: object-space noise + height, threshold keyed
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 7.0; nz.inputs['Detail'].default_value = 6
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sx.inputs[0])
    hz = N.new('ShaderNodeMapRange'); L.new(sx.outputs['Z'], hz.inputs['Value']); hz.inputs['From Min'].default_value = -0.3; hz.inputs['From Max'].default_value = 0.3
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; L.new(nz.outputs['Fac'], ad.inputs[0]); ad.inputs[1].default_value = 0.45; L.new(hz.outputs['Result'], ad.inputs[2])
    th = N.new('ShaderNodeValue'); th.name = 'Burn'; th.outputs[0].default_value = -1.0
    d1 = N.new('ShaderNodeMath'); d1.operation = 'SUBTRACT'; L.new(ad.outputs[0], d1.inputs[0]); L.new(th.outputs[0], d1.inputs[1])
    alive = N.new('ShaderNodeMath'); alive.operation = 'GREATER_THAN'; L.new(d1.outputs[0], alive.inputs[0]); alive.inputs[1].default_value = 0.0
    edge = N.new('ShaderNodeMapRange'); L.new(d1.outputs[0], edge.inputs['Value']); edge.inputs['From Min'].default_value = 0.0; edge.inputs['From Max'].default_value = 0.06
    edge.inputs['To Min'].default_value = 1.0; edge.inputs['To Max'].default_value = 0.0
    eo = N.new('ShaderNodeEmission'); eo.inputs['Color'].default_value = (*srgb(ORANGE), 1); eo.inputs['Strength'].default_value = 22.0
    char_ = N.new('ShaderNodeBsdfPrincipled'); char_.inputs['Base Color'].default_value = (0.02, 0.015, 0.01, 1); char_.inputs['Roughness'].default_value = 0.9
    ce = N.new('ShaderNodeMapRange'); L.new(d1.outputs[0], ce.inputs['Value']); ce.inputs['From Min'].default_value = 0.0; ce.inputs['From Max'].default_value = 0.16
    ce.inputs['To Min'].default_value = 1.0; ce.inputs['To Max'].default_value = 0.0
    m1 = N.new('ShaderNodeMixShader'); L.new(ce.outputs['Result'], m1.inputs[0]); L.new(P.outputs[0], m1.inputs[1]); L.new(char_.outputs[0], m1.inputs[2])
    m2 = N.new('ShaderNodeMixShader'); L.new(edge.outputs['Result'], m2.inputs[0]); L.new(m1.outputs[0], m2.inputs[1]); L.new(eo.outputs[0], m2.inputs[2])
    tr = N.new('ShaderNodeBsdfTransparent')
    m3 = N.new('ShaderNodeMixShader'); L.new(alive.outputs[0], m3.inputs[0]); L.new(tr.outputs[0], m3.inputs[1]); L.new(m2.outputs[0], m3.inputs[2])
    L.new(m3.outputs[0], out.inputs[0])
    return m
def ink_mat(d, base):
    """card text: same burn mask (object space of the card via a copy of the card's coords is not possible on a child),
    so the text simply shares the Burn value through a driver and dissolves on the same threshold."""
    m = card_mat(d + '_ink'); N = m.node_tree.nodes
    N['CardP'].inputs['Base Color'].default_value = (*srgb('#061018'), 1); N['EmitStr'].outputs[0].default_value = 0.0
    return m
CMAT = {}
for d, o in CARDS.items():
    o.data.materials.clear(); CMAT[d] = card_mat(d); o.data.materials.append(CMAT[d]); o.pass_index = IDX[d]
    t = CTEXT[d]; t.data.materials.clear(); im = ink_mat(d, CMAT[d]); t.data.materials.append(im); t.pass_index = IDX[d]
    # the ink's Burn and EmitStr follow the card's
    for nn in ('Burn',):
        fc = im.node_tree.nodes[nn].outputs[0].driver_add('default_value'); dv = fc.driver; dv.type = 'AVERAGE'
        v = dv.variables.new(); v.targets[0].id_type = 'MATERIAL'; v.targets[0].id = CMAT[d]; v.targets[0].data_path = f'node_tree.nodes["{nn}"].outputs[0].default_value'
    for o2 in [c for c in o.children if c.name.startswith('CardPin')]:
        o2.pass_index = IDX[d]
def card_key(d, f, emit=None, col=None, burn=None):
    N = CMAT[d].node_tree.nodes
    if emit is not None: N['EmitStr'].outputs[0].default_value = emit; N['EmitStr'].outputs[0].keyframe_insert('default_value', frame=f)
    if col is not None: N['EmitCol'].outputs[0].default_value = (*srgb(col), 1); N['EmitCol'].outputs[0].keyframe_insert('default_value', frame=f)
    if burn is not None: N['Burn'].outputs[0].default_value = burn; N['Burn'].outputs[0].keyframe_insert('default_value', frame=f)
BASE = '#22CFE6'
for d in CARDS: card_key(d, 1, 0.0, BASE, -1.0)
# 2b: cards ignite MON->FRI (f590..614)
for i, d in enumerate(CARDS):
    f0 = 590 + 6 * i; card_key(d, f0 - 1, 0.0); card_key(d, f0 + 3, 2.6); card_key(d, f0 + 8, 1.4)
# 2e THU "Thursday night": navy moon band f732 (band object), cyan rim (compositor); 2f lime fill FRI f796..1093
card_key('FRI', 790, 1.4, BASE); card_key('FRI', 798, 5.0, LIME); card_key('FRI', 975, 5.0, LIME)
# 2j red alarm on FRI 981-1030 (the card trembles), then red until it shatters at 1133
card_key('FRI', 983, 5.0, LIME); card_key('FRI', 990, 5.0, RED); card_key('FRI', 1133, 5.0, RED)
# THU: lime 1448-1600 ("the only option"), burns 1618-1650 (peak 1646)
card_key('THU', 1442, 1.4, BASE); card_key('THU', 1450, 5.0, LIME); card_key('THU', 1610, 5.0, LIME)
card_key('THU', 1612, burn=-1.0); card_key('THU', 1650, burn=1.2)
# WED 1825, TUE 1855, MON 1910 burn (28 f each)
for d, f in (('WED', 1812), ('TUE', 1846), ('MON', 1900)):
    card_key(d, f, burn=-1.0); card_key(d, f + 28, burn=1.2)
# WED re-forms 3041-3075 (reverse burn), glows cyan, then the stamp turns it red-cyan
card_key('WED', 3040, 1.4, BASE, 1.2); card_key('WED', 3076, 1.8, BASE, -1.0); card_key('WED', 3185, 1.6, BASE)
card_key('WED', 3192, 4.0, '#FF6B5A'); card_key('WED', 3230, 2.6, '#FF9A88'); card_key('WED', FEND, 1.8, '#5FE6F2')
for d in CARDS:
    for fc in iter_fcurves(CMAT[d].node_tree.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
# FRI card trembles 981-1030
F0 = CARDS['FRI'].location.copy()
for f in range(981, 1131, 3):
    j = 0.004 if f < 1031 else 0.0015
    CARDS['FRI'].rotation_euler = (0, math.radians(rnd.uniform(-2.5, 2.5) * (j / 0.004)), 0); CARDS['FRI'].keyframe_insert('rotation_euler', frame=f)
CARDS['FRI'].rotation_euler = (0, 0, 0); CARDS['FRI'].keyframe_insert('rotation_euler', frame=980); CARDS['FRI'].keyframe_insert('rotation_euler', frame=1131)
# ---- FRI shatter at 1133: the card + text hide, 26 pre-cut shards fly out and land on the blanket / floor
key_hide(CARDS['FRI'], 1133, True); key_hide(CTEXT['FRI'], 1133, True)
for ch_ in CARDS['FRI'].children: key_hide(ch_, 1133, True)
SH_MAT = bpy.data.materials.new('ShardMat'); SH_MAT.use_nodes = True
Ps = SH_MAT.node_tree.nodes['Principled BSDF']; Ps.inputs['Base Color'].default_value = (*srgb('#FFD6D0'), 1)
Ps.inputs['Emission Color'].default_value = (*srgb('#FF5A4A'), 1); Ps.inputs['Emission Strength'].default_value = 3.0; Ps.inputs['Roughness'].default_value = 0.3
SHARDS = []
fc_ = CARDS['FRI'].location
grid = [(i, j) for i in range(4) for j in range(6)]
for k, (i, j) in enumerate(grid):
    w_, h_ = 0.3 / 4, 0.52 / 6
    cx = fc_.x - 0.15 + (i + 0.5) * w_; cz = fc_.z - 0.26 + (j + 0.5) * h_
    bm = bmesh.new()
    pts = [V((rnd.uniform(-0.5, -0.3) * w_, 0, rnd.uniform(-0.5, -0.3) * h_)), V((rnd.uniform(0.3, 0.5) * w_, 0, rnd.uniform(-0.5, -0.2) * h_)),
           V((rnd.uniform(0.2, 0.5) * w_, 0, rnd.uniform(0.3, 0.5) * h_)), V((rnd.uniform(-0.5, -0.2) * w_, 0, rnd.uniform(0.2, 0.5) * h_))]
    vs = [bm.verts.new(p) for p in pts]; f_ = bm.faces.new(vs)
    bmesh.ops.solidify(bm, geom=[f_], thickness=0.008)
    me = bpy.data.meshes.new('Shard'); bm.to_mesh(me); bm.free(); me.materials.append(SH_MAT)
    o = OB.new('Shard%02d' % k, me); C_FX.objects.link(o); o.pass_index = 15
    p0 = V((cx, fc_.y - 0.01, cz)); vel = V((rnd.uniform(-0.6, 0.6), rnd.uniform(-1.1, -0.5), rnd.uniform(0.2, 1.4)))
    spin = V((rnd.uniform(-14, 14), rnd.uniform(-14, 14), rnd.uniform(-14, 14)))
    key_hide(o, 1, True); key_hide(o, 1133, False)
    t_land = None
    for f in range(1133, 1200, 2):
        t = (f - 1133) / 60.0
        p = p0 + vel * t + V((0, 0, -4.9 * t * t))
        floor = MAT_TOP + 0.02 if (3.1 < p.y < 3.94 and 28.86 < p.x < 30.84) else 0.005
        if p.z <= floor:
            if t_land is None: t_land = t; pl = V((p.x, p.y, floor)); rl = spin * t
            p = pl; r_ = rl
        else: r_ = spin * t
        o.location = p; o.rotation_euler = r_ if t_land is None else (math.radians(90) * (k % 2), 0, rl.z)
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    SHARDS.append(o)
# a red "FRI" label shard on the blanket (2p) -- the text survives on one large shard
FRI_SHARD = OB.new('FRIShardText', CTEXT['FRI'].data.copy()); C_FX.objects.link(FRI_SHARD)
FRI_SHARD.data.materials.clear(); FRI_SHARD.data.materials.append(emit_mat('FRIShardInk', '#FF3A3A', 6.0))
FRI_SHARD.location = (29.55, 3.35, MAT_TOP + 0.03); FRI_SHARD.rotation_euler = (0, 0, math.radians(8)); FRI_SHARD.scale = (0.9,) * 3
show_ranges(FRI_SHARD, [(1238, 2022)])
plate = OB.new('FRIShardPlate', bpy.data.meshes.new('fp')); C_FX.objects.link(plate)
bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((-0.11, -0.06, 0), (0.12, -0.07, 0), (0.1, 0.07, 0), (-0.09, 0.08, 0))]; bm.faces.new(vs)
bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.006); bm.to_mesh(plate.data); bm.free(); plate.data.materials.append(SH_MAT)
plate.location = FRI_SHARD.location + V((0, 0, -0.008)); plate.rotation_euler = FRI_SHARD.rotation_euler
FRI_SHARD.rotation_euler = (math.radians(0), 0, math.radians(8))
show_ranges(plate, [(1238, 2022)])
# ---- embers: particle bursts on the burning cards (rise, drift, fade)
EMB_M = emit_mat('EmberM', '#FFA040', 18.0)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.006); EMB = bpy.context.object; EMB.name = 'EmberProto'; link_to(EMB, C_FX)
EMB.data.materials.append(EMB_M); EMB.hide_render = True; EMB.hide_viewport = True
def embers(d, f0, f1, n=260, life=70):
    o = CARDS[d]
    ps = o.modifiers.new('Embers', 'PARTICLE_SYSTEM').particle_system; s = ps.settings
    s.count = n; s.frame_start = f0; s.frame_end = f1; s.lifetime = life; s.lifetime_random = 0.5
    s.emit_from = 'FACE'; s.normal_factor = 0.15; s.factor_random = 0.25; s.render_type = 'OBJECT'; s.instance_object = EMB
    s.particle_size = 1.0; s.size_random = 0.6; s.effector_weights.gravity = -0.06; s.use_rotations = False
    s.brownian_factor = 0.6; s.damping = 0.04
    o.show_instancer_for_render = True
    return ps
embers('THU', 1618, 1652); embers('WED', 1814, 1842, 200); embers('TUE', 1848, 1876, 200); embers('MON', 1902, 1930, 220)
# ---- moon bands (navy strip + small crescent) on THU (2e) and WED (2s)
def moon_band(d, f_in, f_out):
    o = CARDS[d]; c = o.matrix_world.translation
    b = OB.new('Moon_' + d, bpy.data.meshes.new('mb')); C_DEV.objects.link(b)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(0.28, 0.004, 0.11), verts=bm.verts); bm.to_mesh(b.data); bm.free()
    b.data.materials.append(emit_mat('MoonBand_' + d, NAVY, 3.5)); b.location = c + V((0, -0.012, -0.19)); b.pass_index = IDX[d]
    cr = OB.new('MoonC_' + d, bpy.data.curves.new('mc', 'FONT')); C_DEV.objects.link(cr); cr.data.body = 'NIGHT'; cr.data.font = FONT; cr.data.size = 0.05
    cr.data.align_x = 'CENTER'; cr.data.align_y = 'CENTER'; cr.data.extrude = 0.001; cr.data.materials.append(emit_mat('MoonText', '#EAF2FF', 6.0))
    cr.location = c + V((0, -0.016, -0.19)); cr.rotation_euler = (math.radians(90), 0, 0)
    for o2 in (b, cr):
        show_ranges(o2, [(f_in, f_out)])
moon_band('THU', 732, 1611); moon_band('WED', 1397, 1811)
# ---- ghost outline of the WED slot (4b): dashed cyan rectangle where the card was
def dashed_rect(name, c, w_, h_, col, f_in, f_out, n=28):
    objs = []
    per = 2 * (w_ + h_); pts = []
    for k in range(n):
        s_ = per * k / n
        if s_ < w_: p, dirn = V((-w_ / 2 + s_, 0, -h_ / 2)), 'x'
        elif s_ < w_ + h_: p, dirn = V((w_ / 2, 0, -h_ / 2 + s_ - w_)), 'z'
        elif s_ < 2 * w_ + h_: p, dirn = V((w_ / 2 - (s_ - w_ - h_), 0, h_ / 2)), 'x'
        else: p, dirn = V((-w_ / 2, 0, h_ / 2 - (s_ - 2 * w_ - h_))), 'z'
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(0.022 if dirn == 'x' else 0.006, 0.004, 0.022 if dirn == 'z' else 0.006), verts=bm.verts)
        me = bpy.data.meshes.new('dash'); bm.to_mesh(me); bm.free(); me.materials.append(emit_mat(name + 'M', col, 8.0))
        o = OB.new(name, me); C_DEV.objects.link(o); o.location = c + p; objs.append(o)
        show_ranges(o, [(f_in + k // 3, f_out)])
    return objs
WED_C = CARDS['WED'].matrix_world.translation.copy()
dashed_rect('WedGhost', WED_C + V((0, -0.02, 0)), 0.3, 0.52, CYAN, 2359, 2426)
dashed_rect('WedGhost2', WED_C + V((0, -0.02, 0)), 0.3, 0.52, CYAN, 2893, 3040)
# ---- converging sparks into the WED slot (5e, 2893-2950) and during the re-form (3041-3075)
SPK = []
for k in range(14):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.008); s_ = bpy.context.object; s_.name = 'Spark%02d' % k; link_to(s_, C_FX)
    s_.data.materials.append(EMB_M); SPK.append(s_)
    a0 = rnd.uniform(0, 2 * math.pi); r0 = rnd.uniform(0.45, 0.8); z0 = rnd.uniform(-0.6, 0.2)
    show_ranges(s_, [(2893, 3075)])
    for f in range(2893, 3078, 3):
        t = min(1.0, (f - 2893) / 150.0); ang = a0 + 7.0 * t; r_ = r0 * (1 - t) ** 1.3 + 0.02
        p = WED_C + V((r_ * math.cos(ang), -0.05 - 0.25 * (1 - t), z0 * (1 - t) + r_ * 0.4 * math.sin(ang)))
        s_.location = p; s_.keyframe_insert('location', frame=f)
# ---- SURPRISE stamp imprint on WED (slams in at 3189: scale 1.35 -> 1.0 over 5 f) + ink splatter
STAMP_M = mat_basic('StampInk', '#D3161B', 0.55)
STAMP_M.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (*srgb('#FF2A2A'), 1)
STAMP_M.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.2
STP = OB.new('StampPivot', None); C_DEV.objects.link(STP); STP.location = WED_C + V((0, -0.022, -0.03)); STP.rotation_euler = (0, math.radians(-14), 0)
st = OB.new('StampText', bpy.data.curves.new('st', 'FONT')); C_DEV.objects.link(st); st.data.body = 'SURPRISE'; st.data.font = FONT
st.data.size = 0.07; st.data.align_x = 'CENTER'; st.data.align_y = 'CENTER'; st.data.extrude = 0.0015; st.data.materials.append(STAMP_M)
st.parent = STP; st.rotation_euler = (math.radians(90), 0, 0)
for k, (w_, h_, z_) in enumerate(((0.43, 0.012, 0.055), (0.43, 0.012, -0.055), (0.012, 0.11, 0.0), (0.012, 0.11, 0.0))):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(w_, 0.003, h_), verts=bm.verts)
    me = bpy.data.meshes.new('sb'); bm.to_mesh(me); bm.free(); me.materials.append(STAMP_M)
    o = OB.new('StampBorder', me); C_DEV.objects.link(o); o.parent = STP; o.location = ((-0.21 if k == 2 else 0.21) if k >= 2 else 0, 0, z_)
for k in range(9):
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=rnd.uniform(0.004, 0.012), depth=0.002)
    dt_ = bpy.context.object; dt_.name = 'InkDot'; link_to(dt_, C_DEV); dt_.data.materials.append(STAMP_M)
    dt_.rotation_euler = (math.radians(90), 0, 0); dt_.parent = STP
    a_ = rnd.uniform(0, 2 * math.pi); dt_.location = (0.26 * math.cos(a_) * rnd.uniform(0.9, 1.3), 0, 0.1 * math.sin(a_) * rnd.uniform(1.0, 1.8))
for f, s_ in ((3188, 0.001), (3189, 1.35), (3191, 0.94), (3194, 1.0), (FEND, 1.0)):
    STP.scale = (s_,) * 3; STP.keyframe_insert('scale', frame=f)
show_ranges(STP, [(3189, FEND)])
for o in [c for c in STP.children_recursive]: show_ranges(o, [(3189, FEND)])
STP.pass_index = 20
for o in STP.children_recursive: o.pass_index = 20
# card judder on the slam
for f, rz in ((3188, 0), (3190, 2.0), (3193, -1.2), (3196, 0.6), (3200, 0)):
    CARDS['WED'].rotation_euler = (0, math.radians(rz), 0); CARDS['WED'].keyframe_insert('rotation_euler', frame=f)
# dust puff from the board on the slam (a few soft grey particles)
PUFF = OB.new('StampPuff', bpy.data.meshes.new('pf')); C_FX.objects.link(PUFF); PUFF.location = WED_C + V((0, -0.03, 0))
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=2, y_segments=2, size=0.15); bm.to_mesh(PUFF.data); bm.free()
PUFF.rotation_euler = (math.radians(90), 0, 0)
ps = PUFF.modifiers.new('Puff', 'PARTICLE_SYSTEM').particle_system; s = ps.settings
s.count = 40; s.frame_start = 3189; s.frame_end = 3191; s.lifetime = 30; s.normal_factor = 0.6; s.factor_random = 0.5
s.render_type = 'OBJECT'; s.instance_object = EMB; s.effector_weights.gravity = 0.05; s.particle_size = 0.6
PUFF.show_instancer_for_render = False

# ---- court: week strip MON-FRI pops above the bench (1d, f141-156), then flips to red "?" (1i 388-412), hides at 527
WEEK = []
for i, d in enumerate(('MON', 'TUE', 'WED', 'THU', 'FRI')):
    piv = OB.new('Week_' + d, None); C_DEV.objects.link(piv); piv.location = ((i - 2) * 0.42, 8.3, 2.47)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(0.34, 0.02, 0.48), verts=bm.verts)
    me = bpy.data.meshes.new('wk'); bm.to_mesh(me); bm.free()
    cm = bpy.data.materials.new('WeekCard_' + d); cm.use_nodes = True; Pw = cm.node_tree.nodes['Principled BSDF']
    Pw.inputs['Base Color'].default_value = (*srgb('#BDEFF5'), 1); Pw.inputs['Emission Color'].default_value = (*srgb('#22CFE6'), 1); Pw.inputs['Emission Strength'].default_value = 1.3
    me.materials.append(cm); card = OB.new('WeekCard_' + d, me); C_DEV.objects.link(card); card.parent = piv; card.pass_index = 30
    t = OB.new('WeekText_' + d, bpy.data.curves.new('wt', 'FONT')); C_DEV.objects.link(t); t.data.body = d; t.data.font = FONT; t.data.size = 0.1
    t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'; t.data.extrude = 0.003; t.data.materials.append(mat_basic('WeekInk', '#0B1F2E', 0.5))
    t.parent = piv; t.location = (0, -0.014, 0.05); t.rotation_euler = (math.radians(90), 0, 0)
    q = OB.new('WeekQ_' + d, bpy.data.curves.new('wq', 'FONT')); C_DEV.objects.link(q); q.data.body = '?'; q.data.font = FONT; q.data.size = 0.24
    q.data.align_x = 'CENTER'; q.data.align_y = 'CENTER'; q.data.extrude = 0.003; q.data.materials.append(emit_mat('WeekQInk', '#FF3A3A', 5.0))
    q.parent = piv; q.location = (0, 0.014, 0.0); q.rotation_euler = (math.radians(90), 0, math.radians(180))
    f_in = 141 + 3 * i
    for f, s_ in ((1, 0.001), (f_in, 0.001), (f_in + 4, 1.15), (f_in + 7, 1.0), (522, 1.0), (526, 0.001)):
        piv.scale = (s_,) * 3; piv.keyframe_insert('scale', frame=f)
    fl = 388 + 6 * i      # flip 180 deg about Z to show the "?" side (camera looks from -Y)
    for f, rz in ((1, 0), (fl, 0), (fl + 6, 180), (FEND, 180)):
        piv.rotation_euler = (0, 0, math.radians(rz)); piv.keyframe_insert('rotation_euler', frame=f)
    for o in (piv, card, t, q): show_ranges(o, [(f_in, 526)])
    WEEK.append(piv)
# the week strip floats in front of the panelling, under the seal: pull it out from the wall
for p in WEEK:
    for fc in iter_fcurves(p.animation_data.action):
        if fc.data_path == 'location': pass

print('FILM_DEVICES_OK')
exec(open(os.path.join(HERE, 'perf.py')).read())
