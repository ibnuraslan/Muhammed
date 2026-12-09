# Copied from EscapeArtist_v011 (rebuild34).
"""Render check on the EXACT delivered file (run with --factory-startup):
blender --factory-startup -b <pkg>.blend --python render_check.py -- <out_dir> f1,f2,f3
Prints the settings checks, then renders the test frames at full resolution with the file's own settings and times them."""
import bpy, sys, os, time
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; frames = [int(x) for x in a[1].split(",")]
sc = bpy.context.scene; r = sc.render
cams = [o for o in bpy.data.objects if o.type == 'CAMERA']
se = sc.sequence_editor; strips = (se.strips if hasattr(se, "strips") else se.sequences) if se else []
print("CHECK libraries", len(bpy.data.libraries))
print("CHECK unpacked_images", [i.name for i in bpy.data.images if i.source == 'FILE' and not i.packed_file])
print("CHECK sounds_packed", [(s.name, bool(s.packed_file)) for s in bpy.data.sounds])
print("CHECK vo_strip", [(s.name, s.type, s.frame_start) for s in strips])
print("CHECK drivers", sum(len(o.animation_data.drivers) for o in bpy.data.objects if o.animation_data))
print("CHECK texts", [t.name for t in bpy.data.texts])
print("CHECK camera", sc.camera.name if sc.camera else None, "cameras", [c.name for c in cams], "markers", [m.name for m in sc.timeline_markers if m.camera])
print("CHECK res", r.resolution_x, r.resolution_y, r.resolution_percentage, "fps", r.fps, r.fps_base, "frames", sc.frame_start, sc.frame_end)
print("CHECK output", r.filepath, r.image_settings.file_format, "engine", r.engine, "samples", sc.cycles.samples,
      "adaptive", sc.cycles.use_adaptive_sampling, sc.cycles.adaptive_threshold, "denoise", sc.cycles.use_denoising, sc.cycles.denoiser,
      "view", sc.view_settings.view_transform, sc.view_settings.look, "persistent", r.use_persistent_data)
os.makedirs(out, exist_ok=True)
for f in frames:
    sc.frame_set(f); r.filepath = os.path.join(out, "test_%04d" % f); t = time.time()
    bpy.ops.render.render(write_still=True)
    print("TIME frame", f, "%.0f s" % (time.time() - t))
