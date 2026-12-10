"""FakeDrainRescue v004, step 12: film-specific look on top of pipeline/anim_look.py.

STYLE_ANIMATED.md: bright clean CG, not photoreal, not cartoon. anim_look.py already set
AgX Punchy, the sky-gradient backdrop for camera rays, saturation x1.25, softer bump,
roughness >= 0.35 and f-stop >= 5.6. Here the photo-scanned surfaces that still read
as a photograph get flattened toward clean, saturated colours:
  * coping/curbs (concrete scan): warm sand, texture kept at 25 %
  * drain walls/floor (brushed concrete scan): clean light slate, texture at 30 %
  * asphalt: smooth blue-grey, texture at 35 %
  * murky water (dirty state): saturated olive-teal, still opaque and "dirty" but clean CG
  * clean water: clear saturated teal
  * office walls: deep teal (colour direction: no grey or neutral walls)
  * displacement off on scanned ground (smooth surfaces, and faster to render)
Render settings follow PRODUCTION_RULES "fast to render".

blender -b in.blend --python 12_look.py -- out.blend
"""
import bpy, sys
out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
M = bpy.data.materials

def flatten(mat, rgb, keep):
    nt = M[mat].node_tree
    for n in nt.nodes:
        if n.type == "MIX" and n.data_type == "RGBA":
            n.blend_type = "MIX"
            n.inputs["Factor"].default_value = 1.0 - keep
            n.inputs["B"].default_value = (*rgb, 1)
        if n.type == "NORMAL_MAP":
            n.inputs["Strength"].default_value = min(n.inputs["Strength"].default_value, 0.25)
        if n.type == "DISPLACEMENT":
            for l in list(n.outputs[0].links): nt.links.remove(l)
        if n.type == "BSDF_PRINCIPLED" and n.inputs["Roughness"].is_linked:
            nt.links.remove(n.inputs["Roughness"].links[0]); n.inputs["Roughness"].default_value = 0.6

flatten("concrete", (0.80, 0.56, 0.38), 0.25)
flatten("brushed_concrete", (0.46, 0.52, 0.60), 0.30)
flatten("asphalt_02", (0.12, 0.14, 0.20), 0.35)

def principled(mat):
    return next(n for n in M[mat].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
p = principled("WaterMurky"); p.inputs["Base Color"].default_value = (0.13, 0.11, 0.025, 1)
p.inputs["Roughness"].default_value = 0.06; p.inputs["Specular IOR Level"].default_value = 0.45
for wm in ("WaterMurky", "WaterClean"):   # keep visible ripples on the water (anim_look softened them)
    for n in M[wm].node_tree.nodes:
        if n.type == "BUMP": n.inputs["Strength"].default_value = min(1.0, n.inputs["Strength"].default_value * 2.5)
p = principled("WaterClean"); p.inputs["Base Color"].default_value = (0.015, 0.16, 0.15, 1)
p.inputs["Roughness"].default_value = 0.08; p.inputs["Specular IOR Level"].default_value = 0.30

# ---- sky seen by the camera: elevation gradient (#4FC3F7 overhead to #E8F7FF at the
# horizon) with a few soft clouds fixed in the world (not stuck to the screen as a
# window-space gradient would be). Lighting still comes from the HDRI.
w = sc.world; nt = w.node_tree
mix = nt.nodes["anim_look_v1"]
sky_bg = mix.inputs[2].links[0].from_node
for n in [n for n in nt.nodes if n.type in ("TEX_COORD", "SEPARATE_XYZ", "VALTORGB")]:
    nt.nodes.remove(n)
tc = nt.nodes.new("ShaderNodeTexCoord")
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
ramp = nt.nodes.new("ShaderNodeValToRGB")
e = ramp.color_ramp.elements
e[0].position = 0.0; e[0].color = (0.50, 0.80, 1.0, 1)
e[1].position = 0.30; e[1].color = (0.05, 0.45, 0.95, 1)
noise = nt.nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 2.2; noise.inputs["Detail"].default_value = 3.0
noise.inputs["Roughness"].default_value = 0.45
cl = nt.nodes.new("ShaderNodeValToRGB")
c = cl.color_ramp.elements
c[0].position = 0.56; c[0].color = (0, 0, 0, 1); c[1].position = 0.70; c[1].color = (1, 1, 1, 1)
band = nt.nodes.new("ShaderNodeMapRange")       # clouds only between 4 and 40 deg up
band.inputs["From Min"].default_value = 0.05; band.inputs["From Max"].default_value = 0.20
mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
mixc = nt.nodes.new("ShaderNodeMix"); mixc.data_type = "RGBA"
mixc.inputs["B"].default_value = (1.0, 1.0, 1.0, 1)
L = nt.links.new
L(tc.outputs["Generated"], sep.inputs[0]); L(sep.outputs["Z"], ramp.inputs["Fac"])
L(tc.outputs["Generated"], noise.inputs["Vector"]); L(noise.outputs["Fac"], cl.inputs["Fac"])
L(sep.outputs["Z"], band.inputs["Value"])
L(cl.outputs["Color"], mul.inputs[0]); L(band.outputs["Result"], mul.inputs[1])
L(mul.outputs[0], mixc.inputs["Factor"]); L(ramp.outputs["Color"], mixc.inputs["A"])
L(mixc.outputs["Result"], sky_bg.inputs["Color"])
sky_bg.inputs["Strength"].default_value = 1.15
p = principled("OffWall"); p.inputs["Base Color"].default_value = (0.03, 0.36, 0.40, 1)
p = principled("PipeInside"); p.inputs["Base Color"].default_value = (0.36, 0.40, 0.46, 1)
p = principled("PipeRim"); p.inputs["Base Color"].default_value = (0.62, 0.66, 0.72, 1)

# ---- fast-to-render settings (PRODUCTION_RULES)
cy = sc.cycles
cy.samples = 24; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05   # 24 + OIDN: same look as 32/48 in side-by-side crops; the close-ups (S18-S20) took 121-131 s at 32 on 4 cores
cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"
cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3
cy.transmission_bounces = 6; cy.transparent_max_bounces = 12; cy.volume_bounces = 0
cy.caustics_reflective = False; cy.caustics_refractive = False
sc.render.use_persistent_data = True
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2
cy.texture_limit_render = "2048"
sc.render.use_motion_blur = False
print("LOOK done")
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
