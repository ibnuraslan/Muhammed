# exec'd last. ONE camera, cut into shots (hard cuts): human-scale MAIN shots and separate macro close-ups (depth of field), keyed every frame.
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
AH = 'CatA_HeadX'; AB = 'CatA_BODY'; BB = 'CatB_BODY'; SPB = 'Spider_BODY'; ET = 'EyeTgt'
HUB = tuple(W0)
def res2(spec, f):
    if spec[0] == 'MIX':       # ('MIX', obj, fixed_point, t): between an object and a fixed point
        _, n, pt, t = spec; return opos(n, f).lerp(V(pt), t)
    return res(spec, f)
LENS = tuple(LC)
ML = 55.0                    # macro lens (director: separate close-ups, shallow depth of field, web + leaves only)
def M(f, cam, tgt, lens_old):
    """macro waypoint from the v202 framing: same view direction and framing, longer lens, camera pulled back to match"""
    c = res2(cam, f); t = res2(tgt, f); return (f, t + (c - t) * (ML / lens_old), t, ML, 'macro')
def H(f, cam, tgt, lens):    # human-scale MAIN shot
    return (f, res2(cam, f), res2(tgt, f), lens, 'main')
SHOTS = [
  # S1 hook: MAIN at the bush, leaning over the clamped magnifier; the small web with its dew beside his face (true scale), push-in
  (1, 58, [H(1, (1.02, -0.62, 1.70), ('MIX', ET, HUB, 0.42), 50), H(58, (0.90, -0.54, 1.68), ('MIX', ET, HUB, 0.40), 50)]),
  # S1b-S3 macro: crawling, chewing through the silk (snap f193), the trapped fly eaten
  (59, 351, [M(59, (AB, 0.024, -0.040, 0.004), (AB, 0.0, 0.0, 0.006), 26), M(140, (AB, 0.017, -0.022, 0.026), (AH, 0.0, 0.0, 0.002), 40),
             M(200, (AB, 0.012, -0.021, 0.030), (AH, 0.0, 0.0, 0.002), 42), M(262, (AB, -0.022, -0.036, 0.030), (AH, 0.0, 0.0, 0.004), 32),
             M(351, (AB, -0.016, -0.032, 0.034), (AH, 0.0, 0.0, 0.004), 34)]),
  # S4 macro: the spider walks in from above, low angle past the case
  (352, 445, [M(352, (AB, 0.026, -0.042, 0.000), (AB, 0.0, 0.0, 0.020), 24), M(400, (AB, 0.024, -0.040, 0.002), (SPB, 0.0, 0.0, -0.004), 24),
              M(445, (AB, 0.020, -0.034, 0.006), (SPB, 0.0, 0.0, -0.006), 26)]),
  # C1 MAIN startled (v204: eye level, a little below, face lit; he jolts back from the lens)
  (446, 506, [H(446, (0.40, -0.24, 1.55), (ET, 0.0, 0.0, -0.01), 50), H(506, (0.34, -0.19, 1.56), (ET, 0.0, 0.0, -0.01), 54)]),
  # S5 + S6 macro: builds the casing, the pick-up and attach (heads f710), slide along wings f750 / legs f782
  (507, 799, [M(507, (AB, -0.034, -0.030, 0.016), (AB, 0.0, 0.0, 0.010), 32), M(565, (AB, 0.000, -0.044, 0.022), (AB, 0.0, 0.0, 0.012), 32),
              M(625, (AB, 0.032, -0.032, 0.026), (AB, 0.0, 0.0, 0.014), 32), M(672, (AB, 0.030, -0.034, 0.030), (AB, 0.002, -0.003, 0.018), 32),
              M(712, (AB, 0.010, -0.040, 0.020), (AB, 0.0, -0.005, 0.010), 34), M(745, (AB, 0.014, -0.030, 0.008), (AB, 0.0, -0.004, 0.004), 40),
              M(799, (AB, -0.016, -0.030, -0.004), (AB, 0.0, -0.004, -0.004), 40)]),
  # C2 MAIN leans in to the magnifier: near profile from his left, the lens and his eye in frame
  (800, 915, [H(800, (0.50, 0.00, 1.52), ('MIX', ET, LENS, 0.35), 42), H(860, (0.44, 0.01, 1.50), ('MIX', ET, LENS, 0.50), 42),
              H(915, (0.40, 0.02, 1.50), ('MIX', ET, LENS, 0.50), 45)]),
  # S7 macro: disguised among the victims; chews, the spider comes down, taps, turns away
  (916, 1087, [M(916, (AB, 0.056, -0.030, -0.004), (AB, 0.0, 0.0, -0.004), 32), M(1000, (AB, 0.052, -0.034, -0.002), (AB, 0.0, 0.0, 0.000), 32),
               M(1087, (AB, 0.046, -0.036, 0.004), (AB, 0.0, 0.0, 0.004), 34)]),
  # C3 MAIN points at the web: medium shot from the front-left, his hand and the web in frame
  (1088, 1161, [H(1088, (0.52, -0.50, 1.46), ('MIX', ET, HUB, 0.50), 38), H(1161, (0.46, -0.44, 1.47), ('MIX', ET, HUB, 0.48), 40)]),
  # S8 macro: it chews on, the moth flies in and sticks (f1231), it crawls over and bites
  (1162, 1316, [M(1162, (AB, 0.050, -0.040, 0.012), (AB, 0.006, 0.0, 0.010), 30), M(1228, (AB, 0.060, -0.044, 0.016), (AB, 0.010, 0.0, 0.012), 30),
                M(1262, (AB, 0.024, -0.070, 0.030), (AB, 0.010, 0.0, 0.016), 28), M(1316, (AB, 0.024, -0.058, 0.030), (AB, 0.012, 0.0, 0.016), 30)]),
  # S9 + S10 macro: B arrives, standoff, the bite shown close
  (1317, 1561, [M(1317, (AB, 0.034, -0.042, 0.014), (AB, 0.012, 0.0, 0.004), 30), M(1372, (AB, 0.040, -0.034, 0.012), (AB, 0.018, 0.0, 0.003), 32),
                M(1420, (AB, 0.040, -0.028, 0.010), (AB, 0.021, 0.0, 0.002), 34), M(1478, (AB, 0.036, -0.024, 0.009), (AB, 0.019, 0.0, 0.003), 36),
                M(1500, (AB, 0.030, -0.024, 0.010), (AB, 0.020, 0.0, 0.002), 44), M(1530, (AB, 0.028, -0.024, 0.012), (AB, 0.020, 0.0, 0.002), 46),
                M(1561, (AB, 0.026, -0.026, 0.014), (AB, 0.020, 0.0, 0.002), 46)]),
  # C4 + ending: from behind the web, the two caterpillars in the foreground; MAIN grimaces and leans back in to the magnifier;
  # the camera keeps pushing in, focus pulls from the caterpillars to his face (one small credit line over the last 2 s in post)
  (1562, FEND, [H(1562, (0.090, -0.100, 1.490), ('MIX', ET, (0.025, -0.004, 1.45), 0.56), 24), H(1640, (0.074, -0.083, 1.494), ('MIX', ET, (0.025, -0.004, 1.45), 0.50), 24),
                H(FEND, (0.060, -0.066, 1.497), ('MIX', ET, (0.025, -0.004, 1.45), 0.46), 26)]),
]
FOC = {f: (opos(AB, f).copy(), opos(ET, f).copy()) for f in range(1562, FEND + 1)}   # before any camera key (frame_set re-evaluates the camera)
sc.frame_set(1)
camd.dof.use_dof = True
CUT_ENDS = []
for a_, b_, wps in SHOTS:
    fs = [w[0] for w in wps]; kind = wps[0][4]
    if len(wps) == 1: wps = wps + [(b_,) + wps[0][1:]]; fs = [a_, b_]
    fpx = [pchip(fs, [w[1][i] for w in wps]) for i in range(3)]; ftx = [pchip(fs, [w[2][i] for w in wps]) for i in range(3)]
    flen = pchip(fs, [w[3] for w in wps])
    for f in range(a_, b_ + 1):
        p = V([g(f) for g in fpx]); t = V([g(f) for g in ftx])
        CAM.location = p; CAM.rotation_mode = 'QUATERNION'; CAM.rotation_quaternion = (t - p).to_track_quat('-Z', 'Y'); camd.lens = flen(f)
        camd.dof.focus_distance = (t - p).length; camd.dof.aperture_fstop = 40.0 if kind == 'macro' else 5.6
        if a_ == 1562:     # ending: rack focus from the caterpillars (foreground) to MAIN's eyes, deep stop for both to read
            dc = (FOC[f][0] - p).length; de = (FOC[f][1] - p).length; u = min(1.0, max(0.0, (f - 1574) / 22.0)); u = u * u * (3 - 2 * u)
            camd.dof.focus_distance = dc + (de - dc) * u; camd.dof.aperture_fstop = 11.0 - 3.0 * u
        CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_quaternion', frame=f); camd.keyframe_insert('lens', frame=f)
        camd.dof.keyframe_insert('focus_distance', frame=f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
    CUT_ENDS.append(b_)
set_interp(CAM, 'LINEAR'); set_interp(camd, 'LINEAR')
for idb in (CAM, camd):     # hard cuts: hold the last frame of each shot (no blur streak across a cut)
    for fc in iter_fcurves(idb.animation_data.action):
        for k in fc.keyframe_points:
            if int(round(k.co.x)) in CUT_ENDS: k.interpolation = 'CONSTANT'
print('SHOTS', [(a_, b_) for a_, b_, _ in SHOTS])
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
cv.points.new(0.25, 0.10); cv.points.new(0.75, 0.95); cmap.update()
r.image_settings.file_format = 'PNG'; sc.render.filepath = '//render/WTF013_####.png'
print('CAMERA_DONE')
