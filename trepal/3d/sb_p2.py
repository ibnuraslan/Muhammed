"""Trepal Part 2 storyboard (the illness): one key frame per shot.   python3 sb_p2.py P2-03 /out/dir"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import tk, rk, tsets as T
from sb_p1 import finish, alt_world, clear_near, SHOTS as _S1

SHOTS = {}


def shot(sid):
    def d(f):
        SHOTS[sid] = f
        return f
    return d


def exp_finish(out, luma=26):
    from sb_p1 import render_balanced
    rk.grade(bloom=0.05)
    return render_balanced(out, luma)


def exp_body(name, loc, zones=(), heading=0.0):
    f = tk.Fig(name, "man", None)
    f.place(loc, heading).stand(weight="L")
    T.anatomical(f, zones)
    return f


# ------------------------------------------------------------------------------------------------ living room / house
@shot("P2-01")
def s01(out):
    L = T.living_room()
    p = tk.Fig("peggy", "woman", "w_blouse")
    tk.seat(p, (0.15, 1.65, 0.45), -90, feet_fwd=0.5, hands=("thigh", (0.18, 1.5, 0.98)), lean=22, look=(0.2, -1.0, 0.6))
    T.glass_tumbler("glass", (1.35, 2.0, 0.56))
    rk.camera((2.3, -1.3, 1.45), (0.1, 1.5, 0.85), lens=36)
    return finish(out, center=(0, 1, 0), extent=6, fig_target=(0.15, 1.5, 1.0), luma=17)


@shot("P2-02")
def s02(out):
    """Peggy pushes herself up from the sofa, one hand on its arm; Pye hurries in from the kitchen doorway."""
    L = T.living_room()
    # she has just stood up and sways: a slight forward lean, weight on one leg, head dipped
    p = tk.Fig("peggy", "woman", "w_blouse").place((-1.25, 1.3, 0), 20).stand(lean=9, weight="R", twist=6, look=(18, 15))
    y = tk.Fig("pye", "man", "work").place((-1.25, -0.55, 0), 175).walk(0.3)
    rk.camera((1.2, -1.9, 1.55), (-1.3, 0.9, 0.9), lens=30)
    return finish(out, center=(-0.8, 0.8, 0), extent=6, fig_target=(-0.9, 0.8, 1.0), luma=17)


@shot("P2-03")
def s03(out):
    T.exp_slab()
    f = exp_body("body", (0, 0, 0), zones=("chest", "stomach", "arms", "legs"))
    rk.camera((0.0, -3.4, 2.6), (0, 0, 0.95), lens=40)
    return exp_finish(out)


# ------------------------------------------------------------------------------------------------ hospital
@shot("P2-04")
def s04(out):
    """Night, hospital entrance: two attendants wheel Peggy in on a stretcher under the lit canopy."""
    rk.world_color((0, 0, 0))
    H = T.hospital_ext()
    g = T.hospital_bed("gurney", (0.4, -3.6, 0), 10, occupied=True)
    g.scale = (0.75, 0.95, 0.85)
    a = tk.Fig("att1", "man", "shirt_blue").place((0.25, -5.0, 0), 190).stand(lean=14, weight="L", look=(15, 0))
    a.reach("R", (0.15, -4.5, 0.82)); a.reach("L", (0.6, -4.5, 0.82))
    b = tk.Fig("att2", "man", "suit_white").place((1.25, -2.7, 0), 10).walk(0.6)
    for o in b.all_meshes():
        if "elegantsuit" in o.name:
            o.data.materials.clear(); o.data.materials.append(rk.mat("scrubs", (0.6, 0.66, 0.66), 0.8))
    rk.spot("gurney_key", (-2.0, -6.5, 3.0), (0.5, -3.8, 1.0), 6000, (1.0, 0.85, 0.65), 35, 0.5, 0.1)
    rk.camera((-3.6, -9.2, 1.6), (0.5, -3.4, 1.3), lens=34)
    return finish(out, center=(0, -3, 0), extent=10, fig_target=(0.6, -3.8, 1), luma=18, night=True)


@shot("P2-05")
def s05(out):
    T.ward("ward", beds=1, occupied=True)
    rk.camera((1.0, -1.6, 1.5), (-1.2, 1.3, 0.75), lens=30)
    return finish(out, center=(0, 0.5, 0), extent=6, luma=17)


@shot("P2-06")
def s06(out):
    T.room("corr", (3.2, 18), floor="linoleum_brown", wall="painted_plaster_wall", wall_tint=(0.86, 0.88, 0.86), walls=("left", "right"))
    for k in range(6):
        rk.area("corr_light", (0, -7 + k * 3, 2.6), (0, -7 + k * 3, 0), 0.8, 160, (0.95, 0.96, 1.0))
        T.door(f"cd{k}", (-1.54, -6 + k * 3, 0), (1, 0, 0), w=1.0, color=(0.55, 0.55, 0.5))
    T.box("exit_sky", (0, 9.4, 1.3), (3.0, 0.1, 2.8), rk.emission("exit_day", (1.0, 0.85, 0.65), 2.2))
    alu = rk.mat("alu_frame", (0.55, 0.55, 0.52), 0.35, 0.8)
    for x in (-1.1, 0.0, 1.1):
        T.box("exit_mull", (x, 9.0, 1.2), (0.07, 0.07, 2.4), alu)
    T.box("exit_head", (0, 9.0, 2.43), (2.3, 0.08, 0.1), alu); T.box("exit_bar", (0, 8.97, 1.05), (2.2, 0.04, 0.05), alu)
    rk.area("exit_spill", (0, 8.6, 1.6), (0, 2, 0.4), 2.0, 300, (1.0, 0.82, 0.55))
    p = tk.Fig("peggy", "woman", "w_blouse").place((-0.3, 1.0, 0), 180).walk(0.3, stride=14)
    y = tk.Fig("pye", "man", "work").place((0.45, 0.8, 0), 180).walk(0.75, swing=6)
    bpy.context.view_layer.update()
    w = y.h.bone_tail("wrist.R")
    T.box("hosp_bag", (w.x, w.y, w.z - 0.2), (0.12, 0.38, 0.28), rk.mat("bag_vinyl", (0.2, 0.18, 0.16), 0.5), bevel=0.02)
    rk.camera((0.2, -5.5, 1.7), (0.1, 2.0, 1.1), lens=40)
    return finish(out, center=(0, 0, 0), extent=8, fig_target=(0, 1, 1), luma=14, key_from=(1, -4, 3))


@shot("P2-07")
def s07(out):
    T.box("desk", (0, 0, 0.73), (1.4, 0.8, 0.04), T.tex("wood_floor", 1.2, (0.55, 0.42, 0.3)))
    try:
        tk.ph("clipboard", (0, 0, 0.75), rz=-10, width=0.33)
    except Exception as e:
        print(e)
    T.plane_uv("form", (0.0, 0.0, 0.762), (0.2, 0.27), T.img_mat("notepad.png", 0.7, "form"), rot=(0, 0, math.radians(-10)))
    rk.area("k", (0.5, -0.6, 1.5), (0, 0, 0.75), 0.6, 30, (1.0, 0.8, 0.55))
    rk.camera((0.28, -0.42, 0.98), (0.0, 0.0, 0.76), lens=55, fstop=4.0)
    return finish(out, center=(0, 0, 0.75), extent=2, luma=22)


@shot("P2-08")
def s08(out):
    carr, trep = alt_world(lit_carr=True, grove=True)
    T.sun_key(elev=15, azim=-30, energy=0.25, color=(0.8, 0.55, 0.3))
    W = carr["world"]
    rk.camera(tuple(W((-9, -16, 2.6))), tuple(W((-2, 0, 1.6))), lens=40)
    return finish(out, center=tuple(W((0, 0, 0))), extent=14, luma=12, night=True)


@shot("P2-09")
def s09(out):
    """Afternoon by the carport: Duane sits on the step, elbows on his knees, head down; Travis leans on the parked
    car, one hand on the hood, one on his stomach."""
    carr, trep = alt_world(grove=False)
    T.sun_key(elev=32, azim=-50, energy=3.4)
    W = carr["world"]; cx, cy, _ = carr["carport"]; d = carr["d"]
    step = W((carr["w"] / 2 + 0.4, -d / 2 + 0.9, 0))
    T.box("cp_step", (step.x, step.y, 0.1), (0.5, 0.9, 0.2), T.tex("concrete_floor_02", 1.0))
    a = tk.Fig("duane", "teen", "teen")
    tk.seat(a, (step.x, step.y, 0.2), 0, feet_fwd=0.5, lean=34, hands=("thigh", "thigh"), look=(step.x + 2, step.y, 0.0))
    car, cms = tk.ph("covered_car", tuple(W((cx + 0.25, -d / 2 + 2.9, 0))), rz=0, width=4.6)
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in cms for c in o.bound_box]
    x0 = min(p.x for p in pts); y0 = min(p.y for p in pts); ztop = max(p.z for p in pts)
    x1 = max(p.x for p in pts)
    # Travis stands at the car's front-right corner, facing the yard, right hand resting on the hood beside his hip,
    # left hand on his stomach
    tv = Vector((x1 + 0.06, y0 + 0.45, 0))
    b = tk.Fig("travis", "teen", "shirt_blue").place(tuple(tv), 0).stand(lean=6, weight="R", twist=6, look=(12, 10))
    b.reach("R", (x1 - 0.16, tv.y + 0.04, ztop * 0.5))
    bpy.context.view_layer.update()
    sp = b.h.bone_head("spine04")
    b.reach("L", (sp.x - 0.03, sp.y - 0.16, sp.z - 0.02))
    rk.spot("boys_key", tuple(W((cx - 2.5, -d / 2 - 4.5, 3.5))), tuple(W((cx, -d / 2 + 0.6, 0.8))), 2500, (1.0, 0.85, 0.65), 35, 0.5, 0.1)
    rk.camera(tuple(W((cx - 0.6, -d / 2 - 4.6, 1.5))), tuple(W((cx + 0.0, -d / 2 + 1.0, 0.8))), lens=32)
    return finish(out, center=tuple(W((cx, -d / 2, 0))), extent=7, fig_target=tuple(W((cx, -d / 2 + 0.5, 0.9))), luma=22)


@shot("P2-10")
def s10(out):
    T.exp_slab()
    for i, x in enumerate((-1.2, 0, 1.2)):
        exp_body(f"b{i}", (x, 0, 0), zones=("chest", "arms", "legs"))
    rk.camera((0, -4.8, 3.2), (0, 0, 0.9), lens=36)
    return exp_finish(out)


@shot("P2-12")
def s12(out):
    T.ward("cward", beds=2, occupied=True)
    tk.chair((0.0, 0.6), 90, aid="painted_wooden_chair_01", height=0.9)
    rk.camera((2.8, -2.8, 1.75), (-0.2, 1.4, 0.7), lens=28)
    return finish(out, center=(0, 0.5, 0), extent=6, luma=17)


@shot("P2-13")
def s13(out):
    rk.world_color((0, 0, 0))
    H = T.hospital_ext()
    T.sky_backdrop(center=(0, 8), dist=40, warm=(1.0, 0.5, 0.25), cool=(0.15, 0.17, 0.25), strength=1.2)
    T.sun_key(elev=5, azim=-120, energy=0.6, color=(1.0, 0.45, 0.15))
    rk.camera((-16, -26, 2.0), (2, 4, 6.5), lens=30)
    return finish(out, center=(0, 2, 0), extent=20, luma=13)


@shot("P2-14")
def s14(out):
    T.exp_slab()
    # house plan: floor slab, wall stubs, rooms; three rooms lit
    clay = rk.mat("exp_clay", (0.72, 0.72, 0.7), 0.6)
    T.box("plan_floor", (0, 0, 0.02), (4.2, 2.8, 0.04), rk.mat("exp_dim", (0.22, 0.23, 0.24), 0.7))
    rooms = [(-1.4, 0.7, 1.4, 1.4), (0.0, 0.7, 1.4, 1.4), (1.4, 0.7, 1.4, 1.4), (-1.05, -0.7, 2.1, 1.4), (1.05, -0.7, 2.1, 1.4)]
    for i, (x, y, w, d) in enumerate(rooms):
        T.box(f"room{i}", (x, y, 0.045), (w - 0.06, d - 0.06, 0.01), T.mat("seldom_yellow_exp", (0.78, 1.0, 0.0), 0.4, emit=(0.78, 1.0, 0.0), estr=0.6) if i in (0, 1, 3) else clay)
        for (cx, cy, sx, sy) in ((x, y + d / 2, w, 0.05), (x, y - d / 2, w, 0.05), (x - w / 2, y, 0.05, d), (x + w / 2, y, 0.05, d)):
            T.box(f"wall{i}", (cx, cy, 0.16), (sx, sy, 0.3), clay)
    furn = rk.mat("exp_furn", (0.5, 0.5, 0.48), 0.6)
    for (x, y, sx, sy) in ((-1.55, 0.75, 0.5, 0.8), (-1.15, 0.85, 0.25, 0.25),      # bed + nightstand
                           (0.0, 0.8, 0.45, 0.75), (1.4, 0.8, 0.45, 0.75),           # beds
                           (-1.3, -0.75, 1.0, 0.35), (-0.8, -0.4, 0.4, 0.4),         # sofa + coffee table
                           (1.05, -0.7, 0.7, 0.5)):                                  # kitchen table
        T.box("furn", (x, y, 0.08), (sx, sy, 0.1), furn, bevel=0.02)
    for (x, y) in ((-0.55, 0.0), (0.7, 0.0), (0.0, -0.7)):                           # door gaps
        T.box("doorgap", (x, y, 0.16), (0.3, 0.07, 0.31), rk.mat("exp_slab", (0.06, 0.075, 0.095), 0.75))
    rk.camera((0.6, -4.6, 3.6), (0, -0.1, 0), lens=34)
    return exp_finish(out)


@shot("P2-15")
def s15(out):
    T.room("office", (5, 4), floor="laminate_floor_02", wall="painted_plaster_wall", wall_tint=(0.86, 0.88, 0.86))
    T.box("lightbox", (0, 1.93, 1.55), (1.4, 0.08, 0.6), rk.mat("lightbox_frame", (0.6, 0.6, 0.58), 0.4))
    xm = T.img_mat("xray_chest.png", 0.4, "xray", emit=1.6)
    for i in range(3):
        T.plane_uv("film", (-0.45 + i * 0.45, 1.885, 1.55), (0.38, 0.48), xm, rot=(math.radians(90), 0, 0))
    T.box("desk", (-1.0, 0.6, 0.73), (1.4, 0.7, 0.04), T.tex("wood_floor", 1.2, (0.55, 0.42, 0.3)))
    try:
        tk.ph("book_encyclopedia_set_01", (-0.6, 0.65, 0.75), width=0.4)
    except Exception:
        pass
    d = tk.Fig("doctor", "man", "shirt").place((0.75, 1.35, 0), 160).stand(weight="R", look=(-6, 8))
    d.reach("R", (0.35, 1.84, 1.6), elbow=(0.6, 0.1, -0.7))
    rk.camera((2.4, 0.2, 1.55), (0.3, 1.6, 1.35), lens=34)
    return finish(out, center=(0, 1, 0), extent=5, fig_target=(-0.1, 1.35, 1.2), luma=15, key_from=(-2, -3, 3))


@shot("P2-16")
def s16(out):
    T.box("desk", (0, 0, 0.73), (1.4, 0.8, 0.04), T.tex("wood_floor", 1.2, (0.55, 0.42, 0.3)))
    T.plane_uv("pad", (0.0, 0.0, 0.752), (0.21, 0.29), T.img_mat("notepad.png", 0.7, "pad"), rot=(0, 0, math.radians(8)))
    pen = T.cyl("pen", (0.06, -0.12, 0.757), (0.2, -0.17, 0.757), 0.005, rk.mat("pen", (0.1, 0.1, 0.12), 0.3))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.035, minor_radius=0.0012, location=(0.02, 0.02, 0.753))
    ring = bpy.context.active_object; ring.scale = (1.8, 1.0, 1.0); ring.data.materials.append(rk.mat("ink", (0.05, 0.06, 0.12), 0.4))
    rk.area("k", (0.4, -0.5, 1.4), (0, 0, 0.75), 0.6, 30, (1.0, 0.8, 0.55))
    rk.camera((-0.22, -0.36, 0.95), (0.02, 0.01, 0.755), lens=60, fstop=3.5)
    return finish(out, center=(0, 0, 0.75), extent=2, luma=22)


@shot("P2-17")
def s17(out):
    """Clinical lab: a technician loads a sample tube into the spectrometer; a rack of tubes beside it."""
    L = T.lab()
    gl = rk.mat("tube_glass", (0.85, 0.88, 0.86), 0.05); liq = rk.mat("sample_liq", (0.75, 0.62, 0.2), 0.1)
    T.box("rack", (-0.75, 2.05, 1.0), (0.32, 0.1, 0.06), rk.mat("rack_white", (0.8, 0.8, 0.78), 0.5))
    for i in range(8):
        x = -0.88 + i * 0.037
        T.lathe(f"tube{i}", [(0, 0), (0.007, 0.004), (0.007, 0.1), (0, 0.1)], gl, (x, 2.05, 0.96))
        T.lathe(f"liq{i}", [(0, 0.004), (0.006, 0.006), (0.006, 0.05), (0, 0.05)], liq, (x, 2.05, 0.96))
    # instrument sits at (-1.5, 2.2, 0.94); its sample funnel is at about (-1.25, 2.0, 1.36)
    t = tk.Fig("tech", "woman", "w_blouse_navy").place((-1.05, 1.45, 0), 200).stand(lean=0, weight="L", look=(-8, -18))
    t.reach("R", (-1.22, 1.95, 1.42), elbow=(0.6, -0.3, -0.8))
    t.reach("L", (-0.85, 1.85, 1.02), elbow=(0.6, -0.1, -1))
    T.lathe("held_tube", [(0, 0), (0.007, 0.004), (0.007, 0.1), (0, 0.1)], gl, (-1.22, 1.97, 1.4))
    rk.spot("bench_key", (0.4, 0.4, 2.4), (-1.2, 2.0, 1.1), 600, (0.95, 0.95, 1.0), 40, 0.6, 0.1)
    rk.camera((-0.05, 0.2, 1.65), (-1.25, 2.05, 1.15), lens=30)
    return finish(out, center=(-0.5, 2, 0), extent=5, fig_target=(-1.25, 1.62, 1.2), luma=17)


@shot("P2-18")
def s18(out):
    T.exp_slab()
    syms = [["Hg", "Tl", "Pb"], ["Cd", "In", "Sn"]]
    for r, row in enumerate(syms):
        for c, sy in enumerate(row):
            hot_ = sy == "Tl"
            T.tile(f"t_{sy}", ((c - 1) * 0.7, (0.35 - r * 0.7), 0.25 if hot_ else 0.0), sy, size=(0.6, 0.6, 0.1 if not hot_ else 0.12), hot_=hot_, dim=not hot_)
    rk.camera((0.2, -2.3, 2.6), (0, -0.1, 0), lens=40)
    return exp_finish(out)


def bench_scene():
    T.box("bench", (0, 0, 0.45), (2.2, 0.9, 0.9), rk.mat("bench_steel", (0.55, 0.56, 0.56), 0.3, 0.7))
    T.box("benchtop", (0, 0, 0.92), (2.3, 0.95, 0.04), rk.mat("bench_top", (0.12, 0.12, 0.12), 0.35, coat=0.5))
    T.box("bg_wall", (0, 0.9, 1.5), (4, 0.1, 3), T.tex("painted_plaster_wall", 0.6, (0.82, 0.84, 0.84)))


def beaker(loc, h=0.14, r=0.045, water=0.6):
    gl = rk.mat("beaker_glass", (0.9, 0.92, 0.9), 0.02)
    gl.node_tree.nodes["Principled BSDF"].inputs['Transmission Weight'].default_value = 1.0
    b = T.lathe("beaker", [(0.0, 0.0), (r, 0.0), (r, h), (r + 0.006, h + 0.004)], gl, loc, seg=40)
    w = rk.mat("water", (0.9, 0.95, 0.95), 0.0); w.node_tree.nodes["Principled BSDF"].inputs['Transmission Weight'].default_value = 1.0
    w.node_tree.nodes["Principled BSDF"].inputs['IOR'].default_value = 1.03       # clear read, no lens inversion
    gl.node_tree.nodes["Principled BSDF"].inputs['IOR'].default_value = 1.05
    w.node_tree.nodes["Principled BSDF"].inputs['Base Color'].default_value = (0.85, 0.92, 0.95, 1)
    T.lathe("beaker_water", [(0.0, 0.003), (r - 0.003, 0.003), (r - 0.003, h * water), (0.0, h * water)], w, loc, seg=40)
    return b


@shot("P2-19")
def s19(out):
    """Side-lit glass beaker of clear water on a pale bench; a steel spatula tips white crystals that fall mid-air."""
    T.box("sweep", (0, 0.6, 1.3), (4, 0.02, 2.4), rk.mat("sweep", (0.4, 0.42, 0.45), 0.9))
    T.box("table", (0, 0, 0.92), (4, 1.6, 0.04), rk.mat("sweep_floor", (0.6, 0.61, 0.62), 0.6))
    beaker((0, -0.1, 0.94))
    steel = rk.mat("spatula_steel", (0.8, 0.8, 0.79), 0.35, 0.3)
    bc = Vector((0.05, -0.1, 1.20)); ang = math.radians(25)
    tip_hi = bc + Vector((0.035 * math.cos(ang), 0, 0.035 * math.sin(ang)))
    T.box("spat_blade", tuple(bc), (0.08, 0.03, 0.002), steel, rot=(0, -ang, 0), bevel=0.0008)
    T.cyl("spat_handle", tip_hi, Vector((0.3, -0.09, 1.29)), 0.0045, steel, verts=12)
    crys = rk.mat("crystal", (0.97, 0.97, 0.95), 0.25, emit=(1, 1, 1), estr=1.6)
    rng = random.Random(3)
    for i in range(16):
        z = 1.175 - i * 0.0105; x = 0.016 - i * 0.0011
        T.box("crystal", (x + rng.uniform(-0.004, 0.004), -0.1 + rng.uniform(-0.004, 0.004), z), (0.0042, 0.0042, 0.0042), crys, rot=(rng.random(), rng.random(), 0))
    for i in range(8):
        T.box("cryst_pile", tuple(bc + Vector((rng.uniform(-0.02, 0.02), rng.uniform(-0.007, 0.007), 0.004))), (0.0035, 0.0035, 0.003), crys)
    for nm, loc, tgt, e, sz in (("side", (-0.9, -0.1, 1.15), (0, -0.1, 1.05), 160, 0.5), ("rim", (0.5, 0.4, 1.3), (0, -0.1, 1.05), 50, 0.4),
                                ("fill", (0.3, -0.9, 1.2), (0, -0.1, 1.05), 25, 0.5), ("backdrop", (0.0, -0.2, 1.45), (0, 0.6, 0.98), 200, 0.7)):
        l = rk.area(nm, loc, tgt, sz, e, (1.0, 0.96, 0.9)); l.visible_camera = False
    l = rk.area("spat", (0.05, -0.35, 1.45), tuple(bc), 0.15, 12, (1.0, 0.97, 0.92)); l.visible_camera = False
    bpy.context.scene.cycles.max_bounces = 12          # glass + water need more than the default 4 bounces to read clear
    bpy.context.scene.cycles.transmission_bounces = 12
    rk.camera((0.1, -0.85, 1.24), (0.06, -0.1, 1.08), lens=50, fstop=8.0)
    return finish(out, center=(0, 0, 1), extent=2, luma=34)


@shot("P2-20")
def s20(out):
    bench_scene()
    beaker((-0.12, -0.25, 0.94))
    T.cola_bottle("bottle", (0.08, 0.12, 0.94), fill=0.9)
    rk.area("back", (0.3, 0.7, 1.3), (0.08, 0.12, 1.0), 0.6, 60, (1.0, 0.8, 0.5))
    rk.area("key", (-0.6, -0.8, 1.4), (0, 0, 1.0), 0.5, 25, (1.0, 0.95, 0.9))
    rk.camera((-0.25, -0.8, 1.05), (0.02, 0.05, 1.03), lens=65, fstop=3.2, focus=0.95)
    return finish(out, center=(0, 0, 1), extent=2, luma=22)


@shot("P2-21")
def s21(out):
    T.exp_slab()
    # two icon tiles (tongue / nose shapes as simple engraved words on tiles), both dimmed with a bar across
    for i, (x, lab) in enumerate(((-0.45, "TASTE"), (0.45, "SMELL"))):
        T.tile(f"ic{i}", (x, 0, 0), lab, size=(0.8, 0.5, 0.1), dim=True, font_size=0.15)
        if f"ic{i}_txt" in bpy.data.objects:
            bpy.data.objects[f"ic{i}_txt"].data.materials[0] = rk.mat("tile_ink_light", (0.85, 0.85, 0.82), 0.5)
        T.box(f"bar{i}", (x, 0, 0.113), (0.7, 0.012, 0.008), T.mat("seldom_yellow_exp", (0.78, 1.0, 0.0), 0.4, emit=(0.78, 1.0, 0.0), estr=0.6))
    rk.camera((0, -1.9, 2.0), (0, 0, 0), lens=40)
    return exp_finish(out)


@shot("P2-22")
def s22(out):
    T.ward("ward", beds=1, occupied=True)
    T.box("overbed", (-0.4, 0.9, 0.95), (0.8, 0.4, 0.03), rk.mat("table_beige", (0.72, 0.7, 0.64), 0.5))
    T.lathe("basin", [(0.0, 0.0), (0.08, 0.0), (0.11, 0.05), (0.115, 0.055)], rk.mat("basin_steel", (0.7, 0.7, 0.68), 0.25, 1.0), (-0.4, 0.9, 0.965))
    rk.camera((1.7, -1.6, 1.4), (-1.0, 1.4, 0.8), lens=34)
    return finish(out, center=(-0.5, 1, 0), extent=5, luma=17)


@shot("P2-23")
def s23(out):
    T.exp_slab()
    exp_body("body", (0, 0, 0), zones=("arms", "legs"))
    rk.camera((1.75, -3.5, 1.5), (0.5, 0, 0.9), lens=38)
    return exp_finish(out)


@shot("P2-24")
def s24(out):
    """Low 3/4 macro on the pillow (not top-down), a few strands of hair; no head in frame."""
    T.ward("ward", beds=1, occupied=False)
    hair = rk.mat("hair_strand", (0.16, 0.12, 0.08), 0.45)
    rng = random.Random(5)
    for i in range(9):     # curved strands lying on the pillow top (z of pillow top ~0.8)
        p0 = Vector((-1.2 + rng.uniform(-0.1, 0.1), 2.12 + rng.uniform(-0.07, 0.07), 0.802))
        a = rng.uniform(0, 2 * math.pi); bend = rng.uniform(-0.6, 0.6); L = rng.uniform(0.09, 0.17); prev = p0
        for k in range(1, 9):
            t = k / 8
            q = p0 + Vector((math.cos(a + bend * t) * L * t, math.sin(a + bend * t) * L * t, 0.0004 * math.sin(t * 9)))
            T.cyl("hair", prev, q, 0.0005, hair, verts=5, caps=False); prev = q
    rk.camera((-0.82, 1.72, 0.98), (-1.2, 2.12, 0.8), lens=70, fstop=5.6)
    return finish(out, center=(-1.2, 2.1, 0.8), extent=2, luma=22)


@shot("P2-25")
def s25(out):
    T.exp_slab()
    T.box("strip", (0, 0, 0.03), (4.4, 0.25, 0.06), rk.mat("exp_dim", (0.22, 0.23, 0.24), 0.7))
    for k in range(22):
        T.box("tick", (-2.1 + k * 0.2, 0, 0.065), (0.015, 0.25, 0.01), rk.mat("exp_clay", (0.72, 0.72, 0.7), 0.6))
    T.tile("expo", (-1.95, -0.5, 0), "DAY 0", size=(0.75, 0.38, 0.06), font_size=0.13)
    T.tile("symp", (-1.35, 0.5, 0), "DAYS 1-3", size=(0.95, 0.38, 0.06), font_size=0.13)
    T.tile("hair", (1.55, 0.5, 0), "WEEKS LATER", size=(1.25, 0.38, 0.06), hot_=True, font_size=0.13)
    pin = rk.mat("exp_clay", (0.72, 0.72, 0.7), 0.6)
    for x, y in ((-2.1, -0.25), (-1.5, 0.25), (1.7, 0.25)):
        T.cyl("tl_pin", (x, y * 0.4, 0.06), (x, y, 0.06), 0.012, pin, verts=8)
    rk.camera((0.0, -3.4, 3.4), (0, 0, 0), lens=32)
    return exp_finish(out)


@shot("P2-26")
def s26(out):
    T.ward("ward", beds=1, occupied=True)
    n = tk.Fig("nurse", "woman", "w_blouse").place((-0.35, 1.9, 0), 120).stand(weight="R", look=(-10, 0))
    n.reach("R", (-0.4, 2.05, 1.72), elbow=(0.5, 0.5, -0.3))
    y = tk.Fig("pye", "man", "work")
    tk.chair((0.6, 0.1), 160, aid="painted_wooden_chair_01", height=0.9)
    tk.seat(y, (0.6, 0.1, 0.45), 160, lean=18, look=(-1.2, 1.4, 0.8))
    rk.camera((2.9, 0.4, 1.6), (-0.6, 1.1, 0.9), lens=30)
    return finish(out, center=(0, 1, 0), extent=6, fig_target=(0, 1, 1), luma=17)


@shot("P2-27")
def s27(out):
    T.exp_slab()
    T.box("strip", (0, 0, 0.03), (4.4, 0.25, 0.06), rk.mat("exp_dim", (0.22, 0.23, 0.24), 0.7))
    T.tile("expo", (-1.7, -0.5, 0), "EXPOSURE", size=(1.05, 0.38, 0.06), hot_=True, font_size=0.12)
    T.tile("symp", (1.4, 0.5, 0), "SYMPTOMS", size=(1.05, 0.38, 0.06), font_size=0.12)
    T.link_line((-1.15, -0.4), (0.85, 0.4), hot_=True, dashed=True, z=0.07)
    rk.camera((0.0, -3.4, 3.4), (0, 0, 0), lens=32)
    return exp_finish(out)


@shot("P2-28")
def s28(out):
    K = T.kitchen()
    x, y, z = K["counter"]
    T.cola_bottle("bottle", (x + 0.3, y - 0.05, z), fill=0.9)
    T.glass_tumbler("tumbler", (x + 0.05, y - 0.15, z))
    p = tk.Fig("fam", "woman", "w_casual").place((x + 0.55, y - 0.55, 0), 170).stand(lean=12, weight="R", look=(30, 10))
    p.reach("R", (x + 0.32, y - 0.07, z + 0.12), elbow=(0.6, 0.3, -1))
    import poses as PO
    PO.grip(p.h, "R", 0.85)
    bpy.context.view_layer.update()
    pp = PO.palm_point(p.h, "R")
    for o in [o for o in bpy.data.objects if o.name.startswith("bottle")]:
        bpy.data.objects.remove(o)
    T.cola_bottle("bottle", (pp.x, pp.y, z + 0.005), fill=0.9)
    rk.camera((x - 1.2, y - 1.9, 1.4), (x + 0.4, y - 0.2, 1.05), lens=36, fstop=4.0)
    return finish(out, center=(x, y, 0), extent=5, fig_target=(x + 0.9, y - 0.7, 1.1), luma=17)


@shot("P2-29")
def s29(out):
    """Normal afternoon in the yard (crane up): Pye carries a crate to the carport, Peggy waters the shrubs, a teen walks by."""
    carr, trep = alt_world()
    T.sun_key(elev=40, azim=-60, energy=3.0)
    W = carr["world"]; cx, cy, _ = carr["carport"]; d = carr["d"]
    pye = tk.Fig("pye", "man", "work").place(tuple(W((cx - 1.0, -d / 2 - 2.0, 0))), 90).walk(0.25, swing=4)
    bpy.context.view_layer.update()
    c = (pye.h.bone_tail("wrist.L") + pye.h.bone_tail("wrist.R")) / 2
    tgt = c + Vector((0.3, 0, 0.3))
    pye.reach("L", tgt + Vector((0, 0.18, 0))); pye.reach("R", tgt + Vector((0, -0.18, 0)))
    T.try_ph("wooden_crate_01", tuple(tgt + Vector((0.12, 0, -0.12))), height=0.3, floor=False)
    pg = tk.Fig("peggy", "woman", "w_casual").place(tuple(W((-3.2, -d / 2 - 1.4, 0))), 0).stand(lean=6, weight="L", look=(25, 0))
    pg.reach("R", tuple(W((-3.0, -d / 2 - 0.95, 0.85))), elbow=(0.6, 0.3, -1))
    T.try_ph("watering_can_metal_01", tuple(W((-2.95, -d / 2 - 0.85, 0.6))), rz=90, height=0.3, floor=False)
    tk.Fig("teen", "teen", "teen").place(tuple(W((1.0, -d / 2 - 4.5, 0))), 270).walk(0.7)
    rk.camera(tuple(W((-6, -d / 2 - 13, 6.5))), tuple(W((0, -d / 2 - 1.5, 0.6))), lens=32)
    return finish(out, center=tuple(W((0, -d / 2, 0))), extent=12, fig_target=tuple(W((0, -d / 2 - 2, 1))), luma=20)


@shot("P2-30")
def s30(out):
    """Night: same porch, a figure sits hunched in a chair inside the screen."""
    carr, trep = alt_world(grove=False, lit_carr=True)
    T.sun_key(elev=12, azim=-40, energy=0.2, color=(0.7, 0.5, 0.3))
    px, py, pz = carr["porch"]
    c_ = tk.chair((px, py + 0.75), -90, aid="painted_wooden_chair_01", height=0.9)
    if c_ is not None:
        c_.location.z += 0.16
    f = tk.Fig("peggy", "woman", "w_blouse")
    tk.seat(f, (px, py + 0.75, 0.16 + 0.45), -90, lean=32, look=(px, py - 1, 0.2), knees_out=0.3, hands=((px + 0.09, py + 0.3, 0.72), (px - 0.09, py + 0.3, 0.72)))
    rk.point("porch_bulb", (px, py, 2.4), 60, (1.0, 0.6, 0.25), 0.05)
    rk.camera((px + 0.55, py - 3.6, 1.45), (px, py + 0.6, 0.85), lens=40)
    return finish(out, center=(px, py, 0), extent=6, fig_target=(px, py + 0.6, 0.9), luma=16, night=True)


@shot("P2-31")
def s31(out):
    T.room("sheriff", (7, 5), floor="laminate_floor", wall="painted_plaster_wall", wall_tint=(0.85, 0.85, 0.8))
    try:
        tk.ph("metal_office_desk", (0, 0.8, 0), height=0.76)
        tk.ph("office_notepads", (0.25, 0.75, 0.77), width=0.3)
        tk.ph("vintage_telephone_wall_clock", (-1.0, 2.4, 2.0), height=0.35, floor=False) if False else None
    except Exception as e:
        print(e)
    for i in range(5):
        T.plane_uv(f"rcpt{i}", (-0.45 + i * 0.17, 0.65 + (i % 2) * 0.08, 0.775), (0.09, 0.18), T.img_mat("notepad.png", 0.7, f"r{i}"), rot=(0, 0, math.radians(-15 + i * 7)))
    d = tk.Fig("det", "man", "suit")
    tk.chair((0, 1.55), -90, aid="SchoolChair_01", height=0.85)
    tk.seat(d, (0, 1.55, 0.47), -90, hands=((0.22, 0.88, 0.79), (-0.2, 0.85, 0.79)), lean=16, look=(-0.1, 0.75, 0.78))
    T.cyl("det_pen", (-0.22, 0.83, 0.785), (-0.15, 0.72, 0.785), 0.004, rk.mat("pen", (0.1, 0.1, 0.12), 0.3))
    rk.camera((2.2, -1.4, 1.75), (0, 0.9, 0.9), lens=34)
    return finish(out, center=(0, 1, 0), extent=5, fig_target=(0, 1.4, 1), luma=17)


@shot("P2-32")
def s32(out):
    """The fridge swings open on ordinary groceries; the carton of cola bottles sits at the back."""
    from sb_p3 import fridge_interior
    fridge_interior(full=8, extra=True)
    rk.camera((0.05, -1.4, 0.52), (0.0, 0.05, 0.4), lens=30, fstop=6.3)
    return finish(out, center=(0, 0, 0.5), extent=2, luma=26)


@shot("P2-33")
def s33(out):
    """Family tree of small clay figures: Peggy + Pye at the top, the two boys below lit #E3FF00 with Peggy; the
    other relatives (from the converted garage) light softer as the exposure spreads."""
    T.exp_slab()
    soft = rk.mat("exp_soft_yel2", (0.5, 0.56, 0.22), 0.6)
    peggy = T.pawn("peggy", (-0.35, 0.55, 0), hot_=True, s=1.7, kind=("woman", "w_blouse_cream"), heading=0)
    pye = T.pawn("pye", (0.35, 0.55, 0), s=1.7, kind=("man", "shirt"), heading=0); T.set_obj_mat(pye, soft)
    T.link_line((-0.2, 0.55), (0.2, 0.55), hot_=False, z=0.01, r=0.008)
    T.link_line((0, 0.55), (0, 0.15), hot_=False, z=0.01, r=0.008)
    T.link_line((-0.4, 0.15), (0.4, 0.15), hot_=False, z=0.01, r=0.008)
    for i, x in enumerate((-0.4, 0.4)):
        T.pawn(f"boy{i}", (x, -0.15, 0), hot_=True, s=1.45, kind=("teen", "teen"), heading=0)
        T.link_line((x, 0.15), (x, 0.0), hot_=False, z=0.01, r=0.008)
    for i, x in enumerate((1.15, 1.55, 1.95)):
        r = T.pawn(f"rel{i}", (x, 0.25 - (i % 2) * 0.25, 0), s=1.5, heading=-10)
        T.set_obj_mat(r, soft)
    T.box("garage_tag", (1.55, 0.6, 0.01), (1.2, 0.03, 0.01), rk.mat("exp_dim", (0.22, 0.23, 0.24), 0.7))
    rk.camera((0.65, -2.9, 1.9), (0.6, 0.15, 0.2), lens=34)
    return exp_finish(out)


@shot("P2-34")
def s34(out):
    """Dusk: the Carr house from above, every window dark, the family gone; sky glow behind the grove."""
    carr, trep = alt_world()
    T.sky_backdrop(center=(0, 0), dist=60, warm=(1.0, 0.5, 0.25), cool=(0.12, 0.14, 0.22), strength=1.0)
    T.sun_key(elev=4, azim=-130, energy=0.8, color=(1.0, 0.5, 0.2))
    rk.camera((-20, -40, 24), (-6, -2, 0), lens=36)
    return finish(out, center=(-6, -2, 0), extent=26, luma=14, night=True)


if __name__ == "__main__":
    sid, outdir = sys.argv[-2], sys.argv[-1]
    rk.setup(res=(960, 540), spp=16)
    os.makedirs(outdir, exist_ok=True)
    SHOTS[sid](os.path.join(outdir, sid + ".png"))
