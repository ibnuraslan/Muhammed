# exec'd from film_fx.py: the one camera (per-shot PCHIP keys; keys < 5 frames apart = a hard reframe held on the earlier key,
# so the camera never travels through geometry and motion blur never mixes two places), DOF, face lights, render settings, save.
camd = bpy.data.cameras.new('FilmCam'); cam = OB.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.03; camd.clip_end = 6000
camd.dof.use_dof = True
cam.rotation_mode = 'QUATERNION'
CK = {s: [] for s in SH}
def ck(s, f, loc, tgt, lens, fs=4.0):
    CK[s].append((f, V(loc), V(tgt), lens, fs))
def FACE(f, up=1.64): return Wl(f, 0.10, 0, up)
def obw(name, f, local=(0, 0, 0)):
    sc.frame_set(f); vl.update(); return OB[name].matrix_world @ V(local)
POOLC = V((2.9, TR_Y, TR_Z))
# ---- S1 the pour (1-329)
ck(1, 1, (-0.35, -2.45, 1.5), (0.15, 0.6, 1.55), 18, 5.6)
ck(1, 40, (-0.05, -2.3, 1.65), (0.35, 0.6, 1.7), 19, 5.6)
ck(1, 75, (-0.45, -1.85, 1.70), (-0.05, 0.6, 1.75), 22, 5.6)     # hook rule: push in on MAIN + the pour for the first 2 s
ck(1, 110, (0.0, -2.6, 2.2), (0.35, 1.1, 2.3), 19, 6.3)        # rise to the ladle, MAIN still in frame (left)
ck(1, 150, (1.4, -8.6, 3.2), (0.6, 1.4, 2.4), 20, 8)
ck(1, 185, (2.0, -6.8, 2.9), (1.1, 1.0, 1.4), 22, 8)
ck(1, 240, (3.2, -2.6, 2.4), (2.9, 1.0, 0.65), 24, 8)
ck(1, 270, (3.3, -0.45, 1.95), (3.1, TR_Y, TR_Z), 28, 9)
ck(1, 329, (5.0, -0.6, 1.7), (6.2, TR_Y, 0.75), 28, 9)
# ---- S2 draw the wire (330-551)
ck(2, 330, (5.9, -2.2, 1.55), (6.9, 0.6, 1.1), 26, 6.3)
ck(2, 370, (5.3, -1.45, 1.85), (7.6, 0.9, 0.95), 24, 6.3)    # v202: over MAIN's shoulder - he follows the glowing tip die -> capstan (subject in frame)
ck(2, 395, (5.35, -1.45, 1.85), (7.9, 0.6, 1.15), 22, 8)   # MAIN stays framed left while the tip runs to the capstan
ck(2, 446, (5.45, -1.50, 1.85), (8.5, 0.6, 1.20), 22, 8)
ck(2, 449, CALCAM + V((0.02, 0.02, 0.01)), (CALX, TR_Y, 0.925), 50, 11)   # 3 f after the last 3/4 key = held reframe (never travels through the rail)
ck(2, 520, CALCAM + V((-0.03, 0.04, 0.02)), (CALX, TR_Y, 0.925), 52, 11)
ck(2, 551, CALCAM + V((0.06, 0.08, 0.12)), (CALX - 0.02, TR_Y, 0.93), 46, 11)
# ---- S3 to orbit (552-797)
ck(3, 552, (8.6, -1.2, 2.3), FACE(556), 30, 5.6)
ck(3, 590, (8.9, 0.1, 6.2), FACE(590, 1.4), 24, 6.3)
ck(3, 615, (10.65, -0.3, 9.6), (9.0, TR_Y, 12.2), 22, 8)   # v202: rising up at the skylight edge (never a bare-sky frame)     # climbs through the skylight 1 m clear of the pulley and truss
ck(3, 640, (15.0, -7.0, 34.0), (9.3, TR_Y, 10.5), 24, 8)   # v202: above the roof looking back down the wire (roof + skylight in frame, no empty sky)
ck(3, 641, E + V((-4, -150, 22)), E + V((0, -40, 0)), 32, 8)      # v202: the space shot opens at orbit distance (no cloud-layer 'sky' frames)
ck(3, 665, E + V((-14, -175, 26)), E + V((0, -30, 0)), 33, 8)
ck(3, 700, E + V((-40, -250, 40)), E, 35, 8)
ck(3, 797, E + V((55, -248, 30)), E, 35, 8)
# ---- S4 one giant line, cut (798-1085)
ck(4, 798, E + V((62, -247, 29)), E + V((4, 0, 0)), 35, 8)
ck(4, 815, E + V((330, -100, 25)), E + V((0, -70, 0)), 35, 8)    # v202: dolly toward Earth along the line - Earth large ahead, the line rushing at the lens
ck(4, 870, E + V((290, -100, 20)), E + V((0, -70, 0)), 35, 8)
ck(4, 940, E + V((240, -98, 16)), E + V((10, -75, 0)), 35, 8)
ck(4, 980, E + V((125, -470, 55)), E + V((120, -60, 0)), 30, 8)    # the whole cut line, Earth still in frame left
ck(4, 1085, E + V((128, -475, 55)), E + V((122, -60, 0)), 30, 8)
# ---- S5 a piece for everyone (1086-1289): sparks fall; dive into the clouds; the stadium; the spool lands
ck(5, 1086, E + V((128, -475, 55)), E + V((122, -60, 0)), 30, 8)
ck(5, 1120, E + V((90, -260, 40)), E + V((25, -60, 6)), 32, 8)
ck(5, 1150, E + V((48, -150, 20)), E + V((28, -78, 9)), 32, 8)    # v202: the dive stops above the cloud layer
ck(5, 1170, E + V((42, -128, 16)), E + V((28, -79, 8)), 32, 8)
def SPL(f): return obw('SpoolRoot', f)
ck(5, 1171, SPL(1171) + V((-12, -34, 30)), SPL(1171), 30, 8)
ck(5, 1200, SPL(1200) + V((-8, -22, 14)), SPL(1200), 30, 8)
ck(5, 1240, SPL(1240) + V((-3, -8.5, 3)), SPL(1240) + V((0, 0, -2.5)), 30, 8)
ck(5, 1268, SPW + V((0.9, -3.4, 0.95)), SPW + V((-0.3, -0.35, 0.35)), 28, 5.6)
ck(5, 1289, SPW + V((0.85, -3.0, 0.75)), SPW + V((-0.3, -0.35, 0.38)), 30, 5.6)
# ---- S6 360 m + logo (1290-1559)
MID6 = SPW + V((-0.25, -0.30, 0.38))
ck(6, 1300, SPW + V((1.0, -2.7, 0.7)), MID6, 30, 5.6)
ck(6, 1340, SPW + V((0.75, -2.3, 0.6)), MID6, 32, 5.6)
ck(6, 1365, SPW + V((0.45, -2.25, 0.5)), SPW + V((-0.2, -0.2, 0.3)), 32, 6.3)
ck(6, 1430, SPW + V((0.05, -2.3, 0.55)), SPW + V((-0.22, -0.2, 0.32)), 32, 6.3)
ck(6, 1480, SPW + V((-0.15, -2.4, 0.65)), MID6, 33, 6.3)
ck(6, 1520, SPW + V((0.4, -2.7, 0.95)), SPW + V((-0.4, -0.3, 0.45)), 30, 5.6)
ck(6, 1559, SPW + V((0.9, -5.6, 1.9)), SPW + V((-0.4, -0.3, 0.9)), 24, 6.3)
# ---- S7 every person, the lap (1560-2069)
ck(7, 1560, SPW + V((1.1, -6.0, 2.1)), FACE(1560, 1.35), 22, 6.3)
def hdir(a, b):
    d = V((b.x - a.x, b.y - a.y, 0)); return d.normalized()
D3 = hdir(M3, T); P3 = V((-D3.y, D3.x, 0))
ck(7, 1585, M3 - D3 * 2.6 - P3 * 1.6 + V((0, 0, 2.3)), M3 + D3 * 6 + V((0, 0, 1.5)), 22, 8)    # v203: over MAIN's shoulder, arms out to the stands
ck(7, 1612, M3 - D3 * 4.2 - P3 * 1.0 + V((0, 0, 5.2)), M3 + D3 * 16 + V((0, 0, 0.5)), 22, 8)   # crane up, MAIN still in the lower frame
ck(7, 1640, T + V((-160, -260, 170)), T + V((0, 20, 0)), 24, 8)
ck(7, 1688, T + V((-420, -520, 430)), T + V((-60, 0, 0)), 24, 8)
ck(7, 1694, T + V((-400, -500, 410)), T + V((-60, 0, 0)), 24, 8)
ck(7, 1703, CORNER + V((30, 26, 60)), M_FLAG + V((0, 0, 1)), 24, 8)
ck(7, 1712, M_FLAG + V((3.4, 3.0, 2.8)), M_FLAG + V((0.2, 0.2, 1.2)), 24, 5.6)
ck(7, 1745, M_FLAG + V((2.4, 0.9, 1.7)), (FACE(1745) + RINGW) / 2, 28, 5.6)
ck(7, 1770, RINGW + V((1.25, 1.35, 0.55)), (RINGW + FACE(1770)) / 2, 30, 6.3)
ck(7, 1798, RINGW + V((1.05, 1.15, 0.45)), RINGW + V((-0.2, -0.2, 0.25)), 34, 6.3)
DF = hdir(M_FLAG, T)
ck(7, 1812, M_FLAG - DF * 3.0 + V((0, 0, 2.8)), M_FLAG + DF * 9 + V((0, 0, 0.6)), 22, 8)   # v203: whip lands behind MAIN at the flag, the pitch beyond
ck(7, 1840, T + V((-75, -6, 165)), T + V((0, 0, 0)), 24, 8)
ck(7, 1985, T + V((-62, 4, 150)), T + V((-4, 0, 0)), 24, 8)
ck(7, 2010, CART_P + V((5.0, -6.0, 4.6)), CART_P + V((-0.2, 0.25, 1.2)), 26, 5.6)
ck(7, 2048, CART_P + V((3.6, -4.4, 2.6)), CART_P + V((-0.2, 0.25, 1.25)), 30, 5.6)
ck(7, 2052, CART_P + V((3.0, -4.0, 2.2)), CART_P + V((-0.6, 0.1, 0.9)), 30, 5.6)
ck(7, 2058, CUTW + V((0.35, 1.85, 1.0)), CUTW + V((-0.3, 0, 0.3)), 28, 6.3)
ck(7, 2069, CUTW + V((0.3, 1.8, 0.98)), CUTW + V((-0.3, 0, 0.3)), 28, 6.3)
# ---- S8 snip 1 cm, everyone's pieces connect (2070-2429)
TRAYW = obw('RulerTray', 2150)
ck(8, 2070, CUTW + V((0.25, 1.75, 0.95)), (CUTW + FACE(2070)) / 2, 28, 6.3)
ck(8, 2108, CUTW + V((-0.12, 1.05, 0.62)), CUTW + V((-0.26, 0, 0.13)), 36, 8)
ck(8, 2128, TRAYW + V((-0.08, 0.50, 0.34)), TRAYW + V((0, 0, 0.01)), 40, 16)   # deeper focus: the whole tray + piece sharp   # v202: arrive early and hold (no blurred travel)
ck(8, 2140, TRAYW + V((-0.08, 0.50, 0.34)), TRAYW + V((0, 0, 0.01)), 40, 16)
ck(8, 2172, TRAYW + V((-0.06, 0.46, 0.31)), TRAYW + V((0, 0, 0.01)), 42, 16)
ck(8, 2190, CUTW + V((0.6, 1.9, 1.4)), FACE(2190, 1.55), 26, 6.3)
D8 = hdir(M8, T); P8 = V((-D8.y, D8.x, 0))
ck(8, 2212, M8 - D8 * 1.4 - P8 * 1.5 + V((0, 0, 1.1)), M8 + V((0, 0, 1.75)), 24, 8)   # v203: stays on MAIN as he looks up
ck(8, 2235, M8 - D8 * 1.9 - P8 * 0.7 + V((0, 0, 0.55)), M8 + D8 * 8 + V((0, 0, 5.0)), 22, 8)   # v203: low behind MAIN, his pointing arm up to the stands
ck(8, 2262, M8 - D8 * 2.8 - P8 * 1.0 + V((0, 0, 1.4)), M8 + D8 * 10 + V((0, 0, 9.0)), 22, 8)
ck(8, 2300, T + V((-120, -170, 95)), T + V((0, 0, 120)), 24, 8)
ck(8, 2380, T + V((-70, -130, 270)), T + V((0, 0, 120)), 24, 8)   # v202: the chain rises toward us over the town (ground in frame)
ck(8, 2429, T + V((-25, -70, 430)), T + V((0, 0, 200)), 24, 8)
# ---- S9 80,000 km, x2 (2430-2789): a different face (South Atlantic), from below the equator
for o in CR: o.rotation_euler = (0, 0, math.radians(-90))
ck(9, 2430, E + V((-60, -150, -70)), E + V((0, -20, -10)), 32, 8)
ck(9, 2480, E + V((-170, -175, -95)), E, 35, 8)        # a real orbit: ~95 deg arc while the chain laps the equator twice
ck(9, 2580, E + V((-60, -245, -60)), E, 33, 8)
ck(9, 2680, E + V((80, -235, -25)), E, 32, 8)
ck(9, 2789, E + V((175, -150, 5)), E, 31, 8)
# ---- S10 almost all left, loop end (2790-end)
ck(10, 2790, E + V((112, -212, -53)), E + V((10, -20, 0)), 34, 8)
ck(10, 2800, E + V((40, -128, -10)), E + V((12, -80, -2)), 32, 8)   # v202: stops above the cloud layer
ck(10, 2801, SPW + V((1.3, -4.4, 2.5)), M3 + V((0.25, 0.15, 1.2)), 30, 6.3)
ck(10, 2808, SPW + V((1.32, -4.5, 2.55)), M3 + V((0.25, 0.15, 1.2)), 30, 6.3)   # cushion: no PCHIP carry-over from the space jump   # v203: lands close on MAIN + the spool (no empty-corner frames)
ck(10, 2840, SPW + V((1.6, -5.8, 3.4)), FACE(2840, 1.5), 26, 5.6)
ck(10, 2900, SPW + V((0.8, -2.6, 0.7)), MID6, 32, 5.6)
ck(10, 2960, SPW + V((0.3, -1.8, 0.45)), SPW + V((-0.2, 0, 0.15)), 38, 6.3)
ck(10, 3010, SPW + V((0.45, -2.0, 0.62)), SPW + V((-0.28, -0.30, 0.42)), 34, 5.6)   # v202 ending: MAIN's reaction + the logo flange in one frame
ck(10, FEND, SPW + V((0.38, -1.75, 0.60)), SPW + V((-0.30, -0.30, 0.45)), 36, 5.6)

def key_camera():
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
            q = (tgt - loc).to_track_quat('-Z', 'Y')
            if prev is not None and q.dot(prev) < 0: q.negate()
            prev = q
            cam.location = loc; cam.rotation_quaternion = q; camd.lens = cl(g)
            camd.dof.focus_distance = max(0.1, (tgt - loc).length); camd.dof.aperture_fstop = max(2.8, cf(g))
            cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
            camd.keyframe_insert('lens', frame=f); camd.dof.keyframe_insert('focus_distance', frame=f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
        cuts.add(b)
    for idb in (cam, camd):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT' if int(round(k.co.x)) in cuts else 'LINEAR'
    return cuts
CUTS = key_camera()
# v203: two 0.5 s reaction cuts back to MAIN inside the long aerials (director: MAIN at least every 2 s). Only the camera keys
# inside each window are overwritten; held edges (CONSTANT) so motion blur never mixes the aerial and the close shot. Window
# edges are chosen so that after retime_to_vo the jumps land at a film-frame fraction >= 0.5 (shutter 0.5, START): no
# rendered frame's shutter straddles a jump.
def head_w(f):
    sc.frame_set(f); vl.update(); return RIGO.matrix_world @ RIGO.pose.bones['mixamorig:Head'].head
def react_cut(a, b, pose):
    for f in range(a, b + 1):
        loc, tgt, lens, fs = pose(f, (f - a) / max(1, b - a))
        cam.location = loc; cam.rotation_quaternion = (tgt - loc).to_track_quat('-Z', 'Y'); camd.lens = lens
        camd.dof.focus_distance = (tgt - loc).length; camd.dof.aperture_fstop = fs
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
        camd.keyframe_insert('lens', frame=f); camd.dof.keyframe_insert('focus_distance', frame=f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
    CUTS.update((a - 1, b))
    for idb in (cam, camd):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points:
                fi = int(round(k.co.x))
                if fi in (a - 1, b): k.interpolation = 'CONSTANT'
                elif a <= fi < b: k.interpolation = 'LINEAR'
    qf = [fc for fc in iter_fcurves(cam.animation_data.action) if fc.data_path == 'rotation_quaternion']
    def q_at(f): return Quaternion([qf[i].evaluate(f) for i in range(4)])
    p = q_at(a - 1)
    for f in range(a, b + 2):
        q = q_at(f)
        if q.dot(p) < 0:
            for i in range(4):
                for k in qf[i].keyframe_points:
                    if int(round(k.co.x)) == f: k.co.y = -k.co.y
            q = -q
        p = q
# cut 1 (film 26.5-27.0 s): riding on the cart's nose, head-and-shoulders on MAIN during the fast lap (MAIN sharp, stands streak)
CART_OB = OB['Cart']
def cart_m(f):
    sc.frame_set(f); vl.update(); return CART_OB.matrix_world.copy()
HL1 = cart_m(1874).inverted() @ head_w(1874)
def pose1(f, u):
    Cm = cart_m(f); return Cm @ V((-1.75 + 0.15 * u, HL1.y - 0.30, HL1.z + 0.04)), Cm @ (HL1 + V((0, 0, -0.04))), 65, 5.6
react_cut(1874, 1915, pose1)
# cut 2 (film 33.0-33.5 s): low on his right-front as he points up at the chain (the cart stands in front of him)
H2 = head_w(2345)
def pose2(f, u):
    return H2 + V((1.15 - 0.08 * u, -1.35 + 0.12 * u, -0.62)), H2 + V((0, 0, 0.16)), 24, 5.6
react_cut(2345, 2376, pose2)
# ================================================================== v203: MAIN floats in the left foreground in both space sequences
# (camera-locked: the root, the hand targets and the focus are keyed every frame from the keyed camera; director: a character
# on screen at least every 2 s). Camera space: -Z forward, +Y up.
def cam_world(f):
    vals = {}
    for fc in iter_fcurves(cam.animation_data.action):
        vals[(fc.data_path, fc.array_index)] = fc.evaluate(f)
    loc = V([vals[('location', i)] for i in range(3)]); q = Quaternion([vals[('rotation_quaternion', i)] for i in range(4)]).normalized()
    return loc, q.to_matrix()
SP_OFF = V((-0.42, -1.95, -2.8))          # GROOT (feet) in camera space: chest-up in the lower-left of the frame
SP_FRONT = V((0.88, 0.0, 0.47)).normalized()   # he faces across the frame toward Earth, 3/4 to the lens
def sp_local(f):
    return SP_OFF + V((0.05 * math.sin(f / 53.0), 0.05 * math.sin(f / 37.0), 0.04 * math.sin(f / 71.0)))
upc = V((0, 1, 0)); Xc = SP_FRONT; Yc = upc.cross(Xc).normalized(); Zc = Xc.cross(Yc)
G_CAM = Matrix((Xc, Yc, Zc)).transposed()
SPACE_R = [(J_SPACE1, J_STAD1 - 1), (J_SPACE2, J_STAD2 - 1)]
GW = {}
for a, b in SPACE_R:
    prev_e = None
    for f in range(a, b + 1):
        cl_, cm_ = cam_world(f); R = cm_ @ G_CAM
        loc = cl_ + cm_ @ sp_local(f)
        e = R.to_euler('XYZ', prev_e) if prev_e else R.to_euler('XYZ'); prev_e = e
        GROOT.location = loc; GROOT.rotation_euler = e
        GROOT.keyframe_insert('location', frame=f); GROOT.keyframe_insert('rotation_euler', frame=f)
        GW[f] = (loc.copy(), R.copy())
        camd.dof.focus_distance = (cm_ @ (sp_local(f) + V((0, 1.45, 0)))).length; camd.dof.aperture_fstop = 16.0   # MAIN and Earth both sharp
        camd.dof.keyframe_insert('focus_distance', frame=f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
spf = {f for a, b in SPACE_R for f in range(a, b)}
for idb in (GROOT, camd):
    for fc in iter_fcurves(idb.animation_data.action):
        if idb is GROOT and 'influence' in fc.data_path: continue
        if idb is camd and 'dof' not in fc.data_path: continue
        for k in fc.keyframe_points:
            fi = int(round(k.co.x))
            if fi in CUTS and fi in spf: k.interpolation = 'CONSTANT'
            elif fi in spf: k.interpolation = 'LINEAR'
            elif fi in (J_STAD1 - 1, J_STAD2 - 1): k.interpolation = 'CONSTANT'
# hands: local (x forward, y his left, z up) gestures -> world targets every frame while active
def sp_gesture(side, a, b, palm_c, fingers, palm, pole_l, preset):
    for f in range(a, b + 1):
        loc, R = GW[f]
        Mh = R @ handM(side, V(fingers), V(palm))
        w = 0.0 if f in (a, b) else (min(1.0, (f - a) / 10.0, (b - f) / 10.0))
        key_ik(IKT, side, f, wrist_for(loc + R @ V(palm_c), Mh, side), eul(Mh), loc + R @ V(pole_l), w)
    grip(RIGO, a, side, 'relaxed'); grip(RIGO, a + 8, side, preset); grip(RIGO, b - 8, side, preset); grip(RIGO, b, side, 'relaxed')
    for o in IKT[side][:2]:
        for fc in iter_fcurves(o.animation_data.action):
            for k in fc.keyframe_points:
                if a <= k.co.x < b: k.interpolation = 'LINEAR'
                elif int(round(k.co.x)) == b: k.interpolation = 'CONSTANT'
sp_gesture('R', 830, 935, (0.42, -0.24, 1.40), (1, -0.15, 0.30), (0, 0, -1), (0.1, -1.0, 1.2), 'point')    # points at the one giant line
sp_gesture('L', 1005, 1060, (0.30, 0.30, 1.30), (0.3, 0.3, 1), (1, 0, 0), (0.1, 1.0, 1.2), 'flat')        # an open "whoa" palm
sp_gesture('R', 2495, 2610, (0.42, -0.24, 1.42), (1, -0.15, 0.35), (0, 0, -1), (0.1, -1.0, 1.2), 'point')  # traces the chain around Earth
sp_gesture('L', 2680, 2740, (0.30, 0.30, 1.30), (0.3, 0.3, 1), (1, 0, 0), (0.1, 1.0, 1.2), 'flat')
sc['cuts'] = sorted(CUTS)
# small soft fill over the bench cutter (it sits in the spool's shadow)
cfl = OB.new('CutterFill', bpy.data.lights.new('CutterFill', 'AREA')); C_FX.objects.link(cfl); cfl.data.size = 0.5; cfl.data.energy = 40
cfl.data.color = srgb('#FFF2E0'); cfl.parent = CUT; cfl.location = (0.1, -0.35, 0.6)
cfl.rotation_euler = (V((0, 0, 0.05)) - V((0.1, -0.35, 0.6))).to_track_quat('-Z', 'Y').to_euler()
# face key + rim that travel with MAIN (keep faces modelled; skin V target 0.55-0.70)
key_l = OB.new('FaceKey', bpy.data.lights.new('FaceKey', 'AREA')); C_CH.objects.link(key_l); key_l.data.size = 0.9
key_l.data.color = srgb('#FFE6CC'); key_l.parent = GROOT; key_l.location = (1.3, -0.9, 2.3)
key_l.rotation_euler = (V((0.1, 0, 1.55)) - V((1.3, -0.9, 2.3))).to_track_quat('-Z', 'Y').to_euler(); key_l.data.energy = 16
rim_l = OB.new('FaceRim', bpy.data.lights.new('FaceRim', 'AREA')); C_CH.objects.link(rim_l); rim_l.data.size = 0.6
rim_l.data.color = srgb('#BFE4FF'); rim_l.parent = GROOT; rim_l.location = (-1.2, 0.9, 2.1)
rim_l.rotation_euler = (V((0.0, 0, 1.55)) - V((-1.2, 0.9, 2.1))).to_track_quat('-Z', 'Y').to_euler(); rim_l.data.energy = 14
# the corner-flag beat faces straight into the sun: the key would bleach the shirt there, so it drops for that stance only
for f, e in ((1, 16), (1699, 16), (1700, 4), (1805, 4), (1806, 16)):
    key_l.data.energy = e; key_l.data.keyframe_insert('energy', frame=f)
for fc in iter_fcurves(key_l.data.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
# ---------------- render settings (final) + motion blur
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = FEND
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6
sc.cycles.transparent_max_bounces = 16; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
r.use_persistent_data = True
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = 'START'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
r.filepath = '//render/ESC002_####.png'
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2
try: sc.cycles.texture_limit_render = '2048'
except Exception: pass
vl.layer_collection.children['LIB'].exclude = False
for o in bpy.data.collections['LIB'].objects:
    o.hide_render = True; o.hide_viewport = True
if not sc.sequence_editor: sc.sequence_editor_create()
vo_path = os.path.join(AS, 'ESC-002_VO.mp3')
if os.path.exists(vo_path):
    sc.sequence_editor.strips.new_sound('VO', vo_path, 1, 1)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT, 'cuts', len(CUTS))
