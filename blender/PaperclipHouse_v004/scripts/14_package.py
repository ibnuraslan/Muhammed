"""PaperclipHouse_v004 package. blender -b in.blend --python 14_package.py -- VO.mp3 out.blend
VO strip re-pointed to the v004 copy of the client's recording (identical bytes, same start frame 1), render path,
orphans purged, everything packed, farm settings checked (same checks as pipeline/package_for_farm.py)."""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; VO, OUT = a[0], a[1]
sc = bpy.context.scene; r = sc.render
seq = sc.sequence_editor; strips = seq.strips if hasattr(seq, "strips") else seq.sequences
snd = [s for s in strips if s.type == 'SOUND']
assert len(snd) == 1, "expected one VO strip"
st = snd[0]; f0 = st.frame_start
old = st.sound
if old.packed_file: old.unpack(method='REMOVE') if False else None
new = bpy.data.sounds.load(VO, check_existing=False); new.pack(); st.sound = new; st.frame_start = f0; st.name = "VO"
new.name = os.path.basename(VO)
if old.users == 0: bpy.data.sounds.remove(old)
r.filepath = "//render/PaperclipHouse_v004_####.png"; r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'; r.use_stamp = False
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100; r.fps = 60; r.fps_base = 1.0
sc.frame_start, sc.frame_end, sc.frame_step = 1, 2000, 1
sc.timeline_markers.clear()
# two broken drivers inherited from v003 (Poly Haven tool chest lock: Mask modifier visibility driven by targets that
# no longer exist): keep the current values and remove the drivers, so the package has no drivers at all
for o in bpy.data.objects:
    ad = o.animation_data
    if not ad: continue
    for d in list(ad.drivers):
        path, idx = d.data_path, d.array_index
        val = o.path_resolve(path)
        ad.drivers.remove(d)
        print("DRIVER removed", o.name, path, "kept value", val)
bpy.ops.outliner.orphans_purge(do_recursive=True)
for im in bpy.data.images:
    if im.source == 'FILE' and not im.packed_file: im.pack()
problems = []
if [o for o in bpy.data.objects if o.type == 'CAMERA'].__len__() != 1: problems.append("cameras")
if bpy.data.libraries: problems.append("libraries")
if [i.name for i in bpy.data.images if i.source == 'FILE' and not i.packed_file]: problems.append("unpacked images")
if [s.name for s in bpy.data.sounds if not s.packed_file]: problems.append("unpacked sound")
if r.engine != 'CYCLES': problems.append("engine")
if any(o.animation_data and len(o.animation_data.drivers) for o in bpy.data.objects): problems.append("drivers")
print("PACKAGE", dict(frames=(sc.frame_start, sc.frame_end), vo=(st.sound.name, st.frame_start), out=r.filepath,
                      samples=sc.cycles.samples, view=(sc.view_settings.view_transform, sc.view_settings.look)))
print("PROBLEMS", problems or "none")
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True, relative_remap=True)
print("SAVED", OUT, os.path.getsize(OUT) // 2**20, "MB")
