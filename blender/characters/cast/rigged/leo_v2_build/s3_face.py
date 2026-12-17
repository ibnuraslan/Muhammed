"""Stage 3: neutral face basis, real eyes (cut + eyeballs + eye bones), mouth slit + interior, shape keys."""
import bpy, bmesh, sys, os, json, math, time, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT, FEAT = a[0], a[1], a[2]
bpy.ops.wm.open_mainfile(filepath=SRC)
T = time.time()
def log(*x): print('[s3 %.0fs]' % (time.time() - T), *x, flush=True)
sc = bpy.context.scene
lo = bpy.data.objects['Leo_Body']; arm = bpy.data.objects['Leo_Rig']; me = lo.data
for nm in ('Leo_HI',):
    if nm in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[nm])
Y0 = 0.004555
feat = json.load(open(FEAT))
img = next(i for i in bpy.data.images if i.name.startswith('Leo_color'))
W_, H_ = img.size; px = np.empty(W_ * H_ * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(H_, W_, 4)
bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv['LeoUV']
dark = []
for f in bm.faces:
    c = f.calc_center_median()
    if c.z < 0.922 or c.x < 0.0 or abs(c.y - Y0) > 0.045: continue
    uvc = sum((l[uvl].uv for l in f.loops), Vector((0, 0))) / len(f.loops)
    col = px[min(int(uvc.y * H_), H_ - 1), min(int(uvc.x * W_), W_ - 1), :3]
    if col.mean() < 0.035: dark.append(f)
log('dark hair faces', len(dark))
grow = set(dark)
for f in dark:
    for e in f.edges:
        for g in e.link_faces:
            if g not in grow:
                cc = g.calc_center_median(); uvc = sum((l[uvl].uv for l in g.loops), Vector((0, 0))) / len(g.loops)
                if px[min(int(uvc.y * H_), H_ - 1), min(int(uvc.x * W_), W_ - 1), :3].mean() < 0.07: grow.add(g)
from collections import deque
fixed = 0
for f in grow:
    q = deque([f]); seen_ = {f}; src = None
    while q and src is None:
        g = q.popleft()
        for e in g.edges:
            for h in e.link_faces:
                if h in seen_: continue
                seen_.add(h)
                if h not in grow: src = h; break
                q.append(h)
            if src: break
    if src is None: continue
    uvc = sum((l[uvl].uv for l in src.loops), Vector((0, 0))) / len(src.loops)
    for l in f.loops: l[uvl].uv = uvc
    fixed += 1
nb_ = fixed
log('hair faces recoloured', nb_)
bm.to_mesh(me); bm.free(); me.update()
# --- recolour dark/bright outlier faces on the arms and hands (bake specks from the Tripo ridge pits)
def recolour_outliers(region, lo_ratio, hi_ratio, rings=2):
    bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv['LeoUV']; bm.faces.ensure_lookup_table()
    cols = {}
    def fcol(f):
        if f not in cols:
            uvc = sum((l[uvl].uv for l in f.loops), Vector((0, 0))) / len(f.loops)
            cols[f] = px[min(int(uvc.y * H_), H_ - 1), min(int(uvc.x * W_), W_ - 1), :3].mean()
        return cols[f]
    out = []
    for f in bm.faces:
        c = f.calc_center_median()
        if not region(c): continue
        ring = {f}; front_ = {f}
        for _ in range(rings):
            front_ = {g for h in front_ for e in h.edges for g in e.link_faces} - ring; ring |= front_
        nb = [fcol(g) for g in ring if g is not f]
        if not nb: continue
        med = float(np.median(nb)); v = fcol(f)
        if v < lo_ratio * med or v > hi_ratio * med: out.append(f)
    bad = set(out); fixed = 0
    for f in out:
        srcs = [g for e in f.edges for g in e.link_faces if g not in bad]
        if not srcs: continue
        src = max(srcs, key=lambda g: g.calc_area())
        uvc = sum((l[uvl].uv for l in src.loops), Vector((0, 0))) / len(src.loops)
        for l in f.loops: l[uvl].uv = uvc
        fixed += 1
    bm.to_mesh(me); bm.free(); me.update()
    return fixed
nA = recolour_outliers(lambda c: abs(c.y - Y0) > 0.095 and 0.50 < c.z < 0.67, 0.72, 1.45)
nH = recolour_outliers(lambda c: abs(c.y - Y0) > 0.10 and 0.36 < c.z <= 0.50, 0.55, 1.6)
log('outlier faces recoloured arms', nA, 'hands', nH)
# --- bake misses: faces that are pure black at every sample -> take the UV of the nearest good face (BFS)
from collections import deque
bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv['LeoUV']
def samples(f):
    uvs = [l[uvl].uv.copy() for l in f.loops]
    pts = uvs + [(uvs[i] + uvs[(i + 1) % len(uvs)]) / 2 for i in range(len(uvs))] + [sum(uvs, Vector((0, 0))) / len(uvs)]
    return [px[min(max(int(p.y * H_), 0), H_ - 1), min(max(int(p.x * W_), 0), W_ - 1), :3].mean() for p in pts]
black = set(f for f in bm.faces if max(samples(f)) < 0.015)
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
log('pure-black (bake miss) faces fixed', len(src_of), 'of', len(black))
# --- armpits: stretched dark crease / skin blotch on the shirt -> shirt navy
bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv['LeoUV']
def fc(f):
    uvc = sum((l[uvl].uv for l in f.loops), Vector((0, 0))) / len(f.loops)
    return px[min(int(uvc.y * H_), H_ - 1), min(int(uvc.x * W_), W_ - 1), :3]
shirt = [fc(f) for f in bm.faces if 0.62 < f.calc_center_median().z < 0.78 and abs(f.calc_center_median().y - Y0) < 0.06 and f.calc_center_median().x > 0.02]
shirt = np.array([c for c in shirt if c[2] > c[0]])
navy_l = float(np.median(shirt.mean(1))); log('shirt navy lum', navy_l)
badp = set()
for f in bm.faces:
    c = f.calc_center_median()
    for sg in (1, -1):
        if (Vector((c.x, c.y, c.z)) - Vector((-0.025, Y0 + sg * 0.085, 0.705))).length < 0.032:
            col = fc(f)
            if col.mean() < 0.6 * navy_l or col[0] > col[2] * 1.05: badp.add(f)
src2 = {}; q = deque()
for f in badp:
    for e in f.edges:
        for g in e.link_faces:
            if g not in badp and f not in src2: src2[f] = g; q.append(f)
while q:
    f = q.popleft()
    for e in f.edges:
        for g in e.link_faces:
            if g in badp and g not in src2: src2[g] = src2[f]; q.append(g)
for f, g in src2.items():
    uvc = sum((l[uvl].uv for l in g.loops), Vector((0, 0))) / len(g.loops)
    for l in f.loops: l[uvl].uv = uvc
bm.to_mesh(me); bm.free(); me.update()
log('armpit faces recoloured', len(src2))

def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def getco():
    c = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', c); return c.reshape(-1, 3)
def setco(c):
    me.vertices.foreach_set('co', c.ravel()); me.update()

# ---------------- eye geometry model (his left eye measured; right eye mirrored) ----------------
EYE_IN, EYE_W = 0.0120, 0.0106          # |dy| of inner corner, width
Z_IN, Z_OUT, H_TOP, H_BOT = 0.9078, 0.9082, 0.0031, 0.0021
def almond(adyv):
    u = np.clip((adyv - EYE_IN) / EYE_W, 0, 1)
    zc = Z_IN + (Z_OUT - Z_IN) * u
    s = np.sin(np.pi * u)
    return u, zc + H_TOP * s ** 0.75, zc - H_BOT * s ** 0.9
EYE_DY = EYE_IN + EYE_W / 2
EYEZ = 0.9083
R_EYE = 0.0064

# ---------------- 0b. mesh surgery: sleeve hems + right hand ----------------
import os as _os; sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from s3_surgery import sleeve_hem_cut, mirror_left_hand_to_right
mirror_left_hand_to_right(me, arm, [g.name for g in lo.vertex_groups], log, px)
sleeve_hem_cut(me, arm, px, log, [g.name for g in lo.vertex_groups])
# ---------------- 1. neutral basis edits ----------------
co = getco()
dy = co[:, 1] - Y0; ady = np.abs(dy); front = ss(0.0, 0.012, co[:, 0])
# mouth corners down (remove the baked smile lift)
LIP = np.array([(y, z) for y, z, c in feat['lip']])
lip_y, lip_z = LIP[:, 0], LIP[:, 1]
CORN_DY = 0.0100
corner_z = float(np.interp(Y0 + CORN_DY, lip_y, lip_z)); centre_z = float(np.interp(Y0, lip_y, lip_z))
log('lip corner z', corner_z, 'centre z', centre_z)
def corner_field(y, z, amt, rad=0.0050):
    d = np.zeros_like(y)
    for s in (-1, 1):
        dd = np.hypot(y - (Y0 + s * CORN_DY), z - corner_z)
        d = d + amt * np.exp(-(dd / rad) ** 2)
    return d
DROP = -(corner_z - centre_z) * 1.25 - 0.0008
co[:, 2] += corner_field(co[:, 1], co[:, 2], DROP, 0.0062) * front
lip_z = lip_z + corner_field(lip_y, lip_z, DROP, 0.0062)
# soften the baked smile creases running up from the mouth corners
edn = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get('vertices', edn); edn = edn.reshape(-1, 2)
nn_ = len(co); degn = np.bincount(edn.ravel(), minlength=nn_).astype(float)
cw = np.zeros(nn_)
for sgn in (-1, 1):
    dd = np.hypot((co[:, 1] - (Y0 + sgn * (CORN_DY + 0.0025))) / 1.0, (co[:, 2] - (corner_z + 0.0030)) / 1.3)
    cw = np.maximum(cw, np.exp(-(dd / 0.0060) ** 2))
lipline = np.interp(co[:, 1], lip_y, lip_z)
cw *= front * ss(0.0008, 0.0022, np.abs(co[:, 2] - lipline))
def lapn(c):
    s_ = np.zeros((nn_, 3)); np.add.at(s_, edn[:, 0], c[edn[:, 1]]); np.add.at(s_, edn[:, 1], c[edn[:, 0]]); return s_ / np.maximum(degn, 1)[:, None] - c
for _ in range(25):
    co = co + 0.6 * cw[:, None] * lapn(co); co = co - 0.62 * cw[:, None] * lapn(co)
log('smile creases softened, verts', int((cw > 0.05).sum()))
# brows: raise inner ends, settle the outer arch (removes the scowl)
u, ztop, zbot = almond(ady)
band = ss(ztop + 0.0012, ztop + 0.0035, co[:, 2]) * ss(0.927, 0.921, co[:, 2]) * front
inner = np.exp(-((ady - 0.008) / 0.0055) ** 2)
outer = np.exp(-((ady - 0.0215) / 0.006) ** 2)
co[:, 2] += band * (0.0019 * inner - 0.0006 * outer)
setco(co)
log('neutral edits done; corner drop', DROP)

# ---------------- 2. eye openings ----------------
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
dl = bm.verts.layers.deform.active
cut = []
for v in bm.verts:
    x, y, z = v.co
    if x < 0.015 or z < 0.900 or z > 0.916: continue
    av = abs(y - Y0)
    if av < EYE_IN or av > EYE_IN + EYE_W: continue
    uu, zt, zb = almond(np.array([av]))
    if zb[0] < z < zt[0]: cut.append(v)
log('eye verts cut', len(cut))
bmesh.ops.delete(bm, geom=cut, context='VERTS')
bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table()
eyes = {}
for side, sgn in (('L', 1), ('R', -1)):
    ey = Y0 + sgn * EYE_DY
    rim_e = [e for e in bm.edges if e.is_boundary and all(abs(w.co.y - ey) < 0.009 and abs(w.co.z - EYEZ) < 0.007 and w.co.x > 0.01 for w in e.verts)]
    rim_v = list({w for e in rim_e for w in e.verts})
    xs = []
    for w in rim_v:
        dyz = math.hypot(w.co.y - ey, w.co.z - EYEZ); rr = R_EYE + 0.0003
        if dyz < rr: xs.append(w.co.x - math.sqrt(rr * rr - dyz * dyz))
    xc = float(np.median(xs))
    c = Vector((xc, ey, EYEZ)); eyes[side] = c
    log('eye', side, 'rim verts', len(rim_v), 'centre', tuple(round(t, 4) for t in c), 'cornea x', round(xc + R_EYE, 4))
    ext = bmesh.ops.extrude_edge_only(bm, edges=rim_e)
    for w in [g for g in ext['geom'] if isinstance(g, bmesh.types.BMVert)]:
        d = (w.co - c); w.co = c + d.normalized() * (R_EYE - 0.0005)
bm.to_mesh(me); bm.free(); me.update()

# ---------------- 3. eyeballs + eye bones ----------------
def eye_material():
    m = bpy.data.materials.get('Leo_Eye') or bpy.data.materials.new('Leo_Eye'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    g2 = nt.nodes.new('ShaderNodeVectorMath'); g2.operation = 'MULTIPLY_ADD'
    g2.inputs[1].default_value = (2, 2, 2); g2.inputs[2].default_value = (-1, -1, -1)
    nt.links.new(tc.outputs['Generated'], g2.inputs[0]); nt.links.new(g2.outputs[0], sep.inputs[0])
    # angle from gaze axis (+X local): r = sqrt(y^2+z^2)/R in object space
    vm = nt.nodes.new('ShaderNodeVectorMath'); vm.operation = 'LENGTH'
    cmb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(sep.outputs['Y'], cmb.inputs['Y']); nt.links.new(sep.outputs['Z'], cmb.inputs['Z'])
    nt.links.new(cmb.outputs[0], vm.inputs[0])
    div = nt.nodes.new('ShaderNodeMath'); div.operation = 'DIVIDE'; div.inputs[1].default_value = 1.0
    nt.links.new(vm.outputs['Value'], div.inputs[0])
    front = nt.nodes.new('ShaderNodeMath'); front.operation = 'GREATER_THAN'; front.inputs[1].default_value = 0.0
    nt.links.new(sep.outputs['X'], front.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); cr = ramp.color_ramp; cr.interpolation = 'B_SPLINE'
    stops = [(0.0, (0.003, 0.003, 0.003)), (0.21, (0.005, 0.004, 0.003)), (0.25, (0.11, 0.07, 0.025)), (0.36, (0.17, 0.21, 0.07)),
             (0.56, (0.13, 0.16, 0.06)), (0.62, (0.04, 0.04, 0.025)), (0.67, (0.62, 0.58, 0.54)), (0.86, (0.60, 0.55, 0.51)), (1.0, (0.50, 0.38, 0.35))]
    cr.elements[0].position, cr.elements[0].color = stops[0][0], (*stops[0][1], 1)
    cr.elements[1].position, cr.elements[1].color = stops[1][0], (*stops[1][1], 1)
    for pos, col in stops[2:]:
        e = cr.elements.new(pos); e.color = (*col, 1)
    nt.links.new(div.outputs[0], ramp.inputs['Fac'])
    back = nt.nodes.new('ShaderNodeMix'); back.data_type = 'RGBA'
    back.inputs[6].default_value = (0.55, 0.42, 0.40, 1)
    nt.links.new(front.outputs[0], back.inputs['Factor']); nt.links.new(ramp.outputs['Color'], back.inputs[7])
    nt.links.new(back.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.35
    p.inputs['Coat Weight'].default_value = 1.0; p.inputs['Coat Roughness'].default_value = 0.02; p.inputs['Coat IOR'].default_value = 1.38
    nt.links.new(p.outputs[0], o.inputs[0])
    return m
emat = eye_material()
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.data.edit_bones
for side in ('L', 'R'):
    b = eb[side + '_Eye']; c = eyes[side]
    b.head = c; b.tail = c + Vector((0.008, 0, 0)); b.roll = 0
bpy.ops.object.mode_set(mode='OBJECT')
for side in ('L', 'R'):
    c = eyes[side]
    mesh = bpy.data.meshes.new('Leo_Eye_' + side); bme = bmesh.new()
    bmesh.ops.create_uvsphere(bme, u_segments=48, v_segments=32, radius=R_EYE)
    bmesh.ops.rotate(bme, verts=bme.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, 'Y'))
    for f in bme.faces: f.smooth = True
    bme.to_mesh(mesh); bme.free()
    ob = bpy.data.objects.new('Leo_Eye_' + side, mesh); sc.collection.objects.link(ob)
    mesh.materials.append(emat)
    # bake the centre into the mesh so object coords stay centred while the object sits at the rig origin
    ob.location = c
    ob.parent = arm; ob.matrix_parent_inverse = Matrix.Identity(4)
    ob.location = c
    vg = ob.vertex_groups.new(name=side + '_Eye'); vg.add(list(range(len(mesh.vertices))), 1.0, 'REPLACE')
    md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = arm
log('eyeballs built')

# ---------------- 4. mouth slit ----------------
co = getco()
keep = (lip_y > Y0 - CORN_DY - 0.0005) & (lip_y < Y0 + CORN_DY + 0.0005)
LY, LZ = lip_y[keep], lip_z[keep]
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table()
def lz(y): return float(np.interp(y, LY, LZ))
cand = [v for v in bm.verts if v.co.x > 0.03 and abs(v.co.y - Y0) < CORN_DY + 0.002 and abs(v.co.z - lz(v.co.y)) < 0.003]
def nearest(y, z):
    return min(cand, key=lambda v: (v.co.y - y) ** 2 + (v.co.z - z) ** 2 - 0.0 * v.co.x)
vA = nearest(Y0 - CORN_DY, lz(Y0 - CORN_DY)); vB = nearest(Y0 + CORN_DY, lz(Y0 + CORN_DY))
import heapq
cs = set(cand)
dist = {vA: 0.0}; prev = {}; pq = [(0.0, id(vA), vA)]; done = set()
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
    pv, e = prev[v]; path_e.append(e); v = pv
log('lip path edges', len(path_e))
path_v = {w for e in path_e for w in e.verts}
bmesh.ops.split_edges(bm, edges=path_e)
bm.edges.ensure_lookup_table()
LAB = {}
slit = [e for e in bm.edges if e.is_boundary and abs(e.verts[0].co.y - Y0) < CORN_DY + 0.003 and abs(e.verts[0].co.z - lz(e.verts[0].co.y)) < 0.004]
log('slit boundary edges', len(slit))
sv = {w for e in slit for w in e.verts}
for v in sv:
    nb = [e.other_vert(v) for e in v.link_edges if not e.is_boundary]
    if not nb: LAB[v] = 3; continue
    mz = sum(w.co.z for w in nb) / len(nb)
    bdeg = sum(1 for e in v.link_edges if e.is_boundary)
    LAB[v] = 1 if mz < v.co.z else 2
for v in (vA, vB):
    for w in sv:
        if (w.co - v.co).length < 1e-7: LAB[w] = 3
ext = bmesh.ops.extrude_edge_only(bm, edges=slit)
newv = [g for g in ext['geom'] if isinstance(g, bmesh.types.BMVert)]
for w in newv:
    src = [e.other_vert(w) for e in w.link_edges if e.other_vert(w) in sv]
    LAB[w] = LAB.get(src[0], 0) if src else 0
for w in newv:
    adw = abs(w.co.y - Y0); dep = 0.0007 + 0.0017 * float(ss(CORN_DY + 0.0005, CORN_DY - 0.0045, np.array(adw)))
    w.co.x -= dep; w.co.z += (lz(w.co.y) - w.co.z) * 0.3
bm.verts.index_update()
labarr = np.zeros(len(bm.verts), np.int8)
for v, l in LAB.items(): labarr[v.index] = l
log('lip labels lower/upper/corner', int((labarr == 1).sum()), int((labarr == 2).sum()), int((labarr == 3).sum()))
bm.to_mesh(me); bm.free(); me.update()

# ---------------- 5. mouth interior objects ----------------
co = getco()
lipx = float(np.median(co[(np.abs(co[:, 1] - Y0) < 0.002) & (np.abs(co[:, 2] - centre_z) < 0.002) & (co[:, 0] > 0.03), 0]))
log('lip front x', lipx)
PIV = Vector((-0.012, Y0, 0.889))   # jaw hinge (in front of the ear, ~TMJ)
JAWMAX = math.radians(16)
def make_obj(name, bme, color, rough=0.5):
    mesh = bpy.data.meshes.new(name); bme.to_mesh(mesh); bme.free()
    ob = bpy.data.objects.new(name, mesh); sc.collection.objects.link(ob); ob.parent = arm
    mat = bpy.data.materials.new(name + '_mat'); mat.use_nodes = True
    pp = mat.node_tree.nodes['Principled BSDF']; pp.inputs['Base Color'].default_value = (*color, 1); pp.inputs['Roughness'].default_value = rough
    mesh.materials.append(mat)
    for f in mesh.polygons: f.use_smooth = True
    vg = ob.vertex_groups.new(name='Head'); vg.add(list(range(len(mesh.vertices))), 1.0, 'REPLACE')
    md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = arm
    return ob
dg = bpy.context.evaluated_depsgraph_get()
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
def fit(build, name):
    for it in range(25):
        bme, scale = build(it)
        out_n = sum(1 for v in bme.verts if not inside(v.co))
        if out_n == 0: break
        bme.free()
    log('fit', name, 'iter', it, 'outside verts', out_n)
    return bme
def bag_b(it):
    f = 0.96 ** it
    bme = bmesh.new(); bmesh.ops.create_uvsphere(bme, u_segments=32, v_segments=16, radius=1.0)
    bmesh.ops.scale(bme, vec=(0.0110 * f, 0.0092 * f, 0.0085 * f), verts=bme.verts)
    bmesh.ops.translate(bme, vec=(lipx - 0.0175 - 0.0004 * it, Y0, centre_z - 0.0020), verts=bme.verts)
    return bme, f
bag = make_obj('Leo_MouthBag', fit(bag_b, 'bag'), (0.09, 0.015, 0.015), 0.6)
def teeth_b(zoff):
    def b(it):
        f = 0.96 ** it; bme = bmesh.new(); rows = []
        for i in range(17):
            t = -1 + 2 * i / 16; ang = t * math.radians(70)
            rr = 0.0080 * f
            x = lipx - 0.0055 - 0.0003 * it - rr * (1 - math.cos(ang)); y = Y0 + rr * math.sin(ang)
            rows.append([bme.verts.new((x, y, centre_z + zoff + dz)) for dz in (-0.0016, 0.0016)])
        for i in range(16):
            bme.faces.new((rows[i][0], rows[i + 1][0], rows[i + 1][1], rows[i][1]))
        bmesh.ops.solidify(bme, geom=bme.faces[:], thickness=0.0011)
        return bme, f
    return b
tU = make_obj('Leo_TeethUpper', fit(teeth_b(0.0011), 'teethU'), (0.80, 0.77, 0.70), 0.25)
tL = make_obj('Leo_TeethLower', fit(teeth_b(-0.0020), 'teethL'), (0.80, 0.77, 0.70), 0.25)
def tongue_b(it):
    f = 0.96 ** it
    bme = bmesh.new(); bmesh.ops.create_uvsphere(bme, u_segments=24, v_segments=12, radius=1.0)
    bmesh.ops.scale(bme, vec=(0.0080 * f, 0.0068 * f, 0.0026 * f), verts=bme.verts)
    bmesh.ops.translate(bme, vec=(lipx - 0.0150 - 0.0003 * it, Y0, centre_z - 0.0050), verts=bme.verts)
    return bme, f
tongue = make_obj('Leo_Tongue', fit(tongue_b, 'tongue'), (0.45, 0.13, 0.13), 0.4)
log('mouth interior built')

# ---------------- 6. shape keys ----------------
co = getco(); n = len(co)
dy = co[:, 1] - Y0; ady = np.abs(dy); front = ss(0.0, 0.012, co[:, 0])
lzv = np.interp(co[:, 1], LY, LZ, left=np.nan, right=np.nan)
lzv_ext = np.interp(co[:, 1], LY, LZ)
def rot_about(pts, piv, axis, ang):
    k = np.array(axis, float); k /= np.linalg.norm(k); d = pts - np.array(piv)
    ang = np.asarray(ang, float)[:, None] if np.ndim(ang) else ang
    c_, s_ = np.cos(ang), np.sin(ang)
    return np.array(piv) + d * c_ + np.cross(k, d) * s_ + np.outer(d @ k, k) * (1 - c_)
lo.shape_key_add(name='Basis', from_mix=False)
def add_key(name, newco):
    k = lo.shape_key_add(name=name, from_mix=False); k.data.foreach_set('co', newco.ravel()); k.slider_min = 0; k.slider_max = 1
    return k
# --- jaw weights: below the lip line in the lower face, fading to the jaw angle and the neck
below = ((co[:, 2] < lzv_ext - 0.0002) & (labarr != 2) & (labarr != 3)) | (labarr == 1)
isext_lower = co[:, 0] < 0
wj = below * ss(0.034, 0.026, ady) * ss(0.818, 0.832, co[:, 2]) * ss(-0.016, -0.004, co[:, 0])
wj = np.where(below & (ady < 0.026) & (co[:, 2] > 0.832), np.maximum(wj, ss(lzv_ext - 0.0002, lzv_ext - 0.003, co[:, 2]) * ss(0.026, 0.020, ady)), wj)
# smooth the jaw weight over the mesh a little
ed = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
# don't smooth across the slit (split edges are not connected anyway)
for _ in range(4):
    s_ = np.zeros(n); c_ = np.zeros(n); np.add.at(s_, ed[:, 0], wj[ed[:, 1]]); np.add.at(s_, ed[:, 1], wj[ed[:, 0]]); np.add.at(c_, ed[:, 0], 1); np.add.at(c_, ed[:, 1], 1)
    wj = np.where(below, 0.5 * wj + 0.5 * s_ / np.maximum(c_, 1), wj)
near = ss(0.0075, 0.0, lzv_ext - co[:, 2]) * below
taper = np.maximum(ss(CORN_DY + 0.0008, CORN_DY - 0.0065, ady), 0.18)
wj = wj * (1 - near * (1 - taper))
wj = np.where(labarr == 3, 0.12, wj); wj = np.where(labarr == 2, 0.0, wj)
def jaw(f):
    return rot_about(co, PIV, (0, 1, 0), JAWMAX * f * wj)
# lip-corner fields
def corners(dz, dyo, dx=0.0, rad=0.0065):
    out = np.zeros_like(co)
    for s in (-1, 1):
        dd = np.hypot(co[:, 1] - (Y0 + s * CORN_DY), co[:, 2] - corner_z)
        g = np.exp(-(dd / rad) ** 2) * front
        out[:, 2] += dz * g; out[:, 1] += s * dyo * g; out[:, 0] += dx * g
    return out
mouthzone = np.exp(-((co[:, 2] - centre_z) / 0.006) ** 2) * ss(0.020, 0.012, ady) * front
# --- eyes: lid rotation about each eyeball centre
def lid_keys(sides, f_up, f_lo):
    out = co.copy()
    for side in sides:
        c = np.array(eyes[side]); sg = 1 if side == 'L' else -1
        av = np.abs(co[:, 1] - c[1] + sg * 0) ; aeye = np.abs(co[:, 1] - Y0)
        uu, zt, zb = almond(aeye)
        inside = (aeye > EYE_IN - 0.0025) & (aeye < EYE_IN + EYE_W + 0.0025) & (np.sign(co[:, 1] - Y0) == sg) & (co[:, 0] > c[0] - 0.004)
        # closing angle per column
        r_t = np.stack([np.full(n, c[0] + 0.004), zt], 1); r_b = np.stack([np.full(n, c[0] + 0.004), zb], 1)
        xt = np.sqrt(np.maximum((R_EYE + 0.0004) ** 2 - (co[:, 1] - c[1]) ** 2 - (zt - c[2]) ** 2, 0))
        xb = np.sqrt(np.maximum((R_EYE + 0.0004) ** 2 - (co[:, 1] - c[1]) ** 2 - (zb - c[2]) ** 2, 0))
        th = np.arctan2(zt - c[2], xt) - np.arctan2(zb - c[2], xb)
        th = np.clip(th, 0, math.radians(80)) * ss(0, 0.12, uu) * ss(1, 0.88, uu) * 1.04 + 0.02 * (inside)
        mid = 0.5 * (zt + zb)
        up = inside & (co[:, 2] >= mid); lo_ = inside & (co[:, 2] < mid)
        w_up = up * ss(zt + 0.0052, zt + 0.0012, co[:, 2])
        w_lo = lo_ * ss(zb - 0.0035, zb - 0.0008, co[:, 2])
        ang = np.where(up, f_up * th * w_up, -f_lo * th * w_lo)
        sel = np.nonzero(inside & (np.abs(ang) > 1e-6))[0]
        out[sel] = rot_about(co[sel], c, (0, 1, 0), ang[sel])
    return out
add_key('blink_L', lid_keys(['L'], 0.78, 0.22))
add_key('blink_R', lid_keys(['R'], 0.78, 0.22))
add_key('eyes_wide', lid_keys(['L', 'R'], -0.22, -0.10))
# --- brows
browband = lambda: (ss(almond(ady)[1] + 0.0010, almond(ady)[1] + 0.0035, co[:, 2]) * ss(0.934, 0.924, co[:, 2]) * front * ss(0.034, 0.026, ady))
bb = browband()
inner = np.exp(-((ady - 0.007) / 0.006) ** 2); outer = np.exp(-((ady - 0.022) / 0.007) ** 2)
k = co.copy(); k[:, 2] += 0.0018 * bb; add_key('brows_up', k)
k = co.copy(); k[:, 2] -= 0.0013 * bb; k[:, 0] += 0.0003 * bb; add_key('brows_down', k)
k = co.copy(); k[:, 2] += bb * (-0.0019 * inner + 0.0004 * outer); k[:, 1] -= np.sign(dy) * 0.0009 * bb * inner; k[:, 0] += 0.0005 * bb * inner; add_key('brows_angry', k)
k = co.copy(); k[:, 2] += bb * (0.0020 * inner - 0.0004 * outer); k[:, 1] -= np.sign(dy) * 0.0004 * bb * inner; add_key('brows_sad', k)
# --- mouth
cheek = np.exp(-((ady - 0.017) / 0.008) ** 2) * np.exp(-((co[:, 2] - 0.884) / 0.008) ** 2) * front
k = co + corners(0.0022, 0.0013, -0.0004); k[:, 2] += 0.0011 * cheek; add_key('smile', k)
for side, sg in (('L', 1), ('R', -1)):
    msk = ss(-0.003 * sg, 0.003 * sg, dy) if sg > 0 else ss(0.003, -0.003, dy)
    k = co + corners(0.0024, 0.0012, -0.0004) * msk[:, None]; k[:, 2] += 0.0012 * cheek * msk; add_key('smile_' + side, k)
k = co + corners(-0.0018, 0.0004, 0.0); add_key('frown', k)
upper_lip = (~below) & (mouthzone > 0.05) & (co[:, 2] > lzv_ext - 0.0002)
ulip = mouthzone * ss(lzv_ext + 0.006, lzv_ext, co[:, 2]) * upper_lip
llip = mouthzone * ss(lzv_ext - 0.006, lzv_ext, co[:, 2]) * below
k = co + corners(0.0, 0.0007); k[:, 2] += 0.0004 * ulip; add_key('vis_A', k)
k = co + corners(0.0006, 0.0018, -0.0003); k[:, 2] += 0.0003 * ulip; add_key('vis_E', k)
k = co + corners(0.0, -0.0030, 0.0010); k[:, 0] += 0.0012 * mouthzone; add_key('vis_O', k)
pressw = mouthzone * np.exp(-((co[:, 2] - centre_z) / 0.003) ** 2)
k = co.copy(); k[:, 0] -= 0.0007 * pressw; k[:, 2] += np.where(below, 0.0004, -0.0002) * pressw; add_key('vis_M', k)
# --- big composite expressions (read clearly at 1.0)
cheek2 = np.exp(-((ady - 0.016) / 0.010) ** 2) * np.exp(-((co[:, 2] - 0.888) / 0.010) ** 2) * front
nose_ala = ss(0.0035, 0.0065, ady) * ss(0.0135, 0.0105, ady) * np.exp(-((co[:, 2] - 0.8835) / 0.004) ** 2) * ss(0.030, 0.040, co[:, 0])
def lid_delta(fu, fl): return lid_keys(['L', 'R'], fu, fl) - co
d = corners(0.0046, 0.0026, -0.0007) + lid_delta(0.22, 0.40)
d[:, 2] += 0.0028 * cheek2; d[:, 0] += 0.0008 * cheek2; d[:, 2] += 0.0018 * bb; d[:, 2] += 0.0007 * ulip
add_key('happy', co + d)
d = corners(-0.0036, 0.0007, 0.0002) + lid_delta(0.32, 0.0)
d[:, 2] += bb * (0.0036 * inner - 0.0007 * outer); d[:, 1] -= np.sign(dy) * 0.0006 * bb * inner
d[:, 0] += 0.0007 * llip; d[:, 2] -= 0.0004 * cheek2
add_key('sad', co + d)
d = corners(-0.0010, -0.0004) + lid_delta(0.14, 0.20)
d[:, 2] += bb * (-0.0036 * inner + 0.0006 * outer); d[:, 1] -= np.sign(dy) * 0.0011 * bb * inner * ss(0.0015, 0.0060, ady); d[:, 0] += 0.0008 * bb * inner
d[:, 0] -= 0.0012 * pressw; d[:, 2] += np.where(below, 0.0006, -0.0004) * pressw
d[:, 1] += np.sign(dy) * 0.0011 * nose_ala; d[:, 2] += 0.0004 * nose_ala
add_key('angry', co + d)
log('body shape keys', [kb.name for kb in me.shape_keys.key_blocks])

# --- real jaw bone; visemes add their opening through a driven helper (the Jaw itself stays free to animate)
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
ebs = arm.data.edit_bones
jb = ebs.new('Jaw'); jb.head = PIV; jb.tail = PIV + Vector((0.036, 0, -0.022)); jb.parent = ebs['Head']; jb.use_deform = True; jb.roll = 0
hb = ebs.new('Jaw_viseme'); hb.head = jb.head; hb.tail = jb.tail; hb.roll = 0; hb.parent = ebs['Head']; hb.use_deform = False
bpy.ops.object.mode_set(mode='POSE')
hp = arm.pose.bones['Jaw_viseme']; hp.rotation_mode = 'AXIS_ANGLE'
ax = arm.data.bones['Jaw_viseme'].matrix_local.to_3x3().inverted() @ Vector((0, 1, 0))
hp.rotation_axis_angle = (0.0, ax.x, ax.y, ax.z)
fc = hp.driver_add('rotation_axis_angle', 0); drv = fc.driver; drv.type = 'SCRIPTED'
JAWF = {'vis_A': 0.75, 'vis_E': 0.28, 'vis_O': 0.5, 'happy': 0.10}
terms = []
for i_, (kn, f_) in enumerate(JAWF.items()):
    var = drv.variables.new(); var.name = 'k%d' % i_; var.type = 'SINGLE_PROP'
    var.targets[0].id_type = 'KEY'; var.targets[0].id = me.shape_keys; var.targets[0].data_path = 'key_blocks["%s"].value' % kn
    terms.append('%s*%s' % (var.name, f_))
drv.expression = '%.5f*min(1.2, %s)' % (JAWMAX, ' + '.join(terms))
c_ = arm.pose.bones['Jaw'].constraints.new('COPY_ROTATION'); c_.name = 'viseme_open'; c_.target = arm; c_.subtarget = 'Jaw_viseme'
c_.target_space = 'LOCAL'; c_.owner_space = 'LOCAL'; c_.mix_mode = 'ADD'
bpy.ops.object.mode_set(mode='OBJECT')
# body weights: Jaw takes wj of the Head share
gH = lo.vertex_groups['Head']; gJ = lo.vertex_groups.get('Jaw') or lo.vertex_groups.new(name='Jaw')
hw_ = np.zeros(n)
for v in me.vertices:
    for g in v.groups:
        if g.group == gH.index: hw_[v.index] = g.weight
jw = wj * hw_
for i_ in np.nonzero(jw > 1e-4)[0]:
    gJ.add([int(i_)], float(jw[i_]), 'REPLACE'); gH.add([int(i_)], float(hw_[i_] - jw[i_]), 'REPLACE')
log('jaw bone weights', int((jw > 1e-4).sum()))
def to_jaw(ob, mask):
    m = ob.data; c = np.array([v.co[:] for v in m.vertices]); w = mask(c)
    gj = ob.vertex_groups.new(name='Jaw'); gh = ob.vertex_groups['Head']
    for i_ in range(len(c)):
        gj.add([i_], float(w[i_]), 'REPLACE'); gh.add([i_], float(1 - w[i_]), 'REPLACE')
to_jaw(tL, lambda c: np.ones(len(c))); to_jaw(tongue, lambda c: np.ones(len(c)))
to_jaw(bag, lambda c: ss(centre_z + 0.001, centre_z - 0.003, c[:, 2]))
log('interior parts weighted to the Jaw bone')

# ---------------- 7. tidy ----------------
for ob in (lo,):
    for md in ob.modifiers:
        if md.type == 'ARMATURE': md.object = arm
for kb in me.shape_keys.key_blocks: kb.value = 0.0
lo['leo_face_info'] = json.dumps({'eye_L': list(eyes['L']), 'eye_R': list(eyes['R']), 'R_eye': R_EYE, 'jaw_pivot': list(PIV), 'jaw_max_deg': 16, 'jaw_bone': 'Jaw'})
bpy.ops.wm.save_as_mainfile(filepath=OUT)
log('saved', OUT)
