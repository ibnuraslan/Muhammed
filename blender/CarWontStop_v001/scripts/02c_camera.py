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
    (T1(215), lambda f: P(-0.2, -7.6, 3.0), lambda f: P(4.0, 60.0, 4.0), 28),
    (T1(250), lambda f: P(0.6, -7.6, 3.0), lambda f: wpt(17.5, Y_BILL, 9.0, f), 30),
    (T1(300), lambda f: P(1.0, -7.4, 3.0), lambda f: wpt(17.5, Y_BILL, 9.0, f), 30),
    (T1(345), lambda f: P(1.0, -7.0, 2.9), lambda f: wpt(17.5, Y_BILL, 9.0, f).lerp(P(0, 20, 2), 0.3), 28),
    (T1(390), lambda f: P(-2.6, -3.4, 1.2), lambda f: P(-0.5, 0.5, 0.8), 24),
    (T1(425), lambda f: P(-2.7, 2.2, 1.1), lambda f: P(-0.4, 0.4, 0.8), 24),
    (T1(450), lambda f: P(-1.4, 5.2, 1.3), lambda f: P(0.0, 0.6, 1.0), 24),
    # ---- B2: push THROUGH the windshield into the cabin: the four of them, the knuckles, the needle at 120
    (A2,      lambda f: P(0.0, 4.7, 1.42), lambda f: P(0.0, 0.2, 1.12), 24),
    (T("B2", 32), lambda f: P(0.0, 2.7, 1.33), lambda f: P(0.0, 0.0, 1.16), 24),
    (T("B2", 55), lambda f: P(0.0, 1.05, 1.27), lambda f: P(0.0, -0.4, 1.14), 22),
    (T("B2", 72), lambda f: P(0.0, 0.50, 1.22), lambda f: P(0.0, -0.4, 1.13), 22),
    (T("B2", 110), lambda f: P(0.12, 0.50, 1.20), lambda f: face(MARK, f), 24),
    (T("B2", 160), lambda f: P(0.10, 0.56, 1.24), lambda f: rim_pt(150).lerp(rim_pt(30), 0.35).lerp(face(MARK, f), 0.35), 24),
    (T("B2", 185), lambda f: P(0.07, 0.52, 1.22), lambda f: P(0.1, 6.0, 1.2), 24),
    (T("B2", 205), lambda f: P(0.03, 0.48, 1.19), lambda f: face(WIFE, f), 24),
    (T("B2", 250), lambda f: P(0.02, 0.40, 1.32), lambda f: face(DAUG, f).lerp(face(BRO, f), 0.5), 22),
    (TE("B2", 48), lambda f: P(0.03, 0.44, 1.20), lambda f: P(0.05, 6.0, 1.0), 26),
    (TE("B2", 30), lambda f: P(0.04, 0.44, 1.12), lambda f: SPD, 30),
    (E2,      lambda f: P(0.04, 0.47, 1.08), lambda f: SPD, 34),
    # ---- B3: down into the footwell: the brake pedal stamped to the floor, no effect; back up to the needle
    (T("B3", 25), lambda f: P(-0.09, 0.52, 0.86), lambda f: PADc(f), 24),
    (T("B3", 55), lambda f: P(-0.10, 0.66, 0.60), lambda f: PADc(f), 22),
    (TE("B3", 60), lambda f: P(-0.10, 0.66, 0.58), lambda f: PADc(f), 22),
    (TE("B3", 25), lambda f: P(0.03, 0.48, 0.98), lambda f: SPD, 30),
    (E3,      lambda f: P(0.03, 0.46, 1.06), lambda f: SPD, 32),
    (T("B4", 14), lambda f: P(0.04, 0.30, 1.38), lambda f: P(0.05, 6.0, 1.3), 24),
    (T("B4", 24), lambda f: P(0.05, 0.05, 1.41), lambda f: face(BRO, f), 24),
    # ---- B4: up over the front seats: the brother-in-law on the phone, the daughter
    (T("B4", 45), lambda f: P(0.07, -0.20, 1.40), lambda f: face(BRO, f), 24),
    (T("B4", 120), lambda f: P(0.08, -0.29, 1.38), lambda f: face(BRO, f), 26),
    (T("B4", 200), lambda f: P(0.06, -0.29, 1.38), lambda f: face(DAUG, f), 26),
    (T("B4", 255), lambda f: P(0.07, -0.30, 1.38), lambda f: face(BRO, f), 26),
    (E4,       lambda f: P(0.06, -0.30, 1.37), lambda f: face(BRO, f), 28),
    # ---- B5: across the empty rear-left seat and OUT through its window; Mark seen through his window, slower cars torn past
    (T("B5", 30), lambda f: P(-0.40, -0.30, 1.28), lambda f: face(DAUG, f), 24),
    (T("B5", 44), lambda f: P(-0.62, -0.38, 1.24), lambda f: P(-2.0, 0.3, 1.2).lerp(face(MARK, f), 0.5), 24),
    (T("B5", 58), lambda f: P(-0.98, -0.42, 1.20), lambda f: P(-1.6, 0.6, 1.2).lerp(face(MARK, f), 0.6), 24),
    (T("B5", 95), lambda f: P(-1.70, 0.05, 1.24), lambda f: face(MARK, f), 26),
    (E5,      lambda f: P(-1.60, 0.40, 1.30), lambda f: face(MARK, f), 28),
    # ---- B6: up over the roof and away: the camera races ahead to the intersection full of stopped cars
    (T("B6", 12), lambda f: P(-2.0, 0.8, 1.8), lambda f: P(0.0, 30.0, 1.5), 26),
    (T("B6", 30), lambda f: P(-1.2, 2.6, 2.9), lambda f: P(0.0, 40.0, 1.5), 26),
    (T("B6", 55), lambda f: P(-0.4, 6.0, 6.0), lambda f: P(0.0, 120.0, 1.0), 28),
    (T("B6", 100), lambda f: P(0.5, dash_y(f), 14.0), lambda f: wpt(0.0, Y_INT, 1.0, f), 30),
    (T("B6", 160), lambda f: P(2.5, dash_y(f), 12.0), lambda f: wpt(0.0, Y_INT - 8, 1.0, f), 32),
    (T("B6", 205), lambda f: wpt(5.0, YH, 8.5, f), lambda f: wpt(-1.0, Y_INT - 12.0, 1.2, f), 32),
    (E6,       lambda f: wpt(5.5, YH + 4.0, 7.8, f), lambda f: wpt(-1.5, Y_INT - 8.0, 1.2, f), 32),
    # ---- B7: whip round, dive back up the road to the car, swoop over it and ride the hood: the countdown rushes under
    (T("B7", 18), lambda f: wpt(4.5, YH + 4.0, 8.0, f), lambda f: wpt(0.0, YH - 120.0, 2.0, f), 30),
    (T("B7", 55), lambda f: P(1.6, dive_y(f), 3.0), lambda f: P(0.0, 0.0, 1.0), 26),
    (T("B7", 105), lambda f: P(0.6, 7.0, 2.6), lambda f: P(0.0, 0.5, 1.1), 24),
    (T("B7", 140), lambda f: P(0.2, 3.4, 2.5), lambda f: P(0.0, 0.4, 1.2), 24),
    (T("B7", 160), lambda f: P(0.1, 2.6, 2.3), lambda f: P(-4.0, 2.8, 1.2), 24),
    (T("B7", 180), lambda f: P(0.0, 1.9, 1.95), lambda f: P(0.0, 40.0, 0.6), 24),
    (E7,       lambda f: P(0.0, 1.8, 1.90), lambda f: P(0.0, 60.0, 0.7), 24),
    # ---- B8: down through the windshield again: the brother-in-law shouting into the phone, then the red lights ahead
    (T("B8", 12), lambda f: P(0.0, 1.55, 1.50), lambda f: P(4.0, 1.2, 1.1), 24),
    (T("B8", 25), lambda f: P(0.0, 1.10, 1.32), lambda f: P(0.0, -0.4, 1.12), 22),
    (T("B8", 45), lambda f: P(0.0, 0.40, 1.30), lambda f: face(BRO, f), 24),
    (T("B8", 58), lambda f: P(0.04, 0.15, 1.41), lambda f: face(BRO, f), 24),
    (T("B8", 80), lambda f: P(0.07, -0.28, 1.39), lambda f: face(BRO, f), 26),
    (T("B8", 230), lambda f: P(0.07, -0.30, 1.38), lambda f: face(BRO, f), 28),
    (T("B8", 270), lambda f: P(0.0, -0.18, 1.41), lambda f: P(0.0, 30.0, 1.0), 24),
    (T("B8", 300), lambda f: P(0.0, -0.04, 1.22), lambda f: P(0.0, 30.0, 1.0), 24),
    (E8,       lambda f: P(0.0, 0.0, 1.20), lambda f: P(0.0, 40.0, 1.0), 24),
    # ---- B9: the daughter grabs her mother's hand; whip forward and rush at the red lights -> cut to black on 'hold on'
    (T("B9", 40), lambda f: P(-0.13, 0.04, 1.34), lambda f: face(DAUG, f).lerp(P(0.03, -0.30, 1.19), 0.40), 24),
    (T("B9", 110), lambda f: P(-0.12, 0.02, 1.33), lambda f: face(DAUG, f).lerp(P(0.03, -0.30, 1.19), 0.40), 24),
    (T("B9", 125), lambda f: P(0.05, 0.22, 1.36), lambda f: P(-0.37, 0.45, 1.2), 24),
    (T("B9", 140), lambda f: P(0.02, 0.30, 1.25), lambda f: face(MARK, f), 24),
    (T("B9", 165), lambda f: P(0.0, 0.32, 1.21), lambda f: P(0.0, 30.0, 1.0), 24),
    (T("B9", 205), lambda f: P(0.0, 0.42, 1.20), lambda f: P(0.0, 30.0, 1.0), 24),
    (END_BLACK - 8, lambda f: P(0.0, 1.40, 1.24), lambda f: P(0.0, 30.0, 1.0), 26),
    (END_BLACK, lambda f: P(0.0, 3.0, 1.20), lambda f: P(0.0, 30.0, 1.0), 28),
    (FRAME_END, lambda f: P(0.0, 3.0, 1.20), lambda f: P(0.0, 30.0, 1.0), 28),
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
key_hidden(WS, hide_ws); key_hidden(RL, hide_rl)
log("glass hidden ws", sorted(hide_ws)[:3], len(hide_ws), "rl", len(hide_rl))
# the hard cut to black right after 'hold on' (exposure keyed constant)
vs = sc.view_settings
vs.exposure = 0.0; vs.keyframe_insert("exposure", frame=1); vs.keyframe_insert("exposure", frame=END_BLACK - 1)
vs.exposure = -30.0; vs.keyframe_insert("exposure", frame=END_BLACK)
if sc.animation_data and sc.animation_data.action:
    for fc in iter_fcurves(sc.animation_data.action):
        if "exposure" in fc.data_path:
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
