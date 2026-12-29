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
    dist = max(dist * 60.0 / max(lens, 1.0), 1.30); lens = 60   # v205: 60 mm, pulled back to a medium close-up (no wide-lens distortion)
    ck(f, h + d * dist + V((0, 0, up)), h + look, lens, 5.6)
def ck(f, loc, tgt, lens, fs=5.6): K.append((f, V(loc), V(tgt), lens, fs))
# B1 hook: boy's face on the pillow (push), pull up/back to MAIN leaning in, rise to the 3/4 high with the gantry label
ck(1, (-1.02, 0.28, 1.55), (-1.12, 0.66, 0.96), 30, 8)   # v205: above the face (wince reads) with the clutching hand in frame
ck(50, (-1.18, 0.40, 1.42), (-1.30, 0.70, 0.96), 42, 8)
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
# v202: no full-screen graphic holds over 1 s. Two-shots (monitor + MAIN reacting) drift; full-screen pushes only on key words.
T2 = V((2.05, 1.30, 1.55)); SCM = V((1.60, 1.53, 1.70))
ck(452, (1.22, -0.52, 1.62), T2, 26, 5.6)
ck(505, (1.38, -0.46, 1.68), T2, 26, 5.6)
# v204 B4: whip to the OR next door (a whip-cut between two whip frames), MAIN in scrubs lifts the covered mass, carries it to the Mayo stand
ck(510, (1.60, -0.50, 1.62), (3.40, 0.60, 1.50), 28, 5.6)
ck(511, (6.90, -1.00, 1.70), (5.00, 0.60, 1.45), 28, 5.6)
ck(522, (6.95, -1.05, 1.72), (6.35, 0.70, 1.10), 26, 5.6)
ck(552, (6.75, -0.35, 1.70), (6.33, 0.85, 1.15), 32, 5.6)
ck(595, (6.70, -0.20, 1.68), (6.42, 0.95, 1.32), 40, 5.6)
ck(628, (7.75, 0.50, 1.52), (6.80, 0.98, 1.13), 32, 8)
ck(662, (7.72, 0.42, 1.55), (6.74, 0.98, 1.14), 31, 8)
ck(696, (6.85, -0.25, 1.70), (6.35, 0.75, 1.15), 30, 5.6)
ck(716, (6.85, -0.22, 1.68), (6.35, 0.80, 1.22), 30, 5.6)
ck(728, (6.80, -0.25, 1.50), (8.20, 0.90, 1.45), 30, 5.6)
ck(729, (1.95, 0.30, 1.60), (2.70, 1.50, 1.45), 30, 5.6)
ck(745, (1.75, 0.55, 1.45), (1.45, 1.20, 0.98), 35, 8)
# B5: top-down 3/4 on the tray (dome), arc over it to reveal the cut half (opened)
ck(770, (1.42, 0.92, 1.20), (1.40, 1.22, 0.95), 40, 9)
ck(800, (1.60, 0.95, 1.13), (1.545, 1.23, 0.955), 50, 10)
# v203: reverse two-shot from the bench's far end: the cut mass in the foreground, MAIN reacting behind it (MAIN at least every 2 s)
ck(822, (0.95, 1.18, 1.31), (2.00, 1.12, 1.23), 26, 8)
ck(862, (1.00, 1.16, 1.30), (2.00, 1.12, 1.22), 26, 8)
# B6: limbs f887, hair f939, nails f973, spine f1059
ck(880, (1.585, 1.06, 1.065), (1.572, 1.25, 0.958), 58, 11)
ck(905, (1.590, 1.075, 1.060), (1.570, 1.25, 0.958), 60, 11)
ck(942, (1.50, 1.06, 1.05), (1.497, 1.25, 0.958), 58, 11)
ck(956, (1.50, 1.06, 1.05), (1.497, 1.25, 0.958), 58, 11)
ck(976, (1.00, 1.15, 1.30), (2.00, 1.15, 1.21), 26, 8)
ck(1003, (0.96, 1.17, 1.31), (2.00, 1.14, 1.22), 26, 8)        # v203: nails ring + MAIN reacting (reverse two-shot)
ck(1040, (1.47, 1.03, 1.00), (1.52, 1.22, 0.958), 55, 11)
ck(1095, (1.57, 1.05, 1.00), (1.57, 1.22, 0.958), 55, 11)
# B7: rise back over the bench with the tray and MAIN in view (no blank wall), his face, side frame, two-shot on the womb
ck(1112, (1.52, 0.62, 1.32), (1.70, 1.22, 1.00), 30, 8)
ck(1135, (1.75, 0.45, 1.40), (2.35, 1.05, 1.42), 30, 5.6)
FACE(1162, 0.65, 0.5, 38)
ck(1222, (2.45, -0.35, 1.65), (2.10, 1.30, 1.58), 28, 5.6)
ck(1290, (1.30, -0.50, 1.64), T2, 26, 5.6)
# B8: short push onto the twins (full screen ~0.8 s), quick whip to MAIN nodding
ck(1345, (1.50, -0.14, 1.70), SCM, 30, 8)          # v204: never full screen: monitor ~70% with the room around it
ck(1402, (1.54, -0.08, 1.70), SCM, 31, 8)
FACE(1432, 0.65, 0.45, 38)
FACE(1470, 0.62, 0.45, 39)
# B9: MCU of MAIN, then a medium with MAIN, his arm and the console in one frame (palm press f1588)
FACE(1505, 0.80, 0.6, 34)
FACE(1518, 0.80, 0.6, 34)
ck(1534, (2.40, 0.05, 1.52), (2.28, 1.05, 1.18), 24, 5.6)
ck(1600, (2.32, 0.08, 1.50), (2.25, 1.05, 1.18), 24, 5.6)
# B10: two-shot on the DNA, his face in the glow, short push onto the tumour (~0.8 s), arc to a wide
ck(1645, (1.25, -0.50, 1.63), T2, 26, 5.6)
ck(1672, (1.35, -0.42, 1.66), T2, 27, 5.6)
FACE(1684, 0.62, 0.4, 42)
FACE(1735, 0.58, 0.4, 43)
ck(1755, (1.50, -0.14, 1.70), SCM, 30, 8)
ck(1782, (1.54, -0.08, 1.70), SCM, 31, 8)
ck(1810, (1.40, -0.30, 1.68), T2, 27, 5.6)
ck(1845, (2.40, -0.35, 1.72), (2.12, 1.30, 1.52), 26, 5.6)
# B11: two-shots while the icons pop, a short push for "skeleton", whip across the room to the boy
ck(1880, (1.22, -0.50, 1.63), T2, 26, 5.6)
ck(1930, (1.40, -0.45, 1.68), T2, 27, 5.6)
ck(1975, (1.50, -0.10, 1.70), (1.70, 1.45, 1.68), 30, 8)
ck(2005, (1.50, -0.14, 1.70), SCM, 30, 8)
ck(2030, (1.54, -0.10, 1.70), SCM, 31, 8)
ck(2046, (0.55, -0.95, 1.75), (-0.75, 0.80, 1.00), 28, 5.6)
# END (v204): MAIN as the doctor at the boy's bedside, the boy turns to him; camera still pushing in at the last frame (no end card)
ck(2064, (-0.55, -0.60, 1.58), (-1.05, 0.95, 1.18), 30, 5.6)
ck(2115, (-0.60, -0.52, 1.55), (-1.06, 0.95, 1.24), 30, 5.6)
ck(FEND, (-0.66, -0.42, 1.52), (-1.08, 0.94, 1.28), 31, 5.6)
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
