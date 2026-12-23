"""blender -b film.blend --python testframes.py -- OUTDIR W SPP f1 f2 ...  (film camera, compositor on)"""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]; out, W, spp = a[0], int(a[1]), int(a[2]); os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = W, int(W * 16 / 9), 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
r.use_motion_blur = False; r.compositor_device = 'CPU'
for n in sc.compositing_node_group.nodes:
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = max(1, int(5 * W / 1080))
if os.environ.get('EXPO'): sc.view_settings.exposure = float(os.environ['EXPO'])
if os.environ.get('SAT'): sc.compositing_node_group.nodes['Sat'].inputs['Saturation'].default_value = float(os.environ['SAT'])
if os.environ.get('LOOK'): sc.view_settings.look = os.environ['LOOK']
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
for f in [int(x) for x in a[3:]]:
    sc.frame_set(f); r.filepath = f'{out}/f_{f:04d}.jpg'; bpy.ops.render.render(write_still=True)
