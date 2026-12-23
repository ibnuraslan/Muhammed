"""Preview frames (540x960, every 2nd film frame = 30 fps) for one range, exact preview settings, PNG (lossless).
blender -b --factory-startup ESC-003_v201_60fps.blend -t N --python range_render_preview.py -- OUTDIR START END
Skips frames already on disk (safe to resume)."""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; out, f0, f1 = a[0], int(a[1]), int(a[2])
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render; c = sc.cycles
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
c.samples = 2; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'FAST'
c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.transmission_bounces = 2; c.transparent_max_bounces = 6
c.caustics_reflective = False; c.caustics_refractive = False; c.device = 'CPU'
r.use_persistent_data = True; r.use_motion_blur = False; r.use_compositing = True; r.compositor_device = 'CPU'
for n in sc.compositing_node_group.nodes:
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = 4
    if n.name.startswith('MBL_'): n.inputs['Size'].default_value = (2, 2)
    if n.name.startswith('BLR_'): n.inputs['Size'].default_value = (2, 2)
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
frames = [f for f in range(f0, f1 + 1) if f % 2 == 1]
T = time.time()
for f in frames:
    p = f'{out}/f_{f:04d}.png'
    if os.path.exists(p): continue
    sc.frame_set(f); r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); print(f'FRAME {f} {time.time()-t:.1f}s', flush=True)
print(f'RANGE_DONE {f0}-{f1} n={len(frames)} {time.time()-T:.0f}s', flush=True)
