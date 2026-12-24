"""Raise the aqua sky ambient and the street sun after the HDRI removal.  blender -b film.blend --python sky_level.py -- OUT.blend WORLD_STRENGTH SUN_SCALE"""
import bpy, sys
sys.path.insert(0, __import__('os').path.dirname(__file__))
from hlib import iter_fcurves
a = sys.argv[sys.argv.index('--') + 1:]; OUT, WS, SS = a[0], float(a[1]), float(a[2])
w = bpy.context.scene.world
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs['Strength'].default_value = WS
sun = bpy.data.objects['StreetSun'].data
for fc in iter_fcurves(sun.animation_data.action):
    for k in fc.keyframe_points: k.co.y *= SS; k.handle_left.y *= SS; k.handle_right.y *= SS
    fc.update()
print('SKY_LEVEL', WS, SS); bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
