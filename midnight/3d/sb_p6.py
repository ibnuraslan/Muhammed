"""Part 6 storyboard key frames.  SHOT=P6-01 OUT=<dir> blender -b --python sb_p6.py"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import mk, msets as MS, msets2 as M2, props as PR
import sb_p1 as B, sb_p2 as C, sb_p3 as D, sb_p4 as E
from mk import V

B.OUT = os.environ.get("OUT", os.path.join(mk.HERE, "out", "sb", "p6"))
finish = B.finish
MX, Y0 = B.MX, B.Y0
TEX = D.TEX


def arc_light():
    mk.area("arc_amb", (0, -6, 3.5), (0, 0, 1.0), 4, 140, mk.AMBER)


def cardboard(loc, rz=0.0, h=0.28):
    r, _ = mk.asset("cardboard_box_01", loc, rz=rz, height=h)
    return r


def s01():
    S = M2.archive(); arc_light()
    mk.camera((0.0, -6.2, 1.6), (0.0, 2.0, 1.1), lens=26)
    finish("P6-01")


def s02():
    S = M2.office("cia"); C.off_light(150)
    t = S["top"]
    cardboard((0.3, 0.9, t), rz=10, h=0.3)
    mk.camera((1.6, -1.6, 1.8), (0.0, 1.0, 0.9), lens=28)
    finish("P6-02")


def s03():
    S = M2.office("cia"); C.off_light(140)
    sh = M2.shredder("shred", (1.4, 1.2, 0), rz=-20)
    for k in range(3):
        f = M2.file_stack(f"feed{k}", (1.4, 1.2, 0.8 + k * 0.004), n=1, rz=-20)
        f.rotation_euler.x = math.radians(80)
        f.location = V((1.4 + 0.01 * k, 1.2, 0.8 + 0.12))
    mk.spot("kiss", (0.6, 0.2, 1.8), (1.4, 1.2, 0.75), 110, (1.0, 0.85, 0.6), 20)
    mk.camera((0.85, 0.55, 1.15), (1.4, 1.2, 0.72), lens=38, fstop=4.0)
    finish("P6-03", "macro")


def s04():
    S = M2.office("cia"); C.off_light(150)
    t = S["top"]
    g = mk.Person("gottlieb73", sex="m", outfit="suit", years=55, weight=0.4, cloth_tint=(0.48, 0.48, 0.5))
    B.seat_on(g, 0.0, 1.62, -90, lean=14, hands=None, ignore=("gottlieb73",))
    g.reach("R", V((-0.22, 0.9, t + 0.13))); g.grip("R", 0.8)
    g.reach("L", V((0.22, 0.95, t + 0.03))); g.grip("L", 0.3)
    f = M2.file_stack("held", (-0.22, 0.86, t + 0.11), n=1, rz=0); f.rotation_euler.x = math.radians(50)
    cardboard((0.5, 0.85, t), rz=-10, h=0.3)
    mk.fig_lights((0.0, 1.3, 1.0), key=110, rim=180)
    mk.camera((1.5, -0.4, 1.5), (0.0, 1.15, 0.95), lens=30)
    finish("P6-04")


def s05():
    S, t = D.desk_base()
    PR.paper_sheet("instr", (0.0, -0.06, t + 0.006), 0.216, 0.279, img=os.path.join(TEX, "memo_typed2.png"), rot=(0, 0, 0.06))
    mk.box("initials", (0.05, -0.17, t + 0.0072), (0.03, 0.008, 0.0003), mk.mat("ink", (0.15, 0.15, 0.25), 0.7), rot=(0, 0, 0.4))
    mk.cyl("pen_down", (0.1, -0.2, t + 0.012), (0.22, -0.13, t + 0.012), 0.005, mk.mat("pen_black", (0.02, 0.02, 0.02), 0.2, coat=0.8))
    mk.spot("kiss", (-0.3, -0.5, t + 0.6), (0.02, -0.1, t), 60, (1.0, 0.88, 0.7), 14)
    mk.camera((0.16, -0.36, t + 0.16), (0.04, -0.14, t), lens=50, fstop=4.0)
    finish("P6-05", "macro")


def s06():
    S = M2.office("cia"); C.off_light(140)
    for o in [o for o in bpy.data.objects if o.name.startswith("fc0")]:
        bpy.data.objects.remove(o, do_unlink=True)
    M2.filing_cabinet("fcopen", (-2.8, 2.15, 0), open_drawer=1)
    for o in bpy.data.objects:
        if o.name.startswith("fcopen_fold1"):
            o.hide_render = True
    b = cardboard((-2.2, 1.6, 0), rz=15, h=0.32)
    for k in range(5):
        f = M2.file_stack(f"inbox{k}", (-2.2, 1.6, 0.18), n=1, rz=15); f.rotation_euler.x = math.radians(85); f.location.y += -0.08 + k * 0.03
    mk.spot("kiss", (-1.4, 0.4, 2.0), (-2.6, 1.7, 0.6), 120, (1.0, 0.85, 0.6), 28)
    mk.camera((-1.3, 0.3, 1.4), (-2.5, 1.75, 0.7), lens=30)
    finish("P6-06")


def s07():
    S = M2.archive(gaps=True); arc_light()
    mk.camera((-0.3, -3.5, 1.3), (1.3, 0.5, 1.0), lens=28)
    finish("P6-07")


def s08():
    S = M2.office("cia"); C.off_light(150)
    t = S["top"]
    inv = C.official("investigator", tint=(0.36, 0.38, 0.42), years=45)
    B.seat_on(inv, 0.0, 1.62, -90, lean=18, ignore=("investigator",))
    cardboard((0.35, 0.9, t), rz=-5, h=0.3)
    mk.fig_lights((0.0, 1.3, 1.0), key=110, rim=180)
    mk.camera((1.4, -0.5, 1.45), (0.1, 1.1, 0.95), lens=30)
    finish("P6-08")


def s09():
    mk.box("burn_ground", (0, 0, -0.03), (6, 6, 0.06), mk.tex_mat("concrete_floor_worn_001", 1.5, tint=(0.45, 0.43, 0.4)))
    root, o = M2.burn_drum("drum", (0, 0, 0))
    mk.area("cold", (-3, -3, 3), (0, 0, 0.6), 2, 40, (0.6, 0.7, 1.0))
    mk.area("drum_rim", (1.2, 1.0, 1.4), (0, 0, 0.6), 1.0, 60, (0.9, 0.6, 0.4))
    mk.camera((0.75, -1.35, 1.05), (0.0, 0.0, 0.92), lens=40, fstop=4.0)
    finish("P6-09", "macro")


def s10():
    S = MS.apartment(obs=False, lamp_on=False)
    sheet = mk.mat("dust_sheet", (0.78, 0.76, 0.72), 0.9)
    for nm in ("sofa", "armchair"):
        g = S[nm]; lo, hi = mk.dims([o for o in g.children_recursive if o.type == 'MESH'])
        c = (lo + hi) / 2; sz = hi - lo
        H = hi.z + 0.04
        ds = mk.box(f"dust_{nm}", (c.x, c.y, H / 2), (sz.x + 0.08, sz.y + 0.08, H), sheet, bevel=min(sz.x, sz.y) * 0.15)
        sub = ds.modifiers.new("sub", "SUBSURF"); sub.levels = 3; sub.render_levels = 3
        tx = bpy.data.textures.new(f"wrinkle_{nm}", "CLOUDS"); tx.noise_scale = 0.3; tx.noise_depth = 1
        dp = ds.modifiers.new("wr", "DISPLACE"); dp.texture = tx; dp.strength = 0.015; dp.mid_level = 0.5
    mk.area("grey_day", (3.5, -0.7, 2.0), (0, -0.5, 1.0), 1.4, 300, (0.75, 0.82, 1.0))
    mk.area("amber_fill", (0, -1.0, 5.5), (0, 0, 0), 5, 120, mk.AMBER)
    mk.camera((2.3, -2.4, 1.4), (-0.6, 0.6, 1.0), lens=24)
    finish("P6-10")


def s11():
    S = MS.street(lit_windows=False); B.light_street()
    mk.camera((-2.0, -8.0, 1.5), (0.8, 0.0, 4.5), lens=26)
    finish("P6-11")


def senate_people(turner=False, n_senators=7):
    S = M2.senate(); E.senate_light()
    if turner:
        t = mk.Person("turner", sex="m", outfit="suit", years=54, weight=0.5, height=0.6, cloth_tint=(0.36, 0.38, 0.45))
        B.seat_on(t, -0.45, 0.05, 90, lean=12, hands=None, ignore=("turner", "sen"))
        t.reach("R", V((-0.18, 0.42, 0.79))); t.grip("R", 0.3); t.reach("L", V((-0.74, 0.42, 0.79))); t.grip("L", 0.3)
        S["turner"] = t
    for k in range(n_senators):
        a = math.radians(-30 + k * 10); x = math.sin(a) * 5.0; yy = 3.9 - 5.0 * (1 - math.cos(a))
        sp = C.official(f"sen{k}", tint=[(0.35, 0.36, 0.4), (0.45, 0.42, 0.38), (0.3, 0.3, 0.32)][k % 3], years=55 + k)
        sp.place((x + math.sin(a) * 0.6, yy + 0.55, 0.35), -90 + math.degrees(a)); sp.stand()
    mk.fig_lights((0, 1.5, 1.4), key=130, rim=260)
    return S


def s12():
    S = senate_people(turner=False)
    for k in range(3):
        cam_t = mk.box(f"press{k}", (-3.0 + k * 0.9, -0.6, 0.75), (0.8, 0.5, 0.04), mk.tex_mat("wood_table_001", 1.5), bevel=0.005)
        mk.asset("Camera_01", (-3.0 + k * 0.9, -0.6, 0.77), rz=90, height=0.08)
    mk.camera((3.6, -4.8, 2.6), (0.0, 1.8, 1.0), lens=22)
    finish("P6-12")


def s13():
    S = M2.archive(); arc_light()
    c = C.official("clerk", tint=(0.6, 0.58, 0.54), years=35)
    c.place((-0.3, -1.05, 0), 160); c.stand(lean=18)
    c.reach("R", V((-0.78, -0.9, 0.78))); c.grip("R", 0.7)
    c.reach("L", V((-0.78, -1.22, 0.78))); c.grip("L", 0.7)
    mk.spot("flashlight", (-0.35, -0.4, 1.9), (-0.85, -1.05, 0.75), 300, (1.0, 0.95, 0.85), 16, blend=0.3)
    mk.fig_lights((0.0, -1.0, 1.0), key=90, rim=180)
    mk.camera((0.35, 1.3, 1.65), (-0.5, -1.05, 1.05), lens=26)
    finish("P6-13")


def open_box(name, loc, w=0.42, d=0.32, h=0.28):
    """Open archive carton: walls + four flaps folded outward, cardboard material from the CC0 box asset."""
    r, ms = mk.asset("cardboard_box_01", (50, 50, 0), height=0.3)
    m = ms[0].active_material
    for o in [r] + list(r.children_recursive):
        bpy.data.objects.remove(o, do_unlink=True)
    x, y, z = loc; t = 0.006
    parts = [mk.box(name + "_base", (x, y, z + t / 2), (w, d, t), m)]
    for sx in (-1, 1):
        parts.append(mk.box(name + f"_wx{sx}", (x + sx * w / 2, y, z + h / 2), (t, d, h), m))
        f = mk.box(name + f"_fx{sx}", (x + sx * (w / 2 + 0.06), y, z + h + 0.02), (0.13, d - 0.01, t), m)
        f.rotation_euler.y = math.radians(-sx * 25)
    for sy in (-1, 1):
        parts.append(mk.box(name + f"_wy{sy}", (x, y + sy * d / 2, z + h / 2), (w, t, h), m))
        f = mk.box(name + f"_fy{sy}", (x, y + sy * (d / 2 + 0.07), z + h + 0.025), (w - 0.01, 0.15, t), m)
        f.rotation_euler.x = math.radians(sy * 25)
    return parts


def s14():
    mk.box("arc_floor2", (0, 0, -0.03), (4, 4, 0.06), mk.tex_mat("concrete_floor_worn_001", 1.5, tint=(0.55, 0.55, 0.52)))
    open_box("finbox", (0, 0, 0))
    for k in range(7):
        f = M2.file_stack(f"fin{k}", (0, -0.11 + k * 0.034, 0.165), n=1, rz=0); f.rotation_euler.x = math.radians(82)
    PR.ledger("fin_ledger", (0.36, -0.2, 0.004), rz=20)
    for k in range(3):
        PR.paper_sheet(f"fin_rcpt{k}", (-0.32 + k * 0.05, -0.36, 0.004 + k * 0.001), 0.18, 0.104, img=os.path.join(TEX, "receipt_blank.png"), rot=(0, 0, 0.2 * k))
    mk.spot("flash", (0.4, -0.9, 1.0), (0, 0, 0.2), 260, (1.0, 0.95, 0.85), 22, blend=0.3)
    mk.area("amb", (0, -2, 3), (0, 0, 0), 2, 40, mk.AMBER)
    mk.camera((0.22, -0.62, 1.0), (0.0, -0.02, 0.14), lens=35, fstop=5.6)
    finish("P6-14", "macro")


def s15():
    S, t = D.desk_base()
    for k in range(5):
        PR.paper_sheet(f"vouch{k}", (-0.12 + k * 0.06, -0.08 + 0.01 * k, t + 0.006 + k * 0.001), 0.18, 0.104,
                       img=os.path.join(TEX, "receipt_blank.png"), rot=(0, 0, -0.4 + k * 0.2))
    mk.spot("kiss", (-0.3, -0.5, t + 0.6), (0.0, -0.06, t), 60, (1.0, 0.88, 0.7), 16)
    mk.camera((0.3, -0.42, t + 0.24), (0.02, -0.05, t), lens=40, fstop=4.0)
    finish("P6-15", "macro")


def s16():
    pl = mk.mat("plinth", (0.3, 0.33, 0.37), 0.6)
    steel = mk.mat("shelf_steel", (0.32, 0.34, 0.33), 0.45, 0.6)
    for z in (0.08, 0.6, 1.12):
        mk.box(f"exsh{z}", (0, 0, z), (2.2, 0.5, 0.025), steel)
    for x in (-1.08, 1.08):
        mk.box(f"expost{x}", (x, 0, 0.6), (0.04, 0.5, 1.2), steel)
    b = cardboard((0.4, 0.0, 0.613), rz=90, h=0.3)
    MS.explainerize(hot=[b] + list(b.children_recursive))
    C.exp_stage((0.0, -3.2, 1.5), (0.0, 0.0, 0.65), lens=35)
    finish("P6-16", "explainer")


def s17():
    S = senate_people(turner=True)
    mk.camera((0.0, -5.5, 1.5), (0.0, 2.0, 1.2), lens=26)
    finish("P6-17")


def s18():
    S = senate_people(turner=True)
    mk.camera((1.4, -0.9, 1.35), (-0.45, 0.2, 1.05), lens=34, fstop=4.0)
    finish("P6-18")


def s19():
    random.seed(11)
    pins = [(random.uniform(30, 47), random.uniform(-122, -72)) for _ in range(40)]
    S = M2.us_map(pins=pins)
    mk.area("key", (-5, -20, 25), (0, 0, 0), 20, 9000, (0.85, 0.9, 1))
    mk.camera((2, -30, 20), (0, 2, 0), lens=32)
    finish("P6-19", "map")


def s20():
    S, t = D.desk_base()
    PR.ledger("names_ledger", (0.0, -0.05, t + 0.004), rz=6)
    mk.box("col_hl", (-0.17, -0.05, t + 0.0125), (0.035, 0.26, 0.0003), mk.mat("hl_red", mk.RED, 0.6), rot=(0, 0, math.radians(6)))
    mk.spot("kiss", (-0.3, -0.5, t + 0.6), (0.0, -0.05, t), 60, (1.0, 0.88, 0.7), 16)
    mk.camera((0.2, -0.38, t + 0.24), (-0.03, -0.05, t), lens=40, fstop=4.0)
    finish("P6-20", "macro")


def s21():
    S = senate_people(turner=True)
    mk.camera((-1.6, 3.4, 2.1), (-0.45, 0.1, 0.9), lens=30)
    finish("P6-21")


def s22():
    S = senate_people(turner=True)
    mk.camera((0.0, -7.0, 3.0), (0.0, 1.8, 1.0), lens=22)
    finish("P6-22")


def s23():
    S = MS.apartment(obs=False)
    B.light_apt(fig=False, fill=220)
    t = S["table_top"]
    for o in bpy.data.objects:
        if o.name.startswith(("coupe_t1", "ashtray_t", "ph_cigarette_case", "ph_vintage_lighter")):
            o.hide_render = True
    mk.camera((-0.4, 0.9, 1.25), (-0.4, -1.5, 0.6), lens=30)
    finish("P6-23")


SHOTS = {f"P6-{i:02d}": f for i, f in enumerate([s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17,
                                                 s18, s19, s20, s21, s22, s23], 1)}

if __name__ == "__main__":
    mk.setup(res=(960, 540), spp=16)
    SHOTS[os.environ["SHOT"]]()
