"""Preview frames (odd film frames = 30 fps) at 540x960, the exact preview settings used for the WTF-021 preview.
blender -b -noaudio WTF-021_v201_60fps.blend -t THREADS --python preview_render.py -- OUTDIR START END [WORKER NWORKERS]"""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; s, e = int(a[1]), int(a[2])
k, n = (int(a[3]), int(a[4])) if len(a) > 4 else (0, 1)
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
c = sc.cycles; c.samples = 8; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transparent_max_bounces = 12
r.use_persistent_data = True; r.use_motion_blur = False; r.use_compositing = False
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 94
frames = [f for f in range(s, e + 1) if f % 2 == 1]
for i, f in enumerate(frames):
    if i % n != k: continue
    p = f'{out}/f_{f:04d}.jpg'
    if os.path.exists(p): continue
    sc.frame_set(f); r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); print(f'FRAME {f} {time.time()-t:.1f}s', flush=True)
print('RANGE_DONE', s, e)
