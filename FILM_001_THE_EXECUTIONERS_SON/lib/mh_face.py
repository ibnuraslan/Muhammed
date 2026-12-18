"""MakeHuman (MPFB2, CC0) animation head for Tripo characters.

Tripo face meshes have no eye sockets, lids or mouth topology, so expressions made on them smear. This module
replaces the face/head SKIN of a rigged Tripo character with the MakeHuman base-mesh head (clean edge loops round
eyes and mouth), real eyeballs, teeth and tongue, conformed to the Tripo face so the character keeps its identity:

  build_mh        MPFB human (macro + stylisation targets) + CC0 eyes / teeth / tongue; expression-unit targets
  conform         landmark thin-plate-spline warp (eyes, mouth corners, nose, cheeks, ears) then a smoothed
                  projection of the cheeks / jaw / nose / forehead / neck onto the Tripo surface (eyes and lips keep
                  the MakeHuman structure); skull / neck under hair and collar is tucked inside the Tripo shell
  cut_tripo_skin  the Tripo face / ear / neck skin under the new head is deleted (hair, collar, costume kept)
  head_texture    clean albedo in MakeHuman UV space: Tripo skin tone + Tripo brows (projected, cleaned) + lips
  head_material   smooth cel: two tones + soft terminator, warm shadow, no brush noise on the face
  mh_face_rig     shape keys from the MakeHuman expression units (+ tuned combinations), hooked to the SAME
                  'face' control-bone properties as tripo_rig.face_rig (set_expression API unchanged); jaw / eye /
                  tongue bones moved into the new head; eyes aim at eye_target; teeth + tongue ride head / jaw.

Assets: MakeHuman base mesh, targets (incl. expression units), eyes, teeth, tongue - MakeHuman system assets,
CC0 1.0 (https://github.com/makehumancommunity/makehuman-assets, LICENSE: CC0). MPFB2 code is GPL but is only used
as a build tool; nothing of it is shipped in the .blend data.
"""
import math
import os

import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

import tripo_rig as T

UNITS_DIR = "expression/units/caucasian"
FACE_BONE_PREFIX = ("jaw", "special", "oris", "tongue", "levator", "eye", "orbicularis", "temporalis", "oculi",
                    "risorius")


def _units_path():
    import bl_ext.user_default.mpfb as m
    return os.path.join(os.path.dirname(m.__file__), "data", "targets", UNITS_DIR)


# ============================================================================================ MakeHuman build
def _eval_co(obj):
    """Object-data shape-key mix (no modifiers) in world space."""
    dg = bpy.context.evaluated_depsgraph_get()
    mods = [(m, m.show_viewport) for m in obj.modifiers]
    for m, _ in mods:
        m.show_viewport = False
    bpy.context.view_layer.update()
    dg.update()
    ev = obj.evaluated_get(dg)
    me = ev.to_mesh()
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    ev.to_mesh_clear()
    for m, s in mods:
        m.show_viewport = s
    co = co.reshape(-1, 3)
    M = np.array(obj.matrix_world)
    return co @ M[:3, :3].T + M[:3, 3]


def build_mh(cfg):
    """MPFB human -> dict with the head part as arrays (world space, MakeHuman scale)."""
    import mpfb_tools as MT
    body, mrig = MT.build_human("MHsrc", cfg.get("macro", {}), cfg.get("targets"), rig="default")
    eq = MT.equip(body, eyes=cfg.get("iris", "brown"), eyelashes=None, teeth=True, tongue=True)
    from bl_ext.user_default.mpfb.services.targetservice import TargetService as TS
    U = _units_path()
    units = sorted(f[:-10] for f in os.listdir(U) if f.endswith(".target.gz"))
    for n in units:
        TS.load_target(body, os.path.join(U, n + ".target.gz"), weight=0.0, name="u_" + n)
    kb = body.data.shape_keys.key_blocks
    P0 = _eval_co(body)
    deltas = {}
    for n in units:
        kb["u_" + n].value = 1.0
        deltas[n] = _eval_co(body) - P0
        kb["u_" + n].value = 0.0
    names = [g.name for g in body.vertex_groups]
    W = T.weights_array(body, names)
    gi = {n: i for i, n in enumerate(names)}
    # ---- head part: body (no helpers), weighted to the neck / head / face bones
    headish = [gi[n] for n in names if n in ("head", "neck01", "neck02", "neck03") or n.startswith(FACE_BONE_PREFIX)]
    isbody = W[:, gi["body"]] > 0.5
    hw = W[:, headish].sum(1)
    neck1 = np.array(mrig.matrix_world @ mrig.data.bones["neck01"].head_local)
    keep = isbody & (hw > cfg.get("neck_w", 0.3)) & (P0[:, 2] > neck1[2] - cfg.get("neck_extra", 0.03))
    me = body.data
    idx = np.where(keep)[0]
    remap = -np.ones(len(P0), np.int64)
    remap[idx] = np.arange(len(idx))
    faces, uvs = [], []
    uvl = me.uv_layers.active.data
    for poly in me.polygons:
        vs = list(poly.vertices)
        if all(remap[v] >= 0 for v in vs):
            faces.append([int(remap[v]) for v in vs])
            uvs.append([tuple(uvl[li].uv) for li in poly.loop_indices])
    out = dict(P=P0[idx], faces=faces, uvs=uvs, W={n: W[idx, gi[n]] for n in names if W[idx, gi[n]].max() > 1e-4},
               deltas={k: d[idx] for k, d in deltas.items()}, body=body, rig=mrig)
    # bones (world)
    out["bones"] = {b.name: (np.array(mrig.matrix_world @ b.head_local), np.array(mrig.matrix_world @ b.tail_local),
                             b.parent.name if b.parent else None) for b in mrig.data.bones}
    # proxies
    out["proxies"] = {}
    for k in ("eyes", "teeth", "tongue"):
        o = eq.get(k)
        if o is None:
            continue
        Pp = _eval_co(o)
        pn = [g.name for g in o.vertex_groups]
        Wp = T.weights_array(o, pn)
        out["proxies"][k] = dict(obj=o, P=Pp, W={n: Wp[:, i] for i, n in enumerate(pn)})
    # landmarks (MakeHuman: +X = character left, faces -Y)
    P = out["P"]
    lips = out["W"].get("lips", np.zeros(len(P)))
    eyes = out["proxies"]["eyes"]
    lm = {}
    for S, sg in (("L", 1), ("R", -1)):
        e = eyes["P"][eyes["W"]["eye." + S] > 0.5]
        if np.median(e[:, 0]) * sg < 0:          # side convention check
            e = eyes["P"][eyes["W"]["eye." + ("R" if S == "L" else "L")] > 0.5]
        c = (e.min(0) + e.max(0)) / 2
        lm["eyec." + S] = c
        lm["eye." + S] = np.array((c[0], e[:, 1].min(), c[2]))
        lm["eye_r"] = float((e.max(0) - e.min(0)).mean() / 2)
        lv = P[(lips > 0.5) & (P[:, 0] * sg > 0)]
        cn = lv[np.argmax(lv[:, 0] * sg)]
        lm["mouth." + S] = cn
    mz = (lm["mouth.L"][2] + lm["mouth.R"][2]) / 2
    cen = np.abs(P[:, 0]) < 0.004
    lc = P[cen & (lips > 0.3)]
    lm["mouth"] = np.array((0.0, lc[:, 1].min(), mz))
    ez = lm["eye.L"][2]
    m = cen & (P[:, 2] < ez) & (P[:, 2] > mz)
    lm["nose"] = P[m][np.argmin(P[m][:, 1])]
    # chin: lowest point of the front of the face on the centre line (2 cm behind the lips at most)
    m = cen & (P[:, 2] < mz) & (P[:, 1] < lm["mouth"][1] + 0.02)
    lm["chin_f"] = P[m][np.argmin(P[m][:, 2])]
    out["lm"] = lm
    return out


# ============================================================================================ warp
def tps_fit(src, dst, reg=0.0):
    """3-D thin-plate (biharmonic, U=r) spline src->dst with an affine part."""
    n = len(src)
    K = np.linalg.norm(src[:, None] - src[None], axis=2) + reg * np.eye(n)
    Pm = np.hstack([np.ones((n, 1)), src])
    A = np.zeros((n + 4, n + 4))
    A[:n, :n], A[:n, n:], A[n:, :n] = K, Pm, Pm.T
    b = np.zeros((n + 4, 3))
    b[:n] = dst
    sol = np.linalg.solve(A, b)
    return src.copy(), sol


def tps_apply(model, X):
    src, sol = model
    n = len(src)
    out = np.empty_like(X)
    for i in range(0, len(X), 20000):
        x = X[i:i + 20000]
        K = np.linalg.norm(x[:, None] - src[None], axis=2)
        out[i:i + 20000] = K @ sol[:n] + np.hstack([np.ones((len(x), 1)), x]) @ sol[n:]
    return out


def _similarity(A, B):
    """Least-squares similarity A->B (Umeyama). Returns s, R, t."""
    ca, cb = A.mean(0), B.mean(0)
    a, b = A - ca, B - cb
    U, S, Vt = np.linalg.svd(b.T @ a)
    d = np.sign(np.linalg.det(U @ Vt))
    D = np.diag([1, 1, d])
    R = U @ D @ Vt
    s = (S * np.diag(D)).sum() / (a ** 2).sum()
    return s, R, cb - s * R @ ca


def _tripo_side_points(P, F, hh):
    """Cheek/ear width of the Tripo head at eye and mouth height (skin surface extremes)."""
    out = {}
    for key, z in (("ear", F["eye.L"].z - 0.10 * hh), ("cheek", F["mouth"].z + 0.02 * hh)):
        m = (np.abs(P[:, 2] - z) < 0.01 * hh) & (P[:, 1] < F["eye.L"].y + 0.55 * hh)
        q = P[m]
        for S, sg in (("L", 1), ("R", -1)):
            qs = q[q[:, 0] * sg > 0]
            out[key + "." + S] = qs[np.argmax(qs[:, 0] * sg)] if len(qs) else None
    return out


def conform(mh, tobj, F, cfg):
    """Warp the MakeHuman head onto the Tripo head. Returns dict(P, deltas, proxies, bones, masks)."""
    hh = F["top"].z - F["chin"].z
    lm = mh["lm"]
    Pt = T._co(tobj)
    E = T.edges_array(tobj)
    # Tripo surface, lightly smoothed (Tripo triangles are lumpy) for the projection
    Ps = T.laplacian(tobj, Pt, np.full(len(Pt), 0.5), cfg.get("tripo_smooth", 20), E)
    tris, _uv = T.tri_data(tobj)
    bvh = BVHTree.FromPolygons([tuple(p) for p in Ps], tris.tolist())
    bvh_raw = BVHTree.FromPolygons([tuple(p) for p in Pt], tris.tolist())
    # ---- landmarks: MakeHuman (src) -> Tripo (dst). Only the frontal-plane (x, z) layout of the features is
    # taken from Tripo; depth keeps the MakeHuman relief (sockets, lip curvature) and the projection below
    # matches the outer surface. Tripo's flat painted face would otherwise crush the mouth / eyes.
    fo = cfg.get("lm_off", {})
    sgv = lambda S: np.array((1 if S == "L" else -1, 1, 1))
    tgt = {}
    for S in ("L", "R"):
        tgt["eye." + S] = np.array(F["eye." + S]) + np.array(fo.get("eye", (0, 0, 0))) * hh * sgv(S)
        tgt["mouth." + S] = np.array(F["mouth." + S]) + np.array(fo.get("mouth_c", (0, 0, 0))) * hh * sgv(S)
    for S in ("L", "R"):                                     # symmetric
        o = "R" if S == "L" else "L"
        for k in ("eye.", "mouth."):
            a_, b_ = tgt[k + S], tgt[k + o]
            tgt[k + S] = np.array(((abs(a_[0]) + abs(b_[0])) / 2 * (1 if S == "L" else -1), (a_[1] + b_[1]) / 2, (a_[2] + b_[2]) / 2))
    tgt["nose"] = np.array(F["nose"]) * np.array((0, 1, 1)) + np.array(fo.get("nose", (0, 0, 0))) * hh
    tgt["mouth"] = np.array(F["mouth"]) + np.array(fo.get("mouth", (0, 0, 0))) * hh
    cen = np.abs(Pt[:, 0]) < 0.006 * hh
    mz = F["mouth"].z
    m = cen & (Pt[:, 2] < mz) & (Pt[:, 2] > mz - 0.4 * hh) & (Pt[:, 1] < F["mouth"].y + 0.02)
    tgt["chin_f"] = Pt[m][np.argmin(Pt[m][:, 2])] * np.array((0, 1, 1)) + np.array(fo.get("chin", (0, 0, 0))) * hh
    sp = _tripo_side_points(Pt, F, hh)
    keys = ["eye.L", "eye.R", "mouth.L", "mouth.R", "mouth", "nose", "chin_f"]
    A_ = np.array([lm[k] for k in keys])
    B_ = np.array([tgt[k] for k in keys])
    # anisotropic scale + translation (no rotation): x from the eye spacing, z from eye -> chin
    ex_m, ex_t = lm["eye.L"][0] - lm["eye.R"][0], tgt["eye.L"][0] - tgt["eye.R"][0]
    sz = (tgt["eye.L"][2] - tgt["chin_f"][2]) / (lm["eye.L"][2] - lm["chin_f"][2])
    sx = cfg.get("sx_mix", 0.5) * ex_t / ex_m + (1 - cfg.get("sx_mix", 0.5)) * sz
    sy = cfg.get("sy", (sx + sz) / 2)
    Sv = np.array((sx, sy, sz)) * cfg.get("head_scale", 1.0)
    t = np.array((0.0, (tgt["eye.L"][1] - Sv[1] * lm["eye.L"][1]) + cfg.get("depth_off", 0.0) * hh,
                  np.mean(B_[:, 2] - Sv[2] * A_[:, 2])))
    s, R = float(Sv.mean()), np.eye(3)
    sim = lambda X: X * Sv + t
    src, dst = [], []
    for k in keys:
        q = sim(lm[k][None])[0]
        if k == "chin_f":
            q[2] = tgt[k][2]
        else:
            q[0], q[2] = tgt[k][0], tgt[k][2]
        src.append(lm[k]); dst.append(q)
    P = mh["P"]
    Ps0 = sim(P)
    for key in ("ear", "cheek"):
        z = F["eye.L"].z - 0.10 * hh if key == "ear" else F["mouth"].z + 0.02 * hh
        mm = np.abs(Ps0[:, 2] - z) < 0.01 * hh
        if sp.get(key + ".L") is None or sp.get(key + ".R") is None:
            continue
        wx = (abs(sp[key + ".L"][0]) + abs(sp[key + ".R"][0])) / 2
        for S, sg in (("L", 1), ("R", -1)):
            q = Ps0[mm & (Ps0[:, 0] * sg > 0)]
            a_ = q[np.argmax(q[:, 0] * sg)]
            b_ = a_.copy()
            b_[0] = a_[0] + cfg.get(key + "_fit", 0.6 if key == "ear" else 0.8) * (sg * wx - a_[0])
            src.append((a_ - t) / Sv); dst.append(b_)
    for a_ in (np.array((0, lm["eye.L"][1] + 0.12, lm["eye.L"][2] + 0.10)), np.array((0, lm["eye.L"][1] + 0.20, lm["eye.L"][2])),
               np.array((0, lm["eye.L"][1] + 0.10, lm["eye.L"][2] - 0.17))):
        src.append(a_); dst.append(sim(a_[None])[0])
    src_a, dst_a = np.array(src), np.array(dst)
    model = tps_fit(src_a, dst_a, reg=cfg.get("tps_reg", 0.0))
    Pw = tps_apply(model, P)
    # ---- region masks on the MakeHuman head (rest, after warp)
    W = mh["W"]
    nP = len(P)
    scalp = W.get("scalp", np.zeros(nP))
    ears = W.get("ears", np.zeros(nP))
    eL = tps_apply(model, np.array([lm["eyec.L"], lm["eyec.R"]]))
    er = lm["eye_r"] * s
    d_eye = np.minimum(np.linalg.norm(Pw - eL[0], axis=1), np.linalg.norm(Pw - eL[1], axis=1))
    eye_keep = T._smoothstep(3.6 * er, 2.0 * er, d_eye)                      # eyes keep MakeHuman structure
    mc = tps_apply(model, lm["mouth"][None])[0]
    mw = abs(F["mouth.L"].x)
    dm = np.sqrt(((Pw[:, 0] - mc[0]) / (1.5 * mw)) ** 2 + ((Pw[:, 2] - mc[2]) / (0.9 * mw)) ** 2)
    mouth_keep = T._smoothstep(cfg.get("mouth_keep", 2.6), 1.0, dm) * (Pw[:, 1] < mc[1] + 0.25 * hh)
    nostril = T._smoothstep(0.05 * hh, 0.02 * hh, np.linalg.norm(Pw - tps_apply(model, lm["nose"][None])[0], axis=1))
    # vertices inside the mouth / eye sockets never project
    keep_struct = np.clip(np.maximum.reduce([eye_keep, mouth_keep, ears, nostril * 0.6]), 0, 1)
    # ---- conform: iterative closest-point pull onto the (smoothed) Tripo surface, displacement field smoothed
    Eh = _edges(mh["faces"], nP)
    face_w = (1 - keep_struct) * (1 - scalp)
    Pc = Pw.copy()
    maxd = cfg.get("proj_max", 0.15) * hh
    for it in range(cfg.get("proj_iters", 6) if cfg.get("project", True) else 0):
        tgt = np.empty_like(Pc)
        ok = np.zeros(nP)
        tm = bpy.data.meshes.new("_tmpn")
        tm.from_pydata([tuple(p) for p in Pc], [], mh["faces"])
        tm.update()
        Nv = np.empty(nP * 3)
        tm.vertices.foreach_get("normal", Nv)
        Nv = Nv.reshape(-1, 3)
        bpy.data.meshes.remove(tm)
        for i in range(nP):
            if face_w[i] < 1e-3:
                tgt[i] = Pc[i]
                continue
            c = bvh.find_nearest(Vector(Pc[i]), maxd)
            # only surfaces facing the same way (no snapping of the under-chin onto the chin tip)
            if c[0] is not None and np.dot(np.array(c[1]), Nv[i]) > cfg.get("proj_ndot", 0.5):
                tgt[i] = c[0]
                ok[i] = 1
            else:
                tgt[i] = Pc[i]
        # where nothing was found, take the neighbours' displacement (no step at the edge of the projected area)
        d = (tgt - Pc) * ok[:, None]
        wsum = ok.copy()
        for _ in range(cfg.get("disp_smooth", 16)):
            d = _lap(d, Eh, 0.5, nP)
            wsum = _lap(wsum[:, None], Eh, 0.5, nP)[:, 0]
        d = d / np.maximum(wsum, 0.15)[:, None] * np.clip(wsum / 0.15, 0, 1)[:, None] * face_w[:, None]
        Pc = Pc + 0.7 * d
    disp = Pc - Pw
    # symmetric (Tripo faces are slightly asymmetric - a smirk, a tilted jaw); MakeHuman is symmetric
    if cfg.get("symmetric", True):
        kd = KDTree(nP)
        for i, p in enumerate(P):
            kd.insert(p, i)
        kd.balance()
        mir = np.array([kd.find(Vector((-p[0], p[1], p[2])))[1] for p in P])
        disp = (disp + disp[mir] * np.array((-1, 1, 1))) / 2
        Pc = Pw + disp
    return dict(P=Pc, model=model, s=s, R=R, t=t, disp=disp, keep=keep_struct, face_w=face_w, scalp=scalp,
                bvh=bvh_raw, Pt=Pt, tris=tris, eyes_c=eL, eye_r=er, Eh=Eh, mouth_c=mc, mouth_w=mw,
                nose_c=tps_apply(model, lm["nose"][None])[0])


def _edges(faces, n):
    E = set()
    for f in faces:
        for i in range(len(f)):
            a, b = f[i], f[(i + 1) % len(f)]
            E.add((min(a, b), max(a, b)))
    return np.array(sorted(E))


def _lap(X, E, amt, n, w=None):
    acc = np.zeros_like(X)
    np.add.at(acc, E[:, 0], X[E[:, 1]])
    np.add.at(acc, E[:, 1], X[E[:, 0]])
    deg = np.bincount(E.ravel(), minlength=n).astype(float)
    deg[deg == 0] = 1
    avg = acc / deg[:, None]
    a = amt if w is None else (amt * w)[:, None]
    return X + (avg - X) * a


# ============================================================================================ objects
def _mesh_obj(name, P, faces, uvs=None, coll=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in P], [], faces)
    if uvs is not None:
        ul = me.uv_layers.new(name="UVMap")
        flat = [uv for f in uvs for uv in f]
        ul.data.foreach_set("uv", np.array(flat, dtype=np.float32).ravel())
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(o)
    return o


def _proxy_mesh(o):
    """(P local->world already given separately), faces, uvs of a proxy object."""
    me = o.data
    faces = [list(p.vertices) for p in me.polygons]
    uvl = me.uv_layers.active.data if me.uv_layers.active else None
    uvs = [[tuple(uvl[li].uv) for li in p.loop_indices] for p in me.polygons] if uvl else None
    return faces, uvs


def _parts(faces, n):
    """Connected components (vertex labels)."""
    parent = np.arange(n)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for f in faces:
        r = find(f[0])
        for v in f[1:]:
            rv = find(v)
            if rv != r:
                parent[rv] = r
    return np.array([find(i) for i in range(n)])


def warp_all(mh, C, cfg):
    """Warp shape-key deltas and proxies with the same map as the head."""
    model = C["model"]
    P = mh["P"]
    Pw = tps_apply(model, P)
    D = {}
    for k, d in mh["deltas"].items():
        if np.abs(d).max() < 1e-7:
            continue
        D[k] = tps_apply(model, P + d) - Pw
    kd = KDTree(len(P))
    for i, p in enumerate(C["P"]):
        kd.insert(p, i)
    kd.balance()
    prox = {}
    for k, pr in mh["proxies"].items():
        Pp = pr["P"]
        if k == "eyes":
            faces, uvs = _proxy_mesh(pr["obj"])
            lab = _parts(faces, len(Pp))
            Q = np.empty_like(Pp)
            for S, ci in (("L", 0), ("R", 1)):
                c0 = mh["lm"]["eyec." + S]
                c1 = C["eyes_c"][ci]
                # follow the conformed lids around this eye
                near = np.linalg.norm(C["P"] - c1, axis=1) < 1.3 * C["eye_r"]
                c1 = c1 + (C["disp"][near].mean(0) if near.any() else 0)
                sel = np.zeros(len(Pp), bool)
                for l in np.unique(lab):
                    m = lab == l
                    if np.linalg.norm(Pp[m].mean(0) - c0) < 0.6 * mh["lm"]["eye_r"] * 2:
                        sel |= m
                es = cfg.get("eye_scale", 1.0)
                Q[sel] = c1 + C["s"] * es * ((C["R"] @ (Pp[sel] - c0).T).T)
            prox[k] = Q
        else:
            # teeth / tongue: local affine of the warp at the mouth (no stretching toward the throat) plus the
            # mean displacement of the lips
            c0 = mh["lm"]["mouth"] + np.array((0, 0.015, 0))
            J = np.zeros((3, 3))
            hstep = 0.005
            for a in range(3):
                e = np.zeros(3)
                e[a] = hstep
                J[:, a] = (tps_apply(model, (c0 + e)[None])[0] - tps_apply(model, (c0 - e)[None])[0]) / (2 * hstep)
            J = J * cfg.get("teeth_scale", 0.85)
            lipv = mh["W"].get("lips", np.zeros(len(P))) > 0.5
            off = C["disp"][lipv].mean(0) if lipv.any() else 0
            Q = tps_apply(model, c0[None])[0] + off + (J @ (Pp - c0).T).T
            prox[k] = Q
    bones = {}
    for b, (h, t, par) in mh["bones"].items():
        hw, tw = tps_apply(model, np.array([h, t]))
        bones[b] = (hw, tw, par)
    return D, prox, bones


def tripo_skin_cut(tobj, img, head, C, F, cfg, mh_lm=None):
    """Delete the Tripo face / ear / neck skin under the new head. Returns per-vertex 'kept' flags of the
    deleted-before mesh (for tucking) via the object attribute; hair / costume / hands stay."""
    hh = F["top"].z - F["chin"].z
    Pt = T._co(tobj)
    rgb = T.vertex_rgb(tobj, img)
    # skin tone: cheeks below the eyes
    e = F["eye.L"]
    m = (np.abs(np.abs(Pt[:, 0]) - abs(e.x)) < 0.05 * hh) & (Pt[:, 2] < e.z - 0.12 * hh) & (Pt[:, 2] > F["mouth"].z) \
        & (Pt[:, 1] < e.y + 0.1 * hh)
    skin0 = np.median(rgb[m], 0)
    # the texture carries baked shading: lit skin albedo = the brighter part of the skin-coloured texels
    ch = lambda c: c / np.maximum(c.sum(-1, keepdims=True), 1e-4)
    fm = (np.abs(Pt[:, 0]) < 0.3 * hh) & (Pt[:, 2] > F["chin"].z) & (Pt[:, 2] < F["eye.L"].z + 0.1 * hh) \
        & (Pt[:, 1] < e.y + 0.12 * hh)
    sk = rgb[fm & (np.linalg.norm(ch(rgb) - ch(skin0[None]), axis=1) < 0.05)]
    if len(sk) > 50:
        lum_ = sk @ np.array((0.3, 0.59, 0.11))
        sel_ = (lum_ > np.percentile(lum_, cfg.get("skin_pct", 70) - 10)) & (lum_ < np.percentile(lum_, cfg.get("skin_pct", 70) + 10))
        skin = np.median(sk[sel_], 0)
    else:
        skin = skin0
    # skin: same chromaticity as the skin tone at any shading value (Tripo textures carry baked shading)
    chrom = lambda c: c / np.maximum(c.sum(-1, keepdims=True), 1e-4)
    cdist = np.linalg.norm(chrom(rgb) - chrom(skin[None]), axis=1)
    vrat = rgb.max(1) / max(skin.max(), 1e-4)
    skin_like = (cdist < cfg.get("skin_chroma", 0.08)) & (vrat > cfg.get("skin_vmin", 0.28)) & (vrat < 1.5)
    # distance to the new head surface
    hb = BVHTree.FromPolygons([tuple(p) for p in C["P"]], head["faces"])
    d = np.full(len(Pt), 9.0)
    near_scalp = np.zeros(len(Pt))
    scalp = C["scalp"]
    Fc = head["faces"]
    for i, p in enumerate(Pt):
        if p[2] < F["chin"].z - 0.45 * hh:
            continue
        r = hb.find_nearest(Vector(p), 0.25 * hh)
        if r[0] is not None:
            d[i] = r[3]
            near_scalp[i] = scalp[Fc[r[2]]].mean()
    # feature zones (painted eyes, brows, lips): delete whatever colour, if on the face
    zone = np.zeros(len(Pt), bool)
    for S, sg in (("L", 1), ("R", -1)):
        ee = F["eye." + S]
        zone |= (((Pt[:, 0] - ee.x) / (0.16 * hh)) ** 2 + ((Pt[:, 2] - (ee.z + 0.03 * hh)) / (0.11 * hh)) ** 2 < 1)
    zone |= ((Pt[:, 0] / (abs(F["mouth.L"].x) * 1.8)) ** 2 + ((Pt[:, 2] - F["mouth"].z) / (0.07 * hh)) ** 2 < 1)
    zone &= Pt[:, 1] < F["eye.L"].y + 0.15 * hh
    # above the chin everything on the head that is not hair goes (skin, painted ears, sideburn skin); below
    # it only skin (collars, hoods stay)
    hairlike = vrat < cfg.get("hair_v", 0.45)
    above = Pt[:, 2] > F["chin"].z
    near = d < cfg.get("cut_d", 0.22) * hh
    loose = (cdist < cfg.get("skin_chroma_loose", 0.12)) & (vrat > 0.22) & (vrat < 1.6)
    # above the brows only clearly-skin texels go (hair highlights share the skin's hue)
    high = Pt[:, 2] > max(F["brow.L"].z, F["eye.L"].z) + cfg.get("hairline_guard", 0.04) * hh
    dele = near & ((above & ~high & loose & (near_scalp < 0.6)) | (high & skin_like & (near_scalp < 0.3))
                   | (~above & skin_like & (near_scalp < 0.5)))
    # behind the face (back of the head, nape above the collar): only the ears go - hair highlights there
    # share the skin's hue and would leave bald patches
    back = Pt[:, 1] > F["eye.L"].y + cfg.get("back_y", 0.22) * hh
    dele &= ~(back & (Pt[:, 2] > F["eye.L"].z - 0.05 * hh))
    # the Tripo ears: anything not hair-dark around the new ears
    if head.get("ears") is not None:
        ec = C["P"][head["ears"] > 0.5]
        if len(ec):
            kd = KDTree(len(ec))
            for i, q in enumerate(ec):
                kd.insert(q, i)
            kd.balance()
            for i in np.where(near & ~hairlike & above)[0]:
                if kd.find(Vector(Pt[i]))[2] < cfg.get("ear_r", 0.12) * hh:
                    dele[i] = True
    dele |= zone & (d < 0.08 * hh)
    # never the costume below the chin unless skin-coloured; never far from the head
    dele &= Pt[:, 2] > F["chin"].z - 0.45 * hh
    # clean: remove isolated kept specks inside deleted areas / deleted specks in kept areas
    E = T.edges_array(tobj)
    f = dele.astype(float)
    for _ in range(3):
        f = _lap(f[:, None], E, 0.6, len(f))[:, 0]
    dele = f > 0.5
    # small islands left in the head zone (ear rims, specks) go too
    nT = len(Pt)
    rem = ~dele
    Ek = E[rem[E[:, 0]] & rem[E[:, 1]]]
    lab = _parts([list(e) for e in Ek] + [[i] for i in range(nT)], nT)
    for l, cnt in zip(*np.unique(lab[rem], return_counts=True)):
        mm = rem & (lab == l)
        if cnt < cfg.get("island", 400) and (d[mm] < 0.3 * hh).mean() > 0.5 and loose[mm].mean() > 0.6:
            dele |= mm
        # stray tufts lying on the face itself (any colour)
        elif cnt < cfg.get("face_island", 250):
            q = Pt[mm].mean(0)
            if q[1] < F["eye.L"].y + 0.12 * hh and F["chin"].z < q[2] < F["brow.L"].z + 0.25 * hh and abs(q[0]) < 0.3 * hh:
                dele |= mm
    keep_idx = np.where(~dele)[0]
    bm = bmesh.new()
    bm.from_mesh(tobj.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.where(dele)[0]], context="VERTS")
    bm.to_mesh(tobj.data)
    bm.free()
    tobj.data.update()
    hm_ = hairlike & ~dele & (Pt[:, 2] > F["eye.L"].z) & (d < 0.3 * hh)
    hair = np.median(rgb[hm_], 0) if hm_.sum() > 20 else skin * 0.25
    return dict(skin=skin, deleted=dele, Pt=Pt, keep_idx=keep_idx, rgb=rgb, hair=hair, hairlike=hairlike)


def tuck(head_P, faces, tobj_after, F, cfg, protect=None):
    """Push head vertices that lie outside / on the remaining Tripo surface (hair, collar) inside it."""
    hh = F["top"].z - F["chin"].z
    Pt = T._co(tobj_after)
    me = tobj_after.data
    me.calc_loop_triangles()
    tris = [tuple(t.vertices) for t in me.loop_triangles]
    bvh = BVHTree.FromPolygons([tuple(p) for p in Pt], tris)
    gap = cfg.get("tuck", 0.012) * hh
    reach = cfg.get("tuck_reach", 0.35) * hh
    n = len(head_P)
    hm = bpy.data.meshes.new("_tmp")
    hm.from_pydata([tuple(p) for p in head_P], [], faces)
    hm.update()
    N = np.empty(n * 3)
    hm.vertices.foreach_get("normal", N)
    N = N.reshape(-1, 3)
    bpy.data.meshes.remove(hm)
    corr = np.zeros_like(head_P)
    w = np.zeros(n)
    for i, p in enumerate(head_P):
        r = bvh.find_nearest(Vector(p), reach)
        if r[0] is None:
            continue
        q, nt = np.array(r[0]), np.array(r[1])
        sd = float(np.dot(p - q, nt))                   # >0 outside
        if sd > -gap and np.dot(N[i], nt) > 0.0:
            corr[i] = -(sd + gap) * nt
            w[i] = 1
    E = _edges(faces, n)
    if protect is not None:
        corr *= (1 - protect)[:, None]
    for _ in range(4):
        c2 = _lap(corr, E, 0.5, n)
        # never smooth a needed push away
        corr = np.where((w > 0)[:, None], np.where(np.linalg.norm(c2, axis=1, keepdims=True) > np.linalg.norm(corr, axis=1, keepdims=True), c2, corr), c2)
        if protect is not None:
            corr *= (1 - protect)[:, None]
    tuck.moved = np.linalg.norm(corr, axis=1) > 0.25 * gap
    return head_P + corr


# ============================================================================================ texture
def _bary(p, a, b, c):
    v0, v1, v2 = b - a, c - a, p - a
    d00 = (v0 * v0).sum(1); d01 = (v0 * v1).sum(1); d11 = (v1 * v1).sum(1)
    d20 = (v2 * v0).sum(1); d21 = (v2 * v1).sum(1)
    den = np.maximum(d00 * d11 - d01 * d01, 1e-20)
    v = (d11 * d20 - d01 * d21) / den
    w = (d00 * d21 - d01 * d20) / den
    return np.stack([1 - v - w, v, w], 1)


def _rings(seed, E, n, k):
    """Graph distance (in edges) from the seed vertices, capped at k+1."""
    dist = np.full(n, k + 1)
    dist[seed] = 0
    for r in range(k):
        cur = dist == r
        nb = np.zeros(n, bool)
        nb[E[cur[E[:, 0]], 1]] = True
        nb[E[cur[E[:, 1]], 0]] = True
        dist[nb & (dist > r + 1)] = r + 1
    return dist


def vertex_masks(head_P, faces, mh, C, F, cfg):
    """Per-vertex masks on the head: lips, inner mouth, upper lash line, ears."""
    W = mh["W"]
    n = len(head_P)
    E = _edges(faces, n)
    lips = W.get("lips", np.zeros(n)).copy()
    # lid margin: the MakeHuman lids roll into the socket; the margin is the front ring of vertices that touch
    # the eyeball. Lash line = upper margin + one ring outward (thicker toward the outer corner)
    lash = np.zeros(n)
    rims = []
    er = C["eye_r"]
    eyeP = C.get("eye_ctr", C["eyes_c"])
    for ci, c in enumerate(eyeP):
        d = np.linalg.norm(head_P - c, axis=1)
        rb = C["eye_rb"][ci]
        rim = (d < rb * (1 + cfg.get("rim_gap", 0.07))) & (head_P[:, 1] < c[1] - 0.35 * rb)
        if not rim.any():
            continue
        up = rim & (head_P[:, 2] > c[2] - 0.05 * rb)
        rims.append(np.where(up)[0])
        ring = _rings(np.where(up)[0], E, n, 3)
        sg = 1 if c[0] > 0 else -1
        outer = np.clip((head_P[:, 0] * sg - abs(c[0])) / er, -1, 1)          # -1 inner .. +1 outer corner
        thick = cfg.get("lash_rings", 0.5) + 0.7 * np.clip(outer, 0, 1)
        front = head_P[:, 2] > c[2] - 0.2 * er
        w = np.clip(thick + 0.5 - ring, 0, 1) * front * (d < 1.6 * er)
        lash = np.maximum(lash, w)
    # inner mouth = the part of the mesh behind the lips: flood fill from the deepest point of the mouth bag
    # without crossing the lips (the chin crease under the lower lip is NOT inside)
    mc = (C["mouth_c"])
    mw = C["mouth_w"]
    box = (np.abs(head_P[:, 0]) < 0.6 * mw) & (np.abs(head_P[:, 2] - mc[2]) < 0.6 * mw) & (head_P[:, 1] > mc[1] + 0.3 * mw) \
        & (head_P[:, 1] < mc[1] + 3.0 * mw)
    inner = np.zeros(n)
    if box.any():
        cand = np.where(box)[0]
        seed = cand[np.argmax(head_P[cand, 1] - 3 * np.abs(head_P[cand, 0]))]
        wall = lips > cfg.get("lip_wall", 0.5)
        wall[seed] = False
        adj = [[] for _ in range(n)]
        for a_, b_ in E:
            adj[a_].append(b_)
            adj[b_].append(a_)
        seen = np.zeros(n, bool)
        seen[seed] = True
        st = [seed]
        while st:
            v = st.pop()
            for u in adj[v]:
                if not seen[u] and not wall[u]:
                    seen[u] = True
                    st.append(u)
        if seen.sum() < 0.2 * n:
            inner = seen.astype(float)
            # soft ramp into the lips' inner side
            inner = np.maximum(inner, 0.6 * _lap(inner[:, None], E, 1.0, n)[:, 0])
    inner *= (1 - np.clip(lips * 1.5, 0, 1))
    return dict(lips=np.clip(lips, 0, 1), inner=inner, lash=np.clip(lash, 0, 1), ears=W.get("ears", np.zeros(n)), E=E,
                rims=rims)


def smart_uv(o, margin=0.004):
    """Own UV layout for the head (the MakeHuman body UV gives the face ~1/6 of the map)."""
    for x in bpy.context.selected_objects:
        x.select_set(False)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(72), island_margin=margin, area_weight=0.0,
                             scale_to_bounds=True)
    bpy.ops.object.mode_set(mode="OBJECT")
    o.select_set(False)


def bake_albedo(head_obj, head_P, mh, C, F, tsrc, masks, cfg, res=2048):
    """Clean albedo: flat skin tone + subtle warmth, Tripo brows (projected from the Tripo texture, moved onto the
    MakeHuman brow ridge, cleaned to a crisp shape), crisp lips, inner mouth, upper lash line.
    tsrc: dict(V, UV, A (image array), Pt, skin) of the ORIGINAL Tripo mesh."""
    from scipy import ndimage
    hh = F["top"].z - F["chin"].z
    V, UVt = tsrc["V"], tsrc["UV"]
    A = tsrc["A"]
    ih, iw = A.shape[:2]
    py, px, pos, tri = T.texel_map(head_obj, res, None, head_P)
    Vh, _ = T.tri_data(head_obj)
    bc = _bary(pos, head_P[Vh[tri, 0]], head_P[Vh[tri, 1]], head_P[Vh[tri, 2]])
    interp = lambda a: (a[Vh[tri]] * bc).sum(1)
    skin = np.array(cfg.get("skin", tsrc["skin"]), dtype=float)
    if "skin" not in cfg:                        # Tripo skin reads orange under the studio grade: calmer
        g = skin.mean()
        skin = np.clip((g + (skin - g) * cfg.get("skin_sat", 0.8)) * cfg.get("skin_val", 1.04), 0, 1)
    er = C["eye_r"]
    # ---- brows: where the Tripo brows are relative to the eyes, moved onto the MakeHuman brow ridge
    ez = float(np.mean([c[2] for c in C["eyes_c"]]))
    bz_t = (F["brow.L"].z + F["brow.R"].z) / 2
    dzb = (ez + cfg.get("brow_ridge", 1.25) * er) - bz_t if cfg.get("brow_move", True) else 0.0
    bz = np.zeros(len(pos))
    for S in ("L", "R"):
        b = np.array(F["brow." + S]) + np.array((0, 0, dzb))
        bz = np.maximum(bz, T.ellip_w(pos, b, np.array(cfg.get("brow_r", (0.17, 0.30, 0.075))) * hh, 0.5))
    bz *= T._smoothstep(ez + 0.75 * er, ez + 1.05 * er, pos[:, 2])
    sel = np.where(bz > 0.02)[0]
    bvh = C["bvh"]
    Pt = tsrc["Pt"]
    col = np.tile(skin, (len(pos), 1))
    for i in sel:
        p = pos[i] - np.array((0, 0, dzb))
        r = bvh.find_nearest(Vector(p), 0.2 * hh)
        if r[0] is None:
            continue
        t = r[2]
        b = _bary(np.array([r[0]]), Pt[V[t, 0]][None], Pt[V[t, 1]][None], Pt[V[t, 2]][None])[0]
        uv = (UVt[t] * b[:, None]).sum(0)
        col[i] = A[int(np.clip((uv[1] % 1) * ih, 0, ih - 1)), int(np.clip((uv[0] % 1) * iw, 0, iw - 1)), :3]
    lum_s = skin @ np.array((0.3, 0.59, 0.11))
    lum = col @ np.array((0.3, 0.59, 0.11))
    dark = np.clip((lum_s - lum) / max(lum_s, 1e-3), 0, 1)
    out = np.zeros((res, res, 3), np.float32)
    out[:] = skin
    cov = np.zeros((res, res), np.float32)
    cov[py, px] = 1
    # subtle warmth: cheeks, nose tip, ears
    warm = np.zeros(len(pos))
    for ci in (0, 1):
        ce = C["eyes_c"][ci]
        sg = 1 if ce[0] > 0 else -1
        cheek = ce + np.array((0.3 * er * sg, -0.6 * er, -2.4 * er))
        warm = np.maximum(warm, T.ellip_w(pos, cheek, np.array((2.2, 2.0, 1.6)) * er))
    warm = np.maximum(warm, T.ellip_w(pos, C["nose_c"], np.array((1.0, 1.3, 1.0)) * er))
    warm = np.maximum(warm, interp(masks["ears"]) * 0.7)
    blush = np.array(cfg.get("blush", (0.97, 0.80, 0.78)))
    c = skin * (1 - cfg.get("blush_amt", 0.7) * warm[:, None] * (1 - blush))
    # ---- painted modelling (BES / Arcane faces carry hand-painted form in the texture), all soft:
    mul = np.ones((len(pos), 3))

    def paint(w, col, amt=1.0):
        mul[:] = mul * (1 - (amt * w)[:, None] * (1 - np.array(col)))
    mw_ = C["mouth_w"]
    mc_ = C["mouth_c"]
    for ci, ce in enumerate(C["eyes_c"]):
        # eye sockets: soft cool-warm darkening round the eye, strongest at the inner corner / under the brow
        sg = 1 if ce[0] > 0 else -1
        paint(T.ellip_w(pos, ce + np.array((-0.25 * er * sg, -0.3 * er, 0.25 * er)), np.array((2.1, 2.2, 1.55)) * er, 0.8),
              cfg.get("socket_col", (0.86, 0.78, 0.80)), cfg.get("socket_amt", 0.9))
    # under the nostrils, under the lower lip (soft form shadow painted in)
    nc_ = C["nose_c"]
    paint(T.ellip_w(pos, nc_ + np.array((0, 0.25 * er, -0.55 * er)), np.array((0.9, 0.8, 0.45)) * er), (0.88, 0.78, 0.78), 0.8)
    paint(T.ellip_w(pos, mc_ + np.array((0, 0.25 * mw_, -0.55 * mw_)), np.array((0.75 * mw_, 0.5 * mw_, 0.3 * mw_))), (0.88, 0.80, 0.80), 0.5)
    # beard shadow (men): cool, slightly darker jaw / chin / upper lip
    if cfg.get("beard_shadow", 0.0) > 0:
        bw_ = np.maximum(T.ellip_w(pos, mc_ + np.array((0, 0.3 * mw_, -0.9 * mw_)), np.array((2.2 * mw_, 2.0 * mw_, 1.3 * mw_)), 0.6),
                         T.ellip_w(pos, mc_ + np.array((0, 0.1 * mw_, 0.45 * mw_)), np.array((1.15 * mw_, 1.0 * mw_, 0.35 * mw_)), 0.6))
        for sg in (1, -1):                                       # along the jaw toward the ears
            bw_ = np.maximum(bw_, T.ellip_w(pos, mc_ + np.array((sg * 2.3 * mw_, 1.6 * mw_, -0.7 * mw_)),
                                            np.array((1.3 * mw_, 1.6 * mw_, 1.2 * mw_)), 0.6))
        paint(bw_, cfg.get("beard_col", (0.90, 0.90, 0.96)), cfg.get("beard_shadow"))
    # subtle low-frequency value breakup (large and soft, never blotches)
    q = pos / hh
    nz = (np.sin(q[:, 0] * 9.1 + q[:, 2] * 3.7) + np.sin(q[:, 1] * 7.3 - q[:, 2] * 8.9 + 1.3) + np.sin(q[:, 0] * 4.1 + q[:, 1] * 6.2 + 2.1)) / 3
    mul *= (1 + cfg.get("breakup", 0.025) * nz)[:, None]
    c = c * mul
    out[py, px] = c
    # brows: measured on the Tripo texture (extent, height, arch, thickness), redrawn as a clean graphic shape
    # (thick inner end, arched, tapered tail) - no painted noise
    bm = np.zeros((res, res), np.float32)
    dk = (dark > cfg.get("brow_dark_thr", 0.45)) & (bz > 0.05)
    bsel = dk
    fit = None
    m = dk & (np.abs(pos[:, 0]) > 0.004 * hh)
    if m.sum() >= 30:
        x, z = np.abs(pos[m, 0]), pos[m, 2] + 0.0
        x_in, x_out = np.percentile(x, 5), np.percentile(x, 96)
        keep_ = (x > x_in) & (x < x_out)
        x, z = x[keep_], z[keep_]
        # robust quadratic (two passes, outliers > 2 sigma dropped)
        cz = np.polyfit(x, z, 2)
        r_ = z - np.polyval(cz, x)
        ok_ = np.abs(r_) < 2 * r_.std() + 1e-6
        cz = np.polyfit(x[ok_], z[ok_], 2)
        x_in += cfg.get("brow_in", 0.0) * hh
        x_out += cfg.get("brow_out", 0.0) * hh
        bins = np.linspace(x_in, x_out, 8)
        th = [np.percentile(z[(x >= b0) & (x < b1)], 92) - np.percentile(z[(x >= b0) & (x < b1)], 8)
              for b0, b1 in zip(bins[:-1], bins[1:]) if ((x >= b0) & (x < b1)).sum() > 8]
        thick = float(np.median(th)) if th else 0.03 * hh
        thick *= cfg.get("brow_thick", 0.8)
        fit = (x_in, x_out, cz, thick)
    for sg in ((1, -1) if fit else ()):
        x_in, x_out, cz, thick = fit
        u = (np.abs(pos[:, 0]) - x_in) / max(x_out - x_in, 1e-4)
        zc = np.polyval(cz, np.clip(np.abs(pos[:, 0]), x_in, x_out)) + cfg.get("brow_lift", 0.0) * hh
        zc += cfg.get("brow_arch", 0.006) * hh * np.sin(np.clip(u, 0, 1) ** 0.8 * math.pi)
        prof = np.interp(u, [-0.05, 0.0, 0.25, 0.65, 1.0, 1.05], [0.0, 0.85, 1.0, 0.8, 0.32, 0.0])
        half = 0.5 * thick * prof
        # upper edge slightly arched over the lower one: the shape sits a bit above the centre line inside
        dv = pos[:, 2] - zc
        aa = 0.0006
        inside = T._smoothstep(half + aa, half - aa, np.abs(dv)) * (pos[:, 0] * sg > 0) * (bz > 0.02)
        inside *= T._smoothstep(-0.02, 0.02, u) * T._smoothstep(1.02, 0.98, u)
        tmp = np.zeros((res, res), np.float32)
        tmp[py, px] = inside
        bm = np.maximum(bm, tmp)
    bm *= cfg.get("brow_amt", 1.0)
    browc = np.median(col[bsel], 0) if bsel.sum() > 20 else skin * 0.3
    browc = np.array(cfg.get("brow_col", browc * cfg.get("brow_dark", 0.7)))
    # lips: crisp vermilion edge
    lips = T._smoothstep(cfg.get("lip_lo", 0.25), cfg.get("lip_hi", 0.8), interp(masks["lips"])) * cfg.get("lip_amt", 0.85)
    lipc = np.array(cfg.get("lip_col", skin * np.array(cfg.get("lip_tint", (0.88, 0.68, 0.66)))))
    o = out[py, px]
    up_ = T._smoothstep(C["mouth_c"][2] - 0.002, C["mouth_c"][2] + 0.003, pos[:, 2])
    corner = T._smoothstep(0.55 * C["mouth_w"], 1.05 * C["mouth_w"], np.abs(pos[:, 0]))
    lipv = lipc[None, :] * (1 - 0.14 * up_ - 0.12 * corner)[:, None] * (1 + 0.05 * (1 - up_))[:, None]
    o = o * (1 - lips[:, None]) + lipv * lips[:, None]
    inner = T._smoothstep(0.3, 0.7, interp(masks["inner"]))
    o = o * (1 - inner[:, None]) + np.array(cfg.get("inner_col", (0.22, 0.07, 0.07))) * inner[:, None]
    # lash line: the band of lid skin closest to the eyeball (distance to the ball sphere - a smooth field, so
    # the line is continuous whatever the mesh), upper lid strong + winged, lower lid faint
    lash = np.zeros(len(pos))
    for ci, ce in enumerate(C["eye_ctr"]):
        rb = C["eye_rb"][ci]
        sg = 1 if ce[0] > 0 else -1
        rel = pos - ce
        gap = np.linalg.norm(rel, axis=1) - rb
        front = T._smoothstep(-0.25 * rb, -0.45 * rb, rel[:, 1])
        outer = np.clip((rel[:, 0] * sg) / rb, 0, 1)
        up = T._smoothstep(-0.30 * rb, -0.12 * rb, rel[:, 2])
        lw = cfg.get("lash_w", 0.18) * rb * (1 + cfg.get("lash_wing", 0.8) * outer ** 2)
        wu = T._smoothstep(lw, 0.55 * lw, gap) * up
        lwl = cfg.get("lash_w_lo", 0.04) * rb
        wl = T._smoothstep(lwl, 0.5 * lwl, gap) * (1 - up) * cfg.get("lash_lo", 0.35)
        lash = np.maximum(lash, np.maximum(wu, wl) * front)
    lash *= cfg.get("lash_amt", 1.0)
    o = o * (1 - lash[:, None]) + np.array(cfg.get("lash_col", (0.06, 0.035, 0.03))) * lash[:, None]
    out[py, px] = o
    out = out * (1 - bm[..., None]) + browc * bm[..., None]
    if masks.get("hair") is not None and cfg.get("hair_paint", True):
        hw = T._smoothstep(0.3, 0.7, interp(masks["hair"]))
        o2 = out[py, px]
        out[py, px] = o2 * (1 - hw[:, None]) + np.array(tsrc.get("hair", skin * 0.25)) * hw[:, None]
    # pad the UV islands (no seams at the island borders)
    for _ in range(8):
        g = ndimage.grey_dilation(cov, size=3)
        grow = (g > 0) & (cov == 0)
        if not grow.any():
            break
        acc = np.stack([ndimage.uniform_filter(out[..., k] * cov, 3) for k in range(3)], -1)
        wv = ndimage.uniform_filter(cov, 3)
        out[grow] = acc[grow] / np.maximum(wv[grow], 1e-6)[:, None]
        cov = np.maximum(cov, grow.astype(np.float32))
    img = np.ones((res, res, 4), np.float32)
    img[..., :3] = out
    im = T.array_image(img, head_obj.name + "_albedo")
    im.pack()
    return im, dict(skin=skin, brow=browc, lip=lipc)


# ============================================================================================ materials
def _cel(B, albedo, shadow=(0.62, 0.42, 0.42), t0=0.16, soft=0.05, mid=None, hi=None, rim=(1.0, 0.75, 0.55),
         rim_amt=0.25, shade_amt=1.0, normal=None, tint=0.08):
    """Smooth cel shading: albedo x (warm shadow | light) with a soft, consistent terminator, a faint top
    light band, warm rim. Emission (studio convention: the compositor sees the painted value).
    normal: optional shading-normal socket (see sphere_normal)."""
    diff = B.n.new("ShaderNodeBsdfDiffuse")
    if normal is not None:
        B.l.new(normal, diff.inputs["Normal"])
    s2r = B.n.new("ShaderNodeShaderToRGB")
    B.l.new(diff.outputs[0], s2r.inputs[0])
    lum = B.n.new("ShaderNodeRGBToBW")
    B.l.new(s2r.outputs["Color"], lum.inputs[0])
    L = lum.outputs[0]
    lit = B.step(t0 - soft, t0 + soft, L)
    sh = B.mix(lit, (*shadow, 1), (1, 1, 1, 1))
    if mid is not None:
        m2 = B.step(mid[0] - soft, mid[0] + soft, L)
        sh = B.mix(B.m("MULTIPLY", B.m("SUBTRACT", 1.0, m2), lit), sh, (*mid[1], 1), "MULTIPLY")
    if hi is not None:
        top = B.step(hi[0] - 0.04, hi[0] + 0.04, L)
        sh = B.mix(B.m("MULTIPLY", top, hi[1] - 0.9), sh, (hi[2], hi[2] * 0.99, hi[2] * 0.97, 1), "MULTIPLY")
    sh = B.mix(1.0 - shade_amt, sh, (1, 1, 1, 1))
    # light colour (normalised) so warm key / cool fill read
    mx = B.m("MAXIMUM", L, 0.05)
    norm = B.n.new("ShaderNodeMix")
    norm.data_type = "RGBA"
    norm.blend_type = "DIVIDE"
    norm.inputs["Factor"].default_value = 1.0
    B.l.new(s2r.outputs["Color"], norm.inputs["A"])
    B.l.new(mx, norm.inputs["B"])
    col = B.mix(1.0, albedo, sh, "MULTIPLY")
    col = B.mix(tint, col, norm.outputs["Result"], "MULTIPLY")      # light colour, kept faint: no hue islands
    lw = B.n.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.3
    rr = B.step(0.62, 0.80, lw.outputs["Facing"])
    col = B.mix(B.m("MULTIPLY", B.m("MULTIPLY", rr, lit), rim_amt), col, (*rim, 1), "SCREEN")
    return col


def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    B = T._NB(m.node_tree)
    out = B.n.new("ShaderNodeOutputMaterial")
    aov = B.n.new("ShaderNodeOutputAOV")          # style.FACE_AOV: the compositor keeps faces crisp
    aov.aov_name = "face_mask"
    aov.inputs["Value"].default_value = 1.0
    return m, B, out


def sphere_normal(B, centre_obj, k):
    """Shading normal = geometry normal blended toward the direction from a head-centre empty (riding the head
    bone): big clean light / shadow shapes on the face, no small dark islands in creases (mouth corners,
    nostril wings, lid folds) - the classic cel-face trick. Returns a normal socket."""
    geo = B.n.new("ShaderNodeNewGeometry")
    cx = B.n.new("ShaderNodeCombineXYZ")
    for i, ax in enumerate("XYZ"):
        fc = cx.inputs[i].driver_add("default_value")
        d = fc.driver
        d.type = "SUM"
        v = d.variables.new()
        v.type = "TRANSFORMS"
        v.targets[0].id = centre_obj
        v.targets[0].transform_type = "LOC_" + ax
        v.targets[0].transform_space = "WORLD_SPACE"
    sub = B.n.new("ShaderNodeVectorMath")
    sub.operation = "SUBTRACT"
    B.l.new(geo.outputs["Position"], sub.inputs[0])
    B.l.new(cx.outputs[0], sub.inputs[1])
    nrm = B.n.new("ShaderNodeVectorMath")
    nrm.operation = "NORMALIZE"
    B.l.new(sub.outputs[0], nrm.inputs[0])
    mix = B.n.new("ShaderNodeMix")
    mix.data_type = "VECTOR"
    mix.inputs["Factor"].default_value = k
    B.l.new(geo.outputs["Normal"], mix.inputs[4])
    B.l.new(nrm.outputs[0], mix.inputs[5])
    out = B.n.new("ShaderNodeVectorMath")
    out.operation = "NORMALIZE"
    B.l.new(mix.outputs[1], out.inputs[0])
    return out.outputs[0]


def skin_material(name, img, cfg, centre_obj=None):
    m, B, out = _new_mat(name)
    tex = B.n.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Linear"
    # shading normals come from a smoothed twin of the head (Data Transfer, see smooth_normals); sphere blend off
    k = cfg.get("sphere_k", 0.0)
    nrm = sphere_normal(B, centre_obj, k) if (centre_obj is not None and k > 0) else None
    col = _cel(B, tex.outputs["Color"], shadow=cfg.get("shadow", (0.74, 0.58, 0.56)), t0=cfg.get("t0", 0.14),
               soft=cfg.get("soft", 0.12), mid=cfg.get("mid"), rim_amt=cfg.get("rim_amt", 0.1), normal=nrm)
    em = B.n.new("ShaderNodeEmission")
    B._in(em.inputs["Color"], col)
    B.l.new(em.outputs[0], out.inputs[0])
    return m


def flat_material(name, rgb, cfg=None, shadow=(0.55, 0.45, 0.45), t0=0.15, image=None):
    m, B, out = _new_mat(name)
    alb = (*rgb, 1)
    if image is not None:
        # MakeHuman CC0 texture (teeth: enamel + gums), simplified: blurred-out detail, tinted
        tex = B.n.new("ShaderNodeTexImage")
        tex.image = image
        hs = B.n.new("ShaderNodeHueSaturation")
        B._in(hs.inputs["Color"], tex.outputs["Color"])
        hs.inputs["Saturation"].default_value = 0.8
        alb = B.mix(0.5, hs.outputs[0], alb, "MULTIPLY")
    col = _cel(B, alb, shadow=shadow, t0=t0, soft=0.06, rim_amt=0.0)
    em = B.n.new("ShaderNodeEmission")
    B._in(em.inputs["Color"], col)
    B.l.new(em.outputs[0], out.inputs[0])
    return m


def eye_material(name, cfg):
    """Stylised eyeball: sclera / iris (radial gradient + dark limbal ring) / pupil from the per-vertex 'eyev'
    attribute (direction from the eye centre in the eye's rest frame, forward = -Y), lid shadow from the
    lighting, crisp wet highlight from a glossy lobe."""
    m, B, out = _new_mat(name)
    at = B.n.new("ShaderNodeAttribute")
    at.attribute_type = "GEOMETRY"
    at.attribute_name = "eyev"
    x, y, z = B.sep(at.outputs["Vector"])
    # angle from the forward axis
    ang = B.m("ARCCOSINE", B.m("MINIMUM", B.m("MULTIPLY", y, -1.0), 1.0))
    ri = cfg.get("iris_ang", 0.58)
    rp = cfg.get("pupil_ang", 0.21)
    aa = 0.012
    iris = B.step(ri + aa, ri - aa, ang)
    pupil = B.step(rp + aa, rp - aa, ang)
    ic = cfg.get("iris_col", (0.20, 0.11, 0.06))
    grad = B.step(rp, ri, ang)
    irc = B.mix(grad, (*[c * 1.5 for c in ic], 1), (*[c * 0.7 for c in ic], 1))
    limb = B.step(ri - 0.14, ri - 0.03, ang)
    irc = B.mix(B.m("MULTIPLY", limb, 1.0), irc, (ic[0] * 0.15, ic[1] * 0.15, ic[2] * 0.15, 1))
    # upper iris darker (lid shadow read even under flat light)
    upd = B.m("MULTIPLY", B.step(0.0, 0.5, z), 0.35)
    irc = B.mix(upd, irc, (0.02, 0.015, 0.012, 1))
    scl = cfg.get("sclera", (0.80, 0.76, 0.72))
    sc_edge = B.step(0.9, 1.6, ang)
    sclc = B.mix(B.m("MULTIPLY", sc_edge, 0.55), (*scl, 1), (scl[0] * 0.75, scl[1] * 0.62, scl[2] * 0.60, 1))
    ao = B.n.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = cfg.get("eye_ao_dist", 0.012)
    sclc = B.mix(B.m("MULTIPLY", B.m("SUBTRACT", 1.0, ao.outputs["AO"]), cfg.get("eye_ao", 1.0)), sclc,
                 (scl[0] * 0.45, scl[1] * 0.36, scl[2] * 0.36, 1))
    # the ball turns away from the camera toward the lids: darker, warmer sclera there (sits in the socket)
    lwe = B.n.new("ShaderNodeLayerWeight")
    lwe.inputs["Blend"].default_value = 0.5
    sclc = B.mix(B.m("MULTIPLY", B.step(0.25, 0.75, lwe.outputs["Facing"]), 0.6), sclc,
                 (scl[0] * 0.6, scl[1] * 0.5, scl[2] * 0.5, 1))
    col = B.mix(iris, sclc, irc)
    col = B.mix(pupil, col, (0.01, 0.008, 0.008, 1))
    shaded = _cel(B, col, shadow=(0.45, 0.40, 0.45), t0=0.12, soft=0.08, rim_amt=0.0, hi=(0.95, 1.0, 1.0))
    # painted catchlight (animation convention): a small crisp dot up and to one side of the pupil, glued to
    # the eye so it reads in any light; plus a faint secondary one low on the other side
    for (cx, cz, r, a) in cfg.get("catchlights", ((-0.17, 0.21, 0.095, 1.0), (0.18, -0.20, 0.04, 0.6))):
        dx = B.m("SUBTRACT", x, cx * (1 if True else 1))
        dz = B.m("SUBTRACT", z, cz)
        dd = B.m("SQRT", B.m("ADD", B.m("MULTIPLY", dx, dx), B.m("MULTIPLY", dz, dz)))
        cl = B.m("MULTIPLY", B.step(r + 0.008, r - 0.008, dd), B.m("MULTIPLY", B.step(-0.2, -0.6, y), a))
        shaded = B.mix(cl, shaded, (1.0, 0.98, 0.94, 1))
    em = B.n.new("ShaderNodeEmission")
    B._in(em.inputs["Color"], shaded)
    B.l.new(em.outputs[0], out.inputs[0])
    return m


def cornea_material(name, cfg):
    """Transparent cornea shell that only shows a crisp specular highlight (wet eye)."""
    m, B, out = _new_mat(name)
    gl = B.n.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = cfg.get("cornea_rough", 0.08)
    s2r = B.n.new("ShaderNodeShaderToRGB")
    B.l.new(gl.outputs[0], s2r.inputs[0])
    lum = B.n.new("ShaderNodeRGBToBW")
    B.l.new(s2r.outputs["Color"], lum.inputs[0])
    h = B.step(cfg.get("hl_lo", 0.8), cfg.get("hl_hi", 1.2), lum.outputs[0])
    tr = B.n.new("ShaderNodeBsdfTransparent")
    em = B.n.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1.0, 0.97, 0.92, 1)
    em.inputs["Strength"].default_value = 1.0
    mx = B.n.new("ShaderNodeMixShader")
    B._in(mx.inputs[0], h)
    B.l.new(tr.outputs[0], mx.inputs[1])
    B.l.new(em.outputs[0], mx.inputs[2])
    B.l.new(mx.outputs[0], out.inputs[0])
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    m.use_backface_culling = True
    return m


# ============================================================================================ rig + expressions
# MakeHuman-head control mapping: control -> {unit (side-aware '{S}' / '{s}'=left|right): coefficient}
SIDE_UNITS = ("eye-{s}-closure", "eye-{s}-opened-up", "eye-{s}-slit", "eyebrows-{s}-down", "eyebrows-{s}-extern-up",
              "eyebrows-{s}-inner-up", "eyebrows-{s}-up", "nose-{s}-dilatation", "nose-{s}-elevation")
MH_VIS = {  # control -> (jaw, {unit: w})   (mouth units are split into _L/_R halves, driven together)
    "vis_A": (0.6, {"mouth-parling": 0.25, "mouth-retraction": 0.15}),
    "vis_E": (0.22, {"mouth-retraction": 0.75, "mouth-parling": 0.4}),
    "vis_I": (0.10, {"mouth-retraction": 1.0, "mouth-corner-puller": 0.2, "mouth-parling": 0.5}),
    "vis_O": (0.36, {"mouth-pursing": 0.5, "mouth-protusion": 0.12}),
    "vis_U": (0.08, {"mouth-pursing": 0.85, "mouth-protusion": 0.3}),
    "vis_MBP": (0.0, {"lips_close": 1.0}),
    "vis_FV": (0.06, {"lip_fv": 1.0}),
}
# per side S (L/R), s (left/right)
MH_MAP = {
    "blink_{S}": {"eye-{s}-closure": 1.0},
    "lid_up_{S}": {"eye-{s}-closure": 0.55},
    "lid_lo_{S}": {"eye-{s}-slit": 0.7},
    "lid_wide": {"eye-{s}-opened-up": 1.0},
    "squint": {"eye-{s}-slit": 0.7},
    "brow_up": {"eyebrows-{s}-up": 1.0},
    "brow_furrow": {"eyebrows-{s}-down": 1.0, "eye-{s}-slit": 0.15},
    "brow_sad": {"eyebrows-{s}-inner-up": 1.0},
    "smile": {"mouth-corner-puller_{S}": 1.0, "eye-{s}-slit": 0.4, "mouth-upward-retraction_{S}": 0.0},
    "smile_{S}": {"mouth-corner-puller_{S}": 1.0, "eye-{s}-slit": 0.35},
    "frown": {"mouth-depression_{S}": 1.0},
    "sneer": {"nose-{s}-elevation": 1.0, "mouth-elevation_{S}": 0.45},
    "sneer_{S}": {"nose-{s}-elevation": 1.0, "mouth-elevation_{S}": 0.45},
    "mouth_stretch": {"mouth-retraction_{S}": 1.0, "neck-platysma_{S}": 0.4},
    "lip_press": {"lips_close": 1.0},
    "cheek_raise": {"eye-{s}-slit": 0.6},
}
MH_EXTRA = ["mouth_stretch", "lip_press", "cheek_raise"]
UNIT_GAIN = {"eyebrows-{s}-down": 1.9, "eyebrows-{s}-inner-up": 1.9, "eyebrows-{s}-up": 1.6, "eyebrows-{s}-extern-up": 1.5,
             "nose-{s}-elevation": 1.7, "mouth-elevation": 1.7, "eye-{s}-slit": 1.2, "mouth-depression": 1.4,
             "mouth-corner-puller": 1.15}
MH_EXPRESSIONS = {
    "neutral": {},
    "angry": {"brow_furrow": 1.0, "lid_lo_L": 0.7, "lid_lo_R": 0.7, "squint": 0.3, "sneer": 0.45, "lip_press": 0.6,
              "frown": 0.45},
    "contempt": {"smile_L": 0.55, "sneer_L": 0.9, "lid_up_L": 0.3, "lid_up_R": 0.3, "lid_lo_L": 0.3, "brow_furrow": 0.25,
                 "lip_press": 0.3, "look_z": -0.1},
    "sad": {"brow_sad": 1.0, "lid_up_L": 0.4, "lid_up_R": 0.4, "frown": 0.9, "look_z": -0.4},
    "smile": {"smile": 0.95, "cheek_raise": 0.4, "brow_up": 0.15, "jaw": 0.06},
    "fear": {"brow_up": 0.7, "brow_sad": 0.8, "lid_wide": 1.0, "mouth_stretch": 0.7, "jaw": 0.22},
    "surprise": {"brow_up": 1.0, "lid_wide": 0.8, "jaw": 0.4, "vis_O": 0.3},
    "shock": {"brow_up": 1.0, "lid_wide": 0.8, "jaw": 0.4, "vis_O": 0.3},
    "determined": {"brow_furrow": 0.75, "lid_lo_L": 0.65, "lid_lo_R": 0.65, "lip_press": 0.9, "frown": 0.2},
    "blink": {"blink_L": 1.0, "blink_R": 1.0},
    "look_L": {"look_x": 1.0}, "look_R": {"look_x": -1.0}, "look_up": {"look_z": 1.0}, "look_down": {"look_z": -1.0},
    "rest": {},
    "A": {"vis_A": 1.0}, "E": {"vis_E": 1.0}, "I": {"vis_I": 1.0}, "O": {"vis_O": 1.0}, "U": {"vis_U": 1.0},
    "M": {"vis_MBP": 1.0}, "F": {"vis_FV": 1.0},
}


def _split(d, P, mw, sg):
    """Half of a symmetric delta (side sg) with a soft blend across the centre line."""
    w = T._smoothstep(-0.35 * mw, 0.35 * mw, P[:, 0] * sg)
    return d * w[:, None]


def unit_keys(D, P, C, F, mh, cfg):
    """Shape-key deltas on the conformed head: eye/brow/nose units as shipped (they are sided), mouth/neck
    units split into _L/_R halves, plus custom lip_fv."""
    mw = C["mouth_w"]
    K = {}
    # the realistic units are tuned for photoreal faces: animated-film faces need about twice the brow and
    # sneer travel to read at a glance
    gains = dict(UNIT_GAIN)
    gains.update(cfg.get("unit_gain", {}))
    for k, d in D.items():
        if "-left-" in k or "-right-" in k:
            K[k] = d * gains.get(k.replace("-left-", "-{s}-").replace("-right-", "-{s}-"), 1.0)
        else:
            g = gains.get(k, 1.0)
            K[k + "_L"] = _split(d, P, mw, 1) * g
            K[k + "_R"] = _split(d, P, mw, -1) * g
    # F/V: lower lip rolled up and back under the upper teeth
    lips = mh["W"].get("lips", np.zeros(len(P)))
    mc = C["mouth_c"]
    lower = lips * T._smoothstep(mc[2] + 0.002, mc[2] - 0.004, P[:, 2])
    hh = F["top"].z - F["chin"].z
    zone = T.ellip_w(P, mc + np.array((0, 0.0, -0.03 * hh)), np.array((1.6 * mw, 0.08 * hh, 0.07 * hh)))
    w = np.maximum(lower, 0.6 * zone * T._smoothstep(mc[2] - 0.0, mc[2] - 0.01 * hh, P[:, 2]))
    K["lip_fv"] = w[:, None] * np.array((0, 0.022 * hh, 0.012 * hh))
    # lips closed / pressed (M B P, and the relaxed seal at rest): both lips flattened toward the lip line and
    # pressed back a touch - a clean shape (the MakeHuman compression unit wrinkles the chin and cheeks)
    E = _edges(mh["faces"], len(P))
    lw_ = lips.copy()
    for _ in range(4):
        lw_ = np.maximum(lw_, _lap(lw_[:, None], E, 0.6, len(P))[:, 0])
    lw_ *= T._smoothstep(1.35 * mw, 0.9 * mw, np.abs(P[:, 0])) * (P[:, 1] < mc[1] + 0.12 * hh)
    dz = -(P[:, 2] - mc[2]) * cfg.get("close_amt", 0.45)
    K["lips_close"] = np.stack([np.zeros(len(P)), np.full(len(P), 0.010 * hh), dz], 1) * lw_[:, None]
    # wrinkle-free deltas: the realistic units carry fine creases that read as dirt in cel shading
    ec = C["eyes_c"]
    de = np.minimum(np.linalg.norm(P - ec[0], axis=1), np.linalg.norm(P - ec[1], axis=1))
    sw = T._smoothstep(1.4 * C["eye_r"], 2.4 * C["eye_r"], de) * cfg.get("delta_smooth_w", 0.6)
    for k in list(K):
        d = K[k]
        for _ in range(cfg.get("delta_smooth", 4)):
            d = _lap(d, E, 1.0, len(P), sw)
        K[k] = d
    return K


def _drv(target, path, expr, rig, props, extra=None, index=-1):
    fc = target.driver_add(path, index) if index >= 0 else target.driver_add(path)
    d = fc.driver
    d.type = "SCRIPTED"
    import re
    short = {}
    for i, p in enumerate(sorted(props, key=len, reverse=True)):
        short[p] = "v%d" % i
    # short variable names: driver expressions are limited to 256 characters (and stay 'simple expressions',
    # evaluated without Python)
    for p in sorted(short, key=len, reverse=True):
        expr = re.sub(r"\b%s\b" % re.escape(p), short[p], expr)
    expr = expr.replace(" ", "")
    for p in props:
        v = d.variables.new()
        v.name = short[p]
        v.type = "SINGLE_PROP"
        v.targets[0].id = rig
        v.targets[0].data_path = f'pose.bones["face"]["{p}"]'
    for nm, bone, tt in (extra or []):
        v = d.variables.new()
        v.name = nm
        v.type = "TRANSFORMS"
        v.targets[0].id = rig
        v.targets[0].bone_target = bone
        v.targets[0].transform_type = tt
        v.targets[0].transform_space = "LOCAL_SPACE"
    if len(expr) > 255:
        raise ValueError("driver expression too long: " + expr)
    d.expression = expr
    return fc


def _bone_chain_root(bones, b):
    """'jaw' if b is (under) the jaw / tongue, 'eye' for eyes, else 'head' (face bones) or itself (neck)."""
    seen = b
    while seen is not None:
        if seen == "jaw" or seen.startswith("tongue"):
            return "jaw"
        if seen in ("head", "neck01", "neck02", "neck03"):
            return seen
        seen = bones[seen][2] if seen in bones else None
    return "head"


def install(name, tobj, rig, F, cfg, img0):
    """Replace the Tripo face skin of `tobj` (skinned to `rig`) with a conformed MakeHuman head.
    Returns dict(head, eyes, teeth, tongue)."""
    hh = F["top"].z - F["chin"].z
    mh = build_mh(cfg)
    C = conform(mh, tobj, F, cfg)
    D, prox, bones = warp_all(mh, C, cfg)
    names_t = [g.name for g in tobj.vertex_groups]
    Wt = T.weights_array(tobj, names_t)
    Pt0 = T._co(tobj)
    V, UV = T.tri_data(tobj)
    tsrc = dict(V=V, UV=UV, A=T.image_array(img0), Pt=Pt0)
    head = dict(faces=mh["faces"], ears=mh["W"].get("ears"))
    cut = tripo_skin_cut(tobj, img0, head, C, F, cfg)
    tsrc["skin"] = cut["skin"]
    tsrc["hair"] = cut["hair"]
    P = C["P"]
    # the face itself (brows .. chin, in front of the ears) is never tucked: only hair / collar overlaps are
    ey = float(np.mean([c[1] for c in C["eyes_c"]]))
    bz = max(F["brow.L"].z, float(np.mean([c[2] for c in C["eyes_c"]])) + 1.6 * C["eye_r"])
    protect = (T._smoothstep(bz + 0.03 * hh, bz, P[:, 2]) * T._smoothstep(F["chin"].z - 0.06 * hh, F["chin"].z + 0.02 * hh, P[:, 2])
               * T._smoothstep(ey + 0.30 * hh, ey + 0.22 * hh, P[:, 1]))
    protect = np.maximum(protect, T.ellip_w(P, C["mouth_c"] + np.array((0, 0.08 * hh, 0)), np.array((0.25, 0.3, 0.2)) * hh, 0.3))
    if not cfg.get("tuck_ears", False):
        protect = np.maximum(protect, np.clip(mh["W"].get("ears", 0) * 1.5, 0, 1))
    # skull behind the ears / under the hair: shrunk toward the head centre first (stylised Tripo heads are
    # shallower than a real skull), then tucked
    ctr_ = np.array((0.0, ey + 0.42 * hh, float(np.mean([c[2] for c in C["eyes_c"]])) - 0.12 * hh))
    wb = np.maximum(T._smoothstep(ey + 0.22 * hh, ey + 0.40 * hh, P[:, 1]), np.clip(C["scalp"] * 1.5, 0, 1)) \
        * T._smoothstep(ctr_[2] - cfg.get("skull_low", 0.38) * hh, ctr_[2] - cfg.get("skull_low", 0.38) * hh + 0.15 * hh, P[:, 2]) \
        * (1 - protect)
    P = P + (ctr_ - P) * (cfg.get("skull_shrink", 0.12) * wb)[:, None]
    P = tuck(P, mh["faces"], tobj, F, cfg, protect=protect)
    # skin that ends up under the hair is painted hair-dark: anything peeking through gaps in the Tripo hair
    # shell reads as hair, not as a bald patch
    under_hair = np.clip(np.maximum(tuck.moved.astype(float), (wb > 0.3).astype(float)) * (1 - protect), 0, 1)
    # ... only where the Tripo surface over it is hair (not the collar, not nape skin)
    hk = np.where(cut["hairlike"] & ~cut["deleted"])[0]
    if len(hk):
        kdh_ = KDTree(len(hk))
        for j, i in enumerate(hk):
            kdh_.insert(cut["Pt"][i], j)
        kdh_.balance()
        kda = KDTree(int((~cut["deleted"]).sum()))
        kept = np.where(~cut["deleted"])[0]
        for j, i in enumerate(kept):
            kda.insert(cut["Pt"][i], int(i))
        kda.balance()
        hl = cut["hairlike"]
        for i in np.where(under_hair > 0)[0]:
            under_hair[i] *= float(hl[kda.find(Vector(P[i]))[1]])
        # never below the lowest hair at the back of the head (the nape stays skin)
        ez_ = float(np.mean([c[2] for c in C["eyes_c"]]))
        under_hair *= T._smoothstep(ez_ - cfg.get("hair_paint_low", 0.15) * hh, ez_ - cfg.get("hair_paint_low", 0.15) * hh + 0.07 * hh,
                                    P[:, 2])
    else:
        under_hair[:] = 0
    if mh["W"].get("ears") is not None and not cfg.get("tuck_ears", False):
        under_hair *= 1 - np.clip(mh["W"]["ears"] * 2, 0, 1)
    Eu = _edges(mh["faces"], len(P))
    for _ in range(2):
        under_hair = _lap(under_hair[:, None], Eu, 0.5, len(P))[:, 0]
    # Taubin relax of the conformed skin (cheeks, jaw, forehead): Tripo's lumpy surface must not survive as
    # shading islands; eye / mouth structure and the loops are kept (no shrink)
    Eh = _edges(mh["faces"], len(P))
    rw = np.clip((1 - C["keep"]) * (1 - 0.7 * C["scalp"]), 0, 1) * cfg.get("relax", 1.0)
    for _ in range(cfg.get("relax_iters", 12)):
        P = _lap(P, Eh, 0.5, len(P), rw)
        P = _lap(P, Eh, -0.53, len(P), rw)
    snap_border(tobj, P, mh["faces"], F, cfg)
    ho = _mesh_obj(name + "_head", P, mh["faces"], mh["uvs"])
    smart_uv(ho)
    # true eyeball centre / radius (the eye proxy = eyeball + a cornea shell in front of it)
    Qe = prox["eyes"]
    fe, _ = _proxy_mesh(mh["proxies"]["eyes"]["obj"])
    labe = _parts(fe, len(Qe))
    C["eye_ctr"], C["eye_rb"] = [], []
    for sg in (1, -1):
        side = Qe[:, 0] * sg > 0
        ls = np.unique(labe[side])
        ball = max(ls, key=lambda l: Qe[labe == l][:, 1].min())          # the part that reaches less far forward
        qb = Qe[labe == ball]
        ctr = (qb.min(0) + qb.max(0)) / 2
        C["eye_ctr"].append(ctr)
        C["eye_rb"].append(float(np.median(np.linalg.norm(qb - ctr, axis=1))))
    masks = vertex_masks(P, mh["faces"], mh, C, F, cfg)
    masks["hair"] = under_hair
    # the mouth cavity must stay inside the (conformed, narrower) chin and cheeks: shrink it toward its middle
    cav = np.clip(masks["inner"], 0, 1)
    if cav.any():
        Eh2 = _edges(mh["faces"], len(P))
        for _ in range(3):
            cav = np.maximum(cav, 0.8 * _lap(cav[:, None], Eh2, 1.0, len(P))[:, 0]) * (masks["lips"] < 0.3)
        mc_ = C["mouth_c"] + np.array((0, 1.6 * C["mouth_w"], -0.2 * C["mouth_w"]))
        P = P + cav[:, None] * (mc_ - P) * (1 - cfg.get("cavity_scale", 0.72))
        ho.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
        ho.data.update()
    img, cols = bake_albedo(ho, P, mh, C, F, tsrc, masks, cfg, cfg.get("tex_res", 2048))
    # head-centre empty (rides the head bone; drives the face shading normal)
    hc = bpy.data.objects.new(name + "_face_ctr", None)
    bpy.context.scene.collection.objects.link(hc)
    ec = (C["eyes_c"][0] + C["eyes_c"][1]) / 2
    hc.location = Vector((0.0, ec[1] + cfg.get("ctr_back", 0.42) * hh, ec[2] - cfg.get("ctr_down", 0.12) * hh))
    hc.empty_display_size = 0.02
    hc.hide_render = True
    objs_ctr = hc
    ho.data.materials.append(skin_material(name + "_skin", img, cfg, hc))
    # ---- proxies
    objs = {"head": ho}
    pe = mh["proxies"]["eyes"]
    faces, uvs = _proxy_mesh(pe["obj"])
    lab = _parts(faces, len(prox["eyes"]))
    eo = _mesh_obj(name + "_eyes", prox["eyes"], faces, uvs)
    # per-vertex eye direction + material per part (cornea shell = the part reaching furthest forward)
    Q = prox["eyes"]
    ev = np.zeros_like(Q)
    cornea = np.zeros(len(Q), bool)
    for ci, c in enumerate(C["eyes_c"]):
        side = (Q[:, 0] > 0) if c[0] > 0 else (Q[:, 0] < 0)
        ls = np.unique(lab[side])
        parts = [(l, Q[lab == l]) for l in ls]
        cl = [l for l, q in parts if q[:, 1].min() <= min(p[1][:, 1].min() for p in parts) + 1e-9]
        ctr = (Q[side].min(0) + Q[side].max(0)) / 2
        dirs = Q[side] - ctr
        ev[side] = dirs / np.maximum(np.linalg.norm(dirs, axis=1, keepdims=True), 1e-9)
        for l in cl:
            cornea |= lab == l
    a = eo.data.attributes.new("eyev", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", ev.astype(np.float32).ravel())
    eo.data.materials.append(eye_material(name + "_eyeball", cfg))
    eo.data.materials.append(cornea_material(name + "_cornea", cfg))
    for p in eo.data.polygons:
        p.material_index = 1 if cornea[p.vertices[0]] else 0
    objs["eyes"] = eo
    for k, rgb in (("teeth", cfg.get("teeth_col", (0.93, 0.88, 0.78))), ("tongue", cfg.get("tongue_col", (0.55, 0.25, 0.24)))):
        if k in prox:
            f2, u2 = _proxy_mesh(mh["proxies"][k]["obj"])
            o = _mesh_obj(name + "_" + k, prox[k], f2, u2)
            src_img = None
            for msrc in mh["proxies"][k]["obj"].data.materials:
                if msrc and msrc.node_tree:
                    for nd in msrc.node_tree.nodes:
                        if nd.type == "TEX_IMAGE" and nd.image and "normal" not in nd.image.name.lower():
                            src_img = src_img or nd.image
            if src_img is not None:
                src_img.pack()
            o.data.materials.append(flat_material(name + "_" + k, rgb, shadow=(0.78, 0.70, 0.66) if k == "teeth" else (0.5, 0.4, 0.4),
                                                  image=src_img))
            objs[k] = o
    # ---- rig: jaw / eye / tongue bones into the new head
    bpy.context.view_layer.objects.active = rig
    for o in bpy.context.selected_objects:
        o.select_set(False)
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = rig.data.edit_bones
    Mi = np.array(rig.matrix_world.inverted())
    loc = lambda p: Vector(Mi[:3, :3] @ p + Mi[:3, 3])
    for bn in ["jaw", "eye.L", "eye.R"] + [b for b in bones if b.startswith("tongue")]:
        if bn not in eb or bn not in bones:
            continue
        h, t, _ = bones[bn]
        e = eb[bn]
        e.head, e.tail = loc(h), loc(t)
        e.use_deform = True
    for S, ci in (("L", 0), ("R", 1)):
        e = eb["eye." + S]
        c = Q[(Q[:, 0] > 0) if S == "L" else (Q[:, 0] < 0)]
        ctr = (c.min(0) + c.max(0)) / 2
        e.head = loc(ctr)
        e.tail = loc(ctr + np.array((0, -0.5 * C["eye_r"] * 2, 0)))
        e.roll = 0.0
        e.parent = eb["head"]
    jw = eb["jaw"]
    jw.parent = eb["head"]
    # face control bones (same as tripo_rig.face_rig)
    fc = eb.get("face") or eb.new("face")
    fc.head = Vector((0.26 * hh + 0.1, F["eye.L"].y, F["top"].z))
    fc.tail = fc.head + Vector((0, 0, 0.08))
    fc.parent = eb["head"]
    fc.use_deform = False
    et = eb.get("eye_target") or eb.new("eye_target")
    cmid = (C["eyes_c"][0] + C["eyes_c"][1]) / 2
    et.head = loc(cmid + np.array((0, -1.2 * hh, 0)))
    et.tail = et.head + Vector((0, 0, 0.05))
    et.parent = eb["head"]
    et.use_deform = False
    for S, ci in (("L", 0), ("R", 1)):
        ab = eb.get("eye_aim." + S) or eb.new("eye_aim." + S)
        c = C["eyes_c"][ci]
        ab.head = loc(np.array((c[0], c[1] - cfg.get("look_dist", 0.6) * hh, c[2])))
        ab.tail = ab.head + Vector((0, 0, 0.03))
        ab.parent = et
        ab.use_deform = False
    bpy.ops.object.mode_set(mode="OBJECT")
    mw = objs_ctr.matrix_world.copy()
    objs_ctr.parent = rig
    objs_ctr.parent_type = "BONE"
    objs_ctr.parent_bone = "head"
    bpy.context.view_layer.update()
    objs_ctr.matrix_world = mw
    for S in ("L", "R"):
        pb = rig.pose.bones["eye." + S]
        for cns in list(pb.constraints):
            pb.constraints.remove(cns)
        cn = pb.constraints.new("DAMPED_TRACK")
        cn.target = rig
        cn.subtarget = "eye_aim." + S
        cn.track_axis = "TRACK_Y"
    # ---- weights
    deform = set(T._deform_bones(rig))
    WH = mh["W"]
    n = len(P)
    acc = {}
    for g, w in WH.items():
        if g not in mh["bones"]:
            continue
        r = _bone_chain_root(mh["bones"], g)
        if g.startswith("eye."):
            r = "head"
        acc[r] = acc.get(r, 0) + w
    tot = sum(acc.values())
    hfrac = np.clip((acc.get("head", 0) + acc.get("jaw", 0)) / np.maximum(tot, 1e-6), 0, 1)
    # anything the jaw moves keeps the MakeHuman weights entirely (no Tripo neck weights in the chin: folds)
    jf = acc.get("jaw", 0) / np.maximum(tot, 1e-6) if isinstance(acc.get("jaw", 0), np.ndarray) else 0
    hfrac = np.clip(hfrac + 3 * jf, 0, 1)
    # Tripo weights at the nearest original vertex (neck continuity with the collar)
    kd = KDTree(len(Pt0))
    for i, p in enumerate(Pt0):
        kd.insert(p, i)
    kd.balance()
    near = np.array([kd.find(Vector(p))[1] for p in P])
    names = sorted(set(names_t) | set(acc) & deform)
    names = [x for x in names if x in deform]
    Wn = np.zeros((n, len(names)))
    ni = {x: i for i, x in enumerate(names)}
    for j, x in enumerate(names_t):
        if x in ni:
            Wn[:, ni[x]] += Wt[near, j] * (1 - hfrac)
    for r, w in acc.items():
        if r in ni:
            Wn[:, ni[r]] += w / np.maximum(tot, 1e-6) * hfrac * (tot > 0)
    T.set_weights(ho, names, Wn, limit=4)
    # the Tripo hair (and whatever else stays on the head) must move exactly like the new skull under it, or the
    # scalp pokes through when the neck bends: copy the head's weights onto it, blended in above the chin
    Pk = T._co(tobj)
    kdh = KDTree(len(P))
    for i, q in enumerate(P):
        kdh.insert(q, i)
    kdh.balance()
    zc = F["chin"].z
    blend = T._smoothstep(zc - cfg.get("hair_w_lo", 0.02) * hh, zc + cfg.get("hair_w_hi", 0.15) * hh, Pk[:, 2])
    sel = np.where(blend > 1e-3)[0]
    if len(sel):
        names_k = [g.name for g in tobj.vertex_groups]
        allnames = names_k + [x for x in names if x not in names_k]
        Wk = T.weights_array(tobj, allnames)
        hi = {x: i for i, x in enumerate(allnames)}
        Wnn = T.weights_array(ho, names)
        for i in sel:
            co, j, dist = kdh.find(Vector(Pk[i]))
            if dist > cfg.get("hair_reach", 0.35) * hh:
                continue
            wt = np.zeros(len(allnames))
            for jn, x in enumerate(names):
                wt[hi[x]] = Wnn[j, jn]
            Wk[i] = Wk[i] * (1 - blend[i]) + wt * blend[i]
        keep_cols = [i for i, x in enumerate(allnames) if Wk[:, i].max() > 1e-4 or x in ("cloth", "cloth_pin")]
        aux = {g.name: g for g in tobj.vertex_groups if g.name not in deform}
        aux_w = {x: Wk[:, hi[x]].copy() for x in aux}
        dnames = [allnames[i] for i in keep_cols if allnames[i] in deform]
        T.set_weights(tobj, dnames, Wk[:, [hi[x] for x in dnames]], limit=4)
        for x, w in aux_w.items():                 # non-bone groups (masks) come back unchanged
            g = tobj.vertex_groups.new(name=x)
            for i in np.where(w > 1e-4)[0]:
                g.add([int(i)], float(w[i]), "REPLACE")
    # proxies: eyes rigid on the eye bones, teeth upper/lower, tongue on the jaw
    gl, gr = eo.vertex_groups.new(name="eye.L"), eo.vertex_groups.new(name="eye.R")
    for i, q in enumerate(Q):
        (gl if q[0] > 0 else gr).add([i], 1.0, "REPLACE")
    for k in ("teeth", "tongue"):
        if k not in objs:
            continue
        o = objs[k]
        Wp = mh["proxies"][k]["W"]
        gh, gj = o.vertex_groups.new(name="head"), o.vertex_groups.new(name="jaw")
        wj = np.zeros(len(prox[k]))
        for g, w in Wp.items():
            if _bone_chain_root(mh["bones"], g) == "jaw":
                wj += w
        tot_p = sum(Wp.values())
        wj = np.clip(wj / np.maximum(tot_p, 1e-6), 0, 1) if k == "teeth" else np.ones(len(prox[k]))
        wj = (wj > 0.5).astype(float) if k == "teeth" else wj
        for i in range(len(wj)):
            if wj[i] > 0:
                gj.add([i], float(wj[i]), "REPLACE")
            if wj[i] < 1:
                gh.add([i], float(1 - wj[i]), "REPLACE")
    for k, o in objs.items():
        o.parent = rig
        o.matrix_parent_inverse = rig.matrix_world.inverted()
        md = o.modifiers.new("Armature", "ARMATURE")
        md.object = rig
        o["ink_face"] = k            # outer contour only (tripo_rig.ink_characters); eyes / teeth / tongue none
        if k != "head":
            o.visible_shadow = False
    # ---- shape keys + drivers
    K = unit_keys(D, P, C, F, mh, cfg)
    # a hint of the mouth-corner lift baked into the rest face: relaxed, not sulking (corners otherwise sit low
    # once the mouth is narrowed to the Tripo width)
    rs = cfg.get("smile_rest", 0.2)
    if rs and "mouth-corner-puller_L" in K:
        P = P + rs * (K["mouth-corner-puller_L"] + K["mouth-corner-puller_R"])
        ho.data.vertices.foreach_set("co", P.astype(np.float32).ravel())
        ho.data.update()
    rest_lid = cfg.get("lid_rest", -0.15)
    ho.shape_key_add(name="Basis")
    for k, d in K.items():
        sk = ho.shape_key_add(name=k, from_mix=False)
        sk.data.foreach_set("co", (P + d).astype(np.float32).ravel())
        sk.slider_min, sk.slider_max = -0.5, 1.5
        sk.value = 0.0
    _face_props(rig)
    _hook_drivers(ho, rig, K, hh, rest_lid, cfg)
    smooth_normals(ho, rig, cfg)
    if cfg.get("subsurf", 1):
        sm = ho.modifiers.new("Subsurf", "SUBSURF")
        sm.levels = sm.render_levels = cfg.get("subsurf", 1)
        if hasattr(sm, "use_custom_normals"):
            sm.use_custom_normals = True
    # the face casts no shadow onto itself (no nose / brow triangles); hair and costume still shadow it
    ho.visible_shadow = False
    rig["mh_face"] = True
    # ---- clean up the MakeHuman source objects
    for o in list(bpy.data.objects):
        if o.name.startswith("MHsrc"):
            bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.armatures, bpy.data.materials):
        for d in list(coll):
            if d.users == 0:
                coll.remove(d)
    return objs


def _face_props(rig):
    pb = rig.pose.bones["face"]
    for p in T.CONTROLS + MH_EXTRA:
        pb[p] = 0.0
        ui = pb.id_properties_ui(p)
        ui.update(min=0.0, max=1.0, soft_min=0.0, soft_max=1.0)


def _hook_drivers(ho, rig, K, hh, rest_lid, cfg):
    kb = ho.data.shape_keys.key_blocks
    terms = {}                              # shape key -> {control: coef}
    for ctl, mp in MH_MAP.items():
        for S, s in (("L", "left"), ("R", "right")):
            c = ctl.format(S=S)
            for u, w in mp.items():
                key = u.format(S=S, s=s)
                if key in kb and w:
                    terms.setdefault(key, {})
                    terms[key][c] = w
    for vis, (_, mp) in MH_VIS.items():
        for u, w in mp.items():
            for S in ("L", "R"):
                key = u if u in kb else u + "_" + S
                if key in kb:
                    terms.setdefault(key, {})
                    terms[key][vis] = w
    lz = ("lz", "eye_target", "LOC_Y")
    for key, tm in terms.items():
        props = sorted(tm)
        expr = "+".join(f"{w:g}*{c}" for c, w in tm.items())
        extra = None
        if "closure" in key:
            # relaxed lids at rest, lids follow the gaze down, opened lids cancel the rest closure
            # rest value fades out as the controls close the lid (a full blink still reaches 1.0)
            expr = (f"{rest_lid}*(1 - min(1, {expr} + lid_wide + 2*brow_up)) + {expr} + 0.35*max(0, -lz/{0.25 * hh:.4f})")
            props = sorted(set(props) | {"lid_wide", "brow_up"})
            extra = [lz]
        if "slit" in key:
            # lower lids sit on the iris at rest (no white below it), cancelled by wide-open lids
            sr = cfg.get('slit_rest', 0.15)
            expr = f"{sr}*(1 - min(1, {expr} + lid_wide + brow_up)) + {expr}"
            props = sorted(set(props) | {"lid_wide", "brow_up"})
        if key == "lips_close" and cfg.get("lip_seal", 0.45):
            # relaxed lips meet at rest (MakeHuman's neutral mouth is slightly parted); any mouth action releases
            ls_ = cfg.get("lip_seal", 0.45)
            rel = "jaw+smile+frown+mouth_stretch+vis_A+vis_E+vis_I+vis_O+vis_U+vis_FV"
            expr = f"{ls_}*(1-min(1,3*({rel})))+{expr}"
            props = sorted(set(props) | set(rel.split("+")))
        if "opened-up" in key:
            expr = f"{expr} + 0.3*max(0, lz/{0.25 * hh:.4f})"
            extra = [lz]
        _drv(kb[key], "value", f"max(-0.3, min(1.0, {expr}))", rig, props, extra)
    # jaw
    b = rig.data.bones["jaw"]
    ax = b.matrix_local.col[0].to_3d()
    tl = b.tail_local - b.head_local
    sgn = 1.0 if (Matrix.Rotation(0.3, 3, ax) @ tl).z < tl.z else -1.0
    rig.pose.bones["jaw"].rotation_mode = "XYZ"
    jaw_expr = "(jaw + " + " + ".join(f"{v[0]}*{k}" for k, v in MH_VIS.items()) + ")"
    rig.pose.bones["jaw"].driver_remove("rotation_euler", 0)
    _drv(rig.pose.bones["jaw"], "rotation_euler", f"{sgn * math.radians(cfg.get('jaw_deg', 20.0))}*min(1.2, {jaw_expr})",
         rig, ["jaw"] + list(MH_VIS), index=0)


def snap_border(tobj, head_P, faces, F, cfg):
    """The open border the cut left on the Tripo mesh (hairline, collar rim, around the ears): relaxed along
    the border (no jaggies) and laid onto the new skin so no gap / inner side of the shell shows."""
    hh = F["top"].z - F["chin"].z
    me = tobj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    hb = BVHTree.FromPolygons([tuple(p) for p in head_P], faces)
    bverts = [v for v in bm.verts if v.is_boundary]
    near = {}
    for v in bverts:
        r = hb.find_nearest(v.co, cfg.get("snap_reach", 0.10) * hh)
        if r[0] is not None:
            near[v.index] = v
    for _ in range(cfg.get("border_relax", 14)):
        new = {}
        for i, v in near.items():
            nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(nb) == 2:
                new[i] = v.co * 0.5 + (nb[0].co + nb[1].co) * 0.25
        for i, c in new.items():
            near[i].co = c
    gap = cfg.get("snap_gap", 0.002) * hh
    for i, v in near.items():
        r = hb.find_nearest(v.co, cfg.get("snap_reach", 0.10) * hh)
        if r[0] is not None:
            v.co = r[0] + r[1] * gap
    # one ring in from the border follows halfway (no kink)
    ring = {}
    for v in near.values():
        for e in v.link_edges:
            o = e.other_vert(v)
            if o.index not in near and not o.is_boundary:
                ring.setdefault(o.index, (o, []))[1].append(v.co.copy())
    for i, (o, cs) in ring.items():
        avg = sum(cs, Vector()) / len(cs)
        o.co = o.co.lerp(avg, 0.25)
    bm.to_mesh(me)
    bm.free()
    me.update()


def smooth_normals(ho, rig, cfg):
    """Shading normals from a heavily smoothed twin of the head: the twin carries the same shape keys (and
    drivers) and armature, then a strong Smooth modifier; the head takes its normals with Data Transfer.
    Big soft form shading (sockets, under nose / lip / cheekbone, jaw side) instead of faceted planes."""
    tw = ho.copy()
    tw.data = ho.data.copy()
    tw.name = ho.name + "_nrm"
    for c in ho.users_collection:
        c.objects.link(tw)
    # drivers of the shape keys live on the Key datablock: re-point the copy's drivers at the same rig props
    key = tw.data.shape_keys
    if key is not None and ho.data.shape_keys.animation_data and \
            (key.animation_data is None or len(key.animation_data.drivers) == 0):
        if key.animation_data is None:
            key.animation_data_create()
        for fc in ho.data.shape_keys.animation_data.drivers:
            key.animation_data.drivers.from_existing(src_driver=fc)
    for m in list(tw.modifiers):
        if m.type != "ARMATURE":
            tw.modifiers.remove(m)
    sm = tw.modifiers.new("Smooth", "LAPLACIANSMOOTH") if cfg.get("nrm_laplacian", False) else tw.modifiers.new("Smooth", "SMOOTH")
    if sm.type == "SMOOTH":
        sm.factor = cfg.get("nrm_smooth_factor", 1.0)
        sm.iterations = cfg.get("nrm_smooth_iters", 14)
    tw.hide_render = True
    tw.hide_viewport = False
    tw.visible_shadow = False
    tw.pop("ink_face", None)
    dt = ho.modifiers.new("SmoothNormals", "DATA_TRANSFER")
    dt.object = tw
    dt.use_loop_data = True
    dt.data_types_loops = {"CUSTOM_NORMAL"}
    dt.loop_mapping = "TOPOLOGY"
    dt.mix_factor = cfg.get("nrm_mix", 0.85)
    return tw
