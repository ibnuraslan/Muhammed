"""Render check on the EXACT delivered file (PRODUCTION_RULES zero-error checks).
blender --factory-startup -b PlaneDoorHandle_v003_60fps.blend --python 04_render_check.py -- <out_dir> [frames]
Reports: missing libraries/images/fonts, unpacked files, camera/resolution/fps/frame range/output/VO strip,
then renders the test frames at full resolution with the file's own settings and times each one."""
import bpy, sys, os, time, json
a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]; os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render
frames = [int(x) for x in a[1].split(",")] if len(a) > 1 else [sc.frame_start, (sc.frame_start + sc.frame_end) // 2, sc.frame_end]
rep = {}
rep["libraries"] = [l.filepath for l in bpy.data.libraries]
rep["images_missing_or_unpacked"] = [i.name for i in bpy.data.images
                                     if i.source == 'FILE' and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]
rep["fonts_unpacked"] = [f.name for f in bpy.data.fonts if f.filepath != "<builtin>" and not f.packed_file]
rep["sounds"] = [(s.name, bool(s.packed_file)) for s in bpy.data.sounds]
se = sc.sequence_editor
strips = (se.strips if hasattr(se, "strips") else se.sequences) if se else []
rep["vo_strips"] = [(s.name, s.type, s.frame_start) for s in strips if s.type == 'SOUND']
rep["camera"] = sc.camera.name if sc.camera else None
rep["resolution"] = (r.resolution_x, r.resolution_y, r.resolution_percentage)
rep["fps"] = (r.fps, r.fps_base)
rep["frame_range"] = (sc.frame_start, sc.frame_end)
rep["engine"] = r.engine; rep["samples"] = sc.cycles.samples; rep["adaptive"] = sc.cycles.use_adaptive_sampling
rep["output"] = (r.filepath, r.image_settings.file_format)
rep["compositor_device"] = getattr(r, "compositor_device", None)
times = {}
r.filepath = os.path.join(out, "rc_")
for f in frames:
    sc.frame_set(f); r.filepath = os.path.join(out, "rc_%04d" % f)
    t = time.time(); bpy.ops.render.render(write_still=True); times[f] = round(time.time() - t, 1)
    print("RC_FRAME", f, times[f], "s")
rep["render_seconds"] = times
json.dump(rep, open(os.path.join(out, "render_check.json"), "w"), indent=1)
print("RC_REPORT", json.dumps(rep))
