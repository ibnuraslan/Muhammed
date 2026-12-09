"""Render a list of frames at 270x480 (blocking board / spot checks). blender -b film.blend --python board.py -- <out_dir> f1,f2,... [samples] [width]"""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]; frames = [int(x) for x in a[1].split(",")]
spp = int(a[2]) if len(a) > 2 else 6; W = int(a[3]) if len(a) > 3 else 270
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = W, round(W * 16 / 9), 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True
r.use_simplify = True; r.simplify_subdivision_render = 0; sc.cycles.texture_limit_render = '1024'
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 88
for f in frames:
    sc.frame_set(f); r.filepath = os.path.join(out, "b_%04d.jpg" % f); bpy.ops.render.render(write_still=True)
print("BOARD done", len(frames))
