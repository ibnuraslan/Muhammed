# exec'd from film.py: the one camera. Per set-up key lists (frame, location, target, lens, f-stop), PCHIP inside a set-up,
# keyed every frame (quaternion, level horizon via Track-To math), held on the last frame of a set-up (hard cut, no blur mix).
camd = bpy.data.cameras.new('FilmCam'); cam = OB.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.004; camd.clip_end = 400
camd.dof.use_dof = True
cam.rotation_mode = 'QUATERNION'
SETUPS = []          # (f0, f1, [(f, loc, tgt, lens, fstop), ...], clip_start)
def su(f0, f1, keys, clip=0.004):
    SETUPS.append((f0, f1, [(k[0], V(k[1]), V(k[2]), k[3], k[4]) for k in keys], clip))
def mesh_pts(o):
    dg = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(dg)
    return [o.matrix_world @ v.co for v in oe.data.vertices]
sc.frame_set(20); vl.update()
# ---- S1a hook: ride down the skin mosquito's proboscis to the skin
skp = [o for o in OB['MQ_Skin'].children_recursive if o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'MQ_Proboscis'][0]
pp = mesh_pts(skp); PH_ = max(pp, key=lambda p: p.z); PT_ = min(pp, key=lambda p: p.z)
HEAD = OB['MQ_Skin'].matrix_world @ V((0, 2.4, 0.2)) if False else PH_ + V((0, 0, 0.03))
side = (PT_ - PH_).cross(V((0, 0, 1))); side = side.normalized() if side.length > 1e-4 else V((1, 0, 0))
side = V((0.55, -0.83, 0)).normalized()
def along(u): return PH_.lerp(PT_, u)
su(1, 40, [(1, along(-0.25) + side * 0.34 + V((0, 0, 0.06)), along(-0.15), 50, 8),
           (14, along(0.15) + side * 0.26 + V((0, 0, 0.03)), along(0.25), 52, 8),
           (28, along(0.55) + side * 0.21 + V((-0.03, 0, 0.02)), along(0.65), 55, 8),
           (40, along(0.88) + side * 0.18 + V((-0.05, 0, 0.01)), along(0.98), 58, 9)])
# ---- S1b pull back from the bug on his forearm to his face
sc.frame_set(52); vl.update()
MQA = OB['MQ_Arm'].matrix_world.translation.copy()
FACE1 = W(52, 0.10, 0.0, 1.62)
su(41, 64, [(41, MQA + V((0.10, -0.27, 0.08)), MQA.lerp(FACE1, 0.14), 42, 8), (52, MQA + V((0.13, -0.40, 0.10)), MQA.lerp(FACE1, 0.38), 40, 5.6),
            (64, MQA + V((0.22, -0.78, 0.18)), MQA.lerp(FACE1, 0.55), 36, 4)])
# ---- S2 scope: arc + push onto the proboscis base, tweezers come in; then tilt up with the lift
PB = V(sc['SPEC_PB']); PTIP = V(sc['SPEC_PTIP'])
su(65, 119, [(65, PB + V((-0.25, -1.0, 0.45)), PB.lerp(PTIP, 0.4), 50, 8), (92, PB + V((-0.10, -0.80, 0.36)), PB.lerp(PTIP, 0.2), 55, 9),
             (119, PB + V((0.0, -0.62, 0.28)), PB, 60, 10)])    # v205: S2b look-down cut (tweezer blur, near-empty); MAIN at the scope from 120
# ---- S3 lab: MCU at the microscope / OTS to the monitor / MCU nod
F3 = lambda f: W(f, 0.16, 0.0, 1.52)
SCR = V(sc['SCREEN_C'])
F3b = lambda f: W(f, 0.24, -0.04, 1.48)
su(120, 215, [(120, (-1.15, 0.585, 1.51), F3b(164), 31, 2.8), (156, (-1.14, 0.58, 1.52), F3b(164), 32, 2.8), (173, (-1.14, 0.57, 1.54), W(173, 0.18, 0.0, 1.50), 32, 2.8), (215, (-1.16, 0.56, 1.55), W(205, 0.16, 0.0, 1.51), 33, 2.8)])
su(216, 247, [(216, (-2.02, -0.55, 1.78), SCR + V((0.20, -0.10, -0.04)), 30, 4), (247, (-1.90, -0.44, 1.73), SCR + V((0.18, -0.10, -0.02)), 33, 4)])
WF3 = V((-0.80, 0.30, 1.49))      # WOMAN's face at the monitor mark
su(248, 290, [(248, (-0.36, 0.60, 1.50), WF3, 32, 2.8), (270, (-0.38, 0.59, 1.51), WF3 + V((0, 0, 0.01)), 34, 2.8), (290, (-0.40, 0.58, 1.52), WF3 + V((0, 0, 0.01)), 36, 2.8)])
su(291, 340, [(291, (-2.06, 0.50, 1.52), F3(300) + V((0, 0, -0.02)), 45, 2.8), (315, (-2.02, 0.48, 1.54), F3(318), 48, 2.8), (340, (-1.98, 0.46, 1.55), F3(335), 50, 2.8)])
# ---- S4 cyan stage: section face / inside the bore / tip beside the hair
SE = OB['TubeSection'].location.copy()
su(341, 412, [(341, SE + V((0.02, -0.10, 0.11)), SE, 55, 11), (375, SE + V((0.01, -0.055, 0.07)), SE, 60, 11), (412, SE + V((0.0, -0.03, 0.045)), SE + V((0, 0.002, 0)), 65, 11)])
SB = ST['BORE']
su(413, 444, [(413, SB + V((0, 0.05, 1.2)), SB + V((0, 0, -3)), 22, 22), (444, SB + V((0, 0.0, -3.4)), SB + V((0, 0, -8.4)), 24, 22)], clip=0.01)    # v205: tunnel shortened
MF = lambda f0, f1: su(f0, f1, [(f0, (-1.34, 0.60, 1.56), W(f0, 0.16, 0.0, 1.50) + V((0, 0, 0.04)), 27, 2.8), (f1, (-1.31, 0.585, 1.56), W(f1, 0.16, 0.0, 1.50) + V((0, 0, 0.04)), 28.5, 2.8)])
WFB = WF3 + V((0.055, -0.085, 0.055))     # her face in the reaction beats (head up, turned to camera)
WFX = lambda f0, f1: su(f0, f1, [(f0, (-0.36, 0.60, 1.56), WFB, 42, 2.8), (f1, (-0.385, 0.585, 1.57), WFB + V((0, 0, 0.005)), 45, 2.8)])
MF(445, 496)        # v205 B1: MAIN at the monitor reacts ("perfectly straight")
TIPW = SC + V((0.20 - 0.36, 0.0, 0.004))
su(497, 590, [(497, TIPW + V((0.02, -0.12, 0.085)), TIPW + V((0.0, 0.015, 0.0)), 60, 11), (540, TIPW + V((0.05, -0.15, 0.10)), TIPW + V((0.02, 0.015, 0.0)), 60, 11),
              (590, TIPW + V((0.08, -0.20, 0.12)), TIPW + V((0.04, 0.015, 0.005)), 58, 11)])
# ---- S5 wobble / snap push to the crack / MAIN shrug (high-angle MS)
TM = SC + V((0, 0, 0.35))
WFX(591, 650)       # v205 B2: the woman reacts ("the problem was")
su(651, 700, [(651, TM + V((0.07, -0.355, 0.05)), TM, 50, 11), (675, TM + V((0.0, -0.37, 0.04)), TM + V((0, 0, -0.01)), 50, 11), (700, TM + V((-0.12, -0.34, 0.03)), TM + V((0, 0, -0.02)), 52, 11)])
CR = SC + V((0, 0, 0.33))
su(701, 760, [(701, CR + V((0.05, -0.36, 0.02)), CR + V((0.02, 0, -0.03)), 50, 11), (712, CR + V((0.06, -0.27, 0.01)), CR + V((0.03, 0, -0.04)), 50, 11), (760, CR + V((0.07, -0.24, 0.0)), CR + V((0.035, 0, -0.045)), 50, 11)])
su(761, 822, [(761, (-0.72, -1.50, 2.30), W(761, 0.0, 0.24, 1.25), 30, 4), (790, (-0.76, -1.42, 2.26), W(790, 0.0, 0.24, 1.27), 32, 4), (822, (-0.80, -1.36, 2.22), W(822, 0.0, 0.24, 1.29), 34, 4)])
# ---- S6 resin bead + coat wave tracked down / orbit while the probe taps
def orbit(c, r, a_deg, dz): a = math.radians(a_deg); return c + V((r * math.cos(a), r * math.sin(a), dz))
su(823, 890, [(823, SC + V((0.12, -0.24, 0.64)), SC + V((0.01, 0, 0.58)), 50, 11), (850, SC + V((0.10, -0.24, 0.54)), SC + V((0, 0, 0.50)), 50, 11),
              (890, SC + V((0.09, -0.24, 0.32)), SC + V((0, 0, 0.30)), 50, 11)])
C6 = SC + V((0, 0, 0.36))
su(891, 945, [(891, orbit(C6, 0.34, -110, 0.04), C6, 45, 11), (920, orbit(C6, 0.32, -80, 0.03), C6, 47, 11), (945, orbit(C6, 0.31, -55, 0.02), C6, 50, 11)])
MF(946, 995)        # v205 B3: MAIN watches ("attached it")
# ---- S7 the luer slides down and seats
def luz(f):
    return 0.55 + 0.30 - (0.30 - 0.12) * min(1.0, max(0.0, (f - 951) / 49.0)) if f <= 1000 else 0.55 + 0.12 - 0.16 * (f - 1000) / 26.0
su(996, 1010, [(f, SC + V((0.06, -0.22, luz(f) + 0.07)), SC + V((0, 0, luz(f) + 0.03)), 45, 11) for f in (996, 1003, 1010)])    # v202: needle fills the frame
su(1011, 1065, [(1011, SC + V((0.12, -0.27, 0.60)), SC + V((0, 0, 0.57)), 50, 11), (1028, SC + V((0.08, -0.21, 0.57)), SC + V((0, 0, 0.555)), 55, 11),
                (1065, SC + V((0.07, -0.19, 0.565)), SC + V((0, 0, 0.555)), 56, 11)])
# ---- S8 lab: pull back from the needle as the printer builds / MS with MAIN + the DA KRAS FILMS plate
MT = V(sc['MP_TIP'])
su(1066, 1110, [(1066, MT + V((0.05, -0.13, 0.05)), MT + V((0, 0, 0.022)), 40, 8), (1088, MT + V((-0.05, -0.32, 0.10)), MT + V((0, 0.03, 0.06)), 35, 8),
                (1110, MP0 + V((-0.22, -0.80, 0.40)), MP0 + V((0, 0, 0.19)), 32, 8)])
su(1111, 1230, [(1111, (0.85, -1.28, 1.50), (0.88, 0.25, 1.22), 24, 4), (1136, (0.86, -1.30, 1.50), (0.88, 0.25, 1.22), 24, 4), (1185, (0.90, -1.40, 1.49), (0.88, 0.25, 1.22), 25, 4), (1230, (0.94, -1.48, 1.48), (0.88, 0.25, 1.22), 26, 4)])
# ---- S9 syringe CU (ink, plunger pushed) / half-section, ink front tracked down
SYX = SC.x + LINE_X0
su(1231, 1300, [(1231, (SYX + 0.40, SC.y - 1.05, SC.z + 1.55), (SYX, SC.y, SC.z + 1.50), 50, 8), (1265, (SYX + 0.36, SC.y - 0.95, SC.z + 1.35), (SYX, SC.y, SC.z + 1.25), 50, 8),
                (1300, (SYX + 0.30, SC.y - 0.85, SC.z + 0.95), (SYX, SC.y, SC.z + 0.82), 50, 8)])
SG = OB['SectionGroup'].location.copy()
su(1301, 1340, [(1301, SG + V((0.03, -0.17, 0.12)), SG + V((0, 0, 0.09)), 50, 11), (1340, SG + V((0.03, -0.17, -0.12)), SG + V((0, 0, -0.14)), 50, 11)])
MF(1341, 1380)      # v205 B4a: MAIN at the monitor ("through the mosquito tube")
# ---- S10 tip draws the line (tracking) / low arc past the sand grain
def tipx(f):
    t = max(0.0, min(1.0, (f - 1381) / (1570 - 1381))); return SC.x + LINE_X0 + (XE - LINE_X0) * t
su(1381, 1440, [(f, (tipx(f) + 0.06, SC.y - 0.22, SC.z + 0.055), (tipx(f) - 0.02, SC.y, SC.z + 0.006), 60, 11) for f in (1381, 1410, 1440)])
WFX(1441, 1475)     # v205 B4b: the woman reacts ("thinner than")
GR = OB['SandGrain'].location.copy()
su(1476, 1540, [(1476, GR + V((0.12, -0.36, 0.03)), GR + V((0.0, -0.05, -0.015)), 50, 11), (1508, GR + V((0.04, -0.34, 0.03)), GR + V((-0.01, -0.05, -0.015)), 50, 11),
                (1540, GR + V((-0.03, -0.335, 0.03)), GR + V((-0.02, -0.05, -0.015)), 50, 11)])
MF(1541, 1590)      # v205 B4c: MAIN smiles ("sand. That allowed")
# ---- S11 lattice rises (orbit up) / MAIN at the monitor / brass nozzle pull-back
LC = OB['Lattice'].location.copy() + V((0, 0, 0.012))
su(1591, 1660, [(1591, orbit(LC, 0.13, -112, 0.03), LC, 60, 11), (1625, orbit(LC, 0.125, -95, 0.04), LC, 60, 11), (1660, orbit(LC, 0.12, -70, 0.06), LC + V((0, 0, 0.004)), 60, 11)])
F11 = lambda f: W(f, 0.16, 0.0, 1.50)
M11 = lambda f: F11(f).lerp(SCR, 0.45)
su(1661, 1699, [(1661, (-1.62, -0.48, 1.80), SCR + V((0.02, -0.10, -0.03)), 30, 4), (1699, (-1.55, -0.38, 1.74), SCR + V((0.02, -0.08, -0.02)), 33, 4)])
su(1700, 1740, [(1700, (-1.34, 0.60, 1.56), F11(1700) + V((0, 0, 0.04)), 27, 2.8), (1720, (-1.32, 0.59, 1.56), F11(1720) + V((0, 0, 0.04)), 28, 2.8), (1740, (-1.30, 0.58, 1.56), F11(1736) + V((0, 0, 0.04)), 29, 2.8)])
NZ = V((LX_ + 0.02, LY_ + 0.42, SC.z))
MID = LC.lerp(NZ, 0.5)
su(1741, 1810, [(1741, LC + V((0.03, -0.34, 0.10)), LC + V((0.0, 0.2, 0.05)), 40, 11), (1775, LC + V((0.05, -0.50, 0.18)), LC + V((0.0, 0.25, 0.08)), 38, 11),
                (1810, LC + V((0.06, -0.66, 0.25)), LC + V((0.0, 0.27, 0.10)), 37, 11)])
WFX(1811, 1870)     # v205 B5: the woman reacts ("could produce")
# ---- S12 live mosquito on the leaf: arc from the eye down the proboscis to its tip (match position)
lfp = [o for o in OB['MQ_Leaf'].children_recursive if o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'MQ_Proboscis'][0]
sc.frame_set(1900); vl.update()
lp = mesh_pts(lfp); LH_ = max(lp, key=lambda p: p.z); LT_ = min(lp, key=lambda p: p.z)
def lal(u): return LH_.lerp(LT_, u)
su(1871, 1990, [(1871, lal(-0.4) + V((0.45, -0.85, 0.30)), lal(-0.3), 45, 8), (1919, lal(-0.1) + V((0.32, -0.70, 0.14)), lal(0.1), 52, 12),
                (1960, lal(0.05) + V((0.16, -0.58, 0.24)), lal(0.25), 55, 16), (1990, lal(0.15) + V((0.10, -0.50, 0.22)), lal(0.35), 58, 18)])    # v203: one continuous push, whole mosquito + proboscis
# ---- S13 match cut: the tube tip over the lattice (same screen spot), pull up along the nozzle / MAIN CU / MS with the plate
TT = LC + V((0, 0, 0.004))
WFX(1991, 2040)     # v205 B6: the woman reacts ("ended up becoming")
su(2041, 2075, [(2041, TT + V((0.0, -0.28, 0.08)), TT + V((0, 0, 0.07)), 58, 10), (2055, TT + V((0.0, -0.30, 0.12)), TT + V((0, 0, 0.12)), 55, 10),
                (2075, TT + V((0.0, -0.45, 0.42)), TT + V((0, 0, 0.42)), 45, 10)])
F13 = lambda f: W(f, 0.16, 0.0, 1.50)
su(2076, 2099, [(2076, W(2076, 0.72, 0.22, 1.48), F13(2076), 55, 2.8), (2099, W(2099, 0.80, 0.28, 1.54), F13(2096), 52, 2.8)])
su(2100, 2220, [(2100, (0.97, -1.50, 1.52), (0.97, 0.10, 1.26), 22, 4), (2150, (0.97, -1.25, 1.53), (0.97, 0.10, 1.32), 23.5, 4), (2190, (0.97, -1.02, 1.55), (0.97, 0.10, 1.38), 25, 4),
                (2220, (0.98, -0.97, 1.555), (0.98, 0.10, 1.40), 24.6, 4)])    # v205: push-in on MAIN + WOMAN to the last frame (film ends here, credit line over 2101-2220)

# v205: end card removed (client rule Dec 28)
# ---------------- key the camera every frame
prev_q = None
SETUPS.sort(key=lambda s: s[0])
for (f0, f1, keys, clip) in SETUPS:
    ks = sorted(keys, key=lambda k: k[0])
    fs = [k[0] for k in ks]
    if len(fs) == 1: fs = [f0, f1]; ks = [ks[0], (f1,) + ks[0][1:]]
    comps = []
    for i in range(3): comps.append(pchip(fs, [k[1][i] for k in ks]))
    for i in range(3): comps.append(pchip(fs, [k[2][i] for k in ks]))
    lensf = pchip(fs, [k[3] for k in ks]); fsf = pchip(fs, [k[4] for k in ks])
    prev_q = None
    for f in range(f0, f1 + 1):
        L = V([comps[i](f) for i in range(3)]); T = V([comps[3 + i](f) for i in range(3)])
        q = (T - L).to_track_quat('-Z', 'Y')
        if prev_q is not None: q.make_compatible(prev_q)
        prev_q = q
        cam.location = L; cam.rotation_quaternion = q
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
        camd.lens = lensf(f); camd.keyframe_insert('lens', frame=f)
        camd.dof.focus_distance = (T - L).length; camd.dof.keyframe_insert('focus_distance', frame=f)
        camd.dof.aperture_fstop = fsf(f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
        camd.clip_start = clip; camd.keyframe_insert('clip_start', frame=f)
for idb in (cam, camd):
    for fc in iter_fcurves(idb.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
cut_last = {s[1] for s in SETUPS}
for idb in (cam, camd):
    for fc in iter_fcurves(idb.animation_data.action):
        for kp in fc.keyframe_points:
            if int(kp.co.x) in cut_last: kp.interpolation = 'CONSTANT'
# labels face the camera
for t in LABELS:
    c = t.constraints.new('TRACK_TO'); c.target = cam; c.track_axis = 'TRACK_Z'; c.up_axis = 'UP_Y'
covered = sorted(f for s in SETUPS for f in range(s[0], s[1] + 1))
missing = [f for f in range(1, FEND + 1) if f not in set(covered)]
print('CAMERA_DONE setups', len(SETUPS), 'missing frames', missing[:10], len(missing))
