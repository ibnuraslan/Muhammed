"""LoveCanal v004 staging patches after the finger fix (object-level placement only; local poses untouched).
blender -b in.blend -P 14_patch.py -- out.blend"""
import bpy, sys, math
from mathutils import Quaternion
out = sys.argv[sys.argv.index("--") + 1:][0]
OB = bpy.data.objects
def set_yaw(name, frame, yaw):
    o = OB[name]; a = o.animation_data.action
    fcs = [fc for l in a.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves] if not hasattr(a, "fcurves") else list(a.fcurves)
    q = Quaternion((0, 0, 1), math.radians(yaw))
    for fc in fcs:
        if fc.data_path == "rotation_quaternion":
            for k in fc.keyframe_points:
                if int(round(k.co.x)) == frame: k.co.y = q[fc.array_index]
            fc.update()
# S16: the father turns his right side to the camera (profile, face readable) instead of his back
set_yaw("Father_S16", 1370, 104.0)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("[patch] saved", out)
