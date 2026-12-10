"""JungleSoldier v001 stage D: pack everything into the delivered .blend (factory-startup safe).
blender -b c.blend --python 03_package.py -- <pkg_dir> [vo.mp3]"""
import bpy, sys, os, re
a = sys.argv[sys.argv.index("--") + 1:]
pkg = a[0]; vo = a[1] if len(a) > 1 else None
sc = bpy.context.scene
name = "JungleSoldier_v001"
if vo:
    if not sc.sequence_editor: sc.sequence_editor_create()
    se = sc.sequence_editor; strips = se.strips if hasattr(se, "strips") else se.sequences
    for s_ in list(strips): strips.remove(s_)
    st = strips.new_sound("VO", vo, 1, 1); st.sound.pack() if hasattr(st.sound, "pack") else None
for o in bpy.data.objects:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
sc.render.filepath = "//render/" + name + "_####.png"; sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps, sc.render.fps_base = 60, 1.0
cy = sc.cycles
# render budget: <= 120 s/frame on a 4-core CPU (render check): 12 adaptive samples + OIDN, short light paths, no volume
cy.samples = 12; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.08; cy.adaptive_min_samples = 4
cy.max_bounces = 3; cy.diffuse_bounces = 1; cy.glossy_bounces = 1; cy.transmission_bounces = 2; cy.transparent_max_bounces = 8
vol = bpy.data.objects.get("ShaftVolume")
if vol: vol.hide_render = True; vol.hide_viewport = True
cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
# (no name-based image de-duplication: different models ship different textures under the same names)
KEEP2K = ("young_lightskinned", "soldier_uniform", "commander_uniform", "crate_logo", "old_lightskinned")
for im in bpy.data.images:
    if im.size[0] == 0: continue
    big = max(im.size)
    tgt = min(big, 2048) if any(k in im.name for k in KEEP2K) else min(big, 1024)
    if big > tgt:
        im.scale(int(im.size[0] * tgt / big), int(im.size[1] * tgt / big)); print("SHRUNK", im.name, tgt)
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.ops.file.pack_all()
for snd in bpy.data.sounds:
    if not snd.packed_file: snd.pack()
out = os.path.join(pkg, name + "_60fps.blend")
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, relative_remap=True)
print("PACKED", out, os.path.getsize(out) // 1e6, "MB", "frames", sc.frame_start, sc.frame_end)
