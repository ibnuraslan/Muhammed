"""Part 3 storyboard key frames.  SHOT=P3-01 OUT=<dir> blender -b --python sb_p3.py"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import mk, msets as MS, msets2 as M2, props as PR
import sb_p1 as B, sb_p2 as C
from mk import V

B.OUT = os.environ.get("OUT", os.path.join(mk.HERE, "out", "sb", "p3"))
finish = B.finish
MX, Y0 = B.MX, B.Y0
TEX = os.path.join(mk.HERE, "data", "tex")


def desk_base():
    S = MS.desk(); mk.area("amber", (0.3, -1.2, 2.6), (0, 0, 0.8), 2, 120, mk.AMBER)
    return S, S["top"]


def bar_light():
    mk.area("bar_amb", (0, -3, 4), (0, 1, 0.5), 5, 160, mk.AMBER)


def plinths3(hot_i=1, cia_back=0.0, envelope_at=None):
    """Explainer chain: CIA office (desk+filing cabinet) -> White's closet (chair+recorder) -> apartment (sofa+mirror)."""
    pl = mk.mat("plinth", (0.3, 0.33, 0.37), 0.6)
    xs = (-2.0 - cia_back, 0.0, 2.0)
    for i, x in enumerate(xs):
        mk.box(f"plinth{i}", (x, 0, 0.1), (1.6, 1.4, 0.2), pl, bevel=0.02)
    d, _ = mk.asset("metal_office_desk", (xs[0], 0.15, 0.2), height=0.5)
    fc = M2.filing_cabinet("ex_fc", (xs[0] + 0.55, 0.4, 0.2)); fc.scale = (0.65, 0.65, 0.65)
    ch, _ = mk.asset("dining_chair_02", (xs[1] - 0.2, 0.0, 0.2), rz=180, height=0.65)
    rec, _ = PR.recorder("ex_rec", (xs[1] + 0.35, 0.1, 0.2), rz=200); rec.scale = (1.6, 1.6, 1.6)
    so, _ = mk.asset("Sofa_01", (xs[2], 0.0, 0.2), rz=0, width=1.2)
    mr, _ = mk.asset("ornate_mirror_01", (xs[2], 0.6, 0.2), height=0.9)
    groups = [[d, fc], [ch, rec], [so, mr]]
    hot = []
    if hot_i is not None:
        for g in groups[hot_i]:
            hot += [g] + list(g.children_recursive)
    if envelope_at is not None:
        e = mk.box("env", (envelope_at, -0.35, 0.95), (0.6, 0.3, 0.06), mk.mat("manila", (0.72, 0.56, 0.32), 0.75), bevel=0.01)
        hot = [e]
    MS.explainerize(hot=hot)
    C.exp_stage((-0.6 - cia_back / 2, -5.2, 4.2), (-cia_back / 2, 0.1, 0.4), lens=28)


def s01():
    L = C.lab_scene(vol=False, researcher=False, gott=True)
    for o in L["S"]["lamp"].children_recursive:
        o.hide_render = True
    mk.camera((2.3, 0.6, 1.7), (-0.4, 1.85, 1.15), lens=28)
    finish("P3-01")


def s02():
    S = M2.bar(); bar_light()
    ppl = []
    for k, (x, tint) in enumerate(((-2.4, (0.42, 0.4, 0.38)), (-0.9, (0.5, 0.46, 0.42)), (0.6, (0.38, 0.4, 0.45)))):
        p = mk.Person(f"patron{k}", sex="m", outfit="suit", hat=True, years=40, weight=0.6, cloth_tint=tint, hat_col=(0.15, 0.13, 0.12))
        z = mk.surface_z(x, 0.45, 1.5, ignore=("patron",))
        mk.sit(p, (x, 0.45, z), 90, lean=16, hands="lap", feet_fwd=0.3)
        ppl.append(p)
    mk.fig_lights((-0.9, 0.6, 1.2), key=90, rim=200)
    mk.camera((2.6, -2.8, 2.6), (-0.7, 1.2, 1.0), lens=24)
    finish("P3-02")


def s03():
    S, t = desk_base()
    PR.fed_badge("badge", (0.0, -0.05, t + 0.006), rz=12)
    mk.spot("badge_kiss", (-0.25, -0.45, t + 0.55), (0, -0.05, t), 160, (1.0, 0.85, 0.6), 8)
    mk.area("badge_spec", (0.05, 0.2, t + 0.25), (0.0, -0.05, t), 0.12, 2.5, (1.0, 0.92, 0.8))
    mk.camera((-0.2, -0.28, t + 0.12), (-0.04, -0.04, t + 0.008), lens=60, fstop=6.0)
    finish("P3-03", "macro")


def s04():
    S = M2.bar(); bar_light()
    w = B.white(hat=True)
    zw = mk.surface_z(-0.9, 0.45, 1.5, ignore=("white", "informant"))
    mk.sit(w, (-0.9, 0.45, zw), 70, lean=22, hands="lap", feet_fwd=0.3); w.look(5, -25)
    inf = mk.Person("informant", sex="m", outfit="suit", years=30, weight=0.35, cloth_tint=(0.55, 0.5, 0.42))
    zi = mk.surface_z(-0.15, 0.45, 1.5, ignore=("white", "informant"))
    mk.sit(inf, (-0.15, 0.45, zi), 110, lean=18, hands="lap", feet_fwd=0.3); inf.look(5, 25)
    mk.fig_lights((-0.5, 0.5, 1.3), key=110, rim=220)
    mk.camera((-2.0, -0.6, 1.55), (-0.45, 0.55, 1.25), lens=32, fstop=4.0)
    finish("P3-04")


def s05():
    S = MS.street(); B.light_street()
    mk.camera((0.2, -4.2, 1.2), (1.9, 0.9, 1.6), lens=30)
    finish("P3-05")


def s06():
    S, t = desk_base()
    PR.paper_sheet("reg_card", (0.05, -0.1, t + 0.006), 0.127, 0.076, img=os.path.join(TEX, "card_blank.png"), rot=(0, 0, 0.15))
    pen = [mk.cyl("fpen_body", (0.08, -0.2, t + 0.012), (0.2, -0.1, t + 0.012), 0.0065, mk.mat("pen_black", (0.02, 0.02, 0.02), 0.2, coat=0.8)),
           mk.cyl("fpen_nib", (0.06, -0.217, t + 0.012), (0.08, -0.2, t + 0.012), 0.004, mk.mat("brass", (0.8, 0.6, 0.3), 0.25, 1.0))]
    mk.spot("card_kiss", (-0.3, -0.5, t + 0.6), (0.05, -0.1, t), 60, (1.0, 0.88, 0.7), 12)
    mk.camera((0.22, -0.36, t + 0.2), (0.06, -0.1, t), lens=50, fstop=4.0)
    finish("P3-06", "macro")


def s07():
    plinths3(hot_i=1); finish("P3-07", "explainer")


def s08():
    S, t = desk_base()
    PR.banknote_bundle("cash", (-0.12, -0.08, t + 0.006), rz=-15, n=2)
    PR.ampoules("amp", (0.15, -0.02, t + 0.006), n=8, rz=8)
    mk.spot("kiss", (-0.3, -0.5, t + 0.6), (0.0, -0.05, t), 60, (1.0, 0.88, 0.7), 16)
    mk.camera((0.32, -0.42, t + 0.2), (0.02, -0.04, t + 0.02), lens=45, fstop=5.6)
    finish("P3-08", "macro")


def s09():
    S = MS.apartment()
    w = B.white(); B.seat_on(w, MX - 0.05, Y0 + 0.82, -90, lean=22, hands=None)
    rc = S["recorder"].matrix_world.translation
    w.reach("L", rc + V((-0.08, -0.02, 0.22)), out=0.6, back=0.3); w.grip("L", 0.5)
    w.reach("R", rc + V((0.08, 0.0, 0.22)), out=0.6, back=0.3); w.grip("R", 0.5)
    w.look(25, -40)
    B.light_apt(); B.light_obs(150)
    mk.spot("rec_kiss", rc + V((-0.6, -0.4, 0.9)), rc + V((0, 0, 0.17)), 40, (1.0, 0.8, 0.55), 25)
    mk.camera((MX + 0.82, Y0 + 0.12, 1.5), rc + V((-0.35, 0.2, 0.2)), lens=22)
    finish("P3-09")


def s10():
    S = M2.deposition(); C.off_light(150)
    g = mk.Person("gottlieb_old", sex="m", outfit="suit", years=60, weight=0.4, cloth_tint=(0.45, 0.45, 0.47))
    B.seat_on(g, -0.55, 1.2, 0, lean=10, ignore=("gottlieb_old",))
    mk.fig_lights((-0.5, 1.2, 1.0), key=100, rim=180)
    mk.camera((2.2, -1.9, 1.9), (-0.2, 0.9, 0.85), lens=28)
    finish("P3-10")


def s11():
    plinths3(hot_i=0, cia_back=1.4); finish("P3-11", "explainer")


def s12():
    """The visitor on the sofa and, across the room, the ordinary-looking mirror (no foreground figure)."""
    S = MS.apartment(obs=False)
    v = B.visitor(); B.seat_on(v, -0.65, -1.5, 90, lean=4)
    B.light_apt(key_target=(-0.6, -1.4, 1.0))
    mk.camera((1.7, -2.4, 1.55), (-0.45, 0.1, 1.1), lens=24, fstop=5.6)
    finish("P3-12")


def s13():
    S = M2.office("cia"); C.off_light(140)
    for o in [o for o in bpy.data.objects if o.name.startswith("fc0")]:
        bpy.data.objects.remove(o, do_unlink=True)
    M2.filing_cabinet("fcopen", (-2.8, 2.15, 0), open_drawer=2)
    mk.spot("fc_kiss", (-1.6, 0.6, 2.2), (-2.8, 1.6, 0.9), 120, (1.0, 0.85, 0.6), 25)
    mk.camera((-1.3, 0.4, 1.5), (-2.8, 1.75, 0.95), lens=32)
    finish("P3-13")


def s14():
    S = M2.office("cia"); C.off_light(140)
    for o in [o for o in bpy.data.objects if o.name.startswith("fc0")]:
        bpy.data.objects.remove(o, do_unlink=True)
    M2.filing_cabinet("fcopen", (-2.8, 2.15, 0), open_drawer=2)
    f = M2.file_stack("sp42", (-2.8, 1.45, 1.04), n=1, rz=5, red_bar=True)
    f.rotation_euler.x = math.radians(-60)
    mk.spot("fc_kiss", (-2.2, 0.8, 1.9), (-2.8, 1.45, 1.0), 90, (1.0, 0.85, 0.6), 18)
    mk.camera((-2.45, 0.95, 1.35), (-2.8, 1.5, 1.02), lens=40, fstop=4.0)
    finish("P3-14", "macro")


def memo(t, loc=(0.05, -0.1), rz=0.12, img="memo_typed.png"):
    return PR.paper_sheet("memo", (loc[0], loc[1], t + 0.006), 0.216, 0.279, img=os.path.join(TEX, img), rot=(0, 0, rz), curl=0.004)


def s15():
    S, t = desk_base()
    memo(t)
    mk.camera((0.3, -0.42, t + 0.24), (0.05, -0.08, t), lens=45, fstop=3.5)
    finish("P3-15", "macro")


def s16():
    S = MS.apartment(obs=False)
    t = S["console_top"]
    g = V((MX - 0.32, MS.WALL_Y - 0.5, t))
    PR.tumbler("dose_glass", g, fill=0.5); PR.dropper_bottle("dbottle", g + V((-0.12, 0.06, 0)))
    B.light_apt(fig=False)
    mk.spot("kiss", g + V((-0.5, -0.6, 0.6)), g, 50, (1.0, 0.85, 0.6), 14)
    mk.camera(g + V((0.3, -0.35, 0.1)), g + V((-0.05, 0.02, 0.06)), lens=50, fstop=4.0)
    finish("P3-16", "macro")


def s17():
    S = MS.apartment(obs=False)
    v = B.visitor(); wo = B.woman()
    B.seat_on(v, -0.65, -1.5, 90, lean=4); B.seat_on(wo, -0.05, -1.5, 90, lean=2)
    B.light_apt(key_target=(-0.4, -1.4, 1.0))
    mk.camera((-0.35, -3.0, 1.35), (MX - 0.2, MS.WALL_Y, 1.3), lens=26)
    finish("P3-17")


def s18():
    S = MS.apartment(obs=False)
    t = S["console_top"]
    w = B.woman(); w.place((MX - 0.1, MS.WALL_Y - 0.82, 0), 90); w.stand(weight="L", lean=8)
    w.reach("R", V((MX + 0.08, MS.WALL_Y - 0.45, t + 0.08)), out=0.6, back=0.3); w.grip("R", 0.6)
    w.reach("L", V((MX - 0.28, MS.WALL_Y - 0.45, t + 0.08)), out=0.6, back=0.3); w.grip("L", 0.6)
    PR.tumbler("t_a", (MX + 0.08, MS.WALL_Y - 0.42, t), fill=0.45); PR.tumbler("t_b", (MX - 0.28, MS.WALL_Y - 0.42, t), fill=0.45)
    B.light_apt(key_target=(MX, MS.WALL_Y - 0.6, 1.2))
    mk.camera((MX + 1.1, MS.WALL_Y - 2.4, 1.6), (MX - 0.05, MS.WALL_Y - 0.6, 1.15), lens=34)
    finish("P3-18")


def s19():
    """Hand only: a woman's hand takes a small envelope of cash from the bar counter."""
    S = M2.bar(); bar_light()
    t = S["counter_top"]
    w = B.woman(); w.place((-0.42, 0.62, 0), 90); w.stand(weight="L", lean=10)
    env_c = V((-0.27, 1.02, t))
    w.reach("R", env_c + V((0.0, -0.06, 0.035)), out=0.5, back=0.25); w.grip("R", 0.55)
    mk.box("pay_env", env_c + V((0, 0, 0.004)), (0.2, 0.1, 0.007), mk.mat("manila", (0.72, 0.56, 0.32), 0.75), rot=(0, 0, 0.25), bevel=0.002)
    PR.banknote_bundle("pay_notes", env_c + V((0.03, 0.04, 0.009)), rz=20, n=1)
    PR.tumbler("bar_glass19", (-0.62, 1.08, t), fill=0.4)
    mk.spot("env_kiss", env_c + V((0.5, -0.6, 0.7)), env_c, 40, (1.0, 0.85, 0.6), 16)
    mk.camera((0.55, 0.72, t + 0.16), env_c + V((-0.05, 0.0, 0.03)), lens=45, fstop=4.0)
    finish("P3-19")


def s20():
    """A CIA accountant at a ledger desk under the lamp."""
    S = M2.office("cia"); C.off_light(150)
    t = S["top"]
    a = C.official("accountant", tint=(0.52, 0.5, 0.46), years=52, weight=0.55)
    B.seat_on(a, 0.0, 1.62, -90, lean=20, hands=None, ignore=("accountant",))
    PR.ledger("acct_ledger", (0.0, 0.93, t + 0.004), rz=180)
    a.reach("R", V((-0.17, 0.98, t + 0.03))); a.grip("R", 0.8)
    a.reach("L", V((0.2, 1.0, t + 0.025))); a.grip("L", 0.3)
    mk.cyl("acct_pen", (-0.17, 0.95, t + 0.02), (-0.1, 0.86, t + 0.012), 0.0045, mk.mat("pen_black", (0.02, 0.02, 0.02), 0.2, coat=0.8))
    memo(t, loc=(0.32, 0.86), rz=-0.2, img="memo_typed2.png")
    mk.fig_lights((0.0, 1.3, 1.0), key=110, rim=180)
    mk.camera((1.35, -0.35, 1.5), (0.0, 1.15, 0.92), lens=32)
    finish("P3-20")


def s21():
    S, t = desk_base()
    memo(t, loc=(0.0, -0.08), rz=0.05, img="memo_typed2.png")
    mk.cyl("red_pencil", (0.04, -0.12, t + 0.012), (0.17, -0.05, t + 0.012), 0.004, mk.mat("red_pencil", mk.RED, 0.5))
    mk.box("underline", (-0.01, -0.105, t + 0.0072), (0.1, 0.0018, 0.0002), mk.mat("red_line", mk.RED, 0.6), rot=(0, 0, 0.05))
    mk.camera((0.06, -0.24, t + 0.11), (0.0, -0.1, t), lens=55, fstop=3.0)
    finish("P3-21", "doc")


def s22():
    S, t = desk_base()
    for k in range(4):
        PR.paper_sheet(f"rcpt{k}", (0.02, -0.08, t + 0.006 + k * 0.001), 0.18, 0.104, img=os.path.join(TEX, "receipt_blank.png"), rot=(0, 0, 0.1))
    mk.box("rcpt_board", (0.02, -0.08, t + 0.003), (0.19, 0.11, 0.004), mk.mat("cardboard", (0.4, 0.33, 0.25), 0.8), rot=(0, 0, 0.1))
    mk.camera((0.18, -0.3, t + 0.16), (0.02, -0.08, t), lens=50, fstop=4.0)
    finish("P3-22", "doc")


def s23():
    """White in the closet counting cash on the side table (recorder moved aside), the lit room beyond the glass."""
    S = MS.apartment()
    tt = S["obs_table_top"]
    for o in [S["recorder"]] + list(S["recorder"].children_recursive) + [S["headphones"]] + list(S["headphones"].children_recursive) \
            + [S["clipboard"]] + list(S["clipboard"].children_recursive):
        o.hide_render = True
    w = B.white(); B.seat_on(w, MX - 0.05, Y0 + 0.82, -90, lean=24); w.look(28, 30)
    notes = V((MX + 0.5, Y0 + 0.6, tt))
    for k in range(3):
        PR.banknote_bundle(f"count_pile{k}", notes + V((0.0 + 0.07 * k, -0.12 + 0.12 * k, 0.0)), rz=10 - 12 * k, n=1)
    w.reach("L", notes + V((-0.04, 0.0, 0.05)), out=0.6, back=0.2); w.grip("L", 0.6)
    w.reach("R", V((MX + 0.1, Y0 + 0.45, tt + 0.1)), out=0.6, back=0.25); w.grip("R", 0.6)
    B.light_apt(fig=False); B.light_obs(150)
    mk.spot("cash_lamp", notes + V((0.2, 0.5, 0.9)), notes, 50, (1.0, 0.85, 0.6), 35, blend=0.4)
    mk.camera((MX - 0.55, Y0 + 1.25, 1.65), (MX + 0.45, Y0 + 0.5, tt), lens=28)
    finish("P3-23")

def s24():
    plinths3(hot_i=None, envelope_at=0.8); finish("P3-24", "explainer")


def s25():
    S, t = desk_base()
    PR.paper_sheet("form", (0.0, -0.08, t + 0.006), 0.216, 0.279, img=os.path.join(TEX, "memo_typed2.png"), rot=(0, 0, 0.08))
    PR.rubber_stamp("stamp", (0.03, -0.05, t + 0.007), rz=15, down=True)
    mk.spot("kiss", (-0.3, -0.5, t + 0.6), (0, -0.06, t), 60, (1.0, 0.88, 0.7), 14)
    mk.camera((0.2, -0.32, t + 0.14), (0.04, -0.06, t + 0.03), lens=50, fstop=4.0)
    finish("P3-25", "macro")


def s26():
    S = M2.office("cia"); C.off_light(150)
    t = S["top"]
    g = C.gottlieb(); B.seat_on(g, 0.0, 1.62, -90, lean=22, hands=None, ignore=("gottlieb",))
    PR.paper_sheet("memo_sign", (0.0, 0.82, t + 0.006), 0.216, 0.279, img=os.path.join(TEX, "memo_typed.png"), rot=(0, 0, math.pi + 0.08))
    g.reach("R", V((-0.05, 0.75, t + 0.05)), out=0.6, back=0.3); g.grip("R", 0.85)
    g.reach("L", V((0.18, 0.88, t + 0.03)), out=0.6, back=0.3); g.grip("L", 0.3)
    mk.cyl("sign_pen", (-0.05, 0.73, t + 0.008), (-0.08, 0.8, t + 0.12), 0.004, mk.mat("pen_black", (0.02, 0.02, 0.02), 0.2, coat=0.8))
    g.look(35, 0)
    mk.fig_lights((0.0, 1.3, 1.0), key=110, rim=180)
    mk.camera((1.35, -0.4, 1.55), (0.0, 1.05, 0.9), lens=30)
    finish("P3-26")


def s27():
    S = M2.office("cia"); C.off_light(150)
    for k in range(4):
        M2.file_stack(f"ledgers{k}", (-1.7 + (k % 2) * 0.3, 1.55 + (k // 2) * 0.32, 0.76), n=5 + k, rz=k * 7)
    mk.spot("kiss", (-0.6, 0.4, 2.0), (-1.6, 1.7, 0.8), 110, (1.0, 0.85, 0.6), 30)
    mk.camera((-0.3, 0.2, 1.45), (-1.7, 1.9, 0.85), lens=30)
    finish("P3-27")


def bank_window():
    """A 1950s bank teller's window: panelled wall, marble counter, brass grille with a pass-through slot."""
    panel = mk.tex_mat("wooden_panels", 1.4, tint=(0.6, 0.45, 0.32)); brass = mk.mat("brass", (0.8, 0.6, 0.3), 0.25, 1.0)
    marble = mk.mat("bank_marble", (0.78, 0.76, 0.72), 0.15, coat=0.6)
    mk.box("bank_floor", (0, 0, -0.03), (6, 6, 0.06), mk.tex_mat("floor_tiles_06", 1.6, tint=(0.6, 0.58, 0.55)))
    mk.box("bank_front", (0, 0.5, 0.52), (3.0, 0.3, 1.04), panel)
    mk.box("bank_counter", (0, 0.45, 1.06), (3.1, 0.45, 0.04), marble, bevel=0.01)
    mk.box("bank_back", (0, 2.2, 1.6), (6.0, 0.2, 3.2), mk.tex_mat("painted_plaster_wall", 1.5, tint=(0.6, 0.55, 0.48)))
    for k in range(-1, 2):
        x0 = k * 0.95
        mk.box(f"grille_fr{k}_t", (x0, 0.6, 1.95), (0.9, 0.03, 0.04), brass, bevel=0.005)
        mk.box(f"grille_fr{k}_b", (x0, 0.6, 1.24), (0.9, 0.03, 0.03), brass, bevel=0.005)
        for side in (-1, 1):
            mk.box(f"grille_fr{k}_s{side}", (x0 + side * 0.45, 0.6, 1.5), (0.04, 0.04, 0.95), brass, bevel=0.005)
        for i in range(13):
            xb = x0 - 0.42 + i * 0.07
            mk.cyl(f"grille_bar{k}_{i}", (xb, 0.6, 1.25), (xb, 0.6, 1.94), 0.0045, brass, verts=12)
    mk.box("teller_slot_sill", (0, 0.55, 1.09), (0.4, 0.12, 0.01), brass, bevel=0.003)
    t = C.official("teller", tint=(0.5, 0.48, 0.44), years=40); t.place((0.05, 1.1, 0), -90); t.stand()
    mk.area("bank_ceiling", (0, 0.2, 3.0), (0, 0.5, 1.0), 2.5, 220, (1.0, 0.88, 0.7))
    mk.area("bank_amb", (0, -2.5, 2.5), (0, 0.5, 1.0), 3, 80, mk.AMBER)
    return 1.08


def s28():
    """Bank teller's window: cash withdrawal slips and a stack of notes pushed under the grille."""
    t = bank_window()
    for k in range(3):
        PR.paper_sheet(f"wd_slip{k}", (-0.22 + k * 0.07, 0.38 - k * 0.02, t + 0.001 + k * 0.001), 0.18, 0.09,
                       img=os.path.join(TEX, "receipt_blank.png"), rot=(0, 0, -0.15 + 0.12 * k))
    PR.banknote_bundle("wd_cash", (0.12, 0.47, t + 0.003), rz=8, n=2)
    mk.spot("slip_kiss", (-0.4, -0.5, 1.9), (0, 0.42, t), 120, (1.0, 0.88, 0.7), 22)
    mk.camera((0.35, -0.55, 1.42), (0.0, 0.5, 1.2), lens=32, fstop=4.0)
    finish("P3-28")


def s29():
    S, t = desk_base()
    PR.paper_sheet("rcpt_one", (0.0, -0.08, t + 0.006), 0.18, 0.104, img=os.path.join(TEX, "receipt_blank.png"), rot=(0, 0, 0.05))
    mk.cyl("pen_up", (0.06, -0.06, t + 0.05), (0.16, 0.02, t + 0.16), 0.006, mk.mat("pen_black", (0.02, 0.02, 0.02), 0.2, coat=0.8))
    mk.spot("kiss", (-0.2, -0.4, t + 0.5), (0.0, -0.08, t), 60, (1.0, 0.88, 0.7), 12)
    mk.camera((0.2, -0.32, t + 0.17), (0.03, -0.07, t), lens=50, fstop=4.0)
    finish("P3-29", "doc")


SHOTS = {f"P3-{i:02d}": f for i, f in enumerate([s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17,
                                                 s18, s19, s20, s21, s22, s23, s24, s25, s26, s27, s28, s29], 1)}

if __name__ == "__main__":
    mk.setup(res=(960, 540), spp=16)
    SHOTS[os.environ["SHOT"]]()
