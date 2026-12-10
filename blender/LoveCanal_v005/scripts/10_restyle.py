"""LoveCanal v004 restyle: bright, clean, saturated CGI (STYLE_ANIMATED.md, colour direction Nov 2026).
blender -b LoveCanal_v003_60fps.blend -P 10_restyle.py -- out.blend
Touches materials, world, lights and render settings only. No animation or geometry changes."""
import bpy, sys, colorsys
argv = sys.argv[sys.argv.index("--") + 1:]
out = argv[0]
sc = bpy.context.scene
M = bpy.data.materials
log = []

def lin(hexs):
    h = hexs.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)

def principled(m):
    return next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)

def flat(name, hexs, rough=None, keep_tex=0.0):
    """solid saturated colour; keep_tex>0 keeps a hint of the old texture (mixed in at that factor)"""
    m = M.get(name)
    if not m: log.append("missing " + name); return
    P = principled(m); bc = P.inputs["Base Color"]; nt = m.node_tree
    col = lin(hexs)
    if bc.is_linked and keep_tex > 0:
        src = bc.links[0].from_socket
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
        mix.inputs["Factor"].default_value = keep_tex
        # multiply the flat colour by (texture brightened toward white) -> colour with a faint texture
        hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.0; hs.inputs["Value"].default_value = 1.6
        nt.links.new(src, hs.inputs["Color"])
        mix.inputs[6].default_value = col
        nt.links.new(hs.outputs["Color"], mix.inputs[7])
        nt.links.new(mix.outputs[2], bc)
    else:
        for l in list(bc.links): nt.links.remove(l)
        bc.default_value = col
    if rough is not None and not P.inputs["Roughness"].is_linked: P.inputs["Roughness"].default_value = rough
    log.append("flat " + name)

def sat(name, s=1.35, v=1.0):
    """extra saturation on a textured or plain material"""
    m = M.get(name)
    if not m: log.append("missing " + name); return
    P = principled(m); bc = P.inputs["Base Color"]; nt = m.node_tree
    if bc.is_linked:
        hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = s; hs.inputs["Value"].default_value = v
        src = bc.links[0].from_socket; nt.links.new(src, hs.inputs["Color"]); nt.links.new(hs.outputs["Color"], bc)
    else:
        r, g, b, a = bc.default_value; h, s0, v0 = colorsys.rgb_to_hsv(r, g, b)
        bc.default_value = colorsys.hsv_to_rgb(h, min(1, s0 * s), min(1, v0 * v)) + (a,)
    log.append("sat %s %.2f" % (name, s))

# ---------------- sets: deep, rich colour, no grey or beige walls
flat("KitchenWall", "#F28C1E", rough=0.6)            # warm orange behind the father's teal shirt
flat("CabinetWhite", "#FFF4D6", rough=0.45)           # creamy island
flat("CounterTop", "#2E6FD8", rough=0.35)             # saturated blue counter top
sat("FloorWood", 1.4, 1.05)
for n in ("mat_1", "mat2", "mat3", "mat4"): flat(n, "#FFF0C8", keep_tex=0.5)   # cream kitchen units against the orange wall
flat("HospWall", "#1F4FC7", rough=0.6)                # deep saturated blue room
flat("HospFloor", "#B8562A", rough=0.5)               # warm terracotta floor
flat("BlanketBlue", "#B0259A", rough=0.7)             # magenta blanket against the blue wall (never skin-coloured)
flat("BedPanel", "#F4F7FF", rough=0.4)
flat("CinderBlock", "#C2542D", rough=0.65, keep_tex=0.35)   # terracotta basement block, faint block texture
sat("BasementFloor", 1.5, 1.1)
flat("Joist", "#E0A458", rough=0.55)
flat("PaintWhite", "#FFFFFF", rough=0.4)
flat("CutSoil.001", "#9C4A1E", rough=0.7, keep_tex=0.45)   # rich terracotta soil in the cut-aways
flat("CaveRock", "#B3582C", rough=0.7)              # bright terracotta inside the toxic pocket
flat("TurfEdge", "#2FA01E", rough=0.6)
flat("Dirt", "#B9702E", rough=0.75, keep_tex=0.45)    # warm ochre dump ground
flat("DirtWave", "#A8622A", rough=0.75, keep_tex=0.45)
sat("Lawn", 1.45, 1.05); flat("FarGrass", "#3DB52A", rough=0.7)
sat("Asphalt", 1.0, 1.15); sat("Sidewalk", 1.2, 1.1)
sat("sugar_maple_leaf", 1.5, 1.05); sat("sugar_maple_bark", 1.3)
sat("Siding", 1.35); sat("SidingTan", 1.4); sat("SidingTan2", 1.4); sat("SidingTan3", 1.4)
sat("Roof", 1.3); sat("WaterTower", 1.4, 1.05)
flat("TruckBlue", "#1E7BFF", rough=0.4); flat("DrumYellow", "#F5A300", rough=0.45)
flat("Lumber", "#F0B060", rough=0.55); flat("Plywood", "#E7A65A", rough=0.55)
flat("GalvSteel", "#B9C6D6", rough=0.35)
sat("mesh_Material_u1_v1", 1.4)
for n in ("M_dumb_truck_B_01", "M_dumb_truck_B_01.1", "M_dump_truck_D_01", "M_dump_truck_E_01", "M_dump_truck_A_01"):
    sat(n, 1.3)
flat("WaterCloudy", "#D6E86A", rough=0.1)

# ---------------- wardrobe: clean solid colours, a little more saturated
for ch in ("Father", "Boy", "Mother", "Neighbour", "Dad2", "Worker"):
    for m in M:
        if m.name.startswith(ch + ".") and any(k in m.name for k in ("suit", "shoes")):
            sat(m.name, 1.3, 1.03)

# ---------------- grime: lower bump/normal strength everywhere (STYLE: 0.3-0.4)
for m in M:
    if not m.use_nodes: continue
    for n in m.node_tree.nodes:
        if n.type in ("BUMP", "NORMAL_MAP"):
            s = n.inputs["Strength"]
            if not s.is_linked and s.default_value > 0.35: s.default_value = 0.35

# ---------------- sky: vivid cyan, clean clouds
w = sc.world; nt = w.node_tree
env = next(n for n in nt.nodes if n.type == 'TEX_ENVIRONMENT')
bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 1.6; hs.inputs["Value"].default_value = 1.05
nt.links.new(env.outputs["Color"], hs.inputs["Color"]); nt.links.new(hs.outputs["Color"], bg.inputs["Color"])
log.append("world sat 1.6")

# ---------------- light: high key and even
for L in bpy.data.lights:
    if L.name in ("K_light", "K_fill", "H_light", "H_key", "B_light", "B_win", "H_win"):
        L.energy *= 1.3
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
sc.view_settings.exposure = 0.15
# S22 kept its own darker exposure key in v003 (-0.5 EV). The new look wants it bright: drop that key.
if sc.animation_data and sc.animation_data.action:
    pass
for fc in [c for c in (getattr(sc.animation_data.action, "fcurves", []) if sc.animation_data and sc.animation_data.action else [])]:
    if "exposure" in fc.data_path:
        sc.animation_data.action.fcurves.remove(fc); log.append("removed keyed exposure")
try:
    from bpy_extras import anim_utils
    if sc.animation_data and sc.animation_data.action:
        a = sc.animation_data.action
        for cb in [cb for l in a.layers for s in l.strips for cb in s.channelbags]:
            for fc in list(cb.fcurves):
                if "exposure" in fc.data_path:
                    cb.fcurves.remove(fc); log.append("removed keyed exposure (layered)")
except Exception as e:
    log.append("exposure scan: %s" % e)
sc.view_settings.exposure = 0.15

# ---------------- render: fast and clean (PRODUCTION_RULES)
c = sc.cycles; r = sc.render
c.samples = 64; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.05
c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
try:
    c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
except Exception: pass
c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 6; c.transparent_max_bounces = 16
c.volume_bounces = 0; c.caustics_reflective = False; c.caustics_refractive = False
r.use_persistent_data = True; r.use_motion_blur = False
r.use_simplify = True; c.texture_limit_render = '2048'
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; r.fps_base = 1.0
for cam in bpy.data.cameras:
    if cam.dof.use_dof and cam.dof.aperture_fstop < 8: cam.dof.aperture_fstop = 8.0
r.filepath = "//render/LoveCanal_v004_"
r.image_settings.file_format = 'PNG'
print("\n".join("[restyle] " + s for s in log))
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("[restyle] saved", out)
