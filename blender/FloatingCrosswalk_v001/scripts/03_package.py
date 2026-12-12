"""FloatingCrosswalk v001 stage D: pack everything into the delivered .blend (factory-startup safe).
blender -b b.blend --python 03_package.py -- <pkg_dir>"""
import bpy, sys, os, re
pkg = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
name = "FloatingCrosswalk_v001"
vo = os.path.join(pkg, name + "_VO.mp3")
se = sc.sequence_editor or sc.sequence_editor_create(); strips = se.strips if hasattr(se, "strips") else se.sequences
for s_ in list(strips): strips.remove(s_)
snd = strips.new_sound("VO", vo, 1, 1)
# grip proxies and helper objects that never render
# instancing prototypes parked under the ground: collect the whole hierarchy FIRST. Removing the parent first
# un-parents its children, which then no longer match and drop to the world origin (a full tree on crosswalk B).
PROTO = ("TREE", "LAMP", "PEDLIGHT")
doomed = [o for o in bpy.data.objects if o.name in PROTO]
doomed += [c for p in list(doomed) for c in p.children_recursive]
for o in doomed:
    bpy.data.objects.remove(o, do_unlink=True)
left = [o.name for o in bpy.data.objects if o.parent is None and o.type == 'MESH' and o.matrix_world.translation.length < 1e-4
        and o.name.startswith(("TREE_", "LAMP_", "PEDLIGHT_"))]
print("PROTO removed", len(doomed), "stray at origin", len(left), flush=True)
assert not left, left
for o in bpy.data.objects:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
sc.render.filepath = "//render/" + name + "_####.png"; sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps, sc.render.fps_base = 60, 1.0
sc.frame_start, sc.frame_end = 1, 2146
# render-time budget (<= 120 s per 1080x1920 frame on a 4-core CPU): adaptive 10 samples with OIDN, short light paths
cy = sc.cycles
cy.samples = 10; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.1; cy.adaptive_min_samples = 4
cy.max_bounces = 3; cy.diffuse_bounces = 2; cy.glossy_bounces = 1; cy.transmission_bounces = 3; cy.transparent_max_bounces = 8
cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
# de-duplicate images only when their PIXELS are identical (never by name: GLB textures such as Image_0 /
# Image_0.001 are different pictures; the director's C18 note: a name de-dup swapped textures in the package)
import hashlib
first = {}
for im in list(bpy.data.images):
    if im.size[0] == 0 or im.type != 'IMAGE': continue
    try:
        px = im.pixels[:]
    except Exception:
        continue
    key = (tuple(im.size), hashlib.sha1(memoryview(bytearray(__import__("array").array("f", px).tobytes()))).hexdigest())
    if key in first:
        im.user_remap(first[key]); bpy.data.images.remove(im)
    else:
        first[key] = im
KEEP2K = ("DaKrasFilms", "skinned_male_diffuse")
for im in bpy.data.images:
    if im.size[0] == 0: continue
    big = max(im.size)
    tgt = min(big, 2048) if any(k in im.name for k in KEEP2K) else min(big, 1024)
    if big > tgt:
        im.scale(int(im.size[0] * tgt / big), int(im.size[1] * tgt / big)); im.pack(); print("SHRUNK", im.name, tgt)
# shrunk float images re-pack as raw float (8 MB for the 1k sky): store them as Radiance HDR instead
import tempfile
for im in list(bpy.data.images):
    if im.is_float and im.packed_file and im.filepath.lower().endswith(".hdr"):
        tmp = os.path.join(tempfile.mkdtemp(), bpy.path.clean_name(im.name) + ".hdr")
        im.file_format = "HDR"; im.save(filepath=tmp)
        nw = bpy.data.images.load(tmp); nw.colorspace_settings.name = im.colorspace_settings.name; nw.pack()
        nm = im.name; im.user_remap(nw); bpy.data.images.remove(im); nw.name = nm
        print("HDR_REPACK", nm, nw.packed_file.size // 1024, "KB")
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.ops.file.pack_all()
for snd in bpy.data.sounds:
    if not snd.packed_file: snd.pack()
out = os.path.join(pkg, name + "_60fps.blend")
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, relative_remap=True)
print("PACKED", out, os.path.getsize(out) // 1e6, "MB")
