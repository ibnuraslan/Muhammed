"""Make the camera's rotation keys Euler-compatible key to key (no equivalent-angle flips that a retime would interpolate through).
blender -b in.blend --python fix_cam_euler.py -- out.blend"""
import bpy, sys
from mathutils import Euler
out = sys.argv[sys.argv.index('--') + 1]
cam = bpy.context.scene.camera; act = cam.animation_data.action
fcs = {}
for l in act.layers:
    for s in l.strips:
        for cb in s.channelbags:
            for fc in cb.fcurves:
                if fc.data_path == 'rotation_euler': fcs[fc.array_index] = fc
n = len(fcs[0].keyframe_points); prev = None; fixed = 0
for i in range(n):
    e = Euler([fcs[j].keyframe_points[i].co.y for j in range(3)], 'XYZ')
    if prev is not None:
        e2 = e.to_matrix().to_euler('XYZ', prev)
        if any(abs(e2[j] - e[j]) > 1e-4 for j in range(3)): fixed += 1
        e = e2
    for j in range(3):
        kp = fcs[j].keyframe_points[i]; d = e[j] - kp.co.y
        kp.co.y = e[j]; kp.handle_left.y += d; kp.handle_right.y += d
    prev = e
for fc in fcs.values(): fc.update()
print('EULER_FIXED', fixed, 'of', n)
bpy.ops.wm.save_as_mainfile(filepath=out)
