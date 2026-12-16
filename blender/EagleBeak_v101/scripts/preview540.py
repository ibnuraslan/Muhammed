"""pipeline/preview.py settings at the HQ-v2 preview size: 540x960, every 2nd frame (30 fps), Cycles 4 spp + OIDN,
frame number burned in.  blender -b film.blend --python preview540.py -- OUT_DIR [start] [end]"""
import bpy, sys, time
a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
r.engine = 'CYCLES'; sc.cycles.samples = int(__import__("os").environ.get("SPP", "4")); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
r.use_persistent_data = False; r.use_motion_blur = False   # persistent data turned the eagle black after keyed visibility changes
r.use_simplify = True; r.simplify_subdivision_render = 1
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
r.use_stamp = False   # director: no frame stamp on the client preview
for k in ("date", "time", "render_time", "camera", "lens", "scene", "filename", "memory", "hostname", "marker", "sequencer_strip", "note", "frame_range"):
    if hasattr(r, "use_stamp_" + k): setattr(r, "use_stamp_" + k, False)
r.use_stamp_frame = True; r.stamp_font_size = 16
sc.frame_step = 2
if len(a) > 2: sc.frame_start, sc.frame_end = int(a[1]), int(a[2])
r.filepath = out.rstrip("/") + "/f_"
t = time.time()
bpy.ops.render.render(animation=True)
print("PREVIEW_DONE", out, sc.frame_start, sc.frame_end, "took %.0fs" % (time.time() - t))
