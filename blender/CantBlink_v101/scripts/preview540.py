"""Moving preview for review at 540x960 (brief: 540x960, 30 fps = every 2nd frame of the 60 fps film).
blender -b Film.blend --python preview540.py -- OUT_DIR START END [samples=2]
Same idea as pipeline/preview.py (Cycles + OIDN, frame number burned in), at the brief's preview size.
Motion blur is off for speed in the preview only; the .blend keeps the final settings."""
import bpy, sys, time
a = sys.argv[sys.argv.index("--") + 1:]
out, f0, f1 = a[0], int(a[1]), int(a[2])
spp = int(a[3]) if len(a) > 3 else 2
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
r.use_motion_blur = False
r.image_settings.file_format = "JPEG"; r.image_settings.quality = 90
r.use_stamp = False
for k in ("date", "time", "render_time", "camera", "lens", "scene", "filename", "memory", "hostname", "marker", "sequencer_strip", "note", "frame_range"):
    if hasattr(r, "use_stamp_" + k):
        setattr(r, "use_stamp_" + k, False)
r.use_stamp_frame = False; r.stamp_font_size = 14
sc.frame_start, sc.frame_end, sc.frame_step = f0, f1, 2
r.filepath = out.rstrip("/") + "/f_"
t = time.time()
bpy.ops.render.render(animation=True)
print("PREVIEW_DONE", out, f0, f1, "took %.0fs" % (time.time() - t))
