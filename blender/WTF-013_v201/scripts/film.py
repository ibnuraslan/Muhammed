"""WTF-013 v201 "The Caterpillar That Wears Its Victims' Body Parts": the whole film in one pass.
blender -b --factory-startup --python film.py -- MAIN_RIG.blend ASSETS_DIR OUT.blend
ASSETS_DIR holds ph/ (Poly Haven CC0). Plan: blender/director/plans/WTF-013_PLAN.md (audited).
Built to the client VO from the start (frames = 1 + round(VO seconds * 60); VO 26.59 s, last word ends 26.34 s; film 1-1700).
Stages (exec'd in order, shared globals): set.py -> critters.py -> anim.py -> cast.py -> camera.py"""
import bpy, sys, os, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lib import *
import char as CH
A_ = sys.argv[sys.argv.index('--') + 1:]
RIG, AS, OUT = [os.path.abspath(x) for x in A_[:3]]
PH = os.path.join(AS, 'ph')
FEND = 1700
V = Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
OB = bpy.data.objects
sc = bpy.context.scene; vl = bpy.context.view_layer
sc.render.fps = 60; sc.frame_start = 1; sc.frame_end = FEND; sc.render.engine = 'CYCLES'
rnd = random.Random(1300)
STAGES = ['set.py', 'critters.py', 'anim.py', 'cast.py', 'camera.py']
ONLY = os.environ.get('WTF_STAGES')
for st in STAGES:
    print('STAGE', st, flush=True)
    exec(open(os.path.join(HERE, st)).read())
    if ONLY and st == ONLY: break
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT)
