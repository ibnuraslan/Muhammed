"""FIC-004 v202: the little girl (MPFB child from KidHacker_v003, CC0 MakeHuman assets) with the yellow backpack.
Procedural poses on the MPFB skeleton: arms down, a simple walk cycle, a stop and a head-turn toward the headlights."""
import bpy, math
from mathutils import Quaternion as Q, Vector as V, Matrix
SRC = __import__('os').path.join(__import__('os').path.dirname(__file__), '..', 'assets_girl', 'girl_src.blend')
def append_girl(scene):
    with bpy.data.libraries.load(SRC, link=False) as (fd, td): td.collections = ['CH_Kid']
    c = td.collections[0]; c.name = 'CH_Girl'; scene.collection.children.link(c)
    k = next(o for o in c.objects if o.type == 'ARMATURE'); k.name = 'Girl'
    for pb in k.pose.bones:                       # FK only: the IK / copy-rotation controls from KidHacker are muted
        for cn in pb.constraints:
            if cn.type in ('IK', 'COPY_ROTATION', 'COPY_LOCATION', 'DAMPED_TRACK'): cn.mute = True
    if k.animation_data: k.animation_data.action = None
    return k, c
def rq(pb, *rots):
    """rotations (axis, deg) about armature-space axes in the rest frame, applied in order"""
    R = Q()
    for ax, d in rots: R = Q(V(ax), math.radians(d)) @ R
    qr = pb.bone.matrix_local.to_quaternion(); return qr.inverted() @ R @ qr
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
def pose(k, walk_phase=None, walk_amp=1.0, turn=0.0, arms_up=0.0, down=38.0):
    P = k.pose.bones
    for pb in P: pb.rotation_mode = 'QUATERNION'
    ph = walk_phase or 0.0; a = walk_amp
    th = 22 * math.sin(ph) * a
    kl = 5 + 35 * max(0.0, math.cos(ph)) ** 1.5 * a; kr = 5 + 35 * max(0.0, -math.cos(ph)) ** 1.5 * a
    P['upperleg01.L'].rotation_quaternion = rq(P['upperleg01.L'], (X, -th))
    P['upperleg01.R'].rotation_quaternion = rq(P['upperleg01.R'], (X, th))
    P['lowerleg01.L'].rotation_quaternion = rq(P['lowerleg01.L'], (X, kl))
    P['lowerleg01.R'].rotation_quaternion = rq(P['lowerleg01.R'], (X, kr))
    sw = 14 * math.sin(ph) * a * (1 - arms_up)
    up = 30 * arms_up
    P['upperarm01.L'].rotation_quaternion = rq(P['upperarm01.L'], (Y, down), (X, sw - up))
    P['upperarm01.R'].rotation_quaternion = rq(P['upperarm01.R'], (Y, -down), (X, -sw - up))
    el = 15 + 60 * arms_up
    # elbow axis = world X after the arm hangs down: counter-rotate X by the arm-down angle
    axL = Q(V(Y), math.radians(-down)) @ V(X); axR = Q(V(Y), math.radians(down)) @ V(X)
    P['lowerarm01.L'].rotation_quaternion = rq(P['lowerarm01.L'], (axL, -el))
    P['lowerarm01.R'].rotation_quaternion = rq(P['lowerarm01.R'], (axR, -el))
    P['head'].rotation_quaternion = rq(P['head'], (Z, -35 * turn))
    P['neck01'].rotation_quaternion = rq(P['neck01'], (Z, -15 * turn))
    P['spine02'].rotation_quaternion = rq(P['spine02'], (Z, -12 * turn), (X, 5 * arms_up))
def key(k, f):
    for n in ('upperleg01.L', 'upperleg01.R', 'lowerleg01.L', 'lowerleg01.R', 'upperarm01.L', 'upperarm01.R', 'lowerarm01.L', 'lowerarm01.R', 'head', 'neck01', 'spine02'):
        k.pose.bones[n].keyframe_insert('rotation_quaternion', frame=f)
def add_pack(k, src, coll):
    """copy of the film's yellow backpack on the girl's back (spine03)"""
    bp = src.copy(); bp.data = src.data; bp.animation_data_clear(); bp.name = 'GirlPack'; coll.objects.link(bp)
    bp.hide_render = False; bp.hide_viewport = False
    for pb in k.pose.bones: pb.matrix_basis = Matrix()
    bpy.context.view_layer.update()
    W = k.matrix_world @ (Matrix.Translation((0, 0.22, 0.68)) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Diagonal((0.85, 0.85, 0.85, 1)))
    bp.parent = k; bp.parent_type = 'BONE'; bp.parent_bone = 'spine03'; bpy.context.view_layer.update()
    bp.matrix_world = W
    return bp
