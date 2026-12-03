"""Part 2 storyboard key frames (960x540, 16 spp).  SHOT=P2-01 OUT=<dir> blender -b --python sb_p2.py"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import mk, msets as MS, msets2 as M2, props as PR
import sb_p1 as B
from mk import V

B.OUT = os.environ.get("OUT", os.path.join(mk.HERE, "out", "sb", "p2"))
finish = B.finish
MX, Y0 = B.MX, B.Y0


# ------------------------------------------------------------------------------------------------ cast
def gottlieb():
    """Sidney Gottlieb: slight, ~35 in the early 1950s, dark suit (shirt-sleeve feel via a lighter tint)."""
    return mk.Person("gottlieb", sex="m", outfit="suit", years=36, weight=0.35, muscle=0.4, height=0.55,
                     cloth_tint=(0.5, 0.5, 0.48))


def official(name, tint=(0.4, 0.42, 0.46), years=52, weight=0.6):
    return mk.Person(name, sex="m", outfit="suit", years=years, weight=weight, muscle=0.45, height=0.5,
                     cloth_tint=tint)


def volunteer():
    return mk.Person("volunteer", sex="m", outfit="suit", years=26, weight=0.45, muscle=0.55, height=0.55,
                     cloth_tint=(0.7, 0.66, 0.6))


def lab_light():
    mk.area("lab_amb", (0, -2.5, 4.5), (0, 0.8, 0), 5, 260, (1.0, 0.88, 0.7))
    mk.area("lab_win", (-3.0, -1.5, 2.2), (0, 0.8, 0.9), 1.5, 90, (0.75, 0.82, 1.0))


def off_light(fill=180):
    mk.area("off_amb", (0, -2.5, 4.5), (0, 0.8, 0), 5, fill, mk.AMBER)


def exp_stage(cam_loc, cam_tgt, lens=40):
    mk.area("top", (0, 0, 9), (0, 0, 0), 8, 1600, (1, 1, 1))
    mk.camera(cam_loc, cam_tgt, lens=lens)


# ------------------------------------------------------------------------------------------------ shots
def s01():
    S = M2.office("cia"); off_light(150)
    mk.camera((2.6, -2.2, 2.6), (-0.3, 1.1, 0.7), lens=24)
    finish("P2-01")


def s02():
    S = M2.interro()
    mk.area("int_amb", (0, -2.5, 4), (0, 0.3, 0), 4, 50, mk.AMBER)
    mk.camera((0.9, -1.9, 1.35), (0.0, 0.25, 0.8), lens=32)
    finish("P2-02")


def s03():
    S = MS.desk(); t = S["top"]
    mk.area("amber", (0.3, -1.2, 2.6), (0, 0, 0.8), 2, 120, mk.AMBER)
    PR.ampoules("amp", (0.0, -0.05, t + 0.006), n=8, rz=-8)
    mk.spot("amp_kiss", (-0.4, -0.5, t + 0.5), (0, 0, t), 50, (1.0, 0.85, 0.65), 18)
    mk.camera((0.34, -0.34, t + 0.14), (0.0, -0.04, t + 0.04), lens=55, fstop=5.6)
    finish("P2-03", "macro")


def s04():
    """Explainer: three plinths - interrogation (chair + lamp), disable (ampoules), discredit (newspaper + file)."""
    plinth = mk.mat("plinth", (0.3, 0.33, 0.37), 0.6)
    for i, x in enumerate((-1.2, 0.0, 1.2)):
        mk.box(f"plinth{i}", (x, 0, 0.15), (0.9, 0.9, 0.3), plinth, bevel=0.02)
    ch, _ = mk.asset("dining_chair_02", (-1.2, 0.05, 0.3), rz=20, height=0.55)
    lp, _ = mk.asset("hanging_industrial_lamp", (-1.2, 0.05, 0.95), height=0.5)
    amp = PR.ampoules("amp", (0.0, 0.0, 0.3), n=6); amp.scale = (3, 3, 3)
    news = PR.paper_sheet("news", (1.15, 0.05, 0.31), 0.38, 0.52, rot=(0, 0, 0.3), col=(0.8, 0.78, 0.7))
    f = M2.file_stack("disc_file", (1.3, -0.1, 0.3), n=2, rz=-15)
    hot = [news] + [f] + list(f.children_recursive)
    MS.explainerize(hot=hot)
    exp_stage((0.0, -3.6, 4.2), (0.0, 0.0, 0.25), lens=35)
    finish("P2-04", "explainer")


def hold_clipboard(p, xy, heading):
    """Stand at xy facing `heading` (deg) holding a clipboard in front of the chest with the left hand, pencil in the right."""
    p.place((xy[0], xy[1], 0), heading); p.stand(weight="L"); p.look(22, 0)
    h = math.radians(heading); fw = V((math.cos(h), math.sin(h), 0)); lf = V((-math.sin(h), math.cos(h), 0))
    base = V((xy[0], xy[1], 0)) + fw * 0.3
    hl = base + lf * 0.08 + V((0, 0, 1.08)); hr = base - lf * 0.06 + V((0, 0, 1.12))
    p.reach("L", hl, out=0.5, back=0.25); p.grip("L", 0.6)
    p.reach("R", hr, out=0.5, back=0.25); p.grip("R", 0.8)
    cb, _ = mk.asset("clipboard", (0, 0, 0), height=0.03)
    cb.location = base + V((0, 0, 1.1)); cb.rotation_euler = (math.radians(-55), 0, h + math.radians(90))
    mk.cyl("pencil_" + p.name, hr, hr + fw * 0.03 + V((0, 0, 0.1)), 0.004, mk.mat("pencil", (0.85, 0.65, 0.1), 0.5))
    return cb


def lab_scene(vol=True, researcher=True, gott=False):
    S = M2.lab(); lab_light()
    out = {"S": S}
    if vol:
        v = volunteer(); B.seat_on(v, 0.9, 0.22, 20 + 180 - 180 + 110, lean=4, ignore=("volunteer", "researcher", "gottlieb"))
        out["v"] = v
    if researcher:
        r = official("researcher", tint=(0.75, 0.74, 0.7), years=45, weight=0.5)
        hold_clipboard(r, (1.75, 0.95), 215)
        out["r"] = r
    if gott:
        g = gottlieb(); g.place((-0.4, 1.55, 0), 90); g.stand(weight="R", lean=12)
        g.reach("R", V((-0.25, 1.95, 1.02)), out=0.6, back=0.3); g.grip("R", 0.6)
        g.reach("L", V((-0.65, 1.95, 1.0)), out=0.6, back=0.3); g.grip("L", 0.4)
        g.look(25, 0)
        out["g"] = g
    mk.fig_lights((1.0, 0.1, 1.0), key_from=(-1.6, -2.2, 2.0), rim_from=(1.4, 2.0, 1.8), key=90, rim=140)
    return out


def s05():
    L = lab_scene()
    mk.camera((3.2, -2.3, 1.75), (0.95, 0.1, 0.85), lens=30)
    finish("P2-05")


def s06():
    S = M2.lab(); lab_light()
    t = S["vol_table_top"]
    mk.spot("cup_kiss", (1.1, -0.2, t + 0.6), (1.55, 0.35, t), 60, (1.0, 0.9, 0.75), 18)
    mk.camera((1.25, -0.05, t + 0.22), (1.56, 0.36, t + 0.03), lens=45, fstop=4.0)
    finish("P2-06", "macro")


def s07():
    S = MS.apartment(obs=False)
    v = B.visitor(); B.seat_on(v, -0.65, -1.5, 90, lean=4, hands="lap")
    import poses as PP
    v.reach("R", V((-0.48, -1.2, 0.74)), out=0.6, back=0.4, hand_dir=(0.0, -1.0, -0.2)); v.grip("R", 0.5)
    palm = v.M @ PP.palm_point(v.h, "R")
    PR.tumbler("held", palm + V((0.0, -0.02, -0.045)), fill=0.4)
    B.light_apt(key_target=(-0.65, -1.4, 1.0))
    mk.camera((1.3, -0.1, 1.45), (-0.6, -1.4, 0.85), lens=30)
    finish("P2-07")


def s08():
    """Explainer split: left plinth = lab chair + volunteer + researcher; right plinth = sofa + visitor + mirror."""
    plinth = mk.mat("plinth", (0.3, 0.33, 0.37), 0.6)
    mk.box("pl_l", (-1.3, 0, 0.1), (2.0, 2.0, 0.2), plinth, bevel=0.02); mk.box("pl_r", (1.3, 0, 0.1), (2.0, 2.0, 0.2), plinth, bevel=0.02)
    mk.asset("GreenChair_01", (-1.4, 0.0, 0.2), rz=200, height=1.0)
    v = volunteer(); B.seat_on(v, -1.42, 0.02, -70, lean=4, ignore=("volunteer", "researcher", "visitor"))
    r = official("researcher", tint=(0.75, 0.74, 0.7)); r.place((-0.8, -0.4, 0.2), 150); r.stand()
    mk.asset("Sofa_01", (1.3, 0.2, 0.2), rz=180, width=1.6)
    vi = B.visitor(); B.seat_on(vi, 1.0, 0.25, 90, lean=4, ignore=("volunteer", "researcher", "visitor"))
    mr, _ = mk.asset("ornate_mirror_01", (1.3, 0.95, 0.2), height=1.2)
    mk.commit()
    MS.explainerize(hot=[mr] + list(mr.children_recursive))
    exp_stage((0.0, -4.6, 4.6), (0.0, 0.1, 0.5), lens=32)
    finish("P2-08", "explainer")


def s09():
    L = lab_scene(vol=True, researcher=True)
    mk.camera((1.15, -1.9, 1.6), (1.72, 0.95, 1.2), lens=35, fstop=4.0)
    finish("P2-09")


def officials_scene(n=2):
    S = M2.office("cia"); off_light(150)
    a = official("off_a", tint=(0.38, 0.4, 0.45)); B.seat_on(a, 0.55, -0.05, 90 + 20, lean=10, ignore=("off_",))
    b = official("off_b", tint=(0.5, 0.46, 0.42), years=58, weight=0.75); B.seat_on(b, 0.0, 1.65, -90, lean=14, ignore=("off_",))
    t = S["top"]
    b.reach("R", V((-0.1, 0.85, t + 0.06)), out=0.6, back=0.3); b.grip("R", 0.5)
    mk.fig_lights((0.3, 0.8, 1.0), key=110, rim=160)
    return S


def s10():
    S = officials_scene()
    mk.camera((-1.6, -0.9, 0.9), (0.2, 1.0, 1.0), lens=28)
    finish("P2-10")


def s11():
    S = MS.apartment(obs=False)
    t = S["console_top"]; gx, gy = MX - 0.32, MS.WALL_Y - 0.5
    import poses as PP
    w = B.woman(); w.place((gx + 0.12, gy - 0.42, 0), 90); w.stand(lean=8)
    w.reach("R", V((gx, gy, t + 0.28)), out=0.75, back=0.35, hand_dir=(0.0, -0.6, -1.0))
    for f in (4, 5):
        for k in (1, 2, 3):
            w.h.rot(f"finger{f}-{k}.R", (1, 0, 0), 55)
    for f in (2, 3):
        for k, a in ((1, 35), (2, 40), (3, 25)):
            w.h.rot(f"finger{f}-{k}.R", (1, 0, 0), a)
    palm = w.M @ PP.palm_point(w.h, "R")
    grip_pt = palm.lerp(w.M @ w.h.bone_tail("finger3-3.R"), 0.45)
    tip = V((grip_pt.x, grip_pt.y, t + 0.105))
    PR.pipette("dropper", tip); g = V((tip.x, tip.y, t)); PR.tumbler("dosed", g, fill=0.5)
    B.light_apt(fig=True, key_target=tuple(palm))
    mk.spot("drop_kiss", tip + V((-0.6, -0.6, 0.5)), tip, 40, (1.0, 0.9, 0.75), 12)
    mk.camera(g + V((-0.4, -0.32, 0.12)), g + V((0, 0, 0.1)), lens=55, fstop=5.6)
    finish("P2-11", "macro")


def s12():
    S = MS.desk(); t = S["top"]
    mk.area("amber", (0.3, -1.2, 2.6), (0, 0, 0.8), 2, 120, mk.AMBER)
    PR.paper_sheet("consent", (0.15, -0.22, t + 0.006), 0.216, 0.279, rot=(0, 0, 0.12), col=(0.86, 0.84, 0.78))
    for k in range(6):
        mk.box(f"cf_line{k}", (0.15, -0.14 - k * 0.025, t + 0.0075), (0.15, 0.003, 0.0003), mk.mat("ink", (0.25, 0.24, 0.22), 0.7), rot=(0, 0, 0.12))
    mk.box("cf_sig", (0.17, -0.31, t + 0.0075), (0.12, 0.002, 0.0003), mk.mat("ink", (0.25, 0.24, 0.22), 0.7), rot=(0, 0, 0.12))
    mk.spot("form_kiss", (-0.2, -0.6, t + 0.6), (0.15, -0.2, t), 60, (1.0, 0.88, 0.7), 14)
    mk.camera((0.48, -0.52, t + 0.28), (0.15, -0.22, t), lens=45, fstop=4.0)
    finish("P2-12", "macro")


def s13():
    L = lab_scene(vol=False, researcher=False, gott=True)
    mk.hide(["ph_hanging_industrial_lamp"])
    for o in L["S"]["lamp"].children_recursive:
        o.hide_render = True
    mk.camera((1.3, -0.4, 1.75), (-0.4, 1.7, 1.15), lens=30)
    finish("P2-13")


def s14():
    S = MS.desk(); t = S["top"]
    mk.area("amber", (0.3, -1.2, 2.6), (0, 0, 0.8), 2, 120, mk.AMBER)
    M2.file_stack("mk_file", (0.0, -0.05, t + 0.004), n=1, rz=-10, red_bar=True)
    M2.file_stack("mk_file2", (0.25, 0.1, t + 0.004), n=3, rz=12)
    mk.spot("file_kiss", (-0.3, -0.5, t + 0.6), (0, -0.05, t), 60, (1.0, 0.88, 0.7), 14)
    mk.camera((0.42, -0.55, t + 0.38), (0.08, 0.0, t), lens=40, fstop=5.6)
    finish("P2-14", "macro")


def s15():
    S = M2.office("director"); off_light(160)
    d = official("dulles", tint=(0.42, 0.42, 0.44), years=60, weight=0.6)
    t = S["top"]
    B.seat_on(d, 0.0, 1.6, -90, lean=18, ignore=("dulles",))
    d.reach("R", V((0.12, 0.8, t + 0.06)), out=0.6, back=0.3); d.grip("R", 0.8)
    PR.paper_sheet("auth", (0.08, 0.78, t + 0.006), 0.216, 0.279, rot=(0, 0, 0.1), col=(0.86, 0.84, 0.78))
    mk.cyl("pen", (0.12, 0.8, t + 0.01), (0.16, 0.86, t + 0.1), 0.004, mk.mat("pen_black", (0.02, 0.02, 0.02), 0.2, coat=0.8))
    mk.fig_lights((0.0, 1.4, 1.0), key=100, rim=180)
    mk.camera((1.9, -1.3, 1.7), (0.0, 1.2, 0.95), lens=28)
    finish("P2-15")


def s16():
    S = M2.lab(); lab_light()
    t = S["bench_top"]
    mk.spot("glass_kiss", (-0.2, 0.9, t + 0.8), (0.3, 1.95, t), 90, (1.0, 0.9, 0.75), 30)
    mk.camera((1.4, 1.1, t + 0.3), (-0.4, 2.05, t + 0.12), lens=40, fstop=4.0)
    finish("P2-16", "macro")


def s17():
    pins = [(42.36, -71.06), (40.73, -73.99), (39.95, -75.16), (38.9, -77.03), (41.88, -87.63), (39.1, -84.5), (35.99, -78.9),
            (33.75, -84.39), (37.8, -122.41), (34.05, -118.24), (42.28, -83.74), (40.44, -79.99), (44.97, -93.26), (29.95, -90.07)]
    S = M2.us_map(pins=pins)
    mk.area("key", (-5, -20, 25), (0, 0, 0), 20, 9000, (0.85, 0.9, 1))
    mk.camera((2, -30, 20), (0, 2, 0), lens=32)
    finish("P2-17", "map")


def s18():
    S = M2.office("cia"); off_light(120)
    r = S["radio"]; c = r.matrix_world.translation
    PR.paper_sheet("newspaper", (c.x + 0.4, c.y - 0.1, 1.335), 0.36, 0.5, rot=(0, 0, 0.4), col=(0.76, 0.74, 0.66))
    mk.spot("radio_kiss", c + V((0.8, -1.0, 0.9)), c + V((0, 0, 0.2)), 60, (1.0, 0.8, 0.55), 20)
    mk.camera(c + V((0.75, -0.9, 0.35)), c + V((0.1, 0, 0.2)), lens=40, fstop=4.0)
    finish("P2-18")


def s19():
    S = M2.world_map()
    mk.area("key", (-5, -20, 25), (0, 0, 0), 20, 9000, (0.85, 0.9, 1))
    mk.camera((9.0, -8.0, 9.0), (8.0, 4.6, 0), lens=35)
    finish("P2-19", "map")


def s20():
    S = M2.interro()
    mk.area("int_amb", (0, -2.5, 4), (0, 0.3, 0), 4, 40, mk.AMBER)
    p = official("prisoner", tint=(0.55, 0.52, 0.48), years=38, weight=0.4)
    B.seat_on(p, 0.0, 1.08, -90, lean=14, hands="lap", ignore=("prisoner", "int_a", "int_b"))
    a = official("int_a", tint=(0.3, 0.32, 0.35)); a.place((-1.0, 0.75, 0), 15); a.stand()
    b = official("int_b", tint=(0.4, 0.38, 0.36)); b.place((1.0, 0.55, 0), 165); b.stand(weight="R")
    mk.fig_lights((0, 0.6, 1.1), key=60, rim=200)
    mk.camera((1.7, -2.6, 1.75), (-0.05, 0.7, 0.9), lens=26)
    finish("P2-20")


def s21():
    S = officials_scene()
    t = S["top"]
    PR.paper_sheet("report", (0.0, 0.8, t + 0.006), 0.216, 0.279, rot=(0, 0, 0.1), col=(0.86, 0.84, 0.78))
    mk.camera((1.3, 0.1, 1.5), (0.0, 1.2, 0.95), lens=32)
    finish("P2-21")


def s22():
    """Macro: a pipette fills a row of fresh ampoules on the lab bench under the lamp (making their own supply)."""
    S = M2.lab(); lab_light()
    t = S["bench_top"]
    c = V((0.9, 1.85, t))
    PR.ampoules("new_amp", c, n=8, rz=0)
    PR.ampoules("new_amp2", c + V((0.0, 0.11, 0.0)), n=8, rz=0)
    PR.pipette("fill", c + V((0.015, 0.0, 0.11)))
    M2.flask("stock", c + V((-0.32, 0.05, 0.0)), "beaker", fill=0.6, liq=(0.92, 0.92, 0.88))
    mk.spot("amp_kiss", c + V((-0.4, -0.6, 0.7)), c + V((0, 0, 0.05)), 70, (1.0, 0.9, 0.75), 16)
    mk.camera(c + V((0.25, -0.38, 0.17)), c + V((0.0, 0.04, 0.06)), lens=50, fstop=5.6)
    finish("P2-22", "macro")


def s23():
    S = M2.lab(); lab_light()
    t = S["bench_top"]
    slide = mk.box("slide", (0.6, 1.75, t + 0.002), (0.075, 0.025, 0.002), mk.glass("slide_g", (0.95, 0.97, 0.95), 0.01))
    PR.pipette("lsd_drop", (0.6, 1.75, t + 0.045))
    mk.spot("slide_side", (0.2, 1.75, t + 0.08), (0.6, 1.75, t + 0.02), 140, (1.0, 0.92, 0.8), 14, blend=0.3)
    mk.spot("slide_kiss", (0.9, 1.5, t + 0.5), (0.6, 1.75, t), 25, (0.85, 0.9, 1.0), 12)
    mk.area("slide_bg", (0.6, 2.05, t + 0.15), (0.6, 1.75, t), 0.5, 60, (0.8, 0.85, 0.95))
    mk.sphere("drop_puddle", (0.605, 1.75, t + 0.0032), 0.004, mk.liquid("puddle_lq", (0.95, 0.95, 0.9)), scale=(1, 1, 0.25))
    mk.camera((0.71, 1.6, t + 0.075), (0.6, 1.75, t + 0.022), lens=60, fstop=8.0)
    finish("P2-23", "doc")


def s24():
    S = MS.apartment(obs=False)
    B.light_apt(fig=False, fill=380)
    mk.camera((2.5, -2.4, 1.3), (-0.6, 0.2, 1.0), lens=16, fstop=1.4, focus=0.8)
    finish("P2-24")


def s25():
    S = MS.apartment(obs=False)
    B.light_apt(fig=False)
    c = S["clock"].matrix_world.translation
    mk.spot("clock_kiss", c + V((0.5, -0.8, 0.6)), c + V((0, 0, 0.1)), 40, (1.0, 0.85, 0.6), 18)
    mk.camera(c + V((0.12, -0.42, 0.12)), c + V((0, 0, 0.09)), lens=50, fstop=4.0)
    finish("P2-25", "macro")


def s26():
    S = MS.apartment(obs=False)
    v = B.visitor(); B.seat_on(v, -0.4, -1.5, 90, lean=6)
    B.light_apt(key_target=(-0.4, -1.4, 1.0))
    mk.camera((-0.4, 1.4, 1.2), (-0.4, -1.5, 0.95), lens=24)
    finish("P2-26")


def s27():
    S = MS.apartment(obs=False)
    v = B.visitor(); v.place((-0.5, -1.0, 0), 80); v.stand(weight="R", lean=-6)
    hdg = math.radians(80); fw = V((math.cos(hdg), math.sin(hdg), 0)); lf = V((-math.sin(hdg), math.cos(hdg), 0))
    base = V((-0.5, -1.0, 0))
    v.reach("R", base + fw * 0.32 - lf * 0.22 + V((0, 0, 1.25)), out=0.8, back=0.2, hand_dir=(0, -0.3, 1)); v.grip("R", 0.15)
    v.reach("L", base + fw * 0.3 + lf * 0.24 + V((0, 0, 1.2)), out=0.8, back=0.2, hand_dir=(0, -0.3, 1)); v.grip("L", 0.15)
    v.look(-10, 25)
    t = S["table_top"]
    g = PR.tumbler("tipping", (-0.2, -0.45, t + 0.04), fill=0.3)
    for o in g:
        o.rotation_euler = (math.radians(55), 0, math.radians(30))
    B.light_apt(key_target=(-0.5, -1.0, 1.1))
    mk.camera((1.4, 0.5, 1.0), (-0.45, -0.95, 1.05), lens=30)
    finish("P2-27")


def s28():
    S = MS.street(); B.light_street()
    mk.area("dawn", (0, -20, 3), (0, 0, 5), 20, 600, (0.55, 0.65, 0.85))
    mk.camera((0.5, -6.5, 2.2), (2.0, -0.4, 4.6), lens=35)
    finish("P2-28")


def explainer_three(kind):
    plinth = mk.mat("plinth", (0.3, 0.33, 0.37), 0.6)
    for i, x in enumerate((-1.2, 0.0, 1.2)):
        mk.box(f"plinth{i}", (x, 0, 0.1), (1.0, 1.0, 0.2), plinth, bevel=0.02)
    hot = []
    if kind == "person":
        for i, (x, wgt, yrs) in enumerate(((-1.2, 0.3, 24), (0.0, 0.9, 55), (1.2, 0.5, 35))):
            mk.asset("GreenChair_01", (x, 0.1, 0.2), rz=20, height=0.9)
            p = mk.Person(f"p{i}", sex="m", outfit="suit", years=yrs, weight=wgt)
            B.seat_on(p, x, 0.08, -70, lean=4, ignore=("p0", "p1", "p2"))
            if i == 1:
                hot = p.objects()
        mk.commit()
    elif kind == "dose":
        for i, x in enumerate((-1.2, 0.0, 1.2)):
            a = mk.lathe(f"big_amp{i}", [(0.0, 0.0), (0.06, 0.0), (0.065, 0.03), (0.065, 0.4), (0.025, 0.5), (0.02, 0.58), (0.03, 0.63), (0.025, 0.75), (0.0, 0.77)],
                         mk.mat("amp_c", (0.5, 0.55, 0.6), 0.3), (x, 0, 0.2))
            lq = mk.lathe(f"big_lq{i}", [(0.0, 0.03), (0.058, 0.03), (0.058, 0.03 + 0.1 * (i + 1)), (0.0, 0.03 + 0.1 * (i + 1))], mk.mat("amp_l", (0.6, 0.65, 0.7), 0.3), (x, 0, 0.2))
            a["keep_glass"] = True
            if i == 2:
                hot = [lq]
    else:  # setting
        for o in [o for o in bpy.data.objects if o.name.startswith("plinth")]:
            bpy.data.objects.remove(o, do_unlink=True)
        mk.box("plinthL", (-1.0, 0, 0.1), (1.7, 1.4, 0.2), plinth, bevel=0.02); mk.box("plinthR", (1.0, 0, 0.1), (1.7, 1.4, 0.2), plinth, bevel=0.02)
        mk.asset("GreenChair_01", (-1.2, 0.0, 0.2), rz=20, height=0.9)
        tb, _ = mk.asset("side_table_01", (-0.55, 0.15, 0.2), height=0.55)
        mk.asset("vintage_microscope", (-0.55, 0.15, 0.75), height=0.3)
        so, _ = mk.asset("Sofa_01", (1.0, 0.15, 0.2), rz=0, width=1.4)
        lmp = PR.table_lamp("set_lamp", (1.6, 0.45, 0.2), on=False)
        hot = [so] + list(so.children_recursive)
    MS.explainerize(hot=hot)
    for o in bpy.data.objects:
        if o.get("keep_glass"):
            o.data.materials.clear(); o.data.materials.append(mk.glass("exp_glass", (0.95, 0.97, 1.0), 0.05))
    exp_stage((0.0, -3.4, 3.4), (0.0, 0.1, 0.4), lens=35)


def s29():
    explainer_three("person"); finish("P2-29", "explainer")


def s30():
    """Cinematic macro: an ampoule held up to the lab lamp between finger and thumb (hand and ampoule only)."""
    S = M2.lab(); lab_light()
    r = official("researcher", tint=(0.75, 0.74, 0.7), years=45, weight=0.5)
    r.place((0.2, 0.6, 0), 90); r.stand(weight="L"); r.look(-25, 0)
    hp = V((0.26, 0.98, 1.62))
    r.reach("R", hp, out=0.5, back=0.2); r.grip("R", 0.55)
    gl = mk.glass("amp30_g", (0.95, 0.95, 0.92), 0.01)
    prof = [(0.0, 0.0), (0.006, 0.0), (0.0065, 0.003), (0.0065, 0.04), (0.0025, 0.05), (0.002, 0.058), (0.003, 0.063), (0.0025, 0.075), (0.0, 0.077)]
    r.commit()
    pb = r.h.arm.pose.bones; mw = r.h.arm.matrix_world
    tips = [mw @ pb[n].tail for n in ("finger1-3.R", "finger2-3.R") if n in pb]
    print("FINGER BONES", [b.name for b in pb if "finger" in b.name][:6], tips)
    ap = (tips[0] + tips[1]) / 2 - V((0, 0, 0.012)) if len(tips) == 2 else hp + V((0.0, 0.13, 0.015))
    a = mk.lathe("amp30", prof, gl, ap)
    l = mk.lathe("amp30_l", [(0.0, 0.003), (0.0058, 0.003), (0.0058, 0.026), (0.0, 0.026)], mk.liquid("amp30_lq", (0.95, 0.93, 0.85)), ap)
    mk.sphere("lamp_bulb", hp + V((-1.3, 0.2, 0.35)), 0.07, mk.emission("bulb_em", (1.0, 0.85, 0.6), 25.0))
    mk.point("lamp_glow", hp + V((-0.5, 0.15, 0.25)), 40, (1.0, 0.88, 0.7), radius=0.08)
    mk.sphere("lamp_bulb2", ap + V((-1.4, 0.1, 0.5)), 0.07, mk.emission("bulb_em", (1.0, 0.85, 0.6), 25.0))
    mk.camera(ap + V((0.42, -0.04, -0.07)), ap + V((0.0, 0.0, 0.03)), lens=85, fstop=5.6)
    finish("P2-30", "macro")


def s31():
    explainer_three("setting"); finish("P2-31", "explainer")


def s32():
    L = lab_scene(vol=True, researcher=True)
    mk.camera((2.6, -1.7, 1.5), (1.1, 0.1, 0.95), lens=34)
    finish("P2-32")


def s33():
    S = MS.apartment(obs=False)
    v = B.visitor(); v.place((2.55, -0.7, 0), 0); v.stand(weight="R"); v.look(5, 0)
    for o in bpy.data.objects:
        if o.name.startswith("apt_window_neon"):
            o.visible_camera = True
    B.light_apt(key_target=(2.5, -0.7, 1.2))
    mk.camera((0.4, -2.2, 1.55), (2.6, -0.6, 1.35), lens=30)
    finish("P2-33")


def s34():
    S = MS.apartment()
    w = B.white(); B.seat_on(w, MX - 0.05, Y0 + 0.82, -90, lean=18); w.look(10, 0)
    v = B.visitor(); B.seat_on(v, -0.65, -1.5, 90, lean=4)
    B.light_apt(); B.light_obs(150)
    mk.camera((MX + 0.5, Y0 + 1.3, 1.45), (MX - 0.2, -1.4, 0.85), lens=30, fstop=4.0, focus=3.6)
    finish("P2-34")


SHOTS = {f"P2-{i:02d}": f for i, f in enumerate([s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17,
                                                 s18, s19, s20, s21, s22, s23, s24, s25, s26, s27, s28, s29, s30, s31, s32, s33, s34], 1)}

if __name__ == "__main__":
    mk.setup(res=(960, 540), spp=16)
    SHOTS[os.environ["SHOT"]]()
