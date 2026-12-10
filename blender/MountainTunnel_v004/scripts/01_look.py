"""MountainTunnel v004, step 1: the animated look (STYLE_ANIMATED.md) and the fast-render settings.
blender -b --factory-startup ../MountainTunnel_v003/MountainTunnel_v003_60fps.blend --python 01_look.py -- out.blend

v003 already carries pipeline/anim_look.py on 35 materials, but it still reads grey and filmic: the world gradient was
both the visible sky and the only fill, and the sun was weak. This pass:
- world: camera rays see a clear cyan-to-near-white sky (#4FC3F7 -> #E8F7FF) with a few soft procedural clouds;
  lighting rays get a separate soft blue fill (shadows lifted, never black)
- sun: brighter and warmer, slightly softer shadows
- AgX Punchy, exposure +0.3
- landscape materials (rock, gorge floor, grass, hills, road, mud walls, thatch): cleaner, brighter, a little more
  saturated; bump / normal strength capped at 0.35 everywhere; roughness >= 0.35 on non-metal, non-glass surfaces
- render settings from PRODUCTION_RULES (bounces 6/3/3/6/8, caustics off, persistent data, 2048 px texture limit,
  OIDN with albedo+normal, adaptive 0.05, 48 samples)
It does not touch animation or geometry.
"""
import bpy, sys, colorsys

OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene

# ------------------------------------------------------------------ colour
vs = sc.view_settings
vs.view_transform = "AgX"
vs.look = "AgX - Punchy"
vs.exposure = 0.3
vs.gamma = 1.0

# ------------------------------------------------------------------ world: separate sky (camera) and fill (lighting)
def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)

w = sc.world
nt = w.node_tree
nt.nodes.clear()
N, L = nt.nodes.new, nt.links.new
out = N("ShaderNodeOutputWorld"); out.location = (900, 0)
tc = N("ShaderNodeTexCoord"); tc.location = (-1200, 0)
# elevation of the view ray: generated coords are the view direction for the world
sep = N("ShaderNodeSeparateXYZ"); sep.location = (-1000, 0)
L(tc.outputs["Generated"], sep.inputs[0])
# sky gradient: horizon near-white -> zenith cyan (Z 0 .. 0.55)
mr = N("ShaderNodeMapRange"); mr.location = (-800, 150)
mr.inputs["From Min"].default_value = -0.02; mr.inputs["From Max"].default_value = 0.55
L(sep.outputs["Z"], mr.inputs["Value"])
ramp = N("ShaderNodeValToRGB"); ramp.location = (-600, 150)
ramp.color_ramp.elements[0].color = srgb("#E8F7FF")
ramp.color_ramp.elements[1].color = srgb("#4FC3F7")
ramp.color_ramp.elements[1].position = 1.0
L(mr.outputs["Result"], ramp.inputs["Fac"])
# soft clouds: 3D noise on the view direction, only above the horizon
noise = N("ShaderNodeTexNoise"); noise.location = (-800, -200)
noise.noise_dimensions = "3D"
noise.inputs["Scale"].default_value = 2.2
noise.inputs["Detail"].default_value = 3.0
noise.inputs["Roughness"].default_value = 0.45
mp = N("ShaderNodeMapping"); mp.location = (-1000, -200)
mp.inputs["Scale"].default_value = (1.0, 1.0, 3.2)            # flattened, wide clouds
L(tc.outputs["Generated"], mp.inputs["Vector"]); L(mp.outputs[0], noise.inputs["Vector"])
cr = N("ShaderNodeValToRGB"); cr.location = (-600, -200)
cr.color_ramp.elements[0].position = 0.58; cr.color_ramp.elements[0].color = (0, 0, 0, 1)
cr.color_ramp.elements[1].position = 0.72; cr.color_ramp.elements[1].color = (1, 1, 1, 1)
L(noise.outputs["Fac"], cr.inputs["Fac"])
band = N("ShaderNodeMapRange"); band.location = (-600, -420)   # clouds fade in from 0.04 to 0.14 elevation
band.inputs["From Min"].default_value = 0.04; band.inputs["From Max"].default_value = 0.14
L(sep.outputs["Z"], band.inputs["Value"])
cm = N("ShaderNodeMath"); cm.operation = "MULTIPLY"; cm.location = (-400, -300)
L(cr.outputs["Color"], cm.inputs[0]); L(band.outputs["Result"], cm.inputs[1])
cm2 = N("ShaderNodeMath"); cm2.operation = "MULTIPLY"; cm2.location = (-250, -300)
cm2.inputs[1].default_value = 0.85
L(cm.outputs[0], cm2.inputs[0])
mixc = N("ShaderNodeMix"); mixc.data_type = "RGBA"; mixc.location = (-100, 100)
mixc.inputs["B"].default_value = (1.0, 1.0, 1.0, 1.0)
L(cm2.outputs[0], mixc.inputs["Factor"]); L(ramp.outputs["Color"], mixc.inputs["A"])
skyb = N("ShaderNodeBackground"); skyb.location = (150, 150)
skyb.inputs["Strength"].default_value = 1.0
L(mixc.outputs["Result"], skyb.inputs["Color"])
# lighting fill: soft even blue-white, lifts the shadows
fill = N("ShaderNodeBackground"); fill.location = (150, -100)
fill.inputs["Color"].default_value = (0.62, 0.78, 1.0, 1.0)
fill.inputs["Strength"].default_value = 1.15
lp = N("ShaderNodeLightPath"); lp.location = (150, 350)
mix = N("ShaderNodeMixShader"); mix.location = (600, 0); mix.name = "anim_look_v1"
L(lp.outputs["Is Camera Ray"], mix.inputs["Fac"])
L(fill.outputs[0], mix.inputs[1]); L(skyb.outputs[0], mix.inputs[2])
L(mix.outputs[0], out.inputs["Surface"])

# ------------------------------------------------------------------ sun
sun = bpy.data.objects["Sun"].data
sun.energy = 5.2
sun.color = (1.0, 0.94, 0.84)
sun.angle = 0.06            # ~3.4 deg: slightly softer shadow edges

# ------------------------------------------------------------------ materials
LAND = {"M_Rock": (1.12, 1.18), "M_RockCU": (1.12, 1.18), "M_GorgeFloor": (1.10, 1.12), "M_Grass": (1.15, 1.10),
        "M_Hills": (1.10, 1.15), "M_Asphalt": (1.0, 1.15), "M_MudWall": (1.08, 1.12), "M_Thatch": (1.08, 1.10),
        "M_HospWall": (1.0, 1.05)}            # name: (saturation, value)
log = []
for m in bpy.data.materials:
    if not m.node_tree:
        continue
    t = m.node_tree
    for n in t.nodes:
        if n.type in ("BUMP", "NORMAL_MAP") and not n.inputs["Strength"].is_linked:
            n.inputs["Strength"].default_value = min(n.inputs["Strength"].default_value, 0.35)
        if n.type == "BSDF_PRINCIPLED":
            metal = n.inputs["Metallic"].default_value if not n.inputs["Metallic"].is_linked else 0.5
            tr = n.inputs.get("Transmission Weight")
            glass = tr is not None and not tr.is_linked and tr.default_value > 0.5
            r = n.inputs["Roughness"]
            if metal < 0.5 and not glass and not r.is_linked and r.default_value < 0.35:
                r.default_value = 0.35
    if m.name in LAND:
        s, v = LAND[m.name]
        for n in list(t.nodes):
            if n.type != "BSDF_PRINCIPLED":
                continue
            bc = n.inputs["Base Color"]
            hs = t.nodes.new("ShaderNodeHueSaturation"); hs.name = "v004_clean"
            hs.inputs["Saturation"].default_value = s; hs.inputs["Value"].default_value = v
            hs.location = (n.location.x - 220, n.location.y - 150)
            if bc.is_linked:
                src = bc.links[0].from_socket
                t.links.new(src, hs.inputs["Color"])
            else:
                hs.inputs["Color"].default_value = bc.default_value
            t.links.new(hs.outputs["Color"], bc)
            log.append(m.name)

# ------------------------------------------------------------------ render settings (PRODUCTION_RULES: fast to render)
c = sc.cycles
c.samples = 48
c.use_adaptive_sampling = True
c.adaptive_threshold = 0.05
c.use_denoising = True
c.denoiser = "OPENIMAGEDENOISE"
c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 6
c.volume_bounces = 0; c.transparent_max_bounces = 12
c.caustics_reflective = False; c.caustics_refractive = False
c.texture_limit_render = "2048"
sc.render.use_persistent_data = True
sc.render.use_motion_blur = False
sc.render.use_simplify = True
sc.render.simplify_subdivision_render = 2
sc.render.simplify_child_particles_render = 1.0

print("LOOK_OK", sorted(set(log)))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
