import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *; from char import *; from skier import *; from anim import *
A = sys.argv[sys.argv.index('--') + 1:]; RIG, AS, OUT = A
sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 300, 400; sc.cycles.samples = 10; sc.cycles.use_adaptive_sampling = False
S = build_main(RIG, AS, coll('CHAR'))
key_root(S, 1, (60, 0, 0))
stand_poles(S, 1); double_pole(S, 10, 50, 40, 10); tuck(S, 60)
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
for f in (1, 10, 21, 30, 40, 60):
    sc.frame_set(f)
    for j, (l, t) in enumerate((((63.2, -2.2, 1.3), (60.1, 0, 0.75)), ((60.2, -3.6, 1.0), (60.1, 0, 0.75)))):
        cam.location = l; cam.rotation_euler = look_euler(l, t); cam.data.lens = 35
        sc.render.filepath = f'{OUT}/k{f:03d}_{j}.png'; bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT + '/ski_test.blend')
