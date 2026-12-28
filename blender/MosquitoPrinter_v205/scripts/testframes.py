"""blender -b film.blend -t N --python testframes.py -- OUTDIR SPP W f1,f2,...   (shared lock-file queue, JPEG)"""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; out, spp, W = a[0], int(a[1]), int(a[2]); fr = [int(x) for x in a[3].split(',')]
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = W, W * 16 // 9, 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
r.use_persistent_data = True; r.compositor_device = 'CPU'
sc.render.use_motion_blur = os.environ.get('MB', '1') == '1'
k = W / 1080.0
for n in sc.compositing_node_group.nodes:
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = max(2, round(6 * k * 2))
    if n.name.startswith('BLR_'): n.inputs['Size'].default_value = (2, 2)
    if n.name.startswith('MBL_'): n.inputs['Size'].default_value = (2, 2)
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92
for f in fr:
    p = f'{out}/f_{f:04d}.jpg'; lock = p + '.lock'
    if os.path.exists(p): continue
    try: fd = os.open(lock, os.O_CREAT | os.O_EXCL); os.close(fd)
    except FileExistsError: continue
    sc.frame_set(f); r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True)
    os.remove(lock); print(f'FRAME {f} {time.time()-t:.1f}s', flush=True)
