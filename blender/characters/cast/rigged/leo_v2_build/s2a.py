"""Stage 2: neutral-face mirror projection, new UVs, bake textures from the 2.5M source.
Inputs: s1.blend (Leo_HI = welded 2.5M source, Leo_Body = 125k decimated). Output: s2.blend + textures dir.
"""
import bpy, sys, os, time, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT, TEXDIR = a[0], a[1], a[2]
RES_C = int(a[3]) if len(a) > 3 else 4096
os.makedirs(TEXDIR, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
hi = bpy.data.objects['Leo_HI']; lo = bpy.data.objects['Leo_Body']; arm = bpy.data.objects['Leo_Rig']
for m in list(lo.modifiers) + list(hi.modifiers):
    if m.type == 'ARMATURE': m.show_viewport = False; m.show_render = False
Y0 = 0.002
ZB = 0.893  # band boundary: above -> mirror his LEFT (+Y) side onto right; below -> mirror his RIGHT (-Y) side onto left
T = time.time()
def log(*x): print('[s2 %.0fs]' % (time.time() - T), *x, flush=True)

def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)


# ---------- 0. straighten the head (turned 9 deg / tilted 8 deg in the Tripo rest) ----------
from mathutils import Matrix
YAW, ROLL = math.radians(9.0), math.radians(8.0)
Rsym = Matrix.Rotation(YAW, 3, 'Z') @ Matrix.Rotation(ROLL, 3, 'X')
Rfix = Rsym.inverted()
ax, ang = Rfix.to_quaternion().to_axis_angle()
PIV = np.array(arm.data.bones['Head'].head_local)
C0 = np.array([0, 0.0015, 0.89])
def straighten(obj):
    m = obj.data; n = len(m.vertices)
    c = np.empty(n * 3); m.vertices.foreach_get('co', c); c = c.reshape(-1, 3)
    g = obj.vertex_groups['Head'].index
    wv = np.zeros(n)
    for v in m.vertices:
        for ge in v.groups:
            if ge.group == g: wv[v.index] = ge.weight
    k = np.array(ax); d = c - PIV
    th = ang * wv
    cos, sin = np.cos(th)[:, None], np.sin(th)[:, None]
    d2 = d * cos + np.cross(k, d) * sin + np.outer(d @ k, k) * (1 - cos)
    m.vertices.foreach_set('co', (PIV + d2).ravel()); m.update()
    return int((wv > 0).sum())
log('straighten hi', straighten(hi), 'lo', straighten(lo))
Y0 = float((PIV + np.array(Rfix @ Vector(C0 - PIV)))[1])
log('new mirror plane y0', Y0)
def ridge_smooth(obj, thr=0.35, rings=3, iters=12, log=print):
    me=obj.data; n=len(me.vertices)
    co=np.empty(n*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    ed=np.empty(len(me.edges)*2,np.int64); me.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2)
    deg=np.bincount(ed.ravel(),minlength=n).astype(float)
    def lap(c):
        s=np.zeros((n,3)); np.add.at(s,ed[:,0],c[ed[:,1]]); np.add.at(s,ed[:,1],c[ed[:,0]])
        return s/np.maximum(deg,1)[:,None]-c
    el=np.linalg.norm(co[ed[:,0]]-co[ed[:,1]],axis=1)
    ml=np.zeros(n); np.add.at(ml,ed[:,0],el); np.add.at(ml,ed[:,1],el); ml/=np.maximum(deg,1)
    L=lap(co); r=np.linalg.norm(L,axis=1)/np.maximum(ml,1e-9)
    region=(np.abs(co[:,1])>0.095)&(co[:,2]>0.455)&(co[:,2]<0.66)
    strong=region&(r>0.55)
    m=region&(r>thr)
    log('ridge seeds',int(m.sum()),'region',int(region.sum()), 'r pctl', np.percentile(r[region],[50,90,99]))
    for _ in range(rings):
        nb=m[ed[:,0]]|m[ed[:,1]]; m[ed[nb].ravel()]=True
    m&=region
    w=m.astype(float)
    for _ in range(2):  # soften mask edge
        s=np.zeros(n); np.add.at(s,ed[:,0],w[ed[:,1]]); np.add.at(s,ed[:,1],w[ed[:,0]]); w=np.maximum(w, 0.5*s/np.maximum(deg,1))
    c=co.copy()
    for i in range(iters):
        c=c+0.5*w[:,None]*lap(c)
        c=c-0.53*w[:,None]*lap(c)   # Taubin anti-shrink
    me.vertices.foreach_set('co',c.ravel()); me.update()
    log('ridge smoothed verts',int((w>0).sum()))
    for _ in range(4):
        nb=strong[ed[:,0]]|strong[ed[:,1]]; strong[ed[nb].ravel()]=True
    return strong&region

RIDGE_HI = ridge_smooth(hi, iters=25, log=log); ridge_smooth(lo, iters=25, log=log)
# ---------- 1. white-fringe repair on the source (per-vertex colour fill over mesh adjacency) ----------
me = hi.data
nv = len(me.vertices)
img = next(i for i in bpy.data.images if 'basecolor' in i.name)
W_, H_ = img.size
px = np.empty(W_ * H_ * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(H_, W_, 4)[:, :, :3]  # row0 = bottom
uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
lv = np.empty(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', lv)
xi = np.clip((uv[:, 0] % 1) * W_, 0, W_ - 1).astype(int); yi = np.clip((uv[:, 1] % 1) * H_, 0, H_ - 1).astype(int)
lc = px[yi, xi]
vc = np.zeros((nv, 3)); cnt = np.zeros(nv)
np.add.at(vc, lv, lc); np.add.at(cnt, lv, 1); vc /= np.maximum(cnt, 1)[:, None]
lw = (lc.min(1) > 205 / 255) & ((lc.max(1) - lc.min(1)) < 35 / 255)
white = np.zeros(nv, bool); white[lv[lw]] = True
co = np.empty(nv * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
# arm skin segmentation from the arm-chain weights (keeps trousers/shirt out)
armw = np.zeros(nv)
armg = {g.index for g in hi.vertex_groups if any(k in g.name for k in ('Upperarm', 'Forearm', 'Hand', 'Thumb', 'Index', 'Mid', 'Ring', 'Pinky', 'Elbow'))}
for v in me.vertices:
    for ge in v.groups:
        if ge.group in armg: armw[v.index] += ge.weight
V = vc.max(1)
sat = (vc.max(1) - vc.min(1)) / np.maximum(V, 1e-3)
navy = (vc[:, 2] > 0.95 * vc[:, 0]) & (V < 0.5)
skin = (armw > 0.5) & ~navy
pale = (vc[:, 2] > 0.68 * vc[:, 0]) | ((sat < 0.28) & (V > 0.8)) | (V > 0.86)
dots = V < 0.30
bad_arm = skin & (pale | dots | RIDGE_HI)
log('arm skin verts', int(skin.sum()), 'bad', int(bad_arm.sum()))
eyes = [arm.data.bones['L_Eye'].head_local, arm.data.bones['R_Eye'].head_local]
keep = co[:, 2] < 0.065
for e in eyes:
    keep |= np.linalg.norm(co - np.array(e) - np.array([0.0, 0, -0.006]), axis=1) < 0.017
white &= ~keep & ~skin
ed = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
def dilate(m, k):
    m = m.copy()
    for _ in range(k):
        nb = m[ed[:, 0]] | m[ed[:, 1]]; m[ed[nb].ravel()] = True
    return m
white = dilate(white, 2) & ~keep & ~skin
bad_arm = dilate(bad_arm, 2) & skin
log('white verts', white.sum())
def fill_from(good, src):
    f = src.copy(); known = good.copy()
    for it in range(300):
        s_ = np.zeros((nv, 3)); c_ = np.zeros(nv)
        k0 = known[ed[:, 0]]; k1 = known[ed[:, 1]]
        np.add.at(s_, ed[k1, 0], f[ed[k1, 1]]); np.add.at(c_, ed[k1, 0], 1)
        np.add.at(s_, ed[k0, 1], f[ed[k0, 0]]); np.add.at(c_, ed[k0, 1], 1)
        new_ = (~known) & (c_ > 0)
        if not new_.any(): break
        f[new_] = s_[new_] / c_[new_][:, None]; known |= new_
    return f
fill = fill_from(~(white | bad_arm), vc)
# smooth skin-tone field over arm skin only
S = fill.copy(); sk0 = skin[ed[:, 0]] & skin[ed[:, 1]]
e2 = ed[sk0]; dg2 = np.bincount(e2.ravel(), minlength=nv).astype(float)
for it in range(60):
    acc = np.zeros((nv, 3)); np.add.at(acc, e2[:, 0], S[e2[:, 1]]); np.add.at(acc, e2[:, 1], S[e2[:, 0]])
    has = dg2 > 0
    S[has] = 0.4 * S[has] + 0.6 * acc[has] / dg2[has][:, None]
handg = {g.index for g in hi.vertex_groups if any(k in g.name for k in ('Hand', 'Thumb', 'Index', 'Mid', 'Ring', 'Pinky'))}
handw = np.zeros(nv)
for v in me.vertices:
    for ge in v.groups:
        if ge.group in handg: handw[v.index] += ge.weight
gskin = np.median(S[skin & (handw < 0.2)], axis=0)
hb = np.clip(handw, 0, 1)[:, None] * 0.65
S = S * (1 - hb) + gskin[None, :] * hb
log('hand tone pulled to arm median', gskin)
armmask = skin.astype(float)
for _ in range(3):
    acc = np.zeros(nv); cc = np.zeros(nv); np.add.at(acc, ed[:, 0], armmask[ed[:, 1]]); np.add.at(acc, ed[:, 1], armmask[ed[:, 0]])
    np.add.at(cc, ed[:, 0], 1); np.add.at(cc, ed[:, 1], 1); armmask = 0.5 * armmask + 0.5 * acc / np.maximum(cc, 1)
armmask *= skin
mask = white.astype(np.float64)
def lin(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
fa = me.color_attributes.new('fixfill', 'FLOAT_COLOR', 'POINT')
fa.data.foreach_set('color', np.hstack([lin(fill), np.ones((nv, 1))]).astype(np.float32).ravel())
sa = me.color_attributes.new('armskin', 'FLOAT_COLOR', 'POINT')
sa.data.foreach_set('color', np.hstack([lin(S), np.ones((nv, 1))]).astype(np.float32).ravel())
ma = me.attributes.new('fixmask', 'FLOAT', 'POINT'); ma.data.foreach_set('value', mask.astype(np.float32))
am = me.attributes.new('armmask', 'FLOAT', 'POINT'); am.data.foreach_set('value', armmask.astype(np.float32))
ab = me.attributes.new('armbad', 'FLOAT', 'POINT'); ab.data.foreach_set('value', bad_arm.astype(np.float32))

# bake material on the source: Emission(colour or rm) + Principled(normal) switchable
src_mat = hi.data.materials[0]
nt = src_mat.node_tree
texC = next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and 'basecolor' in n.image.name)
texRM = next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and '_rm' in n.image.name)
out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
def A(name, col=False):
    x = nt.nodes.new('ShaderNodeAttribute'); x.attribute_name = name; return x.outputs['Color' if col else 'Fac']
def M(op, a_, b_=None, clamp=False):
    x = nt.nodes.new('ShaderNodeMath'); x.operation = op; x.use_clamp = clamp
    if isinstance(a_, float): x.inputs[0].default_value = a_
    else: nt.links.new(a_, x.inputs[0])
    if b_ is not None:
        if isinstance(b_, float): x.inputs[1].default_value = b_
        else: nt.links.new(b_, x.inputs[1])
    return x.outputs[0]
mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
nt.links.new(A('fixmask'), mix.inputs['Factor'])
nt.links.new(texC.outputs['Color'], mix.inputs[6]); nt.links.new(A('fixfill', True), mix.inputs[7])
bwT = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(texC.outputs['Color'], bwT.inputs[0])
Sc = A('armskin', True)
bwS = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(Sc, bwS.inputs[0])
ratio = M('MINIMUM', M('MAXIMUM', M('DIVIDE', bwT.outputs[0], M('MAXIMUM', bwS.outputs[0], 0.001)), 0.88), 1.10)
bad = A('armbad')
ratio = M('ADD', M('MULTIPLY', ratio, M('SUBTRACT', 1.0, bad)), bad)
scl = nt.nodes.new('ShaderNodeVectorMath'); scl.operation = 'SCALE'
nt.links.new(Sc, scl.inputs[0]); nt.links.new(ratio, scl.inputs['Scale'])
fin = nt.nodes.new('ShaderNodeMix'); fin.data_type = 'RGBA'; fin.name = 'FINALCOL'
nt.links.new(A('armmask'), fin.inputs['Factor'])
nt.links.new(mix.outputs[2], fin.inputs[6]); nt.links.new(scl.outputs[0], fin.inputs[7])
emi = nt.nodes.new('ShaderNodeEmission')
def src_mode(mode):
    for l in list(out.inputs['Surface'].links): nt.links.remove(l)
    for l in list(emi.inputs['Color'].links): nt.links.remove(l)
    if mode == 'color':
        nt.links.new(fin.outputs[2], emi.inputs['Color']); nt.links.new(emi.outputs[0], out.inputs['Surface'])
    elif mode == 'rm':
        nt.links.new(texRM.outputs['Color'], emi.inputs['Color']); nt.links.new(emi.outputs[0], out.inputs['Surface'])
    else:
        nt.links.new(bsdf.outputs[0], out.inputs['Surface'])

# ---------- 2. mirrored source (face only) ----------
mi = hi.copy(); mi.data = hi.data.copy(); mi.name = 'BAKE_mirror'; sc.collection.objects.link(mi)
mme = mi.data
mco = co.copy(); mco[:, 1] = 2 * Y0 - mco[:, 1]
mme.vertices.foreach_set('co', mco.ravel())
keepf = (mco[:, 2] > 0.80) & (mco[:, 0] > -0.03) & (np.abs(mco[:, 1] - Y0) < 0.06)
import bmesh
bm = bmesh.new(); bm.from_mesh(mme); bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keepf[v.index]], context='VERTS')
bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
bm.to_mesh(mme); bm.free()
mme.update()
log('mirror faces', len(mme.polygons))
bvh_m = BVHTree.FromObject(mi, bpy.context.evaluated_depsgraph_get())
# sanity: normals of mirror point outward at nose tip
loc, nrm, idx, dist = bvh_m.ray_cast(Vector((0.2, Y0, 0.882)), Vector((-1, 0, 0)))
log('mirror nose hit', loc, nrm)

# ---------- 3. project low face onto mirrored surface ----------
lme = lo.data; nl = len(lme.vertices)
lco = np.empty(nl * 3); lme.vertices.foreach_get('co', lco); lco = lco.reshape(-1, 3)
dy = lco[:, 1] - Y0
wreg = ss(0.042, 0.034, np.abs(dy)) * ss(0.0, 0.008, lco[:, 0]) * ss(0.826, 0.836, lco[:, 2]) * ss(0.944, 0.934, lco[:, 2])
up = ss(ZB - 0.003, ZB + 0.003, lco[:, 2])
wband = np.where(dy < 0, up, 1 - up)
# smooth transition across the midline (both sides agree there anyway)
wband = np.where(np.abs(dy) < 0.002, wband * ss(0, 0.002, np.abs(dy)) + 0.5 * (1 - ss(0, 0.002, np.abs(dy))), wband)
w = wreg * wband
moved = 0; maxd = 0
for i in np.nonzero(w > 1e-3)[0]:
    v = Vector(lco[i]); hit = bvh_m.find_nearest(v, 0.012)
    if hit[0] is None: continue
    d = (hit[0] - v)
    lco[i] = np.array(v + d * float(w[i])); moved += 1; maxd = max(maxd, d.length * w[i])
lme.vertices.foreach_set('co', lco.ravel()); lme.update()
log('projected verts', moved, 'max move', maxd)
fw = lme.attributes.new('face_mirror_w', 'FLOAT', 'POINT'); fw.data.foreach_set('value', w.astype(np.float32))

bpy.ops.wm.save_as_mainfile(filepath=OUT)
log('saved A')
