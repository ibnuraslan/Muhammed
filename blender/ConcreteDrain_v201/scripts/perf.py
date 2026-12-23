# exec'd from film.py: MAIN's performance (stances, body FK, legs, IK hands, grips, face, blinks), then comp.py.
# Helpers adapted from C32 HighwayHouse v201 shots.py.
def yawM(yaw): return Matrix.Rotation(math.radians(yaw), 3, 'Z')
def eul(M): return [math.degrees(a) for a in M.to_euler('XYZ')]
STANCES = []; WALK = {}
def stance(f, x, y, z, yaw): STANCES.append((f, x, y, z, yaw))
def stance_at(f):
    s = [x for x in sorted(STANCES) if x[0] <= f]; s = s[-1] if s else sorted(STANCES)[0]
    x, y, z, yaw = s[1:]
    for (f0, f1, p0, p1) in WALK.values():
        if s[0] <= f0 and f0 <= f:
            t = min(1.0, (f - f0) / float(f1 - f0)); x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t
    return x, y, z, yaw
def W(f, lx, ly, lz):
    x, y, z, yaw = stance_at(f); return V((x, y, z)) + yawM(yaw) @ V((lx, ly, lz))
def WD(f, d): return yawM(stance_at(f)[3]) @ V(d)
ZW = ZL + 0.012                       # sidewalk top
GRIP_OFF_R = float(os.environ.get('GRIP_OFF_R', '0.04'))
stance(1, 0.0, 2.08, ZW, -90)         # B1-B4 behind the barrow, facing the street (-Y)
stance(373, 1.15, 1.95, ZW, -105)     # B5-B6 looking at the eroded edge / the sinkhole (turned a little to his left = +X)
stance(611, 0.55, 1.90, ZW, -80)      # B7 by the plug, toward the camera
stance(780, SX + 1.3, 1.75, 0.03, -90)   # B8-B12 on top of the section, small, proud
stance(1520, 0.55, 1.90, ZW, -90)     # B13 at the curb as the water rises (steps back 1590-1625)
WALK['b13'] = (1590, 1626, (0.55, 1.90), (0.65, 2.55))
stance(1669, 2.4, 4.6, ZL, -100)      # B14 on his lawn in the flood
stance(1812, 2.1, 4.2, ZL, -95)       # B15 swatting
stance(2048, -0.80, 1.78, ZW, -95)    # B16 reading the notice on the stake (it faces him)
stance(2229, -0.15, 1.85, ZW, -90)    # B17 facing the lens beside the plug and the counter
def root_anim():
    keys = {}
    for (f, x, y, z, yaw) in sorted(STANCES): keys[f] = (x, y, z, yaw)
    for (f0, f1, p0, p1) in WALK.values():
        x, y, z, yaw = stance_at(f0); keys[f0] = (p0[0], p0[1], z, yaw); keys[f1] = (p1[0], p1[1], z, yaw)
    for f in sorted(keys):
        x, y, z, yaw = keys[f]
        GROOT.location = (x, y, z); GROOT.rotation_euler = (0, 0, math.radians(yaw))
        GROOT.keyframe_insert('location', frame=f); GROOT.keyframe_insert('rotation_euler', frame=f)
    walk_starts = {w[0] for w in WALK.values()}
    for fc in iter_fcurves(GROOT.animation_data.action):
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR' if int(k.co.x) in walk_starts else 'CONSTANT'
BPOSE = {}
def body(f, lean=0.0, pitch=0.0, yaw=0.0, tilt=0.0, twist=0.0):
    BPOSE[f] = {'Spine': (lean * 0.4, twist * 0.3, 0), 'Spine1': (lean * 0.4, twist * 0.35, 0), 'Spine2': (lean * 0.2, twist * 0.35, 0),
               'Neck': (pitch * 0.4, yaw * 0.4, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.6, tilt * 0.6)}
LEGS = {}
def legs(f, kind, phase=0.0):
    if kind == 'stand': d = 0.0; ul = (2, 2); lg = (-3, -3); ft = (1, 1)
    elif kind == 'brace': d = 0.05; ul = (14, 4); lg = (-18, -8); ft = (4, 4)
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
    if kind == 'back': return W(f, -0.6, sg * 0.45, 0.9)
def hand(side, f, palm_c, fingers, palm, infl=1.0, pk='low'):
    M = handM(side, fingers, palm); key_ik(IKT, side, f, wrist_for(palm_c, M, side), eul(M), pole(side, f, pk), infl)
def rest(side, f):
    tgt, po, ik, cr = IKT[side]; ik.influence = 0; cr.influence = 0
    ik.keyframe_insert('influence', frame=f); cr.keyframe_insert('influence', frame=f)
CH_EXPR = {
    'focus_s': {'brows_down': 0.55, 'brows_angry': 0.2, 'vis_M': 0.3}, 'effort_s': {'brows_down': 0.5, 'vis_E': 0.4, 'stubborn': 0.35},
    'smug': {'smile_L': 0.6, 'happy': 0.45, 'brows_up': 0.25}, 'smug_peak': {'happy': 1.25, 'smile': 0.35, 'brows_up': 0.5},
    'frown_s': {'frown': 0.7, 'brows_down': 0.5}, 'suspicious': {'brows_down': 0.7, 'brows_angry': 0.35, 'smile_R': 0.2, 'vis_M': 0.3},
    'annoyed_s': {'annoyed': 0.8, 'brows_down': 0.3}, 'worried': {'brows_sad': 0.7, 'sad': 0.35, 'vis_E': 0.2},
    'dismay': {'sad': 0.8, 'brows_sad': 0.9, 'vis_O': 0.35}, 'dismay_peak': {'surprised': 0.8, 'sad': 0.7, 'brows_sad': 1.0, 'vis_O': 0.5},
    'wince': {'brows_down': 0.8, 'brows_angry': 0.4, 'smile_R': 0.3, 'vis_E': 0.4, 'eyes_wide': 0.0},
    'disgust': {'angry': 0.5, 'frown': 0.8, 'brows_down': 0.6, 'vis_E': 0.4},
    'shock_peak': {'surprised': 1.35, 'eyes_wide': 0.85, 'brows_up': 0.8, 'vis_O': 0.6}, 'eyeswide': {'eyes_wide': 0.8, 'brows_up': 0.5},
    'regret_s': {'regret': 0.85, 'brows_sad': 0.4}, 'sad_peak': {'sad': 1.3, 'brows_sad': 0.9, 'frown': 0.5},
    'proud_s': {'happy': 0.75, 'brows_up': 0.3}, 'stern': {'stubborn': 0.6, 'brows_down': 0.4},
}
CH.EXPR.update(CH_EXPR)
FACE = []
def fb(f, name, ramp=8): FACE.append((f, name, ramp))

# ---------------------------------------------------------------- B1-B4 (1-372): pour. Fists on the grips (keyed to the barrow every 2 f)
legs(1, 'brace'); legs(372, 'brace')
body(1, 14, 24, 0, 0); body(30, 18, 28, -4, 0); body(60, 20, 30, 4, 2); body(100, 22, 32, -6, -2); body(150, 21, 30, 6, 0)
body(200, 22, 34, -4, 2); body(246, 22, 32, 0, 0); body(300, 18, 26, 0, 0); body(340, 8, 18, 0, 0); body(372, 4, 10, 0, 0)
for side in ('R', 'L'):
    med = V((1, 0, 0)) if side == 'R' else V((-1, 0, 0))       # facing -Y: his right = -X, medial for the right hand = +X
    for f in list(range(1, 341, 2)) + [341]:
        g = wb_world(f, GRIP_L[side])
        sc.frame_set(f); vl.update(); bar_dir = (WB_PIV.matrix_world.to_3x3() @ V((0, 1, 0))).normalized()
        fing = (V((0, 0, -1)) - bar_dir * V((0, 0, -1)).dot(bar_dir)).normalized()
        off_ = 0.022 if side == 'L' else GRIP_OFF_R
        hand(side, f, g - med * off_ + V((0, 0, 0.012)), fing + med * 0.25, med, 1.0, 'low')
    grip(RIGO, 1, side, 'fist'); grip(RIGO, 340, side, 'fist'); grip(RIGO, 346, side, 'relaxed')
    rest(side, 350)
fb(1, 'effort_s', 4); fb(40, 'focus_s', 8); fb(90, 'effort_s', 8); fb(140, 'focus_s', 8); fb(190, 'effort_s', 8); fb(230, 'focus_s', 8)

# ---------------------------------------------------------------- B5 (373-534): the belief. Hands frame (373-392), point at the trickle
legs(373, 'stand')
body(373, 10, 26, 10, 0); body(393, 6, 12, 14, 3); body(420, 5, 8, 8, -2); body(446, 8, 16, 16, 4); body(480, 6, 10, 10, 0); body(510, 5, 6, 0, -3); body(534, 6, 12, 6, 0)
# right hand points down at the trickle (446-520), left hand on hip (palm on the hip bone)
TRK = V((1.0, 0.58, ZL))
hand('R', 380, W(380, 0.18, -0.22, 0.95), WD(380, (0.2, 0, -1)), WD(380, (0, 1, 0)), 0.0)
hand('R', 440, W(440, 0.30, -0.18, 1.05), (TRK - W(440, 0.3, -0.18, 1.05)).normalized(), WD(440, (0, 1, 0.2)), 1.0, 'out')
hand('R', 452, W(452, 0.42, -0.14, 1.10), (TRK - W(452, 0.42, -0.14, 1.1)).normalized(), WD(452, (0, 1, 0.2)), 1.0, 'out')
hand('R', 520, W(520, 0.42, -0.14, 1.10), (TRK - W(520, 0.42, -0.14, 1.1)).normalized(), WD(520, (0, 1, 0.2)), 1.0, 'out')
hand('R', 534, W(534, 0.20, -0.24, 0.95), WD(534, (0.2, 0, -1)), WD(534, (0, 1, 0)), 0.0)
grip(RIGO, 373, 'R', 'relaxed'); grip(RIGO, 440, 'R', 'relaxed'); grip(RIGO, 448, 'R', 'point'); grip(RIGO, 522, 'R', 'point'); grip(RIGO, 534, 'R', 'relaxed')
hand('L', 380, W(380, 0.02, 0.20, 0.98), WD(380, (0.3, -0.3, -0.9)), WD(380, (0, -1, 0)), 0.0, 'out')
hand('L', 398, W(398, 0.02, 0.215, 1.00), WD(398, (0.45, -0.25, -0.85)), WD(398, (-0.2, -1, 0)), 1.0, 'out')
hand('L', 534, W(534, 0.02, 0.215, 1.00), WD(534, (0.45, -0.25, -0.85)), WD(534, (-0.2, -1, 0)), 1.0, 'out')
grip(RIGO, 380, 'L', 'relaxed'); grip(RIGO, 398, 'L', 'cup')
fb(373, 'frown_s', 8); fb(393, 'suspicious', 6); fb(430, 'annoyed_s', 8); fb(446, 'frown_s', 6); fb(470, 'suspicious', 8); fb(500, 'annoyed_s', 8)
# ---------------------------------------------------------------- B6 (535-610): sinkhole (feet only in frame); face worried off-shot
body(535, 14, 36, 8, 0); body(610, 12, 32, 4, 0)
fb(535, 'worried', 8); fb(575, 'frown_s', 8)
hand('L', 610, W(610, 0.02, 0.215, 1.00), WD(610, (0.45, -0.25, -0.85)), WD(610, (-0.2, -1, 0)), 1.0, 'out')
# ---------------------------------------------------------------- B7 (611-779): satisfied nods + thumbs-up (right) at "easiest" (693)
legs(611, 'stand')
body(611, 4, 10, 0, 0); body(660, 2, 4, 0, 0); body(668, 2, 14, 0, 2); body(676, 2, 0, 0, -2); body(684, 2, 14, 0, 0); body(692, 1, -6, 4, 3)
body(720, 0, -8, 6, 4); body(750, 0, -6, -3, 2); body(779, 0, -4, 0, 0)
rest('L', 616)
hand('L', 612, W(612, 0.02, 0.215, 1.00), WD(612, (0.45, -0.25, -0.85)), WD(612, (-0.2, -1, 0)), 0.0, 'out')
hand('R', 660, W(660, 0.20, -0.22, 0.95), WD(660, (0.2, 0, -1)), WD(660, (0, 1, 0)), 0.0)
hand('R', 680, W(680, 0.30, -0.22, 1.12), WD(680, (0.7, 0.1, 0.4)), WD(680, (0, 1, 0)), 1.0, 'low')
hand('R', 692, W(692, 0.38, -0.16, 1.28), WD(692, (0.9, 0.15, 0.1)), WD(692, (0, 1, 0)), 1.0, 'low')
hand('R', 748, W(748, 0.38, -0.155, 1.29), WD(748, (0.9, 0.15, 0.1)), WD(748, (0, 1, 0)), 1.0, 'low')
hand('R', 770, W(770, 0.06, -0.24, 0.93), WD(770, (0.1, -0.1, -1)), WD(770, (0, 1, 0)), 1.0, 'out')
hand('R', 779, W(779, 0.05, -0.24, 0.93), WD(779, (0.1, -0.1, -1)), WD(779, (0, 1, 0)), 1.0, 'out')
grip(RIGO, 660, 'R', 'relaxed'); grip(RIGO, 682, 'R', 'thumbsup'); grip(RIGO, 750, 'R', 'thumbsup'); grip(RIGO, 770, 'R', 'relaxed')
fb(611, 'proud_s', 8); fb(640, 'smug', 8); fb(668, 'smug', 6); fb(690, 'smug_peak', 6); fb(715, 'smug', 10); fb(745, 'proud_s', 10)
# ---------------------------------------------------------------- B8-B12 (780-1519): small on top of the section, proud, then (B11-12) unaware
legs(780, 'stand')
body(780, 0, -6, 0, 0); body(840, 0, -8, 10, 2); body(900, 0, -4, -8, 0); body(960, 0, -8, 4, 2); body(1040, 0, -6, -6, 0); body(1200, 0, -4, 8, 0); body(1500, 0, -6, 0, 0)
rest('R', 780); rest('L', 780); grip(RIGO, 780, 'R', 'relaxed'); grip(RIGO, 780, 'L', 'relaxed')
hand('R', 780, W(780, 0.02, -0.215, 1.00), WD(780, (0.45, 0.25, -0.85)), WD(780, (-0.2, 1, 0)), 1.0, 'out')
hand('L', 780, W(780, 0.02, 0.215, 1.00), WD(780, (0.45, -0.25, -0.85)), WD(780, (-0.2, -1, 0)), 1.0, 'out')
hand('R', 1519, W(1519, 0.02, -0.215, 1.00), WD(1519, (0.45, 0.25, -0.85)), WD(1519, (-0.2, 1, 0)), 1.0, 'out')
hand('L', 1519, W(1519, 0.02, 0.215, 1.00), WD(1519, (0.45, -0.25, -0.85)), WD(1519, (-0.2, -1, 0)), 1.0, 'out')
grip(RIGO, 790, 'R', 'cup'); grip(RIGO, 790, 'L', 'cup')
fb(780, 'smug', 8); fb(900, 'proud_s', 10); fb(1040, 'smug', 10); fb(1300, 'proud_s', 10)
# ---------------------------------------------------------------- B13 (1520-1668): rain, water rises, steps back (legs/feet + face)
rest('R', 1520); rest('L', 1520)
hand('R', 1520, W(1520, 0.1, -0.2, 0.9), WD(1520, (0.2, 0, -1)), WD(1520, (0, 1, 0)), 0.0)
hand('L', 1520, W(1520, 0.1, 0.2, 0.9), WD(1520, (0.2, 0, -1)), WD(1520, (0, -1, 0)), 0.0)
legs(1520, 'stand'); legs(1588, 'stand'); walk_cycle(1590, 1626); legs(1630, 'stand')
body(1520, 2, 18, 0, 0); body(1560, 4, 26, 8, 0); body(1600, -4, 10, -6, 0); body(1630, -2, 16, 0, 0); body(1668, 0, 20, 6, 0)
fb(1520, 'worried', 8); fb(1570, 'eyeswide', 6); fb(1600, 'dismay', 8); fb(1640, 'worried', 8)
# ---------------------------------------------------------------- B14 (1669-1811): flooded lawn, looks around, arms a little out
legs(1669, 'stand'); legs(1811, 'stand')
body(1669, 0, 6, -30, 0); body(1700, 0, 4, 20, -3); body(1730, 0, 10, 45, 2); body(1760, 0, 2, -20, 3); body(1790, 2, 14, 0, 0); body(1811, 2, 10, -10, 0)
for f in (1669, 1700, 1740, 1780, 1811):
    hand('R', f, W(f, 0.12, -0.36, 1.0), WD(f, (0.3, -0.4, -0.8)), WD(f, (0, 0, -1)), 1.0, 'out')
    hand('L', f, W(f, 0.12, 0.36, 1.0), WD(f, (0.3, 0.4, -0.8)), WD(f, (0, 0, -1)), 1.0, 'out')
grip(RIGO, 1669, 'R', 'flat'); grip(RIGO, 1669, 'L', 'flat')
fb(1669, 'dismay', 6); fb(1700, 'dismay_peak', 6); fb(1730, 'worried', 8); fb(1760, 'dismay', 8); fb(1790, 'annoyed_s', 8)
# ---------------------------------------------------------------- B15 (1812-2047): mosquitoes; left hand waves them off (palm >= 12 cm from the face)
legs(1812, 'stand'); legs(2047, 'stand')
body(1812, 0, 8, 0, 0); body(1900, -2, -6, 10, 0); body(1940, -4, -10, -12, 3); body(1980, -4, -8, 14, -3); body(2020, -2, -4, -8, 2); body(2047, 0, 0, 0, 0)
hand('R', 1812, W(1812, 0.12, -0.36, 1.0), WD(1812, (0.3, -0.4, -0.8)), WD(1812, (0, 0, -1)), 1.0, 'out')
hand('R', 1900, W(1900, 0.10, -0.25, 0.92), WD(1900, (0.2, 0, -1)), WD(1900, (0, 1, 0)), 0.0)
hand('L', 1812, W(1812, 0.12, 0.36, 1.0), WD(1812, (0.3, 0.4, -0.8)), WD(1812, (0, 0, -1)), 1.0, 'out')
for k, f in enumerate(range(1960, 2031, 10)):
    sgn = 1 if k % 2 else -1
    hand('L', f, W(f, 0.42, 0.10 + 0.14 * sgn, 1.50), WD(f, (0.1, 0.25 * sgn, 1)), WD(f, (1, 0, 0)), 1.0, 'out')
hand('L', 1950, W(1950, 0.30, 0.25, 1.25), WD(1950, (0.1, 0.0, 1)), WD(1950, (1, 0, 0)), 1.0, 'out')
hand('L', 2040, W(2040, 0.30, 0.25, 1.22), WD(2040, (0.1, 0.0, 1)), WD(2040, (1, 0, 0)), 1.0, 'out')
hand('L', 2047, W(2047, 0.24, 0.26, 1.10), WD(2047, (0.3, 0.1, 0.6)), WD(2047, (1, 0, 0)), 1.0, 'out')
hand('L', 2070, W(2070, 0.1, 0.25, 0.92), WD(2070, (0.2, 0, -1)), WD(2070, (0, -1, 0)), 0.0)
grip(RIGO, 1950, 'L', 'flat'); grip(RIGO, 2040, 'L', 'flat'); grip(RIGO, 1900, 'R', 'relaxed')
fb(1812, 'worried', 8); fb(1892, 'eyeswide', 6); fb(1930, 'disgust', 8); fb(1965, 'wince', 6); fb(2000, 'disgust', 8); fb(2030, 'wince', 8)
# ---------------------------------------------------------------- B16 (2048-2228): reads the notice on the stake (hands relaxed)
rest('R', 2048); rest('L', 2048)
legs(2048, 'stand')
body(2048, 4, 10, 30, 0); body(2080, 8, 18, 0, 0); body(2106, 10, 22, -4, 2); body(2125, 2, 4, 0, 0); body(2147, -6, -8, 0, 0); body(2175, 0, 4, 6, 2); body(2200, 1, 2, -6, -2); body(2228, 2, 6, 0, 0)
fb(2048, 'neutral', 8); fb(2080, 'frown_s', 8); fb(2106, 'suspicious', 6); fb(2130, 'eyeswide', 6); fb(2147, 'shock_peak', 6); fb(2175, 'dismay', 8)
# ---------------------------------------------------------------- B17 (2229-2455): jaw drop at $300, palms-up shrug at "every", head sinks at "blocked"
legs(2229, 'stand')
body(2229, 0, 6, 0, 0); body(2262, -4, -6, 0, 0); body(2270, -6, -10, 0, 0); body(2300, -2, 0, 6, 0); body(2324, 0, 2, 0, 8); body(2346, 0, 4, 0, 10); body(2370, 0, 4, 0, 4)
body(2411, 8, 30, 0, 0); body(2440, 10, 34, -6, 0); body(FEND, 10, 32, 4, 0)
for side, sg in (('R', -1), ('L', 1)):
    hand(side, 2229, W(2229, 0.1, sg * 0.22, 0.9), WD(2229, (0.2, 0, -1)), WD(2229, (0, -sg, 0)), 0.0)
    hand(side, 2306, W(2306, 0.16, sg * 0.23, 0.96), WD(2306, (0.4, sg * 0.1, -0.8)), WD(2306, (0, -sg, 0)), 1.0, 'low')
    hand(side, 2322, W(2322, 0.32, sg * 0.27, 1.03), WD(2322, (0.85, sg * 0.35, 0.1)), WD(2322, (0, 0, 1)), 1.0, 'low')
    hand(side, 2346, W(2346, 0.33, sg * 0.28, 1.04), WD(2346, (0.85, sg * 0.35, 0.1)), WD(2346, (0, 0, 1)), 1.0, 'low')
    hand(side, 2372, W(2372, 0.15, sg * 0.24, 0.95), WD(2372, (0.3, 0, -1)), WD(2372, (0, -sg, 0)), 0.0)
    grip(RIGO, 2306, side, 'relaxed'); grip(RIGO, 2322, side, 'flat'); grip(RIGO, 2346, side, 'flat'); grip(RIGO, 2372, side, 'relaxed')
fb(2229, 'dismay', 6); fb(2262, 'shock_peak', 6); fb(2290, 'eyeswide', 8); fb(2310, 'dismay', 6); fb(2324, 'dismay_peak', 6); fb(2380, 'eyeswide', 6)
fb(2411, 'sad_peak', 6); fb(2440, 'regret_s', 10)

# ---------------------------------------------------------------- key the body / legs (+ breathing drift), face, blinks
rngi = random.Random(7)
fr_sorted = sorted(BPOSE)
for f in fr_sorted: key_pose(RIGO, f, BPOSE[f])
for f in range(1, FEND, 30):
    prev = [g for g in fr_sorted if g <= f]
    if not prev: continue
    nxt = [g for g in fr_sorted if g > f]
    if (nxt and nxt[0] - f < 10) or f - prev[-1] < 10: continue
    br = 1.2 * math.sin(f / 40 * math.pi)
    pz = {k: (v[0] + (br if k in ('Spine1', 'Spine2') else 0) + rngi.uniform(-0.6, 0.6), v[1] + rngi.uniform(-1.5, 1.5), v[2] + rngi.uniform(-0.8, 0.8)) for k, v in BPOSE[prev[-1]].items()}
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
# a key followed by another key one frame later is a hard switch (stance change at a cut): hold it, so motion blur on the
# frame before the cut never streaks a hand or the body toward the next set-up
SWITCH = set()
def hold_switches(idb):
    ad = getattr(idb, 'animation_data', None)
    if not ad or not ad.action: return
    for fc in iter_fcurves(ad.action):
        kp = fc.keyframe_points
        for i in range(len(kp) - 1):
            if kp[i + 1].co.x - kp[i].co.x <= 1.01 and abs(kp[i + 1].co.y - kp[i].co.y) > 1e-4:
                kp[i].interpolation = 'CONSTANT'; SWITCH.add(int(round(kp[i].co.x)))
for side in ('R', 'L'):
    for o in IKT[side][:2]: hold_switches(o)
hold_switches(RIGO); hold_switches(GROOT)
print('SWITCH frames', sorted(SWITCH))
CH.face_beats(BODY, FACE, FEND)
expl = [50, 160, 300, 420, 500, 600, 650, 740, 860, 1000, 1150, 1300, 1450, 1560, 1650, 1720, 1800, 1880, 1990, 2090, 2190, 2300, 2390]
allb = sorted(set(expl + [f for f in range(60, FEND, 150) if all(abs(f - e) > 60 for e in expl)]))
CH.blinks(BODY, allb)
print('PERF_DONE')
exec(open(os.path.join(HERE, 'comp.py')).read())
