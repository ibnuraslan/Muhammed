# CarWontStop v001 stage B part 3 (exec'd by 02_animate.py): the ONE camera (car frame), keyed every frame.
# Waypoints (frame, position, look-at, lens) are interpolated with monotone cubics (no overshoot); the horizon stays level
# (look-at with world up). World-fixed moments use the scroll: a point at world y Yw is at car-frame y = Yw - S(f).
def P(*v): return Vector(v)
def face(rig, f): fs(f); return (Wh(rig, "eye.L") + Wh(rig, "eye.R")) / 2
def wpt(x, yw, z, f): return Vector((x, yw - S(f), z))
SPD = Vector(sc["SPEEDO_C"])
PADc = lambda f: pad_frame(f)[0]
YC = S(T1(14))                       # the opening low camera stands still on the road; the car passes it at ~f14
YH = Y_INT - 36.0                # the hover point before the queue (world y)
def dash_y(f):
    """B6: the camera races ahead of the car to the intersection (speed ramp), car-frame y"""
    a, e = B["B6"]; f0 = a + 55; f1 = a + 205
    u = min(1.0, max(0.0, (f - f0) / (f1 - f0))); u = u * u * (3 - 2 * u)
    return 6.0 + (YH - S(f) - 6.0) * u
def dive_y(f):
    """B7: from the hover back down the road to meet the car"""
    a, e = B["B7"]; f0 = a + 12; f1 = a + 80
    u = min(1.0, max(0.0, (f - f0) / (f1 - f0))); u = u * u * (3 - 2 * u)
    return (YH - S(f)) * (1 - u) + 7.0 * u
A1, E1 = B["B1"]; A2, E2 = B["B2"]; A3, E3 = B["B3"]; A4, E4 = B["B4"]; A5, E5 = B["B5"]
A6, E6 = B["B6"]; A7, E7 = B["B7"]; A8, E8 = B["B8"]; A9, E9 = B["B9"]
WP = [
    # ---- B1: on the road surface, the car blasts past the lens (sparks), then the camera chases it
    (T1(1),   lambda f: wpt(-3.1, YC, 0.28, f), lambda f: P(-0.9, 2.0, 0.45), 20),
    (T1(6),   lambda f: wpt(-3.1, YC, 0.28, f), lambda f: P(-0.9, 1.6, 0.45), 20),
    (T1(11),  lambda f: wpt(-3.1, YC, 0.30, f), lambda f: P(-0.9, 0.8, 0.45), 20),
    (T1(16),  lambda f: wpt(-3.1, YC, 0.32, f), lambda f: P(-0.9, -0.6, 0.45), 20),
    (T1(22),  lambda f: wpt(-3.0, YC, 0.36, f), lambda f: P(-0.6, -1.8, 0.5), 20),
    (T1(32),  lambda f: wpt(-2.8, YC, 0.45, f), lambda f: P(-0.3, -2.2, 0.6), 22),
    (T1(60),  lambda f: P(-2.2, -14.0, 1.0), lambda f: P(-0.2, 0.0, 0.8), 26),
    (T1(100), lambda f: P(-1.0, -9.0, 2.3), lambda f: P(0.0, 40.0, 3.0), 30),
    (T1(150), lambda f: P(-0.6, -8.2, 2.6), lambda f: wpt(0.0, Y_SIGN, 6.6, f).lerp(P(0, 60, 3), 0.25), 30),
    (T1(190), lambda f: P(-0.4, -7.8, 2.9), lambda f: wpt(0.0, Y_SIGN, 7.0, f).lerp(P(0, 60, 3), 0.15), 28),
    (T1(215), lambda f: P(1.2, -8.6, 3.6), lambda f: P(0.0, 0.0, 0.9).lerp(wpt(17.5, Y_BILL, 9.0, f), 0.55), 24),
    (T1(250), lambda f: P(2.0, -8.8, 3.8), lambda f: P(0.0, 0.0, 0.9).lerp(wpt(17.5, Y_BILL, 9.0, f), 0.55), 24),
    (T1(300), lambda f: P(2.4, -8.4, 3.6), lambda f: P(0.0, 0.0, 0.9).lerp(wpt(17.5, Y_BILL, 9.0, f), 0.50), 24),
    (T1(345), lambda f: P(1.2, -6.5, 2.6), lambda f: P(0.0, 1.0, 0.8), 24),
    (T1(390), lambda f: P(-2.6, -3.4, 1.2), lambda f: P(-0.5, 0.5, 0.8), 24),
    (T1(425), lambda f: P(-2.7, 2.2, 1.1), lambda f: P(-0.4, 0.4, 0.8), 24),
    (T1(450), lambda f: P(-1.4, 5.2, 1.3), lambda f: P(0.0, 0.6, 1.0), 24),
    # ---- B2: through the windshield; Mark ('Mark Saylor was driving'), his hands on the wheel, the wife, the back seat
    (A2,      lambda f: P(0.0, 4.6, 1.42), lambda f: P(0.0, 0.1, 1.15), 24),
    (T("B2", 32), lambda f: P(0.0, 2.6, 1.38), lambda f: P(0.0, 0.0, 1.16), 24),
    (T("B2", 55), lambda f: P(0.0, 1.10, 1.34), lambda f: P(0.0, -0.3, 1.14), 22),
    (T("B2", 75), lambda f: P(-0.02, 0.48, 1.30), lambda f: face(MARK, f).lerp(face(WIFE, f), 0.4), 22),
    (T("B2", 115), lambda f: P(0.02, 0.48, 1.29), lambda f: face(MARK, f), 24),
    (T("B2", 150), lambda f: P(0.04, 0.50, 1.31), lambda f: rim_pt(150).lerp(rim_pt(30), 0.4).lerp(face(MARK, f), 0.45), 24),
    (T("B2", 168), lambda f: P(0.03, 0.48, 1.31), lambda f: face(MARK, f).lerp(face(WIFE, f), 0.5), 24),
    (T("B2", 185), lambda f: P(0.02, 0.47, 1.30), lambda f: face(WIFE, f), 24),
    (T("B2", 215), lambda f: P(0.0, 0.36, 1.40), lambda f: face(DAUG, f), 22),
    (T("B2", 265), lambda f: P(0.03, 0.34, 1.40), lambda f: face(DAUG, f).lerp(face(BRO, f), 0.55), 22),
    (E2,      lambda f: P(0.03, 0.40, 1.30), lambda f: face(WIFE, f).lerp(SPD, 0.5), 24),
    # ---- B3: the needle at 120, down past the console to the pedal: stamped to the floor three times; back up
    (T("B3", 20), lambda f: P(0.04, 0.46, 1.10), lambda f: SPD, 30),
    (T("B3", 45), lambda f: P(0.05, 0.50, 0.86), lambda f: PADc(f).lerp(SPD, 0.3), 24),
    (T("B3", 70), lambda f: P(0.06, 0.62, 0.64), lambda f: PADc(f) + Vector((0, 0, 0.06)), 24),
    (TE("B3", 40), lambda f: P(0.05, 0.60, 0.66), lambda f: PADc(f) + Vector((0, 0, 0.06)), 24),
    (TE("B3", 10), lambda f: P(0.04, 0.40, 1.10), lambda f: face(MARK, f), 24),
    (E3,      lambda f: P(0.03, 0.30, 1.30), lambda f: face(MARK, f), 24),
    # ---- B4: along the roof centre (above the headrests) to the brother-in-law on the phone; a slow orbit, the daughter
    (T("B4", 40), lambda f: P(0.03, 0.02, 1.41), lambda f: face(BRO, f), 24),
    (T("B4", 110), lambda f: P(0.08, -0.24, 1.40), lambda f: face(BRO, f), 26),
    (T("B4", 170), lambda f: P(0.02, -0.28, 1.40), lambda f: face(DAUG, f), 26),
    (T("B4", 215), lambda f: P(0.00, -0.26, 1.40), lambda f: face(DAUG, f).lerp(face(BRO, f), 0.5), 26),
    (T("B4", 280), lambda f: P(0.10, -0.30, 1.39), lambda f: face(BRO, f), 28),
    (E4,       lambda f: P(0.12, -0.22, 1.39), lambda f: face(BRO, f), 28),
    # ---- B5: 'Mark kept trying the brakes': forward along the roof to his strained face (3/4 front), pushing in
    (T("B5", 50), lambda f: P(0.02, 0.28, 1.36), lambda f: face(MARK, f), 24),
    (T("B5", 100), lambda f: P(-0.04, 0.46, 1.30), lambda f: face(MARK, f), 26),
    (E5,      lambda f: P(-0.05, 0.50, 1.29), lambda f: face(MARK, f), 28),
    # ---- B6: back out through the windshield (their faces through the glass), over the roof, then a long lens past the
    #          roof at the intersection ahead full of stopped cars
    (T("B6", 30), lambda f: P(0.0, 0.85, 1.34), lambda f: face(MARK, f).lerp(face(WIFE, f), 0.5), 24),
    (T("B6", 60), lambda f: P(0.0, 2.2, 1.55), lambda f: P(0.0, 0.0, 1.15), 24),
    (T("B6", 95), lambda f: P(1.5, 1.6, 1.9), lambda f: P(0.3, 0.0, 1.2), 24),
    (T("B6", 130), lambda f: P(0.6, -4.0, 3.0), lambda f: P(0.0, 6.0, 0.8), 30),
    (T("B6", 200), lambda f: P(0.4, -4.6, 2.7), lambda f: P(0.0, 14.0, 0.9), 32),
    (E6,       lambda f: P(0.3, -4.8, 2.6), lambda f: P(0.0, 14.0, 0.9), 32),
    # ---- B7: off the roof and ahead of the car: it rushes at the lens, the camera swoops over and rides the hood while
    #          the countdown paint rushes under and the red lights grow
    (T("B7", 30), lambda f: P(1.6, 0.4, 3.2), lambda f: P(0.0, 0.6, 1.2), 26),
    (T("B7", 75), lambda f: P(0.8, 9.0, 2.0), lambda f: P(0.0, 0.5, 1.0), 24),
    (T("B7", 120), lambda f: P(0.4, 6.0, 1.8), lambda f: P(0.0, 0.5, 1.1), 24),
    (T("B7", 150), lambda f: P(0.4, 3.2, 2.1), lambda f: P(0.0, 0.3, 1.15), 24),
    (T("B7", 170), lambda f: P(0.3, 2.4, 2.2), lambda f: P(0.0, 0.5, 1.30), 24),
    (T("B7", 182), lambda f: P(0.15, 0.5, 2.35), lambda f: P(0.0, -0.6, 1.2), 24),
    (T("B7", 196), lambda f: P(0.10, -1.75, 2.05), lambda f: P(0.0, 1.5, 1.0), 24),
    (T("B7", 206), lambda f: P(-0.02, -1.60, 1.32), lambda f: P(-0.03, 4.0, 0.9), 22),
    (T("B7", 218), lambda f: P(-0.02, -0.95, 1.33), lambda f: P(-0.04, 5.0, 0.8), 22),
    (T("B7", 232), lambda f: P(-0.02, -0.48, 1.33), lambda f: P(-0.05, 6.0, 0.75), 22),
    (E7,       lambda f: P(-0.02, -0.40, 1.32), lambda f: P(-0.05, 6.0, 0.75), 22),
    # ---- B8: turn and drop back through the windshield; the brother-in-law shouting; then forward over the heads
    (T("B8", 25), lambda f: P(0.0, 0.28, 1.33), lambda f: P(-0.05, 8.0, 0.8), 22),
    (T("B8", 50), lambda f: P(0.0, 0.38, 1.34), lambda f: face(MARK, f), 24),
    (T("B8", 70), lambda f: P(0.0, 0.40, 1.34), lambda f: face(BRO, f).lerp(face(DAUG, f), 0.5), 24),
    (T("B8", 100), lambda f: P(0.05, -0.18, 1.41), lambda f: face(BRO, f), 26),
    (T("B8", 240), lambda f: P(0.10, -0.30, 1.39), lambda f: face(BRO, f), 28),
    (T("B8", 300), lambda f: P(-0.08, -0.10, 1.37), lambda f: P(-0.40, 1.5, 0.72), 20),
    (E8,       lambda f: P(-0.10, -0.08, 1.36), lambda f: P(-0.40, 1.5, 0.72), 20),
    # ---- B9: the daughter throws her hands onto the seats (terrified), Mark braced, then the rush at the red lights
    (T("B9", 40), lambda f: P(0.02, -0.20, 1.41), lambda f: face(DAUG, f), 24),
    (T("B9", 105), lambda f: P(0.04, -0.24, 1.41), lambda f: face(DAUG, f), 26),
    (T("B9", 140), lambda f: P(0.02, 0.30, 1.34), lambda f: face(MARK, f), 24),
    (T("B9", 165), lambda f: P(0.0, 0.34, 1.30), lambda f: P(0.0, 25.0, 0.9), 24),
    (END_BLACK - 30, lambda f: P(0.0, 2.8, 1.28), lambda f: P(0.0, 30.0, 0.85), 24),
    (END_BLACK - 8, lambda f: P(0.0, 6.5, 0.95), lambda f: P(0.0, 30.0, 0.8), 24),
    (END_BLACK, lambda f: P(0.0, 8.0, 0.92), lambda f: P(0.0, 30.0, 0.8), 24),
    (FRAME_END, lambda f: P(0.0, 8.0, 0.92), lambda f: P(0.0, 30.0, 0.8), 24),
]
WP.sort(key=lambda w: w[0])
log("camera waypoints", len(WP))
# evaluate the waypoints, then densify the world-fixed / moving-target stretches: every frame the target functions are
# evaluated at that frame (so tracked faces and the scrolling sign stay framed) and blended by the monotone weights.
frames = [w[0] for w in WP]
def seg(f):
    for i in range(len(WP) - 1):
        if WP[i][0] <= f <= WP[i + 1][0]: return i
    return len(WP) - 2
cam_d = bpy.data.cameras.new("CAM_Film"); CAM = bpy.data.objects.new("CAM_Film", cam_d); sc.collection.objects.link(CAM); sc.camera = CAM
cam_d.sensor_fit = 'AUTO'; cam_d.sensor_width = 36.0; cam_d.clip_start = 0.02; cam_d.clip_end = 2500
cam_d.dof.use_dof = True; cam_d.dof.aperture_blades = 7
CAM.rotation_mode = 'QUATERNION'
# positions/targets: evaluate each waypoint's lambdas at EVERY frame and blend with monotone-cubic weights between the
# two surrounding waypoints (a moving 'track' that keeps velocity continuous)
def hermite_u(f, i):
    f0, f1 = WP[i][0], WP[i + 1][0]; u = (f - f0) / max(1e-6, (f1 - f0)); return u * u * (3 - 2 * u)
pos_keys = {}; tgt_keys = {}; lens_keys = {}
for f in range(1, FRAME_END + 1):
    i = seg(f); u = hermite_u(f, i)
    p0, p1 = WP[i][1](f), WP[i + 1][1](f); t0, t1 = WP[i][2](f), WP[i + 1][2](f)
    pos_keys[f] = p0.lerp(p1, u); tgt_keys[f] = t0.lerp(t1, u); lens_keys[f] = WP[i][3] + (WP[i + 1][3] - WP[i][3]) * u
# smooth the position path a little (removes the velocity kinks of the smoothstep at waypoints) with a centred window
def smooth_track(keys, rad):
    out = {}
    fr = sorted(keys)
    for f in fr:
        acc = Vector(); wsum = 0.0
        for d in range(-rad, rad + 1):
            g = min(max(f + d, fr[0]), fr[-1]); w = 1.0 - abs(d) / (rad + 1); acc += keys[g] * w; wsum += w
        out[f] = acc / wsum
    return out
POS = smooth_track(pos_keys, 6); TGT = smooth_track(tgt_keys, 6)
# keep the world-fixed opening exact (the car passing the lens), no smoothing there
for f in range(1, int(T1(40))): POS[f] = pos_keys[f]; TGT[f] = tgt_keys[f]
prev_q = None
for f in range(1, FRAME_END + 1):
    p = POS[f]; t = TGT[f]
    d = (t - p)
    if d.length < 1e-4: d = Vector((0, 1, 0))
    q = d.normalized().to_track_quat('-Z', 'Y')
    if prev_q is not None and prev_q.dot(q) < 0: q = -q
    prev_q = q
    CAM.location = p; CAM.keyframe_insert("location", frame=f)
    CAM.rotation_quaternion = q; CAM.keyframe_insert("rotation_quaternion", frame=f)
    cam_d.lens = lens_keys[f]; cam_d.keyframe_insert("lens", frame=f)
    dist = (t - p).length
    cam_d.dof.focus_distance = min(dist, 400.0); cam_d.dof.keyframe_insert("focus_distance", frame=f)
    # shallow focus on close-ups/macros (quality bar), deep focus on the wide exterior moves
    fst = 2.8 if dist < 0.6 else (4.0 if dist < 1.5 else 11.0)
    cam_d.dof.aperture_fstop = fst; cam_d.dof.keyframe_insert("aperture_fstop", frame=f)
set_interp(CAM, 'LINEAR'); set_interp(cam_d, 'LINEAR')
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.35
# max turn per frame (whips <= 60 deg/frame) and max step
mx_turn = 0; mx_step = 0
for f in range(2, FRAME_END + 1):
    a = (TGT[f] - POS[f]).normalized(); b = (TGT[f - 1] - POS[f - 1]).normalized()
    if math.degrees(a.angle(b)) > 40: log('FAST TURN', f, round(math.degrees(a.angle(b)), 1))
    mx_turn = max(mx_turn, math.degrees(a.angle(b))); mx_step = max(mx_step, (POS[f] - POS[f - 1]).length)
log("camera max turn deg/frame", round(mx_turn, 1), "max step m/frame", round(mx_step, 2))
# glass the lens passes through is hidden for the crossing frames (no glass-in-lens frames)
WS = O["Windshield_UCB_GLASS_CLEAN_0"]; RL = O["Glass_door_RL_UCB_GLASS_CLEAN_0"]
def ws_side(p): return (p.z - 1.0) * (0.26 - 1.04) - (p.y - 1.04) * (1.44 - 1.0)
hide_ws = set(); hide_rl = set()
for f in range(2, FRAME_END + 1):
    a_, b_ = POS[f - 1], POS[f]
    if abs(b_.x) < 0.75 and (ws_side(a_) > 0) != (ws_side(b_) > 0): hide_ws.update(range(f - 4, f + 4))
    if -0.85 < b_.y < -0.05 and ((a_.x + 0.79) > 0) != ((b_.x + 0.79) > 0): hide_rl.update(range(f - 4, f + 4))
def key_hidden(o, frames):
    vis(o, 1, True)
    for f in sorted(frames):
        if f - 1 not in frames: vis(o, f, False)
        if f + 1 not in frames: vis(o, f + 1, True)
RW = O["Rear_window_UCB_GLASS_CLEAN_0"]
def rw_side(p): return (p.z - 1.06) * (-1.08 + 1.79) - (p.y + 1.79) * (1.45 - 1.06)
hide_rw = set()
for f in range(2, FRAME_END + 1):
    a_, b_ = POS[f - 1], POS[f]
    if abs(b_.x) < 0.67 and -1.85 < b_.y < -1.0 and (rw_side(a_) > 0) != (rw_side(b_) > 0): hide_rw.update(range(f - 4, f + 4))
key_hidden(WS, hide_ws); key_hidden(RL, hide_rl); key_hidden(RW, hide_rw); log("rear glass hidden", len(hide_rw))
log("glass hidden ws", sorted(hide_ws)[:3], len(hide_ws), "rl", len(hide_rl))
# the hard cut to black right after 'hold on' (exposure keyed constant)
vs = sc.view_settings
vs.exposure = 0.0; vs.keyframe_insert("exposure", frame=1); vs.keyframe_insert("exposure", frame=END_BLACK - 1)
vs.exposure = -30.0; vs.keyframe_insert("exposure", frame=END_BLACK)
if sc.animation_data and sc.animation_data.action:
    for fc in iter_fcurves(sc.animation_data.action):
        if "exposure" in fc.data_path:
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
