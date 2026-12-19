"""Upper City v3 — follows 01_Preproduction/CITY_DESIGN.txt (director's image = quality/vertical-divide reference).
Dusk. Imperial limestone/bronze/gold/emerald plateau on a colossal cliff, lit by SHADOW LANTERNS (gold glass, black
trapped silhouettes); guarded freight lift + viaduct up from the Lower City, which is crammed at the cliff foot in
mist, rain and chimney smoke with small warm windows.
    blender -b -P 03_Sets/build_upper_v3.py -- ews|promenade|both [--draft]
Writes 03_Sets/upper_city.blend (cameras CAM_EWS = shot 020, CAM_PROMENADE) + review/sets_final/upper_city_<view>.png"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from setlib import *

R = math.radians
FILM = os.path.dirname(HERE)
OUT = os.path.join(FILM, "review", "sets_final")
GOLD = (1.0, 0.6, 0.22)
WARM = (1.0, 0.5, 0.18)
rnd = random.Random(11)
FINAL = os.path.join(FILM, "02_Characters", "final")
sys.path.insert(0, os.path.join(FILM, "tools", "final")); sys.path.insert(0, os.path.join(FILM, "tools"))


def person(name, loc, rot_z, pose="walk"):
    import check_character as CC
    with bpy.data.libraries.load(os.path.join(FINAL, name + ".blend")) as (src, dst):
        dst.collections = [c for c in src.collections if c.upper() == name.upper()]
    col = dst.collections[0]; bpy.context.scene.collection.children.link(col)
    rig = next(o for o in col.all_objects if o.type == "ARMATURE")
    dirs, drop = CC.pose_defs()[pose]
    CC.apply_pose(rig, dirs, drop)
    rig.location = loc; rig.rotation_euler = (0, 0, rot_z); rig.hide_render = True
    return rig


def P(f, h):
    o = import_prop(f, (0, -3000, 0), h)
    if o is None: print("MISSING PROP", f)
    return o


def place(src, loc, rz=0.0, s=1.0):
    if src is None: return None
    return dup_prop(src, loc, rot_z=rz, scale=src.scale[0] * s)


def cypress(name, loc, h, m):
    o = cyl(name, (loc[0], loc[1], loc[2] + h / 2), h * 0.13, h, m, verts=10)
    for v in o.data.vertices:
        t = (v.co.z + h / 2) / h
        k = max(0.05, max(0.0, math.sin(math.pi * min(1.0, max(0.0, t * 1.05)))) ** 0.7)
        v.co.x *= k; v.co.y *= k
    for p in o.data.polygons: p.use_smooth = True
    return o


def shadow_lantern_post(name, loc, h, brass, glass, core, light_w=0.0):
    """Tall brass-and-glass lantern post with a trapped black shadow silhouette inside (the city's light source)."""
    x, y, z = loc
    cyl(name + "_pole", (x, y, z + h / 2), 0.06 * h / 4, h, brass, verts=8)
    g = cyl(name + "_glass", (x, y, z + h + 0.35 * h / 4), 0.22 * h / 4, 0.7 * h / 4, glass, verts=10)
    sphere(name + "_shadow", (x, y, z + h + 0.33 * h / 4), 0.1 * h / 4, core, (0.7, 0.7, 1.9))
    cyl(name + "_cap", (x, y, z + h + 0.75 * h / 4), 0.27 * h / 4, 0.1 * h / 4, brass, verts=10)
    if light_w:
        light(name + "_L", "POINT", (x + 0.3, y, z + h + 0.3), light_w, GOLD, 0.15)
    return g


def mountains():
    for k, (y, h, col) in enumerate([(2300, 560, (0.2, 0.2, 0.32)), (1600, 380, (0.13, 0.13, 0.2))]):
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=240, y_subdivisions=24, size=1, location=(150, y, -150))
        o = bpy.context.object; o.name = f"Mountains{k}"; o.scale = (5600, 500, 1)
        bpy.ops.object.transform_apply(scale=True)
        tx = bpy.data.textures.new(f"ridge{k}", "CLOUDS"); tx.noise_scale = 300 if k == 0 else 200; tx.noise_depth = 6
        d = o.modifiers.new("disp", "DISPLACE"); d.texture = tx; d.strength = h * 2.0; d.mid_level = 0.4; d.texture_coords = "GLOBAL"
        m = bpy.data.materials.new(f"MountMat{k}"); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; l = nt.links
        b = n["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.9
        geo = n.new("ShaderNodeNewGeometry"); sep = n.new("ShaderNodeSeparateXYZ"); l.new(geo.outputs["Position"], sep.inputs[0])
        mr = n.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = h * 0.3; mr.inputs["From Max"].default_value = h * 0.8
        l.new(sep.outputs[2], mr.inputs["Value"])
        ramp = n.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (*col, 1)
        ramp.color_ramp.elements[1].color = (0.75, 0.62, 0.6, 1); ramp.color_ramp.elements[1].position = 0.85
        l.new(mr.outputs[0], ramp.inputs[0]); l.new(ramp.outputs[0], b.inputs["Base Color"])
        o.data.materials.append(m)


def balustrade(name, x, y0, y1, m, h=1.1, z=0.0):
    L = y1 - y0
    box(name + "_rail", (x, (y0 + y1) / 2, z + h), (0.45, L, 0.18), m, bevel=0.04)
    box(name + "_base", (x, (y0 + y1) / 2, z + 0.12), (0.5, L, 0.24), m)
    bal = cyl(name + "_baluster", (x, y0, z + h / 2 + 0.1), 0.08, h - 0.2, m, verts=10)
    arr = bal.modifiers.new("arr", "ARRAY"); arr.count = int(L / 0.32); arr.use_relative_offset = False
    arr.use_constant_offset = True; arr.constant_offset_displace = (0, 0.32, 0)
    for k in range(int(L / 9) + 1):
        box(f"{name}_post{k}", (x, y0 + k * 9, z + h / 2 + 0.1), (0.6, 0.6, h + 0.3), m, bevel=0.04)


def compositor(sc):
    sc.use_nodes = True
    try:
        nt = sc.compositing_node_group if hasattr(sc, "compositing_node_group") and sc.compositing_node_group else sc.node_tree
        n = nt.nodes; l = nt.links
        rl = next(x for x in n if x.type == "R_LAYERS"); comp = next(x for x in n if x.type == "COMPOSITE")
        g = n.new("CompositorNodeGlare")
        try: g.glare_type = "FOG_GLOW"
        except Exception: pass
        for k, v in (("threshold", 1.0), ("size", 8), ("mix", -0.6), ("quality", "MEDIUM")):
            try: setattr(g, k, v)
            except Exception: pass
        l.new(rl.outputs["Image"], g.inputs[0]); l.new(g.outputs[0], comp.inputs[0])
    except Exception as e:
        print("COMPOSITOR SKIP", e)


def build(draft=False):
    sc = reset(samples=8 if draft else 24)
    sc.eevee.volumetric_tile_size = "8"; sc.eevee.volumetric_end = 3000.0
    world((0.55, 0.6, 0.85), hdri="evening_road_01_puresky_2k.hdr", hdri_strength=0.18)
    try: sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception: pass
    compositor(sc)

    lime = texmat("Limestone", "large_sandstone_blocks_01", 0.25, (1.0, 0.93, 0.8))
    lime_fine = texmat("LimeFine", "beige_wall_001", 0.4, (1.05, 0.97, 0.85))
    paving = texmat("Paving", "patterned_paving", 0.35, (0.95, 0.88, 0.78))
    cliff = texmat("Cliff", "cliff_side", 0.03, (0.8, 0.74, 0.66), bump=0.6)
    leaf_dark = mat("Cypress", (0.03, 0.08, 0.04), rough=0.8)
    iron = mat("Iron", (0.03, 0.03, 0.035), rough=0.4, metal=0.8)
    brass = mat("Bronze", (0.55, 0.36, 0.14), rough=0.3, metal=1)
    glass = mat("LanternGlass", GOLD, emit=18, alpha=0.95)
    core = mat("TrappedShadow", (0, 0, 0), rough=1)
    win_gold = window_mat("UpperWindow", (0.25, 0.2, 0.15), (1.0, 0.6, 0.25), 0.6, (3.0, 4.0), 5.0)
    win_gold.surface_render_method = "BLENDED" if False else win_gold.surface_render_method

    block = P("limestone_block.glb", 24); palace = P("palace.glb", 70); via = P("viaduct.glb", 30)
    wall = P("retaining_wall.glb", 60); fact = P("brick_factory.glb", 22); tree = P("linden_tree.glb", 9)
    tram = P("tram.glb", 3.6); stall = P("market_stall.glb", 3.4)

    # ---------------- promenade ledge (camera), x in [-14,0]
    box("Promenade", (-7, 70, -1), (14, 200, 2), paving)
    box("PromenadeCliff", (-7, 70, -80), (14.5, 200, 158), cliff)
    balustrade("PromBal", 0.2, -20, 62, lime_fine)
    for k in range(9):
        y = -14 + k * 5.5
        cyl(f"Column{k}", (-10.5, y, 6.5), 0.85, 13, lime_fine, verts=28)
        box(f"ColBase{k}", (-10.5, y, 0.4), (2.1, 2.1, 0.8), lime_fine)
        box(f"ColCap{k}", (-10.5, y, 13.2), (2.0, 2.0, 0.5), brass)
    box("Entablature", (-11, 8, 14.6), (3.6, 52, 2.4), lime_fine)
    box("Cornice", (-10.4, 8, 15.9), (4.4, 52.5, 0.5), lime_fine)
    box("ColonnadeWall", (-13.5, 8, 8), (1, 52, 16), lime)
    for k in range(5):
        y = -12 + k * 11
        box(f"Door{k}", (-12.95, y, 2.6), (0.1, 2.4, 4.6), mat("doorwarm", WARM, emit=3))
        shadow_lantern_post(f"WallLantern{k}", (-12.4, y + 2.6, 2.6), 1.0, brass, glass, core, 30)
    for k in range(7):
        y = 4 + k * 9
        place(tree, (-3.6, y, 0), rnd.uniform(0, 6), rnd.uniform(0.85, 1.15))
        shadow_lantern_post(f"PromLantern{k}", (-0.9, y + 4.5, 0), 4.2, brass, glass, core, 60)
        cyl(f"Planter{k}", (-6.5, y + 2, 0.45), 0.55, 0.9, lime_fine, verts=20)
        for f in range(10):
            sphere(f"Flower{k}_{f}", (-6.5 + rnd.uniform(-0.4, 0.4), y + 2 + rnd.uniform(-0.4, 0.4), 1.0 + rnd.uniform(0, 0.25)), 0.14,
                   mat("petal", (0.9, 0.85, 0.75), rough=0.7) if f % 3 else mat("leafg", (0.1, 0.2, 0.07)))
    place(stall, (-8.2, 6, 0), R(180), 1.0)

    # ---------------- guarded freight viaduct across the gorge + freight lift down the cliff
    for k in range(4):
        place(via, (6 + k * 26, 66, -30), 0, 1.0)
    box("ViaductDeck", (45, 66, -0.6), (110, 9, 1.2), lime)
    place(tram, (38, 66, 0), 0, 1.0)
    for k in range(6):
        shadow_lantern_post(f"ViaLantern{k}", (6 + k * 18, 61.8, 0), 4.0, brass, glass, core)
    box("FreightLiftShaft", (26, 70, -75), (7, 7, 150), mat("LiftIron", (0.08, 0.07, 0.06), rough=0.5, metal=0.6))
    for z in range(-140, 0, 10):
        box(f"LiftBrace{z}", (26, 66.4, z), (7.4, 0.3, 0.4), iron)
    box("LiftCage", (26, 66, -60), (5, 4, 4), mat("cagewarm", WARM, emit=1.5))
    box("GuardHouse", (22, 62, 2.2), (6, 5, 4.4), lime_fine)
    shadow_lantern_post("GuardLantern", (19, 59.5, 0), 3, brass, glass, core, 40)

    # ---------------- plateau: retaining walls + terraces + city blocks + palace
    PX0, PX1 = 20, 330
    box("PlateauMass", ((PX0 + PX1) / 2, 260, -75), (PX1 - PX0, 380, 150), cliff)
    for k in range(int((PX1 - PX0) / 38)):
        place(wall, (PX0 + 19 + k * 38, 72, -150), 0, 2.5)
        place(wall, (PX0 + 19 + k * 38, 150, -40), 0, 1.0)
    box("Terrace1", ((PX0 + PX1) / 2, 230, 9), (PX1 - PX0, 160, 18), lime)
    box("Terrace2", (150, 300, 22), (200, 90, 44), lime)
    lanterns = []
    for (y0, y1, z, n) in ((80, 148, 0, 26), (152, 228, 18, 22), (240, 290, 18, 10)):
        for i in range(n):
            x = rnd.uniform(PX0 + 8, PX1 - 8); y = rnd.uniform(y0 + 6, y1 - 6)
            if 95 < x < 205 and y > 230: continue
            s = rnd.uniform(0.75, 1.25)
            place(block, (x, y, z), rnd.choice((0, R(90), R(180), R(270))) + rnd.uniform(-0.05, 0.05), s)
            # lit windows facing camera (front face -Y)
            box(f"W{x:.0f}_{y:.0f}", (x, y - 9.0 * s, z + 10 * s), (16 * s, 0.1, 14 * s), win_gold)
            lanterns.append((x + 8, y - 12, z))
    for (x, y, z) in lanterns:
        shadow_lantern_post(f"StreetLantern{x:.0f}_{y:.0f}", (x, y, z), 5, brass, glass, core)
    for i in range(60):
        x = rnd.uniform(PX0 + 4, PX1 - 4); y = rnd.choice((78, 151, 236)) + rnd.uniform(-1, 2)
        z = 0 if y < 100 else 18
        cypress(f"Cypress{i}", (x, y, z), rnd.uniform(10, 16), leaf_dark)
    for s in range(14):
        box(f"Stair{s}", (150, 244 + s * 1.4, 18 + s * 1.85), (36, 1.4, 1.85), lime_fine)
        shadow_lantern_post(f"StairLanternL{s}", (131, 244 + s * 1.4, 18 + s * 1.85), 3, brass, glass, core)
        shadow_lantern_post(f"StairLanternR{s}", (169, 244 + s * 1.4, 18 + s * 1.85), 3, brass, glass, core)
    place(palace, (150, 300, 44), 0, 1.0)
    # lantern-crowned towers (palace + two imperial towers)
    for (x, y, h) in ((95, 320, 120), (205, 320, 120)):
        box(f"ImpTower{x}", (x, y, 44 + h / 2), (10, 10, h), lime_fine)
        box(f"ImpTowerRoof{x}", (x, y, 44 + h + 3), (11, 11, 6), mat("Emerald", (0.1, 0.3, 0.22), rough=0.5, metal=0.4))
        cyl(f"ImpCrownGlass{x}", (x, y, 44 + h + 12), 3.0, 10, glass, verts=16)
        sphere(f"ImpCrownShadow{x}", (x, y, 44 + h + 11), 1.6, core, (1, 1, 2.2))
        light(f"ImpCrownL{x}", "POINT", (x, y - 5, 44 + h + 12), 20000, GOLD, 2)
    light("PalaceGlow", "AREA", (150, 250, 70), 60000, GOLD, 60, rot=(R(-80), 0, 0))
    light("CityGlow1", "AREA", (175, 110, 40), 80000, GOLD, 150)
    for k in range(3):
        place(via, (260 + k * 26, 290, 14), 0, 0.9)
    # brass airships docking
    ship = P("upper_airship.glb", 22)
    if ship:
        ship.location = (240, 380, 150); ship.rotation_euler.z = R(-20)
        place(ship, (60, 420, 190), R(160), 0.7)

    # ---------------- Lower City at the cliff foot (z=-150): mist, smoke, small warm windows
    LZ = -150
    plane("LowerGround", (200, 0, LZ), (700, 160), texmat("LowerCobble", "cobblestone_floor_08", 0.2, (0.3, 0.32, 0.36), wet=1.0))
    tenm = window_mat("Tenement", (0.09, 0.06, 0.05), (1.0, 0.5, 0.2), 0.28, (2.4, 3.0), 5.0)
    slate = mat("Slate", (0.05, 0.055, 0.07), rough=0.6)
    for i in range(160):
        x = rnd.uniform(15, 420); y = rnd.uniform(-60, 68)
        w, d_, h = rnd.uniform(8, 16), rnd.uniform(8, 14), rnd.uniform(12, 34) * (1.3 if y > 40 else 1.0)
        rz = rnd.uniform(-0.12, 0.12)
        box(f"Ten{i}", (x, y, LZ + h / 2), (w, d_, h), tenm, rot=(0, 0, rz))
        box(f"TenRoof{i}", (x, y, LZ + h + 1), (w + 0.6, d_ + 0.6, 2), slate, rot=(0, 0, rz))
    for i in range(10):
        place(fact, (rnd.uniform(30, 380), rnd.uniform(-40, 50), LZ), rnd.uniform(0, 6), rnd.uniform(1.0, 1.6))
    chim = texmat("ChimBrick", "red_brick_03", 0.5, (0.4, 0.25, 0.2))
    for i in range(18):
        x = rnd.uniform(30, 400); y = rnd.uniform(-50, 60); h = rnd.uniform(40, 65)
        cyl(f"Chimney{i}", (x, y, LZ + h / 2), 1.4, h, chim, verts=12)
        fog_box(f"Smoke{i}", (x + 6, y + 4, LZ + h + 16), (16, 12, 34), 0.15, (0.35, 0.35, 0.4), aniso=0.2)
    for k in range(4):
        box(f"IronWalk{k}", (70 + k * 85, rnd.uniform(-20, 40), LZ + 20 + k * 4), (40, 3, 1.0), iron)
    fog_box("LowerFog", (200, 10, LZ + 25), (520, 200, 70), 0.03, (0.4, 0.45, 0.58), aniso=0.3)
    fog_box("GorgeMist", (200, 10, LZ + 75), (520, 200, 60), 0.008, (0.5, 0.55, 0.7), aniso=0.3)
    rain((200, 10, LZ + 50), (420, 160, 100), count=6000, length=1.5, m=mat("rain", (0.6, 0.7, 0.9), emit=0.2, alpha=0.25))

    # ---------------- distance + dusk light
    mountains()
    fog_box("AerialHaze", (200, 900, 50), (3000, 1400, 500), 0.0005, (0.55, 0.55, 0.75), noise=False, aniso=0.6)
    light("SunsetRim", "SUN", (0, 0, 100), 2.2, (1.0, 0.45, 0.2), 1.0, rot=(R(86), 0, R(-150)))
    light("SkyFill", "SUN", (0, 0, 100), 0.25, (0.45, 0.55, 0.9), 40, rot=(R(30), 0, R(60)))

    # ---------------- people strolling
    for nm, x, y, rz, ps in [("crowd_a", -4.6, 9, R(90), "walk"), ("pedestrian", -5.2, 9.4, R(90), "walk"),
                             ("crowd_b", -2.4, 18, R(-90), "arms_down"), ("waiter", -7.8, 7.2, 0, "arms_down"),
                             ("crowd_c", -5.5, 27, R(95), "walk"), ("crowd_d", -2.0, 34, R(-90), "walk"),
                             ("officer", -1.4, 3.0, R(0), "arms_down"), ("crowd_a", -6.2, 44, R(90), "walk")]:
        try: person(nm, (x, y, 0.0), rz, ps)
        except Exception as e: print("PERSON FAIL", nm, e)
    place(tree, (-9.5, -6, 0), R(30), 1.6)   # foreground canopy

    # ---------------- 020 foreground: big shadow lantern + balustrade + dark arch frame (concept option 1)
    cam_p = Vector((-70, -130, 62)); tgt = Vector((120, 150, -15))
    dv = (tgt - cam_p).normalized(); left = Vector((-dv.y, dv.x, 0)).normalized()
    fl = cam_p + dv * 5.5 + left * 2.0 + Vector((0, 0, -2.6))
    shadow_lantern_post("FG_Lantern", (fl.x, fl.y, fl.z), 2.2, brass, glass, core, 6)
    bl = cam_p + dv * 6 - left * 0.5 + Vector((0, 0, -3.2))
    box("FG_Ledge", (bl.x, bl.y, bl.z - 0.3), (8, 8, 0.6), lime, rot=(0, 0, math.atan2(dv.y, dv.x)))
    rail = cam_p + dv * 3.8 + Vector((0, 0, -2.4))
    box("FG_Rail", (rail.x, rail.y, rail.z), (0.5, 9, 0.3), lime_fine, rot=(0, 0, math.atan2(dv.y, dv.x)))
    for k in range(-6, 7):
        p = rail + left * (k * 0.6)
        cyl(f"FG_Bal{k}", (p.x, p.y, p.z - 0.55), 0.09, 0.9, lime_fine, verts=10)
    ap = cam_p + dv * 3 + left * 3.2
    box("FG_Arch", (ap.x, ap.y, ap.z), (1.2, 1.2, 12), mat("archdark", (0.015, 0.015, 0.02)))
    # river in the gorge
    w = plane("River", (200, 20, -149.5), (700, 40), mat("RiverWater", (0.02, 0.03, 0.05), rough=0.05))
    ews = camera(tuple(cam_p), tuple(tgt), lens=24); ews.name = "CAM_EWS"
    pro = camera((-2.0, -8, 1.65), (-3.2, 40, 2.2), lens=28, fstop=4, focus=17); pro.name = "CAM_PROMENADE"
    return sc


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["both"]
    draft = "--draft" in a
    sc = build(draft)
    save(os.path.join(HERE, "upper_city.blend"))
    for v in (("ews", "promenade") if a[0] == "both" else (a[0],)):
        sc.camera = bpy.data.objects["CAM_" + v.upper()]
        if draft: sc.render.resolution_percentage = 50
        render(os.path.join(OUT, f"upper_city_{v}{'_draft' if draft else ''}.png")); print("DONE", v)
