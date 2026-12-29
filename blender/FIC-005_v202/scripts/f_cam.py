# ---- stage 3: the one camera. CAMQ = (frame, loc, target, lens, fstop); a key <=4 frames after the previous one starts a new
# framing (a join with a short whip swing). Targets may be callables of the frame (faces, hands).
camd = CAM.data; camd.sensor_fit = 'AUTO'; camd.sensor_width = 36.0; camd.clip_start = 0.02; camd.clip_end = 500; camd.dof.use_dof = True
def HEAD(rig, up=0.07):
    return lambda f: bonep(rig, 'Head', f) + V((0, 0, up))
def BONE(rig, b, off=(0, 0, 0)):
    return lambda f: bonep(rig, b, f) + V(off)
LF, OF, MF, WF = HEAD(RIGO), HEAD(ORIG), HEAD(SRIG), HEAD(WRIG)
PHONE = H['phone'].location.copy(); NEWS = H['news'].location.copy(); TROPHY = H['trophy_v']['c'] + V((0, 0, 1.25))
PLAQ = OB['TrophyPlaque'].location.copy(); LOCKLAB = H['lock_v']['label'].location.copy(); EMPLAB = H['empty_v']['label'].location.copy()
DAYS = H['dayscreen'].location.copy(); BAR = H['barrel_c'] + V((0, 0, 1.0)); BELL = V((12.17, -4.75, 2.5))
def PULL(loc, tgt, dist):
    """v202 medium close-up: same viewing angle as loc, camera `dist` m from the target (with a 50-65 mm lens: no wide-angle face distortion)"""
    return lambda f: tgt(f) + (V(loc) - tgt(f)).normalized() * dist
def MCU(tgt, dxy, dist, dz=0.0):
    return lambda f: tgt(f) + V((dxy[0], dxy[1], 0)).normalized() * dist + V((0, 0, dz))
CAMQ = [
 # S1 hook at the phone case -> pull back to the famous hall
 (1, (-5.75, 0.55, 1.72), lambda f: WF(f) - V((0, 0, 0.34)), 26, 8), (40, (-6.30, 0.22, 1.67), lambda f: WF(f) - V((0, 0, 0.28)), 32, 8),
 (62, (-6.48, 0.10, 1.66), lambda f: WF(f) - V((0, 0, 0.24)), 38, 8), (105, (-5.7, -0.8, 1.85), (-7.5, 0.2, 1.5), 32, 8), (130, (-5.0, -1.5, 2.1), (-7.6, 0.3, 1.45), 28, 8),
 (200, (-2.0, -1.5, 3.0), (-9.5, 1.5, 2.6), 22, 8), (250, (1.0, -2.4, 2.4), (-6.0, 0.6, 1.5), 24, 8), (307, (3.2, 0.9, 2.0), (-4.0, 0.0, 1.4), 24, 8),
 # S2 phone 2041, then the newspaper
 (308, (-6.30, -0.32, 1.36), PHONE, 55, 11), (390, (-6.25, -0.05, 1.32), PHONE, 62, 11),
 (391, (-6.85, -0.55, 1.58), WF, 48, 5.6), (440, (-6.80, -0.50, 1.57), WF, 52, 5.6),
 (441, (-1.95, 1.55, 1.62), (-2.95, 2.95, 1.25), 28, 8), (530, (-2.15, 1.75, 1.55), (-2.95, 3.0, 1.2), 32, 8),
 (531, (-2.62, 2.20, 1.62), NEWS + V((0, 0.05, 0.10)), 36, 11), (590, (-2.66, 2.26, 1.59), NEWS + V((0, 0.05, 0.10)), 40, 11),
 (591, (-3.70, 3.10, 1.52), WF, 42, 5.6), (633, (-3.68, 3.06, 1.52), WF, 48, 5.6),
 # S3 trophy: low, crane up, plaque
 (634, (-3.25, -2.30, 1.05), TROPHY, 32, 11), (720, (-3.20, -2.35, 1.55), TROPHY, 38, 11),
 (721, (-1.80, -2.95, 1.58), WF, 45, 5.6), (780, (-1.85, -2.90, 1.56), WF, 50, 5.6),
 (781, (-3.0, -2.62, 1.12), PLAQ, 58, 14), (835, (-2.96, -2.68, 1.09), PLAQ, 63, 14),   # v202: plaque <= 1 s
 # S4 nobody knows: Leo shrugs by the crate, the curator watches from the empty case
 (836, (3.9, -3.3, 1.50), WF, 32, 8), (930, (4.3, -2.6, 1.55), WF, 40, 8), (931, (6.9, -2.3, 1.45), (5.75, -0.75, 0.55), 34, 8), (1037, (6.6, -1.9, 1.30), (5.75, -0.75, 0.50), 42, 8),
 # S5 walk, double take, OTS to the locked case, the label, the day screen
 (1038, (5.4, 0.5, 1.62), LF, 32, 8), (1104, (6.9, 1.8, 1.66), LF, 38, 8), (1117, (9.15, 2.75, 1.70), LOCKLAB + V((0, 0.3, 0.55)), 30, 8),
 (1205, (9.10, 3.05, 1.62), LOCKLAB + V((0, 0.3, 0.42)), 36, 8), (1206, (9.35, 3.45, 1.00), LOCKLAB + V((-0.15, 0, 0.15)), 30, 8), (1262, (9.30, 3.52, 0.98), LOCKLAB + V((-0.15, 0, 0.15)), 33, 8),
 (1263, PULL((7.85, 4.05, 1.62), LF, 1.15), LF, 58, 5.6), (1316, PULL((7.92, 4.10, 1.62), LF, 1.05), LF, 62, 5.6),
 (1317, (7.50, 4.00, 1.90), DAYS, 35, 8), (1345, (7.55, 4.10, 1.80), DAYS, 40, 8), (1348, PULL((8.05, 4.20, 1.70), LF, 1.15), LF, 58, 5.6), (1396, PULL((8.15, 4.22, 1.68), LF, 1.05), LF, 62, 5.6),
 # S6 the elbow strike
 (1397, (6.9, 3.2, 1.62), (8.6, 4.15, 1.35), 28, 8), (1448, (7.35, 3.40, 1.52), (8.6, 4.2, 1.30), 32, 8),
 (1449, (7.85, 3.55, 1.40), (8.6, 4.40, 1.28), 30, 8), (1509, (7.95, 3.62, 1.30), (8.6, 4.55, 1.05), 32, 8),
 # S7 through the hole to the shirt, the stitch, whip to his chest stitch, tilt to his face
 (1510, (9.25, 3.90, 1.35), TEE_C, 35, 11), (1572, (8.80, 4.28, 1.25), TEE_C, 42, 11),
 (1573, MCU(LF, (-0.55, 0.46), 1.10, -0.02), LF, 56, 5.6), (1625, MCU(LF, (-0.55, 0.46), 1.0, -0.02), LF, 62, 5.6),
 (1626, (8.75, 4.33, 1.22), TEE_C, 45, 11), (1700, (8.70, 4.36, 1.18), TEE_C + V((-0.05, 0.05, 0)), 58, 14),
 (1701, MCU(LF, (-0.62, 0.40), 1.25, -0.04), LF, 52, 5.6), (1778, MCU(LF, (-0.62, 0.40), 1.05, -0.02), LF, 60, 5.6),   # v202: his face, not his chest (plain tee before Thursday)
 # S8 scoop, run out, the barrel, lighter, flames
 (1779, (9.55, 3.55, 1.52), (8.6, 4.45, 1.12), 28, 8), (1832, (9.6, 3.25, 1.62), LF, 32, 8), (1860, (9.4, 3.0, 1.65), LF, 30, 8),
 (1861, (14.6, -4.4, 1.6), (12.75, -3.4, 1.4), 26, 8), (1900, (14.9, -3.4, 1.5), (13.6, -2.0, 1.15), 28, 8), (1928, (14.55, -3.55, 1.45), (13.55, -2.1, 1.12), 30, 8),
 (1950, (14.6, -3.5, 1.48), (13.6, -2.05, 1.15), 30, 8), (1980, (15.2, -3.8, 1.7), BAR, 26, 8),
 # S9 time-lapse, calm yard, laugh (low hero), points, fist pump
 (1981, (17.5, -5.5, 2.4), (13.0, -2.2, 1.4), 20, 8), (2040, (17.2, -5.3, 2.3), (13.0, -2.2, 1.4), 21, 8),
 (2041, (15.2, -4.6, 1.62), LF, 32, 8), (2104, (15.0, -4.3, 1.60), LF, 36, 8), (2105, PULL((15.0, -4.3, 1.05), LF, 1.75), LF, 48, 8), (2173, PULL((14.9, -4.15, 1.08), LF, 1.6), LF, 52, 8),
 (2174, (15.0, -1.6, 1.45), (13.4, -2.6, 1.40), 28, 8), (2296, PULL((14.9, -1.9, 1.5), LF, 1.5), LF, 50, 8),
 # S10 alarm, through the door, the fire, the climb
 (2297, PULL((14.6, -1.8, 1.65), LF, 1.35), LF, 52, 8), (2325, (15.2, -2.0, 1.75), (13.1, -3.4, 1.75), 26, 8), (2397, (15.1, -2.2, 1.70), (13.0, -3.5, 1.8), 28, 8),
 (2398, (13.35, -4.35, 1.6), (10.0, -2.6, 1.5), 26, 8), (2470, (13.20, -4.25, 1.6), (9.5, -2.2, 1.5), 28, 8),
 (2471, (15.2, -3.4, 1.5), BAR, 28, 8), (2555, (15.6, -3.0, 1.9), (12.8, -1.5, 1.6), 24, 8), (2677, (16.2, -2.6, 2.3), (12.4, -1.3, 1.9), 22, 8),
 # S11 runs inside, waves visitors out
 (2678, (14.6, -4.6, 1.5), LF, 28, 8), (2730, (14.2, -4.4, 1.55), (12.4, -3.7, 1.5), 28, 8),
 (2731, (8.2, -3.3, 1.6), LF, 28, 8), (2781, (8.1, -1.8, 1.6), LF, 32, 8), (2834, (8.3, -1.6, 1.55), LF, 36, 8),
 # S12 the tower tips past him, the cut, the stain
 (2835, (7.6, 1.2, 1.7), (9.8, -0.6, 1.3), 24, 8), (2900, (7.9, 1.1, 1.5), (9.7, -0.4, 1.2), 26, 8), (2926, (8.3, 1.0, 1.15), (9.55, -0.1, 1.0), 30, 8),
 (2927, (8.55, -1.05, 1.20), BONE(RIGO, 'Spine2'), 28, 8), (2992, (8.65, -0.95, 1.05), BONE(RIGO, 'Spine1'), 32, 8),
 # S13 paramedics, the cut tee
 (2993, (7.25, 3.15, 1.98), (7.74, 1.62, 1.20), 30, 8), (3040, (7.32, 3.05, 1.95), (7.74, 1.66, 1.20), 34, 8), (3060, (7.36, 3.02, 1.93), (7.76, 1.62, 1.24), 34, 8), (3115, (7.55, 3.00, 1.88), (7.95, 1.45, 1.32), 32, 8),   # v202: the cut, the wound, the hand-over
 # S14 the curator carries it to the empty case, slides it in, closes the door
 (3116, (11.3, 2.6, 1.62), OF, 32, 8), (3200, (11.4, 3.2, 1.55), OF, 32, 8), (3262, (11.25, 3.55, 1.40), (10.45, 4.45, 1.1), 32, 8),
 (3300, (11.3, 3.5, 1.45), (10.55, 4.4, 1.2), 30, 8), (3349, (11.25, 3.55, 1.40), (10.5, 4.4, 1.15), 32, 8),
 # S15 the label changes, EXHIBIT ACQUIRED, pull out
 (3350, (10.62, 3.40, 1.25), EMPLAB + V((0, 0.15, 0.22)), 30, 11), (3450, (10.48, 3.72, 1.02), EMPLAB + V((0, 0.05, 0.10)), 38, 11), (3504, (10.44, 3.86, 1.08), EMPLAB + V((0, 0.05, 0.12)), 34, 11),   # stays on the label: the cut goes label -> curator (no pan-away flash)
 (3505, (10.95, 3.95, 1.64), OF, 45, 5.6), (3570, (10.72, 3.72, 1.64), OF, 56, 5.6),
]
def _ev(x, f):
    return V(x(f)) if callable(x) else V(x)
Q = sorted(CAMQ, key=lambda k: k[0])
FR = []; cur = [Q[0]]
for k in Q[1:]:
    if k[0] - cur[-1][0] <= 4: FR.append(cur); cur = [k]
    else: cur.append(k)
FR.append(cur)
print('FRAMINGS', len(FR))
def sample(fr):
    f0, f1 = fr[0][0], fr[-1][0]
    fs = sorted(set([f0, f1] + list(range(f0, f1, 6)) + [k[0] for k in fr])); out = []
    for f in fs:
        for a, b in zip(fr[:-1], fr[1:]) if len(fr) > 1 else [(fr[0], fr[0])]:
            if a[0] <= f <= b[0]:
                t = 0.0 if b[0] == a[0] else (f - a[0]) / (b[0] - a[0]); t = t * t * (3 - 2 * t)
                la, lb = _ev(a[1], f), _ev(b[1], f); ta, tb = _ev(a[2], f), _ev(b[2], f)
                out.append((f, la.lerp(lb, t), ta.lerp(tb, t), a[3] + (b[3] - a[3]) * t, a[4] + (b[4] - a[4]) * t)); break
    return out
ALL = []
for i, fr in enumerate(FR):
    if len(fr) == 1:
        nxt = FR[i + 1][0][0] - 1 if i + 1 < len(FR) else FEND
        fr = fr + [(nxt, fr[0][1], fr[0][2], fr[0][3], fr[0][4])]
    ALL.append(sample(fr))
rng = random.Random(77); prev_e = None; JOINS = []
for i, smp in enumerate(ALL):
    f0, f1 = smp[0][0], smp[-1][0]; xs = [s[0] for s in smp]
    if len(xs) < 2: xs = [xs[0], xs[0] + 1]; smp = [smp[0], smp[0]]
    cl = [pchip(xs, [s[1][j] for s in smp]) for j in range(3)]; ct = [pchip(xs, [s[2][j] for s in smp]) for j in range(3)]
    cL = pchip(xs, [s[3] for s in smp]); cF = pchip(xs, [s[4] for s in smp])
    swing_out = rng.choice((-1, 1)) * 0.0; swing_in = -swing_out   # joins are clean hard cuts (a 1-frame whip read as a glitch without motion blur)
    for f in range(f0, f1 + 1):
        loc = V([c(f) for c in cl]); tgt = V([c(f) for c in ct])
        loc += V((0.004 * math.sin(f * 0.11 + i), 0.004 * math.sin(f * 0.07 + 2 * i), 0.003 * math.sin(f * 0.13 + i)))
        d = (tgt - loc); q = d.to_track_quat('-Z', 'Y'); sw = 0.0
        if i + 1 < len(ALL) and f > f1 - 5: sw = swing_out * ((f - (f1 - 5)) / 5.0) ** 2
        if i > 0 and f < f0 + 6: sw = swing_in * (1 - (f - f0) / 6.0) ** 2
        if sw: q = Quaternion((0, 0, 1), sw) @ q
        e = q.to_euler('XYZ', prev_e) if prev_e is not None else q.to_euler()
        prev_e = e
        CAM.location = loc; CAM.rotation_euler = e; camd.lens = cL(f)
        fs_ = cF(f)
        if d.length < 0.7: fs_ = max(fs_, 11.0)
        camd.dof.focus_distance = max(0.08, d.length); camd.dof.aperture_fstop = max(5.6, min(64.0, fs_))
        CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_euler', frame=f)
        camd.keyframe_insert('lens', frame=f); camd.dof.keyframe_insert('focus_distance', frame=f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
    JOINS.append(f1)
for idb in (CAM, camd):
    for fc in iter_fcurves(idb.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT' if int(round(k.co.x)) in JOINS else 'LINEAR'
sc['joins'] = JOINS
print('CAM_DONE', len(JOINS))
