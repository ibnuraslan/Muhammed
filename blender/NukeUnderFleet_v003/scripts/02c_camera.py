# NukeUnderFleet v003 stage B part 2 (exec'd by 02_animate.py): the ONE camera.
# Keys are (frame, position, target, lens); position, target and lens are PCHIP-interpolated per component (monotone,
# no overshoot), then the camera is baked every frame with a level horizon (world-up look-at, no roll).
def P(*v): return Vector(v)
def bomb_at(f): return P(CT.x, CT.y, bomb_z(f) + 0.2)
def head_of(rig, f):
    sc.frame_set(f); return (rig.matrix_world @ rig.pose.bones["head"].head + rig.matrix_world @ rig.pose.bones["head"].tail) / 2
S2R = O["Sailor2"]; S1R = O["Sailor1"]
def faces_of(f): return (head_of(S1R, f) + head_of(S2R, f)) / 2 + P(0, 0, 0.02)
# the boat stops 1.15 km out (outside the surge), 500 m beyond the carrier; u points from the boat to ground zero, p is its side
PB = P(-1090.6, 364.9, 0.0); U_ = (-PB).normalized(); PS_ = P(-U_.y, U_.x, 0.0)
def BP(au, ap, z): return PB + U_ * au + PS_ * ap + P(0, 0, z)
_PB0 = P(-640.0, 1000.0, 0.0); _a0 = math.atan2(-_PB0.y, -_PB0.x); _a1 = math.atan2(-PB.y, -PB.x)
def TB(x, y, z):      # a key staged round the boat's old stop, moved with the boat
    d = P(x, y, 0) - _PB0; c, s_ = math.cos(_a1 - _a0), math.sin(_a1 - _a0)
    return PB + P(c * d.x - s_ * d.y, s_ * d.x + c * d.y, z)
COLUMN = P(0.0, 0.0, 300.0)
def OTS(ev, back=5.0, side=0.6, up=1.2):
    """over the crew's shoulders toward an event: the camera sits behind them on the crew->event line, aimed at the bisector of
    'crew' and 'event' so both stay in frame (crew low, event high)"""
    C = PB + U_ * (-0.2) + P(0, 0, 1.25); d = P(ev.x - C.x, ev.y - C.y, 0).normalized(); sv = P(-d.y, d.x, 0)
    cam = C - d * back + sv * side + P(0, 0, up)
    b = ((C - cam).normalized() + (ev - cam).normalized()).normalized()
    return cam, cam + b * 100.0
SHIPS_SINK = P(30.0, 172.0, 12.0); CARRIER = P(-560.0, 330.0, 15.0); RIPPLES = P(12.0, -8.0, 0.0)
CAMK = [
    # B1 under water: the caisson drops past the lens into the blue, then the camera looks up the cable at the hull
    (1,        lambda: P(4.0, -10.4, -8.6),   lambda: bomb_at(1) + P(0, 0, 0.4),  24),
    (60,       lambda: P(4.5, -11.1, -11.2),  lambda: bomb_at(60),               24),
    (100,      lambda: P(2.4, -12.2, -14.2),  lambda: bomb_at(100) + P(0, 0, 2.5), 30),
    # B2 (from f140): up the cable, through the surface beside LSM-60's hull number, a look across at the ships, over the rail
    (140,      lambda: P(5.0, -12.0, -15.0),  lambda: P(1.4, -5.2, -1.0),    20),
    (190,      lambda: P(5.6, -12.6, -2.2),   lambda: P(10.0, -5.2, 1.2),    21),
    (205,      lambda: P(6.2, -13.0, 1.7),    lambda: P(19.0, -4.6, 3.0),    26),
    (B[1] + 60, lambda: P(7.4, -14.8, 3.4),   lambda: P(22.8, -4.1, 4.1), 45),      # the deck hands at the bow rail watching the cable
    (B[1] + 130, lambda: P(10.6, -8.2, 7.6),  lambda: P(8.0, 0.0, 2.4),      24),
    (B[2],     lambda: P(12.6, -1.6, 5.0),    lambda: P(0.0, 0.8, 1.8),      26),
    # B3: the crate (logo) and the sailors walking toward the camera; Sailor2 looks up; crane up to the boat; the fleet
    (B[2] + 70, lambda: P(11.2, 1.6, 3.7),    lambda: P(1.8, 1.0, 1.9),      30),
    (B[2] + 140, lambda: P(10.6, 0.2, 3.9),   lambda: head_of(S2R, B[2] + 140), 34),
    (B[2] + 155, lambda: P(10.7, 0.0, 5.4),   lambda: P(14.0, 6.0, 4.6),     32),
    (B[2] + 172, lambda: P(10.6, -0.2, 6.6),  lambda: P(60.0, 30.0, 4.0),    32),
    (B[2] + 205, lambda: P(10.4, -0.4, 6.8),  lambda: P(120.0, 70.0, 25.0),  30),
    (B[2] + 236, lambda: P(30.0, -30.0, 7.0), lambda: P(41.0, -13.0, 1.0),    40),
    (B[3] + 10, lambda: P(-10.0, -100.0, 60.0), lambda: P(60.0, 20.0, 0.0),  26),
    # B4: the dive to the water line, 300 m out on a long lens; "detonated it": the flash
    (B[3] + 76, lambda: P(-260.0, -90.0, 60.0), lambda: P(0.0, 0.0, 10.0),   35),
    (B[3] + 136, lambda: P(-300.0, -40.0, 8.0), lambda: P(0.0, 0.0, 8.0),    85),
    # B5: the dome lifts LSM-60 (slow orbit), the column bursts, LSM-60 is torn apart; pull far back and up
    (B[4],     lambda: P(-300.0, -30.0, 12.0), lambda: P(0.0, 0.0, lsm_h(B[4]) - 10.0), 40),
    # dome -> a 0.67 s whip out to the crew's boat 1.2 km away: their faces (1 s reaction), round behind them, the column rising over
    # their heads ("LSM" bursts small in the distance), then a crane up into the wide
    (B[4] + 14, lambda: P(-640.0, 200.0, 140.0), lambda: P(0.0, 0.0, 180.0), 28),
    (B[4] + 40, lambda: TB(-635.65, 1001.0, 1.9), lambda: head_of(S2R, B[4] + 40), 40),
    (B[4] + 95, lambda: TB(-636.26, 1001.21, 1.85), lambda: head_of(S2R, B[4] + 95), 42),
    (B[4] + 125, lambda: TB(-634.1, 1003.8, 2.2), lambda: P(0.0, 0.0, 250.0), 30),
    (B[4] + 150, lambda: TB(-641.8, 1008.4, 2.6), lambda: P(0.0, 0.0, 230.0), 30),
    (PULV - 40, lambda: TB(-641.4, 1006.2, 2.4), lambda: P(0.0, 0.0, 330.0), 28),
    (B[5],     lambda: TB(-900.0, 1000.0, 220.0), lambda: P(0.0, 0.0, 520.0),  24),
    # B6 "other ships began sinking": down to the crew, the destroyer and the battleship going down beyond them; their faces
    (B[5] + 40, lambda: BP(-25.0, 8.0, 30.0), lambda: P(0.0, 0.0, 300.0), 26),
    (B[5] + 72, lambda: OTS(SHIPS_SINK)[0], lambda: OTS(SHIPS_SINK)[1], 30),
    (B[5] + 132, lambda: OTS(SHIPS_SINK, back=4.4)[0], lambda: OTS(SHIPS_SINK, back=4.4)[1], 34),
    (B[6] - 10, lambda: BP(-1.0, 5.0, 2.0), lambda: faces_of(B[6] - 10), 40),
    (B[6] + 12, lambda: BP(4.0, 2.6, 1.6), lambda: faces_of(B[6] + 12), 62),
    (B[6] + 62, lambda: BP(3.8, 2.5, 1.6), lambda: faces_of(B[6] + 62), 65),
    # B7 "extreme radiation": round behind them, the surge rolling onto the carrier
    (B[6] + 87, lambda: BP(-1.0, 5.0, 2.0), lambda: faces_of(B[6] + 87), 40),
    (B[6] + 112, lambda: OTS(CARRIER, side=0.6)[0], lambda: OTS(CARRIER, side=0.6)[1], 30),
    (B[6] + 172, lambda: OTS(CARRIER, back=4.4, side=0.6)[0], lambda: OTS(CARRIER, back=4.4, side=0.6)[1], 34),
    # the crew shading their eyes (medium-close 3/4), then round the side to over their shoulders, the column behind
    (B[6] + 195, lambda: BP(-1.0, 5.0, 2.0), lambda: faces_of(B[6] + 195), 40),
    (B[6] + 217, lambda: BP(4.0, 2.6, 1.6), lambda: faces_of(B[6] + 217), 58),
    (B[6] + 250, lambda: BP(3.9, 2.5, 1.6), lambda: faces_of(B[6] + 250), 60),
    (B[6] + 268, lambda: BP(-1.0, 5.0, 2.0), lambda: faces_of(B[6] + 268), 40),
    (B[6] + 290, lambda: OTS(COLUMN)[0], lambda: OTS(COLUMN)[1], 26),
    (B[6] + 335, lambda: OTS(COLUMN, back=4.6)[0], lambda: OTS(COLUMN, back=4.6)[1], 28),
    # B8 "the experiment was supposed to test how tough the ships were": their faces, then the listing carrier past them
    (B[6] + 360, lambda: BP(-3.0, 4.0, 2.2), lambda: faces_of(B[6] + 360), 34),
    (B[7] - 20, lambda: BP(-1.0, 5.0, 2.0), lambda: faces_of(B[7] - 20), 40),
    (B[7] + 5, lambda: BP(4.0, 2.6, 1.6), lambda: faces_of(B[7] + 5), 62),
    (B[7] + 55, lambda: BP(3.8, 2.5, 1.6), lambda: faces_of(B[7] + 55), 65),
    (B[7] + 80, lambda: BP(-1.0, 5.0, 2.0), lambda: faces_of(B[7] + 80), 40),
    (B[7] + 105, lambda: OTS(CARRIER, side=0.6)[0], lambda: OTS(CARRIER, side=0.6)[1], 32),
    (B[7] + 175, lambda: OTS(CARRIER, back=4.4, side=0.6)[0], lambda: OTS(CARRIER, back=4.4, side=0.6)[1], 36),
    # "Instead, the ship closest to the bomb was practically erased": over their shoulders on a long lens, the ripples and the
    # "60" going under at ground zero; then round to their faces and in, ending on them
    (B[8] + 40, lambda: OTS(RIPPLES, back=14.0, side=0.5, up=1.3)[0], lambda: OTS(RIPPLES, back=14.0, side=0.5, up=1.3)[1], 110),
    (FE - 4,   lambda: OTS(RIPPLES, back=13.6, side=0.5, up=1.3)[0], lambda: OTS(RIPPLES, back=13.6, side=0.5, up=1.3)[1], 118),
    (FE + 8,   lambda: BP(-4.0, 5.0, 2.2), lambda: faces_of(FE + 8), 40),
    (FE + 24,  lambda: BP(4.5, 3.0, 1.7), lambda: faces_of(FE + 24), 48),
    (END,      lambda: BP(3.7, 2.3, 1.6), lambda: faces_of(END), 75),
]
KF = [(k[0], k[1](), k[2](), k[3]) for k in CAMK]
CAMK_F = [k[0] for k in KF]
assert CAMK_F == sorted(CAMK_F), CAMK_F
def vp(keys):
    fx = pchip([(k[0], k[1].x) for k in keys]); fy = pchip([(k[0], k[1].y) for k in keys]); fz = pchip([(k[0], k[1].z) for k in keys])
    return lambda f: Vector((fx(f), fy(f), fz(f)))
CPOS = vp([(k[0], k[1]) for k in KF]); CTGT = vp([(k[0], k[2]) for k in KF]); CLENS = pchip([(k[0], float(k[3])) for k in KF])
cam_data = bpy.data.cameras.new("CAM_Film"); cam = bpy.data.objects.new("CAM_Film", cam_data)
bpy.data.collections["ENV"].objects.link(cam); sc.camera = cam
cam_data.sensor_fit = 'AUTO'; cam_data.sensor_width = 36.0; cam_data.clip_start = 0.05; cam_data.clip_end = 20000.0
cam_data.dof.use_dof = True
FST = pchip([(1, 4.0), (110, 4.0), (150, 22.0), (B[2] + 50, 22.0), (B[2] + 80, 4.0), (B[2] + 128, 4.0), (B[2] + 136, 22.0)])
cam.rotation_mode = 'QUATERNION'
prev_q = None
for f in range(1, END + 1):
    p = CPOS(f); t_ = CTGT(f)
    d = (t_ - p).normalized()
    q = d.to_track_quat('-Z', 'Y')
    if prev_q is not None and prev_q.dot(q) < 0: q = -q
    prev_q = q
    cam.location = p; cam.rotation_quaternion = q; cam_data.lens = CLENS(f)
    cam_data.dof.focus_distance = (t_ - p).length; cam_data.dof.aperture_fstop = FST(f)
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f); cam_data.keyframe_insert("lens", frame=f)
    cam_data.keyframe_insert("dof.focus_distance", frame=f); cam_data.keyframe_insert("dof.aperture_fstop", frame=f)
# a small catchlight near the lens for the sailors' eyes (deck beat only)
cl = bpy.data.objects.new("CatchLight", bpy.data.lights.new("CatchLight", 'POINT')); bpy.data.collections["ENV"].objects.link(cl)
cl.data.shadow_soft_size = 0.15; cl.data.color = (1.0, 0.96, 0.9); cl.parent = cam; cl.location = (0.35, 0.25, 0.0)
for f, e in ((1, 0.0), (B[2] - 10, 0.0), (B[2] + 10, 25.0), (B[2] + 190, 25.0), (B[2] + 205, 0.0)):
    cl.data.energy = e; cl.data.keyframe_insert("energy", frame=f)
sc["CAMK"] = CAMK_F
log("CAMERA baked", len(KF), "keys")
