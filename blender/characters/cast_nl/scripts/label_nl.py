"""Generic part labeller for the cast_nl Tripo HD characters (no Tripo parts export).
Labels: 0 shirt/torso garment, 1 legR, 2 legL, 3 hair(+cap), 4 armR (sleeve), 5 armL (sleeve), 6 footR, 7 footL,
8 head skin (+neck, ears, glasses), 9 handR, 10 handL.  Model faces +X, character left = +Y, z up, feet at z=0.
usage: python3 label_nl.py WORKDIR KEY        (reads WORKDIR/m_col.npy, m_co.npy; writes m_labels.npy + label_*.png)"""
import sys, json, colorsys, numpy as np
from scipy.spatial import cKDTree
from PIL import Image
WD, KEY = sys.argv[1], sys.argv[2]
co = np.load(WD + '/m_co.npy').astype(np.float64); col = np.load(WD + '/m_col.npy').astype(np.float64)
x, y, z = co.T; H = z.max()
mx = col.max(1); mn = col.min(1); V = mx; S = np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0)
r, g, b = col.T
hue = np.zeros(len(col))
d = np.maximum(mx - mn, 1e-9)
hr = ((g - b) / d) % 6; hg = (b - r) / d + 2; hb = (r - g) / d + 4
hue = np.where(mx == r, hr, np.where(mx == g, hg, hb)) * 60.0
hue = np.where(mx - mn < 1e-6, 0, hue)
zr = z / H
P = json.load(open(WD + '/../label_params.json'))[KEY] if len(sys.argv) < 4 else json.loads(sys.argv[3])
def hsvbox(spec):
    """spec: list of [hmin,hmax,smin,smax,vmin,vmax]; hue wraps if hmin>hmax"""
    m = np.zeros(len(co), bool)
    for h0, h1, s0, s1, v0, v1 in spec:
        hm = (hue >= h0) & (hue <= h1) if h0 <= h1 else (hue >= h0) | (hue <= h1)
        m |= hm & (S >= s0) & (S <= s1) & (V >= v0) & (V <= v1)
    return m
skin = hsvbox(P['skin'])
L = np.full(len(co), -1)
# ---- head: everything above the neckline (per-character z, optional front/back offsets)
neck_z = P['neck_z'] * H
head = zr > P['neck_z']
# neck skin below the neckline near the midline
neckskin = skin & (zr > P.get('neckskin_z', P['neck_z'] - 0.03)) & (np.abs(y) < P.get('neck_hw', 0.035) * H)
head |= neckskin
if 'collar' in P: head &= ~(hsvbox(P['collar']) & (zr < P.get('collar_zmax', 1.0)))
if 'hair' in P:
    hair = hsvbox(P['hair']) & (zr > P.get('hair_zmin', P['neck_z']))
    if 'hair_exclude_front_x' in P:   # face/beard region in front stays head
        hair &= ~((x > P['hair_exclude_front_x'] * H) & (zr < P.get('hair_front_zmax', 1.0)))
else:
    hair = np.zeros(len(co), bool)
if 'cap' in P:
    hair |= hsvbox(P['cap']) & (zr > P['cap_zmin'])
L[head] = 8
L[hair] = 3
# ---- feet: below the shoe top (colour + height)
foot = (zr < P['foot_z']) | (hsvbox(P['shoe']) & (zr < P.get('shoe_zmax', 0.09)))
if 'foot_exclude' in P: foot &= ~(hsvbox(P['foot_exclude']) & (zr > P.get('foot_exclude_zmin', 0.0)))
foot &= L < 0
L[foot & (y > 0)] = 7; L[foot & (y <= 0)] = 6
# ---- hands: connected skin components in the hand band (separates hands from skin-coloured trousers)
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
band = skin & (L < 0) & (zr > P.get('hand_zmin', 0.30)) & (zr < P.get('hand_zmax', 0.66)) & (np.abs(y) > P.get('hand_ymin', 0.03) * H)
bi_ = np.nonzero(band)[0]
pairs = cKDTree(co[bi_]).query_pairs(P.get('cc_r', 0.0015), output_type='ndarray')
G_ = coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(len(bi_), len(bi_)))
nc, cl = connected_components(G_, directed=False)
cnt = np.bincount(cl)
WR = {}; BV = {}
for sg, handid in ((1, 10), (-1, 9)):
    best = None
    for c_ in np.nonzero(cnt > P.get('hand_min_pts', 3000))[0]:
        m_ = cl == c_; yy = co[bi_[m_], 1]
        if np.mean(np.sign(yy) == sg) < 0.95: continue
        sc_ = np.mean(np.abs(yy))
        if best is None or sc_ > best[0]: best = (sc_, c_)
    if best is None: raise SystemExit('no hand component on side %d' % sg)
    hv = bi_[cl == best[1]]
    L[hv] = handid
    WR[sg] = float(co[hv, 2].max())
    print('hand side', sg, 'pts', len(hv), 'z %.3f..%.3f' % (co[hv, 2].min() / H, co[hv, 2].max() / H), 'mean|y| %.3f' % (best[0] / H))
# ---- sleeves: per-slice gap between torso and arm, from the wrist up to the armpit; seam above
for sg, armid in ((1, 5), (-1, 4)):
    cand = (L < 0) & (np.sign(y) == sg)
    zs = np.arange(WR[sg] - 0.01 * H, P['pit_z'] * H, 0.004 * H); bnd = []
    for z_ in zs:
        m_ = cand & (np.abs(z - z_) < 0.003 * H)
        v_ = np.sort(np.abs(y[m_]))
        v_ = v_[v_ > P.get('gap_ymin', 0.03) * H]
        if len(v_) < 50: bnd.append(np.nan); continue
        gp = np.diff(v_); k_ = int(np.argmax(gp))
        bnd.append(0.5 * (v_[k_] + v_[k_ + 1]) if gp[k_] > P.get('min_gap', 0.003) * H else np.nan)
    bnd = np.array(bnd); ok = ~np.isnan(bnd)
    print('side', sg, 'gap slices', int(ok.sum()), '/', len(bnd), 'top gap z %.3f' % (zs[ok][-1] / H if ok.any() else -1))
    if ok.sum() < 3: raise SystemExit('no torso/arm gap on side %d' % sg)
    bfull = np.interp(zs, zs[ok], bnd[ok])
    ztop = zs[ok][-1]; ytop = bfull[ok][-1] + P.get('seam_shift', 0.0) * H
    seam_lean = P.get('seam_lean', 0.0)   # outward lean of the shoulder seam per unit height
    bv = np.where(z <= ztop, np.interp(z, zs, bfull), ytop + seam_lean * (z - ztop))
    arm = cand & (np.abs(y) > bv) & (z > zs[0] - 0.01 * H) & (zr < P['neck_z'])
    BV[sg] = (bv, zs[0] - 0.01 * H)
    L[arm] = armid
    print('side', sg, 'sleeve verts', int(arm.sum()), 'seam y %.3f' % (ytop / H))
    if 'cuff_r' in P:
        hid = 10 if sg > 0 else 9
        ring = co[(L == hid) & (z > WR[sg] - 0.012 * H)]
        dd, _ = cKDTree(ring).query(co, k=1, distance_upper_bound=P['cuff_r'] * H)
        cuff = (L < 0) & (np.sign(y) == sg) & np.isfinite(dd) & (z > WR[sg] - 0.02 * H)
        L[cuff] = armid; print('side', sg, 'cuff verts', int(cuff.sum()))
# ---- hand surface the skin test missed (shading, nails): unlabelled points touching the hand, below the wrist
for sg, hid in ((1, 10), (-1, 9)):
    hv_ = co[L == hid]; kd_ = cKDTree(hv_)
    for _ in range(P.get('hand_grow_iters', 3)):
        cand_ = (L < 0) & (np.sign(y) == sg) & (z < WR[sg]) & (zr > P.get('hand_zmin', 0.30))
        dd_, _i = kd_.query(co[cand_], k=1, distance_upper_bound=P.get('hand_grow_r', 0.006) * H)
        idx_ = np.nonzero(cand_)[0][np.isfinite(dd_)]
        if not len(idx_): break
        L[idx_] = hid; kd_ = cKDTree(co[L == hid])
    print('side', sg, 'hand after grow', int((L == hid).sum()))
# ---- legs: trouser colour below the waist, or anything below the crotch-ish height not yet labelled
legc = hsvbox(P['trouser']) & (zr < P['waist_z'])
legs = (legc | (zr < P.get('leg_force_z', 0.40))) & (L < 0)
L[legs & (y > 0)] = 2; L[legs & (y <= 0)] = 1
# ---- the rest above the waist: torso garment
L[(L < 0) & (zr >= P.get('leg_force_z', 0.40))] = 0
# ---- fill leftovers by nearest labelled
lab = L >= 0; print('unlabeled', int((~lab).sum()))
if (~lab).any():
    t_ = cKDTree(co[lab][::3]); _, i_ = t_.query(co[~lab], k=1); L[~lab] = L[lab][::3][i_]
# ---- cleanup: majority vote among k nearest neighbours (removes texture speckle mislabels), never across head/hands
kd = cKDTree(co[::2]); sub = L[::2]
for it in range(P.get('smooth_iters', 2)):
    _, nn = kd.query(co, k=12)
    votes = sub[nn]
    maj = np.array([np.bincount(v, minlength=11).argmax() for v in votes])
    keep = np.isin(L, [3, 8]) & P.get('protect_head', True)
    L = np.where(keep, L, maj); sub = L[::2]
# ---- consistency: torso-labelled points outside the torso/arm boundary (and above the wrist) belong to the sleeve
for sg, armid in ((1, 5), (-1, 4)):
    bv, zlo = BV[sg]
    fix = (L == 0) & (np.sign(y) == sg) & (np.abs(y) > bv + P.get('consist_margin', 0.004) * H) & (z > zlo) & (zr < P['neck_z'])
    L[fix] = armid; print('side', sg, 'torso->sleeve consistency', int(fix.sum()))
np.save(WD + '/m_labels.npy', L.astype(np.int32))
print('counts', np.bincount(L, minlength=11).tolist())
# ---- preview splats
PAL = np.array([[230, 200, 40], [40, 90, 230], [90, 160, 255], [60, 30, 10], [220, 40, 40], [255, 140, 140], [40, 160, 60],
                [140, 230, 140], [250, 210, 180], [160, 40, 200], [230, 130, 255]], np.uint8)
def splat(view, colours, res=700):
    if view == 'front': u, v_, dep = -y, z, x
    elif view == 'back': u, v_, dep = y, z, -x
    elif view == 'left': u, v_, dep = x, z, y          # camera on +Y looking -Y? show left side
    else: u, v_, dep = -x, z, -y
    sc = res / (H * 1.05); W_ = int(res * 0.7)
    px = (u * sc + W_ / 2).astype(int); py = (res - 10 - v_ * sc).astype(int)
    img = np.full((res, W_, 3), 60, np.uint8); zb = np.full((res, W_), -1e9)
    o = np.argsort(dep)
    for i in o[::1]:
        pass
    ok = (px >= 0) & (px < W_) & (py >= 0) & (py < res)
    idx = np.nonzero(ok)[0]; idx = idx[np.argsort(dep[idx])]
    img[py[idx], px[idx]] = colours[idx]
    return img
cols_lab = PAL[L]
cols_tex = (np.clip(col, 0, 1) * 255).astype(np.uint8)
rows = []
for cc in (cols_lab, cols_tex):
    rows.append(np.hstack([splat(vw, cc) for vw in ('front', 'right', 'back', 'left')]))
Image.fromarray(np.vstack(rows)).save(WD + '/label_preview.png')
print('wrote preview')
