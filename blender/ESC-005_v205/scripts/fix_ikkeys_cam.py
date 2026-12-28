# (exec'd by fix_ikkeys.py) finale framing: MAIN drifted out of the left edge (hips x down to -0.10) while the woman walks
# through the arch. Smooth camera truck-left (t, along the camera's local X) + dolly-back (b, local +Z) per key below,
# shaped from a per-frame solve (MAIN hips x >= 0.2, woman x <= 0.82 while crossing the arch). Zero before f3377 (cut).
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
_sc = bpy.context.scene; _cam = _sc.camera; _R = bpy.data.objects['Main_Rig']; _W = bpy.data.objects['Woman_Rig']
KEYS = [(3377, -0.2, 0.2), (3397, -0.3, 0.35), (3417, -0.45, 0.6), (3437, -0.55, 0.85), (3457, -0.65, 0.85), (3477, -0.7, 0.75),
        (3517, -0.7, 0.7), (3537, -0.55, 0.6), (3557, -0.4, 0.5), (3577, -0.25, 0.45), (3600, -0.12, 0.3), (3630, -0.03, 0.15), (3647, 0.0, 0.1)]
_sc.frame_set(3376); _cam.delta_location = (0, 0, 0); _cam.keyframe_insert('delta_location', frame=3376)
for f, t, b in KEYS:
    _sc.frame_set(f); M = _cam.matrix_world; X = M.col[0].xyz.normalized(); Z = M.col[2].xyz.normalized()
    _cam.delta_location = X * t + Z * b   # base delta is zero here (earlier camera patches end at f2483)
    _cam.keyframe_insert('delta_location', frame=f)
for f in range(3377, 3648, 10):
    _sc.frame_set(f)
    mx = w2c(_sc, _cam, _R.matrix_world @ _R.pose.bones['mixamorig:Hips'].head).x
    wx = w2c(_sc, _cam, _W.matrix_world @ _W.pose.bones['mixamorig:Hips'].head).x
    print('CAMCHK', f, round(mx, 2), round(wx, 2))
_sc.frame_set(1)
