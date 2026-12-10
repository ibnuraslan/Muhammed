"""Render check on the EXACT package (PRODUCTION_RULES "zero-error checks").
blender --factory-startup -b FakeDrainRescue_v004_60fps.blend --python render_check.py -- out_dir f1,f2,... 
Prints the package facts, then renders each listed frame at full resolution with the
package's own settings and prints its wall time; flags black, empty or pink frames.
"""
import bpy, sys, os, time, json
a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]; frames = [int(x) for x in a[1].split(",")] if len(a) > 1 else []
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
facts = {
    "libraries": [l.filepath for l in bpy.data.libraries],
    "unpacked_images": [i.name for i in bpy.data.images if i.source in ("FILE", "TILED") and not i.packed_file],
    "unpacked_sounds": [s.name for s in bpy.data.sounds if not s.packed_file],
    "fonts_unpacked": [f.name for f in bpy.data.fonts if f.filepath and f.filepath != "<builtin>" and not f.packed_file],
    "drivers": sum(len(o.animation_data.drivers) for o in bpy.data.objects if o.animation_data),
    "texts": [t.name for t in bpy.data.texts],
    "camera": sc.camera.name, "cameras": [o.name for o in bpy.data.objects if o.type == "CAMERA"],
    "markers_with_camera": [m.name for m in sc.timeline_markers if m.camera],
    "resolution": [r.resolution_x, r.resolution_y, r.resolution_percentage], "fps": r.fps / r.fps_base,
    "frame_range": [sc.frame_start, sc.frame_end], "output": r.filepath, "format": r.image_settings.file_format,
    "engine": r.engine, "samples": sc.cycles.samples, "adaptive_threshold": round(sc.cycles.adaptive_threshold, 3),
    "denoiser": sc.cycles.denoiser, "view": [sc.view_settings.view_transform, sc.view_settings.look],
    "motion_blur": r.use_motion_blur, "persistent_data": r.use_persistent_data,
    "vo_strips": [(s.name, s.type, s.frame_start, s.sound.name if s.sound else None) for s in sc.sequence_editor.strips_all] if sc.sequence_editor else [],
}
print("FACTS", json.dumps(facts))
times = {}
for f in frames:
    sc.frame_set(f); r.filepath = os.path.join(out, "check_%04d.png" % f)
    t = time.time(); bpy.ops.render.render(write_still=True); dt = time.time() - t
    times[f] = round(dt, 1)
    img = bpy.data.images.load(r.filepath); px = list(img.pixels[:])
    n = len(px) // 4; mean = [sum(px[i::4]) / n for i in range(3)]
    pink = sum(1 for i in range(0, len(px), 4 * 97) if px[i] > 0.9 and px[i + 1] < 0.1 and px[i + 2] > 0.9)
    bpy.data.images.remove(img)
    print("FRAME %d %.1fs mean_rgb %.3f %.3f %.3f pink_samples %d" % (f, dt, *mean, pink), flush=True)
print("TIMES", json.dumps(times), "WORST", max(times.items(), key=lambda kv: kv[1]) if times else None)
