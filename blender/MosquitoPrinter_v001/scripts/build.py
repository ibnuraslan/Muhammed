"""C26 MosquitoPrinter v001: full scene build (one continuous camera, 1 unit = 1 mm).
blender -b --factory-startup --python build.py -- <assets_dir> <out.blend>
Every beat is keyed inside its own frame block (B dict) so it can be retimed per beat to the VO."""
import bpy, bmesh, math, sys, json, random, os
from mathutils import Vector, Matrix, Quaternion, Euler

A = sys.argv[sys.argv.index('--') + 1:]
ASSETS, OUT = A[0], A[1]
HERE = os.path.dirname(os.path.abspath(__file__))
BRAND = os.path.join(HERE, '..', '..', 'assets', 'brand')
random.seed(26)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------------------------------------------------------------- beats (2.4 words/s from 0.3 s)
BEATS = [("B01", 1, 218, "Scientists removed the feeding tube from a mosquito"),
         ("B02", 219, 343, "and discovered something extremely useful."),
         ("B03", 344, 568, "The tube was hollow, perfectly straight, and incredibly thin."),
         ("B04", 569, 918, "The problem was that it was far too fragile to use on its own."),
         ("B05", 919, 1143, "So they coated it in resin to strengthen it,"),
         ("B06", 1144, 1343, "attached it to the end of a needle,"),
         ("B07", 1344, 1543, "and built a tiny printing system around it."),
         ("B08", 1544, 1743, "When ink was pushed through the mosquito tube,"),
         ("B09", 1744, 2018, "the printer could create lines thinner than a grain of sand."),
         ("B10", 2019, 2368, "That allowed it to build structures far smaller than most normal printers could produce."),
         ("B11", 2369, 2593, "So one of the smallest feeding tools in nature..."),
         ("B12", 2594, 2878, "ended up becoming the nozzle of a 3D printer.")]
FEND = 2878

# ---------------------------------------------------------------- scene settings
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps, r.fps_base = 60, 1
sc.frame_start, sc.frame_end = 1, FEND
r.engine = 'CYCLES'
cy = sc.cycles
cy.device = 'CPU'
cy.samples = 64; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.04; cy.adaptive_min_samples = 8
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 8
cy.transparent_max_bounces = 12; cy.volume_bounces = 0; cy.caustics_reflective = False; cy.caustics_refractive = False
cy.volume_step_rate = 4.0; cy.volume_preview_step_rate = 4.0
r.use_persistent_data = True
r.use_motion_blur = True; r.motion_blur_shutter = 0.45
r.use_simplify = True; r.simplify_subdivision_render = 2
try: cy.texture_limit_render = '2048'
except Exception: pass
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
r.image_settings.file_format = 'PNG'
r.filepath = '//render/MosquitoPrinter_'
sc.unit_settings.system = 'METRIC'

# ---------------------------------------------------------------- helpers
def link(o, col=None):
    (col or sc.collection).objects.link(o); return o

def mesh_obj(name, verts, faces, smooth=True, col=None):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return link(bpy.data.objects.new(name, me), col)

def lathe(name, prof, seg=48, closed=True, col=None):
    """prof: list of (radius, z) going around a closed outline (hollow walls), revolved about Z."""
    V, F = [], []
    n = len(prof)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for rr, z in prof: V.append((rr * math.cos(a), rr * math.sin(a), z))
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(n if closed else n - 1):
            k2 = (k + 1) % n
            F.append((i * n + k, j * n + k, j * n + k2, i * n + k2))
    o = mesh_obj(name, V, F, True, col)
    recalc(o); return o

def recalc(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()

def empty(name, loc=(0, 0, 0), col=None):
    e = bpy.data.objects.new(name, None); e.location = loc; e.empty_display_size = 0.5; return link(e, col)

def mat(name, base=(0.8, 0.8, 0.8), rough=0.4, metal=0.0, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    for k, v in kw.items():
        b.inputs[k].default_value = v
    return m

def setmat(o, m):
    o.data.materials.clear(); o.data.materials.append(m)

def tex_img(nt, path, non_color=False):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True)
    if non_color: t.image.colorspace_settings.name = 'Non-Color'
    return t

def pbr(name, folder, scale=1.0, tint=None, rough_mul=1.0, bump=0.3, metal=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    d = os.path.join(ASSETS, 'ph', folder, 'textures'); fs = os.listdir(d)
    f = lambda key: next((os.path.join(d, x) for x in fs if key in x), None)
    di = tex_img(nt, f('_diff_')); nt.links.new(mp.outputs[0], di.inputs[0])
    if tint:
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1
        nt.links.new(di.outputs[0], mix.inputs[6]); mix.inputs[7].default_value = (*tint, 1); nt.links.new(mix.outputs[2], b.inputs['Base Color'])
    else:
        nt.links.new(di.outputs[0], b.inputs['Base Color'])
    if f('_rough_'):
        ro = tex_img(nt, f('_rough_'), True); nt.links.new(mp.outputs[0], ro.inputs[0])
        mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = rough_mul
        nt.links.new(ro.outputs[0], mm.inputs[0]); nt.links.new(mm.outputs[0], b.inputs['Roughness'])
    if f('_metal_') and metal is None:
        me = tex_img(nt, f('_metal_'), True); nt.links.new(mp.outputs[0], me.inputs[0]); nt.links.new(me.outputs[0], b.inputs['Metallic'])
    elif metal is not None:
        b.inputs['Metallic'].default_value = metal
    if f('_nor_gl_'):
        no = tex_img(nt, f('_nor_gl_'), True); nt.links.new(mp.outputs[0], no.inputs[0])
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = bump
        nt.links.new(no.outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    return m

def key(o, f, loc=None, rot=None, sca=None, quat=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
    if quat is not None:
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = quat; o.keyframe_insert('rotation_quaternion', frame=f)
    if sca is not None: o.scale = sca; o.keyframe_insert('scale', frame=f)

def keyprop(idb, path, f, v, interp=None):
    exec(f"idb.{path} = v") if '.' in path or '[' in path else setattr(idb, path, v)
    idb.keyframe_insert(path, frame=f)

def vis(o, f, show):
    """Visibility switch at frame f (render AND viewport, constant)."""
    o.hide_render = not show; o.hide_viewport = not show
    o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)

def all_fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    act = ad.action
    if hasattr(act, 'fcurves') and len(act.fcurves): return list(act.fcurves)
    out = []
    try:
        for l in act.layers:
            for s in l.strips:
                for cb in s.channelbags: out += list(cb.fcurves)
    except Exception: pass
    return out

def set_interp(idb, kind='BEZIER', paths=None, handle='AUTO_CLAMPED'):
    for fc in all_fcurves(idb):
        if paths and not any(p in fc.data_path for p in paths): continue
        for kp in fc.keyframe_points:
            kp.interpolation = kind
            if kind == 'BEZIER': kp.handle_left_type = kp.handle_right_type = handle
        if 'hide' in fc.data_path:
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

def lerp(a, b, t): return a + (b - a) * t
def V(*a): return Vector(a)
def smooth(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- world and lab
W = bpy.data.worlds.new('World'); sc.world = W; W.use_nodes = True; wn = W.node_tree
bg = wn.nodes['Background']; env = wn.nodes.new('ShaderNodeTexEnvironment')
env.image = bpy.data.images.load(os.path.join(ASSETS, 'ph', 'hdri', 'studio_small_09_1k.hdr'))
lp = wn.nodes.new('ShaderNodeLightPath'); mixw = wn.nodes.new('ShaderNodeMixShader'); bg2 = wn.nodes.new('ShaderNodeBackground')
bg2.inputs['Color'].default_value = (0.03, 0.22, 0.75, 1); bg2.inputs['Strength'].default_value = 1.0
wn.links.new(env.outputs[0], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.2
wn.links.new(bg.outputs[0], mixw.inputs[1]); wn.links.new(bg2.outputs[0], mixw.inputs[2])
wn.links.new(lp.outputs['Is Camera Ray'], mixw.inputs['Fac']); wn.links.new(mixw.outputs[0], wn.nodes['World Output'].inputs['Surface'])

LAB = bpy.data.collections.new('Lab'); sc.collection.children.link(LAB)
# bench top (light wood laminate, like a real lab bench), deep blue walls, floor
bench = mesh_obj('Bench', [(-900, -500, 0), (900, -500, 0), (900, 420, 0), (-900, 420, 0),
                           (-900, -500, -40), (900, -500, -40), (900, 420, -40), (-900, 420, -40)],
                 [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], False, LAB)
bm_bench = pbr('BenchWood', 'laminate_floor_02', scale=0.004, tint=(1.0, 0.85, 0.7), rough_mul=0.8, bump=0.25)
setmat(bench, bm_bench)
wallm = pbr('WallBlue', 'brushed_concrete', scale=0.0008, tint=(0.05, 0.32, 1.1), rough_mul=1.0, bump=0.08)
wall = mesh_obj('WallBack', [(-3000, 900, -900), (3000, 900, -900), (3000, 900, 2500), (-3000, 900, 2500)], [(0, 1, 2, 3)], False, LAB)
setmat(wall, wallm)
wall2 = mesh_obj('WallLeft', [(-1400, -3000, -900), (-1400, 900, -900), (-1400, 900, 2500), (-1400, -3000, 2500)], [(0, 1, 2, 3)], False, LAB)
setmat(wall2, wallm)
wall3 = mesh_obj('WallRight', [(1400, 900, -900), (1400, -3000, -900), (1400, -3000, 2500), (1400, 900, 2500)], [(0, 1, 2, 3)], False, LAB)
setmat(wall3, wallm)
floor = mesh_obj('Floor', [(-3000, -3000, -900), (3000, -3000, -900), (3000, 900, -900), (-3000, 900, -900)], [(0, 1, 2, 3)], False, LAB)
setmat(floor, pbr('FloorConcrete', 'brushed_concrete', scale=0.001, tint=(0.55, 0.6, 0.8), bump=0.2))
ceil = mesh_obj('Ceiling', [(-3000, -3000, 2500), (-3000, 900, 2500), (3000, 900, 2500), (3000, -3000, 2500)], [(0, 1, 2, 3)], False, LAB)
setmat(ceil, wallm)
# background lab life: glowing panel lights on the back wall (bokeh in the macros), shelves with coloured bottles
glow = mat('PanelGlow', (1, 1, 1), 0.5); gb = glow.node_tree.nodes['Principled BSDF']
gb.inputs['Emission Color'].default_value = (1.0, 0.95, 0.85, 1); gb.inputs['Emission Strength'].default_value = 6
for i, x in enumerate((-1100, -500, 500, 1100)):
    p = mesh_obj(f'Panel{i}', [(x - 200, 899, 1500), (x + 200, 899, 1500), (x + 200, 899, 1800), (x - 200, 899, 1800)], [(0, 3, 2, 1)], False, LAB)
    setmat(p, glow)
shelfm = mat('Shelf', (0.92, 0.94, 0.97), 0.35)
bottle_cols = [(0.95, 0.15, 0.35), (1.0, 0.7, 0.05), (0.1, 0.85, 0.4), (0.6, 0.2, 0.95), (0.05, 0.75, 0.95)]
for sy in (500, 900):
    s = mesh_obj(f'Shelf{sy}', [(-1300, 820, sy), (1300, 820, sy), (1300, 899, sy), (-1300, 899, sy),
                               (-1300, 820, sy - 18), (1300, 820, sy - 18), (1300, 899, sy - 18), (-1300, 899, sy - 18)],
                 [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], False, LAB)
    setmat(s, shelfm)
    x = -1250
    while x < 1250:
        h = random.uniform(90, 220); rr = random.uniform(25, 45)
        prof = [(0.001, 0), (rr, 0), (rr, h * 0.7), (rr * 0.45, h * 0.85), (rr * 0.35, h), (0.001, h)]
        b = lathe(f'Bottle{sy}_{int(x)}', prof, 24, False, LAB); b.location = (x, 860, sy)
        c = random.choice(bottle_cols)
        bmt = mat(f'Glass{len(bpy.data.materials)}', c, 0.08, 0.0, **{'Transmission Weight': 0.7, 'IOR': 1.45})
        setmat(b, bmt)
        x += random.uniform(70, 150)
# a second bench-side cabinet so the wide end shot has depth
cab = mesh_obj('Cabinet', [(560, -150, 0), (880, -150, 0), (880, 380, 0), (560, 380, 0),
                           (560, -150, 380), (880, -150, 380), (880, 380, 380), (560, 380, 380)],
               [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], False, LAB)
bev = cab.modifiers.new('bev', 'BEVEL'); bev.width = 6; bev.segments = 3
setmat(cab, mat('CabinetWhite', (0.9, 0.93, 0.98), 0.3))

for o in list(LAB.objects):
    if o.name != 'Bench': o.visible_shadow = False
# ---------------------------------------------------------------- lights (suns are scale-free)
def sun(name, rot, col, strength, angle=8):
    l = bpy.data.lights.new(name, 'SUN'); l.energy = strength; l.color = col; l.angle = math.radians(angle)
    o = link(bpy.data.objects.new(name, l)); o.rotation_euler = [math.radians(a) for a in rot]; return o
KEY = sun('Key', (50, 0, -35), (1.0, 0.9, 0.78), 7.0, 6)
RIM = sun('Rim', (-60, 0, 160), (0.55, 0.85, 1.0), 7.0, 3)
FILL = sun('Fill', (65, 0, 80), (0.85, 0.5, 1.0), 2.0, 20)

# ---------------------------------------------------------------- printer (Gregsterius, CC BY), 1 unit = 1 mm
PR = bpy.data.collections.new('Printer'); sc.collection.children.link(PR)
def import_glb(path, col, scale, loc=(0, 0, 0)):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = empty(os.path.basename(path) + '_root', loc, col)
    for o in new:
        for c in o.users_collection: c.objects.unlink(o)
        col.objects.link(o)
        if o.parent is None: o.parent = root
    root.scale = (scale,) * 3
    return root, new
PS = 0.15
pr_root, pr_objs = import_glb(os.path.join(ASSETS, 'printer.glb'), PR, PS)
bpy.context.view_layer.update()
ZB = 820.4 * PS                       # bed top
ZS = ZB + 1.0                          # glass slide top
P0 = V(0, 46.0, ZS)                    # print point under the nozzle
HEAD_PARTS = ('Cube.017', 'Cube.020', 'Cylinder.032', 'Cube.021', 'Cylinder.033', 'Cylinder.034', 'Cube.022', 'Cube.023',
              'Cube.024', 'Cube.007', 'Cylinder.037', 'Cylinder.035')
STOCK_NOZZLE = ('Cube.005', 'Cylinder.018', 'Sphere.009', 'BezierCurve_Material')
BED_PARTS = ('Cube.003', 'Cube.004', 'Cylinder_Shiny metal gold')
pr_meshes = [o for o in pr_objs if o.type == 'MESH']
head_meshes, bed_meshes, frame_meshes = [], [], []
for o in pr_meshes:
    if any(o.name.startswith(n) for n in STOCK_NOZZLE):
        bpy.data.objects.remove(o); continue
    if any(o.name.startswith(n + '_') for n in HEAD_PARTS): head_meshes.append(o)
    elif any(o.name.startswith(n) for n in BED_PARTS): bed_meshes.append(o)
    else: frame_meshes.append(o)
# printer materials: deep black anodised frame with a satin sheen, bright brushed steel, red accents like a real machine
for m in bpy.data.materials:
    if not m.use_nodes or 'Principled BSDF' not in m.node_tree.nodes: continue
    b = m.node_tree.nodes['Principled BSDF']
    if m.name.startswith('Black_base'):
        b.inputs['Base Color'].default_value = (0.018, 0.02, 0.026, 1); b.inputs['Roughness'].default_value = 0.32
        b.inputs['Coat Weight'].default_value = 0.3
    elif m.name.startswith('White_metal'):
        b.inputs['Base Color'].default_value = (0.85, 0.08, 0.06, 1); b.inputs['Metallic'].default_value = 0.6; b.inputs['Roughness'].default_value = 0.3
    elif m.name.startswith('Shiny_metal'):
        b.inputs['Base Color'].default_value = (0.9, 0.9, 0.92, 1); b.inputs['Metallic'].default_value = 1.0; b.inputs['Roughness'].default_value = 0.18
    elif m.name.startswith('Black_base_table'):
        b.inputs['Base Color'].default_value = (0.7, 0.75, 0.82, 1); b.inputs['Metallic'].default_value = 0.8; b.inputs['Roughness'].default_value = 0.35
    elif m.name.startswith('Black_resin'):
        b.inputs['Base Color'].default_value = (0.01, 0.012, 0.016, 1); b.inputs['Roughness'].default_value = 0.08
    elif m.name.startswith('Display'):
        # plain glowing blue screen, no text
        for l in list(m.node_tree.links):
            if l.to_node == b and l.to_socket.name == 'Base Color': m.node_tree.links.remove(l)
        b.inputs['Base Color'].default_value = (0.02, 0.3, 0.9, 1); b.inputs['Emission Color'].default_value = (0.1, 0.5, 1.0, 1)
        b.inputs['Emission Strength'].default_value = 1.5
# head carriage group: an empty so the whole head (and our syringe) moves together
HEAD = empty('PrintHead', (0, 0, 0), PR)
for o in head_meshes:
    mw = o.matrix_world.copy(); o.parent = HEAD; o.matrix_world = mw

# logo on the front of the top cross-bar (black → white logo)
def logo_plane(name, w, h, loc, rot, img='DaKrasFilms_logo_white.png', col=PR):
    hw, hh = w / 2, h / 2
    o = mesh_obj(name, [(-hw, 0, -hh), (hw, 0, -hh), (hw, 0, hh), (-hw, 0, hh)], [(0, 1, 2, 3)], False, col)
    o.data.uv_layers.new(); uv = o.data.uv_layers[0].data
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv[i].uv = c
    m = bpy.data.materials.new(name + 'Mat'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    t = tex_img(nt, os.path.join(BRAND, img)); nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(t.outputs['Alpha'], b.inputs['Alpha']); b.inputs['Roughness'].default_value = 0.35
    nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 0.6
    m.blend_method = 'HASHED' if hasattr(m, 'blend_method') else None
    setmat(o, m); o.location = loc; o.rotation_euler = rot; return o
LOGO = logo_plane('LogoCrossbar', 86, 36.8, (0, -151.4 * PS - 0.3, 2398 * PS), (0, 0, 0))


# printer assembly: frame parts fly in around the head and bed during B07
B07s = 1344
def group_center(objs):
    c = Vector(); n = 0
    for o in objs:
        for v in o.bound_box: c += o.matrix_world @ Vector(v); n += 1
    return c / max(n, 1)
xbar = next(o for o in frame_meshes if o.name.startswith('Cube.009_'))
bpy.context.view_layer.update()
mwl = LOGO.matrix_world.copy(); LOGO.parent = xbar; LOGO.matrix_world = mwl
fly_parts = []
for o in frame_meshes:
    c = group_center([o]); d = c - V(0, 46, 180)
    if d.length < 1: d = V(0, 0, 1)
    off = d.normalized() * random.uniform(260, 420) + V(0, 0, random.uniform(40, 160))
    fly_parts.append((o, off, c.z))
fly_parts.sort(key=lambda t: -t[2])          # top cross-bar first so the logo lands early
for i, (o, off, cz) in enumerate(fly_parts):
    # each part is parented to the printer root (scale PS); offsets are in world mm
    o_loc = o.location.copy()
    offl = o.parent.matrix_world.inverted().to_3x3() @ off if o.parent else off
    t0 = B07s + 6 + int(i * 70 / max(1, len(fly_parts) - 1)); t1 = t0 + 34
    key(o, 1, loc=o_loc + offl); key(o, t0, loc=o_loc + offl); key(o, t1, loc=o_loc)
    vis(o, 1, False); vis(o, t0 - 1, True)
    fcs = [fc for fc in all_fcurves(o) if fc.data_path == 'location']
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'; kp.easing = 'EASE_OUT'
        fc.keyframe_points[-1].interpolation = 'CONSTANT'
    set_interp(o, 'BEZIER', ['hide'])

# ---------------------------------------------------------------- glass slide on the bed
glassm = mat('SlideGlass', (0.92, 0.97, 1.0), 0.02, 0.0, **{'Transmission Weight': 1.0, 'IOR': 1.5})
slide = mesh_obj('Slide', [(-38, 33.5, ZB + 0.01), (38, 33.5, ZB + 0.01), (38, 58.5, ZB + 0.01), (-38, 58.5, ZB + 0.01),
                           (-38, 33.5, ZS), (38, 33.5, ZS), (38, 58.5, ZS), (-38, 58.5, ZS)],
                 [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], False)
bv = slide.modifiers.new('bev', 'BEVEL'); bv.width = 0.25; bv.segments = 2
setmat(slide, glassm)
# the bed top under the slide gets a fine engineering surface (PBR metal plate) so macros have texture
bedtex = mesh_obj('BedPlate', [(-104, -104, ZB + 0.005), (104, -104, ZB + 0.005), (104, 104, ZB + 0.005), (-104, 104, ZB + 0.005)],
                  [(0, 1, 2, 3)], False, PR)
bedm = mat('BedAluminium', (0.62, 0.66, 0.74), 0.28, 0.9, **{'Anisotropic': 0.6}); bnt = bedm.node_tree
bnz = bnt.nodes.new('ShaderNodeTexNoise'); bnz.inputs['Scale'].default_value = 0.4; bnz.inputs['Detail'].default_value = 6
bmr = bnt.nodes.new('ShaderNodeMapRange'); bmr.inputs['To Min'].default_value = 0.22; bmr.inputs['To Max'].default_value = 0.34
bnt.links.new(bnz.outputs['Fac'], bmr.inputs['Value']); bnt.links.new(bmr.outputs[0], bnt.nodes['Principled BSDF'].inputs['Roughness'])
setmat(bedtex, bedm)

# ---------------------------------------------------------------- the mosquito tube (hollow, ringed chitin)
L_TUBE = 2.25; RB, RT = 0.050, 0.026
def tube_profile(n=360):
    outer, inner = [], []
    for i in range(n + 1):
        t = i / n; r0 = lerp(RB, RT, t ** 0.8)
        ring = max(0, math.sin(t * 46 * math.pi)) ** 6
        z = -L_TUBE * t
        outer.append((r0 * (1 + 0.07 * ring), z)); inner.append((r0 * 0.56 * (1 - 0.16 * ring), z))
    return outer, inner
out_p, in_p = tube_profile()
prof = out_p + list(reversed(in_p))
TUBE = lathe('MosquitoTube', prof, 40)
tm = bpy.data.materials.new('TubeChitin'); tm.use_nodes = True; nt = tm.node_tree; b = nt.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (0.42, 0.16, 0.05, 1); b.inputs['Roughness'].default_value = 0.3
b.inputs['Subsurface Weight'].default_value = 0.6; b.inputs['Subsurface Radius'].default_value = (1.0, 0.45, 0.15)
b.inputs['Subsurface Scale'].default_value = 0.03; b.inputs['Coat Weight'].default_value = 0.5
b.inputs['Sheen Weight'].default_value = 0.4; b.inputs['Sheen Tint'].default_value = (1.0, 0.7, 0.4, 1)
tcz = nt.nodes.new('ShaderNodeTexCoord'); sxz = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tcz.outputs['Object'], sxz.inputs[0])
rb = nt.nodes.new('ShaderNodeMath'); rb.operation = 'MULTIPLY'; rb.inputs[1].default_value = 46 * math.pi / L_TUBE * 0.5
nt.links.new(sxz.outputs['Z'], rb.inputs[0]); sn = nt.nodes.new('ShaderNodeMath'); sn.operation = 'SINE'; nt.links.new(rb.outputs[0], sn.inputs[0])
ab_ = nt.nodes.new('ShaderNodeMath'); ab_.operation = 'ABSOLUTE'; nt.links.new(sn.outputs[0], ab_.inputs[0])
cr_ = nt.nodes.new('ShaderNodeMix'); cr_.data_type = 'RGBA'; cr_.inputs[6].default_value = (0.16, 0.05, 0.015, 1); cr_.inputs[7].default_value = (0.55, 0.24, 0.07, 1)
nt.links.new(ab_.outputs[0], cr_.inputs['Factor']); nt.links.new(cr_.outputs[2], b.inputs['Base Color'])
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25
bp.inputs['Distance'].default_value = 0.002
nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
setmat(TUBE, tm)
# glowing ink inside the tube (B08): a thin rod that fills from the base to the tip
INK_T = lathe('InkInTube', [(0.0005, 0), (RB * 0.5, 0), (RT * 0.5, -L_TUBE), (0.0005, -L_TUBE)], 16, False)
inkm = mat('InkGreen', (0.1, 1.0, 0.25), 0.2); ib = inkm.node_tree.nodes['Principled BSDF']
ib.inputs['Emission Color'].default_value = (0.15, 1.0, 0.3, 1); ib.inputs['Emission Strength'].default_value = 4.0
inkm2 = mat('InkInside', (0.1, 1.0, 0.25), 0.2); ib2 = inkm2.node_tree.nodes['Principled BSDF']
ib2.inputs['Emission Color'].default_value = (0.15, 1.0, 0.3, 1); ib2.inputs['Emission Strength'].default_value = 2.5
setmat(INK_T, inkm2); INK_T.parent = TUBE
# resin coat: glossy clear shell that grows up from the tip (origin at the tip)
cprof = []
for i in range(61):
    t = i / 60; cprof.append((lerp(RB, RT, t ** 0.8) * 1.08 + 0.018, -L_TUBE * t))
cprof = [(0.0005, -L_TUBE - 0.02)] + list(reversed(cprof)) + [(0.0005, 0.0)]
COAT = lathe('ResinCoat', [(rr, z + L_TUBE) for rr, z in cprof], 40, False)
coatm = mat('Resin', (1.0, 0.78, 0.35), 0.02, 0.0, **{'Transmission Weight': 0.92, 'IOR': 1.52, 'Coat Weight': 1.0})
cb_ = coatm.node_tree.nodes['Principled BSDF']; cb_.inputs['Emission Color'].default_value = (0.55, 0.25, 1.0, 1)
setmat(COAT, coatm)
COAT.parent = TUBE; COAT.location = (0, 0, -L_TUBE)
# bend for the fragility beat: SimpleDeform around an origin at the grip point, limited to the lower part
GRIPZ = -L_TUBE * 0.42
bend_o = empty('TubeBendOrigin', (0, 0, GRIPZ)); bend_o.parent = TUBE; bend_o.rotation_euler = (0, 0, 0)
for o in (TUBE, INK_T, COAT):
    sd = o.modifiers.new('Buckle', 'SIMPLE_DEFORM'); sd.deform_method = 'BEND'; sd.origin = bend_o
    sd.deform_axis = 'X'; sd.angle = 0.0; sd.limits = (0.0, 0.58) if o is not COAT else (0.0, 1.0)

# ---------------------------------------------------------------- tweezers on a micromanipulator rod
TW = empty('TweezerTip', (0, 0, 0)); TW.rotation_mode = 'QUATERNION'
steel = mat('Steel', (0.88, 0.9, 0.93), 0.16, 1.0, **{'Anisotropic': 0.5})
def blade(name, side):
    # tapered blade from the tip (x=0) to the hinge (x=34); inner face on y=0, grows to +y (side=+1) or -y
    n = 30; Vs, Fs = [], []
    for i in range(n + 1):
        t = i / n; x = 34 * t ** 1.5
        w = lerp(0.09, 1.1, t ** 0.9); th = lerp(0.05, 0.6, t ** 0.8)
        y0, y1 = 0.0, w * side
        Vs += [(x, y0, -th / 2), (x, y1, -th / 2), (x, y1, th / 2), (x, y0, th / 2)]
    for i in range(n):
        a = i * 4; b2 = a + 4
        for k in range(4):
            k2 = (k + 1) % 4; f = (a + k, a + k2, b2 + k2, b2 + k)
            Fs.append(f if side > 0 else tuple(reversed(f)))
    Fs.append((0, 1, 2, 3) if side < 0 else (3, 2, 1, 0)); Fs.append(tuple(n * 4 + k for k in range(4)) if side > 0 else tuple(n * 4 + k for k in (3, 2, 1, 0)))
    o = mesh_obj(name, Vs, Fs, True); recalc(o)
    bv = o.modifiers.new('bev', 'BEVEL'); bv.width = 0.02; bv.segments = 2; bv.limit_method = 'ANGLE'
    setmat(o, steel); return o
HING = empty('TweezerHinge', (34, 0, 0)); HING.parent = TW
BL_A = blade('TweezerBladeA', 1); BL_B = blade('TweezerBladeB', -1)
for bl in (BL_A, BL_B):
    piv = empty(bl.name + 'Pivot', (34, 0, 0)); piv.parent = TW; bl.parent = piv; bl.location = (-34, 0, 0)
BL_A.parent.rotation_mode = BL_B.parent.rotation_mode = 'XYZ'
def tw_open(f, ang_deg):
    a = math.radians(ang_deg)
    BL_A.parent.rotation_euler = (0, 0, -a); BL_A.parent.keyframe_insert('rotation_euler', frame=f)
    BL_B.parent.rotation_euler = (0, 0, a); BL_B.parent.keyframe_insert('rotation_euler', frame=f)
# manipulator: hinge block, a long rod, and a carriage with knobs that runs off frame toward the stage drive
blk = mesh_obj('TweezerClamp', [(33, -3.2, -1.6), (40, -3.2, -1.6), (40, 3.2, -1.6), (33, 3.2, -1.6),
                                (33, -3.2, 1.6), (40, -3.2, 1.6), (40, 3.2, 1.6), (33, 3.2, 1.6)],
               [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], False)
bv = blk.modifiers.new('bev', 'BEVEL'); bv.width = 0.3; bv.segments = 3
anod = mat('AnodisedBlue', (0.02, 0.18, 0.75), 0.28, 0.8)
setmat(blk, anod); blk.parent = TW
rod = lathe('ManipRod', [(0.001, 40), (1.1, 40), (1.1, 140), (0.001, 140)], 24, False)
rod.rotation_euler = (0, math.radians(90), 0); rod.location = (0, 0, 0); setmat(rod, steel); rod.parent = TW
for i, x in enumerate((60, 95)):
    kn = lathe(f'ManipKnob{i}', [(0.001, -2), (3.2, -2), (3.4, -1.6), (3.4, 1.6), (3.2, 2), (0.001, 2)], 32, False)
    kn.location = (x, 0, 3.0); kn.rotation_euler = (math.radians(90), 0, 0); kn.parent = TW
    setmat(kn, mat(f'Knurl{i}', (0.05, 0.05, 0.06), 0.4, 0.9))
carr = mesh_obj('ManipCarriage', [(100, -6, -5), (150, -6, -5), (150, 6, -5), (100, 6, -5),
                                  (100, -6, 5), (150, -6, 5), (150, 6, 5), (100, 6, 5)],
                [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], False)
bv = carr.modifiers.new('bev', 'BEVEL'); bv.width = 1.0; bv.segments = 3; setmat(carr, anod); carr.parent = TW
LOGO_M = logo_plane('LogoManip', 40, 17.1, (125, -6.05, 0), (math.radians(0), 0, 0))
LOGO_M.parent = TW
TW_PARTS = [TW, BL_A, BL_B, blk, rod, carr, LOGO_M] + [o for o in bpy.data.objects if o.name.startswith('ManipKnob')]

# ---------------------------------------------------------------- needle + syringe on the print head
NEED_L = 22.0; NR_O, NR_I = 0.17, 0.085
needle = lathe('Needle', [(NR_O, 0), (NR_O, -NEED_L + 0.03), (NR_O - 0.02, -NEED_L), (NR_I + 0.01, -NEED_L), (NR_I, -NEED_L + 0.02), (NR_I, 0)], 48)
setmat(needle, steel)
hub = lathe('NeedleHub', [(0.001, 9), (2.3, 9), (2.3, 7.5), (1.9, 7.2), (1.3, 3.0), (0.6, 1.2), (0.32, 0.0), (0.001, 0.0)], 6 * 6, False)
setmat(hub, mat('HubPlastic', (1.0, 0.15, 0.55), 0.2, 0.0, **{'Transmission Weight': 0.5, 'IOR': 1.45}))
BARREL_L = 95.0; BR_O, BR_I = 6.5, 5.8
barrel = lathe('SyringeBarrel', [(1.0, 9), (BR_O, 13), (BR_O, 9 + BARREL_L), (BR_O + 6, 9 + BARREL_L), (BR_O + 6, 10 + BARREL_L),
                                 (BR_I, 10 + BARREL_L), (BR_I, 13.4), (0.9, 9.6)], 64)
setmat(barrel, mat('BarrelPlastic', (0.95, 0.98, 1.0), 0.05, 0.0, **{'Transmission Weight': 1.0, 'IOR': 1.49}))
INK_B = lathe('InkBarrel', [(0.001, 13.6), (BR_I - 0.05, 13.6), (BR_I - 0.05, 75), (0.001, 75)], 48, False)
setmat(INK_B, inkm)
stopper = lathe('PlungerStopper', [(0.001, 75), (BR_I - 0.02, 75), (BR_I - 0.02, 77), (BR_I - 0.3, 77.6), (BR_I - 0.02, 78.2), (BR_I - 0.02, 81), (0.001, 81)], 48, False)
setmat(stopper, mat('Rubber', (0.04, 0.04, 0.05), 0.6))
prod = lathe('PlungerRod', [(0.001, 81), (2.2, 81), (2.2, 140), (5.5, 140), (5.5, 142), (0.001, 142)], 32, False)
setmat(prod, mat('PlungerWhite', (0.95, 0.95, 0.97), 0.3))
# clamp bracket that bolts the syringe to the print-head carriage
brk = mesh_obj('SyringeClamp', [(-9, -9, 60), (9, -9, 60), (9, 9, 60), (-9, 9, 60), (-9, -9, 72), (9, -9, 72), (9, 9, 72), (-9, 9, 72)],
               [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], False)
bv = brk.modifiers.new('bev', 'BEVEL'); bv.width = 0.8; bv.segments = 3; setmat(brk, mat('ClampRed', (0.85, 0.05, 0.04), 0.3, 0.6))
arm = mesh_obj('SyringeArm', [(-8, 9, 60), (8, 9, 60), (8, 13, 60), (-8, 13, 60), (-8, 9, 186), (8, 9, 186), (8, 13, 186), (-8, 13, 186)],
               [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], False)
bv = arm.modifiers.new('bev', 'BEVEL'); bv.width = 0.8; bv.segments = 3; setmat(arm, mat('ClampRed2', (0.85, 0.05, 0.04), 0.3, 0.6))
SYR = empty('SyringeAssembly', (0, 0, 0)); SYR.parent = HEAD
for o in (needle, hub, barrel, INK_B, stopper, prod, brk): o.parent = SYR
PLUNG = empty('Plunger', (0, 0, 0)); PLUNG.parent = SYR; stopper.parent = PLUNG; prod.parent = PLUNG
arm.parent = SYR
pusher = mesh_obj('PlungerPusher', [(-7, -7, 142), (7, -7, 142), (7, 10, 142), (-7, 10, 142), (-7, -7, 150), (7, -7, 150), (7, 10, 150), (-7, 10, 150)],
                  [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], False)
bv = pusher.modifiers.new('bev', 'BEVEL'); bv.width = 0.8; bv.segments = 3; setmat(pusher, brk.data.materials[0]); pusher.parent = PLUNG
screw = lathe('LeadScrew', [(0.001, 150), (1.6, 150), (1.6, 186), (0.001, 186)], 16, False); setmat(screw, steel); screw.parent = SYR; screw.location = (0, 4, 0)
# glue fillet ring where the tube enters the needle
glue = lathe('GlueFillet', [(NR_I * 0.6, 0.04), (NR_O + 0.025, 0.04), (NR_O * 0.8, -0.05), (RB + 0.012, -0.16), (NR_I * 0.6, -0.16)], 40)
setmat(glue, coatm); glue.parent = SYR; glue.location = (0, 0, -NEED_L)
# HEAD placement: the needle tip sits over P0. Head local z keyed; syringe hangs so the tip is at SYR origin - NEED_L
# (the printer head meshes are re-parented to HEAD, so HEAD moves the carriage too).
def needle_tip_world(head_loc): return V(head_loc[0], head_loc[1] + 46.0, head_loc[2] + SYR_Z - NEED_L)
SYR_Z = 0.0
TIP_PRINT_Z = ZS + 0.03 + (L_TUBE - 0.4)       # needle tip height while printing (tube tip just above the glass)
# HEAD location offsets (head meshes keep their imported world placement at offset 0)
SYR.location = (0, 46.0, TIP_PRINT_Z + NEED_L)     # syringe origin (needle top) in world when HEAD offset is 0
def headkey(f, dx=0.0, dy=0.0, dz=0.0):
    key(HEAD, f, loc=(dx, dy, dz))
# make the syringe arm reach the carriage (carriage bottom is ~ z 2187*PS = 328 at y ~ 46)
arm.scale = (1, 1, 1)

# ---------------------------------------------------------------- micro set pieces on the slide
# human hair lying across the slide (B03) – cuticle scales via a wave bump
HAIR_X = -13.0
hair = lathe('HumanHair', [(0.001, -12), (0.06, -12), (0.06, 12), (0.001, 12)], 32, False)
hair.rotation_euler = (math.radians(90), 0, 0); hair.location = (HAIR_X, 46.0, ZS + 0.06)
hm = mat('Hair', (0.05, 0.03, 0.02), 0.22, 0.0, **{'Coat Weight': 0.7})
nt = hm.node_tree; wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 8; wv.wave_type = 'RINGS'
wv.inputs['Distortion'].default_value = 4; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35
bp.inputs['Distance'].default_value = 0.003
nt.links.new(wv.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], nt.nodes['Principled BSDF'].inputs['Normal'])
setmat(hair, hm)
# resin droplet (B05)
DROP = V(-9.0, 38.5, ZS)
dprof = [(0.001, 1.05)]
for i in range(1, 25):
    a = (i / 24) * math.pi / 2; dprof.append((1.7 * math.sin(a), 1.05 * math.cos(a) ** 0.85))
dprof.append((0.001, 0.0))
drop = lathe('ResinDrop', dprof, 64, False); drop.location = DROP; setmat(drop, coatm)
DRIP = bpy.data.objects.new('ResinDrip', bpy.data.meshes.new('ResinDrip')); link(DRIP)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=0.045); bm.to_mesh(DRIP.data); bm.free()
for p in DRIP.data.polygons: p.use_smooth = True
setmat(DRIP, coatm)
# sand grain (B09): faceted quartz pebble
SAND = V(0.6, 46.85, ZS + 0.19)
sg = bpy.data.objects.new('SandGrain', bpy.data.meshes.new('SandGrain')); link(sg)
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=0.27)
for v in bm.verts:
    n = v.co.normalized(); v.co = n * 0.27 * (1 + 0.09 * math.sin(n.x * 2.3 + 1) + 0.07 * math.cos(n.y * 3.1 + 0.4) + 0.05 * math.sin(n.z * 4.2 + 2))
    v.co.x *= 1.15
    v.co.z *= 0.8
bm.to_mesh(sg.data); bm.free(); sg.location = SAND
setmat(sg, mat('Quartz', (0.72, 0.6, 0.42), 0.3, 0.0, **{'Transmission Weight': 0.45, 'IOR': 1.54, 'Subsurface Weight': 0.3, 'Subsurface Radius': (1, 0.8, 0.5), 'Subsurface Scale': 0.05}))
sgn = sg.data.materials[0].node_tree; vor = sgn.nodes.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 30
bp = sgn.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.9; bp.inputs['Distance'].default_value = 0.02
sgn.links.new(vor.outputs['Distance'], bp.inputs['Height']); sgn.links.new(bp.outputs['Normal'], sgn.nodes['Principled BSDF'].inputs['Normal'])
for p in sg.data.polygons: p.use_smooth = True
# printed lines (B09) as bevelled curves revealed with bevel_factor_end (keyed, follows retimes)
def line(name, a, b):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(1)
    sp.points[0].co = (*a, 1); sp.points[1].co = (*b, 1); cu.bevel_depth = 0.014; cu.bevel_resolution = 3
    cu.use_fill_caps = True
    o = link(bpy.data.objects.new(name, cu)); o.data.materials.append(inkm); return o
LINE_Y = (46.15, 46.42)
LX0, LX1 = -2.2, 2.2
LN1 = line('PrintLine1', (LX0, LINE_Y[0], ZS + 0.014), (LX1, LINE_Y[0], ZS + 0.014))
LN2 = line('PrintLine2', (LX1, LINE_Y[1], ZS + 0.014), (LX0, LINE_Y[1], ZS + 0.014))
# lattice towers (B10): struts revealed by height with a keyed GN threshold
def lattice_tower(name, c, h=0.5, w=0.16, layers=10, rad=0.0085):
    bm = bmesh.new()
    pts = []
    for k in range(layers + 1):
        z = h * k / layers; rot = (k % 2) * math.pi / 4
        ring = [V(c.x + w / 2 * math.cos(rot + j * math.pi / 2) * 1.414, c.y + w / 2 * math.sin(rot + j * math.pi / 2) * 1.414, z) for j in range(4)]
        pts.append(ring)
    def strut(p, q):
        d = q - p; L = d.length
        if L < 1e-6: return
        m = Matrix.Translation((p + q) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=rad, radius2=rad, depth=L, matrix=m)
    for k in range(layers + 1):
        for j in range(4): strut(pts[k][j], pts[k][(j + 1) % 4])
        if k < layers:
            for j in range(4): strut(pts[k][j], pts[k + 1][j]); strut(pts[k][j], pts[k + 1][(j + 1) % 4])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.location = (0, 0, ZS); o.data.materials.append(inkm)
    for p in me.polygons: p.use_smooth = True
    return o
TWR = [V(2.9, 45.2, 0), V(3.35, 45.6, 0)]
towers = [lattice_tower(f'LatticeTower{i}', c, h) for i, (c, h) in enumerate(zip(TWR, (0.5, 0.42)))]
# GN reveal: delete geometry above a keyed height (Reveal input)
def reveal_gn():
    ng = bpy.data.node_groups.new('RevealZ', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Reveal', in_out='INPUT', socket_type='NodeSocketFloat')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    n = ng.nodes; i = n.new('NodeGroupInput'); o = n.new('NodeGroupOutput'); pos = n.new('GeometryNodeInputPosition')
    sep = n.new('ShaderNodeSeparateXYZ'); cmp = n.new('FunctionNodeCompare'); cmp.data_type = 'FLOAT'; cmp.operation = 'GREATER_THAN'
    dl = n.new('GeometryNodeDeleteGeometry'); dl.domain = 'FACE'
    ng.links.new(pos.outputs[0], sep.inputs[0]); ng.links.new(sep.outputs['Z'], cmp.inputs[0]); ng.links.new(i.outputs['Reveal'], cmp.inputs[1])
    ng.links.new(i.outputs['Geometry'], dl.inputs['Geometry']); ng.links.new(cmp.outputs[0], dl.inputs['Selection'])
    ng.links.new(dl.outputs[0], o.inputs[0]); return ng
RNG = reveal_gn()
for t in towers:
    md = t.modifiers.new('Reveal', 'NODES'); md.node_group = RNG
sock = RNG.interface.items_tree['Reveal'].identifier
def tower_reveal(t, f, v):
    getattr(t.modifiers['Reveal'].properties.inputs, sock).value = v
    t.keyframe_insert(f'modifiers["Reveal"].properties.inputs.{sock}.value', frame=f)
# "normal printer" part: orange PLA wall with 0.4 mm layer lines (each line taller than our whole tower)
NP_X0 = 4.0
bm = bmesh.new()
for k in range(0):
    z = 0.16 + 0.3 * k
    m = Matrix.Translation((NP_X0 + 4.0, 45.6, z)) @ Matrix.Rotation(math.radians(90), 4, 'Y') @ Matrix.Diagonal((0.55, 1.0, 1.0, 1.0))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.24, radius2=0.24, depth=8.0, matrix=m)
    m2 = Matrix.Translation((NP_X0 + 4.0, 47.2, z)) @ Matrix.Rotation(math.radians(90), 4, 'Y') @ Matrix.Diagonal((0.55, 1.0, 1.0, 1.0))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.24, radius2=0.24, depth=8.0, matrix=m2)
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((NP_X0 + 4.0, 46.4, z)) @ Matrix.Diagonal((8.0, 1.5, 0.3, 1.0)))
for k in range(12):
    z = 0.16 + 0.3 * k
    for yy in (45.6, 46.08, 46.56, 47.04):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((NP_X0 + 4.0, yy, z)) @ Matrix.Diagonal((8.0, 0.5, 0.31, 1.0)))
me = bpy.data.meshes.new('NormalPrint'); bm.to_mesh(me); bm.free()
NPRINT = link(bpy.data.objects.new('NormalPrint', me)); NPRINT.location = (0, 0, ZS); recalc(NPRINT)
for p in me.polygons: p.use_smooth = True
NPRINT.scale = (1, 1, 1)
bv = NPRINT.modifiers.new('bev', 'BEVEL'); bv.width = 0.13; bv.segments = 4; bv.limit_method = 'NONE'
setmat(NPRINT, mat('PLAOrange', (1.0, 0.32, 0.02), 0.35, 0.0, **{'Subsurface Weight': 0.3, 'Subsurface Scale': 0.2, 'Subsurface Radius': (1, 0.4, 0.1)}))
# ink bead at the tube tip (B09) – parented to the tube, scaled up when ink arrives
BEAD = bpy.data.objects.new('InkBead', bpy.data.meshes.new('InkBead')); link(BEAD)
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=0.02); bm.to_mesh(BEAD.data); bm.free()
for p in BEAD.data.polygons: p.use_smooth = True
setmat(BEAD, inkm); BEAD.parent = TUBE; BEAD.location = (0, 0, -L_TUBE - 0.008)

# ---------------------------------------------------------------- mosquitoes: our procedural stylized Aedes (mosquito.py)
sys.path.insert(0, HERE)
import mosquito as MQ
def make_mosquito(tag):
    col = bpy.data.collections.new('Mosquito' + tag); sc.collection.children.link(col)
    root, parts = MQ.build(tag, col)
    return root, parts, col
M_LIVE, P_LIVE, COL_LIVE = make_mosquito('Live')
M_SPEC, P_SPEC, COL_SPEC = make_mosquito('Spec')
PROB_BASE_L = MQ.PROB_BASE; PROB_TIP_L = MQ.PROB_TIP
FEET_Z = MQ.FEET_Z
# specimen: standing on the slide, facing +x
SPEC_POS = V(-22.0, 48.0, ZS + FEET_Z)
M_SPEC.location = SPEC_POS; M_SPEC.rotation_euler = (0, 0, math.radians(-90))
P_SPEC['proboscis'].hide_render = P_SPEC['proboscis'].hide_viewport = True   # replaced by the real hollow tube
bpy.context.view_layer.update()
Rspec = M_SPEC.matrix_world.to_3x3().normalized()
PB_W = SPEC_POS + Rspec @ PROB_BASE_L; PT_W = SPEC_POS + Rspec @ PROB_TIP_L
AX = (PT_W - PB_W).normalized()
print('SPEC proboscis base', PB_W, 'tip', PT_W)

# ---------------------------------------------------------------- skin set for the opening bite (beside the printer, hidden after B01)
SKIN = bpy.data.collections.new('SkinSet'); sc.collection.children.link(SKIN)
SK_C = V(-150.0, 46.0, 80.0); SK_R = 40.0
bm = bmesh.new()
nu, nv = 160, 120
verts = []
for i in range(nu + 1):
    a = math.radians(lerp(40, 140, i / nu))
    row = []
    for j in range(nv + 1):
        y = lerp(-40, 40, j / nv)
        row.append(bm.verts.new((SK_C.x + SK_R * math.cos(a), SK_C.y + y, SK_C.z + SK_R * math.sin(a))))
    verts.append(row)
for i in range(nu):
    for j in range(nv):
        bm.faces.new((verts[i][j], verts[i][j + 1], verts[i + 1][j + 1], verts[i + 1][j]))
me = bpy.data.meshes.new('Skin'); bm.to_mesh(me); bm.free()
SKIN_O = link(bpy.data.objects.new('Skin', me), SKIN)
for p in me.polygons: p.use_smooth = True
sub = SKIN_O.modifiers.new('sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 2
skm = bpy.data.materials.new('SkinSSS'); skm.use_nodes = True; nt = skm.node_tree; b = nt.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (0.8, 0.44, 0.32, 1); b.inputs['Subsurface Weight'].default_value = 1.0
b.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.18); b.inputs['Subsurface Scale'].default_value = 0.6
b.inputs['Roughness'].default_value = 0.42; b.inputs['Specular IOR Level'].default_value = 0.55; b.inputs['Coat Weight'].default_value = 0.15
b.inputs['Coat Roughness'].default_value = 0.25
vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 2.2; vo.feature = 'F1'
vo2 = nt.nodes.new('ShaderNodeTexVoronoi'); vo2.inputs['Scale'].default_value = 0.6; vo2.feature = 'DISTANCE_TO_EDGE'
cr = nt.nodes.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = 0.0; cr.inputs['From Max'].default_value = 0.18
cr2 = nt.nodes.new('ShaderNodeMapRange'); cr2.inputs['From Min'].default_value = 0.0; cr2.inputs['From Max'].default_value = 0.05
mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MINIMUM'
bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.0; bp.inputs['Distance'].default_value = 0.15
tck = nt.nodes.new('ShaderNodeTexCoord'); vo.inputs['Scale'].default_value = 3.0; vo2.inputs['Scale'].default_value = 0.9
for n_ in (vo, vo2): nt.links.new(tck.outputs['Object'], n_.inputs['Vector'])
nt.links.new(vo.outputs['Distance'], cr.inputs['Value']); nt.links.new(vo2.outputs['Distance'], cr2.inputs['Value'])
nt.links.new(cr.outputs[0], mx.inputs[0]); nt.links.new(cr2.outputs[0], mx.inputs[1]); nt.links.new(mx.outputs[0], bp.inputs['Height'])
nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
rn = nt.nodes.new('ShaderNodeTexNoise'); rn.inputs['Scale'].default_value = 0.4; rmr = nt.nodes.new('ShaderNodeMapRange')
rmr.inputs['To Min'].default_value = 0.3; rmr.inputs['To Max'].default_value = 0.55
nt.links.new(rn.outputs['Fac'], rmr.inputs['Value']); nt.links.new(tck.outputs['Object'], rn.inputs['Vector']); nt.links.new(rmr.outputs[0], b.inputs['Roughness'])
setmat(SKIN_O, skm)
# dimple where the proboscis enters (GN, keyed depth)
def dimple_gn():
    ng = bpy.data.node_groups.new('Dimple', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Depth', in_out='INPUT', socket_type='NodeSocketFloat')
    ng.interface.new_socket('Target', in_out='INPUT', socket_type='NodeSocketObject')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    n = ng.nodes; gi = n.new('NodeGroupInput'); go = n.new('NodeGroupOutput')
    oi = n.new('GeometryNodeObjectInfo'); oi.transform_space = 'RELATIVE'
    pos = n.new('GeometryNodeInputPosition'); nor = n.new('GeometryNodeInputNormal')
    dist = n.new('ShaderNodeVectorMath'); dist.operation = 'DISTANCE'
    sq = n.new('ShaderNodeMath'); sq.operation = 'DIVIDE'; sq.inputs[1].default_value = 0.45
    pw = n.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.0
    ng_ = n.new('ShaderNodeMath'); ng_.operation = 'MULTIPLY'; ng_.inputs[1].default_value = -1.0
    ex = n.new('ShaderNodeMath'); ex.operation = 'EXPONENT'
    mul = n.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    neg = n.new('ShaderNodeMath'); neg.operation = 'MULTIPLY'; neg.inputs[1].default_value = -1.0
    sc_ = n.new('ShaderNodeVectorMath'); sc_.operation = 'SCALE'
    sp = n.new('GeometryNodeSetPosition')
    L = ng.links.new
    oi.inputs['Object'].default_value = DIMPLE; L(pos.outputs[0], dist.inputs[0]); L(oi.outputs['Location'], dist.inputs[1])
    L(dist.outputs['Value'], sq.inputs[0]); L(sq.outputs[0], pw.inputs[0]); L(pw.outputs[0], ng_.inputs[0]); L(ng_.outputs[0], ex.inputs[0])
    L(ex.outputs[0], mul.inputs[0]); L(gi.outputs['Depth'], mul.inputs[1]); L(mul.outputs[0], neg.inputs[0])
    L(nor.outputs[0], sc_.inputs[0]); L(neg.outputs[0], sc_.inputs['Scale'])
    L(gi.outputs['Geometry'], sp.inputs['Geometry']); L(sc_.outputs[0], sp.inputs['Offset']); L(sp.outputs[0], go.inputs[0])
    return ng
SKIN_TOP = V(SK_C.x, SK_C.y, SK_C.z + SK_R)
LIVE_ON_SKIN = V(SKIN_TOP.x - 1.2, SKIN_TOP.y, SKIN_TOP.z + FEET_Z)
DIMPLE = empty('DimpleTarget', (0, 0, 0), SKIN)
DIMPLE.location = LIVE_ON_SKIN + V(PROB_TIP_L.y, 0, PROB_TIP_L.z) + V(0.05, 0, -0.08)
DIMPLE.location.z = SKIN_TOP.z
DNG = dimple_gn()
md = SKIN_O.modifiers.new('Dimple', 'NODES'); md.node_group = DNG
ids = {it.name: it.identifier for it in DNG.interface.items_tree if it.item_type == 'SOCKET' and it.in_out == 'INPUT'}
def dimple(f, d):
    getattr(md.properties.inputs, ids['Depth']).value = d
    SKIN_O.keyframe_insert(f'modifiers["Dimple"].properties.inputs.{ids["Depth"]}.value', frame=f)
# fine vellus hairs on the skin
bm = bmesh.new()
for k in range(700):
    a = math.radians(random.uniform(55, 125)); y = random.uniform(-30, 30)
    base = V(SK_C.x + SK_R * math.cos(a), SK_C.y + y, SK_C.z + SK_R * math.sin(a))
    if (base - DIMPLE.location).length < 2.2: continue
    nrm = (base - V(SK_C.x, base.y, SK_C.z)).normalized()
    lean = V(random.uniform(-1, 1), random.uniform(0.3, 1.0), 0).normalized()
    Lh = random.uniform(1.2, 3.2); rr = random.uniform(0.012, 0.022); segs = 6; ring = []
    for s in range(segs + 1):
        t = s / segs; p = base + nrm * (Lh * t) + lean * (Lh * 0.55 * t * t)
        rad = rr * (1 - 0.85 * t)
        ring.append([bm.verts.new(p + V(rad * math.cos(q * 2 * math.pi / 5), rad * math.sin(q * 2 * math.pi / 5), 0)) for q in range(5)])
    for s in range(segs):
        for q in range(5):
            bm.faces.new((ring[s][q], ring[s][(q + 1) % 5], ring[s + 1][(q + 1) % 5], ring[s + 1][q]))
me = bpy.data.meshes.new('SkinHairs'); bm.to_mesh(me); bm.free()
SKH = link(bpy.data.objects.new('SkinHairs', me), SKIN)
for p in me.polygons: p.use_smooth = True
setmat(SKH, mat('VellusHair', (0.35, 0.22, 0.12), 0.35, 0.0, **{'Transmission Weight': 0.3}))

# ---------------------------------------------------------------- microscope objective turret over the specimen (B01–B05)
MS = bpy.data.collections.new('Microscope'); sc.collection.children.link(MS)
MSC = 0.78
ms_root, ms_objs = import_glb(os.path.join(ASSETS, 'microscope.glb'), MS, MSC)
# objective lens_5 centre in model space (0,-14.6,122.4); place it 16 mm above the specimen
ms_root.location = V(SPEC_POS.x + 1.6, SPEC_POS.y + 14.6 * MSC, ZS + 34.0 - 122.4 * MSC)
LOWER = [o for o in ms_objs if o.type == 'MESH']
bpy.context.view_layer.update()
ms_low = []
for o in LOWER:
    zmax = max((o.matrix_world @ Vector(v)).z for v in o.bound_box)
    if zmax < ZS + 2.0: ms_low.append(o)      # stage, base and condenser would sit inside the printer bed: hide them here
for o in ms_low: o.hide_render = o.hide_viewport = True
# glowing ring light under the objective (motivated key for the light shaft)
SPOT = bpy.data.lights.new('ObjectiveLight', 'SPOT'); SPOT.energy = 0; SPOT.spot_size = math.radians(28); SPOT.spot_blend = 0.6
SPOT.color = (1.0, 0.92, 0.8); SPOT.shadow_soft_size = 1.5
spot_o = link(bpy.data.objects.new('ObjectiveLight', SPOT)); spot_o.location = V(SPEC_POS.x + 1.6, SPEC_POS.y, ZS + 17.0)
# volumetric dust box around the micro set (keyed density so it only costs time in B02–B05)
volb = mesh_obj('DustVolume', [(-45, 30, ZS), (25, 30, ZS), (25, 62, ZS), (-45, 62, ZS), (-45, 30, ZS + 40), (25, 30, ZS + 40), (25, 62, ZS + 40), (-45, 62, ZS + 40)],
                [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], False)
vm = bpy.data.materials.new('Dust'); vm.use_nodes = True; nt = vm.node_tree
nt.nodes.remove(nt.nodes['Principled BSDF']); vs = nt.nodes.new('ShaderNodeVolumeScatter'); vs.inputs['Density'].default_value = 0.0
vs.inputs['Anisotropy'].default_value = 0.6
nt.links.new(vs.outputs[0], nt.nodes['Material Output'].inputs['Volume']); setmat(volb, vm)
DUST = vs
# UV curing lamp flash (B05)
UVL = bpy.data.lights.new('UVFlash', 'POINT'); UVL.energy = 0; UVL.color = (0.55, 0.2, 1.0); UVL.shadow_soft_size = 2
uv_o = link(bpy.data.objects.new('UVFlash', UVL)); uv_o.location = DROP + V(-3, -4, 6)

# ================================================================= ANIMATION
B = {b[0]: (b[1], b[2]) for b in BEATS}
def Q(x_axis, z_axis):
    """Quaternion for a frame with given local X and local Z directions (world)."""
    z = z_axis.normalized(); x = (x_axis - z * x_axis.dot(z)).normalized(); y = z.cross(x)
    return Matrix((x, y, z)).transposed().to_quaternion()

# --- tweezers path. TW local: blades along +X (back), separate in Y; tube axis = TW local Z (base +Z → tip -Z).
GRIP_OFF = V(0.18, 0, 0)       # tube axis passes 0.18 mm behind the blade tips
GRIP_S = L_TUBE * 0.42         # grip distance from the tube base
def tw_pose_for_tube(base, axis_dir, back_dir):
    """Tweezer tip location/rotation so the tube (base, base→tip direction) is held at GRIP_S."""
    q = Q(back_dir, -axis_dir)
    grip = base + axis_dir.normalized() * GRIP_S
    loc = grip - q.to_matrix() @ GRIP_OFF
    return loc, q
BACK0 = V(0.5, 0.45, 0.74).normalized()          # tweezers come in from the front-top (camera side kept clear)
def tw(f, base, axis, back=BACK0):
    loc, q = tw_pose_for_tube(base, axis, back); key(TW, f, loc=loc, quat=q)
up = V(0, 0, 1); ex = V(1, 0, 0)
# B01: approach the specimen proboscis, grip, slide it out along its axis
b1s, b1e = B['B01']
far = PB_W + V(6, -9, 12)
tw(1, far, AX); tw(b1s + 120, far, AX)
tw(b1s + 152, PB_W + AX * 0.0 + V(0, -0.0, 0.0) + V(0.0, -0.3, 0.45), AX)
tw(b1s + 160, PB_W, AX)                                # closed on the proboscis
tw(b1s + 196, PB_W + AX * 1.4, AX)                     # slid out of the head along its own axis
tw(b1e, PB_W + AX * 2.2 + V(0, 0, 0.9), AX)
tw_open(1, 0.7); tw_open(b1s + 152, 0.7); tw_open(b1s + 160, 0.065)
# B02: lift into the light shaft and turn horizontal (base toward -x)
b2s, b2e = B['B02']
H_BASE = V(HAIR_X - 4.0, 46.0 - 0.35, ZS + 2.6)
tw(b2s + 40, PB_W + AX * 2.4 + V(1.0, 0, 3.5), (AX + ex).normalized(), BACK0)
tw(b2s + 100, H_BASE + V(0, 0, 1.0), ex, V(0.3, 0.6, 0.74))
tw(b2e, H_BASE, ex, V(0.3, 0.6, 0.74))
# B03: hold still for the fly-through, then lower beside the hair
b3s, b3e = B['B03']
tw(b3s + 168, H_BASE, ex, V(0.3, 0.6, 0.74))
TUBE_NEAR_HAIR = V(HAIR_X - L_TUBE - 0.25, 46.0 - 0.25, ZS + 0.16)
tw(b3s + 190, TUBE_NEAR_HAIR + V(0, 0, 0.25), ex, V(0.3, 0.6, 0.74))
tw(b3e, TUBE_NEAR_HAIR, ex, V(0.3, 0.6, 0.74))
# B04: vertical over clean glass; touch, buckle, wobble, press harder
b4s, b4e = B['B04']
FR = V(-6.0, 44.0, ZS)
down = V(0, 0, -1); BACKV = V(0.25, 1.0, 0.0).normalized()   # prongs open left/right of the tube as seen from the camera
tw(b4s + 55, FR + V(0, 0, L_TUBE + 0.6), down, BACKV)
tw(b4s + 85, FR + V(0, 0, L_TUBE + 0.25), down, BACKV)
tw(b4s + 105, FR + V(0, 0, L_TUBE - 0.02), down, BACKV)     # tip touches
tw(b4s + 135, FR + V(0, 0, L_TUBE - 0.35), down, BACKV)     # pushes: buckles
tw(b4s + 160, FR + V(0, 0, L_TUBE + 0.3), down, BACKV)      # lifts: springs back
tw(b4s + 215, FR + V(0, 0, L_TUBE + 0.3), down, BACKV)
tw(b4s + 240, FR + V(0, 0, L_TUBE - 0.02), down, BACKV)
tw(b4s + 290, FR + V(0, 0, L_TUBE - 0.55), down, BACKV)     # harder press: kinks
tw(b4e, FR + V(0, 0, L_TUBE + 0.4), down, BACKV)
bend_fc = []
def bend(f, ang):
    for o in (TUBE, INK_T):
        o.modifiers['Buckle'].angle = math.radians(ang); o.keyframe_insert('modifiers["Buckle"].angle', frame=f)
bend(1, 0); bend(b4s + 105, 0); bend(b4s + 135, 58); bend(b4s + 150, 40); bend(b4s + 160, -22); bend(b4s + 172, 14)
bend(b4s + 184, -8); bend(b4s + 196, 4); bend(b4s + 208, 0); bend(b4s + 240, 0); bend(b4s + 290, 95); bend(b4s + 320, 60); bend(b4e - 10, 10); bend(b4e, 0)
# B05: over the resin drop, dip, the coat climbs, withdraw, drip, UV cure straightens it
b5s, b5e = B['B05']
DTOP = DROP + V(0, 0, 1.05)
tw(b5s + 40, DTOP + V(0, 0, L_TUBE + 1.0), down, BACKV)
tw(b5s + 75, DTOP + V(0, 0, L_TUBE - 0.95), down, BACKV)    # tip 0.95 deep
tw(b5s + 125, DTOP + V(0, 0, L_TUBE - 0.95), down, BACKV)
tw(b5s + 165, DTOP + V(0, 0, L_TUBE + 0.9), down, BACKV)
tw(b5e, DTOP + V(-1.0, 0, L_TUBE + 2.2), down, BACKV)
bend(b5s + 20, 0)
key(COAT, 1, sca=(1, 1, 0.0001)); key(COAT, b5s + 72, sca=(1, 1, 0.0001)); key(COAT, b5s + 125, sca=(1, 1, 1.0))
key(DRIP, 1, loc=DTOP + V(0, 0, 0.3), sca=(0.0001,) * 3)
DRIP_T0 = b5s + 165
vis(DRIP, 1, False)
key(DRIP, DRIP_T0, loc=DTOP + V(0, 0, 0.9 - 0.04), sca=(0.0001,) * 3)
key(DRIP, DRIP_T0 + 12, loc=DTOP + V(0, 0, 0.75), sca=(1, 1, 1.5))
key(DRIP, DRIP_T0 + 24, loc=DTOP + V(0, 0, -0.02), sca=(1.2, 1.2, 0.6))
key(DRIP, DRIP_T0 + 32, loc=DTOP + V(0, 0, -0.06), sca=(0.0001,) * 3)
kd = drop.data.shape_keys
key(drop, 1, sca=(1, 1, 1)); key(drop, b5s + 70, sca=(1, 1, 1)); key(drop, b5s + 85, sca=(1.03, 1.03, 0.94)); key(drop, b5s + 170, sca=(1, 1, 0.97))
def uv(f, e, em):
    UVL.energy = e; UVL.keyframe_insert('energy', frame=f)
    cb_.inputs['Emission Strength'].default_value = em; cb_.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
uv(1, 0, 0); uv(b5s + 170, 0, 0); uv(b5s + 178, 1.6e4, 0.5); uv(b5s + 200, 1.0e4, 0.35); uv(b5s + 218, 0, 0)
LAMP_P = DTOP + V(-1.9, 1.2, 3.6)
uvlamp = lathe('UVLamp', [(0.001, 0), (0.55, 0), (0.6, 0.1), (0.6, 1.6), (0.25, 1.9), (0.25, 4.0), (0.001, 4.0)], 32, False)
uvlamp.location = LAMP_P
uvlamp.rotation_euler = (DTOP + V(0, 0, 2.6) - LAMP_P).to_track_quat('-Z', 'Y').to_euler()
setmat(uvlamp, mat('LampBody', (0.05, 0.05, 0.06), 0.35, 0.6))
lens = lathe('UVLampLens', [(0.001, -0.02), (0.5, -0.02), (0.5, 0.03), (0.001, 0.03)], 32, False)
lensm = mat('UVLens', (0.5, 0.3, 1.0), 0.1); lb = lensm.node_tree.nodes['Principled BSDF']
lb.inputs['Emission Color'].default_value = (0.55, 0.15, 1.0, 1)
for f_, e_ in ((1, 0.3), (b5s + 170, 0.3), (b5s + 178, 30.0), (b5s + 200, 20.0), (b5s + 218, 0.3)):
    lb.inputs['Emission Strength'].default_value = e_; lb.inputs['Emission Strength'].keyframe_insert('default_value', frame=f_)
setmat(lens, lensm); lens.parent = uvlamp
uv_o.location = LAMP_P + (DTOP + V(0, 0, 2.6) - LAMP_P).normalized() * 0.3
for o_ in (uvlamp, lens): vis(o_, 1, False); vis(o_, b5s + 60, True); vis(o_, b5e + 4, False)
# B06: feed the tube base into the needle bore, glue bead, release, retract
b6s, b6e = B['B06']
HEAD_UP = 5.0                                     # head raised during the attach
NT_ATTACH = V(0, 46.0, TIP_PRINT_Z + HEAD_UP)      # needle tip world during B06
INS = 0.4
tw(b6s + 50, NT_ATTACH + V(0, 0, -1.8), down, BACKV)
tw(b6s + 90, NT_ATTACH + V(0, 0, -0.3), down, BACKV)
tw(b6s + 115, NT_ATTACH + V(0, 0, INS), down, BACKV)        # base 0.4 mm inside the needle bore
tw(b6s + 128, NT_ATTACH + V(0, 0, INS), down, BACKV)
tw_open(b6s + 128, 0.065); tw_open(b6s + 140, 0.8)
tw(b6s + 150, NT_ATTACH + V(0, 0, INS) + BACKV * 0.4, down, BACKV)
tw(b6e, NT_ATTACH + V(0, 0, INS) + BACKV * 12 + V(0, 0, 8), down, BACKV)
key(glue, 1, sca=(0.0001,) * 3); key(glue, b6s + 100, sca=(0.0001,) * 3); key(glue, b6s + 112, sca=(0.35, 0.35, 0.35)); key(glue, b6s + 135, sca=(1, 1, 1))
for o in TW_PARTS: vis(o, 1, True)
for o in TW_PARTS: vis(o, b6e + 1, False)
# print head: raised for the attach, lowered for printing, then the print paths
headkey(1, 0, 0, HEAD_UP); headkey(b6e, 0, 0, HEAD_UP)
b7s, b7e = B['B07']; b8s, b8e = B['B08']; b9s, b9e = B['B09']; b10s, b10e = B['B10']; b11s, b11e = B['B11']; b12s, b12e = B['B12']
headkey(b7s + 60, 0, 0, HEAD_UP); headkey(b7s + 110, -6, 0, HEAD_UP + 2)      # the head jogs as the machine comes alive
headkey(b7e, 0, 0, HEAD_UP + 1); headkey(b8s + 120, 0, 0, 0.0)
headkey(b9s + 5, 0, 0, 0.0); headkey(b9s + 30, LX0, LINE_Y[0] - 46.0, 0.0)
headkey(b9s + 140, LX1, LINE_Y[0] - 46.0, 0.0); headkey(b9s + 160, LX1, LINE_Y[1] - 46.0, 0.0)
headkey(b9e - 5, LX0, LINE_Y[1] - 46.0, 0.0)
# B10: the tower grows under the tip (zigzag)
T0 = TWR[0]; TH = 0.5
headkey(b10s + 25, T0.x, T0.y - 46.0, 0.02)
n_z = 16
for k in range(n_z + 1):
    f = b10s + 30 + k * 9; t = k / n_z
    dx = 0.06 * math.cos(k * math.pi / 2); dy = 0.06 * math.sin(k * math.pi / 2)
    headkey(f, T0.x + dx, T0.y - 46.0 + dy, TH * t + 0.02)
T1 = TWR[1]; TH1 = 0.42
headkey(b10s + 178, T0.x, T0.y - 46.0, TH + 0.12)
headkey(b10s + 188, T1.x, T1.y - 46.0, TH1 * 0 + 0.12)
headkey(b10s + 194, T1.x, T1.y - 46.0, 0.02)
for k in range(n_z + 1):
    f = b10s + 196 + k * 5; t = k / n_z
    dx = 0.06 * math.cos(k * math.pi / 2); dy = 0.06 * math.sin(k * math.pi / 2)
    headkey(f, T1.x + dx, T1.y - 46.0 + dy, TH1 * t + 0.02)
headkey(b10e, T1.x + 0.3, T1.y - 46.0, TH1 + 0.4)
headkey(b11s + 120, -1.0, 0.0, 0.25); headkey(b12s + 10, -1.0, 0.0, 0.25); headkey(b12s + 100, 1.5, 0.0, 0.25); headkey(b12e, -1.0, 0.0, 0.25)
for f, v in ((1, -1.0), (b10s + 29, -1.0), (b10s + 30, 0.0), (b10s + 30 + n_z * 9, TH)): tower_reveal(towers[0], f, v)
for f, v in ((1, -1.0), (b10s + 195, -1.0), (b10s + 196, 0.0), (b10s + 196 + n_z * 5, TH1)): tower_reveal(towers[1], f, v)
for t_ in towers:
    for fc in all_fcurves(t_):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
# printed lines
LN1.data.bevel_factor_end = 0; LN1.data.keyframe_insert('bevel_factor_end', frame=1); LN1.data.keyframe_insert('bevel_factor_end', frame=b9s + 30)
LN1.data.bevel_factor_end = 1; LN1.data.keyframe_insert('bevel_factor_end', frame=b9s + 140)
LN2.data.bevel_factor_end = 0; LN2.data.keyframe_insert('bevel_factor_end', frame=1); LN2.data.keyframe_insert('bevel_factor_end', frame=b9s + 160)
LN2.data.bevel_factor_end = 1; LN2.data.keyframe_insert('bevel_factor_end', frame=b9e - 5)
for o in (LN1.data, LN2.data):
    for fc in all_fcurves(o):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
# plunger pushes (B08) and the ink fills the tube
key(PLUNG, 1, loc=(0, 0, 0)); key(PLUNG, b8s + 10, loc=(0, 0, 0)); key(PLUNG, b8s + 150, loc=(0, 0, -3.0)); key(PLUNG, FEND, loc=(0, 0, -6.0))
key(INK_T, 1, sca=(1, 1, 0.0001)); key(INK_T, b8s + 110, sca=(1, 1, 0.0001)); key(INK_T, b8e - 10, sca=(1, 1, 1))
vis(INK_T, 1, False); vis(INK_T, b8s + 100, True)
vis(COAT, 1, False); vis(COAT, B['B05'][0] + 72, True)
vis(NPRINT, 1, False); vis(NPRINT, b10s + 60, True)
key(BEAD, 1, sca=(0.0001,) * 3); key(BEAD, b8e - 12, sca=(0.0001,) * 3); key(BEAD, b9s + 25, sca=(1, 1, 1))
# ---------------------------------------------------------------- tube transform: baked from the tweezers, then the needle
set_interp(TW, 'BEZIER'); set_interp(HEAD, 'BEZIER')
for fc in all_fcurves(HEAD):
    for kp in fc.keyframe_points:
        if b9s + 30 <= kp.co[0] < b9e - 5: kp.interpolation = 'LINEAR'
def eval_obj(o, f):
    loc = Vector(o.location); quat = Quaternion(o.rotation_quaternion) if o.rotation_mode == 'QUATERNION' else o.rotation_euler.to_quaternion()
    for fc in all_fcurves(o):
        if fc.data_path == 'location': loc[fc.array_index] = fc.evaluate(f)
        elif fc.data_path == 'rotation_quaternion': quat[fc.array_index] = fc.evaluate(f)
    quat.normalize(); return Matrix.Translation(loc) @ quat.to_matrix().to_4x4()
REL_TW = Matrix.Translation(GRIP_OFF) @ Matrix.Translation(V(0, 0, GRIP_S))     # tube base in TW space
T_GRIP = b1s + 160; T_REL = b6s + 128
TUBE.rotation_mode = 'QUATERNION'
spec_m = Matrix.Translation(PB_W) @ Q(V(1, 0, 0).cross(AX).cross(AX) * -1 if False else V(0, 1, 0).cross(AX), -AX).to_matrix().to_4x4()
TW_REL_M = eval_obj(TW, T_REL); TUBE_AT_REL = TW_REL_M @ REL_TW
def head_world(f):
    loc = Vector((0, 0, 0))
    for fc in all_fcurves(HEAD):
        if fc.data_path == 'location': loc[fc.array_index] = fc.evaluate(f)
    return Matrix.Translation(loc)
REL_HEAD = head_world(T_REL).inverted() @ TUBE_AT_REL
for f in range(1, FEND + 1):
    if f < T_GRIP: m = spec_m
    elif f < T_REL: m = eval_obj(TW, f) @ REL_TW
    else: m = head_world(f) @ REL_HEAD
    if f in (1, T_GRIP - 1) or (T_GRIP <= f) :
        lo, qu, _ = m.decompose()
        TUBE.location = lo; TUBE.rotation_quaternion = qu
        TUBE.keyframe_insert('location', frame=f); TUBE.keyframe_insert('rotation_quaternion', frame=f)
for fc in all_fcurves(TUBE):
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
print('tube at grip', spec_m.translation, (eval_obj(TW, T_GRIP) @ REL_TW).translation)

# ---------------------------------------------------------------- live mosquito: the bite (B01), hidden, then lands beside the nozzle (B11)
def wings_flap(parts, f0, f1): MQ.wings_flap(parts, f0, f1)
def wings_rest(parts, f): MQ.wings_rest(parts, f)
def antennae(parts, f0, f1, amp=0.08, step=18):
    for f in range(f0, f1, step):
        for side, sg in (('antL', 1), ('antR', -1)):
            o = parts[side]; o.rotation_euler = (amp * math.sin(f * 0.3), 0, sg * amp * math.cos(f * 0.2)); o.keyframe_insert('rotation_euler', frame=f)
# bite: pitched nose-down around the feet so the proboscis sinks 0.4 mm into the skin, abdomen pulses
M_LIVE.rotation_mode = 'XYZ'
face_x = math.radians(-90)
key(M_LIVE, 1, loc=LIVE_ON_SKIN + V(0, 0, -0.1), rot=(0, 0, face_x))
key(M_LIVE, 40, loc=LIVE_ON_SKIN + V(0.03, 0, -0.14), rot=(0, 0, face_x))
key(M_LIVE, 85, loc=LIVE_ON_SKIN + V(0.05, 0, -0.15), rot=(0, 0, face_x))
HP = P_LIVE['head']; HP.rotation_mode = 'XYZ'
for f, a in ((1, -10), (40, -12.5), (85, -13), (97, 0), (140, 0)):
    HP.rotation_euler = (math.radians(a), 0, 0); HP.keyframe_insert('rotation_euler', frame=f)
key(M_LIVE, 100, loc=LIVE_ON_SKIN + V(-0.05, 0, 0.15), rot=(0, 0, face_x))       # yanks the proboscis out
key(M_LIVE, 118, loc=LIVE_ON_SKIN + V(-1.0, 0, 3.0), rot=(math.radians(8), 0, face_x))
key(M_LIVE, 128, loc=LIVE_ON_SKIN + V(-5.5, -2.2, 10.5), rot=(math.radians(14), 0, face_x - 0.4))
key(M_LIVE, 140, loc=LIVE_ON_SKIN + V(-12.0, -5.0, 22.0), rot=(math.radians(16), 0, face_x - 0.5))
dimple(1, 0.1); dimple(40, 0.16); dimple(85, 0.18); dimple(98, 0.0); dimple(104, -0.06); dimple(112, 0.0)
ab = P_LIVE['abdomen']
for f in range(1, 100, 14):
    ab.scale = (1, 1, 1); ab.keyframe_insert('scale', frame=f)
    ab.scale = (1.08, 1.0, 1.1); ab.keyframe_insert('scale', frame=f + 7)
wings_rest(P_LIVE, 1); wings_rest(P_LIVE, 92); wings_flap(P_LIVE, 94, 142)
antennae(P_LIVE, 1, 140)
for o in [M_LIVE] + list(M_LIVE.children_recursive):
    if o.type in ('MESH',):
        vis(o, 1, True); vis(o, 141, False); vis(o, b10e - 26, True)
for o in list(SKIN.objects):
    vis(o, 1, True); vis(o, 160, False)
# B11: flies in and lands on the slide beside the nozzle, facing the needle
LAND = V(-6.0, 49.0, ZS + FEET_Z + 0.02)
MQ_IN = V(TWR[0].x + 2.5, TWR[0].y + 4.0, ZS + 5.0)
key(M_LIVE, b10e - 25, loc=MQ_IN, rot=(math.radians(10), 0, face_x + 2.6))
key(M_LIVE, b11s + 15, loc=LAND + V(-8.0, 5.0, 10.0), rot=(math.radians(12), 0, face_x + 0.5))
key(M_LIVE, b11s + 35, loc=LAND + V(-5.5, 3.5, 6.5), rot=(math.radians(10), 0, face_x + 0.35))
key(M_LIVE, b11s + 70, loc=LAND + V(-2.0, 0.6, 2.2), rot=(math.radians(6), 0, face_x + 0.15))
key(M_LIVE, b11s + 95, loc=LAND + V(0, 0, 0.05), rot=(0, 0, face_x))
key(M_LIVE, b11s + 105, loc=LAND, rot=(0, 0, face_x))
key(M_LIVE, b12s + 22, loc=LAND, rot=(0, 0, face_x))
key(M_LIVE, b12s + 42, loc=LAND + V(-0.5, -1.0, 5.0), rot=(math.radians(12), 0, face_x - 0.2))
key(M_LIVE, b12s + 95, loc=LAND + V(-25, -40, 60), rot=(math.radians(16), 0, face_x - 0.8))
wings_flap(P_LIVE, b10e - 26, b11s + 96); wings_rest(P_LIVE, b11s + 100); wings_rest(P_LIVE, b12s + 18)
wings_flap(P_LIVE, b12s + 20, b12s + 100)
antennae(P_LIVE, b11s, b12s + 180, 0.1, 15)
for f_ in range(b11s + 100, b12s + 100, 16):
    ab.scale = (1, 1, 1); ab.keyframe_insert('scale', frame=f_); ab.scale = (1.06, 1.0, 1.08); ab.keyframe_insert('scale', frame=f_ + 8)
for o in [M_LIVE] + list(M_LIVE.children_recursive):
    if o.type == 'MESH': vis(o, b12s + 100, False)
set_interp(M_LIVE, 'BEZIER')
# specimen stays on the slide, hidden once the printer assembles (camera is close on the needle then)
for o in [M_SPEC] + list(M_SPEC.children_recursive):
    if o.type == 'MESH' and o is not P_SPEC['proboscis']:
        vis(o, 1, True)
# microscope turret over the slide only during B01–B05
for o in ms_objs:
    if o.type == 'MESH' and o not in ms_low: vis(o, 1, True); vis(o, B['B03'][0] + 90, False)
# dust and the objective light
def dust(f, d): DUST.inputs['Density'].default_value = d; DUST.inputs['Density'].keyframe_insert('default_value', frame=f)
dust(1, 0.0); dust(b1s + 140, 0.0); dust(b2s, 0.004); dust(b4e, 0.004); dust(b5s + 60, 0.0)
vis(volb, 1, False); vis(volb, b1s + 140, True); vis(volb, b5e + 2, False)
SPOT.energy = 0; SPOT.keyframe_insert('energy', frame=1); SPOT.keyframe_insert('energy', frame=b1s + 140)
SPOT.energy = 2.0e4; SPOT.keyframe_insert('energy', frame=b2s); SPOT.keyframe_insert('energy', frame=b5e)
SPOT.energy = 0; SPOT.keyframe_insert('energy', frame=b5e + 30)

# ================================================================= CAMERA (one camera, smooth keyed path, Track To an aim empty)
camd = bpy.data.cameras.new('Cam'); CAM = link(bpy.data.objects.new('Cam', camd)); sc.camera = CAM
camd.sensor_width = 36; camd.clip_start = 0.002; camd.clip_end = 20000
AIM = empty('CamAim', (0, 0, 0))
tt = CAM.constraints.new('TRACK_TO'); tt.target = AIM; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'; tt.use_target_z = False
camd.dof.use_dof = True; camd.dof.focus_object = AIM; camd.dof.aperture_blades = 7
CAMKEYS = []
def ck(f, pos, aim, lens=50, fstop=2.8):
    CAMKEYS.append((f, Vector(pos), Vector(aim), lens, fstop))
def tube_pts(f):
    if f < T_GRIP: m = spec_m
    elif f < T_REL: m = eval_obj(TW, f) @ REL_TW
    else: m = head_world(f) @ REL_HEAD
    base = m @ V(0, 0, 0); tip = m @ V(0, 0, -L_TUBE); return base, tip, (tip - base).normalized()
# --- B01: macro on the bite, ride down the proboscis, follow take-off, whip to the specimen
LP_TIP = LIVE_ON_SKIN + V(PROB_TIP_L.y, 0, PROB_TIP_L.z)          # proboscis tip (facing +x)
LP_BASE = LIVE_ON_SKIN + V(PROB_BASE_L.y, 0, PROB_BASE_L.z)
HEADL = LIVE_ON_SKIN + V(1.0, 0, -0.1)
ck(1, LIVE_ON_SKIN + V(4.5, -2.3, 1.5), LIVE_ON_SKIN + V(2.1, 0, -0.8), 35, 3.2)
ck(45, LIVE_ON_SKIN + V(4.4, -2.0, 1.0), LIVE_ON_SKIN + V(2.4, 0, -1.05), 40, 3.2)
ck(88, LIVE_ON_SKIN + V(4.2, -1.75, 0.5), LIVE_ON_SKIN + V(2.7, 0, -1.3), 45, 3.2)
ck(104, LIVE_ON_SKIN + V(3.5, -6.5, 1.6), LIVE_ON_SKIN + V(0.3, 0, 1.0), 45, 4)
ck(116, LIVE_ON_SKIN + V(1.5, -8.0, 2.5), LIVE_ON_SKIN + V(-0.8, 0, 2.6), 40, 5.6)
ck(128, LIVE_ON_SKIN + V(-0.5, -11.0, 6.0), LIVE_ON_SKIN + V(-5.5, -2.2, 10.5), 40, 5.6)
# whip (12 frames) across the lab to the specimen on the slide
SPH = SPEC_POS + V(0.8, 0, 0.6)
ck(140, SPEC_POS + V(6.0, -9.0, 3.0), SPH + V(-0.5, 0, 0), 45, 4)
ck(175, PB_W + V(2.4, -4.6, 1.4), (PB_W + PT_W) / 2, 60, 3.2)
ck(210, PB_W + AX * 1.4 + V(2.2, -3.8, 0.9), PB_W + AX * 2.2, 60, 3.2)
# --- B02: orbit the lifted tube in the light shaft
for f in (b2s + 20, b2s + 60, b2s + 100, b2e):
    base, tip, ax = tube_pts(f); mid = (base + tip) / 2; t = (f - b2s) / (b2e - b2s)
    a = math.radians(lerp(-110, 20, t)); rad = lerp(3.4, 2.6, t)
    ck(f, mid + V(rad * math.cos(a), rad * math.sin(a), lerp(0.6, 0.2, t)), mid, 60, 3.5)
# --- B03: head-on into the open base, fly down the bore, exit at the tip, swing to tube + hair
f0 = b3s; base, tip, ax = tube_pts(b3s + 60)
ck(b3s + 10, base - ax * 1.6 + V(0, -3.0, 1.2), base + ax * 0.6, 50, 4)
ck(b3s + 30, base - ax * 3.0 + V(0, -0.9, 0.35), base, 50, 4)
ck(b3s + 70, base - ax * 0.9, base + ax * 0.5, 30, 8)
ck(b3s + 84, base - ax * 0.05, base + ax * 1.0, 22, 64)
ck(b3s + 100, base + ax * 1.2, base + ax * 2.6, 22, 64)
ck(b3s + 114, tip - ax * 0.05, tip + ax * 2.0, 22, 64)
ck(b3s + 122, tip + ax * 0.6 + V(0, -0.5, 0.1), tip + V(0, 1.0, 0.0), 28, 8)
ck(b3s + 130, tip + ax * 0.4 + V(0, -1.0, 0.3), tip - ax * 0.1 + V(0, 0.2, 0), 30, 5.6)
ck(b3s + 142, tip + ax * 0.5 + V(0, -2.0, 0.7), tip - ax * 0.6, 35, 5.6)
bt, tt_, ax2 = tube_pts(b3e)
gq = bt + ax2 * GRIP_S
bq7, tq7, aq7 = tube_pts(b3s + 172); gq7 = bq7 + aq7 * GRIP_S
ck(b3s + 172, (gq7 + tq7) / 2 + V(0.5, -3.4, 1.3), (gq7 + tq7) / 2 + V(0.1, 0, 0.05), 35, 5.6)
ck(b3s + 196, (gq + tt_) / 2 + V(0.6, -3.6, 1.2), (gq + tt_) / 2 + V(0.2, 0, -0.1), 35, 5.6)
ck(b3e, (gq + tt_) / 2 + V(0.9, -3.2, 0.9), (gq + tt_) / 2 + V(0.3, 0, -0.1), 35, 5.6)
# --- B04: low on the glass at the contact point, orbit to profile, push to the kink
for df in (8, 22):
    bq, tq, aq = tube_pts(b4s + df); mq = (bq + tq) / 2
    ck(b4s + df, mq + V(-2.0, -4.5, 1.2), mq, 50, 4)
ck(b4s + 40, FR + V(-2.5, -5.5, 1.6), FR + V(0, 0, 1.0), 50, 4)
ck(b4s + 105, FR + V(-1.2, -3.6, 0.5), FR + V(0, 0, 0.6), 60, 4)
ck(b4s + 160, FR + V(0.6, -3.4, 0.45), FR + V(0, 0, 0.7), 60, 4)
ck(b4s + 230, FR + V(1.8, -2.8, 0.6), FR + V(0, 0, 0.7), 60, 4)
ck(b4s + 300, FR + V(1.4, -1.9, 0.35), FR + V(0.2, 0, 0.35), 60, 4)
ck(b4e, FR + V(0.5, -2.6, 1.6), FR + V(0, 0, 1.8), 50, 4)
# --- B05: follow the dip, rise with the withdrawal, UV flash
ck(b5s + 30, DTOP + V(-3.5, -4.0, 2.0), DTOP + V(0, 0, 0.8), 50, 4)
ck(b5s + 80, DTOP + V(-2.4, -3.4, 0.3), DTOP + V(0, 0, -0.2), 55, 4)
ck(b5s + 130, DTOP + V(-1.0, -3.6, 0.6), DTOP + V(0, 0, 0.3), 55, 4)
ck(b5s + 175, DTOP + V(-0.6, -3.4, 1.8), DTOP + V(0, 0, 1.5), 55, 4)
ck(b5e, DTOP + V(-2.6, -3.0, 3.0), DTOP + V(-1.0, 0, 3.0), 50, 4)
# --- B06: low looking up at the needle tip joint, slow orbit
NT = NT_ATTACH
ck(b6s + 8, NT + V(-3.8, -4.4, -3.6), NT + V(0, 0, -1.2), 40, 4)
ck(b6s + 30, NT + V(-3.2, -3.6, -3.0), NT + V(0, 0, -1.5), 45, 4)
ck(b6s + 100, NT + V(-1.8, -3.0, -2.0), NT + V(0, 0, -0.9), 50, 4)
ck(b6s + 150, NT + V(0.4, -2.6, -1.0), NT + V(0, 0, -0.4), 60, 4)
ck(b6e, NT + V(1.6, -2.6, -1.4), NT + V(0, 0, -0.9), 55, 4)
# --- B07: exponential pull-back up the needle → syringe → whole printer front with the logo
def head_off(f):
    return head_world(f).translation
PFRONT = V(0, -900, 260)
steps = 12
for k in range(steps + 1):
    t = k / steps; f = int(lerp(b7s, b7s + 125, t)); s = math.exp(lerp(math.log(4), math.log(980), smooth(t)))
    tipw = head_off(f) + V(0, 46.0, TIP_PRINT_Z)
    aimp = tipw.lerp(V(0, 10, 230), smooth(t) ** 1.3)
    dirv = V(0.35, -1.0, 0.25 + 0.2 * (1 - t)).normalized()
    ck(f, aimp + dirv * s, aimp, lerp(55, 40, t), lerp(4, 11, t))
ck(b7e, V(60, -1020, 330), V(0, 0, 300), 40, 11)
# --- B08: dive back down to the needle and along the tube with the ink
steps = 12
for k in range(steps + 1):
    t = k / steps; f = int(lerp(b8s + 15, b8s + 140, t)); s = math.exp(lerp(math.log(1000), math.log(3.2), smooth(t)))
    tipw = head_off(f) + V(0, 46.0, TIP_PRINT_Z)
    aimp = V(0, 10, 300).lerp(tipw + V(0, 0, 1.0), min(1.0, t * 3.0))
    dirv = V(-0.45, -1.0, 0.18).normalized()
    ck(f, aimp + dirv * s, aimp, lerp(40, 50, t), lerp(16, 8, t))
base, tip, ax = tube_pts(b8s + 175)
ck(b8s + 175, base + V(-0.9, -2.2, -0.5), (base + tip) / 2, 45, 8)
base, tip, ax = tube_pts(b8e)
ck(b8e, tip + V(-0.9, -2.2, 0.5), tip + V(0, 0, 0.3), 45, 8)
# --- B09: low tracking dolly beside the tip, the sand grain looming
for f in range(b9s + 10, b9e - 4, 10):
    base, tip, ax = tube_pts(f)
    u = (f - b9s) / (b9e - b9s); oa = math.radians(lerp(-12, 12, u))
    ck(f, V(tip.x - 1.3 * math.sin(oa), 46.3 - 1.3 * math.cos(oa), ZS + 0.5), V(tip.x + 0.1, 46.55, ZS + 0.28), 30, 4)
base, tip, ax = tube_pts(b9e)
ck(b9e, V(tip.x + 0.27, 46.3 - 1.27, ZS + 0.55), V(tip.x + 0.1, 46.55, ZS + 0.3), 35, 4)
# --- B10: orbit up the tower, then slide sideways to reveal the orange layer wall
for df in (2, 14):
    bq, tq, aq = tube_pts(b10s + df)
    ck(b10s + df, V(tq.x - 0.35, tq.y - 1.25, ZS + 0.5), V(tq.x + 0.1, tq.y + 0.25, ZS + 0.28), 40, 4)
for k, f in enumerate(range(b10s + 30, b10s + 200, 30)):
    t = (f - b10s - 20) / 180; a = math.radians(lerp(-60, 40, t))
    ck(f, T0 + V(1.1 * math.cos(a) - 0.2, 1.1 * math.sin(a) - 0.9, ZS + lerp(0.35, 0.75, t)), T0 + V(0.1, 0.1, ZS + lerp(0.2, 0.45, t)), 40, 4)
ck(b10s + 270, T0 + V(-0.7, -2.3, ZS + 0.9), T0 + V(0.9, 0.3, ZS + 0.4), 35, 5.6)
ck(b10e - 20, T0 + V(-1.4, -3.4, ZS + 1.5), T0 + V(1.1, 0.3, ZS + 0.65), 35, 5.6)
# --- B11: arc around the landing mosquito and the nozzle
MQ_MID = (MQ_IN + LAND + V(-8.0, 5.0, 10.0)) / 2
ck(b11s - 4, MQ_MID + V(1.0, -9.0, 1.0), MQ_MID, 40, 5.6)
ck(b11s + 15, LAND + V(-7.0, -7.5, 10.0), LAND + V(-8.0, 5.0, 10.0), 40, 5.6)
ck(b11s + 35, LAND + V(-4.0, -8.0, 7.0), LAND + V(-5.5, 3.5, 6.5), 40, 5.6)
ck(b11s + 70, LAND + V(1.0, -8.0, 3.0), LAND + V(-1.5, 0.6, 2.0), 40, 5.6)
ck(b11s + 110, V(-4.2, 38.0, ZS + 3.0), V(-3.4, 47.6, ZS + 1.1), 28, 5.6)
ck(b11e, V(0.8, 38.6, ZS + 1.9), V(-3.0, 47.4, ZS + 1.0), 28, 5.6)
# --- B12: pull up and back to the lab wide; logo readable at the end
steps = 10
for k in range(steps + 1):
    t = k / steps; f = int(lerp(b12s + 10, b12s + 160, t)); s = math.exp(lerp(math.log(8), math.log(1150), smooth(t)))
    aimp = V(-1.0, 47.0, ZS + 1.0).lerp(V(0, 0, 300), smooth(t) ** 1.2)
    dirv = V(0.9 * (1 - t) + 0.1 * t, -1.0, 0.7 - 0.45 * t).normalized()
    ck(f, aimp + dirv * s, aimp, lerp(45, 40, t), lerp(5.6, 11, t))
ck(b12e, V(-20, -760, 330), V(0, 0, 290), 40, 11)
CAMKEYS.sort(key=lambda k: k[0])
for f, pos, aim, lens, fs in CAMKEYS:
    key(CAM, f, loc=pos); key(AIM, f, loc=aim)
    camd.lens = lens; camd.keyframe_insert('lens', frame=f)
    camd.dof.aperture_fstop = fs; camd.dof.keyframe_insert('aperture_fstop', frame=f)
set_interp(CAM, 'BEZIER'); set_interp(AIM, 'BEZIER'); set_interp(camd, 'BEZIER')
# the whip: linear-ish fast move between 126 and 152
for o in (CAM, AIM):
    for fc in all_fcurves(o):
        for kp in fc.keyframe_points:
            if 128 <= kp.co[0] < 140: kp.interpolation = 'LINEAR'
for o in (HEAD, M_LIVE, TW, DRIP, COAT, glue, PLUNG, INK_T, BEAD, drop):
    set_interp(o, 'BEZIER')
for o in bpy.data.objects:
    for fc in all_fcurves(o):
        if 'hide' in fc.data_path:
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
for o in (TUBE,):
    for fc in all_fcurves(o):
        if fc.data_path.startswith('modifiers'):
            for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'

# ---------------------------------------------------------------- markers and beats.json
for b in BEATS: sc.timeline_markers.new(b[0], frame=b[1])
json.dump({"fps": 60, "frame_end": FEND, "beats": [dict(id=b[0], start=b[1], end=b[2], text=b[3]) for b in BEATS],
           "logo_frames": [[1460, 1560], [2780, 2878]]},
          open(os.path.join(os.path.dirname(OUT), 'beats.json'), 'w'), indent=1)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT)
