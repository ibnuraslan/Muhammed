"""WTF-016 v203 build (director full audit + client rules of Dec 28).
  photo mode : blender -b --factory-startup --python build.py -- ASSETS PHOTO_DIR photo   (renders the print + outline masks)
  film mode  : blender -b --factory-startup --python build.py -- ASSETS PHOTO_DIR OUT.blend
ASSETS holds main_rig/woman_rig/older_rig/second_rig/kid_rig .blend, ph/ (Poly Haven) and glb/ (Sketchfab CC-BY).
Timed to the client VO (timing/WTF-016_VO.words.json): frame = 1 + round(s*60)."""
import bpy, sys, os, math, random, json
from mathutils import Vector, Matrix, Euler, Quaternion
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from slib import *
from char import *
import mperf, sets, walk
from sets import BX, SHORE_Y, CANVAS, MAT_POS, canvas_point
V = Vector
A = sys.argv[sys.argv.index('--') + 1:]
AS, PH = [os.path.abspath(a) for a in A[:2]]
MODE = 'photo' if A[2] == 'photo' else 'film'
OUT = os.path.abspath(A[2])
RIG = {k: os.path.join(AS, f'{k}_rig.blend') for k in ('main', 'woman', 'older', 'second', 'kid')}
FEND = 2220
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc.frame_start, sc.frame_end = 1, FEND; sc.render.fps = 60
C_ROOM = coll('ROOM'); C_BEACH = coll('BEACH'); C_CH = coll('CHAR'); C_FAM = coll('FAMILY'); C_DEV = coll('DEVICES'); C_X = coll('EXTRA')

# ---------------- world: clear aqua sky, no clouds (#2CD3D9 edges, #B8D8E0 glow)
w = bpy.data.worlds.new('Sky'); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links; bg = N['Background']
tc = N.new('ShaderNodeTexCoord'); nrm = N.new('ShaderNodeVectorMath'); nrm.operation = 'NORMALIZE'; L.new(tc.outputs['Generated'], nrm.inputs[0])
sep = N.new('ShaderNodeSeparateXYZ'); L.new(nrm.outputs[0], sep.inputs[0])
cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements
e[0].position = 0.0; e[0].color = (*srgb('#b8e8ee'), 1); e[1].position = 0.45; e[1].color = (*srgb('#2cd3d9'), 1)
L.new(sep.outputs['Z'], cr.inputs[0]); L.new(cr.outputs[0], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.15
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

def darken_hair(prefix):
    """MAIN's hair must read near-black (checklist)"""
    for m in bpy.data.materials:
        if m.name.startswith(prefix) and 'Hair' in m.name and not m.get('_dark'):
            m['_dark'] = 1
            Nn = m.node_tree.nodes; Ll = m.node_tree.links; Pp = next((n for n in Nn if n.type == 'BSDF_PRINCIPLED'), None)
            if not Pp: continue
            lk = [l for l in Ll if l.to_node == Pp and l.to_socket.name == 'Base Color']
            if lk:
                s2 = lk[0].from_socket; m2 = Nn.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'MULTIPLY'; m2.inputs['Factor'].default_value = 1.0
                Ll.new(s2, m2.inputs[6]); m2.inputs[7].default_value = (*srgb('#2b2420'), 1); Ll.new(m2.outputs[2], Pp.inputs['Base Color'])
            Pp.inputs['Sheen Weight'].default_value = 0.0; Pp.inputs['Specular IOR Level'].default_value = 0.3

def append_copy(blend, cname, coll_, tag):
    """append a cast collection under new names (frees the base names for the main room cast)"""
    with bpy.data.libraries.load(blend, link=False) as (s, d): d.collections = [c for c in s.collections if c == cname]
    c = d.collections[0]; c.name = cname + tag; coll_.children.link(c)
    for o in c.all_objects:
        o.name = o.name.split('.')[0] + tag
        if o.type == 'MESH':
            for sl in o.material_slots:
                if sl.material and not sl.material.name.endswith(tag): sl.material.name = sl.material.name.split('.')[0] + tag
    rig = next(o for o in c.all_objects if o.type == 'ARMATURE')
    body = next(o for o in c.all_objects if o.type == 'MESH' and '_Body' in o.name)
    for pb in rig.pose.bones:
        for cn in list(pb.constraints):
            if cn.type in ('IK', 'COPY_ROTATION', 'DAMPED_TRACK', 'TRACK_TO'): pb.constraints.remove(cn)
    for o in list(c.objects):
        if o.type == 'EMPTY': bpy.data.objects.remove(o)
    root = bpy.data.objects.new(cname + tag + '_ROOT', None); c.objects.link(root); rig.parent = root
    return root, rig, body, c

def append_kid(coll_, tag):
    with bpy.data.libraries.load(RIG['kid'], link=False) as (s, d): d.objects = [n for n in s.objects]
    rig = mesh = None
    for o in d.objects:
        coll_.objects.link(o)
        if o.type == 'ARMATURE': rig = o
        else: mesh = o
        o.name = o.name.split('.')[0] + tag
    root = bpy.data.objects.new('Kid' + tag + '_ROOT', None); coll_.objects.link(root); rig.parent = root
    return root, rig, mesh

def shirt_colour(c_, hexc):
    for o in c_.all_objects:
        if o.type == 'MESH':
            for sl in o.material_slots:
                if sl.material and 'Shirt' in sl.material.name:
                    m = sl.material.copy(); sl.material = m
                    g = next((n for n in m.node_tree.nodes if n.name == 'ShirtSwap'), None)
                    if g:
                        g.inputs['Use Original'].default_value = 0.0; g.inputs['Shirt Colour'].default_value = (*srgb(hexc), 1)
                        if 'Pattern Mix' in g.inputs: g.inputs['Pattern Mix'].default_value = 0.0

def fk(rig, f, rots):
    names = sorted({b for b, _, _ in rots}, key=lambda b: mperf.ORDER.index(b) if b in mperf.ORDER else 99)
    mperf.reset(rig, names); mperf.apply_rots(rig, rots)
    for b in names: rig.pose.bones['mixamorig:' + b].keyframe_insert('rotation_quaternion', frame=f)

def kid_rot(rig, f, rots):
    for b, (x, y, z) in rots.items():
        pb = rig.pose.bones[b]; pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Euler((math.radians(x), math.radians(y), math.radians(z)), 'XYZ').to_quaternion()
        pb.keyframe_insert('rotation_quaternion', frame=f)

# ================= BEACH + the family ten years earlier (the photograph's scene)
beach = sets.build_beach(AS, C_BEACH)
sets.key_waves(beach['sea_mat'], 1, FEND)
FAMC = BX + V((0.0, 0.0, 0.0))
FACE = -90.0          # the family faces the drone (sea side, -Y): faces read in the print
YR, YRIG, YBODY, YC = append_copy(RIG['main'], 'Main', C_FAM, '_Y'); darken_hair('Main_Hair')
YR.location = FAMC + V((0.0, 0.0, -0.80)); YR.rotation_euler = (0, 0, math.radians(FACE + 8))
WAVE_A = [('RightArm', (1, 0, 0), -120), ('RightForeArm', (1, 0, 0), -55), ('LeftArm', (1, 0, 0), 22), ('Neck', (0, 1, 0), -10), ('Head', (0, 1, 0), -12)]
WAVE_B = [('RightArm', (1, 0, 0), -120), ('RightForeArm', (1, 0, 0), -25), ('LeftArm', (1, 0, 0), 22), ('Neck', (0, 1, 0), -10), ('Head', (0, 1, 0), -12)]
for f in range(1, FEND + 1, 24):
    fk(YRIG, f, WAVE_A if (f // 24) % 2 == 0 else WAVE_B)
set_interp(YRIG, 'BEZIER')
G1R, G1RIG, G1B, G1C = append_copy(RIG['woman'], 'Woman', C_FAM, '_G1')     # older girl: red/cream striped swimsuit top
G1R.location = FAMC + V((-1.0, 0.35, -0.66)); G1R.scale = (0.76,) * 3; G1R.rotation_euler = (0, 0, math.radians(FACE - 14))
G2R, G2RIG, G2B, G2C = append_copy(RIG['woman'], 'Woman', C_FAM, '_G2')     # younger girl: coral swimsuit top
G2R.location = FAMC + V((-1.75, -0.15, -0.62)); G2R.scale = (0.70,) * 3; G2R.rotation_euler = (0, 0, math.radians(FACE - 25))
shirt_colour(G2C, '#ff6f61')
for rig in (G1RIG, G2RIG):
    fk(rig, 1, [('Neck', (0, 1, 0), -14), ('Head', (0, 1, 0), -12), ('LeftArm', (1, 0, 0), 14), ('RightArm', (1, 0, 0), -14)])
KYR, KYRIG, KYM = append_kid(C_FAM, '_Y')                                   # the younger brother (same boy as today)
KYR.location = FAMC + V((0.95, -0.25, -0.50)); KYR.scale = (0.88,) * 3; KYR.rotation_euler = (0, 0, math.radians(FACE + 20))
kid_rot(KYRIG, 1, {'Arm.L': (0, 0, 25), 'Arm.R': (0, 0, -10), 'Head': (0, -12, 0)})
FAM_FIG = {'man': YR, 'brother': KYR, 'girl1': G1R, 'girl2': G2R}
for o, ph in ((KYR, 0.0), (G1R, 1.3), (G2R, 2.1)):
    z0 = o.location.z
    for f in range(1, FEND + 1, 45):
        o.location.z = z0 + 0.012 * math.sin(f / 45 * math.pi + ph); o.keyframe_insert('location', index=2, frame=f)
sun('Sun_Beach', 4.2, (38, 0, -35), '#fff4e2', C_BEACH)

# ---------------- the photograph camera: oblique aerial from the drone over the water (16:10)
PH_LENS = 35.0
PH_CAM_LOC = FAMC + V((0.9, -10.5, 8.4)); PH_TGT = FAMC + V((0.2, 1.6, 0.4))
PHOTO_CAM = bpy.data.objects.new('PhotoCam', bpy.data.cameras.new('PhotoCam')); sc.collection.objects.link(PHOTO_CAM)
PHOTO_CAM.location = PH_CAM_LOC; PHOTO_CAM.rotation_euler = (PH_TGT - PH_CAM_LOC).to_track_quat('-Z', 'Y').to_euler()
PHOTO_CAM.data.lens = PH_LENS; PHOTO_CAM.data.sensor_width = 36; PHOTO_CAM.data.sensor_fit = 'HORIZONTAL'
PW, PHH = 5120, 3200
def photo_uv(p):
    """world point -> (u, v) on the print (same camera, 16:10)"""
    sc.render.resolution_x, sc.render.resolution_y = PW, PHH
    co = world_to_camera_view(sc, PHOTO_CAM, p); return co.x, co.y

if MODE == 'photo':
    sc.camera = PHOTO_CAM
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 40; sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
    sc.frame_set(1); sc.render.image_settings.file_format = 'PNG'
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = PW, PHH, 100
    if os.environ.get('PHOTO_TEST'):
        sc.render.resolution_percentage = 25; sc.cycles.samples = 12
        sc.render.filepath = os.path.join(PH, 'photo_test.png'); bpy.ops.render.render(write_still=True); sys.exit(0)
    if not os.environ.get('MASK_ONLY'):
        sc.render.filepath = os.path.join(PH, 'photo.png'); bpy.ops.render.render(write_still=True)
    # outline masks: each figure alone in white emission on black (everything else hidden), quarter size
    white = emit_mat('MaskWhite', '#ffffff', 1.0)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.0; bg2.inputs['Strength'].default_value = 0.0
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.cycles.samples = 4; sc.cycles.use_denoising = False
    sc.render.resolution_percentage = 30
    figs = {'man': YC.all_objects, 'girls': list(G1C.all_objects) + list(G2C.all_objects), 'brother': [KYM]}
    allm = [o for o in bpy.data.objects if o.type == 'MESH']
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT']: o.hide_render = True
    for name, objs in figs.items():
        keep = {o for o in objs if o.type == 'MESH'}
        black = emit_mat('MaskBlack', '#000000', 0.0)
        for o in allm:
            occl = o.name in ('Sea', 'BeachSand')          # the water hides what is under it
            o.hide_render = (o not in keep) and not occl
            if occl:
                for sl in o.material_slots: sl.link = 'OBJECT'; sl.material = black
            if o in keep:
                for sl in o.material_slots: sl.link = 'OBJECT'; sl.material = white
        sc.render.filepath = os.path.join(PH, f'mask_{name}.png'); bpy.ops.render.render(write_still=True)
    json.dump(dict(cam=list(PH_CAM_LOC), tgt=list(PH_TGT), lens=PH_LENS), open(os.path.join(PH, 'photo.json'), 'w'))
    print('PHOTO DONE'); sys.exit(0)

exec(open(os.path.join(HERE, 'film.py')).read())
