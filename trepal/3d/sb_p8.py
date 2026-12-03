"""Trepal Part 8 (the drawer) storyboard.   python3 sb_p8.py P8-03 /out/dir"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import tk, rk, tsets as T
from sb_p1 import finish, alt_world
from sb_p2 import exp_finish, bench_scene
from sb_p3 import evidence_bag
from sb_p4 import desk_macro

SHOTS = {}


def shot(sid):
    def d(f):
        SHOTS[sid] = f
        return f
    return d


def drawer_open(G, pull=0.32, bottle=True):
    """The open workbench drawer with screws and rags, the brown bottle inside."""
    x, y, z = G["drawer"]
    for o in bpy.data.objects:            # the closed drawer front and pull at this slot are replaced by the open drawer
        if o.name.startswith(("wb_drawer", "wb_pull")) and abs(o.location.x - x) < 0.2:
            o.hide_render = True
    T.box("dr_cavity", (x, y + 0.05, z), (0.66, 0.02, 0.16), rk.mat("cavity", (0.03, 0.03, 0.03), 0.9))
    wood = rk.mat("drawer_paint", (0.3, 0.33, 0.3), 0.55)      # matches the painted bench (no red cast)
    yy = y - pull
    T.box("dr_front", (x, yy - 0.01, z), (0.68, 0.02, 0.18), wood)
    T.box("dr_bottom", (x, yy + 0.25, z - 0.08), (0.64, 0.5, 0.01), wood)
    for sx in (-0.32, 0.32):
        T.box("dr_side", (x + sx, yy + 0.25, z - 0.02), (0.015, 0.5, 0.13), wood)
    rng = random.Random(1)
    steel = rk.mat("screw", (0.55, 0.55, 0.52), 0.3, 0.9)
    for i in range(22):     # loose screws: short shafts with a flat head, lying at random angles
        sx_, sy_ = x + rng.uniform(-0.28, 0.28), yy + rng.uniform(0.05, 0.45); a_ = rng.uniform(0, math.pi)
        e_ = (sx_ + 0.03 * math.cos(a_), sy_ + 0.03 * math.sin(a_), z - 0.071)
        T.cyl("screw", (sx_, sy_, z - 0.071), e_, 0.0025, steel, verts=6)
        T.cyl("screw_head", (sx_ - 0.002 * math.cos(a_), sy_ - 0.002 * math.sin(a_), z - 0.071), (sx_, sy_, z - 0.071), 0.005, steel, verts=10)
    T.box("rag", (x - 0.15, yy + 0.3, z - 0.06), (0.22, 0.18, 0.02), rk.mat("rag", (0.45, 0.42, 0.36), 0.95), bevel=0.008)
    bb = None
    if bottle:
        bb = T.brown_bottle((x + 0.1, yy + 0.2, z - 0.075))
    return (x + 0.1, yy + 0.2, z - 0.075), bb


@shot("P8-01")
def s01(out):
    G = T.garage()
    rk.camera((1.4, -2.4, 2.0), (-0.6, 2.0, 1.1), lens=24)
    return finish(out, center=(0, 1, 0), extent=6, luma=20)


@shot("P8-02")
def s02(out):
    G = T.garage()
    p, bb = drawer_open(G)
    x, y, z = G["drawer"]
    a = tk.Fig("brekke", "man", "suit").place((x - 0.15, y - 0.85, 0), 180).stand(lean=22, weight="L", look=(28, 0))
    a.reach("R", (x, y - 0.33, z), elbow=(0.5, 0.4, -1))
    rk.camera((x - 2.0, y - 2.6, 1.7), (x, y - 0.4, 1.0), lens=34)
    return finish(out, center=(x, y, 0), extent=5, fig_target=(x, y - 0.8, 1.1), luma=15)


@shot("P8-03")
def s03(out):
    G = T.garage()
    p, bb = drawer_open(G)
    rk.accent(p, energy=300, size_deg=8, offset=(0.15, 0.3, 0.25))          # red rim from behind the bottle
    rk.spot("dk", (p[0] - 0.3, p[1] - 0.5, p[2] + 0.9), p, 160, (1.0, 0.85, 0.6), 40, 0.6, 0.1)
    rk.area("dk_fill", (p[0], p[1] - 0.2, p[2] + 0.6), p, 0.3, 8, (1.0, 0.92, 0.8))
    rk.area("dk_back", (p[0] + 0.05, p[1] + 0.3, p[2] + 0.25), p, 0.12, 6, (1.0, 0.9, 0.75))   # backlight through the amber glass
    rk.spot("bottle_key", (p[0] - 0.25, p[1] - 0.25, p[2] + 0.35), (p[0], p[1], p[2] + 0.05), 120, (1.0, 0.9, 0.75), 20, 0.5, 0.05)
    rk.camera((p[0] - 0.08, p[1] - 0.36, p[2] + 0.3), (p[0] - 0.01, p[1] + 0.02, p[2] + 0.045), lens=45, fstop=5.6)
    return finish(out, center=p, extent=1.5, luma=32)


@shot("P8-04")
def s04(out):
    """Macro: long steel forceps enter from frame right and grip the brown bottle's neck, holding it up against
    the bare bulb; the gloved hand stays just out of frame (at macro scale the figure hand reads cartoonish).
    The bottle is the hero."""
    G = T.garage()
    bp = Vector((0.0, 1.25, 1.42))
    T.brown_bottle(tuple(bp))
    neck = bp + Vector((0, 0, 0.085))
    steel = rk.mat("tweezer_steel", (0.78, 0.78, 0.76), 0.2, 1.0)
    piv = neck + Vector((0.42, -0.06, -0.05))          # forceps pivot, out of frame right
    for sgn in (-1, 1):
        tip = neck + Vector((0.004, 0, sgn * 0.009))
        T.cyl("tw", tuple(piv + Vector((0, 0, sgn * 0.006))), tuple(tip), 0.0022, steel, verts=8)
    rk.accent(tuple(neck), energy=60, size_deg=8, offset=(0.25, 0.3, 0.2))
    rk.camera(tuple(bp + Vector((0.02, -0.42, 0.07))), tuple(bp + Vector((0.07, 0, 0.06))), lens=60, fstop=2.8, focus=0.42)
    return finish(out, center=tuple(bp), extent=2, luma=22)


@shot("P8-05")
def s05(out):
    L = T.lab("fbilab")
    bx, by, bz = L["island"]
    evidence_bag("bag", (bx, by, bz + 0.006), size=(0.18, 0.26))
    T.brown_bottle((bx, by - 0.02, bz + 0.012))
    rk.camera((bx + 0.9, by - 1.2, 1.35), (bx - 0.4, by + 0.8, 1.0), lens=36, fstop=4.0, focus=1.5)
    return finish(out, center=(bx, by, 0), extent=4, luma=16)


@shot("P8-06")
def s06(out):
    """The instrument's strip chart: a flat line jumps in one sharp RED peak (the thallium line)."""
    from sb_p3 import chart_trace
    bench_scene()
    T.instrument("aa", (0.4, 0.25, 0.94))
    T.box("recorder", (-0.35, 0, 1.0), (0.42, 0.34, 0.12), rk.mat("inst_beige", (0.74, 0.72, 0.66), 0.45), bevel=0.01)
    T.paper("chart", (-0.35, -0.02, 1.062), (0.32, 0.24), rk.mat("chart_paper", (0.86, 0.85, 0.8), 0.8))
    gm = rk.mat("chart_grid", (0.5, 0.55, 0.6), 0.6)
    for k in range(9):
        T.box("grid", (-0.5 + k * 0.0375, -0.02, 1.0625), (0.0008, 0.24, 0.0003), gm)
    for k in range(7):
        T.box("gridh", (-0.35, -0.13 + k * 0.0367, 1.0625), (0.32, 0.0008, 0.0003), gm)
    chart_trace(-0.5, -0.08, 1.064, ink=rk.M()["red"])
    rk.spot("chart_key", (-0.65, -0.5, 1.6), (-0.35, -0.02, 1.06), 160, (1.0, 0.95, 0.85), 25, 0.5, 0.1)
    rk.camera((-0.4, -0.42, 1.3), (-0.33, 0.03, 1.07), lens=45, fstop=4.0, focus=0.48)
    return finish(out, center=(-0.35, 0, 1.0), extent=2, luma=22)


@shot("P8-07")
def s07(out):
    D = T.dining_room()
    for (x, y), f in D["seats"]:
        a = math.radians(f)
        tk.chair((x + math.cos(a) * 0.15, y + math.sin(a) * 0.15), f)
    rk.camera((2.0, -2.2, 1.6), (0, 0.4, 0.7), lens=30)
    return finish(out, center=(0, 0.4, 0), extent=5, luma=13)


@shot("P8-08")
def s08(out):
    G = T.garage()
    p, bb = drawer_open(G)
    x, y, z = G["drawer"]
    my = rk.mat("marker_yellow", (0.8, 0.65, 0.08), 0.5)       # folded A-frame evidence tent on the bench top (number in post)
    for sgn in (-1, 1):
        T.box("marker", (x + 0.48, 2.66 + 0.03 * sgn, 0.975), (0.1, 0.002, 0.075), my, rot=(math.radians(-25 * sgn), 0, 0))
    rk.camera((x + 0.9, y - 1.6, 1.4), (x, y - 0.3, 0.8), lens=40, fstop=4.0)
    return finish(out, center=(x, y, 0.8), extent=3, luma=22)


def evidence_ring(linked_ids=(), all_hot=False, ring=False):
    T.exp_slab()
    items = [("BROWN BOTTLE", 0), ("CAPPER", 1), ("CHEMISTRY", 2), ("FILES", 3), ("CAPS", 4), ("HOSTILITY", 5)]
    pos = {}
    for lab, i in items:
        a = 2 * math.pi * i / len(items) + math.pi / 2
        r = 1.55 if ring else 1.4
        x, y = (math.cos(a) * r, math.sin(a) * r * 0.75) if ring else (-1.75 + (i % 3) * 1.75, 0.5 - (i // 3) * 1.0)
        pos[lab] = (x, y)
        hot_ = all_hot or lab in linked_ids
        T.tile(f"ev{i}", (x, y, 0), lab, size=(0.95, 0.36, 0.07), hot_=hot_, dim=not hot_, font_size=0.08, icon_scale=1.6)
    return pos


@shot("P8-09")
def s09(out):
    T.exp_slab()
    T.tile("thal", (0, 0.5, 0), "Tl", size=(0.5, 0.5, 0.1), hot_=True, font_size=0.2)
    for i in range(7):
        x = -1.5 + i * 0.5
        T.pawn(f"fp{i}", (x, -0.6, 0), hot_=True, s=1.3)
        T.link_line((0, 0.3), (x, -0.45), z=0.03, r=0.01)
    rk.camera((0, -4.3, 3.0), (0, -0.05, 0.1), lens=36)
    return exp_finish(out)


@shot("P8-10")
def s10(out):
    T.exp_slab()
    T.tile("thal", (0, 0.2, 0), "Tl", size=(0.5, 0.5, 0.1), hot_=True, font_size=0.2)
    bb = T.brown_bottle((0, -0.9, 0)); [o.scale.__setitem__(slice(None), (3, 3, 3)) for o in bb]
    g, b = T.carrier8((1.3, 0.2, 0)); g.scale = (2.4, 2.4, 2.4)
    for i in range(3):
        T.pawn(f"fp{i}", (-1.6 + i * 0.35, 0.2, 0), hot_=True, s=1.2)
    T.link_line((0, -0.6), (0, -0.05), z=0.03); T.link_line((0.25, 0.2), (0.9, 0.2), z=0.03); T.link_line((-0.25, 0.2), (-0.9, 0.2), z=0.03)
    rk.camera((0, -2.8, 2.4), (0, -0.1, 0), lens=36)
    return exp_finish(out)


@shot("P8-11")
def s11(out):
    G = T.garage()
    sx, sy, sz = G["shelf"]
    rk.spot("shelf_key", (-1.2, 0.0, 2.2), (sx, sy, sz), 250, (1.0, 0.82, 0.55), 35, 0.5, 0.1)
    # agent in profile beside the shelves, checking the 35 mm camera in both hands at chest height
    a = tk.Fig("agent", "man", "shirt_blue").place((-1.4, 0.9, 0), 256).stand(lean=8, weight="R", look=(22, 0))
    bpy.context.view_layer.update()
    fw = Vector((math.sin(math.radians(256)), -math.cos(math.radians(256)), 0))
    cp = Vector((-1.4, 0.9, 1.18)) + fw * 0.3
    side = Vector((-fw.y, fw.x, 0))
    a.reach("R", cp - side * 0.08); a.reach("L", cp + side * 0.08)
    blk = rk.mat("cam_black", (0.04, 0.04, 0.045), 0.4); chrome = rk.mat("cam_chrome", (0.7, 0.7, 0.7), 0.25, 1.0)
    rz_ = math.atan2(fw.y, fw.x)
    T.box("cam_body", tuple(cp), (0.04, 0.13, 0.08), blk, rot=(0, 0, rz_))
    T.box("cam_top", tuple(cp + Vector((0, 0, 0.045))), (0.035, 0.1, 0.012), chrome, rot=(0, 0, rz_))
    T.cyl("cam_lens", tuple(cp + fw * 0.02), tuple(cp + fw * 0.08), 0.026, blk, verts=24)
    rk.camera((-0.6, -1.9, 1.6), (-2.3, 1.05, 1.15), lens=28)
    return finish(out, center=(-1.5, 0.8, 0), extent=5, fig_target=(-1.5, 0.4, 1.2), luma=15)


@shot("P8-12")
def s12(out):
    desk_macro()
    pg = T.img_mat("booklet_page.png", 0.7, "binder")
    T.box("binder", (0, 0, 0.752), (0.5, 0.33, 0.012), rk.mat("binder_cover", (0.25, 0.28, 0.32), 0.5))
    T.plane_uv("bl", (-0.12, 0, 0.761), (0.21, 0.29), pg); T.plane_uv("br", (0.12, 0, 0.761), (0.21, 0.29), pg)
    for i in range(3):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.018, minor_radius=0.002, location=(0, -0.08 + i * 0.08, 0.77), rotation=(0, math.radians(90), 0))
        bpy.context.active_object.data.materials.append(rk.mat("ring_steel", (0.7, 0.7, 0.68), 0.2, 1.0))
    rk.camera((-0.3, -0.42, 0.98), (0, 0, 0.76), lens=50, fstop=4.5)
    return finish(out, center=(0, 0, 0.75), extent=2, luma=22)


@shot("P8-13")
def s13(out):
    desk_macro()
    pg = T.img_mat("booklet_page.png", 0.7, "binder")
    T.box("binder", (0, 0, 0.752), (0.5, 0.33, 0.012), rk.mat("binder_cover", (0.25, 0.28, 0.32), 0.5))
    T.plane_uv("br", (0.12, 0, 0.761), (0.21, 0.29), pg)
    T.box("tab", (0.24, 0.06, 0.763), (0.04, 0.03, 0.002), T.mat("seldom_yellow_exp", (0.78, 1.0, 0.0), 0.4, emit=(0.78, 1.0, 0.0), estr=0.3))
    rk.camera((0.35, -0.15, 0.86), (0.18, 0.04, 0.762), lens=70, fstop=3.5)
    return finish(out, center=(0, 0, 0.75), extent=1.5, luma=22)


@shot("P8-14")
def s14(out):
    G = T.garage()
    T.bench_capper((-2.55, 0.45, 1.05), accent=False)
    rk.accent((-2.55, 0.45, 1.25), energy=50, size_deg=12, offset=(0.6, -0.6, 0.6))
    rk.camera((-1.3, -0.5, 1.5), (-2.55, 0.45, 1.25), lens=45, fstop=4.0)
    return finish(out, center=(-2.5, 0.5, 1.2), extent=3, luma=17)


@shot("P8-15")
def s15(out):
    evidence_ring()
    rk.camera((0, -4.3, 3.5), (0, -0.05, 0), lens=38)
    return exp_finish(out)


@shot("P8-16")
def s16(out):
    desk_macro()
    # an open cardboard home-brew kit: empty brown beer bottles standing in it, a bag of loose crown caps beside
    card = rk.mat("cardbox", (0.6, 0.48, 0.32), 0.85)
    bx, by, bz = 0.0, 0.08, 0.752
    T.box("hb_floor", (bx, by, bz + 0.003), (0.42, 0.3, 0.006), card)
    for sx in (-0.21, 0.21):
        T.box("hb_end", (bx + sx, by, bz + 0.07), (0.006, 0.3, 0.14), card)
    for sy in (-0.15, 0.15):
        T.box("hb_side", (bx, by + sy, bz + 0.07), (0.42, 0.006, 0.14), card)
    T.box("hb_flap", (bx, by - 0.22, bz + 0.003), (0.42, 0.14, 0.004), card, rot=(math.radians(-8), 0, 0))
    amber = rk.mat("beer_amber", (0.32, 0.14, 0.04), 0.05)
    amber.node_tree.nodes["Principled BSDF"].inputs['Transmission Weight'].default_value = 0.85
    for i in range(6):     # empty amber beer bottles (no residue, no caps)
        T.lathe(f"beer{i}", T.BOTTLE, amber, (bx - 0.13 + (i % 3) * 0.13, by - 0.06 + (i // 3) * 0.12, bz + 0.006), seg=32)
    steel = rk.mat("crown_cap", (0.6, 0.58, 0.55), 0.3, 0.9)
    rng = random.Random(4)
    for i in range(14):
        T.crown_cap(f"cap{i}", (0.33 + rng.uniform(-0.07, 0.07), -0.12 + rng.uniform(-0.06, 0.06), bz - 0.2275 + 0.001), steel)
    rk.camera((0.18, -0.95, 1.38), (0.1, 0.0, 0.82), lens=40, fstop=5.6)
    return finish(out, center=(0, 0, 0.8), extent=2, luma=20)


@shot("P8-17")
def s17(out):
    evidence_ring(ring=True)
    rk.camera((0, -4.0, 4.0), (0, 0, 0), lens=36)
    return exp_finish(out)


@shot("P8-18")
def s18(out):
    bench_scene()
    evidence_bag("bag", (0, 0, 0.946), size=(0.16, 0.22))
    T.crown_cap("tcap", (0, -0.02, 0.952 - 0.2275), rk.M()["red"])
    rk.accent((0, -0.02, 0.955), energy=25, size_deg=10, offset=(0.25, -0.3, 0.4))
    rk.camera((0.12, -0.24, 1.12), (0, -0.02, 0.955), lens=70, fstop=5.0)
    return finish(out, center=(0, 0, 0.95), extent=1.5, luma=20)


@shot("P8-19")
def s19(out):
    G = T.garage()
    T.bench_capper((-2.55, 0.45, 1.05))
    T.box("evtag", (-2.4, 0.3, 1.06), (0.06, 0.04, 0.002), rk.mat("evtag", (0.85, 0.8, 0.6), 0.7))
    rk.camera((-0.4, -1.3, 1.6), (-2.4, 0.6, 1.1), lens=34)
    return finish(out, center=(-2, 0.5, 1), extent=4, luma=16)


@shot("P8-20")
def s20(out):
    evidence_ring(linked_ids=("CAPS", "CAPPER", "BROWN BOTTLE"), ring=True)
    rk.camera((0.3, -3.8, 3.6), (0, 0.05, 0), lens=36)
    return exp_finish(out)


@shot("P8-21")
def s21(out):
    G = T.garage()
    sx, sy, sz = G["shelf"]
    for i in range(3):
        T.box(f"mk{i}", (sx + 0.15, sy - 0.5 + i * 0.4, sz + 0.03), (0.06, 0.04, 0.04), rk.mat("marker_yellow", (0.75, 0.6, 0.1), 0.5))
    rk.spot("shelf_key", (-1.2, 0.0, 2.2), (sx, sy, sz), 250, (1.0, 0.82, 0.55), 35, 0.5, 0.1)
    rk.camera((-1.0, -0.6, 1.4), (-2.6, 1.1, 1.15), lens=40)
    return finish(out, center=(-2, 1, 1), extent=3, luma=16)


@shot("P8-22")
def s22(out):
    carr, trep = alt_world()
    T.sun_key(elev=10, azim=-110, energy=2.6, color=(1.0, 0.5, 0.2))       # dusk, low warm sun
    T.sky_backdrop(center=(0, 0), dist=60, warm=(1.0, 0.55, 0.25), cool=(0.3, 0.32, 0.45), strength=1.2)
    cam = (8.0, -9.0, 2.2); tgt = (-8, -1.5, 2.0)
    from sb_p4 import clear_view
    clear_view(cam, tgt)
    rk.camera(cam, tgt, lens=30, fstop=5.6, focus=17)
    return finish(out, center=(0, 0, 0), extent=16, luma=20)


@shot("P8-23")
def s23(out):
    desk_macro()
    T.plane_uv("letter", (0, 0, 0.752), (0.216, 0.279), T.img_mat("letter.png", 0.75, "letter"), rot=(0, 0, -0.15))
    T.box("sleeve", (0, 0, 0.758), (0.25, 0.31, 0.004), rk.mat("sleeve", (0.92, 0.92, 0.9), 0.05, alpha=0.12), rot=(0, 0, -0.15))
    rk.accent((-0.08, 0.0, 0.755), energy=90, size_deg=8, offset=(-0.2, -0.3, 0.5))    # the red margin line catches the light
    rk.spot("letter_key", (0.4, -0.5, 1.4), (0, 0, 0.755), 160, (1.0, 0.88, 0.7), 40, 0.7, 0.2)
    rk.camera((-0.25, -0.3, 0.92), (-0.06, 0.0, 0.755), lens=60, fstop=4.0)
    return finish(out, center=(0, 0, 0.75), extent=2, luma=26)


@shot("P8-24")
def s24(out):
    carr, trep = alt_world()
    T.sun_key(elev=5, azim=-120, energy=0.9, color=(1.0, 0.42, 0.14))
    W = carr["world"]
    rk.camera(tuple(W((-6, -16, 3.5))), tuple(W((0, 0, 1))), lens=32)
    return finish(out, center=tuple(W((0, 0, 0))), extent=14, luma=12)


if __name__ == "__main__":
    sid, outdir = sys.argv[-2], sys.argv[-1]
    rk.setup(res=(960, 540), spp=16)
    os.makedirs(outdir, exist_ok=True)
    SHOTS[sid](os.path.join(outdir, sid + ".png"))
