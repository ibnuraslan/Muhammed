"""Preview frames for one range (exact ESC-004 preview settings): 540x960, odd film frames (30 fps), 4 spp + OIDN,
max bounces 3 (diffuse 2, glossy 2, transparent 8), no motion blur, persistent data, PNG.
blender -b ESC-004_v205_60fps.blend -t N --python render_range.py -- OUTDIR START END PART NPARTS [STEP=2 (30 fps) | 4 (15 fps)]"""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; out, f0, f1, part, nparts = a[0], int(a[1]), int(a[2]), int(a[3]), int(a[4]); STEP = int(a[5]) if len(a) > 5 else 2
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.cycles.samples = 4; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transparent_max_bounces = 8
r.use_persistent_data = True; r.use_motion_blur = False
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
frames = [f for f in range(f0, f1 + 1) if f % STEP == 1][part::nparts]
for f in frames:
    p = f'{out}/f_{f:04d}.png'
    if os.path.exists(p): continue
    sc.frame_set(f); r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); print(f'FRAME {f} {time.time()-t:.1f}s', flush=True)
print('PART_DONE', part, len(frames))
