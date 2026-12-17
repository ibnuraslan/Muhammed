"""Mesh surgery used by s3_face.py (runs before shape keys exist):
   sleeve_hem_cut(): separate each sleeve from the arm along the hem, add a sleeve lip + an arm skirt under the sleeve.
   mirror_left_hand_to_right(): replace the fused right hand with the clean left hand, mirrored and stitched at the wrist.
"""
import bmesh, math, numpy as np
from mathutils import Vector, Matrix
from collections import deque


def _face_col(f, uvl, px, W_, H_):
    uvc = sum((l[uvl].uv for l in f.loops), Vector((0, 0))) / len(f.loops)
    return px[min(max(int(uvc.y * H_), 0), H_ - 1), min(max(int(uvc.x * W_), 0), W_ - 1), :3]


def _bfs_recolour(bad, good_pred, uvl):
    src = {}; q = deque()
    for f in bad:
        for e in f.edges:
            for g in e.link_faces:
                if g not in bad and good_pred(g) and f not in src: src[f] = g; q.append(f)
    while q:
        f = q.popleft()
        for e in f.edges:
            for g in e.link_faces:
                if g in bad and g not in src: src[g] = src[f]; q.append(g)
    for f, g in src.items():
        uvc = sum((l[uvl].uv for l in g.loops), Vector((0, 0))) / len(g.loops)
        for l in f.loops: l[uvl].uv = uvc
    return len(src)


def sleeve_hem_cut(me, arm, px, log, names=None):
    global NAMES; NAMES = names or []
    H_, W_ = px.shape[0], px.shape[1]
    bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv['LeoUV']
    sleeve_flag = bm.verts.layers.float.new('sleeve')
    info = {}
    for s, sg in (('L', 1), ('R', -1)):
        S_ = Vector(arm.data.bones[s + '_Upperarm'].head_local); E_ = Vector(arm.data.bones[s + '_Forearm'].head_local)
        d = E_ - S_; L2 = d.length_squared; dn = d.normalized()
        def tr(p):
            t = (p - S_).dot(d) / L2; foot = S_ + d * t; return t, (p - foot).length, foot
        dl = bm.verts.layers.deform.active
        gidx = {g: i for i, g in enumerate(NAMES)}
        armg = {gidx[s + k] for k in ('_Upperarm', '_UpperarmTwist01', '_Forearm', '_ForearmTwist01') if s + k in gidx}
        def awf(f): return sum(sum(w for g, w in v[dl].items() if g in armg) for v in f.verts) / len(f.verts)
        tube = []
        for f in bm.faces:
            c = f.calc_center_median()
            if (c.y * sg) < 0.05: continue
            t, r, _ = tr(c)
            if 0.25 < t < 1.1 and r < 0.045 and awf(f) > 0.6: tube.append((f, t))
        # hem position: where navy stops along the arm
        ts = np.array([t for f, t in tube]); nav = np.array([1.0 if (lambda cc: cc[2] > cc[0])(_face_col(f, uvl, px, W_, H_)) else 0.0 for f, t in tube])
        bins = np.linspace(0.3, 1.05, 31); frac = []
        for a_, b_ in zip(bins[:-1], bins[1:]):
            m = (ts >= a_) & (ts < b_); frac.append(nav[m].mean() if m.any() else np.nan)
        frac = np.array(frac); mids = 0.5 * (bins[:-1] + bins[1:])
        ok = ~np.isnan(frac)
        idx = np.nonzero(ok & (frac < 0.5))[0]
        t_h = float(mids[idx[0]]) if len(idx) else 0.6
        log(s, 'hem at t =', round(t_h, 3))
        side = {f: (t >= t_h) for f, t in tube}   # True = arm side
        tdict = dict(tube)
        cut = [e for e in bm.edges if len(e.link_faces) == 2 and all(g in side for g in e.link_faces)
               and side[e.link_faces[0]] != side[e.link_faces[1]] and all(abs(tdict[g] - t_h) < 0.07 for g in e.link_faces)]
        bmesh.ops.split_edges(bm, edges=cut)
        # recolour so the cut is a clean colour line
        sl_bad = {f for f, t in tube if not side[f] and (lambda cc: cc[0] > cc[2] * 1.05)(_face_col(f, uvl, px, W_, H_))}
        ar_bad = {f for f, t in tube if side[f] and (lambda cc: cc[2] > cc[0])(_face_col(f, uvl, px, W_, H_))}
        n1 = _bfs_recolour(sl_bad, lambda g: g in side and not side[g] and g not in sl_bad, uvl)
        n2 = _bfs_recolour(ar_bad, lambda g: g in side and side[g] and g not in ar_bad, uvl)
        # boundary loops created by the cut
        bnd = [e for e in bm.edges if e.is_boundary and all(f in side for f in e.link_faces)]
        sl_e = [e for e in bnd if not side[e.link_faces[0]]]
        ar_e = [e for e in bnd if side[e.link_faces[0]]]
        # straighten the hem: snap the cut vertices (both copies) onto the ring t = t_h
        for v in {w for e in bnd for w in e.verts}:
            t, r, foot = tr(v.co); rad = (v.co - foot)
            v.co = S_ + d * t_h + rad
        # one clean colour for the lip (navy) and the skirt (skin)
        def pick_uv(faces, want_navy):
            best = None; bd = 9
            cols = [(f, _face_col(f, uvl, px, W_, H_)) for f in faces]
            med = np.median(np.array([c for f, c in cols if (c[2] > c[0]) == want_navy]), axis=0)
            for f, c in cols:
                if (c[2] > c[0]) != want_navy: continue
                dd = float(np.abs(c - med).sum())
                if dd < bd: bd = dd; best = f
            return sum((l[uvl].uv for l in best.loops), Vector((0, 0))) / len(best.loops)
        uv_navy = pick_uv([f for f, t in tube if not side[f] and t > t_h - 0.15], True)
        uv_skin = pick_uv([f for f, t in tube if side[f] and t < t_h + 0.2], False)
        # sleeve lip: fold the hem inward (fabric thickness)
        ext = bmesh.ops.extrude_edge_only(bm, edges=sl_e)
        for f in [g for g in ext['geom'] if isinstance(g, bmesh.types.BMFace)]:
            for l in f.loops: l[uvl].uv = uv_navy
        for w in [g for g in ext['geom'] if isinstance(g, bmesh.types.BMVert)]:
            t, r, foot = tr(w.co); rad = (w.co - foot).normalized()
            w.co = w.co - rad * 0.0013 - dn * 0.0018
        # arm skirt: continue the skin up inside the sleeve so no gap can show
        ext = bmesh.ops.extrude_edge_only(bm, edges=ar_e)
        for f in [g for g in ext['geom'] if isinstance(g, bmesh.types.BMFace)]:
            for l in f.loops: l[uvl].uv = uv_skin
        for w in [g for g in ext['geom'] if isinstance(g, bmesh.types.BMVert)]:
            t, r, foot = tr(w.co); rad = (w.co - foot).normalized()
            w.co = foot - dn * 0.012 + rad * min(r, 0.0235) * 0.93
        # sleeve mask for the weight pass
        for f, t in tube:
            if not side[f]:
                for v in f.verts: v[sleeve_flag] = 1.0
        info[s] = (t_h, len(cut), n1, n2)
        log(s, 'hem split edges', len(cut), 'recoloured sleeve/arm faces', n1, n2, 'lip edges', len(sl_e), 'skirt edges', len(ar_e))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free(); me.update()
    return info


def _ordered_loop(edges):
    vs = {}
    for e in edges:
        a, b = e.verts
        vs.setdefault(a, []).append(b); vs.setdefault(b, []).append(a)
    start = next(iter(vs)); loop = [start]; prev = None; cur = start
    while True:
        nxt = [w for w in vs[cur] if w is not prev]
        if not nxt: break
        nx = nxt[0]
        if nx is start: break
        loop.append(nx); prev, cur = cur, nx
        if len(loop) > len(vs): break
    return loop


def mirror_left_hand_to_right(me, arm, names, log, px=None):
    global PX; PX = px
    B = arm.data.bones
    def frame(s):
        h = Vector(B[s + '_Hand'].head_local); fa = Vector(B[s + '_Forearm'].head_local)
        n = (h - fa).normalized(); P = h - n * 0.007
        u = (Vector(B[s + '_Mid1'].head_local) - h); u = (u - n * u.dot(n)).normalized()
        return P, n, u
    PL, nL, uL = frame('L'); PR, nR, uR = frame('R')
    mir = lambda v: Vector((v.x, -v.y, v.z))
    PLm, nLm, uLm = mir(PL), mir(nL), mir(uL)
    A = Matrix((nLm, uLm, nLm.cross(uLm))).transposed(); Bm = Matrix((nR, uR, nR.cross(uR))).transposed()
    Rm = Bm @ A.inverted()
    bm = bmesh.new(); bm.from_mesh(me); dl = bm.verts.layers.deform.active; uvl = bm.loops.layers.uv['LeoUV']
    gi = {nm: i for i, nm in enumerate(names)}
    handset = lambda s: {gi[nm] for nm in names if nm.startswith(s + '_') and any(k in nm for k in ('Hand', 'Thumb', 'Index', 'Mid', 'Ring', 'Pinky'))}
    hL, hR = handset('L'), handset('R')
    def hw(v, hs): return sum(w for g, w in v[dl].items() if g in hs)
    def pick(P, n, hs):
        out = []
        for f in bm.faces:
            c = f.calc_center_median()
            if (c - P).dot(n) > 0 and sum(hw(v, hs) for v in f.verts) / len(f.verts) > 0.5: out.append(f)
        return out
    FL = pick(PL, nL, hL); FR = pick(PR, nR, hR)
    log('hand faces L', len(FL), 'R', len(FR))
    dup = bmesh.ops.duplicate(bm, geom=FL + list({v for f in FL for v in f.verts}) + list({e for f in FL for e in f.edges}))
    nv = [g for g in dup['geom'] if isinstance(g, bmesh.types.BMVert)]
    nf = [g for g in dup['geom'] if isinstance(g, bmesh.types.BMFace)]
    remap = {gi[nm]: gi['R' + nm[1:]] for nm in names if nm.startswith('L_') and ('R' + nm[1:]) in gi}
    for v in nv:
        v.co = PR + Rm @ (mir(v.co) - PLm)
        dv = dict(v[dl].items()); v[dl].clear()
        for g, w in dv.items(): v[dl][remap.get(g, g)] = w
    bmesh.ops.reverse_faces(bm, faces=nf)
    bmesh.ops.delete(bm, geom=FR, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    nvs = set(nv)
    ringR_e = [e for e in bm.edges if e.is_boundary and not any(w in nvs for w in e.verts) and (e.verts[0].co - PR).length < 0.05]
    ringN_e = [e for e in bm.edges if e.is_boundary and all(w in nvs for w in e.verts)]
    loopR = _ordered_loop(ringR_e); loopN = _ordered_loop(ringN_e)
    log('wrist rings', len(loopR), len(loopN))
    b1 = uR; b2 = nR.cross(uR)
    def ang(v):
        p = v.co - PR; return math.atan2(p.dot(b2), p.dot(b1))
    def orient(lp):
        a = [ang(v) for v in lp]; d_ = sum(((a[(i + 1) % len(a)] - a[i] + math.pi) % (2 * math.pi)) - math.pi for i in range(len(a)))
        lp = lp if d_ > 0 else lp[::-1]
        k = min(range(len(lp)), key=lambda i: ang(lp[i]) % (2 * math.pi)); return lp[k:] + lp[:k]
    loopR = orient(loopR); loopN = orient(loopN)
    i = j = 0; nR_, nN_ = len(loopR), len(loopN); made = []
    def a2(v): return ang(v) % (2 * math.pi)
    while i < nR_ or j < nN_:
        a0, a1 = loopR[i % nR_], loopR[(i + 1) % nR_]; b0, b1_ = loopN[j % nN_], loopN[(j + 1) % nN_]
        ai = a2(a1) + (2 * math.pi if i + 1 >= nR_ else 0); bj = a2(b1_) + (2 * math.pi if j + 1 >= nN_ else 0)
        if (j >= nN_) or (i < nR_ and ai <= bj):
            try: made.append(bm.faces.new((a0, a1, b0)))
            except ValueError: pass
            i += 1
        else:
            try: made.append(bm.faces.new((a0, b1_, b0)))
            except ValueError: pass
            j += 1
    # UVs for the zipper band: copy from each vertex's existing corner
    madeset = set(made)
    fa = list({g for v in loopR + loopN for g in v.link_faces if g not in madeset})
    def fuv(g): return sum((l[uvl].uv for l in g.loops), Vector((0, 0))) / len(g.loops)
    cols = np.array([PX[min(int(fuv(g).y * PX.shape[0]), PX.shape[0] - 1), min(int(fuv(g).x * PX.shape[1]), PX.shape[1] - 1), :3] for g in fa])
    med = np.median(cols, axis=0); best = int(np.argmin(np.abs(cols - med).sum(1)))
    skin_uv = fuv(fa[best])
    for f in made:
        for l in f.loops: l[uvl].uv = skin_uv.copy()
    # relax the wrist band a little (both rings + 2 rings around)
    band = set(loopR) | set(loopN)
    for _ in range(2):
        band |= {w for v in list(band) for e in v.link_edges for w in e.verts}
    for _ in range(6):
        newp = {}
        for v in band:
            nb_ = [e.other_vert(v).co for e in v.link_edges]
            if nb_: newp[v] = v.co * 0.5 + (sum(nb_, Vector()) / len(nb_)) * 0.5
        for v, p in newp.items(): v.co = p
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    nb = sum(1 for e in bm.edges if e.is_boundary and (e.verts[0].co - PR).length < 0.05)
    log('right hand replaced by mirrored left; zipper faces', len(made), 'open edges left near wrist', nb)
    if nb:
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary and (e.verts[0].co - PR).length < 0.05], sides=64)
    bm.to_mesh(me); bm.free(); me.update()
