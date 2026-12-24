# exec'd last. ONE camera on a PCHIP path through the plan's framings, keyed every frame, level horizon (track '-Z' up 'Y').
camd = bpy.data.cameras.new('FilmCam'); CAM = bpy.data.objects.new('FilmCam', camd); sc.collection.objects.link(CAM); sc.camera = CAM
camd.clip_start = 0.01; camd.clip_end = 80; camd.sensor_width = 36
HOOK_P, HOOK_T = (0.88, -0.42, 1.30), (0.50, 0.45, 1.36)
WP = [
    # S1 hook: face + brush hand, then crane pull-back to the 3/4 high wide
    (1, HOOK_P, HOOK_T, 28),
    (40, (0.92, -0.47, 1.32), (0.50, 0.43, 1.34), 28),
    (70, (1.05, -0.80, 1.55), (0.45, 0.42, 1.20), 26),
    (130, (1.65, -1.70, 2.15), (0.30, 0.25, 0.95), 24),
    (185, (1.85, -2.55, 2.55), (0.20, 0.15, 0.85), 22),
    # S2 the massive jar: drop to jar-mid height, dolly in
    (240, (0.95, -2.55, 1.20), (0.25, 0.20, 0.80), 22),
    (300, (0.85, -2.25, 1.02), (0.30, 0.15, 0.85), 23),
    # S3 whip right to the broken sister jar (wine / oil), push, whip back
    (322, (1.25, -2.45, 1.25), (1.15, -0.35, 0.75), 24),
    (440, (1.30, -2.25, 1.20), (1.17, -0.30, 0.75), 26),
    (470, (1.75, -1.05, 2.05), (0.10, 0.15, 1.25), 24),
    # S4 lid push, crane up over the mouth, slow top-down rotation
    (530, (1.80, -1.15, 2.15), (0.05, 0.10, 1.20), 24),
    (585, (-0.20, -0.45, 2.60), (0.0, 0.0, 0.45), 38),
    (660, (-0.05, -0.50, 2.70), (0.0, 0.0, 0.35), 40),
    (750, (0.25, -0.45, 2.65), (0.0, 0.0, 0.40), 40),
    # S5 evidence orbit: wall (his left), glass, bones
    (805, (1.20, -2.30, 1.45), (0.70, 0.30, 0.95), 22),
    (870, (0.35, -1.75, 1.40), (1.45, 0.45, 0.85), 22),
    (930, (1.00, -2.45, 1.45), (0.30, -0.70, 0.62), 22),
    (965, (0.95, -2.40, 1.50), (0.25, -0.65, 0.65), 22),
    (1015, (-1.65, -1.65, 2.30), (-0.70, 0.10, 0.50), 22),
    (1050, (-1.60, -1.50, 2.35), (-0.65, 0.15, 0.55), 22),
    # S6 ash: high 3/4 over the mouth, push in; ash puff transition f1195-1240
    (1090, (-0.78, -0.78, 2.70), (0.0, 0.0, 1.17), 20),
    (1170, (-0.68, -0.68, 2.60), (0.0, 0.0, 1.08), 21),
    (1215, (-1.05, -1.35, 1.75), (0.0, 0.0, 0.85), 22),          # v202: pull back to a sharp wide on the jar (no puff, no close pass)
    # S7 the past: shin-height along the footprints, then a crane up to the lidded jar with the fire behind
    (1250, (-1.75, -1.30, 0.50), (-0.25, 0.45, 0.35), 22),
    (1320, (-1.70, -1.75, 0.95), (-0.15, 0.35, 0.55), 22),
    (1395, (-1.15, -2.30, 1.75), (0.0, 0.25, 1.05), 22),
    # S8 hiding: low behind the fallen block, rise and peek
    (1425, (-0.80, -2.55, 0.38), (0.0, 0.0, 0.85), 26),
    (1490, (-0.78, -2.50, 0.64), (0.0, 0.0, 0.95), 27),
    # S9 fire out, rebuild: high 3/4 wide crane with a -30 deg orbit
    (1560, (2.30, -3.00, 3.20), (0.0, 0.0, 0.60), 20),
    (1620, (1.30, -3.70, 3.30), (0.0, 0.20, 1.00), 20),
    (1665, (0.60, -3.50, 2.70), (0.0, 0.25, 1.10), 21),
    (1700, (0.35, -3.20, 2.50), (0.0, 0.20, 1.30), 22),
    # S10 section: crane down the cut face (front half dropped away)
    (1730, (0.25, -3.00, 2.40), (0.0, 0.20, 1.35), 22),
    (1830, (0.10, -2.40, 0.95), (0.0, 0.20, 0.70), 23),
    # S11 1,600 years: pull back to see the strata stack, push in to the body, whip up to MAIN (loop)
    (1880, (0.20, -3.60, 1.75), (0.0, 0.30, 1.35), 21),
    (1975, (0.25, -3.70, 1.90), (0.0, 0.30, 1.40), 21),
    (2060, (0.05, -1.45, 0.80), (0.0, 0.15, 0.48), 27),
    (2100, (0.0, -1.25, 0.82), (0.0, 0.15, 0.50), 28),
    (2112, (0.97, -0.52, 1.36), (0.50, 0.43, 1.34), 27),
    (FEND, (0.89, -0.43, 1.30), (0.50, 0.45, 1.36), 28),
]
WP_V201 = [
    # S1 hook: face + brush hand, then crane pull-back to the 3/4 high wide
    (1, HOOK_P, HOOK_T, 28),
    (40, (0.92, -0.47, 1.32), (0.50, 0.43, 1.34), 28),
    (70, (1.05, -0.80, 1.55), (0.45, 0.42, 1.20), 26),
    (130, (1.65, -1.70, 2.15), (0.30, 0.25, 0.95), 24),
    (185, (1.85, -2.55, 2.55), (0.20, 0.15, 0.85), 22),
    # S2 the massive jar: drop to jar-mid height, dolly in
    (240, (0.95, -2.55, 1.20), (0.25, 0.20, 0.80), 22),
    (300, (0.85, -2.25, 1.02), (0.30, 0.15, 0.85), 23),
    # S3 whip right to the broken sister jar (wine / oil), push, whip back
    (322, (1.25, -2.45, 1.25), (1.15, -0.35, 0.75), 24),
    (440, (1.30, -2.25, 1.20), (1.17, -0.30, 0.75), 26),
    (470, (1.75, -1.05, 2.05), (0.10, 0.15, 1.25), 24),
    # S4 lid push, crane up over the mouth, slow top-down rotation
    (530, (1.80, -1.15, 2.15), (0.05, 0.10, 1.20), 24),
    (585, (-0.20, -0.45, 2.60), (0.0, 0.0, 0.45), 38),
    (660, (-0.05, -0.50, 2.70), (0.0, 0.0, 0.35), 40),
    (750, (0.25, -0.45, 2.65), (0.0, 0.0, 0.40), 40),
    # S5 evidence orbit: wall (his left), glass, bones
    (805, (1.20, -2.30, 1.45), (0.70, 0.30, 0.95), 22),
    (870, (0.35, -1.75, 1.40), (1.45, 0.45, 0.85), 22),
    (930, (1.00, -2.45, 1.45), (0.30, -0.70, 0.62), 22),
    (965, (0.95, -2.40, 1.50), (0.25, -0.65, 0.65), 22),
    (1015, (-1.65, -1.65, 2.30), (-0.70, 0.10, 0.50), 22),
    (1050, (-1.60, -1.50, 2.35), (-0.65, 0.15, 0.55), 22),
    # S6 ash: high 3/4 over the mouth, push in; ash puff transition f1195-1240
    (1090, (-0.78, -0.78, 2.70), (0.0, 0.0, 1.17), 20),
    (1170, (-0.68, -0.68, 2.60), (0.0, 0.0, 1.08), 21),
    (1215, (-0.45, -0.70, 1.45), (-0.30, 0.20, 0.40), 26),
    # S7 the past: shin-height along the footprints, then a crane up to the lidded jar with the fire behind
    (1250, (-1.75, -1.30, 0.50), (-0.25, 0.45, 0.35), 22),
    (1320, (-1.70, -1.75, 0.95), (-0.15, 0.35, 0.55), 22),
    (1395, (-1.15, -2.30, 1.75), (0.0, 0.25, 1.05), 22),
    # S8 hiding: low behind the fallen block, rise and peek
    (1425, (-0.80, -2.55, 0.38), (0.0, 0.0, 0.85), 26),
    (1490, (-0.78, -2.50, 0.64), (0.0, 0.0, 0.95), 27),
    # S9 fire out, rebuild: high 3/4 wide crane with a -30 deg orbit
    (1560, (2.30, -3.00, 3.20), (0.0, 0.0, 0.60), 20),
    (1690, (1.20, -3.60, 3.90), (0.0, 0.20, 1.20), 20),
    # S10 section: crane down the cut face (front half dropped away)
    (1730, (0.25, -3.00, 2.40), (0.0, 0.20, 1.35), 22),
    (1830, (0.10, -2.40, 0.95), (0.0, 0.20, 0.70), 23),
    # S11 1,600 years: pull back to see the strata stack, push in to the body, whip up to MAIN (loop)
    (1880, (0.20, -3.60, 1.75), (0.0, 0.30, 1.35), 21),
    (1975, (0.25, -3.70, 1.90), (0.0, 0.30, 1.40), 21),
    (2060, (0.05, -1.45, 0.80), (0.0, 0.15, 0.48), 27),
    (2100, (0.0, -1.25, 0.82), (0.0, 0.15, 0.50), 28),
    (2112, (0.97, -0.52, 1.36), (0.50, 0.43, 1.34), 27),
    (FEND, (0.89, -0.43, 1.30), (0.50, 0.45, 1.36), 28),
]

# v202: the v201 path everywhere, the new path only inside the director-review windows (smooth 12-frame blends inside each window),
# so every frame outside the windows is identical to v201 and does not need re-rendering.
FIX_WIN = [(1171, 1249), (1561, 1729)]; RAMP = 12
def mk(wp):
    fs_ = [w[0] for w in wp]; PP_ = [V(w[1]) for w in wp]; TT_ = [V(w[2]) for w in wp]
    return ([pchip(fs_, [p[i] for p in PP_]) for i in range(3)], [pchip(fs_, [t[i] for t in TT_]) for i in range(3)], pchip(fs_, [w[3] for w in wp]))
NEWP, OLDP = mk(WP), mk(WP_V201)
def wgt(f):
    for a_, b_ in FIX_WIN:
        if a_ <= f <= b_:
            t = min(1.0, (f - a_) / RAMP, (b_ - f) / RAMP); return t * t * (3 - 2 * t)
    return 0.0
def cam_at(f):
    w = wgt(f); P = [V([g(f) for g in X[0]]) for X in (OLDP, NEWP)]; T = [V([g(f) for g in X[1]]) for X in (OLDP, NEWP)]
    return P[0].lerp(P[1], w), T[0].lerp(T[1], w)
def flen(f):
    w = wgt(f); return OLDP[2](f) * (1 - w) + NEWP[2](f) * w
# v203 (director review of v202): the v202 path everywhere, a closer moving camera only inside these windows
cam_v202, flen_v202 = cam_at, flen
WP_V203 = [w for w in WP if w[0] < 1540 or w[0] > 1880] + [
    (1540, (-0.95, -1.65, 1.35), (0.0, 0.0, 0.80), 26),      # 'after the fire': push in close on the jar
    (1595, (-0.85, -1.55, 1.30), (0.0, 0.0, 0.85), 26),
    (1640, (0.05, -1.95, 1.30), (0.0, 0.10, 0.80), 26),       # the cut jar in close-up as the soil layers settle around it
    (1690, (0.15, -2.15, 1.45), (0.0, 0.10, 0.90), 24),       # tiles land on top, then a continuous move onto the skeleton
    (1765, (0.05, -1.60, 0.90), (0.0, 0.12, 0.56), 26),
    (1835, (-0.05, -1.35, 0.76), (0.0, 0.15, 0.50), 28),
    (1880, (0.20, -3.40, 1.75), (0.0, 0.30, 1.35), 21)]
WP_V203.sort(key=lambda w: w[0])
NEW3 = mk(WP_V203); WIN3 = [(1521, 1899)]; RAMP3 = 14
def wgt3(f):
    for a_, b_ in WIN3:
        if a_ <= f <= b_:
            t = min(1.0, (f - a_) / RAMP3, (b_ - f) / RAMP3); return t * t * (3 - 2 * t)
    return 0.0
def cam_at(f):
    w = wgt3(f); p0, t0 = cam_v202(f)
    if w == 0.0: return p0, t0
    p1 = V([g(f) for g in NEW3[0]]); t1 = V([g(f) for g in NEW3[1]]); return p0.lerp(p1, w), t0.lerp(t1, w)
def flen(f):
    w = wgt3(f); return flen_v202(f) * (1 - w) + NEW3[2](f) * w
for f in range(1, FEND + 1):
    p, t = cam_at(f)
    q = (t - p).to_track_quat('-Z', 'Y')
    CAM.location = p; CAM.rotation_mode = 'QUATERNION'; CAM.rotation_quaternion = q; camd.lens = flen(f)
    CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_quaternion', frame=f); camd.keyframe_insert('lens', frame=f)
set_interp(CAM, 'LINEAR'); set_interp(camd, 'LINEAR')
for o in FACING:
    c = o.constraints.new('DAMPED_TRACK'); c.target = CAM; c.track_axis = 'TRACK_Z'
sc.render.use_motion_blur = False
sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = '//render/WTF017_####.png'
print('CAMERA_DONE')
