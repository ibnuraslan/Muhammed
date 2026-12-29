# ---- stage 2: acting, props, effects. Shots (plan): S1 1-307, S2 308-633, S3 634-857, S4 858-1037, S5 1038-1396, S6 1397-1509,
# S7 1510-1778, S8 1779-1980, S9 1981-2296, S10 2297-2677, S11 2678-2834, S12 2835-2992, S13 2993-3115, S14 3116-3349, S15 3350-3570
PFX = 'mixamorig:'
camd = bpy.data.cameras.new('FilmCam'); CAM = OB.new('FilmCam', camd); sc.collection.objects.link(CAM); sc.camera = CAM
FAR = (0, -300)
def bonep(rig, name, f):
    sc.frame_set(f); vl.update(); return rig.matrix_world @ rig.pose.bones[PFX + name].head
def grasp(rig, side, f):
    S = 'Right' if side == 'R' else 'Left'
    ps = [bonep(rig, S + n, f) for n in ('HandIndex1', 'HandMiddle1', 'HandThumb2', 'HandIndex2')]
    return sum(ps, V()) / len(ps)
def palm_top(rig, side, f, up=0.03):
    S = 'Right' if side == 'R' else 'Left'
    return (bonep(rig, S + 'Hand', f) + bonep(rig, S + 'HandMiddle1', f)) / 2 + V((0, 0, up))
def keyloc(o, f, loc, rot=None):
    o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
def follow_pts(o, f0, f1, fn, rotfn=None, step=2):
    for f in list(range(f0, f1, step)) + [f1]:
        keyloc(o, f, fn(f), rotfn(f) if rotfn else None)
def idle(act, f, kind='sides'):
    pose_idle(act, f, kind)
def kneel(act, f):
    act.LG[f] = {'LeftUpLeg': (-95, 0, 0), 'RightUpLeg': (-8, 0, 0), 'LeftLeg': (95, 0, 0), 'RightLeg': (112, 0, 0),
                 'LeftFoot': (5, 0, 0), 'RightFoot': (-40, 0, 0), '_d': 0.46}
def hunch(act, f):
    """natural pain stagger (NATURAL POSTURE RULE: no kneeling): knees slightly bent, bent at the hips, hands braced on the thighs"""
    act.LG[f] = {'LeftUpLeg': (-28, 0, 0), 'RightUpLeg': (-22, 0, 0), 'LeftLeg': (42, 0, 0), 'RightLeg': (36, 0, 0),
                 'LeftFoot': (-14, 0, 0), 'RightFoot': (-12, 0, 0), '_d': 0.08}
def walkto(act, f0, f1, p0, p1, yaw, kind='walk', sps=1.9):
    act.stance(f0, p0[0], p0[1], 0, yaw); act.walk(f0, f1, p0, p1); act.walk_cycle(f0, f1, kind, sps); act.legs(f1, 'stand'); act.stance(f1 + 1, p1[0], p1[1], 0, yaw)
def wave_run(act, f0, f1):
    """running arm swing (hands below shoulders)"""
    for k, f in enumerate(range(f0, f1, 10)):
        s = 1 if k % 2 == 0 else -1
        act.handL('R', f, (0.10 * s + 0.04, -0.23, 0.98), (0.5, 0.1, 0.3), (0, 1, 0), pk='back'); act.handL('L', f, (-0.10 * s + 0.04, 0.23, 0.98), (0.5, -0.1, 0.3), (0, -1, 0), pk='back')
        act.grip(f, 'R', 'relaxed'); act.grip(f, 'L', 'relaxed')
L_ = LEAD
# ================= LEAD (Leo, the employee)
# STORY ORDER (client, Dec 28): Leo first appears on 'One employee notices'. The opening and 'Nobody knows' are a visitor (WOMAN).
L_.stance(1, *FAR, 0, 0); L_.legs(1, 'stand'); idle(L_, 1)
WM = ACT['wom']
# S1-S2: at the phone vitrine (-7, 0), facing +X, awe at the glass
WM.stance(1, -7.80, 0.04, 0, 0); WM.legs(1, 'stand')
idle(WM, 1); WM.body(1, lean=14, pitch=8, yaw=0)
WM.fb(1, 'jawdrop', 2); WM.fb(40, 'awe', 10); WM.fb(110, 'awe_smile', 12); WM.fb(200, 'happy_peak', 12); WM.fb(330, 'aha', 10); WM.fb(420, 'awe_smile', 10)
WM.body(60, lean=10, pitch=4, yaw=8); WM.body(130, lean=4, pitch=-6, yaw=-20); WM.body(200, lean=2, pitch=-10, yaw=25, tilt=4); WM.body(300, lean=8, pitch=6, yaw=0)
WM.body(420, lean=12, pitch=8, yaw=-6); WM.blink(52, 150, 240, 345, 410, 520)
# S2/S3: the same visitor tours the exhibits (reaction intercuts every <= 2 s): newspaper case, then the trophy case
WM.stance(441, -3.0, 2.42, 0, 90); WM.legs(441, 'stand'); idle(WM, 441); WM.body(441, lean=18, pitch=14); WM.body(560, lean=22, pitch=16, yaw=-6)
WM.fb(441, 'confused', 6); WM.fb(470, 'eyeswide', 6); WM.fb(592, 'horror', 6); WM.body(588, lean=4, pitch=-4, yaw=-30); WM.blink(500, 610)
WM.stance(634, -2.45, -2.45, 0, -110); WM.legs(634, 'stand'); idle(WM, 634); WM.body(634, lean=10, pitch=8); WM.body(721, lean=4, pitch=0, yaw=10)
WM.fb(634, 'awe', 8); WM.fb(721, 'jawdrop', 5); WM.fb(760, 'confused', 8); WM.blink(700, 800)
# S4 (858-1037): beside the crate, shrug on "Nobody knows"
WM.stance(836, 5.10, -1.25, 0, 235); WM.legs(836, 'stand'); idle(WM, 836)   # v202: plaque insert ends at 835; WM.body(858, lean=2, yaw=10)
for side, sg in (('R', -1), ('L', 1)):
    WM.handL(side, 876, (0.28, sg * 0.32, 1.02), (0.5, sg * 0.5, 0.15), (0, 0, 1), pk='low'); WM.grip(876, side, 'flat')
    WM.handL(side, 925, (0.28, sg * 0.32, 1.02), (0.5, sg * 0.5, 0.15), (0, 0, 1), pk='low')
idle(WM, 945)
WM.body(876, lean=-2, pitch=-4, tilt=8, yaw=12); WM.body(925, lean=0, pitch=0, tilt=-4, yaw=30); WM.body(960, lean=2, pitch=2, yaw=-25); WM.body(1010, lean=2, pitch=0, yaw=-35)
WM.fb(858, 'neutral', 6); WM.fb(872, 'confused', 6); WM.fb(930, 'nervous2', 8); WM.fb(985, 'confused', 8); WM.blink(900, 990)
WM.stance(1038, *FAR, 0, 0)
# S5 (1038-1396): walks, double take, reads the locked case, day screen
walkto(L_, 1038, 1104, (6.05, 2.35), (7.85, 3.05), 22)
idle(L_, 1038); L_.body(1040, lean=3, yaw=0); L_.body(1100, lean=2, yaw=8); L_.body(1108, lean=0, yaw=-55, pitch=-3); L_.body(1116, lean=0, yaw=-60)
L_.fb(1040, 'calm', 8); L_.fb(1106, 'eyeswide', 4); L_.fb(1120, 'confused', 8)
walkto(L_, 1125, 1168, (7.95, 3.10), (8.58, 3.55), 80, sps=1.6)
L_.stance(1169, 8.58, 3.58, 0, 90); idle(L_, 1169); L_.body(1170, lean=12, pitch=8, yaw=0); L_.body(1250, lean=16, pitch=10, yaw=6); L_.body(1316, lean=14, pitch=6, yaw=-4)
L_.fb(1206, 'focus', 8); L_.fb(1260, 'confused', 8); L_.fb(1300, 'frown_s', 8)
L_.body(1338, lean=4, pitch=-12, yaw=-34); L_.body(1380, lean=4, pitch=-10, yaw=-30); L_.fb(1341, 'squint', 6); L_.fb(1384, 'determined', 6); L_.blink(1220, 1290, 1360)
# S6 (1397-1509): glance left/right, sidestep, elbow strike into the frosted front pane (y 4.36)
L_.body(1400, lean=2, pitch=0, yaw=50); L_.body(1414, lean=2, yaw=-45); L_.body(1426, lean=2, yaw=0); L_.fb(1398, 'nervous', 5); L_.fb(1426, 'determined', 6)
L_.stance(1432, 8.60, 3.84, 0, 90); L_.legs(1432, 'stand'); idle(L_, 1432); L_.body(1432, yaw=0, lean=2)   # v202: squares up to the front pane (y 4.36)
# the punch: right fist chambers at the shoulder, drives into the pane centre at 1460, recoils; left hand guards
L_.handL('R', 1440, (0.10, -0.22, 1.34), (1.0, 0.0, 0.1), (0, 0, 1), pk='out'); L_.grip(1440, 'R', 'fist')
L_.handL('R', 1452, (0.02, -0.24, 1.36), (1.0, 0.0, 0.1), (0, 0, 1), pk='out')
L_.handL('R', 1460, (0.50, -0.06, 1.26), (1.0, 0.0, 0.0), (0, 0, 1), pk='out')
L_.handL('R', 1466, (0.47, -0.07, 1.25), (1.0, 0.0, 0.0), (0, 0, 1), pk='out')
L_.handL('R', 1480, (0.18, -0.24, 1.18), (1.0, 0.0, -0.2), (0, 0, 1), pk='low')
L_.handL('L', 1444, (0.22, 0.20, 1.30), (1.0, 0.0, 0.3), (0, 0, 1), pk='out'); L_.grip(1444, 'L', 'fist')
L_.handL('L', 1470, (0.20, 0.22, 1.24), (1.0, 0.0, 0.2), (0, 0, 1), pk='out')
L_.body(1446, lean=-2, twist=28, yaw=10); L_.fb(1446, 'effort', 4)
L_.body(1458, lean=12, twist=-26, yaw=-8, tilt=-4); L_.fb(1460, 'angry_peak', 3)
L_.body(1475, lean=2, twist=-6, yaw=0); L_.fb(1478, 'eyeswide', 6); idle(L_, 1492); L_.body(1500, lean=6, pitch=10, yaw=0)
L_.blink(1430)
# S7 (1510-1778): faces the case again, the stitch whip lands on his chest, horror
L_.stance(1510, 8.60, 3.62, 0, 90); idle(L_, 1510); L_.body(1510, lean=10, pitch=12); L_.fb(1510, 'eyeswide', 6); L_.fb(1600, 'panic', 10)
L_.body(1700, lean=2, pitch=4, yaw=4); L_.fb(1700, 'horror', 8); L_.body(1740, lean=-3, pitch=-2, yaw=-4); L_.blink(1560, 1690)
# S8 (1779-1980): scoops the shirt (cup grips on its sides), runs out, back lot: drops it in the barrel, lighter, flame burst
L_.stance(1779, 8.60, 3.93, 0, 90); idle(L_, 1779); L_.body(1779, lean=6, pitch=10)
TEE_C = V((8.60, 4.82, 0.998))
for side, sg in (('R', -1), ('L', 1)):
    L_.handL(side, 1800, (0.89, sg * 0.19, 1.03), (1, 0, -0.2), (0, -sg, 0), pk='out'); L_.grip(1800, side, 'cup')
    L_.handL(side, 1812, (0.89, sg * 0.19, 1.03), (1, 0, -0.2), (0, -sg, 0), pk='out')
    L_.handL(side, 1832, (0.32, sg * 0.19, 1.16), (1, 0, 0.1), (0, -sg, 0), pk='low')
    L_.handL(side, 1852, (0.30, sg * 0.19, 1.15), (1, 0, 0.1), (0, -sg, 0), pk='low')
L_.body(1800, lean=32, pitch=14); L_.body(1832, lean=4, pitch=8); L_.body(1846, lean=6, yaw=40); L_.fb(1800, 'panic2', 6); L_.fb(1840, 'horror', 6)
# back lot: out of the door, run to the barrel (13.9,-2.0)
walkto(L_, 1862, 1900, (12.55, -3.65), (13.22, -2.05), 60, kind='stride', sps=2.6)
for side, sg in (('R', -1), ('L', 1)):
    L_.handL(side, 1862, (0.30, sg * 0.19, 1.15), (1, 0, 0.1), (0, -sg, 0), pk='low'); L_.grip(1862, side, 'cup')
    L_.handL(side, 1900, (0.30, sg * 0.19, 1.15), (1, 0, 0.1), (0, -sg, 0), pk='low')
L_.stance(1901, 13.22, -2.05, 0, 0)
for side, sg in (('R', -1), ('L', 1)):
    L_.handL(side, 1910, (0.52, sg * 0.19, 1.08), (1, 0, -0.1), (0, -sg, 0), pk='low'); L_.grip(1912, side, 'cup'); L_.grip(1916, side, 'flat')
L_.handL('L', 1924, (0.06, 0.24, 0.86), (0.05, 0, -1), (0, -1, 0), pk='back'); L_.grip(1924, 'L', 'relaxed')
L_.handL('R', 1922, (0.02, -0.21, 0.93), (0.1, 0, -1), (0, 1, 0), pk='back'); L_.grip(1922, 'R', 'relaxed')
L_.handL('R', 1930, (0.03, -0.21, 0.94), (0.1, 0, -1), (0, 1, 0), pk='back'); L_.grip(1930, 'R', 'fist')
L_.handL('R', 1940, (0.42, -0.10, 1.12), (0.7, 0.4, 0.4), (0, 0.3, -1), pk='low')
L_.handL('R', 1948, (0.46, -0.08, 1.10), (0.7, 0.4, 0.3), (0, 0.3, -1), pk='low'); L_.grip(1950, 'R', 'flat')
L_.handL('R', 1960, (0.10, -0.42, 1.30), (0.3, -0.5, 0.7), (0, 1, 0), pk='out')
L_.body(1901, lean=6, pitch=10); L_.body(1912, lean=12, pitch=16); L_.body(1925, lean=4, pitch=10); L_.body(1955, lean=-10, pitch=-6, yaw=14)
L_.fb(1905, 'determined', 6); L_.fb(1940, 'angry_s', 6); L_.fb(1956, 'flinch', 3); L_.fb(1968, 'relief', 10)
# S9 (1981-2296): time-lapse without him; then calm yard, laugh, points at the barrel, fist pump
L_.stance(1981, *FAR, 0, 0)
L_.stance(2040, 13.05, -3.05, 0, 30); L_.legs(2040, 'stand'); idle(L_, 2040)
L_.body(2040, lean=2, yaw=0); L_.body(2064, lean=2, yaw=40, pitch=4); L_.body(2084, yaw=-40, pitch=2); L_.body(2104, yaw=-8, pitch=10)
L_.fb(2040, 'nervous', 8); L_.fb(2084, 'confused', 8); L_.fb(2110, 'tempted', 8)
L_.body(2129, lean=-12, pitch=-16, yaw=0); L_.fb(2129, 'laugh', 6); L_.fb(2150, 'happy_peak', 8)
for side, sg in (('R', -1), ('L', 1)):
    L_.handL(side, 2132, (0.26, sg * 0.36, 1.02), (0.5, sg * 0.5, 0.2), (0, 0, 1), pk='low'); L_.grip(2132, side, 'flat')
L_.handL('R', 2178, (0.50, -0.06, 1.25), (1, 0.15, 0.05), (0, 0.2, -1), pk='low'); L_.grip(2178, 'R', 'point')
L_.handL('L', 2178, (0.06, 0.24, 0.86), (0.05, 0, -1), (0, -1, 0), pk='back'); L_.grip(2178, 'L', 'relaxed')
L_.body(2178, lean=4, pitch=4, yaw=10); L_.fb(2178, 'grin', 6)
L_.handL('R', 2215, (0.06, -0.24, 0.86), (0.05, 0, -1), (0, 1, 0), pk='back'); L_.grip(2215, 'R', 'relaxed')
L_.handL('L', 2222, (0.16, 0.26, 1.38), (0.1, 0.1, 1), (-1, 0, 0), pk='out'); L_.grip(2222, 'L', 'fist')
L_.handL('L', 2236, (0.18, 0.26, 1.30), (0.1, 0.1, 1), (-1, 0, 0), pk='out'); L_.handL('L', 2246, (0.16, 0.26, 1.40), (0.1, 0.1, 1), (-1, 0, 0), pk='out')
L_.body(2222, lean=-6, pitch=-8, yaw=-8); L_.fb(2222, 'proud_s', 6)
walkto(L_, 2252, 2290, (13.05, -3.05), (13.45, -2.75), 40, sps=1.6)
idle(L_, 2262); L_.body(2262, lean=-4, pitch=-6, yaw=-10); L_.fb(2262, 'proud_s', 8)
# S10 (2297-2677): alarm, laugh freezes, fire bursts, shields his face (no contact)
L_.stance(2297, 13.45, -2.75, 0, 40); idle(L_, 2297); L_.body(2297, lean=-4, pitch=-6)
L_.fb(2297, 'laugh', 6); L_.fb(2318, 'eyeswide', 3); L_.body(2318, lean=2, pitch=0, yaw=70); L_.body(2340, lean=2, yaw=75, pitch=-4)
L_.fb(2350, 'panic', 8); L_.blink(2380)
L_.body(2486, yaw=20, lean=-12, pitch=-6); L_.fb(2488, 'flinch', 3)
L_.handL('L', 2492, (0.36, 0.06, 1.52), (0.2, -0.3, 1), (1, 0, 0), pk='out'); L_.grip(2492, 'L', 'flat')
L_.handL('L', 2540, (0.36, 0.06, 1.50), (0.2, -0.3, 1), (1, 0, 0), pk='out'); idle(L_, 2560)
L_.body(2560, yaw=10, lean=0, pitch=-8); L_.fb(2560, 'horror', 8); L_.body(2640, yaw=60, pitch=-4); L_.fb(2640, 'panic2', 8)
# S11 (2678-2834): runs to the door, inside he waves visitors toward the exit
walkto(L_, 2690, 2728, (13.15, -2.95), (12.45, -3.7), 225, kind='stride', sps=2.6)
wave_run(L_, 2690, 2728)
walkto(L_, 2731, 2758, (11.55, -3.4), (11.05, -1.0), 100, kind='stride', sps=2.6)
walkto(L_, 2759, 2780, (11.05, -1.0), (9.95, -0.85), 175, kind='stride', sps=2.6)
wave_run(L_, 2731, 2780)
L_.stance(2781, 9.95, -0.85, 0, 150); idle(L_, 2781)
L_.handL('R', 2786, (0.42, -0.30, 1.30), (1, -0.4, 0.15), (0, 0.3, -1), pk='out'); L_.grip(2786, 'R', 'point')
L_.handL('R', 2830, (0.42, -0.30, 1.28), (1, -0.4, 0.15), (0, 0.3, -1), pk='out')
L_.fb(2690, 'panic2', 6); L_.fb(2784, 'shout', 6); L_.body(2784, lean=4, yaw=20); L_.body(2820, lean=4, yaw=30)
# S12 (2835-2992): the tower tips past his left side, glass bursts, he staggers to one knee, the stain blooms
L_.stance(2835, 9.40, 0.05, 0, -90); L_.legs(2835, 'stand'); idle(L_, 2835); L_.body(2835, yaw=30, lean=2)
L_.fb(2835, 'panic', 6); L_.body(2860, yaw=-40, pitch=-10, lean=-6); L_.fb(2862, 'flinch', 4)
L_.handL('L', 2868, (0.25, 0.30, 1.45), (0.3, 0.2, 1), (0.6, 0.8, 0), pk='out'); L_.grip(2868, 'L', 'flat')
L_.body(2926, yaw=-30, lean=-14, tilt=12); L_.fb(2926, 'wince', 3)
L_.legs(2930, 'stand'); hunch(L_, 2952); L_.body(2952, lean=34, pitch=18, yaw=0, tilt=4)
L_.handL('L', 2952, (0.30, 0.13, 0.66), (0.5, 0, -0.8), (0, 0, -1), pk='low'); L_.grip(2952, 'L', 'relaxed')
L_.handL('R', 2952, (0.30, -0.13, 0.66), (0.5, 0, -0.8), (0, 0, -1), pk='low'); L_.grip(2952, 'R', 'relaxed')
L_.fb(2952, 'panic2', 8); L_.blink(2970)
# S13-S15: lying on the stretcher under the foil blanket (root rotated after finalize)
L_.stance(2993, 8.86, 1.9, 1.03, 0); L_.legs(2993, 'stand')
L_.body(2993, pitch=-6, yaw=0); L_.fb(2993, 'sad_s', 8); L_.fb(3080, 'sigh', 10); L_.blink(3030, 3120, 3230, 3400, 3500)
for side, sg in (('R', -1), ('L', 1)):
    L_.rest(side, 2993)
# ================= CURATOR (OLDER)
CUR.stance(1, *FAR, 0, 0)
# S14: carries the display board (palms up) to the empty case (10.4, 4.7), slides it in, closes the door
walkto(CUR, 3116, 3196, (9.55, 2.55), (10.40, 3.72), 55, sps=1.5)
CUR.stance(3197, 10.40, 3.72, 0, 90)
for side, sg in (('R', -1), ('L', 1)):
    CUR.handL(side, 3116, (0.36, sg * 0.16, 1.0), (1, 0, 0), (0, 0, 1), pk='low'); CUR.grip(3116, side, 'flat')
    CUR.handL(side, 3196, (0.36, sg * 0.16, 1.0), (1, 0, 0), (0, 0, 1), pk='low')
    CUR.handL(side, 3206, (0.36, sg * 0.16, 1.0), (1, 0, 0), (0, 0, 1), pk='low')
    CUR.handL(side, 3262, (0.70, sg * 0.16, 0.99), (1, 0, 0), (0, 0, 1), pk='low')
    CUR.handL(side, 3276, (0.70, sg * 0.16, 0.985), (1, 0, 0), (0, 0, 1), pk='low')
    CUR.handL(side, 3296, (0.42, sg * 0.18, 0.98), (1, 0, 0), (0, 0, 1), pk='low')
idle(CUR, 3306, 'sides')
CUR.handL('R', 3312, (0.42, -0.30, 1.20), (1, 0.2, 0), (0, 1, 0), pk='out'); CUR.grip(3312, 'R', 'point')
CUR.handL('R', 3334, (0.55, -0.05, 1.22), (1, 0.4, 0), (-0.3, 1, 0), pk='out')
CUR.stance(3350, 9.75, 3.35, 0, 20)
idle(CUR, 3350)
CUR.body(3116, lean=4, pitch=10); CUR.body(3206, lean=8, pitch=14); CUR.body(3262, lean=22, pitch=18); CUR.body(3300, lean=6, pitch=6)
CUR.body(3360, lean=2, pitch=0, yaw=10); CUR.body(3470, lean=2, pitch=2, yaw=30)
CUR.fb(3116, 'calm', 8); CUR.fb(3250, 'cold_smile', 10); CUR.fb(3500, 'knowing', 14); CUR.fb(3540, 'cold_smile', 14); CUR.blink(3150, 3240, 3330, 3420, 3520)
# ================= PARAMEDICS
MED.stance(1, *FAR, 0, 0)
# v202 S13: the paramedic cuts the bloody tee up the front with trauma shears (2998-3036), the tee comes away (3040),
# the white undershirt + gauze pad show the wound; the tee is lifted off and handed out of frame (to +X) 3046-3115
# local hand coords for stance (7.70, 1.30) yaw 90: lx = wy - 1.30, ly = -(wx - 7.70)
MED.stance(2993, 7.70, 1.30, 0, 90); MED.legs(2993, 'stand'); idle(MED, 2993); MED.body(2993, lean=20, pitch=22)
for f_, lx, ly, lz in ((2998, 0.58, -0.27, 1.21), (3006, 0.58, -0.15, 1.22), (3014, 0.58, -0.03, 1.22), (3022, 0.58, 0.09, 1.23), (3030, 0.58, 0.20, 1.23), (3036, 0.57, 0.25, 1.23)):
    MED.handL('R', f_, (lx, ly, lz), (0.0, 1.0, 0.0), (0, 0, 1), pk='out')
MED.grip(2998, 'R', 'fist')
for f_, lx, ly, lz in ((2998, 0.55, -0.18, 1.21), (3014, 0.55, -0.08, 1.25), (3030, 0.54, 0.10, 1.26), (3040, 0.52, 0.12, 1.25)):
    MED.handL('L', f_, (lx, ly, lz), (0.3, 1.0, -0.6), (0, 0, -1), pk='low')
MED.grip(2998, 'L', 'pinch')
MED.handL('R', 3046, (0.56, 0.04, 1.22), (0.6, 0.3, -0.6), (0, 0, -1), pk='out'); MED.grip(3044, 'R', 'pinch')
MED.handL('R', 3062, (0.40, 0.00, 1.42), (0.6, 0.2, 0.3), (0, 0.4, -1), pk='out')
MED.handL('R', 3084, (0.42, -0.48, 1.36), (0.4, -0.6, 0.2), (0, 0.4, -1), pk='out')
MED.handL('R', 3115, (0.43, -0.50, 1.36), (0.4, -0.6, 0.2), (0, 0.4, -1), pk='out')
MED.handL('L', 3060, (0.45, 0.22, 1.16), (0.6, 0.4, -0.6), (0, 0, -1), pk='low'); MED.grip(3060, 'L', 'flat')
MED.handL('L', 3115, (0.45, 0.22, 1.16), (0.6, 0.4, -0.6), (0, 0, -1), pk='low')
MED.body(3036, lean=18, pitch=20, yaw=-6); MED.body(3062, lean=6, pitch=8, yaw=-14); MED.body(3090, lean=4, pitch=4, yaw=-30)
MED.fb(2993, 'focus', 8); MED.fb(3062, 'calm', 8); MED.blink(3040, 3100)
MED.stance(3116, 7.20, 0.95, 0, 70); idle(MED, 3116); MED.body(3116, lean=10, pitch=14)
M2.stance(1, *FAR, 0, 0)
M2.stance(2993, 6.70, 1.62, 0, 10); M2.legs(2993, 'stand'); idle(M2, 2993); M2.body(2993, lean=14, pitch=22, yaw=-10); M2.fb(2993, 'focus', 8)
M2.handL('L', 3000, (0.38, 0.22, 0.95), (0.8, 0, -0.5), (0, 0, -1), pk='low'); M2.grip(3000, 'L', 'flat')
# ================= RUNNING VISITORS (inside, alarm + fire)
for act, (p0, p1, yaw, f0) in ((R1, ((6.5, -1.5), (0.5, -0.2), 168, 2400)), (R2, ((7.5, 1.0), (1.8, 1.8), 175, 2412))):
    act.stance(1, *FAR, 0, 0)
    walkto(act, f0, f0 + 120, p0, p1, yaw, kind='stride', sps=2.4); wave_run(act, f0, f0 + 120); act.fb(f0, 'panic', 6)
    act.stance(f0 + 121, *FAR, 0, 0)
    walkto(act, 2731, 2851, (p0[0] + 2.0, p0[1] - 0.3), (p1[0] + 1.0, p1[1]), yaw, kind='stride', sps=2.4); wave_run(act, 2731, 2851)
    act.stance(2852, *FAR, 0, 0)
for a in ACT.values(): a.finalize()
def hold_jumps(act):
    """stance jumps are CONSTANT on the root; make every pose/IK/face curve hold its value up to the jump too (no flung limbs)"""
    J = sorted(set(f for (f, *_r) in act.ST) | set(f1 + 1 for (_f0, f1, _p0, _p1) in act.WALK))
    J = [f for f in J if f > 1]
    idbs = [act.rig] + [e for s_ in ('R', 'L') for e in act.ikt[s_][:2]]
    if act.bodyob.data.shape_keys: idbs.append(act.bodyob.data.shape_keys)
    for idb in idbs:
        if not idb.animation_data or not idb.animation_data.action: continue
        for fc in iter_fcurves(idb.animation_data.action):
            keys = {int(round(k.co.x)) for k in fc.keyframe_points}
            for f in J:
                if f in keys and (f - 1) not in keys and any(k < f - 1 for k in keys):
                    pk = max(k for k in keys if k < f - 1)
                    v = fc.evaluate(pk); kp = fc.keyframe_points.insert(f - 1, v); kp.interpolation = 'CONSTANT'
                    for k in fc.keyframe_points:
                        if int(round(k.co.x)) == pk: k.interpolation = 'BEZIER' if k.interpolation != 'CONSTANT' else 'CONSTANT'
                elif (f - 1) in keys:
                    for k in fc.keyframe_points:
                        if int(round(k.co.x)) == f - 1: k.interpolation = 'CONSTANT'
# the lying pose: root pitch -90 about Y (head to -X, face up), arms keyed along the body under the blanket
r = GROOT; r.rotation_euler = (0, 0, 0); r.keyframe_insert('rotation_euler', frame=2992)
r.rotation_euler = (0, math.radians(-90), 0); r.keyframe_insert('rotation_euler', frame=2993)
for fc in iter_fcurves(r.animation_data.action):
    if fc.data_path == 'rotation_euler':
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
for side, sg in (('R', -1), ('L', 1)):
    tgt, po, ik, cr = LEAD.ikt[side]
    CH.key_ik(LEAD.ikt, side, 2993, (8.05 + 0.04, 1.9 + sg * 0.21, 1.02), (0, 0, 0), (8.0, 1.9 + sg * 0.9, 1.2), 1.0, rot_infl=0.0)
for a in ACT.values(): hold_jumps(a)
# ---- story visibility
PR.vis(BLK, [(2993, FEND)], FEND)
for o in STR: PR.vis(o, [(2993, FEND)], FEND)
PR.vis(OB['Main_Shirt'], [(1, 3039)], FEND); PR.vis(DECAL, [(1981, 3039)], FEND)   # v202: LEO stitch only from Thursday; worn until the paramedic cuts it away
PR.vis(UNDER, [(2993, FEND)], FEND); PR.vis(PAD, [(3040, FEND)], FEND)
follow_pts(SHEARS, 2996, 3038, lambda f: grasp(SRIG, 'R', f), lambda f: Euler((0, math.radians(-12), math.radians(180))))
PR.vis(SHEARS, [(2996, 3039)], FEND)
# exhibit tee: in the locked case -> Leo's hands (S8) -> dropped in the barrel
te = P['tee_ex']; keyloc(te, 1, TEE_C, Euler((0, 0, math.radians(90)))); keyloc(te, 1806, TEE_C, Euler((0, 0, math.radians(90))))
def tee_hands(f): return (grasp(RIGO, 'R', f) + grasp(RIGO, 'L', f)) / 2 + V((0, 0, 0.01))
def tee_rot(f):
    sc.frame_set(f); vl.update(); y = GROOT.matrix_world.to_euler().z; return Euler((0, 0, y + math.radians(90)))
follow_pts(te, 1808, 1860, tee_hands, tee_rot)
follow_pts(te, 1862, 1914, tee_hands, tee_rot)
keyloc(te, 1922, H['barrel_c'] + V((0, 0, 0.55)), Euler((0.3, 0.2, math.radians(70))))
PR.vis(te, [(1, 1945)], FEND)
# lighter: in his right fist 1930-1950, then falls into the barrel
lt = P['lighter']
follow_pts(lt, 1930, 1950, lambda f: grasp(RIGO, 'R', f), lambda f: Euler((0, 0, tee_rot(f).z)))
keyloc(lt, 1958, H['barrel_c'] + V((0, 0, 0.6)), Euler((1.2, 0, 0)))
PR.vis(lt, [(1930, 1957)], FEND)
lflame = PR.card('LighterFlame', (0, 0, 0), 0.025, 0.05, PR.fire_mat('LFlameM', 3, strength=6), C_FX, OB.get('FilmCam') or GROOT)
follow_pts(lflame, 1938, 1950, lambda f: grasp(RIGO, 'R', f) + V((0, 0, 0.045)))
PR.vis(lflame, [(1938, 1950)], FEND)
# cut tee: drawn out by the paramedic's right hand 3012-3115
tc_ = P['tee_cut']; keyloc(tc_, 3040, V((7.70, 1.90, 1.20))); keyloc(tc_, 3045, V((7.70, 1.90, 1.20)))   # v202: lies open on him, then lifted away
follow_pts(tc_, 3047, 3115, lambda f: grasp(SRIG, 'R', f) + V((0, 0, -0.07)))
PR.vis(tc_, [(3040, 3115)], FEND)
# final tee on the display board, carried by the curator, then left in the empty case
bd = P['board']; tf = P['tee_fin']
def board_pt(f): return (palm_top(ORIG, 'R', f, 0.022) + palm_top(ORIG, 'L', f, 0.022)) / 2
def board_rot(f):
    sc.frame_set(f); vl.update(); return Euler((0, 0, OROOT.matrix_world.to_euler().z))
follow_pts(bd, 3116, 3284, board_pt, board_rot)
fin = H['empty_v']['c'] + V((0, 0, 0.97 + 0.0075))
keyloc(bd, 3290, fin, Euler((0, 0, math.radians(90))))
for f in range(3116, 3291, 2):
    sc.frame_set(f); vl.update()
    keyloc(tf, f, bd.matrix_world.translation + V((0, 0, 0.0075 + 0.028)), Euler((0, 0, bd.matrix_world.to_euler().z)))
keyloc(tf, 3292, fin + V((0, 0, 0.0355)), Euler((0, 0, math.radians(90))))
PR.vis(bd, [(3116, FEND)], FEND); PR.vis(tf, [(3116, FEND)], FEND)
# empty case front pane = door, hinged at its +X edge (x 10.74): open during S13-S14 until 3300, closes 3312-3334
dp = H['empty_v']['panes']['front']; hinge = OB.new('DoorHinge', None); H['C'].objects.link(hinge)
hinge.location = (10.74, 4.36, 0); dp.parent = hinge; dp.location = dp.location - V((10.74, 4.36, 0))
hinge.rotation_euler = (0, 0, math.radians(-105)); hinge.keyframe_insert('rotation_euler', frame=2993); hinge.keyframe_insert('rotation_euler', frame=3312)
hinge.rotation_euler = (0, 0, 0); hinge.keyframe_insert('rotation_euler', frame=1); hinge.keyframe_insert('rotation_euler', frame=2992); hinge.keyframe_insert('rotation_euler', frame=3336)
for fc in iter_fcurves(hinge.animation_data.action):
    for k in fc.keyframe_points:
        if int(k.co.x) in (2992, 2993): k.interpolation = 'CONSTANT'
# ---- the locked case: frosted front pane shatters at 1460 (elbow), label glows word by word 1206-1316
SH1 = PR.shatter(H['lock_v']['panes']['front'], 1460, (0, 0.85, 0.35), C_FX, FEND, n=(10, 10), floor_z=0.972, seed=3, spread=0.75,
                 use_pane_mat=True, hold=4, floor_out=0.0)   # v202: frosted shards, cracked web for 4 frames, some fall out to the floor
for o in H['padlock']: PR.vis(o, [(1, 1459)], FEND)
lm = SM.M['lab_lock'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for f, v in ((1, 1.2), (1206, 1.2), (1214, 4.0), (1240, 2.4), (1262, 4.5), (1290, 2.8), (1300, 5.0), (1330, 2.5)): lm.default_value = v; lm.keyframe_insert('default_value', frame=f)
# day screens: TUESDAY (hall + back lot sign), flips WED -> THU in the time-lapse
ds = H['dayscreen']; dsm = ds.data.materials
ext = SM.plane('LotDaySign', (12.17, -2.75, 2.15), (0.7, 0.39), SM.M['day_tuesday'], H['CL'], rot=(90, 0, 90))
for nm, rng in (('day_tuesday', (1, 2005)), ('day_wednesday', (2006, 2020)), ('day_thursday', (2021, FEND))):
    for base, xo in ((ext, 0.0), (ds, 0.0)):
        o = base.copy(); o.data = base.data.copy(); o.data.materials.clear(); o.data.materials.append(SM.M[nm]); o.name = base.name + '_' + nm
        base.users_collection[0].objects.link(o); o.location = base.location + (V((0.003, 0, 0)) if base is ext else V((0, -0.003, 0)))
        PR.vis(o, [rng], FEND)
dsb = SM.M['day_tuesday'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for f, v in ((1, 2.5), (1341, 2.5), (1346, 0.4), (1352, 4.0), (1358, 0.4), (1364, 4.0), (1372, 2.5)): dsb.default_value = v; dsb.keyframe_insert('default_value', frame=f)
# phone screen wakes on "2041" (f332-360), holo ring spins
pt = H['phone'].material_slots[0].material; Nn = pt.node_tree.nodes; Ll = pt.node_tree.links; Pp = Nn['Principled BSDF']
lw = Nn.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.6
rim = Nn.new('ShaderNodeMath'); rim.operation = 'POWER'; rim.inputs[1].default_value = 3.0; Ll.new(lw.outputs['Facing'], rim.inputs[0])
cm = Nn.new('ShaderNodeMix'); cm.data_type = 'RGBA'; cm.inputs[6].default_value = (0, 0, 0, 1); cm.inputs[7].default_value = (*srgb('#3FE6FF'), 1)
Ll.new(rim.outputs[0], cm.inputs['Factor']); Ll.new(cm.outputs[2], Pp.inputs['Emission Color'])
es = Pp.inputs['Emission Strength']
for f_, v_ in ((1, 0.0), (330, 0.0), (348, 22.0), (403, 22.0), (421, 0.0)): es.default_value = v_; es.keyframe_insert('default_value', frame=f_)
pm = SM.M['phone_screen'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for f, v in ((1, 0.6), (330, 0.6), (346, 6.0), (360, 3.0)): pm.default_value = v; pm.keyframe_insert('default_value', frame=f)
ho = H['holo']; ho.rotation_euler = (math.radians(90), 0, math.radians(90))
for f, s in ((1, 0.7), (330, 0.7), (350, 1.25), (620, 1.25)): ho.scale = (s, s, s); ho.keyframe_insert('scale', frame=f)
ph_ = H['phone']; ph_.rotation_euler.z = math.radians(75); ph_.keyframe_insert('rotation_euler', frame=1); ph_.rotation_euler.z = math.radians(105); ph_.keyframe_insert('rotation_euler', frame=640)
# trophy turntable spin (S3)
for o in [H['trophy']] + [x for x in OB if x.name.startswith('TrophyHandle')]:
    piv = H['trophy_v']['c']
    if o.parent is None:
        o.parent = None
    e = OB.new('Pivot_' + o.name, None); H['C'].objects.link(e); e.location = piv; vl.update()
    mw = o.matrix_world.copy(); o.parent = e; o.matrix_world = mw
    e.rotation_euler = (0, 0, 0); e.keyframe_insert('rotation_euler', frame=640); e.rotation_euler = (0, 0, math.radians(200)); e.keyframe_insert('rotation_euler', frame=830)
# highlight frames (devices): phone, newspaper headline, trophy plaque, the red patch, the label at the end
DEV = []
def dev(name, c, w, h, rot, f0, f1, col='#3FE0FF'):
    o = PR.outline(name, c, w, h, C_FX, rot=rot, col=col); PR.pop(o, f0, f1, FEND); DEV.append(o); return o
PR.vis(H['holo'], [], FEND)
am_ = SM.M['lab_acq'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for f_, v_ in ((1, 0.6), (3451, 0.6), (3469, 6.0), (3540, 3.0)): am_.default_value = v_; am_.keyframe_insert('default_value', frame=f_)
# end label: blank flickers by itself, then EXHIBIT ACQUIRED
lb = H['empty_v']['label']; lacq = lb.copy(); lacq.data = lb.data.copy(); lacq.data.materials.clear(); lacq.data.materials.append(SM.M['lab_acq'])
H['C'].objects.link(lacq); lacq.location = lb.location + V((0, -0.0015, 0)); PR.vis(lacq, [(3451, FEND)], FEND)
bm_ = SM.M['lab_blank'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for f, v in ((1, 1.0), (3362, 1.0), (3372, 6.0), (3378, 0.2), (3390, 5.0), (3396, 0.5), (3420, 7.0), (3428, 0.3), (3440, 8.0), (3450, 2.0)):
    bm_.default_value = v; bm_.keyframe_insert('default_value', frame=f)
# ---- back-lot fire: burst on the drop (1955), dies in the time-lapse (to 2005); re-ignites 2488 and climbs the crates to the window
FIRE = []
cam_ = OB.get('FilmCam')
if cam_ is None:
    camd = bpy.data.cameras.new('FilmCam'); cam_ = OB.new('FilmCam', camd); sc.collection.objects.link(cam_); sc.camera = cam_
bc = H['barrel_c']
rngf = random.Random(9)
# v202: volumetric flames (procedural Principled Volume, packs in the .blend) + rising embers, replacing the flat flame cards
for k in range(6):
    o = PR.vol_fire(f'FireB{k}', bc + V((rngf.uniform(-0.16, 0.16), rngf.uniform(-0.16, 0.16), 0.78)), rngf.uniform(0.24, 0.32), rngf.uniform(0.9, 1.4),
                    PR.vol_fire_mat(f'FireBM{k}', k * 3.1, f0=1900, f1=3000, strength=11.0), C_FX)
    r0, h0 = o.scale.x, o.scale.z
    PR.scale_keys(o, [(f, (r0 * s_, r0 * s_, h0 * s_)) for f, s_ in ((1952, 0.01), (1958, 1.2), (1975, 1.0), (1992, 0.8), (2004, 0.05), (2486, 0.05), (2494, 1.9), (2520, 1.6))])
    PR.vis(o, [(1952, 2005), (2486, 3000)], FEND); FIRE.append(o)
for k in range(6):   # climbing: crates under the window and up the wall
    p = V((12.45 + rngf.uniform(0, 0.25), -1.1 + rngf.uniform(-0.7, 0.7), 0.1 + 0.32 * k))
    o = PR.vol_fire(f'FireW{k}', p, rngf.uniform(0.3, 0.42), rngf.uniform(1.0, 1.5), PR.vol_fire_mat(f'FireWM{k}', 20 + k * 2.3, f0=2500, f1=3000, strength=11.0), C_FX)
    r0, h0 = o.scale.x, o.scale.z
    f0 = 2560 + 14 * k; PR.scale_keys(o, [(f, (r0 * s_, r0 * s_, h0 * s_)) for f, s_ in ((f0, 0.01), (f0 + 16, 1.15), (f0 + 40, 1.0))]); PR.vis(o, [(f0, 3000)], FEND); FIRE.append(o)
EMB = PR.embers('EmberB', bc + V((0, 0, 0.95)), 0.2, [(1954, 2004), (2488, 3000)], C_FX, n=22, seed=11)
EMB += PR.embers('EmberW', V((12.55, -1.1, 0.8)), 0.4, [(2570, 3000)], C_FX, n=16, seed=12, rise=(1.2, 2.4))
SMK = []
for k in range(6):
    o = PR.card(f'SmokeB{k}', bc + V((rngf.uniform(-0.3, 0.3), rngf.uniform(-0.3, 0.3), 1.2 + 0.5 * k)), 1.2, 1.4, PR.smoke_mat(f'SmokeBM{k}', k, f0=1950, f1=3000), C_FX, cam_)
    PR.scale_keys(o, [(1955, 0.3), (2000, 1.0), (2010, 0.2)]); PR.vis(o, [(1955, 2010), (2500, 3000)], FEND)
    PR.scale_keys(o, [(2500, 0.3), (2600, 1.4)]); SMK.append(o)
for k in range(5):   # inside, near the far wall, above head height
    o = PR.card(f'SmokeIn{k}', V((11.2 - 0.5 * k, -1.8 + 0.6 * k, 2.3 + 0.25 * k)), 2.0, 1.6, PR.smoke_mat(f'SmokeInM{k}', 10 + k, col='#9A9EA4', f0=2700, f1=3000, dens=0.6), C_FX, cam_)
    PR.vis(o, [(2731, 2992)], FEND); SMK.append(o)
# fire light (flicker) + inside orange glow
def flick(ld, f0, f1, e0, e1, seed=1):
    rr = random.Random(seed)
    ld.energy = 0; ld.keyframe_insert('energy', frame=f0 - 1)
    for f in range(f0, f1, 3): ld.energy = rr.uniform(e0, e1); ld.keyframe_insert('energy', frame=f)
    ld.energy = 0; ld.keyframe_insert('energy', frame=f1)
fl = bpy.data.lights.new('FireLight', 'POINT'); fl.color = srgb('#FF8A2A'); fl.shadow_soft_size = 0.4
flo = OB.new('FireLight', fl); H['CL'].objects.link(flo); flo.location = bc + V((-0.3, 0, 1.3))
flick(fl, 1952, 2004, 300, 650, 2); flick(fl, 2486, 3000, 300, 620, 3)
gl = bpy.data.lights.new('InGlow', 'AREA'); gl.color = srgb('#FF7A26'); gl.size = 2.0
glo = OB.new('InGlow', gl); H['C'].objects.link(glo); glo.location = (11.6, -1.2, 2.2); glo.rotation_euler = (0, math.radians(-90), 0)
flick(gl, 2700, 2993, 250, 500, 4)
# alarm strobes (inside + exterior bell by the door)
ab = A.place(A.ph('fire_alarm', size=0.22), H['CL'], (12.17, -4.75, 2.5), rot=(90, 0, -90))
sl = bpy.data.lights.new('StrobeExt', 'POINT'); sl.color = (1.0, 0.05, 0.03); so_ = OB.new('StrobeExt', sl); H['CL'].objects.link(so_); so_.location = (12.4, -4.75, 2.5)
for ld in [o.data for o in H['alarms']] + [sl]:
    for k, f in enumerate(range(2309, 2993, 9)):
        ld.energy = 120.0 if k % 2 == 0 else 0.0; ld.keyframe_insert('energy', frame=f)
    ld.energy = 0.0; ld.keyframe_insert('energy', frame=2993)
    for fc in iter_fcurves(ld.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
# visitors evacuate (static extras gone from 2398; the two runners carry the evacuation)
for o in EXTRAS: PR.vis(o, [(1, 2397)], FEND)
# ---- the display tower tips toward +Y past his left side (pivot at the base's +Y edge), shatters on impact (2926)
tw = H['tower']; piv = OB.new('TowerPivot', None); H['C'].objects.link(piv); piv.location = tw['c'] + V((0, 0.27, 0)); vl.update()
for o in tw['parts']:
    mw = o.matrix_world.copy(); o.parent = piv; o.matrix_world = mw
for f, a in ((2847, 0), (2860, -4), (2880, -18), (2900, -45), (2916, -72), (2926, -90)):
    piv.rotation_euler = (math.radians(a), 0, 0); piv.keyframe_insert('rotation_euler', frame=f)
sc.frame_set(2926); vl.update()
TSH = []
for k, g in enumerate(tw['glass']):
    TSH += PR.shatter(g, 2926, (0, 0.6, 1.2), C_FX, FEND, n=(3, 6) if 'Glass' in g.name else (3, 3), floor_z=0.0, seed=20 + k, spread=0.8)
for o in tw['parts']:
    if o not in tw['glass']: PR.vis(o, [(1, 2992)], FEND)
for o in TSH: PR.vis(o, [(2926, 2992)], FEND)
# ---- time-lapse (1992-2040): the sun swings, the sky turns
sun = H['sun']
for f, rz, e in ((1, -60, 4.5), (1992, -60, 4.5), (2010, 10, 4.0), (2026, 80, 4.2), (2040, -60, 4.5)):
    sun.rotation_euler = (math.radians(48), math.radians(12), math.radians(rz)); sun.keyframe_insert('rotation_euler', frame=f)
for f, z in ((1, 0.0), (1992, 0.0), (2040, 6.0)):
    WROT.default_value = (0, 0, z); WROT.keyframe_insert('default_value', frame=f)
# side door wedged open from S8 on (swings out to the lot)
dr = H['door']; dh = OB.new('DoorPivot', None); H['C'].objects.link(dh); dh.location = (12.02, -3.02, 0); vl.update()
for o in [dr, OB['DoorBar'], OB['DoorBarO']]:
    mw = o.matrix_world.copy(); o.parent = dh; o.matrix_world = mw
dh.rotation_euler = (0, 0, 0); dh.keyframe_insert('rotation_euler', frame=1); dh.keyframe_insert('rotation_euler', frame=1778)
dh.rotation_euler = (0, 0, math.radians(-100)); dh.keyframe_insert('rotation_euler', frame=1779)
for fc in iter_fcurves(dh.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
A.place(A.ph('wooden_crate_01', size=0.35), H['CL'], (12.75, -4.2, 0), rot=(0, 0, 15))   # the wedge crate
for o in bpy.data.collections['LIB'].all_objects:
    o.hide_render = True; o.hide_viewport = True; o.location = (0, 0, -200)
print('PERF_DONE')
