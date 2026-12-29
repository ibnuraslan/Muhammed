"""WTF-019 v201 "Orcas Smashing a Sunfish": full scene build, timed to the client VO from the start (no retime).
blender -b --factory-startup --python build.py -- MAIN_RIG.blend OUT.blend
Plan: blender/director/plans/WTF-019_PLAN.md (beats moved to the transcript word times in timing/WTF-019_VO.words.json).
VO (s): 0.00 An orca grabbed | 1.10 dead sunfish | 2.24 tail | 2.86 held it in place | 4.00 another orca | 4.80 accelerated
| 6.52 Just before they collided | 8.78 released | 10.80 slam | 11.2 into it | 12.70 thousands of fragments | 13.84 scattered
| 15.52 A younger orca | 16.50 swam into the cloud | 18.18 started eating | 19.00 smaller pieces | 20.50 Scientists believe
| 22.32 preparing bite-sized | 23.94 their young | 24.68 although | 25.64 possibility | 26.58 The orcas | 28.34 fun (28.62 end)
Film: f1-1855 (30.9 s = VO + a 2 s moving end card)."""
import bpy, sys, os, math, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from slib import *
from char import *
from mathutils import Vector, Euler, Matrix, Quaternion
A = sys.argv[sys.argv.index('--') + 1:]
MAINRIG, OUT = A[0], A[1]
ROOT = os.path.dirname(HERE); ASSETS = os.path.join(ROOT, 'assets')
BRAND = os.path.join(ROOT, '..', 'assets', 'brand')
random.seed(19); np.random.seed(19)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
FEND = F(30.9)
sc.frame_start, sc.frame_end = 1, FEND
sc.render.fps = 60; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = 100
sc.render.engine = 'CYCLES'
cy = sc.cycles
cy.samples = 64; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.04; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 12
cy.caustics_reflective = False; cy.caustics_refractive = False; cy.blur_glossy = 1.0
sc.render.use_persistent_data = True
sc.render.use_simplify = True; cy.texture_limit_render = '2048'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.0

C_SET = coll('SET'); C_ANI = coll('ANIMALS'); C_FX = coll('FX'); C_CH = coll('CAST'); C_SRC = coll('FX_SOURCES')
C_SRC.hide_render = True
bpy.context.view_layer.layer_collection.children['FX_SOURCES'].exclude = True

def T(f): return (f - 1) / 60.0
KF = list(range(1, FEND + 2, 2))          # dense keys on odd frames (the preview frames)

# ======================================================================= underwater fog (shader-level, keyed UW switch)
FOG_COL = '#35C8DA'
fogng = bpy.data.node_groups.new('UWFog', 'ShaderNodeTree')
fogng.interface.new_socket('Fac', in_out='OUTPUT', socket_type='NodeSocketFloat')
gN = fogng.nodes; gL = fogng.links
go = gN.new('NodeGroupOutput'); camd = gN.new('ShaderNodeCameraData')
uw = gN.new('ShaderNodeValue'); uw.name = 'UW'; uw.outputs[0].default_value = 1.0
m1 = gN.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; m1.inputs[1].default_value = -1.0 / 26.0
m2 = gN.new('ShaderNodeMath'); m2.operation = 'EXPONENT'
m3 = gN.new('ShaderNodeMath'); m3.operation = 'SUBTRACT'; m3.inputs[0].default_value = 1.0
m4 = gN.new('ShaderNodeMath'); m4.operation = 'MULTIPLY'; m4.inputs[1].default_value = 0.82
m5 = gN.new('ShaderNodeMath'); m5.operation = 'MULTIPLY'
gL.new(camd.outputs['View Distance'], m1.inputs[0]); gL.new(m1.outputs[0], m2.inputs[0]); gL.new(m2.outputs[0], m3.inputs[1])
gL.new(m3.outputs[0], m4.inputs[0]); gL.new(m4.outputs[0], m5.inputs[0]); gL.new(uw.outputs[0], m5.inputs[1]); gL.new(m5.outputs[0], go.inputs[0])

def add_fog(m):
    if not m or not m.use_nodes or m.get('fog'): return
    N = m.node_tree.nodes; L = m.node_tree.links
    out = next((n for n in N if n.type == 'OUTPUT_MATERIAL' and n.is_active_output), None) or next((n for n in N if n.type == 'OUTPUT_MATERIAL'), None)
    if out is None or not out.inputs['Surface'].links: return
    src = out.inputs['Surface'].links[0].from_socket
    g = N.new('ShaderNodeGroup'); g.node_tree = fogng
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*srgb(FOG_COL), 1); e.inputs['Strength'].default_value = 1.0
    mx = N.new('ShaderNodeMixShader')
    L.new(g.outputs[0], mx.inputs[0]); L.new(src, mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
    m['fog'] = 1

T_BREAK = 20.25                           # camera crosses the water surface (rising)
def key_uw():
    for f, v in ((1, 1.0), (F(T_BREAK) - 1, 1.0), (F(T_BREAK), 0.0)):
        uw.outputs[0].default_value = v; uw.outputs[0].keyframe_insert('default_value', frame=f)
    set_interp(fogng, 'CONSTANT')
key_uw()

# ======================================================================= world: aqua water below the horizon, aqua cloudless sky above
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
WN = w.node_tree.nodes; WL = w.node_tree.links
bg = WN['Background']; tc = WN.new('ShaderNodeTexCoord'); sep = WN.new('ShaderNodeSeparateXYZ')
WL.new(tc.outputs['Generated'], sep.inputs[0])
def ramp(stops):
    r = WN.new('ShaderNodeValToRGB'); E = r.color_ramp.elements
    E[0].position, E[0].color = stops[0][0], (*srgb(stops[0][1]), 1); E[1].position, E[1].color = stops[-1][0], (*srgb(stops[-1][1]), 1)
    for p, c in stops[1:-1]:
        e = E.new(p); e.color = (*srgb(c), 1)
    return r
mp = WN.new('ShaderNodeMapRange'); mp.inputs['From Min'].default_value = -1; mp.inputs['From Max'].default_value = 1
WL.new(sep.outputs['Z'], mp.inputs['Value'])
r_uw = ramp([(0.0, '#0B78B8'), (0.42, '#1BA6CF'), (0.5, '#35C8DA'), (0.62, '#7FE3EE'), (1.0, '#E6FCFF')])   # underwater: depth -> surface glow
r_sky = ramp([(0.0, '#1E8FC6'), (0.49, '#2EB3D8'), (0.5, '#B8D8E0'), (0.62, '#7FD6DE'), (1.0, '#2CD3D9')])  # topside: aqua sky, no clouds
WL.new(mp.outputs[0], r_uw.inputs[0]); WL.new(mp.outputs[0], r_sky.inputs[0])
wmix = WN.new('ShaderNodeMix'); wmix.data_type = 'RGBA'; wmix.name = 'UWMIX'
WL.new(r_sky.outputs[0], wmix.inputs[6]); WL.new(r_uw.outputs[0], wmix.inputs[7])
for f, v in ((1, 1.0), (F(T_BREAK) - 1, 1.0), (F(T_BREAK), 0.0)):
    wmix.inputs[0].default_value = v; wmix.inputs[0].keyframe_insert('default_value', frame=f)
set_interp(w.node_tree, 'CONSTANT')
WL.new(wmix.outputs[2], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.15

sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); C_SET.objects.link(sun)
sun.data.energy = 4.2; sun.data.angle = math.radians(6); sun.data.color = (1.0, 0.97, 0.9)
sun.rotation_euler = (math.radians(28), math.radians(-12), math.radians(30))
fill = bpy.data.objects.new('Fill', bpy.data.lights.new('Fill', 'SUN')); C_SET.objects.link(fill)
fill.data.energy = 0.9; fill.data.angle = math.radians(40); fill.data.color = (0.75, 0.95, 1.0)
fill.rotation_euler = (math.radians(120), 0, math.radians(200)); fill.visible_glossy = False if hasattr(fill, 'visible_glossy') else None

# ======================================================================= ocean surface (Ocean modifier, keyed time; no shadow so the deep stays bright)
bpy.ops.mesh.primitive_plane_add(size=2, location=(10, 0, 0)); sea = bpy.context.object; sea.name = 'Sea'; link_to(sea, C_SET)
oc = sea.modifiers.new('Ocean', 'OCEAN'); oc.geometry_mode = 'GENERATE'; oc.resolution = 10; oc.spatial_size = 50
oc.repeat_x = oc.repeat_y = 6; oc.wave_scale = 0.55; oc.wind_velocity = 7.0; oc.choppiness = 0.9; oc.wave_alignment = 0.3; oc.random_seed = 7
oc.time = 1.0; oc.keyframe_insert('time', frame=1); oc.time = 1.0 + FEND / 60.0; oc.keyframe_insert('time', frame=FEND)
set_interp(sea, 'LINEAR')
sea.location = (10 - 150, 0 - 150, 0)
sm = bpy.data.materials.new('SeaWater'); sm.use_nodes = True; p = sm.node_tree.nodes['Principled BSDF']
p.inputs['Base Color'].default_value = (*srgb('#8FF0F2'), 1); p.inputs['Roughness'].default_value = 0.04
p.inputs['Transmission Weight'].default_value = 1.0; p.inputs['IOR'].default_value = 1.33
# from above: part opaque deep-sea blue (stops the underwater hull reading as a white blob); from below: unchanged bright transmission
sN = sm.node_tree.nodes; sL = sm.node_tree.links; so = sN['Material Output']
deep = sN.new('ShaderNodeBsdfPrincipled'); deep.inputs['Base Color'].default_value = (*srgb('#1597C4'), 1); deep.inputs['Roughness'].default_value = 0.06
geo = sN.new('ShaderNodeNewGeometry'); inv_ = sN.new('ShaderNodeMath'); inv_.operation = 'SUBTRACT'; inv_.inputs[0].default_value = 0.7
sL.new(geo.outputs['Backfacing'], inv_.inputs[1]); clp = sN.new('ShaderNodeMath'); clp.operation = 'MAXIMUM'; clp.inputs[1].default_value = 0.0; sL.new(inv_.outputs[0], clp.inputs[0])
smx = sN.new('ShaderNodeMixShader'); sL.new(clp.outputs[0], smx.inputs[0]); sL.new(p.outputs[0], smx.inputs[1]); sL.new(deep.outputs[0], smx.inputs[2])
sL.new(smx.outputs[0], so.inputs['Surface'])
sea.data.materials.append(sm); sea.visible_shadow = False
for poly in sea.data.polygons: poly.use_smooth = True

# ======================================================================= research ship (RCRV, CC-BY), waterline at z=0, starboard side facing the action (-Y)
SHIP_T = Vector((28.0, 21.5, -4.2))
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(ASSETS, 'ship.glb'))
ship_objs = [o for o in bpy.data.objects if o not in before]
SHIP = bpy.data.objects.new('SHIP_ROOT', None); C_SET.objects.link(SHIP)
for o in ship_objs:
    link_to(o, C_SET)
    if o.parent is None: o.parent = SHIP
for o in list(ship_objs):
    if 'Ocean' in o.name: bpy.data.objects.remove(o, do_unlink=True)
SHIP.location = SHIP_T
bpy.context.view_layer.update()
for m in {s.material for o in SHIP.children_recursive if o.type == 'MESH' for s in o.material_slots if s.material}:
    if m.use_nodes:
        pb = m.node_tree.nodes.get('Principled BSDF')
        if pb:
            pb.inputs['Roughness'].default_value = max(0.35, pb.inputs['Roughness'].default_value)
    add_fog(m)

def ray(o, d, dist=60):
    dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, nor, idx, ob, mw = sc.ray_cast(dg, Vector(o), Vector(d).normalized(), distance=dist)
    return (loc, ob.name if ob else None) if hit else (None, None)

# ======================================================================= MAIN on the starboard working deck, at the bulwark
MX = 8.0
deck, dn = ray((MX, 13.0, 12.0), (0, 0, -1)); print('DECK', deck, dn)
bw, bn = ray((MX, 13.0, deck.z + 0.75), (0, -1, 0)); print('BULWARK inner', bw, bn)
top, tn = ray((MX, bw.y - 0.08, deck.z + 3.0), (0, 0, -1)); print('BULWARK top', top, tn)
DECKZ = deck.z; RAILY = bw.y; RAILZ = top.z
MPOS = Vector((MX, RAILY + 0.40, DECKZ))
MR, MRIG, MBODY, MC = append_char(MAINRIG, 'Main', C_CH, 'MAIN_ROOT')
MR.location = MPOS; MR.rotation_euler = (0, 0, math.radians(-90))      # rig forward = local +X -> world -Y (toward the water)
bpy.context.view_layer.update()
MT = add_ik(MRIG, C_CH, 'M')
def wpt(root, local): return root.matrix_world @ Vector(local)
def arm(Tt, root, side, f, local, pole_local, infl=1.0, M3=None):
    loc = wpt(root, local); pole = wpt(root, pole_local)
    if M3 is None: key_ik(Tt, side, f, loc, (0, 0, 0), pole, infl, rot_infl=0.0)
    else: key_ik_m(Tt, side, f, loc, M3, pole, infl)
def hand_rot(fing, palm, side):
    y = Vector(fing).normalized(); z = Vector(palm).normalized() * (1.0 if side == 'L' else -1.0)
    x = y.cross(z).normalized(); z = x.cross(y).normalized()
    return Matrix((x, y, z)).transposed()
def seg(f, pts):
    pts = sorted(pts)
    if f <= pts[0][0]: return pts[0][1]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if f <= b:
            u = (f - a) / (b - a); u = u * u * (3 - 2 * u)
            return tuple(x + (y - x) * u for x, y in zip(va, vb))
    return pts[-1][1]
def idle(rig, f0, f1, look, seed=0.0, step=12):
    for f in range(f0, f1 + 1, step):
        t = f / 60.0 + seed; yaw, pitch, tilt, lean = look(f); br = math.sin(t * 1.6) * 1.2
        key_pose(rig, f, {'Spine': (br * 0.5 + lean * 0.3, yaw * 0.1, math.sin(t * 0.7) * 1.0),
                          'Spine1': (br * 0.5 + lean * 0.35, yaw * 0.15, 0), 'Spine2': (br * 0.3 + lean * 0.35, yaw * 0.2, 0),
                          'Neck': (pitch * 0.4, yaw * 0.35, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.5, tilt * 0.6),
                          'LeftUpLeg': (1.5, 0, 0), 'RightUpLeg': (1.5, 0, 0), 'LeftLeg': (-2.5, 0, 0), 'RightLeg': (-2.5, 0, 0)})
# hands rest flat on the bulwark top (palms down, fingers toward the water), elbows bent, lean forward a little
RAIL_LOCAL_X = (MPOS.y - RAILY) + 0.07          # rig-local forward distance to the rail centre line
HZ = RAILZ - DECKZ + 0.035
FWD = Vector((0, -1, 0)); DOWN = Vector((0, 0, -1))
for sd, yl in (('L', 0.27), ('R', -0.27)):
    M3 = hand_rot(FWD + DOWN * 0.25, DOWN, sd)
    for f in ((1, FEND) if sd == 'L' else (1, F(20.95), F(22.75), FEND)):
        arm(MT, MR, sd, f, (RAIL_LOCAL_X, yl, HZ), (-0.6, yl * 3.0, 0.9), infl=1.0, M3=M3)
    grip(MRIG, 1, sd, 'flat')
# v203 (director 7): "scientists believe the adults...": leans over the rail and POINTS down at the orcas (right hand, index out, arm over the bulwark)
MP = hand_rot(FWD + DOWN * 0.75, DOWN + FWD * 0.2, 'R')
for f, loc in ((F(21.35), (RAIL_LOCAL_X + 0.42, -0.30, HZ + 0.16)), (F(21.9), (RAIL_LOCAL_X + 0.46, -0.24, HZ + 0.12)), (F(22.35), (RAIL_LOCAL_X + 0.44, -0.30, HZ + 0.15))):
    arm(MT, MR, 'R', f, loc, (-0.3, -0.95, 1.0), infl=1.0, M3=MP)
grip(MRIG, F(20.95), 'R', 'flat'); grip(MRIG, F(21.3), 'R', 'point'); grip(MRIG, F(22.45), 'R', 'point'); grip(MRIG, F(22.75), 'R', 'flat')
# look track (yaw +left, pitch +down, tilt, lean): watches the water, reacts on the VO words
M_LOOK = [(1, (0, 25, 0, 8)), (F(20.3), (10, 28, 2, 8)), (F(20.9), (-4, 6, 3, 6)), (F(21.4), (-10, 34, 0, 20)), (F(22.3), (-14, 32, 2, 20)), (F(22.8), (-18, 30, 0, 10)),
          (F(23.6), (-22, 34, -2, 12)), (F(24.7), (-6, 4, 4, 6)), (F(25.6), (6, 0, -6, 4)), (F(26.6), (14, 12, 0, 6)),
          (F(27.3), (24, -6, 0, 2)), (F(28.0), (18, 4, 3, 6)), (F(28.4), (4, -4, 6, 0)), (F(29.4), (0, -2, -4, 2)), (FEND, (-6, 6, 2, 4))]
def m_look(f):   # v203 (director 8): laughs and shakes his head at "for fun" (28.2-30.9 s), shoulders bouncing
    yaw, pitch, tilt, lean = seg(f, M_LOOK); t = (f - 1) / 60.0
    if t > 28.15:
        env = min(1.0, (t - 28.15) / 0.25) * (0.55 + 0.45 * math.cos(max(0.0, t - 28.15) * 1.1) ** 2)
        yaw += 13 * env * math.sin(2 * math.pi * 1.9 * (t - 28.15)); lean += 7 * env * abs(math.sin(2 * math.pi * 2.4 * (t - 28.15))); pitch -= 6 * env
    return (yaw, pitch, tilt, lean)
idle(MRIG, 1, FEND, m_look, seed=0.4, step=4)
face_beats(MBODY, [(1, 'focus', 8), (F(20.4), 'eyeswide', 10), (F(21.0), 'think', 12), (F(22.4), 'focus', 10), (F(23.3), 'warm', 12),
                   (F(24.7), 'think', 10), (F(25.5), 'disbelief', 10), (F(26.6), 'eyeswide', 8), (F(27.2), 'surprise', 8),
                   (F(27.9), 'delight', 8), (F(28.25), 'laugh', 8), (F(29.1), 'grin', 8), (F(29.6), 'laugh', 8), (F(30.3), 'grin', 10)], FEND)
blinks(MBODY, [F(t) for t in (20.6, 22.0, 23.9, 25.2, 26.4, 28.9, 30.0)])
# v203: a real laugh at "for fun": open-mouth "ha-ha" pulses, full smile, brows up (28.25-30.9 s)
_kb = MBODY.data.shape_keys.key_blocks
for k, f in enumerate(range(F(28.3), FEND + 1, 7)):
    for nm, v in (('vis_A', 0.6 if k % 2 == 0 else 0.22), ('smile', 1.0), ('happy', 1.0), ('brows_up', 0.55)):
        _kb[nm].value = v; _kb[nm].keyframe_insert('value', frame=f)
# soft face fill for the topside shots only (MAIN is backlit by the sun)
ffl = bpy.data.objects.new('FaceFill', bpy.data.lights.new('FaceFill', 'AREA')); C_CH.objects.link(ffl)
ffl.data.energy = 70; ffl.data.size = 1.6; ffl.data.color = (1.0, 0.95, 0.88)
ffl.location = MPOS + Vector((0.6, -2.4, 2.3)); ffl.rotation_euler = ((MPOS + Vector((0, 0, 1.55))) - ffl.location).to_track_quat('-Z', 'Y').to_euler()
show_ranges(ffl, [(F(T_BREAK), FEND)])

# ======================================================================= orcas (CC-BY), rigged here: 6-bone spine chain, linear weights
def make_orca(name, length, tint=None):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ASSETS, 'orca.glb'))
    new = [o for o in bpy.data.objects if o not in before]
    mesh = next(o for o in new if o.type == 'MESH')
    mw = mesh.matrix_world.copy(); mesh.parent = None; mesh.matrix_world = mw
    for o in new:
        if o != mesh: bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = mesh; mesh.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    mesh.name = name + '_Body'; link_to(mesh, C_ANI)
    s = length / 160.0
    for v in mesh.data.vertices: v.co *= s
    if tint:
        m = mesh.data.materials[0].copy(); m.name = name + '_mat'; mesh.data.materials[0] = m
        N = m.node_tree.nodes; L = m.node_tree.links; pbsdf = N['Principled BSDF']
        if pbsdf.inputs['Base Color'].links:
            src = pbsdf.inputs['Base Color'].links[0].from_socket
            mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
            L.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*srgb(tint), 1); L.new(mx.outputs[2], pbsdf.inputs['Base Color'])
    for m in mesh.data.materials:
        pb = m.node_tree.nodes.get('Principled BSDF')
        if pb: pb.inputs['Roughness'].default_value = 0.32; pb.inputs['Coat Weight'].default_value = 0.25
        add_fog(m)
    arm_d = bpy.data.armatures.new(name + '_Arm'); rig = bpy.data.objects.new(name + '_Rig', arm_d); C_ANI.objects.link(rig)
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    xs = [74.5, 35, 10, -15, -40, -62, -86]; prev = None; names = []
    for i in range(6):
        b = arm_d.edit_bones.new(f'S{i}'); b.head = (xs[i] * s, 0, 0); b.tail = (xs[i + 1] * s, 0, 0); b.roll = 0
        if prev: b.parent = prev; b.use_connect = True
        prev = b; names.append(b.name)
    bpy.ops.object.mode_set(mode='OBJECT')
    vg = {n: mesh.vertex_groups.new(name=n) for n in names}
    joints = [x * s for x in xs[1:6]]; bl = 7 * s
    for v in mesh.data.vertices:
        x = v.co.x; i = sum(1 for j in joints if x < j)          # segment index 0..5
        wts = {i: 1.0}
        if i > 0 and x > joints[i - 1] - bl:                    # near the joint above (toward the head)
            u = (x - (joints[i - 1] - bl)) / (2 * bl); wts = {i - 1: u, i: 1 - u}
        elif i < 5 and x < joints[i] + bl:
            u = ((joints[i] + bl) - x) / (2 * bl); wts = {i + 1: u, i: 1 - u}
        for k, wt in wts.items():
            if wt > 0: vg[f'S{k}'].add([v.index], min(1.0, wt), 'REPLACE')
    mesh.parent = rig; md = mesh.modifiers.new('Arm', 'ARMATURE'); md.object = rig
    for p_ in mesh.data.polygons: p_.use_smooth = True
    root = bpy.data.objects.new(name + '_ROOT', None); C_ANI.objects.link(root); rig.parent = root
    for pb in rig.pose.bones: pb.rotation_mode = 'XYZ'
    return root, rig, mesh, s

HOLD, HRIG, HBODY, HS = make_orca('Holder', 6.5)
CHG, CRIG, CBODY, CS = make_orca('Charger', 6.9)
JUV, JRIG, JBODY, JS = make_orca('Juvenile', 3.6, tint='#FFE3CC')
MOUTH_L = Vector((71.0, 0, -4.0))        # model units: the gape, just behind the tip

def path_fn(wps):
    ts = [w_[0] for w_ in wps]; fx = pchip(ts, [w_[1][0] for w_ in wps]); fy = pchip(ts, [w_[1][1] for w_ in wps]); fz = pchip(ts, [w_[1][2] for w_ in wps])
    return lambda t: Vector((fx(t), fy(t), fz(t)))
def vel(fn, t, h=1 / 60):
    return (fn(t + h) - fn(t - h)) / (2 * h)
def look_rot(d, roll=0.0):
    d = Vector(d)
    if d.length < 1e-4: d = Vector((1, 0, 0))
    yaw = math.atan2(d.y, d.x); pitch = math.atan2(d.z, math.hypot(d.x, d.y))
    return Euler((roll, -pitch, yaw), 'XYZ')       # model faces +X

def key_orca(root, rig, fpos, frot, t_from, t_to, speed_fn=None, extra_beat=None):
    """keys root loc/rot + tail beat on odd frames inside [t_from, t_to]"""
    phase = 0.0; prev_t = None
    for f in KF:
        t = T(f)
        if t < t_from - 0.05 or t > t_to + 0.05: continue
        p = fpos(t); r = frot(t)
        root.location = p; root.rotation_euler = r
        root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
        sp = speed_fn(t) if speed_fn else vel(fpos, t).length
        freq = 0.55 + 0.11 * min(sp, 9); amp = math.radians(5 + 2.2 * min(sp, 9))
        if extra_beat: amp += math.radians(extra_beat(t))
        if prev_t is not None: phase += 2 * math.pi * freq * (t - prev_t)
        prev_t = t
        for i, k in enumerate((0.0, 0.10, 0.22, 0.34, 0.46, 0.55)):
            pb = rig.pose.bones[f'S{i}']
            pb.rotation_euler = (amp * k * math.sin(phase - 0.55 * i), 0, 0)   # local X == world lateral axis -> vertical beat
            pb.keyframe_insert('rotation_euler', frame=f)

def hide_outside(o_list, ranges):
    for o in o_list: show_ranges(o, ranges)

# ---------------- timing
T_REL = 8.78; T_IMP = 10.95
F_IMP = F(T_IMP)
# ---------------- the holder: jaws on the sunfish tail from frame 1 (yanks in the hook), lets go at "released", swims off deep right
M0 = Vector((1.0, 0.0, -6.0))
def holder_mouth(t):
    pull = min(t, 8.6) / 8.6
    yank = math.exp(-t / 1.6) * math.sin(t * 2 * math.pi * 1.7)
    return M0 + Vector((0.55 * pull + 0.10 * yank, 0.04 * yank, 0.08 * pull + 0.05 * math.sin(t * 1.3)))
def holder_rot_hold(t):
    yank = math.exp(-t / 1.6) * math.sin(t * 2 * math.pi * 1.7)
    return Euler((math.radians(4 * math.sin(t * 0.9)), math.radians(-3 + 2 * math.sin(t * 1.1)), math.radians(180 + 11 * yank + 2.5 * math.sin(t * 1.4))), 'XYZ')
def holder_root_hold(t):
    r = holder_rot_hold(t).to_matrix()
    return holder_mouth(t) - r @ (MOUTH_L * HS)
H_FREE = path_fn([(T_REL - 0.2, holder_root_hold(T_REL - 0.2)), (T_REL + 0.25, holder_root_hold(T_REL - 0.2) + Vector((0.6, 0.5, 0.15))),
                  (9.8, Vector((7.0, 2.5, -7.0))), (11.2, Vector((12.5, 3.5, -9.5))), (12.6, Vector((19.0, 4.0, -10.5))), (14.0, Vector((26.0, 4.0, -11.0)))])
def holder_pos(t): return holder_root_hold(t) if t <= T_REL - 0.2 else H_FREE(t)
def holder_rot(t):
    if t <= T_REL - 0.2: return holder_rot_hold(t)
    a = holder_rot_hold(T_REL - 0.2).to_quaternion(); b = look_rot(vel(H_FREE, max(t, T_REL + 0.1)), roll=math.radians(-25) * min(1, (t - T_REL) / 0.6)).to_quaternion()
    u = min(1.0, (t - (T_REL - 0.2)) / 0.7); u = u * u * (3 - 2 * u)
    return a.slerp(b, u).to_euler('XYZ')
key_orca(HOLD, HRIG, holder_pos, holder_rot, 0, 14.0, speed_fn=lambda t: 2.2 if t < T_REL else vel(holder_pos, t).length,
         extra_beat=lambda t: 6 * math.exp(-t / 1.6))
# the same adult breaches beside the ship for "for fun" (re-enters the scene from the deep, off camera)
BR = path_fn([(24.6, Vector((15.0, 1.5, -9.0))), (25.8, Vector((10.5, 3.8, -5.5))), (26.65, Vector((6.4, 4.9, -1.6))),
              (27.25, Vector((3.6, 5.4, 2.9))), (27.85, Vector((0.9, 5.9, -0.6))), (28.6, Vector((-2.5, 6.0, -5.5))), (30.9, Vector((-10.0, 4.0, -9.0)))])
key_orca(HOLD, HRIG, BR, lambda t: look_rot(vel(BR, t), roll=math.radians(18) * math.sin((t - 26.0) * 2.0)), 24.6, 30.9)
hide_outside([HBODY], [(1, F(14.0)), (F(24.6), FEND)])

# ---------------- the sunfish (CC-BY): dead, limp, tail in the holder's jaws; drifts after the release; shattered on impact
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(ASSETS, 'sunfish.glb'))
SF = next(o for o in bpy.data.objects if o not in before and o.type == 'MESH')
mw = SF.matrix_world.copy(); SF.parent = None; SF.matrix_world = mw
for o in [o for o in bpy.data.objects if o not in before and o != SF]: bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = SF; SF.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
ss = 2.4 / 562.0
tail_tip = Vector((0, -294.0, 0)) * ss
for v in SF.data.vertices: v.co = v.co * ss - tail_tip            # origin at the tail-fin tip
SF.name = 'Sunfish'; link_to(SF, C_ANI); SF.rotation_mode = 'XYZ'
for m in SF.data.materials:
    pb = m.node_tree.nodes.get('Principled BSDF')
    if pb:
        pb.inputs['Roughness'].default_value = 0.45
        if pb.inputs['Base Color'].links:
            src = pb.inputs['Base Color'].links[0].from_socket; N = m.node_tree.nodes
            hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value = 1.25; hs.inputs['Saturation'].default_value = 0.7
            m.node_tree.links.new(src, hs.inputs['Color']); m.node_tree.links.new(hs.outputs['Color'], pb.inputs['Base Color'])
    add_fog(m)
for p_ in SF.data.polygons: p_.use_smooth = True
SF_LEN = 433.0 * ss
SF_MB = Matrix(((0, -1, 0), (0, 0, -1), (1, 0, 0)))   # columns: local X(thin)->world Z, local Y(length)->world -X, local Z(fins)->world -Y
_prev_e = [None]
def _e(roll, pitch, yaw):
    m = Euler((roll, pitch, yaw), 'XYZ').to_matrix() @ SF_MB
    e = m.to_euler('XYZ', _prev_e[0]) if _prev_e[0] else m.to_euler('XYZ'); _prev_e[0] = e; return e
def sf_rot_hold(t):   # lying on its side, limp; yanked side to side with the holder's head in the hook
    yank = math.exp(-t / 1.6) * math.sin(t * 2 * math.pi * 1.7 - 0.6)
    return _e(math.radians(6 * math.sin(t * 1.1 + 0.6)), math.radians(-4 + 3 * math.sin(t * 0.8)), math.radians(-11 * yank + 2 * math.sin(t * 1.4)))
REL_TIP = holder_mouth(T_REL)
def sf_tip(t):
    if t <= T_REL: return holder_mouth(t)
    d = t - T_REL
    return REL_TIP + Vector((-0.35 * (1 - math.exp(-d / 1.2)), 0.05 * d, -0.04 * d))
def sf_rot(t):
    if t <= T_REL: return sf_rot_hold(t)
    d = t - T_REL
    return _e(math.radians(14) * (1 - math.exp(-d)), math.radians(-4 + 5 * (1 - math.exp(-d))), math.radians(7) * math.sin(d * 1.2))
for f in KF:
    t = T(f)
    if t > T_IMP + 0.1: break
    SF.location = sf_tip(t); SF.rotation_euler = sf_rot(t)
    SF.keyframe_insert('location', frame=f); SF.keyframe_insert('rotation_euler', frame=f)
SC = sf_tip(T_IMP) + sf_rot(T_IMP).to_matrix() @ Vector((0, SF_LEN * 0.5, 0))     # body centre at impact
print('SUNFISH centre at impact', SC)
show_ranges(SF, [(1, F_IMP - 1)])

# ---------------- the charger: appears out of the blue haze, accelerates, rams the fish head-first, glides through the cloud
CHEAD = 74.5 * CS
C_PATH = path_fn([(2.8, Vector((-18.5, 9.5, -4.4))), (4.2, Vector((-16.5, 8.2, -4.8))), (5.6, Vector((-14.0, 6.4, -5.2))),
                  (7.2, Vector((-11.0, 4.2, -5.6))), (8.9, Vector((-7.8, 1.7, -5.9))), (10.2, Vector((-5.4, SC.y * 0.4, SC.z))),
                  (T_IMP, SC - Vector((CHEAD - 0.15, 0, 0))), (T_IMP + 0.6, SC + Vector((-CHEAD + 2.6, 0.2, 0.15))),
                  (T_IMP + 1.8, SC + Vector((1.5, 1.2, 0.6))), (T_IMP + 3.2, SC + Vector((5.5, 4.5, 0.2))), (T_IMP + 5.0, SC + Vector((9, 11, -2.5))),
                  (T_IMP + 7.0, SC + Vector((10, 22, -5)))])
key_orca(CHG, CRIG, C_PATH, lambda t: look_rot(vel(C_PATH, t), roll=math.radians(10) * math.sin(t * 0.7)), 2.8, T_IMP + 7.0)
hide_outside([CBODY], [(F(3.75), F(T_IMP + 7.0))])

# ---------------- the juvenile: swims into the cloud, snaps at pieces, later surfaces by the ship and blows
J_PATH = path_fn([(14.6, Vector((-15, 9, -8.5))), (16.2, Vector((-6.5, 3.5, -7.0))), (17.3, Vector((-2.2, 0.8, -6.3))),
                  (18.5, Vector((1.6, -0.4, -5.9))), (19.8, Vector((4.0, 1.5, -4.8))), (21.4, Vector((4.6, 4.6, -2.6))),
                  (22.6, Vector((5.4, 6.5, -0.42))), (24.2, Vector((9.4, 7.0, -0.38))), (25.4, Vector((13.0, 6.2, -2.8))), (27.0, Vector((20, 4, -6))),
                  (28.6, Vector((13.5, 4.4, -3.0))), (29.6, Vector((9.0, 5.7, -0.45))), (30.9, Vector((4.2, 6.1, -0.45)))])
def juv_rot(t):
    r = look_rot(vel(J_PATH, t))
    snap = sum(math.exp(-((t - ts) / 0.12) ** 2) for ts in (17.25, 17.95, 18.45, 19.05))      # head snaps at pieces ("eating")
    r.z += math.radians(14) * snap * math.sin(t * 9); r.y += math.radians(-8) * snap
    if 22.4 < t < 24.4 or t > 29.4: r.y = math.radians(2.0 * math.sin(t * 3)); r.x = 0
    return r
key_orca(JUV, JRIG, J_PATH, juv_rot, 14.6, 30.9)
hide_outside([JBODY], [(F(14.6), FEND)])

# ======================================================================= FX: point-burst node group (fragments, bubbles, splash, specks)
def burst_group():
    ng = bpy.data.node_groups.new('Burst', 'GeometryNodeTree')
    I = ng.interface
    I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    for nm, tp in (('Ctrl', 'NodeSocketObject'), ('Shapes', 'NodeSocketCollection'), ('Drag', 'NodeSocketFloat'), ('Accel', 'NodeSocketVector'), ('Spin', 'NodeSocketFloat')):
        I.new_socket(nm, in_out='INPUT', socket_type=tp)
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; L = ng.links
    gi = N.new('NodeGroupInput'); goo = N.new('NodeGroupOutput')
    oi = N.new('GeometryNodeObjectInfo'); L.new(gi.outputs['Ctrl'], oi.inputs['Object'])
    sx = N.new('ShaderNodeSeparateXYZ'); L.new(oi.outputs['Location'], sx.inputs[0])
    tt = sx.outputs['X']
    def att(name, tp='FLOAT_VECTOR'):
        a = N.new('GeometryNodeInputNamedAttribute'); a.data_type = tp; a.inputs['Name'].default_value = name; return a.outputs['Attribute']
    def math_(op, a, b=None, c=None):
        m = N.new('ShaderNodeMath'); m.operation = op
        for k, x in enumerate((a, b, c)):
            if x is None: continue
            if isinstance(x, (int, float)): m.inputs[k].default_value = x
            else: L.new(x, m.inputs[k])
        return m.outputs[0]
    def vmath(op, a, b=None, scale=None):
        m = N.new('ShaderNodeVectorMath'); m.operation = op
        L.new(a, m.inputs[0])
        if b is not None: L.new(b, m.inputs[1])
        if scale is not None:
            if isinstance(scale, (int, float)): m.inputs['Scale'].default_value = scale
            else: L.new(scale, m.inputs['Scale'])
        return m.outputs['Vector']
    tpos = math_('MAXIMUM', tt, 0.0)
    drag = gi.outputs['Drag']
    # F = (1 - exp(-k t)) / k
    ek = math_('EXPONENT', math_('MULTIPLY', math_('MULTIPLY', drag, -1.0), tpos))
    Fk = math_('DIVIDE', math_('SUBTRACT', 1.0, ek), math_('MAXIMUM', drag, 0.0001))
    disp = vmath('SCALE', att('vel'), scale=Fk)
    acc = vmath('SCALE', gi.outputs['Accel'], scale=math_('MULTIPLY', math_('MULTIPLY', tpos, tpos), 0.5))
    pos = N.new('GeometryNodeInputPosition').outputs[0]
    newp = vmath('ADD', vmath('ADD', pos, disp), acc)
    setp = N.new('GeometryNodeSetPosition'); L.new(gi.outputs['Geometry'], setp.inputs['Geometry']); L.new(newp, setp.inputs['Position'])
    # delete before birth or after life
    life = att('life', 'FLOAT')
    dead = math_('MAXIMUM', math_('LESS_THAN', tt, 0.0), math_('GREATER_THAN', tt, life))
    dl = N.new('GeometryNodeDeleteGeometry'); dl.domain = 'POINT'; L.new(setp.outputs['Geometry'], dl.inputs['Geometry']); L.new(dead, dl.inputs['Selection'])
    ci = N.new('GeometryNodeCollectionInfo'); ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    L.new(gi.outputs['Shapes'], ci.inputs['Collection'])
    ip = N.new('GeometryNodeInstanceOnPoints'); ip.inputs['Pick Instance'].default_value = True
    L.new(dl.outputs['Geometry'], ip.inputs['Points']); L.new(ci.outputs[0], ip.inputs['Instance'])
    vi = N.new('GeometryNodeInputNamedAttribute'); vi.data_type = 'INT'; vi.inputs['Name'].default_value = 'variant'
    L.new(vi.outputs['Attribute'], ip.inputs['Instance Index'])
    aa = N.new('FunctionNodeAxisAngleToRotation'); L.new(att('axis'), aa.inputs['Axis'])
    L.new(math_('ADD', att('phase', 'FLOAT'), math_('MULTIPLY', math_('MULTIPLY', tpos, gi.outputs['Spin']), att('spinr', 'FLOAT'))), aa.inputs['Angle'])
    L.new(aa.outputs[0], ip.inputs['Rotation'])
    L.new(att('size', 'FLOAT'), ip.inputs['Scale'])
    L.new(ip.outputs['Instances'], goo.inputs['Geometry'])
    return ng
BURST = burst_group()

def shape_coll(name, makers):
    c = bpy.data.collections.new(name); C_SRC.children.link(c)
    for k, mk in enumerate(makers):
        o = mk(); o.name = f'{name}_{k:02d}'; link_to(o, c); o.location = (0, 0, 0)
    return c
def rock(mat, seed, sub=1, jitter=0.28, squash=(1, 1, 1)):
    def mk():
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=0.5)
        o = bpy.context.object; rnd = random.Random(seed)
        for v in o.data.vertices:
            v.co *= 1 + rnd.uniform(-jitter, jitter); v.co.x *= squash[0]; v.co.y *= squash[1]; v.co.z *= squash[2]
        for p_ in o.data.polygons: p_.use_smooth = True
        o.data.materials.append(mat); return o
    return mk

def torn(mat, seed):
    import bmesh
    def mk():
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.5); o = bpy.context.object; rnd = random.Random(seed)
        sq = (1.0, rnd.uniform(0.35, 0.6), rnd.uniform(0.6, 0.9))
        for v in o.data.vertices:
            v.co *= 1 + rnd.uniform(-0.45, 0.45); v.co.x *= sq[0]; v.co.y *= sq[1]; v.co.z *= sq[2]
        bm = bmesh.new(); bm.from_mesh(o.data)
        nrm = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        r_ = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=nrm * rnd.uniform(0.0, 0.15), plane_no=nrm, clear_outer=True)
        edges = [e for e in r_['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
        if edges: bmesh.ops.holes_fill(bm, edges=edges)
        bm.to_mesh(o.data); bm.free()
        for p_ in o.data.polygons: p_.use_smooth = rnd.random() < 0.5
        o.data.materials.append(mat); return o
    return mk

def burst_obj(name, pts, vels, sizes, variants, life, shapes, drag, accel, spin, f0):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in pts], [], [])
    n = len(pts)
    def fa(nm, tp, dom_vals):
        a = me.attributes.new(nm, tp, 'POINT'); a.data.foreach_set('vector' if tp == 'FLOAT_VECTOR' else 'value', np.asarray(dom_vals).ravel())
    fa('vel', 'FLOAT_VECTOR', vels); fa('size', 'FLOAT', sizes); fa('variant', 'INT', variants); fa('life', 'FLOAT', life)
    ax = np.random.normal(size=(n, 3)); ax /= np.linalg.norm(ax, axis=1, keepdims=True)
    fa('axis', 'FLOAT_VECTOR', ax); fa('phase', 'FLOAT', np.random.uniform(0, 6.28, n)); fa('spinr', 'FLOAT', np.random.uniform(0.3, 1.0, n))
    o = bpy.data.objects.new(name, me); C_FX.objects.link(o)
    ctrl = bpy.data.objects.new(name + '_T', None); C_FX.objects.link(ctrl)
    ctrl.location.x = -1.0; ctrl.keyframe_insert('location', index=0, frame=1)
    ctrl.location.x = 0.0; ctrl.keyframe_insert('location', index=0, frame=f0)
    ctrl.location.x = (FEND + 60 - f0) / 60.0; ctrl.keyframe_insert('location', index=0, frame=FEND + 60)
    for fc in iter_fcurves(ctrl.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        kp = fc.keyframe_points; kp[0].interpolation = 'CONSTANT'
    ng = BURST.copy(); ng.name = 'Burst_' + name          # Blender 5.2: per-object group copy, inputs set as interface defaults
    soc = {s.name: s for s in ng.interface.items_tree if getattr(s, 'in_out', '') == 'INPUT'}
    soc['Ctrl'].default_value = ctrl; soc['Shapes'].default_value = shapes; soc['Drag'].default_value = float(drag)
    soc['Accel'].default_value = tuple(accel); soc['Spin'].default_value = float(spin)
    md = o.modifiers.new('Burst', 'NODES'); md.node_group = ng
    return o, ctrl

def mat_flesh(name, hexc, rough=0.38, sss=0.0):
    m = mat_basic(name, hexc, rough=rough, coat=0.35)
    add_fog(m); return m
FLESH = [mat_flesh('Flesh_pale', '#EFD6C8', rough=0.6), mat_flesh('Flesh_rose', '#E4B4A4', rough=0.55), mat_flesh('Flesh_white', '#F6EBE2', rough=0.6), mat_flesh('Skin_grey', '#A9B4BA', rough=0.5)]
CH = shape_coll('ChunkShapes', [torn(FLESH[k % 4], 100 + k) for k in range(10)])

# ---- fragments: ~2600 chunks + 1800 fine flecks, burst from the fish body, biased along the ram direction, then drift and sink slowly
rng = np.random.default_rng(19)
def ell_points(n, c, rad):
    p = rng.normal(size=(n, 3)); p /= np.linalg.norm(p, axis=1, keepdims=True); p *= rng.uniform(0, 1, (n, 1)) ** (1 / 3)
    return c + p * np.array(rad)
n1, n2 = 2600, 1800
P1 = ell_points(n1, np.array(SC), (0.85, 1.0, 0.3)); P2 = ell_points(n2, np.array(SC), (0.8, 0.95, 0.28))
def dirs(n, bias):
    d = rng.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d += np.array(bias); d /= np.linalg.norm(d, axis=1, keepdims=True); return d
V1 = dirs(n1, (0.55, 0, 0.1)) * rng.uniform(1.0, 6.5, (n1, 1)); V2 = dirs(n2, (0.4, 0, 0.1)) * rng.uniform(1.5, 8.0, (n2, 1))
S1 = np.clip(rng.lognormal(np.log(0.055), 0.5, n1), 0.02, 0.15); S2 = rng.uniform(0.012, 0.03, n2)
VAR1 = rng.integers(0, 6, n1); big = S1 > 0.085                       # v203: the heavier chunks sink visibly, the small flecks drift
frag, frag_t = burst_obj('Fragments', np.vstack([P1[~big], P2]), np.vstack([V1[~big], V2]), np.concatenate([S1[~big], S2]),
                         np.concatenate([VAR1[~big], rng.integers(6, 10, n2)]), np.full(int((~big).sum()) + n2, 999.0),
                         CH, drag=1.35, accel=(0, 0, -0.035), spin=2.2, f0=F_IMP)
frag2, frag2_t = burst_obj('Fragments_sink', P1[big], V1[big] * 0.8, S1[big] * 1.15, VAR1[big], np.full(int(big.sum()), 999.0),
                         CH, drag=1.6, accel=(0, 0, -0.32), spin=1.4, f0=F_IMP)
show_ranges(frag, [(F_IMP, F(26.0))]); show_ranges(frag2, [(F_IMP, F(26.0))])

# ---- bubbles: hook grab, release, impact, juvenile snaps (rise and wobble), clear glossy spheres
BUB = mat_basic('Bubble', '#E9FDFF', rough=0.05, coat=0.8)
BUB.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 0.85; add_fog(BUB)
BC = shape_coll('BubbleShapes', [rock(BUB, 300 + k, sub=2, jitter=0.04) for k in range(3)])
def bubbles(name, c, n, t0, spread=0.35, up=1.0):
    p = ell_points(n, np.array(c), (spread, spread * 0.6, spread))
    v = rng.normal(size=(n, 3)) * 0.6; v[:, 2] = np.abs(v[:, 2]) + 0.4
    return burst_obj(name, p, v, rng.uniform(0.012, 0.06, n), rng.integers(0, 3, n), rng.uniform(2.5, 5.0, n), BC, drag=2.5, accel=(0, 0, 0.9 * up), spin=1.0, f0=F(t0))
bubbles('Bub_grab', M0 + Vector((-0.1, 0, 0.1)), 160, 0.0)
bubbles('Bub_yank', M0 + Vector((0.2, 0, 0.2)), 90, 1.35)
bubbles('Bub_release', REL_TIP + Vector((0.2, 0, 0.1)), 140, T_REL)
bubbles('Bub_impact', SC, 420, T_IMP, spread=0.8)
for k, ts in enumerate((17.25, 17.95, 18.45, 19.05)):
    bubbles(f'Bub_snap{k}', J_PATH(ts) + look_rot(vel(J_PATH, ts)).to_matrix() @ Vector((1.6, 0, 0)), 40, ts, spread=0.25)
# exhale streams from the blowholes while swimming (supports the action, visible source)
# ---- impact shockwave ring (stylised, bright, 0.35 s) + a small flash disc
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.025, major_segments=64, minor_segments=8)
ring = bpy.context.object; ring.name = 'Shockwave'; link_to(ring, C_FX)
rm = bpy.data.materials.new('ShockRing'); rm.use_nodes = True; rN = rm.node_tree.nodes; rL = rm.node_tree.links
for n_ in list(rN):
    if n_.type == 'BSDF_PRINCIPLED': rN.remove(n_)
tr = rN.new('ShaderNodeBsdfTransparent'); em = rN.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb('#DFFBFF'), 1); em.name = 'E'
ad = rN.new('ShaderNodeAddShader'); rL.new(tr.outputs[0], ad.inputs[0]); rL.new(em.outputs[0], ad.inputs[1]); rL.new(ad.outputs[0], rN['Material Output'].inputs['Surface'])
ring.data.materials.append(rm); ring.location = SC; ring.rotation_euler = (math.radians(90), 0, 0)   # faces the camera (-Y)
for f, s_, e_ in ((F_IMP, 0.3, 1.8), (F_IMP + 8, 2.2, 0.9), (F_IMP + 21, 4.2, 0.0)):
    ring.scale = (s_, s_, s_); ring.keyframe_insert('scale', frame=f); em.inputs['Strength'].default_value = e_; em.inputs['Strength'].keyframe_insert('default_value', frame=f)
bpy.data.objects.remove(ring, do_unlink=True)   # v203: no rings (client highlight rule)

# ---- sunbeams: long soft shafts from the surface (camera-only, emission falloff), underwater beats only
def beam(c, r, L_, tilt, rot):
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r * 0.45, radius2=r, depth=L_, end_fill_type='NOTHING')
    o = bpy.context.object; o.name = 'Sunbeam'; link_to(o, C_FX)
    o.location = c; o.rotation_euler = (math.radians(tilt), 0, math.radians(rot))
    o.visible_diffuse = o.visible_glossy = o.visible_shadow = False; o.visible_transmission = False
    o.data.materials.append(BEAM); return o
BEAM = bpy.data.materials.new('Sunbeam'); BEAM.use_nodes = True; bN = BEAM.node_tree.nodes; bL = BEAM.node_tree.links
for n_ in list(bN):
    if n_.type == 'BSDF_PRINCIPLED': bN.remove(n_)
lw = bN.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
gen = bN.new('ShaderNodeTexCoord'); sxz = bN.new('ShaderNodeSeparateXYZ'); bL.new(gen.outputs['Generated'], sxz.inputs[0])
zz = bN.new('ShaderNodeMath'); zz.operation = 'POWER'; zz.inputs[1].default_value = 2.5; bL.new(sxz.outputs['Z'], zz.inputs[0])
fac = bN.new('ShaderNodeMath'); fac.operation = 'MULTIPLY'; bL.new(zz.outputs[0], fac.inputs[0])
inv = bN.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; bL.new(lw.outputs['Facing'], inv.inputs[1]); bL.new(inv.outputs[0], fac.inputs[1])
st = bN.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; st.inputs[1].default_value = 0.10; bL.new(fac.outputs[0], st.inputs[0])
em2 = bN.new('ShaderNodeEmission'); em2.inputs['Color'].default_value = (*srgb('#F2FFFF'), 1); bL.new(st.outputs[0], em2.inputs['Strength'])
tr2 = bN.new('ShaderNodeBsdfTransparent'); ad2 = bN.new('ShaderNodeAddShader'); bL.new(tr2.outputs[0], ad2.inputs[0]); bL.new(em2.outputs[0], ad2.inputs[1])
bL.new(ad2.outputs[0], bN['Material Output'].inputs['Surface'])
beams = []
for k in range(14):
    c = Vector((random.uniform(-26, 14), random.uniform(2, 16), -16.0))
    beams.append(beam(c, random.uniform(0.6, 1.4), 32.0, random.uniform(-12, -4) + 180, random.uniform(-25, 25)))
hide_outside(beams, [(1, F(T_BREAK) - 1)])

# ---- splashes: juvenile blow (vertical mist plume) + breach exit + re-entry (droplets under gravity) + foam rings
FOAM = mat_basic('Foam', '#FFFFFF', rough=0.3); SPR = mat_basic('Spray', '#F4FFFF', rough=0.15, coat=0.5)
DC = shape_coll('DropShapes', [rock(SPR, 500 + k, sub=1, jitter=0.15) for k in range(3)])
def splash(name, c, n, t0, vup=(3.0, 7.0), vside=1.8, size=(0.03, 0.11), life=(0.8, 1.7)):
    p = ell_points(n, np.array(c), (0.9, 0.9, 0.1))
    d = p - np.array(c); d[:, 2] = 0
    v = d * vside + rng.normal(size=(n, 3)) * 0.4; v[:, 2] = rng.uniform(*vup, n)
    return burst_obj(name, p, v, rng.uniform(*size, n), rng.integers(0, 3, n), rng.uniform(*life, n), DC, drag=0.4, accel=(0, 0, -9.8), spin=3.0, f0=F(t0))
blow_c = J_PATH(23.0) + look_rot(vel(J_PATH, 23.0)).to_matrix() @ Vector((0.55, 0, 0.35))
splash('Blow', Vector((blow_c.x, blow_c.y, 0.25)), 500, 23.0, vup=(3.0, 5.5), vside=0.25, size=(0.012, 0.04), life=(0.6, 1.2))
splash('Breach_exit', BR(26.75) * Vector((1, 1, 0)), 900, 26.75, vup=(2.5, 7.5), vside=2.2)
splash('Breach_entry', BR(27.95) * Vector((1, 1, 0)), 1400, 27.95, vup=(3.0, 9.0), vside=2.8, size=(0.04, 0.14), life=(0.9, 2.0))
def foam_ring(c, t0, r1):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.18, major_segments=48, minor_segments=8)
    o = bpy.context.object; o.name = 'FoamRing'; link_to(o, C_FX); o.data.materials.append(FOAM)
    o.location = (c.x, c.y, 0.02); o.scale = (0.6, 0.6, 0.25)
    rnd = random.Random(int(t0 * 10))
    for v in o.data.vertices: v.co.z *= 1 + rnd.uniform(-0.4, 0.4); v.co.x *= 1 + rnd.uniform(-0.08, 0.08)
    for f, s_ in ((F(t0), 0.5), (F(t0 + 1.5), r1), (F(t0 + 3.5), r1 * 1.3)):
        o.scale = (s_, s_, 0.25); o.keyframe_insert('scale', frame=f)
    show_ranges(o, [(F(t0), FEND)])
# (foam rings dropped after the first test sheet: they read as a white torus)

# ======================================================================= logo: DA KRAS FILMS painted on the starboard hull near MAIN, and on a deck crate
# v203: hull logo removed (client rule Dec 28: no 'DA KRAS FILMS' title anywhere)

# ======================================================================= camera: one continuous move (PCHIP through framings ~1 s apart, Track To, level horizon)
cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera')); C_SET.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 24.0; cam.data.clip_start = 0.05; cam.data.clip_end = 900
tgt = bpy.data.objects.new('CamTarget', None); C_SET.objects.link(tgt)
tc_ = cam.constraints.new('TRACK_TO'); tc_.target = tgt; tc_.track_axis = 'TRACK_NEGATIVE_Z'; tc_.up_axis = 'UP_Y'
MH = lambda: (MR.matrix_world @ (MRIG.matrix_world.inverted() @ MRIG.matrix_world) @ Vector((0, 0, 0)))
MHEAD = MPOS + Vector((0, 0, 1.62))
def chead(t): return C_PATH(t) + look_rot(vel(C_PATH, t)).to_matrix() @ Vector((CHEAD * 0.75, 0, 0))
def chase(t, back, up, side=3.2):
    d = vel(C_PATH, t).normalized(); perp = d.cross(Vector((0, 0, 1))).normalized()     # perp = the charger's right (camera side, -Y)
    return chead(t) - d * back + perp * side + Vector((0, 0, up))
def jhead(t): return J_PATH(t) + look_rot(vel(J_PATH, t)).to_matrix() @ Vector((74.5 * JS * 0.7, 0, 0))
V = Vector
CAM = [  # (t, position, target, lens)
    (0.00, M0 + V((1.6, -3.7, 1.9)), M0 + V((0.05, 0, -0.1)), 30),          # HOOK: jaws clamped on the sunfish tail, mid-yank
    (1.25, M0 + V((-0.5, -3.5, 2.3)), M0 + V((-0.9, 0, -0.1)), 30),           # slide along the limp dead fish
    (2.55, V((2.0, -7.6, -2.0)), V((2.0, 0, -5.8)), 26),                         # wide: holder + fish, hull shadow above
    (3.85, V((5.5, -4.2, -5.0)), V((-6.0, 3.5, -5.4)), 28),                    # holder + fish foreground, the charger coming in the blue                         # pivot: "another orca" far off in the blue
    (5.35, chead(5.35) + V((5.2, -4.4, 0.7)), chead(5.35), 30),                  # in front of the charger, dollying back
    (6.55, chead(6.55) + V((5.0, -4.6, 0.5)), chead(6.55), 30),                  # "accelerated toward it"
    (7.15, V((2.0, -7.2, -4.6)), V((-6.0, 2.0, -5.5)), 26),                       # swing across, clear of the fish
    (7.75, V((16.0, -4.0, -2.6)), V((6.7, -0.4, -5.7)), 26),                     # behind the holder: holder + fish whole, the charger rushing in
    (8.75, V((13.2, -3.6, -2.9)), V((4.6, -0.2, -5.9)), 26),                       # "released": the holder lets go right ahead of it
    (9.90, V((-1.8, -9.0, -5.3)), V((-2.0, 0, -5.9)), 22),                       # side wide: charger closing on the drifting fish
    (T_IMP, SC + V((-0.4, -7.2, 0.45)), SC + V((0, 0, 0)), 24),                  # SLAM
    (12.20, SC + V((1.6, -6.2, 1.3)), SC + V((0.6, 0, 0)), 22),                  # the cloud explodes outward
    (13.70, SC + V((5.8, -1.6, 2.4)), SC + V((0.6, 0.5, 0)), 22),                # orbit right, above the cloud
    (15.20, SC + V((2.8, -6.2, 1.8)), V((-5.5, 3.2, -6.8)), 24),                 # "a younger orca" enters, left
    (16.90, V((-1.8, -4.6, -5.4)), jhead(16.9), 28),                             # into the cloud
    (18.40, jhead(18.4) + V((0.7, -4.3, 0.75)), jhead(18.4), 30),                 # eating the smaller pieces
    (19.55, V((3.6, -5.0, -3.6)), jhead(19.55), 26),                             # start rising with the juvenile
    (20.10, V((5.0, -1.8, -0.55)), jhead(20.0), 26),                      # just under the surface, hull + light above
    (20.45, V((5.3, -1.4, 0.75)), MHEAD + V((0, 0, -0.1)), 28),                  # breaks the surface: the research ship, MAIN at the rail
    (21.60, V((6.4, 4.4, 2.9)), MHEAD, 34),                                      # "Scientists believe"
    (22.35, V((10.6, 7.6, 4.7)), MHEAD + V((-0.5, -1.0, -0.6)), 30),             # up and over, clear of the bulwark
    (23.15, V((9.7, MPOS.y + 1.9, DECKZ + 3.15)), J_PATH(23.0) + V((1.4, 1.5, 1.3)), 24),   # over MAIN's shoulder: the juvenile surfaces and blows
    (23.95, V((9.9, 7.2, 4.4)), MHEAD, 32),                                       # swing out in front of him
    (24.70, V((7.1, 6.6, 3.85)), MHEAD, 40),                                     # "although there's another possibility"
    (25.90, V((-1.4, 0.6, 2.4)), V((4.8, 6.6, 2.4)), 24),                       # wide two-shot: the water bulges beside the ship
    (27.30, V((-1.0, 1.0, 2.9)), V((4.6, 6.6, 2.9)), 24),
    (27.85, V((1.0, 1.5, 3.9)), MHEAD + V((-0.5, -0.5, -0.2)), 28),                       # the breach, MAIN at the rail behind
    (28.30, V((8.4, 7.25, 3.75)), MHEAD + V((0, 0, -0.05)), 34),                 # "for fun": MAIN laughs
    (29.30, V((9.6, 4.6, 5.6)), V((7.4, 8.4, 2.8)), 30),                         # rise
    (30.90, V((11.5, 1.0, 5.2)), V((7.2, 8.2, 2.6)), 28),                        # end card: MAIN at the rail, the juvenile's fin cruising past
]
ts = [c[0] for c in CAM]
fcx = [pchip(ts, [c[1][i] for c in CAM]) for i in range(3)]; ftx = [pchip(ts, [c[2][i] for c in CAM]) for i in range(3)]; fl = pchip(ts, [c[3] for c in CAM])
# ---- v202 (director review): camera overrides blended in ONLY inside two windows (w=0 outside, so every other frame is identical to v201)
def ck(t):
    return next(c for c in CAM if abs(c[0] - t) < 1e-6)
OVR = [  # (t0, t1, ramp, keys)
    (12.20, 16.90, 0.45, [ck(12.20),                                                            # 'scattered through the water': stay on the charger,
        (13.70, V((SC.x + 5.0, -6.5, SC.z + 1.5)), chead(13.70) + V((-1.5, 0, 0)), 26),                          # large in frame, gliding out through the fragments
        (15.20, V((SC.x + 5.5, -5.8, SC.z + 1.0)), chead(15.20) + V((-1.8, 0, 0)), 34),
        (16.10, V((1.2, -6.2, -4.9)), jhead(16.10), 28),                                         # pick up the juvenile coming in
        ck(16.90)]),
    (27.30, 99.0, 0.35, [ck(27.30),                                                             # ending: push in on MAIN's reaction, still moving
        (27.85, V((4.2, 3.2, 3.5)), MHEAD + V((-0.3, -0.4, -0.15)), 30),
        (28.30, V((8.4, 7.0, 3.78)), MHEAD + V((0, 0, -0.05)), 34),                              # "for fun": laughs
        (29.30, V((8.3, 7.3, 3.76)), MHEAD + V((0, 0, -0.02)), 45),
        (30.90, V((7.9, 7.85, 3.78)), MHEAD + V((0, 0, 0.04)), 55)])]                          # end card: face close-up, push still going
OVF = []
for t0, t1, rp, keys in OVR:
    kt = [k[0] for k in keys]
    OVF.append((t0, t1, rp, [pchip(kt, [k[1][i] for k in keys]) for i in range(3)], [pchip(kt, [k[2][i] for k in keys]) for i in range(3)], pchip(kt, [k[3] for k in keys])))
def smooth(u):
    u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
for f in range(1, FEND + 1):
    t = T(f)
    p = Vector([g(t) for g in fcx]); q = Vector([g(t) for g in ftx]); ln = fl(t)
    for t0, t1, rp, ox, otx, ol in OVF:
        if t0 < t < t1:
            w = smooth((t - t0) / rp) * smooth((t1 - t) / rp)
            p = p.lerp(Vector([g(t) for g in ox]), w); q = q.lerp(Vector([g(t) for g in otx]), w); ln = ln + (ol(t) - ln) * w
    if F_IMP <= f < F_IMP + 9:                                   # impact shake (6-9 frames, decaying)
        k = (f - F_IMP); a = 0.06 * math.exp(-k / 3.0)
        p += Vector((a * math.sin(k * 2.7), 0, a * math.cos(k * 3.3)))
    cam.location = p; tgt.location = q; cam.data.lens = ln
    cam.keyframe_insert('location', frame=f); tgt.keyframe_insert('location', frame=f); cam.data.keyframe_insert('lens', frame=f)
# ---- drifting specks (marine snow): fills the water volume, faint, slow drift
SPK = emit_mat('Speck', '#E8FFFF', 0.6); add_fog(SPK)
SPC = shape_coll('SpeckShapes', [rock(SPK, 400, sub=1, jitter=0.1)])
nsp = 7000
Psp = np.column_stack([rng.uniform(-30, 20, nsp), rng.uniform(-14, 16, nsp), rng.uniform(-14, -0.6, nsp)])
CP = np.array([[g(T(f)) for g in fcx] for f in range(1, F(T_BREAK) + 1, 3)])
from numpy.linalg import norm
keep = np.array([norm(CP - q, axis=1).min() > 1.6 for q in Psp]); Psp = Psp[keep]; nsp = len(Psp); print('SPECKS kept', nsp)
spk, spk_t = burst_obj('Specks', Psp, rng.normal(size=(nsp, 3)) * 0.06, rng.uniform(0.006, 0.02, nsp), np.zeros(nsp, int), np.full(nsp, 999.0), SPC, drag=0.0001, accel=(0, 0, 0), spin=0.5, f0=1)
show_ranges(spk, [(1, F(T_BREAK) - 1)])

cam.data.dof.use_dof = False

# ======================================================================= VO strip + render path
sc.sequence_editor_create()
vo = sc.sequence_editor.strips.new_sound('VO', os.path.join(ROOT, 'WTF-019_v203_VO.mp3'), 1, 1) if hasattr(sc.sequence_editor, 'strips') else \
     sc.sequence_editor.sequences.new_sound('VO', os.path.join(ROOT, 'WTF-019_v203_VO.mp3'), 1, 1)
sc.render.filepath = '//render/WTF-019_'
sc.render.image_settings.file_format = 'PNG'
sc.frame_set(1)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT, 'FEND', FEND, 'MAIN', tuple(MPOS), 'rail', RAILY, RAILZ, 'deck', DECKZ)
