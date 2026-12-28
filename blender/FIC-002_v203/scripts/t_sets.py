# test stage: pose the cast in each set, render test stills
import math
mA, wA, oA, sA = ACTORS['MAIN'], ACTORS['WOMAN'], ACTORS['OLDER'], ACTORS['SECOND']
for a, st in ((mA, (0.0, 0.0, 0, 90)), (wA, (0.8, 0.0, 0, 90)), (oA, (0.0, 1.45, 0, -90)), (sA, (HX + 1.0, 1.6, 0, -90))):
    a.stance(1, st[0], st[1], st[2], st[3])
    a.legs(1, 'sit' if a.name in ('MAIN', 'WOMAN') else 'stand'); a.body(1, 4, 6, 0, 0)
    a.finalize(breathe=False)
sc.frame_set(1)
cd = bpy.data.cameras.new('T'); cam = OB.new('T', cd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x, sc.render.resolution_y = 540, 960; sc.cycles.samples = 16; sc.cycles.use_denoising = True
VIEWS = {'r_two': ((0.4, 1.0, 1.25), (0.35, 0.0, 1.05), 30), 'r_wide': ((-3.0, 2.1, 2.2), (0.6, -0.8, 0.9), 22),
         'r_chef': ((0.3, -0.6, 1.3), (0.0, 1.5, 1.4), 28), 'h_wide': ((HX + 2.6, -2.8, 1.8), (HX - 0.5, 1.2, 1.2), 22),
         'c_out': ((CX - 6, -9, 2.2), (CX + 1.0, 1.0, 1.0), 26)}
sel = os.environ.get('VIEWS', ','.join(VIEWS)).split(',')
for k in sel:
    loc, tgt, lens = VIEWS[k]; cam.location = loc; cam.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
    sc.render.filepath = '/tmp/claude-0/s/643418174711/scratchpad/ts_' + k + '.png'; bpy.ops.render.render(write_still=True)
