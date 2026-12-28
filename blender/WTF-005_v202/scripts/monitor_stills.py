# v202 monitor feed stills (landscape, no label pills/rings): nested colony (plain), crowding babies (plain), nested with all three
# generations glowing (shown on "grandmother").  blender -b WTF5.blend --python monitor_stills.py -- OUT_DIR
import bpy, sys, os
from mathutils import Vector as V
out = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene; r = sc.render; CAM = bpy.data.objects['Cam']
CAM.animation_data_clear(); CAM.data.animation_data_clear()
r.resolution_x, r.resolution_y = 1000, 600; sc.cycles.samples = 48; r.use_motion_blur = False
CAM.data.sensor_fit = 'HORIZONTAL'; CAM.data.lens = 35; CAM.data.dof.use_dof = False
def shot(f, loc, tgt, name):
    sc.frame_set(f); CAM.location = V(loc); CAM.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update(); r.filepath = os.path.join(out, name); bpy.ops.render.render(write_still=True)
MB0 = V((100, 0, -12)); MC0 = V((100, 0, 0)); D = V((-0.45, -0.55, 0.70)).normalized()
shot(1460, MB0 + V((0.3, -4.6, 0.5)), MB0 + V((0, 0, 0.05)), 'mon_nested.png')
shot(1140, MC0 + V((0.2, -3.9, 1.0)), MC0 + D * 0.3, 'mon_crowd.png')
shot(1530, MB0 + V((0.3, -4.6, 0.5)), MB0 + V((0, 0, 0.05)), 'mon_grandma.png')
