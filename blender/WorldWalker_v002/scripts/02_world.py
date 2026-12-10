"""WorldWalker v001 stage A2: the small Earth, the route line, the five human-scale sites, the props, sun, sky and camera.
blender -b chars.blend --python 02_world.py -- <glb_dir> <out.blend>
Planet space (children of the empty WORLD): globe radius R = 40 m at the planet origin, real continents from the CC-BY
Earth texture (used as a colour/land mask), sites on its surface (lib_world.SITES). See lib_world.py for the WORLD trick."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler, noise
HERE = os.path.dirname(os.path.abspath(__file__)); PKG = os.path.dirname(HERE)
exec(open(os.path.join(HERE, "lib_build.py")).read())
exec(open(os.path.join(HERE, "lib_world.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT = a[0], a[1]
random.seed(20)
sc = bpy.context.scene
sc.render.fps = 60
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
LOGO_W = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_white.png"
LOGO_D = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_dark.png"

def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_PLANET, C_SITE, C_PROP = col("PLANET"), col("SITES"), col("PROPS")
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o); return o

WORLD = bpy.data.objects.new("WORLD", None); C_PLANET.objects.link(WORLD)
def P(o, c=C_SITE):
    """put o in planet space (child of WORLD, its current matrix is a planet-space matrix)"""
    to_col(o, c); M = o.matrix_world.copy(); o.parent = WORLD; o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_basis = M
    return o
def place(o, site, x, y, h=0.0, yaw=0.0, scale=1.0):
    o.matrix_world = frame_at(site, x, y, h, yaw) @ Matrix.Scale(scale, 4); return P(o)

def nodes(m):
    m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    return nt, nt.nodes["Material Output"]
def N(nt, t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items():
        if k in n.inputs: n.inputs[k].default_value = v
        else: setattr(n, k, v)
    return n
def lk(nt, a, b): nt.links.new(a, b)
def math_n(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
    if isinstance(a, (int, float)): n.inputs[0].default_value = a
    else: lk(nt, a, n.inputs[0])
    if b is not None:
        if isinstance(b, (int, float)): n.inputs[1].default_value = b
        else: lk(nt, b, n.inputs[1])
    return n.outputs[0]
def mixc(nt, fac, a, b):
    n = nt.nodes.new("ShaderNodeMix"); n.data_type = 'RGBA'
    if isinstance(fac, (int, float)): n.inputs["Factor"].default_value = fac
    else: lk(nt, fac, n.inputs["Factor"])
    for sock, v in ((n.inputs[6], a), (n.inputs[7], b)):
        if isinstance(v, tuple): sock.default_value = (*v, 1) if len(v) == 3 else v
        else: lk(nt, v, sock)
    return n.outputs[2]

# ================================================================== the globe
before = set(bpy.data.images); bobj = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, "earth.glb"))
for o in [o for o in bpy.data.objects if o not in bobj]: bpy.data.objects.remove(o, do_unlink=True)
cand = [im for im in bpy.data.images if im not in before and tuple(im.size) == (1024, 512)]
img_earth = cand[0]; img_earth.name = "earth_color"
for im in cand[1:]: bpy.data.images.remove(im)

bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=384, v_segments=192, radius=R)
uvl = bm.loops.layers.uv.new("UVMap")
hole_c = L("CASPIAN", 0.0, 0.0); HOLE_R = 6.2
kill = []
for f in bm.faces:
    us = []
    for lp in f.loops:
        la, lo = latlon(lp.vert.co); us.append([(lo + 180) / 360, (90 - la) / 180])
    umin = min(u[0] for u in us)
    for u in us:
        if u[0] - umin > 0.5: u[0] -= 1.0
    for lp, u in zip(f.loops, us): lp[uvl].uv = u
    if (f.calc_center_median() - hole_c).length < HOLE_R: kill.append(f)
bm.faces.index_update(); bmh = bm.copy(); bmh.faces.index_update()
keep_ids = {f.index for f in kill}
bmesh.ops.delete(bmh, geom=[f for f in bmh.faces if f.index not in keep_ids], context='FACES')
meh = bpy.data.meshes.new("HolePatch"); bmh.to_mesh(meh); bmh.free()
bmesh.ops.delete(bm, geom=kill, context='FACES')
me = bpy.data.meshes.new("Globe"); bm.to_mesh(me); bm.free()
GLOBE = bpy.data.objects.new("Globe", me); C_PLANET.objects.link(GLOBE)
for p in me.polygons: p.use_smooth = True
P(GLOBE, C_PLANET)

m_globe = bpy.data.materials.new("M_Globe"); nt, out = nodes(m_globe)
uv = N(nt, "ShaderNodeUVMap", uv_map="UVMap")
tex = N(nt, "ShaderNodeTexImage", image=img_earth, interpolation='Cubic', extension='EXTEND'); lk(nt, uv.outputs[0], tex.inputs[0])
sep = N(nt, "ShaderNodeSeparateColor"); lk(nt, tex.outputs[0], sep.inputs[0])
mx_rg = math_n(nt, 'MAXIMUM', sep.outputs[0], sep.outputs[1])
s_land = math_n(nt, 'SUBTRACT', mx_rg, math_n(nt, 'MULTIPLY', sep.outputs[2], 0.75))
landm = N(nt, "ShaderNodeMapRange"); landm.inputs[1].default_value = -0.03; landm.inputs[2].default_value = 0.03
lk(nt, s_land, landm.inputs[0]); LAND = landm.outputs[0]
hsv = N(nt, "ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 1.6; hsv.inputs["Value"].default_value = 1.45
lk(nt, tex.outputs[0], hsv.inputs["Color"])
# small-scale land detail so low flights never read as a blurred texture
tc = N(nt, "ShaderNodeTexCoord")
nz = N(nt, "ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 6.0
lk(nt, tc.outputs["Object"], nz.inputs["Vector"])
nz2 = N(nt, "ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 9.0; nz2.inputs["Detail"].default_value = 3.0
lk(nt, tc.outputs["Object"], nz2.inputs["Vector"])
dmul = mixc(nt, 0.0, (0.75, 0.75, 0.75), (1.25, 1.2, 1.1)); lk(nt, nz.outputs["Fac"], dmul.node.inputs["Factor"])
landcol = N(nt, "ShaderNodeMix"); landcol.data_type = 'RGBA'; landcol.blend_type = 'MULTIPLY'; landcol.inputs["Factor"].default_value = 1.0
lk(nt, hsv.outputs[0], landcol.inputs[6]); lk(nt, dmul, landcol.inputs[7])
lum = math_n(nt, 'MULTIPLY', math_n(nt, 'ADD', sep.outputs[1], sep.outputs[2]), 2.2)
oc = mixc(nt, lum, (0.004, 0.10, 0.36), (0.0, 0.48, 0.62))
pl = N(nt, "ShaderNodeBsdfPrincipled"); po = N(nt, "ShaderNodeBsdfPrincipled")
lk(nt, landcol.outputs[2], pl.inputs["Base Color"]); pl.inputs["Roughness"].default_value = 0.85
lk(nt, oc, po.inputs["Base Color"]); po.inputs["Roughness"].default_value = 0.38
bpn = N(nt, "ShaderNodeBump"); bpn.inputs["Strength"].default_value = 0.35; bpn.inputs["Distance"].default_value = 0.05
lk(nt, nz2.outputs["Fac"], bpn.inputs["Height"]); lk(nt, bpn.outputs[0], pl.inputs["Normal"])
wv = N(nt, "ShaderNodeTexNoise"); wv.inputs["Scale"].default_value = 3.0; wv.inputs["Detail"].default_value = 4.0
lk(nt, tc.outputs["Object"], wv.inputs["Vector"])
bpo = N(nt, "ShaderNodeBump"); bpo.inputs["Strength"].default_value = 0.12; bpo.inputs["Distance"].default_value = 0.02
lk(nt, wv.outputs["Fac"], bpo.inputs["Height"]); lk(nt, bpo.outputs[0], po.inputs["Normal"])
ms = N(nt, "ShaderNodeMixShader"); lk(nt, LAND, ms.inputs[0]); lk(nt, po.outputs[0], ms.inputs[1]); lk(nt, pl.outputs[0], ms.inputs[2])
lk(nt, ms.outputs[0], out.inputs["Surface"])
me.materials.append(m_globe)
HP_ = bpy.data.objects.new("HolePatch", meh); C_PLANET.objects.link(HP_); meh.materials.append(m_globe)
for p in meh.polygons: p.use_smooth = True
P(HP_, C_PLANET)

# a thin cloud shell would block the low shots: instead a few soft cloud puffs float high over open ocean (wide views only)
m_cloud = mat("M_Cloud", (1, 1, 1), rough=1.0); m_cloud.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.0
for k, (la, lo) in enumerate([] and [(-30, -120), (-20, -30), (10, -40), (30, -45), (0, -140), (35, 165), (-40, 80), (20, 80), (-5, 60),
                              (50, -30), (-55, -20), (5, 170), (25, -150), (-15, 120)]):
    pts = []
    bm = bmesh.new()
    for j in range(5):
        c = Vector((random.uniform(-1.8, 1.8), random.uniform(-0.9, 0.9), random.uniform(0, 0.4)))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=random.uniform(0.9, 1.6), matrix=Matrix.Translation(c) @ Matrix.Diagonal(Vector((1, 1, 0.55, 1))))
    me_ = bpy.data.meshes.new("Cloud%d" % k); bm.to_mesh(me_); bm.free()
    o = bpy.data.objects.new("Cloud%d" % k, me_); sc.collection.objects.link(o); me_.materials.append(m_cloud)
    for p in me_.polygons: p.use_smooth = True
    z = nvec(la, lo); y = (Vector((0, 0, 1)) - z * z.z).normalized(); x = y.cross(z)
    M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = z * (R + 7.0 + random.uniform(0, 3))
    o.matrix_world = M @ Matrix.Scale(1.4, 4); P(o, C_PLANET)

# ================================================================== the route line (grows by bevel_factor_end, keyed in stage B)
def curve_obj(name, pts, radius, m):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p_, q in zip(sp.points, pts): p_.co = (*q, 1)
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); cu.materials.append(m)
    return P(o, C_PLANET)
m_line = bpy.data.materials.new("M_RouteLine"); nt, out = nodes(m_line)
em = N(nt, "ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.03, 0.02, 1); em.inputs["Strength"].default_value = 9.0
pb_ = N(nt, "ShaderNodeBsdfPrincipled"); pb_.inputs["Base Color"].default_value = (1.0, 0.05, 0.02, 1)
pb_.inputs["Emission Color"].default_value = (1.0, 0.012, 0.004, 1); pb_.inputs["Emission Strength"].default_value = 2.6; pb_.name = "LineBSDF"
lk(nt, pb_.outputs[0], out.inputs["Surface"])
RPTS, RARC, RSTART = route_points(lift=0.035)
LINE = curve_obj("RouteLine", RPTS, 0.03, m_line)
LINE.data.bevel_factor_mapping_end = 'SPLINE'; LINE.data.bevel_factor_end = 1.0
sc["ROUTE_LEN"] = RARC[-1]
sc["ROUTE_SITE_START"] = {k: RARC[v] for k, v in RSTART.items()}
# the planned route ("ghost"), a dashed pale line round the whole journey, home included
m_ghost = bpy.data.materials.new("M_GhostLine"); nt, out = nodes(m_ghost)
pg = N(nt, "ShaderNodeBsdfPrincipled"); pg.inputs["Base Color"].default_value = (1.0, 0.85, 0.80, 1)
pg.inputs["Emission Color"].default_value = (1.0, 0.75, 0.70, 1); pg.inputs["Emission Strength"].default_value = 2.5
tr = N(nt, "ShaderNodeBsdfTransparent")
uvn = N(nt, "ShaderNodeTexCoord")
sepg = N(nt, "ShaderNodeSeparateXYZ"); lk(nt, uvn.outputs["UV"], sepg.inputs[0])
dash = math_n(nt, 'GREATER_THAN', math_n(nt, 'FRACT', math_n(nt, 'MULTIPLY', sepg.outputs[0], 1.0)), 0.45)
mg = N(nt, "ShaderNodeMixShader"); lk(nt, dash, mg.inputs[0]); lk(nt, pg.outputs[0], mg.inputs[1]); lk(nt, tr.outputs[0], mg.inputs[2])
lk(nt, mg.outputs[0], out.inputs["Surface"])
GPTS = list(RPTS) + home_points(lift=0.035)[1:]
GHOST = curve_obj("GhostLine", [p * ((R + 0.03) / p.length) for p in GPTS], 0.022, m_ghost)
GARC = [0.0]
for a_, b_ in zip(GPTS, GPTS[1:]): GARC.append(GARC[-1] + (b_ - a_).length)
# dash period ~0.6 m: the curve UV x runs 0..1 along the spline -> scale
for n in m_ghost.node_tree.nodes:
    if n.type == 'MATH' and n.operation == 'MULTIPLY' and n.inputs[1].default_value == 1.0: n.inputs[1].default_value = GARC[-1] / 0.6
GHOST.data.bevel_factor_mapping_end = 'SPLINE'
sc["GHOST_LEN"] = GARC[-1]
# ================================================================== site grounds (discs on the sphere, rim fades into the globe)
def site_disc(name, site, rad, mat_, res=0.25, h=0.004, fade=0.3):
    bm = bmesh.new(); n = int(2 * rad / res)
    vid = {}
    for i in range(n + 1):
        for j in range(n + 1):
            x = -rad + 2 * rad * i / n; y = -rad + 2 * rad * j / n
            if x * x + y * y <= rad * rad * 1.02: vid[(i, j)] = bm.verts.new(L(site, x, y, h))
    for i in range(n):
        for j in range(n):
            q = [vid.get(k) for k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            if all(q): bm.faces.new(q)
    me_ = bpy.data.meshes.new(name); bm.to_mesh(me_); bm.free()
    o = bpy.data.objects.new(name, me_); sc.collection.objects.link(o)
    for p in me_.polygons: p.use_smooth = True
    me_.materials.append(mat_); o["site"] = site; o["rad"] = rad
    return P(o)

def ground_mat(name, c1, c2, scale=3.0, rough=0.9, bump=0.35, c3=None, site=None, rad=8.0, fade=0.3, split=None):
    """procedural ground; alpha fades to 0 over the outer `fade` of the disc so it melts into the globe"""
    m = bpy.data.materials.new(name); nt, out = nodes(m)
    tc = N(nt, "ShaderNodeTexCoord")
    nz = N(nt, "ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 8.0
    lk(nt, tc.outputs["Object"], nz.inputs["Vector"])
    vor = N(nt, "ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = scale * 6; lk(nt, tc.outputs["Object"], vor.inputs["Vector"])
    c = mixc(nt, nz.outputs["Fac"], c1, c2)
    if c3: c = mixc(nt, math_n(nt, 'POWER', vor.outputs["Distance"], 3.0), c, c3)
    p = N(nt, "ShaderNodeBsdfPrincipled"); lk(nt, c, p.inputs["Base Color"]); p.inputs["Roughness"].default_value = rough
    bp = N(nt, "ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.02
    lk(nt, math_n(nt, 'ADD', nz.outputs["Fac"], math_n(nt, 'MULTIPLY', vor.outputs["Distance"], 0.5)), bp.inputs["Height"]); lk(nt, bp.outputs[0], p.inputs["Normal"])
    # radial fade: distance from the site centre in planet space
    cen = L(site, 0, 0)
    vm = N(nt, "ShaderNodeVectorMath"); vm.operation = 'DISTANCE'; lk(nt, tc.outputs["Object"], vm.inputs[0]); vm.inputs[1].default_value = cen
    fdm = N(nt, "ShaderNodeMapRange"); fdm.inputs[1].default_value = rad; fdm.inputs[2].default_value = rad * (1 - fade)
    lk(nt, vm.outputs["Value"], fdm.inputs[0])
    nzf = math_n(nt, 'MULTIPLY', math_n(nt, 'SUBTRACT', nz.outputs["Fac"], 0.5), 0.5)
    alpha = math_n(nt, 'ADD', fdm.outputs[0], nzf, clamp=True)
    trn = N(nt, "ShaderNodeBsdfTransparent")
    mm = N(nt, "ShaderNodeMixShader"); lk(nt, alpha, mm.inputs[0]); lk(nt, trn.outputs[0], mm.inputs[1]); lk(nt, p.outputs[0], mm.inputs[2])
    lk(nt, mm.outputs[0], out.inputs["Surface"])
    return m

# ---- CHILE: windswept Patagonian gravel and tussock, the Andes on the west (-X)
G_CHILE = site_disc("Ground_Chile", "CHILE", 10.0, ground_mat("M_Chile", (0.36, 0.30, 0.12), (0.50, 0.40, 0.18), c3=(0.26, 0.36, 0.10), site="CHILE", rad=10.0, fade=0.85))
# ---- JUNGLE: leaf litter
G_JUNG = site_disc("Ground_Jungle", "JUNGLE", 10.0, ground_mat("M_Jungle", (0.05, 0.16, 0.03), (0.22, 0.13, 0.04), c3=(0.10, 0.32, 0.04), site="JUNGLE", rad=10.0, fade=0.5))
# ---- BERING: tundra shore with snow (y > -2.5); the sea (y < -2.5) is the frozen-sea water under the floes
G_BER = site_disc("Ground_Bering", "BERING", 13.0, ground_mat("M_Tundra", (0.80, 0.86, 0.95), (0.45, 0.42, 0.40), c3=(0.95, 0.97, 1.0), site="BERING", rad=13.0, scale=2.0))
# ---- EUROPE: green meadow
G_EUR = site_disc("Ground_Europe", "EUROPE", 13.0, ground_mat("M_Meadow", (0.10, 0.42, 0.04), (0.30, 0.55, 0.06), c3=(0.55, 0.62, 0.10), site="EUROPE", rad=13.0))

# Bering: cut the shore disc at y = -2.6 (the sea side is water + floes)
def cut_disc(o, keep):
    me_ = o.data; Fi = FR[o["site"]].inverted(); bm = bmesh.new(); bm.from_mesh(me_)
    kill = [v for v in bm.verts if not keep(Fi @ v.co)]
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(me_); bm.free()
cut_disc(G_BER, lambda p: p.y > -2.7 + 0.35 * math.sin(p.x * 1.3))
m_sea = bpy.data.materials.new("M_ColdSea"); nt, out = nodes(m_sea)
ps = N(nt, "ShaderNodeBsdfPrincipled"); ps.inputs["Base Color"].default_value = (0.0, 0.10, 0.25, 1); ps.inputs["Roughness"].default_value = 0.08
ps.inputs["Coat Weight"].default_value = 0.6
tc_ = N(nt, "ShaderNodeTexCoord"); wn = N(nt, "ShaderNodeTexNoise"); wn.inputs["Scale"].default_value = 4.0; lk(nt, tc_.outputs["Object"], wn.inputs["Vector"])
bpw = N(nt, "ShaderNodeBump"); bpw.inputs["Strength"].default_value = 0.15; lk(nt, wn.outputs["Fac"], bpw.inputs["Height"]); lk(nt, bpw.outputs[0], ps.inputs["Normal"])
cen = L("BERING", 0, 0)
vm = N(nt, "ShaderNodeVectorMath"); vm.operation = 'DISTANCE'; lk(nt, tc_.outputs["Object"], vm.inputs[0]); vm.inputs[1].default_value = cen
fdm = N(nt, "ShaderNodeMapRange"); fdm.inputs[1].default_value = 16.0; fdm.inputs[2].default_value = 11.0; lk(nt, vm.outputs["Value"], fdm.inputs[0])
trn = N(nt, "ShaderNodeBsdfTransparent"); mm = N(nt, "ShaderNodeMixShader")
lk(nt, fdm.outputs[0], mm.inputs[0]); lk(nt, trn.outputs[0], mm.inputs[1]); lk(nt, ps.outputs[0], mm.inputs[2]); lk(nt, mm.outputs[0], out.inputs["Surface"])
SEA_B = site_disc("Sea_Bering", "BERING", 16.0, m_sea, res=0.4, h=0.006)
cut_disc(SEA_B, lambda p: p.y < -2.0)

# ---- ice floes on the Bering sea: irregular slabs (top 0.16 m above the sea), the jump gap at y = -6.2 .. -5.2
FLOE_TOP = 0.16
m_ice = mat("M_Ice", (0.86, 0.94, 1.0), rough=0.35, coat=0.5); m_ice.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.15
m_ice.node_tree.nodes["Principled BSDF"].inputs["Subsurface Radius"].default_value = (0.3, 0.6, 1.0)
def floe(name, site, cx, cy, rx, ry, seed, top=FLOE_TOP):
    rnd = random.Random(seed); n = 30; ring = []
    for k in range(n):
        t = 2 * math.pi * k / n; r_ = 1.0 + 0.12 * math.sin(3 * t + seed) + rnd.uniform(-0.10, 0.06)
        ring.append((cx + rx * r_ * math.cos(t), cy + ry * r_ * math.sin(t)))
    bm = bmesh.new()
    top_v = [bm.verts.new(L(site, x, y, top)) for x, y in ring]
    bot_v = [bm.verts.new(L(site, x, y, -0.25)) for x, y in ring]
    bm.faces.new(top_v); bm.faces.new(list(reversed(bot_v)))
    for k in range(n):
        bm.faces.new([top_v[k], bot_v[k], bot_v[(k + 1) % n], top_v[(k + 1) % n]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me_ = bpy.data.meshes.new(name); bm.to_mesh(me_); bm.free()
    o = bpy.data.objects.new(name, me_); sc.collection.objects.link(o); me_.materials.append(m_ice)
    sd = o.modifiers.new("sub", 'SUBSURF'); sd.levels = 1; sd.render_levels = 2
    bv = o.modifiers.new("bev", 'BEVEL'); bv.width = 0.05; bv.segments = 2
    o.modifiers.move(1, 0)
    return P(o)
FLOES = [floe("Floe_A", "BERING", 0.1, -7.3, 2.3, 3.45, 1), floe("Floe_B", "BERING", 4.4, -3.9, 1.6, 1.05, 2),
         floe("Floe_C", "BERING", 3.6, -8.0, 1.4, 1.8, 3), floe("Floe_D", "BERING", -3.6, -7.4, 1.5, 2.2, 4),
         floe("Floe_E", "BERING", 3.4, -4.2, 1.1, 1.0, 5), floe("Floe_F", "BERING", -3.9, -3.6, 1.3, 1.1, 6),
         floe("Floe_G", "BERING", 1.5, -13.4, 2.5, 1.6, 7), floe("Floe_H", "BERING", -2.8, -12.0, 1.5, 1.4, 8),
         floe("Floe_I", "BERING", 5.5, -11.5, 1.6, 2.0, 9), floe("Floe_J", "BERING", -5.6, -10.5, 1.4, 1.8, 10)]
sc["FLOE_TOP"] = FLOE_TOP
sc["JUMP_GAP"] = (-3.9, -2.75)      # local y of the water between Floe_A (ends ~-3.9 at x=0) and the shore (from ~-2.75)

# ---- CASPIAN: the open sea with waves; a deep basin under it (the camera dives through the surface)
m_basin = bpy.data.materials.new("M_Basin"); nt, out = nodes(m_basin)
tcb = N(nt, "ShaderNodeTexCoord"); vb = N(nt, "ShaderNodeVectorMath"); vb.operation = 'DISTANCE'
lk(nt, tcb.outputs["Object"], vb.inputs[0]); vb.inputs[1].default_value = Vector((0, 0, 0))
mrb = N(nt, "ShaderNodeMapRange"); mrb.inputs[1].default_value = R - 4.0; mrb.inputs[2].default_value = R - 0.3; lk(nt, vb.outputs["Value"], mrb.inputs[0])
cb = mixc(nt, mrb.outputs[0], (0.0, 0.05, 0.16), (0.0, 0.42, 0.55))
pbn = N(nt, "ShaderNodeBsdfPrincipled"); pbn.inputs["Roughness"].default_value = 0.9
emb = N(nt, "ShaderNodeEmission"); emb.inputs["Strength"].default_value = 1.6; lk(nt, cb, emb.inputs["Color"]); lk(nt, cb, pbn.inputs["Base Color"])
msb = N(nt, "ShaderNodeAddShader"); lk(nt, pbn.outputs[0], msb.inputs[0]); lk(nt, emb.outputs[0], msb.inputs[1]); lk(nt, msb.outputs[0], out.inputs["Surface"])
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=HOLE_R + 0.6)
for v in bm.verts:
    if v.co.z > 0: v.co.z = 0.0
    else: v.co.z *= 0.75
lid = [f for f in bm.faces if all(abs(v.co.z) < 1e-5 for v in f.verts)]
bmesh.ops.delete(bm, geom=lid, context='FACES')     # open bowl: no lid over the water
me_ = bpy.data.meshes.new("Basin"); bm.to_mesh(me_); bm.free()
BASIN = bpy.data.objects.new("Basin", me_); sc.collection.objects.link(BASIN); me_.materials.append(m_basin)
for p in me_.polygons: p.use_smooth = True
BASIN.matrix_world = frame_at("CASPIAN", 0, 0, -0.12); P(BASIN)
# water surface: a grid on the sphere with a moving noise displacement (the texture space is an empty keyed in stage B)
m_water = bpy.data.materials.new("M_Water"); nt, out = nodes(m_water)
pw = N(nt, "ShaderNodeBsdfPrincipled"); pw.inputs["Base Color"].default_value = (0.05, 0.62, 0.72, 1); pw.inputs["Roughness"].default_value = 0.02
pw.inputs["Transmission Weight"].default_value = 0.96
rip = N(nt, "ShaderNodeTexNoise"); rip.inputs["Scale"].default_value = 9.0; rip.inputs["Detail"].default_value = 6.0
bpr = N(nt, "ShaderNodeBump"); bpr.inputs["Strength"].default_value = 0.25
lk(nt, N(nt, "ShaderNodeTexCoord").outputs["Object"], rip.inputs["Vector"]); lk(nt, rip.outputs["Fac"], bpr.inputs["Height"]); lk(nt, bpr.outputs[0], pw.inputs["Normal"]); pw.inputs["IOR"].default_value = 1.33
tcw = N(nt, "ShaderNodeTexCoord"); vw = N(nt, "ShaderNodeVectorMath"); vw.operation = 'DISTANCE'; lk(nt, tcw.outputs["Object"], vw.inputs[0])
vw.inputs[1].default_value = L("CASPIAN", 0, 0)
mrw = N(nt, "ShaderNodeMapRange"); mrw.inputs[1].default_value = 5.2; mrw.inputs[2].default_value = 6.6; lk(nt, vw.outputs["Value"], mrw.inputs[0])
po2 = N(nt, "ShaderNodeBsdfPrincipled"); po2.inputs["Base Color"].default_value = (0.0, 0.45, 0.62, 1); po2.inputs["Roughness"].default_value = 0.06
po2.inputs["Coat Weight"].default_value = 0.5
# see-through stylised water: Fresnel mix of a sharp gloss over a turquoise-tinted transparency (the swimmer reads below)
gl_ = N(nt, "ShaderNodeBsdfGlossy"); gl_.inputs["Roughness"].default_value = 0.03; lk(nt, bpr.outputs[0], gl_.inputs["Normal"])
tt_ = N(nt, "ShaderNodeBsdfTransparent"); tt_.inputs["Color"].default_value = (0.45, 0.88, 0.92, 1)
fr_ = N(nt, "ShaderNodeLayerWeight"); fr_.inputs["Blend"].default_value = 0.25; lk(nt, bpr.outputs[0], fr_.inputs["Normal"])
mxw = N(nt, "ShaderNodeMixShader"); lk(nt, fr_.outputs["Fresnel"], mxw.inputs[0]); lk(nt, tt_.outputs[0], mxw.inputs[1]); lk(nt, gl_.outputs[0], mxw.inputs[2])
pw = mxw
mw1 = N(nt, "ShaderNodeMixShader"); lk(nt, mrw.outputs[0], mw1.inputs[0]); lk(nt, pw.outputs[0], mw1.inputs[1]); lk(nt, po2.outputs[0], mw1.inputs[2])
vf = N(nt, "ShaderNodeMapRange"); vf.inputs[1].default_value = 7.4; vf.inputs[2].default_value = 6.6; lk(nt, vw.outputs["Value"], vf.inputs[0])
trw = N(nt, "ShaderNodeBsdfTransparent"); mw2 = N(nt, "ShaderNodeMixShader")
lk(nt, vf.outputs[0], mw2.inputs[0]); lk(nt, trw.outputs[0], mw2.inputs[1]); lk(nt, mw1.outputs[0], mw2.inputs[2]); lk(nt, mw2.outputs[0], out.inputs["Surface"])
SEA_C = site_disc("Sea_Caspian", "CASPIAN", 11.0, m_water, res=0.12, h=0.0)
WAVE_EMPTY = bpy.data.objects.new("WaveSpace", None); sc.collection.objects.link(WAVE_EMPTY); WAVE_EMPTY.matrix_world = FR["CASPIAN"]; P(WAVE_EMPTY)
wt = bpy.data.textures.new("WaveNoise", 'CLOUDS'); wt.noise_scale = 0.35; wt.noise_depth = 2
dw = SEA_C.modifiers.new("waves", 'DISPLACE'); dw.texture = wt; dw.texture_coords = 'OBJECT'; dw.texture_coords_object = WAVE_EMPTY
dw.strength = 0.07; dw.mid_level = 0.5; dw.direction = 'NORMAL'
sc["WATER_LEVEL"] = 0.0

# ================================================================== props (imported assets)
def imp_site(fn, name, dim, axis=2, keep=None):
    o = imp(os.path.join(GLB, fn), name, target_dim=dim, axis=axis, keep=keep); soften(o, rough_min=0.4); return o
# JUNGLE dressing: a cleared lane for the camera on +X (x 0.7..3.4); dense plants on -X, ahead and behind, far +X
PALM = imp_site("palm.glb", "Palm_src", 5.5); PL1 = imp_site("plant1.glb", "Plant1_src", 1.3); PL2 = imp_site("plant2.glb", "Plant2_src", 1.1)
FERN = imp_site("fern.glb", "Fern_src", 0.9)
for o in (PALM, PL1, PL2, FERN): o.hide_render = True; o.hide_viewport = True; to_col(o, C_PROP)
def inst(src, name, site, x, y, yaw, s):
    o = src.copy(); o.name = name; o.hide_render = False; o.hide_viewport = False; sc.collection.objects.link(o)
    return place(o, site, x, y, -0.02, yaw, s)
rnd = random.Random(5)
JPLANTS = []
for k in range(70):
    x = rnd.uniform(-9, 9); y = rnd.uniform(-9, 9)
    if -0.9 < x < 3.6 and -7 < y < 6.5: continue
    if -2.2 < x < 5.0 and y > 2.5: continue      # the exit corridor the camera rises through      # the walking path and the camera lane stay clear
    if x * x + y * y > 85: continue
    src = rnd.choice([PALM, PL1, PL1, PL2, PL2, FERN, FERN])
    s = rnd.uniform(0.8, 1.3) * (1.0 if src is not PALM else rnd.uniform(0.9, 1.25))
    JPLANTS.append(inst(src, "Jungle_%02d" % k, "JUNGLE", x, y, rnd.uniform(0, 360), s))
for k, (x, y) in enumerate([(-1.6, -4.0), (-1.4, 0.5), (4.4, -3.0), (4.2, 1.8), (-1.3, -6.5)]):
    JPLANTS.append(inst(PALM, "JunglePalm_%d" % k, "JUNGLE", x, y, rnd.uniform(0, 360), rnd.uniform(1.0, 1.3)))
for k, (x, y) in enumerate([(-1.1, -2.0), (3.9, -1.0), (-1.0, -5.0)]):
    JPLANTS.append(inst(rnd.choice([PL1, PL2]), "JungleLow_%d" % k, "JUNGLE", x, y, rnd.uniform(0, 360), rnd.uniform(0.9, 1.2)))
# hanging vines across the path at y = -1.2 and y = 1.6: strands from a branch, each strand two halves so a chop splits it
m_vine = mat("M_Vine", (0.10, 0.30, 0.04), rough=0.6); m_leaf = mat("M_VineLeaf", (0.10, 0.45, 0.05), rough=0.5)
VINES = []
def vine_strand(name, site, x, y, z0, z1, cut_z):
    pts_top = [L(site, x + 0.03 * math.sin(k), y + 0.02 * math.cos(k * 1.3), z1 - (z1 - cut_z) * k / 6) for k in range(7)]
    pts_bot = [L(site, x + 0.03 * math.sin(k + 7), y, cut_z - (cut_z - z0) * k / 6) for k in range(7)]
    res = []
    for nm, pts in ((name + "_top", pts_top), (name + "_bot", pts_bot)):
        cu = bpy.data.curves.new(nm, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.012; cu.bevel_resolution = 2
        sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = 3
        for p_, q in zip(sp.points, pts): p_.co = (*q, 1)
        o = bpy.data.objects.new(nm, cu); sc.collection.objects.link(o); cu.materials.append(m_vine)
        bpy.context.view_layer.objects.active = o
        P(o); res.append(o)
    return res
for row, (yv, xs) in enumerate(((-1.2, (-0.45, -0.2, 0.05, 0.3, 0.55)), (1.6, (-0.5, -0.22, 0.08, 0.36, 0.6)))):
    for k, x in enumerate(xs):
        VINES.append(vine_strand("Vine_%d_%d" % (row, k), "JUNGLE", x, yv + 0.05 * k, 0.15 + 0.2 * (k % 2), 3.0, 1.25 + 0.1 * (k % 3)))
# the branch the vines hang from (a long tilted log between two palms)
BR = cyl("VineBranch", 0.07, 4.0, (0, 0, 0), mat("M_Bark", (0.25, 0.16, 0.08), rough=0.8), rot=(0, math.radians(90), 0), verts=16)
place(BR, "JUNGLE", 0.1, -1.2, 3.0, 0); BR2 = cyl("VineBranch2", 0.07, 4.0, (0, 0, 0), bpy.data.materials["M_Bark"], rot=(0, math.radians(90), 0), verts=16)
place(BR2, "JUNGLE", 0.1, 1.7, 3.05, 4)

# BERING / BORDER: the barrier (post + striped boom that swings down), a small border hut
m_red = mat("M_BarrierRed", (0.85, 0.04, 0.03), rough=0.35, coat=0.4); m_white = mat("M_BarrierWhite", (0.95, 0.95, 0.93), rough=0.35, coat=0.4)
m_post = mat("M_Post", (0.18, 0.20, 0.22), rough=0.5, metal=0.6)
POST = box("BarrierPost", (0.22, 0.22, 1.05), (0, 0, 0.525), m_post, bevel=0.02)
place(POST, "BERING", 1.9, -0.9, -0.02, 0)
BOOM_PIV = bpy.data.objects.new("BoomPivot", None); sc.collection.objects.link(BOOM_PIV)
BOOM_PIV.matrix_world = frame_at("BERING", 1.9, -0.9, 1.0, 0); P(BOOM_PIV)
segs = []
for k in range(6):
    sb = box("Boom_%d" % k, (0.5, 0.09, 0.11), (-0.12 - 0.5 * k - 0.25, 0, 0), m_red if k % 2 == 0 else m_white, bevel=0.012)
    segs.append(sb)
bpy.ops.object.select_all(action='DESELECT')
for sb in segs: sb.select_set(True)
bpy.context.view_layer.objects.active = segs[0]; bpy.ops.object.join(); BOOM = bpy.context.active_object; BOOM.name = "BarrierBoom"
to_col(BOOM, C_SITE); BOOM.parent = BOOM_PIV; BOOM.matrix_parent_inverse = Matrix.Identity(4); BOOM.matrix_basis = Matrix.Identity(4)
# the hut
m_hut = mat("M_Hut", (0.20, 0.36, 0.30), rough=0.6); m_roof = mat("M_Roof", (0.55, 0.10, 0.06), rough=0.5)
m_win = mat("M_HutWindow", (1.0, 0.85, 0.5), rough=0.2, emit=((1.0, 0.8, 0.45), 2.0))
HUT = box("Hut", (2.0, 2.2, 2.3), (0, 0, 1.15), m_hut, bevel=0.03); place(HUT, "BERING", 4.4, 2.8, -0.03, 0)
ROOF = box("HutRoof", (2.4, 2.6, 0.18), (0, 0, 2.38), m_roof, bevel=0.03); place(ROOF, "BERING", 4.4, 2.8, -0.03, 0)
WIN = box("HutWindow", (0.04, 0.8, 0.6), (-1.01, 0, 1.45), m_win, bevel=0.01); place(WIN, "BERING", 4.4, 2.8, -0.03, 0)
DOOR = box("HutDoor", (0.04, 0.8, 1.7), (-1.01, -0.0, 0.85), mat("M_HutDoor", (0.30, 0.18, 0.08), rough=0.6), bevel=0.01)
place(DOOR, "BERING", 4.4, 1.6, -0.03, 0)
# snow banks on the shore
m_snow = mat("M_Snow", (0.92, 0.96, 1.0), rough=0.7); m_snow.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.1
for k, (x, y, s) in enumerate([(-3.5, 1.0, 1.2), (-5.0, 4.0, 1.6), (6.5, -0.5, 1.3), (-2.8, 6.5, 1.1), (3.0, 7.0, 1.4), (7.0, 5.0, 1.5)]):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1.0); sb = bpy.context.active_object; sb.name = "SnowBank_%d" % k
    sb.data.transform(Matrix.Diagonal(Vector((s, s * 0.8, 0.35, 1)))); sb.data.materials.append(m_snow)
    dd = sb.modifiers.new("d", 'DISPLACE'); tx = bpy.data.textures.new("snowbank%d" % k, 'CLOUDS'); tx.noise_scale = 0.4; dd.texture = tx; dd.strength = 0.15
    bpy.ops.object.shade_smooth(); place(sb, "BERING", x, y, -0.12, rnd.uniform(0, 360))
# the stop spot: the last footprint (glowing) at local (0, 1.25), and the hourglass beside it
m_fp = bpy.data.materials.new("M_Footprint"); nt, out = nodes(m_fp)
pf = N(nt, "ShaderNodeBsdfPrincipled"); pf.inputs["Base Color"].default_value = (1.0, 0.05, 0.02, 1)
pf.inputs["Emission Color"].default_value = (1.0, 0.08, 0.02, 1); pf.inputs["Emission Strength"].default_value = 4.0
lk(nt, pf.outputs[0], out.inputs["Surface"])
def footprint_mesh(name, m_):
    bm = bmesh.new()
    # a boot sole outline (heel + ball), 0.29 m long, local +Y = toe
    ring = []
    for k in range(24):
        t = 2 * math.pi * k / 24; y = 0.145 * math.sin(t)
        w = 0.045 + 0.012 * (1 + math.sin(t)) * 0.9
        if y < -0.06: w = 0.042
        ring.append((w * math.cos(t) * (1.0 if math.cos(t) > 0 else 1.0), y))
    vs = [bm.verts.new((x, y, 0)) for x, y in ring]; bm.faces.new(vs)
    me_ = bpy.data.meshes.new(name); bm.to_mesh(me_); bm.free()
    o = bpy.data.objects.new(name, me_); sc.collection.objects.link(o); me_.materials.append(m_)
    sol = o.modifiers.new("s", 'SOLIDIFY'); sol.thickness = 0.006
    return o
FOOT = footprint_mesh("StopFootprint", m_fp)
sc["STOP_FOOT"] = (0.11, 0.45)
place(FOOT, "BERING", 0.11, 0.45, 0.014, 0)
HG = imp(os.path.join(GLB, "hourglass.glb"), "Hourglass", target_dim=1.3, axis=2)
soften(HG, rough_min=0.15)
place(HG, "BERING", -0.75, 0.75, -0.01, 20)
# snow cover on the stop spot (grows then melts in the B5 time-lapse; shape driven by a keyed scale in stage B)
bpy.ops.mesh.primitive_circle_add(vertices=48, radius=1.0, fill_type='NGON'); SC_ = bpy.context.active_object; SC_.name = "StopSnow"
SC_.data.materials.append(m_snow); bpy.ops.object.modifier_add(type='SUBSURF'); SC_.modifiers[-1].levels = 2; SC_.modifiers[-1].render_levels = 2
so_ = SC_.modifiers.new("sol", 'SOLIDIFY'); so_.thickness = 0.05
place(SC_, "BERING", 0.1, 0.5, 0.0, 0, 1.0)

# CASPIAN: the support boat (logo on its side)
BOAT = imp(os.path.join(GLB, "boat.glb"), "SupportBoat", target_dim=4.2, axis=1)
soften(BOAT, rough_min=0.3); to_col(BOAT, C_PROP)
# EUROPE: the house (home) on the horizon toward +Y, some trees
HOUSE = imp(os.path.join(GLB, "house.glb"), "Home", target_dim=3.6, axis=2,
            keep=lambda o: o.name.startswith(("House", "Garage", "Window", "Door", "Chimney", "Roof", "Porch", "Stair", "Fence")) or "House" in o.name)
soften(HOUSE, rough_min=0.4)
sc["HOME_XY"] = HOME_XY
place(HOUSE, "EUROPE", HOME_XY[0], HOME_XY[1] + 1.6, -0.05, 180)
for k_, (hx, hy, hyaw, hs) in enumerate(((-5.2, 11.6, 205, 0.9), (6.0, 11.0, 150, 0.85))):
    h2 = HOUSE.copy(); h2.name = "Village_%d" % k_; sc.collection.objects.link(h2); h2.parent = None
    h2.matrix_world = frame_at("EUROPE", hx, hy, -0.05, hyaw) @ Matrix.Scale(hs, 4); P(h2)
TREE = PALM  # placeholder source for broadleaf trees is built below
m_trunk = mat("M_Trunk", (0.30, 0.18, 0.08), rough=0.8); m_crown = mat("M_Crown", (0.10, 0.45, 0.05), rough=0.6)
def broadleaf(name, h):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.12 * h / 3, radius2=0.08 * h / 3, depth=h * 0.45, matrix=Matrix.Translation((0, 0, h * 0.225)))
    me_ = bpy.data.meshes.new(name + "_t"); bm.to_mesh(me_); bm.free()
    t = bpy.data.objects.new(name + "_trunk", me_); sc.collection.objects.link(t); me_.materials.append(m_trunk)
    bm = bmesh.new()
    for j in range(5):
        c = Vector((random.uniform(-0.3, 0.3) * h / 3, random.uniform(-0.3, 0.3) * h / 3, h * (0.6 + random.uniform(0, 0.25))))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=h * random.uniform(0.17, 0.24), matrix=Matrix.Translation(c))
    me2 = bpy.data.meshes.new(name + "_c"); bm.to_mesh(me2); bm.free()
    c_ = bpy.data.objects.new(name + "_crown", me2); sc.collection.objects.link(c_); me2.materials.append(m_crown)
    dd = c_.modifiers.new("d", 'DISPLACE'); tx = bpy.data.textures.new(name + "_lv", 'VORONOI'); tx.noise_scale = 0.25; dd.texture = tx; dd.strength = 0.12
    for p in me2.polygons: p.use_smooth = True
    return t, c_
for k, (x, y, h) in enumerate([(-3.5, 2.0, 3.2), (-5.0, 6.0, 3.8), (4.0, 5.0, 3.0), (5.5, 1.0, 3.6), (-4.5, -3.0, 3.4), (3.8, -4.0, 2.9),
                               (-3.0, 12.0, 3.0), (4.6, 12.5, 3.3), (-6.5, 9.0, 3.6), (7.0, 8.0, 3.2)]):
    for o in broadleaf("Tree_%d" % k, h): place(o, "EUROPE", x, y, -0.05, random.uniform(0, 360))
# CHILE: tussock clumps and rocks; the Andes as a ridge of peaks on the west (-X)
m_rock = mat("M_Rock", (0.32, 0.28, 0.26), rough=0.8)
m_tus = mat("M_Tussock", (0.55, 0.45, 0.12), rough=0.8)
for k in range(26):
    x = rnd.uniform(-8, 8); y = rnd.uniform(-6, 9)
    if abs(x) < 1.0 and -2 < y < 9: continue
    if rnd.random() < 0.5:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=rnd.uniform(0.15, 0.45)); o = bpy.context.active_object; o.name = "ChRock_%d" % k
        o.data.transform(Matrix.Diagonal(Vector((1, rnd.uniform(0.7, 1.2), rnd.uniform(0.5, 0.8), 1)))); o.data.materials.append(m_rock)
        dd = o.modifiers.new("d", 'DISPLACE'); tx = bpy.data.textures.get("rocktx") or bpy.data.textures.new("rocktx", 'VORONOI'); tx.noise_scale = 0.3; dd.texture = tx; dd.strength = 0.1
    else:
        bm = bmesh.new()
        for j in range(26):
            a_ = rnd.uniform(0, 2 * math.pi); r_ = rnd.uniform(0, 0.12); hgt = rnd.uniform(0.25, 0.5); lean = rnd.uniform(0.05, 0.2)
            base = Vector((r_ * math.cos(a_), r_ * math.sin(a_), 0)); tip = base + Vector((lean * math.cos(a_), lean * math.sin(a_), hgt))
            side = Vector((-math.sin(a_), math.cos(a_), 0)) * 0.012
            bm.faces.new([bm.verts.new(base - side), bm.verts.new(base + side), bm.verts.new(tip)])
        me_ = bpy.data.meshes.new("tus%d" % k); bm.to_mesh(me_); bm.free()
        o = bpy.data.objects.new("ChTussock_%d" % k, me_); sc.collection.objects.link(o); me_.materials.append(m_tus)
    bpy.context.view_layer.objects.active = o
    place(o, "CHILE", x, y, -0.03, rnd.uniform(0, 360))
m_mtn = bpy.data.materials.new("M_Andes"); nt, out = nodes(m_mtn)
at_ = N(nt, "ShaderNodeAttribute"); at_.attribute_name = "hgt"
mrh = N(nt, "ShaderNodeMapRange"); mrh.inputs[1].default_value = 2.45; mrh.inputs[2].default_value = 2.65; lk(nt, at_.outputs["Fac"], mrh.inputs[0])
tcm = N(nt, "ShaderNodeTexCoord"); nzm = N(nt, "ShaderNodeTexNoise"); nzm.inputs["Scale"].default_value = 3.0; lk(nt, tcm.outputs["Object"], nzm.inputs["Vector"])
rockc = mixc(nt, nzm.outputs["Fac"], (0.28, 0.30, 0.14), (0.46, 0.34, 0.24))
cm_ = mixc(nt, mrh.outputs[0], rockc, (0.93, 0.96, 1.0))
pmn = N(nt, "ShaderNodeBsdfPrincipled"); pmn.inputs["Roughness"].default_value = 0.8; lk(nt, cm_, pmn.inputs["Base Color"]); lk(nt, pmn.outputs[0], out.inputs["Surface"])
bm = bmesh.new(); gx, gy = 34, 60; vid = {}; hl = bm.verts.layers.float.new("hgt")
for i in range(gx + 1):
    for j in range(gy + 1):
        x = -7.5 + 6.0 * i / gx; y = -10.0 + 26.0 * j / gy
        ridge = max(0.0, 1.0 - abs(x + 4.4) / 2.6) * min(1.0, max(0.0, (y + 10.0) / 5.0), max(0.0, (16.0 - y) / 5.0))
        hgt = ridge ** 1.4 * (1.8 + 0.9 * noise.noise(Vector((0.0, y * 0.18, 0.3)))) + 0.5 * ridge * noise.noise(Vector((x * 0.7, y * 0.7, 1.1)))
        hgt = max(-0.3, hgt - 0.25)
        v = bm.verts.new(L("CHILE", x, y, hgt)); vid[(i, j)] = v; v[hl] = hgt
for i in range(gx):
    for j in range(gy):
        bm.faces.new([vid[(i, j)], vid[(i + 1, j)], vid[(i + 1, j + 1)], vid[(i, j + 1)]])
me_ = bpy.data.meshes.new("Andes"); bm.to_mesh(me_); bm.free()
ANDES = bpy.data.objects.new("Andes", me_); sc.collection.objects.link(ANDES); me_.materials.append(m_mtn)
for p in me_.polygons: p.use_smooth = True
sdA = ANDES.modifiers.new("sub", 'SUBSURF'); sdA.levels = 1; sdA.render_levels = 1
bpy.data.objects.remove(ANDES, do_unlink=True)   # the ridge read as a grey slab from orbit: removed
# the dust burst ring of the first step (scaled / faded in stage B)
m_dust = bpy.data.materials.new("M_Dust"); nt, out = nodes(m_dust)
pd = N(nt, "ShaderNodeBsdfPrincipled"); pd.inputs["Base Color"].default_value = (0.80, 0.62, 0.40, 1); pd.inputs["Roughness"].default_value = 1.0
trd = N(nt, "ShaderNodeBsdfTransparent"); md = N(nt, "ShaderNodeMixShader"); md.inputs[0].default_value = 0.0; md.name = "DustAlpha"
lk(nt, trd.outputs[0], md.inputs[1]); lk(nt, pd.outputs[0], md.inputs[2]); lk(nt, md.outputs[0], out.inputs["Surface"])
DUST = []
for k in range(26):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.028); o = bpy.context.active_object; o.name = "Dust_%02d" % k
    o.data.materials.append(m_dust); bpy.ops.object.shade_smooth(); DUST.append(o)
m_ring = bpy.data.materials.new("M_StompRing"); nt, out = nodes(m_ring)
pr = N(nt, "ShaderNodeEmission"); pr.inputs["Color"].default_value = (1.0, 0.08, 0.03, 1); pr.inputs["Strength"].default_value = 6.0
trr = N(nt, "ShaderNodeBsdfTransparent"); mr = N(nt, "ShaderNodeMixShader"); mr.name = "RingAlpha"; mr.inputs[0].default_value = 0.0
lk(nt, trr.outputs[0], mr.inputs[1]); lk(nt, pr.outputs[0], mr.inputs[2]); lk(nt, mr.outputs[0], out.inputs["Surface"])
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.03, major_segments=64, minor_segments=8); RING = bpy.context.active_object
RING.name = "StompRing"; RING.data.materials.append(m_ring)
place(RING, "CHILE", 0.0, 0.0, 0.02, 0, 0.05)
sc["DUST_N"] = len(DUST)

# ---- the blizzard: flakes in a box around the Bering path, advected by a keyed empty (stage B), wrapped with modulo
SNOWCTL = bpy.data.objects.new("SnowClock", None); sc.collection.objects.link(SNOWCTL)
bm = bmesh.new(); rs = random.Random(11)
for k in range(5000):
    bm.verts.new((rs.uniform(-7, 7), rs.uniform(-9, 9), rs.uniform(0, 4.5)))
me_ = bpy.data.meshes.new("SnowPts"); bm.to_mesh(me_); bm.free()
SNOW = bpy.data.objects.new("Blizzard", me_); sc.collection.objects.link(SNOW)
gn = bpy.data.node_groups.new("BlizzardGN", 'GeometryNodeTree')
gn.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); gn.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
gi = gn.nodes.new("NodeGroupInput"); go = gn.nodes.new("NodeGroupOutput")
oi = gn.nodes.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = SNOWCTL; oi.transform_space = 'ORIGINAL'
pos = gn.nodes.new("GeometryNodeInputPosition")
add = gn.nodes.new("ShaderNodeVectorMath"); add.operation = 'ADD'; gn.links.new(pos.outputs[0], add.inputs[0]); gn.links.new(oi.outputs["Location"], add.inputs[1])
wrap = gn.nodes.new("ShaderNodeVectorMath"); wrap.operation = 'WRAP'; gn.links.new(add.outputs[0], wrap.inputs[0])
wrap.inputs[1].default_value = (7, 9, 4.5); wrap.inputs[2].default_value = (-7, -9, 0)
sp_ = gn.nodes.new("GeometryNodeSetPosition"); gn.links.new(gi.outputs[0], sp_.inputs["Geometry"]); gn.links.new(wrap.outputs[0], sp_.inputs["Position"])
ico = gn.nodes.new("GeometryNodeMeshIcoSphere"); ico.inputs["Radius"].default_value = 0.012; ico.inputs["Subdivisions"].default_value = 1
iop = gn.nodes.new("GeometryNodeInstanceOnPoints"); gn.links.new(sp_.outputs[0], iop.inputs["Points"]); gn.links.new(ico.outputs["Mesh"], iop.inputs["Instance"])
sm = gn.nodes.new("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = m_snow
gn.links.new(iop.outputs[0], sm.inputs[0]); gn.links.new(sm.outputs[0], go.inputs[0])
mo = SNOW.modifiers.new("GN", 'NODES'); mo.node_group = gn
SNOW.matrix_world = frame_at("BERING", 0, -6, 0.0, 0); P(SNOW)
SNOWCTL.parent = None

# ---- miniature trees over all land (not on snow, not inside the sites)
m_pine = mat("M_MiniPine", (0.04, 0.26, 0.08), rough=0.7); m_bl = mat("M_MiniLeaf", (0.16, 0.42, 0.06), rough=0.7)
tc_ = col("MINITREES"); tc_.hide_render = False
def mini(name, kind):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.03, radius2=0.02, depth=0.25, matrix=Matrix.Translation((0, 0, 0.125)))
    if kind == "pine":
        bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=0.22, radius2=0.0, depth=0.75, matrix=Matrix.Translation((0, 0, 0.55)))
    else:
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.26, matrix=Matrix.Translation((0, 0, 0.45)))
    me_ = bpy.data.meshes.new(name); bm.to_mesh(me_); bm.free()
    o = bpy.data.objects.new(name, me_); tc_.objects.link(o); me_.materials.append(m_pine if kind == "pine" else m_bl)
    for p in me_.polygons: p.use_smooth = kind != "pine"
    return o
mini("MiniPine", "pine"); mini("MiniBroad", "broad")
sc.collection.children.unlink(tc_); bpy.data.collections["PROPS"].children.link(tc_) if tc_.name not in bpy.data.collections["PROPS"].children else None
gt = bpy.data.node_groups.new("GlobeTrees", 'GeometryNodeTree')
gt.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry'); gt.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
G = gt.nodes; Lk = gt.links.new
gi_ = G.new("NodeGroupInput"); go_ = G.new("NodeGroupOutput")
dp = G.new("GeometryNodeDistributePointsOnFaces"); dp.inputs["Density"].default_value = 0.55; dp.inputs["Seed"].default_value = 3
Lk(gi_.outputs[0], dp.inputs["Mesh"])
pos_ = G.new("GeometryNodeInputPosition")
sxyz = G.new("ShaderNodeSeparateXYZ"); Lk(pos_.outputs[0], sxyz.inputs[0])
ln = G.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'; Lk(pos_.outputs[0], ln.inputs[0])
def gm(op, a, b=None):
    n = G.new("ShaderNodeMath"); n.operation = op
    for k, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[k].default_value = v
        else: Lk(v, n.inputs[k])
    return n.outputs[0]
lat_ = gm('ARCSINE', gm('DIVIDE', sxyz.outputs[2], ln.outputs["Value"]))
lon_ = gm('ARCTAN2', sxyz.outputs[1], sxyz.outputs[0])
u_ = gm('DIVIDE', gm('ADD', lon_, math.pi), 2 * math.pi); v_ = gm('DIVIDE', gm('SUBTRACT', math.pi / 2, lat_), math.pi)
cv = G.new("ShaderNodeCombineXYZ"); Lk(u_, cv.inputs[0]); Lk(v_, cv.inputs[1])
it = G.new("GeometryNodeImageTexture"); it.inputs["Image"].default_value = img_earth; Lk(cv.outputs[0], it.inputs["Vector"])
sc_ = G.new("FunctionNodeSeparateColor"); Lk(it.outputs["Color"], sc_.inputs[0])
land_ = gm('SUBTRACT', gm('MAXIMUM', sc_.outputs[0], sc_.outputs[1]), gm('MULTIPLY', sc_.outputs[2], 0.75))
bright = gm('ADD', gm('ADD', sc_.outputs[0], sc_.outputs[1]), sc_.outputs[2])
bad = gm('MAXIMUM', gm('LESS_THAN', land_, 0.03), gm('GREATER_THAN', bright, 1.35))
for s_, (la_, lo_, _, _) in SITES.items():
    vd = G.new("ShaderNodeVectorMath"); vd.operation = 'DISTANCE'; Lk(pos_.outputs[0], vd.inputs[0]); vd.inputs[1].default_value = L(s_, 0, 0)
    bad = gm('MAXIMUM', bad, gm('LESS_THAN', vd.outputs["Value"], 15.0))
dg = G.new("GeometryNodeDeleteGeometry"); dg.domain = 'POINT'; Lk(dp.outputs["Points"], dg.inputs["Geometry"]); Lk(bad, dg.inputs["Selection"])
ci = G.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = tc_; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
iop = G.new("GeometryNodeInstanceOnPoints"); Lk(dg.outputs[0], iop.inputs["Points"]); Lk(ci.outputs[0], iop.inputs["Instance"])
iop.inputs["Pick Instance"].default_value = True
rv = G.new("FunctionNodeRandomValue"); rv.data_type = 'INT'; rv.inputs["Max"].default_value = 1; Lk(rv.outputs[0], iop.inputs["Instance Index"])
rs_ = G.new("FunctionNodeRandomValue"); rs_.data_type = 'FLOAT'; rs_.inputs["Min"].default_value = 0.7; rs_.inputs["Max"].default_value = 1.6; Lk(rs_.outputs[0], iop.inputs["Scale"])
al = G.new("FunctionNodeAlignEulerToVector"); al.axis = 'Z'; Lk(dp.outputs["Normal"], al.inputs["Vector"]) if False else None
nrm = G.new("ShaderNodeVectorMath"); nrm.operation = 'NORMALIZE'; Lk(pos_.outputs[0], nrm.inputs[0]); Lk(nrm.outputs[0], al.inputs["Vector"])
Lk(al.outputs[0], iop.inputs["Rotation"])
jg = G.new("GeometryNodeJoinGeometry"); Lk(gi_.outputs[0], jg.inputs[0]); Lk(iop.outputs[0], jg.inputs[0]); Lk(jg.outputs[0], go_.inputs[0])
mg_ = GLOBE.modifiers.new("Trees", 'NODES'); mg_.node_group = gt

# ================================================================== logo decals (white logo on the red rucksack + on the boat)
def logo_plane(name, path, w):
    img = bpy.data.images.load(path); img.name = os.path.basename(path)
    m = bpy.data.materials.new("M_" + name); nt, out = nodes(m)
    t_ = N(nt, "ShaderNodeTexImage", image=img); p_ = N(nt, "ShaderNodeBsdfPrincipled"); p_.inputs["Roughness"].default_value = 0.5
    lk(nt, t_.outputs["Color"], p_.inputs["Base Color"]); lk(nt, t_.outputs["Alpha"], p_.inputs["Alpha"])
    lk(nt, p_.outputs[0], out.inputs["Surface"])
    m.blend_method = 'HASHED' if hasattr(m, "blend_method") else None
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.active_object; o.name = name
    o.data.transform(Matrix.Diagonal(Vector((w, w * 414 / 967, 1, 1)))); o.data.materials.append(m)
    return o
sc["LOGO_PATHS"] = [LOGO_W, LOGO_D]
BP_SRC = imp(os.path.join(GLB, "backpack.glb"), "Rucksack_src", target_dim=0.62, axis=2); soften(BP_SRC, rough_min=0.45)
to_col(BP_SRC, C_PROP)
LOGO_BP = logo_plane("Logo_Rucksack", LOGO_W, 0.30); to_col(LOGO_BP, C_PROP)
LOGO_BOAT = logo_plane("Logo_Boat", LOGO_W, 1.15); to_col(LOGO_BOAT, C_PROP)
MACHETE = imp(os.path.join(GLB, "machete.glb"), "Machete", target_dim=0.62, axis=1); soften(MACHETE, rough_min=0.25); to_col(MACHETE, C_PROP)

# ================================================================== sun, sky, camera
sun_d = bpy.data.lights.new("Sun", 'SUN'); sun_d.energy = 4.2; sun_d.angle = math.radians(3.0); sun_d.color = (1.0, 0.96, 0.9)
SUN = bpy.data.objects.new("Sun", sun_d); C_PLANET.objects.link(SUN)
wd = bpy.data.worlds.get("World") or bpy.data.worlds.new("World"); sc.world = wd; wd.use_nodes = True
nt = wd.node_tree
for n in list(nt.nodes): nt.nodes.remove(n)
o_ = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground")
tcw = nt.nodes.new("ShaderNodeTexCoord"); sxyz = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tcw.outputs["Generated"], sxyz.inputs[0])
mrz = nt.nodes.new("ShaderNodeMapRange"); mrz.inputs[1].default_value = -0.35; mrz.inputs[2].default_value = 0.7; nt.links.new(sxyz.outputs[2], mrz.inputs[0])
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.10, 0.48, 0.95, 1); cr.color_ramp.elements[1].color = (0.02, 0.22, 0.75, 1)
cr.color_ramp.elements.new(0.45).color = (0.05, 0.36, 0.90, 1)
nt.links.new(mrz.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 1.0
nt.links.new(bg.outputs[0], o_.inputs["Surface"]); bg.name = "SkyBG"; cr.name = "SkyRamp"
cam_d = bpy.data.cameras.new("CAM_Film"); cam_d.lens = 30; cam_d.sensor_fit = 'AUTO'; cam_d.sensor_width = 36
cam_d.clip_start = 0.03; cam_d.clip_end = 2000
CAM = bpy.data.objects.new("CAM_Film", cam_d); C_PLANET.objects.link(CAM); sc.camera = CAM
CAM.parent = WORLD
SUN.parent = WORLD
cam_d.dof.use_dof = False

# AgX Punchy, render settings
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: sc.view_settings.look = 'Punchy'
sc.render.engine = 'CYCLES'
sc.cycles.samples = 24; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 6
sc.cycles.transparent_max_bounces = 12; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.render.use_persistent_data = True
for o in bpy.data.objects: print("WOBJ", o.name, o.type, o.parent.name if o.parent else None)
print("ROUTE_LEN", RARC[-1], dict(sc["ROUTE_SITE_START"]))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
