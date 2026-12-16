"""Posing helpers for the rig_tripo.py rigs (world-space aiming + analytic two-bone arm/leg IK, then keyframe)."""
import bpy, math
from mathutils import Vector, Matrix, Quaternion

ARM_BONES = ["shoulder", "upperarm", "forearm", "hand"]


def upd():
    bpy.context.view_layer.update()


def head_w(rig, n):
    return rig.matrix_world @ rig.pose.bones[n].head


def tail_w(rig, n):
    return rig.matrix_world @ rig.pose.bones[n].tail


def aim(rig, n, d_world, twist=0.0):
    """point bone n along world direction d (minimal rotation from its rest orientation in world)."""
    pb = rig.pose.bones[n]
    rest = (rig.matrix_world @ pb.bone.matrix_local).to_3x3().normalized()
    ry = rest.col[1]
    d = Vector(d_world).normalized()
    q = ry.rotation_difference(d)
    R = q.to_matrix() @ rest
    if twist:
        R = Matrix.Rotation(twist, 3, d) @ R
    M = R.to_4x4()
    M.translation = head_w(rig, n)
    pb.matrix = rig.matrix_world.inverted() @ M
    upd()


def rot_world(rig, n, axis, ang):
    """rotate bone n (about its head) by ang around a WORLD axis, relative to its current pose."""
    pb = rig.pose.bones[n]
    Mw = rig.matrix_world @ pb.matrix
    h = Mw.translation.copy()
    R = Matrix.Rotation(ang, 4, Vector(axis))
    M = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ Mw
    pb.matrix = rig.matrix_world.inverted() @ M
    upd()


def two_bone(rig, b1, b2, target, pole):
    """analytic IK: b1 head fixed, b2 tail -> target, elbow/knee towards pole point."""
    A = head_w(rig, b1)
    l1 = (rig.pose.bones[b1].bone.length) * rig.matrix_world.to_scale()[0]
    l2 = (rig.pose.bones[b2].bone.length) * rig.matrix_world.to_scale()[0]
    T = Vector(target)
    d = T - A
    dist = min(d.length, (l1 + l2) * 0.999)
    dist = max(dist, abs(l1 - l2) + 1e-3)
    dn = d.normalized()
    a = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    hgt = math.sqrt(max(l1 * l1 - a * a, 0))
    P = Vector(pole) - A
    P = (P - dn * P.dot(dn))
    P = P.normalized() if P.length > 1e-6 else Vector((0, 0, -1))
    E = A + dn * a + P * hgt
    aim(rig, b1, E - A)
    aim(rig, b2, (A + dn * dist) - E)
    return E


def arm(rig, s, hand_target, pole_offset=(0, 0.3, -0.3), hand_dir=None, twist=0.0):
    """s = 'L'/'R'. pole_offset in world, relative to the shoulder (default: elbow back/down)."""
    sh = head_w(rig, "upperarm." + s)
    E = two_bone(rig, "upperarm." + s, "forearm." + s, hand_target, sh + Vector(pole_offset))
    if hand_dir is not None:
        aim(rig, "hand." + s, hand_dir, twist)
    else:
        aim(rig, "hand." + s, tail_w(rig, "forearm." + s) - E)
    return E


def leg(rig, s, ankle_target, pole_offset=(0, -0.6, 0), foot_dir=None):
    hp = head_w(rig, "thigh." + s)
    two_bone(rig, "thigh." + s, "shin." + s, ankle_target, hp + Vector(pole_offset))
    if foot_dir is not None:
        aim(rig, "foot." + s, foot_dir)


def reset(rig):
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)
    upd()


def key(rig, f, bones=None):
    for pb in rig.pose.bones:
        if bones and pb.name not in bones:
            continue
        pb.rotation_mode = 'QUATERNION'
        pb.keyframe_insert("rotation_quaternion", frame=f)
        if pb.name in ("root", "hips"):
            pb.keyframe_insert("location", frame=f)


def smooth_all(rig):
    if rig.animation_data and rig.animation_data.action:
        for fc in rig.animation_data.action.fcurves if hasattr(rig.animation_data.action, "fcurves") else []:
            for k in fc.keyframe_points:
                k.interpolation = 'BEZIER'
                k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
