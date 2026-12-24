"""Full-body FK pose solver + baker for the Mixamo-named cast rigs (MAIN: Tripo 01a29ec3).
A pose = {bone: (rx, ry, rz) degrees, body-frame XYZ euler, RELATIVE to the parent's posed frame} + a body orientation.
Body frame of the rest pose: X = forward (face), Y = his left, Z = up. Rotations compose down the chain:
    R_world(bone) = R_world(parent) @ R_rel(bone)   (both in rest-aligned axes)  ->  posed bone matrix = R_world @ rest
Conventions (sign helpers below): torso lean forward = +ry; leg swing forward = -ry; knee flex = +ry (shin back);
arm forward raise = -ry; elbow flex (forearm forward/up) = -ry; head turn to his left = +rz; head pitch down = +ry.
Contacts are solved per frame by translating the hips: 'lock' holds a body point at the world position it had at the
lock's first frame (planted feet, palms, knees); 'ground' lifts/lowers so the lowest listed point sits on z = 0.
Baked every frame (LINEAR) so the interpolation (PCHIP per quaternion component) is exactly what renders."""
import bpy, math
from mathutils import Vector, Matrix, Euler, Quaternion

P = 'mixamorig:'
FK_BONES = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head',
            'LeftShoulder', 'LeftArm', 'LeftForeArm', 'LeftHand', 'RightShoulder', 'RightArm', 'RightForeArm', 'RightHand',
            'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'LeftToeBase', 'RightUpLeg', 'RightLeg', 'RightFoot', 'RightToeBase']

def E(rx=0, ry=0, rz=0):
    return Euler((math.radians(rx), math.radians(ry), math.radians(rz)), 'XYZ').to_matrix()

class Body:
    def __init__(self, rig):
        self.rig = rig
        self.rest = {n: rig.data.bones[P + n].matrix_local.copy() for n in FK_BONES}
        self.parent = {}
        for n in FK_BONES:
            p = rig.data.bones[P + n].parent
            while p is not None and p.name[len(P):] not in FK_BONES:
                p = p.parent
            self.parent[n] = p.name[len(P):] if p is not None else None
        self.length = {n: rig.data.bones[P + n].length for n in FK_BONES}

    def solve(self, pose, orient, hips, ik=None):
        """pose: bone -> 3x3 relative rotation (body axes); orient: 3x3 whole-body rotation; hips: world pos of the Hips head.
        ik: {'R'|'L': (wrist_target, pole_point, hand_rot3x3 or None, weight, hand_weight)} analytic 2-bone arm IK, blended.
        Returns world 4x4 matrices of every FK bone (armature space == world, the rig sits at the origin)."""
        W, R = {}, {}
        ik = ik or {}
        E_ = {}
        for n in FK_BONES:
            p = self.parent[n]
            Rrel = pose.get(n, Matrix.Identity(3))
            R[n] = (orient if p is None else R[p]) @ Rrel
            if p is None:
                head = Vector(hips)
            else:
                off = self.rest[p].inverted() @ self.rest[n].translation   # rest head in the parent's bone space
                head = W[p] @ off
            side = 'R' if n.startswith('Right') else ('L' if n.startswith('Left') else None)
            if side in ik and n[len('Right' if side == 'R' else 'Left'):] in ('Arm', 'ForeArm', 'Hand'):
                T, pole, hrot, w, hw = ik[side]
                S = 'Right' if side == 'R' else 'Left'
                part = n[len(S):]
                if part == 'Arm' and w > 0:
                    l1 = (self.rest[S + 'ForeArm'].translation - self.rest[S + 'Arm'].translation).length
                    l2 = (self.rest[S + 'Hand'].translation - self.rest[S + 'ForeArm'].translation).length
                    d = Vector(T) - head; dist = min(max(d.length, abs(l1 - l2) + 1e-4), l1 + l2 - 1e-4)
                    dn = d.normalized()
                    a = (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)
                    a = max(-1.0, min(1.0, a)); ang = math.acos(a)
                    pv = Vector(pole) - head; pv = (pv - pv.dot(dn) * dn)
                    pv = pv.normalized() if pv.length > 1e-6 else Vector((0, 0, -1))
                    E = head + dn * (l1 * math.cos(ang)) + pv * (l1 * math.sin(ang))
                    E_[side] = (E, head + dn * dist)
                if part in ('Arm', 'ForeArm') and side in E_ and w > 0:
                    E, Tc = E_[side]
                    want = (E - head) if part == 'Arm' else (Tc - head)
                    cur = (R[n] @ self.rest[n].to_3x3()) @ Vector((0, 1, 0))
                    Rik = cur.rotation_difference(want.normalized()).to_matrix() @ R[n]
                    R[n] = R[n].to_quaternion().slerp(Rik.to_quaternion(), w).to_matrix()
                if part == 'Hand' and hrot is not None and hw > 0:
                    Rik = hrot @ self.rest[n].to_3x3().inverted()
                    R[n] = R[n].to_quaternion().slerp(Rik.to_quaternion(), hw).to_matrix()
            rot = R[n] @ self.rest[n].to_3x3()
            M = rot.to_4x4(); M.translation = head; W[n] = M
        return W

    def basis(self, W):
        """world matrices -> pose-bone basis matrices"""
        B = {}
        for n in FK_BONES:
            p = self.parent[n]
            if p is None:
                B[n] = self.rest[n].inverted() @ W[n]
            else:
                B[n] = (self.rest[p].inverted() @ self.rest[n]).inverted() @ (W[p].inverted() @ W[n])
        return B

    # named body points (world) from a solved skeleton
    def point(self, W, name):
        if name == 'chest': return W['Spine2'] @ Vector((0, 0.08, 0.12))
        if name == 'head': return W['Head'] @ Vector((0, 0.1, 0))
        if name == 'pelvis': return W['Hips'] @ Vector((0, 0.0, 0.10))
        s = 'Right' if name.endswith('R') else 'Left'
        k = name[:-1]
        if k == 'ball': return W[s + 'ToeBase'].translation.copy()
        if k == 'toe': return W[s + 'ToeBase'] @ Vector((0, self.length[s + 'ToeBase'], 0))
        if k == 'ankle': return W[s + 'Foot'].translation.copy()
        if k == 'heel': return W[s + 'Foot'] @ Vector((0, -0.05, -0.035))
        if k == 'knee': return W[s + 'Leg'].translation + (W[s + 'Leg'].to_3x3() @ Vector((0, 0, 0.055)))
        if k == 'palm': return W[s + 'Hand'] @ Vector((0, 0.075, 0.0)) + (W[s + 'Hand'].to_3x3() @ Vector((0, 0, -0.022 if s == 'Right' else 0.022)))
        if k == 'wrist': return W[s + 'Hand'].translation.copy()
        if k == 'elbow': return W[s + 'ForeArm'].translation.copy()
        if k == 'chest': return W['Spine2'] @ Vector((0, 0.08, 0.12))
        if k == 'head': return W['Head'] @ Vector((0, 0.1, 0))
        raise KeyError(name)

def qpchip(fr, qs):
    """per-component monotone cubic on sign-aligned quaternions -> function(frame) -> normalized quaternion"""
    from lib import pchip
    al = [qs[0]]
    for q in qs[1:]:
        al.append(q if al[-1].dot(q) >= 0 else -q)
    if len(fr) == 1:
        return lambda f: al[0].copy()
    cs = [pchip(fr, [q[i] for q in al]) for i in range(4)]
    def f(x):
        q = Quaternion([c(x) for c in cs]); q.normalize(); return q
    return f

def vpchip(fr, vs):
    from lib import pchip
    if len(fr) == 1:
        return lambda f: Vector(vs[0])
    cs = [pchip(fr, [v[i] for v in vs]) for i in range(3)]
    return lambda x: Vector([c(x) for c in cs])

def bake(body, keys, f0, f1, locks=(), grounds=(), step=1, report=None):
    """keys: list of (frame, pose_dict(bone->3x3), orient 3x3, hips Vector). Hold keys = repeat the pose.
    locks: list of (point, fa, fb, weight) ; grounds: list of (points tuple, fa, fb, z).
    Writes keyed rotation_quaternion for every FK bone and Hips location for frames f0..f1."""
    rig = body.rig
    keys = sorted(keys, key=lambda k: k[0])
    fr = [k[0] for k in keys]
    qf = {}
    for n in FK_BONES:
        qf[n] = qpchip(fr, [k[1].get(n, Matrix.Identity(3)).to_quaternion() for k in keys])
    of = qpchip(fr, [k[2].to_quaternion() for k in keys])
    hf = vpchip(fr, [k[3] for k in keys])
    from lib import pchip
    IKF = {}
    for side in ('R', 'L'):
        have = [k for k in keys if side in k[1].get('_ik', {})]
        if not have: continue
        def spec(k, j):
            d = k[1].get('_ik', {})
            if side in d: return d[side]
            # nearest key that has it, weight 0
            near = min(have, key=lambda h: abs(h[0] - k[0]))[1]['_ik'][side]
            return (near[0], near[1], near[2], 0.0, 0.0)
        sp = [spec(k, j) for j, k in enumerate(keys)]
        tf = vpchip(fr, [Vector(x[0]) for x in sp]); pf = vpchip(fr, [Vector(x[1]) for x in sp])
        wf = pchip(fr, [x[3] for x in sp]) if len(fr) > 1 else (lambda f, v=sp[0][3]: v)
        hwf = pchip(fr, [x[4] if x[2] is not None else 0.0 for x in sp]) if len(fr) > 1 else (lambda f, v=sp[0][4]: v)
        hq = qpchip(fr, [(x[2] if x[2] is not None else Matrix.Identity(3)).to_quaternion() for x in sp])
        IKF[side] = (tf, pf, wf, hq, hwf)
    def ik_at(f):
        return {s_: (v[0](f), v[1](f), v[3](f).to_matrix(), max(0.0, min(1.0, v[2](f))), max(0.0, min(1.0, v[4](f)))) for s_, v in IKF.items()}
    held = {}
    corr_prev = Vector()
    out = {}
    for f in range(f0, f1 + 1, step):
        pose = {n: qf[n](f).to_matrix() for n in FK_BONES}
        orient = of(f).to_matrix(); hips = hf(f); ikf = ik_at(f)
        W = body.solve(pose, orient, hips, ikf)
        corr = Vector()
        act = [l for l in locks if l[1] <= f <= l[2]]
        if act:
            tw = 0; acc = Vector()
            for (pt, fa, fb, w) in act:
                key = (pt, fa)
                cur = body.point(W, pt) + corr_prev * 0   # position without correction
                if key not in held:
                    held[key] = body.point(W, pt) + corr_prev
                acc += (held[key] - cur) * w; tw += w
            corr = acc / tw
        for (pts, fa, fb, z) in grounds:
            if fa <= f <= fb:
                zmin = min((body.point(W, p) + corr).z for p in pts)
                corr.z += z - zmin
        corr_prev = corr
        hips2 = hips + corr
        W = body.solve(pose, orient, hips2, ikf)
        B = body.basis(W)
        for n in FK_BONES:
            pb = rig.pose.bones[P + n]; pb.rotation_mode = 'QUATERNION'
            loc, rot, sca = B[n].decompose()
            pb.rotation_quaternion = rot
            pb.keyframe_insert('rotation_quaternion', frame=f)
            if n == 'Hips':
                pb.location = loc; pb.keyframe_insert('location', frame=f)
        out[f] = W
        if report and f in report:
            print('BODY', f, {p: tuple(round(c, 3) for c in body.point(W, p)) for p in report[f]}, flush=True)
    return out

def linear_all(rig):
    from lib import iter_fcurves
    ad = rig.animation_data
    if not ad or not ad.action: return
    for fc in iter_fcurves(ad.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
