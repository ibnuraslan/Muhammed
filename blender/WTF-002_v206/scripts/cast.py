# exec'd from film.py after roach.py. MAIN = "you": on his back in the rubble pocket, shins under the leg slab (2 cm air gap),
# arms free. SECOND = the operator at the lab bench (Set 2), hands on the controller. Then roach #2's path (needs the forearm),
# the injector and drug animation, the test course, the controller screen and the logo plate.
C_CH = coll('CHAR')
P_ = 'mixamorig:'
GROOT, RIGO, BODY = CH.append_grafter(RIG, C_CH)
GROOT.rotation_euler = (0, math.radians(-90), 0)        # rest faces +X standing -> lying on his back, face up, head toward -X
GROOT.location = (0.90, 0.0, 0.20)
vl.update()
dg = bpy.context.evaluated_depsgraph_get()
ev = BODY.evaluated_get(dg); mz = min((BODY.matrix_world @ v.co).z for v in ev.data.vertices)
GROOT.location.z += 0.006 - mz; vl.update()
print('MAIN root', tuple(GROOT.location), 'min z was', round(mz, 3))
IKT = CH.add_ik(RIGO, C_CH)
def bw(name, tail=False):
    b = RIGO.pose.bones[P_ + name]; return RIGO.matrix_world @ (b.tail if tail else b.head)
SH_R, SH_L = bw('RightArm'), bw('LeftArm'); HEAD_W = bw('Head')
print('shoulders', tuple(round(v, 3) for v in SH_R), tuple(round(v, 3) for v in SH_L), 'head', tuple(round(v, 3) for v in HEAD_W))

# ---- arms: (frame, wrist target, pole) ; rotation influence 0 (hand follows the forearm, rest orientation)
R_REST = V((-0.05, -0.33, 0.045)); L_BELLY = V((-0.05, 0.33, 0.045))
R_PUSH = V((-0.33, -0.10, 0.44)); L_PUSH = V((-0.31, 0.24, 0.45))
R_IN = V((-0.20, -0.27, 0.05))
POLE_R = V((-0.35, -0.75, -0.05)); POLE_L = V((-0.30, 0.75, -0.05))
def arm_keys(side, keys, pole):
    for f, p in keys: CH.key_ik(IKT, side, f, p, (0, 0, 0), pole, 1.0, 0.0)
jit = lambda f, a: V((0, 0, a * math.sin(f * 0.9)))
RK = [(1, R_PUSH), (20, R_PUSH + V((0.01, 0, 0.02))), (40, R_PUSH), (60, R_PUSH + V((0.01, 0, 0.025))), (80, R_PUSH), (100, R_PUSH + V((0, 0, 0.02))),
      (122, R_PUSH), (165, R_REST + V((0, 0, 0.05))), (180, R_REST), (420, R_REST), (450, R_IN), (560, R_IN), (640, R_REST + V((0.02, 0, 0))),
      (1233, R_REST + V((0.02, 0, 0))), (1260, R_REST + V((0.04, -0.01, 0))), (FEND, R_REST + V((0.04, -0.01, 0)))]
LK = [(1, L_PUSH), (24, L_PUSH + V((0, 0, 0.02))), (44, L_PUSH), (66, L_PUSH + V((0.01, 0, 0.02))), (86, L_PUSH), (106, L_PUSH + V((0, 0, 0.02))),
      (125, L_PUSH), (170, L_BELLY + V((0, 0, 0.08))), (186, L_BELLY), (1699, L_BELLY), (1730, L_BELLY + V((0.03, 0.02, 0.0))), (FEND, L_BELLY + V((0.03, 0.02, 0.0)))]
arm_keys('R', RK, POLE_R); arm_keys('L', LK, POLE_L)
for o in (IKT['R'][0], IKT['L'][0], IKT['R'][1], IKT['L'][1]):
    for fc in iter_fcurves(o.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'BEZIER'

# ---- head, neck, breathing (local euler degrees on the rest pose). Head local: Y = turn (+ = toward his left), X = nod
HEADK = [(1, (-12, 0, 0)), (60, (-16, 4, 0)), (120, (-10, -4, 0)), (160, (-8, 0, 0)), (200, (-6, -38, 0)), (300, (-6, -42, 0)),
         (420, (-8, -40, 0)), (450, (12, -45, 0)), (540, (14, -42, 0)), (700, (10, -36, 0)), (760, (4, -30, 0)), (1200, (4, -30, 0)),
         (1240, (16, -40, 0)), (1300, (14, -46, 0)), (1420, (18, -42, 0)), (1600, (18, -40, 0)), (1700, (14, -36, 0)), (1735, (-14, -12, 0)),
         (2200, (-8, -14, 0)), (2350, (-2, -28, 0)), (2400, (2, -34, 0)), (2440, (8, -36, 0)), (2540, (10, -40, 0)), (FEND, (8, -38, 0))]
for f, e in HEADK:
    CH.key_pose(RIGO, f, {'Head': e, 'Neck': (e[0] * 0.5, e[1] * 0.4, 0)})
def breath(f):
    rate = 0.55 if f < 500 else (0.42 if f < 1700 else 0.25); amp = 3.0 if f < 500 else (2.2 if f < 1700 else 1.6)
    return amp * math.sin(2 * math.pi * rate * f / 60.0)
for f in range(1, FEND + 1, 12):
    b = breath(f); CH.key_pose(RIGO, f, {'Spine1': (-b, 0, 0), 'Spine2': (-b * 0.8, 0, 0)})
# fingers: effort fists on the push, relaxed, slow curls (life)
for f, side, pre in [(1, 'R', 'flat'), (1, 'L', 'flat'), (125, 'R', 'flat'), (125, 'L', 'flat'), (180, 'R', 'relaxed'), (186, 'L', 'relaxed'),
                     (440, 'R', 'cup'), (560, 'R', 'cup'), (640, 'R', 'relaxed'), (900, 'R', 'cup'), (1000, 'R', 'relaxed'),
                     (1236, 'R', 'flat'), (1300, 'R', 'relaxed'), (1440, 'R', 'cup'), (1500, 'R', 'relaxed'), (1594, 'R', 'cup'), (1605, 'R', 'relaxed'),
                     (1640, 'R', 'flat'), (1720, 'R', 'relaxed'), (1100, 'L', 'cup'), (1200, 'L', 'relaxed'), (1800, 'L', 'cup'), (1900, 'L', 'relaxed'),
                     (2380, 'L', 'cup'), (2460, 'L', 'relaxed'), (2560, 'R', 'cup'), (FEND, 'R', 'relaxed')]:
    CH.grip(RIGO, f, side, pre)
CH.EXPR['fear'] = {'eyes_wide': 0.7, 'brows_sad': 0.6, 'brows_up': 0.4, 'vis_O': 0.15}
CH.EXPR['worry'] = {'brows_sad': 0.5, 'brows_up': 0.25}
CH.EXPR['calm'] = {'happy': 0.25, 'brows_up': 0.15}
CH.face_beats(BODY, [(1, 'effort', 6), (130, 'worry', 12), (300, 'fear', 10), (560, 'awe', 10), (760, 'worry', 12), (1240, 'hopeful', 10),
                     (1440, 'focus', 10), (1594, 'squint', 4), (1640, 'worry', 10), (1705, 'relief', 16), (2350, 'hopeful', 12),
                     (2440, 'calm', 14), (2480, 'relief', 14), (2525, 'warm', 18)], FEND)
CH.blinks(BODY, [70, 190, 330, 520, 690, 880, 1150, 1290, 1470, 1660, 1760, 1990, 2250, 2420, 2505, 2572])
vl.update()

# ---- measure the right forearm top (roach #2 climbs onto it) and the right hand (roach #1 stops there) at frame 1500
sc.frame_set(1500); dg = bpy.context.evaluated_depsgraph_get()
ew = RIGO.matrix_world @ RIGO.pose.bones[P_ + 'RightForeArm'].head; ww = RIGO.matrix_world @ RIGO.pose.bones[P_ + 'RightHand'].head
mid = ew.lerp(ww, 0.62)
ev = BODY.evaluated_get(dg); top = -1.0
for v in ev.data.vertices:
    p = BODY.matrix_world @ v.co
    if (p.x - mid.x) ** 2 + (p.y - mid.y) ** 2 < 0.03 ** 2: top = max(top, p.z)
FORE = V((mid.x, mid.y, top + 0.004)); HAND_R = ww.copy()
print('FOREARM', tuple(round(v, 3) for v in ew), tuple(round(v, 3) for v in ww), 'top', round(top, 3))
sc.frame_set(1)
fyaw = math.degrees(math.atan2((ww - ew).y, (ww - ew).x)) + 90 + 180    # roach #2 faces up the arm (toward the elbow)
CX, CY = CRACK.x, CRACK.y
R2 = [(1, *HIDE, 90, 0), (1290, CX, -1.16, 0.0, 90, 0), (1300, CX, -1.02, 0.0, 90, 0), (1356, CX + 0.03, -0.80, 0.0, None, 0),
      (1418, ww.x + 0.07, -0.60, 0.0, None, 0), (1452, ww.x + 0.02, ww.y - 0.10, 0.0, None, 0),
      (1478, FORE.x + 0.03, FORE.y - 0.05, FORE.z * 0.6, None, -25), (1502, FORE.x, FORE.y, FORE.z, None, 0),
      (1522, FORE.x, FORE.y, FORE.z, fyaw, 0), (FEND, FORE.x, FORE.y, FORE.z, fyaw, 0)]
roach_path(ROACHES['R2']['root'], ROACHES['R2']['strip'], R2)

# ---- injector (#2): spring cocks 1530, needle fires 1590 (3 frames), drug level drops 1699-1739, glow ring at the skin
def key_loc(o, f, loc):
    o.location = loc; o.keyframe_insert('location', frame=f)
def key_scale(o, f, s):
    o.scale = s; o.keyframe_insert('scale', frame=f)
INJ_DIR = V((0, -0.5, -0.866)); PIV = V((-0.18, -0.05, 0.99))
def aim_injector(pk):
    pk['injarm'].rotation_euler = (math.radians(150), 0, 0); pk['needle'].rotation_euler = (math.radians(150), 0, 0)
    pk['injarm'].location = PIV + INJ_DIR * 0.21
    pk['spring'].rotation_euler = (math.radians(150), 0, 0); pk['spring'].location = PIV + INJ_DIR * 0.02
aim_injector(PK['R2']); aim_injector(PK['C2']); aim_injector(PK['R1']); PK['R1']['needle'].location = PIV + INJ_DIR * 0.46
def fire(pk, f_cock, f_fire, f_drug=None):
    n, sp, dr = pk['needle'], pk['spring'], pk['drug']
    key_loc(n, 1, PIV + INJ_DIR * 0.46); key_loc(n, f_cock - 1, PIV + INJ_DIR * 0.46); key_loc(n, f_cock + 6, PIV + INJ_DIR * 0.40)
    key_loc(n, f_fire, PIV + INJ_DIR * 0.40); key_loc(n, f_fire + 3, PIV + INJ_DIR * 0.74)
    key_scale(sp, 1, (1, 1, 1)); key_scale(sp, f_cock - 1, (1, 1, 1)); key_scale(sp, f_cock + 6, (1, 1, 0.45))
    key_scale(sp, f_fire, (1, 1, 0.45)); key_scale(sp, f_fire + 3, (1, 1, 1.25))
    if f_drug:
        key_scale(dr, 1, (1, 1, 1)); key_scale(dr, f_drug, (1, 1, 1)); key_scale(dr, f_drug + 40, (1, 1, 0.25))
        key_loc(dr, 1, dr.location.copy()); key_loc(dr, f_drug, dr.location.copy()); key_loc(dr, f_drug + 40, dr.location + V((0, 0.15, 0)))
fire(PK['R2'], 1530, 1590, 1699)
# (v206) no ring highlight (client, Dec 28): the needle itself glows neon while the VO says "fires a needle into your skin",
# fading in and out over ~0.3 s (18 frames), its own shape only
M_NEEDLE = mat_basic('NeedleGlow', '#DDE6EA', rough=0.15, metal=1.0, emit=0.0, emit_col='#5CF6FF')
PK['R2']['needle'].data.materials.clear(); PK['R2']['needle'].data.materials.append(M_NEEDLE)
_es = M_NEEDLE.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for f, v in ((1, 0.0), (1584, 0.0), (1602, 6.0), (1690, 6.0), (1708, 0.0)):
    _es.default_value = v; _es.keyframe_insert('default_value', frame=f)
# LED blinks (roach #1 at 1240/1258 and 2500; LED strength)
def led_blink(mat, frames, on=25.0, off=3.0):
    e = mat.node_tree.nodes['E']; e.inputs['Strength'].default_value = on; e.inputs['Strength'].keyframe_insert('default_value', frame=1)
    for f in frames:
        for ff, v in ((f, on), (f + 4, off), (f + 10, on)): e.inputs['Strength'].default_value = v; e.inputs['Strength'].keyframe_insert('default_value', frame=ff)
led_blink(M_LED_B, [610, 650, 1240, 1258, 2500]); led_blink(M_LED_R, [1360, 2500])

# ---- SECOND, the operator (Set 2), facing -Y behind the bench, hands on the controller sides
with bpy.data.libraries.load(RIG2, link=False) as (src, dst):
    dst.collections = [c for c in src.collections if c == 'Second']
C2c = bpy.data.collections['Second']; C_CH.children.link(C2c)
R2G = OB['Second_Rig']; S_ROOT = bpy.data.objects.new('Second_ROOT', None); C2c.objects.link(S_ROOT)
R2G.parent = S_ROOT
S_POS = V((0.38, 1.36, BENCH_Z)); S_ROOT.location = S_POS; S_ROOT.rotation_euler = (0, 0, math.radians(-90))
S_BODY = OB['Second_Body']
for n in ('Second_IK_L', 'Second_IK_R', 'Second_Pole_L', 'Second_Pole_R'):
    o = OB[n]; mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for side, S in (('L', 'Left'), ('R', 'Right')):
    fa = R2G.pose.bones[P_ + S + 'ForeArm']; ik = fa.constraints['IK']
    ik.target = OB['Second_IK_' + side]; ik.pole_target = OB['Second_Pole_' + side]; ik.influence = 1.0; ik.chain_count = 2
    hr = R2G.pose.bones[P_ + S + 'Hand'].constraints['HandRot']; hr.influence = 0.0
# controller: raise on its stand and tilt the sticks toward him (+Y)
CTRL_C = V((0.38, 1.05, TOP + 0.26))
ct_root.location += CTRL_C - V(((cmn.x + cmx.x) / 2, (cmn.y + cmx.y) / 2, (cmn.z + cmx.z) / 2))
piv = bpy.data.objects.new('CtrlPivot', None); C_LAB.objects.link(piv); piv.location = CTRL_C
vl.update(); mw = ct_root.matrix_world.copy(); ct_root.parent = piv; ct_root.matrix_world = mw
piv.rotation_euler = (math.radians(-38), 0, 0)
cs = OB['CtrlStand']; cs.scale = (1, 1, 1); cs.dimensions = (0.06, 0.06, 0.22); cs.location = (CTRL_C.x, CTRL_C.y + 0.02, TOP + 0.11)
vl.update()
def key_obj(o, f, loc):
    o.location = loc; o.keyframe_insert('location', frame=f)
HW_R = CTRL_C + V((-0.125, 0.07, -0.02)); HW_L = CTRL_C + V((0.125, 0.07, -0.02))
key_obj(OB['Second_IK_R'], 1, HW_R); key_obj(OB['Second_IK_L'], 1, HW_L)
key_obj(OB['Second_Pole_R'], 1, S_POS + V((-0.22, 0.45, 0.85))); key_obj(OB['Second_Pole_L'], 1, S_POS + V((0.22, 0.45, 0.85)))
# thumb pushes: small hand moves at the stick clicks (1000, 1030, 1060, 2040, 2095)
for f in (1000, 1030, 1060, 2040, 2095):
    key_obj(OB['Second_IK_R'], f - 6, HW_R); key_obj(OB['Second_IK_R'], f, HW_R + V((-0.01, 0, -0.008))); key_obj(OB['Second_IK_R'], f + 10, HW_R)
CH.key_pose(R2G, 1, {'Head': (18, 0, 0), 'Neck': (10, 0, 0), 'Spine2': (6, 0, 0)})
for f, e in ((900, (18, 0, 0)), (1000, (20, -8, 0)), (1060, (22, 0, 0)), (1900, (24, 6, 0)), (2040, (20, 0, 0)), (2100, (16, -6, 0))):
    CH.key_pose(R2G, f, {'Head': e})
for f, side in ((1, 'L'), (1, 'R')): CH.grip(R2G, f, side, 'cup')
kb2 = S_BODY.data.shape_keys.key_blocks
for f, (bd, sm) in ((1, (0.5, 0.0)), (1030, (0.6, 0.1)), (2093, (0.1, 0.55)), (FEND, (0.1, 0.5))):
    kb2['brows_down'].value = bd; kb2['smile'].value = sm
    kb2['brows_down'].keyframe_insert('value', frame=f); kb2['smile'].keyframe_insert('value', frame=f)
CH.blinks(S_BODY, [140, 860, 1010, 1300, 1850, 1960, 2120, 2300])
# ---- rescuer reach (2281-2410): SECOND at the gap's edge above, bends at the hips, one arm reaches down and can't get close
DZR = BENCH_Z - ROOF_Z               # rescuer stands on the collapsed roof (v205), not in the lab
S_RES = V((-0.80, 0.66, ROOF_Z))
for f, p in ((1, S_POS), (2235, S_POS), (2236, S_RES), (FEND, S_RES)):
    S_ROOT.location = p; S_ROOT.keyframe_insert('location', frame=f)
for fc in iter_fcurves(S_ROOT.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
CH.key_pose(R2G, 2235, {'Spine': (0, 0, 0), 'Spine1': (0, 0, 0), 'Spine2': (6, 0, 0), 'Head': (16, -6, 0)})
CH.key_pose(R2G, 2236, {'Spine': (30, 0, 0), 'Spine1': (22, 0, 0), 'Spine2': (14, 0, 0), 'Head': (25, 0, 0)})
CH.key_pose(R2G, 2400, {'Spine': (30, 0, 0), 'Spine1': (22, 0, 0), 'Spine2': (14, 0, 0), 'Head': (25, 0, 0)})
CH.key_pose(R2G, 2440, {'Spine': (12, 0, 0), 'Spine1': (8, 0, 0), 'Spine2': (6, 0, 0), 'Head': (20, 0, 0)})
ikr, ikl = OB['Second_IK_R'], OB['Second_IK_L']
for o, kk in ((ikr, [(2235, HW_R), (2236, V((-0.84, 0.30, 2.55 - DZR))), (2300, V((-0.84, 0.12, 2.22 - DZR))), (2345, V((-0.82, 0.14, 2.24 - DZR))), (2400, V((-0.84, 0.32, 2.55 - DZR))), (2440, V((-0.86, 0.45, 2.95 - DZR)))]),
              (ikl, [(2235, HW_L), (2236, V((-0.62, 0.50, 2.72 - DZR))), (FEND, V((-0.62, 0.50, 2.72 - DZR)))])):
    for f, p in kk: key_obj(o, f, p)
for o in (ikr, ikl):
    for fc in iter_fcurves(o.animation_data.action):
        for kp in fc.keyframe_points:
            if int(kp.co.x) == 2235: kp.interpolation = 'CONSTANT'
key_obj(OB['Second_Pole_R'], 2235, S_POS + V((-0.22, 0.45, 0.85))); key_obj(OB['Second_Pole_R'], 2236, V((-1.30, 0.70, 2.6 - DZR)))
key_obj(OB['Second_Pole_L'], 2235, S_POS + V((0.22, 0.45, 0.85))); key_obj(OB['Second_Pole_L'], 2236, V((-0.20, 0.80, 2.6 - DZR)))
for o in (OB['Second_Pole_R'], OB['Second_Pole_L']):
    for fc in iter_fcurves(o.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
CH.grip(R2G, 2236, 'R', 'flat'); CH.grip(R2G, 2236, 'L', 'cup')

# ---- controller screen (FPV mount on top of the controller): rubble feed, then the 95% counter
def screen_img(name, kind, val=None): return os.path.join(AS, 'screens', name + '.png')   # made by gen_screens.py (PIL, outside Blender)
SCR_C = CTRL_C + V((0, -0.02, 0.135))
SCR_N = V((0.629, 0.749, 0.208)).normalized()
bezel = slab('ScreenBezel', (0.205, 0.016, 0.135), SCR_C - SCR_N * 0.010, (12, 0, -40), seed=40, disp=0.0, mat=M_BLACK, coll_=C_LAB)
for mname in ('Sub', 'Disp', 'Chip'): bezel.modifiers.remove(bezel.modifiers[mname])
mount = tube('ScreenMount', 0.008, 0.09, CTRL_C + V((0, 0.0, 0.07)), M_CHROME, None); link_to(mount, C_LAB)
SCREENS = []
for name, kind, val, rng in (('feed', 'feed', None, (1, 2039)), ('p80', 'pct', 80, (2040, 2060)), ('p88', 'pct', 88, (2061, 2092)), ('p95', 'pct', 95, (2093, 2179)), ('feed2', 'feed', None, (2180, FEND))):
    o = img_plane('Screen_' + name, screen_img(name.rstrip('2'), kind, val), 0.19, SCR_C, (math.radians(78), 0, math.radians(140)), emit=2.2, alpha=False)
    o.location = SCR_C + SCR_N * 0.002; show_ranges(o, [rng]); SCREENS.append(o)
# logo plate on the controller stand's front (white logo on dark grey), readable 940-1109 and 2093-2209
# (v205) no in-scene DA KRAS FILMS sign: plain lab table (client, Dec 28)

# ---- test course (Set 2, right end of the bench): board, mini rubble lanes, 4 checkpoint posts with LED caps, gel pad
CO = V((0.92, 0.80, TOP))
cb = slab('CourseBoard', (0.46, 0.30, 0.02), CO + V((0, 0, 0.01)), seed=42, disp=0.003, mat=M_CON2, coll_=C_LAB)
for i in range(16):
    o = RUB.copy(); o.data = RUB.data; C_LAB.objects.link(o); s = rnd.uniform(0.10, 0.18)
    x = CO.x + rnd.uniform(-0.2, 0.2); y = CO.y + (0.07 if i % 2 else -0.07) + rnd.uniform(-0.02, 0.02)
    o.location = (x, y, CO.z + 0.015); o.scale = (s, s, s); o.rotation_euler = (0, 0, rnd.uniform(0, 6))
CP = [CO + V((-0.17, 0.0, 0.02)), CO + V((-0.06, -0.12, 0.02)), CO + V((0.06, 0.12, 0.02)), CO + V((0.18, 0.0, 0.02))]
CAPS = []
for i, (p, fon) in enumerate(zip(CP, (1860, 1885, 1905, 1915))):
    q = p + V((0, 0.045 if i % 2 == 0 else -0.045, 0))
    tube(f'CP_post{i}', 0.004, 0.06, q + V((0, 0, 0.03)), M_WHITE, None); link_to(OB[f'CP_post{i}'], C_LAB)
    m = mat_basic(f'CapM{i}', '#3C474C', rough=0.3, emit=0.0, emit_col='#39FF7A')
    pr = m.node_tree.nodes['Principled BSDF']
    pr.inputs['Emission Strength'].default_value = 0.0; pr.inputs['Emission Strength'].keyframe_insert('default_value', frame=fon - 1)
    pr.inputs['Base Color'].keyframe_insert('default_value', frame=fon - 1)
    pr.inputs['Emission Strength'].default_value = 12.0; pr.inputs['Emission Strength'].keyframe_insert('default_value', frame=fon + 2)
    pr.inputs['Base Color'].default_value = (*srgb('#39FF7A'), 1); pr.inputs['Base Color'].keyframe_insert('default_value', frame=fon + 2)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.009, location=q + V((0, 0, 0.064))); cap = bpy.context.active_object; cap.name = f'CP_cap{i}'
    link_to(cap, C_LAB); cap.data.materials.append(m); CAPS.append(cap)
PAD = V((1.06, 0.55, TOP))
pad = slab('GelPad', (0.10, 0.08, 0.025), PAD + V((0, 0, 0.0125)), seed=43, disp=0.0, mat=mat_basic('Gel', '#FFB6A0', rough=0.25, coat=0.6), coll_=C_LAB)
for mname in ('Sub', 'Disp', 'Chip'): pad.modifiers.remove(pad.modifiers[mname])
rul = slab('Ruler', (0.20, 0.025, 0.004), PAD + V((0, 0.07, 0.002)) + V((0.0, 0.0, 0)), (0, 0, 0), seed=44, disp=0.0, mat=M_WHITE, coll_=C_LAB)
for mname in ('Sub', 'Disp', 'Chip'): rul.modifiers.remove(rul.modifiers[mname])
for t in range(11):
    box(f'Tick{t}', (0.0012, 0.012 if t % 5 else 0.02, 0.001), (PAD.x - 0.10 + 0.02 * t, PAD.y + 0.07, PAD.z + 0.0045), M_BLACK, None, bev=0.1)
    link_to(OB[f'Tick{t}'], C_LAB)
# course roaches: C1 (camera) leads through the checkpoints, C2 (injector) follows, then C2 goes to the gel pad (12 cm) and fires 2040
z0 = CO.z + 0.02
C1K = [(1, CP[0].x - 0.06, CO.y, z0, 270, 0), (1745, CP[0].x - 0.06, CO.y, z0, 270, 0), (1860, CP[0].x, CP[0].y, z0, None, 0),
       (1885, CP[1].x, CP[1].y, z0, None, 0), (1905, CP[2].x, CP[2].y, z0, None, 0), (1915, CP[3].x - 0.03, CP[3].y, z0, None, 0),
       (1950, CP[3].x + 0.02, CP[3].y, z0, None, 0), (FEND, CP[3].x + 0.02, CP[3].y, z0, 270, 0)]
roach_path(ROACHES['C1']['root'], ROACHES['C1']['strip'], C1K)
C2K = [(1, CP[0].x - 0.13, CO.y + 0.05, z0, 270, 0), (1770, CP[0].x - 0.13, CO.y + 0.05, z0, 270, 0), (1880, CP[0].x - 0.02, CP[0].y, z0, None, 0),
       (1930, PAD.x - 0.05, PAD.y + 0.16, z0, None, 0), (1985, PAD.x, PAD.y + 0.12, PAD.z + 0.0, None, 0),
       (2000, PAD.x, PAD.y + 0.12, PAD.z, 0, 0), (FEND, PAD.x, PAD.y + 0.12, PAD.z, 0, 0)]
roach_path(ROACHES['C2']['root'], ROACHES['C2']['strip'], C2K)
fire(PK['C2'], 2010, 2040)
for t in ('C1', 'C2'):          # (v206) story order: the test roaches are not shown before "in testing"
    for o in [ROACHES[t]['root']] + list(ROACHES[t]['root'].children_recursive):
        if o.type in ('MESH', 'CURVE'): show_ranges(o, [(1764, FEND)])
# ---- (v205) rescuer fill: soft warm light rising out of the gap onto SECOND's face (no silhouette), camera-invisible, from f2236
RF = light('Rescuer_Fill', 'AREA', (-0.80, 0.30, 1.62), (180, 0, 0), 0.0, '#FFE8CC', size=(0.6, 0.4))
RF.visible_camera = False
for f, e in ((1, 0.0), (2235, 0.0), (2236, 60.0), (FEND, 60.0)):
    RF.data.energy = e; RF.data.keyframe_insert('energy', frame=f)
for fc in iter_fcurves(RF.data.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
# ---- (v205) the lab is a separate place: everything of Set 2 moves +LOFF in x under LAB_ROOT (animation stays relative)
LOFF = 30.0
LAB_ROOT = bpy.data.objects.new('LAB_ROOT', None); C_LAB.objects.link(LAB_ROOT); LAB_ROOT.location = (LOFF, 0, 0)
movers = [o for o in C_LAB.objects if o.parent is None and o != LAB_ROOT]
movers += [ROACHES[t]['root'] for t in ('LAB', 'C1', 'C2')]
movers += [S_ROOT, OB['Second_IK_L'], OB['Second_IK_R'], OB['Second_Pole_L'], OB['Second_Pole_R']]
for o in movers:
    o.parent = LAB_ROOT; o.matrix_parent_inverse = Matrix.Identity(4)
# the rescuer part of SECOND (f>=2236) is on the roof, not in the lab: undo the offset on those keys
for o in (S_ROOT, OB['Second_IK_L'], OB['Second_IK_R'], OB['Second_Pole_L'], OB['Second_Pole_R']):
    for fc in iter_fcurves(o.animation_data.action):
        if fc.data_path == 'location' and fc.array_index == 0:
            for kp in fc.keyframe_points:
                if kp.co.x >= 2236: kp.co.y -= LOFF; kp.handle_left.y -= LOFF; kp.handle_right.y -= LOFF
            fc.update()
vl.update()
print('CAST_DONE')
