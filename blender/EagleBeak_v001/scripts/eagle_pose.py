"""Eagle pose helpers. Pose rotations are given in ARMATURE space (rest orientation) as euler degrees XYZ."""
import bpy, math
from mathutils import Euler, Matrix, Quaternion
def rot(rig, bname, deg, frame=None):
    pb = rig.pose.bones[bname]; pb.rotation_mode = 'QUATERNION'
    rest = rig.data.bones[bname].matrix_local.to_3x3()
    R = Euler([math.radians(d) for d in deg], 'XYZ').to_matrix()
    q = (rest.inverted() @ R @ rest).to_quaternion()
    pb.rotation_quaternion = q
    if frame is not None: pb.keyframe_insert("rotation_quaternion", frame=frame)
def mirror(deg):  # mirror an L rotation to R (flip Y and Z rotation)
    return (deg[0], -deg[1], -deg[2])
POSES = {
  "flight": {},
  "glide_flinch": {"neck": (8, 0, 0), "head": (-15, 0, 10)},
  "perch": {"root": (-55, 0, 0), "neck": (35, 0, 0), "head": (25, 0, 0),
            "upperwing.L": (0, -35, 80), "forewing.L": (0, 0, -150), "handwing.L": (0, 10, 160),
            "shoulder.L": (0, -10, 10),
            "thigh.L": (75, 0, 0), "foot.L": (-30, 0, 0), "tail": (40, 0, 0), "tail2": (5, 0, 0)},
}
def apply(rig, name, frame=None, extra=None):
    P = dict(POSES[name]); P.update(extra or {})
    for b in rig.pose.bones:
        n = b.name
        if n in P: rot(rig, n, P[n], frame)
        elif n.endswith(".R") and n[:-2] + ".L" in P: rot(rig, n, mirror(P[n[:-2] + ".L"]), frame)
        else: rot(rig, n, (0, 0, 0), frame)
