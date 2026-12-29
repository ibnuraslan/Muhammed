# exec'd from film.py: acting. MAIN (patient) on the table: flat and swollen for the scan (f1-366), back raised and flat-bellied for
# the payoff (f1217-end). OLDER (doctor) at the monitor then at the tray, SECOND (doctor) at the scanner panel then at the foot.
# The scanner gantry glides over his abdomen. Stage: the scope journey + the grab (keyed on the stage objects from stage.py).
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
    for f, x, y, yaw in keys:
        root.location = (x, y, 0); root.rotation_euler = (0, 0, math.radians(yaw))
        root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
    for fc in iter_fcurves(root.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
def stand_arms(T, f, h=1.0, sway=0.0):
    for s, sg in (('R', -1), ('L', 1)):
        hand_local(T, s, f, (0.06 + sway * sg, sg * 0.215, 0.80 * h), (0.10, sg * 0.05, -1), (0, -sg, 0), (-0.45, sg * 0.35, 1.05 * h))
def stand_legs(rig, f):
    key_pose(rig, f, {'LeftUpLeg': (2, 0, 0), 'RightUpLeg': (2, 0, 0), 'LeftLeg': (-3, 0, 0), 'RightLeg': (-3, 0, 0)})
def headk(rig, f, pitch=0.0, yaw=0.0, tilt=0.0, lean=0.0):
    key_pose(rig, f, {'Spine1': (lean * 0.5, yaw * 0.2, 0), 'Spine2': (lean * 0.5, yaw * 0.2, 0),
                      'Neck': (pitch * 0.4, yaw * 0.3, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.5, tilt * 0.6)})
def talk(f0, f1, moods=('talk_A', 'talk_E', 'talk_O', 'talk_M'), step=(7, 10), extra=None):
    out = []; f = f0; i = 0
    while f < f1:
        nm = moods[i % len(moods)] if rnd.random() > 0.25 else rnd.choice(moods)
        if extra and rnd.random() < 0.18: nm = rnd.choice(extra)
        out.append((f, nm, 3)); f += rnd.randint(*step); i += 1
    return out

# ================================================================== MAIN on the table
HIPW = V((0, 0.12, TOP + 0.11))
def lie(f, theta):
    Rflat = Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0)))
    R = Matrix.Rotation(math.radians(theta), 3, 'X') @ Rflat
    MR.matrix_world = R.to_4x4(); MR.location = HIPW - R @ V((0, 0, HZ_M))
    MR.keyframe_insert('location', frame=f); MR.keyframe_insert('rotation_euler', frame=f)
    hb = OB['TableBack']; hb.rotation_euler = (math.radians(theta), 0, 0); hb.keyframe_insert('rotation_euler', frame=f)
def legs_or(f, theta, feet=-20.0):
    key_pose(MRIG, f, {'LeftUpLeg': (theta + 2.5 + theta * 0.15, 0, 0), 'RightUpLeg': (theta + 2.5 + theta * 0.15, 0, 0), 'LeftLeg': (-6, 0, 0), 'RightLeg': (-6, 0, 0),
                       'LeftFoot': (feet, 0, 0), 'RightFoot': (feet, 0, 0)})
TH_END = 34
for f, th in ((1, 0), (P_IN, 0), (P_IN + 1, TH_END), (FEND, TH_END)):
    lie(f, th); legs_or(f, th)
for idb in (MR, OB['TableBack']):
    for fc in iter_fcurves(idb.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
legs_or(1500, TH_END, -26); legs_or(1530, TH_END, -16)
key_swell(1, 1.0); key_swell(P_IN, 1.0); key_swell(P_IN + 1, 0.0); key_swell(FEND, 0.0)
for w in WARPS:
    pass
# belly point in MAIN's root space (front of the swollen belly)
sc.frame_set(1); vl.update()
BELLY_L = MR.matrix_world.inverted() @ (MRIG.matrix_world @ MRIG.pose.bones[P + 'Spine'].head)
BX = front_x + 0.075; BXF = front_x + 0.014; BZ = belly_rest.z
print('BELLY_L', tuple(BELLY_L))
def side_arm(f, s, sg):
    hand_local(IKM, s, f, (-0.03, sg * 0.27, HZ_M - 0.10), (0.05, sg * 0.1, -1.0), (-1, 0, 0), (0.25, sg * 0.60, 1.0))
def belly_hand(f, s, sg, dz=0.0, dy=0.0, lift=0.0, flat=False):
    hand_local(IKM, s, f, ((BXF if flat else BX) + lift, sg * 0.03 + dy, BZ + dz), (-0.15, -sg * 1.0, -0.25), (-1, 0, 0), (0.15, sg * 0.55, BZ + 0.05))
# S1: right hand rubbing the swollen belly, left arm at his side; S2: hand stays, head turns to the monitor
for f in range(1, 361, 24):
    belly_hand(f, 'R', -1, dz=0.03 * math.sin(f / 24 * 2.1), dy=0.02 * math.cos(f / 24 * 2.1))
for f in (1, 366): side_arm(f, 'L', 1)
for f in (1, 366):
    grip(MRIG, f, 'R', 'flat'); grip(MRIG, f, 'L', 'relaxed')
# END: right hand pats the flat belly (f1450-1540), left thumbs-up (f1560-end); before that both relaxed on the belly / side
for f in (1217, 1440): belly_hand(f, 'R', -1, flat=True); side_arm(f, 'L', 1)
for k_, f in enumerate(range(1452, 1546, 12)): belly_hand(f, 'R', -1, flat=True, lift=(0.03 if k_ % 2 else 0.0), dz=0.01 * (k_ % 3))
side_arm(1217, 'L', 1); side_arm(FEND, 'L', 1); grip(MRIG, 1217, 'L', 'relaxed'); grip(MRIG, FEND, 'L', 'relaxed')
belly_hand(1552, 'R', -1, flat=True)
belly_hand(1566, 'R', -1, flat=True, lift=0.05, dz=0.03)          # director audit: he lifts his hand ...
belly_hand(1580, 'R', -1, flat=True, lift=0.0, dz=0.0)            # ... lays it on his (flat) stomach
for k_, f in enumerate(range(1596, FEND + 1, 15)): belly_hand(f, 'R', -1, flat=True, dz=0.015 * math.sin(k_ * 1.4), dy=0.012 * math.cos(k_ * 1.4))
for f, ln, p_ in ((1548, 0, 6), (1572, -5, 2), (1596, 7, 10), (1622, 2, 8), (FEND, 1, 7)):   # breath in, long exhale, settle
    headk(MRIG, f, p_, -6, 0, ln)
for f in (1217, 1552, FEND): grip(MRIG, f, 'R', 'flat')
# head: S1 lifts to look down at his belly + winces, follows the gantry; S2 turns to the monitor (his left = +X)
for f, p_, y_, t_ in [(1, 22, -6, 0), (40, 26, 4, 0), (72, 30, -2, 0), (100, 18, -12, 0), (140, 12, -20, 0), (190, 10, -34, 0),
                      (250, 12, -38, 2), (300, 10, -34, 0), (366, 12, -30, 0),
                      (1217, 6, -10, 0), (1300, 8, 18, 0), (1380, 10, 24, 0), (1450, 22, 2, 0), (1520, 18, -4, 0)]:
    headk(MRIG, f, p_, y_, t_)
fb_M = [(1, 'wince', 3), (30, 'worried', 6), (72, 'wince', 5), (110, 'worried', 6), (151, 'eyeswide', 5), (200, 'worried', 6),
        (236, 'disbelief', 5), (300, 'worried', 6), (1217, 'calm', 6), (1300, 'surprise', 6), (1330, 'eyeswide', 5), (1380, 'disbelief', 6),
        (1425, 'surprise', 5), (1450, 'relief', 8), (1500, 'smile', 6), (1530, 'grin', 8), (1560, 'relief', 6), (1584, 'talk_O', 6), (1604, 'relief', 8), (1616, 'smile', 8), (FEND - 8, 'grin', 6)]
face_beats(MBODY, fb_M, FEND)
blinks(MBODY, [55, 180, 290, 1240, 1350, 1470, 1596, 1626])
# ---- the gantry glides from the head end over his abdomen (f1-110), sits there through S2, parked back at the head end at the end
G = OB['Gantry']; GY0 = G.location.y; GY1 = 0.40
for f, y in ((1, 1.15), (92, GY1), (132, GY1), (186, GY0), (FEND, GY0)):
    G.location.y = y; G.keyframe_insert('location', index=1, frame=f)
for fc in iter_fcurves(G.animation_data.action):
    for k in fc.keyframe_points:
        k.interpolation = 'BEZIER'
for o_ in (OB['Gantry_LaserLine'],):
    pass

# ================================================================== doctors
OLD_MON = (0.42, 1.52, -58)          # beside the monitor's left edge, facing it
OLD_TRAY = (-1.47, -0.56, 0)       # behind the tray, facing the camera side (-Y)
stance(OR_, [(1, *OLD_MON), (P_OUT + 1, *OLD_TRAY)])          # v204: he watches the scope view on the monitor during the procedure
SEC_PANEL = (1.48, 0.25, 175)
SEC_FOOT = (0.62, -1.02, 125)
stance(SR, [(1, *SEC_PANEL), (P_IN + 1, *SEC_FOOT)])
for f in (1, P_IN + 1, FEND):
    stand_legs(ORIG, f); stand_legs(SRIG, f)
for f in (1, 150, 366, 1217, FEND): stand_arms(IKO, f); stand_arms(IKS, f)
# OLDER: lean in to the screen on "discovered" + an open-hand gesture at chest height toward the screen on "mass of metal"
hand_local(IKO, 'R', 200, (0.36, -0.22, 1.08), (0.85, 0.15, 0.25), (0.1, 0.25, 1.0), (-0.15, -0.6, 0.95)); grip(ORIG, 200, 'R', 'open')
hand_local(IKO, 'R', 250, (0.38, -0.21, 1.10), (0.85, 0.15, 0.25), (0.1, 0.25, 1.0), (-0.15, -0.6, 0.95))
stand_arms(IKO, 300); grip(ORIG, 1, 'R', 'relaxed'); grip(ORIG, 300, 'R', 'relaxed'); grip(ORIG, 1, 'L', 'relaxed'); grip(ORIG, FEND, 'L', 'relaxed')
# OLDER at the tray: open-hand presentation over the tray on "30 metal keys" (hand 25 cm above the keys, no contact)
stand_arms(IKO, 1300); stand_arms(IKO, 1400)
stand_arms(IKO, 1450); grip(ORIG, 1450, 'L', 'relaxed'); grip(ORIG, 1217, 'R', 'relaxed'); grip(ORIG, FEND, 'R', 'relaxed')
for f in (1, FEND): grip(SRIG, f, 'R', 'relaxed'); grip(SRIG, f, 'L', 'relaxed')
for f, p_, y_, t_, ln in [(1, 6, 0, 0, 0), (120, 8, 6, 0, 0), (151, 6, 0, 0, 6), (200, 4, 4, 0, 14), (260, 6, -2, 0, 12), (330, 8, -16, 0, 4), (600, 8, -6, 0, 8), (628, 12, 4, 2, 12), (656, 10, -2, 0, 10), (944, 10, -4, 0, 10), (972, 14, 6, 0, 14), (998, 12, 0, 0, 12),
                          (1217, 24, 0, 0, 10), (1300, 26, 6, 0, 12), (1380, 22, -8, 0, 10), (1450, 8, 30, 0, 2), (FEND, 8, 26, 0, 2)]:
    headk(ORIG, f, p_, y_, t_, ln)
fb_O = [(1, 'focus', 6), (151, 'surprise', 5), (183, 'disbelief', 6), (600, 'focus', 6), (630, 'worried', 6), (944, 'focus', 6), (975, 'squint', 6)] + talk(210, 300, moods=('talk_O', 'talk_A', 'talk_E')) + \
       [(305, 'focus', 6), (1217, 'focus', 6), (1300, 'proud', 8)] + talk(1320, 1420, moods=('talk_A', 'talk_E', 'talk_M'), extra=('smile',)) + \
       [(1430, 'smile', 6), (1500, 'grin', 8)]
face_beats(OBODY, fb_O, FEND)
for f, p_, y_, t_ in [(1, 4, -10, 0), (100, 6, 10, 0), (151, 4, 30, 0), (250, 6, 36, 0), (330, 4, 20, 0),
                      (1217, 6, -14, 0), (1400, 8, -20, 0), (1450, 4, 0, 0), (FEND, 4, 6, 0)]:
    headk(SRIG, f, p_, y_, t_)
CAP_S = {'vis_A': 0.5, 'vis_O': 0.5, 'surprised': 0.5}
face_beats(SBODY, [(1, 'focus', 6), (151, 'eyeswide', 6), (200, 'worried', 8), (1217, 'neutral', 6), (1320, 'surprise', 6),
                   (1450, 'smile', 8), (1530, 'grin', 8)], FEND, cap=CAP_S)
blinks(OBODY, [90, 280, 1260, 1480], keys=('blink_R', 'blink_L')); blinks(SBODY, [60, 230, 1290, 1520])

# ================================================================== stage: the scope journey + the grab
cum_entry = min(range(len(SC_PATH)), key=lambda i: (SC_PATH[i] - entry).length); S_ENTRY = cum[cum_entry]
cum_card = min(range(len(SC_PATH)), key=lambda i: (SC_PATH[i] - OES[-1]).length); S_CARD = cum[cum_card]
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def s_of(f):
    if f <= 367: return S_ENTRY - 0.30
    if f <= 415: return S_ENTRY - 0.30 + 0.30 * ease((f - 367) / 48)
    if f <= 485: return S_ENTRY + (S_CARD - S_ENTRY) * ((f - 415) / 70) ** 0.9
    if f <= 525: return S_CARD + (SLEN - S_CARD) * ease((f - 485) / 40)
    if f <= 1035: return SLEN - (0.004 if 590 < f < 640 else 0.0) * math.sin((f - 590) / 50 * math.pi)
    if f <= 1162: return SLEN - (SLEN - S_ENTRY + 0.02) * ease((f - 1035) / 127)
    return S_ENTRY - 0.02 - 0.28 * ease((f - 1162) / 54)
def jaw_of(f):
    ext = 0.010 * ease((f - 905) / 45) if f < 1040 else 0.010
    if f < 960: op = 0.0
    elif f < 1000: op = 32 * ease((f - 960) / 40)
    elif f < 1019: op = 32 - 26 * ease((f - 1000) / 19)
    else: op = 6.0
    return ext, op
for f in range(360, P_OUT + 2, 2):
    e_, o_ = jaw_of(f); key_scope(f, s_of(f), e_, o_)
for idb in (TIP, cu):
    if idb.animation_data:
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
# the grabbed key: the top front key of the pile
sc.frame_set(1019); vl.update()
tipM = TIP.matrix_world.copy(); tip_end = tipM @ V((0, 0, 0.014))
GK = min(PILE[:30], key=lambda o_: (o_.matrix_world.translation - tip_end).length)
GK_M0 = GK.matrix_world.copy()
bowR = 0.0125 * GK.scale.x
HOLD = Matrix.Translation(V((0, 0, 0.012 + bowR))) @ Matrix.Rotation(math.radians(-90), 4, 'Y') @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Scale(GK.scale.x, 4)
GK.rotation_mode = 'QUATERNION'
def key_gk(f, M):
    loc, q, s_ = M.decompose(); GK.location = loc; GK.rotation_quaternion = q; GK.scale = s_
    GK.keyframe_insert('location', frame=f); GK.keyframe_insert('rotation_quaternion', frame=f); GK.keyframe_insert('scale', frame=f)
key_gk(1, GK_M0); key_gk(1019, GK_M0)
for f in range(1021, P_OUT + 2, 2):
    sc.frame_set(f); vl.update(); Mj = TIP.matrix_world @ HOLD
    if f < 1040:
        t = ease((f - 1019) / 21); l0, q0, s0 = GK_M0.decompose(); l1, q1, s1 = Mj.decompose()
        Mj = Matrix.LocRotScale(l0.lerp(l1, t), q0.slerp(q1, t), s0.lerp(s1, t))
    key_gk(f, Mj)
for fc in iter_fcurves(GK.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
hide_ranges(GK, [(1, P_OUT + 1)])
# stage figure: gentle breathing (the stage torso scales 0.6% in x around the spine)
