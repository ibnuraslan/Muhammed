"""Render check on the EXACT delivered file (blender --factory-startup -b <file> --python render_check.py -- <out_prefix> f1 f2 f3)."""
import bpy, sys, time, os
a = sys.argv[sys.argv.index("--") + 1:]; sc = bpy.context.scene
print("CHECK libraries", len(bpy.data.libraries))
print("CHECK unpacked images", [i.name for i in bpy.data.images if i.source == 'FILE' and not i.packed_file])
print("CHECK sounds packed", [(s.name, bool(s.packed_file)) for s in bpy.data.sounds])
se = sc.sequence_editor; st = (se.strips if hasattr(se, "strips") else se.sequences) if se else []
print("CHECK VO strips", [(s.name, s.frame_start) for s in st if s.type == 'SOUND'])
print("CHECK drivers", sum(len(o.animation_data.drivers) for o in bpy.data.objects if o.animation_data))
print("CHECK texts", [t.name for t in bpy.data.texts])
print("CHECK camera", sc.camera.name, sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage, sc.render.fps,
      sc.frame_start, sc.frame_end, sc.render.filepath, sc.render.image_settings.file_format, sc.cycles.samples, sc.view_settings.view_transform, sc.view_settings.look)
for f in a[1:]:
    sc.frame_set(int(f)); sc.render.filepath = a[0] + "_%s.png" % f
    t = time.time(); bpy.ops.render.render(write_still=True); print("RTIME", f, round(time.time() - t, 1))
