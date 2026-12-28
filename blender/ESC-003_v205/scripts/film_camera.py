# exec'd from film.py after film_devices.py: the ONE camera. Waypoints (frame, location, target, lens, mode).
# mode 'abs' = world; 'lev' = z relative to the sea level at that frame; 'boat' = relative to the boat (xy) and the level (z).
# All waypoints go to world at their own frames, PCHIP through them (monotone, no overshoot), then between two waypoints of the
# same relative mode the frame-by-frame reference motion is added back (so a 'lev' shot rides the rising sea exactly).
DKF = V((DECK_X, DECK_Y, DECK)); FACE_D = DKF + V((0, 0, 1.58)); CROWN = V((139.7, 56.8, 0.0))     # fluted tower axis
STP = V((3.0, -8.95, 0.15)); STOOP_FACE = V((1.25, -11.55, STOOP_TOP + 1.6))
WALK_P = V((WIN_X + 0.95, WT.y + 0.4, 500.05)); WALK_FACE = WALK_P + V((0, 0, 1.6))
BTN_P = SB + V((0, 0, 1.0))
def MB(f): return seat_world(f) + V((0, 0, 1.25)) - V((0, 0, level(f)))      # his face in 'lev' space
mb = V((0.45, -5.65, 1.45))       # his face in boat/lev space while tied at the stoop
CK = [
    # S0/S1 hook on the deck, pull back past the parapet, rewind dive down the ESB's south side into 34th St
    # v205 HOOK (client reference): a low push over the backs of the crowd on the west shore, streams arcing into Manhattan
    (1, V((-1708.5, 30.0, 4.0)), V((-1670.0, 32.0, 0.0)), 24, 'abs'),
    (55, V((-1695.0, 31.0, 4.8)), V((-1652.0, 34.0, 0.0)), 24, 'abs'),
    (109, V((-1662.0, 28.0, 30.0)), V((-1450.0, 40.0, 0.0)), 22, 'abs'),
    # "urinating into Manhattan every single day": rise to the whole shoreline lined with people, then swoop over the city into 34th St
    (170, V((-1650.0, -90.0, 260.0)), V((-1250.0, 160.0, 0.0)), 24, 'abs'),
    (230, V((-900.0, -210.0, 230.0)), V((0.0, 0.0, 0.0)), 26, 'abs'),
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
    # v205: orbit while he points (tunnel, outlet, everywhere), then crane up the street canyon
    (1045, V((1.5, -8.5, 1.9)), V((3.62, -5.95, 1.3)), 28, 'abs'),
    (1100, V((5.0, -8.3, 1.7)), V((3.62, -5.95, 1.45)), 28, 'abs'),
    (1150, V((3.9, -9.4, 3.4)), V((3.62, -5.95, 1.4)), 27, 'abs'),
    (1180, V((3.4, -9.3, 48.0)), V((3.62, -5.95, 0.5)), 26, 'abs'),
    # S4 the wall rises (1200-1320) across the island while the camera flies to it (1.5 s), then MAIN on the walkway
    (1215, V((4.0, -30.0, 330.0)), V((WIN_X, WT.y, 150.0)), 24, 'abs'),
    (1268, V((850.0, -520.0, 660.0)), V((WIN_X - 60.0, WT.y - 40.0, 260.0)), 26, 'abs'),
    (1300, V((WIN_X + 4.0, WT.y - 150.0, 545.0)), WALK_FACE + V((0, 0, -6.0)), 26, 'abs'),
    (1336, V((WIN_X - 4.2, WT.y - 2.6, 503.0)), WALK_FACE + V((0.3, 0.5, -0.25)), 28, 'abs'),
    (1420, V((WIN_X - 3.4, WT.y - 1.7, 502.4)), WALK_FACE + V((0.5, 0.7, -0.15)), 30, 'abs'),
    # "taller than the Empire State Building": round behind him, over his shoulder to the ESB (below eye level) and its 443 m line
    (1500, V((WIN_X + 3.2, WT.y - 2.4, 502.5)), V((WIN_X - 46.0, WT.y + 9.0, 489.0)), 24, 'abs'),
    (1560, V((WIN_X + 3.8, WT.y - 0.6, 502.4)), V((WIN_X - 45.7, WT.y + 6.4, 489.9)), 24, 'abs'),
    (1600, V((WIN_X + 3.5, WT.y - 0.4, 502.3)), V((WIN_X - 45.9, WT.y + 6.2, 490.0)), 25, 'abs'),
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
    # v205 S10 the thought: push to his face, the bubble rises from his head (his street-level home, the phone)
    # v205 S11 the dive in 3D: gear on in the boat, the jump, down with him through the yellow, the window, the grab, back up, surfacing
    (3746, V((2.3, -2.6, 1.35)), V((1.2, -5.3, 1.45)), 26, 'lev'),
    (3790, V((3.4, -3.3, 1.1)), V((1.1, -6.3, 0.7)), 24, 'lev'),
    (3812, V((2.9, -4.9, 0.55)), V((1.1, -7.6, -1.2)), 22, 'lev'),
    (4040, V((0.7, -8.4, -72.9)), V((-1.5, -11.6, -73.5)), 24, 'lev'),
    (4100, V((1.1, -8.3, -72.6)), V((-1.2, -10.8, -73.2)), 26, 'lev'),
    (4132, V((1.8, -8.6, -70.6)), V((-0.6, -9.7, -67.8)), 22, 'lev'),
    (4258, V((3.3, -6.2, -3.2)), V((1.2, -6.8, 0.3)), 22, 'lev'),
    (4290, V((3.3, -4.4, 0.9)), V((1.2, -6.8, 0.75)), 26, 'lev'),
    (4400, V((2.7, -3.6, 1.15)), V((1.2, -6.8, 0.95)), 30, 'lev'),
    (4499, V((2.4, -3.3, 1.25)), V((1.2, -6.8, 1.05)), 32, 'lev'),
    # v205 S12 CUT to the wall: everyone on Earth along the top of the wall, streams falling into the sea; the +20,000,000 L sign
    (4500, WC_IN - WC_INW * 8.6 + V((0, 0, 3.3)), WC_IN + WC_INW * 80.0 + V((0, 0, -48.0)), 24, 'abs'),
    (4610, WC_IN - WC_INW * 8.0 + WC_T * 18.0 + V((0, 0, 3.6)), WC_IN + WC_INW * 80.0 + WC_T * 30.0 + V((0, 0, -44.0)), 24, 'abs'),
    (4700, WC_IN - WC_INW * 9.0 + WC_T * 30.0 + V((0, 0, 4.4)), WC_IN + WC_INW * 80.0 + WC_T * 26.0 + V((0, 0, -30.0)), 24, 'abs'),
    (4768, WC_IN - WC_INW * 14.0 + WC_T * 36.0 + V((0, 0, 9.0)), WC_IN + WC_INW * 110.0 + WC_T * 30.0 + V((0, 0, -40.0)), 24, 'abs'),
    # "enough to fill around eight Olympic swimming pools": out over the wall to the pools across the East River, in low as they fill
    (4806, WC_IN - WC_INW * 70.0 + WC_T * 30.0 + V((0, 0, 160.0)), V((2720.0, E.y - 60.0, 0.0)), 24, 'abs'),      # up and over the wall, the pools ahead
    (4851, V((2420.0, E.y - 430.0, 330.0)), V((2720.0, E.y + 10.0, 0.0)), 24, 'abs'),
    (4900, V((2640.0, E.y - 190.0, 36.0)), V((2722.0, E.y - 30.0, 0.0)), 26, 'abs'),
    (4960, V((2686.0, E.y - 100.0, 12.0)), V((2721.0, E.y - 48.0, 2.0)), 26, 'abs'),
    (5009, V((2697.0, E.y - 106.0, 8.0)), V((2722.0, E.y - 62.0, 1.8)), 28, 'abs'),
    # CUT back to him in the boat
    (5010, V((-3.2, -3.4, 2.4)), V((-0.6, -0.6, 1.3)), 26, 'boat'),
    # S13 the long rise; the boat drifts to the ESB; the camera rides with it
    (5040, V((-3.4, -3.6, 2.5)), V((-0.5, -0.6, 1.4)), 26, 'boat'),
    (5300, V((-4.6, -5.6, 3.0)), V((1.5, 1.5, 3.5)), 24, 'boat'),
    (5440, V((-4.2, -5.0, 2.6)), V((1.0, 1.5, 4.0)), 24, 'boat'),
    (5496, V((-3.6, -4.6, 2.4)), V((1.0, 1.5, 2.5)), 24, 'boat'),
    # S14 tilt up the real crown from the boat (hides his step up onto tier 2), then the whole crown with MAIN on its terrace
    (5512, V((DECK_X - 16.0, DECK_Y - 9.0, SEA_DECK + 3.0)), V((CROWN.x, CROWN.y, DECK + 22.0)), 24, 'abs'),
    (5545, V((DECK_X - 30.0, DECK_Y - 10.0, DECK + 5.0)), V((CROWN.x, CROWN.y, DECK + 24.0)), 24, 'abs'),
    (5610, V((DECK_X - 60.0, DECK_Y - 30.0, DECK + 8.0)), V((CROWN.x, CROWN.y, DECK + 25.0)), 24, 'abs'),
    # S15 "you could stand on its roof and still be surrounded by urine": push in to MAIN, the fluted tower and the spire behind him
    (5700, V((DECK_X - 24.0, DECK_Y - 12.0, DECK + 3.0)), V((CROWN.x - 6.0, CROWN.y, DECK + 14.0)), 24, 'abs'),
    (5800, V((DECK_X - 7.0, DECK_Y - 4.0, DECK + 1.4)), V((DECK_X + 1.5, DECK_Y, DECK + 4.4)), 24, 'abs'),
    (FEND, V((DECK_X - 3.7, DECK_Y - 2.3, DECK + 1.25)), V((DECK_X + 0.5, DECK_Y + 0.1, DECK + 2.55)), 28, 'abs'),
]
# v205: the dive camera follows his computed head path (keys every 24 frames), a little behind and above, looking along his line
def head_at(f):
    k_ = max(k for k in ROOTK if k <= f); x_, y_, z_, yw_, _it, pt_ = ROOTK[k_][:6]
    return head_from(V((x_, y_, z_)), yw_, pt_)
for f_ in list(range(3842, 4012, 24)) + [4012]:
    hd_ = head_at(f_); CK.append((f_, hd_ + V((1.5, 2.4, 0.9)), hd_ + V((-0.2, -0.8, -1.6)), 22, 'abs'))
for f_ in list(range(4150, 4250, 24)) + [4246]:
    hd_ = head_at(f_); CK.append((f_, hd_ + V((1.6, 2.2, -1.4)), hd_ + V((-0.2, -0.6, 1.2)), 22, 'abs'))
CK.sort(key=lambda c_: c_[0])
_seen = {}
for c_ in CK: _seen[c_[0]] = c_
CK = [_seen[k_] for k_ in sorted(_seen)]
print('CAM_KEYS', len(CK))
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
set_interp(cam, 'LINEAR'); set_interp(camd, 'LINEAR')
print('CAM_BELOW_SEA frames:', len(low), low[:20])
