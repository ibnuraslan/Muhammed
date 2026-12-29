# exec'd from film.py after f_dev: the one camera (per-beat PCHIP keys; keys <= 4 frames apart = a hard reframe hidden in a whip,
# the orbit-wipe or the airbag), face lights, render settings, VO, save.
camd = bpy.data.cameras.new('FilmCam'); cam = OBJ.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.02; camd.clip_end = 400
camd.dof.use_dof = True
B = {1: (1, 157), 2: (158, 559), 3: (560, 983), 4: (984, 1163), 5: (1164, 1231), 6: (1232, 1322), 7: (1323, 1435), 8: (1436, 1703),
     9: (1704, 1860), 10: (1861, 2018), 11: (2019, 2153), 12: (2154, 2221), 13: (2222, 2334), 14: (2335, 2492), 15: (2493, 2560),
     16: (2561, 2673), 17: (2674, 2897), 18: (2898, 3032), 19: (3033, 3234), 20: (3235, 3510)}
CK = {s_: [] for s_ in B}
def ck(s_, f, loc, tgt, lens, fs=4.0):
    CK[s_].append((f, V(loc), V(tgt), lens, fs))
_hc = {}
def HEAD(a, f, fwd=0.06, up=0.03):
    k = (a.name, f)
    if k not in _hc:
        Mh = bone_w(a.rig, 'Head', f); fw = yawd(a.at(f)[3]) @ V((1, 0, 0))     # stance facing (rest faces +X)
        _hc[k] = (Mh.translation, fw)
    p, fw = _hc[k]
    return p + V((0, 0, 0.08 + up)) + fw * fwd
def orbit(c, r, ang, z): return V((c.x + r * math.cos(math.radians(ang)), c.y + r * math.sin(math.radians(ang)), z))
MENU_C = V((0.0, 0.51, TOPZ + 0.02))
# ---- B1 (1-157): macro on his hands opening the blank menu (camera at his right shoulder, logo upright), rise + arc to his face
ck(1, 1, (0.46, -0.16, 1.70), MENU_C + V((0.0, 0.0, 0.05)), 28, 9)      # client hook rule: push-in over his shoulder from frame 1
ck(1, 40, (0.29, 0.05, 1.48), MENU_C + V((-0.04, 0.03, 0)), 36, 9)
ck(1, 80, (0.36, 0.18, 1.40), MENU_C + V((-0.08, 0.02, 0.02)), 32, 8)
ck(1, 120, (0.62, 0.78, 1.25), HEAD(mA, 120) * 0.6 + MENU_C * 0.4, 28, 6)
ck(1, 157, (0.42, 1.02, 1.30), HEAD(mA, 157), 34, 5.6)
# ---- B2 (158-559): along the counter to the chef entering with the dishes; 3/4 on the set-down; push to his MCU at "die"
ck(2, 163, (0.30, 0.98, 1.28), HEAD(mA, 160), 34, 5.6)
# story-order rule (Dec 28): hold on MAIN through "you sit down"; hard reframe to the chef on "and the chef" (VO 221 = prov 246)
ck(2, 242, (0.30, 0.98, 1.28), HEAD(mA, 242), 34, 5.6)
ck(2, 246, (-0.35, 0.05, 1.28), oA.W(246, 0.2, 0, 1.25), 30, 5.6)
ck(2, 260, (-0.35, 0.05, 1.28), oA.W(260, 0.2, 0, 1.25), 30, 5.6)
ck(2, 296, (0.05, -0.28, 1.70), oA.W(296, 0.2, 0, 1.2), 28, 5.6)
ck(2, 330, (0.50, -0.50, 1.48), oA.W(330, 0.2, 0, 1.2), 28, 5.6)
ck(2, 400, (1.05, -0.55, 1.45), V((0.40, 0.72, 1.00)), 26, 5.6)
ck(2, 450, (0.70, -0.10, 1.34), HEAD(oA, 450), 32, 5.6)
ck(2, 520, (0.45, 0.12, 1.30), HEAD(oA, 520), 34, 5.6)
ck(2, 559, (0.42, 0.16, 1.30), HEAD(oA, 559), 36, 5.6)
# ---- B3 (560-983): MCU MAIN (smirk, palm), to the WOMAN + tray (cloche lift 755), insert on the soup, her tears, rack to MAIN
ck(3, 562, (-0.30, 1.02, 1.28), HEAD(mA, 570), 36, 5.6)
ck(3, 640, (-0.30, 1.02, 1.22), HEAD(mA, 640, 0.0, -0.1), 28, 5.6)
ck(3, 700, (-0.10, 0.95, 1.26), HEAD(mA, 700), 38, 5.6)
ck(3, 722, (0.45, 0.58, 1.42), V((0.70, 0.10, 1.10)), 26, 5.6)
ck(3, 748, (1.45, 0.82, 1.28), V((0.80, 0.30, 1.02)), 26, 5.6)
ck(3, 790, (1.48, 0.80, 1.30), V((0.78, 0.40, 1.00)), 26, 6)
ck(3, 830, (1.00, 0.80, 1.06), CL['W'] + V((0, 0, 0.06)), 34, 9)
ck(3, 865, (1.05, 0.82, 1.12), CL['W'] + V((0, -0.1, 0.12)), 32, 8)
ck(3, 900, (1.18, 0.88, 1.22), HEAD(wA, 900), 40, 5.6)
ck(3, 945, (1.12, 0.86, 1.22), HEAD(wA, 945), 44, 5.6)
ck(3, 983, (1.10, 0.92, 1.24), HEAD(mA, 983), 38, 2.8)
# ---- B4 (984-1163): the cloche lifts (side), then the dive to the top-down composition (cake, rose, sticker, the face-down receipt)
TOPC = V((-0.05, 0.60, TOPZ))
ck(4, 992, (0.95, 0.95, 1.22), CL['M'] + V((0, 0, 0.12)), 30, 6)
ck(4, 1028, (0.55, 0.85, 1.30), CL['M'] + V((0, 0, 0.05)), 30, 7)
ck(4, 1075, (TOPC.x + 0.02, TOPC.y - 0.08, 1.46), TOPC, 32, 10)
ck(4, 1110, (TOPC.x + 0.01, TOPC.y - 0.075, 1.42), TOPC, 32, 10)
ck(5, 1114, (0.29, 0.81, 1.01), HEAD(mA, 1114, 0.0, -0.17), 27, 5.6)   # director audit: intercut his reaction (VO ~853)
# ---- B5 (1164-1231): snap-tilt up to a low MCU on the laugh (the slap at 1180 in the lower frame)
ck(5, 1172, (0.28, 0.80, 1.00), HEAD(mA, 1172, 0.0, -0.18), 26, 5.6)
ck(5, 1231, (0.25, 0.82, 1.02), HEAD(mA, 1231, 0.0, -0.15), 28, 5.6)
# ---- B6 (1232-1322): CU his finger pushing the plate, tilt up to the grimace
ck(6, 1240, (0.48, 0.52, 1.06), PLATE_M0 + V((0, 0.02, 0.04)), 32, 9)
ck(6, 1280, (0.46, 0.60, 1.10), PLATE_M0 + V((0, 0.10, 0.04)), 32, 9)
ck(6, 1322, (0.35, 0.85, 1.22), HEAD(mA, 1322), 36, 5.6)
# ---- B7 (1323-1435): orbit-wipe round his head; the swap at 1367 (camera close behind his head, hair fills the frame)
hc_r = HEAD(mA, 1340, 0.0, -0.02)
for f, ang, r, z in ((1330, 75, 0.55, 1.24), (1335, 40, 0.48, 1.22), (1350, -20, 0.36, 1.20), (1360, -72, 0.42, 1.22), (1366, -88, 0.42, 1.22)):
    ck(7, f, orbit(hc_r, r, ang, z), hc_r, 30, 5.6)
hc_h = HEAD(mA, 1400, 0.0, -0.02)
for f, ang, r, z in ((1367, -92, 0.42, 1.22), (1372, -105, 0.44, 1.22), (1390, -140, 0.40, 1.21), (1412, -170, 0.55, 1.24), (1435, -195, 0.68, 1.28)):
    ck(7, f, orbit(hc_h, r, ang, z), hc_h, 30, 5.6)
# ---- B8 (1436-1703): dusk MCU, to the switch (her finger at 1460), lights on, the startle, widen to the party, banner
ck(8, 1436, orbit(hc_h, 0.70, -198, 1.29), hc_h, 30, 5.6)
ck(8, 1440, (HX + 0.85, 1.25, 1.50), SWP + V((-0.30, -0.35, -0.20)), 30, 6)
ck(8, 1466, (HX + 0.90, 1.30, 1.48), SWP + V((-0.28, -0.32, -0.22)), 32, 6)
ck(8, 1469, (HX + 0.55, 1.05, 1.30), HEAD(mA, 1480), 32, 5.6)
ck(8, 1520, (HX + 0.9, 2.05, 1.65), HEAD(mA, 1520, 0.0, -0.15), 20, 5.6)
ck(8, 1570, (HX + 0.75, 1.2, 1.55), V((HX - 0.6, 2.53, 1.9)), 20, 5.6)
ck(8, 1610, (HX + 0.55, 0.55, 1.45), V((HX + 0.0, 2.53, 2.25)), 22, 5.6)
ck(8, 1650, (HX + 0.70, 1.05, 1.40), HEAD(mA, 1650), 26, 5.6)
ck(8, 1703, (HX + 0.55, 0.85, 1.32), HEAD(mA, 1703), 32, 5.6)
# ---- B9 (1704-1860): follow her in with the cake, then the exact B4 top-down composition
ck(9, 1706, (HX + 0.0, 0.95, 1.55), wA.W(1706, 0.3, 0, 1.2), 24, 5.6)
ck(9, 1745, (HX - 0.30, 0.85, 1.50), wA.W(1745, 0.35, 0, 1.0), 26, 5.6)
ck(9, 1772, (HX - 0.10, 0.75, 1.40), PLATE_H + V((0, 0, 0.06)), 28, 8)
ck(9, 1800, (TOPC.x + HX + 0.02, TOPC.y - 0.08, 1.46), TOPC + V((HX, 0, 0)), 32, 10)
ck(9, 1860, (TOPC.x + HX, TOPC.y - 0.07, 1.40), TOPC + V((HX, 0, 0)), 33, 10)
# ---- B10 (1861-2018): from the sticker up to his face, push to an ECU of the panic
ck(10, 1872, (HX + 0.30, 0.82, 1.05), PLATE_H + V((0.07, -0.09, 0.03)), 32, 6)
ck(10, 1900, (HX + 0.32, 0.92, 1.22), HEAD(mA, 1900), 34, 4)
ck(10, 1960, (HX + 0.22, 0.75, 1.22), HEAD(mA, 1960), 44, 4)
ck(10, 2018, (HX + 0.16, 0.62, 1.22), HEAD(mA, 2018), 52, 4)
# ---- B11 (2019-2153): MCU over the cake, the fork offered from the right, his palms up
ck(11, 2030, (HX - 0.40, 0.98, 1.25), HEAD(mA, 2021, 0.0, -0.12), 26, 5.6)
ck(11, 2100, (HX - 0.34, 0.92, 1.24), HEAD(mA, 2100, 0.0, -0.12), 28, 5.6)
ck(11, 2153, (HX - 0.30, 0.90, 1.24), HEAD(mA, 2153, 0.0, -0.10), 30, 5.6)
# ---- B12 (2154-2221): tight on the daughter laughing, whip to SECOND laughing
ck(12, 2160, (HX + 0.05, 0.72, 1.45), HEAD(wA, 2156), 40, 5.6)
ck(12, 2180, (HX + 0.02, 0.78, 1.47), HEAD(wA, 2180), 42, 5.6)
ck(12, 2183, (HX + 0.02, 0.80, 1.50), HEAD(sA, 2192), 36, 5.6)
ck(12, 2221, (HX + 0.0, 0.82, 1.52), HEAD(sA, 2221), 40, 5.6)
# ---- B13 (2222-2334): CU the daughter, slow push; the fork laid down (2290) at the bottom of frame
ck(13, 2224, (HX + 0.10, 0.60, 1.36), HEAD(wA, 2224, 0.0, -0.04), 34, 5.6)
ck(13, 2334, (HX + 0.18, 0.56, 1.36), HEAD(wA, 2334, 0.0, -0.04), 40, 5.6)
# ---- B14 (2335-2492): CU the pickup, tilt up to the bite
ck(14, 2337, (HX + 0.32, 1.02, 1.10), PLATE_H + V((0.08, 0.0, 0.05)), 40, 8)    # across the table: his hand cuts beside the cake
ck(14, 2386, (HX + 0.30, 0.98, 1.10), PLATE_H + V((0.07, -0.02, 0.07)), 42, 8)
ck(14, 2410, (HX + 0.36, 0.78, 1.22), HEAD(mA, 2410, 0.0, -0.03), 36, 5.6)
ck(14, 2492, (HX + 0.30, 0.74, 1.22), HEAD(mA, 2492, 0.0, -0.03), 40, 5.6)
# ---- B15 (2493-2560): slow drift, one eye opens, relief
ck(15, 2493, (HX + 0.30, 0.74, 1.22), HEAD(mA, 2493), 40, 5.6)
ck(15, 2560, (HX + 0.20, 0.78, 1.24), HEAD(mA, 2560), 38, 5.6)
# ---- B16 (2561-2673): whip toward the night window (2575-2582) -> lands in the car (passenger seat) at 2583
ck(16, 2561, (HX + 0.20, 0.78, 1.24), HEAD(mA, 2561), 36, 5.6)
ck(16, 2580, (HX + 0.24, 0.80, 1.25), HEAD(mA, 2580), 34, 5.6)
CAMP = V((CX + 1.17 + 0.74, -9.38, 1.12))
def UNRIDE(p, f):       # a point on the moving car/driver -> where it is with the car at its stop (the camera rides the car)
    sc.frame_set(f); vl.update(); return CAR_M0 @ (CAR.matrix_world.inverted() @ p)
ck(16, 2583, CAMP + V((0.0, -0.20, 0.02)), V((CX + 1.17 - 1.5, -8.0, 1.2)), 22, 5.6)
ck(16, 2600, CAMP + V((0.0, -0.16, 0.02)), UNRIDE(HEAD(mA, 2600), 2600) * 0.55 + WHEEL_C * 0.45, 18, 5.6)   # his hands on the wheel in frame
ck(16, 2673, CAMP + V((0.02, -0.10, 0.02)), UNRIDE(HEAD(mA, 2673), 2673) * 0.6 + WHEEL_C * 0.4, 20, 5.6)
# ---- B17 (2674-2897): out of the windscreen to the red light (2696), back to him; headlights grow in his window; impact 2836
ck(17, 2676, CAMP + V((0.02, -0.05, 0.0)), UNRIDE(HEAD(mA, 2676), 2676), 24, 5.6)
ck(17, 2700, V((CX + 1.17 + 0.36, -9.86 - 0.66, 1.30)), V((CX + 7.6, 7.45, 3.0)) * 0.12 + HEAD(mA, 2700) * 0.88, 22, 5.6)
ck(17, 2730, V((CX + 1.17 + 0.34, -9.86 - 0.62, 1.30)), V((CX + 7.6, 7.45, 3.0)) * 0.12 + HEAD(mA, 2730) * 0.88, 24, 5.6)
# director audit: the crash seen from OUTSIDE (behind the Volvo's path): it enters frame and rams the driver door; then the airbag
ck(17, 2734, (CX - 10.5, -3.4, 1.70), V((CX + 0.4, -8.8, 0.95)), 26, 5.6)
ck(17, 2790, (CX - 9.3, -4.0, 1.65), V((CX + 0.2, -8.9, 0.90)), 28, 5.6)
ck(17, 2826, (CX - 8.5, -4.4, 1.58), V((CX + 0.3, -9.1, 0.90)), 30, 5.6)
ck(17, 2830, (CX - 2.0, -15.0, 1.25), V((CX + 0.2, -9.1, 0.80)), 22, 5.6)   # side-on: the nose rams the driver door
ck(17, 2846, (CX - 1.8, -14.4, 1.28), V((CX + 0.4, -9.25, 0.80)), 24, 5.6)
ck(17, 2850, (CX - 3.0, -13.2, 3.6), V((CX + 0.3, -8.9, 0.55)), 22, 5.6)    # v205: high over the contact: caved door, both crushed noses, glass    # v205: the damage: his caved-in door, the red car's crushed nose, glass
ck(17, 2876, (CX - 2.8, -12.9, 3.4), V((CX + 0.4, -9.0, 0.55)), 24, 5.6)
ck(17, 2880, CAMP + V((0.12, -0.02, 0.02)), AB.location * 1.0, 26, 5.6)
ck(17, 2897, CAMP + V((0.16, -0.02, 0.02)), AB.location * 1.0, 26, 5.6)
# ---- B18 (2898-3032): LATER: pull back out of the passenger window into the wreck; the officer walks up with his torch
# director audit: crumpled nose + the Volvo in his door + glass on the road; arc over the hood to the officer searching with his torch
ck(18, 2898, (CX + 0.1, -5.3, 1.35), V((CX + 1.0, -8.3, 0.55)), 24, 5.6)   # low: crumpled nose, glass on the road, the Volvo in his door
ck(18, 2950, (CX + 1.2, -4.9, 1.55), V((CX + 1.6, -9.0, 0.90)), 24, 5.6)
ck(18, 3000, (CX + 4.6, -7.4, 1.65), HEAD(sA, 3000), 28, 5.6)
ck(18, 3032, (CX + 4.7, -8.0, 1.62), HEAD(sA, 3032) + V((-0.25, 0.3, -0.25)), 32, 5.6)
# ---- B19 (3033-3235): the torch beam on the receipt (inside, over the seat, text upright); his gloved hand comes in and takes it
ck(19, 3036, (RCP.x - 0.05, RCP.y - 0.30, RCP.z + 0.55), RCP, 28, 7)
ck(19, 3130, (RCP.x + 0.01, RCP.y - 0.16, RCP.z + 0.40), RCP + V((0, 0.02, 0)), 30, 9)
ck(19, 3195, (RCP.x + 0.02, RCP.y - 0.17, RCP.z + 0.41), RCP + V((0.02, 0.02, 0)), 30, 9)
ck(19, 3233, (RCP.x + 0.02, RCP.y - 0.18, RCP.z + 0.42), RCP + V((0.02, 0.02, 0)), 30, 9)    # holds: the hand lifts the receipt out of frame
# ---- B20 (3236-3510): over his shoulder, the receipt in his gloved hand ("printed at the bottom, final meal confirmed");
#      then in front of him, pushing in on his face as he reads (end on the character, camera moving)
def RECV(f): sc.frame_set(f); vl.update(); return RC2.matrix_world.translation.copy()
# his POV: the camera just in front of his eyes, the receipt in his gloved hand ("printed at the bottom, final meal confirmed")
ck(20, 3237, HEAD(sA, 3237, 0.16, -0.02), RECV(3237), 30, 8)
ck(20, 3330, HEAD(sA, 3330, 0.19, -0.03), RECV(3330) + V((0, 0, -0.01)), 32, 8)
ck(20, 3390, HEAD(sA, 3390, 0.21, -0.03), RECV(3390) + V((0, 0, -0.02)), 34, 8)
ck(20, 3394, (CX + 4.40, -9.86, 1.38), HEAD(sA, 3394) + V((0, 0, -0.16)), 40, 4)
ck(20, 3510, (CX + 3.98, -9.78, 1.56), HEAD(sA, 3510) + V((0, 0, -0.03)), 55, 4)

def key_camera():
    """ONE continuous path over all beats' keys (PCHIP); keys <= 4 frames apart start a new segment (intentional hard reframe)."""
    prev = None; cuts = set()
    ks = sorted([k for s_ in CK for k in CK[s_]], key=lambda k: k[0])
    segs = [[ks[0]]]
    for k in ks[1:]:
        if k[0] - segs[-1][-1][0] <= 4: segs.append([k])
        else: segs[-1].append(k)
    for si, seg in enumerate(segs):
        f0 = 1 if si == 0 else seg[0][0]
        f1 = (segs[si + 1][0][0] - 1) if si + 1 < len(segs) else FEND
        if si + 1 < len(segs): cuts.add(f1)
        fr = [k[0] for k in seg]
        if len(fr) == 1: fr, seg = [fr[0], fr[0] + 1], [seg[0], seg[0]]
        ch = [pchip(fr, [k[1][i] for k in seg]) for i in range(3)]
        ct = [pchip(fr, [k[2][i] for k in seg]) for i in range(3)]
        cl = pchip(fr, [k[3] for k in seg]); cf = pchip(fr, [k[4] for k in seg])
        for f in range(f0, f1 + 1):
            loc = V([c(f) for c in ch]); tgt = V([c(f) for c in ct])
            e = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
            if prev is not None: e.make_compatible(prev)
            prev = e
            cam.location = loc; cam.rotation_euler = e; camd.lens = cl(f)
            camd.dof.focus_distance = max(0.1, (tgt - loc).length); camd.dof.aperture_fstop = max(2.8, cf(f))
            cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
            camd.keyframe_insert('lens', frame=f); camd.dof.keyframe_insert('focus_distance', frame=f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
    for idb in (cam, camd):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT' if int(round(k.co.x)) in cuts else 'LINEAR'
    print('CAMERA hard reframes at', sorted(cuts))
    return cuts
CUTS = key_camera()
if CAR is not None: ride_with_car(cam, ((2583, 2690), (2880, 2897)))   # the passenger camera rides the car (the drive; the shove)
sc['cuts'] = sorted(CUTS)
# camera-mounted soft fill (keeps faces readable in every set; never visible, never in glossy)
cf_ = OBJ.new('CamFill', bpy.data.lights.new('CamFill', 'AREA')); sc.collection.objects.link(cf_); cf_.parent = cam
cf_.data.size = 0.5; cf_.location = (0.15, 0.25, 0.1); cf_.data.color = srgb('#FFF1E2'); cf_.visible_camera = False; cf_.visible_glossy = False
for f, e in ((1, 6.0), (1366, 6.0), (1367, 3.0), (1461, 3.0), (1462, 5.0), (2582, 5.0), (2583, 2.5), (2897, 2.5), (2898, 2.0)):
    cf_.data.energy = e; cf_.data.keyframe_insert('energy', frame=f)
consts(cf_.data)
# car interior: a soft warm dash glow + a cool fill so his face reads at the red light
dl_ = area('DashGlow', (CX + 1.17, -9.2, 0.95), (CX + 1.17, -9.86, 1.15), 25, 0.5, '#FFD9A8', C_C)
ifl = area('CarFill', (CX + 1.17 + 0.6, -9.3, 1.4), (CX + 1.17, -9.86, 1.15), 18, 0.5, '#BFD8FF', C_C)
# ---------------- render settings (final)
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = FEND
sc.cycles.samples = 64; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.04
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 12
sc.cycles.transmission_bounces = 6; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
r.use_persistent_data = True
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = 'START'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
r.filepath = '//render/FIC-002_####.png'
try: sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2
except Exception: pass
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT)
