"""Preview / test renderer: blender -b film.blend -t N --python render_frames.py -- OUTDIR SPP RESX SPEC
SPEC = comma list of 'a-b' (odd frames only = 30 fps preview) or 'a-b/s' (every s-th) or single frames. Skips existing files."""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; out, spp, rx, spec = a[0], int(a[1]), int(a[2]), a[3]
fr = []
for part in spec.split(','):
    if '-' in part:
        rng, _, st = part.partition('/'); x, y = [int(v) for v in rng.split('-')]
        fr += [f for f in range(x, y + 1) if (f % 2 == 1 if not st else (f - x) % int(st) == 0)]
    else: fr.append(int(part))
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = rx, rx * 16 // 9, 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 4; sc.cycles.transparent_max_bounces = 8
r.use_persistent_data = True; r.use_motion_blur = True; r.compositor_device = 'CPU'
r.use_simplify = True; sc.cycles.texture_limit_render = '1024'
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93
T = time.time(); n = 0
for f in fr:
    p = f'{out}/f_{f:04d}.jpg'
    if os.path.exists(p): continue
    sc.frame_set(f); r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); n += 1
    print(f'FRAME {f} {time.time()-t:.1f}s', flush=True)
print(f'RANGE_DONE n={n} {time.time()-T:.0f}s', flush=True)
