"""pipeline/preview.py settings (Cycles 4 samples + OIDN, frame number burned in) at 540x960, for a frame range.
blender -b Film.blend --python preview_range.py -- OUT_DIR START END [STEP=2]
Rendering in ranges lets changed shots be re-rendered and spliced (LESSONS_LEARNED, preview economy).
Motion blur is off in the preview only (render time); the .blend keeps it on for the final."""
import bpy, sys, time
a = sys.argv[sys.argv.index("--") + 1:]
out, f0, f1 = a[0], int(a[1]), int(a[2]); step = int(a[3]) if len(a) > 3 else 2; SAMPLES = int(a[4]) if len(a) > 4 else 4
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
r.engine = 'CYCLES'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
r.use_simplify = True; r.simplify_subdivision_render = 0
r.use_motion_blur = False; r.use_persistent_data = True; r.compositor_device = 'CPU'
r.image_settings.file_format = 'JPEG'
r.use_stamp = False   # no frame-number stamp in anything the client sees
for k in ("date", "time", "render_time", "camera", "lens", "scene", "filename", "memory", "hostname", "marker", "sequencer_strip", "note", "frame_range"):
    if hasattr(r, "use_stamp_" + k): setattr(r, "use_stamp_" + k, False)
r.use_stamp_frame = False
t = time.time()
for f in range(f0, f1 + 1, step):
    sc.frame_set(f); r.filepath = f"{out.rstrip('/')}/f_{f:04d}.jpg"; bpy.ops.render.render(write_still=True)
print("PREVIEW_RANGE_DONE", f0, f1, "took %.0fs" % (time.time() - t))
