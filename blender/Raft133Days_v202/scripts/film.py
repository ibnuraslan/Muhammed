"""Raft133Days v202 (from v201), stage 2: the film. Opens set.blend, adds MAIN (castaway), props, animals, FX, devices, grade, camera.
blender -b set.blend --python film.py -- RIG.blend OUT.blend
Shot table from blender/director/plans/Raft133Days_v201_PLAN.md (frames at 60 fps, built to the client VO)."""
import bpy, sys, os, math, random, bmesh
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lib import *
from char import *
from hands import hand_rot, grip_local, place_hand, hold, eul as heul
V3 = Vector
A = sys.argv[sys.argv.index('--') + 1:]
RIG, OUT = A[0], A[1]
FEND = 2330
rnd = random.Random(23)
sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = FEND
vl = bpy.context.view_layer
vl.layer_collection.children['LIB'].exclude = False
C_CH = coll('CHAR'); C_FX = coll('FX'); C_DEV = coll('DEVICES')
RR = bpy.data.objects['RaftRig']
for _n in ('Ocean', 'SeaFar', 'Deep'): bpy.data.objects[_n].cycles.use_motion_blur = False
# local sea dip under the raft (keyed on only where a wave crest washed over the deck: S12)
_oc = bpy.data.objects['Ocean']; _md = _oc.modifiers.new('RaftDip', 'NODES'); _ng = bpy.data.node_groups.new('RaftDip', 'GeometryNodeTree'); _md.node_group = _ng
_ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
_ng.interface.new_socket('Strength', in_out='INPUT', socket_type='NodeSocketFloat')
_ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
_N = _ng.nodes; _L = _ng.links; _gi = _N.new('NodeGroupInput'); _go = _N.new('NodeGroupOutput')
_oi = _N.new('GeometryNodeObjectInfo'); _oi.inputs['Object'].default_value = RR; _oi.transform_space = 'RELATIVE'
_pos = _N.new('GeometryNodeInputPosition'); _sx = _N.new('ShaderNodeSeparateXYZ'); _L.new(_pos.outputs[0], _sx.inputs[0])
_so = _N.new('ShaderNodeSeparateXYZ'); _L.new(_oi.outputs['Location'], _so.inputs[0])
_dx = _N.new('ShaderNodeMath'); _dx.operation = 'SUBTRACT'; _L.new(_sx.outputs['X'], _dx.inputs[0]); _L.new(_so.outputs['X'], _dx.inputs[1])
_dy = _N.new('ShaderNodeMath'); _dy.operation = 'SUBTRACT'; _L.new(_sx.outputs['Y'], _dy.inputs[0]); _L.new(_so.outputs['Y'], _dy.inputs[1])
_cm = _N.new('ShaderNodeCombineXYZ'); _L.new(_dx.outputs[0], _cm.inputs['X']); _L.new(_dy.outputs[0], _cm.inputs['Y'])
_ln = _N.new('ShaderNodeVectorMath'); _ln.operation = 'LENGTH'; _L.new(_cm.outputs[0], _ln.inputs[0])
_mr = _N.new('ShaderNodeMapRange'); _mr.interpolation_type = 'SMOOTHSTEP'; _L.new(_ln.outputs['Value'], _mr.inputs['Value'])
_mr.inputs['From Min'].default_value = 1.6; _mr.inputs['From Max'].default_value = 3.2; _mr.inputs['To Min'].default_value = -0.22; _mr.inputs['To Max'].default_value = 0.0
_mu = _N.new('ShaderNodeMath'); _mu.operation = 'MULTIPLY'; _L.new(_mr.outputs['Result'], _mu.inputs[0]); _L.new(_gi.outputs['Strength'], _mu.inputs[1])
_of = _N.new('ShaderNodeCombineXYZ'); _L.new(_mu.outputs[0], _of.inputs['Z'])
_sp = _N.new('GeometryNodeSetPosition'); _L.new(_gi.outputs['Geometry'], _sp.inputs['Geometry']); _L.new(_of.outputs[0], _sp.inputs['Offset'])
_L.new(_sp.outputs[0], _go.inputs[0])
for _f, _v in ((1, 0.0), (498, 0.0), (499, 1.0), (540, 1.0), (541, 0.0)):
    gn_key(_oc, 'Strength', _f, _v, mod='RaftDip')
for _fc in iter_fcurves(_oc.animation_data.action):
    if 'RaftDip' in _fc.data_path:
        for _k in _fc.keyframe_points: _k.interpolation = 'CONSTANT'
SH = {}   # shot id -> (f0, f1)
for sid, a, b in [(1, 1, 47), (2, 47, 86), (3, 86, 127), (4, 127, 181), (5, 181, 225), (6, 225, 275), (7, 275, 309), (8, 309, 348),
                  (9, 348, 410), (10, 410, 452), (11, 452, 499), (12, 499, 536), (13, 536, 589), (14, 589, 643), (15, 643, 705),
                  (16, 705, 751), (17, 751, 811), (18, 811, 866), (19, 866, 901), (20, 901, 933), (21, 933, 977), (22, 977, 1019),
                  (23, 1019, 1065), (24, 1065, 1106), (25, 1106, 1176), (26, 1176, 1215), (27, 1215, 1247), (28, 1247, 1292),
                  (29, 1292, 1347), (30, 1347, 1399), (31, 1399, 1452), (32, 1452, 1503), (33, 1503, 1561), (34, 1561, 1595),
                  (35, 1595, 1646), (36, 1646, 1706), (37, 1706, 1753), (38, 1753, 1826), (39, 1826, 1893), (40, 1893, 1951),
                  (41, 1951, 2019), (42, 2019, 2078), (43, 2078, 2126), (44, 2126, 2189), (45, 2189, 2244), (46, 2244, 2275), (47, 2275, 2330)]:
    SH[sid] = (a, b)

def emit_mat(name, col, strength=6.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    e = N.new('ShaderNodeEmission'); e.name = 'E'; e.inputs['Color'].default_value = (*srgb(col), 1); e.inputs['Strength'].default_value = strength
    L.new(e.outputs[0], N['Material Output'].inputs[0]); return m

def key_loc(o, f, loc=None, rot=None, interp=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = [math.radians(a) for a in rot]; o.keyframe_insert('rotation_euler', frame=f)

def key_scale(o, f, s):
    o.scale = (s, s, s) if isinstance(s, (int, float)) else s; o.keyframe_insert('scale', frame=f)

def show_between(o, f_in, f_out=None):
    """visible from f_in (inclusive) to f_out (exclusive); hidden elsewhere; hide_render + hide_viewport keyed together"""
    for x in [o] + list(o.children_recursive):
        if f_in > 1: key_hide(x, 1, True); key_hide(x, f_in - 1, True)
        key_hide(x, f_in, False)
        if f_out: key_hide(x, f_out, True)
    return o

def const_interp(o):
    if o.animation_data and o.animation_data.action:
        for fc in iter_fcurves(o.animation_data.action):
            if fc.data_path.startswith('hide'):
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

def dup_tree(root, name):
    """copy a prop hierarchy (shares mesh data)"""
    mp = {}
    def cp(o, parent):
        c = o.copy(); c.name = name + '_' + o.name; mp[o] = c
        for u in o.users_collection: u.objects.link(c)
        c.parent = parent
        if parent is not None: c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        for ch in o.children: cp(ch, c)
        return c
    r_ = cp(root, None)
    for src_, c in mp.items():      # point armature modifiers / parents at the copies
        if c.type == 'MESH':
            for m in c.modifiers:
                if getattr(m, 'object', None) in mp: m.object = mp[m.object]
    return r_

# ======================= MAIN (the castaway) =======================
root, rig, BODYM = append_grafter(RIG, C_CH)
import hairfix; hairfix.apply()
root.parent = RR
IKT = add_ik(rig, C_CH)
for s in ('R', 'L'):
    IKT[s][0].parent = RR; IKT[s][1].parent = RR
    IKT[s][2].pole_angle = 0.0
BODYM.pass_index = 0
# shirt: faded castaway mustard; clean mustard in the flashback (keyed, with the "past" cue)
m_sh = bpy.data.materials['Main_Shirt']
SWAP = [n for n in m_sh.node_tree.nodes if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap')][0]
def shirt(f, hexc):
    SWAP.inputs['Shirt Colour'].default_value = (*srgb(hexc), 1); SWAP.inputs['Shirt Colour'].keyframe_insert('default_value', frame=f)
# dirt/salt overlay on the tee (noise mask multiply), keyed factor
Nn = m_sh.node_tree.nodes; Ln = m_sh.node_tree.links; Pb = Nn['Principled BSDF']
src = Pb.inputs['Base Color'].links[0].from_socket
nz = Nn.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9.0; nz.inputs['Detail'].default_value = 8; nz.inputs['Roughness'].default_value = 0.7
tcs = Nn.new('ShaderNodeTexCoord'); Ln.new(tcs.outputs['Object'], nz.inputs['Vector'])
cr = Nn.new('ShaderNodeValToRGB'); Ln.new(nz.outputs['Fac'], cr.inputs['Fac'])
cr.color_ramp.elements[0].position = 0.45; cr.color_ramp.elements[0].color = (1, 1, 1, 1)
cr.color_ramp.elements[1].position = 0.75; cr.color_ramp.elements[1].color = (*srgb('#8A7A5C'), 1)
DIRT = Nn.new('ShaderNodeMix'); DIRT.data_type = 'RGBA'; DIRT.blend_type = 'MULTIPLY'; DIRT.name = 'Dirt'
Ln.new(src, DIRT.inputs[6]); Ln.new(cr.outputs['Color'], DIRT.inputs[7]); Ln.new(DIRT.outputs[2], Pb.inputs['Base Color'])
def dirt(f, v):
    DIRT.inputs['Factor'].default_value = v; DIRT.inputs['Factor'].keyframe_insert('default_value', frame=f)
for f, c, d in ((1, '#BE9A45', 0.55), (1502, '#BE9A45', 0.55), (1503, '#C9961E', 0.0), (1825, '#C9961E', 0.0),
                (1826, '#BE9A45', 0.55), (2019, '#BE9A45', 0.55), (2078, '#B59648', 0.85), (FEND, '#B59648', 0.85)):
    shirt(f, c); dirt(f, d)
for fc in iter_fcurves(m_sh.node_tree.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT' if k.co.x in (1503, 1826) else 'LINEAR'
# sun-darkened skin + stubble shadow on the lower face (castaway), via the skin texture multiply (subtle)
m_sk = bpy.data.materials['Main_Skin']; Nk = m_sk.node_tree.nodes; Lk_ = m_sk.node_tree.links; Pk = Nk['Principled BSDF']
srck = Pk.inputs['Base Color'].links[0].from_socket
tck = Nk.new('ShaderNodeTexCoord'); sxyz = Nk.new('ShaderNodeSeparateXYZ'); Lk_.new(tck.outputs['Object'], sxyz.inputs[0])
zb = Nk.new('ShaderNodeMapRange'); zb.interpolation_type = 'SMOOTHSTEP'; Lk_.new(sxyz.outputs['Z'], zb.inputs['Value'])
zb.inputs['From Min'].default_value = 1.50; zb.inputs['From Max'].default_value = 1.56; zb.inputs['To Min'].default_value = 1.0; zb.inputs['To Max'].default_value = 0.0
zc = Nk.new('ShaderNodeMapRange'); zc.interpolation_type = 'SMOOTHSTEP'; Lk_.new(sxyz.outputs['Z'], zc.inputs['Value'])
zc.inputs['From Min'].default_value = 1.46; zc.inputs['From Max'].default_value = 1.49
xf = Nk.new('ShaderNodeMapRange'); Lk_.new(sxyz.outputs['X'], xf.inputs['Value']); xf.inputs['From Min'].default_value = 0.02; xf.inputs['From Max'].default_value = 0.07
m1 = Nk.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; Lk_.new(zb.outputs['Result'], m1.inputs[0]); Lk_.new(zc.outputs['Result'], m1.inputs[1])
m2 = Nk.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; Lk_.new(m1.outputs[0], m2.inputs[0]); Lk_.new(xf.outputs['Result'], m2.inputs[1])
nzk = Nk.new('ShaderNodeTexNoise'); nzk.inputs['Scale'].default_value = 900; Lk_.new(tck.outputs['Object'], nzk.inputs['Vector'])
m3 = Nk.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'; Lk_.new(m2.outputs[0], m3.inputs[0]); Lk_.new(nzk.outputs['Fac'], m3.inputs[1])
STUB = Nk.new('ShaderNodeMath'); STUB.operation = 'MULTIPLY'; Lk_.new(m3.outputs[0], STUB.inputs[0]); STUB.name = 'Stubble'
stc = Nk.new('ShaderNodeMix'); stc.data_type = 'RGBA'; stc.blend_type = 'MULTIPLY'
Lk_.new(STUB.outputs[0], stc.inputs['Factor']); Lk_.new(srck, stc.inputs[6]); stc.inputs[7].default_value = (*srgb('#3A2A20'), 1)
Lk_.new(stc.outputs[2], Pk.inputs['Base Color'])
def stubble(f, v):
    STUB.inputs[1].default_value = v; STUB.inputs[1].keyframe_insert('default_value', frame=f)
for f, v in ((1, 1.1), (1502, 1.1), (1503, 0.0), (1825, 0.0), (1826, 1.1), (2019, 1.1), (2078, 1.5), (FEND, 1.5)):
    stubble(f, v)
for fc in iter_fcurves(m_sk.node_tree.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT' if k.co.x in (1503, 1826) else 'LINEAR'

# ---- legs / stances (root in raft space; yaw 0 = facing +X, the bow edge)
LEGS = {
    'kneel': (-0.42, {'LeftUpLeg': (5, 0, 0), 'RightUpLeg': (5, 0, 0), 'LeftLeg': (-95, 0, 0), 'RightLeg': (-95, 0, 0), 'LeftFoot': (40, 0, 0), 'RightFoot': (40, 0, 0)}),
    'kneel_lean': (-0.45, {'LeftUpLeg': (22, 0, -3), 'RightUpLeg': (22, 0, 3), 'LeftLeg': (-110, 0, 0), 'RightLeg': (-110, 0, 0), 'LeftFoot': (45, 0, 0), 'RightFoot': (45, 0, 0)}),
    'heels': (-0.60, {'LeftUpLeg': (75, 0, -4), 'RightUpLeg': (75, 0, 4), 'LeftLeg': (-155, 0, 0), 'RightLeg': (-155, 0, 0), 'LeftFoot': (55, 0, 0), 'RightFoot': (55, 0, 0)}),
    'kneel1': (-0.40, {'LeftUpLeg': (85, 0, -5), 'LeftLeg': (-85, 0, 0), 'LeftFoot': (0, 0, 0), 'RightUpLeg': (-5, 0, 4), 'RightLeg': (-95, 0, 0), 'RightFoot': (40, 0, 0)}),
    'stand': (0.0, {'LeftUpLeg': (0, 0, 0), 'RightUpLeg': (0, 0, 0), 'LeftLeg': (0, 0, 0), 'RightLeg': (0, 0, 0), 'LeftFoot': (0, 0, 0), 'RightFoot': (0, 0, 0)}),
    'brace': (-0.12, {'LeftUpLeg': (28, 0, -6), 'RightUpLeg': (8, 0, 6), 'LeftLeg': (-40, 0, 0), 'RightLeg': (-22, 0, 0), 'LeftFoot': (10, 0, 0), 'RightFoot': (12, 0, 0)}),
    # v202: client Dec 28, no kneeling anywhere. 'sit' = cross-legged on the deck (angles solved on the rig: knees out wide,
    # left shin in front of the right one), 'edge' = sitting on the bow edge, shins hanging over the side, feet in the water.
    'sit': (-0.66, {'LeftUpLeg': (129.2, -8.9, -82.2), 'RightUpLeg': (128.3, 12.7, 81.4), 'LeftLeg': (-124, 0, 0), 'RightLeg': (-147, 0, 0), 'LeftFoot': (20, 0, 0), 'RightFoot': (20, 0, 0)}),
    'edge': (-0.80, {'LeftUpLeg': (88, 0, -6), 'RightUpLeg': (88, 0, 6), 'LeftLeg': (-84, 0, 0), 'RightLeg': (-80, 0, 0), 'LeftFoot': (10, 0, 0), 'RightFoot': (10, 0, 0)}),
    'sitback': (-0.78, {'LeftUpLeg': (128, 0, -14), 'RightUpLeg': (128, 0, 14), 'LeftLeg': (-130, 0, 0), 'RightLeg': (-130, 0, 0), 'LeftFoot': (10, 0, 0), 'RightFoot': (10, 0, 0)}),
}
LEGBONES = ['LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg', 'LeftFoot', 'RightFoot']
STANCES = []   # (frame, x, y, yaw, legs, deck_z, interp)
KNEELS = ('kneel', 'kneel_lean', 'heels', 'kneel1')
ORIG_LEGS = {}   # stance frame -> the v201 kneeling pose it replaces (used to lower body-relative hand targets)
STANCE_DZ = {}   # stance frame -> root height change (sit - old kneel), measured on the raft
def stance(f, x, y, yaw, legs='sit', z=0.16, interp='CONSTANT'):
    if legs in KNEELS:
        ORIG_LEGS[f] = legs; legs = 'sit'
    STANCES.append((f, x, y, yaw, legs, z, interp))
def _contacts(legs):
    """lowest body points (root-local, yaw 0) for a leg pose, measured on the evaluated mesh at a scratch frame"""
    FS = FEND + 80; hz, pose = LEGS[legs]
    root.location = (0, 0, 0); root.rotation_euler = (0, 0, 0)
    root.keyframe_insert('location', frame=FS); root.keyframe_insert('rotation_euler', frame=FS)
    full = {b: (0, 0, 0) for b in LEGBONES}; full.update(pose); key_pose(rig, FS, full)
    sc.frame_set(FS); dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for ob in (BODYM, bpy.data.objects['Main_Trousers'], bpy.data.objects['Main_Footwear']):
        ev_ = ob.evaluated_get(dg); me = ev_.to_mesh()
        M = root.matrix_world.inverted() @ ob.matrix_world
        pts += [M @ v.co for v in me.vertices]
        ev_.to_mesh_clear()
    mz = min(p.z for p in pts)
    low = [p for p in pts if p.z < mz + 0.035]
    for idb in (root, rig):
        for fc in iter_fcurves(idb.animation_data.action):
            for kp in list(fc.keyframe_points):
                if abs(kp.co.x - FS) < 0.5: fc.keyframe_points.remove(kp)
    return low[::max(1, len(low) // 60)]
_raft = bpy.data.objects['Raft']
def _raft_bvh():
    from mathutils.bvhtree import BVHTree
    sc.frame_set(1); dg = bpy.context.evaluated_depsgraph_get(); vs = []; fs = []
    for ob in [_raft] + list(_raft.children_recursive):
        if ob.type != 'MESH': continue
        ev_ = ob.evaluated_get(dg); me = ev_.to_mesh(); M = RR.matrix_world.inverted() @ ob.matrix_world; o_ = len(vs)
        vs += [M @ v.co for v in me.vertices]; fs += [tuple(i + o_ for i in p.vertices) for p in me.polygons]; ev_.to_mesh_clear()
    return BVHTree.FromPolygons(vs, fs)
def build_stances():
    CT = {}; BV = _raft_bvh()
    def rest_z(f, x, y, yaw, legs, z):
        hz, pose = LEGS[legs]
        if abs(z - 0.16) < 1e-6:     # on the raft: rest the lowest points on the actual log surface under them
            if legs not in CT: CT[legs] = _contacts(legs)
            R_ = Matrix.Rotation(math.radians(yaw), 3, 'Z'); need = None
            for p in CT[legs]:
                q = V3((x, y, 0)) + R_ @ V3((p.x, p.y, 0))
                hit = BV.ray_cast(V3((q.x, q.y, 1.0)), V3((0, 0, -1)), 2.0)
                if hit[0] is not None:
                    v_ = hit[0].z - p.z + 0.006; need = v_ if need is None else max(need, v_)
            if need is None: print('STANCE off raft?', f, x, y, legs)
            return need if need is not None else z + hz
        return z + hz
    for f, x, y, yaw, legs, z, interp in sorted(STANCES):
        hz, pose = LEGS[legs]
        zr = rest_z(f, x, y, yaw, legs, z)
        if f in ORIG_LEGS: STANCE_DZ[f] = zr - rest_z(f, x, y, yaw, ORIG_LEGS[f], z)
        root.location = (x, y, zr); root.rotation_euler = (0, 0, math.radians(yaw))
        root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
        full = {b: (0, 0, 0) for b in LEGBONES}; full.update(pose)
        key_pose(rig, f, full)
    print('STANCE_DZ', {k: round(v, 3) for k, v in sorted(STANCE_DZ.items())})
    ad = root.animation_data.action
    fr = {s[0]: s[6] for s in STANCES}
    for fc in iter_fcurves(ad):
        for k in fc.keyframe_points: k.interpolation = fr.get(int(round(k.co.x)), 'CONSTANT')
    for fc in iter_fcurves(rig.animation_data.action):
        if any(b in fc.data_path for b in LEGBONES):
            for k in fc.keyframe_points: k.interpolation = fr.get(int(round(k.co.x)), 'CONSTANT')
def stance_at(f):
    s = [x for x in sorted(STANCES) if x[0] <= f]; s = s[-1] if s else sorted(STANCES)[0]
    return s
# upper body
def body(f, lean=0.0, pitch=0.0, yaw=0.0, tilt=0.0, twist=0.0):
    key_pose(rig, f, {'Spine': (lean * 0.4, twist * 0.3, 0), 'Spine1': (lean * 0.4, twist * 0.35, 0), 'Spine2': (lean * 0.2, twist * 0.35, 0),
                      'Neck': (pitch * 0.4, yaw * 0.4, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.6, tilt * 0.6)})
# arms
GL = {}
def gl(side, preset):
    k = (side, preset)
    if k not in GL: GL[k] = grip_local(rig, side, preset, grip)
    return GL[k]
def pole_for(side, f):
    s = stance_at(f); x, y, yaw = s[1], s[2], s[3]
    v = V3((-0.15, -0.7 if side == 'R' else 0.7, 0.35))
    return V3((x, y, 0.6)) + Matrix.Rotation(math.radians(yaw), 3, 'Z') @ v
def hand(side, f, contact, swing=70, twist=0, yaw=0, tilt=0, preset='fist', infl=1.0, pole=None):
    s = stance_at(f)
    R = hand_rot(rig, side, swing, twist, yaw, s[3], tilt)
    c, a = gl(side, preset)
    place_hand(IKT, side, f, V3(contact), R, c, pole or pole_for(side, f), infl, key_ik=key_ik)
    return R
def sit_dz(f, up):
    """v202: a body-relative height written for the old kneeling pose, lowered for the sitting pose that replaced it
    (full root drop above 0.60 m, blending to none at the deck)"""
    s = stance_at(f); dz = STANCE_DZ.get(s[0], 0.0)
    if not dz: return up
    w = max(0.0, min(1.0, (up - (DECK + 0.05)) / (0.60 - (DECK + 0.05))))
    return up + dz * w
def local_pt(f, fwd, left, up):
    """point in the character's frame (stance at f): fwd along facing, left, up (absolute raft z)"""
    up = sit_dz(f, up)
    s = stance_at(f); yaw = math.radians(s[3])
    return V3((s[1] + fwd * math.cos(yaw) - left * math.sin(yaw), s[2] + fwd * math.sin(yaw) + left * math.cos(yaw), up))
def knee_rest(f, side):
    """v202: a resting hand while sitting cross-legged = palm on that knee (raft z KNEE_Z)"""
    s_ = stance_at(f); yaw = math.radians(s_[3]); left = 0.27 if side == 'L' else -0.27
    return V3((s_[1] + 0.30 * math.cos(yaw) - left * math.sin(yaw), s_[2] + 0.30 * math.sin(yaw) + left * math.cos(yaw), KNEE_Z))
def rest_hands(f, l_up=0.56, r_up=0.56, fwd=0.17):
    """hands resting on the thighs (kneeling) / by the hips; v202 sitting cross-legged: palms on the knees"""
    if stance_at(f)[4] == 'sit':
        s_ = stance_at(f); yaw = math.radians(s_[3])
        def kp(left):
            return V3((s_[1] + 0.30 * math.cos(yaw) - left * math.sin(yaw), s_[2] + 0.30 * math.sin(yaw) + left * math.cos(yaw), KNEE_Z))
        hand('L', f, kp(0.27), swing=35, twist=0, tilt=8, preset='relaxed')
        hand('R', f, kp(-0.27), swing=35, twist=0, tilt=8, preset='relaxed')
        grip(rig, f, 'L', 'relaxed'); grip(rig, f, 'R', 'relaxed'); return
    hand('L', f, local_pt(f, fwd, 0.13, l_up), swing=25, twist=0, tilt=8, preset='relaxed')
    hand('R', f, local_pt(f, fwd, -0.13, r_up), swing=25, twist=0, tilt=8, preset='relaxed')
    grip(rig, f, 'L', 'relaxed'); grip(rig, f, 'R', 'relaxed')

# ---- face
import lib as _lib
for _k, _v in _lib.EXPR.items(): EXPR.setdefault(_k, _v)
EXPR.update({
    'joy': {'happy': 1.25, 'brows_up': 0.6, 'eyes_wide': 0.35, 'vis_A': 0.3},
    'laugh': {'happy': 1.35, 'vis_A': 0.55, 'brows_up': 0.5},
    'grin': {'smile': 0.85, 'happy': 0.5, 'brows_up': 0.2},
    'sly': {'smile_L': 0.8, 'brows_down': 0.35, 'smile': 0.2},
    'strain': {'brows_down': 0.9, 'brows_angry': 0.6, 'vis_E': 0.7, 'stubborn': 0.4},
    'puff': {'brows_down': 0.6, 'vis_M': 0.8, 'stubborn': 0.6},
    'fear': {'surprised': 1.3, 'eyes_wide': 0.9, 'brows_up': 0.8, 'brows_sad': 0.3, 'vis_O': 0.4},
    'fury': {'angry': 1.2, 'brows_angry': 0.9, 'vis_E': 0.4},
    'jawdrop': {'surprised': 1.4, 'eyes_wide': 0.8, 'vis_A': 0.8, 'brows_up': 0.9},
    'disgust': {'annoyed': 0.9, 'frown': 0.6, 'brows_down': 0.5, 'vis_E': 0.3},
    'shrug': {'smile_R': 0.5, 'brows_up': 0.7, 'frown': 0.2},
    'chew1': {'vis_M': 0.7, 'happy': 0.2}, 'chew2': {'vis_O': 0.35, 'happy': 0.2},
    'lost': {'brows_sad': 0.9, 'brows_up': 0.6, 'sad': 0.5, 'vis_M': 0.3},
    'despair': {'sad': 1.1, 'brows_sad': 1.0, 'frown': 0.5},
    'sniff': {'annoyed': 0.4, 'brows_up': 0.5, 'vis_M': 0.5},
    'wonder': {'surprised': 0.6, 'brows_up': 0.8, 'eyes_wide': 0.4, 'smile': 0.25},
    'tears_joy': {'happy': 1.1, 'brows_sad': 0.6, 'brows_up': 0.6, 'vis_A': 0.25},
    'pursed': {'vis_O': 0.6, 'brows_up': 0.3},
    'idea': {'brows_up': 1.1, 'eyes_wide': 0.6, 'smile': 0.4, 'vis_O': 0.2},
    'lick': {'smile_L': 0.6, 'vis_E': 0.4, 'brows_down': 0.3},
    'squint_up': {'brows_down': 0.9, 'smile_R': 0.3, 'vis_E': 0.2},
})
BEATS = []; BLINKS = []
def face(f, name, ramp=6): BEATS.append((f, name, ramp))
def blink(*fs): BLINKS.extend(fs)

# ======================= props =======================
OB = bpy.data.objects
def P(n): return OB[n]
DECK = 0.16
KNEE_Z = 0.50   # v202: top of the knees, sitting cross-legged (raft z)
torch = P('Torch'); tin = P('WaterTin'); knife = P('Knife'); sfish = P('SmallFish'); tuna = P('Tuna')
gull_fly = P('Gull'); gull = P('GullStand'); shark = P('Shark'); ship = P('CargoShip'); boat = P('RescueBoat')
for o in (torch, tin, knife, sfish, tuna, gull_fly, gull, shark):
    for x in [o] + list(o.children_recursive):
        if x.type == 'MESH': x.pass_index = 0
def set_index(o, idx):
    for x in [o] + list(o.children_recursive):
        if x.type in ('MESH', 'CURVE'): x.pass_index = idx

exec(open(os.path.join(HERE, 'film_props.py')).read())
exec(open(os.path.join(HERE, 'film_shots.py')).read())
exec(open(os.path.join(HERE, 'film_flash.py')).read())
exec(open(os.path.join(HERE, 'film_end.py')).read())
face_beats(BODYM, BEATS, FEND)
_lib.blinks(BODYM, _lib.auto_blinks(BLINKS, 1, FEND, gap=(120, 200)))
for o in bpy.data.objects: const_interp(o)
# hard stance jumps: every character channel holds its value up to the jump (no drifting across the cut-in-whip)
_st = sorted(STANCES); JUMPS = []
for i in range(1, len(_st)):
    p_, c_ = _st[i - 1], _st[i]
    if p_[6] == 'CONSTANT' and (p_[1:6] != c_[1:6]): JUMPS.append(c_[0])
def freeze_across(idb):
    ad = getattr(idb, 'animation_data', None)
    if not ad or not ad.action: return
    for fc in iter_fcurves(ad.action):
        if fc.data_path.startswith('hide'): continue
        for F in JUMPS:
            pts = [k for k in fc.keyframe_points]
            if not pts or pts[0].co.x >= F or pts[-1].co.x < F: continue
            prev = [k for k in pts if k.co.x < F - 0.01]
            if prev: prev[-1].interpolation = 'CONSTANT'
for idb in [rig, root] + [IKT[s][i] for s in ('L', 'R') for i in (0, 1)]: freeze_across(idb)
print('JUMPS', JUMPS)
exec(open(os.path.join(HERE, 'film_devices.py')).read())
exec(open(os.path.join(HERE, 'film_camera.py')).read())
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False)
print('FILM_DONE', OUT)
