"""blender -b film.blend --python sheet.py -- OUTDIR W H SPP f1,f2,..."""
import bpy, sys, os
a = sys.argv[sys.argv.index('--')+1:]; out, W, H, spp = a[0], int(a[1]), int(a[2]), int(a[3]); fr = [int(x) for x in a[4].split(',')]
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
r.use_motion_blur = False; r.compositor_device = 'CPU'
for n in sc.compositing_node_group.nodes:
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = 2
    if n.name.startswith(('MBL_', 'BLR_')): n.inputs['Size'].default_value = (1, 1)
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
for f in fr:
    p = f'{out}/f_{f:04d}.jpg'
    sc.frame_set(f); r.filepath = p; bpy.ops.render.render(write_still=True)
