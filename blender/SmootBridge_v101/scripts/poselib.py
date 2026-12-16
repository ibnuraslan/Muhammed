# aim-based posing for the MPFB-named cast rigs (hand-built on Tripo meshes).
# Directions are in the rig's armature space: +X = forward (face), +Y = character's left, +Z = up.
import bpy, math
from mathutils import Vector, Quaternion, Matrix
V = Vector
ORDER = ["root", "spine01", "spine03", "spine05", "neck01", "head",
         "clavicle.L", "upperarm01.L", "upperarm02.L", "lowerarm01.L", "lowerarm02.L", "wrist.L",
         "clavicle.R", "upperarm01.R", "upperarm02.R", "lowerarm01.R", "lowerarm02.R", "wrist.R",
         "upperleg01.L", "upperleg02.L", "lowerleg01.L", "lowerleg02.L", "foot.L",
         "upperleg01.R", "upperleg02.R", "lowerleg01.R", "lowerleg02.R", "foot.R"]
PAIRS = {"upperarm": ("upperarm01", "upperarm02"), "lowerarm": ("lowerarm01", "lowerarm02"),
         "upperleg": ("upperleg01", "upperleg02"), "lowerleg": ("lowerleg01", "lowerleg02")}
DOWN = V((0, 0, -1)); UP = V((0, 0, 1))


def expand(P):
    o = {}
    for k, v in P.items():
        base, _, side = k.partition('.')
        if base in PAIRS:
            for b in PAIRS[base]: o[b + '.' + side] = v
        elif base == "spine":
            for b in ("spine01", "spine03", "spine05"): o[b] = v
        else:
            o[k] = v
    return o


def _set(r, P):
    P = expand(P)
    for pb in r.pose.bones:
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    bpy.context.view_layer.update()
    for n in ORDER:
        if n not in P: continue
        pb = r.pose.bones[n]; bpy.context.view_layer.update()
        M = pb.matrix.copy(); cur = (M.to_3x3() @ V((0, 1, 0))).normalized()
        d = V(P[n]).normalized()
        q = cur.rotation_difference(d)
        h = M.translation.copy(); M2 = q.to_matrix().to_4x4() @ M; M2.translation = h; pb.matrix = M2
    bpy.context.view_layer.update()


def ik2(r, side, target, pole):
    """two-bone reach: armature-space wrist target, pole = elbow bend direction. Uses the current spine pose."""
    sh = r.pose.bones["upperarm01." + side].head.copy()
    L1 = sum(r.data.bones[b + "." + side].length for b in ("upperarm01", "upperarm02"))
    L2 = sum(r.data.bones[b + "." + side].length for b in ("lowerarm01", "lowerarm02"))
    d = V(target) - sh; D = min(d.length, (L1 + L2) * 0.995); dn = d.normalized()
    a = math.acos(max(-1, min(1, (L1 * L1 + D * D - L2 * L2) / (2 * L1 * D))))
    p = (V(pole) - dn * V(pole).dot(dn)).normalized()
    up = (dn * math.cos(a) + p * math.sin(a)).normalized()
    el = sh + up * L1
    lo = (sh + dn * D - el).normalized()
    return up, lo


def apply(r, P, frame=None, reach=None):
    """P: bone -> armature-space direction. reach: {side: (wrist_target, pole, hand_dir or None)}"""
    P = dict(P)
    _set(r, P)
    if reach:
        for side, (tgt, pole, hand) in reach.items():
            u, l = ik2(r, side, tgt, pole)
            P["upperarm." + side] = u; P["lowerarm." + side] = l
            if hand is not None: P["wrist." + side] = hand
        _set(r, P)
    if frame is not None:
        for pb in r.pose.bones:
            pb.keyframe_insert("rotation_quaternion", frame=frame, group=pb.name)


def stand(arms=0.12, fwd=0.08):
    return {"upperarm.L": V((0, arms, -1)), "lowerarm.L": V((fwd, arms * .6, -1)),
            "upperarm.R": V((0, -arms, -1)), "lowerarm.R": V((fwd, -arms * .6, -1)),
            "upperleg.L": V((0, 0.03, -1)), "lowerleg.L": DOWN, "upperleg.R": V((0, -0.03, -1)), "lowerleg.R": DOWN,
            "foot.L": V((1, 0, -0.35)), "foot.R": V((1, 0, -0.35))}
