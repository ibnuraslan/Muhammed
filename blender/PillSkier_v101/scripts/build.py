# build.py -- builds PillSkier_v101 scene.  blender -b --python build.py -- OUT.blend
import bpy, sys, math, random, os, json
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
SP = '/tmp/claude-0/s/260443546288/scratchpad'
sys.path.insert(0, SP + '/py'); import poselib
REPO = '/home/user/Muhammed'
OUT = sys.argv[sys.argv.index("--") + 1]
GLB = SP + '/assets/glb/'
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 60; sc.frame_start = 1; sc.frame_end = 3708
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.engine = 'CYCLES'; sc.cycles.samples = 64; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6; sc.cycles.transparent_max_bounces = 8
sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.04; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.render.use_persistent_data = True; sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2; sc.cycles.texture_limit_render = '2048'
sc.render.image_settings.file_format = 'PNG'
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.35
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Very High Contrast'
sc.view_settings.exposure = 0.4
COL = sc.collection
def setup_grade():
    try:
        ng = bpy.data.node_groups.new("Grade", 'CompositorNodeTree')
        ng.interface.new_socket("Image", in_out='INPUT', socket_type='NodeSocketColor')
        ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
        gi = ng.nodes.new('NodeGroupInput'); go = ng.nodes.new('NodeGroupOutput')
        sc.compositing_node_group = ng
        rl = ng.nodes.new('CompositorNodeRLayers'); src = rl.outputs['Image']
    except Exception as e:
        print("GRADE_FALLBACK", e); sc.use_nodes = True; ng = sc.node_tree
        rl = ng.nodes['Render Layers']; go = ng.nodes['Composite']; src = rl.outputs['Image']
    hsv = ng.nodes.new('CompositorNodeHueSat')
    try: hsv.inputs['Saturation'].default_value = 1.35
    except Exception: hsv.color_saturation = 1.35
    ng.links.new(src, hsv.inputs['Image'])
    cv = ng.nodes.new("CompositorNodeCurveRGB"); c = cv.mapping.curves[0]
    c.points[0].location = (0, 0); c.points[1].location = (1, 1); c.points.new(0.25, 0.2); c.points.new(0.6, 0.76); c.points.new(0.8, 0.96); cv.mapping.update()
    ng.links.new(hsv.outputs[0], cv.inputs['Image'])
    ng.links.new(cv.outputs[0], go.inputs[0])
    print("GRADE_OK")
setup_grade()
try: sc.render.compositor_device = "CPU"
except Exception as e: print("COMPDEV", e)

def newcol(n):
    c = bpy.data.collections.new(n); COL.children.link(c); return c

def link(o, c=None):
    (c or COL).objects.link(o); return o

def hx(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1,)

def key_vis(o, ranges, end=3708):
    """visible only inside [(a,b),...] frames"""
    def setv(f, v):
        o.hide_render = not v; o.hide_viewport = not v
        o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
    setv(1, False)
    for a, b in ranges:
        setv(max(1, a), True); setv(b + 1, False)
    for fc in (o.animation_data.action.fcurves if hasattr(o.animation_data.action, 'fcurves') else []):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

def all_fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    act = ad.action
    if hasattr(act, 'fcurves'): return list(act.fcurves)
    out = []
    for l in act.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out

def interp(idb, mode, path=None):
    for fc in all_fcurves(idb):
        if path and not fc.data_path.startswith(path): continue
        for k in fc.keyframe_points: k.interpolation = mode

def constant_vis(o):
    for fc in all_fcurves(o):
        if fc.data_path.startswith('hide'):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

def import_glb(path, col=None):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    if col:
        for o in new:
            for c in list(o.users_collection): c.objects.unlink(o)
            col.objects.link(o)
    return new

def join_meshes(objs, name):
    others = [e.name for e in objs if e.type != 'MESH']
    ms = [o for o in objs if o.type == 'MESH']
    for o in ms:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]
    if len(ms) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for n in others:
        if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
    o.name = name; return o

def bbox(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])

def mat(name, color, rough=0.5, spec=0.5, emit=None, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = color if len(color) == 4 else color + (1,)
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec
    if emit:
        b.inputs['Emission Color'].default_value = emit[0]; b.inputs['Emission Strength'].default_value = emit[1]
    return m

# ------------------------------------------------------------------ timeline
def speed(f):
    if f < 1117: return 0
    if f < 1177: return 5 * (f - 1117) / 60
    if f < 1507: return 5
    if f < 1700: return 5 + 3 * (f - 1507) / 193
    if f < 2089: return 8
    if f < 2647: return 9
    if f < 2790: return 7
    return 0
LY = {}; y = 0.0
for f in range(1, 3800):
    y -= speed(f) / 60; LY[f] = y
YM = LY[2790]           # mine position
YL = YM - 3.2           # where Leo lies
def terrain_h(x, y):
    ax = abs(x)
    h = 0.0
    if ax > 7: h += (ax - 7) ** 1.35 * 0.06 * (1 + 0.4 * math.sin(y * 0.031 + x * 0.02))
    h += 0.25 * math.sin(x * 0.21 + 1.3) * math.sin(y * 0.09) * min(1, ax / 6)
    return h

# ------------------------------------------------------------------ world: sky gradient
w = bpy.data.worlds.new("SkyGradient"); sc.world = w; w.use_nodes = True
nt = w.node_tree; N = nt.nodes; L = nt.links
for n in list(N): N.remove(n)
tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.75
L.new(sep.outputs['Z'], mr.inputs['Value'])
ramp = N.new('ShaderNodeValToRGB'); L.new(mr.outputs['Result'], ramp.inputs['Fac'])
ramp.color_ramp.elements[0].color = hx('5CCFF5'); ramp.color_ramp.elements[1].color = hx('0E8FCF')
bg = N.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = 1.0
L.new(ramp.outputs['Color'], bg.inputs['Color'])
# light path: camera rays see the gradient, lighting gets a softer, brighter fill
lp = N.new('ShaderNodeLightPath'); bg2 = N.new('ShaderNodeBackground'); bg2.inputs['Color'].default_value = hx('8FD8F5'); bg2.inputs['Strength'].default_value = 0.9
mix = N.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac']); L.new(bg2.outputs[0], mix.inputs[1]); L.new(bg.outputs[0], mix.inputs[2])
out = N.new('ShaderNodeOutputWorld'); L.new(mix.outputs[0], out.inputs['Surface'])
def sky_key(f, horizon, top, fill, fillS):
    ramp.color_ramp.elements[0].color = hx(horizon); ramp.color_ramp.elements[1].color = hx(top)
    bg2.inputs['Color'].default_value = hx(fill); bg2.inputs['Strength'].default_value = fillS
    for e in ramp.color_ramp.elements: e.keyframe_insert('color', frame=f)
    bg2.inputs['Color'].keyframe_insert('default_value', frame=f); bg2.inputs['Strength'].keyframe_insert('default_value', frame=f)
DAY = ('5CCFF5', '0E8FCF', '8FD8F5', 0.9)
sky_key(1, *DAY); sky_key(2250, *DAY)
sky_key(2320, '7FB8E8', '1F6FC0', 'A8C8F0', 0.8)     # dusk, still bright
sky_key(2350, '3C8FD8', '0B4FA0', '6F9FE0', 0.75)    # bright moonlit night
sky_key(2440, '3C8FD8', '0B4FA0', '6F9FE0', 0.75)
sky_key(2500, '6FC8F0', '1490D0', '9FD8F5', 0.9)     # dawn
sky_key(2540, *DAY)

# sun
sun = link(bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')))
sun.data.angle = math.radians(1.5)
def sun_key(f, rx, rz, color, energy):
    sun.rotation_euler = (math.radians(rx), 0, math.radians(rz)); sun.data.color = color; sun.data.energy = energy
    sun.keyframe_insert('rotation_euler', frame=f); sun.data.keyframe_insert('color', frame=f); sun.data.keyframe_insert('energy', frame=f)
WARM = (1.0, 0.86, 0.68)
sun_key(1, 58, 150, WARM, 6.0); sun_key(2250, 58, 150, WARM, 6.0)
sun_key(2330, 80, 200, (1.0, 0.62, 0.38), 3.0)       # low orange
sun_key(2350, 55, 230, (0.62, 0.75, 1.0), 2.6)       # moon key (cool, bright)
sun_key(2440, 52, 260, (0.62, 0.75, 1.0), 2.6)
sun_key(2470, 78, 100, (1.0, 0.7, 0.45), 3.2)        # dawn low gold
sun_key(2540, 58, 150, WARM, 6.0)
interp(sun, 'BEZIER')

# ------------------------------------------------------------------ terrain + snow
cT = newcol("Terrain")
PH = SP + '/assets/ph/'
def snow_mat():
    m = bpy.data.materials.new("Snow"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tcn = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.35, 0.35, 0.35)
    nt.links.new(tcn.outputs['Object'], mp.inputs['Vector'])
    def img(sub, nonc=False):
        p = 'textures/' + [f for f in os.listdir(PH + 'snow_02/textures') if sub in f.lower()][0]
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(PH + 'snow_02/' + p)
        if nonc: t.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs[0], t.inputs[0]); return t
    d = img('diff'); r = img('rough', True); n = img('nor', True)
    hsv = nt.nodes.new('ShaderNodeHueSaturation'); hsv.inputs['Value'].default_value = 1.3; hsv.inputs['Saturation'].default_value = 1.0
    nt.links.new(d.outputs[0], hsv.inputs['Color'])
    tint = nt.nodes.new('ShaderNodeMix'); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'; tint.inputs['Factor'].default_value = 0.2
    nt.links.new(hsv.outputs[0], tint.inputs[6]); tint.inputs[7].default_value = (0.86, 0.94, 1.0, 1)
    nt.links.new(tint.outputs[2], b.inputs['Base Color'])
    mr_ = nt.nodes.new('ShaderNodeMapRange'); mr_.inputs['To Min'].default_value = 0.25; mr_.inputs['To Max'].default_value = 0.6
    nt.links.new(r.outputs[0], mr_.inputs[0]); nt.links.new(mr_.outputs[0], b.inputs['Roughness'])
    nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 0.6
    nt.links.new(n.outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    b.inputs['Subsurface Weight'].default_value = 0.15; b.inputs['Subsurface Radius'].default_value = (0.3, 0.5, 0.9)
    b.inputs['Specular IOR Level'].default_value = 0.6
    # sparkle: sharp coat glints
    b.inputs['Coat Weight'].default_value = 0.25; b.inputs['Coat Roughness'].default_value = 0.08
    # glitter: tiny ice crystals catching the sun (emission points, ~1-2 cm cells)
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 55.0; vo.inputs['Randomness'].default_value = 1.0
    nt.links.new(tcn.outputs['Object'], vo.inputs['Vector'])
    th = nt.nodes.new('ShaderNodeMapRange'); th.inputs['From Min'].default_value = 0.11; th.inputs['From Max'].default_value = 0.05
    nt.links.new(vo.outputs['Distance'], th.inputs[0])
    rnd = nt.nodes.new('ShaderNodeMath'); rnd.operation = 'GREATER_THAN'; rnd.inputs[1].default_value = 0.8
    nt.links.new(vo.outputs['Color'], rnd.inputs[0])
    gl = nt.nodes.new('ShaderNodeMath'); gl.operation = 'MULTIPLY'; nt.links.new(th.outputs[0], gl.inputs[0]); nt.links.new(rnd.outputs[0], gl.inputs[1])
    # only where the sun hits (facing up)
    gm = nt.nodes.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'; gm.inputs[1].default_value = 14.0; nt.links.new(gl.outputs[0], gm.inputs[0])
    nt.links.new(gm.outputs[0], b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (1, 0.97, 0.9, 1)
    return m
SNOW = snow_mat()
def make_terrain():
    nx, ny = 160, 520; X0, X1, Y0, Y1 = -90, 90, 120, -380
    verts = []; faces = []
    for j in range(ny + 1):
        yy = Y0 + (Y1 - Y0) * j / ny
        for i in range(nx + 1):
            xx = X0 + (X1 - X0) * (i / nx) ** 1.0
            verts.append((xx, yy, terrain_h(xx, yy)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    me = bpy.data.meshes.new("Terrain"); me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons: p.use_smooth = True
    o = link(bpy.data.objects.new("Terrain", me), cT); me.materials.append(SNOW)
    return o
TERR = make_terrain()

# ski track groove strip (revealed behind Leo via shader compare on world Y)
def make_track():
    verts = []; faces = []; n = 0
    for side in (-0.13, 0.13):
        for j in range(0, 801):
            yy = 2 - j * 0.3
            if yy < YM - 1: break
            for dx in (-0.05, 0.05):
                verts.append((side + dx, yy, terrain_h(side + dx, yy) + 0.006))
        cnt = len(verts) - n
        rows = cnt // 2
        for r in range(rows - 1):
            a = n + r * 2; faces.append((a, a + 1, a + 3, a + 2))
        n = len(verts)
    me = bpy.data.meshes.new("SkiTrack"); me.from_pydata(verts, [], faces); me.update()
    o = link(bpy.data.objects.new("SkiTrack", me), cT)
    m = bpy.data.materials.new("SkiTrack"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.55, 0.68, 0.85, 1); b.inputs['Roughness'].default_value = 0.35
    geo = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'], sp.inputs[0])
    val = nt.nodes.new('ShaderNodeValue'); val.name = 'LeoY'
    cmp = nt.nodes.new('ShaderNodeMath'); cmp.operation = 'GREATER_THAN'
    nt.links.new(sp.outputs['Y'], cmp.inputs[0]); nt.links.new(val.outputs[0], cmp.inputs[1])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(cmp.outputs[0], mx.inputs['Fac']); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(b.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    for f in list(range(1, 3708, 6)) + [3708]:
        val.outputs[0].default_value = min(LY[f] + 0.6, 1.0) if f >= 1117 else 1.0
        val.outputs[0].keyframe_insert('default_value', frame=f)
    me.materials.append(m)
    o.visible_shadow = False
    return o
make_track()

# ------------------------------------------------------------------ trees
cTreeSrc = newcol("TreeSources"); cTreeSrc.hide_render = False
cTrees = newcol("Forest")
def tree_source(path, name, height):
    objs = import_glb(path, cTreeSrc)
    o = join_meshes(objs, name)
    mn, mx = bbox(o); s = height / (mx.z - mn.z)
    o.scale = (s, s, s); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(scale=True)
    mn, mx = bbox(o)
    o.data.transform(Matrix.Translation(Vector((-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z))))
    o.location = (0, 0, -1000)
    # snow on upward faces: mix white by normal Z in every material
    for m in o.data.materials:
        if not m or not m.use_nodes: continue
        nt = m.node_tree; b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not b: continue
        src = b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].is_linked else None
        geo = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Normal'], sp.inputs[0])
        mr_ = nt.nodes.new('ShaderNodeMapRange'); mr_.inputs['From Min'].default_value = 0.35; mr_.inputs['From Max'].default_value = 0.7
        nt.links.new(sp.outputs['Z'], mr_.inputs[0])
        mx_ = nt.nodes.new('ShaderNodeMix'); mx_.data_type = 'RGBA'
        nt.links.new(mr_.outputs[0], mx_.inputs['Factor'])
        hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1.4; hs.inputs['Value'].default_value = 1.1
        if src: nt.links.new(src, hs.inputs['Color'])
        else: hs.inputs['Color'].default_value = b.inputs['Base Color'].default_value
        nt.links.new(hs.outputs[0], mx_.inputs[6]); mx_.inputs[7].default_value = (0.9, 0.95, 1.0, 1)
        nt.links.new(mx_.outputs[2], b.inputs['Base Color'])
    return o
TREES = [tree_source(GLB + 'pine_a.glb', 'PineA', 14), tree_source(GLB + 'pine_b.glb', 'PineB', 16)]
KINDS = bpy.data.collections.new("TreeKinds")
for t in TREES:
    for cc in list(t.users_collection): cc.objects.unlink(t)
    KINDS.objects.link(t); t.location = (0, 0, 0)
COL.children.unlink(cTreeSrc)
TP = []
def place_tree(x, y, s):
    TP.append((x, y, terrain_h(x, y) - 0.2, random.uniform(0, 6.28), s, random.randint(0, len(TREES) - 1)))
for i in range(1400):
    y_ = random.uniform(-360, 110)
    open_valley = -175 < y_ < -105
    side = random.choice((-1, 1))
    x_ = side * random.uniform(9 if not open_valley else 30, 85)
    if open_valley and random.random() < 0.5: continue
    place_tree(x_, y_, random.uniform(0.7, 1.25))
for i in range(70):
    y_ = random.uniform(-100, -8); x_ = random.choice((-1, 1)) * random.uniform(4.5, 8)
    place_tree(x_, y_, random.uniform(0.6, 1.0))
for i in range(60):
    place_tree(random.uniform(-20, 20), random.uniform(18, 40), random.uniform(0.8, 1.2))
pm = bpy.data.meshes.new("TreePoints"); pm.from_pydata([(x, y, z) for x, y, z, r, s_, k in TP], [], [])
for nm_, typ, vals in (("rot_z", 'FLOAT', [t[3] for t in TP]), ("scl", 'FLOAT', [t[4] for t in TP]), ("kind", 'INT', [t[5] for t in TP])):
    at = pm.attributes.new(nm_, typ, 'POINT'); at.data.foreach_set('value', vals)
FOREST = bpy.data.objects.new("Forest", pm); cTrees.objects.link(FOREST)
ng = bpy.data.node_groups.new("ForestInstancer", 'GeometryNodeTree')
ng.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
ng.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
gi = ng.nodes.new('NodeGroupInput'); go = ng.nodes.new('NodeGroupOutput')
ci = ng.nodes.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = KINDS
ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
iop = ng.nodes.new('GeometryNodeInstanceOnPoints'); iop.inputs['Pick Instance'].default_value = True
def named(n, t):
    nd = ng.nodes.new('GeometryNodeInputNamedAttribute'); nd.data_type = t; nd.inputs['Name'].default_value = n; return nd.outputs['Attribute']
cx = ng.nodes.new('ShaderNodeCombineXYZ'); ng.links.new(named("rot_z", 'FLOAT'), cx.inputs['Z'])
ng.links.new(gi.outputs[0], iop.inputs['Points']); ng.links.new(ci.outputs[0], iop.inputs['Instance'])
ng.links.new(named("kind", 'INT'), iop.inputs['Instance Index']); ng.links.new(cx.outputs[0], iop.inputs['Rotation'])
ng.links.new(named("scl", 'FLOAT'), iop.inputs['Scale']); ng.links.new(iop.outputs[0], go.inputs[0])
FOREST.modifiers.new("Forest", 'NODES').node_group = ng

# ------------------------------------------------------------------ characters
cChar = newcol("Characters")
def load_char(blend, prefix):
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n in ('RIG', 'BODY')]
    rig = next(o for o in dst.objects if o.name.startswith('RIG')); body = next(o for o in dst.objects if o.name.startswith('BODY'))
    rig.name = prefix + "_RIG"; body.name = prefix + "_BODY"
    cChar.objects.link(rig); cChar.objects.link(body)
    body.parent = rig; body.modifiers[0].object = rig
    return rig, body

def decimate_body(body, target):
    n = len(body.data.vertices)
    if n <= target: return
    body.data = body.data.copy()
    m = body.modifiers.new("dec", 'DECIMATE'); m.ratio = target / n
    bpy.ops.object.select_all(action='DESELECT'); body.select_set(True); bpy.context.view_layer.objects.active = body
    bpy.ops.object.modifier_move_to_index(modifier="dec", index=0)
    bpy.ops.object.modifier_apply(modifier="dec")

def recolour_body(body, tunic, glove, pants=None, tee_bot=0.99, name=''):
    """Recolour the fused Tripo texture by REST-pose height bands (stored as a point attribute):
    tee band -> wool tunic colour, legs -> trouser colour (shading kept from the texture value); arm verts -> wool sleeve; hand verts -> glove."""
    me = body.data
    zs = [v.co.z for v in me.vertices]; H = max(zs)
    at = me.attributes.new("rest_z", 'FLOAT', 'POINT'); at.data.foreach_set('value', zs)
    base = me.materials[0].copy(); base.name = name + "_Body"; me.materials[0] = base
    nt = base.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    img = b.inputs['Base Color'].links[0].from_node
    sepc = nt.nodes.new('ShaderNodeSeparateColor'); sepc.mode = 'HSV'; nt.links.new(img.outputs['Color'], sepc.inputs[0])
    atn = nt.nodes.new('ShaderNodeAttribute'); atn.attribute_name = 'rest_z'
    def band(lo, hi, soft=0.015):
        a_ = nt.nodes.new('ShaderNodeMapRange'); a_.inputs['From Min'].default_value = lo - soft; a_.inputs['From Max'].default_value = lo + soft; nt.links.new(atn.outputs['Fac'], a_.inputs[0])
        c_ = nt.nodes.new('ShaderNodeMapRange'); c_.inputs['From Min'].default_value = hi + soft; c_.inputs['From Max'].default_value = hi - soft; nt.links.new(atn.outputs['Fac'], c_.inputs[0])
        m_ = nt.nodes.new('ShaderNodeMath'); m_.operation = 'MULTIPLY'; nt.links.new(a_.outputs[0], m_.inputs[0]); nt.links.new(c_.outputs[0], m_.inputs[1]); return m_.outputs[0]
    # value -> grey, times colour, keeps folds and shading
    vv = nt.nodes.new('ShaderNodeMath'); vv.operation = 'POWER'; vv.inputs[1].default_value = 0.8; nt.links.new(sepc.outputs['Blue'], vv.inputs[0])
    vv2 = nt.nodes.new('ShaderNodeMath'); vv2.operation = 'MULTIPLY'; vv2.inputs[1].default_value = 1.9; nt.links.new(vv.outputs[0], vv2.inputs[0])
    cv = nt.nodes.new('ShaderNodeCombineColor')
    for k in range(3): nt.links.new(vv2.outputs[0], cv.inputs[k])
    def tinted(col):
        t = nt.nodes.new('ShaderNodeMix'); t.data_type = 'RGBA'; t.blend_type = 'MULTIPLY'; t.inputs['Factor'].default_value = 1.0
        nt.links.new(cv.outputs[0], t.inputs[6]); t.inputs[7].default_value = col; return t.outputs[2]
    last = img.outputs['Color']
    for lo, hi, col in ((tee_bot, H * 0.772, tunic), (H * 0.075, tee_bot, pants)):
        if col is None: continue
        fm = nt.nodes.new('ShaderNodeMix'); fm.data_type = 'RGBA'; nt.links.new(band(lo, hi), fm.inputs['Factor'])
        nt.links.new(last, fm.inputs[6]); nt.links.new(tinted(col), fm.inputs[7]); last = fm.outputs[2]
    # shoulders/collar: tunic where it is not skin
    sk_h = nt.nodes.new('ShaderNodeMapRange'); sk_h.inputs['From Min'].default_value = 0.13; sk_h.inputs['From Max'].default_value = 0.10; nt.links.new(sepc.outputs['Red'], sk_h.inputs[0])
    sk_s = nt.nodes.new('ShaderNodeMapRange'); sk_s.inputs['From Min'].default_value = 0.18; sk_s.inputs['From Max'].default_value = 0.28; nt.links.new(sepc.outputs['Green'], sk_s.inputs[0])
    skin = nt.nodes.new('ShaderNodeMath'); skin.operation = 'MULTIPLY'; nt.links.new(sk_h.outputs[0], skin.inputs[0]); nt.links.new(sk_s.outputs[0], skin.inputs[1])
    nsk = nt.nodes.new('ShaderNodeMath'); nsk.operation = 'SUBTRACT'; nsk.inputs[0].default_value = 1.0; nt.links.new(skin.outputs[0], nsk.inputs[1])
    up = nt.nodes.new('ShaderNodeMath'); up.operation = 'MULTIPLY'; nt.links.new(band(H * 0.765, H * 0.83), up.inputs[0]); nt.links.new(nsk.outputs[0], up.inputs[1])
    fu = nt.nodes.new('ShaderNodeMix'); fu.data_type = 'RGBA'; nt.links.new(up.outputs[0], fu.inputs['Factor'])
    nt.links.new(last, fu.inputs[6]); nt.links.new(tinted(tunic), fu.inputs[7]); last = fu.outputs[2]
    nt.links.new(last, b.inputs['Base Color'])
    wool = bpy.data.materials.new(name + "_Wool"); wool.use_nodes = True; wb = wool.node_tree.nodes['Principled BSDF']
    nz = wool.node_tree.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 180; nz.inputs['Detail'].default_value = 6
    mxw = wool.node_tree.nodes.new('ShaderNodeMix'); mxw.data_type = 'RGBA'
    mxw.inputs[6].default_value = tunic; mxw.inputs[7].default_value = tuple(c * 0.6 for c in tunic[:3]) + (1,)
    wool.node_tree.links.new(nz.outputs['Fac'], mxw.inputs['Factor']); wool.node_tree.links.new(mxw.outputs[2], wb.inputs['Base Color'])
    wb.inputs['Roughness'].default_value = 0.8; wb.inputs['Sheen Weight'].default_value = 0.6
    bmp = wool.node_tree.nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.25
    wool.node_tree.links.new(nz.outputs['Fac'], bmp.inputs['Height']); wool.node_tree.links.new(bmp.outputs[0], wb.inputs['Normal'])
    glv = mat(name + "_Glove", glove, rough=0.42, spec=0.6)
    me.materials.append(wool); me.materials.append(glv)
    wv = np.zeros((len(me.vertices), 2))
    names = {g.index: g.name for g in body.vertex_groups}
    for v in me.vertices:
        for g in v.groups:
            n = names[g.group]
            if n.startswith('hand'): wv[v.index, 1] += g.weight
            elif n.startswith(('farm', 'uarm')): wv[v.index, 0] += g.weight
    for p in me.polygons:
        vs = list(p.vertices); h = wv[vs, 1].mean(); a_ = wv[vs, 0].mean()
        if h > 0.5: p.material_index = 2
        elif a_ > 0.6: p.material_index = 1

def char_scale_info(body):
    zs = np.array([v.co.z for v in body.data.vertices]); xs = np.array([v.co.x for v in body.data.vertices]); ys = np.array([v.co.y for v in body.data.vertices])
    top = zs.max(); hm = zs > top - 0.16
    return dict(top=top, cx=float(xs[hm].mean()), cy=float(ys[hm].mean()), w=float(xs[hm].max() - xs[hm].min()), d=float(ys[hm].max() - ys[hm].min()))

# helmet source (from the CC-BY soldier model): just the helmet shell
helm_objs = import_glb(GLB + 'ranger.glb')
HELM_SRC = None
for o in helm_objs:
    if o.type == 'MESH' and o.data.materials and o.data.materials[0].name.startswith('Helmet'): HELM_SRC = o
for o in helm_objs:
    if o != HELM_SRC and o.name in bpy.data.objects: bpy.data.objects.remove(o)
mw = HELM_SRC.matrix_world.copy(); HELM_SRC.parent = None; HELM_SRC.matrix_world = mw
bpy.ops.object.select_all(action='DESELECT'); HELM_SRC.select_set(True); bpy.context.view_layer.objects.active = HELM_SRC
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
hm = HELM_SRC.data.materials[0]
hb = next(n for n in hm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
if not hb.inputs['Base Color'].is_linked: pass
mul = hm.node_tree.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1
if hb.inputs['Base Color'].is_linked: hm.node_tree.links.new(hb.inputs['Base Color'].links[0].from_socket, mul.inputs[6])
else: mul.inputs[6].default_value = hb.inputs['Base Color'].default_value
mul.inputs[7].default_value = (0.55, 0.62, 0.32, 1); hm.node_tree.links.new(mul.outputs[2], hb.inputs['Base Color'])
hb.inputs['Roughness'].default_value = 0.38; hb.inputs['Specular IOR Level'].default_value = 0.7
HELM_SRC.name = "HelmetSrc"; HELM_SRC.location = (0, 0, -1000)
hmn, hmx = bbox(HELM_SRC)
HELM_SRC.data.transform(Matrix.Translation(-Vector(((hmn.x + hmx.x) / 2, (hmn.y + hmx.y) / 2, hmx.z))))  # origin at helmet top centre
HELM_SRC.location = (0, 0, -1000)
HW = hmx.x - hmn.x

def add_helmet(rig, body, info, tint=None, name='Helmet'):
    h = HELM_SRC.copy(); h.data = HELM_SRC.data.copy() if tint else HELM_SRC.data; h.name = name; cChar.objects.link(h)
    if tint:
        m = HELM_SRC.data.materials[0].copy(); h.data.materials[0] = m
        for n in m.node_tree.nodes:
            if n.type == 'MIX' and n.blend_type == 'MULTIPLY': n.inputs[7].default_value = tint
    s = info['w'] * 1.18 / HW
    h.scale = (s, s, s)
    h.parent = rig; h.parent_type = 'BONE'; h.parent_bone = 'head'
    hb_ = rig.data.bones['head']
    # place in armature space then convert to bone-tail space
    target = Matrix.Translation(Vector((info['cx'], info['cy'] + 0.005, info['top'] + 0.035))) @ Matrix.Diagonal((s, s, s, 1))
    bone_tail = Matrix.Translation(hb_.tail_local) @ hb_.matrix_local.to_3x3().to_4x4()
    h.matrix_parent_inverse = Matrix()
    h.matrix_basis = bone_tail.inverted() @ target
    return h

# skis + poles (modelled: wood skis with up-turned tips, bamboo poles with leather baskets)
WOOD = mat("SkiWood", (0.45, 0.22, 0.08, 1), rough=0.3, spec=0.7)
POLE = mat("PoleBamboo", (0.62, 0.45, 0.2, 1), rough=0.35, spec=0.6)
LEATHER = mat("Leather", (0.25, 0.12, 0.05, 1), rough=0.45)
def make_ski(name):
    L_, W_, T_ = 2.0, 0.075, 0.022; n = 40; vs = []; fs = []
    for i in range(n + 1):
        t = i / n; yy = -L_ * 0.62 + L_ * t   # tip towards -Y (forward)
        z = 0.0
        if t < 0.12: z = (0.12 - t) / 0.12; z = 0.09 * z * z
        w_ = W_ * (1.0 if t > 0.1 else 0.75 + 0.25 * t / 0.1)
        for xx, zz in ((-w_ / 2, 0), (w_ / 2, 0), (w_ / 2, T_), (-w_ / 2, T_)):
            vs.append((xx, yy, z + zz))
    for i in range(n):
        a = i * 4
        for k in range(4): fs.append((a + k, a + (k + 1) % 4, a + 4 + (k + 1) % 4, a + 4 + k))
    fs.append((0, 3, 2, 1)); a = n * 4; fs.append((a, a + 1, a + 2, a + 3))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.update(); me.materials.append(WOOD)
    o = bpy.data.objects.new(name, me); cChar.objects.link(o)
    bv = o.modifiers.new("bev", 'BEVEL'); bv.width = 0.006; bv.segments = 2
    for p in me.polygons: p.use_smooth = True
    return o
def make_pole(name):
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.011, depth=1.35, location=(0, 0, -1.35 / 2 + 0.08))
    p = bpy.context.active_object; p.data.materials.append(POLE)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.06, minor_radius=0.008, location=(0, 0, -1.15))
    r = bpy.context.active_object; r.data.materials.append(LEATHER)
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.017, depth=0.16, location=(0, 0, 0))
    g = bpy.context.active_object; g.data.materials.append(LEATHER)
    bpy.ops.object.select_all(action='DESELECT'); p.select_set(True); r.select_set(True); g.select_set(True); bpy.context.view_layer.objects.active = p
    bpy.ops.object.join(); o = bpy.context.active_object; o.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for c in list(o.users_collection): c.objects.unlink(o)
    cChar.objects.link(o); bpy.ops.object.shade_smooth(); return o

def equip(rig, prefix, with_poles=True):
    out = []
    for side in ('L', 'R'):
        sk = make_ski(prefix + "_Ski." + side)
        c = sk.constraints.new('COPY_LOCATION'); c.target = rig; c.subtarget = 'foot.' + side; c.head_tail = 0.25
        c2 = sk.constraints.new('COPY_ROTATION'); c2.target = rig; c2.use_x = False; c2.use_y = False  # yaw of the rig object only
        c3 = sk.constraints.new('LIMIT_LOCATION'); c3.use_min_z = False
        sk.location = (0, 0, -0.03)
        c.use_offset = True
        out.append(sk)
        if with_poles:
            po = make_pole(prefix + "_Pole." + side)
            po.parent = rig; po.parent_type = 'BONE'; po.parent_bone = 'hand.' + side
            hb_ = rig.data.bones['hand.' + side]
            grip = hb_.head_local.lerp(hb_.tail_local, 0.45)
            # pole hangs down-and-back from the fist, tilted slightly outward
            R = Euler((math.radians(-18), math.radians(6 if side == 'L' else -6), 0)).to_matrix().to_4x4()
            target = Matrix.Translation(grip) @ R
            bone_tail = Matrix.Translation(hb_.tail_local) @ hb_.matrix_local.to_3x3().to_4x4()
            po.matrix_parent_inverse = Matrix(); po.matrix_basis = bone_tail.inverted() @ target
            out.append(po)
    return out

# Leo
LEO, LEOB = load_char(SP + '/chars/leo_rig.blend', 'Leo')
recolour_body(LEOB, (0.38, 0.40, 0.17, 1), (0.30, 0.16, 0.07, 1), pants=(0.62, 0.52, 0.34, 1), tee_bot=0.99, name='Leo')
LEOINFO = char_scale_info(LEOB)
LEO_HELM = add_helmet(LEO, LEOB, LEOINFO, name='Leo_Helmet')
LEO_GEAR = equip(LEO, 'Leo')

# ------------------------------------------------------------------ animation helpers
def set_pose(rig, pose, f):
    poselib.apply(rig, pose, frame=f)
def ski_cycle(rig, f0, f1, period_fn, pose_fn=poselib.stride, step=6):
    ph = 0.0; f = f0
    while f <= f1:
        set_pose(rig, pose_fn(ph % 1.0), f)
        ph += step / period_fn(f); f += step
def place_rig(rig, f, x, y, yaw=0.0, z=None, extra_rot=None):
    rig.location = (x, y, terrain_h(x, y) if z is None else z)
    rig.rotation_euler = extra_rot if extra_rot else (0, 0, yaw)
    rig.keyframe_insert('location', frame=f); rig.keyframe_insert('rotation_euler', frame=f)

STAND = {'neck': [('X', -2)], 'uarm.L': [('Y', -6), ('X', -10)], 'uarm.R': [('Y', 6), ('X', -10)], 'farm.L': [('X', -20)], 'farm.R': [('X', -20)],
         'thigh.L': [('X', -4)], 'thigh.R': [('X', -4)], 'shin.L': [('X', 8)], 'shin.R': [('X', 8)], 'pelvis': [('X', 3)]}
def breathe(base, k):
    p = {b: list(v) for b, v in base.items()}
    p['chest'] = p.get('chest', []) + [('X', -1.5 * k)]; p['neck'] = p.get('neck', []) + [('X', 1.0 * k)]
    return p
# --- Leo timeline
# idle standing f1-1000 (gentle breathing), looking down the trail
for f in range(1, 1001, 40):
    set_pose(LEO, breathe(STAND, math.sin(f / 40 * math.pi)), f)
place_rig(LEO, 1, 0, 0)
place_rig(LEO, 1116, 0, 0)
# gulp f1000-1080: right glove to mouth, head back
GULP_UP = dict(STAND); GULP_UP.update({'uarm.R': [('Y', 18), ('X', -62)], 'farm.R': [('X', -118)], 'hand.R': [('X', -10)]})
GULP = dict(GULP_UP); GULP.update({'neck': [('X', -18)], 'head': [('X', -22)], 'chest': [('X', -5)]})
set_pose(LEO, STAND, 1000); set_pose(LEO, GULP_UP, 1028); set_pose(LEO, GULP, 1042); set_pose(LEO, GULP, 1056)
set_pose(LEO, STAND, 1082); set_pose(LEO, STAND, 1110)
# skiing: period ~1.0 s at 5 m/s, 0.8 s at 8 m/s
def period(f): return 60 if speed(f) < 6 else 48
ski_cycle(LEO, 1117, 2088, period)
# tuck with a small bob through the montage + approach
for f in range(2089, 2791, 12):
    k = math.sin(f / 12 * math.pi / 2)
    p = {b: list(v) for b, v in poselib.TUCK.items()}; p['pelvis'] = p['pelvis'] + [('X', 2 * k)]
    set_pose(LEO, p, f)
for f in range(1117, 2791, 6):
    place_rig(LEO, f, 0.0 + 0.15 * math.sin(f / 90), LY[f], yaw=0.04 * math.cos(f / 90))
# blast: thrown up and back, lands lying on his back (face up) f2790-2840
LIE = {'pelvis': [('X', 0)], 'uarm.L': [('Y', -10), ('X', -8)], 'farm.L': [('X', -25)], 'uarm.R': [('Y', 8), ('X', -12)], 'farm.R': [('X', -40)],
       'thigh.L': [('X', -12)], 'shin.L': [('X', 20)], 'thigh.R': [('X', -35), ('Y', 6)], 'shin.R': [('X', 55)], 'neck': [('X', 8)], 'head': [('X', 4)]}
set_pose(LEO, poselib.TUCK, 2790)
set_pose(LEO, {'uarm.L': [('Y', -60)], 'uarm.R': [('Y', 60)], 'thigh.L': [('X', -40)], 'thigh.R': [('X', -20)], 'shin.L': [('X', 40)], 'shin.R': [('X', 30)]}, 2805)
set_pose(LEO, LIE, 2832)
place_rig(LEO, 2790, 0.0, YM, z=None)
place_rig(LEO, 2806, 0.6, YM - 1.6, z=2.6, extra_rot=(math.radians(-60), 0, 0.3))
place_rig(LEO, 2824, 1.0, YL, z=0.9, extra_rot=(math.radians(-95), 0, 0.5))
# lying on back: rig rotated -90 about X puts the back on the snow (body axis along +Y)
LIE_LOC = (1.1, YL, terrain_h(1.1, YL) + 0.17)
LEO.location = LIE_LOC; LEO.rotation_euler = (math.radians(-90), 0, 0.5)
LEO.keyframe_insert('location', frame=2834); LEO.keyframe_insert('rotation_euler', frame=2834)
for f in range(2840, 3709, 36):  # breathing while lying
    k = math.sin((f - 2840) / 36 * math.pi)
    p = {b: list(v) for b, v in LIE.items()}; p['chest'] = [('X', -2.5 * k)]
    if 3045 <= f <= 3060: p['hand.R'] = [('X', -25)]
    set_pose(LEO, p, f)
LEO.keyframe_insert('location', frame=3708); LEO.keyframe_insert('rotation_euler', frame=3708)

# ------------------------------------------------------------------ unit (Adam, Benny) + enemies
UNIT = []
for nm, blend, off, xo, tun, tb in (('Adam', SP + '/chars/adam_rig.blend', 7, -0.9, (0.36, 0.38, 0.18, 1), 0.94), ('Benny', SP + '/chars/benny_rig.blend', 12, 0.9, (0.42, 0.40, 0.2, 1), 0.83)):
    if not os.path.exists(blend): print("MISSING", blend); continue
    r, b = load_char(blend, nm)
    decimate_body(b, 70000)
    recolour_body(b, tun, (0.28, 0.15, 0.06, 1), pants=(0.55, 0.47, 0.3, 1), tee_bot=tb, name=nm)
    add_helmet(r, b, char_scale_info(b), name=nm + '_Helmet')
    equip(r, nm)
    UNIT.append((nm, r, off, xo))
for nm, r, off, xo in UNIT:
    for f in range(1, 1150, 40): set_pose(r, breathe(STAND, math.sin((f + off * 10) / 40 * math.pi)), f)
    place_rig(r, 1, xo * 2, off * 0.5 + 2.5)
    place_rig(r, 1150, xo * 2, off * 0.5 + 2.5)
    # follow Leo, then fall back from f1600 and stop by f1950
    yy = off * 0.5 + 2.5; ystop = None
    for f in range(1150, 2200, 6):
        if f < 1600: v = min(speed(f), 5.0) * (1 if f > 1180 else (f - 1150) / 30)
        else: v = max(0.0, 5.0 * (1 - (f - 1600) / 350))
        yy -= v * 6 / 60
        place_rig(r, f, xo * 2 * (1 if f < 1300 else 0.6), yy)
    if nm in ('Benny', 'Adam'):   # fused arms/flanks on this mesh: arms stay locked to the torso, legs + lean do the skiing
        noarm = lambda p: {k: v for k, v in p.items() if not k.startswith(('uarm', 'farm', 'hand', 'clav'))}
        ski_cycle(r, 1150, 1950, lambda f: 64, pose_fn=lambda ph: noarm(poselib.stride(ph)), step=8)
        set_pose(r, noarm(STAND), 1990)
        for f in range(1, 1150, 40): set_pose(r, noarm(breathe(STAND, math.sin((f + off * 10) / 40 * math.pi))), f)
    else:
        ski_cycle(r, 1150, 1950, lambda f: 64, step=8)
        set_pose(r, STAND, 1990)
    key_vis(r, [(1, 2150)])
    for ch in r.children: key_vis(ch, [(1, 2150)])
    for o in bpy.data.objects:
        if o.name.startswith(nm + '_') and o.parent is None and o.type == 'MESH': key_vis(o, [(1, 2150)])

# enemies: Leo duplicates in white-grey winter smocks with a different helmet tint, kneeling at the far tree line, aiming
ENEMY_POSE = {'pelvis': [('X', 8)], 'thigh.L': [('X', -80)], 'shin.L': [('X', 85)], 'thigh.R': [('X', 10)], 'shin.R': [('X', 95)], 'foot.R': [('X', -40)],
              'uarm.L': [('Y', -10), ('X', -80)], 'farm.L': [('X', -10)], 'uarm.R': [('Y', 20), ('X', -70)], 'farm.R': [('X', -60)], 'neck': [('X', 5)]}
ENEMIES = []
GUNM = mat("GunMetal", (0.08, 0.07, 0.06, 1), rough=0.35, metal=0.6)
FLASH = mat("MuzzleFlash", (1, 0.8, 0.4, 1), emit=((1, 0.75, 0.35, 1), 60))
for i, (ex, ey, yaw) in enumerate(((-7, 46, math.pi), (5, 52, math.pi + 0.15), (13, 49, math.pi - 0.2))):
    r = LEO.copy(); r.data = LEO.data; r.animation_data_clear(); r.name = f"Enemy{i}_RIG"; cChar.objects.link(r)
    if i == 0:
        b = LEOB.copy(); b.name = f"Enemy{i}_BODY"; cChar.objects.link(b); b.parent = r; b.modifiers[0].object = r
        decimate_body(b, 30000); ENEMY_MESH = b.data
    else:
        b = LEOB.copy(); b.data = ENEMY_MESH; b.name = f"Enemy{i}_BODY"; cChar.objects.link(b); b.parent = r; b.modifiers[0].object = r
    em = mat(f"EnemySmock{i}", (0.78, 0.8, 0.82, 1), rough=0.8)
    b.material_slots[0].link = 'OBJECT'; b.material_slots[0].material = em
    for k in (1, 2):
        b.material_slots[k].link = 'OBJECT'; b.material_slots[k].material = em if k == 1 else mat(f"EnemyGlove{i}", (0.85, 0.86, 0.88, 1), rough=0.8)
    add_helmet(r, b, LEOINFO, tint=(0.95, 0.97, 1.0, 1), name=f"Enemy{i}_Helmet")
    r.location = (ex, ey, terrain_h(ex, ey) - 0.45); r.rotation_euler = (0, 0, yaw)
    set_pose(r, ENEMY_POSE, 1)
    # rifle: a dark barrel + stock from the hands forward
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.012, depth=1.1); g = bpy.context.active_object; g.name = f"Enemy{i}_Rifle"
    for c in list(g.users_collection): c.objects.unlink(g)
    cChar.objects.link(g); g.data.materials.append(GUNM)
    g.parent = r; g.parent_type = 'BONE'; g.parent_bone = 'hand.L'
    hb_ = r.data.bones['hand.L']; bone_tail = Matrix.Translation(hb_.tail_local) @ hb_.matrix_local.to_3x3().to_4x4()
    g.matrix_parent_inverse = Matrix(); g.matrix_basis = bone_tail.inverted() @ (Matrix.Translation(hb_.head_local + Vector((-0.12, -0.25, 0.03))) @ Euler((math.radians(90), 0, 0)).to_matrix().to_4x4())
    ENEMIES.append((r, b, g))
    key_vis(r, [(1100, 1720)]); key_vis(b, [(1100, 1720)]); key_vis(g, [(1100, 1720)])
    for ch in r.children: key_vis(ch, [(1100, 1720)])

# muzzle flashes + bullet puffs
cFX = newcol("FX")
SNOWCHUNK = mat("SnowChunk", (0.92, 0.96, 1.0, 1), rough=0.35, spec=0.6)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0); CHUNK = bpy.context.active_object; CHUNK.name = "ChunkSrc"; CHUNK.data.materials.append(SNOWCHUNK)
for c in list(CHUNK.users_collection): c.objects.unlink(CHUNK)
cFX.objects.link(CHUNK); CHUNK.location = (0, 0, -1000); CHUNK.hide_render = True
def burst(center, f0, n, vmin, vmax, up, size, life=70, spread=1.0, name="burst"):
    for i in range(n):
        o = bpy.data.objects.new(name, CHUNK.data); cFX.objects.link(o)
        ang = random.uniform(0, 6.283); el = random.uniform(0.15, 1.0)
        v = random.uniform(vmin, vmax)
        vel = Vector((math.cos(ang) * spread * (1 - el * 0.7), math.sin(ang) * spread * (1 - el * 0.7), el * up)).normalized() * v
        s0 = size * random.uniform(0.4, 1.3)
        o.scale = (s0, s0 * random.uniform(0.6, 1), s0 * random.uniform(0.6, 1))
        o.rotation_euler = (random.uniform(0, 3), random.uniform(0, 3), 0)
        for k in range(0, life + 1, 3):
            t = k / 60
            p = Vector(center) + vel * t + Vector((0, 0, -9.81 * 0.5 * t * t))
            gz = terrain_h(p.x, p.y)
            if p.z < gz: p.z = gz
            o.location = p; o.keyframe_insert('location', frame=f0 + k)
            o.rotation_euler.x += 0.3; o.keyframe_insert('rotation_euler', frame=f0 + k)
        o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f0 - 1)
        o.scale = (s0, s0, s0); o.keyframe_insert('scale', frame=f0)
        o.keyframe_insert('scale', frame=f0 + life - 15)
        o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f0 + life)
        key_vis(o, [(f0 - 1, f0 + life)])
CLOUDM = bpy.data.materials.new("SnowCloud"); CLOUDM.use_nodes = True
_b = CLOUDM.node_tree.nodes['Principled BSDF']; _b.inputs['Base Color'].default_value = (0.95, 0.97, 1, 1); _b.inputs['Roughness'].default_value = 0.9
_b.inputs['Alpha'].default_value = 0.3; _b.inputs['Subsurface Weight'].default_value = 0.3
def snow_cloud(c, f0, n=14):
    for i in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0); o = bpy.context.active_object; o.name = "cloud"
        for cc in list(o.users_collection): cc.objects.unlink(o)
        cFX.objects.link(o); o.data.materials.append(CLOUDM); bpy.ops.object.shade_smooth()
        h = random.uniform(0.3, 1.0); off = Vector((random.uniform(-0.6, 0.6), random.uniform(-0.6, 0.6), 0))
        d = bpy.data.textures.new("cl", 'CLOUDS'); d.noise_scale = 0.6
        m_ = o.modifiers.new("d", 'DISPLACE'); m_.texture = d; m_.strength = 0.35
        for k, (t, sz, zz) in enumerate(((0, 0.01, 0.2), (6, 0.5, 2.0), (25, 0.9, 5.0), (70, 1.1, 6.0), (115, 0.5, 2.0))):
            o.location = Vector(c) + off * (1 + t / 30) + Vector((0, 0, zz * h)); o.keyframe_insert('location', frame=f0 + t)
            s_ = sz * random.uniform(0.7, 1.2) * (0.6 + h * 0.6); o.scale = (s_, s_, s_ * 1.2); o.keyframe_insert('scale', frame=f0 + t)
        o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=f0 - 1); o.keyframe_insert('scale', frame=f0 + 125)
SHOTS = [1160, 1230, 1300, 1350, 1400, 1450, 1520, 1590]
for i, f in enumerate(SHOTS):
    r, b, g = ENEMIES[i % 3]
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.12, depth=0.45); fl = bpy.context.active_object; fl.name = f"Flash{i}"
    for c in list(fl.users_collection): c.objects.unlink(fl)
    cFX.objects.link(fl); fl.data.materials.append(FLASH)
    fl.parent = g; fl.location = (0, 0.75, 0); fl.rotation_euler = (math.radians(90), 0, 0)
    key_vis(fl, [(f, f + 3)])
    # snow puff near the skier
    yy = LY[f + 8]; px = random.choice((-1, 1)) * random.uniform(0.9, 2.2)
    burst((px, yy + random.uniform(-2, 1), terrain_h(px, yy)), f + 8, 14, 1.5, 3.5, 1.0, 0.05, life=40, name="puff")

# ------------------------------------------------------------------ macro props: glove, pills, tin
cProps = newcol("Props")
TIN_POS = Vector((0.05, -0.78, terrain_h(0.05, -0.78) + 0.93))
# snow mound the tin sits on
def append_blend(path, name, height, loc, rotz):
    with bpy.data.libraries.load(path, link=False) as (src, dst): dst.objects = list(src.objects)
    objs = [o for o in dst.objects if o and o.type == 'MESH']
    for o in objs: cProps.objects.link(o)
    o = join_meshes(objs, name); mn, mx = bbox(o)
    o.data.transform(Matrix.Translation(Vector((-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z))))
    s_ = height / (mx.z - mn.z); o.scale = (s_, s_, s_); o.location = loc; o.rotation_euler = (0, 0, rotz)
    bpy.context.view_layer.update()
    return o
gz0 = terrain_h(TIN_POS.x, TIN_POS.y)
CR1 = append_blend(PH + 'wooden_crate_02/wooden_crate_02_1k.blend', 'Crate_Low', 0.5, Vector((TIN_POS.x, TIN_POS.y - 0.05, gz0 - 0.03)), 0.1)
mn, mx = bbox(CR1)
CR2 = append_blend(PH + 'wooden_crate_01/wooden_crate_01_1k.blend', 'Crate_Top', 0.36, Vector((TIN_POS.x + 0.03, TIN_POS.y - 0.02, mx.z - 0.005)), -0.12)
mn2, mx2 = bbox(CR2)
TIN_POS = Vector((TIN_POS.x, TIN_POS.y, mx2.z + 0.012))
# a thin cap of snow on the top crate (the tin sits in it)
bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=16, radius=0.5, location=Vector(((mn2.x + mx2.x) / 2, (mn2.y + mx2.y) / 2, mx2.z - 0.01)))
mound = bpy.context.active_object; mound.name = "CrateSnowCap"; mound.scale = ((mx2.x - mn2.x) * 0.98, (mx2.y - mn2.y) * 0.98, 0.05); mound.data.materials.append(SNOW)
for c in list(mound.users_collection): c.objects.unlink(mound)
cProps.objects.link(mound); bpy.ops.object.shade_smooth()
TIN_TOP = TIN_POS + Vector((0, 0, 0.05))
STEEL = mat("TinSteel", (0.72, 0.74, 0.76, 1), rough=0.22, metal=1.0)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.036, depth=0.05, location=TIN_POS + Vector((0, 0, 0.025)))
tin = bpy.context.active_object; tin.name = "PillTin"; tin.data.materials.append(STEEL)
bpy.ops.object.mode_set(mode='EDIT'); import bmesh
bm = bmesh.from_edit_mesh(tin.data); top = [f for f in bm.faces if f.normal.z > 0.9]
r_ = bmesh.ops.inset_region(bm, faces=top, thickness=0.004); bmesh.ops.translate(bm, vec=(0, 0, -0.044), verts=list({v for f in top for v in f.verts}))
bmesh.update_edit_mesh(tin.data); bpy.ops.object.mode_set(mode='OBJECT')
bv = tin.modifiers.new("bev", 'BEVEL'); bv.width = 0.002; bv.segments = 2
for c in list(tin.users_collection): c.objects.unlink(tin)
cProps.objects.link(tin); bpy.ops.object.shade_smooth()
# logo on the tin side (dark logo on light steel): a curved decal
logo_dark = bpy.data.images.load(REPO + '/blender/assets/brand/DaKrasFilms_logo_dark.png')
logo_white = bpy.data.images.load(REPO + '/blender/assets/brand/DaKrasFilms_logo_white.png')
def decal_mat(name, img, base_col=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; t.extension = 'CLIP'
    nt.links.new(t.outputs['Color'], b.inputs['Base Color']); nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = 0.35
    return m
aspect = logo_dark.size[0] / max(1, logo_dark.size[1])
bpy.ops.mesh.primitive_plane_add(size=1); dec = bpy.context.active_object; dec.name = "TinLogo"
dec.scale = (0.05, 0.05 / aspect, 1); bpy.ops.object.transform_apply(scale=True)
dec.rotation_euler = (math.radians(90), 0, math.radians(-20)); dec.location = TIN_POS + Vector((0.0, 0, 0.025)) + Euler((0, 0, math.radians(-20))).to_matrix() @ Vector((0, -0.0372, 0))
dec.data.materials.append(decal_mat("TinLogo", logo_dark))
sd = dec.modifiers.new("bend", 'SIMPLE_DEFORM'); sd.deform_method = 'BEND'; sd.angle = math.radians(-85); sd.deform_axis = 'Z'
for c in list(dec.users_collection): c.objects.unlink(dec)
cProps.objects.link(dec)

# glove
gl = import_glb(GLB + 'glove.glb', cProps); GLOVE = join_meshes(gl, "Glove")
mn, mx = bbox(GLOVE); gs = 0.27 / (mx - mn).length * 1.0
GLOVE.data.transform(Matrix.Translation(-(mn + mx) / 2)); GLOVE.location = (0, 0, 0)
GLOVE.scale = (gs, gs, gs); bpy.ops.object.select_all(action='DESELECT'); GLOVE.select_set(True); bpy.context.view_layer.objects.active = GLOVE
bpy.ops.object.transform_apply(scale=True)
# palm faces -Z in the source: flip so the palm faces up
GLOVE.data.transform(Matrix.Rotation(math.pi, 4, 'Y')); GLOVE.data.transform(Matrix.Rotation(math.pi / 2, 4, 'Y')); GLOVE.data.update()

for m in GLOVE.data.materials:
    if not m: continue
    b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not b: continue
    mm = m.node_tree.nodes.new('ShaderNodeMix'); mm.data_type = 'RGBA'; mm.blend_type = 'MULTIPLY'; mm.inputs['Factor'].default_value = 1
    if b.inputs['Base Color'].is_linked: m.node_tree.links.new(b.inputs['Base Color'].links[0].from_socket, mm.inputs[6])
    mm.inputs[7].default_value = (1.0, 0.62, 0.36, 1); m.node_tree.links.new(mm.outputs[2], b.inputs['Base Color'])
# find palm surface points: raycast down onto the glove
bpy.context.view_layer.update()
gmn, gmx = bbox(GLOVE)
depsg = bpy.context.evaluated_depsgraph_get()
PALM = []
for i in range(4000):
    x = random.uniform(gmn.x, gmx.x); y_ = random.uniform(gmn.y, gmx.y)
    hit, loc, nrm, idx = GLOVE.ray_cast(Vector((x, y_, gmx.z + 0.1)), Vector((0, 0, -1)))
    if hit and nrm.z > 0.6: PALM.append((loc.copy(), nrm.copy()))
# keep the 'palm' cluster: points in the middle third of the glove length, lowest z band
PALM.sort(key=lambda p: p[0].z)
print("PALM pts", len(PALM))
# pills
PILLM = mat("Pill", (0.97, 0.97, 0.95, 1), rough=0.18, spec=0.8)
bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.0042, depth=0.0028)
pill = bpy.context.active_object; pill.name = "PillSrc"; pill.data.materials.append(PILLM)
bv = pill.modifiers.new("bev", 'BEVEL'); bv.width = 0.0011; bv.segments = 3; bpy.ops.object.modifier_apply(modifier="bev"); bpy.ops.object.shade_smooth()
for c in list(pill.users_collection): c.objects.unlink(pill)
cProps.objects.link(pill); pill.location = (0, 0, -1000); pill.hide_render = True
# glove pivot empty (animated), pills parented to the glove
GP = bpy.data.objects.new("GloveCtl", None); cProps.objects.link(GP); GLOVE.parent = GP
# palm centre: median of top-facing hits in the central area
gc = (gmn + gmx) / 2
cand = [p for p, n in PALM if abs(p.x - gc.x) < (gmx.x - gmn.x) * 0.3 and abs(p.y - gc.y) < (gmx.y - gmn.y) * 0.3]
if not cand: cand = [p for p, n in PALM]
PALMC = sum(cand, Vector()) / len(cand)
PILLS = []
for i in range(30):
    o = bpy.data.objects.new("Pill", pill.data); cProps.objects.link(o)
    pc_ = random.choice(cand) + Vector((random.uniform(-0.004, 0.004), random.uniform(-0.004, 0.004), 0.0024))
    o.parent = GLOVE; o.location = pc_; o.rotation_euler = (random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3), random.uniform(0, 6))
    PILLS.append(o)
PILL_LOCAL = [p.location.copy() for p in PILLS]
# Glove motion (world): it is Leo's right hand coming in from out of frame (wrist leaves frame edge)
GHOME = TIN_TOP + Vector((0.0, 0.0, 0.12)) - PALMC
def gkey(f, loc, rot):
    GP.location = loc; GP.rotation_euler = rot; GP.keyframe_insert('location', frame=f); GP.keyframe_insert('rotation_euler', frame=f)
OFF = Vector((0.6, 0.3, 0.6))
gkey(1, GHOME + Vector((0, 0, 0.02)), (0.15, 0, 0.4)); gkey(60, GHOME, (0.1, 0, 0.45))
gkey(110, GHOME + Vector((-0.02, 0, 0.0)), (0.1, math.radians(-55), 0.45))      # tilt: pills slide off into the tin
gkey(200, GHOME + Vector((-0.02, 0, 0.02)), (0.1, math.radians(-60), 0.45))
gkey(260, GHOME + OFF, (0.1, math.radians(-30), 0.45))                              # withdraws out of frame
gkey(540, GHOME + OFF, (0.1, math.radians(-30), 0.45))
gkey(600, GHOME + Vector((0, 0, 0.06)), (math.pi, 0, 0.45))                          # back of hand up, dips into the tin
gkey(680, GHOME + Vector((0, 0, -0.03)), (math.pi, 0, 0.6))
gkey(720, GHOME + Vector((0, 0, -0.03)), (math.pi, 0, 0.3))
gkey(800, GHOME + Vector((0, 0, 0.1)), (math.pi * 0.95, 0, 0.45))
gkey(880, GHOME + Vector((0, 0, 0.14)), (0.15, 0, 0.45))                             # turns palm up: ~30 pills stuck to it
gkey(990, GHOME + Vector((0, 0, 0.16)), (0.2, 0, 0.5))
gkey(1006, GHOME + Vector((0.05, 0.35, 0.5)), (0.6, 0, 0.5))                           # lifts out of frame toward his mouth
GLOVE_VIS = [(1, 270), (540, 1006)]
key_vis(GLOVE, GLOVE_VIS)
# pills: f1-60 on the palm; f110-180 fall into the tin (world-space ballistic, un-parented copies); f880+ stuck again
TIN_PILLS = []
for i, p in enumerate(PILLS):
    key_vis(p, [(1, 110 + 2 * i), (860, 1006)])
    q = bpy.data.objects.new("PillFall", pill.data); cProps.objects.link(q); TIN_PILLS.append(q)
for i, q in enumerate(TIN_PILLS):
    f0 = 110 + i * 2
    a = random.uniform(0, 6.28); rr = random.uniform(0, 0.042)
    end = TIN_POS + Vector((math.cos(a) * rr * 0.65, math.sin(a) * rr * 0.65, 0.009 + random.uniform(0, 0.014)))
    start = TIN_TOP + Vector((random.uniform(-0.02, 0.02), random.uniform(-0.02, 0.02), 0.07))
    q.location = start; q.keyframe_insert('location', frame=f0)
    q.location = (start + end) / 2 + Vector((0, 0, 0.01)); q.keyframe_insert('location', frame=f0 + 8)
    q.location = end; q.keyframe_insert('location', frame=f0 + 14)
    q.location = end + Vector((0, 0, 0.003)); q.keyframe_insert('location', frame=f0 + 17)
    q.location = end; q.keyframe_insert('location', frame=f0 + 20)
    q.rotation_euler = (random.uniform(0, 3), random.uniform(0, 3), 0); q.keyframe_insert('rotation_euler', frame=f0)
    q.rotation_euler = (random.uniform(-0.2, 0.2), random.uniform(-0.2, 0.2), random.uniform(0, 6)); q.keyframe_insert('rotation_euler', frame=f0 + 14)
    key_vis(q, [(f0, 700)])   # taken from the tin by the glove at ~f700 (hidden inside the fist/tin)
# tin stays; hidden after the start area is far away
key_vis(tin, [(1, 1300)]); key_vis(dec, [(1, 1300)])

# ------------------------------------------------------------------ eye macro (separate eye asset at Leo's left eye, parented to head)
ey = import_glb(GLB + 'eye.glb', cProps); EYE = join_meshes(ey, "EyeMacro")
mn, mx = bbox(EYE); EYE.data.transform(Matrix.Translation(-(mn + mx) / 2))
es = 0.026 / (mx - mn).length * 1.7; EYE.scale = (es, es, es)
bpy.ops.object.select_all(action='DESELECT'); EYE.select_set(True); bpy.context.view_layer.objects.active = EYE; bpy.ops.object.transform_apply(scale=True)
# iris looks to -Y in the source. Pupil disc (black, glossy) just inside the cornea, scaled to dilate.
mn, mx = bbox(EYE); er = (mx.y - mn.y) / 2
bpy.ops.mesh.primitive_circle_add(vertices=48, radius=1.0, fill_type='NGON'); pup = bpy.context.active_object; pup.name = "Pupil"
pup.data.materials.append(mat("Pupil", (0.005, 0.004, 0.004, 1), rough=0.05, spec=1.0))
for c in list(pup.users_collection): c.objects.unlink(pup)
cProps.objects.link(pup); pup.parent = EYE; pup.rotation_euler = (math.radians(90), 0, 0)
pup.location = (0, -er * 0.93, 0)
IRIS_R = er * 0.33
def pupil(f, frac):
    pup.scale = (IRIS_R * frac, IRIS_R * frac, 1); pup.keyframe_insert('scale', frame=f)
pupil(1, 0.32); pupil(1080, 0.32); pupil(1100, 0.68); pupil(3708, 0.68)
# hazel-green tint for Leo's eye
for m in EYE.data.materials:
    b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b and b.inputs['Base Color'].is_linked:
        hs = m.node_tree.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Hue'].default_value = 0.5; hs.inputs['Saturation'].default_value = 1.1
        m.node_tree.links.new(b.inputs['Base Color'].links[0].from_socket, hs.inputs['Color']); m.node_tree.links.new(hs.outputs[0], b.inputs['Base Color'])
# eye set: its own spot down the valley (lit by the same sun + sky), with a skin lid shell
ES = Vector((0.0, -300.0, terrain_h(0, -300) + 3.0))
EYE.location = ES
SKIN = bpy.data.materials.new("LidSkin"); SKIN.use_nodes = True; _sb = SKIN.node_tree.nodes['Principled BSDF']
_sb.inputs['Base Color'].default_value = (0.78, 0.5, 0.38, 1); _sb.inputs['Roughness'].default_value = 0.42
_sb.inputs['Subsurface Weight'].default_value = 0.35; _sb.inputs['Subsurface Radius'].default_value = (0.012, 0.005, 0.003); _sb.inputs['Specular IOR Level'].default_value = 0.55
_nz = SKIN.node_tree.nodes.new('ShaderNodeTexNoise'); _nz.inputs['Scale'].default_value = 900; _bp = SKIN.node_tree.nodes.new('ShaderNodeBump'); _bp.inputs['Strength'].default_value = 0.15
SKIN.node_tree.links.new(_nz.outputs['Fac'], _bp.inputs['Height']); SKIN.node_tree.links.new(_bp.outputs[0], _sb.inputs['Normal'])
def shell(name, radius, center, hole_w, hole_h):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=radius, location=center)
    o = bpy.context.active_object; o.name = name
    bm = bmesh.new(); bm.from_mesh(o.data)
    dl = [f for f in bm.faces if (lambda c: c.y < 0 and ((c.x / hole_w) ** 2 + (c.z / hole_h) ** 2) < 1)(f.calc_center_median())]
    bmesh.ops.delete(bm, geom=dl, context='FACES'); bm.to_mesh(o.data); bm.free()
    for c in list(o.users_collection): c.objects.unlink(o)
    cProps.objects.link(o); o.data.materials.append(SKIN); bpy.ops.object.shade_smooth()
    sd = o.modifiers.new("sub", 'SUBSURF'); sd.levels = 1; sd.render_levels = 1
    return o

# eye saccades (tiny rotations) and the second (lying) beat: slow drift
EYE.rotation_mode = 'XYZ'
for f, rx, rz in ((1070, 0, 0), (1092, 0.03, -0.05), (1110, 0, 0), (3097, 0, 0), (3130, 0.04, 0.06), (3160, -0.02, -0.04), (3195, 0.03, 0.02), (3230, 0, -0.06), (3270, 0.04, 0.04), (3310, -0.02, 0.0), (3350, 0.02, 0.05)):
    EYE.rotation_euler = (rx, 0, rz); EYE.keyframe_insert('rotation_euler', frame=f)

key_vis(EYE, [(1066, 1110), (3092, 3212)]); key_vis(pup, [(1066, 1110), (3092, 3212)])
for m in EYE.data.materials:
    if m and 'aiStandard' in m.name:
        nt = m.node_tree
        for n in list(nt.nodes):
            if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
        gb = nt.nodes.new('ShaderNodeBsdfPrincipled'); gb.inputs['Transmission Weight'].default_value = 1.0; gb.inputs['Roughness'].default_value = 0.0
        gb.inputs['IOR'].default_value = 1.376; gb.inputs['Base Color'].default_value = (1, 1, 1, 1)
        lp_ = nt.nodes.new('ShaderNodeLightPath'); tr_ = nt.nodes.new('ShaderNodeBsdfTransparent'); mx_ = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(lp_.outputs['Is Shadow Ray'], mx_.inputs['Fac']); nt.links.new(gb.outputs[0], mx_.inputs[1]); nt.links.new(tr_.outputs[0], mx_.inputs[2])
        nt.links.new(mx_.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
        m.surface_render_method = 'BLENDED' if hasattr(m, 'surface_render_method') else None
EYEL = bpy.data.objects.new("EyeFill", bpy.data.lights.new("EyeFill", 'AREA')); link(EYEL)
EYEL.data.energy = 0.9; EYEL.data.size = 0.04; EYEL.data.shape = 'DISK'; EYEL.data.color = (1.0, 0.93, 0.85)
EYEL.location = ES + Vector((0.05, -0.12, 0.08)); EYEL.rotation_euler = (math.radians(-60), 0, math.radians(20))
key_vis(EYEL, [(1066, 1110), (3092, 3212)])
EYEL2 = bpy.data.objects.new("EyeFill2", bpy.data.lights.new("EyeFill2", 'AREA')); link(EYEL2)
EYEL2.data.energy = 0.35; EYEL2.data.size = 0.05; EYEL2.data.shape = 'DISK'; EYEL2.data.color = (0.85, 0.93, 1.0)
EYEL2.location = ES + Vector((-0.1, -0.1, -0.03)); EYEL2.rotation_euler = (math.radians(-95), 0, math.radians(-45))
key_vis(EYEL2, [(1066, 1110), (3092, 3212)])
for _l in (EYEL, EYEL2):
    _c = _l.constraints.new('TRACK_TO'); _c.target = EYE; _c.track_axis = 'TRACK_NEGATIVE_Z'; _c.up_axis = 'UP_Y'
_pb = pup.data.materials[0].node_tree.nodes['Principled BSDF']; _pb.inputs['Roughness'].default_value = 0.5; _pb.inputs['Specular IOR Level'].default_value = 0.05; _pb.inputs['Base Color'].default_value = (0, 0, 0, 1)

# ------------------------------------------------------------------ mine + blast
mi = import_glb(GLB + 'mine.glb', cProps); MINE = join_meshes(mi, "LandMine")
mn, mx = bbox(MINE); ms_ = 0.3 / max(mx.x - mn.x, mx.y - mn.y); MINE.data.transform(Matrix.Translation(-(mn + mx) / 2))
MINE.scale = (ms_, ms_, ms_); MINE.location = (0.1, YM, terrain_h(0.1, YM) - 0.02)
key_vis(MINE, [(2600, 2789)])
# the snow mound hiding it
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=0.4, location=(0.1, YM, terrain_h(0.1, YM) - 0.12))
mm_ = bpy.context.active_object; mm_.name = "MineMound"; mm_.scale = (1.2, 1.0, 0.45); mm_.data.materials.append(SNOW)
for c in list(mm_.users_collection): c.objects.unlink(mm_)
cProps.objects.link(mm_); bpy.ops.object.shade_smooth(); key_vis(mm_, [(2500, 2789)])
# crater left after the blast
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.0, location=(0.1, YM, terrain_h(0.1, YM) - 0.05))
cr = bpy.context.active_object; cr.name = "Crater"; cr.scale = (1.3, 1.1, 0.12)
cr.data.materials.append(mat("CraterSnow", (0.6, 0.66, 0.75, 1), rough=0.6))
for c in list(cr.users_collection): c.objects.unlink(cr)
cProps.objects.link(cr); key_vis(cr, [])   # crater read as a floating disc in the top-down shot: not shown
burst((0.1, YM, terrain_h(0.1, YM) + 0.1), 2790, 900, 4, 17, 1.0, 0.045, life=120, spread=0.35, name="geyser")
burst((0.1, YM, terrain_h(0.1, YM) + 0.1), 2791, 300, 3, 9, 0.7, 0.04, life=110, spread=1.0, name="spray")
_dirtm = mat("Dirt", (0.16, 0.09, 0.05, 1), rough=0.8)
_before = set(bpy.data.objects)
burst((0.1, YM, terrain_h(0.1, YM) + 0.1), 2790, 160, 4, 12, 1.0, 0.04, life=100, spread=0.5, name="dirt")
for _o in set(bpy.data.objects) - _before:
    _o.data = _o.data.copy() if False else _o.data
    _o.material_slots[0].link = 'OBJECT'; _o.material_slots[0].material = _dirtm
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1.0, location=(0.1, YM, terrain_h(0.1, YM) + 0.4))
_core = bpy.context.active_object; _core.name = "BlastCore"; _core.data.materials.append(mat("BlastCore", (1, 0.7, 0.35, 1), emit=((1, 0.55, 0.2, 1), 6)))
for c in list(_core.users_collection): c.objects.unlink(_core)
cFX.objects.link(_core)
for f, sc_ in ((2789, 0.01), (2790, 0.25), (2792, 0.45), (2795, 0.2), (2797, 0.01)):
    _core.scale = (sc_, sc_, sc_ * 1.6); _core.keyframe_insert('scale', frame=f)
key_vis(_core, [(2790, 2796)])
# blast flash: a short warm core light
fl = bpy.data.objects.new("BlastLight", bpy.data.lights.new("BlastLight", 'POINT')); cFX.objects.link(fl)
fl.location = (0.1, YM, 1.0); fl.data.color = (1, 0.7, 0.4); fl.data.shadow_soft_size = 0.5
for f, e in ((2789, 0), (2790, 30000), (2793, 12000), (2799, 0)):
    fl.data.energy = e; fl.data.keyframe_insert('energy', frame=f)
# snapped ski half lying near Leo
sk = make_ski("BrokenSki"); sk.scale = (1, 0.5, 1); sk.location = (2.3, YL + 1.2, terrain_h(2.3, YL + 1.2) + 0.01); sk.rotation_euler = (0, 0.05, 1.1)
key_vis(sk, [(2860, 3708)])
LEO_VIS = [(271, 539), (1000, 3708)]
for o in [LEOB, LEO_HELM]: key_vis(o, LEO_VIS)
for o in LEO_GEAR: key_vis(o, [(271, 539), (1000, 2790)])
# Leo keeps the right pole? no: both lost in the blast; one pole stuck upright in the snow near him
po = make_pole("StuckPole"); po.location = (-0.6, YL - 1.0, terrain_h(-0.6, YL - 1.0) + 1.0); po.rotation_euler = (0.15, -0.1, 0)
key_vis(po, [(2830, 3708)])


# ------------------------------------------------------------------ plane
pl = import_glb(GLB + 'plane.glb', cProps)
PLANE = bpy.data.objects.new("PlaneCtl", None); cProps.objects.link(PLANE)
roots = [o for o in pl if o.parent is None]
for o in roots: o.parent = PLANE
# livery: cream body with orange trim already; make it glossy
for o in pl:
    if o.type != 'MESH': continue
    for m in o.data.materials:
        if not m or not m.use_nodes: continue
        b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if b and 'transparent' not in m.name.lower(): b.inputs['Roughness'].default_value = min(b.inputs['Roughness'].default_value, 0.3)
# prop spin: Object_4 is the spinner (nose at -X)
PROP = next((o for o in pl if o.name.startswith('Object_4')), None)
# skis under the wheels
for sy in (-0.9, 0.9):
    s_ = make_ski("PlaneSki"); s_.scale = (5, 0.6, 2.5); s_.rotation_euler = (0, 0, math.radians(-90)); s_.parent = PLANE
    s_.location = (-1.5, sy, -1.38)
# logo on the fuselage, both sides (dark logo on the cream fuselage)
for side, sy in (('L', 0.885), ('R', -0.885)):
    bpy.ops.mesh.primitive_plane_add(size=1); d = bpy.context.active_object; d.name = "PlaneLogo." + side
    d.scale = (2.2, 2.2 / aspect, 1); bpy.ops.object.transform_apply(scale=True)
    for c in list(d.users_collection): c.objects.unlink(d)
    cProps.objects.link(d); d.data.materials.append(decal_mat("PlaneLogo", logo_dark))
    d.parent = PLANE; d.location = (0.9, sy * 0.62, 0.05); d.rotation_euler = (math.radians(90), 0, 0 if side == 'R' else math.pi)
# plane flight: nose at local -X. Path: comes from behind (+Y) high, banks overhead, lands ahead, turns side-on.
def pkey(f, loc, yaw, bank=0, pitch=0):
    PLANE.location = loc; PLANE.rotation_euler = (bank, pitch, yaw); PLANE.keyframe_insert('location', frame=f); PLANE.keyframe_insert('rotation_euler', frame=f)
HEAD_MY = math.pi / 2   # local -X -> world -Y
pkey(3300, (-40, YL + 160, 60), HEAD_MY + 0.25)
pkey(3420, (-14, YL + 40, 32), HEAD_MY + 0.2, bank=math.radians(-25))
pkey(3470, (-2, YL - 5, 22), HEAD_MY, bank=math.radians(-35))
pkey(3500, (3, YL - 40, 7), HEAD_MY + 0.1, bank=math.radians(-8), pitch=math.radians(-4))
pkey(3530, (3.5, YL - 22, 1.4 + terrain_h(3.5, YL - 22)), HEAD_MY + 0.4, pitch=math.radians(3))
pkey(3565, (3.4, YL - 12, 1.4 + terrain_h(3.4, YL - 12)), HEAD_MY + 1.57)
pkey(3708, (3.4, YL - 11.8, 1.4 + terrain_h(3.4, YL - 11.8)), HEAD_MY + 1.57)
key_vis(PLANE, [(3300, 3708)])
for o in pl: key_vis(o, [(3300, 3708)])
if PROP:
    PROP.rotation_mode = 'XYZ'
    PROP.keyframe_insert('rotation_euler', frame=3300); PROP.rotation_euler.x += 380 * 2 * math.pi / 60 * 0 + 900; PROP.keyframe_insert('rotation_euler', frame=3708)
    interp(PROP, 'LINEAR', 'rotation')
# landing spray
burst((3.5, YL - 22, terrain_h(3.5, YL - 22)), 3530, 90, 2, 6, 0.6, 0.05, life=60, spread=1.0, name="landspray")
# rescuer glove (second copy of the glove, brown leather) reaching toward the lens at the end
RG = GLOVE.copy(); RG.data = GLOVE.data; RG.name = "RescuerGlove"; cProps.objects.link(RG); RG.parent = None; RG.animation_data_clear()
key_vis(RG, [(3640, 3708)])

# ------------------------------------------------------------------ distance counter (text objects, swapped)
cCnt = newcol("Counter")
TXTM = mat("CounterWhite", (1, 1, 1, 1), emit=((1, 1, 1, 1), 2.5))
SHDM = mat("CounterShadow", (0.0, 0.02, 0.05, 1), rough=1.0)
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); link(cam); sc.camera = cam
cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36; cam.data.clip_start = 0.005; cam.data.clip_end = 2000
CNT = []
vals = [0, 4, 9, 15, 22, 30, 39, 49, 60, 72, 86, 101, 118, 136, 155, 175, 196, 218, 240, 250]
frames = [2095 + int(i * (2209 - 2095) / 8) for i in range(9)] + [2209 + int(i * (2581 - 2209) / 11) for i in range(1, 12)]
for i, (v, f) in enumerate(zip(vals, frames)):
    for sh, m, off in ((0, TXTM, (0, 0, 0)), (1, SHDM, (0.0012, -0.0012, -0.001))):
        cu = bpy.data.curves.new(f"cnt{i}_{sh}", 'FONT'); cu.body = f"{v} MILES"; cu.align_x = 'CENTER'; cu.size = 0.014; cu.extrude = 0.0004
        o = bpy.data.objects.new(f"Counter{i}_{sh}", cu); cCnt.objects.link(o); cu.materials.append(m)
        o.parent = cam; o.location = (0 + off[0], 0.088 + off[1], -0.2 + off[2])
        nxt = frames[i + 1] - 1 if i + 1 < len(frames) else 2640
        key_vis(o, [(f, nxt)])
        if v in (60, 250) and sh == 0:
            for ff, sc_ in ((f, 1.35), (f + 8, 1.0)):
                o.scale = (sc_, sc_, sc_); o.keyframe_insert('scale', frame=ff)
            o.scale = (1, 1, 1)
        o.visible_shadow = False

# ------------------------------------------------------------------ camera path
TGT = bpy.data.objects.new("CamTarget", None); link(TGT)
tc_ = cam.constraints.new('TRACK_TO'); tc_.target = TGT; tc_.track_axis = 'TRACK_NEGATIVE_Z'; tc_.up_axis = 'UP_Y'
EYEK = []
def ck(f, loc, tgt, lens=35, cut=False):
    if isinstance(loc, tuple) and loc and loc[0] == 'EYE':
        EYEK.append((f, loc[1], lens)); return
    if isinstance(loc, Rel) and isinstance(tgt, Rel): RELK.append((f, loc.rel, tgt.rel, lens))
    cam.location = loc; TGT.location = tgt; cam.data.lens = lens
    cam.keyframe_insert('location', frame=f); TGT.keyframe_insert('location', frame=f); cam.data.keyframe_insert('lens', frame=f)
class Rel(Vector):
    pass
def Lp(f, dx=0, dy=0, dz=0):
    y_ = LY[min(f, 3708)]; v = Rel((dx, y_ + dy, terrain_h(dx, y_ + dy) + dz)); v.rel = (dx, dy, dz); return v
RELK = []
T = TIN_POS
H = Vector((0, 0, 1.0))
# B1 hook + pull-out
ck(1, T + Vector((0.1, 0.34, 0.24)), T + Vector((0, -0.05, 0.13)), 45)
ck(60, T + Vector((0.18, 0.3, 0.24)), T + Vector((0, -0.05, 0.1)), 45)
ck(140, T + Vector((0.2, 0.17, 0.26)), T + Vector((0, 0, 0.03)), 50)
ck(220, T + Vector((0.22, -0.04, 0.24)), T + Vector((0, 0, 0.02)), 50)
ck(300, T + Vector((0.45, -0.6, 0.3)), T + Vector((0, 0.2, 0.15)), 38)
ck(380, Vector((-1.6, -4.2, 1.6)), Vector((0, 1.5, 1.1)), 30)
ck(440, Vector((-2.8, -6.0, 2.4)), Vector((0, 2.0, 1.2)), 28)
# B2 push back in to the tin, glove dips, 30 pills, gulp, eye
ck(500, Vector((-1.2, -2.6, 1.4)), T + Vector((0, 0, 0.1)), 32)
ck(545, T + Vector((-0.55, -0.2, 0.45)), T + Vector((0, 0, 0.08)), 45)
ck(600, T + Vector((-0.16, 0.24, 0.32)), T + Vector((0, 0, 0.06)), 50)
ck(700, T + Vector((0.2, 0.22, 0.3)), T + Vector((0, 0, 0.06)), 50)
ck(860, T + Vector((0.07, 0.3, 0.5)), T + Vector((0, 0, 0.3)), 50)
ck(990, T + Vector((-0.05, 0.28, 0.52)), T + Vector((0, 0, 0.32)), 50)
ck(1012, Vector((1.0, -0.7, 1.5)), Vector((0, 0, 1.45)), 35)
ck(1030, Vector((0.9, 1.6, 1.85)), Vector((0, 0, 1.55)), 35)          # behind his left shoulder: gulp
ck(1056, Vector((0.6, 0.9, 1.9)), Vector((0, -0.2, 1.7)), 40)
ck(1064, Vector((0.36, 0.55, 1.92)), Vector((0, 0, 1.86)), 45)
ck(1070, Vector((0.34, 0.52, 1.92)), Vector((3.2, -0.6, 1.5)), 45)             # whip pan right
ck(1071, ES + Vector((0.0, -0.06, 0.01)), ES + Vector((-0.09, 0.0, 0.0)), 85)  # (jump) whip lands on the eye
for f, dist in ((1078, 0.052), (1104, 0.036)):
    ck(f, ('EYE', dist), ('EYE', 0), 85)
ck(1110, ES + Vector((0.0, -0.04, 0.0)), ES + Vector((0.0, 0.12, 0.3)), 85)   # quick tilt up
ck(1111, Lp(1111, 0.9, -2.2, 0.9), Lp(1111, 0, -3.0, 1.9), 30)                 # (jump) sky+trees: down to Leo launching
ck(1135, Lp(1135, 1.4, -2.6, 1.3), Lp(1135, 0, 0, 1.0), 28)
JUMPS = [1070, 1110, 3096, 3212]
# B3 chase
ck(1180, Lp(1180, 1.6, -5.0, 1.0), Lp(1180, 0, 3, 1.1), 28)
ck(1260, Lp(1260, 0.6, -1.5, 5.5), Lp(1260, 0, 1.5, 0.8), 24)
ck(1330, Lp(1330, 0.7, 4.0, 1.7), Lp(1330, 0, -2, 1.0), 30)
ck(1440, Lp(1440, -1.2, 8.0, 4.5), Lp(1440, 0, -2, 1.0), 30)
ck(1506, Lp(1506, -2.0, 6.0, 2.0), Lp(1506, 0, 0, 1.0), 30)
# B4 alone
ck(1600, Lp(1600, -2.5, -7.0, 0.6), Lp(1600, 0, 6, 1.2), 30)
ck(1750, Lp(1750, 3.5, 0, 1.4), Lp(1750, 0, 0, 1.0), 32)
ck(1900, Lp(1900, 0, 12, 10), Lp(1900, 0, -4, 0), 26)
ck(2050, Lp(2050, 1.6, -15, 0.5), Lp(2050, 0, 0, 1.0), 32)
# B5 montage
ck(2110, Lp(2110, 2.3, 0.3, 0.9), Lp(2110, 0, -0.3, 0.8), 30)
ck(2250, Lp(2250, 1.8, -3.0, 1.2), Lp(2250, 0, 0, 0.8), 30)
ck(2400, Lp(2400, 1.6, 1.2, 3.8), Lp(2400, 0, -1, 0.6), 28)
ck(2550, Lp(2550, 0.6, -4.0, 0.45), Lp(2550, 0, 0, 0.8), 28)
ck(2646, Lp(2646, 1.2, -9.0, 0.45), Lp(2646, 0, 0, 0.8), 30)
# B6 mine
mineP = Vector((0.1, YM, terrain_h(0.1, YM)))
ck(2700, mineP + Vector((1.6, -7.0, 0.45)), Vector((0, LY[2700], 0.9)), 30)
ck(2786, mineP + Vector((1.5, -6.6, 0.5)), mineP + Vector((0, 0.5, 0.8)), 30)
ck(2800, mineP + Vector((1.5, -6.7, 0.55)), mineP + Vector((0, 0, 3.0)), 28)
ck(2850, mineP + Vector((2.0, -6.0, 2.0)), mineP + Vector((0, 0, 4.5)), 26)
ck(2930, Vector((LIE_LOC[0] + 0.8, YL - 1.5, 3.5)), Vector((LIE_LOC[0], YL - 0.4, 0.2)), 28)
# B7 lying, top-down, push to the eye
ck(3000, Vector((LIE_LOC[0] + 0.3, YL - 0.6, 2.6)), Vector((LIE_LOC[0], YL - 0.5, 0.2)), 32)
ck(3060, Vector((LIE_LOC[0] + 0.1, YL - 0.9, 1.2)), Vector((LIE_LOC[0], YL - 0.8, 0.2)), 40)
HEADW = Vector((LIE_LOC[0] - 1.72 * math.sin(0.5), YL + 1.72 * math.cos(0.5), LIE_LOC[2] + 0.05))
ck(3096, Vector((LIE_LOC[0] + 0.15, YL - 0.9, 1.15)), Vector((LIE_LOC[0] + 3.0, YL - 1.0, 0.3)), 45)  # whip (away from his face)
ck(3097, ES + Vector((0.0, -0.06, 0.01)), ES + Vector((-0.09, 0, 0)), 85)          # (jump)
for f, dist in ((3106, 0.055), (3200, 0.042)):
    ck(f, ('EYE', dist), ('EYE', 0), 85)
ck(3212, ES + Vector((0.0, -0.04, 0.0)), ES + Vector((0.0, 0.2, 0.5)), 85)          # quick tilt up
ck(3213, Vector((LIE_LOC[0] + 0.25, YL - 0.7, 2.2)), Vector((LIE_LOC[0] - 0.4, YL + 2.5, 3.2)), 30)  # (jump) sky+trees
_mid = (Vector(LIE_LOC) + HEADW) / 2
ck(3245, _mid + Vector((0.3, -0.5, 3.0)), _mid + Vector((0, 0, -0.1)), 30)  # down to him lying, waiting
ck(3340, _mid + Vector((0.25, -0.4, 2.6)), _mid + Vector((0, 0, -0.1)), 32)
ck(3381, Vector((LIE_LOC[0] + 0.2, YL - 0.6, 1.5)), Vector((-8, YL + 40, 34)), 30)  # tilt up: plane appears
ck(3400, Vector((LIE_LOC[0] + 0.2, YL - 0.6, 1.6)), Vector((-6, YL + 30, 30)), 30)
ck(3470, Vector((LIE_LOC[0] + 0.2, YL - 0.6, 1.4)), Vector((-2, YL - 5, 22)), 26)
ck(3530, Vector((LIE_LOC[0] + 0.5, YL - 1.5, 0.9)), Vector((3.5, YL - 22, 2.0)), 30)
ck(3570, Vector((LIE_LOC[0] + 0.35, YL - 1.1, 0.5)), Vector((3.4, YL - 12, 1.35)), 30)
ck(3640, Vector((LIE_LOC[0] + 0.3, YL - 1.0, 0.45)), Vector((3.4, YL - 12, 1.3)), 30)
ck(3708, Vector((LIE_LOC[0] + 0.3, YL - 1.05, 0.47)), Vector((3.4, YL - 12, 1.3)), 30)
# follow-cam: dense keys as offsets from Leo, so the camera keeps pace with him between framings
for (f0, c0, t0, l0), (f1, c1, t1, l1) in zip(RELK, RELK[1:]):
    for f in range(f0 + 4, f1, 4):
        u = (f - f0) / (f1 - f0); u = u * u * (3 - 2 * u)
        c = [a + (b - a) * u for a, b in zip(c0, c1)]; t = [a + (b - a) * u for a, b in zip(t0, t1)]
        ck(f, Lp(f, *c), Lp(f, *t), l0 + (l1 - l0) * u)
print("FOLLOW keys", len(RELK))
for f, dist, lens in EYEK:
    sc.frame_set(f); bpy.context.view_layer.update()
    mw = EYE.matrix_world; c = mw.translation.copy(); fwd = (mw.to_3x3() @ Vector((0, -1, 0))).normalized()
    up = (mw.to_3x3() @ Vector((0, 0, 1))).normalized()
    ck(f, c + fwd * dist + up * dist * 0.15, c, lens)
sc.frame_set(1)
for idb in (cam, TGT, cam.data):
    for fc in all_fcurves(idb):
        for k in fc.keyframe_points:
            if int(round(k.co.x)) in JUMPS: k.interpolation = 'CONSTANT'
json.dump(dict(YM=YM, YL=YL, LIE=LIE_LOC), open(SP + '/chars/scene_info.json', 'w'))
# rescuer glove keys: palm toward the lens, coming from the plane side
camE = Vector((LIE_LOC[0] + 0.3, YL - 1.0, 0.45))
RG.rotation_mode = 'XYZ'
_fw = (Vector((3.4, YL - 12, 1.3)) - camE).normalized(); _rt = _fw.cross(Vector((0, 0, 1))).normalized(); _up = _rt.cross(_fw)
for f, d, up in ((3640, 0.95, 0.28), (3680, 0.6, 0.1), (3708, 0.5, 0.06)):
    RG.location = camE + _fw * d - _rt * 0.2 + _up * (up - 0.24); RG.rotation_euler = (math.radians(-90), 0, math.radians(180)); RG.keyframe_insert('location', frame=f); RG.keyframe_insert('rotation_euler', frame=f)

bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("BUILD_OK", OUT, "YM", YM, "YL", YL)
