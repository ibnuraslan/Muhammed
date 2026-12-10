"""Re-stage (LESSONS 2.1 / 2.15, simplest clean contact): S25-S26 (f1497-1751) grandma's hands rest flat on the
toddler's upper BACK, behind him (mostly hidden by his body from the camera), instead of squeezing between
his arms and ribs (v003) or draping over his shoulders into his collar and hair (tried, failed the scan).
Each palm is placed on the nearest point of his pyjama back every 2 frames (palm 6 mm off the pyjama), fingers up-and-in, flat_palm
preset. The pose change is at f1497, inside the whip along the facade (off screen).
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
        lat = sL.normalized() * 0.055
        loc, nor, idx, dd = bvh.find_nearest(back_c + lat - fwd * 0.25, 0.5)   # his pyjama back, nearest point
        if loc is None: miss += 1; loc = back_c + lat - fwd * 0.09
        fdir = (up * 0.8 - lat.normalized() * 0.45).normalized()
        place_hand(GM, s, f, loc, fwd, fdir, skin=0.006)
        gsh = GM.matrix_world @ GM.pose.bones["upperarm01." + s].head
        pole = gsh.lerp(loc, 0.5) + lat.normalized() * 0.35 - up * 0.25
        nm = "Pole_elbow." + s; pb = GM.pose.bones[nm]
        pb.location = GM.data.bones[nm].matrix_local.to_3x3().inverted() @ (GM.matrix_world.inverted() @ pole - GM.data.bones[nm].head_local)
        pb.keyframe_insert("location", frame=f, group=nm)
        apply_pose(GM, s, "flat_palm", f, 1.0)
print("[restage2] grandma palms on the toddler's upper back", F0, F1, "ray misses", miss)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("[restage2] saved", OUT)
