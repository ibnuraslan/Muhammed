"""ToucanBeak v010 stage A (from scratch): sets, the ONE toucan, the ONE vet, props.
blender -b lib.blend --python 01_build.py -- <out.blend>
lib.blend comes from 00_extract_lib.py (CC-BY toucan, fig, sticks, plants, clinic props from v009).

JUNGLE (origin): a rainforest edge. The toucan stands on a branch (Perch) that grows out of a trunk, facing +Y.
  A fig hangs from a twig on an overhead branch in front of its beak.
CLINIC (x=+30): a bright wildlife-rescue clinic. The toucan stands on a padded T-perch on the exam table, facing -X.
  The vet stands behind the table (y=+0.45) facing -Y (the camera). A big wall display in the back wall is an
  OPENING into the VOID room behind the wall (the camera can push through it: no cut).
VOID (behind the clinic back wall, y>1.75): the clean sky-blue explainer room (scan data, rebuild, weight demo, printer).
"""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
exec(open(os.path.join(HERE, "lib_build.py")).read())
OUT = sys.argv[sys.argv.index("--") + 1]
random.seed(28)
O = bpy.data.objects
sc = bpy.context.scene
sc.render.fps = 60; sc.render.fps_base = 1.0
sc.frame_start, sc.frame_end = 1, 1932
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.frame_set(1)

def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_J, C_C, C_V, C_B, C_P = col("JUNGLE"), col("CLINIC"), col("VOID"), col("BIRD"), col("PROPS")
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)
def link_new(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)
    return o
def dup(src, name, c, linked=True):
    o = src.copy()
    if not linked and src.data: o.data = src.data.copy()
    o.name = name; c.objects.link(o); o.animation_data_clear(); return o

CX = 30.0                                   # clinic origin x
def put_new(c):
    """move the active object (just created by an operator) into collection c"""
    o = bpy.context.active_object; to_col(o, c); return o

# ================================================================== materials
def noise_mat(name, c1, c2, scale=20.0, rough=0.6, bump=0.2, detail=6.0, coat=0.0, dist=0.003):
    m = mat(name, c1, rough=rough, coat=coat)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
    if bump:
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = dist
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m

def tiles(name, c1, c2, mortar, scale=4.0):
    m = mat(name, c1, rough=0.45, coat=0.2)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = scale; br.offset = 0.0
    br.inputs["Color1"].default_value = (*c1, 1); br.inputs["Color2"].default_value = (*c2, 1); br.inputs["Mortar"].default_value = (*mortar, 1)
    br.inputs["Mortar Size"].default_value = 0.012; br.inputs["Brick Width"].default_value = 0.5; br.inputs["Row Height"].default_value = 0.5
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.3; bp.inputs["Distance"].default_value = 0.003
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m

def bark(name, c1, c2):
    m = mat(name, c1, rough=0.85)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (6, 6, 1.2)
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
    wv.inputs["Scale"].default_value = 3.0; wv.inputs["Distortion"].default_value = 9.0; wv.inputs["Detail"].default_value = 6.0
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 30.0
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'FLOAT'; mx.inputs["Factor"].default_value = 0.35
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], mx.inputs["A"]); nt.links.new(nz.outputs["Fac"], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; bp.inputs["Distance"].default_value = 0.01
    nt.links.new(mx.outputs["Result"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m

def emit_mat(name, col_, strength, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col_, 1); em.inputs["Strength"].default_value = strength
    if alpha < 1.0:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs["Fac"].default_value = alpha
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    else:
        nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m

def gradient_emit(name, c_low, c_high, z0, z1, strength=1.0):
    """sky-blue explainer backdrop: emission colour by world height"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    gm = nt.nodes.new("ShaderNodeNewGeometry")
    sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(gm.outputs["Position"], sp.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = z0; mr.inputs["From Max"].default_value = z1
    nt.links.new(sp.outputs["Z"], mr.inputs["Value"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c_low, 1); cr.color_ramp.elements[1].color = (*c_high, 1)
    nt.links.new(mr.outputs["Result"], cr.inputs["Fac"])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength
    nt.links.new(cr.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m

def holo(name, col_, alpha=0.55, strength=2.0):
    """scan-data hologram: fresnel-rimmed emissive see-through"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = 'MULTIPLY_ADD'; mm.inputs[1].default_value = 0.6; mm.inputs[2].default_value = 1 - alpha
    nt.links.new(lw.outputs["Facing"], mm.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col_, 1); em.inputs["Strength"].default_value = strength
    pr = nt.nodes.new("ShaderNodeBsdfPrincipled"); pr.inputs["Base Color"].default_value = (*col_, 1); pr.inputs["Roughness"].default_value = 0.3
    ad = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(em.outputs[0], ad.inputs[0]); nt.links.new(pr.outputs[0], ad.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mm.outputs[0], mx.inputs["Fac"]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(ad.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m

M_BARK = bark("M_Bark", (0.10, 0.06, 0.035), (0.30, 0.20, 0.11))
M_MOSS = noise_mat("M_Moss", (0.05, 0.22, 0.02), (0.20, 0.45, 0.04), scale=40, rough=0.9, bump=0.5)
M_WALL = noise_mat("M_ClinicWall", (0.85, 0.52, 0.04), (0.95, 0.62, 0.08), scale=6, rough=0.8, bump=0.05)       # warm saffron walls
M_WALL2 = noise_mat("M_ClinicWall2", (0.005, 0.16, 0.09), (0.01, 0.21, 0.12), scale=6, rough=0.8, bump=0.05)     # deep emerald back wall
M_FLOOR = tiles("M_ClinicFloor", (0.80, 0.80, 0.78), (0.70, 0.72, 0.72), (0.35, 0.35, 0.36), scale=2.5)
M_CEIL = mat("M_Ceiling", (0.92, 0.92, 0.90), rough=0.9)
M_STEEL = mat("M_SteelTable", (0.80, 0.82, 0.85), rough=0.25, metal=1.0)
M_PAD = fabric("M_Pad", (0.02, 0.10, 0.55), scale=600, bump=0.3)                          # royal blue padded mat
M_WOOD = mat("M_PerchWood", (0.33, 0.16, 0.06), rough=0.55, coat=0.2)
M_BEZEL = mat("M_Bezel", (0.015, 0.015, 0.02), rough=0.25, coat=0.6)
M_GLOVE = mat("M_Glove", (0.18, 0.05, 0.55), rough=0.35, sss=0.0)                          # purple nitrile
M_PLASTIC_O = mat("M_ScannerOrange", (0.95, 0.30, 0.02), rough=0.35, coat=0.3)
M_PLASTIC_D = mat("M_ScannerDark", (0.55, 0.57, 0.60), rough=0.4)          # light grey handle (reads against his navy shirt)
M_LENS = mat("M_ScannerLens", (0.02, 0.02, 0.05), rough=0.05, coat=1.0)
M_LASER = emit_mat("M_Laser", (1.0, 0.03, 0.02), 12.0, alpha=0.35)
M_LASERLINE = emit_mat("M_LaserLine", (1.0, 0.05, 0.03), 25.0)
M_GLUE = mat("M_Glue", (0.95, 0.92, 0.70), rough=0.05, coat=1.0)
M_BRASS = mat("M_Brass", (0.95, 0.62, 0.20), rough=0.25, metal=1.0)
M_BED = noise_mat("M_PrintBed", (0.02, 0.02, 0.025), (0.06, 0.06, 0.07), scale=200, rough=0.35, bump=0.1)
M_GANTRY = mat("M_Gantry", (0.85, 0.15, 0.05), rough=0.35, metal=0.3, coat=0.3)
M_VOIDBG = gradient_emit("M_VoidSky", (0.0, 0.18, 0.80), (0.02, 0.55, 1.0), 0.2, 3.6, strength=0.85)
M_VOIDFLOOR = mat("M_VoidFloor", (0.08, 0.40, 0.85), rough=0.35, coat=0.3)
M_HOLO_C = holo("M_HoloCyan", (0.0, 0.35, 1.0), alpha=0.6, strength=0.7)
M_WIRE = emit_mat("M_HoloWire", (0.2, 0.9, 1.0), 6.0)
M_CAD = mat("M_CADNew", (0.95, 0.95, 0.98), rough=0.3, coat=0.5)
M_CADEDGE = emit_mat("M_CADEdge", (0.1, 1.0, 0.6), 15.0)
M_HEAVY = mat("M_HeavyBeak", (0.10, 0.10, 0.11), rough=0.3, metal=1.0)
M_ARROW = mat("M_ArrowRed", (0.85, 0.02, 0.01), rough=0.35, coat=0.5, emit=((0.85, 0.02, 0.01), 0.6))
M_LATTICE = mat("M_Lattice", (0.98, 0.80, 0.10), rough=0.4, coat=0.2)
M_SIGN = mat("M_SignBoard", (0.97, 0.97, 0.95), rough=0.5)
for m_ in bpy.data.materials: m_.use_fake_user = True      # MPFB purges unused materials while building the vet

# ================================================================== world: forest HDRI (packed in lib)
w = bpy.data.worlds.get("World") or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
nt = w.node_tree
for n in list(nt.nodes):
    if n.type != 'OUTPUT_WORLD': nt.nodes.remove(n)
envt = nt.nodes.new("ShaderNodeTexEnvironment"); envt.image = bpy.data.images["forest_slope_1k.hdr"]
mp = nt.nodes.new("ShaderNodeMapping"); tcw = nt.nodes.new("ShaderNodeTexCoord"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(200))
nt.links.new(tcw.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], envt.inputs["Vector"])
bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = 1.5
nt.links.new(envt.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs[0], nt.nodes["World Output"].inputs["Surface"])

# ================================================================== the toucan (ONE bird, all film)
RIG = O["ToucanRig"]; to_col(RIG, C_B)
for c in RIG.children: to_col(c, C_B)
BODY = O["Toucan_body"]; UP = O["Toucan_beak_upper"]; LO = O["Toucan_beak_lower"]; BRK = O["Toucan_beak_upper_broken"]
RIG.location = (0.05, -0.035, 1.6804); RIG.rotation_mode = 'XYZ'; RIG.rotation_euler = (0, 0, 0)
# feathers: the bib gets real feather texture variation (fault 2: flat yellow blob)
fm = bpy.data.materials["Toucan_feathers"]
_p = [n for n in fm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; _bc = _p.inputs["Base Color"]
if _bc.is_linked:
    _src = _bc.links[0].from_socket; _nt = fm.node_tree
    _tc = _nt.nodes.new("ShaderNodeTexCoord"); _nz = _nt.nodes.new("ShaderNodeTexNoise"); _nz.inputs["Scale"].default_value = 260.0
    _nz.inputs["Detail"].default_value = 3.0
    _vr = _nt.nodes.new("ShaderNodeTexVoronoi"); _vr.inputs["Scale"].default_value = 420.0
    _nt.links.new(_tc.outputs["Object"], _nz.inputs["Vector"]); _nt.links.new(_tc.outputs["Object"], _vr.inputs["Vector"])
    _mm = _nt.nodes.new("ShaderNodeMath"); _mm.operation = 'MULTIPLY'
    _nt.links.new(_nz.outputs["Fac"], _mm.inputs[0]); _nt.links.new(_vr.outputs["Distance"], _mm.inputs[1])
    _cr = _nt.nodes.new("ShaderNodeValToRGB"); _cr.color_ramp.elements[0].color = (0.62, 0.55, 0.45, 1); _cr.color_ramp.elements[1].position = 0.35
    _cr.color_ramp.elements[1].color = (1.15, 1.10, 1.0, 1); _nt.links.new(_mm.outputs[0], _cr.inputs["Fac"])
    _mx = _nt.nodes.new("ShaderNodeMix"); _mx.data_type = 'RGBA'; _mx.blend_type = 'MULTIPLY'; _mx.inputs["Factor"].default_value = 1.0
    _nt.links.new(_src, _mx.inputs["A"]); _nt.links.new(_cr.outputs["Color"], _mx.inputs["B"]); _nt.links.new(_mx.outputs["Result"], _bc)
    print("FEATHER variation added")
# beak axis in rig space (head bone -> jaw tail)
AX = (Vector((0, 0.187, 0.201)) - Vector((0, 0.051, 0.246))).normalized()
FRACT = 0.029                                # prosthetic starts here along AX (stump ends at 0.032: a 3 mm sleeve)

# ---- the prosthetic: the distal part of the upper beak, a hollow printed shell (same shape: one model)
def rig_space_copy(src, name):
    me = src.data.copy(); me.name = name
    o = bpy.data.objects.new(name, me); C_P.objects.link(o)
    M = RIG.matrix_world.inverted() @ src.matrix_world
    me.transform(M); o.matrix_world = RIG.matrix_world.copy()
    return o
PROS = rig_space_copy(UP, "Prosthetic_beak")
bm = bmesh.new(); bm.from_mesh(PROS.data)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=AX * FRACT, plane_no=AX, clear_inner=True)
bm.to_mesh(PROS.data); bm.free()
so = PROS.modifiers.new("shell", 'SOLIDIFY'); so.thickness = 0.0012; so.offset = -1.0; so.use_rim = True
# colour: the real beak texture (it is printed and painted to match), a little glossier = new
pm = bpy.data.materials["Ramphastos_model"].copy(); pm.name = "M_ProstheticBeak"
for n in pm.node_tree.nodes:
    if n.type == 'BSDF_PRINCIPLED':
        n.inputs["Coat Weight"].default_value = 0.5; n.inputs["Coat Roughness"].default_value = 0.15
PROS.data.materials.clear(); PROS.data.materials.append(pm)
# keep the mesh in rig space but give it an origin at the fracture centre (for clean hand holding)
vs = [v.co for v in PROS.data.vertices]; cen = sum(vs, Vector()) / len(vs)
PROS.data.transform(Matrix.Translation(-cen)); PROS.matrix_world = RIG.matrix_world @ Matrix.Translation(cen)
PROS["fit_offset"] = list(cen)              # rig-space location when fitted (rest)
print("PROS centre (rig space)", cen, "verts", len(vs))

TIP = PROS.copy(); TIP.data = PROS.data.copy(); TIP.name = "Beak_tip_broken"; C_B.objects.link(TIP)
TIP.data.materials.clear(); TIP.data.materials.append(bpy.data.materials["Ramphastos_model"]); TIP.modifiers["shell"].thickness = 0.0035
# ---- glue bead (a thin ring around the seam) and pin
bm = bmesh.new()
seam_pts = []
for v in UP.data.vertices:
    p = RIG.matrix_world.inverted() @ UP.matrix_world @ v.co
    if abs(p.dot(AX) - 0.031) < 0.0025: seam_pts.append(p)
sc_c = sum(seam_pts, Vector()) / len(seam_pts)
print("seam centre", sc_c, len(seam_pts))
GLUE_C = sc_c

bpy.data.objects.remove(O["Beak_tip_piece"], do_unlink=True)     # the v009 tip piece (unused; it was a second beak beside the bird)
# ================================================================== JUNGLE set
for o in list(O):
    if o.name.startswith("Plant_") or o.name in ("monstera", "plant2", "plant3", "Ground", "Perch", "Fig", "Fig_twig", "Strike_stick"):
        to_col(o, C_J)
GROUND = O["Ground"]
PERCH = O["Perch"]
PERCH.data.transform(PERCH.matrix_world.inverted() @ Matrix.Translation((0.05, 0, 0)) @ Matrix.Diagonal((0.62, 1, 1, 1)) @ Matrix.Translation((-0.05, 0, 0)) @ PERCH.matrix_world)
def bvh_of(obj):
    dg = bpy.context.evaluated_depsgraph_get(); e = obj.evaluated_get(dg); me = e.to_mesh(); Mw = obj.matrix_world
    b = BVHTree.FromPolygons([Mw @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); e.to_mesh_clear(); return b
bpy.context.view_layer.update()
# feet: the perch top straight under the rig origin column (perch runs along X at y~0); body verts near it = the toes
PB_BVH = bvh_of(PERCH)
GRIP_Y = -0.06                              # the toes sit on the perch here (probed: perch top 1.677 at y=-0.06)
hit = PB_BVH.ray_cast(Vector((RIG.location.x, GRIP_Y, 3.0)), Vector((0, 0, -1)), 5.0)
PERCH_TOP = hit[0].z
bw = [BODY.matrix_world @ v.co for v in BODY.data.vertices]
near = [p for p in bw if PB_BVH.find_nearest(p)[3] < 0.012]
print("TOES near perch", len(near), "perch top", PERCH_TOP, "toe centre", (sum(near, Vector()) / len(near)) if near else None)
fc = Vector((RIG.location.x, GRIP_Y, PERCH_TOP))
RIG_OFF = Vector(RIG.location) - fc        # rig origin relative to the grip point (rig yaw 0)
print("RIG_OFF", RIG_OFF)

# the trunk the perch grows from, and an overhead branch holding the fig twig
pb_ = [PERCH.matrix_world @ v.co for v in PERCH.data.vertices]
px0 = min(p.x for p in pb_); px1 = max(p.x for p in pb_)
print("PERCH x range", px0, px1)
def trunk(name, base, top, r0, r1, c=C_J, m=M_BARK):
    d = Vector(top) - Vector(base); L = d.length
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r0, radius2=r1, depth=L, location=(Vector(base) + Vector(top)) / 2)
    o = put_new(c); o.name = name
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    o.data.materials.append(m); bpy.ops.object.shade_smooth()
    sd = o.modifiers.new("sd", 'SUBSURF'); sd.levels = 1; sd.render_levels = 1
    tex = bpy.data.textures.new(name + "_bumps", 'CLOUDS'); tex.noise_scale = 0.25
    dp = o.modifiers.new("knots", 'DISPLACE'); dp.texture = tex; dp.strength = r0 * 0.25; dp.texture_coords = 'LOCAL'
    return o
TRUNK = trunk("J_Trunk", (-1.9, -1.5, -0.1), (px0 + 0.12, -0.07, 1.60), 0.15, 0.05)     # the branch runs down-back out of frame (no trunk behind the bird)
# overhead branch: from the trunk out over the bird, the fig twig hangs from it in front of the beak
FIG_C = Vector((0.15, 0.175, 1.885))          # fig centre (the bird reaches it with a head turn to its left)
FIG_HANG = FIG_C + Vector((0, 0, 0.44 - 0.004 + 0.022))
_A = Vector((-1.5, -1.1, 3.7)); _H = FIG_HANG + Vector((0, 0, 0.028))
BR2 = trunk("J_Branch2", _A, _A + (_H - _A) * 1.05, 0.055, 0.026)     # ends just past the fig twig (never toward the camera)
# small leafy plants on the branch tips, mossy rings
for i, (p, s) in enumerate((((0.50, 0.40, 2.31), 0.35), ((px0 + 0.02, 0.0, 1.62), 0.0))):
    pass
TW = O["Fig_twig"]; FIG = O["Fig"]
tw = [TW.matrix_world @ v.co for v in TW.data.vertices]
tz1 = max(p.z for p in tw); tz0 = min(p.z for p in tw)
top_pts = [p for p in tw if p.z > tz1 - 0.01]; tcen = sum(top_pts, Vector()) / len(top_pts)
bot_pts = [p for p in tw if p.z < tz0 + 0.01]; bcen = sum(bot_pts, Vector()) / len(bot_pts)
print("TWIG top", tcen, "bot", bcen, "fig loc", FIG.matrix_world.translation, FIG.dimensions)
# fig pivot empty at the hang point; twig hangs straight down from it (shortened to 0.30 m), the fig at its tip
FPIV = bpy.data.objects.new("Fig_pivot", None); C_J.objects.link(FPIV); FPIV.location = FIG_HANG; FPIV.empty_display_size = 0.05
TW.data.transform(Matrix.Translation(-tcen))
TW.matrix_world = Matrix.Translation(FIG_HANG)
TW.scale = (0.35, 0.35, 0.44 / (tz1 - tz0))
TW.parent = FPIV; TW.matrix_parent_inverse = Matrix.Translation(-FIG_HANG)
fv = [FIG.matrix_world @ v.co for v in FIG.data.vertices]
fz1 = max(p.z for p in fv); ftop = [p for p in fv if p.z > fz1 - 0.004]; ftc = sum(ftop, Vector()) / len(ftop)
FIG.data.transform(Matrix.Translation(-ftc)); FIG.matrix_world = Matrix.Translation(FIG_HANG + Vector((0, 0, -0.44 + 0.004)))
FIG.parent = FPIV; FIG.matrix_parent_inverse = Matrix.Translation(-FIG_HANG)
print("FIG centre z", FIG_HANG.z - 0.44 - 0.022)
# the strike stick on a pivot high above (outside frame); it swings down in the plane x = bird x
STK = O["Strike_stick"]
sv = [STK.matrix_world @ v.co for v in STK.data.vertices]
sz1 = max(p.z for p in sv); sz0 = min(p.z for p in sv)
stop = [p for p in sv if p.z > sz1 - 0.02]; stc = sum(stop, Vector()) / len(stop)
STK.data.transform(Matrix.Translation(-stc)); STK.matrix_world = Matrix.Identity(4)
SPIV = bpy.data.objects.new("Stick_pivot", None); C_J.objects.link(SPIV)
SPIV.location = (0.05, 0.80, 3.55)
STK.parent = SPIV; STK.matrix_parent_inverse = Matrix.Identity(4); STK.location = (0, 0, 0)
STK["length"] = sz1 - sz0
STK.data.materials.clear(); STK.data.materials.append(M_BARK)
print("STICK length", sz1 - sz0)

# plants: background ring (x<-0.4 behind the bird as seen from +X), sides; nothing between the +X camera arc and the bird
plants = [o for o in O if o.users_collection and o.users_collection[0] == C_J and (o.name.startswith("Plant_") or o.name in ("monstera", "plant2", "plant3"))]
srcs = plants[:]
for o in srcs:
    o.hide_render = True; o.hide_viewport = True; o.location = (0, 0, -50)
rnd = random.Random(7)
spots = []
for i in range(34):
    while True:
        a = rnd.uniform(math.radians(95), math.radians(265)); r = rnd.uniform(0.9, 4.5)
        x, y = 0.05 + r * math.cos(a), r * math.sin(a)
        if x < -0.35 and all((Vector((x, y)) - Vector(s)).length > 0.55 for s in spots): break
    spots.append((x, y))
    src = srcs[i % len(srcs)]
    p = dup(src, "J_Plant_%02d" % i, C_J); p.hide_render = False; p.hide_viewport = False
    s = rnd.uniform(1.2, 2.6) * (1.0 if r > 1.6 else 0.8)
    p.scale = (s, s, s); p.rotation_euler = (0, 0, rnd.uniform(0, 6.28)); p.location = (x, y, 0.0)
# a few big leafy plants raised on mossy stumps behind the bird so the background at head height is green, not sky
for i, (x, y, z, s) in enumerate(((-1.4, 0.6, 1.0, 2.2), (-1.8, -0.9, 1.2, 2.6), (-2.6, 1.6, 1.5, 3.0), (-1.2, 2.2, 0.9, 2.0),
                                 (-2.2, -2.4, 1.4, 2.6), (-3.2, 0.0, 2.2, 3.4))):
    st = trunk("J_Stump_%d" % i, (x, y, -0.05), (x, y, z), 0.16, 0.12)
    p = dup(srcs[i % len(srcs)], "J_HighPlant_%d" % i, C_J); p.hide_render = False; p.hide_viewport = False
    p.scale = (s, s, s); p.location = (x, y, z - 0.05); p.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
for i, (x, y, r) in enumerate(((-2.6, -1.2, 0.30), (-3.6, 2.4, 0.38), (-4.4, -0.6, 0.45), (-1.9, 3.4, 0.25), (-5.0, 3.0, 0.5),
                              (2.0, 4.5, 0.35), (-0.5, 5.0, 0.4), (-0.8, -4.6, 0.4))):
    trunk("J_Tree_%d" % i, (x, y, -0.1), (x + 0.1, y, 9.0), r, r * 0.6)
for o in srcs:
    bpy.data.objects.remove(o, do_unlink=True)
# nothing leafy within reach of the bird's head and beak (no beak-through-leaves frames)
HEAD_J = Vector((0.10, 0.10, 1.92))
for o in [o for o in C_J.objects if o.name.startswith(("J_Plant_", "J_HighPlant_"))]:
    bpy.context.view_layer.update()
    vs_ = [o.matrix_world @ v.co for v in o.data.vertices[:]][::7]
    if min((p - HEAD_J).length for p in vs_) < 0.55:
        print("PLANT removed near the bird", o.name); bpy.data.objects.remove(o, do_unlink=True)

SUN = bpy.data.lights.new("J_Sun", 'SUN'); SUN.energy = 6.5; SUN.color = (1.0, 0.92, 0.78); SUN.angle = math.radians(3)
so_ = bpy.data.objects.new("J_Sun", SUN); C_J.objects.link(so_); so_.rotation_euler = (math.radians(40), math.radians(-25), math.radians(120))
FILL = bpy.data.lights.new("J_BirdKey", 'AREA'); FILL.energy = 140; FILL.size = 1.2; FILL.color = (1.0, 0.95, 0.88)
fo = bpy.data.objects.new("J_BirdKey", FILL); C_J.objects.link(fo); fo.location = (1.4, 0.9, 2.6)
fo.rotation_euler = (Vector((0.05, 0.1, 1.9)) - fo.location).to_track_quat('-Z', 'Y').to_euler()

# ================================================================== CLINIC set (x = 30)
def B(name, size, loc, m, bevel=0.004, c=C_C, rot=(0, 0, 0)):
    o = box(name, size, loc, m, bevel=bevel, rot=rot); to_col(o, c); return o
def CY(name, r, h, loc, m, rot=(0, 0, 0), c=C_C, verts=32, bevel=0.0):
    o = cyl(name, r, h, loc, m, rot=rot, verts=verts, bevel=bevel); to_col(o, c); return o
WY = 1.60      # back wall inner face
SCR = dict(x0=CX + 0.62, x1=CX + 1.86, z0=1.13, z1=1.83)       # the wall display opening
def wall_hole(name, y0, y1, xr, zr, hx, hz, m):
    parts = []
    for nm, x0, x1, z0, z1 in (("L", xr[0], hx[0], zr[0], zr[1]), ("R", hx[1], xr[1], zr[0], zr[1]),
                               ("T", hx[0], hx[1], hz[1], zr[1]), ("B", hx[0], hx[1], zr[0], hz[0])):
        parts.append(box(name + nm, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, bevel=0.0))
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name; to_col(o, C_C); return o
wall_hole("C_BackWall", WY, WY + 0.15, (CX - 3.0, CX + 3.0), (0.0, 3.0), (SCR["x0"], SCR["x1"]), (SCR["z0"], SCR["z1"]), M_WALL2)
B("C_Floor", (6.0, 5.0, 0.05), (CX, -0.85, -0.025), M_FLOOR, bevel=0.0)
B("C_Ceiling", (6.0, 5.0, 0.05), (CX, -0.85, 3.0), M_CEIL, bevel=0.0)
B("C_WallL", (0.1, 5.0, 3.0), (CX - 3.0, -0.85, 1.5), M_WALL, bevel=0.0)
B("C_WallR", (0.1, 5.0, 3.0), (CX + 3.0, -0.85, 1.5), M_WALL, bevel=0.0)
B("C_WallF", (6.0, 0.1, 3.0), (CX, -3.35, 1.5), M_WALL, bevel=0.0)
B("C_Skirt", (6.0, 0.02, 0.10), (CX, WY - 0.01, 0.05), M_CEIL, bevel=0.002)
# the wall display: a black glossy bezel around the opening; a thin glass sheen over it (the camera passes through)
bz = 0.035
for nm, sz, lc in (("L", (bz, 0.03, SCR["z1"] - SCR["z0"] + 2 * bz), (SCR["x0"] - bz / 2, WY - 0.015, (SCR["z0"] + SCR["z1"]) / 2)),
                   ("R", (bz, 0.03, SCR["z1"] - SCR["z0"] + 2 * bz), (SCR["x1"] + bz / 2, WY - 0.015, (SCR["z0"] + SCR["z1"]) / 2)),
                   ("T", (SCR["x1"] - SCR["x0"], 0.03, bz), ((SCR["x0"] + SCR["x1"]) / 2, WY - 0.015, SCR["z1"] + bz / 2)),
                   ("B", (SCR["x1"] - SCR["x0"], 0.03, bz), ((SCR["x0"] + SCR["x1"]) / 2, WY - 0.015, SCR["z0"] - bz / 2))):
    B("C_Bezel" + nm, sz, lc, M_BEZEL, bevel=0.004)
# desk under the display (lib), mouse
DESK = O["desk"]; to_col(DESK, C_C); DESK.location = (CX + 1.24, WY - 0.42, 0.0); DESK.rotation_euler = (0, 0, math.radians(90))
for n in ("Monitor",):
    bpy.data.objects.remove(O[n], do_unlink=True)
MOUSE = O["Mouse"]; to_col(MOUSE, C_C)
CHAIR = O["chair"]; to_col(CHAIR, C_C); CHAIR.location = (CX + 1.55, WY - 1.05, 0.0); CHAIR.rotation_euler = (0, 0, math.radians(200))
CAB = O["cabinet"]; to_col(CAB, C_C); CAB.location = (CX - 2.35, WY - 0.32, 0.0); CAB.rotation_euler = (0, 0, 0)
CAB2 = O["cabinet2"]; to_col(CAB2, C_C); CAB2.location = (CX - 2.95 + 0.33, WY - 1.6, 0.0); CAB2.rotation_euler = (0, 0, math.radians(-90))
for n in ("Shelf_0", "Supplies_0_0", "Supplies_0_1", "Supplies_0_2"):
    bpy.data.objects.remove(O[n], do_unlink=True)
PL = O["Clinic_plant"]; to_col(PL, C_C); PL.location = (CX + 2.55, WY - 0.45, 0.0)
DPL = O["Desk_plant"]; to_col(DPL, C_C)
LAMP = O["Exam_lamp"]; to_col(LAMP, C_C)


# exam table: steel top + blue pad, 4 legs; the T-perch stand on it
TT = 0.80
TABLE_C = Vector((CX - 0.05, -0.02, TT))
B("C_TableTop", (1.10, 0.56, 0.035), (TABLE_C.x, TABLE_C.y, TT - 0.0175), M_STEEL, bevel=0.006)
B("C_TablePad", (0.70, 0.42, 0.02), (TABLE_C.x + 0.05, TABLE_C.y, TT + 0.01), M_PAD, bevel=0.008)
for i, (dx, dy) in enumerate(((-0.5, -0.24), (0.5, -0.24), (-0.5, 0.24), (0.5, 0.24))):
    CY("C_TableLeg%d" % i, 0.02, TT - 0.035, (TABLE_C.x + dx, TABLE_C.y + dy, (TT - 0.035) / 2), M_STEEL)
B("C_TableShelf", (1.0, 0.5, 0.015), (TABLE_C.x, TABLE_C.y, 0.25), M_STEEL, bevel=0.003)
PADTOP = TT + 0.02
BAR_Z = PADTOP + 0.12; BAR_R = 0.016
BAR_X = CX - 0.10
CY("C_PerchBase", 0.075, 0.016, (BAR_X, 0.0, PADTOP + 0.008), M_WOOD, bevel=0.003)
CY("C_PerchPost", 0.012, BAR_Z - PADTOP - 0.008, (BAR_X, 0.0, PADTOP + 0.008 + (BAR_Z - PADTOP - 0.008) / 2), M_WOOD)
CY("C_PerchBar", BAR_R, 0.22, (BAR_X, 0.0, BAR_Z), M_WOOD, rot=(math.radians(90), 0, 0))
# the bird in the clinic: yaw +90 (beak to -X); grip point = bar top
CLIN_GRIP = Vector((BAR_X, 0.0, BAR_Z + BAR_R))
Rz = Matrix.Rotation(math.radians(-90), 3, 'Z')     # beak to +X (the camera sees its left side)
CLIN_RIG = CLIN_GRIP + Rz @ RIG_OFF
JUNG_RIG = Vector(RIG.location)
print("CLIN_RIG", CLIN_RIG)
# glue/pin tray on the table (left of the bird as seen from camera = -X side), syringe and tweezers rest on it
TRAY = B("C_Tray", (0.20, 0.13, 0.012), (CX + 0.40, 0.08, TT + 0.006), M_STEEL, bevel=0.004)
SYR = O["Glue_syringe"]; to_col(SYR, C_P)
TWZ = O["Tweezers"]; to_col(TWZ, C_P)
PIN = O["Pin"]; to_col(PIN, C_P)
for o in (SYR, TWZ, PIN):
    o.parent = None
    o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
    c_ = sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
    o.data.transform(Matrix.Translation(-c_)); o.location = c_
    want = 0 if o.name == "Tweezers" else 2           # long axis: X for the tweezers, Z for syringe and pin
    vs_ = [v.co for v in o.data.vertices]; ext = [max(v[i] for v in vs_) - min(v[i] for v in vs_) for i in range(3)]
    la = max(range(3), key=lambda i: ext[i])
    if la != want:
        src_ = Vector([1.0 if i == la else 0.0 for i in range(3)]); dst_ = Vector([1.0 if i == want else 0.0 for i in range(3)])
        o.data.transform(src_.rotation_difference(dst_).to_matrix().to_4x4())
    if o.name == "Tweezers":                          # thinnest axis up (lies flat)
        vs_ = [v.co for v in o.data.vertices]; ext = [max(v[i] for v in vs_) - min(v[i] for v in vs_) for i in range(3)]
        if ext[1] < ext[2]: o.data.transform(Matrix.Rotation(math.pi / 2, 4, 'X'))
    print("PROP", o.name, o.dimensions, "centre", c_)
# the logo sign on the back wall, left of the vet (DA KRAS FILMS, readable in the clinic wide)
logo = bpy.data.images.load(os.path.join(PKG, "..", "assets", "brand", "DaKrasFilms_logo_dark.png")); logo.name = "DaKrasFilms_logo_dark"
lw_, lh_ = logo.size
SIGN_W = 0.80; SIGN_H = SIGN_W * lh_ / lw_
B("C_SignBoard", (SIGN_W + 0.08, 0.02, SIGN_H + 0.08), (CX + 1.24, WY - 0.012, 2.27), M_SIGN, bevel=0.006)
bpy.ops.mesh.primitive_plane_add(size=1, location=(CX + 1.24, WY - 0.0235, 2.27), rotation=(math.radians(90), 0, 0))
lg = put_new(C_C); lg.name = "C_Logo"; lg.scale = (SIGN_W, SIGN_H, 1)
ml = bpy.data.materials.new("M_Logo"); ml.use_nodes = True; nt = ml.node_tree; p = nt.nodes["Principled BSDF"]
ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = logo
nt.links.new(ti.outputs["Color"], p.inputs["Base Color"]); nt.links.new(ti.outputs["Alpha"], p.inputs["Alpha"]); p.inputs["Roughness"].default_value = 0.5
lg.data.materials.append(ml)
print("LOGO size", lw_, lh_)
# clinic lights: ceiling panels (emissive) + area lights; window-like warm key
for i, (x, y) in enumerate(((CX - 0.6, -0.4), (CX + 0.9, -0.4), (CX - 0.6, -1.9), (CX + 0.9, -1.9))):
    B("C_Panel%d" % i, (1.0, 0.30, 0.02), (x, y, 2.985), emit_mat("M_Panel%d" % i, (1.0, 0.97, 0.92), 4.0), bevel=0.0)
    L = bpy.data.lights.new("C_Area%d" % i, 'AREA'); L.energy = 70; L.size = 1.0; L.shape = 'RECTANGLE'; L.size_y = 0.3
    lo = bpy.data.objects.new("C_Area%d" % i, L); C_C.objects.link(lo); lo.location = (x, y, 2.95)
K = bpy.data.lights.new("C_Key", 'AREA'); K.energy = 60; K.size = 1.0; K.color = (1.0, 0.93, 0.85)
ko = bpy.data.objects.new("C_Key", K); C_C.objects.link(ko); ko.location = (CX - 1.3, -1.4, 2.1)
ko.rotation_euler = (Vector((CX, 0.2, 1.3)) - ko.location).to_track_quat('-Z', 'Y').to_euler()

# ================================================================== the vet (ONE model): real MPFB garments, gloves
VET, VB = human("Vet", 1.0, 0.45, {"asian": 0.15, "caucasian": 0.25, "african": 0.60}, "short04/short04.mhclo",
                "middleage_african_male/middleage_african_male.mhmat", "eyebrow001/eyebrow001.mhclo",
                height=0.55, weight=0.55, muscle=0.5,
                clothes=["male_casualsuit01/male_casualsuit01.mhclo", "shoes02/shoes02.mhclo"])
eye_fix(VET); eye_group_fix()
EG = bpy.data.node_groups.get("EnhancedEye")
for n in (EG.nodes if EG else []):
    if n.type == 'MATH' and abs(n.inputs[1].default_value - 0.92) < 1e-4: n.inputs[1].default_value = 0.96
for c in VET.children:
    if c.type == 'MESH' and any(k in c.name.lower() for k in ("short04", "eyebrow")):
        for m in c.data.materials: tint(m, (0.10, 0.08, 0.07))
    if c.type == 'MESH' and "teeth" in c.name:
        for m in c.data.materials: tint(m, (1.5, 1.45, 1.4))
# purple nitrile gloves: the hand faces of the body get the glove material (no separate glove mesh)
idx2name = {vg.index: vg.name for vg in VB.vertex_groups if vg.name in bone_names(VET)}
VB.data.materials.append(M_GLOVE); gi = len(VB.data.materials) - 1
hand_v = set()
for v in VB.data.vertices:
    bn = dom_bone(((g.group, g.weight) for g in v.groups), idx2name)
    if in_region(bn, HANDS) and not (bn or "").startswith("wrist"): hand_v.add(v.index)
    elif bn and bn.startswith("wrist"):
        # the wrist bone also skins the lower palm: glove up to the wrist crease
        hand_v.add(v.index)
ng = 0
for p in VB.data.polygons:
    if all(i in hand_v for i in p.vertices): p.material_index = gi; ng += 1
print("GLOVE faces", ng)
for c in VET.children:
    if c.type == 'MESH' and ("casualsuit" in c.name or "shoes" in c.name):
        so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
        i = c.modifiers.find("solid")
        while i > c.modifiers.find("Armature") + 1:
            c.modifiers.move(i, i - 1); i -= 1
        if "casualsuit" in c.name: c.name = "Vet.clothes"
for c in VET.children: to_col(c, C_C)
to_col(VET, C_C)

# ================================================================== the handheld 3D scanner (one prop)
def scanner():
    parts = []
    parts.append(box("Scn_head", (0.11, 0.06, 0.07), (0, 0, 0.0), M_PLASTIC_O, bevel=0.012))
    parts.append(cyl("Scn_grip", 0.016, 0.11, (0, 0.0, -0.075), M_PLASTIC_D, bevel=0.004))
    parts.append(box("Scn_face", (0.09, 0.006, 0.05), (0, -0.031, 0.004), M_LENS, bevel=0.003))
    parts.append(cyl("Scn_lens1", 0.009, 0.006, (-0.028, -0.034, 0.004), M_LASERLINE, rot=(math.radians(90), 0, 0)))
    parts.append(cyl("Scn_lens2", 0.011, 0.006, (0.028, -0.034, 0.004), M_LENS, rot=(math.radians(90), 0, 0)))
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join()
    o = bpy.context.active_object; o.name = "Scanner"; to_col(o, C_P); return o
SCN = scanner()
# laser fan: a thin triangle from the scanner face, and a bright line where it lands (both scanner children)
bm = bmesh.new()
v0 = bm.verts.new((-0.028, -0.035, 0.004)); v1 = bm.verts.new((-0.05, -0.20, 0.03)); v2 = bm.verts.new((-0.05, -0.20, -0.03))
bm.faces.new((v0, v1, v2)); me = bpy.data.meshes.new("LaserFan"); bm.to_mesh(me); bm.free()
FAN = bpy.data.objects.new("LaserFan", me); C_P.objects.link(FAN); FAN.parent = SCN; me.materials.append(M_LASER)

# ================================================================== VOID room (behind the clinic back wall)
VC = Vector((CX + 1.24, 3.6, 1.48))         # centre of the explainer content
B("V_Box_floor", (7.0, 8.0, 0.05), (VC.x, 5.7, 0.0), M_VOIDFLOOR, c=C_V, bevel=0.0)
for nm, sz, lc in (("back", (7.0, 0.05, 5.0), (VC.x, 9.7, 2.4)), ("left", (0.05, 8.0, 5.0), (VC.x - 3.5, 5.7, 2.4)),
                   ("right", (0.05, 8.0, 5.0), (VC.x + 3.5, 5.7, 2.4)), ("top", (7.0, 8.0, 0.05), (VC.x, 5.7, 4.9))):
    B("V_Box_" + nm, sz, lc, M_VOIDBG, c=C_V, bevel=0.0)
# soft explainer lights
for i, (dx, dy, dz, e) in enumerate(((-1.6, -0.9, 1.6, 350), (1.8, -0.6, 1.2, 250), (0.0, 1.6, 2.2, 200))):
    L = bpy.data.lights.new("V_Light%d" % i, 'AREA'); L.energy = e; L.size = 1.6; L.color = (1.0, 0.98, 0.95)
    lo = bpy.data.objects.new("V_Light%d" % i, L); C_V.objects.link(lo); lo.location = VC + Vector((dx, dy, dz))
    lo.rotation_euler = (VC - lo.location).to_track_quat('-Z', 'Y').to_euler()
S5 = 5.0     # explainer scale
BEAK_MID = Vector((0.0, 0.115, 0.24))      # rig-space middle of the beak
def holo_copy(src, name, material, scale=S5, wire=False):
    me = src.data.copy(); me.name = name
    M = RIG.matrix_world.inverted() @ src.matrix_world           # into rig space
    me.transform(M)
    o = bpy.data.objects.new(name, me); C_V.objects.link(o); o.scale = (scale,) * 3
    o.location = -BEAK_MID * scale          # centred on its root
    if material is not None:
        me.materials.clear(); me.materials.append(material)
    if wire:
        w_ = o.modifiers.new("wire", 'WIREFRAME'); w_.thickness = 0.0004; w_.use_replace = True
    return o
# 1) the scan: the broken stump + lower beak (cyan hologram + wire); 2) another toucan's whole beak (real colours)
SCAN_ROOT = bpy.data.objects.new("V_ScanRoot", None); C_V.objects.link(SCAN_ROOT); SCAN_ROOT.location = VC + Vector((0, 0, 0.28)); SCAN_ROOT.rotation_euler = (0, 0, math.radians(90))
REF_ROOT = bpy.data.objects.new("V_RefRoot", None); C_V.objects.link(REF_ROOT); REF_ROOT.location = VC + Vector((0, 0, -0.32)); REF_ROOT.rotation_euler = (0, 0, math.radians(90))
for o_, nm, m_ in ((BRK, "V_Scan_up", M_HOLO_C), (LO, "V_Scan_low", M_HOLO_C)):
    h = holo_copy(o_, nm, m_); h.parent = SCAN_ROOT
    hw = holo_copy(o_, nm + "_wire", M_WIRE, wire=True); hw.parent = SCAN_ROOT
for o_, nm in ((UP, "V_Ref_up"), (LO, "V_Ref_low")):
    h = holo_copy(o_, nm, None); h.parent = REF_ROOT
# 3) the rebuilt half (white CAD) grows out of the scanned stump: geometry clipped by the keyed empty V_GrowCtl
NEW = holo_copy(PROS, "V_NewHalf", M_CAD); NEW.parent = SCAN_ROOT
NEW.modifiers.clear()
GROW = bpy.data.objects.new("V_GrowCtl", None); C_V.objects.link(GROW); GROW.parent = SCAN_ROOT
def clip_gn(obj, ctl, axis, name):
    """delete the faces whose centre lies beyond the control empty along `axis` (object space); reads only the empty"""
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    ng.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; Lk = ng.links
    gi_ = N.new("NodeGroupInput"); go_ = N.new("NodeGroupOutput")
    oi = N.new("GeometryNodeObjectInfo"); oi.transform_space = 'RELATIVE'; oi.inputs["Object"].default_value = ctl
    pos = N.new("GeometryNodeInputPosition")
    d1 = N.new("ShaderNodeVectorMath"); d1.operation = 'DOT_PRODUCT'; d1.inputs[1].default_value = axis
    d2 = N.new("ShaderNodeVectorMath"); d2.operation = 'DOT_PRODUCT'; d2.inputs[1].default_value = axis
    Lk.new(pos.outputs[0], d1.inputs[0]); Lk.new(oi.outputs["Location"], d2.inputs[0])
    cmp = N.new("FunctionNodeCompare"); cmp.data_type = 'FLOAT'; cmp.operation = 'GREATER_THAN'
    Lk.new(d1.outputs["Value"], cmp.inputs[0]); Lk.new(d2.outputs["Value"], cmp.inputs[1])
    dl = N.new("GeometryNodeDeleteGeometry"); dl.domain = 'POINT'
    Lk.new(gi_.outputs[0], dl.inputs["Geometry"]); Lk.new(cmp.outputs[0], dl.inputs["Selection"])
    Lk.new(dl.outputs[0], go_.inputs[0])
    md = obj.modifiers.new(name, 'NODES'); md.node_group = ng
    return md
clip_gn(NEW, GROW, tuple(AX), "GN_Grow")
NEWW = NEW.copy(); NEWW.data = NEW.data; NEWW.name = "V_NewHalf_wire"; C_V.objects.link(NEWW)
NEWW.modifiers.clear(); clip_gn(NEWW, GROW, tuple(AX), "GN_Grow_w")
ww = NEWW.modifiers.new("wire", 'WIREFRAME'); ww.thickness = 0.0005; ww.use_replace = True
NEWW.data = NEW.data.copy(); NEWW.data.materials.clear(); NEWW.data.materials.append(M_CADEDGE)
NEWW.parent = SCAN_ROOT

# 4) the weight demo: a copy of the toucan (same model) on a perch, with a heavy dark metal beak
DEMO_ROOT = bpy.data.objects.new("V_DemoRoot", None); C_V.objects.link(DEMO_ROOT)
DEMO_ROOT.location = Vector((VC.x + 1.9, 4.6, 0.62)); DEMO_ROOT.scale = (S5 * 0.62,) * 3; DEMO_ROOT.rotation_euler = (0, 0, math.radians(-90))
DRIG = RIG.copy(); DRIG.data = RIG.data.copy(); DRIG.name = "V_DemoRig"; C_V.objects.link(DRIG); DRIG.animation_data_clear()
DRIG.parent = DEMO_ROOT; DRIG.matrix_parent_inverse = Matrix.Identity(4); DRIG.location = (0, 0, 0)
for c in RIG.children:
    if c.name in ("Toucan_beak_upper_broken",): continue
    cc = c.copy(); cc.name = "V_Demo_" + c.name.replace("Toucan_", ""); C_V.objects.link(cc); cc.parent = DRIG
    cc.matrix_parent_inverse = c.matrix_parent_inverse.copy()
    for md in cc.modifiers:
        if md.type == 'ARMATURE': md.object = DRIG
    if c.name == "Toucan_beak_upper":
        cc.data = c.data.copy(); cc.data.materials.clear(); cc.data.materials.append(M_HEAVY); cc.name = "V_Demo_beak_heavy"
DPERCH = dup(PERCH, "V_DemoPerch", C_V); DPERCH.parent = DEMO_ROOT
DPERCH.matrix_parent_inverse = Matrix.Identity(4)
DPERCH.location = Vector(PERCH.location) - JUNG_RIG + RIG_OFF * 0 - Vector((0, 0, 0))
DPERCH.location = Vector(PERCH.matrix_world.translation) - JUNG_RIG
# the red "pulls down" arrow (a 3D shape, no text)
bm = bmesh.new()
shaft = bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.012, radius2=0.012, depth=0.09)
bmesh.ops.translate(bm, verts=shaft["verts"], vec=(0, 0, 0.045))
head_ = bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.028, radius2=0.0, depth=0.05)
bmesh.ops.rotate(bm, verts=head_["verts"], cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi, 3, 'X'))
bmesh.ops.translate(bm, verts=head_["verts"], vec=(0, 0, -0.025))
me = bpy.data.meshes.new("V_Arrow"); bm.to_mesh(me); bm.free()
ARW = bpy.data.objects.new("V_Arrow", me); C_V.objects.link(ARW); me.materials.append(M_ARROW)
for p in me.polygons: p.use_smooth = True

# 5) the printer: bed, gantry, nozzle; the printed beak (prosthetic shape, base down) with a honeycomb inside
PR_ROOT = bpy.data.objects.new("V_PrintRoot", None); C_V.objects.link(PR_ROOT); PR_ROOT.location = Vector((VC.x + 0.2, 5.6, 0.0))
B("V_PrintBedBase", (1.3, 1.1, 0.30), PR_ROOT.location + Vector((0, 0, 0.15)), M_GANTRY, c=C_V, bevel=0.02)
B("V_PrintBed", (1.1, 0.9, 0.03), PR_ROOT.location + Vector((0, 0, 0.315)), M_BED, c=C_V, bevel=0.004)
BED_Z = PR_ROOT.location.z + 0.33
logo_w = bpy.data.images.load(os.path.join(PKG, "..", "assets", "brand", "DaKrasFilms_logo_white.png")); logo_w.name = "DaKrasFilms_logo_white"
bpy.ops.mesh.primitive_plane_add(size=1, location=PR_ROOT.location + Vector((0, -0.5515, 0.15)), rotation=(math.radians(90), 0, 0))
lg2 = put_new(C_V); lg2.name = "V_PrinterLogo"; lg2.scale = (0.56, 0.56 * logo_w.size[1] / logo_w.size[0], 1)
ml2 = bpy.data.materials.new("M_LogoWhite"); ml2.use_nodes = True; _nt = ml2.node_tree; _p = _nt.nodes["Principled BSDF"]
_ti = _nt.nodes.new("ShaderNodeTexImage"); _ti.image = logo_w
_nt.links.new(_ti.outputs["Color"], _p.inputs["Base Color"]); _nt.links.new(_ti.outputs["Alpha"], _p.inputs["Alpha"])
lg2.data.materials.append(ml2)
# printed beak: the prosthetic shape scaled x5, standing base down; shell + honeycomb; cut in half (cutaway, +Y half kept)
PB = holo_copy(PROS, "V_PrintBeak", pm); PB.modifiers.clear()
# orient: beak axis AX -> +Z (tip up), centre the base at the bed
q = AX.rotation_difference(Vector((0, 0, 1)))
PB.data.transform(q.to_matrix().to_4x4())
vv = [v.co for v in PB.data.vertices]; mn_z = min(v.z for v in vv)
cxy = sum((v for v in vv if v.z < mn_z + 0.004), Vector()) / max(1, len([v for v in vv if v.z < mn_z + 0.004]))
PB.data.transform(Matrix.Translation(Vector((-cxy.x, -cxy.y, -mn_z))))
PB.location = (PR_ROOT.location.x, PR_ROOT.location.y, BED_Z)
so = PB.modifiers.new("shell", 'SOLIDIFY'); so.thickness = 0.0015; so.offset = -1.0; so.use_rim = True
# cutaway: bisect at x=0 (object space) and keep x>0
bm = bmesh.new(); bm.from_mesh(PB.data)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True)
bm.to_mesh(PB.data); bm.free()
# honeycomb: hex tubes standing up inside the shell (inside test against the full beak shape)
full = holo_copy(PROS, "tmp_full", None, scale=1.0); full.modifiers.clear()
full.data.transform(q.to_matrix().to_4x4())
full.data.transform(Matrix.Translation(Vector((-cxy.x, -cxy.y, -mn_z))))
fb = BVHTree.FromPolygons([v.co for v in full.data.vertices], [p.vertices[:] for p in full.data.polygons])
def inside(p, margin):
    loc, nrm, idx, dist = fb.find_nearest(p)
    if loc is None or dist < margin: return False
    hit = lambda d_: fb.ray_cast(p, Vector(d_), 0.2)[0] is not None
    # the scanned mandible is open underneath: inside = walled to the side and above, and front or back
    return hit((1, 0, 0)) and hit((0, 0, 1)) and (hit((0, 1, 0)) or hit((0, -1, 0)))
hr = 0.0021; hh = 0.0026                    # cell radius, layer height (object space, before x5)
zmax = max(v.co.z for v in full.data.vertices)
bm = bmesh.new()
ncell = 0
for k in range(0, int(zmax / hh) + 1):
    z0 = k * hh; z1 = z0 + hh
    for i in range(-2, 14):
        for j in range(-10, 16):
            cx_ = i * hr * 1.5; cy_ = j * hr * math.sqrt(3) + (hr * math.sqrt(3) / 2 if i % 2 else 0)
            if cx_ < 0.0005: continue                  # the cutaway half only
            c3 = Vector((cx_, cy_, (z0 + z1) / 2))
            if not inside(c3, hr * 0.55): continue
            ring0 = [bm.verts.new((cx_ + hr * math.cos(a * math.pi / 3), cy_ + hr * math.sin(a * math.pi / 3), z0)) for a in range(6)]
            ring1 = [bm.verts.new((v.co.x, v.co.y, z1)) for v in ring0]
            for a in range(6):
                bm.faces.new((ring0[a], ring0[(a + 1) % 6], ring1[(a + 1) % 6], ring1[a]))
            ncell += 1
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
me = bpy.data.meshes.new("V_Honeycomb"); bm.to_mesh(me); bm.free()
HC = bpy.data.objects.new("V_Honeycomb", me); C_V.objects.link(HC); me.materials.append(M_LATTICE)
HC.location = PB.location; HC.scale = (S5,) * 3
so = HC.modifiers.new("wall", 'SOLIDIFY'); so.thickness = 0.0005; so.offset = 0.0
bpy.data.objects.remove(full, do_unlink=True)
print("HONEYCOMB cells", ncell)
for o_ in (PB, HC): o_.rotation_euler = (0, 0, math.radians(90))     # the cut face looks toward the room front (-Y)
# print growth: both clipped by V_PrintCtl (world z)
PCTL = bpy.data.objects.new("V_PrintCtl", None); C_V.objects.link(PCTL); PCTL.location = (PB.location.x, PB.location.y, BED_Z)
clip_gn(PB, PCTL, (0, 0, 1), "GN_Print"); clip_gn(HC, PCTL, (0, 0, 1), "GN_PrintHC")
PB.modifiers.move(PB.modifiers.find("GN_Print"), 0)
# the gantry: two red uprights + a cross bar carrying the nozzle head (brass nozzle from lib)
GX = PR_ROOT.location
B("V_UprightL", (0.06, 0.06, 1.0), GX + Vector((-0.62, 0.40, 0.80)), M_GANTRY, c=C_V, bevel=0.008)
B("V_UprightR", (0.06, 0.06, 1.0), GX + Vector((0.62, 0.40, 0.80)), M_GANTRY, c=C_V, bevel=0.008)
XBAR = B("V_CrossBar", (1.30, 0.05, 0.05), GX + Vector((0, 0.40, 0.90)), M_STEEL, c=C_V, bevel=0.006)
HEAD = B("V_PrintHead", (0.12, 0.12, 0.12), GX + Vector((0, 0.32, 0.88)), M_GANTRY, c=C_V, bevel=0.012)
NOZ = O["Nozzle"]; to_col(NOZ, C_V)
nv = [NOZ.matrix_world @ v.co for v in NOZ.data.vertices]; nc = sum(nv, Vector()) / len(nv); nzmin = min(p.z for p in nv)
NOZ.data.transform(NOZ.matrix_world.inverted() @ Matrix.Translation(-Vector((nc.x, nc.y, nzmin))) @ NOZ.matrix_world)
NOZ.matrix_world = Matrix.Identity(4); NOZ.scale = (1.4, 1.4, 1.4)
NOZ.parent = HEAD; NOZ.matrix_parent_inverse = Matrix.Identity(4); NOZ.location = (0, 0, -0.06 - 0.06 * 1.4)
print("NOZZLE dims", NOZ.dimensions)
# a glowing bead of fresh plastic at the nozzle tip
CY("V_Bead", 0.006, 0.006, (0, 0, 0), emit_mat("M_HotPlastic", (1.0, 0.55, 0.15), 8.0), c=C_V)
BEAD = O["V_Bead"]; BEAD.parent = NOZ; BEAD.location = (0, 0, -0.002)

# ================================================================== flash card (set switches happen inside a short flash)
bpy.ops.mesh.primitive_plane_add(size=1)
FL = put_new(C_P); FL.name = "FlashCard"; FL.scale = (2, 2, 1)
fmt = bpy.data.materials.new("M_Flash"); fmt.use_nodes = True; nt = fmt.node_tree
for n in list(nt.nodes):
    if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.93, 0.75, 1); em.inputs["Strength"].default_value = 3.0
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); mx.name = "FlashMix"; mx.inputs["Fac"].default_value = 0.0
nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
FL.data.materials.append(fmt)
FL.visible_shadow = False; FL.visible_diffuse = False; FL.visible_glossy = False; FL.visible_transmission = False

# ================================================================== camera
cd = bpy.data.cameras.new("CAM_Film"); cd.lens = 50; cd.clip_start = 0.01; cd.clip_end = 80; cd.dof.use_dof = False
cam = bpy.data.objects.new("CAM_Film", cd); sc.collection.objects.link(cam); sc.camera = cam
FL.parent = cam; FL.location = (0, 0, -0.03); FL.scale = (0.08, 0.08, 1)

# remember key numbers for stage B
sc["JUNG_RIG"] = list(JUNG_RIG); sc["CLIN_RIG"] = list(CLIN_RIG); sc["RIG_OFF"] = list(RIG_OFF)
sc["AX"] = list(AX); sc["GLUE_C"] = list(GLUE_C); sc["VC"] = list(VC); sc["BED_Z"] = BED_Z
sc["SCR"] = [SCR["x0"], SCR["x1"], SCR["z0"], SCR["z1"], WY]; sc["FIG_HANG"] = list(FIG_HANG)
for o in O:
    if o.type == 'MESH':
        for p in o.data.polygons: pass
for m_ in bpy.data.materials:
    if m_.name not in ("M_Glue",): m_.use_fake_user = False
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("BUILD_DONE", OUT)
