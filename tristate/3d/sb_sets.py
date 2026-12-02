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
    TS.sheet("shd_cov0", (-1.8, 0.4, 0.15), 92, mat=TS.cloth_white(), gz=0.0, seed=1)
    TS.sheet("shd_cov1", (1.2, 0.2, 0.15), 88, mat=TS.tarp_mat(), gz=0.0, seed=2)
    TS.sheet("shd_cov2", (-2.4, -1.4, 0.0), 4, mat=TS.cloth_white(), gz=0.0, seed=3)
    TS.sheet("shd_cov3", (1.9, -1.5, 0.0), -6, mat=TS.cloth_white("sheet_grey", (0.42, 0.41, 0.38)), gz=0.0, seed=4)
    for i, (x, y) in enumerate(((-0.9, 0.5), (2.1, 0.3), (-1.4, -1.0), (1.1, -1.1))):
        TS.tag(f"shd_tag{i}", (x, y, 0.33))
    T.model("metal_trash_can", (3.0, -1.9, 0), 0, height=0.7)
    T.model("rusted_spade_01", (3.2, 0.8, 0), 80, height=1.1)
    # the long wooden box (P1-33/34): plain pine, lid on, tag on the handle
    box_w = T.tex("brown_planks_05", scale=1.2, name="box_pine")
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
    T.model("Sofa_01", (-0.8, 1.7, 0), 180, height=0.85)
    T.model("CoffeeTable_01", (-0.8, 0.5, 0), 0, height=0.45)
    T.model("side_table_01", (1.05, 2.0, 0), 0, height=0.6)
    T.model("wooden_display_shelves_01", (2.6, 1.4, 0), -90, height=1.8)
    T.model("Television_01", (-0.8, -1.9, 0.0), 0, height=0.6)
    T.model("ArmChair_01", (1.8, -0.4, 0), 120, height=0.95)
    T.model("Ottoman_01", (0.8, -0.6, 0), 0, height=0.4)
    T.model("throw_pillows_01", (-1.3, 1.65, 0.45), 180, height=0.35)
    lamp, _ = T.model("desk_lamp_arm_01", (1.05, 2.0, 0.6), 200, height=0.5)
    T.point("lamp_bulb", (1.0, 1.9, 1.08), 25, (1.0, 0.65, 0.3), soft=0.06)
    # the urn on the shelf, a mantel clock beside it, books
    T.model("brass_vase_04", (2.55, 1.25, 1.03), 0, height=0.3)
    T.model("mantel_clock_01", (2.55, 1.75, 1.03), -90, height=0.24)
    T.model("decorative_book_set_01", (2.55, 0.8, 1.03), -90, height=0.22)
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
    casket((-4, 3.4, 0))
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
        T.model(["brass_vase_04", "ceramic_vase_03", "brass_vase_02"][k], (13.6, y, 1.2), 0, height=0.25)
    T.model("office_notepads", (10.7, 0.55, 0.77), 10, height=0.03)
    T.model("ArmChair_01", (11, 1.8, 0), 180, height=1.0)
    for x in (10.4, 11.6):
        T.model("dining_chair_02", (x, -0.4, 0), 0, height=0.95)
    T.model("desk_lamp_arm_01", (12.0, 0.95, 0.77), 220, height=0.45)
    T.point("desk_lamp", (11.9, 0.85, 1.15), 20, (1.0, 0.65, 0.3), soft=0.05)
    T.area("arr_fill", (11, -1, 2.6), (11, 0.6, 0.7), 3, 80, (1.0, 0.75, 0.45))
    T.box("form", (11.15, 0.45, 0.772), (0.21, 0.297, 0.002), T.mat("paper", (0.78, 0.76, 0.7), 0.85))
    T.cyl("pen", (11.32, 0.42, 0.78), 0.005, 0.14, T.mat("pen_black", (0.02, 0.02, 0.02), 0.3), verts=10, rot=(0, math.pi / 2, 0.3))


# ----------------------------------------------------------------------------------------------- GOV state office
def build_GOV():
    room("gov", -4, -3, 4, 4, h=3.6, wall="beige_wall_001", floor="dark_wood", fscale=0.5,
         open_sides=("-y",), win=[("+y", -2.2, 1.9, 1.3, 2.4), ("+y", 2.2, 1.9, 1.3, 2.4)])
    T.model("WoodenTable_03", (0, 1.7, 0), 0, height=0.78)
    T.model("ArmChair_01", (0, 2.6, 0), 180, height=1.05)
    T.model("ClassicConsole_01", (-3.4, 0.8, 0), 90, height=0.8)
    T.model("Chandelier_02", (0, 0.5, 3.0), 0, height=0.8, ground=False)
    T.model("desk_lamp_arm_01", (0.8, 1.9, 0.79), 200, height=0.45)
    T.point("desk_lamp", (0.7, 1.8, 1.2), 30, (1.0, 0.65, 0.3), soft=0.05)
    T.box("decl", (0.05, 1.45, 0.792), (0.21, 0.297, 0.002), T.mat("paper", (0.78, 0.76, 0.7), 0.85))
    T.cyl("pen", (0.25, 1.42, 0.80), 0.005, 0.14, T.mat("pen_black", (0.02, 0.02, 0.02), 0.3), verts=10, rot=(0, math.pi / 2, 0.4))
    # flags on poles behind the desk (US + a plain state flag: folded cloth, no design detail needed at this distance)
    pole = T.mat("brass", (0.6, 0.45, 0.25), 0.3, 1.0)
    for (x, col) in ((-1.3, (0.04, 0.06, 0.2)), (1.3, (0.05, 0.08, 0.25))):
        T.cyl("flag_pole", (x, 3.6, 1.2), 0.018, 2.4, pole, verts=8)
        T.sphere("flag_finial", (x, 3.6, 2.45), 0.05, pole)
        fl = T.box("flag", (x + 0.05, 3.55, 1.7), (0.12, 0.08, 1.3), T.mat("flag_cloth", col, 0.8), bevel=0.04)
        fl.modifiers.new("ss", "SUBSURF").levels = 2
    T.area("win_day", (0, 7, 3), (0, 1.5, 1), 4, 500, (1.0, 0.78, 0.5), size_y=2)


# ----------------------------------------------------------------------------------------------- MRG temporary morgue
def tent(name, c, w=6.0, d=10.0, h=2.4, peak=1.0, open_front=True):
    """A white frame tent: canvas roof (two slopes), canvas side walls, steel poles."""
    canvas = TS.cloth_white("canvas", (0.75, 0.74, 0.7), 0.2)
    pole = T.mat("steel_pole", (0.5, 0.5, 0.48), 0.4, 1.0)
    x, y = c
    for s in (-1, 1):
        r = T.box(f"{name}_roof{s}", (x + s * w / 4, y, h + peak / 2), (math.hypot(w / 2, peak) + 0.05, d, 0.02), canvas,
                  rot=(0, math.atan2(peak, w / 2) * -s, 0))
        T.box(f"{name}_side{s}", (x + s * w / 2, y, h / 2), (0.02, d, h), canvas)
    if not open_front:
        T.box(f"{name}_front", (x, y - d / 2, h / 2), (w, 0.02, h), canvas)
    T.box(f"{name}_back", (x, y + d / 2, h / 2), (w, 0.02, h), canvas)
    for yy in np.linspace(y - d / 2, y + d / 2, 5):
        for s in (-1, 1):
            T.cyl(f"{name}_pole", (x + s * w / 2, yy, h / 2), 0.025, h, pole, verts=8)
        T.cyl(f"{name}_ridge", (x, yy, h + peak / 2), 0.02, peak, pole, verts=8)


def build_MRG():
    """Temporary morgue in a clearing near the property: two big frame tents, a refrigerated trailer, flood lights on
    stands, a generator; inside the main tent (open front) rows of gurneys with closed, tagged body bags."""
    TS.ground(120, (0, 0), None, a="forest_leaves_03", disp=0.3)
    tent("tentA", (0, 4), w=7, d=14)
    tent("tentB", (9, 3), w=6, d=10, open_front=False)
    for row in range(3):
        for k in range(5):
            TS.gurney((-2.2 + row * 2.2, -1.2 + k * 2.4, 0), 0 if row % 2 else 180, name=f"g{row}_{k}")
    trl = T.tex("rusty_painted_metal", scale=0.5, name="trailer_skin")
    T.box("reefer", (-9, 3, 2.1), (2.5, 12, 2.7), T.mat("trailer_white", (0.7, 0.7, 0.68), 0.4, 0.2), bevel=0.04)
    T.box("reefer_unit", (-9, 9.2, 2.8), (2.2, 0.5, 1.4), T.mat("unit_grey", (0.3, 0.3, 0.3), 0.5))
    for y in (-2.0, 7.0):
        for s in (-1, 1):
            TS._wheel(f"reefer_w{y}{s}", (-9 + s * 1.0, y, 0.5), r=0.5, w=0.3, rot=math.pi / 2)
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
    """Stylised 3D map of the Georgia-Tennessee-Alabama corner: state shapes extruded as slabs (us-atlas 10m, from US
    Census public-domain boundaries), Georgia raised and amber-lit, the others blue-grey; ocean = black void."""
    import mapgeo
    mapgeo.states(["Georgia", "Tennessee", "Alabama", "North Carolina", "South Carolina", "Florida", "Mississippi",
                   "Kentucky", "Virginia"], hi=("Georgia",))
