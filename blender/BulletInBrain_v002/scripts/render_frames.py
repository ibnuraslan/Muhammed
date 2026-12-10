"""Render a list of frames at 270x480 (Cycles 8 samples + OIDN, frame stamp): blender -b film.blend --python render_frames.py -- OUT_DIR f1,f2,..[ res_pct]"""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]
out, frames = a[0], [int(x) for x in a[1].split(",")]
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, int(a[2]) if len(a) > 2 else 25
r.engine = 'CYCLES'; sc.cycles.samples = int(a[3]) if len(a) > 3 else 8; sc.cycles.use_adaptive_sampling = False
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
r.use_simplify = True; r.simplify_subdivision_render = 0 if r.resolution_percentage <= 25 else 1
r.image_settings.file_format = 'JPEG'
r.use_stamp = True
for k in ("date", "time", "render_time", "camera", "lens", "scene", "filename", "memory", "hostname", "marker", "sequencer_strip", "note", "frame_range"):
    if hasattr(r, "use_stamp_" + k): setattr(r, "use_stamp_" + k, False)
r.use_stamp_frame = True; r.stamp_font_size = 12
for f in frames:
    sc.frame_set(f); r.filepath = out.rstrip("/") + "/f_%04d.jpg" % f
    bpy.ops.render.render(write_still=True)
print("FRAMES_DONE")
