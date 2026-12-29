"""WTF-005 v203 build: blender -b --factory-startup --python build.py -- ASSETS_DIR RIG_BLEND MONITOR_IMG_DIR OUT.blend
Timed to the client VO (timing/WTF-005_VO.words.json): frame = 1 + round(s*60). Plan: blender/director/plans/WTF-005_PLAN.md."""
import bpy, sys, os, math, random, json
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from slib import *
from char import *
import lab, volvox as vx, mperf
V = Vector
A = sys.argv[sys.argv.index('--') + 1:]
AS, RIGB, MON, OUT = [os.path.abspath(a) for a in A[:4]]
FEND = 1740
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc.frame_start, sc.frame_end = 1, FEND; sc.render.fps = 60

# ---------------- shots (film frames, VO word onsets)
SH = {1: (1, 121), 2: (122, 228), 11: (229, 316), 3: (317, 438), 12: (439, 528), 13: (529, 646), 4: (647, 791), 5: (792, 905), 14: (906, 966), 16: (967, 1023), 6: (1024, 1146), 7: (1147, 1260),
      8: (1261, 1335), 15: (1336, 1400), 17: (1401, 1461), 9: (1462, 1556), 10: (1557, FEND)}
LAB_SHOTS = (1, 4, 6, 10)

# ================= LAB
C_LAB = coll('LAB'); C_CH = coll('CHAR'); C_MIC = coll('MICRO'); C_DEV = coll('DEVICES')
top = lab.build_lab(AS, C_LAB)
SCOPE = (0.68, 0.0)
scope_root, scope_ms = lab.build_bench_props(AS, C_LAB, top, SCOPE, 270)
pts = [o.matrix_world @ v.co for o in scope_ms for v in o.data.vertices]
zmax = max(p.z for p in pts); EP = sum([p for p in pts if p.z > zmax - 0.05], V()) / len([p for p in pts if p.z > zmax - 0.05])
mon_imgs = [os.path.join(MON, n) for n in ('mon_nested.png', 'mon_crowd.png', 'mon_grandma.png')]
MON_C = (0.80, 0.72)
mon, screens = lab.build_monitor(C_LAB, MON_C, 65, top, mon_imgs)
SCR_C = mon.matrix_world @ V((0, 0, 0.18 + 0.21))

# lights (lab): warm key, cool fill, cyan rim, practical glow from the monitor
def area(name, energy, size, loc, tgt, col='#ffffff', C=C_LAB):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size; l.color = srgb(col)
    l.shape = 'DISK'
    o = bpy.data.objects.new(name, l); C.objects.link(o); o.location = loc
    o.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
area('L_Key', 300, 1.6, (1.4, -1.3, 2.6), (0.4, 0, 1.2), '#fff1dc')
area('L_Fill', 110, 2.0, (-1.0, 1.4, 2.3), (0.4, 0, 1.2), '#dff4ff')
area('L_Rim', 260, 1.0, (-1.2, -1.0, 2.2), (0.3, 0, 1.4), '#9fefff')
area('L_Mon', 12, 0.5, tuple(mon.matrix_world @ V((-0.25, 0, 0.4))), (0.2, 0.0, 1.35), '#8fffb0')

# ================= MAIN
MR, MRIG, MBODY, MC = append_char(RIGB, 'Main', C_CH, 'MAIN_ROOT')
hm = bpy.data.materials.get('Main_Hair')
if hm:   # hair read grey under bright lights: darken the base colour, drop the sheen
    N = hm.node_tree.nodes; L = hm.node_tree.links; P = N['Principled BSDF']
    lk = [l for l in L if l.to_node == P and l.to_socket.name == 'Base Color']
    if lk:
        src = lk[0].from_socket; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        L.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*srgb('#1e1813'), 1); L.new(mx.outputs[2], P.inputs['Base Color'])
    P.inputs['Sheen Weight'].default_value = 0.0; P.inputs['Specular IOR Level'].default_value = 0.35   # checklist: MAIN's hair must read near-black
mperf.palm_info(MRIG)
T = add_ik(MRIG, C_CH, 'M')
Y, Z, X = (0, 1, 0), (0, 0, 1), (1, 0, 0)
def eyes():
    bpy.context.view_layer.update(); r = MRIG.matrix_world; pb = MRIG.pose.bones
    return (r @ pb['mixamorig:LeftEye'].head + r @ pb['mixamorig:RightEye'].head) / 2
LEAN = [('Hips', Y, 32), ('LeftUpLeg', Y, -32), ('RightUpLeg', Y, -32), ('Spine', Y, 7), ('Spine1', Y, 5), ('Spine2', Y, 4), ('Neck', Y, 6), ('Head', Y, 10)]
mperf.key_body(MRIG, 1, LEAN, (-0.06, 0, -0.02))
e = eyes(); MR.location = V((EP.x - e.x - 0.045, 0, 0)); bpy.context.view_layer.update()
ROOTX = MR.location.x
def lean_var(back=0.0, look_left=0.0, brow_head=0.0):
    """the eyepiece lean with a pull-back (deg less bend) and a head turn to the left (+Y, the monitor)."""
    return [('Hips', Y, 32 - back), ('LeftUpLeg', Y, -(32 - back)), ('RightUpLeg', Y, -(32 - back)), ('Spine', Y, 7), ('Spine1', Y, 5),
            ('Spine2', Y, 4 - back * 0.3), ('Neck', Y, 6), ('Head', Y, 10 - brow_head), ('Neck', Z, look_left * 0.4), ('Head', Z, look_left * 0.6)]
STAND = lambda look=0.0, tilt=0.0: [('Spine1', Y, 3), ('Spine2', Z, look * 0.25), ('Neck', Z, look * 0.35), ('Head', Z, look * 0.4), ('Head', Y, tilt)]
MONLEAN = [('Hips', Y, 18), ('LeftUpLeg', Y, -18), ('RightUpLeg', Y, -18), ('Spine', Z, 7), ('Spine1', Z, 5), ('Spine1', Y, 6),
           ('Spine2', Z, 3), ('Neck', Z, 4), ('Head', Z, 3), ('Head', Y, 0)]
def body(f, rots, off=(-0.06, 0, -0.02)): mperf.key_body(MRIG, f, rots, off)
# --- body timeline (lab shots on camera: S1 1-84, S4 647-791, S6 1024-1146, S10 1557-1740)
body(1, lean_var()); body(26, lean_var()); body(40, lean_var(back=6, look_left=10, brow_head=4)); body(58, lean_var(back=8, look_left=26, brow_head=6))
body(76, lean_var(back=3, look_left=8)); body(96, lean_var())
# v202 insert A (f229-316): leaning in deeper at the eyepieces, eyes widening; insert B (f439-529): pulls back, glances at the monitor
DEEP = lambda: [('Hips', Y, 35), ('LeftUpLeg', Y, -35), ('RightUpLeg', Y, -35), ('Spine', Y, 7), ('Spine1', Y, 6), ('Spine2', Y, 4), ('Neck', Y, 5), ('Head', Y, 8)]
body(229, lean_var()); body(255, DEEP(), (-0.075, 0, -0.03)); body(280, lean_var(back=6, brow_head=8)); body(316, lean_var(back=7, look_left=6, brow_head=9)); body(340, lean_var())
body(439, lean_var()); body(458, lean_var(back=6, look_left=12, brow_head=4)); body(480, lean_var(back=9, look_left=28, brow_head=7))
body(508, lean_var(back=9, look_left=30, brow_head=7)); body(529, lean_var(back=5, look_left=12)); body(560, lean_var())
body(650, lean_var()); body(690, DEEP(), (-0.075, 0, -0.03)); body(716, lean_var()); body(740, STAND(22, -6), (0.05, 0, 0)); body(770, STAND(34, -2), (0.05, 0, 0)); body(800, STAND(32, 0), (0.05, 0, 0))
body(990, STAND(30), (0.05, 0, 0)); MONLEAN2 = [('Hips', Y, 21), ('LeftUpLeg', Y, -21), ('RightUpLeg', Y, -21), ('Spine', Z, 8), ('Spine1', Z, 5), ('Spine1', Y, 8),
            ('Spine2', Z, 3), ('Neck', Z, 4), ('Head', Z, 3), ('Head', Y, -12), ('Head', X, -4)]
body(1035, MONLEAN, (-0.05, 0.02, -0.03)); body(1090, MONLEAN2, (-0.07, 0.04, -0.045)); body(1146, MONLEAN2, (-0.075, 0.05, -0.05))
body(1480, STAND(20), (0.05, 0, 0))
# v203 inserts (director final review): S14 f906-966 MAIN at the monitor feed, leaning in ('living inside');
# S15 f1336-1400 MAIN at the eyepieces, leaning back with wide eyes ('carrying babies')
body(900, STAND(30), (0.05, 0, 0)); body(930, MONLEAN, (-0.05, 0.02, -0.03)); body(966, MONLEAN2, (-0.07, 0.04, -0.045))
body(1318, lean_var()); body(1350, lean_var()); body(1372, lean_var(back=11, look_left=8, brow_head=9)); body(1400, lean_var(back=12, look_left=12, brow_head=10))
LAUGH_BACK = lambda s: [('Spine', Y, 2), ('Spine1', Y, 1), ('Spine2', Z, -2), ('Neck', Z, -4 + s * 0.6), ('Head', Z, -6 + s * 0.6), ('Head', Y, -8)]
body(1557, STAND(6), (0.05, 0, 0)); body(1575, LAUGH_BACK(0), (0.04, 0, 0)); body(1600, LAUGH_BACK(-14), (0.04, 0, 0))
body(1625, LAUGH_BACK(10), (0.04, 0, 0)); body(1648, STAND(4), (0.05, 0, 0))
# v202 ending: back to the eyepieces, then he lifts his head and looks from the microscope to the monitor (camera moving)
body(1672, lean_var()); body(1700, lean_var()); body(1718, lean_var(back=6, look_left=14, brow_head=4)); body(FEND, lean_var(back=9, look_left=30, brow_head=7))

# --- arms: right hand on the focus knob, left palm flat on the bench (+Y side)
KNOB = V((SCOPE[0] - 0.10, -0.14, top + 0.12))
def shoulder(s):
    bpy.context.view_layer.update(); return MRIG.matrix_world @ MRIG.pose.bones['mixamorig:' + ('Left' if s == 'L' else 'Right') + 'Arm'].head
def palm_down(s, f, loc, fwd=(1, 0.15, 0)):
    M = mperf.hand_rot(s, V(fwd), V((0, 0, 1)) if s == 'L' else V((0, 0, -1)))
    key_ik_m(T, s, f, V(loc), M, shoulder(s) + V((-0.35, 0.4 if s == 'L' else -0.4, -0.35)))
def on_knob(f, roll=0.0):
    M = mperf.hand_rot('R', V((0.6, 0.6, -0.3)), V((0.3, 0.7, 0)))
    M = Matrix.Rotation(math.radians(roll), 3, V((0, 1, 0))) @ M
    key_ik_m(T, 'R', f, KNOB + V((0, -0.0, 0)), M, shoulder('R') + V((-0.3, -0.35, -0.3)))
def relaxed(s, f):
    tgt, po, ik, cr = T[s]; ik.influence = 0; ik.keyframe_insert('influence', frame=f); cr.influence = 0; cr.keyframe_insert('influence', frame=f)
LPALM = (0.50, 0.26, top + 0.032)
for f in (1, 96): mperf.key_body  # placeholder no-op (body keys above)
for f, r in ((1, 0), (14, 12), (28, 0), (42, 10), (96, 0), (240, 0), (262, 10), (285, 0), (305, 8), (650, 0), (668, 10), (690, 0), (706, 12), (716, 6)):
    bpy.context.scene.frame_set(f); on_knob(f, r)
for f in (1, 96, 650, 716):
    bpy.context.scene.frame_set(f); palm_down('L', f, LPALM)
grip(MRIG, 1, 'R', 'pinch'); grip(MRIG, 1, 'L', 'flat')
# S4: straighten, right hand back to the bench, left arm points at the monitor (no contact)
grip(MRIG, 716, 'R', 'pinch')
bpy.context.scene.frame_set(740); palm_down('R', 740, (0.43, -0.24, top + 0.032)); grip(MRIG, 732, 'R', 'flat')
bpy.context.scene.frame_set(740); palm_down('L', 740, (0.43, 0.26, top + 0.032))
for f in (762, 790):
    bpy.context.scene.frame_set(f)
    sh = shoulder('L'); tip = sh + (V((MON_C[0], MON_C[1], 1.25)) - sh).normalized() * 0.52
    M = mperf.hand_rot('L', (V((MON_C[0], MON_C[1], 1.25)) - sh).normalized(), V((0, 0, -1)))
    key_ik_m(T, 'L', f, tip, M, sh + V((-0.2, 0.25, -0.45)))
grip(MRIG, 752, 'L', 'flat'); grip(MRIG, 762, 'L', 'point'); grip(MRIG, 790, 'L', 'point')
for f in (762, 790, 990):
    bpy.context.scene.frame_set(f); palm_down('R', f, (0.43, -0.24, top + 0.032))
# S6: lean to the monitor, both palms flat on the bench edge
for f in (1000, 1035, 1146, 1480):
    bpy.context.scene.frame_set(f); palm_down('L', f, (0.45, 0.34, top + 0.032), (0.9, 0.4, 0)); palm_down('R', f, (0.45, -0.12, top + 0.032), (1, 0.3, 0))
grip(MRIG, 1000, 'L', 'flat'); grip(MRIG, 1000, 'R', 'flat')
for f in (900, 930, 966):
    bpy.context.scene.frame_set(f); palm_down('L', f, (0.45, 0.34, top + 0.032), (0.9, 0.4, 0)); palm_down('R', f, (0.45, -0.12, top + 0.032), (1, 0.3, 0))
grip(MRIG, 880, 'L', 'flat')
for f in (1318, 1400):
    bpy.context.scene.frame_set(f); palm_down('L', f, LPALM); palm_down('R', f, (0.47, -0.22, top + 0.032), (1, 0.2, 0))
# S10: laugh with both palms on the bench edge (hands apart, no free-arm gesture)
for f in (1557, 1600, 1648):
    bpy.context.scene.frame_set(f); palm_down('L', f, (0.44, 0.30, top + 0.032), (0.9, 0.4, 0)); palm_down('R', f, (0.44, -0.20, top + 0.032), (1, 0.2, 0))
grip(MRIG, 1557, 'R', 'flat'); grip(MRIG, 1557, 'L', 'flat')
for f, r in ((1672, 0), (1690, 10), (1706, 0), (FEND, 4)):
    bpy.context.scene.frame_set(f); on_knob(f, r)
for f in (1672, FEND):
    bpy.context.scene.frame_set(f); palm_down('L', f, LPALM)
grip(MRIG, 1664, 'R', 'pinch'); grip(MRIG, 1664, 'L', 'flat')
for o in (MRIG,):
    set_interp(o, 'BEZIER')
for s in 'LR':
    for o in T[s][:2]: set_interp(o, 'BEZIER')

# --- face: expressions every ~0.3 s on the lab shots, blinks
FB = [(2, 'focus', 6), (24, 'squint', 8), (38, 'eyeswide', 6), (52, 'surprise', 6), (70, 'delight', 8),
      (232, 'focus', 6), (255, 'squint', 6), (278, 'eyeswide', 6), (300, 'surprise', 6), (442, 'focus', 6), (462, 'eyeswide', 6), (486, 'disbelief', 6), (510, 'surprise', 6),
      (648, 'focus', 6), (672, 'squint', 8), (700, 'focus', 6), (722, 'eyeswide', 5), (742, 'disbelief', 6), (765, 'surprise', 6), (785, 'delight', 6),
      (908, 'focus', 6), (928, 'eyeswide', 6), (950, 'disbelief', 6), (985, 'delight', 6),
      (1026, 'focus', 6), (1050, 'eyeswide', 6), (1080, 'surprise', 8), (1110, 'disbelief', 6), (1135, 'eyeswide', 6),
      (1338, 'focus', 6), (1360, 'eyeswide', 6), (1380, 'surprise', 6), (1440, 'eyeswide', 6),
      (1557, 'disbelief', 6), (1572, 'laugh', 6), (1600, 'grin', 6), (1630, 'laugh', 6), (1652, 'delight', 6), (1680, 'focus', 8), (1712, 'eyeswide', 6), (1730, 'delight', 6)]
for k, v in list(EXPR.items()): EXPR[k] = {kk: min(1.6, vv * 1.5) for kk, vv in v.items()}
face_beats(MBODY, FB, FEND)
blinks(MBODY, [60, 250, 470, 680, 760, 940, 1060, 1120, 1352, 1590, 1660, 1722])
# jaw drop on "scientists" (f745) through the vis_A key
kb = MBODY.data.shape_keys.key_blocks
JAW = MRIG.pose.bones['mixamorig:Jaw']; JAW.rotation_mode = 'QUATERNION'
def jaw(f, deg):
    JAW.rotation_quaternion = Quaternion((1, 0, 0), math.radians(-deg)); JAW.keyframe_insert('rotation_quaternion', frame=f)
for f, d in ((1, 0), (36, 0), (44, 4), (62, 5), (80, 1), (736, 3), (748, 9), (772, 7), (792, 2), (1040, 0), (1080, 5), (1110, 6), (1140, 3),
             (229, 0), (290, 3), (316, 1), (439, 0), (486, 5), (520, 2), (712, 0), (724, 4),
             (930, 0), (952, 4), (966, 2), (990, 0), (1360, 0), (1380, 6), (1398, 4), (1420, 0),
             (1560, 1), (1572, 8), (1584, 4), (1596, 10), (1608, 5), (1620, 9), (1634, 4), (1650, 2), (1668, 0), (1722, 0), (1734, 3), (FEND, 3)):
    jaw(f, d)

# ================= MICRO WORLD
MC0 = V((100, 0, 0)); MB0 = V((100, 0, -12))
vx.background(C_MIC, MC0 + V((0, 0, -6)))
def mlight(name, e, size, loc, tgt, col):
    return area(name, e, size, loc, tgt, col, C_MIC)
for c0, tag in ((MC0, 'A'), (MB0, 'B')):
    mlight(f'M_Key{tag}', 900, 4, c0 + V((-2.5, -4.0, 4.0)), c0, '#ffffff')
    mlight(f'M_Rim{tag}', 700, 3, c0 + V((3.0, 3.5, 2.0)), c0, '#c8fff4')
    mlight(f'M_Fill{tag}', 300, 4, c0 + V((3.0, -3.0, -2.5)), c0, '#9fe8ff')

D = V((-0.45, -0.55, 0.70)).normalized()          # the mother's pole (burst opening): up-left, toward the camera side
mshell = vx.shell_mat('Mother_Shell', '#c9f7cf', '#a8fff0', alpha=0.12, rim=1.8, tear=True)
mshellB = vx.shell_mat('MotherB_Shell', '#c9f7cf', '#a8fff0', alpha=0.12, rim=1.8)
mcell = vx.cell_mat('Mother_Cells', '#44d23e', 0.55)
dshell = vx.shell_mat('Daughter_Shell', '#a6e89b', '#e9ff7a', alpha=0.10, rim=1.4)
dcell = vx.cell_mat('Daughter_Cells', '#1f9a2c', 0.4)
gshell = vx.shell_mat('Grand_Shell', '#073d0d', '#a6ff4a', alpha=1.0, rim=2.6)
gcell = vx.cell_mat('Grand_Cells', '#0a4a12', 0.15)
RM, RD, RG = 1.0, 0.27, 0.085

def daughter_offsets():
    pts = vx.fib(8)
    front = V((0.02, -1, 0.06)).normalized()
    q = pts[0].rotation_difference(front)
    return [(q @ p) * 0.60 for p in pts]
DOFF = daughter_offsets()
GOFF = [V((0.06, -0.08, 0.04)), V((-0.10, 0.02, 0.06)), V((0.03, 0.09, -0.08))]

def make_mother(tag, c0, shell_m):
    root = bpy.data.objects.new(f'Mother{tag}', None); C_MIC.objects.link(root); root.location = c0
    tilt = bpy.data.objects.new(f'Mother{tag}_Tilt', None); C_MIC.objects.link(tilt); tilt.parent = root
    tilt.rotation_mode = 'QUATERNION'; tilt.rotation_quaternion = V((0, 0, 1)).rotation_difference(D)
    spin = bpy.data.objects.new(f'Mother{tag}_Spin', None); C_MIC.objects.link(spin); spin.parent = tilt
    sh = vx.sphere_mesh(f'Mother{tag}_Shell', RM, 64, 32, C_MIC, shell_m); sh.parent = spin
    ce, info = vx.cells_mesh(f'Mother{tag}_Cells', RM, 1300, 0.019, C_MIC, mcell, jitter=0.004, seed=7); ce.parent = spin
    ds = []
    for i, off in enumerate(DOFF):
        dp, dsh, dce, _ = vx.colony(f'D{tag}{i}', RD, 170, 0.010, C_MIC, dshell, dcell, parent=root, seed=20 + i)
        dp.location = off
        gs = []
        for j, go in enumerate(GOFF[:3 if i else 3]):
            r = RG * (1.25 if (i == 0 and j == 0) else 1.0)
            gp, gsh, gce, _ = vx.colony(f'G{tag}{i}_{j}', r, 40, 0.0085, C_MIC, gshell, gcell, parent=dp, seed=100 + i * 7 + j)
            gp.location = go * (1.0 if j else 0.9)
            gs.append(gp)
        ds.append((dp, gs))
    return root, tilt, spin, sh, ce, info, ds

MA = make_mother('A', MC0, mshell); MBm = make_mother('B', MB0, mshellB)
rootA, tiltA, spinA, shA, ceA, infoA, dsA = MA
rootB, tiltB, spinB, shB, ceB, infoB, dsB = MBm
vx.spin(spinA, 1, FEND, (0, 0, 1), 14, ease_end=(1100, 1180))
vx.spin(spinB, 1, FEND, (0, 0, 1), 14)
for i, (dp, gs) in enumerate(dsA + dsB):
    vx.spin(dp, 1, FEND, (0.3, 0.2, 1), 22 if i % 2 else -18)

# --- A: growth. hero daughter 0.5->1 (S2 f150-260), others 0.5->1 (f300-700); hero's grandbaby by division (S3), others grow f520-760
HERO, HG = dsA[0][0], dsA[0][1][0]
for i, (dp, gs) in enumerate(dsA):
    if i == 0: vx.key_scale(dp, 1, 0.5); vx.key_scale(dp, 150, 0.5); vx.key_scale(dp, 262, 1.0)
    else: vx.key_scale(dp, 1, 0.5); vx.key_scale(dp, 300 + i * 20, 0.5); vx.key_scale(dp, 640 + i * 10, 1.0)
    for j, g in enumerate(gs):
        if i == 0 and j == 0: vx.key_scale(g, 1, 0.0); vx.key_scale(g, 612, 0.0); vx.key_scale(g, 640, 1.0)
        else: vx.key_scale(g, 1, 0.0); vx.key_scale(g, 520 + 15 * j + 6 * i, 0.0); vx.key_scale(g, 700 + 15 * j + 6 * i, 1.0)
# the dividing cell (1 -> 2 -> 4 -> 8), inside the hero daughter at the hero grandbaby's spot
divm = vx.cell_mat('Divide_Cell', '#b6ff3a', 1.6)
cube = [V((x, y, z)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
steps = {535: [V()] * 8, 560: [V((-1, 0, 0))] * 4 + [V((1, 0, 0))] * 4,
         585: [V((-1, -1, 0)), V((-1, -1, 0)), V((-1, 1, 0)), V((-1, 1, 0)), V((1, -1, 0)), V((1, -1, 0)), V((1, 1, 0)), V((1, 1, 0))],
         605: cube}
rad = {535: 0.05, 560: 0.04, 585: 0.032, 605: 0.026}
DIV = []
for k in range(8):
    o = vx.sphere_mesh(f'Divide{k}', 1.0, 20, 10, C_MIC, divm); o.parent = HERO; o.location = GOFF[0] * 0.9
    vx.key_scale(o, 1, 0.0); vx.key_scale(o, 520, 0.0)
    for f, pos in steps.items():
        r = rad[f]; off = pos[k] * (r * 1.0)
        vx.key_loc(o, f, GOFF[0] * 0.9 + off); vx.key_scale(o, f, r)
        vx.key_loc(o, f + 10, GOFF[0] * 0.9 + off); vx.key_scale(o, f + 10, r)
    vx.key_scale(o, 616, 0.026); vx.key_scale(o, 632, 0.0)
    DIV.append(o)

# --- A: crowd toward the pole, bulge, tear, release
POLE_L = D * 0.60
for i, (dp, gs) in enumerate(dsA):
    off = DOFF[i]
    vx.key_loc(dp, 1, off); vx.key_loc(dp, 1030, off)
    crowd = off.lerp(POLE_L, 0.55 if i == 0 else 0.28)
    if crowd.length + RD > 0.93: crowd = crowd.normalized() * (0.93 - RD)
    vx.key_loc(dp, 1180, crowd)
    # release: out through the opening, fanning out (staggered)
    f0 = 1196 + i * 9
    vx.key_loc(dp, f0, crowd)
    side = V((random.Random(i).uniform(-1, 1), random.Random(i + 50).uniform(-1, 1), random.Random(i + 90).uniform(-1, 1)))
    side = (side - side.project(D)).normalized()
    if i == 0: side = (V((0, -1, 0)) - V((0, -1, 0)).project(D)).normalized()
    exitp = D * (1.25 + 0.05 * i) + side * 0.15
    vx.key_loc(dp, f0 + 36, exitp)
    vx.key_loc(dp, f0 + 270, D * (2.2 + 0.12 * i) + side * (1.1 + 0.15 * (i % 3)))
# shell bulge + rim flare (shape keys), tear threshold (custom prop)
def shape_keys_shell(sh):
    sh.shape_key_add(name='Basis'); kb1 = sh.shape_key_add(name='bulge'); kb2 = sh.shape_key_add(name='flare')
    Dl = V((0, 0, 1))
    for i, v in enumerate(sh.data.vertices):
        n = v.co.normalized(); c = n.z
        b = max(0.0, (c - 0.6) / 0.4) ** 2
        kb1.data[i].co = v.co + n * 0.14 * b
        fl = max(0.0, (c - 0.05) / 0.95)
        kb2.data[i].co = v.co + n * 0.55 * fl ** 1.5 + V((n.x, n.y, 0)) * 0.35 * fl
    return kb1, kb2
kb1, kb2 = shape_keys_shell(shA)
for f, b, fl in ((1, 0, 0), (1140, 0, 0), (1182, 1, 0), (1192, 0.6, 0.15), (1230, 0, 0.85), (1300, 0, 1.0)):
    kb1.value = b; kb1.keyframe_insert('value', frame=f); kb2.value = fl; kb2.keyframe_insert('value', frame=f)
shA['tear'] = 1.5
for f, v in ((1, 1.5), (1186, 1.5), (1190, 0.92), (1205, 0.55), (1235, 0.12), (1300, -0.05)):
    shA['tear'] = v; shA.keyframe_insert('["tear"]', frame=f)
# cells: bands by angle from the pole fly off in sequence and fade (scale down)
ceA.shape_key_add(name='Basis')
bands = [(0.92, 1190), (0.75, 1198), (0.55, 1208), (0.3, 1220), (0.05, 1236)]
prev = 2.0
for bi, (thr, fb) in enumerate(bands):
    k = ceA.shape_key_add(name=f'band{bi}'); rnd = random.Random(bi)
    for (dd, c, i0, i1) in infoA:
        if thr < dd.z <= prev:
            out = V((dd.x, dd.y, 0)) * 0.5 + dd * (0.45 + rnd.uniform(0, 0.4))
            newc = c + out
            for vi in range(i0, i1):
                k.data[vi].co = newc + (ceA.data.vertices[vi].co - c) * 0.15
    prev = thr
    k.value = 0; k.keyframe_insert('value', frame=1); k.keyframe_insert('value', frame=fb)
    k.value = 1; k.keyframe_insert('value', frame=fb + 30)
# hide the opened mother's remains once the camera has left them (S9+ uses mother B)
# bubbles from the opening
bm_ = vx.shell_mat('Bubble', '#eaffff', '#ffffff', alpha=0.05, rim=2.2)
for k in range(8):
    rr = random.Random(300 + k)
    b = vx.sphere_mesh(f'Bubble{k}', 0.025 + rr.uniform(0, 0.03), 16, 8, C_MIC, bm_); b.parent = rootA
    p0 = D * 0.95 + V((rr.uniform(-0.2, 0.2), rr.uniform(-0.2, 0.2), rr.uniform(-0.2, 0.2)))
    vx.key_scale(b, 1, 0); vx.key_scale(b, 1188 + k * 3, 0); vx.key_scale(b, 1194 + k * 3, 1)
    vx.key_loc(b, 1188 + k * 3, p0); vx.key_loc(b, 1330, p0 + D * 1.2 + V((0, 0, 0.8 + rr.uniform(0, 0.5))))
# B: everything full-grown, intact
for i, (dp, gs) in enumerate(dsB):
    dp.location = DOFF[i]
    for g in gs: g.scale = (1, 1, 1)

# ================= DEVICES: rings + tags (billboards facing the camera)
cam_data = bpy.data.cameras.new('Cam'); CAM = bpy.data.objects.new('Cam', cam_data); sc.collection.objects.link(CAM); sc.camera = CAM
FONT = bpy.data.fonts.load(os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf'))
PLATE = {'#ffd21f': '#d99a00', '#22e6ff': '#0a86b8', '#ff3fd2': '#c3149a', '#ffb020': '#c97a00'}
def ring_dev(name, target, r_world, col, on_off, label=None, label_side=1, label_col=None, tag_scale=1.0, front=0.05, tag_xy=None):
    piv = bpy.data.objects.new(name, None); C_DEV.objects.link(piv)
    cl = piv.constraints.new('COPY_LOCATION'); cl.target = target
    tt = piv.constraints.new('TRACK_TO'); tt.target = CAM; tt.track_axis = 'TRACK_Z'; tt.up_axis = 'UP_Y'
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.03, major_segments=72, minor_segments=8)
    t = bpy.context.object; t.name = name + '_Ring'; link_to(t, C_DEV); t.parent = piv
    t.data.materials.append(emit_mat(name + '_M', col, 2.6)); t.visible_shadow = False
    if label:
        tagp = bpy.data.objects.new(name + '_TagPiv', None); C_DEV.objects.link(tagp); tagp.parent = piv
        # tag above the ring (side 0) or upper-right (side 1); size independent of the ring radius (scaled by tag_scale)
        if label_side == 0: tagp.location = (0, r_world * 1.0 + 0.22 * tag_scale, front)
        else: tagp.location = (r_world * 0.75 * label_side, r_world * 0.95 + 0.12 * tag_scale, front)
        if tag_xy: tagp.location = (tag_xy[0], tag_xy[1], front)
        bpy.ops.object.text_add(); tx = bpy.context.object; tx.name = name + '_Tag'; link_to(tx, C_DEV)
        tx.data.body = label; tx.data.font = FONT; tx.data.size = 0.2 * tag_scale; tx.data.align_x = 'CENTER'; tx.data.align_y = 'CENTER'
        tx.data.materials.append(emit_mat(name + '_TM', '#ffffff', 2.2)); tx.parent = tagp; tx.location = (0, 0, 0.01)
        pl = mat_basic(name + '_PM', PLATE.get(col, col), rough=0.5, emit=0.9)
        bpy.ops.mesh.primitive_plane_add(size=1); p = bpy.context.object; p.name = name + '_Plate'; link_to(p, C_DEV); p.parent = tagp
        p.scale = ((0.155 * len(label) + 0.14) * tag_scale, 0.30 * tag_scale, 1); p.data.materials.append(pl)
        p.visible_shadow = False; tx.visible_shadow = False
        vx.key_scale(tagp, 1, 0)
        for a, b in on_off:
            vx.key_scale(tagp, a + 2, 0); vx.key_scale(tagp, a + 7, 1.15); vx.key_scale(tagp, a + 11, 1.0); vx.key_scale(tagp, b - 6, 1.0); vx.key_scale(tagp, b, 0)
    vx.key_scale(t, 1, 0)
    for a, b in on_off:
        vx.key_scale(t, a, 0); vx.key_scale(t, a + 5, r_world * 1.18); vx.key_scale(t, a + 9, r_world)
        vx.key_scale(t, b - 6, r_world); vx.key_scale(t, b, 0)
    return piv, t
# v202 (director audit): NO label pills, NO rings. On the VO word, THAT generation's own outline glows neon in its own colour
# (custom property 'glow' on the shell, read by the shell material), fading in/out over ~0.2-0.3 s.
OB = bpy.data.objects
def glow(name, spans, ramp=14):
    o = OB[name]; o['glow'] = 0.0; o.keyframe_insert('["glow"]', frame=1)
    for a_, b_ in spans:
        for f_, v_ in ((a_, 0.0), (a_ + ramp, 1.0), (b_ - ramp, 1.0), (b_, 0.0)):
            o['glow'] = v_; o.keyframe_insert('["glow"]', frame=f_)
glow('DA0_Shell', [(140, 214), (356, 430), (818, 1016), (1275, 1350)])            # "smaller version", "baby", S5, "babies"
glow('GA0_0_Shell', [(620, 646), (800, 1016), (1401, 1458)])                      # the new grandbaby, S5, "babies of their own"
for j in (1, 2): glow(f'GA0_{j}_Shell', [(1403 + 3 * j, 1458)])
glow('MotherA_Shell', [(836, 1016), (1149, 1188)])                                # S5, "the mother's body"
for i in range(1, 8): glow(f'DA{i}_Shell', [(1275 + 3 * i, 1350)])                # all the babies on "babies"
glow('MotherB_Shell', [(1470, 1552)]); glow('DB0_Shell', [(1480, 1552)]); glow('GB0_0_Shell', [(1490, 1552)])   # S9 recap
# ================= monitor card flip on "grandmother" (f1557+): screen 0 (nested, MOTHER) -> screen 2 (GRANDMA)
s_nested, s_crowd, s_gma = screens
def show_only(o, ranges): show_ranges(o, ranges, FEND)
show_only(s_nested, [(1, 1023), (1147, 1566)])
show_only(s_crowd, [(1024, 1146)])
show_only(s_gma, [(1567, FEND)])
# hard swap on f1567 (a rotating card showed the black bezel = a black panel); the new screen pops 4 % and settles
for f, k in ((1567, 1.05), (1571, 1.0)):
    s_gma.scale = (k, k, 1); s_gma.keyframe_insert('scale', frame=f)

# ================= CAMERA
exec(open(os.path.join(HERE, 'camera.py')).read())

# ================= render settings + save
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.cycles.samples = 64; sc.cycles.use_adaptive_sampling = True; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 4
sc.cycles.transparent_max_bounces = 32; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5; sc.render.motion_blur_position = 'START'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.0
w = bpy.data.worlds.new('LabWorld'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (*srgb('#bfe6ea'), 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.5
sc.render.fps = 60; sc.frame_start, sc.frame_end = 1, FEND
sc.render.image_settings.file_format = 'PNG'
sc['FEND'] = FEND
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT)
