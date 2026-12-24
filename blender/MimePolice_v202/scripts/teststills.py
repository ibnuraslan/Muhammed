"""Staging review stills: blender -b film.blend -t 4 --python teststills.py -- OUTDIR W H SPP f1 f2 ...  (or a:b:step)"""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; W, H, spp = int(a[1]), int(a[2]), int(a[3])
fr = []
for t in a[4:]:
    if ':' in t:
        x, y, s = map(int, t.split(':')); fr += list(range(x, y + 1, s))
    else: fr.append(int(t))
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 1; sc.cycles.transparent_max_bounces = 6
r.use_motion_blur = False; r.use_persistent_data = True; r.compositor_device = 'CPU'
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 88
for f in fr:
    p = f'{out}/f_{f:04d}.jpg'
    if os.path.exists(p): continue
    sc.frame_set(f); r.filepath = p; bpy.ops.render.render(write_still=True); print('STILL', f, flush=True)
