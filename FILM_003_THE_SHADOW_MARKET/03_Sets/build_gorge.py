"""VEYR city — LOCKED gorge layout (01_Preproduction/CITY_DESIGN.txt, concept/city_LOCKED_gorge.png). Dusk.
Upper City on top of BOTH cliffs of a deep river gorge, joined by a high iron bridge with a gold train; Lower City fills the
gorge floor (tenements, factories, chimneys, smoke, river); cable/freight lifts down the cliff faces.
    blender -b -P 03_Sets/build_gorge.py -- [--draft]
Writes 03_Sets/city_gorge.blend (camera CAM_020) and review/sets_final/city_gorge_020.png"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
from setlib import *
from build_upper_v3 import P, place, cypress, shadow_lantern_post, mountains, GOLD, WARM

R = math.radians
FILM = os.path.dirname(HERE)
OUT = os.path.join(FILM, "review", "sets_final")
rnd = random.Random(5)
TOP = 150.0          # cliff top height above the gorge floor
GX = 95.0            # half-width of the gorge floor at the base
LEAN = 25.0          # cliff faces lean back toward the top


def river_x(y):
    return 18 * math.sin(y / 140.0) + 6 * math.sin(y / 47.0)


def boxes_mesh(name, specs, m):
    """One mesh object from many boxes (fast: no bpy.ops per box). spec = (cx, cy, z0, w, d, h, rotz)."""
    bm = bmesh.new()
    for (cx, cy, z0, w, d, h, rz) in specs:
        res = bmesh.ops.create_cube(bm, size=1.0)
        vs = res["verts"]
        c, s = math.cos(rz), math.sin(rz)
        for v in vs:
            x, y, z = v.co.x * w, v.co.y * d, (v.co.z + 0.5) * h
            v.co = Vector((cx + x * c - y * s, cy + x * s + y * c, z0 + z))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(m)
    return o


def cliff(name, side, m):
    """Gorge wall: a displaced slab whose inner face leans from x=side*GX (floor) to side*(GX+LEAN) (top)."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=200, size=1, location=(0, 0, 0))
    o = bpy.context.object; o.name = name
    for v in o.data.vertices:
        u, t = v.co.x + 0.5, v.co.y + 0.5       # u across face (0 bottom..1 top), t along gorge
        z = u * TOP - 2
        x = side * (GX + LEAN * u + 3 * math.sin(t * 60) + 6 * math.sin(t * 13 + side))
        y = -200 + t * 1700
        v.co = Vector((x, y, z))
    # close the top: extrude outward later with a plateau slab; add noise displacement for rock
    tx = bpy.data.textures.new(name + "_rock", "CLOUDS"); tx.noise_scale = 14; tx.noise_depth = 4
    d = o.modifiers.new("rock", "DISPLACE"); d.texture = tx; d.strength = 7; d.direction = "X"; d.texture_coords = "GLOBAL"
    tx2 = bpy.data.textures.new(name + "_strata", "STUCCI"); tx2.noise_scale = 4
    d2 = o.modifiers.new("strata", "DISPLACE"); d2.texture = tx2; d2.strength = 2.5; d2.direction = "X"; d2.texture_coords = "GLOBAL"
    o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    return o


def key(o, f, **kw):
    for k, v in kw.items():
        setattr(o, k, v); o.keyframe_insert(k, frame=f)


def animate(sc, cam, frames=72):
    """6 s @ 12 fps: slow push-in, train crosses the bridge, airships drift, cable cabins move, smoke rises, river mist drifts."""
    sc.frame_start, sc.frame_end = 1, frames; sc.render.fps = 12
    key(cam, 1, location=Vector((-35, -150, 95))); key(cam, frames, location=Vector((-30, -105, 92)))
    objs = bpy.data.objects
    movers = [o for o in objs if o.name.startswith(("tram.glb.", "TrainWindows", "TrainGlow"))]
    for o in movers:
        p = o.location.copy(); key(o, 1, location=p); key(o, frames, location=p + Vector((70, 0, 0)))
    for o in objs:
        if o.name.startswith(("Cabin", "CabinWin")):
            p = o.location.copy(); key(o, 1, location=p); key(o, frames, location=p + Vector((0, -8, -14)) * (1 if hash(o.name) % 2 else -1))
        elif o.name.startswith("Smoke"):
            p = o.location.copy(); key(o, 1, location=p); key(o, frames, location=p + Vector((6, 4, 10)))
        elif o.name.startswith(("GorgeMist", "GorgeHaze")):
            p = o.location.copy(); key(o, 1, location=p); key(o, frames, location=p + Vector((0, 25, 0)))
        elif o.name.startswith("upper_airship.glb"):
            p = o.location.copy(); key(o, 1, location=p); key(o, frames, location=p + Vector((20, 6, 0)))
    for a in bpy.data.actions:
        for fc in getattr(a, "fcurves", []):
            for kp in fc.keyframe_points: kp.interpolation = "LINEAR"


def build(draft=False):
    sc = reset(samples=8 if draft else 24)
    sc.eevee.volumetric_tile_size = "8"; sc.eevee.volumetric_end = 2500.0
    world((0.5, 0.55, 0.85), hdri="evening_road_01_puresky_2k.hdr", hdri_strength=0.22)

    lime = texmat("Limestone", "large_sandstone_blocks_01", 0.25, (1.0, 0.93, 0.8))
    lime_fine = texmat("LimeFine", "beige_wall_001", 0.4, (1.05, 0.97, 0.85))
    rock = texmat("CliffRock", "cliff_side", 0.025, (0.55, 0.55, 0.6), bump=0.8)
    brass = mat("Bronze", (0.55, 0.36, 0.14), rough=0.3, metal=1)
    glass = mat("LanternGlass", GOLD, emit=22, alpha=0.95)
    core = mat("TrappedShadow", (0, 0, 0), rough=1)
    iron = mat("Iron", (0.03, 0.035, 0.04), rough=0.4, metal=0.8)
    emerald = mat("EmeraldRoof", (0.12, 0.3, 0.24), rough=0.5, metal=0.3)
    leaf = mat("Cypress", (0.03, 0.07, 0.04), rough=0.8)
    up_win = window_mat("UpperWin", (0.3, 0.24, 0.17), (1.0, 0.62, 0.26), 0.65, (2.8, 3.6), 6.0)

    block = P("limestone_block.glb", 26); palace = P("palace.glb", 75); fact = P("brick_factory.glb", 26)
    tram = P("tram.glb", 4.0); ten_hero = P("lower_tenement.glb", 16)

    # ---------------- cliffs + plateaus
    for side in (-1, 1):
        cliff(f"Cliff{'L' if side < 0 else 'R'}", side, rock)
        box(f"Plateau{side}", (side * (GX + LEAN + 300), 650, TOP - 6), (600, 1700, 12), lime)
        # arcade retaining wall along the cliff edge (the colonnaded rim in the concept)
        box(f"RimWall{side}", (side * (GX + LEAN + 4), 650, TOP + 3), (6, 1700, 6), lime_fine)
        win = mat(f"RimArches{side}", (1.0, 0.6, 0.25), emit=3)
        for k in range(0, 60):
            y = -150 + k * 28
            box(f"RimArch{side}_{k}", (side * (GX + LEAN + 0.9), y, TOP + 2.5), (0.2, 3.5, 4), win)

    # ---------------- Upper City on both rims: imperial blocks, lantern posts, cypress, towers, palace
    for side in (-1, 1):
        xs = side * (GX + LEAN)
        for i in range(45):
            y = rnd.uniform(-120, 1300); depth = rnd.uniform(10, 26)
            x = xs + side * depth; z = TOP + (depth * 0.12 if depth > 40 else 0)
            s = rnd.uniform(0.8, 1.3) * (1.0 if y < 600 else 0.85)
            place(block, (x, y, z), R(90) if side < 0 else R(-90), s)
            # lit window panel on the gorge-facing side
            box(f"UW{side}_{i}", (x - side * 9.8 * s, y, z + 12 * s), (0.2, 18 * s, 16 * s), up_win)
        for i in range(50):
            y = -140 + i * 30
            shadow_lantern_post(f"RimLantern{side}_{i}", (side * (GX + LEAN + 7), y, TOP + 6), 6, brass, glass, core,
                                0)
        for i in range(45):
            y = rnd.uniform(-120, 1200); x = side * (GX + LEAN + rnd.uniform(8, 50))
            cypress(f"Cyp{side}_{i}", (x, y, TOP + 6), rnd.uniform(10, 18), leaf)
        # dominant tower per side + station pavilions at the bridge
        tx = side * (GX + LEAN + 70); ty = 260 if side < 0 else 330
        box(f"Tower{side}", (tx, ty, TOP + 45), (18, 18, 90), lime_fine)
        box(f"TowerTop{side}", (tx, ty, TOP + 95), (20, 20, 10), lime_fine)
        box(f"TowerRoof{side}", (tx, ty, TOP + 103), (21, 21, 6), emerald)
        cyl(f"TowerCrown{side}", (tx, ty, TOP + 114), 5, 16, glass, verts=16)
        sphere(f"TowerShadow{side}", (tx, ty, TOP + 113), 2.6, core, (1, 1, 2.2))
        light(f"TowerL{side}", "POINT", (tx - side * 8, ty - 8, TOP + 114), 60000, GOLD, 3)
        px = side * (GX + LEAN + 18)
        box(f"Station{side}", (px, 420, TOP + 10), (30, 40, 20), lime_fine)
        box(f"StationRoof{side}", (px, 420, TOP + 22), (32, 42, 4), emerald)
        box(f"StationGlow{side}", (px - side * 15.1, 420, TOP + 9), (0.2, 34, 12), mat("stglow", GOLD, emit=6))
        light(f"PlateauGlow{side}", "AREA", (side * (GX + LEAN + 80), 400, TOP + 80), 2.5e6, GOLD, 300, rot=(0, 0, 0))
    for side in (-1, 1):
        bl, rf, dm = [], [], []
        x0 = side * (GX + LEAN + 30)
        for gy in range(-150, 1500, 26):           # street grid: avenues every 26 m, blocks 20-24 m
            for gx in range(0, 900, 26):
                if rnd.random() < 0.12: continue    # plazas
                x = x0 + side * gx; y = gy + rnd.uniform(-2, 2)
                h = rnd.uniform(16, 30) * (1.6 if rnd.random() < 0.06 else 1.0)
                z0 = TOP + 6 + gx * 0.05             # plateau rises gently away from the rim (terraces)
                bl.append((x, y, z0, 21, 21, h, 0)); rf.append((x, y, z0 + h, 22, 22, 3, 0))
                if rnd.random() < 0.05: dm.append((x, y, z0 + h + 3, rnd.uniform(6, 9)))
        boxes_mesh(f"UpperBlocks{side}", bl, up_win)
        boxes_mesh(f"UpperRoofs{side}", rf, emerald)
        for k, (x, y, z, r) in enumerate(dm):
            sphere(f"Dome{side}_{k}", (x, y, z), r, emerald, (1, 1, 0.8))
        for k in range(10):
            tx_ = x0 + side * rnd.uniform(60, 700); ty_ = rnd.uniform(0, 1300); th = rnd.uniform(50, 90)
            box(f"Spire{side}_{k}", (tx_, ty_, TOP + 6 + th / 2), (12, 12, th), up_win)
            cyl(f"SpireCrown{side}_{k}", (tx_, ty_, TOP + 12 + th), 3.2, 9, glass, verts=12)
    place(palace, (-(GX + LEAN + 90), 180, TOP + 6), R(90), 1.0)
    box("PalaceStair", (-(GX + LEAN + 40), 180, TOP + 3), (30, 50, 6), lime_fine)

    # ---------------- high iron bridge + gold train at y=420
    BY, BZ = 420.0, TOP + 8
    span = 2 * (GX + LEAN) + 10
    box("BridgeDeck", (0, BY, BZ), (span, 8, 1.6), iron)
    for side in (-1, 1):
        box(f"BridgeRail{side}", (0, BY + side * 4, BZ + 1.2), (span, 0.3, 1.0), iron)
    n = 40
    for k in range(n + 1):     # arch under the deck: parabolic chain of struts
        t = k / n; x = -span / 2 + t * span
        z = BZ - 2 - 38 * (1 - (2 * t - 1) ** 2)
        for side in (-1, 1):
            cyl(f"ArchSeg{k}{side}", (x, BY + side * 3.4, z), 0.9, span / n * 1.15, iron, rot=(0, R(90) + math.atan2(-38 * -4 * (2 * t - 1) / span, 1), 0), verts=8)
            cyl(f"Hanger{k}{side}", (x, BY + side * 3.4, (z + BZ) / 2), 0.25, max(0.5, BZ - z), iron, verts=6)
    train_gold = mat("TrainGold", (0.85, 0.55, 0.18), rough=0.3, metal=1)
    for k in range(3):
        o = place(tram, (-25 + k * 17, BY, BZ + 0.8), 0, 1.0)
    box("TrainWindows", (-8, BY, BZ + 3.2), (52, 7.8, 1.1), mat("trainwin", (1, 0.7, 0.35), emit=8))
    light("TrainGlow", "AREA", (-8, BY - 6, BZ + 4), 40000, GOLD, 30, rot=(R(90), 0, 0))

    ship = P("upper_airship.glb", 30)
    if ship:
        ship.location = (-60, 700, TOP + 90); ship.rotation_euler.z = R(80)
        place(ship, (120, 950, TOP + 130), R(-100), 0.7)
    # ---------------- cable / freight lifts down both faces
    for side, y in ((-1, 120), (1, 200), (-1, 600), (1, 760)):
        top = Vector((side * (GX + LEAN + 4), y, TOP + 8)); bot = Vector((side * (GX - 30), y - 60, 18))
        mid = (top + bot) / 2; L = (top - bot).length; dvec = (top - bot).normalized()
        for off in (-1.5, 1.5):
            c = cyl(f"Cable{side}{y}{off}", (mid.x, mid.y + off, mid.z), 0.15, L, iron, verts=6)
            c.rotation_euler = dvec.to_track_quat("Z", "Y").to_euler()
        cab = top.lerp(bot, 0.4)
        box(f"Cabin{side}{y}", (cab.x, cab.y, cab.z - 3), (5, 4, 4), mat("cabin", (0.25, 0.12, 0.05), metal=0.5))
        box(f"CabinWin{side}{y}", (cab.x, cab.y - 2.05, cab.z - 2.6), (3.6, 0.1, 1.4), mat("cabwin", WARM, emit=6))
        box(f"LiftTower{side}{y}", (bot.x, bot.y, 9), (5, 5, 18), iron)
        box(f"GuardPost{side}{y}", (top.x + side * 6, top.y, TOP + 9), (7, 7, 6), lime_fine)

    # ---------------- Lower City on the gorge floor
    ground = plane("GorgeFloor", (0, 650, 0), (2 * GX + 20, 1800), texmat("LowerGround", "cobblestone_floor_08", 0.08, (0.25, 0.26, 0.3), wet=1.0))
    river = []
    for k in range(120):
        y = -150 + k * 14
        river.append((river_x(y), y, 0.05, 22, 15, 0.1, math.atan2(river_x(y + 7) - river_x(y - 7), 14) * -1))
    boxes_mesh("River", river, mat("RiverWater", (0.015, 0.025, 0.04), rough=0.04))
    ten_specs, roof_specs = [], []
    for i in range(2400):
        y = rnd.uniform(-180, 1500)
        x = rnd.uniform(-GX + 4, GX - 4)
        if abs(x - river_x(y)) < 18: continue
        far = max(0.0, (y - 0) / 1500)
        w, d, h = rnd.uniform(7, 13), rnd.uniform(7, 12), rnd.uniform(9, 26) * (1.25 if abs(x) > GX - 25 else 1.0)
        rz = rnd.uniform(-0.15, 0.15)
        ten_specs.append((x, y, 0, w, d, h, rz))
        roof_specs.append((x, y, h, w + 0.8, d + 0.8, 1.6, rz))
    walk_specs = []
    for i in range(2600):   # urban hill: tenements stacked in terraces climbing the cliff base, several levels high
        side = rnd.choice((-1, 1)); y = rnd.uniform(-180, 1400)
        u = rnd.random() ** 0.8                     # 0 = gorge floor edge .. 1 = high on the cliff
        zb = u * 70; x = side * (GX - 30 + u * (30 + LEAN * 0.45) - rnd.uniform(0, 6))
        w, d, h = rnd.uniform(6, 11), rnd.uniform(6, 11), rnd.uniform(8, 18)
        rz = rnd.uniform(-0.2, 0.2)
        ten_specs.append((x, y, zb - 6, w, d, h + 6, rz)); roof_specs.append((x, y, zb + h, w + 0.8, d + 0.8, 1.4, rz))
        if rnd.random() < 0.45:   # stacked storey offset on top
            ox = rnd.uniform(-2, 2); w2 = w * 0.75
            ten_specs.append((x + ox, y + rnd.uniform(-2, 2), zb + h + 1.4, w2, d * 0.8, rnd.uniform(5, 9), rz + 0.1))
        if rnd.random() < 0.25:   # walkway / bridge between buildings
            walk_specs.append((x - side * 6, y, zb + h * 0.6, 12, 1.4, 0.4, rz))
        if rnd.random() < 0.12:   # stair flight
            walk_specs.append((x - side * 4, y + 4, zb - 4, 2, 8, 0.6, 0.0))
    # second layer on the floor: taller blocks stacked along the river banks
    for i in range(900):
        y = rnd.uniform(-180, 1500); x = rnd.uniform(-GX + 10, GX - 10)
        if abs(x - river_x(y)) < 16: continue
        h = rnd.uniform(18, 34); w, d = rnd.uniform(6, 10), rnd.uniform(6, 10); rz = rnd.uniform(-0.15, 0.15)
        ten_specs.append((x, y, 0, w, d, h, rz)); roof_specs.append((x, y, h, w + 0.7, d + 0.7, 1.4, rz))
    boxes_mesh("Walkways", walk_specs, mat("RustIron", (0.12, 0.07, 0.05), rough=0.6, metal=0.6))
    boxes_mesh("Tenements", ten_specs, window_mat("LowerWin", (0.085, 0.08, 0.085), (1.0, 0.55, 0.22), 0.12, (2.2, 2.8), 6.0))
    boxes_mesh("TenementRoofs", roof_specs, mat("SlateRust", (0.06, 0.065, 0.075), rough=0.55))
    # hero tenements near camera (Tripo) + factories + chimneys with smoke
    for i in range(14):
        x = rnd.choice((-1, 1)) * rnd.uniform(30, 85); y = rnd.uniform(-40, 140)
        if abs(x - river_x(y)) > 20: place(ten_hero, (x, y, 0), rnd.uniform(0, 6), rnd.uniform(0.9, 1.3))
    if ten_hero: tint_prop(ten_hero, (0.55, 0.6, 0.72))
    for i in range(9):
        x = rnd.choice((-1, 1)) * rnd.uniform(35, 80); y = rnd.uniform(80, 900)
        place(fact, (x, y, 0), rnd.uniform(0, 6), rnd.uniform(1.2, 1.8))
    if fact: tint_prop(fact, (0.6, 0.62, 0.72))
    chim = texmat("ChimBrick", "red_brick_03", 0.5, (0.35, 0.24, 0.2))
    for i in range(30):
        x = rnd.choice((-1, 1)) * rnd.uniform(25, 85); y = rnd.uniform(40, 1200); h = rnd.uniform(40, 70)
        cyl(f"Chimney{i}", (x, y, h / 2), 1.8, h, chim, verts=10)
        if i < 8:
            fog_box(f"Smoke{i}", (x + 8, y + 10, h + 22), (20, 26, 48), 0.18, (0.25, 0.26, 0.3), aniso=0.1)
    for k in range(6):   # stone bridges over the river
        y = 120 + k * 170
        box(f"StoneBridge{k}", (river_x(y), y, 6), (34, 7, 2), lime, rot=(0, 0, 0))
    for k in range(6):   # rock outcrops among the houses
        o = sphere(f"Outcrop{k}", (rnd.choice((-1, 1)) * rnd.uniform(40, 80), rnd.uniform(0, 500), 10), 18, rock, (1, 1.4, 2.4))
        dd = o.modifiers.new("d", "DISPLACE"); t = bpy.data.textures.new("oc", "CLOUDS"); t.noise_scale = 6; dd.texture = t; dd.strength = 6
    # laundry lines / sparse warm practicals near camera
    for k in range(40):
        x = rnd.uniform(-80, 80); y = rnd.uniform(-60, 120)
        if abs(x - river_x(y)) < 18: continue
        pass
    # atmosphere: river mist, smoke haze, rain
    fog_box("GorgeMist", (0, 650, 25), (2 * GX + 80, 1800, 50), 0.012, (0.45, 0.5, 0.62), aniso=0.3)
    fog_box("GorgeHaze", (0, 650, 100), (2 * GX + 120, 1800, 110), 0.003, (0.5, 0.55, 0.7), aniso=0.3)


    # ---------------- distance + dusk light
    mountains()
    fog_box("AerialHaze", (0, 1600, 150), (3000, 1600, 600), 0.0004, (0.5, 0.52, 0.72), noise=False, aniso=0.6)
    light("DuskRim", "SUN", (0, 0, 100), 1.6, (1.0, 0.45, 0.25), 1.0, rot=(R(84), 0, R(160)))
    light("SkyFill", "SUN", (0, 0, 100), 0.35, (0.42, 0.52, 0.85), 40, rot=(R(35), 0, R(30)))

    cam = camera((-35, -150, 95), (0, 600, 120), lens=26); cam.name = "CAM_020"
    animate(sc, cam)
    return sc


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    draft = "--draft" in a
    sc = build(draft)
    save(os.path.join(HERE, "city_gorge.blend"))
    if draft: sc.render.resolution_percentage = 50
    import time; t = time.time()
    render(os.path.join(OUT, f"city_ews_{os.environ.get('VER', 'v1')}.png")); print("DONE", time.time() - t)
