"""PoolDrainTrap v005 stage C: pack everything into the delivered .blend (factory-startup safe).
blender -b b.blend --python 03_package.py -- <pkg_dir>"""
import bpy, sys, os, re
pkg = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
name = "PoolDrainTrap_v005"
vo = os.path.join(pkg, name + "_VO.mp3")
se = sc.sequence_editor
strips = (se.strips if hasattr(se, "strips") else se.sequences) if se else []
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
sc.render.use_persistent_data = False   # animated hide_render (characters, mask, logo) needs a fresh sync per frame
sc.render.fps, sc.render.fps_base = 60, 1.0
sc.frame_start, sc.frame_end = 1, int(sys.argv[sys.argv.index('--') + 2]) if len(sys.argv) > sys.argv.index('--') + 2 else 2600
# render-time budget (<= 120 s per 1080x1920 frame on a 4-core CPU): adaptive 8 samples with OIDN, short light paths
cy = sc.cycles
# measured on the delivered file (4-core CPU): 20 samples took 126-240 s/frame; 8 adaptive + OIDN is visually identical
# in full-res crops and takes 59-103 s (render check in README)
cy.samples = 8; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.1; cy.adaptive_min_samples = 6
cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 1; cy.transmission_bounces = 4; cy.transparent_max_bounces = 8
cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
# v005: de-dup only images whose PIXELS are identical (keyed on a pixel hash). The old name-based key merged different
# GLB textures that share a base name ("Image_0", "Image_1"): the ambulance and the clock got the clock's / the palm's maps.
import hashlib, numpy as np
def _pix_key(im):
    a = np.empty(im.size[0] * im.size[1] * im.channels, dtype=np.float32); im.pixels.foreach_get(a)
    return (tuple(im.size), im.channels, hashlib.md5(a.tobytes()).hexdigest())
first = {}; merged = []
for im in list(bpy.data.images):
    if im.size[0] == 0: continue
    k = _pix_key(im)
    if k in first:
        merged.append((im.name, first[k].name)); im.user_remap(first[k]); bpy.data.images.remove(im)
    else:
        first[k] = im
print("DEDUP merged (identical pixels only):", merged)
KEEP2K = ("young_caucasian_male_diffuse", "boy_suit", "mom_suit", "logo_white", "DaKrasFilms")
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
