# exec'd from film.py: ONE camera. Segments of PCHIP keys (frame, position, target, lens); the joins between segments are hidden
# inside fast pans to empty sky / whips (<= 0.25 s, <= 60 deg per frame). Level horizon (look-at with world up), quaternion keys
# every frame (sign-continuous), lens shift so faces sit above the caption band.
V = Vector
def M_(f, dz=0.0):
    p, yaw = main_at(f); return p + V((0, 0, dz))
G_ = GLOBE_C
SEG = [
    # S1 hall: B01 hook -> B07 fly-out through the doors
    [(1, (-5.75, 0.38, 1.58), M_(1, 1.52), 34), (28, (-4.9, 0.25, 1.4), M_(28, 1.5), 32), (70, (-3.3, -0.25, 1.1), M_(70, 1.42), 28), (108, (-2.5, -0.5, 1.2), M_(108, 1.45), 26),
     (170, (-0.4, -2.9, 1.7), (-4.3, -0.7, 2.55), 21), (216, (-0.6, -2.6, 1.65), (-3.5, -0.2, 2.1), 22),
     (262, (-1.0, -1.6, 1.6), (-2.4, 0.4, 1.55), 26), (300, (-1.0, -1.7, 1.65), (-1.9, 0.3, 1.7), 22), (330, (-1.05, -1.7, 1.7), (-1.5, 0.25, 1.9), 22),
     (360, (-1.2, -1.5, 1.7), (-0.2, 0.1, 2.3), 26),
     (366, (-1.2, -1.45, 1.75), (1.0, 3.0, 1.9), 26), (376, (-1.25, -1.4, 1.8), (2.5, 8.5, 1.0), 24),
     (430, (-1.3, -1.3, 2.0), (1.0, 7.0, 1.0), 22), (470, (-2.2, -1.0, 2.6), (-5.0, -1.6, 3.95), 30), (510, (-2.0, -0.7, 2.7), (-3.9, -0.4, 2.9), 26),
     (560, (-2.6, 2.6, 6.8), (0.0, 6.5, 0.0), 20), (620, (-1.5, 3.0, 10.5), (0.5, 7.5, 0.0), 18), (689, (-3.0, 4.5, 10.8), (1.0, 8.5, 0.0), 18),
     (730, (-3.1, 0.6, 1.5), (-3.0, 4.6, 1.3), 28), (800, (-2.5, 0.45, 1.45), (-2.7, 4.6, 1.25), 28), (840, (-2.0, 0.45, 1.5), (-2.4, 4.6, 1.3), 28),
     (856, (-2.1, 0.9, 3.9), (-3.5, 12.0, 1.6), 26), (874, (-4.4, 8.5, 5.0), (-6.0, 60.0, 1.0), 26), (895, (-6.0, 22.0, 5.0), (-6.0, 120.0, 0.0), 26), (915, (-6.0, 34.0, 10.0), (-6.0, 220.0, 0.0), 26),
     (938, (-6.0, 62.0, 34.0), (-6.0, 600.0, 0.0), 26), (944, (-6.0, 70.0, 40.0), (-6.0, 600.0, 160.0), 26), (948, (-6.0, 74.0, 43.0), (-6.0, 400.0, 330.0), 26)],
    # S2 globe (B08): from the sky down onto the globe, orbit; ends tilting down past the globe
    [(949, G_ + V((0, -16, 13)), G_ + V((0, 0, 24)), 38), (962, G_ + V((0, -16, 12)), G_ + V((0, 0, 5.5)), 38),
     (1010, G_ + V((9, -12, 10)), G_ + V((0, 0, 5.0)), 38), (1058, G_ + V((13, -5, 9)), G_ + V((0, 0, 5.0)), 38),
     (1064, G_ + V((13.2, -4.6, 9)), G_ + V((0, 0, -4)), 38), (1069, G_ + V((13.3, -4.4, 9)), G_ + V((0, 0, -14)), 38)],
    # S3 hall: B09 dive onto the button -> B18
    [(1070, (-3.2, 0.2, 7.5), (-1.8, 1.9, 0.6), 30), (1100, (-1.2, 0.45, 1.55), (-1.75, 1.95, 1.2), 32),
     (1122, (-1.4, 0.75, 1.45), (-1.65, 1.95, 1.1), 34), (1142, (-1.4, 0.7, 1.5), (-1.6, 1.95, 1.15), 34),
     (1162, (-1.6, -0.3, 1.6), (0.0, 0.9, 0.9), 30), (1176, (-1.4, -1.0, 1.4), (0.0, 0.6, 1.1), 28),
     (1200, (-0.95, -2.6, 0.75), (0.0, 0.5, 1.45), 24), (1284, (-1.0, -2.9, 1.25), (0.0, 0.3, 1.4), 24),
     (1340, (-0.2, -3.5, 1.4), (0.0, 0.2, 1.35), 24), (1400, (1.4, -3.3, 1.55), (-0.2, 0.3, 1.35), 24), (1448, (2.4, -2.6, 1.6), (-0.3, 0.3, 1.4), 24),
     (1500, (0.9, 0.6, 3.6), (-2.6, 0.6, 2.2), 22), (1560, (-0.9, 3.7, 2.6), (-3.6, 0.0, 2.6), 22), (1584, (-0.9, 3.3, 2.5), (-3.8, -0.4, 2.9), 22),
     (1620, (-0.9, 1.0, 2.0), (-4.9, -1.6, 4.1), 28), (1660, (-2.4, -0.3, 1.5), (-5.0, -1.6, 4.05), 34),
     (1700, (-2.9, -0.4, 1.65), (-2.1, 1.9, 1.55), 32), (1761, (-3.1, -0.1, 1.7), (-2.1, 2.0, 1.5), 34),
     *[(f, M_(f) + V((-1.7, -1.15, 1.62)), M_(f, 1.5) + V((0.25, 0, 0)), 30) for f in range(1800, 2241, 40)],
     (2290, M_(2290) + V((-1.4, -1.6, 1.75)), M_(2290, 1.45) + V((1.6, 0.4, 0)), 26),
     (2360, (-8.0, 1.0, 1.7), (-9.0, 3.2, 1.55), 30), (2414, (-8.4, 1.3, 1.65), (-9.0, 3.2, 1.55), 32),
     (2422, (-8.4, 1.3, 1.65), (-11.0, 2.4, 1.6), 30), (2429, (-8.4, 1.3, 1.7), (-12.0, -1.0, 1.6), 30)],
    # S4 concourse: B19 button 2 + the gates rising, B20 low dolly along the row
    [(2430, (CX + 2.3, 7.6, 1.8), (CX + 1.0, 4.8, 1.3), 30), (2452, (CX + 1.9, 6.9, 1.6), (CX + 1.0, 5.0, 1.15), 34),
     (2475, (CX + 2.0, 7.0, 1.9), (CX + 0.6, 2.0, 1.3), 34), (2530, (CX + 2.2, 7.4, 2.4), (CX - 0.4, -40.0, 1.3), 45),
     (2580, (CX + 5.2, 6.2, 1.7), (CX - 0.4, -50.0, 1.2), 34),
     (2640, (CX + 5.0, 2.0, 1.0), (CX - 0.5, -40.0, 1.3), 28), (2700, (CX + 5.0, -4.0, 1.1), (CX - 1.0, -60.0, 1.2), 28),
     (2716, (CX + 5.0, -5.0, 1.3), (CX - 1.0, -40.0, 10.0), 28), (2724, (CX + 5.0, -5.4, 1.5), (CX - 1.0, -10.0, 30.0), 28)],
    # S5 fly-back over the endless line
    [(2725, (-6.0, 15.0, 6.5), (-6.0, 40.0, 0.0), 26), (2780, (-6.0, 60.0, 14.0), (-6.0, 200.0, 0.0), 26),
     (2846, (-6.0, 420.0, 90.0), (-6.0, 1500.0, 0.0), 28), (2856, (-6.0, 440.0, 96.0), (-6.0, 1600.0, 400.0), 28)],
    # S6 the tail: dive down onto the end of the line, arc from behind to a 3/4 front; orbit + push-in
    [(2857, (-6.0, TAIL_Y + 30.0, 40.0), (-6.0, TAIL_Y - 30.0, 60.0), 28), (2868, (-6.0, TAIL_Y + 22.0, 28.0), (-6.0, TAIL_Y - 1.0, 1.0), 28),
     (2900, (-4.6, TAIL_Y + 2.6, 2.0), (-6.0, TAIL_Y - 0.6, 1.4), 28), (2960, (-3.4, TAIL_Y - 0.2, 1.65), (-6.2, TAIL_Y - 0.6, 1.5), 30),
     (3010, (-3.6, TAIL_Y - 2.0, 1.6), (-6.4, TAIL_Y - 0.7, 1.7), 30), (3100, (-4.0, TAIL_Y - 1.7, 1.7), (-6.2, TAIL_Y - 0.6, 1.75), 28),
     (3156, (-4.1, TAIL_Y - 1.6, 1.72), (-6.2, TAIL_Y - 0.6, 1.8), 29), (3164, (-4.5, TAIL_Y - 1.3, 1.65), (-6.0, TAIL_Y + 10.0, 40.0), 40)],
    # S7 the globe: walk once round, cycle, sail, fly
    [(3165, G_ + V((4, -10, 14)), G_ + V((0, 0, 18)), 35), (3176, G_ + V((3.5, -9, 10)), G_ + V((0, 0, 6.8)), 35),
     (3312, G_ + V((11, -12, 10)), G_ + V((0, 0, 4.0)), 35), (3456, G_ + V((16, -3, 7)), G_ + V((0, 0, 2.0)), 35),
     (3612, G_ + V((13, 10, 1)), G_ + V((0, 0, 0.0)), 32), (3780, G_ + V((4, 23, 9)), G_ + V((0, 0, 0.5)), 30),
     (3880, G_ + V((5, -9, 11)), G_ + V((0, 0, 6.5)), 34), (3940, G_ + V((2.5, -3.6, 9.0)), G_ + V((0, 0, 6.9)), 36),
     (3948, G_ + V((2.5, -3.4, 8.6)), G_ + V((0, 0, 1.0)), 36)],
    # S8 back at the checkpoint (airside): the last passenger reaches security
    [(3949, (0.6, -3.9, 2.3), (-0.8, -0.9, 1.3), 28), (3970, (0.8, -3.7, 1.65), (-0.9, -0.7, 1.45), 24),
     (4080, (1.0, -3.6, 1.65), (-0.6, 0.6, 1.45), 22), (4195, (1.0, -3.6, 1.65), (-0.95, -0.5, 1.5), 22),
     (4225, (0.7, -3.4, 1.6), (-1.1, -1.0, 1.5), 26), (4270, (0.6, -3.2, 1.6), (-1.4, -1.2, 1.55), 28)],
]
CAM = OB.new('Camera', bpy.data.cameras.new('Camera')); C_FX.objects.link(CAM); sc.camera = CAM
CAM.data.sensor_width = 36; CAM.data.clip_start = 0.05; CAM.data.clip_end = 20000; CAM.data.dof.use_dof = False
CAM.data.shift_y = -0.08
CAM.rotation_mode = 'QUATERNION'
prevq = None; prevd = None; maxang = 0.0; maxang_f = 0
for seg in SEG:
    fs = [k[0] for k in seg]
    comp = [pchip(fs, [V(k[1])[i] for k in seg]) for i in range(3)]
    tcomp = [pchip(fs, [V(k[2])[i] for k in seg]) for i in range(3)]
    lens = pchip(fs, [k[3] for k in seg])
    for f in range(fs[0], fs[-1] + 1):
        p = V([c(f) for c in comp]); t = V([c(f) for c in tcomp]); d = (t - p).normalized()
        q = d.to_track_quat('-Z', 'Y')
        if prevq is not None and q.dot(prevq) < 0: q = -q
        if prevd is not None and f != fs[0]:
            a = math.degrees(prevd.angle(d)) if prevd.length and d.length else 0
            if a > maxang: maxang, maxang_f = a, f
        CAM.location = p; CAM.rotation_quaternion = q; CAM.data.lens = lens(f)
        CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_quaternion', frame=f); CAM.data.keyframe_insert('lens', frame=f)
        prevq = q; prevd = d
    # the first frame of the next segment is a hidden jump
set_interp(CAM, 'LINEAR'); set_interp(CAM.data, 'LINEAR')
# segment joins stay hidden cuts after a VO retime: the last key of each segment holds (CONSTANT) until the next segment's first key
SEG_ENDS = {seg[-1][0] for seg in SEG[:-1]}
for idb in (CAM, CAM.data):
    for fc in iter_fcurves(idb.animation_data.action):
        for k in fc.keyframe_points:
            if round(k.co.x) in SEG_ENDS: k.interpolation = 'CONSTANT'
print('CAMERA max pan deg/frame', round(maxang, 1), 'at', maxang_f)
# globe state follows the camera segments exactly
key_globe([(949, 1069), (3165, 3948)])
# soft frontal fill riding with the camera (faces never bleach: low energy, big size)
fill = OB.new('CamFill', bpy.data.lights.new('CamFill', 'AREA')); C_FX.objects.link(fill)
fill.data.size = 2.5; fill.data.energy = 35; fill.parent = CAM; fill.location = (0.4, 0.6, 0.2); fill.data.color = srgb('#FFF6EC')
# badges face the camera
for b in BADGES:
    c = b.constraints.new('TRACK_TO'); c.target = CAM; c.track_axis = 'TRACK_Z'; c.up_axis = 'UP_Y'
