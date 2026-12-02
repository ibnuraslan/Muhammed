"""Midnight sets. Coordinates in metres, floor z = 0.

APT  225 Chestnut St apartment (the 'pad'): room x [-3, 3], y [-2.6, 2.0]; back wall y = 2.0..2.15 carries the
     one-way mirror (gold arched frame, Poly Haven 'ornate_mirror_01' scaled up) over a carved console with drinks.
     Sofa faces the mirror; armchair; daybed on the right wall; panelled door on the left wall; sash window with
     blinds + velvet curtains on the right wall (neon glow outside).
OBS  the observation post behind the mirror: closet x [-1.2, 1.2], y [2.15, 3.5]; chair, small table with the
     reel-to-reel recorder + headphones + clipboard, ashtray, thermos, the portable camp toilet in the corner.
Built together so cutaway shots (camera through the wall) are real.
"""
import math, json, os
import bpy
from mathutils import Vector
import mk, props as PR
from mk import V, box, cyl, mat, plane

MIRROR_X = 0.35                 # mirror centre x on the back wall
MIRROR_Z0, MIRROR_H = 1.02, 1.32
WALL_Y = 2.0; WALL_T = 0.15
CEIL = 2.75


def _wall_with_hole(name, y0, t, x0, x1, z1, hole, m):
    """Wall slab in the XZ plane from x0..x1, height z1, thickness t (y0..y0+t), with a rectangular hole
    (hx0, hx1, hz0, hz1)."""
    hx0, hx1, hz0, hz1 = hole
    yc = y0 + t / 2
    o = [box(name + "_L", ((x0 + hx0) / 2, yc, z1 / 2), (hx0 - x0, t, z1), m),
         box(name + "_R", ((hx1 + x1) / 2, yc, z1 / 2), (x1 - hx1, t, z1), m),
         box(name + "_B", ((hx0 + hx1) / 2, yc, hz0 / 2), (hx1 - hx0, t, hz0), m),
         box(name + "_T", ((hx0 + hx1) / 2, yc, (hz1 + z1) / 2), (hx1 - hx0, t, z1 - hz1), m)]
    return o


def apartment(people=True, obs=True, lamp_on=True, door_open=0.0, ceiling=False, explainer=False, fade=True):
    """Build APT (+ OBS). Returns dict of named anchors/objects for shots."""
    S = {}
    if explainer:
        floor_m = mat("exp_floor", (0.16, 0.18, 0.21), 0.6); wall_m = mat("exp_wall", (0.22, 0.24, 0.27), 0.7)
        trim_m = mat("exp_trim", (0.28, 0.3, 0.33), 0.6)
    else:
        floor_m = mk.tex_mat("wood_floor_worn", 1.6, tint=(0.75, 0.62, 0.48))
        wall_m = mk.tex_mat("painted_plaster_wall", 1.5, tint=(0.78, 0.68, 0.52))
        trim_m = mat("trim_paint", (0.62, 0.56, 0.46), 0.4, coat=0.2)
    # floor (APT + OBS) and rug
    S["floor"] = box("apt_floor", (0, -0.3, -0.03), (6.4, 5.4, 0.06), floor_m)
    if not explainer:
        rug = mk.tex_mat("quatrefoil_jacquard_fabric", 2.5, tint=(0.6, 0.25, 0.15))
        S["rug"] = box("rug", (-0.4, -0.35, 0.004), (2.8, 2.0, 0.008), rug, bevel=0.003)
    # back wall with the mirror opening
    mz0, mh = MIRROR_Z0, MIRROR_H
    S["walls"] = _wall_with_hole("backwall", WALL_Y, WALL_T, -3.0, 3.0, CEIL, (MIRROR_X - 0.36, MIRROR_X + 0.36, mz0 + 0.05, mz0 + mh - 0.08), wall_m)
    # left wall (door) and right wall (window), built as slabs with openings
    lw = []
    door_y0, door_w = 0.55, 0.9
    lw.append(box("lwall_a", (-3.075, (-2.6 + door_y0) / 2, CEIL / 2), (0.15, door_y0 + 2.6, CEIL), wall_m))
    lw.append(box("lwall_b", (-3.075, (door_y0 + door_w + WALL_Y) / 2, CEIL / 2), (0.15, WALL_Y - door_y0 - door_w, CEIL), wall_m))
    lw.append(box("lwall_c", (-3.075, door_y0 + door_w / 2, (2.1 + CEIL) / 2), (0.15, door_w, CEIL - 2.1), wall_m))
    S["walls"] += lw
    win_y, win_w, sill, win_h = -0.7, 1.1, 0.85, 1.45
    rw = [box("rwall_a", (3.075, (-2.6 + win_y - win_w / 2) / 2, CEIL / 2), (0.15, win_y - win_w / 2 + 2.6, CEIL), wall_m),
          box("rwall_b", (3.075, (win_y + win_w / 2 + WALL_Y) / 2, CEIL / 2), (0.15, WALL_Y - win_y - win_w / 2, CEIL), wall_m),
          box("rwall_c", (3.075, win_y, sill / 2), (0.15, win_w, sill), wall_m),
          box("rwall_d", (3.075, win_y, (sill + win_h + CEIL) / 2), (0.15, win_w, CEIL - sill - win_h), wall_m)]
    S["walls"] += rw
    # skirting boards + picture rail
    for nm, c, sz in (("skirt_back", (0, WALL_Y - 0.01, 0.07), (6.0, 0.02, 0.14)), ("skirt_l", (-2.99, -0.3, 0.07), (0.02, 4.6, 0.14)),
                      ("skirt_r", (2.99, -0.3, 0.07), (0.02, 4.6, 0.14)), ("rail_back", (0, WALL_Y - 0.012, 2.3), (6.0, 0.025, 0.04)),
                      ("rail_l", (-2.99, -0.3, 2.3), (0.025, 4.6, 0.04)), ("rail_r", (2.99, -0.3, 2.3), (0.025, 4.6, 0.04))):
        S["walls"].append(box(nm, c, sz, trim_m, bevel=0.005))
    # front wall: invisible to the camera, but there for reflections in the mirror and for bounce light
    fw = box("front_wall", (0, -2.68, CEIL / 2), (6.0, 0.15, CEIL), wall_m)
    fw.visible_camera = False
    if ceiling:
        S["ceiling"] = box("ceiling", (0, -0.3, CEIL + 0.03), (6.3, 5.3, 0.06), wall_m)
    # door + window
    S["door"], S["door_hinge"] = PR.door("apt_door", (-3.0, door_y0, 0), rz=90, open_deg=door_open, w=door_w)
    S["window"] = PR.window("apt_window", (3.0, win_y, 0), rz=-90, w=win_w, h=win_h, sill=sill)
    # the one-way mirror: ornate frame, glass split off and replaced by a two-sided mirror
    root, ms = mk.asset("ornate_mirror_01", (MIRROR_X, WALL_Y - 0.03, mz0), rz=0, height=mh)
    glass = PR.split_planar(ms[0], axis=1)
    if glass:
        # rebuild the glass in world space, one sheet, front face toward the room (-Y)
        bpy.context.view_layer.update()
        mw = glass.matrix_world.copy(); me = glass.data
        wv = [mw @ v.co for v in me.vertices]
        import bmesh
        bm = bmesh.new(); vmap = {}
        yplane = sum(v.y for v in wv) / len(wv) - 0.004
        for p_ in me.polygons:
            n = (mw.to_3x3() @ p_.normal)
            if n.y > 0:
                continue
            vs = []
            for i in p_.vertices:
                if i not in vmap:
                    vmap[i] = bm.verts.new((wv[i].x, yplane, wv[i].z))
                vs.append(vmap[i])
            try:
                bm.faces.new(vs)
            except ValueError:
                pass
        if not bm.faces:
            for p_ in me.polygons:
                vs = []
                for i in p_.vertices:
                    if i not in vmap:
                        vmap[i] = bm.verts.new((wv[i].x, yplane, wv[i].z))
                    vs.append(vmap[i])
                try:
                    bm.faces.new(vs)
                except ValueError:
                    pass
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        if bm.faces and bm.faces[0].normal.y > 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        nm = bpy.data.meshes.new("one_way_glass"); bm.to_mesh(nm); bm.free()
        ng = bpy.data.objects.new("one_way_glass", nm); bpy.context.collection.objects.link(ng)
        nm.materials.append(mk.mirror_glass("one_way", 0.92, 0.0))
        bpy.data.objects.remove(glass, do_unlink=True)
        S["mirror_glass"] = ng
        # strip any backing board left in the frame mesh inside the glass outline (world space)
        gx = [v.co.x for v in nm.vertices]; gz = [v.co.z for v in nm.vertices]
        x0, x1, z0, z1 = min(gx) + 0.015, max(gx) - 0.015, min(gz) + 0.015, max(gz) - 0.015
        fr = ms[0]; fmw = fr.matrix_world.copy(); R = fmw.to_3x3()
        bm = bmesh.new(); bm.from_mesh(fr.data)
        kill = []
        for f in bm.faces:
            n = (R @ f.normal).normalized(); c = fmw @ f.calc_center_median()
            if abs(n.y) > 0.9 and x0 < c.x < x1 and z0 < c.z < z1:
                kill.append(f)
        bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(fr.data); bm.free()
        print("MIRROR backing faces removed:", len(kill))
    S["mirror"] = root
    # console under the mirror with drinks
    S["console"], cm = mk.asset("ClassicConsole_01", (MIRROR_X, WALL_Y - 0.33, 0), rz=0, height=0.95)
    ctop = mk.dims(cm)[1].z
    S["console_top"] = ctop
    bt, bm_ = mk.asset("wine_bottles_01", (MIRROR_X - 0.5, WALL_Y - 0.3, ctop), keep=["wine_bottles_01_bordeaux"], height=0.3)
    bt2, _ = mk.asset("wine_bottles_01", (MIRROR_X - 0.38, WALL_Y - 0.36, ctop), keep=["wine_bottles_01_champagne"], height=0.31)
    S["glasses"] = []
    for i, (dx, dy) in enumerate(((0.05, -0.38), (0.16, -0.32))):
        S["glasses"] += PR.tumbler(f"tumbler{i}", (MIRROR_X + dx, WALL_Y + dy, ctop), fill=0.45)
    S["clock"], _ = mk.asset("mantel_clock_01", (MIRROR_X + 0.48, WALL_Y - 0.28, ctop), rz=0, height=0.2)
    S["lamp_console"] = PR.table_lamp("lamp_c", (MIRROR_X + 0.75 - 1.5, WALL_Y - 0.3, ctop), on=lamp_on, energy=22)
    # sofa facing the mirror, coffee table, armchair, daybed
    S["sofa"], sm = mk.asset("Sofa_01", (-0.4, -1.55, 0), rz=180, width=1.9)
    S["sofa_seat_z"] = 0.44
    S["table"], tm = mk.asset("CoffeeTable_01", (-0.4, -0.35, 0), rz=0, width=1.2)
    ttop = mk.dims(tm)[1].z; S["table_top"] = ttop
    S["glasses_table"] = PR.tumbler("tumbler_t1", (-0.55, -0.3, ttop), fill=0.6) + PR.coupe("coupe_t1", (-0.2, -0.45, ttop), fill=0.6)
    S["ashtray"] = PR.ashtray("ashtray_t", (-0.75, -0.5, ttop))
    cg, _ = mk.asset("cigarette_case", (-0.85, -0.2, ttop), rz=30, height=0.02, keep=["cigarette_case", "cigarette_case_cover_a", "cigarette_case_clip_a", "cigarette_case_cigarette_a", "cigarette_case_cigarette_b"])
    lt, _ = mk.asset("vintage_lighter", (-0.68, -0.15, ttop), rz=-20, height=0.06)
    S["armchair"], am = mk.asset("ArmChair_01", (1.55, -0.55, 0), rz=110, height=1.0)
    S["daybed"], dm = mk.asset("vintage_day_bed", (2.45, 0.9, 0), rz=90, width=2.0)
    S["side_table"], st = mk.asset("side_table_tall_01", (-1.65, -1.6, 0), height=0.66)
    S["lamp_side"] = PR.table_lamp("lamp_s", (-1.65, -1.6, mk.dims(st)[1].z), on=lamp_on, energy=30)
    S["plant"], _ = mk.asset("potted_plant_02", (2.55, -1.95, 0), height=1.1)
    S["frame"], _ = mk.asset("hanging_picture_frame_01", (-2.98, -1.0, 1.25), rz=90, height=0.75)
    S["frame2"], _ = mk.asset("fancy_picture_frame_01", (-1.4, WALL_Y - 0.01, 1.45), rz=0, height=0.45)
    # hat rack by the door
    S["hatrack"] = _hat_rack((-2.75, 1.75, 0))
    S["sofa_front"] = V((-0.4, -1.55, 0))
    if obs:
        S.update(observation())
    if fade and not explainer:
        mats = set()
        for o in bpy.data.objects:
            if o.type == 'MESH' and o.name.startswith(("apt_floor", "rug", "backwall", "lwall", "rwall", "skirt", "rail")):
                for sl in o.material_slots:
                    mats.add(sl.material)
        mk.fade_to_void([m for m in mats if m], center=(0, 0), r0=3.2, r1=5.6)
    return S


def _hat_rack(loc):
    wood = mk.tex_mat("dark_wood", 1.0, tint=(0.5, 0.38, 0.28))
    o = [cyl("hr_pole", (0, 0, 0.02), (0, 0, 1.75), 0.02, wood), PR.lathe("hr_base", [(0.0, 0.0), (0.22, 0.0), (0.2, 0.03), (0.04, 0.06), (0.0, 0.06)], wood)]
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        o.append(cyl(f"hr_hook{k}", (0, 0, 1.62), (math.cos(a) * 0.16, math.sin(a) * 0.16, 1.72), 0.012, wood))
    return mk.group("hatrack", o, loc)


def observation():
    """The closet behind the mirror (y > WALL_Y + WALL_T)."""
    S = {}
    y0 = WALL_Y + WALL_T
    dark = mk.tex_mat("dark_wooden_planks", 1.2, tint=(0.4, 0.33, 0.27))
    plast = mk.tex_mat("grey_plaster", 1.2, tint=(0.42, 0.38, 0.32))
    S["obs_walls"] = [box("obs_back", (0, y0 + 1.4, CEIL / 2), (2.6, 0.12, CEIL), plast),
                      box("obs_l", (-1.3, y0 + 0.7, CEIL / 2), (0.12, 1.4, CEIL), plast),
                      box("obs_r", (1.3, y0 + 0.7, CEIL / 2), (0.12, 1.4, CEIL), plast),
                      box("obs_floor", (0, y0 + 0.7, -0.025), (2.6, 1.4, 0.05), dark)]
    # back of the mirror: a plain plank frame around the see-through glass
    wood = mk.tex_mat("wood_table_worn", 1.0)
    mx = MIRROR_X
    hz0, hz1 = MIRROR_Z0 + 0.05, MIRROR_Z0 + MIRROR_H - 0.08
    for nm, c, sz in (("ob_fl", (mx - 0.4, y0 + 0.02, (hz0 + hz1) / 2), (0.08, 0.04, hz1 - hz0 + 0.16)),
                      ("ob_fr", (mx + 0.4, y0 + 0.02, (hz0 + hz1) / 2), (0.08, 0.04, hz1 - hz0 + 0.16)),
                      ("ob_fb", (mx, y0 + 0.02, hz0 - 0.04), (0.88, 0.04, 0.08)), ("ob_ft", (mx, y0 + 0.02, hz1 + 0.04), (0.88, 0.04, 0.08)),
                      ("ob_shelf", (mx, y0 + 0.1, hz0 - 0.1), (0.9, 0.2, 0.03))):
        box(nm, c, sz, wood, bevel=0.004)
    # observer's dark glass pane (seen from behind: transparent, slightly tinted)
    pane = None and box("obs_pane", (mx, y0 + 0.004, (hz0 + hz1) / 2), (0.72, 0.004, hz1 - hz0), mk.glass("obs_glass", (0.55, 0.55, 0.5), 0.02))
    S["obs_pane"] = pane
    # chair, small table, recorder, headphones, clipboard, ashtray, thermos, toilet
    S["obs_chair"], cm = mk.asset("dining_chair_02", (mx - 0.05, y0 + 0.85, 0), rz=180 - 180, height=0.97)
    S["obs_table"], tm = mk.asset("side_table_01", (mx + 0.55, y0 + 0.6, 0), rz=90, height=0.62)
    ttop = mk.dims(tm)[1].z; S["obs_table_top"] = ttop
    S["recorder"], S["recorder_parts"] = PR.recorder("recorder", (mx + 0.56, y0 + 0.66, ttop), rz=200)
    S["headphones"], _ = PR.headphones("phones", (mx + 0.4, y0 + 0.4, ttop), rz=20)
    S["clipboard"], _ = mk.asset("clipboard", (mx + 0.7, y0 + 0.36, ttop), rz=-15, height=0.04)
    S["obs_ashtray"] = PR.ashtray("ashtray_o", (mx + 0.38, y0 + 0.9, ttop), butts=6)
    S["thermos"], _ = mk.asset("modified_thermos", (mx - 0.65, y0 + 0.3, 0), height=0.31)
    S["toilet"], _ = PR.camp_toilet("camp_toilet", (-0.85, y0 + 1.05, 0), rz=10)
    S["cigs"], _ = mk.asset("cigarette_pack", (mx + 0.72, y0 + 0.92, ttop), rz=40, height=0.09)
    PR.cable("rec_cable", [V((mx + 0.45, y0 + 0.6, ttop + 0.05)), V((mx + 0.3, y0 + 0.2, ttop - 0.2)), V((mx - 0.2, y0 + 0.05, 0.4)), V((mx - 0.35, y0 + 0.02, hz0 - 0.1))])
    S["obs_bulb"] = mk.point("obs_bulb", (mx + 0.75, y0 + 1.1, 2.2), 6.0, (1.0, 0.55, 0.25), radius=0.05)
    return S


# ================================================================================================== STREET (exterior)
def _bay(name, c, w=2.4, h=2.6, depth=0.7, lit=(True, False, True), wall_m=None, trim_m=None, glow=(1.0, 0.62, 0.28)):
    """Angled three-window bay (SF Edwardian), centred at c (x, y = wall face, z = floor of the storey)."""
    o = []
    cx, cy, cz = c
    fw = w * 0.5; sw = math.hypot((w - fw) / 2, depth)
    ang = math.atan2(depth, (w - fw) / 2)
    gl_on = mk.emission(name + "_lit", glow, 2.2)
    gl_off = mk.glass(name + "_dark", (0.2, 0.22, 0.25), 0.03)
    panes = [((cx, cy - depth, cz), fw, 0.0), ((cx - fw / 2 - (w - fw) / 4, cy - depth / 2, cz), sw, -ang),
             ((cx + fw / 2 + (w - fw) / 4, cy - depth / 2, cz), sw, ang)]
    order = [1, 0, 2]
    for k, (p, pw, a) in enumerate(panes):
        rz = a
        o.append(box(name + f"_sill{k}", (p[0], p[1], p[2] + 0.75), (pw + 0.06, 0.12, 0.06), trim_m, rot=(0, 0, rz), bevel=0.01))
        o.append(box(name + f"_apron{k}", (p[0], p[1] + 0.02, p[2] + 0.38), (pw, 0.08, 0.72), wall_m, rot=(0, 0, rz)))
        o.append(box(name + f"_head{k}", (p[0], p[1] + 0.02, p[2] + h - 0.25), (pw, 0.1, 0.5), wall_m, rot=(0, 0, rz), bevel=0.01))
        o.append(box(name + f"_lintel{k}", (p[0], p[1] - 0.02, p[2] + h - 0.5), (pw + 0.05, 0.14, 0.08), trim_m, rot=(0, 0, rz), bevel=0.01))
        on = lit[order.index(k)] if k < 3 else False
        gm = gl_on if on else gl_off
        o.append(box(name + f"_glass{k}", (p[0], p[1] + 0.03, p[2] + 0.78 + (h - 1.3) / 2), (pw - 0.14, 0.02, h - 1.3), gm, rot=(0, 0, rz)))
        # sash frame
        for dz in (0.78, 0.78 + (h - 1.3) / 2, 0.78 + (h - 1.3)):
            o.append(box(name + f"_rail{k}{dz:.2f}", (p[0], p[1] - 0.01, p[2] + dz), (pw - 0.1, 0.06, 0.05), trim_m, rot=(0, 0, rz)))
        for sx in (-1, 1):
            dx, dy = math.cos(rz) * sx * (pw / 2 - 0.05), math.sin(rz) * sx * (pw / 2 - 0.05)
            o.append(box(name + f"_stile{k}{sx}", (p[0] + dx, p[1] + dy - 0.01, p[2] + 0.78 + (h - 1.3) / 2), (0.07, 0.07, h - 1.3), trim_m, rot=(0, 0, rz)))
        if on:     # drawn blind inside the lit window, half down
            o.append(box(name + f"_blind{k}", (p[0], p[1] + 0.08, p[2] + h - 0.75), (pw - 0.16, 0.01, 0.45), mat("blind_lit", (0.9, 0.7, 0.45), 0.6), rot=(0, 0, rz)))
    # bay roof + floor slabs
    for z in (cz, cz + h):
        o.append(box(name + f"_slab{z:.1f}", (cx, cy - depth / 2 + 0.02, z), (w + 0.1, depth + 0.1, 0.12), trim_m, bevel=0.02))
    return o


def street(lit_windows=True, door_open=0.0, lamp=True, wet=True, neon=True):
    """225 Chestnut St at night: three-storey stucco Edwardian apartment building with bay windows, entrance
    steps with iron railing, neighbours fading into the dark, wet street, sidewalk, a period street lamp,
    hydrant, manhole; a neon cocktail-glass sign down the block (the nightlife). Facade plane y = 0, street at -Y."""
    S = {}
    wall_m = mk.tex_mat("painted_plaster_wall", 2.0, tint=(0.78, 0.72, 0.6))
    wall2 = mk.tex_mat("plastered_wall", 2.0, tint=(0.6, 0.62, 0.62))
    trim_m = mat("st_trim", (0.82, 0.78, 0.7), 0.45, coat=0.2)
    side_m = mk.tex_mat("concrete_pavement", 1.0, tint=(0.62, 0.6, 0.56))
    asph = mk.tex_mat("worn_asphalt", 1.0, tint=(0.5, 0.5, 0.5))
    if wet:
        for m in (asph, side_m):
            p = m.node_tree.nodes["Principled BSDF"]; p.inputs['Coat Weight'].default_value = 0.8; p.inputs['Coat Roughness'].default_value = 0.05
    W = 8.0; FH = 3.2
    S["facade"] = []
    # ground storey: entrance recess at x in [1.2, 2.6], garage-like solid elsewhere with two windows
    g0 = []
    g0.append(box("f0_left", (-2.2, 0.15, FH / 2 + 0.6), (3.6, 0.3, FH - 0.0), wall_m))
    g0.append(box("f0_right", (3.3, 0.15, FH / 2 + 0.6), (1.4, 0.3, FH), wall_m))
    g0.append(box("f0_top", (1.9, 0.15, FH + 0.35), (1.4, 0.3, 0.5), wall_m))
    g0.append(box("f0_recess", (1.9, 1.3, FH / 2 + 0.6), (1.4, 0.2, FH), wall2))
    for sx in (1.2, 2.6):
        g0.append(box(f"f0_jamb{sx}", (sx, 0.75, FH / 2 + 0.6), (0.06, 1.2, FH), wall2))
    # base / plinth
    g0.append(box("plinth", (0, 0.1, 0.3), (W, 0.4, 0.6), mk.tex_mat("concrete_wall_006", 1.0, tint=(0.5, 0.5, 0.48))))
    S["facade"] += g0
    # entrance steps (5) up to the door, iron railing
    for i in range(5):
        S["facade"].append(box(f"step{i}", (1.9, -0.05 + i * 0.27 - 0.9 + 0.62, 0.12 + i * 0.12 - 0.06), (1.3, 0.3, 0.12 + i * 0.0), side_m, bevel=0.01))
    iron = mat("iron", (0.03, 0.03, 0.03), 0.4, 0.6)
    for sx in (1.22, 2.58):
        pts = [(sx, -0.9 + j * 0.27, 0.18 + j * 0.12) for j in range(6)]
        for (x, y, z) in pts:
            S["facade"].append(cyl(f"rail_post{sx}{y:.2f}", (x, y, z), (x, y, z + 0.9), 0.012, iron, 12))
        S["facade"].append(cyl(f"rail_top{sx}", (sx, -0.9, 1.08), (sx, 0.45, 1.68), 0.018, iron, 12))
    # door in the recess (glass panel lit from inside)
    dg, dh = PR.door("st_door", (1.47, 1.2, 0.6), rz=0, open_deg=door_open, w=0.86)
    S["door_hinge"] = dh
    S["entry_light"] = mk.point("entry_light", (1.9, 0.9, 3.1), 18.0, (1.0, 0.65, 0.3), radius=0.08)
    S["facade"].append(sphere_lamp((1.9, 0.92, 3.15)))
    # upper storeys: wall + two bays each
    for k in range(2):
        z0 = 0.6 + FH * (k + 1)
        S["facade"].append(box(f"wall{k}", (0, 0.15, z0 + FH / 2), (W, 0.3, FH), wall_m))
        for j, bx in enumerate((-1.9, 2.0)):
            lit = (True, True, False) if (k == 0 and j == 1 and lit_windows) else ((False, True, False) if (k == 1 and j == 0 and lit_windows) else (False, False, False))
            S["facade"] += _bay(f"bay{k}{j}", (bx, 0.0, z0 + 0.15), lit=lit, wall_m=wall_m, trim_m=trim_m)
        S["facade"].append(box(f"belt{k}", (0, -0.03, z0 + 0.05), (W + 0.1, 0.12, 0.12), trim_m, bevel=0.02))
    # cornice with brackets
    zt = 0.6 + FH * 3
    S["facade"].append(box("cornice", (0, -0.25, zt + 0.15), (W + 0.4, 0.8, 0.22), trim_m, bevel=0.03))
    S["facade"].append(box("cornice2", (0, -0.1, zt - 0.05), (W + 0.2, 0.5, 0.18), trim_m, bevel=0.02))
    for i in range(17):
        S["facade"].append(box(f"bracket{i}", (-W / 2 + 0.25 + i * (W - 0.5) / 16, -0.15, zt - 0.25), (0.1, 0.35, 0.25), trim_m, bevel=0.015))
    # neighbours (darker, set back/forward, fading)
    for nm, x0, w_, h_, dy, tint in (("nb_l", -8.2, 8.0, 9.0, 0.4, (0.5, 0.48, 0.44)), ("nb_r", 8.1, 8.0, 12.5, 0.2, (0.55, 0.55, 0.53))):
        nbw = mk.tex_mat("painted_plaster_wall", 2.0, tint=tint)
        S["facade"].append(box(nm, (x0, dy + 0.15, h_ / 2), (w_, 0.3, h_), nbw))
        for r in range(int(h_ // 3)):
            for c_ in range(3):
                lit = (r + c_) % 4 == 1 and lit_windows
                wx = x0 - w_ / 2 + 1.4 + c_ * 2.6; wz = 1.6 + r * 3.0
                S["facade"].append(box(f"{nm}_w{r}{c_}", (wx, dy - 0.01, wz), (1.1, 0.04, 1.6), mk.emission(f"{nm}_lit{r}{c_}", (1.0, 0.6, 0.25), 1.2) if lit else mk.glass("nb_dark", (0.15, 0.16, 0.18), 0.04)))
                S["facade"].append(box(f"{nm}_wf{r}{c_}", (wx, dy - 0.03, wz - 0.85), (1.3, 0.12, 0.08), trim_m))
    # sidewalk, curb, street
    S["sidewalk"] = box("sidewalk", (0, -1.6, -0.06), (30, 3.2, 0.12), side_m)
    S["curb"] = box("curb", (0, -3.25, -0.06), (30, 0.18, 0.14), mk.tex_mat("concrete_wall_006", 1.0, tint=(0.55, 0.55, 0.52)), bevel=0.01)
    S["road"] = box("road", (0, -7.5, -0.17), (30, 8.5, 0.1), asph)
    # street lamp, hydrant, manhole
    if lamp:
        S["lamp"], lm = mk.asset("street_lamp_01", (-1.0, -2.9, 0), rz=90, height=3.9)
        top = mk.dims(lm)[1]
        S["lamp_light"] = mk.spot("lamp_light", (-1.0, -2.6, 3.6), (-0.6, -1.5, 0), 900.0, (1.0, 0.68, 0.32), size_deg=95, blend=0.6, radius=0.15)
        S["lamp_glow"] = mk.point("lamp_glow", (-1.0, -2.65, 3.55), 30.0, (1.0, 0.7, 0.35), radius=0.12)
    S["hydrant"], _ = mk.asset("fire_hydrant", (-3.4, -2.8, 0), rz=0, height=0.75, keep=["fire_hydrant_aged", "fire_hydrant_cap_01_aged", "fire_hydrant_cap_02_aged", "fire_hydrant_cap_03_aged", "fire_hydrant_chain_aged"], tint=None)
    S["manhole"], _ = mk.asset("water_manhole_cover", (2.5, -6.0, -0.115), height=0.07)
    if neon:
        S["neon"] = neon_cocktail((-11.0, -0.5, 4.2))
    mats = set()
    for o in bpy.data.objects:
        if o.type == 'MESH':
            for sl in o.material_slots:
                if sl.material and not sl.material.name.startswith(("bay", "nb_l_lit", "nb_r_lit", "neon", "blind_lit")):
                    mats.add(sl.material)
    mk.fade_to_void([m for m in mats if m and m.node_tree.nodes.get("Principled BSDF")], center=(0.5, -2.0), r0=7.5, r1=12.0)
    return S


def sphere_lamp(c):
    return mk.sphere("entry_globe", c, 0.12, mk.emission("globe", (1.0, 0.78, 0.5), 8.0))


def neon_cocktail(c, col=(1.0, 0.12, 0.35), strength=25.0):
    """A neon martini-glass sign on a bracket (no lettering)."""
    m = mk.emission("neon_tube", col, strength)
    o = []
    pts = [(-0.45, 0.55), (0.45, 0.55), (0.0, 0.05), (-0.45, 0.55)]
    for (a, b), (c2, d) in zip(pts[:-1], pts[1:]):
        o.append(cyl("neon_seg", (a, 0, b), (c2, 0, d), 0.018, m, 12))
    o.append(cyl("neon_stem", (0, 0, 0.05), (0, 0, -0.45), 0.018, m, 12))
    o.append(cyl("neon_foot", (-0.25, 0, -0.45), (0.25, 0, -0.45), 0.018, m, 12))
    o.append(mk.sphere("neon_olive", (0.12, 0, 0.42), 0.06, mk.emission("neon_olive", (0.6, 1.0, 0.2), strength)))
    o.append(box("neon_back", (0, 0.08, 0.05), (1.3, 0.04, 1.3), mat("neon_backing", (0.05, 0.05, 0.05), 0.6)))
    o.append(cyl("neon_arm", (0, 0.1, 0.75), (0, 1.2, 0.75), 0.03, mat("iron", (0.03, 0.03, 0.03), 0.4, 0.6)))
    o.append(mk.point("neon_light", (0, -0.4, 0.2), 120.0, col, radius=0.3))
    return mk.group("neon_sign", o, c, math.radians(90))


# ================================================================================================== MAP
def _street_grid(m, dark=0.6, block=0.085, line=0.005):
    """Faint street grid on the map slabs (world XY, SF's grid rotated ~9.5 deg), multiplied into the base colour."""
    N = m.node_tree.nodes; L = m.node_tree.links; p = N["Principled BSDF"]
    geo = N.new("ShaderNodeNewGeometry")
    rot = N.new("ShaderNodeVectorRotate"); rot.rotation_type = 'Z_AXIS'; rot.inputs['Angle'].default_value = math.radians(9.5)
    L.new(geo.outputs['Position'], rot.inputs['Vector'])
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(rot.outputs[0], sep.inputs[0])
    acc = None
    for ax in ('X', 'Y'):
        md = N.new("ShaderNodeMath"); md.operation = 'PINGPONG'; md.inputs[1].default_value = block / 2
        L.new(sep.outputs[ax], md.inputs[0])
        st = N.new("ShaderNodeMath"); st.operation = 'LESS_THAN'; st.inputs[1].default_value = line / 2
        L.new(md.outputs[0], st.inputs[0])
        if acc is None:
            acc = st
        else:
            mx = N.new("ShaderNodeMath"); mx.operation = 'MAXIMUM'; L.new(acc.outputs[0], mx.inputs[0]); L.new(st.outputs[0], mx.inputs[1]); acc = mx
    mix = N.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    L.new(acc.outputs[0], mix.inputs['Factor'])
    mix.inputs[6].default_value = p.inputs['Base Color'].default_value; mix.inputs[7].default_value = (dark, dark, dark, 1)
    L.new(mix.outputs[2], p.inputs['Base Color'])
    return m


def _hull(pts):
    pts = sorted(set(pts))
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def _round_poly(pts, n=3):
    """Chaikin corner cutting."""
    for _ in range(n):
        q = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            q += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        pts = q
    return pts


def sf_map(highlight=("North Beach", "Telegraph Hill"), pin=(37.80431, -122.40715), pin_h=0.9, explain=True):
    """Stylised 3D map of San Francisco (37 neighbourhood slabs, SF open data via click_that_hood), dark blue-grey
    ground, water around, the 225 Chestnut St pin in Seldom yellow. 1 unit = 1 km."""
    d = json.load(open(os.path.join(mk.HERE, "data", "sf_neighborhoods.geojson")))
    lat0, lon0 = 37.77, -122.44
    kx = 111.32 * math.cos(math.radians(lat0)); ky = 110.57
    def P(lon, lat):
        return ((lon - lon0) * kx, (lat - lat0) * ky)
    land = _street_grid(mat("map_land", (0.2, 0.22, 0.26), 0.55), 0.82)
    hi_m = _street_grid(mat("map_hot", (0.78, 1.0, 0.0), 0.4, emit=(0.78, 1.0, 0.0), estr=0.6), 0.86)
    edge = mat("map_edge", (0.3, 0.33, 0.37), 0.5)
    water = mat("map_water", (0.05, 0.07, 0.1), 0.25, coat=0.6)
    S = {"slabs": []}
    import bmesh
    for f in d["features"]:
        nm = f["properties"].get("name", "")
        g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for k, poly in enumerate(polys):
            ring = poly[0]
            pts = [P(lon, lat) for lon, lat in ring[:-1]]
            if len(pts) < 3:
                continue
            bm = bmesh.new()
            vs = [bm.verts.new((x, y, 0)) for x, y in pts]
            try:
                face = bm.faces.new(vs)
            except ValueError:
                bm.free(); continue
            hot = any(h_ in nm for h_ in highlight)
            hgt = 0.12 if hot else 0.06
            if hot:      # real district outline (SF open data), smoothed by a morphological opening (no jagged piers)
                pts = [tuple(c) for c in json.load(open(os.path.join(mk.HERE, "data", "district_northbeach_smooth.json")))["ring"][:-1]]
                bm.free(); bm = bmesh.new()
                vs = [bm.verts.new((x, y, 0)) for x, y in pts]
                face = bm.faces.new(vs)
            r = bmesh.ops.extrude_face_region(bm, geom=[face])
            for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]:
                v.co.z = hgt
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free()
            o = bpy.data.objects.new(f"nb_{nm}_{k}", me); bpy.context.collection.objects.link(o)
            # shrink a touch so neighbourhood borders read as gaps
            cx = sum(x for x, y in pts) / len(pts); cy = sum(y for x, y in pts) / len(pts)
            for v in me.vertices:
                v.co.x = cx + (v.co.x - cx) * 0.985; v.co.y = cy + (v.co.y - cy) * 0.985
            me.materials.append(hi_m if hot else land)
            bv = o.modifiers.new("bev", "BEVEL"); bv.width = 0.025 if hot else 0.01; bv.segments = 3; bv.limit_method = 'ANGLE'
            S["slabs"].append(o)
    S["water"] = box("water", (0, 0, -0.03), (60, 60, 0.02), water)
    px, py = P(pin[1], pin[0])
    S["pin_xy"] = (px, py)
    pinm = mat("pin_y", (0.78, 1.0, 0.0), 0.3, emit=(0.78, 1.0, 0.0), estr=2.5)
    S["pin"] = [mk.lathe("pin", [(0.0, 0.0), (0.012, 0.05), (0.03, pin_h - 0.1), (0.07, pin_h - 0.05), (0.075, pin_h), (0.06, pin_h + 0.05), (0.0, pin_h + 0.07)],
                         pinm, (px, py, 0.12))]
    S["pin_light"] = mk.point("pin_light", (px, py - 0.1, 0.6), 30.0, (0.78, 1.0, 0.0), radius=0.1)
    mk.world((0.035, 0.04, 0.05), 1.0)
    return S


# ================================================================================================== DESK (macro set)
def desk(lamp=True, top_tex="wood_table_worn", steel=True):
    """1950s government steel desk with a green banker's lamp, blotter, telephone; returns the top height."""
    S = {}
    if steel:
        S["desk"], dm = mk.asset("metal_office_desk", (0, 0, 0), height=0.76, tint=None)
    else:
        S["desk"], dm = mk.asset("WoodenTable_02", (0, 0, 0), height=0.76)
    top = mk.dims(dm)[1].z; S["top"] = top
    S["blotter"] = box("blotter", (0.05, -0.05, top + 0.003), (0.62, 0.45, 0.006), mk.tex_mat("brown_leather", 1.0, tint=(0.25, 0.4, 0.3)), bevel=0.002)
    if lamp:
        brass = mat("brass", (0.8, 0.6, 0.3), 0.25, 1.0)
        shade = mat("bankers_green", (0.05, 0.3, 0.12), 0.12, coat=1.0, trans=0.2)
        o = [mk.lathe("bl_base", [(0.0, 0.0), (0.09, 0.0), (0.085, 0.02), (0.02, 0.03), (0.0, 0.03)], brass),
             cyl("bl_pole", (0, 0, 0.03), (0, 0, 0.36), 0.009, brass)]
        sh = box("bl_shade", (0, -0.03, 0.38), (0.36, 0.13, 0.07), shade, bevel=0.03)
        o.append(sh)
        o.append(mk.area("bl_light", (0, -0.03, 0.34), (0, -0.03, 0.0), 0.2, 25.0, (1.0, 0.72, 0.4), shape='RECTANGLE', size_y=0.08))
        S["lamp"] = mk.group("bankers_lamp", o, (-0.55, 0.22, top))
    return S


def explainerize(hot=(), keep_world=False, ground=True):
    """Explainer look (ENGAGEMENT_RULES 3): every mesh becomes matte blue-grey clay, the `hot` objects Seldom yellow,
    the world a dark blue-grey (never pitch black)."""
    base = mat("exp_clay", (0.32, 0.35, 0.4), 0.6)
    base2 = mat("exp_clay2", (0.24, 0.27, 0.31), 0.65)
    hot_m = mat("exp_hot", (0.78, 1.0, 0.0), 0.35, emit=(0.78, 1.0, 0.0), estr=0.35)
    hot_names = set()
    for h in hot:
        objs = [h] + list(h.children_recursive) if hasattr(h, "children_recursive") else [h]
        for o in objs:
            hot_names.add(o.name)
    for o in bpy.data.objects:
        if o.type not in ('MESH', 'CURVE'):
            continue
        m = hot_m if o.name in hot_names else (base2 if o.name.startswith(("apt_floor", "obs_floor", "rug")) else base)
        if o.type == 'MESH':
            o.data.materials.clear(); o.data.materials.append(m)
            for p in o.data.polygons:
                p.material_index = 0
        else:
            o.data.materials.clear(); o.data.materials.append(m)
    for o in list(bpy.data.objects):
        if o.type == 'LIGHT':
            bpy.data.objects.remove(o, do_unlink=True)
    if not keep_world:
        mk.world((0.09, 0.1, 0.12), 1.0)
    if ground:
        box("exp_ground", (0, 0, -0.08), (60, 60, 0.04), mat("exp_ground", (0.1, 0.11, 0.13), 0.7))
