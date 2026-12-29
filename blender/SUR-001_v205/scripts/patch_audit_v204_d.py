"""v204 part D (found in the full-preview watch):
 - the OTS shot (f1561-1705) started with the camera inside the anaesthesia pole (Cylinder001__0): black frame + blurred pillar
   for ~0.5 s. New dolly starts clear of it and ends where the old one did (same framing of OLDER + monitor).
 - MAIN's right elbow poked through the drape (small orange dot in the OR wides): drape inflated 12 mm (Displace, first modifier).
 - the body drape popped on at f1939; it now appears at the cut into the OR wide (f1351), so the restaged
   OR shots show the patient draped for surgery all through 'surgeons removed part of his skull'.
usage: blender -b --factory-startup IN.blend --python patch_audit_v204_d.py -- OUT.blend"""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector as V, Quaternion as Q
D = bpy.data; sc = bpy.context.scene
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'patch_audit_v204_b.py')).read()
helpers = src[src.index('def fcs_of'):src.index('MON = V(')]
exec(helpers)
OTS_T = V((0.95, 0.80, 1.62))
OTS = lerp_look(1561, 1705, V((-0.84, 1.38, 1.75)), V((-0.78, 1.30, 1.73)), OTS_T, OTS_T + V((0, 0, 0.03)), 32)
set_segment(1561, 1705, OTS)
fix_quat_signs()
n = 0
for fc in fcs_of(D.objects['BodyDrape']):
    if fc.data_path not in ('hide_render', 'hide_viewport'): continue
    for k in fc.keyframe_points:
        if abs(k.co.x - 1938.25) < 0.1: k.co.x = 1350.6; k.handle_left.x = k.handle_right.x = 1350.6; n += 1
    fc.update()
assert n == 2, n
# MAIN's right elbow poked ~1 mm through the drape (orange dot in every OR wide): inflate the drape 12 mm along its normals
dr = D.objects['BodyDrape']; m = dr.modifiers.new('PushOut', 'DISPLACE'); m.direction = 'NORMAL'; m.mid_level = 0.0; m.strength = 0.012
dr.modifiers.move(len(dr.modifiers) - 1, 0)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1], compress=True); print('D_DONE')
