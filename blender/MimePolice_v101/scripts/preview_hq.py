"""Moving preview at 540x960, 30 fps (every 2nd film frame), Cycles 4 samples + OIDN, persistent data, frame number burned in.
Same idea as blender/pipeline/preview.py (which renders 270x480); range arguments let shots be re-rendered and spliced.
blender -b film.blend --python preview_hq.py -- OUT_DIR first_frame last_frame [step=2]"""
import bpy, sys, time
a = sys.argv[sys.argv.index("--") + 1:]
out, f0, f1 = a[0], int(a[1]), int(a[2]); step = int(a[3]) if len(a) > 3 else 2
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
r.engine = 'CYCLES'; sc.cycles.samples = 4; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
r.use_persistent_data = True; r.use_motion_blur = False
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 2; sc.cycles.transparent_max_bounces = 8
sc.cycles.use_adaptive_sampling = False; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92
r.use_stamp = True
for k in ("date", "time", "render_time", "camera", "lens", "scene", "filename", "memory", "hostname", "marker", "sequencer_strip", "note", "frame_range"):
    if hasattr(r, "use_stamp_" + k): setattr(r, "use_stamp_" + k, False)
r.use_stamp_frame = True; r.stamp_font_size = 14
t = time.time()
import os
for f in range(f0, f1 + 1, step):
    if os.path.exists(f"{out.rstrip('/')}/f_{f:04d}.jpg"): continue   # resume after an interruption
    sc.frame_set(f); r.filepath = f"{out.rstrip('/')}/f_{f:04d}.jpg"; bpy.ops.render.render(write_still=True)
print("PREVIEW_DONE", out, f0, f1, "step", step, "took %.0fs" % (time.time() - t))
