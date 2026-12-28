"""Linear EXR preview renderer (shared lock-file queue): blender -b film.blend -t N --python exr_render.py -- OUTDIR W SPP FRAMES|step:offset
FRAMES = comma list, or 'step:offset' for every STEP-th film frame starting at the OFFSET fraction. Saves the composited image as
half-float EXR (scene-linear, before the view transform), so the grade (view transform / look / exposure) is applied later by
exr_to_jpg.py with the film's own view settings: grade tweaks never need a re-render."""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; out, W, spp, spec = a[0], int(a[1]), int(a[2]), a[3]
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = W, W * 16 // 9, 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
r.use_persistent_data = True; r.use_motion_blur = True; r.compositor_device = 'CPU'
k = W / 1080.0
for n in sc.compositing_node_group.nodes:
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = max(2, round(6 * k))
    if n.name.startswith('MBL_'): n.inputs['Size'].default_value = (2, 2)
    if n.name.startswith('BLR_'): n.inputs['Size'].default_value = (2, 2)
r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '16'; r.image_settings.exr_codec = 'DWAA'
if ':' in spec:
    step, off = int(spec.split(':')[0]), float(spec.split(':')[1])
    frames = list(range(sc.frame_start, sc.frame_end + 1, step)); kk = int(len(frames) * off); frames = frames[kk:] + frames[:kk]
else:
    frames = [int(x) for x in spec.split(',')]
for f in frames:
    p = f'{out}/f_{f:04d}.exr'; lock = p + '.lock'
    if os.path.exists(p): continue
    try: fd = os.open(lock, os.O_CREAT | os.O_EXCL); os.close(fd)
    except FileExistsError: continue
    sc.frame_set(f); r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True)
    os.remove(lock); print(f'FRAME {f} {time.time()-t:.1f}s', flush=True)
print('EXR_DONE')
