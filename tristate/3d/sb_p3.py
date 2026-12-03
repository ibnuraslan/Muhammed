"""Part 3 storyboard shots."""
import math
import bpy
import numpy as np
from mathutils import Vector as V
import tk as T
import tsets as TS
import sb_sets as SS
import exp as X
from sb import open_set
from sb_p1 import tsp, hom, shd, fun, mrg, stander, walker, torch, torch_pose, DUSK, MORN
from sb_p2 import kit, lab, off, gar, NIGHT, chain_scene


def por():
    return open_set("POR", SS.build_POR)


def cre():
    return open_set("CRE", SS.build_CRE)


def build_FHX():
    """Small-town funeral home exterior (Cleveland, TN): two-storey brick front, white portico with four columns, lamps,
    lawn, a parked hearse, street trees."""
    TS.ground(80, (0, -6), None, a="leafy_grass", disp=0.05, sub=5)
    brick = T.tex("brick_wall_02", scale=0.6, name="fh_brick"); white = T.mat("fh_white", (0.72, 0.7, 0.66), 0.5)
    T.box("fh_body", (0, 6, 3.6), (16, 10, 7.2), brick)
    T.box("fh_roof", (0, 6, 7.4), (16.6, 10.6, 0.4), T.mat("fh_roof", (0.08, 0.08, 0.09), 0.6))
    T.box("fh_portico", (0, 0.4, 6.0), (7, 1.8, 0.5), white)
    for x in (-2.7, -0.9, 0.9, 2.7):
        T.cyl("fh_col", (x, -0.2, 2.9), 0.22, 5.8, white, verts=24)
    T.box("fh_door", (0, 0.97, 1.3), (1.6, 0.06, 2.6), T.tex("dark_wooden_planks", scale=1, name="door_wood"))
    for x in (-5.5, -3.8, 3.8, 5.5):
        for z in (1.6, 5.0):
            T.box("fh_win", (x, 0.97, z), (1.0, 0.05, 1.5), T.emission("fh_win_e", (1.0, 0.65, 0.32), 2.0))
    for x in (-1.2, 1.2):
        T.point("fh_lamp", (x, 0.6, 2.8), 30, (1.0, 0.68, 0.35), soft=0.1)
    TS.hearse((7.5, -3.0, 0), 180, rear_open=0.0)
    T.box("walk", (0, -4, 0.02), (2.0, 9, 0.04), T.tex("concrete_pavement", scale=0.6, name="walk"))
    TS.forest((0, 6), 14, 40, 30, seed=41, under=0.2)


def fhx():
    return open_set("FHX", build_FHX)


def build_HSE():
    """The Akers' house in Tennessee at dusk: one-storey brick ranch, lit window, lawn with autumn leaves, a big oak-like
    tree (pines + shrubs from the vegetation cache), mailbox."""
    TS.ground(80, (0, -4), None, a="leafy_grass", disp=0.05, sub=5)
    brick = T.tex("brick_wall_04", scale=0.6, name="hse_brick")
    T.box("hse_body", (0, 5, 1.5), (14, 8, 3.0), brick)
    for s in (-1, 1):
        T.box("hse_roof", (0, 5 + s * 2.2, 3.7), (14.8, 4.9, 0.12), T.tex("clay_roof_tiles_02", scale=0.5, tint=(0.3, 0.28, 0.25), name="shingle"),
              rot=(math.radians(-24 * s), 0, 0))
    T.box("hse_win", (-3.2, 0.97, 1.5), (1.6, 0.05, 1.2), T.emission("hse_win_e", (1.0, 0.62, 0.3), 2.5))
    T.box("hse_win2", (3.6, 0.97, 1.5), (1.6, 0.05, 1.2), T.mat("hse_win_dark", (0.02, 0.02, 0.02), 0.1, coat=1))
    T.box("hse_door", (0.6, 0.97, 1.1), (1.0, 0.06, 2.1), T.tex("dark_wooden_planks", scale=1, name="door_wood"))
    T.model("planter_box_02", (-3.2, 0.4, 0), 0, height=0.4)
    TS.forest((0, 4), 10, 40, 40, seed=51, under=0.5)


def hse():
    return open_set("HSE", build_HSE)


def P3_01():
    hse(); T.look((0, 1, 1.5), 12, sun_e=1.2, sun_dir=(6, 250))
    return dict(cams=[((-8.0, -11.0, 1.7), (-1.0, 2.0, 1.6), 30)])


def P3_02():
    open_set("HOS", SS.build_HOS); T.look((0, 0, 1.2), 8, fill=0.3, moon=0.2)
    return dict(cams=[((0.3, -7.5, 1.6), (-0.2, 3.0, 1.1), 26), ((-0.8, -4.0, 1.5), (1.4, 1.5, 1.1), 35)])


def P3_03():
    fun()
    T.person("official", None, -90, name="director", seated=dict(seat=T.seat_at(11.0, 1.75)))
    for i, x in enumerate((10.4, 11.6)):
        T.person("civil" if i else "official", None, 90, name=f"akers{i}", seated=dict(seat=(x, -0.42, 0.47)))
    T.look((11, 0.6, 0.9), 5, fill=0.3, moon=0.25)
    return dict(cams=[((9.0, -2.4, 1.5), (11.0, 0.4, 0.85), 30)])


def P3_04():
    fhx(); T.look((0, 0, 2), 12, sun_e=0.8, sun_dir=(4, 250))
    return dict(cams=[((5.5, -14.0, 1.6), (0.0, 1.0, 3.0), 30)])


def P3_05():
    from sb_p1 import P1_37
    P1_37(); return dict(cams=[((11.6, 0.2, 0.9), (11.18, 0.46, 0.775), 50, 2.0)], luma=(12, 20))


def P3_06():
    fun()
    T.person("official", None, 90, name="father", seated=dict(seat=T.seat_at(10.4, -0.42)))
    T.person("civil", None, 90, name="mother", seated=dict(seat=T.seat_at(11.6, -0.42)),
             act=lambda st: st.hand("R", (11.42, 0.18, 0.8), elbow=(0.8, 0.2, -0.6)))
    T.look((11, 0.2, 0.9), 4, fill=0.3, moon=0.25)
    return dict(cams=[((13.3, 0.2, 1.05), (11.0, 0.0, 0.85), 38, 2.8), ((11.4, 0.05, 1.0), (11.3, 0.42, 0.78), 55, 2.2)])


def p3_map_road():
    X.slab((10, 7))
    X.funeral_home((-2.5, 2.2, 0), 0.06)
    X.crematory((2.4, -2.0, 0), 0.06)
    X.road((-2.5, 1.4), (-2.5, -0.4)); X.road((-2.5, -0.4), (1.6, -0.4)); X.road((1.6, -0.4), (1.6, -1.4))
    for (x, y) in ((0, 1.5), (-0.6, -1.6), (3.6, 0.6), (-4, -0.8)):
        TS.tree((x, y), 1.0, x * 50, var=int(abs(x) * 3) % 6)
    X.restyle_instances()


def P3_07():
    p3_map_road(); X.hearse((-0.4, -0.4, 0), 0.06, hot=True)
    X.line((-2.5, 1.2), (-2.5, -0.4), z=0.02); X.line((-2.5, -0.4), (-0.6, -0.4), z=0.02)
    return dict(cams=[((-0.5, -5.0, 6.5), (0, 0, 0), 32)], luma=(20, 32), clip=False)


def P3_08():
    p3_map_road(); X.box((-1.0, -0.4, 0.0), 0.16, hot=True)
    X.line((1.6, -1.2), (1.6, -0.4), z=0.02); X.line((1.6, -0.4), (-0.8, -0.4), z=0.02)
    return dict(cams=[((-0.5, -5.0, 6.5), (0, 0, 0), 32)], luma=(20, 32), clip=False)


def container(loc, rz=0.0, name="container"):
    """The temporary cremains container: black plastic box with a blank paper label."""
    x, y, z = loc
    T.box(name, (x, y, z + 0.11), (0.2, 0.14, 0.22), T.mat("black_plastic", (0.02, 0.02, 0.022), 0.4, coat=0.3), bevel=0.008,
          rot=(0, 0, math.radians(rz)))
    T.box(name + "_label", (x, y - 0.071, z + 0.12), (0.1, 0.002, 0.06), T.mat("label_paper", (0.7, 0.68, 0.62), 0.8),
          rot=(0, 0, math.radians(rz)))


def P3_09():
    por(); container((-0.6, 0.35, 1.0))
    for i, x in enumerate((-2.15, -1.45)):
        T.person("official" if i == 0 else "civil", None, -90, name=f"ak{i}", seated=dict(seat=T.seat_at(x, 0.42), floor=0.5))
    T.look((-1.5, 0.3, 1.2), 5, sun_e=0.6, sun_dir=(5, 240))
    return dict(cams=[((1.2, -3.6, 1.9), (-1.4, 0.4, 1.3), 32)])


def P3_10():
    por(); container((-0.6, 0.35, 1.0))
    T.look((-0.6, 0.35, 1.1), 2, sun_e=0.5, sun_dir=(5, 240))
    return dict(cams=[((-0.25, -0.25, 1.2), (-0.6, 0.35, 1.11), 55, 2.0), ((2.0, -3.6, 1.8), (-1.0, 0.4, 1.1), 30)])


def tape(points, z=0.95, name="tape"):
    """Crime-scene tape: a flat ribbon (curve with extrude) sagging between wooden stakes."""
    tm = T.mat("tape_yel", (0.75, 0.62, 0.05), 0.5)
    wood = T.mat("stake_wood", (0.35, 0.27, 0.16), 0.8)
    pts = []
    for p in points:
        T.box(name + "_stake", (p[0], p[1], TS.ground_z(*p) + z / 2 + 0.05), (0.05, 0.05, z + 0.1), wood)
    for a, b in zip(points, points[1:]):
        A = V((*a, TS.ground_z(*a) + z)); B = V((*b, TS.ground_z(*b) + z))
        for k in range(12):
            t = k / 12; pts.append(A.lerp(B, t) - V((0, 0, 0.1 * 4 * t * (1 - t))))
    pts.append(V((*points[-1], TS.ground_z(*points[-1]) + z)))
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.extrude = 0.035; cu.twist_mode = 'Z_UP'
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new(name, cu); T.link(o); cu.materials.append(tm)
    return o


def P3_11():
    tsp()
    for i, (x, y, rz) in enumerate(((-4.5, -12, 70), (-8, -17, 78))):
        TS.patrol_car((x, y, 0), rz, name=f"patrol{i}")
    tape([(-8, -5), (-2, -6.5), (4, -6.0), (10, -4.5)])
    T.look((-2, -6, 1), 16, **MORN)
    return dict(cams=[((-14, -22, 6), (-1, -4, 1), 30)])


def P3_12():
    tsp(); tape([(-4.0, -7.8), (-1.6, -8.3), (0.8, -8.0)], z=1.0)
    T.look((-2, -8, 1), 6, **MORN)
    return dict(cams=[((-2.9, -9.3, 1.05), (-1.6, -8.25, 0.95), 45, 2.8), ((-4.6, -13.0, 1.6), (0.5, -3.0, 1.8), 30)])


def P3_13():
    cre(); T.look((0.8, 1.2, 1.2), 6, fill=0.25, moon=0.2)
    T.spot("door_key", (-2.6, -0.4, 2.6), (-0.98, 1.2, 1.2), 900, (1.0, 0.85, 0.65), 35, 0.6)
    return dict(cams=[((-3.6, -2.4, 1.5), (0.0, 1.2, 1.2), 26), ((3.8, -2.8, 1.6), (0.8, 1.2, 1.6), 30), ((-2.8, -2.6, 3.3), (0.8, 1.2, 1.5), 28)])


def P3_14():
    tsp(); walker("worker", (-3.6, -5.5), 160, 0.3, name="marsh")
    T.look((-4, -5, 1), 8, **MORN)
    return dict(cams=[((0.6, -10.2, 1.6), (-4.6, -4.0, 1.2), 30), ((-2.4, -7.4, 1.6), (-3.6, -5.5, 1.3), 45, 2.8)])


def P3_15():
    tsp()
    T.box("sign_board", (-8.0, -2.88, 2.1), (2.2, 0.04, 0.6), T.mat("sign_white", (0.62, 0.6, 0.55), 0.6))
    T.look((-8, -3, 1.5), 8, **MORN)
    return dict(cams=[((-5.4, -8.4, 1.6), (-8.0, -2.9, 1.8), 34), ((-6.0, -6.5, 1.7), (-7.3, -2.8, 1.6), 35)])


def P3_16():
    tsp(); TS.van((-10.0, -42, 0), 100, color=(0.3, 0.12, 0.08), name="pickup")
    T.look((-6, -40, 1), 18, sun_e=1.5, sun_dir=(10, 230))
    return dict(cams=[((8, -58, 7), (-8, -38, 1), 30), ((-14.0, -46.0, 1.4), (-10.0, -42.0, 1.0), 35)])


def P3_17():
    por(); T.look((1.8, 0.3, 1.0), 4, sun_e=0.5, sun_dir=(5, 240))
    return dict(cams=[((3.6, -3.4, 1.4), (1.6, 0.4, 1.0), 34), ((0.0, -6.0, 2.2), (0.0, 1.0, 1.6), 30)])


def P3_18():
    gar()
    a = stander("official", (0.62, -2.7), 0, name="director", act=lambda st: st.hand("R", (1.03, -2.75, 1.05), elbow=(0.8, 0.2, -0.7)))
    b = stander("worker", (1.48, -2.62), 180, name="marsh", act=lambda st: st.hand("R", (1.07, -2.6, 1.05), elbow=(0.8, 0.2, -0.7)))
    T.look((1.05, -2.6, 1), 5, fill=0.3, moon=0.3)
    return dict(cams=[((1.05, -4.4, 1.25), (1.05, -2.65, 1.05), 45, 2.8), ((-3.4, -3.8, 1.6), (1.0, -1.0, 1.0), 26)])


def P3_19():
    off()
    for o in list(bpy.data.objects):
        if o.name.startswith("SchoolChair_01") and o.type == 'EMPTY' and o.parent is None:
            o.location.y += 0.3
    T.model("dining_chair_02", (0.4, -0.05, 0), 180, height=0.95)
    T.person("detective", None, -90, name="inv", seated=dict(seat=T.seat_at(0.4, 2.0), fwd=0.04, feet_fwd=0.32))
    T.person("worker", None, 90, name="marsh", seated=dict(seat=T.seat_at(0.4, -0.08), fwd=0.1))
    T.look((0.4, 0.9, 0.9), 5, fill=0.25, moon=0.2)
    return dict(cams=[((-2.4, 0.9, 1.3), (0.4, 0.85, 0.9), 30), ((1.6, 2.4, 1.5), (0.4, 0.0, 0.95), 32)])


def P3_20():
    cre(); T.spot("panel_key", (-1.4, -1.6, 2.4), (-0.2, 0.25, 1.5), 700, (1.0, 0.85, 0.65), 30, 0.6); T.look((-0.2, 0.3, 1.6), 2, fill=0.3, moon=0.25)
    return dict(cams=[((-0.6, -0.9, 1.6), (-0.2, 0.3, 1.5), 40, 2.8)], luma=(11, 19))


def cre_open(lit=False):
    cre()
    T.spot("front_key", (-3.0, -0.8, 2.6), (-0.9, 1.0, 1.2), 1200, (1.0, 0.85, 0.65), 40, 0.6)
    d = bpy.data.objects.get("retort_door")
    if d:
        d.location.z += 1.0
    if lit:
        T.point("retort_fire", (0.8, 1.2, 1.15), 600, (1.0, 0.45, 0.12), soft=0.4)
        s = bpy.data.objects.get("retort_sight")
        if s:
            s.data.materials.clear(); s.data.materials.append(T.emission("sight_on", (1.0, 0.45, 0.1), 12))


def P3_21():
    cre_open()
    T.point("chamber_fill", (0.6, 1.2, 1.2), 60, (1.0, 0.8, 0.55), soft=0.3)
    for i, (x, y, hd) in enumerate(((-2.4, 0.3, 20), (-2.6, 1.8, -20), (-1.6, -0.6, 60))):
        stander("detective" if i < 2 else "tech", (x, y), hd, name=f"cr{i}", look=(-0.9, 1.2, 1.1))
    T.look((-1, 1, 1), 6, fill=0.3, moon=0.25)
    return dict(cams=[((-4.2, -2.8, 1.6), (-0.6, 1.2, 1.1), 26), ((-1.6, 1.2, 1.15), (1.5, 1.2, 0.9), 30)])


def P3_22():
    """The manufacturer's technician at the burner housing, toolbox at his feet, work light on the burner."""
    cre_open()
    stander("tech", (0.75, 2.85), -90, name="techn", look=(1.2, 2.2, 1.3),
            act=lambda st: (st.hand("L", (1.0, 2.52, 1.3), elbow=(0.7, 0.2, -0.8)), st.hand("R", (0.55, 2.45, 1.1), elbow=(0.7, 0.2, -0.8))))
    T.model("metal_toolbox", (0.2, 2.75, 0), 10, height=0.25)
    T.spot("worklight", (-0.6, 3.2, 1.9), (1.1, 2.3, 1.2), 450, (1.0, 0.9, 0.7), 45, 0.7)
    T.look((0.8, 2.6, 1), 4, fill=0.4, moon=0.35, key_from=(-2.5, 0.5, 1.5))
    return dict(cams=[((-1.8, 3.1, 1.6), (0.9, 2.4, 1.15), 30)])


def P3_23():
    cre_open(lit=True); T.look((-0.9, 1.5, 2.2), 2, fill=0.2, moon=0.2)
    return dict(cams=[((-2.0, 1.0, 1.3), (0.8, 1.2, 1.0), 30)], luma=(10, 18))


def P3_24():
    cre_open(lit=True)
    for i, (x, y, hd) in enumerate(((-3.0, 0.0, 30), (-3.0, 1.35, -25))):
        stander("detective", (x, y), hd, name=f"cr{i}", look=(-0.9, 1.2, 1.1))
    T.look((-1, 1, 1), 6, fill=0.15, moon=0.15)
    return dict(cams=[((-4.1, -1.6, 0.7), (-0.9, 1.2, 1.0), 26), ((-0.6, -0.9, 1.6), (-0.2, 0.3, 1.5), 40, 2.8)])


def P3_25():
    X.slab((6, 4))
    X.crematory((0, 0, 0), 0.12, hot=False)
    for o in bpy.data.objects:
        if o.name.startswith(("chimney", "chim_leg", "guy")) and o.type == 'MESH':
            o.data.materials.clear(); o.data.materials.append(X.HOT)
    T.point("furnace_glow", (0.35, 0.2, 0.5), 40, (0.85, 1.0, 0.2), soft=0.3)
    return dict(cams=[((1.6, -2.2, 1.3), (0, 0, 0.35), 35)], clip=False)


def P3_26():
    chain_scene(hot=("crem",))
    for i, x in enumerate((-0.6, 0.6, 1.8)):
        X.hearse((x, -0.4, 0), 0.06, hot=False)
    return dict(cams=[((1.0, -3.4, 4.2), (1.6, 0.2, 0.1), 36)], clip=False)


def P3_27():
    shd()
    for i in range(8):
        container((-3.0 + i * 0.42, 1.95, 0.77))
    T.spot("one_box", (0.4, 0.6, 2.4), (-0.06, 1.95, 0.88), 200, (1.0, 0.75, 0.45), 8)
    T.look((-1.5, 1.9, 0.9), 4, fill=0.12, moon=0.12)
    return dict(cams=[((-3.0, 0.6, 1.0), (0.2, 2.0, 0.85), 40, 2.4), ((3.0, -2.0, 1.5), (-1.0, 2.0, 0.8), 30)])


def P3_25b():
    """Hub v2 (no explainer runs): the technician closes the burner housing; behind him the retort runs."""
    cre_open(lit=True)
    stander("tech", (0.75, 2.85), -90, name="techn", look=(1.0, 2.4, 1.2),
            act=lambda st: (st.hand("R", (0.95, 2.6, 1.2), elbow=(0.7, 0.2, -0.8)), st.hand("L", (1.2, 2.62, 1.05), elbow=(0.7, 0.2, -0.8))))
    T.model("metal_toolbox", (0.2, 2.75, 0), 10, height=0.25)
    T.spot("worklight", (-1.2, 3.6, 2.0), (0.8, 2.6, 1.1), 450, (1.0, 0.9, 0.7), 45, 0.7)
    T.look((0.0, 1.8, 1), 5, fill=0.3, moon=0.25, key_from=(-2.5, 0.5, 1.5))
    return dict(cams=[((-4.0, 3.2, 3.0), (0.6, 2.1, 0.9), 26)])


def P3_26b():
    """Night: a hearse backed up to the crematory door, rear hatch open, the yard dark."""
    tsp()
    d = bpy.data.objects.get("cr_door_hinge"); bpy.context.view_layer.update()
    c = d.matrix_world.translation
    TS.hearse((c.x + 0.6, c.y - 4.0, 0), -90, rear_open=1.0, name="night_hearse")
    T.point("door_bulb", (c.x + 0.6, c.y - 0.25, 2.4), 60, (1.0, 0.7, 0.35), soft=0.1)
    T.spot("hearse_key", (c.x + 5.0, c.y - 2.0, 3.2), (c.x + 0.6, c.y - 3.0, 0.9), 900, (0.85, 0.9, 1.0), 45, 0.6)
    T.look((c.x, c.y - 3, 1), 8, fill=0.35, moon=0.4)
    return dict(cams=[((c.x + 5.8, c.y - 5.0, 1.5), (c.x + 0.5, c.y - 2.4, 1.0), 30)])
