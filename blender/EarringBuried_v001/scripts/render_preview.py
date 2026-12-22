"""Preview render from the exact package: 540x960, every 2nd film frame (30 fps), 8 spp + OIDN.
blender -b EarringBuried_v001_60fps.blend --python render_preview.py -- OUT_DIR [first] [last] [step=2]"""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]
out = a[0]; os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
first = int(a[1]) if len(a) > 1 else sc.frame_start
last = int(a[2]) if len(a) > 2 else sc.frame_end
step = int(a[3]) if len(a) > 3 else 2
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.cycles.samples = 8; sc.cycles.use_adaptive_sampling = False
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92
log = open(os.path.join(out, 'times.log'), 'a')
for fr in range(first, last + 1, step):
    path = os.path.join(out, f'f_{fr:04d}.jpg')
    if os.path.exists(path): continue
    sc.frame_set(fr); r.filepath = path; t = time.time()
    bpy.ops.render.render(write_still=True)
    log.write(f'{fr} {time.time() - t:.1f}\n'); log.flush()
print('PREVIEW_DONE')
