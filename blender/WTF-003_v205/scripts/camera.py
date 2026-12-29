# exec'd from film.py: the one camera. Shots are PCHIP paths; set changes happen inside whip-pans (WL frames out, WL in, motion blur):
# the frames before a whip frame W pan away fast, the frames from W on arrive with the same pan direction, so no frame mixes two sets.
camd = bpy.data.cameras.new('FilmCam'); cam = OB.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.02; camd.clip_end = 400
camd.dof.use_dof = True; cam.rotation_mode = 'QUATERNION'
CK = []
KO = 8      # key offset from a whip frame (camera paths as in v201); the pan itself lasts WL frames
def ck(f, loc, tgt, lens, fs=8.0): CK.append((f, V(loc), V(tgt), lens, fs))
def basis(rig, root, f):
    sc.frame_set(f); vl.update()
    Mh = rig.matrix_world @ rig.pose.bones[P + 'Head'].matrix
    R = root.matrix_world.to_3x3()
    fr = (R @ V((1, 0, 0))).normalized(); up = (R @ V((0, 0, 1))).normalized(); rt = (R @ V((0, -1, 0))).normalized()
    return Mh.translation + up * 0.075 + fr * 0.08, fr, rt, up
def around(rig, root, f, az, el, dist, look=V(), dz=0.0):
    c, fr, rt, up = basis(rig, root, f)
    d = (fr * math.cos(math.radians(az)) + rt * math.sin(math.radians(az))) * math.cos(math.radians(el)) + up * math.sin(math.radians(el))
    return c + d * dist + V((0, 0, dz)), c + look
def face(rig, root, f): return basis(rig, root, f)[0]
LS = LAST_ST.location.copy()
# ---------------------------------------------------------------- S1 (1-215) hook: macro on the pinch + taut thread, up to SECOND,
# along to MAIN's sleeping face, the card pops over his head
# hook (client rule: moving 3D shot with a character, push-in): SECOND bent over the field pulling the last stitch, push in
ck(1, V((-0.78, 0.78, 1.78)), V((0.18, 0.38, 1.34)), 35, 8)
ck(40, V((-0.58, 0.64, 1.70)), V((0.20, 0.36, 1.36)), 38, 8)
sc.frame_set(60); vl.update(); SF = face(SRIG, SR, 60)
ck(62, SF + V((-0.45, -0.30, 0.02)), SF + V((0.0, 0.0, -0.06)), 40, 8)
MF86 = face(MRIG, MR, 86)
ck(86, MF86 + V((-0.50, -0.30, 0.55)), MF86 + V((0.05, -0.15, 0.0)), 34, 8)
MF = face(MRIG, MR, 110)
ck(108, MF + V((-0.42, -0.10, 0.62)), MF + V((0.10, -0.12, -0.08)), 30, 8)
# 1 s crash flashback (after a car accident): low dolly past MAIN's red car buried in the flank of the blue car
ck(WH['cr1'] + KO, CR + V((-3.9, -3.3, 0.85)), CR + V((-0.2, 0.3, 0.75)), 30, 8)
ck(WH['cr2'] - KO, CR + V((-1.2, -4.1, 0.70)), CR + V((0.4, 0.4, 0.70)), 32, 8)
ck(WH['cr2'] + KO, MF + V((-0.42, -0.10, 0.62)), MF + V((0.10, -0.12, -0.08)), 30, 8)
# S2 (216-277): SECOND opens his palms (medium across the table), then down to the empty slot on the tray (pulse)
ck(222, V((-0.95, INC_Y - 0.75, 1.62)), V((SX - 0.05, INC_Y, 1.30)), 28, 8)
ck(WH['s3'] - KO, V((-0.90, INC_Y - 0.70, 1.60)), V((SX - 0.05, INC_Y, 1.32)), 29, 8)
# ---------------------------------------------------------------- S3 slice (278-467)
CL = SCL_POS.copy()
RINGS = SCL.matrix_world @ V((0.0, -0.135, 0.0))
ck(WH['s3'] + KO, CL + V((0.20, -0.95, 0.30)), CL + V((0.0, 0.0, 0.0)), 34, 9)
ck(320, CL + V((0.05, -0.80, 0.22)), CL, 36, 9)
ck(WH['ins'] - KO, CL + V((-0.05, -0.62, 0.15)), (CL + RINGS) / 2, 38, 10)
# insert (f358-463, "inside his body"): MAIN asleep under the drape, the camera glides from his face down to the sutured abdomen
MFi = face(MRIG, MR, 380)
ck(WH['ins'] + KO, MFi + V((-0.48, -0.20, 0.58)), MFi + V((0.06, -0.14, -0.06)), 36, 8)
ck(420, MFi + V((-0.55, -0.42, 0.62)), (MFi + LS) / 2 + V((0, 0, -0.02)), 34, 8)
ck(WH['s4'] - KO, LS + V((-0.42, -0.10, 0.46)), LS + V((0.02, 0.05, 0.0)), 36, 9)
# ---------------------------------------------------------------- S4 ward, recovered (468-575)
l, t = around(MRIG, MR, WH['s4'] + KO, 40, 8, 0.70); ck(WH['s4'] + KO, l, t, 32, 8)
l, t = around(MRIG, MR, 505, 20, 10, 0.80, look=V((0, 0.05, -0.05))); ck(505, l, t, 32, 8)
sc.frame_set(540); vl.update(); LH = IKM['L'][0].matrix_world.translation.copy(); F4 = face(MRIG, MR, 540)
ck(540, (LH + F4) / 2 + V((0.55, -1.05, 0.45)), (LH + F4) / 2 + V((0, 0, -0.03)), 28, 8)
l, t = around(MRIG, MR, WH['s5'] - KO, -20, 14, 0.95, look=V((0, 0.10, -0.10))); ck(WH['s5'] - KO, l, t, 30, 8)
# ---------------------------------------------------------------- S5/S6 kitchen (576-716): MAIN behind the island, the mug (logo to camera)
ck(WH['s5'] + KO, KIT + V((0.35, -2.10, 1.45)), KIT + V((0.0, -0.10, 1.20)), 30, 8)
ck(620, KIT + V((-0.20, -1.55, 1.38)), KIT + V((-0.08, -0.15, 1.22)), 32, 8)
ck(655, KIT + V((0.25, -1.35, 1.32)), KIT + V((-0.05, -0.12, 1.18)), 32, 8)
sc.frame_set(PAT0 + 18); vl.update(); BP, _fr = belly_pt()
FP6 = face(MRIG, MR, PAT0 + 18)
ck(WH['s6s'] - KO - 14, BP + V((0.30, -1.05, 0.30)), (BP * 0.6 + FP6 * 0.4), 32, 8)   # was PAT0+10 = f718, after the whip
ck(WH['s6s'] - KO, BP + V((0.22, -0.92, 0.26)), (BP * 0.6 + FP6 * 0.4), 34, 8)
# slice again, LOW angle orbit (724-828): the clamp beside the coils, the crack, then the coils
ck(WH['s6s'] + KO, CL + V((0.55, -0.70, -0.08)), CL, 34, 9)
ck(770, CL + V((0.22, -0.52, 0.02)), CL, 38, 10)
ck(800, CL + V((-0.10, -0.48, 0.08)), CL, 38, 10)
ck(WH['s7'] - KO, SEC + V((0.35, -1.55, 0.85)), SEC + V((-0.10, 0.10, 0.70)), 32, 8)
# ---------------------------------------------------------------- S7 kitchen at 54, pain (832-967)
ck(WH['s7'] + KO, KIT + V((-0.55, -1.95, 1.32)), KIT + V((0.0, -0.05, 1.15)), 30, 8)
ck(868, KIT + V((-0.32, -1.40, 1.25)), KIT + V((0.0, -0.08, 1.10)), 32, 8)
F7 = face(MRIG, MR, 899)
ck(899, F7 + V((0.06, -0.62, 0.02)), F7 + V((0, 0, 0.04)), 36, 8)
sc.frame_set(935); vl.update(); BP7, _ = belly_pt(fwd=0.14)
ck(935, BP7 + V((0.14, -0.62, 0.10)), BP7, 36, 8)
ck(WH['s8'] - KO, BP7 + V((0.22, -0.75, 0.20)), (BP7 + F7) / 2, 32, 8)
# ---------------------------------------------------------------- S8 OR scanner (975-1052): from the foot of the table, the gantry rolls over
# his abdomen (laser line); OLDER watches at the head end
ck(WH['s8'] + KO, V((0.30, -1.75, 1.95)), V((0.0, 0.55, 1.10)), 26, 8)
ck(1012, V((0.05, -1.55, 1.90)), V((0.0, 0.50, 1.12)), 27, 11)
ck(WH['s9'] - KO, V((-0.25, -1.30, 1.82)), V((0.0, 0.45, 1.15)), 28, 8)
# S9 (1057-1146): front-left of the boom monitor (clear of the parked gantry ring, y > 0.85): OLDER in profile at right, the X-ray builds
BC = V((1.02, 0.78, 1.78))
ck(WH['s9'] + KO, V((-0.12, 1.12, 1.86)), (BC + face(ORIG, OR_, 1066)) / 2, 26, 11)
ck(1100, V((0.05, 1.04, 1.84)), BC * 0.75 + face(ORIG, OR_, 1100) * 0.25, 28, 11)
ck(WH['s9s'] - KO, V((0.22, 0.98, 1.82)), BC, 32, 11)
# slice: the broken clamp macro (1154-1308)
ck(WH['s9s'] + KO, CL + V((0.38, -0.62, 0.22)), CL, 36, 9)
ck(1200, CL + V((0.14, -0.46, 0.12)), CL, 38, 10)
ck(1250, CL + V((-0.18, -0.52, 0.18)), CL, 38, 10)
ck(WH['s10'] - KO, CL + V((-0.35, -0.72, 0.30)), CL, 34, 9)
# ---------------------------------------------------------------- S10 surgery 2016 (1316-1476): high wide with the racing clock, dish
ck(WH['s10'] + KO, V((1.70, -1.30, 2.30)), V((-0.40, 0.35, 1.25)), 22, 8)
ck(1360, V((1.75, -0.45, 2.25)), V((-0.70, 0.45, 1.45)), 22, 8)
ck(1430, DISH.location + V((0.30, -0.44, 0.32)), DISH.location + V((0, 0, 0.03)), 38, 9)
ck(1452, DISH.location + V((0.26, -0.40, 0.28)), DISH.location + V((0, 0, 0.02)), 40, 9)
OF10 = face(ORIG, OR_, 1468)
ck(WH['s11'] - KO, DISH.location + V((0.40, -0.55, 0.55)), (OF10 + DISH.location) / 2, 30, 8)
# ---------------------------------------------------------------- S11 ward at 54 (1481-1662): the dish on the bedside table + logo
l, t = around(MRIG, MR, WH['s11'] + KO, 12, 14, 0.80); ck(WH['s11'] + KO, l, t, 32, 8)
BTC = DISH2.location.copy() if BT else WARD + V((0, 5.5, 0.7))
F11, fr11, rt11, up11 = basis(MRIG, MR, 1530)
MID = F11 * 0.55 + BTC * 0.45
l, t = around(MRIG, MR, 1530, -6, 12, 0.85); ck(1530, l, t, 32, 8)
ck(1566, BTC + V((0.90, -0.75, 0.55)), BTC * 0.6 + F11 * 0.4, 28, 8)
ck(1605, BTC + V((0.75, -0.55, 0.40)), BTC + V((0, 0, 0.05)), 32, 8)
l, t = around(MRIG, MR, 1640, 8, 12, 0.85); ck(1640, l, t, 32, 8)
l, t = around(MRIG, MR, WH['s11b'] - KO, 14, 14, 0.90); ck(WH['s11b'] - KO, l, t, 32, 8)
# ---------------------------------------------------------------- 1998 loop (1670-1860): stitch again, the whole clamp in its slot,
# end on the frame-1 composition
ck(WH['s11b'] + KO, LS + V((-0.22, -0.16, 0.08)), LS + V((0.02, 0.0, 0.015)), 44, 11)
SF2 = face(SRIG, SR, 1722)
ck(1722, SF2 + V((-0.45, -0.30, 0.02)), SF2 + V((0.0, 0.0, -0.06)), 40, 8)
MF2 = face(MRIG, MR, 1810)
ck(1810, MF2 + V((-0.46, -0.12, 0.64)), MF2 + V((0.10, -0.12, -0.08)), 30, 8)
ck(FEND, MF2 + V((-0.34, -0.09, 0.47)), MF2 + V((0.06, -0.10, -0.06)), 40, 8)   # end on MAIN asleep, camera pushing in (client rule)

WHIPS = sorted(WH.values())
def key_camera():
    ks = sorted(CK, key=lambda k: k[0]); prev = None
    bounds = [1] + WHIPS + [FEND + 1]
    for si in range(len(bounds) - 1):
        a, b = bounds[si], bounds[si + 1] - 1
        seg = [k for k in ks if a <= k[0] <= b]
        seg = [k for i_, k in enumerate(seg) if i_ == 0 or k[0] != seg[i_ - 1][0]]   # one key per frame
        fr = [k[0] for k in seg]
        if len(fr) == 1: seg = [seg[0], seg[0]]; fr = [fr[0], fr[0] + 1]
        ch = [pchip(fr, [k[1][i] for k in seg]) for i in range(3)]; ct = [pchip(fr, [k[2][i] for k in seg]) for i in range(3)]
        cl = pchip(fr, [k[3] for k in seg]); cf = pchip(fr, [k[4] for k in seg])
        for f in range(a, b + 1):
            ff = min(max(f, fr[0]), fr[-1])
            loc = V([c(ff) for c in ch]); tgt = V([c(ff) for c in ct])
            q = (tgt - loc).to_track_quat('-Z', 'Y')
            yaw = 0.0
            if False:                                    # arriving straight on the subject (director: no pan onto bare walls)
                t_ = (a + WL - f) / WL; yaw = 80.0 * t_ ** 2
            if si < len(bounds) - 2 and f > b - WL:      # leaving: pan out to -80 deg
                t_ = (f - (b - WL)) / WL; yaw = -80.0 * t_ ** 2
            if yaw: q = Quaternion((0, 0, 1), math.radians(yaw)) @ q
            if prev is not None and q.dot(prev) < 0: q.negate()
            prev = q
            cam.location = loc; cam.rotation_quaternion = q; camd.lens = cl(ff)
            camd.dof.focus_distance = max(0.1, (tgt - loc).length); camd.dof.aperture_fstop = max(5.6, cf(ff))
            cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
            camd.keyframe_insert('lens', frame=f); camd.dof.keyframe_insert('focus_distance', frame=f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
    for idb in (cam, camd):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT' if int(round(k.co.x)) + 1 in WHIPS else 'LINEAR'
key_camera()
print('WHIPS', WHIPS)


for l_ in [o for o in OB if o.type == 'LIGHT']:
    l_.visible_camera = False
# ---- render settings (final package) ; the preview script overrides resolution/samples
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = FEND
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6
sc.cycles.transparent_max_bounces = 12; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
r.use_persistent_data = False; r.use_simplify = True; r.simplify_subdivision_render = 2
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = 'START'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.filepath = '//render/WTF003_####'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.0
VO_P = os.path.join(HERE, '..', 'WTF-003_v205_VO.mp3')
if not sc.sequence_editor: sc.sequence_editor_create()
sc.sequence_editor.strips.new_sound('VO', os.path.abspath(VO_P), 1, 1)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT)
