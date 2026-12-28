# exec'd from film.py after props.py: MAIN (the C27 rig + C32 hair/skin fix), his performance, prop contacts, face, blinks,
# then the 1-million readers (a baked seated pose of the rig, re-shirted, instanced).
C_CH = coll('CHAR')
GROOT, RIGO, BODY = CH.append_grafter(RIG, C_CH)
IKT = CH.add_ik(RIGO, C_CH)
yawM = lambda yaw: Matrix.Rotation(math.radians(yaw), 3, 'Z')
def eul(M): return [math.degrees(a) for a in M.to_euler('XYZ')]
# the desk seat sits closer to the desk than set.py's first guess (reach to the trackpad with a bent elbow)
SEAT = V((-17.90, 0.0, 0.0))
CHAIR.location = SEAT + V((0.06, 0, 0))
CHAIR.rotation_mode = "XYZ"; CHAIR.rotation_euler = (0, 0, math.radians(-90))   # backrest behind him (+X): the model back is on its local +Y side (GLB objects import in quaternion mode)
CHAIR.scale = (1, 1, 0.795)               # seat top 0.475 -> 0.378 m: the pelvis rests ON the seat, feet stay on the floor

# ================================================================== stances (frame, x, y, z, yaw)  yaw 0 = facing +X
STANCES = []; WALK = {}
def stance(f, x, y, z, yaw): STANCES.append((f, x, y, z, yaw))
def stance_at(f):
    s = [x for x in sorted(STANCES) if x[0] <= f]; s = s[-1] if s else sorted(STANCES)[0]
    x, y, z, yaw = s[1:]
    for (f0, f1, p0, p1, z0, z1) in WALK.values():
        if f0 <= f <= f1 and s[0] <= f0:
            t = (f - f0) / float(f1 - f0); x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t; z = z0 + (z1 - z0) * t
        elif f > f1 and s[0] <= f0:
            x, y, z = p1[0], p1[1], z1
    return x, y, z, yaw
def W(f, lx, ly, lz):
    x, y, z, yaw = stance_at(f); return V((x, y, z)) + yawM(yaw) @ V((lx, ly, lz))
def WD(f, d): return yawM(stance_at(f)[3]) @ V(d)

SC_X = SCALE_P.x + 1.1
stance(1, SEAT.x, 0.0, 0.0, 180)                        # S1 desk (B01-B04)
stance(692, SCALE_P.x + 2.25, SCALE_P.y + 0.3, 0.0, 180)  # S2 scale: walks on (B05)
stance(847, DXC + 1.08, Y1 - 0.30, 0.0, 90)             # S3 at the trailer door (B06)
stance(1130, PED_P.x, PED_P.y - 0.52, 0.0, 90)          # S3b at the button pedestal (B08)
DCX, DCY = DC_P.x + 0.42, DC_P.y - 0.30
stance(1316, DCX, DCY, 0.0, 180)                        # S4 crouched by the DC pin from B09 on (v202: MAIN in the ground-level shot)
p_walk0, _ = path_at(S_END - 2.9); p_walk1, _ = path_at(S_END - 0.25)
WX0, WY0 = p_walk0.x + 0.48, p_walk0.y + 0.0; WX1, WY1 = p_walk1.x + 0.42, p_walk1.y - 0.05
stance(1628, WX0, WY0, 0.0, -90)                        # S5 Florida, walks south beside the line (B11-B12)
WALK['b11'] = (1672, 1790, (WX0, WY0), (WX1, WY1), 0.0, 0.0)
stance(2041, SEAT.x, 0.0, 0.0, 180)                     # S6 desk, the lone reader (B13-B16), stands in B17
stance(2851, 70.0, 70.0, -30.0, 0)                      # off (B18)
CALX, CALY = CAL_P.x + 3.1, CAL_P.y + 1.9
stance(3012, CALX, CALY, 0.0, 180 + 32)                 # S7 field, at the calendar (B19)
stance(3167, PODIUM_P.x + 0.52, PODIUM_P.y, 0.0, 180)   # S8 field podium (B20-B21)
stance(3471, DXC + 0.2, Y1 - 1.25, 0.0, 90)             # S9 into the dock doorway (B22)
WALK['b22'] = (3484, 3544, (DXC + 0.2, Y1 - 1.25), (DXC + 0.2, Y1 + 0.55), 0.0, 0.0)
stance(3773, SEAT.x, 0.0, 0.0, 180)                     # S10 desk (B23 + tail)
# B05 walk onto the scale (the platform is 14 cm up)
WALK['b05'] = (694, 734, (SCALE_P.x + 2.25, SCALE_P.y + 0.3), (SCALE_P.x + 1.05, SCALE_P.y + 0.3), 0.0, SCALE_TOP - 0.015)
# B17: the chair rolls back with him (2655-2672), then he stands (2672-2705)
WALK['b17a'] = (2655, 2672, (SEAT.x, 0.0), (SEAT.x + 0.42, 0.0), 0.0, 0.0)
WALK['b17b'] = (2673, 2706, (SEAT.x + 0.42, 0.0), (SEAT.x + 0.02, 0.0), 0.0, 0.0)
keyv(CHAIR, 'location', [(1, CHAIR.location.copy()), (2655, CHAIR.location.copy()), (2672, CHAIR.location + V((0.42, 0, 0))),
                         (3772, CHAIR.location + V((0.42, 0, 0))), (3773, CHAIR.location.copy())])
for fc in iter_fcurves(CHAIR.animation_data.action):
    for kp in fc.keyframe_points:
        if int(kp.co.x) == 3772: kp.interpolation = 'CONSTANT'

def root_anim():
    keys = {}
    for (f, x, y, z, yaw) in sorted(STANCES): keys[f] = (x, y, z, yaw)
    lin = set()
    for (f0, f1, p0, p1, z0, z1) in WALK.values():
        yaw = stance_at(f0)[3]
        keys[f0] = (p0[0], p0[1], z0, yaw); keys[f1] = (p1[0], p1[1], z1, yaw); lin.add(f0)
        # hold the end of the walk until the next stance
        nxt = [s[0] for s in sorted(STANCES) if s[0] > f1]
        if nxt: keys[nxt[0] - 1] = (p1[0], p1[1], z1, yaw)
    for f in sorted(keys):
        x, y, z, yaw = keys[f]
        GROOT.location = (x, y, z); GROOT.rotation_euler = (0, 0, math.radians(yaw))
        GROOT.keyframe_insert('location', frame=f); GROOT.keyframe_insert('rotation_euler', frame=f)
    for fc in iter_fcurves(GROOT.animation_data.action):
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR' if int(k.co.x) in lin else 'CONSTANT'

# ================================================================== FK body / legs
BPOSE = {}
def body(f, lean=0.0, pitch=0.0, yaw=0.0, tilt=0.0, twist=0.0):
    """lean + = forward; pitch + = look down; yaw + = turn to his left; tilt + = head to his right; twist + = chest to his left"""
    BPOSE[f] = {'Spine': (lean * 0.4, twist * 0.3, 0), 'Spine1': (lean * 0.4, twist * 0.35, 0), 'Spine2': (lean * 0.2, twist * 0.35, 0),
               'Neck': (pitch * 0.4, yaw * 0.4, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.6, tilt * 0.6)}
LEGS = {}
def legs(f, kind, phase=0.0):
    if kind == 'stand': d = 0.0; ul = (2, 2); lg = (-3, -3); ft = (1, 1)
    elif kind == 'sit': d = 0.40; ul = (86, 86); lg = (-88, -88); ft = (2, 2)
    elif kind == 'crouch': d = 0.42; ul = (80, 74); lg = (-120, -112); ft = (40, 38)
    elif kind == 'walk':
        s = math.sin(phase); d = 0.015 + 0.012 * abs(math.cos(phase))
        ul = (18 * s, -18 * s); lg = (-8 - 30 * max(0, math.cos(phase)), -8 - 30 * max(0, -math.cos(phase))); ft = (4 - 8 * s, 4 + 8 * s)
    elif kind == 'tap':      # foot tap: right toe lifts (heel down)
        d = 0.0; ul = (2, 4); lg = (-3, -6); ft = (1, -14 * max(0, math.sin(phase)))
    LEGS[f] = {'LeftUpLeg': (ul[0], 0, 0), 'RightUpLeg': (ul[1], 0, 0), 'LeftLeg': (lg[0], 0, 0), 'RightLeg': (lg[1], 0, 0),
               'LeftFoot': (ft[0], 0, 0), 'RightFoot': (ft[1], 0, 0), '_d': d}
def walk_cycle(f0, f1, steps_per_s=1.9):
    n = max(2, int((f1 - f0) / 5))
    for i in range(n + 1):
        f = f0 + round((f1 - f0) * i / n); ph = 2 * math.pi * steps_per_s / 2 * (f - f0) / 60.0
        legs(f, 'walk', ph)
    legs(f1 + 6, 'stand')
ARMS = {}
def arm_swing(f0, f1, steps_per_s=1.9, amp=14):
    n = max(2, int((f1 - f0) / 5))
    for i in range(n + 1):
        f = f0 + round((f1 - f0) * i / n); s = math.sin(2 * math.pi * steps_per_s / 2 * (f - f0) / 60.0)
        ARMS[f] = {'LeftArm': (-amp * s, 0, 0), 'RightArm': (amp * s, 0, 0), 'LeftForeArm': (0, 0, 0), 'RightForeArm': (0, 0, 0)}
    ARMS[f1 + 6] = {'LeftArm': (0, 0, 0), 'RightArm': (0, 0, 0)}

# ================================================================== hands (IK)
def handM(side, fingers, palm):
    Y = V(fingers).normalized(); pn = V(palm); pn = (pn - pn.dot(Y) * Y).normalized()
    Z = -pn if side == 'R' else pn
    X = Y.cross(Z); return Matrix((X, Y, Z)).transposed()
def wrist_for(palm_c, M, side):
    pn = -M.col[2] if side == 'R' else M.col[2]
    return V(palm_c) - M.col[1] * 0.085 - pn * 0.028
def pole(side, f, kind='low'):
    sg = -1 if side == 'R' else 1
    if kind == 'low': return W(f, -0.35, sg * 0.75, 0.85 if stance_at(f)[2] > -1 else 0.85)
    if kind == 'out': return W(f, 0.1, sg * 1.0, 1.2)
    if kind == 'seat': return W(f, -0.2, sg * 0.8, 0.45)
def hand(side, f, palm_c, fingers, palm, infl=1.0, pk='low'):
    M = handM(side, fingers, palm); CH.key_ik(IKT, side, f, wrist_for(palm_c, M, side), eul(M), pole(side, f, pk), infl)
def rest(side, f):
    tgt, po, ik, cr = IKT[side]; ik.influence = 0; cr.influence = 0
    ik.keyframe_insert('influence', frame=f); cr.keyframe_insert('influence', frame=f)
grip = lambda f, side, pre: CH.grip(RIGO, f, side, pre)

# ================================================================== face
CH.EXPR.update({
    'annoyed_s': {'annoyed': 0.7, 'brows_down': 0.3}, 'surprise_peak': {'surprised': 1.3, 'eyes_wide': 0.7, 'brows_up': 0.6, 'vis_O': 0.3},
    'eyeswide': {'eyes_wide': 0.8, 'brows_up': 0.5}, 'frown_s': {'frown': 0.7, 'brows_down': 0.5},
    'happy_peak': {'happy': 1.3, 'brows_up': 0.6, 'smile': 0.3}, 'sigh': {'sad': 0.5, 'brows_sad': 0.6, 'vis_O': 0.3},
    'tired': {'sad': 0.35, 'brows_sad': 0.4, 'frown': 0.3}, 'sad_s': {'sad': 0.75, 'brows_sad': 0.4}, 'flinch': {'eyes_wide': 0.9, 'brows_up': 0.8, 'vis_E': 0.4},
    'exhale': {'sad': 0.3, 'vis_M': 0.5, 'brows_sad': 0.3}, 'proud_s': {'happy': 0.7, 'brows_up': 0.3},
    'jaw_drop': {'surprised': 1.3, 'eyes_wide': 0.8, 'brows_up': 0.7, 'vis_A': 0.55}, 'grin': {'happy': 1.1, 'smile': 0.5, 'brows_up': 0.3},
    'mouth_read': {'vis_E': 0.3, 'brows_down': 0.3}, 'mouth_read2': {'vis_O': 0.25, 'brows_down': 0.35},
    'yawn': {'vis_O': 0.9, 'vis_A': 0.5, 'brows_sad': 0.5, 'sad': 0.3}, 'exhausted': {'sad': 0.6, 'brows_sad': 0.7, 'frown': 0.3},
    'dread': {'surprised': 0.6, 'eyes_wide': 0.5, 'sad': 0.4, 'brows_sad': 0.6}, 'frozen_smile': {'happy': 0.7, 'eyes_wide': 0.6, 'brows_up': 0.3},
    'defeated': {'sad': 0.8, 'brows_sad': 0.6, 'frown': 0.4}, 'shrug_face': {'brows_up': 0.8, 'smile_L': 0.4, 'frown': 0.2},
    'smirk': {'smile_R': 0.5, 'brows_up': 0.4}, 'present': {'happy': 0.8, 'brows_up': 0.6, 'smile': 0.35},
})
FACE = []; BLINK = []; LIDS = []
def fb(f, name, ramp=8): FACE.append((f, name, ramp))

# ================================================================== B01-B04: at the desk (seated, faces -X)
legs(1, 'sit'); legs(690, 'sit')
TP = TRACKPAD + V((0, 0.035, 0))
def trackpad_hand(f, lift=0.0):
    hand('R', f, TP + V((0.085, 0.0, 0.028 + lift)), V((-1, 0, -0.22)), V((0, 0, -1)), 1.0, 'seat')
L_DESK = V((-18.36, -0.20, DT + 0.026))
def ldesk(f): hand('L', f, L_DESK, V((-1, 0.15, 0)), V((0, 0, -1)), 1.0, 'seat')
R_DESK = V((-18.36, 0.24, DT + 0.026))
def rdesk(f): hand('R', f, R_DESK, V((-1, -0.15, 0)), V((0, 0, -1)), 1.0, 'seat')
# B01: finger mid-tap on the trackpad, eyes widen at 45
for f, lf in ((1, 0.0), (6, 0.008), (10, 0.0), (60, 0.0), (100, 0.0)): trackpad_hand(f, lf)
grip(1, 'R', 'point'); ldesk(1); ldesk(110); grip(1, 'L', 'flat')
body(1, 10, -4, 0, 0); body(30, 10, -2, 2, 0); body(44, 8, -6, 0, 0); body(70, 10, 8, -4, 1); body(100, 9, 4, 6, 0)
fb(1, 'focus', 4); fb(22, 'concentrate', 8); fb(42, 'eyeswide', 5); fb(60, 'surprise_peak', 6); fb(84, 'eyeswide', 8); fb(100, 'frown_s', 8)
# B02: looks up at the wall map ahead, points at it, then leans toward the printer (his right, -yaw)
body(118, 6, -14, 0, 0); body(140, 2, -26, 4, 0); body(175, 0, -30, -6, 2); body(210, 0, -28, 10, -2); body(250, 4, -10, -30, 0)
body(285, 8, -6, -52, 3, -10); body(320, 10, -4, -58, 3, -14)
trackpad_hand(112)
hand('R', 132, W(132, 0.30, -0.10, 1.05), WD(132, (1, 0, 0.6)), WD(132, (0, 0, -1)), 1.0, 'seat')
hand('R', 150, W(150, 0.42, -0.12, 1.30), WD(150, (1, 0, 0.75)), WD(150, (0, 1, 0)), 1.0, 'out')
hand('R', 222, W(222, 0.44, -0.10, 1.32), WD(222, (1, 0.1, 0.72)), WD(222, (0, 1, 0)), 1.0, 'out')
hand('R', 244, W(244, 0.30, -0.18, 1.02), WD(244, (1, 0, -0.1)), WD(244, (0, 0, -1)), 1.0, 'seat')
rdesk(262); rdesk(330)
grip(132, 'R', 'point'); grip(222, 'R', 'point'); grip(248, 'R', 'relaxed')
fb(118, 'aha', 8); fb(150, 'knowing', 8); fb(185, 'awe_smile', 8); fb(215, 'aha', 8); fb(252, 'focus', 8); fb(290, 'squint', 8); fb(318, 'concentrate', 8)
# B03: watches the sheets fly out (334-420) on his right, then his left palm slides the ream into the logo box (446-474)
body(340, 10, 4, -55, 0, -12); body(380, 10, 10, -48, 2, -10); body(410, 10, 12, -38, 0, -8); body(432, 12, 18, 10, 0, 4)
body(450, 16, 26, 22, 0, 8); body(476, 16, 28, 26, 0, 8); body(500, 10, 10, 6, 0, 0)
fb(340, 'eyeswide', 6); fb(362, 'awe_smile', 8); fb(392, 'aha', 8); fb(420, 'focus', 8); fb(448, 'determined', 8); fb(476, 'proud_s', 8); fb(500, 'halfsmile', 8)
ldesk(420)
hand('L', 428, L_DESK + V((0.02, -0.08, 0.20)), V((-1, 0.1, -0.2)), V((0, 0, -1)), 1.0, 'seat')
def ream_top(f):
    t = 0.0 if f <= 446 else (1.0 if f >= 474 else ease((f - 446) / 28.0))
    return HR0.lerp(HR1, t) + V((0.02, 0, 0.026 + 0.024))
hand('L', 436, ream_top(446) + V((0.03, 0, 0.05)), V((-1, 0.1, -0.1)), V((0, 0, -1)), 1.0, 'seat')
for f in (444, 452, 460, 468, 474): hand('L', f, ream_top(f), V((-1, 0.08, -0.05)), V((0, 0, -1)), 1.0, 'seat')
hand('L', 486, ream_top(474) + V((0.12, 0, 0.06)), V((-1, 0.1, -0.2)), V((0, 0, -1)), 1.0, 'seat')
ldesk(500); ldesk(690)
grip(436, 'L', 'flat'); grip(486, 'L', 'flat')
# B04: looks up along the tower on his right, jaw drop at 600
body(512, 6, 0, -40, 0, -8); body(540, 2, -20, -62, 2, -12); body(570, -4, -38, -70, 3, -14); body(600, -6, -46, -72, 4, -14); body(640, -6, -48, -70, 4, -14); body(690, -6, -46, -70, 4, -14)
fb(512, 'focus', 6); fb(530, 'eyeswide', 8); fb(560, 'awe', 8); fb(598, 'jaw_drop', 6); fb(630, 'surprise_peak', 8); fb(660, 'jaw_drop', 10)
rdesk(512); rdesk(690)

# ================================================================== B05: onto the scale (faces -X), wobble, steady
legs(692, 'stand'); walk_cycle(694, 734); arm_swing(694, 734)
rest('R', 691); rest('L', 691)
body(692, 4, 6, 0); body(734, 6, 10, 0); body(745, 2, -4, 10, -4); body(760, 2, -2, -8, 4); body(780, 2, -12, 20, 0); body(823, 2, -18, 30, 0)
# balance: arms out forward-sideways, elbows bent (never straight), then back down
hand('R', 736, W(736, 0.25, -0.42, 1.12), WD(736, (0.4, -1, 0.2)), WD(736, (0, 0, -1)), 1.0, 'out')
hand('L', 736, W(736, 0.25, 0.42, 1.12), WD(736, (0.4, 1, 0.2)), WD(736, (0, 0, -1)), 1.0, 'out')
hand('R', 746, W(746, 0.20, -0.46, 1.20), WD(746, (0.3, -1, 0.3)), WD(746, (0, 0, -1)), 1.0, 'out')
hand('L', 746, W(746, 0.20, 0.46, 1.04), WD(746, (0.3, 1, 0.0)), WD(746, (0, 0, -1)), 1.0, 'out')
hand('R', 756, W(756, 0.20, -0.44, 1.04), WD(756, (0.3, -1, 0.0)), WD(756, (0, 0, -1)), 1.0, 'out')
hand('L', 756, W(756, 0.20, 0.44, 1.20), WD(756, (0.3, 1, 0.3)), WD(756, (0, 0, -1)), 1.0, 'out')
for s_ in ('R', 'L'): rest(s_, 776)
grip(736, 'R', 'flat'); grip(736, 'L', 'flat'); grip(770, 'R', 'relaxed'); grip(770, 'L', 'relaxed')
fb(692, 'awe', 6); fb(722, 'eyeswide', 6); fb(740, 'flinch', 5); fb(758, 'surprise_peak', 6); fb(782, 'awe_smile', 8); fb(805, 'aha', 8)

# ================================================================== B06: dock, pats the closed trailer door (logo), nods
legs(847, 'stand'); rest('R', 846); rest('L', 846)
body(847, 2, -6, -62, 0, -26); body(880, 2, -10, -70, 0, -30); body(898, 2, -12, -40, 0, -14); body(912, 2, -14, 0, 0)   # 3/4 face to the lens while the pallets roll in; body(935, 4, -6, 0, 0); body(950, 6, 4, 0, 0); body(962, 4, -4, 0, 0); body(990, 2, -8, 20, 0)
DOOR_PT = V((DXC + 0.92, Y1 + 0.49, 1.62))
hand('R', 918, W(918, 0.28, -0.24, 1.05), WD(918, (0.6, 0, 0.8)), WD(918, (1, 0, 0)), 0.0)
hand('R', 926, DOOR_PT + V((0, -0.05, 0)), V((0, 0, 1)), V((0, 1, 0)), 1.0, 'out')
hand('R', 930, DOOR_PT, V((0, 0, 1)), V((0, 1, 0)), 1.0, 'out')
hand('R', 935, DOOR_PT + V((0, -0.04, 0)), V((0, 0, 1)), V((0, 1, 0)), 1.0, 'out')
hand('R', 940, DOOR_PT, V((0, 0, 1)), V((0, 1, 0)), 1.0, 'out')
hand('R', 962, DOOR_PT + V((0, -0.02, 0)), V((0, 0, 1)), V((0, 1, 0)), 1.0, 'out')
hand('R', 978, W(978, 0.25, -0.25, 1.0), WD(978, (0.6, 0, -0.6)), WD(978, (1, 0, 0)), 0.0)
grip(918, 'R', 'flat'); grip(978, 'R', 'relaxed')
fb(847, 'aha', 6); fb(870, 'focus', 8); fb(900, 'knowing', 8); fb(928, 'proud_s', 6); fb(950, 'happy_peak', 8); fb(980, 'proud_s', 8)
# v202: reaction at the dock while the yard of 100,000 trucks is shown (looks up and out past the trailer, awe)
body(1080, 0, -18, 28, 0, 10); body(1100, -2, -26, 34, 2, 12); body(1125, -2, -24, 26, -2, 10); body(1150, 0, -16, 20, 0, 8)
fb(1080, 'eyeswide', 6); fb(1094, 'awe', 8); fb(1120, 'surprise_peak', 6); fb(1142, 'awe_smile', 8)
# ================================================================== B08: the button, the truck pulls away
legs(1130, 'stand'); rest('R', 1129)
body(1158, 2, 14, 0, 0); body(1185, 6, 26, 0, 0); body(1205, 6, 24, 0, 0); body(1230, 0, -6, 26, 0, 10); body(1262, 0, -10, 40, 0, 14); body(1292, 0, -10, 44, 0, 14)
BTN = BTN_DOCK.location + V((0, 0, 0.03))
hand('R', 1170, W(1170, 0.10, -0.24, 1.00), WD(1170, (0.8, 0, -0.3)), WD(1170, (0, 0, -1)), 0.0)
hand('R', 1180, W(1180, 0.24, -0.12, 1.48), WD(1180, (0.9, 0.05, -0.3)), WD(1180, (0, 0, -1)), 1.0, 'out')
hand('R', 1188, BTN + V((0.07, 0, 0.075)), V((-0.2, 0, -1)) if False else WD(1188, (0.9, 0.05, -0.45)), WD(1188, (0, 0, -1)), 1.0, 'out')
hand('R', 1198, BTN + WD(1198, (-0.075, 0.0, 0.040)), WD(1198, (0.9, 0.05, -0.45)), WD(1198, (0, 0, -1)), 1.0, 'out')
hand('R', 1203, BTN + WD(1203, (-0.075, 0.0, 0.030)), WD(1203, (0.9, 0.05, -0.45)), WD(1203, (0, 0, -1)), 1.0, 'out')
hand('R', 1212, BTN + WD(1212, (-0.09, 0.0, 0.075)), WD(1212, (0.9, 0.05, -0.45)), WD(1212, (0, 0, -1)), 1.0, 'out')
hand('R', 1222, W(1222, 0.22, -0.14, 1.48), WD(1222, (0.9, 0.05, -0.3)), WD(1222, (0, 0, -1)), 1.0, 'out')
hand('R', 1236, W(1236, 0.08, -0.25, 1.0), WD(1236, (0.5, 0, -0.8)), WD(1236, (0, 1, 0)), 0.0)
grip(1170, 'R', 'point'); grip(1225, 'R', 'relaxed'); rest('L', 1130)
keyv(BTN_DOCK, 'location', [(1, BTN_DOCK.location.copy()), (1200, BTN_DOCK.location.copy()), (1203, BTN_DOCK.location + V((0, 0, -0.012))), (1212, BTN_DOCK.location.copy())])
fb(1158, 'determined', 6); fb(1185, 'focus', 8); fb(1203, 'smirk', 6); fb(1232, 'eyeswide', 8); fb(1260, 'awe', 8)

# ================================================================== B10: crouched by the DC pin, looks at the tiny first truck, grins
legs(1316, 'stand'); rest('R', 1315); rest('L', 1315)     # v205: stands and bends at the waist (no deep squat)
body(1316, 40, 30, 10, 0); body(1370, 42, 34, 16, -2)
hand('L', 1316, W(1316, 0.26, 0.15, 0.66), WD(1316, (0.5, 0, -0.85)), WD(1316, (0, 0, -1)), 1.0)
hand('R', 1316, W(1316, 0.26, -0.15, 0.66), WD(1316, (0.5, 0, -0.85)), WD(1316, (0, 0, -1)), 1.0)
grip(1316, 'R', 'relaxed'); grip(1316, 'L', 'relaxed')
fb(1316, 'focus', 6); fb(1360, 'aha', 8); fb(1400, 'grin', 8)
legs(1427, 'stand')
body(1427, 42, 32, 10, 0); body(1470, 44, 40, 20, -4); body(1510, 40, 34, 30, 0); body(1550, 30, 20, 10, 0); body(1600, 18, 10, -10, 0); body(1627, 12, 8, -10, 0)
hand('L', 1427, W(1427, 0.26, 0.15, 0.66), WD(1427, (0.5, 0, -0.85)), WD(1427, (0, 0, -1)), 1.0)
hand('R', 1427, W(1427, 0.26, -0.15, 0.66), WD(1427, (0.5, 0, -0.85)), WD(1427, (0, 0, -1)), 1.0)
# 'Washington D.C.': right hand points down at the DC pin (1485-1535), back to the thigh
hand('R', 1485, W(1485, 0.55, -0.12, 0.85), WD(1485, (0.6, 0.2, -0.75)), WD(1485, (0, 0, -1)), 1.0, 'out')
hand('R', 1535, W(1535, 0.55, -0.12, 0.85), WD(1535, (0.6, 0.2, -0.75)), WD(1535, (0, 0, -1)), 1.0, 'out')
hand('R', 1560, W(1560, 0.26, -0.15, 0.66), WD(1560, (0.5, 0, -0.85)), WD(1560, (0, 0, -1)), 1.0)
grip(1478, 'R', 'point'); grip(1545, 'R', 'relaxed')
hand('L', 1627, W(1627, 0.16, 0.20, 0.82), WD(1627, (0.3, 0, -0.9)), WD(1627, (0, 0, -1)), 0.0)
hand('R', 1627, W(1627, 0.16, -0.20, 0.82), WD(1627, (0.3, 0, -0.9)), WD(1627, (0, 0, -1)), 0.0)
grip(1427, 'R', 'relaxed'); grip(1427, 'L', 'relaxed')
fb(1427, 'focus', 6); fb(1460, 'aha', 8); fb(1495, 'grin', 8); fb(1530, 'happy_peak', 8); fb(1570, 'knowing', 8); fb(1605, 'grin', 8)
# ================================================================== B11: walks beside the line to the gap, "almost" pinch
legs(1628, 'stand'); rest('R', 1628); rest('L', 1628)
# v205: before the walk he points south along the line ('it could stretch'), then walks
hand('R', 1638, W(1638, 0.30, -0.22, 1.15), WD(1638, (1, 0, 0.3)), WD(1638, (0, 1, 0)), 1.0, 'out')
hand('R', 1648, W(1648, 0.45, -0.20, 1.32), WD(1648, (1, 0, 0.12)), WD(1648, (0, 1, 0)), 1.0, 'out')
hand('R', 1666, W(1666, 0.46, -0.18, 1.33), WD(1666, (1, 0, 0.12)), WD(1666, (0, 1, 0)), 1.0, 'out')
rest('R', 1676)
grip(1636, 'R', 'point'); grip(1676, 'R', 'relaxed')
fb(1640, 'determined', 6); fb(1660, 'aha', 8)
walk_cycle(1672, 1790, 1.7); arm_swing(1672, 1790, 1.7, 12)
body(1628, 4, 16, 20, 0); body(1672, 4, 18, 30, 0); body(1730, 4, 20, 34, 0); body(1790, 6, 28, 0, 0); body(1810, 6, 22, 0, 0); body(1827, 4, 10, 0, 0)
hand('R', 1798, W(1798, 0.28, -0.20, 1.10), WD(1798, (0.6, 0, 0.7)), WD(1798, (0, 1, 0)), 1.0, 'out')
hand('R', 1808, W(1808, 0.38, -0.12, 1.32), WD(1808, (0.2, 0.3, 1)), WD(1808, (1, 0, 0)), 1.0, 'out')
hand('R', 1838, W(1838, 0.38, -0.12, 1.32), WD(1838, (0.2, 0.3, 1)), WD(1838, (1, 0, 0)), 1.0, 'out')
grip(1798, 'R', 'relaxed'); grip(1806, 'R', 'pinch'); grip(1840, 'R', 'pinch')
fb(1628, 'focus', 6); fb(1690, 'determined', 8); fb(1740, 'focus', 8); fb(1792, 'squint', 6); fb(1812, 'knowing', 8)
# ================================================================== B12: looks up to camera, shrug with open palms
body(1851, 2, 4, 0, 0); body(1870, 0, -6, 0, 4); body(1900, -2, -8, 0, -6); body(1935, 0, -6, 4, 0); body(1975, 0, -4, -4, 3); body(2029, 0, -4, 0, 0)
hand('R', 1858, W(1858, 0.25, -0.28, 1.0), WD(1858, (0.4, 0, -0.9)), WD(1858, (0, 1, 0)), 1.0, 'out')
for f in (1880, 1925):
    hand('R', f, W(f, 0.34, -0.32, 1.02), WD(f, (0.8, -0.45, 0.1)), V((0, 0, 1)), 1.0, 'out')
    hand('L', f, W(f, 0.34, 0.32, 1.02), WD(f, (0.8, 0.45, 0.1)), V((0, 0, 1)), 1.0, 'out')
hand('L', 1858, W(1858, 0.2, 0.25, 0.95), WD(1858, (0.3, 0, -1)), WD(1858, (0, -1, 0)), 0.0)
hand('R', 1960, W(1960, 0.38, -0.30, 1.10), WD(1960, (0.8, -0.3, 0.3)), V((0, 0, 1)), 1.0, 'out')
hand('L', 1960, W(1960, 0.25, 0.25, 0.95), WD(1960, (0.3, 0, -1)), WD(1960, (0, -1, 0)), 0.0)
hand('R', 2000, W(2000, 0.38, -0.30, 1.10), WD(2000, (0.8, -0.3, 0.3)), V((0, 0, 1)), 1.0, 'out')
grip(1858, 'R', 'flat'); grip(1858, 'L', 'flat'); grip(2000, 'R', 'flat'); grip(1960, 'L', 'relaxed')
fb(1851, 'neutral', 6); fb(1868, 'shrug_face', 8); fb(1900, 'smirk', 8); fb(1935, 'shrug_face', 8); fb(1968, 'knowing', 8); fb(1995, 'frown_s', 8); fb(2015, 'shrug_face', 8)

# ================================================================== B13-B16: the lone reader at the desk
legs(2041, 'sit'); rest('R', 2040); rest('L', 2040)
def rhands_desk(f):
    hand('R', f, V((-18.40, 0.26, DT + 0.026)), V((-1, -0.25, 0)), V((0, 0, -1)), 1.0, 'seat')
    hand('L', f, V((-18.40, -0.26, DT + 0.026)), V((-1, 0.25, 0)), V((0, 0, -1)), 1.0, 'seat')
rhands_desk(2041); grip(2041, 'R', 'flat'); grip(2041, 'L', 'flat')
# reading: eyes/head scan left-right per line, ~0.3 s cadence
for k, f in enumerate(range(2053, 2364, 18)):
    body(f, 14, 26, (6 if k % 2 == 0 else -6), 0)
for k, f in enumerate(range(2053, 2364, 18)): fb(f, 'mouth_read' if k % 2 else 'mouth_read2', 6)
fb(2120, 'focus', 6); fb(2208, 'concentrate', 6); fb(2290, 'eyeswide', 4); fb(2300, 'focus', 6)
rhands_desk(2364)
# B15 yawn -> nod -> snap awake (2364-2430)
body(2364, 10, -8, 0, 0); body(2380, 6, -14, 0, 4); body(2396, 18, 34, 0, 0); body(2406, 24, 44, 0, 0); body(2412, 10, 6, 0, 0); body(2430, 14, 22, 0, 0)
fb(2364, 'yawn', 8); fb(2390, 'exhausted', 8); fb(2410, 'flinch', 3); fb(2420, 'eyeswide', 6)
LIDS.append((2388, 2409, 0.85))
# B16 exhausted reading, head turn to camera at 2560
for k, f in enumerate(range(2430, 2550, 20)): body(f, 18, 28, (5 if k % 2 == 0 else -5), 0)
body(2560, 8, 2, -34, 0); body(2600, 6, 0, -36, 2); body(2630, 6, 2, -32, 0)
fb(2430, 'exhausted', 8); fb(2470, 'tired', 10); fb(2510, 'exhausted', 10); fb(2560, 'defeated', 8); fb(2600, 'sigh', 8)
LIDS.append((2430, 2640, 0.45))
rhands_desk(2650)
# B17: chair rolls back, he stands, presents the opening wall with his right open palm, smiles
legs(2655, 'sit'); legs(2673, 'sit'); legs(2706, 'stand')
body(2654, 8, 0, -20, 0); body(2673, 30, 10, 0, 0); body(2706, 4, -4, 0, 0); body(2730, 2, -10, 0, 0); body(2790, 2, -18, 10, 0); body(2832, 2, -16, 14, 0)
for s_ in ('R', 'L'): rest(s_, 2662)
hand('R', 2712, W(2712, 0.25, -0.25, 1.0), WD(2712, (0.6, 0, -0.6)), WD(2712, (0, 1, 0)), 0.0)
hand('R', 2728, W(2728, 0.45, -0.32, 1.22), WD(2728, (0.9, -0.3, 0.25)), V((0, 0, 1)), 1.0, 'out')
hand('R', 2800, W(2800, 0.46, -0.34, 1.26), WD(2800, (0.9, -0.3, 0.3)), V((0, 0, 1)), 1.0, 'out')
hand('R', 2840, W(2840, 0.25, -0.25, 1.0), WD(2840, (0.6, 0, -0.6)), WD(2840, (0, 1, 0)), 0.0)
grip(2712, 'R', 'flat'); grip(2840, 'R', 'relaxed')
fb(2654, 'tired', 6); fb(2676, 'aha', 6); fb(2706, 'present', 8); fb(2750, 'happy_peak', 8); fb(2790, 'present', 8); fb(2820, 'grin', 8)

# ================================================================== B19: at the calendar, checks it, taps his foot
legs(3012, 'stand'); rest('R', 3011); rest('L', 3011)
for k, f in enumerate(range(3020, 3160, 10)): legs(f, 'tap', math.pi / 2 if k % 2 == 0 else 0.0)
legs(3162, 'stand')
body(3012, 0, -24, 0, 0); body(3050, 0, -30, 6, 2); body(3090, 0, -32, -4, -2); body(3130, 0, -30, 4, 0); body(3166, 0, -26, 0, 0)
hand('R', 3020, W(3020, 0.05, -0.22, 1.00), WD(3020, (0.2, 0, -1)), WD(3020, (1, 0, 0)), 0.0)
fb(3012, 'focus', 6); fb(3045, 'annoyed_s', 8); fb(3080, 'frown_s', 8); fb(3115, 'tired', 8); fb(3150, 'eyeswide', 6)
# ================================================================== B20: podium button, fist pump; B21 smile freezes, slow head turn
legs(3167, 'stand'); rest('R', 3166); rest('L', 3166)
body(3167, 4, 10, 0, 0); body(3220, 6, 22, 0, 0); body(3270, 8, 26, 0, 0); body(3300, 0, -4, 0, 0); body(3340, 0, -8, 0, 0)
BTNF = BTN_FIELD.location + V((0, 0, 0.03))
hand('R', 3250, W(3250, 0.08, -0.24, 1.00), WD(3250, (0.8, 0, -0.3)), WD(3250, (0, 0, -1)), 0.0)
hand('R', 3260, W(3260, 0.22, -0.12, 1.45), WD(3260, (0.9, 0.05, -0.3)), WD(3260, (0, 0, -1)), 1.0, 'out')
hand('R', 3268, BTNF + WD(3268, (-0.09, 0.0, 0.075)), WD(3268, (0.9, 0.05, -0.45)), WD(3268, (0, 0, -1)), 1.0, 'out')
hand('R', 3278, BTNF + WD(3278, (-0.075, 0.0, 0.040)), WD(3278, (0.9, 0.05, -0.45)), WD(3278, (0, 0, -1)), 1.0, 'out')
hand('R', 3283, BTNF + WD(3283, (-0.075, 0.0, 0.030)), WD(3283, (0.9, 0.05, -0.45)), WD(3283, (0, 0, -1)), 1.0, 'out')
hand('R', 3292, BTNF + WD(3292, (-0.10, 0.0, 0.09)), WD(3292, (0.9, 0.05, -0.45)), WD(3292, (0, 0, -1)), 1.0, 'out')
# fist pump at chest height (elbow bent, below the shoulder line)
hand('R', 3296, W(3296, 0.20, -0.16, 1.45), WD(3296, (0.9, 0.05, -0.3)), WD(3296, (0, 0, -1)), 1.0, 'out')
for f, dz in ((3302, 0.0), (3310, 0.10), (3318, 0.0), (3326, 0.10), (3334, 0.02)):
    hand('R', f, W(f, 0.12, -0.26, 1.24 + dz), WD(f, (0.3, 0.1, 1)), WD(f, (0, 1, 0)), 1.0, 'out')
hand('R', 3360, W(3360, 0.06, -0.26, 1.0), WD(3360, (0.6, 0, -0.6)), WD(3360, (0, 1, 0)), 0.0)
grip(3250, 'R', 'point'); grip(3296, 'R', 'point'); grip(3302, 'R', 'fist'); grip(3340, 'R', 'fist'); grip(3362, 'R', 'relaxed')
keyv(BTN_FIELD, 'location', [(1, BTN_FIELD.location.copy()), (3280, BTN_FIELD.location.copy()), (3283, BTN_FIELD.location + V((0, 0, -0.012))), (3292, BTN_FIELD.location.copy())])
fb(3167, 'focus', 6); fb(3215, 'determined', 8); fb(3283, 'smirk', 6); fb(3304, 'happy_peak', 6); fb(3330, 'grin', 8); fb(3360, 'present', 8)
body(3391, 0, -6, 0, 0); body(3410, 0, -6, 8, 0); body(3440, 0, -4, 40, 0, 8); body(3470, 0, -2, 55, 0, 12)
fb(3391, 'frozen_smile', 6); fb(3415, 'frozen_smile', 10); fb(3435, 'eyeswide', 8); fb(3455, 'dread', 8)
# ================================================================== B22: steps into the doorway, the paper mountains, hands on head
legs(3471, 'stand'); rest('R', 3470); rest('L', 3470)
walk_cycle(3484, 3544, 1.8); arm_swing(3484, 3544, 1.8, 10)
body(3471, 2, -10, 0, 0); body(3544, 0, -24, 0, 0); body(3580, -2, -30, 10, 0); body(3620, -2, -34, -10, 0); body(3680, -2, -32, 6, 0); body(3749, -2, -28, 0, 0)
# hands on head: palms flat on the sides of the head (temples/hair), fingers up and back, elbows out and bent
for f in (3600, 3700, 3750):
    hand('R', f, W(f, 0.03, -0.125, 1.64), WD(f, (-0.25, 0.1, 1)), WD(f, (0, 1, 0)), 1.0, 'out')
    hand('L', f, W(f, 0.03, 0.125, 1.64), WD(f, (-0.25, -0.1, 1)), WD(f, (0, -1, 0)), 1.0, 'out')
hand('R', 3584, W(3584, 0.25, -0.30, 1.25), WD(3584, (0.3, 0, 1)), WD(3584, (0, 1, 0)), 0.6, 'out')
hand('L', 3584, W(3584, 0.25, 0.30, 1.25), WD(3584, (0.3, 0, 1)), WD(3584, (0, -1, 0)), 0.6, 'out')
grip(3584, 'R', 'flat'); grip(3584, 'L', 'flat')
fb(3471, 'dread', 6); fb(3510, 'eyeswide', 8); fb(3550, 'surprise_peak', 6); fb(3590, 'jaw_drop', 8); fb(3640, 'dread', 8); fb(3690, 'surprise_peak', 8); fb(3730, 'defeated', 8)
# ================================================================== B23 + tail: back at the desk, slumped; reply untouched; frame-1 look
legs(3773, 'sit'); rest('R', 3772); rest('L', 3772)
body(3773, 22, 16, 0, 0); body(3810, 24, 20, 0, 4); body(3850, 22, 16, -4, 0); body(3880, 18, 20, 0, 0); body(3906, 12, 6, 0, 0); body(3918, 12, 8, 9, 0); body(3930, 12, 8, -9, 0); body(3942, 12, 8, 8, 0); body(3954, 12, 6, -6, 0); body(FEND, 10, 2, 0, 0)   # v205: slow head shake at the endless inbox
# forearms resting on the desk edge (slump), then the finger back to the trackpad
hand('R', 3773, V((-18.38, 0.20, DT + 0.03)), V((-0.8, -0.6, 0)), V((0, 0, -1)), 1.0, 'seat')
hand('L', 3773, V((-18.38, -0.20, DT + 0.03)), V((-0.8, 0.6, 0)), V((0, 0, -1)), 1.0, 'seat')
hand('R', 3850, V((-18.38, 0.20, DT + 0.03)), V((-0.8, -0.6, 0)), V((0, 0, -1)), 1.0, 'seat')
ldesk(3870); ldesk(FEND)
for f, lf in ((3868, 0.03), (3878, 0.008), (3882, 0.0), (3890, 0.0), (3906, 0.0), (FEND, 0.0)): trackpad_hand(f, lf)
grip(3773, 'R', 'flat'); grip(3773, 'L', 'flat'); grip(3862, 'R', 'point'); grip(3868, 'L', 'flat')
fb(3773, 'defeated', 6); fb(3800, 'sigh', 8); fb(3830, 'exhale', 8); fb(3860, 'tired', 8); fb(3885, 'defeated', 8); fb(3906, 'sigh', 6); fb(3930, 'defeated', 8); fb(3955, 'exhale', 8); fb(3970, 'tired', 6)

# ================================================================== key everything
rngi = random.Random(7)
fr_sorted = sorted(BPOSE)
for f in fr_sorted: CH.key_pose(RIGO, f, BPOSE[f])
V202_BODY = {1080, 1100, 1125, 1150, 1316, 1370}      # body keys added in v202: kept out of the drift gating so every other frame matches v201
fr_gate = [g for g in fr_sorted if g not in V202_BODY]
for f in range(1, FEND, 36):        # breathing drift inside long holds
    prev = [g for g in fr_gate if g <= f]
    if not prev: continue
    nxt = [g for g in fr_gate if g > f]
    if (nxt and nxt[0] - f < 12) or f - prev[-1] < 12: continue
    br = 1.2 * math.sin(f / 36 * math.pi)
    pz = {k: (v[0] + (br if k in ('Spine1', 'Spine2') else 0) + rngi.uniform(-0.6, 0.6), v[1] + rngi.uniform(-1.4, 1.4), v[2]) for k, v in BPOSE[prev[-1]].items()}
    if any(abs(f - g) < 60 for g in V202_BODY): continue      # no drift key inside the new poses (draws above keep the sequence)
    CH.key_pose(RIGO, f, pz)
hips = RIGO.pose.bones['mixamorig:Hips']
for f in sorted(LEGS):
    d = LEGS[f]; CH.key_pose(RIGO, f, {k: v for k, v in d.items() if not k.startswith('_')})
    hips.location = (0, -d['_d'], 0); hips.keyframe_insert('location', frame=f)
for f in sorted(ARMS): CH.key_pose(RIGO, f, ARMS[f])
root_anim()
def hold_gaps(idb, gap=40, path_filter=None):
    ad = idb.animation_data
    if not ad or not ad.action: return
    for fc in iter_fcurves(ad.action):
        if path_filter and not any(p in fc.data_path for p in path_filter): continue
        kp = fc.keyframe_points
        for i in range(len(kp) - 1):
            if kp[i + 1].co.x - kp[i].co.x > gap: kp[i].interpolation = 'CONSTANT'
hold_gaps(RIGO, 40, ['Hips', 'UpLeg', 'Leg"', 'Foot', 'Hand'])
hold_gaps(RIGO, 40, ['constraints'])
for side in ('R', 'L'):
    for o in IKT[side][:2]: hold_gaps(o, 40)
# stance jumps: every pose channel is CONSTANT across a stance change (no interpolating through a teleport)
JUMPS = sorted({s[0] for s in STANCES})
for idb in (RIGO, IKT['R'][0], IKT['R'][1], IKT['L'][0], IKT['L'][1]):
    ad = idb.animation_data
    if not ad or not ad.action: continue
    for fc in iter_fcurves(ad.action):
        kp = fc.keyframe_points
        for i in range(len(kp) - 1):
            a, b = kp[i].co.x, kp[i + 1].co.x
            if any(a < j <= b for j in JUMPS) and b - a > 2: kp[i].interpolation = 'CONSTANT'
CH.face_beats(BODY, FACE, FEND)
expl = [100, 236, 330, 520, 690, 820, 1000, 1120, 1290, 1440, 1560, 1700, 1850, 1990, 2140, 2250, 2340, 2470, 2620, 2730, 2860, 3060, 3140, 3240, 3360, 3500, 3640, 3790, 3900]
allb = sorted(set(expl + [f for f in range(60, FEND, 150) if all(abs(f - e) > 60 for e in expl)]))
allb = [f for f in allb if not any(a - 12 <= f <= b + 12 for a, b, _ in LIDS)]
CH.blinks(BODY, allb)
kb = BODY.data.shape_keys.key_blocks
for a, b, v in LIDS:               # held heavy lids (sleepy / exhausted), both eyes
    for k in ('blink_L', 'blink_R'):
        for ff, vv in ((a - 1, 0.0), (a + 8, v), (b - 8, v), (b, 0.0)):
            kb[k].value = vv; kb[k].keyframe_insert('value', frame=ff)

# ================================================================== the ream follows the palm already (keyed in props); feeder LED blinks
# ================================================================== face key + rim lights that travel with him (faces modelled everywhere)
key_l = OB.new('FaceKey', bpy.data.lights.new('FaceKey', 'AREA')); C_CH.objects.link(key_l); key_l.data.size = 0.9
key_l.data.color = srgb('#FFE6CC'); key_l.parent = GROOT; key_l.location = (1.3, 0.9, 2.3); key_l.data.energy = 22
key_l.rotation_euler = (V((0.1, 0, 1.4)) - V((1.3, 0.9, 2.3))).to_track_quat('-Z', 'Y').to_euler()
rim_l = OB.new('FaceRim', bpy.data.lights.new('FaceRim', 'AREA')); C_CH.objects.link(rim_l); rim_l.data.size = 0.6
rim_l.data.color = srgb('#BFE4FF'); rim_l.parent = GROOT; rim_l.location = (-1.2, -0.9, 2.1); rim_l.data.energy = 18
rim_l.rotation_euler = (V((0.0, 0, 1.4)) - V((-1.2, -0.9, 2.1))).to_track_quat('-Z', 'Y').to_euler()

# ================================================================== the 1 million readers: bake a seated reading pose, re-shirt, instance
sc.frame_set(2200); vl.update()
dg = bpy.context.evaluated_depsgraph_get()
C_RU = coll('READER_UNITS', C_LIB)
inv = Matrix.Translation(-GROOT.matrix_world.translation) if False else GROOT.matrix_world.inverted()
baked = {}
for nm in ('Main_Body', 'Main_Shirt', 'Main_Trousers', 'Main_Hair', 'Main_Footwear', 'Main_Eye_L', 'Main_Eye_R'):
    src = OB[nm]; ev = src.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=False, depsgraph=dg)
    me.transform(inv @ src.matrix_world)
    me.shape_keys and None
    baked[nm] = me
SHIRTS = [('#4F7FA8', 'A'), ('#E9E6DE', 'B'), ('#7C8B95', 'C'), ('#3E8E82', 'D')]
UNITS = []
for col, tag in SHIRTS:
    cu_ = coll('ReaderUnit_' + tag, C_RU)
    for nm, me in baked.items():
        m2 = me
        if nm == 'Main_Shirt':
            m2 = me.copy(); sm = OB['Main_Shirt'].active_material.copy(); sm.name = 'ReaderShirt_' + tag
            for n in sm.node_tree.nodes:
                if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap'):
                    n.inputs['Use Original'].default_value = 0.0; n.inputs['Shirt Colour'].default_value = (*srgb(col), 1)
            m2.materials.clear(); m2.materials.append(sm)
        o = OB.new(f'R{tag}_{nm}', m2); cu_.objects.link(o)
    # desk, chair, stand + sheet in the same layout as MAIN's desk (relative to his root at 2200)
    for src, nm in ((DESKO, 'Desk'), (CHAIR, 'Chair')):
        o = OB.new(f'R{tag}_{nm}', src.data); cu_.objects.link(o); o.matrix_world = inv @ src.matrix_world
    o = OB.new(f'R{tag}_Sheet', SHEET.data); cu_.objects.link(o)
    o.matrix_world = inv @ Matrix.Translation(stand_frame(2200) + V((0.004, 0, 0))) @ Euler((0, math.radians(62), math.radians(90))).to_matrix().to_4x4()
    o = OB.new(f'R{tag}_Stand', STAND.data); cu_.objects.link(o); o.matrix_world = inv @ STAND.matrix_world
    UNITS.append(cu_)
C_FLD = coll('READERS', C_FIELD)
n_r = 0
_rp = []
for ix in range(46):
    x = FIELD_X - 4.4 - ix * 2.3
    for iy in range(-28, 29):
        y = iy * 1.75 + (0.4 if ix % 2 else 0.0)
        if abs(y) < 1.6: continue                                    # the centre aisle (B18 dolly)
        if (x > CAL_P.x - 3.5 and abs(y - CAL_P.y) < 3.5): continue   # calendar clearing
        if (x > PODIUM_P.x - 2.6 and abs(y - PODIUM_P.y) < 2.2): continue
        _rp.append((x, y, 0.0, math.radians(rnd.uniform(-4, 4)), rnd.randrange(4)))     # unit faces +X (toward the hall)
        n_r += 1
RDR_GN = gn_instancer('ReadersGN', _rp, C_RU, C_FLD, collection=True)
show_ranges(RDR_GN, [(2690, 3470)])
print('PERF_DONE readers', n_r)
