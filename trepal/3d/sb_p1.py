"""Trepal Part 1 storyboard: one key frame per shot (960x540, 16 spp, OIDN). Run one shot per process:
    python3 sb_p1.py P1-03 /out/dir
Each function builds its set, figures and camera; finish() lights, grades and renders to the house luma."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import tk, rk, tsets as T

SHOTS = {}


def shot(sid):
    def d(f):
        SHOTS[sid] = f
        return f
    return d


def finish(path, center=(0, 0, 0), extent=8.0, fig_target=None, luma=14.0, key_from=(-3, -5, 4.5), rim_from=(1.5, 1.5, 2.2), night=False, **kw):
    if night:
        kw.setdefault("fill", 45.0); kw.setdefault("moon", 80.0)
        luma = min(luma, 11.0) if luma < 16 else luma
    rk.look(center=center, extent=extent, fig_target=fig_target, key_from=key_from, rim_from=rim_from, **kw)
    rk.grade(sat=0.8 if night else 1.1, bloom=0.03 if luma >= 18 else 0.25)
    return render_balanced(path, luma)


def scale_light(k):
    """Scale every light, emitter and the world by k (keeps the grade's shoulder working on sane levels)."""
    for o in bpy.data.objects:
        if o.type == 'LIGHT':
            o.data.energy *= k
    for m in bpy.data.materials:
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == 'EMISSION':
                    n.inputs['Strength'].default_value *= k
                elif n.type == 'BSDF_PRINCIPLED':
                    n.inputs['Emission Strength'].default_value *= k
    w = bpy.context.scene.world
    if w and w.node_tree and "Background" in w.node_tree.nodes:
        w.node_tree.nodes["Background"].inputs['Strength'].default_value *= k


def render_balanced(path, luma):
    """render_to_luma, but a needed darkening is done on the lights, not the view exposure (the grade's highlight
    shoulder sits before view exposure: darkening there flattens bright sets into a grey veil)."""
    sc = bpy.context.scene
    pct, spp = sc.render.resolution_percentage, sc.cycles.samples
    sc.render.resolution_percentage = 25; sc.cycles.samples = 4
    probe = path.replace(".png", "_probe.png")
    for _ in range(3):
        rk.render(probe); L = rk.luma(probe)
        if abs(math.log2(luma / max(L, 0.1))) < 0.25:
            break
        ev = max(-4.0, min(4.0, math.log2(luma / max(L, 0.1)) * 1.1))
        if ev < 0 or sc.view_settings.exposure < 0:
            scale_light(2 ** ev)
        else:
            sc.view_settings.exposure = min(5.0, sc.view_settings.exposure + ev)
    try:
        os.remove(probe)
    except OSError:
        pass
    sc.render.resolution_percentage = pct; sc.cycles.samples = spp
    rk.render(path); L = rk.luma(path)
    print(f"LUMA {os.path.basename(path)} {L:.1f} (view exposure {sc.view_settings.exposure:+.2f})")
    return L


def alt_world(lit_trepal=False, lit_carr=False, grove=True, dress=True, seed=0):
    """ALT: the two lots on the sandy grove road (Carr house left, Trepal house right, hedge between)."""
    P = rk.M()
    sand = T.tex("dense_sand", 0.25, (0.62, 0.64, 0.62)); grass = T.tex("sparse_grass", 0.3, (0.7, 0.78, 0.7))
    gm = T.mixed("yard", sand, grass)
    T.ground("ground", (0, 0), (120, 100), gm)
    T.ground("road", (0, -15), (120, 5), T.tex("gravelly_sand", 0.3, (0.36, 0.37, 0.37)), z=0.01)
    g1, carr = T.ranch_house("carr", (-9, 0, 0), 0, lit=lit_carr, seed=1)
    g2, trep = T.ranch_house("trepal", (13, 3, 0), 0, w=12, d=8.5, carport=False, porch=False, lit=lit_trepal,
                             wall_tint=(0.85, 0.86, 0.82), seed=2)
    # Trepal's detached garage behind his house
    T.ranch_house("tgarage", (20.5, 12.5, 0), 0, w=6.5, d=6.0, carport=False, porch=False, wall_tint=(0.85, 0.86, 0.82), seed=3)
    carr["porch"] = tuple(carr["world"](carr["porch"]))
    T.hedge((4, -10, 0), (4, 14, 0))
    mb, _ = T.mailbox((-13.5, -12.2, 0))
    if dress:
        T.yard_dressing(carr, 1); T.yard_dressing(trep, 2, hoop_on=False)
        T.power_line((-50, -18, 0), (50, -18, 0), n=4)
    if grove:
        T.grove((-40, 20), rows=4, cols=13, fruit=45, seed=seed + 1)
        T.grove((-40, -26), rows=2, cols=13, fruit=45, seed=seed + 2, skip=lambda p: abs(p.y + 15) < 4)
        T.grove((29, -8), rows=4, cols=3, fruit=45, seed=seed + 3)
        T.grove((-40, -6), rows=4, cols=3, dx=6.5, fruit=45, seed=seed + 4)
    T.fade([gm], (0, 0), 30, 48)
    return carr, trep


def holding_glass(fig, side="R"):
    """A standing guest holds a drink in front of the chest (hands in front of the body, never behind)."""
    import poses as PO
    bpy.context.view_layer.update()
    R = fig.root.matrix_world.to_3x3()
    sh = fig.h.bone_head(f"upperarm01.{side}")
    tgt = sh + R @ Vector((0.1 if side == "L" else -0.1, -0.3, -0.28))
    fig.reach(side, tgt, elbow=(0.6, 0.3, -1))
    PO.grip(fig.h, side, 0.7)
    bpy.context.view_layer.update()
    pp = PO.palm_point(fig.h, side)
    T.glass_tumbler(fig.name + "_drink", (pp.x, pp.y, pp.z - 0.06), h=0.11)


def clear_near(xy, r):
    """Hide table settings (plates, glasses) within r of a macro target so nothing blurs across the frame."""
    for o in bpy.data.objects:
        if o.type == 'MESH' and (o.name.startswith("bq_plate") or o.name.startswith("bq_glass")):
            if (Vector((o.location.x, o.location.y)) - Vector(xy)).length < r:
                o.hide_render = True
    m = bpy.data.materials.get("tablecloth")    # the game table under the cards: dark charcoal cloth so cream cards read
    if m:
        m.node_tree.nodes["Principled BSDF"].inputs['Base Color'].default_value = (0.05, 0.05, 0.055, 1)
    for o in bpy.data.objects:      # macro: let the key spot shape the props, not the room fill
        if o.type == 'LIGHT' and o.name.startswith("bq_fill"):
            o.data.energy = 8


# ================================================================================================ the hook
@shot("P1-01")
def s01(out):
    """Night: the lit two-storey resort wing with its porte-cochere and royal palms; Goreck walks in with a weekend bag."""
    rk.world_color((0.004, 0.003, 0.002))
    H = T.hotel_ext(night=True)
    g = tk.Fig("goreck", "woman", "w_blouse_cream").place((-2.4, -19.6, 0), 170).walk(0.3)
    bpy.context.view_layer.update()
    try:
        bag, _ = tk.ph("vintage_suitcase", (0, 0, 0), height=0.42)
        w = g.h.bone_tail("wrist.R")
        bag.location = (w.x - 0.04, w.y, w.z - 0.43); bag.rotation_euler.z = math.radians(80)
    except Exception as e:
        print("bag skip", e)
    rk.spot("gk_follow", (-5.5, -23.5, 4.0), (-2.4, -19.6, 1.0), 1400, (1.0, 0.85, 0.65), 18, 0.5, 0.1)
    rk.camera((-4.6, -25.6, 1.6), (-1.0, -10.0, 2.3), lens=28)
    return finish(out, center=(0, -4, 0), extent=26, fig_target=(-2.4, -19.6, 1), luma=17, night=True)


@shot("P1-02")
def s02(out):
    """Lobby: Goreck signs the register at the front desk, clerk behind; from behind her left shoulder, low 3/4."""
    L = T.lobby()
    g = tk.Fig("goreck", "woman", "w_blouse").place((0.3, 0.5, 0), 180 + 8).stand(lean=12, weight="R", look=(32, 0))
    g.reach("L", (0.22, 0.86, 1.16), elbow=(0.2, 0.6, -1))
    c = tk.Fig("clerk", "man", "shirt").place((0.05, 1.85, 0), 0).stand(weight="L", look=(25, 8))
    c.reach("R", (-0.25, 1.45, 1.16), elbow=(-0.3, -0.6, -1))
    rk.camera((-1.5, -1.8, 1.6), (0.2, 1.0, 1.2), lens=34)
    return finish(out, center=(0, 1, 0), extent=7, fig_target=(0.2, 0.8, 1.2), luma=15, key_from=(-2.5, -3.5, 3))


def banquet_people(B, n_seated=10, n_standing=5, seed=7, skip_tables=()):
    rng = random.Random(seed); figs = []
    outfits = ["shirt", "suit", "suit_grey", "shirt_blue", "w_blouse_navy", "w_blouse_cream", "w_blouse_rose", "polo", "polo_green"]
    seats = [s for s in B["seats"] if s[2] not in skip_tables]
    rng.shuffle(seats)
    for i, ((x, y), face, tc) in enumerate(seats[:n_seated]):
        o = rng.choice(outfits); kind = "woman" if o.startswith("w_") else rng.choice(["man", "man", "heavy"])
        f = tk.Fig(f"guest{i}", kind, o)
        a = math.radians(face + 90 - 90)
        # chair behind the seat point
        tk.chair((x, y), face)
        tk.seat(f, (x, y, 0.47), face, feet_fwd=0.42, hands=("thigh", (tc[0] + (x - tc[0]) * 0.7, tc[1] + (y - tc[1]) * 0.7, 0.8)),
                lean=10, look=(tc[0], tc[1], 1.0))
        figs.append(f)
    return figs


@shot("P1-03")
def s03(out):
    """Crane reveal over the banquet room set for the game."""
    rk.world_color((0, 0, 0))
    B = T.banquet()
    banquet_people(B, n_seated=18, seed=3)
    for i, (p, hd) in enumerate((((-5.6, 2.6, 0), 30), ((-4.9, 3.0, 0), 210), ((5.6, 3.3, 0), 160))):
        tk.Fig(f"stand{i}", ["man", "woman", "heavy"][i], ["suit", "w_blouse", "shirt"][i]).place(p, hd).stand(weight="LR"[i % 2], look=(5, 0))
    rk.camera((-7.6, -7.4, 4.6), (0.2, 0.6, 0.6), lens=28)
    return finish(out, center=(0, 0.5, 0), extent=14, fig_target=(0, 0, 1), luma=15)


@shot("P1-04")
def s04(out):
    """Whip pan lands on the stage: an actor in a suit staggers back toward the chaise, hand to chest (game
    theatre) under a stage spot; guests' backs in the foreground turn to watch."""
    B = T.banquet()
    a = tk.Fig("actor", "man", "suit").place((0.9, 4.5, 0.5), 15).stand(lean=-16, weight="R", look=(-18, -10))
    a.reach("R", (0.86, 4.32, 1.78), elbow=(0.6, 0.2, -1)); a.reach("L", (1.55, 4.3, 1.55), elbow=(0.6, 0.4, -0.5))
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith("vintage_day_bed"):
            T.clay_override([o], rk.mat("daybed_fabric", (0.45, 0.42, 0.36), 0.8))
    rk.spot("stage_spot", (2.5, 1.0, 4.5), (0.8, 4.7, 1.2), 1600, (1.0, 0.8, 0.55), 22, 0.35, 0.1)
    for i, (x, y, hd) in enumerate(((2.6, 1.6, 225), (3.3, 2.6, 200), (-0.9, 2.0, 150))):
        w_ = tk.Fig(f"watch{i}", ["man", "woman", "heavy"][i], ["shirt", "w_blouse", "stripe"][i]).place((x, y, 0), hd).stand(weight="LR"[i % 2], look=(-5, 0))
        holding_glass(w_)
    rk.camera((3.4, -1.4, 1.65), (0.6, 4.5, 1.5), lens=36, fstop=4.0, focus=6.4)
    return finish(out, center=(1, 3, 0), extent=9, fig_target=(0.9, 4.7, 1.6), luma=15, key_from=(2, -4, 3))


@shot("P1-05")
def s05(out):
    """Macro, low 3/4 (no hands): a clue envelope and a suspect card on the tablecloth by a candle."""
    B = T.banquet(tables=((0, 0),))
    cards = [T.img_mat(f"clue{i}.png", 0.7, f"clue{i}") for i in range(3)]
    T.paper("card1", (0.15, -0.35, 0.77), (0.1, 0.15), cards[0], rz=math.radians(18))
    T.paper("card2", (0.27, -0.28, 0.771), (0.1, 0.15), cards[1], rz=math.radians(-8))
    env = T.box("envelope", (0.0, -0.42, 0.772), (0.2, 0.11, 0.004), rk.mat("env_paper", (0.75, 0.72, 0.64), 0.8), rot=(0, 0, math.radians(-12)))
    T.box("env_flap", (0.0, -0.39, 0.775), (0.19, 0.05, 0.002), rk.mat("env_paper2", (0.7, 0.67, 0.6), 0.8), rot=(0, 0, math.radians(-12)))
    clear_near((0.12, -0.36), 0.35)
    rk.spot("macro_key", (0.5, -0.8, 1.4), (0.12, -0.36, 0.77), 90, (1.0, 0.82, 0.55), 16, 0.5, 0.1)
    rk.camera((0.36, -0.72, 1.12), (0.13, -0.33, 0.77), lens=50, fstop=6.3)
    return finish(out, center=(0, 0, 0.8), extent=3, luma=18)


@shot("P1-06")
def s06(out):
    """Trepal at the side table arranging stacks of booklets; seen 3/4 from behind through out-of-focus guests."""
    B = T.banquet()
    for k in range(6):
        T.paper(f"tstack{k}", (-6.5, 4.22, 0.78 + k * 0.006), (0.21, 0.28), T.img_mat("booklet_page.png", 0.7, "tst"), rz=math.radians(90 + k * 2), thick=0.006)
    t = tk.Fig("trepal", "man", "polo").place((-6.5, 4.62, 0), 0).stand(lean=22, weight="L", look=(18, 0))
    t.reach("R", (-6.64, 4.24, 0.83), elbow=(0.5, 0.5, -1)); t.reach("L", (-6.36, 4.22, 0.83), elbow=(0.5, 0.5, -1))
    banquet_people(B, n_seated=8, seed=11)
    g1 = tk.Fig("fg1", "man", "suit").place((-3.35, 1.5, 0), 60).stand(weight="R")
    rk.camera((-3.0, 0.2, 1.7), (-6.4, 4.3, 1.1), lens=55, fstop=2.8, focus=5.2)
    return finish(out, center=(-5, 3, 0), extent=8, fig_target=(-6.5, 4.6, 1.2), luma=15, key_from=(2.5, -3, 3))


@shot("P1-07")
def s07(out):
    """Macro slide (low angle, no hands): the game kit on a tablecloth: clue cards, toy dagger, prop vial, string."""
    B = T.banquet(tables=((0, 0),))
    cards = [T.img_mat(f"clue{i}.png", 0.7, f"clue{i}") for i in range(4)]
    for i in range(4):
        T.paper(f"card{i}", (-0.35 + i * 0.13, -0.3 + (i % 2) * 0.04, 0.771 + i * 0.001), (0.1, 0.15), cards[i], rz=math.radians(-15 + i * 9))
    try:
        d, _ = tk.ph("ornate_medieval_dagger", (0.2, -0.45, 0.77), rz=30, width=0.3)
    except Exception as e:
        print("dagger skip", e)
    vial = T.lathe("vial", [(0, 0), (0.012, 0), (0.012, 0.07), (0.006, 0.08), (0.006, 0.09), (0, 0.09)],
                   rk.mat("vial_glass", (0.7, 0.75, 0.72), 0.05), (-0.05, -0.5, 0.765))
    vial.data.materials[0].node_tree.nodes["Principled BSDF"].inputs['Transmission Weight'].default_value = 1.0
    T.lathe("cork", [(0, 0), (0.007, 0), (0.0075, 0.018), (0, 0.018)], rk.mat("cork", (0.45, 0.32, 0.2), 0.9), (-0.05, -0.5, 0.85))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.05, minor_radius=0.003, location=(-0.3, -0.52, 0.769))
    bpy.context.active_object.data.materials.append(rk.mat("string", (0.7, 0.66, 0.58), 0.9))
    clear_near((-0.05, -0.42), 0.4)
    rk.spot("macro_key", (-0.4, -0.9, 1.5), (-0.05, -0.42, 0.77), 90, (1.0, 0.82, 0.55), 18, 0.5, 0.1)
    rk.camera((-0.5, -0.88, 1.15), (-0.05, -0.4, 0.775), lens=45, fstop=6.3)
    return finish(out, center=(0, 0, 0.8), extent=3, luma=18)


@shot("P1-08")
def s08(out):
    """Trepal hands a booklet to a guest at the side table (orbit R)."""
    B = T.banquet()
    t = tk.Fig("trepal", "man", "polo").place((-6.55, 4.6, 0), 20).stand(weight="L", look=(15, 0))
    g = tk.Fig("guest", "woman", "w_blouse_rose").place((-5.95, 3.3, 0), 200).stand(weight="R", look=(10, 0))
    hp = Vector((-6.25, 3.95, 1.1))
    t.reach("R", hp + Vector((-0.05, 0.06, 0)), elbow=(0.6, 0.5, -1)); g.reach("L", hp + Vector((0.07, -0.05, 0)), elbow=(0.6, 0.5, -1))
    hb = T.paper("handed_booklet", tuple(hp), (0.21, 0.28), T.img_mat("booklet_page.png", 0.7, "bk2"), thick=0.01)
    for o in (hb, bpy.data.objects["handed_booklet_back"]):
        o.rotation_euler = (math.radians(70), 0, math.radians(30))
    banquet_people(B, n_seated=6, seed=12)
    rk.camera((-3.4, 1.0, 1.65), (-6.3, 4.0, 1.15), lens=42, fstop=3.5)
    return finish(out, center=(-6, 4, 0), extent=7, fig_target=(-6.3, 3.9, 1.2), luma=15, key_from=(3, -3, 3))


@shot("P1-09")
def s09(out):
    """Over the shoulder of a seated guest (soft, readable): Goreck at the next table, turned toward Trepal."""
    B = T.banquet()
    banquet_people(B, n_seated=7, seed=13, skip_tables=((4.3, -1.5), (1.5, -2.4)))
    gk = tk.Fig("goreck", "woman", "w_blouse")
    tk.chair((3.4, -1.95), 115)
    tk.seat(gk, (3.4, -1.95, 0.45), 115, hands=("thigh", "thigh"), lean=6, look=(-6.5, 4.5, 1.6))
    fg = tk.Fig("fg_guest", "man", "suit_grey")
    tk.chair((1.0, -3.2), 20)
    tk.seat(fg, (1.0, -3.2, 0.45), 20, hands=("thigh", "thigh"), lean=4, look=(3.4, -1.95, 1.1))
    rk.spot("gk_key", (1.5, -0.5, 2.6), (3.4, -1.95, 1.0), 300, (1.0, 0.85, 0.65), 20, 0.5, 0.1)
    rk.camera((0.15, -4.35, 1.42), (3.3, -1.95, 1.0), lens=50, fstop=3.2, focus=3.75)
    return finish(out, center=(2, -2, 0), extent=7, fig_target=(3.4, -1.9, 1.0), luma=16, key_from=(-3, -2, 3))


@shot("P1-10")
def s10(out):
    """Night crane down: the two houses among orange trees, Trepal's lit, the Carr house dark."""
    carr, trep = alt_world(lit_trepal=True, lit_carr=False)
    T.sun_key(elev=20, azim=-30, energy=0.35, color=(0.9, 0.6, 0.3))
    rk.point("trepal_porch_light", (13 - 1.4, 3 - 4.25 - 0.6, 2.3), 120, (1.0, 0.6, 0.25), 0.1)
    rk.camera((2, -38, 19), (3, 1, 0), lens=34)
    return finish(out, center=(2, 0, 0), extent=30, luma=12, night=True)


@shot("P1-11")
def s11(out):
    """Goreck sets her glass on the cloth and rises; from behind her, push-in (then HARD STOP to black)."""
    B = T.banquet()
    banquet_people(B, n_seated=8, seed=14, skip_tables=((4.6, -1.6),))
    gk = tk.Fig("goreck", "woman", "w_blouse").place((3.45, -1.75, 0), 90).stand(lean=16, weight="R", look=(18, 0))
    gk.reach("R", (3.85, -1.95, 0.83), elbow=(0.6, 0.4, -1))
    T.glass_tumbler("gk_glass", (3.88, -1.97, 0.765))
    tk.chair((2.95, -1.8), 0)
    rk.camera((1.6, -2.6, 1.55), (3.9, -1.7, 1.05), lens=40, fstop=3.0)
    return finish(out, center=(3, -1, 0), extent=7, fig_target=(3.6, -1.9, 1.2), luma=14, key_from=(3, -3, 3))


# ================================================================================================ the Carrs, Alturas
@shot("P1-13")
def s13(out):
    """A sunny morning: a family member stands at the roadside mailbox, a single white envelope in his hand at waist
    height, just taken from the open box; flag up."""
    carr, trep = alt_world()
    for o in list(bpy.data.objects):            # replace the default mailbox with the flag-up one
        if o.name.startswith(("mb_",)):
            bpy.data.objects.remove(o)
    mb, flag = T.mailbox((-13.5, -12.2, 0), flag_up=True)
    T.sun_key(elev=14, azim=-25, energy=6.0, color=(1.0, 0.7, 0.36))
    rk.world_color((0.09, 0.07, 0.05), 1.0)
    # morning sky glow behind the grove (a warm gradient backdrop, far away)
    sky = rk.mat("sky_glow", (0, 0, 0), 1.0)
    N = sky.node_tree.nodes; Lk = sky.node_tree.links
    N.remove(N["Principled BSDF"]); em = N.new("ShaderNodeEmission"); em.inputs['Strength'].default_value = 1.6
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); Lk.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = N.new("ShaderNodeValToRGB"); Lk.new(sep.outputs['Z'], ramp.inputs['Fac'])
    ramp.color_ramp.elements[0].color = (1.0, 0.68, 0.36, 1); ramp.color_ramp.elements[1].color = (0.45, 0.5, 0.58, 1)
    Lk.new(ramp.outputs['Color'], em.inputs['Color']); Lk.new(em.outputs[0], N["Material Output"].inputs['Surface'])
    T.box("sky_backdrop", (-30, 45, 12), (140, 0.5, 30), sky)
    T.box("sky_backdrop2", (-75, 0, 12), (0.5, 140, 30), sky)
    th = math.radians(25); fw = Vector((math.sin(th), -math.cos(th), 0)); rt = Vector((-math.cos(th), -math.sin(th), 0))
    pos = Vector((-12.75, -12.55, 0))
    f = tk.Fig("carr_m", "man", "shirt_blue").place(tuple(pos), 25).stand(lean=8, weight="R", look=(30, 0))
    tgt = pos + fw * 0.3 + rt * 0.12 + Vector((0, 0, 1.0))
    f.reach("R", tgt, elbow=(0.6, 0.3, -1))
    bpy.context.view_layer.update()
    w = f.h.bone_tail("wrist.R")
    T.box("envelope", tuple(w + fw * 0.06 + Vector((0, 0, 0.02))), (0.24, 0.11, 0.004), rk.mat("env_white", (0.9, 0.89, 0.84), 0.55),
          rot=(math.radians(-35), 0, th))
    rk.camera((-11.4, -16.6, 1.5), (-13.15, -12.4, 1.05), lens=36, fstop=4.0, focus=4.3)
    return finish(out, center=(-13, -11, 0), extent=8, fig_target=(-13.1, -12.5, 1.1), luma=30)


@shot("P1-14")
def s14(out):
    """Macro push across the typed letter (illustrative) on a kitchen table; the RED margin line is the accent."""
    wood = T.tex("wood_table_001", 1.0) if False else T.tex("wood_floor", 1.2, (0.55, 0.42, 0.3))
    T.box("table", (0, 0, 0.73), (1.6, 1.0, 0.04), wood)
    let = T.plane_uv("letter", (0.0, 0.0, 0.752), (0.216, 0.279), T.img_mat("letter.png", 0.75, "letter"), rot=(0, 0, math.radians(-12)))
    T.box("fold_env", (0.3, 0.18, 0.753), (0.24, 0.11, 0.004), rk.mat("env_paper", (0.72, 0.69, 0.6), 0.8), rot=(0, 0, math.radians(20)))
    T.glass_tumbler("tumbler", (-0.32, 0.2, 0.75))
    rk.accent((0.0, 0.0, 0.76), energy=60, size_deg=25)
    rk.camera((-0.35, -0.42, 0.98), (0.0, 0.02, 0.75), lens=60, fstop=2.4)
    return finish(out, center=(0, 0, 0.75), extent=2.5, luma=22)


@shot("P1-15")
def s15(out):
    """Inside the screen porch: two adults stand over the letter on a table (push in through the screen)."""
    wm = T.tex("white_stucco", 0.6, (0.9, 0.86, 0.76))
    T.ground("porch_floor", (0, 0), (5, 5), T.tex("concrete_floor_02", 1.0))
    T.box("house_wall", (0, 2.0, 1.4), (5, 0.2, 2.8), wm)
    T.door("pdoor", (1.1, 1.9, 0), (0, -1, 0), w=0.9)
    T.window("pwin", (-1.0, 1.9, 1.5), (0, -1, 0), w=1.2, h=1.0, lit=False, blinds=True)
    fr = rk.mat("porch_frame", (0.68, 0.66, 0.6), 0.5)
    for x in (-2.4, 2.4):
        T.box("ppost", (x, -1.6, 1.3), (0.09, 0.09, 2.6), fr)
    T.box("prail", (0, -1.6, 0.9), (4.8, 0.06, 0.06), fr)
    T.box("pscreen", (0, -1.6, 1.3), (4.8, 0.01, 2.6), rk.mat("screen", (0.05, 0.05, 0.05), 0.8, alpha=0.18))
    tb = T.try_ph("round_wooden_table_01", (0, 0.35, 0), height=0.76)
    T.paper("letter_p", (0.02, 0.32, 0.765), (0.216, 0.279), T.img_mat("letter.png", 0.75, "letter2"), rz=0.3)
    a = tk.Fig("peggy", "woman", "w_casual").place((-0.6, 0.95, 0), 40).stand(lean=18, weight="L", look=(18, 0))
    b = tk.Fig("pye", "man", "work").place((0.65, 0.9, 0), -45).stand(lean=14, weight="R", look=(18, 0))
    b.reach("R", (0.3, 0.55, 0.8), elbow=(0.5, 0.5, -1))
    T.sun_key(elev=30, azim=-70, energy=2.0)
    rk.camera((0.6, -3.0, 1.55), (0.0, 0.5, 0.95), lens=36)
    return finish(out, center=(0, 0.5, 0), extent=5, fig_target=(0, 0.9, 1.1), luma=17)


@shot("P1-16")
def s16(out):
    """3D map: Florida on the explainer slab, a yellow pin on Alturas (east of Bartow)."""
    T.exp_slab()
    land, pins, Pm = T.florida_map(scale=0.9, pins=((-81.715, 27.871, "Alturas"),))
    x, y = Pm(-81.715, 27.871)
    rk.camera((x - 0.8, y - 4.2, 3.6), (x - 0.2, y - 0.3, 0), lens=34)
    rk.grade()
    return rk.render_to_luma(out, target=24, lo=20, hi=30)


@shot("P1-17")
def s17(out):
    """Crane up over the grove rows; the two houses small at the end of the rows."""
    carr, trep = alt_world()
    T.grove((-40, 34), rows=3, cols=13, fruit=45, seed=40)
    T.sun_key(elev=28, azim=-40, energy=2.4)
    rk.camera((-28, 46, 14), (-2, 4, 0), lens=30)
    return finish(out, center=(-8, 18, 0), extent=30, luma=17)


@shot("P1-18")
def s18(out):
    """Peggy and Pye carry grocery bags in from the carport (track past the porch, from the yard)."""
    carr, trep = alt_world(grove=False)
    T.sun_key(elev=30, azim=-60, energy=2.2)
    W = carr["world"]; cx, cy, _ = carr["carport"]; d = carr["d"]
    a = tk.Fig("peggy", "woman", "w_casual").place(tuple(W((cx - 2.6, -d / 2 - 1.3, 0))), 270).walk(0.15)
    b = tk.Fig("pye", "man", "work").place(tuple(W((cx - 1.2, -d / 2 - 1.6, 0))), 270).walk(0.62)
    bag_m = rk.mat("paper_bag", (0.55, 0.45, 0.32), 0.85)
    for f in (a, b):
        bpy.context.view_layer.update()
        sh = f.h.bone_head("upperarm01.L")
        tgt = sh + Vector((-0.28, 0.0, -0.32))
        f.reach("L", tgt, elbow=(0.6, 0.3, -1))
        bpy.context.view_layer.update()
        hnd = f.h.bone_tail("wrist.L")
        T.box(f.name + "_bag", tuple(hnd + Vector((-0.1, -0.03, -0.02))), (0.2, 0.3, 0.4), bag_m, bevel=0.01)
    rk.camera(tuple(W((cx - 5.5, -d / 2 - 9.5, 1.9))), tuple(W((cx - 2.2, -d / 2 - 1.2, 1.0))), lens=36)
    return finish(out, center=tuple(W((cx - 2, -d / 2, 0))), extent=10, fig_target=tuple(W((cx - 2, -d / 2 - 1.4, 1))), luma=17)


@shot("P1-19")
def s19(out):
    """Two teens playing one-on-one at the carport hoop: a jump shot (ball just released), a defender arm up."""
    carr, trep = alt_world(grove=False)
    T.sun_key(elev=34, azim=-50, energy=3.0)
    W = carr["world"]; cx, cy, _ = carr["carport"]
    hoop_base = W((cx + 2.2, -carr["d"] / 2 - 1.2, 0))
    for o in [o for o in bpy.data.objects if o.name.startswith("island_tree_01_inst")]:
        if (o.location - hoop_base).length < 12:
            for c in [o] + list(o.children_recursive):
                c.hide_render = True
    hb = Vector(hoop_base)
    # shooter: facing the hoop (+Y), right hand up over the head (follow-through), left guide hand at the side of the head
    sh = tk.Fig("duane", "teen", "teen").place(tuple(hb + Vector((-0.4, -3.2, 0.12))), 180).stand(weight="R", look=(-22, 0))
    h = sh.h
    sh.reach("R", tuple(hb + Vector((-0.34, -2.92, 2.02))), elbow=(0.25, -0.8, 0.1))
    sh.reach("L", tuple(hb + Vector((-0.55, -3.0, 1.84))), elbow=(0.7, -0.2, -0.5))
    h.rot("foot.L", (1, 0, 0), -20); h.rot("foot.R", (1, 0, 0), -20)
    sh.root.location.z = 0.12
    # defender: facing the shooter, one arm up to contest, knees bent
    de = tk.Fig("travis", "teen", "polo_green").place(tuple(hb + Vector((-0.2, -2.2, 0))), 0).stand(lean=6, weight="L", look=(-15, 0))
    de.reach("L", tuple(hb + Vector((-0.12, -2.5, 2.0))), elbow=(0.6, -0.3, -0.4))
    de.reach("R", tuple(hb + Vector((0.25, -2.4, 1.0))), elbow=(0.6, 0.2, -0.6))
    de.h.rot("lowerleg01.L", (1, 0, 0), 14); de.h.rot("lowerleg01.R", (1, 0, 0), 14)
    T.basketball(tuple(hb + Vector((-0.2, -2.2, 2.95))))
    rk.camera(tuple(hb + Vector((-4.6, -6.4, 1.7))), tuple(hb + Vector((-0.3, -2.4, 1.6))), lens=36)
    return finish(out, center=tuple(hb), extent=9, fig_target=tuple(hb + Vector((-0.3, -2.7, 1.2))), luma=17)


@shot("P1-20")
def s20(out):
    """Explainer: the property from above on the blue-grey slab; the converted garage in #E3FF00."""
    T.exp_slab()
    P = rk.M()
    g1, carr = T.ranch_house("carr", (-2.6, 0, 0), 0, w=14, d=9, porch=True, carport=True)
    g3, gar = T.ranch_house("conv_garage", (-2.6 + 12.5, 9.0, 0), 0, w=6, d=6, carport=False, porch=False)
    g2, trep = T.ranch_house("trepal", (22, 3, 0), 0, w=12, d=8.5, carport=False, porch=False)
    for g in (g1, g2):
        T.clay_override([g])
    T.hot([g3])
    root = rk.empty("model_root");
    for g in (g1, g2, g3):
        g.parent = root
    root.scale = (0.12, 0.12, 0.12); root.location = (-1.0, -0.5, 0)
    T.box("exp_road", (0, -1.75, 0.005), (8, 0.45, 0.01), rk.mat("exp_dim", (0.22, 0.23, 0.24), 0.7))
    T.box("exp_drive", (-0.2, -1.2, 0.006), (0.35, 0.7, 0.01), rk.mat("exp_dim", (0.22, 0.23, 0.24), 0.7))
    rk.camera((0.0, -5.9, 5.4), (-0.1, 0.1, 0), lens=32)
    rk.grade()
    return rk.render_to_luma(out, target=26, lo=22, hi=32)


@shot("P1-21")
def s21(out):
    """The Carr kitchen: a 1988 picture calendar on the wall beside the fridge and cabinets, days struck in pen."""
    K = T.kitchen()
    fx, fy, _ = K["fridge"]
    # calendar on the back wall between the upper cabinets and the fridge
    cx, cy, cz = fx - 0.85, 2.75 - 0.075, 1.5
    T.plane_uv("calendar", (cx, cy, cz), (0.38, 0.59), T.img_mat("calendar_1988_kitchen.png", 0.7, "kcal"), rot=(math.radians(90), 0, 0))
    T.cyl("nail", (cx, cy + 0.01, cz + 0.27), (cx, cy - 0.02, cz + 0.27), 0.003, rk.mat("nail", (0.5, 0.5, 0.5), 0.3, 1.0))
    T.try_ph("vintage_telephone_wall_clock", (cx - 0.55, cy - 0.05, 1.75), height=0.3, floor=False)
    rk.spot("cal_rake", (cx + 0.9, cy - 1.2, 2.3), (cx, cy, cz), 160, (1.0, 0.85, 0.6), 22, 0.5, 0.1)
    rk.camera((cx - 0.55, cy - 1.55, 1.55), (cx + 0.12, cy, 1.42), lens=40, fstop=4.0)
    return finish(out, center=(cx, cy, 1.2), extent=4, luma=18)


@shot("P1-22")
def s22(out):
    """Dusk: the Carr house lights come on, grove going dark around it (pull back and up)."""
    carr, trep = alt_world(lit_carr=True)
    T.sun_key(elev=6, azim=-120, energy=1.2, color=(1.0, 0.45, 0.15))
    W = carr["world"]
    rk.point("carr_porch_light", tuple(W((-14 * 0.12, -4.5 - 0.7, 2.4))), 150, (1.0, 0.6, 0.25), 0.1)
    rk.camera((-6, -40, 15), (-8, -1, 0), lens=36)
    return finish(out, center=(-8, 0, 0), extent=26, luma=13)


if __name__ == "__main__":
    sid, outdir = sys.argv[-2], sys.argv[-1]
    rk.setup(res=(960, 540), spp=16)
    os.makedirs(outdir, exist_ok=True)
    SHOTS[sid](os.path.join(outdir, sid + ".png"))
