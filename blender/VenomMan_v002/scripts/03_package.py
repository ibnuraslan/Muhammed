"""VenomMan v001 stage C: pack everything into the delivered .blend (factory-startup safe).
blender -b b.blend --python 03_package.py -- <pkg_dir>"""
import bpy, sys, os, re
def iter_fc(act):
    if hasattr(act, 'fcurves') and len(act.fcurves): return list(act.fcurves)
    out = []
    for l_ in getattr(act, 'layers', []):
        for st in l_.strips:
            for cb in st.channelbags: out += list(cb.fcurves)
    return out
pkg = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
name = "VenomMan_v002"
vo = os.path.join(pkg, name + "_VO.mp3")
se = sc.sequence_editor; strips = se.strips if hasattr(se, "strips") else se.sequences
for s_ in list(strips):
    if s_.type == 'SOUND': s_.sound.filepath = vo
# grip proxies and helper objects that never render
for o in list(bpy.data.objects):
    if o.name in ("VES_RBC", "VES_Venom", "VES_Antibody", "VES_AntibodyGold"): pass
for o in bpy.data.objects:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
sc.render.filepath = "//render/" + name + "_####.png"; sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps, sc.render.fps_base = 60, 1.0
import json
sc.frame_end = json.load(open(os.path.join(pkg, "beats.json")))["end"]; sc.frame_start = 1
# render-time budget (<= 120 s per 1080x1920 frame on a 4-core CPU): adaptive 14 samples with OIDN, short light paths
cy = sc.cycles
cy.samples = 14; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.08; cy.adaptive_min_samples = 4
cy.max_bounces = 3; cy.diffuse_bounces = 2; cy.glossy_bounces = 1; cy.transmission_bounces = 3; cy.transparent_max_bounces = 6
cy.use_denoising = True
# the blood-vessel shots (and their flashes) are the slowest frames: 10 samples there (no visible difference), 14 elsewhere
_sp = list(sc.get("VES_SPANS", []))
if _sp:
    sc.keyframe_insert("cycles.samples", frame=1)
    for _a, _b in zip(_sp[0::2], _sp[1::2]):
        for _f, _v in ((_a - 5, 10), (_b + 5, 14)):
            cy.samples = _v; sc.keyframe_insert("cycles.samples", frame=_f)
    for _fc in iter_fc(sc.animation_data.action):
        if _fc.data_path == "cycles.samples":
            for _k in _fc.keyframe_points: _k.interpolation = 'CONSTANT'
    cy.samples = 14; sc.frame_set(1)
    print("VES_SAMPLES", _sp)
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
first = {}
for im in list(bpy.data.images):
    key = re.sub(r"\.\d{3}$", "", im.name)
    if key in first and im.size[:] == first[key].size[:]:
        im.user_remap(first[key]); bpy.data.images.remove(im)
    else:
        first.setdefault(key, im)
KEEP2K = ("young_caucasian_male_diffuse", "man_tee_diffuse", "short02", "DaKrasFilms", "old_lightskinned")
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
