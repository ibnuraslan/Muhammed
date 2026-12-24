# exec'd last: the one camera (keys per frame, quaternions), whips at the five set changes, DOF, render settings.
camd = bpy.data.cameras.new('FilmCam'); cam = OB.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.01; camd.clip_end = 3000
camd.dof.use_dof = True
cam.rotation_mode = 'QUATERNION'
_face_cache = {}
def FACE_P(f, fwd=0.09, up=0.06):
    """MAIN's face (head bone + forward/up offset) at frame f"""
    k = (f, fwd, up)
    if k not in _face_cache:
        sc.frame_set(f); vl.update()
        M = RIGO.matrix_world @ RIGO.pose.bones['mixamorig:Head'].matrix
        _face_cache[k] = M.translation + M.col[2].xyz.normalized() * fwd + M.col[1].xyz.normalized() * up
    return _face_cache[k].copy()
def CHEST(f):
    sc.frame_set(f); vl.update(); return RIGO.matrix_world @ RIGO.pose.bones['mixamorig:Spine2'].head
# shots = continuous runs of the camera; whips join them
SHOTS = {1: (1, 1002), 7: (1003, 1079), 8: (1080, 1129), 2: (1130, 1315), 3: (1316, 2040), 4: (2041, 3444), 5: (3445, 3772), 6: (3773, FEND)}   # in time order
CK = {s: [] for s in SHOTS}
def ck(s, f, loc, tgt, lens, fs=4.0): CK[s].append((f, V(loc), V(tgt), lens, fs))
WD_ = lambda yaw: yawM(yaw)
# ---------------------------------------------------------------- S1: desk -> tower crane -> board -> scale -> dock -> crane over the yard
F1 = FACE_P(1)
ck(1, 1, F1 + V((-1.25, -0.30, 0.10)), F1 + V((0, 0, -0.05)), 30, 5.6)                 # HOOK (client rule): medium over the laptop glow, router behind, push-in
ck(1, 30, F1 + V((-0.88, -0.22, 0.05)), FACE_P(30), 36, 5.6)
ck(1, 55, F1 + V((-0.60, -0.18, 0.02)), FACE_P(55), 42, 5.6)                          # ECU as his eyes widen
ck(1, 62, F1 + V((-0.62, -0.26, 0.05)), FACE_P(62) + V((0, 0.08, 0)), 42, 5.6)   # 10 deg arc frames the router
ck(1, 82, V((-18.25, -0.85, 1.34)), FACE_P(82) + V((-0.25, 0, -0.12)), 34, 5.6)            # round his left side (open air)
ck(1, 100, V((-17.58, -0.42, 1.47)), LAP_P + V((-0.12, 0, 0.13)), 40, 8)                    # over his shoulder: the red-X screen
ck(1, 112, V((-17.50, -0.30, 1.50)), LAP_P + V((-0.13, 0, 0.14)), 42, 8)
ck(1, 121, V((-17.42, -0.22, 2.10)), LAP_P + V((-0.13, 0, 0.14)), 34, 8)                   # rise straight up (head stays below the lens)
ck(1, 132, V((-17.15, 0.62, 1.90)), V((-19.4, 0.1, 1.75)), 26, 8)                          # then pan to the wall map          # pull back over his shoulder to the wall map
ck(1, 160, V((-16.75, 0.95, 1.85)), V((-19.6, 0.1, 1.9)), 22, 8)          # map + envelope streams + him
ck(1, 196, V((-16.90, 1.60, 1.60)), V((-18.40, 0.70, 1.15)), 26, 8)          # streams into the printer, MAIN in frame
ck(1, 228, V((-18.32, 0.60, 0.95)), FC_P + V((0.05, 0, 0.066)), 48, 11)      # flip clock macro ("1 DAY" at 252)
ck(1, 262, V((-18.36, 0.55, 0.93)), FC_P + V((0.05, 0, 0.066)), 52, 11)
ck(1, 300, V((-17.55, 0.95, 1.30)), FACE_P(300), 34, 5.6)                   # he leans toward the printer
ck(1, 334, V((-17.30, 1.65, 1.38)), PR_OUT + V((0.1, 0, 0.0)), 28, 8)              # printer from a step back (never fills the lens)
ck(1, 372, V((-17.35, 1.95, 1.30)), PR_OUT + V((0.25, 0, -0.2)), 30, 8)   # sheets fly onto the stack
ck(1, 420, V((-17.40, 1.90, 1.35)), TOWER_P + V((0, 0, 0.7)), 30, 8)
ck(1, 429, V((-17.15, 0.55, 1.80)), BOX_P + V((0.2, 0, 0.3)), 30, 8)                    # round BEHIND him, above his shoulders
ck(1, 438, V((-17.75, -0.85, 1.35)), BOX_P + V((0.15, 0, 0.15)), 30, 8)     # tilt to the logo box, his left palm on the ream
ck(1, 474, V((-17.80, -0.95, 1.30)), BOX_P + V((0.15, 0, 0.14)), 32, 8)
ck(1, 510, V((-17.60, -1.05, 1.45)), FACE_P(510), 32, 5.6)                         # his left side, face
ck(1, 520, V((-17.15, 0.40, 1.75)), (FACE_P(520) + TOWER_P + V((0, 0, 1.5))) / 2, 26, 8)   # behind him to the tower side
ck(1, 530, V((-16.85, 2.45, 0.85)), (FACE_P(530) + TOWER_P + V((0, 0, 2.0))) / 2, 22, 8)        # low by the tower, he looks up along it
ck(1, 560, V((-16.55, 2.65, 3.9)), TOWER_P + V((-0.2, -0.4, 2.3)), 22, 8)         # crane up along the tower
ck(1, 584, V((-16.2, 0.6, 6.9)), V((-9.0, -8.0, 0.8)), 22, 8)                      # over the partition: pallets to the far wall
ck(1, 600, V((-16.4, 0.5, 6.6)), V((-10.0, -8.0, 0.8)), 22, 8)
ck(1, 618, V((-17.55, 0.75, 1.85)), FACE_P(618), 30, 4)                    # down to his upturned face: jaw drop
ck(1, 640, V((-17.48, 0.70, 1.88)), FACE_P(640), 34, 4)
ck(1, 660, V((-12.0, 2.6, 4.3)), BOARD_P, 22, 8)           # rise + pan to the TALLY board ("392,000,000,000")
ck(1, 690, V((-11.6, 3.4, 4.5)), BOARD_P, 20, 8)
ck(1, 708, V((-14.9, 1.9, 0.75)), V((-11.4, -0.5, 1.25)), 24, 8)            # low 24 mm by the scale display, he walks on
ck(1, 740, V((-14.7, 1.7, 0.55)), V((-11.2, -0.6, 1.35)), 24, 8)
ck(1, 772, V((-15.6, 2.6, 1.9)), V((-12.6, -0.2, 1.7)), 24, 8)   # LCD "2,000,000 t" + his face
ck(1, 823, V((-15.4, 2.2, 2.0)), V((-12.4, -0.4, 1.8)), 24, 8)
ck(1, 847, V((DXC + 2.9, 10.6, 2.3)), V((DXC + 0.2, Y1 + 0.5, 2.3)), 28, 8)  # fast dolly across the hall to the dock (blurred)
ck(1, 880, V((DXC + 2.4, 11.3, 2.2)), V((DXC + 0.1, Y1 + 0.6, 2.0)), 28, 8)  # pallets roll into the trailer
ck(1, 920, V((DXC + 2.2, 12.1, 2.25)), V((DXC + 0.3, Y1 + 0.5, 2.55)), 30, 8)  # the door rolls down: logo + MAX 20 t
ck(1, 960, V((DXC + 2.35, 12.45, 1.95)), V((DXC + 0.55, Y1 + 0.4, 2.35)), 30, 8)
ck(1, 1003, V((DXC + 1.9, 12.3, 3.3)), V((DXC + 0.2, Y1 + 6, 3.9)), 28, 8)
ck(7, 1003, V((DXC + 3.2, Y1 + 5.0, 5.6)), V((DXC, Y1 + 40, 1.0)), 24, 8)          # whip out: above the yard (never through the dock gap)
ck(7, 1040, V((DXC + 1.6, Y1 + 6.5, 9.0)), V((DXC, Y1 + 55, 0.0)), 24, 8)
ck(7, 1079, V((DXC + 0.6, Y1 + 8.6, 13.5)), V((DXC, Y1 + 58, 0.0)), 24, 8)   # rise: the grid of trucks, "100,000" painted
ck(8, 1080, V((DXC + 2.05, Y1 + 0.15, 1.55)), FACE_P(1090), 32, 5.6)            # v202: cut to his reaction at the dock
ck(8, 1129, V((DXC + 1.85, Y1 + 0.10, 1.50)), FACE_P(1125), 38, 5.6)
# ---------------------------------------------------------------- S2: the button, the truck pulls away
ck(2, 1130, V((DX1 + 2.7, 10.1, 1.80)), V((PED_P.x - 0.4, Y1 - 0.4, 1.35)), 30, 8)
ck(2, 1158, V((DX1 + 2.6, 10.3, 1.75)), V((PED_P.x - 0.4, Y1 - 0.4, 1.35)), 30, 8)
ck(2, 1188, V((DX1 + 2.3, 11.2, 1.75)), BTN_DOCK.location + V((0, 0.2, 0.0)), 32, 8)
ck(2, 1210, V((DX1 + 2.2, 11.35, 1.70)), BTN_DOCK.location + V((0, 0.2, 0.0)), 34, 8)
ck(2, 1240, V((-5.4, 9.0, 1.9)), V((DXC, Y1 + 6.0, 1.9)), 26, 8)
ck(2, 1292, V((-5.6, 8.8, 2.0)), V((DXC, Y1 + 20.0, 2.0)), 26, 8)
ck(2, 1315, V((-5.6, 8.7, 2.0)), V((DXC, Y1 + 24.0, 2.0)), 26, 8)
# ---------------------------------------------------------------- S3: the floor map (ground level -> reveal -> top-down -> push-in)
def PA(s, lat=0.0, z=0.0):
    p, d = path_at(s); n = V((-d.y, d.x, 0)); return p + n * lat + V((0, 0, z))
MDC = V((DCX, DCY, 0.85))   # v202: MAIN crouched by the DC pin in the background of the ground-level shot
ck(3, 1316, PA(1.45, -0.16, 0.12), (PA(0.95, 0.0, 0.0) + MDC) / 2, 22, 22)
ck(3, 1370, PA(1.62, -0.17, 0.12), (PA(1.12, 0.0, 0.0) + MDC) / 2, 22, 22)
ck(3, 1427, PA(1.85, -0.18, 0.13), (PA(1.35, 0.0, 0.0) + MDC) / 2, 22, 22)
ck(3, 1470, V((DCX + 1.3, DCY - 2.2, 0.9)), V((DCX - 0.4, DCY - 0.1, 0.6)), 24, 11)   # crane up: it is a floor map
ck(3, 1510, V((DCX + 1.9, DCY - 2.8, 2.1)), V((DCX - 0.35, DCY + 0.0, 0.5)), 24, 11)
ck(3, 1560, V((DCX - 1.35, DCY - 1.05, 1.15)), FACE_P(1560), 30, 5.6)         # his grin
ck(3, 1627, V((DCX - 1.25, DCY - 0.85, 1.05)), FACE_P(1627), 34, 5.6)
for f in range(1640, 1792, 16):                                               # top-down beside the growing line
    hp = PA(min(S_END, head(f)), 0.0, 0.0)
    mx_ = hp if f < 1672 else (hp + GROOT.location.copy() * 0)
    if f >= 1636:      # in front of him (he walks -Y), on his east side: face + the truck line on his right + the trail
        sc.frame_set(f); vl.update(); hp = GROOT.matrix_world.translation.copy() + V((-0.25, 0.0, 0)); hp.z = 0.0
        ck(3, f, hp + V((0.85, -1.7, 1.85)), hp + V((0.0, 0.1, 0.55)), 24, 8)
    else:
        ck(3, f, hp + V((0.15, 1.2, 2.6)), hp + V((0.0, -0.3, 0.0)), 24, 8)
ck(3, 1800, V((WX1 + 1.0, WY1 + 0.2, 3.4)), (V((WX1, WY1, 0)) + MIA_P) / 2, 24, 8)
ck(3, 1827, V((WX1 + 0.9, WY1 - 1.4, 2.3)), (V((WX1, WY1, 0.6)) + MIA_P) / 2, 26, 8)
MB = V((WX1, WY1, 0)); UB = (MB - V((BOARD_P.x, BOARD_P.y, 0))).normalized(); PB = V((-UB.y, UB.x, 0))
ck(3, 1851, MB + UB * 3.0 + PB * 0.35 + V((0, 0, 1.45)), FACE_P(1851), 32, 5.6)       # push in on the board line, he turns to the lens
ck(3, 1930, MB + UB * 1.8 + PB * 0.35 + V((0, 0, 1.40)), FACE_P(1930), 40, 5.6)
ck(3, 1965, MB + UB * 1.75 + PB * 0.12 + V((0, 0, 1.20)), BOARD_P + V((0, 0, -0.9)), 32, 8)   # rack to the TALLY behind him
ck(3, 2005, MB + UB * 1.6 + PB * 0.12 + V((0, 0, 1.18)), BOARD_P + V((0, 0, -0.9)), 34, 8)
ck(3, 2040, MB + UB * 1.4 + PB * 0.40 + V((0, 0, 1.40)), FACE_P(2029), 44, 5.6)
# ---------------------------------------------------------------- S4: the lone reader -> stands -> the field -> calendar -> podium
ck(4, 2041, V((-19.35, 1.10, 1.50)), CHEST(2060) + V((0.0, 0, 0.18)), 28, 5.6)       # front 3/4 (desk-wall gap)
ck(4, 2120, V((-19.25, 0.72, 1.42)), FACE_P(2120), 34, 5.6)
ck(4, 2208, V((-18.28, 0.98, 1.00)), TIMER_P + V((0, 0.03, 0.045)), 45, 11)      # timer macro from the north (between printer and his arm)      # timer macro 0:05 -> 0:00
ck(4, 2290, V((-18.30, 0.92, 0.98)), TIMER_P + V((0, 0.03, 0.045)), 50, 11)
ck(4, 2330, V((-18.62, 0.50, 1.30)), FACE_P(2330), 40, 5.6)                    # his eyes tracking
ck(4, 2364, V((-18.25, 1.30, 1.38)), FACE_P(2364) + V((0.1, -0.5, 0.2)), 34, 5.6)   # close side, clock spinning behind
ck(4, 2430, V((-18.15, 1.45, 1.50)), FACE_P(2430) + V((0.05, -0.4, 0.15)), 32, 5.6)
ck(4, 2530, V((-18.75, 1.45, 1.60)), FACE_P(2530), 30, 5.6)                      # slow 90 deg orbit; dust, webs, years
ck(4, 2630, V((-19.35, 0.85, 1.60)), FACE_P(2630), 32, 5.6)
ck(4, 2672, V((-17.55, 1.75, 1.45)), CHEST(2672) + V((0, 0, 0.2)), 26, 5.6)     # he stands
ck(4, 2720, V((-17.25, 1.85, 1.70)), V((-19.4, -0.25, 2.15)), 24, 8)            # presents the wall: it rolls up
ck(4, 2760, V((-17.6, 1.4, 2.2)), V((-21.0, 0.0, 2.8)), 22, 8)
ck(4, 2796, V((-20.0, 0.5, 3.0)), V((-40.0, 0.0, 1.2)), 22, 8)                   # over the desk, through the opening
ck(4, 2832, V((-23.5, 0.1, 4.6)), V((-60.0, 0.0, 0.0)), 22, 8)                   # the field of readers
ck(4, 2870, V((-25.5, 0.25, 1.30)), V((-40.0, -0.6, 1.0)), 24, 8)               # low dolly down the centre aisle
ck(4, 2940, V((-31.0, 0.20, 1.10)), V((-36.0, 6.5, 0.95)), 26, 8)               # pan across the readers' faces (right rows)
ck(4, 3012, V((-36.0, 0.10, 1.20)), V((-41.0, -6.5, 1.0)), 26, 8)                # ...then the left rows
ck(4, 3026, V((-30.0, -4.0, 4.2)), CAL_P + V((0.1, 0, 2.6)), 24, 8)              # rise ABOVE the readers on the way to the calendar
ck(4, 3040, V((-22.6, -9.8, 1.7)), V((-25.9, -6.1, 2.2)), 24, 8)             # the calendar (23 pages) + MAIN in profile
ck(4, 3100, V((-22.4, -10.2, 2.6)), V((-26.2, -6.3, 2.7)), 24, 8)
ck(4, 3166, V((-22.3, -10.4, 3.0)), V((-26.3, -6.4, 2.9)), 24, 8)
ck(4, 3178, V((-23.6, -1.2, 3.3)), PODIUM_P + V((0, 0, 1.3)), 24, 8)            # above the readers to the podium
ck(4, 3190, V((-24.25, 3.55, 1.55)), FACE_P(3190) + V((0.0, -0.25, -0.1)), 26, 5.6)   # podium: face + button + board above
ck(4, 3250, V((-23.75, 3.10, 1.42)), BTN_FIELD.location + V((0.1, 0, 0.1)), 32, 8)
ck(4, 3290, V((-23.80, 3.15, 1.40)), BTN_FIELD.location + V((0.1, 0, 0.12)), 34, 8)
ck(4, 3320, V((-26.6, 3.6, 1.5)), FB_P + V((0, 1.4, -3.0)), 22, 8)                 # READ turns green on the beam board (board + MAIN)
ck(4, 3360, V((-24.2, 3.0, 1.50)), FACE_P(3360), 30, 5.6)
ck(4, 3391, V((-23.55, 2.85, 1.62)), FACE_P(3391), 40, 5.6)                      # slow push on the frozen smile
ck(4, 3444, V((-23.25, 2.62, 1.63)), FACE_P(3444), 50, 5.6)
# ---------------------------------------------------------------- S5: the dock door rises on 9 trillion
ck(5, 3445, V((DXC + 0.9, 9.8, 1.15)), V((DXC + 0.0, Y1 + 20, 4.2)), 22, 8)
ck(5, 3500, V((DXC + 0.6, 7.6, 1.10)), V((DXC + 0.0, Y1, 4.0)), 20, 8)         # TALLY (9,000,000,000,000) above the door + mountains through it
ck(5, 3560, V((DXC + 0.8, 8.6, 1.20)), V((DXC + 0.0, Y1, 4.1)), 20, 8)
ck(5, 3600, V((DXC + 2.0, 13.3, 1.6)), V((DXC - 1.0, Y1 + 20, 3.0)), 24, 8)
ck(5, 3640, V((DXC + 1.4, Y1 + 2.9, 1.70)), FACE_P(3640), 30, 5.6)                   # in front of him: hands on head
ck(5, 3690, V((DXC + 1.1, Y1 + 2.4, 1.72)), FACE_P(3690), 34, 5.6)
ck(5, 3749, V((DXC + 6.0, Y1 + 15.0, 9.5)), V((DXC + 0.2, Y1 + 0.5, 1.6)), 24, 8)    # crane up and back: tiny in the doorway
ck(5, 3772, V((DXC + 7.5, Y1 + 18.0, 12.0)), V((DXC + 0.2, Y1 + 0.5, 1.6)), 24, 8)
# ---------------------------------------------------------------- S6: back at the desk; REPLY untouched; back to frame 1
ck(6, 3773, V((-17.75, 0.75, 1.35)), LAP_P + V((-0.10, 0, 0.13)), 45, 8)            # over his shoulder: REPLY
ck(6, 3820, V((-17.80, 0.70, 1.33)), LAP_P + V((-0.11, 0.02, 0.13)), 50, 8)
ck(6, 3836, V((-18.45, 1.05, 1.75)), FACE_P(3836), 34, 5.6)                       # round the front of him over the desk (not through his head)
ck(6, 3850, V((-18.70, -0.42, 1.32)), FACE_P(3850), 36, 5.6)                        # pull to his face (slumped)
ck(6, 3906, F1 + V((-1.40, -0.32, 0.12)), FACE_P(3906), 28, 5.6)                  # v202: slow push-in through the tail
ck(6, FEND, F1 + V((-0.95, -0.24, 0.07)), FACE_P(FEND), 34, 5.6)          # = the frame-1 framing (loop)

WHIP = 2   # v202 director note: whips 2 frames
def key_camera():
    prev = None; per = {}
    order = list(SHOTS)
    for s, (a, b) in SHOTS.items():
        ks = sorted(CK[s], key=lambda k: k[0])
        fr = [k[0] for k in ks]
        ch = [pchip(fr, [k[1][i] for k in ks]) for i in range(3)]
        ct = [pchip(fr, [k[2][i] for k in ks]) for i in range(3)]
        cl = pchip(fr, [k[3] for k in ks]); cf = pchip(fr, [k[4] for k in ks])
        for f in range(a, b + 1):
            loc = V([c(f) for c in ch]); tgt = V([c(f) for c in ct])
            d = tgt - loc
            # whips: the last WHIP frames of a shot swing right, the first WHIP frames of the next arrive from the left
            yaw_off = 0.0
            if s != order[-1] and f > b - WHIP: yaw_off = -42 * ease((f - (b - WHIP)) / WHIP)
            if s != order[0] and f < a + WHIP: yaw_off = 42 * (1 - ease((f - a) / WHIP))
            d = Matrix.Rotation(math.radians(yaw_off), 3, 'Z') @ d
            q = d.to_track_quat('-Z', 'Y')
            if prev is not None and q.dot(prev) < 0: q.negate()
            prev = q
            per[f] = (loc, q, cl(f), (tgt - loc).length, cf(f))
    for f, (loc, q, lens, fd, fs) in per.items():
        cam.location = loc; cam.rotation_quaternion = q; camd.lens = lens
        camd.dof.focus_distance = max(0.05, fd); camd.dof.aperture_fstop = max(2.8, fs)
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
        camd.keyframe_insert('lens', frame=f); camd.dof.keyframe_insert('focus_distance', frame=f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
    cuts = {b for (a, b) in SHOTS.values()}
    for idb in (cam, camd):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT' if int(round(k.co.x)) in cuts else 'LINEAR'
    return cuts
CUTS = key_camera()
sc['cuts'] = sorted(CUTS)
# ---------------------------------------------------------------- render settings (final package) + motion blur
r = sc.render
r.engine = 'CYCLES'
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = FEND
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6
sc.cycles.transparent_max_bounces = 12; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.cycles.texture_limit_render = '2048'
r.use_persistent_data = True
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = 'START'
for f_, v_ in ((1, 0.5), (370, 0.5), (380, 0.18), (720, 0.18), (730, 0.5)):   # v202: less smear on the fast desk/tower/pallet-bay moves
    r.motion_blur_shutter = v_; r.keyframe_insert('motion_blur_shutter', frame=f_)
r.motion_blur_shutter = 0.5
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
r.filepath = '//render/ESC001_####.png'
vl.layer_collection.children['LIB'].exclude = True
print('CAMERA_DONE cuts', sorted(CUTS))
