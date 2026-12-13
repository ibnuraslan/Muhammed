"""SpiderBiteShot v002 stage C: pack everything into the delivered .blend (factory-startup safe).
blender -b b.blend --python 03_package.py -- <pkg_dir>"""
import bpy, sys, os, re
pkg = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
name = "SpiderBiteShot_v002"
vo = os.path.join(pkg, name + "_VO.mp3")
se = sc.sequence_editor; strips = (se.strips if hasattr(se, "strips") else se.sequences) if se else []
if os.path.exists(vo):
    for s_ in list(strips):
        if s_.type == 'SOUND': s_.sound.filepath = vo
# grip proxies and helper objects that never render
for o in list(bpy.data.objects):
    if o.name.startswith(("GP_",)): bpy.data.objects.remove(o, do_unlink=True)
for o in bpy.data.objects:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
sc.render.filepath = "//render/" + name + "_####.png"; sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps, sc.render.fps_base = 60, 1.0
sc.frame_start, sc.frame_end = 1, 2083
# render-time budget (<= 120 s per 1080x1920 frame on a 4-core CPU): adaptive 14 samples with OIDN, short light paths
cy = sc.cycles
cy.samples = 12; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.10; cy.adaptive_min_samples = 4
cy.max_bounces = 3; cy.diffuse_bounces = 2; cy.glossy_bounces = 1; cy.transmission_bounces = 3; cy.transparent_max_bounces = 6
cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
# v002 (director's packager rule): merge only images whose PIXELS are identical (hash of the pixel data), never by name.
# A name match merged different textures that share a glTF name (Image_0, Image_1...) and swapped them.
import hashlib, numpy as np
first = {}; merged = 0
for im in list(bpy.data.images):
    if im.size[0] == 0 or im.type != 'IMAGE': continue
    try:
        px = np.empty(len(im.pixels), dtype=np.float32); im.pixels.foreach_get(px)
    except Exception:
        continue
    key = (tuple(im.size), im.colorspace_settings.name, hashlib.sha1(px.tobytes()).hexdigest())
    if key in first:
        im.user_remap(first[key]); bpy.data.images.remove(im); merged += 1
    else:
        first[key] = im
print("DEDUP by pixel hash: merged", merged)
KEEP2K = ("young_caucasian_male_diffuse", "young_african_male_diffuse", "tee_", "short0", "DaKrasFilms", "monitor_", "Image_0")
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
