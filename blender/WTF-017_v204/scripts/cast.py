# exec'd after story.py. MAIN = the lead archaeologist. He stands at one spot behind the jar (no walking, no kneeling, no squat):
# brushes the jar shoulder (S1, loop S11), reacts as the soil drops (S2), points at the wine/oil stains in the broken sister jar
# (S3, left index), pushes the lid off with a FLAT left palm (S4, no grip), peers in (S4), points at the fire evidence (S5),
# points the brush at the ash (S6). Hidden f1216-2106 (past + section beats). Brush = Child Of the right hand (pencil grip).
C_CH = coll('CHAR')
P_ = 'mixamorig:'
GROOT, RIGO, BODY = CH.append_grafter(RIG, C_CH)
MPOS = V((0.707, 0.707, 0.0)); MYAW = math.degrees(math.atan2(-MPOS.y, -MPOS.x))     # faces the jar (and the camera side, 3/4)
GROOT.location = MPOS; GROOT.rotation_euler = (0, 0, math.radians(MYAW)); vl.update()
FW = V((math.cos(math.radians(MYAW)), math.sin(math.radians(MYAW)), 0)); LF = V((-FW.y, FW.x, 0)); UP = V((0, 0, 1))
def Wp(f_, l_, u_): return MPOS + FW * f_ + LF * l_ + UP * u_
IKT = CH.add_ik(RIGO, C_CH)
def bw(name): return RIGO.matrix_world @ RIGO.pose.bones[P_ + name].head
SH_R, SH_L = bw('RightArm'), bw('LeftArm')
print('MAIN at', tuple(MPOS), 'yaw', round(MYAW, 1), 'shoulders', tuple(round(v, 2) for v in SH_R), tuple(round(v, 2) for v in SH_L))
POLE_R = Wp(-0.25, -0.75, 0.70); POLE_L = Wp(-0.25, 0.75, 0.70)
R_IDLE = Wp(0.10, -0.24, 0.86); L_IDLE = Wp(0.10, 0.24, 0.86)
BR_LEN = 0.30                                       # wrist -> bristle tip along the forearm/hand direction
def wrist_for(tip, sh):
    d = (tip - sh).normalized(); return tip - d * BR_LEN
# jar shoulder point facing MAIN (S1 brush), z ~1.02 (above the mound, r~0.53)
dirJ = V((MPOS.x, MPOS.y, 0)).normalized()
def jar_pt(z, side=0.0):
    r = 0.555 if z < 1.0 else 0.50
    a = math.atan2(dirJ.y, dirJ.x) + side
    return V((math.cos(a) * (r + 0.01), math.sin(a) * (r + 0.01), z))
RK = []; LK = []
# ---- S1 hook: brush strokes f1-180 (period 30 frames, sideways along the shoulder), loop return f2107-2140 (same phase as f1)
def strokes(a, b, phase0=0):
    for f in range(a, b + 1, 8):
        t = (f - 1) / 30.0 * 2 * math.pi
        RK.append((f, wrist_for(jar_pt(1.02 + 0.02 * math.sin(t * 0.5), 0.10 * math.sin(t)), SH_R)))
strokes(1, 176)
RK += [(196, R_IDLE + FW * 0.05), (300, R_IDLE)]
LK += [(1, L_IDLE), (176, L_IDLE), (300, L_IDLE)]
# ---- S3 wine / oil: left index points at the stain bands (sister jar inner wall, front-left of him)
SIS_C = V((1.50, -0.95, 0.0))
LK += [(330, Wp(0.38, 0.30, 1.18)), (372, Wp(0.42, 0.32, 1.10)), (395, Wp(0.40, 0.33, 1.05)), (420, Wp(0.42, 0.30, 1.16)), (445, Wp(0.40, 0.30, 1.14)), (462, L_IDLE)]
RK += [(462, R_IDLE)]
# ---- S4 lid: lean in, left palm flat on the lid top, push it away (f478-505 contact), release; peer in; jolt back
LID_C0 = V((0, 0, JH + 0.07)); LID_DIR = V((-0.71, -0.71, 0))
def lid_c(f):
    if f <= 478: return V((0, 0, JH))
    if f <= 520: t = (f - 478) / 42.0; s_ = t * t * (3 - 2 * t); return V((0, 0, JH)) + LID_DIR * 0.88 * s_
    return None
HAND_ON = lambda f: lid_c(f) + (-LID_DIR) * 0.30 + V((0, 0, 0.19))     # palm on the lid top, near edge (wrist above the palm)
LK += [(470, Wp(0.30, 0.22, 1.25)), (478, HAND_ON(478)), (488, HAND_ON(488)), (497, HAND_ON(497)), (510, Wp(0.32, 0.26, 1.42)), (530, Wp(0.25, 0.26, 1.28)), (560, L_IDLE + FW * 0.05)]
RK += [(470, R_IDLE), (560, R_IDLE), (600, Wp(0.32, -0.22, 1.10))]         # right hand (brush) rests on the jar shoulder edge while he peers
RK += [(700, Wp(0.32, -0.22, 1.10)), (760, R_IDLE)]
LK += [(600, Wp(0.30, 0.24, 1.10)), (700, Wp(0.30, 0.24, 1.10)), (760, L_IDLE)]
# ---- S5 evidence: left hand points at the blackened right wall (his left), at the glass (front, floor), right brush points at the bones
WALL_PT = V((1.92, 0.4, 0.6)); GL = V((0.25, -1.05, 0.05)); BN = V((-1.35, 0.20, 0.05))
def point_at(target, sh, reach=0.52):
    return sh + (target - sh).normalized() * reach
LK += [(830, L_IDLE), (850, point_at(WALL_PT, SH_L)), (900, point_at(WALL_PT, SH_L)), (918, point_at(GL, SH_L, 0.5)), (962, point_at(GL, SH_L, 0.5)), (985, L_IDLE)]
RK += [(965, R_IDLE), (990, wrist_for(point_at(BN, SH_R, 0.82), SH_R)), (1045, wrist_for(point_at(BN, SH_R, 0.82), SH_R)), (1070, R_IDLE)]
# ---- S6 ash: the brush points into the jar mouth from above the rim (hand outside the jar)
ASH_PT = V((0.10, 0.10, 1.05))
RK += [(1095, wrist_for(point_at(ASH_PT, SH_R, 0.80), SH_R)), (1160, wrist_for(point_at(ASH_PT, SH_R, 0.80), SH_R)), (1200, R_IDLE)]
LK += [(1200, L_IDLE)]
# ---- loop: back to brushing at f2107
RK += [(2104, R_IDLE)]; strokes(2111, FEND)
LK += [(2104, L_IDLE), (FEND, L_IDLE)]
# ---- v204 (director review): MAIN on screen as the narrator in the past (beside the jar, f1216-1600) and standing on the rebuilt
# floor right above the skeleton, unaware (f1690-1770). Root jumps are hidden by the time cut (f1216) and the section reveal (MAIN hidden f1601-1689).
P_PAST = V((1.05, -0.35, 0.0)); Y_PAST = math.degrees(math.atan2(0.35, -1.05))
P_FLOOR = V((0.10, 0.55, GZ + 0.005 - 0.022)); Y_FLOOR = -90.0
def Wq(P, yaw, f_, l_, u_):
    fw = V((math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0)); lf = V((-fw.y, fw.x, 0)); return P + fw * f_ + lf * l_ + V((0, 0, u_))
EXTRA_POLE = {}
for (a_, b_, P, yaw) in ((1216, 1600, P_PAST, Y_PAST), (1690, 1739, P_FLOOR, Y_FLOOR)):
    rI = Wq(P, yaw, 0.10, -0.24, 0.86); lI = Wq(P, yaw, 0.10, 0.24, 0.86)
    RK += [(a_ - 1, R_IDLE), (a_, rI), (b_, rI), (b_ + 1, R_IDLE)]
    LK += [(a_ - 1, L_IDLE), (a_, lI), (b_, lI), (b_ + 1, L_IDLE)]
    for f_ in range(a_, b_ + 1): EXTRA_POLE[f_] = (Wq(P, yaw, -0.25, -0.75, 0.70), Wq(P, yaw, -0.25, 0.75, 0.70))
# past gesture: left index points at the jar on 'climbed inside the jar' (f1290-1350)
shLp = Wq(P_PAST, Y_PAST, 0.0, 0.18, 1.42); JP_ = V((0.0, 0.0, 1.25))
LK += [(1275, Wq(P_PAST, Y_PAST, 0.10, 0.24, 0.86)), (1292, shLp + (JP_ - shLp).normalized() * 0.40), (1345, shLp + (JP_ - shLp).normalized() * 0.40),
       (1362, Wq(P_PAST, Y_PAST, 0.10, 0.24, 0.86))]
POLE_L_UP = Wp(-0.05, 0.85, 1.75)                   # elbow up and out while the palm is on the lid (keeps the forearm above the rim)
def arm_keys(side, keys, pole):
    for f, p in sorted(keys, key=lambda k: k[0]):
        pl = POLE_L_UP if (side == 'L' and 470 <= f <= 530) else pole
        if f in EXTRA_POLE: pl = EXTRA_POLE[f][0 if side == 'R' else 1]
        CH.key_ik(IKT, side, f, p, (0, 0, 0), pl, 1.0, 0.0)
arm_keys('R', RK, POLE_R); arm_keys('L', LK, POLE_L)
for o in (IKT['R'][0], IKT['L'][0], IKT['R'][1], IKT['L'][1]):
    for fc in iter_fcurves(o.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'BEZIER'
# ---- spine lean / head (local euler deg; Spine X + = forward bend assumed; Head Y + = turn to his left, X + = nod down)
SPK = [(1, 8), (176, 8), (200, 2), (330, 6), (450, 4), (470, 8), (478, 12), (505, 14), (520, 10), (545, 18), (566, 20), (575, 6),
       (600, 16), (700, 16), (760, 6), (900, 6), (918, 12), (1045, 12), (1080, 16), (1160, 16), (1200, 6), (2104, 8), (2111, 8), (FEND, 8)]
for f, a in SPK:
    CH.key_pose(RIGO, f, {'Spine': (a * 0.35, 0, 0), 'Spine1': (a * 0.35, 0, 0), 'Spine2': (a * 0.3, 0, 0)})
HK = [(1, (18, -8, 0)), (60, (16, -4, 0)), (150, (6, 20, 0)), (176, (10, 0, 0)), (200, (-4, 0, 0)), (240, (-8, 4, 0)), (300, (0, 0, 0)),
      (330, (12, 30, 0)), (380, (18, 34, 0)), (420, (14, 30, 0)), (450, (4, 6, 0)), (478, (20, 0, 0)), (520, (16, 10, 0)), (545, (30, 0, 0)),
      (566, (32, 0, 0)), (575, (8, 0, 0)), (600, (28, -4, 0)), (700, (26, 4, 0)), (760, (6, 10, 0)), (850, (2, 55, 0)), (900, (4, 52, 0)),
      (918, (26, 22, 0)), (962, (26, 18, 0)), (990, (24, -26, 0)), (1045, (22, -24, 0)), (1080, (30, 0, 0)), (1150, (24, 0, 0)), (1170, (4, -14, 0)),
      (1215, (4, -12, 0)), (2104, (18, -8, 0)), (FEND, (17, -6, 0))]
HK += [(1216, (12, 0, 0)), (1262, (-8, 28, 0)), (1300, (14, -4, 0)), (1350, (16, 0, 0)), (1400, (-6, -30, 0)), (1460, (12, 6, 0)),
       (1520, (2, -18, 0)), (1600, (4, -10, 0)), (1690, (4, 15, 0)), (1715, (-2, -22, 0)), (1739, (6, 0, 0))]
HK.sort(key=lambda h: h[0])
for f, e in HK:
    CH.key_pose(RIGO, f, {'Head': e, 'Neck': (e[0] * 0.4, e[1] * 0.35, 0)})
def breath(f): return 1.6 * math.sin(2 * math.pi * 0.3 * f / 60.0)
for f in range(1, FEND + 1, 15):
    CH.key_pose(RIGO, f, {'RightShoulder': (0, 0, breath(f) * 0.5), 'LeftShoulder': (0, 0, -breath(f) * 0.5)})
# fingers
FG = [(1, 'R', 'pinch'), (1, 'L', 'relaxed'), (330, 'L', 'point'), (455, 'L', 'relaxed'), (472, 'L', 'flat'), (520, 'L', 'relaxed'),
      (845, 'L', 'point'), (980, 'L', 'relaxed'), (FEND, 'R', 'pinch')]
for f, sd, pr in FG: CH.grip(RIGO, f, sd, pr)
CH.EXPR.update({'surprise': {'surprised': 1.0, 'eyes_wide': 0.6, 'brows_up': 0.6, 'vis_O': 0.3},
                'whoa': {'surprised': 1.2, 'vis_O': 0.6, 'brows_up': 0.8, 'eyes_wide': 0.5},
                'teacher': {'smile_L': 0.4, 'brows_up': 0.5, 'vis_E': 0.2},
                'shock': {'surprised': 1.25, 'eyes_wide': 0.9, 'brows_up': 0.9, 'vis_O': 0.45},
                'sad': {'brows_sad': 0.7, 'sad': 0.5, 'frown': 0.2},
                'grave': {'brows_down': 0.35, 'brows_sad': 0.3, 'frown': 0.25},
                'curious': {'brows_up': 0.45, 'smile_R': 0.2},
                'realise': {'brows_down': 0.5, 'frown': 0.35, 'eyes_wide': 0.3}})
CH.face_beats(BODY, [(1, 'focus', 4), (25, 'surprise', 8), (50, 'halfsmile', 10), (80, 'effort', 8), (150, 'curious', 10), (200, 'surprise', 8),
                     (240, 'whoa', 8), (270, 'halfsmile', 12), (320, 'teacher', 10), (380, 'knowing', 8), (420, 'halfsmile', 8), (480, 'effort', 6),
                     (520, 'focus', 8), (545, 'curious', 6), (570, 'shock', 5), (680, 'sad', 14), (730, 'grave', 12), (800, 'curious', 10),
                     (870, 'aha', 8), (940, 'awe_smile', 8), (1010, 'realise', 8), (1080, 'focus', 8), (1170, 'grave', 10),
                     (1216, 'curious', 6), (1290, 'realise', 8), (1400, 'sad', 10), (1470, 'grave', 8), (1540, 'curious', 8),
                     (1690, 'halfsmile', 8), (1712, 'curious', 8), (2104, 'focus', 4)], FEND)
CH.blinks(BODY, [40, 140, 260, 350, 440, 610, 720, 820, 960, 1060, 1140, 1250, 1380, 1500, 1580, 1710, 1750, 2125, 2180, 2232])
# ---- the brush (pencil grip along the hand Y axis), Child Of the right hand
M_BRW = mat_basic('BrushWood', '#C7893E', rough=0.5, coat=0.3); M_BRB = mat_basic('BrushBristle', '#2B2420', rough=0.8)
br = lathe('Brush', [(0.001, 0.02), (0.008, 0.02), (0.009, 0.20), (0.012, 0.215), (0.012, 0.25), (0.001, 0.25)], 0, 2 * math.pi, 16, C_CH, [M_BRW], cap=False)
bt = lathe('BrushTuft', [(0.001, 0.25), (0.012, 0.25), (0.016, 0.30), (0.001, 0.305)], 0, 2 * math.pi, 16, C_CH, [M_BRB], cap=False)
for o in (br, bt):
    o.rotation_euler = (math.radians(-90), 0, 0)        # lathe axis Z -> hand bone +Y (toward the fingers)
    c = o.constraints.new('CHILD_OF'); c.target = RIGO; c.subtarget = P_ + 'RightHand'; c.inverse_matrix = Matrix.Identity(4)
    c.set_inverse_pending = False
vl.update()
# ---- contact solve: move each stroke key so the bristle tip sits ON the jar surface (2 iterations, measured on the evaluated rig)
def jar_r(z):
    pr = JP[1:11]
    for (r0, z0), (r1, z1) in zip(pr, pr[1:]):
        if z0 <= z <= z1: return r0 + (r1 - r0) * (z - z0) / max(1e-6, z1 - z0)
    return pr[-1][0]
tgtR = IKT['R'][0]
STROKE_F = list(range(1, 177, 4)) + list(range(2111, FEND + 1, 4)) + [FEND]
for f in STROKE_F:                                   # densify: key the current (interpolated) target every 4 frames
    sc.frame_set(f); tgtR.keyframe_insert('location', frame=f)
def tip_at(f):
    sc.frame_set(f); return bt.matrix_world @ V((0, 0, 0.30))
def jar_n(z):
    pr = JP[1:11]
    for (r0, z0), (r1, z1) in zip(pr, pr[1:]):
        if z0 <= z <= z1:
            t_ = V((r1 - r0, z1 - z0)).normalized(); return V((t_.y, -t_.x))     # outward normal in (r, z)
    return V((1, 0))
GAIN = {f: 1.0 for f in STROKE_F}; PREV = {}
for it in range(10):
    errs = []
    for f in STROKE_F:
        tp = tip_at(f); rr = math.hypot(tp.x, tp.y); want = jar_r(tp.z) + 0.008
        nrz = jar_n(tp.z); radial = V((tp.x, tp.y, 0)).normalized(); n3 = radial * nrz.x + V((0, 0, nrz.y))
        dist = (rr - want) * nrz.x                        # signed distance from the surface (+ = outside)
        if f in PREV and abs(PREV[f][0] - dist) > 1e-4:   # secant gain from the last step
            GAIN[f] = max(0.5, min(4.0, PREV[f][1] / (PREV[f][0] - dist)))
        step = -dist * GAIN[f]
        sc.frame_set(f); cur = tgtR.location.copy()
        tgtR.location = cur + n3 * step; tgtR.keyframe_insert('location', frame=f); errs.append(abs(dist)); PREV[f] = (dist, step)
    print('BRUSH contact iter', it, 'max err', round(max(errs), 4), 'at', STROKE_F[errs.index(max(errs))])
    if max(errs) < 0.002: break
sc.frame_set(1)
MAIN_OBS = [o for o in C_CH.all_objects if o.type in ('MESH',)]
for o in MAIN_OBS: show_ranges(o, [(1, 1600), (1690, 1739), (2107, FEND)])
for f_, P, yaw in ((1, MPOS, MYAW), (1216, P_PAST, Y_PAST), (1690, P_FLOOR, Y_FLOOR), (2107, MPOS, MYAW)):
    GROOT.location = P; GROOT.rotation_euler = (0, 0, math.radians(yaw))
    GROOT.keyframe_insert('location', frame=f_); GROOT.keyframe_insert('rotation_euler', frame=f_)
for fc in iter_fcurves(GROOT.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
sc.frame_set(1)
# lid animation (slides off away from him f478-520, tips and lands on the sandbag by the jar foot f534)
SANDBAG_P = V((-0.80, -0.78, 0.0))
sb = lathe('Sandbag', [(0.001, 0), (0.20, 0.0), (0.24, 0.06), (0.22, 0.13), (0.001, 0.15)], 0, 2 * math.pi, 24, C_SET, [mat_basic('Burlap', '#B59A6A', rough=0.9)], cap=False)
sb.scale = (1.3, 0.9, 1.0); sb.location = SANDBAG_P; link_to(sb, C_FRONT); show_ranges(sb, [(1, 1215), (2107, FEND)])
for f in (1, 478):
    LID.location = (0, 0, JH); LID.rotation_euler = (0, 0, 0); LID.keyframe_insert('location', frame=f); LID.keyframe_insert('rotation_euler', frame=f)
for f in range(482, 521, 6):
    p = lid_c(f); LID.location = p; LID.keyframe_insert('location', frame=f)
LID.location = lid_c(520); LID.keyframe_insert('location', frame=520); LID.rotation_euler = (0, 0, 0); LID.keyframe_insert('rotation_euler', frame=520)
tip = V((SANDBAG_P.x + 0.05, SANDBAG_P.y + 0.05, 0.15))
LID.location = (lid_c(520) + tip) / 2 + V((0, 0, 0.25)); LID.rotation_euler = (math.radians(25), math.radians(-25), 0); LID.keyframe_insert('location', frame=527); LID.keyframe_insert('rotation_euler', frame=527)
LID.location = tip; LID.rotation_euler = (math.radians(8), math.radians(-10), 0); LID.keyframe_insert('location', frame=533); LID.keyframe_insert('rotation_euler', frame=533)
LID.location = tip; LID.keyframe_insert('location', frame=1214); LID.keyframe_insert('rotation_euler', frame=1214)
for fc in iter_fcurves(LID.animation_data.action):
    for k in fc.keyframe_points:
        if 1200 <= k.co[0] <= 1216: k.interpolation = 'CONSTANT'
print('CAST_DONE')
