"""Build the C21 sets around the rigged eagle.
blender -b eagle_rig.blend --python 03_build_scene.py -- rescuer.blend toucan.blend ph_dir out.blend"""
import bpy, bmesh, sys, math, os
import numpy as np
from mathutils import Vector, Matrix, Euler

a = sys.argv[sys.argv.index("--") + 1:]
RESC, TOUCAN, PH, OUT = a
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.."))
sc = bpy.context.scene
def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
def link(o, c):
    for uc in list(o.users_collection): uc.objects.unlink(o)
    col(c).objects.link(o); return o

# eagle into its own collection
for o in list(sc.objects): link(o, "Eagle")

# ------------------------------------------------------------------ materials
def ph_mat(aid, tint=None, scale=None, sat=None):
    path = f"{PH}/{aid}/{aid}_2k.blend" if os.path.exists(f"{PH}/{aid}/{aid}_2k.blend") else f"{PH}/{aid}/{aid}_1k.blend"
    with bpy.data.libraries.load(path) as (src, dst): dst.materials = src.materials[:1]
    m = dst.materials[0]; m.name = "PH_" + aid; m.use_fake_user = True
    nt = m.node_tree
    for n in nt.nodes:
        if n.type == 'TEX_IMAGE' and n.image: n.image.filepath = bpy.path.abspath(n.image.filepath, library=n.image.library) if n.image.library else n.image.filepath
    if scale:
        for n in nt.nodes:
            if n.type == 'MAPPING': n.inputs["Scale"].default_value = (scale, scale, scale)
    if tint:
        p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        lk = p.inputs["Base Color"].links
        if lk:
            mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 1
            nt.links.new(lk[0].from_socket, mx.inputs["A"]); mx.inputs["B"].default_value = tint
            nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
    for n in nt.nodes:  # displacement off (render speed); bump only
        if n.type == 'OUTPUT_MATERIAL' and n.inputs["Displacement"].links:
            nt.links.remove(n.inputs["Displacement"].links[0])
    return m
def mat(name, color, rough=0.5, metal=0.0, emit=None, ew=0.0, sss=0.0, coat=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = color; p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    if emit: p.inputs["Emission Color"].default_value = emit; p.inputs["Emission Strength"].default_value = ew
    p.inputs["Subsurface Weight"].default_value = sss; p.inputs["Coat Weight"].default_value = coat; p.inputs["Alpha"].default_value = alpha
    return m

M_ROCK = ph_mat("aerial_rocks_02", tint=(1.05, 0.95, 0.85, 1))
M_CLIFF = ph_mat("aerial_rocks_02", tint=(0.9, 0.95, 0.9, 1), scale=0.025)
M_WOOD = ph_mat("wood_table_001")
M_WALL = ph_mat("plastered_wall_02", tint=(0.25, 0.75, 0.72, 1))
M_FLOOR = ph_mat("brushed_concrete", tint=(0.75, 0.6, 0.5, 1))
M_TOWEL = ph_mat("terry_cloth", tint=(0.18, 0.75, 0.30, 1))
M_FABRIC = ph_mat("fabric_pattern_07")

# ------------------------------------------------------------------ helpers
def box(name, size, loc, m, c, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(scale=True)
    if bevel: bv = o.modifiers.new("Bevel", 'BEVEL'); bv.width = bevel; bv.segments = 2
    o.data.materials.append(m); link(o, c); return o
def uvcube(o):
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.cube_project(cube_size=1.0); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)

# ------------------------------------------------------------------ RIVER SET (origin)
# water
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0)); water = bpy.context.object; water.name = "Water"
mw = bpy.data.materials.new("River_water"); mw.use_nodes = True; nt = mw.node_tree; p = nt.nodes["Principled BSDF"]
p.inputs["Base Color"].default_value = (0.02, 0.16, 0.20, 1); p.inputs["Roughness"].default_value = 0.06
p.inputs["Specular IOR Level"].default_value = 0.35
tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.name = "WaterFlow"
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 8
bm_ = nt.nodes.new("ShaderNodeBump"); bm_.inputs["Strength"].default_value = 0.25
nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
nt.links.new(nz.outputs["Fac"], bm_.inputs["Height"]); nt.links.new(bm_.outputs["Normal"], p.inputs["Normal"])
mp.inputs["Scale"].default_value = (1, 3, 1)
mp.inputs["Location"].default_value = (0, 0, 0); mp.inputs["Location"].keyframe_insert("default_value", frame=1)
mp.inputs["Location"].default_value = (12, 0, 0); mp.inputs["Location"].keyframe_insert("default_value", frame=2400)
for fc in mw.node_tree.animation_data.action.fcurves if hasattr(mw.node_tree.animation_data.action, "fcurves") else []:
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
water.data.materials.append(mw); link(water, "River")

# hero rock (flat-ish top at z ~1.0)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=1, location=(0, 0, 0)); rock = bpy.context.object; rock.name = "Rock"
rock.scale = (2.3, 1.7, 1.05); bpy.ops.object.transform_apply(scale=True)
for v in rock.data.vertices:
    if v.co.z > 0.55: v.co.z = 0.55 + (v.co.z - 0.55) * 0.35
tx = bpy.data.textures.new("rockdisp", 'CLOUDS'); tx.noise_scale = 0.5; tx.noise_depth = 4
d = rock.modifiers.new("Disp", 'DISPLACE'); d.texture = tx; d.strength = 0.25; d.texture_coords = 'GLOBAL'
bpy.ops.object.modifier_apply(modifier="Disp")
rock.location.z = 0.32
bpy.ops.object.shade_smooth(); uvcube(rock); rock.data.materials.append(M_ROCK); link(rock, "River")
# a few secondary rocks in the river
rng = np.random.default_rng(7)
for i, (x, y, s) in enumerate([(-4.5, 1.5, 0.8), (3.8, -2.5, 0.6), (6.5, 2.2, 1.0), (-7, -3, 0.9), (-2.8, -4.2, 0.45), (2.5, 3.0, 0.5)]):
    o = rock.copy(); o.data = rock.data; o.name = f"Rock_{i}"; o.location = (x, y, -0.15); o.scale = (s, s * 0.8, s * 0.6)
    o.rotation_euler.z = float(rng.uniform(0, 6)); link(o, "River")
# far bank + clinic plateau (z=1.0), y from 3 upward
bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=60, size=1, location=(0, 0, 0)); bank = bpy.context.object; bank.name = "Bank"
bank.scale = (120, 60, 1); bpy.ops.object.transform_apply(scale=True)
for v in bank.data.vertices:
    y = v.co.y + 30 + 2.5   # y from 2.5 to 62.5
    v.co.y = y
    v.co.z = 1.0 * min(1.0, max(0.0, (y - 2.5) / 1.5)) - 0.25 * (1 - min(1.0, max(0.0, (y - 2.5) / 1.5)))
bank.data.update()
tx2 = bpy.data.textures.new("bankdisp", 'CLOUDS'); tx2.noise_scale = 1.5
d = bank.modifiers.new("Disp", 'DISPLACE'); d.texture = tx2; d.strength = 0.12; d.texture_coords = 'GLOBAL'
bpy.ops.object.shade_smooth(); uvcube(bank)
M_GRASS = ph_mat("aerial_grass_rock", tint=(0.9, 1.15, 0.7, 1), scale=0.18)
M_GRASS_OLD = mat("Grass_bank", (0.10, 0.32, 0.05, 1), 0.85)
g = M_GRASS_OLD.node_tree; gp = g.nodes["Principled BSDF"]; gn = g.nodes.new("ShaderNodeTexNoise"); gn.inputs["Scale"].default_value = 3
gr = g.nodes.new("ShaderNodeValToRGB"); gr.color_ramp.elements[0].color = (0.06, 0.22, 0.03, 1); gr.color_ramp.elements[1].color = (0.25, 0.45, 0.08, 1)
g.links.new(gn.outputs["Fac"], gr.inputs["Fac"]); g.links.new(gr.outputs["Color"], gp.inputs["Base Color"])
bank.data.materials.append(M_GRASS); link(bank, "River")
# near bank (camera side, y<-6) so the river reads as a river
nb = bank.copy(); nb.data = bank.data.copy(); nb.name = "Bank_near"; nb.scale.y = -1; nb.location.y = -4.0; link(nb, "River")
# gorge cliffs far behind both banks
for nm, y, h in (("Cliff_far", 48, 26), ("Cliff_near", -62, 14)):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=160, y_subdivisions=40, size=1); c = bpy.context.object; c.name = nm
    c.scale = (220, h, 1); bpy.ops.object.transform_apply(scale=True)
    c.rotation_euler.x = math.radians(80 if y > 0 else -80); c.location = (0, y, h * 0.45)
    t3 = bpy.data.textures.new(nm + "d", 'CLOUDS'); t3.noise_scale = 6; t3.noise_depth = 4
    d = c.modifiers.new("Disp", 'DISPLACE'); d.texture = t3; d.strength = 6; d.texture_coords = 'GLOBAL'
    uvcube(c); c.data.materials.append(M_CLIFF); bpy.ops.object.shade_smooth(); link(c, "River")

# ------------------------------------------------------------------ CLINIC (on the bank, front wall y=5, floor z=1.0)
FZ = 1.0
X0, X1, Y0, Y1, H = -3.2, 3.2, 5.0, 11.0, 3.0
T = 0.15
M_FRAME = mat("Window_frame", (0.92, 0.92, 0.88, 1), 0.4)
M_ROOF = mat("Roof_metal", (0.18, 0.22, 0.26, 1), 0.45, 0.6)
_rn = M_ROOF.node_tree; _wv = _rn.nodes.new("ShaderNodeTexWave"); _wv.bands_direction = 'X'; _wv.inputs["Scale"].default_value = 18
_tc = _rn.nodes.new("ShaderNodeTexCoord"); _rn.links.new(_tc.outputs["Object"], _wv.inputs["Vector"])
_bp = _rn.nodes.new("ShaderNodeBump"); _bp.inputs["Strength"].default_value = 0.6; _rn.links.new(_wv.outputs["Fac"], _bp.inputs["Height"])
_rn.links.new(_bp.outputs["Normal"], _rn.nodes["Principled BSDF"].inputs["Normal"])
box("Floor", (X1 - X0, Y1 - Y0, 0.1), (0, (Y0 + Y1) / 2, FZ - 0.05), M_FLOOR, "Clinic")
box("Ceiling", (X1 - X0 + 0.6, Y1 - Y0 + 0.6, 0.15), (0, (Y0 + Y1) / 2, FZ + H + 0.07), M_ROOF, "Clinic")
WX0, WX1, WZ0, WZ1 = -0.8, 0.8, FZ + 1.0, FZ + 2.25
# front wall in 4 pieces around the window
box("Wall_front_L", (WX0 - X0, T, H), ((X0 + WX0) / 2, Y0, FZ + H / 2), M_WALL, "Clinic")
box("Wall_front_R", (X1 - WX1, T, H), ((X1 + WX1) / 2, Y0, FZ + H / 2), M_WALL, "Clinic")
box("Wall_front_B", (WX1 - WX0, T, WZ0 - FZ), (0, Y0, (FZ + WZ0) / 2), M_WALL, "Clinic")
box("Wall_front_T", (WX1 - WX0, T, FZ + H - WZ1), (0, Y0, (WZ1 + FZ + H) / 2), M_WALL, "Clinic")
for nm, s, l in (("Win_sill", (WX1 - WX0 + 0.2, 0.3, 0.05), (0, Y0 - 0.02, WZ0 - 0.02)), ("Win_head", (WX1 - WX0 + 0.1, 0.22, 0.06), (0, Y0, WZ1 + 0.03)),
                 ("Win_jamb_L", (0.06, 0.22, WZ1 - WZ0), (WX0 - 0.03, Y0, (WZ0 + WZ1) / 2)), ("Win_jamb_R", (0.06, 0.22, WZ1 - WZ0), (WX1 + 0.03, Y0, (WZ0 + WZ1) / 2))):
    box(nm, s, l, M_FRAME, "Clinic", 0.005)
# open casement shutters swung outward (not in the camera path: hinged at the jambs, opened 110 deg)
for sx, nm in ((-1, "Shutter_L"), (1, "Shutter_R")):
    o = box(nm, ((WX1 - WX0) / 2, 0.04, WZ1 - WZ0), (0, 0, 0), M_FRAME, "Clinic", 0.004)
    o.data.transform(Matrix.Translation(((WX1 - WX0) / 4 * -sx, 0, 0)))
    o.location = (WX1 * sx + 0.0, Y0 - 0.1, (WZ0 + WZ1) / 2); o.rotation_euler.z = math.radians(-100 * sx)
box("Wall_back", (X1 - X0, T, H), (0, Y1, FZ + H / 2), M_WALL, "Clinic")
box("Wall_left", (T, Y1 - Y0, H), (X0, (Y0 + Y1) / 2, FZ + H / 2), M_WALL, "Clinic")
box("Wall_right", (T, Y1 - Y0, H), (X1, (Y0 + Y1) / 2, FZ + H / 2), M_WALL, "Clinic")
for o in [o for o in col("Clinic").objects if o.name.startswith(("Wall", "Floor", "Ceiling"))]: uvcube(o)
# exterior cladding colour for the outside of the front wall: wood planks
box("Clad_front", (X1 - X0 + 0.3, 0.04, H + 0.2), (0, Y0 - 0.1, FZ + H / 2), M_WOOD, "Clinic")
clad = bpy.data.objects["Clad_front"]
bo = clad.modifiers.new("Hole", 'BOOLEAN')
hole = box("Hole_cut", (WX1 - WX0, 1, WZ1 - WZ0), (0, Y0, (WZ0 + WZ1) / 2), M_WOOD, "Clinic"); hole.hide_render = True; hole.hide_viewport = True
bo.object = hole; bpy.context.view_layer.objects.active = clad; bpy.ops.object.modifier_apply(modifier="Hole"); bpy.data.objects.remove(hole)
uvcube(clad)
# exam table (top z = FZ+0.88), long along X, centred (0, 7.0)
TZ = FZ + 0.88
box("Table_top", (1.5, 0.8, 0.05), (0, 7.0, TZ - 0.025), M_WOOD, "Clinic", 0.008)
for i, (x, y) in enumerate([(-0.68, 6.68), (0.68, 6.68), (-0.68, 7.32), (0.68, 7.32)]):
    box(f"Table_leg_{i}", (0.06, 0.06, 0.83), (x, y, FZ + 0.415), mat("Steel_leg", (0.7, 0.72, 0.75, 1), 0.3, 1.0) if i == 0 else bpy.data.materials["Steel_leg"], "Clinic")
for o in [o for o in col("Clinic").objects if o.name.startswith("Table")]: uvcube(o)
# exam mat on the table (blue rubber)
box("Exam_mat", (1.1, 0.62, 0.012), (0.05, 7.0, TZ + 0.006), mat("Exam_mat", (0.04, 0.12, 0.45, 1), 0.55), "Clinic", 0.004)
# back bench for printer + desk for monitor
box("Bench_top", (1.2, 0.6, 0.05), (2.25, 10.6, FZ + 0.80), M_WOOD, "Clinic", 0.006)
for i, (x, y) in enumerate([(1.7, 10.35), (2.8, 10.35), (1.7, 10.85), (2.8, 10.85)]):
    box(f"Bench_leg_{i}", (0.05, 0.05, 0.78), (x, y, FZ + 0.39), bpy.data.materials["Steel_leg"], "Clinic")
uvcube(bpy.data.objects["Bench_top"])

# ------------------------------------------------------------------ append Toucan furniture/props
names = ["desk", "chair", "cabinet", "cabinet2", "Monitor", "Printer_root", "Printer_void", "Nozzle", "Nozzle_block", "Print_grow", "Printing_beak",
         "Glue_syringe", "Clinic_plant", "Desk_plant", "Shelf_0", "Mouse", "Exam_lamp"]
with bpy.data.libraries.load(TOUCAN, link=False) as (src, dst): dst.objects = [n for n in names if n in src.objects]
for o in dst.objects:
    if o: link(o, "Clinic"); o.animation_data_clear(); o.hide_viewport = False; o.hide_render = False   # drop ToucanBeak keyframes/hides
def place(n, loc, rz=0, s=None):
    o = bpy.data.objects[n]; o.location = loc; o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0, math.radians(rz))
    if s: o.scale = (s, s, s)
    return o
# Toucan desk faced -X (monitor at +x side). Rotate 90 so it faces -Y against the back wall.
place("desk", (0.6, 10.55, FZ), 90)
place("Monitor", (0.6, 10.70, FZ + 0.779), 90)
place("Mouse", (0.95, 10.35, FZ + 0.796), 90)
place("Desk_plant", (-0.05, 10.62, FZ + 0.779), 90)
place("chair", (1.55, 9.95, FZ), 240)
place("cabinet", (-2.55, 10.65, FZ), 90)
place("cabinet2", (-2.85, 8.6, FZ), 0)
place("Clinic_plant", (-2.6, 5.7, FZ), 0)
place("Shelf_0", (2.9, 8.4, FZ + 1.5), 90)
place("Exam_lamp", (2.75, 7.9, TZ - 0.88 + 0.80), 200)   # off the exam table: kept out of the lens path
place("Printer_root", (2.25, 10.6, FZ + 0.825), 90)
gl = bpy.data.objects["Glue_syringe"]; gl.rotation_mode = 'XYZ'; gl.location = (-0.66, 7.30, TZ + 0.008); gl.rotation_euler = (math.radians(90), 0, math.radians(20))

# ------------------------------------------------------------------ rescuer
with bpy.data.libraries.load(RESC, link=False) as (src, dst): dst.objects = list(src.objects)
for o in dst.objects: link(o, "Rescuer")
R = bpy.data.objects["Rescuer"]; R.location = (-0.15, 7.62, FZ)
# plain teal scrubs: drop the printed graphic of the casual-suit texture (no logos/text), keep its normal map
for ch in R.children:
    if "casualsuit" in ch.name:
        for m in ch.data.materials:
            p_ = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if p_:
                for l in list(p_.inputs["Base Color"].links): m.node_tree.links.remove(l)
                p_.inputs["Base Color"].default_value = (0.03, 0.36, 0.34, 1); p_.inputs["Roughness"].default_value = 0.75
                p_.inputs["Sheen Weight"].default_value = 0.3
# nitrile gloves: hands of the body mesh get a blue latex material via the hand vertex groups (MPFB: "hand.*" / finger bones)
body = bpy.data.objects["Rescuer.body"]
# nitrile gloves: a per-vertex hand weight attribute drives a shader mix, so the cuff edge is smooth (not per-face jagged)
vg = {g.index: g.name for g in body.vertex_groups}
hand_bones = ("hand", "finger", "wrist", "metacarpal")
gw = []
for v in body.data.vertices:
    w = sum(ge.weight for ge in v.groups if any(h in vg[ge.group].lower() for h in hand_bones))
    gw.append(min(1.0, w))
at = body.data.attributes.new("glove_w", 'FLOAT', 'POINT'); at.data.foreach_set("value", gw)
for m in list(body.data.materials):
    if not m or not m.use_nodes: continue
    nt = m.node_tree; outn = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output), None)
    if not outn or not outn.inputs["Surface"].links: continue
    src = outn.inputs["Surface"].links[0].from_socket
    g = nt.nodes.new("ShaderNodeBsdfPrincipled"); g.inputs["Base Color"].default_value = (0.10, 0.35, 0.85, 1)
    g.inputs["Roughness"].default_value = 0.32; g.inputs["Coat Weight"].default_value = 0.15
    A_ = nt.nodes.new("ShaderNodeAttribute"); A_.attribute_name = "glove_w"
    mr_ = nt.nodes.new("ShaderNodeMapRange"); mr_.interpolation_type = 'SMOOTHSTEP'
    mr_.inputs["From Min"].default_value = 0.45; mr_.inputs["From Max"].default_value = 0.55
    nt.links.new(A_.outputs["Fac"], mr_.inputs["Value"])
    mx_ = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(mr_.outputs["Result"], mx_.inputs[0])
    nt.links.new(src, mx_.inputs[1]); nt.links.new(g.outputs[0], mx_.inputs[2]); nt.links.new(mx_.outputs[0], outn.inputs["Surface"])

# ------------------------------------------------------------------ crate with logo (B3) + printer logo panel (B5)
LOGO_W = os.path.join(REPO, "blender/assets/brand/DaKrasFilms_logo_white.png")
LOGO_D = os.path.join(REPO, "blender/assets/brand/DaKrasFilms_logo_dark.png")
def logo_plane(name, path, w, loc, rot, c):
    img = bpy.data.images.load(path); asp = img.size[1] / img.size[0]
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    o.scale = (w, w * asp, 1)
    m = bpy.data.materials.new(name + "_mat"); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img
    nt.links.new(t.outputs["Color"], p.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], p.inputs["Alpha"])
    p.inputs["Roughness"].default_value = 0.5
    o.data.materials.append(m); link(o, c); return o
cr = box("Crate", (0.7, 0.5, 0.45), (1.9, 5.6, FZ + 0.225), M_WOOD, "Clinic", 0.01); uvcube(cr)
logo_plane("Logo_crate", LOGO_D, 0.5, (1.9, 5.6 + 0.252, FZ + 0.24), (math.radians(90), 0, math.radians(180)), "Clinic")
# printer front panel (dark) with the white logo: printer faces -Y after the 90 deg turn
pp = box("Printer_panel", (0.22, 0.01, 0.075), (2.25, 10.6 - 0.235, FZ + 0.825 + 0.05), mat("Panel_dark", (0.02, 0.02, 0.025, 1), 0.35), "Clinic", 0.002)
logo_plane("Logo_printer", LOGO_W, 0.17, (2.25, 10.6 - 0.241, FZ + 0.825 + 0.05), (math.radians(90), 0, 0), "Clinic")

# ------------------------------------------------------------------ world, look, render
w = bpy.data.worlds.new("Sky"); sc.world = w; w.use_nodes = True; nt = w.node_tree
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(f"{PH}/hdri/kloppenheim_06_puresky_2k.hdr")
hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 1.6
nt.links.new(env.outputs["Color"], hsv.inputs["Color"]); nt.links.new(hsv.outputs["Color"], nt.nodes["Background"].inputs["Color"])
nt.nodes["Background"].inputs["Strength"].default_value = 1.0
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')); sun.data.energy = 4.5; sun.data.color = (1.0, 0.92, 0.80)
sun.data.angle = math.radians(1.5); sun.rotation_euler = (math.radians(48), 0, math.radians(-35)); link(sun, "Lights")
# clinic interior lights
for nm, loc, e, c, s in (("Clinic_key", (-1.2, 6.2, FZ + 2.7), 160, (1.0, 0.95, 0.88), 1.2), ("Clinic_fill", (1.5, 8.5, FZ + 2.6), 90, (0.6, 0.85, 1.0), 1.5)):
    L = bpy.data.objects.new(nm, bpy.data.lights.new(nm, 'AREA')); L.data.energy = e; L.data.color = c; L.data.size = s
    L.location = loc; link(L, "Lights")
    L.rotation_euler = (Vector((0, 7.0, TZ)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
r = sc.render
r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start, sc.frame_end = 1, 2400
sc.cycles.samples = 48; sc.cycles.adaptive_threshold = 0.04; sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6
sc.cycles.transparent_max_bounces = 12; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
r.use_persistent_data = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
r.use_motion_blur = True; r.motion_blur_shutter = 0.3
print("SCENE_DONE")
bpy.ops.wm.save_as_mainfile(filepath=OUT)
