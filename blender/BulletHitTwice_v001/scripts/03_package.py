"""BulletHitTwice v001 stage C: pack everything into the delivered .blend (factory-startup safe).
blender -b b.blend --python 03_package.py -- <pkg_dir>"""
import bpy, sys, os, re
pkg = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
name = "BulletHitTwice_v001"
vo = os.path.join(pkg, name + "_VO.mp3")
se = sc.sequence_editor
if se:
    strips = se.strips if hasattr(se, "strips") else se.sequences
    for s_ in list(strips):
        if s_.type == 'SOUND': s_.sound.filepath = vo
# empty image-texture nodes (the MPFB fedora's unused displacement map) log "Image file does not exist" on the farm
for m in bpy.data.materials:
    if m.node_tree:
        for n in [n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image is None]:
            print("DROP empty image node", m.name, n.name); m.node_tree.nodes.remove(n)
# grip proxies and helper objects that never render
for o in list(bpy.data.objects):
    if o.name.startswith(("GP_", "AxeGripProxy", "FenceSrc", "SnapCam")) or o.name.startswith("ShockRing"): bpy.data.objects.remove(o, do_unlink=True)
for o in bpy.data.objects:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
sc.render.filepath = "//render/" + name + "_####.png"; sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps, sc.render.fps_base = 60, 1.0
import json
B_ = json.loads(sc["B"]); sc.frame_start, sc.frame_end = 1, B_["end"]
# render-time budget (<= 120 s per 1080x1920 frame on a 4-core CPU): adaptive 9 samples with OIDN (blast frames: 131 s at 14 and 127 s at 11 for f1340, 107 s at 9; no visible difference), short light paths
cy = sc.cycles
cy.samples = 9; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.08; cy.adaptive_min_samples = 4
cy.max_bounces = 3; cy.diffuse_bounces = 2; cy.glossy_bounces = 1; cy.transmission_bounces = 3; cy.transparent_max_bounces = 12
cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
first = {}
for im in list(bpy.data.images):
    key = re.sub(r"\.\d{3}$", "", im.name)
    if key in first and im.size[:] == first[key].size[:]:
        im.user_remap(first[key]); bpy.data.images.remove(im)
    else:
        first.setdefault(key, im)
KEEP2K = ("young_caucasian_male_diffuse", "short02", "DaKrasFilms", "news_1905", "Image_0")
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
