"""C27 FortyFruitTree build.  blender -b --factory-startup --python build_c27.py -- out.blend [stage]
Stage 'tree' = environment + tree only (look tests); default = full film."""
import bpy, sys, os, math, random, json
from mathutils import Vector, Matrix, Quaternion, Euler
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "c27_lib.py")).read())
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "/tmp/c27.blend"
STAGE = argv[1] if len(argv) > 1 else "full"
TX = lambda a: os.path.join(ASSETS, a, "textures")

# ------------------------------------------------------------------ beats (blocked at 2.4 wps from 0.3 s; retimed per beat later)
BEATS = json.load(open(os.path.join(HERE, "beats.json")))
B = {b["id"]: (F(b["t0"]), F(b["t1"])) for b in BEATS}
END = F(BEATS[-1]["t1"] + 0.6)

for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 60; sc.frame_start = 1; sc.frame_end = END
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.engine = 'CYCLES'
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
rng = random.Random(27)
COLL = {}
for n in ("Env", "Tree", "Grafts", "Man", "Props", "Section", "Roots"):
    c = bpy.data.collections.new(n); sc.collection.children.link(c); COLL[n] = c

# ------------------------------------------------------------------ world: day HDRI -> sunset HDRI, rotation keyed for time-lapse
w = bpy.data.worlds.new("C27_World"); sc.world = w; w.use_nodes = True
WN, WL = w.node_tree.nodes, w.node_tree.links
for n in list(WN):
    if n.type != 'OUTPUT_WORLD': WN.remove(n)
wo = next(n for n in WN if n.type == 'OUTPUT_WORLD')
tc = WN.new("ShaderNodeTexCoord"); wmap = WN.new("ShaderNodeMapping"); WL.new(tc.outputs["Generated"], wmap.inputs["Vector"])
e1 = WN.new("ShaderNodeTexEnvironment"); e1.image = img(os.path.join(ASSETS, "hdri", "kloofendal_48d_partly_cloudy_puresky_2k.hdr"))
for e in (e1,): WL.new(wmap.outputs["Vector"], e.inputs["Vector"])
gold = WN.new("ShaderNodeMix"); gold.data_type = 'RGBA'; gold.blend_type = 'MULTIPLY'; gold.inputs["Factor"].default_value = 1.0
WL.new(e1.outputs["Color"], gold.inputs[6]); gold.inputs[7].default_value = (1.0, 0.50, 0.24, 1)
wmix = WN.new("ShaderNodeMix"); wmix.data_type = 'RGBA'; wmix.name = "SunsetMix"; wmix.inputs["Factor"].default_value = 0.0
WL.new(e1.outputs["Color"], wmix.inputs[6]); WL.new(gold.outputs[2], wmix.inputs[7])
bg = WN.new("ShaderNodeBackground"); bg.name = "BG"; bg.inputs["Strength"].default_value = 1.0
WL.new(wmix.outputs[2], bg.inputs["Color"])
hs = WN.new("ShaderNodeHueSaturation"); hs.name = "CamSky"; hs.inputs["Saturation"].default_value = 1.5; hs.inputs["Value"].default_value = 1.2
WL.new(wmix.outputs[2], hs.inputs["Color"])
bg2 = WN.new("ShaderNodeBackground"); bg2.name = "BGcam"; WL.new(hs.outputs[0], bg2.inputs["Color"])
lp = WN.new("ShaderNodeLightPath"); ms = WN.new("ShaderNodeMixShader")
WL.new(lp.outputs["Is Camera Ray"], ms.inputs[0]); WL.new(bg.outputs[0], ms.inputs[1]); WL.new(bg2.outputs[0], ms.inputs[2])
WL.new(ms.outputs[0], wo.inputs["Surface"])

sun_d = bpy.data.lights.new("Sun", 'SUN'); sun_d.energy = 4.0; sun_d.angle = math.radians(1.5); sun_d.color = (1.0, 0.95, 0.86)
SUN = link(bpy.data.objects.new("Sun", sun_d), COLL["Env"]); SUN.rotation_euler = Euler((math.radians(42), 0, math.radians(-35)))

# ------------------------------------------------------------------ materials
M = {}
M["bark"] = pbr_box("Bark", TX("bark_brown_02"), None, scale=14.0, tint=(0.85, 0.62, 0.55), bump=0.45, sat=1.1)
def young_bark(name, base=(0.085, 0.028, 0.018), coord_obj=None):
    m, nt, b = mat_new(name); N, L = nt.nodes, nt.links
    tc_ = N.new("ShaderNodeTexCoord")
    if coord_obj is not None: tc_.object = coord_obj
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0); L.new(tc_.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 90.0; nz.inputs["Detail"].default_value = 6.0; L.new(mp.outputs["Vector"], nz.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (base[0] * 0.7, base[1] * 0.7, base[2] * 0.7, 1); ramp.color_ramp.elements[1].color = (base[0] * 1.35, base[1] * 1.25, base[2] * 1.2, 1)
    L.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    # lenticels: small pale dashes (voronoi cells stretched across the branch)
    vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 260.0; L.new(mp.outputs["Vector"], vo.inputs["Vector"])
    lt = N.new("ShaderNodeMapRange"); lt.inputs["From Min"].default_value = 0.0; lt.inputs["From Max"].default_value = 0.12; lt.inputs["To Min"].default_value = 1.0; lt.inputs["To Max"].default_value = 0.0
    L.new(vo.outputs["Distance"], lt.inputs["Value"])
    mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; L.new(lt.outputs["Result"], mx.inputs["Factor"]); L.new(ramp.outputs["Color"], mx.inputs[6]); mx.inputs[7].default_value = (0.36, 0.26, 0.18, 1)
    L.new(mx.outputs[2], b.inputs["Base Color"]); setin(b, "Roughness", 0.5)
    bm_ = N.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value = 0.25; bm_.inputs["Distance"].default_value = 0.0004
    L.new(nz.outputs["Fac"], bm_.inputs["Height"]); L.new(bm_.outputs["Normal"], b.inputs["Normal"])
    return m
M["twig"] = young_bark("BarkYoung")
M["soil"] = pbr_box("Soil", TX("brown_mud_leaves_01"), None, scale=0.9, bump=0.5, sat=1.15)
M["mulch"] = pbr_box("Mulch", TX("brown_mud_leaves_01"), None, scale=1.6, bump=0.4, sat=1.2)
M["grassground"] = pbr_box("GrassGround", TX("leafy_grass"), None, scale=0.6, bump=0.3, sat=1.6, tint=(0.45, 0.85, 0.25))
M["wood"] = pbr_box("CrateWood", TX("fine_grained_wood"), None, scale=3.0, bump=0.3, sat=1.1)

def leaf_mat(name, col, col2):
    m, nt, b = mat_new(name); N, L = nt.nodes, nt.links
    tc_ = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 60.0; L.new(tc_.outputs["Object"], nz.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (*col, 1); ramp.color_ramp.elements[1].color = (*col2, 1)
    L.new(nz.outputs["Fac"], ramp.inputs["Fac"]); L.new(ramp.outputs["Color"], b.inputs["Base Color"])
    setin(b, "Roughness", 0.42); setin(b, "Subsurface Weight", 0.0)
    # thin-leaf translucency: mix with translucent BSDF
    tr = N.new("ShaderNodeBsdfTranslucent"); tr.inputs["Color"].default_value = (col[0] * 1.2, col[1] * 1.3, col[2] * 0.6, 1)
    mx = N.new("ShaderNodeMixShader"); mx.inputs[0].default_value = 0.28
    out = N["Material Output"]; L.new(b.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    return m
M["leaf_plum"] = leaf_mat("LeafPlum", (0.09, 0.30, 0.05), (0.16, 0.42, 0.06))
M["leaf_peach"] = leaf_mat("LeafPeach", (0.12, 0.38, 0.04), (0.22, 0.50, 0.06))
M["leaf_cherry"] = leaf_mat("LeafCherry", (0.07, 0.28, 0.06), (0.12, 0.36, 0.05))
M["leaf_almond"] = leaf_mat("LeafAlmond", (0.16, 0.36, 0.10), (0.25, 0.46, 0.12))

def attr_mat(name, rough=0.4, sheen=0.0, coat=0.0, sss=0.0, emit=0.0):
    """base colour from the per-vertex 'fcol' attribute (fruit/blossom variety colours)"""
    m, nt, b = mat_new(name); N, L = nt.nodes, nt.links
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "fcol"; at.attribute_type = 'GEOMETRY'
    tc_ = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 40.0
    L.new(tc_.outputs["Object"], nz.inputs["Vector"])
    mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'OVERLAY'; mx.inputs["Factor"].default_value = 0.25
    L.new(at.outputs["Color"], mx.inputs[6]); L.new(nz.outputs["Color"], mx.inputs[7])
    L.new(mx.outputs[2], b.inputs["Base Color"])
    setin(b, "Roughness", rough); setin(b, "Sheen Weight", sheen); setin(b, "Coat Weight", coat)
    if sss: setin(b, "Subsurface Weight", sss); setin(b, "Subsurface Scale", 0.01); L.new(at.outputs["Color"], b.inputs["Subsurface Radius"]) if False else None
    if emit:
        L.new(at.outputs["Color"], b.inputs["Emission Color"]); setin(b, "Emission Strength", emit)
    return m
M["fruit_fuzzy"] = attr_mat("FruitFuzzy", rough=0.55, sheen=0.9, sss=0.15)      # peach, apricot, almond hull
M["fruit_gloss"] = attr_mat("FruitGloss", rough=0.18, coat=0.6, sss=0.12)        # cherry, nectarine
M["fruit_bloom"] = attr_mat("FruitBloom", rough=0.45, sheen=0.6, sss=0.12)       # plums (waxy bloom)
M["stem"] = simple_mat("Stem", (0.22, 0.25, 0.06), rough=0.6)
M["petal"] = attr_mat("Petal", rough=0.55, sss=0.05)
M["stamen"] = simple_mat("Stamen", (0.95, 0.75, 0.15), rough=0.5, emit=(0.9, 0.6, 0.1), emit_s=0.3)

for _m in M.values(): _m.use_fake_user = True
# ------------------------------------------------------------------ ground
def ground():
    # wide lawn plane
    V = [Vector((x, y, 0)) for y in (-40, 40) for x in (-40, 40)]
    g = new_mesh_obj("Lawn", V, [(0, 1, 3, 2)], COLL["Env"], smooth=False); g.data.materials.append(M["grassground"])
    # mulch disc round the trunk (slightly raised)
    n = 48; V = [Vector((0, 0, 0.012))] + [Vector((math.cos(2 * math.pi * k / n) * 0.75, math.sin(2 * math.pi * k / n) * 0.75, 0.004)) for k in range(n)]
    Fc = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    md = new_mesh_obj("Mulch", V, Fc, COLL["Env"]); md.data.materials.append(M["mulch"])
    return g, md
LAWN, MULCH = ground()

def grass_blades():
    """grass blade instances scattered by GN on a disc (r 9 m) avoiding the mulch ring; 'Cutter' hole added later"""
    # blade template
    V, Fc = [], []
    for i in range(5):
        t = i / 4; w = 0.004 * (1 - t) + 0.0004
        V += [Vector((-w, 0.012 * t * t, 0.11 * t)), Vector((w, 0.012 * t * t, 0.11 * t))]
    for i in range(4): Fc.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    blade = new_mesh_obj("GrassBlade", V, Fc, COLL["Env"]); blade.hide_render = True; blade.hide_viewport = True
    gm, gnt, gb = mat_new("GrassBladeMat"); setin(gb, "Base Color", (0.16, 0.42, 0.06, 1)); setin(gb, "Roughness", 0.5)
    gN = gnt.nodes; ra = gN.new("ShaderNodeObjectInfo"); rr = gN.new("ShaderNodeValToRGB")
    rr.color_ramp.elements[0].color = (0.10, 0.33, 0.04, 1); rr.color_ramp.elements[1].color = (0.30, 0.52, 0.08, 1)
    gnt.links.new(ra.outputs["Random"], rr.inputs["Fac"]); gnt.links.new(rr.outputs["Color"], gb.inputs["Base Color"])
    blade.data.materials.append(gm)
    n = 64; R = 9.0
    V = [Vector((0, 0, 0))] + [Vector((math.cos(2 * math.pi * k / n) * R, math.sin(2 * math.pi * k / n) * R, 0)) for k in range(n)]
    disc = new_mesh_obj("Grass", V, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], COLL["Env"], smooth=False)
    g = bpy.data.node_groups.new("C27_Grass", 'GeometryNodeTree')
    g.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    g.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, L = g.nodes, g.links; gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    sub = N.new("GeometryNodeSubdivideMesh"); sub.inputs["Level"].default_value = 4; L.new(gi.outputs[0], sub.inputs[0])
    dp = N.new("GeometryNodeDistributePointsOnFaces"); dp.distribute_method = 'RANDOM'; dp.inputs["Density"].default_value = 1400
    L.new(sub.outputs[0], dp.inputs["Mesh"])
    # density falls off with distance; none inside mulch ring
    pos = N.new("GeometryNodeInputPosition"); ln = N.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'; L.new(pos.outputs[0], ln.inputs[0])
    lt = N.new("ShaderNodeMath"); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.8; L.new(ln.outputs["Value"], lt.inputs[0])
    rv = N.new("FunctionNodeRandomValue"); rv.data_type = 'FLOAT'
    far = N.new("ShaderNodeMapRange"); far.inputs["From Min"].default_value = 3.0; far.inputs["From Max"].default_value = 9.0
    far.inputs["To Min"].default_value = 0.0; far.inputs["To Max"].default_value = 0.85; L.new(ln.outputs["Value"], far.inputs["Value"])
    gt = N.new("ShaderNodeMath"); gt.operation = 'LESS_THAN'; L.new([o for o in rv.outputs if o.type == 'VALUE'][0], gt.inputs[0]); L.new(far.outputs["Result"], gt.inputs[1])
    orr = N.new("FunctionNodeBooleanMath"); orr.operation = 'OR'; L.new(lt.outputs[0], orr.inputs[0]); L.new(gt.outputs[0], orr.inputs[1])
    dl = N.new("GeometryNodeDeleteGeometry"); dl.domain = 'POINT'; L.new(dp.outputs["Points"], dl.inputs["Geometry"]); L.new(orr.outputs[0], dl.inputs["Selection"])
    oi = N.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = blade
    rr2 = N.new("FunctionNodeRandomValue"); rr2.data_type = 'FLOAT_VECTOR'; rr2.inputs["Min"].default_value = (-0.25, -0.25, 0); rr2.inputs["Max"].default_value = (0.25, 0.25, 6.28)
    rs = N.new("FunctionNodeRandomValue"); rs.data_type = 'FLOAT'
    fl = [i for i in rs.inputs if i.type == 'VALUE']; fl[0].default_value = 0.6; fl[1].default_value = 1.4
    io = N.new("GeometryNodeInstanceOnPoints"); L.new(dl.outputs[0], io.inputs["Points"]); L.new(oi.outputs["Geometry"], io.inputs["Instance"])
    L.new([o for o in rr2.outputs if o.type == 'VECTOR'][0], io.inputs["Rotation"]); L.new([o for o in rs.outputs if o.type == 'VALUE'][0], io.inputs["Scale"])
    gi_ = N.new("GeometryNodeJoinGeometry")
    L.new(io.outputs[0], go.inputs[0])
    md = disc.modifiers.new("Grass", 'NODES'); md.node_group = g
    disc.data.materials.append(gm)
    return disc
GRASS = grass_blades()

# ------------------------------------------------------------------ tree
TRUNK_TOP = Vector((0.03, 0.02, 1.0))
def make_trunk():
    pts = bez(Vector((0, 0, -0.02)), Vector((0.0, 0.0, 0.35)), Vector((0.035, 0.01, 0.7)), TRUNK_TOP, 16)
    radii = [0.068 - 0.022 * (i / 15) + 0.05 * max(0, 1 - i / 2.5) ** 2 for i in range(16)]
    V, Fc = tube(pts, radii, sides=20, cap_start=False, cap_end=True)
    ob = new_mesh_obj("Trunk", V, Fc, COLL["Tree"]); ob.data.materials.append(M["bark"])
    return ob, pts, radii
TRUNK, TRUNK_PTS, TRUNK_R = make_trunk()
PATH_LEN = {}

def sph(az, el):
    a, e = math.radians(az), math.radians(el)
    return Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))

def at_trunk(h):
    i = min(range(len(TRUNK_PTS)), key=lambda k: abs(TRUNK_PTS[k].z - h)); return TRUNK_PTS[i].copy(), TRUNK_R[i]

# scaffold: (name, az, start height, elevation, length, base radius, bend)
SCAF = [("S1", 196, 0.98, 19, 1.15, 0.018, 0.10), ("S2", 28, 0.93, 42, 1.30, 0.020, 0.25), ("S3", 105, 0.88, 36, 1.25, 0.020, 0.3),
        ("S4", 160, 1.0, 50, 1.15, 0.018, 0.3), ("S5", 320, 0.9, 30, 1.2, 0.018, 0.25), ("S6", 70, 1.0, 78, 1.45, 0.022, 0.15)]
SCAF_OBJ, SCAF_PTS = {}, {}
def scaffold(name, az, h, el, length, r0, bend):
    base, tr = at_trunk(h); d = sph(az, el); base = base + Vector((d.x, d.y, 0)).normalized() * tr * 0.5
    pts = branch_curve(base, d, length, bend=bend, droop=0.05, n=18, rng=rng, wobble=0.012 if name != "S1" else 0.0)
    if name == "S1":   # straight, gently rising through the graft site
        pts = [base + d * length * (i / 17) + Vector((0, 0, -0.06 * (i / 17) ** 2 * length)) for i in range(18)]
    radii = [r0 * (1 - 0.78 * (i / 17)) for i in range(18)]
    Vs, Fs = tube(pts, radii, sides=14 if name == "S1" else 10)
    allV, allF = list(Vs), list(Fs)
    laterals = []
    nl = 3 if name != "S1" else 2
    for j in range(nl):
        t = 0.45 + 0.17 * j + rng.uniform(-0.04, 0.04)
        if name == "S1": t = 0.62 + 0.2 * j
        i = int(t * 17); p = pts[i]; tang = (pts[i + 1] - pts[i]).normalized()
        side = tang.cross(Vector((0, 0, 1))).normalized() * (1 if j % 2 else -1)
        ld = (tang * 0.6 + side * 0.6 + Vector((0, 0, 0.55))).normalized()
        lp = branch_curve(p, ld, rng.uniform(0.32, 0.5), bend=0.2, n=8, rng=rng)
        lr = [radii[i] * 0.55 * (1 - 0.75 * (k / 7)) for k in range(8)]
        V2, F2 = tube(lp, lr, sides=8); o = len(allV); allV += V2; allF += [tuple(x + o for x in f) for f in F2]
        laterals.append(lp)
    ob = new_mesh_obj(name, allV, allF, COLL["Tree"]); ob.data.materials.append(M["twig"])
    # origin at the base for sway
    ob.data.transform(Matrix.Translation(-base)); ob.location = base
    ob.parent = TRUNK
    SCAF_OBJ[name] = ob; SCAF_PTS[name] = (pts, radii, laterals)
for s in SCAF: scaffold(*s)

# ------------------------------------------------------------------ foliage
LEAF_T = {"plum": leaf_template(0.072, 0.036, 0.75, 1.3, 0.22, 0.10), "peach": leaf_template(0.11, 0.028, 0.9, 1.9, 0.3, 0.2),
          "cherry": leaf_template(0.085, 0.040, 0.8, 1.5, 0.2, 0.12), "almond": leaf_template(0.09, 0.022, 0.9, 1.8, 0.28, 0.18)}
BLOSSOM_T = blossom_template()
FRUIT_T = {k: fruit_template(k) for k in ("peach", "apricot", "nectarine", "plum", "yplum", "gplum", "cherry", "almond")}
FRUIT_MAT = {"peach": 0, "apricot": 0, "almond": 0, "cherry": 1, "nectarine": 1, "plum": 2, "yplum": 2, "gplum": 2}

def basis_yz(ydir, zhint):
    y = ydir.normalized(); x = y.cross(zhint);
    if x.length < 1e-4: x = y.cross(Vector((1, 0, 0)))
    x.normalize(); z = x.cross(y)
    return Matrix((x, y, z)).transposed()

def path_nodes(pts, step, t0=0.08):
    L_ = [0.0]
    for a, b in zip(pts, pts[1:]): L_.append(L_[-1] + (b - a).length)
    out = []; s = L_[-1] * t0
    while s < L_[-1] * 0.985:
        i = max(k for k in range(len(L_)) if L_[k] <= s); i = min(i, len(pts) - 2)
        u = (s - L_[i]) / max(1e-6, L_[i + 1] - L_[i]); p = pts[i].lerp(pts[i + 1], u); tg = (pts[i + 1] - pts[i]).normalized()
        out.append((p, tg, s / L_[-1])); s += step
    return out

def foliage(name, paths, species, origin, parent, leaf_birth=(0.0, 0.0), leaf_step=0.032, per_node=2,
            blossom=None, fruit=None, coll=None, radius_at=None):
    """leaves (+ optional blossoms, fruits) along branch paths. Returns dict of objects (all with C27_Grow)."""
    lb = Batch(name + "_Leaves"); bb = Batch(name + "_Blossom"); fb = Batch(name + "_Fruit")
    k = 0
    for pts in paths:
        for p, tg, t in path_nodes(pts, leaf_step):
            k += 1
            side = tg.cross(Vector((0, 0, 1)));
            if side.length < 1e-3: side = Vector((1, 0, 0))
            side.normalize(); up = tg.cross(side)
            for j in range(per_node):
                ang = (k * 2.4 + j * math.pi) + rng.uniform(-0.4, 0.4)
                outw = (side * math.cos(ang) + up * math.sin(ang)).normalized()
                ydir = (tg * 0.55 + outw * 0.85 + Vector((0, 0, -0.15))).normalized()
                Mx = basis_yz(ydir, Vector((0, 0, 1)) + outw * 0.3)
                s = rng.uniform(0.75, 1.1)
                Mm = Matrix.Translation(p - origin) @ (Mx.to_4x4() @ Matrix.Scale(s, 4))
                birth = leaf_birth[0] + (leaf_birth[1] - leaf_birth[0]) * t
                lb.add(LEAF_T[species], Mm, tuple(p - origin), birth)
            if blossom and (k % blossom["every"] == 0):
                cols = blossom["cols"]
                for j in range(blossom.get("n", 2)):
                    ang = rng.uniform(0, 6.28); outw = (side * math.cos(ang) + up * math.sin(ang)).normalized()
                    zdir = (outw + Vector((0, 0, 0.6))).normalized()
                    Mx = basis_yz(zdir.cross(Vector((0.3, 0.1, 0))).normalized() if abs(zdir.z) < 0.99 else Vector((0, 1, 0)), zdir)
                    # blossom template faces +Z: build rotation taking Z->zdir
                    q = Vector((0, 0, 1)).rotation_difference(zdir); Mr = q.to_matrix().to_4x4() @ Matrix.Rotation(rng.uniform(0, 6.28), 4, 'Z')
                    c = rng.choice(cols); pp = p + outw * 0.012
                    birth = blossom["birth"][0] + (blossom["birth"][1] - blossom["birth"][0]) * t + rng.uniform(0, 0.05)
                    bb.add((BLOSSOM_T[0], BLOSSOM_T[1]), Matrix.Translation(pp - origin) @ Mr @ Matrix.Scale(rng.uniform(0.85, 1.15) * blossom.get("scale", 1.0), 4), tuple(pp - origin), birth, blossom["life"], c, 0)
            if fruit and (k % fruit["every"] == fruit.get("phase", 0)) and t > 0.15:
                kinds = fruit["kinds"]; kind, col = kinds[k % len(kinds)]
                ang = rng.uniform(0, 6.28); outw = (side * math.cos(ang) + up * math.sin(ang)).normalized()
                pp = p + outw * 0.006 - Vector((0, 0, 0.004))
                Mr = Matrix.Rotation(rng.uniform(0, 6.28), 4, 'Z') @ Matrix.Rotation(rng.uniform(-0.25, 0.25), 4, 'X')
                vcol = tuple(min(1, max(0, c * rng.uniform(0.85, 1.12))) for c in col)
                birth = fruit["birth"][0] + (fruit["birth"][1] - fruit["birth"][0]) * rng.random()
                n_ = 2 if kind == "cherry" else 1
                for q_ in range(n_):
                    Mq = Mr @ Matrix.Rotation(q_ * 2.6, 4, 'Z') @ Matrix.Rotation(0.3 * q_, 4, 'X')
                    fb.add(FRUIT_T[kind], Matrix.Translation(pp - origin) @ Mq @ Matrix.Scale(fruit.get("scale", 1.0), 4), tuple(pp - origin), birth, 99.0, vcol, FRUIT_MAT[kind])
    out = {}
    c = coll or COLL["Tree"]
    lo = lb.build([M["leaf_" + species]], c); out["leaves"] = lo
    if bb.V: out["blossom"] = bb.build([M["petal"]], c)
    if fb.V: out["fruit"] = fb.build([M["fruit_fuzzy"], M["fruit_gloss"], M["fruit_bloom"]], c)
    bpy.context.view_layer.update()
    for kk, ob in out.items():
        ob.location = origin; ob.parent = parent
        if parent is not None: ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return out

bpy.context.view_layer.update()
PLUM_FRUIT = {"every": 9, "kinds": [("plum", (0.20, 0.03, 0.22)), ("plum", (0.28, 0.04, 0.25))], "birth": (0.0, 0.0)}
BASE_FOL = {}
for nm, *_ in SCAF:
    pts, radii, lats = SCAF_PTS[nm]
    o = SCAF_OBJ[nm]
    paths = [pts[int(len(pts) * 0.35):]] + lats
    if nm == "S1": paths = [pts[int(len(pts) * 0.55):]] + lats       # keep the graft site clean of leaves
    BASE_FOL[nm] = foliage("Plum_" + nm, paths, "plum", o.matrix_world.translation.copy(), o, per_node=3, leaf_step=0.026, fruit=PLUM_FRUIT)
    for ob in BASE_FOL[nm].values(): add_grow(ob, [(1, 1.0)])

# background orchard: instances of the plain plum tree (grafts and props live in other collections)
ORCH = []
for (x, y) in [(-9, 7), (-4.5, 8), (0.5, 9), (5, 7.5), (9.5, 8.5), (-11, 14), (-5.5, 15), (0, 16), (6, 15), (11, 13), (-9, -6), (9, -7), (-12, 1), (12, 2), (-8, 26), (3, 27), (13, 24), (-15, -14), (15, -15), (0, -18)]:
    e = bpy.data.objects.new("Orchard", None); e.instance_type = 'COLLECTION'; e.instance_collection = COLL["Tree"]
    e.location = (x, y, 0); e.rotation_euler = (0, 0, rng.uniform(0, 6.28)); sc_ = rng.uniform(0.9, 1.25); e.scale = (sc_, sc_, sc_)
    link(e, COLL["Env"]); ORCH.append(e)

if STAGE == "tree":
    cd = bpy.data.cameras.new("Cam"); cd.lens = 28; cam = link(bpy.data.objects.new("Cam", cd)); sc.camera = cam
    cam.location = (0.5, -4.2, 1.5); cam.rotation_euler = (Vector((0, 0, 1.3)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.cycles.samples = 16; sc.cycles.use_denoising = True
    bpy.ops.wm.save_as_mainfile(filepath=OUT); print("SAVED", OUT); raise SystemExit

exec(open(os.path.join(HERE, "build_c27_film.py")).read())
