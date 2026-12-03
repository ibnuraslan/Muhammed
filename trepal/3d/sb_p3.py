"""Trepal Part 3 storyboard (the bottles).   python3 sb_p3.py P3-05 /out/dir"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import tk, rk, tsets as T
from sb_p1 import finish, alt_world, clear_near
from sb_p2 import exp_finish, bench_scene

SHOTS = {}


def shot(sid):
    def d(f):
        SHOTS[sid] = f
        return f
    return d


def evidence_bag(name, loc, size=(0.2, 0.3), rz=0.0):
    m = rk.mat("evbag", (0.9, 0.9, 0.88), 0.15, alpha=0.35)
    o = T.box(name, loc, (size[0], size[1], 0.01), m, rot=(0, 0, math.radians(rz)), bevel=0.004)
    T.box(name + "_label", (loc[0], loc[1] + size[1] * 0.35, loc[2] + 0.006), (size[0] * 0.8, size[1] * 0.18, 0.001), rk.mat("evlabel", (0.85, 0.82, 0.7), 0.7), rot=(0, 0, math.radians(rz)))
    return o


def gloved(fig):
    """Investigators wear pale latex gloves: tint the hands (gloves = a material swap on the hand region)."""
    return fig


@shot("P3-01")
def s01(out):
    carr, trep = alt_world(grove=True)
    T.sun_key(elev=40, azim=-60, energy=2.4)
    W = carr["world"]
    try:
        tk.ph("covered_car", tuple(W((2.0, -10.5, 0))), rz=90, width=4.6)
    except Exception:
        pass
    box_m = rk.mat("evbox", (0.62, 0.52, 0.38), 0.85)
    for i, (x, y, hd) in enumerate(((-1.6, -6.2, 0), (-0.2, -7.4, 10), (1.4, -8.5, -10))):
        f = tk.Fig(f"inv{i}", "man", ["shirt", "polo", "stripe"][i]).place(tuple(W((x, y, 0))), 180 + hd).walk(0.2 + i * 0.3)
        bpy.context.view_layer.update()
        c = (f.h.bone_tail("wrist.L") + f.h.bone_tail("wrist.R")) / 2
        f.reach("L", c + Vector((0.15, -0.25, 0.35))); f.reach("R", c + Vector((-0.15, -0.25, 0.35)))
        bpy.context.view_layer.update()
        c = (f.h.bone_tail("wrist.L") + f.h.bone_tail("wrist.R")) / 2
        T.box(f"evbox{i}", tuple(c + Vector((0, -0.12, 0.02))), (0.45, 0.32, 0.28), box_m)
    for o in [o for o in bpy.data.objects if o.name.startswith("mb_")]:
        bpy.data.objects.remove(o, do_unlink=True)   # mailbox sat cut off at the frame corner
    rk.camera(tuple(W((-6.5, -13.2, 2.4))), tuple(W((-0.5, -6.0, 1.1))), lens=32)
    return finish(out, center=tuple(W((0, -6, 0))), extent=14, fig_target=tuple(W((0, -7, 1))), luma=17)


@shot("P3-02")
def s02(out):
    K = T.kitchen()
    x, y, z = K["counter"]
    for i in range(4):
        T.lathe(f"jar{i}", [(0, 0), (0.045, 0), (0.045, 0.14), (0.035, 0.16), (0, 0.16)], rk.mat("jar_glass", (0.8, 0.82, 0.8), 0.05), (x - 1.2 + i * 0.25, y - 0.05, z))
    evidence_bag("bag1", (x - 0.3, y - 0.12, z + 0.01))
    evidence_bag("bag2", (x - 0.05, y - 0.1, z + 0.01), rz=12)
    a = tk.Fig("inv1", "man", "shirt").place((x - 0.42, y - 0.5, 0), 180).stand(lean=14, weight="L", look=(35, 0))
    a.reach("L", (x - 0.4, y - 0.14, z + 0.05)); a.reach("R", (x - 0.22, y - 0.14, z + 0.05))
    b = tk.Fig("inv2", "woman", "w_blouse_navy").place((x + 0.08, y - 0.5, 0), 175).stand(lean=12, weight="R", look=(35, 0))
    b.reach("L", (x - 0.1, y - 0.12, z + 0.05)); b.reach("R", (x + 0.06, y - 0.12, z + 0.05))
    rk.camera((x - 2.6, y - 2.9, 1.95), (x - 0.15, y - 0.2, 0.95), lens=32)
    return finish(out, center=(x, y, 0), extent=6, fig_target=(x, y - 0.7, 1.1), luma=17)


@shot("P3-03")
def s03(out):
    """Explainer: what everyone in the house consumed. Household items in a grid; everything fades except the
    glass cola bottle, the one item they all shared."""
    T.exp_slab()
    dim = rk.mat("exp_dim", (0.3, 0.31, 0.33), 0.7)
    hot = T.mat("seldom_yellow_exp", (0.78, 1.0, 0.0), 0.4, emit=(0.78, 1.0, 0.0), estr=0.6)
    sc = 2.2
    # real Poly Haven household items in matte clay: milk jug, groceries (cans + carton), flour sack, water pitcher,
    # fruit; only the glass cola bottle lights up
    items = {"milk": ("plastic_bottle_gallon", 0.62), "groceries": ("long_life_food", 0.42), "flour": ("cement_bag", 0.32),
             "jug": ("jug_01", 0.5), "fruit": ("food_apple_01", 0.2)}
    def place(k, x, y, m):
        if k == "bottle":
            T.clay_override(T.cola_bottle("b", (0, 0, 0), fill=0.0, cap=False), m)
            for o in [o for o in bpy.data.objects if o.name == "b"]:
                o.location = (x, y, 0); o.scale = (sc, sc, sc)
            return
        aid, h = items[k]
        root, ms = tk.ph(aid, (x, y, 0), rz=20, height=h if k != "flour" else None, width=0.5 if k == "flour" else None)
        T.clay_override(ms, m)
        if k == "fruit":
            for dx, dy in ((0.14, 0.06), (-0.1, 0.1)):
                r2, m2 = tk.ph(aid, (x + dx, y + dy, 0), rz=dx * 300, height=h); T.clay_override(m2, m)
    for i, k in enumerate(("jug", "milk", "flour", "groceries", "bottle", "fruit")):
        x = -0.75 + (i % 3) * 0.75; y = 0.35 - (i // 3) * 0.7
        place(k, x, y, hot if k == "bottle" else dim)
    rk.camera((0, -2.5, 1.9), (0, -0.05, 0.15), lens=34)
    return exp_finish(out)


@shot("P3-04")
def s04(out):
    K = T.kitchen()
    fx, fy, _ = K["fridge"]
    cx, cy = fx - 0.45, fy - 0.85         # the investigator lifts the carrier off the floor in front of the fridge
    a = tk.Fig("inv", "man", "shirt").place((cx, cy - 0.32, 0), 180).stand(lean=14, weight="R", look=(18, 0))
    hz = 0.86                              # carried at waist height, held by the end panels
    a.reach("L", (cx - 0.15, cy, hz)); a.reach("R", (cx + 0.15, cy, hz))
    g, b = T.carrier8((cx, cy, hz - 0.12), rz=0)
    rk.camera((cx - 2.7, cy - 1.3, 1.5), (cx + 0.05, cy - 0.15, 0.85), lens=34)
    return finish(out, center=(fx, fy, 0), extent=5, fig_target=(cx, cy - 0.3, 0.7), luma=17)


@shot("P3-05")
def s05(out):
    T.box("floor", (0, 0, -0.05), (2, 2, 0.1), T.tex("old_linoleum_flooring_01", 0.8))
    g, b = T.carrier8((0, 0, 0))
    rk.area("k", (0.3, -0.5, 0.9), (0, 0, 0.1), 0.4, 18, (1.0, 0.8, 0.55))
    rk.area("rim", (-0.2, 0.6, 0.6), (0, 0, 0.12), 0.3, 10, (1.0, 0.7, 0.4))
    rk.camera((0.22, -0.48, 0.42), (0, 0, 0.13), lens=50, fstop=5.6)
    return finish(out, center=(0, 0, 0.1), extent=1.5, luma=22)


@shot("P3-06")
def s06(out):
    K = T.kitchen()
    x, y, z = K["counter"]
    g, b = T.carrier8((x + 0.6, y - 0.05, z), rz=-8)
    rk.spot("worklamp", (x + 0.9, y - 0.4, z + 0.8), (x + 0.6, y - 0.05, z), 160, (1.0, 0.85, 0.6), 35, 0.5, 0.05)
    rk.camera((x + 0.05, y - 1.05, z + 0.45), (x + 0.6, y - 0.05, z + 0.13), lens=40)
    return finish(out, center=(x, y - 1, 0), extent=6, luma=17)


def carrier_top(highlight):
    T.exp_slab()
    g, b = T.carrier8((0, 0, 0), rz=0, handle=False)
    for k, parts in b:
        if k in highlight:
            T.hot(parts)
        else:
            T.clay_override(parts, rk.mat("exp_dim", (0.22, 0.23, 0.24), 0.7))
    T.clay_override([o for o in g.children if o.name.startswith("car_")], rk.mat("exp_clay", (0.72, 0.72, 0.7), 0.6))


@shot("P3-07")
def s07(out):
    carrier_top(("empty",))
    rk.camera((0.0, -0.12, 0.72), (0, 0, 0.06), lens=40)
    return exp_finish(out)


@shot("P3-08")
def s08(out):
    T.box("floor", (0, 0, -0.05), (2, 2, 0.1), T.tex("old_linoleum_flooring_01", 0.8))
    g, b = T.carrier8((0, 0, 0))
    rk.area("k", (-0.3, -0.5, 0.8), (0, -0.04, 0.22), 0.3, 18, (1.0, 0.8, 0.55))
    rk.camera((-0.12, -0.42, 0.42), (-0.02, -0.04, 0.2), lens=55, fstop=5.0)
    return finish(out, center=(0, 0, 0.1), extent=1.5, luma=22)


@shot("P3-09")
def s09(out):
    carrier_top(("broken",))
    rk.camera((0.02, -0.14, 0.62), (0.02, 0.0, 0.05), lens=40)
    return exp_finish(out)


def fbi_lab():
    L = T.lab("fbilab")
    return L


@shot("P3-10")
def s10(out):
    """FBI lab: an empty bottle upright in an evidence stand; a technician rinses it into a test tube with a pipette."""
    L = fbi_lab()
    bx, by, bz = L["island"]
    py = by - 0.3
    T.cola_bottle("ev_bottle", (bx - 0.15, py, bz), fill=0.0, cap=False)
    T.box("ev_stand", (bx - 0.15, py, bz + 0.01), (0.12, 0.12, 0.02), rk.mat("stand_steel", (0.6, 0.6, 0.6), 0.3, 0.8))
    T.box("tube_rack", (bx + 0.2, py + 0.05, bz + 0.03), (0.22, 0.06, 0.06), rk.mat("rack_white", (0.8, 0.8, 0.78), 0.5))
    for i in range(6):
        T.lathe(f"tube{i}", [(0, 0), (0.008, 0.005), (0.008, 0.1), (0, 0.1)], rk.mat("tube_glass", (0.85, 0.88, 0.86), 0.05), (bx + 0.11 + i * 0.035, py + 0.05, bz + 0.02))
    t = tk.Fig("tech", "man", "shirt").place((bx - 0.3, py - 0.42, 0), 180).stand(lean=12, weight="L", look=(30, 0))
    pip_tip = Vector((bx - 0.15, py, bz + 0.26))
    t.reach("R", pip_tip + Vector((0.02, -0.03, 0.15)))
    t.reach("L", (bx - 0.19, py - 0.04, bz + 0.12))
    T.cyl("pipette", pip_tip, pip_tip + Vector((0.02, -0.03, 0.16)), 0.005, rk.mat("pipette", (0.85, 0.88, 0.86), 0.1))
    rk.spot("lab_key", (bx + 1.0, by - 1.5, 2.4), (bx - 0.1, py, bz + 0.1), 600, (0.95, 0.95, 1.0), 30, 0.5, 0.1)
    rk.camera((bx + 1.05, by - 1.45, 1.55), (bx - 0.15, py - 0.1, bz + 0.15), lens=38)
    return finish(out, center=(bx, by, 0), extent=4, fig_target=(bx - 0.3, py - 0.4, 1.1), luma=18)


@shot("P3-11")
def s11(out):
    bench_scene()
    T.cola_bottle("bottle", (0, 0, 0.94), fill=0.9)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.14, minor_radius=0.012, location=(0, 0, 1.25))
    bpy.context.active_object.data.materials.append(rk.emission("ringlight", (1.0, 0.95, 0.85), 3.0))
    bpy.context.active_object.visible_camera = False      # ring light lights the glass but stays out of frame
    rk.area("k", (-0.5, -0.6, 1.3), (0, 0, 1.05), 0.4, 15, (1.0, 0.9, 0.8))
    rk.area("rim", (0.45, 0.5, 1.3), (0, 0, 1.1), 0.3, 25, (1.0, 0.95, 0.9))
    rk.camera((0.32, -0.75, 1.2), (0, 0, 1.1), lens=50, fstop=5.6)
    return finish(out, center=(0, 0, 1), extent=2, luma=22)


def chart_trace(x0, y0, z, w=0.3, spike_at=0.55, h=0.07, ink=None, name="trace"):
    """Strip-chart recorder trace: a flat inked line with one sharp peak (the thallium line), on the paper plane."""
    ink = ink or rk.mat("chart_ink", (0.08, 0.1, 0.25), 0.4)
    rng = random.Random(4); n = 60; prev = None
    for i in range(n + 1):
        t = i / n
        dy = 0.004 * rng.uniform(-1, 1) + h * math.exp(-((t - spike_at) / 0.025) ** 2)
        p = Vector((x0 + t * w, y0 + dy, z))
        if prev is not None:
            T.cyl(name, prev, p, 0.0012, ink, verts=6, caps=False)
        prev = p


@shot("P3-12")
def s12(out):
    """The recorder's paper: the trace jumps in one sharp peak; behind it, soft, the full bottle caught in RED."""
    bench_scene()
    T.box("recorder", (0, 0, 1.0), (0.42, 0.34, 0.12), rk.mat("inst_beige", (0.74, 0.72, 0.66), 0.45), bevel=0.01)
    T.paper("chart", (0, -0.02, 1.062), (0.32, 0.24), rk.mat("chart_paper", (0.86, 0.85, 0.8), 0.8))
    gm = rk.mat("chart_grid", (0.5, 0.55, 0.6), 0.6)
    for k in range(9):
        T.box("grid", (-0.15 + k * 0.0375, -0.02, 1.0625), (0.0008, 0.24, 0.0003), gm)
    for k in range(7):
        T.box("gridh", (0, -0.13 + k * 0.0367, 1.0625), (0.32, 0.0008, 0.0003), gm)
    chart_trace(-0.15, -0.08, 1.064)
    T.cyl("pen_arm", (0.02, -0.01, 1.07), (0.2, 0.12, 1.09), 0.003, rk.mat("pen_arm", (0.3, 0.3, 0.3), 0.3, 0.8))
    T.cola_bottle("bottle", (0.12, 0.42, 0.94), fill=0.9)
    rk.accent((0.12, 0.42, 1.06), energy=220, size_deg=14, offset=(0.4, 0.5, 0.4))
    rk.spot("chart_key", (-0.3, -0.5, 1.6), (0, -0.02, 1.06), 160, (1.0, 0.95, 0.85), 25, 0.5, 0.1)
    rk.camera((-0.05, -0.42, 1.3), (0.02, 0.05, 1.07), lens=45, fstop=3.5, focus=0.48)
    return finish(out, center=(0, 0, 1.0), extent=2, luma=22)


@shot("P3-13")
def s13(out):
    K = T.kitchen()
    tx, ty, tz = K["table"]
    for i, (dx, dy) in enumerate(((-0.4, -0.25), (0.4, -0.25), (-0.4, 0.25), (0.4, 0.25))):
        T.plate(f"pl{i}", (tx + dx, ty + dy, tz))
        T.glass_tumbler(f"gl{i}", (tx + dx + 0.2, ty + dy * 1.75, tz))
    for i in range(2):
        T.cola_bottle(f"b{i}", (tx - 0.05 + i * 0.12, ty, tz), fill=0.6 - i * 0.4)
    rk.camera((tx + 1.8, ty - 1.9, 1.5), (tx, ty, 0.8), lens=36, fstop=5.6)
    return finish(out, center=(tx, ty, 0), extent=5, luma=17)


def fridge_interior(full=6, extra=False):
    """Inside a 1980s fridge, interior light on: almond liner, wire shelves, a plastic gallon milk jug, an egg carton,
    a butter dish, condiment jars, leftovers, a lettuce in the crisper, the cardboard carrier of glass cola bottles
    at the back of the bottom shelf, the open door with its own shelves at frame right."""
    liner = rk.mat("fridge_in", (0.86, 0.84, 0.78), 0.4)
    T.box("f_back", (0, 0.32, 0.6), (0.7, 0.02, 1.2), liner); T.box("f_l", (-0.35, 0, 0.6), (0.02, 0.66, 1.2), liner)
    T.box("f_r", (0.35, 0, 0.6), (0.02, 0.66, 1.2), liner); T.box("f_floor", (0, 0, -0.01), (0.7, 0.66, 0.02), liner)
    T.box("f_top", (0, 0, 1.2), (0.7, 0.66, 0.02), liner)
    wire = rk.mat("f_wire", (0.75, 0.75, 0.72), 0.3, 0.7)
    for z in (0.42, 0.8):
        T.box("f_shelf_frame", (0, -0.31, z), (0.68, 0.015, 0.015), wire)
        for k in range(14):
            T.box("f_wire", (-0.32 + k * 0.05, 0, z), (0.006, 0.62, 0.006), wire)
    # bottom shelf: the carrier at the back, crisper drawer front-left
    T.carrier8((0.08, 0.12, 0.0), rz=0, empties=0, full=full, broken=0)
    T.box("crisper", (-0.2, -0.12, 0.08), (0.26, 0.36, 0.16), rk.mat("crisper", (0.85, 0.88, 0.86), 0.1, alpha=0.45))
    T.sphere("lettuce", (-0.2, -0.12, 0.09), 0.07, rk.mat("lettuce", (0.4, 0.55, 0.25), 0.6), (1.1, 1.0, 0.8), seg=20)
    # middle shelf: milk jug, egg carton, butter dish
    jug = rk.mat("milk_jug", (0.92, 0.92, 0.9), 0.3, alpha=0.9)
    T.lathe("milk", [(0, 0), (0.07, 0), (0.075, 0.02), (0.075, 0.2), (0.04, 0.25), (0.022, 0.27), (0.022, 0.29), (0, 0.29)], jug, (-0.2, 0.05, 0.43), seg=4)
    T.lathe("milk_cap", [(0, 0.29), (0.024, 0.29), (0.024, 0.31), (0, 0.31)], rk.mat("jug_cap", (0.25, 0.35, 0.55), 0.4), (-0.2, 0.05, 0.43))
    eggm = rk.mat("egg", (0.92, 0.86, 0.72), 0.5); cart = rk.mat("egg_carton", (0.7, 0.68, 0.6), 0.9)
    T.box("egg_carton", (0.08, -0.05, 0.455), (0.3, 0.12, 0.05), cart)
    for i in range(6):
        for j in range(2):
            T.sphere("egg", (-0.045 + i * 0.05, -0.075 + j * 0.05, 0.49), 0.021, eggm, (1, 1, 1.3), seg=14)
    T.box("butter_dish", (0.24, 0.1, 0.45), (0.17, 0.08, 0.04), rk.mat("dish_glass", (0.85, 0.88, 0.86), 0.1))
    T.box("butter", (0.24, 0.1, 0.48), (0.12, 0.05, 0.03), rk.mat("butter", (0.92, 0.82, 0.48), 0.5))
    # top shelf: condiment jars (mustard, pickles, mayonnaise), leftovers in a covered bowl
    for i, (col, h_) in enumerate((((0.75, 0.58, 0.1), 0.14), ((0.3, 0.38, 0.15), 0.12), ((0.9, 0.88, 0.8), 0.11))):
        x = -0.24 + i * 0.1
        T.lathe(f"jar{i}", [(0, 0), (0.035, 0), (0.035, h_), (0, h_)], rk.mat(f"jar{i}", col, 0.25), (x, 0.0, 0.81))
        T.lathe(f"jar{i}_lid", [(0, h_), (0.037, h_), (0.037, h_ + 0.015), (0, h_ + 0.015)], rk.mat("jar_lid", (0.6, 0.6, 0.55), 0.3, 0.8), (x, 0.0, 0.81))
    T.lathe("bowl", [(0, 0), (0.05, 0), (0.09, 0.06), (0.092, 0.065)], rk.mat("bowl", (0.7, 0.75, 0.7), 0.3), (0.18, 0.08, 0.81))
    T.box("bowl_foil", (0.18, 0.08, 0.878), (0.19, 0.19, 0.004), rk.mat("foil", (0.75, 0.75, 0.73), 0.25, 1.0))
    # open door with door shelves
    door = rk.mat("fridge_door_in", (0.86, 0.82, 0.72), 0.4)
    dg = rk.empty("door_g", (0.36, -0.34, 0)); dg.rotation_euler.z = math.radians(-70)
    parts = [T.box("door_panel", (0.35, 0, 0.6), (0.7, 0.04, 1.2), door)]
    for z in (0.25, 0.6, 0.95):
        parts.append(T.box("door_shelf", (0.35, -0.06, z), (0.6, 0.1, 0.012), door))
        parts.append(T.box("door_lip", (0.35, -0.11, z + 0.04), (0.6, 0.008, 0.08), rk.mat("door_lip", (0.85, 0.88, 0.86), 0.1, alpha=0.5)))
    for i in range(3):
        parts.append(T.lathe(f"dbottle{i}", [(0, 0), (0.025, 0), (0.025, 0.16), (0.012, 0.2), (0, 0.2)], rk.mat("juice", (0.85, 0.6, 0.2), 0.2), (0.15 + i * 0.07, -0.06, 0.612)))
    for o in parts:
        o.parent = dg
    rk.area("fridge_lamp", (0.2, 0.15, 1.12), (0, 0, 0.4), 0.15, 45, (0.92, 0.96, 1.0))
    rk.area("fridge_fill", (0.0, -0.5, 0.7), (0, 0.1, 0.4), 0.6, 15, (0.9, 0.95, 1.0))


@shot("P3-14")
def s14(out):
    """Inside the fridge, cold light: the carrier with more bottles behind milk and jars."""
    fridge_interior(full=8, extra=True)
    rk.spot("shelf_key", (-0.1, -0.5, 0.5), (0.08, 0.12, 0.15), 25, (0.92, 0.96, 1.0), 35, 0.6, 0.05)
    rk.camera((-0.14, -1.0, 0.38), (0.05, 0.1, 0.2), lens=36, fstop=8)
    return finish(out, center=(0, 0, 0.3), extent=2, luma=26)


@shot("P3-15")
def s15(out):
    bench_scene()
    T.cola_bottle("bottle", (0, 0, 0.94), fill=0.9)
    rk.area("k", (-0.3, -0.3, 1.4), (0, 0, 1.17), 0.3, 12, (1.0, 0.85, 0.6))
    rk.area("rim", (0.3, 0.35, 1.3), (0, 0, 1.17), 0.2, 8, (1.0, 0.7, 0.4))
    rk.camera((0.09, -0.16, 1.215), (0, 0, 1.172), lens=85, fstop=8.0)
    return finish(out, center=(0, 0, 1.17), extent=1, luma=22)


@shot("P3-16")
def s16(out):
    bench_scene()
    parts = T.cola_bottle("bottle", (0, 0, 0.94), fill=0.9, accent=True)
    try:
        tk.ph("magnifying_glass_01", (0.12, -0.12, 1.2), rz=40, width=0.25, floor=False)
    except Exception:
        pass
    rk.accent((0, 0, 1.17), energy=25, size_deg=10, offset=(0.25, -0.3, 0.3))
    rk.area("k", (-0.3, -0.3, 1.4), (0, 0, 1.17), 0.3, 8, (1.0, 0.85, 0.6))
    rk.camera((0.08, -0.15, 1.22), (0, 0, 1.175), lens=85, fstop=8.0)
    return finish(out, center=(0, 0, 1.17), extent=1, luma=22)


@shot("P3-17")
def s17(out):
    T.exp_slab()
    b = T.cola_bottle("bottle", (0, 0, 0), fill=0.0, cap=False)
    T.clay_override(b, rk.mat("exp_clay", (0.72, 0.72, 0.7), 0.6))
    cap = T.crown_cap("cap", (0, 0, 0.08), rk.mat("seldom_yellow_exp", (0.78, 1.0, 0.0), 0.4, emit=(0.78, 1.0, 0.0), estr=0.6))
    for k in range(3):   # ghost trail of the lift
        g = T.lathe(f"ghost{k}", [(0.0, 0.229), (0.0145, 0.228), (0.0148, 0.234), (0.013, 0.238), (0.0, 0.239)], rk.mat("ghost", (0.78, 1.0, 0.0), 0.4, alpha=0.25 - k * 0.07), (0, 0, 0.02 + k * 0.02), seg=21)
    rk.camera((0.18, -0.32, 0.36), (0, 0, 0.25), lens=50)
    return exp_finish(out)


@shot("P3-18")
def s18(out):
    T.exp_slab()
    T.tile("thal", (-0.9, 0, 0), "THALLIUM", size=(0.9, 0.4, 0.08), hot_=True, font_size=0.11)
    T.tile("bott", (0.3, 0, 0), "BOTTLES", size=(0.9, 0.4, 0.08), hot_=True, font_size=0.11)
    T.tile("pers", (1.5, 0, 0), "?", size=(0.6, 0.4, 0.08), dim=True, font_size=0.18)
    T.link_line((-0.45, 0), (-0.15, 0), z=0.05)
    T.link_line((0.75, 0), (1.2, 0), hot_=False, dashed=True, z=0.05)
    rk.camera((0.3, -3.1, 2.5), (0.3, 0, 0), lens=34)
    return exp_finish(out)


@shot("P3-19")
def s19(out):
    K = T.kitchen()
    x, y, z = K["counter"]
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.name.startswith("kit_ceiling"):
            o.data.energy = 30
    g, b = T.carrier8((x + 0.6, y - 0.05, z), rz=-8)
    rk.spot("worklamp", (x + 0.9, y - 0.2, z + 0.6), (x + 0.6, y - 0.05, z), 60, (1.0, 0.85, 0.6), 35, 0.5, 0.05)
    rk.camera((x - 2.2, y - 3.6, 1.8), (x + 0.4, y, 0.9), lens=30)
    return finish(out, center=(x, y - 1, 0), extent=6, luma=11)


if __name__ == "__main__":
    sid, outdir = sys.argv[-2], sys.argv[-1]
    rk.setup(res=(960, 540), spp=16)
    os.makedirs(outdir, exist_ok=True)
    SHOTS[sid](os.path.join(outdir, sid + ".png"))
