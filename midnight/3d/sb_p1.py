"""Part 1 storyboard key frames (960x540, 16 spp). One Blender process per shot:
    SHOT=P1-01 OUT=<dir> blender -b --python sb_p1.py
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import mk, msets as MS, props as PR
from mk import V

OUT = os.environ.get("OUT", os.path.join(mk.HERE, "out", "sb", "p1"))
Y0 = MS.WALL_Y + MS.WALL_T
MX = MS.MIRROR_X


# ------------------------------------------------------------------------------------------------ cast
def white(hat=False, jacket=True):
    """George White: heavyset, ~48, dark suit (jacket on; the asset suit has jacket+tie)."""
    return mk.Person("white", sex="m", outfit="suit", hat=hat, years=48, weight=0.95, muscle=0.45, height=0.45,
                     cloth_tint=(0.55, 0.5, 0.45), hat_col=(0.1, 0.09, 0.08))


def visitor(hat=False):
    return mk.Person("visitor", sex="m", outfit="suit", hat=hat, years=34, weight=0.5, muscle=0.55, height=0.6,
                     cloth_tint=(0.42, 0.45, 0.52), hat_col=(0.22, 0.2, 0.18))


def woman():
    return mk.Person("woman", sex="f", outfit="dress", years=27, weight=0.45, height=0.5, hair="bob02",
                     hair_tint=(0.16, 0.1, 0.06), colors=((0.32, 0.05, 0.06), (0.3, 0.04, 0.05)),
                     blouse_tex="polka_navy.png")


def seat_on(person, x, y, facing, lean=6.0, hands="lap", feet_fwd=0.42, ignore=("visitor", "woman", "white")):
    z = mk.surface_z(x, y, 1.5, ignore=ignore)
    return mk.sit(person, (x, y, z), facing, lean=lean, hands=hands, feet_fwd=feet_fwd)


# ------------------------------------------------------------------------------------------------ lighting
def light_apt(fill=300.0, key_target=(-0.4, -1.2, 1.0), fig=True):
    mk.area("amber_fill", (0, -1.0, 5.5), (0, 0, 0), 5, fill, mk.AMBER)
    mk.area("window_cool", (4.2, -0.7, 1.8), (0, -0.7, 1.0), 1.2, 60, (0.75, 0.82, 1.0))
    if fig:
        mk.fig_lights(key_target)


def light_obs(spill=120.0):
    # warm spill coming through the glass from the lit room
    mk.area("spill", (MX, MS.WALL_Y - 0.3, 1.6), (MX, Y0 + 1.2, 1.0), 0.8, spill, (1.0, 0.62, 0.28))
    mk.fig_lights((MX, Y0 + 0.85, 1.1), key_from=(-1.0, -0.5, 1.0), rim_from=(0.8, 1.2, 1.4), key=6, rim=70)


def light_street():
    mk.area("moon", (-6, -12, 14), (0, 0, 4), 6, 260, (0.6, 0.7, 1.0))
    mk.area("amber", (0, -8, 10), (0, 0, 3), 8, 420, mk.AMBER)


def finish(name, kind="cine"):
    path = os.path.join(OUT, name + ".png")
    if kind == "explainer":
        mk.render_to_luma(path, target=42, lo=32, hi=55)
    elif kind == "doc":   # readable paper / small-prop macros: brighter than the cine grade
        mk.grade()
        mk.render_to_luma(path, target=31, lo=27, hi=36)
    elif kind == "map":
        mk.render_to_luma(path, target=32, lo=24, hi=42)
    else:
        mk.grade()
        mk.render_to_luma(path, target=21, lo=17, hi=26)


# ------------------------------------------------------------------------------------------------ shots
def s01():
    S = MS.apartment()
    mk.area("couple_key", (-0.4, 0.8, 2.4), (-0.4, -1.5, 0.9), 1.5, 220, (1.0, 0.78, 0.5))
    w = white(); MS_seat = seat_on(w, MX - 0.05, Y0 + 0.82, -90, lean=14)
    w.look(8, 0)
    v = visitor(); woman_ = woman()
    seat_on(v, -0.65, -1.5, 90, lean=4); seat_on(woman_, -0.05, -1.5, 90, lean=2)
    light_apt(); light_obs(160)
    mk.camera((MX + 0.38, Y0 + 0.95, 1.38), (MX - 0.3, -1.4, 0.85), lens=26, fstop=4.0, focus=3.6)
    finish("P1-01")


def s02():
    S = MS.apartment(obs=False)
    v = visitor(); v.place((MX + 0.05, MS.WALL_Y - 0.95, 0), 90); v.stand(weight="R")
    knot = V((MX + 0.05, MS.WALL_Y - 0.95 - 0.0, 1.38))
    v.reach("R", V((MX + 0.04, MS.WALL_Y - 0.8, 1.37)), out=0.9, back=0.1); v.grip("R", 0.6)
    v.reach("L", V((MX + 0.08, MS.WALL_Y - 0.81, 1.33)), out=0.9, back=0.1); v.grip("L", 0.5)
    v.look(-4, 0)
    light_apt(key_target=(MX, MS.WALL_Y - 0.9, 1.4))
    mk.camera((MX + 1.25, MS.WALL_Y - 2.3, 1.55), (MX - 0.05, MS.WALL_Y - 0.2, 1.5), lens=40, fstop=2.8, focus=1.7)
    finish("P1-02")


def s03():
    S = MS.apartment(obs=False)
    w = woman(); w.place((MX - 0.3, MS.WALL_Y - 0.78, 0), 90); w.stand(weight="L")
    ct = S["console_top"]
    w.reach("R", V((MX - 0.2, MS.WALL_Y - 0.42, ct + 0.18))); w.grip("R", 0.9)
    w.reach("L", V((MX - 0.05, MS.WALL_Y - 0.45, ct + 0.06))); w.grip("L", 0.7)
    w.look(18, -10)
    # bottle in her right hand, tilted to pour
    b, _ = mk.asset("wine_bottles_01", (MX - 0.15, MS.WALL_Y - 0.42, ct + 0.14), keep=["wine_bottles_01_bordeaux"], height=0.3)
    b.rotation_euler = (0, math.radians(-60), math.radians(90))
    v = visitor(); v.place((-0.9, -1.0, 0), 60); v.stand(weight="R"); v.look(0, 10)
    light_apt(key_target=(0, 0.6, 1.2))
    mk.camera((2.4, -2.4, 2.4), (-0.1, 0.9, 1.0), lens=26)
    finish("P1-03")


def s04():
    """Over White's shoulder: the woman stands right at the other side of the glass, checking her hair in the mirror."""
    S = MS.apartment()
    w = white(); seat_on(w, MX - 0.05, Y0 + 0.82, -90, lean=16); w.look(4, 0)
    wo = woman(); wo.place((MX + 0.05, MS.WALL_Y - 0.62, 0), 90); wo.stand(weight="R")
    hd = V((MX + 0.05, MS.WALL_Y - 0.62, 1.45))
    wo.reach("L", hd + V((0.1, 0.02, 0.0)), out=0.8, back=0.2)
    wo.look(-3, 0)
    light_apt(key_target=(MX, MS.WALL_Y - 0.6, 1.3)); light_obs(140)
    mk.area("her_key", (MX - 0.6, MS.WALL_Y - 1.6, 2.2), (MX, MS.WALL_Y - 0.6, 1.3), 1.0, 120, (1.0, 0.8, 0.55))
    mk.camera((MX + 0.62, Y0 + 1.28, 1.42), (MX - 0.02, MS.WALL_Y - 0.6, 1.32), lens=30, fstop=4.0, focus=1.9)
    finish("P1-04")


def s05():
    S = MS.apartment()
    light_apt(fig=False); light_obs(120)
    r = S["recorder"]; c = r.matrix_world.translation
    mk.spot("rec_key", c + V((-0.6, -0.2, 0.8)), c + V((0, 0, 0.17)), 35, (1.0, 0.8, 0.55), 25)
    mk.camera(c + V((-0.55, -0.12, 0.42)), c + V((0.0, 0.0, 0.16)), lens=40, fstop=5.6)
    finish("P1-05", "macro")


def s06():
    S = MS.apartment()
    f = S["frame2"]; c = f.matrix_world.translation
    mic, _ = PR.microphone("hidden_mic", (c.x + 0.27, MS.WALL_Y - 0.04, c.z + 0.02), rz=0)
    mic.rotation_euler = (math.radians(90), 0, 0)
    PR.cable("mic_cable", [V((c.x + 0.27, MS.WALL_Y - 0.03, c.z + 0.02)), V((c.x + 0.33, MS.WALL_Y - 0.015, c.z + 0.2)), V((c.x + 0.5, MS.WALL_Y - 0.012, 2.3))], r=0.0025)
    light_apt(fig=False)
    mk.spot("mic_kiss", (c.x + 1.0, MS.WALL_Y - 1.2, c.z + 0.9), (c.x + 0.27, MS.WALL_Y, c.z), 25, (1.0, 0.85, 0.65), 18)
    mk.camera((c.x + 0.85, MS.WALL_Y - 0.65, c.z + 0.12), (c.x + 0.2, MS.WALL_Y, c.z + 0.05), lens=50, fstop=2.0)
    finish("P1-06", "macro")


def s07():
    """The woman's hand (wrist and sleeve, no face) holds the dropper over the tumbler; one drop falls."""
    import poses as PP
    S = MS.apartment(obs=False)
    t = S["console_top"]
    gx, gy = MX - 0.32, MS.WALL_Y - 0.5
    w = woman(); w.place((gx + 0.12, gy - 0.42, 0), 90); w.stand(lean=8)
    w.reach("R", V((gx, gy, t + float(os.environ.get("WZ", "0.28")))), out=0.75, back=0.35, hand_dir=(0.0, -0.6, -1.0))
    import poses as PP0
    for f in (4, 5):                                  # ring + little finger curl in, index + middle pinch with the thumb
        for k in (1, 2, 3):
            w.h.rot(f"finger{f}-{k}.R", (1, 0, 0), 55)
    for f in (2, 3):
        for k, a in ((1, 35), (2, 40), (3, 25)):
            w.h.rot(f"finger{f}-{k}.R", (1, 0, 0), a)
    for k in (1, 2, 3):
        w.h.rot(f"finger1-{k}.R", (0, 0, -1), 28)
    palm = w.M @ PP.palm_point(w.h, "R")
    grip_pt = palm.lerp(w.M @ w.h.bone_tail("finger3-3.R"), 0.45)
    tip = V((grip_pt.x, grip_pt.y, t + 0.105))
    print("GRIP_ABOVE_TIP", grip_pt.z - tip.z)
    PR.pipette("dropper", tip)
    g = V((tip.x, tip.y, t))
    PR.tumbler("dosed", g, fill=0.5)
    PR.dropper_bottle("dbottle", (g.x - 0.12, g.y + 0.06, t))
    light_apt(fig=True, key_target=tuple(palm))
    mk.spot("drop_kiss", tip + V((-0.6, -0.6, 0.5)), tip, 40, (1.0, 0.9, 0.75), 12)
    mk.camera(g + V((0.42, -0.3, 0.08)), g + V((0, 0, 0.1)), lens=50, fstop=5.6)
    finish("P1-07", "macro")


def s08():
    S = MS.apartment(obs=False)
    v = visitor(); seat_on(v, -0.65, -1.5, 90, lean=8)
    t = S["table_top"]
    light_apt(key_target=(-0.55, -0.3, t + 0.1))
    mk.spot("glass_kiss", (-1.2, -0.9, t + 0.8), (-0.55, -0.3, t), 50, (1.0, 0.85, 0.6), 14)
    mk.spot("glass_back", (-0.6, 0.5, t + 0.35), (-0.55, -0.3, t + 0.05), 120, (1.0, 0.62, 0.25), 10)
    mk.camera((-0.2, -0.75, t + 0.14), (-0.55, -0.3, t + 0.05), lens=50, fstop=2.0)
    finish("P1-08", "macro")


def s09():
    S = MS.apartment(obs=False, door_open=0)
    # hallway light leaking under the door
    mk.plane("hall_glow", (-3.2, 1.0, 0.004), (0.3, 0.9), mk.emission("hall", (1.0, 0.7, 0.35), 18.0))
    mk.area("hall_light", (-3.6, 1.0, 0.4), (-3.0, 1.0, 0.0), 0.4, 30, (1.0, 0.7, 0.35))
    light_apt(fig=False, fill=180)
    mk.camera((-0.9, 0.0, 1.35), (-3.0, 1.0, 1.0), lens=35)
    finish("P1-09")


def s10(cut_to_obs=False):
    S = MS.apartment()
    mk.hide(["rwall", "apt_window", "obs_r", "skirt_r", "rail_r"])
    w = white(); seat_on(w, MX - 0.05, Y0 + 0.82, -90, lean=14)
    v = visitor(); wo = woman()
    seat_on(v, -0.65, -1.5, 90, lean=4); seat_on(wo, -0.05, -1.5, 90, lean=2)
    light_apt(key_target=(-0.3, -1.0, 1.0)); light_obs(160)
    mk.area("obs_top", (MX, Y0 + 0.7, 4.0), (MX, Y0 + 0.7, 0), 1.5, 120, mk.AMBER)
    mk.camera((6.4, 3.4, 4.6), (-0.2, 1.0, 0.6), lens=26)
    finish("P1-10")


def s11():
    S = MS.apartment(obs=False)
    v = visitor(); seat_on(v, -0.65, -1.5, 90, lean=4)
    wo = woman(); seat_on(wo, -0.05, -1.5, 90, lean=2)
    t = S["table_top"]
    light_apt(key_target=(-0.4, -1.4, 1.0))
    mk.camera((-1.25, -2.85, 1.05), (MX, MS.WALL_Y, 1.55), lens=30, fstop=4.0, focus=3.0)
    finish("P1-11")


def s12():
    S = MS.apartment()
    light_apt(fig=False); light_obs(150)
    mk.area("obs_top", (0, Y0 + 0.7, 2.5), (0, Y0 + 0.7, 0), 0.8, 30, (1.0, 0.65, 0.3))
    mk.camera((1.15, Y0 + 0.05, 1.35), (-0.6, Y0 + 1.0, 0.35), lens=22)
    finish("P1-12")


def s13():
    S = MS.apartment()
    light_apt(fig=False); light_obs(150)
    a = S["obs_ashtray"][0].location.copy()
    mk.spot("ash_kiss", a + V((0.4, -0.5, 0.6)), a, 25, (1.0, 0.75, 0.45), 15)
    mk.camera(a + V((-0.2, -0.24, 0.16)), a + V((0, 0, 0.015)), lens=55, fstop=2.8)
    finish("P1-13", "macro")


def desk_scene():
    S = MS.desk()
    mk.area("amber", (0.3, -1.2, 2.6), (0, 0, 0.8), 2, 120, mk.AMBER)
    return S


def badge(c, rz=0.0):
    """Generic gold agent's shield in an open leather wallet, a blank ID card opposite (no text, no insignia)."""
    gold = mk.mat("badge_gold", (0.85, 0.65, 0.3), 0.22, 1.0)
    lea = mk.tex_mat("brown_leather", 1.0, tint=(0.3, 0.2, 0.13))
    o = [mk.box("wallet_l", (-0.055, 0, 0.004), (0.1, 0.075, 0.008), lea, bevel=0.003),
         mk.box("wallet_r", (0.055, 0, 0.004), (0.1, 0.075, 0.008), lea, bevel=0.003),
         mk.box("id_card", (0.055, 0, 0.0095), (0.085, 0.055, 0.002), mk.mat("id_card", (0.8, 0.76, 0.66), 0.6), bevel=0.001)]
    sh = mk.lathe("shield", [(0.0, 0.0), (0.03, 0.0), (0.03, 0.004), (0.0, 0.004)], gold, (-0.055, 0, 0.008), seg=7)
    sh.scale = (1.0, 1.15, 1.0)
    st = mk.lathe("shield_star", [(0.0, 0.004), (0.015, 0.004), (0.015, 0.007), (0.0, 0.007)], gold, (-0.055, 0, 0.008), seg=5)
    o += [sh, st]
    return mk.group("badge", o, c, math.radians(rz))


def s14():
    S = desk_scene(); t = S["top"]
    PR.fed_badge("badge", (0.05, -0.1, t + 0.006), rz=-8)
    mk.spot("badge_kiss", (-0.25, -0.45, t + 0.55), (-0.05, -0.1, t), 160, (1.0, 0.85, 0.6), 8)
    mk.spot("badge_rim", (0.4, 0.3, t + 0.3), (0.05, -0.1, t), 30, (1.0, 0.7, 0.35), 10)
    mk.area("badge_spec", (0.05, 0.2, t + 0.25), (0.0, -0.1, t), 0.12, 2.5, (1.0, 0.92, 0.8))
    h, hm = mk.asset("ph_dummy", (0, 0, 0)) if False else (None, None)
    w = mk.Person("hatonly", sex="m", hat=True)
    # use just the hat: move it onto the desk, drop the man
    hat = w.hat; mw = hat.matrix_world.copy()
    hat.parent = None; hat.modifiers.clear(); hat.matrix_world = mw
    lo, hi = mk.dims([hat])
    hat.location += V((-0.35, 0.12, t + 0.004)) - V(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    mk.STATE["figs"].remove(w)
    for o in w.h.parts + [w.h.arm]:
        if o is not hat:
            bpy.data.objects.remove(o, do_unlink=True)
    PR.paper_sheet("casefile", (0.35, 0.05, t + 0.008), 0.24, 0.31, rot=(0, 0, 0.15), col=(0.75, 0.62, 0.42))
    mk.camera((-0.02, -0.33, t + 0.14), (-0.005, -0.1, t + 0.008), lens=60, fstop=8.0)
    finish("P1-14", "macro")


def s15():
    S = MS.street()
    w = white(hat=True); w.place((-0.6, -1.9, 0), 25); w.walk(0.3, stride=18)
    light_street()
    mk.fig_lights((-0.2, -1.6, 1.0), key_from=(-1.5, -2.5, 2.5), rim_from=(1.5, 2.0, 2.0), key=150, rim=220)
    mk.camera((-3.6, -4.6, 1.1), (0.2, -1.0, 1.9), lens=26)
    finish("P1-15")


def s16():
    S = desk_scene(); t = S["top"]
    PR.banknote_bundle("cash", (0.0, -0.08, t + 0.006), rz=-15, n=2)
    PR.banknote_bundle("cash2", (0.17, -0.02, t + 0.006), rz=10, n=1)
    env = mk.box("envelope", (-0.2, 0.02, t + 0.009), (0.24, 0.11, 0.006), mk.mat("manila", (0.72, 0.55, 0.3), 0.75), rot=(0, 0, 0.3), bevel=0.002)
    mk.camera((0.38, -0.42, t + 0.18), (0.02, -0.04, t + 0.02), lens=55, fstop=2.0)
    finish("P1-16", "macro")


def s17():
    S = MS.street()
    light_street()
    mk.camera((1.0, -6.5, 1.2), (1.6, 0.0, 5.8), lens=22)
    finish("P1-17")


def s18():
    S = MS.street(lit_windows=True)
    light_street()
    # the right bay of the second floor becomes a real window: clear glass, a translucent blind, the couple behind it
    for o in bpy.data.objects:
        if o.name.startswith("bay01_glass"):
            o.data.materials.clear(); o.data.materials.append(mk.glass("clear_win", (0.9, 0.92, 0.9), 0.02))
        if o.name.startswith("bay01_blind"):
            o.hide_render = True
    bl = mk.mat("blind_trans", (0.95, 0.85, 0.65), 0.6)
    p = bl.node_tree.nodes["Principled BSDF"]; p.inputs['Transmission Weight'].default_value = 0.85; p.inputs['Roughness'].default_value = 0.9
    mk.box("bay01_sheer", (2.0, -0.6, 4.95), (1.15, 0.01, 1.3), bl)
    PR.table_lamp("win_lamp", (2.25, -0.35, 4.05 + 0.75), on=True, energy=40)
    mk.area("room_back", (2.0, -0.03, 5.0), (2.0, -1.0, 4.9), 0.9, 2600, (1.0, 0.66, 0.32))
    mk.point("room_fill", (2.0, -0.35, 5.4), 120, (1.0, 0.7, 0.35))
    mk.camera((0.2, -7.5, 2.4), (2.0, -0.4, 4.7), lens=40)
    finish("P1-18")


def s19():
    S = MS.apartment(obs=False, door_open=100)
    mk.plane("hall_wall", (-4.3, 1.0, 1.3), (2.6, 3.0), mk.emission("hall_bright", (1.0, 0.72, 0.4), 2.0), rot=(0, math.radians(90), 0))
    wo = woman(); wo.place((-2.75, 1.0, 0), 0); wo.walk(0.15)
    v = visitor(hat=True); v.place((-3.55, 0.92, 0), 0); v.stand(weight="R")
    light_apt(key_target=(-2.8, 1.0, 1.2))
    mk.camera((-0.4, 0.35, 1.5), (-3.1, 1.0, 1.15), lens=30)
    finish("P1-19")


def s20(hot="visitor"):
    S = MS.apartment()
    v = visitor(); seat_on(v, -0.65, -1.5, 90, lean=4)
    wo = woman(); seat_on(wo, -0.05, -1.5, 90, lean=2)
    w = white(); seat_on(w, MX - 0.05, Y0 + 0.82, -90, lean=14)
    mk.commit()
    hotobjs = {"visitor": v.objects(), "visitor2": v.objects(), "glass": [o for o in bpy.data.objects if o.name.startswith("tumbler_t1")],
               "clock": list(S["clock"].children_recursive)}[hot]
    MS.explainerize(hot=hotobjs)
    mk.area("top", (0, 0, 9), (0, 0, 0), 8, 1600, (1, 1, 1))
    if hot == "visitor":
        mk.camera((-0.4, -1.1, 6.5), (-0.4, -0.6, 0), lens=40)
    elif hot == "visitor2":
        mk.camera((2.6, -4.6, 6.2), (-0.2, -0.2, 0.3), lens=32)
    elif hot == "glass":
        mk.camera((-0.45, -0.55, 3.2), (-0.45, -0.3, 0.4), lens=50)
    else:
        mk.camera((MX + 0.5, MS.WALL_Y - 1.6, 3.6), (MX + 0.4, MS.WALL_Y - 0.4, 0.8), lens=50)
    finish({"visitor": "P1-20", "visitor2": "P1-27", "glass": "P1-28x", "clock": "P1-29"}[hot], "explainer")


def s28():
    S = MS.apartment(obs=False)
    t = S["table_top"]
    g = V((-0.55, -0.3, t))
    light_apt(fig=False)
    mk.spot("glass_kiss", g + V((-0.7, 0.4, 0.7)), g, 60, (1.0, 0.85, 0.6), 12)
    mk.spot("glass_rim", g + V((0.5, 0.9, 0.4)), g, 40, (1.0, 0.6, 0.25), 12)
    mk.camera(g + V((0.05, -0.36, 0.07)), g + V((0, 0, 0.05)), lens=70, fstop=1.8)
    finish("P1-28", "macro")


def s21():
    S = MS.sf_map(); px, py = S["pin_xy"]
    mk.area("key", (-2, -8, 9), (0, 0, 0), 8, 1300, (0.85, 0.9, 1.0))
    mk.camera((1.0, -9.0, 8.5), (0.0, 0.5, 0), lens=30)
    finish("P1-21", "map")


def s22():
    S = MS.sf_map(); px, py = S["pin_xy"]
    mk.area("key", (px - 3, py - 4, 6), (px, py, 0), 6, 900, (0.85, 0.9, 1.0))
    mk.camera((px + 0.9, py - 2.6, 1.6), (px, py, 0.35), lens=35)
    finish("P1-22", "map")


def s23():
    S = MS.street()
    light_street()
    mk.camera((-6.5, -7.5, 0.4), (1.0, 0.0, 3.5), lens=20)
    finish("P1-23")


def s24():
    S = desk_scene(); t = S["top"]
    PR.ampoules("amp", (0.0, -0.05, t + 0.006), n=8, rz=-8)
    PR.ampoules("amp2", (0.06, 0.12, t + 0.006), n=6, rz=4)
    mk.spot("amp_kiss", (-0.4, -0.5, t + 0.5), (0, 0, t), 40, (1.0, 0.85, 0.65), 18)
    mk.camera((0.3, -0.42, t + 0.16), (0.0, -0.03, t + 0.04), lens=50, fstop=5.6)
    finish("P1-24", "macro")


def s25():
    S = MS.apartment(obs=False)
    v = visitor(); sat = seat_on(v, -0.65, -1.5, 90, lean=-4, hands=None)
    mouth = v.M @ (v.h.bone_head("head") + V((0, -0.11, -0.02)))
    v.reach("R", mouth + V((0.07, -0.02, -0.05)), out=1.0, back=0.1); v.grip("R", 0.85)
    PR.tumbler("drink", mouth + V((0.06, -0.06, -0.12)), fill=0.35)
    v.look(-14, 0)
    light_apt(key_target=(-0.65, -1.4, 1.2))
    mk.camera((-1.55, -2.45, 1.55), (-0.45, -1.3, 1.15), lens=35)
    finish("P1-25")


def s26():
    S = MS.street()
    v = visitor(hat=True); v.place((-3.6, -1.4, 0), 0); v.walk(0.25)
    wo = woman(); wo.place((-3.55, -1.95, 0), 0); wo.walk(0.75)
    light_street()
    mk.fig_lights((-3.6, -1.7, 1.0), key_from=(-1.0, -2.5, 2.5), rim_from=(1.5, 2.0, 2.0), key=160, rim=240)
    mk.camera((1.4, -4.6, 1.4), (-3.2, -1.4, 1.5), lens=28)
    finish("P1-26")


def s30():
    S = MS.apartment(obs=False)
    light_apt(fig=False)
    m = S["mirror"].matrix_world.translation
    mk.camera((MX + 0.55, MS.WALL_Y - 0.6, MS.MIRROR_Z0 + 1.0), (MX + 0.18, MS.WALL_Y - 0.03, MS.MIRROR_Z0 + 1.05), lens=40, fstop=4.0)
    finish("P1-30", "macro")


def s31():
    S = MS.apartment()
    light_apt(fig=False); light_obs(120)
    r = S["recorder"]; c = r.matrix_world.translation
    mk.camera(c + V((-0.42, 0.25, 0.42)), c + V((0.0, 0.0, 0.17)), lens=40, fstop=2.8)
    finish("P1-31", "macro")


def s32():
    S = MS.apartment()
    w = white(); seat_on(w, MX - 0.05, Y0 + 0.82, -90, lean=18); w.look(10, 0)
    v = visitor(); wo = woman()
    seat_on(v, -0.65, -1.5, 90, lean=4); seat_on(wo, -0.05, -1.5, 90, lean=2)
    light_apt(); light_obs(150)
    mk.camera((MX + 0.38, Y0 + 1.35, 1.6), (-0.35, -1.4, 0.85), lens=32, fstop=4.0, focus=3.6)
    finish("P1-32")


def s33():
    S = MS.apartment(obs=False)
    light_apt(fig=False)
    mk.camera((2.3, -2.4, 1.4), (-0.8, 0.4, 0.9), lens=24)
    finish("P1-33")


def s34():
    S = MS.apartment()
    mk.hide(["rwall", "apt_window", "obs_r", "skirt_r", "rail_r"])
    f = S["frame2"]; c = f.matrix_world.translation
    PR.cable("wall_run_", [V((c.x + 0.3, MS.WALL_Y + 0.075, 2.3)), V((MX - 0.5, MS.WALL_Y + 0.075, 2.4)), V((MX - 0.3, Y0 + 0.05, 1.0))], r=0.004,
             m=mk.mat("cable_hot", (0.78, 1.0, 0.0), 0.4, emit=(0.78, 1.0, 0.0), estr=3.0))
    w = white(); seat_on(w, MX - 0.05, Y0 + 0.82, -90, lean=14)
    light_apt(); light_obs(160)
    mk.area("obs_top", (MX, Y0 + 0.7, 4.0), (MX, Y0 + 0.7, 0), 1.5, 140, mk.AMBER)
    mk.camera((5.6, 4.6, 3.6), (0.2, 1.6, 1.0), lens=30)
    finish("P1-34")


def s35():
    S = MS.apartment(obs=False)
    v = visitor(hat=True); v.place((-2.42, 1.42, 0), 140); v.stand(weight="L")
    hook = V((-2.75 + 0.16 * math.cos(0.4 + math.pi / 2), 1.75 + 0.16 * math.sin(0.4 + math.pi / 2), 1.72))
    v.reach("R", hook + V((0.05, -0.05, 0.05))); v.grip("R", 0.6)
    v.look(-12, 10)
    light_apt(key_target=(-2.5, 1.5, 1.5))
    mk.camera((-0.9, -0.4, 1.5), (-2.55, 1.5, 1.45), lens=40)
    finish("P1-35")


def s36():
    S = MS.apartment(obs=False)
    v = visitor(); seat_on(v, -0.65, -1.5, 90, lean=-2, hands="lap")
    knot = v.M @ (v.h.bone_head("neck01") + V((-0.02, -0.1, -0.16)))
    v.reach("R", knot, out=0.6, back=0.3); v.grip("R", 0.7)
    v.look(-12, -10)
    light_apt(key_target=(-0.65, -1.4, 1.1))
    mk.camera((0.75, -0.55, 1.35), (-0.62, -1.5, 1.0), lens=36)
    finish("P1-36")


def s37():
    """Readable medium shot: the visitor seated, holding his half-finished glass on his knee."""
    S = MS.apartment(obs=False)
    v = visitor(); seat_on(v, -0.65, -1.5, 90, lean=4, hands="lap")
    import poses as PP
    v.reach("R", V((-0.48, -1.2, 0.74)), out=0.6, back=0.4, hand_dir=(0.0, -1.0, -0.2)); v.grip("R", 0.5)
    palm = v.M @ PP.palm_point(v.h, "R")
    PR.tumbler("held", palm + V((0.0, -0.02, -0.045)), fill=0.25)
    v.look(18, 0)
    light_apt(key_target=(-0.65, -1.4, 1.0))
    mk.spot("glass_kiss", palm + V((0.6, 0.5, 0.6)), palm, 60, (1.0, 0.8, 0.5), 12)
    mk.camera((0.9, -0.35, 1.4), (-0.62, -1.42, 0.95), lens=35, fstop=4.0)
    finish("P1-37")


def s38():
    S = MS.apartment()
    v = visitor(); seat_on(v, -0.4, -1.5, 90, lean=6)
    light_apt(key_target=(-0.4, -1.4, 1.1)); light_obs(100)
    mk.camera((MX, Y0 + 1.25, 1.62), (-0.4, -1.3, 0.95), lens=55, fstop=4.0)
    finish("P1-38")


def s39():
    S = MS.apartment(obs=False)
    v = visitor(); wo = woman()
    seat_on(v, -0.65, -1.5, 90, lean=4); seat_on(wo, -0.05, -1.5, 90, lean=2)
    light_apt(key_target=(-0.4, -1.4, 1.0))
    mk.camera((1.9, 0.7, 1.9), (-0.4, -1.35, 0.8), lens=28)
    finish("P1-39")


def s40():
    S = MS.apartment()
    w = white(); seat_on(w, MX - 0.05, Y0 + 0.82, -90, lean=14)
    light_apt(fig=False); light_obs(110)
    mk.camera((MX + 0.15, Y0 + 1.33, 1.95), (MX - 0.05, MS.WALL_Y, 1.4), lens=24)
    finish("P1-40")


SHOTS = {"P1-01": s01, "P1-02": s02, "P1-03": s03, "P1-04": s04, "P1-05": s05, "P1-06": s06, "P1-07": s07, "P1-08": s08,
         "P1-09": s09, "P1-10": s10, "P1-11": s11, "P1-12": s12, "P1-13": s13, "P1-14": s14, "P1-15": s15, "P1-16": s16,
         "P1-17": s17, "P1-18": s18, "P1-19": s19, "P1-20": lambda: s20("visitor"), "P1-21": s21, "P1-22": s22,
         "P1-23": s23, "P1-24": s24, "P1-25": s25, "P1-26": s26, "P1-27": lambda: s20("visitor2"), "P1-28": s28,
         "P1-29": lambda: s20("clock"), "P1-30": s30, "P1-31": s31, "P1-32": s32, "P1-33": s33, "P1-34": s34, "P1-35": s35,
         "P1-36": s36, "P1-37": s37, "P1-38": s38, "P1-39": s39, "P1-40": s40}

if __name__ == "__main__":
    sid = os.environ["SHOT"]
    mk.setup(res=(960, 540), spp=16)
    SHOTS[sid]()
