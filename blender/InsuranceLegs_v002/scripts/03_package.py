"""InsuranceLegs v002 stage C: pack everything into the delivered .blend (factory-startup safe).
blender -b B.blend --python 03_package.py -- <pkg_dir> [vo.mp3]"""
import bpy, sys, os, re
a = sys.argv[sys.argv.index("--") + 1:]
pkg = a[0]; VO = a[1] if len(a) > 1 else None
sc = bpy.context.scene
name = "InsuranceLegs_v002"
if VO:
    se = sc.sequence_editor or sc.sequence_editor_create()
    strips = se.strips if hasattr(se, "strips") else se.sequences
    for s_ in list(strips): strips.remove(s_)
    strips.new_sound("VO", VO, channel=1, frame_start=1)
for o in list(bpy.data.objects):
    if o.name in ("TMPCAM",) or o.name.endswith("Src"):
        if o.name == "PineSrc": continue
        bpy.data.objects.remove(o, do_unlink=True)
for o in bpy.data.objects:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
sc.render.filepath = "//render/" + name + "_####.png"; sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps, sc.render.fps_base = 60, 1.0
sc.frame_start, sc.frame_end = 1, sc.frame_end
cy = sc.cycles
cy.samples = 20; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.06; cy.adaptive_min_samples = 6
cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 4; cy.transparent_max_bounces = 8
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
sc.render.use_persistent_data = True
# v002: de-dup only TRUE duplicates - same base name, same size AND the same pixels (md5 of the pixel buffer). The old
# name+size key could merge different GLB textures that share a base name ("Image_0") and swap textures.
import hashlib, numpy as np
def _pxhash(im):
    try:
        px = np.empty(len(im.pixels), dtype=np.float32); im.pixels.foreach_get(px); return hashlib.md5(px.tobytes()).hexdigest()
    except Exception:
        return None
first = {}
for im in list(bpy.data.images):
    if im.size[0] == 0: continue
    hp = _pxhash(im)
    key = (re.sub(r"\.\d{3}$", "", im.name), tuple(im.size), hp)
    if hp is not None and key in first:
        print("DEDUP", im.name, "->", first[key].name); im.user_remap(first[key]); bpy.data.images.remove(im)
    else:
        first.setdefault(key, im)
KEEP2K = ("young_caucasian_male_diffuse", "male_casualsuit05_diffuse", "doc_scrubs", "DaKrasFilms", "cheque", "fraud", "thermo")
for im in bpy.data.images:
    if im.size[0] == 0: continue
    big = max(im.size)
    tgt = min(big, 2048) if any(k in im.name for k in KEEP2K) else min(big, 1024)
    if big > tgt:
        im.scale(int(im.size[0] * tgt / big), int(im.size[1] * tgt / big)); im.pack(); print("SHRUNK", im.name, tgt)
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.ops.file.pack_all()
for snd in bpy.data.sounds:
    if not snd.packed_file: snd.pack()
out = os.path.join(pkg, name + "_60fps.blend")
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, relative_remap=True)
print("PACKED", out, os.path.getsize(out) // 1e6, "MB")
