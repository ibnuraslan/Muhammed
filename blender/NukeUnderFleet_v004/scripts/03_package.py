"""NukeUnderFleet v004 stage C: pack everything into the delivered .blend (factory-startup safe).
blender -b b.blend --python 03_package.py -- <pkg_dir> [vo.mp3]"""
import bpy, sys, os, re, json
a = sys.argv[sys.argv.index("--") + 1:]
pkg = a[0]; vo = a[1] if len(a) > 1 else None
sc = bpy.context.scene
name = "NukeUnderFleet_v004"
if vo:
    se = sc.sequence_editor or sc.sequence_editor_create(); strips = se.strips if hasattr(se, "strips") else se.sequences
    for s_ in list(strips):
        if s_.type == 'SOUND': strips.remove(s_)
    strips.new_sound("VO", vo, 1, 1)
for o in bpy.data.objects:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
sc.render.filepath = "//render/" + name + "_####.png"; sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps, sc.render.fps_base = 60, 1.0
B = json.load(open(os.path.join(pkg, "beats.json")))
sc.frame_start, sc.frame_end = 1, B["end"]
sc.render.use_motion_blur = False
cy = sc.cycles
cy.samples = 10; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.12; cy.adaptive_min_samples = 4
cy.max_bounces = 3; cy.diffuse_bounces = 1; cy.glossy_bounces = 1; cy.transmission_bounces = 2; cy.transparent_max_bounces = 12
cy.caustics_reflective = False; cy.caustics_refractive = False
cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
sc.render.use_persistent_data = True
# de-duplicate ONLY byte-identical images (key = pixel-data hash, never the base name: GLB textures such as Image_0 share
# names across models, and a name-keyed merge would silently swap textures)
import hashlib, numpy as np
def _phash(im):
    try:
        a_ = np.empty(len(im.pixels), dtype=np.float32); im.pixels.foreach_get(a_)
        return hashlib.md5(a_.tobytes()).hexdigest()
    except Exception:
        return None
first = {}; merged = 0
for im in list(bpy.data.images):
    if im.size[0] == 0: continue
    h_ = _phash(im)
    if h_ is None: continue
    key = (tuple(im.size), h_)
    if key in first:
        im.user_remap(first[key]); bpy.data.images.remove(im); merged += 1
    else:
        first[key] = im
print("DEDUP identical images merged:", merged)
KEEP2K = ("young_", "sailor_tee", "DaKrasFilms", "kloofendal")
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
