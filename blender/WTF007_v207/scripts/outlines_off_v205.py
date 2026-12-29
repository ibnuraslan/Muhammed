"""WTF-007 v205: every highlight outline off (MASTER_CHECKLIST Dec 28: no stray glowing/coloured outlines).
blender -b WTF007_v204_60fps.blend --python outlines_off_v205.py -- OUT.blend"""
import bpy, sys
ng = bpy.context.scene.compositing_node_group
act = ng.animation_data.action
fcs = [fc for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves] if hasattr(act, 'layers') else list(act.fcurves)
for fc in fcs:
    if 'STR_' in fc.data_path:
        for k in fc.keyframe_points: k.co.y = 0.0; k.handle_left.y = 0.0; k.handle_right.y = 0.0
        print('OFF', fc.data_path, max(k.co.y for k in fc.keyframe_points))
for n in ng.nodes:
    if n.name.startswith('STR_'): n.outputs[0].default_value = 0.0
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--') + 1], compress=True); print('V205_SAVED')
