"""WeepingStatue v004, step 1: the animated look (STYLE_ANIMATED.md, approved refs HeadsetBullet v004 / PrisonKeyCake v004).
Runs on the untouched v003 package; changes surfaces, light and grade only (no animation, no timing).
  blender -b WeepingStatue_v003_60fps.blend --python 10_look.py -- out.blend
- Photo-scanned grey plaster / concrete / mossy textures -> clean, saturated, low-contrast painted surfaces
  (the scan only survives as a faint tone variation; tile grout keeps full contrast so tiles read as tiles).
- Colour plan: teal courtyard wall, honey-stone cross and plinth, bright white statue, terracotta paving,
  purple / saffron / coral houses, aqua bathroom tiles under saffron paint, blue-white checker floor,
  white PVC with an orange coupling (the leak point), clean blue water, red cup, navy trolley (white logo).
- No grime: damp streaks become clean darker glossy bands, the statue loses its AO dirt.
- Skin/cloth: normal maps x0.35, saturation up; light: sun and fill up, sky fill up (shadows lifted).
"""
import bpy, sys, colorsys

def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1.0,)

def principled(m):
    return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')

def img_stats(im):
    px = im.pixels[:]
    n = len(px) // 4; step = max(1, n // 40000)
    L = [0.3 * px[i * 4] + 0.59 * px[i * 4 + 1] + 0.11 * px[i * 4 + 2] for i in range(0, n, step)]
    mu = sum(L) / len(L); sd = (sum((x - mu) ** 2 for x in L) / len(L)) ** 0.5
    return mu, max(sd, 0.02)

def repaint(name, dark, light, contrast=0.3, rough=0.45):
    """base colour = mix(dark, light) driven by the scan's flattened luminance; roughness constant; no grit"""
    m = bpy.data.materials[name]; nt = m.node_tree; p = principled(m)
    tex = next((n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image and "diff" in n.image.name), None)
    for l in list(p.inputs['Roughness'].links): nt.links.remove(l)
    p.inputs['Roughness'].default_value = rough
    for k in ("Normal",):
        for l in list(p.inputs[k].links): nt.links.remove(l)
    if tex is None:
        for l in list(p.inputs['Base Color'].links): nt.links.remove(l)
        p.inputs['Base Color'].default_value = lin(light); return
    mu, sd = img_stats(tex.image)
    bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(tex.outputs['Color'], bw.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.clamp = True
    mr.inputs['From Min'].default_value = mu - 2 * sd; mr.inputs['From Max'].default_value = mu + 2 * sd
    mr.inputs['To Min'].default_value = 0.5 - contrast / 2; mr.inputs['To Max'].default_value = 0.5 + contrast / 2
    nt.links.new(bw.outputs[0], mr.inputs['Value'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    mx.inputs['A'].default_value = lin(dark); mx.inputs['B'].default_value = lin(light)
    nt.links.new(mr.outputs['Result'], mx.inputs['Factor'])
    nt.links.new(mx.outputs['Result'], p.inputs['Base Color'])
    print("REPAINT", name, "mu %.2f sd %.2f" % (mu, sd))

def solid(name, hexc, rough=None, metal=None, coat=None):
    m = bpy.data.materials[name]; p = principled(m)
    for l in list(p.inputs['Base Color'].links): m.node_tree.links.remove(l)
    p.inputs['Base Color'].default_value = lin(hexc)
    if rough is not None:
        for l in list(p.inputs['Roughness'].links): m.node_tree.links.remove(l)
        p.inputs['Roughness'].default_value = rough
    if metal is not None: p.inputs['Metallic'].default_value = metal
    if coat is not None: p.inputs['Coat Weight'].default_value = coat

# ---------------------------------------------------------------- courtyard
repaint("M_CourtWall", "#167F82", "#22A0A0", 0.25)
repaint("M_CrossConcrete", "#C49A5C", "#DDB77C", 0.25, 0.5)
repaint("M_Paving", "#B9663C", "#E79A66", 0.9, 0.55)
repaint("M_Grass", "#3F8E2C", "#66BB3F", 0.4, 0.7)
repaint("M_Bld0", "#6A4FB8", "#8468D0", 0.2)
repaint("M_Bld1", "#D9952A", "#EEB848", 0.2)
repaint("M_Bld2", "#D4584A", "#EA7A66", 0.2)
repaint("M_ChurchPlaster", "#E9C766", "#F5DE92", 0.2)
solid("M_Roof", "#C23A28", 0.55)
solid("M_Window", "#1B4F96", 0.12)
# statue: clean bright white marble, no AO dirt, a soft polished sheen
for mn in ("M_StatueMarble", "M_StatueMarbleCards", "M_StatueMarbleCards.001"):
    m = bpy.data.materials[mn]; p = principled(m)
    for l in list(p.inputs['Base Color'].links): m.node_tree.links.remove(l)
    p.inputs['Base Color'].default_value = lin("#F6F3EC"); p.inputs['Roughness'].default_value = 0.3
    p.inputs['Subsurface Weight'].default_value = 0.15; p.inputs['Subsurface Radius'].default_value = (0.02, 0.02, 0.02)
# the wet streak down the cross / pool on the plinth: a clean, darker, glossy wet sheen of the same stone
solid("M_WetStreak", "#9A6A2E", 0.05, coat=0.6)
# the streak decal sat 2 mm in front of the stone; 0.8 mm keeps it visible and lets the S08 fingertip touch both
bpy.data.objects["S1_WetStreak"].location.y += 0.0012
solid("M_Water", "#BDE9FF", 0.02)
solid("M_CupWater", "#BDE9FF", 0.02)
solid("M_CupCeramic", "#D93A2E", 0.3)
solid("M_TrolleyShell", "#1C2F7E", 0.3)
# ---------------------------------------------------------------- bathroom
repaint("M_WallTiles", "#1E8E9E", "#7FD8E0", 1.0, 0.3)
repaint("M_BathPlaster", "#D9791A", "#E8962A", 0.15)
repaint("M_BathPlasterClean", "#D9791A", "#E8962A", 0.15)
# floor: the marble scan's veins read as white stains, so a clean procedural checker (30 cm tiles) replaces it
fm = bpy.data.materials["M_BathFloor"]; fnt = fm.node_tree; fp = principled(fm)
for l in list(fp.inputs['Base Color'].links) + list(fp.inputs['Roughness'].links): fnt.links.remove(l)
fp.inputs['Roughness'].default_value = 0.3
ck = fnt.nodes.new('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = 1 / 0.30
ck.inputs['Color1'].default_value = lin("#1D5BBE"); ck.inputs['Color2'].default_value = lin("#EEF4FA")
fnt.links.new(next(n for n in fnt.nodes if n.type == 'TEX_COORD').outputs['Object'], ck.inputs['Vector'])
fnt.links.new(ck.outputs['Color'], fp.inputs['Base Color'])
solid("M_Trim", "#F7F7F7", 0.3)
solid("M_PVC", "#F4F6F8", 0.3)
solid("M_PVCJoint", "#F08A24", 0.35)
solid("M_Trickle", "#2D86C2", 0.05)
solid("M_Puddle", "#3E95C9", 0.05)
damp = bpy.data.materials["M_Damp"]
r = next(n for n in damp.node_tree.nodes if n.type == 'VALTORGB')
r.color_ramp.elements[0].color = lin("#0C4652"); r.color_ramp.elements[1].color = lin("#145A66")
principled(damp).inputs['Roughness'].default_value = 0.4
# ---------------------------------------------------------------- everything else (people, trees, toilet): clean pass
SAT = 1.2
skip = {"M_Damp", "M_WetStreak"}
for m in bpy.data.materials:
    if not m.use_nodes or m.name in skip or m.name.startswith("M_"): continue
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == 'NORMAL_MAP': n.inputs['Strength'].default_value *= 0.35
        elif n.type == 'BUMP': n.inputs['Strength'].default_value *= 0.35
        elif n.type == 'BSDF_PRINCIPLED':
            bc = n.inputs['Base Color']
            if bc.is_linked:
                hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = SAT
                src = bc.links[0].from_socket; nt.links.new(src, hs.inputs['Color']); nt.links.new(hs.outputs['Color'], bc)
            else:
                c = bc.default_value; h, s, v = colorsys.rgb_to_hsv(*c[:3])
                bc.default_value = (*colorsys.hsv_to_rgb(h, min(1, s * SAT), v), c[3])
            rr = n.inputs['Roughness']
            if not rr.is_linked and rr.default_value < 0.35 and n.inputs['Metallic'].default_value < 0.5 \
                    and n.inputs['Transmission Weight'].default_value < 0.5:
                rr.default_value = 0.35
# ---------------------------------------------------------------- light and grade
sc = bpy.context.scene
bpy.data.objects["L_Sun"].data.energy = 4.2
bpy.data.objects["L_Sun"].data.angle = 0.09            # slightly softer shadow edge
bpy.data.objects["L_BathCeil"].data.energy = 250
bpy.data.objects["L_BathFill"].data.energy = 100
w = bpy.data.worlds['W_Sky'].node_tree
w.nodes['Background'].inputs['Strength'].default_value = 1.35   # sky fill: lifted, readable shadows
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.15
sc.render.use_motion_blur = False
sc["look"] = "v004 animated"
out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("LOOK saved", out)
