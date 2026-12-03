"""Part 4 storyboard key frames.  SHOT=P4-01 OUT=<dir> blender -b --python sb_p4.py"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import mk, msets as MS, msets2 as M2, props as PR
import sb_p1 as B, sb_p2 as C, sb_p3 as D
from mk import V

B.OUT = os.environ.get("OUT", os.path.join(mk.HERE, "out", "sb", "p4"))
finish = B.finish
MX, Y0 = B.MX, B.Y0
TEX = D.TEX


def gittinger():
    return mk.Person("gittinger", sex="m", outfit="suit", years=40, weight=0.55, cloth_tint=(0.5, 0.48, 0.44), hat=True, hat_col=(0.2, 0.18, 0.16))


def hosp_light():
    mk.area("hos_amb", (0, -2.5, 4.0), (0, 1.0, 0), 4, 160, (0.9, 0.95, 1.0))


def senate_light():
    mk.area("sen_tv_l", (-3.5, -2.5, 3.5), (0, 1.0, 1.0), 2, 600, (1.0, 0.88, 0.7))
    mk.area("sen_tv_r", (3.5, -2.5, 3.5), (0, 1.0, 1.0), 2, 450, (1.0, 0.88, 0.7))
    mk.area("sen_top", (0, 2, 6), (0, 2, 0), 6, 400, mk.AMBER)


def s01():
    S = MS.street(); B.light_street()
    mk.camera((-3.0, -9.5, 2.0), (0.6, 0.0, 5.0), lens=24)
    finish("P4-01")


def s02():
    S = MS.street(); B.light_street()
    g = gittinger(); g.place((1.9, 0.21, 0.36), 90); g.stand(weight="L")
    import poses as PP
    g.reach("R", V((2.15, 0.25, 1.05)), out=0.5, back=0.3); g.grip("R", 0.9)
    palm = g.M @ PP.palm_point(g.h, "R")
    bc = mk.box("briefcase", palm + V((0.0, 0.0, -0.18)), (0.1, 0.42, 0.3), mk.tex_mat("brown_leather", 1.0, tint=(0.35, 0.22, 0.12)), bevel=0.02)
    mk.box("briefcase_handle", palm + V((0, 0, -0.025)), (0.02, 0.12, 0.03), mk.mat("bakelite", (0.02, 0.02, 0.02), 0.3), bevel=0.008)
    mk.fig_lights((1.95, -0.2, 1.2), key_from=(-1.5, -2.5, 2.5), rim_from=(1.5, 2.0, 2.0), key=160, rim=240)
    mk.camera((0.0, -3.8, 1.2), (1.95, -0.1, 1.4), lens=30)
    finish("P4-02")


def s03():
    S = MS.apartment(obs=False)
    g = gittinger()
    g.hat.hide_render = True
    B.seat_on(g, 1.55, -0.6, 110 + 180 - 180 - 90 - 180 + 180, lean=14, hands=None, ignore=("gittinger", "woman"))
    nb = mk.box("notebook", (0, 0, 0), (0.14, 0.2, 0.012), mk.mat("notebook", (0.15, 0.15, 0.2), 0.7), bevel=0.003)
    import poses as PP
    kn = g.M @ g.h.bone_tail("upperleg02.L")
    nb.location = kn + V((0, 0, 0.06)); nb.rotation_euler = (0, math.radians(-15), math.radians(20))
    g.reach("L", kn + V((0.05, 0.0, 0.1))); g.grip("L", 0.4)
    g.reach("R", kn + V((-0.03, -0.06, 0.12))); g.grip("R", 0.8)
    wo = B.woman(); B.seat_on(wo, -0.1, -1.5, 90, lean=4, ignore=("gittinger", "woman"))
    wo.look(0, -30)
    B.light_apt(key_target=(0.6, -1.0, 1.0))
    mk.camera((-1.9, 1.2, 1.75), (0.6, -1.0, 0.85), lens=26)
    finish("P4-03")


def s04():
    S = M2.office("cia"); C.off_light(150)
    t = S["top"]
    w = B.white(); B.seat_on(w, 0.0, 1.62, -90, lean=18, hands=None, ignore=("white",))
    ph = S["phone"].matrix_world.translation
    w.reach("L", ph + V((0.0, 0.03, 0.16)), out=0.6, back=0.3); w.grip("L", 0.85)
    w.reach("R", V((-0.15, 0.82, t + 0.03))); w.grip("R", 0.3)
    PR.ledger("diary", (-0.12, 0.8, t + 0.004), rz=180)
    w.look(28, 15)
    mk.fig_lights((0.0, 1.4, 1.1), key=110, rim=180)
    mk.camera((1.5, -0.45, 1.5), (0.1, 1.15, 0.95), lens=30)
    finish("P4-04")


def s05():
    S = M2.senate(); senate_light()
    g = gittinger(); g.hat.hide_render = True
    B.seat_on(g, -0.45, 0.05, 90, lean=14, ignore=("gittinger",))
    mk.fig_lights((0, 0.3, 1.0), key=120, rim=260)
    mk.camera((1.8, -2.4, 1.7), (0.0, 1.9, 1.1), lens=24)
    finish("P4-05")


def s06():
    S = MS.apartment(obs=False)
    t = S["console_top"]
    g = V((MX - 0.32, MS.WALL_Y - 0.5, t))
    PR.dropper_bottle("dbottle", g)
    B.light_apt(fig=False, fill=120)
    mk.spot("kiss", g + V((0.5, -0.4, 0.4)), g, 25, (1.0, 0.75, 0.45), 10)
    mk.camera(g + V((0.2, -0.3, 0.08)), g + V((0, 0, 0.06)), lens=60, fstop=2.8)
    finish("P4-06", "macro")


def exp_apt(hot_fn, cam=((0.0, 0.25, 11.5), (0.0, 0.5, 0.0)), lens=34):
    S = MS.apartment()
    g = gittinger(); g.hat.hide_render = True
    B.seat_on(g, 1.55, -0.6, 20, lean=10, ignore=("gittinger", "woman", "white"))
    wo = B.woman(); B.seat_on(wo, -0.4, -1.5, 90, lean=4, ignore=("gittinger", "woman", "white"))
    w = B.white(); B.seat_on(w, MX - 0.05, Y0 + 0.82, -90, lean=14, ignore=("gittinger", "woman", "white"))
    mk.commit()
    hot = hot_fn(S, g, wo, w)
    MS.explainerize(hot=hot)
    mk.area("top", (0, 0, 9), (0, 0, 0), 8, 1600, (1, 1, 1))
    mk.camera(cam[0], cam[1], lens=lens)


def s07():
    """Wide: Gittinger alone in the armchair with his notebook; the mirror on the far wall."""
    S = MS.apartment()
    g = gittinger(); g.hat.hide_render = True
    B.seat_on(g, 1.55, -0.6, 20, lean=14, hands=None, ignore=("gittinger", "woman", "white"))
    nb = mk.box("notebook", (0, 0, 0), (0.14, 0.2, 0.012), mk.mat("notebook", (0.15, 0.15, 0.2), 0.7), bevel=0.003)
    kn = g.M @ g.h.bone_tail("upperleg02.L")
    nb.location = kn + V((0, 0, 0.06)); nb.rotation_euler = (0, math.radians(-15), math.radians(20))
    g.reach("L", kn + V((0.05, 0.0, 0.1))); g.grip("L", 0.4)
    g.reach("R", kn + V((-0.03, -0.06, 0.12))); g.grip("R", 0.8)
    g.look(25, 0)
    B.light_apt(key_target=(1.5, -0.6, 1.0))
    mk.camera((2.75, -2.3, 1.85), (1.25, -0.4, 0.85), lens=24)
    finish("P4-07")


def s08():
    """225 Chestnut: Gittinger at the door with his briefcase while a woman walks up the sidewalk toward the steps."""
    S = MS.street(); B.light_street()
    g = gittinger(); g.place((1.9, 0.21, 0.36), 90); g.stand(weight="L")
    import poses as PP
    g.reach("R", V((2.15, 0.25, 1.05)), out=0.5, back=0.3); g.grip("R", 0.9)
    palm = g.M @ PP.palm_point(g.h, "R")
    mk.box("briefcase", palm + V((0.0, 0.0, -0.18)), (0.1, 0.42, 0.3), mk.tex_mat("brown_leather", 1.0, tint=(0.35, 0.22, 0.12)), bevel=0.02)
    mk.box("briefcase_handle", palm + V((0, 0, -0.025)), (0.02, 0.12, 0.03), mk.mat("bakelite", (0.02, 0.02, 0.02), 0.3), bevel=0.008)
    wo = B.woman(); zw = mk.surface_z(-0.6, -1.7, 3.0, ignore=("woman", "gittinger"))
    wo.place((-0.6, -1.7, zw), 10); wo.walk(0.25)
    mk.fig_lights((0.8, -0.8, 1.2), key_from=(-1.5, -3.0, 2.5), rim_from=(1.5, 2.0, 2.0), key=160, rim=240)
    mk.camera((-2.6, -5.6, 1.5), (0.9, -0.4, 1.3), lens=28)
    finish("P4-08")


def s09():
    def hot(S, g, wo, w):
        return w.objects() + [S["recorder"]] + list(S["recorder"].children_recursive)
    exp_apt(hot); finish("P4-09", "explainer")


def s10():
    S = MS.street(); B.light_street()
    mk.camera((0.3, -11.0, 5.2), (0.3, 0.0, 5.2), lens=32)
    finish("P4-10")


def s11():
    S = MS.apartment()
    mk.hide(["rwall", "apt_window", "obs_r", "skirt_r", "rail_r"])
    g = gittinger(); g.hat.hide_render = True
    B.seat_on(g, 1.55, -0.6, 20, lean=10, ignore=("gittinger", "woman", "white"))
    wo = B.woman(); B.seat_on(wo, -0.4, -1.5, 90, lean=4, ignore=("gittinger", "woman", "white"))
    w = B.white(); B.seat_on(w, MX - 0.05, Y0 + 0.82, -90, lean=14, ignore=("gittinger", "woman", "white"))
    B.light_apt(key_target=(0.3, -0.5, 1.0)); B.light_obs(160)
    mk.area("obs_top", (MX, Y0 + 0.7, 4.0), (MX, Y0 + 0.7, 0), 1.5, 120, mk.AMBER)
    mk.camera((6.4, 3.4, 4.6), (-0.2, 0.6, 0.6), lens=24)
    finish("P4-11")


def s12():
    """White in the closet, unaware of the interview going on beyond the glass."""
    S = MS.apartment()
    g = gittinger(); g.hat.hide_render = True
    B.seat_on(g, 1.55, -0.6, 200, lean=12, ignore=("gittinger", "visitor", "white"))
    v = B.visitor(); B.seat_on(v, -0.4, -1.5, 60, lean=6, ignore=("gittinger", "visitor", "white"))
    w = B.white(); B.seat_on(w, MX - 0.05, Y0 + 0.82, -90, lean=10, ignore=("gittinger", "visitor", "white")); w.look(-10, 35)
    B.light_apt(key_target=(0.6, -1.0, 1.0)); B.light_obs(140)
    mk.camera((-1.1, Y0 + 1.25, 1.75), (MX + 0.1, MS.WALL_Y - 0.4, 1.0), lens=24)
    finish("P4-12")


def s13():
    S = MS.apartment()
    w = B.white(); B.seat_on(w, MX - 0.05, Y0 + 0.82, -90, lean=18); w.look(8, 0)
    v = B.visitor(); B.seat_on(v, -0.65, -1.5, 90, lean=4)
    B.light_apt(); B.light_obs(150)
    for o in bpy.data.objects:   # keep the big soft lights out of the mirror's reflection
        if o.type == 'LIGHT':
            o.visible_glossy = False
    mk.camera((-2.0, -3.0, 2.15), (MX - 0.2, MS.WALL_Y - 0.6, 1.0), lens=24, fstop=5.6)
    finish("P4-13")


def s14():
    S = MS.apartment()
    v = B.visitor(); B.seat_on(v, -0.4, -1.5, 90, lean=6)
    B.light_apt(key_target=(-0.4, -1.4, 1.0)); B.light_obs(100)
    mk.camera((MX, Y0 + 1.0, 1.55), (-0.4, -1.4, 0.95), lens=50, fstop=4.0)
    finish("P4-14")


def s15():
    S = MS.apartment()
    B.light_apt(fig=False); B.light_obs(140)
    sh = V((MX, Y0 + 0.1, MS.MIRROR_Z0 - 0.05 + 0.017))
    PR.paper_sheet("log", sh + V((0.0, 0.02, 0)), 0.216, 0.15, img=os.path.join(TEX, "ledger_blank.png"), rot=(0, 0, 0.05))
    mk.cyl("log_pencil", sh + V((0.05, -0.02, 0.006)), sh + V((0.16, 0.04, 0.006)), 0.004, mk.mat("pencil", (0.85, 0.65, 0.1), 0.5))
    mk.spot("kiss", sh + V((0.3, 0.8, 0.6)), sh, 25, (1.0, 0.78, 0.5), 18)
    mk.camera(sh + V((0.18, 0.32, 0.18)), sh + V((0, 0.02, 0)), lens=45, fstop=4.0)
    finish("P4-15", "macro")


def s16():
    S = MS.apartment(obs=False)
    v = B.visitor(); B.seat_on(v, -0.65, -1.5, 90, lean=12, hands="lap")
    head = v.M @ v.h.bone_head("head")
    v.look(25, 0)
    head = v.M @ v.h.bone_head("head")
    fw = (v.M.to_3x3() @ V((0, -1, 0))).normalized()
    v.reach("R", head + fw * 0.13 + V((0, 0, 0.02)), out=0.7, back=0.2); v.grip("R", 0.3)
    B.light_apt(key_target=(-0.65, -1.4, 1.1))
    mk.camera((0.9, -0.4, 1.35), (-0.62, -1.45, 1.05), lens=36)
    finish("P4-16")


def s17():
    S = MS.street(); B.light_street()
    v = B.visitor(hat=True); v.place((-2.3, -2.0, 0), 180); v.walk(0.6)
    mk.fig_lights((-2.3, -2.0, 1.0), key_from=(1.5, -2.5, 2.5), rim_from=(-1.5, 2.0, 2.0), key=140, rim=240)
    mk.camera((0.6, -2.4, 1.5), (-3.2, -1.9, 1.2), lens=30)
    finish("P4-17")


def s18():
    S = MS.street(); B.light_street()
    v = B.visitor(hat=True); v.place((-6.5, -2.2, 0), 180); v.walk(0.6)
    mk.fig_lights((-6.5, -2.2, 1.0), key=200, rim=400)
    mk.camera((4.5, -6.5, 6.5), (-2.5, -1.5, 1.2), lens=26)
    finish("P4-18")


def inspector_scene(closing=False):
    S = M2.office("cia"); C.off_light(140)
    t = S["top"]
    e = C.official("earman", tint=(0.42, 0.44, 0.48), years=55)
    B.seat_on(e, 0.0, 1.62, -90, lean=22, hands=None, ignore=("earman",))
    if closing:
        e.reach("R", V((-0.12, 0.86, t + 0.08))); e.grip("R", 0.4)
        e.reach("L", V((0.14, 0.86, t + 0.04))); e.grip("L", 0.4)
    else:
        PR.paper_sheet("insp_doc", (0.0, 0.82, t + 0.006), 0.216, 0.279, img=os.path.join(TEX, "memo_typed2.png"), rot=(0, 0, math.pi))
        e.reach("R", V((-0.12, 0.82, t + 0.04))); e.grip("R", 0.3)
        e.reach("L", V((0.14, 0.8, t + 0.04))); e.grip("L", 0.3)
    e.look(35, 0)
    for o in [o for o in bpy.data.objects if o.name.startswith("fc0")]:
        bpy.data.objects.remove(o, do_unlink=True)
    M2.filing_cabinet("fcopen", (-2.8, 2.15, 0), open_drawer=1)
    mk.fig_lights((0.0, 1.3, 1.0), key=110, rim=180)
    return S


def s19():
    inspector_scene()
    mk.camera((1.6, -0.6, 1.6), (-0.2, 1.2, 0.95), lens=28)
    finish("P4-19")


def s20():
    S, t = D.desk_base()
    rep = M2.file_stack("ig_report", (0.0, -0.05, t + 0.004), n=1, rz=-6, red_bar=True)
    PR.paper_sheet("ig_page", (0.25, 0.02, t + 0.006), 0.216, 0.279, img=os.path.join(TEX, "memo_typed.png"), rot=(0, 0, 0.2))
    mk.spot("kiss", (-0.3, -0.5, t + 0.6), (0.1, -0.02, t), 70, (1.0, 0.88, 0.7), 16)
    mk.camera((0.38, -0.5, t + 0.32), (0.1, -0.02, t), lens=40, fstop=4.0)
    finish("P4-20", "macro")


def s21():
    pl = mk.mat("plinth", (0.3, 0.33, 0.37), 0.6)
    mk.box("plL", (-1.1, 0, 0.1), (1.8, 1.4, 0.2), pl, bevel=0.02); mk.box("plR", (1.1, 0, 0.1), (1.8, 1.4, 0.2), pl, bevel=0.02)
    mk.asset("vintage_microscope", (-1.4, 0.2, 0.2), height=0.45)
    for k in range(3):
        M2.flask(f"exf{k}", (-0.9 + k * 0.18, 0.2, 0.2), "erlenmeyer", fill=0.4, s=1.6)
    r = C.official("researcher", tint=(0.75, 0.74, 0.7)); r.place((-1.1, -0.3, 0.2), -90); r.stand()
    ch, _ = mk.asset("dining_chair_02", (0.9, 0.0, 0.2), rz=180, height=0.7)
    rec, _ = PR.recorder("ex_rec", (1.5, 0.1, 0.2), rz=200); rec.scale = (1.6, 1.6, 1.6)
    w = B.white(); w.place((1.1, -0.35, 0.2), -90); w.stand()
    mk.commit()
    MS.explainerize(hot=w.objects() + [ch, rec] + list(ch.children_recursive) + list(rec.children_recursive))
    C.exp_stage((0.0, -4.2, 3.6), (0.0, 0.1, 0.6), lens=32)
    finish("P4-21", "explainer")


def s22():
    S = MS.street(); B.light_street()
    mk.area("dawn", (0, -20, 3), (0, 0, 2), 20, 900, (0.6, 0.68, 0.85))
    mk.camera((0.5, -4.0, 1.0), (1.9, 1.0, 1.5), lens=30)
    finish("P4-22")


def s23():
    """Ill: the visitor slumped on the edge of the daybed, elbows on knees, head down."""
    S = MS.apartment(obs=False)
    v = B.visitor(); B.seat_on(v, 2.15, 0.9, 180, lean=30, hands=None, feet_fwd=0.45)
    for sd in ("L", "R"):
        kn = v.M @ v.h.bone_tail(f"upperleg02.{sd}")
        v.reach(sd, kn + V((-0.08, 0.0, 0.06)), out=0.6, back=0.3); v.grip(sd, 0.5)
    v.look(30, 0)
    B.light_apt(key_target=(2.2, 0.9, 0.9), fill=220)
    mk.camera((0.2, -0.9, 1.4), (2.2, 0.9, 0.75), lens=30)
    finish("P4-23")


def s24():
    S = M2.hospital(patient=False); hosp_light()
    C_ = mk.camera((-1.8, -1.7, 1.6), (0.2, 1.0, 0.6), lens=26)
    finish("P4-24")


def s25():
    import sb_p2
    sb_p2.B.OUT = B.OUT
    S = MS.apartment(obs=False)
    sb_p2.s11.__globals__["finish"] = lambda n, k="cine": B.finish("P4-25", k)
    sb_p2.s11()


def s26():
    S = M2.lab(); C.lab_light()
    t = S["bench_top"]
    m = S["microscope"].matrix_world.translation
    tray = mk.box("slide_tray", m + V((0.25, -0.1, 0.01)), (0.2, 0.12, 0.02), mk.mat("tray", (0.25, 0.22, 0.2), 0.6), bevel=0.004)
    mk.spot("kiss", m + V((-0.5, -0.6, 0.6)), m + V((0, 0, 0.15)), 70, (1.0, 0.9, 0.75), 18)
    mk.camera(m + V((0.45, -0.5, 0.25)), m + V((0.05, 0, 0.16)), lens=45, fstop=4.0)
    finish("P4-26", "macro")


def s27():
    inspector_scene(closing=True)
    mk.camera((1.45, -0.55, 1.5), (0.0, 1.2, 0.92), lens=30)
    finish("P4-27")


def s28():
    S = M2.hospital(patient=True); hosp_light()
    mk.camera((0.2, -1.7, 1.45), (0.0, 1.2, 0.7), lens=30)
    finish("P4-28")


def s29():
    S = M2.hospital(patient=True); hosp_light()
    d = mk.Person("doctor", sex="m", outfit="suit", years=50, weight=0.55, colors=((0.82, 0.82, 0.8),))
    C.hold_clipboard(d, (0.95, 0.2), 150)
    mk.fig_lights((0.9, 0.3, 1.2), key=120, rim=160)
    mk.camera((1.8, -1.9, 1.6), (0.4, 0.8, 1.0), lens=30)
    finish("P4-29")


def s30():
    S = M2.hospital(patient=True); hosp_light()
    c = S["chart"].matrix_world.translation
    S["chart"].hide_render = True
    PR.paper_sheet("chart_sheet", c + V((0, -0.02, 0.0)), 0.216, 0.28, img=os.path.join(TEX, "ledger_blank.png"), rot=(math.radians(80), 0, 0))
    mk.box("chart_red", c + V((0.0, -0.035, 0.02)), (0.15, 0.002, 0.004), mk.mat("red_line", mk.RED, 0.6))
    mk.spot("kiss", c + V((0.4, -0.8, 0.5)), c, 60, (1.0, 0.95, 0.9), 14)
    mk.camera(c + V((0.12, -0.42, 0.06)), c + V((0, 0, 0.0)), lens=50, fstop=4.0)
    finish("P4-30", "macro")


def s31():
    """White behind the glass, the recorder's REC lamp glowing beside him (full figure, side view)."""
    S = MS.apartment()
    w = B.white(); B.seat_on(w, MX - 0.05, Y0 + 0.82, -90, lean=14)
    B.light_apt(fig=False); B.light_obs(110)
    mk.camera((MX - 1.0, Y0 + 1.0, 1.4), (MX + 0.35, Y0 + 0.55, 1.0), lens=24)
    finish("P4-31")


SHOTS = {f"P4-{i:02d}": f for i, f in enumerate([s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17,
                                                 s18, s19, s20, s21, s22, s23, s24, s25, s26, s27, s28, s29, s30, s31], 1)}

if __name__ == "__main__":
    mk.setup(res=(960, 540), spp=16)
    SHOTS[os.environ["SHOT"]]()
