"""Part 7 storyboard key frames (Wayne Ritchie). Non-violent throughout.  SHOT=P7-01 OUT=<dir> blender -b --python sb_p7.py"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import mk, msets as MS, msets2 as M2, props as PR
import sb_p1 as B, sb_p2 as C, sb_p3 as D, sb_p4 as E, sb_p5 as F
from mk import V

B.OUT = os.environ.get("OUT", os.path.join(mk.HERE, "out", "sb", "p7"))
finish = B.finish
MX, Y0 = B.MX, B.Y0
TEX = D.TEX


def ritchie(years=31):
    return mk.Person("ritchie", sex="m", outfit="suit", years=years, weight=0.45, muscle=0.6, height=0.65, cloth_tint=(0.3, 0.32, 0.36))


def court_light(period="2005"):
    col = (0.85, 0.9, 1.0) if period == "2005" else (1.0, 0.8, 0.55)
    mk.area("court_top", (0, 1.0, 6), (0, 1.0, 0), 6, 700, col)
    mk.area("court_side", (-4, -3, 3), (0, 2, 1), 2, 220, col)


def party(colleagues=True):
    S = M2.office("meeting"); C.off_light(170)
    M2._party_dressing.__globals__  # same module
    # garlands + tree in the office
    cols = [(0.7, 0.08, 0.06), (0.1, 0.4, 0.15), (0.85, 0.7, 0.25)]
    for g in range(3):
        pts = [V((-2.8 + 5.6 * i / 20, 2.45, 2.5 - 0.22 * math.sin(math.pi * ((i / 20 * 3) % 1)) - 0.05 * g)) for i in range(21)]
        PR.cable(f"garland{g}", pts, r=0.018, m=mk.mat(f"garland_m{g}", cols[g], 0.6))
    mk.asset("fir_sapling_medium", (2.4, 2.0, 0), height=1.8)
    for k in range(14):
        a = k * 2.4; r = 0.32 - k * 0.018; z = 0.55 + k * 0.08
        mk.sphere(f"bauble{k}", (2.4 + math.cos(a) * r, 2.0 + math.sin(a) * r, z), 0.035, mk.mat(f"bauble_m{k % 3}", cols[k % 3], 0.15, 0.8))
    mk.point("tree_glow", (2.4, 1.8, 1.0), 25, (1.0, 0.75, 0.4), radius=0.3)
    t = S["top"]
    bowl = mk.lathe("punch_bowl", [(0.0, 0.0), (0.08, 0.0), (0.06, 0.04), (0.18, 0.12), (0.2, 0.18), (0.19, 0.18), (0.0, 0.06)], mk.glass("bowl_g", (0.92, 0.95, 0.95), 0.02), (0.0, 0.9, t))
    mk.lathe("punch", [(0.0, 0.07), (0.17, 0.13), (0.0, 0.13)], mk.liquid("punch_l", (0.85, 0.2, 0.15)), (0.0, 0.9, t))
    for k in range(8):
        a = k * 0.8
        mk.lathe(f"pcup{k}", [(0.0, 0.0), (0.025, 0.0), (0.032, 0.07), (0.03, 0.07), (0.023, 0.003), (0.0, 0.003)], mk.mat("cup_paper", (0.88, 0.86, 0.8), 0.7), (0.32 * math.cos(a), 0.9 + 0.32 * math.sin(a), t))
    if colleagues:
        for k, (x, y, h) in enumerate(((-1.3, -0.3, 60), (1.3, -0.2, 120), (-1.5, 1.6, -30), (1.4, 1.5, 210))):
            p = C.official(f"col{k}", tint=F.TINTS[k], years=35 + k * 6) if k != 2 else mk.Person("col2", sex="f", outfit="dress", years=30, hair="bob01",
                                                                                                        hair_tint=(0.3, 0.2, 0.1), colors=((0.1, 0.25, 0.18), (0.12, 0.12, 0.15)), blouse_tex=None)
            p.place((x, y, 0), h); p.stand(weight="L" if k % 2 else "R")
            hdg = math.radians(h); fw = V((math.cos(hdg), math.sin(hdg), 0)); lf = V((-math.sin(hdg), math.cos(hdg), 0))
            hand = V((x, y, 0)) + fw * 0.25 - lf * 0.15 + V((0, 0, 1.08))
            p.reach("R", hand, out=0.5, back=0.3); p.grip("R", 0.8)
            mk.lathe(f"cup_in_hand{k}", [(0.0, 0.0), (0.025, 0.0), (0.032, 0.07), (0.0, 0.07)], mk.mat("cup_paper", (0.88, 0.86, 0.8), 0.7), hand + V((0, 0, -0.03)))
        mk.fig_lights((0, 0.5, 1.2), key=120, rim=200)
    return S


def s01():
    S = M2.court("2005"); court_light()
    mk.camera((0.0, -4.5, 1.6), (0.0, 2.5, 1.2), lens=26)
    finish("P7-01")


def s02():
    S = M2.office("cia"); C.off_light(150)
    r = ritchie(); r.place((1.5, 1.9, 0), 90); r.stand(weight="R"); r.look(5, 20)
    mk.fig_lights((1.5, 1.9, 1.2), key=120, rim=200)
    mk.camera((-0.4, -0.6, 1.55), (1.4, 1.9, 1.25), lens=32)
    finish("P7-02")


def s03():
    S, t = D.desk_base()
    PR.star_badge("mbadge", (0.0, -0.05, t + 0.006), rz=-10)
    mk.spot("badge_kiss", (-0.25, -0.45, t + 0.55), (-0.05, -0.05, t), 160, (1.0, 0.85, 0.6), 8)
    mk.area("badge_spec", (0.05, 0.2, t + 0.25), (0.0, -0.05, t), 0.12, 2.5, (1.0, 0.92, 0.8))
    mk.camera((-0.02, -0.3, t + 0.15), (-0.03, -0.04, t + 0.008), lens=60, fstop=6.0)
    finish("P7-03", "macro")


def s04():
    party()
    r = ritchie(); r.place((0.6, -0.6, 0), 100); r.stand(weight="L")
    mk.camera((2.6, -2.4, 1.9), (0.0, 0.7, 1.0), lens=24)
    finish("P7-04")


def s05():
    party()
    mk.hide(["col2"])   # keep the colleague out of the foreground
    r = ritchie(); r.place((-1.75, 1.75, 0), 60); r.stand(weight="R"); r.look(-6, -25)
    fw, lf, base = V((0.5, 0.866, 0)), V((-0.866, 0.5, 0)), V((-1.75, 1.75, 0.8))
    # one hand at his temple, the other hanging at his side in front of the thigh (never behind the body)
    r.reach("R", V((-1.75, 1.75, 0)) - lf * 0.13 + fw * 0.06 + V((0, 0, 1.6)), out=0.9, back=-0.2); r.grip("R", 0.4)
    r.reach("L", base + lf * 0.2 + fw * 0.1, out=0.8, back=-0.1); r.grip("L", 0.3)
    mk.fig_lights((-1.75, 1.75, 1.3), key=160, rim=260)
    mk.camera((-0.1, -0.2, 1.6), (-1.75, 1.75, 1.15), lens=28, fstop=2.8, roll=12)
    finish("P7-05")


def s06():
    S = M2.office("cia"); C.off_light(140)
    t = S["top"]
    steel = mk.mat("drawer_steel", (0.32, 0.34, 0.3), 0.38, 0.65, coat=0.2)
    for o in bpy.data.objects:   # clear chairs out of the low angle on the drawer
        if "chair" in o.name.lower():
            o.hide_render = True
    dx, dy, dz = 0.55, 0.3, t - 0.13
    mk.box("drawer_bottom", (dx, dy, dz), (0.42, 0.45, 0.01), steel)
    for sx in (-1, 1):
        mk.box(f"drawer_side{sx}", (dx + sx * 0.21, dy, dz + 0.05), (0.01, 0.45, 0.1), steel)
    mk.box("drawer_front", (dx, dy - 0.23, dz + 0.05), (0.44, 0.015, 0.12), steel, bevel=0.004)
    for k, (ox, rz) in enumerate(((-0.08, 10), (0.08, -25))):
        r, _ = mk.asset("service_pistol", (dx + ox, dy + 0.02, dz + 0.006), rz=rz, height=0.13,
                        keep=[f"service_pistol_pistol_{'ab'[k]}", f"service_pistol_slide_{'ab'[k]}", f"service_pistol_hammer_{'ab'[k]}", f"service_pistol_trigger_{'ab'[k]}"])
        r.rotation_euler.x = math.radians(90)
        r.location.z = dz + 0.02
    mk.spot("drawer_kiss", (dx - 0.3, dy - 0.7, t + 0.6), (dx, dy, dz), 90, (1.0, 0.85, 0.6), 14)
    mk.camera((dx + 0.1, dy - 0.48, t + 0.18), (dx, dy, dz + 0.02), lens=40, fstop=4.0)
    finish("P7-06", "macro")


def s07():
    S = M2.bar(); D.bar_light()
    mk.camera((2.8, -2.6, 1.9), (-0.6, 1.4, 1.0), lens=24)
    finish("P7-07")


def s08():
    S = M2.bar(); D.bar_light()
    for o in list(bpy.data.objects):
        if o.name.startswith("ph_bar_chair_round_01"):
            if abs(o.location.x - 0.6) < 0.1:
                o.location = V((0.75, 0.0, 0.24)); o.rotation_euler = (math.radians(90), 0, math.radians(30))
    hat = mk.Person("hatonly", sex="m", hat=True, hat_col=(0.14, 0.12, 0.11))
    h = hat.hat; mw = h.matrix_world.copy(); h.parent = None; h.modifiers.clear(); h.matrix_world = mw
    lo, hi = mk.dims([h]); h.location += V((0.1, -0.3, 0.003)) - V(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    mk.STATE["figs"].remove(hat)
    for o in hat.h.parts + [hat.h.arm]:
        if o is not h:
            bpy.data.objects.remove(o, do_unlink=True)
    mk.spot("floor_kiss", (0.5, -1.4, 2.2), (0.4, -0.1, 0), 160, (1.0, 0.8, 0.55), 22)
    mk.camera((-0.6, -1.4, 0.35), (0.45, -0.15, 0.15), lens=32, fstop=4.0)
    finish("P7-08")


def s09():
    S = M2.court("1957"); court_light("1957")
    mk.camera((2.8, -3.2, 2.0), (-0.4, 1.8, 0.9), lens=26)
    finish("P7-09")


def s10():
    S = M2.home_kitchen()
    mk.area("amb", (0, -2, 3), (0, 0.5, 0.7), 3, 80, (1.0, 0.9, 0.75))
    mk.camera((1.5, 1.25, 1.45), (0.0, 0.45, 0.8), lens=32)
    finish("P7-10")


def s11():
    S = M2.home_kitchen()
    t = S["top"]
    mk.area("amb", (0, -2, 3), (0, 0.5, 0.7), 3, 80, (1.0, 0.9, 0.75))
    mk.camera((0.22, 0.78, t + 0.3), (0.02, 0.36, t), lens=40, fstop=4.0)
    finish("P7-11", "doc")


def s12():
    S = MS.apartment(obs=False, lamp_on=False)
    mk.area("cold", (3.5, -0.7, 2.0), (0, -0.5, 1.0), 1.4, 300, (0.7, 0.8, 1.0))
    mk.area("amber_fill", (0, -1.0, 5.5), (0, 0, 0), 5, 120, mk.AMBER)
    mk.camera((MX + 1.0, MS.WALL_Y - 2.2, 1.55), (MX, MS.WALL_Y, 1.6), lens=32)
    finish("P7-12")


def s13():
    party(colleagues=False)
    mk.spot("bowl_kiss", (0.6, -0.4, 2.0), (0.0, 0.9, 0.8), 120, (1.0, 0.8, 0.55), 18)
    mk.camera((0.55, 0.15, 1.15), (0.0, 0.9, 0.82), lens=38, fstop=3.5)
    finish("P7-13")


def plinth_pair(left, right, gap=True):
    pl = mk.mat("plinth", (0.3, 0.33, 0.37), 0.6)
    mk.box("plL", (-1.4, 0, 0.1), (1.4, 1.2, 0.2), pl, bevel=0.02); mk.box("plR", (1.4, 0, 0.1), (1.4, 1.2, 0.2), pl, bevel=0.02)
    hot = left() + right()
    if gap:
        for k in range(5):
            mk.box(f"dash{k}", (-0.6 + k * 0.3, 0, 0.12), (0.14, 0.03, 0.02), mk.mat("dash", (0.5, 0.52, 0.56), 0.5))
    return hot


def s14():
    def L():
        b = mk.lathe("punch_bowl_x", [(0.0, 0.0), (0.08, 0.0), (0.06, 0.04), (0.18, 0.12), (0.2, 0.18), (0.0, 0.06)], mk.mat("c", (0.5, 0.5, 0.5), 0.5), (-1.4, 0, 0.2))
        b.scale = (1.8, 1.8, 1.8); return []
    def R():
        r, _ = mk.asset("bar_chair_round_01", (1.4, 0, 0.2), height=0.6); return []
    plinth_pair(L, R)
    MS.explainerize(hot=[o for o in bpy.data.objects if o.name.startswith("dash")])
    C.exp_stage((0.0, -3.8, 2.6), (0.0, 0.0, 0.35), lens=32)
    finish("P7-14", "explainer")


def s15():
    S = M2.court("2005"); court_light()
    M2.file_stack("pl_files", (-1.6, 0.75, 0.76), n=4, rz=6)
    mk.camera((-3.4, -1.8, 1.6), (-1.0, 1.6, 0.9), lens=28)
    finish("P7-15")


def diary(t):
    PR.ledger("diary", (0.0, -0.05, t + 0.004), rz=4, img=os.path.join(TEX, "handwritten.png"))
    mk.box("ribbon", (0.02, -0.05, t + 0.013), (0.006, 0.36, 0.0006), mk.mat("ribbon_red", mk.RED, 0.5))


def s16():
    S, t = D.desk_base(); diary(t)
    mk.spot("kiss", (-0.3, -0.5, t + 0.6), (0.0, -0.05, t), 60, (1.0, 0.88, 0.7), 16)
    mk.camera((0.25, -0.42, t + 0.26), (0.0, -0.05, t), lens=40, fstop=4.0)
    finish("P7-16", "doc")


def s17():
    S, t = D.desk_base(); diary(t)
    top = mk.dims([o for o in bpy.data.objects if o.name.startswith("diary") and o.type == 'MESH'])[1].z
    mk.box("entry_glow", (0.1, -0.02, top + 0.0004), (0.16, 0.012, 0.0003), mk.mat("hl", (0.78, 1.0, 0.0), 0.4, emit=(0.78, 1.0, 0.0), estr=4.0), rot=(0, 0, math.radians(4)))
    mk.spot("kiss", (-0.3, -0.5, t + 0.6), (0.1, -0.02, t), 60, (1.0, 0.88, 0.7), 14)
    mk.camera((0.18, -0.2, t + 0.12), (0.09, -0.02, t), lens=55, fstop=3.5)
    finish("P7-17", "doc")


def s18():
    def L():
        PR.ledger("diary_x", (-1.4, 0, 0.21), rz=0); return []
    def R():
        g = PR.tumbler("glass_x", (1.4, 0, 0.2), fill=0.4, s=3.0); return []
    plinth_pair(L, R)
    MS.explainerize(hot=[])
    C.exp_stage((0.0, -3.8, 2.6), (0.0, 0.0, 0.35), lens=32)
    finish("P7-18", "explainer")


def s19():
    S = M2.court("2005"); court_light()
    mk.camera((0.6, 1.4, 0.9), (0.0, 3.0, 1.55), lens=26)
    finish("P7-19")


def s20():
    S = M2.court("2005"); court_light()
    M2.file_stack("brief", (1.6, 0.6, 0.76), n=1, rz=-8)
    mk.spot("kiss", (2.2, -0.2, 1.8), (1.6, 0.6, 0.76), 90, (1.0, 0.95, 0.9), 16)
    mk.camera((1.95, 0.25, 0.98), (1.6, 0.6, 0.77), lens=40, fstop=4.0)
    finish("P7-20", "doc")


def s21():
    S = M2.court("2005"); court_light()
    mk.camera((0.4, 0.2, 1.4), (2.2, 2.6, 1.0), lens=34)
    finish("P7-21")


def s22():
    mk.box("pl_scale", (0, 0, 0.1), (1.6, 1.2, 0.2), mk.mat("plinth", (0.3, 0.33, 0.37), 0.6), bevel=0.02)
    sc = PR.balance_scale("scale", (0, 0, 0.2), s=2.0)
    dz = 0.27 * math.sin(math.radians(12))
    for o in sc.children:   # 'not proven': the lighter (right) pan rises, the beam tilts with it
        n = o.name
        if n.startswith("scale_beam"):
            o.rotation_euler.y = math.radians(-12)
        elif n.startswith(("scale_ch1", "scale_pan1", "scale_w1")):
            o.location.z += dz
            if n.startswith("scale_w1") and not n.startswith("scale_w11"):
                o.hide_render = True
        elif n.startswith(("scale_ch-1", "scale_pan-1", "scale_w-1")):
            o.location.z -= dz
    MS.explainerize(hot=[sc] + list(sc.children_recursive))
    C.exp_stage((0.0, -3.0, 2.0), (0.0, 0.0, 0.85), lens=40)
    finish("P7-22", "explainer")


def s23():
    S = M2.court("2005"); court_light()
    M2.file_stack("closed_files", (-1.6, 0.75, 0.76), n=3, rz=0)
    for o in bpy.data.objects:
        if o.name.startswith("ph_dining_chair_02") and abs(o.location.x + 1.15) < 0.1:
            o.location.y -= 0.35; o.rotation_euler.z += 0.4
    mk.camera((-0.2, -1.4, 1.5), (-1.4, 0.6, 0.8), lens=32)
    finish("P7-23")


def s24():
    S = MS.street(); B.light_street()
    mk.camera((-1.0, -9.5, 2.5), (0.6, 0.0, 4.2), lens=26)
    finish("P7-24")


def s25():
    S = M2.archive(); F.D.__dict__  # noqa
    mk.area("arc_amb", (0, -6, 3.5), (0, 0, 1.0), 4, 100, mk.AMBER)
    mk.camera((0.0, -6.2, 1.2), (0.0, 4.0, 1.2), lens=35)
    finish("P7-25")


SHOTS = {f"P7-{i:02d}": f for i, f in enumerate([s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17,
                                                 s18, s19, s20, s21, s22, s23, s24, s25], 1)}

if __name__ == "__main__":
    mk.setup(res=(960, 540), spp=16)
    SHOTS[os.environ["SHOT"]]()
