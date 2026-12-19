"""Greybox sets. Each builder makes its set around the origin and returns a dict of useful points.

LOWER  street along X, facades at y=+-5, bakery on the north facade at x=0, gate at x=-8, shelter at x=6
MARKET hall 30 x 20, extraction chair at origin (faces +X), shadow wall at y=+6, counter at (4,-3)
APT    room x -2.5..2.5, y -2..2; table at origin, shadow wall y=+2, door on x=+2.5 wall, window y=+2
UPPER  street along X, facades at y=+-6, restaurant window on north facade x=-1..3, hero lantern (0.6,5.3,2.6)
BRIDGE deck along X at z=0, railings y=+-2, gold sky to +Y
MATTE  aerial city (river along X at y=0: gold north / charcoal south)
"""
import math, random
import bpy
from common import *

# palettes
AMBER = (1.0, 0.55, 0.18)
GOLDL = (1.0, 0.72, 0.3)
TEAL = (0.1, 0.75, 0.7)
VIOLET = (0.45, 0.25, 0.8)
BLUE = (0.35, 0.5, 0.85)
CHAR = (0.07, 0.08, 0.1)


def lantern(loc, r=0.12, h=0.32, strength=6.0, light_e=30.0, with_light=True, frame=True, col=GOLDL):
    g = cyl(loc, r, h, emit_mat("lantern_glow", col, strength), verts=12, name="lantern")
    if frame:
        cyl((loc[0], loc[1], loc[2] + h / 2 + 0.02), r * 1.15, 0.04, mat("brass", (0.25, 0.17, 0.07), metal=0.6), verts=12)
        cyl((loc[0], loc[1], loc[2] - h / 2 - 0.02), r * 1.15, 0.04, mat("brass", (0.25, 0.17, 0.07), metal=0.6), verts=12)
    if with_light:
        light("POINT", (loc[0], loc[1], loc[2]), col, light_e, size=0.1, shadow=False)
    return g


def skyline(y0, x_range=(-60, 60), h_range=(8, 22), wall=(0.03, 0.035, 0.05), lit=AMBER, depth=6, seed=0,
            facing_y=-1, frac=0.35, strength=2.0, scale=5.0, z0=0.0):
    rnd = random.Random(seed)
    m = window_mat("skyline%d" % seed, wall, lit, scale=scale, lit_strength=strength, frac=frac, seed=seed)
    x = x_range[0]
    while x < x_range[1]:
        w = rnd.uniform(3, 7); h = rnd.uniform(*h_range)
        box((x + w / 2, y0 + facing_y * -rnd.uniform(0, 2), z0 + h / 2), (w, depth, h), m, name="bldg")
        if rnd.random() < 0.4:  # roof/chimney
            box((x + w * 0.3, y0, z0 + h + 0.8), (0.6, 0.6, 1.6), mat("roof", wall))
        x += w + rnd.uniform(0, 0.6)


def backdrop(loc, size, top, bottom, rot=(90, 0, 0), strength=1.0):
    return plane(loc, size, gradient_mat("sky", top, bottom, strength, axis="Y"), rot=rot, name="backdrop")


# ----------------------------------------------------------------------------- LOWER CITY
def lower(variant=(), fog=0.0):
    world((0.02, 0.03, 0.05), 1.0, fog=fog, fog_color=(0.5, 0.6, 0.8))
    cob = mat("cobble", (0.06, 0.07, 0.09), rough=0.35)
    plane((0, 0, 0), (120, 60), cob, name="ground")
    wallm = window_mat("lower_facade", (0.08, 0.085, 0.1), (1.0, 0.6, 0.25), scale=4, lit_strength=1.5, frac=0.25, seed=2)
    wallm2 = window_mat("lower_facade2", (0.07, 0.075, 0.095), (0.6, 0.75, 1.0), scale=4, lit_strength=0.8, frac=0.2, seed=5)
    rnd = random.Random(4)
    for side in (1, -1):
        x = -40
        while x < 40:
            w = rnd.uniform(4, 7); h = rnd.uniform(6, 11)
            if not (side == 1 and "bakery" in variant and -3 < x + w / 2 < 3):
                box((x + w / 2, side * (5 + rnd.uniform(0, 0.6) + 3), h / 2), (w, 6, h), wallm if rnd.random() < .5 else wallm2,
                    name="facade")
            x += w + 0.1
    backdrop((0, 40, 10), (160, 40), (0.05, 0.07, 0.12), (0.2, 0.25, 0.35))
    backdrop((0, -40, 10), (160, 40), (0.05, 0.07, 0.12), (0.2, 0.25, 0.35), rot=(90, 0, 180))
    backdrop((60, 0, 10), (100, 40), (0.05, 0.07, 0.12), (0.22, 0.27, 0.38), rot=(90, 0, 90))
    backdrop((-60, 0, 10), (100, 40), (0.05, 0.07, 0.12), (0.22, 0.27, 0.38), rot=(90, 0, -90))
    # gas lamps
    post = mat("iron", (0.02, 0.02, 0.025))
    for x in range(-30, 31, 9):
        for side in (1, -1):
            px, py = x + (4.5 if side < 0 else 0), side * 4.2
            cyl((px, py, 1.6), 0.05, 3.2, post, verts=8)
            sphere((px, py, 3.3), 0.16, emit_mat("gaslamp", (0.75, 0.85, 1.0), 5.0))
    light("SUN", (0, 0, 20), (0.55, 0.65, 0.9), 0.6, rot=(55, 0, 30))
    light("AREA", (0, 0, 9), (0.5, 0.6, 0.9), 400, rot=(0, 0, 0), size=14)
    P = {}
    if "bakery" in variant:   # bakery front on the north side at x=0, window plane facing -Y at y=4.5
        bw = mat("bakery_wall", (0.12, 0.09, 0.07))
        box((0, 7.5, 4), (6, 6, 8), bw, name="bakery")
        box((0, 4.49, 1.6), (3.0, 0.02, 1.8), emit_mat("bakery_glow", (1.0, 0.62, 0.28), 2.2), name="bakery_window")
        fr = mat("wood_dark", (0.05, 0.03, 0.02))
        for dx in (-1.55, 0, 1.55):
            box((dx, 4.45, 1.6), (0.1, 0.1, 1.9), fr)
        for dz in (0.68, 2.52):
            box((0, 4.45, dz), (3.2, 0.12, 0.1), fr)
        box((0, 4.2, 0.62), (3.4, 0.6, 0.08), fr)  # sill / counter
        bread = mat("bread", (0.75, 0.45, 0.18), emit=0.2)
        for i, dx in enumerate((-1.1, -0.6, -0.1, 0.4, 0.9)):
            sphere((dx, 4.55, 1.0 + (i % 2) * 0.45), 0.13, bread, scale=(1.6, 1, 0.8))
        text("BAKERY", (0, 4.46, 2.9), 0.4, emit_mat("sign", (1, 0.7, 0.3), 2.0), rot=(90, 0, 0))
        light("AREA", (0, 3.6, 1.6), (1.0, 0.6, 0.25), 60, target=(0, 0, 1.2), size=2.5)
        P["bakery"] = (0, 4.5, 1.5)
    if "gate" in variant:     # factory gate across the street at x=-6, bars along Y
        bar = mat("rust", (0.12, 0.06, 0.03), metal=0.4)
        for y in [i * 0.35 for i in range(-14, 15)]:
            cyl((-6, y, 2.0), 0.03, 4.0, bar, verts=6)
        box((-6, 0, 4.0), (0.15, 10, 0.18), bar)
        box((-6, 0, 2.0), (0.1, 10, 0.08), bar)
        box((-18, 0, 6), (8, 30, 12), window_mat("factory", (0.06, 0.06, 0.07), (1, 0.5, 0.2), scale=3,
                                                 lit_strength=1.2, frac=0.3, seed=9), name="factory")
        P["gate"] = (-6, 0, 2)
    if "shelter" in variant:  # scrap tin lean-to against south facade at x=6
        tin = mat("tin", (0.16, 0.16, 0.17), metal=0.6, rough=0.5)
        box((6, -3.9, 1.3), (1.8, 1.6, 0.04), tin, rot=(18, 0, 0), name="tin_roof")
        cyl((5.2, -3.2, 0.6), 0.04, 1.2, post, verts=6)
        cyl((6.8, -3.2, 0.6), 0.04, 1.2, post, verts=6)
        box((6, -3.0, 0.15), (0.5, 0.4, 0.3), mat("crate", (0.2, 0.13, 0.07)))
        box((4.8, -4.3, 1.6), (0.8, 0.02, 0.9), emit_mat("warmwin", (1, 0.6, 0.25), 2.5))
        light("AREA", (4.9, -3.9, 1.6), (1, 0.6, 0.25), 25, target=(6, -3.2, 0.6), size=0.8)
        P["shelter"] = (6, -3.3, 0)
    if "market" in variant:   # stalls + awnings along both sides
        cloth = [mat("awn%d" % i, c) for i, c in enumerate(((0.15, 0.18, 0.25), (0.2, 0.12, 0.1), (0.12, 0.15, 0.12)))]
        wood = mat("wood", (0.12, 0.08, 0.05))
        for i, x in enumerate(range(-20, 21, 4)):
            for side in (1, -1):
                y = side * 3.2
                box((x, y, 0.45), (2.6, 1.0, 0.9), wood)
                box((x, y - side * 0.3, 2.3), (3.0, 1.8, 0.05), cloth[(i + side) % 3], rot=(side * 12, 0, 0))
                for k in (-1.2, 1.2):
                    cyl((x + k, y - side * 0.4, 1.1), 0.03, 2.2, wood, verts=6)
                if (i + side) % 2:
                    lantern((x, y - side * 0.9, 2.05), r=0.07, h=0.18, strength=4, light_e=6, col=AMBER)
        P["market"] = True
    if "sign" in variant:     # alley with the neon sign at x=10 north
        text("SHADOWS PURCHASED", (10, 4.2, 3.1), 0.42, emit_mat("neon", TEAL, 6.0), rot=(90, 0, 0))
        text("IMMEDIATE PAYMENT", (10, 4.2, 2.6), 0.26, emit_mat("neon2", (0.7, 0.4, 1.0), 4.0), rot=(90, 0, 0))
        light("AREA", (10, 3.6, 2.8), TEAL, 120, target=(10, 0, 0), size=3)
        light("POINT", (10, 2, 1.0), VIOLET, 60, size=1)
        P["sign"] = (10, 4.2, 2.9)
    return P


# ----------------------------------------------------------------------------- SHADOW MARKET
def market(fog=0.0):
    world((0.02, 0.015, 0.04), 1.0, fog=fog, fog_color=(0.4, 0.3, 0.7))
    plane((0, 0, 0), (40, 30), mat("mfloor", (0.05, 0.08, 0.09), rough=0.3), name="floor")
    wall = mat("mwall", (0.16, 0.14, 0.22))
    box((0, 6.2, 6), (40, 0.4, 12), mat("shadow_wall", (0.42, 0.38, 0.5)), name="shadow_wall")
    box((0, -12, 6), (40, 0.4, 12), wall)
    box((16, 0, 6), (0.4, 30, 12), wall)
    box((-16, 0, 6), (0.4, 30, 12), wall)
    iron = mat("iron", (0.03, 0.03, 0.04), metal=0.5)
    for x in range(-14, 15, 4):
        box((x, -3, 9), (0.3, 18.5, 0.5), iron, name="beam")
        for y in (6.0, -11.8):
            box((x, y, 4.5), (0.35, 0.35, 9), iron)
    for x in range(-12, 13, 6):   # skylights
        box((x, -3, 11.9), (2, 6, 0.1), emit_mat("skylight", (0.5, 0.4, 0.9), 2.0))
    # hanging gold lamps
    for x in range(-12, 13, 4):
        for y in (-8, -3, 2):
            cyl((x, y, 7.5), 0.01, 3, iron, verts=4)
            lantern((x, y, 5.9), r=0.15, h=0.3, strength=6, light_e=0, with_light=False)
    light("AREA", (0, -3, 11), (0.45, 0.35, 0.95), 1500, size=12)
    light("AREA", (-8, -6, 5), TEAL, 600, target=(0, 0, 1), size=6)
    light("SUN", (0, 0, 20), (0.5, 0.45, 0.9), 0.8, rot=(30, 0, 20))
    # extraction station: chair at origin facing +X, ring lamp
    wood = mat("chairwood", (0.15, 0.09, 0.05))
    box((0, 0, 0.45), (0.55, 0.55, 0.08), wood, name="seat")
    box((-0.27, 0, 0.95), (0.08, 0.55, 1.0), wood, name="chair_back")
    for dy in (-0.3, 0.3):
        box((0.05, dy, 0.68), (0.5, 0.06, 0.06), wood, name="chair_arm")
        for dx in (-0.22, 0.22):
            box((dx, dy * 0.85, 0.22), (0.05, 0.05, 0.45), wood)
    torus((0.1, 0, 2.6), 0.75, 0.06, emit_mat("ring", (0.75, 0.95, 1.0), 8.0), rot=(0, 0, 0))
    cyl((0.1, 0, 3.6), 0.03, 2, iron, verts=6)
    light("SPOT", (0.1, 0, 2.55), (0.75, 0.95, 1.0), 400, target=(0.1, 0, 0), spot=60, size=0.3)
    # machine with gears + jar pipe
    gm = mat("brassdark", (0.2, 0.14, 0.06), metal=0.7, rough=0.4)
    box((-1.6, 1.6, 1.3), (1.2, 1.0, 2.6), iron, name="machine")
    for i, (gx, gz, r) in enumerate(((-1.6, 2.2, 0.45), (-1.0, 1.4, 0.3), (-2.1, 0.9, 0.35))):
        cyl((gx, 1.0, gz), r, 0.08, gm, rot=(90, 0, 0), verts=12)
    # jars shelf on the shadow wall
    glass = mat("jarglass", (0.3, 0.7, 0.7), emit=0.6, alpha=0.45, rough=0.1)
    box((3, 5.8, 1.5), (6, 0.5, 0.06), wood)
    box((3, 5.8, 2.4), (6, 0.5, 0.06), wood)
    for i in range(10):
        x = 0.4 + i * 0.55
        for z in (1.72, 2.62):
            cyl((x, 5.75, z), 0.15, 0.38, glass, verts=12, name="jar")
            sphere((x, 5.75, z - 0.02), 0.08, black(), scale=(0.6, 0.6, 1.3))  # trapped shadow wisp
    # counter + ledger + coin scale
    box((4.5, -3, 0.5), (1.0, 3.0, 1.0), wood, name="counter")
    box((4.5, -2.6, 1.02), (0.5, 0.7, 0.04), mat("ledger", (0.7, 0.62, 0.45)), name="ledger")
    cyl((4.5, -3.8, 1.25), 0.02, 0.5, gm, verts=6)
    box((4.5, -3.8, 1.5), (0.04, 0.6, 0.03), gm)
    for dy in (-0.28, 0.28):
        cyl((4.5, -3.8 + dy, 1.32), 0.1, 0.02, gm, verts=12)
    # crates
    cm = mat("crate", (0.25, 0.16, 0.08))
    for i, (x, y) in enumerate(((7, 3), (7.8, 3.2), (7.3, 2.2), (-6, -5))):
        box((x, y, 0.35), (0.7, 0.7, 0.7), cm, name="crate")
    # other extraction stations further back
    for x in (-8, 8):
        for y in (-7,):
            box((x, y, 0.45), (0.55, 0.55, 0.08), wood)
            box((x - 0.27, y, 0.95), (0.08, 0.55, 1.0), wood)
            torus((x, y, 2.6), 0.6, 0.05, emit_mat("ring2", (0.6, 0.9, 1.0), 5.0))
    return {"chair": (0, 0, 0.5), "wall_y": 6.0, "counter": (4.5, -3, 1.0)}


# ----------------------------------------------------------------------------- APARTMENT
def apartment(fire=True, candle=True, warm=1.0):
    world((0.015, 0.01, 0.008), 1.0)
    plane((0, 0, 0), (5, 4), mat("floorwood", (0.18, 0.1, 0.05)), name="floor")
    plas = mat("plaster", (0.55, 0.4, 0.28))
    box((0, 2.05, 1.4), (5.2, 0.1, 2.8), mat("shadow_wall_apt", (0.62, 0.45, 0.3)), name="back_wall")
    box((-2.55, 0, 1.4), (0.1, 4.2, 2.8), plas, name="left_wall")
    box((2.55, 0.6, 1.4), (0.1, 2.9, 2.8), plas, name="right_wall")
    box((2.55, -1.6, 2.5), (0.1, 0.9, 0.6), plas)
    box((2.55, -1.95, 1.0), (0.1, 0.2, 2.0), plas)
    box((0, 0, 2.85), (5.2, 4.2, 0.1), mat("ceiling", (0.2, 0.13, 0.08)), name="ceiling")
    door = box((2.58, -1.2, 1.0), (0.06, 0.8, 2.0), mat("door", (0.2, 0.11, 0.05)), name="door")
    # window on back wall
    box((-1.5, 2.0, 1.7), (0.9, 0.05, 0.9), emit_mat("night", (0.08, 0.12, 0.25), 1.0), name="window")
    fr = mat("frame", (0.1, 0.06, 0.03))
    box((-1.5, 1.97, 1.7), (0.95, 0.05, 0.05), fr); box((-1.5, 1.97, 1.7), (0.05, 0.05, 0.95), fr)
    # table + chairs
    wood = mat("table", (0.25, 0.14, 0.06))
    box((0, 0.3, 0.72), (1.2, 0.8, 0.06), wood, name="table")
    for dx in (-0.55, 0.55):
        for dy in (-0.05, 0.65):
            box((dx, dy, 0.36), (0.05, 0.05, 0.72), wood)
    for dx in (-0.95, 0.95):
        box((dx, 0.3, 0.42), (0.4, 0.4, 0.05), wood, name="stool")
        for ex in (-0.15, 0.15):
            box((dx + ex, 0.3, 0.2), (0.04, 0.3, 0.4), wood)
    sphere((0.1, 0.35, 0.82), 0.12, mat("bread", (0.75, 0.45, 0.18), emit=0.2), scale=(1.6, 1, 0.7), name="bread")
    # bed with blankets
    box((-1.8, -1.2, 0.25), (1.2, 1.4, 0.5), mat("bed", (0.3, 0.22, 0.15)), name="bed")
    box((-1.8, -1.1, 0.55), (1.15, 1.3, 0.12), mat("blanket", (0.35, 0.18, 0.12)), name="blanket")
    P = {}
    if candle:
        cyl((0.35, 0.5, 0.85), 0.03, 0.2, mat("wax", (0.9, 0.85, 0.7), emit=0.3), name="candle")
        sphere((0.35, 0.5, 0.99), 0.025, emit_mat("flame", (1, 0.7, 0.3), 20), scale=(1, 1, 1.8), name="flame")
        light("POINT", (0.35, 0.45, 1.05), (1.0, 0.6, 0.28), 60 * warm, size=0.05)
        P["candle"] = (0.35, 0.5, 1.0)
    if fire:
        box((-2.4, 1.0, 0.5), (0.3, 1.0, 1.0), mat("hearth", (0.08, 0.06, 0.05)))
        box((-2.25, 1.0, 0.25), (0.1, 0.6, 0.15), emit_mat("embers", (1, 0.3, 0.05), 6), name="embers")
        light("POINT", (-2.0, 1.0, 0.4), (1, 0.35, 0.1), 25, size=0.3)
    light("AREA", (0, -1.5, 2.6), (1.0, 0.65, 0.35), 25 * warm, target=(0, 0.5, 0.5), size=2.0)
    light("AREA", (-1.5, 1.6, 1.7), (0.3, 0.4, 0.8), 8, target=(0, 0, 0.8), size=0.8)
    return P


# ----------------------------------------------------------------------------- UPPER CITY
def upper(dark=False, lanterns=True):
    world((0.008, 0.006, 0.004), 1.0)
    plane((0, 0, 0), (120, 60), mat("stone_gold", (0.16, 0.11, 0.06), rough=0.3), name="ground")
    lit = (1.0, 0.7, 0.3) if not dark else (0.2, 0.12, 0.06)
    fac = window_mat("upper_facade", (0.2, 0.13, 0.06), lit, scale=4, lit_strength=3.0 if not dark else 0.3,
                     frac=0.55, seed=3)
    fac2 = window_mat("upper_facade2", (0.06, 0.12, 0.08), lit, scale=4, lit_strength=2.5 if not dark else 0.3,
                      frac=0.5, seed=8)
    rnd = random.Random(11)
    for side in (1, -1):
        x = -40
        while x < 40:
            w = rnd.uniform(4, 7); h = rnd.uniform(9, 14)
            if not (side == 1 and -2 < x + w / 2 < 4):
                box((x + w / 2, side * 9, h / 2), (w, 6, h), fac if rnd.random() < .6 else fac2, name="facade")
                box((x + w / 2, side * 5.9, h), (w, 0.4, 0.3), mat("cornice", (0.5, 0.35, 0.12), metal=0.5))
            x += w + 0.1
    backdrop((0, 45, 15), (160, 40), (0.01, 0.01, 0.02), (0.25, 0.15, 0.05))
    backdrop((0, -45, 15), (160, 40), (0.01, 0.01, 0.02), (0.25, 0.15, 0.05), rot=(90, 0, 180))
    backdrop((60, 0, 15), (100, 40), (0.01, 0.01, 0.02), (0.3, 0.18, 0.06), rot=(90, 0, 90))
    backdrop((-60, 0, 15), (100, 40), (0.01, 0.01, 0.02), (0.3, 0.18, 0.06), rot=(90, 0, -90))
    # restaurant: building with a big warm window facing -Y at y=5.9, interior box with diners
    rw = mat("rest_wall", (0.1, 0.06, 0.03))
    box((1, 9.5, 7), (6, 7, 14), rw, name="restaurant")
    win_e = 0.15 if dark else 0.55
    box((1, 6.05, 1.8), (4.6, 0.3, 2.4), emit_mat("rest_interior", (1.0, 0.5, 0.15), win_e * 0.7), name="rest_window")
    gl = mat("glass", (0.9, 0.75, 0.5), alpha=0.15, rough=0.05)
    box((1, 5.6, 1.8), (4.6, 0.02, 2.4), gl)
    fr = mat("goldframe", (0.6, 0.4, 0.1), metal=0.8, rough=0.3)
    for dx in (-1.3, 1, 3.3):
        box((dx, 5.83, 1.8), (0.1, 0.1, 2.5), fr)
    box((1, 5.83, 3.05), (4.8, 0.12, 0.12), fr); box((1, 5.83, 0.55), (4.8, 0.12, 0.12), fr)
    dm = mat("diner", (0.08, 0.05, 0.03))
    for i, dx in enumerate((-0.6, 0.3, 1.6, 2.5)):
        figure((dx, 5.78, 0.55), 1.6, dm)
    text("LUMIERE", (1, 5.82, 3.5), 0.5, emit_mat("rest_sign", (1, 0.8, 0.4), 4.0 if not dark else 0.3), rot=(90, 0, 0))
    box((1, 5.4, 3.3), (5, 1.0, 0.05), mat("awning", (0.35, 0.05, 0.05)), rot=(-15, 0, 0))
    door = box((4.3, 5.9, 1.2), (0.9, 0.1, 2.4), mat("rdoor", (0.3, 0.15, 0.05)), name="rest_door")
    # balcony rail above
    for x in [i * 0.25 - 1.5 for i in range(21)]:
        cyl((1 + x, 5.6, 4.5), 0.015, 0.8, fr, verts=6)
    box((1, 5.6, 4.9), (5.2, 0.06, 0.06), fr)
    box((1, 5.75, 4.1), (5.2, 0.5, 0.05), rw)
    P = {"lanterns": []}
    if lanterns:
        brk = mat("bracket", (0.05, 0.04, 0.03), metal=0.5)
        for x in range(-24, 25, 6):
            for side in (1, -1):
                if side == 1 and x == 0:
                    continue
                y = side * 5.3
                box((x, y + side * 0.3, 3.05), (0.04, 0.7, 0.04), brk)
                lantern((x, y, 2.75), r=0.13, h=0.34, strength=6 if not dark else 0.05, light_e=20 if not dark else 0,
                        col=GOLDL)
                P["lanterns"].append((x, y, 2.75))
        # hero lantern on the restaurant facade, bigger, glass shell
        box((-1.6, 5.6, 3.0), (0.05, 0.6, 0.05), brk)
        hero = cyl((-1.6, 5.3, 2.55), 0.22, 0.6, emit_mat("hero_glow", GOLDL, 3.0 if not dark else 0.02), verts=16,
                   name="hero_lantern")
        cyl((-1.6, 5.3, 2.9), 0.26, 0.06, brk, verts=16); cyl((-1.6, 5.3, 2.22), 0.26, 0.06, brk, verts=16)
        if not dark:
            light("POINT", (-1.6, 4.9, 2.55), GOLDL, 15, size=0.15)
        P["hero"] = (-1.6, 5.3, 2.55)
    # string lights / banners across the street
    for x in range(-20, 21, 8):
        for i in range(12):
            y = -5.5 + i
            z = 5.5 - 0.6 * math.cos((y / 5.5) * math.pi / 2)
            sphere((x, y, z), 0.05, emit_mat("bulb", (1, 0.8, 0.4), 6 if not dark else 0.1))
        box((x + 4, 0, 6), (0.02, 1.2, 1.8), mat("banner", (0.4, 0.06, 0.05)))
    light("AREA", (0, 0, 10), (1.0, 0.7, 0.35), 900 if not dark else 80, size=18)
    light("SUN", (0, 0, 20), (1.0, 0.75, 0.4), 0.5 if not dark else 0.05, rot=(50, 0, 140))
    # crates by the hero lantern
    cm = mat("crate", (0.3, 0.19, 0.09))
    P["crates"] = [box((-1.2, 4.6, 0.35), (0.7, 0.7, 0.7), cm, name="crate_lumiere"),
                   box((-1.25, 4.62, 1.05), (0.7, 0.7, 0.7), cm, rot=(0, 0, 8), name="crate_lumiere2")]
    t = text("LUMIERE", (-1.2, 4.24, 0.4), 0.13, mat("stamp", (0.05, 0.02, 0.01)), rot=(90, 0, 0))
    t.parent = P["crates"][0]; t.matrix_parent_inverse = P["crates"][0].matrix_world.inverted()
    return P


# ----------------------------------------------------------------------------- BRIDGE
def bridge():
    world((0.02, 0.015, 0.01), 1.0)
    stone = mat("bridge_stone", (0.08, 0.07, 0.06))
    box((0, 0, -0.25), (40, 4, 0.5), stone, name="deck")
    for side in (1, -1):
        box((0, side * 2, 0.5), (40, 0.15, 0.08), stone)
        for x in range(-20, 21):
            box((x, side * 2, 0.25), (0.12, 0.12, 0.5), stone)
    for x in (-12, 0, 12):
        box((x, 0, -4), (2, 4, 7.5), stone)
    plane((0, 0, -7), (300, 300), mat("river", (0.02, 0.025, 0.04), rough=0.1), name="river")
    backdrop((0, 70, 10), (300, 60), (0.12, 0.06, 0.02), (1.0, 0.6, 0.2), strength=1.6)
    skyline(55, x_range=(-120, 120), h_range=(10, 30), wall=(0.08, 0.05, 0.02), lit=(1, 0.75, 0.3), depth=6, seed=21,
            frac=0.5, strength=3.0, z0=-7)
    backdrop((0, -70, 10), (300, 60), (0.02, 0.03, 0.05), (0.1, 0.12, 0.18), rot=(90, 0, 180))
    light("SUN", (0, 0, 20), (1, 0.7, 0.35), 1.2, rot=(-60, 0, 0))
    light("AREA", (0, -5, 6), (0.4, 0.45, 0.7), 300, target=(0, 0, 0), size=8)
    # delivery cart
    wood = mat("cartwood", (0.2, 0.12, 0.06))
    cart = box((0, 0, 0.75), (1.8, 1.1, 0.7), wood, name="cart")
    for dx in (-0.6, 0.6):
        for dy in (-0.6, 0.6):
            w = cyl((dx, dy, 0.4), 0.4, 0.08, mat("wheel", (0.05, 0.03, 0.02)), rot=(90, 0, 0), verts=12)
            w.parent = cart; w.matrix_parent_inverse = cart.matrix_world.inverted()
    tarp = box((0, 0, 1.2), (1.8, 1.1, 0.2), mat("tarp", (0.2, 0.18, 0.15)), name="tarp")
    tarp.parent = cart; tarp.matrix_parent_inverse = cart.matrix_world.inverted()
    return {"cart": cart}


# ----------------------------------------------------------------------------- MATTE AERIAL CITY
def matte_city(dark_upper=0.0, seed=1):
    """river along X at y=0; Upper City (gold) y>0, Lower City (charcoal) y<0. dark_upper: 0..1 fraction of
    Upper City (from x=+60 down to -60) already gone dark."""
    world((0.01, 0.012, 0.02), 1.0)
    plane((0, 0, -0.05), (400, 400), mat("land", (0.03, 0.03, 0.035)), name="land")
    plane((0, 0, 0.02), (400, 10), mat("river", (0.03, 0.05, 0.08), rough=0.05, emit=0.3, emit_color=(0.1, 0.15, 0.3)),
          name="river")
    gold = window_mat("gold_city", (0.22, 0.14, 0.05), (1, 0.7, 0.3), scale=3, lit_strength=4, frac=0.6, seed=3)
    darkm = window_mat("dark_city", (0.03, 0.025, 0.02), (0.3, 0.2, 0.1), scale=3, lit_strength=0.1, frac=0.2, seed=3)
    low = window_mat("low_city", (0.05, 0.055, 0.07), (0.55, 0.65, 0.9), scale=3, lit_strength=2.0, frac=0.3, seed=4)
    rnd = random.Random(seed)
    for gx in range(-70, 71, 6):
        for gy in range(-70, 71, 6):
            if abs(gy) < 7:
                continue
            if rnd.random() < 0.15:
                continue
            up = gy > 0
            h = rnd.uniform(4, 14 if up else 7)
            m = gold if up else low
            if up and dark_upper > 0 and gx > 70 - 140 * dark_upper:
                m = darkm
            box((gx + rnd.uniform(-1, 1), gy + rnd.uniform(-1, 1), h / 2), (rnd.uniform(3, 5), rnd.uniform(3, 5), h), m,
                name="city")
    # boulevard lights
    for gx in range(-70, 71, 3):
        if not (dark_upper > 0 and gx > 70 - 140 * dark_upper):
            sphere((gx, 21, 0.3), 0.35, emit_mat("blvd", (1, 0.75, 0.35), 8))
    for gx in range(-70, 71, 4):
        sphere((gx, -21, 0.3), 0.25, emit_mat("lowlamp", (0.6, 0.75, 1.0), 3))
    backdrop((0, 150, 30), (500, 120), (0.02, 0.03, 0.08), (0.35, 0.22, 0.12))
    backdrop((0, -150, 30), (500, 120), (0.02, 0.03, 0.08), (0.12, 0.14, 0.2), rot=(90, 0, 180))
    backdrop((150, 0, 30), (500, 120), (0.02, 0.03, 0.08), (0.25, 0.18, 0.12), rot=(90, 0, 90))
    backdrop((-150, 0, 30), (500, 120), (0.02, 0.03, 0.08), (0.25, 0.18, 0.12), rot=(90, 0, -90))
    light("SUN", (0, 0, 50), (0.5, 0.6, 0.9), 0.4, rot=(40, 0, 20))
    light("AREA", (0, 25, 30), (1, 0.7, 0.35), 20000 * (1 - 0.8 * dark_upper), size=80)
    return {}
