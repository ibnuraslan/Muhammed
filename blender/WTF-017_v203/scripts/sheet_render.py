"""blender -b FILM.blend -t 4 --python sheet_render.py -- OUTDIR W SPP f1 f2 ...  (film camera, frame number in the file name)"""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; W = int(a[1]); spp = int(a[2]); os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render; r.resolution_x, r.resolution_y = W, W * 16 // 9; sc.cycles.samples = spp
sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
for f in [int(x) for x in a[3:]]:
    sc.frame_set(f); r.filepath = os.path.join(out, f'f_{f:04d}.png'); bpy.ops.render.render(write_still=True)
