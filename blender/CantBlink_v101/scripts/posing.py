"""Pose helpers for the rigs (Tripo hand-built rigs and the CC kid rigs).
aim(rig, bone, dir, up_twist=0): point a bone's Y axis along a WORLD direction (parents' current pose respected).
key(rig, bones, frame): keyframe rotation of the named bones.
All bones use quaternion rotation."""
import bpy, math
from mathutils import Vector, Matrix, Quaternion


def upd():
    bpy.context.view_layer.update()


def reset(rig):
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
    upd()


def aim(rig, name, world_dir, twist=0.0):
    pb = rig.pose.bones[name]
    pb.rotation_mode = "QUATERNION"
    inv = rig.matrix_world.inverted().to_3x3()
    d = (inv @ Vector(world_dir)).normalized()
    M = pb.matrix.copy()
    y = M.to_3x3().col[1].normalized()
    q = y.rotation_difference(d)
    if twist:
        q = Quaternion(d, twist) @ q
    R = q.to_matrix() @ M.to_3x3()
    N = R.to_4x4(); N.translation = M.translation
    pb.matrix = N
    upd()


def rot_local(rig, name, axis, deg):
    """Extra rotation about the bone's own local axis ('X','Y','Z')."""
    pb = rig.pose.bones[name]
    pb.rotation_mode = "QUATERNION"
    ax = {"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}[axis]
    pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion(ax, math.radians(deg))
    upd()


def key(rig, names, frame):
    for n in names:
        pb = rig.pose.bones[n]
        pb.keyframe_insert("rotation_quaternion", frame=frame)


def key_all(rig, frame):
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.keyframe_insert("rotation_quaternion", frame=frame)
        pb.keyframe_insert("location", frame=frame)


def world_head(rig, name):
    return rig.matrix_world @ rig.pose.bones[name].head


def world_tail(rig, name):
    return rig.matrix_world @ rig.pose.bones[name].tail


def snapshot(rig):
    return {pb.name: (pb.rotation_quaternion.copy(), pb.location.copy()) for pb in rig.pose.bones}


def restore(rig, snap):
    for pb in rig.pose.bones:
        if pb.name in snap:
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion, pb.location = snap[pb.name][0].copy(), snap[pb.name][1].copy()
    upd()


def ease_keys(rig):
    """Bezier with auto-clamped handles everywhere (smooth, no overshoot)."""
    ad = rig.animation_data
    if not ad or not ad.action:
        return
    for fc in fcurves_of(ad.action):
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
            kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"


def fcurves_of(action):
    """Blender 5 layered actions: collect fcurves from all channelbags."""
    out = []
    if hasattr(action, "fcurves") and len(getattr(action, "fcurves", [])):
        return list(action.fcurves)
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for cb in getattr(strip, "channelbags", []):
                out += list(cb.fcurves)
    return out


def turn(rig, name, world_axis, deg):
    """Rotate a bone (with its children) about a WORLD axis through its head."""
    pb = rig.pose.bones[name]
    pb.rotation_mode = "QUATERNION"
    inv = rig.matrix_world.inverted().to_3x3()
    ax = (inv @ Vector(world_axis)).normalized()
    M = pb.matrix.copy()
    R = Quaternion(ax, math.radians(deg)).to_matrix() @ M.to_3x3()
    N = R.to_4x4(); N.translation = M.translation
    pb.matrix = N
    upd()


def look_at(rig, bone, facing, target, yaw_max=70, pitch_max=25, neck=None):
    """Turn the head toward a world point: yaw about world Z, then pitch about the lateral axis.
    `facing` is the character's current world forward (horizontal)."""
    hd = rig.matrix_world @ rig.pose.bones[bone].head
    d = Vector(target) - hd
    fh = Vector((facing[0], facing[1], 0)).normalized()
    dh = Vector((d.x, d.y, 0))
    if dh.length < 1e-6:
        return
    dh.normalize()
    yaw = math.degrees(math.atan2(fh.x * dh.y - fh.y * dh.x, fh.dot(dh)))
    yaw = max(-yaw_max, min(yaw_max, yaw))
    pitch = math.degrees(math.atan2(d.z, Vector((d.x, d.y)).length))
    pitch = max(-pitch_max, min(pitch_max, pitch))
    parts = [(neck, 0.35), (bone, 0.65)] if neck else [(bone, 1.0)]
    for b, w in parts:
        turn(rig, b, (0, 0, 1), yaw * w)
    lat = Vector((0, 0, 1)).cross(Matrix.Rotation(math.radians(yaw), 3, "Z") @ fh).normalized()
    for b, w in parts:
        turn(rig, b, lat, -pitch * w)
