"""Set builders (cached by sb.open_set). Each builds one reusable location from real assets."""
import math, random, os, json
import bpy
import numpy as np
from mathutils import Vector as V
import tk as T
import tsets as TS


def room(name, x0, y0, x1, y1, h=2.7, wall="beige_wall_001", floor="wood_floor_worn", ceil=True, wscale=0.5, fscale=0.5,
         open_sides=("-y",), win=None, wall_tint=None):
    """A real-textured room box with selected sides left open for the camera. win: [(side, cx, cz, w, h)]."""
    wm = T.tex(wall, scale=wscale, tint=wall_tint, name=name + "_wall"); fm = T.tex(floor, scale=fscale, name=name + "_floor")
    t = 0.12; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; W, D = x1 - x0, y1 - y0
    T.box(name + "_floor", (cx, cy, -0.03), (W + 0.3, D + 0.3, 0.06), fm)
    sides = {"-y": ((cx, y0 - t / 2, h / 2), (W + 2 * t, t, h)), "+y": ((cx, y1 + t / 2, h / 2), (W + 2 * t, t, h)),
             "-x": ((x0 - t / 2, cy, h / 2), (t, D, h)), "+x": ((x1 + t / 2, cy, h / 2), (t, D, h))}
    for s, (c, sz) in sides.items():
        if s in open_sides:
            continue
        holes = [(hx, hz, hw, hh) for (ws, hx, hz, hw, hh) in (win or []) if ws == s]
        TS.wall_block(f"{name}_wall{s}", c, sz, wm, holes=holes)
    if ceil:
        T.box(name + "_ceil", (cx, cy, h + 0.03), (W + 0.3, D + 0.3, 0.06), T.mat("ceiling", (0.5, 0.48, 0.45), 0.9))
    T.box(name + "_base", (cx, y1 - 0.01, 0.05), (W, 0.02, 0.1), T.mat("skirting", (0.35, 0.3, 0.24), 0.5))


# ----------------------------------------------------------------------------------------------- TSP property
def build_TSP():
    TS.property_tsp(trees=120, police=0, vehicles=True, covered=True)


# ----------------------------------------------------------------------------------------------- SHD shed interior
def build_SHD():
    """Inside a storage building: plank walls, a concrete floor, steel shelving with cardboard boxes, pallets, and
    covered shapes on the floor and on pallets, tags hanging. Door opening on -y (daylight beyond)."""
    room("shd", -3.5, -2.5, 3.5, 2.5, h=2.8, wall="weathered_plank_siding", floor="concrete_floor_damaged_01", wscale=0.6,
         open_sides=(), win=[("-y", 0, 1.15, 2.4, 2.3), ("-x", 0.8, 1.8, 0.9, 0.55)], ceil=True)
    for k, x in enumerate((-2.6, -0.6, 1.4)):
        T.model("steel_frame_shelves_02", (x, 2.05, 0), 0, height=2.1)
    rng = random.Random(3)
    for i in range(10):
        x = rng.uniform(-3, 2.8); z = rng.choice([0.05, 0.75, 1.45])
        T.model("cardboard_box_01", (x, 2.05 + rng.uniform(-0.1, 0.1), z), rng.uniform(-10, 10), height=rng.uniform(0.25, 0.4))
    pal = T.tex("old_planks_02", scale=1.0, name="pallet_wood")
    for (x, y, rz) in ((-1.8, 0.4, 3), (1.2, 0.2, -4)):
        for k in range(5):
            T.box("pallet_slat", (x, y - 0.5 + k * 0.25, 0.13), (1.2, 0.12, 0.025), pal).rotation_euler.z = math.radians(rz)
        for k in (-0.5, 0, 0.5):
            T.box("pallet_runner", (x + k, y, 0.06), (0.1, 1.2, 0.1), pal)
    TS.cloth_tarp("shd_cov0", (-1.8, 0.4), 92, mat=TS.cloth_white(), gz=0.155, seed=1, size=(2.2, 1.4))
    TS.cloth_tarp("shd_cov1", (1.2, 0.2), 88, mat=TS.tarp_mat(), gz=0.155, seed=2, size=(2.2, 1.4))
    TS.cloth_tarp("shd_cov2", (-2.4, -1.4), 4, mat=TS.cloth_white(), gz=0.0, seed=3, size=(2.2, 1.4))
    TS.cloth_tarp("shd_cov3", (1.9, -1.5), -6, mat=TS.cloth_white("sheet_grey", (0.42, 0.41, 0.38)), gz=0.0, seed=4, size=(2.2, 1.4))
    for i, (x, y) in enumerate(((-0.9, 0.5), (2.1, 0.3), (-1.4, -1.0), (1.1, -1.1))):
        TS.tag(f"shd_tag{i}", (x, y, 0.33))
    T.model("metal_trash_can", (3.0, -1.9, 0), 0, height=0.7)
    T.model("rusted_spade_01", (3.2, 0.8, 0), 80, height=1.1)
    # the long wooden box (P1-33/34): plain pine, lid on, tag on the handle
    box_w = T.tex("plywood", scale=1.2, name="box_pine")
    T.box("long_box", (0.2, -0.6, 0.25), (2.0, 0.62, 0.48), box_w, bevel=0.01)
    T.box("long_box_lid", (0.26, -0.58, 0.505), (2.04, 0.66, 0.03), box_w, bevel=0.005)
    T.box("suit_cuff", (-0.62, -0.905, 0.46), (0.14, 0.02, 0.035), T.mat("suit_wool", (0.035, 0.035, 0.04), 0.85))
    TS.tag("box_tag", (1.22, -0.92, 0.36))
    T.cyl("box_handle", (1.22, -0.92, 0.4), 0.012, 0.18, T.mat("rope", (0.4, 0.33, 0.22), 0.9), verts=8, rot=(0, math.pi / 2, 0))
    # the bulb (cold practical) + daylight through the door
    T.cyl("bulb_cord", (0, 0.3, 2.55), 0.004, 0.5, T.mat("cord", (0.02, 0.02, 0.02), 0.6), verts=6)
    T.sphere("bulb", (0, 0.3, 2.28), 0.04, T.emission("bulb_e", (1.0, 0.7, 0.4), 18.0))
    T.point("bulb_light", (0, 0.3, 2.26), 35, (1.0, 0.7, 0.4), soft=0.04)
    T.area("door_day", (0, -4.5, 1.6), (0, 0, 0.5), 2.5, 400, (1.0, 0.72, 0.4), size_y=2.3)
    # outside: ground + trunks beyond the door
    TS.ground(60, (0, -10), None, a="forest_leaves_02", disp=0.1, sub=5)
    for i, (x, y) in enumerate(((-3, -8), (2.5, -9.5), (-0.5, -13), (5, -12), (-6, -11))):
        TS.tree((x, y), 16, i * 40, var=i)


# ----------------------------------------------------------------------------------------------- HOM living room
def build_HOM():
    """A family living room at night (Georgia/Tennessee, 2002): sofa, side table + lamp, bookshelf with the urn and a
    mantel clock, TV, window with curtains, rug. The urn: a plain bronze cremation urn (Poly Haven brass vase family)."""
    room("hom", -3.2, -2.6, 3.2, 2.6, h=2.6, wall="beige_wall_002", floor="wood_floor_worn", open_sides=("-y",),
         win=[("+x", -0.6, 1.45, 1.3, 1.2)])
    T.model("Sofa_01", (-0.8, 1.7, 0), 0, height=0.85)
    T.model("CoffeeTable_01", (-0.8, 0.5, 0), 0, height=0.45)
    T.model("side_table_01", (1.05, 2.0, 0), 0, height=0.6)
    T.model("wooden_display_shelves_01", (2.6, 1.4, 0), -90, height=1.8)
    T.model("Television_01", (-0.8, -1.9, 0.0), 180, height=0.6)
    T.model("ArmChair_01", (1.8, -0.4, 0), 120, height=0.95)
    T.model("Ottoman_01", (0.8, -0.6, 0), 0, height=0.4)
    T.model("throw_pillows_01", (-1.3, 1.65, 0.45), 0, height=0.35)
    lamp, _ = T.model("desk_lamp_arm_01", (1.05, 2.0, 0.6), 200, height=0.5)
    T.point("lamp_bulb", (1.0, 1.9, 1.08), 25, (1.0, 0.65, 0.3), soft=0.06)
    # the urn on the shelf, a mantel clock beside it, books
    # the urn sits on a console against the back wall, in plain view of the room, beside the mantel clock + photo
    T.model("ClassicConsole_01", (1.7, 2.32, 0), 0, height=0.82)
    urn((1.55, 2.3, 0.82))
    T.model("mantel_clock_01", (2.05, 2.32, 0.82), 0, height=0.24)
    T.model("book_encyclopedia_set_01", (1.15, 2.35, 0.82), 0, height=0.2)
    T.point("console_lamp", (1.6, 1.6, 1.6), 20, (1.0, 0.68, 0.35), soft=0.1)
    T.model("potted_plant_02", (2.8, -2.2, 0), 0, height=0.9)
    rug = T.tex("dirty_carpet", scale=0.8, name="rug"); T.box("rug", (-0.6, 0.3, 0.005), (3.0, 2.2, 0.01), rug)
    cur = T.mat("curtain", (0.32, 0.25, 0.18), 0.9)
    for s in (-1, 1):
        T.box(f"curtain{s}", (3.12, -0.6 + s * 0.85, 1.4), (0.05, 0.45, 2.3), cur)
    T.area("moon_window", (5.0, -0.6, 2.2), (2.0, -0.6, 0.6), 1.5, 120, (0.6, 0.7, 1.0))


# ----------------------------------------------------------------------------------------------- FUN funeral home
def casket(loc, rz=0.0, name="casket"):
    wood = T.tex("lacquered_cherry_wood", scale=1.5, name="casket_wood")
    brass = T.mat("casket_brass", (0.7, 0.55, 0.3), 0.3, 1.0)
    x, y, z = loc
    T.box(name + "_body", (x, y, z + 0.33), (2.05, 0.68, 0.48), wood, bevel=0.04)
    T.box(name + "_lid", (x, y, z + 0.62), (2.1, 0.72, 0.12), wood, bevel=0.06)
    T.box(name + "_crown", (x, y, z + 0.7), (1.9, 0.56, 0.08), wood, bevel=0.04)
    for k in (-0.6, 0, 0.6):
        for s in (-1, 1):
            T.cyl(name + "_bar", (x + k, y + s * 0.37, z + 0.36), 0.012, 0.45, brass, verts=8, rot=(0, math.pi / 2, 0))
    st = T.mat("stand_cloth", (0.15, 0.12, 0.1), 0.9)
    T.box(name + "_stand", (x, y, z + 0.05), (1.9, 0.6, 0.1), st)
    for o in bpy.data.objects:
        if o.name.startswith(name):
            o.rotation_euler.z = math.radians(rz)


def build_FUN():
    """Two rooms of a small funeral home: (A) chapel at x<0: closed casket on a stand, flowers, rows of chairs,
    floor lamps; (B) arrangement office at x>8: desk, three chairs, urn brochure, form and pen, shelf of sample urns."""
    room("chap", -8, -4, 0, 5, h=3.2, wall="beige_wall_001", floor="dirty_carpet", fscale=0.6, open_sides=("-y",))
    casket((-4.8, 3.4, 0))
    for (x, k) in ((-5.6, "anthurium_botany_01"), (-2.4, "calathea_orbifolia_01")):
        T.model(k, (x, 3.6, 0), 0, height=1.0)
    for row in range(4):
        for c in range(6):
            x = -6.6 + c * 0.6 + (0.6 if c >= 3 else 0); y = 1.6 - row * 0.95
            T.model("dining_chair_02", (x, y, 0), 180, height=0.95)
    for x in (-7.3, -0.7):
        T.cyl("floorlamp_pole", (x, 4.2, 0.8), 0.015, 1.6, T.mat("brass", (0.6, 0.45, 0.25), 0.3, 1.0), verts=8)
        T.cyl("floorlamp_shade", (x, 4.2, 1.65), 0.2, 0.3, T.mat("shade", (0.85, 0.75, 0.55), 0.8, trans=0.3), verts=24)
        T.point("floorlamp", (x, 4.2, 1.6), 40, (1.0, 0.68, 0.35), soft=0.1)
    T.area("chapel_fill", (-4, 0, 3.0), (-4, 2, 0), 4, 120, (1.0, 0.75, 0.45))
    # office
    room("arr", 8, -3, 14, 3, h=2.7, wall="beige_wall_002", floor="wood_floor_worn", open_sides=("-y",))
    T.model("WoodenTable_02", (11, 0.6, 0), 0, height=0.76)
    T.model("painted_wooden_shelves", (13.6, 1.5, 0), -90, height=1.9)
    for k, y in enumerate((1.0, 1.5, 2.0)):
        urn((13.6, y, 1.2), name=f"sample_urn{k}", s=0.9)
    T.model("office_notepads", (10.7, 0.55, 0.77), 10, height=0.03)
    T.model("dining_chair_02", (11, 1.8, 0), 0, height=0.95)
    for x in (10.4, 11.6):
        T.model("dining_chair_02", (x, -0.4, 0), 180, height=0.95)
    T.model("desk_lamp_arm_01", (12.0, 0.95, 0.77), 220, height=0.45)
    T.point("desk_lamp", (11.9, 0.85, 1.15), 20, (1.0, 0.65, 0.3), soft=0.05)
    T.area("arr_fill", (11, -1, 2.6), (11, 0.6, 0.7), 3, 80, (1.0, 0.75, 0.45))
    T.sheet_of_paper("form", (11.15, 0.45, 0.772), 0, "form", 1)
    T.cyl("pen", (11.28, 0.36, 0.778), 0.005, 0.14, T.mat("pen_black", (0.02, 0.02, 0.02), 0.3), verts=10, rot=(0, math.pi / 2, 0.5))
    T.box("brochure", (10.75, 0.6, 0.773), (0.3, 0.21, 0.004), T.mat("brochure", (0.25, 0.22, 0.18), 0.5), rot=(0, 0, 0.2))


# ----------------------------------------------------------------------------------------------- GOV state office
def build_GOV():
    room("gov", -4, -3, 4, 4, h=3.6, wall="beige_wall_001", floor="dark_wood", fscale=0.5,
         open_sides=("-y",), win=[("+y", -2.2, 1.9, 1.3, 2.4), ("+y", 2.2, 1.9, 1.3, 2.4)])
    T.model("WoodenTable_02", (0, 1.7, 0), 0, height=0.78)
    T.model("dining_chair_02", (0, 2.6, 0), 0, height=0.95)
    T.model("ClassicConsole_01", (-3.4, 0.8, 0), 90, height=0.8)
    T.model("Chandelier_02", (0, 0.5, 3.0), 0, height=0.8, ground=False)
    T.model("desk_lamp_arm_01", (0.8, 1.9, 0.79), 200, height=0.45)
    T.point("desk_lamp", (0.7, 1.8, 1.2), 30, (1.0, 0.65, 0.3), soft=0.05)
    T.sheet_of_paper("decl", (0.05, 1.72, 0.792), 0, "form", 2)
    T.cyl("pen", (0.25, 1.7, 0.80), 0.005, 0.14, T.mat("pen_black", (0.02, 0.02, 0.02), 0.3), verts=10, rot=(0, math.pi / 2, 0.4))
    # flags on poles behind the desk (US + a plain state flag: folded cloth, no design detail needed at this distance)
    pole = T.mat("brass", (0.6, 0.45, 0.25), 0.3, 1.0)
    for (x, col) in ((-1.3, (0.04, 0.06, 0.2)), (1.3, (0.05, 0.08, 0.25))):
        T.cyl("flag_pole", (x, 3.6, 1.2), 0.018, 2.4, pole, verts=8)
        T.sphere("flag_finial", (x, 3.6, 2.45), 0.05, pole)
        fl = T.box("flag", (x + 0.05, 3.55, 1.7), (0.12, 0.08, 1.3), T.mat("flag_cloth", col, 0.8), bevel=0.04)
        fl.modifiers.new("ss", "SUBSURF").levels = 2
    T.area("win_day", (0, 7, 3), (0, 1.5, 1), 4, 500, (1.0, 0.78, 0.5), size_y=2)


# ----------------------------------------------------------------------------------------------- MRG temporary morgue
def tent(name, c, w=6.0, d=10.0, h=2.4, peak=1.0, open_front=True, walls=0.35):
    """White frame tent (event/disaster-response style): galvanised frame with base plates, canvas roof sagging
    between rafters, a scalloped valance, side walls rolled up to `walls` (fraction down), guy lines to stakes."""
    canvas = TS.cloth_white("canvas", (0.8, 0.79, 0.75), 0.15)
    pole = T.mat("steel_pole", (0.6, 0.6, 0.58), 0.35, 1.0)
    rope = T.mat("guy_rope", (0.7, 0.68, 0.6), 0.8)
    x, y = c
    ys = np.linspace(y - d / 2, y + d / 2, int(d / 2.5) + 1)
    # roof: two slopes, each a subdivided grid sagging between rafters
    for s_ in (-1, 1):
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=8, y_subdivisions=int(d * 4), size=1)
        r = bpy.context.active_object; r.name = f"{name}_roof{s_}"
        L_ = math.hypot(w / 2, peak) + 0.1
        r.scale = (L_, d + 0.2, 1); bpy.ops.object.transform_apply(scale=True)
        for v in r.data.vertices:
            fy = (v.co.y + (d + 0.2) / 2) / (d / (len(ys) - 1))
            v.co.z = -0.05 * math.sin(math.pi * (fy % 1.0)) * (1 - abs(v.co.x) / L_ * 1.6)
        r.data.update()
        r.rotation_euler = (0, math.atan2(peak, w / 2) * -s_, 0); r.location = (x + s_ * w / 4, y, h + peak / 2)
        r.data.materials.append(canvas)
        so = r.modifiers.new("so", "SOLIDIFY"); so.thickness = 0.01
        bpy.ops.object.shade_smooth()
        # valance: scalloped strip along the eave
        for k in range(int(d / 0.5)):
            T.cyl(f"{name}_val", (x + s_ * (w / 2 + 0.02), y - d / 2 + 0.25 + k * 0.5, h - 0.08), 0.25, 0.01, canvas, verts=16,
                  rot=(0, math.pi / 2, 0)).scale = (1, 1, 1)
        T.box(f"{name}_valstrip", (x + s_ * (w / 2 + 0.02), y, h + 0.02), (0.01, d, 0.22), canvas)
        # rolled-up side wall
        T.box(f"{name}_wall{s_}", (x + s_ * w / 2, y, h - h * walls / 2), (0.02, d, h * walls), canvas)
        T.cyl(f"{name}_roll{s_}", (x + s_ * w / 2, y, h - h * walls), 0.07, d, canvas, verts=16, rot=(math.pi / 2, 0, 0))
    if not open_front:
        T.box(f"{name}_front", (x, y - d / 2, h / 2), (w, 0.02, h), canvas)
    T.box(f"{name}_back", (x, y + d / 2, h / 2), (w, 0.02, h), canvas)
    for s_ in (-1, 1):
        g = T.box(f"{name}_gable{s_}", (x, y + s_ * d / 2, h + peak / 2), (w * 0.98, 0.02, peak), canvas)
    for yy in ys:
        for s_ in (-1, 1):
            T.cyl(f"{name}_pole", (x + s_ * w / 2, yy, h / 2), 0.025, h, pole, verts=10)
            T.box(f"{name}_plate", (x + s_ * w / 2, yy, 0.005), (0.2, 0.2, 0.01), pole)
            p0 = V((x + s_ * w / 2, yy, h - 0.1)); p1 = V((x + s_ * (w / 2 + 1.6), yy, 0.0)); d_ = p1 - p0
            rp = T.cyl(f"{name}_guy", tuple((p0 + p1) / 2), 0.004, d_.length, rope, verts=6); rp.rotation_euler = d_.to_track_quat('Z', 'Y').to_euler()
            T.cyl(f"{name}_stake", tuple(p1 + V((0, 0, 0.08))), 0.012, 0.18, pole, verts=6)
            for s2 in (-1, 1):            # rafters
                pa = V((x + s_ * w / 2, yy, h)); pb = V((x, yy, h + peak)); dd = pb - pa
                rf = T.cyl(f"{name}_rafter", tuple((pa + pb) / 2), 0.02, dd.length, pole, verts=8); rf.rotation_euler = dd.to_track_quat('Z', 'Y').to_euler()
                break
    T.cyl(f"{name}_ridge", (x, y, h + peak), 0.022, d, pole, verts=8, rot=(math.pi / 2, 0, 0))


def reefer(loc, rz=0.0, name="reefer"):
    """53 ft refrigerated trailer: white ribbed box, nose-mounted refrigeration unit with grille, landing gear,
    tandem axle with duals, rear doors with lock bars, mud flaps, marker lights."""
    x, y, z = loc
    white = T.mat("trailer_white", (0.72, 0.72, 0.7), 0.35, 0.2)
    steel = T.mat("steel_dark", (0.12, 0.12, 0.12), 0.45, 0.8)
    piv = T.empty(name, loc); P = []
    L_, W_, H_ = 12.0, 2.55, 2.8
    P.append(T.box(name + "_box", (0, 0, 1.25 + H_ / 2), (W_, L_, H_), white, bevel=0.03))
    for k in range(40):                           # vertical ribs (side posts)
        for s_ in (-1, 1):
            P.append(T.box(name + "_rib", (s_ * (W_ / 2 + 0.01), -L_ / 2 + 0.15 + k * (L_ - 0.3) / 39, 1.25 + H_ / 2), (0.02, 0.05, H_ - 0.1), white))
    for s_ in (-1, 1):
        P.append(T.box(name + "_rail", (s_ * (W_ / 2 + 0.02), 0, 1.3), (0.03, L_, 0.12), steel))
    P.append(T.box(name + "_unit", (0, L_ / 2 + 0.3, 2.8), (2.2, 0.55, 1.6), T.mat("unit_grey", (0.55, 0.55, 0.53), 0.4, 0.2), bevel=0.05))
    for k in range(10):
        P.append(T.box(name + "_grille", (0, L_ / 2 + 0.58, 2.3 + k * 0.1), (1.8, 0.01, 0.03), steel))
    for sx in (-0.7, 0.7):
        P.append(T.box(name + "_leg", (sx, L_ / 2 - 2.0, 0.65), (0.1, 0.1, 1.2), steel))
        P.append(T.box(name + "_foot", (sx, L_ / 2 - 2.0, 0.05), (0.25, 0.25, 0.05), steel))
    for yy in (-L_ / 2 + 1.0, -L_ / 2 + 2.3):
        for s_ in (-1, 1):
            for dual in (0.0, 0.3):
                P += TS._wheel(f"{name}_w", (s_ * (0.95 - dual), yy, 0.5), r=0.5, w=0.26, rot=math.pi / 2)
    for k in range(4):
        P.append(T.cyl(name + "_lockbar", (-0.9 + k * 0.6, -L_ / 2 - 0.03, 1.25 + H_ / 2), 0.02, H_ - 0.2, steel, verts=8))
    P.append(T.box(name + "_doorseam", (0, -L_ / 2 - 0.015, 1.25 + H_ / 2), (0.02, 0.01, H_ - 0.1), steel))
    for s_ in (-1, 1):
        P.append(T.box(name + "_flap", (s_ * 0.95, -L_ / 2 + 0.3, 0.45), (0.5, 0.02, 0.6), T.mat("rubber", (0.02, 0.02, 0.02), 0.8)))
        P.append(T.box(name + "_marker", (s_ * (W_ / 2 + 0.03), -L_ / 2 + 0.2, 4.0), (0.02, 0.08, 0.05), T.emission("marker_amber", (1.0, 0.5, 0.1), 4.0)))
    for o in P:
        o.parent = piv
    piv.rotation_euler.z = math.radians(rz)
    return piv


def build_MRG():
    """Temporary morgue in a clearing near the property: two big frame tents, a refrigerated trailer, flood lights on
    stands, a generator; inside the main tent (open front) rows of gurneys with closed, tagged body bags."""
    TS.ground(120, (0, 0), None, a="forest_leaves_03", disp=0.3)
    tent("tentA", (0, 4), w=7, d=14)
    tent("tentB", (9, 3), w=6, d=10, open_front=False)
    for row in range(3):
        for k in range(5):
            TS.gurney((-2.2 + row * 2.2, -1.2 + k * 2.4, 0), 0 if row % 2 else 180, name=f"g{row}_{k}")
    reefer((-9.5, 3, 0), 0)
    for (x, y, rz) in ((-4.8, -4.5, 30), (4.5, -4.5, -30), (-5, 10, 150)):
        T.model("flood_lights", (x, y, 0), rz, height=2.4)
        T.spot(f"flood_{x}", (x, y, 2.5), (0, 3, 0), 3000, (1.0, 0.85, 0.65), size_deg=70, blend=0.6, soft=0.3)
    T.model("portable_generator", (6.5, -3.5, 0), 20, height=0.7)
    T.model("plastic_crate_01", (3.5, -3.8, 0), 10, height=0.35)
    for i in range(6):
        T.point(f"tent_bulb{i}", (0, -2 + i * 2.4, 2.9), 60, (1.0, 0.85, 0.65), soft=0.1)
    TS.forest((0, 2), 16, 55, 80, seed=11, under=0.4)


# ----------------------------------------------------------------------------------------------- EXP explainer slab
BLUEGREY = (0.055, 0.065, 0.08)


def exp_restyle(keep_hot=()):
    """Turn whatever is in the scene into a clean explainer model: every material becomes matte blue-grey clay, the
    world a dark blue-grey; objects whose names start with keep_hot prefixes stay #E3FF00."""
    clay = T.mat("exp_clay", (0.3, 0.33, 0.38), 0.7)
    hot = T.mat("exp_hot", T.YEL, 0.4, emit=T.YEL, estr=2.0)
    for o in bpy.data.objects:
        if o.type == 'MESH':
            m = hot if o.name.startswith(tuple(keep_hot)) else clay
            o.data.materials.clear(); o.data.materials.append(m)
    T.world((0.03, 0.035, 0.045), 1.0)


def exp_slab(size=(9, 6)):
    T.box("exp_slab", (0, 0, -0.1), (size[0], size[1], 0.2), T.mat("slab", BLUEGREY, 0.7), bevel=0.05)
    T.world((0.035, 0.04, 0.05), 1.0)
    T.area("exp_key", (-2, -3, 8), (0, 0, 0), 6, 1500, (0.9, 0.95, 1.0))
    T.area("exp_rim", (4, 4, 3), (0, 0, 0), 3, 300, (1.0, 0.9, 0.7))


# ----------------------------------------------------------------------------------------------- MAP
def build_MAP():
    """Stylised 3D relief map of the Georgia-Tennessee-Alabama corner: AWS Terrain Tiles elevation (exaggerated),
    us-atlas state boundaries (US Census, public domain) as colour + light borders; Georgia warm amber."""
    import mapgeo
    mapgeo.relief()


# ----------------------------------------------------------------------------------------------- KIT kitchen (family home)
def build_KIT():
    """A family kitchen at night: wooden table + chairs under a pendant lamp, counter run with cabinets, fridge, window,
    wall phone by the counter. The urn sits on the table in shots that need it."""
    room("kit", -3.0, -2.5, 3.0, 2.5, h=2.55, wall="beige_wall_002", floor="dirty_tiles", fscale=0.7, open_sides=("-y",),
         win=[("+y", 1.6, 1.5, 1.1, 0.9)])
    wood = T.tex("kitchen_wood", scale=0.8, name="cab_wood")
    top = T.tex("brushed_concrete", scale=1.0, name="counter_top")
    T.box("counter", (1.3, 2.15, 0.45), (3.2, 0.62, 0.9), wood, bevel=0.01)
    T.box("counter_top", (1.3, 2.13, 0.92), (3.25, 0.66, 0.04), top)
    T.box("wall_cab", (1.3, 2.3, 1.85), (3.2, 0.36, 0.7), wood, bevel=0.01)
    T.box("fridge", (-2.45, 2.1, 0.9), (0.8, 0.72, 1.8), T.mat("fridge_white", (0.7, 0.69, 0.66), 0.35, coat=0.4), bevel=0.03)
    T.model("WoodenTable_01", (-0.3, 0.1, 0), 0, height=0.76)
    for (x, y, rz) in ((-1.05, 0.1, -90), (0.45, 0.1, 90), (-0.3, -0.65, 0)):
        T.model("dining_chair_02", (x, y, 0), rz, height=0.95)
    T.model("vintage_electric_kettle", (0.6, 2.1, 0.94), 20, height=0.22)
    T.model("wooden_cutting_board", (1.6, 2.1, 0.94), 10, height=0.03)
    T.model("ceramic_pot", (2.3, 2.1, 0.94), 0, height=0.15)
    # pendant over the table
    T.cyl("pend_cord", (-0.3, 0.1, 2.2), 0.004, 0.7, T.mat("cord", (0.02, 0.02, 0.02), 0.6), verts=6)
    T.cyl("pend_shade", (-0.3, 0.1, 1.8), 0.22, 0.16, T.mat("shade_metal", (0.25, 0.2, 0.12), 0.4, 0.6), verts=32)
    T.point("pendant", (-0.3, 0.1, 1.68), 70, (1.0, 0.68, 0.35), soft=0.05)
    T.box("wall_phone", (2.98, 0.6, 1.4), (0.06, 0.1, 0.22), T.mat("phone_beige", (0.55, 0.5, 0.42), 0.4))
    T.area("kit_window", (1.6, 4.5, 2.2), (1.6, 1.5, 0.8), 1.2, 60, (0.6, 0.7, 1.0))


def urn(loc, rz=0.0, open_=False, name="urn", s=1.0):
    """A classic bronze cremation urn (lathe profile: footed base, rounded body, shoulder, neck) with a domed lid and
    finial; open_=True sets the lid down beside it. ~28 cm tall."""
    import bmesh
    prof = [(0.0, 0.0), (0.055, 0.0), (0.06, 0.012), (0.045, 0.025), (0.05, 0.04), (0.085, 0.09), (0.095, 0.14),
            (0.09, 0.18), (0.07, 0.21), (0.05, 0.225), (0.048, 0.235), (0.055, 0.24), (0.0, 0.24)]
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new((r, 0, z)) for r, z in prof]
    for a, b in zip(vs, vs[1:]):
        bm.edges.new((a, b))
    bmesh.ops.spin(bm, geom=bm.verts[:] + bm.edges[:], cent=(0, 0, 0), axis=(0, 0, 1), angle=math.radians(360), steps=48)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); T.link(o)
    bronze = T.mat("urn_bronze", (0.32, 0.2, 0.1), 0.32, 1.0)
    me.materials.append(bronze)
    for p in me.polygons:
        p.use_smooth = True
    sub = o.modifiers.new("sub", "SUBSURF"); sub.levels = 2
    lid_loc = (0.16, 0.02, 0.0) if open_ else (0.0, 0.0, 0.24)
    lid = T.sphere(name + "_lid", lid_loc, 0.058, bronze, scale=(1, 1, 0.45), seg=40)
    fin = T.sphere(name + "_finial", (lid_loc[0], lid_loc[1], lid_loc[2] + 0.028), 0.014, bronze)
    for k in (0.1, 0.14):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.092 if k == 0.14 else 0.087, minor_radius=0.003, location=(0, 0, k))
        t = bpy.context.active_object; t.name = name + "_band"; t.data.materials.append(bronze); t.parent = o
    lid.parent = o; fin.parent = o
    o.location = loc; o.rotation_euler.z = math.radians(rz); o.scale = (s, s, s)
    return o


# ----------------------------------------------------------------------------------------------- LAB forensic lab
def build_LAB():
    """Forensic lab bench: stainless bench, steel trays of material (grey grit, cement-like powder, charred chips),
    a magnifier lamp, microscope, evidence cards, sieves; tiled wall, fluorescent fixtures."""
    room("lab", -4, -3, 4, 3, h=2.8, wall="concrete_wall_003", floor="concrete_floor_painted",
         wscale=0.6, open_sides=("-y",))
    steel = T.mat("steel_brushed", (0.55, 0.55, 0.53), 0.3, 1.0)
    T.box("bench_top", (0, 1.4, 0.9), (4.5, 0.9, 0.04), steel, bevel=0.005)
    T.box("bench_body", (0, 1.45, 0.45), (4.4, 0.8, 0.86), T.mat("bench_grey", (0.3, 0.3, 0.29), 0.5, 0.3))
    T.model("industrial_microscope", (1.6, 1.6, 0.92), 200, height=0.42)
    T.model("magnifying_glass_01", (0.75, 1.15, 0.925), 40, height=0.03)
    T.model("medical_box", (-1.9, 1.7, 0.92), 10, height=0.15)
    T.model("clipboard", (1.0, 1.0, 0.925), -10, height=0.02)
    for k in range(3):
        tray(f"tray{k}", (-1.1 + k * 0.75, 1.3, 0.92), ("powder", "chips", "grit")[k])
    T.model("mounted_fluorescent_lights", (0, 1.2, 2.75), 0, height=0.12, ground=False)
    T.area("fluoro", (0, 1.2, 2.6), (0, 1.2, 0), 1.2, 250, (0.95, 0.97, 1.0), size_y=0.2)
    T.spot("bench_lamp", (0.2, 0.4, 1.8), (-0.4, 1.3, 0.92), 150, (1.0, 0.85, 0.65), 35)


def tray(name, loc, kind="grit"):
    """Steel tray with cremated-material-like contents (grey grit, fine powder, or wood chips in grit): granular
    surface only, nothing identifiable."""
    steel = T.mat("steel_brushed", (0.55, 0.55, 0.53), 0.3, 1.0)
    x, y, z = loc
    T.box(name + "_base", (x, y, z + 0.005), (0.55, 0.38, 0.01), steel)
    for (dx, dy, sx, sy) in ((0, 0.185, 0.55, 0.01), (0, -0.185, 0.55, 0.01), (0.27, 0, 0.01, 0.38), (-0.27, 0, 0.01, 0.38)):
        T.box(name + "_rim", (x + dx, y + dy, z + 0.025), (sx, sy, 0.04), steel)
    c = {"grit": (0.42, 0.41, 0.39), "powder": (0.5, 0.49, 0.47), "chips": (0.12, 0.09, 0.06)}[kind]
    mm = T.tex("gravel_floor_02" if kind != "powder" else "gravelly_sand", scale=6.0 if kind != "powder" else 9.0, tint=c, name=name + "_contents")
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=40, size=1, location=(x, y, z + 0.02))
    g = bpy.context.active_object; g.name = name + "_heap"; g.scale = (0.5, 0.33, 1); bpy.ops.object.transform_apply(scale=True)
    for v in g.data.vertices:
        r = (v.co.x / 0.25) ** 2 + (v.co.y / 0.16) ** 2
        v.co.z = max(0.0, 0.03 * (1 - r)) + 0.004
    dp = g.modifiers.new("d", "DISPLACE"); tx = bpy.data.textures.new(name + "_t", 'CLOUDS'); tx.noise_scale = 0.01
    dp.texture = tx; dp.strength = 0.01 if kind == "powder" else 0.012
    g.data.materials.append(mm)
    if kind == "chips":
        wood = T.mat("charred_wood", (0.05, 0.035, 0.02), 0.8)
        import random as _r
        rng = _r.Random(hash(name) % 100)
        for i in range(40):
            T.box(name + "_chip", (x + rng.uniform(-0.2, 0.2), y + rng.uniform(-0.12, 0.12), z + 0.035),
                  (rng.uniform(0.02, 0.04), rng.uniform(0.015, 0.028), rng.uniform(0.008, 0.014)), wood,
                  rot=(rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), rng.uniform(0, 3.14)))


# ----------------------------------------------------------------------------------------------- OFF offices
def build_OFF():
    """Investigator's office (used for the morgue desk, sheriff's desk, FBI front desk, interview room by dressing):
    metal desk, phone, files, desk lamp, filing cabinets, blinds window, notice board."""
    room("off", -3.5, -2.5, 3.5, 2.5, h=2.6, wall="beige_wall_001", floor="concrete_floor_painted", open_sides=("-y",),
         win=[("+y", -1.6, 1.5, 1.4, 1.0)])
    T.model("metal_office_desk", (0.4, 0.9, 0), 0, height=0.76)
    T.model("drawer_cabinet", (-2.9, 1.8, 0), 0, height=1.3)
    T.model("drawer_cabinet", (-2.3, 1.8, 0), 0, height=1.3)
    T.model("SchoolChair_01", (0.4, 1.7, 0), 0, height=0.9)
    T.model("binder_notebook", (0.0, 0.8, 0.77), 15, height=0.05)
    T.model("office_notepads", (0.9, 0.7, 0.77), -20, height=0.03)
    T.model("desk_lamp_arm_01", (1.25, 1.1, 0.77), 220, height=0.45)
    T.point("desk_lamp", (1.15, 1.0, 1.15), 25, (1.0, 0.65, 0.3), soft=0.05)
    T.model("stationery_supplies", (-0.4, 1.1, 0.77), 0, height=0.12)
    T.box("folder", (0.35, 0.6, 0.772), (0.24, 0.32, 0.01), T.mat("manila", (0.6, 0.5, 0.3), 0.8))
    T.box("phone_base", (-0.35, 0.55, 0.8), (0.2, 0.22, 0.07), T.mat("phone_grey", (0.2, 0.2, 0.2), 0.4), bevel=0.02)
    T.box("phone_rcv", (-0.35, 0.47, 0.85), (0.22, 0.05, 0.04), T.mat("phone_grey", (0.2, 0.2, 0.2), 0.4), bevel=0.015)
    T.box("board", (2.0, 2.45, 1.5), (1.4, 0.03, 0.9), T.tex("rough_wood", scale=1.0, name="corkboard"))
    T.area("off_window", (-1.6, 5.0, 2.2), (-1.6, 1, 0.8), 1.5, 120, (0.6, 0.7, 1.0))
    T.area("off_fill", (0.4, -1.5, 2.4), (0.4, 0.9, 0.7), 2, 60, (1.0, 0.8, 0.55))


# ----------------------------------------------------------------------------------------------- GAR funeral home garage
def build_GAR():
    """Funeral home garage / loading bay at night: concrete floor, roller door open to the dark yard, the removal van
    backed in with its rear doors open, a covered stretcher (gurney + sheet), shelving."""
    room("gar", -4, -4, 4, 4, h=3.0, wall="concrete_block_wall_02", floor="concrete_floor_worn_001", wscale=0.5, open_sides=("-y",))
    TS.van((1.4, 0.8, 0), 90, color=(0.62, 0.62, 0.6))
    g = TS.gurney((-1.4, -0.6, 0), 90, bag=False, name="stretcher")
    s = TS.sheet("stretcher_sheet", (0, 0), 0, L=1.75, Wd=0.6, drape=0.15, mat=TS.cloth_white(), gz=0.0)
    s.parent = g; s.location = (0, 0, 0.84)
    T.model("steel_frame_shelves_01", (-3.6, 2.5, 0), 90, height=2.0)
    T.model("plastic_crate_02", (-3.5, 1.5, 0), 0, height=0.3)
    T.model("hanging_industrial_lamp", (0, 0, 2.95), 0, height=0.5, ground=False)
    T.point("gar_lamp", (0, 0, 2.4), 120, (1.0, 0.75, 0.45), soft=0.08)


# ----------------------------------------------------------------------------------------------- CRE crematory interior
def retort(loc, door_open=0.0, lit=False, name="retort"):
    """Cremation retort: a steel-cased box 3.4 x 1.7 x 2.1 m on a plinth, refractory-lined chamber behind a vertical
    guillotine door (door_open 0..1 lifts it), sight glass, burner housing on the side, control panel, flue to the roof.
    Chamber hearth = cracked, pitted refractory (badly deteriorated floor for P6)."""
    x, y, z = loc
    case = T.mat("retort_paint", (0.3, 0.31, 0.32), 0.42, 0.35)
    steel = T.mat("steel_dark", (0.12, 0.12, 0.12), 0.45, 0.8)
    brick = T.tex("castle_brick_02_white", scale=1.6, tint=(0.55, 0.5, 0.45), name="firebrick")
    hearth = T.tex("concrete_floor_damaged_01", scale=2.5, tint=(0.4, 0.37, 0.33), name="hearth")
    P = []
    outer = T.box(name + "_case", (x, y, z + 1.25), (3.4, 1.7, 2.1), case, bevel=0.02)
    cav = T.box(name + "_cav", (x - 0.1, y, z + 1.15), (3.3, 1.0, 0.9), None)
    md = outer.modifiers.new("cav", "BOOLEAN"); md.object = cav; md.operation = 'DIFFERENCE'
    bpy.context.view_layer.objects.active = outer; bpy.ops.object.modifier_apply(modifier="cav"); bpy.data.objects.remove(cav)
    P.append(outer)
    # chamber lining: walls + vault + hearth
    P.append(T.box(name + "_hearth", (x - 0.1, y, z + 0.72), (3.25, 0.98, 0.04), hearth))
    for s in (-1, 1):
        P.append(T.box(name + "_wall", (x - 0.1, y + s * 0.47, z + 1.15), (3.25, 0.04, 0.88), brick))
    P.append(T.box(name + "_roof", (x - 0.1, y, z + 1.58), (3.25, 0.98, 0.04), brick))
    P.append(T.box(name + "_back", (x + 1.55, y, z + 1.15), (0.04, 0.98, 0.88), brick))
    P.append(T.box(name + "_plinth", (x, y, z + 0.1), (3.5, 1.8, 0.2), T.tex("concrete_floor_worn_001", scale=1, name="pad")))
    # guillotine door on the front (-x end) + frame + counterweight track
    fr = T.box(name + "_frame", (x - 1.72, y, z + 1.25), (0.08, 1.7, 2.1), steel)
    fh = T.box(name + "_fhole", (x - 1.72, y, z + 1.15), (0.3, 1.0, 0.9), None)
    mdf = fr.modifiers.new("h", "BOOLEAN"); mdf.object = fh; mdf.operation = 'DIFFERENCE'
    bpy.context.view_layer.objects.active = fr; bpy.ops.object.modifier_apply(modifier="h"); bpy.data.objects.remove(fh)
    P.append(fr)
    for k in range(6):                    # rivet rows on the casing
        for s_ in (-1, 1):
            P.append(T.box(name + "_seam", (x - 1.0 + k * 0.6, y + s_ * 0.851, z + 1.25), (0.012, 0.004, 2.0), steel))
    door = T.box(name + "_door", (x - 1.78, y, z + 1.15 + door_open * 1.0), (0.1, 1.15, 1.0), case, bevel=0.02); P.append(door)
    P.append(T.cyl(name + "_sight", (x - 1.84, y + 0.3, z + 1.25 + door_open), 0.04, 0.03, T.mat("sight_glass", (0.1, 0.05, 0.02), 0.1,
                   emit=(1.0, 0.45, 0.1) if lit else None, estr=8.0 if lit else 0.0), rot=(0, math.pi / 2, 0)))
    for s in (-1, 1):
        P.append(T.box(name + "_track", (x - 1.8, y + s * 0.62, z + 2.0), (0.06, 0.06, 1.6), steel))
    # burner housing + gas train on the +y side, control panel on the -y side
    P.append(T.cyl(name + "_burner", (x + 0.4, y + 0.98, z + 1.3), 0.22, 0.5, steel, verts=24, rot=(math.pi / 2, 0, 0)))
    P.append(T.cyl(name + "_gas", (x + 0.4, y + 1.1, z + 2.0), 0.04, 1.4, T.mat("gas_yellow", (0.5, 0.4, 0.05), 0.5), verts=10))
    panel = T.box(name + "_panel", (x - 1.0, y - 0.9, z + 1.5), (0.6, 0.12, 0.8), T.mat("panel_grey", (0.35, 0.36, 0.38), 0.5, 0.3), bevel=0.01)
    P.append(panel)
    for i in range(3):
        P.append(T.cyl(name + "_dial", (x - 1.18 + i * 0.18, y - 0.965, z + 1.7), 0.05, 0.02, T.mat("dial_face", (0.8, 0.78, 0.7), 0.4), verts=24, rot=(math.pi / 2, 0, 0)))
        P.append(T.cyl(name + "_switch", (x - 1.18 + i * 0.18, y - 0.97, z + 1.4), 0.015, 0.04, T.mat("switch_black", (0.03, 0.03, 0.03), 0.4), verts=10, rot=(math.pi / 2, 0, 0)))
    P.append(T.sphere(name + "_lamp", (x - 0.8, y - 0.97, z + 1.25), 0.025, T.mat("ind_lamp", (0.3, 0.05, 0.02), 0.2,
                      emit=(1.0, 0.15, 0.05) if lit else None, estr=10 if lit else 0)))
    # flue
    P.append(T.box(name + "_flue_base", (x + 1.2, y, z + 2.45), (0.7, 0.7, 0.3), steel))
    P.append(T.cyl(name + "_flue", (x + 1.2, y, z + 3.2), 0.28, 1.4, T.tex("rusty_metal_02", scale=0.6, name="chimney"), verts=32))
    if lit:
        T.point(name + "_fire", (x, y, z + 1.15), 400, (1.0, 0.45, 0.12), soft=0.4)
    return dict(door=door, mouth=V((x - 1.72, y, z + 1.15)))


def build_CRE():
    """The furnace room inside the crematory: block walls, stained concrete floor, the retort, the cremains processor
    on a steel bench, a work light on a stand, a hand truck, roller door (closed) behind."""
    room("cre", -4.5, -3.5, 4.5, 3.5, h=3.6, wall="concrete_block_wall", floor="concrete_floor_damaged_01", wscale=0.7,
         open_sides=("-y",), wall_tint=(0.7, 0.68, 0.64))
    retort((0.8, 1.2, 0), door_open=0.0)
    steel = T.mat("steel_brushed", (0.55, 0.55, 0.53), 0.3, 1.0)
    T.box("bench2", (-3.2, 2.6, 0.45), (1.6, 0.7, 0.9), T.mat("bench_grey", (0.3, 0.3, 0.29), 0.5, 0.3))
    T.cyl("processor", (-3.4, 2.6, 1.15), 0.25, 0.45, steel, verts=32)
    T.cyl("processor_bowl", (-3.4, 2.6, 1.4), 0.2, 0.06, T.mat("ash_grey", (0.4, 0.39, 0.37), 0.9), verts=32)
    T.model("hand_truck", (3.8, -1.5, 0), 200, height=1.2)
    T.model("metal_toolbox", (-2.6, -1.2, 0), 30, height=0.25)
    T.model("hanging_industrial_lamp", (0.8, 0.0, 3.55), 0, height=0.5, ground=False)
    T.point("cre_bulb", (0.8, 0.0, 3.0), 80, (1.0, 0.75, 0.45), soft=0.05)
    T.area("cre_fill", (0, -4, 3), (0, 1, 1), 4, 120, (1.0, 0.75, 0.45))


# ----------------------------------------------------------------------------------------------- POR porch (Akers home)
def build_POR():
    """A Tennessee family house front porch at dusk: plank floor, railing, posts, a porch swing on chains, a small
    table, a rocking chair, the lit window behind; yard + trees beyond."""
    TS.ground(60, (0, 6), None, a="leafy_grass", disp=0.1, sub=5)
    planks = T.tex("weathered_planks", scale=0.8, name="porch_planks")
    siding = T.tex("white_planks_clean", scale=0.7, tint=(0.75, 0.72, 0.65), name="house_siding")
    T.box("porch_floor", (0, 0, 0.45), (7, 3, 0.1), planks)
    T.box("porch_step", (0, -1.75, 0.2), (1.6, 0.5, 0.2), planks)
    T.box("house_wall", (0, 1.55, 1.9), (8, 0.15, 3.0), siding)
    T.box("porch_roof", (0, 0, 3.2), (7.4, 3.4, 0.12), planks)
    for x in (-3.4, -1.2, 1.2, 3.4):
        T.box("post", (x, -1.4, 1.85), (0.12, 0.12, 2.7), T.mat("post_white", (0.7, 0.68, 0.62), 0.6))
    for x0, x1 in ((-3.4, -1.2), (1.2, 3.4)):
        T.box("rail", ((x0 + x1) / 2, -1.4, 1.35), (x1 - x0, 0.06, 0.06), T.mat("post_white", (0.7, 0.68, 0.62), 0.6))
        for k in range(int((x1 - x0) / 0.15)):
            T.box("baluster", (x0 + 0.1 + k * 0.15, -1.4, 0.95), (0.03, 0.03, 0.8), T.mat("post_white", (0.7, 0.68, 0.62), 0.6))
    # window (lit) + door
    T.box("window", (-1.6, 1.47, 1.9), (1.2, 0.02, 1.2), T.emission("win_warm", (1.0, 0.62, 0.3), 2.5))
    T.box("door", (1.4, 1.47, 1.55), (0.95, 0.04, 2.1), T.tex("dark_wooden_planks", scale=1, name="door_wood"))
    # swing on chains
    T.box("swing_seat", (-1.8, 0.4, 0.95), (1.4, 0.5, 0.06), planks)
    T.box("swing_back", (-1.8, 0.63, 1.2), (1.4, 0.05, 0.45), planks, rot=(math.radians(-10), 0, 0))
    for x in (-2.45, -1.15):
        T.cyl("chain", (x, 0.4, 2.1), 0.008, 2.2, T.mat("chain", (0.3, 0.3, 0.3), 0.4, 1.0), verts=6)
    T.model("Rockingchair_01", (1.8, 0.3, 0.5), 200, height=1.0)
    T.model("side_table_01", (-0.6, 0.35, 0.5), 0, height=0.5)
    T.point("porch_lamp", (0.3, 1.2, 2.6), 40, (1.0, 0.65, 0.3), soft=0.05)
    TS.forest((0, 8), 8, 40, 45, seed=21, under=0.3)


# ----------------------------------------------------------------------------------------------- HOS hospital corridor
def build_HOS():
    room("hos", -1.5, -8, 1.5, 6, h=2.7, wall="beige_wall_001", floor="concrete_floor_painted", fscale=0.8, open_sides=("-y",),
         win=[("-x", -2, 1.05, 1.0, 2.1), ("+x", 1.5, 1.05, 1.0, 2.1), ("-x", 3.5, 1.05, 1.0, 2.1)])
    for y in np.linspace(-6, 5, 6):
        T.box("fluoro", (0, y, 2.68), (0.3, 1.2, 0.03), T.emission("fluoro_e", (0.95, 0.97, 1.0), 4.0))
    T.area("room_glow", (2.5, 1.5, 1.2), (1.4, 1.5, 1.0), 1.0, 60, (1.0, 0.75, 0.45))
    T.box("handrail", (-1.45, 0, 0.9), (0.04, 14, 0.06), T.mat("rail_steel", (0.5, 0.5, 0.48), 0.3, 1.0))
    T.model("wheelchair_01", (-1.0, -3.5, 0), 20, height=0.95)


# ----------------------------------------------------------------------------------------------- CRT courtroom + courthouse
def build_CRT():
    """A county courtroom (wood panelled, raised bench, defence and state tables, a lectern, rows of public benches)
    and, at x>30, the courthouse exterior (brick, white portico columns, steps, news tripods)."""
    room("crt", -6, -6, 6, 6, h=4.2, wall="beige_wall_001", floor="dark_wood", open_sides=("-y",),
         win=[("-x", 1, 2.4, 1.2, 2.2), ("+x", 1, 2.4, 1.2, 2.2)])
    panel = T.tex("dark_wood", scale=0.8, name="panel_wood")
    T.box("wainscot_back", (0, 5.94, 0.6), (12, 0.04, 1.2), panel)
    T.box("bench_dais", (0, 4.7, 0.3), (5, 1.6, 0.6), panel)
    T.box("bench_desk", (0, 4.3, 1.15), (4.2, 0.5, 1.1), panel, bevel=0.01)
    T.model("ArmChair_01", (0, 5.0, 0.6), 0, height=1.15)
    T.box("seal_plaque", (0, 5.92, 2.7), (1.0, 0.04, 1.0), T.mat("seal_brass", (0.55, 0.42, 0.22), 0.35, 1.0), bevel=0.4)
    for x in (-2.0, 2.0):
        T.model("WoodenTable_03", (x, 1.6, 0), 0, height=0.78)
        for k in (-0.5, 0.5):
            T.model("dining_chair_02", (x + k, 1.05, 0), 180, height=0.95)
    T.box("lectern", (0, 2.6, 0.6), (0.6, 0.5, 1.2), panel, bevel=0.02)
    T.box("bar_rail", (0, 0.2, 0.5), (11, 0.08, 1.0), panel)
    for row in range(4):
        for s in (-1, 1):
            T.model("painted_wooden_bench", (s * 3.0, -1.0 - row * 1.1, 0), 180, height=0.47)
    for x in (-5.6, 5.6):
        T.cyl("flag_pole", (x, 5.6, 1.2), 0.018, 2.4, T.mat("brass", (0.6, 0.45, 0.25), 0.3, 1.0), verts=8)
        fl = T.box("flag", (x + 0.05, 5.55, 1.7), (0.12, 0.08, 1.3), T.mat("flag_cloth", (0.06, 0.08, 0.2), 0.8), bevel=0.04)
        fl.modifiers.new("ss", "SUBSURF").levels = 2
    T.model("Chandelier_02", (0, 1, 4.1), 0, height=0.8, ground=False)
    T.area("crt_win", (-9, 1, 3), (0, 1, 1), 2, 400, (1.0, 0.82, 0.55), size_y=2)
    T.area("crt_fill", (0, -4, 4), (0, 2, 1), 6, 200, (1.0, 0.8, 0.55))
    # courthouse exterior at x = 40
    brick = T.tex("brick_wall_02", scale=0.6, name="ch_brick")
    white = T.mat("ch_white", (0.72, 0.7, 0.66), 0.5)
    T.box("ch_body", (40, 8, 5), (22, 12, 10), brick)
    T.box("ch_pediment", (40, 1.6, 10.6), (10, 1.2, 1.2), white)
    T.box("ch_entab", (40, 1.6, 9.6), (10.4, 1.4, 0.8), white)
    for x in np.linspace(36.2, 43.8, 6):
        T.cyl("ch_col", (x, 1.6, 4.6), 0.38, 8.6, white, verts=24)
    for k in range(6):
        T.box("ch_step", (40, -0.4 - k * 0.35, 0.15 + (5 - k) * 0.17), (12, 0.35, 0.17), white)
    TS.ground(80, (40, 0), None, a="concrete_pavement", disp=0.0, sub=4)
    for x in (34, 46):
        T.model("street_lamp_01", (x, -3, 0), 0, height=4)


# ----------------------------------------------------------------------------------------------- PRI prison exterior
def build_PRI():
    TS.ground(120, (0, 0), None, a="dry_ground_01", disp=0.1, sub=5)
    con = T.tex("concrete_wall_006", scale=0.5, name="prison_wall")
    T.box("pr_block", (0, 30, 5), (40, 14, 10), con)
    for x in np.linspace(-20, 20, 11):
        T.model("modular_chainlink_fence", (x, 8, 0), 0, height=3.6)
    T.box("gate_house", (0, 12, 1.6), (4, 3, 3.2), con)
    T.model("security_light", (-2, 10.4, 3.2), 0, height=0.5, ground=False)
    T.model("street_lamp_02", (6, 4, 0), 0, height=6)
    TS.patrol_car((5.0, -2.0, 0), 180, lights_on=False, name="waiting_car")
    for o in bpy.data.objects:
        if o.name.startswith("waiting_car_bar") or o.name.startswith("waiting_car_lamp"):
            bpy.data.objects.remove(o)


# ----------------------------------------------------------------------------------------------- LAK the lake
def build_LAK(drained=False):
    """A small pond in the pines: a mud basin, the water surface (or the exposed lakebed with the tree stump), a low
    earth dam with pumps and hoses."""
    g = TS.ground(140, (0, 0), None, a="forest_leaves_02", disp=0.3)
    # carve a basin
    for v in g.data.vertices:
        r = math.hypot(v.co.x / 18, v.co.y / 12)
        if r < 1.15:
            v.co.z -= 2.2 * max(0, 1 - r ** 2)
    g.data.update(); T.ST.pop("_bvh", None)
    mud = T.tex("brown_mud_02", scale=0.4, name="lake_mud")
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=80, y_subdivisions=60, size=1)
    bed = bpy.context.active_object; bed.name = "lakebed"; bed.scale = (40, 28, 1); bpy.ops.object.transform_apply(scale=True)
    for v in bed.data.vertices:
        r = math.hypot(v.co.x / 18, v.co.y / 12); v.co.z = -2.15 * max(0, 1 - r ** 2) + 0.02
    bed.data.materials.append(mud)
    T.model("tree_stump_01", (2.5, 1.0, -2.0), 30, height=0.9)
    T.model("single_root", (3.4, 0.4, -2.0), 120, height=0.5)
    water = T.mat("water", (0.02, 0.025, 0.02), 0.04, coat=1.0)
    T.plane("water", (0, 0, -0.3 if not drained else -2.6), (42, 30), water)
    for i, (x, y) in enumerate(((-19, -3), (-19.5, 0.5))):
        T.model("old_military_compressor", (x, y, 0), 90, height=1.1)
        T.cyl("hose", (x + 3, y, -0.2), 0.09, 6, T.mat("hose", (0.03, 0.03, 0.03), 0.6), verts=16, rot=(0, math.radians(80), 0))
    T.model("portable_generator", (-21, 3, 0), 20, height=0.7)
    TS.forest((0, 0), 22, 60, 80, seed=31, under=0.4)
