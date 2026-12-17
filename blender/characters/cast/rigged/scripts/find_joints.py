"""Find skeleton joint positions on a cast mesh (A-pose, facing -Y, feet at z=0, metres).

python3 find_joints.py mesh.npz landmarks.json joints.json        (needs numpy + scipy)

mesh.npz comes from export_mesh.py (co, edges, tris). Body joints come from cross-section slices with standard
proportions as a guide; fingers come from geodesic-distance branches on the hand surface (a Reeb graph):
each finger tip is a geodesic maximum from the wrist, each branch is followed back to where it joins the palm,
and the centreline is the centroid of each geodesic level-set ring. Also writes per-vertex hand labels
(which finger / palm) used for the finger weights.
"""
import json
import sys

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra, connected_components

mesh, lmfile, out = sys.argv[1:4]
M = np.load(mesh)
co, E = M["co"].astype(np.float64), M["edges"]
lm = json.load(open(lmfile))
P = np.array(lm["landmarks_world"])
H = co[:, 2].max()
x, y, z = co.T
J = {}


def slab(z0, dz=0.006, sel=None):
    m = np.abs(z - z0) < dz
    if sel is not None:
        m &= sel
    return m


def clusters1d(vals, gap):
    o = np.argsort(vals)
    v = vals[o]
    cuts = np.nonzero(np.diff(v) > gap)[0]
    groups = np.split(o, cuts + 1)
    return groups


# ------------------------------------------------------------------ legs
# crotch: highest z where a slice through the legs splits into two clusters near the centre
legs = {}
crotch = None
for z0 in np.arange(0.40 * H, 0.56 * H, 0.004):
    m = np.nonzero(slab(z0, 0.004) & (np.abs(x) < 0.2))[0]
    g = clusters1d(x[m], 0.012)
    big = [gg for gg in g if len(gg) > 30]
    if len(big) >= 2 and x[m][big[0]].max() < 0 < x[m][big[-1]].min():
        crotch = z0
print("crotch z", crotch, crotch / H)
for side, s in (("L", 1), ("R", -1)):
    def leg_centroid(z0, dz=0.006):
        m = slab(z0, dz) & (x * s > 0.004) & (np.abs(x) < 0.2)
        # keep the leg cluster nearest the centre (exclude hands hanging beside the thigh)
        idx = np.nonzero(m)[0]
        g = clusters1d(x[idx] * s, 0.015)
        g = [gg for gg in g if len(gg) > 20]
        gg = idx[g[0]]
        return np.array([x[gg].mean(), 0.5 * (y[gg].min() + y[gg].max()), z0]), gg

    hip_z = crotch + 0.045 * H
    c_hi, _ = leg_centroid(crotch - 0.03 * H)
    knee_z = 0.285 * H
    c_kn, gk = leg_centroid(knee_z)
    # knee joint sits a bit behind the front of the knee
    c_kn[1] = y[gk].min() + 0.45 * (y[gk].max() - y[gk].min())
    ank_z = 0.05 * H
    c_an, ga = leg_centroid(0.075 * H)
    c_an[2] = ank_z
    # foot: points below 0.035H on this side
    fm = (z < 0.035 * H) & (x * s > 0.0) & (np.abs(x) < 0.25)
    fy = y[fm]
    toe_front = fy.min()
    heel = fy.max()
    flen = heel - toe_front
    ball = np.array([np.median(x[fm & (y < toe_front + 0.35 * flen)]), toe_front + 0.27 * flen, 0.022 * H])
    tip = np.array([ball[0], toe_front + 0.02, 0.018 * H])
    hipj = np.array([c_hi[0] * 0.92, c_hi[1], hip_z])
    J[f"UpLeg.{side}"] = hipj
    J[f"Leg.{side}"] = c_kn
    J[f"Foot.{side}"] = c_an
    J[f"Toe.{side}"] = ball
    J[f"ToeEnd.{side}"] = tip
    J[f"Heel.{side}"] = np.array([c_an[0], heel, 0.0])

# ------------------------------------------------------------------ spine
hipc = 0.5 * (J["UpLeg.L"] + J["UpLeg.R"])
neck_pivot_z = lm["neck_z"]


def torso_centroid(z0):
    m = np.nonzero(slab(z0, 0.006) & (np.abs(x) < 0.17))[0]
    g = clusters1d(x[m], 0.012)
    g = max(g, key=len)  # torso is the biggest cluster
    gg = m[g]
    return np.array([0.0, 0.5 * (y[gg].min() + y[gg].max()) + 0.1 * (y[gg].max() - y[gg].min()), z0])


J["Hips"] = np.array([0.0, hipc[1], hipc[2] + 0.02 * H])
J["Spine"] = torso_centroid(0.59 * H)
J["Spine1"] = torso_centroid(0.665 * H)
J["Spine2"] = torso_centroid(0.74 * H)
neck_base_z = 0.828 * H
J["Neck"] = torso_centroid(neck_base_z)
chin = P[152]
J["Head"] = np.array([0.0, J["Neck"][1] + 0.4 * (chin[1] - J["Neck"][1]) * 0 + 0.012, max(neck_pivot_z, chin[2] - 0.005)])
J["Head"][1] = 0.5 * (J["Neck"][1] + P[[234, 454]][:, 1].mean())   # between neck and the ear line
J["HeadTop"] = np.array([0.0, J["Head"][1], H])
print("spine", {k: np.round(J[k], 3).tolist() for k in ("Hips", "Spine", "Spine1", "Spine2", "Neck", "Head")})

# ------------------------------------------------------------------ arms
arm_pts = {}
for side, s in (("L", 1), ("R", -1)):
    cl = []
    for z0 in np.arange(0.76 * H, 0.33 * H, -0.004):
        m = np.nonzero(slab(z0, 0.003) & (x * s > 0.05))[0]
        if len(m) < 10:
            if cl and z0 < cl[0][2] - 0.2 * H:
                break
            continue
        xs = np.sort(x[m] * s)
        dx = np.diff(xs)
        gaps = np.nonzero(dx > 0.010)[0]
        if len(gaps):
            gaps = [gaps[np.argmax(dx[gaps])]]   # the widest gap is the one between body and arm
        if not len(gaps):
            if cl and z0 < cl[0][2] - 0.2 * H:   # below the thigh gap the hand is gone
                break
            continue
        cut = 0.5 * (xs[gaps[0]] + xs[gaps[0] + 1])
        if cut > 0.23:
            continue
        outer = m[x[m] * s > cut]
        if len(outer) < 8:
            continue
        cl.append([x[outer].mean(), 0.5 * (y[outer].min() + y[outer].max()), z0, np.ptp(x[outer]) + np.ptp(y[outer]), len(outer), cut])
    cl = np.array(cl)
    arm_cut = cl[:, [2, 5]].copy()
    # keep the longest run of consecutive slices (drops sleeve fragments above the armpit)
    brk = np.nonzero(np.diff(cl[:, 2]) < -0.0045 * 1.5)[0]
    runs = np.split(np.arange(len(cl)), brk + 1)
    cl = cl[max(runs, key=len)]
    k = 5
    sm = cl.copy()
    for c in (0, 1):
        sm[:, c] = np.convolve(np.pad(cl[:, c], k, mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), "valid")
    cl = sm
    arm_pts[side] = cl
    J[f"_armcut_{side}"] = arm_cut
    armpit_z = cl[0, 2]
    # shoulder joint: under the shoulder top, ~0.093H from the midline (humeral head)
    sx = s * 0.093 * H
    band = (np.abs(x - sx) < 0.012) & (z > armpit_z)
    top = z[band].max()
    sh_z = top - 0.04 * H
    ys = y[band & (np.abs(z - sh_z) < 0.02)]
    sh = np.array([sx, 0.5 * (ys.min() + ys.max()), sh_z])
    # walk the centreline for the elbow and wrist
    pts = np.vstack([sh, cl[:, :3]])
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    arc = np.r_[0, np.cumsum(seg)]
    el = np.array([np.interp(0.185 * H, arc, pts[:, k]) for k in range(3)])
    # wrist: narrowest slice in the expected range
    lo, hi = 0.185 * H + 0.125 * H, 0.185 * H + 0.165 * H
    wsel = (arc[1:] > lo) & (arc[1:] < hi)
    widths = cl[:, 3]
    iw = np.nonzero(wsel)[0]
    iw = iw[np.argmin(widths[iw])] if len(iw) else np.searchsorted(arc[1:], 0.185 * H + 0.15 * H)
    wr = cl[iw, :3]
    J[f"Arm.{side}"] = sh
    J[f"ForeArm.{side}"] = el
    J[f"Hand.{side}"] = wr
    J[f"Shoulder.{side}"] = np.array([s * 0.025, J["Spine2"][1] - 0.005, sh_z + 0.005])
    print(side, "shoulder", sh.round(3), "elbow", el.round(3), "wrist", wr.round(3), "armpit z", armpit_z)

# ------------------------------------------------------------------ hands (geodesic branches)
labels = {}
n = len(co)
for side, s in (("L", 1), ("R", -1)):
    wr = J[f"Hand.{side}"]
    el = J[f"ForeArm.{side}"]
    d = (wr - el) / np.linalg.norm(wr - el)
    t = (co - wr) @ d
    near = np.linalg.norm(co - wr, axis=1) < 0.30
    hand = np.nonzero(near & (t > -0.03) & (x * s > 0.08))[0]
    loc = -np.ones(n, np.int64)
    loc[hand] = np.arange(len(hand))
    em = (loc[E[:, 0]] >= 0) & (loc[E[:, 1]] >= 0)
    e = loc[E[em]]
    w = np.linalg.norm(co[hand][e[:, 0]] - co[hand][e[:, 1]], axis=1)
    G = coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(len(hand),) * 2).tocsr()
    nc, comp = connected_components(G, directed=False)
    main = np.bincount(comp).argmax()
    src = np.nonzero((t[hand] < -0.025) & (comp == main))[0]
    keep = comp == main
    hand = hand[keep]
    loc = -np.ones(n, np.int64)
    loc[hand] = np.arange(len(hand))
    em = (loc[E[:, 0]] >= 0) & (loc[E[:, 1]] >= 0)
    e = loc[E[em]]
    w = np.linalg.norm(co[hand][e[:, 0]] - co[hand][e[:, 1]], axis=1)
    G = coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(len(hand),) * 2).tocsr()
    t_h = t[hand]
    src = np.nonzero(t_h < -0.025)[0]
    print(side, "hand component verts", len(hand))
    gd = dijkstra(G, indices=src, min_only=True)
    gd[~np.isfinite(gd)] = -1
    # tips: local maxima of geodesic distance (no higher vertex within 2.5 cm geodesic)
    order = np.argsort(-gd)
    tips = []
    banned = np.zeros(len(hand), bool)
    for i in order:
        if gd[i] < 0.08 or len(tips) >= 5:
            break
        if banned[i]:
            continue
        loc_d = dijkstra(G, indices=[i], limit=0.03)[0]
        nb = np.isfinite(loc_d) & (loc_d < 0.012)
        if gd[nb].max() <= gd[i] + 1e-9:
            tips.append(i)
        banned |= np.isfinite(loc_d) & (loc_d < 0.03)
    print(side, "tips", len(tips), [round(gd[i], 3) for i in tips])
    # level-set rings: bucket by geodesic distance, components per bucket
    step = 0.004
    bins = np.floor(np.maximum(gd, 0) / step).astype(int)
    # vertex adjacency restricted to same bin -> ring components
    same = bins[e[:, 0]] == bins[e[:, 1]]
    ee = e[same]
    R = coo_matrix((np.ones(len(ee) * 2), (np.r_[ee[:, 0], ee[:, 1]], np.r_[ee[:, 1], ee[:, 0]])), shape=(len(hand),) * 2)
    _, ring = connected_components(R, directed=False)
    ring_c = np.zeros((ring.max() + 1, 3))
    ring_n = np.bincount(ring, minlength=ring.max() + 1)
    for k in range(3):
        ring_c[:, k] = np.bincount(ring, weights=co[hand][:, k], minlength=ring.max() + 1) / np.maximum(ring_n, 1)
    # ring graph: rings in adjacent bins that share an edge
    cross = e[bins[e[:, 0]] != bins[e[:, 1]]]
    ra, rb = ring[cross[:, 0]], ring[cross[:, 1]]
    ring_bin = np.zeros(ring.max() + 1, int)
    ring_bin[ring] = bins
    lower = {}
    for a_, b_ in zip(ra, rb):
        if ring_bin[a_] < ring_bin[b_]:
            a_, b_ = b_, a_
        if ring_bin[a_] == ring_bin[b_] + 1:
            lower.setdefault(a_, set()).add(b_)
    fingers = []
    for ti in tips:
        r = ring[ti]
        chain = [r]
        while True:
            lw = lower.get(chain[-1])
            if not lw:
                break
            nxt = max(lw, key=lambda q: ring_n[q])
            chain.append(nxt)
            if ring_n[nxt] > 6 * np.median([ring_n[c] for c in chain[:-1]]) and len(chain) > 6:
                break
        fingers.append(chain)
    # the branch joins the palm where the ring is shared by other branches
    all_r = {}
    for fi, ch in enumerate(fingers):
        for r in ch:
            all_r.setdefault(r, set()).add(fi)
    fdata = []
    for fi, ch in enumerate(fingers):
        own = []
        for r in ch:
            if len(all_r[r]) > 1:
                break
            own.append(r)
        cen = ring_c[own]
        fdata.append({"tip": co[hand][tips[fi]], "rings": own, "cen": cen, "len": np.linalg.norm(np.diff(cen, axis=0), axis=1).sum()})
    # thumb: the branch whose root is closest to the wrist in geodesic terms with the most forward (-Y) tip
    root_gd = [ring_bin[f["rings"][-1]] * step for f in fdata]
    thumb = int(np.argmin([f["tip"][1] for f in fdata]))
    others = [i for i in range(len(fdata)) if i != thumb]
    # order the four fingers: index is nearest the thumb
    tt = fdata[thumb]["cen"][-1]
    others.sort(key=lambda i: np.linalg.norm(fdata[i]["cen"][-1] - tt))
    names = ["Index", "Middle", "Ring", "Pinky"]
    lab = np.full(len(hand), -1)
    # palm normal: PCA of palm verts (between wrist and knuckles)
    knuck = np.array([fdata[i]["cen"][-1] for i in others])
    palm_c = 0.5 * (wr + knuck.mean(0))
    pm = np.linalg.norm(co[hand] - palm_c, axis=1) < 0.045
    pv = co[hand][pm] - co[hand][pm].mean(0)
    evals, evecs = np.linalg.eigh(pv.T @ pv)
    pn = evecs[:, 0]
    if pn[0] * s > 0:          # point the normal to the outside (back of the hand faces outward-ish)
        pn = -pn
    J[f"PalmNormal.{side}"] = pn  # points from the back of the hand toward the palm (inward)
    for fname, fi in [("Thumb", thumb)] + list(zip(names, others)):
        f = fdata[fi]
        cen = f["cen"][::-1]                   # root -> tip
        tip = f["tip"]
        pts = np.vstack([cen, tip])
        seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
        arc = np.r_[0, np.cumsum(seg)]
        Lf = arc[-1]
        if fname == "Thumb":
            # the free branch starts at the thumb's MCP; the CMC joint sits 45% of the way to it from the wrist
            mcp = pts[0]
            cmc = wr + 0.45 * (mcp - wr) + 0.006 * pn
            j1 = mcp
            j2 = np.array([np.interp(0.52 * Lf, arc, pts[:, k]) for k in range(3)])
            J[f"Thumb1.{side}"], J[f"Thumb2.{side}"], J[f"Thumb3.{side}"] = cmc, j1, j2
            J[f"ThumbEnd.{side}"] = tip
        else:
            # the free branch starts at the finger web, ~1.6 cm past the knuckle: back up toward the wrist
            dirr = pts[min(3, len(pts) - 1)] - pts[0]
            dirr /= np.linalg.norm(dirr)
            mcp = pts[0] - 0.016 * dirr - 0.004 * pn
            Lt = Lf + 0.016
            j2 = np.array([np.interp(0.46 * Lt - 0.016, arc, pts[:, k]) for k in range(3)])
            j3 = np.array([np.interp(0.74 * Lt - 0.016, arc, pts[:, k]) for k in range(3)])
            J[f"{fname}1.{side}"], J[f"{fname}2.{side}"], J[f"{fname}3.{side}"] = mcp, j2, j3
            J[f"{fname}End.{side}"] = tip
        for r in f["rings"]:
            lab[ring == r] = ["Thumb", "Index", "Middle", "Ring", "Pinky"].index(fname)
        print(side, fname, "len %.3f" % Lf, "rings", len(f["rings"]))
    labels[side] = {"verts": hand.tolist(), "label": lab.tolist(), "gd": gd.tolist()}

# wrist from the knuckles: the middle knuckle sits ~0.05H past the wrist along the forearm
for side in ("L", "R"):
    el, wr0, mk = J[f"ForeArm.{side}"], J[f"Hand.{side}"], J[f"Middle1.{side}"]
    d = (mk - el) / np.linalg.norm(mk - el)
    wr = mk - d * 0.05 * H
    # keep it on the forearm centreline: project the knuckle offset onto the elbow->wrist line
    tt = (wr - el) @ d
    J[f"Hand.{side}"] = el + tt * d
    sh = J[f"Arm.{side}"]
    ez = sh[2] - 0.56 * (sh[2] - J[f"Hand.{side}"][2])
    cl = arm_pts[side]
    o_ = np.argsort(cl[:, 2])
    J[f"ForeArm.{side}"] = np.array([np.interp(ez, cl[o_, 2], cl[o_, 0]), np.interp(ez, cl[o_, 2], cl[o_, 1]) + 0.008, ez])
    print(side, "elbow", J[f"ForeArm.{side}"].round(3))
    print(side, "wrist (from knuckles)", J[f"Hand.{side}"].round(3), "was", wr0.round(3))
armcut = {k[8:]: v.tolist() for k, v in J.items() if k.startswith("_armcut_")}
for k in list(J):
    if k.startswith("_armcut_"):
        del J[k]
json.dump({"armcut": armcut, "joints": {k: list(map(float, v)) for k, v in J.items()}, "H": float(H), "crotch": float(crotch)},
          open(out, "w"), indent=1)
np.savez(out.replace(".json", "_handlabels.npz"),
         **{f"{s}_verts": np.array(labels[s]["verts"]) for s in labels},
         **{f"{s}_label": np.array(labels[s]["label"]) for s in labels},
         **{f"{s}_gd": np.array(labels[s]["gd"]) for s in labels})
print("saved", out)
