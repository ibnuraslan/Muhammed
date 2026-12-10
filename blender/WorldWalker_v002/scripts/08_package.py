"""WorldWalker v001 stage C: pack everything into the delivered .blend (factory-startup safe). Based on the approved
EscapeArtist v011 03_package.py.   blender -b anim.blend --python 08_package.py -- <pkg_dir>"""
import bpy, sys, os, re, json
pkg = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
name = os.path.basename(os.path.normpath(pkg))   # v002: named after the version folder
bj = json.load(open(os.path.join(pkg, "beats.json")))
vo = os.path.join(pkg, name + "_VO.mp3")
se = sc.sequence_editor; strips = se.strips if hasattr(se, "strips") else se.sequences
for s_ in list(strips):
    if s_.type == 'SOUND': s_.sound.filepath = vo
# source objects that never render (their meshes are shared by the placed copies)
for n in ("Rucksack_src", "Palm_src", "Plant1_src", "Plant2_src", "Fern_src", "SwimWake"):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)
for o in bpy.data.objects:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
r = sc.render
r.filepath = "//render/" + name + "_####.png"; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps, r.fps_base = 60, 1.0
sc.frame_start, sc.frame_end = 1, bj["frame_end"]
r.use_stamp = False
cy = sc.cycles
cy.samples = 20; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.06; cy.adaptive_min_samples = 4
cy.max_bounces = 6; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 6; cy.transparent_max_bounces = 12
cy.caustics_reflective = False; cy.caustics_refractive = False
cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
r.use_persistent_data = True
r.use_simplify = True; r.simplify_subdivision_render = 2; r.simplify_child_particles_render = 1.0
try: cy.texture_limit_render = '2048'
except Exception: pass
# v002: de-dup ONLY images whose pixels are identical (the v001 name-based de-dup merged different GLB "Image_N" textures)
import hashlib, numpy as np
def pix_key(im):
    n = im.size[0] * im.size[1] * im.channels
    if n == 0: return None
    a = np.empty(n, dtype=np.float32); im.pixels.foreach_get(a)
    return (tuple(im.size), im.channels, hashlib.md5(np.round(a * 255).astype(np.uint8).tobytes()).hexdigest())
first = {}
for im in list(bpy.data.images):
    try: k = pix_key(im)
    except Exception: k = None
    if k is None: continue
    if k in first:
        print("DEDUP identical", im.name, "->", first[k].name); im.user_remap(first[k]); bpy.data.images.remove(im)
    else:
        first[k] = im
KEEP2K = ("caucasian_male_diffuse", "african_male_diffuse", "asian_male_diffuse", "female_diffuse", "suit_diffuse", "DaKrasFilms", "earth")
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
for t in list(bpy.data.texts): bpy.data.texts.remove(t)
out = os.path.join(pkg, name + "_60fps.blend")
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, relative_remap=True)
print("PACKED", out, round(os.path.getsize(out) / 1e6, 1), "MB", "frames", sc.frame_start, sc.frame_end)
