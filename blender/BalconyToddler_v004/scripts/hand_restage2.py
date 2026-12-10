"""Re-stage (LESSONS 2.15, simplest clean contact): S25-S26 (f1497-1751) grandma's hands rest on TOP of the
toddler's shoulders from behind, fingers forward over the shoulder, instead of squeezing between his arms
and ribs. The pose change happens at f1497, inside the whip along the facade (off screen).
Her finger keys in that range are replaced by the relaxed preset; the toddler's arms hang free.
blender -b in.blend --python hand_restage2.py -- out.blend"""
import bpy, sys, math
from mathutils import Vector
from bpy_extras.anim_utils import action_get_channelbag_for_slot
OUT = sys.argv[sys.argv.index("--") + 1]
P = "/home/user/Muhammed/blender/pipeline/"
exec(open(P + "hand_poses.py").read())
sc = bpy.context.scene
GM = bpy.data.objects["Grandma"]; TD = bpy.data.objects["Toddler"]
F0, F1 = 1497, 1751
ad = GM.animation_data; cb = action_get_channelbag_for_slot(ad.action, ad.action_slot)
for fc in cb.fcurves:
    if any(t in fc.data_path for t in ('"IK_hand.', '"Pole_elbow.', '"finger')):
        for k in [k for k in fc.keyframe_points if F0 <= k.co[0] <= F1][::-1]: fc.keyframe_points.remove(k, fast=True)
        fc.update()
for f in range(F0, F1 + 1, 2):
    sc.frame_set(f); W = TD.matrix_world
    fwd = W.to_3x3() @ TD.pose.bones["spine03"].matrix.to_3x3() @ Vector((0, 0, 1)); fwd.z = 0; fwd.normalize()
    for s in "LR":
        sh = W @ TD.pose.bones["upperarm01." + s].head          # toddler shoulder joint
        nk = W @ TD.pose.bones["neck01"].head
        top = sh.lerp(nk, 0.35) + Vector((0, 0, 0.045)) - fwd * 0.01   # top of the shoulder, on the pyjama
        place_hand(GM, s, f, top, Vector((0, 0, -1)), (fwd + Vector((0, 0, -0.35))).normalized(), skin=0.012)
        gsh = GM.matrix_world @ GM.pose.bones["upperarm01." + s].head
        side = (sh - nk); side.z = 0; side = side.normalized()
        pb = GM.pose.bones["Pole_elbow." + s]; nm = "Pole_elbow." + s
        pole = gsh.lerp(top, 0.5) + side * 0.35 - fwd * 0.15
        pb.location = GM.data.bones[nm].matrix_local.to_3x3().inverted() @ (GM.matrix_world.inverted() @ pole - GM.data.bones[nm].head_local)
        pb.keyframe_insert("location", frame=f, group=nm)
        apply_pose(GM, s, "relaxed", f, 1.0)
print("[restage2] grandma hands on the toddler's shoulders", F0, F1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("[restage2] saved", OUT)
