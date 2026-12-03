"""Part 7 storyboard shots (outro card is post: P7-28)."""
import math
import bpy
from mathutils import Vector as V
import tk as T
import tsets as TS
import sb_sets as SS
import exp as X
from sb import open_set
from sb_p1 import tsp, shd, fun, mrg, gov, stander, walker, DUSK, MORN
from sb_p2 import kit, lab, off, NIGHT, gar
from sb_p3 import por, hse, container
from sb_p4 import zone_scene, desk_papers
from sb_p6 import crt


def P7_01():
    crt(); T.look((40, 2, 3), 16, sun_e=0.8, sun_dir=(5, 250))
    return dict(cams=[((32, -14, 2.0), (40, 2, 4.5), 30)])


def P7_02():
    gov(); T.look((0, 1.6, 1), 4, fill=0.3, moon=0.3)
    return dict(cams=[((-1.2, 0.6, 1.2), (0.05, 1.5, 0.8), 40, 2.8)])


def P7_03():
    zone_scene()
    import math as m
    for i in range(24):
        a0, a1 = i / 24 * 2 * m.pi, (i + 1) / 24 * 2 * m.pi
        c = (0.0, 0.0); r = (5.4, 3.1)
        X.line((c[0] + r[0] * m.cos(a0), c[1] + r[1] * m.sin(a0)), (c[0] + r[0] * m.cos(a1), c[1] + r[1] * m.sin(a1)), z=0.02, r=0.025)
    return dict(cams=[((0, -5.6, 8.0), (0, 0.0, 0), 36)], luma=(20, 32), clip=False)


def P7_04():
    fun(); container((11.0, 0.3, 0.77))
    T.person("official", None, -90, name="director", seated=dict(seat=T.seat_at(11.0, 1.75)),
             act=lambda st: st.hand("R", (11.05, 0.45, 0.86), elbow=(0.8, 0.2, -0.6)))
    T.person("civil", None, 90, name="rel", seated=dict(seat=T.seat_at(10.4, -0.42)))
    T.look((11, 0.4, 0.9), 4, fill=0.3, moon=0.25)
    return dict(cams=[((12.9, -0.8, 1.2), (11.0, 0.4, 0.9), 40, 2.8)])


def P7_05():
    fun(); container((11.15, 0.5, 0.77))
    T.box("affidavit", (11.15, 0.5, 0.995), (0.21, 0.297, 0.002), T.mat("paper", (0.78, 0.76, 0.7), 0.85), rot=(0, 0, 0.15))
    T.look((11.15, 0.5, 1.0), 2, fill=0.3, moon=0.3)
    return dict(cams=[((11.5, 0.05, 1.25), (11.15, 0.5, 1.0), 45, 2.2)], luma=(12, 20))


def build_HAL():
    from sb_sets import room
    room("hal", -1.8, -10, 1.8, 10, h=3.4, wall="beige_wall_001", floor="concrete_floor_painted", open_sides=("-y",))
    for y in range(-8, 9, 4):
        T.point("hal_light", (0, y, 3.1), 60, (1.0, 0.82, 0.55), soft=0.2)
        T.box("hal_door", (1.78, y + 2, 1.2), (0.05, 1.2, 2.4), T.tex("dark_wood", scale=0.8, name="panel_wood"))
    for y in (-6, 0, 6):
        T.model("painted_wooden_bench", (-1.4, y, 0), 90, height=0.9)


def P7_06():
    open_set("HAL", build_HAL)
    for i, (x, y, ph) in enumerate(((-0.4, -2, 0.2), (0.5, -1.2, 0.6), (0.1, 1.5, 0.4))):
        walker("lawyer" if i == 1 else "civil", (x, y), 90, ph, name=f"h{i}")
    T.look((0, 0, 1.2), 8, fill=0.35, moon=0.3)
    return dict(cams=[((0.3, -7.5, 1.6), (0.0, 2.0, 1.3), 30)])


def P7_07():
    crt(); T.look((40, 2, 3), 16, sun_e=1.6, sun_dir=(30, 160))
    return dict(cams=[((40.5, -12, 0.8), (40, 2, 6.5), 24)])


def P7_08():
    crt()
    for i in range(12):
        T.box("opinion", (2.0, 1.6, 0.79 + i * 0.002), (0.21, 0.297, 0.0016), T.mat("paper", (0.78, 0.76, 0.7), 0.85))
    T.box("clip", (2.0, 1.74, 0.82), (0.05, 0.02, 0.02), T.mat("clip_black", (0.02, 0.02, 0.02), 0.3, 0.6))
    T.look((2, 1.6, 0.8), 2, fill=0.3, moon=0.3)
    return dict(cams=[((2.4, 1.15, 0.98), (2.0, 1.6, 0.8), 45, 2.2)], luma=(11, 19))


def P7_09():
    por(); container((-0.6, 0.35, 1.0))
    T.look((-1, 0.3, 1.2), 5, sun_e=0.6, sun_dir=(4, 240))
    return dict(cams=[((0.8, -3.2, 1.6), (-1.0, 0.4, 1.1), 32)])


def P7_10():
    por(); container((-0.6, 0.35, 1.0))
    for i, x in enumerate((-2.15, -1.45)):
        T.person("official" if i == 0 else "civil", None, -90, name=f"ak{i}", seated=dict(seat=T.seat_at(x, 0.42), floor=0.5))
    T.look((-1.8, 0.4, 1.2), 4, sun_e=0.5, sun_dir=(4, 240))
    return dict(cams=[((-0.4, 2.4, 2.0), (-1.8, 0.3, 1.2), 32)])


def P7_11():
    from sb_p3 import P3_10
    P3_10(); return dict(cams=[((-0.85, -0.2, 1.15), (-0.6, 0.35, 1.12), 60, 2.0)], luma=(10, 18))


def P7_12():
    open_set("PRI", SS.build_PRI); T.look((0, 8, 2), 24, sun_e=2.4, sun_dir=(35, 160))
    return dict(cams=[((-14, -14, 2.0), (0, 10, 3.0), 30)], grade=dict(fog=dict(start=10, depth=60, amount=0.45)))


def P7_13():
    open_set("PRI", SS.build_PRI)
    walker("civil", (1.2, 6.0), 280, 0.3, name="released")
    T.look((2, 4, 1), 10, sun_e=2.4, sun_dir=(35, 160))
    return dict(cams=[((-1.0, 13.5, 1.7), (3.0, 1.0, 1.0), 32)])


def build_ARC():
    from sb_sets import room
    room("arc", -4, -3, 4, 3, h=2.8, wall="concrete_wall_003", floor="concrete_floor_painted", open_sides=("-y",))
    for x in (-3.0, -1.0, 1.0, 3.0):
        T.model("steel_frame_shelves_03", (x, 2.4, 0), 0, height=2.2)
        for z in (0.05, 0.75, 1.45):
            for k in range(3):
                T.model("cardboard_box_01", (x - 0.35 + k * 0.35, 2.4, z), 0, height=0.32)
    T.box("fluoro", (0, 0.5, 2.75), (0.3, 3, 0.03), T.emission("fluoro_e", (0.95, 0.97, 1.0), 3.0))


def P7_14():
    open_set("ARC", build_ARC); T.look((0, 1.5, 1.2), 6, fill=0.3, moon=0.25)
    return dict(cams=[((-2.8, -2.2, 1.5), (1.0, 2.4, 1.1), 28)])


def gbi(screen_lit=True):
    off()
    T.box("monitor", (0.4, 1.15, 1.02), (0.5, 0.05, 0.36), T.mat("monitor_case", (0.05, 0.05, 0.05), 0.5), bevel=0.01)
    T.box("monitor_screen", (0.4, 1.12, 1.03), (0.46, 0.005, 0.3), T.emission("screen_glow", (0.55, 0.65, 0.8), 3.0 if screen_lit else 0.2))
    T.box("monitor_stand", (0.4, 1.2, 0.82), (0.08, 0.08, 0.1), T.mat("monitor_case", (0.05, 0.05, 0.05), 0.5))
    T.area("screen_spill", (0.4, 0.9, 1.05), (0.4, 0.0, 0.9), 0.4, 25, (0.6, 0.7, 0.9))


def P7_15():
    gbi(); T.look((0.4, 1, 0.9), 4, fill=0.15, moon=0.15)
    return dict(cams=[((-1.6, -1.2, 1.4), (0.4, 1.1, 0.95), 32)], luma=(10, 18))


def P7_16():
    gbi(); T.look((0.4, 1.1, 1.0), 2, fill=0.15, moon=0.15)
    return dict(cams=[((0.2, 0.75, 1.05), (0.45, 1.12, 1.04), 45, 1.8)], luma=(12, 20))


def tags_group(cx, hot):
    for i in range(6):
        TS.tag(f"g{cx}_{i}", (cx + (i % 3) * 0.6 - 0.6, (i // 3) * 0.6 - 0.3, 0.12), accent=hot)
        bpy.data.objects[f"g{cx}_{i}"].scale = (4, 4, 4)


def P7_17():
    X.slab((8, 4)); tags_group(-1.6, False); tags_group(1.6, False)
    T.spot("left_only", (-1.6, -2, 4), (-1.6, 0, 0), 800, (0.9, 0.95, 1.0), 25)
    return dict(cams=[((-1.2, -2.6, 2.8), (-1.2, 0, 0.1), 40)], luma=(16, 28), clip=False)


def P7_18():
    X.slab((8, 4)); tags_group(-1.6, False); tags_group(1.6, True)
    return dict(cams=[((1.2, -2.6, 2.8), (1.2, 0, 0.1), 40)], luma=(16, 28), clip=False)


def P7_19():
    kit()
    T.box("swab_kit", (-0.1, 0.1, 0.8), (0.22, 0.15, 0.07), T.mat("kit_white", (0.75, 0.75, 0.72), 0.5), bevel=0.005)
    T.box("album", (-0.55, 0.15, 0.79), (0.32, 0.26, 0.05), T.tex("fabric_leather_01", scale=4, name="album_leather"), bevel=0.01)
    T.look((-0.3, 0.1, 0.85), 2, **NIGHT)
    return dict(cams=[((0.5, -0.6, 1.1), (-0.3, 0.12, 0.8), 40, 2.4)], luma=(10, 18))


def P7_20():
    lab()
    for i in range(6):
        T.cyl("tube", (-0.6 + i * 0.05, 1.5, 0.98), 0.008, 0.11, T.mat("tube_clear", (0.8, 0.8, 0.8), 0.1, trans=0.8), verts=12)
    T.box("rack", (-0.48, 1.5, 0.94), (0.36, 0.06, 0.04), T.mat("rack_white", (0.7, 0.7, 0.68), 0.5))
    T.look((-0.5, 1.5, 1.0), 1.5, fill=0.3, moon=0.3)
    return dict(cams=[((-0.3, 1.1, 1.08), (-0.5, 1.5, 0.98), 55, 2.0)], luma=(11, 19))


def P7_21():
    lab()
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.name.startswith("fluoro"):
            o.data.energy *= 0.1
    T.look((0, 1.3, 1), 5, fill=0.12, moon=0.12)
    return dict(cams=[((2.6, -1.6, 1.6), (-0.4, 1.4, 1.0), 26)], luma=(9, 16))


def P7_22():
    gbi(); T.look((0.4, 1.1, 1.0), 2, fill=0.15, moon=0.15)
    return dict(cams=[((0.65, 0.78, 1.06), (0.4, 1.12, 1.03), 45, 1.8)], luma=(12, 20))


def P7_23():
    open_set("ARC", build_ARC); T.look((0, 2, 1.2), 4, fill=0.2, moon=0.2)
    return dict(cams=[((1.6, 0.6, 1.3), (-1.0, 2.4, 1.0), 40, 2.4)], luma=(9, 17))


def P7_24():
    fun(); container((11.0, 0.6, 1.05))
    stander("official", (11.0, 1.3), 270, name="director", act=lambda st: (st.hand("L", (11.13, 0.66, 1.08), elbow=(0.7, 0.2, -0.8)), st.hand("R", (10.87, 0.66, 1.08), elbow=(0.7, 0.2, -0.8))))
    stander("civil", (11.0, -0.1), 90, name="mother", act=lambda st: (st.hand("L", (10.87, 0.52, 1.03), elbow=(0.7, 0.2, -0.8)), st.hand("R", (11.13, 0.52, 1.03), elbow=(0.7, 0.2, -0.8))))
    for o in list(bpy.data.objects):
        if o.name.startswith("WoodenTable_02"):
            bpy.data.objects.remove(o)
    T.look((11, 0.6, 1.0), 4, fill=0.3, moon=0.25)
    return dict(cams=[((13.0, 0.5, 1.2), (11.0, 0.6, 1.05), 40, 2.8)])


def P7_25():
    lab(); T.look((0.4, 1.3, 0.95), 2, fill=0.25, moon=0.25)
    return dict(cams=[((0.25, 0.88, 1.12), (0.4, 1.32, 0.94), 55, 2.0)], luma=(11, 19))


def P7_26():
    crt(); T.look((0, 1, 1.2), 7, fill=0.25, moon=0.2)
    return dict(cams=[((0.0, -5.6, 2.6), (0.0, 3.0, 1.2), 26)], luma=(10, 18))


def P7_27():
    kit(); container((-0.3, 0.1, 0.76))
    T.look((-0.3, 0.1, 0.9), 4, fill=0.12, moon=0.12)
    return dict(cams=[((2.6, -3.4, 1.7), (-0.3, 0.3, 0.9), 30)], luma=(8, 15))
