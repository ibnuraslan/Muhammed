# exec'd from devices.py: the one camera. Per-shot key lists (frame, location, target, lens, f-stop), PCHIP inside a shot,
# a held key on the last frame of every shot (motion blur never mixes two set-ups), DOF focus on the target, then render
# settings and save.
camd = bpy.data.cameras.new('FilmCam'); cam = OB.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.03; camd.clip_end = 2000
camd.dof.use_dof = True
cam.rotation_mode = 'QUATERNION'
def FCS(f, up=1.66, fwd=0.10):
    return W(f, fwd, 0, up)
CK = {s: [] for s in SH}
def ck(s, f, loc, tgt, lens, fs=2.8):
    CK[s].append((f, V(loc), V(tgt), lens, fs))
FC1 = FCS(60)
# ---- S1 hook: blue-hour drone dive onto the house in the river of light, lands on his face (f75), whip up to the deck
ck(1, 1, (-3.0, -46.0, 52.0), (1.0, -3.0, 0.5), 22, 8)
ck(1, 25, (-1.5, -30.0, 30.0), (1.5, -3.0, 1.0), 22, 8)
ck(1, 50, (1.2, -12.0, 11.5), (1.9, -3.4, 1.8), 26, 6)
ck(1, 66, (2.4, -6.6, 3.4), FC1 + V((0, 0, -0.08)), 36, 4)
ck(1, 76, FC1 + V((0.30, -1.25, 0.02)), FC1, 50, 2.8)
ck(1, 104, FC1 + V((0.10, -0.98, 0.03)), FC1, 56, 2.8)
ck(1, 112, FC1 + V((0.05, -0.95, 0.05)), MUG_C(112) + V((0, 0, 0.05)), 46, 5.6)
ck(1, 121, FC1 + V((0.1, -0.75, -0.25)), MUG_C(121) + V((0, 0, 0.04)), 50, 8)
# ---- S2 the offer
FC2 = FCS(240)
ck(2, 122, (3.6, -9.8, 3.0), (2.0, -18.0, 1.2), 28, 8)
ck(2, 130, (3.3, -10.4, 1.3), (2.0, -6.0, 0.4), 28, 8)
ck(2, 160, (2.9, -8.2, 1.05), (2.0, -4.6, 0.8), 30, 8)
ck(2, 175, (2.75, -6.3, 1.2), (2.0, -4.45, 1.35), 32, 8)
ck(2, 176, (2.62, -4.78, 1.60), (2.0, -4.45, 1.385), 45, 8)          # macro: the hand slides the cheque
ck(2, 228, (2.52, -4.74, 1.57), (2.0, -4.40, 1.385), 50, 8)
ck(2, 232, (2.5, -4.72, 1.60), (2.0, -4.0, 1.75), 46, 8)                # whip up
ck(2, 240, (2.45, -4.35, 2.05), FC2, 45, 2.8)
ck(2, 261, (2.40, -4.25, 2.08), FC2, 50, 2.8)
ck(2, 262, (2.58, -2.92, 2.28), (1.94, -3.36, 1.76), 40, 8)            # OTS macro on the cheque in his hand + counter
ck(2, 342, (2.50, -2.98, 2.22), (1.94, -3.38, 1.76), 46, 8)
# ---- S3 refusal
FC3 = FCS(420)
ck(3, 343, (2.65, -5.45, 1.35), FC3, 32, 2.8)
ck(3, 394, (2.55, -5.2, 1.45), FC3, 36, 2.8)
ck(3, 395, (2.3, -4.15, 2.12), FC3, 48, 2.8)
ck(3, 429, (2.22, -4.05, 2.14), FC3, 54, 2.8)
ck(3, 430, (2.5, -5.3, 1.85), W(440, 0.3, 0.05, 1.5), 24, 4)
ck(3, 469, (2.35, -5.15, 1.80), W(460, 0.3, 0.05, 1.5), 26, 4)
ck(3, 470, (2.32, -4.30, 1.92), TC(490) + V((0, 0, 0.30)), 30, 4)
ck(3, 507, (2.25, -4.20, 1.88), TC(500) + V((0, 0, 0.28)), 32, 4)
ck(3, 510, (2.9, -6.3, 1.5), (2.0, -4.0, 1.5), 30, 5.6)
ck(3, 520, (2.9, -6.4, 1.4), (2.0, -4.6, 1.1), 30, 5.6)
# ---- S4 time-lapse (no actor): pieces -> loader -> house -> embankment -> roller -> ring closes
ck(4, 521, (2.9, -6.45, 1.3), (1.95, -5.0, 0.6), 30, 8)
ck(4, 545, (2.35, -5.95, 0.55), (2.0, -5.2, 0.02), 34, 8)
ck(4, 560, (4.5, -8.5, 2.2), (1.0, -5.5, 1.0), 26, 8)
ck(4, 600, (9.0, -9.8, 5.0), (0.0, -0.5, 2.0), 24, 8)
ck(4, 640, (12.5, -4.0, 9.5), (0.0, 0.0, 2.0), 24, 8)
ck(4, 689, (8.0, -13.0, 10.5), (0.0, -2.0, 2.0), 24, 8)
for f in range(690, 746, 11):
    xr = -40 + (f - 690) / 55.0 * 65.0
    ck(4, f, (-6.0 + (f - 690) * 0.04, -8.5, 9.5), (xr, -17.5, 6.6), 30, 8)
ck(4, 760, (2.0, -14.0, 16.0), (0.0, -2.0, 3.0), 24, 8)
ck(4, 788, (6.0, -30.0, 27.0), (0.0, 0.0, 2.0), 24, 8)
# ---- S5 finished road; outside by the lane; walks to the pipe
FC5 = FCS(860)
ck(5, 789, (-16.0, -21.6, 7.4), (0.0, -27.0, 5.0), 24, 8)
ck(5, 829, (-6.0, -21.8, 7.3), (2.0, -30.0, 3.5), 26, 8)
ck(5, 845, (3.1, -34.9, 1.0), FC5, 34, 2.8)
ck(5, 878, (2.9, -34.7, 1.05), FC5, 38, 2.8)
ck(5, 900, (2.5, -34.2, 1.45), W(900, 0.1, 0, 1.35), 30, 2.8)
ck(5, 936, (1.8, -33.6, 1.45), W(936, 0.1, 0, 1.3), 30, 2.8)
# ---- S6 the pipe
ck(6, 937, (1.2, -37.4, 1.55), (0.0, -33.4, 0.95), 30, 4)
ck(6, 964, (0.9, -35.9, 1.35), (0.0, -33.4, 0.95), 28, 4)
ck(6, 965, (0.62, -33.78, 1.38), RIM, 46, 8)                               # macro: palm on the pipe rim
ck(6, 1009, (0.58, -33.72, 1.34), RIM + V((0, 0.05, 0)), 50, 8)
def PF(f): return W(f, 0.25, 0, 1.25)                                     # crouched face height in the pipe
ck(6, 1010, V((0.15, -24.0, 1.20)), PF(1010), 22, 2.8)
ck(6, 1058, V((0.15, -22.7, 1.18)), PF(1058), 24, 2.8)
ck(6, 1060, V((0.12, -23.0, 1.18)), PF(1060), 34, 2.8)
ck(6, 1099, V((0.12, -22.2, 1.18)), PF(1099), 36, 2.8)
ck(6, 1101, V((0.3, -14.4, 1.30)), V((0.0, -9.0, 1.1)), 24, 4)           # behind his shoulder toward the exit + yard
ck(6, 1150, V((0.25, -11.6, 1.32)), V((0.0, -6.0, 1.2)), 24, 4)
ck(6, 1153, V((1.2, -8.8, 1.6)), FCS(1186), 30, 2.8)
ck(6, 1214, V((-1.3, -8.4, 1.7)), FCS(1214), 32, 2.8)
# ---- S7 porch post pat, proud, thumbs-up, pull back to the empty road above the roof
FC7 = FCS(1300)
ck(7, 1215, (0.45, -5.0, 1.62), POST, 44, 8)
ck(7, 1259, (0.35, -4.95, 1.60), POST, 48, 8)
ck(7, 1260, (0.95, -5.1, 2.12), FC7, 46, 2.8)
ck(7, 1314, (0.05, -5.15, 2.16), FC7, 50, 2.8)
ck(7, 1315, (1.2, -7.4, 2.4), (0.3, -3.5, 2.4), 28, 4)
ck(7, 1370, (1.8, -9.4, 3.0), (0.3, -2.0, 4.6), 26, 4)
# ---- S8 traffic starts (north deck queue + barrier), rack down to his face
FC8 = FCS(1450)
ck(8, 1371, (1.8, -9.4, 3.0), (0.5, -2.0, 4.6), 26, 8)
ck(8, 1376, (1.8, -9.4, 3.0), (1.0, 10.0, 7.6), 26, 8)
ck(8, 1379, (-4.0, 6.5, 8.6), (22.0, 15.0, 6.6), 30, 8)
ck(8, 1430, (-2.0, 6.8, 8.4), (16.0, 14.5, 6.6), 32, 8)
ck(8, 1437, (-2.0, 6.8, 8.4), (8.0, 9.0, 5.0), 30, 8)
ck(8, 1440, (0.75, -5.25, 2.10), FC8, 46, 2.8)
ck(8, 1484, (0.55, -5.1, 2.12), FC8, 52, 2.8)
# ---- S9 wheels on the deck -> his face on the terrace edge -> 120 deg orbit as day turns to blue hour
def FS9(f): return W(f, 0.14, 0, 1.66 - 0.30 - 0.5 + 0.02)
ck(9, 1485, (6.5, -10.6, 7.25), (10.0, -15.0, 6.6), 30, 8)
ck(9, 1518, (4.5, -10.6, 7.2), (8.0, -15.5, 6.6), 30, 8)
ck(9, 1522, (5.8, -6.1, 1.35), FS9(1530), 42, 2.8)
ck(9, 1578, (5.5, -6.0, 1.36), FS9(1570), 46, 2.8)
ck(9, 1600, (6.3, -5.6, 1.40), FS9(1600), 40, 2.8)
ck(9, 1625, (5.8, -5.85, 1.32), FS9(1620), 46, 2.8)
ck(9, 1646, (5.35, -5.75, 1.28), FS9(1640), 52, 2.8)
# ---- S10 kitchen at night
FK = lambda f: W(f, 0.12, 0, 1.66 - 0.38)
ck(10, 1647, K + V((-1.6, -1.4, 1.75)), K + V((0.0, 0.8, 1.2)), 24, 4)
ck(10, 1672, K + V((-1.1, -0.9, 1.6)), K + V((0.0, 0.85, 1.25)), 28, 4)
ck(10, 1689, K + V((-0.8, -0.6, 1.5)), FK(1689), 32, 4)
ck(10, 1690, K + V((0.30, -0.35, 1.36)), FK(1700), 40, 2.8)
ck(10, 1735, K + V((0.12, -0.28, 1.34)), FK(1735), 44, 2.8)
ck(10, 1736, K + V((1.65, -0.05, 1.50)), RACKW + V((0, 0, 0.1)), 46, 8)
ck(10, 1789, K + V((1.70, 0.02, 1.47)), RACKW + V((0, 0, 0.1)), 50, 8)
ck(10, 1790, K + V((0.9, 1.05, 1.62)), PIV0, 36, 5.6)
ck(10, 1812, K + V((0.95, 1.05, 1.45)), PIV0 + V((0, -0.06, -0.15)), 36, 5.6)
ck(10, 1830, K + V((1.0, 1.0, 0.75)), V((PIV0.x, K.y + 1.85, K.z + 0.1)), 32, 5.6)
ck(10, 1843, K + V((1.0, 1.05, 0.55)), V((PIV0.x, K.y + 1.85, K.z + 0.02)), 34, 5.6)
ck(10, 1847, K + V((0.7, 0.2, 1.30)), FK(1860), 40, 2.8)
ck(10, 1889, K + V((0.55, -0.15, 1.33)), FK(1889), 44, 2.8)
# ---- S11 picks up the frame, the photo, hands on head
FCR = lambda f: W(f, 0.30, 0, 1.66 - 0.55)
ck(11, 1890, K + V((0.4, 0.6, 1.3)), W(1900, 0.4, 0, 0.5), 28, 4)
ck(11, 1939, K + V((0.6, 0.45, 1.2)), W(1930, 0.4, 0, 0.6), 30, 4)
ck(11, 1940, W(1950, -0.38, 0.62, 1.62), FR_HELD(1950) + V((0, 0, 0.1)), 40, 8)   # over his shoulder onto the photo
ck(11, 1989, W(1980, -0.35, 0.60, 1.60), FR_HELD(1980) + V((0, 0, 0.12)), 44, 8)
ck(11, 1990, W(2000, 1.15, 0.25, 1.62), FCS(2000), 40, 2.8)
ck(11, 2069, W(2060, 1.0, -0.10, 1.64), FCS(2060), 46, 2.8)
# ---- S12 photo into the box; out of the pipe carrying the box
ck(12, 2070, BOX_T + V((0.45, -0.55, 0.75)), BOX_T + V((0, 0, 0.32)), 40, 8)
ck(12, 2097, BOX_T + V((0.38, -0.48, 0.66)), BOX_T + V((0, 0, 0.28)), 44, 8)
ck(12, 2099, (2.6, -38.2, 1.45), (0.0, -34.0, 1.1), 28, 4)
ck(12, 2162, (0.8, -38.8, 1.5), (-1.6, -35.6, 1.1), 30, 4)
# ---- S13 in the car: hand on the box, glance back at the house, crane over the roof to the traffic ring
def CARW(f, l): sc.frame_set(f); return CAR.matrix_world @ V(l)
FCC = lambda f: WC(f, 0.12, 0.0, 0.50 + 0.74)
ck(13, 2163, CARW(2163, (0.75, -1.25, 1.78)), BOX_SEAT(2163) + V((0, 0, 0.25)), 34, 8)
ck(13, 2199, CARW(2199, (0.85, -1.20, 1.75)), BOX_SEAT(2199) + V((0, 0, 0.25)), 38, 8)
ck(13, 2200, CARW(2200, (1.4, 1.6, 1.22)), FCC(2220), 40, 2.8)
ck(13, 2259, CARW(2259, (0.9, 1.7, 1.22)), FCC(2250), 44, 2.8)
ck(13, 2262, CARW(2262, (0.2, 1.4, 2.4)), CARW(2262, (2.0, 12.0, 5.4)), 28, 8)
ck(13, 2300, CARW(2300, (-1.5, 0.5, 9.0)), V((0.0, -15.0, 5.5)), 24, 8)
ck(13, 2330, CARW(2330, (-2.0, -1.0, 12.0)), V((0.0, -8.0, 3.0)), 24, 8)
ck(13, 2334, CARW(2334, (0.6, 1.55, 1.35)), FCC(2340), 40, 2.8)
ck(13, 2366, CARW(2366, (0.3, 1.5, 1.33)), FCC(2366), 44, 2.8)
# ---- S14 driving: tracking at the open driver window, ghost cheque, pull back + rise to the frame-1 geometry by day
for f in range(2367, 2441, 2):      # keyed every 2 frames: the camera rides with the car (no relative drift = no face blur)
    ck(14, f, CARW(f, (0.15, 1.45, 1.36)), FCC(f), 42, 2.8)
for f in range(2441, 2490, 2):
    ck(14, f, CARW(f, (-0.15, 1.95, 1.50)), CARW(f, (0.45, 0.62, 1.30)), 32, 4)
ck(14, 2492, CARW(2492, (0.6, 2.2, 1.7)), FCC(2492), 32, 2.8)
ck(14, 2515, CARW(2515, (2.2, 2.4, 1.7)), CARW(2515, (0.2, 0.36, 1.25)), 30, 4)
ck(14, FEND, CARW(FEND, (4.2, 3.2, 2.6)), CARW(FEND, (0.0, 0.3, 1.5)), 26, 5.6)

def key_camera():
    """Per shot, PCHIP through all keys. Keys closer than 5 frames mark a hard reframe: the frames between them hold the
    earlier key (CONSTANT), so the camera never travels through geometry between two set-ups and motion blur never mixes
    them. The last frame of every shot is held too."""
    prev = None; cuts = set()
    for s, (a, b) in SH.items():
        ks = sorted(CK[s], key=lambda k: k[0])
        if not ks: continue
        fr = [k[0] for k in ks]
        if len(fr) == 1: fr, ks = [a, b], [ks[0], ks[0]]
        ch = [pchip(fr, [k[1][i] for k in ks]) for i in range(3)]
        ct = [pchip(fr, [k[2][i] for k in ks]) for i in range(3)]
        cl = pchip(fr, [k[3] for k in ks]); cf = pchip(fr, [k[4] for k in ks])
        hold = {}
        for i in range(len(fr) - 1):
            if 1 <= fr[i + 1] - fr[i] <= 4:
                for f in range(fr[i] + 1, fr[i + 1]): hold[f] = fr[i]
                cuts.add(fr[i + 1] - 1)
        for f in range(a, b + 1):
            g = hold.get(f, f)
            loc = V([c(g) for c in ch]); tgt = V([c(g) for c in ct])
            q = (tgt - loc).to_track_quat('-Z', 'Y')        # quaternion keys: no Euler flips inside motion blur
            if prev is not None and q.dot(prev) < 0: q.negate()
            prev = q
            cam.location = loc; cam.rotation_quaternion = q; camd.lens = cl(g)
            camd.dof.focus_distance = max(0.1, (tgt - loc).length); camd.dof.aperture_fstop = max(1.8, cf(g))
            cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
            camd.keyframe_insert('lens', frame=f); camd.dof.keyframe_insert('focus_distance', frame=f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
        cuts.add(b)
    for idb in (cam, camd):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT' if int(round(k.co.x)) in cuts else 'LINEAR'
    return cuts
CUTS = key_camera()
# props that jump between sets (box, photo): hold on the frame before a jump so motion blur never smears them away
for o_ in (BOXP, PHOTO_PIV):
    locs = {}
    for fc in iter_fcurves(o_.animation_data.action):
        if fc.data_path == 'location':
            for k in fc.keyframe_points: locs.setdefault(int(round(k.co.x)), [0, 0, 0])[fc.array_index] = k.co.y
    fr_ = sorted(locs); jump = {fr_[i] for i in range(len(fr_) - 1) if (V(locs[fr_[i + 1]]) - V(locs[fr_[i]])).length > 1.0}
    for fc in iter_fcurves(o_.animation_data.action):
        for k in fc.keyframe_points:
            if int(round(k.co.x)) in jump: k.interpolation = 'CONSTANT'
sc['cuts'] = sorted(CUTS)
# face key light that travels with him (warm soft key, front-left, above) + a cool rim; keeps faces modelled day and night
key_l = OB.new('FaceKey', bpy.data.lights.new('FaceKey', 'AREA')); C_CH.objects.link(key_l); key_l.data.size = 0.9
key_l.data.color = srgb('#FFE6CC'); key_l.parent = GROOT; key_l.location = (1.3, 0.9, 2.3)
key_l.rotation_euler = (V((0.1, 0, 1.55)) - V((1.3, 0.9, 2.3))).to_track_quat('-Z', 'Y').to_euler()
drive(key_l.data, 'energy', '40 + 0*night')
rim_l = OB.new('FaceRim', bpy.data.lights.new('FaceRim', 'AREA')); C_CH.objects.link(rim_l); rim_l.data.size = 0.6
rim_l.data.color = srgb('#BFE4FF'); rim_l.parent = GROOT; rim_l.location = (-1.2, -0.9, 2.1)
rim_l.rotation_euler = (V((0.0, 0, 1.55)) - V((-1.2, -0.9, 2.1))).to_track_quat('-Z', 'Y').to_euler()
drive(rim_l.data, 'energy', '28 + 22*night')
for l_ in (key_l, rim_l):
    l_.data.cycles.max_bounces = 2 if hasattr(l_.data, 'cycles') else 0
# kitchen lights: warm bulb, cool window
kb = OB.new('KitchenBulb', bpy.data.lights.new('KitchenBulb', 'POINT')); C_FX.objects.link(kb); kb.location = K + V((0, 0.15, 1.95))
kb.data.energy = 70; kb.data.color = srgb('#FFC98A'); kb.data.shadow_soft_size = 0.06
kw = OB.new('KitchenWindow', bpy.data.lights.new('KitchenWindow', 'AREA')); C_FX.objects.link(kw); kw.location = K + V((0, 2.6, 1.6))
kw.data.size = 1.2; kw.data.energy = 60; kw.data.color = srgb('#8FB8FF'); kw.rotation_euler = (math.radians(90), 0, math.radians(180))
kf = OB.new('KitchenFill', bpy.data.lights.new('KitchenFill', 'AREA')); C_FX.objects.link(kf); kf.location = K + V((0.5, -1.8, 2.3))
kf.data.size = 1.5; kf.data.energy = 25; kf.data.color = srgb('#FFE0C0'); kf.rotation_euler = (V((0, 0.5, 1.0)) - V((0.5, -1.8, 2.3))).to_track_quat('-Z', 'Y').to_euler()
# tunnel: warm strip lights already in the set; add a soft fill at the exit
# ---------------- render settings (final) + motion blur
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = FEND
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 12
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = 'START'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
r.filepath = '//render/HighwayHouse_####.png'
vl.layer_collection.children['LIB'].exclude = True
# VO in the sequencer for sync reference
if not sc.sequence_editor: sc.sequence_editor_create()
vo_path = os.path.join(AS, 'C32_VO.mp3')
if os.path.exists(vo_path):
    try: sc.sequence_editor.strips.new_sound('VO', vo_path, 1, 1)
    except Exception:
        sc.sequence_editor.sequences.new_sound('VO', vo_path, 1, 1)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT)
