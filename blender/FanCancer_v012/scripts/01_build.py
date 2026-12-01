"""FanCancer v012 stage A (from scratch): the cast, the four sets and the props.
blender -b --python 01_build.py -- <polyhaven_dir> <out.blend>

Sets (far apart, each in its own collection; the ONE camera visits them, switching inside a mole or screen fill):
  RINK   (origin): ice (y < -1.80), dasher boards with ad panels (ice face y=-1.805), the team box floor z=0.15
                   (-1.70 < y < 0), the stands glass y=0 (kick wall to z=1.10, glass to z=2.75), the stands (tier 0
                   floor z=0.55 at 0.08 < y < 0.98, then +0.40 per 0.90 m), seats, back wall, roof lights.
  MACRO  (+60 x):  a real-scale skin cross-section, cut face y=0 seen from -Y, skin top z=0, the mole on top centre.
  CLINIC (+60 y):  a teal exam room, exam table (long axis X, top z=0.80, -0.32 < y < 0.32).
  HOME   (-60 x):  her living room.
Cast (ONE model each, all MakeHuman CC0 assets via MPFB2, real garments with thickness):
  Woman (the fan), Man (the equipment manager), Doctor, PlayerBlue, PlayerRed, three spectators."""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "lib_build.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
PH, OUT = a[0], a[1]
PKG = os.path.dirname(HERE); TEX = os.path.join(PKG, "assets/tex")
random.seed(30)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 60
sc.frame_start, sc.frame_end = 1, 2120
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
MX, CX, HX = Vector((60, 0, 0)), Vector((0, 60, 0)), Vector((-60, 0, 0))
def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_RINK, C_MACRO, C_CLINIC, C_HOME, C_CAST = col("RINK"), col("MACRO"), col("CLINIC"), col("HOME"), col("CAST")
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)
def put(o, c):
    to_col(o, c); return o

# ================================================================== cast
def dress(rig, texname, keys=("clothes",)):
    img = bpy.data.images.load(os.path.join(TEX, texname + ".png")); img.name = texname
    for c in rig.children:
        if c.type != 'MESH': continue
        if any(k in c.name for k in ("casualsuit",)):
            for m in c.data.materials:
                for nd in m.node_tree.nodes:
                    if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower(): nd.image = img
                    if nd.type == 'NORMAL_MAP': nd.inputs["Strength"].default_value = 0.4
            c.name = rig.name + ".clothes"
    # solid garments: thickness, no open paper edges, nothing hollow
    for c in rig.children:
        if c.type == 'MESH' and ("clothes" in c.name or "shoes" in c.name):
            so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
            i = c.modifiers.find("solid")
            while i > c.modifiers.find("Armature") + 1:
                c.modifiers.move(i, i - 1); i -= 1

def tint_children(rig, keys, mult):
    for c in rig.children:
        if c.type == 'MESH' and any(k in c.name.lower() for k in keys):
            for m in c.data.materials: tint(m, mult)

def iris(rig, major, minor):
    for m in [m for c in rig.children if c.type == 'MESH' and "high-poly" in c.name for m in c.data.materials]:
        for n in m.node_tree.nodes:
            if n.type == 'GROUP' and "IrisMajorColor" in n.inputs:
                n.inputs["IrisMajorColor"].default_value = (*major, 1); n.inputs["IrisMinorColor"].default_value = (*minor, 1)

CAST = [
    # name, gender, age, race, hair, skin, brow, height, weight, muscle, clothes, tex, hair tint
    ("Woman", 0.0, 0.5, {"asian": 0.55, "caucasian": 0.25, "african": 0.20}, "braid01", "young_asian_female", "eyebrow010",
     0.62, 0.45, 0.4, ["female_casualsuit01", "shoes06"], "fan_tee", (0.20, 0.11, 0.06)),
    ("Man", 1.0, 0.62, {"asian": 0.05, "caucasian": 0.75, "african": 0.20}, "short02", "young_caucasian_male", "eyebrow001",
     0.55, 0.6, 0.5, ["male_casualsuit05", "shoes02"], "man_jacket", (0.30, 0.18, 0.10)),
    ("Doctor", 0.0, 0.78, {"asian": 0.05, "caucasian": 0.10, "african": 0.85}, "afro01", "middleage_african_female", "eyebrow007",
     0.55, 0.55, 0.45, ["female_casualsuit01", "shoes05"], "doctor_scrubs", (0.25, 0.15, 0.10)),
    ("PlayerBlue", 1.0, 0.45, {"asian": 0.05, "caucasian": 0.25, "african": 0.70}, "short04", "young_african_male", "eyebrow004",
     0.62, 0.5, 0.75, ["male_casualsuit02", "shoes04"], "player_blue", (0.12, 0.08, 0.05)),
    ("PlayerRed", 1.0, 0.48, {"asian": 0.35, "caucasian": 0.60, "african": 0.05}, "short01", "young_caucasian_male2", "eyebrow002",
     0.6, 0.5, 0.7, ["male_casualsuit02", "shoes04"], "player_red", (0.45, 0.25, 0.10)),
    ("SpecA", 1.0, 0.75, {"asian": 0.05, "caucasian": 0.85, "african": 0.10}, "short03", "middleage_caucasian_male", "eyebrow005",
     0.5, 0.7, 0.5, ["male_casualsuit04", "shoes03"], "spec_orange", (0.35, 0.30, 0.28)),
    ("SpecB", 1.0, 0.5, {"asian": 0.10, "caucasian": 0.20, "african": 0.70}, "short01", "young_african_male", "eyebrow003",
     0.55, 0.5, 0.5, ["male_casualsuit02", "shoes01"], "spec_purple", (0.10, 0.07, 0.05)),
    ("SpecC", 0.0, 0.55, {"asian": 0.10, "caucasian": 0.80, "african": 0.10}, "ponytail01", "young_caucasian_female", "eyebrow011",
     0.5, 0.5, 0.4, ["female_casualsuit01", "shoes06"], "spec_magenta", (0.55, 0.30, 0.12)),
]
RIGS = {}
for (nm, g, age, race, hair, skin, brow, hgt, wgt, mus, clothes, tex, htint) in CAST:
    rig, body = human(nm, g, age, race, "%s/%s.mhclo" % (hair, hair), "%s/%s.mhmat" % (skin, skin), "%s/%s.mhclo" % (brow, brow),
                      height=hgt, weight=wgt, muscle=mus, clothes=["%s/%s.mhclo" % (c, c) for c in clothes])
    eye_fix(rig); dress(rig, tex)
    tint_children(rig, (hair, "eyebrow"), htint)
    tint_children(rig, ("teeth",), (1.5, 1.45, 1.4))
    iris(rig, (0.13, 0.07, 0.03), (0.05, 0.025, 0.01))
    for c in rig.children: to_col(c, C_CAST)
    to_col(rig, C_CAST)
    if nm.startswith("Spec"):
        for c in rig.children:
            for m in getattr(c, "modifiers", []):
                if m.type == 'SUBSURF': m.render_levels = 0
    RIGS[nm] = rig
eye_group_fix()
# her braid01 fringe: cut the strands that hang in front of the eyes (faces must read, LESSONS 2.10)
wh = [c for c in RIGS["Woman"].children if c.type == 'MESH' and "braid01" in c.name][0]
eyz = RIGS["Woman"].data.bones["eye.L"].head_local
bm = bmesh.new(); bm.from_mesh(wh.data)
kill = [v for v in bm.verts if v.co.y < eyz.y + 0.04 and eyz.z - 0.03 < v.co.z < eyz.z + 0.018 and abs(v.co.x) < 0.075]
bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(wh.data); bm.free(); print("FRINGE cut", len(kill))
EG = bpy.data.node_groups.get("EnhancedEye")
for n in (EG.nodes if EG else []):
    if n.type == 'MATH' and abs(n.inputs[1].default_value - 0.92) < 1e-4: n.inputs[1].default_value = 0.96
# warm, saturated skin
for nm, mult in (("Woman", (0.95, 0.72, 0.55)), ("Man", (0.95, 0.70, 0.56)), ("Doctor", (0.9, 0.62, 0.48)),
                 ("PlayerBlue", (0.9, 0.62, 0.48)), ("PlayerRed", (0.95, 0.72, 0.58))):
    for c in RIGS[nm].children:
        if c.type == 'MESH' and c.name.endswith(".body"):
            for m in c.data.materials: tint(m, mult)

# ================================================================== materials
def noisy(name, c1, c2, scale=40.0, rough=0.8, bump=0.1, coat=0.0):
    m = mat(name, c1, rough=rough, coat=coat)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 5.0
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
    if bump:
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.002
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m

def img_mat(name, path, rough=0.5, emit=0.0, coat=0.0):
    m = mat(name, (1, 1, 1), rough=rough, coat=coat); nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    ti = nt.nodes.new("ShaderNodeTexImage"); im = bpy.data.images.load(path); ti.image = im; im.name = os.path.basename(path)
    nt.links.new(ti.outputs["Color"], p.inputs["Base Color"])
    if emit:
        nt.links.new(ti.outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = emit
    return m

def thin_glass(name, tint=(0.84, 0.94, 1.0), refl=0.012):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (*tint, 1)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.03
    fr = nt.nodes.new("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.5
    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = refl / 0.04
    nt.links.new(fr.outputs[0], mm.inputs[0])
    mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(mm.outputs[0], mx.inputs["Fac"])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m

def emis(name, colr, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*colr, 1); e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"]); return m

def plane(name, w, h, loc, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = (w, h, 1); bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(material); return o

def area(name, colr, energy, size, loc, rot, c, shape='RECTANGLE', size_y=None):
    L = bpy.data.lights.new(name, 'AREA'); L.energy = energy; L.color = colr; L.shape = shape; L.size = size
    if size_y: L.size_y = size_y
    o = bpy.data.objects.new(name, L); c.objects.link(o); o.location = loc; o.rotation_euler = rot
    return o

def pointlight(name, colr, energy, loc, c, radius=0.1):
    L = bpy.data.lights.new(name, 'POINT'); L.energy = energy; L.color = colr; L.shadow_soft_size = radius
    o = bpy.data.objects.new(name, L); c.objects.link(o); o.location = loc; return o

# ================================================================== RINK
ICE = noisy("M_Ice", (0.55, 0.72, 0.88), (0.68, 0.82, 0.94), scale=3.0, rough=0.22, bump=0.02, coat=0.4)
put(plane("Ice", 30, 30, (0, -16.8, 0), ICE), C_RINK)
for y, c_ in ((-9.0, (0.02, 0.12, 0.85)), (-16.8, (0.85, 0.03, 0.04)), (-24.6, (0.02, 0.12, 0.85))):
    put(plane("IceLine", 30, 0.30, (0, y, 0.002), mat("M_IceLine%.0f" % y, c_, rough=0.25, coat=0.4)), C_RINK)
for x in (-5.5, 5.5):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.6, minor_radius=0.025, location=(x, -5.5, 0.002))
    t = bpy.context.active_object; t.scale.z = 0.05; t.name = "FaceoffRing"; t.data.materials.append(mat("M_IceRed", (0.85, 0.03, 0.04), rough=0.25))
    put(t, C_RINK)
    put(cyl("FaceoffDot", 0.15, 0.004, (x, -5.5, 0.002), bpy.data.materials["M_IceRed"]), C_RINK)
BOARD_W = mat("M_BoardWhite", (0.80, 0.82, 0.86), rough=0.35, coat=0.3)
KICK = mat("M_Kick", (0.95, 0.70, 0.02), rough=0.4)
CAP = mat("M_BoardCap", (0.80, 0.04, 0.05), rough=0.35, coat=0.3)
for yb, nm in ((-1.75, "Near"), (-31.85, "Far")):
    put(box("Board" + nm, (24, 0.10, 1.0), (0, yb, 0.57), BOARD_W, bevel=0.005), C_RINK)
    put(box("BoardKick" + nm, (24, 0.11, 0.20), (0, yb, 0.10), KICK, bevel=0.004), C_RINK)
    put(box("BoardCap" + nm, (24, 0.16, 0.05), (0, yb, 1.095), CAP, bevel=0.01), C_RINK)
# ad panels on the ice face of the near boards: the logo straight in front of the team box, art panels beside it
LOGO_M = img_mat("M_BoardLogo", os.path.join(TEX, "board_logo.png"), rough=0.4, coat=0.3)
ARTS = [img_mat("M_BoardArt%d" % i, os.path.join(TEX, "board_art%d.png" % i), rough=0.4, coat=0.3) for i in (1, 2, 3)]
for i, x in enumerate((-6.6, -4.4, -2.2, 0.0, 2.2, 4.4, 6.6)):
    m_ = LOGO_M if x in (0.0, 4.4, -4.4) else ARTS[i % 3]
    p_ = put(plane("BoardAd", 2.1, 0.525, (x, -1.806, 0.56), m_, rot=(math.pi / 2, 0, 0)), C_RINK)
for i, x in enumerate((-8.8, -6.6, -4.4, -2.2, 0.0, 2.2, 4.4, 6.6, 8.8)):
    put(plane("BoardAdFar", 2.1, 0.525, (x, -31.794, 0.56), LOGO_M if i % 3 == 1 else ARTS[i % 3], rot=(math.pi / 2, 0, math.pi)), C_RINK)
# ice-side glass on the far boards and the ends (the team box side stays open, as at a real bench)
GLASS = thin_glass("M_Glass")
put(box("GlassFar", (24, 0.012, 1.6), (0, -31.85, 1.92), GLASS, bevel=0), C_RINK)
# the team box: floor, side walls (doors), the stands glass behind it
RUB = noisy("M_Rubber", (0.30, 0.02, 0.06), (0.42, 0.04, 0.09), scale=60, rough=0.7, bump=0.15)
put(box("BoxFloor", (24, 1.60, 0.15), (0, -0.90, 0.075), RUB, bevel=0.0), C_RINK)
KW = mat("M_KickWall", (0.03, 0.10, 0.48), rough=0.45, coat=0.2)
put(box("KickWall", (24, 0.08, 1.10), (0, 0.04, 0.55), KW, bevel=0.006), C_RINK)
put(box("KickWallCap", (24, 0.12, 0.05), (0, 0.04, 1.115), CAP, bevel=0.01), C_RINK)
put(box("StandsGlass", (24, 0.012, 1.62), (0, 0.04, 1.95), GLASS, bevel=0), C_RINK)
STEEL = mat("M_Steel", (0.75, 0.77, 0.80), rough=0.3, metal=1.0)
put(box("GlassTopRail", (24, 0.05, 0.04), (0, 0.04, 2.78), STEEL, bevel=0.008), C_RINK)
for x in (-4.5, -3.0, 3.0, 4.5):
    put(box("GlassPost", (0.05, 0.06, 1.66), (x, 0.04, 1.95), STEEL, bevel=0.008), C_RINK)
# the stands: tiers, risers and seats
TIER = noisy("M_Concrete", (0.10, 0.12, 0.30), (0.14, 0.16, 0.36), scale=20, rough=0.8, bump=0.1)
SEATC = [mat("M_SeatRed", (0.80, 0.04, 0.05), rough=0.35, coat=0.4), mat("M_SeatBlue", (0.03, 0.18, 0.80), rough=0.35, coat=0.4),
         mat("M_SeatYellow", (0.98, 0.72, 0.02), rough=0.35, coat=0.4)]
def seat_mesh():
    bm = bmesh.new()
    for (sx_, sy_, sz_, cx_, cy_, cz_) in ((0.44, 0.40, 0.05, 0, 0, 0.45), (0.44, 0.05, 0.40, 0, 0.20, 0.70)):
        r_ = bmesh.ops.create_cube(bm, size=1.0)
        for v in r_["verts"]: v.co = Vector((v.co.x * sx_ + cx_, v.co.y * sy_ + cy_, v.co.z * sz_ + cz_))
    r_ = bmesh.ops.create_cube(bm, size=1.0)
    for v in r_["verts"]: v.co = Vector((v.co.x * 0.06, v.co.y * 0.06 + 0.05, v.co.z * 0.42 + 0.21))
    me = bpy.data.meshes.new("Seat"); bm.to_mesh(me); bm.free(); return me
SEAT_ME = {}
for k, m_ in enumerate(SEATC):
    me = seat_mesh(); me.name = "Seat%d" % k; me.materials.append(m_); SEAT_ME[k] = me
for i in range(8):
    z0 = 0.55 + 0.40 * i; y0 = 0.08 + 0.90 * i
    put(box("Tier%d" % i, (24, 0.90, z0), (0, y0 + 0.45, z0 / 2), TIER, bevel=0.0), C_RINK)
    if i == 0: continue
    for j in range(-12, 13):
        x = j * 0.55 + (0.27 if i % 2 else 0.0)
        if i == 1 and abs(x) < 0.6: continue
        o = bpy.data.objects.new("Seat", SEAT_ME[(i + j) % 3 if i > 2 else i % 3]); C_RINK.objects.link(o)
        o.location = (x, y0 + 0.55, z0); bev = None
put(box("BackWall", (24, 0.3, 9.0), (0, 7.4, 4.5), mat("M_BackWall", (0.08, 0.04, 0.32), rough=0.6), bevel=0), C_RINK)
for k, (x, z, c_) in enumerate(((-6, 6.4, (0.9, 0.1, 0.1)), (-2, 6.6, (0.05, 0.3, 0.95)), (2, 6.4, (0.98, 0.7, 0.02)), (6, 6.6, (0.05, 0.7, 0.4)))):
    put(box("Banner%d" % k, (2.4, 0.04, 1.4), (x, 7.22, z), mat("M_Banner%d" % k, c_, rough=0.6), bevel=0.0), C_RINK)
for x in (-12.1, 12.1):
    put(box("SideWall", (0.3, 40, 10), (x, -12, 5), mat("M_SideWall", (0.06, 0.04, 0.26), rough=0.7), bevel=0), C_RINK)
put(box("FarWall", (24, 0.3, 10), (0, -34.5, 5), mat("M_FarWall", (0.06, 0.04, 0.26), rough=0.7), bevel=0), C_RINK)
put(plane("Roof", 24.5, 42, (0, -12.5, 10.5), mat("M_Roof", (0.02, 0.02, 0.06), rough=0.9), rot=(math.pi, 0, 0)), C_RINK)
LAMP_E = emis("M_RoofLamp", (1.0, 0.97, 0.92), 4.0)
for x in (-6, 0, 6):
    for y in (-26, -18, -10, -3, 3):
        put(box("RoofLamp", (1.6, 0.6, 0.12), (x, y, 10.3), LAMP_E, bevel=0), C_RINK)
# lights: cool key over the ice and team box, warm over the stands, a coloured rim from behind
area("L_IceKey", (0.92, 0.96, 1.0), 800, 6.0, (0, -4.5, 7.5), (math.radians(20), 0, 0), C_RINK, size_y=4.0)
area("L_BoxKey", (1.0, 0.95, 0.90), 300, 3.0, (-1.0, -3.0, 4.0), (math.radians(45), 0, math.radians(-15)), C_RINK)
area("L_Stands", (1.0, 0.80, 0.60), 500, 6.0, (0, 2.5, 7.0), (math.radians(-15), 0, 0), C_RINK, size_y=3.0)
area("L_StandsFill", (1.0, 0.85, 0.75), 140, 3.0, (0.0, -1.2, 3.2), (math.radians(-60), 0, 0), C_RINK)
area("L_RimMagenta", (1.0, 0.25, 0.65), 350, 3.0, (4.5, 4.0, 5.0), (math.radians(-40), 0, math.radians(135)), C_RINK)
area("L_RimCyan", (0.2, 0.75, 1.0), 350, 3.0, (-5.0, 4.0, 5.0), (math.radians(-40), 0, math.radians(-135)), C_RINK)

# ================================================================== MACRO: the skin cross-section (real scale, metres)
SK_W, SK_D = 0.032, 0.020                   # half-width in x, depth into y
LAY = [("Epidermis", 0.0, -0.0012), ("Dermis", -0.0012, -0.0085), ("Fat", -0.0085, -0.0185), ("Muscle", -0.0185, -0.0250)]
def cellular(name, c1, c2, edge, scale, rough=0.45, coat=0.3, sss=0.0):
    m = mat(name, c1, rough=rough, coat=coat, sss=sss); nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = scale
    vo.feature = 'DISTANCE_TO_EDGE'
    vo2 = nt.nodes.new("ShaderNodeTexVoronoi"); vo2.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"]); nt.links.new(tc.outputs["Object"], vo2.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*edge, 1); cr.color_ramp.elements[0].position = 0.0
    cr.color_ramp.elements[1].position = 0.08; cr.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(vo.outputs["Distance"], cr.inputs["Fac"])
    cr2 = nt.nodes.new("ShaderNodeValToRGB"); cr2.color_ramp.elements[0].color = (*c1, 1); cr2.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(vo2.outputs["Distance"], cr2.inputs["Fac"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 1.0
    nt.links.new(cr2.outputs["Color"], mx.inputs["A"]); nt.links.new(cr.outputs["Color"], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.0002
    nt.links.new(vo.outputs["Distance"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m
LMAT = {
    "Epidermis": cellular("M_Epidermis", (0.78, 0.46, 0.34), (0.84, 0.52, 0.40), (0.55, 0.25, 0.18), 2200),
    "Dermis": cellular("M_Dermis", (0.97, 0.52, 0.55), (1.0, 0.64, 0.62), (0.80, 0.30, 0.38), 900),
    "Fat": cellular("M_Fat", (1.0, 0.80, 0.12), (1.0, 0.88, 0.30), (0.85, 0.55, 0.05), 330, coat=0.5),
    "Muscle": None,
}
MUS = mat("M_Muscle", (0.75, 0.06, 0.08), rough=0.4, coat=0.4); nt = MUS.node_tree; p_ = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord"); wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 900
wv.bands_direction = 'Z'; wv.inputs["Distortion"].default_value = 3
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.55, 0.03, 0.05, 1); cr.color_ramp.elements[1].color = (0.90, 0.12, 0.12, 1)
nt.links.new(tc.outputs["Object"], wv.inputs["Vector"]); nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], p_.inputs["Base Color"])
LMAT["Muscle"] = MUS
SKIN_TOP = noisy("M_SkinTop", (0.72, 0.42, 0.30), (0.80, 0.50, 0.36), scale=900, rough=0.45, bump=0.25)
for nm, z0, z1 in LAY:
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.active_object; o.name = "X_" + nm
    o.scale = (2 * SK_W, SK_D, z0 - z1); bpy.ops.object.transform_apply(scale=True)
    o.location = MX + Vector((0, SK_D / 2, (z0 + z1) / 2))
    bv = o.modifiers.new("bev", 'BEVEL'); bv.width = 0.0003; bv.segments = 2
    o.data.materials.append(LMAT[nm]); put(o, C_MACRO)
# the skin's top surface (a separate sheet so the pores read), slightly domed
bpy.ops.mesh.primitive_grid_add(x_subdivisions=80, y_subdivisions=50, size=1)
st = bpy.context.active_object; st.name = "X_SkinTop"; st.scale = (2 * SK_W, SK_D, 1); bpy.ops.object.transform_apply(scale=True)
st.location = MX + Vector((0, SK_D / 2, 0.00005)); st.data.materials.append(SKIN_TOP); put(st, C_MACRO)
# blood vessels on the cut face (half embedded, red artery / blue vein), and a hair follicle rooted in the dermis
def tube(name, pts, r, m_, c):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for bp_, p in zip(sp.bezier_points, pts):
        bp_.co = p; bp_.handle_left_type = bp_.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cu); c.objects.link(o); o.data.materials.append(m_); return o
ART = mat("M_Artery", (0.85, 0.03, 0.05), rough=0.35, coat=0.6); VEIN = mat("M_Vein", (0.10, 0.15, 0.75), rough=0.35, coat=0.6)
for nm, m_, zz, ph in (("Artery", ART, -0.0078, 0.0), ("Vein", VEIN, -0.0068, 1.3), ("Artery2", ART, -0.0150, 2.1)):
    pts = [MX + Vector((x, 0.0002, zz + 0.0006 * math.sin(x * 260 + ph))) for x in [i * 0.0064 - SK_W for i in range(11)]]
    tube("X_" + nm, pts, 0.00045, m_, C_MACRO)
HAIRM = mat("M_Hair", (0.08, 0.05, 0.03), rough=0.45)
for x in (-0.022, 0.024):
    tube("X_HairShaft", [MX + Vector((x, 0.0003, -0.004)), MX + Vector((x + 0.0008, 0.0003, 0.0)), MX + Vector((x + 0.003, 0.0004, 0.004))], 0.00012, HAIRM, C_MACRO)
    o = bpy.data.objects.new("X_Follicle", None)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0006, location=MX + Vector((x, 0.0002, -0.0042)))
    fo = bpy.context.active_object; fo.name = "X_FollicleBulb"; fo.scale.z = 1.6; fo.data.materials.append(mat("M_Bulb", (0.95, 0.75, 0.6), rough=0.4)); put(fo, C_MACRO)
# backdrop: deep teal -> ultramarine gradient dome around the section (camera rays see colour, not a void)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.35, segments=48, ring_count=24, location=MX)
bd = bpy.context.active_object; bd.name = "X_Backdrop"
bm_ = bpy.data.materials.new("M_MacroBackdrop"); bm_.use_nodes = True; nt = bm_.node_tree
for n in list(nt.nodes):
    if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -0.35; mr.inputs[2].default_value = 0.35; nt.links.new(sp.outputs["Z"], mr.inputs[0])
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.01, 0.05, 0.22, 1); cr.color_ramp.elements[1].color = (0.02, 0.55, 0.62, 1)
nt.links.new(mr.outputs[0], cr.inputs[0])
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0; nt.links.new(cr.outputs[0], em.inputs[0])
nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
bd.data.materials.append(bm_); bd.visible_diffuse = False; bd.visible_glossy = False; bd.visible_shadow = False
for p in bd.data.polygons: p.use_smooth = True
put(bd, C_MACRO)
area("L_MacroKey", (1.0, 0.96, 0.92), 0.45, 0.12, MX + Vector((-0.08, -0.12, 0.12)), (math.radians(50), 0, math.radians(-35)), C_MACRO)
area("L_MacroFill", (0.85, 0.92, 1.0), 0.3, 0.15, MX + Vector((0.12, -0.10, 0.02)), (math.radians(80), 0, math.radians(50)), C_MACRO)
area("L_MacroTop", (1.0, 0.95, 0.9), 0.3, 0.10, MX + Vector((0.0, 0.03, 0.12)), (0, 0, 0), C_MACRO)

# ---- the mole: ONE mesh (irregular, slightly raised) shared by the neck mole and the macro mole, one material
def mole_mesh(name):
    bm = bmesh.new(); rnd = random.Random(7); n = 72
    rad = []
    for i in range(n):
        t = 2 * math.pi * i / n
        rad.append(0.0047 * (1 + 0.16 * math.sin(3 * t + 0.4) + 0.10 * math.sin(5 * t + 1.7) + 0.06 * math.sin(9 * t + 0.3)))
    rings = 10; verts = []
    c0 = bm.verts.new((0, 0, 0.00042))
    for k in range(1, rings + 1):
        u = k / rings; row = []
        for i in range(n):
            t = 2 * math.pi * i / n; r = rad[i] * u
            h = 0.00042 * (1 - u ** 2.2)
            row.append(bm.verts.new((r * math.cos(t), r * math.sin(t), h)))
        verts.append(row)
    for i in range(n):
        bm.faces.new((c0, verts[0][i], verts[0][(i + 1) % n]))
    for k in range(rings - 1):
        for i in range(n):
            bm.faces.new((verts[k][i], verts[k + 1][i], verts[k + 1][(i + 1) % n], verts[k][(i + 1) % n]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me
MOLE_ME = mole_mesh("Mole")
MM = mat("M_Mole", (0.15, 0.07, 0.03), rough=0.5, coat=0.0); nt = MM.node_tree; p_ = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 420; nz.inputs["Detail"].default_value = 12; nz.inputs["Roughness"].default_value = 0.62
nz2 = nt.nodes.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 1500; nz2.inputs["Detail"].default_value = 3
nz.noise_dimensions = '2D'; nz2.noise_dimensions = '2D'
nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"])
cr = nt.nodes.new("ShaderNodeValToRGB"); el = cr.color_ramp.elements
el[0].position = 0.30; el[0].color = (0.010, 0.005, 0.004, 1); el[1].position = 0.70; el[1].color = (0.22, 0.07, 0.03, 1)
e_ = el.new(0.48); e_.color = (0.07, 0.025, 0.012, 1); e_ = el.new(0.60); e_.color = (0.20, 0.04, 0.07, 1)
e_ = el.new(0.40); e_.color = (0.03, 0.03, 0.07, 1)
nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], p_.inputs["Base Color"])
bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.4; bp.inputs["Distance"].default_value = 0.0001
nt.links.new(nz2.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p_.inputs["Normal"])
MOLE_ME.materials.append(MM)
xm = bpy.data.objects.new("X_Mole", MOLE_ME); C_MACRO.objects.link(xm); xm.location = MX + Vector((0, 0.0058, 0.00006))
# the mole's root in the cut face: a dark pigmented wedge under it (half-disc on the cut plane)
bpy.ops.mesh.primitive_cylinder_add(radius=0.0050, depth=0.0006, vertices=48, location=MX + Vector((0, 0.0001, -0.0012)), rotation=(math.pi / 2, 0, 0))
mr_ = bpy.context.active_object; mr_.name = "X_MoleRoot"; mr_.scale = (1.0, 0.45, 1.0)
bpy.data.objects.remove(mr_, do_unlink=True)
# the cancer cells: points in a fan below the mole on the cut face; a geometry-nodes modifier grows each cell when the keyed
# empty `CellCtl` (location.x = spread depth, metres below the skin top) passes its depth. Never reads the scene clock.
ctl = bpy.data.objects.new("CellCtl", None); C_MACRO.objects.link(ctl); ctl.location = (0, 0, 0)
rnd = random.Random(11); pts = []
while len(pts) < 230:
    d = rnd.uniform(0.0012, 0.0150); spread = 0.0045 + d * 0.55
    x = rnd.uniform(-spread, spread)
    if abs(x) > spread: continue
    pts.append((x, rnd.uniform(-0.0001, 0.0003), -d))
pme = bpy.data.meshes.new("CellPts"); pme.from_pydata(pts, [], []); cells = bpy.data.objects.new("X_Cells", pme); C_MACRO.objects.link(cells)
cells.location = MX
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0)
cs = bpy.context.active_object; cs.name = "X_CellShape"; bpy.ops.object.shade_smooth()
CELL = mat("M_Cancer", (0.30, 0.04, 0.30), rough=0.35, coat=0.5); nt = CELL.node_tree; p_ = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.5
nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.18, 0.02, 0.20, 1); cr.color_ramp.elements[1].color = (0.50, 0.08, 0.42, 1)
nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], p_.inputs["Base Color"])
cs.data.materials.append(CELL); put(cs, C_MACRO); cs.hide_render = True; cs.hide_viewport = True
gn = bpy.data.node_groups.new("GN_CancerCells", 'GeometryNodeTree')
gn.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
gn.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
N = gn.nodes; Lk = gn.links
gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
oi = N.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = ctl
oc = N.new("GeometryNodeObjectInfo"); oc.inputs["Object"].default_value = cs
sxyz = N.new("ShaderNodeSeparateXYZ"); Lk.new(oi.outputs["Location"], sxyz.inputs[0])
pos = N.new("GeometryNodeInputPosition"); sp_ = N.new("ShaderNodeSeparateXYZ"); Lk.new(pos.outputs[0], sp_.inputs[0])
neg = N.new("ShaderNodeMath"); neg.operation = 'MULTIPLY'; neg.inputs[1].default_value = -1.0; Lk.new(sp_.outputs["Z"], neg.inputs[0])
diff = N.new("ShaderNodeMath"); diff.operation = 'SUBTRACT'; Lk.new(sxyz.outputs["X"], diff.inputs[0]); Lk.new(neg.outputs[0], diff.inputs[1])
grow = N.new("ShaderNodeMapRange"); grow.inputs[1].default_value = 0.0; grow.inputs[2].default_value = 0.0025; grow.clamp = True
Lk.new(diff.outputs[0], grow.inputs[0])
rv = N.new("FunctionNodeRandomValue"); rv.data_type = 'FLOAT'
rvf = [i for i in rv.inputs if i.type == 'VALUE']; rvf[0].default_value = 0.00028; rvf[1].default_value = 0.00055
rvo = [o for o in rv.outputs if o.type == 'VALUE'][0]
mul = N.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; Lk.new(grow.outputs[0], mul.inputs[0]); Lk.new(rvo, mul.inputs[1])
rr = N.new("FunctionNodeRandomValue"); rr.data_type = 'FLOAT_VECTOR'; [i for i in rr.inputs if i.type == 'VECTOR'][1].default_value = (6.3, 6.3, 6.3)
iop = N.new("GeometryNodeInstanceOnPoints")
Lk.new(gi.outputs[0], iop.inputs["Points"]); Lk.new(oc.outputs["Geometry"], iop.inputs["Instance"])
Lk.new(mul.outputs[0], iop.inputs["Scale"]); Lk.new([o for o in rr.outputs if o.type == 'VECTOR'][0], iop.inputs["Rotation"])
real = N.new("GeometryNodeRealizeInstances"); Lk.new(iop.outputs[0], real.inputs[0])
sm_ = N.new("GeometryNodeSetMaterial"); sm_.inputs["Material"].default_value = CELL; Lk.new(real.outputs[0], sm_.inputs[0])
Lk.new(sm_.outputs[0], go.inputs[0])
md = cells.modifiers.new("GN_Cells", 'NODES'); md.node_group = gn
cells.data.materials.append(CELL)

# ================================================================== CLINIC
def room(prefix, origin, w, d, h, wall, floor, c):
    o = origin
    put(box(prefix + "Floor", (w, d, 0.1), o + Vector((0, 0, -0.05)), floor, bevel=0), c)
    put(box(prefix + "WallBack", (w, 0.1, h), o + Vector((0, d / 2, h / 2)), wall, bevel=0), c)
    put(box(prefix + "WallFront", (w, 0.1, h), o + Vector((0, -d / 2, h / 2)), wall, bevel=0), c)
    put(box(prefix + "WallL", (0.1, d, h), o + Vector((-w / 2, 0, h / 2)), wall, bevel=0), c)
    put(box(prefix + "WallR", (0.1, d, h), o + Vector((w / 2, 0, h / 2)), wall, bevel=0), c)
    put(box(prefix + "Ceiling", (w, d, 0.1), o + Vector((0, 0, h + 0.05)), mat(prefix + "M_Ceil", (0.80, 0.78, 0.74), rough=0.8), bevel=0), c)
CW = noisy("M_ClinicWall", (0.02, 0.42, 0.45), (0.03, 0.50, 0.52), scale=8, rough=0.75, bump=0.05)
CF = noisy("M_ClinicFloor", (0.55, 0.42, 0.30), (0.62, 0.48, 0.34), scale=12, rough=0.5, bump=0.03, coat=0.3)
room("C_", CX, 5.0, 6.0, 2.9, CW, CF, C_CLINIC)
VINYL = mat("M_TableVinyl", (0.04, 0.10, 0.55), rough=0.4, coat=0.5)
put(box("C_TableTop", (1.90, 0.66, 0.12), CX + Vector((0, 0, 0.74)), VINYL, bevel=0.04), C_CLINIC)
put(box("C_TablePaper", (1.86, 0.50, 0.004), CX + Vector((0.0, 0.03, 0.802)), mat("M_Paper", (0.90, 0.90, 0.88), rough=0.7), bevel=0.0), C_CLINIC)
put(box("C_TableBase", (1.6, 0.50, 0.66), CX + Vector((0, 0.02, 0.35)), mat("M_TableBase", (0.75, 0.74, 0.72), rough=0.4, coat=0.3), bevel=0.02), C_CLINIC)
put(box("C_Step", (0.6, 0.35, 0.20), CX + Vector((0, -0.55, 0.10)), mat("M_Step", (0.85, 0.12, 0.10), rough=0.45), bevel=0.015), C_CLINIC)
put(box("C_Poster1", (0.9, 0.02, 0.65), CX + Vector((-1.2, 2.94, 1.75)), mat("M_Poster1", (0.98, 0.72, 0.05), rough=0.6), bevel=0.0), C_CLINIC)
put(box("C_Poster2", (0.6, 0.02, 0.9), CX + Vector((1.25, 2.94, 1.70)), mat("M_Poster2", (0.85, 0.12, 0.30), rough=0.6), bevel=0.0), C_CLINIC)
put(box("C_Window", (1.4, 0.03, 1.0), CX + Vector((-2.47, 0.6, 1.6)), emis("M_WinSky", (0.55, 0.80, 1.0), 2.5), bevel=0, rot=(0, 0, math.pi / 2)), C_CLINIC)
area("L_ClinicKey", (1.0, 0.95, 0.88), 120, 1.6, CX + Vector((-1.2, -1.6, 2.6)), (math.radians(40), 0, math.radians(-35)), C_CLINIC)
area("L_ClinicTop", (1.0, 0.97, 0.94), 70, 1.2, CX + Vector((0.2, 0.3, 2.80)), (0, 0, 0), C_CLINIC)
area("L_ClinicRim", (1.0, 0.55, 0.30), 90, 1.0, CX + Vector((1.6, 1.8, 2.2)), (math.radians(-50), 0, math.radians(140)), C_CLINIC)
area("L_ClinicFill", (0.75, 0.88, 1.0), 50, 1.5, CX + Vector((1.5, -1.8, 1.4)), (math.radians(80), 0, math.radians(40)), C_CLINIC)

# ================================================================== HOME
HW = noisy("M_HomeWall", (0.62, 0.16, 0.06), (0.70, 0.20, 0.08), scale=6, rough=0.8, bump=0.05)
HF = wood("M_HomeFloor", (0.30, 0.13, 0.05), (0.45, 0.22, 0.09)) if "wood" in globals() else noisy("M_HomeFloor", (0.30, 0.13, 0.05), (0.45, 0.22, 0.09), scale=5, rough=0.45, bump=0.05, coat=0.3)
room("H_", HX, 5.0, 5.0, 2.7, HW, HF, C_HOME)
put(box("H_Window", (1.5, 0.03, 1.2), HX + Vector((1.1, -2.44, 1.5)), emis("M_HomeWin", (0.20, 0.35, 0.95), 2.0), bevel=0), C_HOME)
for k, (x, c_) in enumerate(((-1.4, (0.98, 0.75, 0.05)), (-0.7, (0.05, 0.55, 0.85)))):
    put(box("H_Art%d" % k, (0.55, 0.03, 0.7), HX + Vector((x, 2.44, 1.6)), mat("M_HArt%d" % k, c_, rough=0.6), bevel=0.0), C_HOME)
area("L_HomeKey", (1.0, 0.85, 0.65), 110, 1.4, HX + Vector((-1.0, -1.6, 2.3)), (math.radians(45), 0, math.radians(-30)), C_HOME)
area("L_HomeFill", (0.55, 0.65, 1.0), 60, 1.4, HX + Vector((1.3, -1.6, 1.6)), (math.radians(70), 0, math.radians(40)), C_HOME)
area("L_HomeRim", (1.0, 0.50, 0.25), 140, 1.0, HX + Vector((0.8, 1.6, 2.2)), (math.radians(-45), 0, math.radians(150)), C_HOME)
pointlight("L_HomeLamp", (1.0, 0.7, 0.4), 40, HX + Vector((-1.6, 1.4, 1.5)), C_HOME)

def ph_append(asset_id, name, target, axis, loc, rot_z, c, recolor=None):
    blend = [f for f in os.listdir(os.path.join(PH, asset_id)) if f.endswith(".blend")][0]
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(os.path.join(PH, asset_id, blend), link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = [o for o in dst.objects if o is not None and o.type == 'MESH']
    for o in objs: sc.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True); o.parent = None
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    vs = [v.co for v in o.data.vertices]; mn = Vector([min(v[i] for v in vs) for i in range(3)]); mxv = Vector([max(v[i] for v in vs) for i in range(3)])
    o.data.transform(Matrix.Translation(-Vector(((mn.x + mxv.x) / 2, (mn.y + mxv.y) / 2, mn.z))))
    s = target / (mxv - mn)[axis]; o.data.transform(Matrix.Scale(s, 4))
    o.location = loc; o.rotation_euler = (0, 0, rot_z)
    if recolor:
        for m in o.data.materials: tint(m, recolor)
    soften(o)
    put(o, c); return o
def flatpaint(o, colr, sheen=0.0):
    for m in o.data.materials:
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                for lk in list(n.inputs["Base Color"].links): m.node_tree.links.remove(lk)
                n.inputs["Base Color"].default_value = (*colr, 1)
                if sheen: n.inputs["Sheen Weight"].default_value = sheen
SOFA = ph_append("sofa_02", "H_Sofa", 2.0, 0, HX + Vector((0, 1.75, 0)), math.pi, C_HOME, recolor=None); flatpaint(SOFA, (0.02, 0.30, 0.16), sheen=0.6)
ph_append("potted_plant_01", "H_Plant", 1.1, 2, HX + Vector((-1.8, 1.7, 0)), 0.3, C_HOME)
ph_append("painted_wooden_cabinet", "H_Cabinet", 0.9, 2, HX + Vector((1.75, 1.95, 0)), math.pi, C_HOME); flatpaint(bpy.data.objects["H_Cabinet"], (0.05, 0.18, 0.70))
ph_append("potted_plant_02", "C_Plant", 1.2, 2, CX + Vector((1.9, 2.4, 0)), 0.0, C_CLINIC)
ph_append("painted_wooden_cabinet", "C_Cabinet", 1.0, 2, CX + Vector((-1.6, 2.6, 0)), math.pi, C_CLINIC); flatpaint(bpy.data.objects["C_Cabinet"], (0.85, 0.25, 0.15))

# ================================================================== props
def rounded_box(name, sx, sy, sz, bevel, m_):
    o = box(name, (sx, sy, sz), (0, 0, 0), m_, bevel=bevel, segs=4)
    return o
# phones: body + screen (three images mixed by keyed factors: note -> post -> video call)
PH_BODY = mat("M_PhoneBody", (0.02, 0.02, 0.03), rough=0.3, coat=0.6)
def phone(name, case_col):
    b_ = rounded_box(name, 0.072, 0.150, 0.008, 0.004, PH_BODY)
    case = mat("M_Case" + name, case_col, rough=0.4, coat=0.3)
    cb = box(name + "Case", (0.074, 0.152, 0.004), (0, 0, -0.0025), case, bevel=0.0019, segs=3); cb.parent = b_
    sm = bpy.data.materials.new("M_Screen" + name); sm.use_nodes = True; nt = sm.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    imgs = []
    for fn in ("phone_note", "phone_post", "phone_post"):
        ti = nt.nodes.new("ShaderNodeTexImage"); p_ = os.path.join(TEX, fn + ".png")
        im = bpy.data.images.get(fn) or bpy.data.images.load(p_); im.name = fn; ti.image = im; imgs.append(ti)
    imgs[2].name = "CallImage"
    m1 = nt.nodes.new("ShaderNodeMix"); m1.data_type = 'RGBA'; m1.name = "MixPost"; m1.inputs["Factor"].default_value = 0.0
    m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = 'RGBA'; m2.name = "MixCall"; m2.inputs["Factor"].default_value = 0.0
    nt.links.new(imgs[0].outputs[0], m1.inputs["A"]); nt.links.new(imgs[1].outputs[0], m1.inputs["B"])
    nt.links.new(m1.outputs["Result"], m2.inputs["A"]); nt.links.new(imgs[2].outputs[0], m2.inputs["B"])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.6; nt.links.new(m2.outputs["Result"], em.inputs[0])
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.05
    ad = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(em.outputs[0], ad.inputs[0]); nt.links.new(gl.outputs[0], ad.inputs[1])
    mx_ = nt.nodes.new("ShaderNodeMixShader"); mx_.inputs[0].default_value = 0.06
    nt.links.new(em.outputs[0], mx_.inputs[1]); nt.links.new(gl.outputs[0], mx_.inputs[2])
    nt.links.new(mx_.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    bpy.ops.mesh.primitive_plane_add(size=1); s_ = bpy.context.active_object; s_.name = name + "Screen"
    s_.scale = (0.066, 0.143, 1); bpy.ops.object.transform_apply(scale=True); s_.location = (0, 0, 0.0041)
    s_.data.materials.append(sm); s_.parent = b_
    return b_
PHONE_W = phone("PhoneW", (0.85, 0.05, 0.40))
PHONE_M = phone("PhoneM", (0.05, 0.05, 0.08))
for o in (PHONE_W, PHONE_M):
    to_col(o, C_CAST)
    for ch in o.children: to_col(ch, C_CAST)
# the cheque: foam board 0.90 x 0.45 x 0.008, printed front
CHQ = box("Cheque", (0.90, 0.008, 0.45), (0, 0, 0), mat("M_ChequeEdge", (0.95, 0.95, 0.93), rough=0.6), bevel=0.002, segs=2)
cf = plane("ChequeFace", 0.896, 0.446, (0, -0.0042, 0), img_mat("M_ChequeFace", os.path.join(TEX, "cheque.png"), rough=0.55), rot=(math.pi / 2, 0, 0))
cf.parent = CHQ; to_col(CHQ, C_CAST); to_col(cf, C_CAST)
# the dermatoscope: navy handle, chrome head, glass lens, LED ring
DS = cyl("Dermatoscope", 0.013, 0.13, (0, 0, 0), mat("M_DSHandle", (0.03, 0.08, 0.40), rough=0.35, coat=0.4), bevel=0.003)
hd = cyl("DS_Head", 0.022, 0.024, (0, 0, 0.077), STEEL, bevel=0.003); hd.parent = DS
ln = cyl("DS_Lens", 0.019, 0.026, (0, 0, 0.077), thin_glass("M_Lens", refl=0.15), verts=48); ln.parent = DS
bpy.ops.mesh.primitive_torus_add(major_radius=0.0195, minor_radius=0.0015, location=(0, 0, 0.0895)); led = bpy.context.active_object
led.name = "DS_LED"; led.data.materials.append(emis("M_LED", (0.9, 0.95, 1.0), 6.0)); led.parent = DS
for o in (DS, hd, ln, led): to_col(o, C_CLINIC)
# skate blades for the players (children of the foot bones, set in stage B)
BLADE = mat("M_Blade", (0.85, 0.87, 0.9), rough=0.25, metal=1.0)
for pn in ("PlayerBlue", "PlayerRed"):
    for s in "LR":
        b_ = box("Blade_%s_%s" % (pn, s), (0.006, 0.30, 0.045), (0, 0, 0), BLADE, bevel=0.002); to_col(b_, C_CAST)
        hold = box("BladeHolder_%s_%s" % (pn, s), (0.03, 0.26, 0.03), (0, 0, 0.03), mat("M_Holder", (0.95, 0.95, 0.95), rough=0.4), bevel=0.006)
        hold.parent = b_; to_col(hold, C_CAST)
# the neck mole and the bandage (placed on his neck in stage B; same mesh/material as the macro mole)
nm_ = bpy.data.objects.new("NeckMole", MOLE_ME); C_CAST.objects.link(nm_)
BAND = mat("M_Bandage", (0.98, 0.86, 0.70), rough=0.6, sheen=0.3)
bd_ = box("Bandage", (0.030, 0.020, 0.0012), (0, 0, 0), BAND, bevel=0.0005, segs=2); to_col(bd_, C_CAST)
pad = box("BandagePad", (0.012, 0.010, 0.0008), (0, 0, 0.0009), mat("M_Pad", (1.0, 1.0, 1.0), rough=0.7), bevel=0.0003); pad.parent = bd_; to_col(pad, C_CAST)
# icons that rise from his phone ("the story spread"): hearts and share bubbles, emissive cards with alpha
def icon_mat(name, kind, colr):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sp.inputs[0])
    # disc mask from generated coords (0..1): r < 0.5
    sx_ = nt.nodes.new("ShaderNodeMath"); sx_.operation = 'SUBTRACT'; sx_.inputs[1].default_value = 0.5; nt.links.new(sp.outputs["X"], sx_.inputs[0])
    sy_ = nt.nodes.new("ShaderNodeMath"); sy_.operation = 'SUBTRACT'; sy_.inputs[1].default_value = 0.5; nt.links.new(sp.outputs["Y"], sy_.inputs[0])
    cx_ = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sx_.outputs[0], cx_.inputs[0]); nt.links.new(sy_.outputs[0], cx_.inputs[1])
    ln_ = nt.nodes.new("ShaderNodeVectorMath"); ln_.operation = 'LENGTH'; nt.links.new(cx_.outputs[0], ln_.inputs[0])
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.5; nt.links.new(ln_.outputs[1], lt.inputs[0])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*colr, 1); em.inputs["Strength"].default_value = 2.5
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx_ = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lt.outputs[0], mx_.inputs[0]); nt.links.new(tr.outputs[0], mx_.inputs[1]); nt.links.new(em.outputs[0], mx_.inputs[2])
    nt.links.new(mx_.outputs[0], nt.nodes["Material Output"].inputs["Surface"]); return m
def heart_mesh(name):
    pts = []
    for i in range(48):
        t = 2 * math.pi * i / 48
        x = 16 * math.sin(t) ** 3; y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append(Vector((x / 40.0, y / 40.0, 0.0002)))
    me = bpy.data.meshes.new(name); me.from_pydata(pts, [], [list(range(48))]); return me
HEART = heart_mesh("Heart"); HEART.materials.append(emis("M_HeartWhite", (1, 1, 1), 3.0))
ICONS = []
for k in range(14):
    colr = ((0.95, 0.10, 0.25), (0.10, 0.45, 0.98), (0.10, 0.75, 0.35))[k % 3]
    bpy.ops.mesh.primitive_plane_add(size=0.030); ic = bpy.context.active_object; ic.name = "Icon%02d" % k
    ic.data.materials.append(icon_mat("M_Icon%d" % (k % 3), "disc", colr) if k < 3 else bpy.data.materials["M_Icon%d" % (k % 3)])
    hh = bpy.data.objects.new("IconHeart%02d" % k, HEART); C_CLINIC.objects.link(hh); hh.parent = ic; hh.scale = (0.022,) * 3
    to_col(ic, C_CLINIC); ICONS.append(ic)
# confetti: points in a box over the presentation, instanced paper squares; falling is a function of the keyed empty
# `ConfettiCtl` (location.x = seconds since release). Never reads the scene clock.
cctl = bpy.data.objects.new("ConfettiCtl", None); C_RINK.objects.link(cctl)
rnd = random.Random(5); cp = []
while len(cp) < 420:
    x_, y_ = rnd.uniform(-2.6, 2.6), rnd.uniform(-1.66, -0.92)
    if -1.95 < x_ < 1.45 and y_ > -1.02: continue
    cp.append((x_, y_, rnd.uniform(2.0, 5.5)))
cme = bpy.data.meshes.new("ConfPts"); cme.from_pydata(cp, [], []); conf = bpy.data.objects.new("Confetti", cme); C_RINK.objects.link(conf)
bpy.ops.mesh.primitive_plane_add(size=1.0); cq = bpy.context.active_object; cq.name = "ConfettiPiece"; cq.scale = (0.022, 0.014, 1)
bpy.ops.object.transform_apply(scale=True); put(cq, C_RINK); cq.hide_render = True; cq.hide_viewport = True
CM = bpy.data.materials.new("M_Confetti"); CM.use_nodes = True; nt = CM.node_tree; p_ = nt.nodes["Principled BSDF"]
at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "conf_col"; at.attribute_type = 'INSTANCER'
nt.links.new(at.outputs["Color"], p_.inputs["Base Color"]); p_.inputs["Roughness"].default_value = 0.4
p_.inputs["Emission Strength"].default_value = 0.4; nt.links.new(at.outputs["Color"], p_.inputs["Emission Color"])
cq.data.materials.append(CM)
g2 = bpy.data.node_groups.new("GN_Confetti", 'GeometryNodeTree')
g2.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
g2.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
N = g2.nodes; Lk = g2.links
gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
oi = N.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = cctl
sx3 = N.new("ShaderNodeSeparateXYZ"); Lk.new(oi.outputs["Location"], sx3.inputs[0])
pos = N.new("GeometryNodeInputPosition"); sp3 = N.new("ShaderNodeSeparateXYZ"); Lk.new(pos.outputs[0], sp3.inputs[0])
fall = N.new("ShaderNodeMath"); fall.operation = 'MULTIPLY'; fall.inputs[1].default_value = 1.1; Lk.new(sx3.outputs["X"], fall.inputs[0])
zn = N.new("ShaderNodeMath"); zn.operation = 'SUBTRACT'; Lk.new(sp3.outputs["Z"], zn.inputs[0]); Lk.new(fall.outputs[0], zn.inputs[1])
zw = N.new("ShaderNodeMath"); zw.operation = 'MAXIMUM'; zw.inputs[1].default_value = 0.17; Lk.new(zn.outputs[0], zw.inputs[0])
wob = N.new("ShaderNodeMath"); wob.operation = 'SINE'
ph3 = N.new("ShaderNodeMath"); ph3.operation = 'MULTIPLY_ADD'; ph3.inputs[1].default_value = 3.0
Lk.new(sx3.outputs["X"], ph3.inputs[0]); Lk.new(sp3.outputs["X"], ph3.inputs[2]); Lk.new(ph3.outputs[0], wob.inputs[0])
wx = N.new("ShaderNodeMath"); wx.operation = 'MULTIPLY_ADD'; wx.inputs[1].default_value = 0.08; Lk.new(wob.outputs[0], wx.inputs[0]); Lk.new(sp3.outputs["X"], wx.inputs[2])
cmb = N.new("ShaderNodeCombineXYZ"); Lk.new(wx.outputs[0], cmb.inputs[0]); Lk.new(sp3.outputs["Y"], cmb.inputs[1]); Lk.new(zw.outputs[0], cmb.inputs[2])
setp = N.new("GeometryNodeSetPosition"); Lk.new(gi.outputs[0], setp.inputs["Geometry"]); Lk.new(cmb.outputs[0], setp.inputs["Position"])
oq = N.new("GeometryNodeObjectInfo"); oq.inputs["Object"].default_value = cq
rr = N.new("FunctionNodeRandomValue"); rr.data_type = 'FLOAT_VECTOR'; [i for i in rr.inputs if i.type == 'VECTOR'][1].default_value = (6.3, 6.3, 6.3)
spin = N.new("ShaderNodeVectorMath"); spin.operation = 'MULTIPLY_ADD'; spin.inputs[1].default_value = (2.5, 1.7, 0.9)
cmbt = N.new("ShaderNodeCombineXYZ"); Lk.new(sx3.outputs["X"], cmbt.inputs[0]); Lk.new(sx3.outputs["X"], cmbt.inputs[1]); Lk.new(sx3.outputs["X"], cmbt.inputs[2])
Lk.new(cmbt.outputs[0], spin.inputs[0]); Lk.new([o for o in rr.outputs if o.type == 'VECTOR'][0], spin.inputs[2])
iop = N.new("GeometryNodeInstanceOnPoints"); Lk.new(setp.outputs[0], iop.inputs["Points"]); Lk.new(oq.outputs["Geometry"], iop.inputs["Instance"])
Lk.new(spin.outputs[0], iop.inputs["Rotation"])
rc = N.new("FunctionNodeRandomValue"); rc.data_type = 'INT'; rci = [i for i in rc.inputs if i.type == 'INT']; rci[0].default_value = 0; rci[1].default_value = 4
pal = N.new("GeometryNodeIndexSwitch"); pal.data_type = 'RGBA'
while len(pal.index_switch_items) < 5: pal.index_switch_items.new()
for i, c_ in enumerate(((0.95, 0.10, 0.10, 1), (0.98, 0.78, 0.05, 1), (0.05, 0.35, 0.95, 1), (0.05, 0.75, 0.35, 1), (0.95, 0.20, 0.70, 1))):
    pal.inputs[i + 1].default_value = c_
Lk.new([o for o in rc.outputs if o.type == 'INT'][0], pal.inputs[0])
sa = N.new("GeometryNodeStoreNamedAttribute"); sa.data_type = 'FLOAT_COLOR'; sa.domain = 'INSTANCE'; sa.inputs["Name"].default_value = "conf_col"
Lk.new(iop.outputs[0], sa.inputs["Geometry"]); Lk.new(pal.outputs[0], sa.inputs["Value"])
Lk.new(sa.outputs[0], go.inputs[0])
md = conf.modifiers.new("GN_Confetti", 'NODES'); md.node_group = g2

# ================================================================== world, render, colour
w = bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.025, 0.05, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.3
sc.render.engine = 'CYCLES'; cy = sc.cycles
cy.samples = 24; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05; cy.adaptive_min_samples = 8
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
try:
    cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
except Exception: pass
cy.max_bounces = 6; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 4; cy.transparent_max_bounces = 12
cy.caustics_reflective = False; cy.caustics_refractive = False; cy.blur_glossy = 1.0
sc.render.use_persistent_data = True
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2
try: cy.texture_limit_render = '2048'
except Exception: pass
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: sc.view_settings.look = 'Punchy'
sc.view_settings.exposure = -0.3
sc.render.use_motion_blur = False
for L_ in ("L_IceKey", "L_BoxKey", "L_Stands", "L_StandsFill"):
    bpy.data.objects[L_].visible_glossy = False          # no light-panel reflections on the glass
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("BUILD_DONE", OUT, len(bpy.data.objects), "objects")
