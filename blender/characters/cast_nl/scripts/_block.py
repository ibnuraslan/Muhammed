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
WR = {}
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
    L[arm] = armid
    print('side', sg, 'sleeve verts', int(arm.sum()), 'seam y %.3f' % (ytop / H))
# ---- legs: trouser colour below the waist, or anything below the crotch-ish height not yet labelled
legc = hsvbox(P['trouser']) & (zr < P['waist_z'])
legs = (legc | (zr < P.get('leg_force_z', 0.40))) & (L < 0)
L[legs & (y > 0)] = 2; L[legs & (y <= 0)] = 1
