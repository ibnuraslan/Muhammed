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
FACE = (-0.66, 0.0, 0.20)
FOREA = tuple(FORE)
def L(p): return (p[0] + LOFF, p[1], p[2])                     # lab coordinates -> world (lab moved +LOFF in x, v205)
STANDR = L((STAND_P.x, STAND_P.y, STAND_TOP + 0.02)); SCRc = L(tuple(SCR_C))
def SCRp(d, up=0.0): q = V(SCRc) + SCR_N * d + V((0, 0, up)); return tuple(q)
def lens_spec(f, d, up):
    sc.frame_set(f); p = OB['CamLens_R1'].matrix_world.translation.copy(); _, fw, _ = rstate('R1', f)
    return p + fw * d + V((0, 0, up))
def res(spec, f):
    if isinstance(spec[0], str):
        if spec[0] == 'LENS': return lens_spec(f, spec[1], spec[2])
        tag, a, b, c = spec; loc, fw, sd = rstate(tag, f); return loc + fw * a + sd * b + V((0, 0, c))
    return V(spec)
# five segments; between segments the camera jumps while the frame is filled by a lens or a monitor (push-through, v205)
SEGS = [
 [  # rubble 1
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
    (486, ('R1', -0.03, 0.08, 0.10), ('R1', 0.0, 0.0, 0.03), 34),          # "but strapped to its back": backpack close-up
    (548, ('R1', -0.06, 0.12, 0.16), ('R1', 0.0, 0.0, 0.03), 32),
    (595, ('R1', 0.11, 0.035, 0.05), ('R1', 0.0, 0.0, 0.035), 45),
    (684, ('R1', -0.02, 0.14, 0.10), ('R1', 0.0, 0.0, 0.035), 42),
    (744, ('R1', 0.10, -0.05, 0.035), ('R1', 0.03, 0.0, 0.025), 46),
    (764, ('LENS', 0.05, 0.004), ('LENS', 0.0, 0.0), 50),                    # push into roach #1's camera lens ...
    (772, ('LENS', 0.009, 0.0), ('LENS', 0.0, 0.0), 60),
 ],
 [  # lab 1: ... out of the operator's monitor (live feed of MAIN)
    (773, SCRp(0.055), SCRc, 16),
    (790, L((0.70, 1.15, 3.55)), SCRc, 28),
    (822, L((0.95, 0.75, 3.38)), L((0.38, 1.05, 3.15)), 30),
    (856, L((-0.36, 0.48, 2.99)), STANDR, 45),
    (900, L((-0.30, 0.40, 3.05)), STANDR, 40),
    (940, L((-0.40, 0.28, 3.12)), L((-0.05, 0.85, 3.08)), 30),
    (1000, L((-0.05, 0.05, 3.30)), L((0.15, 0.95, 3.18)), 26),
    (1045, L((0.30, 0.10, 3.32)), L((0.38, 1.05, 3.22)), 28),
    (1078, L((0.95, 0.75, 3.38)), L((0.38, 1.05, 3.15)), 32),
    (1106, L((0.85, 1.20, 3.80)), SCRc, 45),
    (1121, L((0.68, 1.16, 3.52)), SCRc, 28),                              # ... into the monitor (over his shoulder) ...
    (1130, SCRp(0.055), SCRc, 16),
 ],
 [  # rubble 2: ... and out behind roach #1 crawling ahead
    (1131, ('R1', -0.12, 0.0, 0.035), ('R1', 0.30, 0.0, 0.02), 26),
    (1178, ('R1', -0.10, 0.04, 0.045), ('R1', 0.30, 0.0, 0.03), 26),
    (1232, (0.24, -0.62, 0.12), ('R1', 0.0, 0.0, 0.02), 30),
    (1291, (0.06, -0.64, 0.30), (-0.45, -0.10, 0.18), 24),
    (1356, (0.08, -0.55, 0.10), (-0.05, -0.95, 0.04), 30),
    (1418, ('R2', 0.0, 0.10, 0.06), ('R2', 0.0, 0.0, 0.04), 42),
    (1502, (0.02, -0.62, 0.17), FOREA, 32),
    (1560, ('R2', 0.09, 0.06, 0.05), ('R2', 0.02, 0.0, 0.02), 50),
    (1590, ('R2', 0.075, 0.05, 0.04), ('R2', 0.025, 0.0, 0.015), 58),
    (1632, ('R2', 0.07, 0.07, 0.05), ('R2', 0.02, 0.0, 0.015), 52),
    (1698, (0.03, -0.62, 0.24), FOREA, 28),
    (1736, (-0.15, -0.62, 0.55), (-0.55, -0.05, 0.18), 22),
    (1753, ('LENS', 0.06, 0.006), ('LENS', 0.0, 0.0), 46),                    # into roach #1's lens again ("in testing")
    (1763, ('LENS', 0.009, 0.0), ('LENS', 0.0, 0.0), 60),
 ],
 [  # lab 2: out of the monitor, the test arena, the gel pad, the 95 % screen, into the monitor (live feed again)
    (1764, SCRp(0.055), SCRc, 16),
    (1781, L((0.70, 1.15, 3.55)), SCRc, 28),
    (1810, L((0.60, 0.55, 3.25)), L((0.88, 0.80, 2.78)), 26),
    (1840, L((0.80, 0.68, 3.30)), L((0.88, 0.80, 2.78)), 30),
    (1910, L((0.68, 0.52, 2.95)), L((0.85, 0.75, 2.79)), 30),
    (1979, L((1.16, 0.50, 2.93)), L((1.06, 0.78, 2.79)), 30),
    (2040, L((1.21, 0.70, 2.97)), L((1.05, 0.615, 2.785)), 32),
    (2078, L((1.19, 0.68, 2.96)), L((1.05, 0.615, 2.785)), 32),
    (2089, L((0.90, 1.18, 3.82)), SCRc, 42),
    (2150, L((0.87, 1.19, 3.79)), SCRc, 46),
    (2208, L((0.68, 1.16, 3.52)), SCRc, 30),
    (2222, SCRp(0.055), SCRc, 16),
 ],
 [  # rubble 3: out above the collapsed building, down the gap to MAIN; rescuer can't reach; slow push-in on the roach on his arm
    (2223, (-0.74, 0.0, 2.75), (-1.05, 0.0, 0.2), 20),
    (2280, (-0.70, -0.02, 1.22), (-0.95, 0.0, 0.1), 20),
    (2320, (-0.35, -0.24, 0.42), (-0.80, 0.10, 1.60), 20),
    (2350, (-0.32, -0.30, 0.42), (-0.80, 0.12, 1.70), 22),
    (2410, (-0.30, -0.56, 0.45), (-0.62, 0.0, 0.18), 24),
    (2470, (0.06, -0.66, 0.32), (-0.30, -0.22, 0.12), 24),
    (2530, (0.02, -0.60, 0.25), (-0.22, -0.27, 0.11), 30),
    (FEND, (-0.02, -0.53, 0.20), (-0.20, -0.30, 0.10), 36),
 ],
]
def build(seg):
    fs = [w[0] for w in seg]; PP = [res(w[1], w[0]) for w in seg]; TT = [res(w[2], w[0]) for w in seg]
    return (fs[0], fs[-1], [pchip(fs, [p[i] for p in PP]) for i in range(3)], [pchip(fs, [t[i] for t in TT]) for i in range(3)],
            pchip(fs, [w[3] for w in seg]))
BUILT = [build(sg) for sg in SEGS]
sc.frame_set(1)
def seg_at(f):
    for b in BUILT:
        if b[0] <= f <= b[1]: return b
    return BUILT[-1]
shake = lambda f: max(0.0, 1.0 - f / 170.0) ** 1.5
def pose(f, b=None):
    b = b or seg_at(int(math.floor(f)))
    p = V([g(f) for g in b[2]]); t = V([g(f) for g in b[3]])
    q = (t - p).to_track_quat('-Z', 'Y'); a = shake(f)
    if a > 0:
        q = q @ Euler((math.radians(1.1 * a * math.sin(f * 0.55)), math.radians(0.9 * a * math.sin(f * 0.71 + 1)), math.radians(0.4 * a * math.sin(f * 0.43))), 'XYZ').to_quaternion()
    return p, q, b[4](f)
CAM.rotation_mode = 'QUATERNION'
CUTS = [b[0] for b in BUILT[1:]]
for f in range(1, FEND + 1):
    p, q, ln = pose(f)
    CAM.location = p; CAM.rotation_quaternion = q; camd.lens = ln
    CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_quaternion', frame=f); camd.keyframe_insert('lens', frame=f)
for c in CUTS:          # jump at c-0.5, so no motion-blur sample (shutter 0.3) straddles the cut
    p, q, ln = pose(c, seg_at(c))
    CAM.location = p; CAM.rotation_quaternion = q; camd.lens = ln
    CAM.keyframe_insert('location', frame=c - 0.5); CAM.keyframe_insert('rotation_quaternion', frame=c - 0.5); camd.keyframe_insert('lens', frame=c - 0.5)
set_interp(CAM, 'LINEAR'); set_interp(camd, 'LINEAR')
for idb in (CAM, camd):
    for fc in iter_fcurves(idb.animation_data.action):
        for kp in fc.keyframe_points:
            if any(abs(kp.co.x - (c - 1)) < 1e-3 for c in CUTS): kp.interpolation = 'CONSTANT'
print('CUTS', CUTS)
sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = '//render/WTF002_####.png'
print('CAMERA_DONE')
