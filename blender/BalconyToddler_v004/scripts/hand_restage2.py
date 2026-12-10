"""Re-stage (LESSONS 2.15, simplest clean contact): S25-S26 (f1497-1751) grandma kneels behind the toddler with
her palms against the OUTSIDE of his upper arms, fingers pointing down along the arm (steadying him), palm
10 mm off his arm, fingers straight along it (flat_palm preset: nothing wraps round his thin arm); the hand passes then seat every touching fingertip at 0-3 mm.
Tried and rejected: v003's hands between his arms and ribs (fingers inside his arm), hands on his shoulders
(thumbs and fingers into his neck, collar and hair), palms flat on his back (fingertips into his back), hands behind his back
(out of reach from her kneel: the fingers of both hands meet), hands on her thighs (arms locked straight,
hands inside the skirt dome). The pose change is at f1497, inside the whip along the facade.
blender -b in.blend --python hand_restage2.py -- out.blend"""
import bpy, sys, math
from mathutils import Vector
from bpy_extras.anim_utils import action_get_channelbag_for_slot
from mathutils.bvhtree import BVHTree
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
miss = 0
for f in range(F0, F1 + 1, 2):
    sc.frame_set(f); W = TD.matrix_world
    fwd = W.to_3x3() @ TD.pose.bones["spine03"].matrix.to_3x3() @ Vector((0, 0, 1)); fwd.z = 0; fwd.normalize()
    for s_ in "LR":
        ua = W @ TD.pose.bones["upperarm01." + s_].head; el = W @ TD.pose.bones["lowerarm01." + s_].head
        nk = W @ TD.pose.bones["neck01"].head
        out = (ua - nk); out.z = 0; out = out.normalized()
        armdir = (el - ua).normalized()
        contact = ua.lerp(el, 0.45) + out * 0.025                 # outside of the upper arm, mid-way to the elbow
        place_hand(GM, s_, f, contact, -out, armdir, skin=0.010)
        gsh = GM.matrix_world @ GM.pose.bones["upperarm01." + s_].head
        pole = gsh.lerp(contact, 0.5) + out * 0.35 - fwd * 0.1 - Vector((0, 0, 0.15))
        nm = "Pole_elbow." + s_; pb = GM.pose.bones[nm]
        pb.location = GM.data.bones[nm].matrix_local.to_3x3().inverted() @ (GM.matrix_world.inverted() @ pole - GM.data.bones[nm].head_local)
        pb.keyframe_insert("location", frame=f, group=nm)
        apply_pose(GM, s_, "flat_palm", f, 1.0)
print("[restage2] grandma palms on the outside of his upper arms", F0, F1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("[restage2] saved", OUT)
