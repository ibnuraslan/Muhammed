"""Test stills: blender -b film.blend --python stills.py -- OUTDIR W H SPP f1,f2,..   -> OUTDIR/f_NNNN.jpg + sheet.jpg"""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; OUT = a[0]; W, H, S = int(a[1]), int(a[2]), int(a[3]); FR = [int(x) for x in a[4].split(',')]
os.makedirs(OUT, exist_ok=True); sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; sc.cycles.samples = S; r.image_settings.file_format = 'JPEG'
r.use_persistent_data = True
for f in FR:
    sc.frame_set(f); r.filepath = f'{OUT}/f_{f:04d}.jpg'; t = time.time(); bpy.ops.render.render(write_still=True); print('FRAME', f, round(time.time() - t, 1), flush=True)
