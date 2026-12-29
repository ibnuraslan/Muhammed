"""Preview frames for a film-frame range (odd frames = 30 fps), exact preview settings.
blender -b WTF-014_v201_60fps.blend -t 4 --python render_range.py -- OUTDIR START END"""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; out, s0, s1 = a[0], int(a[1]), int(a[2])
os.makedirs(out, exist_ok=True); sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.cycles.samples = 3; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 24
r.use_persistent_data = True; r.use_motion_blur = False
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
fr = [f for f in range(s0, s1 + 1) if f % 2 == 1]
if len(a) > 3 and a[3] == 'rev': fr = fr[::-1]
for f in fr:
    p = f'{out}/f_{f:04d}.png'
    if os.path.exists(p): continue
    open(p + '.lock', 'w').close() if False else None
    sc.frame_set(f); r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True)
    print(f'FRAME {f} {time.time() - t:.1f}s', flush=True)
print('RANGE_DONE', s0, s1)
