# LincolnAssassination v004, part 1: the animated-CGI look (blender/STYLE_ANIMATED.md).
# Runs inside the build (exec'd by v004_build.py) on the v003 scene. No animation or geometry here.
import bpy, colorsys
TAG = "anim_look_v1"
SAT, BUMP = 1.25, 0.35
sc = bpy.context.scene
vs = sc.view_settings; vs.view_transform = 'AgX'; vs.look = 'AgX - Punchy'; vs.gamma = 1.0
sc.render.use_motion_blur = False

def boost(rgba, sat=SAT):
    h, s, v = colorsys.rgb_to_hsv(*rgba[:3]); r, g, b = colorsys.hsv_to_rgb(h, min(1.0, s * sat), v); return (r, g, b, rgba[3])

# ---- explicit recolours (deep, saturated, clean; client colour note Nov 2026)
RECOL = {
    "BoxWallpaper": (0.015, 0.26, 0.30),   # deep teal box walls behind the warm faces
    "Carpet": (0.17, 0.006, 0.016),        # deep crimson (lit, it reads crimson, not salmon)
    "Velvet": (0.58, 0.02, 0.05),
    "VelvetDark": (0.36, 0.01, 0.04),
    "beams.001": (0.58, 0.02, 0.05),
    "StageDark": (0.16, 0.03, 0.14),       # plum, not grey
    "SceneryWall": (0.10, 0.36, 0.62),     # saturated blue drawing-room flats
    "SceneryTrim": (0.95, 0.90, 0.78),
    "Cream": (0.95, 0.88, 0.70),
    "GoldTrim": (0.90, 0.60, 0.15),
    "PaintedSky": (0.30, 0.72, 1.00),
    "Sidewalk": (0.30, 0.32, 0.40),
    "NightGround": (0.30, 0.22, 0.14),
    "PosterPaper": (0.98, 0.93, 0.78),
}
done = []
for m in bpy.data.materials:
    if not m.use_nodes or m.node_tree is None: continue
    nt = m.node_tree
    if nt.nodes.get(TAG) and m.name not in RECOL: continue
    touched = False
    for n in list(nt.nodes):
        if n.type == 'BSDF_PRINCIPLED':
            bc = n.inputs['Base Color']
            if m.name in RECOL and not bc.is_linked:
                bc.default_value = (*RECOL[m.name], 1.0)
            elif not nt.nodes.get(TAG):
                if bc.is_linked:
                    l = bc.links[0]; hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = SAT
                    nt.links.new(l.from_socket, hs.inputs['Color']); nt.links.new(hs.outputs['Color'], bc)
                else:
                    bc.default_value = boost(bc.default_value)
            met = n.inputs['Metallic']; metal = met.default_value if not met.is_linked else 0.5
            tr = n.inputs.get('Transmission Weight'); glass = tr is not None and not tr.is_linked and tr.default_value > 0.5
            r = n.inputs['Roughness']
            if metal < 0.5 and not glass and not r.is_linked and r.default_value < 0.35: r.default_value = 0.35
            touched = True
        elif n.type in ('BUMP', 'NORMAL_MAP') and not nt.nodes.get(TAG):
            n.inputs['Strength'].default_value *= BUMP; touched = True
    if touched and not nt.nodes.get(TAG):
        t = nt.nodes.new('NodeFrame'); t.name = TAG; t.label = TAG
    if touched: done.append(m.name)
print("LOOK materials", len(done))

# ---- lights: high-key, lifted shadows, clean colour separation
L = bpy.data.lights
def setl(n, e=None, c=None, s=None):
    if n in L:
        if e is not None: L[n].energy = e
        if c is not None: L[n].color = c
        if s is not None and hasattr(L[n], 'size'): L[n].size = s
setl("StageKey", 7500); setl("StageFoot", 650); setl("BoxWarm", 340, s=3.0); setl("BoxFill", 220, (0.80, 0.90, 1.0), 3.0)
setl("S09Fill", 90)
setl("Moon", 4.0, (0.62, 0.74, 1.0))
for l in L:
    if l.name.startswith("LampLight"): l.energy = 260; l.color = (1.0, 0.72, 0.38)
setl("BarnFill", 140, (1.0, 0.78, 0.55), 4.0); setl("BarnMoonDoor", 520, (0.45, 0.62, 1.0))
for n in ("FireLight0", "FireLight1", "FireLight2"):
    if n in L: L[n].energy *= 1.15
# ---- world: per-set ambient, and what the camera sees
w = sc.world; nt = w.node_tree
bg = nt.nodes['Background']
# the per-set colour/strength keys stay (constant), brighter ambient
ad = nt.animation_data
if ad and ad.action:
    for fcu in [fc for lay in ad.action.layers for st in lay.strips for cb in st.channelbags for fc in cb.fcurves]:
        if fcu.data_path.endswith('inputs[0].default_value') and fcu.array_index < 3:
            for k in fcu.keyframe_points:
                f = k.co[0]
                # theatre warm, street blue night, barn warm-dark
                tbl = {0: (0.34, 0.26, 0.22), 1: (0.07, 0.12, 0.34), 2: (0.20, 0.13, 0.10)}
                s = 0 if f < 893 else (1 if f < 1131 else 2)
                k.co[1] = tbl[s][fcu.array_index]
# camera rays: the street sees a saturated blue night sky (deep cobalt at the top to a lighter blue at the horizon)
if not nt.nodes.get(TAG):
    outn = nt.nodes['World Output']
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.10, 0.26, 0.70, 1)
    ramp.color_ramp.elements[1].position = 0.55; ramp.color_ramp.elements[1].color = (0.012, 0.05, 0.26, 1)
    skyb = nt.nodes.new('ShaderNodeBackground'); skyb.inputs['Strength'].default_value = 1.0
    lp = nt.nodes.new('ShaderNodeLightPath'); mix = nt.nodes.new('ShaderNodeMixShader'); mix.name = TAG
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], skyb.inputs['Color']); nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac'])
    nt.links.new(bg.outputs[0], mix.inputs[1]); nt.links.new(skyb.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], outn.inputs['Surface'])
for cam in bpy.data.cameras:
    if cam.dof.use_dof and cam.dof.aperture_fstop < 5.6: cam.dof.aperture_fstop = 5.6
# an empty image node in the actor's fedora material (Cycles logged "Image file  does not exist" every frame)
for m in bpy.data.materials:
    if m.node_tree:
        for n in [n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image is None]:
            m.node_tree.nodes.remove(n)
print("LOOK done")
