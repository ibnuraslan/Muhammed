"""Trepal Part 6 (Sherry Guin) and Part 7 (the house) storyboard.   python3 sb_p6.py P6-05 /out/dir"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import tk, rk, tsets as T
from sb_p1 import finish, alt_world, banquet_people
from sb_p2 import exp_finish
from sb_p3 import evidence_bag
from sb_p4 import desk_macro, link_board, day, clear_view

SHOTS = {}


def shot(sid):
    def d(f):
        SHOTS[sid] = f
        return f
    return d


def booklet_open(loc, rz=0.0, accent_line=False):
    pg = T.img_mat("booklet_page.png", 0.7, "bkpage")
    a = T.plane_uv("bk_l", (loc[0] - 0.105, loc[1], loc[2] + 0.004), (0.2, 0.28), pg, rot=(0, math.radians(-4), rz))
    b = T.plane_uv("bk_r", (loc[0] + 0.105, loc[1], loc[2] + 0.004), (0.2, 0.28), pg, rot=(0, math.radians(4), rz))
    T.box("bk_cover", (loc[0], loc[1], loc[2] + 0.001), (0.43, 0.3, 0.003), rk.mat("bk_cover", (0.55, 0.5, 0.4), 0.7))
    if accent_line:
        T.box("bk_line", (loc[0] + 0.1, loc[1] - 0.05, loc[2] + 0.0075), (0.15, 0.003, 0.001), rk.M()["red"])
        rk.accent((loc[0] + 0.1, loc[1] - 0.05, loc[2]), energy=25, size_deg=10, offset=(0.2, -0.3, 0.5))


# ================================================================================================ PART 6
@shot("P6-01")
def p6_01(out):
    S = T.sheriff_office()
    T.plane_uv("homicide_card", (0, 3.39, 2.42), (0.36, 0.22), rk.mat("card_white", (0.85, 0.84, 0.8), 0.7), rot=(math.radians(90), 0, 0))
    rk.spot("card_key", (0.4, 1.6, 3.2), (0, 3.4, 2.3), 220, (1.0, 0.92, 0.8), 30, 0.6, 0.1)
    rk.camera((0.6, 1.0, 1.9), (0, 3.4, 2.0), lens=40)
    return finish(out, center=(0, 3, 1.5), extent=4, luma=22)


@shot("P6-02")
def p6_02(out):
    S = T.sheriff_office()
    (x, y) = S["desks"][0]
    g = tk.Fig("goreck", "woman", "w_blouse_cream")
    tk.chair((x, y + 0.75), -90, aid="SchoolChair_01", height=0.85)
    tk.seat(g, (x, y + 0.7, 0.47), -90, hands=((x - 0.15, y + 0.1, 0.8), (x + 0.15, y + 0.1, 0.8)), lean=12, look=(x, y, 0.77))
    T.box("casefile", (x, y + 0.05, 0.775), (0.3, 0.24, 0.02), rk.mat("folder", (0.6, 0.55, 0.42), 0.7))
    d = tk.Fig("det2", "man", "suit").place((x + 0.85, y + 0.3, 0), 120).stand(lean=10, weight="L", look=(25, -20))
    d.reach("R", (x + 0.55, y + 0.15, 0.8), elbow=(0.5, 0.5, -1))
    rk.camera((x - 1.6, y + 2.6, 1.7), (x + 0.1, y + 0.4, 0.95), lens=34)
    return finish(out, center=(x, y, 0), extent=5, fig_target=(x, y + 0.6, 1), luma=15)


@shot("P6-03")
def p6_03(out):
    T.room("ir", (4, 4), floor="concrete_floor_painted", wall="painted_plaster_wall", wall_tint=(0.78, 0.8, 0.78), walls=("back", "left", "right"))
    T.box("ir_table", (0, 0.4, 0.74), (1.2, 0.8, 0.04), rk.mat("ir_table", (0.5, 0.5, 0.48), 0.4, 0.4))
    tk.chair((0, -0.35), 90, aid="SchoolChair_01", height=0.85); tk.chair((0, 1.15), -90, aid="SchoolChair_01", height=0.85)
    T.try_ph("cassette_player", (0.3, 0.45, 0.76), width=0.3)
    rk.area("ir_light", (0, 0.4, 2.5), (0, 0.4, 0), 0.6, 150, (0.95, 0.97, 1.0))
    T.box("ir_window", (0, -1.9, 1.5), (1.2, 0.05, 0.8), rk.mat("ir_glass", (0.2, 0.2, 0.2), 0.05, alpha=0.3))
    fr = rk.mat("ir_frame", (0.35, 0.35, 0.34), 0.4, 0.6)
    for (x, z, sx, sz) in ((0, 1.9, 1.3, 0.05), (0, 1.1, 1.3, 0.05), (-0.63, 1.5, 0.05, 0.85), (0.63, 1.5, 0.05, 0.85), (0, 1.5, 0.03, 0.8)):
        T.box("ir_wframe", (x, -1.95, z), (sx, 0.06, sz), fr)
    rk.camera((0.35, -2.6, 1.55), (0, 0.5, 0.85), lens=30)
    return finish(out, center=(0, 0.4, 0), extent=4, luma=22)


@shot("P6-04")
def p6_04(out):
    H = T.hotel_ext(night=False)
    day((0, -4), elev=50, azim=-40)
    g = tk.Fig("goreck", "woman", "w_blouse_cream").place((1.0, -9.0, 0), 170).walk(0.3)
    bpy.context.view_layer.update()
    try:
        bag, _ = tk.ph("vintage_suitcase", (0, 0, 0), height=0.42)
        w = g.h.arm.matrix_world @ g.h.arm.pose.bones["wrist.R"].tail
        bag.location = (w.x - 0.05, w.y, w.z - 0.42); bag.rotation_euler.z = math.radians(85)
    except Exception:
        pass
    rk.camera((-2.0, -15.5, 2.2), (0.8, -7.5, 1.8), lens=30)
    return finish(out, center=(0, -4, 0), extent=26, fig_target=(1.0, -9.0, 1), luma=30)


@shot("P6-05")
def p6_05(out):
    B = T.banquet()
    tk.chair((2.9 - 1.25, 1.5), 0); tk.chair((2.9 + 1.25, 1.5), 180)
    t = tk.Fig("trepal", "man", "polo"); w = tk.Fig("wife", "woman", "w_casual")
    tk.seat(t, (2.9 - 1.25, 1.5, 0.45), 0, look=(2.4, 0.2, 1.5), lean=6, hands=("thigh", "thigh"))
    tk.seat(w, (2.9 + 1.25, 1.5, 0.45), 180, look=(2.4, 0.2, 1.5), lean=6)
    g = tk.Fig("goreck", "woman", "w_blouse_cream").place((2.35, 0.25, 0), 160).stand(weight="R", look=(10, 0))
    g.reach("R", (2.0, 0.85, 1.0), elbow=(0.5, 0.4, -1))
    banquet_people(B, n_seated=8, seed=21, skip_tables=((2.9, 1.5),))
    rk.camera((-1.2, -3.2, 2.2), (2.4, 1.0, 0.9), lens=32)
    return finish(out, center=(2, 1, 0), extent=8, fig_target=(2.4, 0.8, 1.1), luma=15)


@shot("P6-06")
def p6_06(out):
    B = T.banquet()
    banquet_people(B, n_seated=20, seed=22)
    rk.camera((0.4, -1.2, 9.5), (0.2, 0.6, 0), lens=24)
    return finish(out, center=(0, 0.5, 0), extent=14, fig_target=(0, 0, 1), luma=15)


@shot("P6-07")
def p6_07(out):
    B = T.banquet(tables=((0, 0),))
    tk.chair((-1.2, 0.0), 0); tk.chair((1.2, 0.0), 180)
    g = tk.Fig("goreck", "woman", "w_blouse_cream"); t = tk.Fig("trepal", "man", "polo")
    tk.seat(g, (-1.2, 0.0, 0.45), 0, hands=((-0.55, -0.1, 0.82), (-0.6, 0.12, 0.82)), lean=16, look=(0, 0, 0.77))
    tk.seat(t, (1.2, 0.0, 0.45), 180, hands=((0.55, 0.12, 0.82), "thigh"), lean=14, look=(0, 0, 0.77))
    T.plane_uv("floorplan", (0, 0, 0.768), (0.5, 0.36), T.img_mat("register.png", 0.7, "fp"))
    rk.camera((-1.9, -1.9, 1.7), (0.1, 0.0, 0.85), lens=34)
    return finish(out, center=(0, 0, 0), extent=4, fig_target=(0, 0, 1), luma=15)


@shot("P6-08")
def p6_08(out):
    carr, trep = alt_world(grove=True)
    T.sun_key(elev=35, azim=-30, energy=1.2, color=(0.6, 0.7, 0.95))       # moonlight
    rk.world_color((0.03, 0.04, 0.07), 1.0)
    W = carr["world"]; px, py, pz = carr["porch"]
    rk.point("street_lamp", (px + 4.0, py - 6.0, 4.5), 2200, (1.0, 0.75, 0.45), 0.1)
    rk.spot("porch_wash", (px - 1.0, py - 6.0, 3.5), (px + 0.2, py - 3.4, 0.95), 900, (0.75, 0.8, 1.0), 40, 0.8, 0.5)
    tape = rk.mat("police_tape", (0.9, 0.75, 0.08), 0.5, emit=(0.9, 0.75, 0.1), estr=0.35)
    ty = py - 3.4                          # out on the lawn in front of the screened porch
    for k, (x0, x1) in enumerate(((px - 2.2, px + 0.2), (px + 0.2, px + 2.6))):
        a_ = Vector((x0, ty, 1.0 - 0.06 * k)); b_ = Vector((x1, ty - 0.15 * (1 - 2 * k), 0.98))
        c_ = (a_ + b_) / 2; d_ = b_ - a_
        T.box(f"tape{k}", tuple(c_), (d_.length, 0.008, 0.08), tape, rot=(0, 0, math.atan2(d_.y, d_.x)))
    for x in (px - 2.2, px + 0.2, px + 2.6):  # stakes holding the tape
        T.box("tape_stake", (x, ty, 0.52), (0.04, 0.04, 1.04), rk.mat("stake", (0.4, 0.35, 0.28), 0.8))
    clear_view((px - 3.5, py - 8.5, 1.6), (px + 1.5, py, 1.2))
    rk.camera((px - 3.5, py - 8.5, 1.6), (px + 1.5, py, 1.2), lens=34)
    return finish(out, center=(px, py, 0), extent=10, luma=20, night=True)


@shot("P6-09")
def p6_09(out):
    T.exp_slab()
    for i in range(4):
        T.tile(f"vc{i}", (-1.2 + i * 0.8, 0, 0.0), f"#{i + 1}", size=(0.5, 0.7, 0.04), hot_=(i == 3), font_size=0.15)
        T.pawn(f"vcp{i}", (-1.2 + i * 0.8, 0.05, 0.04), hot_=False, s=0.9)       # the game's fictional victim
    rk.camera((0.0, -2.9, 2.1), (0, 0, 0.1), lens=36)
    return exp_finish(out)


@shot("P6-10")
def p6_10(out):
    B = T.banquet(tables=((0, 0),))
    T.box("env", (0.05, -0.4, 0.772), (0.2, 0.11, 0.004), rk.mat("env_paper", (0.75, 0.72, 0.64), 0.8), rot=(0, 0, -0.2))
    T.plane_uv("note", (-0.12, -0.32, 0.776), (0.15, 0.2), T.img_mat("notepad.png", 0.7, "gnote"), rot=(0, 0, 0.25))
    rk.spot("mk", (0.3, -0.9, 1.4), (0, -0.35, 0.77), 60, (1.0, 0.82, 0.55), 30, 0.6, 0.15)
    rk.camera((0.35, -0.85, 0.95), (0.0, -0.36, 0.775), lens=55, fstop=5.0)
    return finish(out, center=(0, 0, 0.8), extent=3, luma=22)


@shot("P6-11")
def p6_11(out):
    D = T.dining_room(game=True)
    tk.chair((-1.25, 0.4), 0)
    w = tk.Fig("wife", "woman", "w_casual")
    tk.seat(w, (-1.25, 0.4, 0.45), 0, hands=((-0.75, 0.3, 0.8), (-0.7, 0.55, 0.8)), lean=14, look=(-0.5, 0.4, 0.77))
    t = tk.Fig("trepal", "man", "polo").place((0.6, -0.5, 0), 160).stand(lean=14, weight="L", look=(30, 0))
    t.reach("R", (0.35, 0.05, 0.83)); t.reach("L", (0.75, 0.0, 0.83))
    rk.camera((2.2, -2.2, 1.8), (0, 0.3, 0.8), lens=32)
    return finish(out, center=(0, 0.4, 0), extent=5, fig_target=(0, 0, 1), luma=15)


@shot("P6-12")
def p6_12(out):
    desk_macro()
    booklet_open((0, 0, 0.75))
    rk.camera((0.0, -0.42, 0.98), (0, 0, 0.755), lens=50, fstop=5.0)
    return finish(out, center=(0, 0, 0.75), extent=2, luma=22)


@shot("P6-13")
def p6_13(out):
    B = T.banquet(tables=((0, 0),))
    booklet_open((0.1, -0.3, 0.765))
    T.candle("fg_candle", (-0.27, -0.6, 0.765), h=0.16)             # soft candle flame in the foreground, page behind
    rk.point("candle_glow", (-0.27, -0.6, 0.95), 6, (1.0, 0.6, 0.25), 0.02)
    rk.camera((-0.45, -0.75, 0.92), (0.1, -0.3, 0.8), lens=60, fstop=2.8, focus=0.72)
    return finish(out, center=(0, 0, 0.8), extent=3, luma=20)


@shot("P6-14")
def p6_14(out):
    T.exp_slab()
    T.model_house("mh1", (-1.25, 0.1, 0), hot_=False, carport=True)
    T.model_house("mh2", (1.25, 0.1, 0), hot_=True, carport=False, w=12, d=8.5)
    T.pawn("pp", (-0.75, -0.75, 0), hot_=False, s=1.2)          # the booklet's 'neighbour' figure
    T.link_line((-0.6, -0.65), (0.9, -0.35), z=0.04)
    rk.camera((0, -4.4, 2.6), (0, -0.1, 0.4), lens=40)
    return exp_finish(out)


@shot("P6-15")
def p6_15(out):
    desk_macro()
    booklet_open((0, 0, 0.75), accent_line=True)
    rk.camera((0.12, -0.2, 0.88), (0.1, -0.05, 0.755), lens=70, fstop=4.0)
    return finish(out, center=(0, 0, 0.75), extent=1.5, luma=20)


@shot("P6-16")
def p6_16(out):
    """Plate for the post quote card: the booklet page frozen, softly out of focus, warm and readable as paper."""
    desk_macro()
    booklet_open((0, 0, 0.75))
    rk.spot("plate_key", (0.3, -0.5, 1.4), (0, 0, 0.76), 160, (1.0, 0.88, 0.7), 40, 0.7, 0.2)
    rk.camera((0.05, -0.32, 1.02), (0.02, 0.0, 0.755), lens=40, fstop=4.0, focus=0.3)
    return finish(out, center=(0, 0, 0.75), extent=1.5, luma=26)


@shot("P6-17")
def p6_17(out):
    T.exp_slab()
    pg = T.img_mat("booklet_page.png", 0.7, "bk")
    T.paper("booklet", (-0.9, 0.2, 0.01), (0.42, 0.56), pg, rz=0)
    T.paper("letter", (0.9, 0.2, 0.01), (0.42, 0.56), T.img_mat("letter.png", 0.75, "lt"), rz=0)
    for i, lab in enumerate(("THREAT", "NEIGHBOUR", "POISON")):
        T.tile(f"k{i}", (0, 0.45 - i * 0.35, 0), lab, size=(0.7, 0.24, 0.05), hot_=True, font_size=0.07)
        T.link_line((-0.68, 0.2), (-0.35, 0.45 - i * 0.35), z=0.04, r=0.01)
        T.link_line((0.68, 0.2), (0.35, 0.45 - i * 0.35), z=0.04, r=0.01)
    rk.camera((0, -2.0, 2.0), (0, 0.1, 0), lens=40)
    return exp_finish(out)


@shot("P6-18")
def p6_18(out):
    T.exp_slab()
    T.paper("booklet", (-0.9, 0.2, 0.01), (0.42, 0.56), T.img_mat("booklet_page.png", 0.7, "bk"), rz=0)
    T.paper("letter", (0.9, 0.2, 0.01), (0.42, 0.56), T.img_mat("letter.png", 0.75, "lt"), rz=0)
    for i, lab in enumerate(("THREAT", "NEIGHBOUR", "POISON")):
        T.tile(f"k{i}", (0, 0.45 - i * 0.35, 0), lab, size=(0.7, 0.24, 0.05), dim=True, font_size=0.07)
        T.link_line((-0.68, 0.2), (-0.35, 0.45 - i * 0.35), hot_=False, dashed=True, z=0.04, r=0.01)
        T.link_line((0.68, 0.2), (0.35, 0.45 - i * 0.35), hot_=False, dashed=True, z=0.04, r=0.01)
    rk.camera((0.4, -1.7, 1.4), (0, 0.1, 0), lens=40)
    return exp_finish(out)


@shot("P6-19")
def p6_19(out):
    B = T.banquet()
    # the game's theatrical 'body': an actor lying full length on the stage day bed, arms at his sides
    import human as H
    bed = [o for o in bpy.data.objects if o.type == 'MESH' and "day_bed" in o.name.lower()]
    pts = [o.matrix_world @ Vector(c) for o in bed for c in o.bound_box] if bed else []
    zlo = min(p.z for p in pts) if pts else 0.5; zhi = max(p.z for p in pts) if pts else 1.3
    a = tk.Fig("actor", "man", "suit").place((-0.6, 5.3, 0), 0).stand(weight="L", look=(0, 0))
    a.root.rotation_euler = (math.radians(-90), 0, math.radians(90))      # lying along X, face up
    a.root.location = (-0.6 + 0.85, 5.3 - 0.05, zlo + 0.6)
    bpy.context.view_layer.update()
    H.settle(a.h, zlo + 0.43 * (zhi - zlo), along=0, iters=1)
    rk.spot("stage_spot", (1.0, 1.5, 4.5), (-0.6, 5.2, 1.2), 1400, (1.0, 0.8, 0.55), 22, 0.35, 0.1)
    for i, (x, y, hd) in enumerate(((0.8, 2.6, 200), (-1.2, 2.8, 160), (1.9, 3.0, 210), (-2.4, 2.4, 150))):
        tk.Fig(f"watch{i}", ["man", "woman", "heavy", "woman"][i], ["shirt_blue", "w_blouse_rose", "suit", "w_blouse_navy"][i]).place((x, y, 0), hd).stand(weight="LR"[i % 2], look=(-5, 0))
    rk.camera((0.2, -0.8, 2.2), (-0.4, 4.6, 1.2), lens=34)
    return finish(out, center=(0, 3.5, 0), extent=8, fig_target=(-0.6, 5.0, 1.3), luma=15)


@shot("P6-20")
def p6_20(out):
    B = T.banquet()
    for k in range(6):
        T.paper(f"tstack{k}", (-6.5, 4.22, 0.78 + k * 0.006), (0.21, 0.28), T.img_mat("booklet_page.png", 0.7, "tst"), rz=math.radians(90 + k * 2), thick=0.006)
    t = tk.Fig("trepal", "man", "polo").place((-6.5, 4.62, 0), 0).stand(lean=22, weight="L", look=(18, 0))
    t.reach("R", (-6.64, 4.24, 0.83), elbow=(0.5, 0.5, -1)); t.reach("L", (-6.36, 4.22, 0.83), elbow=(0.5, 0.5, -1))
    rk.camera((-2.9, -0.4, 1.65), (-6.3, 4.3, 1.1), lens=60, fstop=2.8, focus=5.7)
    return finish(out, center=(-5, 3, 0), extent=8, fig_target=(-6.5, 4.6, 1.2), luma=15)


@shot("P6-21")
def p6_21(out):
    T.exp_slab()
    for i, lab in enumerate(("THREATS", "NEIGHBOURS", "POISON")):
        T.tile(f"k{i}", (-1.0 + i * 1.0, 0, 0), lab, size=(0.9, 0.4, 0.08), hot_=True, font_size=0.09)
    rk.camera((0, -3.0, 2.3), (0, 0, 0.05), lens=38)
    return exp_finish(out)


# ================================================================================================ PART 7
@shot("P7-01")
def p7_01(out):
    B = T.banquet(tables=((0, 0),))
    t = tk.Fig("trepal", "man", "polo").place((-0.5, -1.35, 0), 30).stand(weight="L", look=(0, 15))
    t.reach("R", (-0.25, -1.68, 1.18))          # gesturing toward her, in front of his body
    g = tk.Fig("goreck", "woman", "w_blouse_cream").place((0.4, -1.75, 0), 220).stand(weight="R", look=(5, -10))
    g.reach("R", (0.25, -1.45, 1.1), elbow=(0.5, 0.4, -1))
    T.lathe("cup", [(0, 0), (0.03, 0), (0.04, 0.08), (0.041, 0.085)], rk.mat("cup", (0.85, 0.84, 0.8), 0.3), (0.24, -1.43, 1.06))
    rk.camera((1.9, -4.3, 1.6), (0, -1.5, 1.25), lens=40)
    return finish(out, center=(0, -1.5, 0), extent=5, fig_target=(0, -1.5, 1.2), luma=15)


def for_sale(W, x, y):
    post = rk.mat("sign_post", (0.6, 0.58, 0.54), 0.6)
    T.box("fs_post", tuple(W((x, y, 0.75))), (0.07, 0.07, 1.5), post)
    T.box("fs_arm", tuple(W((x + 0.4, y, 1.45))), (0.8, 0.05, 0.05), post)
    T.box("fs_board", tuple(W((x + 0.45, y, 1.15))), (0.65, 0.03, 0.45), rk.mat("fs_board", (0.8, 0.78, 0.72), 0.6))


@shot("P7-02")
def p7_02(out):
    carr, trep = alt_world()
    day((0, 0), elev=45, azim=-60)
    W = trep["world"]
    for_sale(W, 3.0, -trep["d"] / 2 - 5.5)
    rk.camera(tuple(W((-3.5, -16, 1.8))), tuple(W((2.0, -4, 1.5))), lens=30)
    return finish(out, center=tuple(W((0, -3, 0))), extent=12, luma=30)


@shot("P7-03")
def p7_03(out):
    B = T.banquet(tables=((0, 0),))
    tk.chair((-1.2, 0.0), 0); tk.chair((1.2, 0.0), 180)
    g = tk.Fig("goreck", "woman", "w_blouse_cream"); t = tk.Fig("trepal", "man", "polo")
    tk.seat(g, (-1.2, 0.0, 0.45), 0, hands=((-0.5, -0.05, 0.82), (-0.55, 0.15, 0.82)), lean=24, look=(1.2, 0, 1.2))
    tk.seat(t, (1.2, 0.0, 0.45), 180, hands=("thigh", "thigh"), lean=6, look=(-1.2, 0, 1.2))
    rk.camera((0.1, -3.3, 1.4), (0.0, 0.0, 0.95), lens=30, fstop=4.0, focus=3.3)
    return finish(out, center=(0, 0, 0), extent=4, fig_target=(0, 0, 1.0), luma=17)


@shot("P7-04")
def p7_04(out):
    carr, trep = alt_world()
    day((0, 0), elev=40, azim=-70)
    g = tk.Fig("goreck", "woman", "w_blouse_cream").place((-14, -15.0, 0), 270).walk(0.3)
    rk.camera((-26, -18.5, 2.0), (-6, -12, 1.2), lens=34)
    return finish(out, center=(-10, -12, 0), extent=16, fig_target=(-14, -15, 1), luma=30)


@shot("P7-05")
def p7_05(out):
    carr, trep = trx_front()
    W = trep["world"]; dx, dy, _ = trep["door"]
    T.open_doorway("trepal_door")
    t = tk.Fig("trepal", "man", "polo").place(tuple(W((dx - 0.15, dy - 0.08, 0.16))), 10).stand(weight="R", look=(5, 0))
    t.reach("L", tuple(W((dx + 0.35, dy - 0.45, 1.05))))       # holding the door open, gesturing her in
    g = tk.Fig("goreck", "woman", "w_blouse_cream").place(tuple(W((dx - 0.2, dy - 1.4, 0))), 175).walk(0.4)
    rk.camera(tuple(W((dx - 3.5, dy - 7.0, 1.7))), tuple(W((dx, dy, 1.3))), lens=34)
    return finish(out, center=tuple(W((dx, dy, 0))), extent=8, fig_target=tuple(W((dx, dy - 0.6, 1.2))), luma=30)


def trx_front(elev=35, energy=2.3, color=(1.0, 0.62, 0.22)):
    carr, trep = alt_world()
    if elev >= 20:      # daytime visits: proper Florida daylight
        day((0, 0), elev=max(elev, 40), azim=-50)
    else:
        T.sun_key(elev=elev, azim=-50, energy=energy, color=color)
    return carr, trep


@shot("P7-06")
def p7_06(out):
    carr, trep = trx_front(elev=8, energy=1.2, color=(1.0, 0.45, 0.15))
    W = trep["world"]; dx, dy, _ = trep["door"]
    g = tk.Fig("goreck", "woman", "w_blouse_navy").place(tuple(W((dx, dy - 0.3, 0.16))), 180).stand(weight="L", look=(0, 0))
    rk.point("porch_l", tuple(W((dx + 0.7, dy + 0.3, 2.3))), 100, (1.0, 0.6, 0.25), 0.05)
    rk.camera(tuple(W((dx + 3.0, dy - 6.0, 1.8))), tuple(W((dx, dy, 1.3))), lens=36)
    return finish(out, center=tuple(W((dx, dy, 0))), extent=8, fig_target=tuple(W((dx, dy - 0.3, 1.2))), luma=13)


@shot("P7-07")
def p7_07(out):
    L = T.living_room()
    a = tk.Fig("trepal", "man", "polo"); b = tk.Fig("wife", "woman", "w_casual"); g = tk.Fig("goreck", "woman", "w_blouse_cream")
    tk.seat(a, (-0.45, 1.65, 0.45), -90, lean=8, look=(-2.0, 0.4, 1.0))
    tk.seat(b, (0.45, 1.65, 0.45), -90, lean=8, look=(-2.0, 0.4, 1.0))
    tk.seat(g, (-2.05, 0.4, 0.45), 20, lean=10, look=(0, 1.6, 1.0))
    T.try_ph("chess_set", (0, 0.6, 0.45), width=0.35)
    rk.camera((1.9, -2.2, 1.6), (-0.7, 1.0, 0.8), lens=30)
    return finish(out, center=(-0.5, 1, 0), extent=6, fig_target=(-0.8, 1.2, 0.9), luma=15)


@shot("P7-08")
def p7_08(out):
    D = T.dining_room(meal=True)
    figs = [("trepal", "man", "polo"), ("wife", "woman", "w_casual"), ("goreck", "woman", "w_blouse_cream")]
    for (nm, k, o), ((x, y), f) in zip(figs, D["seats"][:3]):
        tk.chair((x, y), f)
        a = math.radians(f)
        tk.seat(tk.Fig(nm, k, o), (x, y, 0.45), f, hands=("thigh", (x + math.cos(a) * 0.5, y + math.sin(a) * 0.5, 0.8)), lean=10, look=(0, 0.4, 1.0))
    rk.camera((2.4, -2.6, 1.8), (0, 0.4, 0.8), lens=30)
    return finish(out, center=(0, 0.4, 0), extent=5, fig_target=(0, 0.4, 1), luma=15)


@shot("P7-09")
def p7_09(out):
    """Night: from the Trepal side window, between dark blind slats, the unlit Carr house across the yard."""
    carr, trep = alt_world(lit_trepal=False, lit_carr=False)
    T.sun_key(elev=30, azim=100, energy=1.6, color=(0.6, 0.7, 0.95))      # moonlight from the east, on the facing walls
    rk.world_color((0.03, 0.04, 0.07), 1.0)
    W = carr["world"]
    cam = Vector((6.4, -4.2, 1.55)); tgt = Vector(W((carr["w"] * 0.1, -carr["d"] / 2, 1.8)))
    clear_view(cam, tgt, r=1.2)
    for o in bpy.data.objects:            # the Carr house stands empty: every window dark
        if "_glow" in o.name and o.name.startswith("carr"):
            o.hide_render = True
    bl = rk.mat("blinds_fg", (0.02, 0.02, 0.02), 0.9)
    for z in (1.395, 1.415, 1.435, 1.565, 1.585, 1.605):
        o = T.box("slat", (5.9, -4.2, z), (0.012, 1.2, 0.018), bl)
        o.visible_shadow = False
    rk.camera(tuple(cam), tuple(tgt), lens=32, fstop=2.8, focus=(tgt - cam).length)
    return finish(out, center=tuple(tgt), extent=16, luma=15, night=True)


@shot("P7-10")
def p7_10(out):
    D = T.dining_room()
    for i, x in enumerate((-0.08, 0.1)):
        T.lathe(f"saucer{i}", [(0, 0), (0.07, 0), (0.075, 0.01), (0, 0.01)], rk.mat("china", (0.82, 0.81, 0.78), 0.25), (x, 0.3, 0.765))
        T.lathe(f"cup{i}", [(0, 0), (0.03, 0), (0.04, 0.07), (0.041, 0.075)], rk.mat("china", (0.82, 0.81, 0.78), 0.25), (x, 0.3, 0.775))
        bpy.ops.mesh.primitive_torus_add(major_radius=0.02, minor_radius=0.005, location=(x + 0.045, 0.3, 0.815), rotation=(math.radians(90), 0, 0))
        bpy.context.active_object.data.materials.append(rk.mat("china", (0.82, 0.81, 0.78), 0.25))
    rk.spot("mk", (0.4, -0.4, 1.4), (0, 0.3, 0.78), 60, (1.0, 0.82, 0.55), 30, 0.6, 0.15)
    rk.camera((0.0, -0.15, 0.92), (0.01, 0.3, 0.8), lens=60, fstop=3.5)
    return finish(out, center=(0, 0.3, 0.78), extent=2, luma=20)


@shot("P7-11")
def p7_11(out):
    T.exp_slab()
    T.tile("a", (-1.2, 0, 0), "ARGUMENTS", size=(0.9, 0.4, 0.08), hot_=True, font_size=0.09)
    T.tile("b", (-0.2, 0, 0), "BOOKLET", size=(0.9, 0.4, 0.08), hot_=True, font_size=0.09)
    T.tile("c", (1.3, 0, 0), "THALLIUM", size=(0.9, 0.4, 0.08), dim=True, font_size=0.09)
    T.link_line((0.3, 0), (0.8, 0), hot_=False, dashed=True, z=0.05)
    rk.camera((0, -3.4, 2.6), (0, 0, 0), lens=36)
    return exp_finish(out)


@shot("P7-12")
def p7_12(out):
    desk_macro()
    booklet_open((0, 0, 0.75))
    T.box("sleeve", (0, 0, 0.762), (0.46, 0.33, 0.004), rk.mat("sleeve", (0.92, 0.92, 0.9), 0.08, alpha=0.3))
    rk.camera((-0.25, -0.45, 0.95), (0, 0, 0.755), lens=50, fstop=4.5)
    return finish(out, center=(0, 0, 0.75), extent=2, luma=22)


@shot("P7-13")
def p7_13(out):
    T.exp_slab()
    T.pawn("susp", (-0.8, 0, 0), s=1.8)
    T.tile("thal", (0.8, 0, 0), "Tl", size=(0.5, 0.5, 0.1), hot_=True, font_size=0.2)
    T.link_line((-0.6, 0), (0.5, 0), hot_=True, dashed=True, z=0.03)
    rk.camera((-0.1, -2.8, 1.7), (0, 0, 0.15), lens=40)
    return exp_finish(out)


@shot("P7-14")
def p7_14(out):
    carr, trep = trx_front()
    W = trep["world"]; dx, dy, _ = trep["door"]
    rng = random.Random(3)
    for i in range(7):   # boxes out on the path, clear of the foundation shrubs
        T.try_ph("cardboard_box_01", tuple(W((dx + 0.9 + (i % 3) * 0.55, dy - 1.9 - (i // 3) * 0.5, (i // 6) * 0.45))), rz=rng.uniform(-10, 10), height=0.45)
    ht = T.try_ph("hand_truck", tuple(W((dx - 0.9, dy - 1.6, 0))), rz=20, height=1.2)
    if ht:                # neutral steel, not red (red is for evidence only)
        T.clay_override([ht], rk.mat("truck_steel", (0.35, 0.36, 0.36), 0.4, 0.7))
    T.try_ph("cardboard_box_01", tuple(W((dx - 0.83, dy - 1.75, 0.08))), rz=20, height=0.4)   # a box loaded on it
    for o in list(bpy.data.objects):        # foundation shrubs that would push through the boxes
        if o.type == 'MESH' and o.name.lower().startswith(("shrub", "plant", "fern", "weed")):
            p_ = o.matrix_world.translation
            if (p_ - Vector(W((dx + 1.45, dy - 2.3, 0)))).length < 1.8:
                o.hide_render = True
    rk.camera(tuple(W((dx - 2.5, dy - 6.0, 1.6))), tuple(W((dx + 0.5, dy - 0.8, 0.7))), lens=34)
    return finish(out, center=tuple(W((dx, dy, 0))), extent=8, luma=30)


@shot("P7-15")
def p7_15(out):
    T.exp_slab()
    land, pins, Pm = T.florida_map(scale=0.9, pins=((-81.715, 27.871, "Alturas"), (-81.441, 27.495, "Sebring")))
    a = Pm(-81.715, 27.871); b = Pm(-81.441, 27.495)
    T.link_line(a, b, z=0.14, r=0.02)
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    rk.camera((mx - 0.6, my - 3.4, 2.8), (mx, my, 0), lens=36)
    rk.grade()
    return rk.render_to_luma(out, target=24, lo=20, hi=30)


@shot("P7-16")
def p7_16(out):
    desk_macro()
    T.plane_uv("lease", (0, 0, 0.752), (0.216, 0.279), T.img_mat("register.png", 0.75, "lease"), rot=(0, 0, 0.1))
    brass = rk.mat("key_brass", (0.72, 0.58, 0.3), 0.3, 1.0); steel = rk.mat("key_steel", (0.7, 0.7, 0.68), 0.3, 1.0)
    ring = Vector((0.02, -0.02, 0.7545))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.012, minor_radius=0.0016, location=tuple(ring))
    bpy.context.active_object.data.materials.append(steel)
    rng = random.Random(5)
    for i, (ang, m) in enumerate(((0.25, brass), (0.85, steel))):
        u = Vector((math.cos(ang), math.sin(ang), 0)); v = Vector((-u.y, u.x, 0))
        head = ring + u * 0.024
        T.cyl(f"key_head{i}", tuple(head + Vector((0, 0, -0.001))), tuple(head + Vector((0, 0, 0.0012))), 0.011, m, verts=24)
        blade_c = head + u * 0.03
        T.box(f"key_blade{i}", tuple(blade_c + Vector((0, 0, 0.0001))), (0.036, 0.006, 0.0019), m, rot=(0, 0, ang))
        for k in range(5):   # cut teeth along one edge
            tp = head + u * (0.017 + k * 0.0065) - v * 0.004
            T.box(f"key_tooth{i}{k}", tuple(tp + Vector((0, 0, 0.0001))), (0.004, 0.003 + rng.random() * 0.002, 0.0019), m, rot=(0, 0, ang))
    rk.camera((0.16, -0.18, 0.86), (0.03, 0.0, 0.754), lens=70, fstop=5.0)
    return finish(out, center=(0, 0, 0.75), extent=1.5, luma=22)


@shot("P7-17")
def p7_17(out):
    carr, trep = trx_front()
    W = trep["world"]; dx, dy, _ = trep["door"]
    g = tk.Fig("goreck", "woman", "w_blouse_cream").place(tuple(W((dx, dy - 1.6, 0))), 180).walk(0.35, swing=4)
    bpy.context.view_layer.update()
    c = (g.h.bone_tail("wrist.L") + g.h.bone_tail("wrist.R")) / 2
    tgt = c + Vector(W((0, 0.35, 0.3))) - Vector(W((0, 0, 0)))
    T.open_doorway("trepal_door")
    # facing +Y her left hand is on the -X side: hands on the box's two ends, box carried in front at waist height
    g.reach("L", tgt + Vector((-0.21, 0.12, 0))); g.reach("R", tgt + Vector((0.21, 0.12, 0)))
    T.box("carry_box", tuple(tgt + Vector((0, 0.14, 0))), (0.4, 0.3, 0.28), rk.mat("cardbox", (0.6, 0.48, 0.32), 0.85))
    rk.camera(tuple(W((dx - 1.6, dy - 6.5, 1.5))), tuple(W((dx, dy - 1, 1.2))), lens=36)
    return finish(out, center=tuple(W((dx, dy, 0))), extent=8, fig_target=tuple(W((dx, dy - 1.6, 1.1))), luma=30)


@shot("P7-18")
def p7_18(out):
    carr, trep = trx_front()
    W = trep["world"]; dx, dy, _ = trep["door"]
    tk.Fig("goreck", "woman", "w_blouse_cream").place(tuple(W((dx, dy - 0.5, 0.16))), 0).stand(weight="L")
    rk.camera((2, -24, 26), (3, 0, 0), lens=34)
    return finish(out, center=(2, 0, 0), extent=24, luma=30)


@shot("P7-19")
def p7_19(out):
    carr, trep = trx_front()
    gx, gy = 20.5, 12.5 - 3.0
    for o in bpy.data.objects:            # the detached garage gets a real up-and-over door, not a house front
        if o.name.startswith(("tgarage_wf", "tgarage_door")):
            o.hide_render = True
    trim = rk.mat("gd_trim", (0.72, 0.7, 0.66), 0.55)
    T.box("gdoor_dark", (gx, gy + 0.02, 1.2), (2.7, 0.04, 2.1), rk.mat("garage_dark", (0.03, 0.03, 0.03), 0.8))
    for x in (-1.39, 1.39):
        T.box("gd_jamb", (gx + x, gy - 0.03, 1.2), (0.09, 0.08, 2.2), trim)
    T.box("gd_head", (gx, gy - 0.03, 2.29), (2.87, 0.08, 0.09), trim)
    pm = rk.mat("gdoor", (0.66, 0.64, 0.58), 0.5)
    T.box("gdoor", (gx, gy - 0.1, 1.95), (2.66, 0.05, 0.62), pm)     # panel caught a third of the way up
    for k in range(3):
        T.box("gdoor_rib", (gx, gy - 0.13, 1.72 + k * 0.2), (2.6, 0.012, 0.02), pm)
    # a uniformed officer raises the up-and-over door; two agents in plain dark windbreakers wait (no lettering)
    for i, (x, y, hd, o) in enumerate(((-1.0, -1.6, 185, "suit"), (0.4, -2.1, 175, "suit"), (1.0, -0.5, 180, "shirt_blue"))):
        f = tk.Fig(f"agent{i}", "man", o).place((gx + x, gy + y, 0), hd).stand(weight="LR"[i % 2], look=(-6, 0))
        if i == 2:
            f.reach("L", (gx + 0.75, gy - 0.16, 1.66)); f.reach("R", (gx + 1.2, gy - 0.16, 1.66))
    rk.camera((gx + 3.6, gy - 7.5, 1.9), (gx, gy - 0.5, 1.3), lens=32)
    return finish(out, center=(gx, gy, 0), extent=8, fig_target=(gx, gy - 2.0, 1.1), luma=30)


if __name__ == "__main__":
    sid, outdir = sys.argv[-2], sys.argv[-1]
    rk.setup(res=(960, 540), spp=16)
    os.makedirs(outdir, exist_ok=True)
    SHOTS[sid](os.path.join(outdir, sid + ".png"))
