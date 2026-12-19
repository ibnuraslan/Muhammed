"""VEYR - THE SHADOW MARKET : Shadow Market interior set (shots 130-240).
blender -b -P 03_Sets/shadow_market.py -- [--norender] [--only 130,200]
Writes 03_Sets/shadow_market.blend (one camera per shot, named CAM_<id>) and
review/sets_final/shadow_market_<id>.png (960x540 EEVEE check stills).

Layout (metres, +Y = into the cavern):
  door/stair y=-7 .. queue up x=+5 .. Merchant's desk (0,17) .. main extraction machine (0,26) .. lit back wall y=31
  shadow-jar shelves on both walls x=+-12.6, catwalk tiers above them (scale, ref_train_megaship),
  crates "UPPER CITY - LUMIERE JEWELLERS" right (x=+8, y=3..7), secondary extraction stations,
  skylight grates in the vault throwing cold shafts through haze."""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
from setlib import *
from interior_lib import *
from interior_lib import lantern_simple
CROWD = ["crowd_a", "crowd_b", "crowd_c", "crowd_d", "pedestrian"] * 2   # 5 cast files only (memory budget)

R = math.radians
FILM = os.path.dirname(HERE)
OUT = os.path.join(FILM, "review", "sets_final")
GOLD = (1.0, 0.58, 0.18)
AMBER = (1.0, 0.42, 0.08)
VIOLET = (0.42, 0.18, 1.0)
TEAL = (0.12, 0.75, 0.8)
COLD = (0.6, 0.85, 1.0)


def storm_mat(name):
    """Amber swirling storm with glowing light veins (ref_lantern_bottle_style)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links
    n.remove(n["Principled BSDF"]); out = n["Material Output"]
    tc = n.new("ShaderNodeTexCoord")
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9; nz.inputs["Distortion"].default_value = 4
    nz.inputs["Detail"].default_value = 4; l.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    cr.elements[0].position = 0.35; cr.elements[0].color = (0.35, 0.06, 0.01, 1)
    cr.elements[1].position = 0.75; cr.elements[1].color = (1.0, 0.62, 0.18, 1)
    l.new(nz.outputs["Fac"], ramp.inputs[0])
    vo = n.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 7
    l.new(nz.outputs["Color"], vo.inputs["Vector"])
    vr = n.new("ShaderNodeMapRange"); vr.inputs["From Min"].default_value = 0.0; vr.inputs["From Max"].default_value = 0.04
    vr.inputs["To Min"].default_value = 1.0; vr.inputs["To Max"].default_value = 0.0
    l.new(vo.outputs["Distance"], vr.inputs["Value"])
    mix = n.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "ADD"
    l.new(vr.outputs["Result"], mix.inputs["Factor"]); l.new(ramp.outputs["Color"], mix.inputs["A"])
    mix.inputs["B"].default_value = (1.0, 0.85, 0.5, 1)
    em = n.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 7
    l.new(mix.outputs["Result"], em.inputs["Color"]); l.new(em.outputs[0], out.inputs["Surface"])
    return m


def build():
    sc = reset(samples=16)
    for k, v in (("shadow_pool_size", "256"),):
        try: setattr(sc.eevee, k, v)
        except Exception: pass
    for k, v in (("volumetric_tile_size", "8"), ("volumetric_samples", 32), ("volumetric_end", 70.0)):
        try: setattr(sc.eevee, k, v)
        except Exception: pass
    world((0.012, 0.008, 0.025), fog=0.02, fog_color=(0.5, 0.45, 0.85), aniso=0.55)
    rnd = random.Random(11)

    stone = texmat("SM_Stone", "castle_brick_07", 0.35, (0.30, 0.27, 0.40), bump=0.5)
    stone_dk = texmat("SM_StoneDk", "large_sandstone_blocks_01", 0.25, (0.16, 0.14, 0.22), bump=0.5)
    rock = texmat("SM_Rock", "cliff_side", 0.12, (0.18, 0.16, 0.24), bump=0.8)
    floor = texmat("SM_Floor", "cobblestone_floor_08", 0.35, (0.30, 0.27, 0.36), wet=0.55, bump=0.5)
    rust = texmat("SM_Rust", "rusty_metal_02", 0.6, (0.45, 0.32, 0.28), bump=0.3)
    wood = texmat("SM_Wood", "wood_table_001", 0.8, (0.42, 0.26, 0.16))
    crate_w = texmat("SM_Crate", "wood_planks_grey", 0.9, (0.62, 0.48, 0.32))
    brass = mat("SM_Brass", (0.75, 0.5, 0.18), rough=0.28, metal=1)
    iron = mat("SM_Iron", (0.08, 0.075, 0.09), rough=0.45, metal=1)
    black = mat("SM_Black", (0.004, 0.003, 0.006), rough=1)
    ink = mat("ShadowInk", (0, 0, 0), rough=1)
    violet_glow = mat("SM_VioletGlow", VIOLET, emit=30)
    amber_glow = mat("SM_AmberGlow", AMBER, emit=7)
    red_glow = mat("SM_RedGlow", (1, 0.1, 0.05), emit=12)
    glass = mat("SM_JarGlass", (0.45, 0.42, 0.6), rough=0.05, alpha=0.12)
    stencil = mat("SM_Stencil", (0.05, 0.03, 0.02), rough=0.9)

    # ------------------------------------------------ cavern shell
    plane("SM_FloorP", (0, 18, 0), (30, 60), floor)
    for sd in (-1, 1):
        box(f"SM_Wall{sd}", (13.5 * sd, 18, 11), (1, 60, 22), stone)
        for k in range(6):
            sphere(f"SM_Rock{sd}{k}", (13 * sd, rnd.uniform(-6, 40), rnd.uniform(14, 20)), rnd.uniform(2.5, 4.5), rock, (0.6, 1.4, 1.0))
    box("SM_BackWall", (0, 31.5, 11), (30, 1, 22), stone_dk)
    box("SM_FrontWall", (0, -8, 11), (30, 1, 22), stone)
    box("SM_Ceiling", (0, 18, 21), (30, 60, 1), rock)
    for i in range(9):
        y = -4 + i * 4.5
        for sd in (-1, 1):
            cyl(f"SM_Col{i}{sd}", (9.0 * sd, y, 7.5), 0.7, 15, stone, verts=12)
            box(f"SM_ColBase{i}{sd}", (9.0 * sd, y, 0.4), (1.9, 1.9, 0.8), stone_dk, bevel=0.06)
            box(f"SM_ColCap{i}{sd}", (9.0 * sd, y, 15.2), (1.8, 1.8, 0.5), stone_dk, bevel=0.06)
        for a in range(12):   # half-arch rib (above springing line only)
            t = R(7.5 + a * 15)
            box(f"SM_Rib{i}_{a}", (9.0 * math.cos(t), y, 15.2 + 5.2 * math.sin(t)), (2.5, 0.7, 0.6), stone_dk,
                rot=(0, -math.atan2(5.2 * math.cos(t), -9.0 * math.sin(t)), 0))
        box(f"SM_Beam{i}", (0, y, 14.6), (18, 0.35, 0.5), iron)
    for sd in (-1, 1):
        box(f"SM_Arcade{sd}", (9.0 * sd, 18, 15.6), (1.2, 40, 0.8), stone_dk)

    # catwalk tiers along both walls (scale + silhouette language of the megaship hangar ref)
    for sd in (-1, 1):
        for t, z in enumerate((6.0, 10.5)):
            box(f"SM_Walk{sd}{t}", (11.2 * sd, 12, z), (2.2, 42, 0.12), iron)
            box(f"SM_WalkRail{sd}{t}", (10.15 * sd, 12, z + 1.0), (0.05, 42, 0.05), iron)
            box(f"SM_WalkRail2{sd}{t}", (10.15 * sd, 12, z + 0.5), (0.03, 42, 0.03), iron)
            for k in range(22):
                y = -8.5 + k * 2
                cyl(f"SM_WalkPost{sd}{t}{k}", (10.15 * sd, y, z + 0.5), 0.025, 1.0, iron, verts=4)
                if k % 4 == 1:
                    sphere(f"SM_Ind{sd}{t}{k}", (10.1 * sd, y, z - 0.12), 0.06, red_glow if k % 8 == 1 else amber_glow)
            for k in range(8):   # hanger rods to vault
                cyl(f"SM_WalkHang{sd}{t}{k}", (10.2 * sd, -6 + k * 5, (z + 20.5) / 2), 0.03, 20.5 - z, iron, verts=4)
        # tiny figures on the gantries for scale
        for k in range(3):
            person(CROWD[k + (sd > 0) * 3], (11.0 * sd, rnd.uniform(0, 28), 6.06 + 4.5 * (k % 2)), rnd.uniform(0, 360), hunch=0)
    # bridge across the cavern at catwalk height, behind the machine
    box("SM_Bridge", (0, 29.0, 10.5), (22, 1.6, 0.15), iron)
    box("SM_BridgeRail", (0, 28.25, 11.5), (22, 0.05, 0.05), iron)
    for k in range(12):
        cyl(f"SM_BridgePost{k}", (-10.5 + k * 1.9, 28.25, 11.0), 0.025, 1.0, iron, verts=4)

    # skylight grates -> cold shafts
    for k, y in enumerate((2, 11, 20, 27)):
        x = (-2.5, 3.0, -1.0, 0.5)[k]
        box(f"SM_SkyHole{k}", (x, y, 20.45), (2.4, 2.4, 0.1), mat(f"sky{k}", COLD, emit=4))
        for j in range(5):
            box(f"SM_Grate{k}{j}", (x - 1.0 + j * 0.5, y, 20.4), (0.08, 2.5, 0.2), iron)
        light(f"SM_Shaft{k}", "SPOT", (x, y, 20.2), (30000, 24000, 20000, 12000)[k], COLD, 0.3, spot=13 + k * 2, target=(x + 0.8, y - 2.5, 0))

    # ------------------------------------------------ entrance stair + iron door
    for s in range(10):
        box(f"SM_Step{s}", (5, -2.5 - s * 0.45, 0.2 + s * 0.4), (3.2, 0.45, 0.4), stone_dk, bevel=0.03)
    box("SM_Landing", (5, -6.8, 4.0), (3.4, 1.6, 0.4), stone_dk)
    box("SM_Door", (5, -7.45, 5.6), (1.8, 0.15, 3.0), rust)
    box("SM_DoorGlow", (5, -7.40, 5.6), (1.6, 0.02, 2.8), mat("doorglow", (0.4, 0.55, 0.8), emit=2.5))
    light("SM_DoorSpill", "AREA", (5, -6.5, 6.5), 500, COLD, 2.0, rot=(R(40), 0, 0))
    for s in range(5):
        cyl(f"SM_Rail{s}", (3.4, -2.6 - s * 0.9, 1.2 + s * 0.8), 0.04, 1.1, iron, verts=6)

    # ------------------------------------------------ shadow jars (collection instances)
    jc = new_coll("JAR")
    storm = storm_mat("SM_JarStorm")
    tglass = mat("SM_BottleGlass", (0.35, 0.75, 0.7), rough=0.03, alpha=0.22, emit=0.08, emit_color=TEAL)
    cork = mat("SM_Cork", (0.35, 0.22, 0.12), rough=0.9)
    st = cyl("Jar_Storm", (0.05, 0, 0.2), 0.11, 0.32, storm, verts=16); st.scale.x = 0.45
    jo = [box("Jar_Glass", (0, 0, 0.2), (0.26, 0.26, 0.38), tglass, bevel=0.05),
          cyl("Jar_Neck", (0, 0, 0.43), 0.06, 0.08, tglass, verts=12),
          cyl("Jar_Cork", (0, 0, 0.49), 0.05, 0.06, cork, verts=10),
          cyl("Jar_Rim", (0, 0, 0.455), 0.07, 0.02, brass, verts=12),
          st,
          ghost("crowd_a", (-0.02, 0, 0.04), 180, 0.18, label="Jar_Ghost")]
    move_to(jo, jc)
    jc2 = new_coll("JAR_POUND")
    jo2 = [o.copy() for o in jo[:5]]
    for o in jo2: bpy.context.scene.collection.objects.link(o)
    jo2.append(ghost("crowd_b", (-0.02, 0, 0.04), 170, 0.17, label="Jar_Ghost2"))
    move_to(jo2, jc2)
    jc3 = new_coll("JAR_EMPTY")
    jo3 = [o.copy() for o in jo[:4]]
    for o in jo3: bpy.context.scene.collection.objects.link(o)
    move_to(jo3, jc3)

    def shelf_unit(name, x, y0, y1, facing, rows=6, z0=0.5, dz=0.75):
        L = y1 - y0
        for r in range(rows):
            z = z0 + r * dz
            box(f"{name}_B{r}", (x, (y0 + y1) / 2, z), (0.55, L, 0.06), wood)
            for k in range(int(L / 0.38)):
                if rnd.random() > 0.9: continue
                y = y0 + 0.2 + k * 0.38 + rnd.uniform(-0.04, 0.04)
                p = rnd.random()
                c = jc2 if p < 0.12 else (jc3 if p < 0.2 else jc)
                instance(c, (x + rnd.uniform(-0.08, 0.08), y, z + 0.03),
                         rot_z=(R(180) if facing > 0 else 0) + rnd.uniform(-0.3, 0.3), scale=rnd.uniform(0.85, 1.25))
        for k in range(int(L / 2.2) + 1):
            box(f"{name}_U{k}", (x, y0 + k * 2.2, z0 + rows * dz / 2 - 0.3), (0.6, 0.08, rows * dz + 0.5), wood)
        box(f"{name}_Back", (x - 0.3 * facing, (y0 + y1) / 2, z0 + rows * dz / 2 - 0.3), (0.05, L, rows * dz + 0.5), black)

    for sd in (-1, 1):
        for seg, (a, b) in enumerate(((-5.5, 4.5), (5.5, 13.5), (14.5, 22.5), (23.5, 30))):
            if sd > 0 and seg == 0: continue
            shelf_unit(f"SM_Shelf{sd}{seg}", 12.6 * sd, a, b, -sd, rows=7)
        shelf_unit(f"SM_Rack{sd}", 4.6 * sd, 19.5, 23.5, -sd, rows=5, z0=0.4, dz=0.7)
        light(f"SM_RackGlow{sd}", "AREA", (3.6 * sd, 21.5, 4.2), 250, AMBER, 3, rot=(0, R(-90 * sd), 0))
        for y in (0, 10, 19, 27):
            light(f"SM_ShelfWash{sd}{y}", "AREA", (11.0 * sd, y, 5.5), 300, (1.0, 0.55, 0.25), 4, rot=(0, R(70 * sd), 0))

    # ------------------------------------------------ main extraction machine
    mx, my = 0, 26
    cyl("MX_Dais", (mx, my, 0.3), 5.0, 0.6, stone_dk, verts=48)
    cyl("MX_DaisTrim", (mx, my, 0.62), 5.05, 0.06, brass, verts=48)
    for s in range(3):
        box(f"MX_Step{s}", (mx, my - 5.3 - s * 0.4, 0.1 + 0.1 * (2 - s)), (3.0, 0.4, 0.2 * (3 - s)), stone_dk)
    machine = import_prop("extraction_machine.glb", (mx, my + 1.6, 0.6), 7.5, R(180), "MX_Tripo")
    if machine: tint_prop(machine, (0.9, 0.75, 1.0))
    cx, cy = mx, my - 2.2
    rings = []
    for k, (Rr, tilt, spd) in enumerate([(2.4, (R(90), 0, 0), 1), (3.0, (R(70), R(20), 0), -1), (3.6, (R(105), R(-15), R(30)), 1)]):
        e = bpy.data.objects.new(f"MX_RingPivot{k}", None); sc.collection.objects.link(e)
        e.location = (cx, cy, 2.4); e.rotation_euler = tilt
        torus(f"MX_Ring{k}", (0, 0, 0), Rr, 0.2, brass).parent = e
        torus(f"MX_RingGlow{k}", (0, 0, 0), Rr - 0.22, 0.07, violet_glow).parent = e
        for j in range(10):
            a = j * 2 * math.pi / 10
            sphere(f"MX_Stud{k}{j}", (math.cos(a) * Rr, math.sin(a) * Rr, 0), 0.13, brass).parent = e
        e.keyframe_insert("rotation_euler", index=2, frame=1)
        e.rotation_euler.z += spd * R(360)
        e.keyframe_insert("rotation_euler", index=2, frame=240)
        rings.append(e)
    for e in rings:   # linear spin (Blender 5 layered actions: walk whatever fcurve API exists)
        try:
            ad = e.animation_data
            fcs = list(ad.action.fcurves) if hasattr(ad.action, "fcurves") else \
                [fc for l in ad.action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
            for fc in fcs:
                for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
        except Exception as ex:
            print("ring interp:", ex)
    box("MX_ChairSeat", (cx, cy, 1.2), (0.8, 0.75, 0.12), iron, bevel=0.03)
    box("MX_ChairBack", (cx, cy + 0.38, 2.1), (0.8, 0.12, 1.8), iron, bevel=0.03)
    box("MX_ChairHead", (cx, cy + 0.32, 3.1), (0.5, 0.25, 0.3), brass, bevel=0.04)
    for sd in (-1, 1):
        box(f"MX_ChairArm{sd}", (cx + 0.45 * sd, cy - 0.05, 1.6), (0.12, 0.8, 0.1), brass, bevel=0.02)
        box(f"MX_ChairArmLeg{sd}", (cx + 0.45 * sd, cy - 0.4, 1.4), (0.08, 0.08, 0.4), iron)
        box(f"MX_Strap{sd}", (cx + 0.45 * sd, cy - 0.1, 1.66), (0.15, 0.1, 0.03), mat("leather", (0.12, 0.06, 0.04), rough=0.7))
        cyl(f"MX_ChairLeg{sd}", (cx + 0.32 * sd, cy, 0.9), 0.06, 0.6, iron, verts=8)
    cyl("MX_ChairPost", (cx, cy, 0.85), 0.18, 0.5, brass, verts=16)
    cyl("MX_LampArm", (cx, cy + 0.6, 6.0), 0.12, 2.5, brass, rot=(R(30), 0, 0), verts=10)
    cyl("MX_LampHood", (cx, cy - 0.2, 5.0), 0.7, 0.6, brass, verts=24)
    cyl("MX_LampLens", (cx, cy - 0.2, 4.68), 0.55, 0.05, mat("lens", (1, 0.85, 0.6), emit=40), verts=24)
    light("MX_Beam", "SPOT", (cx, cy - 0.2, 4.6), 5000, (1, 0.85, 0.6), 0.15, spot=38, target=(cx, cy, 0.6))
    light("MX_Glow", "POINT", (cx, cy, 2.4), 3500, VIOLET, 1.5)
    light("MX_BackWash", "AREA", (mx, 29.5, 1.0), 2500, (0.9, 0.75, 1.0), 6, rot=(R(-70), 0, 0))
    for k in range(9):
        a = R(-60 + k * 15)
        px, py = mx + math.sin(a) * 4.2, my + 1.5 + math.cos(a) * 2.5
        cyl(f"MX_Pipe{k}", (px, py, 10.5), 0.18 + 0.06 * (k % 3), 20, rust if k % 2 else brass, verts=12)
        for z in (3, 9, 15):
            cyl(f"MX_PipeBand{k}{z}", (px, py, z), 0.3, 0.15, iron, verts=12)
    for sd in (-1, 1):
        for k in range(3):
            cyl(f"SM_WallPipe{sd}{k}", (12.9 * sd - k * 0.35 * sd, 14, 4.8 + k * 0.4), 0.12, 44, rust, rot=(R(90), 0, 0), verts=10)
        for y in (-2, 8, 18, 28):
            cyl(f"SM_Riser{sd}{y}", (12.7 * sd, y, 13.5), 0.16, 14, rust, verts=10)
    for i in range(24):
        x, y = rnd.uniform(-8, 8), rnd.uniform(-4, 30)
        L = rnd.uniform(3, 9)
        for j in range(int(L / 0.25)):
            torus(f"SM_Chain{i}_{j}", (x, y, 20.5 - j * 0.22), 0.07, 0.018, iron, rot=(R(90), 0, R(90 * (j % 2))))
        sphere(f"SM_Hook{i}", (x, y, 20.5 - L), 0.12, iron)

    for k, (x, y, z) in enumerate(((4.5, 2, 5.5), (4.5, 9, 5.5), (0.0, 16.6, 4.3), (-6, 12, 6))):
        cyl(f"SM_LampChain{k}", (x, y, (z + 20) / 2 + 0.4), 0.02, 20 - z, iron, verts=4)
        lantern_simple(f"SM_GoldLamp{k}", (x, y, z), 0.7, glow=GOLD, emit=25, shadow=(k == 3))
        light(f"SM_GoldLampL{k}", "SPOT", (x, y, z - 0.45), 900 if k != 2 else 600, GOLD, 0.1, spot=70, target=(x, y, 0))
        light(f"SM_GoldLampP{k}", "POINT", (x, y, z), 60, GOLD, 0.2)

    # ------------------------------------------------ Merchant's desk
    dx, dy = 0, 17
    desk = import_prop("merchant_desk.glb", (dx, dy + 0.1, 0), 1.1, R(90), "MD_Tripo")
    if desk: tint_prop(desk, (0.6, 0.45, 0.45))
    box("MD_TopBoard", (dx, dy, 1.17), (2.8, 1.2, 0.08), wood, bevel=0.02)
    for sd in (-1, 1):
        box(f"MD_Side{sd}", (dx + 1.3 * sd, dy, 0.58), (0.15, 1.1, 1.1), wood)
    box("MD_Front", (dx, dy - 0.55, 0.6), (2.5, 0.08, 1.0), wood)
    box("MD_Cloth", (dx, dy - 0.2, 1.215), (1.6, 0.7, 0.01), mat("green_felt", (0.04, 0.14, 0.1), rough=0.9))
    paper = mat("MD_Paper", (0.75, 0.66, 0.48), rough=0.8)
    inkm = mat("ink", (0.05, 0.03, 0.02))
    for sd in (-1, 1):
        box(f"MD_LedgerPage{sd}", (dx - 0.25 + 0.17 * sd, dy - 0.25, 1.24), (0.32, 0.44, 0.02), paper, rot=(0, R(-5 * sd), 0))
        for ln in range(7):
            box(f"MD_Ink{sd}{ln}", (dx - 0.25 + 0.17 * sd, dy - 0.42 + ln * 0.055, 1.252), (0.25, 0.006, 0.002), inkm, rot=(0, R(-5 * sd), 0))
    box("MD_LedgerCover", (dx - 0.25, dy - 0.25, 1.226), (0.72, 0.48, 0.015), mat("ledger_lth", (0.25, 0.05, 0.04), rough=0.6))
    cyl("MD_Quill", (dx + 0.05, dy - 0.1, 1.3), 0.006, 0.35, paper, rot=(R(70), 0, R(30)), verts=6)
    cyl("MD_Inkwell", (dx + 0.12, dy + 0.05, 1.26), 0.04, 0.07, mat("inkglass", (0.02, 0.02, 0.04), rough=0.1), verts=12)
    coin = mat("MD_Coin", (1.0, 0.7, 0.25), rough=0.25, metal=1)
    for st in range(6):
        x0, y0 = dx + 0.3 + rnd.uniform(0, 0.6), dy - 0.35 + rnd.uniform(0, 0.5)
        for c in range(rnd.randint(3, 11)):
            cyl(f"MD_Coin{st}_{c}", (x0, y0, 1.225 + c * 0.012), 0.025, 0.01, coin, verts=12)
    for c in range(30):
        cyl(f"MD_Spill{c}", (dx + rnd.uniform(0.1, 1.1), dy + rnd.uniform(-0.45, 0.4), 1.225), 0.025, 0.01, coin, verts=12)
    box("MD_Tray", (dx - 0.85, dy - 0.15, 1.24), (0.35, 0.25, 0.03), mat("tray_velvet", (0.2, 0.03, 0.08), rough=0.9))
    for r_ in range(8):
        p = (dx - 0.97 + (r_ % 4) * 0.08, dy - 0.2 + (r_ // 4) * 0.1)
        torus(f"MD_Ring{r_}", (*p, 1.27), 0.022, 0.006, coin, rot=(R(80), 0, 0))
        sphere(f"MD_Gem{r_}", (*p, 1.296), 0.009, mat(f"gem{r_}", [(0.8, 0.05, 0.1), (0.1, 0.8, 0.3), (0.2, 0.3, 1.0)][r_ % 3], rough=0.05, emit=1.5))
    cyl("MD_ScalePost", (dx + 0.95, dy + 0.3, 1.5), 0.02, 0.55, brass, verts=8)
    box("MD_ScaleBeam", (dx + 0.95, dy + 0.3, 1.76), (0.5, 0.02, 0.02), brass)
    for sd in (-1, 1):
        cyl(f"MD_ScalePan{sd}", (dx + 0.95 + 0.23 * sd, dy + 0.3, 1.5 + 0.04 * sd), 0.09, 0.015, brass, verts=16)
    lantern_simple("MD_Lamp", (dx - 0.9, dy + 0.25, 1.55), 0.5, glow=GOLD, emit=30)
    light("MD_LampL", "POINT", (dx - 0.9, dy + 0.0, 1.45), 160, GOLD, 0.1)
    light("MD_UnderKey", "AREA", (dx, dy - 0.3, 1.3), 120, GOLD, 0.8)
    merch_cl = mat("Merch_Coat", (0.05, 0.03, 0.06), rough=0.5)
    person("merchant", (dx, dy + 0.9, 0), -90, hunch=0)
    box("MD_Chair", (dx, dy + 1.3, 1.3), (0.8, 0.1, 1.6), mat("merch_chair", (0.25, 0.05, 0.08), rough=0.5), bevel=0.05)

    # ------------------------------------------------ crates
    cc = new_coll("CRATE")
    co = [box("Crate_Body", (0, 0, 0.4), (0.9, 0.7, 0.8), crate_w, bevel=0.015)]
    for z in (0.08, 0.72):
        co.append(box(f"Crate_Slat{z}", (0, -0.36, z), (0.92, 0.04, 0.1), wood))
    for x in (-0.42, 0.42):
        co.append(box(f"Crate_Post{x}", (x, -0.36, 0.4), (0.08, 0.04, 0.8), wood))
    co.append(text("Crate_Txt1", "UPPER CITY", (0, -0.385, 0.48), 0.11, stencil, extrude=0.002))
    co.append(text("Crate_Txt2", "LUMIERE JEWELLERS", (0, -0.385, 0.33), 0.075, stencil, extrude=0.002))
    co.append(box("Crate_Seal", (0.32, -0.38, 0.6), (0.08, 0.01, 0.08), mat("wax_seal", (0.6, 0.05, 0.05), rough=0.4)))
    move_to(co, cc)
    for (x, y, z, rz) in [(8.2, 3.0, 0, 0.05), (9.2, 3.1, 0, -0.08), (10.2, 2.9, 0, 0.1), (8.7, 3.05, 0.8, -0.04),
                          (9.7, 3.0, 0.8, 0.06), (9.2, 3.1, 1.6, 0.0), (8.4, 4.2, 0, 1.6), (10.5, 4.6, 0, 0.0),
                          (8.3, 6.4, 0, 0.12), (9.4, 6.5, 0, -0.03), (8.8, 6.45, 0.8, 0.05), (10.4, 7.6, 0, 0.0),
                          (10.4, 7.6, 0.8, 0.1), (11.4, 4.0, 0, 0), (11.4, 4.0, 0.8, 0.2), (11.4, 5.2, 0, -0.1)]:
        instance(cc, (x, y, z), rot_z=rz)
    box("Crate_Open", (7.4, 5.0, 0.35), (0.9, 0.7, 0.7), crate_w)
    box("Crate_Straw", (7.4, 5.0, 0.68), (0.8, 0.6, 0.06), mat("straw", (0.6, 0.45, 0.2), rough=1))
    instance(jc, (7.35, 5.0, 0.62), rot_z=R(90), scale=1.4)
    box("Crate_Lid", (6.8, 4.5, 0.03), (0.95, 0.75, 0.05), crate_w, rot=(0, 0, 0.4))
    text("Crate_LidTxt", "UPPER CITY - LUMIERE JEWELLERS", (6.8, 4.5, 0.06), 0.06, stencil, rot=(0, 0, 0.4), extrude=0.002)
    person("pedestrian", (7.4, 5.75, 0), -90, hunch=30)
    light("SM_CrateLamp", "SPOT", (7.8, 4.5, 6), 900, GOLD, 0.2, spot=40, target=(7.6, 5, 0))

    # ------------------------------------------------ secondary extraction stations
    for k, (x, y) in enumerate(((-5.5, 9.5), (2.4, 9.5), (-5.5, 3.0))):
        cyl(f"ST_Base{k}", (x, y, 0.15), 1.4, 0.3, stone_dk, verts=24)
        box(f"ST_Seat{k}", (x, y, 0.8), (0.6, 0.6, 0.08), iron)
        box(f"ST_Back{k}", (x, y + 0.3, 1.4), (0.6, 0.08, 1.3), iron)
        torus(f"ST_Ring{k}", (x, y, 1.6), 1.2, 0.07, brass, rot=(R(80), R(10 * k), 0))
        torus(f"ST_RingG{k}", (x, y, 1.6), 1.12, 0.025, violet_glow, rot=(R(80), R(10 * k), 0))
        light(f"ST_Glow{k}", "POINT", (x, y, 1.6), 200, VIOLET, 0.5)
        person(CROWD[(k + 2) % 8], (x, y + 0.05, 0.3), -90, hunch=30)

    # ------------------------------------------------ queue of desperate people
    qpts = [(5, -1.8), (5.1, -0.9), (4.9, 0.1), (5.0, 1.0), (5.2, 2.0), (4.9, 3.0), (5.0, 4.0), (5.1, 5.1),
            (4.8, 6.1), (5.0, 7.2), (4.7, 8.3), (4.4, 9.4), (4.0, 10.5), (3.4, 11.5), (2.7, 12.5)]
    cloths = [mat(f"Q_cl{i}", c, rough=0.95) for i, c in enumerate(
        [(0.10, 0.10, 0.13), (0.14, 0.11, 0.09), (0.07, 0.08, 0.11), (0.16, 0.14, 0.16), (0.09, 0.07, 0.06)])]
    skin = mat("Q_skin", (0.22, 0.15, 0.13), rough=0.7)
    for i, (x, y) in enumerate(qpts):
        child = rnd.random() < 0.15
        person(CROWD[(i * 3) % 8], (x + rnd.uniform(-0.15, 0.15), y, 0), 90 + rnd.uniform(-25, 25), 0.7 if child else rnd.uniform(0.92, 1.08), hunch=30)
    for k in range(8):
        y = -1 + k * 1.6
        cyl(f"Q_Post{k}", (6.0, y, 0.5), 0.05, 1.0, brass, verts=8)
        sphere(f"Q_PostTop{k}", (6.0, y, 1.02), 0.07, brass)
        if k: cyl(f"Q_Rope{k}", (6.0, y - 0.8, 0.85), 0.025, 1.6, mat("rope", (0.35, 0.05, 0.08), rough=0.9), rot=(R(90), 0, 0), verts=6)

    # ------------------------------------------------ stand-ins
    rust_scarf = mat("Elias_Scarf", (0.75, 0.22, 0.05), rough=0.9)
    person("mara", (0.3, 15.7, 0), 90, hunch=5)
    person("elias", (-0.5, 15.5, 0), 80, hunch=0)
    person("crowd_a", (3.2, 5.8, 0), 235, hunch=30, label="HollowWoman")
    light("SM_HollowTop", "SPOT", (3.2, 5.8, 9), 1800, (0.85, 0.9, 1.0), 0.05, spot=20, target=(3.2, 5.8, 0))
    md_ = person("mara", (5.2, -3.4, 1.2), 90, hunch=0)
    ed_ = person("elias", (4.6, -3.3, 1.2), 90, hunch=0)

    giant = ghost("crowd_a", (cx - 0.4, 30.7, 0.6), -90, 6.5, label="Shadow_MaraGiant", flat=0.05)
    elias_floor = shadow_cutout("Shadow_EliasFloor", (1.75, 10.2, 0.01), 2.2, ghost_mat(), rot=(0, 0, R(160)))
    light("SM_Pool240", "SPOT", (2, 10, 12), 6000, (1, 0.75, 0.4), 0.05, spot=22, target=(2, 10, 0))

    fog_box("SM_GroundHaze", (0, 12, 0.6), (24, 40, 1.2), 0.06, (0.55, 0.45, 0.9))
    particles_scatter((0, 14, 7), (20, 36, 13), 350, mat("SM_Motes", (0.7, 0.55, 1.0), emit=0.8), 0.005)
    light("SM_TealRimL", "AREA", (-10, 6, 12), 1200, TEAL, 8, rot=(R(60), 0, R(-110)))
    light("SM_TealRimR", "AREA", (10, 22, 12), 1000, TEAL, 8, rot=(R(60), 0, R(110)))
    light("SM_Fill", "AREA", (0, 8, 19), 500, (0.45, 0.35, 0.9), 20)

    # crowd milling between stations / along shelves (dark silhouettes, tiny for scale)
    for i in range(28):
        x, y = rnd.uniform(-8, 8), rnd.uniform(-1, 22)
        if abs(x - 5) < 1.2 or (abs(x) < 2 and 14 < y < 20) or (-1 < x < 4.5 and 1 < y < 8) or (1 < x < 3 and 8 < y < 12): continue
        person(CROWD[i % 8], (x, y, 0), math.degrees(math.atan2(26 - y, -x)) + rnd.uniform(-60, 60), rnd.uniform(0.92, 1.08), hunch=rnd.choice((0, 10, 20)))
    # shadows only from key lights (EEVEE shadow pool + render time)
    keep = ("SM_Shaft", "MX_Beam", "MD_UnderKey", "SM_Pool240", "SM_HollowTop", "SM_GoldLampL", "SM_CrateLamp", "MX_BackWash")
    for o in sc.objects:
        if o.type == "LIGHT" and not o.name.startswith(keep):
            o.data.use_shadow = False
    fg_beam = box("FG_Beam130", (0.5, -5.2, 12.6), (9, 0.35, 0.45), black, rot=(0, R(-6), R(4)))
    fg_rail = box("FG_Rail140", (1.2, 3.4, 1.0), (1.5, 0.06, 0.06), iron, rot=(0, 0, R(-50)))
    fg_gear = torus("FG_Gear200", (3.6, 15.0, 0.5), 0.6, 0.12, iron, rot=(R(80), 0, R(20)))
    fg_chain = cyl("FG_Chain170", (0.15, 15.8, 1.6), 0.015, 3.0, iron, verts=6)
    cams = {
        "130": add_cam("CAM_130", (1.5, -6.6, 11.5), (0.0, 22.0, 1.5), 22),
        "140": add_cam("CAM_140", (0.6, 2.6, 1.5), (3.4, 6.4, 1.1), 35, 2.8, 4.6),
        "150": add_cam("CAM_150", (-0.45, 15.1, 0.95), (0.0, 18.0, 2.5), 18, 4, 3.0),
        "160": add_cam("CAM_160", (-0.55, 18.75, 1.95), (0.3, 15.7, 1.45), 50, 2.8, 3.1),
        "170": add_cam("CAM_170", (0.35, 15.3, 1.3), (0.0, 17.9, 1.85), 85, 2.0, 2.7),
        "180": add_cam("CAM_180", (0.24, 16.65, 1.56), (0.3, 15.75, 1.55), 100, 2.0, 0.9),
        "190": add_cam("CAM_190", (0.9, 23.3, 2.2), (0.4, 23.7, 1.55), 50, 2.8, 0.85),
        "200": add_cam("CAM_200", (3.5, 13.5, 1.4), (0.0, 27.0, 5.0), 24),
        "210": add_cam("CAM_210", (-0.25, 16.6, 1.95), (-0.25, 16.8, 1.2), 50, 2.8, 0.8),
        "220": add_cam("CAM_220", (0.5, 14.9, 1.2), (0.0, 18.0, 1.75), 35, 2.8, 3.2),
        "230": add_cam("CAM_230", (6.3, 3.6, 2.9), (7.5, 5.2, 0.6), 35, 4, 2.6),
        "240": add_cam("CAM_240", (2.1, 9.6, 15.5), (2.0, 10.0, 0), 28),
    }
    show = {"130": [fg_beam, md_, ed_], "140": [fg_rail], "200": [giant, fg_gear],
            "170": [fg_chain], "240": [elias_floor]}
    sc.camera = cams["130"]
    sc.frame_set(60)
    return sc, cams, show


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    only = argv[argv.index("--only") + 1].split(",") if "--only" in argv else None
    sc, cams, show = build()
    save(os.path.join(HERE, "shadow_market.blend"))
    if "--norender" not in argv:
        os.makedirs(OUT, exist_ok=True)
        render_shots(cams, OUT, "shadow_market", only, show)
