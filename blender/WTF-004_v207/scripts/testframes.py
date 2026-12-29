"""blender -b film.blend --python testframes.py -- OUTDIR W SPP f1,f2,..."""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]; out, w, spp = a[0], int(a[1]), int(a[2]); fr = [int(x) for x in a[3].split(',')]
os.makedirs(out, exist_ok=True); sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = w, w * 16 // 9, 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
r.use_persistent_data = True; r.use_motion_blur = False; r.compositor_device = 'CPU'
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
for f in fr:
    sc.frame_set(f); r.filepath = f'{out}/t_{f:04d}.jpg'; bpy.ops.render.render(write_still=True); print('T', f, flush=True)
