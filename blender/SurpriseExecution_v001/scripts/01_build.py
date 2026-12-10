"""SurpriseExecution v001 stage A: sets, cast (MPFB, real MakeHuman garments), calendar cards (burn shader), look.
blender -b --python 01_build.py -- <out.blend>
Layout (metres, Z up):
  CELL   interior x -1.6..1.6, y -1.9..1.7, z 0..2.9. Calendar on the LEFT wall face (x=-1.6, facing +X), cards MON..FRI along +Y.
         Cot along the back wall (y 1.12..1.66), window high in the back wall, door in the RIGHT wall (opening y -0.7..0.2),
         hinged at y=-0.7, swinging INTO the cell (rot z 0 -> +100 deg).
  COURT  at X0=-30: judge bench (desk top z 1.2, front y 0.95) with the judge seated at y 1.75 facing -Y; dock rail at y -0.85,
         prisoner at y -1.2 facing +Y; calendar on the back wall (y 2.58, facing -Y), identical to the cell one."""
import bpy, bmesh, sys, math, random, json
from mathutils import Vector, Matrix
HERE = "/home/user/Muhammed/blender/SurpriseExecution_v001/scripts"
TEX = "/tmp/claude-0/s/105345721967/scratchpad/tex/"
exec(open(HERE + "/lib_build.py").read())
OUT = sys.argv[sys.argv.index("--") + 1:][0]
random.seed(24)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 60
sc.frame_start, sc.frame_end = 1, 3810
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
LOGO_DARK = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_dark.png"
LOGO_WHITE = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_white.png"
X0 = -30.0
ISL = {}
def tag(o, isl):
    for x in (o if isinstance(o, list) else [o]):
        x["island"] = isl; ISL.setdefault(isl, []).append(x)
    return o

# ================================================================== PBR materials (Poly Haven CC0, box-projected in object space)
def pbr(name, tid, tint=None, scale=1.0, rough_mul=1.0, metal=None, bump=0.35, sat=1.0, rough_min=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    def img(kind, non_color=True, ext="jpg"):
        import os
        for e in (ext, "jpg", "exr", "png"):
            pth = TEX + "%s_%s_1k.%s" % (tid, kind, e)
            if os.path.exists(pth):
                t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(pth, check_existing=True)
                if non_color: t.image.colorspace_settings.name = 'Non-Color'
                t.projection = 'BOX'; t.projection_blend = 0.25
                nt.links.new(mp.outputs["Vector"], t.inputs["Vector"]); return t
        return None
    d = img("diff", non_color=False)
    col = d.outputs["Color"]
    if tint is not None:
        hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = sat
        nt.links.new(col, hs.inputs["Color"]); col = hs.outputs["Color"]
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        mx.inputs['B'].default_value = (*tint, 1); nt.links.new(col, mx.inputs['A']); col = mx.outputs['Result']
    nt.links.new(col, p.inputs["Base Color"])
    r = img("rough")
    if r:
        mr = nt.nodes.new("ShaderNodeMath"); mr.operation = 'MULTIPLY_ADD'; mr.inputs[1].default_value = rough_mul; mr.inputs[2].default_value = rough_min
        nt.links.new(r.outputs["Color"], mr.inputs[0]); nt.links.new(mr.outputs[0], p.inputs["Roughness"])
    mt = img("metal")
    if mt: nt.links.new(mt.outputs["Color"], p.inputs["Metallic"])
    elif metal is not None: p.inputs["Metallic"].default_value = metal
    dp = img("disp")
    if dp:
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.01
        nt.links.new(dp.outputs["Color"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m

stone = pbr("M_CellStone", "castle_brick_07", tint=(0.32, 0.85, 0.95), scale=0.9, sat=0.6, bump=0.6)
concrete = pbr("M_CellFloor", "concrete_floor_02", tint=(0.55, 0.62, 0.75), scale=0.8, bump=0.4)
walnut = pbr("M_Walnut", "wood_table_001", tint=(0.95, 0.62, 0.42), scale=4.0, sat=1.1, bump=0.15)
navy_plaster = mat("M_NavyPlaster", (0.03, 0.09, 0.26), rough=0.75)
planks = pbr("M_CourtFloor", "dark_wooden_planks", tint=(1.1, 0.7, 0.5), scale=0.6, bump=0.3)
rusty = pbr("M_DoorIron", "rusty_metal_02", tint=(0.75, 0.30, 0.22), scale=1.2, bump=0.4)
plate = pbr("M_CotMetal", "metal_plate", tint=(0.55, 0.62, 0.70), scale=2.0, bump=0.3)
iron = mat("M_Iron", (0.05, 0.05, 0.06), rough=0.35, metal=1.0)
brass = mat("M_Brass", (0.85, 0.55, 0.12), rough=0.25, metal=1.0)
green_lamp = mat("M_LampShade", (0.02, 0.35, 0.12), rough=0.15, coat=0.8)
blanket = fabric("M_Blanket", (0.08, 0.16, 0.45), scale=300, bump=0.4)
mattress = fabric("M_Mattress", (0.80, 0.74, 0.60), scale=500, bump=0.3)
cork = mat("M_Cork", (0.30, 0.14, 0.05), rough=0.85)
nt = cork.node_tree; p = nt.nodes["Principled BSDF"]; nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 400
bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.4; nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
red_paint = mat("M_RedFrame", (0.55, 0.02, 0.02), rough=0.35, coat=0.3)

def sky_mat(name, bottom, top, strength=1.5):
    m = mat(name, top, emit=(top, strength))
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    ramp.color_ramp.elements[0].color = (*bottom, 1); ramp.color_ramp.elements[1].color = (*top, 1)
    nt.links.new(ramp.outputs["Color"], p.inputs["Emission Color"]); nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    return m

def wall(name, x0, x1, y0, y1, z0, z1, m, holes=()):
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
    return pieces

def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        for md in list(o.modifiers):
            bpy.context.view_layer.objects.active = o
            try: bpy.ops.object.modifier_apply(modifier=md.name)
            except Exception: pass
    bpy.context.view_layer.objects.active = objs[0]
    for o in objs: o.select_set(True)
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name; return o

def set_origin(o, world_p):
    w = Vector(world_p); local = o.matrix_world.inverted() @ w
    o.data.transform(Matrix.Translation(-local)); o.location = w

def logo_plane(name, w, loc, rot, logo=LOGO_DARK, bg=(0.93, 0.78, 0.40), metal=0.0, rough=0.4):
    m = bpy.data.materials.new("M_" + name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(logo, check_existing=True); tx.extension = 'CLIP'
    mp = nt.nodes.new("ShaderNodeMapping"); tc = nt.nodes.new("ShaderNodeTexCoord")
    mp.inputs["Scale"].default_value = (1.12, 1.12, 1); mp.inputs["Location"].default_value = (-0.06, -0.06, 0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = (*bg, 1)
    nt.links.new(tx.outputs["Alpha"], mx.inputs['Factor']); nt.links.new(tx.outputs["Color"], mx.inputs['B'])
    nt.links.new(mx.outputs['Result'], p.inputs["Base Color"])
    mm = nt.nodes.new("ShaderNodeMath"); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = -metal
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = 'ADD'; ad.inputs[1].default_value = metal
    nt.links.new(tx.outputs["Alpha"], mm.inputs[0]); nt.links.new(mm.outputs[0], ad.inputs[0]); nt.links.new(ad.outputs[0], p.inputs["Metallic"])
    h = w * 414 / 967
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = (w, h, 1); bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m)
    return o

# ================================================================== CALENDAR CARDS
# Card local frame: X right, Z up, front faces -Y. Paper cream with a red header; the day name in dark ink.
# One shared burn/glow material reads per-object custom props ["burn"] (0 intact .. 1 gone), ["glow"] (warm), ["cold"] (blue).
CW, CH = 0.34, 0.42
def burn_material():
    m = bpy.data.materials.new("M_CardBurn"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N["Principled BSDF"]; out = N["Material Output"]
    p.inputs["Roughness"].default_value = 0.55; p.inputs["Sheen Weight"].default_value = 0.2
    p.inputs["Subsurface Weight"].default_value = 0.08; p.inputs["Subsurface Radius"].default_value = (0.5, 0.4, 0.3); p.inputs["Subsurface Scale"].default_value = 0.002
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    def A(name):
        a = N.new("ShaderNodeAttribute"); a.attribute_type = 'OBJECT'; a.attribute_name = name; return a.outputs["Fac"]
    def M(op, a, b=None, c=None, clamp=False):
        n = N.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    v = M('MULTIPLY_ADD', sep.outputs["Z"], 1.0 / CH, 0.5, clamp=True)           # 0 bottom .. 1 top
    u = M('MULTIPLY_ADD', sep.outputs["X"], 1.0 / CW, 0.5, clamp=True)
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9.0; nz.inputs["Detail"].default_value = 6.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    d = M('ADD', M('MULTIPLY', v, 0.55), M('MULTIPLY', nz.outputs["Fac"], 0.45))       # burn order: bottom first, ragged
    b = M('MULTIPLY_ADD', A("burn"), 1.25, -0.12)                                     # threshold
    rel = M('SUBTRACT', d, b)                                                         # >0 = paper left
    alpha = M('GREATER_THAN', rel, 0.0)
    ember = M('MULTIPLY', M('LESS_THAN', rel, 0.05), alpha)                         # thin glowing front
    char = M('SUBTRACT', 1.0, M('MULTIPLY', rel, 1.0 / 0.12, clamp=True), clamp=True)   # charred band
    # paper colour: red header above v>0.72, cream below; the ink (material slot 1) is dark
    hdr = M('GREATER_THAN', v, 0.74)
    mxc = N.new("ShaderNodeMix"); mxc.data_type = 'RGBA'; L.new(hdr, mxc.inputs['Factor'])
    mxc.inputs['A'].default_value = (0.93, 0.86, 0.70, 1); mxc.inputs['B'].default_value = (0.75, 0.03, 0.02, 1)
    paper_noise = N.new("ShaderNodeTexNoise"); paper_noise.inputs["Scale"].default_value = 120
    L.new(tc.outputs["Object"], paper_noise.inputs["Vector"])
    ov = N.new("ShaderNodeMix"); ov.data_type = 'RGBA'; ov.blend_type = 'OVERLAY'; ov.inputs['Factor'].default_value = 0.12
    L.new(mxc.outputs['Result'], ov.inputs['A']); L.new(paper_noise.outputs['Color'], ov.inputs['B'])
    ink = N.new("ShaderNodeAttribute"); ink.attribute_type = 'GEOMETRY'; ink.attribute_name = "ink"
    mxi = N.new("ShaderNodeMix"); mxi.data_type = 'RGBA'; L.new(ink.outputs["Fac"], mxi.inputs['Factor'])
    L.new(ov.outputs['Result'], mxi.inputs['A']); mxi.inputs['B'].default_value = (0.03, 0.025, 0.03, 1)
    mch = N.new("ShaderNodeMix"); mch.data_type = 'RGBA'; L.new(char, mch.inputs['Factor'])
    L.new(mxi.outputs['Result'], mch.inputs['A']); mch.inputs['B'].default_value = (0.02, 0.012, 0.008, 1)
    L.new(mch.outputs['Result'], p.inputs["Base Color"])
    # emission: header glow (warm or cold) + the burning front
    gw = M('MULTIPLY', A("glow"), hdr); gc = M('MULTIPLY', A("cold"), 1.0)
    ewarm = N.new("ShaderNodeMix"); ewarm.data_type = 'RGBA'; ewarm.inputs['Factor'].default_value = 1.0
    cw = N.new("ShaderNodeCombineColor"); L.new(M('MULTIPLY', gw, 1.0), cw.inputs[0]); L.new(M('MULTIPLY', gw, 0.22), cw.inputs[1]); L.new(M('MULTIPLY', gw, 0.01), cw.inputs[2])
    cc = N.new("ShaderNodeCombineColor"); L.new(M('MULTIPLY', gc, 0.15), cc.inputs[0]); L.new(M('MULTIPLY', gc, 0.40), cc.inputs[1]); L.new(M('MULTIPLY', gc, 1.0), cc.inputs[2])
    ce = N.new("ShaderNodeCombineColor"); L.new(M('MULTIPLY', ember, 4.0), ce.inputs[0]); L.new(M('MULTIPLY', ember, 1.3), ce.inputs[1]); L.new(M('MULTIPLY', ember, 0.12), ce.inputs[2])
    s1 = N.new("ShaderNodeMix"); s1.data_type = 'RGBA'; s1.blend_type = 'ADD'; s1.inputs['Factor'].default_value = 1.0
    L.new(cw.outputs[0], s1.inputs['A']); L.new(cc.outputs[0], s1.inputs['B'])
    s2 = N.new("ShaderNodeMix"); s2.data_type = 'RGBA'; s2.blend_type = 'ADD'; s2.inputs['Factor'].default_value = 1.0
    L.new(s1.outputs['Result'], s2.inputs['A']); L.new(ce.outputs[0], s2.inputs['B'])
    L.new(s2.outputs['Result'], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = 2.5
    tr = N.new("ShaderNodeBsdfTransparent"); ms = N.new("ShaderNodeMixShader")
    L.new(alpha, ms.inputs["Fac"]); L.new(tr.outputs[0], ms.inputs[1]); L.new(p.outputs[0], ms.inputs[2])
    L.new(ms.outputs[0], out.inputs["Surface"])
    return m
CARD_M = burn_material()
FONT = bpy.data.fonts.load(TEX + "InterDisplay-Bold.otf", check_existing=True)

def text_mesh(body, size, loc_z, y, flip=False):
    cu = bpy.data.curves.new("txt", 'FONT'); cu.body = body; cu.font = FONT; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.extrude = 0.0008
    o = bpy.data.objects.new("txt", cu); sc.collection.objects.link(o)
    o.rotation_euler = (math.radians(-90) if flip else math.radians(90), 0, 0); o.location = (0, y, loc_z)   # back '?' authored upside-down: reads upright after the X flip
    bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.ops.object.convert(target='MESH'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o

def make_card(name, day):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=24, y_segments=30, size=0.5)
    for v in bm.verts: v.co = Vector((v.co.x * CW, 0.0, v.co.y * CH))     # XZ plane at y=0
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    card = bpy.data.objects.new(name, me); sc.collection.objects.link(card)
    so = card.modifiers.new("s", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 0.0
    bpy.context.view_layer.objects.active = card; bpy.ops.object.select_all(action='DESELECT'); card.select_set(True)
    bpy.ops.object.modifier_apply(modifier="s")
    t1 = text_mesh(day, 0.135, -0.055, -0.0022)
    t2 = text_mesh("?", 0.26, 0.0, 0.0022, flip=True)
    for t in (t1, t2):
        a = t.data.attributes.new("ink", 'FLOAT', 'POINT'); a.data.foreach_set("value", [1.0] * len(t.data.vertices))
    a = card.data.attributes.new("ink", 'FLOAT', 'POINT'); a.data.foreach_set("value", [0.0] * len(card.data.vertices))
    bpy.ops.object.select_all(action='DESELECT'); t1.select_set(True); t2.select_set(True); card.select_set(True)
    bpy.context.view_layer.objects.active = card; bpy.ops.object.join()
    card.data.materials.clear(); card.data.materials.append(CARD_M)
    for p_ in card.data.polygons: p_.use_smooth = False
    card["burn"] = 0.0; card["glow"] = 0.0; card["cold"] = 0.0
    return card

DAYS = ["MON", "TUE", "WED", "THU", "FRI"]
def calendar(prefix, M_world, isl):
    """M_world: board frame (local X along the cards, Z up, front -Y). Returns dict day->card and the board."""
    parts = [box(prefix + "_Board", (2.0, 0.03, 0.66), (0, 0.016, 0), cork, bevel=0.006),
             box(prefix + "_FrameT", (2.06, 0.045, 0.05), (0, 0.0, 0.355), red_paint, bevel=0.008),
             box(prefix + "_FrameB", (2.06, 0.045, 0.05), (0, 0.0, -0.355), red_paint, bevel=0.008),
             box(prefix + "_FrameL", (0.05, 0.045, 0.76), (-1.03, 0.0, 0), red_paint, bevel=0.008),
             box(prefix + "_FrameR", (0.05, 0.045, 0.76), (1.03, 0.0, 0), red_paint, bevel=0.008)]
    board = join(parts, prefix + "_Board"); board.matrix_world = M_world; tag(board, isl)
    cards = {}
    for i, dname in enumerate(DAYS):
        c = make_card(prefix + "_" + dname, dname)
        local = Matrix.Translation((-0.80 + i * 0.40, -0.006, -0.01))
        c.matrix_world = M_world @ local
        c["rest"] = [list(r) for r in c.matrix_world]
        tag(c, isl); cards[dname] = c
        # brass pin at the top of each card
        pin = cyl(prefix + "_Pin" + dname, 0.009, 0.012, (0, 0, 0), brass, rot=(math.radians(90), 0, 0), bevel=0.002)
        pin.matrix_world = M_world @ Matrix.Translation((-0.80 + i * 0.40, -0.012, 0.17)) @ Matrix.Rotation(math.radians(90), 4, 'X')
        pin.parent = c; pin.matrix_parent_inverse = c.matrix_world.inverted(); tag(pin, isl)
    return cards, board

# ================================================================== CELL
C = lambda o: tag(o, "SET_CELL")
C(box("CELL_Floor", (3.6, 4.0, 0.1), (0, -0.1, -0.05), concrete, bevel=0))
C(wall("CELL_WallBack", -1.8, 1.8, 1.7, 1.9, 0, 2.9, stone, holes=[(-0.2, 0.4, 1.95, 2.45)]))
C(wall("CELL_WallLeft", -1.8, -1.6, -2.1, 1.9, 0, 2.9, stone))
C(wall("CELL_WallRight", 1.6, 1.8, -2.1, 1.9, 0, 2.9, stone, holes=[(-0.7, 0.2, 0.0, 2.08)]))
C(wall("CELL_WallFront", -1.8, 1.8, -2.1, -1.9, 0, 2.9, stone))
C(box("CELL_Ceiling", (3.6, 4.0, 0.12), (0, -0.1, 2.96), concrete, bevel=0))
WIN_SKY = C(box("CELL_WinSky", (1.2, 0.02, 1.0), (0.1, 2.3, 2.2), sky_mat("M_CellSky", (0.05, 0.10, 0.45), (0.01, 0.02, 0.15), 1.5), bevel=0))
for i in range(3):
    C(cyl("CELL_WinBar", 0.014, 0.52, (-0.05 + i * 0.15, 1.80, 2.2), iron))
C(box("CELL_WinSill", (0.66, 0.24, 0.04), (0.1, 1.8, 1.93), stone, bevel=0.005))
# iron door: panel spans y -0.69..0.19 at x=1.66 (in the opening), hinge axis at (1.62, -0.70); opens INTO the cell (+rot z)
dparts = [box("DoorPanel", (0.06, 0.88, 2.04), (1.66, -0.25, 1.03), rusty, bevel=0.008)]
for z in (0.3, 1.0, 1.75):
    dparts.append(box("DoorStrap", (0.075, 0.86, 0.07), (1.66, -0.25, z), iron, bevel=0.006))
dparts.append(box("DoorHatchFrame", (0.08, 0.36, 0.22), (1.66, -0.25, 1.55), iron, bevel=0.01))
dparts.append(box("DoorHandle", (0.06, 0.04, 0.18), (1.60, 0.10, 1.0), iron, bevel=0.01))
for y in (-0.62, 0.12):
    for z in [0.1 + k * 0.17 for k in range(12)]:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.011, location=(1.625, y, z), segments=12, ring_count=6); r_ = bpy.context.active_object
        r_.data.materials.append(iron); dparts.append(r_)
DOOR = join(dparts, "CellDoor"); set_origin(DOOR, (1.66, -0.70, 0.0)); C(DOOR)
C(box("DoorFrameTop", (0.24, 1.0, 0.10), (1.7, -0.25, 2.13), iron, bevel=0.01))
# corridor beyond the door (seen through it when open): a lit stone passage
C(box("COR_Floor", (3.0, 3.0, 0.1), (3.3, -0.25, -0.05), concrete, bevel=0))
C(box("COR_WallFar", (0.2, 3.0, 2.9), (4.4, -0.25, 1.45), stone, bevel=0))
C(box("COR_WallS", (2.8, 0.2, 2.9), (3.2, -1.3, 1.45), stone, bevel=0))
C(box("COR_WallN", (2.8, 0.2, 2.9), (3.2, 0.8, 1.45), stone, bevel=0))
C(box("COR_Ceil", (3.0, 2.4, 0.1), (3.2, -0.25, 2.95), concrete, bevel=0))
# cot along the back wall
cparts = [box("CotFrame", (1.9, 0.56, 0.05), (-0.45, 1.40, 0.38), plate, bevel=0.01)]
for dx in (-0.9, 0.9):
    for dy in (-0.25, 0.25):
        cparts.append(cyl("CotLeg", 0.022, 0.38, (-0.45 + dx, 1.40 + dy, 0.19), iron))
cparts.append(box("CotMattress", (1.86, 0.54, 0.09), (-0.45, 1.40, 0.45), mattress, bevel=0.035))
cparts.append(box("CotBlanket", (0.9, 0.55, 0.03), (-1.0, 1.40, 0.505), blanket, bevel=0.012))
cparts.append(box("CotPillow", (0.30, 0.48, 0.10), (-1.22, 1.40, 0.54), fabric("M_Pillow", (0.92, 0.90, 0.84), scale=300), bevel=0.04))
COT = C(join(cparts, "CellCot"))
SEAT_Z = 0.495
# shelf with the logo mug, back-left corner above the pillow; the logo turned toward the room (+30 deg)
SHX = -1.22
C(box("CellShelf", (0.42, 0.22, 0.035), (SHX, 1.59, 1.20), walnut, bevel=0.005))
for dx in (-0.15, 0.15): C(box("ShelfBracket", (0.025, 0.025, 0.16), (SHX + dx, 1.68, 1.11), iron, bevel=0))
mug = cyl("Mug", 0.05, 0.11, (0, 0, 0.055), mat("M_MugEnamel", (0.92, 0.92, 0.88), rough=0.2, coat=0.6), verts=48, bevel=0.004)
bpy.ops.mesh.primitive_torus_add(major_radius=0.032, minor_radius=0.008, location=(0.055, 0, 0.062), rotation=(math.radians(90), 0, 0))
hd = bpy.context.active_object; hd.data.materials.append(mug.data.materials[0])
MUG = join([mug, hd], "Mug")
lg = logo_plane("MugLogo", 0.085, (0, -0.0505, 0.057), (math.radians(90), 0, 0), logo=LOGO_DARK, bg=(0.92, 0.92, 0.88), rough=0.2)
sw = lg.modifiers.new("bend", 'SIMPLE_DEFORM'); sw.deform_method = 'BEND'; sw.deform_axis = 'Z'; sw.angle = math.radians(-100)
lg.parent = MUG
MUG.location = (SHX - 0.04, 1.56, 1.2175); MUG.rotation_euler = (0, 0, math.radians(30))
C(MUG); C(lg)
# ceiling bulb in a cage
C(cyl("BulbBase", 0.05, 0.05, (0.0, -0.2, 2.875), iron))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.04, location=(0.0, -0.2, 2.82)); bulb = bpy.context.active_object; bulb.name = "Bulb"
bulb.data.materials.append(mat("M_Bulb", (1, 0.9, 0.7), emit=((1.0, 0.70, 0.35), 8.0))); bulb.visible_shadow = False; C(bulb)
for a in range(4):
    C(cyl("BulbCage", 0.004, 0.12, (0.05 * math.cos(a * math.pi / 2), -0.2 + 0.05 * math.sin(a * math.pi / 2), 2.81), iron))
# the cell calendar on the left wall: board frame X along +Y, front facing +X
M_CELLCAL = Matrix.Translation((-1.575, -0.15, 1.48)) @ Matrix.Rotation(math.radians(90), 4, 'Z')
CCARDS, CBOARD = calendar("CCAL", M_CELLCAL, "SET_CELL")
# scorch marks on the board (appear as each card burns: an emissive-less dark decal keyed via ["burn"])
# the SURPRISE stamp for WED (front of the card, local coords; scaled in stage B)
st_parts = []
cu = bpy.data.curves.new("stamp", 'FONT'); cu.body = "SURPRISE"; cu.font = FONT; cu.size = 0.068; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.0006
so_ = bpy.data.objects.new("StampTxt", cu); sc.collection.objects.link(so_); so_.rotation_euler = (math.radians(90), 0, 0)
bpy.context.view_layer.objects.active = so_; bpy.ops.object.select_all(action='DESELECT'); so_.select_set(True)
bpy.ops.object.convert(target='MESH'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
vs = [v.co for v in so_.data.vertices]; cx_ = (min(v.x for v in vs) + max(v.x for v in vs)) / 2; cz_ = (min(v.z for v in vs) + max(v.z for v in vs)) / 2
tw = max(v.x for v in vs) - min(v.x for v in vs); th = max(v.z for v in vs) - min(v.z for v in vs)
so_.data.transform(Matrix.Translation((-cx_, 0, -cz_)))          # centred in the ring
st_parts.append(so_)
bm = bmesh.new()
ow, oh = tw / 2 + 0.018, th / 2 + 0.016; iw, ih = ow - 0.010, oh - 0.010
outer = [Vector((-ow, 0, -oh)), Vector((ow, 0, -oh)), Vector((ow, 0, oh)), Vector((-ow, 0, oh))]
inner = [Vector((-iw, 0, -ih)), Vector((iw, 0, -ih)), Vector((iw, 0, ih)), Vector((-iw, 0, ih))]
vo = [bm.verts.new(p_) for p_ in outer]; vi = [bm.verts.new(p_) for p_ in inner]
for k in range(4):
    bm.faces.new((vo[k], vo[(k + 1) % 4], vi[(k + 1) % 4], vi[k]))
me = bpy.data.meshes.new("StampRing"); bm.to_mesh(me); bm.free(); ring = bpy.data.objects.new("StampRing", me); sc.collection.objects.link(ring)
st_parts.append(ring)
print("STAMP size m", round(2 * ow, 3), round(2 * oh, 3))
STAMP = join(st_parts, "StampSurprise")
ink_m = mat("M_StampInk", (0.55, 0.0, 0.01), rough=0.7)
STAMP.data.materials.clear(); STAMP.data.materials.append(ink_m)
STAMP.parent = CCARDS["WED"]; STAMP.matrix_parent_inverse = Matrix.Identity(4)
STAMP.location = (0.0, -0.0035, -0.045); STAMP.rotation_euler = (0, math.radians(-10), 0); STAMP.scale = (0.95, 0.95, 0.95)
C(STAMP)

# ================================================================== COURT (X0 = -30)
K = lambda o: tag(o, "SET_COURT")
K(box("CT_Floor", (8.0, 8.0, 0.1), (X0, -0.5, -0.05), planks, bevel=0))
K(box("CT_WallBack", (8.0, 0.2, 4.5), (X0, 2.7, 2.25), navy_plaster, bevel=0))
K(wall("CT_WallL", X0 - 4.1, X0 - 3.9, -4.5, 2.8, 0, 4.5, walnut, holes=[(-0.5, 0.7, 2.2, 3.8)]))
K(box("CT_WallR", (0.2, 7.3, 4.5), (X0 + 4.0, -0.85, 2.25), walnut, bevel=0))
K(box("CT_Ceil", (8.2, 7.4, 0.12), (X0, -0.85, 4.5), walnut, bevel=0))
K(box("CT_WinSky", (0.02, 1.4, 1.8), (X0 - 4.25, 0.1, 3.0), sky_mat("M_CtSky", (0.95, 0.75, 0.45), (0.55, 0.75, 1.0), 2.0), bevel=0))
# wainscot panels on the back wall
for i in range(7):
    K(box("CT_Panel", (0.95, 0.03, 1.1), (X0 - 3.3 + i * 1.1, 2.585, 0.75), walnut, bevel=0.02))
K(box("CT_Rail", (8.0, 0.05, 0.06), (X0, 2.58, 1.36), walnut, bevel=0.01))
# bench: platform, desk (front panel y 0.95..1.03, top z 1.2), chair
K(box("CT_Platform", (3.0, 1.9, 0.45), (X0, 1.6, 0.225), walnut, bevel=0.01))
K(box("CT_DeskFront", (2.6, 0.08, 1.2), (X0, 0.99, 0.6), walnut, bevel=0.01))
for i in range(3):
    K(box("CT_DeskPanel", (0.7, 0.02, 0.6), (X0 - 0.85 + i * 0.85, 0.945, 0.6), walnut, bevel=0.02))
K(box("CT_DeskTop", (2.7, 0.62, 0.05), (X0, 1.25, 1.2), walnut, bevel=0.01))
K(box("CT_DeskSide", (0.06, 0.6, 0.75), (X0 - 1.3, 1.25, 0.82), walnut, bevel=0.005))
K(box("CT_DeskSide", (0.06, 0.6, 0.75), (X0 + 1.3, 1.25, 0.82), walnut, bevel=0.005))
leather = mat("M_Leather", (0.35, 0.03, 0.03), rough=0.35, coat=0.3)
K(box("CT_ChairSeat", (0.56, 0.52, 0.08), (X0, 1.88, 0.92), leather, bevel=0.03))
K(box("CT_ChairBack", (0.60, 0.10, 1.10), (X0, 2.18, 1.45), leather, bevel=0.04))
for dx in (-0.22, 0.22):
    for dy in (-0.2, 0.2): K(cyl("CT_ChairLeg", 0.025, 0.45, (X0 + dx, 1.88 + dy, 0.67), walnut))
JUDGE_SEAT_Z = 0.96
# gavel + sound block on the desk (judge's right = -X), nameplate with the logo at the desk front edge (+X side)
DESK_Z = 1.225
BLOCK = K(cyl("SoundBlock", 0.075, 0.035, (X0 - 0.42, 1.10, DESK_Z + 0.0175), walnut, verts=48, bevel=0.006))
# gavel: head along local X, handle along local +Y; origin at the handle grip point
gh = cyl("GavelHead", 0.032, 0.13, (0, 0, 0), walnut, rot=(0, math.radians(90), 0), verts=32, bevel=0.006)
for sx in (-0.055, 0.055):
    rg = cyl("GavelBand", 0.034, 0.012, (sx, 0, 0), brass, rot=(0, math.radians(90), 0), verts=32)
    gh = join([gh, rg], "GavelHead")
hdl = cyl("GavelHandle", 0.012, 0.26, (0, 0.14, 0), walnut, rot=(math.radians(90), 0, 0), verts=24, bevel=0.003)
GAVEL = join([gh, hdl], "Gavel")
bpy.ops.object.select_all(action='DESELECT'); GAVEL.select_set(True); bpy.context.view_layer.objects.active = GAVEL
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
set_origin(GAVEL, (0, 0.20, 0)); K(GAVEL)
GAVEL.location = (X0 - 0.42, 1.10 + 0.20, DESK_Z + 0.035 + 0.032)      # resting with the head on the block
np_ = K(box("NamePlateBar", (0.42, 0.06, 0.09), (X0 - 0.06, 1.02, DESK_Z + 0.045), walnut, bevel=0.01))
K(logo_plane("NamePlateLogo", 0.38, (X0 - 0.06, 0.9885, DESK_Z + 0.047), (math.radians(90), 0, 0), logo=LOGO_DARK, bg=(0.90, 0.66, 0.25), metal=0.8, rough=0.25))
# banker's lamp
K(cyl("LampBase", 0.07, 0.025, (X0 + 0.95, 1.35, DESK_Z + 0.0125), brass, bevel=0.005))
K(cyl("LampStem", 0.01, 0.30, (X0 + 0.95, 1.38, DESK_Z + 0.16), brass))
lamp = K(cyl("LampShade", 0.07, 0.30, (X0 + 0.95, 1.30, DESK_Z + 0.32), green_lamp, rot=(0, math.radians(90), 0), verts=32))
LL = bpy.data.lights.new("CT_LampLight", 'POINT'); LL.energy = 25; LL.color = (1.0, 0.75, 0.45); LL.shadow_soft_size = 0.05
llo = bpy.data.objects.new("CT_LampLight", LL); sc.collection.objects.link(llo); llo.location = (X0 + 0.95, 1.30, DESK_Z + 0.25); K(llo)
# a stack of law books
for i, col in enumerate(((0.45, 0.05, 0.04), (0.05, 0.18, 0.40), (0.10, 0.28, 0.10))):
    K(box("Book", (0.26, 0.20, 0.05), (X0 + 0.95, 1.30 - 0.0, DESK_Z + 0.025 + i * 0.052) if False else (X0 + 0.62, 1.40, DESK_Z + 0.025 + i * 0.052),
          mat("M_Book%d" % i, col, rough=0.5), bevel=0.006, rot=(0, 0, math.radians(8 * i - 6))))
# dock rail
K(box("DockRail", (1.4, 0.10, 0.06), (X0, -0.75, 1.02), walnut, bevel=0.012))
for dx in (-0.65, 0.0, 0.65): K(box("DockPost", (0.07, 0.07, 1.0), (X0 + dx, -0.75, 0.5), walnut, bevel=0.008))
K(box("DockPanel", (1.4, 0.04, 0.6), (X0, -0.75, 0.35), walnut, bevel=0.01))
# the court calendar on the back wall to the judge's left (+X), facing -Y. Identical to the cell one.
M_CTCAL = Matrix.Translation((X0 + 1.55, 2.575, 2.05))
TCARDS, TBOARD = calendar("TCAL", M_CTCAL, "SET_COURT")

# ================================================================== CAST
def recolor(m, col, gain=1.6, keep=0.12, offset=0.0):
    if not m or not m.use_nodes: return
    nt = m.node_tree
    for nd in list(nt.nodes):
        if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower():
            for lk in list(nd.outputs['Color'].links):
                bw = nt.nodes.new("ShaderNodeRGBToBW"); nt.links.new(nd.outputs['Color'], bw.inputs[0])
                mm = nt.nodes.new("ShaderNodeMath"); mm.operation = 'MULTIPLY_ADD'; mm.inputs[1].default_value = gain; mm.inputs[2].default_value = offset; mm.use_clamp = True
                nt.links.new(bw.outputs[0], mm.inputs[0])
                mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
                mx.inputs['B'].default_value = (*col, 1)
                nt.links.new(mm.outputs[0], mx.inputs['A']); nt.links.new(mx.outputs['Result'], lk.to_socket)

RACE_C = {"asian": 0.03, "caucasian": 0.92, "african": 0.05}
PRIS, PB = human("Pris", 1.0, 0.56, RACE_C, "short02/short02.mhclo", "young_caucasian_male2/young_caucasian_male2.mhmat",
                 "eyebrow001/eyebrow001.mhclo", height=0.55, weight=0.5, muscle=0.55,
                 clothes=["male_casualsuit01/male_casualsuit01.mhclo", "shoes03/shoes03.mhclo"])
JUDGE, JB = human("Judge", 1.0, 0.86, RACE_C, "short01/short01.mhclo", "old_caucasian_male/old_caucasian_male.mhmat",
                  "eyebrow002/eyebrow002.mhclo", height=0.5, weight=0.62, muscle=0.45,
                  clothes=["male_elegantsuit01/male_elegantsuit01.mhclo", "shoes02/shoes02.mhclo"])
GA, GAB = human("GuardA", 1.0, 0.5, {"asian": 0.02, "caucasian": 0.08, "african": 0.90}, "short02/short02.mhclo",
                "young_african_male/young_african_male.mhmat", "eyebrow003/eyebrow003.mhclo", height=0.62, weight=0.58, muscle=0.7,
                clothes=["male_casualsuit05/male_casualsuit05.mhclo", "shoes03/shoes03.mhclo"])
GB_, GBB = human("GuardB", 1.0, 0.62, {"asian": 0.85, "caucasian": 0.12, "african": 0.03}, "short04/short04.mhclo",
                 "middleage_asian_male/middleage_asian_male.mhmat", "eyebrow004/eyebrow004.mhclo", height=0.6, weight=0.6, muscle=0.65,
                 clothes=["male_casualsuit05/male_casualsuit05.mhclo", "shoes03/shoes03.mhclo"])
CAST = ((PRIS, PB), (JUDGE, JB), (GA, GAB), (GB_, GBB))
for r, b in CAST:
    bake_keys(b); eye_fix(r)
eye_group_fix()
for c in JUDGE.children:
    if c.type == 'MESH' and any(k in c.name.lower() for k in ("short", "eyebrow")):
        for m in c.data.materials: recolor(m, (0.80, 0.79, 0.77), gain=0.8, offset=0.35)
HAIR = {PRIS: (0.10, 0.06, 0.035), GA: (0.05, 0.04, 0.035), GB_: (0.06, 0.05, 0.045)}
for rig, col in HAIR.items():
    for c in rig.children:
        if c.type == 'MESH' and any(k in c.name.lower() for k in ("short", "eyebrow")):
            for m in c.data.materials: tint(m, col)
for rig in (PRIS, JUDGE, GA, GB_):
    for c in rig.children:
        if c.type == 'MESH' and "teeth" in c.name:
            for m in c.data.materials: tint(m, (1.5, 1.45, 1.4))
WARD = {PRIS: {"casualsuit01": (1.0, 0.30, 0.02), "shoes": (0.25, 0.2, 0.18)},
        JUDGE: {"elegantsuit01": (0.10, 0.10, 0.12), "shoes": (0.3, 0.3, 0.3)},
        GA: {"casualsuit05": (0.06, 0.10, 0.30), "shoes": (0.25, 0.25, 0.25)},
        GB_: {"casualsuit05": (0.06, 0.10, 0.30), "shoes": (0.25, 0.25, 0.25)}}
done = set()
for rig, spec in WARD.items():
    for c in rig.children:
        if c.type != 'MESH': continue
        for key, col in spec.items():
            if key in c.name.lower():
                for i, m in enumerate(c.data.materials):
                    if m is None: continue
                    m2 = m.copy(); m2.name = "M_" + rig.name + "_" + key; c.data.materials[i] = m2
                    if rig is PRIS and key != "shoes": recolor(m2, col, gain=0.9, offset=0.45)
                    else: recolor(m2, col, gain=1.7 if key != "elegantsuit01" else 1.0)
print("CHILDREN", {r.name: [c.name for c in r.children] for r, _ in CAST})

# ================================================================== look and render settings
sc.view_settings.view_transform = 'AgX'
for lk in ('AgX - Punchy', 'Punchy'):
    try: sc.view_settings.look = lk; break
    except Exception: pass
sc.render.engine = 'CYCLES'
sc.cycles.samples = 64; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.04; sc.cycles.use_denoising = True
try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6
sc.cycles.transparent_max_bounces = 16; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
sc.cycles.volume_bounces = 0; sc.cycles.volume_step_rate = 4.0
sc.render.use_persistent_data = True
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2; sc.cycles.texture_limit_render = '2048'
w = bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.05, 0.08, 0.22, 1); bg.inputs["Strength"].default_value = 0.2

def area(name, loc, power, size, col, target, isl, shape='DISK'):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.size = size; ld.color = col; ld.shape = shape
    o = bpy.data.objects.new(name, ld); sc.collection.objects.link(o); o.location = loc
    d = Vector(target) - o.location; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return tag(o, isl)
# COURT: warm window key from the left, a cool rim from behind-right, a warm fill
area("CT_Key", (X0 - 3.5, 0.0, 3.2), 900, 1.6, (1.0, 0.80, 0.55), (X0, 0.6, 1.4), "SET_COURT")
area("CT_Rim", (X0 + 2.5, 2.3, 2.8), 400, 1.0, (0.45, 0.65, 1.0), (X0, 0.5, 1.5), "SET_COURT")
area("CT_Fill", (X0 + 1.5, -3.0, 2.0), 260, 2.5, (1.0, 0.55, 0.35), (X0, 0.5, 1.5), "SET_COURT")
area("CT_CalLight", (X0 + 1.55, 1.0, 2.6), 60, 1.0, (1.0, 0.92, 0.80), (X0 + 1.55, 2.58, 2.0), "SET_COURT")
# CELL: moon key through the window (cool), warm bulb fill, a teal bounce; dawn sun is keyed in stage B
area("CELL_Moon", (0.1, 1.55, 2.5), 140, 0.6, (0.45, 0.60, 1.0), (-0.4, 0.2, 0.6), "SET_CELL")
area("CELL_Fill", (0.9, -1.5, 2.3), 110, 1.4, (1.0, 0.72, 0.45), (-0.5, 0.8, 1.0), "SET_CELL")
area("CELL_Rim", (-1.3, -1.5, 2.4), 90, 0.8, (0.35, 0.75, 1.0), (-0.4, 1.2, 1.2), "SET_CELL")
area("CELL_CalFill", (0.2, -0.2, 2.6), 50, 1.2, (1.0, 0.92, 0.82), (-1.6, -0.15, 1.45), "SET_CELL")
area("COR_Light", (3.3, -0.25, 2.8), 150, 1.2, (0.85, 0.90, 1.0), (3.3, -0.25, 0.0), "SET_CELL")
sun = bpy.data.lights.new("DawnSun", 'SUN'); sun.energy = 0.0; sun.color = (1.0, 0.62, 0.30); sun.angle = math.radians(1.5)
sun_o = bpy.data.objects.new("DawnSun", sun); sc.collection.objects.link(sun_o)
d_ = Vector((-0.55, -1.2, -1.0)).normalized(); sun_o.rotation_euler = d_.to_track_quat('-Z', 'Y').to_euler(); tag(sun_o, "SET_CELL")
# volume dust in the cell (density keyed in stage B), bounded box
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.0, -0.1, 1.45)); vol = bpy.context.active_object; vol.name = "CELL_Dust"
vol.scale = (3.15, 3.55, 2.85); bpy.ops.object.transform_apply(scale=True)
vm = bpy.data.materials.new("M_Dust"); vm.use_nodes = True; nt = vm.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
pv = nt.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = 0.025; pv.inputs["Color"].default_value = (1, 1, 1, 1)
nt.links.new(pv.outputs[0], nt.nodes["Material Output"].inputs["Volume"]); vol.data.materials.append(vm)
vol.visible_camera = True; vol.visible_shadow = False; C(vol)
bpy.ops.mesh.primitive_cube_add(size=1, location=(X0 - 2.0, 0.0, 2.2)); vol2 = bpy.context.active_object; vol2.name = "CT_Dust"
vol2.scale = (3.8, 3.0, 3.6); bpy.ops.object.transform_apply(scale=True)
vm2 = vm.copy(); vm2.node_tree.nodes["Principled Volume"].inputs["Density"].default_value = 0.02; vol2.data.materials.append(vm2); K(vol2)
sun2 = bpy.data.lights.new("CT_Sun", 'SUN'); sun2.energy = 3.5; sun2.color = (1.0, 0.82, 0.55); sun2.angle = math.radians(1.0)
so2 = bpy.data.objects.new("CT_Sun", sun2); sc.collection.objects.link(so2)
d2 = Vector((1.0, 0.25, -0.75)).normalized(); so2.rotation_euler = d2.to_track_quat('-Z', 'Y').to_euler(); K(so2)
# cell sun / court sun light only their own islands via light linking is unavailable in all builds: the islands are 30 m apart
# and walled, so each sun is keyed on/off per island in stage B.
for isl, objs in ISL.items():
    pass
sc["X0"] = X0
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("BUILD_OK", OUT)
for r, _ in CAST:
    print("BONES", r.name, {n: tuple(round(x, 3) for x in r.data.bones[n].head_local) for n in ("root", "head", "eye.L", "foot.L", "wrist.L", "pelvis.L")})
