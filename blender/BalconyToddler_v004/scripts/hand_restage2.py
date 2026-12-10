"""Re-stage (LESSONS 2.1 / 2.15: frame the hand out): S25-S26 (f1497-1751) grandma's arms go round the toddler
and her hands hold just BEHIND his back, 3 cm off it, hidden from the camera by his body - no finger contact.
Tried and rejected on the finger scan: v003's hands between his arms and ribs (fingers inside his arm), hands
over his shoulders (fingers in his collar and hair), palms flat on his back (fingertips into the curve of his
upper back). Each hand is placed from the nearest point of his pyjama back every 2 frames, 9 cm either side
of his spine (the hands never meet), fingers relaxed and pointing down. The pose change is at f1497, inside the whip along the facade (off screen).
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
td_meshes = {o.name for o in TD.children}
miss = 0
for f in range(F0, F1 + 1, 2):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); W = TD.matrix_world
    pj = bpy.data.objects["Toddler.male_casualsuit04"]; ev = pj.evaluated_get(dg); me = ev.to_mesh(); Mp = pj.matrix_world
    bvh = BVHTree.FromPolygons([Mp @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); ev.to_mesh_clear()
    fwd = W.to_3x3() @ TD.pose.bones["spine03"].matrix.to_3x3() @ Vector((0, 0, 1)); fwd.z = 0; fwd.normalize()
    up = Vector((0, 0, 1)); side = fwd.cross(up).normalized()          # toddler's right -> left axis
    back_c = (W @ TD.pose.bones["spine04"].head).lerp(W @ TD.pose.bones["spine05"].head, 0.5)
    for s, sg in (("L", 1), ("R", -1)):
        sL = (W @ TD.pose.bones["upperarm01." + s].head - back_c); sL.z = 0
        lat = sL.normalized() * 0.09
        loc, nor, idx, dd = bvh.find_nearest(back_c + lat - fwd * 0.25, 0.5)   # his pyjama back, nearest point
        if loc is None: miss += 1; loc = back_c + lat - fwd * 0.09
        fdir = (-up * 0.8 - lat.normalized() * 0.3).normalized()
        place_hand(GM, s, f, loc, fwd, fdir, skin=0.03)
        gsh = GM.matrix_world @ GM.pose.bones["upperarm01." + s].head
        pole = gsh.lerp(loc, 0.5) + lat.normalized() * 0.35 - up * 0.25
        nm = "Pole_elbow." + s; pb = GM.pose.bones[nm]
        pb.location = GM.data.bones[nm].matrix_local.to_3x3().inverted() @ (GM.matrix_world.inverted() @ pole - GM.data.bones[nm].head_local)
        pb.keyframe_insert("location", frame=f, group=nm)
        apply_pose(GM, s, "relaxed", f, 1.0)
print("[restage2] grandma hands held 3 cm behind the toddler's back", F0, F1, "ray misses", miss)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("[restage2] saved", OUT)
