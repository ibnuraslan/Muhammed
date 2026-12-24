"""Render a test sheet of chosen frames from a film blend: blender -b film.blend --python testsheet.py -- OUT_DIR W SPP f1,f2,...
(compositor on, 9:16)."""
import bpy, sys, os
A = sys.argv[sys.argv.index('--') + 1:]
out, W, spp, frames = A[0], int(A[1]), int(A[2]), [int(x) for x in A[3].split(',')]
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x = W; r.resolution_y = int(round(W * 16 / 9)); r.resolution_percentage = 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
r.use_motion_blur = False; r.threads_mode = 'FIXED'; r.threads = int(os.environ.get('TS_THREADS', '4')); r.use_persistent_data = True
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 88
for f in frames:
    sc.frame_set(f); r.filepath = os.path.join(out, 'f%04d.jpg' % f); bpy.ops.render.render(write_still=True)
