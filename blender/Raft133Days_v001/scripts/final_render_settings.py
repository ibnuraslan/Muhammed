"""Final farm settings for C23 (measured to fit ~120 s/frame on a 4-core CPU at 1080x1920)."""
import bpy
sc=bpy.context.scene; cy=sc.cycles; r=sc.render
cy.samples=12; cy.use_adaptive_sampling=True; cy.adaptive_threshold=0.06; cy.adaptive_min_samples=6
cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'
cy.max_bounces=4; cy.diffuse_bounces=2; cy.glossy_bounces=2; cy.transmission_bounces=4; cy.transparent_max_bounces=8; cy.volume_bounces=0
cy.caustics_reflective=False; cy.caustics_refractive=False
cy.volume_step_rate=4.0; cy.volume_max_steps=64; cy.light_sampling_threshold=0.05
r.use_simplify=True; r.simplify_subdivision_render=1; cy.texture_limit_render='1024'
r.use_persistent_data=True; r.use_motion_blur=True; r.motion_blur_shutter=0.35
v=bpy.data.objects["UnderVolume"]; v.scale=(9,9,4); v.location=(0,-1.5,-2.0)
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
