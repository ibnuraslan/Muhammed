"""Preview renderer that loads only the current set (memory): blender -b film.blend -t N --python set_render.py -- OUTDIR SPP FIRST LAST [STEP=2]
Renders film frames FIRST..LAST (odd frames for STEP 2) at 540x960, JPEG, skipping frames already on disk. Other sets' collections are excluded."""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; out, spp, f0, f1 = a[0], int(a[1]), int(a[2]), int(a[3]); step = int(a[4]) if len(a) > 4 else 2
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render; vl = bpy.context.view_layer
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
sc.cycles.texture_limit_render = '1024'
r.use_persistent_data = True; r.use_motion_blur = False; r.compositor_device = 'CPU'
for n in sc.compositing_node_group.nodes:
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = 3
    if n.name.startswith('MBL_'): n.inputs['Size'].default_value = (2, 2)
    if n.name.startswith('BLR_'): n.inputs['Size'].default_value = (2, 2)
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93
if os.environ.get('NOCURVE'): sc.view_settings.use_curve_mapping = False   # the preview assembly applies the display curve
LC = {c.name: c for c in vl.layer_collection.children}
cur = None
for f in range(f0, f1 + 1):
    if step == 2 and f % 2 == 0: continue
    p = f'{out}/f_{f:04d}.jpg'
    if os.path.exists(p): continue
    sc.frame_set(f); sid = int(round(sc['setid']))
    if sid != cur:
        for k in range(1, 8):
            if f'S{k}' in LC: LC[f'S{k}'].exclude = (k != sid)
        cur = sid
    sc.frame_set(f); r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); print(f'FRAME {f} {time.time()-t:.1f}s', flush=True)
print('SET_RENDER_DONE', f0, f1, flush=True)
