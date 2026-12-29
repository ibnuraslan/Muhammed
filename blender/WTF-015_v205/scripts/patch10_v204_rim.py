"""v204: outline glow 0.8 -> 1.2 (0.8 was invisible on the close-ups; 2.2 washed her out)."""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v204_lib import *
for o in bpy.data.objects:
    for fc in fcurves(o):
        if fc.data_path == '["rim"]':
            for k in fc.keyframe_points: k.co.y *= 1.5; k.handle_left.y *= 1.5; k.handle_right.y *= 1.5
bpy.ops.wm.save_mainfile(compress=True); print('PATCH10 DONE')
