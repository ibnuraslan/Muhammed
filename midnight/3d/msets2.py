"""Midnight sets, part 2+: LAB (1950s research lab), OFFICE (CIA office / deputy director's office / meeting room),
INTERRO (interrogation room), MAPUS / MAPW (3D US and world maps), and period props reused across the film
(filing cabinets, typewriter, rotary telephone, cathedral radio, desk flag, glassware)."""
import math, json, os, random
import bpy, bmesh
from mathutils import Vector
import mk, props as PR, msets as MS
from mk import V, box, cyl, mat, plane, lathe, sphere, group


# ================================================================================================== period props
def flask(name, loc, kind="erlenmeyer", fill=0.35, liq=(0.55, 0.75, 0.85), s=1.0):
    g = mk.glass(name + "_g", (0.95, 0.96, 0.95), 0.01)
    if kind == "erlenmeyer":
        prof = [(0.0, 0.0), (0.06, 0.0), (0.062, 0.006), (0.022, 0.13), (0.02, 0.17), (0.023, 0.175), (0.0195, 0.175), (0.0175, 0.13), (0.056, 0.008), (0.0, 0.006)]
    elif kind == "beaker":
        prof = [(0.0, 0.0), (0.04, 0.0), (0.041, 0.005), (0.042, 0.11), (0.046, 0.115), (0.04, 0.113), (0.038, 0.006), (0.0, 0.004)]
    else:  # reagent bottle
        prof = [(0.0, 0.0), (0.035, 0.0), (0.036, 0.005), (0.036, 0.1), (0.016, 0.12), (0.014, 0.14), (0.0, 0.14)]
        g = mk.glass(name + "_amber", (0.55, 0.28, 0.08), 0.03)
    o = [lathe(name, [(r * s, z * s) for r, z in prof], g, loc)]
    if fill and kind != "bottle":
        top = 0.006 + fill * (0.1 if kind == "beaker" else 0.08)
        rr = 0.036 if kind == "beaker" else 0.05 - 0.25 * top
        o.append(lathe(name + "_l", [(0.0, 0.007 * s), (rr * s, 0.007 * s), (rr * s * 0.98, top * s), (0.0, top * s)], mk.liquid(name + "_lq", liq), loc))
    if kind == "bottle":
        o.append(lathe(name + "_stop", [(0.0, 0.138 * s), (0.016 * s, 0.138 * s), (0.017 * s, 0.155 * s), (0.0, 0.16 * s)], mat("stopper", (0.08, 0.06, 0.05), 0.4), loc))
    return o


def filing_cabinet(name, loc, rz=0.0, drawers=4, open_drawer=-1, col=(0.32, 0.34, 0.3)):
    """1950s four-drawer steel filing cabinet: label holders, recessed pulls; one drawer can be pulled open with
    hanging folders inside."""
    steel = mat(name + "_steel", col, 0.38, 0.65, coat=0.2)
    chrome = mat("chrome", (0.8, 0.8, 0.78), 0.12, 1.0)
    W, D, H = 0.47, 0.66, 1.33
    o = [box(name + "_body", (0, 0, H / 2), (W, D, H), steel, bevel=0.008)]
    dh = (H - 0.06) / drawers
    for i in range(drawers):
        z = 0.03 + dh * (i + 0.5)
        dy = -0.4 if i == open_drawer else 0.0
        o.append(box(name + f"_front{i}", (0, -D / 2 - 0.008 + dy, z), (W - 0.03, 0.016, dh - 0.02), steel, bevel=0.006))
        o.append(box(name + f"_pull{i}", (0, -D / 2 - 0.022 + dy, z - 0.03), (0.13, 0.02, 0.025), chrome, bevel=0.005))
        o.append(box(name + f"_label{i}", (0, -D / 2 - 0.018 + dy, z + 0.07), (0.08, 0.006, 0.035), chrome, bevel=0.002))
        o.append(box(name + f"_card{i}", (0, -D / 2 - 0.0205 + dy, z + 0.07), (0.07, 0.002, 0.026), mat("label_card", (0.85, 0.82, 0.72), 0.7)))
        if i == open_drawer:
            o.append(box(name + f"_tray{i}", (0, -D / 2 + 0.2 + dy, z - 0.02), (W - 0.06, 0.4, dh - 0.06), steel))
            manila = mat("manila", (0.72, 0.56, 0.32), 0.75)
            for k in range(14):
                o.append(box(name + f"_fold{i}{k}", (0, -D / 2 + 0.03 + dy + k * 0.026, z + 0.02), (W - 0.09, 0.004, dh - 0.07), manila, rot=(0.08 * math.sin(k), 0, 0)))
    return group(name, o, loc, math.radians(rz))


def typewriter(name, loc, rz=0.0, paper=True, img=None):
    """Portable 1950s typewriter: body with bevelled shell, four stepped rows of round keys, space bar, platen,
    carriage return lever, paper with typed lines (generic)."""
    body = mat("tw_body", (0.05, 0.055, 0.05), 0.35, 0.3, coat=0.6)
    key = mat("tw_key", (0.02, 0.02, 0.02), 0.3, coat=0.5); rim = mat("chrome", (0.8, 0.8, 0.78), 0.12, 1.0)
    keytop = mat("tw_keytop", (0.85, 0.83, 0.76), 0.4)
    o = [box(name + "_base", (0, 0, 0.04), (0.32, 0.3, 0.08), body, bevel=0.02),
         box(name + "_hood", (0, 0.06, 0.1), (0.3, 0.16, 0.06), body, bevel=0.025),
         box(name + "_deck", (0, -0.06, 0.075), (0.3, 0.16, 0.03), body, rot=(-0.25, 0, 0), bevel=0.01)]
    for r in range(4):
        n = 11 - (r % 2)
        for k in range(n):
            x = -0.125 + k * 0.025 + (0.0125 if r % 2 else 0)
            y = -0.115 + r * 0.03; z = 0.085 + r * 0.008
            o.append(cyl(name + f"_k{r}{k}", (x, y, z), (x, y, z + 0.008), 0.0085, rim, 16))
            o.append(cyl(name + f"_t{r}{k}", (x, y, z + 0.008), (x, y, z + 0.0095), 0.0075, keytop, 16))
            o.append(cyl(name + f"_s{r}{k}", (x, y, z - 0.012), (x, y, z), 0.002, key, 8))
    o.append(box(name + "_space", (0, -0.14, 0.08), (0.16, 0.012, 0.008), keytop, bevel=0.003))
    o.append(cyl(name + "_platen", (-0.17, 0.1, 0.14), (0.17, 0.1, 0.14), 0.022, key, 32))
    for x in (-0.18, 0.18):
        o.append(cyl(name + f"_knob{x}", (x, 0.1, 0.14), (x + (0.02 if x > 0 else -0.02), 0.1, 0.14), 0.02, key, 24, bevel=0.003))
    o.append(cyl(name + "_lever", (-0.17, 0.08, 0.17), (-0.24, 0.0, 0.19), 0.004, rim, 8))
    if paper:
        sheet = PR.paper_sheet(name + "_paper", (0, 0.14, 0.24), 0.216, 0.2, img=img, rot=(math.radians(80), 0, 0), curl=0.0)
        o.append(sheet)
    return group(name, o, loc, math.radians(rz))


def telephone(name, loc, rz=0.0):
    """Black bakelite rotary desk telephone (model-500 style shape, generic)."""
    bak = mat("bakelite", (0.02, 0.02, 0.02), 0.25, coat=0.8)
    dial = mat("dial_plate", (0.75, 0.75, 0.72), 0.3, 0.8)
    o = [box(name + "_base", (0, 0, 0.045), (0.22, 0.24, 0.09), bak, bevel=0.035),
         cyl(name + "_dial", (0, -0.06, 0.08), (0, -0.07, 0.095), 0.055, dial, 48)]
    for k in range(10):
        a = math.radians(60 + k * 27)
        o.append(cyl(name + f"_h{k}", (math.cos(a) * 0.04, -0.065 + math.sin(a) * 0.04 * 0.2, 0.096), (math.cos(a) * 0.04, -0.065 + math.sin(a) * 0.04 * 0.2, 0.099), 0.008, bak, 12))
    o.append(box(name + "_cradle", (0, 0.03, 0.1), (0.2, 0.05, 0.03), bak, bevel=0.012))
    hs = [box(name + "_hs_bar", (0, 0.03, 0.14), (0.2, 0.035, 0.03), bak, bevel=0.014)]
    for x in (-0.095, 0.095):
        hs.append(sphere(name + f"_cup{x}", (x, 0.03, 0.125), 0.035, bak, scale=(1, 1, 0.7)))
    o += hs
    PR.cable(name + "_cord", [V(loc) + V((0.1, 0.1, 0.03)), V(loc) + V((0.2, 0.2, 0.0)), V(loc) + V((0.25, 0.1, 0.0))], r=0.003)
    return group(name, o, loc, math.radians(rz))


def cathedral_radio(name, loc, rz=0.0):
    """1940s-50s cathedral-style table radio: arched walnut cabinet, cloth grille with fretwork, glowing dial."""
    wood = mk.tex_mat("dark_wood", 1.0, tint=(0.6, 0.42, 0.28))
    cloth = mk.tex_mat("quatrefoil_jacquard_fabric", 4.0, tint=(0.55, 0.42, 0.25))
    prof = []
    for i in range(25):
        a = math.pi * i / 24
        prof.append((0.17 * math.cos(a), 0.22 + 0.17 * math.sin(a)))
    pts = [(0.17, 0.0)] + prof + [(-0.17, 0.0)]
    o = [PR._poly_obj(name + "_cab", pts, -0.1, 0.1, wood, bevel=0.01)]
    o[0].rotation_euler.x = math.radians(90)
    inner = [(x * 0.78, 0.06 + (y) * 0.78) for x, y in pts]
    g = PR._poly_obj(name + "_grille", inner, -0.104, -0.1, cloth, bevel=0.0)
    g.rotation_euler.x = math.radians(90); o.append(g)
    for k in range(5):
        b = box(name + f"_fret{k}", (-0.08 + k * 0.04, -0.106, 0.22), (0.012, 0.006, 0.2), wood, bevel=0.003); o.append(b)
    o.append(box(name + "_dial", (0, -0.104, 0.05), (0.12, 0.006, 0.035), mk.emission("radio_dial", (1.0, 0.65, 0.25), 4.0), bevel=0.004))
    for x in (-0.1, 0.1):
        o.append(cyl(name + f"_knob{x}", (x, -0.1, 0.05), (x, -0.125, 0.05), 0.018, wood, 24, bevel=0.003))
    return group(name, o, loc, math.radians(rz))


def desk_flag(name, loc, rz=0.0, h=1.9):
    """A US flag on an indoor pole with gold finial (folded drape)."""
    import numpy as np
    path = os.path.join(mk.HERE, "data", "tex", "us_flag.png")
    if not os.path.exists(path):
        from PIL import Image, ImageDraw
        W, Hh = 1900, 1000; im = Image.new("RGB", (W, Hh), (240, 236, 225)); d = ImageDraw.Draw(im)
        for i in range(13):
            if i % 2 == 0:
                d.rectangle([0, i * Hh / 13, W, (i + 1) * Hh / 13], fill=(160, 28, 40))
        d.rectangle([0, 0, W * 0.4, Hh * 7 / 13], fill=(30, 40, 90))
        for r in range(9):
            for c in range(11 if r % 2 == 0 else 10):
                if (r % 2 == 0 and c % 2 == 0) or (r % 2 == 1 and c % 2 == 1):
                    x = (c + 0.5) * W * 0.4 / 12 + 8; y = (r + 0.5) * Hh * 7 / 13 / 9
                    d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(240, 236, 225))
        im.save(path)
    pole = mat("flag_pole", (0.25, 0.16, 0.08), 0.4); gold = mat("brass", (0.8, 0.6, 0.3), 0.25, 1.0)
    o = [cyl(name + "_pole", (0, 0, 0), (0, 0, h), 0.016, pole), sphere(name + "_ball", (0, 0, h + 0.03), 0.035, gold),
         lathe(name + "_base", [(0.0, 0.0), (0.18, 0.0), (0.15, 0.04), (0.03, 0.08), (0.0, 0.08)], gold)]
    bm = bmesh.new(); nx, nz = 40, 20; fw, fh = 0.9, 1.15
    vs = [[bm.verts.new((0.02 + fw * i / nx * (0.55 + 0.45 * (1 - j / nz) * 0.2), 0.06 * math.sin(i / nx * 9) * (i / nx), h - 0.05 - fh * j / nz)) for i in range(nx + 1)] for j in range(nz + 1)]
    for j in range(nz):
        for i in range(nx):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    me = bpy.data.meshes.new(name + "_cloth"); bm.to_mesh(me); bm.free()
    uv = me.uv_layers.new()
    for l in me.loops:
        v = me.vertices[l.vertex_index].co; uv.data[l.index].uv = (v.x / fw, (v.z - (h - 0.05 - fh)) / fh)
    cl = bpy.data.objects.new(name + "_cloth", me); bpy.context.collection.objects.link(cl)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mk.print_fabric(name + "_flagm", path, scale=1.0, rough=0.8, sheen=0.6)); mk.solidify(cl, 0.003)
    o.append(cl)
    return group(name, o, loc, math.radians(rz))


def file_stack(name, loc, n=5, rz=0.0, red_bar=False):
    manila = mat("manila", (0.72, 0.56, 0.32), 0.75); paper = mat("paper_white", (0.86, 0.84, 0.78), 0.8)
    o = []
    random.seed(len(name))
    for i in range(n):
        a = random.uniform(-0.08, 0.08)
        o.append(box(name + f"_f{i}", (random.uniform(-0.01, 0.01), random.uniform(-0.01, 0.01), 0.004 + i * 0.011), (0.24, 0.31, 0.006), manila, rot=(0, 0, a), bevel=0.001))
        o.append(box(name + f"_p{i}", (0.004, 0.0, 0.0085 + i * 0.011), (0.22, 0.29, 0.003), paper, rot=(0, 0, a + 0.02)))
    if red_bar:
        o.append(box(name + "_bar", (0, 0.1, 0.012 + (n - 1) * 0.011), (0.2, 0.03, 0.0015), mat("classif_red", mk.RED, 0.5)))
    return group(name, o, loc, math.radians(rz))


# ================================================================================================== LAB
def lab(people_free=True):
    """A 1950s pharmacology lab: white tiled walls, linoleum, two long benches with slate tops and wooden
    cabinets, glassware, brass microscope, burner, reagent shelves, a volunteer's armchair by a side table."""
    S = {}
    tiles = mk.tex_mat("long_white_tiles", 1.2, tint=(0.82, 0.84, 0.8)); lino = mk.tex_mat("old_linoleum_flooring_01", 1.5, tint=(0.7, 0.72, 0.68))
    slate = mat("slate_top", (0.04, 0.045, 0.045), 0.25, coat=0.5); cab = mk.tex_mat("wood_cabinet_worn_long", 1.0, tint=(0.75, 0.6, 0.45))
    brass = mat("brass", (0.8, 0.6, 0.3), 0.25, 1.0)
    S["floor"] = box("lab_floor", (0, 0, -0.03), (7.0, 6.0, 0.06), lino)
    S["walls"] = [box("lab_wall_b", (0, 2.6, 1.5), (7.0, 0.15, 3.0), tiles), box("lab_wall_l", (-3.4, 0, 1.5), (0.15, 5.4, 3.0), tiles)]
    for nm, x0, y0, ln, rz in (("bench_a", -0.6, 2.15, 4.2, 0), ("bench_b", -2.95, -0.3, 3.4, 90)):
        g = [box(nm + "_top", (0, 0, 0.91), (ln, 0.75, 0.05), slate, bevel=0.01), box(nm + "_cab", (0, 0.02, 0.45), (ln - 0.05, 0.68, 0.86), cab, bevel=0.005)]
        for k in range(int(ln / 0.6)):
            x = -ln / 2 + 0.3 + k * 0.6
            g.append(box(nm + f"_door{k}", (x, -0.33, 0.45), (0.56, 0.02, 0.78), cab, bevel=0.008))
            g.append(cyl(nm + f"_knob{k}", (x + 0.2, -0.34, 0.7), (x + 0.2, -0.36, 0.7), 0.012, brass, 16))
        mk.group(nm, g, (x0, y0, 0), math.radians(rz))
    # reagent shelf above the back bench
    wood = mk.tex_mat("wood_table_worn", 1.0)
    for z in (1.55, 1.95):
        box(f"shelf{z}", (-0.6, 2.42, z), (3.6, 0.28, 0.03), wood, bevel=0.004)
        for k in range(14):
            PR.lathe if False else None
            flask(f"rb{z}{k}", (-2.2 + k * 0.24, 2.42, z + 0.015), "bottle")
    top = 0.935
    S["bench_top"] = top
    S["microscope"], _ = mk.asset("vintage_microscope", (0.6, 2.05, top), rz=200, height=0.36)
    S["chem"], _ = mk.asset("chemistry_set", (-1.2, 2.1, top), rz=0, width=0.9)
    S["burner"], _ = mk.asset("bunsen_burner", (-0.2, 2.0, top), height=0.17)
    for i, (k, x) in enumerate((("erlenmeyer", 0.15), ("beaker", 0.3), ("erlenmeyer", 1.1), ("beaker", 1.25))):
        flask(f"fl{i}", (x, 1.95, top), k, fill=0.4)
    PR.ampoules("lab_amp", (1.45, 2.05, top), n=6, rz=10)
    S["clipboard"], _ = mk.asset("clipboard", (-0.55, 1.95, top), rz=10, height=0.03)
    # volunteer's corner
    S["vol_chair"], _ = mk.asset("GreenChair_01", (0.9, 0.2, 0), rz=200, height=1.05)
    S["vol_table"], st = mk.asset("side_table_01", (1.55, 0.35, 0), height=0.6)
    stt = mk.dims(st)[1].z; S["vol_table_top"] = stt
    cup = lathe("paper_cup", [(0.0, 0.0), (0.026, 0.0), (0.036, 0.085), (0.034, 0.085), (0.024, 0.003), (0.0, 0.003)], mat("cup_paper", (0.88, 0.86, 0.8), 0.7), (1.5, 0.3, stt))
    S["cup"] = cup
    S["form"] = PR.paper_sheet("consent_form", (1.62, 0.42, stt + 0.002), 0.18, 0.23, rot=(0, 0, 0.3), col=(0.86, 0.84, 0.78))
    S["lamp"] = mk.asset("hanging_industrial_lamp", (0.0, 1.2, 1.6), height=1.36)[0]
    S["lamp_light"] = mk.spot("lab_lamp", (0.0, 1.2, 1.7), (0.3, 1.0, 0.0), 500, (1.0, 0.93, 0.8), size_deg=80, blend=0.6)
    mats = set()
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith(("lab_", "bench", "shelf")):
            for sl in o.material_slots:
                mats.add(sl.material)
    mk.fade_to_void([m for m in mats if m], center=(-0.5, 0.8), r0=3.4, r1=5.6)
    return S


# ================================================================================================== OFFICE
def office(kind="cia", window=False):
    """A 1950s government office (CIA, Washington): wood-panelled walls, parquet, steel desk with green banker's lamp,
    rotary phone, typewriter on a return, filing cabinets, flag, window with blinds (cool night outside).
    kind: 'cia' (working office), 'director' (larger desk, flag, bookcase), 'meeting' (long table, 8 chairs)."""
    S = {}
    panel = mk.tex_mat("wooden_panels", 1.4, tint=(0.62, 0.48, 0.36)); floor = mk.tex_mat("herringbone_concrete_tile", 1.0, tint=(0.5, 0.38, 0.28)) \
        if False else mk.tex_mat("wood_floor", 1.6, tint=(0.7, 0.55, 0.4))
    plaster = mk.tex_mat("painted_plaster_wall", 1.5, tint=(0.72, 0.68, 0.58))
    S["floor"] = box("off_floor", (0, 0, -0.03), (6.4, 5.6, 0.06), floor)
    S["rug"] = box("off_rug", (0, -0.3, 0.004), (3.2, 2.4, 0.008), mk.tex_mat("quatrefoil_jacquard_fabric", 2.5, tint=(0.35, 0.16, 0.12)), bevel=0.003)
    box("off_wall_b_low", (0, 2.6, 0.6), (6.4, 0.15, 1.2), panel); box("off_wall_b_up", (0, 2.6, 2.0), (6.4, 0.15, 1.6), plaster)
    box("off_dado_b", (0, 2.51, 1.21), (6.4, 0.04, 0.05), panel, bevel=0.01)
    box("off_wall_l_low", (-3.2, 0, 0.6), (0.15, 5.4, 1.2), panel); box("off_wall_l_up", (-3.2, 0, 2.0), (0.15, 5.4, 1.6), plaster)
    box("off_dado_l", (-3.11, 0, 1.21), (0.04, 5.4, 0.05), panel, bevel=0.01)
    if window:
        box("off_win_wall_a", (1.75, 2.6, 1.4), (0.1, 0.1, 0.1), plaster)
        S["window"] = PR.window("off_window", (1.6, 2.6, 0), rz=180, w=1.2, h=1.5, sill=0.9, glow=(0.35, 0.45, 0.7), glow_str=0.6, curtains=False, show_neon=True)
    S["portrait"], _ = mk.asset("hanging_picture_frame_02", (-1.2, 2.51, 1.7), rz=0, height=0.7)
    if kind in ("cia", "director"):
        S["desk"], dm = mk.asset("metal_office_desk", (0, 0.9, 0), rz=180, height=0.76) if kind == "cia" else mk.asset("WoodenTable_03", (0, 0.9, 0), rz=180, height=0.78)
        top = mk.dims(dm)[1].z; S["top"] = top
        S["chair"], _ = mk.asset("GreenChair_01", (0, 1.65, 0), rz=180, height=1.05)
        for x in (-0.55, 0.55):
            mk.asset("dining_chair_02", (x, -0.05, 0), rz=0 + (20 if x > 0 else -20), height=0.95)
        S.update(MS.desk(lamp=True) if False else {})
        S["lamp"] = bankers_lamp("off_lamp", (-0.55, 1.05, top))
        S["phone"] = telephone("off_phone", (0.6, 1.1, top), rz=200)
        S["files"] = file_stack("off_files", (0.1, 0.8, top), n=6, rz=8, red_bar=False)
        S["ashtray"] = PR.ashtray("off_ash", (0.45, 0.75, top))
        S["blotter"] = box("off_blotter", (-0.05, 0.72, top + 0.003), (0.62, 0.42, 0.006), mk.tex_mat("brown_leather", 1.0, tint=(0.25, 0.4, 0.3)), bevel=0.002)
        for i, x in enumerate((-2.8, -2.3)):
            filing_cabinet(f"fc{i}", (x, 2.15, 0), rz=0)
        if kind == "director":
            S["flag"] = desk_flag("flag", (1.0, 2.2, 0))
            S["books"], _ = mk.asset("wooden_bookshelf_worn", (-1.9, 2.2, 0), height=2.0)
        else:
            S["radio"] = cathedral_radio("off_radio", (-2.55, 2.15, 1.33))
            S["typewriter"] = typewriter("off_tw", (-1.45, 1.6, 0.76))
            mk.asset("WoodenTable_03", (-1.45, 1.75, 0), height=0.76)
    else:  # meeting
        S["table"] = conference_table("mt_table", (0, 0.4, 0))
        tm = [o for o in S["table"].children_recursive if o.type == 'MESH']
        top = mk.dims(tm)[1].z; S["top"] = top
        S["chairs"] = []
        for i, (x, y, r) in enumerate([(-0.55, -0.4, 0), (-0.55, 0.4, 0), (-0.55, 1.2, 0), (0.55, -0.4, 180), (0.55, 0.4, 180), (0.55, 1.2, 180), (0, 1.85, 270)]):
            S["chairs"].append(((x, y), r))
            mk.asset("dining_chair_02", (x, y, 0), rz=r + 90, height=0.95)
        for i, (x, y) in enumerate(((-0.25, -0.35), (-0.25, 0.45), (0.25, 0.4), (0.25, -0.3), (0.0, 1.5))):
            file_stack(f"mt_files{i}", (x, y, top), n=2, rz=random.uniform(-10, 10))
        PR.ashtray("mt_ash", (0.0, 0.6, top)); PR.ashtray("mt_ash2", (0.0, -0.2, top))
        S["flag"] = desk_flag("flag", (1.4, 2.25, 0))
        for i, x in enumerate((-2.8, -2.3)):
            filing_cabinet(f"fc{i}", (x, 2.15, 0), rz=0)
    S["ceiling_light"] = mk.area("off_ceiling", (0, 0.6, 2.9), (0, 0.6, 0), 1.2, 180, (1.0, 0.85, 0.65))
    mats = set()
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith(("off_floor", "off_wall", "off_rug", "off_dado")):
            for sl in o.material_slots:
                mats.add(sl.material)
    mk.fade_to_void([m for m in mats if m], center=(0, 0.6), r0=3.0, r1=5.0)
    return S


def conference_table(name, loc, L=2.6, W=1.05, H=0.76):
    """Mid-century walnut conference table: thick bevelled top with a moulded edge, apron, four turned legs."""
    wood = mk.tex_mat("wood_table_001", 1.5, tint=(0.7, 0.5, 0.34))
    o = [box(name + "_top", (0, 0, H - 0.025), (W, L, 0.05), wood, bevel=0.012),
         box(name + "_edge", (0, 0, H - 0.06), (W - 0.04, L - 0.04, 0.03), wood, bevel=0.006),
         box(name + "_apron", (0, 0, H - 0.12), (W - 0.12, L - 0.12, 0.1), wood, bevel=0.004)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            o.append(lathe(name + f"_leg{sx}{sy}", [(0.0, 0.0), (0.03, 0.0), (0.032, 0.04), (0.024, 0.1), (0.036, 0.35), (0.03, 0.55), (0.038, 0.62), (0.04, H - 0.07), (0.0, H - 0.07)],
                           wood, (sx * (W / 2 - 0.1), sy * (L / 2 - 0.12), 0)))
    return group(name, o, loc)


def bankers_lamp(name, loc):
    brass = mat("brass", (0.8, 0.6, 0.3), 0.25, 1.0)
    shade = mat("bankers_green", (0.04, 0.32, 0.12), 0.1, coat=1.0)
    p = shade.node_tree.nodes["Principled BSDF"]; p.inputs['Subsurface Weight'].default_value = 0.6; p.inputs['Subsurface Radius'].default_value = (0.1, 0.8, 0.2)
    o = [lathe(name + "_base", [(0.0, 0.0), (0.085, 0.0), (0.082, 0.018), (0.02, 0.028), (0.0, 0.028)], brass),
         cyl(name + "_pole", (0, 0, 0.028), (0, 0, 0.33), 0.009, brass),
         cyl(name + "_arm", (0, 0, 0.33), (0, -0.06, 0.36), 0.007, brass)]
    sh = lathe(name + "_shade", [(0.0, 0.07), (0.07, 0.03), (0.075, 0.0), (0.072, 0.0), (0.0, 0.065)], shade, (0, -0.06, 0.34))
    sh.scale = (2.3, 1.0, 1.0); o.append(sh)
    o.append(mk.area(name + "_light", (0, -0.06, 0.335), (0, -0.06, 0.0), 0.25, 30, (1.0, 0.75, 0.45), shape='RECTANGLE', size_y=0.08))
    o.append(mk.point(name + "_glow", (0, -0.06, 0.36), 2.5, (0.4, 1.0, 0.5), radius=0.05))
    return group(name, o, loc)


# ================================================================================================== INTERROGATION
def interro():
    """A bare post-war interrogation room: concrete walls, scuffed floor, a steel table under a caged pendant lamp,
    two wooden chairs, a glass of water, ashtray, a door with a wired-glass window."""
    S = {}
    conc = mk.tex_mat("concrete_wall_006", 1.2, tint=(0.62, 0.62, 0.58)); fl = mk.tex_mat("concrete_floor_worn_001", 1.5, tint=(0.55, 0.53, 0.5))
    S["floor"] = box("int_floor", (0, 0, -0.03), (5.0, 5.0, 0.06), fl)
    box("int_wall_b", (0, 2.0, 1.5), (5.0, 0.2, 3.0), conc); box("int_wall_l", (-2.4, 0, 1.5), (0.2, 4.6, 3.0), conc)
    S["table"], tm = mk.asset("metal_office_desk", (0, 0.2, 0), rz=0, height=0.76)
    top = mk.dims(tm)[1].z; S["top"] = top
    S["chairs"] = [mk.asset("dining_chair_02", (0, -0.65, 0), rz=0, height=0.95)[0], mk.asset("dining_chair_02", (0, 1.05, 0), rz=180, height=0.95)[0]]
    S["lamp"], _ = mk.asset("hanging_industrial_lamp", (0, 0.2, 1.75), height=1.3)
    S["lamp_light"] = mk.spot("int_lamp", (0, 0.2, 1.85), (0, 0.2, 0), 700, (1.0, 0.9, 0.72), size_deg=70, blend=0.5, radius=0.06)
    g = PR.tumbler("int_water", (0.2, -0.05, top), fill=0.6, liquid_col=(0.85, 0.9, 0.95))
    PR.ashtray("int_ash", (-0.25, 0.0, top), butts=4)
    dg, dh = PR.door("int_door", (-1.5, 1.9, 0), rz=0, open_deg=0, w=0.9, wood=mat("door_steel", (0.3, 0.32, 0.3), 0.45, 0.5))
    mats = set()
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith("int_"):
            for sl in o.material_slots:
                mats.add(sl.material)
    mk.fade_to_void([m for m in mats if m], center=(0, 0.3), r0=2.6, r1=4.4)
    return S


# ================================================================================================== MAPS
def _slab(name, ring, h, m, proj):
    pts = [proj(lon, lat) for lon, lat in ring[:-1]]
    if len(pts) < 3:
        return None
    bm = bmesh.new()
    try:
        f = bm.faces.new([bm.verts.new((x, y, 0)) for x, y in pts])
    except ValueError:
        bm.free(); return None
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]:
        v.co.z = h
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(m)
    bv = o.modifiers.new("bev", "BEVEL"); bv.width = 0.01; bv.segments = 2; bv.limit_method = 'ANGLE'
    return o


def us_map(pins=(), hot_states=()):
    """3D United States (lower 48), state slabs, Seldom-yellow pins. 1 unit = 100 km (approx. equal-area)."""
    d = json.load(open(os.path.join(mk.HERE, "data", "us_rings.json")))
    lat0, lon0 = 38.0, -96.0
    proj = lambda lon, lat: ((lon - lon0) * 1.113 * math.cos(math.radians(lat)), (lat - lat0) * 1.1057)
    land = MS._street_grid(mat("map_land", (0.2, 0.22, 0.26), 0.55), 0.95)
    hot = mat("map_hot", (0.78, 1.0, 0.0), 0.4, emit=(0.78, 1.0, 0.0), estr=0.6)
    S = {"slabs": []}
    for nm, rings in d.items():
        if nm in ("Alaska", "Hawaii", "Puerto Rico", "Guam", "American Samoa", "United States Virgin Islands", "Commonwealth of the Northern Mariana Islands"):
            continue
        for k, r in enumerate(rings):
            o = _slab(f"st_{nm}_{k}", r, 0.18 if nm in hot_states else 0.1, hot if nm in hot_states else land, proj)
            if o:
                cx = sum(v.co.x for v in o.data.vertices) / len(o.data.vertices); cy = sum(v.co.y for v in o.data.vertices) / len(o.data.vertices)
                for v in o.data.vertices:
                    v.co.x = cx + (v.co.x - cx) * 0.99; v.co.y = cy + (v.co.y - cy) * 0.99
                S["slabs"].append(o)
    box("us_water", (0, 0, -0.03), (120, 80, 0.02), mat("map_water", (0.05, 0.07, 0.1), 0.25, coat=0.6))
    pm = mat("pin_y", (0.78, 1.0, 0.0), 0.3, emit=(0.78, 1.0, 0.0), estr=2.5)
    S["pins"] = []
    for (lat, lon) in pins:
        x, y = proj(lon, lat)
        S["pins"].append(lathe("pin", [(0.0, 0.0), (0.03, 0.15), (0.07, 1.2), (0.16, 1.3), (0.17, 1.42), (0.12, 1.52), (0.0, 1.55)], pm, (x, y, 0.1)))
        S["pins"][-1].scale = (0.6, 0.6, 0.6)
    S["proj"] = proj
    mk.world((0.035, 0.04, 0.05), 1.0)
    return S


def world_map(red=("Russia", "China", "North Korea", "Poland", "Czechia", "Hungary", "Romania", "Bulgaria", "Albania", "Mongolia",
                   "East Germany", "Germany", "Belarus", "Ukraine", "Lithuania", "Latvia", "Estonia", "Moldova", "Georgia",
                   "Armenia", "Azerbaijan", "Kazakhstan", "Uzbekistan", "Turkmenistan", "Kyrgyzstan", "Tajikistan"),
              hot=("United States of America",)):
    """Dark 3D world map (equirectangular, 1 unit = 1 degree / 10); the Cold-War Eastern bloc tinted red-grey,
    the US in Seldom yellow. Germany is tinted whole (no 1950s border data): framed so it reads as a bloc."""
    d = json.load(open(os.path.join(mk.HERE, "data", "world_rings.json")))
    proj = lambda lon, lat: (lon / 10.0, lat / 10.0)
    land = mat("wm_land", (0.2, 0.22, 0.26), 0.55); redm = mat("wm_red", (0.42, 0.1, 0.09), 0.5)
    hotm = mat("map_hot", (0.78, 1.0, 0.0), 0.4, emit=(0.78, 1.0, 0.0), estr=0.6)
    S = {"slabs": []}
    for nm, rings in d.items():
        if nm == "Antarctica":
            continue
        m = hotm if nm in hot else (redm if nm in red and nm != "Germany" else land)
        for k, r in enumerate(rings):
            lons = [p[0] for p in r]
            if max(lons) - min(lons) > 300:          # ring crosses the antimeridian: unwrap
                r = [[lon + 360 if lon < 0 else lon, lat] for lon, lat in r]
            o = _slab(f"wm_{nm}_{k}", r, 0.06 if m is land else 0.1, m, proj)
            if o:
                S["slabs"].append(o)
    box("wm_water", (0, 0, -0.03), (60, 30, 0.02), mat("map_water", (0.05, 0.07, 0.1), 0.25, coat=0.6))
    S["proj"] = proj
    mk.world((0.035, 0.04, 0.05), 1.0)
    return S


# ================================================================================================== BAR (North Beach)
def bar(neon=True, party=False):
    """A 1950s North Beach bar: brick walls, long walnut counter with brass foot rail, back-bar shelves of bottles in
    front of a mirror strip, cash register, round stools, a chesterfield booth, caged pendant lights, a neon sign.
    party=True: the same room decked for an office Christmas party (paper garlands, a small tree)."""
    S = {}
    brick = mk.tex_mat("red_brick", 1.4, tint=(0.62, 0.5, 0.42)); floor = mk.tex_mat("floor_tiles_06", 1.6, tint=(0.65, 0.62, 0.58))
    wood = mk.tex_mat("dark_wood", 1.0, tint=(0.6, 0.42, 0.3)); brass = mat("brass", (0.8, 0.6, 0.3), 0.25, 1.0)
    S["floor"] = box("bar_floor", (0, 0, -0.03), (8.0, 6.0, 0.06), floor)
    box("bar_wall_b", (0, 2.7, 1.6), (8.0, 0.2, 3.2), brick); box("bar_wall_l", (-3.9, 0, 1.6), (0.2, 5.6, 3.2), brick)
    # back bar: cabinet, mirror strip, two glass shelves of bottles
    box("bar_backcab", (-0.5, 2.35, 0.5), (4.6, 0.5, 1.0), wood, bevel=0.01)
    mr = box("bar_mirror", (-0.5, 2.58, 1.65), (4.4, 0.02, 1.0), mk.mirror_glass("bar_mirror_m", 0.75, 0.0))
    for z in (1.3, 1.75):
        box(f"bar_shelf{z}", (-0.5, 2.45, z), (4.4, 0.3, 0.02), mk.glass("shelf_glass", (0.9, 0.95, 0.92), 0.05))
        random.seed(int(z * 10))
        for k in range(22):
            x = -2.6 + k * 0.2 + random.uniform(-0.03, 0.03)
            kind = random.choice(["wine_bottles_01_bordeaux", "wine_bottles_01_burgundy", "wine_bottles_01_alsace", "wine_bottles_01_champagne"])
            mk.asset("wine_bottles_01", (x, 2.45 + random.uniform(-0.05, 0.05), z + 0.01), keep=[kind], height=random.uniform(0.27, 0.33))
    # counter
    S["counter"] = [box("bar_top", (-0.5, 1.2, 1.08), (4.8, 0.62, 0.05), wood, bevel=0.015),
                    box("bar_front", (-0.5, 0.95, 0.53), (4.7, 0.1, 1.06), wood, bevel=0.01)]
    for k in range(12):
        box(f"bar_panel{k}", (-2.65 + k * 0.39, 0.895, 0.55), (0.33, 0.02, 0.8), wood, bevel=0.012)
    cyl("bar_rail", (-2.9, 0.78, 0.2), (1.9, 0.78, 0.2), 0.02, brass)
    S["counter_top"] = 1.105
    S["register"], _ = mk.asset("CashRegister_01", (1.3, 1.25, 1.105), rz=180, height=0.45)
    S["stools"] = []
    for k in range(6):
        x = -2.4 + k * 0.75
        mk.asset("bar_chair_round_01", (x, 0.45, 0), rz=random.uniform(0, 40), height=0.78)
        S["stools"].append((x, 0.45))
    for k in range(5):
        PR.tumbler(f"bar_glass{k}", (-2.2 + k * 0.9, 1.08 + 0.02, 1.105), fill=random.uniform(0.2, 0.6))
    PR.ashtray("bar_ash", (-1.0, 1.18, 1.105)); PR.ashtray("bar_ash2", (0.6, 1.15, 1.105))
    # booth on the left wall
    S["booth"], _ = mk.asset("sofa_02", (-3.4, -0.6, 0), rz=90 - 90, height=0.75)
    S["booth_table"], bt = mk.asset("round_wooden_table_01", (-2.75, -0.6, 0), height=0.74)
    for k, x in enumerate((-2.2, -0.6, 1.0)):
        mk.asset("caged_hanging_light", (x, 1.25, 2.3), height=0.6)
        mk.point(f"bar_pend{k}", (x, 1.25, 2.3), 45, (1.0, 0.68, 0.35), radius=0.05)
    if neon:
        S["neon"] = MS.neon_cocktail((1.6, 2.55, 2.4))
        S["neon"].rotation_euler.z = 0
    if party:
        _party_dressing()
    mats = set()
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith(("bar_floor", "bar_wall")):
            for sl in o.material_slots:
                mats.add(sl.material)
    mk.fade_to_void([m for m in mats if m], center=(-0.5, 0.8), r0=3.6, r1=6.0)
    return S


def _party_dressing():
    """Paper garlands across the back bar and a small decorated tree (1957 office Christmas party)."""
    cols = [(0.7, 0.08, 0.06), (0.1, 0.4, 0.15), (0.85, 0.7, 0.25)]
    for g in range(3):
        pts = []
        for i in range(21):
            t = i / 20
            pts.append(V((-2.8 + 4.6 * t, 2.5, 2.6 - 0.25 * math.sin(math.pi * (t * 3 % 1)) - 0.05 * g)))
        PR.cable(f"garland{g}", pts, r=0.018, m=mat(f"garland_m{g}", cols[g], 0.6))
    tr, _ = mk.asset("fir_sapling_medium", (2.6, 2.1, 0), height=1.8) if True else (None, None)
    for k in range(14):
        a = k * 2.4; r = 0.35 - k * 0.02; z = 0.5 + k * 0.08
        mk.sphere(f"bauble{k}", (2.6 + math.cos(a) * r, 2.1 + math.sin(a) * r, z), 0.035, mat(f"bauble_m{k % 3}", cols[k % 3], 0.15, 0.8))
    mk.point("tree_glow", (2.6, 1.9, 1.0), 25, (1.0, 0.75, 0.4), radius=0.3)


def deposition():
    """1970s deposition / hearing-prep room: the meeting room with two desk microphones and a reel recorder."""
    S = office("meeting")
    t = S["top"]
    for k, (x, y) in enumerate(((-0.2, 1.3), (0.2, 1.3))):
        m, _ = PR.microphone(f"dep_mic{k}", (x, y, t), rz=0)
    S["rec"], _ = PR.recorder("dep_rec", (0.0, 0.3, t), rz=180, rec_lamp=True)
    return S


# ================================================================================================== SENATE hearing (1977)
def senate(witness=True, audience=True):
    """A Senate hearing room, 1977: panelled walls, raised two-tier dais with senators' chairs and microphones,
    flags; the witness table below with goose-neck microphones, water pitcher and glasses, a reel recorder;
    rows of public chairs behind the witness. Witness faces +Y (toward the dais)."""
    S = {}
    panel = mk.tex_mat("wooden_panels", 1.4, tint=(0.62, 0.46, 0.32)); wood = mk.tex_mat("wood_table_001", 1.5, tint=(0.62, 0.44, 0.3))
    carpet = MS._street_grid(mat("sen_carpet", (0.09, 0.1, 0.16), 0.95), 0.8, block=0.5, line=0.01); chrome = mat("chrome", (0.8, 0.8, 0.78), 0.12, 1.0)
    S["floor"] = box("sen_floor", (0, 0, -0.03), (12.0, 10.0, 0.06), carpet)
    box("sen_wall_b", (0, 4.6, 2.2), (12.0, 0.2, 4.4), panel)
    for k in range(9):
        box(f"sen_pil{k}", (-5.0 + k * 1.25, 4.47, 2.2), (0.18, 0.08, 4.4), wood, bevel=0.01)
    # dais: two tiers, curved front made of angled segments
    for tier, (y, z, h) in enumerate(((3.2, 0.0, 0.95), (3.9, 0.35, 0.95))):
        for k in range(7):
            a = math.radians(-30 + k * 10)
            x = math.sin(a) * 5.0; yy = y - 5.0 * (1 - math.cos(a))
            box(f"sen_dais{tier}{k}", (x, yy, z + h / 2), (1.5, 0.5, h), wood, rot=(0, 0, a), bevel=0.01)
            box(f"sen_daistop{tier}{k}", (x, yy + 0.05, z + h + 0.02), (1.55, 0.7, 0.04), wood, rot=(0, 0, a), bevel=0.008)
            mk.asset("GreenChair_01", (x + math.sin(a) * 0.6, yy + 0.65, z + 0.0), rz=180 + math.degrees(a), height=1.1)
            m, _ = PR.microphone(f"sen_mic{tier}{k}", (x, yy - 0.05, z + h + 0.04), rz=0)
            m.scale = (1.3, 1.3, 1.3)
            box(f"sen_plate{tier}{k}", (x, yy - 0.28, z + h + 0.07), (0.3, 0.02, 0.07), mat("nameplate", (0.85, 0.82, 0.74), 0.5), rot=(math.radians(-15), 0, a), bevel=0.003)
    S["flag_l"] = desk_flag("sen_flag_l", (-5.4, 4.2, 0), h=2.6); S["flag_r"] = desk_flag("sen_flag_r", (5.4, 4.2, 0), h=2.6)
    # witness table
    S["wtable"] = conference_table("sen_wtable", (0, 0.6, 0), L=2.2, W=0.85)
    S["wtable"].rotation_euler.z = math.radians(90)
    t = 0.76; S["top"] = t
    for k, x in enumerate((-0.45, 0.45)):
        mk.cyl(f"sen_gmic{k}", (x, 0.75, t), (x, 0.85, t + 0.3), 0.004, chrome)
        mk.sphere(f"sen_gmic_h{k}", (x, 0.86, t + 0.31), 0.022, mat("grille", (0.25, 0.25, 0.24), 0.4, 1.0), scale=(1, 1, 1.4))
        mk.cyl(f"sen_gmic_b{k}", (x, 0.72, t), (x, 0.72, t + 0.02), 0.05, mat("bakelite", (0.02, 0.02, 0.02), 0.25, coat=0.8))
    pitcher = lathe("sen_pitcher", [(0.0, 0.0), (0.06, 0.0), (0.07, 0.08), (0.06, 0.2), (0.05, 0.24), (0.06, 0.26), (0.0, 0.26)], mk.glass("pitcher_g", (0.9, 0.95, 0.95), 0.02), (0.8, 0.55, t))
    for k, x in enumerate((-0.75, 0.6)):
        PR.tumbler(f"sen_wglass{k}", (x, 0.45, t), fill=0.6, liquid_col=(0.85, 0.9, 0.95))
    file_stack("sen_wfiles", (-0.1, 0.4, t), n=3, rz=4)
    S["wchairs"] = [(-0.45, 0.05), (0.45, 0.05)]
    for x, y in S["wchairs"]:
        mk.asset("dining_chair_02", (x, y, 0), rz=180, height=0.95)
    if audience:
        for r in range(4):
            for c in range(10):
                if abs(-4.5 + c - 0) < 0.6:
                    continue
                mk.asset("dining_chair_02", (-4.5 + c * 1.0, -1.2 - r * 0.9, 0), rz=180, height=0.95)
    mats = set()
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith(("sen_floor", "sen_wall")):
            for sl in o.material_slots:
                mats.add(sl.material)
    mk.fade_to_void([m for m in mats if m], center=(0, 1.5), r0=5.5, r1=8.5)
    return S


# ================================================================================================== HOSPITAL (1950s ward room)
def M_fabric_blanket():
    return mk.fabric("hosp_blanket", (0.72, 0.74, 0.7), rough=0.95, weave=300, bump=0.3)


def hospital(patient=True):
    """A late-1950s hospital room: green tiled dado, white enamel iron bed with mattress, pillow and blanket, a folding
    privacy screen, an IV stand with a glass bottle, a bedside cabinet, cool window light."""
    S = {}
    tiles = mk.tex_mat("square_tiled_wall", 1.0, tint=(0.55, 0.7, 0.62)); plaster = mk.tex_mat("painted_plaster_wall", 1.5, tint=(0.85, 0.85, 0.8))
    lino = mk.tex_mat("old_linoleum_flooring_01", 1.5, tint=(0.62, 0.66, 0.6)); enamel = mat("enamel_white", (0.85, 0.85, 0.82), 0.3, coat=0.5)
    linen = mat("linen", (0.86, 0.86, 0.82), 0.85); blanket = M_fabric_blanket()
    S["floor"] = box("hos_floor", (0, 0, -0.03), (6.0, 5.0, 0.06), lino)
    box("hos_wall_b_low", (0, 2.4, 0.6), (6.0, 0.15, 1.2), tiles); box("hos_wall_b_up", (0, 2.4, 2.0), (6.0, 0.15, 1.6), plaster)
    box("hos_wall_l_low", (-2.9, 0, 0.6), (0.15, 4.8, 1.2), tiles); box("hos_wall_l_up", (-2.9, 0, 2.0), (0.15, 4.8, 1.6), plaster)
    # iron bed: head/foot frames of tubes, mattress, pillow, blanket
    bx, by = 0.0, 1.0
    for yy, hh in ((by + 1.0, 1.1), (by - 1.0, 0.85)):
        for x in (-0.47, 0.47):
            cyl(f"hos_post{yy}{x}", (bx + x, yy, 0), (bx + x, yy, hh), 0.022, enamel, 16)
        for z in (0.4, hh - 0.05):
            cyl(f"hos_rail{yy}{z}", (bx - 0.47, yy, z), (bx + 0.47, yy, z), 0.016, enamel, 16)
        for k in range(6):
            cyl(f"hos_spindle{yy}{k}", (bx - 0.35 + k * 0.14, yy, 0.4), (bx - 0.35 + k * 0.14, yy, hh - 0.05), 0.008, enamel, 12)
    for x in (-0.47, 0.47):
        cyl(f"hos_side{x}", (bx + x, by - 1.0, 0.42), (bx + x, by + 1.0, 0.42), 0.018, enamel, 16)
    S["mattress"] = box("hos_mattress", (bx, by, 0.52), (0.92, 1.95, 0.18), linen, bevel=0.06)
    S["pillow"] = box("hos_pillow", (bx, by + 0.75, 0.66), (0.6, 0.35, 0.12), linen, bevel=0.05)
    S["bed_top"] = 0.61
    if patient:
        sh = box("hos_blanket", (bx, by - 0.12, 0.7), (0.96, 1.5, 0.2), blanket, bevel=0.09)
        sub = sh.modifiers.new("sub", "SUBSURF"); sub.levels = 2; sub.render_levels = 2
        egg = mk.sphere("hos_head", (bx, by + 0.68, 0.79), 0.1, mk.clay_skin(), scale=(0.75, 1.15, 0.95))
        S["blanket"] = sh
    else:
        box("hos_blanket_fold", (bx, by - 0.65, 0.63), (0.94, 0.5, 0.06), blanket, bevel=0.025)
    # IV stand + bottle, cabinet, screen
    chrome = mat("chrome", (0.8, 0.8, 0.78), 0.12, 1.0)
    cyl("hos_iv_pole", (bx + 0.85, by + 0.7, 0.05), (bx + 0.85, by + 0.7, 1.9), 0.012, chrome)
    for k in range(4):
        a = k * math.pi / 2
        cyl(f"hos_iv_foot{k}", (bx + 0.85, by + 0.7, 0.05), (bx + 0.85 + math.cos(a) * 0.3, by + 0.7 + math.sin(a) * 0.3, 0.02), 0.01, chrome)
    lathe("hos_iv_bottle", [(0.0, 0.0), (0.012, 0.0), (0.045, 0.05), (0.045, 0.2), (0.0, 0.21)], mk.glass("iv_glass", (0.92, 0.95, 0.95), 0.02), (bx + 0.85, by + 0.7, 1.62)).rotation_euler.x = math.pi
    PR.cable("hos_iv_line", [V((bx + 0.85, by + 0.7, 1.6)), V((bx + 0.7, by + 0.6, 1.0)), V((bx + 0.3, by + 0.5, 0.75))], r=0.003, m=mk.glass("tube", (0.9, 0.95, 0.95), 0.05))
    S["cabinet"], cm = mk.asset("ClassicNightstand_01", (bx - 0.8, by + 0.8, 0), rz=0, height=0.7, tint=(0.82, 0.82, 0.78))
    for k in range(3):
        a = math.radians(-20 + k * 25)
        x0 = 1.5 + k * 0.52 * math.cos(math.radians(-20 + k * 25))
        fr = box(f"hos_screen{k}", (x0, -0.4 + k * 0.2, 0.95), (0.5, 0.03, 1.6), mat("screen_cloth", (0.75, 0.78, 0.72), 0.85), rot=(0, 0, a))
        for xx in (-0.25, 0.25):
            cyl(f"hos_screen_leg{k}{xx}", (x0 + xx * math.cos(a), -0.4 + k * 0.2 + xx * math.sin(a), 0), (x0 + xx * math.cos(a), -0.4 + k * 0.2 + xx * math.sin(a), 1.8), 0.012, chrome)
    S["chart"], _ = mk.asset("clipboard", (bx + 0.25, by - 1.05, 0.68), rz=0, height=0.03)
    S["chart"].rotation_euler.x = math.radians(80)
    S["window_light"] = mk.area("hos_window", (-2.7, 0.3, 2.0), (0, 1.0, 0.6), 1.5, 260, (0.75, 0.85, 1.0), shape='RECTANGLE', size_y=1.2)
    mats = set()
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith(("hos_floor", "hos_wall")):
            for sl in o.material_slots:
                mats.add(sl.material)
    mk.fade_to_void([m for m in mats if m], center=(0, 0.8), r0=3.0, r1=5.0)
    return S


# ================================================================================================== ARCHIVE / destruction
def archive(gaps=False, lights=4):
    """A federal records centre: rows of grey steel shelving packed with archive boxes (Poly Haven cardboard box),
    concrete floor, caged ceiling lamps down the aisle. gaps=True removes boxes in patches (records pulled)."""
    S = {}
    steel = mat("shelf_steel", (0.32, 0.34, 0.33), 0.45, 0.6); conc = mk.tex_mat("concrete_floor_worn_001", 1.5, tint=(0.55, 0.55, 0.52))
    S["floor"] = box("arc_floor", (0, 0, -0.03), (8.0, 12.0, 0.06), conc)
    box("arc_wall", (0, 5.5, 2.0), (8.0, 0.2, 4.0), mk.tex_mat("concrete_wall_006", 1.2, tint=(0.55, 0.55, 0.52)))
    random.seed(3)
    # load one cardboard box and instance copies
    bx, bm = mk.asset("cardboard_box_01", (0, 0, -50), height=0.28)
    proto = [o for o in bm]
    lo, hi = mk.dims(proto); bw = hi.x - lo.x; bd = hi.y - lo.y
    k = 0.38 / max(bw, bd); bx.scale = tuple(v * k for v in bx.scale)
    S["boxes"] = []
    for row, x in enumerate((-1.3, 1.3)):
        for seg in range(5):
            y0 = -4.0 + seg * 1.9
            for z in (0.08, 0.6, 1.12, 1.64, 2.16):
                box(f"arc_sh{row}{seg}{z}", (x, y0 + 0.85, z), (0.62, 1.8, 0.025), steel, bevel=0.004)
            for xx in (x - 0.3, x + 0.3):
                for yy in (y0 - 0.04, y0 + 1.74):
                    box(f"arc_post{row}{seg}{xx}{yy}", (xx, yy, 1.2), (0.035, 0.035, 2.4), steel, bevel=0.003)
            for z in (0.093, 0.613, 1.133, 1.653):
                for b in range(4):
                    if gaps and random.random() < 0.45:
                        continue
                    c = bx.copy(); bpy.context.collection.objects.link(c)
                    for ch in bx.children:
                        cc = ch.copy(); cc.parent = c; bpy.context.collection.objects.link(cc)
                    c.location = (x + random.uniform(-0.02, 0.02), y0 + 0.22 + b * 0.43, z)
                    c.rotation_euler.z = math.radians(90 + random.uniform(-3, 3))
                    S["boxes"].append(c)
    for i in range(lights):
        y = -3.5 + i * 2.4
        mk.asset("caged_hanging_light", (0, y, 2.9), height=0.5)
        mk.point(f"arc_lamp{i}", (0, y, 2.85), 60, (1.0, 0.85, 0.6), radius=0.06)
    mats = set()
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith(("arc_floor", "arc_wall")):
            for sl in o.material_slots:
                mats.add(sl.material)
    mk.fade_to_void([m for m in mats if m], center=(0, 0), r0=4.0, r1=6.5)
    return S


def shredder(name, loc, rz=0.0):
    """Early-1970s office shredder: steel cutting head on a wheeled bin, feed slot, strips piling inside."""
    steel = mat("shred_steel", (0.55, 0.57, 0.55), 0.35, 0.7); dark = mat("shred_dark", (0.06, 0.06, 0.07), 0.4)
    o = [box(name + "_bin", (0, 0, 0.33), (0.5, 0.36, 0.62), steel, bevel=0.015),
         box(name + "_head", (0, 0, 0.71), (0.52, 0.38, 0.16), dark, bevel=0.02),
         box(name + "_slot", (0, 0, 0.79), (0.38, 0.012, 0.01), mat("slot", (0.0, 0.0, 0.0), 0.9)),
         box(name + "_switch", (0.2, -0.15, 0.79), (0.05, 0.03, 0.015), mat("switch_red", mk.RED, 0.4), bevel=0.004)]
    paper = mat("paper_white", (0.86, 0.84, 0.78), 0.8)
    random.seed(9)
    for k in range(40):
        x = random.uniform(-0.2, 0.2); y = random.uniform(-0.14, 0.14); z = random.uniform(0.3, 0.6)
        o.append(box(name + f"_strip{k}", (x, y, z), (0.006, 0.002, random.uniform(0.08, 0.2)), paper, rot=(random.uniform(-0.6, 0.6), random.uniform(-0.6, 0.6), 0)))
    for w in ((-0.2, -0.14), (0.2, -0.14), (-0.2, 0.14), (0.2, 0.14)):
        o.append(cyl(name + f"_wheel{w}", (w[0] - 0.015, w[1], 0.025), (w[0] + 0.015, w[1], 0.025), 0.025, dark, 16))
    return group(name, o, loc, math.radians(rz))


def _flame_volume(z0):
    """Emissive volume: noisy flame tongues that fade with height (object-space Z from 0 to ~0.7)."""
    m = bpy.data.materials.new("flame_vol"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL':
            N.remove(n)
    out = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (6.0, 6.0, 2.2); L.new(tc.outputs["Object"], mp.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.5; nz.inputs["Detail"].default_value = 6; nz.inputs["Distortion"].default_value = 1.5
    L.new(mp.outputs[0], nz.inputs["Vector"])
    h = N.new("ShaderNodeMapRange"); h.inputs["From Min"].default_value = 0.0; h.inputs["From Max"].default_value = 0.6
    h.inputs["To Min"].default_value = 1.0; h.inputs["To Max"].default_value = 0.0; L.new(sep.outputs["Z"], h.inputs["Value"])
    mul = N.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; L.new(nz.outputs["Fac"], mul.inputs[0]); L.new(h.outputs[0], mul.inputs[1])
    th = N.new("ShaderNodeMapRange"); th.inputs["From Min"].default_value = 0.3; th.inputs["From Max"].default_value = 0.6
    L.new(mul.outputs[0], th.inputs["Value"])
    ramp = N.new("ShaderNodeValToRGB"); L.new(th.outputs[0], ramp.inputs["Fac"])
    ramp.color_ramp.elements[0].color = (0.6, 0.08, 0.0, 1); ramp.color_ramp.elements[1].color = (1.0, 0.75, 0.35, 1)
    em = N.new("ShaderNodeEmission"); L.new(ramp.outputs[0], em.inputs["Color"])
    st = N.new("ShaderNodeMath"); st.operation = 'MULTIPLY'; st.inputs[1].default_value = 60.0; L.new(th.outputs[0], st.inputs[0])
    L.new(st.outputs[0], em.inputs["Strength"])
    L.new(em.outputs[0], out.inputs["Volume"])
    return m


def burn_drum(name, loc, fire=True):
    """Incinerator drum (rusted steel barrel, Poly Haven) with burning papers and embers."""
    root, ms = mk.asset("barrel_stove", loc, height=0.86)
    top = mk.dims(ms)[1].z
    o = []
    if fire:
        random.seed(4)
        f = lathe(name + "_flamevol", [(0.0, 0.0), (0.24, 0.0), (0.22, 0.15), (0.12, 0.45), (0.0, 0.7)], _flame_volume(top - 0.05),
                  (loc[0], loc[1], top - 0.05), seg=32)
        o.append(f)
        for k in range(30):
            o.append(sphere(name + f"_ember{k}", (loc[0] + random.uniform(-0.3, 0.3), loc[1] + random.uniform(-0.3, 0.3), top + random.uniform(0.2, 1.4)),
                            0.004, mk.emission("ember", (1.0, 0.35, 0.05), 40.0)))
        for k in range(5):
            p = PR.paper_sheet(name + f"_burnpage{k}", (loc[0] + random.uniform(-0.12, 0.12), loc[1] + random.uniform(-0.12, 0.12), top + 0.02 + k * 0.03),
                               0.2, 0.26, rot=(random.uniform(-0.6, 0.6), random.uniform(-0.6, 0.6), random.uniform(0, 3)), curl=0.03, col=(0.25, 0.18, 0.12))
            o.append(p)
        o.append(mk.point(name + "_firelight", (loc[0], loc[1], top + 0.3), 260, (1.0, 0.45, 0.12), radius=0.2))
    return root, o


# ================================================================================================== COURT (federal courtroom, 2005 / 1957)
def court(period="2005"):
    """A US federal courtroom: raised judge's bench in light walnut, witness stand, two counsel tables, gallery
    benches behind a bar rail, flags. period='1957' darkens the wood and warms the light."""
    S = {}
    tint = (0.75, 0.6, 0.45) if period == "2005" else (0.55, 0.4, 0.28)
    panel = mk.tex_mat("wooden_panels", 1.4, tint=tint); wood = mk.tex_mat("wood_table_001", 1.5, tint=tint)
    carpet = MS._street_grid(mat("court_carpet", (0.12, 0.14, 0.2) if period == "2005" else (0.18, 0.08, 0.07), 0.95), 0.85, block=0.45, line=0.01)
    S["floor"] = box("court_floor", (0, 0, -0.03), (10.0, 10.0, 0.06), carpet)
    box("court_wall_b", (0, 4.2, 2.3), (10.0, 0.2, 4.6), panel)
    for k in range(7):
        box(f"court_pil{k}", (-3.6 + k * 1.2, 4.07, 2.3), (0.2, 0.08, 4.6), wood, bevel=0.01)
    box("court_bench_base", (0, 3.3, 0.25), (3.4, 1.2, 0.5), wood, bevel=0.01)
    box("court_bench", (0, 3.0, 1.0), (3.0, 0.5, 1.0), wood, bevel=0.012)
    box("court_bench_top", (0, 3.1, 1.52), (3.2, 0.8, 0.05), wood, bevel=0.01)
    for k in range(6):
        box(f"court_bench_pan{k}", (-1.25 + k * 0.5, 2.74, 1.0), (0.42, 0.02, 0.8), wood, bevel=0.015)
    mk.asset("GreenChair_01", (0, 3.55, 0.5), rz=180, height=1.25, tint=(0.1, 0.08, 0.07))
    S["gavel"] = [cyl("gavel_head", (-0.35, 3.0, 1.585), (-0.2, 3.0, 1.585), 0.025, wood), cyl("gavel_h", (-0.275, 3.0, 1.585), (-0.25, 2.8, 1.57), 0.008, wood)]
    file_stack("court_papers", (0.4, 3.05, 1.545), n=2, rz=10)
    box("court_witness", (2.2, 2.6, 0.5), (1.0, 0.9, 1.0), wood, bevel=0.01)
    box("court_witness_top", (2.2, 2.25, 1.03), (1.05, 0.25, 0.05), wood, bevel=0.008)
    mk.asset("dining_chair_02", (2.2, 2.75, 0.3), rz=180, height=0.95)
    S["tables"] = []
    for k, x in enumerate((-1.6, 1.6)):
        conference_table(f"court_ct{k}", (x, 0.8, 0), L=1.8, W=0.8).rotation_euler.z = math.radians(90)
        for c in (-0.45, 0.45):
            mk.asset("dining_chair_02", (x + c, 0.25, 0), rz=180, height=0.95)
        S["tables"].append((x, 0.8))
    S["top"] = 0.76
    for x in (-4.5, 4.5):
        box(f"court_rail{x}", (x * 0.5, -0.35, 0.45), (4.4, 0.06, 0.9), wood, bevel=0.01)
    for r in range(3):
        for side in (-1, 1):
            box(f"court_pew{r}{side}", (side * 2.2, -1.3 - r * 1.0, 0.45), (3.6, 0.5, 0.06), wood, bevel=0.01)
            box(f"court_pewback{r}{side}", (side * 2.2, -1.1 - r * 1.0, 0.75), (3.6, 0.06, 0.6), wood, bevel=0.01)
    S["flag"] = desk_flag("court_flag", (-2.2, 3.7, 0), h=2.6)
    mats = set()
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith(("court_floor", "court_wall")):
            for sl in o.material_slots:
                mats.add(sl.material)
    mk.fade_to_void([m for m in mats if m], center=(0, 1.5), r0=5.0, r1=8.0)
    return S


def home_kitchen():
    """A plain 1999 kitchen corner: table with a checked cloth, coffee mug, folded newspaper, reading glasses,
    window light."""
    S = {}
    S["floor"] = box("home_floor", (0, 0, -0.03), (5, 5, 0.06), mk.tex_mat("old_linoleum_flooring_01", 1.5, tint=(0.75, 0.72, 0.65)))
    box("home_wall", (0, 1.6, 1.4), (5, 0.15, 2.8), mk.tex_mat("painted_plaster_wall", 1.5, tint=(0.85, 0.82, 0.72)))
    S["table"], tm = mk.asset("dining_table", (0, 0.6, 0), height=0.76)
    t = mk.dims(tm)[1].z; S["top"] = t
    mk.lathe("mug", [(0.0, 0.0), (0.04, 0.0), (0.042, 0.1), (0.038, 0.1), (0.036, 0.01), (0.0, 0.01)], mat("mug", (0.75, 0.7, 0.6), 0.3, coat=0.6), (0.35, 0.45, t))
    S["paper"] = PR.paper_sheet("newspaper", (0.0, 0.4, t + 0.004), 0.38, 0.5, img=os.path.join(mk.HERE, "data", "tex", "newspaper_blank.png"), rot=(0, 0, 0.15), curl=0.01)
    S["glasses"], _ = mk.asset("round_spectacles", (0.05, 0.3, t + 0.005), rz=20, height=0.04)
    mk.asset("dining_chair_02", (0, -0.2, 0), rz=0, height=0.95)
    S["window_light"] = mk.area("home_win", (-2.0, 0.2, 2.0), (0, 0.5, 0.8), 1.5, 380, (1.0, 0.95, 0.85), shape='RECTANGLE', size_y=1.0)
    return S
