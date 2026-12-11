"""Render budget: every frame <= 120 s on 4 CPU cores at 1080x1920.
The enclosed rock passage and gorge (1a, 10a-10c) took 172-181 s with 48 samples / 6 bounces. Shading is not the cost
(a grey clay override is as slow); the light paths are. These values cut the gorge frame to ~0.4x with no visible change
next to the 48-sample render (OIDN albedo+normal stays on).
Applied last, to the packed file:
blender -b --factory-startup MountainTunnel_v004_60fps.blend --python 07_render_budget.py"""
import bpy
c = bpy.context.scene.cycles
c.samples = 20
c.use_adaptive_sampling = True
c.adaptive_threshold = 0.06
c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 4, 2, 2, 4
print("BUDGET", c.samples, c.adaptive_threshold, c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces)
bpy.ops.wm.save_mainfile(compress=True, relative_remap=False)
