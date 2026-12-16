"""HQ v2 preview: same as pipeline/preview.py but 540x960 (brief: 540x960, 30 fps = step 2), frame number burned in.
blender -b film.blend --python preview_hq.py -- OUT_DIR [step=2] [first] [last]"""
import bpy, sys, time
a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]; step = int(a[1]) if len(a) > 1 else 2
sc = bpy.context.scene; r = sc.render
if len(a) > 3:
    sc.frame_start, sc.frame_end = int(a[2]), int(a[3])
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
r.engine = 'CYCLES'
sc.cycles.samples = 6
sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True
sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 4
sc.cycles.transparent_max_bounces = 8
r.use_motion_blur = False
r.use_persistent_data = True
r.use_simplify = True
r.simplify_subdivision_render = 0
r.image_settings.file_format = 'JPEG'
r.image_settings.quality = 90
r.use_stamp = True
for k in ("date", "time", "render_time", "camera", "lens", "scene", "filename", "memory", "hostname", "marker", "sequencer_strip", "note", "frame_range"):
    if hasattr(r, "use_stamp_" + k):
        setattr(r, "use_stamp_" + k, False)
r.use_stamp_frame = True
r.stamp_font_size = 14
sc.frame_step = step
r.filepath = out.rstrip("/") + "/f_"
t = time.time()
bpy.ops.render.render(animation=True)
print("PREVIEW_DONE", out, sc.frame_start, sc.frame_end, "step", step, "took %.0fs" % (time.time() - t))
