"""VenomMan v001 stage A (from scratch): sets, two characters (one model each), three rigged snakes, props, look.
blender -b --python 01_build.py -- <glb_dir> <out.blend>

Layout (metres, Z up; the MPFB rigs stay at the world origin and move by their root bones):
  ROOM     the man's snake room, origin. Wooden work table centre (0,0), top z=TT (0.90), x -0.9..0.9, y -0.45..0.45.
           He stands behind it (y ~ +0.70) facing -Y (the camera side). Back wall y=2.3 (deep teal) with the
           terrarium counter, the mechanical tally counter and the calendar; window in the left wall (x=-3).
  VESSEL   x=100: a long, gently bending blood-vessel tunnel along +X (radius 0.7), red cells, venom, antibodies.
  OUT      (-40, 0): a sunny sandy yard (sky dome), a wooden crate he sits on; the three snakes strike his forearm.
  LAB      (0, 40): research lab. Bench on the back wall (y=41.6) with the microscope, the vial rack with HIS blood
           vial (glows), a cooler box carrying the DA KRAS FILMS logo; the world-map table in the middle (0, 39.3)."""
import bpy, bmesh, sys, math, random, os, json
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "lib_build.py")).read())
exec(open(os.path.join(HERE, "lib_snake.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
GLB, OUT = a[0], a[1]
PKG = os.path.dirname(HERE)
random.seed(13)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 60
sc.frame_start, sc.frame_end = 1, 2774
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
LOGO_W = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_white.png"
LOGO_D = "/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_dark.png"
TT = 0.90                     # table top
OX = -90.0                    # outdoor yard origin x
VX = 100.0                    # vessel origin x
LY = 40.0                     # lab origin y
sc["TT"] = TT; sc["VX"] = VX; sc["LY"] = LY; sc["OX"] = OX

def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_CHAR, C_ROOM, C_VES, C_LAB, C_PROP, C_SNK, C_OUT = col("CHAR"), col("ROOM"), col("VESSEL"), col("LAB"), col("PROPS"), col("SNAKES"), col("OUT")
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

MAN, MANB = human("Man", 1.0, 0.52, {"asian": 0.05, "caucasian": 0.88, "african": 0.07}, "short02/short02.mhclo",
                  "young_caucasian_male/young_caucasian_male.mhmat", "eyebrow001/eyebrow001.mhclo", height=0.52, weight=0.45,
                  muscle=0.55, clothes=["male_casualsuit06/male_casualsuit06.mhclo", "shoes03/shoes03.mhclo"])
RES, RESB = human("Res", 0.0, 0.42, {"asian": 0.80, "caucasian": 0.15, "african": 0.05}, "ponytail01/ponytail01.mhclo",
                  "young_asian_female/young_asian_female.mhmat", "eyebrow011/eyebrow011.mhclo", height=0.62, weight=0.45,
                  muscle=0.5, clothes=["female_casualsuit01/female_casualsuit01.mhclo", "shoes06/shoes06.mhclo"])
for r, b in ((MAN, MANB), (RES, RESB)):
    bake_keys(b); eye_fix(r)
flatten_chest(MAN, MANB)
eye_group_fix()
EG = bpy.data.node_groups.get("EnhancedEye")
for n in (EG.nodes if EG else []):
    if n.type == 'MATH' and abs(n.inputs[1].default_value - 0.92) < 1e-4: n.inputs[1].default_value = 0.96
for r in (MAN, RES):
    for m in [m for c in r.children if c.type == 'MESH' and "high-poly" in c.name for m in c.data.materials]:
        for n in m.node_tree.nodes:
            if n.type == 'GROUP' and "IrisMajorColor" in n.inputs:
                n.inputs["IrisMajorColor"].default_value = (0.13, 0.07, 0.03, 1) if r is RES else (0.05, 0.16, 0.30, 1)
                n.inputs["IrisMinorColor"].default_value = (0.05, 0.03, 0.01, 1) if r is RES else (0.02, 0.06, 0.12, 1)
HAIRC = {MAN: (0.26, 0.14, 0.06), RES: (0.04, 0.03, 0.025)}
for rig, c_ in HAIRC.items():
    for c in rig.children:
        if c.type == 'MESH' and any(k in c.name.lower() for k in ("short", "bob", "ponytail", "eyebrow")):
            for m in c.data.materials: tint(m, c_)
for b, t in ((MANB, (1.0, 0.84, 0.70)), (RESB, (1.0, 0.88, 0.78))):
    for m in b.data.materials: tint(m, t)
for rig in (MAN, RES):
    for c in rig.children:
        if c.type == 'MESH' and "teeth" in c.name:
            for m in c.data.materials: tint(m, (1.5, 1.45, 1.4))
# garments: the man's red tee with the logo, the researcher's teal scrubs (00_textures.py)
def retex(obj, path, nm):
    im = bpy.data.images.load(path); im.name = nm
    for m in obj.data.materials:
        for nd in m.node_tree.nodes:
            if nd.type == 'TEX_IMAGE' and nd.image and "diffuse" in nd.image.name.lower(): nd.image = im
            if nd.type == 'NORMAL_MAP': nd.inputs["Strength"].default_value = 0.5
M_CL = [c for c in MAN.children if c.type == 'MESH' and "casualsuit06" in c.name][0]; M_CL.name = "Man.clothes"
R_CL = [c for c in RES.children if c.type == 'MESH' and "casualsuit01" in c.name][0]; R_CL.name = "Res.clothes"
retex(M_CL, os.path.join(PKG, "assets/tex/man_tee_diffuse.png"), "man_tee_diffuse")
retex(R_CL, os.path.join(PKG, "assets/tex/res_top_diffuse.png"), "res_top_diffuse")
# the tee hangs from the pelvis, not the thighs: seated, a thigh-weighted hem was pulled into the crotch (a leotard look).
# Tee vertices are found by their texture colour (red), and their thigh weights move to the pelvis bone of that side.
def tee_off_thighs(cl, img_path):
    im = bpy.data.images.load(img_path, check_existing=True); W_, H_ = im.size; px = im.pixels[:]
    uvl = cl.data.uv_layers.active.data; red = set()
    for poly in cl.data.polygons:
        for li in poly.loop_indices:
            u, v = uvl[li].uv; x = min(W_ - 1, max(0, int(u % 1.0 * W_))); y = min(H_ - 1, max(0, int(v % 1.0 * H_)))
            k = 4 * (y * W_ + x); r, g, b = px[k], px[k + 1], px[k + 2]
            if r > 0.35 and r > 2.0 * g and r > 2.0 * b: red.add(cl.data.loops[li].vertex_index)
    vg = cl.vertex_groups; moved = 0
    for vi in red:
        v = cl.data.vertices[vi]
        for s_ in "LR":
            w = 0.0
            for nm in ("upperleg01." + s_, "upperleg02." + s_):
                g = vg.get(nm)
                if g is None: continue
                try: w += g.weight(vi); g.remove([vi])
                except RuntimeError: pass
            if w > 0:
                pg = vg.get("pelvis." + s_) or vg.new(name="pelvis." + s_); pg.add([vi], w, 'ADD'); moved += 1
    print("TEE_OFF_THIGHS", len(red), "tee verts,", moved, "re-weighted")
def tee_tucked(cl, img_path, z_top=1.045, z_bot=1.040, belt=0.022):
    """the tee's lowest band (below the hip joints, rest pose) reads as the jeans' waistband, as if the tee is tucked in:
    seated, that band was the red V between his thighs"""
    im = bpy.data.images.load(img_path, check_existing=True); W_, H_ = im.size; px = im.pixels[:]
    uvl = cl.data.uv_layers.active.data; red = set()
    for poly in cl.data.polygons:
        for li in poly.loop_indices:
            u, v = uvl[li].uv; x = min(W_ - 1, max(0, int(u % 1.0 * W_))); y = min(H_ - 1, max(0, int(v % 1.0 * H_)))
            k = 4 * (y * W_ + x)
            if px[k] > 0.35 and px[k] > 2.0 * px[k + 1] and px[k] > 2.0 * px[k + 2]: red.add(cl.data.loops[li].vertex_index)
    at = cl.data.attributes.new("tee_hem", 'FLOAT', 'POINT'); bt_ = cl.data.attributes.new("tee_belt", 'FLOAT', 'POINT')
    for v in cl.data.vertices:
        at.data[v.index].value = (min(1.0, max(0.0, (z_top - v.co.z) / (z_top - z_bot))) if v.index in red else 0.0)
        bt_.data[v.index].value = (1.0 if (v.index in red and z_top - belt <= v.co.z <= z_top) else 0.0)
    for m in cl.data.materials:
        nt = m.node_tree; pr = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
        lk = pr.inputs["Base Color"].links
        if not lk: continue
        src = lk[0].from_socket
        an = nt.nodes.new("ShaderNodeAttribute"); an.attribute_name = "tee_hem"
        ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 300.0
        dn = nt.nodes.new("ShaderNodeMix"); dn.data_type = 'RGBA'; dn.inputs["A"].default_value = (0.10, 0.17, 0.30, 1); dn.inputs["B"].default_value = (0.20, 0.30, 0.48, 1)
        nt.links.new(ns.outputs["Fac"], dn.inputs["Factor"])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
        nt.links.new(an.outputs["Fac"], mx.inputs["Factor"]); nt.links.new(src, mx.inputs["A"]); nt.links.new(dn.outputs["Result"], mx.inputs["B"])
        ab = nt.nodes.new("ShaderNodeAttribute"); ab.attribute_name = "tee_belt"            # a dark leather belt at the tuck
        mb = nt.nodes.new("ShaderNodeMix"); mb.data_type = 'RGBA'; mb.inputs["B"].default_value = (0.05, 0.03, 0.02, 1)
        nt.links.new(ab.outputs["Fac"], mb.inputs["Factor"]); nt.links.new(mx.outputs["Result"], mb.inputs["A"])
        nt.links.new(mb.outputs["Result"], pr.inputs["Base Color"])
    print("TEE_TUCKED", sum(1 for d in at.data if d.value > 0.5))
tee_off_thighs(M_CL, os.path.join(PKG, "assets/tex/man_tee_diffuse.png"))
tee_tucked(M_CL, os.path.join(PKG, "assets/tex/man_tee_diffuse.png"))
for rig in (MAN, RES):
    for c in rig.children:
        if c.type == 'MESH' and ("clothes" in c.name or "shoes" in c.name):
            so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
            i = c.modifiers.find("solid")
            while i > c.modifiers.find("Armature") + 1:
                c.modifiers.move(i, i - 1); i -= 1
    for c in rig.children: to_col(c, C_CHAR)
    to_col(rig, C_CHAR)
# the man's hair greys over the 20 years: a mix factor on the hair + eyebrow materials (keyed in stage B)
for c in MAN.children:
    if c.type == 'MESH' and any(k in c.name.lower() for k in ("short", "eyebrow")):
        for m in c.data.materials:
            for nd in list(m.node_tree.nodes):
                if nd.type == 'MIX' and nd.data_type == 'RGBA' and nd.blend_type == 'MULTIPLY':
                    mx = m.node_tree.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'
                    mx.inputs['B'].default_value = (0.62, 0.60, 0.58, 1); mx.inputs['Factor'].default_value = 0.0
                    out = list(nd.outputs['Result'].links)
                    m.node_tree.links.new(nd.outputs['Result'], mx.inputs['A'])
                    for lk in out: m.node_tree.links.new(mx.outputs['Result'], lk.to_socket)
                    mx.name = "AGE_MIX"

# ================================================================== materials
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

def tiles(name, c1, c2, mortar, scale=3.0):
    m = mat(name, c1, rough=0.35, coat=0.2)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = scale; br.offset = 0.0
    br.inputs["Color1"].default_value = (*c1, 1); br.inputs["Color2"].default_value = (*c2, 1)
    br.inputs["Mortar"].default_value = (*mortar, 1); br.inputs["Mortar Size"].default_value = 0.01
    br.inputs["Brick Width"].default_value = 0.5; br.inputs["Row Height"].default_value = 0.5
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.2; bp.inputs["Distance"].default_value = 0.004
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m

def emis(name, c, s):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*c, 1); e.inputs["Strength"].default_value = s
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m

def glass(name, tint=(0.9, 0.97, 1.0), rough=0.03, alpha=0.04):
    """bright, clear stylised glass: thin and see-through (no dark refraction inside jars and barrels), glossy highlights"""
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*tint, 1); p.inputs["Roughness"].default_value = rough
    p.inputs["Transmission Weight"].default_value = 1.0; p.inputs["IOR"].default_value = 1.05
    p.inputs["Coat Weight"].default_value = 0.6; p.inputs["Coat IOR"].default_value = 1.5
    return m
def glass_old(name, tint=(0.9, 0.97, 1.0), rough=0.05, alpha=0.04):
    """clear glass that reads as glass without caustic darkness: thin glossy coat over transparency"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL': N.remove(n)
    gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = rough; gl.inputs["Color"].default_value = (*tint, 1)
    tr = N.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (*tint, 1)
    fr = N.new("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.45
    mx = N.new("ShaderNodeMixShader"); ad = N.new("ShaderNodeMath"); ad.operation = 'ADD'; ad.inputs[1].default_value = alpha
    nt.links.new(fr.outputs[0], ad.inputs[0]); nt.links.new(ad.outputs[0], mx.inputs["Fac"])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
    m.blend_method = 'BLEND' if hasattr(m, "blend_method") else None
    return m

M_WALL = noisy("M_Wall", (0.01, 0.20, 0.24), (0.02, 0.26, 0.30), scale=6, rough=0.7, bump=0.05)          # deep teal
M_WALL2 = noisy("M_Wall2", (0.30, 0.05, 0.02), (0.36, 0.08, 0.03), scale=6, rough=0.7, bump=0.05)         # terracotta
M_FLOOR = tiles("M_Floor", (0.48, 0.20, 0.07), (0.42, 0.16, 0.05), (0.20, 0.08, 0.03), scale=2.2)
M_TABLE = woodmat("M_Table", (0.38, 0.14, 0.03), (0.26, 0.09, 0.02))
M_COUNTER = woodmat("M_Counter", (0.20, 0.08, 0.02), (0.14, 0.05, 0.01))
M_STEEL = mat("M_Steel", (0.78, 0.80, 0.84), rough=0.22, metal=1.0)
M_BLACK = mat("M_Black", (0.015, 0.015, 0.018), rough=0.35, coat=0.3)
M_WHITE = mat("M_White", (0.85, 0.86, 0.88), rough=0.35, coat=0.2)
M_RED = mat("M_Red", (0.70, 0.03, 0.02), rough=0.35, coat=0.3)
M_GLASS = glass("M_Glass")
M_MEMBRANE = mat("M_Membrane", (0.92, 0.88, 0.70), rough=0.45, sss=0.2)
M_VENOM = mat("M_Venom", (0.95, 0.75, 0.05), rough=0.08, emit=((1.0, 0.75, 0.05), 1.5))
M_VENOMGLOW = emis("M_VenomGlow", (0.85, 1.0, 0.15), 4.0)
M_RUBBER = mat("M_Rubber", (0.80, 0.08, 0.04), rough=0.6)
M_SOIL = noisy("M_Soil", (0.12, 0.06, 0.02), (0.22, 0.12, 0.05), scale=30, rough=0.95, bump=0.4)
M_FANG = mat("M_Fang", (0.96, 0.94, 0.86), rough=0.25, coat=0.5)
M_TONGUE = mat("M_Tongue", (0.06, 0.015, 0.02), rough=0.3, coat=0.4)
M_RATTLE = noisy("M_RattleKer", (0.45, 0.33, 0.20), (0.62, 0.50, 0.33), scale=60, rough=0.4, bump=0.2)
M_SKY = emis("M_Sky", (0.45, 0.75, 1.0), 2.5)
M_PAGE = mat("M_Page", (0.92, 0.92, 0.88), rough=0.8)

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

def lathe(name, prof, m, segs=48, c=None):
    """surface of revolution around Z from a profile [(r, z)]"""
    bm = bmesh.new(); rings = []
    for r, z in prof:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)])
    for k in range(len(rings) - 1):
        for i in range(segs):
            j = (i + 1) % segs; bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); (c or bpy.context.collection).objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return o

def logo_plane(name, path, width, loc, rot, c):
    im = bpy.data.images.load(path); im.name = os.path.basename(path)
    m = bpy.data.materials.new("M_" + name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im; tx.interpolation = 'Cubic'
    nt.links.new(tx.outputs["Color"], p.inputs["Base Color"]); nt.links.new(tx.outputs["Alpha"], p.inputs["Alpha"])
    p.inputs["Roughness"].default_value = 0.5
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = (width, width * im.size[1] / im.size[0], 1)
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m); to_col(o, c)
    return o

# ================================================================== ROOM
fl = box("ROOM_Floor", (8, 8, 0.1), (0, 0, -0.05), M_FLOOR, bevel=0); to_col(fl, C_ROOM)
bw = box("ROOM_BackWall", (6.4, 0.15, 3.2), (0, 2.38, 1.6), M_WALL, bevel=0); to_col(bw, C_ROOM)
rw = box("ROOM_RightWall", (0.15, 5.0, 3.2), (3.1, 0.0, 1.6), M_WALL2, bevel=0); to_col(rw, C_ROOM)
# left wall with a window (x=-3)
pieces = [box("lw", (0.15, 2.2, 3.2), (-3.1, -1.4, 1.6), M_WALL2, bevel=0), box("lw", (0.15, 1.2, 3.2), (-3.1, 1.85, 1.6), M_WALL2, bevel=0),
          box("lw", (0.15, 1.3, 1.0), (-3.1, 0.35, 0.5), M_WALL2, bevel=0), box("lw", (0.15, 1.3, 0.8), (-3.1, 0.35, 2.8), M_WALL2, bevel=0)]
lw = join(pieces, "ROOM_LeftWall"); to_col(lw, C_ROOM)
wf = [box("wf", (0.12, 1.34, 0.06), (-3.05, 0.35, 1.0), M_WHITE, bevel=0.005), box("wf", (0.12, 1.34, 0.06), (-3.05, 0.35, 2.4), M_WHITE, bevel=0.005),
      box("wf", (0.12, 0.06, 1.44), (-3.05, -0.3, 1.7), M_WHITE, bevel=0.005), box("wf", (0.12, 0.06, 1.44), (-3.05, 1.0, 1.7), M_WHITE, bevel=0.005),
      box("wf", (0.08, 0.04, 1.4), (-3.05, 0.35, 1.7), M_WHITE, bevel=0.005)]
WF = join(wf, "ROOM_WindowFrame"); to_col(WF, C_ROOM)
sky = box("ROOM_WindowSky", (0.02, 3.0, 2.5), (-3.6, 0.35, 1.7), M_SKY, bevel=0); to_col(sky, C_ROOM)
ceil_ = box("ROOM_Ceiling", (6.4, 5.0, 0.1), (0, 0, 3.25), noisy("M_Ceil", (0.75, 0.72, 0.65), (0.8, 0.78, 0.7), scale=10), bevel=0); to_col(ceil_, C_ROOM)
# table
tp = [box("t", (1.8, 0.9, 0.05), (0, 0, TT - 0.025), M_TABLE, bevel=0.008)]
for x in (-0.82, 0.82):
    for y in (-0.38, 0.38):
        tp.append(box("t", (0.06, 0.06, TT - 0.05), (x, y, (TT - 0.05) / 2), M_TABLE, bevel=0.004))
tp.append(box("t", (1.6, 0.03, 0.08), (0, -0.40, TT - 0.09), M_TABLE, bevel=0.003))
tp.append(box("t", (1.6, 0.03, 0.08), (0, 0.40, TT - 0.09), M_TABLE, bevel=0.003))
TABLE = join(tp, "ROOM_Table"); to_col(TABLE, C_ROOM)
# a green cutting mat (where the jar and the tray stand)
mt = box("ROOM_Mat", (1.1, 0.55, 0.004), (-0.1, -0.08, TT + 0.002), mat("M_Mat", (0.10, 0.38, 0.80), rough=0.6), bevel=0.002); to_col(mt, C_ROOM)
# back counter with three terrariums (lit, plants inside)
ct = box("ROOM_Counter", (5.2, 0.6, 0.95), (0, 1.95, 0.475), M_COUNTER, bevel=0.01); to_col(ct, C_ROOM)
M_TERRA_LIGHT = emis("M_TerraLight", (1.0, 0.92, 0.7), 6.0)
plant_src = None
try:
    with bpy.data.libraries.load(os.path.join(GLB, "../ph/potted_plant_02/potted_plant_02_1k.blend"), link=False) as (src, dst):
        dst.objects = [n for n in src.objects]
    plant_src = [o for o in dst.objects if o and o.type == 'MESH']
except Exception as e:
    print("PLANT load failed", e)
for i, x in enumerate((-1.7, 0.0, 1.7)):
    tg = [box("tg", (1.2, 0.5, 0.03), (x, 1.95, 0.97), M_BLACK, bevel=0.003),
          box("tg", (1.2, 0.5, 0.03), (x, 1.95, 1.62), M_BLACK, bevel=0.003)]
    for dx in (-0.585, 0.585):
        tg.append(box("tg", (0.03, 0.5, 0.66), (x + dx, 1.95, 1.295), M_BLACK, bevel=0.003))
    fr = join(tg, "ROOM_TerraFrame%d" % i); to_col(fr, C_ROOM)
    gl = box("ROOM_TerraGlass%d" % i, (1.14, 0.004, 0.62), (x, 1.705, 1.295), M_GLASS, bevel=0); to_col(gl, C_ROOM)
    so = box("ROOM_TerraSoil%d" % i, (1.14, 0.46, 0.06), (x, 1.96, 1.015), M_SOIL, bevel=0.01); to_col(so, C_ROOM)
    lt = box("ROOM_TerraLamp%d" % i, (1.0, 0.06, 0.012), (x, 1.95, 1.60), M_TERRA_LIGHT, bevel=0); to_col(lt, C_ROOM)
    if plant_src:
        for k, dx in enumerate((-0.35, 0.3)):
            for po in plant_src:
                cp = po.copy(); cp.data = po.data; C_ROOM.objects.link(cp)
                cp.location = (x + dx, 2.0, 1.04); cp.scale = (0.75, 0.75, 0.75); cp.rotation_euler = (0, 0, random.uniform(0, 6))
                soften(cp, rough_min=0.4)
# the mechanical tally counter on the back wall (3 number drums), right of where his head is
def digit_drum(name, loc, r, w, mtxt):
    parts = []
    d = cyl(name + "_drum", r, w, loc, M_WHITE, rot=(0, math.radians(90), 0), verts=40); parts.append(d)
    for k in range(10):
        bpy.ops.object.text_add(location=(0, 0, 0)); t = bpy.context.active_object
        t.data.body = str(k); t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'; t.data.size = r * 1.05
        t.data.extrude = 0.0006
        bpy.ops.object.convert(target='MESH'); t = bpy.context.active_object
        ang = 2 * math.pi * k / 10
        # digit k faces -Y (toward the room) when the drum is rotated by -ang about X
        t.rotation_euler = (math.radians(90) + ang, 0, 0)
        t.location = Vector(loc) + Vector((0, -math.cos(ang) * (r + 0.0012), math.sin(ang) * (r + 0.0012)))
        t.data.materials.clear(); t.data.materials.append(mtxt); parts.append(t)
    o = join(parts, name)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.data.transform(Matrix.Translation(-Vector(loc))); o.location = Vector(loc)
    to_col(o, C_ROOM); return o
CNT = Vector((0.95, 2.29, 1.72))
cb = box("ROOM_CounterBox", (0.56, 0.10, 0.26), (CNT.x, CNT.y + 0.02, CNT.z), mat("M_CounterBody", (0.75, 0.42, 0.02), rough=0.3, metal=0.6), bevel=0.012)
to_col(cb, C_ROOM)
fm = box("ROOM_CounterFace", (0.46, 0.012, 0.17), (CNT.x, CNT.y - 0.035, CNT.z), M_BLACK, bevel=0.004); to_col(fm, C_ROOM)
# a lit 3-digit tally display (amber digits on the black face); one text mesh per digit value per slot,
# shown/hidden in stage B as the count rolls (the old number drums wrapped their glyphs unreliably)
M_DIGIT = emis("M_Digit", (1.0, 0.55, 0.05), 6.0)
for k, dx in enumerate((-0.14, 0.0, 0.14)):
    for v in range(10):
        bpy.ops.object.text_add(location=(0, 0, 0)); t = bpy.context.active_object
        t.data.body = str(v); t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'; t.data.size = 0.15; t.data.extrude = 0.001
        bpy.ops.object.convert(target='MESH'); t = bpy.context.active_object
        t.name = "ROOM_Dig%d_%d" % (k, v); t.data.materials.clear(); t.data.materials.append(M_DIGIT)
        t.rotation_euler = (math.radians(90), 0, 0); t.location = (CNT.x + dx, CNT.y - 0.043, CNT.z)
        to_col(t, C_ROOM)
sc["CNT"] = tuple(CNT)
# calendar (12 pages, each a thin sheet with a red header band and a day grid; they tear off in the montage)
CAL = Vector((-0.95, 2.29, 1.70))
calm = bpy.data.materials.new("M_CalPage"); calm.use_nodes = True; nt = calm.node_tree; p = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["UV"], sep.inputs[0])
gt = nt.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.78; nt.links.new(sep.outputs[1], gt.inputs[0])
ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 7.0
ck.inputs["Color1"].default_value = (0.92, 0.92, 0.88, 1); ck.inputs["Color2"].default_value = (0.80, 0.82, 0.85, 1)
nt.links.new(tc.outputs["UV"], ck.inputs["Vector"])
mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs["B"].default_value = (0.75, 0.04, 0.03, 1)
nt.links.new(gt.outputs[0], mx.inputs["Factor"]); nt.links.new(ck.outputs["Color"], mx.inputs["A"]); nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
p.inputs["Roughness"].default_value = 0.8
cbk = box("ROOM_CalBack", (0.42, 0.01, 0.55), (CAL.x, CAL.y + 0.0, CAL.z), M_COUNTER, bevel=0.003); to_col(cbk, C_ROOM)
PAGES = []
for k in range(12):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    pg = bpy.context.active_object; pg.name = "ROOM_CalPage%02d" % k
    pg.scale = (0.40, 0.52, 1); bpy.ops.object.transform_apply(scale=True)
    pg.data.transform(Matrix.Translation((0, -0.26, 0)))           # pivot at the top edge (binding)
    pg.rotation_euler = (math.radians(90), 0, 0)
    pg.location = (CAL.x, CAL.y - 0.008 - 0.0012 * (12 - k), CAL.z + 0.26)
    pg.data.materials.append(calm); to_col(pg, C_ROOM); PAGES.append(pg.name)
sc["PAGES"] = PAGES
# jar with a membrane (venom collection) on the mat
JAR = Vector((-0.30, -0.16, TT + 0.004))
jar = lathe("ROOM_Jar", [(0.0, 0.0), (0.050, 0.0), (0.053, 0.004), (0.053, 0.095), (0.050, 0.100), (0.050, 0.108), (0.054, 0.110), (0.054, 0.118),
                         (0.049, 0.118), (0.049, 0.110), (0.046, 0.102), (0.048, 0.006), (0.0, 0.006)], M_GLASS, c=C_PROP)
jar.location = JAR
mem = lathe("ROOM_JarMembrane", [(0.0, 0.1215), (0.040, 0.121), (0.055, 0.1195), (0.057, 0.114), (0.056, 0.108)], M_MEMBRANE, c=C_PROP)
mem.location = JAR; mem.visible_shadow = False
rim = lathe("ROOM_JarRim", [(0.056, 0.106), (0.059, 0.107), (0.059, 0.118), (0.056, 0.119)], M_RED, c=C_PROP); rim.location = JAR
pool = lathe("ROOM_VenomPool", [(0.0, 0.0065), (0.0455, 0.0065), (0.0455, 0.016), (0.0, 0.0175)], M_VENOM, c=C_PROP)
pool.location = JAR
pool.data.transform(Matrix.Translation((0, 0, -0.0065)))
pool.location = JAR + Vector((0, 0, 0.0065)); pool.scale = (1, 1, 0.05)
sc["JAR"] = tuple(JAR)
# venom drops (fall from the fangs into the jar; keyed in stage B)
for k in range(4):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0065, segments=16, ring_count=10, location=JAR + Vector((0, 0, 0.12)))
    d = bpy.context.active_object; d.name = "ROOM_Drop%d" % k; d.scale = (1, 1, 1.5); d.data.materials.append(mat("M_DropGlow", (0.95, 0.85, 0.1), rough=0.05, emit=((1.0, 0.85, 0.1), 3.0))); to_col(d, C_PROP)
    bpy.ops.object.shade_smooth()
# the syringe (origin at the barrel centre; local +X toward the needle). Barrel 1 ml-ish, scaled up for readability.
SYR_L = 0.085; SYR_R = 0.0075
def syringe():
    parts = []
    M_BARREL = mat("M_SyringeBarrel", (0.92, 0.95, 1.0), rough=0.15, coat=0.5, alpha=1.0)
    pb_ = M_BARREL.node_tree.nodes["Principled BSDF"]; pb_.inputs["Alpha"].default_value = 0.45
    # printed dose marks along the barrel (thin dark rings)
    tcb = M_BARREL.node_tree.nodes.new("ShaderNodeTexCoord"); spb = M_BARREL.node_tree.nodes.new("ShaderNodeSeparateXYZ")
    M_BARREL.node_tree.links.new(tcb.outputs["Object"], spb.inputs[0])
    mlb = M_BARREL.node_tree.nodes.new("ShaderNodeMath"); mlb.operation = 'MULTIPLY'; mlb.inputs[1].default_value = 180.0
    M_BARREL.node_tree.links.new(spb.outputs["Z"], mlb.inputs[0])
    frb = M_BARREL.node_tree.nodes.new("ShaderNodeMath"); frb.operation = 'FRACT'; M_BARREL.node_tree.links.new(mlb.outputs[0], frb.inputs[0])
    ltb = M_BARREL.node_tree.nodes.new("ShaderNodeMath"); ltb.operation = 'LESS_THAN'; ltb.inputs[1].default_value = 0.12
    M_BARREL.node_tree.links.new(frb.outputs[0], ltb.inputs[0])
    mxb_ = M_BARREL.node_tree.nodes.new("ShaderNodeMix"); mxb_.data_type = 'RGBA'; mxb_.inputs["A"].default_value = (0.92, 0.95, 1.0, 1); mxb_.inputs["B"].default_value = (0.05, 0.08, 0.2, 1)
    M_BARREL.node_tree.links.new(ltb.outputs[0], mxb_.inputs["Factor"]); M_BARREL.node_tree.links.new(mxb_.outputs["Result"], pb_.inputs["Base Color"])
    mxa = M_BARREL.node_tree.nodes.new("ShaderNodeMath"); mxa.operation = 'MAXIMUM'; mxa.inputs[1].default_value = 0.45
    M_BARREL.node_tree.links.new(ltb.outputs[0], mxa.inputs[0]); M_BARREL.node_tree.links.new(mxa.outputs[0], pb_.inputs["Alpha"])
    barrel = lathe("syr_barrel", [(SYR_R, -SYR_L / 2), (SYR_R, SYR_L / 2), (SYR_R * 0.55, SYR_L / 2 + 0.004), (SYR_R * 0.3, SYR_L / 2 + 0.006)], M_BARREL)
    barrel.rotation_euler = (0, math.radians(90), 0); parts.append(barrel)
    fl_ = box("syr_flange", (0.004, 0.034, 0.016), (-SYR_L / 2 - 0.001, 0, 0), M_WHITE, bevel=0.002); parts.append(fl_)
    hub = cyl("syr_hub", 0.0028, 0.012, (SYR_L / 2 + 0.010, 0, 0), mat("M_Hub", (0.05, 0.45, 0.85), rough=0.3), rot=(0, math.radians(90), 0), verts=16); parts.append(hub)
    ndl = cyl("syr_needle", 0.0005, 0.032, (SYR_L / 2 + 0.032, 0, 0), M_STEEL, rot=(0, math.radians(90), 0), verts=8); parts.append(ndl)
    o = join(parts, "Syringe")
    def bake(ob):                       # local axes = world axes, origin at the barrel centre (world 0): +X = needle
        bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bake(o)
    to_col(o, C_PROP)
    # the venom fill (scaled along X from the needle end, keyed) and the plunger (moves with the fill)
    fill = cyl("SyringeFill", SYR_R * 0.86, 1.0, (0, 0, 0), M_VENOM, rot=(0, math.radians(90), 0), verts=24)
    bpy.ops.object.transform_apply(rotation=True)
    fill.data.transform(Matrix.Translation((-0.5, 0, 0)))        # origin at the needle end, extends to -X
    fill.location = (SYR_L / 2 - 0.002, 0, 0); fill.scale = (0.02, 1, 1); fill.parent = o; to_col(fill, C_PROP)
    pr = [cyl("pl_rod", 0.0022, 0.07, (-0.035, 0, 0), M_WHITE, rot=(0, math.radians(90), 0), verts=12),
          cyl("pl_head", SYR_R * 0.9, 0.004, (0.0, 0, 0), M_RUBBER, rot=(0, math.radians(90), 0), verts=24),
          cyl("pl_thumb", 0.009, 0.003, (-0.07, 0, 0), M_WHITE, rot=(0, math.radians(90), 0), verts=24)]
    pl = join(pr, "SyringePlunger"); bake(pl); pl.parent = o; to_col(pl, C_PROP)
    return o, fill, pl
SYR, SYRF, SYRP = syringe()
SYR.location = (0.20, -0.22, TT + 0.0095); SYR.rotation_euler = (0, 0, math.radians(200))
sc["SYR_L"] = SYR_L
# a steel tray under the syringe
tr = box("ROOM_Tray", (0.20, 0.10, 0.006), (0.20, -0.22, TT + 0.003), M_STEEL, bevel=0.003); to_col(tr, C_ROOM)
# snake hook leaning in the corner, a vial rack and a lamp: life on the table
hook = [cyl("hk", 0.008, 1.1, (2.7, 1.5, 0.56), M_STEEL, rot=(math.radians(8), 0, 0), verts=12),
        cyl("hkg", 0.014, 0.25, (2.7, 1.42, 0.12), M_BLACK, rot=(math.radians(8), 0, 0), verts=12)]
HK = join(hook, "ROOM_Hook"); to_col(HK, C_ROOM)
lamp = [cyl("lb", 0.09, 0.02, (-0.80, 0.34, TT + 0.01), M_BLACK, verts=24), cyl("la", 0.008, 0.40, (-0.80, 0.34, TT + 0.22), M_STEEL, verts=12)]
LMP = join(lamp, "ROOM_LampBase"); to_col(LMP, C_ROOM)
shade_ = lathe("ROOM_LampShade", [(0.02, 0.0), (0.09, -0.10), (0.095, -0.11)], mat("M_Shade", (0.02, 0.25, 0.75), rough=0.3, metal=0.3), c=C_ROOM)
shade_.location = (-0.80, 0.22, TT + 0.48); shade_.rotation_euler = (math.radians(-35), 0, 0)
bulb = cyl("ROOM_LampBulb", 0.03, 0.01, (-0.80, 0.20, TT + 0.42), emis("M_Bulb", (1.0, 0.85, 0.6), 15.0), verts=16); to_col(bulb, C_ROOM)

# ================================================================== SNAKES (rigged)
SNK = {}
for nm, L_, R_s, k in (("Cobra", 1.9, 0.030, "cobra"), ("Mamba", 2.3, 0.024, "mamba"), ("Rattle", 1.35, 0.036, "rattle")):
    sp = SnakeSpec(nm, L_, R_s, k)
    S = build_snake(sp, {"body": snake_material("M_Snake" + nm, k, sp.hl / sp.L), "eye": eye_material("M_SnakeEye" + nm, k),
                         "fang": M_FANG, "tongue": M_TONGUE, "rattle": M_RATTLE}, C_SNK)
    SNK[nm] = S
# small map snakes for the lab ending (one of each kind)
for nm, L_, R_s, k in (("MapCobra", 0.40, 0.0075, "cobra"), ("MapMamba", 0.45, 0.006, "mamba"), ("MapRattle", 0.30, 0.0085, "rattle")):
    sp = SnakeSpec(nm, L_, R_s, k)
    S = build_snake(sp, {"body": bpy.data.materials["M_Snake" + nm[3:]], "eye": bpy.data.materials["M_SnakeEye" + nm[3:]],
                         "fang": M_FANG, "tongue": M_TONGUE, "rattle": M_RATTLE}, C_LAB)

# ================================================================== VESSEL (x = VX)
def vpath(t):
    """vessel centre line, t in metres along +X from VX"""
    return Vector((VX + t, 0.9 * math.sin(t / 4.0) + 0.25 * math.sin(t / 1.7), 0.5 * math.sin(t / 3.1)))
sc["VLEN"] = 30.0
VR = 0.70
def vessel_tube():
    bm = bmesh.new(); n = 40; segs = 300; rings = []
    rng_ = random.Random(5)
    ph = [rng_.uniform(0, 6) for _ in range(6)]
    for k in range(segs + 1):
        t = -2.0 + 34.0 * k / segs
        c = vpath(t); d = (vpath(t + 0.05) - vpath(t - 0.05)).normalized()
        up = Vector((0, 0, 1)); x = d.cross(up).normalized(); z = x.cross(d).normalized()
        ring = []
        for i in range(n):
            a = 2 * math.pi * i / n
            rr = VR * (1 + 0.06 * math.sin(3 * a + t * 1.3 + ph[0]) + 0.04 * math.sin(5 * a - t * 0.9 + ph[1]) + 0.05 * math.sin(t * 0.8 + ph[2]))
            ring.append(bm.verts.new(c + (x * math.cos(a) + z * math.sin(a)) * rr))
        rings.append(ring)
    for k in range(segs):
        for i in range(n):
            j = (i + 1) % n; bm.faces.new((rings[k][j], rings[k][i], rings[k + 1][i], rings[k + 1][j]))
    me = bpy.data.meshes.new("VES_Tube"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("VES_Tube", me); C_VES.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    return o
TUBE = vessel_tube()
mw = bpy.data.materials.new("M_VesselWall"); mw.use_nodes = True; nt = mw.node_tree; p = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord")
vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 9.0; vo.feature = 'DISTANCE_TO_EDGE'
nt.links.new(tc.outputs["Object"], vo.inputs["Vector"])
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.30, 0.01, 0.03, 1); cr.color_ramp.elements[0].position = 0.0
cr.color_ramp.elements[1].color = (0.80, 0.10, 0.14, 1); cr.color_ramp.elements[1].position = 0.12
nt.links.new(vo.outputs["Distance"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.02
nt.links.new(vo.outputs["Distance"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
p.inputs["Roughness"].default_value = 0.25; p.inputs["Coat Weight"].default_value = 0.6
p.inputs["Subsurface Weight"].default_value = 0.3; p.inputs["Subsurface Radius"].default_value = (1.0, 0.2, 0.1); p.inputs["Subsurface Scale"].default_value = 0.05
TUBE.data.materials.append(mw)
# red blood cell (biconcave disc from a revolved profile)
prof = []
for i in range(25):
    u = i / 24.0; r = 0.13 * u
    h = 0.5 * 0.13 * (0.20 + 2.0 * u * u - 1.12 * u ** 4) * math.sqrt(max(0.0, 1 - u * u)) * 2.0
    prof.append((r, h))
rbc_prof = [(r, h) for r, h in prof] + [(r, -h) for r, h in reversed(prof)]
M_RBC = mat("M_RBC", (0.75, 0.04, 0.05), rough=0.3, coat=0.4, sss=0.2)
RBC = lathe("VES_RBC", rbc_prof, M_RBC, segs=40, c=C_VES)
# venom molecule: a lumpy core with spikes (glowing yellow-green)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.05, location=(0, 0, 0)); vm = bpy.context.active_object
for v in vm.data.vertices:
    v.co *= 1 + 0.18 * math.sin(v.co.x * 90) * math.sin(v.co.y * 80)
spk = []
for k in range(14):
    d = Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized()
    bpy.ops.mesh.primitive_cone_add(radius1=0.014, radius2=0.002, depth=0.05, location=d * 0.065)
    cn = bpy.context.active_object; cn.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); spk.append(cn)
VEN = join([vm] + spk, "VES_Venom"); VEN.data.materials.append(mat("M_VenomMol", (0.70, 0.95, 0.05), rough=0.3, emit=((0.75, 1.0, 0.1), 2.5)))
bpy.ops.object.shade_smooth(); to_col(VEN, C_VES)
VEN_GREY = mat("M_VenomDead", (0.30, 0.32, 0.30), rough=0.5)
# antibody: a Y of bead-chain domains (two heavy+light arms, a stem), glowing cyan
def antibody(name, m):
    beads = []
    def chain(p0, p1, n, r):
        for k in range(n):
            u = k / max(1, n - 1); p = Vector(p0).lerp(Vector(p1), u)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=12, ring_count=8, location=p)
            b = bpy.context.active_object; b.scale = (1, 1, 1.25); beads.append(b)
    # a bold, readable Y: a thick stem and two thick arms (fused beads), 1.5x the earlier size
    chain((0, 0, -0.11), (0, 0, 0.0), 6, 0.024)
    for sx in (1, -1):
        chain((sx * 0.012, 0, 0.014), (sx * 0.085, 0, 0.100), 6, 0.022)
    o = join(beads, name); o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
M_AB = mat("M_Antibody", (0.02, 0.55, 1.0), rough=0.25, emit=((0.05, 0.55, 1.0), 2.2))
M_AB2 = mat("M_AntibodyGold", (0.95, 0.38, 0.0), rough=0.2, metal=0.5, emit=((1.0, 0.32, 0.0), 1.6))
AB = antibody("VES_Antibody", M_AB); to_col(AB, C_VES)
AB2 = antibody("VES_AntibodyGold", M_AB2); to_col(AB2, C_VES)
# B cell (plasma cell) that releases the antibodies: a ruffled purple sphere
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=0.30, location=(0, 0, 0)); bc = bpy.context.active_object
for v in bc.data.vertices:
    n_ = v.co.normalized(); v.co *= 1 + 0.06 * math.sin(n_.x * 23) * math.sin(n_.y * 19) * math.sin(n_.z * 21)
bc.name = "VES_BCell"; bc.data.materials.append(mat("M_BCell", (0.45, 0.12, 0.75), rough=0.3, coat=0.5, sss=0.3)); bpy.ops.object.shade_smooth(); to_col(bc, C_VES)
nuc = lathe("VES_BCellNucleus", [(0.0, -0.12), (0.10, -0.10), (0.14, 0.0), (0.10, 0.10), (0.0, 0.12)], mat("M_Nuc", (0.85, 0.35, 0.95), emit=((0.8, 0.3, 1.0), 0.8)), c=C_VES)
nuc.parent = bc
# vessel lights (they travel with the camera in stage B)
def pointl(name, loc, e, col_, r=0.3, c=C_VES):
    ld = bpy.data.lights.new(name, 'POINT'); ld.energy = e; ld.color = col_; ld.shadow_soft_size = r
    o = bpy.data.objects.new(name, ld); c.objects.link(o); o.location = loc; return o
pointl("VES_CamLight", vpath(0), 60, (1.0, 0.85, 0.80), 0.4)
pointl("VES_FarLight", vpath(3), 120, (1.0, 0.55, 0.45), 0.5)

# ================================================================== LAB (y = LY)
lf = box("LAB_Floor", (8, 8, 0.1), (0, LY, -0.05), tiles("M_LabFloor", (0.80, 0.82, 0.86), (0.72, 0.74, 0.80), (0.5, 0.5, 0.55), scale=2.5), bevel=0); to_col(lf, C_LAB)
M_LABWALL = noisy("M_LabWall", (0.12, 0.03, 0.40), (0.16, 0.05, 0.48), scale=6, rough=0.6, bump=0.04)   # saturated violet
lb = box("LAB_BackWall", (7, 0.15, 3.2), (0, LY + 2.05, 1.6), M_LABWALL, bevel=0); to_col(lb, C_LAB)
for x in (-3.4, 3.4):
    s_ = box("LAB_SideWall", (0.15, 6, 3.2), (x, LY, 1.6), M_LABWALL, bevel=0); to_col(s_, C_LAB)
lcl = box("LAB_Ceiling", (7, 6, 0.1), (0, LY, 3.25), mat("M_LabCeil", (0.85, 0.86, 0.9), rough=0.7), bevel=0); to_col(lcl, C_LAB)
BENCH_Y = LY + 1.00; BT = 0.92            # an island bench: the researcher works behind it (y+), facing the camera
bn = [box("b", (3.2, 0.75, 0.05), (0, BENCH_Y, BT - 0.025), M_WHITE, bevel=0.006),
      box("b", (3.1, 0.62, BT - 0.05), (0, BENCH_Y, (BT - 0.05) / 2), mat("M_Cab", (0.04, 0.30, 0.65), rough=0.35, coat=0.3), bevel=0.01)]
BENCH = join(bn, "LAB_Bench"); to_col(BENCH, C_LAB)
sc["BENCH_Y"] = BENCH_Y; sc["BT"] = BT
# shelves with glassware on the wall
for z in (1.55, 2.0):
    sh_ = box("LAB_Shelf", (3.2, 0.28, 0.03), (0, LY + 1.88, z), M_WHITE, bevel=0.004); to_col(sh_, C_LAB)
    for k in range(9):
        x = -1.4 + 0.35 * k + random.uniform(-0.05, 0.05); h = random.uniform(0.10, 0.22)
        bt = lathe("LAB_Bottle", [(0.0, 0.0), (0.045, 0.0), (0.045, h * 0.7), (0.016, h * 0.85), (0.016, h), (0.0, h)],
                   mat("M_Bot%d" % k, random.choice([(0.85, 0.15, 0.05), (0.05, 0.55, 0.85), (0.95, 0.75, 0.05), (0.10, 0.70, 0.30)]), rough=0.15, coat=0.5), c=C_LAB)
        bt.location = (x, LY + 1.88, z + 0.015)
# microscope (CC-BY asset)
MIC = imp(os.path.join(GLB, "microscope.glb"), "LAB_Microscope", target_dim=0.42, axis=2)
soften(MIC, rough_min=0.35); to_col(MIC, C_LAB)
MIC.location = (-0.60, BENCH_Y + 0.05, BT); MIC.rotation_euler = (0, 0, 0)
sc["MIC"] = tuple(MIC.location)
# vial rack with six vials; HIS blood vial glows
rk = [box("rk", (0.30, 0.08, 0.012), (0.35, BENCH_Y - 0.18, BT + 0.006), M_WHITE, bevel=0.003),
      box("rk", (0.30, 0.08, 0.012), (0.35, BENCH_Y - 0.18, BT + 0.07), M_WHITE, bevel=0.003)]
# (the rack holes are implied by the vials standing through the upper plate)
for dx in (-0.145, 0.145):
    rk.append(box("rk", (0.012, 0.08, 0.07), (0.35 + dx, BENCH_Y - 0.18, BT + 0.035), M_WHITE, bevel=0.002))
RACK = join(rk, "LAB_Rack"); to_col(RACK, C_LAB)
M_BLOOD = mat("M_Blood", (0.45, 0.01, 0.02), rough=0.1, coat=0.6)
M_BLOODGLOW = mat("M_BloodGlow", (0.65, 0.02, 0.03), rough=0.1, emit=((1.0, 0.45, 0.08), 0.0))
VIALS = []
for k in range(6):
    x = 0.35 - 0.125 + 0.05 * k
    v = lathe("LAB_Vial%d" % k, [(0.0, 0.0), (0.011, 0.002), (0.011, 0.10), (0.0, 0.10)], M_GLASS, c=C_LAB)
    v.location = (x, BENCH_Y - 0.18, BT + 0.006)
    lq = lathe("LAB_VialBlood%d" % k, [(0.0, 0.003), (0.0095, 0.004), (0.0095, 0.07), (0.0, 0.071)], M_BLOODGLOW if k == 2 else M_BLOOD, c=C_LAB)
    lq.location = v.location
    capm = M_RED if k == 2 else mat("M_Cap%d" % k, [(0.9, 0.7, 0.05), (0.1, 0.5, 0.9), (0.2, 0.7, 0.2), (0.6, 0.2, 0.8), (0.9, 0.4, 0.05), (0.1, 0.5, 0.9)][k], rough=0.4)
    cp = cyl("LAB_VialCap%d" % k, 0.0125, 0.02, (x, BENCH_Y - 0.18, BT + 0.006 + 0.105), capm, verts=16); to_col(cp, C_LAB)
    VIALS.append(v.name)
sc["HISVIAL"] = (0.35 - 0.125 + 0.10, BENCH_Y - 0.18, BT + 0.006)
# cooler box with the logo (dark logo on the white box), on the bench's right end
cool = box("LAB_Cooler", (0.42, 0.30, 0.30), (1.15, BENCH_Y - 0.05, BT + 0.15), M_WHITE, bevel=0.02); to_col(cool, C_LAB)
lid = box("LAB_CoolerLid", (0.44, 0.32, 0.05), (1.15, BENCH_Y - 0.05, BT + 0.32), mat("M_CoolLid", (0.04, 0.35, 0.75), rough=0.3), bevel=0.015); to_col(lid, C_LAB)
LOGO_COOL = logo_plane("LAB_LogoCooler", LOGO_D, 0.34, (1.15, BENCH_Y - 0.05 - 0.151, BT + 0.15), (math.radians(90), 0, 0), C_LAB)
# the world-map table (Natural Earth 1:110m land, public domain), extruded continents on a deep-blue ocean
MAPC = Vector((0.0, LY - 0.55, 0.0)); MW, MH = 2.4, 1.2; MT = 0.92
mtb = [box("mt", (MW + 0.16, MH + 0.16, 0.06), (MAPC.x, MAPC.y, MT - 0.03), M_BLACK, bevel=0.01)]
for x in (-MW / 2 + 0.1, MW / 2 - 0.1):
    for y in (-MH / 2 + 0.1, MH / 2 - 0.1):
        mtb.append(box("mt", (0.08, 0.08, MT - 0.06), (MAPC.x + x, MAPC.y + y, (MT - 0.06) / 2), M_STEEL, bevel=0.004))
MAPT = join(mtb, "LAB_MapTable"); to_col(MAPT, C_LAB)
ocean = box("LAB_Ocean", (MW, MH, 0.01), (MAPC.x, MAPC.y, MT + 0.005), mat("M_Ocean", (0.01, 0.10, 0.40), rough=0.6, emit=((0.02, 0.12, 0.45), 0.2)), bevel=0); to_col(ocean, C_LAB)
geo = json.load(open(os.path.join(GLB, "ne_110m_land.geojson")))
def ll2xy(lon, lat): return Vector((MAPC.x + lon / 180.0 * MW / 2, MAPC.y + lat / 90.0 * MH / 2, 0))
bm = bmesh.new()
for ft in geo["features"]:
    g = ft["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    for poly in polys:
        ring = poly[0]
        if len(ring) < 4: continue
        vs = [bm.verts.new(ll2xy(lo, la)) for lo, la in ring[:-1]]
        try:
            f_ = bm.faces.new(vs)
        except ValueError:
            continue
bmesh.ops.triangulate(bm, faces=bm.faces[:])
r_ = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
for v in [e for e in r_["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.z += 0.018
me = bpy.data.meshes.new("LAB_Land"); bm.to_mesh(me); bm.free()
LAND = bpy.data.objects.new("LAB_Land", me); C_LAB.objects.link(LAND); LAND.location.z = MT + 0.01
bpy.context.view_layer.objects.active = LAND
bv = LAND.modifiers.new("bev", 'BEVEL'); bv.width = 0.003; bv.segments = 2
LAND.data.materials.append(noisy("M_Land", (0.10, 0.45, 0.08), (0.55, 0.42, 0.12), scale=8, rough=0.5, bump=0.2))
sc["MAPC"] = tuple(MAPC); sc["MW"] = MW; sc["MH"] = MH; sc["MT"] = MT
# the antibody shield: a glowing dome that grows over the map (keyed in stage B)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=64, ring_count=32, location=(0, 0, 0))
dome = bpy.context.active_object; dome.name = "LAB_Shield"
bm = bmesh.from_edit_mesh(dome.data) if False else None
for v in dome.data.vertices:
    if v.co.z < -0.02: v.co.z = -0.02
dm = bpy.data.materials.new("M_Shield"); dm.use_nodes = True; nt = dm.node_tree; N = nt.nodes
for n in list(N):
    if n.type != 'OUTPUT_MATERIAL': N.remove(n)
lw_ = N.new("ShaderNodeLayerWeight"); lw_.inputs["Blend"].default_value = 0.35
em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.15, 0.85, 1.0, 1); em.inputs["Strength"].default_value = 6.0
tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
hx = N.new("ShaderNodeTexVoronoi"); hx.inputs["Scale"].default_value = 18.0; hx.feature = 'DISTANCE_TO_EDGE'
gt2 = N.new("ShaderNodeMath"); gt2.operation = 'LESS_THAN'; gt2.inputs[1].default_value = 0.04
mxm = N.new("ShaderNodeMath"); mxm.operation = 'MAXIMUM'
mul = N.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 0.85
nt.links.new(hx.outputs["Distance"], gt2.inputs[0]); nt.links.new(gt2.outputs[0], mxm.inputs[0]); nt.links.new(lw_.outputs["Facing"], mxm.inputs[1])
nt.links.new(mxm.outputs[0], mul.inputs[0]); nt.links.new(mul.outputs[0], mx.inputs["Fac"])
nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], N["Material Output"].inputs["Surface"])
dome.data.materials.append(dm); bpy.ops.object.shade_smooth(); to_col(dome, C_LAB)
dome.location = ll2xy(-81, 27) + Vector((0, 0, MT + 0.01)); dome.scale = (0.01, 0.01, 0.005)
sc["SHIELD0"] = tuple(dome.location)


# ================================================================== OUT (x = OX): sunny sandy yard, sky dome
gd = bpy.data.meshes.new("OUT_Ground"); bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=80, y_segments=80, size=15.0)
for v in bm.verts:
    d = Vector((v.co.x, v.co.y)).length
    v.co.z = 0.0 if d < 3.0 else 0.05 * math.sin(v.co.x * 0.7) * math.sin(v.co.y * 0.6) + 0.02 * (d - 3.0) ** 1.2
gd_o = bpy.data.objects.new("OUT_Ground", gd); bm.to_mesh(gd); bm.free(); C_OUT.objects.link(gd_o); gd_o.location = (OX, 0, 0)
for p_ in gd.polygons: p_.use_smooth = True
gd.materials.append(noisy("M_Sand", (0.75, 0.48, 0.20), (0.85, 0.60, 0.28), scale=14, rough=0.85, bump=0.25))
skyd = bpy.data.meshes.new("OUT_Sky")
bpy.ops.mesh.primitive_uv_sphere_add(radius=30, segments=48, ring_count=24, location=(OX, 0, 0)); sk = bpy.context.active_object; sk.name = "OUT_Sky"
sm_ = bpy.data.materials.new("M_SkyDome"); sm_.use_nodes = True; nt = sm_.node_tree; N = nt.nodes
for n in list(N):
    if n.type != 'OUTPUT_MATERIAL': N.remove(n)
tc = N.new("ShaderNodeTexCoord"); sp_ = N.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp_.inputs[0])
mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 25.0; nt.links.new(sp_.outputs["Z"], mr.inputs["Value"])
cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.75, 0.90, 1.0, 1); cr.color_ramp.elements[1].color = (0.05, 0.45, 0.95, 1)
nt.links.new(mr.outputs["Result"], cr.inputs["Fac"])
cl = N.new("ShaderNodeTexNoise"); cl.inputs["Scale"].default_value = 0.08; cl.inputs["Detail"].default_value = 4.0
nt.links.new(tc.outputs["Object"], cl.inputs["Vector"])
cm = N.new("ShaderNodeMapRange"); cm.inputs["From Min"].default_value = 0.58; cm.inputs["From Max"].default_value = 0.72; nt.links.new(cl.outputs["Fac"], cm.inputs["Value"])
mxc = N.new("ShaderNodeMix"); mxc.data_type = 'RGBA'; mxc.inputs["B"].default_value = (1, 1, 1, 1)
nt.links.new(cm.outputs["Result"], mxc.inputs["Factor"]); nt.links.new(cr.outputs["Color"], mxc.inputs["A"])
em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.6; nt.links.new(mxc.outputs["Result"], em.inputs["Color"])
nt.links.new(em.outputs[0], N["Material Output"].inputs["Surface"])
sk.data.materials.append(sm_); to_col(sk, C_OUT)
for p_ in sk.data.polygons: p_.flip()
M_ROCK = noisy("M_Rock", (0.35, 0.28, 0.22), (0.55, 0.45, 0.35), scale=6, rough=0.7, bump=0.35)
rr = random.Random(9)
for k in range(14):
    a_ = rr.uniform(0, 2 * math.pi); d_ = rr.uniform(2.2, 7.0)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=rr.uniform(0.15, 0.55), location=(OX + d_ * math.cos(a_), d_ * math.sin(a_) + 1.5, 0.0))
    rk_ = bpy.context.active_object; rk_.name = "OUT_Rock"; rk_.scale = (1.0, rr.uniform(0.7, 1.2), rr.uniform(0.45, 0.7))
    for v in rk_.data.vertices: v.co *= 1 + 0.12 * math.sin(v.co.x * 9 + k) * math.sin(v.co.y * 7)
    rk_.data.materials.append(M_ROCK); bpy.ops.object.shade_smooth(); to_col(rk_, C_OUT)
if plant_src:
    for k in range(10):
        a_ = rr.uniform(0.3, math.pi - 0.3); d_ = rr.uniform(3.0, 6.5)
        for po in plant_src:
            cp = po.copy(); cp.data = po.data; C_OUT.objects.link(cp)
            cp.location = (OX + d_ * math.cos(a_), d_ * math.sin(a_) + 0.5, 0.0); s_ = rr.uniform(1.6, 2.6); cp.scale = (s_, s_, s_)
# a low wooden fence ring behind him
for k in range(26):
    a_ = math.pi * 0.05 + math.pi * 0.9 * k / 25; d_ = 4.2
    pst = box("OUT_Post", (0.08, 0.08, 0.9), (OX + d_ * math.cos(a_), d_ * math.sin(a_), 0.45), M_TABLE, bevel=0.01); to_col(pst, C_OUT)
for z_ in (0.35, 0.75):
    pts_ = [Vector((OX + 4.2 * math.cos(math.pi * 0.05 + math.pi * 0.9 * k / 60), 4.2 * math.sin(math.pi * 0.05 + math.pi * 0.9 * k / 60), z_)) for k in range(61)]
    for a1, b1 in zip(pts_, pts_[1:]):
        mid = (a1 + b1) / 2; d = b1 - a1
        rl = box("OUT_Rail", (d.length + 0.01, 0.04, 0.08), mid, M_TABLE, bevel=0.005, rot=(0, 0, math.atan2(d.y, d.x))); to_col(rl, C_OUT)
# the crate he sits on
CR = Vector((OX, 0.55, 0.0)); sc["CRATE"] = tuple(CR)
crt = [box("cr", (0.50, 0.42, 0.44), (CR.x, CR.y, 0.22), woodmat("M_Crate", (0.55, 0.30, 0.10), (0.42, 0.20, 0.06)), bevel=0.012)]
for z_ in (0.08, 0.36):
    crt.append(box("cr", (0.52, 0.44, 0.06), (CR.x, CR.y, z_), M_TABLE, bevel=0.008))
CRATE = join(crt, "OUT_Crate"); to_col(CRATE, C_OUT)
sun_ = bpy.data.lights.new("OUT_Sun", 'SUN'); sun_.energy = 3.5; sun_.color = (1.0, 0.95, 0.85); sun_.angle = math.radians(3)
so_ = bpy.data.objects.new("OUT_Sun", sun_); C_OUT.objects.link(so_); so_.rotation_euler = (math.radians(40), 0, math.radians(200))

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
cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 4; cy.transparent_max_bounces = 12
cy.volume_bounces = 0; cy.caustics_reflective = False; cy.caustics_refractive = False
cy.light_sampling_threshold = 0.01
sc.render.use_persistent_data = True; sc.render.use_motion_blur = False
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 1; cy.texture_limit_render = '2048'
w = bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.35, 0.55, 0.75, 1); bg.inputs["Strength"].default_value = 0.25

def area(name, loc, power, size, col_, target, shape='DISK', c=C_ROOM):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.size = size; ld.color = col_; ld.shape = shape
    o = bpy.data.objects.new(name, ld); c.objects.link(o); o.location = loc
    d = Vector(target) - o.location; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o
# ROOM: warm key from the front left, cool fill front right, window sun, rim from the terrariums
area("ROOM_Key", (-1.6, -1.8, 2.6), 380, 1.8, (1.0, 0.88, 0.72), (0, 0.4, 1.1))
area("ROOM_Fill", (1.9, -1.6, 1.8), 160, 1.8, (0.75, 0.85, 1.0), (0, 0.4, 1.2))
area("ROOM_Top", (0, 0.2, 3.1), 220, 2.0, (1.0, 0.95, 0.88), (0, 0.2, 0.9), shape='RECTANGLE')
area("ROOM_Rim", (0.0, 1.6, 2.2), 120, 2.5, (0.9, 1.0, 0.85), (0, 0.6, 1.3), shape='RECTANGLE')
area("ROOM_Window", (-3.3, 0.35, 1.8), 350, 1.4, (1.0, 0.95, 0.85), (-1.0, 0.4, 0.9), shape='SQUARE')
pl = bpy.data.lights.new("ROOM_LampL", 'POINT'); pl.energy = 15; pl.color = (1.0, 0.8, 0.55); pl.shadow_soft_size = 0.05
o_ = bpy.data.objects.new("ROOM_LampL", pl); C_ROOM.objects.link(o_); o_.location = (-0.80, 0.19, TT + 0.40)
# LAB: bright clean overhead panels + a cool key on the bench, a magenta rim
for x in (-1.5, 0.0, 1.5):
    area("LAB_Panel", (x, LY + 0.4, 3.1), 260, 1.2, (0.95, 0.97, 1.0), (x, LY + 0.4, 0.0), shape='RECTANGLE', c=C_LAB)
area("LAB_Key", (-1.2, LY - 1.8, 2.2), 300, 1.6, (1.0, 0.92, 0.85), (0, LY + 0.8, 1.0), c=C_LAB)
area("LAB_Rim", (2.0, LY + 1.0, 2.2), 120, 1.2, (1.0, 0.45, 0.85), (0, LY + 0.5, 1.2), c=C_LAB)
area("OUT_Fill", (OX - 1.5, -2.5, 1.6), 300, 2.5, (0.85, 0.92, 1.0), (OX, 0.4, 0.7), c=C_OUT)
# saturation push on plain materials
import colorsys
for m_ in bpy.data.materials:
    if not m_.use_nodes or not m_.name.startswith("M_") or m_.name in ("M_Steel",): continue
    for n_ in m_.node_tree.nodes:
        if n_.type == 'BSDF_PRINCIPLED' and not n_.inputs["Base Color"].is_linked:
            r_, g_, b_, a_ = n_.inputs["Base Color"].default_value
            h_, l_, s__ = colorsys.rgb_to_hls(r_, g_, b_)
            if s__ > 0.05: n_.inputs["Base Color"].default_value = (*colorsys.hls_to_rgb(h_, l_, min(1.0, s__ * 1.2)), a_)
# render budget (<= 120 s a frame): the blood-vessel frames are full of SSS + clearcoat surfaces; neither shows at this scale
for _mn in ("M_RBC", "M_VesselWall", "M_BCell", "M_Antibody", "M_AB2", "M_Nuc") + tuple("M_VenomMol%02d" % k for k in range(10)):
    _m = bpy.data.materials.get(_mn)
    if not _m or not _m.node_tree: continue
    for _p in [n for n in _m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']:
        _p.inputs["Subsurface Weight"].default_value = 0.0; _p.inputs["Coat Weight"].default_value = 0.0
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("BUILD_OK", OUT)
for r in (MAN, RES):
    print("BONES", r.name, {n: tuple(round(x, 3) for x in r.data.bones[n].head_local) for n in ("root", "head", "eye.L", "foot.L", "wrist.L", "upperarm01.L")})
