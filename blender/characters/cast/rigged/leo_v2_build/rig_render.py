"""Leo Hartley rig check: 6 clean test poses on the Tripo skeleton, front + 3/4 renders.
Character faces +X, left = +Y, up = +Z (armature space == world, armature unrotated).
"""
import bpy, sys, math, os
import os as _os2
from mathutils import Vector, Matrix, Quaternion

argv = sys.argv[sys.argv.index('--') + 1:]
GLB, OUT = argv[0], argv[1]
ONLY = argv[2].split(',') if len(argv) > 2 and argv[2] else None
SAMPLES = int(argv[3]) if len(argv) > 3 else 48
CLOSE = len(argv) > 4 and argv[4] == 'close'
os.makedirs(OUT, exist_ok=True)

if GLB.endswith('.blend'):
    bpy.ops.wm.open_mainfile(filepath=GLB)
    arm = bpy.data.objects['Leo_Rig']; body = bpy.data.objects['Leo_Body']
    if _os2.environ.get('DQS'): body.modifiers['Armature'].use_deform_preserve_volume = True
    import os as _o
    if _o.environ.get('NONORM'): exec(open(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)),'nonorm_all.py')).read())
    for o in bpy.data.objects:
        if o.name.startswith('Leo_HI') or o.name.startswith('BAKE'):
            o.hide_render = True
    for o in list(bpy.context.scene.objects):
        if o.type in ('LIGHT','CAMERA'): bpy.data.objects.remove(o)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=GLB)
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    body = next(o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o != body:
            o.hide_render = True; o.hide_viewport = True
sc = bpy.context.scene
vl = bpy.context.view_layer
P = arm.pose.bones
REST_FOOT_Z = min(arm.data.bones['L_Foot'].head_local.z, arm.data.bones['R_Foot'].head_local.z)
SCALE0 = arm.scale.copy(); arm.scale = (1,1,1)


def upd():
    vl.update()


def reset():
    for pb in P:
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Quaternion()
        pb.location = Vector(); pb.scale = Vector((1, 1, 1))
    arm.location = Vector()
    upd()


def rot(name, axis, deg):
    """Rotate bone about its head by deg around an armature-space axis (applied after parents)."""
    pb = P[name]
    m = pb.matrix.copy()
    h = m.translation.copy()
    R = Matrix.Rotation(math.radians(deg), 4, Vector(axis).normalized())
    pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ m
    upd()


def aim(name, target):
    """Swing bone so head->tail points along target (armature space), minimal rotation, no twist added."""
    pb = P[name]
    d = (pb.tail - pb.head).normalized()
    q = d.rotation_difference(Vector(target).normalized())
    m = pb.matrix.copy(); h = m.translation.copy()
    pb.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ m
    upd()


def bend(name, deg, toward):
    """Hinge bend: rotate bone so its direction moves toward `toward` by deg."""
    pb = P[name]
    d = (pb.tail - pb.head).normalized()
    ax = d.cross(Vector(toward).normalized())
    rot(name, ax, deg)


def twist(name, deg):
    pb = P[name]
    rot(name, (pb.tail - pb.head), deg)


def keep_world(name, mat):
    P[name].matrix = mat; upd()


def fist(side, amt=1.0):
    """Curl fingers toward the palm using rest-space local rotations."""
    n = Vector((0, -1, 0)) if side == 'L' else Vector((0, 1, 0))  # palm faces the thigh at rest
    tgt = 0.5 * (arm.data.bones[f'{side}_Mid2'].head_local + arm.data.bones[f'{side}_Index2'].head_local) + n * 0.012
    for f, angs in (('Index', (80, 95, 70)), ('Mid', (85, 95, 70)), ('Ring', (85, 95, 70)),
                    ('Pinky', (85, 95, 70)), ('Thumb', (25, 40, 35))):
        for i, a in enumerate(angs, 1):
            b = arm.data.bones[f'{side}_{f}{i}']
            d = (b.tail_local - b.head_local).normalized()
            toward = n if f != 'Thumb' else (tgt - b.head_local).normalized()
            ax_arm = d.cross(toward).normalized()
            ax_loc = b.matrix_local.to_3x3().inverted() @ ax_arm
            P[b.name].rotation_quaternion = Quaternion(ax_loc, math.radians(a * amt))
    upd()


def ground():
    upd()
    z = min(P['L_Foot'].head.z, P['R_Foot'].head.z, P['L_ToeBase'].tail.z + 0.06, P['R_ToeBase'].tail.z + 0.06)
    arm.location.z += REST_FOOT_Z - z
    upd()

# ---------------- poses ----------------

def pose_A():  # T-pose
    for s, y in (('L', 1), ('R', -1)):
        aim(f'{s}_Upperarm', (0, y, 0.02))
        aim(f'{s}_Forearm', (0, y, 0.02))
        aim(f'{s}_Hand', (0, y, 0.0))


def pose_B():  # both arms overhead
    for s, y in (('L', 1), ('R', -1)):
        rot(f'{s}_Clavicle', (1, 0, 0), 18 * y)
        aim(f'{s}_Upperarm', (0, 0.22 * y, 1))
        aim(f'{s}_Forearm', (0, 0.12 * y, 1))
        aim(f'{s}_Hand', (0, 0.08 * y, 1))


def pose_C():  # deep squat
    rot('Waist', (0, 1, 0), 18)
    rot('Spine01', (0, 1, 0), 10)
    rot('Head', (0, 1, 0), -20)
    for s, y in (('L', 1), ('R', -1)):
        fm = P[f'{s}_Foot'].matrix.copy()
        aim(f'{s}_Thigh', (1, 0.22 * y, -0.12))
        aim(f'{s}_Calf', (-0.55, 0.05 * y, -1))
        keep_world(f'{s}_Foot', Matrix.Translation(P[f'{s}_Foot'].head) @ fm.to_3x3().to_4x4())
        aim(f'{s}_Upperarm', (1, 0.12 * y, -0.05))
        aim(f'{s}_Forearm', (1, 0.05 * y, 0.05))
    ground()


def pose_D():  # 60 deg torso + head turn (to his left), 30 torso + 30 neck/head
    for b, a in (('Waist', 10), ('Spine01', 10), ('Spine02', 10), ('Head', 30)):
        rot(b, (0, 0, 1), a)


def pose_E():  # elbows 120 deg, fists, forearm/wrist roll 60 deg
    for s, y in (('L', 1), ('R', -1)):
        aim(f'{s}_Upperarm', (0.25, 0.25 * y, -1))
        bend(f'{s}_Forearm', 120, (1, -0.15 * y, 0))
        # pronate: roll hand 60 deg about the forearm axis (palms turn down / toward camera-inward)
        fa = P[f'{s}_Forearm']
        rot(f'{s}_Hand', (fa.tail - fa.head) * y, -60)
        fist(s)


def pose_F():  # walking stride: left leg forward, right arm forward
    rot('Waist', (0, 0, 1), -6); rot('Spine02', (0, 0, 1), -6)
    fmL = P['L_Foot'].matrix.copy(); fmR = P['R_Foot'].matrix.copy()
    aim('L_Thigh', (0.45, 0.05, -1))
    aim('L_Calf', (0.12, 0.0, -1))
    keep_world('L_Foot', Matrix.Translation(P['L_Foot'].head) @ (Matrix.Rotation(math.radians(-12), 3, 'Y') @ fmL.to_3x3()).to_4x4())
    aim('R_Thigh', (-0.32, -0.05, -1))
    aim('R_Calf', (-0.7, -0.03, -1))
    keep_world('R_Foot', Matrix.Translation(P['R_Foot'].head) @ (Matrix.Rotation(math.radians(30), 3, 'Y') @ fmR.to_3x3()).to_4x4())
    aim('R_Upperarm', (0.38, -0.12, -1)); bend('R_Forearm', 30, (1, 0, 0))
    aim('L_Upperarm', (-0.32, 0.12, -1)); bend('L_Forearm', 15, (1, 0, 0))
    ground()


def pose_G():  # arms 45 deg down from horizontal
    for s, y in (('L', 1), ('R', -1)):
        aim(f'{s}_Upperarm', (0, y * 0.7071, -0.7071)); aim(f'{s}_Forearm', (0, y * 0.7071, -0.7071)); aim(f'{s}_Hand', (0, y * 0.7071, -0.7071))


def pose_H():  # arms straight forward
    for s, y in (('L', 1), ('R', -1)):
        aim(f'{s}_Upperarm', (1, 0.12 * y, 0)); aim(f'{s}_Forearm', (1, 0.05 * y, 0)); aim(f'{s}_Hand', (1, 0.03 * y, 0))


POSES = [('A', 'T-pose', pose_A), ('B', 'Arms overhead', pose_B), ('C', 'Deep squat', pose_C),
         ('D', '60deg torso+head turn', pose_D), ('E', 'Elbows 120 + fists', pose_E), ('F', 'Walk stride', pose_F), ('R', 'Rest', lambda: None), ('G', 'Arms 45 down', pose_G), ('H', 'Arms forward', pose_H)]

# ---------------- scene ----------------
sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 540, 960
sc.render.resolution_percentage = 100
sc.render.use_stamp = False
sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.file_format = 'PNG'

w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputWorld')
tc = nt.nodes.new('ShaderNodeTexCoord')
sep = nt.nodes.new('ShaderNodeSeparateXYZ')
ramp = nt.nodes.new('ShaderNodeValToRGB')
def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1]
ramp.color_ramp.elements[0].color = srgb('0E8FCF')
ramp.color_ramp.elements[1].color = srgb('5CCFF5')
lp = nt.nodes.new('ShaderNodeLightPath')
amb = nt.nodes.new('ShaderNodeBackground'); amb.inputs[0].default_value = (0.75, 0.85, 0.95, 1); amb.inputs[1].default_value = 0.55
bg = nt.nodes.new('ShaderNodeBackground')
mix = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(tc.outputs['Window'], sep.inputs[0])
nt.links.new(sep.outputs['Y'], ramp.inputs[0])
nt.links.new(ramp.outputs['Color'], bg.inputs[0])
nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs[0])
nt.links.new(amb.outputs[0], mix.inputs[1])
nt.links.new(bg.outputs[0], mix.inputs[2])
nt.links.new(mix.outputs[0], out.inputs[0])

def area(name, loc, size, energy):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = energy
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 0.55)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

area('Key', (2.2, 0.9, 1.3), 2.5, 160)
area('Fill', (2.0, -1.4, 0.8), 3.0, 70)
area('Rim', (-1.5, 0.0, 1.6), 2.0, 60)

cam_d = bpy.data.cameras.new('Cam'); cam_d.type = 'ORTHO'
cam = bpy.data.objects.new('Cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam


def frame(view, close=None):
    upd()
    ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    bb = [body.matrix_world @ Vector(c) for c in ev.bound_box]
    ang = {'front': 0, 'q34': math.radians(40), 'side': math.radians(70)}[view]
    dirv = Vector((math.cos(ang), math.sin(ang), 0))
    if close:
        c, half_h = close
    else:
        c = sum(bb, Vector()) / 8
        # extent in camera plane
        right = Vector((0, 0, 1)).cross(dirv).normalized()
        xs = [(p - c).dot(right) for p in bb]; zs = [p.z for p in bb]
        c.z = (max(zs) + min(zs)) / 2
        half_h = max((max(zs) - min(zs)) / 2, max(abs(x) for x in xs) * 960 / 540) * 1.12
    cam_d.ortho_scale = half_h * 2  # vertical sensor fit
    cam_d.sensor_fit = 'VERTICAL'
    cam.location = c + dirv * 4
    cam.rotation_euler = (-dirv).to_track_quat('-Z', 'Y').to_euler()


CLOSEUPS_SH = {k: [('sh_front', 'Spine02', 0.15, 'front'), ('sh_34', 'Spine02', 0.15, 'q34'), ('sh_side', 'L_Upperarm', 0.10, 'side')] for k in 'ABGH'}
CLOSEUPS = {  # pose -> list of (tag, bone for centre, half-height, view)
    'A': [('shoulders', 'Spine02', 0.16, 'front')],
    'B': [('armpitL', 'L_Upperarm', 0.12, 'q34'), ('shoulders', 'Head', 0.2, 'front'), ('shoulders34', 'Head', 0.2, 'q34')],
    'C': [('knees', 'L_Calf', 0.2, 'q34'), ('hips', 'Pelvis', 0.2, 'front')],
    'D': [('neck', 'Head', 0.14, 'front'), ('neck34', 'Head', 0.14, 'q34')],
    'E': [('rfist', 'R_Hand', 0.07, 'front'), ('rfistS', 'R_Hand', 0.07, 'q34'), ('lfist', 'L_Hand', 0.07, 'front'), ('wristL', 'L_ForearmTwist01', 0.09, 'q34'),('hands', 'L_Hand', 0.13, 'front'), ('hands34', 'L_Hand', 0.13, 'q34'), ('elbows', 'Spine02', 0.2, 'q34')],
    'R': [('chest', 'Spine01', 0.2, 'front'), ('rhand', 'R_Hand', 0.08, 'front'), ('lhand', 'L_Hand', 0.08, 'q34')],
    'F': [('legs', 'Pelvis', 0.3, 'q34'), ('legsF', 'Pelvis', 0.3, 'front')],
}

for key, label, fn in POSES:
    if ONLY and key not in ONLY:
        continue
    reset(); fn(); upd()
    if CLOSE:
        lst = CLOSEUPS_SH.get(key, []) if _os2.environ.get('SHOULDERS') else CLOSEUPS.get(key, [])
        for tag, bn, hh, view in lst:
            c = arm.matrix_world @ P[bn].head
            sc.render.resolution_x, sc.render.resolution_y = 720, 960
            frame(view, (c.copy(), hh))
            sc.render.filepath = os.path.join(OUT, f'close_{key}_{tag}.png')
            bpy.ops.render.render(write_still=True)
        continue
    for view in ('front', 'q34'):
        frame(view)
        sc.render.filepath = os.path.join(OUT, f'pose_{key}_{view}.png')
        bpy.ops.render.render(write_still=True)
        print('RENDERED', key, view, flush=True)
