"""Timeline for C32 HighwayHouse: 12 shots on the VO (frame = round(t*60)+1), one continuous camera."""
import bpy, math, os, random, bisect
from mathutils import Vector, Matrix, Euler, Quaternion
from hh_common import *
import hh_env as E
import hh_house as HH
import hh_vehicles as VH
import hh_anim as A

GEN = os.path.join(ROOT, "assets", "gen")
RIGS = os.path.join(ROOT, "assets", "rigs")

# ------------------------------------------------------------------ interpolation
def pchip(xs, ys):
    """Monotone cubic (Fritsch-Carlson) -> f(x)."""
    n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n
    m[0] = d[0]; m[-1] = d[-1]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0:
            m[i] = 0.0
        else:
            w1 = 2 * h[i] + h[i - 1]; w2 = h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    def f(x):
        if x <= xs[0]:
            return ys[0]
        if x >= xs[-1]:
            return ys[-1]
        i = bisect.bisect_right(xs, x) - 1
        t = (x - xs[i]) / h[i]
        h00 = 2 * t ** 3 - 3 * t ** 2 + 1; h10 = t ** 3 - 2 * t ** 2 + t; h01 = -2 * t ** 3 + 3 * t ** 2; h11 = t ** 3 - t ** 2
        return h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1]
    return f

def lin(pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    def f(x):
        if x <= xs[0]:
            return ys[0]
        if x >= xs[-1]:
            return ys[-1]
        i = bisect.bisect_right(xs, x) - 1
        t = (x - xs[i]) / (xs[i + 1] - xs[i])
        return ys[i] + (ys[i + 1] - ys[i]) * t
    return f

def ease_pts(pts):
    """Piecewise smoothstep between (f, value) points."""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    def f(x):
        if x <= xs[0]:
            return ys[0]
        if x >= xs[-1]:
            return ys[-1]
        i = bisect.bisect_right(xs, x) - 1
        t = smooth01((x - xs[i]) / (xs[i + 1] - xs[i]))
        return ys[i] + (ys[i + 1] - ys[i]) * t
    return f

FEND = 2543

# ------------------------------------------------------------------ time of day
# (frame, morning, day, dusk, night, strength, rot, sun_energy, sun_elev, sun_az)
SKY = [
    # S1 golden-hour opener (sun low and orange), interior bulb on
    (1, 0, 1, 0.3, 0, 0.55, 0.0, 7.5, 16, 255),     # opener: strong low sun, weak sky fill = real contrast, no haze
    (180, 0, 1, 0.3, 0, 0.55, 0.0, 7.5, 16, 255),
    (230, 0, 1, 0, 0, 1.3, 0.3, 4.6, 24, 110),       # rewind lands in a bright morning
    (637, 0, 1, 0, 0, 1.3, 0.3, 4.6, 24, 110),
    (660, 0, 1, 0, 0, 1.3, 1.0, 4.8, 40, 150),
    (685, 0, 1, 0.5, 0, 1.3, 2.6, 3.6, 14, 250),
    (700, 0, 1, 0, 0, 1.3, 3.8, 4.8, 45, 140),
    (725, 0, 1, 0.5, 0, 1.3, 5.4, 3.6, 14, 250),
    (745, 0, 1, 0, 0, 1.3, 6.6, 4.8, 48, 150),
    (790, 0, 1, 0, 0, 1.3, 7.0, 4.8, 42, 170),
    (1215, 0, 1, 0, 0, 1.3, 7.3, 4.6, 30, 210),
    (1300, 0, 1, 0.3, 0, 1.0, 7.4, 5.5, 16, 235),
    (1380, 0, 1, 0.6, 0, 1.0, 7.4, 4.0, 9, 245),
    (1450, 0, 1, 1, 1, 0.35, 7.4, 0.4, 35, 200),
    (1500, 0, 1, 1, 1, 0.35, 7.4, 0.4, 35, 200),
    (1508, 0, 1, 0, 0, 1.3, 7.4, 4.6, 35, 160),
    (1540, 0, 1, 0, 0, 1.3, 7.4, 4.6, 35, 160),
    (1548, 0, 1, 1, 1, 0.35, 7.4, 0.4, 35, 200),
    (1580, 0, 1, 1, 1, 0.35, 7.4, 0.4, 35, 200),
    (1588, 0, 1, 0, 0, 1.3, 7.4, 4.6, 35, 160),
    (1610, 0, 1, 0, 0, 1.3, 7.4, 4.6, 35, 160),
    (1618, 0, 1, 1, 1, 0.35, 7.4, 0.4, 35, 200),
    (2065, 0, 1, 1, 1, 0.35, 7.4, 0.4, 35, 200),
    (2085, 0, 1, 0, 0, 1.3, 7.6, 4.6, 22, 110),      # S11 morning packing
    (2240, 0, 1, 0, 0, 1.3, 7.6, 4.6, 22, 110),
    (2330, 0, 1, 0.3, 0, 0.55, 7.6, 7.5, 16, 250),      # S12 golden hour (matches the opener)
    (FEND, 0, 1, 0.3, 0, 0.55, 7.6, 7.5, 15, 255),
]

def key_sky(w, sun, S):
    for (f, mo, dy, du, ni, st, rot, se, el, az) in S:
        E.sky_state(w, f, morning=mo, day=dy, dusk=du, night=ni, strength=st, rotz=rot)
        sun.data.energy = se; sun.data.keyframe_insert("energy", frame=f)
        sun.rotation_euler = (math.radians(90 - el), 0, math.radians(az)); sun.keyframe_insert("rotation_euler", frame=f)
        warm = max(0.0, min(1.0, (28 - el) / 16.0)) if ni == 0 else 0.0   # golden rows (el 16) read clearly warm
        sun.data.color = (1.0, 0.95 - 0.33 * warm, 0.88 - 0.55 * warm); sun.data.keyframe_insert("color", frame=f)
    set_interp(sun, "LINEAR"); set_interp(sun.data, "LINEAR"); set_interp(w.node_tree, "LINEAR")

def build_time(sc, sun, LMP, lamps, P):
    w = sc.world
    S = SKY
    key_sky(w, sun, S)
    # night level 0..1 per frame (for practicals)
    nf = lin([(s[0], s[4]) for s in S])
    # vehicle lamps follow the night level
    for f in range(1, FEND + 1, 10):
        VH.key_lamps(LMP, f, nf(f))
    for nm in ("HeadLamp", "TailLamp"):
        set_interp(LMP[nm].node_tree, "LINEAR")
    # street lamps: on at night; S9 cascade (one by one from far to near)
    head_m = bpy.data.materials["SodiumLamp"]
    em = [n for n in head_m.node_tree.nodes if n.type == "EMISSION"][0]
    def lamp_level(f):
        if f < 180:
            return 1.0
        if f < 1380:
            return 0.0
        return 1.0 if nf(f) > 0.5 or f >= 1425 else 0.0
    for (f, v) in ((1, 1), (180, 1), (181, 0), (1379, 0)):
        em.inputs[1].default_value = 20 * v; em.inputs[1].keyframe_insert("default_value", frame=f)
    # cascade: each lamp light switches at its own frame (order by distance to house, far first)
    order = sorted(range(len(lamps)), key=lambda i: -abs(lamps[i][0]))
    for k, i in enumerate(order):
        x, head, lo = lamps[i]
        on = 1380 + int(45 * k / max(1, len(order) - 1))
        segs = [(1, 1), (180, 1), (181, 0), (on, 0), (on + 1, 1), (1500, 1), (1508, 0), (1547, 0), (1548, 1), (1587, 1), (1588, 0), (1617, 0),
                (1618, 1), (2084, 1), (2085, 0), (2329, 0), (2330, 1)]
        for f, v in segs:
            lo.data.energy = 900 * v; lo.data.keyframe_insert("energy", frame=f)
        set_interp(lo.data, "CONSTANT")
    em.inputs[1].default_value = 20; em.inputs[1].keyframe_insert("default_value", frame=1400)
    for f, v in ((1500, 1), (1508, 0), (1547, 0), (1548, 1), (1587, 1), (1588, 0), (1617, 0), (1618, 1), (2084, 1), (2085, 0), (2329, 0), (2330, 1)):
        em.inputs[1].default_value = 20 * v; em.inputs[1].keyframe_insert("default_value", frame=f)
    set_interp(head_m.node_tree, "CONSTANT")
    # interior practicals: bulb on at night (S1, S10 nights, S11 night); off when he has left (S12)
    bulb = bpy.data.materials["BulbGlow"]; bem = [n for n in bulb.node_tree.nodes if n.type == "EMISSION"][0]
    bl = P["bulb_light"].data; fill = P["fill"].data; spill = P["window_spill"].data
    def keyp(f, bulb_on, fill_e, spill_e):
        bem.inputs[1].default_value = 30.0 * bulb_on; bem.inputs[1].keyframe_insert("default_value", frame=f)
        bl.energy = 60 * bulb_on; bl.keyframe_insert("energy", frame=f)
        fill.energy = fill_e; fill.keyframe_insert("energy", frame=f)
        spill.energy = spill_e; spill.keyframe_insert("energy", frame=f)
    for f, b_, fi, sp in ((1, 1, 120, 60), (180, 1, 120, 60), (230, 0, 380, 320), (1380, 0, 380, 320), (1450, 1, 110, 0),
                          (1500, 1, 110, 0), (1508, 0, 380, 320), (1547, 0, 380, 320), (1548, 1, 110, 0), (1587, 1, 110, 0), (1588, 0, 380, 320),
                          (1617, 0, 380, 320), (1618, 1, 110, 0), (1870, 1, 110, 0), (1880, 0, 110, 0),   # S11 lights out in bed
                          (2084, 0, 110, 0), (2085, 0, 380, 320), (2245, 0, 380, 320), (2250, 0, 0, 0)):
        keyp(f, b_, fi, sp)
    for idb in (bulb.node_tree, bl, fill, spill):
        set_interp(idb, "LINEAR")
    # film exposure per stretch (bright, clean look; nights and interiors lifted)
    vs = sc.view_settings
    for f, ev in ((1, -0.1), (176, -0.1), (215, 0.4), (250, 0.15), (520, 0.15), (540, 0.4), (680, 0.4), (700, 0.15),
                  (1370, 0.15), (1440, 0.6), (1480, 0.7), (1870, 0.7), (1890, 0.9), (2050, 0.9), (2085, 0.4), (2245, 0.4),
                  (2275, 0.2), (2330, -0.05), (FEND, -0.1)):
        vs.exposure = ev; vs.keyframe_insert("exposure", frame=f)
    if sc.animation_data and sc.animation_data.action:
        set_interp(sc, "LINEAR")
    return nf

# ------------------------------------------------------------------ construction progress
def progress(f):
    if f < 175:
        return 1.0
    if f < 240:
        return 1.0 - smooth01((f - 175) / 62.0)
    if f < 655:
        return 0.0
    if f < 740:
        return (f - 655) / 85.0
    return 1.0

def build_construction(HWY, TUN, lamps):
    grow = bpy.data.objects.new("HWY_Grow", None); bpy.context.scene.collection.objects.link(grow)
    wallg = bpy.data.objects.new("WALL_Grow", None); bpy.context.scene.collection.objects.link(wallg)
    furn = []
    for tag in ("N", "S"):
        d = HWY[tag]
        for k in ("deck", "slope"):
            d[k].parent = grow
        d["wall"].parent = wallg
        furn += [d["jersey"], d["kerb"]] + d["rails"]
    for o in bpy.data.objects:
        if o.name.startswith(("Median_", "RailPost", "Lamp_", "LampHead_", "LampLight_")) and o.parent is None:
            furn.append(o)
    tunnel = [o for o in bpy.data.objects if o.name.startswith(("Tunnel_", "Portal_", "Wing_"))]
    for o in tunnel:
        o.parent = wallg
    frames = list(range(170, 250, 2)) + list(range(650, 750, 2))
    def gz(f):
        p = progress(f); return max(0.001, smooth01(p / 0.45))
    def wz(f):
        p = progress(f)
        steps = smooth01((p - 0.30) / 0.12) * 0.35 + smooth01((p - 0.42) / 0.12) * 0.35 + smooth01((p - 0.54) / 0.12) * 0.30
        return max(0.001, steps)
    bake(grow, "scale", lambda f: gz(f), frames, index=2)
    bake(wallg, "scale", lambda f: wz(f), frames, index=2)
    # highway objects invisible when fully flat (pre-construction)
    for o in [grow, wallg]:
        pass
    allflat = [HWY[t][k] for t in ("N", "S") for k in ("deck", "slope", "wall")] + tunnel
    for o in allflat:
        vis(o, 1, True); vis(o, 236, False); vis(o, 656, True)
    # deck reveal (asphalt + paint) late in the build
    rv = bpy.data.materials["DeckAsphalt"].node_tree.nodes["reveal"].outputs[0]
    for f in frames:
        p = progress(f)
        rv.default_value = smooth01((p - 0.72) / 0.18); rv.keyframe_insert("default_value", frame=f)
    set_interp(bpy.data.materials["DeckAsphalt"].node_tree, "LINEAR")
    # furniture (barriers, rails, lamps) only when the road is finished
    for r in furn:
        for o in [r] + list(r.children_recursive):
            vis(o, 1, True); vis(o, 200, False); vis(o, 722, True)
    return grow, wallg

# ------------------------------------------------------------------ props
def make_props(C, H, P):
    pr = {}
    env_m = image_mat("EnvelopeRed", os.path.join(GEN, "envelope_red.png"), rough=0.55)
    card_m = image_mat("OfferCard", os.path.join(GEN, "offer_card.png"), rough=0.6)
    # glow-able card: add emission keyed by node 'glow'
    nt = card_m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (1.0, 0.6, 0.15, 1); b.inputs["Emission Strength"].default_value = 0.0
    # envelope (flat) 22 x 12 cm, card 18 x 10.5 cm
    def card(name, w, h, mat, th=0.002):
        o = box(name, (w, th, h), (0, 0, 0), C, mat)
        me = o.data
        for p in me.polygons:      # map the whole image onto both big faces, readable from either side
            back = p.normal.y > 0.5
            for li, vi in zip(p.loop_indices, p.vertices):
                co = me.vertices[vi].co
                u = co.x / w + 0.5
                me.uv_layers[0].data[li].uv = ((1.0 - u) if back else u, co.z / h + 0.5)
        return o
    pr["envelope"] = card("Envelope", 0.22, 0.12, env_m, 0.004)
    pr["card"] = card("OfferCardObj", 0.18, 0.105, card_m, 0.002)
    pr["folded"] = card("EnvelopeFolded", 0.11, 0.06, env_m, 0.012)
    pr["folded2"] = card("EnvelopeFolded2", 0.11, 0.06, env_m, 0.012)
    # egg
    egg = bpy.data.objects.new("Egg", bpy.data.meshes.new("Egg")); C.objects.link(egg)
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=0.024)
    for v in bm.verts:
        v.co.z *= 1.3
        if v.co.z > 0:
            v.co.x *= 0.92; v.co.y *= 0.92
    bm.to_mesh(egg.data); bm.free()
    for p in egg.data.polygons:
        p.use_smooth = True
    egg.data.materials.append(simple_mat("EggShell", (0.78, 0.6, 0.45), 0.45))
    pr["egg"] = egg
    # wall shelf for the egg (front wall, right of the window)
    sh_m = simple_mat("ShelfWood", (0.35, 0.22, 0.12), 0.6)
    pr["eggshelf"] = box("EggShelf", (0.22, 0.5, 0.025), (H["xf"] - 0.11, -0.75, 1.62), C, sh_m)
    box("EggShelfBracket", (0.02, 0.02, 0.12), (H["xf"] - 0.03, -0.75, 1.55), C, sh_m)
    # bowl + chopsticks
    pr["bowl"] = append_ph_model("wooden_bowl_01", C, "RiceBowl", scale=0.38)
    rice = box("Rice", (0.08, 0.08, 0.02), (0, 0, 0.035), C, simple_mat("Rice", (0.92, 0.9, 0.85), 0.7), bevel=0.01)
    rice.parent = pr["bowl"]
    chop_m = simple_mat("Chopstick", (0.55, 0.35, 0.18), 0.5)
    cs = bpy.data.objects.new("Chopsticks", None); C.objects.link(cs)
    for k, dx in enumerate((-0.006, 0.006)):
        c_ = box(f"Chopstick{k}", (0.005, 0.22, 0.005), (dx, 0.11, 0.0), C, chop_m); c_.parent = cs
    pr["chopsticks"] = cs
    # tea set on the table
    pr["teaset"] = append_ph_model("tea_set_01", C, "TeaSet", loc=(1.1, -1.25, 1.22), rot=(0, 0, 0.4))
    # photo frame on the table edge (falls face-down in S10)
    ph_m = image_mat("FamilyPhoto", os.path.join(GEN, "photo.png"), rough=0.3)
    fr = bpy.data.objects.new("PhotoFrameRoot", None); C.objects.link(fr)
    fb = box("PhotoFrame", (0.16, 0.015, 0.21), (0, 0, 0.105), C, simple_mat("FrameWood", (0.25, 0.12, 0.06), 0.4), bevel=0.004); fb.parent = fr
    pic = card("PhotoPic", 0.13, 0.17, ph_m, 0.001); pic.parent = fr; pic.location = (0, -0.009, 0.105)
    leg = box("PhotoLeg", (0.01, 0.07, 0.15), (0, 0.04, 0.075), C, simple_mat("FrameWood", (0.25, 0.12, 0.06), 0.4)); leg.parent = fr
    leg.rotation_euler = (math.radians(-20), 0, 0)
    pr["photo"] = fr
    # calendar on the side wall
    cal_m = image_mat("Calendar", os.path.join(GEN, "calendar.png"), rough=0.7)
    cal = card("Calendar", 0.3, 0.4, cal_m, 0.002); cal.location = (1.2, H["yl"] + 0.01, 2.1); cal.rotation_euler = (0, 0, 0)
    pr["calendar"] = cal
    # shopping bag with leeks
    bag_m = image_mat("BagWoven", os.path.join(GEN, "bag.png"), rough=0.5)
    bag = bpy.data.objects.new("BagRoot", None); C.objects.link(bag)
    bb = box("Bag", (0.32, 0.14, 0.30), (0, 0, -0.23), C, bag_m, bevel=0.02); bb.parent = bag
    leek_m = simple_mat("Leek", (0.25, 0.5, 0.15), 0.5)
    for k in range(3):
        l = box(f"Leek{k}", (0.025, 0.025, 0.42), (-0.08 + 0.07 * k, 0.0, -0.05), C, leek_m, bevel=0.01); l.parent = bag
        l.rotation_euler = (0, math.radians(-12 + 10 * k), 0)
    hdl_m = simple_mat("BagHandle", (0.8, 0.8, 0.78), 0.5)
    for sx in (-1, 1):
        h_ = box(f"BagHandle{sx}", (0.012, 0.012, 0.10), (sx * 0.04, 0, -0.05), C, hdl_m); h_.parent = bag
    pr["bag"] = bag
    # packing boxes (S11/S12)
    bx = append_ph_model("cardboard_box_01", C, "PackBoxSrc", loc=(0, 0, -50))
    pr["boxsrc"] = bx
    # survey stakes with red ribbons (pre-construction)
    st_m = simple_mat("StakeWood", (0.55, 0.42, 0.25), 0.7); rb_m = simple_mat("Ribbon", (0.8, 0.05, 0.05), 0.5)
    stakes = []
    for k in range(14):
        x = -60 + k * 10
        for side in (1, -1):
            y = side * (E.hw(x) + E.DW + 1.0)
            s = box(f"Stake_{k}_{side}", (0.05, 0.05, 1.0), (x, y, 0.5), C, st_m)
            r = box(f"StakeRibbon_{k}_{side}", (0.01, 0.18, 0.04), (x, y + 0.08, 0.92), C, rb_m)
            stakes += [s, r]
    for o in stakes:
        vis(o, 1, False); vis(o, 225, True); vis(o, 700, False)
    return pr

def place(o, f, loc, rot=None, interp="BEZIER"):
    o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None:
        o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=f)

HOLDS = []
def hold(prop, actor, bone, f_on, f_off, offset=None):
    """Register a hand hold; baked after all animation (prop follows the hand bone world matrix)."""
    HOLDS.append((prop, actor, bone, f_on, f_off, offset))

OFFS = {}
def bake_holds(sc):
    for prop, actor, bone, f_on, f_off, offset in sorted(HOLDS, key=lambda h: h[3]):
        if isinstance(offset, str) and offset.startswith("copy:"):
            offset = OFFS[offset[5:]]
        rig = actor.rig
        pb = rig.pose.bones[bone]
        sc.frame_set(f_on - 1)
        M_static = prop.matrix_world.copy()
        sc.frame_set(f_on)
        Mb = rig.matrix_world @ pb.matrix
        off = offset if offset is not None else Mb.inverted() @ M_static
        OFFS.setdefault(prop.name, off)
        prop.rotation_mode = "XYZ"
        for f in range(f_on, f_off + 1):
            sc.frame_set(f)
            M = rig.matrix_world @ pb.matrix @ off
            loc, rot, scl = M.decompose()
            prop.location = loc; prop.rotation_euler = rot.to_euler("XYZ", prop.rotation_euler)
            prop.keyframe_insert("location", frame=f); prop.keyframe_insert("rotation_euler", frame=f)
        for fc in fcurves(prop):
            for kp in fc.keyframe_points:
                if f_on <= kp.co.x <= f_off:
                    kp.interpolation = "LINEAR"

# ------------------------------------------------------------------ characters
def load_rig(blend, rig_name, body_name, C, suffix=""):
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.objects = [n for n in src.objects]
    rig = body = None
    for o in dst.objects:
        C.objects.link(o)
        if o.type == "ARMATURE":
            rig = o
        elif o.type == "MESH":
            body = o
    if suffix:
        rig.name = rig_name + suffix; body.name = body_name + suffix
        rig.data = rig.data.copy()
    return rig, body
