"""RaisedByDogs v001 stage C: pack everything into the delivered .blend (factory-startup safe).
blender -b b.blend --python 03_package.py -- <pkg_dir>"""
import bpy, sys, os, re
pkg = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
name = "RaisedByDogs_v003"
vo = os.path.join(pkg, name + "_VO.mp3")
se = sc.sequence_editor or sc.sequence_editor_create(); strips = se.strips if hasattr(se, "strips") else se.sequences
# the VO strip (channel 1, from frame 1) and the subtle synthesised SFX bed (channel 2), both packed
if not any(s_.type == 'SOUND' for s_ in strips):
    v = strips.new_sound("VO", vo, 1, 1)
    sfx = os.path.join(pkg, "review", "sfx_mix.wav")
    if os.path.exists(sfx): strips.new_sound("SFX", sfx, 2, 1)
for s_ in list(strips):
    if s_.type == 'SOUND' and s_.name == 'VO': s_.sound.filepath = vo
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
import json; sc.frame_start, sc.frame_end = 1, json.load(open(os.path.join(pkg, "beats.json")))["end"]
# render-time budget (<= 120 s per 1080x1920 frame on a 4-core CPU): adaptive 14 samples with OIDN, short light paths
cy = sc.cycles
cy.samples = 12; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.1; cy.adaptive_min_samples = 4
cy.max_bounces = 3; cy.diffuse_bounces = 2; cy.glossy_bounces = 1; cy.transmission_bounces = 3; cy.transparent_max_bounces = 6
cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
# de-dup only images whose PIXELS are identical (GLB imports reuse names such as "Image_0" for different textures)
import hashlib, numpy as np
first = {}; n_merged = 0
for im in list(bpy.data.images):
    if im.size[0] == 0 or im.type != 'IMAGE': continue
    a = np.empty(im.size[0] * im.size[1] * im.channels, dtype=np.float32); im.pixels.foreach_get(a)
    key = (tuple(im.size), im.channels, im.colorspace_settings.name, im.alpha_mode, hashlib.md5(a.tobytes()).hexdigest())
    if key in first:
        print("DEDUP", im.name, "->", first[key].name); im.user_remap(first[key]); bpy.data.images.remove(im); n_merged += 1
    else:
        first[key] = im
print("DEDUP_MERGED", n_merged)
KEEP2K = ("young_caucasian_female_diffuse", "casualsuit05", "DaKrasFilms", "Image_0")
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
