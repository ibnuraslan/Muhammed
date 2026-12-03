"""Part 5 storyboard key frames.  SHOT=P5-01 OUT=<dir> blender -b --python sb_p5.py"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import mk, msets as MS, msets2 as M2, props as PR
import sb_p1 as B, sb_p2 as C, sb_p3 as D, sb_p4 as E
from mk import V

B.OUT = os.environ.get("OUT", os.path.join(mk.HERE, "out", "sb", "p5"))
finish = B.finish
MX, Y0 = B.MX, B.Y0
TEX = D.TEX
TINTS = [(0.38, 0.4, 0.45), (0.5, 0.46, 0.42), (0.42, 0.42, 0.44), (0.32, 0.34, 0.36), (0.55, 0.52, 0.48), (0.45, 0.43, 0.4)]


def meeting(n=6, empty=False, lean=12):
    """Deputy director's office, 29 Nov 1963: six officials at the table. Seats: 0-2 left side, 3-5 right side, 6 head.
    Gottlieb = seat 1 (slight, light grey), Helms = head (seat 6), Earman = seat 5."""
    S = M2.office("meeting"); C.off_light(170)
    people = {}
    if not empty:
        order = [0, 1, 2, 3, 4, 5, 6][:n + 1]
        names = {1: "gottlieb", 6: "helms", 5: "earman"}
        for i in order:
            (x, y), r = S["chairs"][i]
            nm = names.get(i, f"off{i}")
            if nm == "gottlieb":
                p = C.gottlieb()
            else:
                p = C.official(nm, tint=TINTS[i % 6], years=50 + i, weight=0.45 + 0.07 * i)
            z = mk.surface_z(x, y, 1.5, ignore=tuple(["gottlieb", "helms", "earman"] + [f"off{k}" for k in range(7)]))
            mk.sit(p, (x, y, z), r, lean=lean, hands="lap", feet_fwd=0.32)
            people[nm] = p
        mk.fig_lights((0, 0.4, 1.1), key=120, rim=200)
    S["people"] = people
    return S


def drop(S, *names):
    """Remove seated officials from a single shot (keeps foreground heads out of frame)."""
    for n in names:
        p = S["people"].get(n)
        if p:
            for o in p.h.parts:
                o.hide_render = True


def s01():
    E.inspector_scene(closing=True)
    mk.camera((1.5, -0.3, 1.5), (0.0, 1.0, 0.85), lens=30)
    finish("P5-01")


def s02():
    S, t = D.desk_base()
    for k in range(4):
        M2.file_stack(f"pile{k}", (0.02 * k, -0.05 + 0.01 * k, t + 0.004 + k * 0.035), n=3, rz=random.uniform(-12, 12))
    M2.file_stack("ig_buried", (0.04, -0.04, t + 0.004 + 4 * 0.035), n=1, rz=8, red_bar=True)
    mk.spot("kiss", (-0.3, -0.5, t + 0.6), (0.0, -0.05, t + 0.1), 70, (1.0, 0.88, 0.7), 16)
    mk.camera((0.42, -0.42, t + 0.3), (0.02, -0.04, t + 0.08), lens=40, fstop=4.0)
    finish("P5-02", "macro")


def s03():
    S = meeting(empty=True)
    mk.camera((2.6, -2.8, 3.0), (0.0, 0.6, 0.6), lens=24)
    finish("P5-03")


def s04():
    S = meeting()
    mk.camera((2.4, -2.3, 2.1), (0.0, 0.6, 0.9), lens=24)
    finish("P5-04")


def s05():
    """Hands only: Gottlieb's hands (light grey sleeves) resting on a closed folder at the meeting table."""
    S = meeting()
    drop(S, "off0", "off2", "off3", "off4", "earman", "helms")   # no out-of-focus heads behind the hands
    t = S["top"]; g = S["people"]["gottlieb"]
    M2.file_stack("g_folder", (-0.27, 0.4, t), n=1, rz=90)
    g.reach("R", V((-0.33, 0.22, t + 0.035)), out=0.8); g.grip("R", 0.3)
    g.reach("L", V((-0.33, 0.6, t + 0.035)), out=0.8); g.grip("L", 0.25)
    mk.spot("g_kiss", (0.4, -0.3, t + 0.9), (-0.28, 0.4, t), 50, (1.0, 0.88, 0.7), 25)
    mk.camera((0.3, -0.25, t + 0.2), (-0.3, 0.42, t + 0.05), lens=38, fstop=4.0)
    finish("P5-05")


def s06():
    """Helms at the head of the table, framed clean down the length of the table."""
    S = meeting()
    drop(S, "off0", "gottlieb", "off2", "off3", "off4", "earman")
    mk.camera((0.0, -0.75, 1.32), (0.0, 1.85, 1.1), lens=70, fstop=4.0)
    finish("P5-06")


def s07():
    """Two-shot: Gottlieb (side) and Helms (head) leaning in toward each other."""
    S = meeting(lean=22)
    drop(S, "off0", "off2", "off3", "off4", "earman")
    mk.camera((1.7, 0.1, 1.55), (-0.3, 1.1, 1.0), lens=30, fstop=4.0)
    finish("P5-07")


def s08():
    E.s11.__globals__["finish"] = lambda n, k="cine": B.finish("P5-08", k)
    E.s11()


def s09():
    explainer_lab_vs_apt(hot="apt"); finish("P5-09", "explainer")


def explainer_lab_vs_apt(hot="apt"):
    pl = mk.mat("plinth", (0.3, 0.33, 0.37), 0.6)
    mk.box("plL", (-1.1, 0, 0.1), (1.8, 1.4, 0.2), pl, bevel=0.02); mk.box("plR", (1.1, 0, 0.1), (1.8, 1.4, 0.2), pl, bevel=0.02)
    mk.asset("vintage_microscope", (-1.4, 0.2, 0.2), height=0.45)
    ch, _ = mk.asset("GreenChair_01", (-0.8, 0.0, 0.2), rz=20, height=0.8)
    so, _ = mk.asset("Sofa_01", (1.1, 0.1, 0.2), rz=0, width=1.4)
    mr, _ = mk.asset("ornate_mirror_01", (1.1, 0.6, 0.2), height=0.9)
    hot_objs = ([so, mr] + list(so.children_recursive) + list(mr.children_recursive)) if hot == "apt" else []
    MS.explainerize(hot=hot_objs)
    C.exp_stage((0.0, -4.2, 3.6), (0.0, 0.1, 0.5), lens=32)


def s10():
    """Reverse angle: the officials on the far side of the table (near-side officials out of shot)."""
    S = meeting()
    drop(S, "off3", "off4", "earman")
    mk.camera((2.1, -0.2, 2.0), (-0.55, 0.8, 1.05), lens=32, fstop=4.0)
    finish("P5-10")


def s11():
    S = M2.world_map()
    mk.area("key", (-5, -20, 25), (0, 0, 0), 20, 9000, (0.85, 0.9, 1))
    mk.camera((-6.0, -5.0, 8.0), (-3.0, 4.5, 0), lens=32)
    finish("P5-11", "map")


def s12():
    S = M2.world_map()
    proj = S["proj"]; pm = mk.mat("pin_y", (0.78, 1.0, 0.0), 0.3, emit=(0.78, 1.0, 0.0), estr=2.5)
    for lat, lon in ((51.5, -0.1), (48.9, 2.35), (50.1, 8.7), (41.9, 12.5), (35.7, 139.7), (37.6, 127.0), (14.6, 121.0), (33.9, 35.5)):
        x, y = proj(lon, lat)
        p = mk.lathe("st_pin", [(0.0, 0.0), (0.01, 0.05), (0.025, 0.4), (0.055, 0.43), (0.06, 0.47), (0.04, 0.5), (0.0, 0.51)], pm, (x, y, 0.06))
    mk.area("key", (-5, -20, 25), (0, 0, 0), 20, 9000, (0.85, 0.9, 1))
    mk.camera((4.0, -6.5, 9.0), (4.5, 3.5, 0), lens=30)
    finish("P5-12", "map")


def s13():
    S = meeting()
    (x, y), r = S["chairs"][5]
    PR.paper_sheet("earman_file", (x - 0.28, y, S["top"] + 0.006), 0.216, 0.279, img=os.path.join(TEX, "memo_typed.png"), rot=(0, 0, math.pi / 2))
    drop(S, "off0", "gottlieb", "off2", "off4", "helms")
    mk.camera((-1.0, 1.0, 2.2), (x, y, 1.0), lens=38, fstop=4.0)
    finish("P5-13")


def s14():
    S = MS.apartment()
    B.light_apt(fig=False); B.light_obs(160)
    mk.area("obs_top", (0, Y0 + 0.7, 2.5), (0, Y0 + 0.7, 0), 0.8, 40, (1.0, 0.65, 0.3))
    mk.camera((1.15, Y0 + 0.08, 1.6), (-0.4, Y0 + 0.9, 0.45), lens=20)
    finish("P5-14")


def s15():
    S, t = D.desk_base()
    M2.file_stack("susp", (0.0, -0.05, t + 0.004), n=1, rz=-6, red_bar=True)
    PR.rubber_stamp("stamp", (0.16, 0.04, t + 0.004), rz=25, down=True)
    mk.spot("kiss", (-0.3, -0.5, t + 0.6), (0.05, -0.02, t), 70, (1.0, 0.88, 0.7), 16)
    mk.camera((0.3, -0.42, t + 0.22), (0.05, -0.02, t), lens=45, fstop=4.0)
    finish("P5-15", "macro")


def s16():
    S = meeting()
    mk.camera((0.05, 0.45, 5.2), (0.0, 0.5, 0.7), lens=30, roll=90)
    finish("P5-16")


def s17():
    S = M2.office("director"); C.off_light(150)
    mk.camera((0.0, -2.9, 1.6), (0.0, 1.2, 1.0), lens=26)
    finish("P5-17")


def s18():
    S = M2.office("cia"); C.off_light(140)
    for o in [o for o in bpy.data.objects if o.name.startswith("fc0")]:
        bpy.data.objects.remove(o, do_unlink=True)
    M2.filing_cabinet("fcopen", (-2.8, 2.15, 0), open_drawer=2)
    for o in bpy.data.objects:   # pull a gap in the hanging folders
        if o.name.startswith("fcopen_fold2") and o.name[-1] in "6789":
            o.hide_render = True
    mk.spot("fc_kiss", (-2.2, 0.8, 1.9), (-2.8, 1.45, 0.95), 100, (1.0, 0.85, 0.6), 18)
    mk.camera((-2.55, 0.9, 1.5), (-2.8, 1.55, 0.95), lens=36, fstop=4.0)
    finish("P5-18")


def s19():
    S = MS.street(lit_windows=True); B.light_street()
    mk.camera((-3.0, -12.0, 9.0), (0.5, 0.0, 4.0), lens=24)
    finish("P5-19")


def s20():
    D.plinths3(hot_i=None)
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.name.startswith(("plinth", "exp_ground")):
            o.data.materials.clear(); o.data.materials.append(mk.mat("exp_hot", (0.78, 1.0, 0.0), 0.35, emit=(0.78, 1.0, 0.0), estr=0.35))
    finish("P5-20", "explainer")


def s21():
    S = meeting(lean=18)
    drop(S, "off0", "off3", "gottlieb", "off4")   # nearest officials out of the low angle (no foreground heads)
    t = S["top"]
    for k in range(3):
        M2.file_stack(f"high{k}", (-0.15 + k * 0.15, 0.5, t + 0.004 + k * 0.0), n=8 + k * 2, rz=k * 6)
    mk.camera((0.04, -0.86, t + 0.07), (0.0, 0.5, t + 0.2), lens=32, fstop=2.8, focus=1.35)
    finish("P5-21")


def s22():
    S = M2.lab(); 
    mk.area("lab_night", (0, -2.5, 4.5), (0, 0.8, 0), 5, 80, (0.7, 0.78, 1.0))
    mk.camera((3.0, -2.0, 1.9), (-0.4, 1.4, 0.9), lens=24)
    finish("P5-22")


def s23():
    S = M2.lab(); C.lab_light()
    t = S["bench_top"]
    c = V((0.6, 1.8, t))
    PR.ampoules("amp_row", c, n=6, rz=0)
    a = mk.lathe("amp_tipped", [(0.0, 0.0), (0.006, 0.0), (0.0065, 0.04), (0.0025, 0.05), (0.002, 0.058), (0.003, 0.063), (0.0025, 0.075), (0.0, 0.077)],
                 mk.glass("amp_g2", (0.95, 0.95, 0.92), 0.01), c + V((0.14, -0.08, 0.007)))
    a.rotation_euler = (0, math.radians(90), math.radians(30))
    mk.spot("kiss", c + V((-0.4, -0.6, 0.6)), c, 70, (1.0, 0.9, 0.75), 16)
    mk.camera(c + V((0.3, -0.3, 0.12)), c + V((0.05, 0, 0.03)), lens=50, fstop=4.0)
    finish("P5-23", "macro")


def s24():
    S, t = D.desk_base()
    amber = mk.mat("amber_bottle", (0.3, 0.12, 0.025), 0.06, coat=1.0)
    prof = [(0.0, 0.0), (0.034, 0.0), (0.036, 0.004), (0.036, 0.095), (0.033, 0.104), (0.022, 0.116), (0.0135, 0.122), (0.0135, 0.136),
            (0.0165, 0.138), (0.0165, 0.146), (0.0135, 0.148), (0.0105, 0.148), (0.0105, 0.124), (0.0, 0.122)]
    mk.lathe("serum_bottle", prof, amber, (0.0, -0.05, t))
    lab = mk.mat("bottle_label", (0.72, 0.66, 0.52), 0.8)
    mk.lathe("serum_label", [(0.0365, 0.035), (0.0365, 0.075)], lab, (0.0, -0.05, t))
    cork = mk.mat("stopper_glass", (0.25, 0.1, 0.03), 0.15, coat=1.0)
    mk.lathe("stopper_flat", [(0.0, 0.0), (0.012, 0.0), (0.0125, 0.003), (0.0105, 0.012), (0.0095, 0.024), (0.0, 0.025)], cork, (0.07, -0.14, t + 0.0118))
    bpy.data.objects["stopper_flat"].rotation_euler = (0, math.radians(90), math.radians(-30))
    mk.spot("kiss", (-0.3, -0.5, t + 0.6), (0, -0.05, t), 60, (1.0, 0.88, 0.7), 14)
    mk.spot("rim", (0.25, 0.4, t + 0.35), (0, -0.05, t + 0.07), 80, (1.0, 0.8, 0.55), 12)
    mk.camera((0.26, -0.44, t + 0.14), (0.02, -0.07, t + 0.065), lens=50, fstop=5.6)
    finish("P5-24", "macro")


def s25():
    """Gottlieb at the lab bench over an empty pill tin (full figure, medium-wide)."""
    L = C.lab_scene(vol=False, researcher=False, gott=True)
    t = L["S"]["bench_top"]
    tin = mk.mat("tin", (0.6, 0.6, 0.62), 0.3, 0.8)
    mk.box("pillbox", (-0.45, 1.88, t + 0.008), (0.08, 0.05, 0.016), tin, bevel=0.004)
    mk.box("pillbox_in", (-0.45, 1.88, t + 0.0162), (0.07, 0.04, 0.0006), mk.mat("pill_felt", (0.05, 0.04, 0.035), 0.9))
    mk.box("pillbox_lid", (-0.45, 1.915, t + 0.036), (0.08, 0.004, 0.05), tin, rot=(math.radians(-15), 0, 0), bevel=0.002)
    mk.spot("tin_kiss", (0.3, 1.0, t + 1.0), (-0.45, 1.88, t), 60, (1.0, 0.88, 0.7), 20)
    mk.camera((1.1, 0.0, 1.55), (-0.4, 1.6, 1.0), lens=30)
    finish("P5-25")


def s26():
    S, t = D.desk_base()
    tray = PR.ampoules("empty_tray", (0.0, -0.05, t + 0.004), n=8)
    for o in tray.children_recursive:
        if o.name.startswith("empty_tray_a") or o.name.startswith("empty_tray_l"):
            o.hide_render = True
    hole = mk.mat("socket_dark", (0.02, 0.015, 0.012), 0.9)
    for i in range(8):
        mk.cyl(f"sock{i}", (-0.105 + 0.03 * i, -0.05, t + 0.0278), (-0.105 + 0.03 * i, -0.05, t + 0.0285), 0.007, hole)
    mk.spot("kiss", (-0.3, -0.5, t + 0.6), (0, -0.05, t), 60, (1.0, 0.88, 0.7), 14)
    mk.camera((0.14, -0.3, t + 0.22), (0.0, -0.05, t + 0.02), lens=55, fstop=5.6)
    finish("P5-26", "macro")


def s27():
    mk.box("pl_scale", (0, 0, 0.1), (1.6, 1.2, 0.2), mk.mat("plinth", (0.3, 0.33, 0.37), 0.6), bevel=0.02)
    sc = PR.balance_scale("scale", (0, 0, 0.2), s=2.0)
    MS.explainerize(hot=[sc] + list(sc.children_recursive))
    C.exp_stage((0.0, -3.0, 2.0), (0.0, 0.0, 0.85), lens=40)
    finish("P5-27", "explainer")


def s28():
    S = MS.apartment(obs=False)
    v = B.visitor(); v.place((2.0, -0.9, 0), 160); v.stand(weight="R", lean=-4)
    h = math.radians(160); fw = V((math.cos(h), math.sin(h), 0)); lf = V((-math.sin(h), math.cos(h), 0))
    base = V((2.0, -0.9, 0))
    v.reach("R", base + fw * 0.3 - lf * 0.22 + V((0, 0, 1.25)), out=0.8, back=0.2, hand_dir=(0, -0.3, 1)); v.grip("R", 0.15)
    v.reach("L", base + fw * 0.28 + lf * 0.24 + V((0, 0, 1.2)), out=0.8, back=0.2, hand_dir=(0, -0.3, 1)); v.grip("L", 0.15)
    v.look(-12, -20)
    B.light_apt(key_target=(2.0, -0.9, 1.2))
    mk.camera((0.3, -0.2, 1.4), (2.0, -0.95, 1.2), lens=30, roll=12)
    finish("P5-28")


def s29():
    S = MS.apartment()
    w = B.white(); B.seat_on(w, MX - 0.05, Y0 + 0.82, -90, lean=18); w.look(8, 0)
    v = B.visitor(); v.place((MX - 0.3, -0.6, 0), 90); v.stand(weight="L"); v.look(-5, 0)
    B.light_apt(key_target=(MX - 0.3, -0.6, 1.2)); B.light_obs(150)
    mk.camera((MX + 0.45, Y0 + 1.3, 2.05), (MX - 0.3, -0.6, 1.15), lens=30, fstop=4.0, focus=3.0)
    finish("P5-29")


def s30():
    S = MS.apartment()
    w = B.white(); B.seat_on(w, MX - 0.05, Y0 + 0.82, -90, lean=14)
    B.light_apt(fig=False); B.light_obs(100)
    mk.camera((MX + 0.2, Y0 + 1.33, 2.3), (MX - 0.05, MS.WALL_Y, 1.6), lens=22)
    finish("P5-30")


SHOTS = {f"P5-{i:02d}": f for i, f in enumerate([s01, s02, s03, s04, s05, s06, s07, s08, s09, s10, s11, s12, s13, s14, s15, s16, s17,
                                                 s18, s19, s20, s21, s22, s23, s24, s25, s26, s27, s28, s29, s30], 1)}

if __name__ == "__main__":
    mk.setup(res=(960, 540), spp=16)
    SHOTS[os.environ["SHOT"]]()
