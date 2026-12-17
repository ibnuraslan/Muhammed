"""Stage 2c (cast v2): fused-hand split at the wrist (new labels) + glasses cut out into their own object, holes filled.
args: s2.blend out.blend PREFIX json"""
import bpy, bmesh, sys, json, time, numpy as np
from mathutils import Vector
from collections import deque
a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT, P, CFG = a[:4]; cfg = json.load(open(CFG))
bpy.ops.wm.open_mainfile(filepath=SRC)
T = time.time()
def log(*x): print('[s2c %.0fs]' % (time.time() - T), *x, flush=True)
lo = bpy.data.objects[P + '_Body']; me = lo.data
img = next(i for i in bpy.data.images if i.name.startswith(P + '_color'))
Wd, Hd = img.size; px = np.empty(Wd * Hd * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(Hd, Wd, 4)[:, :, :3]
def face_cols(bm, uvl):
    out = np.zeros((len(bm.faces), 3))
    for f in bm.faces:
        uv = sum((l[uvl].uv for l in f.loops), Vector((0, 0))) / len(f.loops)
        out[f.index] = px[min(max(int(uv.y * Hd), 0), Hd - 1), min(max(int(uv.x * Wd), 0), Wd - 1)]
    return out
# ---------- 1. fused hands ----------
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
pl = bm.faces.layers.int['part']
fl = np.array([f[pl] for f in bm.faces]); fc = np.array([f.calc_center_median()[:] for f in bm.faces])
for arm_id, hand_id, sleeve_ids in cfg.get('fused_hands', []):
    A = fl == arm_id
    bnd = []
    for f in bm.faces:
        if fl[f.index] != arm_id: continue
        for e in f.edges:
            for g in e.link_faces:
                if fl[g.index] in sleeve_ids: bnd.append(fc[f.index])
    Hc = np.mean(bnd, 0)
    d = np.linalg.norm(fc - Hc, axis=1) * A; F = fc[d.argmax()]; ax = (F - Hc); Lx = np.linalg.norm(ax); ax /= Lx
    t = ((fc - Hc) @ ax) / Lx
    prof = []
    TT = np.linspace(0.5, 0.8, 31)
    for tt in TT:
        m = A & (np.abs(t - tt) < 0.012)
        if m.sum() < 10: prof.append(9); continue
        p = fc[m]; c = p.mean(0); r = p - c - np.outer((p - c) @ ax, ax)
        prof.append(np.linalg.norm(r, axis=1).mean())
    log('profile', np.round(np.array(prof) / Lx, 4).tolist())
    tw = TT[int(np.argmin(prof))]
    hand = A & (t > tw)
    fl[hand] = hand_id
    log('arm', arm_id, 'wrist t', round(tw, 3), 'hand faces', int(hand.sum()))
for f in bm.faces: f[pl] = int(fl[f.index])
bm.to_mesh(me); bm.free(); me.update()
# ---------- 2. glasses ----------
g = cfg.get('glasses')
if g:
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
    uvl = bm.loops.layers.uv['CastUV']; pl = bm.faces.layers.int['part']
    col = face_cols(bm, uvl); V = col.max(1)
    z0, z1, x0 = g['zmin'], g['zmax'], g['xmin']
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromBMesh(bm)
    cand = set()
    for f in bm.faces:
        if f[pl] not in g['parts']: continue
        c = f.calc_center_median()
        if not (z0 < c.z < z1 and c.x > x0): continue
        nrm = f.normal
        hit = bvh.ray_cast(c - nrm * 1e-6, -nrm, g['thick'])
        if hit[0] is not None: cand.add(f)
    # connected components of the candidates; keep the large ones (the frame)
    comps = []; seen = set()
    for f0 in cand:
        if f0 in seen: continue
        st = [f0]; seen.add(f0); comp = []
        while st:
            f = st.pop(); comp.append(f)
            for e in f.edges:
                for h in e.link_faces:
                    if h in cand and h not in seen: seen.add(h); st.append(h)
        comps.append(comp)
    comps.sort(key=len, reverse=True)
    keep = [c for c in comps if len(c) > g.get('min_comp', 150)]
    gl = set(f for c in keep for f in c)
    # grow a couple of rings to catch the frame edge faces (lighter due to shading in the bake)
    for _ in range(g.get('grow', 1)):
        ring = set(h for f in gl for e in f.edges for h in e.link_faces if h not in gl and h[pl] in g['parts'] and bvh.ray_cast(h.calc_center_median() - h.normal * 1e-6, -h.normal, g['thick'] * 1.5)[0] is not None)
        gl |= ring
    log('glasses faces', len(gl), 'comps', [len(c) for c in comps[:8]])
    # glasses object
    gm = bpy.data.meshes.new(P + '_Glasses')
    bm2 = bm.copy(); bm2.faces.ensure_lookup_table()
    idx = set(f.index for f in gl)
    bmesh.ops.delete(bm2, geom=[f for f in bm2.faces if f.index not in idx], context='FACES')
    bmesh.ops.delete(bm2, geom=[v for v in bm2.verts if not v.link_faces], context='VERTS')
    bm2.to_mesh(gm); bm2.free()
    go = bpy.data.objects.new(P + '_Glasses', gm); bpy.context.scene.collection.objects.link(go)
    for p in gm.polygons: p.use_smooth = True
    # remove from the body and fill the holes with skin
    bmesh.ops.delete(bm, geom=list(gl), context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    nb0 = len(bm.faces)
    res = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=2000)
    newf = res['faces']; log('hole faces', len(newf), 'boundary left', sum(1 for e in bm.edges if e.is_boundary))
    tri = bmesh.ops.triangulate(bm, faces=newf); newf = set(tri['faces']) | set(f for f in newf if f.is_valid)
    for f in newf: f[pl] = g['parts'][0]
    src = {}; q = deque()
    for f in newf:
        for e in f.edges:
            for h in e.link_faces:
                if h not in newf and f not in src: src[f] = h; q.append(f)
    while q:
        f = q.popleft()
        for e in f.edges:
            for h in e.link_faces:
                if h in newf and h not in src: src[h] = src[f]; q.append(h)
    for f, h in src.items():
        uv = sum((l[uvl].uv for l in h.loops), Vector((0, 0))) / len(h.loops)
        for l in f.loops: l[uvl].uv = uv
    # relax the filled patches
    fv = set(v for f in newf for v in f.verts if all(ff in newf for ff in v.link_faces))
    for _ in range(20):
        for v in fv:
            nb = [e.other_vert(v).co for e in v.link_edges]; v.co = v.co * 0.5 + sum(nb, Vector()) / len(nb) * 0.5
    bm.to_mesh(me); bm.free(); me.update()
    log('glasses separated')
bpy.ops.wm.save_as_mainfile(filepath=OUT)
log('saved')
