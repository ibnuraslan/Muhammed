"""WTF-008 v201 stage 2: performances, needle moves, screens, camera, render settings.
blender -b base.blend --python anim.py -- TEX OUT.blend
Timing = the client VO (blender/director/vo/WTF-008_VO.mp3, 36.83 s), plan blender/director/plans/WTF-008_PLAN.md.
Frame = 1 + round(seconds * 60). FEND 2300."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from slib import *
from char import *
from props import shrink_patch, parent_to_bone
A = sys.argv[sys.argv.index('--') + 1:]
TEX, OUT = os.path.abspath(A[0]), os.path.abspath(A[1])
V = Vector; OB = bpy.data.objects; sc = bpy.context.scene; vl = bpy.context.view_layer
FEND = 2300; sc.frame_start, sc.frame_end = 1, FEND; sc.render.fps = 60
TOP = sc['TOP']; H0 = V(sc['H0']); SC0 = V(sc['SC0']); AB = V(sc['AB']); L0 = V(sc['L0'])
rnd = random.Random(808)
# shots (plan Phase D, real VO)
S = {'1a': (1, 150), '1b': (151, 254), '2': (255, 400), '3': (401, 566), '4a': (567, 712), '4b': (713, 881), '5': (882, 1045),
     '6a': (1046, 1180), '6b': (1181, 1264), '6c': (1265, 1332), '7a': (1333, 1499), '7b': (1500, 1640), '8': (1641, 1883),
     '9': (1884, 2047), '10a': (2048, 2170), '10b': (2171, 2200), '11': (2201, FEND)}
C_CH = bpy.data.collections['CHAR']; C_PR = bpy.data.collections['PROPS']; C_N = bpy.data.collections['NEEDLE']

def keyhide(o, ranges):
    """visible only inside ranges (inclusive); hide_render + hide_viewport keyed CONSTANT (lessons §2.14)."""
    objs = [o] + [c for c in o.children_recursive]
    for ob in objs:
        ob.hide_render = ob.hide_viewport = True; ob.keyframe_insert('hide_render', frame=1); ob.keyframe_insert('hide_viewport', frame=1)
        for a, b in ranges:
            ob.hide_render = ob.hide_viewport = False; ob.keyframe_insert('hide_render', frame=a); ob.keyframe_insert('hide_viewport', frame=a)
            ob.hide_render = ob.hide_viewport = True; ob.keyframe_insert('hide_render', frame=b + 1); ob.keyframe_insert('hide_viewport', frame=b + 1)
def const(idb):
    ad = idb.animation_data
    if ad and ad.action:
        for fc in iter_fcurves(ad.action):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
def ease(t): return t * t * (3 - 2 * t)

# ------------------------------------------------------------------ cast handles
MR, MRIG, MBODY = OB['MAIN_ROOT'], OB['Main_Rig'], OB['Main_Body']
SR, SRIG, SBODY = OB['SECOND_ROOT'], OB['Second_Rig'], OB['Second_Body']
WR, WRIG, WBODY = OB['WOMAN_ROOT'], OB['Woman_Rig'], OB['Woman_Body']
for r in (MR, SR, WR): r.matrix_world = Matrix.Identity(4); r.rotation_mode = 'XYZ'
vl.update()
def hips_z(rig): return (rig.matrix_world @ rig.pose.bones[P + 'Hips'].head).z
HZ_M, HZ_S, HZ_W = hips_z(MRIG), hips_z(SRIG), hips_z(WRIG)
IKM = {s: (OB[f'M_IKT_{s}'], OB[f'M_IKP_{s}'], MRIG.pose.bones[P + ('Right' if s == 'R' else 'Left') + 'ForeArm'].constraints['IK'],
           MRIG.pose.bones[P + ('Right' if s == 'R' else 'Left') + 'Hand'].constraints['HandRot']) for s in 'RL'}
IKS = {s: (OB[f'S_IKT_{s}'], OB[f'S_IKP_{s}'], SRIG.pose.bones[P + ('Right' if s == 'R' else 'Left') + 'ForeArm'].constraints['IK'],
           SRIG.pose.bones[P + ('Right' if s == 'R' else 'Left') + 'Hand'].constraints['HandRot']) for s in 'RL'}
IKW = add_ik(WRIG, C_CH, 'W')
for T, root in ((IKM, MR), (IKS, SR), (IKW, WR)):
    for s in 'RL':
        for o in T[s][:2]: o.parent = root; o.matrix_parent_inverse = Matrix.Identity(4)

def hand_frame(side, fingers, palm):
    Y = V(fingers).normalized(); pn = V(palm); pn = (pn - pn.dot(Y) * Y).normalized()
    Z = -pn if side == 'R' else pn
    X = Y.cross(Z); return Matrix((X, Y, Z)).transposed()
def wrist_for(palm_c, M, side):
    pn = -M.col[2] if side == 'R' else M.col[2]
    return V(palm_c) - M.col[1] * 0.085 - pn * 0.028
def hand_local(T, side, f, palm_c, fingers, palm, pole, infl=1.0):
    M = hand_frame(side, fingers, palm); key_ik_m(T, side, f, wrist_for(palm_c, M, side), M, V(pole), infl)
def stance(root, keys):
    for k in keys:
        f, x, y, yaw = k[:4]; z = k[4] if len(k) > 4 else 0.0
        root.location = (x, y, z); root.rotation_euler = (0, 0, math.radians(yaw))
        root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
    const(root)
def stand_arms(T, f, h=1.0, sway=0.0):
    for s, sg in (('R', -1), ('L', 1)):
        hand_local(T, s, f, (0.06 + sway * sg, sg * 0.215, 0.80 * h), (0.10, sg * 0.05, -1), (0, -sg, 0), (-0.45, sg * 0.35, 1.05 * h))
def stand_legs(rig, f):
    key_pose(rig, f, {'LeftUpLeg': (2, 0, 0), 'RightUpLeg': (2, 0, 0), 'LeftLeg': (-3, 0, 0), 'RightLeg': (-3, 0, 0)})
def headk(rig, f, pitch=0.0, yaw=0.0, tilt=0.0, lean=0.0):
    key_pose(rig, f, {'Spine1': (lean * 0.5, yaw * 0.2, 0), 'Spine2': (lean * 0.5, yaw * 0.2, 0),
                      'Neck': (pitch * 0.4, yaw * 0.3, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.5, tilt * 0.6)})

# ================================================================== WOMAN
HIPW = V((0, 0.10, TOP + 0.11))
R_SUP = Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0)))          # supine on the table, face up, head to +Y
LAST_E = {}
def place(root, f, R3, hip_world, hz):
    # Euler keys made compatible with the previous key, so a roll interpolates the short way (no flip / float mid-roll)
    M = R3.to_4x4(); M.translation = V(hip_world) - R3 @ V((0, 0, hz)); root.matrix_world = M
    e = R3.to_euler('XYZ', LAST_E[root.name]) if root.name in LAST_E else R3.to_euler('XYZ')
    root.rotation_euler = e; LAST_E[root.name] = e.copy()
    root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
def supine_arms(f):
    for s, sg in (('R', -1), ('L', 1)):
        hand_local(IKW, s, f, (-0.04, sg * 0.25, 0.84), (0.05, sg * 0.08, -1.0), (-1, 0, 0), (0.25, sg * 0.6, 1.0))
        grip(WRIG, f, s, 'relaxed')
def supine_legs(f):
    key_pose(WRIG, f, {'LeftUpLeg': (4, 0, 2), 'RightUpLeg': (4, 0, -2), 'LeftLeg': (-6, 0, 0), 'RightLeg': (-6, 0, 0),
                       'LeftFoot': (-25, 0, 0), 'RightFoot': (-25, 0, 0)})
# --- sofa geometry (Set H)
SEAT_Z = 0.382; SEAT_Y0, SEAT_Y1 = H0.y + 0.22, H0.y + 0.76
R_SIT = Matrix.Rotation(math.radians(-90), 3, 'Z')            # faces -Y (the sofa front)
SIT_HIP = V((H0.x + 0.10, H0.y + 0.47, SEAT_Z + 0.125))
def sit_pose(f, slump=0.0):
    key_pose(WRIG, f, {'LeftUpLeg': (84, 0, 6), 'RightUpLeg': (84, 0, -6), 'LeftLeg': (-84, 0, 0), 'RightLeg': (-84, 0, 0),
                       'LeftFoot': (-4, 0, 0), 'RightFoot': (-4, 0, 0),
                       'Spine': (-8 + slump * 6, 0, 0), 'Spine1': (-4 + slump * 6, 0, 0), 'Spine2': (slump * 4, 0, 0)})
# side-lying on the sofa (S4b): head to -X (armrest pillow), facing the front (-Y), left side up; knees bent
R_SIDE0 = Matrix(((0, 0, -1), (-1, 0, 0), (0, 1, 0)))         # local X(face)->-Y, local Y(left)->+Z, local Z(head)->-X
def side_R(roll): return Matrix.Rotation(math.radians(roll), 3, 'X') @ R_SIDE0
SIDE_HIP = V((H0.x + 0.06, H0.y + 0.46, SEAT_Z + 0.20))

# timeline: supine on the table (S1-S3 in the gown, awake), home (S4: sitting, then side-lying), table again (S6-S11 draped, asleep)
sc['gown'] = 1.0; sc.keyframe_insert('["gown"]', frame=1)
sc['gown'] = 0.0; sc.keyframe_insert('["gown"]', frame=S['4a'][0])
sc['gown'] = 1.0; sc.keyframe_insert('["gown"]', frame=S['5'][0])
const(sc)
place(WR, 1, R_SUP, HIPW, HZ_W); place(WR, S['3'][1], R_SUP, HIPW, HZ_W)
place(WR, S['4a'][0], R_SIT, SIT_HIP, HZ_W); place(WR, S['4a'][1], R_SIT, SIT_HIP, HZ_W)
SUP_HIP = V((SIDE_HIP.x, H0.y + 0.50, SEAT_Z + 0.145))           # v7: on her back on the seat cushions
place(WR, S['4b'][0], side_R(-90), SUP_HIP, HZ_W); place(WR, 770, side_R(-90), SUP_HIP, HZ_W)
for f in range(773, 835, 3):        # dense keys: the root pivots at her feet, so the roll is keyed along the hip path
    t = ease((f - 770) / 65.0); roll = -90 + 108 * t
    hip = SUP_HIP.lerp(SIDE_HIP + V((0, -0.06, 0.045)), t) + V((0, 0, -0.02 * math.sin(math.pi * t)))
    place(WR, f, side_R(roll), hip, HZ_W)
place(WR, 835, side_R(18), SIDE_HIP + V((0, -0.06, 0.045)), HZ_W); place(WR, S['4b'][1], side_R(18), SIDE_HIP + V((0, -0.06, 0.045)), HZ_W)
place(WR, S['5'][0], R_SUP, HIPW, HZ_W); place(WR, FEND, R_SUP, HIPW, HZ_W)
const(WR)
for fc in iter_fcurves(WR.animation_data.action):        # the S4b roll eases (765 -> 870)
    for k in fc.keyframe_points:
        if 769 <= k.co.x <= 834: k.interpolation = 'LINEAR'
for f in (1, S['3'][1]): supine_arms(f); supine_legs(f)
for f in (S['5'][0], FEND): supine_arms(f); supine_legs(f)
# S4a seated: hands rest on the hoop rim on her lap (relaxed, no grip)
for f in (S['4a'][0], S['4a'][1]): sit_pose(f)
sit_pose(640, 0.6); sit_pose(700, 1.0)
for f in (S['4a'][0], 600, 640, 700, S['4a'][1]):
    for s, sg in (('R', -1), ('L', 1)):
        hand_local(IKW, s, f, (0.30, sg * 0.105, HZ_W + 0.035 - (0.015 if f >= 640 else 0)), (0.55, -sg * 0.55, -0.25), (0, 0, -1), (-0.1, sg * 0.7, HZ_W + 0.15))
        grip(WRIG, f, s, 'relaxed')
# S4b side-lying: knees bent, arms forward, hands on the cushion in front of the chest
for f in (S['4b'][0], 770):          # v7: on her back: legs nearly straight, hands resting on her stomach
    key_pose(WRIG, f, {'LeftUpLeg': (14, 0, 4), 'RightUpLeg': (10, 0, -2), 'LeftLeg': (-18, 0, 0), 'RightLeg': (-12, 0, 0),
                       'LeftFoot': (-20, 0, 0), 'RightFoot': (-20, 0, 0), 'Spine': (0, 0, 0), 'Spine1': (0, 0, 0), 'Spine2': (0, 0, 0)})
    for sd, sg in (('R', -1), ('L', 1)):
        hand_local(IKW, sd, f, (0.15, sg * 0.07, HZ_W + 0.06), (0.05, -sg * 1.0, 0.1), (-1, 0, 0), (0.2, sg * 0.55, HZ_W + 0.2)); grip(WRIG, f, sd, 'relaxed')
for f in (835, S['4b'][1]):
    key_pose(WRIG, f, {'LeftUpLeg': (72, 0, 4), 'RightUpLeg': (76, 0, -2), 'LeftLeg': (-100, 0, 0), 'RightLeg': (-104, 0, 0),
                       'LeftFoot': (-10, 0, 0), 'RightFoot': (-10, 0, 0), 'Spine': (6, 0, 0), 'Spine1': (4, 0, 0), 'Spine2': (0, 0, 0)})
    hand_local(IKW, 'R', f, (0.30, -0.02, 0.36), (0.5, 0.2, 0.3), (0, 0, -1), (0.0, -0.6, 0.5))
    hand_local(IKW, 'L', f, (0.28, 0.12, 0.30), (0.6, -0.1, 0.1), (0, 1, 0), (0.0, 0.6, 0.6))
    for s in 'RL': grip(WRIG, f, s, 'relaxed')
# head: S2 looks up at the ring, S4a nods twice then rests, sleep from 700 on, OR asleep
for f, p_, y_, t_ in ((1, 4, 0, 0), (255, 6, 4, 0), (330, 2, -6, 0), (360, 4, 14, 0), (566, 4, 10, 0),
                      (567, 6, 0, 0), (600, 4, 6, 0), (612, 18, 4, 4), (626, 6, 2, 2), (648, 22, 2, 6), (668, 12, 0, 8), (700, 16, -2, 12),
                      (712, 16, -2, 12), (713, 4, 6, 0), (770, 4, 6, 0), (835, 4, 0, 0), (848, 12, -2, 6), (881, 10, 0, 4), (882, 4, 8, 0), (2171, 4, 8, 0), (2205, 6, -20, 0), (FEND, 8, -24, 2)):
    headk(WRIG, f, p_, y_, t_)
fbW = [(2, 'neutral', 4), (150, 'worried', 6), (205, 'press', 5), (235, 'worried', 6), (260, 'worried', 8), (300, 'press', 6), (340, 'worried', 6), (380, 'neutral', 8),
       (570, 'calm', 6), (600, 'sleep', 10), (700, 'sleep', 6), (845, 'wince', 5), (875, 'wince', 4), (882, 'sleep', 2),
       (2171, 'sleep', 2), (2186, 'relief', 8), (2215, 'smile', 8), (2260, 'warm', 8)]
face_beats(WBODY, fbW, FEND)
blinks(WBODY, [40, 120, 210, 268, 318, 372, 470], keys=('blink_L', 'blink_R'))
eyelid(WBODY, ['blink_L', 'blink_R'], [(566, 0.0), (567, 0.0), (590, 0.15), (612, 0.7), (624, 0.35), (640, 0.6), (652, 0.95), (664, 0.7),
                                         (680, 1.0), (2178, 1.0), (2198, 0.0), (FEND, 0.0)])   # v7: she wakes at the end

# ================================================================== MAIN (lead surgeon)
MAIN_CT = (-0.72, 0.55, 8)          # S1/S3: across the table from the boom monitor, facing it
MAIN_OR = (-0.66, 0.02, 0)          # S6/S9: at her left side, at the abdomen
MAIN_AWAY = (-3.2, -3.3, 45)        # off the gantry path, behind the S2 camera
MAIN_END = (-0.62, 0.66, 32)      # v7 ending: beside her head, turned toward her       # S10b/S11: at the Mayo tray side, by the table
stance(MR, [(1, *MAIN_CT), (151, *MAIN_AWAY), (S['3'][0], *MAIN_CT), (S['4a'][0], *MAIN_AWAY), (S['6a'][0], *MAIN_OR),
            (S['7a'][0], -1.25, -1.05, 25), (S['7b'][0], *MAIN_CT), (1871, *MAIN_OR), (S['10b'][0], *MAIN_END), (S['11'][0], *MAIN_END)])
for f in (1, FEND): stand_legs(MRIG, f)
for f in (1, 400, S['3'][1], S['6a'][0] - 1, S['7a'][0], S['7b'][1], S['10b'][0], FEND): stand_arms(IKM, f)
for f in (1, FEND):
    for s in 'RL': grip(MRIG, f, s, 'relaxed')
# S1b: lean in (f160-200), eyes track down to "her" (f190), tilt (f215); S3 brows knit
for f, p_, y_, t_, ln in ((1, 20, -28, 4, 2), (10, 20, -28, 4, 2), (22, -8, 3, 0, 4), (28, -6, -1, 0, 5), (60, -7, 1, 2, 6), (90, -6, 0, 0, 6), (151, -6, -4, 0, 0), (175, -10, -2, 2, 5), (192, 10, 6, 0, 5), (215, 6, 2, 6, 3),
                          (254, 4, -2, 4, 2), (401, -6, 0, 0, 0), (439, -9, -3, 2, 3), (470, 6, 8, 0, 10), (500, -6, -2, 0, 12), (566, -6, 0, 2, 12)):
    headk(MRIG, f, p_, y_, t_, ln)
fbM = [(2, 'focus', 4), (14, 'surprise', 4), (40, 'disbelief', 6), (75, 'eyeswide', 6), (151, 'surprise', 4), (170, 'disbelief', 5), (192, 'worried', 6), (230, 'eyeswide', 6),
       (401, 'focus', 6), (439, 'squint', 5), (470, 'worried', 6), (500, 'squint', 6)]
# S6: scope in (eyes screen -> port -> screen), "couldn't" brows knit, head shake at 1275
SCOPE_HAND = V((0.34, -0.10, 1.12))       # MAIN-root local (he faces +X): right hand on the scope head over her abdomen
for f, dz in ((S['6a'][0], 0.07), (1062, 0.07), (1110, 0.0), (S['6c'][1], 0.0)):
    hand_local(IKM, 'R', f, SCOPE_HAND + V((0, 0, dz)), (0.25, 0.9, -0.2), (1.0, 0.0, 0.0), (-0.2, -0.65, 0.95))
    grip(MRIG, f, 'R', 'wrap')
for f in (S['6a'][0], S['6c'][1]):
    hand_local(IKM, 'L', f, (0.36, 0.20, 1.02), (0.7, -0.25, -0.35), (0, 0, -1), (-0.2, 0.65, 0.95)); grip(MRIG, f, 'L', 'flat')
for f, p_, y_, t_, ln in ((1046, 14, 0, 0, 6), (1080, 30, 4, 0, 8), (1115, 10, 30, 0, 6), (1180, 0, 34, 0, 4), (1240, 0, 34, 0, 4), (1241, 2, 14, 0, 3),
                          (1265, 2, 14, 0, 3), (1275, 2, 4, 2, 3), (1287, 2, 20, -2, 3), (1299, 2, 6, 2, 3), (1311, 2, 16, 0, 3), (1332, 3, 12, 0, 3)):
    headk(MRIG, f, p_, y_, t_, ln)
fbM += [(1046, 'focus', 6), (1110, 'squint', 6), (1219, 'worried', 5), (1250, 'concern', 6), (1300, 'concern2', 6)]
# S7: steps back for the gantry; S7b looks at the monitor; S9 focused; S10b relief, smile, nod
for f, p_, y_, t_ in ((1333, 6, 10, 0), (1450, 4, 0, 0), (1500, -6, 0, 0), (1568, -9, 2, 2), (1640, -6, 0, 0)): headk(MRIG, f, p_, y_, t_)
fbM += [(1333, 'neutral', 6), (1500, 'focus', 6), (1568, 'eyeswide', 4), (1600, 'relief', 6)]
for f, dz in ((1871, 0.10), (1925, 0.06), (2040, 0.18), (S['10a'][1], 0.18)):
    hand_local(IKM, 'R', f, V((0.38, -0.06, 1.16)) + V((0, 0, dz)), (0.25, 0.9, -0.2), (1.0, 0.0, 0.0), (-0.2, -0.65, 0.95)); grip(MRIG, f, 'R', 'wrap')
stand_arms(IKM, S['10b'][0]); grip(MRIG, S['10b'][0], 'R', 'relaxed')
# v7: MAIN points at the X-ray on the monitor (S7b-2), arm forward at chest height, index finger out
stand_arms(IKM, 1556)
for f in (1566, 1600, 1606):
    hand_local(IKM, 'R', f, (0.52, -0.20, 1.40), (1.0, 0.08, 0.08), (0, 0, -1), (0.0, -0.65, 1.0)); grip(MRIG, f, 'R', 'point')
grip(MRIG, 1556, 'R', 'relaxed')
for f, p_, y_, t_, ln in ((1701, -8, 2, 0, 10), (1750, -10, 4, 2, 12), (1871, 22, 0, 0, 6), (2047, 18, 0, 0, 5),
                          (2171, 20, 10, 0, 10), (2200, 24, 6, 4, 12), (2240, 22, 12, -2, 12), (FEND, 24, 8, 2, 12)):
    headk(MRIG, f, p_, y_, t_, ln)
fbM += [(1701, 'eyeswide', 4), (1725, 'focus', 6), (1871, 'focus', 6), (1990, 'press', 6), (2171, 'relief', 4), (2195, 'smile', 6), (2240, 'warm', 6)]
EXPR['concern'] = {'brows_sad': 0.65, 'brows_down': 0.25}; EXPR['concern2'] = {'brows_down': 0.55, 'brows_angry': 0.2}   # brows only: no mouth keys (teeth flash)
face_beats(MBODY, fbM, FEND)
blinks(MBODY, [44, 128, 236, 420, 520, 1150, 1240, 1420, 1540, 1700, 1960, 2120, 2190, 2260])

# --- MAIN's cap (always), mask (OR: S6-S10a), gloves (OR)
scrubcap = bpy.data.materials.get('ScrubCap') or mat_basic('ScrubCap', '#3C79C8', 0.85)
maskm = bpy.data.materials.get('Mask') or mat_basic('Mask', '#9FD4E8', 0.8)
def obj_center(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); vs = [e.matrix_world @ v.co for v in e.data.vertices]
    return sum(vs, V()) / len(vs)
sc.frame_set(1); vl.update()
# build at a neutral standing pose (root identity at frame 1? -> use the frame-1 stance; the bone parenting keeps it on the head)
# (MAIN's cap + mask dropped: the test sheet read them as a helmet and a beard blob)
keyhide(OB['S_Mask'], [(S['7a'][0], S['7b'][1])])
sc['gloves'] = 0.0; sc.keyframe_insert('["gloves"]', frame=1)
sc['gloves'] = 0.0; sc.keyframe_insert('["gloves"]', frame=S['6a'][0])   # gloves read as mittens on MAIN's hands: off
sc['gloves'] = 0.0; sc.keyframe_insert('["gloves"]', frame=S['10b'][0])
const(sc)
for body_, mname in ((MBODY, 'Main_Skin'),):
    me = body_.data; gi = [g.index for g in body_.vertex_groups if 'Hand' in g.name]
    fa = [g.index for g in body_.vertex_groups if g.name.endswith('ForeArm') or 'ForeArmTwist' in g.name]
    at = me.color_attributes.get('glove') or me.color_attributes.new('glove', 'FLOAT_COLOR', 'POINT')
    for v in me.vertices:
        w = sum(g.weight for g in v.groups if g.group in gi) + 0.6 * sum(g.weight for g in v.groups if g.group in fa)
        w = min(1.0, w * 1.4); at.data[v.index].color = (w, w, w, 1)
    m = bpy.data.materials[mname]; N = m.node_tree.nodes; L = m.node_tree.links; Pn = N['Principled BSDF']
    lk = [l for l in L if l.to_node == Pn and l.to_socket.name == 'Base Color']; src = lk[0].from_socket if lk else None
    atn = N.new('ShaderNodeAttribute'); atn.attribute_name = 'glove'
    mr = N.new('ShaderNodeMapRange'); L.new(atn.outputs['Fac'], mr.inputs['Value']); mr.inputs['From Min'].default_value = 0.45; mr.inputs['From Max'].default_value = 0.6
    gv = N.new('ShaderNodeValue'); d = gv.outputs[0].driver_add('default_value'); vv = d.driver.variables.new(); vv.name = 'g'
    vv.targets[0].id_type = 'SCENE'; vv.targets[0].id = sc; vv.targets[0].data_path = '["gloves"]'; d.driver.expression = 'g'
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(mr.outputs['Result'], mu.inputs[0]); L.new(gv.outputs[0], mu.inputs[1])
    mx_ = N.new('ShaderNodeMix'); mx_.data_type = 'RGBA'; L.new(mu.outputs[0], mx_.inputs['Factor'])
    if src: L.new(src, mx_.inputs[6])
    mx_.inputs[7].default_value = (*srgb('#86A9E6'), 1); L.new(mx_.outputs[2], Pn.inputs['Base Color'])

# ================================================================== SECOND (radiographer, S7 only)
stance(SR, [(1, 3.0, -3.0, 135), (S['7a'][0], -1.05, 1.05, -40), (S['7b'][0], 3.0, -3.0, 135)])
for f in (1, FEND): stand_legs(SRIG, f); stand_arms(IKS, f)
for f in (1, FEND):
    for s in 'RL': grip(SRIG, f, s, 'relaxed')
for f, p_, y_ in ((1333, 4, 0), (1420, 10, -10), (1470, 4, 6), (1499, 6, 0)): headk(SRIG, f, p_, y_)
face_beats(SBODY, [(1333, 'focus', 6), (1460, 'talk_up', 4), (1475, 'calm', 6)], FEND, cap={'vis_A': 0.5, 'vis_O': 0.5})
keyhide(SR, [(S['7a'][0], S['7a'][1])])

# ================================================================== drape over WOMAN in the OR (S6-S11): ray-cast onto her + the table
dr_m = mat_basic('Drape', '#3E8FD0', 0.85)
sc.frame_set(1400); vl.update(); dg = bpy.context.evaluated_depsgraph_get()
NX, NY = 40, 70; X0, X1, Y0, Y1 = -0.50, 0.50, -1.02, 0.42
zs = [[0.0] * NX for _ in range(NY)]
hidden_ = []
for o in OB:
    if o.type == 'MESH' and o.name.startswith(('Surg', 'Boom', 'Gantry', 'CeilLight', 'mounted', 'Main_', 'Second_', 'S_', 'OR_Ceiling', 'Scope', 'Trocar')) and not o.hide_get():
        o.hide_set(True); hidden_.append(o)
vl.update(); dg = bpy.context.evaluated_depsgraph_get()
for j in range(NY):
    for i in range(NX):
        x = X0 + (X1 - X0) * i / (NX - 1); y = Y0 + (Y1 - Y0) * j / (NY - 1)
        hit = sc.ray_cast(dg, V((x, y, 1.6)), V((0, 0, -1)))
        z = hit[1].z if hit[0] and hit[1].z > TOP - 0.03 else TOP - 0.30
        zs[j][i] = z
for o in hidden_: o.hide_set(False)
for it in range(6):
    nz = [row[:] for row in zs]
    for j in range(1, NY - 1):
        for i in range(1, NX - 1):
            nz[j][i] = max(zs[j][i], (zs[j][i - 1] + zs[j][i + 1] + zs[j - 1][i] + zs[j + 1][i]) / 4)
    zs = nz
bm = bmesh.new(); vv = [[bm.verts.new((X0 + (X1 - X0) * i / (NX - 1), Y0 + (Y1 - Y0) * j / (NY - 1), zs[j][i] + 0.03)) for i in range(NX)] for j in range(NY)]
for j in range(NY - 1):
    for i in range(NX - 1): bm.faces.new((vv[j][i], vv[j][i + 1], vv[j + 1][i + 1], vv[j + 1][i]))
me = bpy.data.meshes.new('Drape'); bm.to_mesh(me); bm.free(); drape = OB.new('Drape', me); C_PR.objects.link(drape)
sol = drape.modifiers.new('Sol', 'SOLIDIFY'); sol.thickness = 0.006; sub = drape.modifiers.new('Sub', 'SUBSURF'); sub.levels = sub.render_levels = 1
for p_ in me.polygons: p_.use_smooth = True
me.materials.append(dr_m)
keyhide(drape, [(S['6a'][0], FEND)])
# laparoscope (S6a): steel shaft + black camera head + cable, Child Of MAIN's right hand bone
scm = mat_basic('Scope', '#D5DBE0', 0.2, metal=1.0); sch = mat_basic('ScopeHead', '#1E2329', 0.35)
bpy.ops.mesh.primitive_cylinder_add(radius=0.005, depth=0.30, vertices=20); shaft = bpy.context.active_object; shaft.name = 'Scope'
for v in shaft.data.vertices: v.co.z -= 0.15
shaft.data.materials.append(scm); link_to(shaft, C_PR)
bpy.ops.mesh.primitive_cylinder_add(radius=0.016, depth=0.075, vertices=24); head = bpy.context.active_object; head.name = 'Scope_Head'
for v in head.data.vertices: v.co.z += 0.03
head.data.materials.append(sch); link_to(head, C_PR); head.parent = shaft
bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.05, vertices=24, location=(0, 0, -0.0)); trocar = bpy.context.active_object; trocar.name = 'Trocar'
trocar.data.materials.append(mat_basic('TrocarM', '#2E3A46', 0.4)); link_to(trocar, C_PR)
sc.frame_set(1110); vl.update()
hb = MRIG.pose.bones[P + 'RightHand']; HM = MRIG.matrix_world @ hb.matrix
palm = HM @ V((0, hb.length * 0.9, 0.0))
port_pt = V((MAIN_OR[0], MAIN_OR[1], 0)) + V((0.34 + 0.02, -0.10, 0))
port_pt.z = TOP + 0.255
trocar.location = port_pt
# scope: shaft top in the palm, vertical, its bottom inside the trocar; keyed in world (follows the hand's z only)
def scope_at(f):
    sc.frame_set(f); vl.update(); HMf = MRIG.matrix_world @ MRIG.pose.bones[P + 'RightHand'].matrix
    pf = HMf @ V((0, MRIG.pose.bones[P + 'RightHand'].length * 0.95, 0))
    shaft.location = V((port_pt.x, port_pt.y, pf.z - 0.02)); shaft.rotation_euler = (0, 0, 0)
    shaft.keyframe_insert('location', frame=f)
print('SCOPE', flush=True)
for f in list(range(S['6a'][0], S['6a'][1] + 1, 3)) + list(range(1871, 1916, 3)) + list(range(2011, 2048, 3)): scope_at(f)
print('SCOPE_DONE', flush=True)
keyhide(shaft, [(S['6a'][0], S['6a'][1]), (1871, 1915), (2011, 2047)]); keyhide(trocar, [(S['6a'][0], S['10a'][1])])

# ================================================================== the needles
NR, NSK, NAB = OB['Needle_Real'], OB['Needle_Skin'], OB['Needle_Ab']
hoop = OB['Hoop']
# hoop rests on her lap (S4a): world placement from the seated pose, then held still
sc.frame_set(S['4a'][0]); vl.update()
th = [(WRIG.matrix_world @ WRIG.pose.bones[P + n].tail) for n in ('LeftUpLeg', 'RightUpLeg')]
hz = [(WRIG.matrix_world @ WRIG.pose.bones[P + n].head) for n in ('LeftUpLeg', 'RightUpLeg')]
lap = WR.matrix_world @ V((0.30, 0.0, HZ_W + 0.025))
hoop.location = lap; hoop.rotation_euler = (math.radians(14), 0, 0); hoop.keyframe_insert('location', frame=S['4a'][0]); hoop.keyframe_insert('rotation_euler', frame=S['4a'][0])
hoop.location = V((H0.x + 0.14, SEAT_Y0 + 0.10, SEAT_Z + 0.008)); hoop.rotation_euler = (0, 0, 0)
hoop.keyframe_insert('location', frame=S['4b'][0]); hoop.keyframe_insert('rotation_euler', frame=S['4b'][0]); const(hoop)
keyhide(hoop, [(S['4a'][0], S['4b'][1])])
sc['LAP'] = list(lap)
# the needle: stuck in the hoop fabric (S4a), slides out and drops onto the cushion at f680, lies on the cushion (S4b)
hoopM = hoop.matrix_world.copy()
sc.frame_set(S['4a'][0]); vl.update(); hoopM = hoop.matrix_world.copy()
n_in = hoopM @ V((0.03, -0.02, 0.0)); NR.rotation_mode = 'XYZ'
def nkey(o, f, loc, rot):
    o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
cush = V((H0.x + 0.02, SEAT_Y0 + 0.07, SEAT_Z + 0.004))
nkey(NR, S['4a'][0], n_in, (50, 0, 25)); nkey(NR, 676, n_in, (50, 0, 25))
nkey(NR, 684, n_in + V((-0.03, 0.0, -0.05)), (20, 20, 60)); nkey(NR, 694, cush, (0, 0, 70))
nkey(NR, S['4b'][0], cush, (0, 0, 70)); nkey(NR, S['4b'][1], cush, (0, 0, 70))
# S11: on the steel tray beside the ruler (0 -> 4 cm), parallel to it
tray = V(sc['NEEDLE_TRAY'])
nkey(NR, S['11'][0], tray, (0, 0, 0)); nkey(NR, FEND, tray, (0, 0, 0))
keyhide(NR, [(S['4a'][0], S['4b'][1])])
keyhide(OB['Ruler'], [])   # v7: the tray shot is gone (the film ends on her face)
# S5: the macro needle on the skin section: point-first through the skin into the fat (35° diagonal), on the cut plane (y = SC0.y)
d5 = V((math.sin(math.radians(35)), 0, -math.cos(math.radians(35))))
def n5(f, s):            # s = tip depth below the skin surface (m, section units)
    tip = SC0 + V((-0.02, 0.0, 1.0)) + d5 * s
    NSK.location = tip; NSK.rotation_mode = 'QUATERNION'; NSK.rotation_quaternion = (-d5).to_track_quat('Y', 'Z')
    NSK.keyframe_insert('location', frame=f); NSK.keyframe_insert('rotation_quaternion', frame=f)
for f, s in ((882, -0.05), (888, -0.045), (940, 0.10), (965, 0.20), (1045, 0.205)): n5(f, s)
keyhide(NSK, [(S['5'][0], S['5'][1])])
# S8/S9: the needle in the fat beside the colon; the grasper comes down the port, grips the eye end, draws it up and out
NREST = V(sc['NEEDLE_AB_REST']); dAB = V((math.cos(math.radians(-20)), 0, math.sin(math.radians(-20))))
GS = OB['Grasper']; PORT_X = OB['Port'].location.x
def nab(f, eye, axis):
    NAB.rotation_mode = 'QUATERNION'; ax = V(axis).normalized()
    NAB.location = V(eye) - ax * 0.16; NAB.rotation_quaternion = ax.to_track_quat('Y', 'Z')
    NAB.keyframe_insert('location', frame=f); NAB.keyframe_insert('rotation_quaternion', frame=f)
EYE0 = V((PORT_X, SC0.y, 0.975)); AX0 = V((-0.85, 0, 0.52))     # eye end under the port, tip toward the colon (down-right)
nab(1641, EYE0, AX0); nab(1935, EYE0, AX0)
# v8: while it is drawn up the needle sits 1.2 cm in front of the cut face, so the wavy fat surface never slices it into pieces
FWD = V((0, -0.012, 0))
nab(1965, EYE0 + FWD + V((0, 0, 0.05)), V((-0.3, 0, 0.95))); nab(1990, EYE0 + FWD + V((0, 0, 0.17)), V((0.0, 0, 1)))
nab(2040, EYE0 + FWD + V((0, 0, 0.62)), V((0.0, 0, 1)))
keyhide(NAB, [(S['8'][0], S['9'][1])])
def gk(f, z, jaw):
    GS.location = (PORT_X, SC0.y, z); GS.keyframe_insert('location', frame=f)
    for i, sg in enumerate((-1, 1)):
        j = OB[f'Grasper_Jaw{i}']; j.rotation_euler = (0, math.radians(sg * jaw), 0); j.keyframe_insert('rotation_euler', frame=f)
gk(1884, 1.55, 18); gk(1925, EYE0.z + 0.035, 18); gk(1935, EYE0.z + 0.035, 2); gk(1965, EYE0.z + 0.085, 2); gk(1990, EYE0.z + 0.205, 2)
gk(2040, EYE0.z + 0.655, 2)
keyhide(GS, [(S['9'][0], S['9'][1])])
# fat glow on "fatty" (f1757), lime colon rim on "colon" (f1831), green sweep on the intestines (S10a)
def glow(mname, hexc, keys, edge=(0.35, 0.8)):
    """client rule Dec 28: no rings; the subject's OWN OUTLINE glows neon (rim/edge glow from the facing angle) while its surface
    keeps its colours, only while the VO names it, fading in/out over ~0.3 s (18 frames)."""
    m = bpy.data.materials[mname]; N = m.node_tree.nodes; L = m.node_tree.links; Pn = N['Principled BSDF']
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    mr = N.new('ShaderNodeMapRange'); L.new(lw.outputs['Facing'], mr.inputs['Value'])
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = edge
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (0, 0, 0, 1); mx.inputs[7].default_value = (*srgb(hexc), 1)
    L.new(mr.outputs['Result'], mx.inputs['Factor']); L.new(mx.outputs[2], Pn.inputs['Emission Color'])
    Pn.inputs['Emission Strength'].default_value = 0.0; Pn.inputs['Emission Strength'].keyframe_insert('default_value', frame=1)
    for f, v in keys: Pn.inputs['Emission Strength'].default_value = v; Pn.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
def win(f0, f1, v): return [(f0 - 18, 0.0), (f0, v), (f1, v), (f1 + 18, 0.0)]
# VO-named only: "fatty tissue" 29.26-29.56 s, "colon" 30.50 s, "puncture in her intestines" 35.24-36.5 s (S10a runs to f2170)
# (fat: its outline at the cut plane is too thin to glow visibly; no highlight rather than a ring)
glow('Sec_Colon', '#7FE33A', win(1831, 1856, 3.0) + win(2148, 2170, 3.0))
glow('Sec_Intest', '#7FE33A', win(2148, 2170, 3.0))
# the needle: "pushing it ... through her skin" (14.68-15.96 s), "located it" (27.12 s), "removed the needle" (31.48-32.18 s)
glow(NR.data.materials[0].name, '#FFE24A', win(900, 958, 7.0) + win(1628, 1660, 7.0) + win(1902, 1940, 7.0), edge=(0.1, 0.6))

# ================================================================== gantry: S2 rolls over her abdomen; S7 rolls in for the X-rays
G = OB['Gantry']; G0 = G.location.copy()
def gant(f, y): G.location = (G0.x, y, G0.z); G.keyframe_insert('location', frame=f)
gant(1, G0.y); gant(265, G0.y); gant(380, 0.35); gant(400, 0.35); gant(401, G0.y)
gant(1333, G0.y); gant(1400, G0.y); gant(1490, 0.30); gant(1499, 0.30); gant(1500, G0.y)
const(G)
for fc in iter_fcurves(G.animation_data.action):
    for k in fc.keyframe_points:
        if int(k.co.x) in (265, 1400): k.interpolation = 'BEZIER'

# ================================================================== the scope view still (rendered from Set L) for the boom monitor
lap_png = os.path.join(TEX, 'lap_view.png')
if not os.path.exists(lap_png):
    cam_l = bpy.data.cameras.new('LapCam'); cam_l.lens = 20; co = OB.new('LapCam', cam_l); sc.collection.objects.link(co)
    co.location = L0 + V((0, -0.36, 0.04)); co.rotation_euler = (math.radians(86), 0, 0)
    old = sc.camera; sc.camera = co; r = sc.render; rx, ry = r.resolution_x, r.resolution_y
    hid = [c for c in sc.collection.children if c.name != 'SET_L' and not c.hide_render]
    for c in hid: c.hide_render = True
    r.resolution_x, r.resolution_y = 1350, 1200; sc.cycles.samples = 32; print('LAP_RENDER', flush=True); r.filepath = lap_png; r.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True); sc.camera = old
    for c in hid: c.hide_render = False
    r.resolution_x, r.resolution_y = rx, ry
    bpy.data.objects.remove(co)
bpy.data.images.load(lap_png, check_existing=True)

# ================================================================== boom monitor image switching
BOOM = OB['BoomMon_Screen']; m = BOOM.data.materials[0]; N = m.node_tree.nodes; L = m.node_tree.links; E = N['E']; MP = N['MAP']
seq = [(1, 'scan_d1.png'), (63, 'scan_d1_ruler.png'), (401, 'compare_a0.png'), (439, 'compare_a1.png'), (1125, 'lap_view.png'),
       (1500, 'xr_0.png'), (1540, 'xr_45.png'), (1568, 'xr_90.png'), (1625, 'xr_90_found.png'), (2048, 'lap_view.png')]
names = []
for f, n in seq:
    if n not in names: names.append(n)
tex = {}
for n in names:
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TEX, n), check_existing=True); t.extension = 'EXTEND'; L.new(MP.outputs[0], t.inputs['Vector']); tex[n] = t
out = tex[names[0]].outputs['Color']; sel = {}
for n in names[1:]:
    mxn = N.new('ShaderNodeMix'); mxn.data_type = 'RGBA'; L.new(out, mxn.inputs[6]); L.new(tex[n].outputs['Color'], mxn.inputs[7]); out = mxn.outputs[2]; sel[n] = mxn
L.new(out, E.inputs['Color'])
for f, n in seq:
    for nn, mxn in sel.items():
        mxn.inputs['Factor'].default_value = 1.0 if nn == n else 0.0; mxn.inputs['Factor'].keyframe_insert('default_value', frame=f)
# the scope view pans (its image is wider than the screen): scale x 0.5, location x sweeps left -> right -> left
for f, sx, lx in ((1, 1, 0), (1124, 1, 0), (1125, 0.5, 0.05), (1170, 0.5, 0.35), (1210, 0.5, 0.12), (1250, 0.5, 0.30), (1499, 0.5, 0.30),
                  (1500, 1, 0), (2047, 1, 0), (2048, 0.5, 0.25), (2200, 0.5, 0.25)):
    MP.inputs['Scale'].default_value = (sx, 1, 1); MP.inputs['Scale'].keyframe_insert('default_value', frame=f)
    MP.inputs['Location'].default_value = (lx, 0, 0); MP.inputs['Location'].keyframe_insert('default_value', frame=f)
ad = m.node_tree.animation_data
for fc in iter_fcurves(ad.action):
    for k in fc.keyframe_points:
        k.interpolation = 'BEZIER' if ('Location' in fc.data_path or 'inputs[1]' in fc.data_path) and 1125 <= k.co.x < 1250 else 'CONSTANT'
# the vitals trace scrolls
VIT = OB.get('VitalsMon_Screen')
if VIT and 'MAP' in VIT.data.materials[0].node_tree.nodes:
    MPv = VIT.data.materials[0].node_tree.nodes['MAP']
    MPv.inputs['Location'].default_value = (0, 0, 0); MPv.inputs['Location'].keyframe_insert('default_value', frame=1)
    MPv.inputs['Location'].default_value = (-FEND / 60 * 0.25, 0, 0); MPv.inputs['Location'].keyframe_insert('default_value', frame=FEND)
    for fc in iter_fcurves(VIT.data.materials[0].node_tree.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'

exec(open(os.path.join(HERE, 'camera.py')).read())

# the SUR table column carried a chevron test texture: plain brushed steel
tcm = mat_basic('TableColumnSteel', '#B9C1C8', 0.35, metal=0.8)
for n_ in ('Table_Column', 'Table_Base'):
    o_ = OB.get(n_)
    if o_: o_.data.materials.clear(); o_.data.materials.append(tcm)
# ------------------------------------------------------------------ render settings (package = 1080x1920 60 fps)
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
sc.cycles.samples = 96; sc.cycles.use_denoising = True; r.use_persistent_data = False
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False)
print('ANIM_SAVED', OUT)
