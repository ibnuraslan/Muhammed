# ---- stage 4: look, render settings, save
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.15
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100; r.fps = 60
sc.frame_start, sc.frame_end = 1, FEND
cy = sc.cycles; cy.samples = 64; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.04; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 12; cy.caustics_reflective = False; cy.caustics_refractive = False
r.use_persistent_data = True; r.use_motion_blur = False; r.use_simplify = True; cy.texture_limit_render = '2048'
r.image_settings.file_format = 'PNG'; r.filepath = '//render/FIC005_'
# saturation lift on hero surfaces is in the materials; keep the hall walls deep teal (colour rule)
for o in OB:
    if o.type == 'MESH' and o.name.startswith('Shard'): o.visible_shadow = False
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SAVED', OUT)
