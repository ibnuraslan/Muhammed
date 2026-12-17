"""C27 stage 6 (director review): in the wide shots the sun follows the camera so the tree, Leo and the fruit are front-lit
(3/4 key from the camera side) instead of backlit. Macro shots (before f850) keep their light.
blender -b film.blend --python b6_sunfollow.py -- out.blend"""
import bpy, sys, math
from mathutils import Vector
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; cam = sc.camera; sun = bpy.data.objects["Sun"]
F0, F1 = 850, 2370
ad = sun.animation_data
fcs = []
if ad and ad.action:
    for layer in getattr(ad.action, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags: fcs += [fc for fc in cb.fcurves if fc.data_path == "rotation_euler"]
sc.frame_set(F0); rot0 = sun.rotation_euler.copy()
for fc in fcs:
    for i in reversed(range(len(fc.keyframe_points))):
        if fc.keyframe_points[i].co.x > F0: fc.keyframe_points.remove(fc.keyframe_points[i])
tree_c = Vector((-0.05, 0.21, 2.2))
prev = None
for f in range(F0, F1 + 1, 4):
    sc.frame_set(f); e = cam.matrix_world.translation
    az = math.atan2(e.y - tree_c.y, e.x - tree_c.x) + math.radians(35)
    el = math.radians(48 if f < 2013 else 30)        # lower, warmer sun for the golden-hour ending
    sunpos = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
    eul = (-sunpos).to_track_quat('-Z', 'Y').to_euler('XYZ', prev) if prev else (-sunpos).to_track_quat('-Z', 'Y').to_euler()
    w = min(1.0, (f - F0) / 40.0)
    if w < 1.0:
        q = rot0.to_quaternion().slerp(eul.to_quaternion(), w); eul = q.to_euler('XYZ', prev) if prev else q.to_euler()
    sun.rotation_euler = eul; prev = eul.copy(); sun.keyframe_insert("rotation_euler", frame=f)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SUNFOLLOW_SAVED", OUT)
