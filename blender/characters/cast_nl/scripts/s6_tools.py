"""Stage 6 (cast_nl): IK arms + poles, palm grip sockets, finger-grip presets + helper text, hair/skin quality fix
(C32 recipe: strand bump + roughness/colour variation on hair, strand detail on brows/moustache, skin SSS),
texture cleanup (marks / specks) and garment recolour. Packs and saves.
args: s5.blend out.blend PREFIX char.json"""
import bpy, sys, json, math, time, numpy as np
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT, P, CFG = a[:4]; cfg = json.load(open(CFG))
bpy.ops.wm.open_mainfile(filepath=SRC)
T = time.time()
def log(*x): print('[s6 %.0fs]' % (time.time() - T), *x, flush=True)
sc = bpy.context.scene
arm = bpy.data.objects[P + '_Rig']; R = 'mixamorig:'
col = bpy.data.collections[P]
def nm(b, s=''): return R + {'L': 'Left', 'R': 'Right', '': ''}[s] + b

# ---------------- texture cleanup (rest-pose geometry, CastUV, baked colour image) ----------------
img = next(i for i in bpy.data.images if i.name.startswith(P + '_color'))
Wd, Hd = img.size
px = np.empty(Wd * Hd * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(Hd, Wd, 4)
orig = px.copy()
nimg = next((i for i in bpy.data.images if i.name.startswith(P + '_normal')), None)
if nimg:
    NW, NH = nimg.size; npx = np.empty(NW * NH * 4, np.float32); nimg.pixels.foreach_get(npx); npx = npx.reshape(NH, NW, 4); ntouched = False
def gblur(a_, sig):
    from scipy.ndimage import gaussian_filter
    return np.stack([gaussian_filter(a_[:, :, c], sig) for c in range(a_.shape[2])], 2)
def face_texels(ob, fmask):
    """yield (rows, cols) of texels covered by the selected faces of ob"""
    me = ob.data; uvd = np.empty(len(me.loops) * 2); me.uv_layers['CastUV'].data.foreach_get('uv', uvd); uvd = uvd.reshape(-1, 2)
    rows = []; cols = []
    for p in me.polygons:
        if not fmask[p.index]: continue
        lt = list(range(p.loop_start, p.loop_start + p.loop_total))
        for k in range(1, len(lt) - 1):
            tri = uvd[[lt[0], lt[k], lt[k + 1]]] * [Wd, Hd]
            x0, y0 = np.floor(tri.min(0)).astype(int); x1, y1 = np.ceil(tri.max(0)).astype(int)
            xs, ys = np.meshgrid(np.arange(x0 - 1, x1 + 2), np.arange(y0 - 1, y1 + 2))
            pts = np.stack([xs.ravel() + 0.5, ys.ravel() + 0.5], 1)
            v0 = tri[1] - tri[0]; v1 = tri[2] - tri[0]; v2 = pts - tri[0]
            den = v0[0] * v1[1] - v1[0] * v0[1]
            if abs(den) < 1e-12 or abs(den) > 2 * 600: continue
            u = (v2[:, 0] * v1[1] - v1[0] * v2[:, 1]) / den; v = (v0[0] * v2[:, 1] - v2[:, 0] * v0[1]) / den
            ok = (u >= -0.05) & (v >= -0.05) & (u + v <= 1.05)
            rows.append(np.clip(ys.ravel()[ok], 0, Hd - 1)); cols.append(np.clip(xs.ravel()[ok], 0, Wd - 1))
    if not rows: return np.zeros(0, int), np.zeros(0, int)
    return np.concatenate(rows), np.concatenate(cols)
def face_centres(ob):
    me = ob.data; c = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('center', c); return c.reshape(-1, 3)
def hsv(c):
    mx = c.max(-1); mn = c.min(-1); s = np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0)
    d = np.maximum(mx - mn, 1e-9); r, g, b = c[..., 0], c[..., 1], c[..., 2]
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    return h, s, mx
hz_ = arm.data.bones[nm('Head')].head_local.z
DEF = [] if cfg.get('no_head_black_fix') else [{'name': 'head bake-miss black texels', 'object': 'Body', 'mode': 'despeck', 'speck': [0, 360, 0.0, 1.0, 0.0, 0.07],
       'grow': 1, 'sigma': 6, 'min_good': 0.25, 'box': [[-1, -1, hz_ - 0.12], [1, 1, hz_ + 0.40]]}]
cfg['tex_fix'] = DEF + cfg.get('tex_fix', [])
for op in cfg.get('tex_fix', []):
    ob = bpy.data.objects[P + '_' + op['object']]
    fc = face_centres(ob); bx = np.array(op['box'])     # [[xmin,ymin,zmin],[xmax,ymax,zmax]] rest metres
    fm = np.all((fc >= bx[0]) & (fc <= bx[1]), axis=1)
    for ex in op.get('exclude', []):
        ex = np.array(ex); fm &= ~np.all((fc >= ex[0]) & (fc <= ex[1]), axis=1)
    if 'parts' in op and 'part' in ob.data.attributes:
        fl = np.empty(len(ob.data.polygons), np.int32); ob.data.attributes['part'].data.foreach_get('value', fl); fm &= np.isin(fl, op['parts'])
    if op.get('smooth_geo'):
        me_ = ob.data; n_ = len(me_.vertices); vco = np.empty(n_ * 3); me_.vertices.foreach_get('co', vco); vco = vco.reshape(-1, 3)
        inb = np.all((vco >= bx[0]) & (vco <= bx[1]), axis=1).astype(float)
        # soft edge so the smoothed patch blends in
        ed_ = np.empty(len(me_.edges) * 2, np.int64); me_.edges.foreach_get('vertices', ed_); ed_ = ed_.reshape(-1, 2)
        dg_ = np.bincount(ed_.ravel(), minlength=n_).astype(float)
        wv = inb.copy()
        for _ in range(4):
            s2 = np.zeros(n_); np.add.at(s2, ed_[:, 0], wv[ed_[:, 1]]); np.add.at(s2, ed_[:, 1], wv[ed_[:, 0]]); wv = np.minimum(wv, s2 / np.maximum(dg_, 1))
        c2 = vco.copy()
        for _ in range(op['smooth_geo']):
            s3 = np.zeros((n_, 3)); np.add.at(s3, ed_[:, 0], c2[ed_[:, 1]]); np.add.at(s3, ed_[:, 1], c2[ed_[:, 0]])
            lap = s3 / np.maximum(dg_, 1)[:, None] - c2
            c2 = c2 + 0.5 * wv[:, None] * lap
            s3 = np.zeros((n_, 3)); np.add.at(s3, ed_[:, 0], c2[ed_[:, 1]]); np.add.at(s3, ed_[:, 1], c2[ed_[:, 0]])
            if not op.get('plain_smooth'): c2 = c2 - 0.53 * wv[:, None] * (s3 / np.maximum(dg_, 1)[:, None] - c2)
        if me_.shape_keys:
            dl_ = (c2 - vco).ravel()
            for kb_ in me_.shape_keys.key_blocks:
                kc_ = np.empty(n_ * 3); kb_.data.foreach_get('co', kc_); kb_.data.foreach_set('co', kc_ + dl_)
        me_.vertices.foreach_set('co', c2.ravel()); me_.update()
        cs_ = ob.modifiers.get('CorrectiveSmooth')
        if cs_:
            for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
            bpy.context.view_layer.update()
            with bpy.context.temp_override(object=ob, active_object=ob):
                if cs_.is_bind: bpy.ops.object.correctivesmooth_bind(modifier=cs_.name)
                bpy.ops.object.correctivesmooth_bind(modifier=cs_.name)
        log('tex_fix', op['name'], 'geometry smoothed verts', int((wv > 0).sum()))
    rr, cc = face_texels(ob, fm)
    if not len(rr): log('tex_fix', op['name'], 'no texels'); continue
    msk = np.zeros((Hd, Wd), bool); msk[rr, cc] = True
    if op['mode'] == 'blur':
        # replace by a heavily blurred copy computed from the region only (keeps low-frequency folds, drops marks)
        w_ = gblur(msk[:, :, None].astype(np.float32), op.get('sigma', 10))[:, :, 0]
        bl = gblur(orig[:, :, :3] * msk[:, :, None], op.get('sigma', 10)) / np.maximum(w_[:, :, None], 1e-6)
        px[msk, :3] = bl[msk]
        if op.get('flatten_normal') and nimg:
            from scipy.ndimage import zoom as _zm
            mN = msk if (NW, NH) == (Wd, Hd) else (_zm(msk.astype(np.float32), (NH / Hd, NW / Wd), order=0) > 0.5)
            wN = gblur(mN[:, :, None].astype(np.float32), 6)[:, :, 0]
            k = np.clip(wN * 1.5, 0, 1)[:, :, None]
            npx[:, :, :3] = npx[:, :, :3] * (1 - k) + np.array([0.5, 0.5, 1.0]) * k; ntouched = True
        log('tex_fix', op['name'], 'blurred texels', int(msk.sum()), 'faces', int(fm.sum()), 'normal flattened' if op.get('flatten_normal') else '')
    elif op['mode'] == 'blobs':
        # small connected regions of the speck colour (blotches) inside the region -> surrounding colour
        from scipy.ndimage import label as _lab, binary_dilation
        h, s_, v = hsv(orig[:, :, :3]); h0, h1, s0, s1, v0, v1 = op['speck']
        hm = ((h >= h0) & (h <= h1)) if h0 <= h1 else ((h >= h0) | (h <= h1))
        sp = hm & (s_ >= s0) & (s_ <= s1) & (v >= v0) & (v <= v1) & msk
        lab_, nlab = _lab(sp); sz = np.bincount(lab_.ravel())
        small = (sz < op.get('max_px', 3000)); small[0] = False
        bad = small[lab_]; bad = binary_dilation(bad, iterations=op.get('grow', 2)) & msk
        good = (msk & ~sp).astype(np.float32)
        w_ = gblur(good[:, :, None], op.get('sigma', 10))[:, :, 0]
        bl = gblur(orig[:, :, :3] * good[:, :, None], op.get('sigma', 10)) / np.maximum(w_[:, :, None], 1e-6)
        fix = bad & (w_ > 0.05); px[fix, :3] = bl[fix]
        log('tex_fix', op['name'], 'blob texels replaced', int(fix.sum()), 'blobs', int(small.sum()))
    elif op['mode'] == 'despeck':
        # pixels matching the speck colour box are replaced by the blurred colour of the non-speck pixels around them
        h, s_, v = hsv(orig[:, :, :3])
        h0, h1, s0, s1, v0, v1 = op['speck']
        hm = ((h >= h0) & (h <= h1)) if h0 <= h1 else ((h >= h0) | (h <= h1))
        sp = msk & hm & (s_ >= s0) & (s_ <= s1) & (v >= v0) & (v <= v1)
        from scipy.ndimage import binary_dilation
        sp = binary_dilation(sp, iterations=op.get('grow', 2)) & msk
        good = (msk & ~sp).astype(np.float32)
        w_ = gblur(good[:, :, None], op.get('sigma', 8))[:, :, 0]
        bl = gblur(orig[:, :, :3] * good[:, :, None], op.get('sigma', 8)) / np.maximum(w_[:, :, None], 1e-6)
        fix = sp & (w_ > op.get('min_good', 0.75))
        px[fix, :3] = bl[fix]
        log('tex_fix', op['name'], 'speck texels replaced', int(fix.sum()), 'of region', int(msk.sum()))
if nimg and ntouched:
    nimg.pixels.foreach_set(npx.ravel()); nimg.update(); nimg.pack(); log('normal texture updated and packed')
if cfg.get('tex_fix'):
    img.pixels.foreach_set(px.ravel()); img.update(); img.pack()
    log('colour texture updated and packed')

# ---------------- garment recolour by hue mask (keeps folds/shading) ----------------
for rc in cfg.get('recolour', []):
    if rc.get('src_value', 'auto') == 'auto':
        ob_ = bpy.data.objects[P + '_' + rc['object']]
        rr_, cc_ = face_texels(ob_, np.ones(len(ob_.data.polygons), bool))
        h_, s_, v_ = hsv(orig[rr_, cc_, :3]); sel_ = s_ > rc.get('s_hi', 0.45)
        vs = float(np.median(v_[sel_])); rc['src_value'] = ((vs + 0.055) / 1.055) ** 2.4 if vs > 0.04045 else vs / 12.92
        log('recolour', rc['name'], 'source median value (linear) %.3f from %d texels' % (rc['src_value'], int(sel_.sum())))
    m = bpy.data.materials[P + '_' + rc['object']]; N = m.node_tree.nodes; L = m.node_tree.links
    pr = N['Principled BSDF']; src = pr.inputs['Base Color'].links[0].from_socket
    sep = N.new('ShaderNodeSeparateColor'); sep.mode = 'HSV'; L.new(src, sep.inputs[0])
    # mask: saturation above threshold (and hue near the source hue)
    ms = N.new('ShaderNodeMapRange'); L.new(sep.outputs[1], ms.inputs['Value']); ms.inputs['From Min'].default_value = rc.get('s_lo', 0.30); ms.inputs['From Max'].default_value = rc.get('s_hi', 0.45)
    hd = N.new('ShaderNodeMath'); hd.operation = 'PINGPONG'; L.new(sep.outputs[0], hd.inputs[0]); hd.inputs[1].default_value = 0.5   # 0 at red, rises away
    hm = N.new('ShaderNodeMapRange'); L.new(hd.outputs[0], hm.inputs['Value']); hm.inputs['From Min'].default_value = 0.08; hm.inputs['From Max'].default_value = 0.04
    mk = N.new('ShaderNodeMath'); mk.operation = 'MULTIPLY'; L.new(ms.outputs[0], mk.inputs[0]); L.new(hm.outputs[0], mk.inputs[1])
    # target: target colour scaled by the pixel's value relative to the source mean value
    vr = N.new('ShaderNodeMath'); vr.operation = 'DIVIDE'; L.new(sep.outputs[2], vr.inputs[0]); vr.inputs[1].default_value = rc['src_value']
    tgt = N.new('ShaderNodeMix'); tgt.data_type = 'RGBA'; tgt.blend_type = 'MULTIPLY'; tgt.inputs['Factor'].default_value = 1.0
    tgt.inputs[6].default_value = tuple(rc['target_lin']) + (1,); L.new(vr.outputs[0], tgt.inputs[7])
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; L.new(mk.outputs[0], mix.inputs['Factor']); L.new(src, mix.inputs[6]); L.new(tgt.outputs[2], mix.inputs[7])
    mix.label = 'Recolour (%s)' % rc['name']
    L.new(mix.outputs[2], pr.inputs['Base Color'])
    log('recolour', rc['name'], 'on', m.name)

# ---------------- hair / skin quality (C32 recipe, generalised) ----------------
def _strands(N, L, coord_out, scale_vec, detail=6):
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = scale_vec; L.new(coord_out, mp.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = detail
    nz.inputs['Roughness'].default_value = 0.65; L.new(mp.outputs[0], nz.inputs['Vector'])
    wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
    wv.inputs['Scale'].default_value = 1.0; wv.inputs['Distortion'].default_value = 6.0; wv.inputs['Detail'].default_value = 4
    L.new(mp.outputs[0], wv.inputs['Vector'])
    mx = N.new('ShaderNodeMath'); mx.operation = 'MULTIPLY'; L.new(nz.outputs['Fac'], mx.inputs[0]); L.new(wv.outputs['Fac'], mx.inputs[1])
    return mx.outputs[0]
def texnode(N):
    return next(n for n in N if n.type == 'TEX_IMAGE' and n.image and '_color' in n.image.name)
def nmap(N): return next(n for n in N if n.type == 'NORMAL_MAP')
hf = cfg.get('hair_fix', {})
for mname in [P + '_Hair'] + [P + '_' + x for x in hf.get('extra_objects', [])]:
    m = bpy.data.materials.get(mname)
    if not m: continue
    N = m.node_tree.nodes; L = m.node_tree.links; pr = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord')
    st = _strands(N, L, tc.outputs['Object'], tuple(hf.get('scale', (6.0, 420.0, 300.0))))
    rr = N.new('ShaderNodeMapRange'); L.new(st, rr.inputs['Value']); rr.inputs['To Min'].default_value = 0.40; rr.inputs['To Max'].default_value = 0.66
    for l in list(pr.inputs['Roughness'].links): L.remove(l)
    cm = N.new('ShaderNodeMapRange'); L.new(st, cm.inputs['Value']); cm.inputs['To Min'].default_value = 0.82; cm.inputs['To Max'].default_value = 1.18
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    if hf.get('light_only'):   # only bright hair pixels (white hair under a cap): cap fabric untouched
        bwh = N.new('ShaderNodeRGBToBW'); L.new(texnode(N).outputs['Color'], bwh.inputs[0])
        lm = N.new('ShaderNodeMapRange'); L.new(bwh.outputs[0], lm.inputs['Value']); lm.inputs['From Min'].default_value = 0.40; lm.inputs['From Max'].default_value = 0.60
        rmx = N.new('ShaderNodeMix'); rmx.data_type = 'FLOAT'; L.new(lm.outputs['Result'], rmx.inputs['Factor']); rmx.inputs[2].default_value = 0.75; L.new(rr.outputs['Result'], rmx.inputs[3])
        L.new(rmx.outputs[0], pr.inputs['Roughness'])
        L.new(lm.outputs['Result'], mul.inputs['Factor'])
        stm = N.new('ShaderNodeMath'); stm.operation = 'MULTIPLY'; L.new(st, stm.inputs[0]); L.new(lm.outputs['Result'], stm.inputs[1]); st = stm.outputs[0]
    else:
        L.new(rr.outputs['Result'], pr.inputs['Roughness'])
    srcc = pr.inputs['Base Color'].links[0].from_socket if pr.inputs['Base Color'].links else texnode(N).outputs['Color']
    L.new(srcc, mul.inputs[6]); L.new(cm.outputs['Result'], mul.inputs[7]); L.new(mul.outputs[2], pr.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.55; bp.inputs['Distance'].default_value = 0.0015
    L.new(st, bp.inputs['Height']); L.new(nmap(N).outputs['Normal'], bp.inputs['Normal']); L.new(bp.outputs['Normal'], pr.inputs['Normal'])
    for l in list(pr.inputs['Metallic'].links): L.remove(l)
    pr.inputs['Metallic'].default_value = 0.0; pr.inputs['Coat Weight'].default_value = 0.0
    pr.inputs['Sheen Weight'].default_value = hf.get('sheen', 0.08); pr.inputs['Sheen Roughness'].default_value = 0.5; pr.inputs['Specular IOR Level'].default_value = hf.get('spec', 0.35)
    log('hair strand fix on', mname)
# skin: brows / moustache strand detail (dark or light hair pixels in the head band) + SSS + roughness variation
m = bpy.data.materials[P + '_Skin']; N = m.node_tree.nodes; L = m.node_tree.links; pr = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord')
hz = arm.data.bones[nm('Head')].head_local.z
bw = N.new('ShaderNodeRGBToBW'); L.new(texnode(N).outputs['Color'], bw.inputs[0])
dm = N.new('ShaderNodeMapRange'); L.new(bw.outputs[0], dm.inputs['Value'])
if hf.get('light_facial_hair'):     # white moustache / brows: bright, unsaturated pixels
    dm.inputs['From Min'].default_value = 0.55; dm.inputs['From Max'].default_value = 0.75; dm.inputs['To Min'].default_value = 0.0; dm.inputs['To Max'].default_value = 1.0
else:
    dm.inputs['From Min'].default_value = 0.10; dm.inputs['From Max'].default_value = 0.22; dm.inputs['To Min'].default_value = 1.0; dm.inputs['To Max'].default_value = 0.0
xyz = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], xyz.inputs[0])
zb = N.new('ShaderNodeMapRange'); zb.interpolation_type = 'SMOOTHSTEP'; L.new(xyz.outputs['Z'], zb.inputs['Value'])
zb.inputs['From Min'].default_value = hz - 0.02; zb.inputs['From Max'].default_value = hz + 0.01
mk = N.new('ShaderNodeMath'); mk.operation = 'MULTIPLY'; L.new(dm.outputs['Result'], mk.inputs[0]); L.new(zb.outputs['Result'], mk.inputs[1])
st = _strands(N, L, tc.outputs['Object'], (380.0, 9.0, 260.0))
hm = N.new('ShaderNodeMath'); hm.operation = 'MULTIPLY'; L.new(st, hm.inputs[0]); L.new(mk.outputs[0], hm.inputs[1])
# fine skin pore/roughness variation everywhere
pn = N.new('ShaderNodeTexNoise'); pn.inputs['Scale'].default_value = 900.0; pn.inputs['Detail'].default_value = 3; L.new(tc.outputs['Object'], pn.inputs['Vector'])
hsum = N.new('ShaderNodeMath'); hsum.operation = 'MULTIPLY_ADD'; L.new(pn.outputs['Fac'], hsum.inputs[0]); hsum.inputs[1].default_value = 0.08; L.new(hm.outputs[0], hsum.inputs[2])
bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; bp.inputs['Distance'].default_value = 0.0012
L.new(hsum.outputs[0], bp.inputs['Height']); L.new(nmap(N).outputs['Normal'], bp.inputs['Normal']); L.new(bp.outputs['Normal'], pr.inputs['Normal'])
rv = N.new('ShaderNodeMapRange'); L.new(pn.outputs['Fac'], rv.inputs['Value']); rv.inputs['To Min'].default_value = cfg.get('skin_rough', (0.42, 0.58))[0]; rv.inputs['To Max'].default_value = cfg.get('skin_rough', (0.42, 0.58))[1]
for l in list(pr.inputs['Roughness'].links): L.remove(l)
L.new(rv.outputs['Result'], pr.inputs['Roughness'])
cm = N.new('ShaderNodeMapRange'); L.new(st, cm.inputs['Value']); cm.inputs['To Min'].default_value = 0.7; cm.inputs['To Max'].default_value = 1.35
mixf = N.new('ShaderNodeMix'); mixf.data_type = 'FLOAT'; L.new(mk.outputs[0], mixf.inputs['Factor']); mixf.inputs[2].default_value = 1.0; L.new(cm.outputs['Result'], mixf.inputs[3])
mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
srcc = pr.inputs['Base Color'].links[0].from_socket
L.new(srcc, mul.inputs[6]); L.new(mixf.outputs[0], mul.inputs[7]); L.new(mul.outputs[2], pr.inputs['Base Color'])
pr.inputs['Subsurface Weight'].default_value = 0.2; pr.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.2); pr.inputs['Subsurface Scale'].default_value = 0.008
for l in list(pr.inputs['Metallic'].links): L.remove(l)
pr.inputs['Metallic'].default_value = 0.0
log('skin: SSS, pore/roughness variation, facial-hair strands')

# ---------------- glasses repair: mirror the clean half of the frame object, close face holes, mirror lens skin colour ----------------
gr = cfg.get('glasses_repair')
if gr and (P + '_Glasses') in bpy.data.objects:
    import bmesh
    from mathutils.bvhtree import BVHTree
    y0 = gr['y0']; keep = gr['keep_side']       # keep_side -1: keep y < y0 (character right), mirror to the left
    go = bpy.data.objects[P + '_Glasses']; gm = go.data
    from mathutils.kdtree import KDTree
    gkd = KDTree(len(gm.vertices))
    for i_, v_ in enumerate(gm.vertices): gkd.insert(v_.co, i_)
    gkd.balance()
    bm = bmesh.new(); bm.from_mesh(gm)
    kill = [f for f in bm.faces if (f.calc_center_median().y - y0) * keep < 0]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    src = list(bm.faces)
    dup = bmesh.ops.duplicate(bm, geom=src)
    nverts = [g for g in dup['geom'] if isinstance(g, bmesh.types.BMVert)]
    for v in nverts: v.co.y = 2 * y0 - v.co.y
    nfaces = [g for g in dup['geom'] if isinstance(g, bmesh.types.BMFace)]
    bmesh.ops.reverse_faces(bm, faces=nfaces)
    near = [v for v in bm.verts if abs(v.co.y - y0) < gr.get('weld', 0.0015)]
    bmesh.ops.remove_doubles(bm, verts=near, dist=gr.get('weld', 0.0015))
    # shape keys / custom normals on the frame are not needed: it is rigid on the Head bone
    bm.to_mesh(gm); bm.free()
    if gm.shape_keys:
        bpy.context.view_layer.objects.active = go
        for kb in list(gm.shape_keys.key_blocks)[::-1]: go.shape_key_remove(kb)
    vg = go.vertex_groups.get(nm('Head')) or go.vertex_groups.new(name=nm('Head'))
    for g in list(go.vertex_groups):
        if g.name != nm('Head'): go.vertex_groups.remove(g)
    vg.add(list(range(len(gm.vertices))), 1.0, 'REPLACE')
    log('glasses: kept side', keep, 'mirrored ->', len(gm.vertices), 'verts', len(gm.polygons), 'faces')
    # close face holes left behind the frame (boundary loops inside the frame box)
    bo = bpy.data.objects[P + '_Body']; bme = bo.data
    bx = np.array(gr['hole_box'])
    bm = bmesh.new(); bm.from_mesh(bme); uvl = bm.loops.layers.uv['CastUV']
    bnd = [e for e in bm.edges if e.is_boundary and all(np.all((np.array(v.co[:]) >= bx[0]) & (np.array(v.co[:]) <= bx[1])) for v in e.verts)]
    seen = set(); nfill = 0
    for e0 in bnd:
        if e0 in seen: continue
        comp = []; st_ = [e0]; seen.add(e0); bs = set(bnd)
        while st_:
            e = st_.pop(); comp.append(e)
            for v in e.verts:
                for e2 in v.link_edges:
                    if e2 in bs and e2 not in seen: seen.add(e2); st_.append(e2)
        deg = {}
        for e in comp:
            for v in e.verts: deg[v] = deg.get(v, 0) + 1
        if len(comp) < 3 or any(d % 2 for d in deg.values()): continue
        onglass = np.mean([gkd.find(v.co)[2] < 1e-5 for v in deg])
        if onglass < 0.8: continue     # a body/hair or body/shirt seam, not a hole left by the frame
        uv0 = comp[0].link_faces[0].loops[0][uvl].uv.copy()
        res = bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=comp)
        nf = [g for g in res['geom'] if isinstance(g, bmesh.types.BMFace)]
        for f in nf:
            for l in f.loops: l[uvl].uv = uv0
        bmesh.ops.recalc_face_normals(bm, faces=list(set(nf) | {f for e in comp for f in e.link_faces}))
        nfill += len(nf)
    bm.to_mesh(bme); bm.free()
    log('glasses: face holes closed with', nfill, 'faces')
    # lens-interior skin colour on the broken side <- mirrored good side (texture space)
    lb = np.array(gr['lens_box'])
    for obn in ('Body',):
        ob = bpy.data.objects[P + '_' + obn]; me = ob.data
        cen = face_centres(ob); fm = np.all((cen >= lb[0]) & (cen <= lb[1]), axis=1)
        verts = np.array([v.co[:] for v in me.vertices])
        tris = [tuple(p.vertices) for p in me.polygons]
        bvh = BVHTree.FromPolygons([tuple(v) for v in verts], tris)
        uvd = np.empty(len(me.loops) * 2); me.uv_layers['CastUV'].data.foreach_get('uv', uvd); uvd = uvd.reshape(-1, 2)
        cnt = 0; fuv = {}
        for p_ in me.polygons:
            if not fm[p_.index]: continue
            lt = list(range(p_.loop_start, p_.loop_start + p_.loop_total)); vv = list(p_.vertices)
            for k in range(1, len(lt) - 1):
                ids = [0, k, k + 1]; tri = uvd[[lt[i] for i in ids]] * [Wd, Hd]; P3 = verts[[vv[i] for i in ids]]
                x0_, y0_ = np.floor(tri.min(0)).astype(int); x1_, y1_ = np.ceil(tri.max(0)).astype(int)
                xs, ys = np.meshgrid(np.arange(x0_, x1_ + 1), np.arange(y0_, y1_ + 1)); q = np.stack([xs.ravel() + 0.5, ys.ravel() + 0.5], 1)
                v0_ = tri[1] - tri[0]; v1_ = tri[2] - tri[0]; v2_ = q - tri[0]; den = v0_[0] * v1_[1] - v1_[0] * v0_[1]
                if abs(den) < 1e-12 or abs(den) > 2 * 600: continue     # degenerate or giant UV triangle (filled faces): skip
                b1 = (v2_[:, 0] * v1_[1] - v1_[0] * v2_[:, 1]) / den; b2 = (v0_[0] * v2_[:, 1] - v2_[:, 0] * v0_[1]) / den
                ok = (b1 >= -0.02) & (b2 >= -0.02) & (b1 + b2 <= 1.02)
                X = P3[0] * (1 - b1 - b2)[:, None] + P3[1] * b1[:, None] + P3[2] * b2[:, None]; X[:, 1] = 2 * y0 - X[:, 1]
                for (xx, yy), Xq in zip(np.stack([xs.ravel(), ys.ravel()], 1)[ok], X[ok]):
                    if not (0 <= yy < Hd and 0 <= xx < Wd): continue
                    loc, nrm_, fi, dist = bvh.find_nearest(Vector(Xq))
                    if fi is None or dist > 0.006: continue
                    if fi not in fuv:
                        pf = me.polygons[fi]; fuv[fi] = (np.array([verts[i] for i in pf.vertices]), uvd[pf.loop_start:pf.loop_start + pf.loop_total])
                    pv_, uu_ = fuv[fi]; j = int(np.argmin(((pv_ - np.array(loc)) ** 2).sum(1))); su = uu_[j]
                    px[yy, xx, :3] = orig[min(max(int(su[1] * Hd), 0), Hd - 1), min(max(int(su[0] * Wd), 0), Wd - 1), :3]; cnt += 1
        log('glasses: lens-skin texels mirrored', cnt)
    img.pixels.foreach_set(px.ravel()); img.update(); img.pack()

# ---------------- IK arms + poles + palm grip sockets ----------------
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); eb = arm.data.edit_bones
for s in ('L', 'R'):
    h = eb[nm('Hand', s)]; m1 = eb[nm('HandMiddle1', s)]; i1 = eb[nm('HandIndex1', s)]; p1 = eb[nm('HandPinky1', s)]
    palm = h.head.lerp(m1.head, 0.62)
    nrm = (i1.head - p1.head).cross(m1.head - h.head).normalized()
    if (nrm.y * (1 if s == 'L' else -1)) > 0: nrm = -nrm          # palm faces the body in the A-pose rest
    g = eb.new('Grip' + s); g.head = palm + nrm * 0.012; g.tail = g.head + (m1.head - h.head).normalized() * 0.05
    g.parent = h; g.use_deform = False; g.align_roll(nrm)
bpy.ops.object.mode_set(mode='OBJECT')
T_ = {}
for s, S_ in (('L', 'Left'), ('R', 'Right')):
    hb = arm.data.bones[nm('Hand', s)]; fb = arm.data.bones[nm('ForeArm', s)]
    tgt = bpy.data.objects.new('%s_IK_%s' % (P, s), None); tgt.empty_display_type = 'ARROWS'; tgt.empty_display_size = 0.06; col.objects.link(tgt)
    tgt.matrix_world = arm.matrix_world @ hb.matrix_local
    pole = bpy.data.objects.new('%s_Pole_%s' % (P, s), None); pole.empty_display_size = 0.05; col.objects.link(pole)
    pole.location = arm.matrix_world @ (fb.head_local + Vector((-0.35, 0, 0)))
    tgt.parent = arm; tgt.matrix_parent_inverse = arm.matrix_world.inverted(); pole.parent = arm; pole.matrix_parent_inverse = arm.matrix_world.inverted()
    fa = arm.pose.bones[nm('ForeArm', s)]
    ik = fa.constraints.new('IK'); ik.name = 'IK'; ik.target = tgt; ik.pole_target = pole; ik.chain_count = 2; ik.use_tail = True; ik.influence = 0.0
    ik.pole_angle = math.radians(cfg.get('pole_angle', 0))
    cr = arm.pose.bones[nm('Hand', s)].constraints.new('COPY_ROTATION'); cr.name = 'HandRot'; cr.target = tgt; cr.influence = 0.0
    # elbow must be able to straighten (A-pose rest is bent): free the IK limits
    fa.use_ik_limit_x = fa.use_ik_limit_y = fa.use_ik_limit_z = False
log('IK targets, poles, grip sockets added')
PRESETS = {'relaxed': (12, 14, 10, 8, (10, 5, 5)), 'fist': (80, 95, 70, 85, (25, 30, 25)), 'pinch': (45, 40, 25, 60, (30, 25, 20)),
           'cup': (30, 30, 20, 25, (20, 10, 10)), 'flat': (4, 4, 2, 2, (5, 0, 0)), 'thumbpress': (55, 60, 40, 60, (5, 0, 0)),
           'point': (0, 0, 0, 75, (20, 20, 10)), 'wrap_grip': (60, 70, 50, 65, (35, 25, 20))}
arm['finger_presets'] = json.dumps(PRESETS)
TOOLS = '''"""cast_nl rig tools (paste-run or import). Finger grips use the C27 convention: curl = negative local X.
grip(rig, 'R', 'fist', frame=None)   presets: %s
ik(rig, 'L', on=1.0, frame=None)     IK target/pole empties: <P>_IK_L/R, <P>_Pole_L/R (influence 0 by default)
Props: Child Of the GripL / GripR bone (palm socket, 12 mm off the palm), no offset gap."""
import bpy, json, math
from mathutils import Euler
P_ = 'mixamorig:'
def grip(rig, side, preset, frame=None):
    c = json.loads(rig['finger_presets'])[preset]; S = 'Right' if side == 'R' else 'Left'
    base, mid, tip, others, th = c
    for k, fn in enumerate(['Index', 'Middle', 'Ring', 'Pinky']):
        a = (base, mid, tip)
        if preset in ('pinch', 'point') and fn != 'Index': a = (others, others * 0.9, others * 0.6)
        for j in range(3):
            pb = rig.pose.bones[P_ + S + 'Hand' + fn + str(j + 1)]; pb.rotation_mode = 'QUATERNION'
            spread = (k - 1.5) * (3 if preset == 'flat' else 0)
            pb.rotation_quaternion = Euler((math.radians(-a[j]), 0, math.radians(spread) if j == 0 else 0), 'XYZ').to_quaternion()
            if frame is not None: pb.keyframe_insert('rotation_quaternion', frame=frame)
    for j in range(3):
        pb = rig.pose.bones[P_ + S + 'HandThumb' + str(j + 1)]; pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Euler((math.radians(-th[j]), 0, 0), 'XYZ').to_quaternion()
        if frame is not None: pb.keyframe_insert('rotation_quaternion', frame=frame)
def ik(rig, side, on=1.0, frame=None):
    S = 'Right' if side == 'R' else 'Left'
    for bn, cn in (('ForeArm', 'IK'), ('Hand', 'HandRot')):
        c = rig.pose.bones[P_ + S + bn].constraints[cn]; c.influence = on
        if frame is not None: c.keyframe_insert('influence', frame=frame)
''' % ', '.join(PRESETS)
tx = bpy.data.texts.new('cast_nl_rig_tools.py'); tx.write(TOOLS)
# finger template provenance
arm['finger_template'] = 'main_s3_joints.json (cast v2 main hand) snapped to this hand: Tripo HD fingers are fused'
arm['rig_notes'] = arm.get('rig_notes', '') + ' | cast_nl: sleeves un-fused below the armpit, sleeve tube skinning, IK_L/R + Pole_L/R empties (influence 0), GripL/GripR palm sockets, finger presets in rig["finger_presets"], helpers in text cast_nl_rig_tools.py.'
for o in list(bpy.data.objects):
    if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
log('saved', OUT)
