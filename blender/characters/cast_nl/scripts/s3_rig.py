"""Stage 3 (cast v2): real-scale, landmark detection, Mixamo-named skeleton, bone-heat skinning with part gating.
args: s2.blend out.blend PREFIX config.json"""
import bpy, bmesh, sys, json, math, time, numpy as np
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT, P, CFG = a[:4]
cfg = json.load(open(CFG))
bpy.ops.wm.open_mainfile(filepath=SRC)
T = time.time()
def log(*x): print('[s3 %.0fs]' % (time.time() - T), *x, flush=True)
sc = bpy.context.scene
if P + '_HI' in bpy.data.objects:
    hm = bpy.data.objects[P + '_HI'].data; bpy.data.objects.remove(bpy.data.objects[P + '_HI']); bpy.data.meshes.remove(hm)
lo = bpy.data.objects[P + '_Body']; me = lo.data
n = len(me.vertices)
co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
ZMIN = float(co[:, 2].min()); S = cfg['height'] / (co[:, 2].max() - ZMIN)
M = Matrix.Scale(S, 4) @ Matrix.Translation((0, 0, -ZMIN))
for ob in [o for o in bpy.data.objects if o.type == 'MESH']:
    ob.data.transform(M, shape_keys=True); ob.data.update()
    if ob.name.startswith(P + '_Eye_'): ob.data.use_auto_texspace = True
co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
H = co[:, 2].max(); log('scaled x%.4f, height %.3f' % (S, H))
# vertex labels from faces
fl = np.empty(len(me.polygons), np.int32); me.attributes['part'].data.foreach_get('value', fl)
pv = np.empty(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', pv)
lp = np.repeat(fl, [p.loop_total for p in me.polygons])
NL = fl.max() + 1
cnt = np.zeros((n, NL)); np.add.at(cnt, (pv, lp), 1); vl = cnt.argmax(1)
ed = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
SEM = cfg['parts']
def sel(*names):
    ids = [i for nm in names for i in SEM.get(nm, [])]; return np.isin(vl, ids)
def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def cen(m): return co[m].mean(0)
# ---------------- landmarks ----------------
J = {}
legs = {'L': sel('legL'), 'R': sel('legR')}
feet = {'L': sel('footL'), 'R': sel('footR')}
torso = sel('shirt')
# crotch: lowest trouser vertex near the midline (between the legs)
tr = legs['L'] | legs['R']
zc = None; seen_ = False
for z_ in np.arange(0.60 * H, 0.38 * H, -0.002 * H):
    m = tr & (np.abs(co[:, 1]) < 0.006 * H) & (np.abs(co[:, 2] - z_) < 0.0015 * H)
    if m.sum() > 3: seen_ = True
    elif seen_: zc = z_; break
zc = float(np.clip(zc if zc is not None else 0.46 * H, 0.42 * H, 0.50 * H)); log('crotch z %.3f (%.3f H)' % (zc, zc / H))
hipz = max(zc + cfg.get("hip_above_crotch", 0.05) * H, cfg.get("hip_min", 0.505) * H)
for s, sg in (('L', 1), ('R', -1)):
    m = legs[s] & (np.abs(co[:, 2] - (zc - 0.03 * H)) < 0.01 * H); c = cen(m)
    J['UpLeg' + s] = np.array([c[0], c[1] * 0.92, hipz])
    kz = cfg.get('knee', 0.285) * H
    m = legs[s] & (np.abs(co[:, 2] - kz) < 0.012 * H); c = cen(m)
    xr = co[m, 0]; J['Leg' + s] = np.array([c[0] + 0.1 * (xr.max() - xr.min()), c[1], kz])
    az = cfg.get('ankle', 0.045) * H
    m = legs[s] & (np.abs(co[:, 2] - 0.10 * H) < 0.012 * H); c = cen(m)
    ft = feet[s]; fx = co[ft, 0]
    xh, xt = fx.min(), fx.max()
    J['Foot' + s] = np.array([xh + 0.25 * (xt - xh), c[1], az])
    bx = xh + 0.72 * (xt - xh); m = ft & (np.abs(co[:, 0] - bx) < 0.01 * H)
    J['ToeBase' + s] = np.array([bx, co[m, 1].mean(), 0.022 * H])
    m = ft & (co[:, 0] > xt - 0.015 * H)
    J['Toe_End' + s] = np.array([xt, co[m, 1].mean(), 0.018 * H])
def slab(z, msk, w=0.008):
    m = msk & (np.abs(co[:, 2] - z) < w * H) & (np.abs(co[:, 1]) < 0.12 * H); return co[m]
def spine_pt(z, frac):
    p = slab(z, torso | tr); return np.array([p[:, 0].min() + frac * (p[:, 0].max() - p[:, 0].min()), 0.0, z])
hz = hipz + 0.012 * H
J['Hips'] = spine_pt(hz, 0.45)
neckz = cfg.get('neck', 0.825) * H
sp = [hz + f * (neckz - hz) for f in (0.20, 0.45, 0.72)]
J['Spine'] = spine_pt(sp[0], 0.40); J['Spine1'] = spine_pt(sp[1], 0.38); J['Spine2'] = spine_pt(sp[2], 0.40)
headm = sel('head')
def neck_pt(z):
    m = headm & (np.abs(co[:, 2] - z) < 0.006 * H) & (np.abs(co[:, 1]) < 0.05 * H); p = co[m]
    if len(p) < 20:   # neck hidden by a scarf/collar: centre of everything at that height near the midline
        m = (np.abs(co[:, 2] - z) < 0.006 * H) & (np.abs(co[:, 1]) < 0.05 * H); p = co[m]
    return np.array([0.5 * (p[:, 0].min() + p[:, 0].max()), 0.0, z])
J['Neck'] = neck_pt(neckz + 0.01 * H); J['Neck'][2] = neckz
hjz = cfg.get('headjoint', 0.885) * H
J['Head'] = neck_pt(hjz - 0.01 * H); J['Head'][2] = hjz
J['HeadTop_End'] = np.array([J['Head'][0], 0.0, H])
# arms
hands = {'L': sel('handL'), 'R': sel('handR')}; arms = {'L': sel('armL'), 'R': sel('armR')}
HF = {}
for s, sg in (('L', 1), ('R', -1)):
    hm_, am_ = hands[s], arms[s]
    if not hm_.any():  # hand fused into the arm part: split at the narrowest section near the far end
        raise SystemExit('hand part missing for ' + s)
    # wrist = centroid of hand verts adjacent to arm verts
    bnd = (hm_[ed[:, 0]] & am_[ed[:, 1]]) | (am_[ed[:, 0]] & hm_[ed[:, 1]])
    W = co[np.unique(ed[bnd].ravel())].mean(0)
    Hp = co[hm_]; d = np.linalg.norm(Hp - W, axis=1); L = d.max(); tip = Hp[d.argmax()]
    u = (tip - W) / L
    C = Hp - Hp.mean(0); ev, evec = np.linalg.eigh(C.T @ C); nrm = evec[:, 0]
    v = np.cross(nrm, u); v /= np.linalg.norm(v)
    if v[0] < 0: v = -v
    nrm = np.cross(u, v)
    s_ = (Hp - W) @ u; r_ = (Hp - W) @ v; h_ = (Hp - W) @ nrm
    HF[s] = dict(W=W, u=u, v=v, n=nrm, L=L)
    def P3(si, ri, hi): return W + u * si + v * ri + nrm * hi
    # fingers: geodesic distance from the wrist ring over the hand surface; past the webs each finger is its own branch
    import heapq
    hidx = np.nonzero(hm_)[0]; loc = -np.ones(n, np.int64); loc[hidx] = np.arange(len(hidx))
    he = ed[hm_[ed[:, 0]] & hm_[ed[:, 1]]]
    nbr = [[] for _ in hidx]
    for a_, b_ in he:
        w_ = float(np.linalg.norm(co[a_] - co[b_])); nbr[loc[a_]].append((loc[b_], w_)); nbr[loc[b_]].append((loc[a_], w_))
    src = np.unique(ed[bnd].ravel()); src = src[hm_[src]]
    gd = np.full(len(hidx), 1e9); pq = []
    for s0 in src: gd[loc[s0]] = 0; pq.append((0.0, int(loc[s0])))
    heapq.heapify(pq)
    while pq:
        d0, i0 = heapq.heappop(pq)
        if d0 > gd[i0]: continue
        for j0, w_ in nbr[i0]:
            if d0 + w_ < gd[j0]: gd[j0] = d0 + w_; heapq.heappush(pq, (d0 + w_, j0))
    def comps_above(dc):
        on = gd > dc; lab_ = -np.ones(len(hidx), np.int64); out = []
        for st in np.nonzero(on)[0]:
            if lab_[st] >= 0: continue
            stack = [st]; lab_[st] = len(out); mem = []
            while stack:
                x_ = stack.pop(); mem.append(x_)
                for y_, _ in nbr[x_]:
                    if on[y_] and lab_[y_] < 0: lab_[y_] = len(out); stack.append(y_)
            out.append(np.array(mem))
        return [c for c in out if len(c) > 25]
    gmax = gd[gd < 1e8].max(); chosen = None; seq = []
    for dc in np.linspace(0.95 * gmax, 0.25 * gmax, 120):
        cs = comps_above(dc); seq.append(len(cs))
        if len(cs) == 5: chosen = (dc, cs)
        elif chosen is not None and len(cs) < 5: break
    log(s, 'branch counts', seq)
    TPL = cfg.get('hand_template')
    if chosen is None and TPL:
        Hv = co[hidx]
        tj = json.load(open(TPL)); hf_ = tj['HF_' + s]; Wt_, ut_, vt_, nt_, Lt_ = [np.array(hf_[k]) for k in ('W', 'u', 'v', 'n')] + [hf_['L']]
        Hv = co[hidx]
        def mapt(p):
            p = np.array(p) - Wt_
            return W + L * (u * (p @ ut_) / Lt_ + v * (p @ vt_) / Lt_ + nrm * (p @ nt_) / Lt_)
        for fn in ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky'):
            chain_ = [mapt(tj['Hand%s%d%s' % (fn, k, s)]) for k in range(1, 5)]
            for k in range(4):
                q = chain_[k]
                axv_ = (chain_[min(k + 1, 3)] - chain_[max(k - 1, 0)]); axv_ /= np.linalg.norm(axv_)
                m_ = np.linalg.norm(Hv - q, axis=1) < 0.04 * L
                if m_.sum() > 5:
                    dlt = Hv[m_].mean(0) - q; dlt -= (dlt @ axv_) * axv_; q = q + dlt
                J['Hand%s%d%s' % (fn, k + 1, s)] = q
        log(s, 'fingers from the main-hand template (fused source fingers)')
        cs = []; order = []
    elif chosen is None:
        raise SystemExit('finger branches not found for ' + s)
    else:
        dc, cs = chosen
    Hv = co[hidx]
    rmean = [float(((Hv[c] - W) @ v).mean()) for c in cs]
    if cs: order = np.argsort(rmean)  # ascending r: pinky ... index, thumb
    names = ['Pinky', 'Ring', 'Middle', 'Index', 'Thumb']
    for k_, ci in enumerate(order):
        c = cs[ci]; fn = names[k_]; gc = gd[c]
        tipi = c[gc.argmax()]; tipP = Hv[tipi]; g0 = gc.min(); g1 = gc.max(); Lc = g1 - g0
        def ring(gt, wdt=0.02 * L):
            m = np.abs(gc - gt) < wdt
            return Hv[c[m]].mean(0) if m.sum() > 3 else None
        base = ring(g0 + 0.04 * L, 0.025 * L)
        axv = tipP - base; axv /= np.linalg.norm(axv)
        if fn != 'Thumb':
            mcp = base - axv * 0.075 * L
            fl_ = np.linalg.norm(tipP - mcp)
            pip = ring(g0 + (0.48 * fl_ - 0.075 * L)); dip = ring(g0 + (0.78 * fl_ - 0.075 * L))
            pts = [mcp, pip if pip is not None else mcp + axv * 0.48 * fl_, dip if dip is not None else mcp + axv * 0.78 * fl_, tipP]
        else:
            Tl = tipP - W; st_, rt_ = Tl @ u, Tl @ v
            Hs = (Hv - W) @ u; Hr = (Hv - W) @ v; Hh = (Hv - W) @ nrm
            m = np.abs(Hs - 0.17 * L) < 0.03 * L
            cmc = W + u * 0.17 * L + v * (0.42 * rt_) + nrm * (0.5 * (Hh[m].min() + Hh[m].max()))
            def sect(p, rad=0.035 * L):
                d_ = Hv - p; m_ = (np.linalg.norm(d_, axis=1) < rad) & (Hr > ((p - W) @ v) - 0.02 * L)
                return Hv[m_].mean(0) if m_.sum() > 5 else p
            mcp = sect(cmc + 0.45 * (tipP - cmc)); ip = sect(cmc + 0.74 * (tipP - cmc), 0.03 * L)
            pts = [cmc, mcp, ip, tipP]
        for k, p in enumerate(pts): J['Hand%s%d%s' % (fn, k + 1, s)] = np.array(p)
    # pinky knuckle from the knuckle row (its branch only separates near the tip)
    Hv = co[hidx]
    m1, r1 = J['HandMiddle1' + s], J['HandRing1' + s]
    pm = r1 + (r1 - m1) - u * 0.035 * L
    tipP = J['HandPinky4' + s]
    if np.linalg.norm(tipP - pm) > 0.25 * L:
        chain_ = [pm + f * (tipP - pm) for f in (0.0, 0.48, 0.78)]
        axv_ = (tipP - pm) / np.linalg.norm(tipP - pm)
        for k, q in enumerate(chain_):
            m_ = np.linalg.norm(Hv - q, axis=1) < 0.04 * L
            if m_.sum() > 5:
                dlt = Hv[m_].mean(0) - q; dlt -= (dlt @ axv_) * axv_; q = q + dlt
            J['HandPinky%d%s' % (k + 1, s)] = q
    J['Hand' + s] = W
    # elbow + shoulder: line through the wrist and the sleeve-hem centroid
    shirt = torso
    hem = (am_[ed[:, 0]] & shirt[ed[:, 1]]) | (shirt[ed[:, 0]] & am_[ed[:, 1]])
    Hc = co[np.unique(ed[hem].ravel())].mean(0)
    dirv = (Hc - W) / np.linalg.norm(Hc - W)
    ring_ = co[np.unique(ed[hem].ravel())]; rA = float(np.linalg.norm(ring_ - Hc, axis=1).mean())
    Sz = cfg.get('shoulder', 0.80) * H
    m = shirt & (np.abs(co[:, 2] - Sz) < 0.01 * H) & (co[:, 1] * sg > 0)
    yout = np.abs(co[m, 1]).max()
    Sy = sg * (yout - rA * cfg.get('shoulder_in', 1.0))
    if cfg.get('shoulder_y') == 'auto':                        # seam-labelled sleeves: 30% across the sleeve at shoulder height
        mm_ = am_ & (np.abs(co[:, 2] - Sz) < 0.02 * H); yy_ = np.abs(co[mm_, 1])
        Sy = sg * (yy_.min() + cfg.get('shoulder_frac', 0.30) * (yy_.max() - yy_.min())); log(s, 'auto shoulder y %.3f (sleeve %.3f..%.3f)' % (Sy, yy_.min(), yy_.max()))
    elif 'shoulder_y' in cfg: Sy = sg * cfg['shoulder_y']      # absolute (metres)
    m = (shirt | am_) & (np.abs(co[:, 1] - Sy) < 0.015 * H) & (np.abs(co[:, 2] - Sz) < 0.02 * H)
    best = np.array([0.5 * (co[m, 0].min() + co[m, 0].max()), Sy, Sz])
    Sh = best
    J['Arm' + s] = Sh
    # elbow: centroid of the arm slab perpendicular to the shoulder->wrist line at the elbow ratio
    ax_ = W - Sh; La = np.linalg.norm(ax_); axn = ax_ / La
    te = cfg.get('elbow', 0.53); pe = Sh + ax_ * te
    m = am_ & (np.abs((co - pe) @ axn) < 0.012 * H); ce = co[m].mean(0)
    J['ForeArm' + s] = ce
    # clavicle
    J['Shoulder' + s] = np.array([J['Spine2'][0] + 0.03 * H, sg * 0.022 * H, neckz - 0.025 * H])
    log(s, 'wrist', W.round(3), 'hem', Hc.round(3), 'shoulder', Sh.round(3), 'elbow', ce.round(3), 'arm len', round(La, 3))
for k, v in J.items(): J[k] = np.asarray(v, float)
# ---------------- armature ----------------
R = 'mixamorig:'
def nm(base, s=''):
    side = {'L': 'Left', 'R': 'Right', '': ''}[s]
    return R + side + base
armd = bpy.data.armatures.new(P + '_Rig'); arm = bpy.data.objects.new(P + '_Rig', armd); sc.collection.objects.link(arm)
arm['model_scale'] = S; arm['model_zmin'] = ZMIN
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
eb = armd.edit_bones
def mk(name, head, tail, parent=None, deform=True, conn=False, roll_vec=None):
    b = eb.new(name); b.head = Vector(head); b.tail = Vector(tail)
    if parent: b.parent = eb[parent]; b.use_connect = conn
    b.use_deform = deform
    if roll_vec is not None: b.align_roll(Vector(roll_vec))
    return b
X = (1, 0, 0)
mk(nm('Hips'), J['Hips'], J['Spine'], roll_vec=X)
mk(nm('Spine'), J['Spine'], J['Spine1'], nm('Hips'), roll_vec=X)
mk(nm('Spine1'), J['Spine1'], J['Spine2'], nm('Spine'), roll_vec=X)
mk(nm('Spine2'), J['Spine2'], J['Neck'], nm('Spine1'), roll_vec=X)
mk(nm('Neck'), J['Neck'], J['Head'], nm('Spine2'), roll_vec=X)
mk(nm('Head'), J['Head'], J['HeadTop_End'], nm('Neck'), roll_vec=X)
for s in ('L', 'R'):
    mk(nm('UpLeg', s), J['UpLeg' + s], J['Leg' + s], nm('Hips'), roll_vec=X)
    mk(nm('Leg', s), J['Leg' + s], J['Foot' + s], nm('UpLeg', s), roll_vec=X)
    mk(nm('Foot', s), J['Foot' + s], J['ToeBase' + s], nm('Leg', s), roll_vec=(0, 0, 1))
    mk(nm('ToeBase', s), J['ToeBase' + s], J['Toe_End' + s], nm('Foot', s), roll_vec=(0, 0, 1))
    mk(nm('Shoulder', s), J['Shoulder' + s], J['Arm' + s], nm('Spine2'), roll_vec=(0, 0, 1))
    hf = HF[s]
    mk(nm('Arm', s), J['Arm' + s], J['ForeArm' + s], nm('Shoulder', s), roll_vec=hf['n'])
    mk(nm('ForeArm', s), J['ForeArm' + s], J['Hand' + s], nm('Arm', s), roll_vec=hf['n'])
    mk(nm('Hand', s), J['Hand' + s], J['HandMiddle1' + s], nm('ForeArm', s), roll_vec=hf['n'])
    for fn in ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky'):
        for k in range(1, 4):
            par = nm('Hand', s) if k == 1 else nm('Hand%s%d' % (fn, k - 1), s)
            rv = hf['n'] if fn != 'Thumb' else hf['u']
            mk(nm('Hand%s%d' % (fn, k), s), J['Hand%s%d%s' % (fn, k, s)], J['Hand%s%d%s' % (fn, k + 1, s)], par, conn=(k > 1), roll_vec=rv)
bpy.ops.object.mode_set(mode='OBJECT')
for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'
log('bones', len(armd.bones))
jd = {k: v.tolist() for k, v in J.items()}
for s_ in HF: jd['HF_' + s_] = {k: (v.tolist() if hasattr(v, 'tolist') else v) for k, v in HF[s_].items()}
json.dump(jd, open(OUT.replace('.blend', '_joints.json'), 'w'), indent=1)
# ---------------- skinning: bone heat ----------------
HEATSRC = a[4] if len(a) > 4 else None
if HEATSRC:
    with bpy.data.libraries.load(HEATSRC) as (dfrom, dto): dto.objects = [P + '_Body']
    tmp = dto.objects[0]; tmp.name = 'heat_tmp'; tmpme = tmp.data; sc.collection.objects.link(tmp)
    tmpme.transform(M); tmp.data.update()
else:
    tmpme = me.copy(); tmp = bpy.data.objects.new('heat_tmp', tmpme); sc.collection.objects.link(tmp)
if tmpme.shape_keys:
    bpy.context.view_layer.objects.active = tmp; tmp.select_set(True); bpy.ops.object.shape_key_remove(all=True)
for md_ in list(tmp.modifiers): tmp.modifiers.remove(md_)
tmp.vertex_groups.clear()
bpy.ops.object.select_all(action='DESELECT'); tmp.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
t = time.time(); bpy.ops.object.parent_set(type='ARMATURE_AUTO'); log('heat %.0fs' % (time.time() - t))
names = [b.name for b in armd.bones if b.use_deform]
nt_ = len(tmpme.vertices); Wtmp = np.zeros((nt_, len(names)))
gidx = {tmp.vertex_groups[nm_].index: j for j, nm_ in enumerate(names) if nm_ in tmp.vertex_groups}
for v in tmpme.vertices:
    for g in v.groups:
        j = gidx.get(g.group)
        if j is not None: Wtmp[v.index, j] = g.weight
if HEATSRC:
    from mathutils.kdtree import KDTree
    tc_ = np.empty(nt_ * 3); tmpme.vertices.foreach_get('co', tc_); tc_ = tc_.reshape(-1, 3)
    kd = KDTree(nt_)
    for i_, p_ in enumerate(tc_): kd.insert(p_, i_)
    kd.balance()
    Wt = np.zeros((n, len(names)))
    for i_ in range(n):
        res_ = kd.find_n(co[i_], 3); ids = [r_[1] for r_ in res_]; ds = np.array([r_[2] for r_ in res_]) + 1e-6
        ww = 1 / ds; Wt[i_] = (Wtmp[ids] * ww[:, None]).sum(0) / ww.sum()
else:
    Wt = Wtmp
bpy.data.objects.remove(tmp); bpy.data.meshes.remove(tmpme)
lo.parent = arm; lo.matrix_parent_inverse.identity()
md = lo.modifiers.new('Armature', 'ARMATURE'); md.object = arm; lo.modifiers.move(len(lo.modifiers) - 1, 0)
log('heat zero-weight verts', int((Wt.sum(1) < 1e-4).sum()))
# ---------------- gating by part ----------------
bi = {nm_: j for j, nm_ in enumerate(names)}
def chain(s, kind):
    if kind == 'arm': return [nm(b, s) for b in ('Shoulder', 'Arm', 'ForeArm')]
    if kind == 'hand': return [nm('ForeArm', s), nm('Hand', s)] + [nm('Hand%s%d' % (f, k), s) for f in ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky') for k in (1, 2, 3)]
    if kind == 'leg': return [nm('Hips'), nm('Spine'), nm('UpLeg', s), nm('Leg', s), nm('Foot', s)]
    if kind == 'foot': return [nm('Leg', s), nm('Foot', s), nm('ToeBase', s)]
gate = {}
spine_all = [nm(b) for b in ('Hips', 'Spine', 'Spine1', 'Spine2', 'Neck')]
for s in ('L', 'R'):
    gate['arm' + s] = chain(s, 'arm') + [nm('Spine2')]
    gate['hand' + s] = chain(s, 'hand')
    gate['leg' + s] = chain(s, 'leg')
    gate['foot' + s] = chain(s, 'foot')
gate['head'] = [nm('Head'), nm('Neck'), nm('Spine2'), nm('ShoulderL'.replace('L', ''), 'L'), nm('Shoulder', 'R')]
gate['hair'] = [nm('Head')]
gate['shirt'] = spine_all + [nm(b, s) for s in ('L', 'R') for b in ('Shoulder', 'Arm', 'UpLeg')]
for k in ('glasses',): gate[k] = [nm('Head')]
allowed = np.zeros_like(Wt, bool)
for part, ids in SEM.items():
    m = np.isin(vl, ids)
    if part not in gate: allowed[m] = True; continue
    cols = [bi[b] for b in gate[part] if b in bi]
    allowed[np.ix_(np.nonzero(m)[0], cols)] = True
unl = ~np.isin(vl, [i for ids in SEM.values() for i in ids]); allowed[unl] = True
# segment-distance fallback for verts that lose all weight
seg = {nm_: (np.array(armd.bones[nm_].head_local), np.array(armd.bones[nm_].tail_local)) for nm_ in names}
def segd(nm_):
    a_, b_ = seg[nm_]; d = b_ - a_; t = np.clip(((co - a_) @ d) / (d @ d), 0, 1); return np.linalg.norm(co - (a_ + np.outer(t, d)), axis=1)
Wt = Wt * allowed
z = Wt.sum(1) < 1e-4
if z.any():
    D = np.stack([np.where(allowed[:, j], segd(nm_), 1e9) for j, nm_ in enumerate(names)], 1)
    jj = D[z].argmin(1); Wt[np.nonzero(z)[0], jj] = 1.0
log('verts given nearest allowed bone', int(z.sum()))
# hair + head top: rigid head; head part below the jaw blends into neck via heat (kept)
hm = sel('hair') | sel('glasses'); Wt[hm] = 0; Wt[hm, bi[nm('Head')]] = 1
Wt /= np.maximum(Wt.sum(1, keepdims=True), 1e-9)
np.save(OUT.replace('.blend', '_W.npy'), Wt.astype(np.float32))
json.dump(names, open(OUT.replace('.blend', '_Wnames.json'), 'w'))
for j, nm_ in enumerate(names):
    g = lo.vertex_groups.get(nm_) or lo.vertex_groups.new(name=nm_)
    g.remove(list(range(n)))
    nz = np.nonzero(Wt[:, j] > 0.002)[0]
    for val in np.unique(np.round(Wt[nz, j], 3)):
        g.add(nz[np.round(Wt[nz, j], 3) == val].tolist(), float(val), 'REPLACE')
va = me.attributes.get('vpart') or me.attributes.new('vpart', 'INT', 'POINT'); va.data.foreach_set('value', vl.astype(np.int32))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
log('saved', OUT)
