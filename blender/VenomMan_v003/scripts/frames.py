"""Render chosen frames (review crops / blocking stills).
blender -b film.blend --python frames.py -- <out_dir> <width> <samples> f1,f2,... [label]"""
import sys, os, bpy
a = sys.argv[sys.argv.index("--") + 1:]
OUT, W, SPP, FR = a[0], int(a[1]), int(a[2]), [int(x) for x in a[3].split(",")]
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, round(W * 16 / 9), 100
sc.render.engine = "CYCLES"; sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = False
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 0 if W <= 540 else 1
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 88
sc.render.use_stamp = True; sc.render.use_stamp_frame = True; sc.render.stamp_font_size = max(10, W // 22)
for k in ("date", "time", "render_time", "camera", "lens", "scene", "filename", "memory", "hostname", "marker", "sequencer_strip", "note", "frame_range"):
    if hasattr(sc.render, "use_stamp_" + k): setattr(sc.render, "use_stamp_" + k, False)
for f in FR:
    sc.frame_set(f); sc.render.filepath = os.path.join(OUT, "f%04d.jpg" % f)
    bpy.ops.render.render(write_still=True)
print("FRAMES_DONE", OUT, len(FR))
