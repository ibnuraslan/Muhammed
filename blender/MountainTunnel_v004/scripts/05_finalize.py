"""MountainTunnel v004, step 5: final tidy before pipeline/package_for_farm.py.
blender -b --factory-startup in.blend --python 05_finalize.py -- out.blend

- purge orphan data (the 22 removed shot cameras, their catchlights, replaced hand keys' unused data)
- frame range 1-1991 (VO 0.00-32.66 s + 0.5 s tail, unchanged from v003), 60 fps, PNG output
- the VO strip is present at frame 1
- exactly one camera (CAM_MAIN), no camera-bound markers (the shot markers stay as plain labels)
"""
import bpy, sys
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
for _ in range(3):
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
sc.frame_start, sc.frame_end = 1, 1991
sc.render.fps, sc.render.fps_base = 60, 1.0
sc.render.image_settings.file_format = "PNG"
seq = sc.sequence_editor
strips = list(seq.strips_all) if seq else []
vo = [s for s in strips if s.type == "SOUND"]
assert vo and int(vo[0].frame_start) == 1, "VO strip missing"
cams = [o for o in bpy.data.objects if o.type == "CAMERA"]
assert len(cams) == 1 and sc.camera == cams[0], "one camera"
assert not any(m.camera for m in sc.timeline_markers), "camera markers"
sc.frame_set(1)
print("FINAL_OK", dict(frames=(sc.frame_start, sc.frame_end), camera=sc.camera.name, vo=vo[0].sound.filepath,
                       objects=len(bpy.data.objects), images=len(bpy.data.images)))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
