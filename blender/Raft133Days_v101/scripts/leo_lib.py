# Leo control rig + keying helpers (IK hands/feet driven by empties). exec() this file.
LEG_POLE = globals().get("LEG_POLE", 90)
import bpy, math
from mathutils import Vector, Matrix, Quaternion, Euler
R = math.radians
sc = bpy.context.scene

def mk_empty(name, size=0.05, parent=None):
    e = bpy.data.objects.get(name) or bpy.data.objects.new(name, None)
    if e.name not in sc.collection.objects: sc.collection.objects.link(e)
    e.empty_display_size = size; e.parent = parent
    return e

def setup_controls(rig, prefix="Leo"):
    """IK for arms (4-bone chain, twist bones locked) and legs; hand empties also drive wrist rotation."""
    ctl = {}
    rest = {b.name: rig.matrix_world @ b.matrix_local for b in rig.data.bones}
    for s, k in (("L", 1), ("R", -1)):
        h = mk_empty(f"{prefix}.hand.{s}", 0.06); h.matrix_world = rest["wrist." + s]; ctl["hand" + s] = h
        p = mk_empty(f"{prefix}.elbow.{s}", 0.04); p.location = rig.matrix_world @ Vector((k * 0.3, 0.6, 1.15)); ctl["elbow" + s] = p
        f = mk_empty(f"{prefix}.foot.{s}", 0.06); f.matrix_world = rest["foot." + s]; ctl["foot" + s] = f
        q = mk_empty(f"{prefix}.knee.{s}", 0.04); q.location = rig.matrix_world @ Vector((k * 0.15, -0.8, 0.5)); ctl["knee" + s] = q
        pb = rig.pose.bones
        for n in ("upperarm02." + s, "lowerarm02." + s, "upperleg02." + s, "lowerleg02." + s):
            pb[n].lock_ik_x = pb[n].lock_ik_z = True
        for n in ("upperarm01." + s, "upperarm02." + s, "lowerarm01." + s, "lowerarm02." + s):
            pb[n].ik_stretch = 0
        c = pb["lowerarm02." + s].constraints.new('IK'); c.target = h; c.pole_target = p
        c.chain_count = 4; c.pole_angle = R(-90); c.use_tail = True
        # IK reaches the wrist HEAD: aim the chain tail at the hand empty position
        cr = pb["wrist." + s].constraints.new('COPY_ROTATION'); cr.target = h
        c2 = pb["lowerleg02." + s].constraints.new('IK'); c2.target = f; c2.pole_target = q
        c2.chain_count = 4; c2.pole_angle = R(LEG_POLE)
        cr2 = pb["foot." + s].constraints.new('COPY_ROTATION'); cr2.target = f
    return ctl

def frame_from(pos, ydir, zdir):
    y = Vector(ydir).normalized(); z = Vector(zdir); z = (z - y * z.dot(y)).normalized(); x = y.cross(z)
    M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = Vector(pos); return M

def key_obj(o, f, M=None, loc=None, rot=None, interp=None):
    if M is not None: o.matrix_world = M
    if loc is not None: o.location = loc
    if rot is not None: o.rotation_euler = rot
    o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)

def key_hand(ctl, s, f, pos, fingers_dir, palm_n):
    key_obj(ctl["hand" + s], f, frame_from(pos, fingers_dir, palm_n))

def key_bone_rot(rig, n, f, xyz_deg):
    pb = rig.pose.bones[n]; pb.rotation_mode = 'XYZ'
    pb.rotation_euler = tuple(R(a) for a in xyz_deg); pb.keyframe_insert("rotation_euler", frame=f)

def key_curl(rig, s, f, fingers=0.0, thumb=0.0):
    """fingers/thumb 0..1 curl toward the palm (about bone local X)."""
    for n, a in (("finger2-1", 55), ("finger2-2", 60)):
        key_bone_rot(rig, f"{n}.{s}", f, (a * fingers, 0, 0))
    for n, a in (("finger1-1", 20), ("finger1-2", 35)):
        key_bone_rot(rig, f"{n}.{s}", f, (a * thumb, 0, 0))
