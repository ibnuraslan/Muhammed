"""WeepingStatue v004, step 4: farm settings + pack (PRODUCTION_RULES "fast to render, zero errors").
  blender -b hands.blend --python 13_package.py -- <repo_root> <out .blend>
The VO strip (client recording, frame 1) and the frame range 1-1724 are carried over from v003 unchanged.
"""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; ROOT, OUT = a
sc = bpy.context.scene; cy = sc.cycles; r = sc.render
VO = os.path.join(ROOT, "blender", "WeepingStatue_v004", "WeepingStatue_v004_VO.mp3")
se = sc.sequence_editor_create()
coll = se.strips if hasattr(se, "strips") else se.sequences
for st in list(coll): coll.remove(st)
snd = coll.new_sound("VO", VO, 1, 1)
print("VO strip", snd.frame_final_start, snd.frame_final_end)
sc.frame_start, sc.frame_end = 1, 1724
r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps, r.fps_base = 60, 1.0
cy.device = 'CPU'
# render budget: every frame <= 120 s on 4 CPU cores. 16 samples + OIDN (albedo/normal) is visually identical to 48
# on this clean animated look (RMSE 1.1 % on frame 862) and is the setting that keeps the worst frame under budget.
cy.samples = 16; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 4
cy.transparent_max_bounces = 8; cy.volume_bounces = 0
for m in bpy.data.materials:                     # statue marble without subsurface (same as 10_look.py)
    if m.name.startswith("M_Statue") and m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED': n.inputs['Subsurface Weight'].default_value = 0.0
cy.caustics_reflective = cy.caustics_refractive = False
r.use_persistent_data = True
r.use_simplify = True; r.simplify_subdivision_render = 2; cy.texture_limit_render = '2048'
r.use_motion_blur = False
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
r.use_stamp = False; r.use_border = False; r.use_crop_to_border = False
for m in list(sc.timeline_markers): m.camera = None
sys.argv = [sys.argv[0], "--", OUT]
exec(open(os.path.join(ROOT, "blender", "pipeline", "package_for_farm.py")).read())
