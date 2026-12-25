"""WTF-011 v201: build the whole film. blender -b --factory-startup --python film.py -- OUT.blend [stages]"""
import bpy, sys, os, math, random, json
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
A_ = sys.argv[sys.argv.index('--') + 1:]
OUT = os.path.abspath(A_[0])
STAGES = A_[1].split(',') if len(A_) > 1 else ['f_setup', 'f_perf', 'f_dev', 'f_cam']
for st in STAGES:
    print('=== STAGE', st, flush=True)
    exec(open(os.path.join(HERE, st + '.py')).read())
if 'f_cam' not in STAGES:
    bpy.ops.wm.save_as_mainfile(filepath=OUT); print('SAVED', OUT)
