"""ESC-001 v201 "Print Every Email Sent in One Day": the whole film in one pass.
blender -b --factory-startup --python film.py -- RIG.blend ASSETS_DIR OUT.blend
ASSETS_DIR holds sf/ (Sketchfab CC-BY GLBs), ph/ (Poly Haven CC0), tex/ (textures.py output).
Stages (exec'd in order, shared globals): set.py -> props.py -> perf.py -> devices.py -> camera.py
Plan: blender/director/plans/ESC-001_PLAN.md (timed from the script, 2.7 w/s + 0.4 s per break; frames 1-3979)."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lib import *
import char as CH
A = sys.argv[sys.argv.index('--') + 1:]
RIG, AS, OUT = os.path.abspath(A[0]), os.path.abspath(A[1]), os.path.abspath(A[2])
SF, PH, TX = os.path.join(AS, 'sf'), os.path.join(AS, 'ph'), os.path.join(AS, 'tex')
FONT_P = os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
FEND = 3979
V = Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
OB = bpy.data.objects
sc = bpy.context.scene; vl = bpy.context.view_layer
sc.render.fps = 60; sc.frame_start = 1; sc.frame_end = FEND; sc.render.engine = "CYCLES"
rnd = random.Random(2312)
# beat frames (plan table): B[n] = (first, last)
B = {1: (1, 112), 2: (112, 334), 3: (334, 512), 4: (512, 690), 5: (690, 823), 6: (847, 1003), 7: (1003, 1158), 8: (1158, 1292),
     9: (1316, 1427), 10: (1427, 1627), 11: (1627, 1827), 12: (1851, 2029), 13: (2053, 2208), 14: (2208, 2364), 15: (2364, 2430),
     16: (2430, 2630), 17: (2654, 2832), 18: (2856, 3012), 19: (3012, 3167), 20: (3167, 3367), 21: (3391, 3458), 22: (3482, 3749),
     23: (3773, 3906), 24: (3906, FEND)}
STAGES = ['set.py', 'props.py', 'perf.py', 'devices.py', 'camera.py']
ONLY = os.environ.get('ESC_STAGES')
for st in STAGES:
    print('STAGE', st, flush=True)
    exec(open(os.path.join(HERE, st)).read())
    if ONLY and st == ONLY: break
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT)
