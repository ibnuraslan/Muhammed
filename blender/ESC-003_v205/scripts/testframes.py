"""blender -b film.blend --python testframes.py -- OUTDIR W SPP f1,f2,...   (skips frames already rendered)"""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; out, W, spp = a[0], int(a[1]), int(a[2]); frames = [int(x) for x in a[3].split(',')]
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = W, W * 16 // 9, 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 4; sc.cycles.transparent_max_bounces = 8
r.use_persistent_data = True; r.use_motion_blur = False; r.compositor_device = 'CPU'
k = W / 1080.0
for n in sc.compositing_node_group.nodes:
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = max(1, round(5 * k * 1.6))
    if n.name.startswith('BLR_'): n.inputs['Size'].default_value = (max(1, round(3 * k * 1.6)),) * 2
    if n.name.startswith('MBL_'): n.inputs['Size'].default_value = (max(1, round(3 * k * 1.6)),) * 2
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
for f in frames:
    p = f'{out}/f_{f:04d}.jpg'
    if os.path.exists(p): continue
    sc.frame_set(f); r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); print(f'FRAME {f} {time.time()-t:.1f}s', flush=True)
