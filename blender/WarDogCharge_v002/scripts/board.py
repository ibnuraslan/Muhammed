"""Render a board of stills: blender -b B.blend --python board.py -- out_dir f1 f2 ...  (270x480, Cycles 12 spp + OIDN)"""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]; frames = [int(x) for x in a[1:]]
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 270, 480, 100
sc.cycles.samples = 12; sc.cycles.use_denoising = True; r.use_simplify = True; r.simplify_subdivision_render = 0
r.image_settings.file_format = 'JPEG'
os.makedirs(out, exist_ok=True)
for f in frames:
    sc.frame_set(f); r.filepath = os.path.join(out, "b_%04d.jpg" % f); bpy.ops.render.render(write_still=True)
print("BOARD_DONE")
