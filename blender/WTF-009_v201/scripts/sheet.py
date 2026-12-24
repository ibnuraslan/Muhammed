import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]
out = a[0]; frames = [int(x) for x in a[1].split(',')]; res = int(a[2]) if len(a) > 2 else 360
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y = res, res * 16 // 9
sc.cycles.samples = 8; sc.cycles.use_adaptive_sampling = False; r.use_motion_blur = False
r.image_settings.file_format = 'JPEG'; os.makedirs(out, exist_ok=True)
for f in frames:
    sc.frame_set(f); r.filepath = os.path.join(out, 'f_%04d.jpg' % f); t = time.time(); bpy.ops.render.render(write_still=True); print('FRAME', f, round(time.time() - t, 1), flush=True)
