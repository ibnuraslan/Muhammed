"""Shared-queue preview renderer (lock files): blender -b film.blend -t N --python queue_render.py -- OUTDIR STEP SPP OFFSET [W]
renders frames 1, 1+STEP, ... at 540x960 (30 fps preview when STEP=2), motion blur on, persistent data off, JPEG."""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; step = int(a[1]); spp = int(a[2]); off = float(a[3]); w = int(a[4]) if len(a) > 4 else 540; start = int(a[5]) if len(a) > 5 else None; persist = (a[6] == '1') if len(a) > 6 else False
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = w, int(w * 16 / 9), 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
r.use_persistent_data = persist; r.use_motion_blur = True
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93
frames = list(range(start or sc.frame_start, sc.frame_end + 1, step)); k = int(len(frames) * off); frames = frames[k:] + frames[:k]
T = time.time(); n = 0
for f in frames:
    p = f'{out}/f_{f:04d}.jpg'; lock = p + '.lock'
    if os.path.exists(p): continue
    try: fd = os.open(lock, os.O_CREAT | os.O_EXCL); os.close(fd)
    except FileExistsError: continue
    sc.frame_set(f); r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); n += 1
    os.remove(lock); print(f'FRAME {f} {time.time()-t:.1f}s', flush=True)
print(f'QUEUE_DONE n={n} {time.time()-T:.0f}s', flush=True)
