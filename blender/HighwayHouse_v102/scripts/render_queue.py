"""Shared-queue preview renderer: several processes claim frames with lock files (no two render the same frame).
blender -b film.blend -t 1 --python render_queue.py -- OUTDIR START END SPP OFFSET_FRACTION"""
import bpy, sys, time, os
a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; f0, f1 = int(a[1]), int(a[2]); spp = int(a[3]); off = float(a[4])
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
for k, v in (('denoising_quality', 'FAST'), ('denoising_input_passes', 'RGB_ALBEDO_NORMAL')):
    try: setattr(sc.cycles, k, v)
    except Exception: pass
r.use_persistent_data = True; r.use_motion_blur = False
sc.cycles.use_light_tree = False   # measured 17% faster at equal quality (OIDN), Dec 17
r.use_simplify = True; r.simplify_subdivision_render = 0
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '8'; r.image_settings.compression = 15; r.use_stamp = False
frames = list(range(f0, f1 + 1)); k = int(len(frames) * off); frames = frames[k:] + frames[:k]
T = time.time(); n = 0
for f in frames:
    p = f'{out}/f_{f:04d}.png'; lock = p + '.lock'
    if os.path.exists(p): continue
    try: fd = os.open(lock, os.O_CREAT | os.O_EXCL); os.close(fd)
    except FileExistsError: continue
    sc.frame_set(f); r.filepath = p
    t = time.time(); bpy.ops.render.render(write_still=True); n += 1
    os.remove(lock)
    print(f'FRAME {f} {time.time()-t:.1f}s', flush=True)
print(f'QUEUE_DONE n={n} {time.time()-T:.0f}s', flush=True)
