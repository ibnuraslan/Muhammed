# exec'd last. ONE camera on a PCHIP path through the plan's framings, keyed every frame, level horizon (world up), no DOF.
# A waypoint position/target is a fixed point, or (object_name, dx, dy, dz) = that object's world position at that frame + offset.
camd = bpy.data.cameras.new('FilmCam'); CAM = bpy.data.objects.new('FilmCam', camd); sc.collection.objects.link(CAM); sc.camera = CAM
camd.clip_start = 0.0015; camd.clip_end = 40; camd.sensor_width = 36; camd.dof.use_dof = False
POSCACHE = {}
def opos(name, f):
    k = (name, f)
    if k not in POSCACHE:
        sc.frame_set(f); vl.update(); POSCACHE[k] = OB[name].matrix_world.translation.copy()
    return POSCACHE[k]
def res(spec, f):
    if isinstance(spec[0], str):
        n, a, b, c = spec; return opos(n, f) + V((a, b, c))
    return V(spec)
EYEP = tuple(EYE + V((0, 0, -0.02))); EYEE = tuple(EYE + V((0, 0, 0.005))); EYEW = tuple(EYE_W + V((0, 0, -0.005))); EYEI = tuple(EYE_I + V((0, 0, -0.005)))
AH = 'CatA_HeadX'; AB = 'CatA_BODY'; BB = 'CatB_BODY'; SPB = 'Spider_BODY'
WP = [
    # S1 hook: the caterpillar crawling on the web in front, MAIN's face behind the magnifier; push into macro
    (1, (0.012, -0.085, 1.385), (-0.004, 0.18, 1.50), 22),
    (40, (0.010, -0.075, 1.392), (AB, 0.0, 0.05, 0.03), 22),
    (90, (AB, 0.024, -0.040, 0.004), (AB, 0.0, 0.0, 0.006), 26),
    # S2 chewing through the silk (snap f193)
    (140, (AB, 0.017, -0.022, 0.026), (AH, 0.0, 0.0, 0.002), 40),
    (200, (AB, 0.012, -0.021, 0.030), (AH, 0.0, 0.0, 0.002), 42),
    # S3 reaches the trapped fly and feeds (f293-345)
    (262, (AB, -0.022, -0.036, 0.030), (AH, 0.0, 0.0, 0.004), 32),
    (345, (AB, -0.016, -0.032, 0.034), (AH, 0.0, 0.0, 0.004), 34),
    # S4 the spider comes down: low angle past the case up at the spider
    (360, (AB, 0.026, -0.042, 0.000), (SPB, 0.0, 0.0, -0.004), 24),
    (442, (AB, 0.020, -0.034, 0.006), (SPB, 0.0, 0.0, -0.006), 26),
    # whip to MAIN, wary
    (446, (0.31, -0.15, 1.60), EYEW, 42),
    (503, (0.28, -0.12, 1.60), EYEW, 44),
    # S5 builds the casing: orbit around A while the sleeve grows
    (507, (AB, -0.034, -0.030, 0.016), (AB, 0.0, 0.0, 0.010), 32),
    (565, (AB, 0.000, -0.044, 0.022), (AB, 0.0, 0.0, 0.012), 32),
    (625, (AB, 0.032, -0.032, 0.026), (AB, 0.0, 0.0, 0.014), 32),
    # S6 the pick-up and the attach (heads f710), then the slide along the case: wings f750, legs f782
    (672, (AB, 0.030, -0.034, 0.030), (AB, 0.002, -0.003, 0.018), 32),
    (712, (AB, 0.010, -0.040, 0.020), (AB, 0.0, -0.005, 0.010), 34),
    (745, (AB, 0.014, -0.030, 0.008), (AB, 0.0, -0.004, 0.004), 40),
    (796, (AB, -0.016, -0.030, -0.004), (AB, 0.0, -0.004, -0.004), 40),
    # MAIN impressed
    (800, (-0.31, -0.15, 1.59), EYEI, 42),
    (914, (-0.28, -0.12, 1.59), EYEI, 44),
    # S7 the spider inspects the "pile of victims" and leaves
    (918, (AB, 0.056, -0.030, -0.004), (AB, 0.0, 0.0, -0.004), 32),
    (1000, (AB, 0.052, -0.034, -0.002), (AB, 0.0, 0.0, -0.001), 32),
    (1084, (AB, 0.048, -0.036, 0.000), (AB, 0.0, 0.0, 0.000), 33),
    # S8 wide web, the moth hits it (f1231), A goes to feed
    (1088, (AB, 0.060, -0.040, 0.012), (AB, 0.006, 0.0, 0.008), 30),
    (1228, (AB, 0.062, -0.044, 0.016), (AB, 0.010, 0.0, 0.012), 30),
    (1262, (AB, 0.020, -0.075, 0.030), (AB, 0.010, 0.0, 0.016), 28),
    (1314, (AB, 0.024, -0.060, 0.030), (AB, 0.012, 0.0, 0.016), 30),
    # S9 B arrives, standoff, heads rise
    (1318, (AB, 0.034, -0.042, 0.014), (AB, 0.012, 0.0, 0.004), 30),
    (1372, (AB, 0.040, -0.034, 0.012), (AB, 0.018, 0.0, 0.003), 32),
    (1420, (AB, 0.040, -0.028, 0.010), (AB, 0.021, 0.0, 0.002), 34),
    (1478, (AB, 0.036, -0.024, 0.009), (AB, 0.019, 0.0, 0.003), 36),
    # S10 lunge + tumble (whip), aftermath
    (1490, (AB, 0.036, -0.026, 0.008), (AB, 0.017, 0.0, 0.002), 36),
    (1503, (AB, -0.012, -0.040, 0.022), (AB, 0.010, 0.0, 0.002), 30),
    (1530, (AB, 0.026, -0.030, 0.012), (AB, 0.009, 0.0, 0.002), 34),
    # MAIN aghast, head shake, push-in to the end (credits overlay f1581-1700 in post)
    (1534, (0.33, -0.16, 1.56), EYEP, 36),
    (1620, (0.29, -0.13, 1.565), EYEE, 38),
    (FEND, (0.24, -0.10, 1.565), EYEE, 41),
]
fs = [w[0] for w in WP]
PP = [res(w[1], w[0]) for w in WP]; TT = [res(w[2], w[0]) for w in WP]
sc.frame_set(1)
fpx = [pchip(fs, [p[i] for p in PP]) for i in range(3)]; ftx = [pchip(fs, [t[i] for t in TT]) for i in range(3)]
flen = pchip(fs, [w[3] for w in WP])
for f in range(1, FEND + 1):
    p = V([g(f) for g in fpx]); t = V([g(f) for g in ftx])
    q = (t - p).to_track_quat('-Z', 'Y')
    CAM.location = p; CAM.rotation_mode = 'QUATERNION'; CAM.rotation_quaternion = q; camd.lens = flen(f)
    CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_quaternion', frame=f); camd.keyframe_insert('lens', frame=f)
set_interp(CAM, 'LINEAR'); set_interp(camd, 'LINEAR')
# ---- render settings (final package) + look
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
sc.cycles.samples = 64; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6
sc.cycles.transparent_max_bounces = 12; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
r.use_motion_blur = True; r.motion_blur_shutter = 0.3
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.5
# style-gate S-curve (display curve, applies to every render of this file)
vs = sc.view_settings; vs.use_curve_mapping = True; cmap = vs.curve_mapping; cv = cmap.curves[3]
cv.points.new(0.25, 0.185); cv.points.new(0.75, 0.855); cmap.update()
r.image_settings.file_format = 'PNG'; sc.render.filepath = '//render/WTF013_####.png'
print('CAMERA_DONE')
