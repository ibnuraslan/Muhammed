"""FortyFruitTree v201, stage 2: the film. Opens set.blend, adds the Grafter, props, graft FX, growth, cross-section,
root cutaway, 40-variety fruit load, highlight devices (compositor), grade, camera, and saves film.blend.
blender -b set.blend --python film.py -- RIG.blend ASSETS_DIR OUT.blend"""
import bpy, sys, os, math, random, bmesh
from mathutils import Vector, Matrix, Euler, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from char import *
from props import *

A = sys.argv[sys.argv.index('--') + 1:]
RIG, AS, OUT = A[0], A[1], A[2]
FEND = 2345
rnd = random.Random(40)
sc = bpy.context.scene
vl = bpy.context.view_layer
vl.layer_collection.children['LIB'].exclude = True
C_CH = coll('CHAR'); C_FX = coll('FX'); C_DEV = coll('DEVICES'); C_CUT = coll('CUTAWAY')

# ============ shot table (frames at 60 fps, from the audited plan) ============
SH = {1: (1, 95), 2: (96, 184), 3: (185, 336), 4: (337, 461), 5: (462, 572), 6: (573, 719), 7: (720, 886), 8: (887, 1006),
      9: (1007, 1146), 10: (1147, 1258), 11: (1259, 1357), 12: (1358, 1525), 13: (1526, 1673), 14: (1674, 1788),
      15: (1789, 1910), 16: (1911, 2012), 17: (2013, 2160), 18: (2161, 2345)}

def emit_mat(name, col, strength=6.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    e = N.new('ShaderNodeEmission'); e.name = 'E'; e.inputs['Color'].default_value = (*srgb(col), 1); e.inputs['Strength'].default_value = strength
    L.new(e.outputs[0], N['Material Output'].inputs[0]); return m

def key_scale(o, f, s, interp='BEZIER'):
    o.scale = (s, s, s) if isinstance(s, (int, float)) else s; o.keyframe_insert('scale', frame=f)

def pop(o, f_in, dur=8, f_out=None, s1=1.0, over=1.15):
    """scale-pop: 0 -> overshoot -> 1, hidden before (render visibility keyed too)"""
    key_hide(o, 1, True); key_hide(o, max(1, f_in - 1), True); key_hide(o, f_in, False)
    key_scale(o, max(1, f_in - 1), 0.001); key_scale(o, f_in, 0.001); key_scale(o, f_in + int(dur * 0.65), s1 * over); key_scale(o, f_in + dur, s1)
    if f_out:
        key_scale(o, f_out - 6, s1); key_scale(o, f_out, 0.001); key_hide(o, f_out + 1, True)

# ============ geometry of the graft branch ============
PB = bpy.data.objects['PlumBranch']
def bez_pts(o): return [o.matrix_world @ p.co for p in o.data.splines[0].bezier_points]
def bez_r(o): return [p.radius for p in o.data.splines[0].bezier_points]
PBP = bez_pts(PB); PBR = bez_r(PB)
def on_branch(i, side_hint=Vector((-0.75, -0.35, 0.6))):
    G = PBP[i]; d = (PBP[min(i + 1, len(PBP) - 1)] - PBP[max(i - 1, 0)]).normalized()
    n = (side_hint - side_hint.dot(d) * d).normalized(); return G, d, n, PBR[i]
G1, D1, N1, R1 = on_branch(3)
S1 = G1 + N1 * R1
G2, D2, N2, R2 = on_branch(4, Vector((-0.8, -0.3, 0.6)))
G3, D3, N3, R3 = on_branch(5, Vector((-0.6, -0.5, 0.7)))
print('G1', G1, 'R1', R1, 'S1', S1)

# ============ the Grafter ============
root, rig, body = append_grafter(RIG, C_CH)
IKT = add_ik(rig, C_CH)
for s in ('R', 'L'):
    IKT[s][2].pole_angle = 0.0
body.pass_index = 0
STANCE = {}   # frame -> (x, y, yaw)
def stance(f, x, y, yaw): STANCE[f] = (x, y, yaw)

# hand-local contact offsets (measured on this rig with each grip preset)
C_FIST = Vector((0, 0.068, -0.022)); C_PINCH = Vector((-0.030, 0.104, -0.057)); C_THUMB = Vector((-0.080, 0.107, -0.0385))
C_CUP = Vector((-0.030, 0.088, -0.058)); C_PALM = Vector((-0.020, 0.075, -0.030))
def hand_target(contact_world, M, c_local):
    return contact_world - M @ c_local
def eul(M): return [math.degrees(v) for v in M.to_euler('XYZ')]

POLE_R = lambda sx, sy, yaw: Vector((sx, sy, 0)) + Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Vector((-0.1, -0.6, 0.85))
POLE_L = lambda sx, sy, yaw: Vector((sx, sy, 0)) + Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Vector((-0.1, 0.6, 0.85))

def arm_rest(f, side):
    tgt, po, ik, cr = IKT[side]; ik.influence = 0; cr.influence = 0
    ik.keyframe_insert('influence', frame=f); cr.keyframe_insert('influence', frame=f)

# ----- knife (S01, S08) -----
kn, kh, kb = knife(C_FX)
kh.pass_index = 0
# hand frame for the knife strokes: knuckles forward-down, blade (-X) down onto the bark
def knife_frame(G, d, n, roll=0.0):
    Yh = (Vector((0.75, 0.2, -0.6))).normalized()
    b = (-Vector((0, 0, 1)) * 0.75 - n * 0.45 + d * 0.15).normalized()   # blade comes down into the bark: the fist stays above the cut
    M = frame_from(Yh, -b)
    if roll: M = Matrix.Rotation(roll, 3, d) @ M
    return M
KM = knife_frame(G1, D1, N1)
def knife_tip_to_wrist(tip, M):
    X, Y, Z = M.col[0], M.col[1], M.col[2]
    return tip + X * 0.065 - Y * 0.068 + Z * 0.022

# T-cut geometry on the bark (pale wet cambium grooves)
M_CUT = bpy.data.materials.new('CutWood'); M_CUT.use_nodes = True
pp = M_CUT.node_tree.nodes['Principled BSDF']; pp.inputs['Base Color'].default_value = (*srgb('#9C9A5E'), 1)
pp.inputs['Roughness'].default_value = 0.3; pp.inputs['Coat Weight'].default_value = 0.35
def groove(name, pts, w=0.0006):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = w; cu.bevel_resolution = 2
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new(name, cu); C_FX.objects.link(o); cu.materials.append(M_CUT)
    cu.bevel_factor_mapping_end = 'SPLINE'; return o
def t_cut(prefix, G, d, n, r, f_v0, f_v1, f_h0, f_h1, start_frac=0.0):
    t = d.cross(n).normalized()
    top = G + d * 0.016; tail = G - d * 0.020
    vpts = [top + (tail - top) * (k / 12) + n * (r - 0.0002) for k in range(13)]
    hp = []
    for k in range(13):
        th = -0.36 + 0.72 * k / 12
        hp.append(top + (n * math.cos(th) + t * math.sin(th)) * (r - 0.0002))
    gv = groove(prefix + '_V', vpts); gh = groove(prefix + '_H', hp)
    for g, f0, f1, s0 in ((gv, f_v0, f_v1, start_frac), (gh, f_h0, f_h1, 0.0)):
        g.data.bevel_factor_end = s0; g.data.keyframe_insert('bevel_factor_end', frame=f0)
        g.data.bevel_factor_end = 1.0; g.data.keyframe_insert('bevel_factor_end', frame=f1)
        if f0 > 1:
            g.data.bevel_factor_end = 0.0; g.data.keyframe_insert('bevel_factor_end', frame=1)
            key_hide(g, 1, True); key_hide(g, f0 - 1, True); key_hide(g, f0, False)
    return gv, gh, vpts, hp
CUT1 = t_cut('Cut1', G1, D1, N1, R1, 1, 38, 44, 66, start_frac=0.4)
CUT2 = t_cut('Cut2', G2, D2, N2, R2, 941, 958, 960, 966)
CUT3 = t_cut('Cut3', G3, D3, N3, R3, 966, 983, 985, 991)
for g in CUT1[:2]: g.pass_index = 1

# sap beads along cut 1
M_SAP = bpy.data.materials.new('Sap'); M_SAP.use_nodes = True
ps = M_SAP.node_tree.nodes['Principled BSDF']; ps.inputs['Base Color'].default_value = (*srgb('#D9A441'), 1)
ps.inputs['Roughness'].default_value = 0.05; ps.inputs['Transmission Weight'].default_value = 0.7; ps.inputs['IOR'].default_value = 1.45
for k, (fr, idx) in enumerate(((18, 4), (28, 8), (48, 10), (60, 3))):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.0014)
    me = bpy.data.meshes.new('Sap%d' % k); bm.to_mesh(me); bm.free(); me.materials.append(M_SAP)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('Sap%d' % k, me); C_FX.objects.link(o)
    src = CUT1[2] if k != 2 else CUT1[3]
    o.location = src[idx] + N1 * 0.0008
    pop(o, fr, 10)

# knife keys, S01: vertical stroke already moving at f1, lift, cross stroke, retract
def key_knife(f, tip, M, pole=None, infl=1.0):
    w = knife_tip_to_wrist(tip, M)
    key_ik(IKT, 'R', f, w, eul(M), pole or POLE_R(-0.02, -0.98, 0), infl)
V = CUT1[2]; Hh = CUT1[3]
for f, k in ((1, 5), (10, 7), (20, 9), (30, 11), (38, 12)):
    key_knife(f, V[k] + N1 * 0.0005, KM)
key_knife(41, Hh[0] + N1 * 0.012, knife_frame(G1, D1, N1, -0.36))
for f, k in ((44, 0), (50, 3), (56, 6), (61, 9), (66, 12)):
    key_knife(f, Hh[k] + N1 * 0.0005, knife_frame(G1, D1, N1, -0.36 + 0.72 * k / 12))
key_knife(74, Hh[12] + N1 * 0.04 + Vector((0, 0, 0.03)), knife_frame(G1, D1, N1, 0.2))
key_knife(110, S1 + N1 * 0.16 + Vector((-0.1, 0.04, 0.12)), knife_frame(G1, D1, N1, 0.4))
# the knife is put away off-screen after S02 (hand below frame); visible again for the S08 cuts
kn_w = Matrix.Translation(Vector((0, 0, 0)))

# ----- bud shield (S03): sliver of peach bark with a bud, slid into the T -----
def bud_shield(name):
    bm = bmesh.new()
    nu, nv = 10, 6
    vs = [[bm.verts.new((-0.016 + 0.032 * i / nu, -0.006 + 0.012 * j / nv, 0.0)) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv): bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    for v in bm.verts:   # pointed shield outline + slight curvature
        x, y = v.co.x, v.co.y; taper = 1.0 - max(0.0, (x - 0.004) / 0.012) ** 1.6 * 0.85 - max(0.0, (-x - 0.006) / 0.010) ** 2 * 0.6
        v.co.y = y * max(0.15, taper); v.co.z = -(v.co.y ** 2) * 8
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.0012)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C_FX.objects.link(o); me.materials.append(bpy.data.materials['BarkFine'])
    for p in me.polygons: p.use_smooth = True
    # the bud itself (green-brown pointed bump) + leaf-stalk stub
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.0028, radius2=0.0, depth=0.006)
    for v in bm.verts: v.co.z += 0.003
    me2 = bpy.data.meshes.new(name + '_Bud'); bm.to_mesh(me2); bm.free()
    mb = bpy.data.materials.new(name + '_BudMat'); mb.use_nodes = True
    pb_ = mb.node_tree.nodes['Principled BSDF']; pb_.inputs['Base Color'].default_value = (*srgb('#6E8A2E'), 1); pb_.inputs['Roughness'].default_value = 0.35
    me2.materials.append(mb)
    for p in me2.polygons: p.use_smooth = True
    b = bpy.data.objects.new(name + '_Bud', me2); C_FX.objects.link(b); b.parent = o; b.location = (0.001, 0, 0.0005)
    return o, b, pb_
BUD, BUDB, BUD_BSDF = bud_shield('BudShield')
BUD.pass_index = 3; BUDB.pass_index = 3
# final seat of the shield: under the bark along the vertical cut, frame X = along the branch, Z = out of the bark
def seat_matrix(G, d, n, r, slide=0.0):
    X = d.normalized(); Z = n.normalized(); Y = Z.cross(X)
    M = Matrix((X, Y, Z)).transposed().to_4x4()
    M.translation = G - d * (0.002 - slide) + n * (r + 0.0003)
    return M
SEAT1 = seat_matrix(G1, D1, N1, R1)
# pinch hand frame for inserting: knuckles toward the branch, palm down-in
PM = knife_frame(G1, D1, N1)   # same proven orientation as the knife fist: the hand stays above the cut
def key_pinch_at(f, M_bud):
    # the pinch contact point sits on the bud's upper (tip) end
    contact = M_bud @ Vector((0.014, 0, 0.002))
    key_ik(IKT, 'R', f, hand_target(contact, PM, C_PINCH), eul(PM), POLE_R(-0.02, -0.98, 0))

# ----- grafting tape (S05): translucent green PVC spiral around graft 1, bud left exposed -----
M_TAPE = bpy.data.materials.new('Tape'); M_TAPE.use_nodes = True
pt = M_TAPE.node_tree.nodes['Principled BSDF']; pt.inputs['Base Color'].default_value = (*srgb('#7FB83A'), 1)
pt.inputs['Roughness'].default_value = 0.12; pt.inputs['Transmission Weight'].default_value = 0.55; pt.inputs['Coat Weight'].default_value = 0.8
def tape_spiral(name, G, d, n, r, length=0.06, turns=7, skip_bud=True):
    t = d.cross(n).normalized(); pts = []
    N_ = turns * 24
    for k in range(N_ + 1):
        u = k / N_; th = 2 * math.pi * turns * u; along = -length / 2 + length * u
        rr = r + 0.0011
        p = G + d * along + (n * math.cos(th) + t * math.sin(th)) * rr
        pts.append(p)
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.extrude = 0.0045; cu.bevel_depth = 0.0004
    cu.bevel_resolution = 1; cu.twist_mode = 'Z_UP' if False else 'MINIMUM'
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new(name, cu); C_FX.objects.link(o); cu.materials.append(M_TAPE); cu.bevel_factor_mapping_end = 'SPLINE'
    return o, pts
TAPE1, TAPE1P = tape_spiral('Tape1', G1 - D1 * 0.004, D1, N1, R1, 0.05, 6)
TAPE1.data.bevel_factor_end = 0.0; TAPE1.data.keyframe_insert('bevel_factor_end', frame=1)
TAPE1.data.keyframe_insert('bevel_factor_end', frame=463)
TAPE1.data.bevel_factor_end = 1.0; TAPE1.data.keyframe_insert('bevel_factor_end', frame=500)
key_hide(TAPE1, 1, True); key_hide(TAPE1, 462, True); key_hide(TAPE1, 463, False)
# tape bands on other branches (callback in S17/S18)
TAPE2, _ = tape_spiral('Tape2', G2, D2, N2, R2, 0.04, 5); key_hide(TAPE2, 1, True); key_hide(TAPE2, 1006, False)
TAPE3, _ = tape_spiral('Tape3', G3, D3, N3, R3, 0.04, 5); key_hide(TAPE3, 1, True); key_hide(TAPE3, 1006, False)

# ----- bud colour story (S05): green -> greys at the edge -> flushes bright green on "didn't die" -----
for f, col in ((1, '#6E8A2E'), (504, '#6E8A2E'), (517, '#7A7A6A'), (521, '#7A7A6A'), (530, '#58B030')):
    BUD_BSDF.inputs['Base Color'].default_value = (*srgb(col), 1); BUD_BSDF.inputs['Base Color'].keyframe_insert('default_value', frame=f)

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'film_acting.py')).read())
