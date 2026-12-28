"""Shared-queue preview renderer with lock files and an explicit frame list:
blender -b film.blend -t N --python prev_queue.py -- OUTDIR FRAMES.txt SPP OFFSET
540x960, motion blur, compositor on CPU, JPEG; skips frames already on disk (resumable)."""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; frames = [int(x) for x in open(a[1]).read().split()]; spp = int(a[2]); off = float(a[3])
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
r.use_persistent_data = True; r.use_motion_blur = True; r.compositor_device = 'CPU'
for n in sc.compositing_node_group.nodes:
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = 3
    if n.name.startswith('MBL_'): n.inputs['Size'].default_value = (2, 2)
    if n.name.startswith('BLR_'): n.inputs['Size'].default_value = (2, 2)
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93
k = int(len(frames) * off); frames = frames[k:] + frames[:k]
T = time.time(); n = 0
for f in frames:
    p = f'{out}/f_{f:04d}.jpg'; lock = p + '.lock'
    if os.path.exists(p): continue
    try: fd = os.open(lock, os.O_CREAT | os.O_EXCL); os.close(fd)
    except FileExistsError: continue
    sc.frame_set(f); r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); n += 1
    os.remove(lock); print(f'FRAME {f} {time.time()-t:.1f}s', flush=True)
print(f'QUEUE_DONE n={n} {time.time()-T:.0f}s', flush=True)
