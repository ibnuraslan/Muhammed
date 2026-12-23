"""blender -b film.blend -t 4 --python rf.py -- OUTDIR SPP RESX f1,f2,...  (film camera; burns nothing)"""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; out, spp, rx = a[0], int(a[1]), int(a[2])
fr = []
for part in a[3].split(','):
    if '-' in part:
        x, y = part.split('-'); st = 1
        if '/' in y: y, st = y.split('/')
        fr += list(range(int(x), int(y) + 1, int(st)))
    else: fr.append(int(part))
os.makedirs(out, exist_ok=True); sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = rx, rx * 16 // 9, 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.texture_limit_render = os.environ.get('TEXLIM', '1024')
r.use_persistent_data = True; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92
T = time.time()
for f in fr:
    p = f'{out}/f_{f:04d}.jpg'
    if os.path.exists(p): continue
    t = time.time(); sc.frame_set(f); r.filepath = p; bpy.ops.render.render(write_still=True); print(f'FRAME {f} {time.time()-t:.1f}s', flush=True)
print('DONE', time.time() - T)
