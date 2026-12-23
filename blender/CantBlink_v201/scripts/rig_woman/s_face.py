"""Face stage (cast v2, model units, generalised from Leo's s3_face): bake-speck fix, neutral levelling, real eyes
(cut + eyeballs), lip slit + mouth interior, face shape keys incl. big composites, jaw weight field.
args: in.blend out.blend PREFIX face.json char.json"""
import bpy, bmesh, sys, json, math, time, heapq, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from collections import deque
a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT, P, FEAT, CFG = a[:5]
feat = json.load(open(FEAT)); cfg = json.load(open(CFG)); fc_ = cfg['face']
bpy.ops.wm.open_mainfile(filepath=SRC)
T = time.time()
def log(*x): print('[face %.0fs]' % (time.time() - T), *x, flush=True)
sc = bpy.context.scene
lo = bpy.data.objects[P + '_Body']; me = lo.data
HEADP = cfg['parts']['head']
def ss(e0, e1, x):
    t = np.clip((np.asarray(x, float) - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def getco():
    c = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', c); return c.reshape(-1, 3)
def setco(c): me.vertices.foreach_set('co', c.ravel()); me.update()
img = next(i for i in bpy.data.images if i.name.startswith(P + '_color'))
W_, H_ = img.size; px = np.empty(W_ * H_ * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(H_, W_, 4)
# ---------------- 0. bake specks: faces that are (near) black -> UV of nearest good face ----------------
bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv['CastUV']
def samples(f):
    uvs = [l[uvl].uv.copy() for l in f.loops]
    pts = uvs + [sum(uvs, Vector((0, 0))) / len(uvs)]
    return [px[min(max(int(p.y * H_), 0), H_ - 1), min(max(int(p.x * W_), 0), W_ - 1), :3].mean() for p in pts]
black = set(f for f in bm.faces if max(samples(f)) < fc_.get('speck_v', 0.02))
src_of = {}; q = deque()
for f in black:
    for e in f.edges:
        for g in e.link_faces:
            if g not in black and f not in src_of: src_of[f] = g; q.append(f)
while q:
    f = q.popleft()
    for e in f.edges:
        for g in e.link_faces:
            if g in black and g not in src_of: src_of[g] = src_of[f]; q.append(g)
for f, g in src_of.items():
    uvc = sum((l[uvl].uv for l in g.loops), Vector((0, 0))) / len(g.loops)
    for l in f.loops: l[uvl].uv = uvc
bm.to_mesh(me); bm.free(); me.update()
log('black speck faces fixed', len(src_of))
# ---------------- features ----------------
LIP = np.array(feat['lip']); LIP = LIP[np.argsort(LIP[:, 0])]
YC0, YC1 = fc_['mouth_corners']            # y of right / left mouth corner
Y0 = 0.5 * (YC0 + YC1); CORN = 0.5 * (YC1 - YC0)
K = CORN / 0.010                            # mouth size relative to Leo (all Leo mouth constants scale by K)
def lipz(y): return np.interp(y, LIP[:, 0], LIP[:, 1])
centre_z = float(lipz(Y0)); cz = {'R': float(lipz(YC0)), 'L': float(lipz(YC1))}
log('Y0 %.4f corner half-width %.4f K %.2f lip centre z %.4f corners R %.4f L %.4f' % (Y0, CORN, K, centre_z, cz['R'], cz['L']))
EYE = {}
for s in ('R', 'L'):
    e = feat['eye' + s]; y = np.array(e['y']); o = np.argsort(y); y = y[o]
    zt = np.array(e['ztop'])[o]; zb = np.array(e['zbot'])[o]
    _vs, _hs = fc_.get('eye_vscale', 1.0), fc_.get('eye_hscale', 1.0)
    _m = 0.5 * (zt + zb); zt = _m + (zt - _m) * _vs; zb = _m + (zb - _m) * _vs; _yc = 0.5 * (y[0] + y[-1]); y = _yc + (y - _yc) * _hs
    inner_first = abs(y[0] - Y0) < abs(y[-1] - Y0)
    EYE[s] = dict(y=y, zt=zt, zb=zb, y0=y[0], y1=y[-1], yc=0.5 * (y[0] + y[-1]), zc=float(np.median(0.5 * (zt + zb))),
                  w=y[-1] - y[0], h=float((zt - zb).max()), inner_first=inner_first)
    log('eye', s, 'y %.4f..%.4f width %.4f open %.4f centre z %.4f' % (y[0], y[-1], y[-1] - y[0], EYE[s]['h'], EYE[s]['zc']))
def eye_side(yv):
    return np.where(yv > Y0, 'L', 'R')
def almond(s, yv):
    """u (0 inner..1 outer, nan outside), top z, bottom z at y for eye s."""
    E = EYE[s]; yv = np.asarray(yv, float)
    u = (yv - E['y0']) / (E['y1'] - E['y0'])
    if not E['inner_first']: u = 1 - u
    inside = (yv >= E['y0']) & (yv <= E['y1'])
    zt = np.interp(yv, E['y'], E['zt']); zb = np.interp(yv, E['y'], E['zb'])
    return np.where(inside, u, np.nan), zt, zb
R_EYE = {s: max(0.0064, 0.53 * EYE[s]['w']) for s in EYE}
co = getco()
fl = np.empty(len(me.polygons), np.int32); me.attributes['part'].data.foreach_get('value', fl)
pv = np.empty(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', pv)
headv = np.zeros(len(co), bool); headv[pv[np.repeat(np.isin(fl, HEADP), [p.loop_total for p in me.polygons])]] = True
# face front x reference
fm = headv & (np.abs(co[:, 1] - Y0) < 0.004) & (np.abs(co[:, 2] - centre_z) < 0.004)
LIPX = float(co[fm, 0].max()); log('lip front x %.4f' % LIPX)
XF = LIPX - 0.030 * K                       # "front of face" threshold (Leo: lips ~0.045, front 0.015)
# ---------------- 1. neutral: level the mouth corners ----------------
co = getco(); front = ss(XF - 0.006, XF + 0.004, co[:, 0]) * headv
for s, yc in (('R', YC0), ('L', YC1)):
    drop = float(np.clip(centre_z - cz[s] + fc_.get('corner_extra', 0.0), -0.0018, 0.0018)) * fc_.get('level', 1.0)
    dd = np.hypot(co[:, 1] - yc, co[:, 2] - cz[s])
    co[:, 2] += drop * np.exp(-(dd / (0.0062 * K)) ** 2) * front
    LIP[:, 1] += drop * np.exp(-(np.hypot(LIP[:, 0] - yc, LIP[:, 1] - cz[s]) / (0.0062 * K)) ** 2)
    cz[s] += drop; log('corner', s, 'levelled by %.4f' % drop)
setco(co)
if 'rigid_box' in fc_:
    co = getco(); n0 = len(co)
    bvh0 = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    reg = np.zeros(n0, bool)
    for y0_, y1_, z0_, z1_ in fc_['rigid_box']:
        reg |= (co[:, 1] > y0_ - 0.001) & (co[:, 1] < y1_ + 0.001) & (co[:, 2] > z0_ - 0.001) & (co[:, 2] < z1_ + 0.001)
    reg &= headv
    r0 = np.zeros(n0)
    for i in np.nonzero(reg)[0]:
        h = bvh0.ray_cast(Vector(co[i]) - Vector((0.0004, 0, 0)), Vector((-1, 0, 0)), fc_.get('frame_depth', 0.012))
        if h[0] is not None: r0[i] = 1.0
    ed0 = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get('vertices', ed0); ed0 = ed0.reshape(-1, 2)
    for _ in range(2):  # close small gaps, then soften one ring
        nb = np.zeros(n0); np.add.at(nb, ed0[:, 0], r0[ed0[:, 1]]); np.add.at(nb, ed0[:, 1], r0[ed0[:, 0]])
        dg = np.bincount(ed0.ravel(), minlength=n0)
        r0 = np.where(reg & (nb / np.maximum(dg, 1) > 0.5), 1.0, r0)
    nb = np.zeros(n0); np.add.at(nb, ed0[:, 0], r0[ed0[:, 1]]); np.add.at(nb, ed0[:, 1], r0[ed0[:, 0]])
    r0 = np.maximum(r0, 0.7 * nb / np.maximum(np.bincount(ed0.ravel(), minlength=n0), 1))
    a0 = me.attributes.new('rigid0', 'FLOAT', 'POINT'); a0.data.foreach_set('value', r0.astype(np.float32))
    log('frame verts (rigid)', int((r0 > 0.99).sum()))
# ---------------- 2. eye openings ----------------
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
EYEFRONT = {}
for s in ('R', 'L'):
    E = EYE[s]; m = headv & (co[:, 1] > E['y0']) & (co[:, 1] < E['y1']) & (np.abs(co[:, 2] - E['zc']) < 0.006)
    EYEFRONT[s] = float(co[m, 0].max())
cut = []
for v in bm.verts:
    x, y, z = v.co
    if not headv[v.index]: continue
    s = 'L' if y > Y0 else 'R'
    if x < EYEFRONT[s] - 0.010: continue
    u, zt, zb = almond(s, np.array([y]))
    if np.isnan(u[0]): continue
    if zb[0] < z < zt[0]: cut.append(v)
log('eye verts cut', len(cut))
bmesh.ops.delete(bm, geom=cut, context='VERTS')
bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table()
RIMCO = {}
eyes = {}
for s in ('R', 'L'):
    E = EYE[s]; ey, ez = E['yc'], E['zc']; RE = R_EYE[s]
    rim_e = [e for e in bm.edges if e.is_boundary and all(abs(w.co.y - ey) < 0.6 * E['w'] + 0.002 and abs(w.co.z - ez) < 0.008 and w.co.x > EYEFRONT[s] - 0.012 for w in e.verts)]
    rim_v = list({w for e in rim_e for w in e.verts})
    xs = []
    for w in rim_v:
        dyz = math.hypot(w.co.y - ey, w.co.z - ez); rr = RE + 0.0003
        if dyz < rr: xs.append(w.co.x - math.sqrt(rr * rr - dyz * dyz))
    xc = float(np.median(xs)) if xs else EYEFRONT[s] - RE
    if fc_.get('eye_behind_skin', False):
        # keep the eyeball behind the surrounding skin (otherwise it pokes through at the receding outer corner)
        rimset = set(rim_v); x2 = []
        for w in bm.verts:
            if w in rimset or not w.link_faces: continue
            dyz = math.hypot(w.co.y - ey, w.co.z - ez)
            if dyz < 0.97 * RE and w.co.x > EYEFRONT[s] - 0.006 and abs(w.co.y - ey) < 0.75 * E['w']:
                x2.append(w.co.x - math.sqrt(RE * RE - dyz * dyz) - 0.0002)
        if x2:
            xb = float(np.min(x2)); log('eye', s, 'behind-skin centre x %.4f (rim median %.4f)' % (xb, xc)); xc = max(min(xc, xb), xc - 0.0025)
    c = Vector((xc, ey, ez)); eyes[s] = c
    log('eye', s, 'rim verts', len(rim_v), 'centre', tuple(round(t, 4) for t in c), 'R', round(RE, 4))
    RIMCO[s] = np.array([w.co[:] for w in rim_v])
    ext = bmesh.ops.extrude_edge_only(bm, edges=rim_e)
    for w in [g for g in ext['geom'] if isinstance(g, bmesh.types.BMVert)]:
        d = (w.co - c); w.co = c + d.normalized() * (RE - 0.0005)
bm.to_mesh(me); bm.free(); me.update()
if fc_.get('lids_from_rim', False):
    # the real hole is up to one edge bigger than the almond: rebuild the lid curves from the actual rim so blinks close fully
    for s in ('R', 'L'):
        rc = RIMCO[s]; E = EYE[s]; y0r, y1r = rc[:, 1].min(), rc[:, 1].max()
        ys = np.linspace(y0r, y1r, 26); zt_ = []; zb_ = []; mid_ = np.interp(ys, E['y'], 0.5 * (E['zt'] + E['zb']))
        for k_, yv in enumerate(ys):
            m_ = np.abs(rc[:, 1] - yv) < 0.6 * (ys[1] - ys[0]) + 0.0003
            up_ = rc[m_ & (rc[:, 2] >= mid_[k_]), 2]; dn_ = rc[m_ & (rc[:, 2] < mid_[k_]), 2]
            zt_.append(up_.max() if len(up_) else mid_[k_]); zb_.append(dn_.min() if len(dn_) else mid_[k_])
        zt_ = np.array(zt_); zb_ = np.array(zb_); zt_[0] = zb_[0] = mid_[0]; zt_[-1] = zb_[-1] = mid_[-1]
        E.update(y=ys, zt=np.maximum(zt_, mid_), zb=np.minimum(zb_, mid_), y0=ys[0], y1=ys[-1])
        log('eye', s, 'lids from rim: y %.4f..%.4f open %.4f' % (ys[0], ys[-1], float((E['zt'] - E['zb']).max())))
# ---------------- 2b. painted eye-white left on the skin around the openings -> nearest skin texel ----------------
if fc_.get('repaint_whites', False):
    bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv['CastUV']
    def fcol(f):
        uvs = [l[uvl].uv for l in f.loops]; c_ = sum(uvs, Vector((0, 0))) / len(uvs)
        return px[min(max(int(c_.y * H_), 0), H_ - 1), min(max(int(c_.x * W_), 0), W_ - 1), :3]
    white = set()
    for f in bm.faces:
        cc = f.calc_center_median(); s_ = 'L' if cc.y > Y0 else 'R'; E = EYE[s_]
        if not (E['y0'] - 0.004 < cc.y < E['y1'] + 0.004 and abs(cc.z - E['zc']) < 0.0065 and cc.x > EYEFRONT[s_] - 0.012): continue
        pass
        c_ = fcol(f); mx_, mn_ = c_.max(), c_.min(); sat = (mx_ - mn_) / max(mx_, 1e-6)
        if mx_ > fc_.get('white_v', 0.62) and sat < fc_.get('white_s', 0.2): white.add(f)
    src_of = {}; q = deque()
    for f in white:
        for e in f.edges:
            for g in e.link_faces:
                if g not in white and f not in src_of: src_of[f] = g; q.append(f)
    while q:
        f = q.popleft()
        for e in f.edges:
            for g in e.link_faces:
                if g in white and g not in src_of: src_of[g] = src_of[f]; q.append(g)
    for f, g in src_of.items():
        uvc = sum((l[uvl].uv for l in g.loops), Vector((0, 0))) / len(g.loops)
        for l in f.loops: l[uvl].uv = uvc
    bm.to_mesh(me); bm.free(); me.update(); log('eye-white skin faces repainted', len(src_of))
# ---------------- 3. eyeballs ----------------
def eye_material(iris):
    m = bpy.data.materials.new(P + '_Eye'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    g2 = nt.nodes.new('ShaderNodeVectorMath'); g2.operation = 'MULTIPLY_ADD'
    g2.inputs[1].default_value = (2, 2, 2); g2.inputs[2].default_value = (-1, -1, -1)
    nt.links.new(tc.outputs['Generated'], g2.inputs[0]); nt.links.new(g2.outputs[0], sep.inputs[0])
    cmb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(sep.outputs['Y'], cmb.inputs['Y']); nt.links.new(sep.outputs['Z'], cmb.inputs['Z'])
    vm = nt.nodes.new('ShaderNodeVectorMath'); vm.operation = 'LENGTH'; nt.links.new(cmb.outputs[0], vm.inputs[0])
    front = nt.nodes.new('ShaderNodeMath'); front.operation = 'GREATER_THAN'; front.inputs[1].default_value = 0.0
    nt.links.new(sep.outputs['X'], front.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); cr = ramp.color_ramp; cr.interpolation = 'B_SPLINE'
    i0, i1 = iris
    stops = [(0.0, (0.003, 0.003, 0.003)), (0.19, (0.005, 0.004, 0.004)), (0.23, i0), (0.36, i1), (0.52, i0), (0.58, (0.03, 0.03, 0.03)),
             (0.63, (0.66, 0.62, 0.58)), (0.86, (0.62, 0.57, 0.53)), (1.0, (0.52, 0.40, 0.37))]
    cr.elements[0].position, cr.elements[0].color = stops[0][0], (*stops[0][1], 1)
    cr.elements[1].position, cr.elements[1].color = stops[1][0], (*stops[1][1], 1)
    for pos, col in stops[2:]:
        e = cr.elements.new(pos); e.color = (*col, 1)
    nt.links.new(vm.outputs['Value'], ramp.inputs['Fac'])
    back = nt.nodes.new('ShaderNodeMix'); back.data_type = 'RGBA'; back.inputs[6].default_value = (0.55, 0.42, 0.40, 1)
    nt.links.new(front.outputs[0], back.inputs['Factor']); nt.links.new(ramp.outputs['Color'], back.inputs[7])
    nt.links.new(back.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.35
    p.inputs['Coat Weight'].default_value = 1.0; p.inputs['Coat Roughness'].default_value = 0.02; p.inputs['Coat IOR'].default_value = 1.38
    nt.links.new(p.outputs[0], o.inputs[0])
    return m
emat = eye_material([tuple(c) for c in fc_['iris']])
for s in ('L', 'R'):
    c = eyes[s]; RE = R_EYE[s]
    mesh = bpy.data.meshes.new(P + '_Eye_' + s); bme = bmesh.new()
    bmesh.ops.create_uvsphere(bme, u_segments=48, v_segments=32, radius=RE)
    bmesh.ops.rotate(bme, verts=bme.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, 'Y'))
    bmesh.ops.translate(bme, verts=bme.verts, vec=c)
    for f in bme.faces: f.smooth = True
    bme.to_mesh(mesh); bme.free()
    ob = bpy.data.objects.new(P + '_Eye_' + s, mesh); sc.collection.objects.link(ob); mesh.materials.append(emat)
    # generated coords need the eyeball centred: use a texture-space override
    mesh.use_auto_texspace = False; mesh.texspace_location = c; mesh.texspace_size = (RE, RE, RE)
log('eyeballs built')
# ---------------- 4. mouth slit ----------------
co = getco()
keepm = (LIP[:, 0] > YC0 - 0.0005) & (LIP[:, 0] < YC1 + 0.0005)
LY, LZ = LIP[keepm, 0], LIP[keepm, 1]
def lz(y): return float(np.interp(y, LY, LZ))
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table()
cand = [v for v in bm.verts if v.co.x > LIPX - 0.015 * K and YC0 - 0.002 < v.co.y < YC1 + 0.002 and abs(v.co.z - lz(v.co.y)) < 0.003]
def nearest(y, z): return min(cand, key=lambda v: (v.co.y - y) ** 2 + (v.co.z - z) ** 2 - 0.3 * max(0, v.co.x - LIPX + 0.01) ** 2)
vA = nearest(YC0, lz(YC0)); vB = nearest(YC1, lz(YC1))
cs = set(cand); dist = {vA: 0.0}; prev = {}; pq = [(0.0, id(vA), vA)]; done = set()
while pq:
    d, _, v = heapq.heappop(pq)
    if v in done: continue
    done.add(v)
    if v is vB: break
    for e in v.link_edges:
        w = e.other_vert(v)
        if w not in cs or w in done: continue
        dev = abs(w.co.z - lz(w.co.y)) + abs(v.co.z - lz(v.co.y))
        nd = d + e.calc_length() * (1 + 40 * dev / 0.001)
        if nd < dist.get(w, 1e9): dist[w] = nd; prev[w] = (v, e); heapq.heappush(pq, (nd, id(w), w))
path_e = []; v = vB
while v is not vA:
    pv_, e = prev[v]; path_e.append(e); v = pv_
log('lip path edges', len(path_e))
bmesh.ops.split_edges(bm, edges=path_e)
bm.edges.ensure_lookup_table()
LAB = {}
slit = [e for e in bm.edges if e.is_boundary and YC0 - 0.003 < e.verts[0].co.y < YC1 + 0.003 and abs(e.verts[0].co.z - lz(e.verts[0].co.y)) < 0.004 and e.verts[0].co.x > LIPX - 0.02 * K]
sv = {w for e in slit for w in e.verts}
log('slit boundary edges', len(slit))
for v in sv:
    nb = [e.other_vert(v) for e in v.link_edges if not e.is_boundary]
    if not nb: LAB[v] = 3; continue
    mz = sum(w.co.z for w in nb) / len(nb); LAB[v] = 1 if mz < v.co.z else 2
for v in (vA, vB):
    for w in sv:
        if (w.co - v.co).length < 1e-7: LAB[w] = 3
ext = bmesh.ops.extrude_edge_only(bm, edges=slit)
newv = [g for g in ext['geom'] if isinstance(g, bmesh.types.BMVert)]
for w in newv:
    src = [e.other_vert(w) for e in w.link_edges if e.other_vert(w) in sv]
    LAB[w] = LAB.get(src[0], 0) if src else 0
for w in newv:
    adw = abs(w.co.y - Y0); dep = (0.0007 + 0.0017 * float(ss(CORN + 0.0005, CORN - 0.0045 * K, adw))) * K
    w.co.x -= dep; w.co.z += (lz(w.co.y) - w.co.z) * 0.3
bm.verts.index_update()
labarr = np.zeros(len(bm.verts), np.int8)
for v, l in LAB.items(): labarr[v.index] = l
log('lip labels lower/upper/corner', int((labarr == 1).sum()), int((labarr == 2).sum()), int((labarr == 3).sum()))
bm.to_mesh(me); bm.free(); me.update()
# ---------------- 5. mouth interior ----------------
co = getco()
headv = np.zeros(len(co), bool)
fl = np.empty(len(me.polygons), np.int32); me.attributes['part'].data.foreach_get('value', fl)
pv = np.empty(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', pv)
headv[pv[np.repeat(np.isin(fl, HEADP), [p.loop_total for p in me.polygons])]] = True
bvh_body = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
def inside(p):
    p = Vector(p); cnt = 0
    for dvec in (Vector((0, 1, 0)), Vector((0, -1, 0)), Vector((0, 0, -1))):
        hits = 0; o = p.copy()
        for _ in range(12):
            h = bvh_body.ray_cast(o, dvec)
            if h[0] is None: break
            hits += 1; o = h[0] + dvec * 1e-6
        cnt += hits % 2
    return cnt >= 2
def make_obj(name, bme, color, rough=0.5):
    mesh = bpy.data.meshes.new(name); bme.to_mesh(mesh); bme.free()
    ob = bpy.data.objects.new(name, mesh); sc.collection.objects.link(ob)
    mat = bpy.data.materials.new(name + '_mat'); mat.use_nodes = True
    pp = mat.node_tree.nodes['Principled BSDF']; pp.inputs['Base Color'].default_value = (*color, 1); pp.inputs['Roughness'].default_value = rough
    mesh.materials.append(mat)
    for f in mesh.polygons: f.use_smooth = True
    return ob
def fit(build, name):
    for it in range(30):
        bme = build(it)
        out_n = sum(1 for v in bme.verts if not inside(v.co))
        if out_n == 0: break
        bme.free()
    log('fit', name, 'iter', it, 'outside verts', out_n); return bme
lipx = LIPX
def bag_b(it):
    f = 0.96 ** it; bme = bmesh.new(); bmesh.ops.create_uvsphere(bme, u_segments=32, v_segments=16, radius=1.0)
    bmesh.ops.scale(bme, vec=(0.0110 * f * K, 0.0092 * f * K, 0.0085 * f * K), verts=bme.verts)
    bmesh.ops.translate(bme, vec=(lipx - (0.0175 + 0.0004 * it) * K, Y0, centre_z - 0.0020 * K), verts=bme.verts); return bme
bag = make_obj(P + '_MouthBag', fit(bag_b, 'bag'), (0.09, 0.015, 0.015), 0.6)
def teeth_b(zoff):
    def b(it):
        f = 0.96 ** it; bme = bmesh.new(); rows = []
        for i in range(17):
            t = -1 + 2 * i / 16; ang = t * math.radians(52); rr = 0.0080 * f * K
            x = lipx - (0.0055 + 0.0003 * it) * K - rr * (1 - math.cos(ang)); y = Y0 + rr * math.sin(ang)
            rows.append([bme.verts.new((x, y, centre_z + (zoff + dz) * K)) for dz in (-0.0019, 0.0019)])
        for i in range(16): bme.faces.new((rows[i][0], rows[i + 1][0], rows[i + 1][1], rows[i][1]))
        bmesh.ops.solidify(bme, geom=bme.faces[:], thickness=0.0011 * K); return bme
    return b
def flat_teeth(ob):
    for p in ob.data.polygons: p.use_smooth = False
    pr_ = ob.data.materials[0].node_tree.nodes['Principled BSDF']; pr_.inputs['Base Color'].default_value = (0.86, 0.83, 0.76, 1); pr_.inputs['Roughness'].default_value = 0.35
    return ob
tU = make_obj(P + '_TeethUpper', fit(teeth_b(0.0011), 'teethU'), (0.80, 0.77, 0.70), 0.25)
tL = make_obj(P + '_TeethLower', fit(teeth_b(-0.0020), 'teethL'), (0.80, 0.77, 0.70), 0.25)
flat_teeth(tU); flat_teeth(tL)
def tongue_b(it):
    f = 0.96 ** it; bme = bmesh.new(); bmesh.ops.create_uvsphere(bme, u_segments=24, v_segments=12, radius=1.0)
    bmesh.ops.scale(bme, vec=(0.0080 * f * K, 0.0068 * f * K, 0.0026 * f * K), verts=bme.verts)
    bmesh.ops.translate(bme, vec=(lipx - (0.0150 + 0.0003 * it) * K, Y0, centre_z - 0.0050 * K), verts=bme.verts); return bme
tongue = make_obj(P + '_Tongue', fit(tongue_b, 'tongue'), (0.45, 0.13, 0.13), 0.4)
# ---------------- 6. shape keys ----------------
co = getco(); n = len(co)
dy = co[:, 1] - Y0; ady = np.abs(dy)
front = ss(XF - 0.006, XF + 0.004, co[:, 0]) * headv
lzv = np.interp(co[:, 1], LY, LZ)
def rot_about(pts, piv, axis, ang):
    k = np.array(axis, float); k /= np.linalg.norm(k); d = pts - np.array(piv)
    ang = np.asarray(ang, float)[:, None] if np.ndim(ang) else ang
    c_, s_ = np.cos(ang), np.sin(ang)
    return np.array(piv) + d * c_ + np.cross(k, d) * s_ + np.outer(d @ k, k) * (1 - c_)
lo.shape_key_add(name='Basis', from_mix=False)
def add_key(name, newco, smax=1.6):
    k = lo.shape_key_add(name=name, from_mix=False); k.data.foreach_set('co', newco.ravel()); k.slider_min = 0; k.slider_max = smax; return k
# glasses / frame region excluded from all face keys (rigid)
rigid = np.zeros(n)
if 'rigid0' in me.attributes:
    me.attributes['rigid0'].data.foreach_get('value', rigid_f := np.zeros(n, np.float32)); rigid = rigid_f.astype(float)
ra = me.attributes.new('rigid_w', 'FLOAT', 'POINT'); ra.data.foreach_set('value', rigid.astype(np.float32))
FREE = (1 - rigid)
# jaw weight field (lower face below the lip line)
ed = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
strip = (ady < CORN + 0.001 * K) & (np.abs(co[:, 2] - lzv) < 0.006) & (co[:, 0] > lipx - 0.03 * K) & headv
sl_ids = np.nonzero((labarr == 1) | (labarr == 2) | (labarr == 3))[0]
o_ = np.argsort(co[sl_ids, 1]); py_, pz_ = co[sl_ids[o_], 1], co[sl_ids[o_], 2]
pathz = np.interp(co[:, 1], py_, pz_)
vis_ = co[:, 2] < pathz - 1e-6
lzv = np.where(np.abs(co[:, 1] - Y0) < CORN, pathz, lzv)
below = np.where(strip, vis_, co[:, 2] < lzv - 0.0002)
below = (below & (labarr != 2) & (labarr != 3)) | (labarr == 1)
log('lower-lip region by topology', int((vis_).sum()), 'strip', int(strip.sum()))
JW, JZ0, JZ1 = fc_.get('jaw_halfwidth', 0.030 * K), centre_z - fc_.get('chin_depth', 0.045), centre_z - fc_.get('chin_depth', 0.045) + 0.014
wj = below * ss(JW + 0.004, JW - 0.004, ady) * ss(JZ0, JZ1, co[:, 2]) * ss(lipx - 0.064 * K, lipx - 0.052 * K, co[:, 0]) * headv
wj = np.where(below & (ady < JW - 0.004) & (co[:, 2] > JZ1), np.maximum(wj, ss(lzv - 0.0002, lzv - 0.003, co[:, 2]) * ss(JW - 0.004, JW - 0.010, ady)), wj)
ed = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
for _ in range(4):
    s_ = np.zeros(n); c_ = np.zeros(n); np.add.at(s_, ed[:, 0], wj[ed[:, 1]]); np.add.at(s_, ed[:, 1], wj[ed[:, 0]]); np.add.at(c_, ed[:, 0], 1); np.add.at(c_, ed[:, 1], 1)
    wj = np.where(below, 0.5 * wj + 0.5 * s_ / np.maximum(c_, 1), wj)
near = ss(0.0075 * K, 0.0, lzv - co[:, 2]) * below
taper = np.maximum(ss(CORN + 0.0008, CORN - 0.0065 * K, ady), 0.18)
wj = wj * (1 - near * (1 - taper)); wj = np.where(labarr == 3, 0.12, wj); wj = np.where(labarr == 2, 0.0, wj)
wj *= headv
ja = me.attributes.new('jaw_w', 'FLOAT', 'POINT'); ja.data.foreach_set('value', wj.astype(np.float32))
pvl = np.empty(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', pvl)
lpp = np.repeat(np.arange(len(me.polygons)), [p.loop_total for p in me.polygons])
fmax = np.zeros(len(me.polygons)); fmin = np.ones(len(me.polygons)); np.maximum.at(fmax, lpp, wj[pvl]); np.minimum.at(fmin, lpp, wj[pvl])
fmz = np.zeros(len(me.polygons)); np.maximum.at(fmz, lpp, (mouthzone_ := np.exp(-((co[:, 2] - lzv) / 0.0012) ** 2) * (ady < CORN + 0.002))[pvl])
bridge = ((fmax - fmin) > 0.3) & (fmz > 0.5)
fa_ = me.attributes.new('mouth_dark', 'INT', 'FACE'); fa_.data.foreach_set('value', bridge.astype(np.int32))
log('mouth bridge faces (dark)', int(bridge.sum()))
def corners(dz, dyo, dx=0.0, rad=0.0065):
    out = np.zeros_like(co)
    for s, yc in ((-1, YC0), (1, YC1)):
        czs = cz['R'] if s < 0 else cz['L']
        dd = np.hypot(co[:, 1] - yc, co[:, 2] - czs)
        g = np.exp(-(dd / (rad * K)) ** 2) * front
        out[:, 2] += dz * K * g; out[:, 1] += s * dyo * K * g; out[:, 0] += dx * K * g
    return out
mouthzone = np.exp(-((co[:, 2] - centre_z) / (0.006 * K)) ** 2) * ss(CORN + 0.010 * K, CORN + 0.002 * K, ady) * front
side_of = np.where(co[:, 1] > Y0, 1, -1)
def lid_keys(sides, f_up, f_lo):
    out = co.copy(); _tp = cfg['face'].get('lid_taper', 0.12) if f_up >= 0 else cfg['face'].get('lid_taper_open', cfg['face'].get('lid_taper', 0.12))
    for s in sides:
        c = np.array(eyes[s]); sg = 1 if s == 'L' else -1; RE = R_EYE[s]; E = EYE[s]
        uu, zt, zb = almond(s, co[:, 1])
        uu2 = np.nan_to_num(uu, nan=-1)
        inside_ = (co[:, 1] > E['y0'] - 0.0025) & (co[:, 1] < E['y1'] + 0.0025) & (side_of == sg) & (co[:, 0] > c[0] - 0.004) & headv
        xt = np.sqrt(np.maximum((RE + 0.0004) ** 2 - (co[:, 1] - c[1]) ** 2 - (zt - c[2]) ** 2, 0))
        xb = np.sqrt(np.maximum((RE + 0.0004) ** 2 - (co[:, 1] - c[1]) ** 2 - (zb - c[2]) ** 2, 0))
        th = np.arctan2(zt - c[2], xt) - np.arctan2(zb - c[2], xb)
        ucl = np.clip(np.where(uu2 < 0, np.where(co[:, 1] < E['y0'], 0 if E['inner_first'] else 1, 1 if E['inner_first'] else 0), uu2), 0, 1)
        th = np.clip(th, 0, math.radians(80)) * ss(0, _tp, ucl) * ss(1, 1 - _tp, ucl) * cfg["face"].get("lid_close", 1.04) + 0.02 * inside_
        mid = 0.5 * (zt + zb)
        up = inside_ & (co[:, 2] >= mid); lo_ = inside_ & (co[:, 2] < mid)
        w_up = up * ss(zt + 0.0052, zt + 0.0012, co[:, 2]); w_lo = lo_ * ss(zb - 0.0035, zb - 0.0008, co[:, 2])
        ang = np.where(up, f_up * th * w_up, -f_lo * th * w_lo) * FREE
        sel = np.nonzero(inside_ & (np.abs(ang) > 1e-6))[0]
        out[sel] = rot_about(co[sel], c, (0, 1, 0), ang[sel])
    return out
add_key('blink_L', lid_keys(['L'], 0.80, 0.22), 1.0)
add_key('blink_R', lid_keys(['R'], 0.80, 0.22), 1.0)
add_key('eyes_wide', lid_keys(['L', 'R'], -0.24, -0.10))
# brows: band around each brow line
BZ = feat['brow_z']
bzv = np.where(side_of > 0, BZ['L'], BZ['R'])
ezt = np.where(side_of > 0, EYE['L']['zc'] + 0.5 * EYE['L']['h'], EYE['R']['zc'] + 0.5 * EYE['R']['h'])
bb = ss(ezt + 0.0008, ezt + 0.0030, co[:, 2]) * ss(bzv + 0.012, bzv + 0.005, co[:, 2]) * front * ss(EYE['L']['y1'] - Y0 + 0.010, EYE['L']['y1'] - Y0 + 0.004, ady) * FREE
if rigid.max() > 0:
    nr = rigid.copy()
    for _ in range(14):
        a_ = np.zeros(n); np.maximum.at(a_, ed[:, 0], nr[ed[:, 1]]); np.maximum.at(a_, ed[:, 1], nr[ed[:, 0]]); nr = np.maximum(nr, 0.9 * a_)
    bb = bb * (1 - np.clip(nr, 0, 1))
EIN = min(abs(EYE['L']['y0'] - Y0), abs(EYE['R']['y1'] - Y0))   # inner corner distance
EWID = 0.5 * (EYE['L']['w'] + EYE['R']['w'])
mid_ok = ss(0.0015, 0.0065, ady)
inner = np.exp(-((ady - (EIN - 0.003)) / 0.0060) ** 2); outer = np.exp(-((ady - (EIN + 0.9 * EWID)) / 0.0070) ** 2)
BS = fc_.get('brow_scale', 1.0)
k = co.copy(); k[:, 2] += 0.0022 * BS * bb; add_key('brows_up', k)
k = co.copy(); k[:, 2] -= 0.0016 * BS * bb; k[:, 0] += 0.0003 * bb; add_key('brows_down', k)
k = co.copy(); k[:, 2] += bb * BS * (-0.0024 * inner + 0.0005 * outer); k[:, 1] -= np.sign(dy) * 0.0010 * bb * inner * mid_ok; k[:, 0] += 0.0005 * bb * inner; add_key('brows_angry', k)
k = co.copy(); k[:, 2] += bb * BS * (0.0024 * inner - 0.0005 * outer); k[:, 1] -= np.sign(dy) * 0.0005 * bb * inner * mid_ok; add_key('brows_sad', k)
# mouth
EZ = 0.5 * (EYE['L']['zc'] + EYE['R']['zc'])
cheek_z = centre_z + 0.40 * (EZ - centre_z)
cheek = np.exp(-((ady - (CORN + 0.007 * K)) / (0.008 * K)) ** 2) * np.exp(-((co[:, 2] - cheek_z) / 0.008) ** 2) * front * FREE
def arc(az, ay, ax, p=2.0, zw=0.0085, flat=1.0):
    """Smooth mouth-line sculpt: same displacement for both lips (the slit stays sealed), |u|^p profile out to the corners, fading into the cheeks."""
    u = (co[:, 1] - Y0) / CORN; au = np.abs(u)
    prof = np.where(au <= 1, au ** p, 1.0) * ss(1.9, 1.0, au)
    zf = np.exp(-((co[:, 2] - lzv) / (zw * K)) ** 2) * front * (1 - rigid)
    out = np.zeros_like(co); w_ = prof * zf * K
    out[:, 2] = az * w_; out[:, 1] = ay * np.sign(u) * w_; out[:, 0] = ax * w_
    if flat > 0:  # straighten the (wavy) source lip line to a straight corner-to-corner line first
        tl = np.clip((co[:, 1] - YC0) / (YC1 - YC0), 0, 1); zlin = cz['R'] + (cz['L'] - cz['R']) * tl
        inside_ = ss(1.15, 0.9, au)
        out[:, 2] += flat * (zlin - lzv) * zf * inside_
    return out
k = co + arc(0.0026, 0.0014, -0.0005, 1.6); k[:, 2] += 0.0012 * cheek; add_key('smile', k)
for s, sg in (('L', 1), ('R', -1)):
    msk = ss(-0.003 * sg, 0.003 * sg, dy) if sg > 0 else ss(0.003, -0.003, dy)
    k = co + arc(0.0028, 0.0013, -0.0005, 1.6) * msk[:, None]; k[:, 2] += 0.0013 * cheek * msk; add_key('smile_' + s, k)
k = co + arc(-0.0024, 0.0004, 0.0, 1.4); add_key('frown', k)
upper_lip = (~below) & (mouthzone > 0.05) & (co[:, 2] > lzv - 0.0002)
ulip = mouthzone * ss(lzv + 0.006 * K, lzv, co[:, 2]) * upper_lip
llip = mouthzone * ss(lzv - 0.006 * K, lzv, co[:, 2]) * below
pressw = mouthzone * np.exp(-((co[:, 2] - centre_z) / (0.003 * K)) ** 2) * ss(CORN - 0.0005, CORN - 0.0050 * K, ady)
k = co + corners(0.0, 0.0007); k[:, 2] += 0.0005 * ulip * K; add_key('vis_A', k)
k = co + corners(0.0007, 0.0020, -0.0003); k[:, 2] += 0.0004 * ulip * K; add_key('vis_E', k)
k = co + corners(0.0, -0.0032, 0.0011); k[:, 0] += 0.0013 * mouthzone * K; add_key('vis_O', k)
k = co.copy(); k[:, 0] -= 0.0008 * pressw * K; k[:, 2] += np.where(below, 0.0005, -0.0003) * pressw * K; add_key('vis_M', k)
# composites (big at 1.0)
cheek2 = np.exp(-((ady - (CORN + 0.006 * K)) / (0.010 * K)) ** 2) * np.exp(-((co[:, 2] - (cheek_z + 0.003)) / 0.010) ** 2) * front * FREE
nose_ala = ss(0.0035, 0.0065, ady) * ss(0.0135, 0.0105, ady) * np.exp(-((co[:, 2] - (centre_z + 0.35 * (EZ - centre_z))) / 0.004) ** 2) * ss(lipx - 0.015, lipx - 0.005, co[:, 0]) * FREE
chin = below * np.exp(-((co[:, 2] - (centre_z - 0.020)) / 0.010) ** 2) * ss(0.018 * K, 0.008 * K, ady) * front
def lid_delta(fu, fl_): return lid_keys(['L', 'R'], fu, fl_) - co
S_ = fc_.get('expr_scale', 1.15)
def big(name, d): add_key(name, co + d * S_)
d = arc(0.0048, fc_.get('smile_side', 0.0030), -0.0010, 1.8) + lid_delta(0.18, 0.40)
d[:, 2] += 0.0030 * cheek2; d[:, 0] += 0.0010 * cheek2; d[:, 2] += 0.0012 * bb
big('happy', d)
d = arc(-0.0042, 0.0008, 0.0002, 1.3) + lid_delta(0.38, 0.0)
d[:, 2] += bb * (0.0040 * inner - 0.0008 * outer); d[:, 1] -= np.sign(dy) * 0.0007 * bb * inner * mid_ok
d[:, 2] -= 0.0004 * cheek2
big('sad', d)
d = arc(-0.0016, -0.0004, 0.0, 1.4) + lid_delta(0.22, 0.30)
d[:, 2] += bb * (-0.0060 * inner - 0.0012 + 0.0004 * outer); d[:, 1] -= np.sign(dy) * 0.0017 * bb * inner * mid_ok; d[:, 0] += 0.0012 * bb * inner
d[:, 0] -= 0.0016 * pressw * K; d[:, 2] += np.where(below, 0.0006, -0.0004) * pressw * K
d[:, 1] += np.sign(dy) * 0.0020 * nose_ala; d[:, 2] += 0.0008 * nose_ala
big('angry', d)
# surprised: brows way up, lids wide, mouth drops open (jaw via driver) into a soft O
d = lid_delta(-0.30, -0.14); d[:, 2] += 0.0034 * bb * (0.8 + 0.4 * inner)
d += arc(-0.0004, -0.0012, 0.0004, 1.5); d[:, 0] += 0.0006 * mouthzone * K
big('surprised', d)
# stubborn: lips pressed hard and pushed up by the chin, corners down, brows lowered and flat, lids narrowed
d = arc(-0.0022, 0.0006, 0.0, 1.3) + lid_delta(0.20, 0.18)
d[:, 0] -= 0.0014 * pressw * K; d[:, 2] += np.where(below, 0.0010, -0.0004) * pressw * K
d[:, 2] += 0.0016 * chin; d[:, 0] += 0.0008 * chin
d[:, 2] -= 0.0020 * bb; d[:, 1] -= np.sign(dy) * 0.0006 * bb * inner * mid_ok
big('stubborn', d)
# annoyed: half-lidded flat stare, one-sided mouth pull (his left), brows pinched down, lips tight
msL = ss(-0.004, 0.004, dy)
d = lid_delta(0.36, 0.20)
d[:, 2] += bb * (-0.0026 * inner - 0.0006); d[:, 1] -= np.sign(dy) * 0.0008 * bb * inner * mid_ok
d += corners(-0.0010, 0.0016, -0.0004) * msL[:, None] + corners(-0.0016, -0.0002) * (1 - msL)[:, None]
d[:, 0] -= 0.0010 * pressw * K
d[:, 1] += np.sign(dy) * 0.0008 * nose_ala * msL; d[:, 2] += 0.0006 * nose_ala * msL
big('annoyed', d)
# regret: brows up in the middle (worried), eyes lowered, wide tight grimace with corners pulled out and down
d = lid_delta(0.40, 0.06)
d[:, 2] += bb * (0.0038 * inner - 0.0010 * outer); d[:, 1] -= np.sign(dy) * 0.0008 * bb * inner * mid_ok
d += arc(-0.0034, 0.0022, -0.0006, 1.3)
d[:, 2] += 0.0008 * chin
big('regret', d)
for kb in me.shape_keys.key_blocks: kb.value = 0.0
log('shape keys', [kb.name for kb in me.shape_keys.key_blocks])
PIV = [lipx - 0.057 * K, Y0, centre_z + 0.017 * K]
lo['face_info'] = json.dumps({'eye_L': list(eyes['L']), 'eye_R': list(eyes['R']), 'R_eye': R_EYE, 'jaw_pivot': PIV, 'jaw_max_deg': 16,
                              'Y0': Y0, 'lip_z': centre_z, 'lip_x': lipx, 'K': K})
bpy.ops.wm.save_as_mainfile(filepath=OUT)
log('saved', OUT)
