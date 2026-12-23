"""Stage 2 (cast v2): relabel parts per face, decimation fold fix, region-scaled UVs, bake colour/normal/rm from the welded source.
args: s1.blend out.blend texdir PREFIX partsamples.npy headparts handparts hairparts [res]"""
import bpy, sys, os, time, math, bmesh, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT, TEXDIR, P, PS = a[:5]
HEADP = [int(x) for x in a[5].split('+')]; HANDP = [int(x) for x in a[6].split('+')]; HAIRP = [int(x) for x in a[7].split('+')]
RES = int(a[8]) if len(a) > 8 else 4096
os.makedirs(TEXDIR, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
hi = bpy.data.objects[P + '_HI']; lo = bpy.data.objects[P + '_Body']; lme = lo.data
T = time.time()
def log(*x): print('[s2 %.0fs]' % (time.time() - T), *x, flush=True)
# ---- fold fix (faces whose normal opposes the source)
dg = bpy.context.evaluated_depsgraph_get()
bh = BVHTree.FromObject(hi, dg)
for rnd in range(3):
    bm = bmesh.new(); bm.from_mesh(lme); bm.faces.ensure_lookup_table()
    bad = []
    for f in bm.faces:
        r = bh.find_nearest(f.calc_center_median(), 0.05)
        if r[0] is not None and r[1].dot(f.normal) < -0.3: bad.append(f)
    log('fold faces round', rnd, len(bad))
    if not bad: bm.free(); break
    bmesh.ops.delete(bm, geom=bad, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=16)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(lme); bm.free(); lme.update()
bm = bmesh.new(); bm.from_mesh(lme)
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=400)
# drop small loose fragments
seen = set()
for f0 in list(bm.faces):
    if f0 in seen: continue
    comp = []; st = [f0]; seen.add(f0)
    while st:
        f = st.pop(); comp.append(f)
        for e in f.edges:
            for g in e.link_faces:
                if g not in seen: seen.add(g); st.append(g)
    if len(comp) < 60: bmesh.ops.delete(bm, geom=comp, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
log('boundary edges left', sum(1 for e in bm.edges if e.is_boundary), 'components fixed')
bm.to_mesh(lme); bm.free(); lme.update()
# ---- per-face part label from the parts samples, then majority smoothing
S = np.load(PS); kd = KDTree(len(S))
for i, p in enumerate(S[:, :3]): kd.insert(p, i)
kd.balance()
nf = len(lme.polygons); fc = np.empty(nf * 3); lme.polygons.foreach_get('center', fc); fc = fc.reshape(-1, 3)
fl = np.array([int(S[kd.find(p)[1], 3]) for p in fc], np.int32)
# face adjacency via edges
bm = bmesh.new(); bm.from_mesh(lme); bm.faces.ensure_lookup_table()
adj = [[g.index for e in f.edges for g in e.link_faces if g is not f] for f in bm.faces]; bm.free()
for it in range(3):
    new = fl.copy()
    for i in range(nf):
        nb = fl[adj[i]]
        if len(nb) and (nb != fl[i]).sum() >= 2:
            vals, cnts = np.unique(nb, return_counts=True); new[i] = vals[cnts.argmax()]
    fl = new
# small disconnected islands of a label (e.g. hand speckles on the hips) -> majority neighbour label
for it in range(4):
    comp = -np.ones(nf, np.int64); comps = []
    for f0 in range(nf):
        if comp[f0] >= 0: continue
        st = [f0]; comp[f0] = len(comps); mem = []
        while st:
            f = st.pop(); mem.append(f)
            for g in adj[f]:
                if comp[g] < 0 and fl[g] == fl[f0]: comp[g] = len(comps); st.append(g)
        comps.append(mem)
    tot = np.bincount(fl, minlength=fl.max() + 1); changed = 0
    for mem in comps:
        lab_ = fl[mem[0]]
        if len(mem) >= max(150, 0.04 * tot[lab_]): continue
        ms = set(mem); nb = [fl[g] for f in mem for g in adj[f] if g not in ms]
        if not nb: continue
        vals, cnts = np.unique(nb, return_counts=True); fl[mem] = vals[cnts.argmax()]; changed += 1
    log('island cleanup pass', it, 'relabelled', changed)
    if not changed: break
at = lme.attributes.get('part')
if at: lme.attributes.remove(at)
fa = lme.attributes.new('part', 'INT', 'FACE'); fa.data.foreach_set('value', fl)
log('face labels', np.bincount(fl))
# ---- UVs: smart project per region, region texel scale
uvl = lme.uv_layers.new(name='CastUV'); lme.uv_layers.active = uvl
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = lo; lo.select_set(True)
head = np.isin(fl, HEADP); hand = np.isin(fl, HANDP); hair = np.isin(fl, HAIRP)
def unwrap(sel):
    lme.polygons.foreach_set('select', sel); lme.update()
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(float(os.environ.get("UVANG","66"))), island_margin=0.0, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
rest = ~head & ~hand & ~hair
# unwrap on a smoothed copy of the geometry (noisy Tripo normals otherwise shatter smart-project into thousands of islands)
_nv = len(lme.vertices); _c0 = np.empty(_nv * 3); lme.vertices.foreach_get('co', _c0); _c0 = _c0.reshape(-1, 3)
_ed = np.empty(len(lme.edges) * 2, np.int64); lme.edges.foreach_get('vertices', _ed); _ed = _ed.reshape(-1, 2)
_dg = np.bincount(_ed.ravel(), minlength=_nv).astype(float)
_c = _c0.copy()
for _ in range(int(os.environ.get('UVSMOOTH', '25'))):
    for lam in (0.6, -0.62):
        _s = np.zeros((_nv, 3)); np.add.at(_s, _ed[:, 0], _c[_ed[:, 1]]); np.add.at(_s, _ed[:, 1], _c[_ed[:, 0]])
        _c = _c + lam * (_s / np.maximum(_dg, 1)[:, None] - _c)
lme.vertices.foreach_set('co', _c.ravel()); lme.update()
for sel in (head, hand, hair, rest): unwrap(sel)
lme = lo.data; lme.vertices.foreach_set('co', _c0.ravel()); lme.update()
lme = lo.data; uvl = lme.uv_layers['CastUV']
uvd = np.empty(len(lme.loops) * 2); uvl.data.foreach_get('uv', uvd); uvd = uvd.reshape(-1, 2)
lpoly = np.repeat(np.arange(nf), [p.loop_total for p in lme.polygons])
for sel, f in ((head, 2.6), (hand, 1.5), (hair, 1.5)):
    L = sel[lpoly]; uvd[L] *= f
uvl.data.foreach_set('uv', uvd.ravel())
lme.polygons.foreach_set('select', np.ones(nf, bool))
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(rotate=True, margin=0.002)
bpy.ops.object.mode_set(mode='OBJECT')
lme = lo.data
for nm_ in [l.name for l in lme.uv_layers if l.name != 'CastUV']: lme.uv_layers.remove(lme.uv_layers[nm_])
lme.uv_layers.active = lme.uv_layers['CastUV']
log('uv done')
# ---- source material modes
src_mat = hi.data.materials[0]; nt = src_mat.node_tree
texC = next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and 'basecolor' in n.image.name)
texRM = next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and '_rm' in n.image.name)
out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
emi = nt.nodes.new('ShaderNodeEmission')
def src_mode(mode):
    for l in list(out.inputs['Surface'].links): nt.links.remove(l)
    for l in list(emi.inputs['Color'].links): nt.links.remove(l)
    if mode == 'color': nt.links.new(texC.outputs['Color'], emi.inputs['Color']); nt.links.new(emi.outputs[0], out.inputs['Surface'])
    elif mode == 'rm': nt.links.new(texRM.outputs['Color'], emi.inputs['Color']); nt.links.new(emi.outputs[0], out.inputs['Surface'])
    else: nt.links.new(bsdf.outputs[0], out.inputs['Surface'])
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 1
bk = sc.render.bake; bk.use_selected_to_active = True; bk.margin = 8
lmat = bpy.data.materials.new('bake_tmp'); lmat.use_nodes = True
lme.materials.clear(); lme.materials.append(lmat)
tnode = lmat.node_tree.nodes.new('ShaderNodeTexImage'); lmat.node_tree.nodes.active = tnode
hi.hide_render = False
def newimg(name, res, nc):
    im = bpy.data.images.new(name, res, res, alpha=False); im.generated_color = (0, 0, 0, 1)
    if nc: im.colorspace_settings.name = 'Non-Color'
    return im
def arr(im):
    p = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(p); return p.reshape(im.size[1], im.size[0], 4)
def bake(name, typ, res, nc, mode, cage, dist):
    im = newimg(name, res, nc); tnode.image = im; src_mode(mode)
    bk.cage_extrusion = cage; bk.max_ray_distance = dist
    bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = lo
    t = time.time()
    if typ == 'NORMAL': bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT')
    else: bpy.ops.object.bake(type='EMIT')
    log('baked', name, '%.0fs' % (time.time() - t)); return im
for name, typ, res, nc, mode in (('color', 'EMIT', RES, False, 'color'), ('normal', 'NORMAL', RES, True, 'bsdf'), ('rm', 'EMIT', RES // 2, True, 'rm')):
    i0 = bake(name + '_0', typ, res, nc, mode, 0.003, 0.008); a0 = arr(i0)
    i1 = bake(name + '_f', typ, res, nc, mode, 0.015, 0.03); af = arr(i1)
    miss = a0[:, :, :3].sum(2) < 0.002
    a0[miss] = af[miss]; log(name, 'missed px filled', int(miss.sum()))
    if name == 'normal':
        v = a0[:, :, :3] * 2 - 1; bad = v[:, :, 2] < 0.35; v[bad] = (0, 0, 1)
        v /= np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-6); a0[:, :, :3] = v * 0.5 + 0.5; log('normal clamped', int(bad.sum()))
    a0[:, :, 3] = 1
    im = newimg('%s_%s' % (P, name), res, nc); im.pixels.foreach_set(a0.astype(np.float32).ravel())
    im.filepath_raw = os.path.join(TEXDIR, '%s_%s.png' % (P, name)); im.file_format = 'PNG'; im.save()
    bpy.data.images.remove(i0); bpy.data.images.remove(i1)
# ---- plain material (split into per-part materials later)
mat = bpy.data.materials.new(P + '_Skin'); mat.use_nodes = True; n = mat.node_tree; p = n.nodes['Principled BSDF']
def tex(name, nc):
    t = n.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TEXDIR, '%s_%s.png' % (P, name)))
    if nc: t.image.colorspace_settings.name = 'Non-Color'
    t.name = 'TEX_' + name; return t
tc = tex('color', False); tr = tex('rm', True); tn = tex('normal', True)
sp = n.nodes.new('ShaderNodeSeparateColor'); nm = n.nodes.new('ShaderNodeNormalMap'); nm.uv_map = 'CastUV'
n.links.new(tc.outputs['Color'], p.inputs['Base Color'])
n.links.new(tr.outputs['Color'], sp.inputs[0]); n.links.new(sp.outputs['Green'], p.inputs['Roughness']); n.links.new(sp.outputs['Blue'], p.inputs['Metallic'])
n.links.new(tn.outputs['Color'], nm.inputs['Color']); n.links.new(nm.outputs['Normal'], p.inputs['Normal'])
lme.materials.clear(); lme.materials.append(mat)
bpy.data.materials.remove(lmat)
hi.hide_render = True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
log('saved', OUT)
