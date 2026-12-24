# exec'd from film.py: the one camera. Keys (frame, location, target, lens, f-stop); PCHIP (monotone, no overshoot) through all keys,
# quaternion keys (no flips), focus on the target. Keys one frame apart = the plan's match-move (f547 fibres -> f548 dish fibres).
camd = bpy.data.cameras.new('FilmCam'); cam = OB.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.01; camd.clip_end = 60
camd.dof.use_dof = True; cam.rotation_mode = 'QUATERNION'
K = []
RIGM = OB['Main_Rig']
def HEAD(f):
    sc.frame_set(f); bpy.context.view_layer.update()
    return RIGM.matrix_world @ RIGM.pose.bones['mixamorig:Head'].head + V((0, 0, 0.07))
FW = V((math.cos(math.radians(YAW_B)), math.sin(math.radians(YAW_B)), 0)); LF = -V((FW.y, -FW.x, 0))
def FACE(f, dist=0.62, side=0.55, lens=40, up=0.0, look=V((0, 0, 0))):
    h = HEAD(f); d = (FW * (1 - side) + LF * side).normalized()
    ck(f, h + d * dist + V((0, 0, up)), h + look, lens, 5.6)
def ck(f, loc, tgt, lens, fs=5.6): K.append((f, V(loc), V(tgt), lens, fs))
# B1 hook: boy's face on the pillow (push), pull up/back to MAIN leaning in, rise to the 3/4 high with the gantry label
ck(1, (-1.06, 0.20, 1.32), (-1.32, 0.70, 0.95), 40, 8)
ck(50, (-1.12, 0.30, 1.22), (-1.30, 0.72, 0.96), 50, 8)
ck(78, (-0.78, -0.32, 1.62), (-1.05, 0.95, 1.38), 32, 5.6)
ck(105, (-0.45, -0.75, 1.60), (-1.05, 0.95, 1.15), 30, 5.6)
ck(170, (-1.05, -1.35, 1.70), (-1.55, 0.60, 1.10), 28, 5.6)
# B2: low side track with the couch into the gantry, tilt up to the ring lights (never inside the ring)
ck(208, (-0.60, -0.90, 1.35), (-1.25, 0.70, 0.95), 30, 5.6)
ck(250, (-0.55, -1.30, 1.45), (-1.55, 0.75, 1.05), 28, 5.6)
ck(292, (-0.80, -1.45, 1.38), (-1.85, 0.75, 1.15), 26, 5.6)
# whip across the empty room to the monitor wall; over MAIN's shoulder
ck(300, (-0.75, -1.45, 1.40), (-1.55, 0.90, 1.30), 26, 5.6)
ck(307, (-0.20, -0.90, 1.35), (0.60, 1.50, 1.45), 26, 5.6)
ck(318, (2.95, 0.62, 1.78), (1.60, 1.50, 1.68), 32, 5.6)
# B3: push over the shoulder, his face in the screen glow, push into the screen (skeleton f381)
ck(360, (2.85, 0.55, 1.72), (1.60, 1.50, 1.70), 34, 5.6)
ck(380, (2.80, 0.52, 1.72), (1.60, 1.50, 1.70), 35, 5.6)
FACE(394, 0.62, 0.45, 40, 0.0, V((-0.10, 0.05, 0)))
FACE(430, 0.58, 0.45, 41, 0.0, V((-0.10, 0.05, 0)))
ck(444, (1.64, 0.30, 1.70), (1.60, 1.53, 1.70), 35, 8)
ck(472, (1.62, 0.25, 1.70), (1.60, 1.53, 1.70), 35, 8)
# B4: screen (mass, 14 cm bar), MAIN pointing (profile), arc to his front 3/4, tilt down to the bench
ck(525, (1.55, 0.30, 1.72), (1.60, 1.53, 1.70), 36, 8)
ck(585, (2.25, 0.15, 1.55), (2.15, 1.25, 1.60), 30, 5.6)
FACE(650, 0.95, 0.70, 32, 0.05, V((-0.25, 0.10, 0)))
ck(722, (1.75, 0.55, 1.45), (1.45, 1.20, 0.98), 35, 8)
# B5: top-down 3/4 on the tray (dome), arc over it to reveal the cut half (opened)
ck(770, (1.42, 0.92, 1.20), (1.40, 1.22, 0.95), 40, 9)
ck(815, (1.60, 0.95, 1.13), (1.545, 1.23, 0.955), 50, 10)
# B6: limbs f887, MAIN's face, hair f939, nails f973, spine f1059
ck(880, (1.585, 1.06, 1.065), (1.572, 1.25, 0.958), 58, 11)
ck(905, (1.590, 1.075, 1.060), (1.570, 1.25, 0.958), 60, 11)
ck(942, (1.50, 1.06, 1.05), (1.497, 1.25, 0.958), 58, 11)
ck(978, (1.62, 1.045, 1.05), (1.593, 1.225, 0.958), 58, 11)
ck(1035, (1.47, 1.03, 1.00), (1.52, 1.22, 0.958), 55, 11)
ck(1095, (1.57, 1.05, 1.00), (1.57, 1.22, 0.958), 55, 11)
# B7: rise past MAIN's face, side frame of screen + MAIN, push into the womb graphic
FACE(1150, 0.65, 0.5, 38)
ck(1222, (2.45, -0.35, 1.65), (2.10, 1.30, 1.58), 28, 5.6)
ck(1300, (1.62, 0.28, 1.70), (1.60, 1.53, 1.70), 35, 8)
# B8: drift on the twins, arc to MAIN nodding
ck(1365, (1.58, 0.33, 1.71), (1.60, 1.53, 1.70), 37, 8)
ck(1420, (1.60, 0.36, 1.71), (1.60, 1.53, 1.70), 38, 8)
FACE(1432, 0.65, 0.45, 38)
FACE(1470, 0.62, 0.45, 39)
# B9: MCU of MAIN, drop to the hand side for the console tap (f1590)
FACE(1505, 0.80, 0.6, 34)
FACE(1518, 0.80, 0.6, 34)
ck(1532, (2.36, 0.54, 1.27), (2.12, 1.12, 0.98), 35, 8)
ck(1560, (2.35, 0.55, 1.25), (2.12, 1.12, 0.98), 35, 8)
ck(1600, (2.30, 0.58, 1.22), (2.12, 1.12, 0.98), 36, 8)
# B10: DNA on screen, his face in the glow, push into the tumour, arc round his shoulder to a wide
ck(1645, (1.62, 0.30, 1.70), (1.60, 1.53, 1.70), 36, 8)
ck(1672, (1.62, 0.32, 1.70), (1.60, 1.53, 1.70), 37, 8)
FACE(1684, 0.62, 0.4, 42)
FACE(1735, 0.58, 0.4, 43)
ck(1748, (1.62, 0.33, 1.70), (1.60, 1.53, 1.70), 37, 8)
ck(1767, (1.60, 0.35, 1.70), (1.60, 1.53, 1.70), 38, 8)
ck(1845, (2.40, -0.35, 1.72), (2.12, 1.30, 1.52), 26, 5.6)
# B11: icons on the screen, pull back, whip across the room to the boy (couch out of the gantry)
ck(1885, (1.62, 0.30, 1.70), (1.60, 1.53, 1.70), 36, 8)
ck(2030, (1.72, 0.18, 1.68), (1.60, 1.53, 1.68), 33, 8)
ck(2046, (0.55, -0.95, 1.75), (-0.75, 0.80, 1.00), 28, 5.6)
ck(2064, (-0.70, -0.20, 1.40), (-1.25, 0.70, 1.00), 35, 8)
# END: push back to the frame-1 framing (loop), still moving at the last frame
ck(2090, (-1.00, 0.12, 1.36), (-1.31, 0.70, 0.95), 38, 8)
ck(FEND, (-1.08, 0.24, 1.30), (-1.32, 0.71, 0.95), 43, 8)
K.sort(key=lambda k: k[0])
def key_camera():
    segs = [[]]
    for i, k in enumerate(K):
        if i and k[0] - K[i - 1][0] == 1: segs.append([])
        segs[-1].append(k)
    prev = None; cuts = []
    for si, ks in enumerate(segs):
        fr = [k[0] for k in ks]
        a = fr[0] if si else 1; b = (segs[si + 1][0][0] - 1) if si + 1 < len(segs) else FEND
        if len(fr) == 1: fr, ks = [a, b], [ks[0], ks[0]]
        ch = [pchip(fr, [k[1][i] for k in ks]) for i in range(3)]; ct = [pchip(fr, [k[2][i] for k in ks]) for i in range(3)]
        cl = pchip(fr, [k[3] for k in ks]); cf = pchip(fr, [k[4] for k in ks])
        for f in range(a, b + 1):
            loc = V([c(f) for c in ch]); tgt = V([c(f) for c in ct])
            q = (tgt - loc).to_track_quat('-Z', 'Y')
            if prev is not None and q.dot(prev) < 0: q.negate()
            prev = q
            cam.location = loc; cam.rotation_quaternion = q; camd.lens = cl(f)
            camd.dof.focus_distance = max(0.05, (tgt - loc).length); camd.dof.aperture_fstop = max(5.6, cf(f))
            cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
            camd.keyframe_insert('lens', frame=f); camd.dof.keyframe_insert('focus_distance', frame=f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
        cuts.append(b)
    for idb in (cam, camd):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT' if int(round(k.co.x)) in cuts else 'LINEAR'
    return cuts
sc['cuts'] = key_camera()
