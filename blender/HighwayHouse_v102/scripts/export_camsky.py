"""Export per-frame camera (loc, rot euler, lens) and world NIGHT value from the f-curves -> JSON for sky compositing.
blender -b film.blend --python export_camsky.py -- OUT.json"""
import bpy, sys, json
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from lib import iter_fcurves
OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene; cam = sc.camera
def fcs(idb):
    d = {}
    if idb.animation_data and idb.animation_data.action:
        for fc in iter_fcurves(idb.animation_data.action): d[(fc.data_path, fc.array_index)] = fc
    return d
cf = fcs(cam); lf = fcs(cam.data); wf = fcs(sc.world.node_tree)
night = [v for (k, i), v in wf.items() if 'NIGHT' in k]
res = {'sensor': cam.data.sensor_width, 'W': 540, 'H': 960, 'frames': {}}
for f in range(1, 2575):
    loc = [cf[('location', i)].evaluate(f) for i in range(3)]
    rot = [cf[('rotation_euler', i)].evaluate(f) for i in range(3)]
    lens = lf[('lens', 0)].evaluate(f) if ('lens', 0) in lf else cam.data.lens
    n = night[0].evaluate(f) if night else 0.0
    res['frames'][f] = [loc, rot, lens, n]
json.dump(res, open(OUT, 'w')); print('CAMSKY_OK', len(res['frames']))
