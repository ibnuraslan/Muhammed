"""Finishing touches after the hand passes (seen on the end-shot stills):
- the toddler's arms hang naturally again in S24-S26 (undo hand_restage.py's 6 cm push; grandma's hands
  are on his shoulders now, nothing needs the clearance)
- softer face fills so grandma's face is not bleached (LESSONS 8: no white faces)
blender -b in.blend --python 06_finish.py -- out.blend"""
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
for s in "LR": push_away("Toddler", s, 1490, 1751, -0.06)
bpy.data.lights["BalconyFaceFill"].energy *= 0.5
bpy.data.lights["RoomFaceFill"].energy *= 0.6
print("[finish] toddler arms relaxed, face fills", bpy.data.lights["BalconyFaceFill"].energy, bpy.data.lights["RoomFaceFill"].energy)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("[finish] saved", OUT)
