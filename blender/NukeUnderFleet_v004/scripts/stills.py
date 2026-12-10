"""Render a list of frames at a small size (blocking board / spot checks).
blender -b film.blend --python stills.py -- OUT_DIR f1,f2,... [w=270] [h=480] [samples=8]"""
import bpy, sys, os, time
a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]; frames = [int(x) for x in a[1].split(",")]
w = int(a[2]) if len(a) > 2 else 270; h = int(a[3]) if len(a) > 3 else 480; spp = int(a[4]) if len(a) > 4 else 8
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
sc.cycles.samples = spp; sc.cycles.use_denoising = True
r.use_simplify = True; r.simplify_subdivision_render = 0 if w < 600 else 1
r.image_settings.file_format = 'JPEG'
r.use_stamp = True
for k in ("date", "time", "render_time", "camera", "lens", "scene", "filename", "memory", "hostname", "marker", "sequencer_strip", "note", "frame_range"):
    if hasattr(r, "use_stamp_" + k): setattr(r, "use_stamp_" + k, False)
r.use_stamp_frame = True; r.stamp_font_size = max(10, w // 22)
os.makedirs(out, exist_ok=True)
for f in frames:
    sc.frame_set(f); r.filepath = os.path.join(out, "s_%04d.jpg" % f); t = time.time()
    bpy.ops.render.render(write_still=True); print("STILL", f, "%.1fs" % (time.time() - t))
