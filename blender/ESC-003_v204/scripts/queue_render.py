"""(from C32) Shared-queue preview renderer (lock files): blender -b film.blend -t N --python queue_render.py -- OUTDIR STEP SPP OFFSET
renders frames 1, 1+STEP, ... at 540x960 with motion blur, compositor on CPU, JPEG."""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; step = int(a[1]); spp = int(a[2]); off = float(a[3])
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.denoising_prefilter = 'FAST'
c = sc.cycles; c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.transmission_bounces = 2; c.transparent_max_bounces = 6; c.caustics_reflective = False; c.caustics_refractive = False
r.use_persistent_data = True; r.use_motion_blur = False; r.compositor_device = 'CPU'   # preview: no motion blur (package keeps it)
for n in sc.compositing_node_group.nodes:
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = 4
    if n.name.startswith('MBL_'): n.inputs['Size'].default_value = (2, 2)
    if n.name.startswith('BLR_'): n.inputs['Size'].default_value = (2, 2)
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
