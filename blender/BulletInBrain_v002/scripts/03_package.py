"""BulletInBrain v002 stage C: pack everything into the delivered .blend (factory-startup safe).
blender -b b.blend --python 03_package.py -- <pkg_dir> [vo.mp3]"""
import bpy, sys, os, re
a = sys.argv[sys.argv.index("--") + 1:]
pkg = a[0]; vo = a[1] if len(a) > 1 else None
sc = bpy.context.scene
name = "BulletInBrain_v002"
if vo:
    se = sc.sequence_editor
    if se:
        strips = se.strips if hasattr(se, "strips") else se.sequences
        for s_ in list(strips):
            if s_.type == 'SOUND': s_.sound.filepath = vo
for o in bpy.data.objects:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
# helpers that never render
for o in list(bpy.data.objects):
    if o.name in ("FOR_FernSrc", "TENT_LanternSrc") or o.name.startswith("GP_"):
        if o.name == "FOR_FernSrc": continue          # instanced source stays (it is a visible fern too)
        bpy.data.objects.remove(o, do_unlink=True)
sc.render.filepath = "//render/" + name + "_####.png"; sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps, sc.render.fps_base = 60, 1.0
sc.frame_start, sc.frame_end = 1, 1940
cy = sc.cycles
cy.samples = 12; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.08; cy.adaptive_min_samples = 4
cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 4; cy.transparent_max_bounces = 8
cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
sc.render.use_persistent_data = True
# de-dup ONLY byte-identical images: key on a hash of the pixels, never on the name.
# (v001 keyed on the base name + size and merged two different GLB "Image_3"/"Image_4" textures,
#  which put the pine textures on the lanterns.)
import hashlib, numpy as np
def pix_key(im):
    n = im.size[0] * im.size[1] * im.channels
    if n == 0: return None
    a = np.empty(n, dtype=np.float32); im.pixels.foreach_get(a)
    return (tuple(im.size), im.channels, hashlib.sha1(a.tobytes()).hexdigest())
first = {}
for im in list(bpy.data.images):
    if im.type != 'IMAGE': continue
    k = pix_key(im)
    if k is None: continue
    if k in first:
        print("DEDUP", im.name, "->", first[k].name); im.user_remap(first[k]); bpy.data.images.remove(im)
    else:
        first[k] = im
KEEP2K = ("young_lightskinned_male_diffuse", "old_lightskinned_male_diffuse", "DaKrasFilms", "xray_film")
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
