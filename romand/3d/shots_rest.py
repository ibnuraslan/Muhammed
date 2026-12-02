"""Romand P1 storyboard v2: the non-forest shots (dinner, Paris, family, houses, WHO, Lyon). Imported by sb_v2."""
import math, random
import bpy
from mathutils import Vector
import rk, rprops as PR, rassets as RA, sets_v2 as V
from sb_v2 import P, face, car_people

M = rk.M


def _table_dressing(prefix, c, L, n_cand=2):
    """Candles, bottles and place settings down a table centred at c (top height c.z), long side along X."""
    RA.ph("brass_candleholders", (c.x - L * 0.18, c.y, c.z), 0, scale=0.7, name=prefix + "_cand")
    RA.ph("wine_bottles_01", (c.x + L * 0.2, c.y, c.z), 0, scale=0.8, name=prefix + "_wine")


# ================================================================================================ FTB: the politician's dinner
def x05():   # They are supposed to be going to dinner
    H = V.house_ext("manor", (0, 5.0, 0), 0, size=22, ground_tex="gravel_concrete", gscale=0.35, gk=0.7,
                    gsize=(48, 36), trees=16, shrubs=0, keep=[(0, -2.0, 6.0)])
    lo, hi = H["lo"], H["hi"]
    xc = lo.x + 0.62 * (hi.x - lo.x)
    door = Vector((xc, lo.y - 0.05, 0))
    rk.box("manor_door", (xc, lo.y - 0.03, 1.1), (1.2, 0.06, 2.2), M()["win"])          # the lit open doorway
    rk.area("door_spill", (xc, lo.y - 0.4, 1.4), (xc, lo.y - 3.0, 0), 1.2, 260, (1.0, 0.62, 0.22))
    P("host", door + Vector((0.0, -0.45, 0)), door + Vector((-1.5, -4, 0)), pose="gesture", seed=11)
    P("guest_m", door + Vector((-1.4, -3.0, 0)), door, pose="walk", seed=12)
    P("guest_w", door + Vector((-0.6, -3.4, 0)), door, pose="walk", kind="woman", seed=13)
    for i, x in enumerate((-4.0, 4.0)):
        RA.ph("street_lamp_02", door + Vector((x, -2.2, 0)), 0, name=f"glamp{i}")
        V.lamp(f"glamp_l{i}", door + Vector((x, -2.2, 1.6)), 40, 0.07, bulb=False)
    V.lights(door + Vector((0, -2, 0)), 14, fill=1.3, pool=door + Vector((-0.6, -2.4, 0)), pool_e=1.0,
             fig_target=door + Vector((-0.8, -2.2, 1.1)))
    rk.camera(door + Vector((-7.5, -15.0, 6.0)), door + Vector((-1.0, -0.5, 2.0)), lens=35)


def x06():   # at the country home of an important politician
    V.room("dr", 8.0, 6.0, 2.9, floor="herringbone_parquet", wall="painted_plaster_wall", walls=("back", "left"))
    T = RA.ph("painted_wooden_table", (0, 0.2, 0), 0, name="dtable")
    lo, hi = RA.box_of(T); top = Vector((0, 0.2, hi.z))
    _table_dressing("dt", top, hi.x - lo.x)
    seats = []
    xs = (-0.8, 0.0, 0.8)
    for i, x in enumerate(xs):
        for s in (-1, 1):
            hd = 0 if s > 0 else 180        # +Y side faces -Y (heading 0) toward the table, -Y side faces +Y
            g = V.seat_obj("dining_chair_02", (x, 0.2 + s * 0.93, 0), hd, name=f"dch{i}{s}")
            seats.append((g, hd))
    gh = V.seat_obj("dining_chair_02", (1.75, 0.2, 0), -90, name="dch_head")
    kinds = ["man", "woman", "old_man", "woman", "man", "old_woman"]
    empty = {1, 4}                   # two places still empty: theirs
    for i, (g, hd) in enumerate(seats):
        if i in empty:
            continue
        V.sit_on(f"guest{i}", g, hd, kinds[i], "sit_table" if i % 2 else "sit_talk", seed=20 + i)
    P("host", (2.25, 0.85), (0, 0.2), pose="gesture", seed=30)
    RA.ph("ClassicConsole_01", (-1.2, 2.72, 0), 0, name="console")
    RA.ph("hanging_picture_frame_01", (1.2, 2.98, 1.4), 0, name="pic1")
    RA.ph("Chandelier_01", (0, 0.2, 1.75), 0, name="chand")
    V.lamp("chand_l", (0, 0.2, 2.05), 90, 0.08, bulb=False)
    V.lights(Vector((0, 0.2, 0.8)), 7, fill=1.0, pool=(0, 0.2, 0.8), pool_e=1.0, fig_target=(0, 0.2, 1.0))
    rk.camera((-4.2, -5.0, 3.6), (0.3, 0.3, 0.7), lens=32)


# ================================================================================================ the money, the doctor
def _cafe():
    V.room("cafe", 7.0, 5.0, 3.0, floor="brown_floor_tiles", fscale=0.5, wall="painted_plaster_wall", walls=("back", "left"))
    RA.ph("ClassicConsole_01", (-2.6, 2.2, 0), 0, name="bar")
    for i, (x, y) in enumerate(((1.6, 1.1), (-1.4, -0.6))):
        t = RA.ph("gallinera_table", (x, y, 0), 0, name=f"ctab{i}")
        for k, hd in enumerate((90, -90)):
            V.seat_obj("gallinera_chair", (x - 0.62 if hd == 90 else x + 0.62, y, 0), hd, name=f"cch{i}{k}")
    for i, x in enumerate((-1.8, 0.4, 2.4)):
        RA.ph("caged_hanging_light", (x, 0.3, 2.4), 0, scale=0.6, name=f"cl{i}")


def s14():   # She has trusted this man
    _cafe()
    V.bistro_table("ctab_main", (0.2, 0.0), r=0.38)
    a = V.seat_obj("painted_wooden_chair_01", (-0.52, 0.0, 0), 90, name="ch_r")
    b = V.seat_obj("painted_wooden_chair_01", (0.92, 0.0, 0), -90, name="ch_c")
    V.sit_on("romand", a, 90, "man", "sit_rest", seed=1)
    V.sit_on("chantal", b, -90, "woman", "sit_rest", seed=2, extra=[("neck_06", Vector((1, 0, 0)), 6)])
    RA.ph("tea_set_01", (0.2, 0.0, 0.74), 0, scale=0.35, name="cups")
    P("waiter", (-2.4, 1.5), (0.2, 0), pose="stand", seed=3)
    V.lamp("cafe_l", (0.2, 0.0, 2.1), 70, 0.07)
    V.lights(Vector((0.2, 0, 0.8)), 6, fill=0.9, pool=(0.2, 0, 0.6), pool_e=0.9, fig_target=(0.2, 0, 1.0), key_from=(-1.5, -3.5, 3.0))
    rk.camera((-0.6, -3.9, 2.0), (0.2, 0.1, 0.85), lens=35)


def _apartment(prefix="apt"):
    V.room(prefix, 6.0, 5.0, 2.8, floor="herringbone_parquet", wall="painted_plaster_wall", walls=("back", "left"))
    RA.ph("wooden_bookshelf_worn", (-1.8, 2.15, 0), 0, name=prefix + "_shelf")
    RA.ph("hanging_picture_frame_01", (0.6, 2.48, 1.5), 0, name=prefix + "_pic")
    s = V.seat_obj("sofa_02", (1.4, 1.6, 0), 0, name=prefix + "_sofa")
    RA.ph("coffee_table_round_01", (1.4, 0.5, 0), 0, scale=0.7, name=prefix + "_ct")
    RA.ph("potted_plant_01", (-2.6, 1.9, 0), 0, name=prefix + "_plant")
    return s


def s15():   # with a large amount of money.
    _apartment()
    V.bistro_table("atable", (-0.6, 0.2), rect=(0.9, 0.7))
    a = V.seat_obj("painted_wooden_chair_01", (-1.45, 0.2, 0), 90, name="ach_c")
    b = V.seat_obj("painted_wooden_chair_01", (0.25, 0.2, 0), -90, name="ach_r")
    V.sit_on("chantal", a, 90, "woman", "sit_rest", seed=2)
    V.sit_on("romand", b, -90, "man", "sit_rest", seed=1)
    env = V.hot_envelope("money", (-0.6, 0.2, 0.74 + 0.026), rz=8)
    V.lamp("apt_lamp", (-0.6, 0.2, 2.0), 70, 0.08)
    V.lights(Vector((-0.6, 0.2, 0.8)), 6, fill=0.9, pool=(-0.6, 0.2, 0.0), pool_e=0.9, fig_target=(-0.6, 0.2, 1.0))
    rk.camera((0.6, -3.3, 2.1), (-0.6, 0.3, 0.8), lens=35)


# ================================================================================================ PAR: Paris, her apartment
def _paris(car=True, car_kw=None):
    V.ground("par_road", (40, 30), V.tex("asphalt_02", 0.35, 0.6), fade=(10, 17))
    V.ground("par_pave", (24, 3.2), V.tex("cobblestone_floor_01", 0.6, 0.7), center=(0, 2.6), z=0.12)
    B = RA.sf("paris", (0, 7.6, 0.0), 90, height=22.0, name="pbuild")
    B2 = RA.sf("paris", (-11.5, 7.6, 0.0), 90, height=22.0, name="pbuild2")
    lamp = RA.ph("street_lamp_01", (3.6, 1.6, 0.12), 0, name="plamp")
    V.lamp("plamp_l", (3.6, 1.45, 3.75), 120, 0.1, bulb=False)
    c = PR.car405("car", (0.2, -0.05, 0), 0.0, **(car_kw or dict(lights=True, dome=6.0))) if car else None
    return c


def s18():   # he will drive her back to her apartment
    c = _paris(car_kw=dict(lights=True, door_r=0.0, dome=10.0))
    car_people(c)
    V.lights(Vector((0.5, 1.0, 0)), 12, fill=1.1, pool=(0.5, 0.2, 0), pool_e=1.2, fig_target=(0.2, 0, 1.1))
    rk.camera((-7.5, -9.0, 6.5), (0.8, 1.4, 1.6), lens=32)


def s19():   # and ask her to keep quiet
    c = _paris(car_kw=dict(lights=False, door_r=1.0, dome=10.0))
    lo, hi = RA.box_of(bpy.data.objects["pbuild"])
    door = Vector((0.6, 4.85, 0.384))          # on the building's own raised pavement, just in front of the facade
    ch = P("chantal", door + Vector((0.3, 0.15, 0)), door + Vector((-0.9, -0.7, 0)), pose="listen", kind="woman", seed=2)
    ro = P("romand", door + Vector((-0.95, -0.7, 0)), door + Vector((0.3, 0.15, 0)), pose="hand_up", seed=1)
    V.lamp("door_lamp", door + Vector((0.3, 0.6, 2.6)), 80, 0.06)
    V.lights(door + Vector((-0.3, -0.3, 0)), 7, fill=0.9, pool=door + Vector((-0.3, -0.3, 0)), pool_e=1.0,
             fig_target=door + Vector((-0.3, -0.3, 1.1)), key_from=(-2.0, -3.0, 2.5))
    rk.camera(door + Vector((-3.6, -6.2, 2.6)), door + Vector((0.0, 0.4, 1.9)), lens=32)


def s25():   # (disclaimer plate, no VO): the empty Paris street at night
    _paris(car=False)
    V.lights(Vector((0, 2, 0)), 14, fill=1.0, pool=(3.6, 1.4, 0), pool_e=1.0)
    rk.camera((-9.0, -12.0, 4.5), (0.5, 3.0, 4.0), lens=32)


# ================================================================================================ the family (Prevessin, Clairvaux)
def _living(prefix="liv"):
    V.room(prefix, 6.5, 5.0, 2.7, floor="rectangular_parquet", wall="painted_plaster_wall", walls=("back", "left", "right"))
    sofa = V.seat_obj("Sofa_01", (-0.6, 1.7, 0), 0, name=prefix + "_sofa")
    arm = V.seat_obj("ArmChair_01", (1.9, 1.0, 0), -45, name=prefix + "_arm")
    RA.ph("CoffeeTable_01", (-0.5, 0.6, 0), 0, scale=0.8, name=prefix + "_ct")
    RA.ph("Television_01", (-2.6, -0.4, 0.62), 90, name=prefix + "_tv")
    RA.ph("drawer_cabinet", (-2.9, -0.4, 0), 90, scale=0.4, name=prefix + "_tvstand")
    RA.ph("Shelf_01", (2.6, 2.3, 0), 0, name=prefix + "_shelf")
    RA.ph("hanging_picture_frame_01", (-0.6, 2.48, 1.55), 0, name=prefix + "_pic")
    return sofa, arm


def s20():   # What she does not yet know is that his wife,
    H = _romand_house(snow=True)
    lo, hi = H["lo"], H["hi"]
    xc = (lo.x + hi.x) / 2 - 0.4
    door = Vector((xc, lo.y - 1.2, 0))
    fl = P("florence", door + Vector((0.0, -0.4, 0)), door + Vector((0.6, -6.0, 0)), pose="stand", kind="woman", seed=7)
    V.lamp("porch", door + Vector((0.0, 0.3, 2.6)), 160, 0.08)
    V.lamp("street", (6.5, -5.0, 4.0), 220, 0.1)
    RA.ph("street_lamp_01", (6.5, -4.85, 0), 0, name="slamp")
    V.lights(door + Vector((0, -1.0, 0)), 12, fill=1.0, pool=door + Vector((0, -0.8, 0)), pool_e=1.0, fig_target=door + Vector((0, -0.4, 1.1)),
             key_from=(1.5, -3.5, 3.0))
    rk.camera(door + Vector((5.0, -11.5, 3.6)), door + Vector((-0.4, 2.0, 2.3)), lens=32)


def s21():   # his two children, / and both his parents / are already dead. (P1-21+22+23 merged)
    V.ground("snow_all", (60, 36), V.tex("snow_02", 0.3, 0.95), fade=(16, 26))
    A = RA.sf("romand_house", (-8.5, 4.0, 0), 0, size=14.0, name="home_prevessin")
    B = RA.sf("parents_house", (9.0, 4.0, 0), 0, size=12.0, name="home_clairvaux")
    rng = random.Random(21)
    for i in range(18):
        x = rng.uniform(-26, 26); y = rng.uniform(9, 17)
        PR.bare_tree(f"snow_tree{i}", (x, y, 0), rng.uniform(7, 11), seed=400 + i)
    for i, x in enumerate((-8.5, 9.0)):
        rk.area(f"house_wash{i}", (x - 2.0, -9.0, 7.0), (x, 4.0, 2.5), 6.0, 2600, (1.0, 0.62, 0.22))
    # dawn after: Romand alone, walking away from the dark family home to his car
    PR.car405("car", (-3.0, -3.2, 0), math.radians(10), lights=False, beams=False, dome=0.0)
    P("romand", (-6.2, -1.4), (-3.5, -3.0), pose="walk", seed=1)
    V.lights(Vector((-4.5, -1.5, 0)), 20, fill=1.0, moon=1.3, pool=(-5.0, -2.0, 0), pool_e=1.0, fig_target=(-6.2, -1.4, 1.1))
    rk.camera((-1.0, -24.0, 9.0), (-1.0, 3.0, 2.2), lens=32)


def x21_old():   # his two children,
    V.room("kit", 5.5, 4.5, 2.7, floor="brown_floor_tiles", fscale=0.5, wall="painted_plaster_wall", walls=("back", "left"))
    T = RA.ph("WoodenTable_01", (0, 0.4, 0), 0, name="ktable")
    lo, hi = RA.box_of(T)
    c1 = V.seat_obj("painted_wooden_chair_01", (-0.45, -0.2, 0), 0 + 180, name="kch1")
    c2 = V.seat_obj("painted_wooden_chair_01", (0.45, -0.2, 0), 180, name="kch2")
    k1 = V.sit_on("caroline", c1, 180, "girl", "sit_child", seed=8, h=0.5)
    k2 = V.sit_on("antoine", c2, 180, "child", "sit_child", seed=9, h=0.5)
    for i, x in enumerate((-0.45, 0.45)):
        rk.box(f"paper{i}", (x, 0.25, hi.z + 0.003), (0.3, 0.21, 0.004), M()["paper"])
    RA.ph("chess_set", (0.6, 0.65, hi.z), 0, scale=0.5, name="toy")
    RA.ph("rubber_duck_toy", (-0.75, 0.62, hi.z), 0, scale=0.45, name="duck")
    P("florence", (1.6, 1.3), (0, 0.3), pose="look_down", kind="woman", seed=7)
    RA.ph("drawer_cabinet", (-1.6, 2.0, 0), 0, scale=0.6, name="kcab")
    V.lamp("klamp", (0, 0.4, 1.9), 70, 0.08)
    V.lights(Vector((0, 0.3, 0.6)), 5, fill=0.9, pool=(0, 0.2, 0.5), pool_e=1.0, fig_target=(0, 0, 0.8), key_from=(1.0, -3.0, 2.5))
    rk.orbit_cam((0.1, 0.2, 0.6), -70, 38, 4.6, lens=35)


def _parents_house(snow=False):
    return V.house_ext("parents_house", (0, 5.0, 0), 0, size=13.0, ground_tex="sparse_grass", gscale=0.35, gk=0.6,
                       gsize=(40, 30), trees=10, shrubs=8, snow=snow, keep=[(0, -1.5, 5.0)])


def x22():   # and both his parents
    H = _parents_house()
    lo, hi = H["lo"], H["hi"]
    door = Vector(((lo.x + hi.x) / 2 - 0.6, lo.y - 0.5, 0))
    P("aime", door + Vector((-0.45, -0.3, 0)), door + Vector((0, -6, 0)), pose="stand", kind="old_man", seed=11)
    P("annemarie", door + Vector((0.45, -0.25, 0)), door + Vector((0, -6, 0)), pose="stand", kind="old_woman", seed=12)
    V.lamp("porch", door + Vector((0, 0.1, 2.4)), 90, 0.08)
    V.lights(door + Vector((0, -1, 0)), 10, fill=1.1, pool=door + Vector((0, -0.6, 0)), pool_e=1.0, fig_target=door + Vector((0, -0.4, 1.1)))
    rk.camera(door + Vector((4.5, -8.5, 3.2)), door + Vector((0, 0.4, 2.0)), lens=32)


def s26():   # To the people around him, Romand has been a successful medical researcher,
    H = _parents_house()
    T = RA.ph("painted_wooden_table", (0, -3.0, 0), 0, name="gtable")
    lo, hi = RA.box_of(T); top = Vector((0, -3.0, hi.z))
    _table_dressing("gt", top, hi.x - lo.x)
    who = [("florence", "woman", 1), ("caroline", "girl", 1), ("antoine", "child", -1), ("aime", "old_man", -1),
           ("annemarie", "old_woman", 1)]
    xs = {"florence": -0.6, "caroline": 0.35, "annemarie": 1.0, "antoine": 0.35, "aime": -0.6}
    for i, (nm, kd, s) in enumerate(who):
        hd = 0 if s > 0 else 180
        g = V.seat_obj("painted_wooden_chair_01", (xs[nm], -3.0 + s * 0.85, 0), hd, name=f"gch{i}")
        child = kd in ("girl", "child")
        V.sit_on(nm, g, hd, kd, "sit_child" if child else ("sit_table" if i % 2 else "sit"), seed=40 + i, h=0.5 if child else None)
    gr = V.seat_obj("painted_wooden_chair_01", (-1.75, -3.0, 0), 90, name="gch_head")
    V.sit_on("romand", gr, 90, "man", "sit_talk", seed=1)
    V.lights(Vector((0, -3.0, 0.8)), 9, fill=1.3, pool=(0, -3.0, 0.6), pool_e=1.2, fig_target=(-0.2, -3.0, 1.0), moon=1.3)
    rk.camera((-5.6, -8.6, 4.2), (0.0, -2.6, 0.8), lens=35)


def _romand_house(snow=False, trees=12):
    return V.house_ext("romand_house", (0, 6.0, 0), 0, size=15.0, snow=snow, trees=trees, shrubs=10,
                       drive=((4.0, 0.5), (4.0, 9.0)), keep=[(4.0, -1.0, 3.0), (0, -1.0, 4.0)])


def s27():   # a husband, a father, and a dependable member of the family
    H = _romand_house()
    fam = [("aime", "old_man", -1.9, 0.6), ("annemarie", "old_woman", -1.15, 0.65), ("romand", "man", -0.35, 0.55),
           ("florence", "woman", 0.45, 0.55), ("caroline", "girl", -0.1, -0.15), ("antoine", "child", 0.55, -0.2)]
    for i, (nm, kd, x, y) in enumerate(fam):
        P(nm, (x, y), (x * 0.3, -8), pose="stand", kind=kd, seed=50 + i)
    V.lights(Vector((-0.3, 0.3, 0)), 9, fill=1.3, pool=(-0.3, 0.2, 0), pool_e=1.2, fig_target=(-0.3, 0.3, 1.0), moon=1.3,
             key_from=(1.5, -4.0, 3.5))
    rk.camera((1.6, -7.6, 2.6), (-0.4, 1.2, 1.4), lens=32)


def x23():   # are already dead
    H = _romand_house(snow=True)
    c = PR.car405("car", (4.0, -1.6, 0), math.radians(-90), lights=False, beams=False, dome=0.0)
    P("romand", (3.0, 0.6), (4.0, -1.0), pose="walk", seed=1)
    V.lamp("street", (7.0, -3.5, 4.0), 260, 0.12)
    RA.ph("street_lamp_01", (7.0, -3.35, 0), 0, name="slamp")
    V.lights(Vector((2.5, 1.0, 0)), 15, fill=0.9, pool=(3.4, -0.2, 0), pool_e=1.1, fig_target=(3.0, 0.6, 1.1))
    rk.camera((-9.0, -14.0, 11.0), (1.0, 2.2, 1.5), lens=35)


def s31():   # The murders happen in January 1993.
    H = _romand_house(snow=True)
    P("romand", (0.6, -1.0), (0.2, 4.0), pose="stand", seed=1)
    lo, hi = H["lo"], H["hi"]
    V.lamp("porch", ((lo.x + hi.x) / 2, lo.y - 0.6, 2.4), 110, 0.08)
    V.lights(Vector((0.4, 0.5, 0)), 10, fill=0.9, pool=(0.5, -0.6, 0), pool_e=1.0, fig_target=(0.6, -1.0, 1.1), key_from=(2.0, 2.5, 3.0),
             rim_from=(-1.5, 2.0, 2.0))
    rk.camera((1.6, -6.2, 1.5), (0.2, 3.0, 2.0), lens=30)


# ================================================================================================ WHO, the study, the money
def s28():   # The investigation will discover that the researcher has no job,
    V.ground("plaza", (56, 40), V.tex("precast_stone_paving", 0.3, 0.75), fade=(14, 22))
    B = RA.sf("institution", (0, 12.0, 0), 0, height=18.0, name="who")
    blo, bhi = RA.box_of(B)
    yb = blo.y - 2.0
    V.flags("flags", (0.0, yb, 0), n=7, gap=1.8, h=8.0)
    ro = P("romand", (2.4, yb - 3.2), (8.0, yb - 3.4), pose="walk", seed=1)
    h = rk.bone_world(ro, "hand_r_051")
    case = rk.box("briefcase", h + Vector((0, 0, -0.37)), (0.42, 0.1, 0.32), M()["dark"], bevel=0.01)
    P("worker1", (-3.5, yb - 1.0), (-3.0, yb + 6.0), pose="walk", seed=2)
    P("worker2", (-1.2, yb - 1.6), (0.5, yb + 6.0), pose="walk", kind="woman", seed=3)
    V.lights(Vector((0, yb, 0)), 18, fill=1.3, pool=(2.4, yb - 3.2, 0), pool_e=1.1, fig_target=(2.4, yb - 3.2, 1.1), moon=1.4)
    rk.area("facade_wash", (0, yb - 14.0, 10.0), (0, blo.y + 1.0, 6.0), 14.0, 9000, (1.0, 0.62, 0.22))
    rk.camera((-7.0, yb - 15.0, 3.6), (1.0, yb + 1.0, 5.0), lens=26)


def s29():   # the doctor has no qualification,
    V.room("study", 4.6, 4.0, 2.7, floor="rectangular_parquet", wall="painted_plaster_wall", walls=("back", "left"))
    D = RA.ph("metal_office_desk", (0.2, 0.9, 0), 0, scale=0.8, name="desk")
    lo, hi = RA.box_of(D)
    RA.ph("desk_lamp_arm_01", (-0.35, 1.05, hi.z), 0, scale=0.8, name="dlamp")
    V.lamp("dlamp_l", (-0.2, 0.95, hi.z + 0.45), 25, 0.04, bulb=False)
    ch = V.seat_obj("GreenChair_01", (0.2, -0.12, 0), 180, name="dchair")
    ro = V.sit_on("romand", ch, 180, "man", "sit_rest", seed=1, extra=[("neck_06", Vector((1, 0, 0)), 14)])
    RA.ph("book_encyclopedia_set_01", (0.6, 1.0, hi.z), 0, scale=0.6, name="books")
    RA.ph("wooden_bookshelf_worn", (-1.7, 1.75, 0), 0, name="sshelf")
    fr = RA.ph("fancy_picture_frame_01", (0.6, 1.98, 1.7), 0, scale=1.1, name="diploma")
    rk.box("diploma_blank", (0.6, 1.965, 1.7), (0.5, 0.006, 0.36), M()["dark"])
    V.lights(Vector((0.2, 0.6, 0.8)), 5, fill=0.8, pool=(0.3, 0.8, 0.8), pool_e=0.9, fig_target=(0.2, 0.2, 1.0), key_from=(1.5, -2.5, 2.5))
    rk.spot("diploma_spot", (0.6, 0.8, 2.6), (0.6, 1.98, 1.7), 120, (1.0, 0.85, 0.6), size_deg=22, blend=0.5)
    rk.camera((1.9, -2.6, 2.0), (0.3, 1.0, 1.3), lens=32)


def s30():   # and the money supporting his household belongs to people who think he is investing it for them.
    sofa, arm = _living("old")
    V.sit_on("old_w", sofa, 0, "old_woman", "sit", seed=61)
    om = P("old_m", (-0.35, -0.3), (1.15, -0.3), pose="hold_out", kind="old_man", seed=62)
    ro = P("romand", (1.15, -0.3), (-0.35, -0.3), pose="hold_out", seed=1, extra=[("lowerarm_l_025", Vector((1, 0, 0)), 20),
                                                                                ("lowerarm_r_050", Vector((1, 0, 0)), 20)])
    h1 = rk.bone_world(om, "hand_l_026"); h2 = rk.bone_world(om, "hand_r_051")
    V.hot_envelope("money", (h1 + h2) / 2 + Vector((0.06, 0, 0.03)), rz=0)
    V.lamp("old_lamp", (-2.2, 1.9, 1.6), 70, 0.08)
    V.lights(Vector((0.4, 0.0, 0.8)), 6, fill=0.9, pool=(0.4, -0.3, 0), pool_e=0.9, fig_target=(0.4, -0.3, 1.1), key_from=(0.5, -3.5, 2.5))
    rk.camera((0.55, -4.6, 1.75), (0.4, 0.2, 1.0), lens=32)


# ================================================================================================ Lyon, 1975
def s32():   # The deception that precedes them takes us back eighteen years,
    V.room("stu", 4.2, 3.8, 2.6, floor="rectangular_parquet", wall="painted_plaster_wall", walls=("back", "left"))
    RA.ph("old_bed_frame", (-1.15, 1.0, 0), 90, name="sbed")
    RA.ph("vintage_suitcase", (0.2, -0.9, 0), 0, scale=0.8, name="cases")
    D = RA.ph("WoodenTable_01", (1.15, 1.35, 0), 90, scale=0.9, name="sdesk")
    lo, hi = RA.box_of(D)
    RA.ph("desk_lamp_arm_01", (1.2, 1.6, hi.z), 0, scale=0.7, name="slamp")
    RA.ph("book_encyclopedia_set_01", (1.05, 1.1, hi.z), 90, scale=0.5, name="sbooks")
    RA.ph("wooden_bookshelf_worn", (0.2, 1.75, 0), 0, scale=0.8, name="sshelf")
    V.lamp("stu_l", (0.3, 0.4, 2.2), 70, 0.07)
    V.lamp("stu_desk", (1.15, 1.45, hi.z + 0.35), 25, 0.04, bulb=False)
    ro = P("romand", (0.35, 0.2), (0.25, 1.75), pose="reach", seed=70)
    V.lights(Vector((0.2, 0.6, 0.6)), 5, fill=0.9, pool=(0.3, 0.4, 0.0), pool_e=1.1, fig_target=(0.35, 0.2, 1.0), key_from=(1.5, -2.5, 2.5))
    rk.camera((2.2, -2.9, 2.3), (-0.1, 0.8, 0.9), lens=30)


def s33():   # to medical school in Lyon.
    V.ground("court", (46, 34), V.tex("precast_stone_paving", 0.3, 0.75), fade=(12, 19))
    for i in range(5):
        RA.sf("faculty", (-12.4 + i * 6.2, 9.0, 0), 0, height=13.0, name=f"fac{i}")
    rng = random.Random(33)
    spots = [(-4.2, 2.0), (-2.6, 3.4), (-0.4, 4.0), (2.2, 3.0), (3.8, 4.6), (5.4, 2.4), (-5.6, 4.8)]
    for i, (x, y) in enumerate(spots):
        P(f"st{i}", (x, y), (x + rng.uniform(-3, 3), 9.0 if i % 2 else -6.0), pose="walk", kind="woman" if i % 3 == 1 else "man", seed=80 + i)
    ro = P("romand", (0.6, -0.8), (0.0, 7.0), pose="walk", seed=70)
    case = rk.box("satchel", rk.bone_world(ro, "hand_r_051") + Vector((0, 0, -0.36)), (0.36, 0.1, 0.28), M()["dark"], bevel=0.01)
    V.lights(Vector((0, 3.0, 0)), 15, fill=1.3, pool=(0.5, 1.0, 0), pool_e=1.0, fig_target=(0.6, -0.8, 1.1), moon=1.4)
    rk.camera((-6.0, -12.0, 5.0), (0.5, 3.5, 3.5), lens=32)
