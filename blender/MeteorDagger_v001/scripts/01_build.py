"""MeteorDagger v001 stage A: sets, props, characters, lights.
blender -b --python 01_build.py -- <assets_glb_dir> <out.blend>"""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); PKG = os.path.dirname(HERE)
exec(open(os.path.join(HERE, "lib_build.py")).read())
A = sys.argv[sys.argv.index("--") + 1:]; GLB, OUT = A[0], A[1]
R_ = math.radians
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 60; sc.render.fps_base = 1.0
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.frame_start, sc.frame_end = 1, 2545
rnd = random.Random(4)

def col(name):
    c = bpy.data.collections.get(name)
    if not c: c = bpy.data.collections.new(name); sc.collection.children.link(c)
    return c
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    col(c).objects.link(o); return o

# ------------------------------------------------------------------ materials
def nodes(m): return m.node_tree.nodes, m.node_tree.links
def emis(name, c, s):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*c, 1); e.inputs[1].default_value = s
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0]); return m
def noisy(name, c1, c2, scale=6.0, rough=0.6, bump=0.3, metal=0.0, detail=4.0):
    m = mat(name, c1, rough=rough, metal=metal); N, L = nodes(m); p = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = detail
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    L.new(tc.outputs["Object"], nz.inputs["Vector"]); L.new(nz.outputs["Fac"], cr.inputs["Fac"]); L.new(cr.outputs["Color"], p.inputs["Base Color"])
    if bump:
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.01
        L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m

M_GOLD = mat("Gold", (1.0, 0.66, 0.16), rough=0.22, metal=1.0)
M_GOLD2 = noisy("GoldLeaf", (1.0, 0.62, 0.12), (0.95, 0.72, 0.25), scale=30, rough=0.28, bump=0.1, metal=1.0)
M_BRONZE = noisy("Bronze", (0.80, 0.45, 0.16), (0.62, 0.33, 0.12), scale=25, rough=0.32, bump=0.15, metal=1.0)
M_COPPER = noisy("Copper", (0.85, 0.36, 0.18), (0.62, 0.26, 0.14), scale=25, rough=0.35, bump=0.15, metal=1.0)
M_IRON = mat("PolishedIron", (0.78, 0.80, 0.85), rough=0.2, metal=1.0)
M_QUARTZ = noisy("Quartzite", (0.62, 0.30, 0.20), (0.78, 0.45, 0.32), scale=5, rough=0.5, bump=0.2)
M_LINEN = fabric("Linen", (0.80, 0.66, 0.44), scale=600, bump=0.2); M_LINEN.use_fake_user = True   # the shroud (stage B) uses it
M_WOOD = noisy("Wood", (0.42, 0.22, 0.10), (0.58, 0.33, 0.15), scale=12, rough=0.55, bump=0.2)
M_EBONY = mat("Ebony", (0.06, 0.04, 0.03), rough=0.35)
M_SAND = noisy("Sand", (0.95, 0.62, 0.26), (0.88, 0.50, 0.18), scale=1.5, rough=0.85, bump=0.25)
M_ROCK = noisy("CliffRock", (0.55, 0.26, 0.14), (0.38, 0.17, 0.10), scale=0.8, rough=0.8, bump=0.4, detail=8)
M_STONE = noisy("Limestone", (0.92, 0.78, 0.55), (0.80, 0.64, 0.42), scale=3, rough=0.7, bump=0.3)
M_BRICK = noisy("MudBrick", (0.66, 0.32, 0.17), (0.52, 0.25, 0.13), scale=4, rough=0.85, bump=0.3)
M_REED = fabric("ReedMat", (0.80, 0.62, 0.30), scale=60, bump=0.3)
M_CLAY = noisy("ForgeClay", (0.55, 0.28, 0.15), (0.40, 0.20, 0.11), scale=6, rough=0.9, bump=0.35)
M_COAL = noisy("Coals", (0.05, 0.03, 0.02), (0.08, 0.04, 0.03), scale=20, rough=0.9, bump=0.4)
p = M_COAL.node_tree.nodes["Principled BSDF"]; p.inputs["Emission Color"].default_value = (1.0, 0.35, 0.05, 1); p.inputs["Emission Strength"].default_value = 6.0
M_HOT = mat("HotIron", (0.3, 0.1, 0.05), rough=0.4, emit=((1.0, 0.42, 0.08), 8.0))
M_FLAME = emis("Flame", (1.0, 0.55, 0.12), 25.0)
M_SUNDISC = emis("SunDisc", (1.0, 0.92, 0.7), 60.0)
M_TEALWALL = noisy("TealWall", (0.02, 0.38, 0.42), (0.03, 0.45, 0.50), scale=3, rough=0.8, bump=0.05)
M_MARBLE = noisy("Marble", (0.88, 0.86, 0.82), (0.74, 0.72, 0.70), scale=2, rough=0.25, bump=0.02)
M_PLINTH = mat("Plinth", (0.08, 0.06, 0.10), rough=0.5)
M_VELVET = fabric("Velvet", (0.55, 0.02, 0.10), scale=900, bump=0.1)
M_LABWALL = noisy("LabWall", (0.20, 0.12, 0.55), (0.24, 0.15, 0.62), scale=3, rough=0.7, bump=0.03)
M_LABFLOOR = mat("LabFloor", (0.85, 0.86, 0.90), rough=0.35)
M_BENCH = mat("BenchWhite", (0.92, 0.93, 0.95), rough=0.4)
M_CASE = mat("CaseGrey", (0.16, 0.18, 0.22), rough=0.4, metal=0.3)
M_DARKMETAL = mat("DarkMetal", (0.10, 0.10, 0.12), rough=0.35, metal=0.8)
M_BEAM = emis("ScanBeam", (0.2, 1.0, 0.45), 12.0)
M_STAR = emis("Stars", (1, 1, 1), 1.0)

# Egyptian tomb wall: ochre with painted friezes (blue / red / green blocks) and a dark red dado
def tomb_wall():
    m = mat("TombWall", (0.88, 0.60, 0.18), rough=0.75); N, L = nodes(m); p = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    bk = N.new("ShaderNodeTexBrick"); bk.inputs["Scale"].default_value = 3.0; bk.inputs["Mortar Size"].default_value = 0.01
    bk.inputs["Color1"].default_value = (0.05, 0.22, 0.65, 1); bk.inputs["Color2"].default_value = (0.70, 0.08, 0.05, 1)
    bk.inputs["Mortar"].default_value = (0.95, 0.85, 0.5, 1); bk.offset = 0.0; bk.squash = 1.0
    L.new(tc.outputs["Object"], bk.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 4; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    base = N.new("ShaderNodeMix"); base.data_type = 'RGBA'; base.inputs["A"].default_value = (0.80, 0.46, 0.08, 1); base.inputs["B"].default_value = (0.70, 0.38, 0.06, 1)
    L.new(nz.outputs["Fac"], base.inputs["Factor"])
    # frieze z in [2.55, 2.95]; dado z < 0.55
    def band(lo, hi):
        a = N.new("ShaderNodeMath"); a.operation = 'GREATER_THAN'; a.inputs[1].default_value = lo; L.new(sep.outputs[2], a.inputs[0])
        b = N.new("ShaderNodeMath"); b.operation = 'LESS_THAN'; b.inputs[1].default_value = hi; L.new(sep.outputs[2], b.inputs[0])
        c = N.new("ShaderNodeMath"); c.operation = 'MULTIPLY'; L.new(a.outputs[0], c.inputs[0]); L.new(b.outputs[0], c.inputs[1]); return c
    fr = band(2.55, 2.95); dd = band(-5, 0.55)
    m1 = N.new("ShaderNodeMix"); m1.data_type = 'RGBA'; L.new(fr.outputs[0], m1.inputs["Factor"]); L.new(base.outputs["Result"], m1.inputs["A"]); L.new(bk.outputs["Color"], m1.inputs["B"])
    m2 = N.new("ShaderNodeMix"); m2.data_type = 'RGBA'; L.new(dd.outputs[0], m2.inputs["Factor"]); L.new(m1.outputs["Result"], m2.inputs["A"]); m2.inputs["B"].default_value = (0.45, 0.06, 0.04, 1)
    L.new(m2.outputs["Result"], p.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.15; L.new(nz.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m
M_TOMBWALL = tomb_wall()

# Widmanstaetten pattern: three families of lamellae at 60 deg, warped, plus plessite fill; returns colour into Principled
def widman_nodes(m, emit_strength=0.0, scale=14.0, reveal=False, axis=2):
    N, L = nodes(m); p = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); src = tc.outputs["UV"] if reveal else tc.outputs["Object"]
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.0; L.new(src, nz.inputs["Vector"])
    warp = N.new("ShaderNodeVectorMath"); warp.operation = 'MULTIPLY_ADD'; warp.inputs[1].default_value = (0.06, 0.06, 0.06)
    L.new(nz.outputs["Color"], warp.inputs[0]); L.new(src, warp.inputs[2])
    acc = None
    for i, ang in enumerate((0, 60, 120)):
        mp = N.new("ShaderNodeMapping"); rr_ = [0, 0, 0]; rr_[axis] = R_(ang + 7 * i); mp.inputs["Rotation"].default_value = rr_
        L.new(warp.outputs[0], mp.inputs["Vector"])
        wv = N.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = scale * (0.9 + 0.12 * i); wv.inputs["Distortion"].default_value = 1.5
        wv.inputs["Detail"].default_value = 3; wv.bands_direction = ('X' if axis == 2 else 'Z'); L.new(mp.outputs["Vector"], wv.inputs["Vector"])
        th = N.new("ShaderNodeMath"); th.operation = 'GREATER_THAN'; th.inputs[1].default_value = 0.83; L.new(wv.outputs["Fac"], th.inputs[0])
        if acc is None: acc = th
        else:
            mx = N.new("ShaderNodeMath"); mx.operation = 'MAXIMUM'; L.new(acc.outputs[0], mx.inputs[0]); L.new(th.outputs[0], mx.inputs[1]); acc = mx
    vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = scale * 0.35; L.new(warp.outputs[0], vo.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.25, 0.27, 0.32, 1); cr.color_ramp.elements[1].color = (0.55, 0.58, 0.64, 1)
    L.new(vo.outputs["Distance"], cr.inputs["Fac"])
    mix = N.new("ShaderNodeMix"); mix.data_type = 'RGBA'; L.new(acc.outputs[0], mix.inputs["Factor"]); L.new(cr.outputs["Color"], mix.inputs["A"])
    mix.inputs["B"].default_value = (0.95, 0.97, 1.0, 1)
    return N, L, p, mix, acc, tc

M_WIDMAN = mat("MeteorCut", (0.6, 0.6, 0.65), rough=0.38, metal=0.75)
N_, L_, p_, mix_, acc_, tc_ = widman_nodes(M_WIDMAN, scale=22.0, axis=1)
L_.new(mix_.outputs["Result"], p_.inputs["Base Color"])

# monitor screen: dark-blue scan display; the blade silhouette and the pattern are revealed by a keyed value 'ScanReveal'
def screen_mat():
    m = mat("ScanScreen", (0, 0, 0), rough=0.3)
    N, L, p, mix, acc, tc = widman_nodes(m, scale=9.0, reveal=True)
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["UV"], sep.inputs[0])
    # blade silhouette: |v-0.5| < 0.28*(1-u)^0.6 for u in (0.08,0.92) (tip at u=0.92)
    def M_(op, a=None, b=None, va=None, vb=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        if a is not None: L.new(a, n.inputs[0])
        else: n.inputs[0].default_value = va
        if b is not None: L.new(b, n.inputs[1])
        elif vb is not None: n.inputs[1].default_value = vb
        return n
    dv = M_('ABSOLUTE', M_('SUBTRACT', sep.outputs[1], None, vb=0.5).outputs[0])
    taper = M_('POWER', M_('SUBTRACT', None, M_('MULTIPLY', sep.outputs[0], None, vb=1.0).outputs[0], va=1.0).outputs[0], None, vb=0.55)
    half = M_('MULTIPLY', taper.outputs[0], None, vb=0.30)
    inside = M_('LESS_THAN', dv.outputs[0], half.outputs[0])
    inu = M_('MULTIPLY', M_('GREATER_THAN', sep.outputs[0], None, vb=0.06).outputs[0], M_('LESS_THAN', sep.outputs[0], None, vb=0.97).outputs[0])
    blade = M_('MULTIPLY', inside.outputs[0], inu.outputs[0])
    rv = N.new("ShaderNodeValue"); rv.name = "ScanReveal"; rv.label = "ScanReveal"; rv.outputs[0].default_value = 0.0
    shown = M_('LESS_THAN', sep.outputs[0], rv.outputs[0])
    pat = M_('MULTIPLY', blade.outputs[0], shown.outputs[0])
    # colours: background navy, blade cyan-grey, revealed pattern glowing white-cyan
    c1 = N.new("ShaderNodeMix"); c1.data_type = 'RGBA'; L.new(blade.outputs[0], c1.inputs["Factor"])
    c1.inputs["A"].default_value = (0.01, 0.03, 0.12, 1); c1.inputs["B"].default_value = (0.10, 0.25, 0.40, 1)
    tint = N.new("ShaderNodeMix"); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'; tint.inputs["Factor"].default_value = 1.0
    L.new(mix.outputs["Result"], tint.inputs["A"]); tint.inputs["B"].default_value = (0.55, 1.0, 1.0, 1)
    c2 = N.new("ShaderNodeMix"); c2.data_type = 'RGBA'; L.new(pat.outputs[0], c2.inputs["Factor"]); L.new(c1.outputs["Result"], c2.inputs["A"]); L.new(tint.outputs["Result"], c2.inputs["B"])
    # scan line
    sl = M_('LESS_THAN', M_('ABSOLUTE', M_('SUBTRACT', sep.outputs[0], rv.outputs[0]).outputs[0]).outputs[0], None, vb=0.012)
    c3 = N.new("ShaderNodeMix"); c3.data_type = 'RGBA'; L.new(sl.outputs[0], c3.inputs["Factor"]); L.new(c2.outputs["Result"], c3.inputs["A"]); c3.inputs["B"].default_value = (0.3, 1.0, 0.5, 1)
    L.new(c3.outputs["Result"], p.inputs["Base Color"]); L.new(c3.outputs["Result"], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = 1.1
    return m
M_SCREEN = screen_mat()

def bandage():
    m = mat("Bandage", (0.80, 0.66, 0.44), rough=0.85, sheen=0.2); N, L = nodes(m); p = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    wv = N.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 45; wv.inputs["Distortion"].default_value = 9; wv.inputs["Detail"].default_value = 4; wv.bands_direction = 'Z'
    mp = N.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (R_(20), R_(15), 0); L.new(tc.outputs["Object"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], wv.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.50, 0.35, 0.19, 1); cr.color_ramp.elements[1].color = (0.70, 0.54, 0.32, 1)
    L.new(wv.outputs["Fac"], cr.inputs["Fac"]); L.new(cr.outputs["Color"], p.inputs["Base Color"])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; L.new(wv.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m
M_BANDAGE = bandage()

def logo_mat(name, img_file):
    m = mat(name, (1, 1, 1), rough=0.4); N, L = nodes(m); p = N["Principled BSDF"]
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img_file); t.extension = 'CLIP'
    L.new(t.outputs["Color"], p.inputs["Base Color"]); L.new(t.outputs["Alpha"], p.inputs["Alpha"])
    m.blend_method = 'BLEND' if hasattr(m, "blend_method") else None
    return m
BRAND = os.path.join(os.path.dirname(PKG), "assets", "brand")
M_LOGO_W = logo_mat("LogoWhite", os.path.join(BRAND, "DaKrasFilms_logo_white.png"))
M_LOGO_D = logo_mat("LogoDark", os.path.join(BRAND, "DaKrasFilms_logo_dark.png"))

# ------------------------------------------------------------------ helpers
def mesh_obj(name, verts, faces, m, c):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); col(c).objects.link(o); o.data.materials.append(m)
    for pl in me.polygons: pl.use_smooth = True
    return o
def B(name, size, loc, m, c, bevel=0.01, rot=(0, 0, 0)):
    o = box(name, size, loc, m, bevel=bevel, rot=rot); return to_col(o, c)
def C(name, r, h, loc, m, c, rot=(0, 0, 0), verts=32, bevel=0.0):
    o = cyl(name, r, h, loc, m, rot=rot, verts=verts, bevel=bevel); return to_col(o, c)
def grid(name, nx, ny, sx, sy, zf, m, c, origin=(0, 0, 0)):
    vs = []; fs_ = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = -sx / 2 + sx * i / nx; y = -sy / 2 + sy * j / ny
            vs.append((origin[0] + x, origin[1] + y, origin[2] + zf(origin[0] + x, origin[1] + y)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; fs_.append((a, a + 1, a + nx + 2, a + nx + 1))
    return mesh_obj(name, vs, fs_, m, c)
def glb(fname, name, size, axis=None, c="Props", center=True):
    o = imp(os.path.join(GLB, fname), name, target_dim=size, axis=axis)
    if center:
        bb = [v.co for v in o.data.vertices]; zc = (min(v.z for v in bb) + max(v.z for v in bb)) / 2
        o.data.transform(Matrix.Translation((0, 0, -zc)))
    soften(o, rough_min=0.3); return to_col(o, c)
def instance(o, name, loc, rot=(0, 0, 0), scale=1.0, c="Props"):
    n = o.copy(); n.name = name; n.location = loc; n.rotation_euler = rot; n.scale = (scale,) * 3; col(c).objects.link(n); return n
def light(name, kind, loc, energy, color, c, size=0.5, rot=(0, 0, 0)):
    L = bpy.data.lights.new(name, kind); L.energy = energy; L.color = color
    if kind == 'AREA': L.size = size; L.shape = 'DISK'
    if kind in ('POINT', 'SPOT'): L.shadow_soft_size = size
    o = bpy.data.objects.new(name, L); o.location = loc; o.rotation_euler = rot; col(c).objects.link(o); return o
def aim(o, target):
    d = Vector(target) - o.location; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

# ================================================================== props from assets
DAG = glb("dagger.glb", "Dagger", 0.40, axis=0)            # long axis X, centred; blade toward +X
# blade: texture-dark regions -> polished silver iron; gold hilt keeps its texture, all metallic
for m in DAG.data.materials:
    N, L = nodes(m); p = [n for n in N if n.type == 'BSDF_PRINCIPLED'][0]
    tex = [n for n in N if n.type == 'TEX_IMAGE' and p.inputs["Base Color"].is_linked and n.outputs["Color"].links and n.outputs["Color"].links[0].to_node == p]
    if tex:
        t = tex[0]; bw = N.new("ShaderNodeRGBToBW"); L.new(t.outputs["Color"], bw.inputs[0])
        mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.06; mr.inputs["From Max"].default_value = 0.16
        mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0; L.new(bw.outputs[0], mr.inputs["Value"])
        mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; L.new(mr.outputs[0], mx.inputs["Factor"]); L.new(t.outputs["Color"], mx.inputs["A"])
        mx.inputs["B"].default_value = (0.80, 0.83, 0.88, 1); L.new(mx.outputs["Result"], p.inputs["Base Color"])
        rr = N.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.32; rr.inputs["To Max"].default_value = 0.16; L.new(mr.outputs[0], rr.inputs["Value"])
        L.new(rr.outputs[0], p.inputs["Roughness"])
    p.inputs["Metallic"].default_value = 1.0
MASK = glb("mask.glb", "GoldMask", 0.36, axis=2)
METEOR = glb("morasko.glb", "Meteorite", 1.6, c="Space")
TORCH = glb("walltorch.glb", "WallTorch", 0.55, axis=2, c="Tomb")
KHOP = glb("khopesh.glb", "Khopesh", 0.55, axis=0)
VASE = glb("lotusvase.glb", "LotusVase", 0.32, axis=2)
CANOP = glb("canopic.glb", "CanopicJar", 0.38, axis=2, c="Tomb")
ANUB = glb("anubis.glb", "Anubis", 1.5, axis=2, c="Tomb")
HAMMER = glb("hammer.glb", "Hammer", 0.36)
SCARAB = glb("scarab.glb", "Scarab", 0.16)
CHEST = glb("chest.glb", "SmallChest", 0.40, axis=2, c="Tomb")
for o in (DAG, MASK, METEOR, KHOP, VASE, HAMMER, SCARAB):
    o.location = (0, 0, -50)

# ================================================================== TOMB (burial chamber) at the origin, ground above at z = 3.8
T = "Tomb"; GZ = 3.8
B("T_Floor", (7.2, 5.2, 0.2), (0, 0, -0.1), M_STONE, T, bevel=0)
B("T_Ceiling", (7.2, 5.2, 0.4), (0, 0, 3.6), M_STONE, T, bevel=0)
for nm, s, l in (("T_WallN", (7.2, 0.3, 3.4), (0, 2.65, 1.7)), ("T_WallS", (7.2, 0.3, 3.4), (0, -2.65, 1.7)),
                 ("T_WallE", (0.3, 5.2, 3.4), (3.65, 0, 1.7)), ("T_WallW", (0.3, 5.2, 3.4), (-3.65, 0, 1.7))):
    o = B(nm, s, l, M_TOMBWALL, T, bevel=0)
# funerary bier (gilded) with a shallow gold coffin trough; the mummy lies along X, head at -X
BZ = 0.72
B("T_BierTop", (2.5, 1.0, 0.08), (-0.08, 0, BZ - 0.04), M_GOLD2, T, bevel=0.015)
for i, (x, y) in enumerate(((-1.05, -0.42), (1.05, -0.42), (-1.05, 0.42), (1.05, 0.42))):
    C("T_BierLeg%d" % i, 0.05, BZ - 0.08, (x, y, (BZ - 0.08) / 2), M_GOLD2, T, bevel=0.01)
B("T_BierHead", (0.08, 1.0, 0.5), (-1.26, 0, BZ + 0.2), M_GOLD2, T, bevel=0.02)
B("T_TroughBase", (2.12, 0.74, 0.03), (0, 0, BZ + 0.015), M_GOLD, T, bevel=0.01)
for nm, s, l in (("T_TroughN", (2.12, 0.03, 0.14), (0, 0.355, BZ + 0.07)), ("T_TroughS", (2.12, 0.03, 0.14), (0, -0.355, BZ + 0.07)),
                 ("T_TroughE", (0.03, 0.74, 0.14), (1.045, 0, BZ + 0.07))):
    B(nm, s, l, M_GOLD, T, bevel=0.008)
# quartzite sarcophagus box beside the east wall, lid leaning
B("T_Sarco", (1.0, 2.6, 1.05), (2.7, 0.2, 0.525), M_QUARTZ, T, bevel=0.03)
B("T_SarcoBand", (1.04, 2.64, 0.12), (2.7, 0.2, 0.92), M_GOLD2, T, bevel=0.01)
B("T_SarcoLid", (0.22, 2.4, 1.0), (3.25, 0.2, 1.3), M_QUARTZ, T, bevel=0.03, rot=(0, R_(-18), 0))
# dressing: anubis guardians, canopic jars, chest, wall torches
ANUB.location = (-3.0, 2.0, 0.75); ANUB.rotation_euler = (0, 0, R_(200))
instance(ANUB, "Anubis2", (-3.0, -2.0, 0.75), (0, 0, R_(-20)), c=T)
CANOP.location = (2.2, -1.9, 0.19)
instance(CANOP, "Canopic2", (2.6, -2.0, 0.19), (0, 0, R_(30)), c=T); instance(CANOP, "Canopic3", (2.95, -1.8, 0.19), (0, 0, R_(-40)), c=T)
CHEST.location = (-2.0, 2.15, 0.20)
instance(VASE, "T_Vase", (-2.6, 2.2, 0.16), c=T)
TORCHES = []
for i, (loc, rz) in enumerate((((-1.6, 2.48, 1.9), R_(180)), ((1.6, 2.48, 1.9), R_(180)), ((-1.6, -2.48, 1.9), 0), ((1.6, -2.48, 1.9), 0))):
    t = TORCH if i == 0 else instance(TORCH, "WallTorch%d" % i, loc, c=T)
    t.location = loc; t.rotation_euler = (0, 0, rz)
    fl = bpy.data.objects.new("TorchFlame%d" % i, bpy.data.meshes.new("TF%d" % i)); col(T).objects.link(fl)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.06); bm.to_mesh(fl.data); bm.free()
    fl.data.materials.append(M_FLAME); fl.scale = (1, 1, 2.0)
    fl.location = Vector(loc) + Vector((0, -0.12 if rz else 0.12, 0.30))
    lt = light("TorchLight%d" % i, 'POINT', fl.location + Vector((0, -0.1 if rz else 0.1, 0)), 90, (1.0, 0.62, 0.30), T, size=0.12)
    TORCHES.append((fl, lt))
light("T_Fill", 'AREA', (0, -1.2, 3.2), 70, (1.0, 0.82, 0.62), T, size=3.0)
light("T_Rim", 'AREA', (0.5, 1.8, 2.6), 60, (0.65, 0.75, 1.0), T, size=1.5, rot=(R_(-50), 0, 0))

# ================================================================== VALLEY (exterior desert above the tomb)
V = "Valley"
def dunes(x, y):
    d = math.hypot(x, y); k = min(1.0, max(0.0, (d - 12) / 25))
    dw = math.hypot(x - 26.0, y + 24.0); k *= min(1.0, max(0.0, (dw - 7) / 12))
    h = 1.6 * math.sin(x * 0.045 + 1.3) * math.cos(y * 0.037) + 0.8 * math.sin(x * 0.11 + y * 0.07) + 0.3 * math.sin(x * 0.31 - y * 0.23)
    return GZ + k * h - (0.0 if d > 3.8 else 0.0)
grid("V_Ground", 160, 160, 700, 700, dunes, M_SAND, V)
# cliff with the tomb doorway to the north of the chamber
def cliff_z(x, y):
    if y < 8: return GZ - 0.5
    u = min(1.0, (y - 8) / 22.0)
    return GZ + 26 * (u ** 0.7) + 3.0 * math.sin(x * 0.21) * u + 1.5 * math.sin(x * 0.6 + y * 0.4) * u
cl = grid("V_Cliff", 120, 50, 160, 60, cliff_z, M_ROCK, V, origin=(0, 30, 0))
for i in range(26):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=(rnd.uniform(-40, 40), rnd.uniform(9, 16), GZ - 0.3))
    o = bpy.context.active_object; o.name = "V_Boulder%d" % i; sz = rnd.uniform(0.4, 2.2); o.scale = (sz * rnd.uniform(0.8, 1.4), sz, sz * rnd.uniform(0.5, 0.9))
    if abs(o.location.x) < 4: o.location.x += 8 * (1 if o.location.x >= 0 else -1)
    dd_ = o.modifiers.new("rock", 'DISPLACE'); tr_ = bpy.data.textures.get("rocktex") or bpy.data.textures.new("rocktex", 'CLOUDS'); tr_.noise_scale = 0.5; dd_.texture = tr_; dd_.strength = 0.35
    o.data.materials.append(M_ROCK); bpy.ops.object.shade_smooth(); to_col(o, V)
cl.modifiers.new("sub", 'SUBSURF').levels = 1
dd_ = cl.modifiers.new("relief", 'DISPLACE'); tc_ = bpy.data.textures.new("clifftex", 'STUCCI'); tc_.noise_scale = 2.0; dd_.texture = tc_; dd_.strength = 1.2
B("V_DoorFrame", (3.2, 1.4, 3.4), (0, 8.6, GZ + 1.2), M_STONE, V, bevel=0.03)
B("V_DoorDark", (2.0, 0.2, 2.6), (0, 7.85, GZ + 0.8), mat("DoorDark", (0.03, 0.02, 0.02), rough=1.0), V, bevel=0)
B("V_Lintel", (3.6, 1.6, 0.4), (0, 8.5, GZ + 3.0), M_STONE, V, bevel=0.03)
for i in range(6):
    B("V_Step%d" % i, (2.0, 0.6, 0.18), (0, 7.4 - i * 0.6, GZ - 0.9 + i * 0.16), M_STONE, V, bevel=0.01)
DRIFT = grid("V_SandDrift", 20, 20, 5.0, 5.0, lambda x, y: 1.2 * math.exp(-((x / 2.2) ** 2)) * max(0.0, min(1.0, (y - 4.0) / 3.5)) ** 0.8, M_SAND, V, origin=(0, 6.5, 0))
DRIFT.location.z = GZ - 1.6
# pyramids on the southern horizon
def pyramid(name, base, h, loc):
    vs = [(-base / 2, -base / 2, 0), (base / 2, -base / 2, 0), (base / 2, base / 2, 0), (-base / 2, base / 2, 0), (0, 0, h)]
    o = mesh_obj(name, [Vector(v) + Vector(loc) for v in vs], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], M_STONE, V)
    for pl in o.data.polygons: pl.use_smooth = False
    return o
M_PYR = mat("PyramidStone", (0.95, 0.72, 0.42), rough=0.8); N, L = nodes(M_PYR); pp = N["Principled BSDF"]
bk = N.new("ShaderNodeTexBrick"); bk.inputs["Scale"].default_value = 0.6; bk.inputs["Color1"].default_value = (0.95, 0.72, 0.42, 1)
bk.inputs["Color2"].default_value = (0.86, 0.62, 0.35, 1); bk.inputs["Mortar"].default_value = (0.6, 0.42, 0.25, 1); bk.inputs["Mortar Size"].default_value = 0.03
tcp = N.new("ShaderNodeTexCoord"); L.new(tcp.outputs["Object"], bk.inputs["Vector"]); L.new(bk.outputs["Color"], pp.inputs["Base Color"])
for i, (b_, h_, l_) in enumerate(((140, 92, (-160, -330, GZ - 2)), (120, 80, (-20, -420, GZ - 2)), (60, 40, (90, -300, GZ - 1)))):
    pyramid("V_Pyramid%d" % i, b_, h_, l_).data.materials[0] = M_PYR
SUN = light("Sun", 'SUN', (0, 0, 60), 4.5, (1.0, 0.92, 0.80), V, rot=(R_(40), 0, R_(-30)))
SUNDISC = bpy.data.objects.new("SunDisc", bpy.data.meshes.new("SunDisc")); col(V).objects.link(SUNDISC)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=18); bm.to_mesh(SUNDISC.data); bm.free()
SUNDISC.data.materials.append(M_SUNDISC); SUNDISC.visible_shadow = False
for p_ in SUNDISC.data.polygons: p_.use_smooth = True
MOON = light("MoonLight", 'SUN', (0, 0, 60), 0.0, (0.55, 0.65, 1.0), V, rot=(R_(30), 0, R_(140)))
# night stars dome (only shown in the ending; keyed)
STARS = bpy.data.objects.new("V_StarDome", bpy.data.meshes.new("StarDome")); col(V).objects.link(STARS)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=1500); bm.to_mesh(STARS.data); bm.free()
M_NIGHT = mat("NightSky", (0, 0, 0), rough=1.0); N, L = nodes(M_NIGHT); pn = N["Principled BSDF"]
vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 0.08; tcn = N.new("ShaderNodeTexCoord"); L.new(tcn.outputs["Object"], vo.inputs["Vector"])
st = N.new("ShaderNodeMapRange"); st.inputs["From Min"].default_value = 0.0; st.inputs["From Max"].default_value = 0.10; st.inputs["To Min"].default_value = 14.0; st.inputs["To Max"].default_value = 0.0
L.new(vo.outputs["Distance"], st.inputs["Value"]); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tcn.outputs["Object"], sep.inputs[0])
grd = N.new("ShaderNodeValToRGB"); grd.color_ramp.elements[0].color = (0.10, 0.06, 0.30, 1); grd.color_ramp.elements[1].color = (0.01, 0.03, 0.16, 1)
mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0; mr.inputs["From Max"].default_value = 900; L.new(sep.outputs[2], mr.inputs["Value"]); L.new(mr.outputs[0], grd.inputs["Fac"])
add = N.new("ShaderNodeMix"); add.data_type = 'RGBA'; add.blend_type = 'ADD'; L.new(st.outputs[0], add.inputs["Factor"]); L.new(grd.outputs["Color"], add.inputs["A"]); add.inputs["B"].default_value = (1, 1, 1, 1)
L.new(add.outputs["Result"], pn.inputs["Emission Color"]); pn.inputs["Emission Strength"].default_value = 1.0; pn.inputs["Base Color"].default_value = (0, 0, 0, 1)
STARS.data.materials.append(M_NIGHT); STARS.visible_shadow = False
for f_ in STARS.data.polygons: f_.use_smooth = True
SHOOT = bpy.data.objects.new("ShootingStar", bpy.data.meshes.new("ShootingStar")); col(V).objects.link(SHOOT)
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.0, radius2=2.0, depth=90); bm.to_mesh(SHOOT.data); bm.free()
SHOOT.data.materials.append(emis("ShootGlow", (0.8, 0.9, 1.0), 40)); SHOOT.visible_shadow = False

# ================================================================== WORKSHOP (ancient), in the valley south-east of the tomb
W = "Workshop"; WX, WY = 26.0, -24.0
def wz(x, y): return GZ
B("W_Floor", (7, 6, 0.1), (WX, WY, GZ + 0.0), noisy("PackedEarth", (0.70, 0.42, 0.22), (0.60, 0.35, 0.18), scale=3, rough=0.9, bump=0.2), W, bevel=0.02)
B("W_BackWall", (7, 0.5, 2.6), (WX, WY + 3.0, GZ + 1.3), M_BRICK, W, bevel=0.05)
B("W_SideWall", (0.5, 4.0, 2.0), (WX - 3.3, WY + 1.2, GZ + 1.0), M_BRICK, W, bevel=0.05)
for i, (dx, dy) in enumerate(((-2.8, -2.6), (2.8, -2.6), (-2.8, 2.6), (2.8, 2.6))):
    C("W_Post%d" % i, 0.07, 3.2, (WX + dx, WY + dy, GZ + 1.6), M_WOOD, W)
B("W_Awning", (6.4, 6.0, 0.06), (WX, WY, GZ + 3.2), M_REED, W, bevel=0.01, rot=(R_(4), 0, 0))
# forge hearth: clay dome with glowing coals
FORGE = C("W_Forge", 0.55, 0.6, (WX + 1.6, WY + 1.8, GZ + 0.3), M_CLAY, W, bevel=0.05)
C("W_Coals", 0.42, 0.08, (WX + 1.6, WY + 1.8, GZ + 0.62), M_COAL, W)
FORGEL = light("W_ForgeLight", 'POINT', (WX + 1.6, WY + 1.6, GZ + 1.0), 300, (1.0, 0.45, 0.12), W, size=0.3)
# stone anvil + stool (smith sits facing +Y toward the anvil)
ANVIL_TOP = GZ + 0.42
anv = B("W_Anvil", (0.46, 0.34, 0.42), (WX, WY + 0.55, GZ + 0.21), noisy("AnvilStone", (0.30, 0.29, 0.30), (0.18, 0.17, 0.19), scale=8, rough=0.5, bump=0.4), W, bevel=0.0)
anv.modifiers.new("sub", 'SUBSURF').levels = 3; anv.modifiers["sub"].render_levels = 3; anv.modifiers["sub"].subdivision_type = 'SIMPLE'
dz_ = anv.modifiers.new("chip", 'DISPLACE'); tz_ = bpy.data.textures.new("anvtex", 'CLOUDS'); tz_.noise_scale = 0.12; dz_.texture = tz_; dz_.strength = 0.025
bv_ = anv.modifiers.new("bev", 'BEVEL'); anv.modifiers.move(2, 0); bv_.width = 0.03; bv_.segments = 3
B("W_StoolSeat", (0.44, 0.36, 0.05), (WX, WY - 0.2, GZ + 0.355), M_WOOD, W, bevel=0.015)
for i, (dx, dy) in enumerate(((-0.17, -0.13), (0.17, -0.13), (-0.17, 0.13), (0.17, 0.13))):
    C("W_StoolLeg%d" % i, 0.025, 0.33, (WX + dx, WY - 0.2 + dy, GZ + 0.165), M_WOOD, W)
B("W_StoolRung", (0.36, 0.03, 0.03), (WX, WY - 0.2, GZ + 0.12), M_WOOD, W, bevel=0.008)
WORK_BLADE = mesh_obj("W_WorkBlade", [(-0.15, -0.025, 0), (0.12, -0.02, 0), (0.17, 0, 0), (0.12, 0.02, 0), (-0.15, 0.025, 0),
                                      (-0.15, -0.025, 0.012), (0.12, -0.02, 0.012), (0.17, 0, 0.012), (0.12, 0.02, 0.012), (-0.15, 0.025, 0.012)],
                      [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0)], M_HOT, W)
WORK_BLADE.location = (WX + 0.02, WY + 0.55, ANVIL_TOP)
# table of bronze, copper and gold work
B("W_Table", (1.5, 0.7, 0.06), (WX - 1.9, WY + 1.6, GZ + 0.72), M_WOOD, W, bevel=0.01)
for i, (dx, dy) in enumerate(((-0.65, -0.28), (0.65, -0.28), (-0.65, 0.28), (0.65, 0.28))):
    B("W_TableLeg%d" % i, (0.06, 0.06, 0.7), (WX - 1.9 + dx, WY + 1.6 + dy, GZ + 0.35), M_WOOD, W, bevel=0.005)
TZ = GZ + 0.75
instance(KHOP, "W_Khopesh1", (WX - 2.25, WY + 1.45, TZ + 0.01), (0, 0, R_(10)), c=W)
instance(KHOP, "W_Khopesh2", (WX - 1.55, WY + 1.82, TZ + 0.01), (0, 0, R_(-160)), c=W)
instance(VASE, "W_Vase", (WX - 2.5, WY + 1.8, TZ + 0.16), c=W)
instance(SCARAB, "W_Scarab", (WX - 1.35, WY + 1.45, TZ + 0.012), (R_(90), 0, 0), c=W)
for i in range(3):
    o = B("W_Ingot%d" % i, (0.22, 0.14, 0.03), (WX - 2.05 + 0.24 * i, WY + 1.75, TZ + 0.015 + 0.0), M_COPPER, W, bevel=0.012, rot=(0, 0, R_(rnd.uniform(-15, 15))))
C("W_GoldBowl", 0.09, 0.05, (WX - 1.25, WY + 1.8, TZ + 0.025), M_GOLD, W, bevel=0.02)
B("W_Cloth", (0.5, 0.26, 0.006), (WX - 1.75, WY + 1.45, TZ + 0.003), mat("WorkCloth", (0.80, 0.70, 0.55), rough=0.9), W, bevel=0.002)
DAG_W = instance(DAG, "Dagger_Workshop", (WX - 1.75, WY + 1.45, TZ + 0.022), (0, 0, R_(8)), c=W)
light("W_Fill", 'AREA', (WX - 1, WY - 3, GZ + 2.4), 300, (1.0, 0.85, 0.65), W, size=3.0, rot=(R_(60), 0, 0))

# ================================================================== MUSEUM (x = 300)
MU = "Museum"; MX = 300.0
B("M_Floor", (9, 7, 0.2), (MX, 0, -0.1), M_MARBLE, MU, bevel=0)
B("M_WallN", (9, 0.3, 5), (MX, 3.6, 2.5), M_TEALWALL, MU, bevel=0); B("M_WallS", (9, 0.3, 5), (MX, -3.6, 2.5), M_TEALWALL, MU, bevel=0)
B("M_WallE", (0.3, 7, 5), (MX + 4.6, 0, 2.5), M_TEALWALL, MU, bevel=0)
B("M_WallW1", (0.3, 2.6, 5), (MX - 4.6, -2.2, 2.5), M_TEALWALL, MU, bevel=0); B("M_WallW2", (0.3, 2.6, 5), (MX - 4.6, 2.2, 2.5), M_TEALWALL, MU, bevel=0)
B("M_WallW3", (0.3, 1.8, 2.6), (MX - 4.6, 0, 1.3), M_TEALWALL, MU, bevel=0)
MWIN = B("M_Window", (0.1, 1.8, 2.0), (MX - 4.7, 0, 3.6), emis("WindowGlow", (0.85, 0.93, 1.0), 6.0), MU, bevel=0)
B("M_Ceiling", (9, 7, 0.2), (MX, 0, 5.1), M_TEALWALL, MU, bevel=0)
B("M_Plinth", (0.6, 0.6, 1.0), (MX, 0, 0.5), M_PLINTH, MU, bevel=0.02)
B("M_Cushion", (0.5, 0.24, 0.05), (MX, 0, 1.025), M_VELVET, MU, bevel=0.02)
DAG_M = instance(DAG, "Dagger_Museum", (MX, 0, 1.075), (0, 0, R_(0)), c=MU)
for i, (dx, dy, o_) in enumerate(((-2.2, 2.2, SCARAB), (2.2, 2.2, VASE), (2.2, -2.2, KHOP))):
    B("M_Plinth%d" % i, (0.5, 0.5, 0.9), (MX + dx, dy, 0.45), M_PLINTH, MU, bevel=0.02)
    instance(o_, "M_Item%d" % i, (MX + dx, dy, 0.9 + o_.dimensions.z / 2 + 0.01), c=MU)
MSUN = light("M_SunBeam", 'SPOT', (MX - 5.5, 0, 4.2), 2500, (1.0, 0.85, 0.6), MU, size=0.3)
MSUN.data.spot_size = R_(30); aim(MSUN, (MX, 0, 1.0))
light("M_Fill", 'AREA', (MX + 2, -2, 4.5), 500, (0.85, 0.9, 1.0), MU, size=4.0)
light("M_Spot", 'SPOT', (MX + 0.5, -0.8, 4.6), 400, (1.0, 0.95, 0.85), MU, size=0.2).data.spot_size = R_(25)
aim(bpy.data.objects["M_Spot"], (MX, 0, 1.05))

# ================================================================== LAB (x = 400)
LB = "Lab"; LX = 400.0
B("L_Floor", (9, 7, 0.2), (LX, 0, -0.1), M_LABFLOOR, LB, bevel=0)
B("L_WallN", (9, 0.3, 3.4), (LX, 3.2, 1.7), M_LABWALL, LB, bevel=0); B("L_WallE", (0.3, 7, 3.4), (LX + 4.3, 0, 1.7), M_LABWALL, LB, bevel=0)
B("L_WallW", (0.3, 7, 3.4), (LX - 4.3, 0, 1.7), M_LABWALL, LB, bevel=0); B("L_WallS", (9, 0.3, 3.4), (LX, -3.6, 1.7), M_LABWALL, LB, bevel=0)
B("L_Ceiling", (9, 7, 0.2), (LX, 0, 3.5), M_LABWALL, LB, bevel=0)
BENCH_Z = 0.92
B("L_Bench", (2.4, 0.8, 0.05), (LX, 0, BENCH_Z - 0.025), M_BENCH, LB, bevel=0.01)
B("L_BenchBody", (2.3, 0.7, BENCH_Z - 0.05), (LX, 0.02, (BENCH_Z - 0.05) / 2), M_CASE, LB, bevel=0.01)
# scanner: equipment case base (logo on its front), sample bed with the dagger, a gantry that slides along X
SC_Z = BENCH_Z + 0.16
CASE = B("L_ScannerCase", (1.0, 0.45, 0.16), (LX - 0.2, -0.05, BENCH_Z + 0.08), M_CASE, LB, bevel=0.012)
B("L_ScanBed", (0.8, 0.3, 0.012), (LX - 0.2, -0.05, SC_Z + 0.006), mat("BedBlack", (0.02, 0.02, 0.03), rough=0.3), LB, bevel=0.003)
DAG_L = instance(DAG, "Dagger_Lab", (LX - 0.2, -0.05, SC_Z + 0.012 + 0.014), c=LB)
GANTRY = bpy.data.objects.new("L_Gantry", None); col(LB).objects.link(GANTRY); GANTRY.location = (LX - 0.55, -0.05, SC_Z)
for nm, s, l in (("L_GantryL", (0.06, 0.05, 0.32), (0, 0.24, 0.16)), ("L_GantryR", (0.06, 0.05, 0.32), (0, -0.24, 0.16)),
                 ("L_GantryTop", (0.10, 0.54, 0.07), (0, 0, 0.34)), ("L_GantryHead", (0.12, 0.14, 0.10), (0, 0, 0.26))):
    o = B(nm, s, l, M_DARKMETAL if nm != "L_GantryHead" else mat("HeadWhite", (0.9, 0.9, 0.92), rough=0.3), LB, bevel=0.008); o.parent = GANTRY
beam = mesh_obj("L_ScanBeam", [(-0.004, -0.15, 0.01), (0.004, -0.15, 0.01), (0.004, 0.15, 0.01), (-0.004, 0.15, 0.01),
                               (-0.004, -0.05, 0.21), (0.004, -0.05, 0.21), (0.004, 0.05, 0.21), (-0.004, 0.05, 0.21)],
                [(0, 1, 2, 3), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)], M_BEAM, LB)
beam.parent = GANTRY; beam.visible_shadow = False
# logo plate on the case front and on a flight case
lg = bpy.data.objects.new("L_LogoCase", bpy.data.meshes.new("LogoPlane")); col(LB).objects.link(lg)
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5); bm.to_mesh(lg.data); bm.free()
uv = lg.data.uv_layers.new(); lg.data.materials.append(M_LOGO_W)
im = M_LOGO_W.node_tree.nodes[[n.name for n in M_LOGO_W.node_tree.nodes if n.type == 'TEX_IMAGE'][0]].image
asp = im.size[1] / im.size[0] if im.size[0] else 0.3
lg.scale = (0.5, 0.5 * asp, 1); lg.rotation_euler = (R_(90), 0, 0); lg.location = (LX - 0.2, -0.05 - 0.226, BENCH_Z + 0.08)
lg.scale = (0.42, 0.42 * asp, 1)
FCASE = B("L_FlightCase", (0.7, 0.4, 0.45), (LX + 1.6, -0.6, 0.225), mat("FlightCase", (0.85, 0.12, 0.08), rough=0.35), LB, bevel=0.02)
lg2 = lg.copy(); lg2.name = "L_LogoFlight"; col(LB).objects.link(lg2); lg2.data = lg.data.copy(); lg2.data.materials[0] = M_LOGO_W
lg2.location = (LX + 1.6, -0.6 - 0.201, 0.25); lg2.scale = (0.6, 0.6 * asp, 1)
# monitor on an arm, facing the scientist's side and the camera
MON = B("L_Monitor", (0.62, 0.04, 0.40), (LX + 0.75, 0.05, BENCH_Z + 0.48), M_CASE, LB, bevel=0.01, rot=(0, 0, R_(-25)))
SCR = bpy.data.objects.new("L_Screen", bpy.data.meshes.new("Screen")); col(LB).objects.link(SCR)
bm = bmesh.new(); bm.loops.layers.uv.new("UVMap"); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5, calc_uvs=True); bm.to_mesh(SCR.data); bm.free()
SCR.data.materials.append(M_SCREEN); SCR.parent = MON; SCR.location = (0, -0.0205, 0); SCR.rotation_euler = (R_(90), 0, 0); SCR.scale = (1.14, 0.72, 1)
C("L_MonStand", 0.03, 0.30, (LX + 0.80, 0.16, BENCH_Z + 0.15), M_DARKMETAL, LB)
for i in range(3):
    C("L_Vial%d" % i, 0.02, 0.12, (LX + 1.0 + 0.06 * i, 0.25, BENCH_Z + 0.06), mat("Vial%d" % i, ((0.1, 0.8, 0.3), (0.9, 0.2, 0.6), (0.2, 0.5, 1.0))[i], rough=0.2), LB)
light("L_Key", 'AREA', (LX - 1.0, -2.0, 2.6), 380, (0.95, 0.95, 1.0), LB, size=2.0, rot=(R_(55), 0, R_(-25)))
light("L_Rim", 'AREA', (LX + 1.5, 2.0, 2.4), 260, (1.0, 0.45, 0.85), LB, size=1.5, rot=(R_(-55), 0, R_(140)))
light("L_ScreenGlow", 'POINT', (LX + 0.6, -0.3, BENCH_Z + 0.5), 25, (0.4, 0.9, 1.0), LB, size=0.2)

# ================================================================== SPACE (x = 2000)
S = "Space"; SX = 2000.0
METEOR.location = (SX, 0, 0)
# cut one face flat and give it the polished, etched Widmanstaetten face
bm = bmesh.new(); bm.from_mesh(METEOR.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
ymin_ = min(v.co.y for v in bm.verts)
# no cut (a cut left see-through holes): the polished, etched window is the material on the faces of the -Y side nearest the surface
METEOR.data.materials.append(M_WIDMAN); wi_ = len(METEOR.data.materials) - 1
# grind a small flat window: the verts that stick out furthest on -Y are pushed back onto one plane (no holes)
# a small round window: a disc (radius 12% of the rock's width) around the outermost -Y point, ground flat
ext_y = max(v.co.y for v in bm.verts) - ymin_
xs_ = [v.co.x for v in bm.verts]; zs_ = [v.co.z for v in bm.verts]
wr_ = 0.12 * min(max(xs_) - min(xs_), max(zs_) - min(zs_))
v0_ = min(bm.verts, key=lambda v: v.co.y); cx_, cz_ = v0_.co.x, v0_.co.z
def _dd(v): return math.hypot(v.co.x - cx_, v.co.z - cz_)
disc_ = [v for v in bm.verts if _dd(v) < wr_ and v.co.y < ymin_ + 0.5 * ext_y]
py_ = sorted(v.co.y for v in disc_)[len(disc_) // 2]          # median depth: the ground plane
for v in disc_: v.co.y = py_
win_f = [f_ for f_ in bm.faces if all(_dd(v) < wr_ and abs(v.co.y - py_) < 1e-6 for v in f_.verts)]
for f_ in win_f: f_.material_index = wi_; f_.smooth = False
if win_f:
    c_ = sum((f_.calc_center_median() for f_ in win_f), Vector()) / len(win_f); METEOR["window"] = list(c_)
    METEOR["win_r"] = max((v.co - c_).length for f_ in win_f for v in f_.verts)
    print("METEOR window r", METEOR["win_r"], "faces", len(win_f), "ext_y", ext_y)
    print("METEOR window faces", len(win_f), "centre", tuple(round(x, 3) for x in c_))
bm.to_mesh(METEOR.data); bm.free()
EARTH = bpy.data.objects.new("S_Earth", bpy.data.meshes.new("Earth")); col(S).objects.link(EARTH)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=300); bm.to_mesh(EARTH.data); bm.free()
for f_ in EARTH.data.polygons: f_.use_smooth = True
EARTH.location = (SX, 30, -340)
M_EARTH = mat("Earth", (0.05, 0.25, 0.75), rough=0.5); N, L = nodes(M_EARTH); pe = N["Principled BSDF"]
tce = N.new("ShaderNodeTexCoord"); nze = N.new("ShaderNodeTexNoise"); nze.inputs["Scale"].default_value = 3.5; nze.inputs["Detail"].default_value = 6
L.new(tce.outputs["Generated"], nze.inputs["Vector"])
cre = N.new("ShaderNodeValToRGB"); cre.color_ramp.interpolation = 'CONSTANT'
cre.color_ramp.elements[0].color = (0.03, 0.18, 0.65, 1); cre.color_ramp.elements[1].position = 0.56; cre.color_ramp.elements[1].color = (0.78, 0.58, 0.30, 1)
e3 = cre.color_ramp.elements.new(0.64); e3.color = (0.20, 0.50, 0.18, 1)
L.new(nze.outputs["Fac"], cre.inputs["Fac"])
nzc = N.new("ShaderNodeTexNoise"); nzc.inputs["Scale"].default_value = 6; L.new(tce.outputs["Generated"], nzc.inputs["Vector"])
crc = N.new("ShaderNodeMapRange"); crc.inputs["From Min"].default_value = 0.55; crc.inputs["From Max"].default_value = 0.68; L.new(nzc.outputs["Fac"], crc.inputs["Value"])
mxc = N.new("ShaderNodeMix"); mxc.data_type = 'RGBA'; L.new(crc.outputs[0], mxc.inputs["Factor"]); L.new(cre.outputs["Color"], mxc.inputs["A"]); mxc.inputs["B"].default_value = (1, 1, 1, 1)
L.new(mxc.outputs["Result"], pe.inputs["Base Color"])
lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.25; L.new(lw.outputs["Facing"], pe.inputs["Coat Weight"])
pe.inputs["Emission Color"].default_value = (0.3, 0.6, 1.0, 1); L.new(lw.outputs["Facing"], pe.inputs["Emission Strength"])
EARTH.data.materials.append(M_EARTH)
SDOME = bpy.data.objects.new("S_StarDome", STARS.data); col(S).objects.link(SDOME); SDOME.location = (SX, 0, 0); SDOME.scale = (0.6, 0.6, 0.6)
SDOME.visible_shadow = False
light("S_Sun", 'SUN', (SX, 0, 50), 5.0, (1.0, 0.95, 0.9), S, rot=(R_(60), R_(20), R_(30)))
TRAIL = bpy.data.objects.new("S_Trail", bpy.data.meshes.new("Trail")); col(S).objects.link(TRAIL)
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=24, radius1=1.0, radius2=0.1, depth=8); bm.to_mesh(TRAIL.data); bm.free()
M_TRAIL = emis("FireTrail", (1.0, 0.45, 0.10), 18.0); TRAIL.data.materials.append(M_TRAIL); TRAIL.visible_shadow = False
for f_ in TRAIL.data.polygons: f_.use_smooth = True

# ================================================================== the falling meteor in the valley + impact pieces
FALL = METEOR.copy(); FALL.data = METEOR.data; FALL.name = "V_FallingMeteor"; col(V).objects.link(FALL); FALL.scale = (1.4, 1.4, 1.4)
FTRAIL = TRAIL.copy(); FTRAIL.name = "V_FallTrail"; col(V).objects.link(FTRAIL)
FTRAIL.data = TRAIL.data
FIREBALL = bpy.data.objects.new("V_Fireball", bpy.data.meshes.new("Fireball")); col(V).objects.link(FIREBALL)
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0); bm.to_mesh(FIREBALL.data); bm.free()
M_FB = noisy("FireballMat", (1.0, 0.55, 0.1), (1.0, 0.85, 0.4), scale=3, rough=1.0, bump=0)
pf = M_FB.node_tree.nodes["Principled BSDF"]; pf.inputs["Emission Strength"].default_value = 3.5
M_FB.node_tree.links.new(pf.inputs["Base Color"].links[0].from_socket, pf.inputs["Emission Color"])
FIREBALL.data.materials.append(M_FB); FIREBALL.visible_shadow = False
d = FIREBALL.modifiers.new("lumpy", 'DISPLACE'); tx = bpy.data.textures.new("fbtex", 'CLOUDS'); tx.noise_scale = 0.4; d.texture = tx; d.strength = 0.35
DUST = bpy.data.objects.new("V_DustRing", bpy.data.meshes.new("DustRing")); col(V).objects.link(DUST)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1.0); bm.to_mesh(DUST.data); bm.free()
DUST.data.materials.append(noisy("DustMat", (0.90, 0.62, 0.36), (0.75, 0.50, 0.30), scale=2, rough=1.0, bump=0.3))
d = DUST.modifiers.new("lumpy", 'DISPLACE'); tx2 = bpy.data.textures.new("dusttex", 'CLOUDS'); tx2.noise_scale = 0.35; d.texture = tx2; d.strength = 0.45
for f_ in DUST.data.polygons: f_.use_smooth = True
CRATER = C("V_CraterRim", 6, 0.8, (0, 0, -100), M_SAND, V, verts=48, bevel=0.3)
DEBRIS = []
for i in range(18):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rnd.uniform(0.25, 0.7), location=(0, 0, -100))
    o = bpy.context.active_object; o.name = "V_Debris%d" % i; o.data.materials.append(M_ROCK if i % 3 else M_HOT)
    dd = o.modifiers.new("rough", 'DISPLACE'); dd.texture = tx; dd.strength = 0.25
    to_col(o, V); DEBRIS.append(o)

# ================================================================== CHARACTERS
for _m in list(bpy.data.materials) + list(bpy.data.textures) + list(bpy.data.images): _m.use_fake_user = True
def dress_tex(rig, garment_key, png):
    img = bpy.data.images.load(os.path.join(PKG, "assets", "tex", png))
    for c in rig.children:
        if c.type != 'MESH': continue
        for m in c.data.materials:
            if not m or not m.use_nodes: continue
            for n in m.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image and garment_key in n.image.name and "diffuse" in n.image.name:
                    n.image = img
def setup(rig, body):
    bake_keys(body); eye_fix(rig)
    for c in rig.children:
        if c.type == 'MESH':
            for m in c.data.materials:
                if m and "hair" in m.name.lower(): pass
ARCH, ARCH_B = human("Arch", 1.0, 0.55, {"caucasian": 0.9, "asian": 0.05, "african": 0.05}, "short02/short02.mhclo",
                     "middleage_caucasian_male/middleage_caucasian_male.mhmat", "eyebrow001/eyebrow001.mhclo", height=0.55, weight=0.45,
                     muscle=0.5, clothes=["male_casualsuit01/male_casualsuit01.mhclo", "shoes02/shoes02.mhclo"])
setup(ARCH, ARCH_B); dress_tex(ARCH, "casualsuit01", "arch_suit_diffuse.png")
SMITH, SMITH_B = human("Smith", 1.0, 0.42, {"caucasian": 0.45, "african": 0.5, "asian": 0.05}, "short01/short01.mhclo",
                       "young_african_male/young_african_male.mhmat", "eyebrow003/eyebrow003.mhclo", height=0.55, weight=0.5,
                       muscle=0.65, clothes=["male_casualsuit06/male_casualsuit06.mhclo", "shoes03/shoes03.mhclo"])
setup(SMITH, SMITH_B); dress_tex(SMITH, "casualsuit06", "smith_suit_diffuse.png")
# the same smith, years earlier, standing in the open desert: he watches the meteorite fall (own rig, no hammer or tongs)
SMITH2, SMITH2_B = human("Smith2", 1.0, 0.42, {"caucasian": 0.45, "african": 0.5, "asian": 0.05}, "short01/short01.mhclo",
                         "young_african_male/young_african_male.mhmat", "eyebrow003/eyebrow003.mhclo", height=0.55, weight=0.5,
                         muscle=0.65, clothes=["male_casualsuit06/male_casualsuit06.mhclo", "shoes03/shoes03.mhclo"])
setup(SMITH2, SMITH2_B); dress_tex(SMITH2, "casualsuit06", "smith_suit_diffuse.png")
SCI, SCI_B = human("Sci", 0.0, 0.62, {"asian": 0.8, "caucasian": 0.2, "african": 0.0}, "ponytail01/ponytail01.mhclo",
                   "young_asian_female/young_asian_female.mhmat", "eyebrow010/eyebrow010.mhclo", height=0.45, weight=0.45,
                   muscle=0.45, clothes=["female_casualsuit01/female_casualsuit01.mhclo", "shoes01/shoes01.mhclo"])
setup(SCI, SCI_B); dress_tex(SCI, "casualsuit01", "sci_suit_diffuse.png")
MUM, MUM_B = human("Mummy", 1.0, 0.4, {"caucasian": 0.5, "african": 0.5, "asian": 0.0}, "",
                   "young_caucasian_male/young_caucasian_male.mhmat", "", height=0.45, weight=0.3, muscle=0.3)
bake_keys(MUM_B)
for c in list(MUM.children):
    if c.type == 'MESH' and c != MUM_B: bpy.data.objects.remove(c, do_unlink=True)
MUM_B.data.materials.clear(); MUM_B.data.materials.append(M_BANDAGE)
eye_group_fix()
for _m in list(bpy.data.materials) + list(bpy.data.textures) + list(bpy.data.images): _m.use_fake_user = False
M_LINEN.use_fake_user = True   # kept for the shroud (stage B)
for o in (ARCH, SMITH, SMITH2, SCI, MUM):
    to_col(o, "Chars")
    for c in o.children: to_col(c, "Chars")

# world: sky gradient (keyed day / night in stage B)
w = bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True; nt = w.node_tree
bg = nt.nodes["Background"]; sky = nt.nodes.new("ShaderNodeTexGradient"); tcw = nt.nodes.new("ShaderNodeTexCoord")
mpw = nt.nodes.new("ShaderNodeMapping"); mpw.inputs["Rotation"].default_value = (0, R_(-90), 0)
nt.links.new(tcw.outputs["Generated"], mpw.inputs["Vector"])
crw = nt.nodes.new("ShaderNodeValToRGB"); crw.name = "SkyRamp"
crw.color_ramp.elements[0].position = 0.45; crw.color_ramp.elements[0].color = (0.85, 0.94, 1.0, 1)
crw.color_ramp.elements[1].position = 0.75; crw.color_ramp.elements[1].color = (0.12, 0.50, 0.95, 1)
sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tcw.outputs["Generated"], sep.inputs[0])
nt.links.new(sep.outputs[2], crw.inputs["Fac"]); nt.links.new(crw.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.7

# render settings (fast-render rules)
sc.render.engine = 'CYCLES'; cy = sc.cycles
cy.samples = 24; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05; cy.adaptive_min_samples = 8
cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 4; cy.transparent_max_bounces = 8
cy.caustics_reflective = False; cy.caustics_refractive = False; cy.use_denoising = True
sc.render.use_persistent_data = True; sc.render.use_motion_blur = False
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 1; cy.texture_limit_render = '2048'
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: sc.view_settings.look = 'Punchy'
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("BUILD_DONE", OUT)
