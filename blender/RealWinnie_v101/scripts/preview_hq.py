# preview_hq.py -- 540x960 preview frames (Cycles low samples + OIDN), frame number burned in.
# blender -b film.blend --python preview_hq.py -- OUT_DIR step start end
import bpy, sys, time
a = sys.argv[sys.argv.index("--") + 1:]
out, step, s0, s1 = a[0], int(a[1]), int(a[2]), int(a[3])
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.cycles.samples = int(a[4]) if len(a) > 4 else 6
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 1; sc.cycles.transmission_bounces = 2
r.use_motion_blur = False; r.use_persistent_data = True
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
r.use_stamp = True
for k in ("date", "time", "render_time", "camera", "lens", "scene", "filename", "memory", "hostname", "marker", "sequencer_strip", "note", "frame_range"):
    if hasattr(r, "use_stamp_" + k): setattr(r, "use_stamp_" + k, False)
r.use_stamp_frame = True; r.stamp_font_size = 16
sc.frame_start, sc.frame_end, sc.frame_step = s0, s1, step
r.filepath = out.rstrip("/") + "/f_"
t = time.time()
bpy.ops.render.render(animation=True)
print("PREVIEW_DONE", s0, s1, step, "took %.0fs" % (time.time() - t))
