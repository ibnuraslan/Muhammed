"""Blocking board: blender -b film.blend --python board.py -- OUTDIR f1,f2,...  (270x480, Cycles 6 spp + OIDN, frame number stamped)"""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]; frames = [int(x) for x in a[1].split(",")]
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 270, 480, 100
sc.cycles.samples = int(os.environ.get("SPP", 6)); sc.cycles.use_adaptive_sampling = False
sc.cycles.use_denoising = True; r.use_simplify = True; r.simplify_subdivision_render = 0
r.image_settings.file_format = 'JPEG'; r.use_motion_blur = os.environ.get("MB", "0") == "1"
r.use_stamp = True
for k in ("date", "time", "render_time", "camera", "lens", "scene", "filename", "memory", "hostname", "marker", "sequencer_strip", "note", "frame_range"):
    if hasattr(r, "use_stamp_" + k): setattr(r, "use_stamp_" + k, False)
r.use_stamp_frame = True; r.stamp_font_size = 12
for f in frames:
    sc.frame_set(f); r.filepath = os.path.join(out, "b_%04d.jpg" % f); bpy.ops.render.render(write_still=True)
    print("BOARD", f, flush=True)
print("BOARD_DONE")
