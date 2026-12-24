"""motion proxy: blender -b film.blend --python proxy.py -- OUTDIR STEP W SPP [A Z]"""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]; OUT, STEP, Wd, SPP = a[0], int(a[1]), int(a[2]), int(a[3])
A = int(a[4]) if len(a) > 4 else 1; Z = int(a[5]) if len(a) > 5 else bpy.context.scene.frame_end
os.makedirs(OUT, exist_ok=True); sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = Wd, Wd * 16 // 9, 100
sc.cycles.samples = SPP; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
r.use_motion_blur = False; r.use_persistent_data = True; r.image_settings.file_format = 'JPEG'
for f in range(A, Z + 1, STEP):
    p = os.path.join(OUT, 'f_%04d.jpg' % f)
    if os.path.exists(p): continue
    sc.frame_set(f); r.filepath = p; bpy.ops.render.render(write_still=True)
