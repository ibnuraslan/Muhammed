"""NeverBathed v004, step 1: animated look + real MakeHuman garments (STYLE_ANIMATED.md).

blender -b anim_look_out.blend --python 01_restyle.py -- out.blend

Run after pipeline/anim_look.py (--no-sky). Animation and geometry of the sets are untouched.
- Garments: the procedural solidify tunics are removed; every character wears only its fitted MakeHuman
  CC0 garments (male_worksuit01 for the hermit, male_casualsuit03 / 01 for the villagers), re-tinted in clean
  solid colours. Both hermit worksuits had holes cut in them in v003 (voids at the belly, hidden by the tunic):
  each is replaced by a fresh male_worksuit01 fitted to that body by MPFB (HumanService.add_mhclo_asset).
- Palette: saturated warm sand and adobe, cobalt doors, clean water; no grit (bump low, roughness >= 0.35).
- World: camera rays see a bright blue sky (view-direction gradient, cyan zenith to near-white horizon) with a
  few soft clouds; a keyed dusk variant for the last shot. Lighting still comes from the original sky texture.
- Light: sun and sky fill lifted (keyed per shot in v003, so the keys are scaled), smoke made lighter.
- Render: farm-speed settings (PRODUCTION_RULES "Fast to render").
"""
import bpy, sys, colorsys

out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
OB = bpy.data.objects


def fcurves(idb):
    ad = getattr(idb, "animation_data", None)
    if not ad or not ad.action:
        return []
    res = []
    for layer in ad.action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                res.extend(cb.fcurves)
    return res


# ---------------------------------------------------------------- garments
for o in [o for o in OB if o.name.endswith(".tunic")]:
    mats = [s.material for s in o.material_slots if s.material]
    bpy.data.objects.remove(o, do_unlink=True)
    for m in mats:
        if m.users == 0:
            bpy.data.materials.remove(m)

import importlib, os
HS = importlib.import_module('bl_ext.user_default.mpfb.services.humanservice').HumanService
MHCLO = os.path.expanduser("~/.config/blender/5.2/extensions/.user/user_default/mpfb/data/clothes/male_worksuit01/male_worksuit01.mhclo")
def refit_worksuit(n):
    """v003 cut holes into both hermits' worksuits (white or black voids at the belly once the tunic is gone):
    fit a fresh MakeHuman male_worksuit01 to the body with MPFB and keep the old material"""
    old = OB[n + ".male_worksuit01"]; old.name = n + ".worksuit_holed"
    omat = old.material_slots[0].material
    before = set(OB.keys())
    HS.add_mhclo_asset(MHCLO, OB[n + ".body"], asset_type="Clothes", subdiv_levels=1, material_type="MAKESKIN")
    added = [OB[k] for k in set(OB.keys()) - before]
    new = next(o for o in added if o.type == 'MESH')
    new.data.materials.clear(); new.data.materials.append(omat)
    # compare the fresh fit with the holed v003 garment (same MakeHuman asset, fitted by MPFB at build time)
    from mathutils.kdtree import KDTree
    kd = KDTree(len(new.data.vertices))
    for v in new.data.vertices:
        kd.insert(new.matrix_world @ v.co, v.index)
    kd.balance()
    ds = sorted(kd.find(old.matrix_world @ v.co)[2] for v in old.data.vertices)
    print("REFIT", new.name, len(new.data.vertices), "verts; old->new median %.4f max %.4f m" % (ds[len(ds) // 2], ds[-1]),
          "parent", new.parent and new.parent.name, [(m.type, getattr(m, 'object', None) and m.object.name) for m in new.modifiers])
    bpy.data.objects.remove(old, do_unlink=True)
    for o in added:
        if o is not new:
            print("EXTRA", o.name, o.type)
    new.name = n + ".male_worksuit01"
    mods = [m for m in OB[n + ".body"].modifiers if m.type == 'MASK' and m.vertex_group == "Delete.male_worksuit01"]
    for m in mods[1:]:
        OB[n + ".body"].modifiers.remove(m)


refit_worksuit("AmouO"); refit_worksuit("AmouY")


def tint_garment(mat_name, rgb, fac=0.85, rough=0.6, patches=None):
    """base colour = texture (luminance detail kept) multiplied by a clean solid colour"""
    m = bpy.data.materials[mat_name]
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    bc = p.inputs["Base Color"]
    srcs = bc.links[0].from_socket if bc.is_linked else None
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = fac
    mix.inputs[6].default_value = (*rgb, 1)
    rgbn = nt.nodes.new("ShaderNodeRGB"); rgbn.outputs[0].default_value = (*rgb, 1)
    # texture luminance lifted so the multiply keeps fabric folds but not the old dull colour
    if srcs is not None:
        bw = nt.nodes.new("ShaderNodeRGBToBW")
        nt.links.new(srcs, bw.inputs[0])
        lift = nt.nodes.new("ShaderNodeMapRange")
        lift.inputs["From Min"].default_value = 0.0; lift.inputs["From Max"].default_value = 0.6
        lift.inputs["To Min"].default_value = 0.4; lift.inputs["To Max"].default_value = 1.0
        nt.links.new(bw.outputs[0], lift.inputs["Value"])
        mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
        mul.inputs[0].default_value = 1.0
        nt.links.new(rgbn.outputs[0], mul.inputs[6])
        nt.links.new(lift.outputs[0], mul.inputs[7])
        last = mul.outputs[2]
    else:
        last = rgbn.outputs[0]
    if patches:
        # broad soft darker patches (lived-in, not grit): large-scale noise, no fine detail
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 0.5
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        rp = nt.nodes.new("ShaderNodeMapRange")
        rp.inputs["From Min"].default_value = 0.5; rp.inputs["From Max"].default_value = 0.65
        rp.inputs["To Min"].default_value = 0.0; rp.inputs["To Max"].default_value = 1.0
        nt.links.new(nz.outputs["Fac"], rp.inputs["Value"])
        pm = nt.nodes.new("ShaderNodeMix"); pm.data_type = 'RGBA'; pm.blend_type = 'MIX'
        nt.links.new(rp.outputs[0], pm.inputs[0])
        nt.links.new(last, pm.inputs[6])
        pm.inputs[7].default_value = (*patches, 1)
        last = pm.outputs[2]
    nt.links.new(last, bc)
    if not p.inputs["Roughness"].is_linked:
        p.inputs["Roughness"].default_value = rough
    # the v003 diffuse maps carry painted alpha holes (ragged look): solid cloth only
    for l in list(p.inputs["Alpha"].links):
        nt.links.remove(l)
    p.inputs["Alpha"].default_value = 1.0
    for n in nt.nodes:
        if n.type in ("BUMP", "NORMAL_MAP"):
            n.inputs["Strength"].default_value = min(n.inputs["Strength"].default_value, 0.3)


sc.view_settings.exposure = -1.3

tint_garment("Prisoner.male_worksuit01", (0.11, 0.17, 0.035))           # young hermit: clean olive green
tint_garment("PrisonerOld.male_worksuit01", (0.055, 0.06, 0.03), patches=(0.03, 0.028, 0.016))  # old: the same olive cloth, darker and worn (soft patches)
tint_garment("Father.male_casualsuit03", (0.01, 0.17, 0.26))           # villager 1: teal
tint_garment("Guard2.male_casualsuit01", (0.40, 0.06, 0.025))           # villager 2: terracotta red

# ---------------------------------------------------------------- set palette (saturated, clean)
PAL = {
    "M_Sand": ((0.56, 0.27, 0.08), (0.64, 0.33, 0.11)),
    "M_MudPlaster": ((0.52, 0.22, 0.09), (0.60, 0.28, 0.12)),
    "M_MudPlaster2": ((0.58, 0.28, 0.11), (0.66, 0.34, 0.15)),
    "M_DoorBlue": ((0.01, 0.16, 0.62), (0.02, 0.22, 0.74)),
    "M_TroughStone": ((0.50, 0.42, 0.32), (0.60, 0.51, 0.40)),
    "M_RoadDust": ((0.42, 0.22, 0.09), (0.50, 0.27, 0.12)),
    "M_Rock": ((0.30, 0.20, 0.13), (0.42, 0.29, 0.19)),
    "M_InteriorPlaster": ((0.62, 0.36, 0.16), (0.70, 0.42, 0.20)),
    "M_PitBlend": ((0.45, 0.23, 0.09), (0.56, 0.30, 0.12)),
    "M_ClayPot": ((0.78, 0.26, 0.10), (0.88, 0.32, 0.13)),
    "M_Wood": ((0.36, 0.17, 0.06), (0.48, 0.24, 0.09)),
    "M_WoodLight": ((0.56, 0.32, 0.13), (0.66, 0.40, 0.17)),
    "M_Blanket": ((0.55, 0.10, 0.06), (0.66, 0.14, 0.08)),
    "M_Rut": ((0.42, 0.24, 0.12), (0.50, 0.30, 0.15)),
    "M_Track": ((0.50, 0.30, 0.15), (0.62, 0.38, 0.19)),
    "M_DungCake": ((0.12, 0.07, 0.035), (0.20, 0.12, 0.06)),
    "M_HareFur": ((0.16, 0.09, 0.04), (0.30, 0.19, 0.09)),
    "M_RoastMeat": ((0.40, 0.12, 0.05), (0.55, 0.20, 0.08)),
    "M_DryShrub": ((0.28, 0.38, 0.08), (0.40, 0.48, 0.12)),
}
for name, (a, b) in PAL.items():
    m = bpy.data.materials.get(name)
    if not m:
        print("NO MAT", name); continue
    nt = m.node_tree
    for n in nt.nodes:
        if n.type == 'MIX' and n.data_type == 'RGBA':
            if not n.inputs[6].is_linked:
                n.inputs[6].default_value = (*a, 1)
            if not n.inputs[7].is_linked:
                n.inputs[7].default_value = (*b, 1)
        if n.type in ("BUMP", "NORMAL_MAP"):
            n.inputs["Strength"].default_value = min(n.inputs["Strength"].default_value, 0.12)
    for n in nt.nodes:
        if n.type == 'BSDF_PRINCIPLED' and not n.inputs["Roughness"].is_linked:
            n.inputs["Roughness"].default_value = max(0.45, min(n.inputs["Roughness"].default_value, 0.8))

# trough water and bath water: clear bright turquoise
for name, col in (("M_Water", (0.02, 0.45, 0.62)),):
    m = bpy.data.materials.get(name)
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = 0.35
m = bpy.data.materials.get("M_BathWater")
if m:
    for n in m.node_tree.nodes:
        if n.type == 'MIX' and n.data_type == 'RGBA':
            n.inputs[6].default_value = (0.02, 0.40, 0.70, 1); n.inputs[7].default_value = (0.10, 0.62, 0.86, 1)
# old hermit's beard and hair: clean warm grey-white, not dirty
m = bpy.data.materials.get("M_Beard_AmouO")
if m:
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_HAIR_PRINCIPLED':
            if "Color" in n.inputs:
                n.inputs["Color"].default_value = (0.62, 0.58, 0.52, 1)
            if "Roughness" in n.inputs:
                n.inputs["Roughness"].default_value = 0.45
# smoke: light and soft, thin (cheap)
m = bpy.data.materials.get("M_Smoke")
if m:
    for n in m.node_tree.nodes:
        if n.type == 'PRINCIPLED_VOLUME':
            n.inputs["Color"].default_value = (0.85, 0.85, 0.88, 1)

# ---------------------------------------------------------------- world: camera-ray sky with soft clouds
w = sc.world; nt = w.node_tree
outn = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD')
lit = outn.inputs["Surface"].links[0].from_socket
L = nt.links
tc = nt.nodes.new("ShaderNodeTexCoord")
sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sep.inputs[0])


def sky_branch(top, mid, hor, cloud_col, cloud_amt):
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position = 0.0; e[0].color = (*hor, 1)
    e[1].position = 0.55; e[1].color = (*top, 1)
    el = e.new(0.12); el.color = (*mid, 1)
    L.new(sep.outputs["Z"], ramp.inputs["Fac"])
    # clouds on a virtual plane: (x, y) / z
    mz = nt.nodes.new("ShaderNodeMath"); mz.operation = 'MAXIMUM'; mz.inputs[1].default_value = 0.06
    L.new(sep.outputs["Z"], mz.inputs[0])
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    dx = nt.nodes.new("ShaderNodeMath"); dx.operation = 'DIVIDE'; L.new(sep.outputs["X"], dx.inputs[0]); L.new(mz.outputs[0], dx.inputs[1])
    dy = nt.nodes.new("ShaderNodeMath"); dy.operation = 'DIVIDE'; L.new(sep.outputs["Y"], dy.inputs[0]); L.new(mz.outputs[0], dy.inputs[1])
    L.new(dx.outputs[0], comb.inputs[0]); L.new(dy.outputs[0], comb.inputs[1])
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.45; nz.inputs["Detail"].default_value = 3.0
    nz.inputs["Roughness"].default_value = 0.45
    L.new(comb.outputs[0], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeMapRange")
    cr.inputs["From Min"].default_value = 0.56; cr.inputs["From Max"].default_value = 0.72
    L.new(nz.outputs["Fac"], cr.inputs["Value"])
    hm = nt.nodes.new("ShaderNodeMapRange")   # fade clouds out toward the horizon
    hm.inputs["From Min"].default_value = 0.03; hm.inputs["From Max"].default_value = 0.22
    L.new(sep.outputs["Z"], hm.inputs["Value"])
    cm = nt.nodes.new("ShaderNodeMath"); cm.operation = 'MULTIPLY'
    L.new(cr.outputs[0], cm.inputs[0]); L.new(hm.outputs[0], cm.inputs[1])
    cm2 = nt.nodes.new("ShaderNodeMath"); cm2.operation = 'MULTIPLY'; cm2.inputs[1].default_value = cloud_amt
    L.new(cm.outputs[0], cm2.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'
    L.new(cm2.outputs[0], mix.inputs[0]); L.new(ramp.outputs[0], mix.inputs[6]); mix.inputs[7].default_value = (*cloud_col, 1)
    return mix.outputs[2]


day = sky_branch(top=(0.03, 0.36, 0.95), mid=(0.20, 0.62, 0.98), hor=(0.78, 0.90, 1.0), cloud_col=(1.0, 1.0, 1.0), cloud_amt=0.9)
dusk = sky_branch(top=(0.05, 0.10, 0.42), mid=(0.40, 0.28, 0.62), hor=(1.0, 0.55, 0.30), cloud_col=(1.0, 0.62, 0.50), cloud_amt=0.7)
dm = nt.nodes.new("ShaderNodeMix"); dm.data_type = 'RGBA'; dm.name = "DuskMix"
L.new(day, dm.inputs[6]); L.new(dusk, dm.inputs[7])
dm.inputs[0].default_value = 0.0
dm.inputs[0].keyframe_insert("default_value", frame=1)
dm.inputs[0].default_value = 1.0
dm.inputs[0].keyframe_insert("default_value", frame=1622)
skyb = nt.nodes.new("ShaderNodeBackground"); skyb.inputs["Strength"].default_value = 1.0
L.new(dm.outputs[2], skyb.inputs["Color"])
lp = nt.nodes.new("ShaderNodeLightPath")
ms = nt.nodes.new("ShaderNodeMixShader"); ms.name = "CamSky"
L.new(lp.outputs["Is Camera Ray"], ms.inputs[0]); L.new(lit, ms.inputs[1]); L.new(skyb.outputs[0], ms.inputs[2])
L.new(ms.outputs[0], outn.inputs["Surface"])
for fc in fcurves(w.node_tree):
    if fc.data_path.startswith('nodes["DuskMix"]'):
        for k in fc.keyframe_points:
            k.interpolation = 'CONSTANT'

# ---------------------------------------------------------------- light levels (keys from v003 are per shot)
for fc in fcurves(w.node_tree):
    if 'SkyBG' in fc.data_path and 'Strength' in fc.data_path or fc.data_path.endswith('inputs[1].default_value') and 'SkyBG' in fc.data_path:
        for k in fc.keyframe_points:
            k.co.y *= 1.7; k.handle_left.y *= 1.7; k.handle_right.y *= 1.7
sun = OB["Sun"]
for fc in fcurves(sun.data):
    if fc.data_path == "energy":
        for k in fc.keyframe_points:
            k.co.y *= 1.15; k.handle_left.y *= 1.15; k.handle_right.y *= 1.15
sun.data.angle = max(sun.data.angle, 0.12)   # slightly softer shadow edges

# ---------------------------------------------------------------- render settings (farm speed)
c = sc.cycles
c.samples = 48; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.05
c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 6
c.transparent_max_bounces = 12; c.volume_bounces = 0
c.caustics_reflective = False; c.caustics_refractive = False
sc.render.use_persistent_data = True
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2
c.texture_limit_render = '2048'
sc.render.use_motion_blur = False
sc.render.film_transparent = False

bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("RESTYLE_OK", out)
