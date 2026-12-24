import bpy   # preview-only speed settings (the packaged .blend keeps the final settings)
sc = bpy.context.scene; c = sc.cycles
sc.render.use_motion_blur = False
c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 3; c.transparent_max_bounces = 6
c.use_light_tree = True
