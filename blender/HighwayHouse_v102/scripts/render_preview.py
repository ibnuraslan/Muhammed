"""Preview renderer (no stamp): 540x960 every frame (60 fps), Cycles low spp + OIDN.
blender -b film.blend -t 4 --python render_preview.py -- OUTDIR START END [spp=8] [step=1]"""
import bpy, sys, time, os
a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; f0, f1 = int(a[1]), int(a[2])
spp = int(a[3]) if len(a) > 3 else 8; step = int(a[4]) if len(a) > 4 else 1
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
try: sc.cycles.denoising_quality = 'FAST'
except Exception: pass
try: sc.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
except Exception: pass
r.use_persistent_data = True; r.use_motion_blur = False
r.use_simplify = True; r.simplify_subdivision_render = 0
try: sc.cycles.texture_limit_render = '1024'
except Exception: pass
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93
r.use_stamp = False
T = time.time(); n = 0
for f in range(f0, f1 + 1, step):
    p = f'{out}/f_{f:04d}.jpg'
    if os.path.exists(p): continue
    sc.frame_set(f); r.filepath = p
    t = time.time(); bpy.ops.render.render(write_still=True); n += 1
    print(f'FRAME {f} {time.time()-t:.1f}s', flush=True)
print(f'CHUNK_DONE {f0}-{f1} n={n} {time.time()-T:.0f}s', flush=True)
