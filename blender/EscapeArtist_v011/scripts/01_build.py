"""EscapeArtist v011 stage A (from scratch): sets, three characters (one model each), props, look.
blender -b --python 01_build.py -- <glb_dir> <out.blend>

Layout (metres, Z up; every rig stays at the world origin and moves by its root bone):
  CELL A    barred cell, x -1.5..1.5, y 0..3.0. The front (y=0) is a wall of bars on the corridor; the door section
            x 0.25..1.15 is hinged at x=1.15 and swings out into the corridor. Lock box near the free edge (x 0.33).
            Bunk on the left wall, a desk + stool on the right wall, a high barred window in the back wall.
  CORRIDOR  y -2.4..0, x -8.4..10. Exit doorway (bright) at the west end x=-8.4.
  SOLITARY  x 4.0..6.2, y 0..3.0: solid steel door with a light slot on the corridor; a chest-high barred window
            (2 bars) in the back wall over the yard; bunk on the east wall; tally marks on the west wall.
  YARD      outside the back wall (y>3.25): gravel, the chain-link fence at y=10 with razor wire; a blanket over the
            wire at x=-4; outside the fence (y>10): field, candles and blank placards tied to the fence at x 4..6.
            A searchlight tower at (-8, 6).
  WORKSHOP  x=40 island: the boy's memory. Bench under a window, stool, gears, the father's red toolbox (logo)."""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "lib_build.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT = a[0], a[1]
PKG = os.path.dirname(HERE)
random.seed(34)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 60
sc.frame_start, sc.frame_end = 1, 2815
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
LOGO_W = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_white.png"
WX = 40.0          # workshop island

def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_CHAR, C_PRISON, C_YARD, C_WS, C_PROP = col("CHAR"), col("PRISON"), col("YARD"), col("WORKSHOP"), col("PROPS")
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

PR_, PB_ = human("Pris", 1.0, 0.5, {"asian": 0.05, "caucasian": 0.85, "african": 0.10}, "short02/short02.mhclo",
                 "young_caucasian_male/young_caucasian_male.mhmat", "eyebrow001/eyebrow001.mhclo", height=0.55, weight=0.45,
                 muscle=0.5, clothes=["male_casualsuit06/male_casualsuit06.mhclo", "shoes03/shoes03.mhclo"])
GR_, GB_ = human("Guard", 1.0, 0.62, {"asian": 0.05, "caucasian": 0.25, "african": 0.70}, "short01/short01.mhclo",
                 "middleage_african_male/middleage_african_male.mhmat", "eyebrow002/eyebrow002.mhclo", height=0.6, weight=0.62,
                 muscle=0.6, clothes=["male_casualsuit01/male_casualsuit01.mhclo", "shoes03/shoes03.mhclo"])
BR_, BB_ = human("Boy", 1.0, 0.16, {"asian": 0.05, "caucasian": 0.85, "african": 0.10}, "short04/short04.mhclo",
                 "young_caucasian_male/young_caucasian_male.mhmat", "eyebrow001/eyebrow001.mhclo", height=0.5, weight=0.45,
                 muscle=0.4, clothes=["male_casualsuit03/male_casualsuit03.mhclo", "shoes05/shoes05.mhclo"])
PROT_SPEC = [  # name, gender, age, race, hair, skin, eyebrow, height, weight, clothes, hair colour, clothes tint
    ("Prot1", 0.0, 0.40, {"african": 0.85, "caucasian": 0.10, "asian": 0.05}, "afro01/afro01.mhclo", "young_african_female/young_african_female.mhmat",
     "eyebrow010/eyebrow010.mhclo", 0.45, 0.5, ["female_casualsuit02/female_casualsuit02.mhclo", "shoes01/shoes01.mhclo"], (0.05, 0.03, 0.02), (1.0, 0.75, 0.6)),
    ("Prot2", 1.0, 0.70, {"caucasian": 0.90, "asian": 0.05, "african": 0.05}, "short03/short03.mhclo", "middleage_caucasian_male/middleage_caucasian_male.mhmat",
     "eyebrow002/eyebrow002.mhclo", 0.55, 0.6, ["male_casualsuit02/male_casualsuit02.mhclo", "shoes02/shoes02.mhclo"], (0.45, 0.42, 0.40), (0.7, 0.9, 1.2)),
    ("Prot3", 0.0, 0.45, {"asian": 0.85, "caucasian": 0.15, "african": 0.0}, "bob02/bob02.mhclo", "young_asian_female/young_asian_female.mhmat",
     "eyebrow011/eyebrow011.mhclo", 0.40, 0.45, ["female_casualsuit01/female_casualsuit01.mhclo", "shoes06/shoes06.mhclo"], (0.04, 0.03, 0.03), (1.25, 0.55, 0.75)),
    ("Prot4", 1.0, 0.45, {"african": 0.60, "caucasian": 0.30, "asian": 0.10}, "short01/short01.mhclo", "young_african_male/young_african_male.mhmat",
     "eyebrow003/eyebrow003.mhclo", 0.60, 0.5, ["male_casualsuit04/male_casualsuit04.mhclo", "shoes04/shoes04.mhclo"], (0.04, 0.03, 0.02), (1.0, 1.0, 1.0)),
]
PROTS = []
for nm, g, ag, rc, hr, sk_, eb, ht, wt, cl, hcol, ctint in PROT_SPEC:
    r_, b_ = human(nm, g, ag, rc, hr, sk_, eb, height=ht, weight=wt, muscle=0.5, clothes=cl)
    PROTS.append((r_, b_, hcol, ctint))
for r, b in [(PR_, PB_), (GR_, GB_), (BR_, BB_)] + [(r_, b_) for r_, b_, _, _ in PROTS]:
    bake_keys(b); eye_fix(r)
    if r.name in ("Pris", "Guard", "Boy", "Prot2", "Prot4"): flatten_chest(r, b)
for r_, b_, hcol, ctint in PROTS:
    for c in r_.children:
        if c.type != 'MESH': continue
        nl = c.name.lower()
        if any(k in nl for k in ("afro", "bob", "short", "eyebrow")):
            for m in c.data.materials: tint(m, hcol)
        if "suit" in nl:
            for m in c.data.materials:
                for nd in m.node_tree.nodes:      # the tee with the MakeHuman print painted out (00_textures.py)
                    if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower():
                        base = nd.image.name.replace("_diffuse", "").split(".")[0]
                        pth = os.path.join(PKG, "assets/tex/prot_%s_diffuse.png" % base)
                        if os.path.exists(pth):
                            im_ = bpy.data.images.get("prot_%s_diffuse" % base) or bpy.data.images.load(pth)
                            im_.name = "prot_%s_diffuse" % base; nd.image = im_
                            print("TEE print removed", c.name, base)
                tint(m, ctint)
        if "teeth" in nl:
            for m in c.data.materials: tint(m, (1.5, 1.45, 1.4))
        if c.name.endswith(".body"):
            for m in c.data.materials: tint(m, (1.0, 0.86, 0.74))
        if "suit" in nl or "shoes" in nl:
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
for r in (PR_, GR_, BR_):
    for m in [m for c in r.children if c.type == 'MESH' and "high-poly" in c.name for m in c.data.materials]:
        for n in m.node_tree.nodes:
            if n.type == 'GROUP' and "IrisMajorColor" in n.inputs:
                n.inputs["IrisMajorColor"].default_value = (0.13, 0.07, 0.03, 1); n.inputs["IrisMinorColor"].default_value = (0.05, 0.03, 0.01, 1)
HAIRC = {PR_: (0.22, 0.12, 0.06), GR_: (0.06, 0.04, 0.03), BR_: (0.30, 0.17, 0.08)}
for rig, c_ in HAIRC.items():
    for c in rig.children:
        if c.type == 'MESH' and any(k in c.name.lower() for k in ("short", "eyebrow")):
            for m in c.data.materials: tint(m, c_)
for b, t in ((PB_, (1.0, 0.84, 0.70)), (GB_, (1.0, 0.86, 0.76)), (BB_, (1.0, 0.84, 0.72))):
    for m in b.data.materials: tint(m, t)
for rig in (PR_, GR_, BR_):
    for c in rig.children:
        if c.type == 'MESH' and "teeth" in c.name:
            for m in c.data.materials: tint(m, (1.5, 1.45, 1.4))
# the prisoner's orange T-shirt (MakeHuman print removed, 00_textures.py)
tee = bpy.data.images.load(os.path.join(PKG, "assets/tex/pris_tee_diffuse.png")); tee.name = "pris_tee_diffuse"
P_CL = [c for c in PR_.children if c.type == 'MESH' and "casualsuit06" in c.name][0]; P_CL.name = "Pris.clothes"
for m in P_CL.data.materials:
    for nd in m.node_tree.nodes:
        if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower(): nd.image = tee
        if nd.type == 'NORMAL_MAP': nd.inputs["Strength"].default_value = 0.5
G_CL = [c for c in GR_.children if c.type == 'MESH' and "casualsuit01" in c.name][0]; G_CL.name = "Guard.clothes"
B_CL = [c for c in BR_.children if c.type == 'MESH' and "casualsuit03" in c.name][0]; B_CL.name = "Boy.clothes"
for m in G_CL.data.materials: tint(m, (0.75, 0.85, 1.25))         # deeper navy uniform
# solid garments: real thickness, no open edges
for rig in (PR_, GR_, BR_):
    for c in rig.children:
        if c.type == 'MESH' and ("clothes" in c.name or "shoes" in c.name):
            so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
            i = c.modifiers.find("solid")
            while i > c.modifiers.find("Armature") + 1:
                c.modifiers.move(i, i - 1); i -= 1
    for c in rig.children: to_col(c, C_CHAR)
    to_col(rig, C_CHAR)
# the prisoner's hair greys over the decades: a mix factor on the hair + eyebrow materials (keyed in stage B)
GREY = []
for c in PR_.children:
    if c.type == 'MESH' and any(k in c.name.lower() for k in ("short", "eyebrow")):
        for m in c.data.materials:
            for nd in list(m.node_tree.nodes):
                if nd.type == 'MIX' and nd.data_type == 'RGBA' and nd.blend_type == 'MULTIPLY':
                    mx = m.node_tree.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'
                    mx.inputs['B'].default_value = (0.62, 0.60, 0.58, 1); mx.inputs['Factor'].default_value = 0.0
                    out = list(nd.outputs['Result'].links)
                    m.node_tree.links.new(nd.outputs['Result'], mx.inputs['A'])
                    for lk in out: m.node_tree.links.new(mx.outputs['Result'], lk.to_socket)
                    mx.name = "AGE_MIX"; GREY.append(m.name)
print("GREY mats", GREY)

# ================================================================== materials
def brickmat(name, c1, c2, mortar, scale=3.0, bw=0.5, rh=0.25, msize=0.02, rough=0.8, bump=0.25, vertical=True):
    m = mat(name, c1, rough=rough)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = scale; br.offset = 0.5
    br.inputs["Color1"].default_value = (*c1, 1); br.inputs["Color2"].default_value = (*c2, 1)
    br.inputs["Mortar"].default_value = (*mortar, 1); br.inputs["Mortar Size"].default_value = msize
    br.inputs["Brick Width"].default_value = bw; br.inputs["Row Height"].default_value = rh
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 18.0
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'OVERLAY'; mx.inputs['Factor'].default_value = 0.25
    if vertical:
        se = nt.nodes.new("ShaderNodeSeparateXYZ"); ad = nt.nodes.new("ShaderNodeMath"); ad.operation = 'ADD'
        co = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(tc.outputs["Object"], se.inputs[0]); nt.links.new(se.outputs["X"], ad.inputs[0]); nt.links.new(se.outputs["Y"], ad.inputs[1])
        nt.links.new(ad.outputs[0], co.inputs["X"]); nt.links.new(se.outputs["Z"], co.inputs["Y"])
        nt.links.new(co.outputs[0], br.inputs["Vector"])
    else:
        nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(br.outputs["Color"], mx.inputs['A']); nt.links.new(nz.outputs["Color"], mx.inputs['B'])
    nt.links.new(mx.outputs['Result'], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.01
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m

def twotone(name, low, high, split=1.15, scale=3.0):
    """painted block wall: a deep colour below the dado line, a lighter tint above; brick relief in the paint"""
    m = brickmat(name, low, tuple(x * 0.92 for x in low), tuple(x * 0.7 for x in low), scale=scale, bw=0.4, rh=0.2, msize=0.012, rough=0.55, bump=0.18)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    src = p.inputs["Base Color"].links[0].from_socket
    tc = [n for n in nt.nodes if n.type == 'TEX_COORD'][0]
    se = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], se.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = split
    nt.links.new(se.outputs["Z"], gt.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    mx.inputs['B'].default_value = (high[0] / low[0], high[1] / low[1], high[2] / low[2], 1)
    nt.links.new(gt.outputs[0], mx.inputs['Factor']); nt.links.new(src, mx.inputs['A'])
    nt.links.new(mx.outputs['Result'], p.inputs["Base Color"])
    return m

def woodmat(name, c1, c2, scale=6.0, rough=0.45):
    m = mat(name, c1, rough=rough, coat=0.15)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 8, 1)
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = scale; wv.inputs["Distortion"].default_value = 6.0
    wv.inputs["Detail"].default_value = 3.0
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
    return m

def noisy(name, c1, c2, scale=40.0, rough=0.8, bump=0.3):
    m = mat(name, c1, rough=rough)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 8.0
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.01
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m

def emis(name, c, s):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*c, 1); e.inputs["Strength"].default_value = s
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m

M_CELLWALL = twotone("M_CellWall", (0.02, 0.26, 0.30), (0.30, 0.62, 0.58))          # deep teal / mint
M_CORWALL = twotone("M_CorWall", (0.10, 0.05, 0.36), (0.42, 0.36, 0.70))            # royal purple / lilac
M_SOLWALL = twotone("M_SolWall", (0.30, 0.10, 0.03), (0.62, 0.36, 0.16), split=1.0)  # rust / ochre
M_FLOOR = noisy("M_Floor", (0.40, 0.06, 0.03), (0.52, 0.10, 0.05), scale=30, rough=0.35, bump=0.08)   # red polished concrete
M_CEIL = noisy("M_Ceil", (0.55, 0.55, 0.62), (0.62, 0.62, 0.70), scale=12)
M_BARS = mat("M_Bars", (0.01, 0.06, 0.42), rough=0.30, metal=0.5, coat=0.4)          # cobalt-blue painted steel
M_STEEL = mat("M_Steel", (0.78, 0.80, 0.84), rough=0.22, metal=1.0)
M_DOORSTEEL = mat("M_DoorSteel", (0.55, 0.06, 0.03), rough=0.35, metal=0.4, coat=0.3)  # red steel door
M_IRON = mat("M_Iron", (0.05, 0.05, 0.06), rough=0.35, metal=1.0)
M_WOOD = woodmat("M_Wood", (0.42, 0.18, 0.06), (0.30, 0.12, 0.04))
M_BLANKET = fabric("M_Blanket", (0.04, 0.22, 0.60), scale=300, bump=0.4)           # blue prison blanket
M_MATTRESS = fabric("M_Mattress", (0.80, 0.70, 0.40), scale=500, bump=0.3)
M_PILLOW = fabric("M_Pillow", (0.92, 0.88, 0.76), scale=300)
M_CHALK = mat("M_Chalk", (0.95, 0.93, 0.85), rough=0.95)
M_KEYGLOW = mat("M_GuardKey", (0.90, 0.62, 0.15), rough=0.25, metal=1.0, emit=((1.0, 0.55, 0.10), 0.0))
M_SCRAP = mat("M_Scrap", (0.72, 0.74, 0.78), rough=0.35, metal=1.0)
M_GLOW = emis("M_KeyOutline", (0.25, 0.95, 1.0), 0.0)
M_LAMP = emis("M_Lamp", (1.0, 0.85, 0.62), 12.0)
M_DAY = emis("M_DoorDay", (1.0, 0.92, 0.78), 6.0)

# ================================================================== helpers
def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        bpy.context.view_layer.objects.active = o
        for md in list(o.modifiers):
            try: bpy.ops.object.modifier_apply(modifier=md.name)
            except Exception: pass
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name; return o

def set_origin(o, world_p):
    w = Vector(world_p); local = o.matrix_world.inverted() @ w
    o.data.transform(Matrix.Translation(-local)); o.location = w

def slab(name, x0, x1, y0, y1, z0, z1, m, holes=(), c=C_PRISON):
    """axis-aligned wall with rectangular holes (a0, a1, z0, z1) along its long axis -> one object"""
    along_x = (x1 - x0) >= (y1 - y0)
    a0, a1 = (x0, x1) if along_x else (y0, y1)
    pieces = []; cur = a0
    def add(p0, p1, zz0, zz1):
        if p1 - p0 < 1e-3 or zz1 - zz0 < 1e-3: return
        if along_x: o = box(name, (p1 - p0, y1 - y0, zz1 - zz0), ((p0 + p1) / 2, (y0 + y1) / 2, (zz0 + zz1) / 2), m, bevel=0)
        else: o = box(name, (x1 - x0, p1 - p0, zz1 - zz0), ((x0 + x1) / 2, (p0 + p1) / 2, (zz0 + zz1) / 2), m, bevel=0)
        pieces.append(o)
    for (h0, h1, hz0, hz1) in sorted(holes):
        add(cur, h0, z0, z1); add(h0, h1, z0, hz0); add(h0, h1, hz1, z1); cur = h1
    add(cur, a1, z0, z1)
    o = join(pieces, name); to_col(o, c); return o

def vbb(o, world=False):
    M = o.matrix_world if world else Matrix.Identity(4)
    vs = [M @ v.co for v in o.data.vertices]
    return Vector([min(p[i] for p in vs) for i in range(3)]), Vector([max(p[i] for p in vs) for i in range(3)])

def P_(o, c=C_PRISON): return to_col(o, c)

def bar_grid(name, x0, x1, y, z0, z1, spacing, m, rails=(0.10,), r=0.0135, skip=None):
    parts = []
    n = int(round((x1 - x0) / spacing))
    for i in range(n + 1):
        x = x0 + i * (x1 - x0) / n
        if skip and skip[0] - 1e-4 <= x <= skip[1] + 1e-4: continue
        parts.append(cyl(name + "_b", r, z1 - z0, (x, y, (z0 + z1) / 2), m, verts=16))
    for z in rails:
        parts.append(box(name + "_r", (x1 - x0, 0.02, 0.05), ((x0 + x1) / 2, y, z), m, bevel=0.004))
    o = join(parts, name); to_col(o, C_PRISON); return o

# ================================================================== PRISON: corridor + cell A + neighbours + solitary
H_ = 2.9
P_(box("COR_Floor", (20.5, 6.0, 0.1), (0.05, 0.5, -0.05), M_FLOOR, bevel=0))
P_(box("COR_Ceiling", (19.0, 6.0, 0.1), (0.8, 0.5, H_ + 0.05), M_CEIL, bevel=0))
slab("COR_WallS", -8.6, 10.0, -2.65, -2.4, 0, H_, M_CORWALL)
slab("COR_WallW", -8.65, -8.4, -2.4, 0.0, 0, H_, M_CORWALL, holes=[(-1.75, -0.65, 0.0, 2.15)])   # bright exit doorway
slab("COR_WallE", 9.8, 10.05, -2.4, 3.25, 0, H_, M_CORWALL)
DAY = P_(box("COR_DoorDay", (0.05, 3.0, 3.2), (-9.9, -1.2, 1.4), M_DAY, bevel=0))
DAY.visible_shadow = False
for x in (-6.0, -3.0, 0.0, 3.0, 6.0, 9.0):          # ceiling lamps (caged panels)
    l_ = P_(box("COR_LampPanel", (0.9, 0.25, 0.04), (x, -1.2, H_ - 0.03), M_LAMP, bevel=0.005)); l_.visible_shadow = False
    P_(box("COR_LampCage", (0.96, 0.31, 0.06), (x, -1.2, H_ - 0.08), M_IRON, bevel=0.003))
# cell side walls (between cells) and the back facade wall
for x in (-6.5, -4.0, -1.5, 1.5, 4.0, 6.2):
    slab("CELL_Side", x - 0.12, x + 0.12, 0.0, 3.0, 0, H_, M_CELLWALL if abs(x) <= 1.5 else (M_SOLWALL if x in (4.0, 6.2) else M_CELLWALL))
slab("CELL_BackA", -8.4, 4.0, 3.0, 3.25, 0, H_, M_CELLWALL, holes=[(-0.40, 0.40, 1.95, 2.45)])
slab("CELL_BackS", 4.0, 6.2, 3.0, 3.25, 0, H_, M_SOLWALL, holes=[(4.72, 5.48, 1.10, 1.78)])
slab("CELL_BackE", 6.2, 9.8, 3.0, 3.25, 0, H_, M_CELLWALL)
# barred fronts: cell A (with the door gap), the neighbours
FRONT_A = bar_grid("CELLA_Front", -1.38, 1.38, 0.0, 0.0, H_, 0.153, M_BARS, rails=(0.10, 2.20, 2.80), skip=(0.24, 1.16))
for x0, x1 in ((-6.38, -4.12), (-3.88, -1.62), (1.62, 3.88), (6.32, 9.7)):
    bar_grid("CELL_FrontN", x0, x1, 0.0, 0.0, H_, 0.153, M_BARS, rails=(0.10, 2.20, 2.80))
for x in (-1.44, 1.44):
    P_(box("CELLA_Post", (0.06, 0.06, H_), (x, 0.0, H_ / 2), M_BARS, bevel=0.005))
P_(box("CELLA_DoorHeader", (1.0, 0.07, 0.08), (0.70, 0.0, 2.24), M_BARS, bevel=0.004))
# the cell door: bars + frame, origin on the hinge (x=1.15, y=0). Lock box near the free edge, keyhole on BOTH faces.
dparts = []
for i in range(6):
    x = 0.30 + i * (1.10 - 0.30) / 5
    dparts.append(cyl("DoorBar", 0.0135, 2.08, (x, 0.0, 1.10), M_BARS, verts=16))
for z in (0.10, 1.25, 2.12):
    dparts.append(box("DoorRail", (0.88, 0.035, 0.05), (0.70, 0.0, z), M_BARS, bevel=0.004))
for x in (0.27, 1.13):
    dparts.append(box("DoorStile", (0.04, 0.04, 2.10), (x, 0.0, 1.10), M_BARS, bevel=0.004))
dparts.append(box("LockBox", (0.13, 0.09, 0.17), (0.36, 0.0, 1.05), M_STEEL, bevel=0.008))
DOOR = join(dparts, "CellDoor"); to_col(DOOR, C_PRISON); set_origin(DOOR, (1.15, 0.0, 0.0))
KH = []
for yy, nm in ((0.0451, "KeyholeIn"), (-0.0451, "KeyholeOut")):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.006, depth=0.002, location=(0.36, yy, 1.065), rotation=(R_(90), 0, 0), vertices=16)
    k1 = bpy.context.active_object
    k2 = box(nm + "s", (0.004, 0.002, 0.016), (0.36, yy, 1.054), M_IRON, bevel=0)
    k1.data.materials.append(mat("M_KeyholeDark", (0.0, 0.0, 0.0), rough=1.0))
    k2.data.materials.clear(); k2.data.materials.append(bpy.data.materials["M_KeyholeDark"])
    k = join([k1, k2], nm); to_col(k, C_PRISON); k.parent = DOOR; k.matrix_parent_inverse = DOOR.matrix_world.inverted(); KH.append(k)
# cell A furniture: bunk on the left wall, desk + stool on the right wall, shelf, cup, ceiling bulb
bparts = [box("BunkFrame", (0.80, 1.95, 0.06), (-0.98, 1.95, 0.40), M_IRON, bevel=0.01)]
for dy in (1.02, 2.88):
    for dx in (-0.36, 0.36):
        bparts.append(cyl("BunkLeg", 0.02, 0.40, (-0.98 + dx, dy, 0.20), M_IRON))
BUNK_A = join(bparts, "CELLA_Bunk"); to_col(BUNK_A, C_PRISON)
P_(box("CELLA_Mattress", (0.76, 1.90, 0.10), (-0.98, 1.95, 0.48), M_MATTRESS, bevel=0.03))
P_(box("CELLA_Blanket", (0.78, 1.10, 0.03), (-0.98, 1.55, 0.545), M_BLANKET, bevel=0.012))
P_(box("CELLA_Pillow", (0.55, 0.32, 0.10), (-0.98, 2.70, 0.58), M_PILLOW, bevel=0.04))
DESK_TOP = 0.76
dparts = [box("DeskTop", (0.50, 0.85, 0.04), (1.13, 2.05, DESK_TOP - 0.02), M_WOOD, bevel=0.006)]
for dy in (-0.36, 0.36):
    dparts.append(box("DeskBracket", (0.40, 0.03, 0.04), (1.18, 2.05 + dy, DESK_TOP - 0.10), M_IRON, bevel=0.003))
DESK = join(dparts, "CELLA_Desk"); to_col(DESK, C_PRISON)
STOOL_TOP = 0.46
sp = [cyl("StoolTop", 0.17, 0.04, (0.52, 2.05, STOOL_TOP - 0.02), M_WOOD, bevel=0.006)]
for k_ in range(3):
    t = k_ * 2 * math.pi / 3
    sp.append(cyl("StoolLeg", 0.018, STOOL_TOP - 0.04, (0.52 + 0.11 * math.cos(t), 2.05 + 0.11 * math.sin(t), (STOOL_TOP - 0.04) / 2), M_WOOD))
STOOL = join(sp, "CELLA_Stool"); to_col(STOOL, C_PRISON)
P_(box("CELLA_Shelf", (0.25, 0.60, 0.03), (1.255, 1.10, 1.45), M_WOOD, bevel=0.004))
P_(cyl("CELLA_Cup", 0.035, 0.09, (1.25, 0.95, 1.51), mat("M_Cup", (0.95, 0.75, 0.05), rough=0.3, coat=0.4), bevel=0.004))
P_(cyl("CELLA_Book", 0.07, 0.03, (1.25, 1.25, 1.48), mat("M_Book", (0.70, 0.05, 0.08), rough=0.6), verts=4))
bulb = P_(cyl("CELLA_Bulb", 0.05, 0.12, (0.0, 1.6, H_ - 0.08), M_LAMP, verts=24)); bulb.visible_shadow = False
P_(cyl("CELLA_BulbCage", 0.07, 0.15, (0.0, 1.6, H_ - 0.08), M_IRON, verts=8))
# cell A window bars (high) + searchlight glare card behind
for i in range(4):
    P_(cyl("CELLA_WinBar", 0.012, 0.50, (-0.30 + i * 0.20, 3.12, 2.20), M_BARS))
GLARE_A = P_(box("CELLA_WinGlare", (0.80, 0.02, 0.50), (0.0, 3.40, 2.20), emis("M_Glare", (0.85, 0.92, 1.0), 0.6), bevel=0))
GLARE_A.visible_shadow = False
# the solitary cell: steel door with a slot (light from the corridor), barred window, bunk, tally marks
slab("SOL_Front", 4.12, 6.08, -0.10, 0.10, 0, H_, M_SOLWALL, holes=[(4.60, 5.50, 0.0, 2.10)])
sdp = [box("SolDoor", (0.90, 0.07, 2.10), (5.05, 0.0, 1.05), M_DOORSTEEL, bevel=0.01)]
SOLDOOR = join(sdp, "SOL_Door"); to_col(SOLDOOR, C_PRISON)
# slot: a hole is faked by an emissive inset (corridor light through it) on both faces
for yy in (0.037, -0.037):
    s_ = P_(box("SOL_Slot", (0.36, 0.004, 0.08), (5.05, yy, 1.50), emis("M_Slot", (1.0, 0.88, 0.70), 8.0), bevel=0)); s_.visible_shadow = False
P_(box("SOL_SlotFrame", (0.42, 0.08, 0.13), (5.05, 0.0, 1.50), M_IRON, bevel=0.004)).hide_render = True
SOL_BARS = []
for x in (4.97, 5.23):
    b_ = P_(cyl("SOL_WinBar", 0.014, 0.70, (x, 3.125, 1.44), M_BARS, verts=16)); SOL_BARS.append(b_)
P_(box("SOL_Sill", (0.80, 0.30, 0.04), (5.10, 3.12, 1.10), M_SOLWALL, bevel=0.01))
sbp = [box("SolBunk", (0.70, 1.90, 0.06), (5.80, 1.55, 0.40), M_IRON, bevel=0.01)]
for dy in (0.65, 2.45):
    sbp.append(box("SolBunkLeg", (0.68, 0.04, 0.40), (5.80, dy, 0.20), M_IRON, bevel=0.004))
SOL_BUNK = join(sbp, "SOL_Bunk"); to_col(SOL_BUNK, C_PRISON)
SOL_MAT_TOP = 0.53
P_(box("SOL_Mattress", (0.66, 1.86, 0.10), (5.80, 1.55, 0.48), fabric("M_SolMat", (0.10, 0.36, 0.22), scale=400, bump=0.3), bevel=0.03))
P_(box("SOL_Pillow", (0.50, 0.30, 0.10), (5.80, 2.30, 0.58), M_PILLOW, bevel=0.04))
# tally marks: groups of five chalk strokes over the west wall's inner face (x = 4.12)
tm = bmesh.new()
def stroke(p0, p1, w=0.006):
    p0 = Vector(p0); p1 = Vector(p1); d = (p1 - p0); n = Vector((0, -d.z, d.y)).normalized() * w
    vs = [tm.verts.new(p0 - n), tm.verts.new(p1 - n), tm.verts.new(p1 + n), tm.verts.new(p0 + n)]
    tm.faces.new(vs)
rnd = random.Random(7)
XW = 4.1225
for row in range(17):
    z = 0.55 + row * 0.12
    y = 0.25
    while y < 2.75:
        if row > 11 and y > 1.9: break
        h = 0.075 + rnd.uniform(-0.008, 0.008)
        for k_ in range(4):
            yy = y + k_ * 0.016 + rnd.uniform(-0.002, 0.002)
            stroke((XW, yy, z), (XW, yy + rnd.uniform(-0.004, 0.004), z + h))
        stroke((XW, y - 0.008, z + 0.01), (XW, y + 0.058, z + h - 0.012))
        y += 0.105 + rnd.uniform(-0.01, 0.01)
me = bpy.data.meshes.new("SOL_Tally"); tm.to_mesh(me); tm.free()
TALLY = bpy.data.objects.new("SOL_Tally", me); C_PRISON.objects.link(TALLY); me.materials.append(M_CHALK)
P_(box("SOL_Floor", (2.0, 2.9, 0.004), (5.10, 1.5, 0.002), noisy("M_SolFloor", (0.20, 0.12, 0.06), (0.28, 0.17, 0.08), scale=20, rough=0.6), bevel=0))

# ================================================================== YARD (outside the back wall), the fence, the protest
C = C_YARD
to_col(box("YARD_Ground", (60.0, 40.0, 0.1), (2.0, 22.0, -0.05), noisy("M_Gravel", (0.12, 0.10, 0.09), (0.30, 0.22, 0.16), scale=60, rough=0.9, bump=0.5), bevel=0), C)
to_col(box("YARD_Facade", (19.0, 0.05, 4.0), (0.8, 3.27, 2.0), brickmat("M_Facade", (0.45, 0.12, 0.05), (0.38, 0.09, 0.04), (0.25, 0.20, 0.16), scale=4.0), bevel=0), C)
# the facade has the two windows: cut them as holes
fac = bpy.data.objects["YARD_Facade"]; bpy.data.objects.remove(fac, do_unlink=True)
slab("YARD_Facade", -8.6, 10.0, 3.25, 3.30, 0, 4.0, brickmat("M_Facade", (0.45, 0.12, 0.05), (0.38, 0.09, 0.04), (0.25, 0.20, 0.16), scale=4.0),
     holes=[(-0.40, 0.40, 1.95, 2.45), (4.72, 5.48, 1.10, 1.78)], c=C)
to_col(box("YARD_Roof", (19.0, 6.2, 0.2), (0.8, 0.45, 4.1), M_IRON, bevel=0), C)
# chain-link fence (CC-BY model) along y=10, posts every few metres; razor wire coil on top
def imp_raw(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type == 'MESH':
            mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    meshes = [o for o in new if o.type == 'MESH']
    for o in [o for o in new if o.type != 'MESH']: bpy.data.objects.remove(o, do_unlink=True)
    return meshes
fence_parts = imp_raw(os.path.join(GLB, "fence.glb"))
FENCE = join(fence_parts, "YARD_FenceSrc")
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
mn, mx_ = vbb(FENCE, True)
dims = mx_ - mn
long_axis = 0 if dims.x > dims.y else 1
s_ = 3.0 / dims.z
FENCE.data.transform(Matrix.Translation(-Vector(((mn.x + mx_.x) / 2, (mn.y + mx_.y) / 2, mn.z))))
FENCE.data.transform(Matrix.Scale(s_, 4))
if long_axis == 1: FENCE.data.transform(Matrix.Rotation(R_(90), 4, 'Z'))
FENCE.location = (0, 0, 0)
flen = (dims.y if long_axis == 1 else dims.x) * s_
print("FENCE length", flen)
FMAT = mat("M_FenceMetal", (0.55, 0.60, 0.62), rough=0.35, metal=1.0)
for m_ in FENCE.data.materials:
    if m_ and m_.use_nodes:
        p_ = m_.node_tree.nodes.get("Principled BSDF")
        if p_: p_.inputs["Metallic"].default_value = 0.9
fences = []
x = -14.0
while x < 22.0:
    f_ = FENCE.copy(); f_.data = FENCE.data; f_.location = (x + flen / 2, 10.0, 0.0); C.objects.link(f_); fences.append(f_)
    x += flen
bpy.data.objects.remove(FENCE, do_unlink=True)
FENCE_TOP = 3.0
# razor wire: a helix coil with barbs, along the fence top
rw = bmesh.new()
R_COIL, PITCH = 0.24, 0.16
xs = -14.0; xe = 22.0
nseg = int((xe - xs) / PITCH * 24)
pts = []
for i in range(nseg + 1):
    t = i / 24.0
    ang = 2 * math.pi * t
    pts.append(Vector((xs + t * PITCH, 10.0 + R_COIL * math.cos(ang), FENCE_TOP + 0.26 + R_COIL * math.sin(ang))))
cd = bpy.data.curves.new("RazorWire", 'CURVE'); cd.dimensions = '3D'; cd.bevel_depth = 0.0035; cd.bevel_resolution = 1
spl = cd.splines.new('POLY'); spl.points.add(len(pts) - 1)
for i, p in enumerate(pts): spl.points[i].co = (*p, 1)
RW = bpy.data.objects.new("YARD_RazorWire", cd); C.objects.link(RW); cd.materials.append(M_STEEL)
for i in range(0, len(pts), 3):
    p = pts[i]; t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
    side = t.cross(Vector((0, 0, 1))).normalized() if abs(t.z) < 0.9 else Vector((1, 0, 0))
    for sg in (1, -1):
        q = p + side * 0.018 * sg
        a1 = rw.verts.new(p + t * 0.006); a2 = rw.verts.new(q); a3 = rw.verts.new(p - t * 0.006)
        rw.faces.new((a1, a2, a3))
me = bpy.data.meshes.new("RazorBarbs"); rw.to_mesh(me); rw.free()
RB = bpy.data.objects.new("YARD_RazorBarbs", me); C.objects.link(RB); me.materials.append(M_STEEL)
sol_ = RB.modifiers.new("s", 'SOLIDIFY'); sol_.thickness = 0.001
for x in (-14.0, -10.0, -6.0, -2.0, 2.0, 6.0, 10.0, 14.0, 18.0, 22.0):     # coil brackets on the posts
    to_col(box("YARD_Bracket", (0.04, 0.04, 0.32), (x, 10.0, FENCE_TOP + 0.10), M_IRON, bevel=0.004), C)
# the blanket thrown over the wire where he climbed (x = -4): a draped cloth over the coil, both sides hanging
bm = bmesh.new()
NU, NV = 28, 40
BX0, BX1 = -4.45, -3.55
for j in range(NV + 1):
    for i in range(NU + 1):
        u = i / NU; v = j / NV
        x = BX0 + (BX1 - BX0) * u
        s = (v - 0.5) * 2.0                       # -1 .. 1 across the coil (y side to side)
        ang = s * math.radians(150)
        if abs(s) < 0.62:
            y = 10.0 + (R_COIL + 0.03) * math.sin(ang); z = FENCE_TOP + 0.26 + (R_COIL + 0.03) * math.cos(ang)
        else:
            a0 = math.copysign(math.radians(150) * 0.62, s)
            y0 = 10.0 + (R_COIL + 0.03) * math.sin(a0); z0 = FENCE_TOP + 0.26 + (R_COIL + 0.03) * math.cos(a0)
            hang = (abs(s) - 0.62) / 0.38
            y = y0 + math.copysign(0.05 * hang, s) - math.copysign(0.10 * hang * hang, s) * 0.3
            z = z0 - 0.55 * hang
        wob = 0.025 * math.sin(u * 9.0 + v * 3.0) + 0.015 * math.sin(u * 23.0 - v * 7.0)
        bm.verts.new((x + 0.02 * math.sin(v * 11), y + (wob if abs(s) >= 0.62 else 0.0), z + (wob if abs(s) < 0.62 else 0.0)))
bm.verts.ensure_lookup_table()
for j in range(NV):
    for i in range(NU):
        k = j * (NU + 1) + i
        bm.faces.new((bm.verts[k], bm.verts[k + 1], bm.verts[k + NU + 2], bm.verts[k + NU + 1]))
me = bpy.data.meshes.new("YARD_Blanket"); bm.to_mesh(me); bm.free()
BLK = bpy.data.objects.new("YARD_Blanket", me); C.objects.link(BLK); me.materials.append(fabric("M_YardBlanket", (0.70, 0.05, 0.04), scale=250, bump=0.5))
for p_ in me.polygons: p_.use_smooth = True
so = BLK.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.008; sd = BLK.modifiers.new("sub", 'SUBSURF'); sd.levels = 1; sd.render_levels = 1
# searchlight tower
TW = (-8.0, 6.5)
for dx in (-0.6, 0.6):
    for dy in (-0.6, 0.6):
        to_col(cyl("YARD_TowerLeg", 0.06, 6.0, (TW[0] + dx, TW[1] + dy, 3.0), M_IRON), C)
to_col(box("YARD_TowerDeck", (1.8, 1.8, 0.12), (TW[0], TW[1], 6.0), M_IRON, bevel=0.01), C)
to_col(box("YARD_TowerRail", (1.8, 0.05, 0.9), (TW[0], TW[1] - 0.9, 6.5), M_IRON, bevel=0.005), C)
SLH = cyl("YARD_SearchHead", 0.32, 0.55, (0, 0, 0), mat("M_SearchHead", (0.75, 0.05, 0.03), rough=0.3, metal=0.5, coat=0.4), rot=(R_(90), 0, 0))
lens = cyl("YARD_SearchLens", 0.29, 0.02, (0, -0.28, 0), emis("M_SearchLens", (1.0, 0.97, 0.90), 40.0), rot=(R_(90), 0, 0))
SEARCH = bpy.data.objects.new("YARD_SearchPivot", None); C.objects.link(SEARCH); SEARCH.location = (TW[0], TW[1], 6.75)
for o in (SLH, lens):
    to_col(o, C); o.parent = SEARCH
lens.visible_shadow = False
sl = bpy.data.lights.new("SearchSpot", 'SPOT'); sl.energy = 60000; sl.spot_size = R_(14); sl.spot_blend = 0.4; sl.color = (0.90, 0.95, 1.0)
sl.shadow_soft_size = 0.2
SPOT = bpy.data.objects.new("YARD_SearchSpot", sl); C.objects.link(SPOT); SPOT.parent = SEARCH; SPOT.location = (0, -0.35, 0)
SPOT.rotation_euler = (R_(90), 0, 0)      # spot points along -Z local -> rotate so it shines along -Y of the pivot
# wall lamps on the facade (sodium)
for x in (-6.0, -1.5, 2.5, 7.0):
    to_col(box("YARD_WallLampBox", (0.30, 0.18, 0.12), (x, 3.40, 3.40), M_IRON, bevel=0.01), C)
    lw_ = to_col(box("YARD_WallLampGlow", (0.26, 0.14, 0.02), (x, 3.40, 3.33), emis("M_Sodium", (1.0, 0.55, 0.15), 20.0), bevel=0), C)
    lw_.visible_shadow = False
# the protest outside the fence (x 4..6.5, y 10.15..10.9): candles on the ground, blank placards tied to the fence
cand_src = imp_raw(os.path.join(GLB, "candles.glb"))
for o in cand_src:
    o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
CAND = join(cand_src, "YARD_CandleSrc")
mn, mx_ = vbb(CAND)
CAND.data.transform(Matrix.Translation(-Vector(((mn.x + mx_.x) / 2, (mn.y + mx_.y) / 2, mn.z))))
for m_ in CAND.data.materials:
    if m_ and "Fire" in m_.name:
        p_ = m_.node_tree.nodes.get("Principled BSDF")
        if p_:
            p_.inputs["Emission Color"].default_value = (1.0, 0.45, 0.08, 1); p_.inputs["Emission Strength"].default_value = 25.0
CAND_OBJS = []
rnd = random.Random(11)
for k_ in range(9):
    c_ = CAND.copy(); c_.data = CAND.data; C.objects.link(c_)
    c_.location = (3.9 + k_ * 0.36 + rnd.uniform(-0.06, 0.06), 11.95 + rnd.uniform(-0.05, 0.20), 0.0)
    c_.rotation_euler = (0, 0, rnd.uniform(0, 6.28)); s__ = rnd.uniform(0.9, 1.2); c_.scale = (s__, s__, s__)
    CAND_OBJS.append(c_)
bpy.data.objects.remove(CAND, do_unlink=True)
for k_, (x, col_, z) in enumerate(((4.0, (0.98, 0.80, 0.02), 1.05), (4.85, (0.02, 0.45, 0.90), 1.30), (5.70, (0.95, 0.95, 0.92), 1.10), (6.45, (0.95, 0.20, 0.45), 1.25))):
    pl = box("YARD_Placard", (0.62, 0.012, 0.46), (x, 10.06, z), mat("M_Placard%d" % k_, col_, rough=0.6), bevel=0.004)
    pl.rotation_euler = (0, R_(rnd.uniform(-5, 5)), 0); to_col(pl, C)
    for dx in (-0.25, 0.25):
        for dz in (0.17, -0.17):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.012, minor_radius=0.0018, location=(x + dx, 10.03, z + dz), rotation=(0, R_(90), 0))
            t_ = bpy.context.active_object; t_.name = "YARD_Tie"; t_.data.materials.append(M_IRON); to_col(t_, C)
# flowers beside the candles (small bunches): petal clusters
for k_ in range(5):
    x = 4.05 + k_ * 0.55
    for j in range(6):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.025, subdivisions=1, location=(x + rnd.uniform(-0.06, 0.06), 10.22 + rnd.uniform(-0.03, 0.05), 0.03 + rnd.uniform(0, 0.03)))
        fl = bpy.context.active_object; fl.name = "YARD_Flower"; fl.data.materials.append(mat("M_Flower%d" % (k_ % 3), ((0.9, 0.1, 0.2), (1.0, 0.75, 0.05), (0.9, 0.9, 0.95))[k_ % 3], rough=0.5)); to_col(fl, C)
# field beyond the fence + a far tree line silhouette
for k_ in range(40):
    x = -15 + k_ * 1.0 + rnd.uniform(-0.3, 0.3)
    h = rnd.uniform(3.0, 6.0)
    bpy.ops.mesh.primitive_cone_add(radius1=rnd.uniform(0.8, 1.4), depth=h, location=(x, 24 + rnd.uniform(0, 3), h / 2), vertices=10)
    t_ = bpy.context.active_object; t_.name = "YARD_Tree"; t_.data.materials.append(mat("M_Pine", (0.01, 0.07, 0.04), rough=0.9)); to_col(t_, C)
MOONS = to_col(cyl("YARD_Moon", 1.6, 0.1, (8.0, 45.0, 16.0), emis("M_MoonDisc", (1.0, 0.95, 0.82), 6.0), rot=(R_(90), 0, 0), verts=48), C)
MOONS.visible_shadow = False

# the street outside the fence: pavement, kerb, asphalt road, a streetlamp; the protest signs on poles (blank boards)
to_col(box("STREET_Pavement", (40.0, 3.4, 0.12), (2.0, 12.0, 0.06), noisy("M_Pavement", (0.30, 0.28, 0.32), (0.40, 0.38, 0.42), scale=6, rough=0.8, bump=0.3), bevel=0), C_YARD)
to_col(box("STREET_Kerb", (40.0, 0.18, 0.16), (2.0, 13.75, 0.08), mat("M_Kerb", (0.55, 0.55, 0.58), rough=0.7), bevel=0.01), C_YARD)
to_col(box("STREET_Road", (40.0, 8.0, 0.1), (2.0, 17.8, 0.0), noisy("M_Road", (0.03, 0.03, 0.05), (0.07, 0.07, 0.10), scale=40, rough=0.6, bump=0.2), bevel=0), C_YARD)
for k_ in range(14):
    to_col(box("STREET_Line", (1.2, 0.12, 0.004), (-12.0 + k_ * 3.0, 17.8, 0.052), emis("M_RoadLine", (0.9, 0.8, 0.3), 0.4), bevel=0), C_YARD)
to_col(cyl("STREET_LampPole", 0.06, 4.6, (2.6, 13.3, 2.3), M_IRON), C_YARD)
to_col(box("STREET_LampArm", (0.9, 0.08, 0.08), (3.0, 13.3, 4.55), M_IRON, bevel=0.01), C_YARD)
lamp_g = to_col(box("STREET_LampGlow", (0.45, 0.22, 0.05), (3.35, 13.3, 4.5), emis("M_StreetLamp", (1.0, 0.82, 0.55), 25.0), bevel=0.01), C_YARD)
lamp_g.visible_shadow = False
SIGN_COLS = [(0.98, 0.80, 0.02), (0.02, 0.55, 0.95), (0.95, 0.95, 0.92), (0.95, 0.20, 0.50)]
for k_, colr in enumerate(SIGN_COLS):
    pole = cyl("PROT_Pole%d" % (k_ + 1), 0.024, 1.9, (0, 0, 0.95), mat("M_SignPole", (0.08, 0.04, 0.02), rough=0.5), verts=20)
    pole.data.transform(Matrix.Translation((0, 0, 0.95))); pole.location = (0, 0, 0)     # pivot at the pole's foot (0..1.9 m)
    bd = box("PROT_Sign%d" % (k_ + 1), (0.62, 0.015, 0.44), (0, -0.028, 1.66), mat("M_Sign%d" % k_, colr, rough=0.55), bevel=0.006)
    bd.parent = pole; to_col(bd, C_YARD); to_col(pole, C_YARD)
    pole.location = (-30 + k_, -30, 0)

# ================================================================== WORKSHOP island (x = 40): the boy's memory
C = C_WS
M_WSWALL = noisy("M_WSWall", (0.85, 0.52, 0.04), (0.95, 0.62, 0.08), scale=8, rough=0.8, bump=0.1)      # warm mustard
to_col(box("WS_Floor", (5.0, 5.0, 0.1), (WX, 0.5, -0.05), woodmat("M_WSFloor", (0.35, 0.14, 0.05), (0.25, 0.10, 0.03), scale=2.5), bevel=0), C)
slab("WS_WallN", WX - 2.5, WX + 2.5, 1.20, 1.35, 0, 2.8, M_WSWALL, holes=[(WX - 0.55, WX + 0.55, 1.05, 2.05)], c=C)
slab("WS_WallE", WX + 2.5, WX + 2.65, -2.0, 1.35, 0, 2.8, M_WSWALL, c=C)
slab("WS_WallW", WX - 2.65, WX - 2.5, -2.0, 1.35, 0, 2.8, M_WSWALL, c=C)
to_col(box("WS_Ceiling", (5.3, 3.5, 0.1), (WX, -0.4, 2.85), M_CEIL, bevel=0), C)
# window frame (white) + night street + police light bar beyond (lights keyed in stage B)
for nm, sz, lc in (("WS_WinL", (0.06, 0.18, 1.0), (WX - 0.52, 1.27, 1.55)), ("WS_WinR", (0.06, 0.18, 1.0), (WX + 0.52, 1.27, 1.55)),
                   ("WS_WinT", (1.10, 0.18, 0.06), (WX, 1.27, 2.02)), ("WS_WinB", (1.16, 0.26, 0.05), (WX, 1.22, 1.05)),
                   ("WS_WinMid", (0.03, 0.06, 1.0), (WX, 1.29, 1.55)), ("WS_WinMidH", (1.0, 0.06, 0.03), (WX, 1.29, 1.55))):
    to_col(box(nm, sz, lc, mat("M_WinWhite", (0.92, 0.92, 0.90), rough=0.35, coat=0.3), bevel=0.004), C)
to_col(box("WS_Street", (14.0, 0.1, 6.0), (WX, 9.0, 2.0), noisy("M_Street", (0.01, 0.02, 0.10), (0.03, 0.05, 0.18), scale=3), bevel=0), C)
to_col(box("WS_StreetGround", (14.0, 8.0, 0.1), (WX, 5.0, -0.2), noisy("M_Asphalt", (0.02, 0.02, 0.04), (0.05, 0.05, 0.08), scale=30), bevel=0), C)
POL_R = to_col(box("WS_PoliceRed", (0.42, 0.18, 0.14), (WX - 0.40, 3.4, 1.30), emis("M_PolRed", (1.0, 0.02, 0.02), 0.0), bevel=0.02), C)
POL_B = to_col(box("WS_PoliceBlue", (0.42, 0.18, 0.14), (WX + 0.05, 3.4, 1.30), emis("M_PolBlue", (0.02, 0.15, 1.0), 0.0), bevel=0.02), C)
POL_R.visible_shadow = POL_B.visible_shadow = False
to_col(box("WS_CarRoof", (1.5, 2.4, 0.08), (WX - 0.17, 4.3, 1.22), mat("M_CarBody", (0.9, 0.9, 0.95), rough=0.25, coat=0.6), bevel=0.04), C)
to_col(box("WS_CarBody", (1.8, 4.4, 0.75), (WX - 0.17, 4.5, 0.82), mat("M_CarBody2", (0.02, 0.04, 0.20), rough=0.25, coat=0.6), bevel=0.12), C)
# the workbench under the window (modelled): a thick wooden top on square legs, a lower shelf, a pegboard back
BENCH_TOP, BENCH_Y = 0.765, 0.92
M_BENCH = woodmat("M_Bench", (0.48, 0.24, 0.08), (0.34, 0.15, 0.05), scale=3.0)
bp = [box("WB_Top", (1.90, 0.52, 0.05), (WX, BENCH_Y, BENCH_TOP - 0.025), M_BENCH, bevel=0.008)]
for dx in (-0.90, 0.90):
    for dy in (-0.22, 0.22):
        bp.append(box("WB_Leg", (0.07, 0.07, BENCH_TOP - 0.05), (WX + dx, BENCH_Y + dy, (BENCH_TOP - 0.05) / 2), M_BENCH, bevel=0.005))
bp.append(box("WB_Shelf", (1.82, 0.46, 0.03), (WX, BENCH_Y, 0.18), M_BENCH, bevel=0.004))
bp.append(box("WB_Apron", (1.80, 0.025, 0.09), (WX, BENCH_Y - 0.24, BENCH_TOP - 0.095), M_BENCH, bevel=0.004))
WB = join(bp, "WS_Workbench"); to_col(WB, C)
sc["BENCH_TOP"] = BENCH_TOP; sc["BENCH_Y"] = BENCH_Y
from mathutils.bvhtree import BVHTree
# the boy's stool (unused: he stands at the bench; hidden in stage B)
sp = [cyl("WSStoolTop", 0.16, 0.04, (WX + 0.9, BENCH_Y - 0.9, 0.56), M_WOOD, bevel=0.006)]
WS_STOOL = join(sp, "WS_Stool"); to_col(WS_STOOL, C)
# the clockwork: three brass gears meshing on a small wooden board, a clock face leaning on the wall
M_BRASS = mat("M_Brass", (0.95, 0.62, 0.12), rough=0.25, metal=1.0)
def gear(name, r, teeth, th=0.004, hole=0.004):
    bm = bmesh.new(); top = []; bot = []
    N = teeth * 4
    for i in range(N):
        a_ = 2 * math.pi * i / N
        rr = r if (i % 4) in (1, 2) else r * 0.86
        top.append(bm.verts.new((rr * math.cos(a_), rr * math.sin(a_), th))); bot.append(bm.verts.new((rr * math.cos(a_), rr * math.sin(a_), 0)))
    bm.faces.new(top); bm.faces.new(list(reversed(bot)))
    for i in range(N):
        j = (i + 1) % N; bm.faces.new((bot[i], bot[j], top[j], top[i]))
    me_ = bpy.data.meshes.new(name); bm.to_mesh(me_); bm.free()
    o = bpy.data.objects.new(name, me_); C.objects.link(o); me_.materials.append(M_BRASS)
    hub = cyl(name + "_hub", r * 0.22, th * 2.2, (0, 0, th / 2), M_STEEL, verts=16); to_col(hub, C); hub.parent = o
    bv = o.modifiers.new("bev", 'BEVEL'); bv.width = 0.0006; bv.segments = 1
    return o
GBY = BENCH_Y - 0.10
BASE = to_col(box("WS_GearBoard", (0.34, 0.20, 0.02), (WX + 0.10, GBY, BENCH_TOP + 0.01), M_WOOD, bevel=0.003), C)
GZ = BENCH_TOP + 0.02
G1 = gear("WS_Gear1", 0.060, 24); G1.location = (WX + 0.04, GBY, GZ)
KNOB = cyl("WS_GearKnob", 0.0085, 0.052, (0, 0, 0), mat("M_Knob", (0.55, 0.22, 0.06), rough=0.45, coat=0.3), verts=24, bevel=0.003)
cap_ = cyl("WS_GearKnobCap", 0.0095, 0.008, (0, 0, 0.028), mat("M_KnobCap", (0.85, 0.05, 0.03), rough=0.3, coat=0.5), verts=24, bevel=0.002)
KNOB = join([KNOB, cap_], "WS_GearKnob")
to_col(KNOB, C); KNOB.parent = G1; KNOB.location = (0.040, 0.0, 0.004 + 0.026)       # a wooden crank handle, red cap
G2 = gear("WS_Gear2", 0.036, 14); G2.location = (WX + 0.04 + 0.060 * 0.93 + 0.036 * 0.93, GBY, GZ)
G3 = gear("WS_Gear3", 0.024, 10); G3.location = (G2.location.x + 0.036 * 0.93 * 0.75, GBY + 0.036 * 0.93 * 0.66 + 0.024 * 0.6, GZ + 0.0045)
for gname, x, y in (("WS_Pin1", G1.location.x, G1.location.y), ("WS_Pin2", G2.location.x, G2.location.y), ("WS_Pin3", G3.location.x, G3.location.y)):
    to_col(cyl(gname, 0.003, 0.03, (x, y, GZ + 0.012), M_STEEL, verts=12), C)
FACE = to_col(cyl("WS_ClockFace", 0.11, 0.012, (WX + 0.62, BENCH_Y + 0.18, BENCH_TOP + 0.11), mat("M_ClockFace", (0.95, 0.92, 0.80), rough=0.4), rot=(R_(70), 0, 0), verts=48), C)
RIM = to_col(cyl("WS_ClockRim", 0.118, 0.016, (WX + 0.62, BENCH_Y + 0.181, BENCH_TOP + 0.111), M_BRASS, rot=(R_(70), 0, 0), verts=48), C)
for k_ in range(12):
    a_ = 2 * math.pi * k_ / 12
    t_ = box("WS_Tick", (0.004, 0.003, 0.018), (0, 0, 0), M_IRON, bevel=0); to_col(t_, C)
    t_.parent = FACE; t_.location = (0.09 * math.cos(a_), 0.09 * math.sin(a_), 0.007); t_.rotation_euler = (0, 0, a_ + math.pi / 2)
sdp = [cyl("SD_Handle", 0.008, 0.075, (0, 0, 0), mat("M_SDHandle", (0.85, 0.05, 0.03), rough=0.35, coat=0.4), rot=(0, R_(90), 0), verts=16, bevel=0.002),
       cyl("SD_Shaft", 0.0022, 0.075, (0.075, 0, 0), M_STEEL, rot=(0, R_(90), 0), verts=12)]
SCREWDRIVER = join(sdp, "WS_Screwdriver"); to_col(SCREWDRIVER, C_PROP)
# the father's toolbox (modelled): a red steel box with a lid, latches and a carry handle; the logo on its flat front
M_TBOX = mat("M_Toolbox", (0.80, 0.02, 0.02), rough=0.35, metal=0.3, coat=0.6)
TBL, TBW, TBH = 0.44, 0.22, 0.19
tp = [box("TB_Body", (TBL, TBW, TBH), (0, 0, TBH / 2), M_TBOX, bevel=0.008),
      box("TB_Lid", (TBL + 0.012, TBW + 0.012, 0.035), (0, 0, TBH + 0.0175), M_TBOX, bevel=0.008)]
for dx in (-0.16, 0.16):
    tp.append(box("TB_Latch", (0.035, 0.008, 0.03), (dx, -TBW / 2 - 0.004, TBH - 0.005), M_STEEL, bevel=0.002))
    tp.append(box("TB_HandlePost", (0.02, 0.02, 0.045), (dx * 0.55, 0, TBH + 0.035 + 0.0225), M_IRON, bevel=0.003))
tp.append(cyl("TB_Handle", 0.011, 0.20, (0, 0, TBH + 0.035 + 0.05), M_IRON, rot=(0, R_(90), 0), verts=16))
TB = join(tp, "WS_Toolbox"); to_col(TB, C)
TB_ROT = -25.0
TB.location = (WX - 0.36, BENCH_Y - 0.06, BENCH_TOP); TB.rotation_euler = (0, 0, R_(TB_ROT))
bpy.context.view_layer.update()
sc["TB_LID_Z"] = BENCH_TOP + TBH + 0.035
lg = bpy.data.images.load(LOGO_W); lg.name = "DaKrasFilms_logo_white"
lm = bpy.data.materials.new("M_LogoDecal"); lm.use_nodes = True; nt = lm.node_tree
pb_ = nt.nodes["Principled BSDF"]; ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = lg; ti.extension = 'CLIP'
nt.links.new(ti.outputs["Color"], pb_.inputs["Base Color"]); nt.links.new(ti.outputs["Alpha"], pb_.inputs["Alpha"])
pb_.inputs["Roughness"].default_value = 0.4
try: lm.surface_render_method = 'DITHERED'
except Exception: pass
asp = lg.size[0] / max(1, lg.size[1])
LW_ = 0.34; LH_ = LW_ / asp
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0), rotation=(R_(90), 0, 0))
DEC = bpy.context.active_object; DEC.name = "WS_ToolboxLogo"; DEC.scale = (LW_, LH_, 1); bpy.ops.object.transform_apply(scale=True)
DEC.data.materials.append(lm); to_col(DEC, C)
DEC.parent = TB; DEC.location = (0.0, -TBW / 2 - 0.0012, TBH * 0.47); DEC.rotation_euler = (0, 0, 0)
bpy.context.view_layer.update()
sc["LOGO_PT"] = tuple(DEC.matrix_world.translation)
print("LOGO at", tuple(round(v, 3) for v in DEC.matrix_world.translation), "size", LW_, round(LH_, 3))
# the bench lamp (articulated): base, two arms, shade, bulb (the flash source of the memory)
lp = [cyl("LampBase", 0.07, 0.02, (WX + 0.85, BENCH_Y + 0.12, BENCH_TOP + 0.01), M_IRON, bevel=0.004)]
a1 = Vector((WX + 0.85, BENCH_Y + 0.12, BENCH_TOP + 0.02)); a2 = a1 + Vector((-0.05, -0.02, 0.38)); a3 = a2 + Vector((-0.28, -0.10, 0.02))
for p0, p1 in ((a1, a2), (a2, a3)):
    d = p1 - p0; c_ = cyl("LampArm", 0.008, d.length, (p0 + p1) / 2, mat("M_LampArm", (0.02, 0.30, 0.55), rough=0.3, metal=0.5))
    c_.rotation_mode = 'QUATERNION'; c_.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized()); lp.append(c_)
LAMP = join(lp, "WS_LampArms"); to_col(LAMP, C)
bpy.ops.mesh.primitive_cone_add(radius1=0.075, radius2=0.03, depth=0.10, location=a3 + Vector((0, 0, -0.04)), vertices=32)
SHADE = bpy.context.active_object; SHADE.name = "WS_LampShade"; SHADE.data.materials.append(mat("M_LampShade", (0.02, 0.30, 0.55), rough=0.3, metal=0.5))
md = SHADE.modifiers.new("s", 'SOLIDIFY'); md.thickness = 0.002; to_col(SHADE, C)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.025, location=a3 + Vector((0, 0, -0.085)))
BULB_WS = bpy.context.active_object; BULB_WS.name = "WS_LampBulb"; BULB_WS.data.materials.append(emis("M_WSBulb", (1.0, 0.82, 0.55), 30.0)); to_col(BULB_WS, C)
BULB_WS.visible_shadow = False
sc["WS_BULB"] = tuple(BULB_WS.location)
# shelf + a few tools on the wall (pegboard) for a lived-in workshop
PEG = to_col(box("WS_Pegboard", (1.4, 0.02, 0.6), (WX + 1.55, 1.18, 1.55), mat("M_Peg", (0.55, 0.30, 0.10), rough=0.7), bevel=0.004), C)
for k_ in range(6):
    t_ = to_col(box("WS_PegTool", (0.03, 0.015, 0.22 + 0.04 * (k_ % 3)), (WX + 1.0 + k_ * 0.22, 1.16, 1.55), (M_STEEL, mat("M_PegRed", (0.75, 0.05, 0.03), rough=0.4), M_BRASS)[k_ % 3], bevel=0.004), C)

# ================================================================== props: key outline (guard's key == the filed key), scrap, ring, saw, tube
KEY_TOP = [(0.066, 0.0015), (0.064, 0.0055), (0.014, 0.0055)]
KEY_BOT = [(0.014, -0.0045), (0.019, -0.0045), (0.021, -0.0095), (0.025, -0.0095), (0.027, -0.0060), (0.031, -0.0060), (0.033, -0.0105),
           (0.037, -0.0105), (0.039, -0.0050), (0.043, -0.0050), (0.045, -0.0090), (0.049, -0.0090), (0.051, -0.0065), (0.055, -0.0065),
           (0.057, -0.0045), (0.064, -0.0045)]
def key_outline():
    pts = list(KEY_TOP)
    R0 = 0.0145
    for i in range(1, 24):
        ang = math.radians(25 + (360 - 50) * i / 24)
        pts.append((R0 * math.cos(ang), R0 * math.sin(ang)))
    pts += KEY_BOT
    return pts
def scrap_outline(pts):
    cx, cy = 0.024, 0.0
    hx0, hx1, hy0, hy1 = -0.017, 0.069, -0.017, 0.017
    out = []
    for (x, y) in pts:
        dx, dy = x - cx, y - cy
        t = min([v for v in ((hx1 - cx) / dx if dx > 1e-9 else 1e9, (hx0 - cx) / dx if dx < -1e-9 else 1e9,
                             (hy1 - cy) / dy if dy > 1e-9 else 1e9, (hy0 - cy) / dy if dy < -1e-9 else 1e9)])
        jit = 0.0012 * math.sin(7 * x * 100 + y * 300)
        out.append((cx + dx * t + jit, cy + dy * t + jit))
    return out
def flat_key(name, outline, th, m, scrap=None):
    """flat profile extruded in local Z (0..th), local +X = blade toward the tip, bow at the origin; optional
    'filed' shape key: basis = the rough scrap, key = the cut key"""
    base = scrap if scrap else outline
    bm = bmesh.new()
    top = [bm.verts.new((x, y, th)) for x, y in base]; bot = [bm.verts.new((x, y, 0.0)) for x, y in base]
    bm.faces.new(top); bm.faces.new(list(reversed(bot)))
    n = len(base)
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((bot[i], bot[j], top[j], top[i]))
    me_ = bpy.data.meshes.new(name); bm.to_mesh(me_); bm.free()
    o = bpy.data.objects.new(name, me_); C_PROP.objects.link(o); me_.materials.append(m)
    if scrap:
        o.shape_key_add(name="Basis"); sk = o.shape_key_add(name="filed")
        for i, (x, y) in enumerate(outline):
            sk.data[i].co = (x, y, th); sk.data[n + i].co = (x, y, 0.0)
    bv = o.modifiers.new("bev", 'BEVEL'); bv.width = 0.0004; bv.segments = 1
    return o
KO = key_outline()
GKEY = flat_key("GuardKey", KO, 0.0028, M_KEYGLOW)
FILED = flat_key("FiledKey", KO, 0.0026, M_SCRAP, scrap=scrap_outline(KO))
# glowing outline that traces the guard key's teeth ("memorise every notch"): a curve along the outline, 1 mm proud
cd = bpy.data.curves.new("KeyOutline", 'CURVE'); cd.dimensions = '3D'; cd.bevel_depth = 0.0007
spl = cd.splines.new('POLY'); spl.points.add(len(KO) - 1)
for i, (x, y) in enumerate(KO): spl.points[i].co = (x, y, 0.0031, 1)
spl.use_cyclic_u = True
OUTL = bpy.data.objects.new("GuardKeyOutline", cd); C_PROP.objects.link(OUTL); cd.materials.append(M_GLOW)
cd.bevel_factor_mapping_end = 'SPLINE'; cd.bevel_factor_end = 0.0
OUTL.parent = GKEY
# the key ring: ring + three other keys + a belt clip; origin = clip
RING = bpy.data.objects.new("KeyRing", None); C_PROP.objects.link(RING)
bpy.ops.mesh.primitive_torus_add(major_radius=0.022, minor_radius=0.0018, location=(0, 0, -0.03), rotation=(R_(90), 0, 0))
ring_m = bpy.context.active_object; ring_m.name = "KeyRingLoop"; ring_m.data.materials.append(M_STEEL); to_col(ring_m, C_PROP); ring_m.parent = RING
clip = box("KeyRingClip", (0.012, 0.006, 0.05), (0, 0, 0.0), M_STEEL, bevel=0.002); to_col(clip, C_PROP); clip.parent = RING
others = []
for k_, (ang, mcol) in enumerate(((-35, (0.78, 0.80, 0.84)), (20, (0.85, 0.55, 0.15)), (48, (0.70, 0.72, 0.76)))):
    ok = flat_key("RingKey%d" % k_, [(x * 0.9, y * 0.9) for x, y in KO], 0.0024, mat("M_RingKey%d" % k_, mcol, rough=0.3, metal=1.0))
    ok.parent = RING
    a_ = R_(ang - 90)
    ok.location = (0.021 * math.cos(a_ + math.pi / 2) * 0, 0.0, -0.03 - 0.022) ; ok.rotation_euler = (R_(90), R_(ang) + R_(-90), 0)
    others.append(ok)
GKEY.parent = RING; GKEY.location = (0.0, 0.004, -0.052); GKEY.rotation_euler = (R_(90), R_(-90), 0)
# makeshift saw: a toothed blade + a rag-wrapped grip; local +X along the blade, origin at the grip centre
sw_ = bmesh.new()
L_, Hh = 0.20, 0.012
pts_top = [(0.04, Hh / 2), (0.04 + L_, Hh / 2)]
teeth = []
nT = 60
for i in range(nT + 1):
    x = 0.04 + L_ - L_ * i / nT
    teeth.append((x, -Hh / 2 - (0.0018 if i % 2 else 0.0)))
outl = pts_top + teeth
top = [sw_.verts.new((x, y, 0.0004)) for x, y in outl]; bot = [sw_.verts.new((x, y, -0.0004)) for x, y in outl]
sw_.faces.new(top); sw_.faces.new(list(reversed(bot)))
for i in range(len(outl)):
    j = (i + 1) % len(outl); sw_.faces.new((bot[i], bot[j], top[j], top[i]))
me_ = bpy.data.meshes.new("SawBlade"); sw_.to_mesh(me_); sw_.free()
blade = bpy.data.objects.new("SawBlade", me_); C_PROP.objects.link(blade); me_.materials.append(M_STEEL)
grip = cyl("SawGrip", 0.016, 0.11, (0.0, 0, 0), fabric("M_Rag", (0.85, 0.72, 0.30), scale=900, bump=0.6), rot=(0, R_(90), 0), verts=16, bevel=0.004)
for k_ in range(5):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.0165, minor_radius=0.0022, location=(-0.045 + k_ * 0.022, 0, 0), rotation=(0, R_(90), 0))
    t_ = bpy.context.active_object; t_.data.materials.append(fabric("M_RagWrap", (0.60, 0.40, 0.12), scale=900)); grip = join([grip, t_], "SawGrip")
grip.rotation_euler = (0, 0, 0)
SAW = join([grip, blade], "MakeshiftSaw"); to_col(SAW, C_PROP)
blade_tip_local = Vector((0.04 + L_, 0, 0))
# toothpaste tube (CC-BY model) bent into an L: local +X = the "barrel", the cap at +X
tu_src = imp_raw(os.path.join(GLB, "tube.glb"))
keep = [o for o in tu_src if o.name.startswith("Tube")]
for o in tu_src:
    if o not in keep: bpy.data.objects.remove(o, do_unlink=True)
TUBE = keep[0]; TUBE.data.transform(TUBE.matrix_world); TUBE.matrix_world = Matrix.Identity(4)
mn, mx_ = vbb(TUBE)
d_ = mx_ - mn; ax = max(range(3), key=lambda i: d_[i])
TUBE.data.transform(Matrix.Translation(-(mn + mx_) / 2))
if ax == 1: TUBE.data.transform(Matrix.Rotation(R_(-90), 4, 'Z'))
elif ax == 2: TUBE.data.transform(Matrix.Rotation(R_(90), 4, 'Y'))
TUBE.data.transform(Matrix.Scale(0.17 / d_[ax], 4))
TUBE.name = "ToothpasteTube"; to_col(TUBE, C_PROP)
TUBE.data.materials.clear(); TUBE.data.materials.append(mat("M_Tube", (0.95, 0.95, 0.97), rough=0.3, coat=0.5))
# bend: the back part folds down 90 degrees into a grip (an arc of radius 2 cm at x = XB, then straight down)
XB, RB = -0.02, 0.02
LB = RB * math.pi / 2
for v in TUBE.data.vertices:
    x, y, z = v.co
    sarc = XB - x
    if sarc <= 0: continue
    r = RB + z
    if sarc <= LB:
        th = sarc / RB; v.co = (XB - r * math.sin(th), y, -RB + r * math.cos(th))
    else:
        v.co = (XB - r, y, -RB - (sarc - LB))
TUBE.data.update()
sc["TUBE_GRIP"] = (XB - RB, 0.0, -RB - 0.035)
# red stripe band near the cap (no text)
mn, mx_ = vbb(TUBE)
print("TUBE bent bbox", tuple(round(v, 3) for v in mn), tuple(round(v, 3) for v in mx_))
TUBE.location = (0, 0, 0)

# the bench vise on the cell desk (desk moved to y 0.80 in stage B): base + two jaws + a screw bar
VX, VY = 0.99, 0.82
M_VISE = mat("M_Vise", (0.05, 0.30, 0.10), rough=0.35, metal=0.4, coat=0.3)
vp = [box("Vise_Base", (0.10, 0.12, 0.03), (VX, VY + 0.01, 0.7605 + 0.015), M_VISE, bevel=0.004),
      box("Vise_JawA", (0.06, 0.015, 0.05), (VX + 0.002, VY - 0.0075, 0.7905 + 0.025), M_VISE, bevel=0.003),
      box("Vise_JawB", (0.06, 0.015, 0.05), (VX + 0.002, VY + 0.0026 + 0.0075, 0.7905 + 0.025), M_VISE, bevel=0.003),
      cyl("Vise_Screw", 0.005, 0.09, (VX + 0.002, VY + 0.06, 0.81), M_STEEL, rot=(R_(90), 0, 0), verts=12)]
VISE = join(vp, "CELLA_Vise"); to_col(VISE, C_PRISON)
VISE.location.y -= 0.0                      # (built at the desk's moved position)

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
w = bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.02, 0.03, 0.12, 1); bg.inputs["Strength"].default_value = 0.3

def area(name, loc, power, size, col_, target, shape='DISK', c=C_PRISON):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.size = size; ld.color = col_; ld.shape = shape
    o = bpy.data.objects.new(name, ld); c.objects.link(o); o.location = loc
    d = Vector(target) - o.location; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o
# corridor: cool-violet fill from the lamp line; warm daylight from the exit
for x in (-6.0, -3.0, 0.0, 3.0, 6.0, 9.0):
    area("COR_Lamp", (x, -1.2, H_ - 0.12), 140, 0.9, (1.0, 0.86, 0.66), (x, -1.2, 0.0), shape='RECTANGLE')
area("COR_Day", (-8.2, -1.2, 1.3), 500, 1.2, (1.0, 0.90, 0.75), (-4.0, -1.2, 1.0))
# cell A: bulb (warm), a cool moon fill from the window, a face fill from the corridor
pl = bpy.data.lights.new("CELLA_BulbL", 'POINT'); pl.energy = 60; pl.color = (1.0, 0.78, 0.5); pl.shadow_soft_size = 0.08
o_ = bpy.data.objects.new("CELLA_BulbL", pl); C_PRISON.objects.link(o_); o_.location = (0.0, 1.6, H_ - 0.2)
area("CELLA_Moon", (0.0, 2.9, 2.4), 60, 0.8, (0.50, 0.65, 1.0), (0.6, 1.0, 0.9), c=C_PRISON)
area("CELLA_Fill", (0.4, 0.6, 2.3), 50, 1.4, (1.0, 0.80, 0.62), (0.8, 2.0, 0.9))
# solitary: the window light (keyed for the time-lapse in stage B) + a dim warm fill
area("SOL_Win", (5.10, 3.6, 1.6), 120, 0.7, (0.85, 0.92, 1.0), (5.3, 1.6, 0.9), shape='SQUARE')
area("SOL_Fill", (5.10, 0.4, 2.6), 30, 1.2, (1.0, 0.70, 0.45), (5.4, 1.8, 0.7))
# yard at night: moon sun + sodium wall lamps + searchlight (spot); cool fill
sun = bpy.data.lights.new("YARD_MoonSun", 'SUN'); sun.energy = 0.25; sun.color = (0.55, 0.68, 1.0); sun.angle = R_(2)
so_ = bpy.data.objects.new("YARD_MoonSun", sun); C_YARD.objects.link(so_); so_.rotation_euler = (R_(60), 0, R_(160))
for x in (-6.0, -1.5, 2.5, 7.0):
    area("YARD_Sodium", (x, 3.5, 3.25), 220, 0.4, (1.0, 0.55, 0.18), (x, 6.0, 0.0), c=C_YARD)
area("YARD_Fill", (2.0, 16.0, 6.0), 900, 8.0, (0.25, 0.35, 0.95), (2.0, 8.0, 1.0), c=C_YARD)
area("YARD_CandleGlow", (5.2, 10.6, 0.35), 40, 1.4, (1.0, 0.50, 0.12), (5.2, 10.0, 0.9), c=C_YARD)
# workshop: warm lamp key + cool window fill + police lights (keyed in stage B)
pl = bpy.data.lights.new("WS_LampL", 'POINT'); pl.energy = 35; pl.color = (1.0, 0.75, 0.45); pl.shadow_soft_size = 0.05
o_ = bpy.data.objects.new("WS_LampL", pl); C_WS.objects.link(o_); o_.location = BULB_WS.location + Vector((0, 0, -0.03))
area("WS_Key", (WX - 0.9, BENCH_Y - 1.4, 2.2), 160, 1.5, (1.0, 0.82, 0.62), (WX, BENCH_Y - 0.3, 1.0), c=C_WS)
area("WS_Fill", (WX + 1.4, -1.6, 1.8), 70, 1.5, (0.70, 0.78, 1.0), (WX, BENCH_Y - 0.4, 1.0), c=C_WS)
for nm, cl_, x in (("WS_PolRedL", (1.0, 0.03, 0.02), WX - 0.35), ("WS_PolBlueL", (0.05, 0.2, 1.0), WX)):
    area(nm, (x, 2.2, 1.5), 0.0, 0.6, cl_, (WX, BENCH_Y - 0.6, 1.1), c=C_WS)
# saturation push on plain materials
import colorsys
for m_ in bpy.data.materials:
    if not m_.use_nodes or not m_.name.startswith("M_") or m_.name in ("M_Steel", "M_Scrap", "M_KeyholeDark", "M_Iron"): continue
    for n_ in m_.node_tree.nodes:
        if n_.type == 'BSDF_PRINCIPLED' and not n_.inputs["Base Color"].is_linked:
            r_, g_, b_, a_ = n_.inputs["Base Color"].default_value
            h_, l_, s__ = colorsys.rgb_to_hls(r_, g_, b_)
            if s__ > 0.05: n_.inputs["Base Color"].default_value = (*colorsys.hls_to_rgb(h_, l_, min(1.0, s__ * 1.2)), a_)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("BUILD_OK", OUT)
for r in (PR_, GR_, BR_):
    print("BONES", r.name, {n: tuple(round(x, 3) for x in r.data.bones[n].head_local) for n in ("root", "head", "eye.L", "foot.L", "wrist.L", "pelvis.L", "upperarm01.L")})
