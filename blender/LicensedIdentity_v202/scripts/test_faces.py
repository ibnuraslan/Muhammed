import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mathutils import Vector
import hairfix, wardrobe, char as CH
from hlib import srgb, coll
RIG, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
root, rig, body = CH.append_grafter(RIG, coll('CHAR')); hairfix.apply(); wardrobe.lead()
sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.resolution_x = sc.render.resolution_y = 300
for nm, loc, e in (('K', (1.5, 0.9, 2.0), 160), ('F', (1.6, -1.2, 1.5), 60)):
    l = bpy.data.objects.new(nm, bpy.data.lights.new(nm, 'AREA')); sc.collection.objects.link(l); l.location = loc; l.data.energy = e; l.data.size = 1
    l.rotation_euler = (Vector((0, 0, 1.6)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 85
cam.location = (0.95, 0.1, 1.64); cam.rotation_euler = (Vector((0.05, 0, 1.62)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
kb = body.data.shape_keys.key_blocks
TESTS = {'happy': {'happy': 1.0}, 'smile': {'smile': 1.0}, 'brows_up': {'brows_up': 1.0}, 'smile_bu': {'smile': 0.9, 'brows_up': 0.8},
         'surprised': {'surprised': 1.0}, 'eyes_wide': {'eyes_wide': 1.0}, 'sad': {'sad': 1.0}, 'angry': {'angry': 1.0}}
for t, d in TESTS.items():
    for k in kb:
        if k.name != 'Basis': k.value = 0
    for k, v in d.items(): kb[k].value = v
    sc.render.filepath = os.path.join(OUT, f'face_{t}.png'); bpy.ops.render.render(write_still=True)
