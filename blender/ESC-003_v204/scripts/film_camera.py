# exec'd from film.py after film_devices.py: the ONE camera. Waypoints (frame, location, target, lens, mode).
# mode 'abs' = world; 'lev' = z relative to the sea level at that frame; 'boat' = relative to the boat (xy) and the level (z).
# All waypoints go to world at their own frames, PCHIP through them (monotone, no overshoot), then between two waypoints of the
# same relative mode the frame-by-frame reference motion is added back (so a 'lev' shot rides the rising sea exactly).
DKF = V((E.x - 0.9, E.y - 5.45, DECK)); FACE_D = DKF + V((0, 0, 1.58))
STP = V((3.0, -8.95, 0.15)); STOOP_FACE = V((1.25, -11.55, STOOP_TOP + 1.6))
WALK_P = V((WIN_X + 0.95, WT.y + 0.4, 500.05)); WALK_FACE = WALK_P + V((0, 0, 1.6))
BTN_P = SB + V((0, 0, 1.0))
def MB(f): return seat_world(f) + V((0, 0, 1.25)) - V((0, 0, level(f)))      # his face in 'lev' space
mb = V((0.45, -5.65, 1.45))       # his face in boat/lev space while tied at the stoop
CK = [
    # S0/S1 hook on the deck, pull back past the parapet, rewind dive down the ESB's south side into 34th St
    (1, DKF + V((1.6, -4.6, 1.35)), FACE_D + V((0, 0, -0.45)), 24, 'abs'),      # HOOK: a fast push-in on the moment
    (60, DKF + V((0.55, -1.75, 1.4)), FACE_D + V((0, 0, -0.12)), 32, 'abs'),
    (84, DKF + V((0.5, -1.65, 1.45)), FACE_D + V((0, 0, -0.08)), 33, 'abs'),
    (110, V((E.x + 0.5, E.y - 24.0, DECK + 4.0)), FACE_D, 26, 'abs'),
    (150, V((E.x, E.y - 52.0, 300.0)), V((E.x, E.y - 18.0, 230.0)), 24, 'abs'),
    (220, V((E.x - 20.0, E.y - 46.0, 170.0)), V((E.x - 12.0, E.y - 20.0, 95.0)), 24, 'abs'),
    (280, V((E.x - 60.0, -2.0, 60.0)), V((40.0, -6.0, 2.0)), 24, 'abs'),
    (308, V((22.0, -0.5, 10.0)), V((3.0, -9.0, 1.0)), 26, 'abs'),
    (330, V((8.5, -1.0, 2.3)), STP + V((0, 0, 1.45)), 26, 'abs'),
    (418, V((3.9, -6.3, 1.6)), STP + V((0, 0, 1.47)), 30, 'abs'),
    # S2 gutter dolly, drain, manhole, whip to the subway, rise and look west to the Hudson
    (443, V((-1.5, -6.2, 0.45)), V((3.4, -6.8, 0.25)), 24, 'abs'),
    (500, V((1.4, -5.8, 0.48)), V((3.5, -7.2, 0.5)), 26, 'abs'),
    (545, V((1.6, -5.7, 0.55)), V((3.6, -7.2, 0.55)), 26, 'abs'),
    (568, V((3.0, -10.4, 1.55)), V((5.0, -5.0, 0.5)), 26, 'abs'),
    (596, V((2.9, -10.6, 1.7)), V((6.0, -3.0, 0.4)), 22, 'abs'),
    (630, V((3.1, -10.7, 1.9)), V((8.0, -2.0, 1.0)), 20, 'abs'),
    (665, V((3.6, -10.6, 2.1)), V((7.0, 0.0, 1.0)), 19, 'abs'),
    (760, V((12.0, 0.0, 12.0)), V((-400.0, 0.0, 4.0)), 24, 'abs'),
    (825, V((8.0, -0.5, 13.0)), V((-500.0, -1.0, 3.0)), 24, 'abs'),
    # S3 kneel + slap, then the big pull-up over the island
    (872, V((2.4, -7.7, 0.8)), V((3.5, -6.2, 0.75)), 26, 'abs'),
    (960, V((2.5, -7.6, 0.85)), V((3.55, -6.25, 0.8)), 26, 'abs'),
    (1000, V((2.5, -7.8, 1.35)), V((3.62, -5.95, 1.15)), 30, 'abs'),
    (1045, V((2.0, -8.9, 2.6)), V((3.62, -5.95, 0.9)), 28, 'abs'),
    # v204: stay on MAIN reacting at the street ("any other place the liquid could escape"), then a <=3 s crane + fly-over to the rising wall
    (1110, V((3.0, -8.6, 1.75)), V((3.62, -5.95, 1.45)), 32, 'abs'),
    (1175, V((3.9, -8.3, 1.65)), V((3.62, -5.95, 1.55)), 34, 'abs'),
    (1215, V((3.2, -9.6, 4.0)), V((3.62, -5.95, 1.6)), 30, 'abs'),
    # S4 rise high over the island looking east: the wall rises across the far side, the ESB on the way; then down to him on the walkway
    (1238, V((3.4, -9.3, 60.0)), V((3.62, -5.95, 0.5)), 26, 'abs'),        # straight up the street canyon (clears the roofs)
    (1268, V((4.0, -30.0, 330.0)), V((WIN_X, WT.y, 150.0)), 24, 'abs'),
    (1350, V((850.0, -520.0, 660.0)), V((WIN_X - 60.0, WT.y - 40.0, 260.0)), 26, 'abs'),
    (1405, V((WIN_X + 4.0, WT.y - 150.0, 545.0)), WALK_FACE + V((0, 0, -6.0)), 26, 'abs'),      # along the wall top from the south: walkway, city, river
    (1440, V((WIN_X - 4.2, WT.y - 2.6, 503.0)), WALK_FACE + V((0.3, 0.5, -0.25)), 28, 'abs'),
    (1500, V((WIN_X - 3.4, WT.y - 1.7, 502.4)), WALK_FACE + V((0.5, 0.7, -0.15)), 32, 'abs'),
    (1580, V((WIN_X - 3.0, WT.y - 0.9, 502.0)), WALK_FACE + V((0.6, 0.8, -0.1)), 32, 'abs'),
    (1623, V((WIN_X - 2.7, WT.y - 0.3, 501.85)), WALK_FACE + V((0.7, 0.9, -0.05)), 28, 'abs'),
    # S5 START: CU on the button from his right, tilt to his face
    (1650, V((WIN_X - 1.4, WT.y + 3.0, 502.1)), V((WIN_X + 0.95, WT.y + 0.9, 501.35)), 26, 'abs'),
    (1692, V((WIN_X - 1.45, WT.y + 3.05, 502.05)), V((WIN_X + 0.95, WT.y + 0.85, 501.4)), 26, 'abs'),
    (1714, V((WIN_X - 0.9, WT.y + 2.4, 501.8)), WALK_FACE, 30, 'abs'),
    # S6 whip-dive to the street, the stoop, the pole ring (20 cm), the foot lift
    (1742, V((WIN_X - 220.0, WT.y - 30.0, 440.0)), V((0.0, -4.0, 0.0)), 24, 'abs'),
    (1776, V((120.0, -3.0, 90.0)), V((0.0, -8.0, 2.0)), 24, 'abs'),
    (1805, V((4.6, -6.4, 3.1)), STOOP_FACE, 26, 'abs'),
    (1900, V((3.3, -8.0, 3.0)), STOOP_FACE + V((0, 0.2, -0.2)), 28, 'abs'),
    (1990, V((2.65, -5.6, 0.6)), V((1.2, -7.45, 0.32)), 32, 'abs'),
    (2032, V((3.0, -7.9, 2.4)), STOOP_FACE + V((0, 0.1, -0.6)), 26, 'abs'),
    # S7 the car insert as the cars go under, back to him in the boat (rides the level)
    (2096, V((2.0, -3.0, 1.6)), V((-4.0, -6.0, 1.0)), 26, 'abs'),
    (2150, V((-3.5, -1.2, 1.2)), V((-12.5, -5.6, -0.3)), 26, 'lev'),
    (2250, V((-4.0, -1.0, 1.4)), V((-12.0, -5.6, -0.2)), 26, 'lev'),
    (2330, V((-1.2, -2.5, 1.5)), mb, 26, 'lev'),
    (2400, V((-1.6, -2.3, 1.5)), V((6.0, -6.8, 0.8)), 26, 'lev'),
    (2518, V((-0.8, -2.4, 1.45)), mb, 28, 'lev'),
    # S8 orbit, bus, traffic light, lower floors
    (2600, V((-0.5, -1.4, 1.6)), mb, 28, 'lev'),
    (2700, V((2.0, -3.0, 1.55)), mb, 32, 'lev'),
    (2740, V((-3.4, -7.6, 1.7)), V((12.0, -1.0, 0.0)), 26, 'lev'),
    (2850, V((3.8, -7.6, 1.7)), V((-20.0, 4.0, 0.3)), 26, 'lev'),
    (2920, V((2.3, -1.5, 1.7)), V((1.3, -12.0, 1.4)), 24, 'lev'),
    # S9 the rising ride (ESB behind him), tower gauge at 75 m
    (2995, V((3.0, -1.4, 1.9)), mb, 24, 'lev'),
    (3200, V((0.9, -3.0, 2.0)), mb + V((0, 0, 0.05)), 30, 'lev'),
    (3330, V((-0.8, -3.6, 1.9)), mb + V((0, 0, 0.15)), 34, 'lev'),
    (3420, V((-1.3, -4.4, 1.75)), mb + V((0, 0, 0.1)), 36, 'lev'),
    # S10 push to his face, tilt up to the phone panel
    (3465, V((1.05, -2.3, 1.4)), mb, 30, 'lev'),
    (3540, V((1.15, -2.05, 1.45)), mb, 32, 'lev'),
    (3585, V((1.1, -1.5, 1.95)), V((0.75, -5.0, 2.25)), 28, 'lev'),
    (3700, V((1.05, -1.45, 2.0)), V((0.85, -5.0, 2.1)), 28, 'lev'),
    # S11 MAIN + the dive panel; vertical pan follows the diver down and up; the timer
    (3752, V((-1.2, -1.2, 1.65)), V((-1.3, -5.5, 1.7)), 20, 'lev'),
    (3800, V((-1.25, -1.1, 1.95)), V((-1.35, -5.5, 2.5)), 20, 'lev'),
    (3950, V((-0.9, -1.7, 1.8)), V((-1.25, -5.5, 2.0)), 22, 'lev'),
    (4080, V((0.75, -3.0, 1.5)), mb, 30, 'lev'),
    (4160, V((0.65, -2.8, 1.5)), mb, 32, 'lev'),
    (4240, V((-1.3, -1.1, 1.45)), V((-1.4, -5.5, 1.3)), 21, 'lev'),
    (4420, V((-1.25, -1.4, 1.95)), V((-1.35, -5.5, 2.45)), 20, 'lev'),
    (4478, V((-0.3, -3.2, 1.6)), V((0.2, -5.6, 1.5)), 26, 'lev'),
    # S12 up and back: the 8 pools east of the boat
    (4530, V((0.9, -2.5, 1.6)), mb, 30, 'lev'),
    # v204: MAIN large (3/4 from his left, west of the boat) with the pools and the litre counter behind him
    (4610, V((1.6, -3.3, 2.15)), V((-0.6, -16.0, 0.2)), 21, 'lev'),
    (4720, V((1.75, -3.45, 2.2)), V((-0.9, -20.0, 0.3)), 20, 'lev'),
    (4850, V((1.6, -3.55, 2.15)), V((-1.1, -19.0, 0.4)), 21, 'lev'),
    (4990, V((-1.4, -3.4, 2.2)), V((1.0, -7.5, 1.0)), 24, 'lev'),
    # S13 the long rise; the boat drifts to the ESB; the camera rides with it
    (5018, V((-3.2, -3.4, 2.4)), V((-0.6, -0.6, 1.3)), 26, 'boat'),
    (5300, V((-4.6, -5.6, 3.0)), V((1.5, 1.5, 3.5)), 24, 'boat'),
    (5440, V((-4.2, -5.0, 2.6)), V((1.0, 1.5, 4.0)), 24, 'boat'),
    (5496, V((-3.6, -4.6, 2.4)), V((1.0, 1.5, 2.5)), 24, 'boat'),
    (5512, V((E.x - 6.0, E.y - 10.0, DECK + 3.5)), V((E.x - 10.3, E.y + 0.9, DECK + 9.0)), 28, 'abs'),      # the mast (it stands ~10 m west of the bbox centre)
    # S14 mast tilt (hides his step onto the roof), down to him standing: matches the frame-1 framing
    (5540, V((E.x + 1.6, E.y - 10.2, DECK + 1.7)), FACE_D + V((0, 0, -0.3)), 26, 'abs'),
    (5600, DKF + V((0.8, -2.8, 1.55)), FACE_D + V((0, 0, -0.2)), 28, 'abs'),
    (5690, DKF + V((0.55, -1.7, 1.5)), FACE_D, 32, 'abs'),
    # S15 the final pull-out + orbit to 2 km
    (5730, DKF + V((1.0, -3.6, 1.7)), FACE_D + V((0, 0, -0.3)), 28, 'abs'),
    (5800, DKF + V((0.75, -2.4, 1.45)), FACE_D + V((0, 0, -0.15)), 30, 'abs'),
    (FEND, DKF + V((0.45, -1.45, 1.55)), FACE_D + V((0, 0, -0.02)), 35, 'abs'),
]
def REF(f, mode):
    if mode == 'abs': return V((0, 0, 0))
    if mode == 'lev': return V((0, 0, level(f)))
    if mode == 'boat': return boat_xy(f) + V((0, 0, level(f)))
fr = [c[0] for c in CK]
locw = [c[1] + REF(c[0], c[4]) for c in CK]; tgtw = [c[2] + REF(c[0], c[4]) for c in CK]
P_L = [pchip(fr, [p[i] for p in locw]) for i in range(3)]
P_T = [pchip(fr, [p[i] for p in tgtw]) for i in range(3)]
P_F = pchip(fr, [c[3] for c in CK])
R_L = [pchip(fr, [c[1][i] for c in CK]) for i in range(3)]
R_T = [pchip(fr, [c[2][i] for c in CK]) for i in range(3)]
def seg_mode(f):
    for i in range(len(CK) - 1):
        if CK[i][0] <= f <= CK[i + 1][0]:
            m0, m1 = CK[i][4], CK[i + 1][4]
            return m0 if (m0 == m1 and m0 != 'abs') else None
    return None
def cam_at(f):
    m = seg_mode(f)
    if m:
        r = REF(f, m); return V([R_L[i](f) for i in range(3)]) + r, V([R_T[i](f) for i in range(3)]) + r
    return V([P_L[i](f) for i in range(3)]), V([P_T[i](f) for i in range(3)])
prevq = None; low = []
for f in range(1, FEND + 1):
    loc, tgt = cam_at(f)
    d = (tgt - loc)
    q = d.to_track_quat('-Z', 'Y')
    if prevq is not None and q.dot(prevq) < 0: q.negate()
    prevq = q
    cam.location = loc; cam.rotation_quaternion = q; camd.lens = P_F(f)
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f); camd.keyframe_insert('lens', frame=f)
    if f % 2 == 1 or f == FEND: pill_place(f, camd.lens)
    l = level(f)
    if SEA.hide_render is False and loc.z < l + 0.45 and (f < 331 or f > 1760): low.append(f)
set_interp(cam, 'LINEAR'); set_interp(camd, 'LINEAR'); set_interp(PILL, 'LINEAR')
print('CAM_BELOW_SEA frames:', len(low), low[:20])
