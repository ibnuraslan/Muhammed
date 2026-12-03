"""Part 4 storyboard shots."""
import math, random
import bpy
from mathutils import Vector as V
import tk as T
import tsets as TS
import sb_sets as SS
import exp as X
from sb import open_set
from sb_p1 import tsp, shd, mrg, stander, walker, torch, torch_pose, DUSK, MORN, star, bldg
from sb_p2 import lab, off, NIGHT, chain_scene
from sb_p3 import container, tape


def desk_papers(n=8, seed=1, area=((-0.3, 0.3), (0.5, 1.1)), z=0.772):
    rng = random.Random(seed); pm = T.mat("paper", (0.78, 0.76, 0.7), 0.85); mn = T.mat("manila", (0.6, 0.5, 0.3), 0.8)
    for i in range(n):
        x = rng.uniform(*area[0]); y = rng.uniform(*area[1])
        T.box("paper", (x, y, z + i * 0.002), (0.21, 0.297, 0.0015), pm if i % 3 else mn, rot=(0, 0, rng.uniform(-0.5, 0.5)))


def chair_back():
    for o in list(bpy.data.objects):
        if o.name.startswith("SchoolChair_01") and o.type == 'EMPTY' and o.parent is None:
            o.location.y += 0.3
    bpy.context.view_layer.update()


SEAT = lambda: dict(seat=T.seat_at(0.4, 2.0), fwd=0.04, feet_fwd=0.32)


def P4_01():
    off(); chair_back(); desk_papers()
    T.model("book_encyclopedia_set_01", (-0.2, 1.15, 0.77), 0, height=0.2)
    T.person("detective", None, -90, name="inv", seated=SEAT(),
             act=lambda st: (st.hand("L", (0.68, 1.12, 0.8), elbow=(0.8, 0.2, -0.6)), st.hand("R", (0.12, 1.12, 0.8), elbow=(0.8, 0.2, -0.6))))
    T.look((0.4, 1, 0.9), 4, **NIGHT)
    return dict(cams=[((2.4, -0.4, 1.4), (0.4, 1.0, 0.85), 32)])


def P4_02():
    off()
    mn = T.mat("manila", (0.6, 0.5, 0.3), 0.8)
    for i in range(10):
        T.box("folder_row", (-2.6 + i * 0.03, 1.55 + (0.18 if i == 6 else 0), 1.12), (0.012, 0.36, 0.26), mn)
    T.spot("drawer_light", (-2.2, 0.6, 1.8), (-2.45, 1.6, 1.12), 120, (1.0, 0.8, 0.5), 20)
    T.look((-2.5, 1.6, 1.1), 2, **NIGHT)
    return dict(cams=[((-2.1, 0.9, 1.35), (-2.5, 1.65, 1.15), 45, 2.0), ((1.8, -1.6, 1.6), (-2.4, 1.6, 1.0), 28)])


def P4_03():
    tsp(); TS.propane_truck((-3.2, -11.0, 0), 80, lights=False, name="fuel_truck")
    T.look((-2, -8, 1), 18, sun_e=2.0, sun_dir=(30, 150))
    return dict(cams=[((-16, -26, 7), (-2, -6, 1), 30)])


def P4_04():
    tsp(); stander("worker", (6.5, 8.0), 110, name="driver", look=(4.8, 11.0, 0.2))
    T.look((5, 9, 1), 8, sun_e=1.8, sun_dir=(30, 150))
    return dict(cams=[((8.6, 5.2, 1.9), (4.6, 11.0, 0.3), 40, 4.0), ((3.4, 9.6, 0.4), (5.0, 10.4, 0.15), 40, 2.8)])


def P4_05():
    off()
    for o in list(bpy.data.objects):
        if o.name.startswith("SchoolChair_01") and o.type == 'EMPTY' and o.parent is None and abs(o.location.y - 1.6) < 0.5:
            for c in list(o.children_recursive) + [o]:
                bpy.data.objects.remove(c, do_unlink=True)
    stander("official", (0.4, 1.68), 270, name="mgr", act=lambda st: st.hand("R", (0.2, 1.6, 1.65), elbow=(0.8, 0.1, -0.6)))
    T.look((0.4, 1.3, 1.1), 4, fill=0.3, moon=0.3)
    return dict(cams=[((-2.0, -0.6, 1.5), (0.4, 1.3, 1.2), 34), ((0.0, 0.1, 1.0), (-0.35, 0.55, 0.82), 50, 2.4)])


def P4_06():
    off()
    T.box("form", (0.35, 0.75, 0.774), (0.21, 0.297, 0.002), T.mat("paper", (0.78, 0.76, 0.7), 0.85))
    T.cyl("stamp", (0.4, 0.75, 0.83), 0.03, 0.1, T.mat("stamp_wood", (0.3, 0.2, 0.12), 0.6), verts=16)
    T.box("tray", (0.9, 0.95, 0.8), (0.3, 0.36, 0.06), T.mat("tray_black", (0.05, 0.05, 0.05), 0.5))
    T.spot("desk_pool", (0.1, 0.5, 1.6), (0.4, 0.8, 0.78), 120, (1.0, 0.72, 0.42), 30)
    T.look((0.5, 0.8, 0.8), 2, fill=0.5, moon=0.4)
    return dict(cams=[((0.05, 0.2, 1.0), (0.45, 0.8, 0.78), 45, 2.2), ((2.2, 0.0, 1.4), (0.5, 0.8, 0.8), 32)])


def P4_07():
    off()
    T.box("tray", (0.9, 0.95, 0.8), (0.3, 0.36, 0.06), T.mat("tray_black", (0.05, 0.05, 0.05), 0.5))
    T.box("form_in_tray", (0.9, 0.95, 0.835), (0.21, 0.297, 0.002), T.mat("paper", (0.78, 0.76, 0.7), 0.85))
    for o in list(bpy.data.objects):
        if o.type == 'LIGHT' and o.name.startswith("desk_lamp"):
            o.data.energy = 0.0
    T.look((0.9, 0.95, 0.8), 2, fill=0.08, moon=0.08)
    return dict(cams=[((0.2, -0.2, 1.3), (0.9, 0.95, 0.8), 40), ((2.6, -1.8, 1.5), (0.0, 1.5, 1.0), 26)])


def P4_08():
    tsp(); TS.propane_truck((-3.2, -11.0, 0), 80, lights=False, name="fuel_truck")
    walker("worker", (-0.5, -7.9), 200, 0.4, name="driver")
    T.look((-2, -9, 1), 10, sun_e=1.2, sun_dir=(10, 230))
    return dict(cams=[((2.6, -6.0, 1.6), (-2.2, -10.0, 1.3), 32)])


def P4_09():
    off(); chair_back()
    T.person("civil", None, -90, name="secretary", seated=SEAT(),
             act=lambda st: (st.hand("R", (0.12, 1.12, 0.8), elbow=(0.8, 0.2, -0.6)), st.hand("L", (0.68, 1.1, 0.8), elbow=(0.8, 0.2, -0.6))))
    T.look((0.4, 1.2, 0.9), 4, fill=0.3, moon=0.3)
    return dict(cams=[((2.6, 0.2, 1.3), (0.4, 1.2, 0.9), 32), ((0.6, 0.3, 1.0), (0.1, 0.85, 0.8), 50, 2.4)])


def warn_loop(hot_last=False):
    X.slab((10, 6))
    bldg("driver_office", (-3.4, -1.0, 0), 1.0, 0.8, 0.6, X.CLAY)
    bldg("fbi", (-1.0, 1.4, 0), 1.2, 0.9, 1.2, X.CLAY)
    bldg("epa", (1.6, 1.4, 0), 1.4, 0.9, 1.0, X.CLAY)
    star("sheriff", (3.4, -1.0, 0.0), 0.5, 0.12, X.CLAY)
    X.crematory((0.0, -1.6, 0), 0.05, hot=False)
    if hot_last:
        for o in bpy.data.objects:
            if o.name.startswith(("chimney", "chim_leg", "guy")) and o.type == 'MESH':
                o.data.materials.clear(); o.data.materials.append(X.HOT)
    if not hot_last:
        for a, b in (((-3.0, -0.7), (-1.3, 1.0)), ((-0.4, 1.4), (0.9, 1.4)), ((2.3, 1.1), (3.2, -0.6)), ((3.0, -1.1), (0.8, -1.6))):
            X.line(a, b, z=0.03)


def P4_10():
    warn_loop(False)
    return dict(cams=[((0, -4.8, 6.8), (0, 0.0, 0), 32)], clip=False)


def P4_11():
    warn_loop(True)
    return dict(cams=[((0.2, -3.4, 3.4), (0.0, -1.4, 0.1), 40)], clip=False)


def P4_12():
    off(); desk_papers(4, seed=3)
    T.model("office_notepads", (0.1, 0.65, 0.77), 10, height=0.04)
    T.model("stone_01", (0.1, 0.65, 0.81), 0, height=0.06)
    T.look((0.3, 0.8, 0.8), 2, **NIGHT)
    return dict(cams=[((-0.5, 0.0, 1.1), (0.15, 0.7, 0.8), 45, 2.4)])


def P4_13():
    tsp()
    TS.van((1.5, -8.0, 0), 90, color=(0.62, 0.62, 0.6), name="night_van")
    w = bpy.data.objects.get("win_glass")
    T.point("office_lit", (-9.2, -2.2, 1.6), 30, (1.0, 0.65, 0.3), soft=0.1)
    T.look((0, -5, 1), 14, fill=0.3, moon=0.4)
    return dict(cams=[((7.0, -19.0, 4.0), (-3.0, -5.0, 1.4), 30)])


def zone_scene(inspectors=False, families=False):
    X.slab((12, 7))
    pts = [(-3.6, 1.2), (-2.0, 2.0), (-3.0, -0.6), (-1.0, 0.4), (0.4, 1.8)]
    for (x, y) in pts:
        X.crematory((x, y, 0), 0.035)
    # the licensing zone: a #E3FF00 outline around the others
    import math as m
    for i in range(24):
        a0, a1 = i / 24 * 2 * m.pi, (i + 1) / 24 * 2 * m.pi
        c = (-1.6, 0.9); r = (2.9, 1.9)
        X.line((c[0] + r[0] * m.cos(a0), c[1] + r[1] * m.sin(a0)), (c[0] + r[0] * m.cos(a1), c[1] + r[1] * m.sin(a1)), z=0.02, r=0.02)
    X.crematory((3.6, -1.4, 0), 0.05)
    if inspectors:
        for i, (x, y) in enumerate(pts[:3]):
            X.figure("official", (x + 0.3, y - 0.4, 0), 90, scale=0.05, name=f"insp{i}")
    if families:
        X.funeral_home((2.2, 1.8, 0), 0.035); X.funeral_home((4.4, 1.2, 0), 0.035)
        for i, x in enumerate((1.6, 1.9)):
            X.figure("civil", (x, 0.9, 0), 90, scale=0.05, name=f"fam{i}")
        X.line((1.9, 1.1), (2.2, 1.5), z=0.02, r=0.015)
        X.line((2.4, 1.6), (3.4, -1.0), z=0.02, r=0.015); X.line((4.3, 0.9), (3.8, -1.0), z=0.02, r=0.015)


def P4_14():
    zone_scene()
    return dict(cams=[((0, -5.0, 7.0), (0, 0.2, 0), 34)], clip=False)


def P4_15():
    zone_scene(families=True)
    return dict(cams=[((3.0, -4.8, 4.6), (2.8, 0.1, 0), 32)], clip=False)


def P4_16():
    zone_scene(inspectors=True)
    return dict(cams=[((-1.6, -3.6, 4.8), (-1.2, 0.8, 0), 36)], clip=False)


def P4_17():
    tsp(); T.look((0, 0, 2), 14, **DUSK)
    return dict(cams=[((-12.0, -26.0, 1.6), (0.0, 0.0, 2.5), 50, 4.0), ((-6.0, -14.0, 1.6), (0.0, 0.0, 2.5), 40), ((-2.0, -30.0, 22.0), (0.0, -2.0, 0.0), 32)])


def P4_18():
    tsp()
    wood = T.mat("stake_wood", (0.45, 0.35, 0.2), 0.8); st = T.mat("string_w", (0.8, 0.78, 0.7), 0.7)
    for i in range(6):
        x = -4 + i * 2.0
        T.box("stake", (x, -5.0, 0.2), (0.04, 0.04, 0.4), wood)
    T.box("string", (1.0, -5.0, 0.36), (10, 0.004, 0.004), st)
    T.look((0, -5, 0.4), 6, **MORN)
    return dict(cams=[((-5.0, -5.6, 0.25), (2.0, -4.9, 0.25), 32, 2.8), ((7.0, -12.0, 3.4), (-1.0, -5.0, 0.4), 28)])


def P4_19():
    tsp()
    for i, (x, y) in enumerate(((-6, 16), (-4, 16.6), (-2, 16.1), (0, 16.8), (2, 16.3))):
        stander("tech", (x, y), 92, name=f"rec{i}", act=lambda st, x=x, y=y: st.hand("R", (x - 0.3, y + 0.55, 0.9), elbow=(0.7, 0.2, -0.8)))
        T.cyl(f"probe{i}", (x - 0.32, y + 0.7, 0.45), 0.01, 1.0, T.mat("probe_steel", (0.5, 0.5, 0.5), 0.3, 1.0), verts=6)
    T.look((-2, 16, 1), 10, **MORN)
    return dict(cams=[((-9, 11, 1.8), (-1.5, 16.6, 1.0), 28), ((3.0, 19.8, 1.5), (-3.0, 16.4, 0.7), 35)])


def P4_20():
    mrg()
    TS.van((8.0, -6.0, 0), 160, color=(0.65, 0.65, 0.62), name="command")
    for i, (x, y, hd) in enumerate(((4, -6, 120), (2.2, -7.5, 60), (-3.5, -6.8, 80), (1.2, -5.4, 200))):
        stander("tech" if i % 2 else "detective", (x, y), hd, name=f"m{i}")
    T.look((0, 0, 1), 16, fill=0.6, moon=0.5)
    return dict(cams=[((16, -18, 8), (0, 2, 0.5), 30)])


def P4_21():
    mrg(); T.look((-9, 3, 1.5), 10, fill=0.5, moon=0.4)
    return dict(cams=[((-5.0, -6.0, 1.6), (-9.0, 4.0, 2.0), 30)])


def P4_22():
    lab()
    T.box("evbag", (0.3, 1.2, 0.925), (0.25, 0.35, 0.01), T.mat("evbag_clear", (0.8, 0.8, 0.8), 0.1, trans=0.7))
    T.box("evlabel", (0.3, 1.1, 0.932), (0.18, 0.08, 0.002), T.mat("label_white", (0.75, 0.73, 0.68), 0.8))
    T.box("evseal", (0.3, 1.36, 0.933), (0.22, 0.02, 0.002), T.mat("seal_red", (0.5, 0.03, 0.02), 0.5))
    TS.tag("ev_tag", (0.5, 1.15, 0.93), 20)
    T.spot("ev_pool", (0.1, 0.8, 1.7), (0.3, 1.2, 0.93), 150, (1.0, 0.75, 0.45), 30)
    T.look((0.3, 1.2, 0.95), 2, fill=0.4, moon=0.35)
    return dict(cams=[((0.35, 0.45, 1.45), (0.33, 1.2, 0.93), 40, 2.8), ((2.0, -1.0, 1.6), (0.0, 1.3, 0.95), 30)])


def P4_23():
    mrg()
    for o in list(bpy.data.objects):
        if o.name.startswith("flood_lights") and "cable" in o.name:
            bpy.data.objects.remove(o, do_unlink=True)
    stander("tech", (-2.2, -3.2), 90, name="w", act=lambda st: (st.hand("R", (-2.0, -2.55, 0.95), elbow=(0.7, 0.2, -0.8)), st.hand("L", (-2.4, -2.55, 0.95), elbow=(0.7, 0.2, -0.8))))
    T.look((-2.2, -2, 1), 4, fill=0.4, moon=0.3)
    return dict(cams=[((-0.2, -5.0, 1.5), (-2.2, -2.0, 0.9), 34), ((-3.9, -2.3, 1.0), (-3.2, -1.4, 0.75), 50, 2.4)])


def board(loc, cols=12, rows=6, filled=(), name="wb"):
    x, y, z = loc
    T.box(name, (x, y, z), (3.2, 0.04, 1.6), T.mat("wb_white", (0.75, 0.75, 0.72), 0.3), bevel=0.01)
    ln = T.mat("wb_line", (0.15, 0.15, 0.15), 0.6)
    for i in range(cols + 1):
        T.box(name + "_v", (x - 1.5 + i * 3.0 / cols, y - 0.025, z), (0.006, 0.002, 1.5), ln)
    for j in range(rows + 1):
        T.box(name + "_h", (x, y - 0.025, z - 0.75 + j * 1.5 / rows), (3.0, 0.002, 0.006), ln)
    mk = T.mat("wb_mark", (0.05, 0.1, 0.3), 0.6)
    for (i, j) in filled:
        T.box(name + "_m", (x - 1.5 + (i + 0.5) * 3.0 / cols, y - 0.026, z - 0.75 + (j + 0.5) * 1.5 / rows), (0.14, 0.002, 0.05), mk)


def P4_24():
    mrg(); board((2.5, -6.5, 1.3), filled=[(0, 5), (1, 5), (3, 5), (0, 4), (6, 5)])
    T.box("wb_leg", (2.5, -6.5, 0.4), (3.0, 0.05, 0.05), T.mat("steel_pole", (0.5, 0.5, 0.48), 0.4, 1.0))
    T.look((2.5, -6.5, 1.3), 4, fill=0.5, moon=0.4)
    return dict(cams=[((1.0, -9.2, 1.5), (2.6, -6.5, 1.3), 34), ((4.8, -9.4, 0.9), (2.2, -6.5, 1.35), 30)])


def P4_25():
    mrg()
    for i, (x, hd) in enumerate(((-3.2, 0), (1.4, 180))):
        stander("tech", (x, 0.4), hd, name=f"ex{i}")
    T.look((-1, 0, 1), 6, fill=0.45, moon=0.35)
    return dict(cams=[((0.0, -4.6, 2.6), (-1.0, 0.6, 0.7), 30)])


def P4_26():
    lab()
    TS.body_bag("tagbag", (0.2, 1.3, 0), 0, L=1.9, z0=0.93)
    band = T.mat("band_white", (0.72, 0.74, 0.76), 0.5)
    T.box("wristband", (0.53, 0.55, 0.933), (0.24, 0.022, 0.002), band, rot=(0, 0, 0.35), bevel=0.0008)
    T.box("wb_label", (0.5, 0.54, 0.935), (0.06, 0.03, 0.002), T.mat("label_white", (0.85, 0.83, 0.78), 0.8), rot=(0, 0, 0.35))
    for k in range(5):
        T.cyl("wb_hole", (0.6 + k * 0.015 * 0.94, 0.575 + k * 0.015 * 0.34, 0.934), 0.002, 0.003, T.mat("hole_dark", (0.05, 0.05, 0.05), 0.5), verts=8)
    T.spot("band_warm", (0.5, 0.3, 1.5), (0.45, 0.55, 0.94), 220, (1.0, 0.7, 0.4), 30)
    T.look((0.3, 1.0, 0.95), 2.5, fill=0.35, moon=0.3)
    return dict(cams=[((0.78, 0.22, 1.18), (0.42, 0.55, 0.94), 45, 3.2)])


def P4_27():
    mrg(); T.look((-2.2, 1.2, 1), 4, fill=0.3, moon=0.25)
    return dict(cams=[((-2.3, -0.3, 1.25), (-2.2, 1.2, 0.85), 40, 2.4)])


def P4_28():
    off(); chair_back()
    T.person("civil", None, -90, name="relA", seated=SEAT(),
             act=lambda st: st.hand("R", (0.25, 1.12, 0.8), elbow=(0.8, 0.2, -0.6)))
    desk_papers(3, seed=5)
    T.look((0.4, 1.2, 0.9), 4, fill=0.3, moon=0.3)
    return dict(cams=[((-1.8, -0.6, 1.5), (0.4, 1.2, 0.9), 30)])


def P4_29():
    lab()
    T.box("lightbox", (0, 2.9, 1.6), (1.4, 0.06, 0.6), T.emission("lightbox_e", (0.9, 0.95, 1.0), 6.0))
    for i in range(4):
        x0 = -0.5 + i * 0.33
        T.box("xray", (x0, 2.86, 1.6), (0.3, 0.01, 0.4), T.mat("xray_film", (0.05, 0.06, 0.07), 0.2, alpha=0.8))
        tooth = T.mat("xray_tooth", (0.55, 0.57, 0.6), 0.4)
        for row, zc in ((1, 1.68), (-1, 1.52)):
            for k in range(8):
                a = (k - 3.5) / 3.5
                T.box("xray_t", (x0 + a * 0.11, 2.854, zc - row * 0.04 * a * a), (0.022, 0.004, 0.05), tooth, bevel=0.006)
    T.look((0, 2.8, 1.6), 3, fill=0.2, moon=0.2)
    return dict(cams=[((-0.9, 1.9, 1.55), (0.0, 2.9, 1.6), 40, 2.4)])


def P4_30():
    lab()
    desk_papers(4, seed=7, area=((-0.6, 0.4), (1.1, 1.5)), z=0.922)
    stander("tech", (-0.1, 0.55), 90, name="examiner", look=(-0.1, 1.3, 0.92),
            act=lambda st: (st.hand("R", (0.15, 1.1, 0.95), elbow=(0.7, 0.2, -0.8)), st.hand("L", (-0.35, 1.1, 0.95), elbow=(0.7, 0.2, -0.8))))
    T.look((0, 1, 1), 4, fill=0.3, moon=0.3)
    return dict(cams=[((1.8, -0.8, 1.6), (-0.1, 1.1, 1.0), 34), ((1.2, 0.2, 1.8), (-0.1, 1.25, 0.95), 32)])


def P4_31():
    X.slab((6, 4))
    T.box("exp_folder", (-1.6, 0.2, 0.02), (0.6, 0.8, 0.04), X.CLAY, bevel=0.01)
    T.box("exp_folder2", (-1.5, 0.15, 0.06), (0.6, 0.8, 0.04), X.CLAY, bevel=0.01, rot=(0, 0, 0.15))
    T.box("exp_film", (-1.6, -0.8, 0.02), (0.5, 0.35, 0.01), X.CLAY, bevel=0.005)
    X.figure("civil", (-2.2, 0.9, 0), 0, scale=0.45, name="famfig")
    TS.body_bag("exp_bag", (1.5, 0.0, 0), 90, L=1.9, z0=0.02)
    for o in bpy.data.objects:
        if o.name.startswith("exp_bag") and o.type == 'MESH':
            o.data.materials.clear(); o.data.materials.append(X.CLAY)
    TS.tag("exp_tag", (1.5, -0.85, 0.08), accent=True); bpy.data.objects["exp_tag"].scale = (2, 2, 2)
    X.line((-1.2, 0.0), (0.9, 0.0), z=0.03)
    return dict(cams=[((0, -3.6, 3.6), (0, 0.1, 0.1), 34), ((1.2, -2.8, 1.5), (-0.3, 0.3, 0.25), 32)], clip=False)


# ---- hub v2: no more than two explainer shots in a row; these second shots are cinematic
def P4_10b():
    from sb_p3 import fhx
    fhx()
    names = set()
    for o in bpy.data.objects:
        if o.name.startswith("hearse") and o.parent is None:
            names |= {c.name for c in o.children_recursive} | {o.name}
    for n in names:
        if n in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
    TS.patrol_car((-5.0, -5.5, 0), 15, lights_on=False, name="sheriff_car")
    T.cyl("lot_pole", (-7.5, -3.5, 3.0), 0.07, 6.0, T.mat("pole_grey", (0.3, 0.3, 0.3), 0.5, 0.8), verts=12)
    T.spot("lot_light", (-7.3, -3.6, 5.9), (-5.0, -5.5, 0.0), 1500, (1.0, 0.8, 0.55), 70, 0.5)
    T.look((-3, -3, 1.5), 12, fill=0.3, moon=0.35)
    return dict(cams=[((-13.0, -14.0, 1.6), (-3.0, -1.0, 2.2), 30)])


def P4_11b():
    tsp(); T.look((0, 0, 2), 14, **DUSK)
    return dict(cams=[((-6.5, -24.0, 1.3), (0.0, -2.0, 2.5), 35, 6.0)])


def file_cabinet(x, y, open_k=None, name="fcab"):
    """A four-drawer steel filing cabinet against the +x wall (fronts facing -x): drawer fronts, pull handles,
    label holders; open_k pulls one drawer out with hanging folders in it."""
    body = T.mat("cab_steel", (0.42, 0.44, 0.43), 0.45, 0.5); dk = T.mat("cab_dark", (0.08, 0.08, 0.08), 0.5)
    chrome = T.mat("chrome", (0.6, 0.58, 0.55), 0.25, 1.0); mn = T.mat("manila", (0.6, 0.5, 0.3), 0.8)
    W, D, H = 0.47, 0.62, 1.32
    T.box(name, (x + D / 2, y, H / 2), (D, W, H), body, bevel=0.01)
    for k in range(4):
        z = 0.2 + k * 0.315; dx = -0.42 if k == open_k else 0.0
        T.box(name + "_front", (x - 0.012 + dx, y, z), (0.025, W - 0.03, 0.29), body, bevel=0.006)
        T.box(name + "_pull", (x - 0.04 + dx, y, z + 0.06), (0.02, 0.14, 0.025), chrome, bevel=0.006)
        T.box(name + "_label", (x - 0.027 + dx, y, z + 0.1), (0.004, 0.08, 0.04), T.mat("label_white", (0.75, 0.73, 0.68), 0.8))
        if k == open_k:
            T.box(name + "_drawer", (x + dx / 2 + 0.0, y, z - 0.02), (0.42, W - 0.06, 0.25), dk)
            for f in range(14):
                T.box(name + "_folder", (x - 0.38 + f * 0.028, y, z + 0.06), (0.008, W - 0.1, 0.24 - (f % 3) * 0.02), mn)
    T.box(name + "_toe", (x + 0.05, y, 0.03), (0.06, W - 0.04, 0.06), dk)


def P4_14b():
    off()
    for k, y in enumerate((-0.9, -0.42, 0.06, 0.54)):
        file_cabinet(2.86, y, open_k=2 if k == 2 else None, name=f"fcab{k}")
    T.spot("cab_light", (1.0, -1.2, 2.5), (2.8, -0.2, 0.9), 300, (1.0, 0.8, 0.55), 40, 0.5)
    T.look((2.5, -0.2, 1.0), 3, fill=0.35, moon=0.3)
    return dict(cams=[((0.6, -2.0, 1.35), (2.8, -0.1, 0.85), 32)])


def P4_15b():
    from sb_p2 import counter
    x, y = counter()
    stander("official", (x + 0.2, y + 0.75), -90, name="director", look=(x, y - 0.8, 1.5))
    for i, (dx, role) in enumerate(((-0.4, "civil"), (0.2, "civil"))):
        stander(role, (x + dx, y - 0.85), 90, name=f"fam{i}", look=(x + 0.2, y + 0.75, 1.5))
    T.look((x, y, 1.1), 4, fill=0.4, moon=0.3)
    return dict(cams=[((x - 1.0, y - 3.4, 1.65), (x + 0.15, y + 0.3, 1.3), 34)])


def P4_16b():
    tsp(); T.look((0, -20, 1), 14, **MORN)
    return dict(cams=[((-2.5, -36.0, 0.45), (-4.0, -12.0, 1.2), 35)])
