# exec'd from perf.py: the one camera (75 set-ups from the plan, PCHIP inside a set-up, a held key on the last frame of every
# set-up, blurred whips at the joins), DOF on the subject, the window sun shaft, compositor devices + NL-K grade, render
# settings, VO strip, save.
camd = bpy.data.cameras.new('FilmCam'); cam = OB.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam; cam.rotation_mode = 'QUATERNION'
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.02; camd.clip_end = 300
camd.dof.use_dof = True
# fast evaluation: armature only (meshes off) while sampling bone positions
_mods = []
for a in ACTORS:
    for o in a.meshes:
        for md in o.modifiers:
            if md.show_viewport and md.type != 'ARMATURE': _mods.append(md); md.show_viewport = False
_cache = {}
def bw(a, bone, f):
    k = (a.name, bone, f)
    if k not in _cache:
        sc.frame_set(f); pb = a.rig.pose.bones[P_ + bone]; _cache[k] = (a.rig.matrix_world @ pb.matrix).copy()
    return _cache[k]
def FACE(a, f):
    if a is MAIN or True:
        try:
            e = (bw(a, 'LeftEye', f).translation + bw(a, 'RightEye', f).translation) / 2
            return e
        except KeyError: pass
    return bw(a, 'Head', f).translation + V((0, 0, 0.1))
def FWD(a, f):
    h = bw(a, 'Head', f); d = h.to_3x3() @ V((0, 0, 1)); d.z *= 0.3
    if d.length < 1e-3: d = WD(a, f, (1, 0, 0))
    return d.normalized()
def BWP(a, bone, f, frac=0.0):
    Mx = bw(a, bone, f); pb = a.rig.pose.bones[P_ + bone]
    return Mx @ V((0, pb.length * frac, 0))
def fcam(a, f, dist, az=0.0, el=0.0, aim=(0, 0, 0)):
    """camera on the face: dist in front (along the face direction), az degrees around Z (+ = to his left), el = height offset (m)"""
    c = FACE(a, f) + V(aim); d = FWD(a, f); d = Matrix.Rotation(math.radians(az), 3, 'Z') @ d
    return c + d * dist + V((0, 0, el)), c
SETUPS = []      # (f0, f1, keys[(f, loc, tgt, lens, fs)], whip_in_deg, whip_out_deg)
def S(f0, f1, keys, win=0, wout=0): SETUPS.append([f0, f1, keys, win, wout])
def fk(a, f, dist, az, el, lens, fs=2.8, aim=(0, 0, 0)):
    l, t = fcam(a, f, dist, az, el, aim); return (f, l, t, lens, fs)
def pk(f, loc, tgt, lens, fs=8.0): return (f, V(loc), V(tgt), lens, fs)
CW = {d: CARD_W[d] for d in CARD_W}
BLK = BLOCK_TOP + V((0, 0, 0.05))
# ------------------------------------------------------------------ COURT
S(1, 40, [pk(1, BLK + V((0.12, -0.36, 0.06)), BLK + V((0.07, 0.0, 0.02)), 44, 7), pk(8, BLK + V((0.12, -0.36, 0.06)), BLK + V((0.07, 0.0, 0.02)), 44, 7),
          pk(10, BLK + V((0.124, -0.364, 0.066)), BLK + V((0.073, 0.0, 0.024)), 44, 7), pk(12, BLK + V((0.12, -0.36, 0.06)), BLK + V((0.07, 0.0, 0.02)), 44, 7),
          pk(40, BLK + V((0.10, -0.30, 0.055)), BLK + V((0.07, 0.0, 0.02)), 46, 7)], 0, 0)
S(41, 84, [fk(MAIN, 41, 0.95, 14, 0.02, 45), fk(MAIN, 84, 0.50, 8, 0.0, 48)], 0, 0)
JF = lambda f: FACE(JUDGE, f)
S(85, 130, [pk(85, (0.45, 4.85, 1.40), JF(85) + V((0, 0, -0.12)), 48, 4), pk(130, (-0.30, 5.05, 1.42), JF(130) + V((0, 0, -0.10)), 52, 4)], 0, 0)
S(131, 176, [pk(131, (0.30, 5.45, 1.75), (0.0, 8.3, 2.30), 30, 5.6), pk(176, (0.25, 5.85, 1.82), (0.0, 8.3, 2.35), 36, 5.6)], 0, 0)
S(177, 228, [fk(MAIN, 177, 0.55, -26, 0.0, 55), fk(MAIN, 228, 0.52, 6, 0.0, 55)], 0, 24)
S(229, 280, [pk(229, (-0.75, 5.55, 1.72), JF(229) + V((0.08, 0, -0.12)), 48, 4), pk(280, (-0.62, 5.70, 1.74), JF(280) + V((0.08, 0, -0.1)), 78, 4)], -24, 0)
HR = lambda f: (BWP(MAIN, 'RightHand', f, 0.5) + BWP(MAIN, 'LeftHand', f, 0.5)) / 2
S(281, 332, [fk(MAIN, 281, 0.62, 20, -0.02, 48), fk(MAIN, 332, 0.58, -8, -0.02, 50)], 0, 0)
S(333, 380, [pk(333, (0.55, 5.45, 1.62), JF(333) + V((0, 0, -0.2)), 52, 4), pk(380, (-0.35, 5.45, 1.64), JF(380) + V((0, 0, -0.2)), 55, 4)], 0, 0)
S(381, 434, [pk(381, (-0.80, 7.25, 2.58), (-0.80, 8.3, 2.47), 32, 8), pk(434, (0.80, 7.25, 2.58), (0.80, 8.3, 2.47), 32, 8)], 0, 0)
S(435, 480, [fk(MAIN, 435, 0.78, 0, 0.0, 50), fk(MAIN, 480, 0.36, 0, 0.0, 52)], 0, 0)
S(481, 526, [pk(481, BLK + V((0.12, -0.38, 0.10)), BLK + V((0.07, 0.0, 0.10)), 40, 7), pk(490, BLK + V((0.12, -0.38, 0.08)), BLK + V((0.07, 0.0, 0.06)), 42, 7),
             pk(492, BLK + V((0.124, -0.384, 0.086)), BLK + V((0.073, 0.0, 0.064)), 42, 7), pk(494, BLK + V((0.12, -0.38, 0.08)), BLK + V((0.07, 0.0, 0.06)), 42, 7),
             pk(526, BLK + V((0.10, -0.31, 0.06)), BLK + V((0.07, 0.0, 0.03)), 46, 7)], 0, 0)
# ------------------------------------------------------------------ CELL, sitting
MC = lambda f: BWP(MAIN, 'Spine1', f)
S(527, 570, [pk(527, (30.25, -0.55, 1.30), MC(527) + V((0, 0, 0.2)), 34, 2.8), pk(570, (30.30, -0.95, 1.34), MC(570) + V((0, 0, 0.22)), 34, 2.8)], 0, 0)
S(571, 620, [fk(MAIN, 571, 0.80, -22, -0.12, 42), fk(MAIN, 620, 0.78, 12, -0.12, 42)], 0, 0)
S(621, 664, [pk(621, (30.30, 1.55, 1.22), (29.85, 3.6, 1.62), 26, 5.6), pk(664, (30.36, 1.12, 1.26), (29.85, 3.6, 1.66), 26, 5.6)], 0, 0)
S(665, 712, [fk(MAIN, 665, 0.52, -10, 0.0, 55), fk(MAIN, 712, 0.50, 18, 0.0, 55)], 0, 0)
S(713, 770, [pk(713, CW['THU'] + V((0.08, -1.05, -0.20)), CW['THU'] + V((0, 0, -0.20)), 40, 8), pk(770, CW['THU'] + V((0.05, -0.85, -0.20)), CW['THU'] + V((0, 0, -0.20)), 40, 8)], 0, 28)
S(771, 830, [pk(771, CW['FRI'] + V((-0.28, -0.95, -0.25)), CW['FRI'] + V((0, 0, -0.03)), 38, 8), pk(830, CW['FRI'] + V((-0.18, -0.85, -0.22)), CW['FRI'] + V((0, 0, -0.03)), 40, 8)], -28, 0)
S(831, 890, [fk(MAIN, 831, 0.72, 20, 0.0, 45), fk(MAIN, 890, 0.70, -12, 0.0, 45)], 0, 0)
S(891, 950, [pk(891, (31.15, 2.95, 1.0), MC(891) + V((0, 0, 0.1)), 30, 4), pk(920, (31.15, 2.85, 1.32), MC(920) + V((0, 0, 0.15)), 30, 4), pk(950, (31.1, 2.55, 1.42), MC(950) + V((0, 0, 0.25)), 30, 4)], 0, 0)
# ------------------------------------------------------------------ CELL, standing at the board
S(951, 990, [fk(MAIN, 951, 0.62, 8, 0.02, 60, 2.8), fk(MAIN, 990, 0.50, 2, 0.02, 62, 2.8)], 0, 0)
S(991, 1030, [pk(991, CW['FRI'] + V((-0.10, -1.05, -0.05)), CW['FRI'] + V((-0.12, 0, 0)), 40, 8), pk(1010, CW['FRI'] + V((-0.095, -1.0, -0.045)), CW['FRI'] + V((-0.12, 0, 0)), 40, 8), pk(1030, CW['FRI'] + V((-0.08, -0.88, -0.04)), CW['FRI'] + V((-0.08, 0, 0)), 40, 8)], 0, 0)
S(1031, 1062, [fk(MAIN, 1031, 0.62, -16, 0.02, 45), fk(MAIN, 1062, 0.60, 8, 0.02, 45)], 0, 0)
S(1063, 1093, [pk(1063, (29.05, 3.35, 0.72), MC(1063) + V((0, 0, 0.35)), 24, 4), pk(1093, (29.15, 3.20, 0.78), MC(1093) + V((0, 0, 0.35)), 26, 4)], 0, 0)
SHR = lambda f: BWP(MAIN, 'RightShoulder', f)
S(1094, 1140, [pk(1094, (31.38, 0.75, 1.72), (30.10, 3.30, 1.62), 24, 5.6), pk(1127, (31.36, 0.85, 1.72), (30.15, 3.35, 1.64), 25, 5.6),
               pk(1140, (31.40, 0.60, 1.70), (30.1, 3.3, 1.55), 24, 5.6)], 0, 0)
S(1141, 1180, [fk(MAIN, 1141, 0.55, 16, 0.0, 50), fk(MAIN, 1180, 0.53, -14, 0.0, 50)], 0, 0)
S(1181, 1237, [pk(1181, (30.65, 1.25, 1.52), (30.05, 3.7, 1.72), 30, 5.6), pk(1237, (30.45, 1.25, 1.52), (29.8, 3.7, 1.72), 30, 5.6)], 0, 0)
FS = FRI_SHARD.location
S(1238, 1290, [pk(1238, FS + V((0.12, -0.38, 0.34)), FS + V((0, 0.02, 0.0)), 42, 8), pk(1290, FS + V((0.08, -0.30, 0.26)), FS, 44, 8)], 0, 0)
S(1291, 1337, [fk(MAIN, 1291, 0.62, -12, 0.0, 48), fk(MAIN, 1337, 0.60, 14, 0.0, 48)], 0, 0)
S(1338, 1396, [pk(1338, (30.28, 2.05, 1.72), CW['WED'], 40, 5.6), pk(1396, (30.22, 2.35, 1.74), CW['WED'], 52, 5.6)], 0, 0)
S(1397, 1447, [fk(MAIN, 1397, 0.62, 6, 0.0, 50), fk(MAIN, 1447, 0.45, 2, 0.0, 52)], 0, 0)
S(1448, 1509, [pk(1448, (29.15, 2.05, 1.72), CW['THU'], 40, 5.6), pk(1509, (29.30, 2.10, 1.72), CW['THU'] + V((-0.05, 0, 0)), 42, 5.6)], 0, 0)
S(1510, 1550, [fk(MAIN, 1510, 0.60, 14, 0.0, 48), fk(MAIN, 1550, 0.58, -10, 0.0, 48)], 0, 0)
S(1551, 1603, [fk(MAIN, 1551, 0.95, -18, 0.02, 40), fk(MAIN, 1603, 0.80, 10, 0.02, 42)], 0, 0)
S(1604, 1662, [pk(1604, (31.38, 0.70, 1.70), (30.05, 3.30, 1.62), 24, 5.6), pk(1662, (31.30, 1.05, 1.72), (30.05, 3.45, 1.70), 28, 5.6)], 0, 0)
S(1663, 1722, [fk(MAIN, 1663, 0.55, -18, 0.0, 50), fk(MAIN, 1722, 0.53, 14, 0.0, 50)], 0, 0)
S(1723, 1766, [pk(1723, (30.15, 3.38, 1.42), FACE(MAIN, 1723) + V((0, 0, -0.18)), 28, 4), pk(1766, (29.60, 3.38, 1.42), FACE(MAIN, 1766) + V((0, 0, -0.18)), 28, 4)], 0, 30)
S(1767, 1814, [pk(1767, (29.85, 1.55, 2.18), (29.85, 3.92, 1.9), 30, 5.6), pk(1814, (29.85, 1.70, 2.16), (29.85, 3.92, 1.9), 32, 5.6)], -30, 0)
S(1815, 1854, [pk(1815, (30.35, 2.28, 1.78), CW['WED'], 42, 5.6), pk(1854, (30.05, 2.28, 1.78), CW['WED'] + V((-0.12, 0, 0)), 42, 5.6)], 0, 0)
S(1855, 1897, [pk(1855, (29.62, 2.30, 1.98), CW['TUE'], 42, 5.6), pk(1897, (29.28, 2.32, 1.98), CW['TUE'] + V((-0.15, 0, 0)), 42, 5.6)], 0, 0)
S(1898, 1930, [pk(1898, (29.55, 2.35, 1.80), CW['MON'], 44, 5.6), pk(1930, (29.35, 2.55, 1.82), CW['MON'], 50, 5.6)], 0, 0)
S(1931, 1976, [pk(1931, (29.85, 1.05, 1.52), (29.85, 3.6, 1.62), 26, 5.6), pk(1976, (29.85, 0.62, 1.48), (29.85, 3.6, 1.62), 24, 5.6)], 0, 0)
S(1977, 2022, [fk(MAIN, 1977, 0.55, 6, 0.04, 50), fk(MAIN, 2022, 0.55, -6, -0.06, 50)], 0, 28)
# ------------------------------------------------------------------ CELL, lying
LC = lambda f: BWP(MAIN, 'Spine2', f)
S(2023, 2080, [pk(2023, (30.25, 1.55, 1.55), LC(2023), 28, 4), pk(2080, (30.20, 2.05, 1.12), LC(2080), 28, 4)], -28, 0)
S(2081, 2132, [pk(2081, (29.55, 2.75, 1.95), LC(2081) + V((-0.1, 0, 0)), 30, 4), pk(2132, (30.05, 2.85, 1.88), LC(2132) + V((-0.1, 0, 0)), 30, 4)], 0, 0)
S(2133, 2190, [pk(2133, (29.05, 2.80, 1.70), FACE(MAIN, 2133) + V((0.15, 0, -0.05)), 30, 4), pk(2190, (29.15, 2.88, 1.62), FACE(MAIN, 2190) + V((0.15, 0, -0.05)), 34, 4)], 0, 0)
S(2191, 2228, [pk(2191, (29.50, 2.20, 1.40), (29.50, 3.80, 1.30), 18, 5.6), pk(2228, (29.50, 2.35, 1.38), (29.50, 3.80, 1.30), 19, 5.6)], 0, 0)   # v203: MAIN lying in the foreground, the empty board behind
FT = lambda f: BWP(MAIN, 'RightFoot', f)
S(2229, 2272, [pk(2229, FT(2229) + V((-0.35, -0.55, 0.12)), FT(2229) + V((0, 0, 0.02)), 40, 8), pk(2272, FT(2272) + V((-0.25, -0.58, 0.12)), FT(2272) + V((0, 0.0, 0.02)), 40, 8)], 0, 0)
S(2273, 2318, [pk(2273, (29.05, 2.80, 1.70), FACE(MAIN, 2273) + V((0.15, 0, -0.05)), 30, 4), pk(2318, (29.15, 2.88, 1.62), FACE(MAIN, 2318) + V((0.15, 0, -0.05)), 34, 4)], 0, 0)
S(2319, 2358, [pk(2319, (29.90, 1.20, 1.50), (28.50, 2.90, 1.40), 16, 5.6), pk(2358, (29.85, 1.30, 1.48), (28.50, 2.90, 1.40), 17, 5.6)], 0, 0)   # v203: window bars with MAIN lying on the cot
S(2359, 2400, [pk(2359, (29.30, 2.30, 1.30), (29.45, 3.80, 1.30), 20, 5.6), pk(2400, (29.30, 2.42, 1.30), (29.45, 3.80, 1.32), 21, 5.6)], 0, 0)   # v203: MAIN's face in the foreground, the dashed WED outline behind
S(2401, 2426, [pk(2401, (29.05, 2.80, 1.70), FACE(MAIN, 2401) + V((0.15, 0, -0.05)), 30, 4), pk(2426, (29.15, 2.88, 1.62), FACE(MAIN, 2426) + V((0.15, 0, -0.05)), 34, 4)], 0, 28)
# ------------------------------------------------------------------ guards
GC = lambda f: (BWP(GA, 'Spine2', f) + BWP(GB, 'Spine2', f)) / 2
S(2427, 2462, [pk(2427, (31.0, -1.3, 1.48), GC(2427) + V((0, 0, 0.18)), 32, 4), pk(2462, (30.45, -1.3, 1.50), GC(2462) + V((0, 0, 0.18)), 32, 4)], -28, 0)
S(2463, 2504, [pk(2463, (29.15, 1.45, 1.30), (30.95, -0.1, 1.25), 22, 4), pk(2468, (29.15, 1.45, 1.30), (30.95, -0.1, 1.25), 22, 4),
               pk(2471, (29.16, 1.46, 1.31), (30.96, -0.1, 1.26), 22, 4), pk(2504, (29.05, 1.85, 1.35), (30.6, 0.8, 1.25), 22, 4)], 0, 0)
S(2505, 2544, [fk(MAIN, 2505, 1.5, 10, 0.10, 34), fk(MAIN, 2525, 1.3, 6, 0.05, 34), fk(MAIN, 2544, 1.05, 0, 0.0, 36)], 0, 26)
S(2545, 2590, [pk(2545, (29.85, 1.05, 1.62), MC(2545) + V((0, 0, 0.42)), 24, 4), pk(2590, (29.85, 0.95, 1.70), MC(2590) + V((0, 0, 0.40)), 24, 4)], -26, 0)
S(2591, 2630, [fk(MAIN, 2591, 1.05, -6, 0.0, 36), fk(MAIN, 2630, 1.0, 10, 0.0, 36)], 0, 0)
S(2631, 2690, [fk(MAIN, 2631, 0.90, 4, 0.0, 50), fk(MAIN, 2690, 0.62, 0, 0.0, 52)], 0, 0)
S(2691, 2724, [pk(2691, (30.95, 0.40, 1.58), MC(2691) + V((0, 0, 0.25)), 24, 4), pk(2724, (30.95, -0.35, 1.60), MC(2724) + V((0, 0, 0.25)), 24, 4)], 0, 28)
# ------------------------------------------------------------------ corridor + callbacks
def ahead(f, d, side=0.0, h=0.0, aim=(0, 0, 0)):
    c = FACE(MAIN, f) + V(aim); return c + V((-d, side, h)), c
def ak(f, d, side, h, lens, fs=2.8, aim=(0, 0, 0)):
    l, t = ahead(f, d, side, h, aim); return (f, l, t, lens, fs)
S(2725, 2761, [ak(2725, 1.9, 0.10, 0.05, 21, 4, (0, 0, -0.25)), ak(2761, 1.8, 0.0, 0.05, 21, 4, (0, 0, -0.25))], -28, 0)
S(2762, 2795, [ak(2762, 0.75, 0.10, 0.0, 50), ak(2795, 0.72, -0.05, 0.0, 50)], 0, 28)
S(2796, 2840, [pk(2796, (-0.70, 5.70, 1.75), JF(2796) + V((0.06, 0, -0.1)), 50, 4), pk(2840, (-0.60, 5.85, 1.76), JF(2840) + V((0.06, 0, -0.1)), 72, 4)], -28, 0)
S(2841, 2892, [pk(2841, BLK + V((0.14, -0.34, 0.06)), BLK, 50, 7), pk(2892, BLK + V((0.11, -0.28, 0.05)), BLK, 52, 7)], 0, 0)
S(2893, 2950, [ak(2893, 0.95, 0.10, 0.0, 45), ak(2950, 0.80, -0.05, 0.0, 48)], 0, 0)   # v203: MAIN walking (was the empty dashed board)
S(2951, 2989, [pk(2951, FACE(MAIN, 2951) + V((-0.30, -0.62, 0.04)), FACE(MAIN, 2951), 48, 2.8), pk(2989, FACE(MAIN, 2989) + V((-0.48, -0.42, 0.04)), FACE(MAIN, 2989), 50, 2.8)], 0, 0)   # on the side he looks back to
S(2990, 3040, [ak(2990, 2.30, 0.20, 0.05, 24, 4, (0, 0, -0.35)), ak(3040, 2.10, -0.10, 0.05, 24, 4, (0, 0, -0.35))], 0, 0)
S(3041, 3080, [pk(3041, CW['WED'] + V((0, -0.85, 0.02)), CW['WED'], 40, 8), pk(3080, CW['WED'] + V((0, -0.62, 0.02)), CW['WED'], 40, 8)], 0, 0)
S(3081, 3115, [ak(3081, 0.75, 0.05, 0.0, 50), ak(3115, 0.55, 0.0, 0.0, 52)], 0, 0)
S(3116, 3152, [pk(3116, (29.85, 2.62, 1.98), CAL_C + V((0, 0, 0.08)), 36, 8), pk(3152, (29.85, 2.80, 1.99), CAL_C + V((0, 0, 0.08)), 36, 8)], 0, 0)
S(3153, 3188, [pk(3153, FACE(MAIN, 3153) + V((-0.62, -0.20, 0.05)), FACE(MAIN, 3153), 50, 2.8), pk(3188, FACE(MAIN, 3188) + V((-0.56, -0.28, 0.05)), FACE(MAIN, 3188), 52, 2.8)], 0, 28)   # v204: smaller look-back turn, nearer frontal (the big neck twist warped his mouth)
WT = WED_C + V((0, 0, 0.06))
S(3189, 3230, [pk(3189, (29.85, 2.86, 2.02), WT, 36, 8), pk(3191, (29.858, 2.87, 2.028), WT + V((0.004, 0, 0.004)), 36, 8), pk(3194, (29.845, 2.875, 2.016), WT, 36, 8),
               pk(3197, (29.85, 2.88, 2.02), WT, 36, 8), pk(3230, (29.85, 3.10, 2.0), WT, 38, 8)], -28, 0)
S(3231, FEND, [pk(3231, FACE(MAIN, 3231) + V((-0.75, -0.12, 0.05)), FACE(MAIN, 3231) + V((0, 0, -0.02)), 50, 2.8), pk(FEND, FACE(MAIN, FEND) + V((-0.56, -0.08, 0.04)), FACE(MAIN, FEND) + V((0, 0, -0.02)), 55, 2.8)], 0, 0)   # v205: end on MAIN, camera pushing in (checklist: end on a character, camera moving)
for md in _mods: md.show_viewport = True
# sanity: set-ups tile the film exactly
SETUPS.sort(key=lambda s_: s_[0])
for i in range(len(SETUPS) - 1):
    assert SETUPS[i][1] + 1 == SETUPS[i + 1][0], ('gap/overlap', SETUPS[i][:2], SETUPS[i + 1][:2])
assert SETUPS[0][0] == 1 and SETUPS[-1][1] == FEND
# whips: the join between two set-ups swings the view across ~28 deg in the last/first 5-6 frames (motion blurred)
def rotT(loc, tgt, deg):
    return loc + Matrix.Rotation(math.radians(deg), 3, 'Z') @ (tgt - loc)
WHIP_SCALE = 0.43      # director review: 28-deg whips left near-empty frames; ~12 deg keeps the subject in frame
for i, s_ in enumerate(SETUPS):
    f0, f1, keys, win, wout = s_; win *= WHIP_SCALE; wout *= WHIP_SCALE
    ks = sorted(keys, key=lambda k: k[0])
    if wout:
        last = ks[-1]; pre = (f1 - 6, last[1], last[2], last[3], last[4])
        ks = [k for k in ks if k[0] < f1 - 6] + [pre, (f1, last[1], rotT(last[1], last[2], wout), last[3], last[4])]
    if win:
        first = ks[0]; post = (f0 + 6, first[1], first[2], first[3], first[4])
        ks = [(f0, first[1], rotT(first[1], first[2], win), first[3], first[4]), post] + [k for k in ks if k[0] > f0 + 6]
    s_[2] = ks
sc['whips'] = [s_[1] - 6 for s_ in SETUPS if s_[4]]
CUTS = set()
prev_e = None
for f0, f1, ks, _, _ in SETUPS:
    fr = [k[0] for k in ks]
    if len(fr) == 1: fr, ks = [fr[0], fr[0] + 1], [ks[0], ks[0]]
    ch = [pchip(fr, [k[1][i] for k in ks]) for i in range(3)]
    ct = [pchip(fr, [k[2][i] for k in ks]) for i in range(3)]
    cl = pchip(fr, [k[3] for k in ks]); cf = pchip(fr, [k[4] for k in ks])
    for f in range(f0, f1 + 1):
        loc = V([c(f) for c in ch]); tgt = V([c(f) for c in ct])
        q = (tgt - loc).to_track_quat('-Z', 'Y')
        if prev_e is not None and q.dot(prev_e) < 0: q.negate()      # quaternion hemisphere continuity (no euler flips / blur spins)
        prev_e = q
        cam.location = loc; cam.rotation_quaternion = q; camd.lens = cl(f)
        camd.dof.focus_distance = max(0.1, (tgt - loc).length); camd.dof.aperture_fstop = max(2.0, cf(f))
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
        camd.keyframe_insert('lens', frame=f); camd.dof.keyframe_insert('focus_distance', frame=f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
    CUTS.add(f1)
for idb in (cam, camd):
    for fc in iter_fcurves(idb.animation_data.action):
        for k in fc.keyframe_points:
            k.interpolation = 'CONSTANT' if int(round(k.co.x)) in CUTS else 'LINEAR'
sc['cuts'] = sorted(CUTS)
print('CAMERA set-ups', len(SETUPS))

# ------------------------------------------------------------------ window sun shaft (Wednesday morning), fake volume: additive emission
bm = bmesh.new()
wc = [V((28.36, 1.6, 2.1)), V((28.36, 2.4, 2.1)), V((28.36, 2.4, 2.62)), V((28.36, 1.6, 2.62))]
far = [p + sdir * 2.6 for p in wc]
vs = [bm.verts.new(p) for p in wc + far]
for a_, b_, c_, d_ in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): bm.faces.new((vs[a_], vs[b_], vs[c_], vs[d_]))
me = bpy.data.meshes.new('SunShaft'); bm.to_mesh(me); bm.free()
SHAFT = OB.new('SunShaft', me); C_FX.objects.link(SHAFT)
shm = bpy.data.materials.new('ShaftMat'); shm.use_nodes = True; N = shm.node_tree.nodes; Lk = shm.node_tree.links
N.remove(N['Principled BSDF']); em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb('#FFD9A0'), 1)
tr = N.new('ShaderNodeBsdfTransparent'); ad = N.new('ShaderNodeAddShader'); Lk.new(em.outputs[0], ad.inputs[0]); Lk.new(tr.outputs[0], ad.inputs[1])
lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
iv = N.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1.0; Lk.new(lw.outputs['Facing'], iv.inputs[1])
st_ = N.new('ShaderNodeMath'); st_.operation = 'MULTIPLY'; Lk.new(iv.outputs[0], st_.inputs[0]); st_.name = 'ShaftStr'; st_.inputs[1].default_value = 0.0
Lk.new(st_.outputs[0], em.inputs['Strength']); Lk.new(ad.outputs[0], N['Material Output'].inputs[0])
me.materials.append(shm); SHAFT.visible_shadow = False
for f, v in ((1, 0.0), (FEND, 0.0)):
    st_.inputs[1].default_value = v; st_.inputs[1].keyframe_insert('default_value', frame=f)
SHAFT.visible_camera = False; SHAFT.hide_render = True

# ------------------------------------------------------------------ compositor devices + grade
vl.use_pass_object_index = True
for g in (GA, GB):
    for o in g.meshes: o.pass_index = 40
DP.pass_index = 41
for o in DP.children_recursive: o.pass_index = 41
ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
N = ng.nodes; Lk = ng.links
rl_ = N.new('CompositorNodeRLayers'); out_ = N.new('NodeGroupOutput')
cur = rl_.outputs['Image']
DEV = []
def dev(name, idx, col, ramp): DEV.append((name, idx, col, ramp))
def on(f, hold=36, peak=1.0, r=8): return [(1, 0.0), (f, 0.0), (f + r, peak), (f + r + hold, peak * 0.85), (f + 2 * r + hold, 0.0)]
# v203: gavel outline in the hook removed (director)
dev('week_q', 30, RED, on(386, 32))
dev('thu_night', 14, CYAN, on(728, 30))
dev('fri_alarm', 15, RED, on(986, 30))
dev('wed_rim', 13, CYAN, on(1376, 26))
dev('sweep_mon', 11, CYAN, on(1770, 14, 0.9, 6)); dev('sweep_tue', 12, CYAN, on(1778, 14, 0.9, 6)); dev('sweep_wed', 13, CYAN, on(1786, 14, 0.9, 6))
dev('door', 41, CYAN, on(2466, 24))
dev('wed_back', 13, CYAN, on(3118, 24))
dev('stamp', 20, RED, on(3190, 30))
def comp_dev(name, idx, col, ramp):
    global cur
    idm = N.new('CompositorNodeIDMask'); idm.name = 'IDM_' + name
    Lk.new(rl_.outputs['Object Index'] if 'Object Index' in rl_.outputs else rl_.outputs['IndexOB'], idm.inputs['ID value'])
    idm.inputs['Index'].default_value = idx; idm.inputs['Anti-Alias'].default_value = True
    mb_ = N.new('CompositorNodeBlur'); mb_.name = 'MBL_' + name; Lk.new(idm.outputs['Alpha'], mb_.inputs['Image']); mb_.inputs['Size'].default_value = (4, 4)
    th = N.new('ShaderNodeMapRange'); th.clamp = True; th.inputs['From Min'].default_value = 0.3; th.inputs['From Max'].default_value = 0.65
    Lk.new(mb_.outputs['Image'], th.inputs['Value']); msk = th.outputs['Result']
    st = N.new('ShaderNodeValue'); st.name = 'STR_' + name
    for f, v in ramp:
        st.outputs[0].default_value = v; st.outputs[0].keyframe_insert('default_value', frame=f)
    dl = N.new('CompositorNodeDilateErode'); dl.name = 'DIL_' + name; Lk.new(msk, dl.inputs['Mask'])
    try: dl.inputs['Type'].default_value = 'Distance'
    except Exception: pass
    dl.inputs['Size'].default_value = 5
    sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.use_clamp = True; Lk.new(dl.outputs['Mask'], sub.inputs[0]); Lk.new(msk, sub.inputs[1])
    bl = N.new('CompositorNodeBlur'); bl.name = 'BLR_' + name; Lk.new(sub.outputs[0], bl.inputs['Image']); bl.inputs['Size'].default_value = (3, 3)
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; Lk.new(bl.outputs['Image'], mul.inputs[0]); Lk.new(st.outputs[0], mul.inputs[1])
    mul2 = N.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; Lk.new(mul.outputs[0], mul2.inputs[0]); mul2.inputs[1].default_value = 1.6
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'ADD'; mx.clamp_factor = False
    Lk.new(mul2.outputs[0], mx.inputs['Factor']); Lk.new(cur, mx.inputs[6]); mx.inputs[7].default_value = (*srgb(col), 1)
    cur = mx.outputs[2]
for d_ in DEV: comp_dev(*d_)
gl = N.new('CompositorNodeGlare'); gl.name = 'Glare'; Lk.new(cur, gl.inputs['Image'])
try:
    gl.inputs['Type'].default_value = 'Fog Glow'; gl.inputs['Threshold'].default_value = 1.0; gl.inputs['Strength'].default_value = 0.5
except Exception as e: print('glare', e)
cur = gl.outputs['Image']
cv = N.new('CompositorNodeCurveRGB'); cv.name = 'Grade'; Lk.new(cur, cv.inputs['Image'])
c = cv.mapping.curves[3]; c.points[0].location = (0.0, 0.0); c.points[1].location = (1.0, 1.0)
c.points.new(0.06, 0.045); c.points.new(0.25, 0.19); c.points.new(0.75, 0.83); cv.mapping.update()
hs = N.new('CompositorNodeHueSat'); hs.name = 'Sat'; Lk.new(cv.outputs['Image'], hs.inputs['Image']); hs.inputs['Saturation'].default_value = 1.05
el = N.new('CompositorNodeEllipseMask'); el.inputs['Size'].default_value = (0.95, 0.85)
bl = N.new('CompositorNodeBlur'); Lk.new(el.outputs['Mask'], bl.inputs['Image']); bl.inputs['Size'].default_value = (220, 220)
vm = N.new('ShaderNodeMapRange'); Lk.new(bl.outputs['Image'], vm.inputs['Value']); vm.inputs['To Min'].default_value = 0.84; vm.inputs['To Max'].default_value = 1.0
vx = N.new('ShaderNodeMix'); vx.data_type = 'RGBA'; vx.blend_type = 'MULTIPLY'; vx.inputs['Factor'].default_value = 1.0
Lk.new(hs.outputs['Image'], vx.inputs[6]); Lk.new(vm.outputs['Result'], vx.inputs[7])
Lk.new(vx.outputs[2], out_.inputs[0])
sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.view_settings.exposure = -0.45
# per-set exposure (keyed, constant at the set changes): court -0.45, cell/corridor -1.05 (measured: cell luma 150 -> target ~105)
EXPO = [(1, -0.45), (527, -1.80), (2796, -0.45), (2893, -1.80)]
for f_, e_ in EXPO:
    sc.view_settings.exposure = e_; sc.view_settings.keyframe_insert('exposure', frame=f_)
for fc in iter_fcurves(sc.animation_data.action):
    if 'exposure' in fc.data_path:
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
# ------------------------------------------------------------------ render settings (final) + motion blur
r = sc.render
r.engine = 'CYCLES'; sc.cycles.device = 'CPU'
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = FEND
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 16
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = 'START'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
r.filepath = '//render/SurpriseExecution_####.png'
if 'LIB' in vl.layer_collection.children: vl.layer_collection.children['LIB'].exclude = True
if not sc.sequence_editor: sc.sequence_editor_create()
vo_path = os.path.join(AS, 'C24_VO.mp3')
if os.path.exists(vo_path):
    try: sc.sequence_editor.strips.new_sound('VO', vo_path, 1, 1)
    except Exception:
        sc.sequence_editor.sequences.new_sound('VO', vo_path, 1, 1)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT)
