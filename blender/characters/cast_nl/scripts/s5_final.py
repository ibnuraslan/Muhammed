"""Stage 5 (cast v2): weight refinement (twist split, sleeve ownership, shoulders), twist/clavicle helpers, shoulder
correctives, face bones (Jaw + Jaw_viseme driver, eye bones), mouth/eye object binding, split into swappable objects
(Body / Shirt / Trousers / Footwear / Hair / Glasses), shirt-swap material, Corrective Smooth, pack + save.
args: s3.blend out.blend PREFIX char.json"""
import bpy, bmesh, sys, json, math, time, numpy as np
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT, P, CFG = a[:4]; cfg = json.load(open(CFG))
bpy.ops.wm.open_mainfile(filepath=SRC)
T = time.time()
def log(*x): print('[s5 %.0fs]' % (time.time() - T), *x, flush=True)
sc = bpy.context.scene
lo = bpy.data.objects[P + '_Body']; arm = bpy.data.objects[P + '_Rig']; me = lo.data; armd = arm.data
S = arm['model_scale']; ZMIN = arm['model_zmin']
R = 'mixamorig:'
def nm(base, s=''): return R + {'L': 'Left', 'R': 'Right', '': ''}[s] + base
def ss(e0, e1, x):
    t = np.clip((np.asarray(x, float) - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
n = len(me.vertices)
co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
ed = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
vl = np.empty(n, np.int32); me.attributes['vpart'].data.foreach_get('value', vl)
SEM = cfg['parts']
def sel(*names): return np.isin(vl, [i for k in names for i in SEM.get(k, [])])
H = co[:, 2].max()
# ---------------- forearm / upper-arm seam ridge (Tripo zipper): Taubin smoothing on the arm skin ----------------
armreg = sel('handL', 'handR') if cfg.get('sleeve_arms') else sel('armL', 'armR', 'handL', 'handR')
for s_ in ('L', 'R'):   # keep the fingers out: only the hand verts close to the wrist
    hm_ = sel('hand' + s_); wr = co[sel('hand' + s_)].mean(0)
deg = np.bincount(ed.ravel(), minlength=n).astype(float)
def lap(c):
    s2 = np.zeros((n, 3)); np.add.at(s2, ed[:, 0], c[ed[:, 1]]); np.add.at(s2, ed[:, 1], c[ed[:, 0]]); return s2 / np.maximum(deg, 1)[:, None] - c
el = np.linalg.norm(co[ed[:, 0]] - co[ed[:, 1]], axis=1); ml = np.zeros(n); np.add.at(ml, ed[:, 0], el); np.add.at(ml, ed[:, 1], el); ml /= np.maximum(deg, 1)
finger_free = np.ones(n, bool)
for s_ in ('L', 'R'):
    hw = np.array(armd.bones[nm('Hand', s_)].head_local)
    finger_free &= ~(sel('hand' + s_) & (np.linalg.norm(co - hw, axis=1) > 0.06))
region = armreg & finger_free
rr = np.linalg.norm(lap(co), axis=1) / np.maximum(ml, 1e-9)
m_ = region & (rr > cfg.get('ridge_thr', 0.20))
for _ in range(3):
    nb = m_[ed[:, 0]] | m_[ed[:, 1]]; m_[ed[nb].ravel()] = True
m_ &= region
wr_ = m_.astype(float)
for _ in range(2):
    s2 = np.zeros(n); np.add.at(s2, ed[:, 0], wr_[ed[:, 1]]); np.add.at(s2, ed[:, 1], wr_[ed[:, 0]]); wr_ = np.maximum(wr_, 0.5 * s2 / np.maximum(deg, 1))
wr_ *= region
c2 = co.copy()
for _ in range(30):
    c2 = c2 + 0.55 * wr_[:, None] * lap(c2); c2 = c2 - 0.58 * wr_[:, None] * lap(c2)
# a light overall pass on the whole arm skin removes the remaining micro-relief
reg_f = region.astype(float) * 0.5
for _ in range(10):
    c2 = c2 + 0.5 * reg_f[:, None] * lap(c2); c2 = c2 - 0.53 * reg_f[:, None] * lap(c2)
dlt = c2 - co
for kb in me.shape_keys.key_blocks:
    k_ = np.empty(n * 3); kb.data.foreach_get('co', k_); kb.data.foreach_set('co', (k_.reshape(-1, 3) + dlt).ravel())
me.vertices.foreach_set('co', c2.ravel()); me.update(); co = c2
am_ = me.attributes.get('armskin') or me.attributes.new('armskin', 'FLOAT', 'POINT'); am_.data.foreach_set('value', region.astype(np.float32))
log('arm seam ridge smoothed verts', int((wr_ > 0).sum()), 'arm skin verts', int(region.sum()))
# ---------------- bones: twist, swing, clavicle-raise, jaw, eyes ----------------
info = json.loads(lo['face_info'])
def toreal(p): return Vector((p[0] * S, p[1] * S, (p[2] - ZMIN) * S))
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); eb = armd.edit_bones
for s in ('L', 'R'):
    up = eb[nm('Arm', s)]; fa = eb[nm('ForeArm', s)]
    b = eb.new(nm('ArmTwist', s)); b.head = up.head; b.tail = up.head.lerp(up.tail, 0.5); b.roll = up.roll; b.parent = up; b.use_deform = True
    b = eb.new(nm('ForeArmTwist', s)); b.head = fa.head.lerp(fa.tail, 0.5); b.tail = fa.tail; b.roll = fa.roll; b.parent = fa; b.use_deform = True
    b = eb.new(nm('ArmSwing', s)); b.head = up.head; b.tail = up.tail; b.roll = up.roll; b.parent = eb[nm('Shoulder', s)]; b.use_deform = False
    cl = eb[nm('Shoulder', s)]
    b = eb.new(nm('ShoulderRaise', s)); b.head = cl.head; b.tail = cl.tail; b.roll = cl.roll; b.parent = cl.parent; b.use_deform = False
hd = eb[nm('Head')]
PIV = toreal(info['jaw_pivot']); K = info['K']
jb = eb.new(nm('Jaw')); jb.head = PIV; jb.tail = PIV + Vector((0.036, 0, -0.022)) * S * K / 1.45; jb.parent = hd; jb.use_deform = True; jb.align_roll(Vector((0, 1, 0)))
hb = eb.new(nm('JawViseme')); hb.head = jb.head; hb.tail = jb.tail; hb.roll = jb.roll; hb.parent = hd; hb.use_deform = False
for s in ('L', 'R'):
    c = toreal(info['eye_' + s])
    b = eb.new(nm('Eye', s)); b.head = c; b.tail = c + Vector((0.015, 0, 0)); b.parent = hd; b.use_deform = True; b.align_roll(Vector((0, 0, 1)))
bpy.ops.object.mode_set(mode='OBJECT')
for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'
for s in ('L', 'R'):
    for nn_ in ('ArmTwist', 'ForeArmTwist'): lo.vertex_groups.new(name=nm(nn_, s))
lo.vertex_groups.new(name=nm('Jaw'))
# ---------------- weights ----------------
names = [g.name for g in lo.vertex_groups]; gi = {x: i for i, x in enumerate(names)}
W = np.zeros((n, len(names)), np.float64)
for v in me.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
B = armd.bones
def Hd(x): return np.array(B[x].head_local)
def smooth_cols(cols, region, iters, lam=0.5):
    idx = [gi[c] for c in cols]; sub = W[:, idx].copy()
    deg = np.zeros(n); np.add.at(deg, ed[:, 0], 1); np.add.at(deg, ed[:, 1], 1)
    for _ in range(iters):
        acc = np.zeros_like(sub); np.add.at(acc, ed[:, 0], sub[ed[:, 1]]); np.add.at(acc, ed[:, 1], sub[ed[:, 0]])
        sub = np.where(region[:, None] > 0, sub + lam * region[:, None] * (acc / np.maximum(deg, 1)[:, None] - sub), sub)
    W[:, idx] = sub
def seg_t(p, a_, b_):
    d = b_ - a_; return np.clip(((p - a_) @ d) / (d @ d), -0.5, 1.5)
# re-gate by the final vertex labels (s4 splits change ownership after s3 skinned): hands/arms/legs keep only their chain
def _chain(kind, s_):
    if kind == 'hand': return [nm('ForeArm', s_), nm('Hand', s_)] + [nm('Hand%s%d' % (f, k), s_) for f in ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky') for k in (1, 2, 3)]
    if kind == 'arm': return [nm('Shoulder', s_), nm('Arm', s_), nm('ForeArm', s_), nm('Hand', s_), nm('Spine2')]
    if kind == 'leg': return [nm('Hips'), nm('Spine'), nm('UpLeg', s_), nm('Leg', s_), nm('Foot', s_)]
for s_ in ('L', 'R'):
    for kind in ('hand', 'arm', 'leg'):
        rows = np.nonzero(sel(kind + s_))[0]
        if not len(rows): continue
        keep = [gi[c] for c in _chain(kind, s_) if c in gi]
        mask = np.zeros(len(names), bool); mask[keep] = True
        sub = W[rows]; bad = sub[:, ~mask].sum(1); sub[:, ~mask] = 0
        z_ = sub.sum(1) < 1e-4
        if z_.any():
            tgt = gi[nm('Hand', s_)] if kind == 'hand' else gi[nm('ForeArm', s_)] if kind == 'arm' else gi[nm('UpLeg', s_)]
            sub[z_, tgt] = 1.0
        W[rows] = sub
        log('regate', kind + s_, 'rows', len(rows), 'with foreign weight', int((bad > 1e-3).sum()), 'emptied', int(z_.sum()))
# face above the neck: Head (and the jaw field later) only, never the spine/shoulders/neck
hzs = Hd(nm('Neck'))[2] + cfg.get('chin_split_above_neck', 0.05)
fz = ss(hzs - 0.025, hzs + 0.03, co[:, 2])
rows = np.nonzero(sel('head') & (fz > 0))[0]
oth = [j for j in range(len(names)) if j != gi[nm('Head')]]
mv = W[np.ix_(rows, oth)].sum(1) * fz[rows]; W[np.ix_(rows, oth)] *= (1 - fz[rows])[:, None]; W[rows, gi[nm('Head')]] += mv
log('regate face above neck: rows', len(rows), 'with non-head weight', int((mv > 1e-3).sum()))
# torso garment: never forearm / hand / finger weights
rows = np.nonzero(sel('shirt'))[0]
badc = [gi[x] for x in names if any(t in x for t in ('ForeArm', 'Hand'))]
lost = W[np.ix_(rows, badc)].sum(1); W[np.ix_(rows, badc)] = 0
W[rows, gi[nm('Spine1')]] += lost
log('regate torso: rows with forearm/hand weight', int((lost > 1e-3).sum()))
# smooth the raw heat a little everywhere off the head/hands (removes heat speckle on loose cloth)
body_reg = (~sel('head', 'hair', 'handL', 'handR')).astype(float)
smooth_cols(names, body_reg * 0.6, 3)
# sleeve / upper-arm ownership (loose sleeve fused to the torso): tube around the upper-arm axis goes to the arm chain
VN = np.empty(n * 3); me.vertices.foreach_get('normal', VN); VN = VN.reshape(-1, 3)
for s in ('L', 'R'):
    sg = 1 if s == 'L' else -1
    S_, E_ = Hd(nm('Arm', s)), Hd(nm('ForeArm', s)); d = E_ - S_; La = np.linalg.norm(d)
    t = ((co - S_) @ d) / (d @ d); r = np.linalg.norm((co - S_) - np.outer(t, d), axis=1)
    ac = [gi[c] for c in (nm('Arm', s), nm('ForeArm', s))]
    aw = W[:, ac].sum(1)
    medial = (VN[:, 1] * sg < -0.25)
    lateral_torso = (VN[:, 1] * sg > 0.25) & (aw < 0.5)
    rmax = cfg.get('sleeve_radius', 0.075)
    cand = (t > 0.2) & (t < 1.1) & (r < rmax) & ((aw > 0.3) | medial) & ~lateral_torso & ~sel('head', 'hair')
    if cfg.get('sleeve_arms'): cand &= False   # sleeves are labelled: no torso->arm ownership
    target = ss(0.22, 0.45, t)
    newa = np.where(cand, np.maximum(aw, target), aw)
    other = [j for j in range(len(names)) if j not in ac]
    ow = W[:, other].sum(1)
    sa = np.where(aw > 1e-6, newa / np.maximum(aw, 1e-6), 1.0); so = np.where(ow > 1e-6, np.clip(1 - newa, 0, 1) / np.maximum(ow, 1e-6), 1.0)
    for j in ac: W[cand, j] *= sa[cand]
    for j in other: W[cand, j] *= so[cand]
    zero_a = cand & (aw < 1e-6); W[zero_a, gi[nm('Arm', s)]] = newa[zero_a]
    log(s, 'sleeve/upper-arm verts to the arm', int(cand.sum()))
if cfg.get('sleeve_arms'):
    # sleeve tube skinning: weights from the position along shoulder->elbow->wrist (heat gave the inner sleeve to the spine)
    from scipy.spatial import cKDTree
    for s in ('L', 'R'):
        A_, E_, Wr_ = Hd(nm('Arm', s)), Hd(nm('ForeArm', s)), Hd(nm('Hand', s))
        L1, L2 = np.linalg.norm(E_ - A_), np.linalg.norm(Wr_ - E_)
        sv = sel('arm' + s); P_ = co[sv]
        def proj(a_, b_):
            d_ = b_ - a_; t_ = np.clip(((P_ - a_) @ d_) / (d_ @ d_), 0, 1); return t_, np.linalg.norm(P_ - (a_ + np.outer(t_, d_)), axis=1)
        t1, d1 = proj(A_, E_); t2, d2 = proj(E_, Wr_)
        sp = np.where(d1 <= d2, t1 * L1, L1 + t2 * L2)
        # raw upper-arm param before the shoulder joint (seam verts lie above/inside the joint)
        d_ = E_ - A_; traw = ((P_ - A_) @ d_) / (d_ @ d_) * L1
        sp = np.where((d1 <= d2) & (traw < 0), traw, sp)
        eb = cfg.get('elbow_blend', 0.05)
        wf = ss(L1 - eb, L1 + eb, sp); wh = ss(L1 + L2 - 0.035, L1 + L2 + 0.005, sp)
        wsh = ss(0.06, -0.04, sp) * 0.6
        wu = np.clip(1 - wf - wsh, 0, 1); wf = np.clip(wf - wh, 0, 1)
        rows = np.nonzero(sv)[0]; W[rows] = 0
        W[rows, gi[nm('Arm', s)]] = wu; W[rows, gi[nm('ForeArm', s)]] = wf; W[rows, gi[nm('Hand', s)]] = wh
        W[rows, gi[nm('Shoulder', s)]] = wsh
        # smooth across the sleeve/torso seam
        tor = sel('shirt'); bnd = (sv[ed[:, 0]] & tor[ed[:, 1]]) | (tor[ed[:, 0]] & sv[ed[:, 1]])
        bv_ = np.unique(ed[bnd].ravel()); bv_ = bv_[co[bv_, 2] > Hd(nm('Arm', s))[2] - cfg.get('pit_drop', 0.10)]
        if len(bv_):
            dd, _ = cKDTree(co[bv_]).query(co, k=1)
            reg = ss(cfg.get('seam_smooth', 0.06), 0.0, dd) * (sv | tor)
            cols = [nm('Arm', s), nm('Shoulder', s), nm('Spine2'), nm('Spine1')]
            tot0 = W[:, [gi[c] for c in cols]].sum(1); smooth_cols(cols, reg, 40)
            tot1 = W[:, [gi[c] for c in cols]].sum(1); sc_ = np.where(tot1 > 1e-6, tot0 / np.maximum(tot1, 1e-6), 1)
            for c in cols: W[:, gi[c]] *= np.where(reg > 0, sc_, 1)
        log(s, 'sleeve tube weights', int(sv.sum()), 'seam verts', len(bv_))
# twist split
for s in ('L', 'R'):
    t = seg_t(co, Hd(nm('Arm', s)), Hd(nm('ForeArm', s)))
    wu = W[:, gi[nm('Arm', s)]].copy(); f = ss(0.75, 0.25, t)
    W[:, gi[nm('ArmTwist', s)]] += wu * f * 0.85; W[:, gi[nm('Arm', s)]] = wu * (1 - f * 0.85)
    t = seg_t(co, Hd(nm('ForeArm', s)), Hd(nm('Hand', s)))
    wf = W[:, gi[nm('ForeArm', s)]].copy(); f = ss(0.15, 0.95, t)
    W[:, gi[nm('ForeArmTwist', s)]] += wf * f; W[:, gi[nm('ForeArm', s)]] = wf * (1 - f)
# shoulder region smoothing
for s in ('L', 'R'):
    sh = Hd(nm('Arm', s)); dist = np.linalg.norm(co - sh, axis=1)
    region = ss(0.16, 0.075, dist) * (~sel('head', 'hair'))
    cols = [nm('Shoulder', s), nm('Arm', s), nm('ArmTwist', s), nm('Spine2'), nm('Spine1')]
    tot0 = W[:, [gi[c] for c in cols]].sum(1); smooth_cols(cols, region, 40)
    tot1 = W[:, [gi[c] for c in cols]].sum(1); sc_ = np.where(tot1 > 1e-6, tot0 / np.maximum(tot1, 1e-6), 1)
    for c in cols: W[:, gi[c]] *= np.where(region > 0, sc_, 1)
# hips/waist: smooth the leg/hips split around the trouser top
for s in ('L', 'R'):
    hp = Hd(nm('UpLeg', s)); dist = np.linalg.norm(co - hp, axis=1)
    region = ss(0.20, 0.08, dist) * (~sel('handL', 'handR', 'armL', 'armR'))
    cols = [nm('Hips'), nm('UpLeg', s), nm('Spine')]
    tot0 = W[:, [gi[c] for c in cols]].sum(1); smooth_cols(cols, region, 25)
    tot1 = W[:, [gi[c] for c in cols]].sum(1); sc_ = np.where(tot1 > 1e-6, tot0 / np.maximum(tot1, 1e-6), 1)
    for c in cols: W[:, gi[c]] *= np.where(region > 0, sc_, 1)
if cfg.get('sleeve_arms'):
    # torso garment: upper-arm/twist weight fades to zero 1..5 cm away from the sleeve (no armpit hammock)
    from scipy.spatial import cKDTree
    for s in ('L', 'R'):
        sv = sel('arm' + s); tor = sel('shirt')
        bnd_ = (sv[ed[:, 0]] & tor[ed[:, 1]]) | (tor[ed[:, 0]] & sv[ed[:, 1]])
        bvv = np.unique(ed[bnd_].ravel()); bvv = bvv[co[bvv, 2] > Hd(nm('Arm', s))[2] - cfg.get('pit_drop', 0.10)]
        dd, _ = cKDTree(co[bvv]).query(co, k=1)
        f = ss(cfg.get('pit_fade', 0.06), 0.015, dd)
        acols = [gi[c] for c in (nm('Arm', s), nm('ForeArm', s)) if c in gi]
        tot0 = W[tor].sum(1)
        for j in acols: W[tor, j] *= f[tor]
        lost = tot0 - W[tor].sum(1)
        W[np.nonzero(tor)[0], gi[nm('Spine2')]] += lost * 0.6; W[np.nonzero(tor)[0], gi[nm('Shoulder', s)]] += lost * 0.4
        log(s, 'torso arm-weight fade: verts reduced', int((tor & (f < 0.999)).sum()))
# crotch midline: both legs share Hips at the seam so the fly / crotch faces never split
crz = min(Hd(nm('UpLeg', 'L'))[2], Hd(nm('UpLeg', 'R'))[2])
for s in ('L', 'R'):
    lg = sel('leg' + s) | sel('shirt')
    cz0, cz1 = cfg.get('crotch_z', [-0.16, -0.04])
    mf = ss(cfg.get('crotch_w', 0.045), 0.0, np.abs(co[:, 1])) * ss(crz + cz0, crz + cz1, co[:, 2]) * lg
    ul = gi[nm('UpLeg', s)]; mv = W[:, ul] * mf * 0.85
    W[:, ul] -= mv; W[:, gi[nm('Hips')]] += mv
log('crotch midline blended to Hips')
# jaw: the face field takes its share from Head
jw = np.zeros(n, np.float32); me.attributes['jaw_w'].data.foreach_get('value', jw)
hcol = gi[nm('Head')]; tot_head = W[:, hcol].copy()
W[:, gi[nm('Jaw')]] = jw * tot_head; W[:, hcol] = tot_head * (1 - jw)
# rigid glasses frame + hair: Head only
rig = np.zeros(n, np.float32)
if 'rigid_w' in me.attributes: me.attributes['rigid_w'].data.foreach_get('value', rig)
hm = sel('hair') | (rig > 0.5); W[hm] = 0; W[hm, hcol] = 1
if cfg.get('hair_spine'):
    # long hair: below the neck it follows the upper back (Spine2), blending to Head around the head joint
    hz0 = Hd(nm('Neck'))[2] + cfg['hair_spine'].get('lo', -0.02); hz1 = Hd(nm('Head'))[2] + cfg['hair_spine'].get('hi', 0.03)
    hs = sel('hair'); f_ = ss(hz0, hz1, co[:, 2])
    W[hs, hcol] = f_[hs]; W[hs, gi[nm('Spine2')]] = 1 - f_[hs]
    log('hair follows Spine2 below the neck: verts with spine weight', int((hs & (f_ < 0.99)).sum()))
# garments never carry Head weight (smoothing leaks it from hair/neck): give it to the Neck
gar = sel('shirt', 'armL', 'armR', 'legL', 'legR')
nkz = Hd(nm('Neck'))[2]; toN = gar & (co[:, 2] > nkz - 0.04); toS = gar & ~toN
W[toN, gi[nm('Neck')]] += W[toN, hcol]; W[toS, gi[nm('Spine2')]] += W[toS, hcol]; W[gar, hcol] = 0
# far below the neck a garment has no business with the Neck either
lowN = gar & (co[:, 2] < nkz - 0.08); W[lowN, gi[nm('Spine2')]] += W[lowN, gi[nm('Neck')]]; W[lowN, gi[nm('Neck')]] = 0
if 'Jaw' in [x[10:] for x in names]: W[gar, gi[nm('Neck')]] += W[gar, gi[nm('Jaw')]]; W[gar, gi[nm('Jaw')]] = 0
# normalise, limit to 4
W[W < 0.003] = 0
order = np.argsort(-W, axis=1); lim = np.zeros_like(W); rows = np.arange(n)[:, None]
lim[rows, order[:, :4]] = W[rows, order[:, :4]]
tot = lim.sum(1); lim = np.where(tot[:, None] > 0, lim / np.maximum(tot, 1e-9)[:, None], lim)
for j, x in enumerate(names):
    g = lo.vertex_groups[x]; g.remove(list(range(n)))
    nz = np.nonzero(lim[:, j] > 0)[0]
    for val in np.unique(np.round(lim[nz, j], 4)):
        g.add(nz[np.round(lim[nz, j], 4) == val].tolist(), float(val), 'REPLACE')
log('weights written; unweighted', int((tot == 0).sum()))
# ---------------- constraints / drivers ----------------
bpy.ops.object.mode_set(mode='POSE'); pbs = arm.pose.bones
def qvars(drv, bone):
    for comp, idx in (('w', 0), ('x', 1), ('y', 2), ('z', 3)):
        v = drv.variables.new(); v.name = comp; v.type = 'SINGLE_PROP'
        v.targets[0].id_type = 'OBJECT'; v.targets[0].id = arm; v.targets[0].data_path = 'pose.bones["%s"].rotation_quaternion[%d]' % (bone, idx)
def lift_expr(bone):
    """1 - cos(angle between the bone and straight down), from its own local quaternion (A-pose rest aware)."""
    g = B[bone].matrix_local.to_3x3().inverted() @ Vector((0, 0, -1))
    return '(1 - (%.5f*2*(x*y - w*z) + %.5f*(1 - 2*(x*x + z*z)) + %.5f*2*(y*z + w*x)))' % (g.x, g.y, g.z)
for s in ('L', 'R'):
    c = pbs[nm('ArmSwing', s)].constraints.new('DAMPED_TRACK'); c.target = arm; c.subtarget = nm('Arm', s); c.head_tail = 1.0
    c = pbs[nm('ArmTwist', s)].constraints.new('COPY_ROTATION'); c.name = 'counter_half_twist'; c.target = arm; c.subtarget = nm('Arm', s)
    c.target_space = 'CUSTOM'; c.space_object = arm; c.space_subtarget = nm('ArmSwing', s)
    c.owner_space = 'LOCAL'; c.use_x = False; c.use_z = False; c.use_y = True; c.invert_y = True; c.mix_mode = 'ADD'; c.euler_order = 'YXZ'; c.influence = 0.5
    c = pbs[nm('ForeArmTwist', s)].constraints.new('COPY_ROTATION'); c.name = 'hand_roll'; c.target = arm; c.subtarget = nm('Hand', s)
    c.target_space = 'LOCAL'; c.owner_space = 'LOCAL'; c.use_x = False; c.use_z = False; c.use_y = True; c.mix_mode = 'ADD'; c.euler_order = 'YXZ'; c.influence = 0.55
    sg = 1 if s == 'L' else -1
    hp = pbs[nm('ShoulderRaise', s)]; hp.rotation_mode = 'AXIS_ANGLE'
    ax = B[nm('ShoulderRaise', s)].matrix_local.to_3x3().inverted() @ Vector((sg * 1.0, 0, 0))
    hp.rotation_axis_angle = (0.0, ax.x, ax.y, ax.z)
    fc = hp.driver_add('rotation_axis_angle', 0); drv = fc.driver; drv.type = 'SCRIPTED'; qvars(drv, nm('Arm', s))
    drv.expression = 'min(0.349, 0.384*max(0.0, %s - 0.5))' % lift_expr(nm('Arm', s))
    c = pbs[nm('Shoulder', s)].constraints.new('COPY_ROTATION'); c.name = 'auto_raise'; c.target = arm; c.subtarget = nm('ShoulderRaise', s)
    c.target_space = 'LOCAL'; c.owner_space = 'LOCAL'; c.mix_mode = 'ADD'
bpy.ops.object.mode_set(mode='OBJECT')
# ---------------- shoulder correctives (shape keys, driven by arm lift) ----------------
kb0 = me.shape_keys.key_blocks['Basis']
co_r = np.empty(n * 3); kb0.data.foreach_get('co', co_r); co_r = co_r.reshape(-1, 3)
Wn = lim
for s, sg in (('L', 1), ('R', -1)):
    S_, E_ = Hd(nm('Arm', s)), Hd(nm('ForeArm', s)); d = E_ - S_
    t = ((co_r - S_) @ d) / (d @ d); foot = S_ + np.outer(t, d); rv = co_r - foot; r = np.linalg.norm(rv, axis=1)
    aw = sum(Wn[:, gi[c]] for c in (nm('Arm', s), nm('ArmTwist', s), nm('ForeArm', s), nm('ForeArmTwist', s)))
    R0 = cfg.get('arm_radius', 0.050)
    sleeve = (aw > 0.45) & (r > R0) & (r < cfg.get('sleeve_radius', 0.075) * 1.4) & (sel('shirt', 'armL', 'armR') if cfg.get('sleeve_arms') else sel('shirt'))
    ramp = ss(0.08, 0.30, t) * ss(1.10, 0.97, t)
    newr = R0 + (r - R0) * 0.25
    k = co_r.copy(); sl = sleeve & (ramp > 0)
    k[sl] = foot[sl] + rv[sl] / r[sl][:, None] * (r[sl] + (newr[sl] - r[sl]) * ramp[sl])[:, None]
    dS = np.linalg.norm(co_r - S_, axis=1)
    cap = ss(0.10, 0.04, dS) * np.clip(VN[:, 2], 0, 1) * ss(-0.35, -0.10, t) * ss(0.45, 0.25, t)
    k += VN * (0.0066 * cap)[:, None]
    kb = lo.shape_key_add(name='shoulder_corr_' + s, from_mix=False); kb.data.foreach_set('co', k.ravel()); kb.slider_max = 1.2
    log(s, 'shoulder corrective sleeve verts', int(sl.sum()))
for kb in me.shape_keys.key_blocks: kb.value = 0.0
# ---------------- split into swappable objects ----------------
fl = np.empty(len(me.polygons), np.int32); me.attributes['part'].data.foreach_get('value', fl)
img = next(i for i in bpy.data.images if i.name.startswith(P + '_color'))
Wd, Hd_ = img.size; px = np.empty(Wd * Hd_ * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(Hd_, Wd, 4)[:, :, :3]
uvd = np.empty(len(me.loops) * 2); me.uv_layers['CastUV'].data.foreach_get('uv', uvd); uvd = uvd.reshape(-1, 2)
lp = np.repeat(np.arange(len(me.polygons)), [p.loop_total for p in me.polygons])
fuv = np.zeros((len(me.polygons), 2)); np.add.at(fuv, lp, uvd); fuv /= np.bincount(lp)[:, None]
fcol = px[np.clip((fuv[:, 1] * Hd_).astype(int), 0, Hd_ - 1), np.clip((fuv[:, 0] * Wd).astype(int), 0, Wd - 1)]
group = np.full(len(me.polygons), 'Body', object)
def fsel(*k): return np.isin(fl, [i for x in k for i in SEM.get(x, [])])
group[fsel('shirt')] = 'Shirt'; group[fsel('legL', 'legR')] = 'Trousers'; group[fsel('hair')] = 'Hair'
if cfg.get('sleeve_arms'): group[fsel('armL', 'armR')] = 'Shirt'
foot = fsel('footL', 'footR')
skin_c = np.array(cfg.get('skin_rgb', [0.78, 0.55, 0.45]))
is_skin = (np.linalg.norm(fcol - skin_c, axis=1) < cfg.get('skin_tol', 0.18)) & (fcol[:, 0] - fcol[:, 2] > 0.12)
if cfg.get('feet_skin_split', False):
    # majority-smooth the skin mask on the feet so slides/toes split cleanly
    bm_ = bmesh.new(); bm_.from_mesh(me); bm_.faces.ensure_lookup_table()
    adj = [[g.index for e in f.edges for g in e.link_faces if g is not f] for f in bm_.faces]; bm_.free()
    sk = is_skin & foot
    for _ in range(4):
        new = sk.copy()
        for i in np.nonzero(foot)[0]:
            nb = sk[adj[i]]; new[i] = nb.mean() > 0.5 if len(nb) else sk[i]
        sk = new
    group[foot & ~sk] = 'Footwear'; group[foot & sk] = 'Body'
else:
    group[foot] = 'Footwear'
if 'rigid_w' in me.attributes:
    pv = np.empty(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', pv)
    fr = np.ones(len(me.polygons)); np.minimum.at(fr, lp, rig[pv])
    group[(fr > 0.5) & fsel('head')] = 'Glasses'
log('face groups', {g: int((group == g).sum()) for g in np.unique(group)})
gid = {g: i for i, g in enumerate(np.unique(group))}
ga = me.attributes.new('swap_group', 'INT', 'FACE'); ga.data.foreach_set('value', np.array([gid[g] for g in group], np.int32))
objs = {}
for gname, gidx_ in gid.items():
    ob = lo.copy(); ob.data = me.copy(); ob.name = P + '_' + gname; ob.data.name = P + '_' + gname; sc.collection.objects.link(ob)
    bm_ = bmesh.new(); bm_.from_mesh(ob.data); lay = bm_.faces.layers.int['swap_group']
    bmesh.ops.delete(bm_, geom=[f for f in bm_.faces if f[lay] != gidx_], context='FACES')
    bmesh.ops.delete(bm_, geom=[v for v in bm_.verts if not v.link_faces], context='VERTS')
    bm_.to_mesh(ob.data); bm_.free(); ob.data.update()
    objs[gname] = ob
    log('object', ob.name, len(ob.data.vertices), 'verts')
body_old = lo; bpy.data.objects.remove(body_old)
objs['Body'].name = P + '_Body'
# drop face keys from objects that never move with them; keep shoulder correctives where the sleeve lives
KEEP = {'Body': None, 'Shirt': ('shoulder_corr_L', 'shoulder_corr_R')}
for gname, ob in objs.items():
    if not ob.data.shape_keys: continue
    keep = KEEP.get(gname, ())
    if keep is None: continue
    bpy.context.view_layer.objects.active = ob
    for kb in list(ob.data.shape_keys.key_blocks)[1:]:
        if kb.name not in keep: ob.shape_key_remove(kb)
    if len(ob.data.shape_keys.key_blocks) == 1: ob.shape_key_remove(ob.data.shape_keys.key_blocks[0])
# drop vertex groups with no weights on each object
for ob in objs.values():
    used = set(g.group for v in ob.data.vertices for g in v.groups if g.weight > 0)
    drop = [g.name for g in ob.vertex_groups if g.index not in used]
    for x in drop: ob.vertex_groups.remove(ob.vertex_groups[x])
# ---------------- drivers on shape keys ----------------
def add_lift_driver(ob, key, s):
    kb = ob.data.shape_keys.key_blocks[key]; fc = kb.driver_add('value'); drv = fc.driver; drv.type = 'SCRIPTED'; qvars(drv, nm('Arm', s))
    drv.expression = 'min(1.2, max(0.0, (%s - 0.3)/0.7))' % lift_expr(nm('Arm', s))
for gname in ('Body', 'Shirt'):
    ob = objs.get(gname)
    if ob and ob.data.shape_keys:
        for s in ('L', 'R'):
            if 'shoulder_corr_' + s in ob.data.shape_keys.key_blocks: add_lift_driver(ob, 'shoulder_corr_' + s, s)
bodyk = objs['Body'].data.shape_keys
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE')
hp = arm.pose.bones[nm('JawViseme')]; hp.rotation_mode = 'AXIS_ANGLE'
ax = B[nm('JawViseme')].matrix_local.to_3x3().inverted() @ Vector((0, 1, 0))
hp.rotation_axis_angle = (0.0, ax.x, ax.y, ax.z)
fc = hp.driver_add('rotation_axis_angle', 0); drv = fc.driver; drv.type = 'SCRIPTED'
JAWMAX = math.radians(info['jaw_max_deg'])
JAWF = {'vis_A': 0.80, 'vis_E': 0.30, 'vis_O': 0.55, 'surprised': 0.65}
terms = []
for i_, (kn, f_) in enumerate(JAWF.items()):
    v = drv.variables.new(); v.name = 'k%d' % i_; v.type = 'SINGLE_PROP'
    v.targets[0].id_type = 'KEY'; v.targets[0].id = bodyk; v.targets[0].data_path = 'key_blocks["%s"].value' % kn
    terms.append('%s*%s' % (v.name, f_))
drv.expression = '%.5f*min(1.2, %s)' % (JAWMAX, ' + '.join(terms))
c_ = arm.pose.bones[nm('Jaw')].constraints.new('COPY_ROTATION'); c_.name = 'viseme_open'; c_.target = arm; c_.subtarget = nm('JawViseme')
c_.target_space = 'LOCAL'; c_.owner_space = 'LOCAL'; c_.mix_mode = 'ADD'
bpy.ops.object.mode_set(mode='OBJECT')
# ---------------- eyes + mouth interior ----------------
def bind(ob, groups):
    ob.vertex_groups.clear()
    for g, w in groups.items():
        vg = ob.vertex_groups.new(name=g)
        for i_, wv in enumerate(w if hasattr(w, '__len__') else [w] * len(ob.data.vertices)):
            if wv > 0: vg.add([i_], float(wv), 'REPLACE')
    ob.parent = arm; ob.matrix_parent_inverse.identity()
    md = ob.modifiers.get('Armature') or ob.modifiers.new('Armature', 'ARMATURE'); md.object = arm
for s in ('L', 'R'):
    bind(bpy.data.objects[P + '_Eye_' + s], {nm('Eye', s): 1.0})
lipz_real = (info['lip_z'] - ZMIN) * S
for nm_, mode in (('TeethUpper', 'head'), ('TeethLower', 'jaw'), ('Tongue', 'jaw'), ('MouthBag', 'blend')):
    ob = bpy.data.objects[P + '_' + nm_]; zc = np.array([v.co.z for v in ob.data.vertices])
    if mode == 'head': bind(ob, {nm('Head'): 1.0})
    elif mode == 'jaw': bind(ob, {nm('Jaw'): 1.0})
    else:
        wj_ = ss(lipz_real + 0.001 * S, lipz_real - 0.003 * S, zc); bind(ob, {nm('Jaw'): wj_, nm('Head'): 1 - wj_})
if cfg.get('hide_teeth'):
    for x in ('_TeethUpper', '_TeethLower', '_Tongue'):
        o = bpy.data.objects[P + x]; o.hide_render = True; o.hide_viewport = True
# ---------------- materials ----------------
base = objs['Body'].data.materials[0]
def clone_mat(name):
    m = base.copy(); m.name = P + '_' + name; return m
bnt = base.node_tree; nmap = next(x for x in bnt.nodes if x.type == 'NORMAL_MAP')
aat = bnt.nodes.new('ShaderNodeAttribute'); aat.attribute_name = 'armskin'
amth = bnt.nodes.new('ShaderNodeMath'); amth.operation = 'MULTIPLY_ADD'; amth.inputs[1].default_value = -0.85; amth.inputs[2].default_value = 1.0
bnt.links.new(aat.outputs['Fac'], amth.inputs[0]); bnt.links.new(amth.outputs[0], nmap.inputs['Strength'])
for gname, ob in objs.items():
    if gname == 'Body': base.name = P + '_Skin'; continue
    m = clone_mat(gname); ob.data.materials.clear(); ob.data.materials.append(m)
# shirt swap group
shirt_m = objs['Shirt'].data.materials[0]; nt = shirt_m.node_tree
texC = next(x for x in nt.nodes if x.type == 'TEX_IMAGE' and 'color' in x.image.name)
pr = nt.nodes['Principled BSDF']
sm = group == 'Shirt'; mean_l = float(np.median((fcol[sm] ** 2.2) @ np.array([0.2126, 0.7152, 0.0722])))
gt = bpy.data.node_groups.new('ShirtSwap', 'ShaderNodeTree')
gin = gt.nodes.new('NodeGroupInput'); gout = gt.nodes.new('NodeGroupOutput')
it = gt.interface
it.new_socket('Original', in_out='INPUT', socket_type='NodeSocketColor')
s_ = it.new_socket('Use Original', in_out='INPUT', socket_type='NodeSocketFloat'); s_.default_value = 1.0; s_.min_value = 0; s_.max_value = 1
s_ = it.new_socket('Shirt Colour', in_out='INPUT', socket_type='NodeSocketColor'); s_.default_value = (0.8, 0.5, 0.1, 1)
s_ = it.new_socket('Fold Detail', in_out='INPUT', socket_type='NodeSocketFloat'); s_.default_value = 1.0; s_.min_value = 0; s_.max_value = 2
it.new_socket('Pattern', in_out='INPUT', socket_type='NodeSocketColor')
s_ = it.new_socket('Pattern Mix', in_out='INPUT', socket_type='NodeSocketFloat'); s_.default_value = 0.0; s_.min_value = 0; s_.max_value = 1
it.new_socket('Colour', in_out='OUTPUT', socket_type='NodeSocketColor')
G = gt.nodes; Lk = gt.links
bw = G.new('ShaderNodeRGBToBW'); Lk.new(gin.outputs['Original'], bw.inputs[0])
dv = G.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = max(mean_l, 0.02); Lk.new(bw.outputs[0], dv.inputs[0])
pw = G.new('ShaderNodeMath'); pw.operation = 'POWER'; Lk.new(dv.outputs[0], pw.inputs[0]); Lk.new(gin.outputs['Fold Detail'], pw.inputs[1])
cl = G.new('ShaderNodeMath'); cl.operation = 'MINIMUM'; cl.inputs[1].default_value = 1.8; Lk.new(pw.outputs[0], cl.inputs[0])
base_c = G.new('ShaderNodeMix'); base_c.data_type = 'RGBA'
Lk.new(gin.outputs['Pattern Mix'], base_c.inputs['Factor']); Lk.new(gin.outputs['Shirt Colour'], base_c.inputs[6]); Lk.new(gin.outputs['Pattern'], base_c.inputs[7])
mul = G.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
Lk.new(base_c.outputs[2], mul.inputs[6]); Lk.new(cl.outputs[0], mul.inputs[7])
fin = G.new('ShaderNodeMix'); fin.data_type = 'RGBA'
Lk.new(gin.outputs['Use Original'], fin.inputs['Factor']); Lk.new(mul.outputs[2], fin.inputs[6]); Lk.new(gin.outputs['Original'], fin.inputs[7])
Lk.new(fin.outputs[2], gout.inputs['Colour'])
gn = nt.nodes.new('ShaderNodeGroup'); gn.node_tree = gt; gn.name = 'ShirtSwap'; gn.label = 'Shirt Swap (set Use Original = 0 to recolour)'
nt.links.new(texC.outputs['Color'], gn.inputs['Original']); nt.links.new(gn.outputs['Colour'], pr.inputs['Base Color'])
pat = nt.nodes.new('ShaderNodeTexImage'); pat.name = 'ShirtPattern'; pat.label = 'Optional pattern image (uses CastUV)'
nt.links.new(pat.outputs['Color'], gn.inputs['Pattern'])
gn.inputs['Shirt Colour'].default_value = tuple(cfg.get('shirt_default', [0.8, 0.5, 0.1])) + (1,)
log('shirt swap group; mean shirt luminance', round(mean_l, 3))
bo = objs['Body']
if 'mouth_dark' in bo.data.attributes:
    md_ = np.zeros(len(bo.data.polygons), np.int32); bo.data.attributes['mouth_dark'].data.foreach_get('value', md_)
    dm = bpy.data.materials.new(P + '_MouthDark'); dm.use_nodes = True; dpr = dm.node_tree.nodes['Principled BSDF']
    dpr.inputs['Base Color'].default_value = (0.06, 0.012, 0.012, 1); dpr.inputs['Roughness'].default_value = 0.6
    bo.data.materials.append(dm); mi_ = len(bo.data.materials) - 1
    bo.data.polygons.foreach_set('material_index', np.where(md_ > 0, mi_, 0).astype(np.int32))
    log('mouth dark faces', int(md_.sum()))
# glasses: simple frame material that can be recoloured too
if 'Glasses' in objs:
    gm = objs['Glasses'].data.materials[0]; gp = gm.node_tree.nodes['Principled BSDF']; gp.inputs['Roughness'].default_value = 0.3
# ---------------- corrective smooth (off the head/face) ----------------
for gname, ob in objs.items():
    if gname in ('Hair', 'Glasses'): continue
    vco = np.array([v.co[:] for v in ob.data.vertices])
    vp = np.empty(len(vco), np.int32); ob.data.attributes['vpart'].data.foreach_get('value', vp)
    headish = np.isin(vp, SEM['head'] + SEM.get('hair', []))
    csw = np.where(headish, 0.0, 1.0)
    g = ob.vertex_groups.get('CS_mask') or ob.vertex_groups.new(name='CS_mask')
    g.add(np.nonzero(csw > 0)[0].tolist(), 1.0, 'REPLACE')
    cs = ob.modifiers.new('CorrectiveSmooth', 'CORRECTIVE_SMOOTH')
    cs.smooth_type = 'LENGTH_WEIGHTED'; cs.iterations = 30 if gname == 'Shirt' else 10; cs.factor = 0.5; cs.use_only_smooth = False
    cs.vertex_group = 'CS_mask'; cs.use_pin_boundary = True; cs.rest_source = 'BIND'
    for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    bpy.context.view_layer.update()
    with bpy.context.temp_override(object=ob, active_object=ob):
        bpy.ops.object.correctivesmooth_bind(modifier='CorrectiveSmooth')
    log('CS bound', ob.name, cs.is_bind)
# ---------------- tidy ----------------
for o in list(bpy.data.objects):
    if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
col = bpy.data.collections.new(P); sc.collection.children.link(col)
for o in [arm] + list(objs.values()) + [bpy.data.objects[P + x] for x in ('_Eye_L', '_Eye_R', '_TeethUpper', '_TeethLower', '_Tongue', '_MouthBag')]:
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o)
for o in objs.values(): o.parent = arm; o.matrix_parent_inverse.identity()
arm['rig_notes'] = ('Cast v2 rig (%s). Mixamo-named skeleton (mixamorig:*), A-pose rest, real scale (%.2f m). Extra bones: *ArmTwist (half upper-arm roll), '
                    '*ForeArmTwist (55%% hand roll), *ArmSwing/*ShoulderRaise/JawViseme helpers (non-deform), Jaw, LeftEye/RightEye. '
                    'Face keys on %s_Body; Jaw opens from vis_A/E/O, happy, surprised via JawViseme. Shirt colour: Shirt material > ShirtSwap node.' % (P, cfg['height'], P))
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
log('saved', OUT)
