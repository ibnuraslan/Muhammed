"""Render chosen frames at 270x480 (Cycles 8 spp + OIDN), frame number burned in.
blender -b film.blend --python frames.py -- <out_dir> <f1,f2,...> [width] [spp]"""
import sys, os, bpy
a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]; FR = [int(x) for x in a[1].split(",")]; W = int(a[2]) if len(a) > 2 else 270; SPP = int(a[3]) if len(a) > 3 else 8
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = W, round(W * 16 / 9), 100
sc.cycles.samples = SPP; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
r.use_simplify = True; r.simplify_subdivision_render = 0 if W < 500 else 1
r.image_settings.file_format = 'JPEG'
r.use_stamp = True
for k in ("date", "time", "render_time", "camera", "lens", "scene", "filename", "memory", "hostname", "marker", "sequencer_strip", "note", "frame_range"):
    if hasattr(r, "use_stamp_" + k): setattr(r, "use_stamp_" + k, False)
r.use_stamp_frame = True; r.stamp_font_size = 12 if W < 500 else 24
for f in FR:
    sc.frame_set(f); r.filepath = os.path.join(OUT, "f%04d.jpg" % f)
    bpy.ops.render.render(write_still=True)
print("FRAMES_DONE", OUT, len(FR))
