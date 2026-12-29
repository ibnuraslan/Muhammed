"""WTF-021 stage 2: performance, ball path, beam devices, camera, render settings.
blender -b set.blend --python film.py -- OUT.blend"""
import bpy, math, os, sys, random
from mathutils import Vector, Matrix, Euler, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hlib import *
OUT = sys.argv[sys.argv.index('--') + 1]
V = Vector
sc = bpy.context.scene; vl = bpy.context.view_layer; OB = bpy.data.objects
FEND = 2070; sc.frame_start, sc.frame_end = 1, FEND
def T(t): return 1 + round(t * 60)
H = 0.90; AX, AY = 0.62, -0.05; GRID_Z = H + 0.052
P = 'mixamorig:'
RIG = OB['Main_Rig']; BODY = OB['Main_Body']; ROOT = OB['Grafter_ROOT']
BALL = OB['Ball']

# ================================================================== ball path (t, dx, dy, h above the grid)
BK = [(0.0, 0.0, 0.0, 0.33), (1.0, 0.012, 0.004, 0.34), (2.0, 0.0, 0.0, 0.325), (3.0, 0.0, -0.015, 0.29), (3.6, 0.0, 0.0, 0.27),
      (4.15, 0.0, 0.065, 0.28), (4.7, -0.055, 0.045, 0.26),
      # 5.3-7.0 "without physically touching it": the bead drifts over the near edge of the array, between his open hands
      (5.35, -0.095, 0.02, 0.245), (5.85, -0.10, -0.03, 0.255), (6.35, -0.095, 0.025, 0.24), (6.85, -0.10, -0.02, 0.25), (7.4, 0.0, 0.0, 0.24),
      (19.55, 0.0, 0.0, 0.24),
      (19.95, 0.0, 0.0, 0.33), (20.35, 0.0, 0.0, 0.33), (20.75, 0.0, 0.0, 0.17), (20.95, 0.0, 0.0, 0.17), (21.35, 0.0, 0.085, 0.17),
      (21.7, 0.0, 0.03, 0.20), (22.6, 0.0, 0.0, 0.40), (23.7, 0.0, 0.0, 0.40),
      # obstacle beat: the bead comes down to sit 18 cm above the block (directly behind it from the array's point of view)
      (24.6, 0.0, 0.0, 0.14), (26.0, 0.0, 0.0, 0.14), (26.5, 0.0, 0.0, 0.128), (30.45, 0.0, 0.0, 0.128), (30.75, 0.0, 0.0, 0.15),
      (30.95, 0.0, 0.0, 0.145), (32.6, 0.0, 0.0, 0.16)]
_bx = pchip([b[0] for b in BK], [b[1] for b in BK]); _by = pchip([b[0] for b in BK], [b[2] for b in BK]); _bh = pchip([b[0] for b in BK], [b[3] for b in BK])
def ball_rel(f):
    t = (f - 1) / 60.0
    dx, dy, h = _bx(t), _by(t), _bh(t)
    h += 0.0018 * math.sin(t * 2 * math.pi * 0.7)                    # slight hover bob
    if t > 32.6:
        u = (t - 32.6) / 1.9 * 2 * math.pi * 0.55
        dx += 0.012 * math.sin(2 * u); dy += 0.02 * math.sin(u)
    return dx, dy, h
def ball_pos(f):
    dx, dy, h = ball_rel(f); return V((AX + dx, AY + dy, GRID_Z + h))
for f in range(1, FEND + 1):
    BALL.location = ball_pos(f); BALL.keyframe_insert('location', frame=f)

# ruler cursor tracks the ball height; laptop dot mirrors the ball
CUR = OB['Ruler_Cursor']; DOT = OB['Lap_Dot']
for f in range(1, FEND + 1, 2):
    dx, dy, h = ball_rel(f)
    CUR.location.z = (GRID_Z - H) + h; CUR.keyframe_insert('location', index=2, frame=f)
    DOT.location = (0.0046, -dy * 0.8, 0.03 + h * 0.36); DOT.keyframe_insert('location', frame=f)

# ================================================================== obstacle carriage (motor rail): 24.1 -> 25.9 s
CAR = OB['CARRIAGE']
for t, x in ((0.0, AX - 0.24), (24.1, AX - 0.24), (25.9, AX)):
    CAR.location.x = x; CAR.keyframe_insert('location', index=0, frame=T(t))
BLK_BOT = H + 0.06 - 0.015; BLK_TOP = H + 0.06 + 0.015
def blk_in(f):    # 0..1 how far the block is in
    t = (f - 1) / 60.0
    return max(0.0, min(1.0, (t - 24.1) / 1.8))

# ================================================================== beam devices
RINGS = [OB[f'FX_Ring_{i}'] for i in range(9)]; DISCS = [OB[f'FX_Disc_{i}'] for i in range(10)]
PULSE = [OB['FX_Pulse_0'], OB['FX_Pulse_1']]; ADN = OB['FX_Gravity']; AUP = [OB['FX_Push_0'], OB['FX_Push_1']]
def ramp(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a)))
def sm(x): return x * x * (3 - 2 * x)
def key_col(o, f, a, rgb=(1, 1, 1)):
    o.color = (*rgb, max(0.0, min(1.0, a))); o.keyframe_insert('color', frame=f)
RP = 1.15
WAVE_WIN = [(8.2, 16.6), (17.0, 19.3), (27.3, 32.6)]     # VO lines about the waves / the beam only
BEAM_WIN = [(12.4, 16.8), (30.45, 34.6)]
def win(t, ws, fade=0.35):
    return max(sm(ramp(t, a, a + fade)) * (1 - sm(ramp(t, b - fade, b))) for a, b in ws)
for f in range(1, FEND + 1):
    t = (f - 1) / 60.0; bp = ball_pos(f); bi = blk_in(f)
    master = win(t, WAVE_WIN)
    around = t >= 27.3                     # waves bend around the block after 27.3 s
    for i, o in enumerate(RINGS):
        if master <= 0:
            key_col(o, f, 0)
            continue
        u = ((t - 8.2) / RP + i / len(RINGS)) % 1.0
        z = GRID_Z + u * (bp.z - GRID_Z)
        r = 0.135 * (1 - u) + 0.022 * u
        cx = AX + (bp.x - AX) * u; cy = AY + (bp.y - AY) * u
        a = (0.42 if t > 27 else 0.28) * math.sin(math.pi * u) ** 0.8 * master
        if bi > 0.6:
            if z > BLK_BOT - 0.012:
                if not around: a = 0.0                          # blocked: the waves stop under the block
                else:
                    zb0, zb1 = BLK_BOT - 0.012, BLK_TOP + 0.04
                    if z < zb1:
                        k = math.sin(math.pi * (z - zb0) / (zb1 - zb0))
                        r = max(r, 0.098 * k + r * (1 - k)); a = min(1.0, a * 1.25)
                    if t < 30.45:                               # beam not yet re-formed: fade above the block
                        a *= max(0.0, 1 - (z - zb1) / 0.06) if z > zb1 else 1.0
        o.location = (cx, cy, z); o.scale = (r, r, max(0.25, r / 0.135) * 0.55)
        o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f); key_col(o, f, a)
    # standing-wave node discs
    beam = win(t, BEAM_WIN)
    for i, o in enumerate(DISCS):
        n = len(DISCS)
        if bi > 0.98:
            if i < 3:
                z = GRID_Z + (BLK_BOT - 0.008 - GRID_Z) * (i + 1) / 3.0; on = 1.0
            else:
                k = i - 3; z = BLK_TOP + 0.01 + (bp.z - BLK_TOP - 0.01) * (k + 1) / 7.0
                on = sm(ramp(t, 30.45 + 0.04 * k, 30.75 + 0.04 * k))
        else:
            z = GRID_Z + (bp.z - GRID_Z) * (i + 1) / n; on = 1.0
            if bi > 0 and z > BLK_BOT - 0.01 and z < BLK_TOP + 0.01: on = 0.0
        u = (z - GRID_Z) / max(0.01, bp.z - GRID_Z)
        cx = AX + (bp.x - AX) * u; cy = AY + (bp.y - AY) * u
        breathe = 0.8 + 0.2 * math.sin(t * 5.0 + i * 0.7)
        a = beam * on * breathe * (0.30 if i == n - 1 else 0.20)
        s = 0.026 + 0.004 * math.sin(t * 3.0 + i)
        o.location = (cx, cy, z); o.scale = (s, s, 1); o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f); key_col(o, f, a)
    # gravity vs push arrows (15.5 - 17.0)
    ar = sm(ramp(t, 15.45, 15.75)) * (1 - sm(ramp(t, 16.8, 17.1)))
    ADN.location = bp + V((0, 0, 0.068)); key_col(ADN, f, ar); ADN.keyframe_insert('location', frame=f)
    for k, o in enumerate(AUP):
        o.location = bp + V((0, (-1 if k else 1) * 0.034, -0.075 + 0.006 * math.sin(t * 9))); o.keyframe_insert('location', frame=f); key_col(o, f, ar)
for o in PULSE: o.hide_render = True; o.hide_viewport = True
for o in RINGS + DISCS + [ADN] + AUP:
    set_interp(o, 'LINEAR')
# transducer faces: ripple and glow (keyed values, no Scene Time)
cm = bpy.data.materials['CanFace']; nt = cm.node_tree
rip = nt.nodes['RIPPLE_T'].outputs[0]; glw = nt.nodes['FACE_GLOW'].outputs[0]
for t, v in ((0, -1.0),):
    rip.default_value = v; rip.keyframe_insert('default_value', frame=T(t))
for t, v in ((0, 0.0), (8.2, 0.0), (8.8, 0.12), (9.3, 0.22), (11.6, 0.12)):
    glw.default_value = v; glw.keyframe_insert('default_value', frame=T(t))
set_interp(nt, 'LINEAR')

# ================================================================== neon-outline highlights (client, Dec 28): the subject's own silhouette
# glows (inverted-hull shell: only its back faces emit), original colours kept, fade ~0.3 s, only while the VO names it
def outline_mat(name, hexc='#5CF6FF', strength=9.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    oi = N.new('ShaderNodeObjectInfo'); ge = N.new('ShaderNodeNewGeometry')
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*srgb(hexc), 1); e.inputs['Strength'].default_value = strength
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
    L.new(ge.outputs['Backfacing'], mu.inputs[0]); L.new(oi.outputs['Alpha'], mu.inputs[1])
    L.new(mu.outputs[0], mx.inputs['Fac']); L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N['Material Output'].inputs[0]); return m
OM = outline_mat('FX_Outline')
def shell(src, name, scale):
    """copy of src's mesh, scaled about its own vertex centroid (box() meshes carry their location in the vertices),
    parented to src with an identity local transform so it follows every key of src"""
    me = src.data.copy(); me.materials.clear(); me.materials.append(OM)
    c = sum((V(v.co) for v in me.vertices), V()) / len(me.vertices)
    for v in me.vertices:
        d = V(v.co) - c; v.co = c + V((d.x * scale[0], d.y * scale[1], d.z * scale[2]))
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    for col in src.users_collection: col.objects.link(o)
    for m in src.modifiers:
        if m.type == 'BEVEL':
            b2 = o.modifiers.new('Bevel', 'BEVEL'); b2.width = m.width; b2.segments = m.segments; b2.limit_method = m.limit_method
    o.parent = src; o.matrix_parent_inverse = Matrix.Identity(4)
    o.visible_shadow = False
    try: o.visible_diffuse = False; o.visible_glossy = False; o.visible_transmission = False
    except Exception: pass
    o.color = (1, 1, 1, 0); o.keyframe_insert('color', frame=1); return o
BLKO = OB['Obstacle_Block']; ARRB = OB['Array_Box']
HL = [(shell(BALL, 'HL_Ball', (1.28, 1.28, 1.28)), [(2.10, 2.75), (15.05, 15.75), (19.2, 19.9), (25.25, 25.95)]),
      (shell(ARRB, 'HL_Array', (1.035, 1.035, 1.25)), [(10.4, 11.4)]),
      (shell(BLKO, 'HL_Block', (1.07, 1.07, 1.30)), [(26.2, 27.2), (29.65, 30.35)])]
for o, ws in HL:
    for a_, b_ in ws:
        for t_, v in ((a_ - 0.3, 0.0), (a_, 1.0), (b_, 1.0), (b_ + 0.3, 0.0)):
            o.color = (1, 1, 1, v); o.keyframe_insert('color', frame=T(t_))
    set_interp(o, 'LINEAR')
# ruler parts hidden 7.85-9.65 s and 13.45-15.6 s (off screen at both switch points; it would cross the lens in the +Y macro)
for o in [OB[n] for n in ('Ruler_Base', 'Ruler_Body', 'Ruler_Face', 'Cursor_Clip', 'Cursor_Ptr')]:
    show_ranges(o, [(1, T(7.85) - 1), (T(9.65), T(13.45) - 1), (T(15.6), FEND)])
# ================================================================== MAIN: stance, body FK, IK hands, face
RX, RY, RYAW = 0.03, 0.31, -14.0
ROOT.location = (RX, RY, 0); ROOT.rotation_euler = (0, 0, math.radians(RYAW))
def yawM(yaw): return Matrix.Rotation(math.radians(yaw), 3, 'Z')
def eul(M): return [math.degrees(a) for a in M.to_euler('XYZ')]
def Wl(lx, ly, lz): return V((RX, RY, 0)) + yawM(RYAW) @ V((lx, ly, lz))
def WD(d): return yawM(RYAW) @ V(d)
import importlib
IKT = {}
for s, S in (('R', 'Right'), ('L', 'Left')):
    tgt = OB.new('IK_' + s, None); sc.collection.objects.link(tgt); tgt.empty_display_size = 0.05
    pole = OB.new('Pole_' + s, None); sc.collection.objects.link(pole)
    fa = RIG.pose.bones[P + S + 'ForeArm']
    ik = fa.constraints.new('IK'); ik.name = 'IK'; ik.target = tgt; ik.pole_target = pole; ik.chain_count = 2
    ik.pole_angle = 0.0; ik.use_tail = True; ik.influence = 0.0
    hb = RIG.pose.bones[P + S + 'Hand']; cr = hb.constraints.new('COPY_ROTATION'); cr.name = 'HandRot'; cr.target = tgt; cr.influence = 0.0
    IKT[s] = (tgt, pole, ik, cr)
def key_ik(side, f, loc, rot_deg, pole_loc, infl=1.0):
    tgt, po, ik, cr = IKT[side]
    tgt.location = loc; tgt.rotation_euler = Euler([math.radians(a) for a in rot_deg], 'XYZ'); po.location = pole_loc
    tgt.keyframe_insert('location', frame=f); tgt.keyframe_insert('rotation_euler', frame=f); po.keyframe_insert('location', frame=f)
    ik.influence = infl; ik.keyframe_insert('influence', frame=f); cr.influence = infl; cr.keyframe_insert('influence', frame=f)
def handM(side, fingers, palm):
    Y = V(fingers).normalized(); pn = V(palm); pn = (pn - pn.dot(Y) * Y).normalized()
    Z = -pn if side == 'R' else pn
    X = Y.cross(Z); return Matrix((X, Y, Z)).transposed()
def wrist_for(palm_c, M, side):
    pn = -M.col[2] if side == 'R' else M.col[2]
    return V(palm_c) - M.col[1] * 0.085 - pn * 0.028
def pole(side, kind='low'):
    sg = -1 if side == 'R' else 1
    if kind == 'low': return Wl(-0.35, sg * 0.75, 0.85)
    if kind == 'out': return Wl(0.0, sg * 1.0, 1.0)
def hand(side, f, palm_c, fingers, palm, infl=1.0, pk='low'):
    M = handM(side, fingers, palm); key_ik(side, f, wrist_for(palm_c, M, side), eul(M), pole(side, pk), infl)
def rest(side, f):
    tgt, po, ik, cr = IKT[side]; ik.influence = 0; cr.influence = 0
    ik.keyframe_insert('influence', frame=f); cr.keyframe_insert('influence', frame=f)
FINGERS = ['Index', 'Middle', 'Ring', 'Pinky']
GP = {'relaxed': (12, 14, 10, 8, (10, 5, 5)), 'fist': (80, 95, 70, 85, (25, 30, 25)), 'flat': (4, 4, 2, 2, (5, 0, 0)),
      'point': (0, 0, 0, 75, (20, 20, 10)), 'type': (22, 30, 18, 22, (12, 8, 6))}
def grip(f, side, preset):
    S = 'Right' if side == 'R' else 'Left'; base, mid, tip, others, th = GP[preset]
    for k, fn in enumerate(FINGERS):
        a = (base, mid, tip)
        if preset == 'point' and fn != 'Index': a = (others, others * 0.9, others * 0.6)
        for j in range(3):
            pb = RIG.pose.bones[P + S + 'Hand' + fn + str(j + 1)]; pb.rotation_mode = 'QUATERNION'
            spread = (k - 1.5) * (3 if preset == 'flat' else 0)
            pb.rotation_quaternion = Euler((math.radians(-a[j]), 0, math.radians(spread) if j == 0 else 0), 'XYZ').to_quaternion()
            pb.keyframe_insert('rotation_quaternion', frame=f)
    for j in range(3):
        pb = RIG.pose.bones[P + S + 'HandThumb' + str(j + 1)]; pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Euler((math.radians(-th[j]), 0, 0), 'XYZ').to_quaternion(); pb.keyframe_insert('rotation_quaternion', frame=f)
def key_pose(f, pose):
    for bn, e in pose.items():
        pb = RIG.pose.bones[P + bn]; pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Euler([math.radians(a) for a in e], 'XYZ').to_quaternion(); pb.keyframe_insert('rotation_quaternion', frame=f)
BPOSE = {}
def body(t, lean=0.0, pitch=0.0, yaw=0.0, tilt=0.0, twist=0.0):
    yaw = -yaw; twist = -twist          # this rig: + yaw turns to his left; perf.py writes + = toward the ball (his right)
    BPOSE[T(t)] = {'Spine': (lean * 0.4, twist * 0.3, 0), 'Spine1': (lean * 0.4, twist * 0.35, 0), 'Spine2': (lean * 0.2, twist * 0.35, 0),
                   'Neck': (pitch * 0.4, yaw * 0.4, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.6, tilt * 0.6)}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'perf.py')).read())
for f in sorted(BPOSE): key_pose(f, BPOSE[f])
key_pose(1, {'LeftUpLeg': (2, 0, 0), 'RightUpLeg': (2, 0, 0), 'LeftLeg': (-3, 0, 0), 'RightLeg': (-3, 0, 0), 'LeftFoot': (1, 0, 0), 'RightFoot': (1, 0, 0)})

# face
FACE_KEYS = ['eyes_wide', 'brows_up', 'brows_down', 'brows_angry', 'brows_sad', 'smile', 'smile_L', 'smile_R', 'frown',
             'vis_A', 'vis_E', 'vis_O', 'vis_M', 'happy', 'sad', 'angry', 'surprised', 'stubborn', 'annoyed', 'regret']
EXPR = {'neutral': {}, 'focus': {'brows_down': 0.55, 'brows_angry': 0.25, 'vis_M': 0.25},
        'squint': {'brows_down': 0.8, 'brows_angry': 0.35, 'smile_R': 0.25, 'vis_M': 0.3},
        'aha': {'brows_up': 1.0, 'eyes_wide': 0.5, 'smile': 0.35, 'vis_O': 0.25},
        'knowing': {'smile_L': 0.6, 'smile': 0.25, 'brows_up': 0.45}, 'halfsmile': {'smile': 0.45, 'brows_up': 0.3},
        'awe': {'surprised': 1.2, 'eyes_wide': 0.6, 'brows_up': 0.4}, 'awe_smile': {'surprised': 0.5, 'happy': 0.6, 'brows_up': 0.6},
        'proud': {'happy': 0.95, 'brows_up': 0.45, 'smile': 0.3}, 'proud_peak': {'happy': 1.3, 'brows_up': 0.7, 'eyes_wide': 0.25},
        'concentrate': {'brows_down': 0.6, 'smile_L': 0.35, 'vis_M': 0.4}, 'worried': {'brows_sad': 0.8, 'eyes_wide': 0.5, 'frown': 0.35, 'vis_E': 0.2},
        'eyeswide': {'eyes_wide': 0.8, 'brows_up': 0.5}, 'relief': {'happy': 0.7, 'brows_up': 0.4}, 'warm': {'happy': 0.65, 'smile': 0.2}}
kb = BODY.data.shape_keys.key_blocks
cur = {k: 0.0 for k in FACE_KEYS}
def key_all(f, vals):
    for k in FACE_KEYS:
        if k in kb: kb[k].value = vals.get(k, 0.0); kb[k].keyframe_insert('value', frame=f)
key_all(1, {k: 0.0 for k in FACE_KEYS} | EXPR[FACE[0][1]]); cur = EXPR[FACE[0][1]]
for t, name, ramp_f in sorted(FACE)[1:]:
    f = T(t); key_all(f, cur); new = dict(EXPR[name]); key_all(f + ramp_f, new); cur = new
key_all(FEND, cur)
for t in BLINKS:
    f = T(t)
    for k in ('blink_L', 'blink_R'):
        for ff, v in ((f - 1, 0.0), (f + 3, 1.0), (f + 5, 1.0), (f + 10, 0.0)):
            kb[k].value = v; kb[k].keyframe_insert('value', frame=ff)

# ================================================================== camera (one camera, PCHIP through framings)
camd = bpy.data.cameras.new('FilmCam'); cam = OB.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.01; camd.clip_end = 100
camd.dof.use_dof = True; cam.rotation_mode = 'QUATERNION'
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'camera.py')).read())
CK.sort(key=lambda k: k[0])
xs = [k[0] for k in CK]
comp = [pchip(xs, [k[1][i] for k in CK]) for i in range(3)] + [pchip(xs, [k[2][i] for k in CK]) for i in range(3)] + \
       [pchip(xs, [k[3] for k in CK]), pchip(xs, [k[4] for k in CK])]
FOC = OB.new('CamFocus', None); sc.collection.objects.link(FOC); camd.dof.focus_object = FOC
prev_q = None
for f in range(1, FEND + 1):
    loc = V([comp[i](f) for i in range(3)]); tg = V([comp[3 + i](f) for i in range(3)])
    if callable(TRACK.get('fn')): tg = TRACK['fn'](f, tg)
    d = (tg - loc).normalized(); q = d.to_track_quat('-Z', 'Y')
    if prev_q is not None and prev_q.dot(q) < 0: q.negate()
    prev_q = q
    cam.location = loc; cam.rotation_quaternion = q
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
    camd.lens = comp[6](f); camd.keyframe_insert('lens', frame=f)
    camd.dof.aperture_fstop = comp[7](f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
    FOC.location = tg; FOC.keyframe_insert('location', frame=f)

# ================================================================== render settings + light grade
c = sc.cycles
c.device = 'CPU'; c.samples = 96; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 6; c.transparent_max_bounces = 12; c.caustics_reflective = False; c.caustics_refractive = False
sc.render.use_persistent_data = True; sc.render.use_motion_blur = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - High Contrast'; sc.view_settings.exposure = -1.62
sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = '//render/WTF021_####'
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2
try:
    sc.render.simplify_image_size = '2048'
except Exception: pass
sc.render.use_compositing = False   # no compositor (the 5.2 compositor needs a GPU context; the look is in-render)
# VO strip
se = sc.sequence_editor_create()
vo = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'director', 'vo', 'WTF-021_VO.mp3')
try:
    strips = se.strips
except AttributeError:
    strips = se.sequences
st = strips.new_sound('VO', os.path.abspath(vo), 1, 1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM SAVED', OUT)
