"""blender -b anim.blend --python stills.py -- <out_dir> f1,f2,... [w h samples]"""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; frames = [int(x) for x in a[1].split(",")]
w, h, spp = (int(a[2]), int(a[3]), int(a[4])) if len(a) > 4 else (270, 480, 8)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
sc.cycles.samples = spp; sc.cycles.use_denoising = True; r.use_simplify = True; r.simplify_subdivision_render = 0 if w < 600 else 1
r.image_settings.file_format = 'JPEG'
os.makedirs(out, exist_ok=True)
for f in frames:
    sc.frame_set(f); r.filepath = os.path.join(out, "s_%04d.jpg" % f); bpy.ops.render.render(write_still=True)
