# monitor feed stills (landscape) from the built blend: nested colony (MOTHER tag), crowding babies, nested with GRANDMA tag
import bpy, sys, os, math
from mathutils import Vector as V
out = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene; r = sc.render; CAM = bpy.data.objects['Cam']
CAM.animation_data_clear(); CAM.data.animation_data_clear()
r.resolution_x, r.resolution_y = 1000, 600; sc.cycles.samples = 48; r.use_motion_blur = False
CAM.data.sensor_fit = 'HORIZONTAL'; CAM.data.lens = 35; CAM.data.dof.use_dof = False
def shot(f, loc, tgt, name):
    sc.frame_set(f); CAM.location = V(loc); CAM.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update(); r.filepath = os.path.join(out, name); bpy.ops.render.render(write_still=True)
MB0 = V((100, 0, -12)); MC0 = V((100, 0, 0))
shot(1530, MB0 + V((0.3, -5.6, 0.6)), MB0 + V((0, 0, 0.25)), 'mon_nested.png')
D = V((-0.45, -0.55, 0.70)).normalized()
shot(1176, MC0 + V((0.2, -3.9, 1.0)), MC0 + D * 0.3, 'mon_crowd.png')
t = bpy.data.objects['R_Mother9_Tag']; t.data.body = 'GRANDMA'
p = bpy.data.objects['R_Mother9_Plate']; p.scale.x = (0.155 * 7 + 0.14) * 1.6
pm = p.active_material; pm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.9, 0.55, 0.02, 1)
for n in ('R_Mother9_Ring',):
    m = bpy.data.objects[n].active_material; m.node_tree.nodes['E'].inputs['Color'].default_value = (1.0, 0.7, 0.1, 1)
shot(1530, MB0 + V((0.3, -5.6, 0.6)), MB0 + V((0, 0, 0.25)), 'mon_grandma.png')
