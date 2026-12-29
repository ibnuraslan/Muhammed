"""blender -b film.blend --python stills.py -- OUTDIR W SPP f1,f2,..."""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]; OUT, Wd, SPP, FR = a[0], int(a[1]), int(a[2]), [int(x) for x in a[3].split(',')]
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = Wd, Wd * 16 // 9, 100
sc.cycles.samples = SPP; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
r.use_motion_blur = False; r.use_persistent_data = False; r.image_settings.file_format = 'JPEG'
for f in FR:
    sc.frame_set(f); r.filepath = os.path.join(OUT, 'f_%04d.jpg' % f); bpy.ops.render.render(write_still=True)
