"""LicensedIdentity v201: build the whole film.
blender -b --factory-startup --python film.py -- RIG.blend UI_DIR OUT.blend [stages]
Stages (exec'd in one namespace): f_setup (sets, cast, props, world) -> f_perf (all acting, props) -> f_dev (devices,
UI panels, compositor, grade) -> f_cam (the one camera) -> f_final (render settings, VO, save)."""
import bpy, sys, os, math, random, glob, json
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
A_ = sys.argv[sys.argv.index('--') + 1:]
RIG, UI, OUT = os.path.abspath(A_[0]), os.path.abspath(A_[1]), os.path.abspath(A_[2])
ONLY = A_[3].split(',') if len(A_) > 3 else None
for st in ('f_setup', 'f_perf', 'f_extras', 'f_cam', 'f_dev', 'f_final'):
    print('=== STAGE', st, flush=True)
    exec(open(os.path.join(HERE, st + '.py')).read())
