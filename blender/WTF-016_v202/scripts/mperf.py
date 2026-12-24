"""WTF-005 MAIN posing: world-axis bone rotations (MAIN unrotated, facing +X, left = +Y), IK hand targets from palm frames."""
import bpy, math
from mathutils import Vector, Matrix, Quaternion
P = 'mixamorig:'
V = Vector
ORDER = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg', 'LeftFoot', 'RightFoot',
         'LeftShoulder', 'RightShoulder', 'LeftArm', 'RightArm', 'LeftForeArm', 'RightForeArm']
BODY = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg', 'LeftFoot', 'RightFoot']

def reset(rig, bones):
    for b in bones:
        pb = rig.pose.bones[P + b]; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)

def apply_rots(rig, rots):
    """rots: list of (bone, (ax,ay,az) world axis, degrees) applied in order (parents first)."""
    for b, ax, deg in rots:
        bpy.context.view_layer.update()
        pb = rig.pose.bones[P + b]
        M = pb.matrix.copy()
        R = Matrix.Rotation(math.radians(deg), 4, V(ax).normalized())
        head = M.translation.copy()
        Mn = Matrix.Translation(head) @ R @ Matrix.Translation(-head) @ M
        pb.matrix = Mn
    bpy.context.view_layer.update()

def key_body(rig, f, rots, hips_offset=(0, 0, 0)):
    reset(rig, BODY)
    apply_rots(rig, rots)
    hp = rig.pose.bones[P + 'Hips']
    if any(hips_offset):
        bpy.context.view_layer.update()
        M = hp.matrix.copy(); M.translation = M.translation + V(hips_offset); hp.matrix = M
        bpy.context.view_layer.update()
    hp.keyframe_insert('location', frame=f)
    for b in BODY:
        rig.pose.bones[P + b].keyframe_insert('rotation_quaternion', frame=f)

# ---------------- hands
PALM = {}
def palm_info(rig):
    """at rest: per side, the hand bone's world 3x3 and its finger dir (Y) + palm normal (finger-curl side)."""
    reset(rig, ['LeftHand', 'RightHand']); bpy.context.view_layer.update()
    for s, S in (('L', 'Left'), ('R', 'Right')):
        hb = rig.pose.bones[P + S + 'Hand']
        M3 = (rig.matrix_world @ hb.matrix).to_3x3().normalized()
        Y = M3.col[1].normalized()
        i2 = rig.pose.bones[P + S + 'HandMiddle2']
        t0 = rig.matrix_world @ i2.tail
        i2.rotation_mode = 'QUATERNION'; i2.rotation_quaternion = Quaternion((1, 0, 0), math.radians(-40)); bpy.context.view_layer.update()
        t1 = rig.matrix_world @ i2.tail
        i2.rotation_quaternion = (1, 0, 0, 0); bpy.context.view_layer.update()
        N = (t1 - t0); N = (N - N.project(Y)).normalized()
        PALM[s] = (M3, Y, N)

def hand_rot(side, fdir, ndir):
    """world rotation for the hand bone: fingers along fdir, palm facing ndir."""
    M3, Y, N = PALM[side]
    def frame(a, b):
        a = a.normalized(); b = (b - b.project(a)).normalized(); c = a.cross(b)
        return Matrix((a, b, c)).transposed()
    R = frame(V(fdir), V(ndir)) @ frame(Y, N).inverted()
    return (R @ M3)
