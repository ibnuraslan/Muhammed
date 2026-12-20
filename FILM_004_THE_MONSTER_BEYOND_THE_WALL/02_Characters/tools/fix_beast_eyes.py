"""Swap the v4 eyes in final/beast.blend for the v5 eyes (symmetric on the skull, sockets, brow ridges) without a full
rebuild.   blender -b -P FILM_004_THE_MONSTER_BEYOND_THE_WALL/02_Characters/tools/fix_beast_eyes.py"""
import os, sys, bpy
sys.argv = [sys.argv[0]]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_beast as BB  # noqa
path = os.path.join(BB.FINAL, "beast.blend")
bpy.ops.wm.open_mainfile(filepath=path)
rig = bpy.data.objects["beast_rig"]; ob = bpy.data.objects["beast"]
for o in [o for o in bpy.data.objects if o.name.startswith(("beast_eye.", "beast_socket.", "beast_lid.", "beast_brow.", "beast_cornea.", "beast_eyeglow."))]:
    bpy.data.objects.remove(o)
# eye frames must be measured on the rest pose
for pb in rig.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
frames, _, _ = BB.eye_frames(ob)
BB.add_lid_bones(rig, frames)
obs = BB.eyes(rig, ob, frames)
col = bpy.data.collections.get("HOLLOW_BEAST")
for o in obs:
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)
bpy.ops.wm.save_mainfile(compress=True)
print("[beast] eyes v5 swapped, saved", path)
