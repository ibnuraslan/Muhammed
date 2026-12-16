"""The Tripo house with real door/window openings, the interior room set, the outside stair, yard dressing."""
import bpy, bmesh, math, random
from hh_common import *

HS = 8.5                 # house scale (Tripo unit cube -> metres)
WIN = dict(y=(-0.315 * HS, -0.17 * HS), z=(0.185 * HS, 0.36 * HS))
DOOR = dict(y=(0.145 * HS, 0.31 * HS), z=(0.05 * HS, 0.31 * HS))
FLOOR_Z = 0.42           # interior floor = door threshold
CEIL_Z = 3.55

def cut_openings(house):
    """Delete the facade faces inside the door and window rectangles; return facade plane x."""
    me = house.data
    bm = bmesh.new(); bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    M = house.matrix_world
    xs = []
    kill = []
    for f in bm.faces:
        c = M @ f.calc_center_median()
        n = (M.to_3x3() @ f.normal).normalized()
        if c.x < 2.5:
            continue
        for R, pad in ((WIN, 0.0), (DOOR, 0.0)):
            if R["y"][0] - pad <= c.y <= R["y"][1] + pad and R["z"][0] <= c.z <= R["z"][1]:
                kill.append(f)
                if n.x > 0.6:
                    xs.append(c.x)
                break
    xs.sort()
    wall_x = xs[len(xs) // 2] if xs else 3.5
    bmesh.ops.delete(bm, geom=list(set(kill)), context="FACES")
    bm.to_mesh(me); bm.free()
    return wall_x

def wall_with_holes(name, c, mat, x, y0, y1, z0, z1, holes, step=0.05, normal=-1):
    """Vertical wall in the plane x=const spanning y0..y1, z0..z1 minus rectangular holes [(ya,yb,za,zb)]."""
    ys = sorted(set([y0, y1] + [h[0] for h in holes] + [h[1] for h in holes]))
    zs = sorted(set([z0, z1] + [h[2] for h in holes] + [h[3] for h in holes]))
    verts, faces, uvs = [], [], []
    idx = {}
    for i, y in enumerate(ys):
        for j, z in enumerate(zs):
            idx[i, j] = len(verts); verts.append((x, y, z)); uvs.append((y, z))
    for i in range(len(ys) - 1):
        for j in range(len(zs) - 1):
            cy = 0.5 * (ys[i] + ys[i + 1]); cz = 0.5 * (zs[j] + zs[j + 1])
            if any(h[0] <= cy <= h[1] and h[2] <= cz <= h[3] for h in holes):
                continue
            q = (idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1])
            faces.append(q if normal < 0 else q[::-1])
    return mesh_obj(name, verts, faces, c, mat, uvs)

def build_house(c, ci):
    house = import_glb(f"{TRIPO}/house.glb", c, "House")
    house.scale = (HS, HS, HS)
    bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active = house
    house.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    cut_openings(house)
    wall_x = 2.84            # measured facade plane (raycast); back -3.54, sides -3.97 / +3.76
    print("HOUSE facade x =", wall_x)
    # --- interior room (inset 0.25 m)
    xf = wall_x - 0.22
    plaster = ph_material("plastered_wall", 0.5, "InteriorPlaster")
    ph_tint(plaster, (1.25, 1.2, 1.08))
    floor_m = ph_material("concrete_floor_worn_001", 0.5, "InteriorFloor")
    ph_tint(floor_m, (1.05, 0.92, 0.75))
    ceil_m = ph_material("painted_plaster_wall", 0.5, "InteriorCeiling")
    holes = [(WIN["y"][0], WIN["y"][1], WIN["z"][0], WIN["z"][1]), (DOOR["y"][0], DOOR["y"][1], FLOOR_Z, DOOR["z"][1])]
    xb, yl, yr = -3.3, -3.75, 3.52
    wall_with_holes("Room_Front", ci, plaster, xf, yl, yr, 0.0, CEIL_Z, holes, normal=-1)
    wall_with_holes("Room_Back", ci, plaster, xb, yl, yr, 0.0, CEIL_Z, [], normal=1)
    # side walls (planes y=const)
    for nm, y, s in (("Room_L", yl, 1), ("Room_R", yr, -1)):
        v = [(xb, y, 0), (xf, y, 0), (xf, y, CEIL_Z), (xb, y, CEIL_Z)]
        f = [(0, 1, 2, 3)] if s < 0 else [(3, 2, 1, 0)]
        mesh_obj(nm, v, f, ci, plaster, uvs=[(xb, 0), (xf, 0), (xf, CEIL_Z), (xb, CEIL_Z)])
    mesh_obj("Room_Floor", [(xb, yl, FLOOR_Z), (xf, yl, FLOOR_Z), (xf, yr, FLOOR_Z), (xb, yr, FLOOR_Z)], [(0, 1, 2, 3)], ci, floor_m,
             uvs=[(xb, yl), (xf, yl), (xf, yr), (xb, yr)])
    mesh_obj("Room_Ceiling", [(xb, yl, CEIL_Z), (xb, yr, CEIL_Z), (xf, yr, CEIL_Z), (xf, yl, CEIL_Z)], [(0, 1, 2, 3)], ci, ceil_m,
             uvs=[(xb, yl), (xb, yr), (xf, yr), (xf, yl)])
    # opening reveals (between facade and room wall)
    rev_m = plaster
    for (ya, yb, za, zb) in holes:
        za = max(za, 0.0)
        box("Reveal", (wall_x - xf + 0.06, yb - ya + 0.0, 0.04), ((wall_x + xf) / 2, (ya + yb) / 2, za - 0.02), ci, rev_m)
        box("Reveal", (wall_x - xf + 0.06, yb - ya + 0.0, 0.04), ((wall_x + xf) / 2, (ya + yb) / 2, zb + 0.02), ci, rev_m)
        box("Reveal", (wall_x - xf + 0.06, 0.04, zb - za), ((wall_x + xf) / 2, ya - 0.02, (za + zb) / 2), ci, rev_m)
        box("Reveal", (wall_x - xf + 0.06, 0.04, zb - za), ((wall_x + xf) / 2, yb + 0.02, (za + zb) / 2), ci, rev_m)
    # skirting
    skirt_m = simple_mat("Skirt", (0.25, 0.22, 0.2), 0.6)
    box("Skirt_B", (0.02, yr - yl, 0.12), (xb + 0.01, 0, FLOOR_Z + 0.06), ci, skirt_m)
    # --- window: aluminium frame, one fixed glazed casement, one casement open outward
    alu = simple_mat("WindowFrame", (0.33, 0.30, 0.26), 0.45, 0.6)
    glass = bpy.data.materials.new("WindowGlass"); glass.use_nodes = True
    gb = glass.node_tree.nodes["Principled BSDF"]
    gb.inputs["Base Color"].default_value = (0.8, 0.85, 0.85, 1); gb.inputs["Roughness"].default_value = 0.02
    gb.inputs["Transmission Weight"].default_value = 1.0; gb.inputs["IOR"].default_value = 1.05
    (ya, yb), (za, zb) = WIN["y"], WIN["z"]
    fx = wall_x - 0.06
    win = []
    for nm, s, l in (("Win_FrameB", (0.08, yb - ya, 0.06), ((ya + yb) / 2, za + 0.03)), ("Win_FrameT", (0.08, yb - ya, 0.06), ((ya + yb) / 2, zb - 0.03))):
        win.append(box(nm, s, (fx, l[0], l[1]), ci, alu))
    for nm, y in (("Win_FrameL", ya + 0.03), ("Win_FrameM", (ya + yb) / 2), ("Win_FrameR", yb - 0.03)):
        win.append(box(nm, (0.08, 0.06, zb - za), (fx, y, (za + zb) / 2), ci, alu))
    wm = (ya + yb) / 2
    box("Win_GlassFixed", (0.01, wm - ya - 0.06, zb - za - 0.1), (fx, (ya + wm) / 2, (za + zb) / 2), ci, glass)
    # open casement: hinge on the right jamb (yb), swung 100 deg outward
    hinge = bpy.data.objects.new("Win_CasementHinge", None); ci.objects.link(hinge)
    hinge.location = (wall_x + 0.02, yb - 0.03, (za + zb) / 2); hinge.rotation_euler = (0, 0, math.radians(-100))
    cw = yb - wm - 0.06
    for nm, s, l in (("Cas_T", (0.04, cw, 0.04), (0, -cw / 2, (zb - za) / 2 - 0.08)), ("Cas_B", (0.04, cw, 0.04), (0, -cw / 2, -(zb - za) / 2 + 0.08)),
                     ("Cas_L", (0.04, 0.04, zb - za - 0.16), (0, -cw + 0.02, 0)), ("Cas_R", (0.04, 0.04, zb - za - 0.16), (0, -0.02, 0))):
        o = box(nm, s, (l[0], l[1], l[2]), ci, alu); o.parent = hinge
    o = box("Cas_Glass", (0.01, cw - 0.06, zb - za - 0.2), (0, -cw / 2, 0), ci, glass); o.parent = hinge
    # sill
    box("Win_Sill", (0.35, yb - ya + 0.2, 0.06), (wall_x + 0.08, (ya + yb) / 2, za - 0.03), ci, ph_material("brushed_concrete", 1.0, "BarrierConcrete"))
    # --- door: two red leaves hinged at the jambs
    (dya, dyb), (dza, dzb) = DOOR["y"], (FLOOR_Z, DOOR["z"][1])
    red = simple_mat("DoorRed", (0.33, 0.05, 0.04), 0.45)
    brass = simple_mat("Brass", (0.75, 0.55, 0.25), 0.3, 1.0)
    leaves = []
    lw = (dyb - dya) / 2 - 0.02
    for side, yh in ((-1, dya + 0.02), (1, dyb - 0.02)):
        h = bpy.data.objects.new(f"DoorHinge_{side}", None); ci.objects.link(h)
        h.location = (wall_x + 0.035, yh, dza)    # hinge on the outer face: opens flat against the facade
        lf = box(f"DoorLeaf_{side}", (0.05, lw, dzb - dza - 0.02), (0, -side * lw / 2, (dzb - dza) / 2), ci, red, bevel=0.005)
        lf.parent = h
        for k, zz in enumerate((0.55, 1.45)):
            p = box(f"DoorPanel_{side}_{k}", (0.02, lw - 0.16, 0.7), (0.03, -side * lw / 2, zz), ci, red, bevel=0.01); p.parent = h
        ring = box(f"DoorRing_{side}", (0.03, 0.06, 0.06), (0.06, -side * (lw - 0.08), 1.05), ci, brass); ring.parent = h
        leaves.append(h)
    box("Door_Step", (0.6, dyb - dya + 0.5, FLOOR_Z), (wall_x + 0.25, (dya + dyb) / 2, FLOOR_Z / 2), c, ph_material("brushed_concrete", 1.0, "BarrierConcrete"))
    return dict(house=house, wall_x=wall_x, xf=xf, xb=xb, yl=yl, yr=yr, leaves=leaves, hinge=hinge)

def door_state(H, f, open_deg):
    for h in H["leaves"]:
        side = 1 if h.name.endswith("_1") else -1
        h.rotation_euler = (0, 0, math.radians(open_deg) * side)
        h.keyframe_insert("rotation_euler", frame=f, index=2)

def build_outside_stair(c, H):
    """Dog-leg concrete stair on the -Y side wall up to the roof (rural houses often have one)."""
    conc = ph_material("brushed_concrete", 1.0, "BarrierConcrete")
    rail_m = simple_mat("StairRail", (0.12, 0.12, 0.13), 0.5, 0.8)
    roof_z = 7.55
    y_w = -3.97               # side wall plane
    n1, rise = 20, roof_z / 40
    run = 0.27
    x0 = 2.6
    steps = []
    # flight A along the wall going -X
    for k in range(n1):
        x = x0 - k * run
        steps.append(box(f"StairA_{k}", (run + 0.02, 1.1, 0.18), (x - run / 2, y_w - 1.75, (k + 1) * rise - 0.09), c, conc))
    xl = x0 - n1 * run
    box("StairLanding", (1.0, 2.3, 0.2), (xl - 0.5, y_w - 1.17, n1 * rise - 0.1), c, conc)
    # flight B going back +X, outer
    for k in range(n1):
        x = xl + k * run
        steps.append(box(f"StairB_{k}", (run + 0.02, 1.1, 0.18), (x + run / 2, y_w - 0.6, (n1 + k + 1) * rise - 0.09), c, conc))
    # stringer walls (solid concrete under flights)
    for nm, yy, za, zb, xa, xb2 in (("StringerA", y_w - 0.6, 0, n1 * rise, x0, xl), ("StringerB", y_w - 1.8, n1 * rise, roof_z, xl, x0)):
        v = [(xa, yy - 0.55, za), (xb2, yy - 0.55, zb), (xb2, yy - 0.55, zb - 0.35), (xa, yy - 0.55, za - 0.35)]
    # top platform bridging to the roof
    box("StairTop", (0.9, 1.3, 0.2), (x0 - 0.15, y_w - 0.55, roof_z - 0.1), c, conc)
    box("ParapetStep", (0.9, 0.5, 0.25), (x0 - 0.15, y_w + 0.3, roof_z + 0.12), c, conc)
    # posts + rail along outer edges
    for k in range(0, n1 + 1, 4):
        box(f"RailPostA_{k}", (0.04, 0.04, 1.0), (x0 - k * run, y_w - 2.28, k * rise + 0.5), c, rail_m)
        box(f"RailPostB_{k}", (0.04, 0.04, 1.0), (xl + k * run, y_w - 1.15, (n1 + k) * rise + 0.5), c, rail_m)
    for nm, yy, za, zb, xa, xb2 in (("RailA", y_w - 2.28, 1.0, n1 * rise + 1.0, x0, xl), ("RailB", y_w - 1.15, n1 * rise + 1.0, roof_z + 1.0, xl, x0)):
        L = math.hypot(xb2 - xa, zb - za)
        o = box(nm, (L, 0.05, 0.05), ((xa + xb2) / 2, yy, (za + zb) / 2), c, rail_m)
        o.rotation_euler = (0, -math.atan2(zb - za, xb2 - xa), 0)
    return dict(roof_z=roof_z, x0=x0, xl=xl, y_w=y_w, run=run, rise=rise, n1=n1)

def build_roof(c):
    """Textured roof slab inside the parapet + simple rooftop dressing (washing line, pots, bucket)."""
    m = ph_material("concrete_floor_worn_001", 0.6, "RoofSlab")
    ph_tint(m, (0.75, 0.73, 0.7))
    x0, x1, y0, y1, z = -3.25, 2.55, -3.68, 3.45, 7.745
    mesh_obj("RoofSlab", [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], c, m,
             uvs=[(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    pole_m = simple_mat("LinePole", (0.2, 0.2, 0.22), 0.5, 0.7)
    for x in (-2.8, 1.9):
        box("LinePole", (0.04, 0.04, 1.7), (x, 2.9, z + 0.85), c, pole_m)
    box("Washline", (4.7, 0.006, 0.006), (-0.45, 2.9, z + 1.62), c, pole_m)
    cols = [(0.6, 0.1, 0.1), (0.15, 0.3, 0.55), (0.85, 0.82, 0.7), (0.3, 0.45, 0.25)]
    for k, x in enumerate((-2.2, -1.3, -0.4, 0.6)):
        box(f"Laundry{k}", (0.5, 0.01, 0.6), (x, 2.9, z + 1.3), c, simple_mat(f"Cloth{k}", cols[k], 0.8))
    append_ph_model("planter_pot_clay", c, "RoofPot1", loc=(-2.8, -3.2, z))
    append_ph_model("planter_pot_clay", c, "RoofPot2", loc=(-2.3, -3.25, z))
    append_ph_model("wooden_bucket_01", c, "RoofBucket", loc=(-2.9, -0.5, z))
    append_ph_model("plastic_monobloc_chair_01", c, "RoofChair", loc=(-2.3, 1.2, z), rot=(0, 0, 0.8))

def build_interior_props(ci, H):
    """Kitchen/living/bed room dressing. Returns dict of key props."""
    P = {}
    fz = FLOOR_Z
    xf, xb, yl, yr = H["xf"], H["xb"], H["yl"], H["yr"]
    P["table"] = append_ph_model("painted_wooden_table", ci, "Table", loc=(xf - 1.35, -1.6, fz), rot=(0, 0, math.pi / 2))
    for o in list(P["table"].children):
        if o.name.startswith("06_old"):
            bpy.data.objects.remove(o)
    P["table"].scale = (0.55, 0.8, 0.83)
    P["stool1"] = append_ph_model("chinese_stool", ci, "Stool1", loc=(xf - 2.2, -1.4, fz), rot=(0, 0, 0.2))
    P["stool2"] = append_ph_model("wooden_stool_01", ci, "Stool2", loc=(xf - 0.5, -1.6, fz), rot=(0, 0, 0.3))
    P["shelf"] = append_ph_model("painted_wooden_shelves", ci, "Shelf", loc=(xf - 2.6, yl + 0.22, fz), rot=(0, 0, 0))
    P["cabinet"] = append_ph_model("painted_wooden_cabinet", ci, "Cabinet", loc=(xb + 0.3, -1.2, fz), rot=(0, 0, -math.pi / 2))
    P["bed"] = append_ph_model("old_bed_frame", ci, "Bed", loc=(xb + 1.3, yr - 1.0, fz), rot=(0, 0, 0))
    P["pillows"] = append_ph_model("throw_pillows_01", ci, "Pillows", loc=(xb + 0.45, yr - 1.3, fz), rot=(0, 0, math.pi / 2), scale=0.7)
    # mattress, pillow and quilt on the bed frame (bed centre (-2.0, 2.52), springs ~0.43 m)
    mat_m = simple_mat("Mattress", (0.78, 0.74, 0.66), 0.85)
    box("Mattress", (0.86, 1.92, 0.15), (xb + 1.3, yr - 1.0, fz + 0.505), ci, mat_m, bevel=0.04)
    box("BedPillow", (0.55, 0.32, 0.11), (xb + 1.3, yr - 0.22, fz + 0.635), ci, simple_mat("PillowCloth", (0.9, 0.88, 0.82), 0.8), bevel=0.04)

    P["kettle"] = append_ph_model("vintage_electric_kettle", ci, "Kettle", loc=(xb + 0.35, -0.6, fz + 0.9))
    P["pot"] = append_ph_model("pot_enamel_01", ci, "EnamelPot", loc=(xb + 0.35, -1.6, fz + 0.9))
    P["thermos"] = append_ph_model("plastic_thermos", ci, "Thermos", loc=(xf - 0.4, yl + 0.3, fz))
    P["bucket"] = append_ph_model("wooden_bucket_01", ci, "Bucket", loc=(xf - 0.5, yl + 0.9, fz))
    P["broom"] = append_ph_model("plastic_broom", ci, "Broom", loc=(xb + 0.15, yl + 0.3, fz), rot=(0.12, 0, 0))
    P["basket"] = append_ph_model("wicker_basket_01", ci, "Basket", loc=(xb + 0.6, 0.6, fz))
    P["boots"] = append_ph_model("rubber_boots", ci, "Boots", loc=(xf - 0.35, 3.1, fz), rot=(0, 0, 1.4))
    P["crate"] = append_ph_model("plastic_crate_01", ci, "Crate", loc=(xb + 0.5, 1.6, fz))
    # hanging bulb over the table
    P["socket"] = append_ph_model("pull_chain_light_socket", ci, "BulbSocket", loc=(xf - 1.35, -1.6, 2.65))
    cord = box("BulbCord", (0.008, 0.008, CEIL_Z - 2.7), (xf - 1.35, -1.6, (CEIL_Z + 2.7) / 2), ci, simple_mat("Cord", (0.02, 0.02, 0.02), 0.6))
    bulb_m = emit_mat("BulbGlow", (1.0, 0.75, 0.45), 30.0)
    bulb = bpy.data.objects.new("BulbGlass", bpy.data.meshes.new("BulbGlass"))
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.045); bm.to_mesh(bulb.data); bm.free()
    ci.objects.link(bulb); bulb.location = (xf - 1.35, -1.6, 2.58); bulb.data.materials.append(bulb_m)
    for p in bulb.data.polygons:
        p.use_smooth = True
    pl = bpy.data.lights.new("BulbLight", "POINT"); pl.energy = 60; pl.color = (1.0, 0.72, 0.42); pl.shadow_soft_size = 0.05
    lo = bpy.data.objects.new("BulbLight", pl); ci.objects.link(lo); lo.location = (xf - 1.35, -1.6, 2.5)
    P["bulb"] = bulb; P["bulb_light"] = lo
    # the swing pivot for the bulb (cord + bulb + socket + light) at the ceiling
    piv = bpy.data.objects.new("BulbPivot", None); ci.objects.link(piv); piv.location = (xf - 1.35, -1.6, CEIL_Z)
    bpy.context.view_layer.update()
    for o in (cord, bulb, lo, P["socket"]):
        mw = o.matrix_world.copy(); o.parent = piv; o.matrix_parent_inverse = piv.matrix_world.inverted()
    P["bulb_pivot"] = piv
    # interior bounce fill (soft, warm) so the room never goes black
    fl = bpy.data.lights.new("RoomFill", "AREA"); fl.energy = 120; fl.size = 3.0; fl.color = (1.0, 0.9, 0.78)
    fo = bpy.data.objects.new("RoomFill", fl); ci.objects.link(fo); fo.location = (0.0, 0.0, CEIL_Z - 0.05)
    P["fill"] = fo
    # moonlight over the bed corner (S11 must never go black)
    ml = bpy.data.lights.new("BedMoon", "AREA"); ml.energy = 35; ml.size = 1.5; ml.color = (0.6, 0.7, 1.0)
    mo = bpy.data.objects.new("BedMoon", ml); ci.objects.link(mo); mo.location = (xb + 1.6, yr - 1.2, CEIL_Z - 0.1)
    # window daylight portal-ish area light just inside the window
    wl = bpy.data.lights.new("WindowSpill", "AREA"); wl.energy = 0; wl.size = 1.3; wl.color = (0.85, 0.9, 1.0)
    wo = bpy.data.objects.new("WindowSpill", wl); ci.objects.link(wo)
    wo.location = (xf - 0.05, sum(WIN["y"]) / 2, sum(WIN["z"]) / 2); wo.rotation_euler = (0, -math.pi / 2, 0)
    P["window_spill"] = wo
    return P

def build_dressing(c, ci):
    from hh_common import lighten_shared
    """Dense, story-plausible set dressing (yard, slopes, landscape, interior clutter)."""
    import random
    import hh_env as E
    rnd = random.Random(7)
    src = {}
    def get(asset):
        if asset not in src:
            src[asset] = append_ph_model(asset, c, asset + "_SRC", loc=(0, 0, -100))
            lighten_shared(src[asset])
        return src[asset]
    def put(asset, name, loc, rot=0.0, scale=1.0, coll=None):
        return instance_of(get(asset), name, coll or c, loc, (0, 0, rot), scale)
    Y = 0.02
    # yard along the house front and island edges (clear of the walk paths / excavator swing)
    put("planter_pot_clay", "YardPot1", (3.15, 0.35, Y), 0.3, 1.3)
    put("planter_pot_clay", "YardPot2", (3.2, 0.8, Y), 1.1, 1.1)
    put("shrub_04", "PotShrub1", (3.15, 0.35, Y + 0.25), 0.0, 0.35)
    put("metal_jerrycan", "Jerrycan1", (3.25, 3.35, Y), 0.4)
    box("RedBasin", (0.5, 0.5, 0.16), (4.0, -3.0, 0.1), c, simple_mat("RedPlastic", (0.75, 0.05, 0.04), 0.35), bevel=0.05)
    box("BlueBarrel", (0.5, 0.5, 0.8), (3.4, -3.8, 0.42), c, simple_mat("BluePlastic", (0.05, 0.2, 0.7), 0.35), bevel=0.08)
    box("GreenHoseReel", (0.4, 0.15, 0.4), (3.0, 3.0, 0.25), c, simple_mat("GreenPlastic", (0.1, 0.55, 0.12), 0.4), bevel=0.06)
    box("YellowBucket", (0.3, 0.3, 0.32), (5.9, 3.6, 0.17), c, simple_mat("YellowPlastic", (0.95, 0.7, 0.05), 0.35), bevel=0.05)
    put("metal_jerrycan", "Jerrycan2", (3.55, 3.45, Y), 1.4)
    put("plastic_crate_01", "YardCrate1", (4.3, 3.7, Y), 0.2)
    put("plastic_crate_01", "YardCrate2", (4.3, 3.7, Y + 0.31), 0.5)
    put("plastic_monobloc_chair_01", "YardChair", (5.3, 3.3, Y), 2.6)
    put("old_tyre", "TyrePlanter", (6.4, -6.6, Y), 0.0)
    put("shrub_02", "TyreShrub", (6.4, -6.6, Y + 0.15), 0.0, 0.4)
    put("wooden_bucket_01", "YardBucket", (3.35, -3.35, Y), 0.0)
    put("cement_bag", "CementBag1", (9.5, -7.2, Y), 0.3)
    put("cement_bag", "CementBag2", (9.9, -7.1, Y + 0.14), 1.2)
    put("wooden_crate_01", "YardCrateW", (-4.3, 3.4, Y), 0.6)
    put("rusted_spade_01", "Spade", (-4.0, -4.3, Y + 0.45), 0.0)
    put("wooden_ladder", "Ladder", (-3.75, 1.5, Y), 1.57)
    # vegetable patch (rows of greens) beside the yard
    for r in range(5):
        for k in range(9):
            put("grass_medium_01", f"Veg_{r}_{k}", (6.2 + k * 0.38 + rnd.uniform(-0.05, 0.05), 5.4 + r * 0.55, Y), rnd.uniform(0, 6.28), rnd.uniform(0.45, 0.6))
    soil = ph_material("farm_soil", 0.5, "PatchSoil")
    box("VegPatch", (3.8, 2.9, 0.05), (7.7, 6.5, 0.0), c, soil)
    # shrubs along the retaining walls and behind the house
    for k, (x, y, a) in enumerate(((12.0, 7.8, "shrub_01"), (16.5, -5.9, "shrub_02"), (-6.5, -8.6, "shrub_01"), (-9.5, 7.9, "shrub_04"),
                                   (-12.0, -7.5, "shrub_02"), (-15.0, 6.5, "shrub_01"), (20.0, 5.6, "shrub_04"))):
        put(a, f"WallShrub{k}", (x, y, Y), rnd.uniform(0, 6.28), rnd.uniform(0.8, 1.2))
    put("shrub_01", "YardTree", (-9.0, 0.5, Y), 0.5, 2.2)
    # shrubs on the outer slopes
    k = 0
    for x in range(-150, 151, 13):
        for side in (1, -1):
            y = E.edge_y(x, side, E.DW + E.SR * 0.55)
            put(rnd.choice(["shrub_01", "shrub_02", "shrub_04"]), f"SlopeShrub{k}", (x + rnd.uniform(-3, 3), y, E.DZ * 0.45), rnd.uniform(0, 6.28), rnd.uniform(0.7, 1.3))
            k += 1
    # landscape: trees between the paddies, power poles along the service lane
    for k in range(16):
        ang = rnd.uniform(0, 6.28); r = rnd.uniform(55, 160)
        x, y = r * math.cos(ang), r * math.sin(ang)
        if abs(y) < E.hw(x) + E.DW + E.SR + 12:
            continue
        put("shrub_04", f"FieldTree{k}", (x, y, 0.0), rnd.uniform(0, 6.28), rnd.uniform(3.0, 4.5))
    for k, x in enumerate(range(-120, 121, 30)):
        y = -(E.hw(x) + E.DW + E.SR + 9.5)
        put("modular_electricity_poles", f"Pole{k}", (x, y, 0.0), 0.0, 1.0)
    # interior clutter on the cabinet / shelves
    put("ceramic_pot", "IntPot", (-3.0, -1.0, 1.32), 0.0, 0.8, ci)
    put("jug_01", "IntJug", (-3.05, -1.35, 1.32), 0.0, 1.0, ci)
    put("food_pears_asian_01", "IntPears", (0.0, -3.6, 1.12), 0.0, 1.0, ci)
    put("yellow_onion", "IntOnion", (0.12, -3.62, 1.12), 0.0, 1.0, ci)
    put("wicker_basket_01", "IntBasket2", (-1.0, 3.25, 0.42), 0.5, 1.0, ci)
    hook_m = simple_mat("HangCoat", (0.18, 0.2, 0.25), 0.85)
    box("WallCoat", (0.05, 0.45, 0.8), (-3.27, 0.8, 2.0), ci, hook_m, bevel=0.02)
    box("WallHat", (0.3, 0.3, 0.08), (-3.2, 1.4, 2.35), ci, simple_mat("StrawHat", (0.75, 0.62, 0.38), 0.8), bevel=0.03)
    # hide the source hierarchies
    for s_ in src.values():
        for o in [s_] + list(s_.children_recursive):
            o.hide_render = True; o.hide_viewport = True

def fix_stretched_uvs(obj, k=25.0, img_px=2048):
    """Tripo house: some big facade faces map a sliver of the atlas, so one texel row (grout / a red island edge)
    is smeared into a long line across the wall. Faces whose world-area / UV-area is an outlier (k x median) get their
    UVs collapsed onto the face's UV centroid: they read as plain wall colour instead of a stretched stripe."""
    import numpy as np
    me = obj.data; uv = me.uv_layers.active.data
    ratios = []
    for p in me.polygons:
        us = [uv[li].uv.copy() for li in p.loop_indices]
        a = 0.0
        for i in range(1, len(us) - 1):
            e1 = us[i] - us[0]; e2 = us[i + 1] - us[0]
            a += abs(e1.x * e2.y - e1.y * e2.x) * 0.5
        ratios.append(p.area / max(a * img_px * img_px, 1e-6))
    r = np.array(ratios); med = float(np.median(r)); n = 0
    for p, q in zip(me.polygons, r):
        if q > k * med and p.area > 0.02:
            c = sum((uv[li].uv for li in p.loop_indices), __import__("mathutils").Vector((0, 0))) / len(p.loop_indices)
            for li in p.loop_indices:
                uv[li].uv = c
            n += 1
    print("fix_stretched_uvs", obj.name, "faces", n, "median", round(med, 6))
    return n
