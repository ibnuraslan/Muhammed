"""Raft133Days v201, stage 1: the set. Bright noon ocean (Ocean modifier + far sea), sky = client gradient for camera rays
(#2CD3D9 high -> #B8D8E0 at the horizon) with a CC0 pure-sky HDRI for the lighting, the log raft with two posts and the
drying line, the CC-BY props reused from the v101 package (torch, tin, knife, fish, tuna, gulls, shark, ship, boat).
blender -b --factory-startup --python set.py -- V101.blend ASSETS_DIR OUT.blend"""
import bpy, sys, os, math, bmesh, random
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

A = sys.argv[sys.argv.index('--') + 1:]
V101, AS, OUT = A[0], A[1], A[2]
rnd = random.Random(133)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.fps = 60; sc.frame_start = 1; sc.frame_end = 2330
sc.cycles.samples = 64; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass

C_SEA = coll('SEA'); C_RAFT = coll('RAFT'); C_PROPS = coll('PROPS'); C_LIB = coll('LIB'); C_SHIP = coll('SHIP'); C_BOAT = coll('BOAT')

# ---------------- world: gradient for the camera, HDRI for light
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links
for n in list(N): N.remove(n)
out = N.new('ShaderNodeOutputWorld')
tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
env = N.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(AS, 'hdri', 'qwantani_noon_puresky_2k.hdr'))
mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['Generated'], mp.inputs['Vector']); mp.inputs['Rotation'].default_value = (0, 0, math.radians(200))
L.new(mp.outputs[0], env.inputs['Vector'])
bg_l = N.new('ShaderNodeBackground'); bg_l.name = 'SkyLight'; bg_l.inputs['Strength'].default_value = 0.9
L.new(env.outputs['Color'], bg_l.inputs['Color'])
# camera sees the same HDRI (NL-S: no flat gradients), pushed toward the client's aqua (#2CD3D9 family)
hs = N.new('ShaderNodeHueSaturation'); hs.name = 'SkyTint'; hs.inputs['Hue'].default_value = 0.42
hs.inputs['Saturation'].default_value = 1.9; hs.inputs['Value'].default_value = 1.0
L.new(env.outputs['Color'], hs.inputs['Color'])
tint = N.new('ShaderNodeMix'); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'; tint.inputs['Factor'].default_value = 0.3
L.new(hs.outputs['Color'], tint.inputs[6]); tint.inputs[7].default_value = (*srgb('#4FE3E8'), 1)
bg_cam = N.new('ShaderNodeBackground'); bg_cam.name = 'SkyCam'; bg_cam.inputs['Strength'].default_value = 2.4
L.new(tint.outputs[2], bg_cam.inputs['Color'])
lp = N.new('ShaderNodeLightPath'); mix = N.new('ShaderNodeMixShader')
L.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac']); L.new(bg_l.outputs[0], mix.inputs[1]); L.new(bg_cam.outputs[0], mix.inputs[2])
L.new(mix.outputs[0], out.inputs['Surface'])

# sun (warm key, high noon-ish from camera-left/front so faces are lit)
sd = bpy.data.lights.new('Sun', 'SUN'); sd.energy = 4.2; sd.angle = math.radians(1.2); sd.color = srgb('#FFF1DC')
sun = bpy.data.objects.new('Sun', sd); C_SEA.objects.link(sun); sun.rotation_euler = (math.radians(38), math.radians(-14), math.radians(-58))

# ---------------- sea
M_SEA = bpy.data.materials.new('Sea'); M_SEA.use_nodes = True
Ns = M_SEA.node_tree.nodes; Ls = M_SEA.node_tree.links
P = Ns['Principled BSDF']; P.inputs['Base Color'].default_value = (*srgb('#0A8C99'), 1)
P.inputs['Roughness'].default_value = 0.06; P.inputs['IOR'].default_value = 1.333
P.inputs['Transmission Weight'].default_value = 0.92; P.inputs['Specular IOR Level'].default_value = 0.45
# foam from the ocean modifier's "foam" attribute
at = Ns.new('ShaderNodeAttribute'); at.attribute_name = 'foam'
fr = Ns.new('ShaderNodeMapRange'); fr.inputs['From Min'].default_value = 0.35; fr.inputs['From Max'].default_value = 0.9
L_ = Ls.new(at.outputs['Fac'], fr.inputs['Value'])
foam = Ns.new('ShaderNodeBsdfPrincipled'); foam.inputs['Base Color'].default_value = (0.92, 0.97, 0.98, 1); foam.inputs['Roughness'].default_value = 0.5
mxs = Ns.new('ShaderNodeMixShader'); Ls.new(fr.outputs['Result'], mxs.inputs['Fac'])
Ls.new(P.outputs[0], mxs.inputs[1]); Ls.new(foam.outputs[0], mxs.inputs[2])
Ls.new(mxs.outputs[0], Ns['Material Output'].inputs['Surface'])

bpy.ops.mesh.primitive_plane_add(size=2)
oc = bpy.context.active_object; oc.name = 'Ocean'; link(oc, C_SEA)
om = oc.modifiers.new('Ocean', 'OCEAN')
om.geometry_mode = 'GENERATE'; om.resolution = 11; om.spatial_size = 40; om.repeat_x = 5; om.repeat_y = 5
om.wave_scale = 0.30; om.choppiness = 1.1; om.wind_velocity = 9.0; om.wave_alignment = 0.35; om.wave_direction = 0.6
om.use_foam = True; om.foam_layer_name = 'foam'; om.foam_coverage = 0.25; om.random_seed = 7
om.time = 1.0
oc.location = (-100, -100, -0.10)
oc.cycles.use_motion_blur = False   # deformation blur on the 1.5 M-vertex sea doubled the render time   # GENERATE builds from the origin corner: centre the 200 m tile on the raft
om.keyframe_insert('time', frame=1)
om.time = 1.0 + 2330 / 60 * 0.9; om.keyframe_insert('time', frame=2330)
for fc in iter_fcurves(oc.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
oc.data.materials.append(M_SEA)
for p in oc.data.polygons: p.use_smooth = True
# far sea out to the horizon (same material, flat), and a bright teal "deep" floor so looking down reads turquoise
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=3000)
me = bpy.data.meshes.new('SeaFar'); bm.to_mesh(me); bm.free()
M_FAR = M_SEA.copy(); M_FAR.name = 'SeaFar'; me.materials.append(M_FAR)
_pf = M_FAR.node_tree.nodes['Principled BSDF']; _pf.inputs['Roughness'].default_value = 0.16
far = bpy.data.objects.new('SeaFar', me); C_SEA.objects.link(far); far.location = (0, 0, -0.35)
M_DEEP = bpy.data.materials.new('Deep'); M_DEEP.use_nodes = True
pd = M_DEEP.node_tree.nodes['Principled BSDF']; pd.inputs['Base Color'].default_value = (*srgb('#0FA7B0'), 1)
pd.inputs['Emission Color'].default_value = (*srgb('#13B5BC'), 1); pd.inputs['Emission Strength'].default_value = 0.35; pd.inputs['Roughness'].default_value = 1
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=400)
me = bpy.data.meshes.new('Deep'); bm.to_mesh(me); bm.free(); me.materials.append(M_DEEP)
deep = bpy.data.objects.new('Deep', me); C_SEA.objects.link(deep); deep.location = (0, 0, -3.6)

# ---------------- raft rig (everything on the raft is parented to it; gentle keyed bob)
RR = bpy.data.objects.new('RaftRig', None); C_RAFT.objects.link(RR); RR.empty_display_size = 1.5

def append_objects(names):
    with bpy.data.libraries.load(V101, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n in names]
    return [o for o in dst.objects if o]

def descendants_names(root_names):
    """names of the roots and all their children in the v101 file (read through a temp library load)"""
    with bpy.data.libraries.load(V101, link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = [o for o in dst.objects if o]
    keep = set()
    def add(o):
        keep.add(o.name)
        for c in o.children: add(c)
    for o in objs:
        if o.name in root_names: add(o)
    return objs, keep

ROOTS = ['Raft', 'Torch', 'WaterTin', 'Knife', 'SmallFish', 'Tuna', 'Gull', 'GullStand', 'Shark', 'CargoShip', 'RescueBoat']
objs, keep = descendants_names(ROOTS)
for o in objs:
    if o.name in keep:
        C_LIB.objects.link(o)
    else:
        bpy.data.objects.remove(o)
for n in ROOTS:
    o = bpy.data.objects[n]; o.animation_data_clear()
    for c in o.children_recursive:
        if c.animation_data and c.type != 'ARMATURE': c.animation_data_clear()
        c.hide_render = False; c.hide_viewport = False
    o.hide_render = False; o.hide_viewport = False
print('ROOTS', {n: (tuple(round(v, 2) for v in bpy.data.objects[n].location), tuple(round(v, 2) for v in bpy.data.objects[n].scale)) for n in ROOTS})
for n in ROOTS:
    o = bpy.data.objects[n]; o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0)
    target = {'Raft': C_RAFT, 'CargoShip': C_SHIP, 'RescueBoat': C_BOAT}.get(n, C_PROPS)
    for x in [o] + list(o.children_recursive): link(x, target)

def world_bbox(root):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for c in [root] + list(root.children_recursive):
        if c.type == 'MESH' and not c.hide_render:
            ce = c.evaluated_get(dg); me = ce.to_mesh()
            mw = ce.matrix_world
            vs = me.vertices
            step = max(1, len(vs) // 3000)
            pts += [mw @ vs[i].co for i in range(0, len(vs), step)]
            ce.to_mesh_clear()
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx

bpy.context.view_layer.update()
for n in ROOTS:
    mn, mx = world_bbox(bpy.data.objects[n]); print('BBOX', n, tuple(round(v, 2) for v in mn), tuple(round(v, 2) for v in mx))

# raft: 2.5 m x ~2.6 m deck, logs along X, top at z = 0.16
raft = bpy.data.objects['Raft']
mn, mx = world_bbox(raft); size = mx - mn
print('raft size', size)
s = 2.6 / max(size.x, size.y)
raft.scale = (raft.scale.x * s, raft.scale.y * s, raft.scale.z * s * 1.4)
bpy.context.view_layer.update(); mn, mx = world_bbox(raft)
raft.location -= Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mx.z - 0.16))
raft.parent = RR
bpy.context.view_layer.update(); mn, mx = world_bbox(raft); print('RAFT', mn, mx)
sc['raft_min'] = list(mn); sc['raft_max'] = list(mx)

# props to real sizes (longest evaluated dimension), resting on z=0 at the origin, in LIB until the film places them
TARGET = {'Torch': 0.20, 'WaterTin': 0.36, 'Knife': 0.24, 'SmallFish': 0.24, 'Tuna': 1.0, 'Gull': 0.45, 'GullStand': 0.45,
          'Shark': 2.1, 'CargoShip': 120.0, 'RescueBoat': 11.0}
for n, t in TARGET.items():
    o = bpy.data.objects[n]; mn, mx = world_bbox(o); d = max(mx - mn)
    o.scale = o.scale * (t / d); bpy.context.view_layer.update(); mn, mx = world_bbox(o)
    o.location -= Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
    bpy.context.view_layer.update(); mn, mx = world_bbox(o)
    print('PROP', n, tuple(round(v, 3) for v in (mx - mn)))
    sc['dim_' + n] = list(mx - mn)

# bob: slow pitch/roll/heave, deterministic (keyed every 10 frames, smooth)
for f in range(1, 2331, 10):
    t = f / 60
    RR.location = (0, 0, 0.025 * math.sin(t * 1.3) + 0.012 * math.sin(t * 2.9 + 1))
    RR.rotation_euler = (math.radians(1.4 * math.sin(t * 1.1 + 0.5)), math.radians(1.1 * math.sin(t * 0.9 + 2.0)), 0)
    RR.keyframe_insert('location', frame=f); RR.keyframe_insert('rotation_euler', frame=f)

# ---------------- posts + drying line (rope) at the back edge of the raft (+X side is the bow; line runs along Y at x = -1.0)
M_POST = bpy.data.materials.new('PostWood'); M_POST.use_nodes = True
pn = M_POST.node_tree.nodes; pl = M_POST.node_tree.links; pp = pn['Principled BSDF']
img = bpy.data.images.load(os.path.join(AS, 'worn_planks', 'textures', 'worn_planks_diff_1k.jpg'))
ti = pn.new('ShaderNodeTexImage'); ti.image = img; pl.new(ti.outputs['Color'], pp.inputs['Base Color']); pp.inputs['Roughness'].default_value = 0.8
def post(name, x, y, h=1.55):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.045, radius2=0.038, depth=h)
    for v in bm.verts: v.co.z += h / 2; v.co.x += rnd.uniform(-0.003, 0.003)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(M_POST)
    bpy.ops.object.select_all(action='DESELECT')
    o = bpy.data.objects.new(name, me); C_RAFT.objects.link(o); o.location = (x, y, 0.12); o.parent = RR
    uv = o.data.uv_layers.new()
    return o
LINE_X = -0.60; POST_Y = 1.12
pA = post('PostL', LINE_X, POST_Y); pB = post('PostR', LINE_X, -POST_Y)
M_ROPE = bpy.data.materials.new('Rope'); M_ROPE.use_nodes = True
pr = M_ROPE.node_tree.nodes['Principled BSDF']; pr.inputs['Base Color'].default_value = (*srgb('#C9B38A'), 1); pr.inputs['Roughness'].default_value = 0.85
def rope(name, pts, r=0.006):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new(name, cu); C_RAFT.objects.link(o); cu.materials.append(M_ROPE); o.parent = RR
    return o
LINE_Z = 1.62
LINE_PTS = [(LINE_X, POST_Y - 2 * POST_Y * k / 20, LINE_Z - 0.10 * math.sin(math.pi * k / 20)) for k in range(21)]
rope('DryLine', LINE_PTS)
sc['line_pts'] = [list(p) for p in LINE_PTS]
# rope coil on the deck (bow-left corner)
cpts = []
for k in range(5 * 40 + 1):
    a = 2 * math.pi * k / 40; rr = 0.13 - 0.004 * (k // 40)
    cpts.append((0.75 + rr * math.cos(a), 0.78 + rr * math.sin(a), 0.175 + 0.012 * (k // 40) + 0.004 * math.sin(a * 3)))
rope('RopeCoil', cpts, 0.007)

# fishing line coil (thin, by the coil) is made in the film stage
print('SET objects', len(bpy.data.objects))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False)
print('SET_DONE', OUT)
