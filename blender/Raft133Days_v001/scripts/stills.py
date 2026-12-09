import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]
outdir = a[0]; frames = [int(x) for x in a[1].split(",")]; w = int(a[2]) if len(a) > 2 else 270; spp = int(a[3]) if len(a) > 3 else 8
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y = w, int(w * 16 / 9); sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False
r.use_simplify = True; r.simplify_subdivision_render = 1 if w < 600 else 2
r.use_stamp = True
for k in ("date", "time", "render_time", "camera", "lens", "scene", "filename", "memory", "hostname", "marker", "sequencer_strip", "note", "frame_range"):
    if hasattr(r, "use_stamp_" + k): setattr(r, "use_stamp_" + k, False)
r.use_stamp_frame = True; r.stamp_font_size = 12
for f in frames:
    sc.frame_set(f); r.filepath = "%s/s_%04d.png" % (outdir, f); bpy.ops.render.render(write_still=True)
