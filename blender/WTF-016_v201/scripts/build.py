"""WTF-016 v201 build.
  photo mode : blender -b --factory-startup --python build.py -- ASSETS MAIN_RIG WOMAN_RIG KID_BLEND PHOTO_DIR photo     (renders PHOTO_DIR/photo.png + inset.png)
  film mode  : blender -b --factory-startup --python build.py -- ASSETS MAIN_RIG WOMAN_RIG KID_BLEND PHOTO_DIR OUT.blend
Timed to the client VO (timing/WTF-016_VO.words.json): frame = 1 + round(s*60). Plan: blender/director/plans/WTF-016_PLAN.md."""
import bpy, sys, os, math, random, json
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from slib import *
from char import *
import mperf, sets
from sets import BX, SHORE_Y, CANVAS, MAT_POS, canvas_point
V = Vector
A = sys.argv[sys.argv.index('--') + 1:]
AS, MAINB, WOMB, KIDB, PH = [os.path.abspath(a) for a in A[:5]]
MODE = 'photo' if A[5] == 'photo' else 'film'
OUT = os.path.abspath(A[5])
FEND = 2220          # VO ends f2083; the 2 s end card (post overlay) runs f2101-2220 over a moving camera
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc.frame_start, sc.frame_end = 1, FEND; sc.render.fps = 60
SH = {1: (1, 186), 2: (187, 431), 3: (432, 658), 4: (659, 868), 5: (869, 1079), 6: (1080, 1296), 7: (1297, 1513), 8: (1514, 1786), 9: (1787, FEND)}
ROOM_SHOTS = (1, 2, 3, 4, 5, 6, 9)
LOGO = os.path.join(HERE, '..', '..', 'assets', 'brand', 'DaKrasFilms_logo_dark.png')

C_ROOM = coll('ROOM'); C_BEACH = coll('BEACH'); C_CH = coll('CHAR'); C_FAM = coll('FAMILY'); C_DEV = coll('DEVICES')

# ---------------- world: clear aqua sky gradient, no clouds (director rule)
w = bpy.data.worlds.new('Sky'); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links; bg = N['Background']
tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
nrm = N.new('ShaderNodeVectorMath'); nrm.operation = 'NORMALIZE'; L.new(tc.outputs['Generated'], nrm.inputs[0]); L.new(nrm.outputs[0], sep.inputs[0])
cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements
e[0].position = 0.0; e[0].color = (*srgb('#5fe3f0'), 1); e[1].position = 0.5; e[1].color = (*srgb('#0aa6dd'), 1)
L.new(sep.outputs['Z'], cr.inputs[0]); L.new(cr.outputs[0], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.15
# light paths: the camera sees the gradient; lighting from the world is moderate
lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMixShader'); bg2 = N.new('ShaderNodeBackground')
bg2.inputs['Color'].default_value = (*srgb('#bfeef2'), 1); bg2.inputs['Strength'].default_value = 0.6
L.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); L.new(bg2.outputs[0], mx.inputs[1]); L.new(bg.outputs[0], mx.inputs[2])
L.new(mx.outputs[0], N['World Output'].inputs[0])

def area(name, energy, size, loc, tgt, col='#ffffff', C=None, shape='DISK'):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size; l.color = srgb(col); l.shape = shape
    o = bpy.data.objects.new(name, l); (C or C_ROOM).objects.link(o); o.location = loc
    o.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def sun(name, energy, rot, col, C):
    l = bpy.data.lights.new(name, 'SUN'); l.energy = energy; l.color = srgb(col); l.angle = math.radians(3)
    o = bpy.data.objects.new(name, l); C.objects.link(o); o.rotation_euler = [math.radians(a) for a in rot]; return o

# ================= BEACH + FAMILY (used for the photo AND the flashback)
beach = sets.build_beach(AS, C_BEACH)
sets.key_waves(beach['sea_mat'], 1, FEND)
FAMC = BX + V((0.0, 0.0, 0.0))      # family centre in the water (6 m from the shore)

def append_copy(blend, cname, coll_, tag):
    with bpy.data.libraries.load(blend, link=False) as (s, d): d.collections = [c for c in s.collections if c == cname]
    c = d.collections[0]; c.name = cname + tag; coll_.children.link(c)
    # free the base names (the room cast is appended later by name): rename objects, data and materials of this copy
    for o in c.all_objects:
        o.name = o.name.split('.')[0] + tag
        if o.type == 'MESH':
            for sl in o.material_slots:
                if sl.material and not sl.material.name.endswith(tag): sl.material.name = sl.material.name.split('.')[0] + tag
    rig = next(o for o in c.all_objects if o.type == 'ARMATURE')
    body = next(o for o in c.all_objects if o.name.startswith(cname + '_Body'))
    for pb in rig.pose.bones:
        for cn in list(pb.constraints):
            if cn.type in ('IK', 'COPY_ROTATION', 'DAMPED_TRACK', 'TRACK_TO'): pb.constraints.remove(cn)
    for o in list(c.objects):
        if o.type == 'EMPTY': bpy.data.objects.remove(o)
    root = bpy.data.objects.new(cname + tag + '_ROOT', None); c.objects.link(root)
    rig.parent = root
    return root, rig, body, c

def fk(rig, f, rots):
    """armature-space bone rotations (bone, axis, deg) applied on top of rest for the listed bones, keyed."""
    names = sorted({b for b, _, _ in rots}, key=lambda b: mperf.ORDER.index(b) if b in mperf.ORDER else 99)
    mperf.reset(rig, names); mperf.apply_rots(rig, rots)
    for b in names: rig.pose.bones['mixamorig:' + b].keyframe_insert('rotation_quaternion', frame=f)

# young MAIN (photo pose at f1734: right arm half raised, a wave peak at f1626)
YR, YRIG, YBODY, YC = append_copy(MAINB, 'Main', C_FAM, '_Y')
YR.location = FAMC + V((0.0, 0.0, -0.80)); YR.rotation_euler = (0, 0, math.radians(-60))
ARM_HALF = [('RightArm', (1, 0, 0), -95), ('RightForeArm', (1, 0, 0), -50), ('LeftArm', (1, 0, 0), 25)]
ARM_WAVE = [('RightArm', (1, 0, 0), -125), ('RightForeArm', (1, 0, 0), -70), ('LeftArm', (1, 0, 0), 25)]
ARM_WAVE2 = [('RightArm', (1, 0, 0), -125), ('RightForeArm', (1, 0, 0), -35), ('LeftArm', (1, 0, 0), 25)]
for f, p in ((1, ARM_HALF), (1560, ARM_HALF), (1600, ARM_WAVE), (1616, ARM_WAVE2), (1632, ARM_WAVE), (1648, ARM_WAVE2), (1680, ARM_HALF), (1734, ARM_HALF), (FEND, ARM_HALF)):
    fk(YRIG, f, p)
fk(YRIG, 1, [('Head', (0, 0, 1), 0), ('Neck', (0, 1, 0), -18), ('Head', (0, 1, 0), -14)])   # head tipped up toward the drone
set_interp(YRIG, 'BEZIER')
# two daughters, ten years younger: WOMAN copies scaled down (the red/cream rugby stripes = the remembered swimsuit)
G1R, G1RIG, G1B, G1C = append_copy(WOMB, 'Woman', C_FAM, '_G1')
G1R.location = FAMC + V((-1.05, 0.55, -0.52)); G1R.scale = (0.74,) * 3; G1R.rotation_euler = (0, 0, math.radians(-100))
G2R, G2RIG, G2B, G2C = append_copy(WOMB, 'Woman', C_FAM, '_G2')
G2R.location = FAMC + V((-1.95, -0.35, -0.50)); G2R.scale = (0.70,) * 3; G2R.rotation_euler = (0, 0, math.radians(-40))
for o in G2C.all_objects:     # girl 2: coral top
    if o.type == 'MESH':
        for sl in o.material_slots:
            if sl.material and sl.material.name.startswith('Woman_Shirt'):
                m = sl.material.copy(); sl.material = m
                g = next(n for n in m.node_tree.nodes if n.name == 'ShirtSwap')
                g.inputs['Use Original'].default_value = 0.0; g.inputs['Shirt Colour'].default_value = (*srgb('#ff7a59'), 1)
                if 'Pattern Mix' in g.inputs: g.inputs['Pattern Mix'].default_value = 0.0
for rig in (G1RIG, G2RIG):
    fk(rig, 1, [('Neck', (0, 1, 0), -15), ('Head', (0, 1, 0), -12), ('LeftArm', (1, 0, 0), 20), ('RightArm', (1, 0, 0), -20)])
# younger brother: CHILD_TEE (blue tee)
with bpy.data.libraries.load(KIDB, link=False) as (s, d): d.objects = list(s.objects)
KID = d.objects[0]; C_FAM.objects.link(KID); KID.name = 'Brother'
KID.location = FAMC + V((0.95, -0.35, -0.48)); KID.rotation_euler = (0, 0, math.radians(-120)); KID.scale = (1.12,) * 3
km = KID.material_slots[0].material; kn = km.node_tree.nodes; kl = km.node_tree.links; kp = next(n for n in kn if n.type == 'BSDF_PRINCIPLED')
src = [l for l in kl if l.to_socket == kp.inputs['Base Color']][0].from_socket
# recolour the cream tee to bright blue: pixels with high value + low saturation (the tee) -> blue
sp = kn.new('ShaderNodeSeparateColor'); sp.mode = 'HSV'; kl.new(src, sp.inputs[0])
m1 = kn.new('ShaderNodeMapRange'); m1.inputs['From Min'].default_value = 0.55; m1.inputs['From Max'].default_value = 0.72; kl.new(sp.outputs[2], m1.inputs[0])
m2 = kn.new('ShaderNodeMapRange'); m2.inputs['From Min'].default_value = 0.30; m2.inputs['From Max'].default_value = 0.15; kl.new(sp.outputs[1], m2.inputs[0])
mu = kn.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; kl.new(m1.outputs[0], mu.inputs[0]); kl.new(m2.outputs[0], mu.inputs[1])
mxk = kn.new('ShaderNodeMix'); mxk.data_type = 'RGBA'; kl.new(mu.outputs[0], mxk.inputs['Factor']); kl.new(src, mxk.inputs[6])
mxk.inputs[7].default_value = (*srgb('#1f8bff'), 1); kl.new(mxk.outputs[2], kp.inputs['Base Color'])
FAM_FIG = {'main': (YR, V((0, 0, 0))), 'g1': (G1R, None), 'g2': (G2R, None), 'kid': (KID, None)}
# gentle bob for the static kids (S8: 1 cm), foam rings round every body
for o, ph in ((KID, 0.0), (G1R, 1.3), (G2R, 2.1)):
    z0 = o.location.z
    for f in range(1, FEND + 1, 45):
        o.location.z = z0 + 0.012 * math.sin(f / 45 * math.pi + ph); o.keyframe_insert('location', index=2, frame=f)
    if o is KID: pass
fr = sets.foam_ring_mat()
for nm, p, r in (('FoamM', YR.location, 0.55), ('FoamG1', G1R.location, 0.42), ('FoamG2', G2R.location, 0.40), ('FoamK', KID.location, 0.36)):
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=r, fill_type='NGON', location=(p.x, p.y, 0.006)); o = bpy.context.object; o.name = nm
    link_to(o, C_FAM); o.data.materials.append(fr); o.visible_shadow = False
    o.hide_render = True; o.hide_viewport = True     # read as drawn outlines in the test photo: off
# a few other bathers further along (CHILD_TEE copies, not rung), and a swim ring
rr = random.Random(9)
for i, (dx, dy, rz) in enumerate(((-9.5, 2.2, 30), (8.5, 3.0, 200), (12.0, -2.5, 90), (-13.0, -1.0, 150))):
    k = KID.copy(); k.data = KID.data; C_FAM.objects.link(k); k.name = f'Bather{i}'; k.animation_data_clear()
    k.location = FAMC + V((dx, dy, -0.45)); k.rotation_euler = (0, 0, math.radians(rz)); k.scale = (1.0,) * 3
    bpy.ops.mesh.primitive_circle_add(vertices=40, radius=0.34, fill_type='NGON', location=(k.location.x, k.location.y, 0.006))
    o = bpy.context.object; o.name = f'FoamB{i}'; link_to(o, C_FAM); o.data.materials.append(fr); o.visible_shadow = False
    o.hide_render = True; o.hide_viewport = True
bpy.ops.mesh.primitive_torus_add(major_radius=0.42, minor_radius=0.12, location=FAMC + V((8.5, -1.5, 0.03)))
ring = bpy.context.object; ring.name = 'SwimRing'; link_to(ring, C_FAM); ring.data.materials.append(mat_basic('SwimRing', '#ff4f6d', rough=0.3, coat=0.4))
# beach lighting: California sun from the upper left (long readable shadows on the water)
sun('Sun_Beach', 4.2, (38, 0, -35), '#fff4e2', C_BEACH)

# ---------------- the photograph camera (top-down, 16:10)
PH_H = 14.0; PH_LENS = 30.0
PH_C = FAMC + V((2.4, 2.4, 0))          # photo centre: family on the lower-left third, shoreline + beach across the top
PH_CAM_LOC = PH_C + V((0, 0, PH_H))
GW = PH_H * 36 / PH_LENS; GH = GW / 1.6   # ground footprint of the photo (sensor fit horizontal)
def ground_to_uv(p):
    return 0.5 + (p.x - PH_C.x) / GW, 0.5 + (p.y - PH_C.y) / GH
def uv_to_ground(u, v):
    return V((PH_C.x + (u - 0.5) * GW, PH_C.y + (v - 0.5) * GH, 0))
# inset: the family region at 4x density (sharp macro pushes)
INSET = (0.20, 0.46, 0.13, 0.42)   # u0,u1,v0,v1

if MODE == 'photo':
    cam = bpy.data.objects.new('PhotoCam', bpy.data.cameras.new('PhotoCam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = PH_CAM_LOC; cam.rotation_euler = (0, 0, 0); cam.data.lens = PH_LENS; cam.data.sensor_width = 36; cam.data.sensor_fit = 'HORIZONTAL'
    for o in list(C_ROOM.objects): pass
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
    sc.frame_set(1734)
    sc.render.image_settings.file_format = 'PNG'
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 4096, 2560, 100
    if os.environ.get('PHOTO_TEST'):
        sc.render.resolution_percentage = 25; sc.cycles.samples = 16
        sc.render.filepath = os.path.join(PH, 'photo_test.png'); bpy.ops.render.render(write_still=True); sys.exit(0)
    sc.render.filepath = os.path.join(PH, 'photo.png'); bpy.ops.render.render(write_still=True)
    sc.render.resolution_x, sc.render.resolution_y = 4096 * 4, 2560 * 4
    sc.render.use_border = True; sc.render.use_crop_to_border = True
    sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = INSET
    sc.cycles.samples = 32
    sc.render.filepath = os.path.join(PH, 'inset.png'); bpy.ops.render.render(write_still=True)
    json.dump(dict(PH_C=list(PH_C), GW=GW, GH=GH, INSET=INSET), open(os.path.join(PH, 'photo.json'), 'w'))
    print('PHOTO DONE'); sys.exit(0)

exec(open(os.path.join(HERE, 'film.py')).read())
