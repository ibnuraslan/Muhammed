# EagleBeak_v103: the beak is the Sketchfab model's OWN beak, split off the body at the face, upper/lower at the gape,
# broken with a jagged fracture; the prosthetic is the exact complement (same boundary verts, same cap) -> zero gap.
# Overrides BeakFrame + profile functions of rig_v103 (exec after it).
import bpy, bmesh, math, os
from mathutils import Vector, Matrix
HC = Vector((-0.2057, 0.104, 0.8903)); GAPE_Z = 0.889
P_FACE = 0.018; P_LOWER_END = 0.066
EYE_R_SURF = HC + F_HEAD * -0.012 + S_HEAD * 0.044 + Vector((0, 0, 0.911 - HC.z)); EYE_R_N = (S_HEAD + F_HEAD * 0.45 - UPV * 0.08).normalized()
EYE_L_SURF = HC + F_HEAD * -0.012 - S_HEAD * 0.044 + Vector((0, 0, 0.911 - HC.z)); EYE_L_N = (-S_HEAD + F_HEAD * 0.45 - UPV * 0.08).normalized()

class BeakFrame:
    def __init__(self, me):
        self.f = F_HEAD.copy(); self.s = S_HEAD.copy(); self.u = UPV.copy()
        self.O = HC + F_HEAD * P_FACE; self.O.z = GAPE_Z
        self.M = Matrix((self.f, self.s, self.u)).transposed()
        self.stub_idx = []; self.cen = self.O.copy()
    def w(self, x, y, z): return self.O + self.M @ Vector((x, y, z))
    def wd(self, d): return self.M @ Vector(d)
    def loc(self, p): return self.M.transposed() @ (Vector(p) - self.O)

def _region(E, BF):
    me = E.data; bi = [i for i, m in enumerate(me.materials) if "Body" in m.name]
    up, lo = [], []
    for p in me.polygons:
        if p.material_index not in bi: continue
        q = [BF.loc(me.vertices[v].co) for v in p.vertices]
        if all(v.x > 0.0 for v in q) and all(abs(v.y) < 0.045 and -0.035 < v.z < 0.055 for v in q):
            cz = sum(v.z for v in q) / len(q); cx = sum(v.x for v in q) / len(q)
            (lo if (cz < 0.0 and cx < P_LOWER_END - P_FACE) else up).append(p.index)
    return up, lo

def _split(E, idx, name):
    bm = bmesh.new(); bm.from_mesh(E.data); bm.faces.ensure_lookup_table()
    sel = set(idx); nb = bmesh.new(); vm = {}
    uvl = bm.loops.layers.uv.active; uv2 = nb.loops.layers.uv.new("UVMap")
    for fi in idx:
        f = bm.faces[fi]; vs = []
        for v in f.verts:
            if v not in vm: vm[v] = nb.verts.new(v.co)
            vs.append(vm[v])
        try:
            nf = nb.faces.new(vs); nf.smooth = True; nf.material_index = 0
            for l1, l2 in zip(f.loops, nf.loops): l2[uv2].uv = l1[uvl].uv
        except ValueError: pass
    m2 = bpy.data.meshes.new(name); nb.to_mesh(m2); nb.free()
    m2.materials.append(E.data.materials[E.data.polygons[idx[0]].material_index])
    bm.free()
    o = bpy.data.objects.new(name, m2); bpy.context.scene.collection.objects.link(o); o.matrix_world = E.matrix_world.copy()
    return o

def _delete_faces(E, idx):
    bm = bmesh.new(); bm.from_mesh(E.data); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in idx], context='FACES_ONLY')
    bm.to_mesh(E.data); bm.free()

PROF = {}
def _profiles(up, lo, BF):
    U = [BF.loc(v.co) for v in up.data.vertices]; L = [BF.loc(v.co) for v in lo.data.vertices]
    xs = [i * 0.003 for i in range(0, 30)]
    def prof(P, fn):
        out = []
        for x in xs:
            b = [p for p in P if abs(p.x - x) < 0.003]
            out.append(fn(b) if b else None)
        return out
    PROF["x"] = xs
    PROF["top"] = prof(U, lambda b: max(p.z for p in b)); PROF["bot"] = prof(U, lambda b: min(p.z for p in b))
    PROF["wid"] = prof(U, lambda b: max(abs(p.y) for p in b)); PROF["lbot"] = prof(L, lambda b: min(p.z for p in b))
    PROF["L_UP"] = max(p.x for p in U); PROF["L_LO"] = max(p.x for p in L) if L else 0.04
def _interp(key, x, default):
    xs = PROF["x"]; vs = PROF[key]
    pts = [(a, v) for a, v in zip(xs, vs) if v is not None]
    if not pts: return default
    if x <= pts[0][0]: return pts[0][1]
    for (a0, v0), (a1, v1) in zip(pts, pts[1:]):
        if a0 <= x <= a1: return v0 + (v1 - v0) * (x - a0) / (a1 - a0)
    return pts[-1][1]
def top_u(x): return _interp("top", x, 0.03)
def bot_u(x): return min(_interp("bot", x, 0.0), 0.0) if x < PROF.get("L_LO", 0.04) else _interp("bot", x, 0.0)
def wid_u(x): return _interp("wid", x, 0.012)
def top_l(x): return -0.0005
def bot_l(x): return _interp("lbot", x, -0.012)
def wid_l(x): return max(0.001, wid_u(x) - 0.002)

def jag_at(p_local, c_local):
    ph = math.atan2(p_local.z - c_local.z, p_local.y - c_local.y)
    return 0.0035 * math.sin(5 * ph + 0.4) + 0.0022 * math.sin(11 * ph + 1.3) + 0.0012 * math.sin(23 * ph)

SEAM = []
def clean_eyes(E):
    """the model's eyes are blurry paint in its body texture: they are painted out (inpainted with the surrounding head
    white, in UV space) so only the new 3D eyeballs show; no extra material, no patch edge, no ring"""
    import numpy as np
    me = E.data
    bi = [i for i, m in enumerate(me.materials) if "Body" in m.name][0]
    mat_ = me.materials[bi]
    tex = [n for n in mat_.node_tree.nodes if n.type == 'TEX_IMAGE'][0]
    img = tex.image; W, H = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)
    mask = np.zeros((H, W), dtype=bool)
    uvl = me.uv_layers.active.data
    R = float(os.environ.get("EYE_PAINT_R", "0.036"))
    nf = 0
    for p in me.polygons:
        if p.material_index != bi: continue
        if min((p.center - EYE_R_SURF).length, (p.center - EYE_L_SURF).length) > R: continue
        nf += 1
        uv = [uvl[li].uv for li in p.loop_indices]
        for k in range(1, len(uv) - 1):
            tri = np.array([[uv[0].x * W, uv[0].y * H], [uv[k].x * W, uv[k].y * H], [uv[k + 1].x * W, uv[k + 1].y * H]])
            x0, y0 = np.floor(tri.min(0)).astype(int) - 1; x1, y1 = np.ceil(tri.max(0)).astype(int) + 1
            x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W - 1), min(y1, H - 1)
            if x1 < x0 or y1 < y0: continue
            yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1] + 0.5
            (ax, ay), (bx, by), (cx, cy) = tri
            d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(d) < 1e-9: continue
            l1 = ((by - cy) * (xx - cx) + (cx - bx) * (yy - cy)) / d
            l2 = ((cy - ay) * (xx - cx) + (ax - cx) * (yy - cy)) / d
            ins = (l1 >= -0.02) & (l2 >= -0.02) & (1 - l1 - l2 >= -0.02)
            mask[y0:y1 + 1, x0:x1 + 1] |= ins
    # grow the mask 2 px, then diffuse the surrounding colour in (Jacobi), only inside the mask
    m2 = mask.copy()
    for _ in range(2):
        m2[1:, :] |= m2[:-1, :]; m2[:-1, :] |= m2[1:, :]; m2[:, 1:] |= m2[:, :-1]; m2[:, :-1] |= m2[:, 1:]
    ys, xs = np.nonzero(m2)
    if len(ys):
        y0, y1 = max(ys.min() - 4, 0), min(ys.max() + 5, H); x0, x1 = max(xs.min() - 4, 0), min(xs.max() + 5, W)
        sub = px[y0:y1, x0:x1, :3].copy(); mk = m2[y0:y1, x0:x1]
        known = sub[~mk].mean(0); sub[mk] = known
        for _ in range(int(os.environ.get("EYE_PAINT_IT", "600"))):
            av = (np.roll(sub, 1, 0) + np.roll(sub, -1, 0) + np.roll(sub, 1, 1) + np.roll(sub, -1, 1)) / 4.0
            sub[mk] = av[mk]
        # the fill takes the crown's white (low-saturation, bright known pixels), faded in from the mask border over 6 px
        kn = sub[~mk]; sat = kn.max(1) - kn.min(1); lum = kn.mean(1)
        wh = kn[(sat < 0.12) & (lum > np.percentile(lum, 50))]
        white = np.median(wh, 0) if len(wh) > 20 else known
        dist = np.zeros(mk.shape, dtype=np.float32); cur = mk.copy()
        for k_ in range(1, 7):
            er = cur.copy(); er[1:, :] &= cur[:-1, :]; er[:-1, :] &= cur[1:, :]; er[:, 1:] &= cur[:, :-1]; er[:, :-1] &= cur[:, 1:]
            dist[er] = k_; cur = er
        wgt = np.clip(dist / 6.0, 0, 1)[..., None]
        sub = np.where(mk[..., None], sub * (1 - wgt) + white[None, None, :] * wgt, sub)
        # a little feather-grain noise so the painted area is not flat
        rng = np.random.default_rng(3)
        sub[mk] += (rng.random((mk.sum(), 1)) - 0.5) * 0.04
        px[y0:y1, x0:x1, :3] = sub
        EYE_SKIN_COL.append(tuple(float(c) for c in sub[mk].mean(0)) + (1.0,))
    new = img.copy(); new.name = img.name + "_v103_eyes_painted_out"
    new.pixels.foreach_set(px.ravel()); new.update(); new.pack()
    tex.image = new
    return nf
EYE_SKIN_COL = []

def recolour_stray_cards(E, reach=0.012):
    """dark (brown) feather cards that sit inside the white head/neck plumage read as black specks: they take the white
    feather material"""
    import mathutils.kdtree as kdt
    me = E.data
    wi = [i for i, m in enumerate(me.materials) if m and "White_feather" in m.name]
    fi = [i for i, m in enumerate(me.materials) if m and m.name.startswith("Feather_texture")]
    if not wi or not fi: return 0
    wv = list({v for p in me.polygons if p.material_index in wi for v in p.vertices})
    kd = kdt.KDTree(len(wv))
    for k, v in enumerate(wv): kd.insert(me.vertices[v].co, k)
    kd.balance()
    # whole cards (connected faces) move together
    import bmesh as _bm
    b = _bm.new(); b.from_mesh(me); b.faces.ensure_lookup_table()
    seen = set(); n = 0
    for f in b.faces:
        if f.material_index not in fi or f.index in seen: continue
        st = [f]; comp = []; seen.add(f.index)
        while st:
            x = st.pop(); comp.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y.index not in seen and y.material_index in fi: seen.add(y.index); st.append(y)
        near = sum(1 for g in comp if kd.find(g.calc_center_median())[2] < reach)
        cc = sum((g.calc_center_median() for g in comp), Vector()) / len(comp)
        in_head = (cc - HC).length < float(os.environ.get("HEAD_WHITE_R", "0.22"))     # a bald eagle's head has no brown cards
        if near >= 0.5 * len(comp) or in_head:
            for g in comp: me.polygons[g.index].material_index = wi[0]; n += 1
    b.free()
    return n

def river_water_detail(nt):
    """flow ripples at two scales, darker around the rocks (deep), lighter toward the banks (shallow)"""
    N = nt.nodes; L = nt.links; b = N["Principled BSDF"]
    if "rw2" in N: return
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.5, 9.0, 1.0)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    n2 = N.new("ShaderNodeTexNoise"); n2.name = "rw2"; n2.inputs["Scale"].default_value = 22.0; n2.inputs["Detail"].default_value = 8
    L.new(mp.outputs["Vector"], n2.inputs["Vector"])
    old = [x for x in N if x.type == 'BUMP'][0]
    bp2 = N.new("ShaderNodeBump"); bp2.inputs["Strength"].default_value = 0.45; bp2.inputs["Distance"].default_value = 0.01
    L.new(n2.outputs["Fac"], bp2.inputs["Height"]); L.new(old.outputs["Normal"], bp2.inputs["Normal"])
    old.inputs["Strength"].default_value = 0.5
    L.new(bp2.outputs["Normal"], b.inputs["Normal"])
    ln = N.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'; L.new(tc.outputs["Object"], ln.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.8; mr.inputs[2].default_value = 5.0
    L.new(ln.outputs["Value"], mr.inputs[0])
    cr = N.new("ShaderNodeValToRGB"); L.new(mr.outputs[0], cr.inputs[0])
    cr.color_ramp.elements[0].color = lin("27402E"); cr.color_ramp.elements[1].color = lin("7A9468")
    L.new(cr.outputs[0], b.inputs["Base Color"])
    b.inputs["Specular IOR Level"].default_value = 1.0; b.inputs["Roughness"].default_value = 0.012

def trout_skin(m):
    """rainbow-trout skin: olive back, silver-pink flank band, dark spots (over the model's own texture)"""
    nt = m.node_tree; N = nt.nodes; L = nt.links
    if "tskin" in N: return
    b = [x for x in N if x.type == 'BSDF_PRINCIPLED'][0]; bc = b.inputs["Base Color"]
    src = bc.links[0].from_socket if bc.links else None
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
    # Generated coords: the fish's bbox; back = high z (it is laid on its side in world, but Generated follows the mesh data)
    cr = N.new("ShaderNodeValToRGB"); cr.name = "tskin"
    L.new(sep.outputs[1], cr.inputs[0])
    e = cr.color_ramp.elements; e[0].position = 0.0; e[0].color = lin("D9D6CF"); e[1].position = 1.0; e[1].color = lin("4A5236")
    e.new(0.42).color = lin("D8B6AE"); e.new(0.55).color = lin("B9A49A"); e.new(0.70).color = lin("6E7350")
    vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 160.0; L.new(tc.outputs["Object"], vo.inputs["Vector"])
    gt = N.new("ShaderNodeMath"); gt.operation = 'LESS_THAN'; gt.inputs[1].default_value = 0.18; L.new(vo.outputs["Distance"], gt.inputs[0])
    mk = N.new("ShaderNodeMath"); mk.operation = 'MULTIPLY'; L.new(gt.outputs[0], mk.inputs[0]); L.new(sep.outputs[1], mk.inputs[1])
    sp = N.new("ShaderNodeMix"); sp.data_type = 'RGBA'; L.new(mk.outputs[0], sp.inputs["Factor"]); L.new(cr.outputs[0], sp.inputs[6])
    sp.inputs[7].default_value = lin("1E1A12")
    fin = sp.outputs[2]
    if src is not None:
        mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 0.35
        L.new(sp.outputs[2], mx.inputs[6]); L.new(src, mx.inputs[7]); fin = mx.outputs[2]
    L.new(fin, bc)
    b.inputs["Metallic"].default_value = 0.12; b.inputs["Roughness"].default_value = 0.38

def glue_subtle(cu):
    """the dental-glue seam: thin, smoothed and slightly translucent"""
    cu.bevel_depth = 0.0006
    sp = cu.splines[0]; P = [Vector(p.co[:3]) for p in sp.points]
    for _ in range(3):
        P = [P[0]] + [(P[i - 1] + P[i] * 2 + P[i + 1]) / 4 for i in range(1, len(P) - 1)] + [P[-1]]
    for p, q in zip(sp.points, P): p.co = (q.x, q.y, q.z, 1)
    m = cu.materials[0] if cu.materials else None
    if m:
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.93, 0.88, 0.72, 1); b.inputs["Transmission Weight"].default_value = 0.7
        b.inputs["Roughness"].default_value = 0.18; b.inputs["Coat Weight"].default_value = 0.3

def plumage_opaque(E):
    """the white feather cards are alpha-cut: through the cut-outs the dark inside of the head showed as black specks.
    The cards become opaque, their cut-out areas filled with the feather white (one closed white coat)."""
    n = 0
    for m in E.data.materials:
        if not m or "White_feather" not in m.name: continue
        nt = m.node_tree; b = [x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'][0]
        tex = [x for x in nt.nodes if x.type == 'TEX_IMAGE'][0]
        for l in list(b.inputs["Alpha"].links): nt.links.remove(l)
        b.inputs["Alpha"].default_value = 1.0
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
        nt.links.new(tex.outputs["Alpha"], mx.inputs["Factor"]); mx.inputs[6].default_value = (0.80, 0.81, 0.82, 1)
        nt.links.new(tex.outputs["Color"], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
        n += 1
    return n

def plumage_no_shadow(E):
    """the white feather cards cast no shadows on each other (stacked cards otherwise draw dark slit lines)"""
    n = 0
    for m in E.data.materials:
        if not m or "White_feather" not in m.name or "noshadow" in m.node_tree.nodes: continue
        nt = m.node_tree; out = [x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'][0]
        src = out.inputs["Surface"].links[0].from_socket
        lp = nt.nodes.new("ShaderNodeLightPath"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader"); mx.name = "noshadow"
        nt.links.new(lp.outputs["Is Shadow Ray"], mx.inputs[0]); nt.links.new(src, mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"]); n += 1
    return n

def s2_plumage_dim(E, k=0.62, f0=300, f1=424):
    """S2 low front-3/4 shot (f300-424): the white head plumage against the bright ceiling light read as a blown-out blob.
    A keyed multiply (CONSTANT, only inside f0-f1) dims the white feather / body base colour there; every other frame is untouched."""
    n = 0
    for m in E.data.materials:
        if not m or not any(t in m.name for t in ("White_feather", "Body")) or "s2_expo" in m.node_tree.nodes: continue
        nt = m.node_tree; b = [x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'][0]; bc = b.inputs["Base Color"]
        if not bc.links: continue
        src = bc.links[0].from_socket
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.name = "s2_expo"
        nt.links.new(src, mx.inputs[6]); mx.inputs[7].default_value = (k, k, k, 1); nt.links.new(mx.outputs[2], bc)
        fac = mx.inputs["Factor"]
        for f, v in ((1, 0.0), (f0 - 1, 0.0), (f0, 1.0), (f1, 1.0), (f1 + 1, 0.0)):
            fac.default_value = v; fac.keyframe_insert("default_value", frame=f)
        for l in nt.animation_data.action.layers:
            for s_ in l.strips:
                for cb in s_.channelbags:
                    for fc in cb.fcurves:
                        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
        n += 1
    return n

def whiten_under_plumage(E, reach=0.02):
    """the white feather cards use their texture's alpha: through the gaps between cards the body texture showed as dark
    crack lines on the white head. The body texture under the whole white head/neck is painted head-white."""
    import numpy as np, mathutils.kdtree as kdt
    me = E.data
    bi = [i for i, m in enumerate(me.materials) if "Body" in m.name][0]
    wi = [i for i, m in enumerate(me.materials) if "White_feather" in m.name]
    wv = list({v for p in me.polygons if p.material_index in wi for v in p.vertices})
    kd = kdt.KDTree(len(wv))
    for k, v in enumerate(wv): kd.insert(me.vertices[v].co, k)
    kd.balance()
    tex = [n for n in me.materials[bi].node_tree.nodes if n.type == 'TEX_IMAGE'][0]
    img = tex.image; W, H = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)
    mask = np.zeros((H, W), dtype=bool); uvl = me.uv_layers.active.data; nf = 0
    for p in me.polygons:
        if p.material_index != bi: continue
        if kd.find(p.center)[2] > reach: continue
        nf += 1; uv = [uvl[li].uv for li in p.loop_indices]
        for k in range(1, len(uv) - 1):
            tri = np.array([[uv[0].x * W, uv[0].y * H], [uv[k].x * W, uv[k].y * H], [uv[k + 1].x * W, uv[k + 1].y * H]])
            x0, y0 = np.floor(tri.min(0)).astype(int) - 1; x1, y1 = np.ceil(tri.max(0)).astype(int) + 1
            x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W - 1), min(y1, H - 1)
            if x1 < x0 or y1 < y0: continue
            yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1] + 0.5
            (ax, ay), (bx, by), (cx, cy) = tri
            d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(d) < 1e-9: continue
            l1 = ((by - cy) * (xx - cx) + (cx - bx) * (yy - cy)) / d; l2 = ((cy - ay) * (xx - cx) + (ax - cx) * (yy - cy)) / d
            mask[y0:y1 + 1, x0:x1 + 1] |= (l1 >= -0.02) & (l2 >= -0.02) & (1 - l1 - l2 >= -0.02)
    if not mask.any(): return 0
    # head white = the bright low-saturation pixels already in the mask region
    reg = px[mask][:, :3]; sat = reg.max(1) - reg.min(1); lum = reg.mean(1)
    sel = reg[(sat < 0.10) & (lum > np.percentile(lum, 60))]
    white = np.median(sel, 0) if len(sel) > 50 else np.array([0.78, 0.79, 0.80], dtype=np.float32)
    dist = np.zeros(mask.shape, dtype=np.float32); cur = mask.copy()
    for k_ in range(1, 5):
        er = cur.copy(); er[1:, :] &= cur[:-1, :]; er[:-1, :] &= cur[1:, :]; er[:, 1:] &= cur[:, :-1]; er[:, :-1] &= cur[:, 1:]
        dist[er] = k_; cur = er
    wgt = np.clip(dist / 4.0, 0, 1)[..., None]
    rng = np.random.default_rng(5); noise_ = (rng.random((H, W, 1)) - 0.5) * 0.05
    rgb = px[..., :3]
    px[..., :3] = np.where(mask[..., None], rgb * (1 - wgt) + (white[None, None, :] + noise_) * wgt, rgb)
    img.pixels.foreach_set(px.ravel()); img.update(); img.pack()
    return nf
EYE_SKIN_MAT = []

def face_plumage(E, BF):
    """the white feather cards around the eyes and the base of the beak are laid down onto the head surface (they read as
    loose paper cards in close-ups): within 7 cm of the face, each card vertex is pulled toward the nearest head-skin
    (Body) point, keeping 1.5 mm of lift, fading out to the original cards further back"""
    import mathutils.bvhtree as bvt
    me = E.data
    bi = [i for i, m in enumerate(me.materials) if "Body" in m.name][0]
    wi = [i for i, m in enumerate(me.materials) if "White_feather" in m.name]
    bodyf = [p for p in me.polygons if p.material_index == bi]
    vi = sorted({v for p in bodyf for v in p.vertices}); remap = {v: i for i, v in enumerate(vi)}
    t = bvt.BVHTree.FromPolygons([me.vertices[v].co.copy() for v in vi], [tuple(remap[v] for v in p.vertices) for p in bodyf])
    fv = {v for p in me.polygons if p.material_index in wi for v in p.vertices}
    face_c = HC + F_HEAD * -0.01 + Vector((0, 0, 0.012))
    R0, R1 = float(os.environ.get("PLUME_R0", "0.45")), float(os.environ.get("PLUME_R1", "0.60"))      # head + the whole white neck      # head, neck, upper breast
    # every card gets its own lift (1.5-4.5 mm): stacked cards never sit coplanar (no z-fighting / dark crack lines)
    import random as _r
    card = {}
    bmc = bmesh.new(); bmc.from_mesh(me); bmc.verts.ensure_lookup_table()
    seen = set()
    for v0 in fv:
        if v0 in seen: continue
        st = [v0]; seen.add(v0); comp = []
        while st:
            x = st.pop(); comp.append(x)
            for e in bmc.verts[x].link_edges:
                y = e.other_vert(bmc.verts[x]).index
                if y in fv and y not in seen: seen.add(y); st.append(y)
        _r.seed(len(card) * 7919 + comp[0]); lift = _r.uniform(0.0015, 0.0045)
        for x in comp: card[x] = lift
    bmc.free()
    moved = 0
    for v in fv:
        co = me.vertices[v].co
        d = (co - face_c).length
        if d > R1: continue
        w = 1.0 if d < R0 else 1.0 - (d - R0) / (R1 - R0)
        w = w * w * (3 - 2 * w) * 0.85
        loc, n, i, dist = t.find_nearest(co)
        if loc is None or dist > 0.07: continue
        tgt = loc + n * card.get(v, 0.002)
        me.vertices[v].co = co.lerp(tgt, w); moved += 1
    for p_ in me.polygons:
        if p_.material_index in wi: p_.use_smooth = True
    if me.has_custom_normals: me.free_normals_split() if hasattr(me, "free_normals_split") else None
    return moved

def smooth_beak(BEAK, BF):
    """close-ups: every beak piece gets Catmull-Clark (2 levels) with the fracture ring, the shell borders and the gape
    edge creased, so the stump and the prosthetic subdivide to the same seam (0 gap) and the beak still meets the face;
    the model's blurry beak texture is replaced by keratin"""
    ker = BEAK["mats"]["ker"]
    for k in ("full", "stump", "tip", "lower"):
        o = BEAK[k]; me = o.data
        bm = bmesh.new(); bm.from_mesh(me)
        cl = bm.edges.layers.float.get("crease_edge") or bm.edges.layers.float.new("crease_edge")
        n = 0
        for e in bm.edges:
            mats = {f.material_index for f in e.link_faces}
            if e.is_boundary or len(mats) > 1:
                e[cl] = 1.0; n += 1
        for f in bm.faces: f.smooth = True
        bm.to_mesh(me); bm.free()
        if k != "tip": me.materials[0] = ker
        ss = o.modifiers.new("smooth_keratin", 'SUBSURF'); ss.levels = 2; ss.render_levels = 2; ss.use_creases = True
        ss.boundary_smooth = 'PRESERVE_CORNERS'
        # subdivision before the armature
        o.modifiers.move(o.modifiers.find("smooth_keratin"), 0)
    return True

def build_beak(BF, E=None):
    global L_UP, L_LO, X_BREAK
    MT = beak_materials()
    up_i, lo_i = _region(E, BF)
    upper = _split(E, up_i, "Beak_upper_full"); lower = _split(E, lo_i, "Beak_lower")
    _delete_faces(E, up_i + lo_i)
    _profiles(upper, lower, BF)
    L_UP = PROF["L_UP"]; L_LO = PROF["L_LO"]; X_BREAK = 0.47 * L_UP
    # mouth: a pink floor on the lower mandible + a dark-pink palate under the upper (seen only when the jaw opens)
    def slab(name, z0, z1, x0, x1, wf, mat_):
        bm = bmesh.new(); n = 12; ring = []
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n; w = max(0.0008, wid_u(x) * wf)
            ring.append([bm.verts.new(BF.w(x, -w, z0)), bm.verts.new(BF.w(x, w, z0)), bm.verts.new(BF.w(x, w, z1)), bm.verts.new(BF.w(x, -w, z1))])
        for a, b in zip(ring, ring[1:]):
            for k in range(4):
                try: bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
                except ValueError: pass
        for r in (ring[0], ring[-1]):
            try: bm.faces.new(r)
            except ValueError: pass
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat_)
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
    floor = slab("Mouth_floor", -0.0045, -0.0012, -0.006, L_LO - 0.004, 0.62, MT["mouth"])
    palate = slab("Mouth_palate", 0.0012, 0.0050, -0.006, X_BREAK - 0.004, 0.60, MT["mouth"])
    # fracture: split the upper beak at X_BREAK, jag the shared boundary, poke both caps identically
    full = upper
    st_me = full.data.copy(); st_me.name = "Beak_stump"; stump = bpy.data.objects.new("Beak_stump", st_me); bpy.context.scene.collection.objects.link(stump)
    tp_me = full.data.copy(); tp_me.name = "Beak_tip_piece"; tip = bpy.data.objects.new("Beak_tip_piece", tp_me); bpy.context.scene.collection.objects.link(tip)
    for o in (stump, tip): o.matrix_world = E.matrix_world.copy()
    nrm = BF.f; co = BF.w(X_BREAK, 0, 0)
    cen_l = Vector((X_BREAK, 0.0, (top_u(X_BREAK) + bot_u(X_BREAK)) / 2))
    for o, keep_pos in ((stump, False), (tip, True)):
        bm = bmesh.new(); bm.from_mesh(o.data)
        r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-7, plane_co=co, plane_no=nrm)
        cut = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMVert)]
        cutset = set(cut)
        def side(f):
            c = sum((v.co for v in f.verts), Vector()) / len(f.verts); return (c - co).dot(nrm)
        dele = [f for f in bm.faces if (side(f) < 0) == keep_pos]
        bmesh.ops.delete(bm, geom=dele, context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        cut = [v for v in cut if v.is_valid]
        for v in cut:
            pl = BF.loc(v.co); v.co = v.co + nrm * jag_at(pl, cen_l)
        seam_pts = [BF.loc(v.co) for v in cut]
        # the upper beak is an open arch (open at the gape): close the fracture section with one n-gon through the cut verts
        ordered = sorted([v for v in cut if v.is_valid and v.link_edges], key=lambda v: math.atan2(BF.loc(v.co).z - cen_l.z, BF.loc(v.co).y - cen_l.y))
        caps = []
        try:
            fc = bm.faces.new(ordered); caps = [fc]
        except ValueError:
            pass
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if caps:
            tri = bmesh.ops.triangulate(bm, faces=caps, quad_method='BEAUTY', ngon_method='BEAUTY')
            capf = tri["faces"]
            sub = bmesh.ops.subdivide_edges(bm, edges=list({e for f in capf for e in f.edges if not e.is_boundary}), cuts=1)
            capf = [f for f in bm.faces if abs(BF.loc(f.calc_center_median()).x - X_BREAK) < 0.007 and all(abs(BF.loc(v.co).x - X_BREAK) < 0.009 for v in f.verts)]
            inner = {v for f in capf for v in f.verts if not v.is_boundary}
            for v in inner:
                q = BF.loc(v.co); v.co = v.co - nrm * (0.0022 + 0.0012 * math.sin(q.y * 900) * math.cos(q.z * 700))
            pk = {"faces": capf}
            for f in pk["faces"]: f.material_index = 1; f.smooth = False
        bm.to_mesh(o.data); bm.free()
        o.data.materials.append(MT["frac"])
        if o is stump and not SEAM:
            SEAM.extend(sorted(seam_pts, key=lambda q: math.atan2(q.z - cen_l.z, q.y - cen_l.y)))
    tip.data.materials[0] = MT["pla"]
    for o in (full, stump, lower):
        o.data.materials[0].node_tree  # model texture kept (keratin look of the model)
    return dict(full=full, stump=stump, tip=tip, lower=lower, floor=floor, palate=palate, mats=MT)
