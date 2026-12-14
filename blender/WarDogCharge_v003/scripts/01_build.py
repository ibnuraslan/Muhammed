"""WarDogCharge v003 stage A: the set, props, the dog (+ harness), six MPFB soldiers.
blender -b --python 01_build.py -- <assets_dir> <polyhaven_dir> <out.blend>
assets_dir holds the CC-BY GLBs (credits.jsonl) and dog_prep.blend (00_dog_prep.py)."""
import bpy, bmesh, sys, math, random, os, json
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); PKG = os.path.dirname(HERE)
exec(open(os.path.join(HERE, "lib_build.py")).read())
exec(open(os.path.join(HERE, "layout.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
AS, PH, OUT = a[0], a[1], a[2]
random.seed(8)
for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 60; sc.frame_start, sc.frame_end = 1, END
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920

def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_SET, C_CHR, C_FX = col("SET"), col("CHARACTERS"), col("FX")
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)
    for ch in o.children:
        if ch.type in ('MESH', 'CURVE', 'EMPTY'): to_col(ch, c)

def flat_mat(o, m):
    o.data.materials.clear(); o.data.materials.append(m)

def recolor(m, colr, contrast=1.0, keep_tex=True):
    """texture luminance x a saturated colour (keeps fabric detail, kills prints/logos)"""
    nt = m.node_tree; p = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    tex = [n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image and n.outputs['Color'].links and
           any(l.to_socket == p.inputs['Base Color'] or l.to_node.type != 'BSDF_PRINCIPLED' for l in n.outputs['Color'].links)]
    tex = [t for t in tex if 'normal' not in t.image.name.lower() and 'nor' not in t.image.name.lower()]
    for l in list(p.inputs['Base Color'].links): nt.links.remove(l)
    if tex and keep_tex:
        bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(tex[0].outputs['Color'], bw.inputs[0])
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 0.8
        mr.inputs["To Min"].default_value = 1 - 0.35 * contrast; mr.inputs["To Max"].default_value = 1.12
        nt.links.new(bw.outputs[0], mr.inputs["Value"])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        mx.inputs['A'].default_value = (*colr, 1); nt.links.new(mr.outputs[0], mx.inputs['B'])
        nt.links.new(mx.outputs['Result'], p.inputs['Base Color'])
    else:
        p.inputs['Base Color'].default_value = (*colr, 1)
    if not p.inputs["Roughness"].is_linked: p.inputs["Roughness"].default_value = 0.7
    for n in nt.nodes:
        if n.type == 'NORMAL_MAP': n.inputs["Strength"].default_value = 0.4

def glb(name, path, target=None, axis=None, keep=None):
    o = imp(path, name, target, axis, keep)
    return o

# ================================================================== world: saturated sky gradient (camera) + soft sky light
W = bpy.data.worlds.new("World_Sky"); sc.world = W; W.use_nodes = True; nt = W.node_tree; N = nt.nodes; L = nt.links
bg = N["Background"]; out = N["World Output"]
tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])
ramp = N.new("ShaderNodeValToRGB"); L.new(sep.outputs["Z"], ramp.inputs[0])
ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.40, 0.70, 1.0, 1)
ramp.color_ramp.elements[1].position = 0.55; ramp.color_ramp.elements[1].color = (0.04, 0.26, 0.90, 1)
lp = N.new("ShaderNodeLightPath"); bg2 = N.new("ShaderNodeBackground"); bg2.inputs[0].default_value = (0.60, 0.74, 1.0, 1); bg2.inputs[1].default_value = 1.25
bgc = N.new("ShaderNodeBackground"); L.new(ramp.outputs[0], bgc.inputs[0]); bgc.inputs[1].default_value = 1.0
mx = N.new("ShaderNodeMixShader"); L.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); L.new(bg2.outputs[0], mx.inputs[1]); L.new(bgc.outputs[0], mx.inputs[2])
L.new(mx.outputs[0], out.inputs[0])
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(48), math.radians(8), math.radians(152)))
SUN = bpy.context.active_object; SUN.name = "Sun"; SUN.data.energy = 4.2; SUN.data.angle = math.radians(3)
SUN.data.color = (1.0, 0.90, 0.74); to_col(SUN, C_SET)
# QUALITY BAR: a strong cool rim/back light opposite the warm key (+ the blue sky fill)
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(72), math.radians(-6), math.radians(152 + 180)))
RIM = bpy.context.active_object; RIM.name = "Sun_Rim"; RIM.data.energy = 2.6; RIM.data.angle = math.radians(4)
RIM.data.color = (0.80, 0.90, 1.0); to_col(RIM, C_SET)

# ================================================================== ground (flat walkable field, z = 0) + far hills
bpy.ops.mesh.primitive_plane_add(size=600, location=(0, -20, 0)); G = bpy.context.active_object; G.name = "Ground"
def ground_mat():
    m = bpy.data.materials.new("M_Ground"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N["Principled BSDF"]; p.inputs["Roughness"].default_value = 0.9
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.22, 0.22, 0.22)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    def img(path, nonc=False):
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path)
        if nonc: t.image.colorspace_settings.name = 'Non-Color'
        L.new(mp.outputs["Vector"], t.inputs["Vector"]); return t
    gr = img(PH + "/aerial_grass_rock/textures/aerial_grass_rock_diff_1k.jpg")
    mu = img(PH + "/brown_mud_leaves_01/textures/brown_mud_leaves_01_diff_1k.jpg")
    hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.6; hs.inputs["Value"].default_value = 1.5
    L.new(gr.outputs["Color"], hs.inputs["Color"])
    gm = N.new("ShaderNodeMix"); gm.data_type = 'RGBA'; gm.blend_type = 'MULTIPLY'; gm.inputs["Factor"].default_value = 0.7
    gm.inputs["B"].default_value = (0.75, 1.15, 0.35, 1); L.new(hs.outputs["Color"], gm.inputs["A"])
    hm = N.new("ShaderNodeHueSaturation"); hm.inputs["Saturation"].default_value = 1.5; hm.inputs["Value"].default_value = 1.7
    L.new(mu.outputs["Color"], hm.inputs["Color"])
    mm = N.new("ShaderNodeMix"); mm.data_type = 'RGBA'; mm.blend_type = 'MULTIPLY'; mm.inputs["Factor"].default_value = 0.8
    mm.inputs["B"].default_value = (1.25, 0.85, 0.5, 1); L.new(hm.outputs["Color"], mm.inputs["A"])
    # churned dirt: along the charge corridor, around the nest and craters; grass elsewhere
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.35; nz.inputs["Detail"].default_value = 5
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0])
    def mth(op, a_, b_=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a_, b_)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    # object space of the plane: origin at (0,-20); corridor |x| < 9 for y in (-78, 2) world
    ax = mth('ABSOLUTE', sp.outputs["X"])
    corr = mth('SUBTRACT', 1.0, mth('DIVIDE', ax, 9.0))
    yin = mth('MINIMUM', mth('SUBTRACT', sp.outputs["Y"], -58.0), mth('SUBTRACT', 23.0, sp.outputs["Y"]))
    corr = mth('MINIMUM', corr, mth('DIVIDE', yin, 4.0))
    f = mth('ADD', corr, mth('MULTIPLY', mth('SUBTRACT', nz.outputs["Fac"], 0.5), 2.2))
    mr = N.new("ShaderNodeMapRange"); L.new(f, mr.inputs["Value"]); mr.inputs["From Min"].default_value = 0.25; mr.inputs["From Max"].default_value = 0.6
    mix = N.new("ShaderNodeMix"); mix.data_type = 'RGBA'; L.new(mr.outputs["Result"], mix.inputs["Factor"])
    L.new(gm.outputs["Result"], mix.inputs["A"]); L.new(mm.outputs["Result"], mix.inputs["B"])
    L.new(mix.outputs["Result"], p.inputs["Base Color"])
    nm = img(PH + "/brown_mud_leaves_01/textures/brown_mud_leaves_01_nor_gl_1k.exr", True)
    nmap = N.new("ShaderNodeNormalMap"); nmap.inputs["Strength"].default_value = 0.35
    L.new(nm.outputs["Color"], nmap.inputs["Color"]); L.new(nmap.outputs["Normal"], p.inputs["Normal"])
    return m
flat_mat(G, ground_mat()); to_col(G, C_SET)
# far hills: a ring of soft green rises 140-220 m away (never in the walk zone)
M_HILL = mat("M_Hill", (0.16, 0.42, 0.08), rough=0.9)
for i in range(16):
    th = 2 * math.pi * i / 16 + random.uniform(-0.1, 0.1); r = random.uniform(150, 210)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1, location=(r * math.cos(th), -20 + r * math.sin(th), -6))
    h = bpy.context.active_object; h.name = "Hill_%d" % i
    h.scale = (random.uniform(45, 80), random.uniform(25, 40), random.uniform(14, 28)); h.rotation_euler.z = th + math.pi / 2
    bpy.ops.object.shade_smooth(); flat_mat(h, M_HILL); to_col(h, C_SET)

# ================================================================== sandbags
BAGSRC = glb("BagSrc", AS + "/sandbags.glb")
bpy.ops.object.select_all(action='DESELECT'); BAGSRC.select_set(True); bpy.context.view_layer.objects.active = BAGSRC
bpy.ops.mesh.separate(type='LOOSE')
parts = [o for o in bpy.data.objects if o.name.startswith("BagSrc")]
# the first flat-lying pair (128 + 96 faces) is one bag (outer skin + inner)
parts.sort(key=lambda o: o.name)
keep = [o for o in parts if o.name in ("BagSrc", "BagSrc.001")]
for o in parts:
    if o not in keep: bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT')
for o in keep: o.select_set(True)
bpy.context.view_layer.objects.active = keep[0]; bpy.ops.object.join()
BAG = bpy.context.active_object; BAG.name = "Bag_mesh"
me = BAG.data
vs = [v.co.copy() for v in me.vertices]
mn = Vector([min(v[i] for v in vs) for i in range(3)]); mxv = Vector([max(v[i] for v in vs) for i in range(3)])
me.transform(Matrix.Translation(-Vector(((mn.x + mxv.x) / 2, (mn.y + mxv.y) / 2, mn.z))))
d = mxv - mn
if d.y > d.x: me.transform(Matrix.Rotation(math.pi / 2, 4, 'Z')); d = Vector((d.y, d.x, d.z))
me.transform(Matrix.Diagonal((0.62 / d.x, 0.36 / d.y, 0.17 / d.z, 1)))
for p in me.polygons: p.use_smooth = True
for m in me.materials: recolor(m, (0.78, 0.60, 0.36), contrast=1.2)
BAG_MESH = me
bpy.data.objects.remove(BAG, do_unlink=True)
BAGS = []
def bag(name, loc, yaw, tilt=0.0, sx=1.0):
    o = bpy.data.objects.new(name, BAG_MESH); C_SET.objects.link(o)
    o.location = loc; o.rotation_euler = (random.uniform(-0.04, 0.04) + tilt, random.uniform(-0.04, 0.04), yaw)
    s = random.uniform(0.94, 1.06); o.scale = (s * sx, random.uniform(0.95, 1.05), random.uniform(0.92, 1.05))
    BAGS.append(o); return o
ROW_H = 0.155
def wall_line(p0, p1, rows, name, skip=None):
    p0, p1 = Vector(p0), Vector(p1); Ln = (p1 - p0).length; dirv = (p1 - p0).normalized(); yaw = math.atan2(dirv.y, dirv.x)
    n = max(1, int(Ln / 0.58))
    for r in range(rows):
        off = 0.29 if r % 2 else 0.0
        for k in range(n):
            t = (k * 0.58 + off + 0.29) / Ln
            if t > 1.0: continue
            p = p0.lerp(p1, t)
            if skip and skip(p, r): continue
            bag("%s_%d_%d" % (name, r, k), (p.x, p.y, r * ROW_H), yaw + random.uniform(-0.06, 0.06))
def wall_arc(c, rad, a0, a1, rows_fn, name, skip=None):
    c = Vector(c); arc = rad * abs(a1 - a0); n = int(arc / 0.56)
    for k in range(n + 1):
        for r in range(rows_fn(a0 + (a1 - a0) * k / n)):
            off = 0.5 if r % 2 else 0.0
            u = (k + off) / n
            if u > 1.0: continue
            ang = a0 + (a1 - a0) * u
            if skip and skip(ang, r): continue
            p = c + Vector((math.cos(ang) * rad, math.sin(ang) * rad, 0))
            bag("%s_%d_%d" % (name, r, k), (p.x, p.y, r * ROW_H), ang + math.pi / 2 + random.uniform(-0.05, 0.05))
# our parapet (we see its far side at frame 1): 5 rows (0.78 m), x -6..6 at y = PARA_Y
wall_line((-6, PARA_Y, 0), (6, PARA_Y, 0), 5, "Para")
wall_line((-6, PARA_Y + 0.38, 0), (6, PARA_Y + 0.38, 0), 3, "ParaB")
# the nest: horseshoe, front (toward +Y, our line) 8 rows with a firing slot, back opening at -Y
NC = Vector(NEST)
def nest_rows(ang):
    fr = math.cos(ang - math.pi / 2)           # 1 at the front (+Y), -1 at the back
    return int(round(5 + 3 * max(0.0, fr))) if fr > -0.2 else 5
SLOT = (math.pi / 2 - SLOT_HALF, math.pi / 2 + SLOT_HALF)
def nest_skip(ang, r):
    return SLOT[0] < ang < SLOT[1] and SLOT_ROWS[0] <= r <= SLOT_ROWS[1]
wall_arc(NC, NEST_R, math.radians(-62), math.radians(242), nest_rows, "Nest", nest_skip)
# the lintel: a weathered plank across the slot top carries the bags above it
M_WOOD = mat("M_Wood", (0.42, 0.24, 0.10), rough=0.7)
zt = (SLOT_ROWS[1] + 1) * ROW_H
pl = box("Nest_lintel", (2 * NEST_R * math.sin(SLOT_HALF) + 0.7, 0.42, 0.06), (NC.x, NC.y + NEST_R * math.cos(SLOT_HALF) + 0.02, zt - 0.03), M_WOOD, bevel=0.01)
to_col(pl, C_SET)
# gun platform: two bags inside, under the tripod
for k, dx in enumerate((-0.33, 0.33)):
    bag("GunStep_%d" % k, (NC.x + GUN_XY[0] + dx, NC.y + GUN_XY[1] - 0.15, 0.0), 0.0)
# floor of the nest: a dug dirt disc a little darker (decal, 2 mm above ground)
M_PIT = mat("M_Pit", (0.36, 0.20, 0.09), rough=0.95)
bpy.ops.mesh.primitive_circle_add(vertices=40, radius=NEST_R - 0.2, fill_type='NGON', location=(NC.x, NC.y, 0.002))
pit = bpy.context.active_object; pit.name = "Nest_floor"; flat_mat(pit, M_PIT); to_col(pit, C_SET)

# ================================================================== the machine gun (one, CC-BY) on its tripod
MG = glb("MG", AS + "/mg.glb")                   # barrel along +X, tripod rear at -X, real metres
MG.data.transform(Matrix.Rotation(math.pi / 2, 4, 'Z'))   # barrel -> +Y (toward our line)
for m in MG.data.materials:
    p = m.node_tree.nodes.get("Principled BSDF")
    if p: p.inputs["Roughness"].default_value = 0.45
MG.location = (NC.x + GUN_XY[0], NC.y + GUN_XY[1], 0.17); to_col(MG, C_SET); bpy.context.view_layer.update()
vs = [MG.matrix_world @ v.co for v in MG.data.vertices]
MUZZLE = Vector((NC.x + GUN_XY[0], max(v.y for v in vs), 0))
bar = [v for v in vs if v.y > MUZZLE.y - 0.08]; MUZZLE.z = sum(v.z for v in bar) / len(bar)
MUZZLE.x = sum(v.x for v in bar) / len(bar)
print("MUZZLE", tuple(round(x, 3) for x in MUZZLE))
e = bpy.data.objects.new("MG_muzzle", None); e.location = MUZZLE; C_SET.objects.link(e)

# ================================================================== no-man's land dressing (off the dog's line)
HH = glb("HedgeSrc", AS + "/hedgehog.glb", 1.5, 2)
for m in HH.data.materials: recolor(m, (0.45, 0.22, 0.12), 1.0)
HH.hide_render = HH.hide_viewport = True
for i, (x, y, yaw) in enumerate(HEDGEHOGS):
    o = bpy.data.objects.new("Hedgehog_%d" % i, HH.data); C_SET.objects.link(o); o.location = (x, y, 0); o.rotation_euler.z = yaw
bpy.data.objects.remove(HH, do_unlink=True)
WI = glb("WireSrc", AS + "/wire.glb", 3.0, 0)
for m in WI.data.materials: recolor(m, (0.40, 0.32, 0.26), 0.5, keep_tex=False)
for i, (x, y, yaw) in enumerate(WIRES):
    o = bpy.data.objects.new("Wire_%d" % i, WI.data); C_SET.objects.link(o); o.location = (x, y, 0); o.rotation_euler.z = yaw
bpy.data.objects.remove(WI, do_unlink=True)
# craters: a dark dished disc + a raised lumpy rim
M_CR = mat("M_Crater", (0.30, 0.17, 0.08), rough=0.95)
for i, (x, y, r) in enumerate(CRATERS):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=r * 0.22, major_segments=28, minor_segments=8, location=(x, y, -r * 0.08))
    t = bpy.context.active_object; t.name = "CraterRim_%d" % i; t.scale.z = 0.55
    dm = t.modifiers.new("lumps", 'DISPLACE'); tx = bpy.data.textures.new("crt%d" % i, 'CLOUDS'); tx.noise_scale = 0.25; dm.texture = tx; dm.strength = 0.12
    bpy.ops.object.shade_smooth(); flat_mat(t, M_CR); to_col(t, C_SET)
    bpy.ops.mesh.primitive_circle_add(vertices=32, radius=r, fill_type='NGON', location=(x, y, 0.003))
    dd = bpy.context.active_object; dd.name = "CraterFloor_%d" % i; flat_mat(dd, M_PIT); to_col(dd, C_SET)
# grass clumps (Poly Haven CC0), scattered away from every action zone
with bpy.data.libraries.load(PH + "/grass_medium_01/grass_medium_01_1k.blend", link=False) as (src, dst):
    dst.objects = [n for n in src.objects]
GRS = [o for o in dst.objects if o and o.type == 'MESH']
for o in GRS:
    o.hide_render = o.hide_viewport = True
    for m in o.data.materials:
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                n.inputs["Base Color"].default_value = (0.2, 0.5, 0.05, 1)
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image and "diff" in n.image.name: tint(m, (1.25, 1.35, 0.7))
for lib in list(bpy.data.libraries): bpy.data.libraries.remove(lib)
def clear_zone(x, y):
    if abs(x) < 4.5 and -79 < y < 3.5: return False
    if (Vector((x, y)) - Vector(NEST[:2])).length < 7: return False
    if (Vector((x, y)) - Vector(CEREMONY[:2])).length < 9: return False
    return True
ng = 0
for i in range(2400):
    x = random.uniform(-40, 40); y = random.uniform(-110, 25)
    if i % 3 == 0: x = CEREMONY[0] + random.uniform(-30, 30); y = CEREMONY[1] + random.uniform(-30, 30)
    if not clear_zone(x, y): continue
    src_ = random.choice(GRS)
    o = bpy.data.objects.new("Grass_%d" % ng, src_.data); C_SET.objects.link(o)
    o.location = (x, y, 0); o.rotation_euler.z = random.uniform(0, 6.28); s = random.uniform(0.8, 1.5); o.scale = (s, s, s); ng += 1
print("GRASS", ng)
for o in GRS: bpy.data.objects.remove(o, do_unlink=True)

# ================================================================== the logo crate (our parapet) and the ceremony banner
LOGO_W = bpy.data.images.load(os.path.join(PKG, "..", "assets", "brand", "DaKrasFilms_logo_white.png")); LOGO_W.name = "logo_white"
LOGO_D = bpy.data.images.load(os.path.join(PKG, "..", "assets", "brand", "DaKrasFilms_logo_dark.png")); LOGO_D.name = "logo_dark"
def decal_mat(name, img, base):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; t.extension = 'CLIP'
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs["A"].default_value = (*base, 1)
    nt.links.new(t.outputs["Alpha"], mx.inputs["Factor"]); nt.links.new(t.outputs["Color"], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = 0.75
    return m
CR = glb("Crate", AS + "/crate.glb", None, None, keep=lambda o: o.name.startswith("GoodCrate"))
dims = CR.dimensions.copy()
s = 0.9 / max(dims.x, dims.y); CR.data.transform(Matrix.Scale(s, 4))
if CR.dimensions.y > CR.dimensions.x: CR.data.transform(Matrix.Rotation(math.pi / 2, 4, 'Z'))
for m in CR.data.materials: recolor(m, (0.16, 0.30, 0.12), 0.8)
CR.location = CRATE_POS; CR.rotation_euler.z = 0.0; to_col(CR, C_SET)
bpy.context.view_layer.update()
cd = CR.dimensions
# the supply-crate stack the runner dives behind (B8): 3 + 3 + 2 wooden crates, 1.44 m tall, long axis along X
M_CRATEW = mat("M_CrateWood", (0.46, 0.30, 0.14), rough=0.75); M_CRATEB = mat("M_CrateBand", (0.22, 0.14, 0.07), rough=0.8)
CW, CDp, CH = 0.92, 0.58, 0.48
def crate_mesh(name, sx, sy, sz, material):
    me_ = bpy.data.meshes.new(name); bm_ = bmesh.new(); bmesh.ops.create_cube(bm_, size=1.0)
    for v_ in bm_.verts: v_.co = Vector((v_.co.x * sx, v_.co.y * sy, v_.co.z * sz + sz / 2))
    bmesh.ops.bevel(bm_, geom=list(bm_.edges), offset=0.012, segments=2, affect='EDGES')
    bm_.to_mesh(me_); bm_.free(); me_.materials.append(material)
    for p_ in me_.polygons: p_.use_smooth = True
    return me_
ME_CR = crate_mesh("StackCrateMesh", CW, CDp, CH - 0.01, M_CRATEW)
ME_BD = crate_mesh("StackBandMesh", 0.05, CDp + 0.012, CH + 0.002, M_CRATEB)
for r_, row in enumerate(((-1, 0, 1), (-1, 0, 1), (-0.5, 0.5))):
    for k_, ix in enumerate(row):
        cx = STACK[0] + ix * (CW + 0.03) + random.uniform(-0.04, 0.04); cy = STACK[1] + random.uniform(-0.05, 0.05); rz = random.uniform(-0.05, 0.05)
        o = bpy.data.objects.new("StackCrate_%d_%d" % (r_, k_), ME_CR); C_SET.objects.link(o)
        o.location = (cx, cy, r_ * CH); o.rotation_euler.z = rz
        for j_, bx in enumerate((-0.36, 0.36)):       # two dark straps round each crate (children, crate-local)
            b_ = bpy.data.objects.new("StackBand_%d_%d_%d" % (r_, k_, j_), ME_BD); C_SET.objects.link(b_)
            b_.parent = o; b_.location = (bx, 0, -0.001)
print("STACK height", round(3 * CH, 2))
bpy.ops.mesh.primitive_plane_add(size=1, location=(CRATE_POS[0], CRATE_POS[1] - cd.y / 2 - 0.004, CRATE_POS[2] + cd.z * 0.5),
                                 rotation=(math.pi / 2, 0, 0))
lg = bpy.context.active_object; lg.name = "Logo_crate"; lg.scale = (cd.x * 0.8, cd.x * 0.8 * 414 / 967, 1)
m = bpy.data.materials.new("M_LogoCrate"); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
t = nt.nodes.new("ShaderNodeTexImage"); t.image = LOGO_W; t.extension = 'CLIP'
nt.links.new(t.outputs["Color"], p.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], p.inputs["Alpha"]); p.inputs["Roughness"].default_value = 0.8
lg.data.materials.append(m); lg.parent = CR; lg.matrix_parent_inverse = CR.matrix_world.inverted(); to_col(lg, C_SET)

CX, CY = CEREMONY[0], CEREMONY[1]
TE = glb("TentSrc", AS + "/tent.glb", 6.0, None)
for m in TE.data.materials: recolor(m, (0.30, 0.40, 0.14), 0.6)
TE.hide_render = TE.hide_viewport = True
for i, (dx, dy, yaw) in enumerate(((-6.5, 7.5, 0.25), (6.8, 8.5, -0.3))):
    o = bpy.data.objects.new("Tent_%d" % i, TE.data); C_SET.objects.link(o); o.location = (CX + dx, CY + dy, 0); o.rotation_euler.z = yaw
bpy.data.objects.remove(TE, do_unlink=True)
# banner: canvas between two poles, behind the ceremony (faces -Y toward the camera side)
M_POLE = mat("M_Pole", (0.35, 0.20, 0.08), rough=0.6)
BW_, BH_ = 3.4, 1.15
for sx in (-1, 1):
    p_ = cyl("BannerPole_%d" % (sx > 0), 0.045, 3.3, (CX + sx * (BW_ / 2 + 0.06), CY + BANNER_DY, 1.65), M_POLE); to_col(p_, C_SET)
bpy.ops.mesh.primitive_plane_add(size=1, location=(CX, CY + BANNER_DY, 2.55), rotation=(math.pi / 2, 0, 0))
bn = bpy.context.active_object; bn.name = "Banner"; bn.scale = (BW_, BH_, 1)
bpy.ops.object.transform_apply(scale=True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=12); bpy.ops.object.mode_set(mode='OBJECT')
so = bn.modifiers.new("thick", 'SOLIDIFY'); so.thickness = 0.01
mb = bpy.data.materials.new("M_Banner"); mb.use_nodes = True; nt = mb.node_tree; p = nt.nodes["Principled BSDF"]
tc_ = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
mp.inputs["Scale"].default_value = (1.35, 1.35 * BW_ / BH_ * 414 / 967, 1); mp.inputs["Location"].default_value = (-0.175, -0.5 * (1.35 * BW_ / BH_ * 414 / 967 - 1), 0)
nt.links.new(tc_.outputs["UV"], mp.inputs["Vector"])
t = nt.nodes.new("ShaderNodeTexImage"); t.image = LOGO_W; t.extension = 'CLIP'; nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
mx_ = nt.nodes.new("ShaderNodeMix"); mx_.data_type = 'RGBA'; mx_.inputs["A"].default_value = (0.55, 0.04, 0.03, 1)
nt.links.new(t.outputs["Alpha"], mx_.inputs["Factor"]); nt.links.new(t.outputs["Color"], mx_.inputs["B"])
nt.links.new(mx_.outputs["Result"], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = 0.8; p.inputs["Sheen Weight"].default_value = 0.3
bn.data.materials.append(mb); to_col(bn, C_SET)
# a camp table with a medal box (dressing)
tb = box("CampTable", (1.2, 0.6, 0.05), (CX + 2.6, CY + 2.2, 0.74), M_WOOD); to_col(tb, C_SET)
for k, (dx, dy) in enumerate(((-0.55, -0.25), (0.55, -0.25), (-0.55, 0.25), (0.55, 0.25))):
    lg_ = box("CampTableLeg_%d" % k, (0.05, 0.05, 0.72), (CX + 2.6 + dx, CY + 2.2 + dy, 0.36), M_WOOD, bevel=0.005); to_col(lg_, C_SET)

# ================================================================== smoke (alpha-soft, no volumes) and FX sources
M_SMOKE = bpy.data.materials.new("M_Smoke"); M_SMOKE.use_nodes = True
nt = M_SMOKE.node_tree; p = nt.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (0.86, 0.86, 0.84, 1)
p.inputs["Roughness"].default_value = 1.0
lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.75
iv = nt.nodes.new("ShaderNodeMath"); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1.0; nt.links.new(lw.outputs["Facing"], iv.inputs[1])
pw = nt.nodes.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.6; nt.links.new(iv.outputs[0], pw.inputs[0])
am = nt.nodes.new("ShaderNodeMath"); am.operation = 'MULTIPLY'; am.inputs[1].default_value = 0.85; nt.links.new(pw.outputs[0], am.inputs[0])
nt.links.new(am.outputs[0], p.inputs["Alpha"])
M_SMOKE_D = M_SMOKE.copy(); M_SMOKE_D.name = "M_SmokeDark"
M_SMOKE_D.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.30, 0.29, 1)
M_DUST = M_SMOKE.copy(); M_DUST.name = "M_Dust"; M_DUST.use_fake_user = True
for n_ in M_DUST.node_tree.nodes:                     # dust is thinner than smoke (no solid balls)
    if n_.type == 'MATH' and n_.operation == 'MULTIPLY': n_.inputs[1].default_value = 0.45
M_DUST.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.62, 0.42, 0.22, 1)
def puff_mesh(name, seed):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0)
    o = bpy.context.active_object; o.name = name
    tx = bpy.data.textures.new(name + "_t", 'CLOUDS'); tx.noise_scale = 0.6; tx.noise_basis = 'BLENDER_ORIGINAL'
    dm = o.modifiers.new("d", 'DISPLACE'); dm.texture = tx; dm.strength = 0.35; dm.texture_coords = 'LOCAL'
    bpy.ops.object.modifier_apply(modifier="d"); bpy.ops.object.shade_smooth()
    o.data.name = name; me = o.data; bpy.data.objects.remove(o, do_unlink=True); return me
PUFFS = [puff_mesh("PuffMesh_%d" % i, i) for i in range(4)]
for pm in PUFFS: pm.use_fake_user = True
for pm in PUFFS: pm.materials.append(M_SMOKE)
# distant smoke columns (static silhouettes that drift in the animation stage)
for ci, (x, y, h) in enumerate(SMOKE_COLUMNS):
    for k in range(12):
        o = bpy.data.objects.new("SmokeCol_%d_%d" % (ci, k), PUFFS[(ci + k) % 4]); C_FX.objects.link(o)
        u = k / 11.0; r = (1.2 + 3.2 * u ** 1.3) * random.uniform(0.7, 1.25)
        o.location = (x + random.uniform(-1.6, 1.6) * (0.4 + u) + u * h * 0.35, y + random.uniform(-1.6, 1.6) * (0.4 + u), 0.6 + u * h + random.uniform(-0.8, 0.8))
        o.scale = (r * random.uniform(0.8, 1.3), r * random.uniform(0.8, 1.3), r * random.uniform(0.55, 0.85))
        o.rotation_euler = (random.uniform(0, 6.3), random.uniform(0, 6.3), random.uniform(0, 6.3))
        o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = M_SMOKE_D if (k < 3 and ci % 2 == 0) else M_SMOKE
# tracer + muzzle + chunk meshes (instanced by the animation stage)
M_TRACER = mat("M_Tracer", (1.0, 0.45, 0.05), emit=((1.0, 0.42, 0.04), 9.0))
bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.012, depth=1.4); tr = bpy.context.active_object
tr.data.transform(Matrix.Rotation(math.pi / 2, 4, 'X')); tr.data.name = "TracerMesh"; tr.data.materials.append(M_TRACER)
TRACER_MESH = tr.data; TRACER_MESH.use_fake_user = True; bpy.data.objects.remove(tr, do_unlink=True)
M_FLASH = mat("M_Flash", (1.0, 0.8, 0.3), emit=((1.0, 0.7, 0.2), 40.0))
bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.09, radius2=0.0, depth=0.32); fl = bpy.context.active_object
fl.data.transform(Matrix.Rotation(-math.pi / 2, 4, 'X')); fl.data.name = "FlashMesh"; fl.data.materials.append(M_FLASH); fl.data.use_fake_user = True
bpy.data.objects.remove(fl, do_unlink=True)
M_CHUNK = mat("M_Chunk", (0.38, 0.22, 0.10), rough=0.95)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.035); ch = bpy.context.active_object
ch.data.name = "ChunkMesh"; ch.data.materials.append(M_CHUNK); ch.data.use_fake_user = True; bpy.data.objects.remove(ch, do_unlink=True)

# ================================================================== the dog (one, CC-BY rig) + harness
with bpy.data.libraries.load(AS + "/dog_prep.blend", link=False) as (src, dst):
    dst.objects = [n for n in src.objects]
for o in dst.objects:
    if o: C_CHR.objects.link(o)
for lib in list(bpy.data.libraries): bpy.data.libraries.remove(lib)
DROOT, DRIG = bpy.data.objects["Dog_root"], bpy.data.objects["Dog_rig"]
DROOT.scale = tuple(x * DOG_SCALE for x in DROOT.scale)
bpy.context.view_layer.update()
for nm in ("Dog_body", "Dog_head", "Dog_fur"):
    o = bpy.data.objects[nm]
    for m in o.data.materials:
        tint(m, (1.45, 1.30, 1.10))
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED' and not n.inputs["Roughness"].is_linked: n.inputs["Roughness"].default_value = 0.7
    sd = o.modifiers.new("subd", 'SUBSURF'); sd.levels = 0; sd.render_levels = 1
# harness: two padded loops fitted around the chest (behind the front legs) and the neck base, plus a back strap and a ring
DB = bpy.data.objects["Dog_body"]
bpy.context.view_layer.update()
print("DOGDBG", DB.matrix_world.translation, DB.dimensions, [round(x,3) for x in (DRIG.matrix_world @ DRIG.data.bones["spine.007_32"].head_local)])
dg = bpy.context.evaluated_depsgraph_get(); ev_ = DB.evaluated_get(dg); me_ = ev_.to_mesh()
BV = BVHTree.FromPolygons([DB.matrix_world @ v.co for v in me_.vertices], [p.vertices[:] for p in me_.polygons]); ev_.to_mesh_clear()
def bone_w(n, which="head"):
    b = DRIG.pose.bones[n]; return DRIG.matrix_world @ (b.head if which == "head" else b.tail)
def ring(cen, axis, extra=0.008, n=40):
    """torso cross-section loop: rays from INSIDE the body outward; the first hit is the skin (never a leg)"""
    axis = axis.normalized(); ex = Vector((1, 0, 0)); ex = (ex - axis * ex.dot(axis)).normalized(); ey = axis.cross(ex)
    pts = []
    for i in range(n):
        th = 2 * math.pi * i / n; d_ = ex * math.cos(th) + ey * math.sin(th)
        hit = BV.ray_cast(cen, d_, 0.4)
        pts.append(hit[0] + d_ * extra if hit[0] is not None else None)
    good = [p for p in pts if p is not None]
    med = sorted((p - cen).length for p in good)[len(good) // 2]
    for i in range(n):
        if pts[i] is None or (pts[i] - cen).length > 1.6 * med or (pts[i] - cen).length < 0.5 * med: pts[i] = None
    for i in range(n):
        if pts[i] is None:
            a_ = next(pts[(i - j) % n] for j in range(1, n) if pts[(i - j) % n] is not None)
            b_ = next(pts[(i + j) % n] for j in range(1, n) if pts[(i + j) % n] is not None)
            pts[i] = (a_ + b_) / 2
    return [(pts[i - 1] + pts[i] * 2 + pts[(i + 1) % n]) / 4 for i in range(n)]
def strap(name, pts, r=0.012, cyclic=True, matl=None):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 2
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = cyclic
    for pt, q in zip(sp.points, pts): pt.co = (q.x, q.y, q.z, 1)
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); cu.materials.append(matl)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target='MESH'); o = bpy.context.active_object; o.name = name
    sm = o.modifiers.new("sm", 'SUBSURF'); sm.levels = 1; sm.render_levels = 1
    return o
M_LEATHER = mat("M_Leather", (0.30, 0.12, 0.04), rough=0.5)
M_BRASS = mat("M_Brass", (0.95, 0.70, 0.25), rough=0.25, metal=1.0)
ch_c = bone_w("spine.007_32").lerp(bone_w("spine.007_32", "tail"), 0.15) - Vector((0, 0, 0.13)); ch_ax = Vector((0, 1, 0))
nk_c = bone_w("spine.009_18").lerp(bone_w("spine.009_18", "tail"), 0.3); nk_ax = bone_w("spine.009_18", "tail") - bone_w("spine.009_18")
P1 = ring(ch_c, ch_ax); P2 = ring(nk_c, nk_ax, extra=0.010)
H1 = strap("Harness_girth", P1, 0.011, matl=M_LEATHER); H2 = strap("Harness_collar", P2, 0.010, matl=M_LEATHER)
top1 = max(P1, key=lambda v: v.z); top2 = max(P2, key=lambda v: v.z)
bot1 = min(P1, key=lambda v: v.z); bot2 = min(P2, key=lambda v: v.z)
H3 = strap("Harness_back", [top2, top2.lerp(top1, 0.5) + Vector((0, 0, 0.006)), top1], 0.010, cyclic=False, matl=M_LEATHER)
front = min(P2, key=lambda v: v.y)                       # chest front (the dog faces -Y)
bpy.ops.mesh.primitive_torus_add(major_radius=0.022, minor_radius=0.005, location=top1.lerp(top2, 0.35) + Vector((0, 0, 0.02)), rotation=(0, math.pi / 2, 0))
RINGO = bpy.context.active_object; RINGO.name = "Harness_ring"; RINGO.data.materials.append(M_BRASS)
# medal bar hook point: on the chest strap, front
CHEST_PT = front + Vector((0, -0.018, -0.01))
hk = bpy.data.objects.new("Harness_medalpoint", None); hk.location = CHEST_PT; sc.collection.objects.link(hk)
bpy.context.view_layer.update()
for o, bn_ in ((H1, "spine.007_32"), (H2, "spine.009_18"), (H3, "spine.008_31"), (RINGO, "spine.008_31"), (hk, "spine.008_31")):
    bpy.context.view_layer.update(); Wm = o.matrix_world.copy(); o.parent = DRIG; o.parent_type = 'BONE'; o.parent_bone = bn_
    bpy.context.view_layer.update(); o.matrix_world = Wm; to_col(o, C_CHR)
print("HARNESS ok, chest point", tuple(round(x, 3) for x in CHEST_PT))
# the wound: a small clean red graze on the left foreleg, hidden until the fight (animation stage keys it)
bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.022)
gz = bpy.context.active_object; gz.name = "Dog_graze"; gz.scale = (0.38, 0.70, 1.15)
gz.data.materials.append(mat("M_Graze", (0.42, 0.03, 0.02), rough=0.55))
shin = "front_shin.L_21"           # the left foreleg: the side the camera sees in B10/B11
gp = bone_w(shin).lerp(bone_w(shin, "tail"), 0.35)
hit = BV.ray_cast(gp + Vector((0.3, 0, 0)), Vector((-1, 0, 0)), 0.4)
gz.location = (hit[0] if hit[0] is not None else gp) + Vector((-0.005, 0, 0))     # half sunk into the fur: a graze, not a bead
bpy.context.view_layer.update(); Wm = gz.matrix_world.copy()
print("GRAZE at", tuple(round(x, 3) for x in gz.location), "hit", hit[0] is not None); gz.parent = DRIG; gz.parent_type = 'BONE'; gz.parent_bone = shin
bpy.context.view_layer.update(); gz.matrix_world = Wm; to_col(gz, C_CHR)
# v002: a white field dressing wrapped round the same foreleg (brief: "the dog limps with a bandaged leg"); the graze
# becomes a blood stain showing through it. The wrap radius is measured from the body mesh round the shin axis.
ax_ = (bone_w(shin, "tail") - bone_w(shin)).normalized()
perp_ = ax_.cross(Vector((0, 0, 1))); perp_ = perp_.normalized() if perp_.length > 1e-4 else Vector((1, 0, 0))
dists_ = []
for k_ in range(12):
    d_ = (Matrix.Rotation(k_ * math.pi / 6, 3, ax_) @ perp_).normalized()
    h_ = BV.ray_cast(gp + d_ * 0.2, -d_, 0.2)
    if h_[0] is not None: dists_.append((h_[0] - gp).length)
R_BAND = min(0.06, (sorted(dists_)[len(dists_) // 2] if dists_ else 0.035)) + 0.012     # the median (a ray can hit the other leg first)
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=R_BAND, depth=0.085, location=gp)
bd = bpy.context.active_object; bd.name = "Dog_bandage"
bd.rotation_mode = 'QUATERNION'; bd.rotation_quaternion = ax_.to_track_quat('Z', 'Y')
bvm = bd.modifiers.new("bev", 'BEVEL'); bvm.width = 0.006; bvm.segments = 3
bd.data.materials.append(mat("M_Bandage", (0.86, 0.84, 0.78), rough=0.9)); bpy.ops.object.shade_smooth()
bpy.context.view_layer.update(); Wb_ = bd.matrix_world.copy(); bd.parent = DRIG; bd.parent_type = 'BONE'; bd.parent_bone = shin
bpy.context.view_layer.update(); bd.matrix_world = Wb_; to_col(bd, C_CHR)
out_ = (gz.matrix_world.translation - gp); out_ = out_ - ax_ * out_.dot(ax_); out_.normalize()
# v003: no stain on the dressing (a red disc on white read as a flag). The graze is a dark red streak ON THE FUR along the
# shin (shown from the fight to B11); the plain dressing is only on at the ceremony, after he was treated.
xax_ = ax_.cross(out_).normalized(); yax_ = out_.cross(xax_).normalized()
gz.matrix_world = Matrix.Translation(gp + out_ * (R_BAND - 0.014)) @ Matrix((xax_, yax_, out_)).transposed().to_4x4() @ Matrix.Diagonal((0.55, 2.4, 0.35, 1.0))
gz.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.30, 0.02, 0.015, 1)
print("BANDAGE radius", round(R_BAND, 3), "rays", len(dists_))
# medals: one bar with three star medals (CC-BY), hung by the handler at the ceremony
MD = glb("MedalSrc", AS + "/medal.glb", 0.075, 2)
for m in MD.data.materials:
    p = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; p.inputs["Roughness"].default_value = 0.3
mbar = box("MedalBar", (0.12, 0.012, 0.016), (0, 0, 0), M_BRASS, bevel=0.003)
for k, dx in enumerate((-0.04, 0.0, 0.04)):
    o = bpy.data.objects.new("Medal_%d" % k, MD.data); C_CHR.objects.link(o)
    o.location = (dx, -0.004, -0.075); o.parent = mbar; o.rotation_euler.z = math.pi if MEDAL_FLIP else 0.0
bpy.data.objects.remove(MD, do_unlink=True); to_col(mbar, C_CHR)

# ================================================================== the people: one MPFB model each, real CC0 garments
SOLDIERS = [  # name, side, age, race, skin, hair, eyebrow, height, weight, uniform colour
    ("Handler", "ally", 0.45, {"caucasian": 0.85, "african": 0.05, "asian": 0.10}, "young_caucasian_male/young_caucasian_male.mhmat",
     "short02/short02.mhclo", "eyebrow001/eyebrow001.mhclo", 0.55, 0.5),
    ("Ally1", "ally", 0.5, {"african": 0.80, "caucasian": 0.15, "asian": 0.05}, "young_african_male/young_african_male.mhmat",
     "short01/short01.mhclo", "eyebrow003/eyebrow003.mhclo", 0.5, 0.55),
    ("Ally2", "ally", 0.55, {"caucasian": 0.75, "asian": 0.20, "african": 0.05}, "middleage_caucasian_male/middleage_caucasian_male.mhmat",
     "short03/short03.mhclo", "eyebrow002/eyebrow002.mhclo", 0.5, 0.6),
    ("Gunner", "enemy", 0.5, {"caucasian": 0.9, "african": 0.05, "asian": 0.05}, "middleage_caucasian_male/middleage_caucasian_male.mhmat",
     "short02/short02.mhclo", "eyebrow002/eyebrow002.mhclo", 0.55, 0.6),
    ("Loader", "enemy", 0.4, {"caucasian": 0.85, "asian": 0.1, "african": 0.05}, "young_caucasian_male2/young_caucasian_male2.mhmat",
     "short04/short04.mhclo", "eyebrow001/eyebrow001.mhclo", 0.5, 0.45),
    ("Runner", "enemy", 0.38, {"caucasian": 0.8, "asian": 0.15, "african": 0.05}, "young_caucasian_male/young_caucasian_male.mhmat",
     "short03/short03.mhclo", "eyebrow003/eyebrow003.mhclo", 0.6, 0.45),
]
UNI = {"ally": ("male_casualsuit01/male_casualsuit01.mhclo", (0.30, 0.36, 0.13)),
       "enemy": ("male_casualsuit05/male_casualsuit05.mhclo", (0.22, 0.30, 0.46))}
HELM_SRC = {"ally": glb("HelmAllySrc", AS + "/helmet_m1.glb", None, None, keep=lambda o: True),
            "enemy": glb("HelmEnemySrc", AS + "/helmet_en.glb", None, None, keep=lambda o: True)}
M_HELM = {"ally": mat("M_HelmAlly", (0.20, 0.27, 0.09), rough=0.55), "enemy": mat("M_HelmEnemy", (0.26, 0.30, 0.33), rough=0.45)}
for k_, o in HELM_SRC.items():
    flat_mat(o, M_HELM[k_]); o.hide_render = o.hide_viewport = True
# enemy helmet faces -X in its file: turn it to face -Y like the rigs
HELM_SRC["enemy"].data.transform(Matrix.Rotation(-math.pi / 2, 4, 'Z'))
def head_fit(body, rig):
    """head-region vertices in world: centre, top, half-width"""
    names = {b.name for b in rig.data.bones}; i2n = {g.index: g.name for g in body.vertex_groups if g.name in names}
    pts = []
    for v in body.data.vertices:
        best = max(((g.weight, i2n.get(g.group)) for g in v.groups if i2n.get(g.group)), default=(0, None))
        if best[1] and (best[1] == "head" or best[1].startswith(("eye", "orbic", "temporal", "oculi", "levator"))):
            pts.append(body.matrix_world @ v.co)
    top = max(p.z for p in pts); xs = [p.x for p in pts]; ys = [p.y for p in pts]
    return Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, top)), (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2
PEOPLE = {}
for nm, side, age, race, skin, hair, eb, ht, wt in SOLDIERS:
    cl, ucol = UNI[side]
    rig, body = human(nm, 1.0, age, race, hair, skin, eb, height=ht, weight=wt, muscle=0.6, clothes=[cl, "shoes03/shoes03.mhclo"])
    bake_keys(body); eye_fix(rig)
    for c in rig.children:
        if c.type != 'MESH': continue
        nl = c.name.lower()
        if "casualsuit" in nl:
            c.name = nm + ".uniform"
            for m in c.data.materials: recolor(m, ucol, 1.7)          # keep the fabric detail (no flat clay look)
            so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
            i = c.modifiers.find("solid")
            while i > c.modifiers.find("Armature") + 1: c.modifiers.move(i, i - 1); i -= 1
        if "shoes" in nl:
            for m in c.data.materials: recolor(m, (0.12, 0.07, 0.04), 0.5)
        if "teeth" in nl:
            for m in c.data.materials: tint(m, (1.4, 1.35, 1.3))
        if c.name.endswith(".body"):
            for m in c.data.materials: tint(m, (1.04, 0.86, 0.72))
        if "short0" in nl:
            bpy.data.objects.remove(c, do_unlink=True); continue   # no hair under the helmet (it poked through the crown)
        if "eyebrow" in nl:
            for m in c.data.materials: tint(m, (0.35, 0.25, 0.18))
    # helmet: scaled to the head (hair included), inner crown on the hair top, Child Of the head bone
    hc, hw, hd = head_fit(body, rig)
    hs = HELM_SRC[side]; hdim = hs.dimensions
    sw = (2 * hw + 0.045) / hdim.x
    hel = bpy.data.objects.new(nm + ".helmet", hs.data.copy()); C_CHR.objects.link(hel)
    hel.data.transform(Matrix.Scale(sw, 4))
    if side == "enemy": hel.data.transform(Matrix.Diagonal((1.0, 1.0, 0.86, 1.0)))     # shallower shell: the brim clears the eyes
    vs = [v.co for v in hel.data.vertices]; zt_ = max(v.z for v in vs)
    shell_t = 0.006 if side == "ally" else 0.008
    hel.location = (hc.x, hc.y + 0.005, hc.z + 0.012 + shell_t - zt_ + (0.018 if side == "enemy" else 0.0))   # inner crown about 1 cm above the scalp/hair top
    hel.data.transform(Matrix.Translation(Vector((0, 0, 0))))
    bpy.context.view_layer.update()
    c_ = hel.constraints.new('CHILD_OF'); c_.target = rig; c_.subtarget = "head"
    c_.inverse_matrix = (rig.matrix_world @ rig.pose.bones["head"].matrix).inverted()
    PEOPLE[nm] = (rig, body, hel)
    to_col(rig, C_CHR); to_col(hel, C_CHR)
    print("PERSON", nm, "head top", round(hc.z, 3), "helmet w", round(2 * hw + 0.055, 3))
for o in HELM_SRC.values(): bpy.data.objects.remove(o, do_unlink=True)
eye_group_fix()
EG = bpy.data.node_groups.get("EnhancedEye")
for n in (EG.nodes if EG else []):
    if n.type == 'MATH' and abs(n.inputs[1].default_value - 0.92) < 1e-4: n.inputs[1].default_value = 0.96

# ================================================================== render settings (farm)
sc.render.engine = 'CYCLES'
cy = sc.cycles
# v002 render budget (v001 measured 111-133 s/frame on 4 cores): fewer samples, looser noise threshold, shorter paths
cy.samples = 18; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.06; cy.adaptive_min_samples = 6
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 4; cy.transparent_max_bounces = 8
cy.caustics_reflective = cy.caustics_refractive = False
sc.render.use_persistent_data = False      # long sequences rendered the dog's head black with it on
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.25   # v003: less smear on the fast moves      # QUALITY BAR: motion blur on
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
sc.render.image_settings.file_format = 'PNG'
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("BUILD_DONE", OUT, "bags", len(BAGS))
