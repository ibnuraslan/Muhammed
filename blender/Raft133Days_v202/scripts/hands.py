"""Hand frames measured on the MAIN rig (empirical, not guessed):
- hand_rot(side, swing, twist, yaw): the rest-pose hand orientation, rolled about the forearm (twist), swung forward
  about the shoulder axis (swing, 0 = hanging, 90 = pointing forward), then turned about world Z (yaw, + = to his left).
- grip_local(rig, side, preset): the point inside the closed fingers (fist / pinch) and the axis through the fist,
  in hand-bone-local coordinates, measured from the posed finger bones.
- place_hand(T, side, f, contact_world, R): keys the IK target so the grip point lands on contact_world.
- hold(obj, rig, side, preset, frame, axis_world=None): parents a prop to the hand bone with its origin on the grip point."""
import bpy, math
from mathutils import Vector, Matrix, Quaternion
P = 'mixamorig:'
_REST = {}; _GRIP = {}

def _bone_world_rest(rig, name):
    return rig.matrix_world.to_3x3() @ rig.data.bones[P + name].matrix_local.to_3x3()

def rest_rot(rig, side):
    k = side
    if k not in _REST:
        # orientation relative to the root (root yaw removed): use armature-local rest matrices
        _REST[k] = rig.data.bones[P + ('Right' if side == 'R' else 'Left') + 'Hand'].matrix_local.to_3x3()
    return _REST[k]

def hand_rot(rig, side, swing=70.0, twist=0.0, yaw=0.0, root_yaw=0.0, tilt=0.0):
    R0 = rest_rot(rig, side)
    Yb = R0.col[1].normalized()
    R = Matrix.Rotation(math.radians(twist * (1 if side == 'R' else -1)), 3, Yb) @ R0
    R = Matrix.Rotation(math.radians(-swing), 3, 'Y') @ R           # swing forward (+X)
    R = Matrix.Rotation(math.radians(tilt * (1 if side == 'L' else -1)), 3, 'X') @ R   # + = hand toward the body centre
    R = Matrix.Rotation(math.radians(yaw + root_yaw), 3, 'Z') @ R
    return R

def eul(M):
    return [math.degrees(v) for v in M.to_euler('XYZ')]

def grip_local(rig, side, preset, grip_fn):
    key = (side, preset)
    if key in _GRIP: return _GRIP[key]
    S = 'Right' if side == 'R' else 'Left'
    sc = bpy.context.scene
    # pose fingers only on a scratch frame, evaluate, then restore
    f = sc.frame_end + 50
    grip_fn(rig, f, side, preset); sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); re = rig.evaluated_get(dg)
    Mh = re.matrix_world @ re.pose.bones[P + S + 'Hand'].matrix
    def hd(n, tail=False):
        pb = re.pose.bones[P + S + 'Hand' + n]
        return re.matrix_world @ (pb.tail if tail else pb.head)
    if preset == 'pinch':
        c = (hd('Index3', True) + hd('Thumb3', True)) / 2
        ax = (hd('Index1') - hd('Pinky1')).normalized()
    else:
        c = (hd('Index2') + hd('Middle2') + hd('Ring2') + hd('Pinky2')) / 4 * 0.55 + (hd('Index1') + hd('Pinky1')) / 2 * 0.45
        c = c + ((hd('Thumb2') - c) * 0.25)
        ax = (hd('Index1') - hd('Pinky1')).normalized()
    inv = Mh.inverted()
    cl = inv @ c; al = (inv.to_3x3() @ ax).normalized()
    # remove the scratch keys
    ad = rig.animation_data
    from lib import iter_fcurves
    for fc in list(iter_fcurves(ad.action)):
        for kp in list(fc.keyframe_points):
            if abs(kp.co.x - f) < 0.5: fc.keyframe_points.remove(kp)
    _GRIP[key] = (cl, al)
    return _GRIP[key]

def place_hand(T, side, f, contact, R, c_local, pole, infl=1.0, key_ik=None):
    key_ik(T, side, f, Vector(contact) - R @ c_local, eul(R), pole, infl)

def hold(obj, rig, side, frame, c_local, a_local, prop_axis=Vector((0, 1, 0)), spin=0.0, offset=Vector((0, 0, 0))):
    """parent obj to the hand bone so that its local prop_axis lies along the fist axis and its origin (+offset in
    prop space) sits on the grip point, as evaluated at `frame`."""
    sc = bpy.context.scene; sc.frame_set(frame)
    S = 'Right' if side == 'R' else 'Left'
    pb = rig.pose.bones[P + S + 'Hand']
    Mh = rig.matrix_world @ pb.matrix
    c = Mh @ c_local; a = (Mh.to_3x3() @ a_local).normalized()
    q = Vector(prop_axis).rotation_difference(a)
    Rw = Matrix.Rotation(spin, 3, a) @ q.to_matrix()
    W = Matrix.Translation(c - Rw @ offset) @ Rw.to_4x4()
    tail = Mh @ Matrix.Translation((0, pb.bone.length, 0))
    obj.parent = rig; obj.parent_type = 'BONE'; obj.parent_bone = P + S + 'Hand'
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.matrix_basis = tail.inverted() @ W
    return W
