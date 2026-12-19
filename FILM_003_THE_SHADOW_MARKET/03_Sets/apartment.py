"""VEYR - THE SHADOW MARKET : Mara & Elias's apartment (shots 250-280, 500-550).
blender -b -P 03_Sets/apartment.py -- [--norender] [--only 250,550]
Writes 03_Sets/apartment.blend (cameras CAM_<id>) + review/sets_final/apartment_<id>.png.

Room 5 x 4 x 2.6 m, +Y = back wall with the rain window (gold Upper City glowing far above).
Left wall x=-2.5 = the candlelit "shadow wall".  Door in the front wall (x=-1.3, y=-2) onto a dark stairwell.
Candle on the table between the people and the shadow wall; warm candle vs cold window."""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from setlib import *
from interior_lib import *

R = math.radians
FILM = os.path.dirname(HERE)
OUT = os.path.join(FILM, "review", "sets_final")
CANDLE = (1.0, 0.5, 0.18)
MOON = (0.45, 0.62, 1.0)
GOLD = (1.0, 0.62, 0.22)


def build():
    sc = reset(samples=32)
    world((0.01, 0.014, 0.025), fog=0.015, fog_color=(0.8, 0.7, 0.6), aniso=0.4)
    rnd = random.Random(5)
    floor = texmat("AP_Floor", "wood_planks_grey", 0.9, (0.42, 0.32, 0.24), bump=0.4)
    plaster = texmat("AP_Plaster", "plastered_wall_04", 0.5, (0.62, 0.52, 0.42), bump=0.5)
    brick = texmat("AP_Brick", "red_brick_03", 1.2, (0.5, 0.33, 0.27), bump=0.6)
    wood = texmat("AP_Wood", "wood_table_001", 0.8, (0.5, 0.34, 0.22))
    wood_old = texmat("AP_WoodOld", "wood_planks_grey", 1.2, (0.35, 0.27, 0.2))
    rustm = texmat("AP_Rust", "rusty_metal_02", 1.5, (0.5, 0.38, 0.32))
    iron = mat("AP_Iron", (0.05, 0.05, 0.055), rough=0.5, metal=1)
    ink = mat("ShadowInk", (0, 0, 0), rough=1)
    blanket1 = mat("AP_Blanket1", (0.32, 0.12, 0.08), rough=1)
    blanket2 = mat("AP_Blanket2", (0.22, 0.22, 0.25), rough=1)
    linen = mat("AP_Linen", (0.55, 0.5, 0.42), rough=0.95)

    # ------------------------------------------------ shell
    plane("AP_FloorP", (0, 0, 0), (5, 4), floor)
    wall_back = box("AP_WallBack", (0, 2.07, 1.3), (5.2, 0.14, 2.6), plaster)
    box("AP_WallL", (-2.57, 0, 1.3), (0.14, 4.2, 2.6), plaster)
    box("AP_WallR", (2.57, 0, 1.3), (0.14, 4.2, 2.6), plaster)
    box("AP_WallFrontA", (-2.15, -2.07, 1.3), (0.8, 0.14, 2.6), plaster)
    box("AP_WallFrontB", (0.8, -2.07, 1.3), (3.3, 0.14, 2.6), plaster)
    box("AP_WallFrontTop", (-1.3, -2.07, 2.3), (0.9, 0.14, 0.6), plaster)
    box("AP_Ceiling", (0, 0, 2.62), (5.2, 4.2, 0.08), wood_old)
    for k in range(6):
        box(f"AP_Joist{k}", (-2.2 + k * 0.88, 0, 2.52), (0.12, 4.2, 0.14), wood)
    for nm, loc, sz in (("SkB", (0, 1.98, 0.06), (5, 0.03, 0.12)), ("SkL", (-2.48, 0, 0.06), (0.03, 4, 0.12)), ("SkR", (2.48, 0, 0.06), (0.03, 4, 0.12))):
        box("AP_" + nm, loc, sz, wood)
    # peeling plaster: exposed brick + curling flakes + damp stains
    stain = mat("AP_Stain", (0.12, 0.1, 0.07), rough=1, alpha=0.55)
    for k, (wall, a, b, w, h) in enumerate([("L", -1.4, 1.95, 0.7, 0.5), ("L", 1.3, 0.6, 0.5, 0.35), ("B", -1.6, 1.6, 0.8, 0.5),
                                              ("B", 2.0, 0.5, 0.45, 0.6), ("R", 0.3, 1.9, 0.9, 0.45), ("R", -0.6, 0.4, 0.4, 0.3)]):
        if wall == "L": loc, size = (-2.495, a, b), (0.01, w, h)
        elif wall == "R": loc, size = (2.495, a, b), (0.01, w, h)
        else: loc, size = (a, 1.995, b), (w, 0.01, h)
        box(f"AP_BrickPatch{k}", loc, size, brick)
        for f in range(6):
            fx, fz = rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6)
            if wall == "B":
                plane(f"AP_Flake{k}{f}", (a + fx * w, 1.975, b + fz * h), (0.12, 0.08), plaster, rot=(R(90 - rnd.uniform(10, 40)), 0, 0))
            else:
                sx = 1 if wall == "L" else -1
                plane(f"AP_Flake{k}{f}", (-2.475 * sx, a + fx * w, b + fz * h), (0.08, 0.12), plaster, rot=(0, R(90 - sx * rnd.uniform(10, 40)), 0))
    box("AP_DampCeil", (0.6, 1.3, 2.575), (0.9, 0.7, 0.005), stain)
    box("AP_DampWall", (0.6, 1.995, 1.9), (0.5, 0.005, 1.2), stain)

    # ------------------------------------------------ window, rain, Upper City far above
    wx, wz = 0.9, 1.55
    hole = box("AP_WinHole", (wx, 2.07, wz), (1.0, 0.4, 1.1))
    hole.hide_render = True; hole.hide_viewport = True
    md = wall_back.modifiers.new("win", "BOOLEAN"); md.object = hole
    for k, (x, z, sx, sz) in enumerate(((wx - 0.53, wz, 0.08, 1.22), (wx + 0.53, wz, 0.08, 1.22), (wx, wz + 0.58, 1.14, 0.08))):
        box(f"AP_WinFrame{k}", (x, 2.0, z), (sx, 0.18, sz), wood)
    for dx in (-0.25, 0.25):
        box(f"AP_WinBarV{dx}", (wx + dx, 2.04, wz), (0.035, 0.05, 1.1), wood)
    box("AP_WinBarH", (wx, 2.04, wz + 0.1), (1.0, 0.05, 0.035), wood)
    box("AP_Sill", (wx, 1.9, wz - 0.58), (1.3, 0.3, 0.06), wood)
    box("AP_WinGlass", (wx, 2.06, wz), (1.0, 0.01, 1.1), mat("AP_WinGlass", (0.5, 0.6, 0.8), rough=0.08, alpha=0.12))
    dropm = mat("AP_Drop", (0.8, 0.85, 1.0), rough=0.02, alpha=0.5, emit=0.6, emit_color=MOON)
    for d in range(120):
        sphere(f"AP_Drop{d}", (wx + rnd.uniform(-0.48, 0.48), 2.05, wz + rnd.uniform(-0.53, 0.53)), rnd.uniform(0.004, 0.011), dropm, (1, 0.4, 1.6))
    box("AP_CrackTape", (wx - 0.3, 2.05, wz + 0.3), (0.25, 0.005, 0.03), mat("tape", (0.6, 0.55, 0.4)), rot=(0, R(35), 0))
    box("AP_OutTenement", (wx - 6, 9, 3), (8, 1, 14), window_mat("AP_OutWin", (0.05, 0.06, 0.08), (1.0, 0.55, 0.2), density=0.15, emit=3))
    plane("AP_Sky", (wx, 80, 25), (220, 120), backdrop_mat("AP_SkyM", (0.02, 0.04, 0.09), (0.12, 0.16, 0.26), 1.0, 0.3, 0.3), rot=(R(90), 0, 0))
    box("AP_Cliff", (wx, 60, 12), (140, 4, 34), texmat("AP_CliffM", "cliff_side", 0.05, (0.08, 0.08, 0.12)))
    up = window_mat("AP_UpperWin", (0.12, 0.08, 0.04), GOLD, density=0.6, scale=(0.9, 0.7), emit=14)
    silhouette_skyline("AP_Upper", wx - 50, wx + 50, 56, 29, 6, 22, up, count=40, depth=2, seed=3)
    for k in range(6):
        sphere(f"AP_UpperGlow{k}", (wx - 30 + k * 12, 57, 31), 6, mat(f"upglow{k}", GOLD, emit=3, alpha=0.25), (2.5, 0.3, 0.6))
    rain((wx, 5.5, 3), (8, 6, 10), count=2500, length=0.4, m=mat("AP_Rain", (0.7, 0.8, 1.0), emit=1.5, alpha=0.5))
    light("AP_Moon", "AREA", (wx, 3.2, 2.4), 150, MOON, 1.2, target=(-0.6, -0.3, 0.3))
    light("AP_WinSky", "AREA", (wx, 2.4, wz), 40, MOON, 1.0, target=(wx, -1, wz))

    # ------------------------------------------------ table, candle, bread
    tx, ty = 0.0, 0.3
    box("AP_Table", (tx, ty, 0.74), (1.1, 0.7, 0.05), wood, bevel=0.01)
    for px, py in ((-0.48, -0.3), (0.48, -0.3), (-0.48, 0.3), (0.48, 0.3)):
        box(f"AP_TableLeg{px}{py}", (tx + px, ty + py, 0.36), (0.05, 0.05, 0.72), wood)
    box("AP_TableShim", (tx + 0.48, ty - 0.3, 0.01), (0.07, 0.07, 0.02), mat("folded_paper", (0.6, 0.55, 0.45)))
    cx_, cy_ = tx + 0.15, ty + 0.05
    cyl("AP_CandleDish", (cx_, cy_, 0.775), 0.06, 0.012, iron, verts=16)
    cyl("AP_Candle", (cx_, cy_, 0.84), 0.022, 0.12, mat("AP_Wax", (0.92, 0.85, 0.7), rough=0.5, emit=0.3, emit_color=CANDLE), verts=12)
    for d in range(4):
        sphere(f"AP_WaxDrip{d}", (cx_ + 0.022 * math.cos(d * 1.6), cy_ + 0.022 * math.sin(d * 1.6), 0.8 + d * 0.01), 0.008, mat("wax2", (0.9, 0.82, 0.65)), (1, 1, 2.2))
    sphere("AP_Flame", (cx_, cy_, 0.925), 0.012, mat("AP_FlameM", (1, 0.65, 0.25), emit=80), (1, 1, 2.6))
    light("AP_CandleKey", "POINT", (cx_, cy_, 0.95), 60, CANDLE, 0.01)
    light("AP_CandleBounce", "AREA", (tx, ty, 2.3), 10, CANDLE, 1.5)
    bread = mat("AP_Bread", (0.55, 0.32, 0.12), rough=0.8)
    box("AP_Board", (tx - 0.25, ty, 0.775), (0.35, 0.22, 0.02), wood)
    sphere("AP_Loaf", (tx - 0.28, ty, 0.82), 0.09, bread, (1.4, 0.8, 0.55))
    for k in range(3):
        cyl(f"AP_Slice{k}", (tx - 0.08 + k * 0.03, ty - 0.05, 0.8), 0.045, 0.012, mat("crumb", (0.78, 0.65, 0.42)), rot=(R(80), 0, R(10)), verts=12)
    box("AP_Knife", (tx - 0.2, ty - 0.14, 0.79), (0.18, 0.018, 0.004), mat("knife", (0.5, 0.5, 0.52), rough=0.3, metal=1), rot=(0, 0, 0.3))
    for k in range(2):
        cyl(f"AP_Cup{k}", (tx + 0.35 - k * 0.6, ty + 0.2, 0.81), 0.035, 0.08, rustm, verts=12)
        cyl(f"AP_Plate{k}", (tx + 0.3 - k * 0.65, ty - 0.12, 0.775), 0.1, 0.01, mat("tinplate", (0.4, 0.4, 0.42), rough=0.4, metal=0.8), verts=20)
    box("AP_Stool", (tx - 0.3, ty - 0.6, 0.45), (0.35, 0.35, 0.04), wood)
    for px, py in ((-0.13, -0.13), (0.13, -0.13), (-0.13, 0.13), (0.13, 0.13)):
        box(f"AP_StoolLeg{px}{py}", (tx - 0.3 + px, ty - 0.6 + py, 0.22), (0.035, 0.035, 0.44), wood)
    box("AP_CrateSeat", (tx + 0.5, ty - 0.55, 0.22), (0.45, 0.4, 0.44), wood_old)

    # ------------------------------------------------ bed on floor, two thin blankets
    bx, by = -1.65, 1.15
    box("AP_Pallet", (bx, by, 0.06), (1.0, 1.8, 0.12), wood_old)
    box("AP_Mattress", (bx, by, 0.17), (0.92, 1.75, 0.1), linen, bevel=0.04)
    sphere("AP_Body", (bx, by - 0.1, 0.27), 0.25, blanket2, (1.2, 2.6, 0.4))   # Mara curled under (270)
    b1 = box("AP_BlanketA", (bx + 0.03, by - 0.25, 0.3), (0.98, 1.2, 0.03), blanket1, bevel=0.012)
    b2 = box("AP_BlanketB", (bx - 0.05, by - 0.1, 0.34), (0.85, 1.0, 0.03), blanket2, bevel=0.012, rot=(0, 0, 0.06))
    for b in (b1, b2):
        sd = b.modifiers.new("sub", "SUBSURF"); sd.levels = 3; sd.render_levels = 3
        d = b.modifiers.new("disp", "DISPLACE"); t_ = bpy.data.textures.new(b.name + "n", "CLOUDS"); t_.noise_scale = 0.25
        d.texture = t_; d.strength = 0.08
    sphere("AP_Pillow", (bx, by + 0.7, 0.28), 0.2, linen, (1.6, 0.8, 0.45))
    sphere("AP_MaraHead", (bx + 0.05, by + 0.55, 0.36), 0.1, mat("AP_Hair", (0.06, 0.04, 0.03), rough=0.8))

    # ------------------------------------------------ leak, stove/embers, dressing
    for d in range(3):
        sphere(f"AP_Drip{d}", (0.6, 1.3, 2.5 - d * 0.55), 0.012, mat("drip", (0.7, 0.8, 1.0), rough=0.02, alpha=0.6, emit=0.5, emit_color=MOON), (1, 1, 1.8))
    cyl("AP_Tin", (0.6, 1.3, 0.08), 0.13, 0.16, rustm, verts=20)
    cyl("AP_TinWater", (0.6, 1.3, 0.13), 0.12, 0.01, mat("water", (0.02, 0.03, 0.05), rough=0.02), verts=20)
    sx, sy = 2.1, -1.2
    box("AP_Stove", (sx, sy, 0.35), (0.6, 0.5, 0.7), iron, bevel=0.03)
    box("AP_StoveMouth", (sx - 0.31, sy, 0.3), (0.02, 0.3, 0.2), mat("embers", (1, 0.3, 0.05), emit=8))
    cyl("AP_Flue", (sx + 0.1, sy, 1.6), 0.07, 1.9, iron, verts=10)
    light("AP_EmberGlow", "AREA", (sx - 0.4, sy, 0.3), 8, (1, 0.3, 0.05), 0.3, rot=(0, R(-90), 0))
    for e in range(12):
        sphere(f"AP_Ember{e}", (sx - 0.36 + rnd.uniform(-0.05, 0.05), sy + rnd.uniform(-0.12, 0.12), 0.22 + rnd.uniform(0, 0.05)), 0.012, mat("ember", (1, 0.35, 0.05), emit=15))
    cyl("AP_Pot", (sx, sy, 0.78), 0.12, 0.14, iron, verts=16)
    box("AP_Shelf", (-0.9, 1.88, 1.75), (1.1, 0.22, 0.03), wood)
    for i in range(5):
        cyl(f"AP_ShelfJar{i}", (-1.35 + i * 0.22, 1.88, 1.83), 0.045 + 0.01 * (i % 2), 0.13 + 0.04 * (i % 3), mat(f"apj{i}", (0.25 + 0.05 * i, 0.22, 0.18), rough=0.5), verts=10)
    for k in range(3):
        cyl(f"AP_Hook{k}", (2.47, 0.4 + k * 0.3, 1.7), 0.01, 0.1, iron, rot=(0, R(90), 0), verts=6)
    box("AP_Coat", (2.43, 0.4, 1.25), (0.08, 0.35, 0.9), mat("AP_CoatM", (0.15, 0.13, 0.14), rough=1), bevel=0.04)
    box("AP_Scarf", (2.42, 0.72, 1.4), (0.05, 0.12, 0.6), mat("AP_ScarfM", (0.75, 0.22, 0.05), rough=0.9))
    cyl("AP_Line", (0.4, -0.2, 2.25), 0.004, 4.9, mat("string", (0.5, 0.45, 0.35)), rot=(0, R(90), R(8)), verts=4)
    for k in range(4):
        box(f"AP_Laundry{k}", (1.0 + k * 0.32, -0.12 + k * 0.045, 2.0), (0.26, 0.01, 0.45 - 0.05 * k),
            mat(f"laundry{k}", [(0.5, 0.45, 0.38), (0.3, 0.32, 0.38), (0.45, 0.2, 0.14), (0.55, 0.52, 0.45)][k], rough=1))
    tin = mat("AP_ToyTin", (0.55, 0.55, 0.5), rough=0.4, metal=0.8)
    for k in range(3):
        sphere(f"AP_Toy{k}", (wx - 0.4 + k * 0.25, 1.88, wz - 0.53), 0.03, tin, (1.6, 0.8, 0.8))
        box(f"AP_ToyWing{k}", (wx - 0.4 + k * 0.25, 1.88, wz - 0.5), (0.08, 0.02, 0.004), tin, rot=(0, R(15), 0))
    box("AP_Bucket", (-2.2, -1.5, 0.15), (0.25, 0.25, 0.3), rustm)
    for k in range(6):
        plane(f"AP_Rag{k}", (rnd.uniform(-2.2, 1.6), rnd.uniform(-1.8, 1.8), 0.004 + k * 0.001), (rnd.uniform(0.2, 0.4), rnd.uniform(0.15, 0.3)),
              mat(f"rag{k}", (0.35, 0.3, 0.25), rough=1), rot=(0, 0, rnd.uniform(0, 3)))
    # door (ajar, swung into the stairwell) + stairwell
    door = box("AP_Door", (-1.72, -2.45, 1.0), (0.05, 0.85, 1.98), wood_old)
    door.rotation_euler.z = R(-15)
    for k, x in enumerate((-1.76, -0.84)):
        box(f"AP_DoorJamb{k}", (x, -2.07, 1.0), (0.07, 0.18, 2.0), wood)
    box("AP_DoorHead", (-1.3, -2.07, 2.02), (1.0, 0.18, 0.07), wood)
    box("AP_StairFloor", (-1.3, -3.2, -0.02), (2.0, 2.2, 0.04), wood_old)
    box("AP_StairWallL", (-2.3, -3.2, 1.3), (0.1, 2.2, 2.6), plaster); box("AP_StairWallR", (-0.3, -3.2, 1.3), (0.1, 2.2, 2.6), plaster)
    for s in range(6):
        box(f"AP_StairStep{s}", (-1.8, -3.0 - s * 0.25, -0.1 - s * 0.18), (0.9, 0.28, 0.18), wood_old)
    box("AP_StairBack", (-1.3, -4.3, 1.0), (2.0, 0.1, 3.2), plaster)
    light("AP_StairCold", "POINT", (-1.0, -3.9, 2.2), 6, MOON, 0.2)

    # ------------------------------------------------ stand-ins + 2D shadows (per-shot)
    rust_scarf = mat("AP_EliasScarf", (0.75, 0.22, 0.05), rough=0.9)
    mara_cl = mat("AP_MaraCoat", (0.2, 0.16, 0.16), rough=0.9)
    skin = mat("AP_Skin", (0.62, 0.42, 0.32), rough=0.6)
    elias_tab = figure("S_EliasTable", (tx - 0.3, ty - 0.55, 0.05), 1.15, shawl=rust_scarf, skin=skin)
    mara_tab = figure("S_MaraTable", (tx + 0.4, ty + 0.75, 0), 1.68, cloth=mara_cl, skin=skin, rot_z=R(200), hunch=R(-8))
    elias_door = figure("S_EliasDoor", (-1.3, -2.35, 0), 1.15, shawl=rust_scarf, skin=skin)
    mara_door = figure("S_MaraDoor", (-1.05, -0.9, 0), 1.68, cloth=mara_cl, skin=skin, rot_z=R(160))
    wall_rot = (R(90), 0, R(-90))
    sh_elias = shadow_cutout("SH_EliasWall", (-2.485, 0.55, 0.55), 1.55, ink, rot=wall_rot)
    sh_mara_floor = shadow_cutout("SH_MaraUnderDoor", (-1.3, -1.6, 0.003), 1.8, ink, rot=(0, 0, R(180)), stretch=1.6)
    sh_embrace = shadow_cutout("SH_Embrace", (-2.485, -0.2, 0.45), 2.1, ink, rot=wall_rot, pose="embrace")
    light("AP_WallWash", "SPOT", (0.4, 0.2, 1.0), 120, CANDLE, 0.05, spot=70, target=(-2.5, 0.2, 1.1))
    particles_scatter((0, 0.2, 1.3), (4.6, 3.6, 2.4), 250, mat("AP_Dust", (1, 0.8, 0.6), emit=1.0), 0.002)

    cams = {
        "250": add_cam("CAM_250", (0.55, 0.0, 1.05), (-2.45, 0.5, 1.05), 50, 2.0, 3.0),
        "260": add_cam("CAM_260", (-1.3, -2.6, 2.15), (0.3, 1.0, 0.55), 24),
        "270": add_cam("CAM_270", (-1.0, 0.1, 1.2), (-1.62, 1.6, 0.38), 85, 2.0, 1.8),
        "280": add_cam("CAM_280", (-0.05, -0.05, 1.25), (-0.3, -0.25, 0.95), 50, 2.0, 0.42),
        "500": add_cam("CAM_500", (1.75, -1.0, 0.45), (-1.6, -1.2, 0.5), 50, 2.8, 3.4),
        "510": add_cam("CAM_510", (-0.75, -0.45, 1.75), (-1.3, -2.3, 1.05), 35, 2.8, 1.95),
        "520": add_cam("CAM_520", (-0.95, -0.4, 1.2), (-1.3, -2.35, 1.0), 85, 2.0, 2.0),
        "530": add_cam("CAM_530", (-1.25, -1.75, 1.45), (-1.05, -0.9, 1.5), 85, 2.0, 0.85),
        "540": add_cam("CAM_540", (-0.75, -1.35, 1.35), (-1.2, -1.75, 0.85), 50, 2.0, 0.65),
        "550": add_cam("CAM_550", (0.6, -0.5, 1.15), (-2.45, -0.1, 1.15), 50, 2.8, 3.1),
    }
    def grp(*roots):
        out = []
        for r in roots: out += [r, *r.children]
        return out
    show = {"250": [sh_elias] + grp(elias_tab), "260": grp(elias_tab, mara_tab) + [sh_elias], "280": grp(elias_tab),
            "500": [sh_mara_floor], "510": grp(elias_door, mara_door), "520": grp(elias_door), "530": grp(mara_door),
            "540": grp(elias_door, mara_door), "550": [sh_embrace]}
    sc.camera = cams["260"]
    return sc, cams, show


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    only = argv[argv.index("--only") + 1].split(",") if "--only" in argv else None
    sc, cams, show = build()
    save(os.path.join(HERE, "apartment.blend"))
    if "--norender" not in argv:
        os.makedirs(OUT, exist_ok=True)
        render_shots(cams, OUT, "apartment", only, show)
