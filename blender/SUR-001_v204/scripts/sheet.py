"""Test sheet: blender -b film.blend --python sheet.py -- OUT_PREFIX W SPP f1,f2,...  (film camera, PNG per frame)"""
import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:]; out, w, spp, frames = a[0], int(a[1]), int(a[2]), [int(x) for x in a[3].split(',')]
sc = bpy.context.scene; sc.render.resolution_x = w; sc.render.resolution_y = int(w * 16 / 9); sc.render.resolution_percentage = 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
sc.render.use_persistent_data = False
for f in frames:
    sc.frame_set(f); sc.render.filepath = f'{out}{f:05d}.png'; bpy.ops.render.render(write_still=True)
