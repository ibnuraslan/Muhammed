"""Part 5 storyboard shots."""
import math
import bpy
from mathutils import Vector as V
import tk as T
import tsets as TS
import sb_sets as SS
import exp as X
from sb import open_set
from sb_p1 import mrg, stander, walker, DUSK, MORN
from sb_p2 import kit, lab, off, fun, NIGHT, kit_urn
from sb_p3 import por, hse, container
from sb_p4 import board


def lak():
    return open_set("LAK", lambda: SS.build_LAK(False))


def lakd():
    return open_set("LAKD", lambda: SS.build_LAK(True))


def P5_01():
    lak(); T.look((0, 0, 0), 20, sun_e=1.0, sun_dir=(6, 220))
    return dict(cams=[((-14, -20, 5), (2, 2, -0.5), 30)], grade=dict(fog=dict(start=6, depth=40, amount=0.65)))


def boat(loc, rz=0.0):
    piv, ms = T.model("ship_pinnace", loc, rz, height=0.9)
    lo, hi = T.ph.bounds(ms)
    s = 4.0 / max(hi.x - lo.x, hi.y - lo.y); piv.scale = (s / piv.scale[0] * piv.scale[0],) * 3
    return piv


def P5_02():
    lak(); boat((1.0, -1.0, -0.6), 30)
    stander("tech", (1.0, -1.0, -0.15), 120, name="cam_op", act=lambda st: st.hand("R", (0.5, -0.3, 0.65), elbow=(0.7, 0.2, -0.8)))
    T.cyl("cam_cable", (0.45, -0.25, 0.0), 0.006, 1.2, T.mat("cable", (0.02, 0.02, 0.02), 0.5), verts=6)
    T.look((1, -1, 0.5), 8, sun_e=1.0, sun_dir=(8, 220))
    return dict(cams=[((-4.5, -6.0, 1.2), (1.0, -1.0, 0.2), 34)])


def P5_03():
    lak(); boat((1.0, -1.0, -0.6), 30)
    T.box("monitor_case", (1.2, -1.4, 0.05), (0.42, 0.06, 0.3), T.mat("rugged_black", (0.04, 0.04, 0.04), 0.6), bevel=0.02)
    T.box("monitor_screen", (1.2, -1.435, 0.06), (0.34, 0.005, 0.22), T.emission("murky_green", (0.08, 0.16, 0.08), 3.0))
    T.look((1.2, -1.4, 0.1), 2, sun_e=0.6, sun_dir=(8, 220))
    return dict(cams=[((1.05, -2.15, 0.25), (1.2, -1.4, 0.06), 50, 2.0)], luma=(10, 18))


def P5_04():
    lak()
    for i, (x, y, hd) in enumerate(((-21.5, -1.5, 0), (-22, 1.8, 10))):
        stander("tech", (x, y), hd, name=f"pump{i}")
    T.look((-19, 0, 0.5), 10, sun_e=1.4, sun_dir=(20, 140))
    return dict(cams=[((-26, -9, 4.0), (-18, 0.5, -0.3), 30)])


def P5_05():
    open_set("LAKM", lambda: (SS.build_LAK(False), [setattr(o.location, "z", -1.4) for o in bpy.data.objects if o.name == "water"]))
    T.look((0, 0, -1), 20, sun_e=1.4, sun_dir=(20, 140))
    return dict(cams=[((-16, -16, 4.5), (2, 2, -1.6), 32)])


def P5_06():
    lakd()
    for i, x in enumerate((-4, -2, 0, 2)):
        stander("tech", (x, -4.0 + (i % 2) * 0.3, -1.95), 90, name=f"s{i}")
    T.look((-1, -3, -1.2), 10, sun_e=1.5, sun_dir=(20, 140))
    return dict(cams=[((-6, -10, 0.4), (-1, -3.4, -1.0), 30)])


def P5_07():
    lakd()
    for i, (x, y, hd) in enumerate(((1.0, -0.2, 40), (4.0, -0.4, 140), (2.6, 2.6, 270))):
        stander("tech", (x, y, -2.0), hd, name=f"s{i}", look=(2.5, 1.0, -1.7))
    T.look((2.5, 1, -1.5), 6, sun_e=1.4, sun_dir=(20, 140))
    return dict(cams=[((0.4, -4.2, -0.6), (2.5, 1.0, -1.5), 32)])


def P5_08():
    lakd(); T.look((0, 0, -1), 25, sun_e=1.2, sun_dir=(15, 140))
    return dict(cams=[((-3, -24, 22), (0, 0, -2), 30)])


def P5_09():
    mrg(); board((2.5, -6.5, 1.3), filled=[(0, 5), (1, 5), (3, 5), (0, 4), (6, 5), (2, 4)])
    T.look((2.5, -6.5, 1.3), 4, fill=0.5, moon=0.4)
    return dict(cams=[((3.8, -8.6, 1.4), (2.3, -6.5, 1.3), 40, 2.8)])


def P5_10():
    por(); container((-0.6, 0.35, 1.0))
    for i, x in enumerate((-2.15, -1.45)):
        T.person("official" if i == 0 else "civil", None, -90, name=f"ak{i}", seated=dict(seat=T.seat_at(x, 0.42), floor=0.5))
    T.look((-1.5, 0.3, 1.2), 5, sun_e=0.6, sun_dir=(5, 240))
    return dict(cams=[((-4.2, -2.6, 1.7), (-1.2, 0.4, 1.2), 32)])


def P5_11():
    off(); container((0.6, 0.75, 0.77))
    T.person("detective", None, -90, name="inv", seated=dict(seat=T.seat_at(0.4, 1.65)))
    stander("civil", (0.9, -0.05), 90, name="mother", act=lambda st: st.hand("R", (0.62, 0.62, 0.86), elbow=(0.7, 0.2, -0.8)))
    T.look((0.6, 0.7, 0.9), 4, fill=0.3, moon=0.3)
    return dict(cams=[((2.4, 0.4, 1.15), (0.6, 0.75, 0.9), 40, 2.8)])


def P5_12():
    lab(); T.look((-0.35, 1.3, 0.95), 2, fill=0.3, moon=0.3)
    return dict(cams=[((-0.7, 0.95, 1.08), (-0.35, 1.3, 0.94), 60, 2.0)], luma=(11, 19))


def P5_13():
    hse(); T.look((0, 1, 1.5), 12, sun_e=0.8, sun_dir=(6, 250))
    return dict(cams=[((-5.0, -6.5, 1.5), (-3.2, 1.0, 1.5), 40)])


def P5_14():
    kit()
    T.box("envelope", (-0.2, 0.0, 0.772), (0.23, 0.11, 0.003), T.mat("env_paper", (0.75, 0.73, 0.66), 0.85), rot=(0, 0, 0.2))
    T.box("letter", (-0.45, 0.15, 0.773), (0.21, 0.1, 0.006), T.mat("paper", (0.78, 0.76, 0.7), 0.85), rot=(0, 0, -0.3))
    T.look((-0.3, 0.1, 0.8), 2, **NIGHT)
    return dict(cams=[((0.2, -0.45, 1.0), (-0.3, 0.1, 0.78), 45, 2.2)], luma=(10, 18))


def sieve(loc, name="sieve"):
    x, y, z = loc
    bpy.ops.mesh.primitive_torus_add(major_radius=0.15, minor_radius=0.012, location=(x, y, z))
    r = bpy.context.active_object; r.name = name; r.data.materials.append(T.mat("steel_brushed", (0.55, 0.55, 0.53), 0.3, 1.0))
    T.cyl(name + "_mesh", (x, y, z - 0.01), 0.148, 0.002, T.mat("mesh_grey", (0.3, 0.3, 0.3), 0.5, 0.6, alpha=0.6), verts=32)


def P5_15():
    lab(); sieve((-0.3, 1.0, 1.05))
    for i, (x, hd) in enumerate(((-1.2, 90), (0.6, 90))):
        stander("tech", (x, 0.55), hd, name=f"ex{i}", look=(x + 0.4, 1.2, 0.95),
                act=lambda st, x=x: (st.hand("R", (x + 0.15, 1.0, 1.05), elbow=(0.7, 0.2, -0.8)), st.hand("L", (x - 0.15, 1.0, 1.05), elbow=(0.7, 0.2, -0.8))))
    T.look((-0.3, 1, 1), 5, fill=0.35, moon=0.3)
    return dict(cams=[((-2.8, -1.2, 1.7), (-0.3, 1.1, 1.0), 30)])


def P5_16():
    lab(); T.look((0.4, 1.3, 0.95), 2, fill=0.3, moon=0.3)
    return dict(cams=[((0.5, 0.9, 1.1), (0.4, 1.32, 0.94), 60, 2.0)], luma=(12, 20))


def P5_17():
    kit(); container((1.8, 2.1, 0.94))
    stander("civil", (1.6, 1.4), 90, name="mother", look=(1.6, 3.0, 1.5))
    T.look((1.6, 1.6, 1.2), 4, **NIGHT)
    return dict(cams=[((-1.0, -0.8, 1.5), (1.6, 1.6, 1.3), 34)])


def P5_18():
    X.slab((6, 4))
    T.box("exp_container", (1.2, 0, 0.18), (0.4, 0.3, 0.36), X.CLAY, bevel=0.02)
    X.figure("civil", (-1.2, 0, 0), 0, scale=0.35, name="son")
    X.line((-0.8, 0), (0.0, 0), z=0.03)
    return dict(cams=[((0, -2.6, 3.2), (0, 0.1, 0.3), 40)], luma=(20, 32), clip=False)


def P5_19():
    lab()
    T.model("magnifying_glass_01", (0.4, 1.2, 1.05), 40, height=0.03)
    stander("tech", (0.3, 0.6), 90, name="ex", look=(0.4, 1.3, 0.93),
            act=lambda st: (st.hand("L", (0.32, 1.12, 1.0), elbow=(0.7, 0.2, -0.8)), st.hand("R", (0.6, 1.05, 0.98), elbow=(0.7, 0.2, -0.8))))
    T.look((0.4, 1.1, 1), 4, fill=0.3, moon=0.3)
    return dict(cams=[((1.9, 0.2, 1.4), (0.4, 1.1, 1.0), 40, 2.8)])


def card(loc, name="card"):
    T.box(name, loc, (0.12, 0.09, 0.002), T.mat("card_white", (0.78, 0.77, 0.72), 0.8))


def P5_20():
    lab(); card((0.6, 1.0, 0.922))
    T.cyl("rivet", (0.6, 1.0, 0.927), 0.006, 0.004, T.mat("copper_scorched", (0.35, 0.16, 0.06), 0.4, 1.0), verts=20)
    T.sphere("rivet_cap", (0.6, 1.0, 0.929), 0.0055, T.mat("copper_scorched", (0.35, 0.16, 0.06), 0.4, 1.0), scale=(1, 1, 0.4))
    T.spot("rivet_warm", (0.4, 0.8, 1.3), (0.6, 1.0, 0.925), 60, (1.0, 0.7, 0.4), 6)
    T.look((0.6, 1.0, 0.93), 1, fill=0.25, moon=0.25)
    return dict(cams=[((0.66, 0.93, 0.975), (0.6, 1.0, 0.925), 100, 2.8)], luma=(10, 18))


def P5_21():
    lab(); card((0.85, 1.0, 0.922))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.018, minor_radius=0.0008, location=(0.85, 1.0, 0.925))
    w = bpy.context.active_object; w.name = "wire"; w.data.materials.append(T.mat("wire_steel", (0.6, 0.6, 0.6), 0.25, 1.0))
    w.modifiers.new("tw", "SIMPLE_DEFORM").deform_method = 'TWIST'
    T.look((0.85, 1.0, 0.93), 1, fill=0.25, moon=0.25)
    return dict(cams=[((0.9, 0.93, 0.975), (0.85, 1.0, 0.925), 100, 2.8)], luma=(10, 18))


def P5_22():
    fun()
    T.model("dining_chair_02", (-2.6, 3.0, 0), 200, height=0.95)
    T.box("suit_folded", (-2.6, 3.0, 0.5), (0.4, 0.35, 0.06), T.mat("suit_wool", (0.035, 0.035, 0.04), 0.85), bevel=0.02)
    T.look((-3.5, 3.2, 0.8), 5, fill=0.3, moon=0.2)
    return dict(cams=[((-1.4, 0.8, 1.3), (-3.6, 3.3, 0.7), 34)])


def P5_23():
    off(); card((0.0, 0.65, 0.773))
    T.box("medfile", (0.35, 0.75, 0.773), (0.3, 0.24, 0.01), T.mat("manila", (0.6, 0.5, 0.3), 0.8))
    T.look((0.2, 0.7, 0.8), 2, fill=0.3, moon=0.3)
    return dict(cams=[((-0.2, 0.2, 1.05), (0.2, 0.7, 0.78), 45, 2.4)], luma=(11, 19))


def P5_24():
    lab(); T.look((0.4, 1.3, 0.95), 2, fill=0.2, moon=0.2)
    T.spot("scope_lamp", (1.2, 1.2, 1.4), (0.4, 1.3, 0.93), 120, (1.0, 0.85, 0.65), 15)
    return dict(cams=[((0.9, 0.9, 1.15), (0.4, 1.3, 0.93), 55, 2.2)], luma=(11, 19))


def P5_25():
    kit(); container((-0.3, 0.1, 0.76))
    T.look((-0.3, 0.1, 0.9), 3, fill=0.15, moon=0.15)
    return dict(cams=[((1.6, -1.6, 1.3), (-0.3, 0.1, 0.85), 34)], luma=(9, 16))
