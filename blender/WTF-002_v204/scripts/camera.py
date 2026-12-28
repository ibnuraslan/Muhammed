# exec'd last. ONE camera on a PCHIP path through the plan's framings (one per ~1 s beat), keyed every frame, level horizon.
# A waypoint position/target is a fixed point or ('R1'|'R2'|'C2', fwd, side, up): metres in that roach's frame at that frame.
camd = bpy.data.cameras.new('FilmCam'); CAM = bpy.data.objects.new('FilmCam', camd); sc.collection.objects.link(CAM); sc.camera = CAM
camd.clip_start = 0.004; camd.clip_end = 60; camd.sensor_width = 36
def fc_eval(o, path, idx, f):
    for fc in iter_fcurves(o.animation_data.action):
        if fc.data_path == path and fc.array_index == idx: return fc.evaluate(f)
    return getattr(o, path)[idx]
def rstate(tag, f):
    r = ROACHES[tag]['root']; loc = V([fc_eval(r, 'location', i, f) for i in range(3)]); yaw = fc_eval(r, 'rotation_euler', 2, f)
    return loc, V((math.sin(yaw), -math.cos(yaw), 0)), V((math.cos(yaw), math.sin(yaw), 0))
def res(spec, f):
    if isinstance(spec[0], str):
        tag, a, b, c = spec; loc, fw, sd = rstate(tag, f); return loc + fw * a + sd * b + V((0, 0, c))
    return V(spec)
FACE = (-0.66, 0.0, 0.20); CHEST = (-0.40, 0.0, 0.22); GAPC = (-0.77, 0.0, 1.40)
FOREA = tuple(FORE); STANDR = (STAND_P.x, STAND_P.y, STAND_TOP + 0.02); SCR = tuple(SCR_C)
WP = [
    (1, (-0.05, -0.80, 0.62), (-0.52, 0.05, 0.22), 18),
    (40, (-0.18, -0.72, 0.56), (-0.52, 0.05, 0.22), 19),
    (78, (0.15, -0.70, 0.50), (0.15, 0.0, 0.20), 20),
    (150, (0.22, -0.66, 0.50), (0.68, 0.0, 0.14), 22),
    (174, (0.19, -0.64, 0.47), (0.52, -0.12, 0.14), 22),
    (180, (0.10, -0.54, 0.39), (-0.10, -0.90, 0.10), 22),
    (226, (0.02, -0.62, 0.12), (-0.05, -0.96, 0.04), 30),
    (262, (0.0, -0.76, 0.06), (-0.05, -0.97, 0.03), 36),
    (300, ('R1', 0.22, 0.04, 0.06), ('R1', 0.0, 0.0, 0.02), 36),
    (360, ('R1', 0.17, 0.03, 0.05), ('R1', 0.0, 0.0, 0.02), 42),
    (420, ('R1', 0.14, 0.02, 0.05), ('R1', 0.0, 0.0, 0.02), 46),
    (482, (-0.52, -0.12, 0.40), ('R1', 0.0, 0.0, 0.02), 26),
    (548, ('R1', -0.06, 0.12, 0.16), ('R1', 0.0, 0.0, 0.03), 32),
    (595, ('R1', 0.11, 0.035, 0.05), ('R1', 0.0, 0.0, 0.035), 45),
    (684, ('R1', -0.02, 0.14, 0.10), ('R1', 0.0, 0.0, 0.035), 42),
    (758, ('R1', 0.07, -0.08, 0.035), ('R1', 0.03, 0.0, 0.025), 50),
    (772, (-0.10, -0.62, 0.42), (-0.55, -0.02, 0.16), 22),
    (784, (-0.62, -0.10, 0.80), (-0.70, 0.22, 0.12), 20),
    (804, (-0.74, 0.0, 2.25), (-0.70, 0.28, 0.12), 20),
    (818, (-0.66, 0.10, 2.95), STANDR, 24),
    (856, (-0.36, 0.48, 2.99), STANDR, 45),
    (900, (-0.30, 0.40, 3.05), STANDR, 40),
    (940, (-0.40, 0.28, 3.12), (-0.05, 0.85, 3.08), 30),
    (1000, (-0.05, 0.05, 3.30), (0.15, 0.95, 3.18), 26),
    (1045, (0.30, 0.10, 3.32), (0.38, 1.05, 3.22), 28),
    (1078, (0.95, 0.75, 3.38), (0.38, 1.05, 3.15), 32),
    (1108, (0.85, 1.20, 3.80), SCR, 45),
    (1150, (-0.77, 0.0, 2.35), (-0.82, -0.45, 0.3), 20),
    (1178, (-0.72, -0.08, 1.05), (-0.10, -0.50, 0.05), 22),
    (1232, (0.24, -0.62, 0.12), ('R1', 0.0, 0.0, 0.02), 30),
    (1291, (0.06, -0.64, 0.30), (-0.45, -0.10, 0.18), 24),
    (1356, (0.08, -0.55, 0.10), (-0.05, -0.95, 0.04), 30),
    (1418, ('R2', 0.0, 0.10, 0.06), ('R2', 0.0, 0.0, 0.04), 42),
    (1502, (0.02, -0.62, 0.17), FOREA, 32),
    (1560, ('R2', 0.09, 0.06, 0.05), ('R2', 0.02, 0.0, 0.02), 50),
    (1590, ('R2', 0.075, 0.05, 0.04), ('R2', 0.025, 0.0, 0.015), 58),
    (1632, ('R2', 0.07, 0.07, 0.05), ('R2', 0.02, 0.0, 0.015), 52),
    (1698, (0.03, -0.62, 0.24), FOREA, 28),
    (1739, (-0.15, -0.62, 0.55), (-0.55, -0.05, 0.18), 22),
    (1756, (-0.62, -0.10, 0.80), (-0.70, 0.22, 0.12), 20),
    (1772, (-0.74, 0.0, 2.25), (-0.70, 0.28, 0.12), 20),
    (1786, (-0.55, 0.20, 3.20), (0.80, 0.80, 2.78), 22),
    (1810, (0.60, 0.55, 3.25), (0.88, 0.80, 2.78), 26),
    (1840, (0.80, 0.68, 3.30), (0.88, 0.80, 2.78), 30),
    (1910, (0.68, 0.52, 2.95), (0.85, 0.75, 2.79), 30),
    (1979, (1.16, 0.50, 2.93), (1.06, 0.78, 2.79), 30),
    (2040, (1.21, 0.70, 2.97), (1.05, 0.615, 2.785), 32),
    (2085, (1.19, 0.68, 2.96), (1.05, 0.615, 2.785), 32),
    (2140, (0.90, 1.18, 3.82), SCR, 42),
    (2209, (0.82, 1.20, 3.76), SCR, 52),
    (2245, (-0.74, 0.0, 2.50), (-1.05, 0.0, 0.2), 20),
    (2280, (-0.70, -0.02, 1.22), (-0.95, 0.0, 0.1), 20),
    (2320, (-0.35, -0.24, 0.42), (-0.80, 0.10, 1.60), 20),
    (2350, (-0.32, -0.30, 0.42), (-0.80, 0.12, 1.70), 22),
    (2410, (-0.30, -0.56, 0.45), (-0.62, 0.0, 0.18), 24),
    (2470, (0.06, -0.66, 0.32), (-0.30, -0.22, 0.12), 24),
    (2537, (-0.18, -0.72, 0.36), (-0.42, -0.10, 0.14), 22),
    (FEND, (-0.05, -0.80, 0.62), (-0.52, 0.05, 0.22), 18),
]
fs = [w[0] for w in WP]
PP = [res(w[1], w[0]) for w in WP]; TT = [res(w[2], w[0]) for w in WP]
fpx = [pchip(fs, [p[i] for p in PP]) for i in range(3)]; ftx = [pchip(fs, [t[i] for t in TT]) for i in range(3)]
flen = pchip(fs, [w[3] for w in WP])
shake = lambda f: max(0.0, 1.0 - f / 170.0) ** 1.5
for f in range(1, FEND + 1):
    p = V([g(f) for g in fpx]); t = V([g(f) for g in ftx])
    q = (t - p).to_track_quat('-Z', 'Y')
    a = shake(f)
    if a > 0:
        q = q @ Euler((math.radians(1.1 * a * math.sin(f * 0.55)), math.radians(0.9 * a * math.sin(f * 0.71 + 1)), math.radians(0.4 * a * math.sin(f * 0.43))), 'XYZ').to_quaternion()
    CAM.location = p; CAM.rotation_mode = 'QUATERNION'; CAM.rotation_quaternion = q; camd.lens = flen(f)
    CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_quaternion', frame=f); camd.keyframe_insert('lens', frame=f)
set_interp(CAM, 'LINEAR'); set_interp(camd, 'LINEAR')
sc.render.use_motion_blur = False
sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = '//render/WTF002_####.png'
print('CAMERA_DONE')
