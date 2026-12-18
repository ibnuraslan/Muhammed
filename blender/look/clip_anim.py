"""10 s Zack-look test clip on a RIGGED cast character (30 fps, 300 frames).
  blender -b main_rigged_v1.blend --python blender/look/clip_anim.py -- out.blend [--res 540x960] [--samples 64]

Beats (frames @30 fps):  0-55 neutral + blink (40) | 58-118 eye dart left/right + blink (118)
  | 128-188 surprised (brows up, eyes wide, head pulls back) + blink (186) | 195-300 happy smile,
  head tilt, small nod, blink (262).  Breathing, micro head motion and eye micro-saccades run
  through the whole clip so nothing holds still for more than 0.25 s.
Camera: 75 mm push-in from a medium shot (2.05 m) to a close-up (0.78 m), ease in-out, plus a
subtle handheld drift (sum of incommensurate sines, ~0.12 deg / 1.5 mm)."""
import bpy, sys, os, math
from mathutils import Vector, Matrix, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import look_scene as LS, zack_look as ZL

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
out = argv[0] if argv and not argv[0].startswith('--') else None
def opt(k, d): return type(d)(argv[argv.index(k) + 1]) if k in argv else d
res = tuple(int(x) for x in opt('--res', '1080x1920').split('x'))
FPS, N = 30, 300

P = ZL.upgrade(None, False)
fr = ZL.face_frame(P); E = fr['E']
rig = bpy.data.objects[f'{P}_Rig']; body = bpy.data.objects[f'{P}_Body']
sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, N
LS.render_settings(res, opt('--samples', 256), True, FPS)
LS.world_soft()
LS.light_rig(E, key_az=32, key_el=24)
LS.compositor(True, res)

# ---------------------------------------------------------------- helpers
def q_world(bone, rots):
    B = rig.data.bones[bone].matrix_local.to_3x3()
    R = Matrix.Identity(3)
    for axis, deg in rots: R = Matrix.Rotation(math.radians(deg), 3, Vector(axis)) @ R
    return (B.inverted() @ R @ B).to_quaternion()

def key_bone(bone, f, rots):
    pb = rig.pose.bones[bone]; pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = q_world(bone, rots); pb.keyframe_insert('rotation_quaternion', frame=f)

def wob(t, amp, freqs, ph):
    return amp * sum(math.sin(2 * math.pi * fq * t + p) / len(freqs) for fq, p in zip(freqs, ph)) * 1.6

def smooth_keys(seq):
    """seq: list of (frame, value) -> function f(frame) with smoothstep between keys."""
    def f(x):
        if x <= seq[0][0]: return seq[0][1]
        for (a, va), (b, vb) in zip(seq, seq[1:]):
            if a <= x <= b:
                t = (x - a) / (b - a); t = t * t * (3 - 2 * t); return va + (vb - va) * t
        return seq[-1][1]
    return f

# ---------------------------------------------------------------- arms: relaxed (constant)
for side, sgn in (('Left', 1), ('Right', -1)):
    for f in (1, N):
        key_bone(f'mixamorig:{side}Arm', f, [((1, 0, 0), sgn * 14)])

# ---------------------------------------------------------------- expression curves
X = 1.0
expr = {
    'surprised': smooth_keys([(126, 0), (136, 0.95 * X), (168, 0.85 * X), (186, 0.0)]),
    'eyes_wide': smooth_keys([(126, 0), (134, 0.55), (165, 0.35), (182, 0.0)]),
    'brows_up':  smooth_keys([(124, 0), (134, 0.45), (170, 0.3), (186, 0.0)]),
    'happy':     smooth_keys([(192, 0), (214, 0.72 * X), (250, 0.65), (275, 0.78), (300, 0.7)]),
    'smile':     smooth_keys([(196, 0), (218, 0.35), (300, 0.4)]),
}
blinks = [40, 118, 186, 262]
def blink(f):
    v = 0.0
    for b in blinks:
        d = f - b
        if -3 <= d <= 0: v = max(v, (d + 3) / 3)
        elif 0 < d <= 4: v = max(v, 1 - d / 4)
    return v * v * (3 - 2 * v) if v < 1 else 1.0

kb = body.data.shape_keys.key_blocks
for f in range(1, N + 1):
    for k, fn in expr.items():
        if k in kb: kb[k].value = fn(f); kb[k].keyframe_insert('value', frame=f)
    bv = blink(f)
    for k in ('blink_L', 'blink_R'):
        kb[k].value = bv; kb[k].keyframe_insert('value', frame=f)

# ---------------------------------------------------------------- eyes: darts + micro-saccades
yaw = smooth_keys([(56, 0), (61, 24), (84, 22), (89, -18), (106, -17), (112, 0), (300, 0)])
pitch = smooth_keys([(56, 0), (61, 2), (84, 2), (89, -1), (112, 0), (128, 3), (170, 2), (186, 0), (300, 0)])
sacc = [(0, (0.0, 0.0))]
import random
rnd = random.Random(3)
for f in range(1, N + 1, 1):
    if f % rnd.choice((14, 17, 21)) == 0: sacc.append((f, (rnd.uniform(-1.6, 1.6), rnd.uniform(-1.0, 1.0))))
def micro(f):
    cur = (0, 0)
    for a, v in sacc:
        if a <= f: cur = v
    return cur
for f in range(1, N + 1):
    my, mp = micro(f) if not (56 <= f <= 114) else (0, 0)
    for eb in ('mixamorig:LeftEye', 'mixamorig:RightEye'):
        key_bone(eb, f, [((0, 1, 0), -(pitch(f) + mp)), ((0, 0, 1), yaw(f) + my)])

# ---------------------------------------------------------------- breathing + micro head
surpr = expr['surprised']; happy = expr['happy']
nod = smooth_keys([(236, 0), (242, 4.0), (250, -1.0), (256, 0)])
for f in range(1, N + 1, 2):
    t = f / FPS
    br = math.sin(2 * math.pi * t / 3.8)
    key_bone('mixamorig:Spine2', f, [((0, 1, 0), 1.1 * br)])
    key_bone('mixamorig:Spine1', f, [((0, 1, 0), 0.6 * br)])
    for side, sgn in (('Left', 1), ('Right', -1)):
        key_bone(f'mixamorig:{side}Shoulder', f, [((1, 0, 0), sgn * 0.9 * max(br, 0))])
    hy = wob(t, 1.6, (0.21, 0.37, 0.53), (0.3, 1.7, 2.9)) + yaw(f) * 0.12
    hp = wob(t, 1.0, (0.17, 0.44, 0.61), (1.1, 0.4, 2.2)) - 3.2 * surpr(f) + nod(f) + 1.2 * happy(f)
    hr = wob(t, 0.8, (0.13, 0.29, 0.47), (2.0, 0.9, 0.2)) + 3.5 * happy(f)
    key_bone('mixamorig:Head', f, [((0, 1, 0), hp), ((1, 0, 0), hr), ((0, 0, 1), hy)])
    key_bone('mixamorig:Neck', f, [((0, 1, 0), -0.4 * br + 0.3 * hp), ((0, 0, 1), 0.3 * hy)])

# ---------------------------------------------------------------- camera: push-in + handheld
cam = LS.camera(E + Vector((2.0, 0.3, 0)), E, 75)
cam.rotation_mode = 'XYZ'
far, near = 2.05, 0.88
az = math.radians(14)
for f in range(1, N + 1):
    t = (f - 1) / (N - 1); e = t * t * (3 - 2 * t)
    e = 0.15 * t + 0.85 * e                          # never fully still at the ends
    d = far + (near - far) * e
    tgt = Vector((E.x, E.y, E.z - 0.20 * (1 - e) - 0.035 * e))
    loc = tgt + Vector((math.cos(az) * d, math.sin(az) * d, 0.02 + 0.03 * (1 - e)))
    tt = f / FPS
    loc += Vector((0, wob(tt, 0.0015, (0.31, 0.53, 0.97), (0.1, 1.3, 2.2)), wob(tt, 0.0012, (0.27, 0.61, 1.13), (2.1, 0.2, 1.7))))
    rot = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
    rot.x += math.radians(wob(tt, 0.12, (0.23, 0.71, 1.31), (0.5, 2.5, 1.1)))
    rot.z += math.radians(wob(tt, 0.12, (0.19, 0.57, 1.07), (1.4, 0.7, 2.8)))
    rot.y += math.radians(wob(tt, 0.08, (0.15, 0.43), (0.9, 2.0)))
    cam.location = loc; cam.rotation_euler = rot
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)

sc.render.image_settings.file_format = 'PNG'
if out:
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    print('[clip] saved', out)
