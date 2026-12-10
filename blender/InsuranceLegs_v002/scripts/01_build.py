"""InsuranceLegs v002 stage A (from scratch): sets, three characters (one model each), props, look.
blender -b --python 01_build.py -- <glb_dir> <out.blend>

Layout (metres, Z up; every rig stays at the world origin and moves by its root bone):
  ER        corridor x -1.7..1.7, y -12..5. Swing doors A at y=0 (ambulance bay behind, y>0), OR doors B at y=-9 with a
            red surgery lamp above them. The gurney runs feet first along -y.
  ROAD      x=100: a snowy mountain road along +y (y -40..260). The motorcycle rides +y.
  SCAN      x 17..23, y -3..3: the lightbox on the back wall (y=2.9), an open window (no glass) in the east wall x=23.
  STREET    x 23..36 outside the scan room: the dial thermometer on a post at (27, 1.0), sunny slush.
  GARAGE    x 36..43, y -3.2..3.2: roll-up door on the west face (x=36). Stool, cooler, parked bike, clock, bulb.
  DREAM     x=-80 island: gold space with banknote piles.
  OFFICE    x=-40 island: the insurance desk, the agent behind it (+y side), Rick in the wheelchair (-y side)."""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "lib_build.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT = a[0], a[1]
PKG = os.path.dirname(HERE); TEX = os.path.join(PKG, "assets/tex")
random.seed(14)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 60
sc.frame_start, sc.frame_end = 1, 2855
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
LOGO_W = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_white.png"
LOGO_D = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_dark.png"
RX, SX, GX, DX, OX = 14.0, 20.0, 39.0, -80.0, -40.0
# scan room / street / garage are built at their old local coordinates and moved by TOWN; the office by OFFM
TOWN = Vector((-17.0, 70.0, 0.0)); OFFM = Vector((72.0, 70.0, 0.0))

def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_CHAR, C_ER, C_ROAD, C_SCAN, C_GAR, C_DREAM, C_OFF, C_PROP = [col(n) for n in ("CHAR", "ER", "ROAD", "SCAN", "GARAGE", "DREAM", "OFFICE", "PROPS")]
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)
    return o

def img_mat(name, path, rough=0.5, emit=0.0, alpha=False, mult=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    im = bpy.data.images.load(path); im.name = os.path.basename(path).split(".")[0]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = im; t.interpolation = 'Cubic'
    nt.links.new(t.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rough
    if emit:
        nt.links.new(t.outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = emit
    if alpha:
        nt.links.new(t.outputs["Alpha"], p.inputs["Alpha"])
        try: m.surface_render_method = 'DITHERED'
        except Exception: pass
    return m

def plane(name, w, h, loc, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(material)
    return o

def noise_mat(name, c1, c2, scale=8.0, rough=0.5, bump=0.15, metal=0.0):
    m = mat(name, c1, rough=rough, metal=metal); nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 6
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
    if bump:
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m

def tiles(name, c1, c2, scale=6.0, rough=0.25):
    m = mat(name, c1, rough=rough); nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); ck = nt.nodes.new("ShaderNodeTexBrick")
    ck.inputs["Scale"].default_value = scale; ck.inputs["Color1"].default_value = (*c1, 1); ck.inputs["Color2"].default_value = (*c2, 1)
    ck.inputs["Mortar"].default_value = (c1[0] * 0.7, c1[1] * 0.7, c1[2] * 0.7, 1); ck.inputs["Mortar Size"].default_value = 0.01
    ck.offset = 0.0
    nt.links.new(tc.outputs["Object"], ck.inputs["Vector"]); nt.links.new(ck.outputs["Color"], p.inputs["Base Color"])
    return m

def logo_decal(name, path, w, loc, rot, parent=None, emit=0.0):
    im = bpy.data.images.load(path); asp = im.size[1] / im.size[0]
    m = bpy.data.materials.new(name + "_mat"); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = im
    nt.links.new(t.outputs["Color"], p.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], p.inputs["Alpha"])
    p.inputs["Roughness"].default_value = 0.35
    if emit:
        nt.links.new(t.outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = emit
    o = plane(name, w, w * asp, loc, m, rot)
    if parent:
        mw = o.matrix_world.copy(); o.parent = parent; o.matrix_world = mw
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

RK, RKB = human("Rick", 1.0, 0.55, {"asian": 0.05, "caucasian": 0.85, "african": 0.10}, "short02/short02.mhclo",
                "young_caucasian_male/young_caucasian_male.mhmat", "eyebrow001/eyebrow001.mhclo", height=0.55, weight=0.5,
                muscle=0.55, clothes=["male_casualsuit05/male_casualsuit05.mhclo", "shoes03/shoes03.mhclo"])
DR, DRB = human("Doc", 1.0, 0.6, {"asian": 0.05, "caucasian": 0.25, "african": 0.70}, "short01/short01.mhclo",
                "middleage_african_male/middleage_african_male.mhmat", "eyebrow002/eyebrow002.mhclo", height=0.6, weight=0.55,
                muscle=0.55, clothes=["male_casualsuit06/male_casualsuit06.mhclo", "shoes05/shoes05.mhclo"])
AG, AGB = human("Agent", 0.0, 0.5, {"asian": 0.80, "caucasian": 0.20, "african": 0.0}, "bob02/bob02.mhclo",
                "young_asian_female/young_asian_female.mhmat", "eyebrow011/eyebrow011.mhclo", height=0.45, weight=0.45,
                muscle=0.45, clothes=["female_elegantsuit01/female_elegantsuit01.mhclo", "shoes01/shoes01.mhclo"])
CAST = [(RK, RKB), (DR, DRB), (AG, AGB)]
for r, b in CAST:
    bake_keys(b); eye_fix(r)
    if r.name in ("Rick", "Doc"): flatten_chest(r, b)
eye_group_fix()
EG = bpy.data.node_groups.get("EnhancedEye")
for n in (EG.nodes if EG else []):
    if n.type == 'MATH' and abs(n.inputs[1].default_value - 0.92) < 1e-4: n.inputs[1].default_value = 0.96
HAIRC = {RK: (0.20, 0.11, 0.05), DR: (0.06, 0.04, 0.03), AG: (0.05, 0.035, 0.03)}
SKINT = {RK: (1.0, 0.84, 0.72), DR: (1.0, 0.86, 0.76), AG: (1.0, 0.88, 0.78)}
CLOTHT = {RK: (1.0, 0.85, 0.75), DR: (0.25, 0.95, 0.9), AG: (0.55, 0.55, 1.05)}
for r, b in CAST:
    for c in r.children:
        if c.type != 'MESH': continue
        nl = c.name.lower()
        if any(k in nl for k in ("short", "bob", "eyebrow")):
            for m in c.data.materials: tint(m, HAIRC[r])
        if "teeth" in nl:
            for m in c.data.materials: tint(m, (1.5, 1.45, 1.4))
        if c.name.endswith(".body"):
            for m in c.data.materials: tint(m, SKINT[r])
        if "suit" in nl and r is DR:
            for m in c.data.materials:
                for nd in m.node_tree.nodes:
                    if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower():
                        im_ = bpy.data.images.load(os.path.join(TEX, "doc_scrubs_diffuse.png")); im_.name = "doc_scrubs_diffuse"; nd.image = im_
        elif "suit" in nl:
            for m in c.data.materials: tint(m, CLOTHT[r])
        if "suit" in nl or "shoes" in nl:
            so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
            i = c.modifiers.find("solid")
            while i > c.modifiers.find("Armature") + 1:
                c.modifiers.move(i, i - 1); i -= 1
        to_col(c, C_CHAR)
    to_col(r, C_CHAR)
    for m in [m for c in r.children if c.type == 'MESH' and "high-poly" in c.name for m in c.data.materials]:
        for n in m.node_tree.nodes:
            if n.type == 'GROUP' and "IrisMajorColor" in n.inputs:
                n.inputs["IrisMajorColor"].default_value = (0.13, 0.07, 0.03, 1); n.inputs["IrisMinorColor"].default_value = (0.05, 0.03, 0.01, 1)
# frost on Rick's jeans and boots: a keyed Value node (FrostAmt) mixes white ice crystals in (keyed in 02_animate)
def add_frost(m):
    nt = m.node_tree; p = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    src = p.inputs["Base Color"].links[0].from_socket if p.inputs["Base Color"].is_linked else None
    v = nt.nodes.new("ShaderNodeValue"); v.name = "FrostAmt"; v.outputs[0].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord"); vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 180.0
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 1.0
    sub = nt.nodes.new("ShaderNodeMath"); sub.operation = 'SUBTRACT'
    nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 30
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 1.6
    uvn = nt.nodes.new("ShaderNodeUVMap"); suv = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(uvn.outputs[0], suv.inputs[0])
    lt1 = nt.nodes.new("ShaderNodeMath"); lt1.operation = 'LESS_THAN'; lt1.inputs[1].default_value = 0.42; nt.links.new(suv.outputs["Y"], lt1.inputs[0])
    lt2 = nt.nodes.new("ShaderNodeMath"); lt2.operation = 'LESS_THAN'; lt2.inputs[1].default_value = 0.62; nt.links.new(suv.outputs["X"], lt2.inputs[0])
    jm = nt.nodes.new("ShaderNodeMath"); jm.operation = 'MULTIPLY'; nt.links.new(lt1.outputs[0], jm.inputs[0]); nt.links.new(lt2.outputs[0], jm.inputs[1])
    shoe = nt.nodes.new("ShaderNodeValue"); shoe.outputs[0].default_value = 1.0 if "shoes" in m.name else 0.0
    jx = nt.nodes.new("ShaderNodeMath"); jx.operation = 'MAXIMUM'; nt.links.new(jm.outputs[0], jx.inputs[0]); nt.links.new(shoe.outputs[0], jx.inputs[1])
    vj = nt.nodes.new("ShaderNodeMath"); vj.operation = 'MULTIPLY'; nt.links.new(v.outputs[0], vj.inputs[0]); nt.links.new(jx.outputs[0], vj.inputs[1])
    nt.links.new(vj.outputs[0], mul.inputs[0])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = 'SUBTRACT'
    nt.links.new(mul.outputs[0], add.inputs[0]); nt.links.new(nz.outputs["Fac"], add.inputs[1])
    cl = nt.nodes.new("ShaderNodeMath"); cl.operation = 'MULTIPLY'; cl.use_clamp = True; cl.inputs[1].default_value = 3.0
    nt.links.new(add.outputs[0], cl.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
    nt.links.new(cl.outputs[0], mx.inputs["Factor"])
    if src: nt.links.new(src, mx.inputs["A"])
    else: mx.inputs["A"].default_value = p.inputs["Base Color"].default_value
    ice = nt.nodes.new("ShaderNodeMix"); ice.data_type = 'RGBA'
    ice.inputs["A"].default_value = (0.82, 0.92, 1.0, 1); ice.inputs["B"].default_value = (1.0, 1.0, 1.0, 1)
    nt.links.new(vo.outputs["Distance"], ice.inputs["Factor"])
    nt.links.new(ice.outputs["Result"], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
    return v
FROST_NODES = []
for c in RK.children:
    if c.type == 'MESH' and ("casualsuit05" in c.name or "shoes03" in c.name):
        for m in c.data.materials:
            if m.name.startswith("frost_"): continue
            m.name = "frost_" + m.name; FROST_NODES.append(add_frost(m))
print("FROST materials", len(FROST_NODES))

# ================================================================== world + look
w = bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True; nt = w.node_tree
bg = nt.nodes["Background"]; bg.inputs["Strength"].default_value = 0.55; bg.inputs["Color"].default_value = (0.55, 0.7, 1.0, 1)
sky = nt.nodes.new("ShaderNodeBackground"); sky.inputs["Strength"].default_value = 1.0
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(tc.outputs["Generated"], sep.inputs[0])
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.45; cr.color_ramp.elements[0].color = (0.85, 0.94, 1.0, 1)
cr.color_ramp.elements[1].position = 0.62; cr.color_ramp.elements[1].color = (0.12, 0.5, 0.95, 1)
nt.links.new(sep.outputs["Z"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], sky.inputs["Color"])
lp = nt.nodes.new("ShaderNodeLightPath"); ms = nt.nodes.new("ShaderNodeMixShader")
nt.links.new(lp.outputs["Is Camera Ray"], ms.inputs["Fac"]); nt.links.new(bg.outputs[0], ms.inputs[1]); nt.links.new(sky.outputs[0], ms.inputs[2])
nt.links.new(ms.outputs[0], nt.nodes["World Output"].inputs["Surface"])
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: sc.view_settings.look = 'Punchy'

def light(name, kind, loc, energy, color=(1, 1, 1), size=1.0, rot=(0, 0, 0), coll=None, spot=None):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = color
    if kind == 'AREA': ld.size = size
    if kind in ('POINT', 'SPOT'): ld.shadow_soft_size = size
    if kind == 'SPOT' and spot: ld.spot_size = math.radians(spot)
    o = bpy.data.objects.new(name, ld); o.location = loc; o.rotation_euler = rot
    (coll or sc.collection).objects.link(o)
    return o

def aim(o, target):
    d = Vector(target) - o.location; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

# ================================================================== ER corridor
M_ERWALL = mat("er_wall", (0.05, 0.42, 0.45), rough=0.55)
M_ERFLOOR = tiles("er_floor", (0.20, 0.30, 0.48), (0.24, 0.35, 0.55), scale=2.0, rough=0.22)
M_STRIPE = mat("er_stripe", (0.95, 0.75, 0.15), rough=0.4)
M_CEIL = mat("er_ceil", (0.85, 0.9, 0.92), rough=0.7)
M_PANEL = mat("er_panel", (1, 1, 1), emit=((1.0, 0.98, 0.94), 6.0))
M_DOOR = mat("er_door", (0.05, 0.25, 0.85), rough=0.35, coat=0.3)
M_KICK = mat("er_kick", (0.75, 0.78, 0.8), rough=0.25, metal=1.0)
M_RAIL = mat("er_rail", (0.9, 0.9, 0.92), rough=0.3)
M_PORT = mat("er_porthole", (0.6, 0.8, 0.9), rough=0.05)
M_RED = mat("or_lamp", (0.12, 0.004, 0.004), emit=((1.0, 0.0, 0.0), 0.0))
M_ORROOM = mat("or_room", (0.1, 0.55, 0.45), rough=0.6)
M_BAY = mat("bay_wall", (0.85, 0.9, 1.0), emit=((0.85, 0.92, 1.0), 2.5))
o = box("ER_floor", (3.4, 22, 0.1), (0, -3.5, -0.05), M_ERFLOOR, bevel=0); to_col(o, C_ER)
o = box("ER_stripeL", (0.08, 22, 0.004), (-1.25, -3.5, 0.002), M_STRIPE, bevel=0); to_col(o, C_ER)
o = box("ER_stripeR", (0.08, 22, 0.004), (1.25, -3.5, 0.002), M_STRIPE, bevel=0); to_col(o, C_ER)
for sx in (-1, 1):
    if sx < 0:
        o = box("ER_wall%d" % sx, (0.12, 22, 3.0), (1.76 * sx, -3.5, 1.5), M_ERWALL, bevel=0); to_col(o, C_ER)
    else:
        for nm, sz, lc in (("a", (0.12, 6.4, 3.0), (1.76, -11.3, 1.5)), ("b", (0.12, 14.4, 3.0), (1.76, 0.3, 1.5)),
                           ("c", (0.12, 1.2, 1.5), (1.76, -7.5, 0.75)), ("d", (0.12, 1.2, 0.4), (1.76, -7.5, 2.8))):
            o = box("ER_wallE" + nm, sz, lc, M_ERWALL, bevel=0); to_col(o, C_ER)
    o = box("ER_rail%d" % sx, (0.06, 20, 0.12), (1.68 * sx, -3.5, 0.95), M_RAIL); to_col(o, C_ER)
    o = box("ER_kickrail%d" % sx, (0.03, 20, 0.25), (1.69 * sx, -3.5, 0.14), M_KICK, bevel=0.004); to_col(o, C_ER)
M_FAC = noise_mat("hosp_facade", (0.80, 0.78, 0.86), (0.88, 0.86, 0.92), scale=3, rough=0.6, bump=0.05)
M_WINLIT = mat("hosp_win_lit", (1.0, 0.85, 0.55), emit=((1.0, 0.82, 0.5), 3.0))
for nm, sz, lc in (("a", (0.3, 8.0, 8.0), (2.0, -12.1, 4.0)), ("b", (0.3, 15.0, 8.0), (2.0, 0.6, 4.0)),
                   ("c", (0.3, 1.2, 1.5), (2.0, -7.5, 0.75)), ("d", (0.3, 1.2, 5.4), (2.0, -7.5, 5.3)), ("roof", (4.4, 24.0, 0.3), (0.0, -4.0, 8.0))):
    o = box("ER_facade" + nm, sz, lc, M_FAC, bevel=0); to_col(o, C_ER)
for k, (yy, zz) in enumerate([(y_, z_) for y_ in (-14.0, -11.0, -3.0, 0.0, 3.0) for z_ in (4.4, 6.4)] + [(-4.5, 1.9), (-1.5, 1.9), (1.5, 1.9)]):
    o = box("ER_facwin%02d" % k, (0.05, 1.3, 1.1), (2.16, yy, zz), M_WINLIT, bevel=0); to_col(o, C_ER)
for nm, sz, lc in (("sill", (0.45, 1.3, 0.05), (1.9, -7.5, 1.5)), ("top", (0.45, 1.3, 0.05), (1.9, -7.5, 2.6))):
    o = box("ER_win" + nm, sz, lc, mat("frame_white2", (0.92, 0.92, 0.95), rough=0.35), bevel=0.005); to_col(o, C_ER)
o = box("ER_ceil", (3.4, 22, 0.1), (0, -3.5, 3.05), M_CEIL, bevel=0); to_col(o, C_ER)
for y in range(4, -14, -2):
    o = box("ER_light%d" % y, (1.0, 0.5, 0.02), (0, y, 2.99), M_PANEL, bevel=0); to_col(o, C_ER)
# door walls with openings (1.7 wide, 2.25 high) at y=0 and y=-9
DOORS = {}
for nm, yy in (("A", 0.0), ("B", -9.0)):
    for sx in (-1, 1):
        o = box("ER_dw%s%d" % (nm, sx), (0.85, 0.2, 3.0), (1.275 * sx, yy, 1.5), M_ERWALL, bevel=0); to_col(o, C_ER)
    o = box("ER_dh%s" % nm, (1.7, 0.2, 0.75), (0, yy, 2.625), M_ERWALL, bevel=0); to_col(o, C_ER)
    for sx in (-1, 1):   # leaf hinged at x = 0.85*sx, extends toward the centre
        pv = bpy.data.objects.new("Door%s_%s" % (nm, "L" if sx < 0 else "R"), None); pv.location = (0.85 * sx, yy, 0)
        C_ER.objects.link(pv); pv.empty_display_size = 0.2
        leaf = box("Door%s_leaf%d" % (nm, sx), (0.83, 0.05, 2.2), (0.85 * sx - 0.425 * sx, yy, 1.12), M_DOOR, bevel=0.012)
        kick = box("Door%s_kick%d" % (nm, sx), (0.8, 0.06, 0.3), (0.85 * sx - 0.425 * sx, yy, 0.2), M_KICK, bevel=0.004)
        port = cyl("Door%s_port%d" % (nm, sx), 0.13, 0.062, (0.85 * sx - 0.425 * sx, yy, 1.55), M_PORT, rot=(math.radians(90), 0, 0))
        for p_ in (leaf, kick, port):
            to_col(p_, C_ER); mw = p_.matrix_world.copy(); p_.parent = pv; p_.matrix_world = mw
        DOORS[pv.name] = pv
# the ambulance bay behind doors A (bright), the OR behind doors B (green), red lamp above doors B
o = box("ER_bay", (3.4, 0.1, 3.0), (0, 5.0, 1.5), M_BAY, bevel=0); to_col(o, C_ER)
o = box("OR_back", (3.4, 0.1, 3.0), (0, -13.0, 1.5), M_ORROOM, bevel=0); to_col(o, C_ER)
o = box("OR_lampbox", (0.5, 0.12, 0.2), (0, -8.86, 2.42), mat("or_lamp_case", (0.12, 0.12, 0.14), rough=0.4), bevel=0.01); to_col(o, C_ER)
LAMP = box("OR_lamp", (0.44, 0.02, 0.15), (0, -8.795, 2.42), M_RED, bevel=0.005); to_col(LAMP, C_ER)
L_LAMP = light("L_ORlamp", 'POINT', (0, -8.6, 2.3), 0.0, (1, 0.05, 0.02), size=0.1, coll=C_ER)
light("L_ER_fill", 'AREA', (0, -3.5, 2.85), 900, (1.0, 0.97, 0.92), size=3.0, rot=(0, 0, 0), coll=C_ER)
light("L_ER_fill2", 'AREA', (0, 2.0, 2.85), 400, (1.0, 0.97, 0.92), size=2.5, coll=C_ER)
light("L_ER_fill3", 'AREA', (0, -8.0, 2.85), 400, (1.0, 0.97, 0.92), size=2.5, coll=C_ER)
L_BAY = light("L_bay", 'AREA', (0, 4.6, 1.6), 800, (0.85, 0.92, 1.0), size=3.0, rot=(math.radians(90), 0, 0), coll=C_ER)

# gurney (CC-BY model), feet first along -y; blanket made in 02_animate once Rick lies on it
GUR = imp(os.path.join(GLB, "gurney.glb"), "Gurney", 2.0, 1); to_col(GUR, C_PROP)
for m in GUR.data.materials:
    if m and m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED' and not n.inputs["Base Color"].is_linked:
                n.inputs["Roughness"].default_value = max(0.3, n.inputs["Roughness"].default_value)
soften(GUR)
bpy.context.view_layer.update()
gv = [GUR.matrix_world @ v.co for v in GUR.data.vertices]
GUR_TOP = max(v.z for v in gv if abs(v.x) < 0.15 and abs(v.y) < 0.4)
print("GURNEY top", round(GUR_TOP, 3), "dims", GUR.dimensions[:])
GUR["top"] = GUR_TOP
# push bar across the head end (+y) and a pillow; both ride the gurney
BAR = cyl("Gurney_pushbar", 0.016, 0.62, (0, 1.06, 1.02), mat("bar_chrome", (0.8, 0.82, 0.85), rough=0.2, metal=1.0), rot=(0, math.radians(90), 0))
for sx in (-1, 1):
    o = cyl("Gurney_barpost%d" % sx, 0.012, 0.1, (0.3 * sx, 1.02, GUR_TOP + 0.01), BAR.data.materials[0]); o.parent = GUR; to_col(o, C_PROP)
    o = box("Gurney_barlink%d" % sx, (0.02, 0.06, 0.02), (0.3 * sx, 1.04, 1.02), BAR.data.materials[0], bevel=0.003); o.parent = GUR; to_col(o, C_PROP)
BAR.parent = GUR; to_col(BAR, C_PROP)

# ================================================================== snowy road (x=RX)
M_SNOW = noise_mat("snow", (0.86, 0.92, 1.0), (1.0, 1.0, 1.0), scale=3.0, rough=0.45, bump=0.25)
M_ROAD = noise_mat("road", (0.12, 0.13, 0.17), (0.25, 0.27, 0.32), scale=20.0, rough=0.35, bump=0.1)
M_LINE = mat("road_line", (0.95, 0.85, 0.3), rough=0.4)
M_MOUNT = noise_mat("mountain", (0.32, 0.36, 0.62), (0.92, 0.95, 1.0), scale=0.6, rough=0.6, bump=0.3)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=200, size=1, location=(RX, 110, 0))
gnd = bpy.context.active_object; gnd.name = "Road_snowfield"; gnd.scale = (80, 320, 1); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
for v in gnd.data.vertices:
    dx = abs(v.co.x)
    if v.co.y + 110 > 56 or (v.co.x + RX < 4.5):
        v.co.z = -0.06; continue
    v.co.z = (0.0 if dx < 4.5 else min(1.0, (dx - 4.5) / 5) * (0.6 + 0.8 * math.sin(v.co.y * 0.07 + v.co.x * 0.3) ** 2) - 0.02)
gnd.data.materials.append(M_SNOW); bpy.ops.object.shade_smooth(); to_col(gnd, C_ROAD)
o = box("Road_tarmac", (7.0, 320, 0.04), (RX, 110, 0.0), M_ROAD, bevel=0); to_col(o, C_ROAD)
for y in range(-40, 128, 6):
    o = box("Road_line%d" % y, (0.12, 2.6, 0.006), (RX, y, 0.022), M_LINE, bevel=0); to_col(o, C_ROAD)
for sx in (-1, 1):   # snow banks along the road edge
    bpy.ops.mesh.primitive_cylinder_add(radius=0.5, depth=90, vertices=24, location=(RX + 4.1 * sx, 10, -0.1), rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object; o.name = "Road_bank%d" % sx; o.scale = (1.0, 0.55, 1.0)
    d_ = o.modifiers.new("lumps", 'DISPLACE'); tx = bpy.data.textures.new("banks", 'CLOUDS'); tx.noise_scale = 0.8; d_.texture = tx; d_.strength = 0.25
    o.data.materials.append(M_SNOW); bpy.ops.object.shade_smooth(); to_col(o, C_ROAD)
for k, (x0, h, s) in enumerate(((-60, 55, 90), (40, 70, 110), (-20, 45, 70), (70, 50, 80))):
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=s, depth=h, location=(RX + x0, 330 + 25 * k, h / 2 - 5))
    o = bpy.context.active_object; o.name = "Mountain%d" % k
    sd = o.modifiers.new("sd", 'SUBSURF'); sd.levels = 3; sd.render_levels = 3; sd.subdivision_type = 'SIMPLE'
    d_ = o.modifiers.new("rock", 'DISPLACE'); tx = bpy.data.textures.new("mt%d" % k, 'CLOUDS'); tx.noise_scale = 18; tx.noise_depth = 4
    d_.texture = tx; d_.strength = 9
    o.data.materials.append(M_MOUNT); to_col(o, C_ROAD)
PINE = imp(os.path.join(GLB, "pine.glb"), "PineSrc", 7.0, 2); to_col(PINE, C_ROAD); PINE.hide_render = True; PINE.hide_viewport = True
for m in PINE.data.materials:
    if m and m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                n.inputs["Roughness"].default_value = 0.7
soften(PINE)
random.seed(3)
for k in range(150):
    side = random.choice((-1, 1)); x = RX + side * random.uniform(7.5, 38); y = random.uniform(-40, 50) if random.random() < 0.6 else random.uniform(120, 300)
    if x < 5.0 and y > -20: x = RX + random.uniform(7.5, 38)
    if x < RX and -18 < y < 3: x = RX + random.uniform(7.5, 38)       # keep the camera's flight from the ER window clear
    t = bpy.data.objects.new("Pine%03d" % k, PINE.data); C_ROAD.objects.link(t)
    t.location = (x, y, 0.3); t.rotation_euler = (0, 0, random.uniform(0, 6.28)); s = random.uniform(0.7, 1.5); t.scale = (s, s, s)
light("L_moon", 'SUN', (RX, 0, 30), 1.6, (0.55, 0.65, 1.0), rot=(math.radians(55), 0, math.radians(200)), coll=C_ROAD)
o = box("Town_ground", (80, 60, 0.04), (RX + 10, 85, -0.03), noise_mat("town_slush", (0.42, 0.44, 0.5), (0.7, 0.74, 0.82), scale=2.5, rough=0.35, bump=0.1), bevel=0)
to_col(o, C_ROAD)
for k, yy in enumerate(range(-12, 56, 16)):     # street lamps along the night road (warm pools on the snow)
    o = cyl("Lamp_post%d" % k, 0.06, 5.0, (RX - 4.6, yy, 2.5), mat("lamp_post", (0.15, 0.16, 0.2), rough=0.4, metal=0.7)); to_col(o, C_ROAD)
    o = box("Lamp_head%d" % k, (0.9, 0.25, 0.12), (RX - 4.2, yy, 5.0), mat("lamp_head", (1, 0.85, 0.5), emit=((1.0, 0.8, 0.45), 15.0)), bevel=0.02); to_col(o, C_ROAD)
    light("L_lamp%d" % k, 'SPOT', (RX - 3.9, yy, 4.9), 900, (1.0, 0.78, 0.45), size=0.3, rot=(0, 0, 0), coll=C_ROAD, spot=110)

# the motorcycle: red tank, logo on both tank sides, tail light and headlight as emitters
MOTO = imp(os.path.join(GLB, "moto.glb"), "Moto", 2.1, 1); to_col(MOTO, C_PROP)
for m in MOTO.data.materials:
    if not m or not m.use_nodes: continue
    p = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']
    if not p: continue
    p = p[0]
    if m.name.startswith("Main") and "2" not in m.name:
        for lk in list(p.inputs["Base Color"].links): m.node_tree.links.remove(lk)
        p.inputs["Base Color"].default_value = (0.75, 0.03, 0.02, 1); p.inputs["Roughness"].default_value = 0.25
        p.inputs["Coat Weight"].default_value = 0.6
    if m.name.startswith("Lights"):
        p.inputs["Emission Strength"].default_value = 0.0
soften(MOTO, rough_min=0.25)
bpy.context.view_layer.update()
mv = [MOTO.matrix_world @ v.co for v in MOTO.data.vertices]
# tail light (rear, -y) and headlight (front, +y) glow discs, sized so the camera can push into them
M_TAIL = mat("tail_glow", (1, 0.05, 0.03), emit=((1.0, 0.03, 0.02), 12.0))
M_HEAD = mat("head_glow", (1, 1, 1), emit=((1.0, 0.97, 0.9), 30.0))
TAIL = box("Moto_tail", (0.16, 0.02, 0.06), (0, -1.03, 0.905), M_TAIL, bevel=0.008)
HEAD = box("Moto_head", (0.16, 0.02, 0.10), (0, 0.885, 1.005), M_HEAD, bevel=0.02, rot=(math.radians(-25), 0, 0))
for o in (TAIL, HEAD):
    to_col(o, C_PROP); mw = o.matrix_world.copy(); o.parent = MOTO; o.matrix_world = mw
# logo: on a flat red top case on the rear rack (back face toward the chasing camera, plus both sides)
CASE = box("Moto_topcase", (0.44, 0.36, 0.30), (0, -0.92, 1.10), mat("topcase", (0.7, 0.02, 0.02), rough=0.3, coat=0.5), bevel=0.03)
RACK = box("Moto_rack", (0.30, 0.30, 0.02), (0, -0.88, 0.945), mat("rack", (0.08, 0.08, 0.09), rough=0.4, metal=0.6), bevel=0.004)
for o in (CASE, RACK):
    to_col(o, C_PROP); bpy.context.view_layer.update(); mw = o.matrix_world.copy(); o.parent = MOTO; o.matrix_world = mw
for nm, w_, loc, rot in (("Logo_case_back", 0.38, (0, -1.1015, 1.10), (math.radians(90), 0, 0)),
                         ("Logo_case_L", 0.30, (-0.2215, -0.92, 1.10), (math.radians(90), 0, math.radians(-90))),
                         ("Logo_case_R", 0.30, (0.2215, -0.92, 1.10), (math.radians(90), 0, math.radians(90)))):
    lg = logo_decal(nm, LOGO_W, w_, loc, rot); to_col(lg, C_PROP)
    bpy.context.view_layer.update(); mw = lg.matrix_world.copy(); lg.parent = MOTO; lg.matrix_world = mw
# handlebar grips (rubber sleeves, the rider's grip targets)
M_RUB = mat("grip_rubber", (0.04, 0.04, 0.05), rough=0.7)
GRIPS = {}
for s, sx in (("L", -1), ("R", 1)):     # the rider faces +y: his left is -x
    g = cyl("Moto_grip" + s, 0.017, 0.12, (sx * 0.225, 0.258, 1.079), M_RUB, rot=(0, math.radians(90), 0), verts=24)
    to_col(g, C_PROP); mw = g.matrix_world.copy(); g.parent = MOTO; g.matrix_world = mw; GRIPS[s] = g
# split the two wheels (faces near each axle, inside the wheel plane) into their own objects so they can spin
WHEELS = []
bm = bmesh.new(); bm.from_mesh(MOTO.data); bm.faces.ensure_lookup_table()
for nm, yy in (("Moto_wheelF", 0.74), ("Moto_wheelR", -0.62)):
    ax = Vector((0, yy, 0.33))
    paint = {i for i, m_ in enumerate(MOTO.data.materials) if m_ and m_.name.startswith('Main')}
    sel = [f_ for f_ in bm.faces if f_.material_index not in paint and abs(f_.calc_center_median().x) < 0.07 and (f_.calc_center_median() - ax).yz.length < 0.345
           and all(abs(v.co.x) < 0.09 and (v.co - ax).yz.length < 0.36 for v in f_.verts)]
    me2 = bpy.data.meshes.new(nm); bm2 = bmesh.new(); vmap = {}
    for f_ in sel:
        vs_ = []
        for v in f_.verts:
            if v not in vmap: vmap[v] = bm2.verts.new(v.co - ax)
            vs_.append(vmap[v])
        try: nf = bm2.faces.new(vs_); nf.material_index = f_.material_index; nf.smooth = True
        except ValueError: pass
    bm2.to_mesh(me2); bm2.free()
    for m in MOTO.data.materials: me2.materials.append(m)
    w_ = bpy.data.objects.new(nm, me2); C_PROP.objects.link(w_); w_.location = ax; w_.parent = MOTO; WHEELS.append(w_)
    bmesh.ops.delete(bm, geom=sel, context='FACES')
    print("WHEEL split", nm, len(sel), "faces")
bm.to_mesh(MOTO.data); bm.free()
pl = [MOTO.matrix_world @ v.co for v in MOTO.data.vertices if v.co.y < -0.85 and 0.35 < v.co.z < 0.85 and abs(v.co.x) < 0.14]
pl_back = [v for v in pl if v.y < min(p.y for p in pl) + 0.03]
if pl_back:
    mn = Vector([min(v[i] for v in pl_back) for i in range(3)]); mx = Vector([max(v[i] for v in pl_back) for i in range(3)])
    PLATE = box("Moto_plate_blank", (mx.x - mn.x + 0.02, 0.006, mx.z - mn.z + 0.02), ((mn.x + mx.x) / 2, mn.y - 0.006, (mn.z + mx.z) / 2),
                mat("plate_blank", (0.08, 0.09, 0.1), rough=0.5), bevel=0.003)
    to_col(PLATE, C_PROP); PLATE.parent = MOTO
    print("PLATE cover", tuple(round(x, 3) for x in mn), tuple(round(x, 3) for x in mx))
MOTO.location = (RX + 1.6, 0, 0)
print("MOTO bb", [round(min(v[i] for v in mv), 3) for i in range(3)], [round(max(v[i] for v in mv), 3) for i in range(3)])

# snow flake field along the ride (one mesh, small tris), world-fixed; falls by a keyed z in 02_animate
bm = bmesh.new(); random.seed(5)
for k in range(22000):
    p0 = Vector((RX + 1.6 + random.uniform(-9, 9), random.uniform(-24, 58), random.uniform(0, 14)))
    r = random.uniform(0.010, 0.024)
    q = Matrix.Rotation(random.uniform(0, 6.28), 3, Vector((random.random(), random.random(), random.random())).normalized())
    vs = [bm.verts.new(p0 + q @ Vector((r * math.cos(t), r * math.sin(t), 0))) for t in (0, 2.1, 4.2)]
    bm.faces.new(vs)
me = bpy.data.meshes.new("SnowFlakes"); bm.to_mesh(me); bm.free()
M_FLAKE = mat("flake", (1, 1, 1), rough=0.6, emit=((0.9, 0.95, 1.0), 0.8))
SNOW = bpy.data.objects.new("SnowField", me); C_ROAD.objects.link(SNOW); SNOW.data.materials.append(M_FLAKE)

# ================================================================== scan room (x=SX) + street + thermometer
M_SCANW = mat("scan_wall", (0.30, 0.12, 0.55), rough=0.6)
M_SCANF = tiles("scan_floor", (0.55, 0.6, 0.7), (0.6, 0.65, 0.75), scale=2.5, rough=0.3)
M_FRAME = mat("frame_white", (0.92, 0.92, 0.95), rough=0.35)
o = box("Scan_floor", (6.2, 6.2, 0.1), (SX, 0, -0.05), M_SCANF, bevel=0); to_col(o, C_SCAN)
o = box("Scan_back", (6.2, 0.12, 3.0), (SX, 2.96, 1.5), M_SCANW, bevel=0); to_col(o, C_SCAN)
o = box("Scan_westwall", (0.12, 6.2, 3.0), (SX - 3.06, 0, 1.5), M_SCANW, bevel=0); to_col(o, C_SCAN)
o = box("Scan_ceil", (6.2, 6.2, 0.1), (SX, 0, 3.05), mat("scan_ceil", (0.9, 0.9, 0.92), rough=0.7), bevel=0); to_col(o, C_SCAN)
# east wall x=SX+3 with an open window: opening y 0.7..2.3, z 0.95..2.25 (no glass)
WX0 = SX + 3.0
for nm, sz, lc in (("S", (0.16, 3.7, 3.0), (WX0, -1.15, 1.5)), ("N", (0.16, 0.6, 3.0), (WX0, 2.6, 1.5)),
                   ("Lo", (0.16, 1.6, 0.95), (WX0, 1.5, 0.475)), ("Hi", (0.16, 1.6, 0.75), (WX0, 1.5, 2.625))):
    o = box("Scan_east" + nm, sz, lc, M_SCANW, bevel=0); to_col(o, C_SCAN)
for nm, sz, lc in (("sill", (0.3, 1.7, 0.05), (WX0, 1.5, 0.95)), ("top", (0.2, 1.7, 0.05), (WX0, 1.5, 2.25)),
                   ("jL", (0.2, 0.05, 1.3), (WX0, 0.7, 1.6)), ("jR", (0.2, 0.05, 1.3), (WX0, 2.3, 1.6))):
    o = box("Scan_win" + nm, sz, lc, M_FRAME, bevel=0.005); to_col(o, C_SCAN)
# the lightbox with the two leg scans
o = box("Lightbox_case", (1.16, 0.08, 0.92), (SX - 0.4, 2.86, 1.62), mat("lb_case", (0.85, 0.86, 0.9), rough=0.3), bevel=0.01); to_col(o, C_SCAN)
SCANS = plane("Lightbox_scans", 1.0, 0.8, (SX - 0.4, 2.815, 1.62), img_mat("scans", os.path.join(TEX, "leg_scans.png"), emit=2.2), rot=(math.radians(90), 0, math.radians(180)))
to_col(SCANS, C_SCAN)
for k in range(3):   # a counter under the lightbox
    o = box("Scan_counter%d" % k, (0.9, 0.55, 0.9), (SX - 1.6 + 0.92 * k, 2.6, 0.45), mat("counter%d" % k, (0.9, 0.93, 0.96), rough=0.3), bevel=0.01); to_col(o, C_SCAN)
# level line that sweeps the scans (emissive bar, keyed in 02_animate)
LEVEL = box("Scan_levelline", (0.98, 0.006, 0.012), (SX - 0.4, 2.805, 2.02), mat("level_line", (0.2, 1, 0.4), emit=((0.2, 1.0, 0.4), 18.0)), bevel=0)
to_col(LEVEL, C_SCAN)
light("L_scan_key", 'AREA', (SX - 0.2, -0.5, 2.7), 380, (1.0, 0.95, 0.88), size=2.0, rot=(math.radians(35), 0, 0), coll=C_SCAN)
light("L_scan_lbfill", 'AREA', (SX - 0.4, 2.55, 1.6), 60, (0.9, 0.95, 1.0), size=0.9, rot=(math.radians(-90), 0, 0), coll=C_SCAN)
# street outside: asphalt, kerbs, slush, sunny
M_ASPH = noise_mat("asphalt", (0.16, 0.17, 0.2), (0.24, 0.25, 0.3), scale=30, rough=0.4, bump=0.1)
M_SLUSH = noise_mat("slush", (0.75, 0.8, 0.88), (0.95, 0.97, 1.0), scale=4, rough=0.3, bump=0.2)
M_PAVE = tiles("pavement", (0.62, 0.6, 0.58), (0.68, 0.66, 0.63), scale=3, rough=0.5)
o = box("Street_paveW", (3.4, 60, 0.16), (24.7, 0, 0.0), M_PAVE, bevel=0.01); to_col(o, C_SCAN)
o = box("Street_paveE", (2.0, 60, 0.16), (36.0 - 1.0, 0, 0.0), M_PAVE, bevel=0.01); to_col(o, C_SCAN)
random.seed(8)
for k in range(14):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(random.uniform(27.5, 34.5), random.uniform(-10, 25), 0.0))
    o = bpy.context.active_object; o.name = "Slush%d" % k; o.scale = (random.uniform(0.4, 1.2), random.uniform(0.6, 2.0), 0.05)
    o.data.materials.append(M_SLUSH); bpy.ops.object.shade_smooth(); to_col(o, C_SCAN)
o = box("Scan_outerwall", (0.3, 60, 9.0), (WX0 + 0.25, 0, 4.5), mat("hosp_ext", (0.93, 0.78, 0.6), rough=0.6), bevel=0)
bm = bmesh.new(); bm.from_mesh(o.data); bm.free()
# cut the window hole through the outer wall: rebuild it as 4 pieces instead
bpy.data.objects.remove(o)
for nm, sz, lc in (("S", (0.3, 29.3, 9.0), (WX0 + 0.25, 0.7 - 14.65, 4.5)), ("N", (0.3, 27.7, 9.0), (WX0 + 0.25, 2.3 + 13.85, 4.5)),
                   ("Lo", (0.3, 1.6, 0.95), (WX0 + 0.25, 1.5, 0.475)), ("Hi", (0.3, 1.6, 6.75), (WX0 + 0.25, 1.5, 2.25 + 3.375))):
    o = box("Hosp_ext" + nm, sz, lc, mat("hosp_ext", (0.93, 0.78, 0.6), rough=0.6), bevel=0); to_col(o, C_SCAN)
for k, yy in enumerate([y_ for y_ in range(-24, 28, 3) if not (-0.5 < y_ < 3.5)]):     # lit windows on the scan building facade
    for zz in (1.7, 4.4, 7.0):
        o = box("Hosp_win%02d_%d" % (k, int(zz)), (0.05, 1.3, 1.0), (WX0 + 0.42, yy, zz), mat("hosp_win", (0.95, 0.85, 0.6), emit=((1.0, 0.85, 0.55), 1.5)), bevel=0); to_col(o, C_SCAN)
light("L_street_sun", 'SUN', (30, 0, 20), 0.0, (1.0, 0.93, 0.82), rot=(math.radians(50), 0, math.radians(-70)), coll=C_SCAN)
# thermometer on a post at (27, 1.0): dial faces -x (toward the window)
THX, THY, THZ = 26.0, 1.0, 2.05
o = cyl("Thermo_post", 0.04, 2.0, (THX + 0.06, THY, 1.0), mat("post", (0.2, 0.22, 0.25), rough=0.4, metal=0.8)); to_col(o, C_SCAN)
o = cyl("Thermo_rim", 0.34, 0.08, (THX + 0.02, THY, THZ), mat("thermo_rim", (0.08, 0.3, 0.75), rough=0.25, metal=0.4),
        rot=(0, math.radians(90), 0), bevel=0.01); to_col(o, C_SCAN)
DIAL = plane("Thermo_dial", 0.6, 0.6, (THX - 0.025, THY, THZ), img_mat("thermo_dial", os.path.join(TEX, "thermo_dial.png"), rough=0.4, alpha=True),
             rot=(math.radians(90), 0, math.radians(-90)))
to_col(DIAL, C_SCAN)
NEEDLE_PV = bpy.data.objects.new("Thermo_needle_pivot", None); C_SCAN.objects.link(NEEDLE_PV)
NEEDLE_PV.location = (THX - 0.04, THY, THZ); NEEDLE_PV.rotation_euler = (math.radians(90), 0, math.radians(-90))
nd = box("Thermo_needle", (0.24, 0.018, 0.006), (0.1, 0, 0), mat("needle", (0.85, 0.05, 0.05), rough=0.3), bevel=0.003)
cap = cyl("Thermo_cap", 0.025, 0.012, (0, 0, 0.003), mat("cap", (0.1, 0.1, 0.1), rough=0.3))
for p_ in (nd, cap):
    p_.parent = NEEDLE_PV; to_col(p_, C_SCAN)
NEEDLE = bpy.data.objects.new("Thermo_needle_rot", None); C_SCAN.objects.link(NEEDLE); NEEDLE.parent = NEEDLE_PV
nd.parent = NEEDLE; cap.parent = NEEDLE

# ================================================================== garage (x=GX region, door face at x=36)
M_BRICK = tiles("garage_brick", (0.62, 0.24, 0.12), (0.7, 0.3, 0.16), scale=9, rough=0.6)
M_GFLOOR = noise_mat("garage_floor", (0.4, 0.42, 0.45), (0.5, 0.52, 0.55), scale=6, rough=0.45, bump=0.1)
M_RDOOR = stripes("rolldoor", (0.75, 0.78, 0.8), (0.6, 0.63, 0.66), scale=22)
o = box("Gar_floor", (7.0, 6.4, 0.1), (39.5, 0, -0.05), M_GFLOOR, bevel=0); to_col(o, C_GAR)
o = box("Gar_back", (0.2, 6.4, 3.2), (43.1, 0, 1.6), M_BRICK, bevel=0); to_col(o, C_GAR)
o = box("Gar_side_n", (7.0, 0.2, 3.2), (39.5, 3.3, 1.6), M_BRICK, bevel=0); to_col(o, C_GAR)
for nm, sz, lc in (("a", (7.0, 0.2, 1.1), (39.5, -3.3, 0.55)), ("b", (7.0, 0.2, 0.8), (39.5, -3.3, 2.8)),
                   ("c", (3.0, 0.2, 1.3), (37.5, -3.3, 1.75)), ("d", (2.8, 0.2, 1.3), (41.6, -3.3, 1.75))):
    o = box("Gar_side_s" + nm, sz, lc, M_BRICK, bevel=0); to_col(o, C_GAR)       # window opening x 39..40.2, z 1.1..2.4
M_GROOF = mat("gar_roof", (0.35, 0.3, 0.28), rough=0.7)
for nm, sz, lc in (("w", (2.85, 6.8, 0.15), (37.325, 0, 3.27)), ("e", (3.45, 6.8, 0.15), (41.375, 0, 3.27)),
                   ("n", (0.9, 2.95, 0.15), (39.2, 1.925, 3.27)), ("s", (0.9, 2.95, 0.15), (39.2, -1.925, 3.27))):
    o = box("Gar_roof" + nm, sz, lc, M_GROOF, bevel=0); to_col(o, C_GAR)
o = box("Gar_beam", (0.08, 0.9, 0.08), (39.2, 0, 3.22), M_GROOF, bevel=0.005); to_col(o, C_GAR)
for nm, sz, lc in (("n", (0.3, 1.7, 3.2), (36.0, 2.35, 1.6)), ("s", (0.3, 1.7, 3.2), (36.0, -2.35, 1.6)), ("h", (0.3, 3.0, 0.7), (36.0, 0, 2.85))):
    o = box("Gar_front" + nm, sz, lc, M_BRICK, bevel=0); to_col(o, C_GAR)        # door opening y -1.5..1.5, z 0..2.5
o = box("Gar_facade", (0.3, 10, 1.4), (36.0, 0, 3.9), mat("gar_facade", (0.9, 0.55, 0.15), rough=0.5), bevel=0); to_col(o, C_GAR)
RDOOR = box("Gar_rolldoor", (0.05, 3.0, 2.5), (35.95, 0, 1.25), M_RDOOR, bevel=0.005); to_col(RDOOR, C_GAR)
# window light cycling day/night (a keyed emission on the window pane outside) and the bulb
M_WINLIGHT = mat("gar_window_sky", (0.6, 0.8, 1.0), emit=((0.6, 0.8, 1.0), 3.0))
o = plane("Gar_window_sky", 1.2, 1.3, (39.6, -3.6, 1.75), M_WINLIGHT, rot=(math.radians(90), 0, 0)); to_col(o, C_GAR)
L_WIN = light("L_gar_window", 'AREA', (39.6, -3.0, 1.75), 300, (0.7, 0.85, 1.0), size=1.2, rot=(math.radians(-90), 0, 0), coll=C_GAR)
BULB = bpy.data.objects.new("Bulb", None); C_GAR.objects.link(BULB); BULB.location = (39.2, 0.0, 2.55)
o = cyl("Bulb_cord", 0.005, 0.62, (39.2, 0, 2.88), mat("cord", (0.05, 0.05, 0.05), rough=0.5)); to_col(o, C_GAR)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(39.2, 0, 2.53)); o = bpy.context.active_object; o.name = "Bulb_glass"
o.data.materials.append(mat("bulb_glow", (1, 0.9, 0.6), emit=((1.0, 0.85, 0.55), 40.0))); bpy.ops.object.shade_smooth(); to_col(o, C_GAR)
light("L_bulb", 'POINT', (39.2, 0, 2.4), 180, (1.0, 0.82, 0.55), size=0.05, coll=C_GAR)
light("L_gar_fill", 'AREA', (38.0, 0, 3.0), 250, (1.0, 0.9, 0.8), size=3.0, coll=C_GAR)
L_GDOOR = light("L_gar_doorlight", 'AREA', (35.6, 0, 1.3), 0.0, (1.0, 0.96, 0.9), size=2.5, rot=(0, math.radians(-90), 0), coll=C_GAR)
# stool (wood seat, steel legs), the cooler (CC-BY), clock (CC-BY, tick-only face), workbench, a parked bike = the same MOTO later
M_WOOD = noise_mat("wood", (0.45, 0.24, 0.1), (0.6, 0.35, 0.16), scale=14, rough=0.45, bump=0.1)
M_STEEL = mat("steel", (0.25, 0.27, 0.3), rough=0.35, metal=0.9)
STOOL = cyl("Stool_seat", 0.19, 0.04, (39.75, 0.0, 0.50), M_WOOD, bevel=0.008); to_col(STOOL, C_GAR)
for k in range(4):
    a_ = math.radians(45 + 90 * k)
    o = cyl("Stool_leg%d" % k, 0.014, 0.5, (39.75 + 0.14 * math.cos(a_), 0.14 * math.sin(a_), 0.24), M_STEEL); to_col(o, C_GAR)
    o.rotation_euler = (math.radians(6) * -math.sin(a_), math.radians(6) * math.cos(a_), 0)
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
for v in bm.verts: v.co = Vector((v.co.x * 0.46, v.co.y * 0.62, (v.co.z + 0.5) * 0.36))
top = [f_ for f_ in bm.faces if f_.normal.z > 0.9]; bmesh.ops.delete(bm, geom=top, context='FACES')
me = bpy.data.meshes.new("Cooler"); bm.to_mesh(me); bm.free()
COOLER = bpy.data.objects.new("Cooler", me); C_GAR.objects.link(COOLER); COOLER.location = (39.05, 0.0, 0.0)
sol = COOLER.modifiers.new("solid", 'SOLIDIFY'); sol.thickness = 0.035; sol.offset = -1.0; sol.material_offset = 1
bv = COOLER.modifiers.new("bev", 'BEVEL'); bv.width = 0.012; bv.segments = 3; bv.limit_method = 'ANGLE'
me.materials.append(mat("cooler_blue", (0.02, 0.18, 0.85), rough=0.3, coat=0.4)); me.materials.append(mat("cooler_white", (0.92, 0.95, 1.0), rough=0.4))
for p_ in me.polygons: p_.use_smooth = False
M_DRYICE = noise_mat("dryice", (0.85, 0.92, 1.0), (1.0, 1.0, 1.0), scale=25, rough=0.2, bump=0.3)
random.seed(4)
for k in range(26):
    o = box("Cooler_ice%02d" % k, (random.uniform(0.06, 0.1), random.uniform(0.06, 0.1), random.uniform(0.04, 0.07)),
            (39.05 + random.uniform(-0.17, 0.17), random.uniform(-0.26, 0.26), random.uniform(0.04, 0.2)), M_DRYICE, bevel=0.008,
            rot=(random.uniform(-0.4, 0.4), random.uniform(-0.4, 0.4), random.uniform(0, 3)))
    to_col(o, C_GAR)
BENCH = box("Gar_bench", (0.7, 2.4, 0.9), (42.6, -1.4, 0.45), M_WOOD, bevel=0.01); to_col(BENCH, C_GAR)
CLOCK = imp(os.path.join(GLB, "clock.glb"), "Clock_body", 0.42); to_col(CLOCK, C_GAR)
CLOCK.rotation_euler = (0, 0, math.radians(90)); CLOCK.location = (42.98, 0.0, 2.05)
bpy.context.view_layer.update()
cf = plane("Clock_face", 0.33, 0.33, (42.93, 0.0, 2.05 + CLOCK.dimensions.z / 2), img_mat("clock_face", os.path.join(TEX, "clock_face.png"), rough=0.5),
           rot=(math.radians(90), 0, math.radians(-90))); to_col(cf, C_GAR)
CLOCK_C = Vector((42.915, 0.0, 2.05 + CLOCK.dimensions.z / 2))
HANDS = {}
for nm, L_, w_ in (("hour", 0.09, 0.014), ("min", 0.14, 0.009)):
    pv = bpy.data.objects.new("Clock_%s_pivot" % nm, None); C_GAR.objects.link(pv); pv.location = CLOCK_C + Vector((-0.004 if nm == "min" else 0, 0, 0))
    pv.rotation_euler = (0, math.radians(-90), 0)   # local z points -x (out of the face)
    h = box("Clock_%s" % nm, (w_, L_, 0.004), (0, L_ / 2 - 0.01, 0), mat("clockhand", (0.05, 0.05, 0.06), rough=0.3), bevel=0); h.parent = pv
    to_col(h, C_GAR); HANDS[nm] = pv
print("CLOCK centre", CLOCK_C)
# shelves and a cardboard box with the logo (third placement, optional)
o = box("Gar_shelf", (0.4, 1.6, 0.04), (42.8, 1.8, 1.4), M_WOOD, bevel=0.005); to_col(o, C_GAR)
for k in range(3):
    o = box("Gar_can%d" % k, (0.18, 0.18, 0.26), (42.75, 1.3 + 0.35 * k, 1.55), mat("can%d" % k, ((0.1, 0.4, 0.9), (0.9, 0.5, 0.1), (0.2, 0.7, 0.3))[k], rough=0.35), bevel=0.02)
    to_col(o, C_GAR)
TOOLB = box("Gar_toolbox", (0.3, 0.55, 0.25), (42.6, -2.1, 1.03), mat("toolbox", (0.85, 0.08, 0.05), rough=0.3), bevel=0.01); to_col(TOOLB, C_GAR)

# ================================================================== dream props (the dream plays in the office)
M_GOLDBG = stripes("gold_bg", (1.0, 0.62, 0.08), (0.85, 0.45, 0.04), scale=30)
M_GOLDBG.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.8
M_GOLDBG.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.3
# banknotes: one mesh per note (slightly bent), many linked duplicates; piles of stacks
M_NOTE = img_mat("banknote", os.path.join(TEX, "banknote.png"), rough=0.6)
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=6, y_segments=2, size=0.5)
for v in bm.verts:
    v.co.x *= 0.156; v.co.y *= 0.066; v.co.z = 0.012 * math.sin(v.co.x / 0.078 * 1.4)
me = bpy.data.meshes.new("note"); bm.to_mesh(me); bm.free()
uvl = me.uv_layers.new()
for poly in me.polygons:
    for li in poly.loop_indices:
        co = me.vertices[me.loops[li].vertex_index].co; uvl.data[li].uv = (co.x / 0.156 + 0.5, co.y / 0.066 + 0.5)
me.materials.append(M_NOTE); me.use_fake_user = True
so_ = None
NOTE_ME = me
# ================================================================== office (x=OX)
M_OWALL = mat("office_wall", (0.03, 0.38, 0.42), rough=0.6)
M_OFLOOR = noise_mat("office_floor", (0.4, 0.2, 0.1), (0.5, 0.27, 0.14), scale=10, rough=0.35, bump=0.08)
o = box("Off_floor", (8, 8, 0.1), (OX, 0, -0.05), M_OFLOOR, bevel=0); to_col(o, C_OFF)
o = box("Off_back", (8, 0.15, 3.2), (OX, 2.9, 1.6), M_OWALL, bevel=0); to_col(o, C_OFF)
o = box("Off_south", (8, 0.15, 3.2), (OX, -3.3, 1.6), M_OWALL, bevel=0); to_col(o, C_OFF)
for nm, sz, lc in (("a", (0.15, 3.2, 3.2), (OX - 3.3, -2.4, 1.6)), ("b", (0.15, 3.2, 3.2), (OX - 3.3, 2.4, 1.6)),
                   ("c", (0.15, 1.6, 1.0), (OX - 3.3, 0, 0.5)), ("d", (0.15, 1.6, 0.8), (OX - 3.3, 0, 2.8))):
    o = box("Off_west" + nm, sz, lc, M_OWALL, bevel=0); to_col(o, C_OFF)        # window opening y -0.8..0.8, z 1.0..2.4
for nm, sz, lc in (("a", (0.3, 3.4, 4.0), (OX - 3.55, -2.5, 2.0)), ("b", (0.3, 3.4, 4.0), (OX - 3.55, 2.5, 2.0)),
                   ("c", (0.3, 1.6, 1.0), (OX - 3.55, 0, 0.5)), ("d", (0.3, 1.6, 1.6), (OX - 3.55, 0, 3.2))):
    o = box("Off_facade" + nm, sz, lc, mat("off_facade", (0.25, 0.4, 0.75), rough=0.5), bevel=0); to_col(o, C_OFF)
o = box("Off_east", (0.15, 8, 3.2), (OX + 3.3, 0, 1.6), M_OWALL, bevel=0); to_col(o, C_OFF)
o = box("Off_ceil", (8, 8, 0.1), (OX, 0, 3.25), mat("off_ceil", (0.92, 0.92, 0.9), rough=0.7), bevel=0); to_col(o, C_OFF)
OLAMP = box("Off_lamp", (1.0, 0.5, 0.03), (OX, 0.3, 3.18), mat("off_lamp", (1, 1, 1), emit=((1.0, 0.97, 0.9), 25.0)), bevel=0); to_col(OLAMP, C_OFF)
o = box("Off_window", (1.6, 0.04, 1.3), (OX + 1.6, 2.82, 1.7), mat("off_win", (0.6, 0.85, 1.0), emit=((0.55, 0.8, 1.0), 2.5)), bevel=0); to_col(o, C_OFF)
o = box("Off_plant_pot", (0.35, 0.35, 0.45), (OX - 1.9, 2.4, 0.225), mat("pot", (0.85, 0.35, 0.15), rough=0.4), bevel=0.03); to_col(o, C_OFF)
for k in range(9):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.18, location=(OX - 1.9 + random.uniform(-0.15, 0.15), 2.4 + random.uniform(-0.15, 0.15), 0.6 + 0.12 * k))
    o = bpy.context.active_object; o.name = "Off_leaf%d" % k; o.scale = (1, 0.35, 1.4); o.rotation_euler = (random.uniform(-0.5, 0.5), 0, random.uniform(0, 6.28))
    o.data.materials.append(mat("leaf", (0.1, 0.55, 0.15), rough=0.4)); bpy.ops.object.shade_smooth(); to_col(o, C_OFF)
DESK = imp(os.path.join(GLB, "desk.glb"), "Desk", 1.5, 0); to_col(DESK, C_OFF)
DESK.location = (OX, 0.55, 0); DESK.rotation_euler = (0, 0, math.radians(180))
soften(DESK)
bpy.context.view_layer.update()
dv = [DESK.matrix_world @ v.co for v in DESK.data.vertices]
DESK_TOP = max(v.z for v in dv)
print("DESK top", round(DESK_TOP, 3), "dims", [round(x, 3) for x in DESK.dimensions])
DESK["top"] = DESK_TOP
M_BLOT = mat("blotter", (0.08, 0.12, 0.35), rough=0.7)
o = box("Desk_blotter", (0.7, 0.45, 0.004), (OX, 0.45, DESK_TOP + 0.002), M_BLOT, bevel=0); to_col(o, C_OFF)
CHEQUE = plane("Cheque", 0.21, 0.09, (OX + 0.08, 0.74, DESK_TOP + 0.0055), img_mat("cheque", os.path.join(TEX, "cheque.png"), rough=0.5)); to_col(CHEQUE, C_PROP)
FRAUD = plane("Cheque_fraud", 0.16, 0.075, (OX + 0.07, 0.74, DESK_TOP + 0.0062), img_mat("fraud", os.path.join(TEX, "fraud_stamp.png"), rough=0.5, alpha=True))
to_col(FRAUD, C_PROP); mw = FRAUD.matrix_world.copy(); FRAUD.parent = CHEQUE; FRAUD.matrix_world = mw
FRAUD_MAT = FRAUD.data.materials[0]
STAMP = imp(os.path.join(GLB, "stamp.glb"), "Stamp", 0.12, 2); to_col(STAMP, C_PROP); soften(STAMP)
STAMP.location = (OX - 0.10, 0.73, DESK_TOP)
INKPAD = box("Desk_inkpad", (0.12, 0.08, 0.015), (OX - 0.26, 0.90, DESK_TOP + 0.0075), mat("inkpad", (0.75, 0.05, 0.05), rough=0.5), bevel=0.003); to_col(INKPAD, C_OFF)
# mug with the logo (white mug, dark logo) on the agent's side, logo facing -y (toward Rick and the camera)
MUG = cyl("Mug", 0.045, 0.1, (OX + 0.45, 0.62, DESK_TOP + 0.05), mat("mug", (0.96, 0.96, 0.97), rough=0.2), verts=48, bevel=0.004); to_col(MUG, C_OFF)
bpy.ops.mesh.primitive_torus_add(major_radius=0.03, minor_radius=0.008, location=(OX + 0.45 + 0.05, 0.62, DESK_TOP + 0.05), rotation=(math.radians(90), 0, 0))
o = bpy.context.active_object; o.name = "Mug_handle"; o.data.materials.append(MUG.data.materials[0]); to_col(o, C_OFF)
lg = logo_decal("Logo_mug", LOGO_D, 0.075, (OX + 0.45, 0.62 - 0.0465, DESK_TOP + 0.05), (math.radians(90), 0, 0))
sw = lg.modifiers.new("wrap", 'SHRINKWRAP'); sw.target = MUG; sw.offset = 0.0012
sd = lg.modifiers.new("sd", 'SUBSURF'); sd.subdivision_type = 'SIMPLE'; sd.levels = 3; sd.render_levels = 3; lg.modifiers.move(1, 0)
to_col(lg, C_OFF)
for k in range(3):
    o = cyl("Pen%d" % k, 0.005, 0.14, (OX + 0.25 + 0.03 * k, 0.35, DESK_TOP + 0.005), mat("pen%d" % k, ((0.1, 0.2, 0.8), (0.8, 0.1, 0.1), (0.1, 0.1, 0.1))[k], rough=0.3),
            rot=(0, math.radians(90), math.radians(20 + 10 * k)))
    to_col(o, C_OFF)
CHAIR = box("Off_chair_seat", (0.5, 0.5, 0.08), (OX, 1.25, 0.48), mat("chair", (0.12, 0.12, 0.15), rough=0.5), bevel=0.03); to_col(CHAIR, C_OFF)
o = box("Off_chair_back", (0.48, 0.08, 0.6), (OX, 1.52, 0.85), CHAIR.data.materials[0], bevel=0.03); to_col(o, C_OFF)
o = cyl("Off_chair_post", 0.03, 0.42, (OX, 1.25, 0.23), M_STEEL); to_col(o, C_OFF)
light("L_off_key", 'AREA', (OX - 1.2, -1.8, 2.6), 450, (1.0, 0.95, 0.88), size=2.0, rot=(math.radians(45), 0, math.radians(-30)), coll=C_OFF)
light("L_off_fill", 'AREA', (OX + 1.5, 1.0, 2.6), 250, (0.9, 0.95, 1.0), size=2.0, rot=(math.radians(40), 0, math.radians(120)), coll=C_OFF)
light("L_off_top", 'AREA', (OX, 0.3, 3.1), 350, (1.0, 0.97, 0.92), size=1.2, coll=C_OFF)
# gold dream drapes lining the office walls (they sink into the floor in B7), never across the window
k = 0
for wall, (cx, cy, rz, span) in {"n": (OX, 2.78, 0, 6.4), "e": (OX + 3.18, 0.0, 90, 5.6), "s": (OX, -2.9, 0, 6.4)}.items():
    n_ = int(span / 1.05)
    for i in range(n_):
        u = (i + 0.5) / n_ - 0.5
        loc = (cx + u * span, cy, 1.6) if rz == 0 else (cx, cy + u * span, 1.6)
        o = box("OffGold%02d" % k, (1.05, 0.06, 3.2), loc, M_GOLDBG, bevel=0, rot=(0, 0, math.radians(rz))); to_col(o, C_OFF); k += 1
for i, yy in enumerate((-2.0, 2.0)):
    o = box("OffGold%02d" % k, (1.6, 0.06, 3.2), (OX - 3.12, yy, 1.6), M_GOLDBG, bevel=0, rot=(0, 0, math.radians(90))); to_col(o, C_OFF); k += 1
N_GOLD = k
# wheelchair (CC-BY)
WCH = imp(os.path.join(GLB, "wheelchair.glb"), "Wheelchair", 0.92, 2); to_col(WCH, C_PROP); soften(WCH)
WCH.location = (OX, -0.42, 0)
bpy.context.view_layer.update()
print("WHEELCHAIR dims", [round(x, 3) for x in WCH.dimensions])

for c_, d_ in ((C_SCAN, TOWN), (C_GAR, TOWN), (C_OFF, OFFM)):
    for o in c_.objects:
        if o.parent is None: o.location = o.location + d_
for nm in ("Desk", "Cheque", "Stamp", "Wheelchair"):
    O_ = bpy.data.objects[nm]; O_.location = O_.location + OFFM
for o in bpy.data.objects:
    if o.name.startswith("Off_chair"): pass
sc["N_GOLD"] = N_GOLD
# ================================================================== render settings (fast, zero-error)
sc.render.engine = 'CYCLES'
cy = sc.cycles
cy.device = 'CPU'; cy.samples = 24; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.06
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 12
cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = True
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = "//render/InsuranceLegs_v002_####.png"
sc.render.use_motion_blur = False
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("BUILD_DONE", OUT)
