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
    for o in list(bpy.data.objects):          # the stand's floor cable runs where people kneel and stand
        if o.name.startswith("flood_lights") and "cable" in o.name:
            bpy.data.objects.remove(o, do_unlink=True)
    T.spot("worklight", (-2.5, -0.3, 1.6), (0.0, 1.2, 0.75), 900, (1.0, 0.9, 0.72), 30, 0.4)


def P6_01():
    cre_open(); worklight(); T.look((0, 1, 1), 6, fill=0.15, moon=0.15)
    return dict(cams=[((-4.0, -2.8, 1.5), (-0.4, 1.2, 1.1), 26), ((-3.0, -1.0, 0.3), (0.0, 1.2, 1.3), 24)], luma=(10, 18))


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
    from sb_p5 import granules
    cre_open(); T.sphere("metal_frag", (-0.2, 1.3, 0.745), 0.008, T.mat("frag_metal", (0.4, 0.38, 0.33), 0.3, 1.0), scale=(1.6, 1, 0.5))
    dk = T.mat("crack_dark", (0.03, 0.03, 0.03), 0.9)
    for k, (x, y, rz, L) in enumerate(((-0.25, 1.28, 0.3, 0.5), (0.05, 1.36, -0.5, 0.35), (-0.05, 1.18, 1.2, 0.25))):
        T.box("hearth_crack", (x, y, 0.7395), (L, 0.012, 0.004), dk, rot=(0, 0, rz))
    granules(-0.15, 1.3, 0.712, 260, [(0.22, 0.21, 0.2), (0.16, 0.16, 0.15), (0.3, 0.29, 0.27)], seed=9, rx=0.25, ry=0.08, rmin=0.0008, rmax=0.0018, name="hgrit")
    T.spot("crack_kiss", (-0.6, 1.0, 1.0), (-0.2, 1.3, 0.74), 100, (1.0, 0.85, 0.6), 8)
    T.look((-0.2, 1.3, 0.75), 1, fill=0.1, moon=0.1)
    return dict(cams=[((-0.42, 1.18, 0.86), (-0.2, 1.3, 0.74), 70, 2.4), ((-0.1, 1.02, 0.86), (-0.05, 1.32, 0.73), 60, 2.8)], luma=(10, 18))


def P6_06():
    X.slab((6, 4))
    for i, (x, k) in enumerate(((-1.6, "grit"), (0.0, "powder"), (1.6, "chips"))):
        tray(f"t{i}", (x, 0, 0), k)
        X.paint([o for o in bpy.data.objects if o.name.startswith(f"t{i}")], hot=(i == 1))
    return dict(cams=[((0, -3.4, 3.4), (0, 0.1, 0.0), 32)], luma=(20, 32), clip=False)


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
    kneel_scene()
    return dict(cams=[((-2.2, -1.6, 1.0), (-1.8, 1.2, 0.7), 34)])


def P6_09():
    from sb_p5 import granules
    lab(); sieve((-1.1, 1.3, 1.05))
    granules(-1.1, 1.3, 1.035, 260, [(0.45, 0.44, 0.42), (0.35, 0.35, 0.34)], seed=4, rx=0.12, ry=0.12, rmin=0.0012, rmax=0.003, name="sv_grit")
    import random as _r
    rng = _r.Random(2); gm = T.mat("falling_grit", (0.45, 0.44, 0.42), 0.85)
    for i in range(40):
        T.sphere("fall", (-1.1 + rng.uniform(-0.1, 0.1), 1.3 + rng.uniform(-0.1, 0.1), rng.uniform(0.95, 1.03)), rng.uniform(0.001, 0.002), gm)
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


def processor():
    """A cremains processor on the steel bench: brushed housing, drum bowl with rolled rim, lid hinged back, side motor,
    control box with switch and pilot lamp, power cable; grey dust in the bowl."""
    from sb_p5 import granules
    for n in ("processor", "processor_bowl"):
        if n in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
    st = T.mat("steel_brushed", (0.55, 0.55, 0.53), 0.3, 1.0); dk = T.mat("proc_dark", (0.06, 0.06, 0.06), 0.5)
    x, y, z = -3.4, 2.6, 0.9
    T.box("proc_housing", (x, y, z + 0.23), (0.5, 0.46, 0.46), st, bevel=0.02)
    for k in range(5):
        T.box("proc_vent", (x + 0.251, y - 0.12 + k * 0.06, z + 0.12), (0.004, 0.035, 0.12), dk)
    T.cyl("proc_bowl", (x, y, z + 0.57), 0.2, 0.22, st, verts=48)
    T.cyl("proc_bowl_in", (x, y, z + 0.6), 0.185, 0.2, dk, verts=48)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.2, minor_radius=0.012, location=(x, y, z + 0.68))
    rim = bpy.context.active_object; rim.name = "proc_rim"; rim.data.materials.append(st)
    lid = T.cyl("proc_lid", (x, y + 0.24, z + 0.84), 0.205, 0.015, st, verts=48, rot=(math.radians(-80), 0, 0))
    T.cyl("proc_hinge", (x, y + 0.21, z + 0.68), 0.015, 0.12, st, verts=12, rot=(0, math.pi / 2, 0))
    T.cyl("proc_motor", (x - 0.33, y, z + 0.2), 0.11, 0.2, T.mat("motor_grey", (0.25, 0.27, 0.28), 0.5, 0.5), verts=24, rot=(0, math.pi / 2, 0))
    T.box("proc_ctrl", (x + 0.1, y - 0.25, z + 0.3), (0.18, 0.06, 0.14), dk, bevel=0.01)
    T.cyl("proc_switch", (x + 0.06, y - 0.285, z + 0.3), 0.015, 0.02, T.mat("switch_red", (0.5, 0.05, 0.03), 0.4), verts=12, rot=(math.pi / 2, 0, 0))
    T.cyl("proc_lamp", (x + 0.14, y - 0.285, z + 0.32), 0.008, 0.01, T.mat("lamp_amber", (0.6, 0.35, 0.05), 0.3), verts=12, rot=(math.pi / 2, 0, 0))
    T.cyl("proc_cable", (x + 0.35, y - 0.25, z + 0.05), 0.008, 0.6, dk, verts=8, rot=(0, math.radians(80), 0))
    granules(x, y, z + 0.5, 300, [(0.45, 0.44, 0.42), (0.38, 0.38, 0.37)], seed=6, rx=0.15, ry=0.15, rmin=0.0015, rmax=0.003, name="proc_dust")


def P6_13():
    cre(); processor()
    T.spot("proc_light", (-2.6, 1.6, 2.2), (-3.4, 2.6, 1.3), 250, (1.0, 0.8, 0.55), 30)
    T.look((-3.4, 2.6, 1.2), 2.5, fill=0.3, moon=0.25)
    return dict(cams=[((-2.85, 1.85, 1.75), (-3.4, 2.6, 1.4), 45, 3.2), ((-1.0, 0.3, 1.6), (-3.4, 2.6, 1.0), 28)], luma=(10, 18))


def P6_14():
    kit(); container((-0.3, 0.1, 0.76))
    T.box("letter", (0.05, 0.0, 0.773), (0.21, 0.1, 0.006), T.mat("paper", (0.78, 0.76, 0.7), 0.85), rot=(0, 0, 0.3))
    T.look((-0.2, 0.1, 0.9), 3, **NIGHT)
    return dict(cams=[((1.3, -1.2, 1.2), (-0.2, 0.1, 0.82), 38), ((0.4, -0.6, 2.0), (-0.15, 0.1, 0.76), 32),
                      ((-0.9, -0.5, 0.85), (-0.3, 0.1, 0.85), 45, 2.8)])


def P6_15():
    mrg()
    for o in list(bpy.data.objects):
        if o.name.startswith("tentA_roof"):
            bpy.data.objects.remove(o)
        elif "_bag" in o.name and o.name.startswith(("g0_", "g2_")):
            bpy.data.objects.remove(o)
    T.look((0, 3, 1), 14, fill=0.4, moon=0.3)
    return dict(cams=[((0.5, -3.5, 14.0), (0.0, 4.0, 0.0), 26), ((-1.5, -3.2, 0.55), (-2.2, 8.0, 0.6), 30)])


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
    stander("worker", (-2.3, 0.45), 90, name="marsh")
    stander("lawyer", (-1.5, 0.45), 90, name="lawyer")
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
    return dict(cams=[((0, -5.4, 4.6), (0, 0.1, 0.2), 34)], luma=(20, 32), clip=False)


def P6_20():
    crt()
    roles = ["civil", "worker", "official", "civil", "civil", "worker"]
    k = 0
    for row in range(2):
        for s in (-1, 1):
            for j in range(2 if row == 0 else 1):
                x = s * (2.4 + j * 1.2); y = -1.0 - row * 1.1
                T.person(roles[k % len(roles)], None, 90, name=f"gal{k}", seated=dict(seat=T.seat_at(x, y), fwd=0.06)); k += 1
    T.look((0, -1.5, 1), 7, fill=0.35, moon=0.3)
    return dict(cams=[((5.2, -5.6, 1.8), (0.0, -0.6, 1.0), 28)])


def P6_21():
    crt()
    stander("worker", (0, 2.02), 90, name="marsh")
    for i, x in enumerate((-3.0, 3.0)):
        T.person("civil", None, 90, name=f"gal{i}", seated=dict(seat=T.seat_at(x, -1.0), fwd=0.06))
    T.look((0, 2, 1.2), 7, fill=0.35, moon=0.3)
    return dict(cams=[((-0.8, -4.6, 1.6), (0.0, 3.0, 1.4), 32), ((0.6, -4.0, 0.3), (0.0, 3.0, 1.2), 26)])


def P6_22():
    crt(); T.look((0, 4.6, 1.8), 5, fill=0.35, moon=0.3)
    return dict(cams=[((1.6, 0.6, 0.9), (0.0, 5.2, 2.2), 30)])


def P6_23():
    X.slab((10, 3))
    T.box("bar12", (-3.7, 0, 0.05), (1.4, 0.3, 0.1), X.CLAY, bevel=0.01)
    T.box("bar75", (1.0, 0, 0.05), (7.6, 0.3, 0.1), X.HOT, bevel=0.01)
    return dict(cams=[((0, -7.0, 6.0), (0, 0.2, 0), 32)], luma=(18, 30), clip=False)


def cell():
    """A prison cell: painted block walls, a steel bunk, a wall-mounted steel desk and stool, a barred high window."""
    T.setup()
    SS.room("cell", -1.3, -2.0, 1.3, 2.0, h=2.6, wall="concrete_block_wall", floor="concrete_floor_painted", wscale=0.7,
            open_sides=("-y",), wall_tint=(0.62, 0.64, 0.6))
    st = T.mat("cell_steel", (0.4, 0.42, 0.42), 0.45, 0.6)
    T.box("bunk", (-0.85, 0.6, 0.42), (0.75, 1.95, 0.06), st, bevel=0.01)
    T.box("bunk_mat", (-0.85, 0.6, 0.5), (0.7, 1.9, 0.1), T.mat("mattress", (0.32, 0.33, 0.3), 0.9), bevel=0.03)
    for y in (-0.3, 1.5):
        T.box("bunk_leg", (-0.85, y, 0.2), (0.7, 0.05, 0.4), st)
    T.box("desk", (0.6, 1.75, 0.76), (0.9, 0.45, 0.03), st, bevel=0.006)
    for x in (0.25, 0.95):
        T.box("desk_bracket", (x, 1.85, 0.62), (0.03, 0.25, 0.26), st)
    T.cyl("stool", (0.6, 1.2, 0.45), 0.17, 0.04, st, verts=24); T.cyl("stool_post", (0.6, 1.2, 0.22), 0.04, 0.44, st, verts=12)
    T.box("win", (0.0, 1.99, 2.0), (0.7, 0.04, 0.3), T.emission("cell_sky", (0.8, 0.75, 0.6), 2.0))
    for k in range(6):
        T.cyl("bar", (-0.3 + k * 0.12, 1.96, 2.0), 0.012, 0.32, st, verts=8)
    T.area("cell_overhead", (0.0, 0.4, 2.5), (0.2, 1.2, 0.5), 0.8, 220, (0.85, 0.9, 1.0))
    T.area("cell_win", (0.0, 2.6, 2.1), (0.3, 1.4, 0.8), 0.7, 80, (1.0, 0.78, 0.5))


def P6_24():
    cell()
    T.box("pad", (0.75, 1.72, 0.779), (0.21, 0.29, 0.008), T.mat("pad_yellow", (0.6, 0.52, 0.18), 0.8), rot=(0, 0, 0.08))
    T.box("pad_sheet", (0.75, 1.72, 0.7835), (0.205, 0.28, 0.001), T.paper_mat("letter", 3) if hasattr(T, "paper_mat") else T.mat("paper", (0.78, 0.76, 0.7), 0.85), rot=(0, 0, 0.08))
    T.cyl("pen", (0.95, 1.7, 0.785), 0.005, 0.14, T.mat("pen_black", (0.02, 0.02, 0.02), 0.3), verts=10, rot=(0, math.pi / 2, 0.4))
    for i in range(5):
        T.box("envelope", (0.35, 1.78, 0.7775 + i * 0.004), (0.23, 0.11, 0.003), T.mat("env_paper", (0.75, 0.73, 0.66), 0.85), rot=(0, 0, 0.04 * i))
    T.look((0.6, 1.6, 0.9), 3, fill=0.3, moon=0.3)
    return dict(cams=[((1.05, 1.15, 1.1), (0.6, 1.75, 0.78), 45, 3.2), ((1.0, -1.7, 1.6), (0.0, 1.0, 0.7), 24)], luma=(10, 18))


def P6_25():
    crt()
    for o in bpy.data.objects:
        if o.name.startswith("dining_chair_02") and o.type == 'EMPTY':
            o.rotation_euler.z += math.radians(25)
    T.look((0, 1, 1.2), 7, fill=0.3, moon=0.25)
    return dict(cams=[((4.6, -5.4, 2.2), (-0.5, 2.0, 0.8), 26)])


def P6_26():
    tsp(); T.look((0, 0, 2), 14, **DUSK)
    return dict(cams=[((7.0, -14.0, 1.4), (0.5, 0.0, 2.5), 32), ((2.0, -7.0, 1.4), (3.0, 2.0, 5.0), 45)])


def P6_27():
    off()
    T.model("binder_notebook", (0.15, 0.55, 0.77), 0, height=0.08); T.model("binder_notebook", (-0.25, 0.65, 0.77), 30, height=0.08)
    from sb_p4 import chair_back, SEAT
    chair_back()
    T.person("lawyer", None, -90, name="lawyer", seated=SEAT(),
             act=lambda st: (st.hand("L", (0.68, 1.12, 0.8), elbow=(0.8, 0.2, -0.6)), st.hand("R", (0.12, 1.12, 0.8), elbow=(0.8, 0.2, -0.6))))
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
    return dict(cams=[((-10, -34, 34), (0, 2, 0), 32), ((-4.0, -30.0, 0.6), (-2.0, 0.0, 2.0), 35), ((-4.0, -20.0, 55.0), (0, 2, 0), 30)])


# ---- hub v2: no explainer b-variants; these second shots are cinematic
def kneel_scene():
    cre_open(); worklight()
    from acts import Kneel
    m = T.Tri("berryman", **T.ROLES["tech"]); st = Kneel(m, (-2.25, 1.2, 0), 0, lean=30)
    st.hand("R", (-1.75, 1.1, 0.72), elbow=(0.7, 0.2, -0.8)); st.finish(density=0.0)
    objs = T._restyle(m, "tech"); T.ST["figs"].append(dict(m=m, st=st, objs=objs, name=m.name))
    sieve((-2.0, 0.55, 0.05))
    bpy.context.view_layer.update()
    w = st.wrist("R")
    tm = T.mat("trowel_steel", (0.5, 0.5, 0.48), 0.3, 1.0)
    T.cyl("trowel_handle", (w.x + 0.1, w.y, w.z - 0.01), 0.013, 0.1, T.mat("trowel_wood", (0.35, 0.22, 0.1), 0.6), verts=10,
          rot=(0, math.radians(80), 0))
    T.box("trowel_blade", (w.x + 0.22, w.y, w.z - 0.03), (0.14, 0.07, 0.004), tm, rot=(0, math.radians(12), 0))
    T.look((-1.8, 1.2, 0.8), 4, fill=0.25, moon=0.2)


def P6_07b():
    kneel_scene()
    return dict(cams=[((-1.15, 0.35, 0.98), (-1.7, 1.1, 0.74), 40, 3.2)])


def P6_10b():
    cre_open(); worklight()
    stander("tech", (-2.45, 1.0), 0, name="berryman",
            act=lambda st: (st.hand("R", (-1.9, 0.86, 1.05), elbow=(0.7, -0.2, -0.8)), st.hand("L", (-1.9, 1.14, 1.05), elbow=(0.7, 0.2, -0.8))))
    sieve((-1.82, 1.0, 1.05))
    s_ = bpy.data.objects.get("sieve"); m_ = bpy.data.objects.get("sieve_mesh")
    for o in (s_, m_):
        if o:
            o.rotation_euler = (0, math.radians(-20), 0)
    T.box("ev_bag", (-1.55, 1.0, 0.86), (0.25, 0.32, 0.02), T.mat("evbag_clear", (0.8, 0.8, 0.8), 0.1, trans=0.7))
    T.box("bag_cart", (-1.55, 1.0, 0.42), (0.5, 0.6, 0.84), T.mat("cart_steel", (0.45, 0.45, 0.44), 0.4, 0.8), bevel=0.01)
    T.look((-1.9, 1.0, 1.0), 4, fill=0.3, moon=0.25)
    return dict(cams=[((-2.0, -1.5, 1.35), (-1.85, 1.0, 1.0), 35)])


def P6_19b():
    crt()
    bind = T.mat("binding_black", (0.03, 0.03, 0.035), 0.5); pap = T.mat("paper", (0.78, 0.76, 0.7), 0.85)
    for i in range(4):
        z = 0.79 + i * 0.062
        T.box("vol_pages", (-2.0, 1.55, z + 0.03), (0.21, 0.297, 0.055), pap, rot=(0, 0, 0.03 * (i % 2)))
        T.box("vol_spine", (-2.1, 1.55, z + 0.03), (0.012, 0.3, 0.058), bind, rot=(0, 0, 0.03 * (i % 2)))
        T.box("vol_cover", (-2.0, 1.55, z + 0.06), (0.215, 0.3, 0.003), bind, rot=(0, 0, 0.03 * (i % 2)))
    T.cyl("stamp_base", (-1.7, 1.4, 0.8), 0.03, 0.02, T.mat("stamp_black", (0.03, 0.03, 0.03), 0.5), verts=20)
    T.cyl("stamp_handle", (-1.7, 1.4, 0.85), 0.015, 0.09, T.mat("stamp_wood", (0.3, 0.2, 0.12), 0.6), verts=16)
    T.look((-2, 1.5, 0.9), 2, fill=0.4, moon=0.3)
    return dict(cams=[((-1.45, 1.0, 1.05), (-1.95, 1.5, 0.88), 45, 3.2)])


def P6_23b():
    open_set("PRI", SS.build_PRI); T.look((0, 8, 2), 24, **DUSK)
    return dict(cams=[((3.0, -8.0, 1.6), (0.0, 12.0, 2.5), 35)])


def P6_28b():
    lab()
    T.cyl("dish", (0.1, 0.9, 0.93), 0.06, 0.012, T.mat("steel_brushed", (0.55, 0.55, 0.53), 0.3, 1.0), verts=40)
    import random as _r
    rng = _r.Random(7); am = T.mat("amalgam", (0.35, 0.36, 0.38), 0.35, 1.0)
    for i in range(11):
        a = rng.uniform(0, 6.28); r = rng.uniform(0, 0.04)
        T.sphere("filling", (0.1 + r * math.cos(a), 0.9 + r * math.sin(a), 0.94), rng.uniform(0.003, 0.005), am,
                 scale=(rng.uniform(0.9, 1.6), rng.uniform(0.7, 1.2), 0.5))
    T.spot("dish_lamp", (0.4, 0.6, 1.4), (0.1, 0.9, 0.93), 100, (1.0, 0.85, 0.65), 15)
    T.look((0.1, 0.9, 0.95), 1.5, fill=0.3, moon=0.25)
    return dict(cams=[((0.25, 0.72, 1.06), (0.1, 0.9, 0.935), 60, 4.0)], luma=(10, 18))
