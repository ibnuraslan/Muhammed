"""Direction-based FK posing + analytic 2-bone IK for the cast rigs built by rig_cast.py.

Character space: +X = character's left, -Y = forward, +Z = up (armature object space).
A pose spec is a dict:
  bone: (dx,dy,dz)                 aim the bone's head->tail along this direction
  bone: ((dx,dy,dz), twist_deg)    ... plus a twist about that direction
  'hips_loc': (x,y,z)              hips offset from rest (character space)
  'ik_hand.L': (target, pole)      wrist position (character space) + elbow pole direction
  'ik_foot.L': (target, pole)      ankle position (character space) + knee pole direction
Characters are placed in the world by their armature object (location + Z rotation).
"""
import bpy, math
from mathutils import Vector as V, Matrix as M, Quaternion as Q

ORDER = ['hips', 'spine', 'chest', 'neck', 'head',
         'clav.L', 'upperarm.L', 'forearm.L', 'hand.L', 'clav.R', 'upperarm.R', 'forearm.R', 'hand.R',
         'thigh.L', 'shin.L', 'foot.L', 'thigh.R', 'shin.R', 'foot.R']
IKMAP = {'ik_hand.L': ('upperarm.L', 'forearm.L'), 'ik_hand.R': ('upperarm.R', 'forearm.R'),
         'ik_foot.L': ('thigh.L', 'shin.L'), 'ik_foot.R': ('thigh.R', 'shin.R')}


def _sp(x):
    if isinstance(x, tuple) and len(x) == 2 and not isinstance(x[0], (int, float)):
        return V(x[0]), x[1]
    return V(x), 0.0


def rest_pose(ao):
    for pb in ao.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)


def _upd():
    bpy.context.view_layer.update()


def _aim(ao, n, d, tw=0.0):
    pb = ao.pose.bones[n]
    _upd()
    rest = ao.data.bones[n].matrix_local.to_3x3()
    ry = rest.col[1].normalized()
    dn = V(d).normalized()
    R = ry.rotation_difference(dn).to_matrix()
    if tw:
        R = Q(dn, math.radians(tw)).to_matrix() @ R
    R = R @ rest
    hd = pb.matrix.translation.copy()
    pb.matrix = M.Translation(hd) @ R.to_4x4()
    if n != 'hips':
        pb.location = (0, 0, 0)


def ik2(root, target, l1, l2, pole):
    d = V(target) - V(root)
    dist = max(0.02, min(d.length, (l1 + l2) * 0.999))
    n = d.normalized()
    cosA = (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)
    A = math.acos(max(-1, min(1, cosA)))
    p = V(pole) - n * V(pole).dot(n)
    if p.length < 1e-6:
        p = V((0, -1, 0)) - n * n.y
    p.normalize()
    d1 = n * math.cos(A) + p * math.sin(A)
    elbow = V(root) + d1 * l1
    tgt = V(root) + n * dist
    return d1, (tgt - elbow).normalized()


def apply(ao, spec):
    rest_pose(ao)
    _upd()
    if 'hips_loc' in spec:
        ao.pose.bones['hips'].location = ao.data.bones['hips'].matrix_local.to_3x3().inverted() @ V(spec['hips_loc'])
        _upd()
    ik_for = {}
    for k, v in spec.items():
        if k in IKMAP:
            ik_for[IKMAP[k][0]] = (k, v)
    for n in ORDER:
        if n in ik_for:
            k, (tgt, pole) = ik_for[n]
            b1, b2 = IKMAP[k]
            _upd()
            root = ao.pose.bones[b1].matrix.translation.copy()
            l1 = ao.data.bones[b1].length; l2 = ao.data.bones[b2].length
            d1, d2 = ik2(root, tgt, l1, l2, pole)
            tw1 = _sp(spec[b1])[1] if b1 in spec else 0.0
            _aim(ao, b1, d1, tw1)
            _aim(ao, b2, d2, _sp(spec[b2])[1] if b2 in spec else 0.0)
            continue
        if any(n == IKMAP[kk][1] for kk, _v in ik_for.values()):
            continue
        if n in spec:
            d, tw = _sp(spec[n])
            _aim(ao, n, d, tw)
    _upd()


def key(ao, f, spec, loc=None, rotz=None):
    """Pose and key all bones at frame f. loc/rotz place the armature object in the world."""
    if loc is not None:
        ao.location = loc; ao.keyframe_insert('location', frame=f)
    if rotz is not None:
        ao.rotation_euler = (0, 0, math.radians(rotz)); ao.keyframe_insert('rotation_euler', frame=f)
    _upd()
    apply(ao, spec)
    for pb in ao.pose.bones:
        pb.keyframe_insert('rotation_quaternion', frame=f)
        if pb.name == 'hips':
            pb.keyframe_insert('location', frame=f)


def lerp(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(len(a)))


def blend(s1, s2, t):
    out = {}
    for k in set(s1) | set(s2):
        a, b = s1.get(k), s2.get(k)
        if a is None or b is None:
            out[k] = a if b is None else b
            continue
        if k == 'hips_loc':
            out[k] = lerp(a, b, t)
        elif k in IKMAP:
            out[k] = (lerp(a[0], b[0], t), lerp(a[1], b[1], t))
        else:
            (da, ta), (db, tb) = _sp(a), _sp(b)
            out[k] = (tuple(da.lerp(db, t)), ta * (1 - t) + tb * t)
    return out


def w2c(ao, p):
    """world point -> character (armature) space, using the object's current transform"""
    return tuple(ao.matrix_world.inverted() @ V(p))


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ---------------- pose library ----------------
ARMS_DOWN = {
    'upperarm.L': (0.10, 0.02, -1), 'forearm.L': (0.05, -0.12, -1), 'hand.L': (0.03, -0.12, -1),
    'upperarm.R': (-0.10, 0.02, -1), 'forearm.R': (-0.05, -0.12, -1), 'hand.R': (-0.03, -0.12, -1),
}
GUARD = {
    'spine': (0, -0.08, 1), 'chest': (0, -0.05, 1), 'neck': (0, -0.12, 1), 'head': (0, -0.04, 1),
    'upperarm.L': (0.25, -0.35, -0.9), 'forearm.L': (-0.15, -0.75, 0.65), 'hand.L': (-0.08, -0.6, 0.8),
    'upperarm.R': (-0.25, -0.35, -0.9), 'forearm.R': (0.15, -0.75, 0.65), 'hand.R': (0.08, -0.6, 0.8),
    'hips_loc': (0, 0, -0.03),
}


TIGHT = dict(GUARD)   # high, tight guard: gloves by the cheeks (no arm reaching across the opponent)
TIGHT.update({'upperarm.L': (0.30, -0.30, -0.9), 'forearm.L': (-0.22, -0.42, 0.88), 'hand.L': (-0.1, -0.35, 0.93),
              'upperarm.R': (-0.30, -0.30, -0.9), 'forearm.R': (0.22, -0.42, 0.88), 'hand.R': (0.1, -0.35, 0.93)})


def with_(base, **kw):
    d = dict(base)
    for k, v in kw.items():
        d[k.replace('_L', '.L').replace('_R', '.R')] = v
    return d


def punch(side='R', ext=1.0, aim=(0, -1, 0.0)):
    """straight punch: ext 0 = guard, 1 = full extension along aim (character space)"""
    p = dict(GUARD)
    s = 1 if side == 'L' else -1
    a = V(aim).normalized()
    full = {'upperarm.' + side: tuple(a + V((s * 0.05, 0, 0))), 'forearm.' + side: tuple(a), 'hand.' + side: tuple(a)}
    for b in full:
        dg, _t = _sp(GUARD[b])
        p[b] = (tuple(dg.normalized().lerp(V(full[b]).normalized(), ext)), 0)
    p['chest'] = ((-s * 0.10 * ext, -0.10, 1), -s * 18 * ext)
    p['spine'] = ((-s * 0.03 * ext, -0.08, 1), -s * 8 * ext)
    return p
