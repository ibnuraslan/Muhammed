"""quick review stills: blender -b anim.blend --python stills.py -- <out_dir> <f1,f2,...> [w h samples]"""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; frames = [int(x) for x in a[1].split(",")]
w, h, smp = (int(a[2]), int(a[3]), int(a[4])) if len(a) > 4 else (270, 480, 6)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
sc.cycles.samples = smp; sc.cycles.use_denoising = True
r.use_stamp = True; r.use_stamp_frame = True; r.stamp_font_size = 12
for k in ("date", "time", "render_time", "camera", "lens", "scene", "filename", "memory", "hostname", "marker", "sequencer_strip", "note", "frame_range"):
    if hasattr(r, "use_stamp_" + k): setattr(r, "use_stamp_" + k, False)
os.makedirs(out, exist_ok=True)
for f in frames:
    sc.frame_set(f); r.filepath = os.path.join(out, "s_%04d.png" % f); bpy.ops.render.render(write_still=True)
