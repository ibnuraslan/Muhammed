# ---- stage 3: the one camera. Framings = consecutive key pairs in CAMQ; a gap of 1 frame between keys = a join (whip).
camd = bpy.data.cameras.new('FilmCam'); CAM = OB.new('FilmCam', camd); sc.collection.objects.link(CAM); sc.camera = CAM
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36.0; camd.clip_start = 0.02; camd.clip_end = 1500
camd.dof.use_dof = True
def _ev(x, f):
    return V(x(f)) if callable(x) else V(x)
Q = sorted(CAMQ, key=lambda k: k[0])
# group into framings: a framing = run of keys where each next key is > 1 frame later
FR = []; cur = [Q[0]]
for k in Q[1:]:
    if k[0] - cur[-1][0] <= 4: FR.append(cur); cur = [k]
    else: cur.append(k)
FR.append(cur)
print('FRAMINGS', len(FR))
SAMPLES = {}
def sample(fr):
    f0, f1 = fr[0][0], fr[-1][0]
    fs = sorted(set([f0, f1] + list(range(f0, f1, 6)) + [k[0] for k in fr]))
    out = []
    for f in fs:
        # find the key segment containing f, blend the two key lambdas evaluated at f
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
print('SAMPLED')
# key: per framing PCHIP over samples, handheld drift, whip swing at the joins
rng = random.Random(77)
prev_e = None; JOINS = []
for i, smp in enumerate(ALL):
    f0, f1 = smp[0][0], smp[-1][0]
    xs = [s[0] for s in smp]
    if len(xs) < 2: xs = [xs[0], xs[0] + 1]; smp = [smp[0], smp[0]]
    cl = [pchip(xs, [s[1][j] for s in smp]) for j in range(3)]; ct = [pchip(xs, [s[2][j] for s in smp]) for j in range(3)]
    cL = pchip(xs, [s[3] for s in smp]); cF = pchip(xs, [s[4] for s in smp])
    swing_out = rng.choice((-1, 1)) * math.radians(24); swing_in = -swing_out
    PORTAL = any(abs(f1 - p) <= 4 for p in (316, 703, 1630, 1815, 1955, 2090, 2502, 5955, 6005))
    PORTAL_IN = any(abs(f0 - 1 - p) <= 4 for p in (316, 703, 1630, 1815, 1955, 2090, 2502, 5955, 6005))
    for f in range(f0, f1 + 1):
        loc = V([c(f) for c in cl]); tgt = V([c(f) for c in ct])
        # handheld drift (tiny), so no framing is ever frozen
        loc += V((0.004 * math.sin(f * 0.11 + i), 0.004 * math.sin(f * 0.07 + 2 * i), 0.003 * math.sin(f * 0.13 + i)))
        d = (tgt - loc); q = d.to_track_quat('-Z', 'Y')
        sw = 0.0
        if i + 1 < len(ALL) and f > f1 - 5 and not PORTAL: sw = swing_out * ((f - (f1 - 5)) / 5.0) ** 2
        if i > 0 and f < f0 + 6 and not PORTAL_IN: sw = swing_in * (1 - (f - f0) / 6.0) ** 2
        if sw: q = Quaternion((0, 0, 1), sw) @ q
        e = q.to_euler()
        if prev_e is not None: e.make_compatible(prev_e)
        prev_e = e
        CAM.location = loc; CAM.rotation_euler = e; camd.lens = cL(f)
        fs_ = cF(f)
        if d.length < 0.6 and cL(f) >= 30: fs_ = max(fs_, 14.0)      # prop / screen close-ups stay readable
        camd.dof.focus_distance = max(0.08, d.length); camd.dof.aperture_fstop = max(2.0, min(22.0, fs_))
        CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_euler', frame=f)
        camd.keyframe_insert('lens', frame=f); camd.dof.keyframe_insert('focus_distance', frame=f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
    JOINS.append(f1)
for idb in (CAM, camd):
    for fc in iter_fcurves(idb.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT' if int(round(k.co.x)) in JOINS else 'LINEAR'
sc['joins'] = JOINS
print('CAM_DONE', len(JOINS))
