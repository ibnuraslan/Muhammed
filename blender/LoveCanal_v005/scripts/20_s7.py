"""LoveCanal v005 S7 (625-764): the neighbour reads in the wide.
The camera pushes further in (ends 20 m from the cut face instead of 24.6 m) and the neighbour walks up to the
front edge of the lawn (ends at y -5.95, between the fence pieces at x 597.7 / 600.1), facing the camera.
blender -b in.blend -P 20_s7.py -- out.blend"""
import bpy, sys
out = sys.argv[sys.argv.index("--") + 1:][0]
OB = bpy.data.objects
def fcurves(a):
    if hasattr(a, "fcurves"):
        try: return list(a.fcurves)
        except Exception: pass
    return [fc for l in a.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
cam = bpy.context.scene.camera
def sm(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
F = {i: next(fc for fc in fcurves(cam.animation_data.action) if fc.data_path == "location" and fc.array_index == i) for i in (1, 2)}
n = 0
# wide on the whole cut-away -> a medium-wide of the neighbour at the lawn edge (cut face still under her)
for i, (a_, b_) in ((1, (-43.0, -13.2)), (2, (4.0, 1.05))):
    for k in F[i].keyframe_points:
        if 625 <= k.co.x <= 764:
            v = a_ + (b_ - a_) * sm((k.co.x - 625) / 139.0); d = v - k.co.y
            k.co.y = v; k.handle_left.y += d; k.handle_right.y += d; n += 1
    F[i].update()
o = OB["Neighbour_S7"]
for fc in fcurves(o.animation_data.action):
    if fc.data_path == "location" and fc.array_index == 1:
        for k in fc.keyframe_points:
            if int(round(k.co.x)) == 625: k.co.y = -3.6; k.handle_left.y = -3.6; k.handle_right.y = -3.6
        fc.update()
print("[s7] camera keys", n)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("[s7] saved", out)
