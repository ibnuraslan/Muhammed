"""Preview frames for an explicit frame list (same settings as render_range.py).
blender -b WTF-010_v203_60fps.blend -t 2 --python render_list.py -- OUTDIR LISTFILE WORKER NWORKERS"""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; out, lst, w, n = a[0], a[1], int(a[2]), int(a[3])
frames = [int(x) for x in open(lst).read().split()][w::n]
os.makedirs(out, exist_ok=True); sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.cycles.samples = 3; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
r.use_persistent_data = True; r.use_motion_blur = False
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
for f in frames:
    p = f'{out}/f_{f:04d}.png'
    if os.path.exists(p): continue
    sc.frame_set(f); r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True)
    print(f'FRAME {f} {time.time() - t:.1f}s', flush=True)
print('LIST_DONE', len(frames))
