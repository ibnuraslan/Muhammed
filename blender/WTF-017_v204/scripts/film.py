"""WTF-017 v201 "The Man Hidden Inside a Roman Jar for 1,600 Years": the whole film in one pass.
blender -b --factory-startup --python film.py -- MAIN_RIG.blend ASSETS_DIR OUT.blend
ASSETS_DIR holds sf/ (Sketchfab CC-BY GLBs via Objaverse) and ph/ (Poly Haven CC0).
Plan: blender/director/plans/WTF-017_PLAN.md (frames = 1 + round(VO seconds * 60); VO 35.4 s, film 1-2140).
Stages (exec'd in order, shared globals): set.py -> skel.py -> story.py -> cast.py -> devices.py -> camera.py"""
import bpy, sys, os, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lib import *
import char as CH
A = sys.argv[sys.argv.index('--') + 1:]
RIG, AS, OUT = [os.path.abspath(x) for x in A[:3]]
SF, PH = os.path.join(AS, 'sf'), os.path.join(AS, 'ph')
BRAND = os.path.join(HERE, '..', '..', 'assets', 'brand')
FONT_P = os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
FEND = 2260          # v204: film 1-2140 + 2 s moving end-card shot (credits band over MAIN brushing)
V = Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
OB = bpy.data.objects
sc = bpy.context.scene; vl = bpy.context.view_layer
sc.render.fps = 60; sc.frame_start = 1; sc.frame_end = FEND; sc.render.engine = 'CYCLES'
rnd = random.Random(2017)
STAGES = ['set.py', 'skel.py', 'story.py', 'cast.py', 'devices.py', 'camera.py']
ONLY = os.environ.get('WTF_STAGES')
for st in STAGES:
    if not os.path.exists(os.path.join(HERE, st)): print('SKIP', st); continue
    print('STAGE', st, flush=True)
    exec(open(os.path.join(HERE, st)).read())
    if ONLY and st == ONLY: break
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT)
