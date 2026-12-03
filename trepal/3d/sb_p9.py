"""Trepal Part 9 (the trial) and Part 10 (what remains) storyboard.   python3 sb_p9.py P9-01 /out/dir"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import tk, rk, tsets as T
from sb_p1 import finish, alt_world, banquet_people
from sb_p2 import exp_finish, bench_scene
from sb_p3 import evidence_bag
from sb_p4 import desk_macro, day
from sb_p6 import booklet_open
from sb_p8 import drawer_open

SHOTS = {}


def shot(sid):
    def d(f):
        SHOTS[sid] = f
        return f
    return d


def court_people(C, gallery=True, jury=True, skip_juror=None):
    rng = random.Random(5)
    outfits = ["suit", "suit_grey", "shirt_blue", "w_blouse_navy", "w_blouse_cream", "w_blouse_rose", "shirt"]
    if jury:
        for i in range(6):
            if i == skip_juror:
                continue
            o = outfits[i % len(outfits)]
            f = tk.Fig(f"juror{i}", "woman" if o.startswith("w_") else "man", o)
            tk.seat(f, (-5.2, -0.5 + i * 0.65, 0.44), 0, lean=4, feet_fwd=0.42, look=(0, 2.5, 1.2))
    if gallery:
        for r in range(2):
            for i in range(5):
                o = rng.choice(outfits)
                f = tk.Fig(f"gal{r}{i}", "woman" if o.startswith("w_") else "man", o)
                tk.seat(f, (-3.0 + i * 1.5, -0.85 - r * 1.0, 0.44), 90, lean=4, feet_fwd=0.42, look=(0, 4.0, 1.5))


# ================================================================================================ PART 9
@shot("P9-01")
def s01(out):
    C = T.courtroom()
    court_people(C)
    j = tk.Fig("judge", "man", "suit_grey")
    tk.seat(j, (0, 5.0, 1.0), -90, lean=6, feet_fwd=0.35, look=(0, 0, 1.4))
    rk.camera((-4.5, -6.5, 2.9), (0, 2.5, 1.0), lens=26)
    return finish(out, center=(0, 1, 0), extent=12, fig_target=(0, 1, 1), luma=15)


@shot("P9-02")
def s02(out):
    K = T.kitchen()
    rk.camera((2.5, -2.4, 1.6), (-0.5, 1.5, 0.9), lens=26)
    return finish(out, center=(0, 0.5, 0), extent=6, luma=12)


@shot("P9-03")
def s03(out):
    """HYPOTHETICAL ONLY: an anonymous dark pawn near a generic bottle, inside a dashed outline. Not a depiction."""
    T.exp_slab()
    dark = rk.mat("hyp_dark", (0.05, 0.05, 0.06), 0.6)
    p = T.pawn("anon", (-0.35, 0, 0), s=2.2, kind=("man", "shirt")); T.set_obj_mat(p, dark)
    b = T.cola_bottle("b", (0.3, 0, 0), fill=0.9)
    T.clay_override(b, rk.mat("exp_clay", (0.72, 0.72, 0.7), 0.6))
    for i in range(24):
        a0 = 2 * math.pi * i / 24; a1 = a0 + math.pi / 24
        T.cyl("dash", (math.cos(a0) * 0.85, math.sin(a0) * 0.6, 0.01), (math.cos(a1) * 0.85, math.sin(a1) * 0.6, 0.01), 0.012,
              T.mat("seldom_yellow_exp", (0.78, 1.0, 0.0), 0.4, emit=(0.78, 1.0, 0.0), estr=0.6), verts=8)
    rk.camera((0, -2.9, 1.9), (0, 0, 0.25), lens=40)
    return exp_finish(out)


@shot("P9-04")
def s04(out):
    C = T.courtroom()
    ex, ey, ez = C["exhibit"]
    g, b = T.carrier8((ex - 0.4, ey, ez), rz=10)
    evidence_bag("bb_bag", (ex + 0.15, ey - 0.1, ez + 0.006), size=(0.16, 0.22))
    T.brown_bottle((ex + 0.15, ey - 0.12, ez + 0.012))
    T.bench_capper((ex + 0.45, ey + 0.1, ez))
    rk.spot("ex_key", (ex - 0.8, ey - 1.2, 2.4), (ex, ey, ez), 200, (1.0, 0.85, 0.6), 30, 0.5, 0.1)
    rk.camera((ex - 1.3, ey - 1.3, 1.35), (ex + 0.05, ey, ez + 0.08), lens=42, fstop=4.0)
    return finish(out, center=(ex, ey, ez), extent=3, luma=17)


@shot("P9-05")
def s05(out):
    T.exp_slab()
    for i, lab in enumerate(("OPPORTUNITY", "THREATS", "KNOWLEDGE", "DISCOVERIES")):
        T.tile(f"k{i}", (-0.47 + (i % 2) * 0.94, 0.23 - (i // 2) * 0.46, 0), lab, size=(0.9, 0.42, 0.08), hot_=True, font_size=0.08)
    rk.camera((0, -2.6, 2.4), (0, 0, 0), lens=40)
    return exp_finish(out)


@shot("P9-06")
def s06(out):
    C = T.courtroom()
    court_people(C, gallery=False, skip_juror=5)
    for o in list(bpy.data.objects):
        if o.name.startswith("juror0"):
            pass
    fp = tk.Fig("foreperson", "man", "suit_grey").place((-5.2, 2.75, 0.0), 90).stand(weight="L", look=(0, 0))
    fp.reach("R", (-4.88, 2.62, 1.1)); fp.reach("L", (-4.88, 2.88, 1.08))      # folded verdict form held in front
    T.box("verdict_form", (-4.86, 2.75, 1.1), (0.02, 0.22, 0.14), rk.mat("form_paper", (0.88, 0.87, 0.82), 0.7), rot=(0, math.radians(-15), 0))
    rk.camera((-2.0, -2.5, 1.7), (-4.8, 1.6, 1.2), lens=34)
    return finish(out, center=(-4.5, 1, 0), extent=6, fig_target=(-4.6, 2.0, 1.2), luma=15)


@shot("P9-07")
def s07(out):
    desk_macro()
    T.plane_uv("verdict", (0, 0, 0.752), (0.216, 0.279), T.img_mat("register.png", 0.75, "verdict"), rot=(0, 0, 0.08))
    rk.camera((0.25, -0.38, 0.95), (0.0, 0.0, 0.755), lens=55, fstop=4.0)
    return finish(out, center=(0, 0, 0.75), extent=2, luma=22)


@shot("P9-08")
def s08(out):
    T.exp_slab()
    dark = rk.mat("exp_dim", (0.22, 0.23, 0.24), 0.7)
    for i in range(7):
        p_ = T.pawn(f"fp{i}", (-1.5 + i * 0.5, 0, 0), hot_=(i != 0), s=1.6, kind=("woman", "w_casual") if i == 0 else None)
        if i == 0:
            T.set_obj_mat(p_, dark)
    rk.camera((0, -3.6, 2.0), (0, 0, 0.2), lens=38)
    return exp_finish(out)


@shot("P9-09")
def s09(out):
    bench_scene()
    evidence_bag("bag", (0, 0, 0.946), size=(0.16, 0.22))
    T.crown_cap("tcap", (0, -0.02, 0.952 - 0.2275), rk.mat("crown_cap", (0.55, 0.53, 0.5), 0.3, 0.9))
    rk.camera((-0.15, -0.25, 1.1), (0, -0.02, 0.955), lens=60, fstop=4.0)
    return finish(out, center=(0, 0, 0.95), extent=1.5, luma=20)


@shot("P9-10")
def s10(out):
    C = T.courtroom()
    court_people(C, jury=False)
    d = tk.Fig("defendant", "man", "suit").place((1.6, 0.95, 0), 0).stand(weight="L", look=(-5, 0))
    l = tk.Fig("lawyer", "man", "suit_grey").place((2.3, 0.95, 0), 0).stand(weight="R", look=(-5, -10))
    rk.camera((0.3, -5.5, 2.0), (1.0, 3.0, 1.3), lens=34)
    return finish(out, center=(0, 1, 0), extent=10, fig_target=(1.9, 0.95, 1.2), luma=14)


@shot("P9-11")
def s11(out):
    L = T.lab("fbilab")
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and "ceiling" in o.name:
            o.data.energy = 90
    rk.camera((3.0, -2.6, 1.7), (-0.5, 1.6, 1.0), lens=28)
    return finish(out, center=(0, 1, 0), extent=6, luma=12)


@shot("P9-12")
def s12(out):
    D = T.doj_office()
    x, y, z = D["desk"]
    for o in bpy.data.objects:            # the closed report becomes an open bound report with a page mid-turn
        if o.name == "report":
            o.hide_render = True
    from sb_p6 import booklet_open
    booklet_open((0.1, 0.9, 0.77))
    pg = T.img_mat("booklet_page.png", 0.7, "rp_turn")
    T.plane_uv("page_turn", (0.13, 0.9, 0.86), (0.19, 0.27), pg, rot=(0, math.radians(-55), 0))
    rk.spot("rep_key", (0.5, 0.3, 1.5), (0.1, 0.9, 0.78), 160, (1.0, 0.92, 0.8), 35, 0.6, 0.1)
    rk.camera((0.1, 0.38, 1.18), (0.1, 0.92, 0.78), lens=45, fstop=4.0)
    return finish(out, center=(x, y, 0.8), extent=2, luma=20)


@shot("P9-14")
def s14(out):
    """An expert witness in a suit stands beside a chart easel in the well, pointing to it; seen from the gallery."""
    C = T.courtroom()
    ex, ey = 1.0, 2.2
    board = Vector((ex - 0.75, ey, 1.35))
    T.box("easel_chart", tuple(board), (0.75, 0.03, 0.95), rk.mat("chart_board", (0.84, 0.83, 0.78), 0.7))
    gm = rk.mat("chart_bar", (0.3, 0.32, 0.35), 0.6)
    for k, h in enumerate((0.25, 0.4, 0.62)):       # a simple bar chart on the board (no words)
        zc = 1.0 + h / 2
        T.box("chart_bar", (board.x - 0.22 + k * 0.22, board.y - 0.02, zc), (0.12, 0.006, h), gm)
    for dx, dy in ((-0.3, 0.1), (0.3, 0.1), (0.0, 0.4)):
        T.cyl("easel_leg", (board.x + dx, board.y + dy, 0), (board.x, board.y + 0.05, 1.85), 0.015, rk.mat("easel", (0.4, 0.3, 0.2), 0.6))
    w = tk.Fig("expert", "man", "suit").place((ex, ey - 0.2, 0), 160).stand(weight="R", look=(5, -20))
    w.reach("R", (board.x + 0.3, board.y - 0.15, 1.5))
    court_people(C, gallery=True, jury=False)
    rk.camera((-0.4, -1.4, 2.6), (0.5, 2.2, 1.2), lens=36)
    return finish(out, center=(0, 1, 0), extent=7, fig_target=(ex, ey, 1.2), luma=18)


@shot("P9-15")
def s15(out):
    D = T.doj_office()
    x, y, z = D["desk"]
    r = tk.Fig("reviewer", "woman", "w_blouse_navy")
    tk.chair((x, y - 0.75), 90, aid="SchoolChair_01", height=0.85)
    tk.seat(r, (x, y - 0.7, 0.47), 90, hands=((x - 0.1, y - 0.15, z + 0.03), (x + 0.15, y - 0.12, z + 0.03)), lean=14, look=(x, y - 0.1, z))
    for i in range(4):
        T.box(f"flag{i}", (x + 0.22, y - 0.12 + i * 0.05, z + 0.05), (0.03, 0.012, 0.002), T.mat("seldom_yellow_exp", (0.78, 1.0, 0.0), 0.4, emit=(0.78, 1.0, 0.0), estr=0.3))
    rk.camera((x - 1.7, y - 1.9, 1.6), (x, y - 0.4, 0.95), lens=34)
    return finish(out, center=(x, y, 0), extent=4, fig_target=(x, y - 0.6, 1.0), luma=15)


@shot("P9-16")
def s16(out):
    T.exp_slab()
    T.box("nb", (0, 0, 0.03), (0.6, 0.8, 0.06), rk.mat("exp_clay", (0.72, 0.72, 0.7), 0.6), bevel=0.01)
    for i in range(6):
        hot_ = i in (2, 4)
        T.box(f"page{i}", (0.0, -0.3 + i * 0.12, 0.065), (0.5, 0.06, 0.005),
              T.mat("seldom_yellow_exp", (0.78, 1.0, 0.0), 0.4, emit=(0.78, 1.0, 0.0), estr=0.6) if hot_ else rk.mat("exp_dim", (0.22, 0.23, 0.24), 0.7))
    rk.camera((0.3, -1.5, 1.4), (0, 0, 0), lens=40)
    return exp_finish(out)


@shot("P9-17")
def s17(out):
    T.exp_slab()
    T.tile("test", (0, -0.25, 0), "TESTS DONE", size=(0.9, 0.35, 0.08), dim=True, font_size=0.08)
    T.tile("concl", (0.25, 0.15, 0.08), "CONCLUSIONS", size=(1.4, 0.35, 0.08), hot_=True, font_size=0.08)
    rk.camera((0.2, -1.8, 1.4), (0.1, 0, 0.05), lens=40)
    return exp_finish(out)


@shot("P9-18")
def s18(out):
    T.exp_slab()
    T.box("bar_rep", (-0.4, 0, 0.3), (0.4, 0.4, 0.6), rk.mat("exp_clay", (0.72, 0.72, 0.7), 0.6))
    T.box("bar_court", (0.4, 0, 0.55), (0.4, 0.4, 1.1), T.mat("seldom_yellow_exp", (0.78, 1.0, 0.0), 0.4, emit=(0.78, 1.0, 0.0), estr=0.6))
    T.tile("l1", (-0.4, -0.45, 0), "REPORT", size=(0.6, 0.2, 0.04), dim=True, font_size=0.07)
    T.tile("l2", (0.4, -0.45, 0), "TESTIMONY", size=(0.6, 0.2, 0.04), hot_=True, font_size=0.06)
    rk.camera((0.3, -3.4, 1.6), (0, 0, 0.5), lens=38)
    return exp_finish(out)


@shot("P9-19")
def s19(out):
    T.prison_ext()
    rk.world_color((0.03, 0.04, 0.07), 1.0)
    T.sky_backdrop(center=(0, 0), dist=80, warm=(0.25, 0.22, 0.25), cool=(0.04, 0.05, 0.1), strength=1.0)
    rk.spot("flood", (-6, -12, 12), (0, 8, 4), 9000, (0.9, 0.95, 1.0), 45, 0.6, 0.5)
    rk.camera((-12, -24, 3.0), (2, 4, 5.0), lens=30)
    return finish(out, center=(0, 2, 0), extent=26, luma=16, night=True)


# ================================================================================================ PART 10
def two_vials():
    bench_scene()
    for i, x in enumerate((-0.08, 0.08)):
        T.lathe(f"vial{i}", [(0, 0), (0.014, 0.005), (0.014, 0.1), (0.0, 0.1)], rk.mat("vial_glass", (0.85, 0.88, 0.86), 0.05), (x, 0, 0.94))
        T.lathe(f"vcap{i}", [(0, 0.1), (0.016, 0.1), (0.016, 0.12), (0, 0.12)], rk.mat("vcap", (0.2, 0.2, 0.22), 0.5), (x, 0, 0.94))
    rk.area("k", (-0.4, -0.5, 1.4), (0, 0, 1.0), 0.4, 15, (1.0, 0.9, 0.8))


@shot("P10-01")
def p10_01(out):
    two_vials()
    rk.camera((0.0, -0.5, 1.08), (0, 0, 1.0), lens=60, fstop=4.0)
    return finish(out, center=(0, 0, 1), extent=1.5, luma=20)


def tiles_present_compound(present_hot=True, compound="dim", checks=1, crack=False, label2="WHICH COMPOUND?", cam=None):
    """Two tiles: the element (flask icon, lit: thallium present) and the compound above it (a clay question mark,
    grey). Check marks are raised clay ticks on the element tile; the crack is a dark jagged split across the
    compound tile. Words go in post."""
    T.exp_slab()
    T.tile("pres", (0, -0.3, 0), "Tl PRESENT", size=(1.2, 0.4, 0.08), hot_=present_hot, dim=not present_hot, font_size=0.1)
    T.tile_icon("flask", (-0.25, -0.3, 0.08), s=1.3, hot_tile=present_hot)
    T.tile("comp", (0, 0.3, 0.0), label2, size=(1.2, 0.4, 0.08), hot_=(compound == "hot"), dim=(compound == "dim"), font_size=0.08)
    qm = rk.mat("icon_pale", (0.78, 0.78, 0.76), 0.55)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.06, minor_radius=0.014, location=(-0.25, 0.32, 0.17), rotation=(math.radians(70), 0, 0))
    q = bpy.context.active_object; q.data.materials.append(qm)
    T.cyl("qm_stem", (-0.25, 0.3, 0.1), (-0.25, 0.31, 0.13), 0.014, qm)
    T.sphere("qm_dot", (-0.25, 0.29, 0.085), 0.016, qm)
    tick = rk.mat("icon_dark", (0.12, 0.12, 0.13), 0.5)
    for i in range(checks):            # a raised tick: short stroke + long stroke
        cx = 0.25 + i * 0.22
        T.box(f"chk_s{i}", (cx - 0.035, -0.31, 0.095), (0.06, 0.018, 0.02), tick, rot=(0, 0, math.radians(-45)))
        T.box(f"chk_l{i}", (cx + 0.03, -0.29, 0.095), (0.12, 0.018, 0.02), tick, rot=(0, 0, math.radians(50)))
    if crack:
        pts = [(-0.6, 0.31), (-0.42, 0.36), (-0.25, 0.27), (-0.05, 0.35), (0.12, 0.26), (0.3, 0.34), (0.45, 0.28), (0.6, 0.33)]
        dark = rk.mat("crack_dark", (0.01, 0.01, 0.01), 0.9)
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            T.cyl("crack", (x0, y0, 0.081), (x1, y1, 0.081), 0.012, dark, verts=6)
    if cam:
        rk.camera(*cam)
    else:
        rk.camera((0.0, -2.4, 2.1), (0, 0, 0.05), lens=40)


@shot("P10-02")
def p10_02(out):
    """The brown evidence bottle, bagged, upright under a lab lamp on the bench; the lab soft behind."""
    L = T.lab("lab")
    bx, by, bz = L["island"]
    T.brown_bottle((bx, by, bz), accent=False)
    evidence_bag("bag", (bx, by + 0.06, bz + 0.002), size=(0.16, 0.24))
    T.box("bag_upright", (bx, by + 0.005, bz + 0.07), (0.075, 0.075, 0.14), rk.mat("evbag", (0.9, 0.9, 0.88), 0.15, alpha=0.18), bevel=0.01)
    rk.spot("lab_lamp", (bx + 0.25, by - 0.25, bz + 0.6), (bx, by, bz + 0.05), 140, (1.0, 0.95, 0.88), 25, 0.4, 0.05)
    rk.accent((bx, by, bz + 0.06), energy=50, size_deg=8, offset=(0.15, 0.35, 0.2))
    rk.camera((bx - 0.12, by - 0.42, bz + 0.16), (bx, by, bz + 0.06), lens=60, fstop=3.2)
    return finish(out, center=(bx, by, bz), extent=2, luma=22)

@shot("P10-03")
def p10_03(out):
    tiles_present_compound(compound="dim", cam=((-0.5, -2.2, 1.6), (0, 0.1, 0.05), 40))
    return exp_finish(out)


@shot("P10-04")
def p10_04(out):
    L = T.lab("lab2")
    a = tk.Fig("analyst2", "man", "shirt_blue").place((-1.5, 1.4, 0), 180).stand(lean=12, weight="R", look=(28, 0))
    a.reach("R", (-1.25, 1.95, 1.05)); a.reach("L", (-1.75, 1.95, 1.0))
    rk.camera((-3.4, -1.0, 1.6), (-1.2, 2.0, 1.0), lens=34)
    return finish(out, center=(-1, 1.5, 0), extent=6, fig_target=(-1.5, 1.4, 1.2), luma=15)


@shot("P10-05")
def p10_05(out):
    """An analyst at an atomic-absorption instrument, side-on, reading its display; sample tubes in a rack."""
    L = T.lab("lab2")
    ix, iy, iz = -1.5, 2.2, 0.94
    gl = rk.mat("tube_glass", (0.85, 0.88, 0.86), 0.05)
    T.box("rack", (ix + 0.55, iy - 0.15, iz + 0.03), (0.3, 0.08, 0.06), rk.mat("rack_white", (0.8, 0.8, 0.78), 0.5))
    for k in range(7):
        T.lathe(f"tube{k}", [(0, 0), (0.007, 0.004), (0.007, 0.1), (0, 0.1)], gl, (ix + 0.42 + k * 0.04, iy - 0.15, iz + 0.02))
    a = tk.Fig("analyst3", "man", "shirt_blue").place((ix + 0.05, iy - 0.95, 0), 175).stand(lean=8, weight="L", look=(10, 8))
    a.reach("R", (ix + 0.18, iy - 0.33, iz + 0.22))
    rk.spot("ana_key", (ix + 1.2, iy - 1.6, 2.4), (ix, iy, iz + 0.2), 500, (0.95, 0.97, 1.0), 35, 0.5, 0.1)
    rk.camera((ix + 2.2, iy - 2.3, 1.55), (ix + 0.05, iy - 0.45, 1.2), lens=34)
    return finish(out, center=(ix, iy, 0), extent=4, fig_target=(ix + 0.15, iy - 0.75, 1.2), luma=20)

@shot("P10-06")
def p10_06(out):
    """Illustrative: a lab report page (blurred text) with red-pencil lines and query marks in the margins."""
    desk_macro()
    T.plane_uv("report", (0, 0, 0.752), (0.216, 0.279), T.img_mat("booklet_page.png", 0.75, "rep_pg"), rot=(0, 0, 0.08))
    red = rk.mat("redline", (0.6, 0.05, 0.04), 0.5)
    rng = random.Random(7)
    for k in range(6):                     # margin strokes and underlines in red pencil
        y = -0.1 + k * 0.04
        T.cyl("red_margin", (-0.095, y, 0.7535), (-0.095, y + 0.025, 0.7535), 0.0012, red, verts=6)
        if k % 2 == 0:
            T.cyl("red_under", (-0.07, y + 0.006, 0.7535), (0.03 + rng.uniform(0, 0.05), y + 0.008, 0.7535), 0.0009, red, verts=6)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.012, minor_radius=0.0012, location=(0.08, 0.06, 0.7535))
    bpy.context.active_object.data.materials.append(red)
    rk.spot("rep_key", (0.3, -0.4, 1.3), (0, 0, 0.755), 180, (1.0, 0.92, 0.8), 35, 0.6, 0.15)
    rk.camera((-0.2, -0.26, 0.9), (-0.04, 0.0, 0.752), lens=55, fstop=3.2)
    return finish(out, center=(0, 0, 0.75), extent=1.5, luma=24)

@shot("P10-07")
def p10_07(out):
    tiles_present_compound(checks=2, label2="DISPUTED", crack=True, cam=((-0.2, -1.6, 1.8), (0, 0.2, 0.05), 40))
    return exp_finish(out)


@shot("P10-08")
def p10_08(out):
    """A spectrometer printout on fanfold paper: a flat trace with one sharp peak, the peak circled in pen."""
    from sb_p3 import chart_trace
    desk_macro()
    T.paper("printout", (0, 0, 0.752), (0.24, 0.34), rk.mat("chart_paper", (0.88, 0.87, 0.82), 0.8))
    T.paper("printout2", (0.01, 0.35, 0.751), (0.24, 0.34), rk.mat("chart_paper", (0.88, 0.87, 0.82), 0.8), rz=0.03)
    for x in (-0.11, 0.11):
        T.plane_uv("sprk", (x, 0.15, 0.7535), (0.018, 0.68), T.img_mat("sprocket.png", 0.7, "sprk"))
    gm = rk.mat("chart_grid", (0.5, 0.55, 0.6), 0.6)
    for k in range(8):
        T.box("pgrid", (-0.09 + k * 0.026, 0, 0.7532), (0.0006, 0.3, 0.0003), gm)
    chart_trace(-0.09, -0.04, 0.7536, w=0.18, h=0.08, ink=rk.mat("ink_blue", (0.08, 0.1, 0.3), 0.4))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.016, minor_radius=0.0011, location=(0.009, 0.036, 0.7536))
    bpy.context.active_object.data.materials.append(rk.mat("pen_ring", (0.1, 0.1, 0.12), 0.4))
    rk.spot("pr_key", (0.3, -0.4, 1.3), (0, 0, 0.755), 180, (1.0, 0.92, 0.8), 35, 0.6, 0.15)
    rk.camera((0.14, -0.26, 0.9), (0.0, 0.02, 0.752), lens=55, fstop=3.2)
    return finish(out, center=(0, 0, 0.75), extent=1.5, luma=24)

@shot("P10-09")
def p10_09(out):
    C = T.courtroom()
    for i, x in enumerate((-1.2, 0, 1.2)):
        tk.chair((x, 5.0), -90, aid="painted_wooden_chair_02") if False else None
    rk.camera((-1.5, -0.6, 2.7), (0.3, 4.2, 0.9), lens=28)      # over the bar rail: the long bench and empty counsel tables
    return finish(out, center=(0, 2, 0), extent=10, luma=17)


@shot("P10-10")
def p10_10(out):
    desk_macro()
    for i in range(5):
        T.plane_uv(f"op{i}", (0.0 + i * 0.003, 0.0, 0.752 + i * 0.002), (0.216, 0.279), T.img_mat("booklet_page.png", 0.7, f"op{i}"), rot=(0, 0, 0.05 * i))
    rk.camera((-0.3, -0.35, 0.92), (0.0, 0.0, 0.76), lens=50, fstop=4.5)
    return finish(out, center=(0, 0, 0.75), extent=2, luma=22)


@shot("P10-11")
def p10_11(out):
    desk_macro()
    T.plane_uv("op", (0, 0, 0.752), (0.216, 0.279), T.img_mat("register.png", 0.7, "op"), rot=(0, 0, 0.05))
    T.lathe("stamp", [(0, 0.0), (0.035, 0.0), (0.035, 0.03), (0.015, 0.05), (0.015, 0.1), (0.03, 0.12), (0, 0.13)], rk.mat("stamp_wood", (0.35, 0.25, 0.15), 0.5), (0.05, 0.03, 0.8))
    rk.camera((0.3, -0.3, 0.95), (0.03, 0.02, 0.8), lens=50, fstop=4.0)
    return finish(out, center=(0, 0, 0.75), extent=2, luma=22)


@shot("P10-12")
def p10_12(out):
    T.prison_ext()
    T.sun_key(elev=4, azim=-120, energy=0.8, color=(1.0, 0.42, 0.14))
    rk.camera((18, -26, 6.0), (0, 6, 3.0), lens=32)
    return finish(out, center=(0, 2, 0), extent=26, luma=12)


@shot("P10-13")
def p10_13(out):
    T.prison_ext()
    day((0, 0), elev=45, azim=-60)
    rk.camera((-30, -44, 30), (0, 4, 0), lens=30)
    return finish(out, center=(0, 2, 0), extent=30, luma=14)


@shot("P10-14")
def p10_14(out):
    desk_macro()
    T.plane_uv("news", (0, 0, 0.752), (0.216, 0.279), T.img_mat("booklet_page.png", 0.7, "news"), rot=(0, 0, -0.1))
    rk.camera((0.2, -0.36, 0.95), (0, 0, 0.755), lens=55, fstop=4.0)
    return finish(out, center=(0, 0, 0.75), extent=2, luma=22)


@shot("P10-16")
def p10_16(out):
    carr, trep = alt_world()
    W = carr["world"]
    T.sun_key(elev=18, azim=-80, energy=5.0, color=(1.0, 0.8, 0.55))       # clear early-morning sun
    rk.world_color((0.4, 0.48, 0.6), 1.0)
    T.sky_backdrop(center=(0, 0), dist=60, warm=(1.0, 0.8, 0.6), cool=(0.5, 0.62, 0.85), strength=1.3)
    for o in bpy.data.objects:            # the mailbox flag is red-orange: keep red for evidence only
        if o.name.startswith(("mb_flag",)):
            o.hide_render = True
    rk.camera(tuple(W((-22, -26, 12))), tuple(W((0, 0, 0))), lens=34)
    return finish(out, center=tuple(W((0, 0, 0))), extent=24, luma=28)


@shot("P10-17")
def p10_17(out):
    carr, trep = alt_world()
    T.sun_key(elev=10, azim=-90, energy=4.5, color=(1.0, 0.75, 0.45))       # early sun low down the road
    rk.world_color((0.4, 0.48, 0.6), 1.0)
    T.sky_backdrop(center=(0, 0), dist=60, warm=(1.0, 0.8, 0.6), cool=(0.5, 0.62, 0.85), strength=1.3)
    for o in bpy.data.objects:
        if o.name.startswith(("mb_flag",)):
            o.hide_render = True
    rk.camera((-30, -15.5, 1.7), (10, -14.5, 1.2), lens=32)
    return finish(out, center=(-10, -15, 0), extent=24, luma=26)


@shot("P10-18")
def p10_18(out):
    S = T.sheriff_office()
    T.box("plaque", (2.6, 3.39, 1.7), (0.35, 0.03, 0.45), rk.mat("plaque_wood", (0.3, 0.2, 0.12), 0.35, coat=0.6), bevel=0.01)
    T.box("plaque_plate", (2.6, 3.37, 1.7), (0.26, 0.01, 0.3), rk.mat("brass_plate", (0.75, 0.6, 0.3), 0.25, 1.0), bevel=0.004)
    T.cyl("plaque_seal", (2.6, 3.362, 1.79), (2.6, 3.358, 1.79), 0.045, rk.mat("seal_gold", (0.8, 0.65, 0.3), 0.3, 1.0), verts=32)
    for k in range(3):                    # engraved lines (blank; the award text is a post label)
        T.box("plaque_line", (2.6, 3.363, 1.68 - k * 0.045), (0.18 - k * 0.03, 0.002, 0.008), rk.mat("engr", (0.35, 0.28, 0.14), 0.4, 0.8))
    rk.spot("pk", (2.2, 2.6, 2.4), (2.6, 3.4, 1.7), 260, (1.0, 0.88, 0.65), 25, 0.5, 0.1)
    rk.camera((2.1, 2.3, 1.6), (2.6, 3.4, 1.7), lens=50, fstop=3.5)
    return finish(out, center=(2.6, 3, 1.5), extent=3, luma=24)


@shot("P10-20")
def p10_20(out):
    B = T.banquet()
    for (x, y), face, tc in B["seats"][::2]:
        tk.chair((x + math.cos(math.radians(face)) * -0.35, y + math.sin(math.radians(face)) * -0.35), face + 25)
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and "_light" in o.name:
            o.data.energy = 0.0
    rk.camera((-7.0, -7.0, 4.2), (0.2, 0.6, 0.6), lens=28)
    return finish(out, center=(0, 0.5, 0), extent=14, luma=13)


@shot("P10-21")
def p10_21(out):
    carr, trep = alt_world()
    W = trep["world"]; dx, dy, _ = trep["door"]
    day(tuple(W((0, 0, 0)))[:2], elev=40, azim=-50)
    T.open_doorway("trepal_door")             # the front door stands open on an empty hall
    rk.camera(tuple(W((dx - 1.2, dy - 4.2, 1.5))), tuple(W((dx, dy, 1.2))), lens=36)
    return finish(out, center=tuple(W((dx, dy, 0))), extent=6, luma=28)


@shot("P10-22")
def p10_22(out):
    T.room("empty", (6, 5), floor="wood_floor", wall="beige_wall_001", wall_tint=(0.9, 0.86, 0.76))
    T.window("ew", (-2.94, 0.4, 1.4), (1, 0, 0), w=1.6, h=1.3, lit=True, blinds=False)     # bright day in the window
    # the window's sun patch on the floor and the shaft through the dust (light placed just inside the window)
    rk.spot("sunbeam", (-2.85, 0.4, 1.9), (-0.6, 0.0, 0.0), 2500, (1.0, 0.82, 0.58), 30, 0.05, 0.05)
    # moving-day dust: a soft volume in the beam
    vol = bpy.data.materials.new("dust_vol"); vol.use_nodes = True
    N = vol.node_tree.nodes; N.remove(N["Principled BSDF"])
    pv = N.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = 0.035
    vol.node_tree.links.new(pv.outputs[0], N["Material Output"].inputs["Volume"])
    d = T.box("dust", (-1.0, 0.3, 1.0), (3.6, 2.6, 2.0), vol)
    for i, (x, y) in enumerate(((1.6, 1.4), (1.1, 1.7), (1.5, 0.9))):
        T.try_ph("cardboard_box_01", (x, y, 0.45 * (i == 1)), rz=15 + i * 20, height=0.45)
    rk.camera((2.4, -2.0, 1.5), (-0.6, 0.6, 0.8), lens=28)
    return finish(out, center=(0, 0, 0), extent=5, luma=24)


@shot("P10-23")
def p10_23(out):
    G = T.garage()
    rk.camera((0.0, -3.0, 1.6), (0, 2.6, 1.0), lens=30)
    return finish(out, center=(0, 1, 0), extent=6, luma=14)


@shot("P10-24")
def p10_24(out):
    B = T.banquet(tables=((0, 0),))
    booklet_open((0.1, -0.3, 0.765))
    from sb_p1 import clear_near
    clear_near((0.1, -0.3), 0.45)                 # no plate or glass between the lens and the booklet
    T.candle("bk_candle", (-0.2, -0.05, 0.765), h=0.16)
    rk.point("bk_glow", (-0.2, -0.05, 0.95), 8, (1.0, 0.6, 0.25), 0.02)
    rk.camera((0.42, -0.78, 1.08), (0.05, -0.25, 0.78), lens=45, fstop=4.0)
    return finish(out, center=(0, 0, 0.8), extent=3, luma=22)


@shot("P10-25")
def p10_25(out):
    G = T.garage()
    p, bb = drawer_open(G)
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and "bulb" in o.name:
            o.data.energy = 40
    # the closing image: the bottle in the open drawer, a clean red rim, the garage dark around it (fades in post)
    rk.accent(p, energy=300, size_deg=8, offset=(0.15, 0.3, 0.25))
    rk.spot("last_key", (p[0] - 0.25, p[1] - 0.25, p[2] + 0.35), (p[0], p[1], p[2] + 0.05), 60, (1.0, 0.9, 0.75), 20, 0.5, 0.05)
    rk.camera((p[0] - 0.08, p[1] - 0.36, p[2] + 0.3), (p[0] - 0.01, p[1] + 0.02, p[2] + 0.045), lens=45, fstop=5.6)
    return finish(out, center=p, extent=1.5, luma=18)


if __name__ == "__main__":
    sid, outdir = sys.argv[-2], sys.argv[-1]
    rk.setup(res=(960, 540), spp=16)
    os.makedirs(outdir, exist_ok=True)
    SHOTS[sid](os.path.join(outdir, sid + ".png"))
