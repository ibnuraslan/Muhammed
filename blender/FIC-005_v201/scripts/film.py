"""FIC-005 v201: build the whole film.
blender -b --factory-startup --python film.py -- RIGDIR UI_DIR OUT.blend
RIGDIR holds Main_rig.blend, Older_rig.blend, Woman_rig.blend, Second_rig.blend.
Stages exec'd in one namespace: f_setup (sets, cast, props, world) -> f_perf (acting, props, effects) -> f_cam (the one camera)
-> f_final (grade, render settings, save)."""
import bpy, sys, os, math, random, json
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
A_ = sys.argv[sys.argv.index('--') + 1:]
RIGDIR, UI, OUT = os.path.abspath(A_[0]), os.path.abspath(A_[1]), os.path.abspath(A_[2])
STAGES = A_[3].split(',') if len(A_) > 3 else ['f_setup', 'f_perf', 'f_cam', 'f_final']
for st in STAGES:
    print('=== STAGE', st, flush=True)
    exec(open(os.path.join(HERE, st + '.py')).read())
