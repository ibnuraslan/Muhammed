# exec'd from props_fx.py: the performance (stances, body FK, legs, IK hands, grips, face, blinks), prop attachments,
# devices, compositor + grade, the camera (one camera, per-shot PCHIP keys, blurred whips at the joins), DOF, motion blur.
V = Vector
def yawM(yaw): return Matrix.Rotation(math.radians(yaw), 3, 'Z')
def eul(M): return [math.degrees(a) for a in M.to_euler('XYZ')]

# ================================================================== stances (frame, x, y, z, yaw)  yaw -90 = facing -Y
STANCES = []
WALK = {}   # (f0, f1, (x0,y0), (x1,y1)) linear root moves inside a stance
def stance(f, x, y, z, yaw): STANCES.append((f, x, y, z, yaw))
def stance_at(f):
    s = [x for x in sorted(STANCES) if x[0] <= f]; s = s[-1] if s else sorted(STANCES)[0]
    x, y, z, yaw = s[1:]
    for (f0, f1, p0, p1) in WALK.values():
        if f0 <= f <= f1 and s[0] <= f0:
            t = (f - f0) / float(f1 - f0); x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t
    return x, y, z, yaw
def W(f, lx, ly, lz):
    """local (fwd, left, up) of the Grafter at frame f -> world"""
    x, y, z, yaw = stance_at(f); return V((x, y, z)) + yawM(yaw) @ V((lx, ly, lz))
def WD(f, d):
    return yawM(stance_at(f)[3]) @ V(d)
TX, TY = 2.0, -3.0          # terrace mark
stance(1, TX, TY, TERR_Z, -90)                  # S1 night, mug
stance(122, TX, TY, TERR_Z, -90)                # S2-S3 offer + refusal
stance(521, 30, 30, -20, 0)                     # S4: off camera (parked far away under the ground)
stance(789, 1.5, -36.0, 0.03, 90)               # S5 outside by the service lane, faces the embankment
stance(937, -0.1, -34.15, 0.03, 90)              # S6 at the outer pipe mouth
stance(1010, 0.0, -26.2, 0.25, 90)  # in the pipe (walks +Y)
stance(1101, 0.0, -13.2, 0.25, 90)              # near the island exit
stance(1215, 0.15, -4.02, TERR_Z, -90)          # S7 by the porch post
stance(1485, 5.0, -4.40, TERR_Z, -90)           # S9 sitting on the terrace edge
stance(1647, K.x, K.y + 0.95, 0.0, -90)         # S10 kitchen chair (faces -Y, window behind him)
stance(1890, K.x + 1.25, K.y + 1.30, 0.0, 90)   # S11 crouched at the fallen frame (faces the wall)
stance(1990, K.x + 0.45, K.y - 0.45, 0.0, 90)   # S11 end / S12 at the table (faces +Y over the table)
stance(2099, 0.0, -34.0, 0.03, -90)             # S12 out of the pipe with the box (faces -Y toward the lane)
# S13-S14: in the car (root follows the car, set below)
CAR_SEAT = V((0.20, 0.36, 0.0))                # driver seat (left side) in car-local; hips height set by the pose
def root_anim():
    keys = {}
    for (f, x, y, z, yaw) in sorted(STANCES): keys[f] = (x, y, z, yaw)
    for (f0, f1, p0, p1) in WALK.values():
        x, y, z, yaw = stance_at(f0)
        keys[f0] = (p0[0], p0[1], z, yaw); keys[f1] = (p1[0], p1[1], z, yaw)
    for f in sorted(keys):
        x, y, z, yaw = keys[f]
        GROOT.location = (x, y, z); GROOT.rotation_euler = (0, 0, math.radians(yaw))
        GROOT.keyframe_insert('location', frame=f); GROOT.keyframe_insert('rotation_euler', frame=f)
    walk_starts = {w[0] for w in WALK.values()}
    for fc in iter_fcurves(GROOT.animation_data.action):
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR' if int(k.co.x) in walk_starts else 'CONSTANT'

# ================================================================== FK body / legs
BPOSE = {}
def body(f, lean=0.0, pitch=0.0, yaw=0.0, tilt=0.0, twist=0.0):
    BPOSE[f] = {'Spine': (lean * 0.4, twist * 0.3, 0), 'Spine1': (lean * 0.4, twist * 0.35, 0), 'Spine2': (lean * 0.2, twist * 0.35, 0),
               'Neck': (pitch * 0.4, yaw * 0.4, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.6, tilt * 0.6)}
LEGS = {}
def legs(f, kind, phase=0.0):
    """stand / sit / crouch / crouchwalk(phase) / walk(phase) / kneel"""
    if kind == 'stand': d = 0.0; ul = (2, 2); lg = (-3, -3); ft = (1, 1)
    elif kind == 'sit': d = 0.40; ul = (86, 86); lg = (-88, -88); ft = (2, 2)
    elif kind == 'carsit': d = 0.42; ul = (80, 80); lg = (-62, -62); ft = (-12, -12)
    elif kind == 'crouch': d = 0.40; ul = (78, 78); lg = (-118, -118); ft = (40, 40)
    elif kind == 'crouchwalk':
        s = math.sin(phase); d = 0.33 + 0.02 * abs(math.cos(phase))
        ul = (62 + 16 * s, 62 - 16 * s); lg = (-96 - 14 * max(0, -s), -96 - 14 * max(0, s)); ft = (34 - 6 * s, 34 + 6 * s)
    elif kind == 'walk':
        s = math.sin(phase); d = 0.015 + 0.012 * abs(math.cos(phase))
        ul = (18 * s, -18 * s); lg = (-8 - 30 * max(0, math.cos(phase)), -8 - 30 * max(0, -math.cos(phase))); ft = (4 - 8 * s, 4 + 8 * s)
    LEGS[f] = {'LeftUpLeg': (ul[0], 0, 0), 'RightUpLeg': (ul[1], 0, 0), 'LeftLeg': (lg[0], 0, 0), 'RightLeg': (lg[1], 0, 0),
               'LeftFoot': (ft[0], 0, 0), 'RightFoot': (ft[1], 0, 0), '_d': d}
def walk_cycle(f0, f1, kind='walk', steps_per_s=1.9):
    n = max(2, int((f1 - f0) / 6))
    for i in range(n + 1):
        f = f0 + round((f1 - f0) * i / n); ph = 2 * math.pi * steps_per_s / 2 * (f - f0) / 60.0
        legs(f, kind, ph)

# ================================================================== hands
def handM(side, fingers, palm):
    Y = V(fingers).normalized(); pn = V(palm); pn = (pn - pn.dot(Y) * Y).normalized()
    Z = -pn if side == 'R' else pn
    X = Y.cross(Z); return Matrix((X, Y, Z)).transposed()
def wrist_for(palm_c, M, side):
    pn = -M.col[2] if side == 'R' else M.col[2]
    return V(palm_c) - M.col[1] * 0.085 - pn * 0.028
def pole(side, f, kind='low'):
    sg = -1 if side == 'R' else 1
    if kind == 'low': return W(f, -0.35, sg * 0.75, 0.85)
    if kind == 'out': return W(f, 0.1, sg * 1.0, 1.2)
    if kind == 'high': return W(f, 0.25, sg * 0.95, 1.9)
    if kind == 'front': return W(f, 0.6, sg * 0.6, 1.0)
def hand(side, f, palm_c, fingers, palm, infl=1.0, pk='low'):
    M = handM(side, fingers, palm); key_ik(IKT, side, f, wrist_for(palm_c, M, side), eul(M), pole(side, f, pk), infl)
def rest(side, f):
    tgt, po, ik, cr = IKT[side]; ik.influence = 0; cr.influence = 0
    ik.keyframe_insert('influence', frame=f); cr.keyframe_insert('influence', frame=f)

# ================================================================== face expressions (cast-v2 keys)
CH_EXPR = {
    'annoyed_s': {'annoyed': 0.7, 'brows_down': 0.3}, 'angry_s': {'angry': 0.85, 'brows_angry': 0.3},
    'stubborn_peak': {'stubborn': 1.3, 'brows_angry': 0.6, 'frown': 0.5}, 'sad_peak': {'sad': 1.3, 'brows_sad': 0.9, 'frown': 0.5},
    'regret_peak': {'regret': 1.3, 'brows_sad': 0.7, 'sad': 0.4}, 'regret_s': {'regret': 0.8, 'brows_sad': 0.3},
    'surprise_peak': {'surprised': 1.3, 'eyes_wide': 0.7, 'brows_up': 0.6, 'vis_O': 0.3}, 'eyeswide': {'eyes_wide': 0.8, 'brows_up': 0.5},
    'frown_s': {'frown': 0.7, 'brows_down': 0.5}, 'wince': {'brows_down': 0.8, 'brows_angry': 0.4, 'smile_R': 0.3, 'vis_E': 0.3},
    'tempted': {'smile_L': 0.55, 'brows_up': 0.4, 'eyes_wide': 0.2}, 'happy_peak': {'happy': 1.3, 'brows_up': 0.6, 'smile': 0.3},
    'sigh': {'sad': 0.5, 'brows_sad': 0.6, 'vis_O': 0.3}, 'tired': {'sad': 0.35, 'brows_sad': 0.4, 'frown': 0.3},
    'sad_s': {'sad': 0.75, 'brows_sad': 0.4}, 'flinch': {'eyes_wide': 0.9, 'brows_up': 0.8, 'vis_E': 0.4},
    'exhale': {'sad': 0.3, 'vis_M': 0.5, 'brows_sad': 0.3}, 'stern': {'stubborn': 0.6, 'brows_down': 0.4},
    'proud_s': {'happy': 0.7, 'brows_up': 0.3}, 'dollar_peak': {'surprised': 1.15, 'eyes_wide': 0.8, 'brows_up': 0.7, 'vis_O': 0.45},
}
import char as CH
CH.EXPR.update(CH_EXPR)
FACE = []
def fb(f, name, ramp=8): FACE.append((f, name, ramp))

# ================================================================== S1 (1-121): night, mug on the terrace, a truck roars past
body(1, 2, -6, 0); body(40, 2, -4, -6, 2); body(75, 3, 2, -12, 0); body(95, 4, 6, -16, -2); body(121, 3, 0, -10, 0)
legs(1, 'stand')
MUG_C = lambda f: W(f, 0.30, -0.10, 1.20)
hand('R', 1, MUG_C(1), WD(1, (0.15, 0.25, -0.3)), WD(1, (0, 1, 0.1)), 1.0)
for f in range(80, 112, 3):      # mug trembles with the truck (small jitter on the hand)
    j = 0.004 * (1 if (f // 3) % 2 else -1)
    hand('R', f, MUG_C(f) + V((j, 0, j * 0.5)), WD(f, (0.15, 0.25, -0.3)), WD(f, (0, 1, 0.1)), 1.0)
hand('R', 121, MUG_C(121), WD(121, (0.15, 0.25, -0.3)), WD(121, (0, 1, 0.1)), 1.0)
grip(RIGO, 1, 'R', 'cup'); grip(RIGO, 121, 'R', 'cup'); rest('L', 1)
fb(2, 'neutral'); fb(30, 'tired', 10); fb(70, 'annoyed_s', 8); fb(80, 'eyeswide', 6); fb(95, 'wince', 8); fb(112, 'frown_s', 8)

# ================================================================== S2 (122-342): the offer (day, survey stage)
rest('R', 122); grip(RIGO, 122, 'R', 'relaxed')
body(122, 2, 4, 8, 0); body(180, 3, 22, 4, 0); body(232, 2, 8, 0, 0); body(262, 4, 18, 2, 2); body(300, 4, 22, -2, 0); body(342, 3, 16, 0, 0)
fb(122, 'neutral'); fb(180, 'frown_s', 10); fb(236, 'eyeswide', 6); fb(258, 'dollar_peak', 6); fb(282, 'eyeswide', 10); fb(300, 'tempted', 10); fb(330, 'neutral', 10)
# cheque: slides across the ledge under the developer's hand (180-226), he pinches it (276) and lifts it to read (290-342)
CHQ_LEDGE0 = V((2.02, -4.57, RAIL_TOP + 0.002)); CHQ_LEDGE1 = V((2.02, -4.34, RAIL_TOP + 0.002))
show_ranges(CHQ, [(122, 487)])
CHQ.rotation_euler = (0, 0, math.radians(180))     # printed face up, text reads from his side
for f, p in ((122, CHQ_LEDGE0), (182, CHQ_LEDGE0), (226, CHQ_LEDGE1), (276, CHQ_LEDGE1)):
    CHQ.location = p; CHQ.keyframe_insert('location', frame=f); CHQ.keyframe_insert('rotation_euler', frame=f)
# developer stands in the yard (x 1.62, y -5.3) facing +Y; his right hand pushes the cheque
DEV_ROOT.location = (1.62, -4.97, 0.0); DEV_ROOT.rotation_euler = (0, 0, math.radians(90))
dt, dp, dik, dcr = DEV_IK['R']
def dev_hand(f, palm_c, infl=1.0):
    M = handM('R', V((0.05, 1, -0.15)), V((0, 0, -1)))
    dt.location = wrist_for(palm_c, M, 'R'); dt.rotation_euler = M.to_euler('XYZ'); dp.location = V((2.3, -5.3, 1.0))
    dt.keyframe_insert('location', frame=f); dt.keyframe_insert('rotation_euler', frame=f); dp.keyframe_insert('location', frame=f)
    dik.influence = infl; dcr.influence = infl; dik.keyframe_insert('influence', frame=f); dcr.keyframe_insert('influence', frame=f)
dev_hand(122, CHQ_LEDGE0 + V((0.0, -0.05, 0.02)), 1.0)
dev_hand(182, CHQ_LEDGE0 + V((0.0, -0.02, 0.018)), 1.0)
dev_hand(226, CHQ_LEDGE1 + V((0.0, -0.02, 0.018)), 1.0)
dev_hand(250, CHQ_LEDGE1 + V((0.0, -0.20, 0.06)), 1.0)
dev_hand(380, V((1.2, -4.9, 1.5)), 1.0)          # S3: points off toward the road line ("move")
dev_hand(420, V((1.4, -4.8, 1.25)), 1.0)
dev_hand(470, V((1.62, -5.0, 1.0)), 0.0)
grip_dev = lambda f, pre: CH.grip(DEV_RIG, f, 'R', pre) if False else None
dev_visible([(176, 470)])
# his pinch (right hand) on the cheque corner, then lift to read
PINCH_C = lambda p: p + V((0.07, 0.0, 0.03))
hand('R', 252, W(252, 0.28, -0.22, 1.05), WD(252, (0.6, 0, -0.8)), WD(252, (0, 1, 0)), 0.0)
hand('R', 266, PINCH_C(CHQ_LEDGE1) + V((0, 0.06, 0.06)), WD(266, (0.7, -0.2, -0.7)), V((0, 0, -1)), 1.0)
hand('R', 276, PINCH_C(CHQ_LEDGE1), WD(276, (0.7, -0.2, -0.7)), V((0, 0, -1)), 1.0)
READ_C = lambda f: W(f, 0.33, -0.06, 1.22)
hand('R', 292, READ_C(292), WD(292, (0.4, 0.3, 0.6)), WD(292, (-0.3, 0.2, 0.9)), 1.0)
hand('R', 342, READ_C(342) + V((0, 0, 0.01)), WD(342, (0.4, 0.3, 0.6)), WD(342, (-0.3, 0.2, 0.9)), 1.0)
grip(RIGO, 250, 'R', 'relaxed'); grip(RIGO, 266, 'R', 'pinch'); grip(RIGO, 342, 'R', 'pinch')

# ================================================================== S3 (343-520): "to move. He refused." - no palm, tear, let go
body(343, 3, 14, -8, 0); body(378, 3, 10, -20, 2); body(395, 3, 16, -4, 0); body(430, 2, 6, 0, 0); body(444, -2, 2, 8, -4); body(452, -2, 2, -8, 4)
body(460, -2, 2, 6, -3); body(470, 4, 18, 0, 0); body(500, 5, 22, 0, 0); body(520, 4, 26, 0, 0)
fb(343, 'frown_s', 8); fb(378, 'annoyed_s', 8); fb(405, 'stern', 8); fb(436, 'stubborn_peak', 6); fb(468, 'stern', 8); fb(482, 'angry_s', 6); fb(508, 'stubborn_peak', 6)
hand('R', 380, READ_C(380), WD(380, (0.4, 0.3, 0.6)), WD(380, (-0.3, 0.2, 0.9)), 1.0)
# "no" palm with the LEFT hand toward the lens (camera in front), 436-466
hand('L', 420, W(420, 0.18, 0.26, 0.95), WD(420, (0.2, 0, -1)), WD(420, (0, -1, 0)), 0.0)
hand('L', 430, W(430, 0.36, 0.22, 1.30), WD(430, (0.1, 0.0, 1)), WD(430, (1, 0, 0)), 1.0, 'out')
hand('L', 440, W(440, 0.52, 0.16, 1.50), WD(440, (0.0, 0.05, 1)), WD(440, (1, 0, 0)), 1.0, 'out')
hand('L', 466, W(466, 0.52, 0.16, 1.51), WD(466, (0.0, 0.05, 1)), WD(466, (1, 0, 0)), 1.0, 'out')
grip(RIGO, 430, 'L', 'flat'); grip(RIGO, 466, 'L', 'flat'); grip(RIGO, 474, 'L', 'fist')
# tear: both fists hold the cheque's short edges at chest height, then pull apart and twist (480-507), toss forward (512-516)
TC = lambda f: W(f, 0.40, 0.0, 1.24)
for f, sep, tw in ((474, 0.07, 0), (480, 0.07, 0), (490, 0.10, 12), (500, 0.14, 25), (507, 0.18, 32)):
    hand('R', f, TC(f) + WD(f, (0, -sep, 0.01 * tw / 10)), WD(f, (0.8, 0.30, 0.35)), WD(f, (0, 1, 0)), 1.0)
    hand('L', f, TC(f) + WD(f, (0, sep, -0.01 * tw / 10)), WD(f, (0.8, -0.30, 0.35)), WD(f, (0, -1, 0)), 1.0)
hand('R', 512, TC(512) + WD(512, (0.14, -0.2, 0.05)), WD(512, (0.6, -0.2, 0.7)), WD(512, (0, 0.9, -0.3)), 1.0)
hand('L', 512, TC(512) + WD(512, (0.14, 0.2, 0.05)), WD(512, (0.6, 0.2, 0.7)), WD(512, (0, -0.9, -0.3)), 1.0)
grip(RIGO, 474, 'R', 'fist'); grip(RIGO, 510, 'R', 'fist'); grip(RIGO, 514, 'R', 'flat'); grip(RIGO, 514, 'L', 'flat')
hand('R', 540, W(540, 0.2, -0.24, 0.95), WD(540, (0.2, 0, -1)), WD(540, (0, 1, 0)), 0.0)
hand('L', 540, W(540, 0.2, 0.24, 0.95), WD(540, (0.2, 0, -1)), WD(540, (0, -1, 0)), 0.0)

# ================================================================== S4 (521-788): no Grafter on screen
rest('R', 545); rest('L', 545)
# ================================================================== S5 (789-936): outside by the lane, looks up at the embankment, walks to the pipe
legs(789, 'stand'); body(789, 0, -18, 0, 0); body(830, -2, -26, 6, 2); body(860, -3, -30, -4, -2); body(878, -1, -10, -10, 0)
fb(789, 'neutral'); fb(830, 'frown_s', 10); fb(856, 'surprise_peak', 6); fb(878, 'tired', 10); fb(910, 'annoyed_s', 10)
WALK['s5'] = (880, 936, (1.5, -36.0), (0.4, -34.6))
walk_cycle(880, 936)
for f in range(880, 937, 8):     # arm swing via IK (hands at hip height, opposite to the legs)
    ph = 2 * math.pi * 0.95 * (f - 880) / 60.0
    hand('R', f, W(f, 0.06 + 0.10 * math.sin(ph), -0.24, 0.86), WD(f, (0.1, 0, -1)), WD(f, (0, 1, 0)), 0.6)
    hand('L', f, W(f, 0.06 - 0.10 * math.sin(ph), 0.24, 0.86), WD(f, (0.1, 0, -1)), WD(f, (0, -1, 0)), 0.6)

# ================================================================== S6 (937-1214): the pipe tunnel, crouch walk, palm on the wall
body(937, 10, 6, 0); legs(937, 'stand'); legs(955, 'stand'); legs(968, 'crouch'); body(968, 32, -26, 0)
hand('L', 960, W(960, 0.3, 0.3, 1.0), WD(960, (0.2, 0.3, 0.9)), WD(960, (0, 1, 0)), 0.0)
# left palm flat on the pipe rim / wall (contact), 975-1005
RIM = V((-0.765, -33.3, 1.05))
hand('L', 975, RIM + V((0, -0.04, 0)), V((0, 0.2, 1)), V((-1, 0, 0)), 1.0, 'out')
hand('L', 1005, RIM, V((0, 0.2, 1)), V((-1, 0, 0)), 1.0, 'out')
grip(RIGO, 970, 'L', 'flat'); grip(RIGO, 1008, 'L', 'flat')
WALK['s6a'] = (1010, 1100, (0.0, -26.2), (0.0, -23.4))
walk_cycle(1010, 1100, 'crouchwalk', 1.4)
for f in (1010, 1100): body(f, 34, -30, 0)
body(1040, 36, -32, 4, 2); body(1070, 34, -28, -4, -2)
# left palm slides along the pipe wall while he walks
for f in range(1012, 1101, 22):
    x, y, z, yaw = stance_at(f); yy = y + (f - 1010) / 90 * 2.8 + 0.35
    hand('L', f, V((-0.765, yy, 0.22 + 0.72)), V((0, 0.3, 1)), V((-1, 0, 0)), 1.0, 'out')
rest('R', 1010)
WALK['s6b'] = (1101, 1158, (0.0, -13.2), (0.0, -10.2))
walk_cycle(1101, 1158, 'crouchwalk', 1.4); body(1101, 34, -30, 0); body(1150, 30, -26, 0)
rest('L', 1101)
legs(1172, 'stand'); body(1172, -4, -8, 0); body(1186, -14, -14, 0, 0); body(1200, -8, -6, 6, 0); body(1214, 0, 0, 10, 0)
STANCE_EXIT = (1159, 0.0, -10.2, 0.03, 90)
stance(*STANCE_EXIT)
fb(937, 'tired', 8); fb(990, 'annoyed_s', 8); fb(1030, 'frown_s', 10); fb(1061, 'sad_s', 8); fb(1085, 'annoyed_s', 8); fb(1118, 'sigh', 10)
fb(1150, 'tired', 10); fb(1180, 'exhale', 8); fb(1200, 'neutral', 8)

# ================================================================== S7 (1215-1370): pats the porch post, proud, thumbs-up
legs(1215, 'stand'); body(1215, 2, 4, -20, 0); body(1260, 1, -2, -6, 2); body(1300, 0, -6, 0, -3); body(1330, 0, 0, 6, 0); body(1370, 0, -10, 0, 0)
POST = V((-0.05, -4.38, RAIL_TOP + 0.022))
hand('R', 1215, POST + V((0, 0, 0.0)), V((0.1, -1, 0)), V((0, 0, -1)), 1.0)
for f, dz in ((1230, 0.05), (1240, 0.0), (1270, 0.05), (1280, 0.0), (1292, 0.06), (1297, 0.0)):
    hand('R', f, POST + V((0, 0, dz)), V((0.1, -1, 0)), V((0, 0, -1)), 1.0)
grip(RIGO, 1215, 'R', 'flat'); grip(RIGO, 1300, 'R', 'flat')
# thumbs-up (right hand) 1318-1345
hand('R', 1310, W(1310, 0.35, -0.22, 1.15), WD(1310, (0.3, 0, 1)), WD(1310, (0, 1, 0)), 1.0, 'out')
hand('R', 1320, W(1320, 0.40, -0.20, 1.30), WD(1320, (0.55, 0.0, 0.2)), WD(1320, (0, 1, 0)), 1.0, 'out')
hand('R', 1345, W(1345, 0.40, -0.20, 1.31), WD(1345, (0.55, 0.0, 0.2)), WD(1345, (0, 1, 0)), 1.0, 'out')
hand('R', 1362, W(1362, 0.15, -0.25, 0.95), WD(1362, (0.1, 0, -1)), WD(1362, (0, 1, 0)), 0.0)
grip(RIGO, 1312, 'R', 'point'); grip(RIGO, 1318, 'R', 'fist'); grip(RIGO, 1350, 'R', 'relaxed')
rest('L', 1215)
fb(1215, 'neutral'); fb(1250, 'proud_s', 10); fb(1298, 'happy_peak', 6); fb(1325, 'proud_s', 8); fb(1350, 'happy_peak', 8)

# ================================================================== S8 (1371-1484): traffic starts; his face, surprise peak
body(1371, 0, -14, 4, 0); body(1440, 0, -18, -10, 0); body(1455, 0, -20, 10, -2); body(1470, 0, -18, 22, 2); body(1484, 0, -16, 28, 0)
fb(1440, 'frown_s', 6); fb(1450, 'surprise_peak', 6); fb(1468, 'eyeswide', 8)

# ================================================================== S9 (1485-1646): sits on the terrace edge with the mug; day -> night
legs(1485, 'sit'); body(1485, 8, -6, 10, 0); body(1520, 8, -8, 24, 0); body(1545, 8, -6, -18, 2); body(1565, 8, -8, 20, -2)
body(1585, 10, 0, -10, 0); body(1608, 10, -4, 18, 2); body(1630, 10, -2, -12, 0); body(1646, 10, 0, 0, 0)
MUG2 = lambda f: W(f, 0.36, -0.08, 0.98)
hand('R', 1485, MUG2(1485), WD(1485, (0.15, 0.25, -0.3)), WD(1485, (0, 1, 0.1)), 1.0)
hand('R', 1646, MUG2(1646), WD(1646, (0.15, 0.25, -0.3)), WD(1646, (0, 1, 0.1)), 1.0)
grip(RIGO, 1485, 'R', 'cup'); grip(RIGO, 1646, 'R', 'cup')
hand('L', 1485, W(1485, 0.42, 0.20, 0.70), WD(1485, (0.8, 0, -0.5)), WD(1485, (0, 0, -1)), 1.0)    # left hand on the knee
hand('L', 1646, W(1646, 0.42, 0.20, 0.70), WD(1646, (0.8, 0, -0.5)), WD(1646, (0, 0, -1)), 1.0)
grip(RIGO, 1485, 'L', 'relaxed')
fb(1485, 'annoyed_s', 8); fb(1510, 'frown_s', 6); fb(1530, 'annoyed_s', 6); fb(1556, 'angry_s', 6); fb(1578, 'tired', 8); fb(1600, 'annoyed_s', 6); fb(1625, 'angry_s', 8)

# ================================================================== S10 (1647-1889): kitchen, the truck, dishes, the photo falls
legs(1647, 'sit'); body(1647, 6, 8, 0); body(1664, 6, 4, 40, 0); body(1676, 6, 2, 60, 2); body(1700, 6, 6, 20, 0); body(1736, 8, 10, -6, 0)
body(1790, 6, 4, 30, 0); body(1830, 2, -4, 45, -4); body(1845, 4, 0, 30, 0); body(1889, 6, 6, 10, 0)
TT = K.z + 0.96 * 0.8
for side, sg in (('R', -1), ('L', 1)):
    for f in (1647, 1700, 1745, 1760, 1775, 1828, 1889):
        jit = 0.003 * (1 if (f // 15) % 2 else -1) if 1740 <= f <= 1790 else 0.0
        hand(side, f, W(f, 0.42, sg * 0.20, 0.0) + V((0, 0, TT + 0.012 + jit)), WD(f, (1, 0.1 * -sg, 0)), V((0, 0, -1)), 1.0)
    grip(RIGO, 1647, side, 'flat')
fb(1647, 'tired', 8); fb(1664, 'annoyed_s', 6); fb(1669, 'eyeswide', 6); fb(1700, 'surprise_peak', 6); fb(1720, 'angry_s', 8)
fb(1760, 'annoyed_s', 6); fb(1800, 'angry_s', 8); fb(1830, 'flinch', 5); fb(1850, 'eyeswide', 8); fb(1875, 'sad_s', 8)
# dish rattle (plates jitter) + photo frame tilts and falls
PL_ = [OB['Plate%d' % j] for j in range(6)]
for j, pl in enumerate(PL_):
    base = pl.rotation_euler.copy()
    for f in range(1730, 1800, 3):
        a = 0.06 * math.sin(f * 1.7 + j) * (1 - abs(f - 1765) / 40)
        pl.rotation_euler = (base.x + a, base.y + a * 0.5, base.z); pl.keyframe_insert('rotation_euler', frame=f)
    pl.rotation_euler = base; pl.keyframe_insert('rotation_euler', frame=1726); pl.keyframe_insert('rotation_euler', frame=1803)
PIV0 = PHOTO_PIV.location.copy()
for f, loc, rot in ((1, PIV0, (0, 0, 0)), (1790, PIV0, (0, 0, 0)), (1800, PIV0, (0, math.radians(8), 0)), (1806, PIV0 + V((0, 0, 0.01)), (0, math.radians(-6), 0)),
                    (1812, PIV0 + V((0, -0.06, -0.12)), (math.radians(-25), 0, 0)), (1826, PIV0 + V((0, -0.22, -1.0)), (math.radians(-80), 0, math.radians(10))),
                    (1838, V((PIV0.x, K.y + 1.85, K.z + 0.012)), (math.radians(-90), 0, math.radians(14))), (1842, V((PIV0.x, K.y + 1.85, K.z + 0.03)), (math.radians(-88), 0, math.radians(14))),
                    (1846, V((PIV0.x, K.y + 1.85, K.z + 0.012)), (math.radians(-90), 0, math.radians(14))), (1895, V((PIV0.x, K.y + 1.85, K.z + 0.012)), (math.radians(-90), 0, math.radians(14)))):
    PHOTO_PIV.location = loc; PHOTO_PIV.rotation_euler = rot
    PHOTO_PIV.keyframe_insert('location', frame=f); PHOTO_PIV.keyframe_insert('rotation_euler', frame=f)

# ================================================================== S11 (1890-2069): picks up the frame, looks at it, hands on head
legs(1890, 'crouch'); body(1890, 28, 22, 0); body(1915, 26, 26, 0)
FR_FLOOR = V((PIV0.x, K.y + 1.85, K.z + 0.012))
for side, sg in (('R', -1), ('L', 1)):
    hand(side, 1890, FR_FLOOR + V((-sg * 0.25, -0.18, 0.15)), V((0, 0.4, -1)), V((sg, 0, 0)), 1.0, 'out')
    hand(side, 1905, FR_FLOOR + V((-sg * 0.24, -0.05, 0.03)), V((0, 0.6, -0.8)), V((sg, 0, 0)), 1.0, 'out')
    grip(RIGO, 1890, side, 'relaxed'); grip(RIGO, 1905, side, 'cup')
# lift: frame turned face up toward him (1915-1985)
FR_HELD = lambda f: W(f, 0.42, 0.0, 0.62)
for f, h in ((1925, 0.0), (1950, 0.08), (1985, 0.1)):
    for side, sg in (('R', -1), ('L', 1)):
        hand(side, f, FR_HELD(f) + V((-sg * 0.235, 0, h)), V((0, 0.2, 1)), V((sg, 0, 0)), 1.0, 'out')
for f, loc, rot in ((1905, FR_FLOOR, (math.radians(-90), 0, math.radians(14))), (1925, FR_HELD(1925) + V((0, 0.02, 0.02)), (math.radians(-35), 0, 0)),
                    (1950, FR_HELD(1950) + V((0, 0.02, 0.10)), (math.radians(-30), 0, 0)), (1985, FR_HELD(1985) + V((0, 0.02, 0.12)), (math.radians(-30), 0, 0))):
    PHOTO_PIV.location = loc; PHOTO_PIV.rotation_euler = rot
    PHOTO_PIV.keyframe_insert('location', frame=f); PHOTO_PIV.keyframe_insert('rotation_euler', frame=f)
body(1950, 30, 30, 0); body(1985, 28, 28, 0)
fb(1890, 'sad_s', 8); fb(1925, 'regret_s', 10); fb(1960, 'sad_s', 8)
# 1990: standing at the table (whip). The frame lies on the table, face up; both hands on his head 2005-2060
legs(1990, 'stand'); body(1990, 4, 6, 0); body(2010, 6, 4, 0); body(2030, 6, 6, -6, 3); body(2050, 6, 4, 6, -3); body(2069, 6, 8, 0)
FR_TABLE = V((K.x + 0.55, K.y + 0.05, TT + 0.012))
for f, loc, rot in ((1989, FR_HELD(1985) + V((0, 0.02, 0.12)), (math.radians(-30), 0, 0)), (1990, FR_TABLE, (math.radians(-90), 0, math.radians(-90))), (2069, FR_TABLE, (math.radians(-90), 0, math.radians(-90)))):
    PHOTO_PIV.location = loc; PHOTO_PIV.rotation_euler = rot
    PHOTO_PIV.keyframe_insert('location', frame=f); PHOTO_PIV.keyframe_insert('rotation_euler', frame=f)
for fc in iter_fcurves(PHOTO_PIV.animation_data.action):
    for k in fc.keyframe_points:
        if int(k.co.x) == 1989: k.interpolation = 'CONSTANT'
for side, sg in (('R', -1), ('L', 1)):
    hand(side, 1990, W(1990, 0.25, sg * 0.25, 0.95), WD(1990, (0.2, 0, -1)), WD(1990, (0, -sg, 0)), 0.0)
    hand(side, 2003, W(2003, 0.03, sg * 0.112, 1.685 - 0.025 * (sg > 0)), WD(2003, (-0.3, -sg * 0.35, 0.9)), WD(2003, (0, -sg, -0.1)), 1.0, 'high')
    hand(side, 2060, W(2060, 0.02, sg * 0.112, 1.69 - 0.025 * (sg > 0)), WD(2060, (-0.3, -sg * 0.35, 0.9)), WD(2060, (0, -sg, -0.1)), 1.0, 'high')
    hand(side, 2064, W(2064, 0.32, sg * 0.27, 1.22), WD(2064, (0.6, 0, -0.8)), WD(2064, (0, -sg, 0)), 1.0, 'low')   # down on his own side first (no crossing)
    grip(RIGO, 2000, side, 'flat'); grip(RIGO, 2062, side, 'relaxed')
fb(1990, 'sad_s', 6); fb(2008, 'sad_peak', 6); fb(2040, 'sad_s', 8); fb(2056, 'sigh', 8)

for o_ in OB['cardboard_box_01_PIV'].children_recursive if 'cardboard_box_01_PIV' in OB else []:
    key_hide(o_, 1889, True)
# ================================================================== S12 (2070-2162): photo into the box; out of the pipe with the box
BOX_T = V((K.x + 0.40, K.y + 0.15, TT))
BOXP.location = BOX_T; BOXP.keyframe_insert('location', frame=2069)
show_ranges(BOXP, [(2070, FEND)])
for ch_ in BOXP.children: show_ranges(ch_, [(2070, FEND)])
for side, sg in (('R', -1), ('L', 1)):
    hand(side, 2070, FR_TABLE + V((-sg * 0.235, -0.02, 0.06)), V((0, 0.3, -1)), V((sg, 0, 0)), 1.0, 'out')
    hand(side, 2080, BOX_T + V((-sg * 0.235, 0, 0.42)), V((0, 0.3, -1)), V((sg, 0, 0)), 1.0, 'out')
    hand(side, 2094, BOX_T + V((-sg * 0.235, 0, 0.36)), V((0, 0.3, -1)), V((sg, 0, 0)), 1.0, 'out')
    grip(RIGO, 2070, side, 'cup')
body(2070, 22, 34, 0); body(2097, 24, 36, 0)
for f, loc, rot in ((2070, FR_TABLE + V((0, 0, 0.02)), (math.radians(-60), 0, math.radians(-90))), (2080, BOX_T + V((0, 0, 0.45)), (math.radians(-10), 0, 0)),
                    (2094, BOX_T + V((0, 0, 0.36)), (math.radians(-12), 0, 0)), (2097, BOX_T + V((0, 0, 0.36)), (math.radians(-12), 0, 0))):
    PHOTO_PIV.location = loc; PHOTO_PIV.rotation_euler = rot
    PHOTO_PIV.keyframe_insert('location', frame=f); PHOTO_PIV.keyframe_insert('rotation_euler', frame=f)
# 2099 (whip): outside, carrying the box at the waist with both hands under it, walking to the car
BOX_HOLD = lambda f: W(f, 0.38, 0.0, 0.92)
legs(2099, 'stand'); body(2099, 6, 16, 0); body(2162, 4, 10, 6, 0)
WALK['s12'] = (2099, 2162, (0.0, -34.0), (-1.6, -35.6))
walk_cycle(2099, 2162)
for f in (2099, 2130, 2162):
    for side, sg in (('R', -1), ('L', 1)):
        hand(side, f, BOX_HOLD(f) + WD(f, (0.0, sg * 0.21, -0.02)), WD(f, (0.9, -sg * 0.25, 0.1)), V((0, 0, 1)), 1.0, 'out')
        grip(RIGO, f, side, 'cup')
fb(2070, 'regret_s', 8); fb(2105, 'tired', 8); fb(2130, 'sad_s', 8)
# the box: on the table, then carried (keyed to his hands' midpoint), then on the passenger seat
BOXP.location = BOX_T; BOXP.keyframe_insert('location', frame=2097)
for f in (2099, 2115, 2130, 2146, 2162):
    BOXP.location = BOX_HOLD(f) + V((0, 0, -0.17)); BOXP.rotation_euler = (0, 0, math.radians(stance_at(f)[3])); BOXP.keyframe_insert('location', frame=f); BOXP.keyframe_insert('rotation_euler', frame=f)
# photo rides in the box
for f in (2099, 2115, 2130, 2146, 2162):
    PHOTO_PIV.location = BOX_HOLD(f) + V((0, 0, 0.12)); PHOTO_PIV.rotation_euler = (math.radians(-12), 0, math.radians(stance_at(f)[3] + 90))
    PHOTO_PIV.keyframe_insert('location', frame=f); PHOTO_PIV.keyframe_insert('rotation_euler', frame=f)

# ================================================================== S13-S14 (2163-end): in the car
# root parented to the car via keyed world positions every 2 frames
def car_xy(f):
    sc.frame_set(f); return CAR.matrix_world.copy()
CAR_SEAT_Z = -0.06
seatM = {}
for f in range(2163, FEND + 1, 2):
    Mw = car_xy(f); p = Mw @ V((CAR_SEAT.x, CAR_SEAT.y, CAR_SEAT_Z)); seatM[f] = p
    GROOT.location = p; GROOT.rotation_euler = (0, 0, 0); GROOT.keyframe_insert('location', frame=f); GROOT.keyframe_insert('rotation_euler', frame=f)
legs(2163, 'carsit'); legs(FEND, 'carsit')
def WC(f, lx, ly, lz):
    p = seatM.get(f) or seatM.get(f - 1) or seatM[min(seatM, key=lambda k: abs(k - f))]; return p + V((lx, ly, lz))
WHEEL = lambda f: WC(f, 0.40, 0.0, 0.80)
for f in list(range(2197, FEND, 4)) + [FEND - 1]:
    for side, sg in (('R', -1), ('L', 1)):
        hand(side, f, WHEEL(f) + V((0, sg * 0.17, 0.02)), V((0.4, -sg * 0.3, 0.85)), V((0.9, 0, -0.3)), 1.0, 'low')
        grip(RIGO, f, side, 'cup')
# right hand rests on the box beside him at the start (2163-2195)
for f in range(2163, 2197, 4):
    hand('R', f, WC(f, 0.15, -0.68, 0.78), V((0.6, 0, -0.8)), V((0, 0, -1)), 1.0, 'out')
    hand('L', f, WHEEL(f) + V((0, 0.17, 0.02)), V((0.4, -0.3, 0.85)), V((0.9, 0, -0.3)), 1.0, 'low')
grip(RIGO, 2165, 'R', 'flat'); grip(RIGO, 2192, 'R', 'flat'); grip(RIGO, 2202, 'R', 'cup')
BOX_SEAT = lambda f: WC(f, 0.15, -0.72, 0.36)
for f in range(2163, FEND + 1, 2):
    BOXP.location = BOX_SEAT(f); BOXP.rotation_euler = (0, 0, math.radians(90)); BOXP.keyframe_insert('location', frame=f); BOXP.keyframe_insert('rotation_euler', frame=f)
    PHOTO_PIV.location = BOX_SEAT(f) + V((0, 0, 0.36)); PHOTO_PIV.rotation_euler = (math.radians(-15), 0, math.radians(90)); PHOTO_PIV.keyframe_insert('location', frame=f); PHOTO_PIV.keyframe_insert('rotation_euler', frame=f)
# body: glance back at the house over his left shoulder (yaw +), regret peak, exhale forward
body(2163, 2, 14, -20, 0); body(2200, 2, 2, 10, 0); body(2215, 0, -4, 55, 3); body(2245, 0, -2, 62, 2); body(2262, 2, 4, 10, 0)
body(2330, 2, 2, 0, 0); body(2367, 2, 0, 20, 0); body(2380, 0, -4, 60, 3); body(2405, 0, -6, 66, 4); body(2440, 0, -2, 40, 2)
body(2460, 0, -8, 50, 0); body(2500, 4, 6, 6, 0); body(FEND, 4, 4, 0, 0)
fb(2163, 'sad_s', 8); fb(2215, 'regret_s', 8); fb(2245, 'sad_s', 8); fb(2290, 'tired', 10); fb(2370, 'sad_s', 6); fb(2384, 'regret_peak', 6)
fb(2410, 'regret_s', 8); fb(2440, 'eyeswide', 6); fb(2456, 'regret_peak', 6); fb(2485, 'sad_s', 8); fb(2500, 'exhale', 8); fb(2525, 'tired', 8)

# ================================================================== key the body / legs (with breathing drift) + face + blinks
rngi = random.Random(7)
fr_sorted = sorted(BPOSE)
for f in fr_sorted: key_pose(RIGO, f, BPOSE[f])
for f in range(1, FEND, 40):
    prev = [g for g in fr_sorted if g <= f]
    if not prev: continue
    nxt = [g for g in fr_sorted if g > f]
    if (nxt and nxt[0] - f < 12) or f - prev[-1] < 12: continue
    br = 1.2 * math.sin(f / 40 * math.pi)
    pz = {k: (v[0] + (br if k in ('Spine1', 'Spine2') else 0) + rngi.uniform(-0.6, 0.6), v[1] + rngi.uniform(-1.2, 1.2), v[2]) for k, v in BPOSE[prev[-1]].items()}
    key_pose(RIGO, f, pz)
hips = RIGO.pose.bones['mixamorig:Hips']
for f in sorted(LEGS):
    d = LEGS[f]; key_pose(RIGO, f, {k: v for k, v in d.items() if not k.startswith('_')})
    hips.location = (0, -d['_d'], 0); hips.keyframe_insert('location', frame=f)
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
CH.face_beats(OB['Main_Body'], FACE, FEND)
expl = [100, 236, 320, 400, 470, 870, 1061, 1140, 1240, 1350, 1400, 1450, 1578, 1640, 1760, 1830, 1975, 2048, 2120, 2240, 2372, 2470, 2530]
allb = sorted(set(expl + [f for f in range(60, FEND, 170) if all(abs(f - e) > 60 for e in expl)]))
CH.blinks(OB['Main_Body'], allb)

# ================================================================== prop attachments (Child Of with the inverse at the attach frame)
def child_of(o, bone, f_on, f_off=None, rig=None):
    rig = rig or RIGO
    c = o.constraints.new('CHILD_OF'); c.target = rig; c.subtarget = 'mixamorig:' + bone
    sc.frame_set(f_on); vl.update()
    Mh = rig.matrix_world @ rig.pose.bones['mixamorig:' + bone].matrix
    c.inverse_matrix = Mh.inverted()
    c.influence = 0.0; c.keyframe_insert('influence', frame=max(1, f_on - 1))
    c.influence = 1.0; c.keyframe_insert('influence', frame=f_on)
    if f_off:
        c.keyframe_insert('influence', frame=f_off); c.influence = 0.0; c.keyframe_insert('influence', frame=f_off + 1)
    for fc in iter_fcurves(o.animation_data.action):
        if 'influence' in fc.data_path:
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    return c
# mug: in the right hand in S1 and S9 (basis = its pose in the hand at the attach frame)
def place_in_hand(o, f, offset_local, rot_world):
    sc.frame_set(f); vl.update()
    Mh = RIGO.matrix_world @ RIGO.pose.bones['mixamorig:RightHand'].matrix
    o.matrix_world = Matrix.Translation(Mh @ offset_local) @ rot_world.to_4x4()
MUG_OFF = V((-0.035, 0.085, -0.06))
place_in_hand(MUG, 2, MUG_OFF, Matrix.Rotation(0, 3, 'Z'))
MUG.keyframe_insert('location', frame=2); MUG.keyframe_insert('rotation_euler', frame=2)
child_of(MUG, 'RightHand', 2, 121)
show_ranges(MUG, [(1, 121), (1485, 1646)]); [show_ranges(c, [(1, 121), (1485, 1646)]) for c in MUG.children]
c2 = MUG.constraints.new('CHILD_OF'); c2.target = RIGO; c2.subtarget = 'mixamorig:RightHand'
sc.frame_set(1487); vl.update()
Mh2 = RIGO.matrix_world @ RIGO.pose.bones['mixamorig:RightHand'].matrix
c2.inverse_matrix = Matrix.Identity(4)
MUG.keyframe_insert('location', frame=1486)
c2.influence = 0.0; c2.keyframe_insert('influence', frame=1485)
# S9: mug follows via its own keys (Mh2 @ offset) every 4 frames (simpler than stacked Child Of)
c2.influence = 0.0
for f in range(1485, 1647, 4):
    sc.frame_set(f); vl.update(); Mh_ = RIGO.matrix_world @ RIGO.pose.bones['mixamorig:RightHand'].matrix
    MUG.constraints[0].influence = 0.0
    MUG.location = Mh_ @ MUG_OFF; MUG.rotation_euler = (0, 0, 0); MUG.keyframe_insert('location', frame=f); MUG.keyframe_insert('rotation_euler', frame=f)
MUG.constraints.remove(c2)
# cheque in his right pinch 276-474, then the halves in each fist 474-514, then they fly over the ledge and land in the dirt
def follow(o, bone, frames, off_world_at_first, step=2, rig=None):
    rig = rig or RIGO
    f0 = frames[0]; sc.frame_set(f0); vl.update()
    Mh0 = rig.matrix_world @ rig.pose.bones['mixamorig:' + bone].matrix
    rel = Mh0.inverted() @ off_world_at_first
    for f in range(frames[0], frames[1] + 1, step):
        sc.frame_set(f); vl.update(); Mh = rig.matrix_world @ rig.pose.bones['mixamorig:' + bone].matrix
        Mw = Mh @ rel; o.matrix_world = Mw
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
def palm_of(side, f):
    sc.frame_set(f); vl.update()
    pb = RIGO.pose.bones['mixamorig:' + ('RightHand' if side == 'R' else 'LeftHand')]
    M = RIGO.matrix_world @ pb.matrix; pn = -M.col[2].xyz if side == 'R' else M.col[2].xyz
    return M.translation + M.col[1].xyz * 0.085 + pn.normalized() * 0.028
def rotM(X, Z):
    X = V(X).normalized(); Z = V(Z); Z = (Z - Z.dot(X) * X).normalized(); Y = Z.cross(X); return Matrix((X, Y, Z)).transposed().to_4x4()
R_READ = rotM((-0.6, 0.8, 0), (0.5, 0.35, 0.8))          # faces him + up, reads left-to-right from behind his shoulder
R_SHOW = rotM((1, 0, 0), (0, -1, 0.12))             # faces the lens in front of him (tear)
sc.frame_set(276); vl.update(); M0 = CHQ.matrix_world.copy()
for f in range(278, 471, 2):
    p_ = palm_of('R', f) + V((0.115, 0, 0.0))
    t = min(1.0, (f - 276) / 16.0)
    R_ = M0.to_quaternion().slerp(R_READ.to_quaternion(), t)
    CHQ.matrix_world = Matrix.Translation(M0.translation.lerp(p_, t)) @ R_.to_matrix().to_4x4()
    CHQ.keyframe_insert('location', frame=f); CHQ.keyframe_insert('rotation_euler', frame=f)
for f in range(472, 476, 2):
    p_ = (palm_of('R', f) + palm_of('L', f)) / 2
    CHQ.matrix_world = Matrix.Translation(p_) @ R_SHOW; CHQ.keyframe_insert('location', frame=f); CHQ.keyframe_insert('rotation_euler', frame=f)
key_hide(CHQ, 476, True)
for half, side, sx in ((CHQ_L, 'R', 1), (CHQ_R, 'L', -1)):
    show_ranges(half, [(476, 600)])
    for f in range(476, 515, 2):
        tw = max(0.0, min(1.0, (f - 482) / 25.0))
        p_ = palm_of(side, f) + V((sx * 0.065, 0, 0))
        R_ = R_SHOW @ Matrix.Rotation(math.radians(-sx * 25 * tw), 4, 'Y')
        half.matrix_world = Matrix.Translation(p_) @ R_; half.keyframe_insert('location', frame=f); half.keyframe_insert('rotation_euler', frame=f)
# toss: from the hands over the ledge into the dirt (515-545), then buried by the dirt pile (hidden at 560)
LAND = {CHQ_L: V((1.75, -5.15, 0.02)), CHQ_R: V((2.25, -5.3, 0.02))}
for half in (CHQ_L, CHQ_R):
    sc.frame_set(514); vl.update(); p0 = half.matrix_world.translation.copy(); r0 = half.matrix_world.to_euler()
    p1 = LAND[half]
    for k in range(1, 11):
        t = k / 10; f = 514 + k * 3
        p = p0.lerp(p1, t) + V((0, 0, 0.35 * math.sin(math.pi * t)))
        half.location = p; half.rotation_euler = (r0.x * (1 - t) + 0 * t, r0.y * (1 - t) + 0.05 * t, r0.z + 1.4 * t)
        half.keyframe_insert('location', frame=f); half.keyframe_insert('rotation_euler', frame=f)
    key_hide(half, 556, True)
# ghost cheque at the end (S14): halves rejoin 2423-2455, glow, dissolve upward 2480-2498, outside the driver window
GH_BASE = lambda f: CAR.matrix_world.translation if False else None
for half, sx in ((GH_L, -1), (GH_R, 1)):
    show_ranges(half, [(2423, 2500)])
    for f in range(2420, 2502, 2):
        sc.frame_set(f); vl.update(); cm = CAR.matrix_world
        t = max(0.0, min(1.0, (f - 2423) / 32.0)); gap = 0.09 * (1 - t) ** 2
        gl_ = V((0.42 + sx * gap * 1.5, 0.80, 1.86)); camL = V((-0.15, 1.95, 1.5))
        z_ = (camL - gl_).normalized(); x_ = (-z_).cross(V((0, 0, 1))).normalized(); y_ = z_.cross(x_)
        Rl = Matrix((x_, y_, z_)).transposed().to_4x4() @ Matrix.Rotation(math.radians(sx * 8 * (1 - t)), 4, 'Y')
        Mw_ = cm @ Matrix.Translation(gl_ + V((0, 0, 0.015 * math.sin(f / 9)))) @ Rl
        half.matrix_world = Mw_ @ Matrix.Scale(1.4, 4)
        half.keyframe_insert('location', frame=f); half.keyframe_insert('rotation_euler', frame=f)
gn_ = M_GHOST.node_tree.nodes
for f, v in ((1, 0.0), (2423, 0.0), (2440, 0.8), (2455, 0.8), (2462, 1.4), (2470, 0.9), (2500, 0.9)):
    gn_['GhostStr'].inputs[1].default_value = v; gn_['GhostStr'].inputs[1].keyframe_insert('default_value', frame=f)
for f, v in ((1, -1.0), (2480, -1.0), (2498, 1.6)):
    gn_['Dissolve'].outputs[0].default_value = v; gn_['Dissolve'].outputs[0].keyframe_insert('default_value', frame=f)

# props keyed from matrices can carry Euler flips between keys: no object motion blur on them (camera blur still applies)
for o_ in (CHQ, CHQ_L, CHQ_R, GH_L, GH_R, MUG):
    try: o_.cycles.use_motion_blur = False
    except Exception: o_['no_mblur'] = 1
exec(open(os.path.join(HERE, 'devices.py')).read())
