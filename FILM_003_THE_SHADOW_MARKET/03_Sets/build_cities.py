"""Upper City + Lower City v2: built from Tripo HD hero assets + Sketchfab CC-BY kits + Poly Haven textures.
blender -b -P 03_Sets/build_cities.py -- upper|lower|both"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from setlib import *
from build_sets import street_floor, puddles, lantern_simple, OUT, GOLD, WARM
from build_upper_v3 import shadow_lantern_post
R = math.radians


FINAL = os.path.join(os.path.dirname(HERE), "02_Characters", "final")
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tools", "final"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tools"))


def person(name, loc, rot_z, pose="walk"):
    """Append a final character, pose it (walk / arms_down) via the character pipeline's pose aims."""
    import check_character as CC
    with bpy.data.libraries.load(os.path.join(FINAL, name + ".blend")) as (src, dst):
        dst.collections = [c for c in src.collections if c.upper() == name.upper()]
    col = dst.collections[0]; bpy.context.scene.collection.children.link(col)
    rig = next(o for o in col.all_objects if o.type == "ARMATURE")
    dirs, drop = CC.pose_defs()[pose]
    CC.apply_pose(rig, dirs, drop)
    rig.location = loc; rig.rotation_euler = (0, 0, rot_z)
    rig.hide_render = True
    return rig


def P(f, h, loc=(0, -500, 0), rot=0.0):
    o = import_prop(f, loc, h, rot)
    if o is None: print("MISSING PROP", f)
    return o


def upper():
    sc = reset(samples=16); sc.render.resolution_percentage = int(os.environ.get("PCT", "100"))
    world((0.3, 0.35, 0.6), hdri="evening_road_01_puresky_2k.hdr", hdri_strength=0.08)
    street_floor("UC_Street", 90, 30, wet=0.35, tint=(1.0, 0.85, 0.65))
    # pavement kerbs
    marble = texmat("UC_Marble", "plastered_wall_04", 0.4, (1.0, 0.9, 0.75))
    for s in (-1, 1): box(f"Kerb{s}", (5.2 * s, 35, 0.1), (3.0, 90, 0.2), marble)
    brass = mat("Brass", (0.8, 0.55, 0.2), rough=0.25, metal=1)
    facade = P("limestone_block.glb", 24); shop = P("jewel_shopfront.glb", 6.5); tower = P("upper_tower.glb", 110)
    statue = P("gold_statue.glb", 9); lamp = None; ship = P("upper_airship.glb", 14)
    ship2 = P("sf_airship.glb", 18)
    lant = P("golden_lantern.glb", 0.7)
    if lant: tint_prop(lant, (1, 1, 1))
    # facades lining both sides (alternating rotations for variety)
    for i in range(7):
        y = 4 + i * 13
        a = dup_prop(facade, (-14, y, 0), rot_z=R(random.uniform(-4, 4)), scale=facade.scale[0] * random.uniform(0.8, 1.25))
        b = dup_prop(facade, (14, y + 6, 0), rot_z=R(180 + random.uniform(-4, 4)), scale=facade.scale[0] * random.uniform(0.8, 1.25))
        # lit shop windows with displays + banners
        for side, yy in ((-1, y), (1, y + 6)):
            box(f"ShopWin{i}{side}", (9.3 * side, yy, 2.0), (0.05, 4.0, 2.4), mat(f"sw{i}{side}", (1, 0.62, 0.3), emit=3.5))
            for k in range(4):
                lantern_simple(f"Disp{i}{side}{k}", (9.1 * side, yy - 1.5 + k, 1.4 + (k % 2) * 0.6), 0.35, emit=14, shadow=(k % 2 == 0))
            box(f"Banner{i}{side}", (8.0 * side, yy + 2.5, 9.5), (0.05, 1.4, 5.0), mat(f"ban{i%3}", [(0.45, 0.05, 0.05), (0.08, 0.1, 0.3), (0.5, 0.3, 0.05)][i % 3], rough=0.7))
            box(f"BannerRod{i}{side}", (8.3 * side, yy + 2.5, 12.1), (0.8, 0.06, 0.06), brass)
    # hero lantern shop: left foreground, facing street
    dup_prop(shop, (-7.5, 4, 0), rot_z=0)
    dup_prop(shop, (7.5, 16, 0), rot_z=R(180))
    dup_prop(statue, (0, 34, 0), rot_z=R(180))
    for i in range(8):
        for s in (-1, 1):
            shadow_lantern_post(f"SLP{i}{s}", (4.2 * s, 2 + i * 9, 0.2), 4.6, brass, mat("slglass", GOLD, emit=25, alpha=0.95), mat("slcore", (0, 0, 0)))
            light(f"Lamp{i}{s}", "POINT", (4.2 * s, 2 + i * 9, 5.0), 400, GOLD, 0.4)
            light(f"ShopGlow{i}{s}", "AREA", (9.5 * s, 4 + i * 13 + (6 if s > 0 else 0), 2.5), 800, (1, 0.6, 0.25), 4, rot=(0, R(-90) * s, 0))
    # skyline: huge tripo towers + steampunk city silhouette
    for k, (x, y, h) in enumerate([(-38, 150, 170), (26, 190, 230), (62, 150, 150), (-80, 230, 210), (100, 260, 260), (-140, 300, 280), (150, 320, 240)]):
        t = dup_prop(tower, (x, y, 0), rot_z=R(k * 40), scale=h / 110 * tower.scale[0])
        t.scale = (t.scale[0] * 0.55, t.scale[1] * 0.55, t.scale[2])
    city = None
    if city:
        city.location = (0, 260, -5); city.scale = (city.scale[0] * 1.4,) * 3
    for o, l, rz in ((ship, (-22, 70, 42), R(20)), (ship2, (35, 120, 70), R(-150))):
        if o: o.location = l; o.rotation_euler.z = rz
    if ship: dup_prop(ship, (40, 60, 55), rot_z=R(200), scale=ship.scale[0] * 0.6)
    if False:
    glass = mat("DomeGlass", (1, 0.8, 0.5), rough=0.05, metal=0.0, alpha=0.75, emit=0.6, emit_color=GOLD)
    brass = mat("Brass", (0.8, 0.55, 0.2), rough=0.25, metal=1)
        d = sphere("Dome", (0, 95, 18), 20, glass, (1, 1, 0.8))
        for k in range(12):
            torus(f"DomeRib{k}", (0, 95, 18), 20, 0.25, brass, rot=(R(90), 0, k * math.pi / 12)).scale = (1, 1, 0.8)
    box("StreetEndPalace", (0, 105, 15), (60, 20, 30), marble)
    # warm backlight sky + haze
    for k in range(3):   # haze layers between tower ranks
        fog_box(f"HazeLayer{k}", (0, 140 + k * 60, 40), (500, 25, 90), 0.004, (1, 0.6, 0.4), noise=True)
    plane("Sky", (0, 380, 120), (1400, 500), backdrop_mat("UC_Sky", (0.02, 0.025, 0.07), (0.55, 0.25, 0.2), emit=1.5, horizon=0.35, clouds=0.35), rot=(R(90), 0, 0))
    light("MoonKey", "SUN", (0, 0, 50), 0.4, (0.5, 0.6, 1.0), 1.0, rot=(R(60), 0, R(-125)))
    light("SkyFill", "SUN", (0, 0, 50), 0.08, (0.95, 0.75, 0.6), 20, rot=(R(30), 0, R(20)))
    fog_box("UC_Haze", (0, 110, 25), (220, 160, 50), 0.0012, (1, 0.7, 0.45), aniso=0.6)
    fog_box("UC_StreetHaze", (0, 30, 3), (24, 70, 7), 0.02, (1, 0.75, 0.5), aniso=0.5)
    particles_scatter((0, 14, 4), (14, 25, 7), 500, mat("dust", (1, 0.8, 0.5), emit=3), 0.006)
    # people-scale dressing: brass benches, planters (cylinders with sphere topiary)
    hedge = mat("Topiary", (0.12, 0.18, 0.06), rough=0.8)
    for i in range(6):
        for s in (-1, 1):
            y = 7 + i * 13
            cyl(f"Planter{i}{s}", (5.4 * s, y, 0.6), 0.6, 1.0, brass, verts=16)
            sphere(f"PlanterGlow{i}{s}", (5.4 * s, y, 1.25), 0.25, mat("pglow", GOLD, emit=25))
    # pedestrians (final crowd characters)
    for k, (nm, x, y, rz, ps) in enumerate([("crowd_a", -2.5, 9, R(90), "walk"), ("pedestrian", 1.8, 14, R(-90), "walk"),
            ("crowd_b", -3.5, 20, R(80), "arms_down"), ("waiter", 3.6, 6.5, R(180), "arms_down"), ("crowd_c", 0.6, 26, R(95), "walk"),
            ("crowd_d", 2.8, 31, R(-85), "walk"), ("crowd_a", -1.4, 38, R(-90), "walk")]):
        try: person(nm, (x, y, 0.05), rz, ps)
        except Exception as e: print("PERSON FAIL", nm, e)
    # flower planters at kerb
    flower = [mat(f"fl{k}", c, rough=0.7) for k, c in enumerate([(0.7, 0.1, 0.12), (0.9, 0.6, 0.1), (0.6, 0.3, 0.55)])]
    leaf = mat("leaf", (0.1, 0.2, 0.06))
    for i in range(10):
        for s_ in (-1, 1):
            y = 3 + i * 6.5
            box(f"FBox{i}{s_}", (6.6 * s_, y, 0.45), (0.7, 2.2, 0.5), brass, bevel=0.03)
            for k in range(9):
                sphere(f"Fl{i}{s_}{k}", (6.6 * s_ + random.uniform(-0.25, 0.25), y + random.uniform(-1, 1), 0.8 + random.uniform(0, 0.15)), 0.13, flower[k % 3] if k % 2 else leaf)
    # carriage silhouette mid-street (brass steam cab)
    cab = mat("Cab", (0.12, 0.05, 0.03), rough=0.35, metal=0.5)
    box("CabBody", (-1.2, 23, 1.4), (1.5, 3.0, 1.6), cab, bevel=0.2)
    for dy in (-1.1, 1.1):
        for dx in (-0.8, 0.8): torus(f"Wheel{dx}{dy}", (-1.2 + dx, 23 + dy, 0.55), 0.5, 0.06, brass, rot=(0, R(90), 0))
    cyl("CabStack", (-1.2, 24.2, 2.6), 0.12, 1.0, brass)
    # foreground framing: lantern hanging very close left
    if lant: dup_prop(lant, (-1.3, -6.0, 2.0), scale=lant.scale[0] * 1.3)
    light("FGLanternGlow", "POINT", (-1.3, -6.0, 2.35), 15, GOLD, 0.1)
    box("FG_Rail", (0.6, -6.6, 0.9), (6, 0.08, 0.08), brass)
    for k in range(7): cyl(f"FG_Baluster{k}", (-2.4 + k, -6.6, 0.45), 0.04, 0.9, brass, verts=8)
    camera((1.0, -10, 2.2), (-0.5, 40, 12), lens=22, fstop=5, focus=16)
    return sc


def lower():
    sc = reset(samples=16); sc.render.resolution_percentage = int(os.environ.get("PCT", "100"))
    world((0.35, 0.45, 0.6), strength=0.6)
    street_floor("LC_Street", 60, 14, wet=1.0, tint=(0.55, 0.6, 0.68))
    ten = P("lower_tenement.glb", 13); stall = P("market_stall.glb", 3.6); pack = None
    for i in range(7):
        y = 2 + i * 7.5
        a = dup_prop(ten, (-7.0, y, 0), rot_z=R(random.uniform(-8, 8)))
        b = dup_prop(ten, (7.0, y + 3.5, 0), rot_z=R(180 + random.uniform(-8, 8)))
        for o in (a, b):
            if o: o.scale = (o.scale[0] * random.uniform(0.85, 1.15),) * 3
    if ten: tint_prop(ten, (0.75, 0.8, 0.92))
    for i in range(5):
        dup_prop(stall, (-3.2, 3 + i * 6, 0), rot_z=R(random.uniform(-10, 10)))
        lantern_simple(f"StallLantern{i}", (-2.0, 3 + i * 6, 2.5), 0.3, glow=WARM, emit=18)
        light(f"StallLight{i}", "POINT", (-1.9, 3 + i * 6, 2.3), 120, WARM, 0.15)
    for i in range(3):
        dup_prop(stall, (3.4, 8 + i * 9, 0), rot_z=R(180 + random.uniform(-10, 10)))
    for i in range(3):
        lantern_simple(f"RightLantern{i}", (3.4, 6 + i * 9, 2.8), 0.3, glow=WARM, emit=18)
        light(f"RightLight{i}", "POINT", (3.2, 6 + i * 9, 2.6), 90, WARM, 0.15)
    # laundry lines + cables across the street
    cloth = [mat(f"cloth{k}", c, rough=0.9) for k, c in enumerate([(0.5, 0.5, 0.55), (0.45, 0.35, 0.3), (0.35, 0.4, 0.5), (0.6, 0.58, 0.5)])]
    cable = mat("cable", (0.02, 0.02, 0.02))
    for j in range(6):
        y = 6 + j * 7; z = 6 + (j % 3) * 1.5
        cyl(f"Line{j}", (0, y, z), 0.015, 13, cable, rot=(0, R(90), 0), verts=4)
        for k in range(5):
            box(f"Laundry{j}{k}", (-4 + k * 2 + random.uniform(-0.3, 0.3), y, z - 0.45), (0.6, 0.03, 0.8), cloth[(j + k) % 4], rot=(0, 0, random.uniform(-0.2, 0.2)))
    # pipes
    rust = texmat("LC_Rust", "rusty_metal_02", 0.5, (0.6, 0.6, 0.65))
    for j in range(4):
        cyl(f"Pipe{j}", (-4.6, 8 + j * 9, 4.5), 0.12, 9, rust, verts=10)
    rain((0, 14, 6), (12, 34, 12), count=2500, length=0.35, m=mat("rain", (0.7, 0.8, 0.95), emit=0.25, alpha=0.2))
    puddles(16, ((-2.5, 2.5), (-2, 30)))
    fog_box("LC_Mist", (0, 25, 3), (16, 60, 6), 0.06, (0.55, 0.65, 0.8))
    # gold Upper City above / behind - out of reach
    tower = P("upper_tower.glb", 90)
    for k, (x, y) in enumerate([(-10, 90), (14, 110), (-30, 130)]):
        dup_prop(tower, (x, y, 25), rot_z=k)
    box("UpperCliff", (0, 85, 12), (200, 10, 26), mat("cliff", (0.06, 0.07, 0.09)))
    plane("LC_Sky", (0, 180, 50), (500, 220), backdrop_mat("LC_Sky", (0.08, 0.1, 0.16), (0.95, 0.6, 0.3), emit=1.6, horizon=0.5, clouds=0.45), rot=(R(90), 0, 0))
    light("Moon", "SUN", (0, 0, 40), 2.2, (0.55, 0.7, 1.0), 4, rot=(R(55), 0, R(200)))
    light("BlueFill", "SUN", (0, 0, 40), 0.6, (0.5, 0.65, 0.9), 30, rot=(R(10), 0, R(0)))
    light("BackRim", "SPOT", (0, 45, 14), 20000, (0.65, 0.78, 1.0), 2, spot=40, target=(0, 12, 0))
    for nm, x, y, rz, ps in [("butcher", -2.2, 9.2, 0, "arms_down"), ("crowd_c", 0.8, 6, R(95), "walk"), ("crowd_b", -0.6, 14, R(-80), "walk"),
                             ("baker", 2.4, 17, R(180), "arms_down"), ("crowd_d", 0.2, 22, R(90), "walk"), ("pedestrian", -1.2, 28, R(-95), "walk")]:
        try: person(nm, (x, y, 0.02), rz, ps)
        except Exception as e: print("PERSON FAIL", nm, e)
    # crates, barrels, sacks along walls
    wood = texmat("LC_Crate", "wood_planks_grey", 0.8, (0.45, 0.4, 0.35), wet=0.4)
    for k in range(24):
        sd = random.choice((-1, 1)); y = random.uniform(0, 32)
        if random.random() < 0.5: box(f"Crate{k}", (5.0 * sd, y, 0.3), (0.6, 0.6, 0.6), wood, rot=(0, 0, random.uniform(0, 1)))
        else: cyl(f"Barrel{k}", (5.0 * sd, y, 0.45), 0.35, 0.9, wood, verts=14)
    box("FG_Post", (2.6, -2.4, 3), (0.3, 0.3, 6), mat("fgdark", (0.01, 0.01, 0.012)))
    camera((0.6, -5, 1.6), (-0.4, 20, 3.4), lens=24, fstop=4, focus=9)
    return sc


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["both"]
    for nm, fn, f in (("upper", upper, "upper_city_street"), ("lower", lower, "lower_city_street")):
        if a[0] in (nm, "both"):
            fn(); bpy.context.scene.eevee.volumetric_tile_size = "8"; save(os.path.join(HERE, f + ".blend")); render(os.path.join(OUT, f + ".png")); print("DONE", f)
