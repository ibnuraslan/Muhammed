"""Pose helpers: rotations given as armature-space (world-axis) deltas relative to the parent's motion."""
import math
from mathutils import Matrix, Quaternion
R_ = math.radians
def rotw(seq):
    M = Matrix.Identity(3)
    for ax, d in seq: M = Matrix.Rotation(R_(d), 3, ax) @ M
    return M
def lq(rig, n, seq):
    R = rig.data.bones[n].matrix_local.to_3x3().normalized()
    return (R.inverted() @ rotw(seq) @ R).to_quaternion()
def pose(rig, P, frame=None, reset=True):
    """P: {bone: [('X',deg),('Z',deg)...]} ; root/hips location via '@loc'"""
    if reset:
        for pb in rig.pose.bones:
            pb.rotation_quaternion = Quaternion(); pb.location = (0, 0, 0)
    for n, seq in P.items():
        if n.endswith("@loc"):
            rig.pose.bones[n[:-4]].location = seq
        else:
            rig.pose.bones[n].rotation_quaternion = lq(rig, n, seq)
    if frame is not None:
        for n in P:
            b = n[:-4] if n.endswith("@loc") else n
            pb = rig.pose.bones[b]
            pb.keyframe_insert("location" if n.endswith("@loc") else "rotation_quaternion", frame=frame, group=b)
