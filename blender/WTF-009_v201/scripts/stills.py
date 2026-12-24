"""blender -b FILE --python stills.py -- OUTDIR W f1,f2,...  (Cycles 8 spp + OIDN) then a labelled sheet"""
import bpy, sys, os
A = sys.argv[sys.argv.index('--') + 1:]; OD = A[0]; W = int(A[1]); FR = [int(x) for x in A[2].split(',')]
os.makedirs(OD, exist_ok=True)
sc = bpy.context.scene; r = sc.render; r.resolution_x, r.resolution_y = W, W * 16 // 9; r.resolution_percentage = 100
sc.cycles.samples = 8; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
for f in FR:
    sc.frame_set(f); r.filepath = os.path.join(OD, 's_%04d.jpg' % f); bpy.ops.render.render(write_still=True)
