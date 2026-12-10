"""LakeSword v004: final package. Purge unused data, pack every image and the VO, set the farm output path, save compressed.

blender -b in.blend --python 50_package_v004.py -- blender/LakeSword_v004/LakeSword_v005_60fps.blend
(then pipeline/package_for_farm.py on the result for the standard farm read-back)
"""
import bpy, sys, os
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
# the VO strip and the frame range are the client's (unchanged from v003)
assert (sc.frame_start, sc.frame_end) == (1, 1826), (sc.frame_start, sc.frame_end)
strips = list(sc.sequence_editor.strips_all) if sc.sequence_editor else []
assert any(s.type == 'SOUND' for s in strips), "VO strip missing"
for s in strips:
    if s.type == 'SOUND': s.name = "VO"
# no leftover viewport-only state: every render-hidden object is also viewport-hidden at frame 1 (hidden objects block rays otherwise)
for o in sc.objects:
    if o.hide_render and not o.hide_viewport and not (o.animation_data and o.animation_data.action): o.hide_viewport = True
for _ in range(3):
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.ops.file.pack_all()
for snd in bpy.data.sounds:
    if not snd.packed_file: snd.pack()
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps, r.fps_base = 60, 1.0
r.engine = 'CYCLES'
r.image_settings.file_format = 'PNG'
r.filepath = "//render/LakeSword_v005_"
r.use_stamp = False
sc.cycles.device = 'CPU'
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True, relative_remap=True)
print("PACKAGED", OUT, os.path.getsize(OUT) // 2**20, "MB")
