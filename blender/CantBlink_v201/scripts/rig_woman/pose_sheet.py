"""Rig check renders for the cast v2 rigs (Mixamo names): poses front + 3/4, joint close-ups, shirt-swap demo.
args: blend PREFIX outdir mode(poses|close|swap) samples [only] [res_w]"""
import bpy, sys, math, os
from mathutils import Vector, Matrix, Quaternion
a = sys.argv[sys.argv.index('--') + 1:]
BL, P, OUT, MODE = a[0], a[1], a[2], a[3]; SAMPLES = int(a[4])
ONLY = a[5].split(',') if len(a) > 5 and a[5] else None
RESW = int(a[6]) if len(a) > 6 else 540
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=BL)
sc = bpy.context.scene; vl = bpy.context.view_layer
for o in list(sc.objects):
    if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
arm = bpy.data.objects[P + '_Rig']; PB = arm.pose.bones; BB = arm.data.bones
meshes = [o for o in sc.objects if o.type == 'MESH' and not o.hide_render]
R = 'mixamorig:'
def nm(base, s=''): return R + {'L': 'Left', 'R': 'Right', '': ''}[s] + base
def upd(): vl.update()
def reset():
    for pb in PB:
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = Quaternion(); pb.location = Vector(); pb.scale = Vector((1, 1, 1))
    arm.location = Vector(); upd()
REST_FOOT_Z = min(BB[nm('Foot', 'L')].head_local.z, BB[nm('Foot', 'R')].head_local.z)
def rot(name, axis, deg):
    pb = PB[name]; m = pb.matrix.copy(); h = m.translation.copy()
    pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, Vector(axis).normalized()) @ Matrix.Translation(-h) @ m; upd()
def aim(name, target):
    pb = PB[name]; d = (pb.tail - pb.head).normalized(); q = d.rotation_difference(Vector(target).normalized())
    m = pb.matrix.copy(); h = m.translation.copy()
    pb.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ m; upd()
def bend(name, deg, toward):
    pb = PB[name]; d = (pb.tail - pb.head).normalized(); rot(name, d.cross(Vector(toward).normalized()), deg)
def keep_world(name, mat): PB[name].matrix = mat; upd()
def palm_dir(s):
    """Rest-space palm normal of a hand (points from the back of the hand into the palm)."""
    h = BB[nm('Hand', s)]; u = (h.tail_local - h.head_local).normalized()
    t = BB[nm('HandThumb1', s)].head_local; i_ = BB[nm('HandIndex1', s)].head_local; p_ = BB[nm('HandPinky1', s)].head_local
    v = (i_ - p_).normalized()
    nrm = u.cross(v).normalized()
    # thumb sits on the palm side of the index-pinky line
    if (t - (i_ + p_) / 2).dot(nrm) < 0: nrm = -nrm
    return nrm
def fist(side, amt=1.0):
    n = palm_dir(side)
    tgt = 0.5 * (BB[nm('HandMiddle2', side)].head_local + BB[nm('HandIndex2', side)].head_local) + n * 0.02
    for f, angs in (('Index', (85, 100, 75)), ('Middle', (90, 100, 75)), ('Ring', (90, 100, 75)), ('Pinky', (90, 100, 75)), ('Thumb', (25, 40, 45))):
        for i, ang in enumerate(angs, 1):
            b = BB[nm('Hand%s%d' % (f, i), side)]
            d = (b.tail_local - b.head_local).normalized()
            toward = n if f != 'Thumb' else (tgt - b.head_local).normalized()
            ax_arm = d.cross(toward).normalized()
            ax_loc = b.matrix_local.to_3x3().inverted() @ ax_arm
            PB[b.name].rotation_quaternion = Quaternion(ax_loc, math.radians(ang * amt))
    upd()
def ground():
    upd()
    z = min(PB[nm('Foot', 'L')].head.z, PB[nm('Foot', 'R')].head.z, PB[nm('ToeBase', 'L')].tail.z + 0.05, PB[nm('ToeBase', 'R')].tail.z + 0.05)
    arm.location.z += REST_FOOT_Z - z; upd()

def fingers_relax(side, amt):
    fist(side, amt)
def pose_rest(): pass
def pose_sit():
    for s, y in (('L', 1), ('R', -1)):
        fm = PB[nm('Foot', s)].matrix.copy()
        aim(nm('UpLeg', s), (1, 0.10 * y, 0.0)); aim(nm('Leg', s), (0.0, 0.03 * y, -1))
        keep_world(nm('Foot', s), Matrix.Translation(PB[nm('Foot', s)].head) @ fm.to_3x3().to_4x4())
        aim(nm('Arm', s), (0.30, 0.10 * y, -1)); aim(nm('ForeArm', s), (1, -0.22 * y, -0.50)); aim(nm('Hand', s), (1, -0.10 * y, -0.45))
        fingers_relax(s, 0.25)
    ground()
def pose_type():
    for s, y in (('L', 1), ('R', -1)):
        aim(nm('Arm', s), (0.22, 0.10 * y, -1)); aim(nm('ForeArm', s), (1, -0.12 * y, 0.02))
        fa = PB[nm('ForeArm', s)]; aim(nm('Hand', s), (1, -0.05 * y, 0.04))
        h = PB[nm('Hand', s)]; rot(nm('Hand', s), (h.tail - h.head), 80 * y)
        fingers_relax(s, 0.12)
def pose_point():
    aim(nm('Arm', 'R'), (1, -0.35, 0.0)); aim(nm('ForeArm', 'R'), (1, -0.30, 0.03)); aim(nm('Hand', 'R'), (1, -0.28, 0.0))
    fist('R', 1.0)
    for k in (1, 2, 3): PB[nm('HandIndex%d' % k, 'R')].rotation_quaternion = Quaternion()
    upd()
    aim(nm('Arm', 'L'), (0.05, 0.18, -1)); aim(nm('ForeArm', 'L'), (0.25, 0.12, -1)); fingers_relax('L', 0.25)
    rot(nm('Head'), (0, 0, 1), -12)
def pose_walk():
    rot(nm('Hips'), (0, 0, 1), -6); rot(nm('Spine2'), (0, 0, 1), 8)
    fmL = PB[nm('Foot', 'L')].matrix.copy(); fmR = PB[nm('Foot', 'R')].matrix.copy()
    aim(nm('UpLeg', 'L'), (0.42, 0.05, -1)); aim(nm('Leg', 'L'), (0.10, 0.0, -1))
    keep_world(nm('Foot', 'L'), Matrix.Translation(PB[nm('Foot', 'L')].head) @ (Matrix.Rotation(math.radians(-10), 3, 'Y') @ fmL.to_3x3()).to_4x4())
    aim(nm('UpLeg', 'R'), (-0.30, -0.05, -1)); aim(nm('Leg', 'R'), (-0.65, -0.03, -1))
    keep_world(nm('Foot', 'R'), Matrix.Translation(PB[nm('Foot', 'R')].head) @ (Matrix.Rotation(math.radians(28), 3, 'Y') @ fmR.to_3x3()).to_4x4())
    aim(nm('Arm', 'R'), (0.35, -0.15, -1)); bend(nm('ForeArm', 'R'), 30, (1, 0, 0))
    aim(nm('Arm', 'L'), (-0.30, 0.15, -1)); bend(nm('ForeArm', 'L'), 15, (1, 0, 0))
    fingers_relax('L', 0.25); fingers_relax('R', 0.25)
    ground()
PILLOW = [None]
def pose_lie():
    for s, y in (('L', 1), ('R', -1)):
        aim(nm('Arm', s), (0.0, 0.20 * y, -1)); aim(nm('ForeArm', s), (0.10, 0.12 * y, -1)); fingers_relax(s, 0.25)
    rot(nm('Neck'), (0, 1, 0), 10); rot(nm('Head'), (0, 1, 0), 8)
    # lay the rig on its back (head toward -X, face up), back on the floor (z=0), head on a pillow
    arm.rotation_euler = (0, math.radians(-90), 0); upd()
    zb = min((o.matrix_world @ v.co).z for o in meshes if o.name.endswith(('_Shirt', '_Trousers')) for v in list(o.data.vertices)[::7])
    arm.location.z -= zb - 0.0; upd()
    PILLOW[0].hide_render = False
POSES = [('rest', 'Rest', pose_rest), ('sit', 'Seated, hands on lap', pose_sit), ('type', 'Typing at a desk', pose_type),
         ('point', 'Right arm raised, pointing', pose_point), ('walk', 'Walk stride', pose_walk), ('lie', 'Lying on back, head on pillow', pose_lie)]
# ---------------- scene ----------------
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = RESW, int(RESW * 16 / 9); sc.render.use_stamp = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = -0.2
def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1]
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear()
o_ = nt.nodes.new('ShaderNodeOutputWorld'); tc = nt.nodes.new('ShaderNodeTexCoord')
mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (-0.5, -0.5, 0)
nt.links.new(tc.outputs['Window'], mp.inputs['Vector'])
ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; nt.links.new(mp.outputs[0], ln.inputs[0])
mx_ = nt.nodes.new('ShaderNodeMath'); mx_.operation = 'MULTIPLY'; mx_.inputs[1].default_value = 1.5; nt.links.new(ln.outputs['Value'], mx_.inputs[0])
rp = nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.interpolation = 'EASE'
rp.color_ramp.elements[0].color = srgb('5CCFF5'); rp.color_ramp.elements[1].color = srgb('0E8FCF'); rp.color_ramp.elements[0].position = 0.05
nt.links.new(mx_.outputs[0], rp.inputs[0])
lp = nt.nodes.new('ShaderNodeLightPath'); amb = nt.nodes.new('ShaderNodeBackground'); amb.inputs[0].default_value = (0.75, 0.85, 0.95, 1); amb.inputs[1].default_value = 0.55
bg = nt.nodes.new('ShaderNodeBackground'); mx = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(rp.outputs[0], bg.inputs[0])
nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(amb.outputs[0], mx.inputs[1]); nt.links.new(bg.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs[0])
def set_aspect():
    mp.inputs['Scale'].default_value = (sc.render.resolution_x / sc.render.resolution_y, 1, 1)
set_aspect()
def area(name, loc, size, energy):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = energy
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector((0, 0, 1.0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
area('Key', (4.0, 1.6, 2.6), 4.5, 520); area('Fill', (3.6, -2.6, 1.5), 5.4, 230); area('Rim', (-2.8, 0.0, 3.0), 3.6, 200)
cam_d = bpy.data.cameras.new('Cam'); cam_d.type = 'ORTHO'; cam_d.sensor_fit = 'VERTICAL'
cam = bpy.data.objects.new('Cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
def frame(view, close=None):
    upd(); dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in meshes:
        ev = o.evaluated_get(dg); pts += [o.matrix_world @ Vector(c) for c in ev.bound_box]
    ang = {'front': 0, 'q34': math.radians(40), 'side': math.radians(70)}[view]
    dirv = Vector((math.cos(ang), math.sin(ang), 0))
    if close: c, half_h = close
    else:
        c = sum(pts, Vector()) / len(pts); right = Vector((0, 0, 1)).cross(dirv).normalized()
        xs = [(p - c).dot(right) for p in pts]; zs = [p.z for p in pts]
        c.z = (max(zs) + min(zs)) / 2
        half_h = max((max(zs) - min(zs)) / 2, max(abs(x) for x in xs) * sc.render.resolution_y / sc.render.resolution_x) * 1.10
    cam_d.ortho_scale = half_h * 2; cam.location = c + dirv * 6; cam.rotation_euler = (-dirv).to_track_quat('-Z', 'Y').to_euler(); cam_d.clip_end = 20

# floor + pillow (pillow only for the lying pose)
pd = bpy.data.meshes.new('Pillow'); import bmesh as _bm
b_ = _bm.new(); _bm.ops.create_cube(b_, size=1.0); b_.to_mesh(pd); b_.free()
pil = bpy.data.objects.new('Pillow', pd); sc.collection.objects.link(pil)
pil.scale = (0.32, 0.55, 0.11); pil.hide_render = True
pm = bpy.data.materials.new('pil'); pm.use_nodes = True; pm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.6, 0.62, 0.7, 1); pd.materials.append(pm)
mo = pil.modifiers.new('b', 'BEVEL'); mo.width = 0.3; mo.segments = 4
PILLOW[0] = pil
sc.render.resolution_x, sc.render.resolution_y = RESW, int(RESW * 5 / 3); set_aspect()
def frame2(dirv, pad=1.08):
    upd(); dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for o in meshes:
        ev = o.evaluated_get(dg); pts += [o.matrix_world @ Vector(c) for c in ev.bound_box]
    dirv = Vector(dirv).normalized(); c = sum(pts, Vector()) / len(pts)
    up = Vector((0, 0, 1)); right = up.cross(dirv).normalized(); upv = dirv.cross(right).normalized()
    xs = [(p - c).dot(right) for p in pts]; zs = [(p - c).dot(upv) for p in pts]
    c = c + right * (max(xs) + min(xs)) / 2 + upv * (max(zs) + min(zs)) / 2
    half_h = max((max(zs) - min(zs)) / 2, (max(xs) - min(xs)) / 2 * sc.render.resolution_y / sc.render.resolution_x) * pad
    cam_d.ortho_scale = half_h * 2; cam.location = c + dirv * 6; cam.rotation_euler = (-dirv).to_track_quat('-Z', 'Y').to_euler(); cam_d.clip_end = 20
for key, label, fn in POSES:
    if ONLY and key not in ONLY: continue
    reset(); arm.rotation_euler = (0, 0, 0); pil.hide_render = True; fn(); upd()
    if key == 'lie':
        hp = arm.matrix_world @ PB[nm('Head')].head
        pil.location = (hp.x - 0.06, hp.y, 0.0)
        sc.render.resolution_x, sc.render.resolution_y = int(RESW * 5 / 3), RESW; set_aspect()
        views = (('front', (0.25, 1.0, 0.75)), ('q34', (0.9, 0.9, 0.9)))
    else:
        sc.render.resolution_x, sc.render.resolution_y = RESW, int(RESW * 5 / 3); set_aspect()
        views = (('front', (1, 0, 0)), ('q34', (math.cos(math.radians(40)), math.sin(math.radians(40)), 0.12)))
    for view, dv in views:
        frame2(dv); sc.render.filepath = os.path.join(OUT, 'pose_%s_%s.png' % (key, view))
        bpy.ops.render.render(write_still=True); print('RENDERED', key, view, flush=True)
