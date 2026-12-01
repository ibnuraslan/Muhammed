"""TitanicIceberg v015 stage C: pack everything into the delivered .blend (factory-startup safe).
blender -b c.blend --python 03_package.py -- <pkg_dir>"""
import bpy, sys, os, re
pkg = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
name = "TitanicIceberg_v015"
vo = os.path.join(pkg, name + "_VO.mp3")
se = sc.sequence_editor; strips = se.strips if hasattr(se, "strips") else se.sequences
for s_ in list(strips):
    if s_.type == 'SOUND': s_.sound.filepath = vo
for o in bpy.data.objects:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
sc.camera = bpy.data.objects["CAM_Film"]
sc.render.filepath = "//render/" + name + "_####.png"; sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps, sc.render.fps_base = 60, 1.0
sc.frame_start, sc.frame_end = 1, 1464
sc.cycles.device = 'CPU'
first = {}
for im in list(bpy.data.images):
    key = re.sub(r"\.\d{3}$", "", im.name)
    # only true duplicates (same source file): embedded glTF images share generic names (Image_0...) but differ
    if key in first and im.size[:] == first[key].size[:] and im.filepath and im.filepath == first[key].filepath:
        im.user_remap(first[key]); bpy.data.images.remove(im)
    else:
        first.setdefault(key, im)
KEEP2K = ("diffuse", "short02", "short04", "ponytail", "eyebrow", "eyelash", "PhotoPrint", "logo")
for im in bpy.data.images:
    if im.size[0] == 0: continue
    big = max(im.size); tgt = min(big, 2048) if any(k in im.name for k in KEEP2K) else min(big, 1024)
    if big > tgt:
        im.scale(int(im.size[0] * tgt / big), int(im.size[1] * tgt / big)); im.pack(); print("SHRUNK", im.name, tgt)
# remove helper objects that never render (the unused photographer camera stays: it documents the print view)
# zero-error: no image nodes without an image (MPFB fedora material ships one)
for m in bpy.data.materials:
    if m.use_nodes:
        for n in [n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image is None]:
            m.node_tree.nodes.remove(n); print("REMOVED empty image node in", m.name)
# render budget (<= 120 s per 1080x1920 frame on a 4-core CPU): adaptive 10-20 samples, OIDN
sc.cycles.samples = 20; sc.cycles.adaptive_min_samples = 10; sc.cycles.adaptive_threshold = 0.06
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.ops.file.pack_all()
for snd in bpy.data.sounds:
    if not snd.packed_file: snd.pack()
out = os.path.join(pkg, name + "_60fps.blend")
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, relative_remap=True)
print("PACKED", out, os.path.getsize(out) // 1e6, "MB")
