"""Stage 4 (cast_nl): un-fuse sleeves from the torso below the armpit (Tripo fuses loose sleeves to the torso side, which
webs when the arm lifts). Splits the sleeve/torso label edges below the armpit, then closes the opening on each side
(torso side panel + sleeve inner wall) with the existing crease vertices (no new verts: weights / shape keys carry over).
args: s3.blend out.blend PREFIX char.json"""
import bpy, bmesh, sys, json, time, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT, P, CFG = a[:4]; cfg = json.load(open(CFG))
bpy.ops.wm.open_mainfile(filepath=SRC)
T = time.time()
def log(*x): print('[s4 %.0fs]' % (time.time() - T), *x, flush=True)
lo = bpy.data.objects[P + '_Body']; arm = bpy.data.objects[P + '_Rig']; me = lo.data
SEM = cfg['parts']; TOR = set(SEM['shirt'])
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bm.edges.ensure_lookup_table()
pl = bm.faces.layers.int['part']; uvl = bm.loops.layers.uv.active
total_new = 0
for s, side in (('L', 'Left'), ('R', 'Right')):
    SLV = set(SEM['arm' + s])
    zcut = arm.data.bones['mixamorig:%sArm' % side].head_local.z - cfg.get('pit_drop', 0.10)
    from mathutils.kdtree import KDTree
    sideg = 1 if s == 'L' else -1
    torso_v = set(v for f in bm.faces if f[pl] in TOR for v in f.verts)
    zone = [f for f in bm.faces if f[pl] in SLV and max(v.co.z for v in f.verts) < zcut]
    touch = set(v for f in zone for v in f.verts if v in torso_v)
    if not touch: log(s, 'no fused contact'); continue
    zs = [v.co.z for v in touch]; log(s, 'fused contact verts', len(touch), 'z %.3f..%.3f' % (min(zs), max(zs)))
    old_verts = set(bm.verts)
    res = bmesh.ops.split(bm, geom=zone, use_only_faces=False)
    newv = [g for g in res['geom'] if isinstance(g, bmesh.types.BMVert) and g not in old_verts]
    kd = KDTree(len(bm.verts)); bm.verts.ensure_lookup_table(); idx_old = [v for v in bm.verts if v in old_verts]
    for i, v in enumerate(idx_old): kd.insert(v.co, i)
    kd.balance(); wmap = {}
    for v in newv:
        co_, i, d = kd.find(v.co)
        if d < 1e-7:
            o = idx_old[i]
            if not any(f[pl] in TOR for f in o.link_faces): wmap[v] = o
    bmesh.ops.weld_verts(bm, targetmap=wmap)
    log(s, 'split verts', len(newv), 'rewelded', len(wmap))
    # new boundary edges in the region, grouped into loops
    bnd = [e for e in bm.edges if e.is_boundary and max(v.co.z for v in e.verts) < zcut + 0.02
           and e.link_faces and (e.link_faces[0][pl] in TOR or e.link_faces[0][pl] in SLV)
           and any(np.sign(v.co.y) == (1 if s == 'L' else -1) for v in e.verts)]
    seen = set(); loops = []
    bset = set(bnd)
    for e0 in bnd:
        if e0 in seen: continue
        comp = []; st = [e0]; seen.add(e0)
        while st:
            e = st.pop(); comp.append(e)
            lab_e = e.link_faces[0][pl]
            for v in e.verts:
                for e2 in v.link_edges:
                    if e2 in bset and e2 not in seen and e2.link_faces[0][pl] == lab_e: seen.add(e2); st.append(e2)
        loops.append(comp)
    for comp in loops:
        if len(comp) < 4: continue
        lab = comp[0].link_faces[0][pl]
        # is it a closed loop?
        deg = {}
        for e in comp:
            for v in e.verts: deg[v] = deg.get(v, 0) + 1
        ends = [v for v, d in deg.items() if d == 1]
        if len(ends) == 2:
            ne = bm.edges.get(ends) or bm.edges.new(ends); comp = comp + ([ne] if ne not in comp else [])
        elif ends:
            log(s, 'boundary chain not closable (part %d, %d edges, %d ends) left as is' % (lab, len(comp), len(ends))); continue
        f0 = comp[0].link_faces[0]; uv0 = f0.loops[0][uvl].uv.copy()   # one texel: uniform colour patch
        res = bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=comp)
        nf = [g for g in res['geom'] if isinstance(g, bmesh.types.BMFace)]
        # orient like the neighbours, label, UV from each vertex's existing faces
        for f in nf:
            f[pl] = lab; f.material_index = comp[0].link_faces[0].material_index if len(comp[0].link_faces) else 0
            for l in f.loops: l[uvl].uv = uv0
        bmesh.ops.recalc_face_normals(bm, faces=list(set(nf) | {f for e in comp for f in e.link_faces}))
        total_new += len(nf)
        log(s, 'closed part %d opening: %d edges -> %d faces' % (lab, len(comp), len(nf)))
# hair resting on garments: split hair from every non-head part (the hair keeps its head-skin connection)
HAIR = set(SEM.get('hair', [])); HEADP = set(SEM.get('head', []))
hcut = [e for e in bm.edges if len(e.link_faces) == 2 and (
        (e.link_faces[0][pl] in HAIR) != (e.link_faces[1][pl] in HAIR)) and not any(f[pl] in HEADP for f in e.link_faces)]
if hcut and cfg.get('split_hair', True):
    bmesh.ops.split_edges(bm, edges=hcut); log('hair split from garments: edges', len(hcut))
# hands resting on thighs / hips: split hands from everything but their own sleeve, close the small openings
for s, side in (('L', 'Left'), ('R', 'Right')):
    HND = set(SEM['hand' + s]); OWN = set(SEM['arm' + s]) | HND
    LEGS = set(SEM.get('legL', [])) | set(SEM.get('legR', [])) | set(SEM.get('footL', [])) | set(SEM.get('footR', []))
    SLV_ = set(SEM['arm' + s])
    hc = [e for e in bm.edges if len(e.link_faces) == 2 and (
          (e.link_faces[0][pl] in HND and e.link_faces[1][pl] not in OWN) or (e.link_faces[1][pl] in HND and e.link_faces[0][pl] not in OWN)
          or (e.link_faces[0][pl] in SLV_ and e.link_faces[1][pl] in LEGS) or (e.link_faces[1][pl] in SLV_ and e.link_faces[0][pl] in LEGS))]
    if not hc: continue
    old_b = set(e for e in bm.edges if e.is_boundary)
    bmesh.ops.split_edges(bm, edges=hc)
    nb = [e for e in bm.edges if e.is_boundary and e not in old_b]
    seen = set(); bs = set(nb); nf_tot = 0
    for e0 in nb:
        if e0 in seen: continue
        comp = []; st = [e0]; seen.add(e0); lab0 = e0.link_faces[0][pl]
        while st:
            e = st.pop(); comp.append(e)
            for v in e.verts:
                for e2 in v.link_edges:
                    if e2 in bs and e2 not in seen and e2.link_faces[0][pl] == lab0: seen.add(e2); st.append(e2)
        deg = {}
        for e in comp:
            for v in e.verts: deg[v] = deg.get(v, 0) + 1
        ends = [v for v, d in deg.items() if d == 1]
        if len(ends) == 2:
            ne = bm.edges.get(ends) or bm.edges.new(ends); comp = comp + ([ne] if ne not in comp else [])
        elif ends or len(comp) < 3: continue
        uv0 = comp[0].link_faces[0].loops[0][uvl].uv.copy()
        res = bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=comp)
        nf = [g for g in res['geom'] if isinstance(g, bmesh.types.BMFace)]
        for f in nf:
            f[pl] = lab0
            for l in f.loops: l[uvl].uv = uv0
        bmesh.ops.recalc_face_normals(bm, faces=list(set(nf) | {f for e in comp for f in e.link_faces}))
        nf_tot += len(nf)
    log(s, 'hand un-fused from body/legs: edges', len(hc), 'fill faces', nf_tot)
# chin / jaw fused to a collar or hood: split head skin from garments above the neck joint (+5 cm)
nkz = arm.data.bones['mixamorig:Neck'].head_local.z + cfg.get('chin_split_above_neck', 0.05)
HEADP_ = set(SEM['head']); GAR_ = set(SEM['shirt'])
cc = [e for e in bm.edges if len(e.link_faces) == 2 and min(v.co.z for v in e.verts) > nkz and (
      (e.link_faces[0][pl] in HEADP_ and e.link_faces[1][pl] in GAR_) or (e.link_faces[1][pl] in HEADP_ and e.link_faces[0][pl] in GAR_))]
if cc: bmesh.ops.split_edges(bm, edges=cc); log('head split from collar/hood above z %.3f: edges' % nkz, len(cc))
# tiny disconnected islands left by the splits take the label of the nearest face of a big component
bm.faces.ensure_lookup_table()
comp = -np.ones(len(bm.faces), int); sizes = []
for f0 in bm.faces:
    if comp[f0.index] >= 0: continue
    st = [f0]; comp[f0.index] = len(sizes); nn = 0
    while st:
        f = st.pop(); nn += 1
        for e in f.edges:
            for g in e.link_faces:
                if comp[g.index] < 0: comp[g.index] = len(sizes); st.append(g)
    sizes.append(nn)
sizes = np.array(sizes); small = sizes[comp] < cfg.get('island_max', 300)
if small.any():
    from mathutils.kdtree import KDTree
    cen = np.array([f.calc_center_median()[:] for f in bm.faces]); big = np.nonzero(~small)[0]
    kd = KDTree(len(big))
    for k_, i in enumerate(big): kd.insert(cen[i], k_)
    kd.balance(); ch = 0
    for i in np.nonzero(small)[0]:
        lab_new = bm.faces[big[kd.find(cen[i])[1]]][pl]
        if bm.faces[i][pl] != lab_new: bm.faces[i][pl] = lab_new; ch += 1
    log('small islands', int((sizes < cfg.get('island_max', 300)).sum()), 'faces relabelled', ch)
bm.to_mesh(me); bm.free(); me.update()
n = len(me.vertices); fl = np.empty(len(me.polygons), np.int32); me.attributes['part'].data.foreach_get('value', fl)
pv = np.empty(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', pv)
lp = np.repeat(fl, [p.loop_total for p in me.polygons]); cnt = np.zeros((n, fl.max() + 1)); np.add.at(cnt, (pv, lp), 1)
me.attributes['vpart'].data.foreach_set('value', cnt.argmax(1).astype(np.int32))
log('new faces', total_new)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
log('saved', OUT)
