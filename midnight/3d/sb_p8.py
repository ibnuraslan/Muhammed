"""Part 8 storyboard key frames (close + outro plate).  SHOT=P8-01 OUT=<dir> blender -b --python sb_p8.py"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import mk, msets as MS, msets2 as M2, props as PR
import sb_p1 as B, sb_p2 as C, sb_p3 as D, sb_p4 as E, sb_p5 as F, sb_p6 as G
from mk import V

B.OUT = os.environ.get("OUT", os.path.join(mk.HERE, "out", "sb", "p8"))
finish = B.finish
MX, Y0 = B.MX, B.Y0
TEX = D.TEX


def q1979():
    S = M2.deposition(); C.off_light(160)
    g = mk.Person("gottlieb_old", sex="m", outfit="suit", years=61, weight=0.4, cloth_tint=(0.45, 0.45, 0.47))
    B.seat_on(g, -0.55, 0.4, 0, lean=12, ignore=("gottlieb_old", "officer"))
    for k, y in enumerate((0.4, 1.2)):   # on the room's real chairs (x=+0.55, y=0.4 / 1.2)
        o = C.official(f"officer{k}", tint=F.TINTS[k + 2], years=40 + k * 5)
        B.seat_on(o, 0.55, y, 180, lean=12, ignore=("gottlieb_old", "officer"))
    mk.fig_lights((0, 0.4, 1.0), key=110, rim=190)
    return S


def s01():
    q1979(); mk.camera((-0.15, -2.5, 1.65), (0.0, 0.4, 0.95), lens=28); finish("P8-01")


def s02():
    S, t = D.desk_base(); D.memo(t, img="memo_typed2.png")
    mk.camera((0.3, -0.42, t + 0.24), (0.05, -0.08, t), lens=45, fstop=3.5); finish("P8-02", "macro")


def s03():
    """White at his desk writing a report by hand under the lamp."""
    S = M2.office("cia"); C.off_light(140)
    t = S["top"]
    w = B.white(); B.seat_on(w, 0.0, 1.62, -90, lean=22, hands=None, ignore=("white",))
    PR.paper_sheet("hw_sheet", (-0.05, 0.92, t + 0.006), 0.216, 0.279, img=os.path.join(TEX, "handwritten.png"), rot=(0, 0, math.pi + 0.15))
    for k in range(3):
        PR.paper_sheet(f"hw_done{k}", (0.32, 0.9, t + 0.006 + k * 0.001), 0.216, 0.279, img=os.path.join(TEX, "handwritten.png"), rot=(0, 0, math.pi - 0.1 + 0.08 * k))
    w.reach("R", V((-0.12, 0.88, t + 0.04))); w.grip("R", 0.85)
    w.reach("L", V((0.12, 0.95, t + 0.03))); w.grip("L", 0.3)
    mk.cyl("fpen_w", (-0.12, 0.85, t + 0.01), (-0.08, 0.95, t + 0.08), 0.005, mk.mat("pen_black", (0.02, 0.02, 0.02), 0.2, coat=0.8))
    mk.fig_lights((0.0, 1.3, 1.0), key=110, rim=180)
    mk.camera((-1.35, -0.2, 1.45), (0.0, 1.15, 0.92), lens=32); finish("P8-03")

def s04():
    S, t = D.desk_base()
    PR.paper_sheet("hw_one", (0.0, -0.06, t + 0.006), 0.216, 0.279, img=os.path.join(TEX, "handwritten.png"), rot=(0, 0, 0.05))
    mk.box("name_field", (-0.072, 0.065, t + 0.0072), (0.065, 0.012, 0.0003), mk.mat("hl", (0.78, 1.0, 0.0), 0.4, emit=(0.78, 1.0, 0.0), estr=1.2), rot=(0, 0, 0.05))
    mk.spot("kiss", (-0.3, -0.5, t + 0.6), (0, -0.05, t), 60, (1.0, 0.88, 0.7), 14)
    mk.camera((-0.02, -0.12, t + 0.16), (-0.06, 0.05, t), lens=50, fstop=4.0); finish("P8-04", "doc")


def s05():
    E.s18.__globals__["finish"] = lambda n, k="cine": B.finish("P8-05", k)
    E.s18()


def markers(fade=False):
    pl = mk.mat("plinth", (0.3, 0.33, 0.37), 0.6)
    mk.box("pl40", (0, 0, 0.1), (2.6, 1.6, 0.2), pl, bevel=0.02)
    random.seed(40)
    objs = []
    for k in range(40):
        r, c = divmod(k, 8)
        x = -1.05 + c * 0.3 + random.uniform(-0.04, 0.04); y = -0.55 + r * 0.27 + random.uniform(-0.04, 0.04)
        m = mk.lathe(f"marker{k}", [(0.0, 0.0), (0.06, 0.0), (0.055, 0.04), (0.035, 0.12), (0.05, 0.16), (0.045, 0.2), (0.0, 0.21)],
                     mk.mat("mk", (0.5, 0.5, 0.5), 0.5), (x, y, 0.2))
        objs.append(m)
    MS.explainerize(hot=objs if not fade else objs[:22])
    C.exp_stage((0.0, -3.0, 2.6), (0.0, 0.0, 0.3), lens=35)


def s06():
    markers(); finish("P8-06", "explainer")


def s07():
    markers(fade=True); finish("P8-07", "explainer")


def s08():
    S, t = D.desk_base()
    PR.ledger("tot_ledger", (0.0, -0.05, t + 0.004), rz=6)
    mk.box("total_line", (0.12, -0.17, t + 0.0128), (0.12, 0.0025, 0.0003), mk.mat("ink", (0.25, 0.24, 0.22), 0.7), rot=(0, 0, math.radians(6)))
    mk.spot("kiss", (-0.3, -0.5, t + 0.6), (0.1, -0.15, t), 60, (1.0, 0.88, 0.7), 14)
    mk.camera((0.24, -0.33, t + 0.12), (0.12, -0.16, t), lens=50, fstop=3.5); finish("P8-08", "doc")


def s09():
    S = q1979(); mk.hide(["officer0"])   # no foreground head
    mk.camera((0.9, 0.05, 1.35), (-0.55, 0.4, 0.95), lens=36, fstop=4.0); finish("P8-09")


def s10():
    S = M2.archive(gaps=True); G.arc_light()
    for o in S["boxes"]:
        for ch in [o] + list(o.children):
            ch.hide_render = True
    b, _ = mk.asset("cardboard_box_01", (1.3, -1.5, 0.613), rz=90, height=0.28)
    mk.spot("survivor", (0.3, -2.3, 2.2), (1.3, -1.5, 0.75), 240, (1.0, 0.85, 0.6), 18)
    mk.camera((-0.2, -3.6, 1.3), (1.3, -1.4, 0.8), lens=32); finish("P8-10")


def s11():
    S, t = D.desk_base(); D.memo(t, img="memo_typed.png")
    mk.cyl("pen_sig", (0.08, -0.2, t + 0.012), (0.2, -0.12, t + 0.012), 0.005, mk.mat("pen_black", (0.02, 0.02, 0.02), 0.2, coat=0.8))
    mk.camera((0.2, -0.3, t + 0.15), (0.08, -0.17, t), lens=50, fstop=3.5); finish("P8-11", "doc")


def s12():
    S = MS.street(); B.light_street()
    mk.camera((0.3, -10.0, 4.5), (0.3, 0.0, 4.6), lens=30); finish("P8-12")


def s13():
    import sb_p2
    sb_p2.s11.__globals__["finish"] = lambda n, k="cine": B.finish("P8-13", k)
    sb_p2.s11()


def s14():
    S = F.meeting(empty=True)
    mk.camera((1.4, -1.2, 1.6), (0.0, 0.6, 0.8), lens=30); finish("P8-14")


def s15():
    S = MS.apartment(obs=False, lamp_on=False)
    mk.area("cold", (3.5, -0.7, 2.0), (0, -0.5, 1.0), 1.4, 320, (0.7, 0.8, 1.0))
    mk.area("amber_fill", (0, -1.0, 5.5), (0, 0, 0), 5, 120, mk.AMBER)
    mk.camera((2.3, -2.4, 1.4), (-0.6, 0.4, 0.9), lens=24); finish("P8-15")


def s16():
    S = MS.apartment()
    w = B.white(); B.seat_on(w, MX - 0.05, Y0 + 0.82, -90, lean=14); w.look(8, 0)
    v = B.visitor(); wo = B.woman()
    B.seat_on(v, -0.65, -1.5, 90, lean=4); B.seat_on(wo, -0.05, -1.5, 90, lean=2)
    mk.area("couple_key", (-0.4, 0.8, 2.4), (-0.4, -1.5, 0.9), 1.5, 220, (1.0, 0.78, 0.5))
    B.light_apt(); B.light_obs(160)
    mk.camera((MX + 0.42, Y0 + 1.2, 2.05), (MX - 0.3, -1.4, 0.85), lens=26, fstop=4.0, focus=3.6); finish("P8-16")


def s17():
    S = MS.apartment()
    B.light_apt(fig=False); B.light_obs(120)
    c = S["recorder"].matrix_world.translation
    mk.spot("rec_key", c + V((-0.6, -0.2, 0.8)), c + V((0, 0, 0.17)), 35, (1.0, 0.8, 0.55), 25)
    mk.camera(c + V((-0.5, -0.1, 0.38)), c + V((0.0, 0.0, 0.16)), lens=45, fstop=5.6); finish("P8-17", "macro")


def s18():
    E.exp_apt(lambda S, g, wo, w: w.objects() + [S["recorder"]] + list(S["recorder"].children_recursive),
              cam=((0.3, -2.0, 8.0), (0.3, 1.4, 0.4)), lens=32)
    finish("P8-18", "explainer")


def s19():
    S = MS.apartment()
    B.light_apt(fig=False, fill=200); B.light_obs(100)
    mk.camera((MX + 0.2, Y0 + 1.25, 1.45), (MX - 0.4, -1.5, 0.75), lens=30, fstop=4.0, focus=3.8); finish("P8-19")


def s20():
    S = MS.apartment()
    B.light_apt(fig=False, fill=110); B.light_obs(60)
    mk.camera((MX + 0.2, Y0 + 1.25, 1.45), (MX - 0.4, -1.5, 0.75), lens=30, fstop=4.0, focus=3.8)
    mk.grade(); mk.render_to_luma(os.path.join(B.OUT, "P8-20.png"), target=13, lo=10, hi=16)   # outro plate: held, darker


SHOTS = {f"P8-{i:02d}": f for i, f in enumerate([s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17,
                                                 s18, s19, s20], 1)}

if __name__ == "__main__":
    mk.setup(res=(960, 540), spp=16)
    SHOTS[os.environ["SHOT"]]()
