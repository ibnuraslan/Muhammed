"""Shared-queue preview renderer (lock files): blender -b film.blend -t N --python queue_render.py -- OUTDIR STEP SPP OFFSET
renders frames 1, 1+STEP, ... at 540x960 with motion blur, compositor on CPU, JPEG."""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; step = int(a[1]); spp = int(a[2]); off = float(a[3])
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 2; sc.cycles.transparent_max_bounces = 6
sc.cycles.denoising_prefilter = 'FAST'
r.use_persistent_data = True; r.use_motion_blur = True; r.compositor_device = 'CPU'
for n in sc.compositing_node_group.nodes:
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = 3
    if n.name.startswith('MBL_'): n.inputs['Size'].default_value = (max(1, round(4 * 0.5)),) * 2
    if n.name.startswith('BLR_'): n.inputs['Size'].default_value = (2, 2)
    if n.name == 'VIG_BLUR': n.inputs['Size'].default_value = (110, 110)
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93
frames = list(range(sc.frame_start, sc.frame_end + 1, step)); k = int(len(frames) * off); frames = frames[k:] + frames[:k]
T = time.time(); n = 0
for f in frames:
    p = f'{out}/f_{f:04d}.jpg'; lock = p + '.lock'
    if os.path.exists(p): continue
    try: fd = os.open(lock, os.O_CREAT | os.O_EXCL); os.close(fd)
    except FileExistsError: continue
    sc.frame_set(f); r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); n += 1
    os.remove(lock); print(f'FRAME {f} {time.time()-t:.1f}s', flush=True)
print(f'QUEUE_DONE n={n} {time.time()-T:.0f}s', flush=True)
