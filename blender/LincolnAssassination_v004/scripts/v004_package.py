# pack + purge + farm checks, save the delivery file:  blender -b work.blend --python v004_package.py -- OUT.blend
import bpy, sys, os
out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
bpy.ops.file.pack_all()
for s in bpy.data.sounds:
    if not s.packed_file: s.pack()
for i in range(3): bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
r = sc.render
probs = []
if (r.resolution_x, r.resolution_y, r.resolution_percentage) != (1080, 1920, 100): probs.append("res")
if r.fps != 60 or r.fps_base != 1.0: probs.append("fps")
cams = [o for o in bpy.data.objects if o.type == 'CAMERA']
if len(cams) != 1 or any(m.camera for m in sc.timeline_markers) or sc.camera != cams[0]: probs.append("one camera")
if bpy.data.libraries: probs.append("libs")
if [i.name for i in bpy.data.images if i.source == 'FILE' and not i.packed_file]: probs.append("unpacked images")
r.filepath = "//render/LincolnAssassination_v004_"
print("PROBLEMS", probs or "none")
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, relative_remap=True)
print("SAVED", out, os.path.getsize(out) // 2**20, "MB")
