"""blender -b film.blend --python testframes.py -- OUTDIR W H SPP f1,f2,...  (motion blur off, quick look)"""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]
out, W, H, spp = a[0], int(a[1]), int(a[2]), int(a[3]); frames = [int(x) for x in a[4].split(',')]
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
sc.cycles.samples = spp; sc.cycles.use_denoising = True; r.use_motion_blur = len(a) > 5 and a[5] == 'mb'
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
r.use_persistent_data = True
try: r.compositor_device = 'CPU'
except Exception as e: print('compdev', e)
k = W / 1080.0
ng = sc.compositing_node_group
if ng:
    for n in ng.nodes:
        if n.name.startswith('DIL_'): n.inputs['Size'].default_value = max(1, round(5 * k))
        if n.name.startswith('MBL_'): n.inputs['Size'].default_value = (max(1, round(4 * k)),) * 2
    if n.name.startswith('BLR_'): n.inputs['Size'].default_value = (max(1, round(3 * k)),) * 2
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
for f in frames:
    sc.frame_set(f); r.filepath = f'{out}/f_{f:04d}.jpg'; t = time.time(); bpy.ops.render.render(write_still=True)
    print(f'TF {f} {time.time()-t:.1f}s', flush=True)
