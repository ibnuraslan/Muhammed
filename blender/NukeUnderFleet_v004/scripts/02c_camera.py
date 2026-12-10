# NukeUnderFleet v004 stage B part 2 (exec'd by 02_animate.py): the ONE camera.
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
WBO = O["Whaleboat"]
def boat_local(f, x, y, z):      # a point fixed to the (moving) whaleboat: +x is its bow, the way the crew faces
    sc.frame_set(f); return WBO.matrix_world @ P(x, y, z)
SN = P(-165.0, -58.3, 0.0)
def SBP(au, ap, z): return SN + U_ * au + PS_ * ap + P(0, 0, z)      # the boat sits at the same heading as at PB: same framing
def SOTS(ev, back=5.0, side=0.6, up=1.2):
    C = SN + U_ * (-0.2) + P(0, 0, 1.25); d = P(ev.x - C.x, ev.y - C.y, 0).normalized(); sv = P(-d.y, d.x, 0)
    cam = C - d * back + sv * side + P(0, 0, up)
    b = ((C - cam).normalized() + (ev - cam).normalized()).normalized()
    return cam, cam + b * 100.0
GZ_LSM = P(0.0, 0.0, 6.0); GZ_DOME = P(0.0, 0.0, 40.0)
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
    (B[1] + 100, lambda: P(11.4, -11.6, 5.4), lambda: P(22.4, -4.1, 3.9), 34),   # over the rail, still on the deck hands
    (B[1] + 120, lambda: P(11.0, -9.6, 7.0),  lambda: P(19.0, -3.0, 3.5), 26),
    (B[1] + 130, lambda: P(10.6, -8.2, 7.6),  lambda: P(8.0, 0.0, 2.4),      24),
    (B[2],     lambda: P(12.6, -1.6, 5.0),    lambda: P(0.0, 0.8, 1.8),      26),
    # B3: the crate (logo) and the sailors walking toward the camera; Sailor2 looks up; crane up to the boat; the fleet
    (B[2] + 70, lambda: P(11.2, 1.6, 3.7),    lambda: P(1.8, 1.0, 1.9),      30),
    (B[2] + 140, lambda: P(10.6, 0.2, 3.9),   lambda: head_of(S2R, B[2] + 140), 34),
    # "a nuclear explosion": stay on the crew walking to the side; the camera turns away to the destroyer while they board
    (B[2] + 155, lambda: P(10.7, -0.2, 4.8),  lambda: head_of(S2R, B[2] + 155), 32),
    (B[2] + 185, lambda: P(10.8, -0.6, 5.2),  lambda: head_of(S2R, B[2] + 185), 30),
    (B[2] + 205, lambda: P(10.4, -0.4, 6.8),  lambda: P(120.0, 70.0, 25.0),  30),
    # "at sea": racing alongside the whaleboat, ahead of the crew, LSM-60 falling away behind them; it swings round to face it
    (BOARD + 17, lambda: boat_local(BOARD + 17, 6.0, 2.4, 1.9), lambda: faces_of(BOARD + 17), 30),
    (BOARD + 32, lambda: boat_local(BOARD + 32, 6.0, 2.4, 1.9), lambda: faces_of(BOARD + 32), 34),
    (BOARD + 47, lambda: boat_local(BOARD + 47, 6.0, 2.4, 1.9), lambda: faces_of(BOARD + 47), 34),
    (BOARD + 62, lambda: boat_local(BOARD + 62, 6.0, 2.4, 1.9), lambda: faces_of(BOARD + 62), 34),
    (BOARD + 77, lambda: boat_local(BOARD + 77, 6.0, 2.4, 1.9), lambda: faces_of(BOARD + 77), 34),
    (BOARD + 92, lambda: boat_local(BOARD + 92, 6.0, 2.4, 1.9), lambda: faces_of(BOARD + 92), 34),
    (BOARD + 107, lambda: boat_local(BOARD + 107, 6.0, 2.4, 1.9), lambda: faces_of(BOARD + 107), 34),
    (BOARD + 122, lambda: boat_local(BOARD + 122, 6.0, 2.4, 1.9), lambda: faces_of(BOARD + 122), 34),
    (BOARD + 137, lambda: boat_local(BOARD + 137, 6.0, 2.4, 1.9), lambda: faces_of(BOARD + 137), 34),
    (BOARD + 152, lambda: boat_local(BOARD + 152, 6.0, 2.4, 1.9), lambda: faces_of(BOARD + 152), 34),
    # "they detonated it": round behind them, the flash over their shoulders, then their faces, then the dome rising beyond them
    (B[3] + 112, lambda: SBP(4.0, 2.6, 1.6), lambda: faces_of(B[3] + 112), 50),
    (B[3] + 125, lambda: SOTS(GZ_LSM)[0], lambda: SOTS(GZ_LSM)[1], 30),
    (DET + 12, lambda: SOTS(GZ_DOME, back=4.6)[0], lambda: SOTS(GZ_DOME, back=4.6)[1], 30),
    (DET + 26, lambda: SBP(-1.0, 5.0, 2.0), lambda: faces_of(DET + 26), 40),
    (DET + 40, lambda: SBP(4.0, 2.6, 1.6), lambda: faces_of(DET + 40), 58),
    (DET + 58, lambda: SBP(3.9, 2.5, 1.6), lambda: faces_of(DET + 58), 60),
    (B[4],     lambda: SOTS(GZ_DOME, back=5.2)[0], lambda: SOTS(GZ_DOME, back=5.2)[1], 28),
    (B[4] + 14, lambda: P(-640.0, 200.0, 140.0), lambda: P(0.0, 0.0, 180.0), 28),
    (B[4] + 40, lambda: TB(-635.65, 1001.0, 1.9), lambda: head_of(S2R, B[4] + 40), 40),
    (B[4] + 95, lambda: TB(-636.26, 1001.21, 1.85), lambda: head_of(S2R, B[4] + 95), 42),
    # the column climbing over their shoulders (crew always in frame), "pulverized" on their faces, then over them again
    (B[4] + 125, lambda: OTS(COLUMN)[0], lambda: OTS(COLUMN)[1], 28),
    (B[4] + 150, lambda: OTS(COLUMN, back=4.6, side=0.6)[0], lambda: OTS(COLUMN, back=4.6, side=0.6)[1], 28),
    (PULV - 40, lambda: OTS(P(0.0, 0.0, 330.0), back=5.4)[0], lambda: OTS(P(0.0, 0.0, 330.0), back=5.4)[1], 26),
    (PULV - 5, lambda: BP(-1.0, 5.0, 2.0), lambda: faces_of(PULV - 5), 40),
    (PULV + 15, lambda: BP(4.0, 2.6, 1.6), lambda: faces_of(PULV + 15), 58),
    (PULV + 50, lambda: BP(3.9, 2.5, 1.6), lambda: faces_of(PULV + 50), 60),
    (B[5] - 5, lambda: BP(-1.0, 5.0, 2.0), lambda: faces_of(B[5] - 5), 40),
    (B[5] + 15, lambda: OTS(P(0.0, 0.0, 500.0), back=6.0, up=1.5)[0], lambda: OTS(P(0.0, 0.0, 500.0), back=6.0, up=1.5)[1], 24),
    (B[5] + 40, lambda: OTS(P(0.0, 0.0, 420.0), back=5.6, up=1.4)[0], lambda: OTS(P(0.0, 0.0, 420.0), back=5.6, up=1.4)[1], 26),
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
    # v003: round to their faces for the carrier going over, then back over their shoulders for the "60"
    (B[7] + 198, lambda: BP(-1.0, 5.0, 2.0), lambda: faces_of(B[7] + 198), 40),
    (B[7] + 214, lambda: BP(4.0, 2.6, 1.6), lambda: faces_of(B[7] + 214), 58),
    (B[7] + 232, lambda: BP(3.9, 2.5, 1.6), lambda: faces_of(B[7] + 232), 60),
    (B[7] + 240, lambda: BP(-1.0, 5.0, 2.0), lambda: faces_of(B[7] + 240), 40),
    (B[7] + 262, lambda: OTS(RIPPLES, back=4.6, side=0.5, up=1.3)[0], lambda: OTS(RIPPLES, back=4.6, side=0.5, up=1.3)[1], 34),
    (B[8] + 100, lambda: OTS(RIPPLES, back=14.0, side=0.5, up=1.3)[0], lambda: OTS(RIPPLES, back=14.0, side=0.5, up=1.3)[1], 110),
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
