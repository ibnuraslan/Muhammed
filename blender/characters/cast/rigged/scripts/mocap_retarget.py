"""BVH mocap -> cast rig retargeting (numpy, runs inside Blender).

Works with the CMU BVH conversions in the MakeHuman skeleton (hip, abdomen, chest, neck, neck1, head, lcollar,
lshoulder, lelbow, lhand, lbuttock, lhip, lknee, lfoot, toeN-M.l ...). Frame 0 of every clip is a T-pose; the
retarget is a world-space delta from that T-pose:

    R_target(bone, t) = R_src(joint, t) . R_src(joint, 0)^-1 . R_target_T(bone)

where R_target_T is the cast rig's bone turned (minimal rotation) from its rest direction onto the source's
T-pose segment direction. Bone lengths come from the cast rig, so only rotations and the scaled hip path are used.
The MocapNET CMU files are labelled 25 fps but hold every frame of the 120 fps capture: pass fps=120.
"""
import numpy as np

import bvh_fk

C = np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]])   # BVH (Y up, faces +Z) -> Blender (Z up, faces -Y)

# target bone: (source rotation joint(s), direction start joint, direction end joint)
MAP = {
    "Hips": (["hip"], "hip", "abdomen"),
    "Spine": (["abdomen"], "abdomen", "chest"),
    "Spine1": (["abdomen", "chest"], "chest", "neck"),
    "Spine2": (["chest"], "chest", "neck"),
    "Neck": (["neck"], "neck", "head"),
    "Head": (["head"], "neck1", "head"),
}
for s in ("l", "r"):
    S = s.upper()
    MAP.update({
        f"Shoulder.{S}": ([f"{s}collar"], f"{s}collar", f"{s}shoulder"),
        f"Arm.{S}": ([f"{s}shoulder"], f"{s}shoulder", f"{s}elbow"),
        f"ForeArm.{S}": ([f"{s}elbow"], f"{s}elbow", f"{s}hand"),
        f"Hand.{S}": ([f"{s}hand"], f"{s}hand", f"finger3-1.{s}"),
        f"UpLeg.{S}": ([f"{s}hip"], f"{s}hip", f"{s}knee"),
        f"Leg.{S}": ([f"{s}knee"], f"{s}knee", f"{s}foot"),
        f"Foot.{S}": ([f"{s}foot"], f"{s}foot", f"toe3-1.{s}"),
    })


def quat_from_mat(R):
    """(n,3,3) -> (n,4) w,x,y,z"""
    R = np.asarray(R)
    n = R.shape[0]
    q = np.zeros((n, 4))
    tr = R[:, 0, 0] + R[:, 1, 1] + R[:, 2, 2]
    for i in range(n):
        m = R[i]
        if tr[i] > 0:
            s = np.sqrt(tr[i] + 1.0) * 2
            q[i] = [0.25 * s, (m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s]
        elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
            s = np.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2]) * 2
            q[i] = [(m[2, 1] - m[1, 2]) / s, 0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s]
        elif m[1, 1] > m[2, 2]:
            s = np.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2]) * 2
            q[i] = [(m[0, 2] - m[2, 0]) / s, (m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s]
        else:
            s = np.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1]) * 2
            q[i] = [(m[1, 0] - m[0, 1]) / s, (m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s]
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    # hemisphere continuity
    for i in range(1, n):
        if np.dot(q[i], q[i - 1]) < 0:
            q[i] = -q[i]
    return q


def mat_from_quat(q):
    q = np.asarray(q, float)
    q = q / np.linalg.norm(q, axis=-1, keepdims=True)
    w, x, y, z = q[..., 0], q[..., 1], q[..., 2], q[..., 3]
    R = np.stack([
        np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1),
        np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
        np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], -2)
    return R


def align(a, b):
    """minimal rotation matrix taking unit vector a onto unit vector b"""
    a = a / np.linalg.norm(a)
    b = b / np.linalg.norm(b)
    v = np.cross(a, b)
    c = np.dot(a, b)
    if c < -0.999999:
        ax = np.cross(a, [1, 0, 0])
        if np.linalg.norm(ax) < 1e-6:
            ax = np.cross(a, [0, 1, 0])
        ax /= np.linalg.norm(ax)
        return 2 * np.outer(ax, ax) - np.eye(3)
    vx = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + vx + vx @ vx / (1 + c)


def slerp(q0, q1, t):
    q0, q1 = np.asarray(q0, float), np.asarray(q1, float)
    d = np.sum(q0 * q1, -1, keepdims=True)
    q1 = np.where(d < 0, -q1, q1)
    d = np.abs(d)
    t = np.asarray(t, float)[..., None] if np.ndim(t) else t
    th = np.arccos(np.clip(d, -1, 1))
    s = np.sin(th)
    small = s < 1e-6
    w0 = np.where(small, 1 - t, np.sin((1 - t) * th) / np.where(small, 1, s))
    w1 = np.where(small, t, np.sin(t * th) / np.where(small, 1, s))
    r = w0 * q0 + w1 * q1
    return r / np.linalg.norm(r, axis=-1, keepdims=True)


class RigInfo:
    """rest data of the cast armature (armature space)"""

    def __init__(self, arm_obj):
        self.names = [b.name for b in arm_obj.data.bones]
        self.parent = {b.name: (b.parent.name if b.parent else None) for b in arm_obj.data.bones}
        self.rest = {b.name: np.array(b.matrix_local)[:3, :3] for b in arm_obj.data.bones}
        self.head = {b.name: np.array(b.head_local) for b in arm_obj.data.bones}
        self.tail = {b.name: np.array(b.tail_local) for b in arm_obj.data.bones}
        self.order = [b.name for b in arm_obj.data.bones]   # parents come before children


def load_clip(path, t0, t1, fps=120, out_fps=60):
    J, D, _ = bvh_fk.load(path)
    i0, i1 = int(round(t0 * fps)), int(round(t1 * fps))
    step = int(round(fps / out_fps))
    sel = np.r_[0, np.arange(i0, min(i1, len(D) - 1) + 1, step)]   # frame 0 = T-pose reference
    G, Rw, idx = bvh_fk.fk(J, D[sel])
    P = {n: G[i] @ C.T for n, i in idx.items()}
    R = {n: np.einsum("ij,njk,kl->nil", C, Rw[i], C.T) for n, i in idx.items()}
    return P, R


def retarget(rig, P, R, hip_scale=None):
    """-> dict bone -> (n,4) local quaternions (frames 1..), hips location (n,3) in Hips local rest space"""
    n = len(P["hip"]) - 1
    world = {}
    for b, (rj, d0, d1) in MAP.items():
        if b not in rig.rest:
            continue
        rest = rig.rest[b]
        rdir = rig.tail[b] - rig.head[b]
        sdir = P[d1][0] - P[d0][0]
        RT = align(rdir, sdir) @ rest
        if len(rj) == 1:
            Rs = R[rj[0]]
        else:
            qa = quat_from_mat(R[rj[0]])
            qb = quat_from_mat(R[rj[1]])
            Rs = mat_from_quat(slerp(qa, qb, 0.5))
        delta = np.einsum("nij,kj->nik", Rs[1:], Rs[0])          # R(t) R(0)^T
        world[b] = np.einsum("nij,jk->nik", delta, RT)
    # hierarchy: armature-space rotations for every bone (unmapped bones keep their rest offset)
    Wd = {}
    local = {}
    for b in rig.order:
        p = rig.parent[b]
        rest = rig.rest[b]
        if b in world:
            Wd[b] = world[b]
        elif p is not None and p in Wd:
            Wd[b] = np.einsum("nij,jk->nik", Wd[p], rig.rest[p].T @ rest)
        else:
            Wd[b] = np.repeat(rest[None], n, 0)
        if p is None:
            L = np.einsum("ji,njk->nik", rest, Wd[b])
        else:
            L = np.einsum("ij,njk->nik", (rig.rest[p].T @ rest).T, np.einsum("nji,njk->nik", Wd[p], Wd[b]))
        local[b] = quat_from_mat(L)
    # hips path
    hp = P["hip"]
    s = hip_scale if hip_scale else rig.head["Hips"][2] / hp[0][2]
    pos = hp[1:] * s
    return local, pos, s


def heading(Rhips):
    """yaw (rad) of the hips' forward axis; Blender forward is -Y"""
    f = Rhips @ np.array([0, 0, -1.0]) if False else None
    return f
