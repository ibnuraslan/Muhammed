"""Fast moving preview of the exact package (does not save anything back to the .blend).
blender -b FILM.blend --python render_prev.py -- OUT_DIR STEP RES_PERCENT SPP [START END]
Cycles CPU, fast GI approximation, OIDN (fast prefilter), persistent data, frame number burned in."""
import bpy, sys, time
a = sys.argv[sys.argv.index("--") + 1:]
out, step, res, spp = a[0], int(a[1]), int(a[2]), int(a[3])
sc = bpy.context.scene
if len(a) > 5:
    sc.frame_start, sc.frame_end = int(a[4]), int(a[5])
r = sc.render
r.resolution_percentage = res
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.denoising_prefilter = 'FAST'; sc.cycles.denoising_quality = 'BALANCED'
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 1; sc.cycles.transparent_max_bounces = 8
sc.cycles.use_fast_gi = True
r.use_persistent_data = True
r.use_motion_blur = False
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92
r.use_stamp = False
for k in ("date", "time", "render_time", "camera", "lens", "scene", "filename", "memory", "hostname", "marker", "sequencer_strip", "note", "frame_range"):
    if hasattr(r, "use_stamp_" + k):
        setattr(r, "use_stamp_" + k, False)
r.use_stamp_frame = True; r.stamp_font_size = 14 if res >= 50 else 10
sc.frame_step = step
r.filepath = out.rstrip("/") + "/f_"
t = time.time()
bpy.ops.render.render(animation=True)
print("PREVIEW_DONE", out, sc.frame_start, sc.frame_end, step, "took %.0fs" % (time.time() - t))
