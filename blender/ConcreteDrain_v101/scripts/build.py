"""C22 ConcreteDrain v101 scene build.
blender -b --python build.py -- ASSET_DIR OUT.blend
Layout (metres): street along X, her drain inlet at (0, YC). YC is also the diorama cut plane:
everything at y < YC is the front SLAB, which slides away in S4 to reveal the soil cross-section.
"""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Quaternion, Euler

A = sys.argv[sys.argv.index("--") + 1:]
AS, OUT = A[0], A[1]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cast_pose as cp

FILM = os.path.dirname(HERE)
CH = os.path.join(FILM, "chars")
random.seed(22)
FPS = 60
F_END = 3060
YC = 6.15          # cut plane = drain/pipe centre line
ZP = -1.75         # main pipe centre
INLETS = [-6.0, 0.0, 6.0]
POND_X = (10.0, 18.0)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, F_END
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.engine = 'CYCLES'
sc.cycles.samples = 64
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.05
sc.cycles.use_denoising = True
sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.device = 'CPU'
sc.cycles.max_bounces = 8
sc.cycles.caustics_reflective = False
sc.cycles.caustics_refractive = False
sc.render.use_persistent_data = True
sc.render.use_motion_blur = False          # animated look: off (STYLE_ANIMATED.md)
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.filepath = "//render/ConcreteDrain_v101_####"
sc.view_settings.view_transform = 'AgX'
try:
    sc.view_settings.look = 'AgX - Punchy'
except Exception:
    sc.view_settings.look = 'Punchy'
sc.view_settings.exposure = 0.60
# grade (style gate): display-space S-curve on top of AgX Punchy; tested to pass style_check 4/5 (contrast 0.20, brightness 0.34)
sc.view_settings.use_curve_mapping = True
_cm = sc.view_settings.curve_mapping
_cm.curves[3].points.new(0.25, 0.10)
_cm.curves[3].points.new(0.75, 0.95)
_cm.update()
col_root = sc.collection


def new_col(n):
    c = bpy.data.collections.new(n)
    col_root.children.link(c)
    return c


C_SET, C_FX, C_CH, C_S2 = new_col("SET"), new_col("FX"), new_col("CHARS"), new_col("S2_PIPE_INTERIOR")


def link(o, c=None):
    (c or C_SET).objects.link(o)
    return o


# ---------------------------------------------------------------- materials
def img(path, non_color=False):
    i = bpy.data.images.load(path, check_existing=True)
    if non_color:
        i.colorspace_settings.name = 'Non-Color'
    return i


def pbr(name, tex, scale=1.0, sat=1.0, val=1.0, hue=0.5, rough_mul=1.0, tint=None, proj_box=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    bs = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    L.new(tc.outputs["Object" if proj_box else "UV"], mp.inputs["Vector"])
    d = N.new("ShaderNodeTexImage")
    d.image = img(f"{AS}/ph/{tex}/textures/{tex}_diff_2k.jpg")
    r = N.new("ShaderNodeTexImage")
    r.image = img(f"{AS}/ph/{tex}/textures/{tex}_rough_2k.jpg", True)
    nm = N.new("ShaderNodeTexImage")
    nm.image = img(f"{AS}/ph/{tex}/textures/{tex}_nor_gl_2k.exr", True)
    for t in (d, r, nm):
        if proj_box:
            t.projection = 'BOX'
            t.projection_blend = 0.2
        L.new(mp.outputs[0], t.inputs[0])
    hsv = N.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = sat
    hsv.inputs["Value"].default_value = val
    hsv.inputs["Hue"].default_value = hue
    L.new(d.outputs[0], hsv.inputs["Color"])
    if tint:
        mx = N.new("ShaderNodeMix")
        mx.data_type = 'RGBA'
        mx.blend_type = 'MULTIPLY'
        mx.inputs[0].default_value = 1.0
        mx.inputs[7].default_value = (*tint, 1)
        L.new(hsv.outputs[0], mx.inputs[6])
        L.new(mx.outputs[2], bs.inputs["Base Color"])
    else:
        L.new(hsv.outputs[0], bs.inputs["Base Color"])
    rm = N.new("ShaderNodeMath")
    rm.operation = 'MULTIPLY'
    rm.inputs[1].default_value = rough_mul
    L.new(r.outputs[0], rm.inputs[0])
    L.new(rm.outputs[0], bs.inputs["Roughness"])
    nn = N.new("ShaderNodeNormalMap")
    L.new(nm.outputs[0], nn.inputs["Color"])
    L.new(nn.outputs[0], bs.inputs["Normal"])
    return m


def flat(name, rgb, rough=0.4, metal=0.0, emit=None, estr=0.0, alpha=1.0, spec=0.5, trans=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Transmission Weight"].default_value = trans
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = estr
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m


def hexc(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


M_ASPH = pbr("asphalt", "asphalt_02", scale=0.25, sat=1.0, val=1.1, proj_box=True)
M_CONC = pbr("concrete_pale", "concrete_floor_02", scale=0.4, sat=0.6, val=1.25, proj_box=True)
M_LAWN = pbr("lawn", "grass_path_2", scale=0.3, sat=1.5, val=1.1, hue=0.53, tint=(0.62, 1.0, 0.45), proj_box=True)
M_MUD = pbr("pond_bank", "brown_mud_02", scale=0.3, sat=1.2, proj_box=True)
M_PIPE = pbr("pipe_concrete", "concrete_floor_02", scale=0.6, sat=0.4, val=1.6, tint=(0.80, 0.95, 0.97), proj_box=True)

# wet / hardening concrete: one material, a keyed "Set" value mixes glossy dark grey -> matte pale grey
M_WET = bpy.data.materials.new("concrete_wet")
M_WET.use_nodes = True
nt = M_WET.node_tree
bs = nt.nodes["Principled BSDF"]
setv = nt.nodes.new("ShaderNodeValue")
setv.name = "SET"
setv.outputs[0].default_value = 0.0
noise = nt.nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 18
mixc = nt.nodes.new("ShaderNodeMix")
mixc.data_type = 'RGBA'
mixc.inputs[6].default_value = (0.20, 0.21, 0.22, 1)
mixc.inputs[7].default_value = (0.42, 0.43, 0.43, 1)
nt.links.new(setv.outputs[0], mixc.inputs[0])
nt.links.new(mixc.outputs[2], bs.inputs["Base Color"])
mixr = nt.nodes.new("ShaderNodeMapRange")
mixr.inputs["To Min"].default_value = 0.12
mixr.inputs["To Max"].default_value = 0.8
nt.links.new(setv.outputs[0], mixr.inputs["Value"])
nt.links.new(mixr.outputs[0], bs.inputs["Roughness"])
bs.inputs["Specular IOR Level"].default_value = 0.7
bump = nt.nodes.new("ShaderNodeBump")
bump.inputs["Strength"].default_value = 0.25
nt.links.new(noise.outputs[0], bump.inputs["Height"])
nt.links.new(bump.outputs[0], bs.inputs["Normal"])
SETV = setv

# soil cross-section: warm layered bands (stylised, glossy-clean), keyed by object Z
M_SOIL = bpy.data.materials.new("soil_section")
M_SOIL.use_nodes = True
nt = M_SOIL.node_tree
bs = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord")
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(tc.outputs["Object"], sep.inputs[0])
wn = nt.nodes.new("ShaderNodeTexNoise")
wn.inputs["Scale"].default_value = 1.2
addz = nt.nodes.new("ShaderNodeMath")
addz.operation = 'ADD'
mulz = nt.nodes.new("ShaderNodeMath")
mulz.operation = 'MULTIPLY'
mulz.inputs[1].default_value = 0.18
nt.links.new(tc.outputs["Object"], wn.inputs["Vector"])
nt.links.new(wn.outputs[0], mulz.inputs[0])
nt.links.new(sep.outputs[2], addz.inputs[0])
nt.links.new(mulz.outputs[0], addz.inputs[1])
ramp = nt.nodes.new("ShaderNodeValToRGB")
mr = nt.nodes.new("ShaderNodeMapRange")
mr.inputs["From Min"].default_value = -3.2
mr.inputs["From Max"].default_value = 0.2
nt.links.new(addz.outputs[0], mr.inputs["Value"])
nt.links.new(mr.outputs[0], ramp.inputs[0])
cr = ramp.color_ramp
cr.interpolation = 'CONSTANT'
cols = ["#8A4B22", "#A95F2A", "#C77B34", "#D99A4E", "#B86A2E", "#E0AE63", "#5E8F2E"]
pos = [0.0, 0.18, 0.36, 0.55, 0.72, 0.86, 0.955]
cr.elements[0].position, cr.elements[0].color = 0.0, (*hexc(cols[0]), 1)
cr.elements[1].position, cr.elements[1].color = pos[1], (*hexc(cols[1]), 1)
for p, c in zip(pos[2:], cols[2:]):
    e = cr.elements.new(p)
    e.color = (*hexc(c), 1)
grain = nt.nodes.new("ShaderNodeTexNoise")
grain.inputs["Scale"].default_value = 60
bmp = nt.nodes.new("ShaderNodeBump")
bmp.inputs["Strength"].default_value = 0.35
nt.links.new(grain.outputs[0], bmp.inputs["Height"])
nt.links.new(bmp.outputs[0], bs.inputs["Normal"])
nt.links.new(ramp.outputs[0], bs.inputs["Base Color"])
bs.inputs["Roughness"].default_value = 0.55

M_WATER = flat("water", hexc("#19B8D8"), rough=0.04, trans=0.55, spec=0.5)
M_WATER.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.33
M_FLOOD = flat("flood_water", hexc("#36C6DA"), rough=0.06, trans=0.62, spec=0.3)
M_FLOOD.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.2
M_FLOW = flat("flow_ribbon", hexc("#2FD8FF"), rough=0.1, emit=hexc("#2FD8FF"), estr=1.3)
M_RED = flat("plug_glow", hexc("#FF2A1A"), rough=0.3, emit=hexc("#FF2A1A"), estr=0.0)
M_ORANGE = flat("counter_orange", hexc("#FF8A12"), rough=0.25, emit=hexc("#FF7A00"), estr=3.0)
M_WHITE = flat("counter_white", (0.95, 0.95, 0.95), rough=0.3, emit=(1, 1, 1), estr=1.2)
M_PAPER = flat("paper", (0.92, 0.92, 0.9), rough=0.6)
M_INK = flat("ink", (0.03, 0.03, 0.05), rough=0.5)
M_INKRED = flat("ink_red", hexc("#D21A12"), rough=0.5)


# ---------------------------------------------------------------- world: approved sky-blue gradient, no clouds
w = bpy.data.worlds.new("SkyGradient")
sc.world = w
w.use_nodes = True
nt = w.node_tree
bg = nt.nodes["Background"]
tc = nt.nodes.new("ShaderNodeTexCoord")
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(tc.outputs["Generated"], sep.inputs[0])
mr = nt.nodes.new("ShaderNodeMapRange")
mr.inputs["From Min"].default_value = 0.0
mr.inputs["From Max"].default_value = 0.75
nt.links.new(sep.outputs[2], mr.inputs["Value"])
rp = nt.nodes.new("ShaderNodeValToRGB")
rp.color_ramp.elements[0].color = (*hexc("#5CCFF5"), 1)
rp.color_ramp.elements[1].color = (*hexc("#0E8FCF"), 1)
rp.color_ramp.interpolation = 'EASE'
nt.links.new(mr.outputs[0], rp.inputs[0])
# light path: camera sees the gradient, lighting gets a brighter neutral-blue sky fill
lp = nt.nodes.new("ShaderNodeLightPath")
mixs = nt.nodes.new("ShaderNodeMixShader")
bg2 = nt.nodes.new("ShaderNodeBackground")
bg2.inputs["Color"].default_value = (0.55, 0.75, 0.95, 1)
bg2.inputs["Strength"].default_value = 1.0
nt.links.new(rp.outputs[0], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 1.0
nt.links.new(lp.outputs["Is Camera Ray"], mixs.inputs[0])
nt.links.new(bg2.outputs[0], mixs.inputs[1])
nt.links.new(bg.outputs[0], mixs.inputs[2])
nt.links.new(mixs.outputs[0], nt.nodes["World Output"].inputs[0])
SKY_DEEP = mr   # keyed during the rain: From Max lowers -> sky shifts toward its own deep end

sun = bpy.data.lights.new("Sun", 'SUN')
sun.energy = 4.2
sun.angle = math.radians(1.5)
sun.color = (1.0, 0.95, 0.88)
so = link(bpy.data.objects.new("Sun", sun))
so.rotation_euler = (math.radians(42), math.radians(-18), math.radians(-35))


# ---------------------------------------------------------------- geometry helpers
def box(name, x0, x1, y0, y1, z0, z1, mat, col=None):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(x1 - x0, y1 - y0, z1 - z0), verts=bm.verts)
    bmesh.ops.translate(bm, vec=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    o = link(bpy.data.objects.new(name, me), col)
    o.data.materials.append(mat)
    return o


def cyl(name, r, depth, loc, rot=(0, 0, 0), mat=None, col=None, verts=48, inner=None):
    """closed cylinder, or a tube (inner radius) with open ends."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    if inner is None:
        bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=depth)
    else:
        bmesh.ops.create_cone(bm, cap_ends=False, segments=verts, radius1=r, radius2=r, depth=depth)
        g = bmesh.ops.create_cone(bm, cap_ends=False, segments=verts, radius1=inner, radius2=inner, depth=depth)
        bmesh.ops.reverse_faces(bm, faces=list({f for v in g["verts"] for f in v.link_faces}))
        # rings at the ends
        bm.verts.ensure_lookup_table()
    bm.to_mesh(me)
    bm.free()
    o = link(bpy.data.objects.new(name, me), col)
    o.location = loc
    o.rotation_euler = rot
    if mat:
        o.data.materials.append(mat)
    return o


def apply_tf(o):
    o.data.transform(o.matrix_basis)
    o.matrix_basis = Matrix.Identity(4)


def bisect(o, keep_back=True, y=YC):
    """cut a mesh at the plane y = YC; keep the back (y >= YC) or the front part, fill the cut."""
    apply_tf(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, y, 0), plane_no=(0, 1, 0),
                                 clear_inner=keep_back, clear_outer=not keep_back)
    bm.to_mesh(o.data)
    bm.free()
    return o


def boolean_diff(target, cutters):
    for c in cutters:
        m = target.modifiers.new("b_" + c.name, 'BOOLEAN')
        m.operation = 'DIFFERENCE'
        m.object = c
        m.solver = 'EXACT'
    bpy.context.view_layer.objects.active = target
    for m in list(target.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)


def import_glb(path, name, col=None):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name, None)
    link(root, col)
    for o in new:
        for c in o.users_collection:
            c.objects.unlink(o)
        (col or C_SET).objects.link(o)
        if o.parent is None:
            o.parent = root
    return root, new


def append_ph(blend, names=None, col=None):
    with bpy.data.libraries.load(blend) as (fr, to):
        to.objects = [n for n in fr.objects if (names is None or n in names)]
    out = []
    for o in to.objects:
        if o is None:
            continue
        (col or C_SET).objects.link(o)
        out.append(o)
    return out


def hide_key(o, f, hidden):
    for oo in [o] + list(o.children_recursive):
        oo.hide_render = hidden
        oo.hide_viewport = hidden
        oo.keyframe_insert("hide_render", frame=f)
        oo.keyframe_insert("hide_viewport", frame=f)


def visible_between(o, f0, f1):
    hide_key(o, 1, f0 > 1)
    if f0 > 1:
        hide_key(o, f0, False)
    if f1 < F_END:
        hide_key(o, f1 + 1, True)


def key_val(owner, path, pairs, interp='BEZIER', index=-1):
    for f, v in pairs:
        if index >= 0:
            getattr(owner, path)[index] = v
            owner.keyframe_insert(path, index=index, frame=f)
        else:
            setattr(owner, path, v) if not hasattr(getattr(owner, path), "__len__") else setattr(owner, path, v)
            owner.keyframe_insert(path, frame=f)


def node_key(node_input, pairs):
    for f, v in pairs:
        node_input.default_value = v
        node_input.keyframe_insert("default_value", frame=f)


# ---------------------------------------------------------------- ground, curb, lawn (the back part y >= YC is static)
X0, X1 = -26.0, 30.0
SLAB = []                         # objects that ride on the front slab
slab_root = link(bpy.data.objects.new("FRONT_SLAB", None))

# street back strip (gutter) y YC..6.6, asphalt in front (slab) -6..YC
box("street_back", X0, X1, YC, 6.6, -0.05, 0.0, M_ASPH)
s_front = box("street_front", X0, X1, -8.0, YC, -0.05, 0.0, M_ASPH)
SLAB.append(s_front)
box("curb", X0, X1, 6.6, 6.78, -0.05, 0.15, M_CONC)
box("sidewalk", X0, X1, 6.78, 8.3, -0.05, 0.15, M_CONC)
# far side of the street (opposite curb + verge) lives on the slab
SLAB.append(box("curb_far", X0, X1, -8.18, -8.0, -0.05, 0.15, M_CONC))
SLAB.append(box("verge_far", X0, X1, -14.0, -8.18, -0.05, 0.15, M_LAWN))

# lawn with the small "sinkhole" dip near her drain
lawn = bpy.data.meshes.new("lawn")
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=180, y_segments=70, size=1.0)
for v in bm.verts:
    x = X0 + (v.co.x + 1) / 2 * (POND_X[0] - 0.4 - X0)
    y = 8.3 + (v.co.y + 1) / 2 * (30 - 8.3)
    z = 0.15
    d = math.hypot(x - (-1.6), y - 9.1)
    if d < 0.55:
        z -= 0.24 * (0.5 + 0.5 * math.cos(math.pi * d / 0.55))
    v.co = (x, y, z)
bm.to_mesh(lawn)
bm.free()
lo = link(bpy.data.objects.new("lawn", lawn))
lo.data.materials.append(M_LAWN)
M_DIPDIRT = pbr('dip_dirt', 'brown_mud_02', scale=1.0, sat=1.2, val=0.9, proj_box=True)
_dd = bpy.data.meshes.new("dip_dirt")
_bm = bmesh.new()
_c = _bm.verts.new((-1.6, 9.1, 0.15 - 0.24 + 0.03))
_ring = []
for k in range(8):
    _ring.append([])
    for j in range(40):
        ang = 2 * math.pi * j / 40
        rr = (k + 1) / 8 * (0.40 + 0.06 * math.sin(5 * ang) + 0.03 * math.sin(11 * ang))
        x, y = -1.6 + rr * math.cos(ang), 9.1 + rr * math.sin(ang)
        d = math.hypot(x + 1.6, y - 9.1)
        z = 0.15 - (0.24 * (0.5 + 0.5 * math.cos(math.pi * d / 0.55)) if d < 0.55 else 0.0) + 0.03
        _ring[k].append(_bm.verts.new((x, y, z)))
for j in range(40):
    _bm.faces.new((_c, _ring[0][j], _ring[0][(j + 1) % 40]))
for k in range(7):
    for j in range(40):
        _bm.faces.new((_ring[k][j], _ring[k + 1][j], _ring[k + 1][(j + 1) % 40], _ring[k][(j + 1) % 40]))
_bm.to_mesh(_dd); _bm.free()
# the dirt is painted into the lawn shader (radial noisy mask), no decal geometry
M_LAWN_DIP = M_LAWN.copy()
M_LAWN_DIP.name = "lawn_with_dip"
_nt = M_LAWN_DIP.node_tree
_bsd = _nt.nodes["Principled BSDF"]
_lawn_col = _bsd.inputs["Base Color"].links[0].from_socket
_mud = _nt.nodes.new("ShaderNodeTexImage")
_mud.image = img(f"{AS}/ph/brown_mud_02/textures/brown_mud_02_diff_2k.jpg")
_tcd = _nt.nodes.new("ShaderNodeTexCoord")
_mpd = _nt.nodes.new("ShaderNodeMapping"); _mpd.inputs["Scale"].default_value = (1.2, 1.2, 1.2)
_nt.links.new(_tcd.outputs["Object"], _mpd.inputs[0]); _nt.links.new(_mpd.outputs[0], _mud.inputs[0])
_mud.projection = 'BOX'
_sep = _nt.nodes.new("ShaderNodeSeparateXYZ"); _nt.links.new(_tcd.outputs["Object"], _sep.inputs[0])
_cmb = _nt.nodes.new("ShaderNodeCombineXYZ")
_nt.links.new(_sep.outputs[0], _cmb.inputs[0]); _nt.links.new(_sep.outputs[1], _cmb.inputs[1])
_dist = _nt.nodes.new("ShaderNodeVectorMath"); _dist.operation = 'DISTANCE'
_dist.inputs[1].default_value = (-1.6, 9.1, 0.0)
_nt.links.new(_cmb.outputs[0], _dist.inputs[0])
_nz2 = _nt.nodes.new("ShaderNodeTexNoise"); _nz2.inputs["Scale"].default_value = 6.0
_nt.links.new(_tcd.outputs["Object"], _nz2.inputs["Vector"])
_add = _nt.nodes.new("ShaderNodeMath"); _add.operation = 'MULTIPLY_ADD'
_add.inputs[1].default_value = 0.18; _add.inputs[2].default_value = -0.09
_nt.links.new(_nz2.outputs[0], _add.inputs[0])
_dd2 = _nt.nodes.new("ShaderNodeMath"); _dd2.operation = 'ADD'
_nt.links.new(_dist.outputs["Value"], _dd2.inputs[0]); _nt.links.new(_add.outputs[0], _dd2.inputs[1])
_msk = _nt.nodes.new("ShaderNodeMapRange")
_msk.inputs["From Min"].default_value = 0.46; _msk.inputs["From Max"].default_value = 0.36
_nt.links.new(_dd2.outputs[0], _msk.inputs["Value"])
_mx = _nt.nodes.new("ShaderNodeMix"); _mx.data_type = 'RGBA'
_nt.links.new(_msk.outputs[0], _mx.inputs[0]); _nt.links.new(_lawn_col, _mx.inputs[6]); _nt.links.new(_mud.outputs[0], _mx.inputs[7])
_nt.links.new(_mx.outputs[2], _bsd.inputs["Base Color"])
lo.data.materials[0] = M_LAWN_DIP
for p in lo.data.polygons:
    p.use_smooth = True
# rivulet track from the dip toward the drain (a darker damp streak)
M_PEBBLE = pbr("pebble", "brown_mud_02", scale=2.0, sat=1.2, proj_box=True)
M_DAMP = pbr("damp_soil", "brown_mud_02", scale=1.0, sat=1.1, val=0.8, proj_box=True)
dip_soil = cyl("dip_soil", 0.36, 0.01, (-1.6, 9.1, -0.07), mat=M_DAMP)
for i in range(14):
    a_ = random.uniform(0, 6.28); r_ = random.uniform(0.25, 0.6)
    pb_ = bpy.data.objects.new(f"crumb_{i}", bpy.data.meshes.new(f"crumb_{i}"))
    bm_ = bmesh.new(); bmesh.ops.create_icosphere(bm_, subdivisions=1, radius=random.uniform(0.02, 0.045)); bm_.to_mesh(pb_.data); bm_.free()
    link(pb_); pb_.data.materials.append(M_PEBBLE); pb_.location = (-1.6 + r_ * math.cos(a_), 9.1 + r_ * math.sin(a_), 0.15 - max(0, 0.6 - r_) * 0.25)

# soil block (static, y >= YC) with pipe holes and the pond basin
soil = box("soil_static", X0, X1 + 8, YC, 30.0, -40.0, -0.05, M_SOIL)
slab_soil = box("soil_slab", X0, X1 + 8, -14.0, YC, -40.0, -0.05, M_SOIL)
SLAB.append(slab_soil)

# pipes ----------------------------------------------------------------
pipe_len = POND_X[0] + 0.4 - (INLETS[0] - 0.8)
pipe_cx = (POND_X[0] + 0.4 + INLETS[0] - 0.8) / 2
slope = math.atan2(0.25, pipe_len)
cut_main = cyl("cut_main", 0.42, pipe_len, (pipe_cx, YC, ZP), (0, math.pi / 2 + slope, 0), verts=48)
cuts = [cut_main]
for x in INLETS:
    cuts.append(cyl(f"cut_shaft_{x:+.0f}", 0.36, abs(ZP) + 0.3, (x, YC, ZP / 2), verts=40))
pond_cut = box("pond_cut", POND_X[0], POND_X[1], YC - 0.01, 16.0, -2.4, 0.5, M_MUD)
pond_cut.data.transform(Matrix.Identity(4))
for o in (soil, slab_soil):
    boolean_diff(o, cuts + [pond_cut])
for c in cuts + [pond_cut]:
    bpy.data.objects.remove(c)

PIPE_PARTS_BACK, PIPE_PARTS_FRONT = [], []


def pipe_pair(name, r, inner, depth, loc, rot):
    b = cyl(name + "_back", r, depth, loc, rot, M_PIPE, inner=inner)
    f = cyl(name + "_front", r, depth, loc, rot, M_PIPE, inner=inner)
    bisect(b, True)
    bisect(f, False)
    SLAB.append(f)
    return b, f


main_b, main_f = pipe_pair("main_pipe", 0.4, 0.34, pipe_len, (pipe_cx, YC, ZP), (0, math.pi / 2 + slope, 0))
for x in INLETS:
    zt = -0.17
    depth = zt - (ZP + 0.2)
    pipe_pair(f"shaft_{x:+.0f}", 0.34, 0.28, abs(depth), (x, YC, (zt + ZP + 0.2) / 2), (0, 0, 0))

# grates (Sketchfab "Storm Drain" by f0li0, CC-BY), one per inlet, sitting in the gutter
GR = {}
_gsrc = None
for x in INLETS:
    if _gsrc is None:
        r, objs = import_glb(f"{AS}/assets/grate.glb", f"grate_{x:+.0f}")
        _gsrc = [o for o in objs if o.type == 'MESH']
    else:
        r = link(bpy.data.objects.new(f"grate_{x:+.0f}", None))
        for o in _gsrc:
            c = o.copy(); link(c); c.parent = r; c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
    r.location = (x, YC, 0.0)
    r.scale = (0.8, 0.8, 0.8)
    GR[x] = r

# her plug: hardened concrete inside her shaft, z -1.3 .. -0.45 (rain water can stand above it later)
plug_b = cyl("plug_back", 0.28, 0.85, (0, YC, -0.875), mat=M_WET)
plug_f = cyl("plug_front", 0.28, 0.85, (0, YC, -0.875), mat=M_WET)
bisect(plug_b, True)
bisect(plug_f, False)
SLAB.append(plug_f)
ring = bpy.data.meshes.new("plug_ring")
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=0.345, radius2=0.345, depth=0.9)
bm.to_mesh(ring)
bm.free()
ring_o = link(bpy.data.objects.new("plug_glow_ring", ring), C_FX)
ring_o.location = (0, YC + 0.002, -0.875)
ring_o.data.materials.append(M_RED)
bisect(ring_o, True, YC + 0.001)
# the ring is a thin emissive band on the inner pipe wall around the plug (seen in the section)
ring_o.scale = (1, 1, 1)

# flow ribbons: emissive cyan strips in the open pipes (back halves only)
M_FLOWS = M_FLOW
nt = M_FLOW.node_tree
wave = nt.nodes.new("ShaderNodeTexWave")
wave.inputs["Scale"].default_value = 1.5
wave.inputs["Distortion"].default_value = 3
tcm = nt.nodes.new("ShaderNodeTexCoord")
mpm = nt.nodes.new("ShaderNodeMapping")
nt.links.new(tcm.outputs["Object"], mpm.inputs[0])
nt.links.new(mpm.outputs[0], wave.inputs[0])
cr2 = nt.nodes.new("ShaderNodeValToRGB")
cr2.color_ramp.elements[0].color = (*hexc("#0B8FD0"), 1)
cr2.color_ramp.elements[1].color = (*hexc("#46DDFF"), 1)
nt.links.new(wave.outputs[0], cr2.inputs[0])
bsf = nt.nodes["Principled BSDF"]
nt.links.new(cr2.outputs[0], bsf.inputs["Emission Color"])
nt.links.new(cr2.outputs[0], bsf.inputs["Base Color"])
FLOW_MAP = mpm
FLOW_STR = bsf.inputs["Emission Strength"]

flows = []
fm = box("flow_main", -pipe_len / 2, pipe_len / 2, -0.14, 0.14, -0.03, 0.03, M_FLOW, C_FX)
fm.location = (pipe_cx, YC + 0.05, ZP - 0.27)
fm.rotation_euler = (0, slope, 0)
flows.append(fm)
for x in INLETS:
    if x == 0.0:
        continue
    fs = box(f"flow_shaft_{x:+.0f}", -0.08, 0.08, -0.02, 0.02, ZP + 0.2, -0.2, M_FLOW, C_FX)
    fs.location = (x, YC + 0.2, 0)
    flows.append(fs)

# pond: basin water (cut through by the section), banks, reeds substitute = shrubs
pond = box("pond_water", POND_X[0], POND_X[1], YC, 16.0, -2.4, -0.3, M_WATER)
pond_top = box("pond_bank_rim", POND_X[0] - 0.4, POND_X[1] + 0.4, 16.0, 16.6, -0.6, 0.15, M_MUD)

# water column that rises in her shaft above the plug during the rain (back half, seen in section)
wcol = cyl("shaft_rain_water", 0.279, 1.0, (0, YC + 0.003, -0.45), mat=M_FLOOD, col=C_FX)
bisect(wcol, True, YC + 0.002)
wcol.data.transform(Matrix.Translation((0, 0, 0.5)))   # origin at the bottom
wcol.location = (0, 0, -0.45)

# flood water: rises over the street/gutter/lawns (S6 overflow -> S7 lake)
fl = bpy.data.meshes.new("flood")
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=120, y_segments=60, size=1.0)
for v in bm.verts:
    v.co = (-60 + (v.co.x + 1) / 2 * (POND_X[0] + 60), -40.0 + (v.co.y + 1) / 2 * (30 + 40.0), 0)
bm.to_mesh(fl)
bm.free()
flood = link(bpy.data.objects.new("flood_water", fl), C_FX)
flood.data.materials.append(M_FLOOD)
tx = bpy.data.textures.new("ripple", 'CLOUDS')
tx.noise_scale = 0.6
dm = flood.modifiers.new("ripple", 'DISPLACE')
dm.texture = tx
dm.strength = 0.025
dm.texture_coords = 'GLOBAL'
rip = bpy.data.objects.new("ripple_ctl", None)
link(rip, C_FX)
dm.texture_coords = 'OBJECT'
dm.texture_coords_object = rip
for p in flood.data.polygons:
    p.use_smooth = True

# ---------------------------------------------------------------- dressing
house, hobjs = import_glb(f"{AS}/assets/house.glb", "house_mia")
house_n = link(bpy.data.objects.new("house_neighbour", None))
hobjs2 = []
for o in hobjs:
    c = o.copy(); link(c); hobjs2.append(c)
    if o.parent == house:
        c.parent = house_n
for o, c in zip(hobjs, hobjs2):
    if o.parent and o.parent != house and o.parent in hobjs:
        c.parent = hobjs2[hobjs.index(o.parent)]
for h in (house, house_n):
    h.scale = (0.75, 0.75, 0.75)
# repaint: walls teal (cool backdrop), keep white trim
M_SIDING = flat("siding_teal", hexc("#3FB8C4"), rough=0.45)
M_SIDING2 = flat("siding_mint", hexc("#7FD6B8"), rough=0.45)
for objs, ms in ((hobjs, M_SIDING), (hobjs2, M_SIDING2)):
    for o in objs:
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith("siding"):
            o.material_slots[0].link = 'OBJECT'
            o.material_slots[0].material = ms
house.location = (-5.6, 26.5, 0.15)
house_n.location = (-21.0, 26.5, 0.15)

tree_objs = []


def ph_instance(blend, lod, name):
    """append one LOD of a Poly Haven model into its own collection (excluded from the scene) and return it for instancing."""
    c = bpy.data.collections.get("SRC_" + name)
    if c:
        return c
    c = bpy.data.collections.new("SRC_" + name)
    objs = append_ph(blend)
    keep = [o for o in objs if o.name.endswith(lod)] or [o for o in objs if "LOD" not in o.name]
    for o in objs:
        if o not in keep:
            bpy.data.objects.remove(o)
            continue
        for uc in list(o.users_collection):
            uc.objects.unlink(o)
        c.objects.link(o)
        if o.type == 'MESH' and len(o.data.vertices) > 100000:
            sc.collection.objects.link(o)
            bpy.context.view_layer.objects.active = o
            dd = o.modifiers.new("dec", 'DECIMATE'); dd.ratio = 60000 / len(o.data.vertices)
            bpy.ops.object.modifier_apply(modifier="dec")
            sc.collection.objects.unlink(o)
    return c


def place_inst(c, name, loc, s=1.0, rz=0.0):
    e = link(bpy.data.objects.new(name, None))
    e.instance_type = 'COLLECTION'
    e.instance_collection = c
    e.location = loc
    e.scale = (s, s, s)
    e.rotation_euler = (0, 0, rz)
    return e


TREE = ph_instance(f"{AS}/ph/island_tree_01/island_tree_01_1k.blend", "LOD1", "tree")
SHR1 = ph_instance(f"{AS}/ph/shrub_01/shrub_01_1k.blend", "LOD1", "shrub1")
SHR2 = ph_instance(f"{AS}/ph/shrub_02/shrub_02_1k.blend", "LOD1", "shrub2")
for i, (x, y, s_, rz) in enumerate([(-9.0, 12.5, 0.55, 0.3), (8.2, 11.5, 0.5, 2.0), (-16.5, 12.0, 0.5, 4.1), (20.5, 18.0, 0.6, 1.2)]):
    tree_objs.append(place_inst(TREE, f"tree_{i}", (x, y, 0.15), s_, rz))
for i, (x, y, which) in enumerate([(-4.2, 13.4, SHR1), (2.5, 13.6, SHR2), (-7.0, 13.2, SHR2), (5.8, 13.0, SHR1),
                                   (-12.0, 13.5, SHR1), (9.2, 15.5, SHR2)]):
    place_inst(which, f"shrub_{i}", (x, y, 0.15), 1.3)
hyd = append_ph(f"{AS}/ph/fire_hydrant/fire_hydrant_1k.blend")
hroot = link(bpy.data.objects.new("hydrant", None))
for o in hyd:
    if "aged" in o.name:
        bpy.data.objects.remove(o)
for o in [o for o in bpy.data.objects if o.name.startswith("fire_hydrant") and o.parent is None]:
    o.parent = hroot
hroot.location = (3.4, 7.3, 0.15)

# reeds round the pond: dense shrubs on the rim
for i, x in enumerate([10.6, 12.4, 14.6, 16.8]):
    place_inst(SHR2, f"pond_shrub_{i}", (x, 16.4, 0.15), 1.0)

GZ = 0.13
for nm_, xa, xb, ya, yb in [("ground_far", -80, 80, 16.6, 150), ("ground_w", -80, X0, YC, 16.6), ("ground_e", X1 + 8, 80, YC, 16.6),
                            ("ground_mid_e", POND_X[1] + 0.4, X1 + 8, YC, 16.6)]:
    box(nm_, xa, xb, ya, yb, -0.05, GZ, M_LAWN)
for nm_, xa, xb, ya, yb in [("ground_front", -80, 80, -120, -14), ("ground_front_w", -80, X0, -14, YC), ("ground_front_e", X1, 80, -14, YC)]:
    SLAB.append(box(nm_, xa, xb, ya, yb, -0.05, GZ, M_LAWN))

# ---------------------------------------------------------------- slab parenting + S4 slide
for o in SLAB:
    o.parent = slab_root
key_val(slab_root, "location", [(1, (0, 0, 0)), (965, (0, 0, 0))])
slab_root.location = (0, -1.5, -40.0)
slab_root.keyframe_insert("location", frame=1040)
# back in place for the street-level S7/S8 (hard cut at 1891)
slab_root.keyframe_insert("location", frame=1890)
slab_root.location = (0, 0, 0)
slab_root.keyframe_insert("location", frame=1891)
for fc in slab_root.animation_data.action.fcurves if hasattr(slab_root.animation_data.action, "fcurves") else []:
    for k in fc.keyframe_points:
        if k.co[0] in (1890,):
            k.interpolation = 'CONSTANT'
SLAB_ROOT = slab_root

# ---------------------------------------------------------------- wheelbarrow (Sketchfab CC-BY, Gerhald) + logo decal
wb_root, wbo = import_glb(f"{AS}/assets/wheelbarrow.glb", "wheelbarrow")
wb_pivot = link(bpy.data.objects.new("wheelbarrow_pivot", None))     # wheel contact = tipping pivot
wb_pivot.location = (0.0, 6.95, 0.15)
wb_root.parent = wb_pivot
import numpy as _np
_wm = [o for o in wbo if o.type == 'MESH'][0]
bpy.context.view_layer.update()
_V = _np.array([(_wm.matrix_world @ v.co)[:] for v in _wm.data.vertices])
_low = _V[(_V[:, 1] < -0.2) & (_V[:, 2] < 0.03)]
WB_CONTACT_Y = float(_low[:, 1].mean()) if len(_low) else -0.6
print("WB_CONTACT_Y", WB_CONTACT_Y)
wb_root.location = (0, -WB_CONTACT_Y, 0.0)
# tray: orange paint (warm hero prop)
for o in wbo:
    if o.type == 'MESH':
        for i, m in enumerate(o.data.materials):
            mm = m.copy()
            b = mm.node_tree.nodes.get("Principled BSDF")
            hs = mm.node_tree.nodes.new("ShaderNodeHueSaturation")
            src = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].links else None
            if src:
                mm.node_tree.links.new(src, hs.inputs["Color"])
                mm.node_tree.links.new(hs.outputs[0], b.inputs["Base Color"])
                hs.inputs["Saturation"].default_value = 1.4
            o.data.materials[i] = mm
logo = bpy.data.meshes.new("logo_decal")
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
bm.to_mesh(logo)
bm.free()
logo.uv_layers.new()
for i, l in enumerate(logo.loops):
    v = logo.vertices[l.vertex_index].co
    logo.uv_layers[0].data[i].uv = ((v.x / 1.0) + 0.5, (v.y / 1.0) + 0.5)
lg = link(bpy.data.objects.new("logo_wheelbarrow", logo))
ml = bpy.data.materials.new("logo_dark")
ml.use_nodes = True
lt = ml.node_tree
ti = lt.nodes.new("ShaderNodeTexImage")
ti.image = img(os.path.join(FILM, "..", "assets", "brand", "DaKrasFilms_logo_dark.png"))
pb = lt.nodes["Principled BSDF"]
lt.links.new(ti.outputs["Color"], pb.inputs["Base Color"])
lt.links.new(ti.outputs["Alpha"], pb.inputs["Alpha"])
pb.inputs["Roughness"].default_value = 0.35
ml.blend_method = 'HASHED' if hasattr(ml, "blend_method") else None
lg.data.materials.append(ml)
LOGO_MAT = ml

# concrete surface inside the tray (lowers as it pours)
tray_fill = cyl("tray_concrete", 0.3, 0.02, (0, -0.15, 0.45), mat=M_WET)
tray_fill.scale = (1.0, 1.5, 1.0)
tray_fill.parent = wb_root

# ---------------------------------------------------------------- concrete pour "rope" (curve with bevel, keyed growth)
cu = bpy.data.curves.new("pour", 'CURVE')
cu.dimensions = '3D'
cu.bevel_depth = 0.085
cu.bevel_resolution = 6
cu.resolution_u = 24
cu.use_fill_caps = True
sp = cu.splines.new('BEZIER')
sp.bezier_points.add(2)
P = [Vector((0, 6.70, 0.62)), Vector((0, 6.38, 0.42)), Vector((0, YC, -0.35))]
for bp, p in zip(sp.bezier_points, P):
    bp.co = p
    bp.handle_left_type = bp.handle_right_type = 'AUTO'
pour = link(bpy.data.objects.new("concrete_pour", cu), C_FX)
# flowing wet concrete: dark glossy grey with lumpy streaks that scroll DOWN the rope (keyed, retime-safe)
M_POUR = bpy.data.materials.new("concrete_pour_flow")
M_POUR.use_nodes = True
_n = M_POUR.node_tree
_b = _n.nodes["Principled BSDF"]
_tc = _n.nodes.new("ShaderNodeTexCoord")
_mp = _n.nodes.new("ShaderNodeMapping")
_mp.inputs["Scale"].default_value = (5.0, 5.0, 1.2)
_n.links.new(_tc.outputs["Object"], _mp.inputs[0])
_nz = _n.nodes.new("ShaderNodeTexNoise")
_nz.inputs["Scale"].default_value = 3.0
_nz.inputs["Detail"].default_value = 6.0
_n.links.new(_mp.outputs[0], _nz.inputs[0])
_cr = _n.nodes.new("ShaderNodeValToRGB")
_cr.color_ramp.elements[0].color = (0.04, 0.042, 0.045, 1)
_cr.color_ramp.elements[1].color = (0.17, 0.175, 0.18, 1)
_n.links.new(_nz.outputs[0], _cr.inputs[0])
_n.links.new(_cr.outputs[0], _b.inputs["Base Color"])
_b.inputs["Roughness"].default_value = 0.38
_b.inputs["Specular IOR Level"].default_value = 0.5
_bp = _n.nodes.new("ShaderNodeBump")
_bp.inputs["Strength"].default_value = 0.6
_n.links.new(_nz.outputs[0], _bp.inputs["Height"])
_n.links.new(_bp.outputs[0], _b.inputs["Normal"])
for _f, _z in [(40, 0.0), (400, 16.0)]:
    _mp.inputs["Location"].default_value = (0, 0, _z)
    _mp.inputs["Location"].keyframe_insert("default_value", frame=_f)
pour.data.materials.append(M_POUR)
tpr = bpy.data.curves.new("pour_taper", 'CURVE')
tpr.dimensions = '2D'
s2 = tpr.splines.new('POLY')
NT = 13
s2.points.add(NT - 1)
# travelling glug bulges: keyed taper radii, a wave running from the tray lip (x=0) down to the drain (x=1)
for f in range(40, 404, 4):
    t = (f - 40) / 60.0
    for i, p in enumerate(s2.points):
        x = i / (NT - 1)
        y = 1.0 + 0.32 * math.sin(2 * math.pi * (1.6 * x - 1.3 * t)) + 0.12 * math.sin(2 * math.pi * (3.7 * x - 2.1 * t))
        p.co = (x, y, 0, 1)
        p.keyframe_insert("co", frame=f)
tpo = link(bpy.data.objects.new("pour_taper", tpr), C_FX)
cu.taper_object = tpo
dtx = bpy.data.textures.new("glug_noise", 'CLOUDS')
dtx.noise_scale = 0.12
glug_ctl = link(bpy.data.objects.new("glug_ctl", None), C_FX)
# pulses: three glugs, the rope grows from the lip down, then retracts from the top after each pulse
gl = [(60, 0.0, 0.0), (75, 0.0, 1.0), (100, 0.25, 1.0), (110, 0.05, 1.0), (125, 0.0, 1.0), (160, 0.1, 1.0), (175, 0.0, 1.0),
      (220, 0.1, 1.0), (235, 0.0, 1.0), (290, 0.12, 1.0), (305, 0.0, 1.0), (380, 0.15, 1.0), (392, 0.6, 1.0), (400, 1.0, 1.0)]
for f, s, e in gl:
    cu.bevel_factor_start = s
    cu.bevel_factor_end = e
    cu.keyframe_insert("bevel_factor_start", frame=f)
    cu.keyframe_insert("bevel_factor_end", frame=f)
for f, z in [(1, 0), (240, 2.0)]:
    glug_ctl.location = (0, 0, z)
    glug_ctl.keyframe_insert("location", frame=f)
visible_between(pour, 58, 400)
# concrete pooling inside the grate mouth (fills during the pour; seen sealed from above in S3)
mouth = cyl("mouth_concrete", 0.27, 0.06, (0, YC, -0.06), mat=M_WET)
mouth.scale = (1, 1, 0.2)
key_val(mouth, "scale", [(60, (1, 1, 0.2)), (230, (1, 1, 1.0))])
key_val(mouth, "location", [(230, (0, YC, -0.30)), (245, (0, YC, -0.30)), (420, (0, YC, -0.03))])
mouth_f = None

# set / harden: one keyed value for all wet concrete
node_key(SETV.outputs[0], [(1, 0.0), (380, 0.0), (440, 1.0)])

# ---------------------------------------------------------------- S2 interior set (separate, away from the street)
S2X = 200.0
tube = cyl("s2_shaft_tube", 0.42, 6.0, (S2X, 0, -3.0), mat=M_PIPE, col=C_S2, inner=0.30, verts=64)
for p in tube.data.polygons:
    p.use_smooth = True
gr2, _ = import_glb(f"{AS}/assets/grate.glb", "s2_grate", C_S2)
gr2.location = (S2X, 0, 0.0)
gr2.scale = (0.8, 0.8, 0.8)
ground2 = box("s2_gutter", S2X - 3, S2X + 3, -3, 3, -0.05, 0.0, M_ASPH, C_S2)
boolean_diff(ground2, [cyl("s2cut", 0.3, 1.0, (S2X, 0, 0), verts=48)])
bpy.data.objects.remove(bpy.data.objects["s2cut"])
fill_l = bpy.data.lights.new("s2_fill", 'POINT')
fill_l.energy = 60
fill_l.shadow_soft_size = 0.15
fill_o = link(bpy.data.objects.new("s2_fill", fill_l), C_S2)
front = bpy.data.meshes.new("s2_front")
bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=0.3)
for v in bm.verts:
    if v.co.z > 0:
        v.co.z *= 0.35
bm.to_mesh(front)
bm.free()
fr_o = link(bpy.data.objects.new("s2_concrete_front", front), C_S2)
M_FRONT = flat("s2_front_concrete", (0.46, 0.47, 0.48), rough=0.32, spec=0.5)
fr_o.data.materials.append(M_FRONT)
for p in fr_o.data.polygons:
    p.use_smooth = True
fr_o.scale = (0.99, 0.99, 1.5)
dfr = fr_o.modifiers.new("lumps", 'DISPLACE')
dfr.texture = dtx
dfr.strength = 0.04
dfr.texture_coords = 'OBJECT'
dfr.texture_coords_object = glug_ctl

# ---------------------------------------------------------------- rain: scrolling streak cards in front of the camera (keyed, no sim)
M_RAIN = bpy.data.materials.new("rain_streaks")
M_RAIN.use_nodes = True
nt = M_RAIN.node_tree
N = nt.nodes
out = N["Material Output"]
N.remove(N["Principled BSDF"])
tcr = N.new("ShaderNodeTexCoord")
mpr = N.new("ShaderNodeMapping")
mpr.inputs["Scale"].default_value = (90, 2.0, 1)
nt.links.new(tcr.outputs["UV"], mpr.inputs[0])
nz = N.new("ShaderNodeTexNoise")
nz.inputs["Scale"].default_value = 3.0
nz.inputs["Detail"].default_value = 0
nt.links.new(mpr.outputs[0], nz.inputs[0])
crr = N.new("ShaderNodeValToRGB")
crr.color_ramp.elements[0].position = 0.80
crr.color_ramp.elements[1].position = 0.83
nt.links.new(nz.outputs[0], crr.inputs[0])
tr = N.new("ShaderNodeBsdfTransparent")
gls = N.new("ShaderNodeEmission")
gls.inputs["Color"].default_value = (0.92, 0.98, 1.0, 1)
gls.inputs["Strength"].default_value = 3.0
ms = N.new("ShaderNodeMixShader")
rainfac = N.new("ShaderNodeMath")
rainfac.operation = 'MULTIPLY'
rainfac.inputs[1].default_value = 0.0
nt.links.new(crr.outputs[0], rainfac.inputs[0])
nt.links.new(rainfac.outputs[0], ms.inputs[0])
nt.links.new(tr.outputs[0], ms.inputs[1])
nt.links.new(gls.outputs[0], ms.inputs[2])
nt.links.new(ms.outputs[0], out.inputs[0])
RAIN_ON = rainfac.inputs[1]
RAIN_MAP = mpr
if hasattr(M_RAIN, "blend_method"):
    M_RAIN.blend_method = 'HASHED'

# ---------------------------------------------------------------- mosquito swarm: dupliverts on a jittering point cloud
mq_root, mqo = import_glb(f"{AS}/assets/mosquito.glb", "mosquito_src", C_FX)
mq_root.scale = (0.9, 0.9, 0.9)
for o in mqo:
    if o.type == 'MESH' and len(o.data.polygons) > 3000:
        bpy.context.view_layer.objects.active = o
        dmq = o.modifiers.new("dec", 'DECIMATE'); dmq.ratio = 0.15
        bpy.ops.object.modifier_apply(modifier="dec")
NPT = 450
sw = bpy.data.meshes.new("swarm_pts")
pts = []
for i in range(NPT):
    while True:
        p = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1)))
        if p.length <= 1:
            break
    pts.append(p * Vector((1.4, 1.0, 1.0)))
sw.from_pydata([tuple(p) for p in pts], [], [])
swarm = link(bpy.data.objects.new("mosquito_swarm", sw), C_FX)
swarm.shape_key_add(name="Basis")
for k in range(4):
    sk = swarm.shape_key_add(name=f"jit{k}")
    for i, v in enumerate(sk.data):
        v.co = Vector(pts[i]) + Vector((random.gauss(0, 0.12), random.gauss(0, 0.12), random.gauss(0, 0.12)))
kb = swarm.data.shape_keys.key_blocks
for f in range(2100, 2460, 6):
    ph = (f // 6) % 4
    for k in range(4):
        kb[f"jit{k}"].value = 1.0 if k == ph else 0.0
        kb[f"jit{k}"].keyframe_insert("value", frame=f)
swarm.instance_type = 'VERTS'
swarm.show_instancer_for_render = False
mq_root.parent = swarm
mq_root.location = (0, 0, 0)
# keep the source mosquito at the swarm centre but invisible itself is not possible with VERTS (children are instanced);
# instance the children only: they are rendered per vertex.
for o in mqo:
    if o.type == 'MESH':
        o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.35

# ---------------------------------------------------------------- $ counter (S8) + end logo plate
counter_root = link(bpy.data.objects.new("counter", None), C_FX)
counter_root.location = (-1.5, 16.0, 2.3)
counter_root.rotation_euler = (math.radians(90), 0, math.radians(8))
VALUES = ["$300", "$600", "$900", "$1,200", "$1,500", "$1,800", "$2,100"]
CNT = []
for i, t in enumerate(VALUES):
    td = bpy.data.curves.new(f"cnt_{i}", 'FONT')
    td.body = t
    td.align_x = 'CENTER'
    td.size = 0.85
    td.extrude = 0.08
    td.bevel_depth = 0.015
    to = link(bpy.data.objects.new(f"counter_{t}", td), C_FX)
    to.parent = counter_root
    to.data.materials.append(M_ORANGE)
    CNT.append(to)
pd = bpy.data.curves.new("perday", 'FONT')
pd.body = "PER DAY"
pd.align_x = 'CENTER'
pd.size = 0.38
pd.extrude = 0.04
pdo = link(bpy.data.objects.new("counter_perday", pd), C_FX)
pdo.parent = counter_root
pdo.location = (0, -0.55, 0)
pdo.data.materials.append(M_WHITE)
lgo = link(bpy.data.objects.new("logo_end", logo.copy()), C_FX)
lgo.data.materials.clear()
ml2 = ml.copy()
ml2.node_tree.nodes['Image Texture'].image = img(os.path.join(FILM, '..', 'assets', 'brand', 'DaKrasFilms_logo_white.png'))
lgo.data.materials.append(ml2)
lgo.parent = counter_root
lgo.location = (0, 1.75, 0)
lgo.scale = (1.9, 1.9 / 2.34, 1)
for _o in CNT + [pdo, lgo]:
    _o.visible_glossy = False
    _o.visible_transmission = False
    _o.visible_shadow = False
lgo.rotation_euler = (math.radians(0), 0, 0)
lgo.rotation_euler = (0, 0, 0)

# notice on the clipboard (Poly Haven clipboard, CC0)
cb = append_ph(f"{AS}/ph/clipboard/clipboard_1k.blend")
clip = cb[0]
clip.name = "clipboard"
NOTE = []
for t, z, s, m in [("$300 / DAY", 0.0, 0.042, M_INKRED)]:
    td = bpy.data.curves.new("note_" + t, 'FONT')
    td.body = t
    td.align_x = 'CENTER'
    td.size = s
    to = link(bpy.data.objects.new("note_" + t, td), C_FX)
    to.data.materials.append(m)
    to.location = (0, 0, z)
    to.visible_shadow = False
    NOTE.append(to)

bpy.context.view_layer.update()
print("SET_BUILT")
sys.path.insert(0, HERE)
import build_anim  # noqa: E402  (characters, camera, all story keys)
build_anim.run(globals())
for _ in range(3):
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.ops.file.pack_all()
import tempfile
TMP = tempfile.mkdtemp()
for im in list(bpy.data.images):
    if not im.packed_file or im.users == 0:
        continue
    big = im.packed_file.size > 600_000 or im.file_format == 'OPEN_EXR'
    if not big or im.name.startswith("model_"):
        continue
    w, h = im.size
    cap = 512 if any(k in im.name for k in ("tree", "shrub", "hydrant", "clipboard")) else 1024
    if max(w, h) > cap:
        im.scale(min(w, cap), min(h, cap))
    noncolor = im.colorspace_settings.name == 'Non-Color'
    alpha = im.channels == 4 and not noncolor and any(k in im.name for k in ('leaves', 'branches', 'shrub', 'logo', 'Image_'))
    fmt = 'PNG' if alpha else 'JPEG'
    path = os.path.join(TMP, im.name.replace("/", "_") + (".png" if fmt == 'PNG' else ".jpg"))
    im.filepath_raw = path
    im.file_format = fmt
    im.save()
    new = bpy.data.images.load(path)
    new.colorspace_settings.name = 'Non-Color' if noncolor else 'sRGB'
    if alpha:
        new.alpha_mode = im.alpha_mode
    new.pack()
    nm_ = im.name
    im.user_remap(new)
    bpy.data.images.remove(im)
    new.name = nm_
print("PACKED_MB", round(sum(i.packed_file.size for i in bpy.data.images if i.packed_file) / 1e6, 1))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT)
