"""Part 6 storyboard shots."""
import math
import bpy
from mathutils import Vector as V
import tk as T
import tsets as TS
import sb_sets as SS
import exp as X
from sb import open_set
from sb_p1 import tsp, shd, mrg, stander, walker, DUSK, MORN
from sb_p2 import kit, lab, off, NIGHT
from sb_sets import tray
from sb_p3 import cre, cre_open, container
from sb_p4 import desk_papers
from sb_p5 import sieve


def crt():
    return open_set("CRT", SS.build_CRT)


def worklight():
    T.model("flood_lights", (-2.6, -0.4, 0), 60, height=1.6)
    T.spot("worklight", (-2.5, -0.3, 1.6), (0.0, 1.2, 0.75), 900, (1.0, 0.9, 0.72), 30, 0.4)


def P6_01():
    cre_open(); worklight(); T.look((0, 1, 1), 6, fill=0.15, moon=0.15)
    return dict(cams=[((-4.0, -2.8, 1.5), (-0.4, 1.2, 1.1), 26)], luma=(10, 18))


def P6_02():
    cre_open(); worklight()
    f = walker("tech", (-2.6, 0.5), 20, 0.35, name="berryman")
    T.model("metal_toolbox", (-2.45, 0.2, 0.0), 20, height=0.25)
    T.look((-1.5, 1, 1), 6, fill=0.2, moon=0.2)
    return dict(cams=[((-4.4, -2.0, 1.6), (-1.6, 1.2, 1.1), 28)])


def P6_03():
    cre_open(); worklight(); T.look((0.8, 1.2, 1), 3, fill=0.1, moon=0.1)
    return dict(cams=[((-1.55, 1.2, 1.2), (1.6, 1.2, 0.8), 24)], luma=(10, 18))


def P6_04():
    cre_open(); T.spot("hearth_rake", (-0.9, 0.85, 1.05), (0.4, 1.3, 0.72), 300, (1.0, 0.9, 0.72), 30)
    T.look((0.2, 1.2, 0.8), 2, fill=0.1, moon=0.1)
    return dict(cams=[((-1.2, 1.15, 1.0), (0.3, 1.3, 0.72), 40, 2.4)], luma=(10, 18))


def P6_05():
    cre_open(); T.sphere("metal_frag", (-0.2, 1.3, 0.745), 0.008, T.mat("frag_metal", (0.4, 0.38, 0.33), 0.3, 1.0), scale=(1.6, 1, 0.5))
    T.spot("crack_kiss", (-0.6, 1.0, 1.0), (-0.2, 1.3, 0.74), 100, (1.0, 0.85, 0.6), 8)
    T.look((-0.2, 1.3, 0.75), 1, fill=0.1, moon=0.1)
    return dict(cams=[((-0.42, 1.18, 0.86), (-0.2, 1.3, 0.74), 70, 2.4)], luma=(10, 18))


def P6_06():
    X.slab((6, 4))
    for i, (x, k) in enumerate(((-1.6, "grit"), (0.0, "powder"), (1.6, "chips"))):
        tray(f"t{i}", (x, 0, 0), k)
        X.paint([o for o in bpy.data.objects if o.name.startswith(f"t{i}")], hot=(i == 1))
    return dict(cams=[((0, -1.8, 2.4), (0, 0.1, 0.0), 40)], luma=(20, 32), clip=False)


def strata(lift=0.0, hot_top=False):
    X.slab((6, 4))
    cols = [(0.25, 0.27, 0.3), (0.3, 0.32, 0.36), (0.35, 0.37, 0.41), (0.4, 0.42, 0.46)]
    for i in range(4):
        m = X.HOT if (hot_top and i == 3) else T.mat(f"stratum{i}", cols[i], 0.7)
        T.box(f"stratum{i}", (0, 0, 0.1 + i * 0.16 + (lift if i == 3 else 0)), (2.4, 1.4, 0.14), m, bevel=0.01)


def P6_07():
    strata(0.35)
    return dict(cams=[((2.2, -2.6, 2.0), (0, 0, 0.4), 40)], luma=(20, 32), clip=False)


def P6_08():
    cre_open(); worklight()
    from acts import Kneel
    m = T.Tri("berryman", **T.ROLES["tech"]); st = Kneel(m, (-2.25, 1.2, 0), 0, lean=30)
    st.hand("R", (-1.75, 1.1, 0.72), elbow=(0.7, 0.2, -0.8)); st.finish(density=0.0)
    objs = T._restyle(m, "tech"); T.ST["figs"].append(dict(m=m, st=st, objs=objs, name=m.name))
    sieve((-2.0, 0.55, 0.05))
    T.look((-1.8, 1.2, 0.8), 4, fill=0.2, moon=0.2)
    return dict(cams=[((-2.2, -1.6, 1.0), (-1.8, 1.2, 0.7), 34)])


def P6_09():
    lab(); sieve((-1.1, 1.3, 1.05))
    T.look((-1.1, 1.3, 1.0), 2, fill=0.3, moon=0.3)
    return dict(cams=[((-1.4, 0.95, 1.15), (-1.1, 1.3, 1.0), 50, 2.2)], luma=(11, 19))


def P6_10():
    strata(0.2, hot_top=True)
    return dict(cams=[((-2.0, -2.4, 1.6), (0, 0, 0.5), 45)], luma=(20, 32), clip=False)


def P6_11():
    cre_open(); T.look((0, 1, 1), 6, fill=0.12, moon=0.12)
    return dict(cams=[((-4.2, 3.2, 2.6), (0.0, 0.8, 0.8), 26)], luma=(9, 16))


def P6_12():
    shd(); T.look((0, 0, 0.5), 6, fill=0.15, moon=0.15)
    return dict(cams=[((3.0, -2.2, 1.5), (-0.6, 0.6, 0.3), 26)], luma=(9, 17))


def P6_13():
    cre(); T.spot("proc_light", (-2.6, 1.6, 2.2), (-3.4, 2.6, 1.3), 200, (1.0, 0.8, 0.55), 25)
    T.look((-3.4, 2.6, 1.2), 2, fill=0.2, moon=0.2)
    return dict(cams=[((-2.6, 1.6, 1.7), (-3.4, 2.6, 1.3), 45, 2.4)], luma=(10, 18))


def P6_14():
    kit(); container((-0.3, 0.1, 0.76))
    T.box("letter", (0.05, 0.0, 0.773), (0.21, 0.1, 0.006), T.mat("paper", (0.78, 0.76, 0.7), 0.85), rot=(0, 0, 0.3))
    T.look((-0.2, 0.1, 0.9), 3, **NIGHT)
    return dict(cams=[((1.3, -1.2, 1.2), (-0.2, 0.1, 0.82), 38)])


def P6_15():
    mrg()
    for o in list(bpy.data.objects):
        if o.name.startswith("tentA_roof"):
            bpy.data.objects.remove(o)
        elif "_bag" in o.name and o.name.startswith(("g0_", "g2_")):
            bpy.data.objects.remove(o)
    T.look((0, 3, 1), 14, fill=0.4, moon=0.3)
    return dict(cams=[((0.5, -3.5, 14.0), (0.0, 4.0, 0.0), 26)])


def P6_16():
    crt()
    for i, x in enumerate((37.5, 42.5)):
        T.model("Camera_01", (x, -4.4, 1.4), 90, height=0.35, ground=False)
        for k in range(3):
            a = k * 2.09
            T.cyl("tripod", (x + 0.3 * math.cos(a), -4.4 + 0.3 * math.sin(a), 0.7), 0.012, 1.45, T.mat("tripod", (0.05, 0.05, 0.05), 0.4), verts=6)
    T.look((40, 2, 3), 16, sun_e=1.2, sun_dir=(15, 210))
    return dict(cams=[((46, -16, 3.0), (40, 2, 5), 30)])


def P6_17():
    crt()
    stander("worker", (-2.3, 0.6), 90, name="marsh")
    stander("lawyer", (-1.5, 0.6), 90, name="lawyer")
    T.look((-1.9, 2, 1.2), 7, fill=0.35, moon=0.3)
    return dict(cams=[((-0.6, -4.0, 1.6), (-1.6, 3.0, 1.3), 28)])


def P6_18():
    crt()
    for i in range(30):
        T.box("plea_page", (-2.0, 1.55, 0.79 + i * 0.002), (0.21, 0.297, 0.0016), T.mat("paper", (0.78, 0.76, 0.7), 0.85), rot=(0, 0, 0.02 * (i % 3)))
    T.look((-2, 1.6, 0.85), 2, fill=0.35, moon=0.3)
    return dict(cams=[((-1.65, 1.2, 0.9), (-2.0, 1.55, 0.82), 50, 2.0)], luma=(11, 19))


def P6_19():
    X.slab((8, 4))
    for i, x in enumerate((-2.4, -0.8, 0.8, 2.4)):
        for k in range(3 + i):
            T.box(f"stack{i}", (x, 0, 0.04 + k * 0.08), (0.6, 0.8, 0.07), X.HOT if i == 0 else X.CLAY, bevel=0.005)
    return dict(cams=[((0, -3.0, 3.2), (0, 0.1, 0.2), 40)], luma=(20, 32), clip=False)


def P6_20():
    crt()
    roles = ["civil", "worker", "official", "civil", "civil", "worker"]
    k = 0
    for row in range(2):
        for s in (-1, 1):
            for j in range(2 if row == 0 else 1):
                x = s * (2.4 + j * 1.2); y = -1.0 - row * 1.1
                T.person(roles[k % len(roles)], None, 90, name=f"gal{k}", seated=dict(seat=(x, y - 0.05, 0.46))); k += 1
    T.look((0, -1.5, 1), 7, fill=0.35, moon=0.3)
    return dict(cams=[((5.2, -5.6, 1.8), (0.0, -0.6, 1.0), 28)])


def P6_21():
    crt()
    stander("worker", (0, 2.2), 90, name="marsh")
    for i, x in enumerate((-3.0, 3.0)):
        T.person("civil", None, 90, name=f"gal{i}", seated=dict(seat=(x, -1.05, 0.46)))
    T.look((0, 2, 1.2), 7, fill=0.35, moon=0.3)
    return dict(cams=[((-0.8, -4.6, 1.6), (0.0, 3.0, 1.4), 32)])


def P6_22():
    crt(); T.look((0, 4.6, 1.8), 5, fill=0.35, moon=0.3)
    return dict(cams=[((0.6, 1.6, 0.6), (0.0, 5.5, 2.4), 26)])


def P6_23():
    X.slab((10, 3))
    T.box("bar12", (-3.7, 0, 0.05), (1.4, 0.3, 0.1), X.CLAY, bevel=0.01)
    T.box("bar75", (1.0, 0, 0.05), (7.6, 0.3, 0.1), X.HOT, bevel=0.01)
    return dict(cams=[((0, -3.2, 3.8), (0, 0.2, 0), 36)], luma=(18, 30), clip=False)


def P6_24():
    off()
    T.model("office_notepads", (0.2, 0.7, 0.77), 5, height=0.03)
    T.cyl("pen", (0.4, 0.7, 0.78), 0.005, 0.14, T.mat("pen_black", (0.02, 0.02, 0.02), 0.3), verts=10, rot=(0, math.pi / 2, 0.4))
    for i in range(5):
        T.box("envelope", (-0.25, 0.8, 0.773 + i * 0.004), (0.23, 0.11, 0.003), T.mat("env_paper", (0.75, 0.73, 0.66), 0.85), rot=(0, 0, 0.04 * i))
    T.look((0.1, 0.75, 0.8), 2, fill=0.25, moon=0.25)
    return dict(cams=[((0.6, 0.2, 1.05), (0.1, 0.75, 0.78), 45, 2.2)], luma=(10, 18))


def P6_25():
    crt()
    for o in bpy.data.objects:
        if o.name.startswith("dining_chair_02") and o.type == 'EMPTY':
            o.rotation_euler.z += math.radians(25)
    T.look((0, 1, 1.2), 7, fill=0.3, moon=0.25)
    return dict(cams=[((4.6, -5.4, 2.2), (-0.5, 2.0, 0.8), 26)])


def P6_26():
    tsp(); T.look((0, 0, 2), 14, **DUSK)
    return dict(cams=[((7.0, -14.0, 1.4), (0.5, 0.0, 2.5), 32)])


def P6_27():
    off()
    T.model("binder_notebook", (0.3, 0.8, 0.77), 0, height=0.08); T.model("binder_notebook", (0.0, 0.7, 0.77), 30, height=0.08)
    T.person("lawyer", None, -90, name="lawyer", seated=dict(seat=T.seat_at(0.4, 1.65)),
             act=lambda st: (st.hand("L", (0.7, 0.8, 0.8), elbow=(0.8, 0.2, -0.6)), st.hand("R", (0.1, 0.8, 0.8), elbow=(0.8, 0.2, -0.6))))
    T.look((0.4, 1.2, 0.9), 4, fill=0.3, moon=0.3)
    return dict(cams=[((-1.8, -0.4, 1.4), (0.4, 1.2, 0.9), 32)])


def P6_28():
    X.slab((6, 4))
    X.crematory((-1.0, 0.4, 0), 0.08)
    for i in range(6):
        T.sphere("vapour", (-0.6 + i * 0.28, 0.4 - i * 0.05, 0.75 + 0.06 * math.sin(i)), 0.06 + 0.01 * i, X.HOT)
    X.figure("worker", (1.4, -0.1, 0), 180, scale=0.25, name="m")
    return dict(cams=[((0.2, -2.8, 2.8), (0.2, 0.2, 0.3), 40)], luma=(20, 32), clip=False)


def P6_29():
    off(); T.model("binder_notebook", (0.3, 0.75, 0.77), 10, height=0.08)
    T.box("tab", (0.47, 0.75, 0.82), (0.03, 0.06, 0.02), T.mat("tab_yel", (0.6, 0.55, 0.1), 0.6))
    T.look((0.3, 0.75, 0.8), 2, fill=0.3, moon=0.3)
    return dict(cams=[((0.0, 0.2, 1.05), (0.3, 0.75, 0.8), 45, 2.2)], luma=(11, 19))


def P6_30():
    tsp(); T.look((0, 0, 0), 30, **DUSK)
    return dict(cams=[((-10, -34, 34), (0, 2, 0), 32)])
