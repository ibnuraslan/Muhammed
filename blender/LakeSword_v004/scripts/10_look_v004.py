"""LakeSword v004: animated-CGI look pass (blender/STYLE_ANIMATED.md) on top of the v003 animation.

blender -b LakeSword_v003_60fps.blend --python 10_look_v004.py -- out.blend

v003 already carried pipeline/anim_look.py (AgX Punchy, sat x1.25, bump x0.35). It still read as a
photo because of the scanned sand/grass ground, the clear-glass water, the grey-white museum and the
grey/beige wardrobe. This pass:
  - ground: the scanned sand and grass are mostly replaced by clean, saturated flat colour (the scan
    texture only adds a little variation), normal maps nearly off
  - water: clear turquoise, a soft ripple bump
  - sky: the HDRI clouds stay (outdoor beats get a blue sky with a few soft clouds), its blue saturated
  - sun: softer and warmer, higher fill from the sky
  - museum: saturated teal walls behind the red logo banner, warm honey floor, royal-blue felt
  - wardrobe: solid saturated colours (dad orange shirt, warrior green/brown kept but cleaner)
  - skin and props: bump down (no pores or grit), sword crust cleaner green-brown
  - trees and grass clumps: needles and blades saturated, bark bump down
  - render: the fast-render rules of PRODUCTION_RULES.md
It changes no animation and no geometry.
"""
import bpy, sys, colorsys

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else None
sc = bpy.context.scene
log = []


def lin(hexstr):
    """sRGB hex to linear RGBA."""
    h = hexstr.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)


def principled(m):
    return [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"]


# ---------------------------------------------------------------- ground (lake shore + camp shore)
SAND = lin("#E2B65E")   # warm golden sand
GRASS = lin("#5A9E3A")  # fresh green (not neon)
for mn in ("M_LakeShore", "M_CampShore"):
    m = bpy.data.materials[mn]
    nt = m.node_tree
    for hs_name, flat in (("Hue/Saturation/Value", SAND), ("Hue/Saturation/Value.001", GRASS)):
        hs = nt.nodes[hs_name]
        src = hs.inputs["Color"].links[0].from_socket
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MIX"
        mix.inputs["Factor"].default_value = 0.72     # 72 % flat colour, 28 % scan variation
        mix.inputs["B"].default_value = flat
        nt.links.new(src, mix.inputs["A"])
        nt.links.new(mix.outputs["Result"], hs.inputs["Color"])
        hs.inputs["Saturation"].default_value = 1.15
        hs.inputs["Value"].default_value = 1.05
    for n in nt.nodes:
        if n.type == "NORMAL_MAP":
            n.inputs["Strength"].default_value = 0.12
    # shallow-water colour: the bed below the waterline (z=0) shifts to a pale cream, then to turquoise with depth,
    # so the clear water reads blue-green instead of an olive sheet over golden sand (no volumes: fast)
    outn = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    mixsh = outn.inputs["Surface"].links[0].from_node
    tc = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Position"], sep.inputs[0])
    dep = nt.nodes.new("ShaderNodeMapRange"); dep.inputs["From Min"].default_value = 0.0; dep.inputs["From Max"].default_value = -0.55
    nt.links.new(sep.outputs["Z"], dep.inputs["Value"])
    wet = nt.nodes.new("ShaderNodeMapRange"); wet.inputs["From Min"].default_value = 0.02; wet.inputs["From Max"].default_value = -0.03
    nt.links.new(sep.outputs["Z"], wet.inputs["Value"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = lin("#EADDB8"); ramp.color_ramp.elements[1].color = lin("#3FBFC9")
    nt.links.new(dep.outputs["Result"], ramp.inputs["Fac"])
    bedp = nt.nodes.new("ShaderNodeBsdfPrincipled"); bedp.inputs["Roughness"].default_value = 0.6
    nt.links.new(ramp.outputs["Color"], bedp.inputs["Base Color"])
    mix2 = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(wet.outputs["Result"], mix2.inputs["Fac"])
    nt.links.new(mixsh.outputs[0], mix2.inputs[1]); nt.links.new(bedp.outputs[0], mix2.inputs[2])
    nt.links.new(mix2.outputs[0], outn.inputs["Surface"])
    # roughness: clean matte, no wet speckles
    for p in principled(m):
        if p.inputs["Roughness"].is_linked:
            nt.links.remove(p.inputs["Roughness"].links[0])
        p.inputs["Roughness"].default_value = 0.7
log.append("ground: flat clean sand/grass")

# ---------------------------------------------------------------- water
for mn in ("M_Lake_Water", "M_Camp_Water"):
    m = bpy.data.materials[mn]
    p = principled(m)[0]
    p.inputs["Base Color"].default_value = lin("#8FE6F2")   # light cyan tint through the surface
    p.inputs["Roughness"].default_value = 0.04
    for n in m.node_tree.nodes:
        if n.type == "BUMP":
            n.inputs["Strength"].default_value = 0.05
log.append("water: turquoise")

# ---------------------------------------------------------------- world sky: saturate the blue, keep the clouds
w = sc.world
nt = w.node_tree
env = next(n for n in nt.nodes if n.type == "TEX_ENVIRONMENT")
bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
if not any(n.type == "HUE_SAT" for n in nt.nodes):
    hs = nt.nodes.new("ShaderNodeHueSaturation")
    hs.inputs["Saturation"].default_value = 1.45
    hs.inputs["Value"].default_value = 1.0
    nt.links.new(env.outputs["Color"], hs.inputs["Color"])
    nt.links.new(hs.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value *= 1.15
log.append(f"world: sky sat 1.45, strength {bg.inputs['Strength'].default_value:.2f}")

# ---------------------------------------------------------------- sun: softer shadows, a touch warm
sun = bpy.data.objects["Sun"].data
sun.angle = max(sun.angle, 0.12)          # about 7 degrees: soft, readable shadow edges
sun.color = (1.0, 0.96, 0.88)
log.append(f"sun: angle {sun.angle:.2f}, energy {sun.energy:.2f}")

# ---------------------------------------------------------------- museum
bpy.data.materials["M_WallPaint"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = lin("#2BA6A8")
bpy.data.materials["M_WallPaint"].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.75
bpy.data.materials["M_Felt"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = lin("#1F3FA8")
bpy.data.materials["M_Banner"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = lin("#D3202A")
for mn in ("M_Ceil", "M_Skirt"):
    m = bpy.data.materials.get(mn)
    if m:
        for p in principled(m):
            if not p.inputs["Base Color"].is_linked:
                p.inputs["Base Color"].default_value = lin("#F4F1E8")
fl = bpy.data.materials["M_wood_floor"].node_tree.nodes["Hue/Saturation/Value"]
fl.inputs["Saturation"].default_value = 1.35
fl.inputs["Value"].default_value = 1.25
for L in ("MusArea", "MusArea.001", "MusArea.002"):
    bpy.data.objects[L].data.energy *= 0.85      # ExpF's fair skin bleached at x1.1
log.append("museum: teal walls, royal-blue felt, honey floor")

# ---------------------------------------------------------------- wardrobe: solid saturated colours
def set_mix_colours(mn, a=None, b=None, node="Mix"):
    m = bpy.data.materials.get(mn)
    if not m:
        return
    n = m.node_tree.nodes.get(node)
    if n is None:
        return
    if a:
        n.inputs[6].default_value = lin(a)
    if b:
        n.inputs[7].default_value = lin(b)

set_mix_colours("Dad.male_casualsuit03", a="#1C2E66", b="#E8772A")        # navy trousers, orange shirt
set_mix_colours("Girl.female_casualsuit01", a="#1E3F8C", b="#E040A8", node="Mix.001")  # denim blue, magenta top
set_mix_colours("Warrior.male_casualsuit01", a="#6B4426", b="#3E8A3A")    # brown trousers, green tunic
set_mix_colours("Comp.male_casualsuit05", a="#6B4A2A", b="#3D6FB0")
for mn in ("ExpF.female_elegantsuit01", "ExpM.male_elegantsuit01", "Dad.short01", "ExpM.short01",
           "Warrior.short04", "Girl.shoes03", "Dad.shoes01", "ExpF.shoes02", "ExpM.shoes04", "Warrior.shoes04"):
    m = bpy.data.materials.get(mn)
    if not m:
        continue
    for n in m.node_tree.nodes:
        if n.type == "HUE_SAT":
            n.inputs["Saturation"].default_value = max(n.inputs["Saturation"].default_value, 1.35)
log.append("wardrobe: saturated solid colours")

# ---------------------------------------------------------------- skin: smooth, no pores
for g in bpy.data.node_groups:
    if g.name.endswith(".body"):
        for n in g.nodes:
            if n.type == "BUMP":
                n.inputs["Strength"].default_value = min(n.inputs["Strength"].default_value, 0.08)
            elif n.type == "NORMAL_MAP":
                n.inputs["Strength"].default_value = min(n.inputs["Strength"].default_value, 0.15)
log.append("skin: bump <= 0.08, normal <= 0.15")

# ---------------------------------------------------------------- sword and sheath: clean stylised crust
r = bpy.data.materials["M_SwordRust"].node_tree
r.nodes["Bump"].inputs["Strength"].default_value = 0.22
ramp = r.nodes["Color Ramp"].color_ramp
cols = [lin("#5E7A3A"), lin("#8A6A33"), lin("#A9653A")]  # moss green, olive brown, rust orange
for i, e in enumerate(ramp.elements):
    e.color = cols[min(i, len(cols) - 1)]
r.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.6
for mn in ("M_SheathCrust", "M_SheathMorph", "M_SheathLeather"):
    m = bpy.data.materials[mn]
    m.node_tree.nodes["Bump"].inputs["Strength"].default_value = 0.25
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.55
steel = bpy.data.materials["M_SwordSteel"].node_tree.nodes["Principled BSDF"]
steel.inputs["Roughness"].default_value = 0.35
log.append("sword: clean crust, low bump")

# ---------------------------------------------------------------- vegetation, rocks, props
VEG = ("pine_tree_01", "fir_tree_01", "fern_02", "grass_medium_01", "rock_moss_set_01", "tree_stump_01",
       "dry_branches_medium_01", "stone_fire_pit", "wooden_crate_01", "WoodenTable_01", "M_wood_floor.00")
for m in bpy.data.materials:
    if not m.use_nodes or not any(m.name.startswith(v) for v in VEG):
        continue
    for n in m.node_tree.nodes:
        if n.type == "HUE_SAT":
            n.inputs["Saturation"].default_value = max(n.inputs["Saturation"].default_value, 1.4)
        elif n.type in ("NORMAL_MAP", "BUMP"):
            n.inputs["Strength"].default_value = min(n.inputs["Strength"].default_value, 0.25)
for g in bpy.data.node_groups:
    if g.name.startswith("grass_medium_01"):
        for n in g.nodes:
            if n.type == "HUE_SAT":
                n.inputs["Saturation"].default_value = max(n.inputs["Saturation"].default_value, 1.4)
            elif n.type == "NORMAL_MAP":
                n.inputs["Strength"].default_value = min(n.inputs["Strength"].default_value, 0.25)
log.append("vegetation: saturated, low bump")

# ---------------------------------------------------------------- colour management
vs = sc.view_settings
vs.view_transform = "AgX"
vs.look = "AgX - Punchy"
vs.exposure = 0.1
log.append("view: AgX Punchy, exposure +0.1")

# ---------------------------------------------------------------- fast-render settings (PRODUCTION_RULES.md)
c = sc.cycles
c.samples = 48
c.use_adaptive_sampling = True
c.adaptive_threshold = 0.05
c.use_denoising = True
c.denoiser = "OPENIMAGEDENOISE"
c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
c.max_bounces = 6
c.diffuse_bounces = 3
c.glossy_bounces = 3
c.transmission_bounces = 6
c.transparent_max_bounces = 12
c.caustics_reflective = False
c.caustics_refractive = False
c.texture_limit_render = "2048"
sc.render.use_persistent_data = True
sc.render.use_motion_blur = False
for cam in bpy.data.cameras:
    if cam.dof.use_dof and cam.dof.aperture_fstop < 8:
        cam.dof.aperture_fstop = 8
log.append("render: 48 spp adaptive 0.05, OIDN albedo+normal, bounces 6/3/3/6/12, persistent data")

sc["look_v004"] = "STYLE_ANIMATED v004"
print("\n".join("[look_v004] " + s for s in log))
if OUT:
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    print("[look_v004] saved", OUT)
