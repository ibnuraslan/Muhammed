"""v204 part C: OLDER stops studying the boom monitor before he reaches for the knife (f1925-1950).
usage: blender -b --factory-startup IN.blend --python patch_audit_v204_c.py -- OUT.blend"""
import bpy, sys
c = bpy.data.objects['Older_Rig'].pose.bones['mixamorig:Head'].constraints['LookBoomMonitor']
fc = [f for f in bpy.data.objects['Older_Rig'].animation_data.action.layers[0].strips[0].channelbags[0].fcurves if 'LookBoomMonitor' in f.data_path][0]
for k in reversed(list(fc.keyframe_points)):
    if k.co.x > 1900: fc.keyframe_points.remove(k)
for f, v in ((1925, 0.85), (1950, 0.0)): c.influence = v; c.keyframe_insert('influence', frame=f)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1], compress=True); print('C_DONE')
