"""C33 LoadedGloves v101: build the static set, cast, wardrobe, props, look.
blender -b --python build_set.py -- <work_dir> <out.blend>
work_dir holds: <name>_rig.blend (rig_cast.py), glove.blend, dl/<sketchfab uid>/m.glb, ph/<polyhaven id>/
"""
import bpy, sys, os, math, bmesh, mathutils
from mathutils import Vector as V
a = sys.argv[sys.argv.index('--') + 1:]
W, OUT = a[0], a[1]
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.name = 'LoadedGloves'

# ---------------- render / look ----------------
r = sc.render
r.engine = 'CYCLES'
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60
sc.frame_start, sc.frame_end = 1, 3780
sc.cycles.samples = 96
sc.cycles.use_denoising = True
sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6
sc.cycles.glossy_bounces = 3
sc.cycles.transmission_bounces = 4
sc.cycles.caustics_reflective = False
sc.cycles.caustics_refractive = False
sc.cycles.blur_glossy = 1.0
r.use_motion_blur = True
r.motion_blur_shutter = 0.35
r.use_persistent_data = True
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Punchy'
sc.view_settings.exposure = -0.2
r.image_settings.file_format = 'PNG'

# ---------------- helpers ----------------
def mat(name, col, rough=0.4, metal=0.0, coat=0.0, emit=None, estr=0.0, spec=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Specular IOR Level'].default_value = spec
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = estr
    return m

def hexc(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

def coll(name):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); return c

def link(o, c):
    for uc in list(o.users_collection): uc.objects.unlink(o)
    c.objects.link(o)

def import_glb(path, c, keep_largest=None):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new: link(o, c)
    return new

def join_meshes(objs, name):
    ms = [o for o in objs if o.type == 'MESH']
    for o in ms:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    for o in objs:
        if o.type != 'MESH': bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.rotation_mode = 'XYZ'
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.name = name
    return o

def bbox(o):
    pts = [o.matrix_world @ V(c) for c in o.bound_box]
    return V([min(p[i] for p in pts) for i in range(3)]), V([max(p[i] for p in pts) for i in range(3)])

def fit(o, size, axis=2):
    mn, mx = bbox(o); s = size / (mx[axis] - mn[axis])
    o.scale = (s, s, s); bpy.context.view_layer.update()

def place_floor(o, x, y, z=0.0, rz=0.0):
    o.rotation_euler = (0, 0, math.radians(rz)); bpy.context.view_layer.update()
    mn, mx = bbox(o)
    o.location += V((x - (mn.x + mx.x) / 2, y - (mn.y + mx.y) / 2, z - mn.z)); bpy.context.view_layer.update()

C_SET = coll('SET_Arena'); C_CAST = coll('CAST'); C_PROP = coll('PROPS'); C_NOW = coll('SET_Nowhere'); C_LIGHT = coll('LIGHTS')
SKY_C, SKY_E = hexc('5CCFF5'), hexc('0E8FCF')

# ---------------- world: client sky-blue gradient (reflections + any open background) ----------------
w = bpy.data.worlds.new('SkyGradient'); sc.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.1; mr.inputs['From Max'].default_value = 0.7
cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*SKY_C, 1); cr.color_ramp.elements[1].color = (*SKY_E, 1)
bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = 0.5
out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
nt.links.new(mr.outputs['Result'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], bg.inputs['Color']); nt.links.new(bg.outputs[0], out.inputs[0])

# ---------------- ring (Sketchfab CC-BY "Professional Boxing Ring" by al1905) ----------------
ring_objs = import_glb(f'{W}/dl/a2b5a268fc5149e78ccf4bbe2a64b399/m.glb', C_SET)
roots = [o for o in ring_objs if o.parent is None]
RS = 0.8 / 8.67
for o in roots:
    o.scale = tuple(x * RS for x in o.scale)
bpy.context.view_layer.update()
pts = [o.matrix_world @ V(c) for o in ring_objs if o.type == 'MESH' for c in o.bound_box]
cx = (min(p.x for p in pts) + max(p.x for p in pts)) / 2; cy = (min(p.y for p in pts) + max(p.y for p in pts)) / 2
for o in roots: o.location -= V((cx, cy, 0))
bpy.context.view_layer.update()
pts = [o.matrix_world @ V(c) for o in ring_objs if o.type == 'MESH' for c in o.bound_box]
print('RING bounds', [round(min(p[i] for p in pts), 2) for i in range(3)], [round(max(p[i] for p in pts), 2) for i in range(3)])
M_CANVAS = mat('ring_canvas', hexc('1466C8'), rough=0.55)
M_SKIRT = mat('ring_skirt', hexc('0FA3B1'), rough=0.35, coat=0.3)
M_ROPE_R = mat('rope_red', hexc('E0201B'), rough=0.25, coat=0.6)
M_ROPE_W = mat('rope_white', (0.85, 0.85, 0.85), rough=0.25, coat=0.6)
M_ROPE_B = mat('rope_blue', hexc('1559D6'), rough=0.25, coat=0.6)
M_POST = mat('posts_navy', hexc('17305C'), rough=0.3, metal=0.4)
remap = {'Color_B0': M_CANVAS, 'Color_A0': M_SKIRT, 'Color_01': M_ROPE_R, 'Color_I0': M_ROPE_W, 'Color_J0': M_ROPE_B,
         'Color_02': M_ROPE_B, 'Foregrou': M_POST}
for o in ring_objs:
    if o.type != 'MESH': continue
    for i, m in enumerate(o.data.materials):
        if m and m.name in remap: o.data.materials[i] = remap[m.name]
        elif m and m.name.startswith('108_leat'):
            b = m.node_tree.nodes.get('Principled BSDF')
            if b: b.inputs['Coat Weight'].default_value = 0.4
CANVAS_Z = 0.8
ROPE = 2.24   # rope line half-width
APRON = 3.0   # apron edge half-width

# logo banners on the skirt (all four sides) - DA KRAS FILMS
logo = bpy.data.images.load(f'{REPO}/blender/assets/brand/DaKrasFilms_logo_white.png'); logo.pack()
lw, lh = logo.size
M_LOGO = bpy.data.materials.new('logo_skirt'); M_LOGO.use_nodes = True; M_LOGO.blend_method = 'BLEND'; M_LOGO.cycles.emission_sampling = 'NONE'
n = M_LOGO.node_tree.nodes; L = M_LOGO.node_tree.links
b = n['Principled BSDF']; ti = n.new('ShaderNodeTexImage'); ti.image = logo
mix = n.new('ShaderNodeMixRGB'); mix.inputs[1].default_value = (*hexc('0FA3B1'), 1)
L.new(ti.outputs['Alpha'], mix.inputs[0]); L.new(ti.outputs['Color'], mix.inputs[2]); L.new(mix.outputs[0], b.inputs['Base Color'])
b.inputs['Roughness'].default_value = 0.35; b.inputs['Coat Weight'].default_value = 0.3
L.new(ti.outputs['Alpha'], b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (1, 1, 1, 1)
for k, (px, py, rz) in enumerate([(0, -APRON - 0.004, 0), (0, APRON + 0.004, 180), (-APRON - 0.004, 0, -90), (APRON + 0.004, 0, 90)]):
    bh = 0.42; bw = bh * lw / lh
    bpy.ops.mesh.primitive_plane_add(size=1)
    p = bpy.context.object; p.name = f'logo_skirt_{k}'
    p.scale = (bw, bh, 1); p.rotation_euler = (math.radians(90), 0, math.radians(rz)); p.location = (px, py, 0.40)
    p.data.materials.append(M_LOGO); link(p, C_SET)

# ---------------- arena: floor, teal tiers, walls, light rig ----------------
M_FLOOR = mat('arena_floor', hexc('083A5C'), rough=0.25, coat=0.4)
bpy.ops.mesh.primitive_plane_add(size=40); fl = bpy.context.object; fl.name = 'arena_floor'; fl.data.materials.append(M_FLOOR); link(fl, C_SET)
M_SEAT = mat('seat_teal', hexc('0AA3B8'), rough=0.35, coat=0.3)
M_TIER = mat('tier_blue', hexc('0A4E86'), rough=0.5)
# stepped seating banks on 4 sides (architecture), seat rows as bevelled bars
for side in range(4):
    rz = side * 90
    for row in range(6):
        d = 6.5 + row * 0.9; h = 0.45 * (row + 1)
        bpy.ops.mesh.primitive_cube_add(size=1)
        t = bpy.context.object; t.name = f'tier_{side}_{row}'
        t.scale = (2 * d + 2, 0.9, h); t.location = (0, -(d + 0.45), h / 2)
        t.data.materials.append(M_TIER)
        bev = t.modifiers.new('bev', 'BEVEL'); bev.width = 0.03; bev.segments = 2
        s = t.copy(); s.data = t.data.copy(); s.name = f'seats_{side}_{row}'
        s.scale = (2 * d + 1.6, 0.45, 0.42); s.location = (0, -(d + 0.3), h + 0.21); s.data.materials.clear(); s.data.materials.append(M_SEAT)
        sb = s.modifiers['bev']; sb.width = 0.08; sb.segments = 3
        for o in (t, s):
            o.location.rotate(mathutils.Euler((0, 0, math.radians(rz)))); o.rotation_euler = (0, 0, math.radians(rz)); link(o, C_SET)
# arena walls: the client's sky-blue gradient (light #5CCFF5 low -> deep #0E8FCF high), softly self-lit so no frame opens dark
M_WALL = bpy.data.materials.new('wall_gradient'); M_WALL.use_nodes = True; M_WALL.cycles.emission_sampling = 'NONE'
_n = M_WALL.node_tree.nodes; _L = M_WALL.node_tree.links; _n.clear()
_tc = _n.new('ShaderNodeTexCoord'); _sx = _n.new('ShaderNodeSeparateXYZ'); _L.new(_tc.outputs['Object'], _sx.inputs[0])
_mr = _n.new('ShaderNodeMapRange'); _mr.inputs['From Min'].default_value = -0.5; _mr.inputs['From Max'].default_value = 0.5; _L.new(_sx.outputs['Y'], _mr.inputs['Value'])
_cr = _n.new('ShaderNodeValToRGB'); _cr.color_ramp.elements[0].color = (*SKY_C, 1); _cr.color_ramp.elements[1].color = (*SKY_E, 1); _L.new(_mr.outputs[0], _cr.inputs[0])
_em = _n.new('ShaderNodeEmission'); _em.inputs['Strength'].default_value = 0.38; _L.new(_cr.outputs[0], _em.inputs[0])
_df = _n.new('ShaderNodeBsdfDiffuse'); _L.new(_cr.outputs[0], _df.inputs[0])
_ad = _n.new('ShaderNodeAddShader'); _L.new(_df.outputs[0], _ad.inputs[0]); _L.new(_em.outputs[0], _ad.inputs[1])
_oo = _n.new('ShaderNodeOutputMaterial'); _L.new(_ad.outputs[0], _oo.inputs[0])
for side in range(4):
    bpy.ops.mesh.primitive_plane_add(size=1); wl = bpy.context.object; wl.name = f'wall_{side}'
    wl.scale = (40, 14, 1); wl.rotation_euler = (math.radians(90), 0, math.radians(side * 90))
    wl.location = mathutils.Euler((0, 0, math.radians(side * 90))).to_matrix() @ V((0, -12.2, 7)); wl.data.materials.append(M_WALL); link(wl, C_SET)
# bright sky-blue ceiling (the tilt into the light rig must never read dark)
M_CEIL = mat('ceiling_sky', SKY_C, rough=0.8, emit=SKY_C, estr=0.9); M_CEIL.cycles.emission_sampling = 'NONE'
bpy.ops.mesh.primitive_plane_add(size=1); ce = bpy.context.object; ce.name = 'ceiling'; ce.scale = (25, 25, 1); ce.location = (0, 0, 9.0)
ce.data.materials.append(M_CEIL); link(ce, C_SET)
for _k in ('visible_diffuse', 'visible_glossy', 'visible_transmission', 'visible_volume_scatter', 'visible_shadow'): setattr(ce, _k, False)   # seen by the camera only: lighting unchanged
# ceiling light rig: flood light fixtures (Poly Haven CC0) on a square truss line above the ring
def append_ph(asset, c):
    d = f'{W}/ph/{asset}'
    blend = [f for f in os.listdir(d) if f.endswith('.blend')][0]
    with bpy.data.libraries.load(os.path.join(d, blend), link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = [o for o in dst.objects if o is not None]
    for o in objs: c.objects.link(o)
    return objs
fl_objs = append_ph('flood_lights', C_SET)
fl_root = join_meshes(fl_objs, 'flood_fixture')
for m_ in fl_root.data.materials:
    if m_: m_.cycles.emission_sampling = 'NONE'   # 560k emissive triangles: visible glow only, lighting comes from the area lights
fit(fl_root, 0.9, axis=2)
bpy.ops.object.transform_apply(scale=True)
M_LAMP = mat('lamp_glow', (1, 1, 1), emit=(1.0, 0.97, 0.9), estr=40.0)
for i, (x, y) in enumerate([(-2.0, -2.0), (2.0, -2.0), (-2.0, 2.0), (2.0, 2.0), (0, -2.6), (0, 2.6), (-2.6, 0), (2.6, 0)]):
    f = fl_root.copy(); f.data = fl_root.data; f.name = f'flood_{i}'
    place_floor(f, x, y, 5.6); f.rotation_euler = (math.radians(180), 0, math.atan2(y, x)); link(f, C_SET)
    bpy.ops.mesh.primitive_circle_add(vertices=24, radius=0.16, fill_type='NGON'); g = bpy.context.object; g.name = f'flood_glow_{i}'
    g.location = (x, y, 5.55); g.data.materials.append(M_LAMP); link(g, C_SET)
bpy.data.objects.remove(fl_root)
# truss bars
M_TRUSS = mat('truss', (0.6, 0.62, 0.66), rough=0.3, metal=0.9)
for k in range(4):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.05, depth=6.2)
    t = bpy.context.object; t.name = f'truss_{k}'; t.data.materials.append(M_TRUSS); link(t, C_SET)
    if k < 2: t.rotation_euler = (0, math.radians(90), 0); t.location = (0, (-1) ** k * 2.6, 6.2)
    else: t.rotation_euler = (math.radians(90), 0, 0); t.location = ((-1) ** k * 2.6, 0, 6.2)

# ---------------- lights ----------------
def area(name, loc, rot, size, energy, col=(1, 1, 1), shape='DISK'):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size; l.shape = shape; l.color = col
    o = bpy.data.objects.new(name, l); o.location = loc; o.rotation_euler = [math.radians(x) for x in rot]; link(o, C_LIGHT); sc.collection.objects.link(o) if False else None
    C_LIGHT.objects.link(o) if o.name not in C_LIGHT.objects else None
    return o
area('L_ring_top', (0, 0, 6.0), (0, 0, 0), 5.0, 1800, (1.0, 0.97, 0.92))
area('L_ring_key', (3.5, -4.0, 4.5), (52, 0, 40), 2.5, 1300, (1.0, 0.93, 0.85))
area('L_ring_rim', (-4.0, 3.5, 4.0), (-50, 0, 35), 2.5, 1100, (0.55, 0.85, 1.0))
area('L_ring_fill', (-3.5, -4.5, 2.5), (70, 0, -40), 3.0, 350, (0.9, 0.95, 1.0))
area('L_table_key', (5.5, -0.5, 3.2), (0, 50, 0), 1.5, 600, (1.0, 0.95, 0.9))

# ---------------- props ----------------
# ring stool (Poly Haven CC0 metal_stool_01) in Leo's corner
st = join_meshes(append_ph('metal_stool_01', C_PROP), 'corner_stool')
fit(st, 0.56); bpy.ops.object.transform_apply(scale=True); place_floor(st, 1.78, 1.78, CANVAS_Z)
# officials' table (Poly Haven CC0 metal_office_desk) at ringside +X, long side along Y, with a teal cloth
tb = join_meshes(append_ph('metal_office_desk', C_PROP), 'officials_table')
mn, mx = bbox(tb)
if (mx.x - mn.x) > (mx.y - mn.y): tb.rotation_euler = (0, 0, math.radians(90)); bpy.ops.object.transform_apply(rotation=True)
fit(tb, 0.76); bpy.ops.object.transform_apply(scale=True); place_floor(tb, 3.98, 0.45, 0.0)
TMN, TMX = bbox(tb); TABLE_Z = TMX.z
M_CLOTH = mat('cloth_teal', hexc('12A6B8'), rough=0.7)
bpy.ops.mesh.primitive_plane_add(size=1); cl = bpy.context.object; cl.name = 'table_cloth'
cl.scale = ((TMX.x - TMN.x) * 0.92, (TMX.y - TMN.y) * 0.92, 1); cl.location = ((TMN.x + TMX.x) / 2, (TMN.y + TMX.y) / 2, TABLE_Z + 0.003)
cl.data.materials.append(M_CLOTH); link(cl, C_PROP)
print('TABLE', [round(x, 2) for x in TMN], [round(x, 2) for x in TMX])

# ---------------- gloves (Sketchfab CC-BY "Boxing Gloves - Right Handed" by Gohar.Munir) ----------------
with bpy.data.libraries.load(f'{W}/glove.blend', link=False) as (src, dst):
    dst.objects = ['glove']
G0 = dst.objects[0]
G0.rotation_mode = 'XYZ'; G0.rotation_euler = (0, 0, 0)
M_GOLD = mat('glove_gold', hexc('F2A516'), rough=0.28, coat=0.8, spec=0.7)
M_RED = mat('glove_red', hexc('D81A12'), rough=0.28, coat=0.8, spec=0.7)
M_LACE = mat('glove_cuff_white', (0.9, 0.9, 0.9), rough=0.35, coat=0.3)
G0.data.materials.clear(); G0.data.materials.append(M_GOLD)
# glove local frame: +Z wrist->fist, +X palm, +Y thumb. Scale to 0.27 m long.
mn, mx = V(G0.bound_box[0]), V(G0.bound_box[6])
gs = 0.27 / (max(c[2] for c in G0.bound_box) - min(c[2] for c in G0.bound_box))
for v in G0.data.vertices: v.co *= gs
G0.data.update()
# dent shape key (the "it felt wrong" squeeze): sides pushed in toward the axis on the fist part
G0.shape_key_add(name='Basis')
sk = G0.shape_key_add(name='squeeze')
zmin = min(v.co.z for v in G0.data.vertices); zmax = max(v.co.z for v in G0.data.vertices)
for v, kv in zip(G0.data.vertices, sk.data):
    t = (v.co.z - zmin) / (zmax - zmin)
    w_ = max(0.0, min(1.0, (t - 0.35) / 0.3))
    kv.co = V((v.co.x * (1 - 0.45 * w_), v.co.y * (1 - 0.18 * w_), v.co.z))

def glove_for(arm, side, matl, thin=1.0, name=None):
    g = G0.copy(); g.data = G0.data.copy(); g.name = name or f'glove_{arm.name}_{side}'
    g.data.materials[0] = matl
    link(g, C_CAST)
    if side == 'L':
        g.scale = (-1, 1, 1)
    g.scale = (g.scale[0] * thin, g.scale[1] * (0.92 + 0.08 * thin), g.scale[2])
    # bone frame: Y wrist->fingers, Z thumb(forward in rest), X = back of right hand / palm of left hand
    g.parent = arm; g.parent_type = 'BONE'; g.parent_bone = 'hand.' + side
    bl = arm.data.bones['hand.' + side].length
    # parent BONE puts origin at bone tail; glove axis: Z->Y, Y->Z, X->-X
    rot = mathutils.Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))).to_4x4()
    g.matrix_parent_inverse = mathutils.Matrix.Identity(4)
    g.matrix_basis = mathutils.Matrix.Translation(V((0.0, -bl + 0.075, 0.0))) @ rot @ mathutils.Matrix.Diagonal((*g.scale, 1))
    return g

# ---------------- cast ----------------
def append_rig(name):
    with bpy.data.libraries.load(f'{W}/{name}_rig.blend', link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n in (name, name + '_body')]
    for o in dst.objects: C_CAST.objects.link(o)
    ao = bpy.data.objects[name]; body = bpy.data.objects[name + '_body']
    body.modifiers['Armature'].object = ao
    return ao, body

RECOLOR = {}
def recolor(body, rules, rough_rules=None, bruise=None):
    """rules: list of dicts {mask:'hue'|'lowsat'|'region', ..., target:(r,g,b), gain}. Shader-side, keeps texture shading."""
    m = body.data.materials[0]; nt = m.node_tree; n = nt.nodes; L = nt.links
    b = n['Principled BSDF']
    tex = [x for x in n if x.type == 'TEX_IMAGE' and x.image and 'basecolor' in x.image.name][0]
    col = tex.outputs['Color']
    hsv = n.new('ShaderNodeSeparateColor'); hsv.mode = 'HSV'; L.new(col, hsv.inputs[0])
    tcn = n.new('ShaderNodeTexCoord'); sxyz = n.new('ShaderNodeSeparateXYZ'); L.new(tcn.outputs['Generated'], sxyz.inputs[0])
    cur = col
    rough_out = None
    for R in rules:
        def thr(sock, lo, hi):
            a1 = n.new('ShaderNodeMath'); a1.operation = 'GREATER_THAN'; L.new(sock, a1.inputs[0]); a1.inputs[1].default_value = lo
            a2 = n.new('ShaderNodeMath'); a2.operation = 'LESS_THAN'; L.new(sock, a2.inputs[0]); a2.inputs[1].default_value = hi
            mm = n.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; L.new(a1.outputs[0], mm.inputs[0]); L.new(a2.outputs[0], mm.inputs[1])
            return mm.outputs[0]
        def mul(x, y):
            mm = n.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; L.new(x, mm.inputs[0]); L.new(y, mm.inputs[1]); return mm.outputs[0]
        mask = None
        if 'hue' in R: mask = thr(hsv.outputs[0], *R['hue'])
        if 'sat' in R:
            s_ = thr(hsv.outputs[1], *R['sat']); mask = s_ if mask is None else mul(mask, s_)
        if 'val' in R:
            s_ = thr(hsv.outputs[2], *R['val']); mask = s_ if mask is None else mul(mask, s_)
        if 'z' in R:
            s_ = thr(sxyz.outputs['Z'], *R['z']); mask = s_ if mask is None else mul(mask, s_)
        if 'xabs' in R:
            ab = n.new('ShaderNodeMath'); ab.operation = 'SUBTRACT'; L.new(sxyz.outputs['X'], ab.inputs[0]); ab.inputs[1].default_value = 0.5
            ab2 = n.new('ShaderNodeMath'); ab2.operation = 'ABSOLUTE'; L.new(ab.outputs[0], ab2.inputs[0])
            s_ = thr(ab2.outputs[0], *R['xabs']); mask = s_ if mask is None else mul(mask, s_)
        if R.get('notskin'):
            sk_ = mul(thr(hsv.outputs[0], -0.01, 0.13), thr(hsv.outputs[1], 0.18, 1.01))
            inv = n.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L.new(sk_, inv.inputs[1])
            mask = inv.outputs[0] if mask is None else mul(mask, inv.outputs[0])
        # target colour shaded by original value
        vg = n.new('ShaderNodeMath'); vg.operation = 'MULTIPLY'; L.new(hsv.outputs[2], vg.inputs[0]); vg.inputs[1].default_value = R.get('gain', 1.5)
        vc = n.new('ShaderNodeMath'); vc.operation = 'MINIMUM'; L.new(vg.outputs[0], vc.inputs[0]); vc.inputs[1].default_value = 1.2
        tg = n.new('ShaderNodeMixRGB'); tg.blend_type = 'MULTIPLY'; tg.inputs[0].default_value = 1
        tg.inputs[1].default_value = (*R['target'], 1); L.new(vc.outputs[0], tg.inputs[2])
        mx_ = n.new('ShaderNodeMixRGB'); L.new(mask, mx_.inputs[0]); L.new(cur, mx_.inputs[1]); L.new(tg.outputs[0], mx_.inputs[2])
        cur = mx_.outputs[0]
        if 'rough' in R:
            rr = n.new('ShaderNodeMapRange'); L.new(mask, rr.inputs['Value']); rr.inputs['To Min'].default_value = 0.55; rr.inputs['To Max'].default_value = R['rough']
            rough_out = rr.outputs[0]
    if bruise:
        # stylised bruise: soft red-purple tint around the cheek (generated = rest coords), strength keyable
        vec = n.new('ShaderNodeVectorMath'); vec.operation = 'DISTANCE'; L.new(tcn.outputs['Generated'], vec.inputs[0]); vec.inputs[1].default_value = bruise['gen']
        fall = n.new('ShaderNodeMapRange'); L.new(vec.outputs['Value'], fall.inputs['Value']); fall.inputs['From Min'].default_value = bruise['r'] * 0.3
        fall.inputs['From Max'].default_value = bruise['r']; fall.inputs['To Min'].default_value = 1; fall.inputs['To Max'].default_value = 0
        stn = n.new('ShaderNodeValue'); stn.name = 'BRUISE'; stn.label = 'BRUISE'; stn.outputs[0].default_value = 0.0
        mm = n.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; L.new(fall.outputs[0], mm.inputs[0]); L.new(stn.outputs[0], mm.inputs[1])
        bt = n.new('ShaderNodeMixRGB'); bt.blend_type = 'MULTIPLY'; L.new(mm.outputs[0], bt.inputs[0]); L.new(cur, bt.inputs[1]); bt.inputs[2].default_value = (0.75, 0.30, 0.42, 1)
        cur = bt.outputs[0]
    L.new(cur, b.inputs['Base Color'])
    if rough_out:
        # keep the texture roughness outside the mask
        rtex = [x for x in n if x.type == 'SEPARATE_COLOR' and x != hsv]
        if rtex:
            mn_ = n.new('ShaderNodeMath'); mn_.operation = 'MINIMUM'; L.new(rtex[0].outputs[1], mn_.inputs[0]); L.new(rough_out, mn_.inputs[1])
            L.new(mn_.outputs[0], b.inputs['Roughness'])
    b.inputs['Coat Weight'].default_value = 0.0

def gen_of(body, p):
    mn = V(body.bound_box[0]); mx = V(body.bound_box[6])
    return tuple((p[i] - mn[i]) / (mx[i] - mn[i]) for i in range(3))

leo, leo_b = append_rig('leo')
adam, adam_b = append_rig('adam')
harold, harold_b = append_rig('harold')
benny, benny_b = append_rig('benny')
mia, mia_b = append_rig('mia')
for o in (leo_b, adam_b, harold_b, benny_b, mia_b):
    o.data.materials[0] = o.data.materials[0].copy()
GOLD = hexc('F2B21B'); RED = hexc('D61E16')
# Leo: navy tee -> white tee, beige chinos -> gold satin trunks (long trunks), stylised bruise on his left cheek
recolor(leo_b, [
    {'hue': (0.52, 0.75), 'sat': (0.2, 1.01), 'z': (0.47, 0.86), 'target': (0.86, 0.88, 0.9), 'gain': 2.6},
    {'z': (0.04, 0.53), 'xabs': (-0.1, 0.30), 'sat': (0.12, 0.75), 'hue': (0.04, 0.2), 'val': (0.25, 1.01), 'target': GOLD, 'gain': 1.35, 'rough': 0.22},
], bruise={'gen': gen_of(leo_b, (0.052, -0.095, 1.705)), 'r': 0.07})
# Cole Maddox (in the 'adam' rig slot): black tee as is, dark jeans -> red satin trunks
recolor(adam_b, [
    {'notskin': True, 'z': (0.04, 0.53), 'xabs': (-0.1, 0.40), 'target': RED, 'gain': 2.6, 'rough': 0.22},
])
for nm, ao in (('leo', leo), ('adam', adam)):
    pass
GL = {
    'leo.L': glove_for(leo, 'L', M_GOLD, 1.0, 'glove_leo_L'), 'leo.R': glove_for(leo, 'R', M_GOLD, 1.0, 'glove_leo_R'),
    'adam.L': glove_for(adam, 'L', M_RED, 0.84, 'glove_adam_L'), 'adam.R': glove_for(adam, 'R', M_RED, 0.84, 'glove_adam_R'),
}
# hide bare hands inside gloves: mask out hand vertices (keyable via modifier show_render)
for body, ao in ((leo_b, leo), (adam_b, adam)):
    vg = body.vertex_groups.new(name='HANDS')
    hl = body.vertex_groups['hand.L'].index; hr = body.vertex_groups['hand.R'].index
    ids = [v.index for v in body.data.vertices if any(g.group in (hl, hr) and g.weight > 0.35 for g in v.groups)]
    vg.add(ids, 1.0, 'REPLACE')
    mk = body.modifiers.new('HideHands', 'MASK'); mk.vertex_group = 'HANDS'; mk.invert_vertex_group = True
    bpy.context.view_layer.objects.active = body
    while body.modifiers[0].name != 'HideHands':
        bpy.ops.object.modifier_move_up(modifier='HideHands')

# ---------------- officials' evidence: cut-open red glove on the table ----------------
def cut_glove(src, matl, name, keep_side=1, inner=None):
    g = src.copy(); g.data = src.data.copy(); g.name = name; g.parent = None; g.shape_key_clear() if g.data.shape_keys else None
    link(g, C_PROP)
    g.data.materials.clear(); g.data.materials.append(matl)
    bm = bmesh.new(); bm.from_mesh(g.data)
    res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(keep_side, 0, 0),
                                 clear_inner=True, clear_outer=False)
    cut_edges = [e for e in res['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
    try:
        f = bmesh.ops.holes_fill(bm, edges=cut_edges, sides=0)
        for fa in f['faces']: fa.material_index = 1
    except Exception as e:
        print('holes_fill failed', e)
    bm.to_mesh(g.data); bm.free()
    g.data.materials.append(inner)
    return g

M_FOAM = mat('foam_cap', hexc('F6E7C8'), rough=0.8)
M_PLASTER = mat('plaster_wrap', (0.96, 0.96, 0.94), rough=0.35, coat=0.6, spec=0.7)
M_THIN = mat('foam_thin_cap', hexc('E9A08A'), rough=0.8)

# ---------------- nowhere set: sky-blue radial gradient cyclorama at (0, 40) ----------------
NOW = V((0, 40, 0))
M_CYC = bpy.data.materials.new('cyc_gradient'); M_CYC.use_nodes = True
n = M_CYC.node_tree.nodes; L = M_CYC.node_tree.links; n.clear()
tco = n.new('ShaderNodeTexCoord'); dist = n.new('ShaderNodeVectorMath'); dist.operation = 'DISTANCE'
L.new(tco.outputs['Object'], dist.inputs[0]); dist.inputs[1].default_value = (0, 0, 1.6)
mrg = n.new('ShaderNodeMapRange'); mrg.inputs['From Min'].default_value = 0.5; mrg.inputs['From Max'].default_value = 9.0; L.new(dist.outputs['Value'], mrg.inputs['Value'])
ramp = n.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (*SKY_C, 1); ramp.color_ramp.elements[1].color = (*SKY_E, 1); L.new(mrg.outputs[0], ramp.inputs[0])
em = n.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0; L.new(ramp.outputs[0], em.inputs[0])
df = n.new('ShaderNodeBsdfDiffuse'); L.new(ramp.outputs[0], df.inputs[0])
ms_ = n.new('ShaderNodeMixShader'); ms_.inputs[0].default_value = 0.75; L.new(df.outputs[0], ms_.inputs[1]); L.new(em.outputs[0], ms_.inputs[2])
oo = n.new('ShaderNodeOutputMaterial'); L.new(ms_.outputs[0], oo.inputs[0])
# curved cyclorama: floor + back wall with a radius sweep
bm = bmesh.new()
prof = []
for i in range(0, 13):
    prof.append((0, -14 + i * 1.0, 0))
for i in range(1, 10):
    a_ = math.radians(i * 10); prof.append((0, -2 + 3 * math.sin(a_), 3 - 3 * math.cos(a_)))
for i in range(1, 10):
    prof.append((0, 1.0, 3 + i * 1.2))
for x in (-14, 14):
    pass
verts = [[bm.verts.new((x, p[1], p[2])) for p in prof] for x in (-14, 14)]
for i in range(len(prof) - 1):
    bm.faces.new((verts[0][i], verts[1][i], verts[1][i + 1], verts[0][i + 1]))
me = bpy.data.meshes.new('cyclorama'); bm.to_mesh(me); bm.free()
cyc = bpy.data.objects.new('cyclorama', me); cyc.location = NOW + V((0, 3.5, 0)); me.materials.append(M_CYC); C_NOW.objects.link(cyc)
for p_ in me.polygons: p_.use_smooth = True
area('L_now_key', tuple(NOW + V((2.5, -4.0, 4.0))), (50, 0, 30), 3.0, 1500, (1.0, 0.95, 0.88))
area('L_now_fill', tuple(NOW + V((-3.0, -3.5, 2.5))), (65, 0, -40), 3.0, 600, (0.85, 0.93, 1.0))
area('L_now_top', tuple(NOW + V((0, -0.5, 5.0))), (0, 0, 0), 3.0, 900, (1.0, 1.0, 1.0))

# jail bar door (sliding, on a floor track)
M_BAR = mat('bars_steel', (0.75, 0.78, 0.82), rough=0.22, metal=1.0)
bars = []
for i in range(9):
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.022, depth=2.6)
    bo = bpy.context.object; bo.location = (i * 0.16, 0, 1.3); bars.append(bo)
for z in (0.06, 2.55, 1.2):
    bpy.ops.mesh.primitive_cube_add(size=1); bo = bpy.context.object; bo.scale = (1.4, 0.05, 0.06); bo.location = (0.64, 0, z)
    bv = bo.modifiers.new('b', 'BEVEL'); bv.width = 0.012; bv.segments = 2; bars.append(bo)
bpy.ops.object.select_all(action='DESELECT')
for bo in bars: bo.select_set(True)
bpy.context.view_layer.objects.active = bars[0]; bpy.ops.object.join()
door = bpy.context.object; door.name = 'bar_door'; door.data.materials.append(M_BAR); link(door, C_NOW)
door.location = NOW + V((-3.2, -1.0, 0))
bpy.ops.mesh.primitive_cube_add(size=1); trk = bpy.context.object; trk.name = 'door_track'; trk.scale = (4.4, 0.12, 0.03); trk.location = NOW + V((-0.4, -1.0, 0.015))
trk.data.materials.append(M_BAR); link(trk, C_NOW)

# desk (Poly Haven CC0 metal_office_desk) with licences + gavel, and the evidence tray
dk = join_meshes(append_ph('metal_office_desk', C_NOW), 'judge_desk')
fit(dk, 0.76); bpy.ops.object.transform_apply(scale=True)
place_floor(dk, NOW.x + 0.0, NOW.y - 2.3, 0.0)
DMN, DMX = bbox(dk); DESK_Z = DMX.z
print('DESK', [round(x, 2) for x in DMN], [round(x, 2) for x in DMX])

def text_obj(body, size, col, loc, rot=(0, 0, 0), name='txt', extrude=0.0005, c=C_NOW, bold=True, emis=0.0):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = extrude
    o = bpy.data.objects.new(name, cu); o.location = loc; o.rotation_euler = [math.radians(x) for x in rot]; c.objects.link(o)
    m = mat(name + '_m', col, rough=0.4, emit=col if emis else None, estr=emis); cu.materials.append(m)
    return o

M_CARD = mat('licence_card', (0.95, 0.95, 0.92), rough=0.5)
M_CARDHEAD = mat('licence_head', hexc('1559D6'), rough=0.4)
for k, (nm, dx) in enumerate((('BOXER LICENCE', -0.72), ('TRAINER LICENCE', -0.36))):
    cx_, cy_ = NOW.x + dx, (DMN.y + DMX.y) / 2 - 0.08
    bpy.ops.mesh.primitive_plane_add(size=1); cd = bpy.context.object; cd.name = f'licence_{k}'
    cd.scale = (0.30, 0.20, 1); cd.location = (cx_, cy_, DESK_Z + 0.002); cd.rotation_euler = (0, 0, math.radians(-6 + 12 * k)); cd.data.materials.append(M_CARD); link(cd, C_NOW)
    bpy.ops.mesh.primitive_plane_add(size=1); ch = bpy.context.object; ch.name = f'licence_head_{k}'
    ch.scale = (0.30, 0.05, 1); ch.location = (0, 0.075, 0.001); ch.parent = cd; ch.matrix_parent_inverse = mathutils.Matrix.Identity(4)
    ch.scale = (1, 0.25, 1); ch.data.materials.append(M_CARDHEAD); link(ch, C_NOW)
    t1 = text_obj(nm, 0.035, (1, 1, 1), (0, 0.075, 0.002), name=f'lic_title_{k}'); t1.parent = cd; t1.scale = (1 / 0.30, 1 / 0.20, 1)
    for li, yy in enumerate((0.02, -0.01, -0.04)):
        bpy.ops.mesh.primitive_plane_add(size=1); ln = bpy.context.object; ln.name = f'lic_line_{k}_{li}'; ln.parent = cd
        ln.scale = (0.6, 0.04, 1); ln.location = (0.05, yy / 0.20 * 0.2, 0.001); ln.data.materials.append(mat(f'lic_line_m{k}{li}', (0.55, 0.6, 0.68), 0.6)); link(ln, C_NOW)
    st_ = text_obj('BANNED', 0.075, hexc('E0201B'), (0.0, -0.1, 0.003), rot=(0, 0, 14), name=f'lic_banned_{k}'); st_.parent = cd; st_.scale = (1 / 0.30, 1 / 0.20, 1)
    st_.data.body = 'BANNED'; st_.data.extrude = 0.0
# gavel (lathe-modelled head + handle) resting on its sound block
def lathe(name, profile, axis_len_dir='Z', segs=32, m=None):
    bm = bmesh.new()
    rings = []
    for (rr, zz) in profile:
        ring = [bm.verts.new((rr * math.cos(2 * math.pi * i / segs), rr * math.sin(2 * math.pi * i / segs), zz)) for i in range(segs)]
        rings.append(ring)
    for j in range(len(rings) - 1):
        for i in range(segs):
            bm.faces.new((rings[j][i], rings[j][(i + 1) % segs], rings[j + 1][(i + 1) % segs], rings[j + 1][i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C_NOW.objects.link(o)
    for p_ in me.polygons: p_.use_smooth = True
    if m: me.materials.append(m)
    return o
M_WOOD = mat('gavel_wood', hexc('8A4A1F'), rough=0.25, coat=0.7)
M_BRASS = mat('gavel_brass', hexc('D9A441'), rough=0.2, metal=1.0)
blk = lathe('sound_block', [(0.07, 0), (0.075, 0.004), (0.075, 0.022), (0.068, 0.028)], m=M_WOOD)
blk.location = (NOW.x - 0.02, (DMN.y + DMX.y) / 2 + 0.12, DESK_Z)
gh = lathe('gavel_head', [(0.028, -0.06), (0.034, -0.055), (0.034, -0.035), (0.03, -0.03), (0.036, -0.02), (0.038, 0), (0.036, 0.02), (0.03, 0.03), (0.034, 0.035), (0.034, 0.055), (0.028, 0.06)], m=M_WOOD)
gb = lathe('gavel_band', [(0.0385, -0.008), (0.0385, 0.008)], m=M_BRASS); gb.parent = gh
ghl = lathe('gavel_handle', [(0.009, 0), (0.011, 0.02), (0.009, 0.12), (0.011, 0.2), (0.013, 0.22), (0.006, 0.225)], m=M_WOOD); ghl.parent = gh
ghl.location = (0, 0, 0); ghl.rotation_euler = (math.radians(90), 0, 0); ghl.location = (0, -0.036, 0)
gh.rotation_euler = (0, math.radians(90), math.radians(30)); gh.location = (NOW.x - 0.11, (DMN.y + DMX.y) / 2 + 0.06, DESK_Z + 0.036)

# evidence tray: red loaded glove + gold normal glove cut along X, halves can slide apart (S10)
M_TRAY = mat('tray_steel', (0.8, 0.82, 0.85), rough=0.2, metal=1.0)
bpy.ops.mesh.primitive_cube_add(size=1); tr = bpy.context.object; tr.name = 'evidence_tray'
tr.scale = (0.78, 0.40, 0.02); tr.location = (NOW.x + 0.50, (DMN.y + DMX.y) / 2, DESK_Z + 0.01)
bv = tr.modifiers.new('b', 'BEVEL'); bv.width = 0.008; bv.segments = 3; tr.data.materials.append(M_TRAY); link(tr, C_NOW)
TRAY_Z = DESK_Z + 0.02
ev = {}
for nm, matl, thin, capm, cx_ in (('red', M_RED, 0.84, M_THIN, NOW.x + 0.30), ('gold', M_GOLD, 1.0, M_FOAM, NOW.x + 0.70)):
    for side in (1, -1):
        h = cut_glove(G0, matl, f'ev_{nm}_{"A" if side > 0 else "B"}', keep_side=side, inner=capm)
        link(h, C_NOW)
        h.scale = (thin, 1, 1)
        h.rotation_euler = (0, math.radians(90 * side), 0)   # lying cap-up on the tray, halves side by side
        h.location = (cx_, (DMN.y + DMX.y) / 2 + 0.075 * side, TRAY_Z + 0.002)
        bpy.context.view_layer.update(); h.location.z += TRAY_Z + 0.001 - bbox(h)[0].z
        ev[(nm, side)] = h
# plaster-hardened hand wrap inside the red glove: a fist-shaped core (sculpted from a subdivided cube, wrap bands)
bpy.ops.mesh.primitive_cube_add(size=1); core = bpy.context.object; core.name = 'plaster_core'
core.scale = (0.055, 0.085, 0.09)
sd = core.modifiers.new('s', 'SUBSURF'); sd.levels = 3; sd.render_levels = 3
wv = core.modifiers.new('wrap', 'DISPLACE'); tx = bpy.data.textures.new('wrapbands', 'WOOD'); tx.wood_type = 'BANDS'; tx.noise_basis_2 = 'SIN'; tx.turbulence = 0.0
wv.texture = tx; wv.strength = 0.004; wv.texture_coords = 'OBJECT'
core.data.materials.append(M_PLASTER); link(core, C_NOW)
core.parent = ev[('red', 1)]; core.matrix_parent_inverse = mathutils.Matrix.Identity(4); core.location = (0.0, 0.0, 0.045)
core.scale = (0.055 / 0.84, 0.085, 0.09)
# red-glove punctures (three small dark dots on the cut cap)
M_HOLE = mat('hole_dark', (0.03, 0.02, 0.02), rough=0.9)
for k_, zz in enumerate((0.02, 0.06, 0.1)):
    bpy.ops.mesh.primitive_circle_add(vertices=12, radius=0.0045, fill_type='NGON'); ho = bpy.context.object; ho.name = f'ev_hole_{k_}'
    ho.data.materials.append(M_HOLE); link(ho, C_NOW); ho.parent = ev[('red', 1)]; ho.matrix_parent_inverse = mathutils.Matrix.Identity(4)
    ho.rotation_euler = (0, math.radians(90), 0); ho.location = (-0.0015, 0.035, zz)

# the officials' table glove (S6): red glove slit open on the cloth, stuffing tufts already beside it
tg_ = cut_glove(G0, M_RED, 'table_glove', keep_side=1, inner=M_THIN); tg_.scale = (0.84, 1, 1)
tg_.rotation_euler = (0, math.radians(90), math.radians(90)); tg_.location = ((TMN.x + TMX.x) / 2 - 0.10, (TMN.y + TMX.y) / 2 - 0.08, TABLE_Z + 0.002)
bpy.context.view_layer.update(); tg_.location.z += TABLE_Z + 0.004 - bbox(tg_)[0].z
tg_f = cut_glove(G0, M_RED, 'table_glove_flap', keep_side=-1, inner=M_THIN); tg_f.scale = (0.84, 1, 1)
tg_f.rotation_euler = (0, math.radians(-90), math.radians(90)); tg_f.location = ((TMN.x + TMX.x) / 2 + 0.06, (TMN.y + TMX.y) / 2 - 0.08, TABLE_Z + 0.002)
bpy.context.view_layer.update(); tg_f.location.z += TABLE_Z + 0.004 - bbox(tg_f)[0].z
for k_, zz in enumerate((0.03, 0.07, 0.11)):
    bpy.ops.mesh.primitive_circle_add(vertices=12, radius=0.005, fill_type='NGON'); ho = bpy.context.object; ho.name = f'tbl_hole_{k_}'
    ho.data.materials.append(M_HOLE); link(ho, C_PROP); ho.parent = tg_; ho.matrix_parent_inverse = mathutils.Matrix.Identity(4)
    ho.rotation_euler = (0, math.radians(90), 0); ho.location = (-0.0015, 0.03, zz)
M_STUFF = mat('stuffing', (0.97, 0.95, 0.9), rough=0.9)
import random
random.seed(33)
for k_ in range(3):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=0.03)
    tf = bpy.context.object; tf.name = f'stuffing_{k_}'
    ds = tf.modifiers.new('d', 'DISPLACE'); tx2 = bpy.data.textures.new(f'fluff{k_}', 'CLOUDS'); tx2.noise_scale = 0.012; tx2.noise_depth = 3; ds.texture = tx2; ds.strength = 0.025
    tf.scale = (1.2, 1.0, 0.7)
    tf.location = ((TMN.x + TMX.x) / 2 - 0.05 + k_ * 0.07, (TMN.y + TMX.y) / 2 + 0.20 + random.uniform(-0.03, 0.03), TABLE_Z + 0.02)
    tf.data.materials.append(M_STUFF); link(tf, C_PROP)

# handcuffs (Sketchfab CC-BY "Simple Handcuffs" by Blender3D) - two pairs, placed by the animation script
cuffs = []
for k in range(2):
    co_ = import_glb(f'{W}/dl/878b88610d10411bbb674358ecef5547/m.glb', C_NOW)
    cf = join_meshes(co_, f'cuffs_{k}')
    fit(cf, 0.30, axis=1 if (bbox(cf)[1] - bbox(cf)[0]).y > (bbox(cf)[1] - bbox(cf)[0]).x else 0)
    bpy.ops.object.transform_apply(scale=True)
    for m_ in cf.data.materials:
        b_ = m_.node_tree.nodes.get('Principled BSDF')
        if b_: b_.inputs['Metallic'].default_value = 1.0; b_.inputs['Roughness'].default_value = 0.2
    cuffs.append(cf)
    mn, mx = bbox(cf); print('CUFFS dims', [round(x, 3) for x in (mx - mn)])

# camera
cam = bpy.data.cameras.new('CAM_Main'); cam.lens = 30; cam.clip_start = 0.02; cam.clip_end = 200
cam.dof.use_dof = True; cam.dof.aperture_fstop = 8.0
camo = bpy.data.objects.new('CAM_Main', cam); sc.collection.objects.link(camo); sc.camera = camo

for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith(('tier_', 'seats_')):
        o.data.polygons.foreach_set('use_smooth', [False] * len(o.data.polygons))
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SET_DONE', OUT)
