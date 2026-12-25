"""Re-render a list of preview frames (lock-file queue) into the segment frame folders, same settings as range_queue.py.
blender -b --factory-startup ESC-001_v201_60fps.blend -t N --python redo_queue.py -- SEGDIR FRAMES.json [SPP=6]"""
import bpy, sys, os, time, json
a = sys.argv[sys.argv.index('--') + 1:]; segdir, frames = a[0], json.load(open(a[1])); spp = int(a[2]) if len(a) > 2 else 6
RANGES = [(1, 843), (845, 1687), (1689, 2531), (2533, 3374)]
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
r.use_persistent_data = True; r.use_motion_blur = True; r.compositor_device = 'CPU'
for n in sc.compositing_node_group.nodes:
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = 3
    if n.name.startswith(('MBL_', 'BLR_')): n.inputs['Size'].default_value = (2, 2)
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
done_dir = os.path.join(segdir, 'redo_done'); os.makedirs(done_dir, exist_ok=True)
for f in frames:
    A, B = next(rg for rg in RANGES if rg[0] <= f <= rg[1])
    p = f'{segdir}/frames_{A}_{B}/f_{f:04d}.png'; mark = f'{done_dir}/{f:04d}'; lock = mark + '.lock'
    if os.path.exists(mark): continue
    try: fd = os.open(lock, os.O_CREAT | os.O_EXCL); os.close(fd)
    except FileExistsError: continue
    sc.frame_set(f); r.filepath = p + '.tmp.png'; t = time.time(); bpy.ops.render.render(write_still=True)
    os.replace(p + '.tmp.png', p); open(mark, 'w').close(); os.remove(lock); print(f'REDO {f} {time.time() - t:.1f}s', flush=True)
print('REDO_DONE', flush=True)
