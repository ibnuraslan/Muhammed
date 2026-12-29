"""Preview frames (odd film frames -> 30 fps), 540x960: blender -b X.blend -t N --python range_render.py -- OUTDIR SPP START END"""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; out, spp, s0, s1 = a[0], int(a[1]), int(a[2]), int(a[3])
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
r.use_persistent_data = True; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 94
for f in [f for f in range(s0, s1 + 1) if f % 2 == 1]:
    p = f'{out}/f_{f:04d}.jpg'
    if os.path.exists(p): continue
    sc.frame_set(f); r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); print(f'FRAME {f} {time.time()-t:.1f}s', flush=True)
print('RANGE_DONE', s0, s1)
