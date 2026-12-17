import bpy, sys, os, time, math, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT, TEXDIR = a[0], a[1], a[2]
RES_C = int(a[3]) if len(a) > 3 else 4096
os.makedirs(TEXDIR, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
hi = bpy.data.objects['Leo_HI']; lo = bpy.data.objects['Leo_Body']; arm = bpy.data.objects['Leo_Rig']; mi = bpy.data.objects['BAKE_mirror']
T = time.time()
def log(*x): print('[s2b %.0fs]' % (time.time() - T), *x, flush=True)
lme = lo.data
src_mat = hi.data.materials[0]; nt = src_mat.node_tree
out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
texRM = next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and '_rm' in n.image.name)
mix = nt.nodes['FINALCOL']
emi = next(n for n in nt.nodes if n.type == 'EMISSION')
def src_mode(mode):
    for l in list(out.inputs['Surface'].links): nt.links.remove(l)
    for l in list(emi.inputs['Color'].links): nt.links.remove(l)
    if mode == 'color':
        nt.links.new(mix.outputs[2], emi.inputs['Color']); nt.links.new(emi.outputs[0], out.inputs['Surface'])
    elif mode == 'armbad':
        a_ = nt.nodes.get('ARMBAD_ATTR') or nt.nodes.new('ShaderNodeAttribute'); a_.name = 'ARMBAD_ATTR'; a_.attribute_name = 'armbad'
        nt.links.new(a_.outputs['Fac'], emi.inputs['Color']); nt.links.new(emi.outputs[0], out.inputs['Surface'])
    elif mode == 'rm':
        nt.links.new(texRM.outputs['Color'], emi.inputs['Color']); nt.links.new(emi.outputs[0], out.inputs['Surface'])
    else:
        nt.links.new(bsdf.outputs[0], out.inputs['Surface'])

# ---------- 3b. remove decimation folds (faces whose normal opposes the source surface) ----------
import bmesh
from mathutils.bvhtree import BVHTree
for m in hi.modifiers: m.show_viewport = False
for m in lo.modifiers: m.show_viewport = False
dg = bpy.context.evaluated_depsgraph_get(); dg.update()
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
    loose = [v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm, geom=loose, context='VERTS')
    bmesh.ops.holes_fill(bm, edges=bm.edges[:], sides=16)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(lme); bm.free(); lme.update()
bm = bmesh.new(); bm.from_mesh(lme)
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=400)
for rnd in range(3):
    bnd = {v for e in bm.edges if e.is_boundary for v in e.verts}
    if not bnd: break
    ring = set(bnd)
    for _ in range(2):
        ring |= {w for v in list(ring) for e in v.link_edges for w in e.verts}
    bmesh.ops.delete(bm, geom=list({f for v in ring for f in v.link_faces}), context='FACES')
    # drop small loose fragments
    seen = set(); 
    for f0 in list(bm.faces):
        if f0 in seen: continue
        comp = []; st = [f0]; seen.add(f0)
        while st:
            f = st.pop(); comp.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in seen: seen.add(g); st.append(g)
        if len(comp) < 400: bmesh.ops.delete(bm, geom=comp, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=400)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
log('boundary edges left', sum(1 for e in bm.edges if e.is_boundary))
bm.to_mesh(lme); bm.free(); lme.update()
for m in lo.modifiers: m.show_viewport = True
log('verts after fold fix', len(lme.vertices))
import sys as _s; _s.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ridge import ridge_smooth
ridge_smooth(lo, thr=0.22, rings=3, iters=25, log=log)
# ---------- 4. UVs: smart project, head islands scaled up ----------
for l in list(lme.uv_layers): pass
uvl = lme.uv_layers.new(name='LeoUV'); lme.uv_layers.active = uvl
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = lo; lo.select_set(True)
pz = np.empty(len(lme.polygons) * 3); lme.polygons.foreach_get('center', pz); pz = pz.reshape(-1, 3)
head = (pz[:, 2] > 0.825)
handsel = (np.abs(pz[:, 1]) > 0.11) & (pz[:, 2] < 0.52) & (pz[:, 2] > 0.38)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.object.mode_set(mode='OBJECT')
def unwrap(sel):
    lme.polygons.foreach_set('select', sel)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.0, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
unwrap(head); unwrap(handsel & ~head); unwrap(~head & ~handsel)
uvl = lme.uv_layers['LeoUV']
uvd = np.empty(len(lme.loops) * 2); uvl.data.foreach_get('uv', uvd); uvd = uvd.reshape(-1, 2)
lpoly = np.repeat(np.arange(len(lme.polygons)), [p.loop_total for p in lme.polygons])
for sel, f in ((head, 2.6), (handsel & ~head, 1.4)):
    L = sel[lpoly]; uvd[L] = uvd[L] * f
uvl.data.foreach_set('uv', uvd.ravel())
lme.polygons.foreach_set('select', np.ones(len(lme.polygons), bool))
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(rotate=True, margin=0.003)
bpy.ops.object.mode_set(mode='OBJECT')
for l in [l for l in lme.uv_layers if l.name != 'LeoUV']: lme.uv_layers.remove(l)
log('uv done')

# ---------- 5. bakes ----------
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 1
bk = sc.render.bake
bk.use_selected_to_active = True; bk.cage_extrusion = 0.004; bk.max_ray_distance = 0.009; bk.margin = 8
lmat = bpy.data.materials.new('Leo_bake_tmp'); lmat.use_nodes = True
lo.data.materials.clear(); lo.data.materials.append(lmat)
lnt = lmat.node_tree; tnode = lnt.nodes.new('ShaderNodeTexImage'); lnt.nodes.active = tnode
def newimg(name, res, noncolor):
    im = bpy.data.images.new(name, res, res, alpha=False, float_buffer=False)
    im.generated_color = (1, 0, 1, 1)
    if noncolor: im.colorspace_settings.name = 'Non-Color'
    return im
def bake(name, typ, src, res, noncolor, mode):
    im = newimg(name, res, noncolor); tnode.image = im
    src_mode(mode)
    bpy.ops.object.select_all(action='DESELECT'); src.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = lo
    t = time.time()
    if typ == 'NORMAL': bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT')
    else: bpy.ops.object.bake(type='EMIT')
    log('baked', name, '%.0fs' % (time.time() - t))
    return im
def arr(im):
    p = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(p); return p.reshape(im.size[1], im.size[0], 4)
mi.data.materials.clear(); mi.data.materials.append(src_mat)
hi.hide_render = False; mi.hide_render = False
results = {}
RIDGEMASK = arr(bake('ridgemask', 'EMIT', hi, RES_C, True, 'armbad'))[:, :, 0]
for name, typ, res, nc, mode in (('color', 'EMIT', RES_C, False, 'color'), ('rm', 'EMIT', 2048, True, 'rm'), ('normal', 'NORMAL', RES_C, True, 'bsdf')):
    bk.cage_extrusion = 0.004; bk.max_ray_distance = 0.009
    a0 = arr(bake(name + '_0', typ, hi, res, nc, mode))
    miss = a0[:, :, :3].sum(2) < 0.002
    bk.cage_extrusion = 0.02; bk.max_ray_distance = 0.04
    af = arr(bake(name + '_0f', typ, hi, res, nc, mode))
    a0[miss] = af[miss]
    log(name, 'missed px filled', int(miss.sum()))
    bk.cage_extrusion = 0.004; bk.max_ray_distance = 0.009
    a1 = arr(bake(name + '_1', typ, mi, res, nc, mode))
    results[name] = (a0, a1, res, nc)
# W mask bake (low's own attribute -> emission), no selected-to-active
bk.use_selected_to_active = False
wa = lnt.nodes.new('ShaderNodeAttribute'); wa.attribute_name = 'face_mirror_w'
we = lnt.nodes.new('ShaderNodeEmission'); lnt.links.new(wa.outputs['Fac'], we.inputs['Color'])
lout = next(n for n in lnt.nodes if n.type == 'OUTPUT_MATERIAL'); lnt.links.new(we.outputs[0], lout.inputs['Surface'])
for res in sorted(set(r[2] for r in results.values())):
    imw = newimg('W_%d' % res, res, True); tnode.image = imw
    bpy.ops.object.select_all(action='DESELECT'); lo.select_set(True); bpy.ops.object.bake(type='EMIT')
    results['W_%d' % res] = arr(imw)
for name in ('color', 'rm', 'normal'):
    a0, a1, res, nc = results[name]
    Wm = results['W_%d' % res][:, :, :1]
    fin = a0 * (1 - Wm) + a1 * Wm
    if name == 'normal':
        v = fin[:, :, :3] * 2 - 1
        rm_ = np.clip(RIDGEMASK * 1.5, 0, 1)[:, :, None]
        v = v * (1 - rm_) + np.array([0, 0, 1.0]) * rm_
        bad = v[:, :, 2] < 0.35
        v[bad] = (0, 0, 1)
        log('normal texels clamped', int(bad.sum()))
        v /= np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-6); fin[:, :, :3] = v * 0.5 + 0.5
    fin[:, :, 3] = 1
    im = newimg('Leo_' + name, res, nc); im.pixels.foreach_set(fin.astype(np.float32).ravel())
    im.filepath_raw = os.path.join(TEXDIR, 'Leo_%s.png' % name); im.file_format = 'PNG'; im.save()
    log('saved', name)
for im in list(bpy.data.images):
    if im.name.endswith('_0') or im.name.endswith('_1') or im.name.endswith('_0f') or im.name.startswith('W_'): bpy.data.images.remove(im)
# final material on low
mat = bpy.data.materials.new('Leo_Skin'); mat.use_nodes = True; n = mat.node_tree
p = n.nodes['Principled BSDF']
def tex(name, nc):
    t = n.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TEXDIR, 'Leo_%s.png' % name))
    if nc: t.image.colorspace_settings.name = 'Non-Color'
    return t
tc = tex('color', False); tr = tex('rm', True); tn = tex('normal', True)
sp = n.nodes.new('ShaderNodeSeparateColor'); nm = n.nodes.new('ShaderNodeNormalMap'); nm.uv_map = 'LeoUV'
n.links.new(tc.outputs['Color'], p.inputs['Base Color'])
n.links.new(tr.outputs['Color'], sp.inputs[0]); n.links.new(sp.outputs['Green'], p.inputs['Roughness']); n.links.new(sp.outputs['Blue'], p.inputs['Metallic'])
n.links.new(tn.outputs['Color'], nm.inputs['Color']); n.links.new(nm.outputs['Normal'], p.inputs['Normal'])
lo.data.materials.clear(); lo.data.materials.append(mat)
bpy.data.objects.remove(mi)
hi.hide_render = True
for m in lo.modifiers:
    if m.type == 'ARMATURE': m.show_viewport = True; m.show_render = True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
log('saved', OUT)
