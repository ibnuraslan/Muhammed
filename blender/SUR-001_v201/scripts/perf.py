# exec'd from film.py: the performances. MAIN (patient) on the OR table, then in the ward bed; OLDER and SECOND stances,
# arms (IK targets parented to each root, keyed in root space), the knife withdrawal, faces and blinks.
rnd = random.Random(1001)
SPAN = (1, FEND)

# ------------------------------------------------------------------ helpers
def hand_frame(side, fingers, palm):
    """rotation matrix for a hand target: local Y = fingers, palm normal from `palm` (C27 convention)."""
    Y = V(fingers).normalized(); pn = V(palm); pn = (pn - pn.dot(Y) * Y).normalized()
    Z = -pn if side == 'R' else pn
    X = Y.cross(Z); return Matrix((X, Y, Z)).transposed()
def wrist_for(palm_c, M, side):
    pn = -M.col[2] if side == 'R' else M.col[2]
    return V(palm_c) - M.col[1] * 0.085 - pn * 0.028
def parent_ik(T, root):
    for s in ('R', 'L'):
        for o in T[s][:2]: o.parent = root
parent_ik(IKM, MR); parent_ik(IKO, OR_); parent_ik(IKS, SR)
def hand_local(T, side, f, palm_c, fingers, palm, pole, infl=1.0):
    """everything in the character root's local space (rig faces +X, left = +Y)."""
    M = hand_frame(side, fingers, palm); key_ik_m(T, side, f, wrist_for(palm_c, M, side), M, V(pole), infl)
def root_inv(root, f):
    sc.frame_set(f); return root.matrix_world.inverted()
def hand_world(T, root, side, f, palm_c, fingers, palm, pole):
    """world-space hand goal -> converted into the (static at f) root space"""
    Mi = root_inv(root, f); R3 = Mi.to_3x3()
    M = hand_frame(side, fingers, palm)
    w = wrist_for(palm_c, M, side)
    key_ik_m(T, side, f, Mi @ w, (R3 @ M).normalized(), Mi @ V(pole))
def stance(root, keys):
    """(frame, x, y, yaw) CONSTANT holds (characters only jump off-camera)."""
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

# ================================================================== MAIN on the OR table (f1 - 3521)
HIPW = V((0, 0.12, TOP + 0.11))
def lie(f, theta):
    Rflat = Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0)))
    R = Matrix.Rotation(math.radians(theta), 3, 'X') @ Rflat
    MR.matrix_world = R.to_4x4(); MR.location = HIPW - R @ V((0, 0, HZ_M))
    MR.keyframe_insert('location', frame=f); MR.keyframe_insert('rotation_euler', frame=f)
    hb = OB['TableBack']; hb.rotation_euler = (math.radians(theta), 0, 0); hb.keyframe_insert('rotation_euler', frame=f)
def legs_or(f, theta, rknee=0.0, feet=-20.0):
    key_pose(MRIG, f, {'LeftUpLeg': (theta, 0, 0), 'RightUpLeg': (theta + rknee, 0, 0), 'LeftLeg': (-6, 0, 0), 'RightLeg': (-6 - rknee * 1.8, 0, 0),
                       'LeftFoot': (feet, 0, 0), 'RightFoot': (feet - rknee * 0.3, 0, 0)})
for f, th in ((1, 40), (1000, 40), (1090, 0), (3521, 0)):
    lie(f, th)
for fc in iter_fcurves(MR.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'BEZIER'
for f, th in ((1, 40), (800, 40), (1000, 40), (1090, 0), (3521, 0)): legs_or(f, th)
legs_or(812, 40, 34, -10); legs_or(826, 40, 36, -32); legs_or(842, 40, 0, -20)
# arms: hands rest on the thighs (raised back), at the sides when flat; S4 forearm lift + open/close
def lap(f, th):
    k = th / 40.0
    for s, sg in (('R', -1), ('L', 1)):
        pc = V((0.17 * k + (-0.03) * (1 - k), sg * (0.15 * k + 0.26 * (1 - k)), 0.80 * k + 0.86 * (1 - k)))
        fing = V((0.55 * k + 0.05, sg * 0.1, -1.0 * (1 - k) - 0.6 * k)); palm = V((-1, 0, 0)) if k < 0.5 else V((-0.6, 0, -0.5))
        hand_local(IKM, s, f, pc, fing, palm, (0.25, sg * 0.60, 1.0))
for f in (1, 400, 520, 700, 735): lap(f, 40)
# S3 open-palm gesture with the left hand on "talking" (f520-585), hand well away from the face
hand_local(IKM, 'L', 540, (0.36, 0.26, 1.02), (0.5, 0.25, 0.6), (0.3, 0.1, 1.0), (0.1, 0.65, 1.0)); grip(MRIG, 540, 'L', 'flat')
hand_local(IKM, 'L', 568, (0.37, 0.27, 1.04), (0.5, 0.3, 0.6), (0.3, 0.1, 1.0), (0.1, 0.65, 1.0)); lap(600, 40)
# S4 forearms up (f750-790), hands open / close twice, back down (f800)
for f, pr in ((752, 'open'), (762, 'fist'), (772, 'open'), (782, 'fist'), (792, 'relaxed')):
    for s, sg in (('R', -1), ('L', 1)):
        if f <= 782:
            hand_local(IKM, s, f, (0.36, sg * 0.20, 1.06), (0.45, sg * 0.15, 0.85), (0.6, 0, -0.4) if s == 'R' else (-0.6, 0, 0.4), (0.0, sg * 0.6, 0.95))
        grip(MRIG, f, s, pr)
for f in (742,):
    for s in ('R', 'L'): grip(MRIG, f, s, 'relaxed')
lap(805, 40); lap(1000, 40); lap(1090, 0); lap(3521, 0)
for f in (1, 3521):
    for s in ('R', 'L'): grip(MRIG, f, s, 'relaxed')
# head: talking motion (small yaw/pitch every ~0.5 s), the S3 sag and recovery, S4 nods, S5 glance down-right, S6 still
hk = [(1, 6, -4, 2), (40, 4, 2, -2), (75, 8, -6, 3), (120, 10, -10, 0), (160, 6, -2, -2), (203, 2, 4, 0), (250, 9, 8, -3), (300, 4, 3, 2),
      (340, 8, 10, 0), (381, 6, 2, 0), (405, 4, 0, 0), (428, -6, 4, 12), (446, -4, 2, 8), (470, 6, -2, -2), (500, 8, -6, 0), (540, 5, 4, 2),
      (585, 7, -4, -2), (630, 6, -3, 0), (655, 16, -2, 0), (668, 2, -2, 0), (682, 16, -2, 0), (697, 4, 0, 0), (740, 12, 0, 0), (800, 18, 0, 0),
      (845, 6, -6, 0), (880, 14, -14, 2), (930, 10, -16, 0), (980, 6, -6, -2), (1030, 4, -2, 0), (1090, 4, 0, 0), (1300, 2, -6, 0),
      (1593, 2, -10, 0), (1660, -2, -14, 0), (1700, 2, -8, 0), (1749, 2, 0, 0), (OR_PREP, 0, 0, 0), (3521, 0, 0, 0)]
for f, p_, y_, t_ in hk: headk(MRIG, f, p_, y_, t_)
# face: talking with a calm half smile (the oddity), worry on the danger beats; right lid closed under the pad all film
fb_M = talk(2, 196, extra=('halfsmile', 'talk_up')) + [(203, 'talk_up', 4)] + talk(210, 376, extra=('halfsmile',))
fb_M += [(382, 'eyeswide', 5), (420, 'wince', 5), (452, 'talk_up', 6)] + talk(470, 600, extra=('halfsmile', 'talk_up'))
fb_M += [(608, 'calm', 6), (640, 'talk_E', 3), (650, 'halfsmile', 4), (668, 'talk_A', 3), (676, 'halfsmile', 4), (700, 'smile', 6),
         (750, 'talk_up', 6), (800, 'halfsmile', 6), (840, 'calm', 6)]
fb_M += talk(856, 1000, extra=('wince_smile', 'halfsmile')) + [(1005, 'wince_smile', 8), (1060, 'calm', 8), (1150, 'worried', 10),
         (1300, 'neutral', 10), (1600, 'worried', 8), (1660, 'eyeswide', 6), (1700, 'worried', 8), (OR_PREP, 'sleep', 4), (3521, 'sleep', 2)]
face_beats(MBODY, fb_M, 3540)
eyelid(MBODY, ['blink_R'], [(1, 1.0), (3521, 1.0), (WARD_F, 1.0), (FEND, 1.0)])
blinks(MBODY, [40, 150, 300, 455, 610, 720, 860, 990, 1180, 1330, 1640], keys=('blink_L',))
eyelid(MBODY, ['blink_L'], [(OR_PREP - 1, 0.0), (OR_PREP, 1.0), (3521, 1.0)])

# ================================================================== OLDER (neurosurgeon) and SECOND (assisting doctor) in the OR
OLD_HEAD = (-0.40, 1.04, -30)        # head-right, facing his face across the top corner of the table
stance(OR_, [(1, -0.66, 1.32, -62), (1101, -1.32, 1.12, -40), (1450, *OLD_HEAD), (WARD_F, WARD.x + 0.55, WARD.y + 5.33, 95)])
SEC_ACROSS = (0.95, -0.25, 175)
stance(SR, [(1, 1.47, 2.42, 180), (1101, 1.47, 2.42, 180), (1450, 0.86, 0.02, 175), (WARD_F, WARD.x + 2.10, WARD.y + 6.45, 180)])
for f in (1, 1101, 1450, WARD_F, FEND):
    stand_legs(ORIG, f); stand_legs(SRIG, f)
# OLDER arms: relaxed by default; S3/S4 small gesture while asking; S8 reach (stops 8 cm short); S11-S13 knife
for f in (1, 380, 420, 600, 1101, 1450, 1593): stand_arms(IKO, f)
hand_local(IKO, 'L', 640, (0.30, 0.20, 1.02), (0.7, -0.1, 0.4), (0, -0.2, 1), (-0.2, 0.5, 0.95)); grip(ORIG, 640, 'L', 'open')
hand_local(IKO, 'L', 690, (0.31, 0.21, 1.03), (0.7, -0.1, 0.4), (0, -0.2, 1), (-0.2, 0.5, 0.95))
stand_arms(IKO, 720); grip(ORIG, 720, 'L', 'relaxed')
for f in (1, 600, 1593): grip(ORIG, f, 'R', 'relaxed'); grip(ORIG, f, 'L', 'relaxed')
# --- the handle in world space (MAIN flat from f1090)
def knife_axis(f):
    sc.frame_set(f); vl.update(); M = KPV.matrix_world.copy(); return M, M.translation.copy(), M.col[1].xyz.normalized()
KM, KP, KT = knife_axis(1650)
HANDLE_C = KP - KT * 0.065
# S8: the reach stops ~8 cm short of the handle, fingers open, then withdraws (zero contact)
side_dir = (V((OLD_HEAD[0], OLD_HEAD[1], 1.35)) - HANDLE_C); side_dir = (side_dir - side_dir.dot(KT) * KT).normalized()
stand_arms(IKO, 1610)
near = HANDLE_C + side_dir * 0.08 + V((0, 0, 0.02))
hand_world(IKO, OR_, 'R', 1660, near, -side_dir.cross(KT), -side_dir, V((-1.4, 1.6, 1.0)))
hand_world(IKO, OR_, 'R', 1672, near + side_dir * 0.005, -side_dir.cross(KT), -side_dir, V((-1.4, 1.6, 1.0)))
grip(ORIG, 1610, 'R', 'relaxed'); grip(ORIG, 1650, 'R', 'open'); grip(ORIG, 1690, 'R', 'relaxed')
stand_arms(IKO, 1712)
for f in (1712, 2400): stand_arms(IKO, f)
# --- S11-S13: the free knife follows a keyed world path; OLDER's right hand is solved onto its handle every 3 frames
K0 = KM.copy()                                       # knife pivot world matrix in the flat pose
DEPTH = 0.150                                        # blade length inside before the pull (0.165 blade - 0.015 outside)
def ease(t): return t * t * (3 - 2 * t)
def knife_world(f):
    if f <= 2533: s = 0.0
    elif f <= 3440: s = DEPTH * ease((f - 2533) / (3440 - 2533)) * 0.94 + DEPTH * 0.06 * ((f - 2533) / (3440 - 2533))
    else: s = DEPTH
    M = Matrix.Translation(-KT * s) @ K0
    if f > 3440:                                     # lift clear and turn to show the full length
        t = ease(min(1.0, (f - 3440) / 50.0))
        piv = M.translation.copy() - KT * 0.0
        R = Matrix.Rotation(math.radians(-18 * t), 4, side_dir.cross(KT).normalized())
        M = Matrix.Translation(piv + V((-0.01, 0.04, 0.07)) * t) @ R @ Matrix.Translation(-piv) @ M   # small upward lift: elbow stays bent
    return M
grip_side = side_dir
for f in range(OR_PREP, 3522, 3):
    M = knife_world(f); KF_PV.matrix_world = M; KF_PV.keyframe_insert('location', frame=f); KF_PV.keyframe_insert('rotation_euler', frame=f)
    kt = M.col[1].xyz.normalized(); hc = M.translation - kt * 0.065
    sd = grip_side.copy(); sd = (sd - sd.dot(kt) * kt).normalized()
    palm_c = hc + sd * 0.024
    hand_world(IKO, OR_, 'R', f, palm_c, kt.cross(sd) * -1, -sd, V((-1.3, 1.7, 1.1)))
for fc in iter_fcurves(KF_PV.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
grip(ORIG, OR_PREP, 'R', 'wrap'); grip(ORIG, 3521, 'R', 'wrap')
stand_arms(IKO, WARD_F); grip(ORIG, WARD_F, 'R', 'relaxed')
# OLDER left hand rests on the drape edge? no contact: relaxed by his side in the OR, gestures in the ward
# SECOND: S6 button press (index point, fingertip on the button), otherwise relaxed
for f in (1, 1101): stand_arms(IKS, f)
sc.frame_set(1110); vl.update()
BTN = OB['Gantry_Button'].matrix_world.translation.copy()
grip(SRIG, 1101, 'R', 'relaxed'); grip(SRIG, 1104, 'R', 'point'); grip(SRIG, 1128, 'R', 'point'); grip(SRIG, 1136, 'R', 'relaxed')
hand_world(IKS, SR, 'R', 1104, BTN + V((0.16, 0, 0.03)), V((-1, 0, -0.1)), V((0, 0, -1)), V((1.6, 2.9, 1.0)))
hand_world(IKS, SR, 'R', 1110, BTN + V((0.105, 0, 0.0)), V((-1, 0, -0.1)), V((0, 0, -1)), V((1.6, 2.9, 1.0)))
hand_world(IKS, SR, 'R', 1116, BTN + V((0.105, 0, 0.0)), V((-1, 0, -0.1)), V((0, 0, -1)), V((1.6, 2.9, 1.0)))
hand_world(IKS, SR, 'R', 1126, BTN + V((0.18, 0, 0.05)), V((-1, 0, -0.1)), V((0, 0, -1)), V((1.6, 2.9, 1.0)))
stand_arms(IKS, 1140)
for f in (1450, WARD_F, FEND): stand_arms(IKS, f)
grip(SRIG, 1, 'L', 'relaxed'); grip(SRIG, FEND, 'L', 'relaxed'); grip(SRIG, FEND, 'R', 'relaxed')
# heads/faces of the doctors
for k_ in [(1, 4, 0, 0), (382, 6, -4, 0), (420, 10, 6, 0), (470, 4, -2, 0), (560, 12, 4, 2), (640, 4, 6, 0), (700, -6, 10, 0),
                      (800, 14, 0, 0), (840, 6, 0, 0), (1101, 2, -20, 0), (1300, 0, -30, 0), (1450, 10, 0, 0), (1600, 14, 0, 0),
                      (1640, 14, 8, 0), (1680, 14, -8, 0), (1720, 10, 0, 0), (OR_PREP, 22, 0, 0, 14), (2700, 18, 18, 0, 14), (2780, 26, 0, 0, 14),
                      (2900, 28, -4, 0, 14), (3100, 26, 0, 0, 14), (3300, 24, 4, 0, 14), (3420, 12, 0, 0, 12), (3470, 4, -6, 2, 4), (3521, 6, 0, 0, 2)]:
    headk(ORIG, *k_)
fb_O = [(382, 'disbelief', 8), (430, 'neutral', 10), (470, 'disbelief', 6)] + talk(608, 660, moods=('talk_A', 'talk_E', 'talk_M'))
fb_O += [(662, 'focus', 6), (700, 'halfsmile', 8), (800, 'surprise', 6), (850, 'neutral', 10), (1300, 'focus', 8), (1593, 'stern', 8),
         (1650, 'press', 6), (1700, 'stern', 6), (OR_PREP, 'focus', 4), (2900, 'squint', 10), (3080, 'focus', 6), (3300, 'squint', 6),
         (3450, 'relief', 8), (3500, 'neutral', 10)]
face_beats(OBODY, fb_O, 3540)
for f, p_, y_, t_ in [(1, 6, 0, 0), (420, 4, 8, 0), (700, 8, 0, 0), (1101, 4, 20, 0), (1300, 0, 28, 0), (1450, 8, 0, 0), (1690, 6, -24, 0),
                      (OR_PREP, 14, 10, 0), (2800, 10, 22, 0), (3080, 6, 18, 0), (3300, 10, 0, 0), (3480, 18, -6, 0), (3521, 8, 0, 0)]:
    headk(SRIG, f, p_, y_, t_)
CAP_S = {'vis_A': 0.5, 'vis_O': 0.5, 'surprised': 0.5}
fb_S = [(382, 'disbelief', 8), (440, 'neutral', 10), (1101, 'focus', 8), (1200, 'squint', 8), (1690, 'worried', 8), (OR_PREP, 'focus', 4),
        (3080, 'eyeswide', 6), (3200, 'focus', 8), (3480, 'relief', 8)]
face_beats(SBODY, fb_S, 3540, cap=CAP_S)
blinks(OBODY, [300, 900, 1500, 2300, 3150], keys=('blink_R', 'blink_L')); blinks(SBODY, [250, 700, 1250, 1900, 2850, 3350])

# ================================================================== the ward (f3541 - end)
BED = WARD + V((0.55, 6.13, 0.0))                      # patient's hips over the bed
TH_W = 17.0
def lie_ward(f):
    Rw = Matrix(((0, 0, -1), (0, 1, 0), (1, 0, 0)))
    R = Matrix.Rotation(math.radians(TH_W), 3, 'Y') @ Rw
    MR.matrix_world = R.to_4x4(); MR.location = V((BED.x, BED.y, 0.82)) - R @ V((0, 0, HZ_M))
    MR.keyframe_insert('location', frame=f); MR.keyframe_insert('rotation_euler', frame=f)
lie_ward(WARD_F); lie_ward(FEND)
for fc in iter_fcurves(MR.animation_data.action):
    for k in fc.keyframe_points:
        if int(round(k.co.x)) in (3521,): k.interpolation = 'CONSTANT'
def legs_w(f, feet=-14):
    key_pose(MRIG, f, {'LeftUpLeg': (24, 0, 0), 'RightUpLeg': (24, 0, 0), 'LeftLeg': (-4, 0, 0), 'RightLeg': (-4, 0, 0),
                       'LeftFoot': (feet, 0, 0), 'RightFoot': (feet, 0, 0)})
for f in (WARD_F, 4585, FEND): legs_w(f)
legs_w(4600, -36); legs_w(4613, -2); legs_w(4626, -36); legs_w(4640, -14)
def arms_w(f):
    for s, sg in (('R', -1), ('L', 1)):
        hand_local(IKM, s, f, (0.08, sg * 0.25, 0.86), (0.15, sg * 0.1, -1), (-1, 0, -0.2), (0.25, sg * 0.6, 1.0))
for f in (WARD_F, 4520, 4600, FEND - 200): arms_w(f)
for f, pr in ((4540, 'open'), (4552, 'fist'), (4564, 'open'), (4576, 'fist'), (4590, 'relaxed')):
    for s, sg in (('R', -1), ('L', 1)):
        if f < 4590: hand_local(IKM, s, f, (0.34, sg * 0.20, 1.06), (0.45, sg * 0.15, 0.85), (0.6, 0, -0.4) if s == 'R' else (-0.6, 0, 0.4), (0.0, sg * 0.6, 0.95))
        grip(MRIG, f, s, pr)
for s in ('R', 'L'): grip(MRIG, WARD_F, s, 'relaxed'); grip(MRIG, 4530, s, 'relaxed')
# S17 thumbs-up with the left hand at chest height (f5150-5240), apart from the face
hand_local(IKM, 'L', 5150, (0.40, 0.24, 1.12), (0.3, 0.2, 0.9), (0.2, 0.9, 0.0), (0.0, 0.7, 0.95)); grip(MRIG, 5140, 'L', 'relaxed'); grip(MRIG, 5152, 'L', 'thumb')
hand_local(IKM, 'L', 5240, (0.41, 0.25, 1.13), (0.3, 0.2, 0.9), (0.2, 0.9, 0.0), (0.0, 0.7, 0.95)); grip(MRIG, FEND, 'L', 'thumb')
for f, p_, y_, t_ in [(WARD_F, 2, 0, 0), (3800, 3, 2, 0), (3925, 2, 0, 0), (4090, 6, -8, 0), (4151, 8, -12, 0), (4200, 6, -18, 0),
                      (4264, 6, -20, 0), (4300, 6, -6, 0), (4330, 10, -26, 0), (4360, 4, 14, 0), (4390, 16, -14, 0), (4405, 4, -14, 0),
                      (4421, 14, -14, 0), (4540, 16, -4, 0), (4600, 20, 0, 0), (4645, 8, -14, 0), (4760, 6, -10, 0), (4880, 8, -16, 0),
                      (4958, 4, -14, 2), (5000, -2, -18, -2), (5060, 10, -10, 0), (5113, 4, -16, 0), (5137, -8, -6, 0), (5161, 10, -14, 0),
                      (5240, 8, -12, 0), (FEND, 8, -10, 0)]:
    headk(MRIG, f, p_, y_, t_)
fb_W = [(WARD_F, 'sleep', 2), (4060, 'neutral', 8), (4100, 'eyeswide', 6), (4140, 'calm', 8)]
fb_W += talk(4152, 4240, extra=('smile', 'halfsmile')) + [(4245, 'smile', 6), (4300, 'think', 6), (4340, 'calm', 6), (4390, 'smile', 6),
         (4421, 'talk_up', 6), (4460, 'grin', 8), (4540, 'halfsmile', 6), (4600, 'grin', 6), (4645, 'warm', 10), (4760, 'calm', 10),
         (4880, 'halfsmile', 8)] + talk(4958, 5050, moods=('laugh', 'talk_A', 'talk_E', 'laugh')) + [(5060, 'think', 8), (5137, 'think', 4),
         (5161, 'grin', 6), (5220, 'proud', 10), (FEND - 5, 'grin', 5)]
fb_M2 = [b for b in fb_W]
# MAIN's face beats are keyed once more from the ward start (face_beats keys from frame 1, so key a second pass on top)
kb = MBODY.data.shape_keys.key_blocks
cur = {k: 0.0 for k in FACE_KEYS}
for f, name, ramp in sorted(fb_M2):
    for k in FACE_KEYS:
        if k in kb: kb[k].value = cur.get(k, 0.0); kb[k].keyframe_insert('value', frame=f)
    new = {k: 0.0 for k in FACE_KEYS}; new.update(EXPR[name])
    for k in FACE_KEYS:
        if k in kb: kb[k].value = new.get(k, 0.0); kb[k].keyframe_insert('value', frame=f + ramp)
    cur = new
eyelid(MBODY, ['blink_L'], [(WARD_F, 1.0), (4062, 1.0), (4074, 0.45), (4080, 0.7), (4096, 0.0)])
blinks(MBODY, [4180, 4350, 4500, 4700, 4860, 5020, 5190], keys=('blink_L',))
# doctors in the ward
for f, p_, y_, t_ in [(WARD_F, 10, 0, 0), (3700, 6, -30, 0), (3760, 12, 0, 0), (3900, 8, 6, 0), (4100, 14, 0, 0), (4200, 10, 0, 0),
                      (4300, 12, 6, 0), (4420, 10, 0, 0), (4600, 18, 0, 0), (4700, 8, 4, 0), (5000, 6, -4, 0), (FEND, 8, 0, 0)]:
    headk(ORIG, f, p_, y_, t_)
for f, p_, y_, t_ in [(WARD_F, 8, -10, 0), (3760, 2, -50, 0), (3820, 8, -10, 0), (4100, 12, 0, 0), (4600, 16, 0, 0), (FEND, 8, 0, 0)]:
    headk(SRIG, f, p_, y_, t_)
# OLDER: finger tracking test on "understand" (point preset, 40 cm from his face), arms relaxed otherwise
for f in (WARD_F, 4250, 4420, FEND): stand_arms(IKO, f)
for f, dy in ((4290, 0.0), (4312, 0.14), (4334, -0.12), (4356, 0.12), (4378, 0.0)):
    hand_local(IKO, 'R', f, (0.48, -0.12 + dy, 1.36), (1, 0, 0.15), (0, 0.4, -1), (0.0, -0.6, 1.2))
grip(ORIG, WARD_F, 'R', 'relaxed'); grip(ORIG, 4280, 'R', 'point'); grip(ORIG, 4390, 'R', 'point'); grip(ORIG, 4410, 'R', 'relaxed')
fb_O2 = [(WARD_F, 'focus', 8), (3700, 'worried', 10), (3900, 'neutral', 10), (4100, 'surprise', 6), (4160, 'delight', 8), (4290, 'focus', 6),
         (4400, 'smile', 8), (4560, 'delight', 6), (4640, 'grin', 8), (4960, 'laugh', 6), (5100, 'smile', 8)]
fb_S2 = [(WARD_F, 'neutral', 8), (3760, 'worried', 8), (4100, 'surprise', 6), (4180, 'relief', 8), (4600, 'grin', 8), (4960, 'smile', 8)]
for body_, fbs, cap in ((OBODY, fb_O2, None), (SBODY, fb_S2, CAP_S)):
    kb = body_.data.shape_keys.key_blocks; cur = {k: 0.0 for k in FACE_KEYS}
    for f, name, ramp in sorted(fbs):
        for k in FACE_KEYS:
            if k in kb: kb[k].value = cur.get(k, 0.0); kb[k].keyframe_insert('value', frame=f)
        new = {k: 0.0 for k in FACE_KEYS}; new.update(EXPR[name])
        if cap:
            for k in cap: new[k] = min(new.get(k, 0), cap[k])
        for k in FACE_KEYS:
            if k in kb: kb[k].value = new.get(k, 0.0); kb[k].keyframe_insert('value', frame=f + ramp)
        cur = new
blinks(OBODY, [3800, 4250, 4800, 5200], keys=('blink_R', 'blink_L')); blinks(SBODY, [3700, 4000, 4450, 4900, 5250])

# ================================================================== drapes (prepped OR) + blanket (ward), built from posed proxies
def proxy(objs, f, name):
    sc.frame_set(f); vl.update(); dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    for o in objs:
        e = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e); me.transform(o.matrix_world)
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = OB.new(name, me); C_PR.objects.link(o); return o
from mathutils.bvhtree import BVHTree
def hsheet(name, prox, x0, x1, y0, y1, nx, ny, offset, hang_z, mat, dil=2, blur=4):
    """a sheet draped from above: per-vertex ray down onto the proxy, dilated + blurred height field (no spikes)."""
    bvh = BVHTree.FromObject(prox, bpy.context.evaluated_depsgraph_get())
    H = [[hang_z] * (ny + 1) for _ in range(nx + 1)]
    for i in range(nx + 1):
        for j in range(ny + 1):
            x = x0 + (x1 - x0) * i / nx; y = y0 + (y1 - y0) * j / ny
            hit = bvh.ray_cast(V((x, y, 3.0)), V((0, 0, -1)))
            if hit[0] is not None and hit[0].z > hang_z: H[i][j] = hit[0].z
    base = [r[:] for r in H]
    for _ in range(dil):
        H = [[max(H[a][b] for a in range(max(0, i - 1), min(nx, i + 1) + 1) for b in range(max(0, j - 1), min(ny, j + 1) + 1)) for j in range(ny + 1)] for i in range(nx + 1)]
    for _ in range(blur):
        H = [[sum(H[a][b] for a in range(max(0, i - 1), min(nx, i + 1) + 1) for b in range(max(0, j - 1), min(ny, j + 1) + 1)) /
              len([1 for a in range(max(0, i - 1), min(nx, i + 1) + 1) for b in range(max(0, j - 1), min(ny, j + 1) + 1)]) for j in range(ny + 1)] for i in range(nx + 1)]
        H = [[max(H[i][j], base[i][j] + offset) for j in range(ny + 1)] for i in range(nx + 1)]
    bm = bmesh.new(); vs = {}
    for i in range(nx + 1):
        for j in range(ny + 1):
            vs[i, j] = bm.verts.new((x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, H[i][j] + offset))
    for i in range(nx):
        for j in range(ny): bm.faces.new((vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = OB.new(name, me); C_PR.objects.link(o)
    so = o.modifiers.new('Sol', 'SOLIDIFY'); so.thickness = 0.005
    sub = o.modifiers.new('Sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 1
    for p_ in me.polygons: p_.use_smooth = True
    me.materials.append(mat); return o
drape_m = bpy.data.materials['Drape']
PX = proxy([MBODY, OB['Main_Shirt'], OB['Main_Trousers'], OB['Main_Footwear'], OB['Table_PadLeg'], OB['Table_PadBack']], OR_PREP, 'ProxyOR')
DR = hsheet('BodyDrape', PX, -0.44, 0.44, -1.12, 0.57, 48, 84, 0.030, TOP - 0.16, drape_m, dil=1, blur=7)
OB.remove(PX)
hide_ranges(DR, [(OR_PREP, 3521)])
for nm in ('DrapeArch',):
    OB[nm].hide_render = True; OB[nm].hide_viewport = True
# pillow + blanket in the ward
bpy.ops.mesh.primitive_cube_add(size=1, location=WARD + V((-0.22, 6.13, 0.93))); pil = bpy.context.active_object; pil.name = 'Pillow'
pil.scale = (0.30, 0.52, 0.075); pil.rotation_euler = (0, math.radians(-17), 0); bpy.ops.object.transform_apply(scale=True)
ss = pil.modifiers.new('Sub', 'SUBSURF'); ss.levels = 3; ss.render_levels = 3
for p_ in pil.data.polygons: p_.use_smooth = True
pil.data.materials.append(mat_basic('PillowMat', '#F4F7F8', 0.8)); link_to(pil, C_PR)
mattress = [o for o in OB if o.name.startswith('Scaniverse.001_Scaniverse.004_main.003_0') and o.type == 'MESH']
PXW = proxy([MBODY, OB['Main_Shirt'], OB['Main_Trousers'], OB['Main_Footwear']] + mattress, WARD_F, 'ProxyWard')
blanket_m = mat_basic('Blanket', '#8FC3E0', 0.9)
BL = hsheet('Blanket', PXW, WARD.x + 0.50, WARD.x + 1.12, WARD.y + 5.64, WARD.y + 6.62, 44, 54, 0.012, 0.52, blanket_m)
OB.remove(PXW)
hide_ranges(BL, [(WARD_F, FEND)]); hide_ranges(pil, [(WARD_F, FEND)])

# ---- DA KRAS FILMS print on MAIN's ward gown (chest), rigid on Spine2: in frame through S15-S17 (logo >= 1.5 s, in-scene surface)
LOGO_P = os.path.abspath(os.path.join(HERE, '..', '..', 'assets', 'brand', 'DaKrasFilms_logo_dark.png'))
sc.frame_set(1); vl.update()
sp2 = MRIG.matrix_world @ MRIG.pose.bones[P + 'Spine2'].head
lim = bpy.data.images.load(LOGO_P, check_existing=True); lar = lim.size[1] / max(1, lim.size[0])
bpy.ops.mesh.primitive_plane_add(size=1); lg = bpy.context.active_object; lg.name = 'Logo_Gown'
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=12); bpy.ops.object.mode_set(mode='OBJECT')
R3 = MR.matrix_world.to_3x3().normalized(); nrm = R3 @ V((1, 0, 0)); upv = R3 @ V((0, 1, 0)); xv = upv.cross(nrm)   # text reads across his chest from his right side
Mlg = Matrix((xv * 0.15, upv * 0.15 * lar, nrm)).transposed().to_4x4(); Mlg.translation = sp2 + nrm * 0.16 + (R3 @ V((0, 0, 1))) * 0.02
lg.matrix_world = Mlg
sw = lg.modifiers.new('SW', 'SHRINKWRAP'); sw.target = OB['Main_Shirt']; sw.wrap_method = 'NEAREST_SURFACEPOINT'; sw.offset = 0.004
vl.objects.active = lg
with bpy.context.temp_override(object=lg, active_object=lg): bpy.ops.object.modifier_apply(modifier='SW')
lm = bpy.data.materials.new('Logo_GownMat'); lm.use_nodes = True; N = lm.node_tree.nodes; L = lm.node_tree.links; Pn = N['Principled BSDF']
t = N.new('ShaderNodeTexImage'); t.image = lim; L.new(t.outputs['Color'], Pn.inputs['Base Color']); L.new(t.outputs['Alpha'], Pn.inputs['Alpha'])
Pn.inputs['Roughness'].default_value = 0.8
lg.data.materials.append(lm); link_to(lg, C_PR); parent_to_bone(lg, MRIG, 'Spine2')
hide_ranges(lg, [(WARD_F, FEND)])
