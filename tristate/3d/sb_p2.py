"""Part 2 storyboard shots."""
import math
import bpy
from mathutils import Vector as V
import tk as T
import tsets as TS
import sb_sets as SS
import exp as X
from sb import open_set
from sb_p1 import tsp, hom, shd, fun, mrg, stander, walker, torch, torch_pose, DUSK, MORN

NIGHT = dict(fill=0.25, moon=0.2)


def kit():
    return open_set("KIT", SS.build_KIT)


def lab():
    return open_set("LAB", SS.build_LAB)


def off():
    return open_set("OFF", SS.build_OFF)


def gar():
    return open_set("GAR", SS.build_GAR)


def P2_01():
    hom()
    for o in bpy.data.objects:
        if o.name.startswith("CoffeeTable_01") and o.type == 'EMPTY' and o.parent is None:
            o.location.y -= 0.4
    T.person("civil", None, -90, name="viewer", seated=dict(seat=T.seat_at(-0.8, 1.45), fwd=0.12))
    T.area("tv_glow", (-0.8, -1.7, 0.9), (-0.8, 1.2, 0.9), 0.6, 60, (0.6, 0.75, 1.0))
    T.look((-0.8, 1.2, 0.8), 5, **NIGHT)
    return dict(cams=[((-2.6, -1.4, 1.3), (-0.8, 1.3, 0.75), 30)])


def P2_02():
    mrg(); T.look((-2.2, 2, 1), 6, fill=0.4, moon=0.3)
    return dict(cams=[((-1.3, -2.6, 1.05), (-2.0, 3.5, 0.75), 50, 2.0), ((0.0, -6.5, 2.2), (0.0, 4.0, 0.8), 24)])


def P2_03():
    from sb_p1 import P1_18
    s = P1_18(); return dict(cams=[((1.3, 0.5, 1.25), (1.6, 2.3, 0.95), 40)])


def P2_04():
    from sb_p1 import P1_19
    s = P1_19(); return dict(cams=[((1.75, 1.75, 1.02), (1.55, 2.3, 1.0), 85, 2.0)])


def P2_05():
    kit()
    stander("worker", (2.0, 0.05), 10, name="cash", look=(3.0, 0.2, 1.4), act=lambda st: st.phone("R", phone_prop()))
    T.area("cash_soft", (0.6, -1.4, 2.3), (2.0, 0.1, 1.3), 2.5, 120, (1.0, 0.75, 0.48))
    T.look((2.0, 0.1, 1), 5, fill=0.45, moon=0.35)
    return dict(cams=[((0.0, -2.1, 1.55), (2.1, 0.2, 1.3), 32)])


def P2_06():
    off()
    TS.tag("desk_tag", (0.75, 0.55, 0.8))
    T.look((0.3, 0.8, 0.8), 4, fill=0.3, moon=0.3)
    return dict(cams=[((-0.6, -0.9, 1.25), (0.3, 0.75, 0.78), 40, 2.8), ((0.4, 2.2, 1.5), (0.3, 0.6, 0.8), 32)])


def P2_07():
    fun()
    T.model("side_table_tall_01", (-6.8, 4.1, 0), 0, height=0.95)
    T.model("standing_picture_frame_01", (-6.85, 4.15, 0.95), 180, height=0.3)
    T.model("brass_candleholders", (-6.55, 4.0, 0.95), 0, height=0.25)
    T.point("candle", (-6.55, 4.0, 1.25), 6, (1.0, 0.6, 0.25), soft=0.01)
    T.model("anthurium_botany_01", (-7.2, 4.1, 0.95), 0, height=0.45)
    T.look((-6.8, 4, 1), 4, fill=0.3, moon=0.2)
    return dict(cams=[((-5.5, 2.4, 1.3), (-6.85, 4.1, 1.05), 40, 2.8)])


def P2_08():
    shd()
    T.spot("torch", (0.9, -1.6, 1.4), (-1.4, -1.0, 0.3), 700, (1.0, 0.92, 0.8), 14, 0.4)
    T.look((-1.4, -1.2, 0.4), 4, fill=0.15, moon=0.15)
    return dict(cams=[((-0.2, -2.3, 0.6), (-1.4, -1.1, 0.3), 45, 2.4), ((0.6, -8.0, 1.6), (0.0, -2.5, 1.4), 32)])


def kit_urn(open_=False):
    return SS.urn((-0.3, 0.1, 0.76), open_=open_)


def kit_clear_chair():
    for o in list(bpy.data.objects):
        if o.name.startswith("dining_chair_02") and o.type == 'EMPTY' and abs(o.location.x + 0.3) < 0.05 and abs(o.location.y + 0.65) < 0.05:
            for c in list(o.children_recursive):
                bpy.data.objects.remove(c)
            bpy.data.objects.remove(o)


def P2_09():
    """Cash lifts the lid off the urn: one hand raises the lid, the other rests on the table edge."""
    kit(); u = kit_urn(); kit_clear_chair()
    for c in u.children:
        if c.name.startswith(("urn_lid", "urn_finial")):
            c.location.z += 0.14; c.location.x -= 0.04
    stander("worker", (-0.3, -0.6), 90, name="cash", look=(-0.3, 0.1, 0.95),
            act=lambda st: (st.hand("L", (-0.58, -0.22, 0.8), elbow=(0.8, 0.2, -0.7)), st.hand("R", (-0.3, 0.05, 1.16), elbow=(0.6, -0.3, -0.8))))
    T.look((-0.3, 0, 0.9), 4, **NIGHT)
    return dict(cams=[((-2.5, -1.5, 1.25), (-0.3, -0.15, 0.95), 30)])


def P2_10():
    kit(); kit_urn(True)
    grit = T.tex("gravel_floor_02", scale=8.0, tint=(0.25, 0.2, 0.15), name="urn_grit")
    T.cyl("urn_contents", (-0.3, 0.1, 0.99), 0.045, 0.02, grit, verts=32)
    T.cyl("urn_bag", (-0.3, 0.1, 1.0), 0.047, 0.03, T.mat("plastic_bag", (0.5, 0.48, 0.44), 0.2, trans=0.6), verts=32, caps=False)
    T.cyl("bag_tie", (-0.27, 0.12, 1.02), 0.004, 0.05, T.mat("tie_white", (0.7, 0.7, 0.68), 0.5), verts=6, rot=(0.6, 0.3, 0))
    T.spot("into_urn", (-0.3, 0.1, 1.9), (-0.3, 0.1, 1.0), 120, (1.0, 0.75, 0.45), 15)
    T.look((-0.3, 0.1, 1), 2, **NIGHT)
    return dict(cams=[((-0.22, -0.02, 1.22), (-0.3, 0.1, 0.99), 50, 2.4)])


def P2_11():
    lab()
    T.spot("chip_rake", (-0.95, 1.05, 1.12), (-0.35, 1.3, 0.94), 900, (1.0, 0.8, 0.55), 30, 0.6)
    T.spot("chip_kiss", (-0.2, 0.7, 1.5), (-0.35, 1.3, 0.95), 400, (1.0, 0.75, 0.45), 20)
    T.look((-0.35, 1.3, 0.95), 2, fill=0.5, moon=0.4)
    return dict(cams=[((-0.35, 0.78, 1.25), (-0.35, 1.3, 0.93), 45, 4.0), ((-0.6, 0.35, 1.65), (-0.6, 1.3, 0.92), 32)])


def P2_12():
    kit(); kit_urn(True)
    stander("worker", (-1.2, -0.6), 45, name="cash", look=(-0.3, 0.1, 0.85),
            act=lambda st: st.hand("R", (-1.05, -0.35, 0.95), elbow=(0.8, 0.2, -0.6)))
    T.look((-0.6, -0.2, 0.9), 5, **NIGHT)
    return dict(cams=[((1.6, -2.2, 1.6), (-0.6, -0.1, 0.9), 30), ((0.15, -0.4, 1.0), (-0.3, 0.1, 0.92), 55, 2.0)])


def P2_13():
    tsp(); T.look((0, 0, 2), 14, **DUSK)
    bpy.data.objects["cr_door_hinge"].rotation_euler.z = 0.0
    d = bpy.data.objects.get("cr_door"); bpy.context.view_layer.update()
    c = d.matrix_world.translation
    trim = T.mat("door_frame", (0.16, 0.15, 0.14), 0.5, 0.6)
    for dx in (-0.64, 0.64):
        T.box("door_jamb", (c.x + dx, c.y - 0.04, 1.08), (0.08, 0.1, 2.16), trim, bevel=0.006)
    T.box("door_head", (c.x, c.y - 0.04, 2.16), (1.36, 0.1, 0.08), trim, bevel=0.006)
    T.box("door_kick", (c.x, c.y - 0.05, 0.16), (1.1, 0.008, 0.28), T.mat("kick_steel", (0.4, 0.4, 0.38), 0.35, 1.0))
    T.box("door_slab", (c.x, c.y - 0.03, 1.05), (1.16, 0.05, 2.08),
          T.tex("metal_plate", scale=1.0, tint=(0.55, 0.6, 0.62), name="door_steel_lit"), bevel=0.006)
    for zz in (0.55, 1.55):
        T.box("door_rib", (c.x, c.y - 0.058, zz), (1.0, 0.006, 0.02), T.mat("door_rib", (0.25, 0.26, 0.25), 0.5, 0.6))
    T.box("door_lever", (c.x + 0.4, c.y - 0.1, 1.02), (0.14, 0.03, 0.025), T.mat("chrome", (0.6, 0.58, 0.55), 0.25, 1.0), bevel=0.006)
    T.spot("door_key", (c.x + 1.8, c.y - 3.0, 2.8), (c.x, c.y, 1.1), 500, (1.0, 0.8, 0.55), 30, 0.5)
    return dict(cams=[((-9.0, -19.0, 1.6), (1.0, 0.0, 3.0), 40), ((c.x + 1.0, c.y - 3.2, 1.4), (c.x, c.y, 1.1), 40, 4.0)])


def P2_14():
    mrg()
    T.model("WoodenTable_03", (2.0, -6.0, 0), 0, height=0.76)
    T.person("official", None, 90, name="clerk", seated=dict(seat=T.seat_at(2.0, -5.4)))
    from sb_p3 import container
    for i, x in enumerate((1.6, 2.0, 2.4)):
        container((x, -6.25, 0.77), 10 * i, name=f"qbox{i}")
    for i in range(4):
        y = -7.2 - i * 0.9
        stander("civil" if i % 2 else "worker", (2.0 + (i % 2) * 0.15, y), 90, name=f"q{i}")
    T.look((2, -7, 1), 7, fill=0.5, moon=0.4)
    return dict(cams=[((4.6, -11.6, 1.7), (2.0, -6.5, 1.1), 30)])


def P2_15():
    lab()
    for i, (x, hd) in enumerate(((-1.5, 90), (0.2, 90))):
        stander("tech", (x, 0.55), hd, name=f"lt{i}", look=(x + 0.3, 1.3, 0.92),
                act=lambda st, x=x: (st.hand("R", (x + 0.12, 1.05, 1.0), elbow=(0.7, 0.2, -0.8)), st.hand("L", (x - 0.12, 1.05, 1.0), elbow=(0.7, 0.2, -0.8))))
    T.look((-0.5, 1, 1), 5, fill=0.35, moon=0.3)
    return dict(cams=[((2.6, -1.6, 1.7), (-0.6, 1.1, 1.0), 30)])


def P2_16():
    lab(); T.look((-1.1, 1.3, 0.95), 2, fill=0.5, moon=0.4)
    for o in list(bpy.data.objects):
        if o.name.startswith("tray0_heap"):
            bpy.data.objects.remove(o)
    pw = T.tex("concrete", scale=14.0, tint=(0.55, 0.54, 0.52), name="powder_dust")
    T.sphere("powder_mound", (-1.1, 1.3, 0.93), 0.2, pw, scale=(1.15, 0.75, 0.12))
    T.spot("powder_rake", (-1.75, 1.15, 1.02), (-1.1, 1.3, 0.94), 1400, (1.0, 0.85, 0.65), 30, 0.6)
    T.cyl("scoop_handle", (-0.95, 1.22, 0.97), 0.006, 0.18, T.mat("steel_brushed", (0.55, 0.55, 0.53), 0.3, 1.0), verts=10, rot=(0, math.radians(70), 0.4))
    T.sphere("scoop_bowl", (-1.04, 1.26, 0.955), 0.025, T.mat("steel_brushed", (0.55, 0.55, 0.53), 0.3, 1.0), scale=(1.3, 1, 0.45))
    return dict(cams=[((-1.1, 0.78, 1.25), (-1.1, 1.3, 0.93), 45, 4.0)])


def P2_17():
    lab(); T.look((-0.35, 1.3, 0.95), 2, fill=0.5, moon=0.4)
    T.spot("chip_rake", (0.25, 1.05, 1.12), (-0.35, 1.3, 0.94), 900, (1.0, 0.8, 0.55), 30, 0.6)
    return dict(cams=[((0.05, 0.85, 1.2), (-0.35, 1.3, 0.93), 45, 4.0)])


def P2_18():
    X.slab((6, 4))
    X.figure("civil", (-0.7, 0, 0), 0, scale=1.0, name="person")
    u = SS.urn((0.8, 0, 0), s=3.0); X.paint([u] + list(u.children_recursive), hot=True)
    return dict(cams=[((0.1, -3.4, 1.7), (0.0, 0.0, 0.75), 35)], clip=False)


def chain_scene(hot=()):
    X.slab((12, 6))
    X.house((-4.6, 0.6, 0), 0.07, hot="house" in hot)
    X.funeral_home((-1.6, 0.2, 0), 0.07, hot="fh" in hot)
    X.road((-1.0, -0.4), (3.0, -0.4)); X.road((3.0, -0.4), (3.0, 1.0))
    X.crematory((3.6, 1.8, 0), 0.07, hot="crem" in hot)
    for (x, y) in ((2.0, 2.4), (4.8, 0.2), (5.2, 2.6), (2.4, 0.9)):
        TS.tree((x, y), 1.1, x * 40, var=int(x * 3) % 6)
    X.restyle_instances()


def P2_19():
    shd(); T.look((0, 0, 0.5), 6, fill=0.12, moon=0.12)
    return dict(cams=[((-2.6, 1.6, 1.6), (0.0, -1.8, 0.6), 24), ((-1.25, -0.3, 0.5), (-0.9, 0.5, 0.33), 55, 2.2)])


def P2_20():
    chain_scene()
    return dict(cams=[((-0.5, -5.6, 4.2), (-0.5, 0.6, 0.0), 30)], clip=False)


def P2_21():
    chain_scene()
    X.hearse((1.2, -0.4, 0), 0.07, hot=True, rz=0)
    X.line((-1.0, -0.4), (1.0, -0.4), z=0.02)
    return dict(cams=[((0.2, -2.2, 1.8), (1.0, 0.0, 0.1), 40)], clip=False)


def P2_22():
    fun()
    T.person("official", None, -90, name="director", seated=dict(seat=T.seat_at(11.0, 1.75)))
    for i, x in enumerate((10.4, 11.6)):
        T.person("civil", None, 90, name=f"rel{i}", seated=dict(seat=(x, -0.42, 0.47)))
    T.look((11, 0.6, 0.9), 5, fill=0.3, moon=0.25)
    return dict(cams=[((13.4, -2.4, 1.6), (11.0, 0.6, 0.85), 30)])


def P2_23():
    from sb_p1 import P1_37
    P1_37(); return dict(cams=[((11.45, 0.1, 0.93), (11.15, 0.47, 0.775), 55, 2.0)], luma=(12, 20))


def P2_24():
    gar()
    stander("official", (-2.5, -0.6), 0, name="driver",
            act=lambda st: (st.hand("L", (-2.35, -0.33, 0.9), elbow=(0.7, 0.2, -0.8)), st.hand("R", (-2.35, -0.87, 0.9), elbow=(0.7, 0.2, -0.8))))
    T.look((-0.5, 0, 1), 6, fill=0.3, moon=0.3)
    return dict(cams=[((-3.6, -3.6, 1.6), (0.0, 0.4, 0.9), 26), ((-2.6, -2.0, 0.7), (-1.4, -0.6, 0.85), 40, 2.8)])


def P2_25():
    X.slab((12, 8))
    X.crematory((0, 0.4, 0), 0.06, hot=True)
    import math as m
    for i in range(9):
        a = i / 9 * 2 * m.pi; p = (4.2 * m.cos(a), 0.4 + 2.8 * m.sin(a))
        X.funeral_home((p[0], p[1], 0), 0.035, rz=math.degrees(a) + 90)
        X.line((0, 0.4), p, z=0.02, r=0.018)
    return dict(cams=[((0, -3.0, 9.5), (0, 0.4, 0), 34)], luma=(20, 32), clip=False)


def P2_26():
    open_set("MAP", SS.build_MAP)
    import mapgeo as MG
    hub = MG.pin("NOBLE, GA")
    for nm, ll in (("CLEVELAND, TN", None), ("ATLANTA", None), ("BIRMINGHAM", None), ("CHATTANOOGA", None),
                   ("KNOXVILLE", (-83.92, 35.96)), ("ROME, GA", (-85.16, 34.26)), ("GADSDEN", (-86.01, 34.01)), ("DALTON", (-84.97, 34.77))):
        p = MG.pin(nm, ll, h=0.6)
        X.mats(); X.line(hub, p, z=0.55, r=0.03)
    T.area("map_key", (-6, -8, 16), (0, 2, 0), 10, 3500, (1.0, 0.85, 0.6))
    return dict(cams=[((0.5, -9.5, 10.0), (-0.2, 0.6, 0.3), 30)], luma=(14, 26), clip=False)


def split_scene(lit_far=False):
    X.slab((10, 6))
    X.house((-3.2, -1.2, 0), 0.06)
    X.funeral_home((-0.4, -0.6, 0), 0.06)
    for i, x in enumerate((-3.9, -3.6)):
        X.figure("civil", (x, -2.0, 0), 90, scale=0.06, name=f"fam{i}")
    X.crematory((2.8, 1.6, 0), 0.06, hot=lit_far)
    T.box("divider", (1.1, 0.4, 0.15), (0.04, 5.6, 0.3), X.CLAY)
    if not lit_far:
        T.spot("near_only", (-2, -4, 6), (-1.6, -1, 0), 2500, (0.9, 0.95, 1.0), 40)


def P2_28():
    split_scene(True)
    return dict(cams=[((-0.6, -3.4, 2.8), (2.4, 1.4, 0.2), 45, 1.6)], clip=False)


def P2_29():
    tsp(); T.look((-4, -25, 1), 14, **DUSK)
    return dict(cams=[((-9.5, -52, 1.6), (-4.5, -22, 1.4), 35)])


def P2_30():
    """A removal driver walks from the crematory door to the white cargo van (side door open), the boxed container
    carried in one hand at his side (back to camera)."""
    import poses as PO
    tsp()
    h = bpy.data.objects.get("cr_door_hinge")
    if h:
        h.rotation_euler.z = math.radians(-95)
    vn = TS.van((-2.0, -9.5, 0), 200, color=(0.86, 0.86, 0.85), side_open=1.0, name="removal")
    def pose(st):
        st.walk(0.25, stride=20)
        PO.arm_down(st.m.h, "R", out=0.14, fwd=0.02, bend=6); PO.grip(st.m.h, "R", 0.9)
    f = T.person("official", (0.2, -6.0), 228, name="driver", act=pose)
    bpy.context.view_layer.update()
    w = f["st"].wrist("R")
    rt = V((math.cos(math.radians(138)), math.sin(math.radians(138)), 0)) * 0.07
    T.box("carried_box", (w.x + rt.x * 1.6, w.y + rt.y * 1.6, w.z - 0.15), (0.14, 0.2, 0.22), T.mat("black_plastic", (0.02, 0.02, 0.022), 0.4, coat=0.3),
          bevel=0.008, rot=(0, 0, math.radians(228)))
    T.spot("van_cool", (1.0, -5.0, 3.0), (-2.0, -9.0, 1.1), 1000, (0.85, 0.9, 1.0), 40, 0.6)
    T.look((0.0, -7, 1), 8, **DUSK)
    return dict(cams=[((2.4, -3.95, 1.7), (-1.6, -8.6, 1.0), 30), ((-6.5, -6.0, 1.5), (-2.0, -9.5, 1.0), 30),
                      ((3.2, -7.4, 1.6), (1.5, -3.5, 1.2), 34)])


def P2_31():
    X.slab((12, 5))
    xs = (-2.4, -1.2, 0.0, 1.2, 2.4)
    for i, x in enumerate(xs):
        X.figure(["civil", "official", "worker", "official", "civil"][i], (x, 0, 0), -90, scale=0.32, name=f"relay{i}")
    X.box((0.0, -0.3, 0.0), 0.12)
    for a, b in zip(xs, xs[1:]):
        X.line((a + 0.25, -0.3), (b - 0.25, -0.3), z=0.02, r=0.012)
    return dict(cams=[((0.3, -3.4, 1.4), (0, 0, 0.3), 36)], clip=False)


def P2_32():
    X.slab((8, 5))
    T.cyl("tag_rail", (0, 0, 0.62), 0.012, 3.2, X.CLAY, verts=12, rot=(0, math.pi / 2, 0))
    paper = T.mat("tag_card", (0.55, 0.58, 0.62), 0.7)
    for i, x in enumerate((-1.2, -0.6, 0.0, 0.6, 1.2)):
        m = X.HOT if i == 2 else paper
        c = T.box(f"ctag{i}", (x, 0, 0.36), (0.16, 0.01, 0.28), m, rot=(0, 0, math.radians((i - 2) * 9)), bevel=0.01)
        T.cyl(f"ctag_str{i}", (x, 0, 0.56), 0.003, 0.14, X.CLAY, verts=6)
        T.cyl(f"ctag_eye{i}", (x, -0.008, 0.47), 0.012, 0.004, X.CLAY, verts=16, rot=(math.pi / 2, 0, 0))
    return dict(cams=[((0.4, -1.4, 0.55), (0.0, 0.0, 0.38), 45, 2.8)], clip=False)


# ---- funeral-home front counter (hub v2: cinematic beats in place of explainer runs)
CTR = (9.5, -1.8)


def counter(lamp=True):
    """A reception counter in the funeral home's office: panelled wood front, a darker top, a lamp and a card stand."""
    fun()
    wood = T.tex("dark_wooden_planks", scale=1.2, name="ctr_wood"); top = T.mat("ctr_top", (0.12, 0.08, 0.05), 0.35, coat=0.4)
    x, y = CTR
    T.box("counter_body", (x, y, 0.5), (2.4, 0.6, 1.0), wood, bevel=0.01)
    T.box("counter_top", (x, y, 1.02), (2.5, 0.66, 0.04), top, bevel=0.008)
    for k in range(4):
        T.box("counter_panel", (x - 0.9 + k * 0.6, y - 0.305, 0.5), (0.5, 0.01, 0.8), top, bevel=0.004)
    if lamp:
        T.model("desk_lamp_arm_01", (x + 0.95, y + 0.12, 1.04), 200, height=0.4)
    T.point("ctr_lamp", (x + 0.85, y + 0.0, 1.35), 25, (1.0, 0.68, 0.35), soft=0.05)
    T.area("ctr_fill", (x + 1.5, y - 2.2, 2.5), (x, y, 1.0), 2.5, 90, (1.0, 0.78, 0.5))
    return x, y


def ctr_box(loc, name="ctr_container"):
    return T.box(name, loc, (0.2, 0.15, 0.22), T.mat("black_plastic", (0.02, 0.02, 0.022), 0.4, coat=0.3), bevel=0.008)


def phone_prop(name="phone"):
    return T.box(name, (0, 0, 0), (0.012, 0.036, 0.09), T.mat("phone_black", (0.02, 0.02, 0.025), 0.3), bevel=0.006)


def P2_18b():
    x, y = counter(lamp=False)
    ctr_box((x - 0.05, y + 0.02, 1.15))
    stander("official", (x + 0.15, y + 0.6), -90, name="director",
            act=lambda st: st.hand("R", (x + 0.07, y + 0.03, 1.13), elbow=(0.7, 0.2, -0.8)))
    stander("civil", (x - 0.25, y - 0.6), 90, name="relative",
            act=lambda st: st.hand("R", (x - 0.17, y - 0.03, 1.13), elbow=(0.7, -0.2, -0.8)))
    T.look((x, y, 1.1), 3, fill=0.4, moon=0.3)
    return dict(cams=[((x + 1.7, y - 0.3, 1.3), (x, y, 1.12), 40, 2.8)])


def P2_20b():
    x, y = counter()
    stander("official", (x + 0.2, y + 0.75), -90, name="director", look=(x, y - 0.8, 1.5))
    for i, (dx, role) in enumerate(((-0.45, "civil"), (0.15, "worker"))):
        stander(role, (x + dx, y - 0.85), 90, name=f"fam{i}", look=(x + 0.2, y + 0.75, 1.5))
    T.look((x, y, 1.1), 4, fill=0.4, moon=0.3)
    return dict(cams=[((x + 3.4, y - 3.6, 1.7), (x - 0.2, y + 0.1, 1.1), 30)])


def P2_21b():
    from sb_p3 import fhx
    fhx()
    h = TS.hearse((3.0, -4.6, 0), 205)
    for s_ in (-1, 1):
        T.spot(f"hearse_hl{s_}", (3.0 - 2.7 * math.cos(math.radians(205)) + s_ * 0.3, -4.6 - 2.7 * math.sin(math.radians(205)), 0.8),
               (-3.0, -8.5, 0.0), 300, (1.0, 0.9, 0.7), 40, 0.5)
    T.look((3, -4.6, 1), 10, sun_e=0.6, sun_dir=(4, 250))
    return dict(cams=[((-2.8, -9.2, 0.6), (2.6, -4.4, 1.0), 30)])


def P2_27():
    fun()
    stander("official", (12.2, 1.25), 200, name="director", look=(10.5, 0.4, 1.3), act=lambda st: st.phone("R", phone_prop()))
    T.look((11.6, 1.0, 1.2), 4, fill=0.35, moon=0.3)
    return dict(cams=[((9.0, -1.4, 1.45), (11.8, 1.1, 1.25), 34)])


def P2_32b():
    import poses as PO
    x, y = counter(lamp=False)
    T.sheet_of_paper("release_form", (x - 0.25, y - 0.05, 1.042), 10, "form", 2)
    ctr_box((x + 0.25, y + 0.05, 1.15))
    f = stander("civil", (x - 0.25, y - 0.6), 90, name="signer",
                act=lambda st: (st.hand("R", (x - 0.2, y - 0.08, 1.1), elbow=(0.7, -0.2, -0.8)), PO.grip(st.m.h, "R", 0.75)))
    bpy.context.view_layer.update()
    w = f["st"].wrist("R"); tgt = V((x - 0.2, y - 0.08, 1.1)); d = tgt - w; d.z = 0; d.normalize()
    tip = V((tgt.x + d.x * 0.07, tgt.y + d.y * 0.07, 1.046)); top = tip - d * 0.05 + V((0, 0, 0.13))
    ax = top - tip
    pen = T.cyl("pen", tuple((tip + top) / 2), 0.0045, ax.length, T.mat("pen_black", (0.02, 0.02, 0.02), 0.3), verts=10)
    pen.rotation_euler = ax.to_track_quat('Z', 'Y').to_euler()
    T.look((x, y, 1.05), 2, fill=0.4, moon=0.3)
    return dict(cams=[((x + 0.55, y - 0.75, 1.5), (x - 0.18, y - 0.05, 1.05), 45, 2.8)])
