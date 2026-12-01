"""GoatOwner v010 stage C: farm package. blender -b B.blend --python 03_package.py -- <out.blend>
Packs every image and the VO, purges unused data, sets the render sheet (SETTINGS.md), saves compressed."""
import bpy, sys
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps, sc.render.fps_base = 60, 1.0
sc.frame_start, sc.frame_end = 1, 1793
sc.render.engine = 'CYCLES'
cy = sc.cycles
cy.device = 'CPU'; cy.use_adaptive_sampling = True; cy.samples = 24; cy.adaptive_min_samples = 8; cy.adaptive_threshold = 0.05
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 4; cy.transparent_max_bounces = 12
cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = True
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2; cy.texture_limit_render = '2048'
sc.render.use_motion_blur = False; sc.render.use_stamp = False
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.image_settings.color_depth = '8'
sc.render.filepath = "//render/GoatOwner_v010_####.png"
sc.camera = bpy.data.objects["CAM_Film"]
for t in list(bpy.data.texts): bpy.data.texts.remove(t)
# hidden helper collection (grass instances) stays: the particle systems use it
for _ in range(3): bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
KEEP = ("rescuer_tee", "DaKrasFilms")
for im in bpy.data.images:          # 1K textures (2K only for the logo print on the tee): keeps the .blend under 95 MB
    if im.source == 'FILE' and im.size[0] > 1024 and not any(k in im.name for k in KEEP):
        f = 1024.0 / max(im.size); im.scale(int(im.size[0] * f), int(im.size[1] * f))
        if im.packed_file: im.pack()
    if im.name.startswith("rescuer_tee") and im.size[0] > 2048:
        im.scale(2048, 2048)
for im in bpy.data.images:
    if im.source == 'FILE' and not im.packed_file:
        try: im.pack()
        except Exception as e: print("PACKFAIL", im.name, e)
for s in bpy.data.sounds:
    if not s.packed_file: s.pack()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("PACKAGE_OK", OUT)
