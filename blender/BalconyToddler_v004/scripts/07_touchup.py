"""Last hand touch-ups from the final finger scan and the hand-to-hand check:
- S17-S20 (f905-1410): the climbing man held both shins at the same height and his fingers met between the
  toddler's legs; his left hand now holds 4 cm higher on the legs and his right 4 cm lower, each 6 mm further out to the side (same timing), so the fingertips of the two hands no longer touch behind the legs.
-  as the lady raises her right arm to point (S10, f552-566)
her index finger passed through her own bob hair and collar. Her hand now travels 10 cm further in front
of her face on the way up (same timing, 6-frame taper).
blender -b in.blend --python 07_touchup.py -- out.blend"""
import bpy, sys
from mathutils import Vector
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
def push_away(ch, side, f0, f1, dist, fwd=0.0, taper=10):
    rig = bpy.data.objects[ch]; bn = "IK_hand." + side; pb = rig.pose.bones[bn]; B = rig.data.bones[bn]
    toL = (rig.matrix_world.to_3x3() @ B.matrix_local.to_3x3()).inverted(); W = rig.matrix_world
    base = {}
    for f in range(f0 - taper, f1 + taper + 1):
        sc.frame_set(f)
        hand = W @ rig.pose.bones["wrist." + side].head; chest = W @ rig.pose.bones["spine03"].head
        out = hand - chest; out.z = 0; out = out.normalized() if out.length > 1e-4 else Vector((1, 0, 0))
        facing = (W.to_3x3() @ rig.pose.bones["spine03"].matrix.to_3x3() @ Vector((0, 0, 1))); facing.z = 0
        facing = facing.normalized() if facing.length > 1e-4 else Vector()
        w = 1.0 if f0 <= f <= f1 else max(0.0, 1 - (f0 - f if f < f0 else f - f1) / float(taper))
        base[f] = (pb.location.copy(), pb.rotation_quaternion.copy(), (out * dist + facing * fwd) * w)
    for f, (loc, q, d) in base.items():
        pb.location = loc + toL @ d; pb.rotation_quaternion = q
        pb.keyframe_insert("location", frame=f, group=bn); pb.keyframe_insert("rotation_quaternion", frame=f, group=bn)
    print("[restage] %s %s %d-%d out %.2f fwd %.2f" % (ch, side, f0, f1, dist, fwd))
push_away("Lady", "R", 552, 566, 0.03, fwd=0.10, taper=6)
def shift(ch, side, f0, f1, d, taper=8):
    rig = bpy.data.objects[ch]; bn = "IK_hand." + side; pb = rig.pose.bones[bn]; B = rig.data.bones[bn]
    toL = (rig.matrix_world.to_3x3() @ B.matrix_local.to_3x3()).inverted(); base = {}
    for f in range(f0 - taper, f1 + taper + 1):
        sc.frame_set(f); w = 1.0 if f0 <= f <= f1 else max(0.0, 1 - (f0 - f if f < f0 else f - f1) / float(taper))
        base[f] = (pb.location.copy(), pb.rotation_quaternion.copy(), Vector(d) * w)
    for f, (loc, q, dd) in base.items():
        pb.location = loc + toL @ dd; pb.rotation_quaternion = q
        pb.keyframe_insert("location", frame=f, group=bn); pb.keyframe_insert("rotation_quaternion", frame=f, group=bn)
    print("[touchup] %s %s %d-%d shift %s" % (ch, side, f0, f1, d))
shift("Man", "L", 905, 1410, (-0.006, 0, 0.04)); shift("Man", "R", 905, 1410, (0.006, 0, -0.04))
import math
from mathutils import Quaternion
def uncurl(ch, bones, f0, f1, deg, taper=8):
    rig = bpy.data.objects[ch]; base = {}
    for f in range(f0 - taper, f1 + taper + 1):
        sc.frame_set(f); w = 1.0 if f0 <= f <= f1 else max(0.0, 1 - (f0 - f if f < f0 else f - f1) / float(taper))
        base[f] = ({b: rig.pose.bones[b].rotation_quaternion.copy() for b in bones}, w)
    for f, (qs, w) in base.items():
        for b, q in qs.items():
            pb = rig.pose.bones[b]; pb.rotation_quaternion = q @ Quaternion((1, 0, 0), math.radians(-deg * w / 2))
            pb.keyframe_insert("rotation_quaternion", frame=f, group=b)
    print("[touchup] %s open %s %d-%d by %d deg" % (ch, bones, f0, f1, deg))

bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("[touchup] saved", OUT)
