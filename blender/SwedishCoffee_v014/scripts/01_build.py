"""SwedishCoffee v013 stage A (from scratch): cast, sets, props, lights, look.
blender -b --python 01_build.py -- <polyhaven_dir> <out.blend>

World layout (metres, Z up). The camera mostly looks toward +Y.
EXT  : a cobbled town square. The palace facade is the plane y=6.0..6.3 (ochre plaster). On it: a balcony (x -3.6..-1.2,
       floor z=4.2) where the king stands, and a big ground-floor window W1 (x 2.2..3.8, z 0.9..3.1) that the camera flies
       through. In front: the scaffold (top z=1.2) and, between balcony and window, the coffee stall with the logo sign.
INT  : one room behind W1 (x -0.8..7.8, y 6.3..13.5, z 0..5). Its dressing changes at hidden moments of the one camera
       move (a candle-flame push and two chandelier tilts): CHAMBER (experiment) -> CHAPEL (coffins) -> BALL (masked ball)
       -> BED (the old twins). The shell (walls, floor) is shared; its colours are keyed at the switch frames.
All humans are MPFB2 builds standing at the origin; 02_animate.py places and poses them."""
import bpy, bmesh, sys, math, random, os, glob
import numpy as np
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "lib_build.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
PH, OUT = a[0], a[1]
PKG = os.path.dirname(HERE)
BRAND = os.path.join(PKG, "..", "assets", "brand", "DaKrasFilms_logo_white.png")
random.seed(27)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 60
sc.frame_start, sc.frame_end = 1, 1995
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920

def col(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    p = parent or sc.collection
    if c.name not in p.children: p.children.link(c)
    return c
C_CAST = col("CAST"); C_EXT = col("EXT"); C_INT = col("INT"); C_CH = col("CHAMBER"); C_CP = col("CHAPEL")
C_BA = col("BALL"); C_BE = col("BED"); C_FX = col("FX")
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)
    return o
def new_active(c):
    o = bpy.context.active_object; to_col(o, c); return o

# ================================================================== materials
def plaster(name, c1, c2, scale=40.0, rough=0.85, bump=0.12):
    m = mat(name, c1, rough=rough)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 6.0
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.002
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m

def wood(name, c1, c2, scale=3.0, rough=0.4, coat=0.25, stretch=10):
    m = mat(name, c1, rough=rough, coat=coat)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, stretch, 1)
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = scale; wv.inputs["Distortion"].default_value = 6.0
    wv.inputs["Detail"].default_value = 3.0
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
    return m

def bricks(name, c1, c2, mortar, scale=4.0, w=0.5, h=0.25, rough=0.8, bump=0.4, coord="Object"):
    m = mat(name, c1, rough=rough)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = scale; br.offset = 0.5
    br.inputs["Color1"].default_value = (*c1, 1); br.inputs["Color2"].default_value = (*c2, 1); br.inputs["Mortar"].default_value = (*mortar, 1)
    br.inputs["Mortar Size"].default_value = 0.015; br.inputs["Brick Width"].default_value = w; br.inputs["Row Height"].default_value = h
    nt.links.new(tc.outputs[coord], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.004
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m

def cobbles(name):
    m = mat(name, (0.35, 0.22, 0.14), rough=0.75)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 7.0
    vo.feature = 'DISTANCE_TO_EDGE'
    vc = nt.nodes.new("ShaderNodeTexVoronoi"); vc.inputs["Scale"].default_value = 7.0
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.30, 0.17, 0.10, 1); cr.color_ramp.elements[1].color = (0.62, 0.40, 0.24, 1)
    nt.links.new(tc.outputs["Object"], vc.inputs["Vector"]); nt.links.new(vc.outputs["Color"], cr.inputs["Fac"])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Max"].default_value = 0.08
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"]); nt.links.new(vo.outputs["Distance"], mr.inputs["Value"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs["B"].default_value = (0.16, 0.10, 0.07, 1)
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(mr.outputs["Result"], inv.inputs[1]); nt.links.new(inv.outputs[0], mx.inputs["Factor"])
    nt.links.new(cr.outputs["Color"], mx.inputs["A"]); nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; bp.inputs["Distance"].default_value = 0.02
    nt.links.new(mr.outputs["Result"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m

def emit_mat(name, col_, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*col_, 1); e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m

def glass_dark(name):
    m = mat(name, (0.02, 0.05, 0.08), rough=0.05, coat=1.0)
    return m

M_FACADE = plaster("M_Facade", (0.80, 0.48, 0.08), (0.92, 0.58, 0.12), scale=6.0)      # Swedish palace ochre
M_TRIM = mat("M_Trim", (0.90, 0.88, 0.82), rough=0.45)
M_STONE = plaster("M_Stone", (0.62, 0.55, 0.46), (0.75, 0.68, 0.58), scale=10.0, bump=0.3)
M_COBBLE = cobbles("M_Cobble")
M_BLD = [plaster("M_Bld0", (0.60, 0.10, 0.05), (0.70, 0.14, 0.06), scale=5),            # rust red
         plaster("M_Bld1", (0.06, 0.25, 0.45), (0.08, 0.30, 0.52), scale=5),            # slate blue
         plaster("M_Bld2", (0.85, 0.62, 0.12), (0.95, 0.72, 0.18), scale=5),            # mustard
         plaster("M_Bld3", (0.82, 0.32, 0.20), (0.90, 0.40, 0.25), scale=5),            # salmon
         plaster("M_Bld4", (0.10, 0.40, 0.30), (0.12, 0.46, 0.34), scale=5)]            # green
M_ROOF = bricks("M_Roof", (0.25, 0.06, 0.03), (0.32, 0.08, 0.04), (0.12, 0.04, 0.02), scale=6, w=0.3, h=0.15)
M_GLASS = glass_dark("M_WinGlass")
M_PLANK = wood("M_Plank", (0.30, 0.16, 0.07), (0.42, 0.24, 0.10), scale=4.0, rough=0.7, coat=0.0)
M_DWOOD = wood("M_DarkWood", (0.10, 0.04, 0.015), (0.18, 0.08, 0.03), scale=3.0, rough=0.35, coat=0.4)
M_IRON = mat("M_Iron", (0.06, 0.06, 0.065), rough=0.35, metal=1.0)
M_STEEL = mat("M_Steel", (0.75, 0.76, 0.78), rough=0.2, metal=1.0)
M_GOLD = mat("M_Gold", (1.0, 0.70, 0.22), rough=0.22, metal=1.0)
M_COPPER = mat("M_Copper", (0.95, 0.42, 0.22), rough=0.18, metal=1.0)
M_SILVER = mat("M_Silver", (0.92, 0.92, 0.95), rough=0.12, metal=1.0)
M_PORC = mat("M_Porcelain", (0.95, 0.95, 0.97), rough=0.12, coat=0.6)
M_COFFEE = mat("M_Coffee", (0.03, 0.012, 0.004), rough=0.05, coat=1.0)
M_TEA = mat("M_Tea", (0.45, 0.16, 0.03), rough=0.05, coat=1.0)
M_BEAN = mat("M_Bean", (0.16, 0.06, 0.02), rough=0.35, coat=0.5)
M_SACK = fabric("M_Sack", (0.55, 0.40, 0.22), scale=600, bump=0.5)
M_AWN = stripes("M_Awning", (0.75, 0.02, 0.03), (0.95, 0.92, 0.85), scale=9.0)
M_CLOTH_RED = fabric("M_ClothRed", (0.55, 0.02, 0.04), scale=700)
M_CLOTH_WHITE = fabric("M_ClothWhite", (0.88, 0.86, 0.80), scale=700)
M_CLOTH_BLUE = fabric("M_ClothBlue", (0.03, 0.08, 0.40), scale=700)
M_CURTAIN = fabric("M_Curtain", (0.45, 0.02, 0.05), scale=500, bump=0.4)
M_CANDLE = mat("M_Candle", (0.95, 0.90, 0.75), rough=0.4, sss=0.4)
M_FLAME = emit_mat("M_Flame", (1.0, 0.55, 0.12), 25.0)
M_LEATHER = mat("M_Leather", (0.25, 0.08, 0.03), rough=0.5)
M_PAPER = mat("M_Paper", (0.90, 0.84, 0.68), rough=0.8)
M_INK = mat("M_Ink", (0.02, 0.02, 0.03), rough=0.3)
M_FEATHER = mat("M_Feather", (0.92, 0.92, 0.90), rough=0.6, sheen=0.5)
M_BLACK = mat("M_Black", (0.015, 0.015, 0.02), rough=0.45, sheen=0.3)
M_MASK_GOLD = mat("M_MaskGold", (1.0, 0.72, 0.25), rough=0.25, metal=0.9)
M_MASK_BLACK = mat("M_MaskBlack", (0.02, 0.02, 0.025), rough=0.3, coat=0.6)
M_MASK_PURPLE = mat("M_MaskPurple", (0.35, 0.03, 0.45), rough=0.3, coat=0.6)
M_RED_GEM = mat("M_RedGem", (0.8, 0.0, 0.02), rough=0.05, coat=1.0)
M_BLUE_GEM = mat("M_BlueGem", (0.0, 0.08, 0.9), rough=0.05, coat=1.0)

for _m in bpy.data.materials: _m.use_fake_user = True      # MPFB purges orphan materials while building humans
# ================================================================== characters
UD = "/root/.config/blender/5.2/extensions/.user/user_default/mpfb/data/clothes"

def recolor_image(src_name, new_name, rules, lum_ref=0.28, flatten=0.55):
    if "female" in src_name: flatten = 0.85
    """copy a garment diffuse and repaint it: each rule (mask_fn(u, v, rgb, lum) -> bool array, colour) sets the pixels it
    selects to colour * (lum/lum_ref) (contrast flattened toward 1 by `flatten` so prints/stripes become plain cloth)."""
    src = bpy.data.images[src_name]; w, h = src.size
    px = np.empty(w * h * 4, dtype=np.float32); src.pixels.foreach_get(px); px = px.reshape(h, w, 4)
    rgb = px[:, :, :3]; lum = rgb @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    v, u = np.mgrid[0:h, 0:w].astype(np.float32); v = 1.0 - (v + 0.5) / h; u = (u + 0.5) / w      # top-down v as in the png
    out = rgb.copy()
    for fn, colr in rules:
        m = fn(u, v, rgb, lum)
        k = (lum / lum_ref); k = 1.0 + (k - 1.0) * (1.0 - flatten); k = np.clip(k, 0.45, 1.6)
        out[m] = np.clip(np.array(colr, dtype=np.float32)[None, :] * k[m][:, None], 0, 1)
    px[:, :, :3] = out
    img = bpy.data.images.new(new_name, w, h, alpha=True); img.pixels.foreach_set(px.ravel()); img.pack()
    return img

def set_diffuse(obj, img):
    for m in obj.data.materials:
        for nd in m.node_tree.nodes:
            if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower():
                nd.image = img
            if nd.type == 'NORMAL_MAP': nd.inputs["Strength"].default_value = 0.5

ALL = lambda u, v, rgb, l: np.ones_like(l, dtype=bool)
def elegant_rules(coat, breeches, shirt=(0.93, 0.91, 0.86)):
    """male_elegantsuit01: jacket (top half), trousers (bottom-left legs), white shirt+tie -> white cravat"""
    tie = lambda u, v, rgb, l: (1 - v > 0.80) & (u > 0.33) & (u < 0.52)      # (1-v) = height from the image bottom
    legs = lambda u, v, rgb, l: (1 - v < 0.53) & (u < 0.735) & (l < 0.55)
    white = lambda u, v, rgb, l: (l > 0.55)
    mark = lambda u, v, rgb, l: (1 - v > 0.96) & (u < 0.2)
    return [(ALL, coat), (legs, breeches), (white, shirt), (tie, shirt), (mark, coat)]

def female_rules(blouse, skirt):
    sk = lambda u, v, rgb, l: (1 - v > 0.47) & (u < 0.77)
    mark = lambda u, v, rgb, l: (1 - v < 0.04) & (u > 0.7)
    return [(ALL, blouse), (sk, skirt), (mark, blouse)]

def casual5_rules(jacket, trousers, shirt):
    stripes_ = lambda u, v, rgb, l: (rgb[:, :, 0] > rgb[:, :, 1] * 1.3) | ((u > 0.55) & (1 - v > 0.88)) | ((u > 0.8) & (1 - v < 0.87) & (1 - v > 0.75))
    jeans = lambda u, v, rgb, l: (rgb[:, :, 2] > rgb[:, :, 0] * 1.15) & (1 - v < 0.5)
    mark = lambda u, v, rgb, l: (1 - v > 0.95) & (u > 0.75)
    return [(ALL, jacket), (jeans, trousers), (stripes_, shirt), (mark, (0, 0, 0))]

def solidify_clothes(rig):
    for c in rig.children:
        if c.type == 'MESH' and any(k in c.name for k in ("suit", "shoes")):
            so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
            i = c.modifiers.find("solid")
            while i > c.modifiers.find("Armature") + 1:
                c.modifiers.move(i, i - 1); i -= 1

def hair_color(m, col_):
    """replace a hair texture's colour with a flat tone modulated by its luminance (keeps the alpha cut-out)"""
    nt = m.node_tree
    for nd in list(nt.nodes):
        if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower():
            for lk in list(nd.outputs['Color'].links):
                bw = nt.nodes.new('ShaderNodeRGBToBW'); mr = nt.nodes.new('ShaderNodeMapRange')
                mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 0.5
                mr.inputs["To Min"].default_value = 0.55; mr.inputs["To Max"].default_value = 1.0
                mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
                mx.inputs['B'].default_value = (*col_, 1)
                nt.links.new(nd.outputs['Color'], bw.inputs[0]); nt.links.new(bw.outputs[0], mr.inputs["Value"])
                nt.links.new(mr.outputs["Result"], mx.inputs['A']); nt.links.new(mx.outputs['Result'], lk.to_socket)
                m["hair_mix"] = mx.name

CAST = {}
def make_person(name, gender, age, race, hair, skin, brow, suit, rules, hair_col, height=0.5, weight=0.5, muscle=0.5,
                shoes="shoes02", iris=(0.30, 0.17, 0.07)):
    rig, body = human(name, gender, age, race, hair, skin, brow, height=height, weight=weight, muscle=muscle,
                      clothes=[f"{suit}/{suit}.mhclo", f"{shoes}/{shoes}.mhclo"])
    for c in list(rig.children):
        to_col(c, C_CAST)
    to_col(rig, C_CAST)
    cl = [c for c in rig.children if c.type == 'MESH' and suit in c.name][0]
    cl.name = name + ".clothes"
    img = recolor_image(suit + "_diffuse.png", name + "_suit_diffuse", rules)
    set_diffuse(cl, img)
    for c in rig.children:
        if c.type != 'MESH': continue
        n = c.name.lower()
        if any(k in n for k in ("pony", "short0", "long0", "bob0", "braid", "afro", "eyebrow")):
            for m in c.data.materials: hair_color(m, hair_col)
        if "teeth" in n:
            for m in c.data.materials: tint(m, (1.4, 1.35, 1.3))
    eye_fix(rig)
    solidify_clothes(rig)
    CAST[name] = (rig, body)
    return rig, body

CAU = {"asian": 0.0, "caucasian": 1.0, "african": 0.0}
BRN = (0.22, 0.11, 0.05)
# the twins: one face (same phenotype), told apart by coat colour all film: A = coffee = crimson, B = tea = teal-green
TW = dict(gender=1.0, race=CAU, brow="eyebrow001/eyebrow001.mhclo", height=0.55, weight=0.45, muscle=0.45)
make_person("TwinA", age=0.5, hair="ponytail01/ponytail01.mhclo", skin="young_caucasian_male/young_caucasian_male.mhmat",
            suit="male_elegantsuit01", rules=elegant_rules((0.62, 0.03, 0.04), (0.06, 0.05, 0.05)), hair_col=BRN, **TW)
make_person("TwinB", age=0.5, hair="ponytail01/ponytail01.mhclo", skin="young_caucasian_male/young_caucasian_male.mhmat",
            suit="male_elegantsuit01", rules=elegant_rules((0.02, 0.38, 0.32), (0.06, 0.05, 0.05)), hair_col=BRN, **TW)
make_person("OldA", age=0.97, hair="ponytail01/ponytail01.mhclo", skin="old_caucasian_male/old_caucasian_male.mhmat",
            suit="male_elegantsuit01", rules=elegant_rules((0.62, 0.03, 0.04), (0.06, 0.05, 0.05)), hair_col=(0.95, 0.95, 0.95), **TW)
make_person("OldB", age=0.97, hair="ponytail01/ponytail01.mhclo", skin="old_caucasian_male/old_caucasian_male.mhmat",
            suit="male_elegantsuit01", rules=elegant_rules((0.02, 0.38, 0.32), (0.06, 0.05, 0.05)), hair_col=(0.95, 0.95, 0.95), **TW)
make_person("King", 1.0, 0.68, CAU, "ponytail01/ponytail01.mhclo", "middleage_caucasian_male/middleage_caucasian_male.mhmat",
            "eyebrow007/eyebrow007.mhclo", "male_elegantsuit01", elegant_rules((0.03, 0.07, 0.55), (0.92, 0.88, 0.78)),
            (1.6, 1.6, 1.6), height=0.6, weight=0.62)
make_person("Guard", 1.0, 0.55, {"asian": 0.0, "caucasian": 0.9, "african": 0.1}, "short02/short02.mhclo",
            "young_caucasian_male2/young_caucasian_male2.mhmat", "eyebrow003/eyebrow003.mhclo", "male_casualsuit05",
            casual5_rules((0.04, 0.10, 0.42), (0.85, 0.62, 0.10), (0.90, 0.88, 0.82)), BRN, height=0.62, muscle=0.6)
make_person("Merchant", 0.0, 0.55, {"asian": 0.0, "caucasian": 0.85, "african": 0.15}, "bob02/bob02.mhclo",
            "young_caucasian_female/young_caucasian_female.mhmat", "eyebrow010/eyebrow010.mhclo", "female_elegantsuit01",
            female_rules((0.92, 0.88, 0.78), (0.55, 0.03, 0.10)), (0.28, 0.12, 0.05), height=0.45, shoes="shoes01")
make_person("Man1", 1.0, 0.6, {"asian": 0.0, "caucasian": 0.7, "african": 0.3}, "short04/short04.mhclo",
            "middleage_caucasian_male/middleage_caucasian_male.mhmat", "eyebrow005/eyebrow005.mhclo", "male_elegantsuit01",
            elegant_rules((0.35, 0.16, 0.05), (0.15, 0.10, 0.06)), (0.10, 0.06, 0.03), height=0.5, weight=0.6)
make_person("Woman2", 0.0, 0.5, CAU, "ponytail01/ponytail01.mhclo", "young_caucasian_female2/young_caucasian_female2.mhmat",
            "eyebrow010/eyebrow010.mhclo", "female_elegantsuit01", female_rules((0.95, 0.80, 0.30), (0.05, 0.30, 0.12)),
            (0.55, 0.30, 0.10), height=0.42, shoes="shoes01")
make_person("Man3", 1.0, 0.55, {"asian": 0.1, "caucasian": 0.9, "african": 0.0}, "short03/short03.mhclo",
            "young_caucasian_male/young_caucasian_male.mhmat", "eyebrow002/eyebrow002.mhclo", "male_elegantsuit01",
            elegant_rules((0.20, 0.24, 0.30), (0.10, 0.10, 0.12)), (0.06, 0.04, 0.03), height=0.55)
make_person("Doctor1", 1.0, 0.9, CAU, "short04/short04.mhclo", "old_caucasian_male/old_caucasian_male.mhmat",
            "eyebrow001/eyebrow001.mhclo", "male_elegantsuit01", elegant_rules((0.05, 0.05, 0.06), (0.05, 0.05, 0.06)),
            (0.85, 0.85, 0.85), height=0.5, weight=0.6)
make_person("Doctor2", 1.0, 0.85, {"asian": 0.0, "caucasian": 0.95, "african": 0.05}, "short02/short02.mhclo",
            "old_caucasian_male/old_caucasian_male.mhmat", "eyebrow004/eyebrow004.mhclo", "male_elegantsuit01",
            elegant_rules((0.18, 0.04, 0.22), (0.05, 0.05, 0.06)), (0.70, 0.68, 0.66), height=0.45, weight=0.75)
eye_group_fix()
EG = bpy.data.node_groups.get("EnhancedEye")
for n in (EG.nodes if EG else []):
    if n.type == 'MATH' and abs(n.inputs[1].default_value - 0.92) < 1e-4: n.inputs[1].default_value = 0.96
# skin a little warmer and richer (STYLE: deep colour)
for nm, (rig, body) in CAST.items():
    for m in body.data.materials: tint(m, (1.0, 0.86, 0.76))

# ---- accessories: fitted to each head's REAL (evaluated, shaped) scalp and hair, held by a Child Of on the head bone
def head_points(rig):
    """world points of the evaluated body + hair meshes around the head (rest pose: shape keys applied)"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    hc = rig.matrix_world @ rig.data.bones["head"].head_local
    pts = []
    for c in rig.children:
        if c.type == 'MESH' and (c.name.endswith(".body") or any(k in c.name for k in ("pony", "short0", "bob0", "long0", "braid"))):
            e = c.evaluated_get(dg); me = e.to_mesh()
            for v in me.vertices:
                w = c.matrix_world @ v.co
                if w.z > hc.z + 0.03 and (w.xy - hc.xy).length < 0.20: pts.append(w)
            e.to_mesh_clear()
    return pts

def slice_profile(pts, z, seg, band=0.006, sector=14.0, center=None):
    """per-angle outer radius of the head+hair cross-section at height z (max over a +-sector wedge)"""
    S = [p for p in pts if abs(p.z - z) < band]
    if not S: return None, None
    if center is None:
        xs = [p.x for p in S]; ys = [p.y for p in S]; center = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2))
    rad = []
    for i in range(seg):
        t = 2 * math.pi * i / seg; best = None
        for p in S:
            d = p.xy - center; a = math.atan2(d.y, d.x)
            da = abs((a - t + math.pi) % (2 * math.pi) - math.pi)
            if da < math.radians(sector):
                r_ = d.length
                if best is None or r_ > best: best = r_
        rad.append(best)
    known = [r_ for r_ in rad if r_ is not None]
    rad = [r_ if r_ is not None else max(known) for r_ in rad]
    return center, rad

def hold_on_head(o, rig, bone="head"):
    """Child Of the head bone, inverse set at rest so the fitted placement is kept exactly"""
    o.parent = None; c = o.constraints.new('CHILD_OF'); c.name = "on_head"; c.target = rig; c.subtarget = bone
    bpy.context.view_layer.update()
    c.inverse_matrix = (rig.matrix_world @ rig.pose.bones[bone].matrix).inverted()

def head_seat(rig, drop):
    """the head-top height and the seat height `drop` below it, with the conforming rim profile there"""
    pts = head_points(rig)
    ztop = max(p.z for p in pts)
    return pts, ztop, ztop - drop

def tricorn(rig, material, name, gap=0.003):
    pts, ztop, zb = head_seat(rig, 0.055)
    seg = 48
    c, rb = slice_profile(pts, zb, seg)
    rb = [r_ + gap for r_ in rb]                                # inner rim 3 mm off the hair: rests on it all round
    bm = bmesh.new(); rings = []
    def ring(z, rads, cocked=0.0):
        out = []
        for i in range(seg):
            t = 2 * math.pi * i / seg
            up = cocked * max(0.0, math.cos(3 * (t + math.pi / 2))) ** 0.6
            out.append(bm.verts.new((c.x + rads[i] * math.cos(t), c.y + rads[i] * math.sin(t), z + up)))
        return out
    # brim (outer edge cocked up on three sides) -> inner rim on the hair -> dome over the head -> top
    rings.append(ring(zb + 0.004, [r_ + 0.075 for r_ in rb], cocked=0.085))
    rings.append(ring(zb + 0.002, [r_ + 0.035 for r_ in rb], cocked=0.035))
    rings.append(ring(zb, rb))
    for k, frac in enumerate((0.35, 0.7, 1.0)):
        z = zb + (ztop + 0.035 - zb) * frac
        c2, rz = slice_profile(pts, min(z, ztop - 0.004), seg, center=c)
        rz = rz or [0.02] * seg
        shrink = (1.0, 0.92, 0.55)[k]
        rings.append(ring(z, [max(rz[i] + 0.012, rb[i] * shrink * (1.0 - 0.15 * frac)) if k < 2 else rb[i] * 0.45 for i in range(seg)]))
    top = bm.verts.new((c.x, c.y, ztop + 0.04))
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg; bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    for i in range(seg):
        bm.faces.new((rings[-1][i], rings[-1][(i + 1) % seg], top))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C_CAST.objects.link(o); o.data.materials.append(material)
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    so = o.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.005; so.offset = 1.0     # thickness outward: the inner rim stays on the hair
    sd = o.modifiers.new("subd", 'SUBSURF'); sd.levels = 1; sd.render_levels = 1
    for p in o.data.polygons: p.use_smooth = True
    hold_on_head(o, rig)
    print("HAT", name, "seat", round(zb, 3), "top", round(ztop, 3), "rim r", round(min(rb), 3), round(max(rb), 3))
    return o

def crown(rig, gap=0.003):
    pts, ztop, zb = head_seat(rig, 0.045)
    seg = 64; H = 0.05
    c, rb = slice_profile(pts, zb, seg)
    rb = [r_ + gap for r_ in rb]
    bm = bmesh.new(); lo, hi = [], []
    for i in range(seg):
        t = 2 * math.pi * i / seg
        spike = 0.032 * max(0.0, math.cos(8 * t)) ** 3
        lo.append(bm.verts.new((c.x + rb[i] * math.cos(t), c.y + rb[i] * math.sin(t), zb)))
        hi.append(bm.verts.new((c.x + rb[i] * 1.07 * math.cos(t), c.y + rb[i] * 1.07 * math.sin(t), zb + H + spike)))
    for i in range(seg):
        j = (i + 1) % seg; bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    me = bpy.data.meshes.new("King.crown"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("King.crown", me); C_CAST.objects.link(o); o.data.materials.append(M_GOLD)
    so = o.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.005; so.offset = 1.0
    sd = o.modifiers.new("subd", 'SUBSURF'); sd.levels = 1; sd.render_levels = 1
    for p in o.data.polygons: p.use_smooth = True
    hold_on_head(o, rig)
    for i in range(8):
        k = int(seg * (i + 0.5) / 8) % seg; t = 2 * math.pi * k / seg; rr = rb[k] * 1.035 + 0.006
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.007, subdivisions=2, location=(c.x + rr * math.cos(t), c.y + rr * math.sin(t), zb + H * 0.4))
        g = new_active(C_CAST); g.data.materials.append(M_RED_GEM if i % 2 else M_BLUE_GEM); g.name = "King.gem%d" % i
        bpy.ops.object.shade_smooth(); hold_on_head(g, rig)
    print("CROWN seat", round(zb, 3), "top", round(ztop, 3), "rim r", round(min(rb), 3), round(max(rb), 3))
    return o

def face_mask(rig, body, material, name):
    """a venetian half mask: the body's upper face (brow to nose tip) offset 6 mm, eye holes cut, solid"""
    hb = rig.data.bones["head"]
    eL = rig.data.bones["eye.L"].head_local; eR = rig.data.bones["eye.R"].head_local
    ez = (eL.z + eR.z) / 2
    def region(co, bn):
        if bn is None or not any(bn.startswith(p) for p in ("head", "orbic", "oculi", "levator", "temporal", "eye", "nasal", "procerus")): return False
        if co.y > (eL.y + 0.035): return False                        # front of the face only
        if not (ez - 0.035 < co.z < ez + 0.045): return False
        if (co - eL).length < 0.020 or (co - eR).length < 0.020: return False   # eye holes
        return abs(co.x) < 0.075
    g, cov = garment(rig, body, name, region, [], 0.006, material, thick=0.003)
    for m in list(g.modifiers):
        if m.type == 'SUBSURF': m.render_levels = 1
    to_col(g, C_CAST)
    return g

KING = CAST["King"][0]
crown(KING)
tricorn(CAST["Guard"][0], M_BLACK, "Guard.tricorn")
face_mask(KING, CAST["King"][1], M_MASK_GOLD, "King.mask")
face_mask(CAST["Man3"][0], CAST["Man3"][1], M_MASK_BLACK, "Man3.mask")
face_mask(CAST["Man1"][0], CAST["Man1"][1], M_MASK_GOLD, "Man1.mask")
face_mask(CAST["Woman2"][0], CAST["Woman2"][1], M_MASK_PURPLE, "Woman2.mask")

# ================================================================== geometry helpers
def lathe(name, prof, material, c, segs=48, smooth=True, cap=True):
    """prof: [(r, z)] bottom->top; revolved about Z at c"""
    bm = bmesh.new(); rings = []
    for r, z in prof:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs; bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    if cap and prof[0][0] > 0: bm.faces.new(list(reversed(rings[0])))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth = smooth
    o.location = c; bpy.context.view_layer.update()
    return o

def tube(name, pts, r, material, segs=12):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.data.materials.append(material)
    bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.ops.object.convert(target='MESH'); o = bpy.context.active_object
    return o

def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.active_object; o.name = name
    return o

def set_origin(o, p):
    p = Vector(p); o.data.transform(Matrix.Translation(-(p - o.location))); o.location = p

def coffee_pot(name, c, material=M_COPPER, s=1.0):
    """a Swedish copper coffee pot (kopparkanna): bulb body, waist, hinged lid with knob, curved spout, side handle"""
    prof = [(0.0, 0.0), (0.055, 0.0), (0.075, 0.03), (0.080, 0.07), (0.070, 0.11), (0.050, 0.15), (0.042, 0.17), (0.046, 0.185),
            (0.040, 0.20), (0.020, 0.205), (0.010, 0.215), (0.012, 0.228), (0.0, 0.232)]
    prof = [(r * s, z * s) for r, z in prof]
    body = lathe(name, prof, material, (0, 0, 0))
    sp = tube(name + "_sp", [(0.06 * s, 0, 0.05 * s), (0.10 * s, 0, 0.09 * s), (0.125 * s, 0, 0.15 * s), (0.135 * s, 0, 0.19 * s)], 0.009 * s, material)
    hd = tube(name + "_hd", [(-0.065 * s, 0, 0.16 * s), (-0.11 * s, 0, 0.15 * s), (-0.12 * s, 0, 0.10 * s), (-0.10 * s, 0, 0.05 * s), (-0.072 * s, 0, 0.04 * s)], 0.008 * s, M_DWOOD)
    o = join([body, sp, hd], name); o.location = c
    return o

def cup_saucer(name, c, material=M_PORC, liquid=M_COFFEE):
    """a handled cup (origin at the cup bottom centre) and its saucer (separate object)"""
    prof = [(0.0, 0.0), (0.022, 0.0), (0.026, 0.004), (0.034, 0.030), (0.040, 0.060), (0.0385, 0.062), (0.032, 0.032), (0.022, 0.006), (0.0, 0.006)]
    cup = lathe(name, prof, material, (0, 0, 0), cap=False)
    hd = tube(name + "_h", [(0.036, 0, 0.050), (0.058, 0, 0.048), (0.060, 0, 0.030), (0.038, 0, 0.018)], 0.004, material)
    liq = lathe(name + "_liq", [(0.0, 0.050), (0.0345, 0.050)], liquid, (0, 0, 0), cap=False)
    cup = join([cup, hd, liq], name); cup.location = (c[0], c[1], c[2] + 0.006)
    sa = lathe(name + "_saucer", [(0.0, 0.0), (0.040, 0.0), (0.045, 0.003), (0.070, 0.012), (0.074, 0.016), (0.070, 0.016), (0.044, 0.007), (0.0, 0.006)],
               material, (0, 0, 0), cap=False)
    sa.location = c
    return cup, sa

def candle(name, c, h=0.20, r=0.012, coll=None, flame=True):
    o = lathe(name, [(0, 0), (r, 0), (r, h), (r * 0.8, h + 0.004), (0, h + 0.004)], M_CANDLE, c, segs=16)
    parts = [o]
    if flame:
        f = lathe(name + "_flame", [(0, 0), (r * 0.45, 0.012), (r * 0.55, 0.025), (r * 0.30, 0.045), (0, 0.062)], M_FLAME, (c[0], c[1], c[2] + h + 0.006), segs=12)
        to_col(f, coll or sc.collection); f["flame"] = 1
    to_col(o, coll or sc.collection)
    return o

def imp_ph(asset, name, coll, keep=None):
    fs_ = glob.glob(os.path.join(PH, asset, "*.blend"))
    with bpy.data.libraries.load(fs_[0]) as (src, dst): dst.objects = src.objects
    obs = [o for o in dst.objects if o and o.type == 'MESH' and (keep is None or keep(o.name))]
    for o in obs: coll.objects.link(o)
    for o in dst.objects:
        if o and o not in obs and o.users == 0: bpy.data.objects.remove(o)
    bpy.context.view_layer.update()
    for o in obs:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1: bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bb = [v.co for v in o.data.vertices]
    mn = Vector([min(v[i] for v in bb) for i in range(3)]); mx = Vector([max(v[i] for v in bb) for i in range(3)])
    o.data.transform(Matrix.Translation(-Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))))
    o.location = (0, 0, 0)
    return o, (mx - mn)

def ph_copy(o, name, loc, rotz=0.0, coll=None, scale=1.0):
    n = o.copy(); n.data = o.data; n.name = name; (coll or o.users_collection[0]).objects.link(n)
    n.location = loc; n.rotation_euler = (0, 0, rotz); n.scale = (scale,) * 3
    return n

def boxo(name, size, loc, material, coll, bevel=0.01, rot=(0, 0, 0)):
    o = box(name, size, loc, material, bevel=bevel, rot=rot); return to_col(o, coll)

def cylo(name, r, h, loc, material, coll, rot=(0, 0, 0), verts=24):
    o = cyl(name, r, h, loc, material, rot=rot, verts=verts); return to_col(o, coll)

def wall_holes(name, x0, x1, y0, y1, z0, z1, holes, material, coll):
    """a wall slab with rectangular openings (x0..x1 along the wall). holes: [(hx0, hx1, hz0, hz1)] (boolean, applied)"""
    w = boxo(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), material, coll, bevel=0)
    for i, (a0, a1, b0, b1) in enumerate(holes):
        ct = box(name + "_cut%d" % i, (a1 - a0, (y1 - y0) + 0.4, b1 - b0), ((a0 + a1) / 2, (y0 + y1) / 2, (b0 + b1) / 2), material, bevel=0)
        bo = w.modifiers.new("cut%d" % i, 'BOOLEAN'); bo.object = ct; bo.operation = 'DIFFERENCE'; bo.solver = 'EXACT'
        bpy.context.view_layer.objects.active = w; bpy.ops.object.modifier_apply(modifier=bo.name)
        bpy.data.objects.remove(ct, do_unlink=True)
    return w

def window_deco(name, cx, y, z0, w, h, coll, frame_mat=M_TRIM, glass=True, shutters=None, face=-1):
    """a framed sash window on a facade plane (facing -Y when face=-1): frame, mullions, dark glass, pediment"""
    parts = []
    t = 0.07
    parts.append(boxo(name + "_fl", (t, 0.08, h + t), (cx - w / 2, y, z0 + h / 2), frame_mat, coll, 0.004))
    parts.append(boxo(name + "_fr", (t, 0.08, h + t), (cx + w / 2, y, z0 + h / 2), frame_mat, coll, 0.004))
    parts.append(boxo(name + "_fb", (w + 0.25, 0.14, 0.08), (cx, y + face * 0.03, z0 - 0.02), frame_mat, coll, 0.006))
    parts.append(boxo(name + "_ft", (w + 0.2, 0.12, 0.12), (cx, y + face * 0.02, z0 + h + 0.06), frame_mat, coll, 0.006))
    if glass:
        g = boxo(name + "_gl", (w, 0.02, h), (cx, y - face * 0.03, z0 + h / 2), M_GLASS, coll, 0); parts.append(g)
        for k in range(1, 3):
            parts.append(boxo(name + "_mz%d" % k, (w, 0.03, 0.025), (cx, y, z0 + h * k / 3), frame_mat, coll, 0))
        parts.append(boxo(name + "_mx", (0.025, 0.03, h), (cx, y, z0 + h / 2), frame_mat, coll, 0))
    if shutters:
        for sx in (-1, 1):
            parts.append(boxo(name + "_sh%d" % sx, (w / 2, 0.04, h), (cx + sx * (w * 0.75 + 0.06), y + face * 0.02, z0 + h / 2), shutters, coll, 0.006))
    return join(parts, name)

# ================================================================== EXT: the square
FY = 6.0                                      # facade front plane
gnd = boxo("EX_Ground", (60, 60, 0.2), (0, 0, -0.106), M_COBBLE, C_EXT, bevel=0)      # 6 mm under the room floor (no z-fight)
# palace facade with W1 (the camera's way in), the balcony door, and a row of windows
W1 = (2.2, 3.8, 0.9, 3.1)
BAL_DOOR = (-3.0, -1.8, 4.2, 6.6)
holes = [W1, BAL_DOOR]
fac = wall_holes("EX_Facade", -9.0, 11.0, FY, FY + 0.3, 0.0, 9.0, holes, M_FACADE, C_EXT)
# plinth, string course, cornice, pilasters
boxo("EX_Plinth", (20.2, 0.12, 0.7), (1.0, FY - 0.05, 0.35), M_STONE, C_EXT, 0.01)
boxo("EX_String", (20.2, 0.18, 0.18), (1.0, FY - 0.06, 3.85), M_TRIM, C_EXT, 0.02)
boxo("EX_Cornice", (20.4, 0.45, 0.35), (1.0, FY - 0.15, 8.85), M_TRIM, C_EXT, 0.03)
boxo("EX_Roof", (20.4, 3.0, 0.2), (1.0, FY + 1.2, 9.6), M_ROOF, C_EXT, 0.0, rot=(math.radians(-35), 0, 0))
for px in (-8.6, -4.5, 0.6, 5.2, 9.8):
    boxo("EX_Pil%.0f" % px, (0.45, 0.12, 8.5), (px, FY - 0.06, 4.25), M_TRIM, C_EXT, 0.015)
# W1: frame and two casement leaves opened inward against the reveals
wl = W1
boxo("EX_W1_sill", (wl[1] - wl[0] + 0.3, 0.42, 0.08), ((wl[0] + wl[1]) / 2, FY + 0.05, wl[2] - 0.04), M_TRIM, C_EXT, 0.01)
boxo("EX_W1_head", (wl[1] - wl[0] + 0.3, 0.14, 0.2), ((wl[0] + wl[1]) / 2, FY - 0.07, wl[3] + 0.1), M_TRIM, C_EXT, 0.01)
for sx, xx in ((-1, wl[0] + 0.02), (1, wl[1] - 0.02)):
    leaf = boxo("EX_W1_leaf%d" % sx, (0.04, 0.78, wl[3] - wl[2] - 0.05), (xx - sx * 0.0, FY + 0.3 + 0.39, (wl[2] + wl[3]) / 2), M_TRIM, C_EXT, 0.005)
    gl = boxo("EX_W1_lgl%d" % sx, (0.012, 0.62, wl[3] - wl[2] - 0.25), (xx - sx * 0.0, FY + 0.3 + 0.39, (wl[2] + wl[3]) / 2), M_GLASS, C_EXT, 0)
    gl.location.x -= sx * 0.03
# decorative windows (ground and first floor), avoiding W1, the balcony door and the stall
for row, (z0, h) in enumerate(((1.1, 2.0), (4.6, 2.2), (7.0, 1.3))):
    for cx in (-7.3, -5.7, -0.4, 1.4, 6.6, 8.3, 3.0):
        if row == 0 and cx in (3.0, 1.4, -0.4): continue
        if row == 1 and cx == -0.4: continue
        window_deco("EX_Win_%d_%.0f" % (row, cx * 10), cx, FY - 0.04, z0, 1.05, h, C_EXT, shutters=None)
# balcony on stone brackets, with a turned balustrade
BX0, BX1, BY0, BZ = -3.8, -1.0, 4.85, 4.2
boxo("EX_Balc_slab", (BX1 - BX0, FY - BY0, 0.2), ((BX0 + BX1) / 2, (BY0 + FY) / 2, BZ - 0.1), M_STONE, C_EXT, 0.02)
for bx in (BX0 + 0.3, (BX0 + BX1) / 2, BX1 - 0.3):
    boxo("EX_Balc_br%.1f" % bx, (0.25, FY - BY0 - 0.1, 0.5), (bx, (BY0 + FY) / 2 + 0.05, BZ - 0.45), M_STONE, C_EXT, 0.03)
bal = []
def balusters(x0, y0, x1, y1, n):
    for i in range(n):
        u = (i + 0.5) / n; x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u
        bal.append(lathe("EX_Bal_%d_%d" % (len(bal), i), [(0.0, 0), (0.05, 0), (0.05, 0.08), (0.03, 0.12), (0.055, 0.35), (0.03, 0.62), (0.05, 0.66), (0.05, 0.72), (0, 0.72)], M_STONE, (x, y, BZ), segs=16))
balusters(BX0 + 0.1, BY0 + 0.1, BX1 - 0.1, BY0 + 0.1, 14)
balusters(BX0 + 0.1, BY0 + 0.25, BX0 + 0.1, FY - 0.1, 5)
balusters(BX1 - 0.1, BY0 + 0.25, BX1 - 0.1, FY - 0.1, 5)
balo = join(bal, "EX_Balusters"); to_col(balo, C_EXT)
boxo("EX_Rail_f", (BX1 - BX0, 0.16, 0.1), ((BX0 + BX1) / 2, BY0 + 0.1, BZ + 0.77), M_STONE, C_EXT, 0.02)
boxo("EX_Rail_l", (0.16, FY - BY0, 0.1), (BX0 + 0.1, (BY0 + FY) / 2, BZ + 0.77), M_STONE, C_EXT, 0.02)
boxo("EX_Rail_r", (0.16, FY - BY0, 0.1), (BX1 - 0.1, (BY0 + FY) / 2, BZ + 0.77), M_STONE, C_EXT, 0.02)
# balcony door: frame, an inner red curtain, and a warm dark room behind
d = BAL_DOOR
boxo("EX_BDoor_head", (d[1] - d[0] + 0.4, 0.16, 0.3), ((d[0] + d[1]) / 2, FY - 0.08, d[3] + 0.15), M_TRIM, C_EXT, 0.01)
for xx in (d[0] - 0.08, d[1] + 0.08):
    boxo("EX_BDoor_j%.1f" % xx, (0.16, 0.16, d[3] - d[2]), (xx, FY - 0.08, (d[2] + d[3]) / 2), M_TRIM, C_EXT, 0.01)
cur = boxo("EX_BDoor_curtain", (d[1] - d[0] + 0.3, 0.05, d[3] - d[2] + 0.1), ((d[0] + d[1]) / 2, FY + 0.6, (d[2] + d[3]) / 2), M_CURTAIN, C_EXT, 0)
wv = cur.modifiers.new("folds", 'WAVE'); wv.use_y = False; wv.height = 0.06; wv.width = 0.25; wv.narrowness = 1.0
ss = cur.modifiers.new("sub", 'SUBSURF'); ss.levels = 3; ss.render_levels = 3; ss.subdivision_type = 'SIMPLE'
cur.modifiers.move(1, 0)
# king's side table on the balcony (round, on a pedestal) - the coffee cup stands on it
BT = Vector((-1.75, 5.35, BZ))
lathe("EX_BTable", [(0.0, 0), (0.18, 0), (0.18, 0.03), (0.05, 0.06), (0.035, 0.45), (0.06, 0.68), (0.26, 0.70), (0.26, 0.74), (0.0, 0.74)], M_DWOOD, BT, segs=40)
to_col(bpy.data.objects["EX_BTable"], C_EXT)
BT_TOP = BT + Vector((0, 0, 0.74))
cup_k, sau_k = cup_saucer("EX_KingCup", (BT_TOP.x + 0.02, BT_TOP.y - 0.06, BT_TOP.z), M_PORC, M_COFFEE)
to_col(cup_k, C_EXT); to_col(sau_k, C_EXT)
pot_k = coffee_pot("EX_KingPot", (BT_TOP.x - 0.10, BT_TOP.y + 0.08, BT_TOP.z), M_SILVER, 0.9); to_col(pot_k, C_EXT)

# ---- the scaffold (top z=1.2), stairs on its left, a chopping block (no axe in use)
SC = Vector((-2.4, 2.2, 1.2))
boxo("EX_Scaf_top", (3.2, 2.2, 0.08), (SC.x, SC.y, SC.z - 0.04), M_PLANK, C_EXT, 0.005)
for i in range(11):
    boxo("EX_Scaf_board%d" % i, (0.012, 2.2, 0.081), (SC.x - 1.6 + 0.29 * (i + 0.5), SC.y, SC.z - 0.04), M_DWOOD, C_EXT, 0)
for px in (-1.5, 0, 1.5):
    for py in (-1.0, 1.0):
        boxo("EX_Scaf_post%.0f%.0f" % (px, py), (0.14, 0.14, SC.z - 0.08), (SC.x + px, SC.y + py, (SC.z - 0.08) / 2), M_PLANK, C_EXT, 0.01)
boxo("EX_Scaf_skirt", (3.2, 0.03, 1.0), (SC.x, SC.y - 1.09, 0.62), M_CLOTH_RED, C_EXT, 0)
for i in range(5):
    boxo("EX_Step%d" % i, (0.32, 1.0, 0.06), (SC.x - 1.6 - 0.16 - 0.3 * (4 - i), SC.y + 0.4, 0.24 * (i + 1) - 0.03), M_PLANK, C_EXT, 0.005)
blk = lathe("EX_Block", [(0.0, 0), (0.22, 0), (0.23, 0.05), (0.22, 0.42), (0.0, 0.42)], M_PLANK, (SC.x + 0.0, SC.y + 0.75, SC.z), segs=24)
to_col(blk, C_EXT)

# ---- the coffee stall between the balcony and W1 (counter, awning, sign with the logo, wares)
ST = Vector((0.9, 4.75, 0.0))
boxo("EX_St_counter", (1.9, 0.62, 0.9), (ST.x, ST.y, 0.45), M_PLANK, C_EXT, 0.01)
boxo("EX_St_top", (2.0, 0.72, 0.05), (ST.x, ST.y, 0.925), M_DWOOD, C_EXT, 0.008)
boxo("EX_St_cloth", (1.95, 0.02, 0.5), (ST.x, ST.y - 0.33, 0.62), M_CLOTH_RED, C_EXT, 0)
for sx in (-1, 1):
    for sy in (-1, 1):
        cylo("EX_St_post%d%d" % (sx, sy), 0.035, 2.25, (ST.x + sx * 0.95, ST.y + sy * 0.32, 1.125), M_DWOOD, C_EXT)
awn = boxo("EX_St_awning", (2.2, 1.1, 0.03), (ST.x, ST.y - 0.12, 2.25), M_AWN, C_EXT, 0, rot=(math.radians(-14), 0, 0))
aw2 = awn.modifiers.new("wave", 'WAVE'); aw2.use_y = False; aw2.height = 0.02; aw2.width = 0.28
ss = awn.modifiers.new("sub", 'SUBSURF'); ss.levels = 3; ss.render_levels = 3; ss.subdivision_type = 'SIMPLE'; awn.modifiers.move(1, 0)
# the sign board on the awning front: DA KRAS FILMS (white logo on deep green board)
sign = boxo("EX_St_sign", (1.5, 0.04, 0.42), (ST.x, ST.y - 0.70, 2.52), M_DWOOD, C_EXT, 0.01)
SIGN_Y = ST.y - 0.725
lg_img = bpy.data.images.load(BRAND); lg_img.name = "DaKrasFilms_logo_white"
m_logo = bpy.data.materials.new("M_Logo"); m_logo.use_nodes = True; nt = m_logo.node_tree; pr = nt.nodes["Principled BSDF"]
tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = lg_img; tx.extension = 'CLIP'
mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs["A"].default_value = (0.02, 0.20, 0.12, 1)
nt.links.new(tx.outputs["Alpha"], mx.inputs["Factor"]); nt.links.new(tx.outputs["Color"], mx.inputs["B"])
nt.links.new(mx.outputs["Result"], pr.inputs["Base Color"]); pr.inputs["Roughness"].default_value = 0.5
asp = lg_img.size[0] / max(1, lg_img.size[1])
bpy.ops.mesh.primitive_plane_add(size=1, location=(ST.x, SIGN_Y, 2.52), rotation=(math.radians(90), 0, 0))
lgp = new_active(C_EXT); lgp.name = "EX_St_logo"; lgp.scale = (1.42, 0.38, 1); lgp.data.materials.append(m_logo)
bpy.ops.object.transform_apply(scale=True)
# fit the logo inside the board, keeping its aspect: UVs mapped to a centred box
uvl = lgp.data.uv_layers.active
bw_, bh_ = 1.42, 0.38
lw = min(bw_, bh_ * asp); lh = lw / asp
for loop in lgp.data.loops:
    co = lgp.data.vertices[loop.vertex_index].co
    uvl.data[loop.index].uv = (0.5 + (co.x - ST.x) / lw, 0.5 + (co.z - 2.52) / lh)
for i in range(2):
    tube("EX_St_chain%d" % i, [(ST.x - 0.6 + 1.2 * i, SIGN_Y + 0.03, 2.73), (ST.x - 0.6 + 1.2 * i, SIGN_Y + 0.25, 2.38)], 0.006, M_IRON)
    to_col(bpy.data.objects["EX_St_chain%d" % i], C_EXT)
# wares: three copper pots (the soldier knocks two off), cups on the counter, bean sacks, a barrel
STOP = 0.95
STALL_POTS = [coffee_pot("EX_StPot%d" % i, (ST.x - 0.55 + 0.32 * i, ST.y - 0.08, STOP), M_COPPER, 1.0) for i in range(3)]
for p in STALL_POTS: to_col(p, C_EXT)
STALL_CUPS = []
for i in range(4):
    cpp, sa = cup_saucer("EX_StCup%d" % i, (ST.x + 0.25 + 0.17 * (i % 2), ST.y - 0.18 + 0.2 * (i // 2), STOP), M_PORC, M_COFFEE)
    to_col(cpp, C_EXT); to_col(sa, C_EXT); STALL_CUPS.append(cpp)
def sack(name, c, h=0.55, r=0.24):
    o = lathe(name, [(0.0, 0), (r * 0.85, 0), (r, 0.08), (r * 1.02, h * 0.55), (r * 0.8, h * 0.85), (r * 0.55, h), (r * 0.6, h + 0.06), (r * 0.45, h + 0.04), (0.0, h + 0.02)], M_SACK, c, segs=24)
    d_ = o.modifiers.new("lumps", 'DISPLACE'); tex = bpy.data.textures.new(name + "_t", 'CLOUDS'); tex.noise_scale = 0.12
    d_.texture = tex; d_.strength = 0.03; sd = o.modifiers.new("sd", 'SUBSURF'); sd.levels = 1; sd.render_levels = 2
    to_col(o, C_EXT); return o
SACK = sack("EX_Sack0", (ST.x - 1.35, ST.y - 0.45, 0))
sack("EX_Sack1", (ST.x + 1.35, ST.y - 0.35, 0), h=0.5)
# beans: the heap in the open sack (top) and the spill that grows on the cobbles (keyed in 02)
bean_proto = lathe("EX_BeanProto", [(0.0, -0.004), (0.004, -0.003), (0.0055, 0.0), (0.004, 0.003), (0.0, 0.004)], M_BEAN, (0, 0, 0), segs=10)
bean_proto.scale = (1.0, 0.75, 0.6); bpy.context.view_layer.objects.active = bean_proto
bpy.ops.object.select_all(action='DESELECT'); bean_proto.select_set(True); bpy.ops.object.transform_apply(scale=True)
def bean_heap(name, c, radius, n, height, seed):
    rnd = random.Random(seed); objs = []
    bm = bmesh.new(); src = bean_proto.data
    for i in range(n):
        rr = radius * math.sqrt(rnd.random()); t = rnd.random() * 2 * math.pi
        z = height * (1 - (rr / radius) ** 2) * rnd.uniform(0.7, 1.0)
        M = Matrix.Translation((c[0] + rr * math.cos(t), c[1] + rr * math.sin(t), c[2] + z + 0.003)) @ Euler((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(0, 6.3))).to_matrix().to_4x4()
        tmp = src.copy(); tmp.transform(M); bm.from_mesh(tmp); bpy.data.meshes.remove(tmp)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C_EXT.objects.link(o); o.data.materials.append(M_BEAN)
    for p in o.data.polygons: p.use_smooth = True
    return o
bean_heap("EX_SackBeans", (ST.x - 1.35, ST.y - 0.45, 0.58), 0.16, 260, 0.05, 1)
SPILL = bean_heap("EX_BeanSpill", (0, 0, 0), 0.55, 1500, 0.03, 2)       # placed and grown in 02
SPILL.location = (ST.x - 1.0, ST.y - 1.05, 0.0)
FLY_BEANS = []
for i in range(24):
    b = bean_proto.copy(); b.data = bean_proto.data; b.name = "EX_FlyBean%d" % i; C_EXT.objects.link(b); FLY_BEANS.append(b)
    b.scale = (1.4,) * 3
bpy.data.objects.remove(bean_proto, do_unlink=False) if False else None
bean_proto.hide_render = True; bean_proto.hide_viewport = True; to_col(bean_proto, C_FX)
# barrel and a crate by the stall (Poly Haven)
crate, _ = imp_ph("wooden_crate_01", "EX_Crate", C_EXT, keep=lambda n: "lid" not in n.lower())
crate.location = (ST.x + 1.55, ST.y + 0.25, 0); crate.rotation_euler = (0, 0, math.radians(80))
bar0, bdim = imp_ph("wooden_barrels_01", "PH_Barrels", C_FX)
# keep only the largest separate piece of the barrel set as one barrel
bpy.context.view_layer.objects.active = bar0; bpy.ops.object.select_all(action='DESELECT'); bar0.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT')
pieces = [o for o in bpy.context.selected_objects]
def vol(o): d = o.dimensions; return d.x * d.y * d.z
pieces.sort(key=vol, reverse=True)
BARREL = pieces[0]; BARREL.name = "EX_Barrel"
for o in pieces[1:]: bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.objects.active = BARREL; BARREL.select_set(True); bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
bb = [BARREL.matrix_world @ Vector(c) for c in BARREL.bound_box]; zmin = min(p.z for p in bb)
BARREL.location = (ST.x - 1.95, ST.y + 0.15, BARREL.location.z - zmin); to_col(BARREL, C_EXT)

# ---- other buildings framing the square (left, right, behind)
def house(name, x0, x1, y, h, matb, face=-1, rot=0.0, cx=None):
    o = boxo(name, (x1 - x0, 0.4, h), ((x0 + x1) / 2, y, h / 2), matb, C_EXT, 0.0)
    rf = boxo(name + "_roof", (x1 - x0 + 0.2, 2.0, 0.15), ((x0 + x1) / 2, y - face * 0.9, h + 0.45), M_ROOF, C_EXT, 0, rot=(math.radians(-face * 30), 0, 0))
    ws = []
    nwin = max(1, int((x1 - x0) / 1.6))
    for r_ in range(int(h // 2.6)):
        for k in range(nwin):
            ws.append(window_deco(name + "_w%d_%d" % (r_, k), x0 + (k + 0.5) * (x1 - x0) / nwin, y + face * 0.2, 0.9 + 2.6 * r_, 0.8, 1.5, C_EXT, shutters=M_BLD[(k + r_) % 5] if r_ % 2 else None, face=face))
    grp = [o, rf] + ws
    if rot:
        pv = Vector((cx if cx is not None else 0, y, 0))
        for g in grp:
            g.matrix_world = Matrix.Translation(pv) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Translation(-pv) @ g.matrix_world
    return grp
# right and left rows of narrow houses (seen in the wide moments), behind the camera at the start
xs_ = [(-14, -11.5), (-11.5, -9.2)]
for i, (x0, x1) in enumerate(((11.2, 13.4), (13.4, 15.8), (15.8, 18.0))):
    house("EX_HouseR%d" % i, x0, x1, FY + 0.2, 7.5 + 1.2 * (i % 2), M_BLD[i])
for i, (x0, x1) in enumerate(((-13.0, -11.0), (-15.2, -13.0))):
    house("EX_HouseL%d" % i, x0, x1, FY + 0.2, 7.0 + 1.5 * (i % 2), M_BLD[(i + 3) % 5])
for i, x0 in enumerate(range(-12, 14, 3)):
    house("EX_HouseF%d" % i, x0, x0 + 3, -9.0, 7.0 + (i % 3), M_BLD[(i + 1) % 5], face=1)
for i, y0 in enumerate(range(-8, 6, 3)):
    grp = house("EX_HouseW%d" % i, -1.5, 1.5, 0.0, 7.5 + (i % 2), M_BLD[(i + 2) % 5], face=-1)
    for g in grp:
        g.matrix_world = Matrix.Translation((-11.5, y0 + 1.5, 0)) @ Matrix.Rotation(math.radians(-90), 4, 'Z') @ g.matrix_world
    grp = house("EX_HouseE%d" % i, -1.5, 1.5, 0.0, 7.0 + ((i + 1) % 2), M_BLD[(i + 4) % 5], face=-1)
    for g in grp:
        g.matrix_world = Matrix.Translation((12.0, y0 + 1.5, 0)) @ Matrix.Rotation(math.radians(90), 4, 'Z') @ g.matrix_world
# a stone fountain-free square: two iron lanterns on posts and planters of shrubs give depth
for i, (lx, ly) in enumerate(((-6.0, 0.5), (5.5, 1.0))):
    cylo("EX_LampPost%d" % i, 0.05, 3.2, (lx, ly, 1.6), M_IRON, C_EXT)
    boxo("EX_LampBox%d" % i, (0.25, 0.25, 0.35), (lx, ly, 3.35), M_GLASS, C_EXT, 0.01)

# ================================================================== INT: the room behind W1 (shared shell, keyed colours)
IX0, IX1, IY0, IY1, IZ1 = -0.8, 7.8, FY + 0.3, 13.5, 5.0
def keyable(name, c):
    m = mat(name, c, rough=0.8)
    return m
M_INWALL = plaster("M_InWall", (0.03, 0.22, 0.15), (0.04, 0.27, 0.18), scale=8.0)   # keyed per dressing in 02
M_INFLOOR = wood("M_InFloor", (0.22, 0.08, 0.03), (0.34, 0.14, 0.05), scale=2.0, rough=0.35)
M_CEIL = plaster("M_InCeil", (0.85, 0.80, 0.70), (0.92, 0.88, 0.78), scale=4.0)
boxo("IN_Floor", (IX1 - IX0, IY1 - IY0, 0.1), ((IX0 + IX1) / 2, (IY0 + IY1) / 2, -0.05), M_INFLOOR, C_INT, 0)
boxo("IN_Ceil", (IX1 - IX0, IY1 - IY0, 0.1), ((IX0 + IX1) / 2, (IY0 + IY1) / 2, IZ1 + 0.05), M_CEIL, C_INT, 0)
boxo("IN_WallBack", (IX1 - IX0, 0.1, IZ1), ((IX0 + IX1) / 2, IY1 + 0.05, IZ1 / 2), M_INWALL, C_INT, 0)
boxo("IN_WallL", (0.1, IY1 - IY0, IZ1), (IX0 - 0.05, (IY0 + IY1) / 2, IZ1 / 2), M_INWALL, C_INT, 0)
boxo("IN_WallR", (0.1, IY1 - IY0, IZ1), (IX1 + 0.05, (IY0 + IY1) / 2, IZ1 / 2), M_INWALL, C_INT, 0)
wall_holes("IN_WallFront", IX0, IX1, IY0 - 0.02, IY0, 0.0, IZ1, [W1], M_INWALL, C_INT)
# panelled dado and gilded cornice (shared)
boxo("IN_Dado_back", (IX1 - IX0, 0.04, 0.9), ((IX0 + IX1) / 2, IY1 - 0.02, 0.45), M_DWOOD, C_INT, 0.005)
boxo("IN_Dado_L", (0.04, IY1 - IY0, 0.9), (IX0 + 0.02, (IY0 + IY1) / 2, 0.45), M_DWOOD, C_INT, 0.005)
boxo("IN_Dado_R", (0.04, IY1 - IY0, 0.9), (IX1 - 0.02, (IY0 + IY1) / 2, 0.45), M_DWOOD, C_INT, 0.005)
boxo("IN_Corn_back", (IX1 - IX0, 0.12, 0.15), ((IX0 + IX1) / 2, IY1 - 0.06, IZ1 - 0.08), M_GOLD, C_INT, 0.01)
boxo("IN_Corn_L", (0.12, IY1 - IY0, 0.15), (IX0 + 0.06, (IY0 + IY1) / 2, IZ1 - 0.08), M_GOLD, C_INT, 0.01)
boxo("IN_Corn_R", (0.12, IY1 - IY0, 0.15), (IX1 - 0.06, (IY0 + IY1) / 2, IZ1 - 0.08), M_GOLD, C_INT, 0.01)
for i, px in enumerate((0.6, 2.2, 3.8, 5.4, 7.0)):
    boxo("IN_PilB%d" % i, (0.22, 0.06, IZ1 - 1.0), (px, IY1 - 0.03, 0.9 + (IZ1 - 1.0) / 2), M_GOLD, C_INT, 0.01)
# the candle chandelier (shared): brass ring with arms and 12 candles; the tilt-up moments frame it
CHX = Vector((3.0, 10.2, 3.7))
ch_parts = [lathe("IN_Chand_body", [(0.0, -0.35), (0.05, -0.33), (0.08, -0.2), (0.05, -0.1), (0.03, 0.0), (0.03, 0.9), (0.0, 0.9)], M_GOLD, CHX, segs=24)]
ch_parts.append(lathe("IN_Chand_ring", [(0.55, -0.02), (0.60, 0.0), (0.60, 0.03), (0.55, 0.05), (0.53, 0.0)], M_GOLD, CHX + Vector((0, 0, -0.1)), segs=48))
CH_CANDLES = []
for i in range(12):
    t = 2 * math.pi * i / 12; pt = CHX + Vector((0.58 * math.cos(t), 0.58 * math.sin(t), -0.05))
    ch_parts.append(lathe("IN_Chand_cup%d" % i, [(0.0, 0), (0.03, 0), (0.035, 0.02), (0.03, 0.03), (0.0, 0.03)], M_GOLD, pt, segs=16))
    ch_parts.append(tube("IN_Chand_arm%d" % i, [CHX + Vector((0, 0, -0.25)), CHX + Vector((0.3 * math.cos(t), 0.3 * math.sin(t), -0.3)), pt], 0.012, M_GOLD))
    CH_CANDLES.append(candle("IN_Chand_c%d" % i, pt + Vector((0, 0, 0.03)), h=0.16, r=0.014, coll=C_INT))
cho = join(ch_parts, "IN_Chandelier"); to_col(cho, C_INT)
ch_light = bpy.data.lights.new("IN_ChandLight", 'POINT'); ch_light.energy = 120; ch_light.color = (1.0, 0.70, 0.40); ch_light.shadow_soft_size = 0.5
ol = bpy.data.objects.new("IN_ChandLight", ch_light); C_INT.objects.link(ol); ol.location = CHX + Vector((0, 0, -0.05))

# ================================================================== CHAMBER (the experiment): table, chairs, pots, doctors' desk
TB = Vector((3.0, 9.55, 0.0))                 # table centre on the floor; the twins sit behind it (y ~ 10.2) facing -Y
tbl, tdim = imp_ph("dining_table", "CH_Table", C_CH, keep=lambda n: "cloth" not in n.lower())
tbl.location = TB; tbl.rotation_euler = (0, 0, 0)
TTOP = tdim.z + 0.006
tc_top = boxo("CH_Cloth", (tdim.x + 0.10, tdim.y + 0.10, 0.006), (TB.x, TB.y, tdim.z + 0.003), M_CLOTH_RED, C_CH, 0.002)
for nm_, sz, lc in (("F", (tdim.x + 0.10, 0.006, 0.36), (TB.x, TB.y - tdim.y / 2 - 0.05, tdim.z - 0.18)),
                    ("L", (0.006, tdim.y + 0.10, 0.36), (TB.x - tdim.x / 2 - 0.05, TB.y, tdim.z - 0.18)),
                    ("R", (0.006, tdim.y + 0.10, 0.36), (TB.x + tdim.x / 2 + 0.05, TB.y, tdim.z - 0.18))):
    sk_ = boxo("CH_ClothSkirt" + nm_, sz, lc, M_CLOTH_RED, C_CH, 0.0)
    wv_ = sk_.modifiers.new("folds", 'WAVE'); wv_.use_y = nm_ != "F"; wv_.use_x = nm_ == "F"; wv_.height = 0.012; wv_.width = 0.12
    s_ = sk_.modifiers.new("sub", 'SUBSURF'); s_.levels = 3; s_.render_levels = 3; s_.subdivision_type = 'SIMPLE'; sk_.modifiers.move(1, 0)
print("TABLE dims", tuple(round(x, 3) for x in tdim))
# tablecloth recoloured deep red; wood darker
for m in []:
    if "cloth" in m.name.lower():
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and "diff" in n.image.name.lower():
                tint(m, (1.6, 0.25, 0.25))
chair, cdim = imp_ph("dining_chair_02", "PH_Chair", C_FX)
print("CHAIR dims", tuple(round(x, 3) for x in cdim))
SEAT_Z = None
CHAIRS = {}
for nm, x in (("A", 2.45), ("B", 3.55)):
    c_ = ph_copy(chair, "CH_Chair" + nm, (x, TB.y + 0.95, 0), rotz=math.radians(180) * 0, coll=C_CH)
    CHAIRS[nm] = c_
# props on the table
TZ = TTOP
POTS_A = [coffee_pot("CH_CoffeePot%d" % i, (1.98, 9.42 + 0.25 * i, TZ), M_COPPER, 1.0) for i in range(3)]
for p in POTS_A: to_col(p, C_CH)
ts_ = glob.glob(os.path.join(PH, "tea_set_01", "*.blend"))[0]
with bpy.data.libraries.load(ts_) as (src, dst): dst.objects = [n for n in src.objects]
tea = {o.name: o for o in dst.objects if o}
def tea_piece(key, name, loc, coll, rotz=0.0):
    o = tea[key].copy(); o.data = tea[key].data.copy(); o.name = name; coll.objects.link(o); o.parent = None
    o.matrix_world = Matrix.Identity(4); o.data.transform(tea[key].matrix_world)
    bb = [v.co for v in o.data.vertices]; mn = Vector([min(v[i] for v in bb) for i in range(3)]); mx_ = Vector([max(v[i] for v in bb) for i in range(3)])
    o.data.transform(Matrix.Translation(-Vector(((mn.x + mx_.x) / 2, (mn.y + mx_.y) / 2, mn.z))))
    o.location = loc; o.rotation_euler = (0, 0, rotz)
    return o
POTS_B = []
for i in range(3):
    tp = tea_piece("tea_set_01_teapot_01", "CH_TeaPot%d" % i, (4.02, 9.42 + 0.25 * i, TZ), C_CH, rotz=math.radians(90))
    tl = tea_piece("tea_set_01_teapot_01_lid", "CH_TeaLid%d" % i, (0, 0, 0), C_CH)
    tl.location = tp.location + Vector((0, 0, tp.dimensions.z - 0.005)); tl.parent = tp; tl.matrix_parent_inverse = tp.matrix_world.inverted()
    POTS_B.append(tp)
print("TEAPOT dims", tuple(round(x, 3) for x in POTS_B[0].dimensions))
# the twins' cups (one each) on saucers, in front of their right hands
CUP_A, SAU_A = cup_saucer("CH_CupA", (2.30, 9.98, TZ), M_PORC, M_COFFEE); to_col(CUP_A, C_CH); to_col(SAU_A, C_CH)
CUP_B, SAU_B = cup_saucer("CH_CupB", (3.40, 9.98, TZ), M_PORC, M_TEA); to_col(CUP_B, C_CH); to_col(SAU_B, C_CH)
for cu_ in (CUP_A, CUP_B):
    set_origin(cu_, cu_.location)
# brass candelabra in the middle of the table
cand, cnd = imp_ph("brass_candleholders", "PH_Cand", C_FX)
print("CANDLEHOLDERS dims", tuple(round(x, 3) for x in cnd))
bpy.data.objects.remove(cand, do_unlink=True)
# the doctors' writing desk (a tall lectern table) to the right, angled to watch the twins
DK = Vector((5.55, 9.25, 0.0)); DROT = math.radians(-37)
desk_top_z = 1.05
boxo("CH_Desk_top", (1.3, 0.62, 0.05), (DK.x, DK.y, desk_top_z), M_DWOOD, C_CH, 0.008, rot=(0, 0, DROT))
for sx in (-1, 1):
    for sy in (-1, 1):
        lp = Vector((sx * 0.58, sy * 0.25, 0)); lp.rotate(Euler((0, 0, DROT)))
        lathe("CH_DeskLeg%d%d" % (sx, sy), [(0.0, 0), (0.035, 0), (0.03, 0.1), (0.045, 0.4), (0.025, 0.85), (0.035, 1.0), (0.0, 1.03)], M_DWOOD, DK + lp, segs=16)
        to_col(bpy.data.objects["CH_DeskLeg%d%d" % (sx, sy)], C_CH)
def ledger(name, c, rotz, coll):
    pg = boxo(name, (0.30, 0.22, 0.025), c, M_PAPER, coll, 0.004, rot=(0, 0, rotz))
    cv = boxo(name + "_cov", (0.32, 0.235, 0.008), (c[0], c[1], c[2] - 0.014), M_LEATHER, coll, 0.002, rot=(0, 0, rotz))
    lines = []
    for k in range(7):
        off = Vector((0.0, -0.08 + 0.025 * k, 0.0135)); off.rotate(Euler((0, 0, rotz)))
        lines.append(boxo(name + "_ln%d" % k, (0.24, 0.002, 0.0008), Vector(c) + off, M_INK, coll, 0, rot=(0, 0, rotz)))
    return join([pg, cv] + lines, name)
LEDGERS = [ledger("CH_Ledger%d" % i, (DK.x + (-0.33 + 0.66 * i) * math.cos(DROT), DK.y + (-0.33 + 0.66 * i) * math.sin(DROT), desk_top_z + 0.04), DROT, C_CH) for i in range(2)]
def quill(name, coll):
    sh = tube(name, [(0, 0, 0), (0, 0, 0.20)], 0.0025, M_FEATHER)
    vane = boxo(name + "_v", (0.002, 0.025, 0.13), (0.0, 0.0, 0.13), M_FEATHER, coll, 0)
    sd = vane.modifiers.new("sd", 'SUBSURF'); sd.levels = 2; sd.render_levels = 2
    nib = lathe(name + "_nib", [(0.0, -0.012), (0.0025, 0.0)], M_INK, (0, 0, 0), segs=8)
    q = join([sh, vane, nib], name); to_col(q, coll); return q
QUILLS = [quill("CH_Quill%d" % i, C_CH) for i in range(2)]
inkp = lathe("CH_Inkpot", [(0.0, 0), (0.03, 0), (0.035, 0.03), (0.02, 0.05), (0.012, 0.055), (0.0, 0.055)], M_INK, DK + Vector((0.11, 0.15, desk_top_z + 0.025)), segs=20)
to_col(inkp, C_CH)
DESK_CANDLE_P = DK + Vector((-0.02, -0.03, desk_top_z + 0.025))
dc_ = lathe("CH_DeskCandleHolder", [(0.0, 0), (0.05, 0), (0.05, 0.01), (0.015, 0.02), (0.012, 0.06), (0.025, 0.07), (0.0, 0.07)], M_GOLD, DESK_CANDLE_P, segs=24)
to_col(dc_, C_CH)
DESK_CANDLE = candle("CH_DeskCandle", DESK_CANDLE_P + Vector((0, 0, 0.07)), h=0.20, r=0.013, coll=C_CH)
# the twins' table candles (burn down in the time-lapse)
TABLE_CANDLES = [candle("CH_TabCandle%d" % i, (2.85 + 0.3 * i, 9.6, TZ + 0.06), h=0.24, r=0.013, coll=C_CH) for i in range(2)]
for i, tcn in enumerate(TABLE_CANDLES):
    lathe("CH_TabHolder%d" % i, [(0.0, 0), (0.045, 0), (0.045, 0.01), (0.012, 0.02), (0.012, 0.05), (0.022, 0.06), (0.0, 0.06)], M_GOLD, (2.85 + 0.3 * i, 9.6, TZ), segs=20)
    to_col(bpy.data.objects["CH_TabHolder%d" % i], C_CH)
# a gothic cabinet and a tall window-light panel (the time-lapse light) on the left wall
cab, _ = imp_ph("GothicCabinet_01", "CH_Cabinet", C_CH)
cab.location = (0.1, 11.8, 0); cab.rotation_euler = (0, 0, math.radians(90))
mir, _ = imp_ph("ornate_mirror_01", "PH_Mirror", C_FX)
for i, px in enumerate((1.4, 4.6)):
    ph_copy(mir, "CH_Mirror%d" % i, (px, IY1 - 0.05, 1.4), rotz=math.radians(180), coll=C_CH, scale=1.6)

# ================================================================== CHAPEL: two coffins on trestles, candles, stained glass
def coffin(name, c, coll, rotz=0.0):
    L, W, H = 2.0, 0.62, 0.48
    bm = bmesh.new()
    prof = [(-L / 2, -W * 0.36), (-L / 2 + 0.55, -W / 2), (L / 2, -W * 0.40), (L / 2, W * 0.40), (-L / 2 + 0.55, W / 2), (-L / 2, W * 0.36)]
    bot = [bm.verts.new((x, y, 0)) for x, y in prof]; top = [bm.verts.new((x * 1.02, y * 1.04, H)) for x, y in prof]
    bm.faces.new(list(reversed(bot))); bm.faces.new(top)
    for i in range(len(prof)):
        j = (i + 1) % len(prof); bm.faces.new((bot[i], bot[j], top[j], top[i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); coll.objects.link(o); o.data.materials.append(M_DWOOD)
    bv = o.modifiers.new("bev", 'BEVEL'); bv.width = 0.02; bv.segments = 3
    lid = o.copy(); lid.data = o.data.copy(); lid.name = name + "_lid"; coll.objects.link(lid); lid.scale = (1.04, 1.06, 0.18)
    lid.location = (0, 0, H)
    # a brass cross on the lid
    crs = [boxo(name + "_cr1", (0.5, 0.06, 0.02), (0.1, 0, H + 0.1), M_GOLD, coll, 0.004), boxo(name + "_cr2", (0.06, 0.3, 0.02), (-0.03, 0, H + 0.1), M_GOLD, coll, 0.004)]
    grp = join([o, lid] + crs, name)
    grp.location = c; grp.rotation_euler = (0, 0, rotz)
    return grp
COFFINS = []
for i, x in enumerate((2.05, 3.95)):
    for k in (-0.7, 0.7):
        boxo("CP_Trestle%d%d" % (i, k > 0), (0.06, 0.62, 0.62), (x, 9.6 + k, 0.31), M_DWOOD, C_CP, 0.005)
    cf = coffin("CP_Coffin%d" % i, (x, 9.6, 0.62), C_CP, rotz=math.radians(90))
    COFFINS.append(cf)
# the doctors' tricorns and closed ledgers rest on the lids (who died)
HAT_PROTO = []
for i, cf in enumerate(COFFINS):
    lg = ledger("CP_Ledger%d" % i, (cf.location.x, 9.15, 0.62 + 0.57), 0.0, C_CP)
# candle stands: one at the head of each coffin + the flame-match candle at the desk-candle position
def candle_stand(name, c, h, coll):
    st = lathe(name, [(0.0, 0), (0.14, 0), (0.14, 0.03), (0.04, 0.08), (0.025, h - 0.06), (0.06, h - 0.02), (0.07, h), (0.0, h)], M_GOLD, c, segs=24)
    to_col(st, coll)
    return candle(name + "_c", Vector(c) + Vector((0, 0, h)), h=0.28, r=0.018, coll=coll)
CP_MATCH = candle_stand("CP_MatchStand", (DESK_CANDLE_P.x, DESK_CANDLE_P.y, 0), DESK_CANDLE_P.z + 0.07, C_CP)   # flame at the same spot
for i, cf in enumerate(COFFINS):
    candle_stand("CP_Stand%d" % i, (cf.location.x, 8.55, 0), 1.25, C_CP)
for i, px in enumerate((0.9, 3.0, 5.1)):
    sgm = bpy.data.materials.new("M_Stained%d" % i); sgm.use_nodes = True; nt = sgm.node_tree; pr = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    pr.inputs["Emission Strength"].default_value = 4.0; nt.links.new(vo.outputs["Color"], pr.inputs["Emission Color"]); nt.links.new(vo.outputs["Color"], pr.inputs["Base Color"])
    sg = boxo("CP_Glass%d" % i, (0.9, 0.03, 2.2), (px, IY1 - 0.05, 2.6), sgm, C_CP, 0)
    boxo("CP_GlassFr%d" % i, (1.05, 0.06, 2.35), (px, IY1 - 0.03, 2.6), M_STONE, C_CP, 0.01)
for i in range(3):
    boxo("CP_Pew%d" % i, (2.2, 0.45, 0.08), (-0.2 + 0.0, 7.4 + 1.0 * i, 0.45), M_DWOOD, C_CP, 0.01, rot=(0, 0, math.radians(90)))

# ================================================================== BALL: mirrors, gilded pilasters, potted orange trees
for i, px in enumerate((0.9, 3.0, 5.1)):
    ph_copy(mir, "BA_Mirror%d" % i, (px, IY1 - 0.05, 1.2), rotz=math.radians(180), coll=C_BA, scale=2.4)
for i, py in enumerate((8.0, 10.0, 12.0)):
    ph_copy(mir, "BA_MirrorL%d" % i, (IX0 + 0.05, py, 1.2), rotz=math.radians(-90), coll=C_BA, scale=2.0)
    ph_copy(mir, "BA_MirrorR%d" % i, (IX1 - 0.05, py, 1.2), rotz=math.radians(90), coll=C_BA, scale=2.0)
gob, _ = imp_ph("brass_goblets", "BA_Goblets", C_BA)
boxo("BA_Sideboard", (1.6, 0.5, 0.9), (6.6, 12.8, 0.45), M_DWOOD, C_BA, 0.01)
gob.location = (6.6, 12.8, 0.9)
# the pistol (flintlock): stock, barrel, lock (held by the assassin in 02)
pst = [tube("BA_Pistol_barrel", [(0, 0, 0), (0.26, 0, 0)], 0.009, M_IRON),
       tube("BA_Pistol_stock", [(-0.005, 0, -0.005), (-0.06, 0, -0.03), (-0.11, 0, -0.10), (-0.14, 0, -0.13)], 0.017, M_DWOOD),
       boxo("BA_Pistol_lock", (0.05, 0.02, 0.03), (-0.01, 0.012, 0.0), M_STEEL, C_BA, 0.003)]
PISTOL = join(pst, "BA_Pistol"); to_col(PISTOL, C_BA)
FLASH = lathe("FX_MuzzleFlash", [(0.0, 0), (0.04, 0.02), (0.07, 0.07), (0.05, 0.14), (0.0, 0.2)], emit_mat("M_Muzzle", (1.0, 0.75, 0.3), 60.0), (0, 0, 0), segs=16)
to_col(FLASH, C_BA)
SMOKE_M = bpy.data.materials.new("M_Smoke"); SMOKE_M.use_nodes = True; nt = SMOKE_M.node_tree
for n in list(nt.nodes):
    if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
dfs = nt.nodes.new("ShaderNodeBsdfDiffuse"); dfs.inputs["Color"].default_value = (0.95, 0.95, 0.97, 1)
trs = nt.nodes.new("ShaderNodeBsdfTransparent")
tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 4.0; nz.inputs["Detail"].default_value = 4.0
lw_ = nt.nodes.new("ShaderNodeLayerWeight"); lw_.inputs["Blend"].default_value = 0.4
mm = nt.nodes.new("ShaderNodeMath"); mm.operation = 'MULTIPLY'
mm2 = nt.nodes.new("ShaderNodeMath"); mm2.operation = 'MULTIPLY'; mm2.inputs[1].default_value = 0.45
inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(lw_.outputs["Facing"], inv.inputs[1])
nt.links.new(nz.outputs["Fac"], mm.inputs[0]); nt.links.new(inv.outputs[0], mm.inputs[1]); nt.links.new(mm.outputs[0], mm2.inputs[0])
ms = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(mm2.outputs[0], ms.inputs["Fac"])
nt.links.new(trs.outputs[0], ms.inputs[1]); nt.links.new(dfs.outputs[0], ms.inputs[2])
nt.links.new(ms.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
SMOKE_M.blend_method = 'BLEND' if hasattr(SMOKE_M, "blend_method") else None
bpy.ops.mesh.primitive_ico_sphere_add(radius=0.1, subdivisions=3, location=(0, 0, 0))
PUFF = new_active(C_BA); PUFF.name = "FX_GunSmoke"; PUFF.data.materials.append(SMOKE_M)
dpf = PUFF.modifiers.new("d", 'DISPLACE'); tpf = bpy.data.textures.new("puff", 'CLOUDS'); tpf.noise_scale = 0.4; dpf.texture = tpf; dpf.strength = 0.08
bpy.ops.object.shade_smooth()

# ================================================================== BED: gothic bed, blanket over the old twin B, chair, window table
bed, bdim_ = imp_ph("GothicBed_01", "BE_Bed", C_BE)
print("BED dims", tuple(round(x, 3) for x in bdim_))
BED_C = Vector((4.85, 7.75, 0.0))
bed.location = BED_C; bed.rotation_euler = (0, 0, math.radians(90))          # head at +X (right wall side)
# mattress, pillow and the loose blanket are built in 02 (they need old twin B's lying pose)
side, _ = imp_ph("painted_wooden_nightstand", "BE_Side", C_BE) if glob.glob(os.path.join(PH, "painted_wooden_nightstand", "*.blend")) else (None, None)
WT = Vector((2.45, 7.0, 0.0))                 # small round table by the window with the coffee
lathe("BE_WinTable", [(0.0, 0), (0.17, 0), (0.17, 0.03), (0.04, 0.06), (0.03, 0.5), (0.05, 0.66), (0.24, 0.68), (0.24, 0.72), (0.0, 0.72)], M_DWOOD, WT, segs=40)
to_col(bpy.data.objects["BE_WinTable"], C_BE)
WT_TOP = WT + Vector((0, 0, 0.72))
CUP_OLD, SAU_OLD = cup_saucer("BE_CupOld", (WT_TOP.x + 0.06, WT_TOP.y + 0.05, WT_TOP.z), M_PORC, M_COFFEE)
to_col(CUP_OLD, C_BE); to_col(SAU_OLD, C_BE); set_origin(CUP_OLD, CUP_OLD.location)
pot_o = coffee_pot("BE_Pot", (WT_TOP.x - 0.1, WT_TOP.y - 0.06, WT_TOP.z), M_COPPER, 0.9); to_col(pot_o, C_BE)
arm, adim = imp_ph("ArmChair_01", "PH_Arm", C_FX) if glob.glob(os.path.join(PH, "ArmChair_01", "*.blend")) else (None, None)
ch_old = ph_copy(chair, "BE_Chair", (3.25, 7.25, 0), rotz=math.radians(-90), coll=C_BE)
for i, cy_ in enumerate((7.0, 8.6)):
    pass
# curtains either side of W1 (inside)
for sx in (-1, 1):
    cu2 = boxo("BE_Curtain%d" % sx, (0.55, 0.05, 3.4), (3.0 + sx * 1.15, IY0 + 0.12, 1.75), M_CLOTH_BLUE, C_BE, 0)
    w2 = cu2.modifiers.new("folds", 'WAVE'); w2.use_y = False; w2.height = 0.05; w2.width = 0.16
    s2 = cu2.modifiers.new("sub", 'SUBSURF'); s2.levels = 3; s2.render_levels = 3; s2.subdivision_type = 'SIMPLE'; cu2.modifiers.move(1, 0)
BED_CANDLE_P = Vector((6.3, 6.75, 0.0))

# ================================================================== FX: the steam skull over the king's cup, cup steam wisps
SK = bpy.data.materials.new("M_SteamSkull"); SK.use_nodes = True; nt = SK.node_tree
for n in list(nt.nodes):
    if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
dfs = nt.nodes.new("ShaderNodeBsdfDiffuse"); dfs.inputs["Color"].default_value = (0.70, 0.78, 0.88, 1)
ems = nt.nodes.new("ShaderNodeEmission"); ems.inputs["Color"].default_value = (0.85, 0.92, 1.0, 1); ems.inputs["Strength"].default_value = 0.25
ad = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(dfs.outputs[0], ad.inputs[0]); nt.links.new(ems.outputs[0], ad.inputs[1])
trs = nt.nodes.new("ShaderNodeBsdfTransparent")
tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.0; nz.inputs["Detail"].default_value = 6.0
lw_ = nt.nodes.new("ShaderNodeLayerWeight"); lw_.inputs["Blend"].default_value = 0.35
inv = nt.nodes.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
mm = nt.nodes.new("ShaderNodeMath"); mm.operation = 'MULTIPLY'
op_ = nt.nodes.new("ShaderNodeValue"); op_.outputs[0].default_value = 0.0; op_.name = "Opacity"; op_.label = "Opacity"
mm2 = nt.nodes.new("ShaderNodeMath"); mm2.operation = 'MULTIPLY'
nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(lw_.outputs["Facing"], inv.inputs[1])
nt.links.new(nz.outputs["Fac"], mm.inputs[0]); nt.links.new(inv.outputs[0], mm.inputs[1])
nt.links.new(mm.outputs[0], mm2.inputs[0]); nt.links.new(op_.outputs[0], mm2.inputs[1])
ms = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(mm2.outputs[0], ms.inputs["Fac"])
nt.links.new(trs.outputs[0], ms.inputs[1]); nt.links.new(ad.outputs[0], ms.inputs[2])
nt.links.new(ms.outputs[0], nt.nodes["Material Output"].inputs["Surface"])

def skull_mesh(name):
    """a stylised skull for the steam: cranium, cheekbones, eye sockets, nasal hole, jaw with teeth (sculpted from primitives,
    then one remesh so it reads as one soft smoke form)"""
    parts = []
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.1, location=(0, 0.01, 0.03), segments=32, ring_count=16); cr = bpy.context.active_object; cr.scale = (0.85, 1.0, 0.95); parts.append(cr)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.06, location=(0, -0.045, -0.045), segments=24, ring_count=12); fc = bpy.context.active_object; fc.scale = (1.05, 0.8, 0.9); parts.append(fc)
    bpy.ops.mesh.primitive_cube_add(size=0.07, location=(0, -0.035, -0.11)); jw = bpy.context.active_object; jw.scale = (1.0, 0.75, 0.5); parts.append(jw)
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.022, location=(sx * 0.052, -0.06, -0.055), segments=16, ring_count=8); parts.append(bpy.context.active_object)
    sk = join(parts, name)
    rm = sk.modifiers.new("rm", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.006
    bpy.context.view_layer.objects.active = sk; bpy.ops.object.modifier_apply(modifier="rm")
    cuts = []
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.027, location=(sx * 0.035, -0.085, -0.02), segments=16, ring_count=8); cuts.append(bpy.context.active_object)
    bpy.ops.mesh.primitive_cone_add(radius1=0.014, radius2=0.004, depth=0.04, location=(0, -0.1, -0.06), rotation=(math.radians(180), 0, 0)); cuts.append(bpy.context.active_object)
    for k in range(6):
        bpy.ops.mesh.primitive_cube_add(size=0.006, location=(-0.0175 + 0.007 * k, -0.07, -0.098)); t_ = bpy.context.active_object; t_.scale = (0.5, 3.0, 2.2); cuts.append(t_)
    for ct in cuts:
        bo = sk.modifiers.new("c", 'BOOLEAN'); bo.object = ct; bo.operation = 'DIFFERENCE'; bo.solver = 'EXACT'
        bpy.context.view_layer.objects.active = sk; bpy.ops.object.modifier_apply(modifier="c")
        bpy.data.objects.remove(ct, do_unlink=True)
    sm = sk.modifiers.new("sm", 'SMOOTH'); sm.iterations = 4; sm.factor = 0.6
    bpy.context.view_layer.objects.active = sk; bpy.ops.object.modifier_apply(modifier="sm")
    for p in sk.data.polygons: p.use_smooth = True
    return sk
SKULL = skull_mesh("FX_SteamSkull"); SKULL.data.materials.clear(); SKULL.data.materials.append(SK)
for p_ in SKULL.data.polygons: p_.material_index = 0; to_col(SKULL, C_EXT)
SKULL.location = cup_k.location + Vector((0, 0, 0.26)); SKULL.scale = (1.15,) * 3
wob = SKULL.modifiers.new("wobble", 'DISPLACE'); wt = bpy.data.textures.new("skullwob", 'CLOUDS'); wt.noise_scale = 0.06; wob.texture = wt; wob.strength = 0.012
wob.texture_coords = 'GLOBAL'
# steam wisps (thin twisted ribbons) for the hot cups/pots: one prototype, copied per cup in 02
def wisp(name, h=0.22, r=0.008, twist=2.0):
    pts = [(0.012 * math.sin(twist * 6.28 * k / 12), 0.012 * math.cos(twist * 4 * k / 12), h * k / 12) for k in range(13)]
    o = tube(name, pts, r, SK); to_col(o, C_FX)
    tp = o.modifiers.new("taper", 'SIMPLE_DEFORM'); tp.deform_method = 'TAPER'; tp.factor = -0.6; tp.deform_axis = 'Z'
    return o
WISP = wisp("FX_WispProto")
WM = SK.copy(); WM.name = "M_Wisp"; WM.node_tree.nodes["Opacity"].outputs[0].default_value = 0.35
WISP.data.materials.clear(); WISP.data.materials.append(WM)
WISP.hide_render = True; WISP.hide_viewport = True

# ================================================================== lights
def light(name, kind, energy, loc, rot=(0, 0, 0), size=1.0, color=(1, 1, 1), c=None):
    L = bpy.data.lights.new(name, kind); L.energy = energy; L.color = color
    if kind == 'AREA': L.size = size; L.shape = 'DISK'
    if kind == 'SUN': L.angle = math.radians(3)
    if kind in ('POINT', 'SPOT'): L.shadow_soft_size = size
    o = bpy.data.objects.new(name, L); (c or C_EXT).objects.link(o); o.location = loc; o.rotation_euler = rot
    return o
light("EX_Sun", 'SUN', 4.2, (0, -5, 10), rot=(math.radians(48), 0, math.radians(-30)), color=(1.0, 0.92, 0.78))
light("EX_Fill", 'AREA', 900, (0, -6, 6), rot=(math.radians(60), 0, 0), size=8, color=(0.75, 0.85, 1.0))
light("EX_BalcKey", 'AREA', 160, (-1.0, 3.6, 6.4), rot=(math.radians(45), 0, math.radians(-30)), size=1.5, color=(1.0, 0.93, 0.85))
light("EX_StallKey", 'AREA', 120, (1.6, 3.2, 2.6), rot=(math.radians(55), 0, math.radians(-20)), size=1.5, color=(1.0, 0.92, 0.82))
# interior: a cool daylight from W1 + a warm key over the action + candle glow; keyed per dressing in 02
light("IN_Window", 'AREA', 500, (3.0, IY0 + 0.25, 2.2), rot=(math.radians(80), 0, 0), size=1.6, color=(0.85, 0.90, 1.0), c=C_INT)
light("IN_Key", 'AREA', 260, (2.2, 7.3, 3.6), rot=(math.radians(40), 0, math.radians(-25)), size=2.0, color=(1.0, 0.85, 0.65), c=C_INT)
light("IN_Fill", 'AREA', 140, (5.5, 7.0, 3.0), rot=(math.radians(50), 0, math.radians(35)), size=2.0, color=(0.85, 0.85, 1.0), c=C_INT)
light("IN_Rim", 'AREA', 150, (3.0, 12.8, 3.6), rot=(math.radians(-50), 0, 0), size=2.5, color=(1.0, 0.75, 0.5), c=C_INT)
light("CH_CandleGlow", 'POINT', 25, (3.0, TB.y + 0.2, TZ + 0.45), size=0.15, color=(1.0, 0.6, 0.25), c=C_CH)
light("CH_DeskGlow", 'POINT', 12, DESK_CANDLE_P + Vector((0, 0, 0.4)), size=0.1, color=(1.0, 0.6, 0.25), c=C_CH)
light("CP_Glow", 'POINT', 60, (3.0, 8.6, 1.9), size=0.3, color=(1.0, 0.6, 0.25), c=C_CP)
light("BE_Glow", 'POINT', 30, (5.6, 7.0, 1.8), size=0.3, color=(1.0, 0.65, 0.35), c=C_BE)

# ================================================================== look and render settings (fast, zero-error)
sc.render.engine = 'CYCLES'; cy = sc.cycles
cy.samples = 24; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05; cy.adaptive_min_samples = 8
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
try:
    vl = sc.view_layers[0]; vl.cycles.denoising_store_passes = False
except Exception: pass
cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 4; cy.transparent_max_bounces = 8
cy.volume_bounces = 0
cy.caustics_reflective = False; cy.caustics_refractive = False
cy.light_sampling_threshold = 0.02
sc.render.use_persistent_data = True
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2; cy.texture_limit_render = '2048'
sc.render.use_motion_blur = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.0
sc.world = sc.world or bpy.data.worlds.new("World")
w = sc.world; w.use_nodes = True; nt = w.node_tree
for n in list(nt.nodes):
    if n.type != 'OUTPUT_WORLD': nt.nodes.remove(n)
tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sp.inputs[0])
mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.5; mr.inputs["From Max"].default_value = 0.8; nt.links.new(sp.outputs["Z"], mr.inputs["Value"])
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.50, 0.78, 1.0, 1); cr.color_ramp.elements[1].color = (0.04, 0.30, 0.90, 1)
nt.links.new(mr.outputs["Result"], cr.inputs["Fac"])
bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = 1.0; nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
nt.links.new(bg.outputs[0], [n for n in nt.nodes if n.type == 'OUTPUT_WORLD'][0].inputs["Surface"])
# camera
cd = bpy.data.cameras.new("CAM_Film"); cd.lens = 35; cd.clip_start = 0.02; cd.clip_end = 120; cd.sensor_width = 36
cam = bpy.data.objects.new("CAM_Film", cd); sc.collection.objects.link(cam); sc.camera = cam
for _m in bpy.data.materials: _m.use_fake_user = False
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("BUILD_DONE", OUT)
