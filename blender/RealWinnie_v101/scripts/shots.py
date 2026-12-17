# shots.py -- executed inside build.py (shares its globals).
# ================================================================ SHOT 1 (f1-366) the shot, cub behind the log
RIFLE_UP = P(upperarmR=(62, 10, 0), forearmR=(75, 0, 0), upperarmL=(78, -12, 0), forearmL=(18, 0, 0), head=(12, 0, 0), chest=(-4, 0, 0), spine1=(0, 8, 0))
RIFLE_KICK = P(upperarmR=(60, 10, 0), forearmR=(75, 0, 0), upperarmL=(74, -12, 0), forearmL=(18, 0, 0), head=(6, 0, 0), chest=(-9, 0, 0), spine1=(-3, 8, 0))
RIFLE_DOWN = P(upperarmR=(22, 4, -6), forearmR=(48, 0, 0), upperarmL=(30, -6, 6), forearmL=(50, 0, 0), head=(26, 0, 0), chest=(6, 0, 0), spine1=(6, 4, 0), spine=(4, 0, 0))
pose(hunter, 1, RIFLE_UP, root=((X1, 0, 0), 180))
pose(hunter, 12, RIFLE_UP)
pose(hunter, 16, RIFLE_KICK)
pose(hunter, 30, RIFLE_UP)
pose(hunter, 90, RIFLE_UP)
pose(hunter, 160, RIFLE_DOWN)
pose(hunter, 366, RIFLE_DOWN)
rifle.parent = hunter
rifle.rotation_mode = 'XYZ'
def rk(f, loc, rot):
    rifle.location = loc; rifle.rotation_euler = [r(a) for a in rot]
    rifle.keyframe_insert("location", frame=f); rifle.keyframe_insert("rotation_euler", frame=f)
rk(1, (-0.13, -0.42, 1.36), (0, 0, 0)); rk(12, (-0.13, -0.42, 1.36), (0, 0, 0)); rk(16, (-0.13, -0.36, 1.39), (4, 0, 0))
rk(30, (-0.13, -0.42, 1.36), (0, 0, 0)); rk(90, (-0.13, -0.42, 1.36), (0, 0, 0))
rk(160, (-0.10, -0.30, 0.98), (-38, 0, 12)); rk(366, (-0.10, -0.30, 0.98), (-38, 0, 12))
hide_range([rifle], [SH[1]])

# cub walks out from behind the log's right end (f240-300), then looks around
def walk_speed(arm, act, ctrl):
    """metres per frame of the root motion of `act` at ctrl's scale."""
    ad = arm.animation_data_create(); ad.action = act
    a0, a1 = act.frame_range; sc.frame_set(int(a0)); bpy.context.view_layer.update()
    p0 = (arm.matrix_world @ arm.pose.bones["RigRoot_01"].head).copy()
    sc.frame_set(int(a1)); bpy.context.view_layer.update()
    p1 = (arm.matrix_world @ arm.pose.bones["RigRoot_01"].head).copy()
    ad.action = None
    return (p1 - p0).length / (a1 - a0)
cub1.rotation_euler = (0, 0, r(90)); cub1.location = (X1 + 2.15, 9.3, 0)
v1 = walk_speed(cub1_arm, CA1["Walk"], cub1); print("CUB_SPEED", v1)
ws1 = strip_root(CA1["Walk"])
cub1_arm.animation_data.nla_tracks.remove(cub1_arm.animation_data.nla_tracks[0])
nla(cub1_arm, [(CA1["Stand_Idle_01"], 1, 240), (ws1, 240, 330), (CA1["Stand_Idle_02"], 330, 400)])
cub1.keyframe_insert("location", frame=240)
cub1.location = (X1 + 2.15 + v1 * 90, 9.3, 0); cub1.keyframe_insert("location", frame=330)
cub1.keyframe_insert("rotation_euler", frame=326); cub1.rotation_euler = (0, 0, r(25)); cub1.keyframe_insert("rotation_euler", frame=360)
CUBX = X1 + 2.15 + v1 * 90
hide_range([cub1] + list(cub1.children_recursive), [SH[1]])
hide_range([mother] + list(mother.children_recursive), [SH[1]])

# birds burst from the trees at the crack
for i in range(6):
    cr_, ca_, cacts, _ = rigged("crow", f"Crow{i}", C_CHR, 0.012, (0, 0, 0))
    if ca_: nla(ca_, [(list(cacts.values())[0], 1, 400)])
    sx = X1 + random.uniform(-4, 4); sy = random.uniform(13, 18); sz = random.uniform(4, 6)
    cr_.location = (sx, sy, sz); cr_.rotation_euler = (0, 0, r(random.uniform(-40, 40))); cr_.keyframe_insert("location", frame=13)
    cr_.location = (sx + random.uniform(-8, 8), sy + random.uniform(4, 10), sz + random.uniform(8, 14)); cr_.keyframe_insert("location", frame=110)
    hide_range([cr_] + list(cr_.children_recursive), [(13, 110)])

ck(1, (X1 + 0.75, -1.9, 1.75), (X1 + 0.1, 9.0, 1.1), 28)
ck(60, (X1 + 0.7, -1.5, 1.72), (X1 + 0.1, 9.0, 1.0), 28)
ck(200, (X1 + 0.9, 5.6, 1.1), (X1 + 1.6, 9.3, 0.5), 40)
ck(300, (X1 + 1.5, 6.9, 0.7), (CUBX, 9.35, 0.25), 50)
ck(366, (X1 + 1.6, 7.3, 0.6), (CUBX, 9.35, 0.25), 50)

# ================================================================ SHOT 2 (f367-756) cub carried against the hunter's chest
H2 = (X1 + 6, 6, 0)
CARRY = P(upperarmR=(40, -4, -8), forearmR=(86, 0, 0), upperarmL=(40, 4, 8), forearmL=(86, 0, 0), head=(18, 0, 0), chest=(4, 0, 0), spine1=(-3, 0, 0))
CARRY2 = P(upperarmR=(40, -4, -8), forearmR=(86, 0, 0), upperarmL=(40, 4, 8), forearmL=(86, 0, 0), head=(22, -8, 0), chest=(6, 0, 0), spine1=(-3, 0, 0))
pose(hunter, 367, CARRY, root=(H2, 180)); pose(hunter, 560, CARRY2, root=(H2, 180)); pose(hunter, 756, CARRY, root=(H2, 160))
for fc in objcurves(hunter):
    if fc.data_path in ("location",):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
cub2, cub2_arm, CA2 = bear("Cub2", 0.2, (0, 0, 0), 0)
nla(cub2_arm, [(CA2["StandHind_Idle_01"], 300, 800)])
cub2.parent = hunter
cub2.rotation_euler = (0, 0, r(180))
cub2.location = (-0.02, -0.25, 1.12)
hide_range([cub2] + list(cub2.children_recursive), [SH[2]])

ck(367, (X1 + 5.3, 3.9, 1.3), (X1 + 6.05, 6.0, 1.45), 35)
ck(560, (X1 + 5.0, 4.3, 1.9), (X1 + 6.05, 6.0, 1.5), 35)
ck(756, (X1 + 4.9, 4.7, 2.3), (X1 + 6.1, 6.1, 1.55), 40)

FONT_SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_HAND = next((f for f in ("/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf", "/usr/share/fonts/opentype/freefont/FreeSerifBoldItalic.otf",
                              "/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf") if os.path.exists(f)), FONT_SERIF_B)
M_WOOD = pbr("PostWood", "wood_planks", 0.5, sat=1.2)

def keyhold(o, rngs):
    hide_range([o] + list(o.children_recursive), rngs)

# ================================================================ SHOT 3 (f757-1290) platform: Leo + cub, tag, rank track
C3 = coll("SET3")
plane("Platform", 40, 9, M_PLANK, (X3, -1.5, 0), c=C3, uv=0.5)
plane("PlatformEdge", 40, 1.0, M_PLANK, (X3, 3.0, -0.5), rot=(90, 0, 0), c=C3, uv=0.5)
plane("TrackBed", 60, 14, M_GRASS, (X3, 9.5, -1.0), c=C3, uv=0.3)
loco = imp("loco", 14.0, axis=0, c=C3, maxv=60000); place(loco, (X3 + 2.0, 5.6, -1.0), 0, 1.0)
bench = imp("bench", 1.7, axis=0, c=C3, maxv=12000); place(bench, (X3 - 2.6, 2.0, 0), 180)
forest(X3, 30, 30, 40, 10)
# station sign on two wooden posts
for dx in (-1.1, 1.1):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.06, depth=2.6, location=(X3 - 4.2 + dx, 2.6, 1.3)); po = bpy.context.active_object; po.data.materials.append(M_WOOD); link(po, C3)
plane("SignBoard", 2.6, 0.55, M_SIGN, (X3 - 4.2, 2.55, 2.35), rot=(90, 0, 0), c=C3)
text_obj("SignText", "WHITE RIVER", 0.32, M_SIGNTXT, (X3 - 4.2, 2.52, 2.35), font=FONT_SERIF_B, c=C3)

STAND = P(upperarmL=(4, 0, -3), upperarmR=(4, 0, 3), forearmL=(10, 0, 0), forearmR=(10, 0, 0))
LCARRY = P(upperarmR=(28, -14, 0), forearmR=(95, 0, 0), upperarmL=(28, 14, 0), forearmL=(95, 0, 0), head=(10, 0, 0))
LLICK = P(upperarmR=(28, -14, 0), forearmR=(98, 0, 0), upperarmL=(28, 14, 0), forearmL=(98, 0, 0), head=(-6, 12, 14), chest=(-4, 0, 0))
pose(leo, 757, LCARRY, root=((X3, 0, 0), 0))
pose(leo, 880, LCARRY); pose(leo, 935, LLICK); pose(leo, 1000, LLICK); pose(leo, 1079, LCARRY)
cub3, cub3_arm, CA3 = bear("Cub3", 0.2, (0, 0, 0), 0)
nla(cub3_arm, [(CA3["StandHind_Idle_01"], 700, 1100)])
cub3.parent = leo
def c3(f, loc, rz):
    cub3.location = loc; cub3.rotation_euler = (0, 0, r(rz)); cub3.keyframe_insert("location", frame=f); cub3.keyframe_insert("rotation_euler", frame=f)
c3(757, (0.0, -0.25, 1.02), 0); c3(880, (0.0, -0.25, 1.02), 0)
c3(935, (0.06, -0.21, 1.2), 55); c3(1000, (0.06, -0.21, 1.2), 55); c3(1060, (0.0, -0.25, 1.04), 10)
fl3 = bpy.data.lights.new("LeoFaceFill", 'AREA'); fl3.energy = 70; fl3.size = 1.2; fl3.color = (1.0, 0.95, 0.88)
fl3o = bpy.data.objects.new("LeoFaceFill", fl3); C3.objects.link(fl3o); fl3o.location = (X3 + 0.6, -1.6, 1.9)
ttf = fl3o.constraints.new('TRACK_TO'); ttf.target = empty("LeoFaceT", (X3, 0, 1.6), C3); ttf.track_axis = 'TRACK_NEGATIVE_Z'; ttf.up_axis = 'UP_Y'
keyhold(cub3, [(757, 1083)])
ck(757, (X3 + 0.3, -1.7, 1.45), (X3 + 0.0, 0, 1.4), 40)
ck(1079, (X3 + 0.15, -1.2, 1.55), (X3 + 0.02, 0, 1.5), 42)

# tag insert + rank track: cub4 sits, then trots along the rank of soldiers' legs
RX0 = X3 + 3.0
cub4, cub4_arm, CA4 = bear("Cub4", 0.2, (RX0, -0.2, 0), 90)
v4 = walk_speed(cub4_arm, CA4["Trot"], cub4); print("CUB4_SPEED", v4)
w4 = strip_root(CA4["Trot"])
nla(cub4_arm, [(CA4["Sitting_Breathing_01"], 1000, 1140), (w4, 1140, 1300)])
cub4.rotation_euler = (0, 0, r(0)); cub4.keyframe_insert("rotation_euler", frame=1139)
cub4.rotation_euler = (0, 0, r(90)); cub4.keyframe_insert("rotation_euler", frame=1140)
for fc in objcurves(cub4):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
cub4.location = (RX0, -0.2, 0); cub4.keyframe_insert("location", frame=1140)
cub4.location = (RX0 + v4 * 150, -0.2, 0); cub4.keyframe_insert("location", frame=1290)
for fc in objcurves(cub4):
    if fc.data_path == "location":
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
keyhold(cub4, [(1080, 1290)])
# collar + brass tag on the cub's neck
sc.frame_set(1100); bpy.context.view_layer.update()
nb = cub4_arm.pose.bones["RigNeck1_019"]; nmw = cub4_arm.matrix_world @ nb.matrix
nb2 = cub4_arm.pose.bones["RigHead_021"]; hmw = cub4_arm.matrix_world @ nb2.matrix
bpy.ops.mesh.primitive_torus_add(major_radius=0.066, minor_radius=0.006, location=(0, 0, 0)); collar = bpy.context.active_object; collar.name = "Collar"
collar.data.materials.append(M_LEATHER); link(collar, C3)
bpy.ops.mesh.primitive_cylinder_add(radius=0.032, depth=0.004, location=(0, 0, 0)); tag = bpy.context.active_object; tag.name = "Tag"
tag.data.materials.append(M_BRASS); link(tag, C3)
tt_ = text_obj("TagText", "WINNIE", 0.0135, M_INK, (0, 0, 0.0035), rot=(0, 0, 0), font=FONT_SERIF_B, c=C3); tt_.parent = tag
for o in (collar, tag):
    o.parent = cub4_arm; o.parent_type = 'BONE'; o.parent_bone = "RigNeck1_019"
head_w = nmw.translation.lerp(hmw.translation, 0.35)
print('NECK', nmw.translation, hmw.translation)
collar.matrix_world = Matrix.Translation(head_w) @ Matrix.Rotation(r(-35), 4, 'X')
# tag hangs at the front-bottom of the collar, facing the camera (-Y world while sitting)
tag.matrix_world = Matrix.Translation(head_w + Vector((0, -0.072, -0.06))) @ Matrix.Rotation(r(80), 4, 'X')
keyhold(collar, [(1080, 1290)]); keyhold(tag, [(1080, 1290)])
ck(1080, (RX0 + 0.25, -1.35, 0.42), (head_w.x, head_w.y - 0.05, head_w.z + 0.02), 50)
ck(1139, (RX0 + 0.18, -1.05, 0.36), (head_w.x, head_w.y - 0.06, head_w.z - 0.02), 55)
rank = []
for i in range(7):
    rank.append(char_copy(leo, f"Soldier{i}", C3, (RX0 + 0.6 + i * 1.15, 0.75, 0), 0))
    pose(rank[-1], 1, STAND)
for o in rank: keyhold(o, [(1140, 1290)])
for f in (1140, 1215, 1290):
    cx = RX0 + v4 * (f - 1140)
    ck(f, (cx - 0.4, -1.5, 0.4), (cx + 0.3, 0.1, 0.33), 50)

# ================================================================ SHOT 4 (f1291-1656) dock: Winnie left behind
C4 = coll("SET4")
plane("Water", 600, 600, M_WATER, (X4, 0, -1.3), c=C4)
plane("Dock", 40, 16, M_DOCK, (X4, -5.0, 0), c=C4, uv=1.1)
plane("DockEdge", 40, 1.3, M_DOCK, (X4, 3.0, -0.65), rot=(90, 0, 0), c=C4, uv=1.1)
ship = imp("ship", 120.0, axis=0, c=C4, maxv=30000)
M_HULL = bpy.data.materials.new("HullPaint"); nt = M_HULL.node_tree; Nn = nt.nodes; bsx = Nn["Principled BSDF"]
tcx = Nn.new("ShaderNodeTexCoord"); spx = Nn.new("ShaderNodeSeparateXYZ"); nt.links.new(tcx.outputs["Object"], spx.inputs[0])
crx = Nn.new("ShaderNodeValToRGB"); mrx = Nn.new("ShaderNodeMapRange"); mrx.inputs[1].default_value = 0; mrx.inputs[2].default_value = 45
nt.links.new(spx.outputs[2], mrx.inputs[0]); nt.links.new(mrx.outputs[0], crx.inputs[0]); crx.color_ramp.interpolation = 'CONSTANT'
crx.color_ramp.elements[0].color = hexc("#A8301F"); crx.color_ramp.elements[1].position = 9.6 / 45; crx.color_ramp.elements[1].color = hexc("#2F5866")
e3 = crx.color_ramp.elements.new(17.5 / 45); e3.color = hexc("#EFEDE4"); e4 = crx.color_ramp.elements.new(24.0 / 45); e4.color = hexc("#D99A3A")
# real plate texture over the paint: rusty_metal_02 (CC0) box-projected for colour variation, roughness and plate normals
tx = f"{PH}/rusty_metal_02/textures/rusty_metal_02_"
mpx = Nn.new("ShaderNodeMapping"); mpx.inputs["Scale"].default_value = (0.25, 0.25, 0.25); nt.links.new(tcx.outputs["Object"], mpx.inputs[0])
def boxtex(fn, noncolor=False):
    n = Nn.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(tx + fn, check_existing=True); n.projection = 'BOX'; n.projection_blend = 0.2
    if noncolor: n.image.colorspace_settings.name = 'Non-Color'
    nt.links.new(mpx.outputs[0], n.inputs[0]); return n
dif = boxtex("diff_1k.jpg"); nrm = boxtex("nor_gl_1k.exr", True); rgh = boxtex("rough_1k.jpg", True)
bw = Nn.new("ShaderNodeRGBToBW"); nt.links.new(dif.outputs[0], bw.inputs[0])
mr2 = Nn.new("ShaderNodeMapRange"); mr2.inputs[3].default_value = 0.72; mr2.inputs[4].default_value = 1.15; nt.links.new(bw.outputs[0], mr2.inputs[0])
mul = Nn.new("ShaderNodeMix"); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1.0
nt.links.new(crx.outputs[0], mul.inputs[6]); nt.links.new(mr2.outputs[0], mul.inputs[7]); nt.links.new(mul.outputs[2], bsx.inputs["Base Color"])
rr2 = Nn.new("ShaderNodeMapRange"); rr2.inputs[3].default_value = 0.3; rr2.inputs[4].default_value = 0.6; nt.links.new(rgh.outputs[0], rr2.inputs[0]); nt.links.new(rr2.outputs[0], bsx.inputs["Roughness"])
nmn = Nn.new("ShaderNodeNormalMap"); nmn.inputs["Strength"].default_value = 0.8; nt.links.new(nrm.outputs[0], nmn.inputs["Color"]); nt.links.new(nmn.outputs[0], bsx.inputs["Normal"])
ship.data.materials.clear(); ship.data.materials.append(M_HULL)
import bmesh
bm = bmesh.new(); bm.from_mesh(ship.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ship.data); bm.free()
for poly in ship.data.polygons: poly.use_smooth = False
sd = [v.co for v in ship.data.vertices]; beam = max(v.y for v in sd) - min(v.y for v in sd)
place(ship, (X4 + 20, 3.4 + beam / 2, -9.0), 0, 1.0)
print("SHIP_BEAM", beam, "H", max(v.z for v in sd))
pose(leo, 1291, STAND, root=((X4 + 1.6, 2.2, 0), 180))
pose(leo, 1380, STAND)
LOOKBACK = P(upperarmL=(4, 0, -3), upperarmR=(4, 0, 3), forearmL=(10, 0, 0), forearmR=(10, 0, 0), spine1=(0, 14, 0), chest=(0, 16, 0), head=(0, 34, 0))
pose(leo, 1450, LOOKBACK); pose(leo, 1656, LOOKBACK)
cub5, cub5_arm, CA5 = bear("Cub5", 0.27, (X4 - 0.6, -2.4, 0), 200)
nla(cub5_arm, [(CA5["Sitting_Idle_02"], 1200, 1700)])
keyhold(cub5, [SH[4]])
ck(1291, (X4 - 1.2, -4.8, 0.55), (X4 + 0.9, 1.5, 1.2), 28)
ck(1450, (X4 - 1.0, -4.0, 0.9), (X4 + 0.9, 1.6, 1.4), 28)
ck(1656, (X4 - 6.0, -22.0, 6.0), (X4 + 8.0, 10.0, 12.0), 24)

# ================================================================ SHOT 5-7 (f1657-2658) zoo
C5 = coll("SET5")
plane("ZooGrass", 120, 120, M_GRASS, (X5, 10, 0), c=C5, uv=0.7)
fence = imp("fence", 7.0, axis=0, c=C5)
for i in range(-2, 3): inst(fence, (X5 + i * 6.95, 0, 0), 0, 1.0, C5) if i else place(fence, (X5, 0, 0))
for i in range(-1, 2): inst(fence, (X5 + 10.4, 3.5 + i * 6.95, 0), 90, 1.0, C5)
forest(X5, 34, 45, 50, 14, c=C5, smin=0.9, smax=1.3)
forest(X5, -30, 30, 50, 10, c=C5, smin=0.9, smax=1.3)
M_GREEN = flat("SignGreen", "#2F7D4A", 0.5)
plane("WinnieSign", 1.3, 0.4, M_GREEN, (X5 + 1.75, -0.08, 0.72), rot=(90, 0, 0), c=C5)
text_obj("WinnieSignText", "WINNIE", 0.26, M_SIGNTXT, (X5 + 1.75, -0.1, 0.72), font=FONT_SERIF_B, c=C5)
# (a) hand-over outside the rail
LEO_LOOKW = P(upperarmL=(4, 0, -3), upperarmR=(4, 0, 3), forearmL=(10, 0, 0), forearmR=(10, 0, 0), head=(14, 20, 0), spine1=(4, 6, 0))
pose(leo, 1657, STAND, root=((X5 + 0.62, -1.5, 0), -55))
pose(leo, 1720, STAND, root=((X5 + 0.62, -1.5, 0), -55))
pose(leo, 1790, LEO_LOOKW, root=((X5 + 0.62, -1.5, 0), -55))
pose(keeper, 1657, STAND, root=((X5 - 0.58, -1.42, 0), 60))
KEEP_PALM = P(upperarmR=(62, -12, 0), forearmR=(20, 0, 0), upperarmL=(4, 0, -3), forearmL=(10, 0, 0), head=(-8, 0, 0))
pose(keeper, 1800, P(head=(10, -12, 0)), root=((X5 - 0.58, -1.42, 0), 60))
pose(keeper, 1830, STAND, root=((X5 + 3.95, -0.5, 0), 160))
pose(keeper, 1900, KEEP_PALM, root=((X5 + 3.95, -0.5, 0), 160)); pose(keeper, 2118, KEEP_PALM)
for o in (leo, keeper):
    for fc in objcurves(o):
        if fc.data_path in ("location",):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
win5, win5_arm, WA5 = bear("Winnie5", 0.5, (X5 + 0.05, -1.0, 0), 0)
nla(win5_arm, [(WA5["Sitting_Idle_01"], 1600, 1830), (WA5["StandHind_Idle_01"], 1830, 2200)])
win5.keyframe_insert("location", frame=1829)
win5.location = (X5 + 3.3, 0.4, 0); win5.keyframe_insert("location", frame=1830)
for fc in objcurves(win5):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
keyhold(win5, [(1657, 2118)])
visitors = [char_copy(father, "Visitor0", C5, (X5 + 2.5, -1.35, 0), 185), char_copy(father, "Visitor1", C5, (X5 + 4.5, -1.55, 0), 172)]
for vi, o in enumerate(visitors):
    pose(o, 1, STAND); pose(o, 1900, P(head=(0, 8 * (1 - 2 * vi), 0))); pose(o, 2050, P(head=(-4, -6 * (1 - 2 * vi), 0)))
    keyhold(o, [(1830, 2118)])
keyhold(keeper, [(1657, 2412)])
ck(1657, (X5 + 0.05, -5.0, 1.3), (X5 + 0.02, -1.2, 0.95), 28)
ck(1799, (X5 + 0.05, -4.3, 1.3), (X5 + 0.02, -1.2, 0.95), 28)
ck(1800, (X5 + 0.05, -4.3, 1.3), (X5 + 0.02, -1.2, 0.95), 28)
ck(1828, (X5 + 1.4, -3.6, 1.2), (X5 + 1.75, -0.1, 0.75), 32)
ck(1870, (X5 + 3.25, -3.1, 1.35), (X5 + 3.3, 0.4, 1.1), 35)
ck(2118, (X5 + 3.3, -2.25, 1.3), (X5 + 3.3, 0.4, 1.12), 35)

# (b) the ride + Christopher's hug: one bear walks, then stands; the boy rides
win6, win6_arm, WA6 = bear("Winnie6", 0.42, (X5 - 3.0, 5.0, 0), 90)
v6 = walk_speed(win6_arm, WA6["WalkSlow"], win6); print("WIN6_SPEED", v6)
ws6 = strip_root(WA6["WalkSlow"])
nla(win6_arm, [(ws6, 2119, 2413), (WA6["Stand_Idle_01"], 2413, 2700)])
win6.keyframe_insert("location", frame=2119)
W6END = X5 - 3.0 + v6 * 294
win6.location = (W6END, 5.0, 0); win6.keyframe_insert("location", frame=2413)
for fc in objcurves(win6):
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
keyhold(win6, [(2119, 2658)])
kid, kid_arm = boy("Kid", C5, 1.0)
def mirror(dd):
    out = {}
    for k, v in dd.items():
        out[k] = v
        if k.endswith(".l"): out[k[:-2] + ".r"] = (-v[0], v[1], v[2])
    return out
SITD = mirror({"thigh_stretch.l": (0.5, -0.8, -0.3), "leg_stretch.l": (0.15, -0.15, -1), "arm_stretch.l": (0.22, -0.35, -0.9), "forearm_stretch.l": (0.05, -0.6, -0.8)})
SITD = {"c_spine_01.x": (0, -0.12, 1), **SITD}
HUGD = mirror({"thigh_stretch.l": (0.5, -0.8, -0.3), "leg_stretch.l": (0.15, -0.15, -1), "arm_stretch.l": (0.35, -0.9, -0.2), "forearm_stretch.l": (-0.55, -0.8, -0.1)})
HUGD = {"c_spine_01.x": (0, -0.55, 0.85), **HUGD}
# bone-parent first (frame 2200 pose evaluation), then key poses
# seat the boy on the bear's back (bone-parented to the chest so he rides the gait)
sc.frame_set(2200); bpy.context.view_layer.update()
cb = win6_arm.pose.bones["RigSpine2_012"]; back = (win6_arm.matrix_world @ cb.matrix).translation.copy()
kid.location = (0, 0, -50); bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
hit, hp, hn, hi, ho, hm = sc.ray_cast(dg, Vector((back.x, back.y, back.z + 3)), Vector((0, 0, -1)))
print("BEAR_BACK", back, hit, hp, ho.name if ho else None)
topz = hp.z if hit else back.z + 0.1
kid.parent = win6
inv = win6.matrix_world.inverted()
kid.matrix_world = Matrix.Translation((back.x + 0.02, back.y, topz - 0.43)) @ Matrix.Rotation(r(90), 4, 'Z')
kid.matrix_parent_inverse = Matrix.Identity(4)
kid.matrix_basis = inv @ Matrix.Translation((back.x + 0.02, back.y, topz - 0.43)) @ Matrix.Rotation(r(90), 4, 'Z')
base = kid.location.copy()
for f in range(2119, 2414, 24):
    kid.location = base + Vector((0, 0, 0.012 * math.sin((f - 2119) / 24 * math.pi) / win6.scale.x)); kid.keyframe_insert("location", frame=f)
kid["seat_offset"] = 0.18
for f in (2119, 2440): baim(kid, kid_arm, f, SITD)
for f in (2510, 2658): baim(kid, kid_arm, f, HUGD)
keyhold(kid, [(2119, 2658)])
for f in range(2119, 2413, 49):
    sc.frame_set(f); bpy.context.view_layer.update()
    bp = (win6_arm.matrix_world @ win6_arm.pose.bones["RigSpine2_012"].matrix).translation
    ck(f, (bp.x - 0.9, 2.35, 1.15), (bp.x + 0.15, 5.0, 0.85), 35)
sc.frame_set(2412); bpy.context.view_layer.update()
bp = (win6_arm.matrix_world @ win6_arm.pose.bones["RigSpine2_012"].matrix).translation
ck(2412, (bp.x - 0.9, 2.35, 1.15), (bp.x + 0.15, 5.0, 0.85), 35)
W6END = bp.x
ck(2413, (W6END - 1.35, 4.25, 1.25), (W6END + 0.35, 5.0, 0.95), 35)
ck(2658, (W6END - 0.85, 4.45, 1.3), (W6END + 0.45, 5.0, 1.0), 40)

# ================================================================ SHOT 8 (f2659-3048) bedroom: the plain teddy
C8 = coll("SET8")
plane("Floor8", 6, 6, M_FLOOR, (X8, 0, 0), c=C8, uv=0.5)
# back wall with a window hole (x -0.6..0.6, z 0.9..2.0) at y=1.6
for nm, sx, sz, cx_, cz_ in (("WallL", 2.4, 3.0, -1.8, 1.5), ("WallR", 2.4, 3.0, 1.8, 1.5), ("WallB", 1.2, 0.9, 0, 0.45), ("WallT", 1.2, 1.0, 0, 2.5)):
    plane(nm, sx, sz, M_WALL, (X8 + cx_, 1.6, cz_), rot=(90, 0, 0), c=C8, uv=0.6)
plane("WallSide", 4.0, 3.0, M_WALL, (X8 - 2.2, -0.4, 1.5), rot=(90, 0, 90), c=C8, uv=0.6)
M_FRAME = flat("WindowFrame", "#F2F2EC", 0.35)
for nm, sx, sz, cx_, cz_ in (("FrL", 0.06, 1.1, -0.6, 1.45), ("FrR", 0.06, 1.1, 0.6, 1.45), ("FrT", 1.26, 0.06, 0, 2.0), ("FrB", 1.26, 0.08, 0, 0.9), ("FrM", 0.04, 1.1, 0, 1.45)):
    plane(nm, sx, sz, M_FRAME, (X8 + cx_, 1.58, cz_), rot=(90, 0, 0), c=C8)
forest(X8, 40, 20, 30, 10, c=C8)
plane("Grass8", 120, 80, M_GRASS, (X8, 45, -0.5), c=C8, uv=0.1)
al = bpy.data.lights.new("RoomFill", 'AREA'); al.energy = 220; al.size = 2.0; al.color = (1.0, 0.92, 0.82)
alo = bpy.data.objects.new("RoomFill", al); C8.objects.link(alo); alo.location = (X8 + 1.0, -1.2, 2.6); alo.rotation_euler = (r(40), 0, r(30))
kid8, kid8_arm = boy("Kid8", C8, 1.0)
kid8.location = (X8 + 0.05, 0.55, 0); kid8.rotation_euler = (0, 0, r(180))
HUGT = mirror({"arm_stretch.l": (0.35, -0.6, -0.7), "forearm_stretch.l": (-0.75, -0.55, 0.35)})
HUGT2 = {"c_spine_01.x": (0.06, 0.0, 1), **HUGT}
HUGT = {"c_spine_01.x": (-0.06, 0.0, 1), **HUGT}
baim(kid8, kid8_arm, 2659, HUGT); baim(kid8, kid8_arm, 2850, HUGT2); baim(kid8, kid8_arm, 3048, HUGT)
teddy = imp("teddy", 0.36, c=C8)
teddy.parent = kid8; teddy.location = (0.13, -0.14, 0.74); teddy.rotation_euler = (0, r(-10), r(75))
ck(2659, (X8 + 0.1, -1.4, 1.35), (X8 + 0.05, 1.6, 1.75), 32)
ck(2760, (X8 + 0.15, -1.2, 1.15), (X8 + 0.05, 0.4, 0.75), 35)
ck(2900, (X8 - 0.2, -0.75, 1.1), (X8 - 0.1, 0.45, 0.95), 40)
ck(3048, (X8 - 0.38, -0.42, 1.12), (X8 - 0.15, 0.45, 1.0), 45)

# ================================================================ SHOT 9-10 (f3049-3744) study: the father writes; push into the ink
C9 = coll("SET9")
plane("Floor9", 6, 6, M_FLOOR, (X9, 0, 0), c=C9, uv=0.5)
for nm, sx, sz, cx_, cz_ in (("W9L", 2.4, 3.0, -1.8, 1.5), ("W9R", 2.4, 3.0, 1.8, 1.5), ("W9B", 1.2, 0.95, 0, 0.475), ("W9T", 1.2, 1.0, 0, 2.5)):
    plane(nm, sx, sz, M_WALL, (X9 + cx_, 1.4, cz_), rot=(90, 0, 0), c=C9, uv=0.6)
for nm, sx, sz, cx_, cz_ in (("F9L", 0.06, 1.1, -0.6, 1.5), ("F9R", 0.06, 1.1, 0.6, 1.5), ("F9T", 1.26, 0.06, 0, 2.0), ("F9B", 1.26, 0.08, 0, 0.95)):
    plane(nm, sx, sz, M_FRAME, (X9 + cx_, 1.38, cz_), rot=(90, 0, 0), c=C9)
forest(X9, 40, 20, 30, 10, c=C9)
plane("Grass9", 120, 80, M_GRASS, (X9, 45, -0.5), c=C9, uv=0.1)
deskp = imp("desk", 1.06, c=C9, join=False)
for o in deskp: o.location = (X9, 0.55, 0)
lampL = bpy.data.lights.new("DeskLamp", 'POINT'); lampL.energy = 25; lampL.color = (1.0, 0.75, 0.45); lampL.shadow_soft_size = 0.05
lo = bpy.data.objects.new("DeskLamp", lampL); C9.objects.link(lo); lo.location = (X9 - 0.27, 0.55 + 0.44, 0.98)
al9 = bpy.data.lights.new("StudyFill", 'AREA'); al9.energy = 180; al9.size = 2.0; al9.color = (1.0, 0.92, 0.82)
al9o = bpy.data.objects.new("StudyFill", al9); C9.objects.link(al9o); al9o.location = (X9 + 1.2, -1.0, 2.5); al9o.rotation_euler = (r(40), 0, r(40))
SEAT = 0.40
SITW = P(thighL=(88, 0, 0), thighR=(88, 0, 0), shinL=(-86, 0, 0), shinR=(-86, 0, 0), spine1=(8, 0, 0), chest=(6, 0, 0), head=(18, 0, 0),
         upperarmR=(38, 0, -6), forearmR=(62, 0, 0), upperarmL=(34, 0, 8), forearmL=(66, 0, 0))
SITW2 = dict(SITW); SITW2["forearmR"] = (58, 0, 0); SITW2["upperarmR"] = (40, -6, -6)
SITLOOK = dict(SITW); SITLOOK["head"] = (10, -22, 0)
hip_z = father.data.bones["hips"].head_local.z
pose(father, 3049, SITW, root=((X9 + 0.02, 0.17, SEAT - hip_z + 0.06), 180))
for f in range(3049, 3200, 25): pose(father, f, SITW if (f // 25) % 2 == 0 else SITW2)
pose(father, 3215, SITLOOK); pose(father, 3250, SITLOOK); pose(father, 3275, SITW); pose(father, 3342, SITW)
keyhold(father, [(3049, 3342)])
# pen in the right hand (bone parented)
pen = imp("pen", 0.11, axis=2, c=C9, maxv=10000)
pen.parent = father; pen.parent_type = 'BONE'; pen.parent_bone = "handR"
pen.location = (0.0, -0.02, 0.0); pen.rotation_euler = (r(-60), 0, 0)
keyhold(pen, [(3049, 3342)])
teddy9 = inst(teddy, (X9 + 0.5, 0.86, 0.78), 90, 1.0, C9); teddy9.parent = None
teddy9.location = (X9 + 0.5, 0.86, 0.78); teddy9.rotation_mode = "XYZ"; teddy9.rotation_euler = (0, 0, r(-135))
# the page: ink sketch of the real bear + handwritten title
sk = f"{D}/assets/sketch.png"
M_PAGE = bpy.data.materials.new("Page"); nt = M_PAGE.node_tree; Nn = nt.nodes; bs = Nn["Principled BSDF"]
bs.inputs["Roughness"].default_value = 0.6
pc = Nn.new("ShaderNodeRGB"); pc.outputs[0].default_value = hexc("#F6EBD2")
if os.path.exists(sk):
    ti = Nn.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(sk); ti.extension = 'CLIP'
    mx = Nn.new("ShaderNodeMix"); mx.data_type = 'RGBA'
    nt.links.new(ti.outputs["Alpha"], mx.inputs[0]); nt.links.new(pc.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = hexc("#14254A")
    nt.links.new(mx.outputs[2], bs.inputs["Base Color"])
    rr = Nn.new("ShaderNodeMapRange"); rr.inputs[3].default_value = 0.6; rr.inputs[4].default_value = 0.12
    nt.links.new(ti.outputs["Alpha"], rr.inputs[0]); nt.links.new(rr.outputs[0], bs.inputs["Roughness"])
else:
    nt.links.new(pc.outputs[0], bs.inputs["Base Color"])
page = plane("Page", 0.21, 0.297, M_PAGE, (X9 + 0.02, 0.66, 0.785), rot=(0, 0, 0), c=C9)
for l in page.data.uv_layers[0].data: l.uv = (l.uv[0] / 0.21, l.uv[1] / 0.297)
title = text_obj("PageTitle", "Winnie", 0.026, M_INK, (X9 + 0.02, 0.578, 0.787), rot=(0, 0, 0), font=FONT_HAND, c=C9)
# loose pages that flutter (f3280-3342)
loose = []
for i in range(3):
    lp = plane(f"Loose{i}", 0.21, 0.297, M_PAPER, (X9 + 0.30 + i * 0.03, 0.72, 0.786 + i * 0.002), c=C9)
    lp.keyframe_insert("rotation_euler", frame=3275); lp.keyframe_insert("location", frame=3275)
    lp.location = (X9 + 0.36 + i * 0.08, 0.70 - i * 0.03, 0.88 + i * 0.07); lp.rotation_euler = (r(30 + i * 15), r(-20 - 10 * i), r(30 * i))
    lp.keyframe_insert("rotation_euler", frame=3330); lp.keyframe_insert("location", frame=3330)
    lp.location = (X9 + 0.38 + i * 0.07, 0.74 - i * 0.02, 0.787 + i * 0.002); lp.rotation_euler = (0, 0, r(20 * i))
    lp.keyframe_insert("rotation_euler", frame=3380); lp.keyframe_insert("location", frame=3380)
    loose.append(lp)
# logo stamp on the page (f3600+)
logo = f"/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_dark.png"
M_LOGO = bpy.data.materials.new("Logo"); nt = M_LOGO.node_tree; Nn = nt.nodes; bs = Nn["Principled BSDF"]
li = Nn.new("ShaderNodeTexImage"); li.image = bpy.data.images.load(logo)
nt.links.new(li.outputs[0], bs.inputs["Base Color"]); nt.links.new(li.outputs["Alpha"], bs.inputs["Alpha"])
iw, ih = li.image.size
lg = plane("LogoStamp", 0.11, 0.11 * ih / max(iw, 1), M_LOGO, (X9 + 0.02, 0.538, 0.7875), c=C9)
for l in lg.data.uv_layers[0].data: l.uv = (l.uv[0] / 0.11, l.uv[1] / (0.11 * ih / max(iw, 1)))
lg.scale = (0.01, 0.01, 1); lg.keyframe_insert("scale", frame=3599)
lg.scale = (1.15, 1.15, 1); lg.keyframe_insert("scale", frame=3608); lg.scale = (1, 1, 1); lg.keyframe_insert("scale", frame=3616)
keyhold(lg, [(3600, 3744)])
ck(3049, (X9 - 0.6, -0.55, 1.6), (X9 + 0.05, 0.7, 0.85), 35)
ck(3200, (X9 - 0.72, -0.2, 1.5), (X9 + 0.08, 0.72, 0.84), 35)
ck(3342, (X9 - 0.4, 0.35, 1.3), (X9 + 0.03, 0.66, 0.79), 40)
ck(3343, (X9 - 0.4, 0.35, 1.3), (X9 + 0.03, 0.66, 0.79), 40)
ck(3600, (X9 + 0.045, 0.56, 1.26), (X9 + 0.04, 0.625, 0.785), 45)
ck(3744, (X9 + 0.045, 0.57, 1.22), (X9 + 0.04, 0.625, 0.785), 45)
# hide the father during the final push (camera passes his head)
# helmet: fit in world at a rest-pose frame, then bone-parent to the head (keeps the world fit)
sc.frame_set(1291); bpy.context.view_layer.update()
hb_ = leo.pose.bones["head"]; hw = leo.matrix_world @ hb_.head; tw = leo.matrix_world @ hb_.tail
helmet.parent = leo; helmet.parent_type = 'BONE'; helmet.parent_bone = "head"
helmet.matrix_world = Matrix.Translation((hw.x, hw.y + 0.005, tw.z - 0.15)) @ Matrix.Rotation(leo.rotation_euler.z, 4, 'Z') @ Matrix.Scale(1.12, 4)
keyhold(leo, [(757, 1083), (1291, 1800)])
keyhold(hunter, [(1, 756)])
for o in (cam, tgt): pass
# character root moves happen only at cuts: hold them (no drift/spin between shots)
for rr in (leo, keeper, father):
    for fc in objcurves(rr):
        if fc.data_path in ("location", "rotation_euler"):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
