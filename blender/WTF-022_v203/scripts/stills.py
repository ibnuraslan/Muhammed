"""blender -b film.blend --python stills.py -- OUTDIR W SPP f1,f2,..."""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; out, W, spp = a[0], int(a[1]), int(a[2]); frames = [int(x) for x in a[3].split(',')]
os.makedirs(out, exist_ok=True); sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = W, W * 16 // 9, 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
r.use_persistent_data = True; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
for f in frames:
    sc.frame_set(f); r.filepath = f'{out}/f_{f:04d}.jpg'; t = time.time(); bpy.ops.render.render(write_still=True); print(f'FRAME {f} {time.time()-t:.1f}s', flush=True)
