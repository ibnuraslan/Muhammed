"""Re-staging moves for hand contacts the normal push cannot solve (seen in the close-up crops).
- Toddler S24-S26 (f1490-1751): both hands 6 cm further out from his sides, so his upper arms clear
  grandma's fingers on his ribs (v003 had her fingers inside his arm).
- Lady S10 (f550-640): her pointing right hand 10 cm forward/out from her chest (v003 had the curled
  fingers inside her own collar and hair).
Per-frame keys with a 10-frame taper; same timing.
blender -b in.blend --python hand_restage.py -- out.blend"""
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
for s in "LR": push_away("Toddler", s, 1490, 1751, 0.06)
push_away("Lady", "R", 550, 640, 0.10, fwd=0.04)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("[restage] saved", OUT)
