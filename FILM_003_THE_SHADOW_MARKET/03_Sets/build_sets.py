"""Build VEYR production sets.  blender -b -P 03_Sets/build_sets.py -- <set|all> [--norender]
Writes 03_Sets/<set>.blend and review/sets_final/<set>.png (960x540 EEVEE)."""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from setlib import *

R = math.radians
FILM = os.path.dirname(HERE)
OUT = os.path.join(FILM, "review", "sets_final")
GOLD = (1.0, 0.62, 0.22)
WARM = (1.0, 0.45, 0.15)
VIOLET = (0.45, 0.2, 1.0)
TEAL = (0.1, 0.7, 0.75)


def street_floor(name, length, width, wet, tint=(1, 1, 1)):
    f = plane(name, (0, length / 2 - 6, 0), (width, length + 12), texmat(name, "cobblestone_floor_08", 0.45, tint, wet=wet, bump=0.4))
    return f


def puddles(n, area, seed=2):
    rnd = random.Random(seed)
    pm = mat("puddle", (0.02, 0.025, 0.03), rough=0.02, metal=0.0)
    pm.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 1.0
    for i in range(n):
        x = rnd.uniform(*area[0]); y = rnd.uniform(*area[1])
        o = cyl(f"Puddle{i}", (x, y, 0.012), 1, 0.005, pm, verts=20)
        o.scale = (rnd.uniform(0.4, 1.6), rnd.uniform(0.3, 1.0), 1); o.rotation_euler.z = rnd.uniform(0, 3)


def lantern_simple(name, loc, s, glow=GOLD, emit=12, shadow=False):
    brass = mat(name + "_brass", (0.55, 0.36, 0.12), rough=0.35, metal=1.0)
    glass = mat(name + "_glass", glow, emit=emit, alpha=0.9)
    cyl(name + "_cap", (loc[0], loc[1], loc[2] + 0.55 * s), 0.3 * s, 0.1 * s, brass, verts=12)
    cyl(name + "_base", (loc[0], loc[1], loc[2] - 0.5 * s), 0.32 * s, 0.08 * s, brass, verts=12)
    g = cyl(name + "_glass", loc, 0.25 * s, 1.0 * s, glass, verts=12)
    torus(name + "_ring", (loc[0], loc[1], loc[2] + 0.7 * s), 0.1 * s, 0.02 * s, brass, rot=(R(90), 0, 0))
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        cyl(name + f"_bar{k}", (loc[0] + math.cos(a) * 0.26 * s, loc[1] + math.sin(a) * 0.26 * s, loc[2]), 0.015 * s, 1.05 * s, brass, verts=6)
    if shadow:   # trapped shadow: black writhing shape inside
        sh = sphere(name + "_shadow", (loc[0], loc[1], loc[2] - 0.05 * s), 0.14 * s, mat("trapped_shadow", (0, 0, 0), rough=1), (0.8, 0.8, 1.7))
        d = sh.modifiers.new("disp", "DISPLACE"); tx = bpy.data.textures.new("shnoise", "CLOUDS"); tx.noise_scale = 0.3; d.texture = tx; d.strength = 0.08 * s
    return g


def airship(name, loc, s, hull_m, glow_m):
    h = sphere(name + "_hull", loc, 1.0, hull_m, (3.2 * s, 1.0 * s, 1.0 * s))
    box(name + "_gondola", (loc[0], loc[1], loc[2] - 1.2 * s), (2.2 * s, 0.6 * s, 0.5 * s), hull_m)
    box(name + "_lights", (loc[0], loc[1], loc[2] - 1.2 * s), (2.0 * s, 0.62 * s, 0.12 * s), glow_m)
    for sx in (-1, 1):
        box(name + f"_fin{sx}", (loc[0] - 2.9 * s, loc[1] + sx * 0.6 * s, loc[2]), (0.8 * s, 0.05 * s, 0.9 * s), hull_m)


def shopfront(name, x, y, side, w, h, wall_m, sign_txt, sign_col, window_col, trim_m, depth=0.5):
    """Facade block with a glowing window and a hanging sign. side=+1 faces -X (right side of street)."""
    rot = R(90) * side
    box(name, (x + side * depth / 2, y, h / 2), (depth, w, h), wall_m)
    win = mat(name + "_win", window_col, emit=4.0)
    box(name + "_window", (x - side * 0.01, y, 1.7), (0.06, w * 0.6, 1.8), win)
    box(name + "_frame", (x - side * 0.03, y, 1.7), (0.05, w * 0.66, 0.1), trim_m)
    box(name + "_frameB", (x - side * 0.03, y, 0.75), (0.08, w * 0.68, 0.15), trim_m)
    box(name + "_cornice", (x - side * 0.15, y, 3.1), (0.4, w + 0.1, 0.25), trim_m)
    box(name + "_awning", (x - side * 0.6, y, 2.95), (1.2, w * 0.8, 0.06), trim_m, rot=(0, R(-15) * side, 0))
    sm = mat(name + "_sign", sign_col, emit=10.0)
    t = text(name + "_signtxt", sign_txt, (x - side * 0.2, y, 3.6), 0.45, sm, rot=(R(90), 0, R(-90) * side))
    return t


# ============================================================ 1. Upper City jewellery street + skyline
def upper_city():
    sc = reset()
    world((0.9, 0.55, 0.3), hdri="moonless_golf_1k.hdr", hdri_strength=0.6, fog=0.012, fog_color=(1.0, 0.75, 0.5), aniso=0.5)
    street_floor("UC_Street", 60, 14, wet=0.25, tint=(1.0, 0.9, 0.75))
    marble = texmat("UC_Stone", "plastered_wall_04", 0.35, (1.0, 0.88, 0.7))
    brass = mat("UC_Brass", (0.75, 0.5, 0.18), rough=0.3, metal=1.0)
    dark = mat("UC_DarkTrim", (0.08, 0.05, 0.03), rough=0.5)
    signs = [("AURUM", GOLD), ("VEYRGOLD", (1, 0.8, 0.4)), ("GEMS", (1, 0.5, 0.25)), ("LUMEN & CO", GOLD), ("JEWELS", (1, 0.7, 0.3)), ("ORO", WARM)]
    for i in range(6):
        y = 2 + i * 6.5
        for side in (-1, 1):
            hh = 7 + (i * 3 + side) % 4 * 1.5
            shopfront(f"UC_Shop{i}{side}", 6.5 * side, y, side, 6, hh, marble, signs[(i + (side > 0)) % 6][0],
                      signs[(i + 2 * (side > 0)) % 6][1], (1, 0.72, 0.4), brass)
            # upper storeys with windows
            box(f"UC_Upper{i}{side}", (7.5 * side, y, hh + 6), (2.5, 6, 12), window_mat(f"UC_W{i}{side}", (0.45, 0.32, 0.2), (1, 0.7, 0.35), 0.6, (1.2, 1.6), 5, seed=i))
    # THE lantern-shop window (hero, left side foreground) with trapped shadows
    shop_x = -6.4
    box("LanternShop_Interior", (shop_x - 0.9, 6.5, 1.7), (1.6, 4.0, 2.2), mat("ls_back", (0.25, 0.12, 0.04), emit=0.6))
    for k in range(5):
        for row in range(2):
            lantern_simple(f"ShopLantern{k}{row}", (shop_x - 0.4, 5.0 + k * 0.75, 1.2 + row * 0.95), 0.55, emit=14, shadow=True)
    # street lamps
    for i in range(5):
        for side in (-1, 1):
            x = 4.6 * side; y = i * 8 + 4
            cyl(f"Lamp{i}{side}", (x, y, 2.2), 0.06, 4.4, brass, verts=8)
            lantern_simple(f"LampL{i}{side}", (x, y, 4.6), 0.7, emit=18)
            light(f"LampLight{i}{side}", "POINT", (x, y, 4.4), 120, GOLD, 0.3)
    # skyline: futuristic towers, painted backdrop
    tower = window_mat("UC_Tower", (0.25, 0.17, 0.1), (1, 0.75, 0.4), 0.45, (0.8, 1.3), 6)
    silhouette_skyline("UC_Towers", -60, 60, 75, 0, 30, 90, tower, count=26, seed=3)
    silhouette_skyline("UC_TowersFar", -120, 120, 150, 0, 50, 140, mat("UC_far", (0.55, 0.35, 0.22), emit=0.4), count=30, seed=5)
    # crown tower w/ glowing ring
    box("Spire", (8, 110, 70), (8, 8, 140), tower)
    torus("SpireRing", (8, 110, 120), 10, 0.5, mat("ring_glow", GOLD, emit=20), rot=(0, 0, 0))
    bd = plane("Backdrop_Sky", (0, 250, 80), (700, 300), backdrop_mat("UC_Sky", (0.25, 0.12, 0.18), (1.0, 0.6, 0.3), emit=1.5, horizon=0.4), rot=(R(90), 0, 0))
    # airships
    hull = mat("Hull", (0.3, 0.2, 0.12), rough=0.5, metal=0.4)
    for i, (p, s) in enumerate([((-18, 70, 45), 3.0), ((25, 120, 70), 4.0), ((-40, 160, 90), 5.0)]):
        airship(f"Airship{i}", p, s, hull, mat(f"aglow{i}", GOLD, emit=15))
    # sun key + fill
    light("Sun", "SUN", (0, 0, 50), 3.0, (1.0, 0.7, 0.45), 2, rot=(R(78), 0, R(180)))
    light("Bounce", "AREA", (0, 10, 12), 600, (1, 0.6, 0.3), 25, rot=(0, 0, 0))
    fog_box("UC_Haze", (0, 30, 3), (16, 60, 6), 0.05, (1, 0.8, 0.55))
    particles_scatter((0, 12, 4), (12, 25, 7), 500, mat("dust", (1, 0.8, 0.5), emit=3), 0.006)
    # foreground framing: dark hanging sign silhouette + pillar
    box("FG_Pillar", (-3.6, -4.5, 3), (0.6, 0.6, 6), dark)
    box("FG_SignBar", (-2.2, -4.4, 4.6), (2.8, 0.1, 0.1), dark)
    box("FG_Sign", (-1.6, -4.4, 3.9), (1.3, 0.06, 1.1), dark)
    camera((1.8, -8, 1.8), (-0.5, 20, 6.0), lens=24, fstop=4, focus=14)
    return sc


# ============================================================ 2. Lower City street / market
def lower_city():
    sc = reset()
    world((0.25, 0.32, 0.45), hdri="dikhololo_night_1k.hdr", hdri_strength=1.2, fog=0.03, fog_color=(0.55, 0.65, 0.8), aniso=0.4)
    street_floor("LC_Street", 50, 12, wet=1.0, tint=(0.6, 0.65, 0.72))
    brick = texmat("LC_Brick", "castle_brick_07", 0.5, (0.55, 0.58, 0.65), wet=0.5)
    plaster = texmat("LC_Plaster", "plastered_wall_04", 0.4, (0.45, 0.5, 0.56), wet=0.4)
    wood = texmat("LC_Wood", "wood_planks_grey", 0.6, (0.5, 0.45, 0.4), wet=0.5)
    rust = texmat("LC_Rust", "rusty_metal_02", 0.5, (0.6, 0.6, 0.65))
    for i in range(7):
        y = i * 5.5
        for side in (-1, 1):
            h = 9 + ((i * 7 + side * 3) % 5)
            lean = R(2.5) * side * ((i % 2) * 2 - 1)
            b = box(f"LC_Bld{i}{side}", (6.2 * side, y, h / 2), (3, 5.2, h), brick if (i + side) % 2 else plaster, rot=(lean, 0, 0))
            box(f"LC_Win{i}{side}", (4.68 * side, y, h * 0.6), (0.05, 5, h * 0.5), window_mat(f"LC_W{i}{side}", (0.1, 0.1, 0.12), (1, 0.6, 0.3), 0.25, (1.3, 1.8), 3, seed=i * 2 + side))
            box(f"LC_Roofhang{i}{side}", (4.9 * side, y, h), (0.8, 5.4, 0.2), rust)
    # stalls along the left, butcher & bakery on the right
    canvas = [mat(f"canvas{i}", c, rough=0.9) for i, c in enumerate([(0.25, 0.3, 0.35), (0.35, 0.22, 0.18), (0.2, 0.25, 0.22)])]
    for i in range(5):
        y = 3 + i * 5
        x = -3.6
        box(f"Stall{i}_table", (x, y, 0.9), (1.4, 3, 0.1), wood)
        for px, py in ((-0.6, -1.4), (0.6, -1.4), (-0.6, 1.4), (0.6, 1.4)):
            cyl(f"Stall{i}_leg{px}{py}", (x + px, y + py, 1.25), 0.04, 2.5, wood, verts=6)
        box(f"Stall{i}_roof", (x + 0.2, y, 2.55), (1.9, 3.3, 0.04), canvas[i % 3], rot=(0, R(-12), 0))
        for k in range(6):
            box(f"Stall{i}_crate{k}", (x + random.uniform(-0.5, 0.5), y + random.uniform(-1.2, 1.2), 1.05), (0.4, 0.3, 0.2), wood, rot=(0, 0, random.uniform(0, 1)))
        lantern_simple(f"StallLantern{i}", (x + 0.6, y, 2.15), 0.35, glow=WARM, emit=10)
        light(f"StallLight{i}", "POINT", (x + 0.6, y, 2.0), 40, WARM, 0.2)
    # butcher: hanging meat hooks
    meat = mat("meat", (0.35, 0.06, 0.05), rough=0.5)
    shopfront("Butcher", 4.7, 6, 1, 5, 4, plaster, "BUTCHER", (0.9, 0.3, 0.2), (0.9, 0.5, 0.3), rust)
    for k in range(4):
        cyl(f"Hook{k}", (4.0, 4.6 + k * 0.8, 2.6), 0.01, 0.4, rust, verts=4)
        sphere(f"Meat{k}", (4.0, 4.6 + k * 0.8, 2.0), 0.22, meat, (0.8, 0.6, 1.6))
    shopfront("Bakery", 4.7, 13, 1, 5, 4, plaster, "BREAD", WARM, (1, 0.6, 0.25), rust)
    # rain, puddles, steam
    rain((0, 14, 6), (12, 34, 12), count=9000, length=0.4)
    puddles(14, ((-3, 3), (-2, 25)))
    fog_box("LC_GroundMist", (0, 15, 1.2), (12, 40, 2.5), 0.12, (0.6, 0.7, 0.85))
    # Upper City looming above (gold, out of reach) - painted
    plane("UC_Glow_Backdrop", (0, 60, 30), (120, 80), backdrop_mat("LC_Sky", (0.06, 0.08, 0.12), (0.9, 0.55, 0.25), emit=1.2, horizon=0.55, clouds=0.4), rot=(R(90), 0, 0))
    silhouette_skyline("LC_Far", -40, 40, 48, 0, 15, 35, mat("lc_far", (0.04, 0.05, 0.07)), count=25, seed=9, spires=False)
    light("Moon", "SUN", (0, 0, 40), 1.0, (0.55, 0.7, 1.0), 3, rot=(R(60), 0, R(200)))
    light("BackRim", "SPOT", (0, 36, 12), 4000, (0.7, 0.8, 1.0), 2, spot=50, target=(0, 10, 0))
    box("FG_Beam", (2.8, -2.6, 4.2), (0.4, 0.4, 8.4), mat("fgdark", (0.01, 0.01, 0.012)))
    box("FG_Hang", (-1.0, -2.4, 6.3), (5, 0.25, 0.25), mat("fgdark2", (0.01, 0.01, 0.012)))
    camera((0.8, -5, 1.5), (-0.6, 18, 2.6), lens=26, fstop=3.5, focus=8)
    return sc


# ============================================================ 3. Bakery counter interior
def bakery():
    sc = reset()
    world((0.02, 0.02, 0.03), fog=0.04, fog_color=(1, 0.75, 0.5), aniso=0.6)
    wood = texmat("BK_Wood", "wood_table_001", 0.8, (0.9, 0.7, 0.5))
    floor = texmat("BK_Floor", "wood_planks_grey", 0.5, (0.6, 0.45, 0.32))
    wall = texmat("BK_Wall", "red_brick_03", 0.6, (0.8, 0.6, 0.5))
    plane("BK_FloorP", (0, 0, 0), (10, 10), floor)
    box("BK_WallBack", (0, 3.5, 2), (10, 0.3, 4), wall); box("BK_WallL", (-4, 0, 2), (0.3, 8, 4), wall)
    box("BK_Ceiling", (0, 0, 4), (10, 8, 0.2), wood)
    for x in (-3, -1, 1, 3): box(f"BK_Beam{x}", (x, 0, 3.8), (0.25, 8, 0.3), wood)
    box("Counter", (0.3, 0.5, 0.5), (4.5, 1.0, 1.0), wood, bevel=0.03)
    box("CounterTop", (0.3, 0.5, 1.03), (4.7, 1.15, 0.08), wood, bevel=0.02)
    bread = mat("bread", (0.75, 0.42, 0.15), rough=0.6)
    for i in range(14):
        sphere(f"Loaf{i}", (-1.5 + i * 0.27, 0.45 + random.uniform(-0.2, 0.2), 1.15), 0.12, bread, (1.3, 0.8, 0.6))
    for row in range(3):
        box(f"Shelf{row}", (0, 3.2, 1.2 + row * 0.7), (6, 0.5, 0.05), wood)
        for i in range(10):
            sphere(f"ShelfBread{row}{i}", (-2.6 + i * 0.58, 3.2, 1.3 + row * 0.7), 0.13, bread, (1.6, 0.8, 0.6))
    bc = import_prop("bakery_counter.glb", (0.2, 1.6, 0), 3.4, R(-90))
    oven = mat("oven_glow", (1, 0.35, 0.08), emit=25)
    box("OvenBody", (-3.2, 2.5, 1.2), (1.4, 1.4, 2.4), wall)
    cyl("OvenMouth", (-3.2, 1.78, 1.0), 0.4, 0.05, oven, rot=(R(90), 0, 0))
    light("OvenLight", "POINT", (-3.0, 1.4, 1.0), 300, (1, 0.45, 0.15), 0.3)
    box("Window", (3.9, 0.5, 2), (0.1, 2.5, 2), mat("bk_win", (0.4, 0.5, 0.7), emit=2))
    light("WindowCool", "AREA", (4.5, 0.5, 2), 300, (0.5, 0.65, 1.0), 2.5, rot=(0, R(-90), 0))
    lantern_simple("BK_Lantern", (0.3, 0.6, 2.8), 0.5, glow=WARM, emit=14)
    light("BK_Key", "POINT", (0.3, 0.6, 2.6), 250, (1, 0.6, 0.3), 0.3)
    particles_scatter((0, 1, 2), (6, 4, 3.5), 300, mat("flour", (1, 0.9, 0.7), emit=1), 0.004)
    box("FG_Jar", (2.3, -1.6, 1.3), (0.4, 0.4, 0.6), mat("fg_dark", (0.03, 0.02, 0.015)))
    camera((2.6, -3.2, 1.5), (-0.8, 2.0, 1.3), lens=28, fstop=2.8, focus=4.0)
    return sc


# ============================================================ 4. Bridge / river
def bridge():
    sc = reset()
    world((0.3, 0.38, 0.52), hdri="dikhololo_night_1k.hdr", hdri_strength=1.0, fog=0.025, fog_color=(0.55, 0.62, 0.78))
    stone = texmat("BR_Stone", "castle_brick_07", 0.4, (0.5, 0.55, 0.6), wet=0.6)
    water = mat("River", (0.02, 0.03, 0.04), rough=0.08)
    w = plane("RiverWater", (0, 0, -3), (300, 300), water)
    wd = w.modifiers.new("ripple", "DISPLACE"); t = bpy.data.textures.new("rip", "CLOUDS"); t.noise_scale = 1.5
    sub = w.modifiers.new("sub", "SUBSURF"); sub.levels = 0; sub.render_levels = 0
    w.modifiers.move(1, 0); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.subdivide(number_cuts=80); bpy.ops.object.mode_set(mode="OBJECT")
    wd.texture = t; wd.strength = 0.12
    # arched stone bridge along X
    box("BridgeDeck", (0, 20, 1.5), (60, 6, 1.0), stone)
    for k in range(-2, 3):
        box(f"Pier{k}", (k * 12, 20, -1), (2.5, 6.2, 4), stone)
        torus(f"Arch{k}", (k * 12 + 6, 20, -1.0), 4.8, 0.6, stone, rot=(R(90), 0, 0))
    box("ParapetN", (0, 17.2, 2.5), (60, 0.4, 1.0), stone); box("ParapetS", (0, 22.8, 2.5), (60, 0.4, 1.0), stone)
    iron = mat("iron", (0.05, 0.05, 0.06), rough=0.4, metal=1)
    for k in range(-5, 6):
        x = k * 5
        cyl(f"BLamp{k}", (x, 17.2, 4), 0.07, 3, iron, verts=8)
        lantern_simple(f"BLampL{k}", (x, 17.2, 5.6), 0.6, glow=WARM, emit=16)
        light(f"BLampLt{k}", "POINT", (x, 17.0, 5.4), 150, WARM, 0.3)
        o = cyl(f"Reflect{k}", (x, 15, -2.98), 0.25, 0.01, mat(f"refl{k}", WARM, emit=3, alpha=0.6), verts=12); o.scale = (0.4, 6, 1)
    # cities on both banks: lower (grey) near, upper gold on cliff behind
    silhouette_skyline("BR_Lower", -80, 80, 45, -3, 8, 22, window_mat("br_low", (0.08, 0.09, 0.11), (1, 0.6, 0.3), 0.15, (1.2, 1.6), 3), count=40, seed=12, spires=False)
    box("Cliff", (0, 80, 10), (300, 20, 30), stone)
    silhouette_skyline("BR_Upper", -90, 90, 85, 25, 25, 70, window_mat("br_up", (0.3, 0.2, 0.12), GOLD, 0.5, (0.9, 1.4), 6), count=30, seed=13)
    plane("BR_Sky", (0, 200, 60), (600, 250), backdrop_mat("BR_SkyM", (0.05, 0.07, 0.12), (0.8, 0.5, 0.3), emit=1.2, horizon=0.4, clouds=0.5), rot=(R(90), 0, 0))
    airship("BR_Airship", (-25, 90, 70), 4, mat("bh", (0.15, 0.1, 0.08), metal=0.4), mat("bg", GOLD, emit=15))
    rain((0, 15, 5), (40, 30, 18), count=8000, length=0.5)
    fog_box("RiverMist", (0, 15, -2), (120, 60, 3), 0.15, (0.6, 0.68, 0.8))
    light("Moon", "SUN", (0, 0, 30), 1.0, (0.6, 0.72, 1.0), 2, rot=(R(65), 0, R(160)))
    camera((-22, -8, 1.0), (5, 25, 6), lens=24, fstop=0)
    return sc


# ============================================================ 5. Shadow Market interior
def shadow_market():
    sc = reset()
    world((0.01, 0.005, 0.02), fog=0.05, fog_color=(0.55, 0.4, 0.9), aniso=0.6)
    stone = texmat("SM_Stone", "castle_brick_07", 0.25, (0.35, 0.3, 0.45))
    floor = texmat("SM_Floor", "cobblestone_floor_08", 0.3, (0.35, 0.3, 0.42), wet=0.6)
    brass = mat("SM_Brass", (0.6, 0.4, 0.15), rough=0.3, metal=1)
    plane("SM_FloorP", (0, 10, 0), (40, 50), floor)
    # cavern: tall arched colonnade receding
    for i in range(8):
        y = i * 5
        for side in (-1, 1):
            cyl(f"Column{i}{side}", (7 * side, y, 9), 0.8, 18, stone, verts=16)
            torus(f"ColCap{i}{side}", (7 * side, y, 17.5), 1.0, 0.25, brass)
        torus(f"Vault{i}", (0, y, 17.5), 7, 0.6, stone, rot=(R(90), 0, 0))
    box("SM_WallL", (-12, 15, 12), (1, 50, 24), stone); box("SM_WallR", (12, 15, 12), (1, 50, 24), stone)
    box("SM_Back", (0, 38, 12), (24, 1, 24), stone)
    # shelves of shadow jars along the walls
    jar_glass = mat("JarGlass", (0.6, 0.5, 1.0), rough=0.05, alpha=0.35, emit=0.6, emit_color=VIOLET)
    shadow = mat("JarShadow", (0, 0, 0), rough=1)
    for side in (-1, 1):
        for row in range(5):
            box(f"Shelf{side}{row}", (10.5 * side, 15, 1 + row * 1.6), (1.2, 40, 0.1), brass)
            for k in range(22):
                y = -4 + k * 1.8 + (row % 2) * 0.9
                cyl(f"Jar{side}{row}{k}", (10.4 * side, y, 1.45 + row * 1.6), 0.28, 0.8, jar_glass, verts=12)
                sphere(f"JarSh{side}{row}{k}", (10.4 * side, y, 1.4 + row * 1.6), 0.18, shadow, (1, 1, 1.4))
    # extraction machine: centrepiece with three rings (Tripo prop placed inside if available)
    mx, my = 0, 26
    cyl("Machine_Base", (mx, my, 0.5), 3, 1, brass, verts=32)
    cyl("Machine_Chamber", (mx, my, 4), 1.3, 6, mat("chamber", VIOLET, emit=6, alpha=0.6), verts=32)
    sphere("Machine_CoreShadow", (mx, my, 4), 0.7, shadow, (1, 1, 1.8))
    cyl("Machine_Top", (mx, my, 7.3), 1.8, 0.6, brass, verts=32)
    for k, (R_, rot) in enumerate([(3.0, (R(90), 0, R(20))), (3.8, (R(70), R(30), 0)), (4.6, (R(100), R(-20), R(50)))]):
        torus(f"Machine_Ring{k}", (mx, my, 4), R_, 0.18, brass, rot=rot)
    for k in range(6):
        a = k * math.pi / 3
        cyl(f"Pipe{k}", (mx + math.cos(a) * 2.2, my + math.sin(a) * 2.2, 9), 0.15, 18, brass, verts=8)
    prop = import_prop("extraction_machine.glb", (mx, my - 3.5, 0), 6.5, R(20), "TripoMachine")
    desk = import_prop("merchant_desk.glb", (-3.8, 12.5, 0), 3.2, R(-70))
    jars = import_prop("shadow_jars.glb", (-9.6, 4, 0), 5.5, 0)
    for k in range(1, 8):
        dup_prop(jars, (-9.6, 4 + k * 4.2, 0), rot_z=0)
        dup_prop(jars, (9.6, 2 + k * 4.2, 0), rot_z=R(180))
    light("MachineGlow", "POINT", (mx, my - 1.5, 4), 3000, VIOLET, 1.0)
    light("MachineTop", "SPOT", (mx, my - 4, 22), 15000, (0.6, 0.5, 1.0), 1, spot=30, target=(mx, my, 3))
    # merchant's desk (foreground-mid, left) with gold lantern = only warm accent
    wood = texmat("SM_Desk", "wood_table_001", 0.8, (0.35, 0.2, 0.15))
    lantern_simple("MerchantLantern", (-2.3, 11.6, 1.75), 0.45, glow=GOLD, emit=20, shadow=True)
    light("DeskWarm", "POINT", (-2.4, 11.8, 1.8), 120, GOLD, 0.2)
    # hanging cages/lanterns from vaults
    for i in range(10):
        p = (random.uniform(-5, 5), random.uniform(2, 34), random.uniform(10, 15))
        cyl(f"Chain{i}", (p[0], p[1], p[2] + 3), 0.02, 6, brass, verts=4)
        lantern_simple(f"Cage{i}", p, 1.0, glow=(0.6, 0.4, 1.0), emit=6, shadow=True)
    particles_scatter((0, 18, 6), (16, 36, 12), 700, mat("motes", (0.6, 0.4, 1.0), emit=4), 0.012)
    fog_box("SM_FloorFog", (0, 18, 1), (22, 40, 2), 0.25, (0.5, 0.35, 0.9))
    light("TealRim", "AREA", (8, 4, 12), 1500, TEAL, 6, rot=(R(60), 0, R(120)))
    box("FG_Col", (4.3, 0.5, 8), (0.9, 0.9, 16), mat("fgk", (0.005, 0.004, 0.008)))
    camera((2.0, -2, 2.0), (-0.5, 24, 5.2), lens=22, fstop=4, focus=13)
    return sc


# ============================================================ 6. Apartment
def apartment():
    sc = reset()
    world((0.02, 0.025, 0.04), fog=0.015, fog_color=(0.8, 0.7, 0.6))
    floor = texmat("AP_Floor", "wood_planks_grey", 0.6, (0.55, 0.42, 0.3))
    wall = texmat("AP_Wall", "plastered_wall_04", 0.5, (0.65, 0.55, 0.45))
    wood = texmat("AP_Wood", "wood_table_001", 0.8, (0.6, 0.42, 0.3))
    plane("AP_FloorP", (0, 0, 0), (5, 4), floor)
    box("AP_WallBack", (0, 2, 1.5), (5, 0.15, 3), wall); box("AP_WallL", (-2.5, 0, 1.5), (0.15, 4, 3), wall)
    box("AP_WallR", (2.5, 0, 1.5), (0.15, 4, 3), wall)
    box("AP_Ceiling", (0, 0, 2.6), (5, 4, 0.1), wood, rot=(R(-6), 0, 0))
    # window with rain + blue night (back wall, right)
    box("Window_Night", (1.2, 1.94, 1.6), (1.0, 0.02, 1.1), mat("ap_night", (0.25, 0.35, 0.6), emit=1.5))
    for dx in (-0.5, 0, 0.5): box(f"WinBarV{dx}", (1.2 + dx, 1.9, 1.6), (0.05, 0.06, 1.15), wood)
    for dz in (-0.55, 0, 0.55): box(f"WinBarH{dz}", (1.2, 1.9, 1.6 + dz), (1.05, 0.06, 0.05), wood)
    light("CandleBounce", "AREA", (-0.4, -0.6, 2.4), 25, (1, 0.5, 0.25), 1.5, rot=(0, 0, 0))
    light("Moonlight", "AREA", (1.2, 2.6, 1.8), 200, (0.5, 0.65, 1.0), 1.0, target=(0.4, -0.5, 0.4))
    # table + candle (key)
    box("Table", (-0.6, 0.4, 0.75), (1.2, 0.8, 0.05), wood)
    for px, py in ((-0.5, -0.32), (0.5, -0.32), (-0.5, 0.32), (0.5, 0.32)):
        box(f"TableLeg{px}{py}", (-0.6 + px, 0.4 + py, 0.37), (0.05, 0.05, 0.74), wood)
    cyl("Candle", (-0.4, 0.4, 0.86), 0.03, 0.17, mat("wax", (0.9, 0.85, 0.7), rough=0.6), verts=12)
    sphere("Flame", (-0.4, 0.4, 0.98), 0.015, mat("flame", (1, 0.6, 0.2), emit=60), (1, 1, 2.2))
    light("CandleLight", "POINT", (-0.4, 0.38, 1.0), 90, (1, 0.55, 0.22), 0.03)
    cyl("Bowl", (-0.8, 0.3, 0.81), 0.1, 0.06, mat("bowl", (0.4, 0.3, 0.25)), verts=16)
    box("Chair", (-0.6, -0.25, 0.45), (0.45, 0.45, 0.05), wood); box("ChairBack", (-0.6, -0.47, 0.75), (0.45, 0.04, 0.6), wood)
    # bed (left, against wall) with Mara's blanket
    box("BedFrame", (-1.8, 1.0, 0.25), (1.2, 1.9, 0.3), wood)
    box("Mattress", (-1.8, 1.0, 0.48), (1.1, 1.8, 0.18), mat("linen", (0.7, 0.65, 0.55), rough=0.9), bevel=0.05)
    box("Blanket", (-1.8, 0.8, 0.59), (1.15, 1.3, 0.06), mat("blanket", (0.45, 0.12, 0.08), rough=0.95), bevel=0.03)
    sphere("Pillow", (-1.8, 1.7, 0.62), 0.25, mat("pillow", (0.8, 0.75, 0.65)), (1.6, 0.8, 0.4))
    # shelf, hairbrush, coat hook with rust scarf
    box("Shelf", (0.2, 1.85, 1.9), (1.0, 0.2, 0.03), wood)
    for i in range(4): cyl(f"ShelfJar{i}", (-0.1 + i * 0.2, 1.85, 2.0), 0.05, 0.16, mat(f"sj{i}", (0.3, 0.25, 0.2)), verts=10)
    box("Scarf", (2.38, 0.6, 1.5), (0.04, 0.2, 0.7), mat("scarf", (0.75, 0.25, 0.05), rough=0.9))
    particles_scatter((0, 0.5, 1.4), (4.5, 3, 2.5), 120, mat("apdust", (1, 0.8, 0.6), emit=0.8), 0.0025)
    box("FG_Door", (1.6, -1.9, 1.3), (0.15, 0.15, 2.6), mat("apfg", (0.01, 0.008, 0.006)))
    camera((1.9, -1.7, 1.35), (-0.3, 1.2, 0.95), lens=20, fstop=2.8, focus=2.4)
    sc.eevee.taa_render_samples = 48
    return sc


# ============================================================ 7. Restaurant facade (Upper City)
def restaurant():
    sc = reset()
    world((0.12, 0.08, 0.1), hdri="moonless_golf_1k.hdr", hdri_strength=0.6, fog=0.02, fog_color=(0.9, 0.6, 0.45))
    street_floor("RS_Street", 30, 16, wet=0.7, tint=(0.8, 0.7, 0.6))
    marble = texmat("RS_Stone", "plastered_wall_04", 0.3, (0.9, 0.75, 0.6))
    brass = mat("RS_Brass", (0.75, 0.5, 0.18), rough=0.3, metal=1.0)
    box("RS_Facade", (0, 8, 6), (16, 1.0, 12), marble)
    box("RS_Upper", (0, 8.2, 13), (16, 1, 4), window_mat("RS_UW", (0.3, 0.2, 0.15), GOLD, 0.7, (1.2, 1.6), 5))
    big = mat("RS_GlassWarm", (1, 0.62, 0.3), emit=6)
    for k in range(4):
        x = -6 + k * 4
        box(f"RS_Window{k}", (x, 7.48, 2.2), (2.6, 0.05, 3.2), big)
        box(f"RS_Mullion{k}", (x, 7.4, 2.2), (0.08, 0.08, 3.2), brass)
        torus(f"RS_Arch{k}", (x, 7.45, 3.8), 1.35, 0.1, brass, rot=(R(90), 0, 0))
        # diners in silhouette: pure black shapes against the glow
        sphere(f"Diner{k}a", (x - 0.6, 7.7, 1.7), 0.18, mat("sil", (0, 0, 0)), (1, 1, 1.1))
        box(f"Diner{k}b", (x - 0.6, 7.7, 1.2), (0.5, 0.2, 0.7), mat("sil", (0, 0, 0)))
        box(f"Table{k}", (x + 0.3, 7.7, 1.0), (0.8, 0.5, 0.05), mat("sil", (0, 0, 0)))
    rf = import_prop("restaurant_facade.glb", (0, 7.2, 0), 11, R(-90))
    box("RS_Door", (8.5, 7.48, 1.6), (1.6, 0.05, 3.2), mat("door", (0.12, 0.05, 0.03), rough=0.4))
    box("RS_Canopy", (0, 6.2, 4.4), (17, 2.5, 0.15), mat("canopy", (0.35, 0.05, 0.05), rough=0.8), rot=(R(8), 0, 0))
    text("RS_Sign", "LA DORÉE", (0, 7.3, 5.6), 1.1, mat("rs_sign", GOLD, emit=18))
    for x in (-8.2, 8.2):
        cyl(f"RS_Lamp{x}", (x, 6.2, 2), 0.06, 4, brass, verts=8)
        lantern_simple(f"RS_LampL{x}", (x, 6.2, 4.2), 0.7, emit=18)
        light(f"RS_LampLt{x}", "POINT", (x, 6.0, 4.0), 200, GOLD, 0.3)
    light("RS_Spill", "AREA", (0, 5.5, 2.5), 1200, (1, 0.6, 0.3), 14, rot=(R(-90), 0, 0))
    # outside in the rain: a cold lower-city gutter in front (contrast)
    rain((0, 3, 5), (20, 12, 10), count=5000, length=0.4)
    puddles(8, ((-7, 7), (-1, 5)))
    plane("RS_Sky", (0, 80, 30), (300, 120), backdrop_mat("RS_SkyM", (0.05, 0.04, 0.08), (0.6, 0.35, 0.2), emit=1.0), rot=(R(90), 0, 0))
    silhouette_skyline("RS_Tw", -40, 40, 40, 0, 20, 50, window_mat("rs_tw", (0.2, 0.14, 0.1), GOLD, 0.4, (0.9, 1.4), 5), count=16, seed=21)
    box("FG_Railing", (0, -3.2, 0.5), (12, 0.1, 0.08), mat("rail", (0.01, 0.01, 0.01)))
    for x in range(-6, 7, 1): box(f"FG_Bar{x}", (x, -3.2, 0.25), (0.05, 0.05, 0.5), mat("rail", (0.01, 0.01, 0.01)))
    camera((-3, -6, 1.0), (1.0, 7, 3.6), lens=22, fstop=4, focus=11)
    return sc


SETS = {"upper_city_street": upper_city, "lower_city_street": lower_city, "bakery_interior": bakery,
        "bridge_river": bridge, "shadow_market": shadow_market, "apartment": apartment, "restaurant_facade": restaurant}

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["all"]
    names = list(SETS) if args[0] == "all" else args[0].split(",")
    os.makedirs(OUT, exist_ok=True)
    for nm in names:
        SETS[nm]()
        save(os.path.join(HERE, nm + ".blend"))
        if "--norender" not in args:
            render(os.path.join(OUT, nm + ".png"))
        print("DONE", nm)
