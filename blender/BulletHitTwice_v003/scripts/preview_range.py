# Copied from EscapeArtist_v011 (rebuild34).
"""Preview of a frame range (same settings as pipeline/preview.py): 270x480, Cycles 4 samples + OIDN, frame stamp.
blender -b film.blend --python preview_range.py -- OUT_DIR step start end"""
import bpy, sys, time
a = sys.argv[sys.argv.index("--") + 1:]
out, step, f0, f1 = a[0], int(a[1]), int(a[2]), int(a[3])
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 270, 480, 100
r.engine = 'CYCLES'; sc.cycles.samples = 4; sc.cycles.use_adaptive_sampling = False
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
r.use_simplify = True; r.simplify_subdivision_render = 0
r.image_settings.file_format = 'JPEG'
r.use_stamp = True
for k in ("date", "time", "render_time", "camera", "lens", "scene", "filename", "memory", "hostname", "marker", "sequencer_strip", "note", "frame_range"):
    if hasattr(r, "use_stamp_" + k): setattr(r, "use_stamp_" + k, False)
r.use_stamp_frame = True; r.stamp_font_size = 12
t = time.time()
for f in range(f0, f1 + 1, step):
    sc.frame_set(f); r.filepath = out.rstrip("/") + "/f_%04d.jpg" % f
    bpy.ops.render.render(write_still=True)
print("PREVIEW_DONE", f0, f1, step, "took %.0fs" % (time.time() - t))
