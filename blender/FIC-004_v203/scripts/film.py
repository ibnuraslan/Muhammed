"""FIC-004 v201: build the whole film.
blender -b --factory-startup --python film.py -- RIGDIR UI_DIR OUT.blend [stop_after_stage]
Stages (exec'd in one namespace): f_setup (world, sets, cast) -> f_perf (acting, props, camera queue) -> f_cam (the one camera)
-> f_dev (devices, pre-rendered panel images, compositor grade) -> f_final (render settings, VO/SFX strip, save)."""
import bpy, sys, os, math, random, glob, json
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
A_ = sys.argv[sys.argv.index('--') + 1:]
RIGD, UI, OUT = os.path.abspath(A_[0]), os.path.abspath(A_[1]), os.path.abspath(A_[2])
STOP = A_[3] if len(A_) > 3 else None
for st in ('f_setup', 'f_perf', 'f_cam', 'f_dev', 'f_final'):
    print('=== STAGE', st, flush=True)
    exec(open(os.path.join(HERE, st + '.py')).read())
    if STOP == st:
        bpy.ops.wm.save_as_mainfile(filepath=OUT); print('STOPPED_AFTER', st); break
