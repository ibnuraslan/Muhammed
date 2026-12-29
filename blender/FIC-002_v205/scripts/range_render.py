"""Preview renderer: blender -b film.blend --python range_render.py -- OUT_DIR F0 F1 STEP RES_X SPP THREADS
Renders frames F0..F1 every STEP at RES_X x RES_X*16/9 (compositor on, motion blur on, OIDN), persistent data."""
import bpy, sys, os
A = sys.argv[sys.argv.index('--') + 1:]
out, f0, f1, step, rx, spp, th = A[0], int(A[1]), int(A[2]), int(A[3]), int(A[4]), int(A[5]), int(A[6])
sc = bpy.context.scene; r = sc.render
r.resolution_x = rx; r.resolution_y = int(round(rx * 16 / 9)); r.resolution_percentage = 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
r.threads_mode = 'FIXED'; r.threads = th; r.use_persistent_data = True
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92
sc.frame_start = f0; sc.frame_end = f1; sc.frame_step = step
r.filepath = os.path.join(out, 'f####')
r.use_overwrite = False; r.use_placeholder = True
bpy.ops.render.render(animation=True)
