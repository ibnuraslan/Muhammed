"""PaperclipHouse_v004 look pass: the current STYLE_ANIMATED.md (bright clean CGI, deep rich colour, never plain).
blender -b in.blend --python 12_look.py -- out.blend

v003 read milky: pastel and neutral walls, a pale HDRI sky behind every exterior, blown snow and flat fill light.
This pass changes only surfaces, lights, the world and render settings (no animation, no geometry):
- Sets: deep saturated walls per set (kitchen teal with warm wood cabinets, classroom terracotta, garage party purple,
  studio saturated blue with magenta panels), warmer floors, white trims kept for separation.
- Sky: camera rays see a vivid cyan-to-light gradient sky with soft procedural clouds; lighting still comes from the HDRI.
- Snow and mountains: albedo down and a cool tint, so snow keeps detail instead of blowing out.
- Wardrobe: deeper, more saturated garments (the Director's grey suit becomes a deep teal); skin untouched.
- Light: less fill and top light, a little more key, a stronger sun and a weaker HDRI fill outside, for contrast.
- Render: AgX Punchy, Cycles adaptive 32 / 0.05 with fast GI (1 bounce), OIDN with albedo+normal, bounces 6/3/3/6/12, caustics off,
  persistent data, texture limit 2048, motion blur off.
"""
import bpy, sys, colorsys
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; MAT = bpy.data.materials

def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)

def principled(m):
    return next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m and m.use_nodes else None

def set_col(name, hexcol, rough=None):
    m = MAT.get(name); p = principled(m)
    if p is None: print("LOOK missing", name); return
    bc = p.inputs["Base Color"]
    if bc.is_linked: m.node_tree.links.remove(bc.links[0])
    bc.default_value = srgb(hexcol)
    if rough is not None: p.inputs["Roughness"].default_value = rough

def tint_tex(name, mult, sat=1.0):
    """multiply a textured base colour (keeps the texture detail)"""
    m = MAT.get(name); p = principled(m)
    if p is None or not p.inputs["Base Color"].is_linked: print("LOOK no tex", name); return
    nt = m.node_tree; src = p.inputs["Base Color"].links[0].from_socket
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    mix.inputs["Factor"].default_value = 1.0
    nt.links.new(src, mix.inputs[6]); mix.inputs[7].default_value = mult
    out = mix.outputs[2]
    if sat != 1.0:
        hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = sat
        nt.links.new(out, hs.inputs["Color"]); out = hs.outputs["Color"]
    nt.links.new(out, p.inputs["Base Color"])

# ---------------------------------------------------------------- sets
set_col("HomeWall", "#0F8F8A", 0.55)       # kitchen: deep teal
set_col("CounterCab", "#C8662A", 0.45)     # warm orange-wood cabinets
set_col("CounterTop", "#F4EBDD", 0.35)     # light warm top: hands and props read against it
set_col("OffWall", "#C4532B", 0.6)         # classroom: terracotta
set_col("Chalkboard", "#0F5A3A", 0.8)
set_col("GarWall", "#4A1A86", 0.65)        # garage party: deep purple
set_col("StuWall", "#1446C8", 0.6)         # studio: saturated blue
set_col("StuPanel", "#B0157A", 0.75)       # magenta acoustic panels
set_col("Ceiling", "#F3EEE6", 0.6)
set_col("TentBlue", "#0A64E0", 0.55)
set_col("SnowTrail", "#9DB8E8", 0.6)
set_col("Cardboard", "#C98A3C", 0.7)
for nm, mult, sat in (("HomeFloor", (1.0, 0.82, 0.62, 1), 1.3), ("OffFloor", (1.0, 0.85, 0.65, 1), 1.3),
                      ("GarFloor", (0.62, 0.45, 0.36, 1), 1.2), ("StuFloor", (0.95, 0.85, 0.75, 1), 1.2),
                      ("Snow", (0.60, 0.71, 0.92, 1), 1.0), ("Mountain", (0.56, 0.68, 0.95, 1), 1.2),
                      ("CampGrass", (0.85, 1.0, 0.55, 1), 1.35), ("Concrete", (0.95, 0.92, 0.88, 1), 1.0)):
    tint_tex(nm, mult, sat)

# ---------------------------------------------------------------- wardrobe: deeper, more saturated (skin untouched)
for m in MAT:
    if not m.use_nodes: continue
    if not any(k in m.name for k in ("suit", "shoes", "short", "long", "afro")): continue
    for n in m.node_tree.nodes:
        if n.type == 'HUE_SAT':
            s = n.inputs["Saturation"].default_value
            n.inputs["Saturation"].default_value = 1.45 if s > 0.5 else 1.0
            n.inputs["Value"].default_value = 0.92
def tint_garment(name, rgb):
    """garments whose Hue/Sat node had desaturated them to grey get real colour; others get a deepening tint"""
    m = MAT.get(name)
    if m is None: print("LOOK missing", name); return
    for n in m.node_tree.nodes:
        if n.type == 'HUE_SAT' and n.inputs["Saturation"].default_value < 0.5:
            n.inputs["Saturation"].default_value = 1.0
    p = principled(m); nt = m.node_tree
    if p and p.inputs["Base Color"].is_linked:
        src = p.inputs["Base Color"].links[0].from_socket
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs["Factor"].default_value = 1.0
        nt.links.new(src, mix.inputs[6]); mix.inputs[7].default_value = rgb + (1,)
        nt.links.new(mix.outputs[2], p.inputs["Base Color"])
tint_garment("Clerk.male_elegantsuit01.002", (0.12, 0.55, 0.62))     # Director: deep teal suit
tint_garment("Hero.male_casualsuit02.001", (0.80, 0.55, 1.0))        # hero: deeper purple top (same colour family all film)
for m in MAT:                                                         # Exec (Judge.*): grey suit -> deep burgundy
    if m.name.startswith("Judge.male_elegantsuit01"): tint_garment(m.name, (0.70, 0.16, 0.22))

# ---------------------------------------------------------------- world: vivid gradient sky + soft clouds for camera rays
w = sc.world; nt = w.node_tree
for n in list(nt.nodes):
    if n.name.startswith("SKY4_"): nt.nodes.remove(n)
out = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD')
bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
bg.inputs["Strength"].default_value = 1.15                 # HDRI fill (lighting only), down from 1.6 for contrast
def N(t, name):
    n = nt.nodes.new(t); n.name = "SKY4_" + name; return n
tc = N("ShaderNodeTexCoord", "tc"); sep = N("ShaderNodeSeparateXYZ", "sep")
nt.links.new(tc.outputs["Generated"], sep.inputs[0])
ramp = N("ShaderNodeValToRGB", "ramp"); cr = ramp.color_ramp
cr.elements[0].position = 0.0; cr.elements[0].color = srgb("#D9F1FF")
cr.elements[1].position = 0.55; cr.elements[1].color = srgb("#1E9BEA")
e = cr.elements.new(0.18); e.color = srgb("#7CCBF7")
mr = N("ShaderNodeMapRange", "mr"); mr.inputs["From Min"].default_value = -0.05; mr.inputs["From Max"].default_value = 0.9
nt.links.new(sep.outputs["Z"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
# clouds: noise on the sky dome projected to a plane (dir / (z + 0.12)), faded toward the horizon
add = N("ShaderNodeMath", "add"); add.operation = 'ADD'; add.inputs[1].default_value = 0.12
nt.links.new(sep.outputs["Z"], add.inputs[0])
vdiv = N("ShaderNodeVectorMath", "vdiv"); vdiv.operation = 'DIVIDE'
nt.links.new(tc.outputs["Generated"], vdiv.inputs[0])
comb = N("ShaderNodeCombineXYZ", "comb")
for ax in ("X", "Y", "Z"): nt.links.new(add.outputs[0], comb.inputs[ax])
nt.links.new(comb.outputs[0], vdiv.inputs[1])
noise = N("ShaderNodeTexNoise", "noise"); noise.inputs["Scale"].default_value = 1.6; noise.inputs["Detail"].default_value = 5.0
noise.inputs["Roughness"].default_value = 0.55
nt.links.new(vdiv.outputs[0], noise.inputs["Vector"])
cl = N("ShaderNodeValToRGB", "cloudramp"); cl.color_ramp.elements[0].position = 0.56; cl.color_ramp.elements[1].position = 0.74
cl.color_ramp.elements[0].color = (0, 0, 0, 1); cl.color_ramp.elements[1].color = (1, 1, 1, 1)
nt.links.new(noise.outputs["Fac"], cl.inputs["Fac"])
hz = N("ShaderNodeMapRange", "hz"); hz.inputs["From Min"].default_value = 0.03; hz.inputs["From Max"].default_value = 0.25
nt.links.new(sep.outputs["Z"], hz.inputs["Value"])
cm = N("ShaderNodeMath", "cm"); cm.operation = 'MULTIPLY'
nt.links.new(cl.outputs["Color"], cm.inputs[0]); nt.links.new(hz.outputs["Result"], cm.inputs[1])
cm2 = N("ShaderNodeMath", "cm2"); cm2.operation = 'MULTIPLY'; cm2.inputs[1].default_value = 0.85
nt.links.new(cm.outputs[0], cm2.inputs[0])
mixc = N("ShaderNodeMix", "mixc"); mixc.data_type = 'RGBA'
nt.links.new(cm2.outputs[0], mixc.inputs["Factor"]); nt.links.new(ramp.outputs["Color"], mixc.inputs[6])
mixc.inputs[7].default_value = (1.0, 1.0, 1.0, 1)
skyb = N("ShaderNodeBackground", "skybg"); skyb.inputs["Strength"].default_value = 1.0
nt.links.new(mixc.outputs[2], skyb.inputs["Color"])
lp = N("ShaderNodeLightPath", "lp"); ms = N("ShaderNodeMixShader", "mix")
nt.links.new(lp.outputs["Is Camera Ray"], ms.inputs["Fac"])
nt.links.new(bg.outputs[0], ms.inputs[1]); nt.links.new(skyb.outputs[0], ms.inputs[2])
nt.links.new(ms.outputs[0], out.inputs["Surface"])

# ---------------------------------------------------------------- lights
for o in bpy.data.objects:
    if o.type != 'LIGHT': continue
    L = o.data
    if o.name.endswith("_Fill"): L.energy *= 0.55
    elif "_Top" in o.name: L.energy *= 0.70
    elif "_Key" in o.name: L.energy *= 1.15
    elif L.type == 'SUN': L.energy = 5.0; L.angle = 0.035

# ---------------------------------------------------------------- render settings (fast and clean, PRODUCTION_RULES)
vs = sc.view_settings; vs.view_transform = 'AgX'; vs.look = 'AgX - Punchy'; vs.exposure = 0.0
c = sc.cycles
c.samples = 32; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.05; c.adaptive_min_samples = 0
# Fast GI approximation (1 bounce, then AO): needed for the hard limit of 120 s per 1080x1920 frame on 4 CPU cores.
# Measured on f656 at 50 %: 64 spp 60.8 s -> 32 spp 32.9 s -> 32 spp + fast GI 21.8 s, no visible change in the look.
c.use_fast_gi = True; c.ao_bounces = 1; c.ao_bounces_render = 1
c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
c.denoising_prefilter = 'ACCURATE'
c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 6
c.transparent_max_bounces = 12; c.volume_bounces = 0
c.caustics_reflective = False; c.caustics_refractive = False; c.blur_glossy = 1.0
c.texture_limit_render = '2048'; c.device = 'CPU'
sc.render.use_persistent_data = True; sc.render.use_motion_blur = False
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2; sc.render.simplify_child_particles_render = 0.5
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("LOOK saved", OUT)
