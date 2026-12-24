import bpy, sys, os, math
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index('--') + 1:]; OUT = A[0]
sc = bpy.context.scene; sc.cycles.samples = 16; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 360, 640
V = Vector
HM = V(sc['HM']); HL = Matrix([sc['MINT_HL'][i*4:i*4+4] for i in range(4)]); H5 = Matrix([sc['H5'][i*4:i*4+4] for i in range(4)])
camd = bpy.data.cameras.new('C'); cam = bpy.data.objects.new('C', camd); sc.collection.objects.link(cam); sc.camera = cam; camd.clip_end = 20000; camd.clip_start = 0.05
tg = bpy.data.objects.new('T', None); sc.collection.objects.link(tg); tt = cam.constraints.new('TRACK_TO'); tt.target = tg
M0 = HM + V((3.4, -1.2, 0.0))
views = [
 ('suburb', M0 + V((-0.5, -2.0, 1.2)), M0 + V((60, 60, 0)), 24, {}),
 ('lotA', V((70, -28, 8)) + V((-22, -18, 10)), V((70, -28, 10)), 35, {}),
 ('int_door', HL @ V((2.1, 2.1, 1.75)), HL @ V((-3.5, 0.0, 1.2)), 18, {}),
 ('int_window', HL @ V((-1.0, -0.4, 1.8)), HL @ V((3.3, -0.7, 2.0)), 22, {}),
 ('int_table', HL @ V((-1.6, 0.6, 1.55)), HL @ V((-2.6, 1.35, 1.2)), 24, {}),
 ('porch', H5 @ V((9.0, 2.5, 2.8)), H5 @ V((3.4, 0.9, 2.6)), 28, {'HOME_T': 1.25, 'STATION_T': 1.3}),
 ('home_wide', HL @ V((1.5, -0.7, 2.0)) if False else HL @ V((2.6, -0.7, 1.9)), V((0, 0, 4)), 85, {'HOME_T': 1.25, 'STATION_T': 1.3}),
]
views = [v for v in views if v[0] in ('porch', 'home_wide', 'int_window')]
for nm, loc, t, lens, props in views:
    sc['HOME_T'] = props.get('HOME_T', 0.0); sc['STATION_T'] = props.get('STATION_T', 0.0)
    for o in bpy.data.objects:
        if o.name.startswith('LotHome') or o.users_collection[0].name == 'CHILDHOOD' if o.users_collection else False:
            pass
    cam.location = loc; tg.location = t; camd.lens = lens
    sc.render.filepath = f'{OUT}_{nm}.png'; bpy.ops.render.render(write_still=True)
