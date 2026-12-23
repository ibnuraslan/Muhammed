"""02: build the EarringBuried scene on top of the prepared bust.
blender -b prep.blend --python 02_build.py -- out.blend
Everything (rig, shaders, stud, back, section, outlines, hair, lights, world, camera, animation) is made here,
so the film can be rebuilt from scratch. Units: the Tripo bust is ~3.4x real size (1 mm real = 0.0034 units)."""
import bpy, bmesh, sys, os, math, random, json
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnx
from gnx import G, X, f, vf, sep, clamp01, smooth, lerp, gauss

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT = ARGS[0]
HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
random.seed(7)
sc = bpy.context.scene
H = bpy.data.objects['Head']
A = Vector(H['A']); O = Vector(H['O']); T = float(H['T']); Lc = O + A * T
N = -A                                  # medial outward normal (the back's side)
Lm = O + A * (T / 2)
U = A.cross(Vector((0, 0, 1))).normalized(); V = A.cross(U).normalized()
Np = Vector((A.y * 1 - A.z * 0, A.z * 0 - A.x * 1, 0)).normalized()   # A x Z: section-plane normal (posterior)
MM = 0.0034                             # one real millimetre
RCH = 0.0019                            # channel radius
RB = 0.0094                             # crater radius (back + margin)
W = 0.010                               # seal fold zone
TB = 0.0098                             # back thickness incl. loops
S_MAX = TB + 0.0012
RPIN = 0.00136 + 0.0010
FPS = 60
def F(t): return 1 + round(t * FPS)

for o in list(bpy.data.objects):
    if o is not H: bpy.data.objects.remove(o, do_unlink=True)

# ---------------------------------------------------------------- vertex attributes on the head
me = H.data
def classify(co, nrm):
    q = co - O; hA = q.dot(A); rv = q - A * hA; rho = rv.length
    if rho < RCH + 0.0004 and -0.0004 < hA < T + 0.0004: return 3
    if (co - Lm).length > 0.045: return 0
    nd = nrm.dot(A)
    if hA < T * 0.5 and nd < 0.25: return 1
    return 2
cls = me.attributes.new('cls', 'FLOAT', 'POINT') if 'cls' not in me.attributes else me.attributes['cls']
lob = me.attributes.new('lobe', 'FLOAT', 'POINT') if 'lobe' not in me.attributes else me.attributes['lobe']
# lobe region: connected, inside planes around the lobe (same planes cut LobeSrc, so their fills never cross the section)
ZB0 = (Np.cross(A)).normalized()
if ZB0.z < 0: ZB0 = -ZB0
REG = ((ZB0, 0.024), (-ZB0, 0.034), (Np, 0.062), (-Np, 0.030), (A, 0.030), (-A, 0.030))
def okr(co):
    q = co - Lm
    return all(q.dot(n_) < d_ for n_, d_ in REG)
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
seed = min(bm.verts, key=lambda v: (v.co - (Lc + Vector((0, 0, -0.012)))).length)
keep = {seed.index}; st = [seed]
while st:
    v = st.pop()
    for e in v.link_edges:
        w = e.other_vert(v)
        if w.index not in keep and okr(w.co): keep.add(w.index); st.append(w)
bm.free()
import numpy as np
_n = len(me.vertices); _co = np.empty(_n * 3, dtype=np.float32); _no = np.empty(_n * 3, dtype=np.float32)
me.vertices.foreach_get('co', _co); me.vertex_normals.foreach_get('vector', _no)
_co = _co.reshape(-1, 3); _no = _no.reshape(-1, 3)
_cl = np.zeros(_n, dtype=np.float32); _lb = np.zeros(_n, dtype=np.float32)
for i in range(_n):
    c = Vector(_co[i])
    if i in keep or (c - Lm).length < 0.03: _cl[i] = classify(c, Vector(_no[i]))
    if i in keep: _lb[i] = 1.0
cls.data.foreach_set('value', _cl); lob.data.foreach_set('value', _lb)
# islands: the largest connected part is the skin; the rest are Tripo hair cards
_ev = np.empty(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get('vertices', _ev); _ev = _ev.reshape(-1, 2)
_par = np.arange(_n)
def _find(x):
    while _par[x] != x:
        _par[x] = _par[_par[x]]; x = _par[x]
    return x
for a_, b_ in _ev:
    ra, rb = _find(a_), _find(b_)
    if ra != rb: _par[ra] = rb
_roots = np.array([_find(i) for i in range(_n)])
_u, _cnt = np.unique(_roots, return_counts=True); _main = _u[np.argmax(_cnt)]
_hc = (_roots != _main).astype(np.float32)
hca = me.attributes.new('hairc', 'FLOAT', 'POINT'); hca.data.foreach_set('value', _hc)
print('hair-card verts', int(_hc.sum()), 'islands', len(_u))
print('lobe region verts', len(keep))

# LobeSrc: closed copy of the lobe: keep the connected region grown by one ring, bisect on the region planes, fill flat
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
grow = set(keep)
for i in list(keep):
    for e in bm.verts[i].link_edges: grow.add(e.other_vert(bm.verts[i]).index)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in grow], context='VERTS')
for n_, d_ in REG:
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=Lm + n_ * d_, plane_no=n_, clear_outer=True)
bmesh.ops.holes_fill(bm, edges=bm.edges, sides=0)
bmesh.ops.triangulate(bm, faces=[f_ for f_ in bm.faces if len(f_.verts) > 4])
print('LobeSrc nonmanifold edges', sum(1 for e in bm.edges if not e.is_manifold))
lsm = bpy.data.meshes.new('LobeSrc'); bm.to_mesh(lsm); bm.free()
for p in lsm.polygons: p.use_smooth = True
LS = bpy.data.objects.new('LobeSrc', lsm); sc.collection.objects.link(LS)
for k in ('visible_camera', 'visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow', 'visible_volume_scatter'):
    setattr(LS, k, False)
print('LobeSrc nonmanifold check', len(lsm.vertices))

# ---------------------------------------------------------------- rig empties (animated params)
def empty(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc; e.empty_display_size = 0.005
    return e
RigA = empty('RigA')   # location = (s, sigL, sigR)
RigB = empty('RigB')   # location = (ring, swell, break)

# ---------------------------------------------------------------- deformation node group
def build_deform():
    ng = bpy.data.node_groups.new('LobeDeform', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    g = G(ng)
    gi = g.node('NodeGroupInput'); go = g.node('NodeGroupOutput')
    P = X(g, g.node('GeometryNodeInputPosition').outputs[0], True)
    Nr = X(g, g.node('GeometryNodeInputNormal').outputs[0], True)
    na = g.node('GeometryNodeInputNamedAttribute', data_type='FLOAT'); na.inputs['Name'].default_value = 'cls'
    C = X(g, na.outputs['Attribute'], False)
    oa = g.node('GeometryNodeObjectInfo'); oa.inputs['Object'].default_value = RigA
    ob = g.node('GeometryNodeObjectInfo'); ob.inputs['Object'].default_value = RigB
    s, sL, sR = sep(g, X(g, oa.outputs['Location'], True))
    ring, swell, brk = sep(g, X(g, ob.outputs['Location'], True))
    q = P - tuple(O)
    hA = vf(g, 'DOT_PRODUCT', q, tuple(A))
    rv = q - X(g, tuple(A), True) * hA
    rho = vf(g, 'LENGTH', rv)
    e = rv / f(g, 'MAXIMUM', rho, 1e-7)
    th = f(g, 'ARCTAN2', vf(g, 'DOT_PRODUCT', q, tuple(V)), vf(g, 'DOT_PRODUCT', q, tuple(U)))
    hm = -hA
    clr = f(g, 'MINIMUM', s / 0.001, 1.0) * 0.0003
    Wc = s * 0.35 + 0.0025
    B = 1.0 - smooth(g, RB, g.S(Wc) + RB, rho)
    lip = s * -0.25 * gauss(g, rho, g.S(Wc) + RB, 0.002)
    puck = s * 0.12 * f(g, 'COSINE', th * 8.0) * gauss(g, rho, g.S(Wc) * 0.5 + RB, 0.003)
    inner = 1.0 - smooth(g, RB - 0.0008, RB + 0.0004, rho)
    rings = ring * (f(g, 'SINE', (rho - RB) * (2 * math.pi / 0.0035)) * f(g, 'EXPONENT', f(g, 'MAXIMUM', rho - RB, 0.0) * (-1 / 0.006)) * (1.0 - inner) + inner * 0.5)
    brkD = brk * 0.0012 * gauss(g, rho, RB + 0.0007, 0.0006)
    D0 = (s + clr) * B + lip + puck + rings + brkD
    y0 = hm - D0
    # seal: the skin over the crater rises above the back from the rim inward (an iris), per side; no overhang
    sig = lerp(g, sL, sR, smooth(g, -0.35, 0.35, f(g, 'SINE', th - 0.0)))
    prog = clamp01(g, sig * 1.6 - (1.0 - rho / RB) * 0.6)
    prog = prog * prog * (3.0 - prog * 2.0)
    hu = -s + TB + 0.0006
    dimple = (1.0 - smooth(g, RPIN, RPIN + 0.0012, rho)) * 0.0007
    y1 = hu - dimple + f(g, 'COSINE', th * 10.0) * 0.00012 * smooth(g, RPIN, RB, rho)
    wz = 1.0 - smooth(g, RB, RB + 0.004, rho)
    y = lerp(g, y0, f(g, 'MAXIMUM', y1, y0), prog * wz)
    r = rho
    Pm = X(g, tuple(O), True) + X(g, tuple(N), True) * y + e * r
    # channel / interior: compress toward the lateral face
    hA2 = T - (T - hA) * (T - (s + clr) * B) / T
    Pc = X(g, tuple(O), True) + X(g, tuple(A), True) * hA2 + rv
    # swell
    dL = vf(g, 'LENGTH', P - tuple(Lm))
    isM = f(g, 'COMPARE', C, 1.0, 0.1); isL = f(g, 'COMPARE', C, 2.0, 0.1); isC = f(g, 'COMPARE', C, 3.0, 0.1)
    swf = swell * 0.0035 * gauss(g, dL, 0.0, 0.03) * (isM * smooth(g, RB, RB + 0.006, rho) + isL * smooth(g, 0.011, 0.016, rho))
    newP = P + (Pm - P) * isM + (Pc - P) * isC + Nr * swf
    sp = g.node('GeometryNodeSetPosition')
    g.link(gi.outputs[0], sp.inputs['Geometry']); newP._feed(sp.inputs['Position'])
    # store rest position + halo mask for the shaders
    st1 = g.node('GeometryNodeStoreNamedAttribute', data_type='FLOAT_VECTOR', domain='POINT'); st1.inputs['Name'].default_value = 'restP'
    g.link(sp.outputs[0], st1.inputs['Geometry']); P._feed(st1.inputs['Value'])
    st2 = g.node('GeometryNodeStoreNamedAttribute', data_type='FLOAT', domain='POINT'); st2.inputs['Name'].default_value = 'hal'
    g.link(st1.outputs[0], st2.inputs['Geometry'])
    (gauss(g, rho, 0.0, 0.013) * (isM + isC) + gauss(g, rho, 0.0, 0.006) * isL * 0.5)._feed(st2.inputs['Value'])
    st3 = g.node('GeometryNodeStoreNamedAttribute', data_type='FLOAT', domain='POINT'); st3.inputs['Name'].default_value = 'rho'
    g.link(st2.outputs[0], st3.inputs['Geometry']); rho._feed(st3.inputs['Value'])
    g.link(st3.outputs[0], go.inputs[0])
    return ng
DEF = build_deform()
def add_deform(o):
    m = o.modifiers.new('LobeDeform', 'NODES'); m.node_group = DEF; return m
add_deform(H); add_deform(LS)
# LobeSrc needs the class attribute too (copied with the mesh)

# ---------------------------------------------------------------- materials
def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True if hasattr(m, 'use_nodes') else None
    return m, m.node_tree
def hexrgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1,)
def objattr(g, name):
    a = g.node('ShaderNodeAttribute'); a.attribute_type = 'OBJECT'; a.attribute_name = name
    return X(g, a.outputs['Fac'], False)
def geoattr(g, name, vec=False):
    a = g.node('ShaderNodeAttribute'); a.attribute_type = 'GEOMETRY'; a.attribute_name = name
    return X(g, a.outputs['Vector'] if vec else a.outputs['Fac'], vec)
def mixc(g, a, b, t):
    nd = g.node('ShaderNodeMix', data_type='RGBA'); g.S(t)._feed(nd.inputs['Factor'])
    for sock, v in ((nd.inputs[6], a), (nd.inputs[7], b)):
        if isinstance(v, tuple): sock.default_value = v
        else: g.link(v.v if isinstance(v, X) else v, sock)
    return X(g, nd.outputs[2], True)

# CutBox (section half-space on the posterior side of the plane through the post axis)
cb = bpy.data.meshes.new('CutBox'); bb = bmesh.new(); bmesh.ops.create_cube(bb, size=1.0); bb.to_mesh(cb); bb.free()
CUT = bpy.data.objects.new('CutBox', cb); sc.collection.objects.link(CUT)
ZB = (Np.cross(A)).normalized()          # in-plane 'up'
if ZB.z < 0: ZB = -ZB
BOX_DEPTH, BOX_HALF_A, BOX_LO, BOX_HI = 0.06, 0.0175, 0.040, 0.017
CUT.matrix_world = Matrix.Translation(Lm + Np * (BOX_DEPTH / 2) + ZB * ((BOX_HI - BOX_LO) / 2)) @ \
    Matrix((tuple(A) + (0,), tuple(Np) + (0,), tuple(ZB) + (0,), (0, 0, 0, 1))).transposed() @ \
    Matrix.Diagonal((BOX_HALF_A * 2, BOX_DEPTH, BOX_HI + BOX_LO, 1))
CUT.hide_render = True; CUT.display_type = 'WIRE'
for k in ('visible_camera', 'visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow'):
    setattr(CUT, k, False)

def skin_material():
    m, nt = mat('Skin'); nt.nodes.clear(); g = G(nt)
    out = g.node('ShaderNodeOutputMaterial'); bs = g.node('ShaderNodeBsdfPrincipled')
    g.link(bs.outputs[0], out.inputs[0])
    rp = geoattr(g, 'restP', True)
    tc = g.node('ShaderNodeTexCoord')
    # Tripo albedo used only as a low-frequency tint (it is blotchy at macro scale)
    img = bpy.data.images.get('model_basecolor')
    tex = g.node('ShaderNodeTexImage'); tex.image = img; tex.interpolation = 'Cubic'
    g.link(tc.outputs['UV'], tex.inputs[0])
    bw = g.node('ShaderNodeRGBToBW'); g.link(tex.outputs[0], bw.inputs[0])
    lum = X(g, bw.outputs[0], False)
    rho = geoattr(g, 'rho')
    lobe = geoattr(g, 'lobe')
    # procedural colour variation
    n1 = g.node('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 60.0; n1.inputs['Detail'].default_value = 3
    rp._feed(n1.inputs['Vector'])
    nv = X(g, n1.outputs['Fac'], False)
    base = mixc(g, hexrgb('#DC8C6E'), hexrgb('#C26C56'), clamp01(g, (nv - 0.35) * 2.0))
    texw = clamp01(g, (lum - 0.25) * 1.6) * 0.22 * smooth(g, 0.012, 0.02, rho)  # fade the tint out near the piercing
    tinted = mixc(g, base, mixc(g, hexrgb('#B86A50'), hexrgb('#F0B095'), clamp01(g, lum * 1.8)), texw)
    # freckle/pigment micro-variation
    v2 = g.node('ShaderNodeTexVoronoi'); v2.inputs['Scale'].default_value = 400.0; rp._feed(v2.inputs['Vector'])
    pig = smooth(g, 0.12, 0.0, X(g, v2.outputs['Distance'], False)) * 0.4
    col = mixc(g, tinted, hexrgb('#A85A44'), pig)
    # inflamed halo (medial), keyed by object property 'halo'
    hal = geoattr(g, 'hal') * objattr(g, 'halo')
    col = mixc(g, col, hexrgb('#D8524A'), clamp01(g, hal * 0.9))
    g.link(col.v, bs.inputs['Base Color'])
    bs.inputs['Subsurface Weight'].default_value = 1.0
    bs.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.18)
    bs.inputs['Subsurface Scale'].default_value = 0.003
    bs.inputs['IOR'].default_value = 1.4
    bs.subsurface_method = 'BURLEY'
    # roughness breakup
    n2 = g.node('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 180.0; rp._feed(n2.inputs['Vector'])
    (X(g, n2.outputs['Fac'], False) * 0.18 + 0.36)._feed(bs.inputs['Roughness'])
    bs.inputs['Specular IOR Level'].default_value = 0.40
    # pores + fine wrinkles -> bump
    vp = g.node('ShaderNodeTexVoronoi'); vp.inputs['Scale'].default_value = 900.0; vp.inputs['Randomness'].default_value = 0.9
    rp._feed(vp.inputs['Vector'])
    pore = smooth(g, 0.0, 0.22, X(g, vp.outputs['Distance'], False))
    wv = g.node('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 140.0; wv.inputs['Distortion'].default_value = 7.0
    wv.inputs['Detail'].default_value = 1.0; rp._feed(wv.inputs['Vector'])
    n3 = g.node('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value = 1400.0; rp._feed(n3.inputs['Vector'])
    height = pore * 0.6 + X(g, wv.outputs['Fac'], False) * 0.12 + X(g, n3.outputs['Fac'], False) * 0.25
    bump = g.node('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.9; bump.inputs['Distance'].default_value = 0.00025
    height._feed(bump.inputs['Height'])
    g.link(bump.outputs[0], bs.inputs['Normal'])
    # ---- peel mask: lobe verts on the camera side of the section plane, inside the cut box, behind the wipe
    pos = X(g, tc.outputs['Object'], True)
    q = pos - tuple(Lm)
    side = vf(g, 'DOT_PRODUCT', q, tuple(Np))
    zz = vf(g, 'DOT_PRODUCT', q, tuple(ZB))
    aa = vf(g, 'DOT_PRODUCT', q, tuple(A))
    inbox = f(g, 'GREATER_THAN', side, 0.0) * f(g, 'LESS_THAN', zz, BOX_HI) * f(g, 'GREATER_THAN', zz, -BOX_LO) * \
        f(g, 'LESS_THAN', f(g, 'ABSOLUTE', aa), BOX_HALF_A)
    WD = (ZB + A).normalized()
    wc = vf(g, 'DOT_PRODUCT', q, tuple(WD))          # -0.06 .. 0.06 over the lobe
    edge = objattr(g, 'peel') * 0.13 - 0.065
    gone = f(g, 'LESS_THAN', wc, edge) * inbox * clamp01(g, lobe * 4.0 - 2.0)
    rim = f(g, 'LESS_THAN', wc, edge + 0.0012) * inbox * clamp01(g, lobe * 4.0 - 2.0) * f(g, 'GREATER_THAN', objattr(g, 'peel'), 0.001)
    (1.0 - gone)._feed(bs.inputs['Alpha'])
    # back faces (seen through a peel edge) read as dermis, and a thin cut-edge rim
    lp = g.node('ShaderNodeNewGeometry')
    inner = g.node('ShaderNodeBsdfDiffuse'); inner.inputs[0].default_value = hexrgb('#D4606A')
    mx = g.node('ShaderNodeMixShader'); g.link(lp.outputs['Backfacing'], mx.inputs[0])
    g.link(bs.outputs[0], mx.inputs[1]); g.link(inner.outputs[0], mx.inputs[2])
    em = g.node('ShaderNodeBsdfDiffuse'); em.inputs[0].default_value = hexrgb('#F2A08C')
    mx2 = g.node('ShaderNodeMixShader'); (rim - gone)._feed(mx2.inputs[0])
    g.link(mx.outputs[0], mx2.inputs[1]); g.link(em.outputs[0], mx2.inputs[2])
    tr = g.node('ShaderNodeBsdfTransparent')
    mx3 = g.node('ShaderNodeMixShader'); gone._feed(mx3.inputs[0])
    g.link(mx2.outputs[0], mx3.inputs[1]); g.link(tr.outputs[0], mx3.inputs[2])
    # earlobe outline: yellow silhouette rim glow on the lobe, keyed by object property 'lglow' (no extra geometry)
    lw = g.node('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    rimf = smooth(g, 0.72, 0.93, X(g, lw.outputs['Facing'], False)) * clamp01(g, lobe * 3.0 - 1.5) * objattr(g, 'lglow')
    eml = g.node('ShaderNodeEmission'); eml.inputs[0].default_value = (1.0, 0.62, 0.0, 1); eml.inputs[1].default_value = 1.6
    adds = g.node('ShaderNodeAddShader'); g.link(mx3.outputs[0], adds.inputs[0])
    mxe = g.node('ShaderNodeMixShader'); rimf._feed(mxe.inputs[0])
    blk = g.node('ShaderNodeBsdfTransparent'); blk.inputs[0].default_value = (0, 0, 0, 1)
    hold = g.node('ShaderNodeMixShader'); hold.inputs[0].default_value = 0.0
    g.link(eml.outputs[0], mxe.inputs[2]); g.link(blk.outputs[0], mxe.inputs[1])
    g.link(mxe.outputs[0], adds.inputs[1])
    g.link(adds.outputs[0], out.inputs[0])
    return m
SKIN = skin_material()
# hair cards of the Tripo mesh keep its own texture: split materials by texture darkness is unreliable, so the
# skin shader blends toward the texture where the albedo is dark (hair) and far from the lobe.
def head_material():
    m = SKIN; nt = m.node_tree; g = G(nt)
    bs = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    tex = [n for n in nt.nodes if n.type == 'TEX_IMAGE'][0]
    cur = bs.inputs['Base Color'].links[0].from_socket
    bw = g.node('ShaderNodeRGBToBW'); g.link(tex.outputs[0], bw.inputs[0])
    lum = X(g, bw.outputs[0], False)
    lobe = geoattr(g, 'lobe')
    tcq = g.node('ShaderNodeTexCoord'); qh = X(g, tcq.outputs['Object'], True) - tuple(Lm)
    zone = smooth(g, 0.06, 0.08, vf(g, 'DOT_PRODUCT', qh, tuple(Np))) * smooth(g, 0.05, 0.07, vf(g, 'LENGTH', qh))
    hairy = smooth(g, 0.20, 0.12, lum) * (1.0 - lobe) * zone
    hc = g.node('ShaderNodeHueSaturation'); g.link(tex.outputs[0], hc.inputs['Color'])
    hc.inputs['Saturation'].default_value = 1.2; hc.inputs['Value'].default_value = 0.75
    hcol = mixc(g, hexrgb('#2E1A10'), X(g, hc.outputs[0], True), 0.35)
    nd = g.node('ShaderNodeMix', data_type='RGBA'); hairy._feed(nd.inputs['Factor'])
    g.link(cur, nd.inputs[6]); g.link(hcol.v, nd.inputs[7])
    g.link(nd.outputs[2], bs.inputs['Base Color'])
    hs = g.node('ShaderNodeMath', operation='MULTIPLY'); hairy._feed(hs.inputs[0]); hs.inputs[1].default_value = -1.0
    ad = g.node('ShaderNodeMath', operation='ADD'); g.link(hs.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = 1.0
    g.link(ad.outputs[0], bs.inputs['Subsurface Weight'])
head_material()
H.data.materials.clear(); H.data.materials.append(SKIN)
H['peel'] = 0.0; H['halo'] = 0.0; H['lglow'] = 0.0

def gold_material(name, tint='#F2B544', rough=0.16):
    m, nt = mat(name); g = G(nt)
    bs = nt.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = hexrgb(tint); bs.inputs['Metallic'].default_value = 1.0
    bs.inputs['Roughness'].default_value = rough; bs.inputs['Anisotropic'].default_value = 0.3
    glow = objattr(g, 'glow')
    bs.inputs['Emission Color'].default_value = (1.0, 0.70, 0.0, 1)
    (glow * 0.7)._feed(bs.inputs['Emission Strength'])
    return m
GOLD = gold_material('Gold')
def hull_material(name='Outline', col='#FFD21A'):
    m, nt = mat(name); nt.nodes.clear(); g = G(nt)
    out = g.node('ShaderNodeOutputMaterial')
    em = g.node('ShaderNodeEmission'); em.inputs[0].default_value = (1.0, 0.62, 0.0, 1); em.inputs[1].default_value = 1.6
    tr = g.node('ShaderNodeBsdfTransparent')
    geo = g.node('ShaderNodeNewGeometry')
    glow = objattr(g, 'glow')
    fac = clamp01(g, glow) * (1.0 - X(g, geo.outputs['Backfacing'], False))
    mx = g.node('ShaderNodeMixShader'); fac._feed(mx.inputs[0])
    g.link(tr.outputs[0], mx.inputs[1]); g.link(em.outputs[0], mx.inputs[2]); g.link(mx.outputs[0], out.inputs[0])
    m.use_backface_culling = False
    return m
HULL = hull_material()
def add_hull(o, th=0.0007):
    o.data.materials.append(HULL)
    m = o.modifiers.new('Outline', 'SOLIDIFY'); m.thickness = th; m.offset = 1.0; m.use_flip_normals = True
    m.material_offset = len(o.data.materials) - 1; m.use_rim = False; m.use_even_offset = True
    o['glow'] = 0.0
    return m

# ---------------------------------------------------------------- stud (gold setting, 4 prongs, teal-green cabochon) + post
def obj_from_bm(name, bmx, mats, parent=None, smooth_=True):
    m = bpy.data.meshes.new(name); bmx.to_mesh(m); bmx.free()
    for p in m.polygons: p.use_smooth = smooth_
    for mm in mats: m.materials.append(mm)
    o = bpy.data.objects.new(name, m); sc.collection.objects.link(o)
    if parent: o.parent = parent
    return o
def lathe(bmx, prof, seg=48, mat_index=0):
    """revolve a (r, z) profile around local Z"""
    rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        rings.append([bmx.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in prof])
    for i in range(seg):
        r0, r1 = rings[i], rings[(i + 1) % seg]
        for j in range(len(prof) - 1):
            fc = bmx.faces.new((r0[j], r1[j], r1[j + 1], r0[j + 1])); fc.material_index = mat_index
    return rings
def axis_matrix(origin, z):
    z = z.normalized(); x = z.cross(Vector((0, 0, 1)))
    if x.length < 1e-4: x = Vector((1, 0, 0))
    x.normalize(); y = z.cross(x)
    return Matrix.Translation(origin) @ Matrix((tuple(x) + (0,), tuple(y) + (0,), tuple(z) + (0,), (0, 0, 0, 1))).transposed()

StudCtrl = empty('StudCtrl'); StudCtrl.matrix_world = axis_matrix(Lc, A)
R_SET = 3.0 * MM
bs_ = bmesh.new()
prof = [(0.0, 0.0006), (0.0020, 0.0006), (0.0030, 0.0012), (R_SET * 0.98, 0.0016), (R_SET, 0.0024), (R_SET * 0.97, 0.0042),
        (R_SET * 0.88, 0.0046), (R_SET * 0.84, 0.0040)]
lathe(bs_, prof, 64)
bmesh.ops.remove_doubles(bs_, verts=bs_.verts, dist=1e-7)
for k in range(4):   # prongs
    a = math.pi / 4 + k * math.pi / 2
    c = Vector((R_SET * 0.93 * math.cos(a), R_SET * 0.93 * math.sin(a), 0.0034))
    res = bmesh.ops.create_cone(bs_, cap_ends=True, segments=10, radius1=0.00055, radius2=0.00042, depth=0.0034)
    bmesh.ops.translate(bs_, verts=res['verts'], vec=c)
    tip = bmesh.ops.create_uvsphere(bs_, u_segments=10, v_segments=6, radius=0.00055)
    bmesh.ops.translate(bs_, verts=tip['verts'], vec=c + Vector((-0.0003 * math.cos(a), -0.0003 * math.sin(a), 0.0018)))
Setting = obj_from_bm('StudSetting', bs_, [GOLD], StudCtrl); Setting.matrix_parent_inverse.identity()
bg_ = bmesh.new()
prof = [(0.0, 0.0090)] + [(R_SET * 0.86 * math.sin(t), 0.0030 + 0.0060 * math.cos(t)) for t in [i * (math.pi / 2) / 16 for i in range(1, 17)]] + [(R_SET * 0.86, 0.0028), (0.0, 0.0028)]
prof = list(reversed(prof))
lathe(bg_, prof, 64)
bmesh.ops.remove_doubles(bg_, verts=bg_.verts, dist=1e-7)
gm, gnt = mat('Cabochon'); gb = gnt.nodes['Principled BSDF']
gb.inputs['Base Color'].default_value = hexrgb('#1BAF9A'); gb.inputs['Transmission Weight'].default_value = 0.85
gb.inputs['Roughness'].default_value = 0.04; gb.inputs['IOR'].default_value = 1.57
gb.inputs['Subsurface Weight'].default_value = 0.2
gg = G(gnt); gb.inputs['Emission Color'].default_value = hexrgb('#FFE060'); (objattr(gg, 'glow') * 0.6)._feed(gb.inputs['Emission Strength'])
Gem = obj_from_bm('StudGem', bg_, [gm], StudCtrl); Gem.matrix_parent_inverse.identity()
POST_L = T + TB + 0.0075
bp_ = bmesh.new()
pr = 0.00136
prof = [(0.0, -POST_L), (pr * 0.6, -POST_L), (pr, -POST_L + 0.0006), (pr, -POST_L + 0.0030), (pr * 0.82, -POST_L + 0.0034),
        (pr * 0.82, -POST_L + 0.0041), (pr, -POST_L + 0.0045), (pr, 0.0008), (0.0, 0.0008)]
lathe(bp_, list(reversed(prof)), 24)
bmesh.ops.remove_doubles(bp_, verts=bp_.verts, dist=1e-7)
Post = obj_from_bm('StudPost', bp_, [GOLD], StudCtrl); Post.matrix_parent_inverse.identity()
for o in (Setting, Gem, Post): o['glow'] = 0.0
add_hull(Setting, 0.0010); add_hull(Post, 0.0008)

# ---------------------------------------------------------------- butterfly back: plate + two scroll loops
BackCtrl = empty('BackCtrl'); BackCtrl.matrix_world = axis_matrix(O, N)
# local X is chosen so the scroll axes face the side camera (horizontal, along Np)
xa = Np.normalized(); ya = N.cross(xa).normalized()
BackCtrl.matrix_world = Matrix.Translation(O) @ Matrix((tuple(xa) + (0,), tuple(ya) + (0,), tuple(N) + (0,), (0, 0, 0, 1))).transposed()
PL_X, PL_Y, PL_T = 0.0060, 0.0086, 0.0010
bpl = bmesh.new()
# rounded plate (superellipse) with a centre hole for the post
ring_o = []; ring_i = []; seg = 72
for i in range(seg):
    a = 2 * math.pi * i / seg; c, s_ = math.cos(a), math.sin(a)
    ex = 4.0
    rr = (abs(c) ** ex + abs(s_) ** ex) ** (-1 / ex)
    ring_o.append((PL_X * rr * c, PL_Y * rr * s_)); ring_i.append((0.0017 * c, 0.0017 * s_))
def ringverts(pts, z): return [bpl.verts.new((x, y, z)) for x, y in pts]
ob0, ob1, ib0, ib1 = ringverts(ring_o, 0), ringverts(ring_o, PL_T), ringverts(ring_i, 0), ringverts(ring_i, PL_T)
for i in range(seg):
    j = (i + 1) % seg
    bpl.faces.new((ob0[i], ob0[j], ib0[j], ib0[i])); bpl.faces.new((ob1[j], ob1[i], ib1[i], ib1[j]))
    bpl.faces.new((ob0[j], ob0[i], ob1[i], ob1[j])); bpl.faces.new((ib0[i], ib0[j], ib1[j], ib1[i]))
bmesh.ops.recalc_face_normals(bpl, faces=bpl.faces)
Plate = obj_from_bm('BackPlate', bpl, [GOLD], BackCtrl); Plate.matrix_parent_inverse.identity()
bev = Plate.modifiers.new('Bevel', 'BEVEL'); bev.width = 0.00025; bev.segments = 2; bev.limit_method = 'ANGLE'
# scroll loops: a strip curled from each long edge of the plate up and inward (1.3 turns), axis along local X
blp = bmesh.new()
STRIP_W = PL_X * 1.55; TH = 0.00055
for sgn in (1, -1):
    pts = []
    turns = 1.3; nstep = 60
    cy = sgn * 0.0040; cz = PL_T + 0.0036; R0 = 0.0036
    for i in range(nstep + 1):
        t = i / nstep
        ang = -math.pi / 2 + t * turns * 2 * math.pi          # start at the bottom, at the plate edge
        rr = R0 * (1 - 0.42 * t)
        y = cy + sgn * rr * math.cos(ang); z = cz + rr * math.sin(ang)
        pts.append((y, z))
    # sweep the profile (inner/outer offset) along X
    rows = []
    for k in range(9):
        x = -STRIP_W / 2 + STRIP_W * k / 8
        rows.append([blp.verts.new((x, y, z)) for (y, z) in pts])
    for k in range(8):
        for i in range(nstep):
            fc = blp.faces.new((rows[k][i], rows[k][i + 1], rows[k + 1][i + 1], rows[k + 1][i]))
loops_bm = blp
Loops = obj_from_bm('BackLoops', loops_bm, [GOLD], BackCtrl); Loops.matrix_parent_inverse.identity()
so = Loops.modifiers.new('Thick', 'SOLIDIFY'); so.thickness = TH; so.offset = 0.0
sb = Loops.modifiers.new('Smooth', 'SUBSURF'); sb.levels = 1; sb.render_levels = 1
for o in (Plate, Loops): o['glow'] = 0.0
add_hull(Plate, 0.0011); add_hull(Loops, 0.0009)

# ---------------------------------------------------------------- lobe outline (inverted hull of the deformed lobe)
lh = bpy.data.meshes.new('LobeHull')
LH = bpy.data.objects.new('LobeHull', lh); sc.collection.objects.link(LH)
def build_hull_group():
    ng = bpy.data.node_groups.new('LobeHullGN', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    g = G(ng); gi = g.node('NodeGroupInput'); go = g.node('NodeGroupOutput')
    oi = g.node('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = LS; oi.transform_space = 'RELATIVE'
    sp = g.node('GeometryNodeSetPosition'); g.link(oi.outputs['Geometry'], sp.inputs['Geometry'])
    (X(g, g.node('GeometryNodeInputNormal').outputs[0], True) * 0.0006)._feed(sp.inputs['Offset'])
    dl = g.node('GeometryNodeDeleteGeometry', domain='FACE'); g.link(sp.outputs[0], dl.inputs[0])
    Pd = X(g, g.node('GeometryNodeInputPosition').outputs[0], True) - tuple(Lm)
    f(g, 'MAXIMUM', f(g, 'GREATER_THAN', vf(g, 'DOT_PRODUCT', Pd, tuple(ZB)), 0.012),
      f(g, 'GREATER_THAN', f(g, 'ABSOLUTE', vf(g, 'DOT_PRODUCT', Pd, tuple(Np))), 0.05))._feed(dl.inputs['Selection'])
    fl = g.node('GeometryNodeFlipFaces'); g.link(dl.outputs[0], fl.inputs[0])
    sm = g.node('GeometryNodeSetMaterial'); sm.inputs['Material'].default_value = HULL; g.link(fl.outputs[0], sm.inputs[0])
    g.link(sm.outputs[0], go.inputs[0])
    return ng
mm_ = LH.modifiers.new('Hull', 'NODES'); mm_.node_group = build_hull_group()
LH['glow'] = 0.0
for k in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow'): setattr(LH, k, False)
# channel ('hole') outline: a cylinder hull around the piercing channel
bch = bmesh.new(); lathe(bch, [(RCH + 0.0001, 0.0), (RCH + 0.0001, T)], 32)
ChanHull = obj_from_bm('HoleHull', bch, [HULL]); ChanHull.matrix_world = axis_matrix(O, A)
sl = ChanHull.modifiers.new('Outline', 'SOLIDIFY'); sl.thickness = 0.0005; sl.offset = 1.0; sl.use_flip_normals = True
ChanHull['glow'] = 0.0
for o in (LH, ChanHull):
    for k in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_shadow'): setattr(o, k, False)
for o in (Setting, Post, Plate, Loops):
    pass

# ---------------------------------------------------------------- section: epidermis + dermis caps (Manifold boolean every frame)
def sec_material(name, col, col2=None, rough=0.45, sss=0.0):
    m, nt = mat(name); b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexrgb(col); b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = 0.25; b.inputs['Coat Roughness'].default_value = 0.25
    b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Scale'].default_value = 0.002
    return m
EPI = sec_material('Epidermis', '#F4B8A0')
def _epi_mask():
    # the rim tube shows only where the skin has been wiped away (same wipe as the skin shader; 'peel' keyed on Section)
    nt = EPI.node_tree; g = G(nt); b = nt.nodes['Principled BSDF']; out = nt.nodes['Material Output']
    tc = g.node('ShaderNodeTexCoord'); q = X(g, tc.outputs['Object'], True) - tuple(Lm)
    WD = (ZB + A).normalized()
    wc = vf(g, 'DOT_PRODUCT', q, tuple(WD))
    edge = objattr(g, 'peel') * 0.13 - 0.065
    show = f(g, 'LESS_THAN', wc, edge + 0.0006)
    tr = g.node('ShaderNodeBsdfTransparent'); mx = g.node('ShaderNodeMixShader'); show._feed(mx.inputs[0])
    g.link(tr.outputs[0], mx.inputs[1]); g.link(b.outputs[0], mx.inputs[2]); g.link(mx.outputs[0], out.inputs[0])
_epi_mask()
def dermis_material():
    m, nt = mat('Dermis'); g = G(nt); b = nt.nodes['Principled BSDF']
    pocket = geoattr(g, 'pocket')
    nz = g.node('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 300.0
    col = mixc(g, hexrgb('#E2586E'), hexrgb('#C9405A'), X(g, nz.outputs['Fac'], False))
    col = mixc(g, col, hexrgb('#8E2A3E'), clamp01(g, pocket))
    g.link(col.v, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.4; b.inputs['Coat Weight'].default_value = 0.3; b.inputs['Coat Roughness'].default_value = 0.2
    bm_ = g.node('ShaderNodeBump'); bm_.inputs['Strength'].default_value = 0.3; bm_.inputs['Distance'].default_value = 0.0002
    g.link(nz.outputs['Fac'], bm_.inputs['Height']); g.link(bm_.outputs[0], b.inputs['Normal'])
    return m
DER = dermis_material()
FAT = sec_material('Fat', '#F5B060', rough=0.3, sss=0.0)
fb = FAT.node_tree.nodes['Principled BSDF']; fb.inputs['Coat Weight'].default_value = 0.6; fb.inputs['Coat Roughness'].default_value = 0.12
VES = sec_material('Vessel', '#B02030', rough=0.25)
VES.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = hexrgb('#B02030')
VES.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.15

def build_section_group():
    """one Manifold boolean per frame: caps on the section plane and on the cut-box top (dermis), plus an epidermis
    rim tube along the cut contour, and a darker pocket lining near the back"""
    ng = bpy.data.node_groups.new('SectionGN', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    g = G(ng); gi = g.node('NodeGroupInput'); go = g.node('NodeGroupOutput')
    src = g.node('GeometryNodeObjectInfo'); src.inputs['Object'].default_value = LS; src.transform_space = 'RELATIVE'
    box = g.node('GeometryNodeObjectInfo'); box.inputs['Object'].default_value = CUT; box.transform_space = 'RELATIVE'
    bo = g.node('GeometryNodeObjectInfo'); bo.inputs['Object'].default_value = BackCtrl
    join = g.node('GeometryNodeJoinGeometry')
    mb = g.node('GeometryNodeMeshBoolean', operation='DIFFERENCE', solver='MANIFOLD')
    g.link(src.outputs['Geometry'], mb.inputs['Mesh 1']); g.link(box.outputs['Geometry'], mb.inputs['Mesh 2'])
    P = X(g, g.node('GeometryNodeInputPosition').outputs[0], True)
    q = P - tuple(Lm)
    d1 = vf(g, 'DOT_PRODUCT', q, tuple(Np)); d2 = vf(g, 'DOT_PRODUCT', q, tuple(ZB)) - BOX_HI
    on1 = f(g, 'LESS_THAN', f(g, 'ABSOLUTE', d1), 2e-6)
    on2 = f(g, 'LESS_THAN', f(g, 'ABSOLUTE', d2), 2e-6) * f(g, 'GREATER_THAN', d1, 0.0)
    sg = g.node('GeometryNodeSeparateGeometry', domain='FACE'); g.link(mb.outputs['Mesh'], sg.inputs['Geometry'])
    f(g, 'MAXIMUM', on1, on2)._feed(sg.inputs['Selection'])
    # pocket darkening near the back
    Pq = X(g, g.node('GeometryNodeInputPosition').outputs[0], True)
    rel = Pq - X(g, bo.outputs['Location'], True)
    along = vf(g, 'DOT_PRODUCT', rel, tuple(N))
    radial = vf(g, 'LENGTH', rel - X(g, tuple(N), True) * along)
    pk = (1.0 - smooth(g, RB + 0.0002, RB + 0.0022, radial)) * smooth(g, -0.0022, 0.0, along) * (1.0 - smooth(g, TB, TB + 0.0022, along))
    stn = g.node('GeometryNodeStoreNamedAttribute', data_type='FLOAT', domain='POINT'); stn.inputs['Name'].default_value = 'pocket'
    g.link(sg.outputs['Selection'], stn.inputs['Geometry']); pk._feed(stn.inputs['Value'])
    sm = g.node('GeometryNodeSetMaterial'); sm.inputs['Material'].default_value = DER
    g.link(stn.outputs[0], sm.inputs['Geometry'])
    tr = g.node('GeometryNodeSetPosition'); g.link(sm.outputs[0], tr.inputs[0])
    Pz = X(g, g.node('GeometryNodeInputPosition').outputs[0], True) - tuple(Lm)
    topf = f(g, 'LESS_THAN', f(g, 'ABSOLUTE', vf(g, 'DOT_PRODUCT', Pz, tuple(ZB)) - BOX_HI), 2e-6)
    (X(g, tuple(Np * -0.00003), True) + X(g, tuple(ZB * -0.00005), True) * topf)._feed(tr.inputs['Offset'])
    g.link(tr.outputs[0], join.inputs[0])
    # epidermis rim: tube along the cut contour (boolean intersection edges)
    se = g.node('GeometryNodeSeparateGeometry', domain='EDGE'); g.link(mb.outputs['Mesh'], se.inputs['Geometry'])
    g.link(mb.outputs['Intersecting Edges'], se.inputs['Selection'])
    m2c = g.node('GeometryNodeMeshToCurve'); g.link(se.outputs['Selection'], m2c.inputs[0])
    cc = g.node('GeometryNodeCurvePrimitiveCircle'); cc.inputs['Resolution'].default_value = 8; cc.inputs['Radius'].default_value = 0.0005
    c2m = g.node('GeometryNodeCurveToMesh'); g.link(m2c.outputs[0], c2m.inputs['Curve']); g.link(cc.outputs['Curve'], c2m.inputs['Profile Curve'])
    sm2 = g.node('GeometryNodeSetMaterial'); sm2.inputs['Material'].default_value = EPI; g.link(c2m.outputs[0], sm2.inputs[0])
    ss = g.node('GeometryNodeSetShadeSmooth'); g.link(sm2.outputs[0], ss.inputs[0])
    g.link(ss.outputs[0], join.inputs[0])
    g.link(join.outputs[0], go.inputs[0])
    return ng
secm = bpy.data.meshes.new('Section'); SEC = bpy.data.objects.new('Section', secm); sc.collection.objects.link(SEC)
SEC.modifiers.new('Section', 'NODES').node_group = build_section_group()

# fat lobules: fixed points on the section plane, compressed by the same rig, shrunk near the skin
def plane_slice_contains(pt, bvh, dirs):
    """parity test: odd number of crossings along at least 2 in-plane rays"""
    odd = 0
    for d in dirs[:3]:
        n_ = 0; p_ = pt.copy()
        for _ in range(12):
            h = bvh.ray_cast(p_, d)
            if h[0] is None: break
            n_ += 1; p_ = h[0] + d * 1e-6
        odd += n_ % 2
    return odd >= 2
from mathutils.bvhtree import BVHTree
LSm = LS.data
bvh = BVHTree.FromPolygons([v.co for v in LSm.vertices], [p.vertices[:] for p in LSm.polygons])
dirs = [(ZB * math.cos(a) + A * math.sin(a)).normalized() for a in (0.3, 1.9, 3.5, 5.0)]
pts = []
tries = 0
import collections; rej = collections.Counter()
while len(pts) < 1400 and tries < 40000:
    tries += 1
    p = Lm + A * random.uniform(-0.015, 0.015) + ZB * random.uniform(-0.028, BOX_HI)
    if p.dot(ZB) - Lm.dot(ZB) > BOX_HI - 0.002: continue
    if not plane_slice_contains(p, bvh, dirs): rej['out'] += 1; continue
    loc, nrm, idx, dist = bvh.find_nearest(p)
    r = random.uniform(0.0006, 0.0013) * (1.0 + 0.2 * (1 if (p - Lm).length < 0.015 else 0))
    if dist < 0.0019 + r * 0.6: rej['dist'] += 1; continue
    q = p - O; hA = q.dot(A); rho = (q - A * hA).length
    if rho < RCH + 0.0012 + r * 0.5: continue           # keep the channel lining clear
    if any((p - c).length < (r + rr) * 0.92 for c, rr in pts): rej['ovl'] += 1; continue
    pts.append((p, r))
print('lobules', len(pts), dict(rej), tries)
lbm = bpy.data.meshes.new('Lobules'); lbm.from_pydata([tuple(p) for p, r in pts], [], [])
la = lbm.attributes.new('rad', 'FLOAT', 'POINT'); lc = lbm.attributes.new('cls', 'FLOAT', 'POINT')
for i, (p, r) in enumerate(pts): la.data[i].value = r; lc.data[i].value = 3.0
LOB = bpy.data.objects.new('Lobules', lbm); sc.collection.objects.link(LOB)
add_deform(LOB)
def build_lobule_group():
    ng = bpy.data.node_groups.new('LobulesGN', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    g = G(ng); gi = g.node('NodeGroupInput'); go = g.node('NodeGroupOutput')
    src = g.node('GeometryNodeObjectInfo'); src.inputs['Object'].default_value = LS; src.transform_space = 'RELATIVE'
    px = g.node('GeometryNodeProximity', target_element='FACES'); g.link(src.outputs['Geometry'], px.inputs[0])
    dist = X(g, px.outputs['Distance'], False)
    ra = g.node('GeometryNodeInputNamedAttribute', data_type='FLOAT'); ra.inputs['Name'].default_value = 'rad'
    rad = X(g, ra.outputs['Attribute'], False)
    k = smooth(g, 0.0016, 0.0030, dist)
    ico = g.node('GeometryNodeMeshIcoSphere'); ico.inputs['Radius'].default_value = 1.0; ico.inputs['Subdivisions'].default_value = 3
    rnd = g.node('FunctionNodeRandomValue', data_type='FLOAT_VECTOR'); rnd.inputs['Min'].default_value = (0, 0, 0); rnd.inputs['Max'].default_value = (0, 0, 6.28)
    al = g.node('FunctionNodeAlignEulerToVector'); al.axis = 'Z'; al.inputs['Vector'].default_value = tuple(Np)
    g.link(rnd.outputs['Value'], al.inputs['Rotation'])
    rs = g.node('FunctionNodeRandomValue', data_type='FLOAT'); rs.inputs['Min'].default_value = 0.85; rs.inputs['Max'].default_value = 1.2
    sx = rad * k * X(g, rs.outputs[0], False)
    scl = gnx.vec3(g, sx, sx * 0.9, sx * 0.32)
    iop = g.node('GeometryNodeInstanceOnPoints'); g.link(gi.outputs[0], iop.inputs['Points']); g.link(ico.outputs['Mesh'], iop.inputs['Instance'])
    g.link(al.outputs[0], iop.inputs['Rotation']); scl._feed(iop.inputs['Scale'])
    sel = f(g, 'GREATER_THAN', k, 0.02); sel._feed(iop.inputs['Selection'])
    ri = g.node('GeometryNodeRealizeInstances'); g.link(iop.outputs[0], ri.inputs[0])
    ss = g.node('GeometryNodeSetShadeSmooth'); g.link(ri.outputs[0], ss.inputs[0])
    sm = g.node('GeometryNodeSetMaterial'); sm.inputs['Material'].default_value = FAT; g.link(ss.outputs[0], sm.inputs[0])
    tr = g.node('GeometryNodeTransform'); g.link(sm.outputs[0], tr.inputs[0]); tr.inputs['Translation'].default_value = tuple(Np * 0.00008)
    g.link(tr.outputs[0], go.inputs[0])
    return ng
LOB.modifiers.new('Lobules', 'NODES').node_group = build_lobule_group()

# vessels: branching curves in the upper part of the section (outside the deforming zone), our own fan layout
cu = bpy.data.curves.new('Vessels', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1.0; cu.bevel_resolution = 3
cu.use_fill_caps = True
def vessel(p0, d0, length, rad, depth):
    pts_ = [p0]; d = d0.normalized(); p = p0.copy()
    nseg = 8
    for i in range(nseg):
        d = (d + (A * random.uniform(-0.35, 0.35) + ZB * random.uniform(-0.25, 0.25))).normalized()
        d = (d - Np * d.dot(Np)).normalized()
        p = p + d * (length / nseg)
        q = p - O; hA = q.dot(A)
        loc, nrm, idx, dist = bvh.find_nearest(p)
        rho_ = (q - A * hA).length
        if dist < 0.0016 or (p - Lm).dot(ZB) > BOX_HI - 0.0015 or hA < T * 0.5 - 0.005 or rho_ < RCH + 0.0016 \
                or not plane_slice_contains(p, bvh, dirs): break
        pts_.append(p.copy())
    if len(pts_) < 3: return
    sp = cu.splines.new('POLY'); sp.points.add(len(pts_) - 1)
    for i, pp in enumerate(pts_):
        pp = pp + Np * 0.00012
        sp.points[i].co = tuple(pp) + (1,); sp.points[i].radius = rad * (1 - 0.55 * i / len(pts_))
    if depth > 0:
        for k in range(2):
            j = random.randint(1, len(pts_) - 2)
            nd_ = (pts_[j + 1] - pts_[j]).normalized()
            br = (nd_ + (A if k else -A) * 0.9).normalized()
            vessel(pts_[j], br, length * 0.55, rad * 0.6, depth - 1)
for k in range(7):
    up = k < 3
    base = Lm + ZB * (random.uniform(0.010, 0.014) if up else random.uniform(-0.022, -0.012)) + A * random.uniform(-0.002, 0.012)
    if not plane_slice_contains(base, bvh, dirs): continue
    vessel(base, ((-ZB if up else ZB) * 0.3 + A * random.choice((-1, 1))), 0.02, 0.0005, 2)
cu.splines.update() if hasattr(cu.splines, 'update') else None
VSL = bpy.data.objects.new('Vessels', cu); sc.collection.objects.link(VSL); cu.materials.append(VES)
cu.bevel_depth = 0.001
for sp in cu.splines:
    for p in sp.points: pass
print('vessel splines', len(cu.splines))

# ---------------------------------------------------------------- hair curves hanging behind / below the lobe
hm_ = H.data
img = bpy.data.images.get('model_basecolor')
import numpy as np
pix = None
if img:
    _buf = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32); img.pixels.foreach_get(_buf)
    pix = _buf.reshape(img.size[1], img.size[0], 4)
uvl = hm_.uv_layers.active.data
roots = []
cands = []
for p in hm_.polygons:
    c = p.center
    rel = c - Lm
    if not (-0.11 < rel.z < 0.045 and rel.dot(Np) > -0.005 and 0.15 < c.x < 0.27 and (c - Lm).length > 0.03): continue
    if _lb[p.vertices[0]] > 0.5: continue
    u_, v_ = uvl[p.loop_start].uv
    if pix is not None:
        col = pix[min(img.size[1] - 1, int(v_ * img.size[1])), min(img.size[0] - 1, int(u_ * img.size[0]))]
        if 0.2126 * col[0] + 0.7152 * col[1] + 0.0722 * col[2] > 0.09: continue
    cands.append((c.copy(), p.normal.copy()))
random.shuffle(cands)
print('hair root candidates', len(cands))
NSTR = 9000
crv = bpy.data.hair_curves.new('Hair') if hasattr(bpy.data, 'hair_curves') else None
HP = 14
strands = []
for i in range(NSTR):
    if not cands: break
    c, nrm = cands[i % len(cands)]
    jit = Vector((random.gauss(0, 0.002), random.gauss(0, 0.002), random.gauss(0, 0.002)))
    p = c + nrm * 0.0008 + jit
    L = random.uniform(0.09, 0.2)
    d = Vector((random.gauss(0, 0.08), random.gauss(0, 0.08), -1)).normalized()
    clump = random.randint(0, 60); random.seed(clump * 31 + 5); cd = Vector((random.gauss(0, 0.12), random.gauss(0, 0.12), 0)); random.seed(i * 7 + 3)
    pts_ = []
    for k in range(HP):
        t = k / (HP - 1)
        pts_.append(p + d * (L * t) + cd * (L * t * t) + nrm * (0.004 * t) + Vector((0, 0, 0)))
    strands.append(pts_)
hc = bpy.data.hair_curves.new('Hair')
hc.add_curves([HP] * len(strands))
posattr = hc.attributes['position'].data
k = 0
for s_ in strands:
    for p in s_:
        posattr[k].vector = p; k += 1
rad_ = hc.attributes.new('radius', 'FLOAT', 'POINT') if 'radius' not in hc.attributes else hc.attributes['radius']
k = 0
for s_ in strands:
    for j in range(HP):
        rad_.data[k].value = 0.00028 * (1 - 0.7 * j / (HP - 1)); k += 1
HAIR = bpy.data.objects.new('Hair', hc); sc.collection.objects.link(HAIR)
hmat, hnt = mat('HairMat'); hnt.nodes.clear(); hg = G(hnt)
ho = hg.node('ShaderNodeOutputMaterial'); hb = hg.node('ShaderNodeBsdfHairPrincipled')
try: hb.model = 'HUANG'
except Exception: pass
hb.parametrization = 'MELANIN'
hb.inputs['Melanin'].default_value = 0.62; hb.inputs['Melanin Redness'].default_value = 0.55
hb.inputs['Roughness'].default_value = 0.32; hb.inputs['Random Color'].default_value = 0.15
hb.inputs['Random Roughness'].default_value = 0.2
hg.link(hb.outputs[0], ho.inputs[0])
hc.materials.append(hmat)
# gentle sway: a GN noise offset whose phase is a keyed input (follows retimes)
def build_sway():
    ng = bpy.data.node_groups.new('HairSway', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    g = G(ng); gi = g.node('NodeGroupInput'); go = g.node('NodeGroupOutput')
    P = X(g, g.node('GeometryNodeInputPosition').outputs[0], True)
    nz = g.node('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = 14.0
    P._feed(nz.inputs['Vector'])
    ph = g.node('GeometryNodeObjectInfo'); ph.inputs['Object'].default_value = PHASE
    sep(g, X(g, ph.outputs['Location'], True))[0]._feed(nz.inputs['W'])
    pr = g.node('GeometryNodeSplineParameter')
    amp = X(g, pr.outputs['Factor'], False) * 0.006
    off = (X(g, nz.outputs['Color'], True) - (0.5, 0.5, 0.5)) * amp
    sp = g.node('GeometryNodeSetPosition'); g.link(gi.outputs[0], sp.inputs['Geometry']); off._feed(sp.inputs['Offset'])
    g.link(sp.outputs[0], go.inputs[0])
    return ng
PHASE = empty('HairPhase')
sw = HAIR.modifiers.new('Sway', 'NODES'); sw.node_group = build_sway()
print('hair strands', len(strands))

# ---------------------------------------------------------------- lights, world (aqua backdrop for camera rays only)
def area(name, loc, target, size, energy, col, spread=None):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = energy; l.color = col
    if spread: l.spread = math.radians(spread)
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
KEY = area('Key', Lm + Vector((0.10, -0.12, 0.16)), Lm, 0.14, 0.42, (1.0, 0.82, 0.66), 70)
UNDER = area('KeyUnder', Lm + Vector((-0.02, -0.12, -0.13)), O, 0.07, 0.80, (1.0, 0.88, 0.78))
RIM = area('Rim', Lm + Vector((0.06, 0.16, 0.06)), Lm, 0.08, 0.55, (0.55, 0.92, 1.0))
REARF = area('RearFill', O + (N - Vector((0, 0, 0.8)) - Vector((0, 0.2, 0))).normalized() * 0.09 + Vector((0, -0.02, 0.0)), O, 0.05, 0.45, (1.0, 0.93, 0.88))
gl = bpy.data.lights.new('RearGlint', 'POINT'); gl.energy = 0.08; gl.shadow_soft_size = 0.002; gl.color = (1.0, 0.96, 0.9)
GL = bpy.data.objects.new('RearGlint', gl); sc.collection.objects.link(GL); GL.location = O + N * 0.05 - Vector((0, 0, 0.035)) - Vector((0, 0.015, 0))
GLINT = area('Glint', Lm + Vector((0.03, -0.14, 0.09)), Lm, 0.008, 0.25, (1.0, 0.97, 0.92))
try: GLINT.visible_diffuse = False
except Exception: pass
FILL = area('Fill', Lm + Vector((0.16, -0.02, -0.02)), Lm, 0.12, 0.05, (1.0, 0.90, 0.80))
wd = bpy.data.worlds.new('Backdrop'); sc.world = wd; wd.use_nodes = True
wt = wd.node_tree; wt.nodes.clear(); g = G(wt)
wo = g.node('ShaderNodeOutputWorld')
tc = g.node('ShaderNodeTexCoord')
win = X(g, tc.outputs['Window'], True)
wx, wy, _ = sep(g, win)
dx = (wx - 0.5) * 1.0; dy = (wy - 0.56) * (1920 / 1080)
rr = f(g, 'SQRT', dx * dx + dy * dy)
gl = smooth(g, 0.95, 0.05, rr)
BG_EDGE = (0.0, 0.0, 0.0, 1); BG_CEN = (0.0, 0.0, 0.0, 1)
bgc = g.node('ShaderNodeMix', data_type='RGBA'); gl._feed(bgc.inputs['Factor'])
bgc.inputs[6].default_value = (0.03, 0.62, 0.68, 1); bgc.inputs[7].default_value = (0.47, 0.68, 0.75, 1)
bgc.name = 'BackdropMix'
cam_bg = g.node('ShaderNodeBackground'); g.link(bgc.outputs[2], cam_bg.inputs[0]); cam_bg.inputs[1].default_value = 1.0
amb = g.node('ShaderNodeBackground'); amb.inputs[0].default_value = (0.25, 0.55, 0.6, 1); amb.inputs[1].default_value = 0.08
lp = g.node('ShaderNodeLightPath')
mxw = g.node('ShaderNodeMixShader'); g.link(lp.outputs['Is Camera Ray'], mxw.inputs[0])
g.link(amb.outputs[0], mxw.inputs[1]); g.link(cam_bg.outputs[0], mxw.inputs[2]); g.link(mxw.outputs[0], wo.inputs[0])

# ---------------------------------------------------------------- render settings
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = FPS; sc.frame_start = 1; sc.frame_end = F(23.55)
r.engine = 'CYCLES'
cy = sc.cycles
cy.device = 'CPU'; cy.samples = 96; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.03
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 8; cy.diffuse_bounces = 3; cy.glossy_bounces = 4; cy.transmission_bounces = 6; cy.transparent_max_bounces = 12
cy.caustics_reflective = False; cy.caustics_refractive = False
cy.blur_glossy = 1.0
r.use_persistent_data = True
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
r.film_transparent = False
sc.view_settings.view_transform = 'AgX'
for lk in ('AgX - Medium High Contrast', 'Medium High Contrast', 'AgX - Punchy', 'Punchy'):
    try: sc.view_settings.look = lk; break
    except Exception: pass
sc.view_settings.exposure = -1.2
r.image_settings.file_format = 'PNG'
r.compositor_device = 'CPU'
ct = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ct
ct.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
rl = ct.nodes.new('CompositorNodeRLayers'); gl_ = ct.nodes.new('CompositorNodeGlare')
for k_, v_ in (('Type', 'Fog Glow'), ('Quality', 'Medium')):
    try: gl_.inputs[k_].default_value = v_
    except Exception as ex: print('glare attr', k_, ex)
for nm_, v_ in (('Threshold', 1.0), ('Strength', 0.45), ('Size', 0.3)):
    if nm_ in gl_.inputs: gl_.inputs[nm_].default_value = v_
go_ = ct.nodes.new('NodeGroupOutput')
ct.links.new(rl.outputs['Image'], gl_.inputs['Image'])
cv_ = ct.nodes.new('CompositorNodeCurveRGB')
cm_ = cv_.mapping.curves[3]
cm_.points[0].location = (0.0, 0.0); cm_.points[1].location = (1.0, 1.0)
cm_.points.new(0.11, 0.02); cm_.points.new(0.45, 0.41); cm_.points.new(0.80, 0.86)
cv_.mapping.update()
ct.links.new(gl_.outputs['Image'], cv_.inputs['Image'])
em_ = ct.nodes.new('CompositorNodeEllipseMask')
for nm_, v_ in (('Width', 1.15), ('Height', 1.05)):
    if nm_ in em_.inputs: em_.inputs[nm_].default_value = v_
bl_ = ct.nodes.new('CompositorNodeBlur')
for nm_, v_ in (('Size', (160, 160)),):
    try: bl_.inputs[nm_].default_value = v_
    except Exception as ex: print('blur', ex, [i.name for i in bl_.inputs])
ct.links.new(em_.outputs[0], bl_.inputs[0])
mx_ = ct.nodes.new('ShaderNodeMix'); mx_.data_type = 'RGBA'; mx_.blend_type = 'MULTIPLY'
mr_ = ct.nodes.new('ShaderNodeMapRange'); mr_.inputs['To Min'].default_value = 0.80; mr_.inputs['To Max'].default_value = 1.0
ct.links.new(bl_.outputs[0], mr_.inputs['Value'])
bw_ = ct.nodes.new('CompositorNodeRGBToBW')
ct.links.new(cv_.outputs['Image'], bw_.inputs[0])
ds_ = ct.nodes.new('ShaderNodeMix'); ds_.data_type = 'RGBA'; ds_.blend_type = 'MIX'; ds_.inputs['Factor'].default_value = 0.2
ct.links.new(cv_.outputs['Image'], ds_.inputs[6]); ct.links.new(bw_.outputs[0], ds_.inputs[7])
ct.links.new(ds_.outputs[2], mx_.inputs[6])
ct.links.new(mr_.outputs[0], mx_.inputs[7]); mx_.inputs['Factor'].default_value = 1.0
ct.links.new(mx_.outputs[2], go_.inputs[0])
print('comp nodes', [n.bl_idname for n in ct.nodes])
print('glare inputs', [i.name for i in gl_.inputs])
r.filepath = '//render/EarringBuried_'
json.dump({'O': tuple(O), 'A': tuple(A), 'T': T, 'Np': tuple(Np), 'ZB': tuple(ZB), 'Lm': tuple(Lm), 'N': tuple(N), 'U': tuple(U), 'V': tuple(V)},
          open(os.path.join(HERE, 'frame.json'), 'w'), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('BUILD_DONE', OUT)
