# exec'd from film.py: the one camera. Keys (frame, location, target, lens, f-stop); PCHIP (monotone, no overshoot) through all keys,
# quaternion keys (no flips), focus on the target. Keys one frame apart = the plan's match-move (f547 fibres -> f548 dish fibres).
camd = bpy.data.cameras.new('FilmCam'); cam = OB.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.01; camd.clip_end = 60
camd.dof.use_dof = True; cam.rotation_mode = 'QUATERNION'
K = []
def ck(f, loc, tgt, lens, fs=5.6): K.append((f, V(loc), V(tgt), lens, fs))
def RB(f):   # robot 1 world position at frame f
    sc.frame_set(f); return OB['Robot'].matrix_world.translation.copy()
FA = V((0.05, 0.56, 1.58)); FC = V((0.60, 0.56, 1.58))
# B1 hook: MCU low 3/4 from his left/front, push to the clapping hands, whip down to the tank side view
ck(1, (0.80, -0.72, 1.32), (0.05, 0.48, 1.32), 30)   # v204: stronger push-in on the clap
ck(40, (0.44, -0.25, 1.31), (0.05, 0.42, 1.30), 37)
ck(72, (0.40, -0.22, 1.32), (0.06, 0.42, 1.34), 38)
ck(88, (0.38, -0.21, 1.32), (0.07, 0.42, 1.35), 38)
ck(89, RB(89) + V((0.03, -0.12, 0.21)), RB(89), 50, 8)   # v204: hard reframe (no headless whip)
ck(118, RB(118) + V((0.03, -0.12, 0.21)), RB(118), 50, 8)   # v202: above the open tank, no glass between lens and robot
# B2: the robot starts swimming (twitch f177, swims from f198), truck along with it
ck(160, RB(160) + V((0.03, -0.12, 0.21)), RB(160), 50, 8)
ck(200, RB(200) + V((-0.02, -0.115, 0.20)), RB(200), 52, 8)
ck(250, RB(250) + V((-0.06, -0.11, 0.21)), RB(250), 52, 8)
# B3: rise over the bench to the motor, then the motor in front with MAIN behind it
ck(251, (0.30, -0.46, 1.06), (0.16, 0.30, 1.22), 28, 5.6)   # v205: hard reframe: MAIN's face + the robot swimming in the tank
ck(312, (0.23, -0.51, 1.05), (0.12, 0.30, 1.22), 28, 5.6)
ck(313, (0.09, -0.62, 0.925), (-0.05, -0.30, 0.81), 50, 8)   # v205: hard reframe onto the motor (no headless pass)
ck(317, (0.08, -0.62, 0.92), (-0.05, -0.30, 0.81), 50, 8)
ck(335, (0.07, -0.63, 0.93), (-0.05, -0.30, 0.81), 50, 8)
ck(336, (0.12, -0.93, 1.02), (0.02, 0.10, 1.12), 30, 5.6)   # v205: hard reframe motor -> MAIN (no torso pass)
ck(345, (0.12, -0.92, 1.02), (0.02, 0.10, 1.12), 30, 5.6)
ck(361, (0.22, -0.85, 1.10), (0.12, 0.30, 1.28), 32, 5.6)
ck(374, (0.22, -0.84, 1.10), (0.12, 0.30, 1.28), 32, 5.6)
ck(375, RB(375) + V((0.06, -0.12, 0.22)), RB(375), 45, 8)   # v204: hard reframe (no headless whip)
# B4: dive back over the robot, orbit to the tails, push down onto the strip (match-move into the dish)
ck(395, RB(395) + V((0.06, -0.12, 0.22)), RB(395), 45, 8)   # v204: steep, water behind (no torso)
ck(430, RB(430) + V((0.10, -0.10, 0.17)), RB(430), 55, 8)
ck(480, RB(480) + V((0.008, -0.03, 0.165)), RB(480) + V((0.0, 0.0, 0.01)), 60, 11)
ck(547, RB(547) + V((0.002, -0.006, 0.135)), RB(547) + V((0.002, 0.0, 0.012)), 95, 11)
# B5: the two strips on aqua gel (top-down), tilt low, pull out to reveal the dish and MAIN at the microscope
ck(548, (-0.40, -0.006, 0.935), (-0.40, 0.0, 0.81), 95, 11)
ck(600, (-0.40, -0.16, 0.97), (-0.40, 0.0, 0.815), 55, 11)
ck(628, (-0.38, -0.22, 1.07), (-0.40, 0.0, 0.82), 45, 11)
ck(629, (-0.08, -0.84, 1.30), (-0.32, 0.42, 1.30), 30, 5.6)   # v203: hard reframe dish -> MAIN (no torso pass)
ck(700, (-0.02, -0.86, 1.30), (-0.32, 0.42, 1.28), 30, 5.6)
ck(722, (-0.04, -0.84, 1.28), (-0.33, 0.40, 1.26), 30, 5.6)
ck(723, (-0.40, -0.10, 1.02), (-0.40, 0.0, 0.81), 45, 11)   # v203: hard reframe MAIN -> dish
# B6: back down to the dish: frame joins, contract / stretch from a low side view, orbit along the frame
ck(765, (-0.40, -0.05, 0.98), (-0.40, 0.0, 0.81), 50, 11)
ck(810, (-0.42, -0.19, 0.97), (-0.40, 0.0, 0.82), 55, 11)   # v203: higher, bench behind the strips
ck(880, (-0.27, -0.18, 0.86), (-0.40, 0.0, 0.815), 55, 11)
ck(950, (-0.24, -0.08, 0.88), (-0.40, 0.0, 0.815), 55, 11)
# B7: time-lapse medium: dish front, day pad and clock above, MAIN behind; then push in on the thickening strips
ck(1000, (-0.22, -0.95, 1.20), (-0.48, 0.40, 1.25), 30, 5.6)
ck(1060, (-0.42, -1.05, 1.25), (-0.52, 0.40, 1.32), 30, 5.6)
ck(1130, (-0.60, -0.95, 1.22), (-0.50, 0.40, 1.28), 30, 5.6)
ck(1155, (-0.58, -0.95, 1.22), (-0.50, 0.40, 1.28), 30, 5.6)
ck(1156, (-0.42, -0.30, 1.25), (-0.40, 0.02, 0.82), 38, 8)   # v203: hard reframe MAIN -> steep top-down
ck(1205, (-0.42, -0.26, 1.05), (-0.40, 0.0, 0.82), 45, 8)
ck(1250, (-0.40, -0.20, 0.89), (-0.40, 0.0, 0.815), 55, 11)
# B8: dish in the foreground, rack to MAIN (open palms), rack back to the strips still pumping
ck(1268, (-0.43, -0.25, 1.10), (-0.40, 0.0, 0.82), 40, 8)
ck(1269, (-0.48, -0.66, 1.12), (-0.32, 0.55, 1.38), 30, 5.6)   # v203: hard reframe dish -> MAIN
ck(1288, (-0.48, -0.62, 1.10), (-0.32, 0.55, 1.36), 30, 5.6)
ck(1335, (-0.40, -0.62, 1.05), (-0.30, 0.55, 1.28), 30, 5.6)
ck(1350, (-0.40, -0.62, 1.06), (-0.30, 0.55, 1.29), 30, 5.6)
ck(1351, (-0.38, -0.26, 0.90), (-0.40, 0.0, 0.815), 55, 11)   # v203: hard reframe MAIN -> dish
ck(1380, (-0.38, -0.24, 0.89), (-0.40, 0.0, 0.815), 55, 11)
# B9: front 3/4 from his left: tweezers in his left hand carry the strip to the build robot; drop to robot level; tail profile
ck(1410, (-0.37, 0.24, 0.875), (-0.12, 0.20, 0.825), 60, 11)   # v203: side macro from -X, tank and box behind (no torso, hand out of frame)   # v203: side macro from +X, lab behind (no torso)
ck(1448, (-0.36, 0.23, 0.86), (-0.12, 0.20, 0.818), 70, 11)
ck(1490, (-0.36, 0.225, 0.855), (-0.12, 0.20, 0.815), 70, 11)
ck(1545, (-0.24, 0.06, 0.86), (-0.14, 0.20, 0.81), 60, 11)
ck(1641, (-0.21, 0.035, 0.87), (-0.14, 0.20, 0.81), 58, 11)
# B10: the stimulator box with the logo square to camera, his finger presses the button, follow the cable, crane over the tank
ck(1643, (0.66, -0.74, 1.16), (0.68, 0.25, 1.22), 30, 8)   # v202: his face in shot above the logo box
ck(1695, (0.62, -0.72, 1.18), (0.66, 0.25, 1.24), 30, 8)
ck(1707, (0.61, -0.71, 1.18), (0.66, 0.25, 1.24), 30, 8)
ck(1708, RB(1708) + V((0.03, -0.11, 0.27)), RB(1708), 48, 8)   # v203: hard reframe (no torso sweep)
ck(1718, RB(1718) + V((0.02, -0.10, 0.26)), RB(1718), 50, 8)   # v203: fast move to a close top view of the robot
ck(1750, RB(1750) + V((0.0, -0.07, 0.24)), RB(1750), 55, 8)
ck(1795, RB(1795) + V((0.0, -0.08, 0.26)), RB(1795), 52, 8)
# B11: low along the tank floor, the leader overtakes its twin, push to its strip, pull out and swing to MAIN with the logo mug
ck(1796, RB(1796) + V((0.04, -0.10, 0.20)), RB(1796) + V((0.02, 0.03, 0.0)), 40, 8)   # v204: top-down race on the water (wakes)
ck(1845, RB(1845) + V((0.02, -0.10, 0.19)), RB(1845) + V((0.0, 0.02, 0.0)), 42, 8)
ck(1900, RB(1900) + V((0.0, -0.08, 0.16)), RB(1900), 52, 11)
ck(1950, RB(1950) + V((0.0, -0.06, 0.13)), RB(1950) + V((0.0, 0.0, 0.006)), 65, 11)
ck(1958, RB(1958) + V((0.0, -0.06, 0.13)), RB(1958) + V((0.0, 0.0, 0.006)), 65, 11)
ck(1959, (0.62, -0.74, 1.40), (0.58, 0.40, 1.50), 32, 5.6)   # v203: hard reframe strip macro -> MAIN
ck(1995, (0.66, -0.80, 1.30), (0.56, 0.30, 1.36), 30, 5.6)
ck(2035, (1.12, -0.86, 1.12), (0.76, 0.30, 1.20), 28, 5.6)
ck(FEND, (1.06, -0.80, 1.16), (0.72, 0.34, 1.24), 29, 5.6)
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
