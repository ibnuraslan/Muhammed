"""Stage 4: weights (shoulders, twist distribution, fingers), twist constraints, corrective smooth, tidy, save."""
import bpy, bmesh, sys, math, time, numpy as np
from mathutils import Vector, Matrix

a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = a[0], a[1]
REAL_SCALE = float(a[2]) if len(a) > 2 else 1.0
bpy.ops.wm.open_mainfile(filepath=SRC)
T = time.time()
def log(*x): print('[s4 %.0fs]' % (time.time() - T), *x, flush=True)
sc = bpy.context.scene
lo = bpy.data.objects['Leo_Body']; arm = bpy.data.objects['Leo_Rig']; me = lo.data
n = len(me.vertices)
def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)


def apply_rest_delta(obj, old, new):
    """Shape keys own the evaluated geometry: push the same offset into every key block."""
    m = obj.data; d = new - old
    m.vertices.foreach_set('co', new.ravel())
    if m.shape_keys:
        for kb in m.shape_keys.key_blocks:
            k = np.empty(len(m.vertices) * 3); kb.data.foreach_get('co', k); k = k.reshape(-1, 3) + d
            kb.data.foreach_set('co', k.ravel())
    m.update()
def _snap(obj):
    c = np.empty(len(obj.data.vertices) * 3); obj.data.vertices.foreach_get('co', c); return c.reshape(-1, 3)
# ---------- extra forearm ridge smoothing on the low mesh ----------
import sys as _s, os as _os; _s.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from ridge import ridge_smooth
_c0 = _snap(lo)
ridge_smooth(lo, thr=0.14, rings=2, iters=30, log=log)
from crease import crease_smooth
crease_smooth(lo, ang_deg=12, rings=2, iters=40, log=log)
apply_rest_delta(lo, _c0, _snap(lo))
# ---------- read weights ----------
names = [g.name for g in lo.vertex_groups]; gi = {nm: i for i, nm in enumerate(names)}
W = np.zeros((n, len(names)), np.float32)
for v in me.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
ed = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
B = arm.data.bones
def H(nm): return np.array(B[nm].head_local)
def Tl(nm): return np.array(B[nm].tail_local)
def smooth_cols(cols, region, iters, lam=0.5):
    idx = [gi[c] for c in cols]
    sub = W[:, idx].astype(np.float64)
    deg = np.zeros(n); np.add.at(deg, ed[:, 0], 1); np.add.at(deg, ed[:, 1], 1)
    for _ in range(iters):
        acc = np.zeros_like(sub); np.add.at(acc, ed[:, 0], sub[ed[:, 1]]); np.add.at(acc, ed[:, 1], sub[ed[:, 0]])
        avg = acc / np.maximum(deg, 1)[:, None]
        sub = np.where(region[:, None] > 0, sub + lam * region[:, None] * (avg - sub), sub)
    W[:, idx] = sub
def seg_t(p, a_, b_):
    d = b_ - a_; return np.clip(((p - a_) @ d) / (d @ d), -0.5, 1.5)

# ---------- 2. twist distribution ----------
for s in ('L', 'R'):
    # upper arm: shoulder half -> UpperarmTwist01 (half twist), elbow half -> Upperarm (full twist)
    t = seg_t(co, H(s + '_Upperarm'), H(s + '_Forearm'))
    wu = W[:, gi[s + '_Upperarm']].copy()
    f = ss(0.75, 0.25, t)                  # 1 near shoulder, 0 near elbow
    W[:, gi[s + '_UpperarmTwist01']] += wu * f * 0.85
    W[:, gi[s + '_Upperarm']] = wu * (1 - f * 0.85)
    # forearm: elbow -> Forearm, wrist -> ForearmTwist01 (follows ~55% of the hand roll)
    t = seg_t(co, H(s + '_Forearm'), H(s + '_Hand'))
    wf = W[:, gi[s + '_Forearm']].copy()
    f = ss(0.15, 0.95, t)
    W[:, gi[s + '_ForearmTwist01']] += wf * f
    W[:, gi[s + '_Forearm']] = wf * (1 - f)
log('twist weights distributed')
# ---------- 1b. arm ownership of the sleeve / upper-arm tube ----------
VN = np.empty(n * 3); me.vertices.foreach_get('normal', VN); VN = VN.reshape(-1, 3)
armchain = lambda s: [s + '_Upperarm', s + '_UpperarmTwist01', s + '_Forearm', s + '_ForearmTwist01']
for s in ('L', 'R'):
    S_, E_ = H(s + '_Upperarm'), H(s + '_Forearm')
    d = E_ - S_; t = ((co - S_) @ d) / (d @ d)
    r = np.linalg.norm((co - S_) - np.outer(t, d), axis=1)
    ac = [gi[c] for c in armchain(s)]
    aw = W[:, ac].sum(1)
    sg = 1 if s == 'L' else -1
    medial = (VN[:, 1] * sg < -0.25)          # arm surface facing the torso (sleeve underside / inner arm)
    lateral_torso = (VN[:, 1] * sg > 0.25) & (aw < 0.5)
    cand = (t > 0.2) & (t < 1.1) & (r < 0.040) & ((aw > 0.3) | medial) & ~lateral_torso
    target = ss(0.22, 0.45, t)
    newa = np.where(cand, np.maximum(aw, target), aw)
    other = [j for j in range(len(names)) if j not in ac]
    ow = W[:, other].sum(1)
    sc_a = np.where(aw > 1e-6, newa / np.maximum(aw, 1e-6), 1.0)
    sc_o = np.where(ow > 1e-6, np.clip(1 - newa, 0, 1) / np.maximum(ow, 1e-6), 1.0)
    for j in ac: W[cand, j] *= sc_a[cand]
    for j in other: W[cand, j] *= sc_o[cand]
    log(s, 'sleeve/upper-arm verts given to the arm', int(cand.sum()))
    # shirt side just under the armpit rides up a little with the arm (avoids a flat curtain when the arm is raised)
    ap = S_ + np.array([-0.004, -sg * 0.012, -0.050])
    dap = np.linalg.norm(co - ap, axis=1)
    side = (VN[:, 1] * sg > 0.2) & (co[:, 2] < S_[2]) & ~cand
    lift = 0.45 * ss(0.060, 0.010, dap) * side
    jt = gi[s + '_UpperarmTwist01']
    keep_ = 1 - lift
    W[:, :] = W * keep_[:, None]; W[:, jt] += lift
    log(s, 'torso-side lift verts', int((lift > 0.01).sum()))
# ---------- 1. shoulders / armpits / deltoid (after twist split) ----------
for s in ('L', 'R'):
    sh = H(s + '_Upperarm')
    dist = np.linalg.norm(co - sh, axis=1)
    region = ss(0.085, 0.040, dist)
    cols = [s + '_Clavicle', s + '_Upperarm', s + '_UpperarmTwist01', 'Spine02', 'Spine01']
    tot0 = W[:, [gi[c] for c in cols]].sum(1)
    smooth_cols(cols, region, 40)
    tot1 = W[:, [gi[c] for c in cols]].sum(1)
    sc_ = np.where(tot1 > 1e-6, tot0 / np.maximum(tot1, 1e-6), 1)
    for c in cols: W[:, gi[c]] *= np.where(region > 0, sc_, 1)
log('shoulder/deltoid weights smoothed')
# ---------- sleeve: Upperarm + Clavicle only (fades back to the smooth seam weights near the shoulder) ----------
if 'sleeve' in me.attributes:
    slv = np.zeros(n, np.float32); me.attributes['sleeve'].data.foreach_get('value', slv)
    for s_ in ('L', 'R'):
        S_, E_ = H(s_ + '_Upperarm'), H(s_ + '_Forearm'); d_ = E_ - S_
        t_ = ((co - S_) @ d_) / (d_ @ d_)
        sel = (slv > 0.5) & ((co[:, 1] > 0) == (s_ == 'L'))
        strength = ss(0.28, 0.42, t_) * sel
        allowed = [gi[s_ + '_Upperarm'], gi[s_ + '_UpperarmTwist01'], gi[s_ + '_Clavicle']]
        tot = W.sum(1)
        keepW = W[:, allowed].copy(); ks = keepW.sum(1)
        tgt = np.zeros_like(W)
        tgt[:, allowed] = np.where(ks[:, None] > 1e-6, keepW / np.maximum(ks, 1e-6)[:, None], np.array([1.0, 0, 0])[None, :]) * tot[:, None]
        W[:] = W * (1 - strength[:, None]) + tgt * strength[:, None]
        log(s_, 'sleeve verts restricted to Upperarm/Clavicle', int((strength > 0.5).sum()))
# ---------- forearm band smoothing (Tripo zipper ridge micro-relief) ----------
fw = W[:, gi['L_Forearm']] + W[:, gi['L_ForearmTwist01']] + W[:, gi['R_Forearm']] + W[:, gi['R_ForearmTwist01']]
band = ((fw > 0.5) & (co[:, 2] > 0.505) & (co[:, 2] < 0.632)).astype(float)
for _ in range(3):
    acc = np.zeros(n); cc = np.zeros(n); np.add.at(acc, ed[:, 0], band[ed[:, 1]]); np.add.at(acc, ed[:, 1], band[ed[:, 0]])
    np.add.at(cc, ed[:, 0], 1); np.add.at(cc, ed[:, 1], 1); band = np.maximum(band, 0.6 * acc / np.maximum(cc, 1))
deg = np.zeros(n); np.add.at(deg, ed[:, 0], 1); np.add.at(deg, ed[:, 1], 1)
def lap(c):
    s_ = np.zeros((n, 3)); np.add.at(s_, ed[:, 0], c[ed[:, 1]]); np.add.at(s_, ed[:, 1], c[ed[:, 0]]); return s_ / np.maximum(deg, 1)[:, None] - c
c2 = co.copy()
for _ in range(40):
    c2 = c2 + 0.6 * band[:, None] * lap(c2); c2 = c2 - 0.62 * band[:, None] * lap(c2)
apply_rest_delta(lo, co, c2); co = c2
log('forearm band smoothed verts', int((band > 0).sum()))

# ---------- 3. fingers: bone-heat on the hand region ----------
FING = ['Thumb', 'Index', 'Mid', 'Ring', 'Pinky']
def hand_cols(s): return [s + '_Hand'] + [f'{s}_{f}{i}' for f in FING for i in (1, 2, 3)]
for s in ('L', 'R'):
    hc = hand_cols(s); hidx = [gi[c] for c in hc]
    wh = W[:, hidx].sum(1)
    sel = wh > 0.02
    # temporary mesh of the hand region
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    keep_ids = np.nonzero(sel)[0]
    lay = bm.verts.layers.int.new('orig')
    dl_ = bm.verts.layers.deform.active
    if dl_: bm.verts.layers.deform.remove(dl_)
    for v in bm.verts: v[lay] = v.index
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not sel[v.index]], context='VERTS')
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
    hm = bpy.data.meshes.new('tmp_hand'); bm.to_mesh(hm); bm.free()
    for kb in list(hm.shape_keys.key_blocks) if hm.shape_keys else []: pass
    ho = bpy.data.objects.new('tmp_hand', hm); sc.collection.objects.link(ho)
    if ho.data.shape_keys:
        ho.shape_key_clear()
    ho.vertex_groups.clear()
    # only hand bones deform during the heat solve
    saved = {b.name: b.use_deform for b in arm.data.bones}
    for b in arm.data.bones: b.use_deform = b.name in hc
    arm.scale = (10, 10, 10); ho.scale = (10, 10, 10); bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT'); ho.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    arm.scale = (1, 1, 1)
    for b in arm.data.bones: b.use_deform = saved[b.name]
    orig = np.empty(len(hm.vertices), np.int64); hm.attributes['orig'].data.foreach_get('value', orig)
    HW = np.zeros((len(hm.vertices), len(hc)))
    hgi = {g.name: g.index for g in ho.vertex_groups}
    for v in hm.vertices:
        for g in v.groups:
            nm = ho.vertex_groups[g.group].name
            if nm in hc: HW[v.index, hc.index(nm)] = g.weight
    got = HW.sum(1)
    log(s, 'hand heat verts', len(hm.vertices), 'zero-weight after heat', int((got < 1e-4).sum()))
    HW = np.where(got[:, None] > 1e-4, HW / np.maximum(got, 1e-6)[:, None], W[orig][:, hidx] / np.maximum(W[orig][:, hidx].sum(1), 1e-6)[:, None])
    # blend: inside the hand the hand-chain share is redistributed by the heat result
    share = W[orig][:, hidx].sum(1)
    W[np.ix_(orig, hidx)] = HW * share[:, None]
    bpy.data.objects.remove(ho); bpy.data.meshes.remove(hm)
    # smooth finger weights a touch at the knuckles
    reg = np.zeros(n); reg[orig] = 1
    smooth_cols(hc, reg, 3, 0.4)
log('finger weights by bone heat')

# ---------- normalise, limit to 4 ----------
W[W < 0.003] = 0
order = np.argsort(-W, axis=1)
lim = np.zeros_like(W)
rows = np.arange(n)[:, None]
lim[rows, order[:, :4]] = W[rows, order[:, :4]]
tot = lim.sum(1); lim = np.where(tot[:, None] > 0, lim / np.maximum(tot, 1e-6)[:, None], lim)
for j, nm in enumerate(names):
    g = lo.vertex_groups[nm]
    nz = np.nonzero(lim[:, j] > 0)[0]
    g.remove(list(range(n)))
    for val in np.unique(np.round(lim[nz, j], 4)):
        ids = nz[np.round(lim[nz, j], 4) == val].tolist()
        g.add(ids, float(val), 'REPLACE')
log('weights written; max influences 4; unweighted verts', int((tot == 0).sum()))

# ---------- 4. twist constraints (swing-free) ----------
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = arm; arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
ebs = arm.data.edit_bones
for s in ('L', 'R'):
    up = ebs[s + '_Upperarm']
    hb = ebs.new(s + '_UpperarmSwing'); hb.head = up.head; hb.tail = up.tail; hb.roll = up.roll; hb.parent = ebs[s + '_Clavicle']; hb.use_deform = False
bpy.ops.object.mode_set(mode='POSE')
pbs = arm.pose.bones
for s in ('L', 'R'):
    c = pbs[s + '_UpperarmSwing'].constraints.new('DAMPED_TRACK'); c.target = arm; c.subtarget = s + '_Upperarm'; c.head_tail = 1.0
    tw = pbs[s + '_UpperarmTwist01']
    c = tw.constraints.new('COPY_ROTATION'); c.name = 'counter_half_twist'; c.target = arm; c.subtarget = s + '_Upperarm'
    c.target_space = 'CUSTOM'; c.space_object = arm; c.space_subtarget = s + '_UpperarmSwing'
    c.owner_space = 'LOCAL'; c.use_x = False; c.use_z = False; c.use_y = True; c.invert_y = True
    c.mix_mode = 'ADD'; c.euler_order = 'YXZ'; c.influence = 0.5
    ft = pbs[s + '_ForearmTwist01']
    c = ft.constraints.new('COPY_ROTATION'); c.name = 'hand_roll'; c.target = arm; c.subtarget = s + '_Hand'
    c.target_space = 'LOCAL'; c.owner_space = 'LOCAL'; c.use_x = False; c.use_z = False; c.use_y = True
    c.mix_mode = 'ADD'; c.euler_order = 'YXZ'; c.influence = 0.55
bpy.ops.object.mode_set(mode='EDIT')
for s_ in ('L', 'R'):
    cl = ebs[s_ + '_Clavicle']
    hb = ebs.new(s_ + '_ClavicleRaise'); hb.head = cl.head; hb.tail = cl.tail; hb.roll = cl.roll; hb.parent = cl.parent; hb.use_deform = False
bpy.ops.object.mode_set(mode='POSE')
for s_, sg in (('L', 1), ('R', -1)):
    hp = pbs[s_ + '_ClavicleRaise']; hp.rotation_mode = 'AXIS_ANGLE'
    ax = arm.data.bones[s_ + '_ClavicleRaise'].matrix_local.to_3x3().inverted() @ Vector((sg * 1.0, 0, 0))
    hp.rotation_axis_angle = (0.0, ax.x, ax.y, ax.z)
    fc = hp.driver_add('rotation_axis_angle', 0); drv = fc.driver; drv.type = 'SCRIPTED'
    for comp, idx in (('x', 1), ('z', 3)):
        v = drv.variables.new(); v.name = comp; v.type = 'SINGLE_PROP'
        v.targets[0].id_type = 'OBJECT'; v.targets[0].id = arm
        v.targets[0].data_path = 'pose.bones["%s_Upperarm"].rotation_quaternion[%d]' % (s_, idx)
    # lift = 1-cos(angle of the arm from rest) = 2(x^2+z^2); 60 deg -> 0.5, T-pose ~1, overhead ~2
    drv.expression = 'min(0.349, 0.384*max(0.0, 2*(x*x+z*z) - 0.5))'
    c = pbs[s_ + '_Clavicle'].constraints.new('COPY_ROTATION'); c.name = 'auto_raise'; c.target = arm; c.subtarget = s_ + '_ClavicleRaise'
    c.target_space = 'LOCAL'; c.owner_space = 'LOCAL'; c.mix_mode = 'ADD'
bpy.ops.object.mode_set(mode='OBJECT')
# rest check: constraints must not move anything at rest
bpy.context.view_layer.update()
mx = 0
for s in ('L', 'R'):
    for bn in (s + '_UpperarmTwist01', s + '_ForearmTwist01'):
        pb = pbs[bn]; dm = (pb.matrix - pb.bone.matrix_local)
        mx = max(mx, max(abs(x) for row in dm for x in row))
log('twist constraint rest drift', mx)

# ---------- 4b. shoulder correctives driven by arm lift ----------
co_r = np.empty(n * 3); me.shape_keys.key_blocks['Basis'].data.foreach_get('co', co_r); co_r = co_r.reshape(-1, 3)
VNr = np.empty(n * 3); me.vertices.foreach_get('normal', VNr); VNr = VNr.reshape(-1, 3)
fin_names = [g.name for g in lo.vertex_groups]; Wn = np.zeros((n, len(fin_names)))
for v in me.vertices:
    for g in v.groups: Wn[v.index, g.group] = g.weight
for s_, sg in (('L', 1), ('R', -1)):
    S_, E_ = H(s_ + '_Upperarm'), H(s_ + '_Forearm'); d = E_ - S_; L2 = d @ d
    t = ((co_r - S_) @ d) / L2; foot = S_ + np.outer(t, d); rv = co_r - foot; r = np.linalg.norm(rv, axis=1)
    aw = sum(Wn[:, fin_names.index(c)] for c in (s_ + '_Upperarm', s_ + '_UpperarmTwist01', s_ + '_Forearm', s_ + '_ForearmTwist01'))
    R0 = 0.027
    sleeve = (aw > 0.45) & (r > R0) & (r < 0.055)
    ramp = ss(0.08, 0.30, t) * ss(1.10, 0.97, t)
    newr = R0 + (r - R0) * 0.20
    k = co_r.copy()
    sel = sleeve & (ramp > 0)
    k[sel] = foot[sel] + rv[sel] / r[sel][:, None] * (r[sel] + (newr[sel] - r[sel]) * ramp[sel])[:, None]
    # deltoid: keep the shoulder cap round when the arm lifts
    dS = np.linalg.norm(co_r - S_, axis=1)
    cap = ss(0.055, 0.020, dS) * np.clip(VNr[:, 2], 0, 1) * ss(-0.35, -0.10, t) * ss(0.45, 0.25, t)
    k += VNr * (0.0035 * cap)[:, None]
    kb = lo.shape_key_add(name='shoulder_corr_' + s_, from_mix=False); kb.data.foreach_set('co', k.ravel()); kb.slider_max = 1.2
    fc = kb.driver_add('value'); drv = fc.driver; drv.type = 'SCRIPTED'
    for comp, idx in (('x', 1), ('z', 3)):
        v = drv.variables.new(); v.name = comp; v.type = 'SINGLE_PROP'
        v.targets[0].id_type = 'OBJECT'; v.targets[0].id = arm
        v.targets[0].data_path = 'pose.bones["%s_Upperarm"].rotation_quaternion[%d]' % (s_, idx)
    drv.expression = 'min(1.2, max(0.0, (2*(x*x+z*z) - 0.3)/0.7))'
    log(s_, 'shoulder corrective verts: sleeve', int(sel.sum()), 'cap', int((cap > 0.01).sum()))
for kb in me.shape_keys.key_blocks: kb.value = 0.0
# ---------- 5. corrective smooth ----------
csw = ss(0.845, 0.815, co[:, 2])          # off on the head/face
g = lo.vertex_groups.get('CS_mask') or lo.vertex_groups.new(name='CS_mask')
for val in np.unique(np.round(csw, 3)):
    if val <= 0: continue
    g.add(np.nonzero(np.round(csw, 3) == val)[0].tolist(), float(val), 'REPLACE')
cs = lo.modifiers.get('CorrectiveSmooth') or lo.modifiers.new('CorrectiveSmooth', 'CORRECTIVE_SMOOTH')
cs.smooth_type = 'LENGTH_WEIGHTED'; cs.iterations = 14; cs.factor = 0.5; cs.use_only_smooth = False
cs.vertex_group = 'CS_mask'; cs.use_pin_boundary = True; cs.rest_source = 'BIND'
# order: Armature then CorrectiveSmooth
bpy.ops.object.select_all(action='DESELECT'); lo.select_set(True); bpy.context.view_layer.objects.active = lo
for p in arm.pose.bones: p.rotation_quaternion = (1, 0, 0, 0); p.location = (0, 0, 0)
bpy.context.view_layer.update()
with bpy.context.temp_override(object=lo, active_object=lo):
    bpy.ops.object.correctivesmooth_bind(modifier='CorrectiveSmooth')
log('corrective smooth bound', cs.is_bind, [m.type for m in lo.modifiers])

# ---------- 6. tidy + real scale ----------
for o in list(bpy.data.objects):
    if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
for im in list(bpy.data.images):
    if im.users == 0: bpy.data.images.remove(im)
for m in list(bpy.data.materials):
    if m.users == 0: bpy.data.materials.remove(m)
bpy.data.orphans_purge(do_recursive=True)
arm.scale = (REAL_SCALE,) * 3
arm['leo_rig_notes'] = ('Leo Hartley v2 rig. Tripo skeleton kept (78 bones) + L/R_UpperarmSwing helpers. '
                        'Armature object scaled %.4f so Leo is 1.85 m; bone-space animation from the Tripo skeleton plays unchanged. '
                        'UpperarmTwist01 = half twist (shoulder half of the upper arm), ForearmTwist01 = 55%% of hand roll (wrist half of the forearm). '
                        'Eyes: rotate L_Eye / R_Eye. Face: shape keys on Leo_Body; mouth interior follows via drivers.' % REAL_SCALE)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
log('saved', OUT)
