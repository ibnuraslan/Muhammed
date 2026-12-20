"""Focus follow, run on the saved film:  blender -b film.blend --python s06_focus_follow.py
Depth of field (f/5.6) is keyed only in S17/S19; in the close-ups of S2 (tablet push), S20 (tablet push) and S21
the focus sat at 2.5-6 m while the subject was 0.15-1.4 m away (blurred frames). Here the focus distance follows the
camera's look-at target every 2 frames in those spans. Saves in place."""
import bpy
S = bpy.context.scene; c = S.camera; d = c.data.dof
CT = [x.target for x in c.constraints if x.type in ('TRACK_TO', 'DAMPED_TRACK')][0]
n = 0
for a, b in ((640, 712), (5643, 6113)):
    for f in range(a, b + 1, 2):
        S.frame_set(f)
        d.focus_distance = max(0.05, (CT.matrix_world.translation - c.matrix_world.translation).length)
        d.keyframe_insert("focus_distance", frame=f); n += 1
print("FOCUS_FOLLOW keys", n)
S.frame_set(1)
bpy.ops.wm.save_mainfile(compress=True)
