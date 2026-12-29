# exec'd from film.py: the one camera. Keys (frame, loc, target, lens, f-stop), PCHIP inside a segment; keys <=4 f apart = a hard
# reframe at a portal (the monitor shows the matching stage still), then render settings and save.
if 'FilmCam' in OB:
    cam = OB['FilmCam']; camd = cam.data
else:
    camd = bpy.data.cameras.new('FilmCam'); cam = OB.new('FilmCam', camd); sc.collection.objects.link(cam)
sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.01; camd.clip_end = 400
camd.dof.use_dof = True; cam.rotation_mode = 'QUATERNION'
CK = []
def ck(f, loc, tgt, lens, fs=8.0): CK.append((f, V(loc), V(tgt), lens, fs))
def head_basis(f):
    sc.frame_set(f); vl.update()
    Mh = MRIG.matrix_world @ MRIG.pose.bones[P + 'Head'].matrix
    Rr = MR.matrix_world.to_3x3()
    fr = (Rr @ V((1, 0, 0))).normalized(); up = (Rr @ V((0, 0, 1))).normalized(); rt = (Rr @ V((0, -1, 0))).normalized()
    return Mh.translation + fr * 0.085 + up * 0.075, fr, rt, up
def around(f, az, el, dist, look=V()):
    c, fr, rt, up = head_basis(f)
    d = (fr * math.cos(math.radians(az)) + rt * math.sin(math.radians(az))) * math.cos(math.radians(el)) + up * math.sin(math.radians(el))
    return c + d * dist, c + look
def screen_fill(screen, lens):
    sc.frame_set(1); vl.update(); Mw = screen.matrix_world; pl = screen.data.polygons[0]
    c = Mw @ pl.center; n = (Mw.to_3x3() @ pl.normal).normalized()
    if n.dot(V((0, 0.5, 1.2)) - c) < 0: n = -n
    return c + n * (0.853 * lens / 36.0), c
def st(focus, dist, az, el=0.0):
    f_ = V(focus); a = math.radians(az); e = math.radians(el)
    return f_ + V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * dist, f_
def wpos(o, f):
    sc.frame_set(f); vl.update(); return o.matrix_world.translation.copy()
# ---------------------------------------------------------------- S1 hook + scan (OR, MAIN flat, swollen), S2 the X-ray monitor
ck(1, (0.98, -0.52, 1.90), (0.0, 0.45, 1.14), 26)          # hook: dynamic push-in on MAIN + the scanner sweeping his belly
ck(60, (0.74, -0.18, 1.70), (0.0, 0.48, 1.15), 29)
ck(110, (0.58, -0.12, 1.56), (0.0, 0.62, 1.14), 32)
ck(150, (0.52, -0.02, 1.62), (0.02, 0.74, 1.15), 32)         # his face: eyes wide on "discovered"
ck(196, (0.20, -0.32, 1.66), (0.86, 0.92, 1.66), 25)         # "a large mass": the X-ray ON THE MONITOR in the room, OLDER beside it
ck(240, (0.26, 0.10, 1.74), (0.62, 1.18, 1.62), 28)          # then OLDER reacts (monitor still at the frame edge)
ck(275, (0.22, 0.24, 1.78), (0.74, 1.04, 1.66), 28)
PL_, PT_ = screen_fill(BOOM_S, 30)
ck(314, PL_ + (PL_ - PT_).normalized() * 0.55 + V((0, -0.06, 0)), PT_, 30)   # the screen fills the frame only in the last ~0.8 s
ck(P_IN, PL_, PT_, 30)
# ---------------------------------------------------------------- stage (portal in at 367)
MOUTH = OES[0]; NECKW = V((OES[3].x, PL_Y, OES[3].z))
l, t = st((0.02, PL_Y, 1.25), 1.40, 0, 0); ck(P_IN + 1, l, t, 28)
l, t = st(MOUTH + V((0.02, 0, -0.02)), 0.62, 16, 6); ck(413, l, t, 32)
l, t = st(NECKW, 0.50, 10, 4); ck(458, l, t, 32)
l, t = st(V((OES[-2].x, PL_Y, OES[-2].z - 0.04)), 0.50, 6, 6); ck(500, l, t, 32)
l, t = st(PC, 0.34, 8, 4); ck(533, l, t, 35, 9)
l, t = st(PC, 0.25, -12, 10); ck(600, l, t, 35, 10)
UL0 = ULC[0].location if ULC else PC
# v204 cutaway 1 (director: break the 4.5 s stomach stretch): OLDER watching the scope view on the monitor, then back to the stage
ck(602, (0.40, 0.02, 1.92), (0.80, 1.10, 1.62), 26); ck(656, (0.30, 0.12, 1.90), (0.78, 1.12, 1.60), 28)
l, t = st(PC, 0.22, -4, 8); ck(659, l, t, 35, 10)
l, t = st(UL0, 0.17, 0, 2); ck(690, l, t, 40, 11)
l, t = st(PC, 0.30, 12, 4); ck(752, l, t, 35, 10)
l, t = st(V((0.04, PL_Y + 0.04, (SP0.z + HEADP.z) / 2 + 0.02)), 1.20, 16, 6); ck(800, l, t, 30)   # v204: whole figure, his face in frame
l, t = st(V((0.05, PL_Y + 0.04, (SP0.z + HEADP.z) / 2)), 1.05, 22, 5); ck(850, l, t, 30)
l, t = st(PC, 0.32, 10, 4); ck(905, l, t, 35, 10)
TIPE = wpos(TIP, 1000)
l, t = st(TIPE, 0.14, 2, 4); ck(940, l, t, 40, 11)
# v204 cutaway 2: OLDER watches the forceps open on the monitor
ck(944, (0.46, 0.10, 1.94), (0.84, 1.06, 1.62), 27); ck(998, (0.36, 0.18, 1.90), (0.80, 1.10, 1.60), 29)
l, t = st(TIPE, 0.13, 2, 4); ck(1001, l, t, 40, 11)
l, t = st(TIPE, 0.11, -4, 6); ck(1019, l, t, 40, 11)
for f, d_, az in ((1062, 0.20, 6), (1102, 0.26, 10), (1142, 0.32, 14)):
    l, t = st(wpos(GK, f), d_, az, 4); ck(f, l, t, 35, 9)
l, t = st(MOUTH + V((0.06, 0, 0.02)), 0.55, 20, 6); ck(1180, l, t, 30)
l, t = st(MOUTH + V((0.12, 0, 0.04)), 0.70, 24, 8); ck(P_OUT, l, t, 30)
# ---------------------------------------------------------------- OR payoff (portal out at 1217): monitor -> tray -> MAIN
ck(P_OUT + 1, PL_, PT_, 30)
ck(1240, (0.78, 0.02, 1.86), (0.25, 0.45, 1.40), 27)
ck(1264, (0.10, -1.05, 1.95), (-0.10, 0.30, 1.40), 26)
ck(1300, (-0.62, -1.75, 1.72), (-0.95, -0.40, 1.28), 26, 9)
ck(1345, (-0.95, -0.62, 1.62), (-0.95, -0.56, 1.07), 24, 10)
ck(1395, (-0.94, -0.61, 1.60), (-0.94, -0.555, 1.07), 25, 10)
ck(1428, (-0.98, -1.34, 1.60), (-1.36, -0.50, 1.34), 28, 9)
ck(1475, (-0.95, -0.55, 1.62), (-0.05, 0.42, 1.30), 28)
ck(1530, (-0.92, -0.30, 1.56), (0.0, 0.46, 1.26), 29)
sc.frame_set(1610); vl.update()
HANDW = MRIG.matrix_world @ MRIG.pose.bones[P + 'Spine'].head; FACEW = head_basis(1610)[0]
MIDW = (HANDW + FACEW) / 2; print('END AIM', tuple(HANDW), tuple(FACEW))
ck(1585, MIDW + V((-0.70, -0.62, 0.20)).normalized() * 1.00, MIDW, 28)
ck(FEND, FACEW + V((-0.74, -0.52, 0.18)).normalized() * 0.92, FACEW + V((0, 0, -0.03)), 55)   # v203: close-up at 55 mm (checklist)   # v202: slow push onto his relieved face

def key_camera():
    ks = sorted(CK, key=lambda k: k[0]); prev = None; cuts = set()
    segs = [[ks[0]]]
    for k in ks[1:]:
        if 1 <= k[0] - segs[-1][-1][0] <= 4: segs.append([k])
        else: segs[-1].append(k)
    for si, seg in enumerate(segs):
        fr = [k[0] for k in seg]
        a = fr[0] if si > 0 else 1
        b = segs[si + 1][0][0] - 1 if si + 1 < len(segs) else FEND
        if len(fr) == 1: fr, seg = [fr[0], fr[0] + 1], [seg[0], seg[0]]
        ch = [pchip(fr, [k[1][i] for k in seg]) for i in range(3)]; ct = [pchip(fr, [k[2][i] for k in seg]) for i in range(3)]
        cl = pchip(fr, [k[3] for k in seg]); cf = pchip(fr, [k[4] for k in seg])
        for f in range(a, b + 1):
            loc = V([c(min(f, fr[-1])) for c in ch]); tgt = V([c(min(f, fr[-1])) for c in ct])
            q = (tgt - loc).to_track_quat('-Z', 'Y')
            if prev is not None and q.dot(prev) < 0: q.negate()
            prev = q
            cam.location = loc; cam.rotation_quaternion = q; camd.lens = cl(min(f, fr[-1]))
            camd.dof.focus_distance = max(0.05, (tgt - loc).length); camd.dof.aperture_fstop = max(8.0, cf(min(f, fr[-1])))
            cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
            camd.keyframe_insert('lens', frame=f); camd.dof.keyframe_insert('focus_distance', frame=f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
        cuts.add(b)
    for idb in (cam, camd):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT' if int(round(k.co.x)) in cuts else 'LINEAR'
    return cuts
CUTS = key_camera(); sc['cuts'] = sorted(CUTS)
print('CAMERA_CUTS', sorted(CUTS))
# ---- render settings (final package)
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = FEND
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6
sc.cycles.transparent_max_bounces = 12; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
r.use_persistent_data = False; r.use_simplify = True; r.simplify_subdivision_render = 2
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = 'START'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.filepath = '//render/WTF006_####'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.0
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT)
