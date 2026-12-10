"""BulletHitTwice v001 stage A: sets, the oak (split for the blast), the man, the props, the newspaper room.
blender -b --factory-startup --python 01_build.py -- <assets_dir> <out.blend>
assets_dir holds dl/*.glb (Sketchfab via find_models.py) and ph/* (Poly Haven via fetch_polyhaven.py)."""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "lib_build.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
AS, OUT = a[0], a[1]
PKG = os.path.dirname(HERE)
random.seed(9)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 60; sc.render.fps_base = 1.0
sc.frame_start, sc.frame_end = 1, 3024
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
LOGO_W = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_white.png"
NEWS = Vector((300.0, 0.0, 0.0))          # the newspaper room, far from the field

def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_CHAR, C_FIELD, C_TREE, C_PROP, C_FX, C_NEWS = col("CHAR"), col("FIELD"), col("TREE"), col("PROPS"), col("FX"), col("NEWS")
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o); return o

def node_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; return m, m.node_tree

def emis(name, c, s):
    m, nt = node_mat(name)
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*c, 1); e.inputs["Strength"].default_value = s
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"]); return m

def img_mat(name, path, rough=0.6, alpha=False, emit=0.0):
    m, nt = node_mat(name); p = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path); t.image.name = os.path.basename(path)
    nt.links.new(t.outputs["Color"], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = rough
    if alpha: nt.links.new(t.outputs["Alpha"], p.inputs["Alpha"])
    if emit:
        nt.links.new(t.outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = emit
    return m

def value_node(nt, name, v=0.0):
    n = nt.nodes.new("ShaderNodeValue"); n.name = name; n.label = name; n.outputs[0].default_value = v; return n

# ================================================================== the man (ONE model): young in b1-3, back older in b4-9
MR, MB = human("Man", 1.0, 0.5, {"asian": 0.05, "caucasian": 0.85, "african": 0.10}, "short02/short02.mhclo",
               "young_caucasian_male/young_caucasian_male.mhmat", "eyebrow001/eyebrow001.mhclo", height=0.55, weight=0.5,
               muscle=0.55, clothes=["male_casualsuit01/male_casualsuit01.mhclo", "shoes03/shoes03.mhclo", "fedora01/fedora01.mhclo"])
bake_keys(MB); eye_fix(MR); eye_group_fix()
EG = bpy.data.node_groups.get("EnhancedEye")
for n in (EG.nodes if EG else []):
    if n.type == 'MATH' and abs(n.inputs[1].default_value - 0.92) < 1e-4: n.inputs[1].default_value = 0.96
for c in MR.children:
    if c.type != 'MESH': continue
    nl = c.name.lower()
    if "high-poly" in nl:
        for m in c.data.materials:
            for n in m.node_tree.nodes:
                if n.type == 'GROUP' and "IrisMajorColor" in n.inputs:
                    n.inputs["IrisMajorColor"].default_value = (0.10, 0.20, 0.40, 1); n.inputs["IrisMinorColor"].default_value = (0.03, 0.06, 0.15, 1)
    if any(k in nl for k in ("short", "eyebrow")):
        for m in c.data.materials: tint(m, (0.30, 0.16, 0.07))
    if c.name.endswith(".body"):
        for m in c.data.materials: tint(m, (1.0, 0.84, 0.70))
    if "teeth" in nl:
        for m in c.data.materials: tint(m, (1.5, 1.45, 1.4))
    if "casualsuit01" in nl:
        c.name = "Man.clothes"
        for m in c.data.materials: tint(m, (1.25, 0.55, 0.45))       # navy work shirt -> deep plum/burgundy, reads on green
    if "fedora" in nl:
        c.name = "Man.hat"
        dh = c.modifiers.new("over_hair", 'DISPLACE'); dh.strength = 0.009; dh.mid_level = 0.0
        for m in c.data.materials: tint(m, (0.75, 0.55, 0.35))       # warm brown felt
    if "suit" in nl or "shoes" in nl or "fedora" in nl or "clothes" in c.name or "hat" in c.name:
        so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
        i = c.modifiers.find("solid")
        while i > c.modifiers.find("Armature") + 1:
            c.modifiers.move(i, i - 1); i -= 1
    to_col(c, C_CHAR)
to_col(MR, C_CHAR)
# hair greys between the visits: AGE_MIX on hair + eyebrows (keyed in stage B)
for c in MR.children:
    if c.type == 'MESH' and any(k in c.name.lower() for k in ("short", "eyebrow")):
        for m in c.data.materials:
            for nd in list(m.node_tree.nodes):
                if nd.type == 'MIX' and nd.data_type == 'RGBA' and nd.blend_type == 'MULTIPLY':
                    mx = m.node_tree.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'
                    mx.inputs['B'].default_value = (0.42, 0.40, 0.38, 1); mx.inputs['Factor'].default_value = 0.0
                    out = list(nd.outputs['Result'].links)
                    m.node_tree.links.new(nd.outputs['Result'], mx.inputs['A'])
                    for lk in out: m.node_tree.links.new(mx.outputs['Result'], lk.to_socket)
                    mx.name = "AGE_MIX"
# a thin clean red graze line on the right temple (hidden until the bullet passes; stage B keys it)
hb = MR.data.bones["head"]
# ================================================================== field
M_GROUND, nt = node_mat("M_Ground"); p = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.35; nz.inputs["Detail"].default_value = 4
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.10, 0.36, 0.03, 1); cr.color_ramp.elements[1].color = (0.34, 0.55, 0.06, 1)
nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
snowm = nt.nodes.new("ShaderNodeMix"); snowm.data_type = 'RGBA'; snowm.inputs["B"].default_value = (0.92, 0.95, 1.0, 1)
sv = value_node(nt, "SNOW"); nt.links.new(sv.outputs[0], snowm.inputs["Factor"])
nt.links.new(cr.outputs["Color"], snowm.inputs["A"]); nt.links.new(snowm.outputs["Result"], p.inputs["Base Color"])
p.inputs["Roughness"].default_value = 0.85
bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=120, size=900, location=(0, 0, 0))
GROUND = bpy.context.active_object; GROUND.name = "Ground"; GROUND.data.materials.append(M_GROUND)
for v in GROUND.data.vertices:            # flat in the action area (r < 60 m), rolling hills beyond
    r = Vector((v.co.x, v.co.y)).length
    if r > 60:
        k = min(1.0, (r - 60) / 120.0)
        v.co.z = k * (6 * math.sin(v.co.x * 0.013) * math.cos(v.co.y * 0.011) + 9 * math.sin(v.co.y * 0.007 + 1.0) + 7)
for pl in GROUND.data.polygons: pl.use_smooth = True
to_col(GROUND, C_FIELD)

# ---- grass: Poly Haven grass_medium_02 clumps scattered with geometry nodes in the action area
GR_BLEND = os.path.join(AS, "ph/grass_medium_02/grass_medium_02_1k.blend")
with bpy.data.libraries.load(GR_BLEND) as (src, dst):
    dst.objects = [n for n in src.objects if n.startswith("grass_medium_02_") and not n.endswith("_geo") and "geometry_nodes" not in n]
GRC = bpy.data.collections.new("GrassClumps")
for o in dst.objects:
    if o is None or o.type != 'MESH': continue
    GRC.objects.link(o); o.location = (0, 0, -50)
GRASS_MAT = None
for o in GRC.objects:
    for m in o.data.materials:
        if m and m.use_nodes and GRASS_MAT is None: GRASS_MAT = m
if GRASS_MAT:
    nt = GRASS_MAT.node_tree
    p = [n for n in nt.nodes if n.type == 'GROUP' and "Diffuse" in n.inputs][0]
    tgt = p.inputs["Diffuse"]
    lk = tgt.links[0] if tgt.is_linked else None
    if lk:
        src_s = lk.from_socket
        sat = nt.nodes.new("ShaderNodeHueSaturation"); sat.inputs["Hue"].default_value = 0.53; sat.inputs["Saturation"].default_value = 1.6; sat.inputs["Value"].default_value = 1.25
        mixs = nt.nodes.new("ShaderNodeMix"); mixs.data_type = 'RGBA'; mixs.inputs["B"].default_value = (0.92, 0.95, 1.0, 1)
        sv = value_node(nt, "SNOW"); nt.links.new(sv.outputs[0], mixs.inputs["Factor"])
        nt.links.new(src_s, sat.inputs["Color"]); nt.links.new(sat.outputs["Color"], mixs.inputs["A"]); nt.links.new(mixs.outputs["Result"], tgt)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
GP = bpy.context.active_object; GP.name = "GrassPatch"; GP.scale = (34, 26, 1); bpy.ops.object.transform_apply(scale=True)
GP.location = (-4.0, -1.0, 0.0); to_col(GP, C_FIELD)
GP.visible_camera = True
gn = GP.modifiers.new("scatter", 'NODES'); tree = bpy.data.node_groups.new("GrassScatter", 'GeometryNodeTree'); gn.node_group = tree
tree.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
tree.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
N = tree.nodes; L = tree.links
gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
dist = N.new("GeometryNodeDistributePointsOnFaces"); dist.distribute_method = 'POISSON'
dist.inputs["Distance Min"].default_value = 0.07; dist.inputs["Density Max"].default_value = 70.0; dist.inputs["Seed"].default_value = 3
ci = N.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = GRC; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
inst = N.new("GeometryNodeInstanceOnPoints"); inst.inputs["Pick Instance"].default_value = True
rnd_i = N.new("FunctionNodeRandomValue"); rnd_i.data_type = 'INT'
for _i in rnd_i.inputs:
    if _i.type == 'INT' and _i.name == "Min": _i.default_value = 0
    if _i.type == 'INT' and _i.name == "Max": _i.default_value = 8
def _out(node, typ):
    return [o for o in node.outputs if o.type == typ and o.enabled][0]
rnd_r = N.new("FunctionNodeRandomValue"); rnd_r.data_type = 'FLOAT_VECTOR'
for _i in rnd_r.inputs:
    if _i.type == 'VECTOR' and _i.name == "Max": _i.default_value = (0, 0, 6.28)
rnd_s = N.new("FunctionNodeRandomValue"); rnd_s.data_type = 'FLOAT'
for _i in rnd_s.inputs:
    if _i.type == 'VALUE' and _i.name == "Min": _i.default_value = 0.8
    if _i.type == 'VALUE' and _i.name == "Max": _i.default_value = 1.4
# keep clear: the trunk, the crate, the fuse line and the man's marks are cut out by a density mask (distance to a few points)
pos = N.new("GeometryNodeInputPosition")
masks = []
for (cx, cy, rr) in ((0.0, 0.0, 1.0),):
    d_ = N.new("ShaderNodeVectorMath"); d_.operation = 'DISTANCE'; d_.inputs[1].default_value = (cx, cy, 0)
    L.new(pos.outputs[0], d_.inputs[0])
    gt = N.new("FunctionNodeCompare"); gt.data_type = 'FLOAT'; gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = rr
    L.new(d_.outputs["Value"], gt.inputs[0]); masks.append(gt)
L.new(gi.outputs[0], dist.inputs["Mesh"]); L.new(masks[0].outputs[0], dist.inputs["Selection"])
L.new(dist.outputs["Points"], inst.inputs["Points"]); L.new(ci.outputs[0], inst.inputs["Instance"])
L.new(_out(rnd_i, 'INT'), inst.inputs["Instance Index"]); L.new(_out(rnd_r, 'VECTOR'), inst.inputs["Rotation"]); L.new(_out(rnd_s, 'VALUE'), inst.inputs["Scale"])
L.new(inst.outputs[0], go.inputs[0])
GP.data.materials.append(M_GROUND)

# ---- sky: bright Texas blue (camera rays see a gradient; lighting from a soft blue world + warm sun)
w = bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True; nt = w.node_tree
bg = nt.nodes["Background"]; out = nt.nodes["World Output"]
lp = nt.nodes.new("ShaderNodeLightPath"); tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
grad = nt.nodes.new("ShaderNodeValToRGB"); grad.color_ramp.elements[0].position = 0.0; grad.color_ramp.elements[0].color = (0.62, 0.84, 1.0, 1)
grad.color_ramp.elements[1].position = 0.55; grad.color_ramp.elements[1].color = (0.05, 0.36, 0.95, 1)
nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], grad.inputs["Fac"])
bg_cam = nt.nodes.new("ShaderNodeBackground"); nt.links.new(grad.outputs["Color"], bg_cam.inputs["Color"]); bg_cam.inputs["Strength"].default_value = 1.0
bg.inputs["Color"].default_value = (0.45, 0.62, 1.0, 1); bg.inputs["Strength"].default_value = 0.85
mixw = nt.nodes.new("ShaderNodeMixShader")
nt.links.new(lp.outputs["Is Camera Ray"], mixw.inputs["Fac"]); nt.links.new(bg.outputs[0], mixw.inputs[1]); nt.links.new(bg_cam.outputs[0], mixw.inputs[2])
nt.links.new(mixw.outputs[0], out.inputs["Surface"])
WORLD_SKY = grad
rim = bpy.data.lights.new("RimSun", 'SUN'); rim.energy = 2.6; rim.color = (0.70, 0.85, 1.0); rim.angle = R_(4)
RIM = bpy.data.objects.new("RimSun", rim); C_FIELD.objects.link(RIM); RIM.rotation_euler = (R_(62), R_(-6), R_(40))
sun = bpy.data.lights.new("Sun", 'SUN'); sun.energy = 4.2; sun.color = (1.0, 0.93, 0.80); sun.angle = R_(3)
SUN = bpy.data.objects.new("Sun", sun); C_FIELD.objects.link(SUN); SUN.rotation_euler = (R_(48), R_(8), R_(-140))
# soft cumulus clouds: displaced, flattened blobs far away, bright white
M_CLOUD = mat("M_Cloud", (1.0, 1.0, 1.0), rough=1.0, emit=((1.0, 1.0, 1.0), 0.6)); M_CLOUD.node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = 0.0
ctex = bpy.data.textures.new("cloudtex", 'CLOUDS'); ctex.noise_scale = 0.6
for i in range(16):
    ang = R_(i * 360 / 16 + random.uniform(-8, 8)); r = random.uniform(230, 330)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1, location=(r * math.cos(ang), r * math.sin(ang), random.uniform(55, 95)))
    o = bpy.context.active_object; o.name = "Cloud%02d" % i; o.scale = (random.uniform(22, 40), random.uniform(14, 24), random.uniform(7, 11))
    dm = o.modifiers.new("d", 'DISPLACE'); dm.texture = ctex; dm.strength = 0.45; dm.texture_coords = 'LOCAL'
    o.data.materials.append(M_CLOUD); bpy.ops.object.shade_smooth(); o.visible_shadow = False
    to_col(o, C_FIELD)

# ================================================================== the oak (CC-BY), split at the blast band
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(AS, "dl/oak1.glb"))
new = [o for o in bpy.data.objects if o not in before]
WOOD = [o for o in new if o.type == 'MESH' and "Tree_0" in o.name][0]; LEAF = [o for o in new if o.type == 'MESH' and "Tree_1" in o.name][0]
for o in (WOOD, LEAF):
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for o in new:
    if o not in (WOOD, LEAF): bpy.data.objects.remove(o, do_unlink=True)
S_TREE = 1.45
for o in (WOOD, LEAF):
    o.scale = Vector(o.scale) * S_TREE; o.location = Vector(o.location) * S_TREE
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
# trunk axis: centre of the trunk ring at 1.6 m
def ring_centre(obj, z, tol=0.12):
    pts = [obj.matrix_world @ v.co for v in obj.data.vertices if abs((obj.matrix_world @ v.co).z - z) < tol]
    pts = [p_ for p_ in pts if (p_.to_2d()).length < 2.0]
    c = sum((p_ for p_ in pts), Vector()) / len(pts); r = sum(((p_ - c).to_2d().length for p_ in pts)) / len(pts)
    return c, r
c16, r16 = ring_centre(WOOD, 1.6)
shift = Vector((-c16.x, -c16.y, 0))
for o in (WOOD, LEAF):
    o.data.transform(Matrix.Translation(shift))
print("TRUNK r@1.6", round(r16, 3))
Z1, Z2 = 1.05, 2.25
def split(obj, z, keep_above):
    o = obj.copy(); o.data = obj.data.copy(); bpy.context.collection.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(o.data)
    res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1),
                                 clear_inner=keep_above, clear_outer=not keep_above)
    cut_edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    try: bmesh.ops.holes_fill(bm, edges=cut_edges, sides=0)
    except Exception as e_: print("fill fail", e_)
    bm.to_mesh(o.data); bm.free(); return o
TOP = split(WOOD, Z2, True); TOP.name = "Oak_Top"
lowpart = split(WOOD, Z2, False)
STUMP = split(lowpart, Z1, False); STUMP.name = "Oak_Stump"
BAND = split(lowpart, Z1, True); BAND.name = "Oak_Band"
bpy.data.objects.remove(lowpart, do_unlink=True); bpy.data.objects.remove(WOOD, do_unlink=True)
LEAF.name = "Oak_Leaves"
_lc = []
for k_, ang_ in enumerate((47.0, -61.0)):
    lo = LEAF.copy(); lo.data = LEAF.data; C_TREE.objects.link(lo); lo.name = "Oak_Leaves%d" % (k_ + 1)
    lo.matrix_world = Matrix.Rotation(R_(ang_), 4, 'Z') @ Matrix.Scale(0.97, 4) @ LEAF.matrix_world; _lc.append(lo)
for o in (TOP, STUMP, BAND, LEAF): to_col(o, C_TREE)
# wood cut faces: rings in world space around the trunk axis
BARK_MAT = TOP.data.materials[0]; BARK_MAT.name = "M_Bark"
soften(TOP, rough_min=0.5)
M_RINGS, nt = node_mat("M_Rings"); p = nt.nodes["Principled BSDF"]
geo = nt.nodes.new("ShaderNodeNewGeometry"); sxy = nt.nodes.new("ShaderNodeSeparateXYZ"); cmb = nt.nodes.new("ShaderNodeCombineXYZ")
nt.links.new(geo.outputs["Position"], sxy.inputs[0]); nt.links.new(sxy.outputs["X"], cmb.inputs["X"]); nt.links.new(sxy.outputs["Y"], cmb.inputs["Y"])
ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'; nt.links.new(cmb.outputs[0], ln.inputs[0])
nz2 = nt.nodes.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 3.0
addn = nt.nodes.new("ShaderNodeMath"); addn.operation = 'MULTIPLY_ADD'; addn.inputs[1].default_value = 0.006
nt.links.new(nz2.outputs["Fac"], addn.inputs[0]); nt.links.new(ln.outputs["Value"], addn.inputs[2]); nt.links.new(geo.outputs["Position"], nz2.inputs["Vector"])
sinn = nt.nodes.new("ShaderNodeMath"); sinn.operation = 'MULTIPLY'; sinn.inputs[1].default_value = 2 * math.pi / 0.0085
nt.links.new(addn.outputs[0], sinn.inputs[0]); sn = nt.nodes.new("ShaderNodeMath"); sn.operation = 'SINE'; nt.links.new(sinn.outputs[0], sn.inputs[0])
rr = nt.nodes.new("ShaderNodeValToRGB"); rr.color_ramp.elements[0].color = (0.55, 0.28, 0.08, 1); rr.color_ramp.elements[1].color = (0.92, 0.66, 0.34, 1)
rr.color_ramp.elements[0].position = 0.62; rr.color_ramp.elements[1].position = 0.92
nt.links.new(sn.outputs[0], rr.inputs["Fac"])
# bark rim: beyond r_bark the cut face shows dark bark
rim = nt.nodes.new("ShaderNodeMath"); rim.operation = 'GREATER_THAN'; rim.inputs[1].default_value = r16 * 0.93
nt.links.new(ln.outputs["Value"], rim.inputs[0])
mixr = nt.nodes.new("ShaderNodeMix"); mixr.data_type = 'RGBA'; mixr.inputs["B"].default_value = (0.20, 0.11, 0.05, 1)
nt.links.new(rim.outputs[0], mixr.inputs["Factor"]); nt.links.new(rr.outputs["Color"], mixr.inputs["A"]); nt.links.new(mixr.outputs["Result"], p.inputs["Base Color"])
p.inputs["Roughness"].default_value = 0.8; p.inputs["Coat Weight"].default_value = 0.0; p.inputs["Specular IOR Level"].default_value = 0.2
for o in (TOP, STUMP, BAND):
    o.data.materials.append(M_RINGS); mi = len(o.data.materials) - 1
    for pl in o.data.polygons:
        if abs(pl.normal.z) > 0.97 and pl.area > 0.0005:
            cz = (o.matrix_world @ pl.center).z
            if abs(cz - Z1) < 0.02 or abs(cz - Z2) < 0.02: pl.material_index = mi
# the crown's pivot at the trunk centre of the upper cut (the topple turns about it)
def set_origin(o, wp):
    wp = Vector(wp); o.data.transform(Matrix.Translation(-(o.matrix_world.inverted() @ wp))); o.location = wp
set_origin(TOP, (0, 0, Z2))
for lo in [LEAF] + _lc: lo.parent = TOP; lo.matrix_parent_inverse = TOP.matrix_world.inverted()
# ---- the cross-section (camera push into the bullet hole): back half of the band, cut on the vertical plane holding the bullet path
sc["TRUNK_R"] = r16; sc["Z1"] = Z1; sc["Z2"] = Z2
# the man's first mark and the bullet line (tree behind him, the shooter off-screen in front of him)
MAN1 = Vector((-3.30, -1.10, 0.0))
LINE = (Vector((0, 0, 0)) - MAN1).normalized(); LINE.z = 0; LINE.normalize()      # from the man toward the tree
PERP = Vector((-LINE.y, LINE.x, 0))
sc["LINE"] = tuple(LINE); sc["MAN1"] = tuple(MAN1)
ZC = 1.663                                   # the bullet's height: the end-grain slice runs through it
sc["ZC"] = ZC
CUT = BAND.copy(); CUT.data = BAND.data.copy(); CUT.name = "Oak_Cutaway"; C_TREE.objects.link(CUT)
bm = bmesh.new(); bm.from_mesh(CUT.data)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, ZC), plane_no=(0, 0, 1), clear_outer=True)
bm.to_mesh(CUT.data); bm.free()
for pl in CUT.data.polygons: pl.material_index = 0
# the end-grain face: a fan from the pith to the bark edge measured by rays at ZC (growth rings + bark rim from M_Rings)
binv = BAND.matrix_world.inverted()
bm = bmesh.new(); cen = bm.verts.new((0, 0, ZC)); rim = []
for i in range(120):
    a_ = 2 * math.pi * i / 120; dv = Vector((math.cos(a_), math.sin(a_), 0))
    ok, loc, nrm, idx = BAND.ray_cast(binv @ (dv * 3.0 + Vector((0, 0, ZC))), binv.to_3x3() @ (-dv))
    q = (BAND.matrix_world @ loc) if ok else dv * r16 + Vector((0, 0, ZC))
    q = Vector((q.x, q.y, ZC)) - dv * 0.003; rim.append([bm.verts.new(q * (k / 6.0) + Vector((0, 0, ZC)) * (1 - k / 6.0)) for k in range(1, 7)])
for i in range(120):
    A, B_ = rim[i], rim[(i + 1) % 120]
    bm.faces.new((cen, A[0], B_[0]))
    for k in range(5): bm.faces.new((A[k], A[k + 1], B_[k + 1], B_[k]))
me = bpy.data.meshes.new("CutFace"); bm.to_mesh(me); bm.free()
CUTF = bpy.data.objects.new("Oak_CutFace", me); C_TREE.objects.link(CUTF); me.materials.append(M_RINGS)
for pl in me.polygons: pl.use_smooth = False
CUTF.parent = CUT; CUTF.matrix_parent_inverse = CUT.matrix_world.inverted()
CUTF.hide_render = True; CUTF.hide_viewport = True
CUT.hide_render = True; CUT.hide_viewport = True
# ---- the bullet hole + its scar (bark callus that heals over during the time-lapse)
def trunk_hit(z, dirv):
    """ray from outside along -dirv onto the band: the bark point facing direction dirv"""
    o = BAND if Z1 < z < Z2 else (STUMP if z <= Z1 else TOP); inv = o.matrix_world.inverted()
    org = Vector((0, 0, z)) + dirv * 3.0
    ok, loc, nrm, idx = o.ray_cast(inv @ org, inv.to_3x3() @ (-dirv))
    return (o.matrix_world @ loc, (o.matrix_world.to_3x3() @ nrm).normalized()) if ok else (None, None)
HIT, HN = trunk_hit(1.62, -LINE)
print("HIT", HIT, HN)
sc["HIT"] = tuple(HIT); sc["HN"] = tuple(HN)
M_HOLE = mat("M_Hole", (0.03, 0.015, 0.01), rough=0.9)
bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.03, vertices=16)
HOLE = bpy.context.active_object; HOLE.name = "BulletHole"; HOLE.data.materials.append(M_HOLE)
HOLE.matrix_world = Matrix.Translation(HIT - HN * 0.012) @ HN.to_track_quat('Z', 'Y').to_matrix().to_4x4()
to_col(HOLE, C_TREE); HOLE.hide_render = True; HOLE.hide_viewport = True
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, segments=24, ring_count=12)
CAL = bpy.context.active_object; CAL.name = "BarkCallus"; CAL.data.materials.append(BARK_MAT)
CAL.matrix_world = Matrix.Translation(HIT - HN * 0.03) @ HN.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Diagonal((1.0, 1.25, 0.45, 1))
dmc = CAL.modifiers.new("d", 'DISPLACE'); tx_ = bpy.data.textures.new("calt", 'CLOUDS'); tx_.noise_scale = 0.03; dmc.texture = tx_; dmc.strength = 0.012
bpy.ops.object.shade_smooth(); to_col(CAL, C_TREE); CAL.scale = (0.001, 0.001, 0.001)

# ================================================================== props
M_STEEL = mat("M_Steel", (0.70, 0.72, 0.76), rough=0.28, metal=1.0)
M_HANDLE = mat("M_AxeHandle", (0.62, 0.36, 0.14), rough=0.45, coat=0.25)
M_COPPER = mat("M_Bullet", (0.72, 0.56, 0.36), rough=0.32, metal=1.0)
# ---- the bullet: a round-nose slug (lathe), 1.6x real size so it reads in the macros
prof = [(0.0, 0.0), (0.0049, 0.0), (0.0050, 0.002), (0.0050, 0.012), (0.0048, 0.015), (0.0042, 0.018), (0.0032, 0.021), (0.0018, 0.0235), (0.0, 0.025)]
bm = bmesh.new(); segs = 32; rings = []
for r_, z_ in prof:
    rings.append([bm.verts.new((r_ * math.cos(2 * math.pi * i / segs), r_ * math.sin(2 * math.pi * i / segs), z_)) for i in range(segs)])
for a_, b_ in zip(rings, rings[1:]):
    for i in range(segs):
        bm.faces.new((a_[i], a_[(i + 1) % segs], b_[(i + 1) % segs], b_[i]))
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
me = bpy.data.meshes.new("Bullet"); bm.to_mesh(me); bm.free()
BULLET = bpy.data.objects.new("Bullet", me); C_PROP.objects.link(BULLET); me.materials.append(M_COPPER); BULLET.visible_shadow = False
# motion blur stays ON for the bullet: the camera tracks it, so its relative motion is ~0 and it renders sharp (the old ghost came from the separate groove objects, now joined)
for pl in me.polygons: pl.use_smooth = True
me.transform(Matrix.Translation((0, 0, -0.0125)))      # origin at its middle, nose +Z
# cannelure band (two dark grooves) so it reads as a bullet, not a pill
GRV = []
for zz in (-0.0075, -0.0045):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.00502, minor_radius=0.00035, major_segments=32, minor_segments=6, location=(0, 0, zz))
    t_ = bpy.context.active_object; t_.data.materials.append(mat("M_BulletGroove", (0.25, 0.12, 0.06), rough=0.4, metal=1.0))
    t_.matrix_world = BULLET.matrix_world @ t_.matrix_world; GRV.append(t_)
bpy.ops.object.select_all(action='DESELECT')
for t_ in GRV: t_.select_set(True)
BULLET.select_set(True); bpy.context.view_layer.objects.active = BULLET; bpy.ops.object.join()      # ONE object: one visibility, no blur on its parts
# shock rings + trail (stylised air disturbance in bullet time)
M_RING = mat("M_ShockRing", (0.9, 0.95, 1.0), rough=0.2, emit=((0.85, 0.92, 1.0), 0.6)); M_RING.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.12
RINGS = []
for i in range(2):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.012 + 0.006 * i, minor_radius=0.0005, major_segments=40, minor_segments=6, location=(0, 0, -0.022 - 0.022 * i))
    t_ = bpy.context.active_object; t_.name = "ShockRing%d" % i; t_.data.materials.append(M_RING); t_.parent = BULLET; to_col(t_, C_FX)
    t_.visible_shadow = False; RINGS.append(t_)
bm = bmesh.new(); segs = 24; rings = []
for z_, r_ in ((-0.006, 0.0055), (-0.04, 0.008), (-0.08, 0.011), (-0.12, 0.013)):
    rings.append([bm.verts.new((r_ * math.cos(2 * math.pi * i / segs), r_ * math.sin(2 * math.pi * i / segs), z_)) for i in range(segs)])
for a_, b_ in zip(rings, rings[1:]):
    for i in range(segs): bm.faces.new((a_[i], a_[(i + 1) % segs], b_[(i + 1) % segs], b_[i]))
me = bpy.data.meshes.new("HazeTrail"); bm.to_mesh(me); bm.free()
HAZE = bpy.data.objects.new("HazeTrail", me); C_FX.objects.link(HAZE); HAZE.parent = BULLET; HAZE.visible_shadow = False
mh_, nth = node_mat("M_Haze")
for n in list(nth.nodes):
    if n.type != 'OUTPUT_MATERIAL': nth.nodes.remove(n)
gl = nth.nodes.new("ShaderNodeBsdfRefraction"); gl.inputs["IOR"].default_value = 1.035; gl.inputs["Roughness"].default_value = 0.0
nzh = nth.nodes.new("ShaderNodeTexNoise"); nzh.inputs["Scale"].default_value = 180.0; bph = nth.nodes.new("ShaderNodeBump"); bph.inputs["Strength"].default_value = 0.6
nth.links.new(nzh.outputs["Fac"], bph.inputs["Height"]); nth.links.new(bph.outputs["Normal"], gl.inputs["Normal"])
nth.links.new(gl.outputs[0], nth.nodes["Material Output"].inputs["Surface"]); me.materials.append(mh_)
for pl in me.polygons: pl.use_smooth = True
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.03, major_segments=64, minor_segments=8)
SHOCK = bpy.context.active_object; SHOCK.name = "Shockwave"; SHOCK.data.materials.append(emis("M_Shock", (1.0, 0.75, 0.45), 2.0)); SHOCK.scale = (1, 1, 0.25)
SHOCK.visible_shadow = False; to_col(SHOCK, C_FX); SHOCK.location = (0, 0, -30)
M_LEAFG = mat("M_BlastLeaf", (0.20, 0.55, 0.05), rough=0.6)
for i in range(50):
    bpy.ops.mesh.primitive_plane_add(size=0.07)
    o = bpy.context.active_object; o.name = "BlastLeaf%02d" % i; o.scale = (1, 0.55, 1); o.data.materials.append(M_LEAFG); to_col(o, C_FX); o.location = (0, 0, -40)
cdh = bpy.data.curves.new("HairStrand", 'CURVE'); cdh.dimensions = '3D'; cdh.bevel_depth = 0.0009
sp_ = cdh.splines.new('BEZIER'); sp_.bezier_points.add(2)
for i, q in enumerate(((0, 0, 0), (0.015, 0.0, 0.012), (0.035, 0.0, 0.016))):
    sp_.bezier_points[i].co = q; sp_.bezier_points[i].handle_left_type = sp_.bezier_points[i].handle_right_type = 'AUTO'
STRAND = bpy.data.objects.new("HairStrand", cdh); C_CHAR.objects.link(STRAND); cdh.materials.append(mat("M_Strand", (0.10, 0.05, 0.02), rough=0.5))
# ---- the axe (stuck in the trunk at hip height, on the side the man works from)
bm = bmesh.new()
L_ = 0.82; segs = 12
for i in range(9):          # handle: slightly curved, oval section
    u = i / 8.0; z_ = u * L_; off = 0.025 * math.sin(math.pi * u)
    ring = [bm.verts.new((0.017 * math.cos(2 * math.pi * k / segs) + off, 0.012 * math.sin(2 * math.pi * k / segs), z_)) for k in range(segs)]
    if i: [bm.faces.new((prev[k], prev[(k + 1) % segs], ring[(k + 1) % segs], ring[k])) for k in range(segs)]
    prev = ring
bmesh.ops.contextual_create(bm, geom=prev); me = bpy.data.meshes.new("AxeHandle"); bm.to_mesh(me); bm.free()
AXH = bpy.data.objects.new("AxeHandle", me); me.materials.append(M_HANDLE); C_PROP.objects.link(AXH)
for pl in me.polygons: pl.use_smooth = True
bm = bmesh.new()       # axe head: an eye block + a flaring wedge blade (local: handle axis Z, blade toward +X)
vs = [(-0.035, -0.022, -0.04), (0.03, -0.022, -0.045), (0.03, 0.022, -0.045), (-0.035, 0.022, -0.04),
      (-0.035, -0.022, 0.04), (0.03, -0.022, 0.045), (0.03, 0.022, 0.045), (-0.035, 0.022, 0.04),
      (0.16, -0.002, -0.075), (0.16, 0.002, -0.075), (0.16, 0.002, 0.07), (0.16, -0.002, 0.07)]
V = [bm.verts.new(v) for v in vs]
for f_ in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (3, 2, 6, 7), (0, 3, 7, 4), (1, 8, 11, 5), (2, 6, 10, 9), (5, 11, 10, 6), (1, 2, 9, 8), (8, 9, 10, 11)):
    bm.faces.new([V[i] for i in f_])
me = bpy.data.meshes.new("AxeHead"); bm.to_mesh(me); bm.free()
AXE = bpy.data.objects.new("AxeHead", me); me.materials.append(M_STEEL); C_PROP.objects.link(AXE)
bv = AXE.modifiers.new("b", 'BEVEL'); bv.width = 0.004; bv.segments = 2
AXE.location = (0, 0, L_ - 0.05); AXE.parent = AXH
# stuck: the blade bitten 4 cm into the bark at 1.0 m on the man's side, the handle sloping down-out toward him
AXE_DIR = (-LINE + PERP * 0.55).normalized()
p_hit, n_hit = trunk_hit(1.00, AXE_DIR)
blade_pt = p_hit - n_hit * 0.04
hx = n_hit.copy(); hx.z = 0; hx.normalize()
zax = (hx * 0.95 + Vector((0, 0, -0.30))).normalized()       # handle axis, from the head out to the knob end
# head's +X (blade) points into the trunk = -hx; handle +Z points from knob to head = -zax
Zl = -zax; Xl = (-hx - Zl * (-hx).dot(Zl)).normalized(); Yl = Zl.cross(Xl)
Mh = Matrix((Xl, Yl, Zl)).transposed().to_4x4()
AXH.matrix_world = Matrix.Translation(blade_pt - Mh.to_3x3() @ Vector((0.13, 0, L_ - 0.05))) @ Mh
sc["AXE_GRIP"] = tuple(AXH.matrix_world @ Vector((0.0, 0, 0.18)))
sc["AXE_GRIP2"] = tuple(AXH.matrix_world @ Vector((0.0, 0, 0.36)))
# chips on the grass below the notch
M_CHIP = mat("M_Chip", (0.90, 0.66, 0.36), rough=0.6)
for i in range(14):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(p_hit.x + n_hit.x * random.uniform(0.2, 0.9) + random.uniform(-0.3, 0.3), p_hit.y + n_hit.y * random.uniform(0.2, 0.9) + random.uniform(-0.3, 0.3), 0.012))
    o = bpy.context.active_object; o.scale = (random.uniform(0.02, 0.05), random.uniform(0.01, 0.02), 0.006); o.rotation_euler = (0, 0, random.uniform(0, 6.3))
    o.data.materials.append(M_CHIP); o.name = "AxeChip"; to_col(o, C_PROP)
AXE_PARTS = [AXH, AXE]
for o in AXE_PARTS: o.hide_render = True; o.hide_viewport = True
# ---- the dynamite bundle (CC-BY) strapped at chest height, facing the man's side
DYN = imp(os.path.join(AS, "dl/dyn5.glb"), "Dynamite", target_dim=0.24, axis=2)
soften(DYN, rough_min=0.45); to_col(DYN, C_PROP)
for m in DYN.data.materials: tint(m, (1.25, 0.85, 0.85))
p_dyn, n_dyn = trunk_hit(1.30, -LINE)
dd = DYN.dimensions
X_ = n_dyn.copy(); X_.z = 0; X_.normalize()
Mdyn = Matrix((Vector((-X_.y, X_.x, 0)), X_, Vector((0, 0, 1)))).transposed().to_4x4()
DYN.matrix_world = Matrix.Translation(p_dyn + X_ * (dd.y * 0.5 + 0.002) - Vector((0, 0, dd.z * 0.5))) @ Mdyn
sc["DYN_PT"] = tuple(p_dyn + X_ * (dd.y + 0.004)); sc["DYN_N"] = tuple(X_)
# strap: a leather band hugging the trunk + over the bundle (shrinkwrapped ring, solidified)
bm = bmesh.new(); ring = []
for i in range(96):
    a_ = 2 * math.pi * i / 96; dv = Vector((math.cos(a_), math.sin(a_), 0))
    ph, pn = trunk_hit(1.30, dv)
    if ph is None: ph = dv * r16 + Vector((0, 0, 1.30))
    q = Vector((ph.x, ph.y, 0)); q = q + q.normalized() * 0.006
    ring.append((bm.verts.new((q.x, q.y, 1.2775)), bm.verts.new((q.x, q.y, 1.3225))))
for i in range(96):
    a0, b0 = ring[i]; a1, b1 = ring[(i + 1) % 96]; bm.faces.new((a0, a1, b1, b0))
me = bpy.data.meshes.new("Strap"); bm.to_mesh(me); bm.free()
STRAP = bpy.data.objects.new("Strap", me); bpy.context.collection.objects.link(STRAP)
bpy.context.view_layer.objects.active = STRAP
SBAND = box("StrapBand", (0.16, 0.012, 0.045), (0, 0, 0), mat("M_StrapB", (0.35, 0.16, 0.05), rough=0.55, coat=0.2), bevel=0.003)
SBAND.matrix_world = Matrix.Translation(p_dyn + X_ * (dd.y + 0.008) + Vector((0, 0, 0.055))) @ Mdyn; to_col(SBAND, C_PROP)
so = STRAP.modifiers.new("s", 'SOLIDIFY'); so.thickness = 0.005
STRAP.data.materials.append(mat("M_Strap", (0.35, 0.16, 0.05), rough=0.55, coat=0.2)); bpy.ops.object.shade_smooth(); to_col(STRAP, C_PROP)
# ---- the crate (Poly Haven CC0) with the DA KRAS FILMS stencil, out on the man's line at the fuse end
MAN2 = -LINE * 7.2
sc["MAN2"] = tuple(MAN2)
with bpy.data.libraries.load(os.path.join(AS, "ph/wooden_crate_02/wooden_crate_02_1k.blend")) as (src, dst):
    dst.objects = [n for n in src.objects]
crate_objs = [o for o in dst.objects if o and o.type == 'MESH']
for o in crate_objs: C_PROP.objects.link(o)
CRATE = [o for o in crate_objs if o.name.endswith("crate")][0]; LID = [o for o in crate_objs if o.name.endswith("lid")][0]
CRATE.name = "Crate"; LID.name = "CrateLid"
soften(CRATE, rough_min=0.5)
_clean = bpy.data.images.load(os.path.join(PKG, "assets/tex/crate_diff_clean.jpg")); _clean.name = "crate_diff_clean"
for m in CRATE.data.materials:
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image and "diff" in n.image.name: n.image = _clean
CRATE_POS = -LINE * 1.75 + PERP * 1.55
yaw_c = math.atan2(LINE.y, LINE.x) + math.pi / 2       # long side (local Y) along... set below
CRATE.matrix_world = Matrix.Translation(CRATE_POS) @ Matrix.Rotation(math.atan2(LINE.y, LINE.x) - math.pi / 2, 4, 'Z')
CRATE2 = CRATE.copy(); C_PROP.objects.link(CRATE2); CRATE2.name = 'Crate2'
CRATE2.matrix_world = CRATE.matrix_world @ Matrix.Translation((0, 0, 0.455)) @ Matrix.Rotation(R_(2), 4, 'Z')
# the lid is closed (fuse end lies on top, the logo on the long side faces the man's mark)
LID.matrix_world = CRATE2.matrix_world @ Matrix.Translation((0, 0, 0.46))
cr_top = (CRATE2.matrix_world @ Vector((0, 0, 0.49)))
sc["CRATE_TOP"] = tuple(cr_top)
# logo decal on the long side facing -PERP... choose the side facing the man's approach (toward MAN2)
side_n = PERP.copy()
lx = CRATE.matrix_world.to_3x3() @ Vector((1, 0, 0))
sgn = 1 if lx.dot(side_n) > 0 else -1
bpy.ops.mesh.primitive_plane_add(size=1)
LOGO = bpy.context.active_object; LOGO.name = "Logo_Crate"
LOGO.scale = (0.86, 0.86 * 414 / 967, 1); bpy.ops.object.transform_apply(scale=True)
LOGO.data.materials.append(img_mat("M_LogoCrate", LOGO_W, rough=0.7, alpha=True))
LOGO.matrix_world = CRATE.matrix_world @ Matrix.Translation((sgn * 0.268, 0, 0.23)) @ Matrix.Rotation(sgn * R_(90), 4, 'Y') @ Matrix.Rotation(R_(90) * sgn, 4, 'Z')
LOGO.parent = CRATE; LOGO.matrix_parent_inverse = CRATE.matrix_world.inverted(); to_col(LOGO, C_PROP)
sc["LOGO_PT"] = tuple(LOGO.matrix_world.translation); sc["LOGO_N"] = tuple(lx * sgn)
# spare sticks on the lid
for i in range(2):
    s_ = imp(os.path.join(AS, "dl/dyn5.glb"), "SpareDyn%d" % i, target_dim=0.24, axis=2)
    for m in s_.data.materials: tint(m, (1.25, 0.85, 0.85))
    s_.matrix_world = Matrix.Translation(cr_top + Vector((0, 0, -0.03 + 0.0))) @ Matrix.Rotation(R_(90), 4, 'X') @ Matrix.Translation((0.12 * (i - 0.5), 0, -0.10 - 0.06 * i)) if False else \
        LID.matrix_world @ Matrix.Translation((0.12 * (i - 0.5) - 0.05, 0.22 + 0.1 * i, 0.04)) @ Matrix.Rotation(R_(90), 4, 'X')
    to_col(s_, C_PROP)
# ---- the fuse: from the bundle down the bark, across the grass to the crate lid (evenly spaced points)
def fuse_points():
    top = Vector(sc["DYN_PT"]) + Vector((0, 0, -0.10)) - X_ * 0.02
    pts = [top, top + X_ * 0.03 + Vector((0, 0, -0.08)), top + X_ * 0.05 + PERP * 0.02 + Vector((0, 0, -0.18)), top + X_ * 0.07 + PERP * 0.03 + Vector((0, 0, -0.27))]
    dense = []
    for a_, b_ in zip(pts, pts[1:]):
        n = max(1, int((b_ - a_).length / 0.01))
        for k in range(n): dense.append(a_.lerp(b_, k / n))
    dense.append(pts[-1]); return dense
FP = fuse_points()
cd = bpy.data.curves.new("Fuse", 'CURVE'); cd.dimensions = '3D'; cd.bevel_depth = 0.0035; cd.bevel_resolution = 2
spl = cd.splines.new('POLY'); spl.points.add(len(FP) - 1)
for i, q in enumerate(FP): spl.points[i].co = (q.x, q.y, q.z, 1)
FUSE = bpy.data.objects.new("Fuse", cd); C_PROP.objects.link(FUSE); cd.materials.append(mat("M_Fuse", (0.10, 0.07, 0.05), rough=0.8))
cd.bevel_factor_mapping_start = 'SPLINE'; cd.bevel_factor_mapping_end = 'SPLINE'
import json
json.dump([tuple(q) for q in FP], open(os.path.join(PKG, "scripts", "fuse_pts.json"), "w"))
# ---- the match: a tiny stick, red head, flame (keyed in stage B)
bpy.ops.mesh.primitive_cylinder_add(radius=0.0016, depth=0.05, vertices=8)
MATCH = bpy.context.active_object; MATCH.name = "Match"; MATCH.data.materials.append(mat("M_MatchStick", (0.92, 0.80, 0.55), rough=0.7))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0032, location=(0, 0, 0.026))
mh = bpy.context.active_object; mh.data.materials.append(mat("M_MatchHead", (0.75, 0.04, 0.02), rough=0.5)); mh.parent = MATCH; mh.name = "MatchHead"
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.006, location=(0, 0, 0.036))
FL = bpy.context.active_object; FL.name = "MatchFlame"; FL.scale = (1, 1, 2.0); FL.data.materials.append(emis("M_Flame", (1.0, 0.55, 0.12), 20.0)); FL.parent = MATCH
FL.visible_shadow = False
for o in (MATCH, mh, FL): to_col(o, C_PROP)
MATCH.location = (0, 0, -20)
MBOX = box("Matchbox", (0.05, 0.035, 0.016), (0, 0, 0), mat("M_Matchbox", (0.95, 0.75, 0.05), rough=0.5), bevel=0.002)
MBOX.matrix_world = LID.matrix_world @ Matrix.Translation((0.05, -0.30, 0.035)); to_col(MBOX, C_PROP)
sc["MBOX"] = tuple(MBOX.matrix_world.translation)
# ---- spark on the fuse + sparks (emissive)
bpy.ops.mesh.primitive_ico_sphere_add(radius=0.012, subdivisions=2)
SPARK = bpy.context.active_object; SPARK.name = "FuseSpark"; SPARK.data.materials.append(emis("M_Spark", (1.0, 0.75, 0.25), 60.0)); to_col(SPARK, C_FX)
SPARK.visible_shadow = False; SPARK.location = (0, 0, -20)
M_SPK = emis("M_SparkBit", (1.0, 0.65, 0.15), 40.0)
for i in range(24):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0012, depth=0.03, vertices=6)
    o = bpy.context.active_object; o.name = "SparkBit%02d" % i; o.data.materials.append(M_SPK); o.visible_shadow = False; to_col(o, C_FX); o.location = (0, 0, -20)
# ---- explosion: fireball shells, smoke puffs, splinters, stump spikes (keyed in stage B)
def blob(name, r, matl, sub=5, noise=0.35, scale=0.5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r)
    o = bpy.context.active_object; o.name = name; o.data.materials.append(matl)
    t = bpy.data.textures.new(name + "_t", 'CLOUDS'); t.noise_scale = scale
    d_ = o.modifiers.new("d", 'DISPLACE'); d_.texture = t; d_.strength = r * noise; d_.texture_coords = 'LOCAL'
    t2 = bpy.data.textures.new(name + "_t2", 'CLOUDS'); t2.noise_scale = scale * 0.25; t2.noise_depth = 2
    d2 = o.modifiers.new("d2", 'DISPLACE'); d2.texture = t2; d2.strength = r * noise * 0.35; d2.texture_coords = 'LOCAL'
    bpy.ops.object.shade_smooth(); o.visible_shadow = False; to_col(o, C_FX); o.location = (0, 0, -30); return o
def fire_mat(name, cols, s0, s1, scale=2.5):
    m, nt = node_mat(name)
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 8.0; nz.inputs["Roughness"].default_value = 0.65; nz.inputs["Distortion"].default_value = 0.6
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); el = cr.color_ramp.elements
    el[0].position = 0.30; el[0].color = (*cols[0], 1); el[1].position = 0.70; el[1].color = (*cols[2], 1)
    e = el.new(0.5); e.color = (*cols[1], 1)
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.3; mr.inputs["From Max"].default_value = 0.75
    mr.inputs["To Min"].default_value = s0; mr.inputs["To Max"].default_value = s1; nt.links.new(nz.outputs["Fac"], mr.inputs["Value"])
    em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(cr.outputs["Color"], em.inputs["Color"]); nt.links.new(mr.outputs["Result"], em.inputs["Strength"])
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"]); return m
def smoke_mat(name, c_dark, c_lit, glow, scale=3.0):
    m, nt = node_mat(name); p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c_dark, 1); cr.color_ramp.elements[1].color = (*c_lit, 1)
    cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[1].position = 0.7
    nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 1.0; p.inputs["Emission Color"].default_value = (1.0, 0.35, 0.06, 1)
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.0; mr.inputs["To Max"].default_value = glow
    nt.links.new(nz.outputs["Fac"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], p.inputs["Emission Strength"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m
M_FIRE_CORE = fire_mat("M_FireCore", ((1.0, 0.25, 0.0), (1.0, 0.55, 0.05), (1.0, 0.85, 0.35)), 3.0, 12.0)
M_FIRE = fire_mat("M_Fire", ((0.45, 0.03, 0.0), (1.0, 0.18, 0.0), (1.0, 0.50, 0.03)), 0.6, 7.0, scale=2.0)
M_SMOKE = smoke_mat("M_Smoke", (0.05, 0.03, 0.025), (0.30, 0.16, 0.08), 0.9)
M_SMOKE_W = smoke_mat("M_SmokeWhite", (0.45, 0.42, 0.40), (0.85, 0.83, 0.80), 0.0); M_SMOKE_W.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.6
for i in range(5): blob("FireCore%d" % i, 0.45, M_FIRE_CORE, noise=0.4, scale=0.4)
for i in range(9): blob("Fire%d" % i, 0.55, M_FIRE, noise=0.45, scale=0.45)
for i in range(16): blob("Smoke%02d" % i, 0.8, M_SMOKE, noise=0.4, scale=0.6)
for i in range(6): blob("SmokeW%d" % i, 1.6, M_SMOKE_W, noise=0.35, scale=0.9)
M_WOODIN = mat("M_WoodSplinter", (0.92, 0.68, 0.38), rough=0.55)
random.seed(77)
for i in range(70):           # splinters: tapered irregular prisms, bark on one face
    bm = bmesh.new(); Ls = random.uniform(0.12, 0.55); w_ = random.uniform(0.02, 0.07); h_ = random.uniform(0.015, 0.04)
    vv = [bm.verts.new((x_ * w_ * random.uniform(0.6, 1.0), y_ * h_ * random.uniform(0.6, 1.0), z_ * Ls)) for z_ in (-0.5, 0.5) for x_, y_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    tip = bm.verts.new((random.uniform(-0.3, 0.3) * w_, 0, 0.5 * Ls + random.uniform(0.04, 0.12)))
    bm.faces.new((vv[0], vv[3], vv[2], vv[1])); [bm.faces.new((vv[k], vv[(k + 1) % 4], vv[4 + (k + 1) % 4], vv[4 + k])) for k in range(4)]
    [bm.faces.new((vv[4 + k], vv[4 + (k + 1) % 4], tip)) for k in range(4)]
    me = bpy.data.meshes.new("Splinter"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("Splinter%02d" % i, me); C_FX.objects.link(o)
    me.materials.append(M_WOODIN); me.materials.append(BARK_MAT); me.polygons[1].material_index = 1
    o.location = (0, 0, -30)
# jagged stump top + jagged crown bottom (shown from the blast on)
M_SPIKE = M_WOODIN
def spikes(name, z, up, n=28):
    bm = bmesh.new()
    for i in range(n):
        a_ = 2 * math.pi * i / n + random.uniform(-0.08, 0.08); rr_ = r16 * random.uniform(0.55, 0.98)
        base = Vector((rr_ * math.cos(a_), rr_ * math.sin(a_), z)); hgt = random.uniform(0.08, 0.32) * up
        w_ = random.uniform(0.05, 0.11)
        t_ = Vector((math.cos(a_), math.sin(a_), 0)); s_ = Vector((-t_.y, t_.x, 0))
        v0 = bm.verts.new(base - s_ * w_ - t_ * 0.04); v1 = bm.verts.new(base + s_ * w_ - t_ * 0.04); v2 = bm.verts.new(base + t_ * 0.04)
        tip = bm.verts.new(base + Vector((0, 0, hgt)) + t_ * random.uniform(-0.03, 0.05))
        bm.faces.new((v0, v1, tip)); bm.faces.new((v1, v2, tip)); bm.faces.new((v2, v0, tip))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C_TREE.objects.link(o); me.materials.append(M_SPIKE); return o
SPK_S = spikes("StumpSpikes", Z1 - 0.01, 1); SPK_T = spikes("CrownSpikes", Z2 + 0.01, -1)
SPK_T.parent = TOP; SPK_T.matrix_parent_inverse = TOP.matrix_world.inverted()
for o in (SPK_S, SPK_T): o.hide_render = True; o.hide_viewport = True
# leaves for autumn (falling cards) + snowflakes
M_LEAFC = mat("M_FallLeaf", (0.95, 0.42, 0.05), rough=0.6); M_LEAFC.use_backface_culling = False
for i in range(90):
    bpy.ops.mesh.primitive_plane_add(size=0.06)
    o = bpy.context.active_object; o.name = "FallLeaf%02d" % i; o.scale = (1, 0.6, 1); o.data.materials.append(M_LEAFC); to_col(o, C_FX); o.location = (0, 0, -40)
M_SNOW = emis("M_Snow", (1, 1, 1), 1.5)
for i in range(140):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.018, subdivisions=1)
    o = bpy.context.active_object; o.name = "Flake%03d" % i; o.data.materials.append(M_SNOW); o.visible_shadow = False; to_col(o, C_FX); o.location = (0, 0, -40)
# leaf colour: AUTUMN mix (green -> orange) + BARE (alpha off)
LM = LEAF.data.materials[0]; LM.name = "M_Leaves"; nt = LM.node_tree; p = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
if p.inputs["Base Color"].is_linked:
    src_s = p.inputs["Base Color"].links[0].from_socket
    hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.4; hs.inputs["Value"].default_value = 1.15
    am = nt.nodes.new("ShaderNodeMix"); am.data_type = 'RGBA'; am.blend_type = 'MIX'; am.inputs["B"].default_value = (0.95, 0.38, 0.03, 1)
    av = value_node(nt, "AUTUMN"); nt.links.new(av.outputs[0], am.inputs["Factor"])
    nt.links.new(src_s, hs.inputs["Color"]); nt.links.new(hs.outputs["Color"], am.inputs["A"]); nt.links.new(am.outputs["Result"], p.inputs["Base Color"])
# the far scenery: a farmhouse (CC-BY), a split-rail fence (CC-BY), more oaks
def imp_raw(path):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path)
    return [o for o in bpy.data.objects if o not in before]
fh = imp_raw(os.path.join(AS, "dl/farm0.glb"))
FH = bpy.data.objects.new("Farmhouse", None); C_FIELD.objects.link(FH)
for o in fh:
    if o.parent is None: o.parent = FH
    to_col(o, C_FIELD)
FH.scale = (1.0, 1.0, 1.0); FH.location = (34.0, 30.0, 0.0); FH.rotation_euler = (0, 0, R_(-130))
fe = imp_raw(os.path.join(AS, "dl/fence2.glb"))
FEN = [o for o in fe if o.type == 'MESH'][0]
for o in fe:
    if o is not FEN: bpy.data.objects.remove(o, do_unlink=True)
FEN.name = "FenceSrc"; to_col(FEN, C_FIELD)
mw = FEN.matrix_world.copy(); FEN.parent = None; FEN.matrix_world = mw
seglen = 3.89
for i in range(-9, 10):                       # one line behind the tree (seen from the man), one behind the man
    for (x0, y0, ang) in ((i * seglen, 22.0, 0.0), (-26.0 + i * seglen * 0.0, -6.0 + i * seglen, 90.0)):
        o = FEN.copy(); C_FIELD.objects.link(o); o.matrix_world = Matrix.Translation((x0, y0, 0)) @ Matrix.Rotation(R_(ang), 4, 'Z') @ Matrix.Rotation(R_(90), 4, 'Z') @ mw
FEN.hide_render = True; FEN.hide_viewport = True
# background oaks (linked copies of the crown + full trunk) for depth
bg_tree = []
for (x0, y0, s_, rz) in ((-46, 38, 0.9, 40), (52, -20, 1.0, 120), (-60, -40, 0.85, 200), (18, 60, 0.8, 300), (-30, 70, 1.1, 10), (70, 30, 0.9, 80)):
    for src in (TOP, STUMP, BAND, LEAF, _lc[0]):
        o = src.copy(); C_FIELD.objects.link(o); o.parent = None
        o.matrix_world = Matrix.Translation((x0, y0, 0)) @ Matrix.Rotation(R_(rz), 4, 'Z') @ Matrix.Scale(s_, 4) @ src.matrix_world
        o.name = "BgOak_" + src.name
# ================================================================== the newspaper room (far away, x = 300)
C = C_NEWS
M_WALL = mat("M_NewsWall", (0.02, 0.32, 0.36), rough=0.8)
M_DESK = woodmat = mat("M_Desk", (0.40, 0.17, 0.05), rough=0.4, coat=0.3)
def at(v): return NEWS + Vector(v)
DESK = to_col(box("NEWS_Desk", (1.8, 0.9, 0.05), at((0, 0, 0.75)), M_DESK, bevel=0.01), C)
for sx in (-0.82, 0.82):
    for sy in (-0.38, 0.38): to_col(box("NEWS_DeskLeg", (0.06, 0.06, 0.75), at((sx, sy, 0.375)), M_DESK, bevel=0.005), C)
WALL = to_col(box("NEWS_Wall", (6.0, 0.1, 3.2), at((0, 0.8, 1.6)), M_WALL, bevel=0), C)
FLOOR = to_col(box("NEWS_Floor", (6.0, 6.0, 0.05), at((0, -2.0, -0.025)), mat("M_NewsFloor", (0.45, 0.20, 0.07), rough=0.45), bevel=0), C)
CORK = to_col(box("NEWS_Cork", (1.7, 0.03, 1.1), at((0, 0.74, 1.62)), mat("M_Cork", (0.70, 0.45, 0.22), rough=0.9), bevel=0.004), C)
FRAME = to_col(box("NEWS_CorkFrame", (1.78, 0.025, 1.18), at((0, 0.752, 1.62)), M_DESK, bevel=0.004), C)
def page(name, tex, size, Mw, curl=0.0):
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.active_object; o.name = name
    o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(scale=True)
    if curl:
        sub = o.modifiers.new("s", 'SUBSURF'); sub.levels = 3; sub.render_levels = 3; sub.subdivision_type = 'SIMPLE'
        bend = o.modifiers.new("bend", 'SIMPLE_DEFORM'); bend.deform_method = 'BEND'; bend.angle = curl; bend.deform_axis = 'Y'
    o.data.materials.append(img_mat("M_" + name, tex, rough=0.75))
    o.matrix_world = Mw; to_col(o, C); return o
TEX = os.path.join(PKG, "assets/tex")
NP = page("NEWS_Paper1905", os.path.join(TEX, "news_1905.png"), (0.42, 0.60), Matrix.Translation(at((0.0, -0.05, 0.777))) @ Matrix.Rotation(R_(4), 4, 'Z'), curl=R_(6))
sc["NEWS_PAPER"] = tuple(at((0.0, -0.05, 0.777)))
clips = [("clip_1930.png", (-0.55, 1.90), 6), ("clip_1960.png", (0.52, 1.88), -5), ("clip_modern.png", (0.58, 1.33), 4), ("clip_misc.png", (-0.58, 1.32), -3)]
CLIPS = []
for i, (tx, (cx, cz), rot) in enumerate(clips):
    Mw = Matrix.Translation(at((cx, 0.72, cz))) @ Matrix.Rotation(R_(90), 4, 'X') @ Matrix.Rotation(R_(rot), 4, 'Z')
    CLIPS.append(page("NEWS_Clip%d" % i, os.path.join(TEX, tx), (0.30, 0.40), Mw))
# the red string "?" pinned on the board (curve through pins)
qpts = [(-0.16, 2.02), (-0.10, 2.12), (0.02, 2.16), (0.14, 2.11), (0.18, 2.00), (0.12, 1.89), (0.02, 1.82), (0.0, 1.70), (0.0, 1.62)]
cd = bpy.data.curves.new("QString", 'CURVE'); cd.dimensions = '3D'; cd.bevel_depth = 0.004; cd.bevel_resolution = 2
spl = cd.splines.new('BEZIER'); spl.bezier_points.add(len(qpts) - 1)
for i, (x_, z_) in enumerate(qpts):
    bp = spl.bezier_points[i]; bp.co = at((x_, 0.715, z_ - 0.30)); bp.handle_left_type = bp.handle_right_type = 'AUTO'
QS = bpy.data.objects.new("NEWS_QString", cd); C.objects.link(QS); cd.materials.append(mat("M_RedString", (0.85, 0.02, 0.02), rough=0.5))
M_PIN = mat("M_Pin", (0.95, 0.05, 0.05), rough=0.3, coat=0.5)
for (x_, z_) in qpts[::2] + [(0.0, 1.47)]:
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.011, location=at((x_, 0.71, z_ - 0.30))); o = bpy.context.active_object; o.data.materials.append(M_PIN); to_col(o, C); o.name = "NEWS_Pin"
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.02, location=at((0.0, 0.71, 1.17))); o = bpy.context.active_object; o.data.materials.append(mat("M_RedDot", (0.85, 0.02, 0.02), rough=0.4)); to_col(o, C); o.name = "NEWS_QDot"
# connecting strings from the "?" to the clippings
for (cx, cz) in [c[1] for c in clips]:
    cd2 = bpy.data.curves.new("Str", 'CURVE'); cd2.dimensions = '3D'; cd2.bevel_depth = 0.0022
    s2 = cd2.splines.new('POLY'); s2.points.add(1); s2.points[0].co = (*at((0.0, 0.713, 1.75)), 1); s2.points[1].co = (*at((cx * 0.8, 0.713, cz + 0.12)), 1)
    o = bpy.data.objects.new("NEWS_Str", cd2); C.objects.link(o); cd2.materials.append(bpy.data.materials["M_RedString"])
# oil lamp: brass base + glowing chimney (emission) + a warm point light
LB = to_col(cyl("NEWS_LampBase", 0.07, 0.10, at((0.62, 0.15, 0.825)), mat("M_Brass", (0.95, 0.62, 0.12), rough=0.25, metal=1.0), verts=32, bevel=0.01), C)
LC = to_col(cyl("NEWS_LampGlass", 0.045, 0.20, at((0.62, 0.15, 0.975)), emis("M_LampGlow", (1.0, 0.72, 0.35), 6.0), verts=32), C)
pl = bpy.data.lights.new("NEWS_LampL", 'POINT'); pl.energy = 40; pl.color = (1.0, 0.70, 0.40); pl.shadow_soft_size = 0.05
o = bpy.data.objects.new("NEWS_LampL", pl); C.objects.link(o); o.location = at((0.62, 0.15, 1.0))
def area(name, loc, power, size, col_, target, c=C):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.size = size; ld.color = col_
    o = bpy.data.objects.new(name, ld); c.objects.link(o); o.location = loc
    d = Vector(target) - o.location; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); return o
area("NEWS_Window", at((-2.4, -0.8, 2.2)), 650, 1.6, (1.0, 0.92, 0.80), at((0, 0.2, 1.0)))
area("NEWS_Fill", at((1.5, -2.5, 2.0)), 220, 2.0, (0.75, 0.85, 1.0), at((0, 0.5, 1.2)))
# ================================================================== render settings (fast + rich)
try:
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
except Exception:
    try: sc.view_settings.look = 'Punchy'
    except Exception: pass
sc.render.engine = 'CYCLES'; cy = sc.cycles
cy.samples = 24; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05; cy.adaptive_min_samples = 8; cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 4; cy.transparent_max_bounces = 12
cy.volume_bounces = 0; cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = True; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.3
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 1; cy.texture_limit_render = '2048'
# saturation push on plain M_ materials
import colorsys
for m_ in bpy.data.materials:
    if not m_.use_nodes or not m_.name.startswith("M_") or m_.name in ("M_Steel",): continue
    for n_ in m_.node_tree.nodes:
        if n_.type == 'BSDF_PRINCIPLED' and not n_.inputs["Base Color"].is_linked:
            r_, g_, b_, a_ = n_.inputs["Base Color"].default_value
            h_, l_, s__ = colorsys.rgb_to_hls(r_, g_, b_)
            if s__ > 0.05: n_.inputs["Base Color"].default_value = (*colorsys.hls_to_rgb(h_, l_, min(1.0, s__ * 1.2)), a_)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("BUILD_OK", OUT)
print("BONES", {n: tuple(round(x, 3) for x in MR.data.bones[n].head_local) for n in ("root", "head", "eye.L", "foot.L", "wrist.L", "upperarm01.L")})
