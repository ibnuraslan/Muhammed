"""LoadedGloves v201 stage 2: the film.  blender -b set.blend --python film.py -- ASSETS_DIR WORK_DIR OUT.blend
Characters (MAIN father, YOUNG son, SECOND cheater, OLDER trainer), gloves, props, performance per shot (frames from the VO),
then devices.py (highlights, grade) and camera.py (the one camera + render settings + save)."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hlib import *
from chars import *
A = sys.argv[sys.argv.index('--') + 1:]
AS, WK, OUT = os.path.abspath(A[0]), os.path.abspath(A[1]), os.path.abspath(A[2])
GLB = os.path.join(AS, 'glb'); PH = os.path.join(AS, 'ph')
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
FEND = 2825
rnd = random.Random(331)
sc = bpy.context.scene; vl = bpy.context.view_layer; OB = bpy.data.objects
sc.frame_start, sc.frame_end = 1, FEND
V = Vector
CZ = sc['CZ']; NW = V(sc['NW']); CL = V(sc['CL']); TT = sc['TT']; TABLE_C = V(sc['TABLE_C']); HOOK = V(sc['HOOK'])
ROPE_Z = list(sc['rope_z'])
C_CH = coll('CHAR'); C_FX = coll('FX'); C_DEV = coll('DEVICES'); C_PROP = coll('PROPS')
AWAY = (0, 200, 0)
# shots (first frame of each; the plan's table)
SH = {1: (1, 180), 2: (181, 342), 3: (343, 526), 4: (527, 784), 5: (785, 947), 6: (948, 1056), 7: (1057, 1145), 8: (1146, 1315),
      9: (1316, 1594), 10: (1595, 1815), 11: (1816, 2114), 12: (2115, 2374), 13: (2375, FEND)}

# ================================================================== characters
mroot, mrig, mbody = append_char(f'{WK}/main_rig.blend', 'Main', C_CH); main_look()
yroot, yrig, ybody = append_char(f'{WK}/young_rig.blend', 'Young', C_CH); skin_look(ybody)
sroot, srig, sbody = append_char(f'{WK}/second_rig.blend', 'Second', C_CH); skin_look(sbody)
oroot, orig, obody = append_char(f'{WK}/older_rig.blend', 'Older', C_CH); skin_look(obody)
recolour_region(sbody, '#C0202A', '#6E1626', tol=0.03)   # hoodie hue 0.98-1.00 sat 0.8-0.9; skin hue 0.04-0.06 is left alone          # SECOND: bright-red hoodie -> maroon (brief)
CH = {'M': (mroot, mrig, mbody, 1.78), 'Y': (yroot, yrig, ybody, 1.75), 'S': (sroot, srig, sbody, 1.80), 'O': (oroot, orig, obody, 1.70)}
IK = {k: add_ik(v[1], C_CH, k) for k, v in CH.items()}

# root placements: per character a list of (frame, x, y, z, yaw)
PL = {k: [] for k in CH}
def at(k, f, x, y, z, yaw): PL[k].append((f, x, y, z, yaw))
def loc_of(k, f):
    ks = [p for p in sorted(PL[k]) if p[0] <= f]
    return ks[-1] if ks else sorted(PL[k])[0]
def Wc(k, f, local):
    """character-local (x fwd, y left, z up) -> world, using the placement active at frame f"""
    _, x, y, z, yaw = loc_of(k, f); c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    lx, ly, lz = local
    return V((x + c * lx - s * ly, y + s * lx + c * ly, z + lz))
def to_local(k, f, w):
    _, x, y, z, yaw = loc_of(k, f); c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    dx, dy = w.x - x, w.y - y
    return V((c * dx + s * dy, -s * dx + c * dy, w.z - z))

# ---------------- placements (teleports at shot boundaries, CONSTANT)
FX_ = (0.47, 0.30); FS_ = (-0.47, 0.30)                      # fight spots: YOUNG faces -X (his bruised left cheek toward the father, south), SECOND faces +X
at('Y', 1, FX_[0], FX_[1], CZ, 180)
at('S', 1, FS_[0], FS_[1], CZ, 0)
at('M', 1, *AWAY, 0); at('O', 1, *AWAY, 0)
at('M', 343, -0.15, -3.56, 0.0, 90)                          # ringside, facing the ring (+Y), palms on the apron
at('Y', 785, *AWAY, 0)                                       # S05: the son is out of shot (in his corner)
at('S', 785, 0.55, -2.70, CZ, -90)                           # SECOND at the south ropes, facing the father (-Y)
at('O', 785, 1.75, -1.55, CZ, -120)                          # OLDER behind him, cheering
at('M', 785, -2.10, -3.66, 0.0, 0)                           # MAIN starts west along the ringside (runs +X)
at('M', 948, 0.55, -3.70, 0.0, 90)                           # MAIN under SECOND's glove
at('S', 1146, *AWAY, 0); at('O', 1146, *AWAY, 0)
at('M', 1146, TABLE_C.x - 0.05, TABLE_C.y + 0.50, 0.0, -90)   # v206 S08: MAIN at the officials' table, the glove in his hands
at('M', 1316, TABLE_C.x - 0.05, TABLE_C.y + 0.62, 0.0, -90)  # behind the officials' table, facing -Y (the table + camera)
at('M', 1595, -2.04, -2.80, CZ, 152)                          # v202: standing at his son's right side, leaning in (inside the ring)
at('Y', 1595, -2.62, -2.62, CZ, 45)                           # on the stool, facing the ring centre
at('M', 2115, *AWAY, 0); at('Y', 2115, *AWAY, 0)
at('M', 2447, -2.04, -2.80, CZ, 152); at('Y', 2447, -2.62, -2.62, CZ, 45)   # v206 ending: back in the corner, father and son
at('S', 2115, CL.x - 0.35, CL.y + 2.85, 0.0, -90)             # on the cot, facing the bars (-Y)
at('O', 2115, CL.x + 0.32, CL.y + 2.85, 0.0, -96)            # on the bare mattress (blanket folded at the foot end)            # trainer on the cot end
for k in CH:
    root = CH[k][0]
    for f, x, y, z, yaw in sorted(PL[k]):
        root.location = (x, y, z); root.rotation_euler = (0, 0, math.radians(yaw))
        root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
    for fc in iter_fcurves(root.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
# MAIN's rush (S05): root moves +X along the ringside 891 -> 947 (eased), torso bob + arm swing below
mr = mroot
for f, x in ((891, -2.10), (905, -1.55), (925, -0.45), (940, 0.30), (947, 0.42)):
    mr.location = (x, -3.70, 0); mr.rotation_euler = (0, 0, math.radians(0 if f < 940 else 60))
    mr.keyframe_insert('location', frame=f); mr.keyframe_insert('rotation_euler', frame=f)
for fc in iter_fcurves(mr.animation_data.action):
    for kp in fc.keyframe_points:
        if 891 <= kp.co.x < 947: kp.interpolation = 'BEZIER'

# ---------------- gloves (Child Of the hand bones, no gap)
GL = {}
for k, col, vm in (('Y', '#D01E28', 1.0), ('S', '#7A1424', 0.42)):
    rig = CH[k][1]
    hsft = 0.0 if k == 'Y' else -0.025
    gR = load_glove(f'{GLB}/gloveR.glb', f'Glove{k}_R', C_CH, col, val_mul=vm, hue_shift=hsft)
    gL = load_glove(f'{GLB}/gloveL.glb', f'Glove{k}_L', C_CH, col, val_mul=vm, hue_shift=hsft)
    glove_on(gR, rig, 'R', (0, 90, 0)); glove_on(gL, rig, 'L', (0, -90, 0))
    GL[k] = (gR, gL)
    grip(rig, 1, 'R', 'fist'); grip(rig, 1, 'L', 'fist')
GLOVE_LEN = 0.30; TIP = 0.20                                     # glove tip = wrist + 0.20 along the hand

# ================================================================== performance helpers
def H(k): return CH[k][3]
def key_arm(k, side, f, local_wrist, local_pole=None, infl=1.0):
    h = H(k); sg = 1 if side == 'L' else -1
    lp = local_pole or (-0.30, sg * 0.65, 0.45 * h)
    key_ik(IK[k], side, f, Wc(k, f, local_wrist), (0, 0, 0), Wc(k, f, lp), infl, 0.0)
def key_arm_w(k, side, f, wrist_w, pole_w, infl=1.0):
    key_ik(IK[k], side, f, wrist_w, (0, 0, 0), pole_w, infl, 0.0)
def arms_free(k, f):
    for s in ('L', 'R'):
        tgt, po, ik, cr = IK[k][s]; ik.influence = 0.0; ik.keyframe_insert('influence', frame=f); cr.influence = 0; cr.keyframe_insert('influence', frame=f)
def pose(k, f, **bones):
    key_pose(CH[k][1], f, {b.replace('_', ''): v for b, v in bones.items()})
def look(k, f, target_w, tilt=0.0, share=0.45, extra_pitch=0.0):
    """turn neck+head so the face looks at target_w (yaw + pitch split between neck and head)"""
    lt = to_local(k, f, target_w); hz = 0.88 * H(k)
    yaw = math.degrees(math.atan2(lt.y, max(0.05, lt.x))); dist = math.hypot(lt.x, lt.y)
    pitch = math.degrees(math.atan2(hz - lt.z, max(0.1, dist))) + extra_pitch      # + = look down
    yaw = max(-70, min(70, yaw)); pitch = max(-35, min(45, pitch))
    pose(k, f, Neck=(pitch * share, yaw * share, tilt * 0.4), Head=(pitch * (1 - share), yaw * (1 - share), tilt * 0.6))
def hips(k, f, dz=0.0, dx=0.0): key_hips(CH[k][1], f, dz, dx)

def stance(k, f, crouch=0.04, lead=12):
    pose(k, f, LeftUpLeg=(lead, 0, 0), RightUpLeg=(-lead * 0.6, 0, 0), LeftLeg=(-14, 0, 0), RightLeg=(-16, 0, 0),
         LeftFoot=(2, 0, 0), RightFoot=(8, 0, 0))
    hips(k, f, -crouch)
def stand(k, f, lean=0.0):
    pose(k, f, LeftUpLeg=(0, 0, 0), RightUpLeg=(0, 0, 0), LeftLeg=(-3, 0, 0), RightLeg=(-3, 0, 0), LeftFoot=(0, 0, 0), RightFoot=(0, 0, 0))
    hips(k, f, 0)
def spine(k, f, fwd=0.0, turn=0.0, tilt=0.0):
    pose(k, f, Spine=(fwd * 0.35, turn * 0.3, tilt * 0.3), Spine1=(fwd * 0.35, turn * 0.35, tilt * 0.35), Spine2=(fwd * 0.3, turn * 0.35, tilt * 0.35))
SIT_LIFT = 0.065
CELL_LIFT = {'S': 0.03, 'O': 0.068}
CELL_KNEE = {'S': -78, 'O': -80}
CELL_THIGH = {'S': 84, 'O': 78}                # searched: 0 seat crossings, feet on the floor
CELL_FOOT = {'S': 4, 'O': 16}                   # measured: seat on the mattress, 0 crossings, feet on the floor
def sit(k, f, seat_h, fwd=18.0, lift=None, knee=-88, thigh=84, foot=4, thigh_r=None):
    """seated on a surface seat_h above the root plane: hips joint 0.10 above the seat, thighs forward, shins down"""
    rig = CH[k][1]; hz = rig.data.bones[P + 'Hips'].head_local.z
    pose(k, f, LeftUpLeg=(thigh, 0, -4), RightUpLeg=(thigh if thigh_r is None else thigh_r, 0, 4), LeftLeg=(knee, 0, 0), RightLeg=(knee, 0, 0), LeftFoot=(foot, 0, 0), RightFoot=(foot, 0, 0))
    hips(k, f, seat_h + 0.10 + (SIT_LIFT if lift is None else lift) - hz, -0.02)          # SEATING RULE: buttocks/thighs on top of the seat (measured 3-6 cm sink at +0.10)
    spine(k, f, fwd)
def crouch(k, f):
    rig = CH[k][1]
    pose(k, f, LeftUpLeg=(105, 0, -10), RightUpLeg=(70, 0, 8), LeftLeg=(-125, 0, 0), RightLeg=(-142, 0, 0), LeftFoot=(-12, 0, 0), RightFoot=(8, 0, 0))
    hips(k, f, -0.42, -0.06)          # squat on his feet (no kneeling): both feet on the canvas

# face shorthand (MAIN only has face keys)
FB = []
def face(f, name, ramp=8): FB.append((f, name, ramp))
BL = []

# ================================================================== S01-S02: the fight (YOUNG vs SECOND), frames 1-342
def head_w(k, f, fwd=0.10, up=0.10, side=0.0):
    """world point on k's head: head bone base + up along the head bone, then fwd/side (character's left = +side) in the root frame"""
    rig = CH[k][1]; sc.frame_set(f)
    hb = rig.pose.bones[P + 'Head']; m = rig.matrix_world @ hb.matrix
    return (rig.matrix_world @ hb.head) + (m.to_3x3().normalized() @ V((0, up, 0))) + (CH[k][0].matrix_world.to_3x3() @ V((fwd, side, 0)))
def glove_hit_wrist(k_att, side_att, k_tgt, tgt_glove, f, gap=0.01):
    """wrist so the attacker's glove tip meets the target's guard glove (glove on glove)"""
    sc.frame_set(f)
    gw = tgt_glove.matrix_world @ V((0, 0, 0.17))
    sh = CH[k_att][1].matrix_world @ CH[k_att][1].pose.bones[P + ('LeftArm' if side_att == 'L' else 'RightArm')].head
    d = gw - sh; d.normalize()
    return gw - d * (TIP + 0.06 + 0.06 + gap)
def hit_wrist(k_att, k_tgt, f, side_on_face, gap=0.012):
    """wrist position so the glove tip just touches the target's face (cheek side: +1 = target's left)"""
    sc.frame_set(f)
    face_pt = head_w(k_tgt, f, fwd=0.075, up=0.06, side=0.075 * side_on_face)
    sh = CH[k_att][1].matrix_world @ CH[k_att][1].pose.bones[P + ('RightArm' if True else 'LeftArm')].head
    d = (face_pt - sh); d.z *= 0.6; d.normalize()
    return face_pt - d * (TIP + 0.055 + gap)

# base stances (keys at shot starts so later shots can re-key)
for f in (1, 180, 342):
    stance('Y', f); stance('S', f, crouch=0.05, lead=14)
    spine('Y', f, 10); spine('S', f, 12)
# bounce (both boxers, every 10 f, ±1.4 cm) through S01-S02 except during the slow-mo windows
for f in range(1, 343, 10):
    if f < 40 or 186 <= f <= 236: continue
    for k, ph in (('Y', 0.0), ('S', 1.7)):
        hips(k, f, -0.045 + 0.014 * math.sin(f * 0.16 + ph))
G_LOC = {'L': (0.30, 0.13, 0.79), 'R': (0.24, -0.14, 0.775)}            # guard (wrist, fraction of height for z)
def guard(k, f, cover=False):
    h = H(k)
    for s in ('L', 'R'):
        x, y, z = G_LOC[s]
        if cover: x, y, z = 0.32, 0.10 if s == 'L' else -0.10, 0.82       # high guard (covers up, face still visible between the gloves)
        if k == 'Y' and not cover: x, y, z = (0.26, 0.17 if s == 'L' else -0.17, 0.70)
        key_arm(k, s, f, (x, y, z * h))
# ---- YOUNG: takes the hit at f1 (mid-impact), head snaps right/back in slow motion to f40, staggers, guards
guard('Y', 1); guard('S', 1)
# SECOND's right cross is ON the face at f1 (hook in frame 1), follows through to f30, retracts by f55
sc.frame_set(1)
w_hit = hit_wrist('S', 'Y', 1, +1)
key_arm_w('S', 'R', 1, w_hit, Wc('S', 1, (-0.2, -0.7, 0.9)))
key_arm_w('S', 'R', 20, w_hit + V((-0.06, 0.0, 0.0)), Wc('S', 20, (-0.2, -0.7, 0.9)))
guard('S', 55)
pose('Y', 1, Neck=(0, 0, 0), Head=(0, 0, 0)); spine('Y', 1, 10)
pose('Y', 30, Neck=(-6, -16, -8), Head=(-8, -22, -12)); spine('Y', 30, -4, -12, -6)
pose('Y', 55, Neck=(4, -8, -3), Head=(6, -10, -4)); spine('Y', 55, 14, -6, 0)
guard('Y', 30, cover=False); guard('Y', 60, cover=True)
pose('Y', 80, Neck=(3, 0, 0), Head=(5, 2, 0)); spine('Y', 80, 12)
# SECOND: chin tucked, eyes on the son; f67 his face (determined), combo jab-jab-hook f120-175 on the son's guard + cheek
pose('S', 1, Neck=(8, 0, 0), Head=(6, 0, 0))
pose('S', 66, Neck=(9, 2, 0), Head=(7, 4, 2)); pose('S', 100, Neck=(10, -3, 0), Head=(8, -4, -2))
for f in (62, 112):     # f67-116 his face reads: gloves a little lower, chin up
    h = H('S'); key_arm('S', 'L', f, (0.27, 0.19, 0.70 * h)); key_arm('S', 'R', f, (0.22, -0.20, 0.69 * h))
pose('S', 64, Neck=(2, 2, 0), Head=(0, 4, 2)); pose('S', 112, Neck=(3, -3, 0), Head=(1, -4, -2))
JAB = [(122, 'L'), (140, 'L'), (162, 'R')]
for fj, s in JAB:
    h = H('S')
    key_arm('S', s, fj - 7, G_LOC[s][:2] + (G_LOC[s][2] * h,))
    if s == 'L':     # jab lands on YOUNG's high guard (glove on glove)
        key_arm_w('S', s, fj, glove_hit_wrist('S', s, 'Y', GL['Y'][0], fj), Wc('S', fj, (-0.2, 0.7, 0.9)))
    else:            # hook to the cheek
        key_arm_w('S', s, fj, hit_wrist('S', 'Y', fj, +1), Wc('S', fj, (-0.1, -0.8, 1.1)))
    key_arm('S', s, fj + 9, G_LOC[s][:2] + (G_LOC[s][2] * h,))
    spine('S', fj, 16, 14 if s == 'R' else -8)
    spine('S', fj + 10, 12)
guard('Y', 118, cover=True)
for fj in (122, 140):
    pose('Y', fj + 2, Neck=(10, 3, 0), Head=(8, 4, 0)); spine('Y', fj + 2, 6, 3); spine('Y', fj + 10, 12)
pose('Y', 162, Neck=(2, 0, 0), Head=(3, 0, 0))
pose('Y', 172, Neck=(-6, -14, -8), Head=(-6, -20, -10)); spine('Y', 172, 2, -10, -5)
guard('Y', 166, cover=False)
# ---- S02: one heavy hook in 0.3x slow motion (wind-up 181-192, impact f196, follow-through to f236)
guard('Y', 182); pose('Y', 182, Neck=(3, 0, 0), Head=(4, 0, 0)); spine('Y', 182, 10)
h = H('S')
key_arm('S', 'R', 181, (0.12, -0.32, 0.80 * h), (-0.3, -0.8, 0.95 * h))
spine('S', 181, 10, -18)
w196 = hit_wrist('S', 'Y', 196, +1)
key_arm_w('S', 'R', 196, w196, Wc('S', 196, (-0.05, -0.9, 1.15)))
spine('S', 196, 16, 22)
key_arm_w('S', 'R', 226, w196 + V((-0.05, -0.06, -0.02)), Wc('S', 226, (-0.05, -0.9, 1.1)))
spine('S', 226, 14, 26)
guard('S', 246); spine('S', 246, 12)          # follow-through, then back to guard (out of the son's close-up)
pose('Y', 196, Neck=(2, 0, 0), Head=(3, 0, 0)); spine('Y', 196, 10)
pose('Y', 236, Neck=(-8, -10, -12), Head=(-10, -12, -16)); spine('Y', 236, -6, -10, -10)   # snap: tilt more, turn less (face stays readable)
guard('Y', 236, cover=False)
key_arm('Y', 'L', 262, (0.24, 0.18, 0.64 * H('Y'))); key_arm('Y', 'R', 262, (0.24, -0.18, 0.64 * H('Y')))
pose('Y', 262, Neck=(3, 8, -4), Head=(4, 12, -6)); spine('Y', 262, 12, 4, -2)       # hurt, hunched, face turned to the camera side
pose('Y', 300, Neck=(4, 10, -2), Head=(5, 14, -2)); spine('Y', 300, 12, 5, 0)
pose('Y', 342, Neck=(3, 6, 0), Head=(4, 8, 0))
# S03-S04: the fight continues behind the father (son covering up, SECOND punching), 343-784
for f in range(343, 785, 12):
    for k, ph in (('Y', 0.0), ('S', 1.7)):
        hips(k, f, -0.05 + 0.012 * math.sin(f * 0.16 + ph))
for fj, s in ((380, 'L'), (404, 'R'), (440, 'L'), (470, 'R'), (520, 'L'), (560, 'R'), (610, 'L'), (650, 'R'), (700, 'L'), (740, 'R')):
    h = H('S')
    key_arm('S', s, fj - 6, G_LOC[s][:2] + (G_LOC[s][2] * h,))
    key_arm_w('S', s, fj, glove_hit_wrist('S', s, 'Y', GL['Y'][0 if s == 'L' else 1], fj, gap=0.06), Wc('S', fj, (-0.2, 0.7 if s == 'L' else -0.7, 0.9)))
    key_arm('S', s, fj + 9, G_LOC[s][:2] + (G_LOC[s][2] * h,)); spine('S', fj, 15, 10 if s == 'R' else -8); spine('S', fj + 10, 12)
    pose('Y', fj + 2, Neck=(5, -4, 0), Head=(4, -6, 0)); spine('Y', fj + 2, 13, -4); spine('Y', fj + 9, 10)
guard('Y', 343); guard('Y', 784); guard('S', 784)

# ================================================================== S03-S04: MAIN at ringside (343-784)
APRON_Y = -3.36                                                   # apron edge (south)
def palms_on_apron(f, lean=8.0):
    for s, dx in (('L', 0.17), ('R', -0.17)):
        w = V((mroot_x(f) + dx * -1.0 * (1 if s == 'L' else 1), APRON_Y + 0.07, CZ + 0.045))
        w = Wc('M', f, (0.26, 0.17 if s == 'L' else -0.17, CZ + 0.045))
        key_arm_w('M', s, f, w, Wc('M', f, (-0.25, 0.55 if s == 'L' else -0.55, 0.9)))
        grip(mrig, f, s, 'flat')
    spine('M', f, lean)
def mroot_x(f): return loc_of('M', f)[1]
stand('M', 343)
for f in (343, 380, 404, 440, 470, 520):
    palms_on_apron(f, 8 if f in (343, 520) else 6)
# flinches on each punch: shoulders + head pull back, eyes wince (face beats)
for fj in (380, 404, 440, 470, 520):
    spine('M', fj + 3, 2, 0, 0); spine('M', fj + 12, 9)
YH = lambda f: Wc('Y', f, (0.05, 0, 1.62))                       # son's face
for f in (343, 380, 420, 470, 526):
    look('M', f, YH(f), tilt=(-3 if f % 2 else 3))
face(343, 'tense', 8); face(381, 'flinch', 5); face(392, 'worried', 10); face(405, 'flinch', 5); face(418, 'worried', 10)
face(441, 'flinch', 5); face(452, 'tense', 10); face(471, 'flinch', 5); face(485, 'worried', 12)
BL += [360, 430, 500]
# S04: suspicious: eyes narrow (f560), head tilts, leans in; f740 points at his son
palms_on_apron(560, 12); palms_on_apron(650, 12)
face(527, 'worried', 10); face(556, 'suspicious', 10); face(590, 'squint', 12); face(626, 'suspicious', 8)
face(660, 'squint', 10); face(700, 'grim', 10); face(722, 'suspicious', 6); face(744, 'angry', 8); face(770, 'determined', 10)
for f, tl in ((527, 0), (560, 6), (600, -4), (640, 5), (690, -3), (720, 0), (760, 2)):
    look('M', f, YH(f), tilt=tl, extra_pitch=-2)
spine('M', 600, 14); spine('M', 700, 13)
BL += [575, 640, 712]
# point: right hand leaves the apron 726 -> points at the son 742-784, left stays
palms_on_apron(724, 12)
key_arm_w('M', 'R', 742, Wc('M', 742, (0.42, -0.12, 1.52)), Wc('M', 742, (0.0, -0.6, 1.0))); grip(mrig, 742, 'R', 'point')
key_arm_w('M', 'R', 784, Wc('M', 784, (0.43, -0.11, 1.55)), Wc('M', 784, (0.0, -0.6, 1.0))); grip(mrig, 784, 'R', 'point')
key_arm_w('M', 'L', 742, Wc('M', 742, (0.26, 0.17, CZ + 0.045)), Wc('M', 742, (-0.25, 0.55, 0.9)))
spine('M', 742, 6, -6)
key_arm_w('M', 'L', 784, Wc('M', 784, (0.26, 0.17, CZ + 0.045)), Wc('M', 784, (-0.25, 0.55, 0.9)))   # hold before the S05 teleport
spine('M', 784, 6, -6); look('M', 784, YH(784), tilt=2, extra_pitch=-2)

# ================================================================== S05: fight ended: SECOND celebrates at the ropes, MAIN rushes (785-947)
for k in ('S', 'O'):
    stand(k, 785)
h = H('S')
key_arm('S', 'L', 785, (0.10, 0.25, 0.80 * h)); key_arm('S', 'R', 785, (0.10, -0.25, 0.80 * h))
for f, up in ((800, 1.18), (830, 1.22), (860, 1.16), (890, 1.21), (920, 1.17)):         # both gloves up, pumping
    key_arm('S', 'L', f, (0.12, 0.24, up * h), (-0.4, 0.8, 0.9 * h)); key_arm('S', 'R', f, (0.12, -0.24, (up + 0.02) * h), (-0.4, -0.8, 0.9 * h))
for f, t in ((800, 8), (830, -10), (860, 6), (890, -6), (920, 0)):
    pose('S', f, Neck=(-6, t * 0.4, 0), Head=(-10, t * 0.6, 0)); spine('S', f, -6, t * 0.5)
ho = H('O')
for f, up in ((790, 1.15), (812, 1.2), (835, 1.14), (858, 1.2), (881, 1.15), (904, 1.19), (930, 1.16)):   # trainer cheering
    key_arm('O', 'L', f, (0.10, 0.30, up * ho), (-0.4, 0.8, 0.9 * ho)); key_arm('O', 'R', f, (0.10, -0.30, up * ho), (-0.4, -0.8, 0.9 * ho))
for f in (790, 835, 881, 930): pose('O', f, Neck=(-8, 0, 0), Head=(-8, 0, 0))
grip(orig, 790, 'L', 'fist'); grip(orig, 790, 'R', 'fist')
# MAIN: 785-890 sees it (still at the apron, head turns), 891-947 rushes (torso pitched, arms swing), then reaches up
stand('M', 785)
for f in (785, 820, 860, 890):
    key_arm_w('M', 'L', f, Wc('M', f, (0.05, 0.22, 0.95)), Wc('M', f, (-0.3, 0.6, 0.9)))
    key_arm_w('M', 'R', f, Wc('M', f, (0.05, -0.22, 0.95)), Wc('M', f, (-0.3, -0.6, 0.9)))
    grip(mrig, f, 'L', 'relaxed'); grip(mrig, f, 'R', 'relaxed')
look('M', 785, Wc('S', 785, (0, 0, 2.3)), 0); look('M', 840, Wc('S', 840, (0, 0, 2.3)), 4)
face(785, 'determined', 10); face(830, 'angry', 10); face(870, 'determined', 8)
def Wm_(f, l):
    sc.frame_set(f); return mroot.matrix_world @ V(l)
for i, f in enumerate(range(891, 948, 7)):        # run cycle (upper body only shows): alternate arm swing, bob, pitch
    sg = 1 if i % 2 else -1
    xl = 0.24 if sg > 0 else 0.02; xr = 0.24 if sg < 0 else 0.02          # swing forward / to the hip, never behind the body
    key_arm_w('M', 'L', f, Wm_(f, (xl, 0.22, 1.08 + 0.08 * (sg > 0))), Wm_(f, (-0.4, 0.6, 0.9)))
    key_arm_w('M', 'R', f, Wm_(f, (xr, -0.22, 1.08 + 0.08 * (sg < 0))), Wm_(f, (-0.4, -0.6, 0.9)))
    grip(mrig, f, 'L', 'fist'); grip(mrig, f, 'R', 'fist')
    hips('M', f, -0.03 + 0.03 * (i % 2))
    spine('M', f, 16, 4 * sg)
    pose('M', f, LeftUpLeg=(30 * sg, 0, 0), RightUpLeg=(-30 * sg, 0, 0), LeftLeg=(-35 - 20 * (sg < 0), 0, 0), RightLeg=(-35 - 20 * (sg > 0), 0, 0))
    pose('M', f, Neck=(-8, 0, 0), Head=(-10, 0, 0))

# ================================================================== S06-S07: the grab + squeeze (948-1145)
stand('M', 947); stand('S', 947); stance('S', 947, 0.02, 4)
# SECOND leans over the top rope and offers his left glove ("handshake"); holds it still 980-1145
h = H('S')
GOFF = Wc('S', 948, (0.50, 0.12, 1.00))        # glove-wrist position over the rope, outside (toward -Y)
spine('S', 948, 22, 6); spine('S', 980, 30, 8); spine('S', 1145, 30, 8)
key_arm('S', 'L', 948, (0.30, 0.22, 1.02 * h), (-0.2, 0.9, 1.0 * h))
key_arm_w('S', 'L', 978, GOFF, Wc('S', 978, (0.0, 0.9, 1.25 * h)))
key_arm_w('S', 'L', 1145, GOFF, Wc('S', 1145, (0.0, 0.9, 1.25 * h)))
key_arm('S', 'R', 948, (0.05, -0.24, 0.62 * h)); key_arm('S', 'R', 1145, (0.05, -0.24, 0.62 * h))
pose('S', 948, Neck=(10, 0, 0), Head=(12, 0, 0)); pose('S', 1060, Neck=(12, -4, 0), Head=(14, -6, 0)); pose('S', 1100, Neck=(16, -2, 0), Head=(14, 0, 0))
# MAIN's right hand rises and closes round the glove (one clean grip): computed from the glove's position at f990
sc.frame_set(990)
gL_S = GL['S'][1]
gm = gL_S.matrix_world; GC = gm @ V((0, 0, 0.17))           # glove body centre (cuff at z=0, fist toward +z)
sc['GC'] = list(GC)
# wrist below/behind the glove so the palm wraps its underside
w_grab = (gm @ V((0, 0, 0.09))) + V((0.0, -0.097, -0.037))
key_arm_w('M', 'R', 948, Wc('M', 948, (0.12, -0.22, 1.10)), Wc('M', 948, (-0.3, -0.6, 0.8)))
grip(mrig, 948, 'R', 'flat')
key_arm_w('M', 'R', 975, w_grab + V((0, -0.06, -0.05)), Wc('M', 975, (-0.2, -0.7, 0.9)))
key_arm_w('M', 'R', 990, w_grab, Wc('M', 990, (-0.2, -0.7, 0.9)))
grip(mrig, 975, 'R', 'flat'); grip(mrig, 990, 'R', 'wrap'); grip(mrig, 1062, 'R', 'wrap'); grip(mrig, 1080, 'R', 'squeeze'); grip(mrig, 1145, 'R', 'squeeze')
key_arm_w('M', 'R', 1145, w_grab, Wc('M', 1145, (-0.2, -0.7, 0.9)))
tgtR = IK['M']['R'][0]
key_arm_w('M', 'L', 948, Wc('M', 948, (0.05, 0.22, 0.95)), Wc('M', 948, (-0.3, 0.6, 0.9)))
key_arm_w('M', 'L', 1145, Wc('M', 1145, (0.08, 0.22, 0.98)), Wc('M', 1145, (-0.3, 0.6, 0.9)))
look('M', 948, GC, 0); look('M', 990, GC, 3); look('M', 1060, GC, -3); look('M', 1100, Wc('S', 1100, (0, 0, 2.5)), 0, extra_pitch=-4)
spine('M', 948, 4); spine('M', 1100, -2)
face(948, 'determined', 8); face(992, 'suspicious', 8); face(1066, 'squint', 6); face(1086, 'wrong', 10); face(1112, 'alarm', 8); face(1132, 'angry', 8)
BL += [1040]
# the dent: a shape key on SECOND's left glove where MAIN's fingers press (S07 squeeze 1062-1085)
gme = gL_S.data
gL_S.shape_key_add(name='Basis', from_mix=False); dent = gL_S.shape_key_add(name='Dent', from_mix=False)
inv = gm.inverted(); press_w = GC + V((0.0, -0.02, -0.06)); pl_ = inv @ press_w
for i, v in enumerate(gme.vertices):
    d = (v.co - pl_).length
    if d < 0.085:
        w = (1 - d / 0.085) ** 2
        dent.data[i].co = v.co + (v.co - pl_).normalized() * 0.0 - v.normal * 0.035 * w
for f, val in ((1062, 0.0), (1082, 1.0), (1145, 1.0)):
    dent.value = val; dent.keyframe_insert('value', frame=f)

# ================================================================== S10-S11: corner (1595-2114): YOUNG on the stool, MAIN crouched beside him
r_, ms_ = import_glb(f'{GLB}/stool.glb', C_PROP, 'StoolRoot', target_size=0.42, axis='z')
stool = bake_root(r_, C_PROP, 'CornerStool')
STOOL_H = stool.dimensions.z
sc.frame_set(1600)
yh_w = Wc('Y', 1600, (-0.06, 0, 0))
stool.location = (yh_w.x, yh_w.y, CZ + STOOL_H / 2); stool.keyframe_insert('location', frame=1)
show_ranges(stool, [(1595, 2114)])
sit('Y', 1595, STOOL_H, fwd=26)
for f in (1595, 1700, 1815, 2004, 2114):
    sit('Y', f, STOOL_H, fwd=26 + (4 if f in (1700, 2004) else 0))
hy = H('Y')
# hands (gloves on to 2004) resting on the thighs; head down, then lifts toward his father at 1760, bowed again
for f in (1595, 1700, 1815, 1900, 2004):
    key_arm('Y', 'L', f, (0.30, 0.13, 0.36 + SIT_LIFT), (0.0, 0.6, 0.6)); key_arm('Y', 'R', f, (0.30, -0.13, 0.36 + SIT_LIFT), (0.0, -0.6, 0.6))
for f, p_, t in ((1595, 22, 4), (1660, 26, -3), (1730, 14, -8), (1780, 8, -12), (1816, -6, -8), (1888, -4, -6), (1950, 14, 4), (2040, 26, 6), (2114, 24, 2)):
    pose('Y', f, Neck=(p_ * 0.5, t * 0.4, 0), Head=(p_ * 0.5, t * 0.6, 0))
# S11 end: gloves are off (lying beside the stool), bare hands on the knees
for f in (2005, 2114):
    key_arm('Y', 'L', f, (0.34, 0.12, 0.38 + SIT_LIFT), (0.0, 0.6, 0.6)); key_arm('Y', 'R', f, (0.34, -0.12, 0.38 + SIT_LIFT), (0.0, -0.6, 0.6))
    grip(yrig, f, 'L', 'relaxed'); grip(yrig, f, 'R', 'relaxed')
for g in GL['Y']:
    key_hide(g, 2005, True)
GY_OFF = []
for i, (gname, side) in enumerate((('gloveL', 'L'), ('gloveR', 'R'))):
    g2 = load_glove(f'{GLB}/{gname}.glb', 'GloveYOff' + side, C_PROP, '#D01E28')
    p0 = Wc('Y', 2010, (0.10, 0.42 if side == 'L' else 0.55, 0.0)); p0.z = CZ + 0.055
    g2.location = p0; g2.rotation_euler = (math.radians(90), 0, math.radians(30 + 25 * i))
    g2.keyframe_insert('location', frame=1); g2.keyframe_insert('rotation_euler', frame=1)
    show_ranges(g2, [(2005, 2114), (2447, FEND)]); GY_OFF.append(g2)
# MAIN stands beside him (v202, director: no near-kneel crouch): a natural lean towards his son, left hand resting on the
# son's right shoulder, right arm relaxed at his side, looking down at his son
def son_shoulder(f):
    sc.frame_set(f); pb = yrig.pose.bones[P + 'RightArm']
    return (yrig.matrix_world @ pb.head) + V((0, 0, 0.075))
for f in (1595, 1700, 1815, 1890, 2004, 2114):
    stand('M', f); spine('M', f, 16, turn=4)
    pose('M', f, LeftUpLeg=(4, 0, -3), RightUpLeg=(-3, 0, 4), LeftLeg=(-6, 0, 0), RightLeg=(-4, 0, 0))
    key_arm_w('M', 'L', f, son_shoulder(f) + (Wc('M', f, (-0.05, 0, 0)) - Wc('M', f, (0, 0, 0))), Wc('M', f, (0.1, 0.7, 0.9)))
    key_arm_w('M', 'R', f, Wc('M', f, (0.06, -0.24, 0.86)), Wc('M', f, (-0.3, -0.6, 1.1)))
    grip(mrig, f, 'L', 'relaxed'); grip(mrig, f, 'R', 'relaxed')
YF = lambda f: Wc('Y', f, (0.1, 0, 1.1))
for f, tl in ((1595, 3), (1650, -4), (1720, 5), (1790, -2)):
    look('M', f, YF(f), tilt=tl)
# S11: he looks down into his son's eyes (the POV shot)
for f, tl in ((1860, 4), (1890, 2), (1960, -4), (2004, 2), (2040, 3), (2100, 0)):
    # v203: during the eye-level close-up (1890-2004) his head stays nearer level (face readable), eyes down to his son
    look('M', f, Wc('Y', f, (0.1, 0, 1.15)), tilt=tl, extra_pitch=-24 if 1880 <= f <= 2004 else 0.0)
face(1595, 'worried', 10); face(1640, 'grief', 14); face(1700, 'sad', 12); face(1760, 'tender', 12); face(1820, 'grief', 12)
face(1900, 'sad', 10); face(1990, 'grief', 14); face(2050, 'grim', 12); face(2090, 'tender', 10)
BL += [1620, 1690, 1770, 1850, 1930, 2020, 2080]

# ================================================================== S09: officials' table (1316-1594): glove under the lamp, MAIN points
GT = load_glove(f'{GLB}/gloveL.glb', 'GloveTable', C_PROP, '#7A1424', val_mul=0.42, hue_shift=-0.025)
GT.location = (TABLE_C.x - 0.05, TABLE_C.y - 0.02, TT + 0.105); GT.rotation_euler = (math.radians(90), 0, math.radians(-20))
GT.keyframe_insert('location', frame=1); GT.keyframe_insert('rotation_euler', frame=1)
show_ranges(GT, [(1146, 1594)])
stand('M', 1316); spine('M', 1316, 10); spine('M', 1400, 16); spine('M', 1594, 14)
GTC = V((TABLE_C.x - 0.05, TABLE_C.y - 0.02, TT + 0.07))
key_arm_w('M', 'L', 1316, Wc('M', 1316, (0.12, 0.22, 0.98)), Wc('M', 1316, (-0.3, 0.6, 0.9)))
key_arm_w('M', 'L', 1594, Wc('M', 1594, (0.12, 0.22, 0.98)), Wc('M', 1594, (-0.3, 0.6, 0.9)))
key_arm_w('M', 'R', 1316, Wc('M', 1316, (0.10, -0.22, 0.98)), Wc('M', 1316, (-0.3, -0.6, 0.9)))
pt_w = GTC + (Wc('M', 1340, (0, 0, GTC.z)) - GTC).normalized() * 0.30 + V((0, 0, 0.16))
key_arm_w('M', 'R', 1340, pt_w, Wc('M', 1340, (0.0, -0.6, 0.6))); grip(mrig, 1316, 'R', 'relaxed'); grip(mrig, 1338, 'R', 'point')
grip(mrig, 1316, 'L', 'relaxed')                                    # v206: the S08 squeeze must not leak into S09
key_arm_w('M', 'R', 1411, pt_w + V((0, 0, -0.02)), Wc('M', 1411, (0.0, -0.6, 0.6))); grip(mrig, 1411, 'R', 'point')
key_arm_w('M', 'R', 1440, Wc('M', 1440, (0.10, -0.22, 0.98)), Wc('M', 1440, (-0.3, -0.6, 0.9))); grip(mrig, 1440, 'R', 'relaxed')
for f, tl in ((1316, 0), (1350, 4), (1380, -3), (1411, 2), (1594, 0)):
    look('M', f, GTC, tilt=tl)
look('M', 1466, GTC, tilt=-2, extra_pitch=-20); look('M', 1488, GTC, tilt=-2, extra_pitch=-20)   # v206: face readable in the reaction
stand('M', 1594)                                                     # hold: the S10 crouch must not leak into S09
key_arm_w('M', 'R', 1594, Wc('M', 1594, (0.10, -0.22, 0.98)), Wc('M', 1594, (-0.3, -0.6, 0.9))); grip(mrig, 1594, 'R', 'relaxed')
face(1316, 'grim', 8); face(1340, 'angry', 8); face(1362, 'shout', 8); face(1392, 'vindicated', 10); face(1430, 'grim', 10); face(1500, 'angry', 10)
BL += [1372, 1460, 1540]
# v206 S08 (director: no 4 s glove-only stretch): MAIN holds the glove on the table and squeezes it (1146-1315)
stand('M', 1146); spine('M', 1146, 24); spine('M', 1230, 26); spine('M', 1315, 22)
_o = Wc('M', 1146, (0, 0, 0))
LW8 = GTC + (Wc('M', 1146, (0, 0.085, 0)) - _o) + V((0, 0, 0.06)); RW8 = GTC + (Wc('M', 1146, (0, -0.085, 0)) - _o) + V((0, 0, 0.06))
for f in (1146, 1315):
    key_arm_w('M', 'L', f, LW8, Wc('M', f, (-0.2, 0.7, 0.8))); key_arm_w('M', 'R', f, RW8, Wc('M', f, (-0.2, -0.7, 0.8)))
for f, g in ((1146, 'relaxed'), (1160, 'squeeze'), (1176, 'relaxed'), (1190, 'squeeze'), (1265, 'squeeze'), (1286, 'relaxed'), (1302, 'squeeze'), (1315, 'squeeze')):
    grip(mrig, f, 'L', g); grip(mrig, f, 'R', g)
for f, tl in ((1146, 0), (1200, 3)):
    look('M', f, GTC, tilt=tl, extra_pitch=-22)
for f, tl in ((1265, -2), (1315, 0)):                       # he lifts his eyes from the glove (it felt wrong)
    look('M', f, Wc('M', f, (2.0, 0.1, 1.45)), tilt=tl)
face(1146, 'suspicious', 8); face(1180, 'wrong', 10); face(1265, 'alarm', 8); face(1300, 'grim', 10)
BL += [1170, 1290]
# magnifier on a stand: post + arm (brushed steel), the lens slides along the arm over the glove 1350-1405
M_STEEL = mat_basic('Steel', '#B8C2CC', 0.22, metal=1.0)
bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.45, location=(TABLE_C.x + 0.42, TABLE_C.y - 0.10, TT + 0.225))
post = bpy.context.active_object; post.name = 'MagPost'; link_to(post, C_PROP); post.data.materials.append(M_STEEL)
bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.02, location=(TABLE_C.x + 0.42, TABLE_C.y - 0.10, TT + 0.01))
pb_ = bpy.context.active_object; pb_.name = 'MagBase'; link_to(pb_, C_PROP); pb_.data.materials.append(M_STEEL)
bpy.ops.mesh.primitive_cylinder_add(radius=0.008, depth=0.62, location=(TABLE_C.x + 0.12, TABLE_C.y - 0.10, TT + 0.44), rotation=(0, math.radians(90), 0))
arm_ = bpy.context.active_object; arm_.name = 'MagArm'; link_to(arm_, C_PROP); arm_.data.materials.append(M_STEEL)
mag = OB['Magnifier']; link_to(mag, C_PROP)
md = mag.dimensions
# orient: lens disc horizontal, handle along +X toward the post; centre of the lens ring over the glove at 1405
mag.rotation_euler = (0, 0, 0)
for f, x in ((1316, TABLE_C.x + 0.30), (1350, TABLE_C.x + 0.30), (1405, TABLE_C.x - 0.02), (1594, TABLE_C.x - 0.02)):
    mag.location = (x, TABLE_C.y - 0.10, TT + 0.31); mag.keyframe_insert('location', frame=f)
for o in (post, pb_, arm_, mag): show_ranges(o, [(1316, 1488)])   # the magnifier is put away after the hole macro (it blocked his face)
# lamp switches on at 1322 (visible bulb + light)
ll = OB['DeskLampLight']
for f, e in ((1, 0.0), (1321, 0.0), (1323, 45.0), (FEND, 45.0)):
    ll.data.energy = e; ll.data.keyframe_insert('energy', frame=f)
# the holes: 3 small dark punctures with frayed rims + a white padding tuft each, on the glove's knuckle face (pop 1437/1447/1457)
M_HOLE = mat_basic('Hole', '#120607', 0.9); M_TUFT = mat_basic('Padding', '#F1EEE6', 0.95)
HOLES = []
for i, (u, v) in enumerate(((-0.025, 0.0), (0.012, 0.018), (0.03, -0.022))):
    sc.frame_set(1440)
    p_loc = V((u, 0.082 + 0.0 * v, 0.215 + v))   # glove-local: knuckle face, +y side (faces up when the glove lies on the table)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0055, depth=0.006, vertices=12)
    hd = bpy.context.active_object; hd.name = 'Hole%d' % i; link_to(hd, C_PROP); hd.data.materials.append(M_HOLE)
    hd.parent = GT; hd.location = p_loc; hd.rotation_euler = (math.radians(-90), 0, 0)
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.006, subdivisions=2)
    tf = bpy.context.active_object; tf.name = 'Tuft%d' % i; link_to(tf, C_PROP); tf.data.materials.append(M_TUFT)
    tf.parent = GT; tf.location = p_loc + V((0, 0.005, 0)); tf.scale = (1.0, 1.6, 1.0)
    HOLES.append((hd, tf))
sc['GT_PATH'] = 'GloveTable'
for h_ in HOLES:
    for o_ in h_: show_ranges(o_, [(1316, 1594)])          # v207: not on the table in the S13 cutaway
sc.frame_set(1440); HC_ = sum((h[0].matrix_world.translation for h in HOLES), V()) / 3
mag.animation_data_clear()
for f, x, y in ((1316, TABLE_C.x + 0.30, TABLE_C.y - 0.10), (1350, TABLE_C.x + 0.30, TABLE_C.y - 0.10), (1405, HC_.x, HC_.y), (1594, HC_.x, HC_.y)):
    mag.location = (x, y, TT + 0.42); mag.keyframe_insert('location', frame=f)
for f in (1316, 1594): mag.keyframe_insert('rotation_euler', frame=f)
show_ranges(mag, [(1316, 1488)])

# ================================================================== S08 / S13: the nowhere-stage glove (turntable), ghost of a normal glove, cutaway
GN = load_glove(f'{GLB}/gloveL.glb', 'GloveNow', C_PROP, '#7A1424', val_mul=0.42, hue_shift=-0.025)
TZ = NW.z + sc['TURN_Z']
GN.location = (NW.x, NW.y, TZ + 0.0); GN.rotation_euler = (math.radians(0), 0, 0)
for f, a in ((1146, 0), (1315, 160), (2447, 0), (2732, 240)):
    GN.rotation_euler = (0, 0, math.radians(a)); GN.keyframe_insert('rotation_euler', frame=f)
set_interp(GN, 'LINEAR')
GHOST = GN.copy(); GHOST.data = GN.data.copy(); GHOST.name = 'GloveGhost'; C_PROP.objects.link(GHOST); GHOST.animation_data_clear()
GHOST.parent = GN; GHOST.matrix_parent_inverse = GN.matrix_world.inverted(); GHOST.location = (0, 0, 0)
GHOST.location = (0, 0, 0); GHOST.rotation_euler = (0, 0, 0)
GHOST.parent = GN; GHOST.matrix_parent_inverse = Matrix.Identity(4); GHOST.matrix_basis = Matrix.Identity(4)
sk = GHOST.shape_key_add(name='Basis'); thick = GHOST.shape_key_add(name='Thick')
for i, v in enumerate(GHOST.data.vertices):
    if v.co.z > 0.07: thick.data[i].co = v.co + v.normal * 0.028 * min(1.0, (v.co.z - 0.07) / 0.05)
mg = bpy.data.materials.new('GhostCyan'); mg.use_nodes = True; Ng = mg.node_tree.nodes; Lg = mg.node_tree.links
for n in list(Ng):
    if n.type == 'BSDF_PRINCIPLED': Ng.remove(n)
lw = Ng.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
emg = Ng.new('ShaderNodeEmission'); emg.inputs['Color'].default_value = (*srgb('#38E8F0'), 1); emg.inputs['Strength'].default_value = 3.0
trg = Ng.new('ShaderNodeBsdfTransparent'); mxg = Ng.new('ShaderNodeMixShader')
fr_ = Ng.new('ShaderNodeMath'); fr_.operation = 'MULTIPLY'; Lg.new(lw.outputs['Facing'], fr_.inputs[0]); fr_.inputs[1].default_value = 0.9
Lg.new(fr_.outputs[0], mxg.inputs['Fac']); Lg.new(trg.outputs[0], mxg.inputs[1]); Lg.new(emg.outputs[0], mxg.inputs[2])
Lg.new(mxg.outputs[0], Ng['Material Output'].inputs['Surface'])
GHOST.data.materials.clear(); GHOST.data.materials.append(mg); GHOST.visible_shadow = False
for f, v in ((1190, 0.0), (1210, 1.0), (1262, 1.0), (1290, 0.25)):
    thick.value = v; thick.keyframe_insert('value', frame=f)
show_ranges(GHOST, [(1192, 1300)])
# cutaway (S13): a second nowhere glove cut in half (boolean) revealing the thin padding + a white plaster wrap fist inside
GC_ = load_glove(f'{GLB}/gloveL.glb', 'GloveCut', C_PROP, '#7A1424', val_mul=0.42, hue_shift=-0.025)
def half_shell(o):
    bm_ = bmesh.new(); bm_.from_mesh(o.data)
    bmesh.ops.bisect_plane(bm_, geom=bm_.verts[:] + bm_.edges[:] + bm_.faces[:], plane_co=(0, 0.0, 0), plane_no=(0, -1, 0), clear_outer=True)
    bm_.to_mesh(o.data); bm_.free()
    so = o.modifiers.new('Shell', 'SOLIDIFY'); so.thickness = 0.007; so.offset = -1; so.use_rim = True
half_shell(GC_)
cutter = None
CUTP = V((TABLE_C.x - 0.12, TABLE_C.y - 0.06, TT)); sc['CUTP'] = list(CUTP)      # v207: on the officials' table, under the lamp
GC_.location = CUTP; GC_.rotation_euler = (0, 0, math.radians(-90))
# thin padding remnant (foam layer, pale yellow) + plaster wrap fist (white, cracks reveal as it hardens)
WR = load_glove(f'{GLB}/gloveL.glb', 'PlasterWrap', C_PROP, '#FFFFFF')
WR.parent = GC_; WR.matrix_parent_inverse = Matrix.Identity(4); WR.matrix_basis = Matrix.Scale(0.80, 4) @ Matrix.Translation((0, 0.004, 0.018))
bm_ = bmesh.new(); bm_.from_mesh(WR.data)
bmesh.ops.bisect_plane(bm_, geom=bm_.verts[:] + bm_.edges[:] + bm_.faces[:], plane_co=(0, 0.0, 0), plane_no=(0, -1, 0), clear_outer=True)
bm_.to_mesh(WR.data); bm_.free()
mp = bpy.data.materials.new('Plaster'); mp.use_nodes = True; Np = mp.node_tree.nodes; Lp = mp.node_tree.links; Pp = Np['Principled BSDF']
vor = Np.new('ShaderNodeTexVoronoi'); vor.feature = 'DISTANCE_TO_EDGE'; vor.inputs['Scale'].default_value = 60
crk = Np.new('ShaderNodeMapRange'); Lp.new(vor.outputs['Distance'], crk.inputs['Value']); crk.inputs['From Min'].default_value = 0.0; crk.inputs['From Max'].default_value = 0.06
hard = Np.new('ShaderNodeValue'); hard.name = 'Harden'
for f, v in ((1, 0.0), (2640, 0.0), (2700, 1.0), (FEND, 1.0)):
    hard.outputs[0].default_value = v; hard.outputs[0].keyframe_insert('default_value', frame=f)
c1 = Np.new('ShaderNodeMix'); c1.data_type = 'RGBA'; c1.inputs[6].default_value = (*srgb('#EFEDE6'), 1); c1.inputs[7].default_value = (*srgb('#9C968A'), 1)
inv_ = Np.new('ShaderNodeMath'); inv_.operation = 'SUBTRACT'; inv_.inputs[0].default_value = 1.0; Lp.new(crk.outputs['Result'], inv_.inputs[1])
fac_ = Np.new('ShaderNodeMath'); fac_.operation = 'MULTIPLY'; Lp.new(inv_.outputs[0], fac_.inputs[0]); Lp.new(hard.outputs[0], fac_.inputs[1])
Lp.new(fac_.outputs[0], c1.inputs['Factor']); Lp.new(c1.outputs[2], Pp.inputs['Base Color'])
rr_ = Np.new('ShaderNodeMapRange'); Lp.new(hard.outputs[0], rr_.inputs['Value']); rr_.inputs['To Min'].default_value = 0.85; rr_.inputs['To Max'].default_value = 0.55
Lp.new(rr_.outputs['Result'], Pp.inputs['Roughness'])
bpc = Np.new('ShaderNodeBump'); bpc.inputs['Strength'].default_value = 0.6; Lp.new(fac_.outputs[0], bpc.inputs['Height']); Lp.new(bpc.outputs['Normal'], Pp.inputs['Normal'])
WR.data.materials.clear(); WR.data.materials.append(mp)
# padding pieces sliding out of the cut (S13 2520-2640) and floating out of the holes (S09 1489-1594)
PAD = []
M_FOAM = mat_basic('Foam', '#F4E7B8', 0.9)
for i in range(7):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.018 + 0.006 * (i % 3), subdivisions=2)
    pd = bpy.context.active_object; pd.name = 'Pad%d' % i; link_to(pd, C_PROP); pd.data.materials.append(M_FOAM)
    d_ = pd.modifiers.new('D', 'DISPLACE'); tx = bpy.data.textures.new('PadTex%d' % i, 'CLOUDS'); tx.noise_scale = 0.01; d_.texture = tx; d_.strength = 0.008
    p0 = V((CUTP.x + (i - 3) * 0.012, CUTP.y - 0.02, CUTP.z + 0.17 + 0.012 * (i % 3)))
    p1 = p0 + V(((i - 3) * 0.04, -0.22 - 0.02 * i, 0.06 + 0.03 * (i % 3)))
    for f, p in ((2520 + i * 6, p0), (2640 + i * 4, p1)):
        pd.location = p; pd.keyframe_insert('location', frame=f)
    show_ranges(pd, [(2520 + i * 6, 2700)]); PAD.append(pd)
show_ranges(GC_, [(2447, 2733)]); show_ranges(WR, [(2447, 2733)])
show_ranges(GN, [(1146, 1315), (2734, FEND)])          # appears with the camera cut (no 1-frame flash at 2733)
# the glove flies at the lens (2733-2825): GN travels toward the camera path (set in camera.py), spinning
FLY0 = V((NW.x, NW.y, TZ)); sc['FLY0'] = list(FLY0)
for f, p, r in ((2734, FLY0, 0), (2770, FLY0 + V((0.0, -0.30, 0.12)), 120), (2805, FLY0 + V((0.0, -0.66, 0.27)), 250), (2825, FLY0 + V((0.0, -0.80, 0.32)), 300)):
    GN.location = p; GN.keyframe_insert('location', frame=f)
    GN.rotation_euler = (math.radians(-25 * (f > 2734)), 0, math.radians(r)); GN.keyframe_insert('rotation_euler', frame=f)   # spins as it flies at the lens
# S12/S13: the maroon gloves hanging on the corridor hook (laces knotted)
GH = []
for i, (gname, dx) in enumerate((('gloveL', -0.07), ('gloveR', 0.07))):
    g3 = load_glove(f'{GLB}/{gname}.glb', 'GloveHook' + str(i), C_PROP, '#7A1424', val_mul=0.42, hue_shift=-0.025)
    g3.location = HOOK + V((dx, -0.07, -0.03)); g3.rotation_euler = (math.radians(180), math.radians(8 if i else -8), 0)   # hung by the laces: cuff up, fist down
    g3.keyframe_insert('location', frame=1); g3.keyframe_insert('rotation_euler', frame=1)
    show_ranges(g3, [(2115, 2446)]); GH.append(g3)

# ================================================================== S12-S13: the cell (2115-2446)
for k, seat in (('S', sc['COT_TOP']), ('O', sc['COT_TOP'])):
    for f in (2115, 2240, 2374, 2446):
        sit(k, f, seat, fwd=20 if k == 'S' else 14, lift=CELL_LIFT[k], knee=CELL_KNEE[k], thigh=CELL_THIGH[k], foot=CELL_FOOT[k], thigh_r=CELL_THIGH[k] + (5 if k == 'O' else 0))   # O's right thigh clears the mattress front edge
hs, ho = H('S'), H('O')
# SECOND: cuffed wrists resting on his thighs, 0.20 m apart (rigid Dutch police cuffs parented to his left wrist)
for f in (2115, 2240, 2374, 2400, 2446):
    key_arm('S', 'L', f, (0.42, 0.085, 0.52 + CELL_LIFT['S'] - 0.14), (0.1, 0.7, 0.5)); key_arm('S', 'R', f, (0.42, -0.085, 0.52 + CELL_LIFT['S'] - 0.14), (0.1, -0.7, 0.5))
    grip(srig, f, 'L', 'relaxed'); grip(srig, f, 'R', 'relaxed')
for g in GL['S']:
    key_hide(g, 2115, True)
for f, p_, t in ((2115, 18, -4), (2170, 14, 6), (2230, 20, -2), (2300, 12, 4), (2374, 10, 0), (2405, 34, 2), (2446, 36, 0)):
    pose('S', f, Neck=(p_ * 0.5, t * 0.4, 0), Head=(p_ * 0.5, t * 0.6, 0))   # 2375-2405: head drops (admits)
r_, ms_ = import_glb(f'{GLB}/cuffs.glb', C_PROP, 'CuffsRoot', target_size=0.24)  # (kept hidden: the cuff macro was cut)
cuffs = bake_root(r_, C_PROP, 'Cuffs')
cuffs.data.materials.clear(); cuffs.data.materials.append(mat_basic('CuffSteel', '#C9D1D8', 0.18, metal=1.0))
sc.frame_set(2240)
wl = srig.matrix_world @ srig.pose.bones[P + 'LeftHand'].head; wr_ = srig.matrix_world @ srig.pose.bones[P + 'RightHand'].head
cuffs.location = (wl + wr_) / 2 + V((0, 0, 0.012))
ax_ = (wl - wr_).normalized(); cuffs.rotation_euler = ax_.to_track_quat('X', 'Z').to_euler()
show_ranges(cuffs, [(FEND + 5, FEND + 6)])
# OLDER: hands on his knees, looks at the floor, then at SECOND (2159 rack focus), shakes head slowly
for f in (2115, 2374, 2446):          # v206: no 2240 key (the clasp 2188-2262)
    key_arm('O', 'L', f, (0.34, 0.15, 0.40 + CELL_LIFT['O'] - 0.14), (0.1, 0.7, 0.5)); key_arm('O', 'R', f, (0.34, -0.15, 0.40 + CELL_LIFT['O'] - 0.14), (0.1, -0.7, 0.5))
    grip(orig, f, 'L', 'relaxed'); grip(orig, f, 'R', 'relaxed')
# trainer: head down -> turns to SECOND (his right = negative turn) -> slow head shake -> drops his head; hands rub his knees
for f, p_, t, tl in ((2115, 20, 0, 0), (2150, 18, -6, 2), (2168, 4, -40, -4), (2190, 2, -46, -6), (2208, 8, -22, 3), (2224, 8, -44, -5),
                     (2240, 30, -10, 2), (2256, 34, -16, 0), (2280, 30, -8, 2), (2324, 28, -8, 2), (2340, 6, -18, -2), (2362, 4, -22, -3), (2374, 26, 0, 0)):
    pose('O', f, Neck=(p_ * 0.5, t * 0.4, tl * 0.4), Head=(p_ * 0.5, t * 0.6, tl * 0.6))
for f, ts in ((2150, 0), (2175, -10), (2230, -14), (2280, -4), (2374, 0)):
    spine('O', f, 14, ts)
# v206 (director: the trainer sat static): he clasps his hands between his knees and drops his head
z0_ = 0.40 + CELL_LIFT['O'] - 0.14
def clasp_o(f, c):
    dy = 0.15 - 0.112 * c; dx = 0.07 * c; dz = 0.08 * c
    key_arm('O', 'L', f, (0.34 + dx, dy, z0_ + dz), (0.1, 0.7, 0.5)); key_arm('O', 'R', f, (0.34 + dx, -dy, z0_ + dz), (0.1, -0.7, 0.5))
    g_ = 'fist' if c > 0.5 else 'relaxed'; grip(orig, f, 'L', g_); grip(orig, f, 'R', g_)
for f, c in ((2160, 0.0), (2188, 1.0), (2262, 1.0), (2290, 0.0)): clasp_o(f, c)
for f, c in ((2560, 0.0), (2567, 0.2), (2590, 1.0), (2626, 1.0)): clasp_o(f, c)
for f, p_, t in ((2560, 6, -4), (2567, 2, -8), (2596, 8, -2), (2626, 12, 0)):
    pose('O', f, Neck=(p_ * 0.5, t * 0.4, 0), Head=(p_ * 0.5, t * 0.6, 0))
for f, fw_ in ((2560, 14), (2626, 24)): spine('O', f, fw_)

# v207 (director: SECOND's face lit orange at 1-2 s): the same neutral face fill for his fight close-up (66-117)
ff2 = OB.new('FightFill', bpy.data.lights.new('FightFill', 'AREA')); C_FX.objects.link(ff2); ff2.data.size = 0.8; ff2.data.color = srgb('#EEF4FF')
_sf = head_w('S', 90, fwd=0.07, up=0.09); ff2.location = _sf + V((0.55, -0.70, 0.30)); ff2.rotation_euler = (_sf - ff2.location).to_track_quat('-Z', 'Y').to_euler()
for f, e in ((1, 0.0), (65, 0.0), (66, 60.0), (117, 60.0), (118, 0.0)):
    ff2.data.energy = e; ff2.data.keyframe_insert('energy', frame=f)
for fc in iter_fcurves(ff2.data.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
# neutral face fill for SECOND's admission close-up (the warm cell lamp + hoodie bounce read orange), 2375-2446 only
ff = OB.new('AdmitFill', bpy.data.lights.new('AdmitFill', 'AREA')); C_FX.objects.link(ff); ff.data.size = 0.8; ff.data.color = srgb('#EEF4FF')
ff.location = CL + V((-0.30, 2.05, 1.45)); ff.rotation_euler = (V((CL.x - 0.35, CL.y + 2.85, 1.25)) - ff.location).to_track_quat('-Z', 'Y').to_euler()
for f, e in ((1, 0.0), (2374, 0.0), (2375, 55.0), (2446, 55.0), (2447, 0.0)):
    ff.data.energy = e; ff.data.keyframe_insert('energy', frame=f)
for fc in iter_fcurves(ff.data.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
# ================================================================== FX: sweat spray at the impacts (f1, f196), bruise bloom on the son
M_SWEAT = bpy.data.materials.new('Sweat'); M_SWEAT.use_nodes = True; ps = M_SWEAT.node_tree.nodes['Principled BSDF']
ps.inputs['Base Color'].default_value = (0.9, 0.95, 1.0, 1); ps.inputs['Roughness'].default_value = 0.02
ps.inputs['Coat Weight'].default_value = 1.0; ps.inputs['Base Color'].default_value = (0.75, 0.88, 1.0, 1); ps.inputs['Alpha'].default_value = 0.55; ps.inputs['Specular IOR Level'].default_value = 1.0
def spray(f0, origin, direction, n=18, speed=1.0, slow=1.0, name='Sw'):
    for i in range(n):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0018 + 0.0018 * rnd.random(), segments=10, ring_count=6)
        d = bpy.context.active_object; d.name = '%s%02d' % (name, i); link_to(d, C_FX); d.data.materials.append(M_SWEAT)
        dv = (V(direction) + V((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(-0.2, 0.9)))).normalized() * speed * (0.5 + rnd.random())
        dur = int(40 * slow)
        for j in range(0, dur + 1, 4):
            t = j / 60.0 / slow
            d.location = V(origin) + dv * t + V((0, 0, -4.9 * t * t)); d.keyframe_insert('location', frame=f0 + j)
        d.scale = (1, 1, 1.6); show_ranges(d, [(max(1, f0), f0 + dur)])
sc.frame_set(1); o1 = head_w('Y', 1, fwd=0.07, up=0.04, side=0.09)
# (sweat spray removed: the drops read as white beads on the face in the preview; simplify rule)  spray(1, o1 + V((0.0, -0.03, 0.0)), (0.4, -1.0, 0.3), 12, 1.1, 4.0, 'SwA')
sc.frame_set(196); o2 = head_w('Y', 196, fwd=0.07, up=0.04, side=0.09)
# (sweat spray removed: the drops read as white beads on the face in the preview; simplify rule)  spray(196, o2 + V((0.0, -0.03, 0.0)), (0.4, -1.0, 0.3), 14, 1.2, 3.3, 'SwB')
# (sweat spray removed: the drops read as white beads on the face in the preview; simplify rule)  spray(170, head_w('Y', 170, fwd=0.07, up=0.04, side=0.09), (0.4, -1.0, 0.3), 12, 1.0, 1.0, 'SwC')
# bruise: purple-blue swelling tint on YOUNG's left cheek/eye (object-space mask round an empty on his head bone)
br = OB.new('BruiseCtr', None); C_CH.objects.link(br); br.parent = yrig; br.parent_type = 'BONE'; br.parent_bone = P + 'Head'
br.matrix_parent_inverse = Matrix.Identity(4)
sc.frame_set(0)
hb_len = yrig.data.bones[P + 'Head'].length
br.location = V((0.045, -hb_len + 0.075, 0.075))      # bone space (x = his left side, y up the head, z = forward)
m_y = ybody.data.materials[0]; Nm = m_y.node_tree.nodes; Lm = m_y.node_tree.links; Pm = Nm['Principled BSDF']
tcb = Nm.new('ShaderNodeTexCoord'); tcb.object = br
lnb = Nm.new('ShaderNodeVectorMath'); lnb.operation = 'LENGTH'; Lm.new(tcb.outputs['Object'], lnb.inputs[0])
mrb = Nm.new('ShaderNodeMapRange'); mrb.interpolation_type = 'SMOOTHSTEP'; Lm.new(lnb.outputs['Value'], mrb.inputs['Value'])
mrb.inputs['From Min'].default_value = 0.065; mrb.inputs['From Max'].default_value = 0.015
nzb = Nm.new('ShaderNodeTexNoise'); nzb.inputs['Scale'].default_value = 40
mulb = Nm.new('ShaderNodeMath'); mulb.operation = 'MULTIPLY'; Lm.new(mrb.outputs['Result'], mulb.inputs[0]); Lm.new(nzb.outputs['Fac'], mulb.inputs[1])
mulb2 = Nm.new('ShaderNodeMath'); mulb2.operation = 'MULTIPLY'; Lm.new(mulb.outputs[0], mulb2.inputs[0]); mulb2.inputs[1].default_value = 1.1
bv = Nm.new('ShaderNodeValue'); bv.name = 'BruiseAmt'
for f, v in ((1, 0.0), (195, 0.05), (215, 0.6), (262, 0.9), (FEND, 0.9)):
    bv.outputs[0].default_value = v; bv.outputs[0].keyframe_insert('default_value', frame=f)
mulb3 = Nm.new('ShaderNodeMath'); mulb3.operation = 'MULTIPLY'; mulb3.use_clamp = True; Lm.new(mulb2.outputs[0], mulb3.inputs[0]); Lm.new(bv.outputs[0], mulb3.inputs[1])
srcb = Pm.inputs['Base Color'].links[0].from_socket
mxb = Nm.new('ShaderNodeMix'); mxb.data_type = 'RGBA'; mxb.blend_type = 'MIX'
Lm.new(mulb3.outputs[0], mxb.inputs['Factor']); Lm.new(srcb, mxb.inputs[6]); mxb.inputs[7].default_value = (*srgb('#8A4C7E'), 1)
Lm.new(mxb.outputs[2], Pm.inputs['Base Color'])

# ================================================================== MAIN face beats + blinks
face_beats(mbody, FB, FEND)
blinks(mbody, sorted(set(BL)))
sc['SH'] = str(SH)
print('PERF_DONE')
# v206 ending: the son slowly lifts his head toward his father; the father's tender look
for f, p_, t in ((2447, 24, 0), (2687, 22, 0), (2750, 12, -10), (FEND, 6, -18)):
    pose('Y', f, Neck=(p_ * 0.5, t * 0.4, 0), Head=(p_ * 0.5, t * 0.6, 0))
# v207 (director): MAIN reacts: looks down at his son (2447), then at the end lifts his head, jaw tight
for f, tl in ((2447, 2), (2506, -2), (2687, 2), (2730, 0)):
    look('M', f, Wc('Y', f, (0.1, 0, 1.15)), tilt=tl, extra_pitch=-16 if f < 2600 else 0.0)
for f, tl in ((2770, 0), (FEND, -2)):
    look('M', f, Wc('M', f, (2.0, 0.25, 2.05)), tilt=tl)
face(2447, 'grim', 10); face(2687, 'tender', 12); face(2765, 'grim', 14); BL += [2470, 2720, 2800]
# v204 (director: MAIN's hair read grey under the top light in the eye-level close-up 1890-2004): darker, matte hair there only
mh = bpy.data.materials['Main_Hair']; Nh = mh.node_tree.nodes; Lh = mh.node_tree.links; Ph = Nh['Principled BSDF']
srch = Ph.inputs['Base Color'].links[0].from_socket
dkh = Nh.new('ShaderNodeMix'); dkh.data_type = 'RGBA'; dkh.blend_type = 'MULTIPLY'; dkh.name = 'HairDarkCU'
Lh.new(srch, dkh.inputs[6]); dkh.inputs[7].default_value = (0.46, 0.40, 0.37, 1); Lh.new(dkh.outputs[2], Ph.inputs['Base Color'])
for f_, v_ in ((1, 1.0), (FEND, 1.0)):          # v206: dark matte hair in every MAIN shot (checklist)
    dkh.inputs['Factor'].default_value = v_; dkh.inputs['Factor'].keyframe_insert('default_value', frame=f_)
    Ph.inputs['Specular IOR Level'].default_value = 0.5 - 0.32 * v_; Ph.inputs['Specular IOR Level'].keyframe_insert('default_value', frame=f_)
for fc_ in mh.node_tree.animation_data.action.fcurves if hasattr(mh.node_tree.animation_data.action, 'fcurves') else []:
    for k_ in fc_.keyframe_points: k_.interpolation = 'CONSTANT'
# v203 (director: the son's curly hair read as clay/brain-like blobs): real strand hair over a melted hair mesh
exec(open(os.path.join(HERE, 'strandhair.py')).read())
YOUNG_SCALP = strand_hair(ybody, yrig, 'Young')
# render cost: the strands (GN, ~1.2 M verts rebuilt each frame) render only where the son is on screen
for f_, h_ in ((1, False), (347, True), (599, False), (721, True), (1589, False), (2115, True), (2441, False)):
    YOUNG_SCALP.hide_render = h_; YOUNG_SCALP.keyframe_insert('hide_render', frame=f_)
for fc_ in iter_fcurves(YOUNG_SCALP.animation_data.action):
    for k_ in fc_.keyframe_points: k_.interpolation = 'CONSTANT'
exec(open(os.path.join(HERE, 'devices.py')).read())
