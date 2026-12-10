# NukeUnderFleet v002 stage B part 2 (exec'd by 02_animate.py): the ONE camera.
# Keys are (frame, position, target, lens); position, target and lens are PCHIP-interpolated per component (monotone,
# no overshoot), then the camera is baked every frame with a level horizon (world-up look-at, no roll).
def P(*v): return Vector(v)
def bomb_at(f): return P(CT.x, CT.y, bomb_z(f) + 0.2)
def head_of(rig, f):
    sc.frame_set(f); return (rig.matrix_world @ rig.pose.bones["head"].head + rig.matrix_world @ rig.pose.bones["head"].tail) / 2
S2R = O["Sailor2"]
CAMK = [
    # B1 under water: the caisson drops past the lens into the blue, then the camera looks up the cable at the hull
    (1,        lambda: P(4.0, -10.4, -8.6),   lambda: bomb_at(1) + P(0, 0, 0.4),  24),
    (60,       lambda: P(4.5, -11.1, -11.2),  lambda: bomb_at(60),               24),
    (100,      lambda: P(2.4, -12.2, -14.2),  lambda: bomb_at(100) + P(0, 0, 2.5), 30),
    # B2 (from f140): up the cable, through the surface beside LSM-60's hull number, a look across at the ships, over the rail
    (140,      lambda: P(5.0, -12.0, -15.0),  lambda: P(1.4, -5.2, -1.0),    20),
    (190,      lambda: P(5.6, -12.6, -2.2),   lambda: P(10.0, -5.2, 1.2),    21),
    (205,      lambda: P(6.2, -13.0, 1.7),    lambda: P(17.0, -5.2, 1.9),    23),
    (B[1] + 60, lambda: P(7.4, -14.8, 3.4),   lambda: P(230.0, 150.0, 10.0), 26),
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
    (B[4] + 14, lambda: P(-420.0, 420.0, 140.0), lambda: P(0.0, 0.0, 180.0), 28),
    (B[4] + 40, lambda: P(-635.65, 1001.0, 1.9), lambda: head_of(S2R, B[4] + 40), 40),
    (B[4] + 95, lambda: P(-636.26, 1001.21, 1.85), lambda: head_of(S2R, B[4] + 95), 42),
    (B[4] + 125, lambda: P(-634.1, 1003.8, 2.2), lambda: P(0.0, 0.0, 250.0), 30),
    (B[4] + 150, lambda: P(-641.8, 1008.4, 2.6), lambda: P(0.0, 0.0, 230.0), 30),
    (PULV - 40, lambda: P(-641.4, 1006.2, 2.4), lambda: P(0.0, 0.0, 330.0), 28),
    (B[5],     lambda: P(-900.0, 1000.0, 220.0), lambda: P(0.0, 0.0, 520.0),  24),
    # B6: from the north, the destroyer rolling and going under, the column behind it (no ship between, surge not yet out)
    (B[5] + 81, lambda: P(-700.0, 380.0, 120.0), lambda: P(-170.0, 195.0, 15.0), 35),
    (B[6],     lambda: P(-520.0, 80.0, 32.0), lambda: P(-170.0, 195.0, 6.0),   50),
    # B7: rising above the low base surge as it rolls out over the carrier; wide over the survivors
    (B[6] + 45, lambda: P(-780.0, 180.0, 150.0), lambda: P(-560.0, 330.0, 8.0), 40),
    (B[6] + 91, lambda: P(-560.0, 760.0, 150.0), lambda: P(-560.0, 330.0, 10.0), 35),
    (B[6] + 181, lambda: P(-580.0, 640.0, 95.0), lambda: P(-590.0, 330.0, 8.0), 50),
    (B[6] + 203, lambda: P(-627.4, 1008.1, 8.0), lambda: P(-415.0, 444.0, 40.0), 26),
    (B[6] + 217, lambda: P(-641.2, 1006.5, 2.4), lambda: P(-495.0, 418.0, 70.0), 20),
    (B[6] + 280, lambda: P(-640.6, 1005.6, 2.3), lambda: P(-495.0, 418.0, 80.0), 22),
    (B[7],     lambda: P(-640.0, 1380.0, 330.0), lambda: P(-300.0, 0.0, 20.0),  26),
    # B8: down to the battered, listing carrier, looking out to sea (the dissipating cloud stays behind the camera)
    (B[7] + 96, lambda: P(-450.0, 520.0, 120.0), lambda: P(-560.0, 330.0, 5.0), 32),
    (B[7] + 176, lambda: P(-430.0, 270.0, 45.0), lambda: P(-600.0, 345.0, 5.0), 35),
    (B[8],     lambda: P(-380.0, 180.0, 60.0), lambda: P(-560.0, 330.0, 5.0),  32),
    (B[8] + 45, lambda: P(-330.0, 150.0, 62.0), lambda: P(-560.0, 320.0, 5.0), 32),
    (B[8] + 65, lambda: P(-260.0, 120.0, 58.0), lambda: P(230.0, 150.0, 8.0), 34),
    (B[8] + 85, lambda: P(-190.0, 90.0, 50.0), lambda: P(10.0, -6.0, 0.0),  36),
    (FE - 4,   lambda: P(-40.0, 22.0, 26.0),  lambda: P(18.0, -10.0, 0.0),  40),
    (FE + 22,  lambda: P(-635.65, 1001.0, 1.9), lambda: head_of(S2R, FE + 22), 40),
    (END,      lambda: P(-636.4, 1001.3, 1.85), lambda: head_of(S2R, END), 44),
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
