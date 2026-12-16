"""pipeline/preview.py at the HQ v2 brief's preview size (540x960) with an optional frame range.
blender -b film.blend --python preview540.py -- OUT_DIR [step=2] [start] [end]
Same settings as preview.py (Cycles 4 samples + OIDN, frame number burned in). Then watch_pages.sh OUT_DIR step."""
import bpy, sys, time
a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]; step = int(a[1]) if len(a) > 1 else 2
sc = bpy.context.scene; r = sc.render
if len(a) > 3: sc.frame_start, sc.frame_end = int(a[2]), int(a[3])
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
r.engine = 'CYCLES'; sc.cycles.samples = 4; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
r.use_simplify = True; r.simplify_subdivision_render = 0
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
r.use_stamp = True
for k in ("date", "time", "render_time", "camera", "lens", "scene", "filename", "memory", "hostname", "marker", "sequencer_strip", "note", "frame_range"):
    if hasattr(r, "use_stamp_" + k): setattr(r, "use_stamp_" + k, False)
r.use_stamp_frame = True; r.stamp_font_size = 16
sc.frame_step = step
r.filepath = out.rstrip("/") + "/f_"
t = time.time()
bpy.ops.render.render(animation=True)
print("PREVIEW_DONE", out, "frames", sc.frame_start, sc.frame_end, "step", step, "took %.0fs" % (time.time() - t))
