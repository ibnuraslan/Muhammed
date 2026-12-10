"""Re-render one range of the preview (same settings as pipeline/preview.py) for splicing.
blender -b final.blend --python preview_range.py -- OUT_DIR f0 f1 [step=5]"""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]; out, f0, f1 = a[0], int(a[1]), int(a[2]); step = int(a[3]) if len(a) > 3 else 5
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 270, 480, 100
sc.cycles.samples = 4; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
r.use_simplify = True; r.simplify_subdivision_render = 0; r.image_settings.file_format = 'JPEG'
r.use_stamp = True
for k in ("date", "time", "render_time", "camera", "lens", "scene", "filename", "memory", "hostname", "marker", "sequencer_strip", "note", "frame_range"):
    if hasattr(r, "use_stamp_" + k): setattr(r, "use_stamp_" + k, False)
r.use_stamp_frame = True; r.stamp_font_size = 12
for f in range(f0, f1 + 1, step):
    sc.frame_set(f); r.filepath = out.rstrip("/") + "/f_%04d.jpg" % f; bpy.ops.render.render(write_still=True)
