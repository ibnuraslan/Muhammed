# exec'd after critters.py: all critter / web animation, timed to the VO words (frames = 1 + round(s * 60)).
def K(o, path, f, val, idx=None):
    setattr(o, path, val) if idx is None else getattr(o, path).__setitem__(idx, val)
    o.keyframe_insert(path, frame=f, index=-1 if idx is None else idx)
def path_keys(root, keys):
    """(frame, x, z, heading_deg) in web-local coords (plane y=0); heading 0 = +X, 90 = up"""
    for f, x, z, h in keys:
        root.location = (x, 0.0, z); root.rotation_euler = (0, math.radians(-h), 0)
        root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
def clamp_handles(o):
    if o.animation_data and o.animation_data.action:
        for fc in iter_fcurves(o.animation_data.action):
            for k in fc.keyframe_points: k.handle_left_type = 'AUTO_CLAMPED'; k.handle_right_type = 'AUTO_CLAMPED'
def inch(cat, f0, f1, period=24, amp=0.06):
    """peristaltic crawl: the case stretches/compresses, the head bobs out and in"""
    b = cat['body']
    for f in range(f0, f1 + 1, period // 4):
        ph = 2 * math.pi * (f - f0) / period
        b.scale = (1 + amp * math.sin(ph), 1 - amp * 0.4 * math.sin(ph), 1 - amp * 0.4 * math.sin(ph)); b.keyframe_insert('scale', frame=f)
    b.scale = (1, 1, 1); b.keyframe_insert('scale', frame=f1 + period // 4)
def breathe(cat, f0, f1, period=50, amp=0.015):
    b = cat['body']
    for f in range(f0, f1 + 1, period // 4):
        ph = 2 * math.pi * (f - f0) / period; s = 1 + amp * math.sin(ph); b.scale = (s, s, s); b.keyframe_insert('scale', frame=f)
def chew(cat, f0, f1, period=8, ang=22):
    for m, sd in cat['mand']:
        for f in range(f0, f1 + 1, period // 2):
            k = ((f - f0) // (period // 2)) % 2
            m.rotation_euler = (0, 0, sd * math.radians(ang if k else -4)); m.keyframe_insert('rotation_euler', frame=f)
        m.rotation_euler = (0, 0, 0); m.keyframe_insert('rotation_euler', frame=f1 + period)
def head(cat, f, out=0.0, yaw=0.0, over=0.0, x_piv=None):
    """out: slide along +X (m); yaw: in the web plane (deg, + toward body -Z); over: bend toward the camera (deg, negative = over the top)"""
    hp, hx = cat['hp'], cat['hx']
    if x_piv is not None: hp.location.x = x_piv; hp.keyframe_insert('location', frame=f, index=0)
    hp.rotation_mode = 'YXZ'; hp.rotation_euler = (0, math.radians(yaw), math.radians(over)); hp.keyframe_insert('rotation_euler', frame=f)
    hx.location = (out, 0, 0); hx.keyframe_insert('location', frame=f)
HP0 = CASE_L / 2 - 0.0012; HP1 = HP0 + 0.0050      # head pivot before / after the new sleeve
A, B = CAT_A, CAT_B
# legs of the caterpillar: tiny alternating twitch while crawling
def leg_walk(cat, f0, f1, period=12):
    legs = [o for o in cat['hx'].children if 'Leg' in o.name and 'LegC' not in o.name]
    for f in range(f0, f1 + 1, period // 2):
        for i, lg in enumerate(legs):
            k = ((f - f0) // (period // 2) + i) % 2
            lg.rotation_euler = (0, math.radians(18 if k else -18), 0); lg.keyframe_insert('rotation_euler', frame=f)

# ================================================================== CATERPILLAR A
path_keys(A['root'], [(1, -0.012, -0.100, 90), (150, -0.012, -0.0715, 90), (196, -0.012, -0.0715, 90), (266, -0.012, -0.0490, 90),
                      (1240, -0.012, -0.0490, 90), (1300, 0.000, -0.0405, 30), (1330, 0.000, -0.0405, 30), (1385, 0.004, -0.0500, 0),
                      (1479, 0.004, -0.0500, 0), (1487, 0.0075, -0.0500, 0), (1515, 0.0085, -0.0500, 0), (FEND, 0.0085, -0.0500, 0)])
clamp_handles(A['root'])
inch(A, 1, 150); inch(A, 196, 266); inch(A, 1240, 1300); inch(A, 1330, 1385)
leg_walk(A, 1, 150); leg_walk(A, 196, 266); leg_walk(A, 1240, 1300); leg_walk(A, 1330, 1385)
breathe(A, 300, 1230); breathe(A, 1400, 1478); breathe(A, 1520, FEND)
# head: crawling out, chew the strand (tilted toward the silk), squeeze through, feed on the fly
head(A, 1, 0.0007, 0, 0, HP0); head(A, 60, 0.0012, 6, -5); head(A, 110, 0.0006, -6, -3); head(A, 150, 0.0010, 0, 0)
head(A, 158, 0.0016, 0, 22); head(A, 190, 0.0018, 4, 24); head(A, 198, 0.0008, 0, 0)       # chew 158-193, snap at 193
chew(A, 158, 192, 8, 24)
head(A, 266, 0.0010, 0, 0); head(A, 286, 0.0022, 8, 10); head(A, 300, 0.0018, 3, 12); head(A, 320, 0.0024, 9, 10); head(A, 345, 0.0016, 4, 8)
chew(A, 290, 344, 8, 20)
# spider comes (S4): head pulls in and the case flattens a little (freeze, hide)
head(A, 395, 0.0016, 2, 6); head(A, 408, -0.0028, 0, 0); head(A, 500, -0.0028, 0, 0)
# S5 builds the casing: head out, figure-of-eight spinning swings while the new silk sleeve grows from the case mouth
head(A, 512, 0.0006, 0, 0, HP0)
for i, f in enumerate(range(520, 626, 13)):
    head(A, f, 0.0010, 24 * (1 if i % 2 else -1), -14 if i % 3 == 0 else 6, HP0 + (HP1 - HP0) * min(1.0, (f - 520) / 100))
head(A, 628, 0.0008, 0, 0, HP1)
sv = A['slv_piv']; sv.scale = (0.02, 0.7, 0.7); sv.keyframe_insert('scale', frame=1); sv.keyframe_insert('scale', frame=520)
sv.scale = (1, 1, 1); sv.keyframe_insert('scale', frame=622)
pulse(A['cmat'], [557, 612], peak=0.28, col='#FFE08A'); pulse(bpy.data.materials['SleeveA'], [557, 612], peak=0.28, col='#FFE08A')
# S6: reach the eaten fly's head, grab, bend back over the case top, press it on (heads 11.82 s = f710)
F_GRAB, F_ATT = 674, 708
head(A, 640, 0.0010, 0, 0); head(A, 666, 0.0042, 36, 4); head(A, F_GRAB, 0.0044, 37, 4)
chew(A, 668, 676, 8, 26)
head(A, 690, 0.0016, 18, -60); head(A, F_ATT - 2, 0.0006, 0, -128); head(A, F_ATT + 6, 0.0004, 0, -132)
head(A, 735, 0.0010, 0, -10); head(A, 760, 0.0012, 10, 0); head(A, 800, 0.0010, -8, 4); head(A, 900, 0.0010, 0, 0)
# S7: spider inspects -> head in
head(A, 918, 0.0016, 6, 10); head(A, 945, 0.0020, -6, 12); head(A, 958, -0.0028, 0, 0); head(A, 1045, -0.0028, 0, 0); head(A, 1062, 0.0016, 10, 4); head(A, 1080, 0.0018, -10, 2); head(A, 1110, 0.0012, 0, 0)
chew(A, 920, 950, 8, 22)
# S8: crawl to the stuck moth and feed
head(A, 1165, 0.0018, 8, 10); head(A, 1195, 0.0020, -6, 12); head(A, 1240, 0.0010, 0, 0); head(A, 1300, 0.0014, 0, 0);
chew(A, 1166, 1200, 8, 20); head(A, 1312, 0.0026, -6, 8); head(A, 1325, 0.0016, 0, 4)
chew(A, 1302, 1326, 8, 20)
# S9/S10: face B, heads rise, lunge, tumble, chew
head(A, 1385, 0.0010, 0, 0); head(A, 1404, 0.0026, 0, -26); head(A, 1440, 0.0024, 6, -22); head(A, 1470, 0.0028, -4, -28)
head(A, 1479, 0.0030, 0, -10); head(A, 1490, 0.0046, 0, -2); head(A, 1505, 0.0044, 4, 0); head(A, 1520, 0.0046, -4, 2); head(A, 1540, 0.0040, 3, 0); head(A, 1560, 0.0034, 0, 2); head(A, FEND, 0.0026, -4, 4)
chew(A, 1490, 1560, 6, 28)
# tumble: both bodies roll around the strand (f1487-1505), camera whips; B is gone after the whip (hidden at 1506)
ab = A['body']
for f, a in ((1488, 0), (1494, 6), (1500, -4), (1508, 5), (1516, -3), (1526, 4), (1540, -2), (1556, 0)):   # tugging while it bites
    ab.rotation_euler = (0, 0, math.radians(a)); ab.keyframe_insert('rotation_euler', frame=f)

# ================================================================== the eaten fly, the pick-up and the attach
FLY1['root'].location = (-0.006, -0.0008, -0.0215); FLY1['root'].rotation_euler = (0, math.radians(-90), 0)
abm = FLY1['ab']; s0 = tuple(abm.scale)
abm.keyframe_insert('scale', frame=292); abm.scale = (s0[0] * 0.45, s0[1] * 0.4, s0[2] * 0.4); abm.keyframe_insert('scale', frame=346)
for w in FLY1['wings']:      # trapped wings shiver
    r0 = w.rotation_euler.copy()
    for f in range(1, 300, 6):
        w.rotation_euler = (r0.x + math.radians(5 * math.sin(f * 1.7)), r0.y, r0.z); w.keyframe_insert('rotation_euler', frame=f)
    w.rotation_euler = r0; w.keyframe_insert('rotation_euler', frame=306)
fh = FLY1['head']      # the fly's own head is the piece A takes
CARRY.scale = (1.25, 1.25, 1.25); ATT.scale = (1.25, 1.25, 1.25)
vl.update(); sc.frame_set(F_GRAB); vl.update()
CARRY.matrix_world = fh.matrix_world.copy()
CARRY.matrix_parent_inverse = Matrix.Identity(4)
CARRY.matrix_world = fh.matrix_world.copy()
vl.update(); sc.frame_set(F_ATT); vl.update()
mw_att = CARRY.matrix_world.copy()
ATT.matrix_parent_inverse = Matrix.Identity(4); ATT.matrix_world = mw_att
vl.update()
for ob in [fh] + list(fh.children_recursive): show_ranges(ob, [(1, F_GRAB)]) if ob.type == 'MESH' else None
for ob in CARRY.children_recursive: show_ranges(ob, [(F_GRAB + 1, F_ATT)])
for ob in ATT.children_recursive: show_ranges(ob, [(F_ATT + 1, FEND)])
for ob in list(LOOSE.children_recursive): bpy.data.objects.remove(ob, do_unlink=True)
bpy.data.objects.remove(LOOSE, do_unlink=True)
sc.frame_set(1)
# the attached head and A's other heads pulse together on "heads", wings on "wings", legs on "legs"
for ob in ATT.children_recursive:
    if ob.type == 'MESH':
        ob.data.materials[0] = M_PH_EYE if 'eye' in ob.name else M_PH_BODY
pulse(M_PH_EYE, [710], 1.4, '#FF6A3D'); pulse(M_PH_BODY, [710], 0.5, '#FFD27A')
pulse(M_PW, [750], 1.2, '#BFF4FF'); pulse(M_PL, [782], 1.4, '#FFE36A')
# S7 "disguised as a pile of victims": the victims and the case glow together briefly (15.92 pile -> f956)
pulse(M_WRAP, [956], 0.35, '#FFE08A'); pulse(A['cmat'], [956], 0.28, '#FFE08A')
# DRYFLY: an old broken victim in the pile (no head, it lies among the wraps)
DRYFLY['root'].location = (0.010, -0.002, -0.086); DRYFLY['root'].rotation_euler = (0, math.radians(-200), 0)
for ob in [DRYFLY['head']] + list(DRYFLY['head'].children_recursive): ob.hide_render = True; ob.hide_viewport = True
# the strand snaps at f193 (silk 3.14 s): both halves spring back toward their radials and droop
for piv, sgn in ((SNAP_L, 1), (SNAP_R, -1)):
    piv.rotation_euler = (0, 0, 0); piv.keyframe_insert('rotation_euler', frame=192)
    piv.rotation_euler = (0, math.radians(-sgn * 70), 0); piv.keyframe_insert('rotation_euler', frame=197)
    piv.rotation_euler = (0, math.radians(-sgn * 55), 0); piv.keyframe_insert('rotation_euler', frame=203)
    piv.rotation_euler = (0, math.radians(-sgn * 62), 0); piv.keyframe_insert('rotation_euler', frame=210)
    piv.scale = (1, 1, 1); piv.keyframe_insert('scale', frame=192); piv.scale = (0.7, 0.7, 0.7); piv.keyframe_insert('scale', frame=197)

# ================================================================== SPIDER
def spider_walk(f0, f1, period=10, amp=16):
    for hip, fem, tib, sd, k in SP_LEGS:
        for f in range(f0, f1 + 1, period // 2):
            ph = ((f - f0) // (period // 2) + k + (sd > 0)) % 2
            hip.rotation_euler = (0, math.radians(amp if ph else -amp) * sd, math.radians(-8 if ph else 0)); hip.keyframe_insert('rotation_euler', frame=f)
        hip.rotation_euler = (0, 0, 0); hip.keyframe_insert('rotation_euler', frame=f1 + period // 2)
def spider_idle(f0, f1):
    for hip, fem, tib, sd, k in SP_LEGS:
        for f in range(f0, f1 + 1, 30):
            hip.rotation_euler = (0, math.radians(3 * math.sin(f * 0.11 + k)) * sd, 0); hip.keyframe_insert('rotation_euler', frame=f)
path_keys(SP_ROOT, [(1, 0.0, 0.150, -90), (352, 0.0, 0.085, -90), (430, -0.008, -0.010, -95), (505, -0.008, -0.010, -95),
                    (575, 0.0, 0.006, -90), (918, 0.0, 0.006, -90), (985, -0.010, -0.0125, -92), (1035, -0.010, -0.0125, -92),
                    (1050, -0.010, -0.0080, 60), (1100, 0.004, 0.012, 88), (FEND, 0.004, 0.012, 88)])
clamp_handles(SP_ROOT)
for ob in [SP_ROOT] + list(SP_ROOT.children_recursive):   # not on screen before the VO names the spider (it walks in at S4)
    if ob.type == 'MESH': show_ranges(ob, [(346, FEND)])
spider_idle(1, 350); spider_walk(352, 430); spider_idle(432, 504); spider_walk(505, 575); spider_idle(578, 916)
spider_walk(918, 985); spider_walk(1035, 1090); spider_idle(1092, FEND)
# S4 rear-up threat (f430-470) and S7 front-leg taps on the case (f990-1030)
sb = SP_BODY
for f, rz in ((428, 0), (440, -14), (470, -14), (490, 0), (985, 0), (1032, 0)):
    sb.rotation_euler = (0, 0, math.radians(rz)); sb.keyframe_insert('rotation_euler', frame=f)
front = [L for L in SP_LEGS if L[4] == 0]
for hip, fem, tib, sd, k in front:
    for f, a in ((430, 0), (438, 22), (446, 6), (454, 22), (462, 0), (988, 0), (995, 26), (1001, 4), (1008, 26), (1014, 4), (1021, 26), (1028, 0)):
        hip.rotation_euler = (0, math.radians(a) * sd * -1, math.radians(-a * 0.8)); hip.keyframe_insert('rotation_euler', frame=f)

# ================================================================== MOTH: flies in (f1212-1252, on "whatever insects"), hits the web, stuck and fluttering
MOTH_POS = V((0.018, -0.0035, -0.0215))
MOTH.location = MOTH_POS + V((0.10, -0.16, 0.05)); MOTH.rotation_euler = (0, math.radians(-90), math.radians(30))
MOTH.keyframe_insert('location', frame=1212); MOTH.keyframe_insert('rotation_euler', frame=1212)
MOTH.location = MOTH_POS + V((0.04, -0.07, 0.03)); MOTH.keyframe_insert('location', frame=1236)
MOTH.location = MOTH_POS; MOTH.rotation_euler = (0, math.radians(-90), 0)
MOTH.keyframe_insert('location', frame=1252); MOTH.keyframe_insert('rotation_euler', frame=1252)
for ob in [MOTH] + list(MOTH.children_recursive):
    if ob.type == 'MESH': show_ranges(ob, [(1212, FEND)])
for piv, sd in MOTH_W:
    for f in range(1212, FEND + 1, 3):
        if f < 1252: a = 55 * math.sin((f - 1212) * 1.05)
        else: a = 24 * math.exp(-(f - 1252) / 90) * math.sin((f - 1252) * 0.9) + 8 * math.sin(f * 0.13)
        piv.rotation_euler = (math.radians(a) * sd, 0, 0); piv.keyframe_insert('rotation_euler', frame=f)
# web bounce on impact (the whole web + everything on it)
WEBROOT.keyframe_insert('location', frame=1251)
for f in range(1252, 1321, 3):
    WEBROOT.location = W0 + V((0, 0.006 * math.exp(-(f - 1252) / 18) * math.cos((f - 1252) * 0.42), 0.0015 * math.exp(-(f - 1252) / 18) * math.sin((f - 1252) * 0.42)))
    WEBROOT.keyframe_insert('location', frame=f)
WEBROOT.location = W0; WEBROOT.keyframe_insert('location', frame=1324)

# ================================================================== CATERPILLAR B (rival) and the aftermath
path_keys(B['root'], [(1, 0.150, -0.058, 180), (1300, 0.150, -0.058, 180), (1420, 0.0435, -0.0500, 180), (1479, 0.0435, -0.0500, 180),
                      (1487, 0.0420, -0.0500, 180), (FEND, 0.0420, -0.0500, 180)])
clamp_handles(B['root']); inch(B, 1300, 1420); leg_walk(B, 1300, 1420)
B['slv_piv'].scale = (1, 1, 1)
B['hp'].location.x = HP1
head(B, 1, 0.0010, 0, 0); head(B, 1420, 0.0010, 0, 0); head(B, 1410, 0.0012, 0, 0); head(B, 1430, 0.0026, 0, -24); head(B, 1460, 0.0022, -6, -20)
head(B, 1476, 0.0028, 4, -28); head(B, 1488, 0.0020, 0, -6); head(B, 1500, 0.0008, -10, 8); head(B, 1514, 0.0010, 12, 6); head(B, 1528, -0.0004, -8, 10); head(B, 1545, -0.0018, 6, 4); head(B, FEND, -0.0022, 0, 0)
bb = B['body']
for f, a in ((1488, 0), (1496, -9), (1503, 7), (1511, -10), (1519, 8), (1528, -6), (1538, 5), (1550, -3), (1562, 0)):   # B struggles
    bb.rotation_euler = (0, 0, math.radians(a)); bb.keyframe_insert('rotation_euler', frame=f)
bb.scale = (1, 1, 1); bb.keyframe_insert('scale', frame=1520); bb.scale = (0.86, 0.9, 0.9); bb.keyframe_insert('scale', frame=1560)   # being eaten
for ob in [B['root']] + list(B['root'].children_recursive):
    if ob.type == 'MESH': show_ranges(ob, [(1290, FEND)])
# B's own wing (decoration 0) comes loose on "eat" and falls: hide it at the swap, the falling copy starts exactly there
BW0 = B['parts']['wing'][0]
# B's loose wing and leg tumble down out of frame after the fight
DROP_W = part_wing('FallWing', WEBROOT, BW0.scale.x if False else 1.0, M_MOTHW)
F_LOOSE = 1531
vl.update(); sc.frame_set(F_LOOSE); vl.update()
mw0 = BW0.matrix_world.copy(); p0 = (WEBROOT.matrix_world.inverted() @ mw0).translation
DROP_W.data = BW0.data; DROP_W.matrix_world = mw0; r0 = DROP_W.rotation_euler.copy(); sc.frame_set(1)
show_ranges(BW0, [(1, F_LOOSE)]); show_ranges(DROP_W, [(F_LOOSE + 1, 1600)])
for f in range(F_LOOSE, 1602, 3):
    t = (f - F_LOOSE) / 60.0
    DROP_W.location = (p0.x + 0.006 * t, p0.y - 0.004 * t, p0.z - 0.5 * 0.25 * t * t - 0.003 * t)
    DROP_W.rotation_euler = (r0.x + 5.0 * t, r0.y + 3.0 * t, r0.z + 1.5 * t)
    DROP_W.keyframe_insert('location', frame=f); DROP_W.keyframe_insert('rotation_euler', frame=f)
print('ANIM_DONE')
