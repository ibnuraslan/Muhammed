# exec'd from film.py: the performance. MAIN (walks with planted feet, turns, gestures, presses, globe treadmill),
# the five rigged passengers (step up one slot per second, walk through the arch), faces, blinks, prop/device timing.
V = Vector
P_ = 'mixamorig:'

# ------------------------------------------------------------------ helpers shared by MAIN and the walkers
def key_q(rig, f, bone, e_deg):
    pb = rig.pose.bones[P_ + bone]; pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = Euler([math.radians(a) for a in e_deg], 'XYZ').to_quaternion()
    pb.keyframe_insert('rotation_quaternion', frame=f)

def arm_swing_fn(rig, amp=13.0):
    def fn(f, s):
        key_q(rig, f, 'RightArm', (0, 0, amp * s)); key_q(rig, f, 'LeftArm', (0, 0, -amp * s))
        key_q(rig, f, 'RightForeArm', (0, 0, 14 + 6 * max(0, s))); key_q(rig, f, 'LeftForeArm', (0, 0, 14 + 6 * max(0, -s)))
    return fn

def arms_idle(rig, f):
    key_q(rig, f, 'RightArm', (0, 0, 3)); key_q(rig, f, 'LeftArm', (0, 0, 3))
    key_q(rig, f, 'RightForeArm', (0, 0, 14)); key_q(rig, f, 'LeftForeArm', (0, 0, 14))

def walk_arms(lg, rig, f0, p0, p1, yaw, cadence=1.8, stride=0.56):
    T = 60.0 / cadence
    fe = lg.walk(f0, p0, p1, yaw, stride=stride, cadence=cadence)
    sw = arm_swing_fn(rig)
    for fa in range(f0, fe + 1, 4):
        ph = math.pi * (fa - f0) / T
        amp = max(0.0, min(1.0, (fa - f0) / T, (fe - fa) / T))
        sw(fa, -math.cos(ph) * amp)
    arms_idle(rig, fe + 6)
    return fe

# ================================================================== MAIN timeline (root + legs)
BP = {}                                     # FK body/head poses: frame -> dict
def body(f, lean=0.0, pitch=0.0, yaw=0.0, tilt=0.0, twist=0.0):
    yaw = max(-75, min(75, yaw))
    BP[f] = {'Spine': (lean * 0.4, twist * 0.3, 0), 'Spine1': (lean * 0.4, twist * 0.35, 0), 'Spine2': (lean * 0.2, twist * 0.35, 0),
             'Neck': (pitch * 0.4, yaw * 0.4, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.6, tilt * 0.6)}

# B01-B03: walks toward the lens (+X) along y=0.5, from mid-stride at frame 1, stops at (-2.6, 0.5)
LG.stand(-40, -7.4, 0.5, 0)
fe = walk_arms(LG, RIG, -30, (-7.4, 0.5), (-2.6, 0.5), 0)          # ends ~f262
LG.stand(fe + 4, -2.6, 0.5, 0)
B03_T = MC.turn(LG, fe + 6, -2.6, 0.5, 0, -45, 26)
LG.stand(B03_T + 2, -2.6, 0.5, -45)
# B05: walks to the line for the side view (B06): (-2.6, 0.5) -> (-3.0, 3.45), faces +Y, then turns to face -Y (the lens)
fe2 = MC.turn(LG, 528, -2.6, 0.5, -45, 98, 30)
fe2 = walk_arms(LG, RIG, 562, (-2.6, 0.5), (-3.0, 3.45), 98)
fe2 = MC.turn(LG, fe2 + 6, -3.0, 3.45, 98, 10, 26)
fe2 = MC.turn(LG, fe2 + 2, -3.0, 3.45, 10, -80, 26)
LG.stand(fe2 + 2, -3.0, 3.45, -80)
LG.stand(840, -3.0, 3.45, -80)
# B08: on top of the globe (giant-scale presenter), facing along the ribbon
LG.z = GLOBE_C.z + GLOBE_R - 0.015
LG.stand(944, GLOBE_C.x, GLOBE_C.y, 0)
LG.stand(1069, GLOBE_C.x, GLOBE_C.y, 0)
LG.z = 0.0
# B09-B11: at the button (pedestal at BTN), facing +X ; B10 steps aside and turns toward the arch
LG.stand(1070, BTN.x - 0.5, BTN.y + 0.12, 0)
LG.stand(1176, BTN.x - 0.5, BTN.y + 0.12, 0)
MC.turn(LG, 1180, BTN.x - 0.5, BTN.y + 0.12, 0, -40, 26)
LG.stand(1452, BTN.x - 0.5, BTN.y + 0.12, -40)
# B12-B13: turns to the counter tower (behind his right)
MC.turn(LG, 1456, BTN.x - 0.5, BTN.y + 0.12, -40, -85, 24)
MC.turn(LG, 1482, BTN.x - 0.5, BTN.y + 0.12, -85, -128, 24)
LG.stand(1760, BTN.x - 0.5, BTN.y + 0.12, -128)
# B14-B18: walks along the aisle past the six stands (y=3.2, westward), stops at stand 6, turns to the lens (-Y)
MC.turn(LG, 1762, BTN.x - 0.5, BTN.y + 0.12, -128, 150, 26)
fe3 = walk_arms(LG, RIG, 1790, (BTN.x - 0.5, BTN.y + 0.12), (-2.7, 3.2), 150 if False else math.degrees(math.atan2(3.2 - (BTN.y + 0.12), -2.7 - (BTN.x - 0.5))))
y3 = math.degrees(math.atan2(3.2 - (BTN.y + 0.12), -2.7 - (BTN.x - 0.5)))
fe3 = MC.turn(LG, fe3 + 2, -2.7, 3.2, y3, 180, 22)
fe3 = walk_arms(LG, RIG, fe3 + 2, (-2.7, 3.2), (-9.0, 3.2), 180, cadence=1.9)
fe3 = MC.turn(LG, max(fe3 + 4, 2300), -9.0, 3.2, 180, -90, 28)
LG.stand(2429, -9.0, 3.2, -90)
B18_TURN = fe3
# B19-B20: concourse, at button 2 (faces -Y)
LG.stand(2430, BTN2.x, BTN2.y - 0.5, 90)
LG.stand(2724, BTN2.x, BTN2.y - 0.5, 90)
# B22-B23: the very last person in the line (behind the green-shirt passenger), facing -Y (toward the arch)
LG.stand(2857, -6.0, TAIL_Y - 0.4, -90)
LG.stand(3164, -6.0, TAIL_Y - 0.4, -90)
# B24-B28: walking on the turning globe (treadmill), facing +X on the top
LG.z = GLOBE_C.z + GLOBE_R - 0.015
LG.stand(3165, GLOBE_C.x, GLOBE_C.y, 0)
GROUND_V = MC.treadmill(LG, 3180, 3930, GLOBE_C.x, GLOBE_C.y, 0)
LG.stand(3948, GLOBE_C.x, GLOBE_C.y, 0)
LG.z = 0.0
# B29-B31: back at the checkpoint, airside, watching the arch exit; small step toward the lens at the end
LG.stand(3949, -1.55, -1.45, 15)
LG.stand(4146, -1.55, -1.45, 15)
MC.turn(LG, 4150, -1.55, -1.45, 15, 30, 20)
LG.stand(FEND, -1.55, -1.45, 30)

# globe rotation matching the treadmill speed (top surface moves -X under his feet): parent empty at the globe centre
GSPIN = OB.new('GlobeSpin', None); bpy.data.collections['GLOBE'].objects.link(GSPIN); GSPIN.location = GLOBE_C; vl.update()
for o in [OB[sc['EARTH']], OB['QueueRibbon'], OB['TrailWalk0']]:
    mw = o.matrix_world.copy(); o.parent = GSPIN; o.matrix_parent_inverse = GSPIN.matrix_world.inverted()
w_rad_per_frame = (GROUND_V / 60.0) / GLOBE_R
GSPIN.rotation_euler = (0, 0, 0); GSPIN.keyframe_insert('rotation_euler', frame=1)
GSPIN.keyframe_insert('rotation_euler', frame=3180)
GSPIN.rotation_euler = (0, -w_rad_per_frame * (3930 - 3180), 0); GSPIN.keyframe_insert('rotation_euler', frame=3930)
# slow drift in B08 (globe turns gently while he stands; feet stay on the top: he is planted, the ribbon grows)
set_interp(GSPIN, 'LINEAR')
# footprint trail = a great circle in the globe frame starting under him and growing at the ground speed
tw = OB['TrailWalk0']; twc = tw.data
sp = twc.splines[0]; n = len(sp.points)
for i in range(n):
    a = 2 * math.pi * i / (n - 1)
    sp.points[i].co = (GLOBE_R * 1.004 * math.sin(a), 0, GLOBE_R * 1.004 * math.cos(a), 1)   # starts at the top, runs +X
tw.matrix_parent_inverse = GSPIN.matrix_world.inverted() if False else tw.matrix_parent_inverse
twc.bevel_depth = 0.035
twc.animation_data_clear()
twc.bevel_factor_end = 0.0; twc.keyframe_insert('bevel_factor_end', frame=3180)
twc.bevel_factor_end = (w_rad_per_frame * (3930 - 3180)) / (2 * math.pi); twc.keyframe_insert('bevel_factor_end', frame=3930)
for fc in iter_fcurves(twc.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'

MC.fix_interp([ROOT, LG.T['L']['tgt'], LG.T['R']['tgt'], LG.T['L']['pole'], LG.T['R']['pole']])
def main_at(f):
    loc = [None] * 3; rot = 0.0
    for fc in iter_fcurves(ROOT.animation_data.action):
        if fc.data_path == 'location': loc[fc.array_index] = fc.evaluate(f)
        if fc.data_path == 'rotation_euler' and fc.array_index == 2: rot = fc.evaluate(f)
    return V(loc), math.degrees(rot)
def W(f, fwd, left, up):
    p, yaw = main_at(f); return p + Matrix.Rotation(math.radians(yaw), 3, 'Z') @ V((fwd, left, up))
def WD(f, d):
    return Matrix.Rotation(math.radians(main_at(f)[1]), 3, 'Z') @ V(d)
def look_at(f, tgt, lean=0.0, tilt=0.0, extra_pitch=0.0):
    p, yaw = main_at(f); eye = p + V((0, 0, 1.62)); d = V(tgt) - eye
    yr = math.degrees(math.atan2(d.y, d.x)) - yaw; yr = (yr + 180) % 360 - 180
    pr = -math.degrees(math.atan2(d.z, V((d.x, d.y)).length)) + extra_pitch
    tw_ = max(-35, min(35, yr * 0.35)) if abs(yr) > 30 else 0.0
    body(f, lean, max(-35, min(30, pr)), yr - tw_ * 0.6, tilt, tw_)

# ------------------------------------------------------------------ MAIN hands (IK) ; C32 conventions: palm = the direction the palm faces
def handM(side, fingers, palm):
    Y = V(fingers).normalized(); pn = V(palm); pn = (pn - pn.dot(Y) * Y).normalized()
    Z = -pn if side == 'R' else pn
    X = Y.cross(Z); return Matrix((X, Y, Z)).transposed()
def wrist_for(palm_c, M, side):
    pn = -M.col[2] if side == 'R' else M.col[2]
    return V(palm_c) - M.col[1] * 0.085 - pn * 0.028
def pole_at(side, f, kind='low'):
    sg = -1 if side == 'R' else 1
    return {'low': W(f, -0.35, sg * 0.75, 0.85), 'out': W(f, 0.1, sg * 1.0, 1.2), 'front': W(f, 0.6, sg * 0.6, 1.0)}[kind]
def hand(side, f, palm_c, fingers, palm, infl=1.0, pk='low'):
    M = handM(side, fingers, palm); CH.key_ik(IKT, side, f, wrist_for(palm_c, M, side), [math.degrees(a) for a in M.to_euler('XYZ')], pole_at(side, f, pk), infl)
def rest(side, f):
    tgt, po, ik, cr = IKT[side]; ik.influence = 0; cr.influence = 0
    ik.keyframe_insert('influence', frame=f); cr.keyframe_insert('influence', frame=f)
for s_ in 'RL': rest(s_, 1)
arms_idle(RIG, -40)

FACE = []
def fb(f, name, ramp=8): FACE.append((f, name, ramp))
CH.EXPR.update({
    'grin': {'happy': 0.9, 'smile': 0.35, 'brows_up': 0.35},
    'wow': {'surprised': 1.2, 'eyes_wide': 0.7, 'brows_up': 0.6, 'vis_O': 0.35},
    'puff': {'sad': 0.25, 'vis_M': 0.8, 'brows_sad': 0.45, 'brows_up': 0.2},
    'shake': {'sad': 0.45, 'brows_sad': 0.6, 'frown': 0.3},
    'talk_A': {'vis_A': 0.45, 'brows_up': 0.35, 'happy': 0.35}, 'talk_E': {'vis_E': 0.4, 'happy': 0.3, 'brows_up': 0.2},
    'talk_O': {'vis_O': 0.45, 'brows_up': 0.5},
    'smile_s': {'happy': 0.75, 'smile': 0.25, 'brows_up': 0.25},
    'eyeswide': {'eyes_wide': 0.8, 'brows_up': 0.5}, 'sigh': {'sad': 0.5, 'brows_sad': 0.6, 'vis_O': 0.3},
    'tired': {'sad': 0.35, 'brows_sad': 0.4, 'frown': 0.3},
})

# B01 hook: walking, eyes to the lens, talking (presenter), glance up-right at the tower in B02
for f in range(1, 216, 30): look_at(f, W(f, 3.0, -0.2 + 0.2 * math.sin(f / 30), 1.55))
fb(1, 'talk_A', 6); fb(26, 'talk_E', 6); fb(52, 'talk_O', 6); fb(78, 'talk_A', 6); fb(104, 'grin', 8)
look_at(126, TOWER + V((0, 0, 4.1))); look_at(170, TOWER + V((0, 0, 4.1))); fb(124, 'aha', 6); fb(170, 'talk_E', 8)
look_at(200, W(200, 3.0, 0, 1.6))
# B03: stops, points at the arch with the right hand (open space in front of him, no contact)
ARCH_TOP = V((0, 0, 2.3))
look_at(262, W(262, 3, 0, 1.6)); look_at(300, ARCH_TOP); look_at(326, ARCH_TOP); look_at(346, W(346, 2.5, -1.2, 1.6))
for f in (296, 312, 344, 358):
    d = (ARCH_TOP - W(f, 0, 0, 1.45)).normalized()
    hand('L', f, W(f, 0, 0.18, 1.42) + d * 0.52, d, V((0, 0, -1)), 1.0 if f < 358 else 0.0, 'out')
rest('L', 368); CH.grip(RIG, 296, 'L', 'point'); CH.grip(RIG, 358, 'L', 'point'); CH.grip(RIG, 372, 'L', 'relaxed')
fb(266, 'talk_A', 6); fb(300, 'focus', 8); fb(336, 'talk_O', 6)
# B04-B05: turns his head to the queue behind (follows the whip), then walks to the line
look_at(372, V((0, 6, 1.6))); look_at(420, V((4, 7, 1.4))); look_at(470, V((-3, 9, 1.4))); fb(372, 'wow', 6); fb(440, 'awe_smile', 10)
look_at(520, V((-3, 6, 1.4)))
for f in range(545, 650, 30): look_at(f, W(f, 3, 0, 1.4))
# B06: side view, "extremely close together": palms come close in front of his chest (hands apart, never touching)
look_at(700, W(700, 3, 0, 1.6)); look_at(740, V((-1.5, 4.8, 1.5))); look_at(800, W(800, 3, 0, 1.6))
for f, gap in ((700, 0.36), (726, 0.32), (760, 0.19), (800, 0.18), (826, 0.32)):
    infl = 1.0 if f < 826 else 0.0
    hand('L', f, W(f, 0.34, gap / 2, 1.22), WD(f, (0.4, 0, 0.9)), WD(f, (0, -1, 0)), infl, 'low')
    hand('R', f, W(f, 0.34, -gap / 2, 1.22), WD(f, (0.4, 0, 0.9)), WD(f, (0, 1, 0)), infl, 'low')
rest('L', 834); rest('R', 834)
for s_ in 'LR':
    CH.grip(RIG, 700, s_, 'flat'); CH.grip(RIG, 826, s_, 'flat'); CH.grip(RIG, 836, s_, 'relaxed')
fb(700, 'talk_E', 6); fb(740, 'squint', 8); fb(790, 'talk_A', 6); fb(830, 'knowing', 8)
# B08: on the globe: looks along the ribbon, then to the lens
look_at(946, GLOBE_C + V((0, 8, GLOBE_R + 1))); look_at(990, GLOBE_C + V((8, -6, GLOBE_R + 2))); look_at(1040, GLOBE_C + V((-6, -9, GLOBE_R + 3)))
fb(946, 'awe', 8); fb(1000, 'wow', 8); fb(1040, 'awe_smile', 10)
# B09: the button press (right hand, flat palm on the green button; camera on his right side)
look_at(1072, BTN + V((0, 0, 0.05)), lean=8); look_at(1150, V((0, 0, 1.8)))
top = BTN + V((0, 0, 0.035))
hand('R', 1095, W(1095, 0.22, -0.14, 1.22), WD(1095, (1, 0.15, -0.35)), V((0, 0, -1)), 0.0)
hand('R', 1100, W(1100, 0.22, -0.14, 1.22), WD(1100, (1, 0.15, -0.35)), V((0, 0, -1)), 1.0)
hand('R', 1118, top + V((0, 0, 0.11)), WD(1118, (1, 0.12, -0.25)), V((0, 0, -1)), 1.0)
hand('R', 1128, top + V((0, 0, 0.022)), WD(1128, (1, 0.12, -0.25)), V((0, 0, -1)), 1.0)
hand('R', 1138, top + V((0, 0, 0.008)), WD(1138, (1, 0.12, -0.25)), V((0, 0, -1)), 1.0)
hand('R', 1150, top + V((0, 0, 0.12)), WD(1150, (1, 0.12, -0.25)), V((0, 0, -1)), 1.0)
hand('R', 1158, top + V((0, 0, 0.26)) + WD(1158, (-0.22, -0.06, 0)), WD(1158, (1, 0.1, -0.3)), V((0, 0, -1)), 1.0)
hand('R', 1172, W(1172, 0.12, -0.24, 1.0), WD(1172, (1, 0.1, -0.5)), V((0, 0, -1)), 0.0)
CH.grip(RIG, 1100, 'R', 'flat'); CH.grip(RIG, 1164, 'R', 'flat'); CH.grip(RIG, 1176, 'R', 'relaxed')
body(1110, 14, 22, 0); body(1140, 16, 24, 0)
press(GBTN, 1132); flaps(1138, True)
fb(1072, 'determined', 8); fb(1132, 'focus', 4); fb(1150, 'grin', 8)
# B10-B11: watches the passengers go through (head follows each one)
for k in range(5):
    look_at(1190 + 60 * k, V((0, 1.0, 1.4))); look_at(1225 + 60 * k, V((0, -1.5, 1.4)))
fb(1190, 'halfsmile', 8); fb(1300, 'talk_A', 6); fb(1340, 'talk_E', 6); fb(1400, 'knowing', 8)
# B12-B13: looks up at the tower as it spins; slow head shake as it lands on 160+ YEARS; shoulders drop
TW_TOP = TOWER + V((0, 0, 4.1))
for f in (1500, 1560, 1620): look_at(f, TW_TOP)
fb(1500, 'eyeswide', 6); fb(1560, 'wow', 8)
for k, f in enumerate(range(1650, 1730, 16)):
    look_at(f, TW_TOP + V((0, (0.9 if k % 2 else -0.9), -1.2)), lean=4, extra_pitch=10)
look_at(1740, W(1740, 3, 0, 1.4), lean=6, extra_pitch=6)
fb(1650, 'shake', 10); fb(1720, 'sigh', 8)
# palms-up shrug (both hands out in front, apart)
for f, up in ((1700, 0.0), (1712, 1.0), (1740, 1.0), (1756, 0.0)):
    infl = up
    hand('L', f, W(f, 0.30, 0.34, 1.02 + 0.06 * up), WD(f, (0.7, 0.4, 0)), V((0, 0, 1)), infl, 'low')
    hand('R', f, W(f, 0.30, -0.34, 1.02 + 0.06 * up), WD(f, (0.7, -0.4, 0)), V((0, 0, 1)), infl, 'low')
for s_ in 'LR': CH.grip(RIG, 1712, s_, 'flat'); CH.grip(RIG, 1756, s_, 'relaxed')
# B14-B18: walking past the stands, glancing at each as it rises; at the end turns to the lens, open palm toward the row
for g, f_up in enumerate(STAND_UP):
    look_at(f_up + 6, V((STAND_X[g], 3.85, 1.9)))
    look_at(f_up + 40, W(f_up + 40, 3, -1.5, 1.6))
fb(1800, 'talk_A', 6); fb(1840, 'halfsmile', 8); fb(1930, 'talk_O', 6); fb(1990, 'warm', 8); fb(2060, 'talk_E', 6)
fb(2120, 'eyeswide', 6); fb(2200, 'talk_A', 6); fb(2260, 'wow', 8)
look_at(2330, W(2330, 3, 0, 1.6)); look_at(2380, V((-4, 3.85, 1.9))); look_at(2420, W(2420, 3, 0, 1.6))
for f, up in ((2336, 0.0), (2350, 1.0), (2410, 1.0), (2426, 0.0)):
    hand('L', f, W(f, 0.42, 0.36, 1.30), WD(f, (0.7, 0.6, 0.15)), V((0, 0, 1)), up, 'out')
CH.grip(RIG, 2350, 'L', 'flat'); CH.grip(RIG, 2426, 'L', 'relaxed')
fb(2340, 'talk_E', 6); fb(2380, 'knowing', 8)
# B19: concourse button (same staging as B09, facing -Y: the button is straight ahead)
rest('L', 2430); rest('R', 2430)
look_at(2432, BTN2, lean=8); look_at(2500, V((CX - 2, -40, 1.5)))
top2 = BTN2 + V((0, 0, 0.035))
hand('R', 2438, W(2438, 0.22, -0.14, 1.22), WD(2438, (1, 0.15, -0.35)), V((0, 0, -1)), 0.0)
hand('R', 2442, W(2442, 0.22, -0.14, 1.22), WD(2442, (1, 0.15, -0.35)), V((0, 0, -1)), 1.0)
hand('R', 2452, top2 + V((0, 0, 0.08)), WD(2452, (1, 0.12, -0.25)), V((0, 0, -1)), 1.0)
hand('R', 2460, top2 + V((0, 0, -0.006)), WD(2460, (1, 0.12, -0.25)), V((0, 0, -1)), 1.0)
hand('R', 2470, top2 + V((0, 0, 0.12)), WD(2470, (1, 0.12, -0.25)), V((0, 0, -1)), 1.0)
hand('R', 2478, top2 + V((0, 0, 0.26)) + WD(2478, (-0.22, -0.06, 0)), WD(2478, (1, 0.1, -0.3)), V((0, 0, -1)), 1.0)
hand('R', 2492, W(2492, 0.12, -0.24, 1.0), WD(2492, (1, 0.1, -0.5)), V((0, 0, -1)), 0.0)
CH.grip(RIG, 2442, 'R', 'flat'); CH.grip(RIG, 2484, 'R', 'flat'); CH.grip(RIG, 2496, 'R', 'relaxed')
press(GBTN2, 2458)
fb(2432, 'determined', 6); fb(2462, 'grin', 8); fb(2520, 'wow', 8)
for f in range(2540, 2725, 45): look_at(f, V((CX - 3, -30 - (f - 2540) * 0.4, 1.4)))
fb(2600, 'talk_A', 6); fb(2650, 'halfsmile', 8)
# B22-B23: at the tail: shifts weight, looks up at the wait board, puffs his cheeks, shoulders drop
look_at(2860, V((-6, TAIL_Y - 4, 1.6))); look_at(2930, V((-7.35, TAIL_Y - 1.0, 2.1)))
look_at(3040, V((-7.35, TAIL_Y - 1.0, 2.2))); look_at(3100, W(3100, 3, -1.2, 1.5), lean=8, extra_pitch=6)
fb(2860, 'tired', 10); fb(2940, 'eyeswide', 6); fb(3036, 'wow', 6); fb(3080, 'puff', 10); fb(3140, 'sigh', 10)
# B24-B28: walking on the globe, looking around (vehicles pass), to the lens
for f, tgt in ((3190, GLOBE_C + V((8, -6, GLOBE_R + 1))), (3330, GLOBE_C + V((4, 10, GLOBE_R))), (3480, GLOBE_C + V((6, -8, GLOBE_R - 2))),
               (3640, GLOBE_C + V((2, 9, GLOBE_R + 3))), (3800, GLOBE_C + V((10, -4, GLOBE_R + 1))), (3900, GLOBE_C + V((9, 6, GLOBE_R + 1.5)))):
    look_at(f, tgt)
fb(3190, 'talk_A', 6); fb(3260, 'halfsmile', 8); fb(3340, 'talk_E', 6); fb(3420, 'grin', 8); fb(3500, 'talk_O', 6)
fb(3580, 'wow', 8); fb(3660, 'talk_A', 6); fb(3740, 'awe_smile', 8); fb(3820, 'talk_E', 6); fb(3880, 'grin', 8)
# B29-B31: watches the last passenger come through, points at the arch as it turns green, small smile, then to the lens
look_at(3952, V((0, 2.5, 1.5))); look_at(4060, V((0, 0.8, 1.5))); look_at(4110, V((0, -0.6, 1.6)))
for f in (4186, 4200, 4236, 4250):
    d = (ARCH_TOP + V((0, -0.3, -0.4)) - W(f, 0, 0, 1.45)).normalized()
    hand('R', f, W(f, 0, -0.18, 1.42) + d * 0.52, d, V((0, 0, -1)), 1.0 if f < 4250 else 0.0, 'out')
rest('R', 4258); CH.grip(RIG, 4186, 'R', 'point'); CH.grip(RIG, 4250, 'R', 'point'); CH.grip(RIG, 4262, 'R', 'relaxed')
look_at(4200, ARCH_TOP); look_at(4250, W(4250, 3, -0.8, 1.6)); look_at(FEND, W(FEND, 3, -0.8, 1.6))
fb(3952, 'focus', 8); fb(4050, 'hopeful', 10); fb(4190, 'aha', 6); fb(4214, 'smile_s', 10); fb(4250, 'grin', 10)

# IK/hand-rotation influence: hold across long gaps (no slow drift toward a pose keyed for a later beat), ease in over 12 frames
def hold_ik_gaps(rig, gap=24, ease=12):
    ad = rig.animation_data
    for fc in iter_fcurves(ad.action):
        if 'constraints' not in fc.data_path or not fc.data_path.endswith('influence'): continue
        pts = sorted([(k.co.x, k.co.y) for k in fc.keyframe_points])
        adds = []
        for (f0, v0), (f1, v1) in zip(pts, pts[1:]):
            if f1 - f0 > gap and abs(v1 - v0) > 1e-4: adds.append((f1 - ease, v0))
        for f, v in adds: fc.keyframe_points.insert(f, v)
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        fc.update()
hold_ik_gaps(RIG)
# key the FK body poses + breathing between them
fr = sorted(BP)
for f in fr: CH.key_pose(RIG, f, BP[f])
rngi = random.Random(3)
for f in range(1, FEND, 20):
    prev = [g for g in fr if g <= f]; nxt = [g for g in fr if g > f]
    if not prev or (nxt and nxt[0] - f < 12) or f - prev[-1] < 12: continue
    br = 1.0 * math.sin(f / 40 * math.pi)
    pz = {k: (v[0] + (br if k in ('Spine1', 'Spine2') else 0) + rngi.uniform(-0.5, 0.5), v[1] + rngi.uniform(-1.0, 1.0), v[2]) for k, v in BP[prev[-1]].items()}
    CH.key_pose(RIG, f, pz)
CH.face_beats(BODY, FACE, FEND)
CH.blinks(BODY, sorted(set([70, 240, 420, 610, 760, 900, 1010, 1180, 1330, 1480, 1600, 1790, 1960, 2140, 2290, 2445, 2600,
                            2760, 2880, 3010, 3200, 3360, 3520, 3690, 3850, 3990, 4100, 4240])))

# ================================================================== the five passengers
SLOT_Y = [1.35 + 0.5 * k for k in range(5)]
DEP = [1185 + 60 * k for k in range(5)]
CROSS = {}
for k, wk in enumerate(WALK):
    lg, rig = wk['lg'], wk['rig']
    arms_idle(rig, 1)
    slot = k
    lg.stand(1, 0.0, SLOT_Y[slot], -90)
    for j in range(k):                       # step up one slot after each departure ahead of them
        f0 = DEP[j] + 16
        lg.stand(f0 - 1, 0.0, SLOT_Y[slot], -90)
        fe = walk_arms(lg, rig, f0, (0.0, SLOT_Y[slot]), (0.0, SLOT_Y[slot - 1]), -90, cadence=2.0, stride=0.5)
        slot -= 1
        lg.stand(fe + 2, 0.0, SLOT_Y[slot], -90)
    lg.stand(DEP[k] - 1, 0.0, SLOT_Y[0], -90)
    fe = walk_arms(lg, rig, DEP[k], (0.0, SLOT_Y[0]), (0.0, -5.6), -90, cadence=1.85)
    CROSS[k] = DEP[k] + round((fe - DEP[k]) * SLOT_Y[0] / (SLOT_Y[0] + 5.6))
    arch_flash(CROSS[k])
    lg.stand(fe + 3, 0.0, -5.6, -90)
    wk['hide1'] = fe + 3
# concourse (B19-B20): gate 0 (y=4.0): G, S, O ; gate 1 (y=1.6): B, R. Passage along -X; queue on +X side, facing -X (yaw 180)
GATES_XY = sc['GATES']
conc = {0: (0, 0), 1: (0, 1), 2: (0, 2), 3: (1, 0), 4: (1, 1)}       # walker -> (gate, slot)
GDEP = {0: [2590, 2650, 2710], 1: [2620, 2680]}
for k, wk in enumerate(WALK):
    lg, rig = wk['lg'], wk['rig']; gate, slot = conc[k]; gx, gy = GATES_XY[gate]
    sx = lambda s: gx + 1.2 + 0.5 * s
    lg.stand(2420, sx(slot), gy, 180)
    deps = GDEP[gate]
    for j in range(slot):
        f0 = deps[j] + 16; lg.stand(f0 - 1, sx(slot), gy, 180)
        fe = walk_arms(lg, rig, f0, (sx(slot), gy), (sx(slot - 1), gy), 180, cadence=2.0, stride=0.5)
        slot -= 1; lg.stand(fe + 2, sx(slot), gy, 180)
    dk = deps[conc[k][1]]
    lg.stand(dk - 1, sx(0), gy, 180)
    fe = walk_arms(lg, rig, dk, (sx(0), gy), (gx - 5.0, gy), 180, cadence=1.85)
    lg.stand(fe + 3, gx - 5.0, gy, 180)
    wk['hide2'] = fe + 3
# the green-shirt passenger: the tail (B22-B23), then the last one to reach security (B29-B30)
G = WALK[0]; lgG, rigG = G['lg'], G['rig']
lgG.stand(2850, -6.0, TAIL_Y - 0.9, -90); lgG.stand(3164, -6.0, TAIL_Y - 0.9, -90)
lgG.stand(3949, 0.0, 3.1, -90)
fe = walk_arms(lgG, rigG, 4000, (0.0, 3.1), (0.0, -1.6), -90, cadence=1.8)
lgG.stand(fe + 3, 0.0, -1.6, -90); lgG.stand(FEND, 0.0, -1.6, -90)
G_CROSS = 4000 + round((fe - 4000) * 3.1 / 4.7)
arch_flash(G_CROSS, 60)
flaps(4030, True) if False else None
# flaps: open at B09 (1138), closed again during B12 off-screen? keep them open through B11, close at 1460, reopen at 4030
# flaps stay open from B09 to the end (the gate never stops)
for k, wk in enumerate(WALK):
    rng = [(1, wk['hide1']), (2420, wk['hide2'])]
    if k == 0: rng += [(2850, 3164), (3949, FEND)]
    walker_hide(wk, rng)
    lg = wk['lg']
    MC.fix_interp([wk['root'], lg.T['L']['tgt'], lg.T['R']['tgt'], lg.T['L']['pole'], lg.T['R']['pole']], jump=0.9)
    # heads: small idle looks + a glance at the arch light when it flashes; faces: neutral with blinks
    rr = random.Random(10 + k)
    for f in range(1, FEND, 90):
        e = (rr.uniform(-4, 6), rr.uniform(-18, 18), 0)
        key_q(wk['rig'], f, 'Neck', (e[0] * 0.4, e[1] * 0.4, 0)); key_q(wk['rig'], f, 'Head', (e[0] * 0.6, e[1] * 0.6, 0))
    kb = wk['body'].data.shape_keys.key_blocks if wk['body'].data.shape_keys else {}
    if 'blink_L' in kb:
        for f in range(40 + 37 * k, FEND, 190):
            for kk in ('blink_L', 'blink_R'):
                for ff, v in ((f - 1, 0.0), (f + 3, 1.0), (f + 5, 1.0), (f + 10, 0.0)):
                    kb[kk].value = v; kb[kk].keyframe_insert('value', frame=ff)
sc['STEPS_MAIN'] = sorted(LG.contacts)
for wk in WALK: sc['STEPS_' + wk['tag']] = sorted(wk['lg'].contacts)
sc['CROSS'] = [CROSS[k] for k in range(5)]; sc['G_CROSS'] = G_CROSS
print('ACTING OK', 'cross', CROSS, 'G', G_CROSS, 'groundv', GROUND_V)
