"""Camera continuity check: per-frame camera travel and turn; flags >0.25 m or >20 deg in one frame (except the two flash cuts).
blender -b B.blend --python cam_check.py"""
import bpy
sc = bpy.context.scene; cam = sc.camera; cuts = {int(sc.get("T1", -1)), int(sc.get("T2", -1))}
prev = None; bad = []; mx = (0, 0)
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f); M = cam.matrix_world.copy()
    if prev is not None and f not in cuts:
        d = (M.translation - prev.translation).length
        a = prev.to_quaternion().rotation_difference(M.to_quaternion()).angle * 57.2958; a = min(a, 360 - a)
        if d > mx[0]: mx = (d, f)
        if d > 0.25 or a > 20: bad.append((f, round(d, 2), round(a, 1)))
    prev = M
print("CAMCHECK max_step_m %.3f at f%d; jumps outside cuts: %s" % (mx[0], mx[1], bad[:20]))
