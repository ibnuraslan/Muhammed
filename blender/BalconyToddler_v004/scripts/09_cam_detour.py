"""Preview fix: in the S18->S19 crane-up (f1000-1030) the man's head crossed the bottom corner of the frame close
to the lens. CAM_Film now swings out from the wall and up on the way (offset (0, -0.45, +0.20) m at the middle,
sin^2 ease, zero at both ends), so the move stays continuous and clears his head.
blender -b in.blend --python 09_cam_detour.py -- out.blend"""
import bpy, sys, math
from mathutils import Vector
from bpy_extras.anim_utils import action_get_channelbag_for_slot
OUT = sys.argv[sys.argv.index("--") + 1]
cam = bpy.data.objects["CAM_Film"]; ad = cam.animation_data
cb = action_get_channelbag_for_slot(ad.action, ad.action_slot)
S, E, D = 1000, 1030, Vector((0.0, -0.45, 0.20))
for fc in cb.fcurves:
    if fc.data_path != "location": continue
    for k in fc.keyframe_points:
        f = k.co[0]
        if S < f < E:
            w = math.sin(math.pi * (f - S) / (E - S)) ** 2
            k.co[1] += D[fc.array_index] * w; k.handle_left[1] += D[fc.array_index] * w; k.handle_right[1] += D[fc.array_index] * w
    fc.update()
print("[detour] CAM_Film", S, E, tuple(D))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("[detour] saved", OUT)
