"""Shared-queue renderer (lock files). blender -b film.blend -t N --python qrender.py -- OUTDIR STEP SPP RESX OFFSET [FIRST-LAST]
Renders frames FIRST, FIRST+STEP, ... (default the whole film) at RESX x (RESX*16/9), JPEG, no motion blur."""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]
out, step, spp, resx, off = a[0], int(a[1]), int(a[2]), int(a[3]), float(a[4])
sc = bpy.context.scene; r = sc.render
f0, f1 = (sc.frame_start, sc.frame_end)
LIST = None
if len(a) > 5 and ',' in a[5]: LIST = [int(x) for x in a[5].split(',')]
elif len(a) > 5: f0, f1 = [int(x) for x in a[5].split('-')]
os.makedirs(out, exist_ok=True)
r.resolution_x, r.resolution_y, r.resolution_percentage = resx, round(resx * 16 / 9), 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 64
r.use_persistent_data = True; r.use_motion_blur = False
r.use_simplify = True; sc.cycles.texture_limit_render = '1024' if resx <= 600 else '2048'
FMT = os.environ.get('QR_FMT', 'JPEG')
r.image_settings.file_format = FMT; r.image_settings.quality = 92
if FMT == 'PNG': r.image_settings.color_mode = 'RGB'
frames = LIST or list(range(f0, f1 + 1, step)); k = int(len(frames) * off); frames = frames[k:] + frames[:k]
T = time.time(); n = 0
for f in frames:
    p = f'{out}/f_{f:04d}.' + ('png' if FMT == 'PNG' else 'jpg'); lock = p + '.lock'
    if os.path.exists(p): continue
    try: fd = os.open(lock, os.O_CREAT | os.O_EXCL); os.close(fd)
    except FileExistsError: continue
    sc.frame_set(f); r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); n += 1
    os.remove(lock); print(f'FRAME {f} {time.time()-t:.1f}s', flush=True)
print(f'QUEUE_DONE n={n} {time.time()-T:.0f}s', flush=True)
