"""S16->S17 (f854-878): as the man climbs up beside the toddler, his head brushed the boy's shoe (0.3 mm at f866,
LESSONS: no faces pressed into objects). He now leans his head back a little as he comes up: head -20 deg,
neck -15 deg at f866, eased in and out over 12 frames each side (same timing, nothing else changes).
blender -b in.blend --python 08_head.py -- out.blend"""
import bpy, sys, math
from mathutils import Quaternion
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; rig = bpy.data.objects["Man"]
C, R = 866, 12
base = {}
for f in range(C - R, C + R + 1):
    sc.frame_set(f); base[f] = {b: rig.pose.bones[b].rotation_quaternion.copy() for b in ("head", "neck01")}
for f, qs in base.items():
    u = 1 - abs(f - C) / float(R); w = u * u * (3 - 2 * u)
    for b, a in (("head", -20), ("neck01", -15)):
        pb = rig.pose.bones[b]; pb.rotation_quaternion = qs[b] @ Quaternion((1, 0, 0), math.radians(a * w))
        pb.keyframe_insert("rotation_quaternion", frame=f, group=b)
print("[head] man leans back", C - R, C + R)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("[head] saved", OUT)
