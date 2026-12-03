"""Trepal Part 4 (the neighbour) and Part 5 (next door) storyboard.   python3 sb_p4.py P4-07 /out/dir"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import tk, rk, tsets as T
from sb_p1 import finish, alt_world
from sb_p2 import exp_finish
from sb_p3 import evidence_bag

SHOTS = {}
Y = (0.78, 1.0, 0.0)


def shot(sid):
    def d(f):
        SHOTS[sid] = f
        return f
    return d


def desk_macro():
    T.box("desk", (0, 0, 0.73), (1.4, 0.8, 0.04), T.tex("wood_floor", 1.2, (0.55, 0.42, 0.3)))
    rk.spot("mkey", (0.4, -0.6, 1.5), (0, 0, 0.75), 180, (1.0, 0.85, 0.62), 40, 0.7, 0.15)


def day(center=(0, 0), elev=48, azim=-50):
    """Clear Florida daytime: high warm-white sun, bright blue-grey sky fill, a far sky backdrop."""
    T.sun_key(elev=elev, azim=azim, energy=8.0, color=(1.0, 0.88, 0.7), angle=1.5)
    rk.world_color((0.42, 0.5, 0.62), 1.2)
    T.sky_backdrop(center=center, dist=60, warm=(0.95, 0.85, 0.7), cool=(0.45, 0.6, 0.85), strength=2.2)


def clear_view(cam, tgt, r=1.6, keep=3.0):
    """Hide set dressing (trees, shrubs) that sits on the line of sight between camera and subject."""
    cam, tgt = Vector(cam), Vector(tgt); seg = tgt - cam; L = seg.length; u = seg / L
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name.startswith(("ground", "sky")) or o.hide_render:
            continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        c = sum(bb, Vector()) / 8
        t = max(0.0, min(L, (c - cam).dot(u)))
        if o.name.startswith(("carr", "trepal", "tgarage", "road", "sand", "drive")):
            continue
        if (c - (cam + u * t)).length < r + 0.5 * max((p - c).length for p in bb) and (c - tgt).length > keep:
            o.hide_render = True


def trx(lit=False):
    """TRX: the Trepal house front (from alt_world); returns (carr, trep) info."""
    return alt_world(lit_trepal=lit)


# ================================================================================================ PART 4
@shot("P4-01")
def p4_01(out):
    desk_macro()
    T.plane_uv("letter", (0, 0, 0.752), (0.216, 0.279), T.img_mat("letter.png", 0.75, "letter"), rot=(0, 0, -0.15))
    T.box("sleeve", (0, 0, 0.758), (0.25, 0.31, 0.004), rk.mat("sleeve", (0.92, 0.92, 0.9), 0.05, alpha=0.12), rot=(0, 0, -0.15))
    T.box("tag", (0.06, 0.16, 0.762), (0.09, 0.05, 0.002), rk.mat("evtag", (0.85, 0.8, 0.6), 0.7), rot=(0, 0, 0.3))
    T.cyl("tag_string", (0.02, 0.15, 0.762), (-0.04, 0.13, 0.761), 0.0008, rk.mat("string", (0.8, 0.78, 0.72), 0.8))
    rk.camera((-0.28, -0.4, 1.02), (0.0, 0.02, 0.755), lens=50, fstop=5.6)
    return finish(out, center=(0, 0, 0.75), extent=2, luma=26)


@shot("P4-02")
def p4_02(out):
    S = T.sheriff_office()
    d = tk.Fig("det", "man", "suit").place((0.55, 2.85, 0), 175).stand(lean=4, weight="L", look=(-8, 10))
    d.reach("R", (0.2, 3.36, 1.9), elbow=(0.6, 0.4, -0.6))
    rk.camera((-2.2, -0.6, 1.7), (0.1, 3.2, 1.6), lens=32)
    return finish(out, center=(0, 2, 0), extent=7, fig_target=(0.5, 2.8, 1.3), luma=15)


@shot("P4-03")
def p4_03(out):
    """Hospital corridor: pale walls with handrails, ceiling light panels, ward doors with lit windows, a far end."""
    T.room("corr", (3.2, 16), floor="linoleum_brown", wall="painted_plaster_wall", wall_tint=(0.86, 0.88, 0.86), walls=("left", "right"))
    pale = rk.mat("corr_wall", (0.72, 0.78, 0.74), 0.6)
    for x in (-1.6, 1.6):
        T.box("corr_wallp", (x, 0, 1.4), (0.02, 16, 2.8), pale)
        T.box("corr_rail", (x * 0.985, 0, 0.9), (0.04, 16, 0.05), rk.mat("rail", (0.55, 0.5, 0.42), 0.4))
    T.box("corr_ceil", (0, 0, 2.8), (3.2, 16, 0.04), rk.mat("ceil", (0.82, 0.82, 0.8), 0.7))
    T.box("corr_end", (0, 8.0, 1.4), (3.2, 0.04, 2.8), pale)
    T.door("cd_end", (0, 7.98, 0), (0, -1, 0), w=1.4, color=(0.55, 0.55, 0.5))
    for k in range(6):
        y = -6 + k * 2.6
        T.box("ceil_panel", (0, y, 2.77), (0.6, 1.2, 0.02), rk.emission("panel", (0.95, 0.97, 1.0), 4.0))
        rk.area("corr_light", (0, y, 2.7), (0, y, 0), 0.8, 90, (0.95, 0.96, 1.0))
    for k, y in enumerate((-1.0, 2.0, 5.0)):
        T.door(f"cd{k}", (-1.58, y, 0), (1, 0, 0), w=1.0, color=(0.55, 0.55, 0.5))
        T.box(f"cdwin{k}", (-1.52, y, 1.55), (0.02, 0.3, 0.4), rk.M()["win"])
    T.door("cdR", (1.58, 3.5, 0), (-1, 0, 0), w=1.0, color=(0.55, 0.55, 0.5))
    rk.camera((0.9, -6.5, 1.6), (-0.4, 4.0, 1.3), lens=32)
    return finish(out, center=(0, 0, 0), extent=8, luma=26)


@shot("P4-04")
def p4_04(out):
    carr, trep = alt_world(grove=True)
    W = carr["world"]
    day(tuple(W((0, 0, 0)))[:2], azim=-60)
    T.basketball(tuple(W((-2.0, -7.0, 0.12))))
    rk.camera(tuple(W((-6, -17, 3.0))), tuple(W((1.5, -2, 1.2))), lens=32)
    return finish(out, center=tuple(W((0, -3, 0))), extent=14, luma=30)


@shot("P4-05")
def p4_05(out):
    carr, trep = alt_world()
    day((2, -12))
    a = tk.Fig("det1", "man", "suit").place((2.0, -15.4, 0), 270).walk(0.2)
    b = tk.Fig("det2", "man", "shirt_blue").place((2.15, -14.6, 0), 270).walk(0.7)
    rk.camera((-4.5, -19.5, 1.9), (2.0, -14.8, 1.1), lens=38)
    return finish(out, center=(2, -14, 0), extent=10, fig_target=(2.1, -15, 1), luma=30)


@shot("P4-06")
def p4_06(out):
    carr, trep = trx()
    W = trep["world"]; dx, dy, _ = trep["door"]
    day(tuple(W((0, 0, 0)))[:2])
    d = tk.Fig("det1", "man", "suit").place(tuple(W((dx, dy - 0.25, 0.16))), 180).stand(weight="L", look=(0, 0))
    d.reach("R", tuple(W((dx + 0.05, dy + 0.42, 1.45))), elbow=(0.6, 0.2, -0.8))
    e = tk.Fig("det2", "man", "shirt_blue").place(tuple(W((dx + 1.1, dy - 1.3, 0))), 200).stand(weight="R", look=(5, 0))
    rk.camera(tuple(W((dx - 3.8, dy - 7.0, 1.8))), tuple(W((dx, dy, 1.4))), lens=34)
    return finish(out, center=tuple(W((dx, dy, 0))), extent=8, fig_target=tuple(W((dx, dy - 0.6, 1.2))), luma=30)


@shot("P4-07")
def p4_07(out):
    carr, trep = trx()
    W = trep["world"]; dx, dy, _ = trep["door"]
    day(tuple(W((0, 0, 0)))[:2])
    T.open_doorway("trepal_door")
    t = tk.Fig("trepal", "man", "polo").place(tuple(W((dx, dy - 0.12, 0.16))), 0).stand(weight="R", look=(5, 0))
    d = tk.Fig("det1", "man", "suit").place(tuple(W((dx - 0.75, dy - 1.2, 0))), 165).stand(weight="L", look=(-5, 0))
    e = tk.Fig("det2", "man", "shirt_blue").place(tuple(W((dx + 0.85, dy - 1.35, 0))), 200).stand(weight="R", look=(30, 0))
    hp = Vector(W((dx + 0.78, dy - 1.05, 1.15)))
    e.reach("L", hp + Vector((-0.06, 0, 0)), elbow=(0.5, 0.5, -1)); e.reach("R", hp + Vector((0.06, -0.02, 0.02)), elbow=(0.5, 0.5, -1))
    T.box("notebook", tuple(hp + Vector((0, 0.02, 0.01))), (0.1, 0.15, 0.012), rk.mat("nb", (0.75, 0.72, 0.62), 0.7), rot=(math.radians(50), 0, 0))
    rk.camera(tuple(W((dx - 1.6, dy - 5.6, 1.75))), tuple(W((dx, dy - 0.6, 1.3))), lens=38)
    return finish(out, center=tuple(W((dx, dy, 0))), extent=7, fig_target=tuple(W((dx, dy - 0.4, 1.3))), luma=30)


@shot("P4-08")
def p4_08(out):
    desk_macro()
    T.plane_uv("nb", (0, 0, 0.752), (0.1, 0.15), T.img_mat("notepad.png", 0.7, "nbp"), rot=(0, 0, 0.1))
    T.cyl("pen", (0.02, -0.03, 0.756), (0.12, 0.06, 0.8), 0.004, rk.mat("pen", (0.1, 0.1, 0.12), 0.3))
    rk.camera((-0.12, -0.2, 0.9), (0.0, 0.0, 0.752), lens=60, fstop=4.0)
    return finish(out, center=(0, 0, 0.75), extent=1.5, luma=22)


def link_board(left, right, link="solid", right_dim=False, extra=()):
    T.exp_slab()
    T.tile("L", (-0.75, 0, 0), left, size=(0.95, 0.42, 0.08), hot_=True, font_size=0.1)
    T.tile("R", (0.75, 0, 0), right, size=(0.95, 0.42, 0.08), hot_=not right_dim, dim=right_dim, font_size=0.1)
    if link == "solid":
        T.link_line((-0.27, 0), (0.27, 0), z=0.05)
    elif link == "dashed":
        T.link_line((-0.27, 0), (0.27, 0), hot_=False, dashed=True, z=0.05)
    # what each tile stands for, as a prop on it (words go in post): the detective's notebook / the typed letter
    T.tile_icon("notebook", (-0.75, 0.0, 0.08), s=1.4)
    T.tile_icon("letter", (0.75, 0.0, 0.08), s=1.4, hot_tile=not right_dim)
    for e in extra:
        e()
    rk.camera((0.0, -2.5, 2.1), (0, 0.05, 0), lens=40)


@shot("P4-09")
def p4_09(out):
    link_board("NEIGHBOUR'S WORDS", "THE LETTER")
    return exp_finish(out)


@shot("P4-10")
def p4_10(out):
    carr, trep = trx(lit=True)
    T.sun_key(elev=18, azim=-20, energy=1.0)
    W = trep["world"]
    # dusk: a figure stands out on his front lawn under the lit window, looking across toward the Carr yard
    win = W((-trep["w"] * 0.38, -trep["d"] / 2 - 1.4, 0))
    f = tk.Fig("trepal", "man", "polo").place(tuple(win), 300).stand(weight="L", look=(4, 0))
    tgt = Vector(win) + Vector((0, 0.4, 1.2))
    cam = Vector((3.2, -7.5, 1.6))
    for o in list(bpy.data.objects):          # nothing between the lens and him
        if o.type == 'MESH' and o.name not in ("ground",):
            p_ = o.matrix_world.translation
            if (p_ - cam).length < 4.0 and abs(p_.x - cam.x) < 3.0:
                o.hide_render = True
    rk.camera(tuple(cam), tuple(tgt), lens=60, fstop=4.0, focus=(tgt - cam).length)
    return finish(out, center=tuple(tgt), extent=16, fig_target=tuple(tgt), luma=16)


@shot("P4-11")
def p4_11(out):
    link_board("NEIGHBOUR'S WORDS", "THE LETTER", link="dashed")
    return exp_finish(out)


@shot("P4-12")
def p4_12(out):
    T.exp_slab()
    T.pawn("susp", (-0.8, 0, 0), hot_=False, s=1.8)
    T.tile("thal", (0.8, 0, 0), "Tl", size=(0.5, 0.5, 0.1), hot_=True, font_size=0.2)
    T.link_line((-0.6, 0), (0.5, 0), hot_=False, dashed=True, z=0.03)
    rk.camera((0, -2.7, 1.9), (0, 0, 0.15), lens=40)
    return exp_finish(out)


@shot("P4-13")
def p4_13(out):
    O = T.home_office()
    t = tk.Fig("trepal", "man", "polo")
    tk.chair((-0.15, 0.7), 90, aid="SchoolChair_01", height=0.85)
    tk.seat(t, (-0.15, 0.75, 0.47), 90, hands=((-0.3, 1.2, 0.8), (0.0, 1.2, 0.8)), lean=10, look=(-0.15, 1.45, 1.05))
    rk.camera((-1.9, -1.0, 1.55), (-0.1, 1.2, 1.0), lens=32)
    return finish(out, center=(0, 1, 0), extent=5, fig_target=(-0.15, 0.8, 1.0), luma=15)


@shot("P4-14")
def p4_14(out):
    O = T.home_office()
    rk.spot("mk", (1.2, 0.6, 1.6), (0.5, 1.45, 0.9), 150, (1.0, 0.85, 0.6), 35, 0.5, 0.1)
    rk.camera((0.88, 0.8, 1.18), (0.5, 1.47, 0.9), lens=40, fstop=5.6)
    return finish(out, center=(0.5, 1.4, 0.9), extent=2, luma=22)


@shot("P4-15")
def p4_15(out):
    """Garage workbench: glassware, a ring stand, a Bunsen burner; reagent bottles on the shelf above."""
    G = T.garage()
    bx, by, bz = G["bench"]
    for o in list(bpy.data.objects):          # clear the bench top for the lab kit
        if o.name.startswith(("metal_toolbox", "bench_vice")):
            o.hide_render = True
    for o in bpy.data.objects:                # the shelf unit's boards read red-orange: neutral steel
        if o.name.startswith("steel_frame_shelves"):
            T.clay_override([o], rk.mat("shelf_grey", (0.4, 0.4, 0.39), 0.5, 0.4))
    T.try_ph("chemistry_set", (bx - 0.35, by - 0.05, bz), width=0.8)
    T.try_ph("bunsen_burner", (bx + 0.25, by - 0.02, bz), height=0.18)
    steel = rk.mat("ring_steel", (0.5, 0.5, 0.5), 0.3, 0.9)
    T.box("rs_base", (bx + 0.55, by + 0.02, bz + 0.006), (0.12, 0.2, 0.012), steel)
    T.cyl("rs_rod", (bx + 0.55, by + 0.08, bz), (bx + 0.55, by + 0.08, bz + 0.5), 0.005, steel)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.045, minor_radius=0.004, location=(bx + 0.55, by - 0.0, bz + 0.3))
    bpy.context.active_object.data.materials.append(steel)
    for i in range(4):
        T.brown_bottle((bx - 0.6 + i * 0.14, by + 0.22, bz + 0.45), accent=False)
    T.box("wb_shelf", (bx - 0.4, by + 0.25, bz + 0.44), (0.8, 0.2, 0.025), rk.mat("shelf_wood", (0.42, 0.33, 0.22), 0.7))
    rk.spot("bench_key", (bx - 0.6, by - 1.2, 2.3), (bx, by, bz), 260, (1.0, 0.85, 0.6), 40, 0.6, 0.1)
    rk.camera((bx + 0.3, by - 1.6, 1.85), (bx, by + 0.05, bz + 0.15), lens=34)
    return finish(out, center=(bx, by, 0), extent=4, luma=20)


@shot("P4-16")
def p4_16(out):
    desk_macro()
    T.box("folder", (0, 0, 0.755), (0.24, 0.32, 0.01), rk.mat("folder", (0.6, 0.55, 0.42), 0.7), rot=(0, 0, 0.12))
    T.plane_uv("record", (0.01, 0.01, 0.762), (0.21, 0.28), T.img_mat("register.png", 0.75, "rec"), rot=(0, 0, 0.12))
    rk.camera((0.3, -0.38, 0.98), (0.0, 0.0, 0.76), lens=50, fstop=4.5)
    return finish(out, center=(0, 0, 0.75), extent=2, luma=22)


@shot("P4-17")
def p4_17(out):
    T.room("liv2", (5, 4), floor="dirty_carpet", wall="beige_wall_001", wall_tint=(0.9, 0.84, 0.72))
    T.try_ph("wooden_bookshelf_worn", (0, 1.7, 0), height=1.9)
    for z in T.SHELF_LEVELS:
        T.try_ph("book_encyclopedia_set_01", (0, 1.65, z), width=0.62)
    T.try_ph("chess_set", (-1.0, 1.0, 0.55), width=0.4)
    T.box("side", (-1.0, 1.0, 0.27), (0.6, 0.6, 0.54), T.tex("wood_floor", 1.0, (0.5, 0.36, 0.24)))
    T.try_ph("fancy_picture_frame_02", (1.3, 1.95, 1.5), height=0.5, floor=False)
    rk.spot("shelf", (1.5, -1.0, 2.4), (0, 1.6, 1.1), 300, (1.0, 0.82, 0.55), 35, 0.5, 0.1)
    rk.camera((1.6, -1.6, 1.4), (-0.2, 1.4, 0.9), lens=34)
    return finish(out, center=(0, 1, 0), extent=4, luma=16)


@shot("P4-18")
def p4_18(out):
    T.exp_slab()
    for i in range(10):
        for j in range(10):
            T.pawn(f"p{i}{j}", (-0.9 + i * 0.2, -0.9 + j * 0.2, 0), hot_=(i, j) in ((7, 8), (8, 8)), s=0.55)
    rk.camera((0.6, -2.4, 2.2), (0.2, 0.1, 0), lens=36)
    return exp_finish(out)


@shot("P4-19")
def p4_19(out):
    desk_macro()
    T.plane_uv("sheet", (0, 0, 0.752), (0.21, 0.28), T.img_mat("answer_sheet.png", 0.75, "ans"), rot=(0, 0, 0.1))
    T.cyl("pencil", (0.05, -0.12, 0.758), (0.17, 0.0, 0.765), 0.0045, rk.mat("pencil", (0.7, 0.6, 0.2), 0.5))
    rk.camera((-0.2, -0.3, 0.95), (0.0, -0.02, 0.752), lens=60, fstop=4.0)
    return finish(out, center=(0, 0, 0.75), extent=1.5, luma=22)


@shot("P4-20")
def p4_20(out):
    T.room("hall", (5, 4), floor="wood_floor", wall="beige_wall_001", wall_tint=(0.9, 0.86, 0.76))
    T.door("front", (-0.6, 1.95, 0), (0, -1, 0), w=0.95)
    tk.chair((1.0, 1.55), -90, aid="painted_wooden_chair_01", height=0.9)
    # she heads out, the doctor's bag in her left hand, right hand on the knob
    w = tk.Fig("wife", "woman", "w_blouse_navy").place((-0.35, 1.45, 0), 175).stand(weight="R", look=(5, -10))
    w.reach("R", (-0.2, 1.88, 1.0))
    bpy.context.view_layer.update()
    hl = w.h.bone_tail("wrist.L")
    T.box("doc_bag", (hl.x - 0.02, hl.y, hl.z - 0.14), (0.36, 0.16, 0.22), rk.mat("bag_leather", (0.18, 0.12, 0.08), 0.5), bevel=0.03)
    rk.camera((1.8, -2.0, 1.6), (0.0, 1.2, 1.1), lens=32)
    return finish(out, center=(0, 1, 0), extent=5, fig_target=(-0.2, 1.0, 1.2), luma=15)


@shot("P4-21")
def p4_21(out):
    D = T.dining_room(game=True)
    tk.chair((-1.25, 0.4), 0); tk.chair((1.25, 0.4), 180)
    a = tk.Fig("trepal", "man", "polo"); b = tk.Fig("wife", "woman", "w_blouse_navy")
    tk.seat(a, (-1.25, 0.4, 0.45), 0, hands=((-0.75, 0.3, 0.8), (-0.7, 0.55, 0.8)), lean=14, look=(0, 0.4, 0.77))
    tk.seat(b, (1.25, 0.4, 0.45), 180, hands=((0.75, 0.5, 0.8), "thigh"), lean=12, look=(0, 0.4, 0.77))
    rk.camera((-1.5, -2.6, 2.9), (0, 0.4, 0.7), lens=30)
    return finish(out, center=(0, 0.4, 0), extent=5, fig_target=(0, 0.4, 1.0), luma=15)


# ================================================================================================ PART 5
@shot("P5-01")
def p5_01(out):
    carr, trep = alt_world()
    day((0, 0), elev=50, azim=-80)
    rk.camera((-22, -28, 40), (2, -1, 0), lens=34)
    return finish(out, center=(0, 0, 0), extent=30, luma=30)


@shot("P5-02")
def p5_02(out):
    carr, trep = alt_world(lit_carr=True)
    T.sun_key(elev=8, azim=-110, energy=1.0, color=(1.0, 0.45, 0.15))
    W = carr["world"]; cx, cy, _ = carr["carport"]
    T.try_ph("boombox", tuple(W((cx - 0.8, -2.0, 0.06))), height=0.25)
    tk.Fig("teen1", "teen", "teen").place(tuple(W((cx - 0.2, -2.6, 0.06))), 30).stand(weight="L", look=(0, 20))
    tk.Fig("teen2", "teen", "polo_green").place(tuple(W((cx + 0.8, -1.5, 0.06))), 60).stand(weight="R")
    # the neighbour faces the carport: weight forward, right forearm raised, fist shaken toward the music
    t = tk.Fig("neighbour", "man", "polo").place((3.6, -3.0, 0), 270).stand(lean=10, weight="L", look=(-4, 0))
    t.reach("R", (3.2, -2.8, 1.5), elbow=(0.5, 0.2, -1))
    import poses as PO
    PO.grip(t.h, "R", 0.9)
    clear_view((5.5, -9.5, 2.0), (1.0, -2.5, 1.1))
    rk.camera((5.5, -9.5, 2.0), (1.0, -2.5, 1.1), lens=36)
    return finish(out, center=(2, -2, 0), extent=12, fig_target=(2, -2.5, 1), luma=15)


@shot("P5-03")
def p5_03(out):
    carr, trep = alt_world()
    T.sun_key(elev=12, azim=-100, energy=1.6, color=(1.0, 0.5, 0.18))
    # thrower: follow-through, throwing hand coming down across the body, other hand low in front
    t1 = tk.Fig("t1", "teen", "teen").place((-2.3, -14.8, 0), 90).stand(lean=12, weight="L", twist=-10, look=(-8, 0))
    t1.reach("R", (-1.9, -14.62, 1.1)); t1.reach("L", (-2.0, -14.98, 0.95))
    # catcher: hands up in front of the face, elbows bent, eyes on the ball
    t2 = tk.Fig("t2", "teen", "polo_green").place((2.4, -14.6, 0), 270).stand(lean=6, weight="R", look=(-14, 0))
    t2.reach("L", (2.02, -14.74, 1.48)); t2.reach("R", (2.02, -14.46, 1.48))
    T.try_ph("american_football", (0.7, -14.65, 1.85), height=0.18, floor=False)
    clear_view((0.3, -20.5, 1.5), (0, -14.7, 1.3))
    rk.camera((0.3, -20.5, 1.5), (0, -14.7, 1.35), lens=34)
    return finish(out, center=(0, -13, 0), extent=12, fig_target=(0, -14.8, 1), luma=20)


@shot("P5-04")
def p5_04(out):
    C = T.courtroom()
    w = tk.Fig("witness", "woman", "w_blouse_cream")
    tk.chair((2.9, 4.2), -90, aid="painted_wooden_chair_02")
    tk.seat(w, (2.9, 4.2, 0.45), -90, lean=6, look=(0, -2, 1.2))
    j = tk.Fig("judge", "man", "suit_grey")
    tk.seat(j, (0, 5.0, 1.0), -90, lean=6, feet_fwd=0.35, look=(0, 0, 1.4))
    from sb_p9 import court_people
    court_people(C, gallery=True, jury=False)
    rk.camera((-0.5, -4.8, 2.3), (1.0, 4.0, 1.4), lens=32)
    return finish(out, center=(0, 1, 0), extent=10, luma=17)


def two_houses(chips_red=False):
    T.exp_slab()
    a, _ = T.ranch_house("mh1", (0, 0, 0), 0, carport=True, porch=False)
    b, _ = T.ranch_house("mh2", (0, 0, 0), 0, w=12, d=8.5, carport=False, porch=False)
    for g, x in ((a, -1.25), (b, 1.25)):       # full houses built at 1:1, shrunk into 1:100 clay models
        g.scale = (0.1, 0.1, 0.1); g.location = (x, 0.1, 0)
        T.clay_override([g])
    rng = random.Random(4)
    for i in range(6):
        x = -0.6 + i * 0.24; z = 0.9 + 0.25 * math.sin(i * 1.1)
        red = chips_red and i == 3
        m = rk.M()["red"] if red else rk.mat("exp_clay", (0.72, 0.72, 0.7), 0.6) if not chips_red else rk.mat("exp_dim", (0.22, 0.23, 0.24), 0.7)
        T.box(f"chip{i}", (x, 0, z), (0.16 if not red else 0.3, 0.04, 0.1 if not red else 0.18), m, bevel=0.03)
    if chips_red:
        rk.accent((0.12, 0, 0.9), energy=60, size_deg=12, offset=(0.4, -0.8, 1.2))
    rk.camera((0, -4.4, 2.6), (0, 0, 0.45), lens=40)


@shot("P5-05")
def p5_05(out):
    two_houses()
    return exp_finish(out)


@shot("P5-06")
def p5_06(out):
    two_houses(chips_red=True)
    return exp_finish(out)


@shot("P5-07")
def p5_07(out):
    """Through the venetian blind of a dark side window on the Trepal side: the Carr carport by day, a teen there."""
    carr, trep = trx()
    W = carr["world"]; cx, cy, _ = carr["carport"]
    day((0, 0), elev=45, azim=-60)
    tk.Fig("teen", "teen", "teen").place(tuple(W((cx - 0.3, -1.8, 0.06))), 110).stand(weight="L", look=(5, 15))
    T.try_ph("boombox", tuple(W((cx - 0.6, -2.3, 0.06))), height=0.25)
    cam = Vector((6.4, -2.2, 1.5)); tgt = Vector(W((cx, -1.8, 1.1)))
    clear_view(cam, tgt, r=1.2)
    bl = rk.mat("blinds_fg", (0.02, 0.02, 0.02), 0.9)
    for z in (1.395, 1.415, 1.435, 1.565, 1.585, 1.605):   # dark slats above and below the gap we look through
        o = T.box("slat", (5.9, -2.2, z), (0.012, 1.2, 0.018), bl)
        o.visible_shadow = False
    rk.camera(tuple(cam), tuple(tgt), lens=55, fstop=2.8, focus=(tgt - cam).length)
    return finish(out, center=tuple(tgt), extent=12, fig_target=tuple(tgt), luma=22)


@shot("P5-08")
def p5_08(out):
    carr, trep = alt_world(grove=False)
    W = carr["world"]
    day(tuple(W((0, 0, 0)))[:2], elev=40, azim=150)
    bx, by = -1.0, carr["d"] / 2          # between the two back windows
    T.door("back", tuple(W((bx, by, 0.16))), (0, 1, 0), color=(0.5, 0.48, 0.42))
    # aluminium screen door swung half open on its hinge at the door's right edge
    ang = math.radians(55); hinge = Vector(W((bx + 0.5, by + 0.06, 0.16)))
    dirv = Vector((-math.cos(ang), math.sin(ang), 0)); ctr = hinge + dirv * 0.46
    alu = rk.mat("scr_alu", (0.6, 0.6, 0.58), 0.35, 0.8); mesh_ = rk.mat("screen", (0.08, 0.08, 0.08), 0.8, alpha=0.3)
    rz_ = math.atan2(dirv.y, dirv.x)
    T.box("screen_panel", (ctr.x, ctr.y, 0.16 + 1.03), (0.9, 0.01, 2.0), mesh_, rot=(0, 0, rz_))
    for dz, hgt in ((0.03, 0.05), (1.03, 0.05), (2.03, 0.05)):
        T.box("scr_rail", (ctr.x, ctr.y, 0.16 + dz), (0.92, 0.03, hgt), alu, rot=(0, 0, rz_))
    for k in (-1, 1):
        p_ = ctr + dirv * 0.45 * k
        T.box("scr_stile", (p_.x, p_.y, 0.16 + 1.03), (0.04, 0.03, 2.05), alu, rot=(0, 0, rz_))
    T.open_doorway("back")
    rk.camera(tuple(W((bx + 2.4, by + 4.4, 1.5))), tuple(W((bx, by, 1.1))), lens=36)
    return finish(out, center=tuple(W((bx, by, 0))), extent=6, luma=28)


@shot("P5-09")
def p5_09(out):
    T.exp_slab()
    for i, (lab, hot_, ic) in enumerate((("HOSTILITY", True, "letter"), ("CHEMISTRY", False, "flask"), ("OPPORTUNITY", False, "key"), ("WITNESS", False, "eye"))):
        T.tile(f"t{i}", (-1.5 + i * 1.0, 0, 0), lab, size=(0.9, 0.4, 0.08), hot_=hot_, dim=not hot_, font_size=0.09)
        T.tile_icon(ic, (-1.5 + i * 1.0, 0, 0.08), s=1.2, hot_tile=hot_)
    rk.camera((0.0, -3.4, 2.8), (0, 0, 0), lens=36)
    return exp_finish(out)


@shot("P5-10")
def p5_10(out):
    """Trepal's garage: glassware, a chemistry set and brown reagent bottles on the steel shelves."""
    G = T.garage()
    sx, sy, sz = G["shelf"]
    for i, z in enumerate((0.42, 1.45)):
        for k in range(4):
            T.brown_bottle((sx + 0.02, sy - 0.5 + k * 0.28, z), accent=False)
    T.try_ph("chemistry_set", (sx, sy + 0.1, 0.78), rz=90, width=0.7)
    rk.spot("shelf_key", (-1.0, -0.8, 2.3), (sx, sy, 1.0), 320, (1.0, 0.85, 0.6), 40, 0.6, 0.1)
    rk.camera((-1.2, -0.9, 1.45), (sx, sy, 1.0), lens=38)
    return finish(out, center=(sx, sy, 0), extent=4, luma=20)


@shot("P5-11")
def p5_11(out):
    T.exp_slab()
    for i, (lab, hot_, ic) in enumerate((("HOSTILITY", True, "letter"), ("CHEMISTRY", True, "flask"), ("OPPORTUNITY", True, "key"), ("WITNESS", False, "eye"))):
        T.tile(f"t{i}", (-1.5 + i * 1.0, 0, 0), lab, size=(0.9, 0.4, 0.08), hot_=hot_, dim=not hot_, font_size=0.09)
        T.tile_icon(ic, (-1.5 + i * 1.0, 0, 0.08), s=1.2, hot_tile=hot_)
    rk.camera((0.6, -3.0, 2.2), (0.4, 0.05, 0), lens=36)
    return exp_finish(out)


def icu():
    T.ward("icu", beds=1, occupied=True)
    T.monitor_cart("vent", (-0.1, 2.3, 0), -10)
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and "daylight" in o.name:
            o.data.energy = 60
    rk.area("icu_low", (0, 0.5, 2.5), (0, 0.5, 0), 2.0, 120, (0.9, 0.95, 1.0))


@shot("P5-12")
def p5_12(out):
    icu()
    y = tk.Fig("pye", "man", "work")
    tk.chair((0.4, 0.2), 150, aid="painted_wooden_chair_01", height=0.9)
    tk.seat(y, (0.4, 0.2, 0.45), 150, lean=24, look=(-1.2, 1.4, 0.8))
    rk.camera((2.4, -1.9, 1.5), (-0.5, 1.2, 0.8), lens=32)
    return finish(out, center=(0, 1, 0), extent=5, fig_target=(0.4, 0.3, 0.9), luma=12)


@shot("P5-13")
def p5_13(out):
    icu()
    rk.camera((-0.4, 0.2, 4.2), (-1.2, 1.4, 0), lens=30)
    return finish(out, center=(-1, 1, 0), extent=5, luma=12)


@shot("P5-14")
def p5_14(out):
    wl = T.tex("painted_plaster_wall", 0.6, (0.85, 0.88, 0.86))
    T.box("wall", (0, 0.05, 1.5), (2.5, 0.1, 3.0), wl)
    T.plane_uv("calendar", (0, -0.005, 1.55), (0.36, 0.5), T.img_mat("calendar_1988.png", 0.7, "cal89"), rot=(math.radians(90), 0, 0))
    # pen ring around the 3rd (day 3 sits in the Friday column of the first row: March 1989 starts on a Wednesday)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.021, minor_radius=0.0018, location=(0.093, -0.008, 1.54), rotation=(math.radians(90), 0, 0))
    bpy.context.active_object.scale = (1.15, 1.0, 0.85)
    bpy.context.active_object.data.materials.append(rk.mat("ink_mark", (0.05, 0.06, 0.18), 0.4))
    rk.spot("k", (0.6, -1.0, 2.0), (0, 0, 1.5), 120, (0.95, 0.95, 1.0), 35, 0.6, 0.1)
    rk.camera((0.28, -0.75, 1.58), (0.05, 0, 1.52), lens=55, fstop=4.0)
    return finish(out, center=(0, 0, 1.5), extent=2, luma=20)


@shot("P5-15")
def p5_15(out):
    H = T.hospital_ext()
    rk.world_color((0.05, 0.06, 0.1), 1.0)
    T.sky_backdrop(center=(0, 0), dist=60, warm=(0.35, 0.2, 0.15), cool=(0.05, 0.06, 0.12), strength=1.2)
    rk.spot("facade_wash", (2, -22, 16), (2, 1, 6), 9000, (0.7, 0.76, 0.95), 45, 0.8, 1.0)   # moonlight on the facade
    rk.camera((9, -30, 4.0), (1, 1, 7.0), lens=35)       # the whole block against the dusk sky, one window going dark
    return finish(out, center=(2, 1, 6), extent=14, luma=15, night=True)


@shot("P5-16")
def p5_16(out):
    """Two teens and an adult walk out of the hospital into daylight, seen from behind, the car park ahead."""
    H = T.hospital_ext()
    day((0, -8), elev=45, azim=-140)
    sky = T.sky_backdrop(center=(0, -8), dist=60, warm=(0.95, 0.85, 0.7), cool=(0.45, 0.6, 0.85), strength=2.2)
    south = sky[0].copy(); south.data = sky[0].data; south.location.y = -8 - 60      # close the sky behind the car park
    bpy.context.scene.collection.objects.link(south)
    T.ground("lot", (0, -40), (160, 70), T.tex("concrete_floor_02", 8.0, (0.45, 0.45, 0.45)), z=-0.005)
    for o in bpy.data.objects:                 # dry daytime paving, not the night-wet drive
        if o.name.startswith("hosp_drive"):
            o.data.materials.clear(); o.data.materials.append(T.tex("concrete_floor_02", 8.0, (0.5, 0.5, 0.5)))
    for k in range(-3, 4):
        T.royal_palm((k * 5.0, -19.0, 0), h=0.6, seed=k + 4)
    T.hedge((-16, -21.5, 0), (16, -21.5, 0), height=0.9)
    for x in (-6.5, 3.5):
        try:
            tk.ph("covered_car", (x, -13.0, 0), rz=0, width=4.6)
        except Exception:
            pass
    for i, (x, k, o) in enumerate(((-0.75, "teen", "teen"), (0.1, "man", "work"), (0.95, "teen", "polo_green"))):
        tk.Fig(f"w{i}", k, o).place((x, -9.4 - (i % 2) * 0.35, 0), 5 * (i - 1)).walk(0.15 + i * 0.32, stride=30)
    rk.camera((2.2, -5.2, 2.9), (0.0, -14.5, 1.2), lens=28)
    return finish(out, center=(0, -10, 0), extent=12, fig_target=(0.1, -9.5, 1), luma=32)


if __name__ == "__main__":
    sid, outdir = sys.argv[-2], sys.argv[-1]
    rk.setup(res=(960, 540), spp=16)
    os.makedirs(outdir, exist_ok=True)
    SHOTS[sid](os.path.join(outdir, sid + ".png"))
