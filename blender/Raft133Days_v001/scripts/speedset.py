import bpy
sc=bpy.context.scene; cy=sc.cycles; r=sc.render
cy.samples=28; cy.adaptive_threshold=0.05; cy.adaptive_min_samples=8
r.simplify_subdivision_render=1; cy.texture_limit_render='1024'
cy.volume_step_rate=4.0; cy.volume_max_steps=64
cy.max_bounces=4; cy.diffuse_bounces=2; cy.glossy_bounces=2; cy.transmission_bounces=4; cy.transparent_max_bounces=8
cy.light_sampling_threshold=0.05
cy.use_auto_tile=True; cy.tile_size=1024
