"""SpiderBiteShot v002 stage A (from scratch): the sound stage, four characters (one model each), props, the spider, look.
blender -b --python 01_build.py -- <glb_dir> <ph_dir> <out.blend>

Layout (metres, Z up; every human rig stays at the world origin and moves by its root bone):
  PREP BENCH  x -3.6, y -0.4: a standing workbench (top z 0.90) under a hanging work lamp. A white enamel tray with the
              spider, a clamp stand whose wooden dowel reaches over the tray (the spider lowers itself from it), paint pots.
  FILM SET    around the origin: an A-frame step ladder (climbing side toward -y, top cap at y -0.55), the actor's table
              to the climber's right (x 0.6..1.3), the actor on a chair at x 1.62 facing -x with his LEFT hand flat on
              the table at the drop point D (x 0.82, y -0.50). A backdrop flat behind the actor, softboxes, a cine camera.
  VIDEO VILLAGE y -3.4: two director's chairs facing +y (DA KRAS FILMS on the chair backs), a monitor on a cart at y -2.55.
  CG DOME     a sphere around D (hidden except in the CGI beat): navy void with a glowing grid."""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "lib_build.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
GLB, PH, OUT = a[0], a[1], a[2]
PKG = os.path.dirname(HERE)
random.seed(19)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
END = 2749
sc.render.fps = 60
sc.frame_start, sc.frame_end = 1, END
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
LOGO_W = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_white.png"
LOGO_D = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_dark.png"

def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_CHAR, C_STAGE, C_SET, C_BENCH, C_VV, C_PROP, C_CG = (col(n) for n in ("CHAR", "STAGE", "SET", "BENCH", "VILLAGE", "PROPS", "CG"))
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)
    return o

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

SPEC = [  # name, gender, age, race, hair, skin, eyebrow, height, weight, clothes, hair colour, clothes tint, tee texture
    ("Wrangler", 1.0, 0.62, {"african": 0.80, "caucasian": 0.15, "asian": 0.05}, "short01/short01.mhclo",
     "young_african_male/young_african_male.mhmat", "eyebrow003/eyebrow003.mhclo", 0.58, 0.52,
     ["male_casualsuit02/male_casualsuit02.mhclo", "shoes03/shoes03.mhclo"], (0.04, 0.03, 0.02), (1.55, 0.55, 0.30), "male_casualsuit02"),
    ("Actor", 1.0, 0.42, {"caucasian": 0.85, "asian": 0.10, "african": 0.05}, "short02/short02.mhclo",
     "young_caucasian_male/young_caucasian_male.mhmat", "eyebrow001/eyebrow001.mhclo", 0.52, 0.42,
     ["male_casualsuit05/male_casualsuit05.mhclo", "shoes05/shoes05.mhclo"], (0.22, 0.12, 0.06), (1.0, 1.0, 1.0), None),
    ("Director", 0.0, 0.66, {"asian": 0.85, "caucasian": 0.15, "african": 0.0}, "ponytail01/ponytail01.mhclo",
     "young_asian_female/young_asian_female.mhmat", "eyebrow011/eyebrow011.mhclo", 0.45, 0.48,
     ["female_casualsuit01/female_casualsuit01.mhclo", "shoes01/shoes01.mhclo"], (0.04, 0.03, 0.03), (1.35, 0.45, 1.05), "female_casualsuit01"),
    ("Assistant", 1.0, 0.50, {"caucasian": 0.80, "african": 0.10, "asian": 0.10}, "short04/short04.mhclo",
     "young_caucasian_male2/young_caucasian_male2.mhmat", "eyebrow002/eyebrow002.mhclo", 0.55, 0.55,
     ["male_casualsuit01/male_casualsuit01.mhclo", "shoes02/shoes02.mhclo"], (0.30, 0.20, 0.10), (1.0, 1.0, 1.0), None),
]
RIGS = {}
for nm, g, ag, rc, hr, sk_, eb, ht, wt, cl, hcol, ctint, tee in SPEC:
    r_, b_ = human(nm, g, ag, rc, hr, sk_, eb, height=ht, weight=wt, muscle=0.5, clothes=cl)
    bake_keys(b_); eye_fix(r_)
    if g > 0.5: flatten_chest(r_, b_)
    RIGS[nm] = (r_, b_)
    for c in r_.children:
        if c.type != 'MESH': continue
        nl = c.name.lower()
        if any(k in nl for k in ("short", "ponytail", "eyebrow")):
            for m in c.data.materials: tint(m, hcol)
        if "suit" in nl:
            c.name = nm + ".clothes"
            for m in c.data.materials:
                for nd in m.node_tree.nodes:
                    if tee and nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower():
                        im_ = bpy.data.images.load(os.path.join(PKG, "assets/tex/tee_%s_diffuse.png" % tee)); im_.name = "tee_%s_diffuse" % tee
                        nd.image = im_; print("TEE print removed", nm)
                tint(m, ctint)
        if "teeth" in nl:
            for m in c.data.materials: tint(m, (1.5, 1.45, 1.4))
        if c.name.endswith(".body"):
            for m in c.data.materials: tint(m, (1.0, 0.88, 0.78))
        if "suit" in nl or "shoes" in nl or ".clothes" in c.name:
            so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
            i = c.modifiers.find("solid")
            while i > c.modifiers.find("Armature") + 1:
                c.modifiers.move(i, i - 1); i -= 1
        to_col(c, C_CHAR)
    to_col(r_, C_CHAR)
    for m in [m for c in r_.children if c.type == 'MESH' and "high-poly" in c.name for m in c.data.materials]:
        for n in m.node_tree.nodes:
            if n.type == 'GROUP' and "IrisMajorColor" in n.inputs:
                n.inputs["IrisMajorColor"].default_value = (0.13, 0.07, 0.03, 1); n.inputs["IrisMinorColor"].default_value = (0.05, 0.03, 0.01, 1)
eye_group_fix()
EG = bpy.data.node_groups.get("EnhancedEye")
for n in (EG.nodes if EG else []):
    if n.type == 'MATH' and abs(n.inputs[1].default_value - 0.92) < 1e-4: n.inputs[1].default_value = 0.96
# the actor's jacket: a saturated forest green over the dark shirt
for c in RIGS["Actor"][0].children:
    if c.name == "Actor.clothes":
        for m in c.data.materials: tint(m, (0.55, 1.25, 0.75))
    if c.name == "Assistant.clothes": pass

# ================================================================== materials
M_FLOOR = mat("M_StageFloor", (0.030, 0.040, 0.085), rough=0.32)
M_WALL_T = mat("M_WallTeal", (0.012, 0.16, 0.20), rough=0.8)
M_WALL_P = mat("M_WallPurple", (0.13, 0.025, 0.22), rough=0.8)
M_BLACK = mat("M_BlackMetal", (0.02, 0.02, 0.025), rough=0.4, metal=0.6)
M_ALU = mat("M_Alu", (0.75, 0.76, 0.78), rough=0.3, metal=1.0)
M_TRAY = mat("M_Enamel", (0.92, 0.93, 0.95), rough=0.22, coat=0.4)
M_TRAYRIM = mat("M_EnamelRim", (0.05, 0.18, 0.62), rough=0.25, coat=0.4)
M_WOOD = mat("M_Dowel", (0.55, 0.33, 0.15), rough=0.55)
M_RED = mat("M_PaintRed", (0.85, 0.02, 0.03), rough=0.25, coat=0.5)
M_BLUE = mat("M_PaintBlue", (0.02, 0.10, 0.85), rough=0.25, coat=0.5)
M_GLASSJAR = mat("M_JarBody", (0.9, 0.92, 0.95), rough=0.15, coat=0.6)
M_BACKDROP = mat("M_SetWall", (0.95, 0.42, 0.10), rough=0.75)
M_BACKTRIM = mat("M_SetTrim", (0.92, 0.88, 0.80), rough=0.5)
M_RUG = fabric("M_Rug", (0.45, 0.04, 0.10), scale=600)
M_CASE = mat("M_FlightCase", (0.03, 0.03, 0.035), rough=0.45)

def logo_mat(name, path, base=(0.03, 0.03, 0.035)):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path); tx.extension = 'CLIP'
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
    mx.inputs["A"].default_value = (*base, 1)
    nt.links.new(tx.outputs["Alpha"], mx.inputs["Factor"]); nt.links.new(tx.outputs["Color"], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = 0.5
    return m

# ================================================================== the stage
bpy.ops.mesh.primitive_plane_add(size=24, location=(0, -1, 0)); FL = bpy.context.active_object; FL.name = "STAGE_Floor"
FL.data.materials.append(M_FLOOR); to_col(FL, C_STAGE)
for nm, loc, rot, sz, m in (("STAGE_WallBack", (0, 6.5, 3.5), (math.radians(90), 0, 0), (24, 7), M_WALL_T),
                            ("STAGE_WallFront", (0, -9.0, 3.5), (math.radians(90), 0, 0), (24, 7), M_WALL_P),
                            ("STAGE_WallL", (-8.0, -1, 3.5), (math.radians(90), 0, math.radians(90)), (24, 7), M_WALL_P),
                            ("STAGE_WallR", (7.0, -1, 3.5), (math.radians(90), 0, math.radians(90)), (24, 7), M_WALL_T)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); w = bpy.context.active_object; w.name = nm
    w.scale = (sz[0], sz[1], 1); w.data.materials.append(m); to_col(w, C_STAGE)
# acoustic panels on the back wall (relief), and a ceiling of black
for i in range(-5, 6):
    for j in range(3):
        o = box("STAGE_Panel_%d_%d" % (i, j), (1.6, 0.12, 1.6), (i * 2.0, 6.42, 1.4 + j * 1.9), M_WALL_T, bevel=0.03)
        to_col(o, C_STAGE)
bpy.ops.mesh.primitive_plane_add(size=24, location=(0, -1, 7.0)); ce = bpy.context.active_object; ce.name = "STAGE_Ceiling"
ce.data.materials.append(mat("M_Ceiling", (0.01, 0.01, 0.015), rough=0.9)); to_col(ce, C_STAGE)

def import_glb(name, fn, target, axis=None, keep=None):
    o = imp(os.path.join(GLB, fn), name, target, axis, keep); soften(o); return o
def import_ph(name, sub, obj_names=None):
    p = os.path.join(PH, sub, sub + "_1k.blend")
    with bpy.data.libraries.load(p, link=False) as (da, db):
        db.objects = [n for n in da.objects if obj_names is None or n in obj_names]
    objs = [o for o in db.objects if o and o.type == 'MESH']
    for o in objs: sc.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    soften(o)
    return o

# truss across the stage at z 4.8 (three runs), with hanging film lights
for k, y in enumerate((-3.0, 0.2, 3.2)):
    for i in range(4):
        t = import_glb("STAGE_Truss_%d_%d" % (k, i), "truss.glb", 3.0, axis=0)
        t.location = (-4.5 + i * 3.0, y, 4.8 - 0.145); to_col(t, C_STAGE)
for k, (x, y) in enumerate(((-2.0, 0.2), (2.6, 0.2), (-5.0, 3.2), (1.0, 3.2), (4.5, -3.0))):
    l_ = cyl("STAGE_HangCan_%d" % k, 0.13, 0.32, (x, y, 4.35), M_BLACK, rot=(math.radians(35), 0, 0), bevel=0.01); to_col(l_, C_STAGE)
    g_ = cyl("STAGE_HangGlow_%d" % k, 0.105, 0.01, (x, y - 0.095, 4.21), mat("M_CanGlow_%d" % k, (1, 1, 1), emit=((1.0, 0.85, 0.6) if k % 2 else (0.6, 0.8, 1.0), 25.0)),
             rot=(math.radians(35), 0, 0)); to_col(g_, C_STAGE)
# a big parabolic light and softboxes as stage dressing
BL = import_glb("STAGE_BigLight", "biglight.glb", 3.0, axis=2); BL.location = (-5.8, 3.6, 0); BL.rotation_euler = (0, 0, math.radians(30)); to_col(BL, C_STAGE)
SB = []
for k, (x, y, yaw) in enumerate(((1.75, -1.45, 40), (-2.25, -0.2, -40), (-5.2, -2.2, 140))):
    s_ = import_glb("SET_Softbox_%d" % k, "softbox.glb", 2.1, axis=2); s_.location = (x, y, 0); s_.rotation_euler = (0, 0, math.radians(yaw))
    to_col(s_, C_SET); SB.append(s_)

# ================================================================== the prep bench (B1-B3)
BX, BY, BTOP = -3.6, -0.40, 0.90
BEN = import_ph("BENCH_Table", "WoodenTable_01")
d = BEN.dimensions.copy(); BEN.scale = (1.35 / d.x, 0.62 / d.y, BTOP / d.z); BEN.location = (BX, BY, 0)
bpy.ops.object.select_all(action='DESELECT'); BEN.select_set(True); bpy.context.view_layer.objects.active = BEN
bpy.ops.object.transform_apply(scale=True); to_col(BEN, C_BENCH)
BTOP = max((BEN.matrix_world @ v.co).z for v in BEN.data.vertices)
sc["BTOP"] = BTOP
# the tray: a white enamel tray with a blue rim (rounded, with a lip)
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
for v in bm.verts: v.co = Vector((v.co.x * 0.30, v.co.y * 0.22, v.co.z * 0.018 + 0.009))
top = [f for f in bm.faces if f.normal.z > 0.9][0]
r_ = bmesh.ops.inset_region(bm, faces=[top], thickness=0.012, depth=-0.014)
me = bpy.data.meshes.new("Tray"); bm.to_mesh(me); bm.free()
TRAY = bpy.data.objects.new("BENCH_Tray", me); sc.collection.objects.link(TRAY)
TRAY.location = (BX, BY - 0.05, BTOP)
bv = TRAY.modifiers.new("bev", 'BEVEL'); bv.width = 0.004; bv.segments = 3
TRAY.data.materials.append(M_TRAY); TRAY.data.materials.append(M_TRAYRIM)
for p in TRAY.data.polygons:
    p.use_smooth = True
    if p.center.z > 0.0175 and (abs(p.center.x) > 0.13 or abs(p.center.y) > 0.095): p.material_index = 1
to_col(TRAY, C_BENCH)
TRAY_TOP = BTOP + 0.004 + 0.0005        # the inner floor of the tray (0.018 - 0.014)
sc["TRAY_TOP"] = TRAY_TOP; sc["TRAY_C"] = (BX, BY - 0.05)
# clamp stand: heavy base, upright rod, a wooden dowel reaching over the tray (the spider hangs from its tip)
base_ = box("BENCH_ClampBase", (0.10, 0.08, 0.018), (BX + 0.26, BY + 0.14, BTOP + 0.009), M_BLACK, bevel=0.004)
rod_ = cyl("BENCH_ClampRod", 0.005, 0.34, (BX + 0.26, BY + 0.14, BTOP + 0.17), M_ALU)
clmp = box("BENCH_Clamp", (0.022, 0.022, 0.03), (BX + 0.26, BY + 0.14, BTOP + 0.315), M_BLACK, bevel=0.003)
DOW_A = Vector((BX + 0.26, BY + 0.14, BTOP + 0.315)); DOW_B = Vector((BX + 0.015, BY - 0.035, BTOP + 0.300))
dv = DOW_B - DOW_A
bpy.ops.mesh.primitive_cylinder_add(radius=0.0035, depth=dv.length, location=(DOW_A + DOW_B) / 2, vertices=16)
dow = bpy.context.active_object; dow.name = "BENCH_Dowel"; dow.data.materials.append(M_WOOD)
dow.rotation_mode = 'QUATERNION'; dow.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(dv.normalized())
for o in (base_, rod_, clmp, dow): bpy.data.objects.remove(o, do_unlink=True)
sc["DOWEL_TIP"] = DOW_B
# paint pots (red, blue) with lids off, a jar of brushes, a magnifier-free lamp
for k, (dx, dy, m) in enumerate(((-0.34, 0.08, M_RED), (-0.27, 0.13, M_BLUE))):
    j = cyl("BENCH_Pot_%d" % k, 0.022, 0.03, (BX + dx, BY + dy, BTOP + 0.015), M_GLASSJAR, bevel=0.002); to_col(j, C_BENCH)
    pnt = cyl("BENCH_PotPaint_%d" % k, 0.0195, 0.002, (BX + dx, BY + dy, BTOP + 0.027), m); to_col(pnt, C_BENCH)
    lid = cyl("BENCH_PotLid_%d" % k, 0.024, 0.008, (BX + dx + 0.05, BY + dy + 0.02, BTOP + 0.004), m, bevel=0.002); to_col(lid, C_BENCH)
TB = import_ph("BENCH_Toolbox", "metal_toolbox"); TB.location = (BX + 0.45, BY + 0.12, BTOP); TB.rotation_euler = (0, 0, math.radians(-12)); to_col(TB, C_BENCH)
LAMP = import_ph("BENCH_Lamp", "hanging_industrial_lamp")
LAMP.location = (BX - 0.02, BY - 0.12, 3.2); to_col(LAMP, C_BENCH)
lz = min((LAMP.matrix_world @ v.co).z for v in LAMP.data.vertices)
BULB = Vector((BX - 0.02, BY - 0.12, lz + 0.05)); sc["BULB"] = BULB
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.045, location=BULB); bulb = bpy.context.active_object; bulb.name = "BENCH_Bulb"
bulb.data.materials.append(mat("M_Bulb", (1, 0.9, 0.7), emit=((1.0, 0.86, 0.62), 60.0))); bpy.ops.object.shade_smooth(); to_col(bulb, C_BENCH)
# a frosted diffuser across the shade mouth: the camera rises into a warm glowing disc, not a dark shade
bpy.ops.mesh.primitive_circle_add(radius=0.20, location=(BULB.x, BULB.y, lz + 0.01), fill_type='NGON', vertices=48)
dfz = bpy.context.active_object; dfz.name = "BENCH_LampDiffuser"; dfz.visible_shadow = False
dfz.data.materials.append(mat("M_LampDiffuser", (1, 0.9, 0.75), emit=((1.0, 0.85, 0.6), 9.0))); to_col(dfz, C_BENCH)
lt = bpy.data.lights.new("BENCH_LampLight", 'SPOT'); lt.energy = 160; lt.spot_size = math.radians(110); lt.shadow_soft_size = 0.08
lt.color = (1.0, 0.86, 0.66)
LO = bpy.data.objects.new("BENCH_LampLight", lt); sc.collection.objects.link(LO); LO.location = BULB - Vector((0, 0, 0.05)); to_col(LO, C_BENCH)
# a rubber mat under the work area
mt = box("BENCH_Mat", (0.75, 0.45, 0.004), (BX, BY - 0.02, BTOP + 0.002), mat("M_CutMat", (0.02, 0.35, 0.18), rough=0.6), bevel=0.002)
to_col(mt, C_BENCH)
for o in (TRAY,): o.location.z = BTOP + 0.004
sc["TRAY_TOP"] = BTOP + 0.004 + 0.0045

# ================================================================== the film set (B4-B6)
# The step ladder's climbing side faces +y, so the handler on it faces -y (toward video village, his face reads).
# The actor sits at the table on the handler's right (-x), facing -y, his LEFT hand flat on the table at D.
LAD = import_glb("SET_Ladder", "ladder.glb", 1.83, axis=2)
to_col(LAD, C_SET)
# the ladder's base-colour texture carries small printed safety labels: blur them out (no readable text on screen)
import numpy as np
for m in LAD.data.materials:
    for n in (m.node_tree.nodes if m and m.node_tree else []):
        if n.type == 'TEX_IMAGE' and n.image and n.outputs["Color"].links and any(l.to_socket.name == "Base Color" for l in n.outputs["Color"].links):
            im = n.image; w_, h_ = im.size
            px = np.array(im.pixels[:], dtype=np.float32).reshape(h_, w_, 4)
            for _ in range(3):
                for ax in (0, 1):
                    acc = np.zeros_like(px)
                    for k in range(-6, 7): acc += np.roll(px, k, axis=ax)
                    px = acc / 13.0
            im2 = bpy.data.images.new("ladder_basecolor_clean", w_, h_, alpha=True)
            im2.pixels[:] = px.ravel(); im2.pack(); n.image = im2
            print("LADDER labels blurred", im.name)
LAD_X, LAD_Y = 0.0, -0.55
LAD.location = (LAD_X, LAD_Y, 0); LAD.rotation_euler = (0, 0, math.radians(90))
TAB = import_ph("SET_Table", "small_wooden_table_01")
d = TAB.dimensions.copy(); TAB.scale = (0.62 / d.x, 0.56 / d.y, 0.76 / d.z)
bpy.ops.object.select_all(action='DESELECT'); TAB.select_set(True); bpy.context.view_layer.objects.active = TAB
bpy.ops.object.transform_apply(scale=True); TAB.location = (-0.78, -0.47, 0); to_col(TAB, C_SET)
TTOP = max((TAB.matrix_world @ v.co).z for v in TAB.data.vertices); sc["TTOP"] = TTOP
CHR = import_ph("SET_Chair", "dining_chair_02")
CHR.location = (-0.74, 0.22, 0); CHR.rotation_euler = (0, 0, 0); to_col(CHR, C_SET)
sc["ACT_SEAT"] = (-0.74, 0.22)
rug = box("SET_Rug", (2.2, 1.9, 0.008), (-0.6, -0.25, 0.004), M_RUG, bevel=0.003); to_col(rug, C_SET)
# backdrop flat behind the actor: a painted wall with a window and two framed pictures
FLY = 0.95
fl_ = box("SET_Flat", (3.4, 0.06, 2.7), (-0.5, FLY, 1.35), M_BACKDROP, bevel=0.01); to_col(fl_, C_SET)
for nm, sz, loc in (("SET_FlatBase", (3.4, 0.08, 0.14), (-0.5, FLY - 0.04, 0.07)), ("SET_WinTop", (1.0, 0.05, 0.06), (0.35, FLY - 0.04, 2.15)),
                    ("SET_WinBot", (1.06, 0.08, 0.06), (0.35, FLY - 0.05, 1.15)), ("SET_WinL", (0.06, 0.05, 1.0), (-0.15, FLY - 0.04, 1.65)),
                    ("SET_WinR", (0.06, 0.05, 1.0), (0.85, FLY - 0.04, 1.65)), ("SET_WinMid", (0.04, 0.05, 1.0), (0.35, FLY - 0.04, 1.65))):
    o = box(nm, sz, loc, M_BACKTRIM, bevel=0.006); to_col(o, C_SET)
o = box("SET_WinSky", (0.96, 0.02, 0.96), (0.35, FLY - 0.02, 1.65), mat("M_WinSky", (0.25, 0.55, 1.0), emit=((0.35, 0.65, 1.0), 2.0)), bevel=0)
to_col(o, C_SET)
for k, (x, z) in enumerate(((-1.35, 1.60), (-0.85, 1.80))):
    o = box("SET_Frame_%d" % k, (0.34, 0.03, 0.44), (x, FLY - 0.04, z), mat("M_FrameGold_%d" % k, (0.8, 0.55, 0.12), rough=0.3, metal=0.8), bevel=0.01)
    to_col(o, C_SET)
    o = box("SET_FrameArt_%d" % k, (0.28, 0.01, 0.38), (x, FLY - 0.056, z), mat("M_Art_%d" % k, ((0.05, 0.35, 0.65) if k else (0.75, 0.2, 0.35)), rough=0.6), bevel=0)
    to_col(o, C_SET)
# the cine camera on its tripod, aimed at the actor (well clear of the camera's path to video village)
CC = import_glb("SET_CineCam", "cinecam.glb", 1.55, axis=2); CC.location = (-2.05, -1.55, 0); CC.rotation_euler = (0, 0, math.radians(-125))
to_col(CC, C_SET)
for m in CC.data.materials:
    if m and m.use_nodes: tint(m, (0.35, 0.35, 0.38))
# flight case with the DA KRAS FILMS logo (stencilled, white on black) right of the ladder, logo facing -y
CX, CY = 0.95, -0.15
FC = box("SET_FlightCase", (0.62, 0.42, 0.46), (CX, CY, 0.23), M_CASE, bevel=0.012); to_col(FC, C_SET)
for k, (dx, dy, dz) in enumerate(((1, 1, 1), (1, -1, 1), (-1, 1, 1), (-1, -1, 1), (1, 1, -1), (1, -1, -1), (-1, 1, -1), (-1, -1, -1))):
    o = box("SET_CaseCorner_%d" % k, (0.05, 0.05, 0.05), (CX + dx * 0.29, CY + dy * 0.19, 0.23 + dz * 0.21), M_ALU, bevel=0.008); to_col(o, C_SET)
for k, z in enumerate((0.03, 0.43)):
    o = box("SET_CaseEdge_%d" % k, (0.63, 0.43, 0.018), (CX, CY, z), M_ALU, bevel=0.004); to_col(o, C_SET)
bpy.ops.mesh.primitive_plane_add(size=1, location=(CX, CY - 0.2115, 0.24), rotation=(math.radians(90), 0, 0))
lg = bpy.context.active_object; lg.name = "SET_CaseLogo"; lg.scale = (0.50, 0.50 * 414 / 967, 1)
lg.data.materials.append(logo_mat("M_LogoCase", LOGO_W)); to_col(lg, C_SET)
sc["LOGO_CASE"] = lg.location.copy()
o = box("SET_Case2", (0.48, 0.34, 0.30), (CX + 0.1, CY + 0.42, 0.15), M_CASE, bevel=0.01); to_col(o, C_SET)
for k, (x, y) in enumerate(((1.5, 0.4), (-1.9, -2.6), (2.0, -2.4))):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.012, location=(x, y, 0.012))
    t_ = bpy.context.active_object; t_.name = "SET_Cable_%d" % k; t_.data.materials.append(M_BLACK); bpy.ops.object.shade_smooth(); to_col(t_, C_SET)
# the overhead key above the set: a large softbox panel (the camera leaves it at the start of B4)
OVH = Vector((-0.35, -0.75, 3.55)); sc["OVH"] = OVH
o = box("SET_OverheadFrame", (1.3, 1.3, 0.14), OVH + Vector((0, 0, 0.08)), M_BLACK, bevel=0.01); to_col(o, C_SET)
bpy.ops.mesh.primitive_plane_add(size=1.2, location=OVH); ov = bpy.context.active_object; ov.name = "SET_OverheadDiffuser"
ov.rotation_euler = (math.radians(180), 0, 0)
ov.data.materials.append(mat("M_OvhGlow", (1, 1, 1), emit=((1.0, 0.97, 0.92), 18.0))); to_col(ov, C_SET)
for k, (dx, dy) in enumerate(((0.6, 0.6), (-0.6, 0.6), (0.6, -0.6), (-0.6, -0.6))):
    o = cyl("SET_OvhCable_%d" % k, 0.004, 1.1, OVH + Vector((dx, dy, 0.7)), M_BLACK); to_col(o, C_SET)
al = bpy.data.lights.new("SET_KeyLight", 'AREA'); al.shape = 'SQUARE'; al.size = 1.2; al.energy = 520; al.color = (1.0, 0.96, 0.9)
AO = bpy.data.objects.new("SET_KeyLight", al); sc.collection.objects.link(AO); AO.location = OVH - Vector((0, 0, 0.02)); to_col(AO, C_SET)

# ================================================================== video village (B7-B8)
VX = -0.40
CART = import_ph("VV_Cart", "industrial_storage_cart")
d = CART.dimensions.copy(); s_ = 0.92 / d.z; CART.scale = (s_ * 0.75, s_, s_)
bpy.ops.object.select_all(action='DESELECT'); CART.select_set(True); bpy.context.view_layer.objects.active = CART
bpy.ops.object.transform_apply(scale=True); CART.location = (VX, -2.55, 0); CART.rotation_euler = (0, 0, 0); to_col(CART, C_VV)
CTOP = max((CART.matrix_world @ v.co).z for v in CART.data.vertices)
MON = import_glb("VV_Monitor", "monitor.glb", 0.62, axis=0)
MON.location = (VX, -2.55, CTOP); MON.rotation_euler = (0, 0, 0); to_col(MON, C_VV)
bpy.context.view_layer.update()
mb = [MON.matrix_world @ Vector(c) for c in MON.bound_box]
mzx = max(p.z for p in mb); mzn = min(p.z for p in mb)
from mathutils.bvhtree import BVHTree
_mb = BVHTree.FromPolygons([MON.matrix_world @ v.co for v in MON.data.vertices], [p.vertices[:] for p in MON.data.polygons])
zc = mzn + (mzx - mzn) * 0.62
hit_ = _mb.ray_cast(Vector((VX, -5.0, zc)), Vector((0, 1, 0)), 10.0)
SCR_W, SCR_H = 0.50, 0.28
SCR_C = Vector((VX, (hit_[0].y if hit_[0] is not None else -2.62) - 0.006, zc))
print("SCREEN front", SCR_C)
bpy.ops.mesh.primitive_plane_add(size=1, location=SCR_C, rotation=(math.radians(90), 0, 0))
scr = bpy.context.active_object; scr.name = "VV_Screen"; scr.scale = (SCR_W, SCR_H, 1); to_col(scr, C_VV)
bpy.ops.object.transform_apply(scale=True)
sc["SCR_C"] = SCR_C; sc["SCR_W"] = SCR_W; sc["SCR_H"] = SCR_H
# director's chairs (made here): X-frame wooden legs, armrests, black canvas seat and back, the logo on the back canvas
M_CHWOOD = mat("M_ChairWood", (0.55, 0.30, 0.12), rough=0.45, coat=0.3)
M_CANVAS = fabric("M_Canvas", (0.025, 0.025, 0.03), scale=1200)
M_CANLOGO = logo_mat("M_CanvasLogo", LOGO_W, base=(0.025, 0.025, 0.03))
def dir_chair(name, x, y):
    parts = []
    W_, Dp, SZ = 0.56, 0.44, 0.46
    for sx in (-1, 1):
        for a_ in (-1, 1):      # the X legs on each side (front-back crossing)
            L_ = math.hypot(Dp, SZ - 0.03)
            o = box(name + "_X%d%d" % (sx, a_), (0.028, 0.035, L_), (x + sx * W_ / 2, y, (SZ - 0.03) / 2), M_CHWOOD, bevel=0.006,
                    rot=(a_ * math.atan2(Dp, SZ - 0.03), 0, 0)); parts.append(o)
        o = box(name + "_Arm%d" % sx, (0.05, Dp + 0.06, 0.03), (x + sx * W_ / 2, y + 0.01, SZ + 0.24), M_CHWOOD, bevel=0.008); parts.append(o)
        o = box(name + "_ArmPostF%d" % sx, (0.028, 0.028, 0.24), (x + sx * W_ / 2, y + Dp / 2 - 0.02, SZ + 0.12), M_CHWOOD, bevel=0.006); parts.append(o)
        o = box(name + "_Back%d" % sx, (0.03, 0.03, 0.62), (x + sx * W_ / 2, y - Dp / 2 + 0.01, SZ + 0.25), M_CHWOOD, bevel=0.006); parts.append(o)
        o = box(name + "_Rail%d" % sx, (0.03, Dp, 0.035), (x + sx * W_ / 2, y, SZ - 0.02), M_CHWOOD, bevel=0.006); parts.append(o)
    for k_, yy in enumerate((y - Dp / 2 + 0.02, y + Dp / 2 - 0.02)):
        o = box(name + "_Stretch%d" % k_, (W_, 0.025, 0.025), (x, yy, 0.03), M_CHWOOD, bevel=0.005); parts.append(o)
    seat = box(name + "_Seat", (W_ - 0.02, Dp - 0.02, 0.012), (x, y, SZ - 0.004), M_CANVAS, bevel=0.003); parts.append(seat)
    back = box(name + "_Canvas", (W_ + 0.02, 0.012, 0.22), (x, y - Dp / 2 + 0.01, SZ + 0.43), M_CANVAS, bevel=0.003); parts.append(back)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y - Dp / 2 + 0.01 - 0.0075, SZ + 0.43), rotation=(math.radians(90), 0, 0))
    lg_ = bpy.context.active_object; lg_.name = name + "_Logo"; lg_.scale = (0.46, 0.46 * 414 / 967, 1); lg_.data.materials.append(M_CANLOGO)
    for o in parts + [lg_]: to_col(o, C_VV)
    return SZ, lg_
CHAIR_X = (VX - 0.38, VX + 0.38); CHAIR_Y = -3.45
for k, x in enumerate(CHAIR_X):
    SZ, lgo = dir_chair("VV_DirChair_%d" % k, x, CHAIR_Y)
sc["CHAIR_X"] = CHAIR_X; sc["CHAIR_Y"] = CHAIR_Y; sc["CHAIR_SEAT"] = SZ
# video village light: a small cool softbox above, and the monitor glow
vl = bpy.data.lights.new("VV_Light", 'AREA'); vl.size = 0.8; vl.energy = 140; vl.color = (0.75, 0.85, 1.0)
VLO = bpy.data.objects.new("VV_Light", vl); sc.collection.objects.link(VLO); VLO.location = (VX, -2.2, 2.4)
VLO.rotation_euler = (math.radians(-40), 0, 0); to_col(VLO, C_VV)

# ================================================================== the brush (made here): blue handle, steel ferrule, bristles
# local +X from the grip point toward the tip; the tip carries red and blue paint
def lathe(name, prof, mt, segs=24):
    bm_ = bmesh.new(); rings = []
    for x, r in prof:
        ring = []
        for i in range(segs):
            t = 2 * math.pi * i / segs; ring.append(bm_.verts.new((x, r * math.cos(t), r * math.sin(t))))
        rings.append(ring)
    for a_, b_ in zip(rings, rings[1:]):
        for i in range(segs):
            bm_.faces.new((a_[i], a_[(i + 1) % segs], b_[(i + 1) % segs], b_[i]))
    bm_.faces.new(rings[0][::-1]); bm_.faces.new(rings[-1])
    me_ = bpy.data.meshes.new(name); bm_.to_mesh(me_); bm_.free()
    o_ = bpy.data.objects.new(name, me_); sc.collection.objects.link(o_); o_.data.materials.append(mt)
    for p in o_.data.polygons: p.use_smooth = True
    return o_
M_HANDLE = mat("M_BrushHandle", (0.02, 0.22, 0.85), rough=0.25, coat=0.6)
M_FERR = mat("M_Ferrule", (0.8, 0.8, 0.82), rough=0.2, metal=1.0)
M_BRISTLE = bpy.data.materials.new("M_Bristle"); M_BRISTLE.use_nodes = True
nt = M_BRISTLE.node_tree; p_ = nt.nodes["Principled BSDF"]; p_.inputs["Roughness"].default_value = 0.45
tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); cr = nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(tc.outputs["Object"], sx.inputs[0]); nt.links.new(sx.outputs["X"], cr.inputs["Fac"])
cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (0.85, 0.62, 0.32, 1)
cr.color_ramp.elements[1].position = 0.205; cr.color_ramp.elements[1].color = (0.85, 0.62, 0.32, 1)
e_ = cr.color_ramp.elements.new(0.212); e_.color = (0.80, 0.02, 0.03, 1)
e_ = cr.color_ramp.elements.new(0.218); e_.color = (0.03, 0.12, 0.85, 1)
cr.color_ramp.interpolation = 'CONSTANT'
nt.links.new(cr.outputs["Color"], p_.inputs["Base Color"])
hdl = lathe("Brush_Handle", [(-0.150, 0.0001), (-0.149, 0.0022), (-0.120, 0.0030), (-0.040, 0.0042), (0.020, 0.0040), (0.034, 0.0036)], M_HANDLE)
fer = lathe("Brush_Ferrule", [(0.032, 0.0038), (0.034, 0.0040), (0.058, 0.0033), (0.060, 0.0031)], M_FERR)
bri = lathe("Brush_Bristles", [(0.058, 0.0028), (0.066, 0.0031), (0.074, 0.0026), (0.082, 0.0014), (0.088, 0.0001)], M_BRISTLE, segs=16)
bpy.ops.object.select_all(action='DESELECT')
for o in (hdl, fer, bri): o.select_set(True)
bpy.context.view_layer.objects.active = hdl; bpy.ops.object.join(); BRUSH = bpy.context.active_object; BRUSH.name = "Brush"
to_col(BRUSH, C_PROP)
sc["BRUSH_TIP"] = (0.088, 0, 0); sc["BRUSH_FERRULE"] = (0.050, 0, 0)

# ================================================================== the spider (rigged CC-BY model, its own walk/idle/attack actions)
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, "spiderA.glb"))
new = [o for o in bpy.data.objects if o not in before]
S_ARM = [o for o in new if o.type == 'ARMATURE'][0]; S_ARM.name = "Spider.rig"
S_ME = [o for o in new if o.type == 'MESH' and o.name.startswith("Object_9")][0]; S_ME.name = "Spider.body"
S_EYE = [o for o in new if o.type == 'MESH' and o.name.startswith("Object_10")][0]; S_EYE.name = "Spider.eyes"
EMPTIES = [o.name for o in new if o.type == 'EMPTY']
for o in [o for o in new if o.type == 'MESH' and o not in (S_ME, S_EYE)]: bpy.data.objects.remove(o, do_unlink=True)
SPIDER = bpy.data.objects.new("SPIDER", None); sc.collection.objects.link(SPIDER); SPIDER.empty_display_size = 0.03
for o in (S_ARM, S_ME, S_EYE):
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for n_ in EMPTIES:
    if n_ in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n_], do_unlink=True)
S_ARM.parent = SPIDER
# the glTF root correction is lost when the import's empties go: stand the spider up (legs down, head -y, feet at z 0)
S_ARM.matrix_parent_inverse = Matrix.Translation((0, 0, 0.26)) @ Matrix.Rotation(math.radians(90), 4, 'X')
for o in (S_ME, S_EYE):
    mw = o.matrix_world.copy(); o.parent = S_ARM; o.matrix_world = mw
for o in (S_ARM, S_ME, S_EYE): to_col(o, C_PROP)
to_col(SPIDER, C_PROP)
SPIDER.scale = (0.024, 0.024, 0.024)          # leg span about 6 cm, body about 1.8 cm
ad = S_ARM.animation_data
for a_ in bpy.data.actions: a_.use_fake_user = True
for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
ad.action = None
# rest-pose coordinates (spider space, the idle pose at its frame 0) as a mesh attribute, so the painted pattern sticks
ad.action = bpy.data.actions["Armature|idle"]
sc.frame_set(1); bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get(); ev_ = S_ME.evaluated_get(dg); m_ = ev_.to_mesh()
inv = SPIDER.matrix_world.inverted()
P0 = [inv @ (S_ME.matrix_world @ v.co) for v in m_.vertices]; ev_.to_mesh_clear()
at = S_ME.data.attributes.new("pose0", 'FLOAT_VECTOR', 'POINT')
for i, p in enumerate(P0): at.data[i].vector = p
ad.action = None
# spider material: the brown wolf-spider texture + the painted pattern (red with blue spots) on the abdomen, revealed
# front-to-back by the material value "Paint" (keyed in 02 as the brush strokes pass)
SM = S_ME.data.materials[0]; SM.name = "M_Spider"; nt = SM.node_tree; p_ = nt.nodes["Principled BSDF"]
tex = [n for n in nt.nodes if n.type == 'TEX_IMAGE'][0]
attr = nt.nodes.new("ShaderNodeAttribute"); attr.attribute_name = "pose0"; attr.attribute_type = 'GEOMETRY'
# pose0 is captured in the stood-up rig frame (02_animate); map it back to the model's own frame: (x, y, z) -> (x, z, -y)
_s0 = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(attr.outputs["Vector"], _s0.inputs[0])
_ny = nt.nodes.new("ShaderNodeMath"); _ny.operation = 'MULTIPLY'; _ny.inputs[1].default_value = -1.0; nt.links.new(_s0.outputs["Y"], _ny.inputs[0])
_c0 = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(_s0.outputs["X"], _c0.inputs["X"]); nt.links.new(_s0.outputs["Z"], _c0.inputs["Y"]); nt.links.new(_ny.outputs[0], _c0.inputs["Z"])
PV0 = _c0.outputs[0]
sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(PV0, sx.inputs[0])
# abdomen sphere test: centre (0, 0.32, 0.40) r 0.40, only the upper half (z > 0.22)
vm = nt.nodes.new("ShaderNodeVectorMath"); vm.operation = 'DISTANCE'; vm.inputs[1].default_value = (0.0, 0.33, 0.38)
nt.links.new(PV0, vm.inputs[0])
ab = nt.nodes.new("ShaderNodeMath"); ab.operation = 'LESS_THAN'; ab.inputs[1].default_value = 0.42; nt.links.new(vm.outputs["Value"], ab.inputs[0])
up = nt.nodes.new("ShaderNodeMath"); up.operation = 'GREATER_THAN'; up.inputs[1].default_value = 0.24; nt.links.new(sx.outputs["Z"], up.inputs[0])
m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; nt.links.new(ab.outputs[0], m1.inputs[0]); nt.links.new(up.outputs[0], m1.inputs[1])
# reveal: y < -0.06 + Paint * 0.85
pv = nt.nodes.new("ShaderNodeValue"); pv.name = "Paint"; pv.label = "Paint"; pv.outputs[0].default_value = 0.0
pm = nt.nodes.new("ShaderNodeMath"); pm.operation = 'MULTIPLY_ADD'; pm.inputs[1].default_value = 0.85; pm.inputs[2].default_value = -0.06
nt.links.new(pv.outputs[0], pm.inputs[0])
rv = nt.nodes.new("ShaderNodeMath"); rv.operation = 'LESS_THAN'; nt.links.new(sx.outputs["Y"], rv.inputs[0]); nt.links.new(pm.outputs[0], rv.inputs[1])
m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; nt.links.new(m1.outputs[0], m2.inputs[0]); nt.links.new(rv.outputs[0], m2.inputs[1])
# the pattern: blue spots (voronoi on the top-view coordinates) on red
vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 7.0; vo.feature = 'F1'
cm = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sx.outputs["X"], cm.inputs["X"]); nt.links.new(sx.outputs["Y"], cm.inputs["Y"])
nt.links.new(cm.outputs[0], vo.inputs["Vector"])
st = nt.nodes.new("ShaderNodeMath"); st.operation = 'LESS_THAN'; st.inputs[1].default_value = 0.30; nt.links.new(vo.outputs["Distance"], st.inputs[0])
pc = nt.nodes.new("ShaderNodeMix"); pc.data_type = 'RGBA'; pc.inputs["A"].default_value = (0.85, 0.02, 0.03, 1); pc.inputs["B"].default_value = (0.02, 0.12, 0.90, 1)
nt.links.new(st.outputs[0], pc.inputs["Factor"])
fin = nt.nodes.new("ShaderNodeMix"); fin.data_type = 'RGBA'
nt.links.new(m2.outputs[0], fin.inputs["Factor"]); nt.links.new(tex.outputs["Color"], fin.inputs["A"]); nt.links.new(pc.outputs["Result"], fin.inputs["B"])
lum_ = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(tex.outputs["Color"], lum_.inputs[0])
mod_ = nt.nodes.new("ShaderNodeMath"); mod_.operation = 'MULTIPLY_ADD'; mod_.inputs[1].default_value = 1.6; mod_.inputs[2].default_value = 0.45
nt.links.new(lum_.outputs[0], mod_.inputs[0])
pcm = nt.nodes.new("ShaderNodeMix"); pcm.data_type = 'RGBA'; pcm.blend_type = 'MULTIPLY'; pcm.inputs["Factor"].default_value = 1.0
nt.links.new(pc.outputs["Result"], pcm.inputs["A"]); nt.links.new(mod_.outputs[0], pcm.inputs["B"])
nt.links.new(pcm.outputs["Result"], fin.inputs["B"])
nt.links.new(fin.outputs["Result"], p_.inputs["Base Color"])
rg = nt.nodes.new("ShaderNodeMix"); rg.inputs["A"].default_value = 0.5; rg.inputs["B"].default_value = 0.42
nt.links.new(m2.outputs[0], rg.inputs["Factor"]); nt.links.new(rg.outputs["Result"], p_.inputs["Roughness"])
p_.inputs["Coat Weight"].default_value = 0.08
for n in nt.nodes:
    if n.type == 'NORMAL_MAP': n.inputs["Strength"].default_value = 0.4
# the silk thread: a hair-thin glowing strand that stretches from its anchor (an empty) to the spinneret
SPIN = bpy.data.objects.new("Spider.spinneret", None); sc.collection.objects.link(SPIN); SPIN.parent = SPIDER
SPIN.location = (0.0, 0.62, 0.30); SPIN.empty_display_size = 0.005; to_col(SPIN, C_PROP)
ANCH = bpy.data.objects.new("Silk.anchor", None); sc.collection.objects.link(ANCH); ANCH.empty_display_size = 0.005; to_col(ANCH, C_PROP)
bpy.ops.mesh.primitive_cylinder_add(radius=0.00022, depth=1.0, location=(0, 0, 0), vertices=6)
SILK = bpy.context.active_object; SILK.name = "Silk"
SILK.data.transform(Matrix.Translation((0, 0, 0.5)))     # base at the origin, +Z along the strand (Stretch To uses +Y)
SILK.data.transform(Matrix.Rotation(math.radians(-90), 4, 'X'))
SILK.data.materials.append(mat("M_Silk", (0.95, 0.97, 1.0), rough=0.2, emit=((0.9, 0.95, 1.0), 1.5)))
SILK.parent = ANCH; to_col(SILK, C_PROP)
stc = SILK.constraints.new('STRETCH_TO'); stc.target = SPIN; stc.volume = 'NO_VOLUME'; stc.rest_length = 1.0

# ================================================================== CG dome around the drop point (the CGI beat)
D = Vector((-0.60, -0.40, TTOP)); sc["D"] = D
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.55, location=D, segments=48, ring_count=24)
DOME = bpy.context.active_object; DOME.name = "CG_Dome"; bpy.ops.object.shade_smooth(); to_col(DOME, C_CG)
dm = bpy.data.materials.new("M_CGDome"); dm.use_nodes = True; nt = dm.node_tree
for n_ in list(nt.nodes):
    if n_.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n_)
em = nt.nodes.new("ShaderNodeEmission"); grd = nt.nodes.new("ShaderNodeTexBrick"); tc = nt.nodes.new("ShaderNodeTexCoord")
grd.inputs["Scale"].default_value = 18; grd.inputs["Mortar Size"].default_value = 0.02; grd.offset = 0.0
grd.inputs["Color1"].default_value = (0.006, 0.012, 0.045, 1); grd.inputs["Color2"].default_value = (0.006, 0.012, 0.045, 1)
grd.inputs["Mortar"].default_value = (0.0, 0.55, 1.0, 1)
nt.links.new(tc.outputs["Object"], grd.inputs["Vector"]); nt.links.new(grd.outputs["Color"], em.inputs["Color"])
em.inputs["Strength"].default_value = 1.0
nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"]); DOME.data.materials.append(dm)
# a grid floor laid on the table top inside the dome
bpy.ops.mesh.primitive_circle_add(radius=0.54, location=D + Vector((0, 0, 0.0012)), fill_type='NGON', vertices=64)
GF = bpy.context.active_object; GF.name = "CG_GridFloor"; to_col(GF, C_CG)
gm = bpy.data.materials.new("M_CGGrid"); gm.use_nodes = True; nt = gm.node_tree; p_ = nt.nodes["Principled BSDF"]
p_.inputs["Base Color"].default_value = (0.01, 0.02, 0.06, 1); p_.inputs["Roughness"].default_value = 0.4
grd = nt.nodes.new("ShaderNodeTexBrick"); tc = nt.nodes.new("ShaderNodeTexCoord")
grd.inputs["Scale"].default_value = 30; grd.inputs["Mortar Size"].default_value = 0.025; grd.offset = 0.0
grd.inputs["Color1"].default_value = (0, 0, 0, 1); grd.inputs["Color2"].default_value = (0, 0, 0, 1); grd.inputs["Mortar"].default_value = (0.0, 0.6, 1.0, 1)
nt.links.new(tc.outputs["Object"], grd.inputs["Vector"]); nt.links.new(grd.outputs["Color"], p_.inputs["Emission Color"])
p_.inputs["Emission Strength"].default_value = 2.0
GF.data.materials.append(gm)
for o in (DOME, GF):
    o.hide_render = True; o.hide_viewport = True

# ================================================================== world, look, render settings
w = bpy.data.worlds.new("W_Stage"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.010, 0.014, 0.030, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
sc.render.engine = 'CYCLES'
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: sc.view_settings.look = 'Punchy'
sc.view_settings.exposure = 0.0
sc.cycles.samples = 14; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.08
sc.cycles.use_denoising = True
sc.render.use_persistent_data = True
# rim lights for colour separation on the stage (magenta + cyan)
for nm, loc, rot, colr, en in (("STAGE_RimMagenta", (-2.5, 2.5, 3.0), (math.radians(60), 0, math.radians(-140)), (1.0, 0.25, 0.75), 260),
                               ("STAGE_RimCyan", (3.5, 1.8, 3.2), (math.radians(60), 0, math.radians(130)), (0.25, 0.8, 1.0), 260),
                               ("STAGE_Fill", (0.5, -5.0, 3.5), (math.radians(55), 0, 0), (0.85, 0.9, 1.0), 300)):
    l_ = bpy.data.lights.new(nm, 'AREA'); l_.size = 2.0; l_.energy = en; l_.color = colr
    lo = bpy.data.objects.new(nm, l_); sc.collection.objects.link(lo); lo.location = loc; lo.rotation_euler = rot; to_col(lo, C_STAGE)

sc["LAD"] = (LAD_X, LAD_Y)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("BUILD_DONE", OUT)
