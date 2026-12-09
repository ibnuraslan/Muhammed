"""SneezeSpine v001 stage A (from scratch): sets, characters (one model each), props, look.
blender -b --factory-startup --python 01_build.py -- <glb_dir> <out.blend>

Layout (metres, Z up; every rig stays at the world origin and moves by its root bone):
  LIVING   x -3..3, y -3..3 (h 2.7): the sofa against the back wall (y=+2.9) facing -Y, the window on the left wall,
           a pendant lamp (flash source to the OR). Nora stands at (0.15, 1.15) facing -Y at the start.
  SPINE    x=100 island: T12..L5 + sacrum (CC-BY scan set), rebuilt discs, cauda equina + nerve roots, gradient dome.
  OR       x=-60: table along X, the three-head surgical lamp, mint tile walls, the surgeon on the far (+Y) side.
  BED      x=60: the bed along X, the nightstand with pill bottles, a window with a tree, the framed logo print.
  PARK     y=200: lawn, path along -Y, maples, a bench, dandelions, open sky."""
import bpy, bmesh, sys, math, random, os, colorsys
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "lib_build.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT = a[0], a[1]
PKG = os.path.dirname(HERE)
random.seed(12)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 60
sc.frame_start, sc.frame_end = 1, 2680
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
LOGO_D = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_dark.png"
LOGO_W = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_white.png"
SX, OX, BX, PY = 100.0, -60.0, 60.0, 200.0

def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_CHAR, C_LIV, C_SP, C_OR, C_BED, C_PARK = [col(n) for n in ("CHAR", "LIVING", "SPINE", "OR", "BED", "PARK")]
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)
    return o
def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name
    return o
def plane(name, size, loc, rot, material):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(material); return o

# ================================================================== characters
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

NR_, NB_ = human("Nora", 0.0, 0.56, {"caucasian": 0.80, "asian": 0.10, "african": 0.10}, "ponytail01/ponytail01.mhclo",
                 "young_caucasian_female/young_caucasian_female.mhmat", "eyebrow010/eyebrow010.mhclo", height=0.48, weight=0.45,
                 muscle=0.45, clothes=["female_casualsuit01/female_casualsuit01.mhclo", "shoes01/shoes01.mhclo"])
SR_, SB_ = human("Surgeon", 1.0, 0.62, {"caucasian": 0.30, "asian": 0.10, "african": 0.60}, "short01/short01.mhclo",
                 "middleage_african_male/middleage_african_male.mhmat", "eyebrow002/eyebrow002.mhclo", height=0.58, weight=0.55,
                 muscle=0.55, clothes=["male_casualsuit02/male_casualsuit02.mhclo", "shoes03/shoes03.mhclo"])
for r, b in ((NR_, NB_), (SR_, SB_)):
    bake_keys(b); eye_fix(r)
flatten_chest(NR_, NB_, keep=0.55); flatten_chest(SR_, SB_)
TEXMAP = {"female_casualsuit01": "nora_tee_diffuse.png", "male_casualsuit02": "surg_scrubs_diffuse.png"}
for r_ in (NR_, SR_):
    for c in r_.children:
        if c.type != 'MESH': continue
        nl = c.name.lower()
        if "suit" in nl:
            for m in c.data.materials:
                for nd in m.node_tree.nodes:
                    if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower():
                        for k, fn in TEXMAP.items():
                            if k in nd.image.name:
                                im_ = bpy.data.images.load(os.path.join(PKG, "assets/tex", fn)); im_.name = fn.replace(".png", ""); nd.image = im_
                                print("TEX swapped", c.name, fn)
        if "suit" in nl or "shoes" in nl:
            so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
            i = c.modifiers.find("solid")
            while i > c.modifiers.find("Armature") + 1:
                c.modifiers.move(i, i - 1); i -= 1
        if "ponytail" in nl or ("eyebrow" in nl and r_ is NR_):
            for m in c.data.materials: tint(m, (0.80, 0.46, 0.26))     # auburn
        if "teeth" in nl:
            for m in c.data.materials: tint(m, (1.5, 1.45, 1.4))
        to_col(c, C_CHAR)
    to_col(r_, C_CHAR)
    for m in [m for c in r_.children if c.type == 'MESH' and "high-poly" in c.name for m in c.data.materials]:
        for n in m.node_tree.nodes:
            if n.type == 'GROUP' and "IrisMajorColor" in n.inputs:
                if r_ is NR_:
                    n.inputs["IrisMajorColor"].default_value = (0.10, 0.32, 0.20, 1); n.inputs["IrisMinorColor"].default_value = (0.05, 0.14, 0.08, 1)
                else:
                    n.inputs["IrisMajorColor"].default_value = (0.13, 0.07, 0.03, 1); n.inputs["IrisMinorColor"].default_value = (0.05, 0.03, 0.01, 1)
eye_group_fix()
EG = bpy.data.node_groups.get("EnhancedEye")
for n in (EG.nodes if EG else []):
    if n.type == 'MATH' and abs(n.inputs[1].default_value - 0.92) < 1e-4: n.inputs[1].default_value = 0.96

# surgeon: cap (from the scalp, his hair removed) and mask (from the lower face), both skinned to the head like the body
for c in list(SR_.children):
    if c.type == 'MESH' and "short01" in c.name.lower(): bpy.data.objects.remove(c, do_unlink=True)
M_CAP = fabric("M_ScrubCap", (0.08, 0.45, 0.62), scale=1200, bump=0.15)
M_MASK = fabric("M_Mask", (0.55, 0.78, 0.92), scale=1500, bump=0.12)
hb = SR_.data.bones["head"]; eyeL = SR_.data.bones["eye.L"].head_local; eyeR = SR_.data.bones["eye.R"].head_local
eye_z = (eyeL.z + eyeR.z) / 2; head_y = (eyeL.y + eyeR.y) / 2
CAP, _ = garment(SR_, SB_, "Surgeon.cap", lambda co, bn: in_region(bn, ("head",)) and co.z > eye_z + 0.040, [((0, 0, eye_z + 0.040), (0, 0, 1))],
                 0.010, M_CAP, thick=0.003, folds=0.002)
MASK, _ = garment(SR_, SB_, "Surgeon.mask", lambda co, bn: in_region(bn, HEADB) and (eye_z - 0.115) < co.z < (eye_z - 0.022) and co.y < head_y + 0.035,
                  [((0, 0, eye_z - 0.022), (0, 0, 1)), ((0, 0, eye_z - 0.115), (0, 0, 1)), ((0, head_y + 0.035, 0), (0, 1, 0))],
                  0.004, M_MASK, thick=0.002)
for o in (CAP, MASK): to_col(o, C_CHAR)

# ================================================================== shared materials
M_WHITE = mat("M_White", (0.9, 0.9, 0.88), rough=0.4)
M_STEEL = mat("M_Steel", (0.75, 0.77, 0.8), rough=0.25, metal=1.0)
M_WOOD = mat("M_Wood", (0.42, 0.22, 0.09), rough=0.45)
def emis(name, colr, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*colr, 1); e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"]); return m
def tiles(name, c1, c2, scale=12.0, mortar=0.02):
    m = mat(name, c1, rough=0.25, coat=0.3); nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = (*c1, 1); br.inputs["Color2"].default_value = (*[x * 0.92 for x in c1], 1)
    br.inputs["Mortar"].default_value = (*c2, 1); br.inputs["Scale"].default_value = scale; br.inputs["Mortar Size"].default_value = mortar
    br.offset = 0.0; br.inputs["Brick Width"].default_value = 0.5; br.inputs["Row Height"].default_value = 0.5
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], p.inputs["Base Color"])
    return m
def logo_decal(name, path, width, parent, loc, rot=(math.radians(90), 0, 0), c=None):
    lg = bpy.data.images.get(os.path.basename(path)) or bpy.data.images.load(path)
    lm = bpy.data.materials.get("M_Logo_" + os.path.basename(path))
    if not lm:
        lm = bpy.data.materials.new("M_Logo_" + os.path.basename(path)); lm.use_nodes = True; nt = lm.node_tree
        pb_ = nt.nodes["Principled BSDF"]; ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = lg; ti.extension = 'CLIP'
        nt.links.new(ti.outputs["Color"], pb_.inputs["Base Color"]); nt.links.new(ti.outputs["Alpha"], pb_.inputs["Alpha"])
        pb_.inputs["Roughness"].default_value = 0.6
        try: lm.surface_render_method = 'DITHERED'
        except Exception: pass
    asp = lg.size[0] / max(1, lg.size[1])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0), rotation=rot)
    d = bpy.context.active_object; d.name = name; d.scale = (width, width / asp, 1); bpy.ops.object.transform_apply(scale=True)
    d.data.materials.append(lm); d.visible_shadow = False
    if parent: d.parent = parent
    d.location = loc
    if c: to_col(d, c)
    return d
def area(name, loc, power, size, col_, target, shape='DISK', c=None, size_y=None):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.size = size; ld.color = col_; ld.shape = shape
    if size_y: ld.size_y = size_y
    o = bpy.data.objects.new(name, ld); (c or sc.collection).objects.link(o); o.location = loc
    d = Vector(target) - o.location; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o
def point(name, loc, power, col_, radius=0.05, c=None):
    ld = bpy.data.lights.new(name, 'POINT'); ld.energy = power; ld.color = col_; ld.shadow_soft_size = radius
    o = bpy.data.objects.new(name, ld); (c or sc.collection).objects.link(o); o.location = loc; return o
def room(prefix, x0, x1, y0, y1, h, M_wall, M_floor, M_ceil, c, skip=()):
    out = []
    out.append(to_col(plane(prefix + "_Floor", (x1 - x0, y1 - y0), ((x0 + x1) / 2, (y0 + y1) / 2, 0), (0, 0, 0), M_floor), c))
    out.append(to_col(plane(prefix + "_Ceil", (x1 - x0, y1 - y0), ((x0 + x1) / 2, (y0 + y1) / 2, h), (math.pi, 0, 0), M_ceil), c))
    walls = {"N": ((x1 - x0, h), ((x0 + x1) / 2, y1, h / 2), (math.radians(90), 0, math.pi)),
             "S": ((x1 - x0, h), ((x0 + x1) / 2, y0, h / 2), (math.radians(90), 0, 0)),
             "W": ((y1 - y0, h), (x0, (y0 + y1) / 2, h / 2), (math.radians(90), 0, math.radians(-90))),
             "E": ((y1 - y0, h), (x1, (y0 + y1) / 2, h / 2), (math.radians(90), 0, math.radians(90)))}
    for k, (sz, loc, rot) in walls.items():
        if k in skip: continue
        out.append(to_col(plane(prefix + "_Wall" + k, sz, loc, rot, M_wall), c))
    return out
def wall_with_window(prefix, axis_x, y0, y1, h, wy0, wy1, wz0, wz1, M_wall, c, facing=1):
    """a wall in the plane x=axis_x with a rectangular window opening (4 panels around it)"""
    parts = []
    def pn(nm, ya, yb, za, zb):
        o = plane(prefix + nm, (yb - ya, zb - za), (axis_x, (ya + yb) / 2, (za + zb) / 2), (math.radians(90), 0, math.radians(-90 * facing)), M_wall)
        parts.append(to_col(o, c))
    pn("_WinL", y0, wy0, 0, h); pn("_WinR", wy1, y1, 0, h); pn("_WinB", wy0, wy1, 0, wz0); pn("_WinT", wy0, wy1, wz1, h)
    return parts

# ================================================================== LIVING ROOM (origin)
M_LIV_WALL = mat("M_LivWall", (0.02, 0.28, 0.30), rough=0.7)
M_LIV_FLOOR = mat("M_LivFloor", (0.40, 0.19, 0.07), rough=0.35, coat=0.3)
wv_n = M_LIV_FLOOR.node_tree; br = wv_n.nodes.new("ShaderNodeTexWave"); br.inputs["Scale"].default_value = 3.0; br.inputs["Distortion"].default_value = 6
cr = wv_n.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.30, 0.13, 0.04, 1); cr.color_ramp.elements[1].color = (0.48, 0.24, 0.09, 1)
tcn = wv_n.nodes.new("ShaderNodeTexCoord"); wv_n.links.new(tcn.outputs["Object"], br.inputs["Vector"])
wv_n.links.new(br.outputs["Fac"], cr.inputs["Fac"]); wv_n.links.new(cr.outputs["Color"], wv_n.nodes["Principled BSDF"].inputs["Base Color"])
M_CEIL = mat("M_Ceil", (0.85, 0.82, 0.76), rough=0.8)
room("LIV", -3.0, 3.0, -3.2, 3.0, 2.7, M_LIV_WALL, M_LIV_FLOOR, M_CEIL, C_LIV, skip=("W",))
wall_with_window("LIV", -3.0, -3.2, 3.0, 2.7, -1.2, 1.2, 0.8, 2.3, M_LIV_WALL, C_LIV)
M_SKY = emis("M_SkyCard", (0.35, 0.70, 1.0), 2.5)
to_col(plane("LIV_SkyCard", (8, 5), (-6.0, 0.0, 1.8), (math.radians(90), 0, math.radians(-90)), M_SKY), C_LIV)
M_FRAME = mat("M_WinFrame", (0.92, 0.90, 0.85), rough=0.4)
for z in (0.8, 2.3):
    to_col(box("LIV_WinSill", (0.14, 2.5, 0.06), (-2.96, 0.0, z), M_FRAME), C_LIV)
for y in (-1.2, 0.0, 1.2):
    to_col(box("LIV_WinMull", (0.10, 0.06, 1.5), (-2.97, y, 1.55), M_FRAME), C_LIV)
# rug, sofa, coffee table, floor lamp, plant pots, wall art, pendant lamp
M_RUG = mat("M_Rug", (0.70, 0.22, 0.08), rough=0.9, sheen=0.4)
rug = to_col(box("LIV_Rug", (3.0, 2.1, 0.012), (0.2, 0.9, 0.006), M_RUG, bevel=0.004), C_LIV)
SOFA = imp(os.path.join(GLB, "sofa.glb"), "LIV_Sofa", 2.1, axis=1)
SOFA.rotation_euler = (0, 0, math.radians(90)); SOFA.location = (0.2, 2.42, 0.0)
M_SOFA = fabric("M_Sofa", (0.95, 0.62, 0.08), scale=600, bump=0.2)
SOFA.data.materials.clear(); SOFA.data.materials.append(M_SOFA); to_col(SOFA, C_LIV)
bpy.context.view_layer.update()
# the logo cushion (a soft square cushion standing against the left arm, its face toward the room)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); CUSH = bpy.context.active_object; CUSH.name = "LIV_LogoCushion"
CUSH.scale = (0.46, 0.14, 0.46); bpy.ops.object.transform_apply(scale=True)
bm = bmesh.new(); bm.from_mesh(CUSH.data); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=10, use_grid_fill=True); bm.to_mesh(CUSH.data); bm.free()
cs_ = CUSH.modifiers.new("cast", 'CAST'); cs_.factor = 0.28
sd_ = CUSH.modifiers.new("sub", 'SUBSURF'); sd_.levels = 1; sd_.render_levels = 2
CUSH.data.materials.append(fabric("M_Cushion", (0.95, 0.93, 0.88), scale=900, bump=0.15))
for p in CUSH.data.polygons: p.use_smooth = True
to_col(CUSH, C_LIV)
sc["CUSH_SPEC"] = (0.0,)
TABLE = [box("LIV_TableTop", (1.1, 0.6, 0.05), (0, 0, 0.42), M_WOOD, bevel=0.01)]
for dx in (-0.48, 0.48):
    for dy in (-0.23, 0.23): TABLE.append(cyl("LIV_TableLeg", 0.022, 0.40, (dx, dy, 0.2), M_WOOD))
TBL = join(TABLE, "LIV_Table"); TBL.location = (0.55, -0.25, 0); to_col(TBL, C_LIV)
M_MUG = mat("M_Mug", (0.05, 0.35, 0.85), rough=0.25, coat=0.5)
mug = cyl("LIV_Mug", 0.042, 0.10, (0.75, -0.30, 0.50), M_MUG); to_col(mug, C_LIV)
# floor lamp
M_SHADE = mat("M_Shade", (1.0, 0.85, 0.55), rough=0.6, emit=((1.0, 0.75, 0.4), 1.5))
fl = [cyl("LIV_LampPole", 0.015, 1.5, (0, 0, 0.75), M_STEEL), cyl("LIV_LampBase", 0.16, 0.03, (0, 0, 0.015), M_STEEL, bevel=0.005),
      cyl("LIV_LampShade", 0.22, 0.30, (0, 0, 1.55), M_SHADE)]
FL = join(fl, "LIV_FloorLamp"); FL.location = (2.35, 2.45, 0); to_col(FL, C_LIV)
# plant: pot + leaf fan
M_POT = mat("M_Pot", (0.85, 0.35, 0.12), rough=0.5)
M_LEAF = mat("M_Leaf", (0.05, 0.45, 0.10), rough=0.45, sss=0.1)
pp = [cyl("LIV_Pot", 0.2, 0.42, (0, 0, 0.21), M_POT, bevel=0.01)]
for i in range(14):
    ang = i * 2.4; ln = 0.55 + 0.25 * random.random()
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=12, ring_count=8)
    lf = bpy.context.active_object; lf.scale = (0.05, 0.13, 0.012); bpy.ops.object.transform_apply(scale=True)
    lf.data.transform(Matrix.Translation((0, 0.13, 0)))
    lf.rotation_euler = (math.radians(-55 + 25 * random.random()), 0, ang); lf.location = (0, 0, 0.42 + 0.1 * random.random())
    lf.scale = (ln * 3, ln * 3, ln * 3); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    lf.data.materials.append(M_LEAF); pp.append(lf)
PLANT = join(pp, "LIV_Plant"); PLANT.location = (-2.45, 2.45, 0); to_col(PLANT, C_LIV)
for p in PLANT.data.polygons: p.use_smooth = True
# wall art: two framed abstract prints on the back wall (colour blocks, no text)
for i, (x, colr) in enumerate(((-1.6, (0.95, 0.75, 0.10)), (2.0, (0.85, 0.15, 0.45)))):
    fr = box("LIV_ArtFrame%d" % i, (0.62, 0.04, 0.82), (x, 2.97, 1.65), mat("M_ArtFrame", (0.08, 0.06, 0.05), rough=0.4), bevel=0.006)
    art = plane("LIV_Art%d" % i, (0.54, 0.74), (x, 2.945, 1.65), (math.radians(90), 0, math.pi), mat("M_Art%d" % i, colr, rough=0.6))
    to_col(fr, C_LIV); to_col(art, C_LIV)
# pendant lamp (the flash source to the OR)
M_BULB = emis("M_Bulb", (1.0, 0.85, 0.6), 25.0)
pd = [cyl("LIV_PendCord", 0.006, 0.55, (0, 0, 2.7 - 0.275), M_STEEL),
      cyl("LIV_PendShade", 0.24, 0.16, (0, 0, 2.7 - 0.62), mat("M_PendShade", (0.05, 0.05, 0.06), rough=0.3, metal=0.5))]
PEND = join(pd, "LIV_Pendant"); PEND.location = (0.25, 0.6, 0); to_col(PEND, C_LIV)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(0.25, 0.6, 2.7 - 0.70)); LBULB = bpy.context.active_object
LBULB.name = "LIV_PendBulb"; LBULB.data.materials.append(M_BULB); to_col(LBULB, C_LIV)
sc["LIV_BULB"] = tuple(LBULB.location)
# lights: sun through the window (warm), soft room fill, pendant glow
sun = bpy.data.lights.new("LIV_SunL", 'AREA'); sun.energy = 1400; sun.size = 2.5; sun.color = (1.0, 0.88, 0.70)
so = bpy.data.objects.new("LIV_SunL", sun); C_LIV.objects.link(so); so.location = (-5.0, -0.6, 3.2)
so.rotation_euler = (Vector((0.4, 1.0, 0.9)) - so.location).to_track_quat('-Z', 'Y').to_euler()
area("LIV_Fill", (1.5, -2.6, 2.3), 380, 2.5, (0.85, 0.92, 1.0), (0.2, 1.5, 1.0), c=C_LIV)
area("LIV_Rim", (2.4, 2.6, 2.4), 160, 1.0, (1.0, 0.75, 0.5), (0.2, 1.3, 1.2), c=C_LIV)
point("LIV_PendL", (0.25, 0.6, 1.92), 40, (1.0, 0.8, 0.55), c=C_LIV)

# ================================================================== SPINE ISLAND (x=100)
SZ = 1.0
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, "spineCol.glb"))
new = [o for o in bpy.data.objects if o not in before]
KEEP_V = ("_T11_", "_T12_", "_L01_", "_L02_", "_L03_", "_L04_", "_L05_", "_Sacrum_")
for o in new:
    if o.type == 'MESH':
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for o in list(new):
    if o.type != 'MESH': bpy.data.objects.remove(o, do_unlink=True); continue
VERTS = {}; DISCS_SRC = []
for o in [o for o in bpy.data.objects if o not in before]:
    nm = o.name
    hit = [k for k in KEEP_V if k in nm]
    if hit and "Male_Skeletal" in nm:
        VERTS[hit[0].strip("_")] = o
    elif "discs" in nm:
        DISCS_SRC.append(o)
    else:
        bpy.data.objects.remove(o, do_unlink=True)
for o in list(VERTS.values()) + DISCS_SRC:
    o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
# keep only the discs between kept vertebrae: their centre z inside the kept range
def cen(o): return sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
for d in DISCS_SRC: bpy.data.objects.remove(d, do_unlink=True)
DISCS_SRC = []
# move the set: L4/L5 disc space to (SX, 0, 1.0), scale cm -> m
ORD = ["T11", "T12", "L01", "L02", "L03", "L04", "L05", "Sacrum"]
c45 = (cen(VERTS["L04"]) + cen(VERTS["L05"])) / 2
S3 = 3.0
TM = Matrix.Translation((SX, 0, 1.0)) @ Matrix.Scale(0.01 * S3, 4) @ Matrix.Translation(-c45)
M_BONE = mat("M_Bone", (0.93, 0.86, 0.70), rough=0.38, sss=0.05, coat=0.25)
for k, o in VERTS.items():
    o.data.transform(TM); o.name = "SP_" + k
    o.data.materials.clear(); o.data.materials.append(M_BONE)
    for p in o.data.polygons: p.use_smooth = True
    to_col(o, C_SP)
# rebuilt discs, fitted between the real endplates: rays from the gap hit the lower body's top and the upper body's
# bottom endplate; the outline follows the body cross-section; the side wall bulges a little (annulus, ring bands)
M_ANN = mat("M_Annulus", (0.55, 0.78, 0.98), rough=0.25, coat=0.6, sss=0.1)
nt = M_ANN.node_tree; wvb = nt.nodes.new("ShaderNodeTexWave"); wvb.wave_type = 'RINGS'; wvb.inputs["Scale"].default_value = 6
crb = nt.nodes.new("ShaderNodeValToRGB"); crb.color_ramp.elements[0].color = (0.40, 0.62, 0.95, 1); crb.color_ramp.elements[1].color = (0.82, 0.93, 1.0, 1)
tcb = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tcb.outputs["Object"], wvb.inputs["Vector"]); nt.links.new(wvb.outputs["Fac"], crb.inputs["Fac"])
nt.links.new(crb.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
M_NUC = mat("M_Nucleus", (1.0, 0.78, 0.08), rough=0.15, coat=0.8, sss=0.2)
from mathutils.bvhtree import BVHTree
def bvh_of(o):
    return BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
BV = {k: bvh_of(o) for k, o in VERTS.items()}
def body_info(o):
    ys = [v.co.y for v in o.data.vertices]; y0, y1 = min(ys), max(ys)
    xc = sum(v.co.x for v in o.data.vertices) / len(o.data.vertices)
    band = [v.co for v in o.data.vertices if v.co.y < y0 + 0.36 * (y1 - y0) and abs(v.co.x - xc) < 0.026 * S3]
    return y0, y1, xc, band
DISC = {}
for up, lo in zip(ORD[:-1], ORD[1:]):
    U, L = VERTS[up], VERTS[lo]
    _, _, xcu, bu = body_info(U); y0l, y1l, xcl, bl_ = body_info(L)
    zu = min(p.z for p in bu); zl = max(p.z for p in bl_)
    yc = sum(p.y for p in bl_) / len(bl_); xc = (xcu + xcl) / 2
    zmid = (zu + zl) / 2
    step = 0.0012 * S3; cells = []
    for i in range(-30, 31):
        for j in range(-30, 31):
            x, y = xc + i * step, yc + j * step
            hu = BV[up].ray_cast(Vector((x, y, zmid - 0.03 * S3)), Vector((0, 0, 1)), 0.08 * S3)
            hl = BV[lo].ray_cast(Vector((x, y, zmid + 0.03 * S3)), Vector((0, 0, -1)), 0.08 * S3)
            if hu[0] is None or hl[0] is None: continue
            if not (hl[0].z < hu[0].z and hu[0].z - hl[0].z < 0.025 * S3): continue
            if abs(hu[0].z - zmid) > 0.02 * S3 or abs(hl[0].z - zmid) > 0.02 * S3: continue
            cells.append((x, y, hl[0].z, hu[0].z))
    if len(cells) < 20:
        print("DISC_FAIL", up, lo, len(cells)); continue
    cx = sum(c_[0] for c_ in cells) / len(cells); cy = sum(c_[1] for c_ in cells) / len(cells)
    NA = 48; rad = [0.0] * NA
    for x, y, _, _ in cells:
        ang = math.atan2(y - cy, x - cx); k = int(((ang + math.pi) / (2 * math.pi)) * NA) % NA
        rad[k] = max(rad[k], math.hypot(x - cx, y - cy))
    for _ in range(2):
        rad = [max(rad[k], 0.6 * max(rad[(k - 1) % NA], rad[(k + 1) % NA])) for k in range(NA)]
    rad = [(rad[(k - 1) % NA] + 2 * rad[k] + rad[(k + 1) % NA]) / 4 for k in range(NA)]
    ring = []
    for k in range(NA):
        ang = -math.pi + (k + 0.5) * 2 * math.pi / NA; r = rad[k] * 0.97
        x, y = cx + r * math.cos(ang), cy + r * math.sin(ang)
        near = min(cells, key=lambda c_: (c_[0] - x) ** 2 + (c_[1] - y) ** 2)
        hu = BV[up].ray_cast(Vector((x, y, zmid - 0.03 * S3)), Vector((0, 0, 1)), 0.08 * S3)
        hl = BV[lo].ray_cast(Vector((x, y, zmid + 0.03 * S3)), Vector((0, 0, -1)), 0.08 * S3)
        zt = hu[0].z if hu[0] is not None and abs(hu[0].z - near[3]) < 0.004 * S3 else near[3]
        zb = hl[0].z if hl[0] is not None and abs(hl[0].z - near[2]) < 0.004 * S3 else near[2]
        ring.append((x, y, zb - 0.0004 * S3, zt + 0.0004 * S3, ang))
    me = bpy.data.meshes.new("SP_Disc_%s_%s" % (up, lo)); bm = bmesh.new()
    NR = 6; rows = []
    for t in range(NR + 1):
        u = t / NR; row = []
        for x, y, zb, zt, ang in ring:
            bul = 1.0 + 0.07 * math.sin(math.pi * u)
            row.append(bm.verts.new((cx + (x - cx) * bul, cy + (y - cy) * bul, zb + (zt - zb) * u)))
        rows.append(row)
    for t in range(NR):
        for k in range(NA):
            bm.faces.new((rows[t][k], rows[t][(k + 1) % NA], rows[t + 1][(k + 1) % NA], rows[t + 1][k]))
    zcb = sum(r_[2] for r_ in ring) / NA; zct = sum(r_[3] for r_ in ring) / NA
    cb = bm.verts.new((cx, cy, zcb)); ct = bm.verts.new((cx, cy, zct))
    for k in range(NA):
        bm.faces.new((rows[0][(k + 1) % NA], rows[0][k], cb)); bm.faces.new((rows[NR][k], rows[NR][(k + 1) % NA], ct))
    bm.normal_update(); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(me.name, me); C_SP.objects.link(o)
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(M_ANN)
    nrm = (Vector((cx, cy, zct)) - Vector((cx, cy, zcb))).normalized()
    c = Vector((cx, cy, (zcb + zct) / 2))
    post = Vector((0, 1, 0)); post = (post - nrm * post.dot(nrm)).normalized(); lat = post.cross(nrm).normalized()
    ep = max(r_[1] for r_ in ring) - cy; el = (max(r_[0] for r_ in ring) - min(r_[0] for r_ in ring)) / 2
    DISC[(up, lo)] = dict(obj=o, c=c, n=nrm, post=post, lat=lat, ep=ep, el=el, en=(zct - zcb) / 2)
    print("DISC", up, lo, "cells", len(cells), [round(x_, 3) for x_ in c], "ep", round(ep, 4), "el", round(el, 4), "h", round(zct - zcb, 4))
for d in DISCS_SRC: bpy.data.objects.remove(d, do_unlink=True)
H45 = DISC[("L04", "L05")]
sc["SP45"] = dict(c=tuple(H45["c"]), n=tuple(H45["n"]), post=tuple(H45["post"]), lat=tuple(H45["lat"]), ep=H45["ep"], el=H45["el"], en=H45["en"])
# the herniated nucleus: a gel bead that is pushed out of the back of the L4-L5 annulus (scaled/keyed in stage B)
c, n_, po, la = H45["c"], H45["n"], H45["post"], H45["lat"]
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=32, ring_count=16)
HERN = bpy.context.active_object; HERN.name = "SP_Herniation"
bm = bmesh.new(); bm.from_mesh(HERN.data)
for v in bm.verts:
    v.co.x *= 0.55; v.co.z *= 0.40
    if v.co.y < 0: v.co.y *= 0.4
bm.to_mesh(HERN.data); bm.free()
HERN.data.materials.append(M_NUC)
for p in HERN.data.polygons: p.use_smooth = True
R = Matrix((la, po, n_)).transposed().to_4x4()
HERN.matrix_world = Matrix.Translation(c + po * (H45["ep"] * 0.80) + la * (H45["el"] * 0.30)) @ R @ Matrix.Scale(0.012 * S3, 4)
sm_ = HERN.modifiers.new("sub", 'SUBSURF'); sm_.levels = 1; sm_.render_levels = 2
to_col(HERN, C_SP)
sc["HERN_M"] = [list(r) for r in HERN.matrix_world]
# cauda equina (thecal sac) down the canal + nerve roots out of each foramen, both sides
M_NERVE = mat("M_Nerve", (1.0, 0.82, 0.12), rough=0.3, coat=0.4, sss=0.15)
M_NERVE_HOT = mat("M_NerveHot", (1.0, 0.82, 0.12), rough=0.3, coat=0.4, emit=((1.0, 0.05, 0.02), 0.0))
M_SAC = mat("M_ThecalSac", (0.95, 0.80, 0.30), rough=0.3, coat=0.4)
def tube(name, pts, radii, material, res=6, bev=10):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1.0; cu.bevel_resolution = bev // 2
    cu.resolution_u = res; cu.use_fill_caps = True
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = min(4, len(pts))
    for i, (p, r) in enumerate(zip(pts, radii)):
        sp.points[i].co = (*p, 1); sp.points[i].radius = r
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.data.materials.append(material)
    return to_col(o, C_SP)
canal = []
for (up, lo), D in sorted(DISC.items(), key=lambda kv: -kv[1]["c"].z):
    canal.append((D["c"] + D["post"] * (D["ep"] + 0.011 * S3), D))
canal_pts = [canal[0][0] + canal[0][1]["n"] * 0.035 * S3] + [p for p, _ in canal] + [canal[-1][0] - canal[-1][1]["n"] * 0.03 * S3]
pass  # (cauda equina not drawn: the roots start inside the canal)
ROOTS = {}
for (up, lo), D in DISC.items():
    for side, sg in (("R", 1), ("L", -1)):
        base = D["c"] + D["post"] * (D["ep"] + 0.010 * S3) + D["n"] * 0.004 * S3
        p1 = D["c"] + D["post"] * (D["ep"] + 0.002 * S3) + D["lat"] * sg * (D["el"] * 0.62) + D["n"] * 0.010 * S3
        p2 = D["c"] + D["post"] * (D["ep"] * 0.55) + D["lat"] * sg * (D["el"] * 1.25) - D["n"] * 0.004 * S3
        p3 = D["c"] + D["post"] * (D["ep"] * 0.05) + D["lat"] * sg * (D["el"] * 1.60) - D["n"] * 0.016 * S3
        p4 = D["c"] - D["post"] * (D["ep"] * 0.25) + D["lat"] * sg * (D["el"] * 1.85) - D["n"] * 0.032 * S3
        hot = (up, lo) == ("L04", "L05") and side == "R"
        o = tube("SP_Root_%s_%s" % (up, side), [base, p1, p2, p3, p4], [x_ * S3 for x_ in (0.0028, 0.0030, 0.0030, 0.0024, 0.0014)], M_NERVE_HOT if hot else M_NERVE)
        ROOTS[(up, side)] = o
# soft red muscle flanks either side (psoas-like, fibrous), out of the camera's main side
M_MUSC = mat("M_Muscle", (0.80, 0.16, 0.18), rough=0.35, coat=0.3, sss=0.1)
nt = M_MUSC.node_tree; wvm = nt.nodes.new("ShaderNodeTexWave"); wvm.inputs["Scale"].default_value = 90; wvm.bands_direction = 'Z'
bpm = nt.nodes.new("ShaderNodeBump"); bpm.inputs["Strength"].default_value = 0.3
tcm = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tcm.outputs["Object"], wvm.inputs["Vector"])
nt.links.new(wvm.outputs["Fac"], bpm.inputs["Height"]); nt.links.new(bpm.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
# gradient dome
bpy.ops.mesh.primitive_uv_sphere_add(radius=3.0, segments=48, ring_count=24, location=(SX, 0, 1.0))
DOME = bpy.context.active_object; DOME.name = "SP_Dome"
for p in DOME.data.polygons: p.use_smooth = True
md = bpy.data.materials.new("M_SpDome"); md.use_nodes = True; nt = md.node_tree
for n in list(nt.nodes):
    if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); mr = nt.nodes.new("ShaderNodeMapRange")
mr.inputs["From Min"].default_value = -1.0; mr.inputs["From Max"].default_value = 1.0
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.75, 0.93, 1.0, 1); cr.color_ramp.elements[1].color = (0.0, 0.42, 0.85, 1)
cr.color_ramp.elements[1].position = 0.85
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0
nt.links.new(tc.outputs["Normal"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], cr.inputs["Fac"])
nt.links.new(cr.outputs["Color"], em.inputs["Color"]); nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
DOME.data.materials.append(md); DOME.visible_shadow = False; DOME.visible_diffuse = False
for f_ in DOME.data.polygons: f_.flip() if False else None
to_col(DOME, C_SP)
area("SP_Key", (SX + 0.6, -0.9, 1.9), 60, 0.8, (1.0, 0.95, 0.88), (SX, 0, 1.0), c=C_SP)
area("SP_Fill", (SX - 0.9, -0.5, 1.2), 25, 1.2, (0.7, 0.85, 1.0), (SX, 0, 1.0), c=C_SP)
area("SP_Rim", (SX + 0.2, 1.0, 1.6), 40, 0.8, (1.0, 0.9, 0.8), (SX, 0, 1.0), c=C_SP)
# the PEEK cage (keyed in stage B): a hollow rectangular implant with saw-tooth ridges, turquoise plastic
M_PEEK = mat("M_PEEK", (0.0, 0.62, 0.58), rough=0.32, coat=0.3)
bpy.ops.mesh.primitive_cube_add(size=1)
CAGE = bpy.context.active_object; CAGE.name = "SP_Cage"
CAGE.scale = (H45["el"] * 1.25, H45["ep"] * 0.55, H45["en"] * 1.7); bpy.ops.object.transform_apply(scale=True)
bpy.ops.mesh.primitive_cube_add(size=1); hole = bpy.context.active_object
hole.scale = (H45["el"] * 0.6, H45["ep"] * 0.30, H45["en"] * 4); bpy.ops.object.transform_apply(scale=True)
bo = CAGE.modifiers.new("hole", 'BOOLEAN'); bo.object = hole; bo.operation = 'DIFFERENCE'
bpy.context.view_layer.objects.active = CAGE; bpy.ops.object.modifier_apply(modifier="hole")
bpy.data.objects.remove(hole, do_unlink=True)
bv = CAGE.modifiers.new("bev", 'BEVEL'); bv.width = 0.0008 * S3; bv.segments = 2
wvc = bpy.data.textures.new("CageRidges", 'WOOD'); wvc.wood_type = 'BANDS'; wvc.noise_basis_2 = 'SAW'; wvc.noise_scale = 0.12
CAGE.data.materials.clear(); CAGE.data.materials.append(M_PEEK)
for p_ in CAGE.data.polygons: p_.material_index = 0
to_col(CAGE, C_SP)
CAGE.matrix_world = Matrix.Translation(H45["c"] + H45["lat"] * 0.12) @ Matrix((H45["lat"], H45["post"], H45["n"])).transposed().to_4x4()
# screws + rod (titanium), keyed in stage B
M_TI = mat("M_Titanium", (0.62, 0.66, 0.75), rough=0.22, metal=1.0)
SCREWS = []
for k in ("L04", "L05"):
    for side, sg in (("R", 1),):
        D = H45
        o = cyl("SP_Screw_%s" % k, 0.0028 * S3, 0.045 * S3, (0, 0, 0), M_TI, verts=16)
        tw = o.modifiers.new("thread", 'SCREW')
        SCREWS.append(o); to_col(o, C_SP)
for o in SCREWS: o.modifiers.clear()
ROD = cyl("SP_Rod", 0.0022 * S3, 0.055 * S3, (0, 0, 0), M_TI, verts=16); to_col(ROD, C_SP)

# ================================================================== OPERATING ROOM (x=-60)
M_OR_WALL = tiles("M_ORWall", (0.30, 0.78, 0.68), (0.85, 0.95, 0.92), scale=5.0)
M_OR_FLOOR = mat("M_ORFloor", (0.18, 0.42, 0.55), rough=0.3, coat=0.4)
room("OR", OX - 3.5, OX + 3.5, -3.0, 3.0, 3.0, M_OR_WALL, M_OR_FLOOR, mat("M_ORCeil", (0.92, 0.95, 0.96), rough=0.6), C_OR)
M_PAD = mat("M_ORPad", (0.05, 0.12, 0.25), rough=0.5)
ot = [box("OR_TableTop", (2.0, 0.56, 0.09), (0, 0, 0.88), M_PAD, bevel=0.03), box("OR_TableFrame", (1.9, 0.5, 0.05), (0, 0, 0.815), M_STEEL, bevel=0.01),
      cyl("OR_TableColumn", 0.10, 0.70, (0, 0, 0.43), M_STEEL), box("OR_TableBase", (0.9, 0.55, 0.08), (0, 0, 0.04), M_STEEL, bevel=0.02)]
ORT = join(ot, "OR_Table"); ORT.location = (OX, 0, 0); to_col(ORT, C_OR)
sc["OR_TOP"] = 0.925
pil = box("OR_Pillow", (0.40, 0.34, 0.08), (OX - 0.78, 0, 0.965), mat("M_ORPillow", (0.92, 0.95, 1.0), rough=0.6), bevel=0.03, segs=4)
to_col(pil, C_OR)
# three-head surgical lamp: ceiling hub, three arms, three domed heads with emissive lenses
M_LAMPBODY = mat("M_LampBody", (0.92, 0.93, 0.95), rough=0.25, coat=0.5)
M_LENS = emis("M_LampLens", (1.0, 0.97, 0.9), 2.0)
LAMPS = []
hub = cyl("OR_LampHub", 0.10, 0.35, (OX, 0, 2.82), M_LAMPBODY); to_col(hub, C_OR)
for i, ang in enumerate((90, 210, 330)):
    a_ = math.radians(ang); hx, hy = OX + 0.55 * math.cos(a_), 0.55 * math.sin(a_)
    arm = cyl("OR_LampArm%d" % i, 0.025, 0.62, ((OX + hx) / 2, hy / 2, 2.55), M_LAMPBODY, rot=(0, math.radians(90), a_)); to_col(arm, C_OR)
    drop = cyl("OR_LampDrop%d" % i, 0.022, 0.40, (hx, hy, 2.36), M_LAMPBODY); to_col(drop, C_OR)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.30, segments=40, ring_count=20, location=(hx, hy, 2.16))
    hd_ = bpy.context.active_object; hd_.name = "OR_LampHead%d" % i
    bm = bmesh.new(); bm.from_mesh(hd_.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.10], context='VERTS')
    for v in bm.verts: v.co.z *= 0.55
    bm.to_mesh(hd_.data); bm.free()
    so_ = hd_.modifiers.new("solid", 'SOLIDIFY'); so_.thickness = 0.02
    hd_.data.materials.append(M_LAMPBODY)
    for p in hd_.data.polygons: p.use_smooth = True
    to_col(hd_, C_OR)
    m_l = emis("M_LampLens%d" % i, (1.0, 0.97, 0.9), 2.0)
    bpy.ops.mesh.primitive_circle_add(vertices=40, radius=0.28, fill_type='NGON', location=(hx, hy, 2.16 - 0.055))
    ln_ = bpy.context.active_object; ln_.name = "OR_LampLens%d" % i; ln_.data.materials.append(m_l); to_col(ln_, C_OR)
    sp = bpy.data.lights.new("OR_LampSpot%d" % i, 'SPOT'); sp.energy = 300; sp.spot_size = math.radians(55); sp.spot_blend = 0.6
    sp.shadow_soft_size = 0.25; sp.color = (1.0, 0.97, 0.92)
    so_l = bpy.data.objects.new("OR_LampSpot%d" % i, sp); C_OR.objects.link(so_l); so_l.location = (hx, hy, 2.05)
    so_l.rotation_euler = (Vector((OX, 0, 0.95)) - so_l.location).to_track_quat('-Z', 'Y').to_euler()
    LAMPS.append((hd_, ln_, so_l))
area("OR_Fill", (OX - 1.5, -2.5, 2.6), 220, 2.5, (0.85, 0.95, 1.0), (OX, 0, 1.0), c=C_OR)
area("OR_Fill2", (OX + 2.0, 2.4, 2.4), 130, 2.0, (0.9, 1.0, 0.95), (OX, 0, 1.0), c=C_OR)
area("OR_Rim", (OX - 0.6, 2.6, 2.2), 260, 1.2, (0.55, 0.85, 1.0), (OX - 0.3, 0.3, 1.3), c=C_OR)
# instrument trolley + monitor (screen shows a green line, no text)
tr = [box("OR_TrolleyTop", (0.7, 0.45, 0.03), (0, 0, 0.92), M_STEEL, bevel=0.005), box("OR_TrolleyShelf", (0.7, 0.45, 0.02), (0, 0, 0.35), M_STEEL, bevel=0.005)]
for dx in (-0.32, 0.32):
    for dy in (-0.2, 0.2): tr.append(cyl("OR_TrLeg", 0.012, 0.9, (dx, dy, 0.46), M_STEEL))
TROL = join(tr, "OR_Trolley"); TROL.location = (OX + 1.6, -1.1, 0); to_col(TROL, C_OR)
mon = [box("OR_MonBody", (0.55, 0.06, 0.38), (0, 0, 1.75), mat("M_MonBody", (0.15, 0.17, 0.2), rough=0.4), bevel=0.01),
       cyl("OR_MonPole", 0.025, 1.55, (0, 0.05, 0.78), M_STEEL)]
MON = join(mon, "OR_Monitor"); MON.location = (OX + 1.3, 1.6, 0); MON.rotation_euler = (0, 0, math.radians(25)); to_col(MON, C_OR)
scr = plane("OR_MonScreen", (0.5, 0.33), (0, -0.031, 1.75), (math.radians(90), 0, 0), emis("M_MonScreen", (0.05, 0.9, 0.45), 1.5))
scr.parent = MON; to_col(scr, C_OR)

# ================================================================== BEDROOM (x=60)
M_BED_WALL = mat("M_BedWall", (0.30, 0.10, 0.45), rough=0.7)
nt = M_BED_WALL.node_tree; p_ = nt.nodes["Principled BSDF"]
# hallucination controls (keyed in stage B): hue shift + wave mix on the walls
hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.name = "HALLU_HSV"; hsv.inputs["Color"].default_value = (0.30, 0.10, 0.45, 1)
wvh = nt.nodes.new("ShaderNodeTexWave"); wvh.name = "HALLU_WAVE"; wvh.inputs["Scale"].default_value = 2.0; wvh.inputs["Distortion"].default_value = 8.0
wvh.wave_profile = 'SIN'
crh = nt.nodes.new("ShaderNodeValToRGB"); crh.color_ramp.elements[0].color = (1.0, 0.1, 0.7, 1); crh.color_ramp.elements[1].color = (0.0, 0.85, 1.0, 1)
crh.color_ramp.elements.new(0.5).color = (1.0, 0.85, 0.0, 1)
mixh = nt.nodes.new("ShaderNodeMix"); mixh.data_type = 'RGBA'; mixh.name = "HALLU_MIX"; mixh.inputs["Factor"].default_value = 0.0
tch = nt.nodes.new("ShaderNodeTexCoord")
nt.links.new(tch.outputs["Object"], wvh.inputs["Vector"]); nt.links.new(wvh.outputs["Fac"], crh.inputs["Fac"])
nt.links.new(hsv.outputs["Color"], mixh.inputs["A"]); nt.links.new(crh.outputs["Color"], mixh.inputs["B"])
nt.links.new(mixh.outputs["Result"], p_.inputs["Base Color"])
BWALLS = room("BED", BX - 2.6, BX + 2.6, -2.8, 2.6, 2.6, M_BED_WALL, mat("M_BedFloor", (0.45, 0.25, 0.12), rough=0.4, coat=0.3),
              M_BED_WALL, C_BED, skip=("N",))
def nwall(prefix, y, x0, x1, h, wx0, wx1, wz0, wz1, M_wall, c):
    parts = []
    def pn(nm, xa, xb, za, zb):
        parts.append(to_col(plane(prefix + nm, (xb - xa, zb - za), ((xa + xb) / 2, y, (za + zb) / 2), (math.radians(90), 0, math.pi), M_wall), c))
    pn("_WinL", x0, wx0, 0, h); pn("_WinR", wx1, x1, 0, h); pn("_WinB", wx0, wx1, 0, wz0); pn("_WinT", wx0, wx1, wz1, h)
    return parts
BWALLS += nwall("BED", 2.6, BX - 2.6, BX + 2.6, 2.6, BX - 1.3, BX + 0.5, 0.85, 2.25, M_BED_WALL, C_BED)
for o in BWALLS:      # subdivided so the melt displace bends them
    if "Floor" in o.name: continue
    bpy.context.view_layer.objects.active = o
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=24, use_grid_fill=True); bm.to_mesh(o.data); bm.free()
# the bed (modelled): walnut platform, a thick white mattress, a tufted teal headboard against the west wall, two pillows
M_WALNUT = mat("M_Walnut", (0.30, 0.14, 0.06), rough=0.35, coat=0.4)
M_MATT = fabric("M_Mattress", (0.95, 0.95, 0.92), scale=700, bump=0.12)
M_HEADB = fabric("M_Headboard", (0.02, 0.42, 0.45), scale=500, bump=0.25)
nt_h = M_HEADB.node_tree; vh = nt_h.nodes.new("ShaderNodeTexVoronoi"); vh.inputs["Scale"].default_value = 9.0
bh = nt_h.nodes.new("ShaderNodeBump"); bh.inputs["Strength"].default_value = 0.6; tch_ = nt_h.nodes.new("ShaderNodeTexCoord")
nt_h.links.new(tch_.outputs["Object"], vh.inputs["Vector"]); nt_h.links.new(vh.outputs["Distance"], bh.inputs["Height"])
nt_h.links.new(bh.outputs["Normal"], nt_h.nodes["Principled BSDF"].inputs["Normal"])
BXC, BYC, BL, BW_ = BX - 1.56, 0.75, 2.05, 1.62
bp = [box("BED_Base", (BL, BW_, 0.24), (BXC, BYC, 0.18), M_WALNUT, bevel=0.02)]
for dx in (-BL / 2 + 0.08, BL / 2 - 0.08):
    for dy in (-BW_ / 2 + 0.08, BW_ / 2 - 0.08): bp.append(box("BED_Leg", (0.07, 0.07, 0.08), (BXC + dx, BYC + dy, 0.04), M_WALNUT, bevel=0.01))
BEDB = join(bp, "BED_Frame"); to_col(BEDB, C_BED)
BED = box("BED_Bed", (BL - 0.04, BW_ - 0.06, 0.25), (BXC + 0.01, BYC, 0.30 + 0.125), M_MATT, bevel=0.06, segs=4); to_col(BED, C_BED)
HB = box("BED_Headboard", (0.10, BW_ + 0.08, 1.10), (BX - 2.545, BYC, 0.55), M_HEADB, bevel=0.04, segs=4); to_col(HB, C_BED)
M_PILLOW = fabric("M_Pillow", (0.96, 0.96, 0.98), scale=900, bump=0.1)
for i, (dx, dy, rz) in enumerate(((0.30, 0.42, 4), (0.30, 1.08, -3))):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(BX - 2.50 + dx, dy, 0.55 + 0.07)); pw_ = bpy.context.active_object
    pw_.name = "BED_Pillow%d" % i; pw_.scale = (0.40, 0.62, 0.14); bpy.ops.object.transform_apply(scale=True)
    m1 = pw_.modifiers.new("sub", 'SUBSURF'); m1.levels = 2; m1.render_levels = 3
    m2 = pw_.modifiers.new("cast", 'CAST'); m2.factor = 0.45
    pw_.rotation_euler = (0, 0, math.radians(rz)); pw_.data.materials.append(M_PILLOW)
    for p_ in pw_.data.polygons: p_.use_smooth = True
    to_col(pw_, C_BED)
bpy.context.view_layer.update()
NS = imp(os.path.join(GLB, "nightstand.glb"), "BED_Nightstand", 0.55, axis=2)
NS.location = (BX - 2.22, -0.42, 0.0); NS.rotation_euler = (0, 0, math.radians(-90)); to_col(NS, C_BED)
bpy.context.view_layer.update()
# pill bottles on the nightstand (amber glossy plastic, white caps, blank labels: no text)
M_AMBER = mat("M_Amber", (0.95, 0.42, 0.02), rough=0.15, coat=0.8)
M_LABEL = mat("M_Label", (0.95, 0.95, 0.92), rough=0.6)
nsz = max((NS.matrix_world @ Vector(c_)).z for c_ in NS.bound_box)
sc["NS_TOP"] = nsz
random.seed(5)
for i in range(9):
    x = BX - 2.22 + random.uniform(-0.10, 0.12); y = -0.42 + random.uniform(-0.16, 0.02); h = random.uniform(0.07, 0.11)
    b1 = cyl("BED_Pill%d" % i, 0.022, h, (x, y, nsz + h / 2), M_AMBER, verts=24)
    b2 = cyl("BED_PillCap%d" % i, 0.024, 0.018, (x, y, nsz + h + 0.009), M_WHITE, verts=24, bevel=0.003)
    b3 = cyl("BED_PillLabel%d" % i, 0.0225, h * 0.55, (x, y, nsz + h * 0.5), M_LABEL, verts=24)
    j = join([b1, b2, b3], "BED_PillBottle%d" % i); to_col(j, C_BED)
glass = cyl("BED_Glass", 0.03, 0.11, (BX - 2.10, -0.25, nsz + 0.055), mat("M_GlassWater", (0.65, 0.85, 1.0), rough=0.1, coat=1.0), verts=24)
to_col(glass, C_BED)
# the pill on her palm (stage B parents it to her hand)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=24, ring_count=12)
PILL = bpy.context.active_object; PILL.name = "BED_PillHero"; PILL.scale = (0.0075, 0.0042, 0.0042); bpy.ops.object.transform_apply(scale=True)
M_PILL = mat("M_PillHero", (0.98, 0.98, 0.98), rough=0.3, coat=0.5, emit=((1.0, 0.55, 0.9), 0.0))
PILL.data.materials.append(M_PILL); to_col(PILL, C_BED)
for p in PILL.data.polygons: p.use_smooth = True
# the framed logo print above the bed (dark logo on a cream print)
fr = box("BED_PrintFrame", (1.10, 0.04, 0.62), (BX - 2.56, 0.75, 1.65), mat("M_PrintFrame", (0.85, 0.65, 0.20), rough=0.3, metal=0.6), bevel=0.008)
fr.rotation_euler = (0, 0, math.radians(90)); to_col(fr, C_BED)
pr = plane("BED_Print", (1.0, 0.52), (BX - 2.535, 0.75, 1.65), (math.radians(90), 0, math.radians(-90)), mat("M_PrintPaper", (0.97, 0.93, 0.85), rough=0.7))
to_col(pr, C_BED)
bpy.context.view_layer.update()
LOGO_BED = logo_decal("BED_PrintLogo", LOGO_D, 0.90, None, (BX - 2.530, 0.75, 1.65), rot=(math.radians(90), 0, math.radians(90)), c=C_BED)
sc["LOGO_BED"] = (BX - 2.530, 0.75, 1.65)
# bedside lamp
bl_ = [cyl("BED_LampBase", 0.06, 0.25, (0, 0, 0.125), M_STEEL), cyl("BED_LampShade", 0.11, 0.16, (0, 0, 0.31), M_SHADE)]
BLAMP = join(bl_, "BED_Lamp"); BLAMP.location = (BX - 2.32, -0.55, nsz); to_col(BLAMP, C_BED)
# the window: outside sky card + a tree whose leaves change colour with the seasons (keyed in stage B)
M_BSKY = emis("M_BedSky", (0.35, 0.70, 1.0), 2.0)
to_col(plane("BED_SkyCard", (12, 7), (BX - 0.4, 9.0, 2.2), (math.radians(90), 0, math.pi), M_BSKY), C_BED)
for z in (0.85, 2.25):
    to_col(box("BED_WinSill", (1.9, 0.12, 0.06), (BX - 0.4, 2.57, z), M_FRAME), C_BED)
for x in (-1.3, -0.4, 0.5):
    to_col(box("BED_WinMull", (0.05, 0.08, 1.40), (BX + x, 2.58, 1.55), M_FRAME), C_BED)
TREE_SRC = imp(os.path.join(GLB, "tree.glb"), "TreeSrc", 7.0, axis=2,
               keep=lambda o: any(m and ("maple" in m.name) for m in o.data.materials))
for m in TREE_SRC.data.materials: soften_m = m
for m in TREE_SRC.data.materials:
    if m and "leaf" in m.name:
        m.name = "M_MapleLeaf"
        nt = m.node_tree
        for nd in nt.nodes:
            if nd.type == 'BSDF_PRINCIPLED':
                hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.name = "SEASON"
                lk = nd.inputs["Base Color"].links
                if lk:
                    src = lk[0].from_socket; nt.links.new(src, hs.inputs["Color"]); nt.links.new(hs.outputs["Color"], nd.inputs["Base Color"])
                hs.inputs["Saturation"].default_value = 1.3
                if lk and hasattr(src.node, "outputs") and "Alpha" in src.node.outputs:
                    nt.links.new(src.node.outputs["Alpha"], nd.inputs["Alpha"]); print("LEAF alpha linked")
TREE_SRC.location = (BX - 0.6, 5.2, -0.8); to_col(TREE_SRC, C_BED)
sun = bpy.data.lights.new("BED_WindowLight", 'AREA'); sun.energy = 900; sun.size = 1.6; sun.color = (1.0, 0.92, 0.78)
so = bpy.data.objects.new("BED_WindowLight", sun); C_BED.objects.link(so); so.location = (BX - 0.4, 3.4, 2.4)
so.rotation_euler = (Vector((BX - 1.6, 0.6, 0.6)) - so.location).to_track_quat('-Z', 'Y').to_euler()
area("BED_Rim", (BX - 2.4, 2.3, 2.0), 160, 1.0, (1.0, 0.6, 0.9), (BX - 2.0, 0.75, 0.8), c=C_BED)
area("BED_Fill", (BX + 0.2, -2.2, 2.3), 300, 2.0, (0.95, 0.85, 1.0), (BX - 1.8, 0.7, 0.7), c=C_BED)
point("BED_LampL", (BX - 2.32, -0.55, nsz + 0.32), 25, (1.0, 0.75, 0.45), c=C_BED)

# ================================================================== PARK (y=200)
M_GRASS = mat("M_Grass", (0.10, 0.55, 0.08), rough=0.8)
nt = M_GRASS.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.8
crg = nt.nodes.new("ShaderNodeValToRGB"); crg.color_ramp.elements[0].color = (0.06, 0.42, 0.05, 1); crg.color_ramp.elements[1].color = (0.30, 0.70, 0.10, 1)
tcg = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tcg.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], crg.inputs["Fac"])
nt.links.new(crg.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
gr = plane("PARK_Lawn", (80, 80), (0, PY, 0), (0, 0, 0), M_GRASS); to_col(gr, C_PARK)
M_PATH = mat("M_Path", (0.85, 0.66, 0.42), rough=0.85)
pth = plane("PARK_Path", (1.8, 40), (0, PY, 0.004), (0, 0, 0), M_PATH); to_col(pth, C_PARK)
for sx_ in (-0.92, 0.92):
    to_col(box("PARK_Edge", (0.08, 40, 0.04), (sx_, PY, 0.02), mat("M_Kerb", (0.75, 0.72, 0.68), rough=0.6), bevel=0.01), C_PARK)
# grass tufts along the path so the lawn is not flat (instanced small blade clusters)
M_BLADE = mat("M_Blade", (0.12, 0.62, 0.10), rough=0.6)
bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.012, radius2=0.0, depth=0.16)
blade = bpy.context.active_object; blade.name = "PARK_BladeSrc"; blade.data.materials.append(M_BLADE)
tufts = []
random.seed(9)
for i in range(1400):
    x = random.choice((-1, 1)) * random.uniform(1.0, 7.0); y = PY + random.uniform(-14, 14)
    t_ = blade.copy(); t_.data = blade.data; t_.location = (x, y, 0.06); t_.rotation_euler = (random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3), random.uniform(0, 6))
    s_ = random.uniform(0.7, 1.4); t_.scale = (s_, s_, s_); tufts.append(t_); C_PARK.objects.link(t_)
TUFT = join(tufts, "PARK_Tufts"); bpy.data.objects.remove(blade, do_unlink=True)
# maples along the path (linked duplicates of the CC-BY tree)
TREES = []
for i, (x, y, s_, rz) in enumerate(((-4.0, PY + 6, 1.0, 0.3), (4.2, PY + 3, 0.9, 1.4), (-4.5, PY - 3, 1.1, 2.0), (4.6, PY - 7, 1.0, 2.8),
                                     (-3.8, PY - 11, 0.95, 4.0), (5.2, PY + 10, 1.05, 5.1), (-6.0, PY + 13, 1.0, 3.3), (9.0, PY - 2, 1.2, 0.8))):
    t_ = TREE_SRC.copy(); t_.data = TREE_SRC.data; t_.location = (x, y, 0); t_.scale = (s_, s_, s_); t_.rotation_euler = (0, 0, rz)
    C_PARK.objects.link(t_); TREES.append(t_)
BENCH = imp(os.path.join(GLB, "bench.glb"), "PARK_Bench", 1.6, axis=0)
BENCH.location = (1.55, PY - 1.0, 0); BENCH.rotation_euler = (0, 0, math.radians(-90)); to_col(BENCH, C_PARK)
# dandelion clocks along the path edge (white seed heads on stems) + the seed puff (stage B)
M_STEM = mat("M_Stem", (0.25, 0.55, 0.12), rough=0.5)
M_SEEDHEAD = mat("M_SeedHead", (1.0, 1.0, 1.0), rough=0.5, sheen=1.0, sss=0.2)
DAND = []
random.seed(21)
for i in range(26):
    x = random.choice((-1, 1)) * random.uniform(0.98, 1.5); y = PY + random.uniform(-9, 9); h = random.uniform(0.18, 0.30)
    st = cyl("PARK_DStem", 0.0025, h, (x, y, h / 2), M_STEM, verts=6)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.028, location=(x, y, h + 0.02))
    hd2 = bpy.context.active_object; hd2.data.materials.append(M_SEEDHEAD)
    DAND.append(join([st, hd2], "PARK_Dandelion%d" % i))
for d in DAND: to_col(d, C_PARK)
# seed puff particles (keyed in stage B): 60 tiny seeds with a pappus
M_SEED = mat("M_Seed", (1.0, 1.0, 1.0), rough=0.4, sheen=1.0, emit=((1.0, 1.0, 1.0), 0.3))
SEEDS = []
for i in range(60):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.006, location=(0, 0, 0))
    s1 = bpy.context.active_object; s1.data.materials.append(M_SEED)
    s1.name = "PARK_Seed%d" % i; to_col(s1, C_PARK); SEEDS.append(s1)
# sun + sky fill for the park
sun = bpy.data.lights.new("PARK_Sun", 'SUN'); sun.energy = 4.2; sun.angle = math.radians(3); sun.color = (1.0, 0.94, 0.82)
so = bpy.data.objects.new("PARK_Sun", sun); C_PARK.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(200))
area("PARK_Fill", (1.5, PY - 9.0, 3.5), 2600, 7.0, (1.0, 0.95, 0.90), (0.0, PY + 1.0, 1.2), c=C_PARK)
sc["PARK_SUN_DIR"] = tuple((so.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized())

# ================================================================== world: sky gradient (seen only in the park)
w = bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True; nt = w.node_tree
bg = nt.nodes["Background"]
sky = nt.nodes.new("ShaderNodeTexSky")
try:
    sky.sky_type = 'NISHITA'; sky.sun_elevation = math.radians(40); sky.sun_rotation = math.radians(200); sky.altitude = 0
except Exception: pass
grad_tc = nt.nodes.new("ShaderNodeTexCoord"); sepw = nt.nodes.new("ShaderNodeSeparateXYZ")
crw = nt.nodes.new("ShaderNodeValToRGB"); crw.color_ramp.elements[0].color = (0.62, 0.85, 1.0, 1); crw.color_ramp.elements[1].color = (0.05, 0.38, 0.95, 1)
crw.color_ramp.elements[0].position = 0.0; crw.color_ramp.elements[1].position = 0.55
nt.links.new(grad_tc.outputs["Generated"], sepw.inputs[0]); nt.links.new(sepw.outputs["Z"], crw.inputs["Fac"])
nt.links.new(crw.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 1.2
nt.nodes.remove(sky)

# ================================================================== look + fast render settings
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception:
    try: sc.view_settings.look = 'Punchy'
    except Exception: pass
sc.render.engine = 'CYCLES'
cy = sc.cycles
cy.samples = 24; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05; cy.adaptive_min_samples = 8; cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 4; cy.transparent_max_bounces = 8
cy.volume_bounces = 0; cy.caustics_reflective = False; cy.caustics_refractive = False
cy.light_sampling_threshold = 0.01
sc.render.use_persistent_data = True; sc.render.use_motion_blur = False
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 1; cy.texture_limit_render = '2048'
for m_ in bpy.data.materials:
    if not m_.use_nodes or not m_.name.startswith("M_") or m_.name in ("M_Steel", "M_Titanium", "M_White"): continue
    for n_ in m_.node_tree.nodes:
        if n_.type == 'BSDF_PRINCIPLED' and not n_.inputs["Base Color"].is_linked:
            r_, g_, b_, a_ = n_.inputs["Base Color"].default_value
            h_, l_, s__ = colorsys.rgb_to_hls(r_, g_, b_)
            if s__ > 0.05: n_.inputs["Base Color"].default_value = (*colorsys.hls_to_rgb(h_, l_, min(1.0, s__ * 1.2)), a_)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("BUILD_OK", OUT)
for r in (NR_, SR_):
    print("BONES", r.name, {n: tuple(round(x, 3) for x in r.data.bones[n].head_local) for n in ("root", "head", "eye.L", "foot.L", "wrist.L", "pelvis.L", "upperarm01.L")})
