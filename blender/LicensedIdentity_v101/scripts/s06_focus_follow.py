"""Focus follow, run on the saved film:  blender -b film.blend --python s06_focus_follow.py
Depth of field (f/5.6) was keyed only in S17/S19; in the close-ups of S2, S20 and S21 the focus sat at 2.5-6 m while
the subject was 0.15-1.4 m away (blurred frames). Keying only those spans made the frames between them interpolate
to wrong distances (full-res frame 1700 was out of focus), so the focus now follows the camera's look-at target on
EVERY 2nd frame of the whole film (old focus keys cleared first). Saves in place."""
import bpy
S = bpy.context.scene; c = S.camera; d = c.data.dof
CT = [x.target for x in c.constraints if x.type in ('TRACK_TO', 'DAMPED_TRACK')][0]
n = 0
if c.data.animation_data and c.data.animation_data.action:
    for fc in [fc for L in c.data.animation_data.action.layers for st in L.strips for cb in st.channelbags for fc in cb.fcurves if 'focus_distance' in fc.data_path or 'aperture_fstop' in fc.data_path]:
        fc.keyframe_points.clear()
for a, b in ((1, 6113),):
    for f in range(a, b + 1, 2):
        S.frame_set(f)
        d.focus_distance = max(0.05, (CT.matrix_world.translation - c.matrix_world.translation).length)
        d.keyframe_insert("focus_distance", frame=f); n += 1
        d.aperture_fstop = min(16.0, max(5.6, 5.6 * 1.4 / max(0.05, d.focus_distance)))   # close-ups (props in hand) keep the whole prop sharp
        d.keyframe_insert("aperture_fstop", frame=f)
print("FOCUS_FOLLOW keys", n)
S.frame_set(1)
bpy.ops.wm.save_mainfile(compress=True)
