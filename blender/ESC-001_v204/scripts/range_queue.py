"""Preview range renderer (shared lock-file queue, so several workers can split one range).
blender -b --factory-startup ESC-001_v201_60fps.blend -t N --python range_queue.py -- OUTDIR START END [SPP=6]
Renders the ODD film frames START..END (30 fps preview) at 540x960, motion blur, compositor, PNG."""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; out, A, B = a[0], int(a[1]), int(a[2]); spp = int(a[3]) if len(a) > 3 else 6
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
r.use_persistent_data = True; r.use_motion_blur = True; r.compositor_device = 'CPU'
for n in sc.compositing_node_group.nodes:          # pixel sizes scaled from the 1080 tuning
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = 3
    if n.name.startswith(('MBL_', 'BLR_')): n.inputs['Size'].default_value = (2, 2)
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
T = time.time(); n = 0
for f in [f for f in range(A, B + 1) if f % 2 == 1]:
    p = f'{out}/f_{f:04d}.png'; lock = p + '.lock'
    if os.path.exists(p): continue
    try: fd = os.open(lock, os.O_CREAT | os.O_EXCL); os.close(fd)
    except FileExistsError: continue
    sc.frame_set(f); r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); n += 1
    os.remove(lock); print(f'FRAME {f} {time.time() - t:.1f}s', flush=True)
print(f'RANGE_DONE {A}-{B} n={n} {time.time() - T:.0f}s', flush=True)
