"""PoolDrainTrap v005 stage A (from scratch): sets, five characters (one model each), props, effects rigs, look.
blender -b --factory-startup --python 01_build.py -- <glb_dir> <hdri.hdr> <out.blend>

Layout (metres, Z up; every rig stays at the world origin and moves by its root bone):
  LAZY RIVER  a tiled channel along X (x -22..14, y -1.8..1.8). Deck top z=0, water surface z=-0.15, floor z=-1.45.
              The drain: a round opening (r 0.175) at the origin of the floor under a square hinged grate (hinge at x=+0.30).
              South deck (y<-1.8): loungers, umbrellas, the lifeguard chair, the towel kiosk (LOGO sign, x=-9).
              North island (y>1.8): palms in planters. Pool house (x -5..3, y -6.5..-10) with the big clock facing the pool.
  DRIVEWAY    x 4.5..13, y -5..-22: the ambulance (rear doors toward the pool) at (8.5, -12).
  HOSPITAL    the island at x=100: a white facade (y=6) with glass sliding doors, a canopy and planters."""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "lib_build.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
GLB, HDRI, OUT = a[0], a[1], a[2]
PKG = os.path.dirname(HERE)
TEX = os.path.join(PKG, "assets/tex")
random.seed(10)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 60; sc.render.fps_base = 1.0
sc.frame_start, sc.frame_end = 1, 2600
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
LOGO_W = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_white.png"
WZ, FZ = -0.15, -1.45          # water surface, pool floor
HX = 100.0                      # hospital island

def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_CHAR, C_POOL, C_FX, C_DRIVE, C_HOSP, C_PROP = col("CHAR"), col("POOL"), col("FX"), col("DRIVEWAY"), col("HOSPITAL"), col("PROPS")
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)
    return o

# ================================================================== a shared animated clock for caustics/waves (keyed, retimes with the beats)
CLK = bpy.data.node_groups.new("FX_Clock", "ShaderNodeTree")
CLK.interface.new_socket("T", in_out='OUTPUT', socket_type='NodeSocketFloat')
vn = CLK.nodes.new("ShaderNodeValue"); vn.name = "ClockValue"; go = CLK.nodes.new("NodeGroupOutput")
CLK.links.new(vn.outputs[0], go.inputs[0])
vn.outputs[0].default_value = 0.0; vn.outputs[0].keyframe_insert("default_value", frame=1)
vn.outputs[0].default_value = 2599 / 60.0 * 0.5; vn.outputs[0].keyframe_insert("default_value", frame=2600)
for fc in CLK.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if hasattr(CLK.animation_data.action, "layers") else CLK.animation_data.action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    fc.extrapolation = 'LINEAR'

def caustic(m, scale=1.3, amt=0.9, col=(0.75, 0.95, 1.0)):
    """animated caustic lines added as emission (cheap, no real caustics). Object coordinates."""
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); g = nt.nodes.new("ShaderNodeGroup"); g.node_tree = CLK
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.voronoi_dimensions = '4D'; vo.feature = 'DISTANCE_TO_EDGE'
    vo.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"]); nt.links.new(g.outputs[0], vo.inputs["W"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 0.035
    mr.inputs["To Min"].default_value = amt; mr.inputs["To Max"].default_value = 0.0
    nt.links.new(vo.outputs["Distance"], mr.inputs["Value"])
    p.inputs["Emission Color"].default_value = (*col, 1); nt.links.new(mr.outputs["Result"], p.inputs["Emission Strength"])

def tiles(name, c1, c2, mortar, scale=6.0, axes="xy", caust=True):
    m = mat(name, c1, rough=0.25, coat=0.3)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    if axes == "xz": mp.inputs["Rotation"].default_value = (math.radians(90), 0, 0)
    if axes == "yz": mp.inputs["Rotation"].default_value = (math.radians(90), 0, math.radians(90))
    br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = scale
    br.inputs["Color1"].default_value = (*c1, 1); br.inputs["Color2"].default_value = (*c2, 1)
    br.inputs["Mortar"].default_value = (*mortar, 1); br.inputs["Mortar Size"].default_value = 0.012
    br.offset = 0.0; br.inputs["Brick Width"].default_value = 0.5; br.inputs["Row Height"].default_value = 0.5
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.3; bp.inputs["Distance"].default_value = 0.002
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    if caust: caustic(m)
    return m

M_TILE_F = tiles("M_TileFloor", (0.10, 0.62, 0.92), (0.16, 0.70, 0.95), (0.85, 0.95, 1.0), scale=9.0)
M_TILE_W = tiles("M_TileWall", (0.08, 0.55, 0.88), (0.14, 0.64, 0.93), (0.85, 0.95, 1.0), scale=9.0, axes="xz")
M_TILE_E = tiles("M_TileWallE", (0.08, 0.55, 0.88), (0.14, 0.64, 0.93), (0.85, 0.95, 1.0), scale=9.0, axes="yz")
M_BAND = tiles("M_TileBand", (0.02, 0.20, 0.55), (0.03, 0.25, 0.60), (0.9, 0.95, 1.0), scale=18.0, axes="xz", caust=False)
M_DECK = tiles("M_Deck", (0.86, 0.70, 0.50), (0.80, 0.64, 0.45), (0.70, 0.60, 0.48), scale=1.6, caust=False)
M_DECK.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.6
M_COPE = mat("M_Coping", (0.92, 0.90, 0.85), rough=0.45)
M_GRATE = mat("M_Grate", (0.92, 0.94, 0.96), rough=0.35)
M_PIPE = mat("M_Pipe", (0.30, 0.40, 0.48), rough=0.45)
M_DARK = mat("M_PipeDeep", (0.08, 0.14, 0.20), rough=0.8)
M_STUCCO = mat("M_Stucco", (0.10, 0.52, 0.60), rough=0.8)
M_WHITE = mat("M_White", (0.94, 0.95, 0.96), rough=0.45)
M_TERRA = mat("M_Terracotta", (0.80, 0.30, 0.12), rough=0.6)
M_WOOD = mat("M_Wood", (0.55, 0.28, 0.10), rough=0.55)
M_GRASS = mat("M_Grass", (0.10, 0.55, 0.10), rough=0.8)
M_ASPH = mat("M_Asphalt", (0.16, 0.17, 0.19), rough=0.85)
M_GLASS = mat("M_GlassDoor", (0.55, 0.80, 0.90), rough=0.05)
M_GLASS.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.85
M_STEEL = mat("M_Steel", (0.75, 0.77, 0.80), rough=0.25, metal=1.0)
M_SIGN = mat("M_SignBoard", (0.02, 0.18, 0.40), rough=0.5)

# ================================================================== world, sun, look
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
nt = w.node_tree; bg = nt.nodes["Background"]
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(HDRI)
tcw = nt.nodes.new("ShaderNodeTexCoord"); mpw = nt.nodes.new("ShaderNodeMapping"); mpw.name = "SkyRot"
nt.links.new(tcw.outputs["Generated"], mpw.inputs["Vector"]); nt.links.new(mpw.outputs["Vector"], env.inputs["Vector"])
hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.35
nt.links.new(env.outputs["Color"], hs.inputs["Color"]); nt.links.new(hs.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 1.0; bg.name = "SkyBG"
bpy.ops.object.light_add(type='SUN', location=(0, 0, 20))
SUN = bpy.context.active_object; SUN.name = "Sun"; SUN.data.energy = 4.2; SUN.data.angle = math.radians(1.5)
SUN.rotation_euler = (math.radians(42), 0, math.radians(-35)); SUN.data.color = (1.0, 0.95, 0.86)
bpy.ops.object.light_add(type='SUN', location=(0, 0, 20))
RIM = bpy.context.active_object; RIM.name = "RimSun"; RIM.data.energy = 2.2; RIM.data.angle = math.radians(3)
RIM.rotation_euler = (math.radians(70), 0, math.radians(145)); RIM.data.color = (0.75, 0.88, 1.0)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
cy = sc.cycles; sc.render.engine = 'CYCLES'; cy.device = 'CPU'
cy.samples = 24; cy.adaptive_threshold = 0.05; cy.adaptive_min_samples = 8; cy.use_adaptive_sampling = True
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 6; cy.transparent_max_bounces = 12
cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = False   # Persistent Data ignored animated visibility (a hidden logo still rendered), so it stays off
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2

# ================================================================== the lazy river
X0, X1, HW = -22.0, 14.0, 1.8
def plane_obj(name, verts, faces, material):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); C_POOL.objects.link(o); o.data.materials.append(material); return o
# floor with the drain opening (r 0.175) and the grate recess
bpy.ops.mesh.primitive_grid_add(x_subdivisions=360, y_subdivisions=36, size=1, location=((X0 + X1) / 2, 0, FZ))
FLOOR = bpy.context.active_object; FLOOR.name = "PoolFloor"; FLOOR.scale = (X1 - X0, 2 * HW, 1)
bpy.ops.object.transform_apply(scale=True)
bm = bmesh.new(); bm.from_mesh(FLOOR.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if min((v.co + FLOOR.location).to_2d().length for v in f.verts) < 0.18], context='FACES')   # no tile pokes into the opening
bm.to_mesh(FLOOR.data); bm.free()
FLOOR.data.materials.append(M_TILE_F); to_col(FLOOR, C_POOL)
# round the hole: a collar ring between r 0.175 and r 0.23
bpy.ops.mesh.primitive_circle_add(vertices=48, radius=0.175, fill_type='NOTHING', location=(0, 0, FZ))
ring_in = bpy.context.active_object
bm = bmesh.new(); bm.from_mesh(ring_in.data)
inner = list(bm.verts)
outer = [bm.verts.new((v.co.x / 0.175 * 0.34, v.co.y / 0.175 * 0.34, 0.0)) for v in inner]
for i in range(48):
    bm.faces.new((inner[i], inner[(i + 1) % 48], outer[(i + 1) % 48], outer[i]))
bm.to_mesh(ring_in.data); bm.free(); ring_in.name = "DrainCollar"; ring_in.location.z = FZ + 0.001
ring_in.data.materials.append(M_PIPE); to_col(ring_in, C_POOL)
# the drain pipe (open cylinder, inside faces) + a cross bar 0.25 m down where the goggles lodge + a dark bottom
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.175, depth=1.0, location=(0, 0, FZ - 0.505), end_fill_type='NOTHING')
PIPE = bpy.context.active_object; PIPE.name = "DrainPipe"; PIPE.data.materials.append(M_PIPE)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.flip_normals(); bpy.ops.object.mode_set(mode='OBJECT')
so = PIPE.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.02; so.offset = 1.0
to_col(PIPE, C_POOL)
bar = cyl("DrainBar", 0.012, 0.33, (0, 0, FZ - 0.26), M_GRATE, rot=(0, math.radians(90), 0), verts=16); to_col(bar, C_POOL)
bar2 = cyl("DrainBar2", 0.012, 0.33, (0, 0, FZ - 0.26), M_GRATE, rot=(math.radians(90), 0, 0), verts=16); to_col(bar2, C_POOL)
bpy.ops.mesh.primitive_circle_add(vertices=48, radius=0.18, fill_type='NGON', location=(0, 0, FZ - 0.95))
db = bpy.context.active_object; db.name = "DrainBottom"; db.data.materials.append(M_DARK); to_col(db, C_POOL)
# the grate: a 0.6 m square frame with 6 slats (5 cm slots), origin on the hinge line (x=+0.30) so it swings open about Y
gp = []
G = 0.60; GT = 0.025
gp.append(box("g_fN", (G, 0.04, GT), (0, G / 2 - 0.02, 0), M_GRATE, bevel=0.004))
gp.append(box("g_fS", (G, 0.04, GT), (0, -G / 2 + 0.02, 0), M_GRATE, bevel=0.004))
gp.append(box("g_fE", (0.04, G - 0.081, GT), (G / 2 - 0.02, 0, 0), M_GRATE, bevel=0.004))
gp.append(box("g_fW", (0.04, G - 0.081, GT), (-G / 2 + 0.02, 0, 0), M_GRATE, bevel=0.004))
for i in range(7):
    xx = -0.24 + i * 0.08
    gp.append(box("g_s%d" % i, (0.026, G - 0.06, GT * 0.9), (xx, 0, 0), M_GRATE, bevel=0.004))
gp.append(box("g_c", (G - 0.06, 0.02, GT * 0.8), (0, 0, -0.002), M_GRATE, bevel=0.003))
bpy.ops.object.select_all(action='DESELECT')
for o in gp: o.select_set(True)
bpy.context.view_layer.objects.active = gp[0]; bpy.ops.object.join(); GRATE = bpy.context.active_object; GRATE.name = "Grate"
for m_ in list(GRATE.modifiers):
    if m_.type == 'BEVEL': pass
GRATE.data.transform(Matrix.Translation((-G / 2, 0, GT / 2)))     # origin at the east edge, bottom
GRATE.location = (G / 2, 0, FZ + 0.001); to_col(GRATE, C_POOL)
sc["GRATE_HINGE"] = (G / 2, 0, FZ)
# channel walls (tiled), a dark-blue waterline band, the coping (bullnose) and end walls
for sgn in (1, -1):
    wl = box("Wall%s" % ("N" if sgn > 0 else "S"), (X1 - X0, 0.2, -FZ + 0.0), ((X0 + X1) / 2, sgn * (HW + 0.1), FZ / 2), M_TILE_W, bevel=0)
    to_col(wl, C_POOL)
    bd = box("Band%s" % ("N" if sgn > 0 else "S"), (X1 - X0, 0.01, 0.16), ((X0 + X1) / 2, sgn * (HW - 0.002), -0.08), M_BAND, bevel=0)
    to_col(bd, C_POOL)
    cp = cyl("Coping%s" % ("N" if sgn > 0 else "S"), 0.06, X1 - X0, ((X0 + X1) / 2, sgn * (HW + 0.02), -0.02), M_COPE, rot=(0, math.radians(90), 0), verts=24)
    to_col(cp, C_POOL)
for xe in (X0, X1):
    ew = box("WallEnd%d" % int(xe), (0.2, 2 * HW + 0.4, -FZ), (xe + (-0.1 if xe < 0 else 0.1), 0, FZ / 2), M_TILE_E, bevel=0); to_col(ew, C_POOL)
# decks: south deck, north island deck, end decks (top at z=0)
for nm, sx, sy, cx, cy_ in (("DeckS", 60, 30, -4, -HW - 15), ("DeckN", 60, 12, -4, HW + 6), ("DeckW", 10, 2 * HW, X0 - 5, 0), ("DeckE", 30, 2 * HW, X1 + 15, 0)):
    d = box(nm, (sx, sy, 0.3), (cx, cy_, -0.15), M_DECK, bevel=0); to_col(d, C_POOL)
# the water: a displaced sheet (waves from a drifting noise), refractive, casts no shadow
bpy.ops.mesh.primitive_grid_add(x_subdivisions=480, y_subdivisions=48, size=1, location=((X0 + X1) / 2, 0, WZ))
WATER = bpy.context.active_object; WATER.name = "WaterSurface"; WATER.scale = (X1 - X0 - 0.02, 2 * HW - 0.02, 1)
bpy.ops.object.transform_apply(scale=True)
for p_ in WATER.data.polygons: p_.use_smooth = True
bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0, 0, 0)); WDRIFT = bpy.context.active_object; WDRIFT.name = "WaveDrift"
to_col(WDRIFT, C_FX)
wt = bpy.data.textures.new("Waves", 'CLOUDS'); wt.noise_scale = 0.55; wt.noise_depth = 2; wt.noise_basis = 'BLENDER_ORIGINAL'
dm = WATER.modifiers.new("waves", 'DISPLACE'); dm.texture = wt; dm.strength = 0.045; dm.mid_level = 0.5
dm.texture_coords = 'OBJECT'; dm.texture_coords_object = WDRIFT
WDRIFT.location = (0, 0, 0); WDRIFT.keyframe_insert("location", frame=1)
WDRIFT.location = (2600 / 60.0 * 0.35, 2600 / 60.0 * 0.12, 2600 / 60.0 * 0.20); WDRIFT.keyframe_insert("location", frame=2600)
for fc in (WDRIFT.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if hasattr(WDRIFT.animation_data.action, "layers") else WDRIFT.animation_data.action.fcurves):
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
M_WATER = mat("M_Water", (0.55, 0.92, 1.0), rough=0.02)
pw = M_WATER.node_tree.nodes["Principled BSDF"]; pw.inputs["Transmission Weight"].default_value = 1.0; pw.inputs["IOR"].default_value = 1.33
ntw = M_WATER.node_tree; outw = ntw.nodes["Material Output"]; geo = ntw.nodes.new("ShaderNodeNewGeometry")
trw = ntw.nodes.new("ShaderNodeBsdfTransparent"); trw.inputs["Color"].default_value = (0.80, 0.95, 1.0, 1)
mxw = ntw.nodes.new("ShaderNodeMixShader")
ntw.links.new(geo.outputs["Backfacing"], mxw.inputs["Fac"]); ntw.links.new(pw.outputs["BSDF"], mxw.inputs[1]); ntw.links.new(trw.outputs["BSDF"], mxw.inputs[2])
ntw.links.new(mxw.outputs["Shader"], outw.inputs["Surface"])
WATER.data.materials.append(M_WATER); WATER.visible_shadow = False; to_col(WATER, C_POOL)
# underwater light shafts: slanted additive cards with a soft gradient (fake volumetrics, no render cost)
M_SHAFT = bpy.data.materials.new("M_Shaft"); M_SHAFT.use_nodes = True; nts = M_SHAFT.node_tree
for n_ in list(nts.nodes):
    if n_.type != 'OUTPUT_MATERIAL': nts.nodes.remove(n_)
tcs = nts.nodes.new("ShaderNodeTexCoord"); grs = nts.nodes.new("ShaderNodeSeparateXYZ"); nts.links.new(tcs.outputs["UV"], grs.inputs[0])
mrs = nts.nodes.new("ShaderNodeMath"); mrs.operation = 'MULTIPLY'; nts.links.new(grs.outputs["Y"], mrs.inputs[0]); mrs.inputs[1].default_value = 0.10
sx_ = nts.nodes.new("ShaderNodeMath"); sx_.operation = 'SINE'; mxp = nts.nodes.new("ShaderNodeMath"); mxp.operation = 'MULTIPLY'
mxp.inputs[1].default_value = 3.14159; nts.links.new(grs.outputs["X"], mxp.inputs[0]); nts.links.new(mxp.outputs[0], sx_.inputs[0])
fa = nts.nodes.new("ShaderNodeMath"); fa.operation = 'MULTIPLY'; nts.links.new(mrs.outputs[0], fa.inputs[0]); nts.links.new(sx_.outputs[0], fa.inputs[1])
ems = nts.nodes.new("ShaderNodeEmission"); ems.inputs["Color"].default_value = (0.85, 0.97, 1.0, 1); ems.inputs["Strength"].default_value = 1.0
trs = nts.nodes.new("ShaderNodeBsdfTransparent"); ads = nts.nodes.new("ShaderNodeAddShader"); mxs = nts.nodes.new("ShaderNodeMixShader")
nts.links.new(fa.outputs[0], mxs.inputs[0]); nts.links.new(trs.outputs[0], mxs.inputs[1]); nts.links.new(ems.outputs[0], mxs.inputs[2])
nts.links.new(mxs.outputs[0], nts.nodes["Material Output"].inputs["Surface"])
random.seed(77)
for i in range(0):   # light-shaft cards removed after review (read as flat panels)
    x = random.uniform(-3.0, 2.5); y = random.uniform(-1.5, 1.5)
    if abs(x) < 1.3 and abs(y) < 1.2: x += 1.6 * (1 if x >= 0 else -1)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, (WZ + FZ) / 2))
    sh_ = bpy.context.active_object; sh_.name = "LightShaft%02d" % i
    sh_.scale = (random.uniform(0.15, 0.35), 1.35, 1); sh_.rotation_euler = (math.radians(90 - 20), math.radians(random.uniform(-8, 8)), math.radians(-35))
    sh_.data.materials.append(M_SHAFT); sh_.visible_shadow = False; sh_.visible_diffuse = False; sh_.visible_glossy = False
    sh_.visible_transmission = False; to_col(sh_, C_POOL)
# pool ladder at the south wall
# (the pool ladder was removed after review: its white side read as a blank panel underwater)

# ================================================================== resort dressing
def place(o, loc, rot_z=0.0, c=C_POOL):
    o.location = loc; o.rotation_euler = (0, 0, math.radians(rot_z)); to_col(o, c); return o
PALM_SRC = imp(os.path.join(GLB, "palm.glb"), "PalmSrc", target_dim=7.0, axis=2); soften(PALM_SRC, rough_min=0.45)
for o in (PALM_SRC,):
    for m_ in o.data.materials:
        if m_ and m_.use_nodes:
            for n_ in m_.node_tree.nodes:
                if n_.type == 'BSDF_PRINCIPLED' and not n_.inputs["Base Color"].is_linked: pass
palms = [(-15, 4.2, 7.5), (-9.5, 3.6, 6.8), (-4.5, 4.6, 8.0), (1.0, 3.5, 7.0), (6.5, 4.3, 7.8), (11.0, 3.7, 6.5), (-6.5, -13.0, 7.5), (14, -6, 7.0)]
for i, (x, y, h) in enumerate(palms):
    o = PALM_SRC if i == 0 else PALM_SRC.copy()
    if i: o.data = PALM_SRC.data; bpy.context.collection.objects.link(o)
    o.name = "Palm%d" % i; s_ = h / 7.0; o.scale = (s_, s_, s_)
    place(o, (x, y, 0), random.uniform(0, 360))
    pl = cyl("Planter%d" % i, 0.7, 0.5, (x, y, 0.25), M_TERRA, verts=32, bevel=0.03); to_col(pl, C_POOL)
    gr = cyl("PlanterSoil%d" % i, 0.64, 0.02, (x, y, 0.5), M_GRASS, verts=32); to_col(gr, C_POOL)
# island lawn strip + low hedge
lawn = box("IslandLawn", (36, 6, 0.06), (-4, HW + 4.5, 0.03), M_GRASS, bevel=0); to_col(lawn, C_POOL)
LOUNGER = imp(os.path.join(GLB, "lounger.glb"), "LoungerSrc", target_dim=1.9, axis=1); soften(LOUNGER)
UMB = imp(os.path.join(GLB, "umbrella.glb"), "UmbSrc", target_dim=2.4, axis=2); soften(UMB)
for i, x in enumerate((-16, -12.5, -4.4, 9.5, 12.5)):
    for j, dx in enumerate((-0.7, 0.7)):
        o = LOUNGER if (i == 0 and j == 0) else LOUNGER.copy()
        if o is not LOUNGER: o.data = LOUNGER.data; bpy.context.collection.objects.link(o)
        o.name = "Lounger%d_%d" % (i, j); place(o, (x + dx, -HW - 2.6, 0), 0)
    u = UMB if i == 0 else UMB.copy()
    if u is not UMB: u.data = UMB.data; bpy.context.collection.objects.link(u)
    u.name = "Umbrella%d" % i; place(u, (x, -HW - 3.9, 0), random.uniform(0, 90))
LG = imp(os.path.join(GLB, "lgchair.glb"), "LifeguardChair", target_dim=2.2, axis=2); soften(LG)
for m_ in LG.data.materials:
    if m_ and m_.use_nodes:
        p_ = m_.node_tree.nodes.get("Principled BSDF")
        if p_ and not p_.inputs["Base Color"].is_linked: p_.inputs["Base Color"].default_value = (0.85, 0.05, 0.03, 1)
place(LG, (-3.6, -HW - 1.2, 0), 180)
RING_SRC = imp(os.path.join(GLB, "ring.glb"), "SwimRing", target_dim=0.95, axis=0); soften(RING_SRC, rough_min=0.3)
RING_SRC.data.transform(Matrix.Translation((0, 0, -(max(v.co.z for v in RING_SRC.data.vertices)) / 2)))   # origin at the tube centre
to_col(RING_SRC, C_PROP)
ring_cols = [(0.95, 0.85, 0.05), (0.95, 0.25, 0.55), (0.10, 0.80, 0.35)]
for i, (x, y) in enumerate(((-9.0, -0.9), (-13.0, 0.8), (4.0, 0.9))):
    r_ = RING_SRC.copy(); r_.data = RING_SRC.data.copy(); bpy.context.collection.objects.link(r_); r_.name = "DriftRing%d" % i
    mm = mat("M_Ring%d" % i, ring_cols[i], rough=0.25, coat=0.5); r_.data.materials.clear(); r_.data.materials.append(mm)
    r_.location = (x, y, WZ + 0.02); to_col(r_, C_PROP)
# the boy's ring: orange
M_RINGB = mat("M_RingBoy", (1.0, 0.35, 0.02), rough=0.25, coat=0.5)
RING_SRC.data.materials.clear(); RING_SRC.data.materials.append(M_RINGB); RING_SRC.name = "BoyRing"
RING_SRC.location = (-7.0, 0.3, WZ + 0.02)

# ---- the towel kiosk with the logo sign (x=-9, south deck, facing the pool)
KX, KY = -8.6, -HW - 2.4
kp_ = []
kp_.append(box("k_base", (3.2, 1.4, 1.05), (KX, KY, 0.525), M_WOOD, bevel=0.02))
kp_.append(box("k_top", (3.4, 1.6, 0.06), (KX, KY + 0.05, 1.08), M_WHITE, bevel=0.01))
for dx in (-1.55, 1.55):
    kp_.append(cyl("k_post%d" % dx, 0.05, 2.4, (KX + dx, KY + 0.6, 1.2), M_WHITE, verts=16))
    kp_.append(cyl("k_postb%d" % dx, 0.05, 2.4, (KX + dx, KY - 0.6, 1.2), M_WHITE, verts=16))
roof = box("k_roof", (3.8, 2.0, 0.12), (KX, KY, 2.45), M_TERRA, bevel=0.02); kp_.append(roof)
for i in range(6):     # towel stacks (rolled towels: short bevelled cylinders)
    tc_ = [(0.95, 0.25, 0.45), (0.10, 0.65, 0.90), (1.0, 0.80, 0.10)][i % 3]
    mt = mat("M_Towel%d" % i, tc_, rough=0.9, sheen=0.4)
    for k in range(3):
        t = cyl("k_towel%d_%d" % (i, k), 0.07, 0.42, (KX - 1.25 + i * 0.5, KY + 0.15, 1.18 + k * 0.13), mt, rot=(math.radians(90), 0, 0), verts=20, bevel=0.02)
        kp_.append(t)
bpy.ops.object.select_all(action='DESELECT')
for o in kp_: o.select_set(True)
bpy.context.view_layer.objects.active = kp_[0]; bpy.ops.object.join(); KIOSK = bpy.context.active_object; KIOSK.name = "TowelKiosk"
to_col(KIOSK, C_POOL)
# the sign board above the counter (navy) with the white DA KRAS FILMS logo on its pool-facing side
SIGN = box("KioskSign", (2.4, 0.06, 1.0), (KX, KY + 0.62, 1.85), M_SIGN, bevel=0.01); to_col(SIGN, C_POOL)
limg = bpy.data.images.load(LOGO_W); limg.name = "logo_white"
M_LOGO = bpy.data.materials.new("M_Logo"); M_LOGO.use_nodes = True
ntl = M_LOGO.node_tree; pl_ = ntl.nodes["Principled BSDF"]; ti = ntl.nodes.new("ShaderNodeTexImage"); ti.image = limg
ntl.links.new(ti.outputs["Color"], pl_.inputs["Base Color"]); ntl.links.new(ti.outputs["Alpha"], pl_.inputs["Alpha"])
pl_.inputs["Roughness"].default_value = 0.5
pl_.inputs["Emission Color"].default_value = (1, 1, 1, 1); ntl.links.new(ti.outputs["Alpha"], pl_.inputs["Emission Strength"])
M_LOGO.blend_method = 'HASHED' if hasattr(M_LOGO, "blend_method") else None
lw_, lh_ = 2.1, 2.1 * 414 / 967
bpy.ops.mesh.primitive_plane_add(size=1, location=(KX, KY + 0.656, 1.85), rotation=(math.radians(90), 0, 0))
LOGO1 = bpy.context.active_object; LOGO1.name = "LogoKiosk"; LOGO1.scale = (lw_, lh_, 1); bpy.ops.object.transform_apply(scale=True)
LOGO1.rotation_euler = (math.radians(90), 0, math.radians(180))
LOGO1.data.materials.append(M_LOGO); to_col(LOGO1, C_POOL)
# turn the whole kiosk (sign + logo with it) to face the lazy-river camera (from the north-east, about 60 deg from +Y)
for o_ in (SIGN, LOGO1):
    mw = o_.matrix_world.copy(); o_.parent = KIOSK; o_.matrix_world = mw
bpy.context.view_layer.update()
piv = Vector((KX, KY, 0))
Rz = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(-55), 4, 'Z') @ Matrix.Translation(-piv)
KIOSK.matrix_world = Rz @ KIOSK.matrix_world
bpy.context.view_layer.update()
sc["LOGO_PT"] = tuple(sum((LOGO1.matrix_world @ v.co for v in LOGO1.data.vertices), Vector()) / len(LOGO1.data.vertices))
for lp in LOGO1.data.uv_layers.active.data: lp.uv = (1.0 - lp.uv[0], lp.uv[1])     # reads left to right from the pool side

# ---- the pool house with the big clock (wall face at y=-6.5, facing the pool)
PH = box("PoolHouse", (9.0, 3.5, 3.6), (-1.0, -8.25, 1.8), M_STUCCO, bevel=0.03); to_col(PH, C_POOL)
PHR = box("PoolHouseRoof", (9.6, 4.1, 0.25), (-1.0, -8.25, 3.72), M_TERRA, bevel=0.03); to_col(PHR, C_POOL)
for i, x in enumerate((-4.2, 2.2)):
    wnd = box("PHWindow%d" % i, (1.4, 0.06, 1.2), (x, -6.49, 1.9), M_GLASS, bevel=0.01); to_col(wnd, C_POOL)
    frm = box("PHWinFrame%d" % i, (1.55, 0.05, 1.35), (x, -6.47, 1.9), M_WHITE, bevel=0.01); to_col(frm, C_POOL)
door = box("PHDoor", (1.1, 0.06, 2.2), (-1.0, -6.48, 1.1), M_WOOD, bevel=0.01); to_col(door, C_POOL)
CLOCK = imp(os.path.join(GLB, "clock.glb"), "ClockFace", target_dim=1.0, axis=0,
            keep=lambda o: not any(k in o.name for k in ("Pointer",)))
soften(CLOCK, rough_min=0.3)
for m_ in CLOCK.data.materials:
    if m_ and "Glass" in m_.name:
        p_ = m_.node_tree.nodes.get("Principled BSDF"); p_.inputs["Alpha"].default_value = 0.0
CLOCK.rotation_euler = (0, 0, math.radians(180))
CLOCK.location = (-1.0, -6.46, 2.42); to_col(CLOCK, C_POOL)
bpy.context.view_layer.update()
cc = sum((CLOCK.matrix_world @ Vector(c) for c in CLOCK.bound_box), Vector()) / 8
sc["CLOCK_C"] = tuple(cc)
M_HAND = mat("M_ClockHand", (0.03, 0.03, 0.04), rough=0.4); M_SEC = mat("M_ClockSec", (0.85, 0.05, 0.03), rough=0.4)
def clock_hand(name, length, width, m, dy):
    bpy.ops.mesh.primitive_cube_add(size=1); h = bpy.context.active_object; h.name = name
    h.scale = (width, 0.006, length); bpy.ops.object.transform_apply(scale=True)
    h.data.transform(Matrix.Translation((0, 0, length / 2 - 0.06 * length)))
    h.data.materials.append(m); h.location = Vector(cc) + Vector((0, dy, 0)); to_col(h, C_POOL)
    h.rotation_mode = 'XYZ'; return h
HOUR = clock_hand("ClockHour", 0.26, 0.035, M_HAND, 0.040); MINUTE = clock_hand("ClockMinute", 0.40, 0.025, M_HAND, 0.046)
SECOND = clock_hand("ClockSecond", 0.42, 0.010, M_SEC, 0.052)
cap = cyl("ClockCap", 0.025, 0.02, Vector(cc) + Vector((0, 0.058, 0)), M_SEC, rot=(math.radians(90), 0, 0), verts=16); to_col(cap, C_POOL)
# start time 2:50 (hands rotate about +Y toward the viewer: negative Y rotation turns clockwise as seen from the pool)
HOUR.rotation_euler = (0, math.radians(-(2 + 50 / 60) * 30), 0); MINUTE.rotation_euler = (0, math.radians(-50 * 6), 0)
SECOND.rotation_euler = (0, 0, 0)

# ================================================================== driveway + ambulance
asph = box("Driveway", (9.0, 22.0, 0.04), (8.5, -16.0, 0.0), M_ASPH, bevel=0); to_col(asph, C_DRIVE)
AMB = imp(os.path.join(GLB, "amb2.glb"), "Ambulance", target_dim=6.2, axis=None)
liv = bpy.data.images.load(os.path.join(TEX, "amb_livery.png")); liv.name = "amb_livery"
for m_ in AMB.data.materials:
    if not m_ or not m_.use_nodes: continue
    for n_ in m_.node_tree.nodes:
        if n_.type == 'TEX_IMAGE' and n_.image and n_.image.size[0] == 1024:
            px = n_.image.pixels[:4 * 64]
            if m_.name.startswith("Body"): n_.image = liv
    if m_.name.startswith(("Numberplates", "GENERIC_BADGES", "RB7")):
        nt_ = m_.node_tree; p_ = nt_.nodes.get("Principled BSDF")
        if p_:
            for lk in list(p_.inputs["Base Color"].links): nt_.links.remove(lk)
            p_.inputs["Base Color"].default_value = (0.85, 0.85, 0.85, 1)
soften(AMB, rough_min=0.25)
bpy.context.view_layer.update()
bb = [AMB.matrix_world @ Vector(c) for c in AMB.bound_box]
amb_len = max(v.x for v in bb) - min(v.x for v in bb); amb_w = max(v.y for v in bb) - min(v.y for v in bb)
print("AMB dims", amb_len, amb_w, max(v.z for v in bb))
# the model's long axis is X; turn it so the rear faces +Y (toward the pool)
AMB.rotation_euler = (0, 0, math.radians(90)); AMB.location = (8.5, -12.5, 0.02); to_col(AMB, C_DRIVE)
# flashing light bar: two emissive blocks on the roof front + two point lights (keyed in stage B)
bpy.context.view_layer.update()
bb = [AMB.matrix_world @ Vector(c) for c in AMB.bound_box]
top = max(v.z for v in bb); ymin = min(v.y for v in bb); ymax = max(v.y for v in bb)
sc["AMB_TOP"] = top; sc["AMB_REAR_Y"] = ymax; sc["AMB_FRONT_Y"] = ymin
M_LRED = mat("M_LightRed", (1.0, 0.05, 0.03), rough=0.3, emit=((1.0, 0.05, 0.03), 0.0))
M_LBLUE = mat("M_LightBlue", (0.05, 0.25, 1.0), rough=0.3, emit=((0.05, 0.25, 1.0), 0.0))
for nm, m_, dx in (("LightBarR", M_LRED, -0.45), ("LightBarB", M_LBLUE, 0.45)):
    lb = box(nm, (0.75, 0.30, 0.16), (8.5 + dx, ymax - 0.55, top + 0.08), m_, bevel=0.03); to_col(lb, C_DRIVE)
    lb2 = box(nm + "F", (0.75, 0.30, 0.16), (8.5 + dx, ymin + 0.9, top + 0.08), m_, bevel=0.03); to_col(lb2, C_DRIVE)
for nm, c_, dx in (("FlashRed", (1, 0.08, 0.05), -0.5), ("FlashBlue", (0.1, 0.3, 1.0), 0.5)):
    bpy.ops.object.light_add(type='POINT', location=(8.5 + dx, ymax - 0.3, top + 0.4))
    L = bpy.context.active_object; L.name = nm; L.data.color = c_; L.data.energy = 0.0; L.data.shadow_soft_size = 0.2
    to_col(L, C_DRIVE)
# the stretcher (gurney): steel frame on four castors, a blue mattress, a white sheet, a push bar at the head end
sp = []
SL, SW, SH = 1.95, 0.58, 0.82
sp.append(box("s_mat", (SL, SW, 0.10), (0, 0, SH), mat("M_Mattress", (0.05, 0.30, 0.75), rough=0.6), bevel=0.04, segs=4))
sp.append(box("s_pillow", (0.26, 0.40, 0.12), (-0.38, 0, SH + 0.105), mat("M_Pillow", (0.95, 0.96, 0.97), rough=0.8), bevel=0.035, segs=5))
sp.append(box("s_frame", (SL + 0.06, SW + 0.06, 0.04), (0, 0, SH - 0.07), M_STEEL, bevel=0.01))
for sx_ in (-1, 1):
    sp.append(cyl("s_rail%d" % sx_, 0.014, SL - 0.1, (0, sx_ * (SW / 2 + 0.05), SH + 0.06), M_STEEL, rot=(0, math.radians(90), 0), verts=12))
    for kx in (-SL / 2 + 0.1, SL / 2 - 0.1):
        sp.append(cyl("s_leg%d%d" % (sx_, kx > 0), 0.018, SH - 0.14, (kx, sx_ * (SW / 2 - 0.03), (SH - 0.09) / 2 + 0.05), M_STEEL, verts=12))
        sp.append(cyl("s_whl%d%d" % (sx_, kx > 0), 0.05, 0.035, (kx, sx_ * (SW / 2 - 0.03), 0.05), mat("M_Castor", (0.05, 0.05, 0.05), rough=0.5), rot=(math.radians(90), 0, 0), verts=16))
sp.append(cyl("s_bar", 0.018, SW + 0.1, (-SL / 2 - 0.08, 0, SH + 0.12), M_STEEL, rot=(math.radians(90), 0, 0), verts=12))
for sx_ in (-1, 1):
    sp.append(cyl("s_barpost%d" % sx_, 0.014, 0.2, (-SL / 2 - 0.04, sx_ * (SW / 2 + 0.04), SH + 0.03), M_STEEL, rot=(0, math.radians(-30), 0), verts=12))
bpy.ops.object.select_all(action='DESELECT')
for o in sp: o.select_set(True)
bpy.context.view_layer.objects.active = sp[0]; bpy.ops.object.join(); STR = bpy.context.active_object; STR.name = "Stretcher"
STR.location = (5.0, -4.0, 0.0); to_col(STR, C_PROP)
sc["STR_H"] = SH + 0.05; sc["STR_L"] = SL; sc["STR_W"] = SW

# ================================================================== hospital island (x=100)
hd = box("HospGround", (60, 40, 0.3), (HX, -8, -0.15), M_DECK, bevel=0); to_col(hd, C_HOSP)
walk = box("HospWalk", (6, 18, 0.02), (HX, -3, 0.01), mat("M_Pave", (0.85, 0.45, 0.30), rough=0.7), bevel=0); to_col(walk, C_HOSP)
# the facade with a doorway (4.4 m wide, 2.9 m tall) at x = HX
for nm, sx_, cx_, sz_, cz_ in (("HospFacadeW", 17.8, HX - 11.1, 14, 7), ("HospFacadeE", 17.8, HX + 11.1, 14, 7), ("HospFacadeTop", 4.4, HX, 11.1, 2.9 + 5.55)):
    fo = box(nm, (sx_, 1.0, sz_), (cx_, 6.5, cz_), mat("M_HospFacade", (0.98, 0.86, 0.66), rough=0.6), bevel=0.02); to_col(fo, C_HOSP)
M_WIN = mat("M_HospWindow", (0.25, 0.45, 0.60), rough=0.1, emit=((1.0, 0.85, 0.55), 0.0))
WINS = []
for fl in range(1, 4):
    for k in range(-6, 7):
        if fl == 1 and abs(k) <= 1: continue
        wn = box("HW%d_%d" % (fl, k), (1.6, 0.08, 1.5), (HX + k * 2.6, 5.98, 1.3 + fl * 3.2 - 1.6), M_WIN, bevel=0.01)
        to_col(wn, C_HOSP); WINS.append(wn)
bpy.ops.object.select_all(action='DESELECT')
for o in WINS: o.select_set(True)
bpy.context.view_layer.objects.active = WINS[0]; bpy.ops.object.join(); WINS[0].name = "HospWindows"
band = box("HospBand", (40, 0.1, 0.5), (HX, 5.95, 4.15), mat("M_HospBand", (0.05, 0.45, 0.70), rough=0.4), bevel=0); to_col(band, C_HOSP)
# a red cross emblem above the canopy (reads "hospital" without any text): white disc + two red bars
M_XRED = mat("M_HospCross", (0.85, 0.04, 0.04), rough=0.4, emit=((1.0, 0.1, 0.08), 0.6))
cd_ = cyl("HospCrossDisc", 1.05, 0.08, (HX, 5.92, 6.3), M_WHITE, rot=(math.radians(90), 0, 0), verts=48); to_col(cd_, C_HOSP)
for nm_, sz_ in (("HospCrossV", (0.42, 0.06, 1.40)), ("HospCrossH", (1.40, 0.06, 0.42))):
    xb = box(nm_, sz_, (HX, 5.84, 6.3), M_XRED, bevel=0.02); to_col(xb, C_HOSP)
canopy = box("HospCanopy", (8, 4, 0.3), (HX, 4.0, 3.4), M_WHITE, bevel=0.03); to_col(canopy, C_HOSP)
for dx in (-3.7, 3.7):
    pc_ = cyl("CanopyPost%d" % dx, 0.12, 3.3, (HX + dx, 2.3, 1.65), M_WHITE, verts=24); to_col(pc_, C_HOSP)
# the sliding doors (two panes, keyed open in stage B) + a dark interior box behind them
M_LOBBY = mat("M_Lobby", (0.45, 0.78, 0.80), rough=0.5, emit=((1, 1, 1), 0.05))
for nm, sz, lc in (("LobbyFloor", (8, 6, 0.1), (HX, 10, -0.05)), ("LobbyBack", (8, 0.2, 3.4), (HX, 13, 1.7)), ("LobbyCeil", (8, 6, 0.2), (HX, 10, 3.0)),
                   ("LobbyWallW", (0.2, 6, 3.4), (HX - 4, 10, 1.7)), ("LobbyWallE", (0.2, 6, 3.4), (HX + 4, 10, 1.7))):
    lo_ = box(nm, sz, lc, M_LOBBY if nm != "LobbyFloor" else mat("M_LobbyFloor", (0.92, 0.80, 0.72), rough=0.6, emit=((1, 0.95, 0.9), 0.6)), bevel=0); to_col(lo_, C_HOSP)
bpy.ops.object.light_add(type='AREA', location=(HX, 10, 2.85)); la_ = bpy.context.active_object; la_.name = "LobbyLight"
la_.data.energy = 1500; la_.data.size = 4; to_col(la_, C_HOSP)
dfr = box("DoorFrame", (4.6, 0.2, 0.25), (HX, 5.95, 2.85), M_STEEL, bevel=0.01); to_col(dfr, C_HOSP)
for nm, dx in (("DoorL", -1.0), ("DoorR", 1.0)):
    dp = box(nm, (2.0, 0.05, 2.7), (HX + dx, 5.9, 1.36), M_GLASS, bevel=0.01); to_col(dp, C_HOSP)
    fr = box(nm + "Frame", (2.04, 0.06, 0.06), (HX + dx, 5.9, 2.70), M_STEEL, bevel=0.0); fr.parent = dp
    fr.matrix_parent_inverse = dp.matrix_world.inverted(); to_col(fr, C_HOSP)
for i, dx in enumerate((-5.5, 5.5, -9.0, 9.0)):
    pl = box("HospPlanter%d" % i, (1.6, 1.6, 0.7), (HX + dx, 2.0, 0.35), M_TERRA, bevel=0.03); to_col(pl, C_HOSP)
    o = PALM_SRC.copy(); o.data = PALM_SRC.data; bpy.context.collection.objects.link(o); o.name = "HospPalm%d" % i
    o.scale = (0.55, 0.55, 0.55); place(o, (HX + dx, 2.0, 0.7), random.uniform(0, 360), C_HOSP)
# the lobby is not a bare room (director fix 4): a reception counter, two potted palms, warm wall art (no text)
cnt = box("LobbyCounter", (3.2, 0.8, 1.05), (HX + 1.2, 11.6, 0.52), M_WOOD, bevel=0.03); to_col(cnt, C_HOSP)
ctop = box("LobbyCounterTop", (3.4, 0.95, 0.06), (HX + 1.2, 11.6, 1.08), M_WHITE, bevel=0.01); to_col(ctop, C_HOSP)
for i, (dx, rz) in enumerate(((-3.0, 40.0), (3.1, 160.0))):
    pt = cyl("LobbyPot%d" % i, 0.35, 0.6, (HX + dx, 12.2, 0.3), M_TERRA, verts=32); to_col(pt, C_HOSP)
    o = PALM_SRC.copy(); o.data = PALM_SRC.data; bpy.context.collection.objects.link(o); o.name = "LobbyPalm%d" % i
    o.scale = (0.33, 0.33, 0.33); place(o, (HX + dx, 12.2, 0.6), rz, C_HOSP)
for i, (dx, col) in enumerate(((-1.6, (0.95, 0.65, 0.20)), (-0.4, (0.20, 0.60, 0.75)), (2.2, (0.90, 0.40, 0.35)))):
    fr_ = box("LobbyArtFrame%d" % i, (0.95, 0.05, 0.75), (HX + dx, 12.88, 1.85), M_WHITE, bevel=0.01); to_col(fr_, C_HOSP)
    art = box("LobbyArt%d" % i, (0.80, 0.05, 0.60), (HX + dx, 12.85, 1.85), mat("M_LobbyArt%d" % i, col, rough=0.6), bevel=0.0); to_col(art, C_HOSP)

def rsock(r, lo, hi):
    want = 'VECTOR' if r.data_type == 'FLOAT_VECTOR' else 'VALUE'
    mn = [x for x in r.inputs if x.name == "Min" and x.type == want][0]; mxs = [x for x in r.inputs if x.name == "Max" and x.type == want][0]
    mn.default_value = lo; mxs.default_value = hi
def rout(r):
    want = 'VECTOR' if r.data_type == 'FLOAT_VECTOR' else 'VALUE'
    return [x for x in r.outputs if x.type == want][0]
# ================================================================== FX node groups: bubbles / spray / flow lines (keyed Age input)
def fx_group():
    g = bpy.data.node_groups.new("FX_Burst", "GeometryNodeTree")
    I = g.interface
    I.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    I.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    for nm, typ, dv in (("Age", 'NodeSocketFloat', -1.0), ("Count", 'NodeSocketInt', 40), ("Seed", 'NodeSocketInt', 0),
                        ("Spread", 'NodeSocketFloat', 0.08), ("Rise", 'NodeSocketFloat', 0.6), ("Gravity", 'NodeSocketFloat', 0.0),
                        ("Size", 'NodeSocketFloat', 0.012), ("Life", 'NodeSocketFloat', 1.5), ("Delay", 'NodeSocketFloat', 0.4),
                        ("Push", 'NodeSocketFloat', 0.0), ("Wobble", 'NodeSocketFloat', 0.015)):
        s = I.new_socket(nm, in_out='INPUT', socket_type=typ); s.default_value = dv
    N = g.nodes; L = g.links
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    pts = N.new("GeometryNodePoints")
    L.new(gi.outputs["Count"], pts.inputs["Count"])
    idx = N.new("GeometryNodeInputIndex")
    def rnd(dtype, lo, hi, seed_off):
        r = N.new("FunctionNodeRandomValue"); r.data_type = dtype
        rsock(r, lo, hi)
        L.new(idx.outputs[0], r.inputs["ID"])
        ad = N.new("ShaderNodeMath"); ad.operation = 'ADD'; ad.inputs[1].default_value = seed_off
        L.new(gi.outputs["Seed"], ad.inputs[0]); L.new(ad.outputs[0], r.inputs["Seed"])
        return r
    def math_(op, a, b=None):
        m = N.new("ShaderNodeMath"); m.operation = op
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): m.inputs[i].default_value = v
            else: L.new(v, m.inputs[i])
        return m.outputs[0]
    def vmath(op, a, b=None, sc_=None):
        m = N.new("ShaderNodeVectorMath"); m.operation = op
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (tuple, list)): m.inputs[i].default_value = v
            else: L.new(v, m.inputs[i])
        if sc_ is not None:
            if isinstance(sc_, (int, float)): m.inputs["Scale"].default_value = sc_
            else: L.new(sc_, m.inputs["Scale"])
        return m.outputs[0] if op != 'LENGTH' else m.outputs[1]
    dirv = rnd('FLOAT_VECTOR', (-1, -1, -1), (1, 1, 1), 1)
    delay = rnd('FLOAT', 0.0, 1.0, 2); spd = rnd('FLOAT', 0.6, 1.4, 3); sz = rnd('FLOAT', 0.35, 1.0, 4); ph = rnd('FLOAT', 0.0, 6.28, 5)
    dl = math_('MULTIPLY', rout(delay), gi.outputs["Delay"])
    la = math_('SUBTRACT', gi.outputs["Age"], dl)                       # local age
    lac = math_('MAXIMUM', la, 0.0)
    # position = dir*spread*(1+push*la) + up*(rise*spd*la - 0.5*g*la^2) + wobble*sin(4*la+ph) on x/y
    off = vmath('SCALE', rout(dirv), None, gi.outputs["Spread"])
    pf = math_('ADD', 1.0, math_('MULTIPLY', gi.outputs["Push"], lac))
    off2 = vmath('SCALE', off, None, pf)
    up1 = math_('MULTIPLY', math_('MULTIPLY', gi.outputs["Rise"], rout(spd)), lac)
    up2 = math_('MULTIPLY', math_('MULTIPLY', gi.outputs["Gravity"], 0.5), math_('MULTIPLY', lac, lac))
    upz = math_('SUBTRACT', up1, up2)
    wob = math_('MULTIPLY', gi.outputs["Wobble"], math_('SINE', math_('ADD', math_('MULTIPLY', lac, 5.0), rout(ph))))
    cmb = N.new("ShaderNodeCombineXYZ"); L.new(wob, cmb.inputs[0]); L.new(upz, cmb.inputs[2])
    pos = vmath('ADD', off2, cmb.outputs[0])
    L.new(pos, pts.inputs["Position"])
    # alive: 0 <= la <= life
    alive = math_('MULTIPLY', math_('GREATER_THAN', la, 0.0), math_('LESS_THAN', la, gi.outputs["Life"]))
    dead = math_('SUBTRACT', 1.0, alive)
    dg = N.new("GeometryNodeDeleteGeometry"); dg.domain = 'POINT'
    L.new(pts.outputs[0], dg.inputs["Geometry"]); L.new(dead, dg.inputs["Selection"])
    ico = N.new("GeometryNodeMeshIcoSphere"); ico.inputs["Radius"].default_value = 1.0; ico.inputs["Subdivisions"].default_value = 2
    iop = N.new("GeometryNodeInstanceOnPoints")
    L.new(dg.outputs[0], iop.inputs["Points"]); L.new(ico.outputs["Mesh"], iop.inputs["Instance"])
    # size shrinks in the last 30 % of life
    fade = math_('MINIMUM', 1.0, math_('MULTIPLY', math_('SUBTRACT', gi.outputs["Life"], la), math_('DIVIDE', 3.3, gi.outputs["Life"])))
    s_ = math_('MULTIPLY', math_('MULTIPLY', gi.outputs["Size"], rout(sz)), math_('MAXIMUM', fade, 0.0))
    L.new(s_, iop.inputs["Scale"])
    ri = N.new("GeometryNodeRealizeInstances"); L.new(iop.outputs[0], ri.inputs[0])
    jg = N.new("GeometryNodeJoinGeometry"); L.new(ri.outputs[0], jg.inputs[0])
    L.new(jg.outputs[0], go.inputs[0])
    return g
FXG = fx_group(); FXG.use_fake_user = True
M_BUB = mat("M_Bubble", (0.85, 0.97, 1.0), rough=0.05, coat=1.0)
pbub = M_BUB.node_tree.nodes["Principled BSDF"]; pbub.inputs["Transmission Weight"].default_value = 0.6; pbub.inputs["IOR"].default_value = 1.0
pbub.inputs["Emission Color"].default_value = (0.8, 0.95, 1.0, 1); pbub.inputs["Emission Strength"].default_value = 0.25
M_SPRAY = mat("M_Spray", (0.92, 0.98, 1.0), rough=0.1, emit=((0.9, 0.97, 1.0), 0.4))
sc["FXG"] = FXG.name
for m_ in (M_BUB, M_SPRAY, M_FLOW if "M_FLOW" in dir() else M_BUB): m_.use_fake_user = True

# flow lines into the drain: thin bright streaks on inward spirals (keyed Age; Strength 0 hides them)
def flow_group():
    g = bpy.data.node_groups.new("FX_Flow", "GeometryNodeTree")
    I = g.interface
    I.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    I.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    for nm, typ, dv in (("Age", 'NodeSocketFloat', 0.0), ("Count", 'NodeSocketInt', 60), ("Strength", 'NodeSocketFloat', 0.0),
                        ("Radius", 'NodeSocketFloat', 1.1), ("Height", 'NodeSocketFloat', 0.7), ("Speed", 'NodeSocketFloat', 0.6)):
        s = I.new_socket(nm, in_out='INPUT', socket_type=typ); s.default_value = dv
    N = g.nodes; L = g.links
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput"); idx = N.new("GeometryNodeInputIndex")
    def math_(op, a, b=None):
        m = N.new("ShaderNodeMath"); m.operation = op
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): m.inputs[i].default_value = v
            else: L.new(v, m.inputs[i])
        return m.outputs[0]
    def rnd(lo, hi, seed):
        r = N.new("FunctionNodeRandomValue"); r.data_type = 'FLOAT'; rsock(r, lo, hi)
        r.inputs["Seed"].default_value = seed; L.new(idx.outputs[0], r.inputs["ID"]); return rout(r)
    pts = N.new("GeometryNodePoints"); L.new(gi.outputs["Count"], pts.inputs["Count"])
    ph = math_('FRACT', math_('ADD', math_('MULTIPLY', gi.outputs["Age"], math_('MULTIPLY', gi.outputs["Speed"], rnd(0.7, 1.3, 7))), rnd(0, 1, 8)))
    # u: 0 at the rim -> 1 at the drain (accelerating)
    u = math_('POWER', ph, 1.6)
    rad = math_('MULTIPLY', gi.outputs["Radius"], math_('SUBTRACT', 1.0, u))
    ang = math_('ADD', rnd(0, 6.283, 9), math_('MULTIPLY', u, 2.2))
    hz = math_('MULTIPLY', math_('MULTIPLY', gi.outputs["Height"], rnd(0.05, 1.0, 10)), math_('SUBTRACT', 1.0, u))
    cx = math_('MULTIPLY', rad, math_('COSINE', ang)); cy_ = math_('MULTIPLY', rad, math_('SINE', ang))
    cmb = N.new("ShaderNodeCombineXYZ"); L.new(cx, cmb.inputs[0]); L.new(cy_, cmb.inputs[1]); L.new(hz, cmb.inputs[2])
    L.new(cmb.outputs[0], pts.inputs["Position"])
    # tangent (inward + swirl) for the streak orientation
    tx = math_('SUBTRACT', math_('MULTIPLY', -1.0, math_('COSINE', ang)), math_('MULTIPLY', 0.8, math_('SINE', ang)))
    ty = math_('ADD', math_('MULTIPLY', -1.0, math_('SINE', ang)), math_('MULTIPLY', 0.8, math_('COSINE', ang)))
    tv = N.new("ShaderNodeCombineXYZ"); L.new(tx, tv.inputs[0]); L.new(ty, tv.inputs[1]); tv.inputs[2].default_value = -0.3
    al = N.new("FunctionNodeAlignRotationToVector"); al.axis = 'X'; L.new(tv.outputs[0], al.inputs["Vector"])
    ico = N.new("GeometryNodeMeshIcoSphere"); ico.inputs["Radius"].default_value = 1.0; ico.inputs["Subdivisions"].default_value = 1
    iop = N.new("GeometryNodeInstanceOnPoints"); L.new(pts.outputs[0], iop.inputs["Points"]); L.new(ico.outputs["Mesh"], iop.inputs["Instance"])
    L.new(al.outputs[0], iop.inputs["Rotation"])
    ln = math_('MULTIPLY', gi.outputs["Strength"], math_('ADD', 0.05, math_('MULTIPLY', 0.10, u)))
    th = math_('MULTIPLY', gi.outputs["Strength"], 0.004)
    sv = N.new("ShaderNodeCombineXYZ"); L.new(ln, sv.inputs[0]); L.new(th, sv.inputs[1]); L.new(th, sv.inputs[2])
    L.new(sv.outputs[0], iop.inputs["Scale"])
    ri = N.new("GeometryNodeRealizeInstances"); L.new(iop.outputs[0], ri.inputs[0]); L.new(ri.outputs[0], go.inputs[0])
    return g
FLG = flow_group()
M_FLOW = mat("M_Flow", (0.8, 1.0, 1.0), rough=0.2, emit=((0.75, 0.97, 1.0), 0.7))
me = bpy.data.meshes.new("FlowLines"); FLOW = bpy.data.objects.new("FlowLines", me); C_FX.objects.link(FLOW)
FLOW.location = (0, 0, FZ + 0.01); md = FLOW.modifiers.new("flow", 'NODES'); md.node_group = FLG
FLOW.data.materials.append(M_FLOW)
for ip in md.node_group.interface.items_tree:
    pass

# ================================================================== the goggles (blue lenses, black frame, an elastic strap loop)
gpz = []
M_GOGF = mat("M_GoggleFrame", (0.02, 0.15, 0.55), rough=0.3); M_GOGL = mat("M_GoggleLens", (0.2, 0.7, 1.0), rough=0.05, metal=0.6)
M_STRAP = mat("M_Strap", (0.02, 0.15, 0.55), rough=0.5)
for sx_ in (-1, 1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1, location=(sx_ * 0.034, 0, 0))
    cup = bpy.context.active_object; cup.scale = (0.024, 0.014, 0.018); bpy.ops.object.transform_apply(scale=True)
    cup.data.materials.append(M_GOGF); gpz.append(cup)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1, location=(sx_ * 0.034, -0.006, 0))
    ln_ = bpy.context.active_object; ln_.scale = (0.021, 0.012, 0.016); bpy.ops.object.transform_apply(scale=True)
    ln_.data.materials.append(M_GOGL); gpz.append(ln_)
br_ = cyl("gog_bridge", 0.004, 0.025, (0, 0.002, 0.002), M_GOGF, rot=(0, math.radians(90), 0), verts=8); gpz.append(br_)
bpy.ops.object.select_all(action='DESELECT')
for o in gpz: o.select_set(True)
bpy.context.view_layer.objects.active = gpz[0]; bpy.ops.object.join(); GOG = bpy.context.active_object; GOG.name = "Goggles"
for p_ in GOG.data.polygons: p_.use_smooth = True
to_col(GOG, C_PROP)
# strap: a flat elastic band (torus squashed), basis = a small loop behind the cups (free); the worn loop is set in stage B
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.04, major_segments=48, minor_segments=8, location=(0, 0, 0))
STRAP = bpy.context.active_object; STRAP.name = "GoggleStrap"; STRAP.scale = (0.06, 0.012, 0.12)
bpy.ops.object.transform_apply(scale=True); STRAP.location = (0, 0.035, 0); STRAP.data.materials.append(M_STRAP)
for p_ in STRAP.data.polygons: p_.use_smooth = True
STRAP.parent = GOG; to_col(STRAP, C_PROP)
GOG.location = (-7.0, 0.3, 1.0)

# ================================================================== characters (ONE model each)
def flatten_chest(rig, body, keep=0.0):
    me = body.data
    gi = {body.vertex_groups[n].index for n in ("breast.L", "breast.R") if n in body.vertex_groups}
    mids = [v for v in me.vertices if abs(v.co.x) < 0.012 and 1.0 < v.co.z < 1.45 and v.co.y < 0.0 and v.normal.y < -0.5]
    if not mids: return
    def ster(z):
        near = sorted(mids, key=lambda v: abs(v.co.z - z))[:4]
        return sum(v.co.y for v in near) / max(1, len(near))
    for v in me.vertices:
        w = max([g.weight for g in v.groups if g.group in gi] or [0.0])
        if w <= 0.02 or v.co.y > 0.02: continue
        lim = ster(v.co.z) + 0.10 * v.co.x * v.co.x / 0.04 * 0.25
        if v.co.y < lim:
            u = min(1.0, w * 2.5); v.co.y = v.co.y + (lim + (v.co.y - lim) * keep - v.co.y) * u
    me.update()

SPEC = [  # name, gender, age, race, hair, skin, eyebrow, height, weight, muscle, clothes, texture, hair colour, skin tint
    ("Boy", 1.0, 0.19, {"caucasian": 0.80, "african": 0.10, "asian": 0.10}, "short02/short02.mhclo", "young_caucasian_male/young_caucasian_male.mhmat",
     "eyebrow001/eyebrow001.mhclo", 0.45, 0.45, 0.45, ["female_casualsuit02/female_casualsuit02.mhclo"], "boy_suit", (0.28, 0.15, 0.06), (1.0, 0.84, 0.70)),
    ("Dad", 1.0, 0.55, {"caucasian": 0.75, "african": 0.10, "asian": 0.15}, "short04/short04.mhclo", "middleage_caucasian_male/middleage_caucasian_male.mhmat",
     "eyebrow002/eyebrow002.mhclo", 0.60, 0.55, 0.55, ["male_casualsuit04/male_casualsuit04.mhclo", "shoes02/shoes02.mhclo"], "dad_suit", (0.18, 0.10, 0.05), (1.0, 0.85, 0.72)),
    ("Guard", 0.0, 0.40, {"african": 0.70, "caucasian": 0.20, "asian": 0.10}, "ponytail01/ponytail01.mhclo", "young_african_female/young_african_female.mhmat",
     "eyebrow010/eyebrow010.mhclo", 0.85, 0.45, 0.6, ["female_casualsuit02/female_casualsuit02.mhclo"], "guard_suit", (0.05, 0.03, 0.02), (1.0, 0.80, 0.65)),
    ("Medic", 1.0, 0.45, {"african": 0.15, "caucasian": 0.25, "asian": 0.60}, "short01/short01.mhclo", "young_asian_male/young_asian_male.mhmat",
     "eyebrow003/eyebrow003.mhclo", 0.55, 0.5, 0.55, ["male_casualsuit01/male_casualsuit01.mhclo", "shoes03/shoes03.mhclo"], "medic_suit", (0.04, 0.03, 0.02), (1.0, 0.86, 0.74)),
    ("Mom", 0.0, 0.50, {"caucasian": 0.80, "african": 0.05, "asian": 0.15}, "bob02/bob02.mhclo", "middleage_caucasian_female/middleage_caucasian_female.mhmat",
     "eyebrow011/eyebrow011.mhclo", 0.45, 0.45, 0.45, ["female_casualsuit01/female_casualsuit01.mhclo", "shoes01/shoes01.mhclo"], "mom_suit", (0.30, 0.16, 0.06), (1.0, 0.86, 0.74)),
]
# director fix 1: the boy must read as a ~10-year-old (child head shape, full fringe); body height and head joint unchanged
CHILD = {"head-age-decr": 1.0, "head-fat-incr": 0.25, "head-round": 0.4, "l-cheek-volume-incr": 0.3, "r-cheek-volume-incr": 0.3,
         "head-scale-vert-incr": 0.45, "head-scale-horiz-incr": 0.45, "head-scale-depth-incr": 0.4, "forehead-scale-vert-incr": 0.5,
         "chin-height-decr": 0.4, "nose-scale-horiz-decr": 0.2, "nose-scale-vert-decr": 0.3}
RIGS = {}
for nm, g, ag, rc, hr, sk_, eb, ht, wt, mu, cl, texn, hcol, stint in SPEC:
    r_, b_ = human(nm, g, ag, rc, hr, sk_, eb, height=ht, weight=wt, muscle=mu, prop=0.6, clothes=cl,
                   targets=CHILD if nm == "Boy" else None)
    bake_keys(b_); eye_fix(r_)
    if nm in ("Boy", "Dad", "Medic"): flatten_chest(r_, b_)
    RIGS[nm] = r_
    im_ = bpy.data.images.load(os.path.join(TEX, texn + ".png")); im_.name = texn
    for c in r_.children:
        if c.type != 'MESH': continue
        nl = c.name.lower()
        if any(k in nl for k in ("afro", "bob", "short", "ponytail", "eyebrow", "long")):
            for m in c.data.materials: tint(m, hcol)
        if "suit" in nl:
            c.name = nm + ".clothes"
            for m in c.data.materials:
                for nd in m.node_tree.nodes:
                    if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower():
                        nd.image = im_
            so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
            i = c.modifiers.find("solid")
            while i > c.modifiers.find("Armature") + 1:
                c.modifiers.move(i, i - 1); i -= 1
        if "shoes" in nl:
            so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
        if "teeth" in nl:
            for m in c.data.materials: tint(m, (1.5, 1.45, 1.4))
        if c.name.endswith(".body"):
            for m in c.data.materials: tint(m, stint)
        to_col(c, C_CHAR)
    to_col(r_, C_CHAR)
    for m in [m for c in r_.children if c.type == 'MESH' and "high-poly" in c.name for m in c.data.materials]:
        for n in m.node_tree.nodes:
            if n.type == 'GROUP' and "IrisMajorColor" in n.inputs:
                n.inputs["IrisMajorColor"].default_value = (0.13, 0.07, 0.03, 1); n.inputs["IrisMinorColor"].default_value = (0.05, 0.03, 0.01, 1)
eye_group_fix()
# smiles: the bone-driven smile barely reads on this rig, so the MPFB expression units go on as animatable shape keys
from bl_ext.user_default.mpfb.services.targetservice import TargetService
XU = "/root/.config/blender/5.2/extensions/user_default/mpfb/data/targets/expression/units/caucasian/"
for nm in ("Boy", "Mom", "Dad"):
    bd = [c for c in RIGS[nm].children if c.type == 'MESH' and c.name.endswith(".body")][0]
    for un in ("mouth-corner-puller", "mouth-upward-retraction", "eye-left-slit", "eye-right-slit", "mouth-open"):
        TargetService.load_target(bd, XU + un + ".target.gz", weight=0.0, name="x_" + un)
EG = bpy.data.node_groups.get("EnhancedEye")
for n in (EG.nodes if EG else []):
    if n.type == 'MATH' and abs(n.inputs[1].default_value - 0.92) < 1e-4: n.inputs[1].default_value = 0.96
# park everyone off stage (stage B keys them)
for i, (nm, r_) in enumerate(RIGS.items()):
    r_.location = (0, 0, 0)

# ================================================================== camera (keyed in stage B) + flash card
cd = bpy.data.cameras.new("CAM_Film"); CAM = bpy.data.objects.new("CAM_Film", cd); sc.collection.objects.link(CAM); sc.camera = CAM
cd.lens = 24; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.clip_start = 0.02; cd.clip_end = 300
cd.dof.use_dof = False
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -0.06))
FL = bpy.context.active_object; FL.name = "FlashCard"; FL.scale = (0.2, 0.2, 1); bpy.ops.object.transform_apply(scale=True)
FL.parent = CAM; FL.location = (0, 0, -0.05)
M_FLASH = mat("M_Flash", (1, 1, 1), rough=1.0, emit=((1.0, 0.92, 0.90), 0.0))
pf_ = M_FLASH.node_tree.nodes["Principled BSDF"]; pf_.inputs["Alpha"].default_value = 0.0
FL.data.materials.append(M_FLASH); FL.visible_shadow = False; to_col(FL, C_FX)

# ================================================================== the underwater grade: mist -> teal, mixed by a keyed factor
vl = sc.view_layers[0]; vl.use_pass_mist = True
w.mist_settings.start = 0.6; w.mist_settings.depth = 7.0; w.mist_settings.falloff = 'QUADRATIC'
cg = bpy.data.node_groups.new("Comp", "CompositorNodeTree"); sc.compositing_node_group = cg
cg.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
rl = cg.nodes.new("CompositorNodeRLayers"); go_ = cg.nodes.new("NodeGroupOutput")
mul = cg.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; mul.name = "UnderwaterAmt"
mul.inputs[1].default_value = 0.0
mx = cg.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'; mx.name = "UWMix"
mx.inputs["B"].default_value = (0.02, 0.42, 0.55, 1)
cg.links.new(rl.outputs["Mist"], mul.inputs[0]); cg.links.new(mul.outputs[0], mx.inputs["Factor"])
cg.links.new(rl.outputs["Image"], mx.inputs["A"]); cg.links.new(mx.outputs["Result"], go_.inputs[0])
sc.render.compositor_device = "CPU"
sc["COMP_OK"] = 1

sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = "//render/PoolDrainTrap_v005_####.png"
for o in bpy.data.objects:
    if o.type == 'MESH' and o.data.materials:
        pass
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("BUILD_OK", OUT, len(bpy.data.objects), "objects")
