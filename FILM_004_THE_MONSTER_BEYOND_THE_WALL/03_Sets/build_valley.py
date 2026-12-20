"""FILM_004 set: THE VALLEY BEYOND THE WALL - wall exterior + gate, causeway, grassland, forest, mountains, and the
settlement's rock alcove on the valley flank (shots 210 aerial, 430 gate exterior, 470 crane over the canopy).
    ./run.sh build_valley.py [ids...] [--save]          (from 03_Sets/)
Geography (03_Sets/LAYOUT.txt): imperial wall E-W along y=0 (city to the south), single gate at x=0, 80 m wall,
gate leaves 25 m. Road runs north (+Y): grassland to y~1150, forest beyond; monument clearing ~y 3500; the hidden
settlement in the overhanging limestone alcove at (1800, 5200) on the east flank. Mountains both sides.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Euler, noise
import lib04 as L

A = L.args()
IDS = [a for a in A if a.isdigit()] or ["210", "430", "470"]

sc = L.reset()
L.render_settings(samples=int(os.environ.get("SAMPLES", 64)))
M = L.kit_materials()
set_col = L.collection("VALLEY_SET"); L.use(set_col)
rnd = random.Random(21)
WALL_H, GATE_H, GATE_W = 80.0, 25.0, 17.0
FOREST_Y = 1150.0
SETTLE = Vector((1800, 5200, 0))

M["wall"] = L.tex_mat("wall", "large_sandstone_blocks_01", scale=7.0, tint=(1.0, 0.95, 0.86), sat=0.35, val=1.2,
                      bump=0.9, moss=0.12, moss_color=L.PAL["moss"], hue_var=0.45)
M["wall_trim"] = L.tex_mat("wall_trim", "castle_wall_varriation", scale=3.0, tint=(1.0, 0.95, 0.88), sat=0.3, val=1.15, bump=0.9, hue_var=0.2)
M["iron"] = L.tex_mat("gate_iron", "rock_pitted_mossy", scale=2.0, tint=(0.25, 0.24, 0.24), sat=0.2, val=0.6, bump=0.8, rough=0.55)
M["bronze"] = L.flat_mat("bronze", (0.35, 0.22, 0.09), rough=0.35, metal=1.0)
M["timber"] = L.tex_mat("gate_timber", "dark_wooden_planks", scale=3.0, tint=(0.55, 0.45, 0.38), sat=0.6, val=0.8, bump=0.8)
M["road_v"] = L.mix_mat("road_v", "cobblestone_floor_04", "mud_forest", tintA=(0.9, 0.88, 0.85), tintB=(0.75, 0.72, 0.68),
                        scale=0.05, lo=0.48, hi=0.56)


def mountain_mat():
    m = bpy.data.materials.new("mountain"); m.use_nodes = True
    N = m.node_tree.nodes; Lk = m.node_tree.links; b = N["Principled BSDF"]
    geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ"); Lk.new(geo.outputs["Normal"], sep.inputs[0])
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.004
    nz.inputs["Detail"].default_value = 8; Lk.new(tc.outputs["Object"], nz.inputs[0])
    add = N.new("ShaderNodeMath"); add.operation = "MULTIPLY_ADD"; add.inputs[1].default_value = 0.25
    Lk.new(nz.outputs[0], add.inputs[0]); Lk.new(sep.outputs[2], add.inputs[2])
    ramp = N.new("ShaderNodeValToRGB"); e = ramp.color_ramp.elements
    e[0].position = 0.86; e[0].color = (0.13, 0.13, 0.135, 1)      # slate rock on steep faces
    e[1].position = 0.98; e[1].color = (0.045, 0.07, 0.035, 1)     # forest / grass on gentle slopes
    Lk.new(add.outputs[0], ramp.inputs[0]); Lk.new(ramp.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.6
    nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 0.05; nz2.inputs["Detail"].default_value = 10
    Lk.new(tc.outputs["Object"], nz2.inputs[0]); Lk.new(nz2.outputs[0], bump.inputs["Height"]); Lk.new(bump.outputs[0], b.inputs["Normal"])
    return m


def ridge(x, y, s, seed):
    return 1 - abs(L.fbm(x, y, s, 5, seed))


def height(x, y):
    # valley floor ~0 around the road, mountains rise at |x| > 2.2 km and far north; city plain south of the wall
    vx = abs(x - 300 * math.sin(y * 0.00035))
    m = max(0.0, (vx - 1100) / 1800); m = min(1.6, m) ** 1.4
    north = max(0.0, (y - 9000) / 3000) ** 1.4
    hills = L.fbm(x, y, 0.0008, 4, 2) * 40 + L.fbm(x, y, 0.004, 3, 3) * 6
    mtn = (ridge(x, y, 0.00035, 5) ** 2 * 1800 + L.fbm(x, y, 0.0015, 4, 6) * 250) * (m + north)
    h = hills * (0.4 + 0.6 * min(1, vx / 1500)) + mtn
    d = abs(x - road_x(y))
    if y > 0:
        k = min(1, max(0, (d - 8) / 120)); h = h * k + (L.fbm(0, y, 0.0008, 3, 2) * 40 * 0.4) * (1 - k)
    if y < 60:  # flatten the plain around the wall / city (mountains remain beyond it)
        k = min(1, max(0, (60 - y) / 60)) * min(1, max(0, (y + 2600) / 900)) * (1 - min(1, max(0, (vx - 1300) / 900)))
        h *= (1 - k)
    return h


def road_x(y):
    return 40 * math.sin(y * 0.0011) + 12 * math.sin(y * 0.004)


# terrain: near (fine) + far (coarse) tiles
near = L.terrain("ground_near", 3000, 300, height, M["ground"], loc=(0, 1400, 0))
def field_mat():
    """Grassland read from the air: big painted value shapes (two noise scales) over a grass texture."""
    m = L.tex_mat("grassland", "leafy_grass", scale=4.0, tint=(0.55, 0.62, 0.42), sat=0.6, val=0.6, bump=0.5)
    N = m.node_tree.nodes; Lk = m.node_tree.links; b = N["Principled BSDF"]
    src = b.inputs["Base Color"].links[0].from_socket
    tc = N.new("ShaderNodeTexCoord")
    n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 0.004; n1.inputs["Detail"].default_value = 4
    n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 0.03; n2.inputs["Detail"].default_value = 3
    Lk.new(tc.outputs["Object"], n1.inputs[0]); Lk.new(tc.outputs["Object"], n2.inputs[0])
    mx = N.new("ShaderNodeMath"); mx.operation = "MULTIPLY_ADD"; mx.inputs[1].default_value = 0.5
    Lk.new(n2.outputs[0], mx.inputs[0]); Lk.new(n1.outputs[0], mx.inputs[2])
    rp = N.new("ShaderNodeValToRGB"); e = rp.color_ramp.elements
    e[0].position = 0.55; e[0].color = (0.035, 0.05, 0.02, 1); e[1].position = 0.9; e[1].color = (0.16, 0.15, 0.07, 1)
    Lk.new(mx.outputs[0], rp.inputs[0])
    ov = N.new("ShaderNodeMix"); ov.data_type = "RGBA"; ov.blend_type = "OVERLAY"; ov.inputs[0].default_value = 0.85
    Lk.new(rp.outputs[0], ov.inputs[6]); Lk.new(src, ov.inputs[7])
    Lk.new(ov.outputs[2], b.inputs["Base Color"])
    return m


grassm = field_mat()
near.data.materials.clear(); near.data.materials.append(grassm)
far = L.terrain("ground_far", 24000, 360, lambda x, y: height(x, y) - (0.6 if abs(x) < 1600 and -100 < y < 2900 else 0), mountain_mat(), loc=(0, 6000, 0))

# road: causeway ribbon from the gate north
bm = bmesh.new(); rows = []
for i in range(0, 801):
    y = 2 + i * 5.0; c = road_x(y); w = 9.0 if y < 300 else 7.0
    rows.append([bm.verts.new((c - w / 2 + w * j / 4, y, height(c, y) + 0.15)) for j in range(5)])
for i in range(len(rows) - 1):
    for j in range(4):
        if rows[i][j].co.y > 200 and L.fbm(rows[i][j].co.x, rows[i][j].co.y, 0.08, 2, 3) > 0.35: continue
        bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
road = L.mesh_obj("causeway", bm, M["road_v"])

# ---------------------------------------------------------------- the imperial wall (exterior face, north side)
wall = L.collection("VALLEY_WALL"); L.use(wall)
WX = 7000.0
L.box("wall_body", (0, -14, WALL_H / 2), (2 * WX, 28, WALL_H), M["wall"])
L.box("wall_plinth", (0, 1.5, 4), (2 * WX, 6, 8), M["wall_trim"], bevel=0.3)
L.box("wall_string", (0, 0.7, WALL_H - 8), (2 * WX, 2.0, 2.0), M["wall_trim"])
for k in range(-175, 176):         # buttresses every 40 m, crenellations
    x = k * 40.0
    if abs(x) < 45: continue
    L.box(f"butt{k}", (x, 3, WALL_H * 0.45), (7, 8, WALL_H * 0.9), M["wall"], bevel=0.2)
    if abs(x) < 2600:
        for j in range(4):
            L.box(f"cren{k}_{j}", (x + j * 10 - 15, -1, WALL_H + 2.2), (5, 4, 4.4), M["wall_trim"])
# wall-face detail that reads at distance: string courses, arrow slits, machicolation corbels, weathering bands
SLIT = L.flat_mat("slit", (0.015, 0.014, 0.013), 0.9)
STAIN = L.flat_mat("wall_stain", (0.32, 0.29, 0.25), 0.95, noise_var=0.4, noise_scale=0.05)
for zc in (20.0, 42.0, 62.0):
    L.box(f"course{zc}", (0, 0.6, zc), (2 * WX, 1.4, 1.2), M["wall_trim"])
for k in range(-60, 61):
    x = k * 40.0 + 20
    if abs(x) < 60: continue
    for zr in (30.0, 52.0, 70.0):
        L.box(f"slit{k}_{zr}", (x, 0.15, zr), (0.9, 0.5, 3.2), SLIT)
    for j in range(8):
        L.box(f"corbel{k}_{j}", (x - 17.5 + j * 5, 0.9, WALL_H - 3.0), (1.4, 2.0, 2.4), M["wall_trim"])
for k in range(-40, 41):   # dark rain streaks under the parapet (value break-up at distance)
    x = k * 40.0 + rnd.uniform(-10, 10)
    if abs(x) < 50: continue
    L.box(f"stain{k}", (x, 0.12, WALL_H - 18), (rnd.uniform(4, 10), 0.3, rnd.uniform(14, 30)), STAIN)
for k in range(-14, 15):            # towers every 500 m
    x = k * 500.0
    if abs(x) < 10: continue
    L.box(f"tower{k}", (x, -6, WALL_H * 0.6), (34, 40, WALL_H * 1.2), M["wall"], bevel=0.5)
    L.box(f"towercap{k}", (x, -6, WALL_H * 1.2 + 2.5), (38, 44, 5), M["wall_trim"], bevel=0.3)
    for zr in (40.0, 60.0, 80.0):
        L.box(f"tslit{k}_{zr}", (x, 14.2, zr), (1.2, 0.5, 4.0), SLIT)

# gatehouse: projecting mass, layered recessed arches, closing iron leaves, crest relief
GH_W, GH_D = 70.0, 20.0
REC = GATE_W / 2 + 13.0          # half-width of the stepped recess
for sgn in (-1, 1):
    w_ = GH_W / 2 - REC
    L.box(f"gatehouse_{sgn}", (sgn * (REC + w_ / 2), GH_D / 2 - 2, (WALL_H + 14) / 2), (w_, GH_D, WALL_H + 14), M["wall"], bevel=0.4)
L.box("gatehouse_top", (0, GH_D / 2 - 2, (WALL_H + 14 + GATE_H + 18) / 2), (2 * REC, GH_D, WALL_H + 14 - GATE_H - 18), M["wall"])
L.box("gatehouse_cap", (0, GH_D / 2 - 2, WALL_H + 15), (GH_W + 4, GH_D + 4, 3), M["wall_trim"], bevel=0.2)
L.box("recess_floor", (0, GH_D / 2 - 2, 0.3), (2 * REC, GH_D, 0.6), M["wall_trim"])


def arch_frame(name, w, h, depth, y, thick, mat, n=40):
    """Round-headed arch frame as ONE solid mesh: jambs + semicircular ring, extruded `depth` along Y."""
    r = w / 2; spring = h - r
    bm = bmesh.new()
    prof = []   # (x, z) inner -> outer pairs along the opening outline, left foot -> right foot
    prof.append(((-r, 0.0), (-r - thick, 0.0)))
    for i in range(n + 1):
        a = math.pi - math.pi * i / n
        prof.append(((math.cos(a) * r, spring + math.sin(a) * r), (math.cos(a) * (r + thick), spring + math.sin(a) * (r + thick))))
    prof.append(((r, 0.0), (r + thick, 0.0)))
    rows = []
    for (xi, zi), (xo, zo) in prof:
        rows.append([bm.verts.new((xi, y - depth / 2, zi)), bm.verts.new((xo, y - depth / 2, zo)),
                     bm.verts.new((xo, y + depth / 2, zo)), bm.verts.new((xi, y + depth / 2, zi))])
    for i in range(len(rows) - 1):
        a_, b_ = rows[i], rows[i + 1]
        for k in range(4):
            bm.faces.new((a_[k], a_[(k + 1) % 4], b_[(k + 1) % 4], b_[k]))
    bm.faces.new(rows[0]); bm.faces.new(list(reversed(rows[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = L.mesh_obj(name, bm, mat, smooth=False)
    return o


for k, (w, h, y, th) in enumerate([(GATE_W + 18, GATE_H + 18, GH_D - 3.5, 4.6), (GATE_W + 10, GATE_H + 10, GH_D - 7.5, 4.0),
                                    (GATE_W + 3, GATE_H + 3, GH_D - 11.0, 3.6)]):
    arch_frame(f"arch{k}", w, h, 7.0 if k < 2 else 3.0, y, th, M["wall_trim"])
    # fill between the arch and the recess sides / top so the steps read as solid masonry
    rr = w / 2 + th
    for sgn in (-1, 1):
        L.box(f"step{k}_{sgn}", (sgn * (rr + (REC - rr) / 2), y, (GATE_H + 18) / 2), (max(0.1, REC - rr), 7.0 if k < 2 else 3.0, GATE_H + 18), M["wall"])
    L.box(f"steptop{k}", (0, y, (h + th + GATE_H + 18) / 2 + 0.0), (2 * REC, 7.0 if k < 2 else 3.0, max(0.1, GATE_H + 18 - h - th) + 0.2), M["wall"])
GATE_GAP = [2.4]


def gate_leaves(gap):
    """Two iron-strapped timber leaves, `gap` m open in the middle (they close in 430)."""
    lw = (GATE_W + 3) / 2; yl = GH_D - 13.5
    for sgn in (-1, 1):
        x = sgn * (gap / 2 + lw / 2)
        L.box(f"leaf{sgn}", (x, yl, (GATE_H + 2) / 2), (lw, 1.2, GATE_H + 2), M["timber"])
        for j in range(7):
            L.box(f"strap{sgn}_{j}", (x, yl + 0.7, 1.5 + j * 3.9), (lw, 0.25, 0.55), M["iron"])
        for j in range(36):
            L.cyl(f"stud{sgn}_{j}", (x - lw / 2 + 0.8 + (j % 6) * (lw - 1.6) / 5, yl + 0.75, 3.3 + (j // 6) * 3.9), 0.16, 0.2,
                  M["bronze"], rot=(math.pi / 2, 0, 0), verts=8)
    L.box("gate_beyond", (0, yl - 6, GATE_H / 2), (GATE_W + 3, 1, GATE_H + 3), L.flat_mat("city_glow", (1, 0.75, 0.45), emit=2.5, emit_color=(1, 0.72, 0.42)))


def crest(loc, r, mat, depth=0.6):
    """Imperial crest relief (design_briefs): closed two-leaf gate under a half sun with seven rays, in a circle."""
    parts = [L.cyl("crest_ring", loc, r, depth, mat, rot=(math.pi / 2, 0, 0), verts=48)]
    inner = L.cyl("crest_field", (loc[0], loc[1] + depth * 0.4, loc[2]), r * 0.86, depth, L.flat_mat("crest_field", (0.12, 0.08, 0.04), 0.5, 0.6), rot=(math.pi / 2, 0, 0), verts=48)
    y = loc[1] + depth * 0.7
    parts.append(L.box("crest_gateL", (loc[0] - r * 0.18, y, loc[2] - r * 0.28), (r * 0.34, depth, r * 0.6), mat))
    parts.append(L.box("crest_gateR", (loc[0] + r * 0.18, y, loc[2] - r * 0.28), (r * 0.34, depth, r * 0.6), mat))
    parts.append(L.cyl("crest_sun", (loc[0], y, loc[2] + r * 0.05), r * 0.22, depth, mat, rot=(math.pi / 2, 0, 0), verts=32))
    for i in range(7):
        a = math.pi * (i + 0.5) / 7
        o = L.box(f"crest_ray{i}", (loc[0] + math.cos(a) * r * 0.48, y, loc[2] + r * 0.05 + math.sin(a) * r * 0.48), (r * 0.07, depth, r * 0.32), mat)
        o.rotation_euler.y = math.pi / 2 - a
        parts.append(o)
    return parts


crest((0, GH_D - 1.8, GATE_H + 31), 6.0, M["bronze"])

# a few colossal city towers glimpsed above the wall (mattes-level detail)
for k in range(9):
    x = rnd.uniform(-900, 900); y = rnd.uniform(-500, -150); h = rnd.uniform(110, 170)
    L.box(f"city_tower{k}", (x, y, h / 2), (rnd.uniform(18, 30), rnd.uniform(18, 30), h), M["wall"], bevel=0.5)
    L.cyl(f"city_roof{k}", (x, y, h + 8), 16, 16, L.flat_mat("terracotta", (0.35, 0.12, 0.06), 0.7), r2=0.5, verts=4)

# ---------------------------------------------------------------- forest (km scale): crowns as instances
veg = L.collection("VALLEY_FOREST"); L.use(veg)
M["leaf_warm"] = L.foliage_mat("leaf_warm", (0.09, 0.05, 0.02), (0.32, 0.17, 0.05), 0.25)
M2 = dict(M); M2["leaf"] = M["leaf_warm"]
MT = [L.mid_tree_proto(f"VT{k}", M, height=rnd.uniform(40, 55), seed=60 + k) for k in range(4)]
MT.append(L.mid_tree_proto("VTW", M2, height=46, seed=66))


def forest_area(r):
    x = r.uniform(-1600, 2600); y = r.uniform(FOREST_Y + r.uniform(-40, 60), 7000)
    if abs(x - road_x(y)) < 12: return None
    if (Vector((x, y)) - SETTLE.xy).length < 330: return None
    if height(x, y) > 420: return None
    return (x, y)


pts = L.scatter_points(30000, forest_area, seed=9)
for i, (x, y) in enumerate(pts):
    z = height(x, y)
    L.instance(MT[4] if i % 23 == 0 else MT[i % 4], (x, y, z), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.8, 1.25))
# scattered trees + boulders in the grassland
copses = L.scatter_points(26, lambda r: (lambda x, y: (x, y) if abs(x - road_x(y)) > 70 else None)(r.uniform(-1300, 1300), r.uniform(250, FOREST_Y - 80)), seed=10, min_d=160)
copses += [(road_x(760) - 90, 770), (road_x(780) + 110, 800)]   # foreground copses for scale in 210
for i, (cx, cy) in enumerate(copses):
    for j in range(rnd.randint(8, 18)):
        x, y = cx + rnd.gauss(0, 26), cy + rnd.gauss(0, 26)
        L.instance(MT[(i + j) % 5], (x, y, height(x, y)), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.7, 1.1))
BOULDER = L.prop_proto("mossy_boulder.glb", height=3.0, grade=(0.5, 0.75, (0.85, 0.9, 0.85)))
for i, (x, y) in enumerate(L.scatter_points(120, lambda r: (lambda x, y: (x, y) if abs(x - road_x(y)) > 12 else None)(r.uniform(-900, 900), r.uniform(150, FOREST_Y)), seed=12, min_d=20)):
    L.instance(BOULDER, (x, y, height(x, y) - 0.5), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(1.0, 3.5))
GRASS = L.bush_proto("VGRASS", {"fern": L.foliage_mat("vgrass", (0.04, 0.05, 0.02), (0.09, 0.1, 0.045), 0.2, 3.0)}, size=0.9, seed=7, mat="fern")
for i, (x, y) in enumerate(L.scatter_points(9000, lambda r: (lambda x, y: (x, y) if abs(x - road_x(y)) > 6 else None)(r.uniform(-160, 160), r.uniform(10, 900)), seed=11)):
    L.instance(GRASS, (x, y, height(x, y)), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.6, 1.8))

# ---------------------------------------------------------------- the settlement's rock alcove on the east flank
alc = L.collection("VALLEY_ALCOVE"); L.use(alc)
M["limestone"] = L.tex_mat("limestone", "rock_pitted_mossy", scale=60.0, tint=(0.42, 0.42, 0.44), sat=0.2, val=1.0, bump=1.0,
                           moss=0.35, moss_color=L.PAL["moss"], hue_var=0.5)
hz = height(SETTLE.x, SETTLE.y)
# the overhang: one sculpted rock mass whose flattened underside hangs ~180 m above the village, resting on two
# rock buttresses and merging into the mountain flank behind (east)
L.blob("alcove_roof", (SETTLE.x + 120, SETTLE.y + 120, hz + 300), 1.0, M["limestone"], subdiv=5, amp=0.28, freq=1.6, seed=91,
       squash=(520, 420, 190), flat_bottom=-105)
L.blob("alcove_leg_n", (SETTLE.x - 60, SETTLE.y + 360, hz + 120), 1.0, M["limestone"], subdiv=4, amp=0.3, freq=1.8, seed=92, squash=(170, 150, 230))
L.blob("alcove_leg_s", (SETTLE.x + 140, SETTLE.y - 260, hz + 110), 1.0, M["limestone"], subdiv=4, amp=0.3, freq=1.8, seed=93, squash=(160, 140, 220))
L.blob("alcove_back", (SETTLE.x + 420, SETTLE.y + 80, hz + 160), 1.0, M["limestone"], subdiv=4, amp=0.3, freq=1.6, seed=94, squash=(260, 420, 300))
bm = bmesh.new()
bm.free()
GLOW = L.flat_mat("village_glow", (1, 0.6, 0.25), emit=40, emit_color=(1.0, 0.52, 0.2))
for k in range(220):   # the village's lights under the rock
    a = rnd.uniform(0, 6.28); r = rnd.uniform(0, 220) ** 1.0
    x, y = SETTLE.x + math.cos(a) * r * 0.9, SETTLE.y + math.sin(a) * r * 0.7 + 40
    z = height(SETTLE.x, SETTLE.y) + rnd.choice((2, 4, 8, 15, 25, 35))
    L.blob(f"vlight{k}", (x, y, z), rnd.uniform(0.6, 1.4), GLOW, subdiv=1, amp=0.1, seed=k)
for k in range(8):
    a = rnd.uniform(0, 6.28); r = rnd.uniform(0, 150)
    L.point(f"vpool{k}", (SETTLE.x + math.cos(a) * r, SETTLE.y + math.sin(a) * r * 0.7 + 40, height(SETTLE.x, SETTLE.y) + 20), 1.5e6, (1, 0.55, 0.22), radius=12)

# ---------------------------------------------------------------- light
L.use(set_col)
SUN = L.sun("sun", (60, 0, 160), 3.0, (1, 0.92, 0.8), angle=1.5)
L.world_sky("kloofendal_overcast_puresky.hdr", strength=1.0, sat=0.6, tint=(0.9, 0.95, 1.0), rot_z=0)

story = L.collection("VALLEY_STORY"); L.use(story)
WAGON = L.prop_proto("tribute_wagon.glb", length=7.5, grade=(0.8, 0.9, (1, 0.97, 0.95)))
SETUPS = {}


def shot(fn):
    SETUPS[fn.__name__.split("_")[1]] = fn
    return fn


def horses(x, y, rz):
    """Two draught horses ahead of a wagon (linked copies of the mare)."""
    root, cols = L.append_char("horse_mare.blend", (0, 0, 0))
    meshes = [o for c in cols if c for o in c.all_objects if o.type == "MESH"]
    d = Vector((math.cos(rz), math.sin(rz), 0)); side = Vector((-d.y, d.x, 0))
    for k, sgn in enumerate((-1, 1)):
        for mo in meshes:
            o = bpy.data.objects.new("horse", mo.data); L.link(o)
            o.matrix_world = mo.matrix_world.copy()
            p = Vector((x, y, 0)) + d * 6.2 + side * sgn * 0.8
            o.location = (p.x, p.y, height(p.x, p.y)); o.rotation_euler = (0, 0, rz)
    for c in cols:
        if c:
            for o in list(c.all_objects): bpy.data.objects.remove(o, do_unlink=True)


@shot
def s_210():
    # Extreme wide aerial over the forest edge looking back south: three carriages on the cracked road leaving the
    # grassland for the forest, the colossal wall receding behind, mountains closing in.
    L.mist(120, 4200)       # stronger aerial perspective: wall lighter/bluer than the foreground, mountains fade
    SUN.data.energy = 3.6; SUN.data.color = (1.0, 0.9, 0.76)
    SUN.rotation_euler = [math.radians(a) for a in (72, 0, 111)]   # low raking sun from the east: buttress shadows
    for k in range(3):
        y = 700 - k * 16; x = road_x(y)
        L.instance(WAGON, (x, y, height(x, y)), rot_z=math.radians(90), name=f"wagon{k}")
        horses(x, y, math.radians(90))
    y0 = 700
    return L.camera("210", (road_x(y0) - 28, y0 + 70, height(0, y0) + 24), (road_x(y0) + 10, 0, 58))


@shot
def s_430():
    # Low wide outside the gate, 24 mm: the leaves almost closed, warm city light in the gap; the boy alone.
    L.mist(300, 6000)
    gate_leaves(2.2)
    L.point("city_spill", (0, GH_D - 12, 6), 20000, (1.0, 0.7, 0.4), radius=3)
    SUN.data.energy = 1.2; SUN.rotation_euler = [math.radians(a) for a in (70, 0, 20)]
    L.append_char("sec_teen_exile.blend", (1.5, GH_D + 10, height(0, GH_D + 10)), rot_z=math.radians(-90))
    return L.camera("430", (6, GH_D + 44, 1.1), (0, GH_D, 13))


@shot
def s_470():
    # Crane above the canopy at golden hour: the creature in a gap below, the settlement's lights under the rock
    # alcove ahead (left), the imperial wall a pale line on the far right horizon.
    L.mist(300, 9000)
    SUN.data.energy = 4.5; SUN.data.color = (1.0, 0.62, 0.32); SUN.rotation_euler = [math.radians(a) for a in (78, 0, 250)]
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.45
    C = Vector((700, 3300, 0)); C.z = height(C.x, C.y) + 150
    d = (SETTLE - Vector((C.x, C.y, 0))); d.z = 0; d.normalize()
    bp = C + d * 420; bp.z = height(bp.x, bp.y)
    for o in veg.objects:   # a gap in the canopy round the creature
        if (Vector(o.location[:2]) - bp.xy).length < 85: o.hide_render = True
    L.beast((bp.x, bp.y, bp.z - 0.3), math.atan2(d.y, d.x), eye_glow=0.3)
    tgt = SETTLE + Vector((0, 0, height(SETTLE.x, SETTLE.y) + 60))
    return L.camera("470", C, tgt)


if not os.environ.get("NOCOMP"):
    L.comp(fog_color=(0.66, 0.71, 0.77), fog=0.8, bloom=0.5, vignette=0.25, lift=(0.99, 1.0, 1.02), gain=(1.03, 1.0, 0.97))
if "--save" in A:
    L.save("valley.blend")

base_objs = set(bpy.data.objects); base_cols = set(bpy.data.collections)
veg_state = {o.name: o.hide_render for o in veg.objects}
sun0 = (SUN.data.energy, tuple(SUN.data.color), tuple(SUN.rotation_euler))
for sid in IDS:
    cam = SETUPS[sid]()
    L.render_cam(cam)
    for o in list(bpy.data.objects):
        if o not in base_objs: bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections):
        if c not in base_cols: bpy.data.collections.remove(c)
    for o in veg.objects: o.hide_render = veg_state[o.name]
    SUN.data.energy, SUN.data.color, SUN.rotation_euler = sun0[0], sun0[1], sun0[2]
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = 1.0
