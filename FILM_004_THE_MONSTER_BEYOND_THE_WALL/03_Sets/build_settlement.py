"""FILM_004 set: THE HIDDEN SETTLEMENT - "the other side" (shots 320-420, Sc06 + Sc07).
    ./run.sh build_settlement.py [ids...] [--save]          (from 03_Sets/)
Layout (03_Sets/LAYOUT.txt): a pale limestone alcove (cliff ~140 m, overhanging lip) shelters the village from the
sky; giant trees grow in and around it. Arrival square (r 22 m, sized for the kneeling beast) at the origin; the
Hollow Beast sits at the north edge facing -Y with its hands at the square's rim; the elder's treatment platform
stands at its right hand (bandaged claw, crest shackle). Houses (Tripo, ~7 m ridge) ring the square on terraces;
stacked timber towers (Tripo, 30 m - the beast's standing height) stand on rock pillars, linked by rope walkways.
Bronze watch bell on a platform at the forest entrance (south).
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Euler, noise
import lib04 as L

A = L.args()
IDS = [a for a in A if a.isdigit()] or ["320", "330", "340", "350", "360", "370", "380", "390", "400", "410", "420"]
VOL = os.environ.get("VOL", "1") == "1"

sc = L.reset()
L.render_settings(samples=int(os.environ.get("SAMPLES", 64)))
M = L.kit_materials()
M["limestone"] = L.tex_mat("limestone", "rock_pitted_mossy", scale=16.0, tint=(0.78, 0.76, 0.72), sat=0.3, val=1.15,
                           bump=1.0, moss=0.35, moss_color=L.PAL["moss"], hue_var=0.45)
M["pillar"] = L.tex_mat("pillar_rock", "rock_pitted_mossy", scale=5.0, tint=(1.0, 0.95, 0.88), sat=0.35, val=1.25,
                        bump=0.9, moss=0.35, moss_color=L.PAL["moss"], hue_var=0.3)
M["square"] = L.tex_mat("square", "cobblestone_floor_04", scale=2.6, tint=(0.95, 0.9, 0.82), sat=0.45, val=0.95,
                        bump=0.8, hue_var=0.3)
M["earth"] = L.tex_mat("earth", "brown_mud_leaves_01" if os.path.exists(os.path.join(L.TEX, "brown_mud_leaves_01_diff.jpg")) else "mud_forest",
                       scale=2.5, tint=(0.85, 0.78, 0.7), sat=0.6, val=0.85, bump=0.6)
M["plank"] = L.tex_mat("plank", "brown_planks_05", scale=1.5, tint=(0.75, 0.5, 0.38), sat=0.8, val=0.9, bump=0.5)
M["rope"] = L.flat_mat("rope", (0.25, 0.19, 0.12), rough=0.9)
M["cloth"] = L.flat_mat("cloth_banner", (0.42, 0.12, 0.07), rough=0.9, noise_var=0.3, noise_scale=3)
set_col = L.collection("SETTLE_SET"); L.use(set_col)
rnd = random.Random(11)
R_SQ = 22.0
ALC = Vector((0, 70, 0))     # alcove centre
R_ALC = 120.0


def height(x, y):
    r = math.hypot(x, y)
    h = L.fbm(x, y, 0.012, 4, 21) * 6 + L.fbm(x, y, 0.05, 2, 22) * 0.6
    k = min(1, max(0, (r - R_SQ) / 30))
    terr = max(0, (y - 10) * 0.12) * k           # terraces climb toward the cliff
    terr = round(terr / 2.5) * 2.5 * 0.6 + terr * 0.4
    return h * k + terr + 0.0 * (1 - k)


ground = L.terrain("ground", 520, 300, height, M["ground"])
ground.data.materials.append(M["earth"])
for p in ground.data.polygons:
    c = p.center
    if math.hypot(c.x, c.y) < 70 or (c.y < 0 and abs(c.x) < 4 + L.fbm(c.x, c.y, 0.2, 2, 5) * 2):
        p.material_index = 1
M["sqmix"] = L.mix_mat("sqmix", "cobblestone_floor_04", "mud_forest", scaleA=2.6, scaleB=2.5, tintA=(0.62, 0.58, 0.52),
                       tintB=(0.7, 0.62, 0.52), sat=0.55, val=0.85, scale=0.14, lo=0.44, hi=0.52)
bm_ = bmesh.new()
for v_ in []: pass
bmesh.ops.create_circle(bm_, cap_ends=True, segments=72, radius=R_SQ)
for v in bm_.verts:
    a = math.atan2(v.co.y, v.co.x); v.co *= 1 + 0.12 * L.fbm(math.cos(a) * 9, math.sin(a) * 9, 0.4, 2, 7)
    v.co.z = 0.05
sq = L.mesh_obj("square_paving", bm_, M["sqmix"])

# ---------------------------------------------------------------- the rock alcove (overhanging limestone)
def cliff():
    bm = bmesh.new(); rows = []
    a0, a1, na, nz = math.radians(-10), math.radians(190), 90, 40
    H = 150.0
    for i in range(nz + 1):
        t = i / nz; z = -5 + t * H
        lean = 22 * (t ** 2.2)          # overhang: the face leans in over the village toward the top
        row = []
        for j in range(na + 1):
            a = a0 + (a1 - a0) * j / na
            d = Vector((math.cos(a), math.sin(a), 0))
            r = R_ALC + 22 * L.fbm(a * 30, z, 0.02, 4, 31) + 6 * L.fbm(a * 120, z * 3, 0.05, 2, 32) - lean
            # strata ledges
            r += 4.0 * L.fbm(a * 60, z * 2, 0.05, 3, 33)
            row.append(bm.verts.new((ALC.x + d.x * r, ALC.y + d.y * r, z)))
        rows.append(row)
    for i in range(nz):
        for j in range(na):
            bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
    # short roof lip (reads as an overhang from below without roofing the village over)
    top = rows[-1]; back = []
    for j, v in enumerate(top):
        d = (Vector((v.co.x, v.co.y, 0)) - Vector((ALC.x, ALC.y, 0))).normalized()
        back.append(bm.verts.new(v.co + d * 40 + Vector((0, 0, 12))))
    for j in range(na):
        bm.faces.new((top[j], back[j], back[j + 1], top[j + 1]))
    o = L.mesh_obj("alcove_cliff", bm, M["limestone"], smooth=True)
    for f in o.data.polygons: f.flip() if False else None
    return o


CLIFF = cliff()

# ---------------------------------------------------------------- vegetation
veg = L.collection("SETTLE_VEG"); L.use(veg)
GT = [L.giant_tree_proto(f"GT{k}", M, height=rnd.uniform(55, 66), seed=k) for k in range(3)]
MT = [L.mid_tree_proto(f"MT{k}", M, height=rnd.uniform(18, 26), seed=10 + k) for k in range(4)]
FERN = [L.fern_proto(f"FERN{k}", M, size=rnd.uniform(0.9, 1.4), seed=30 + k) for k in range(3)]
BUSH = [L.bush_proto(f"BUSH{k}", M, size=rnd.uniform(1.0, 1.8), seed=40 + k) for k in range(3)]


def free_spot(rnd, r0, r1, avoid_north=True):
    a = rnd.uniform(0, 6.28); r = rnd.uniform(r0, r1)
    x, y = math.cos(a) * r, math.sin(a) * r
    if avoid_north and abs(x) < 26 and 18 < y < 55: return None   # the beast's place
    if (Vector((x, y)) - ALC.xy).length > R_ALC - 15 and y > 0: return None   # inside cliff
    if abs(x) < 5 and y < 0: return None                              # entrance path
    return (x, y)


for i, (x, y) in enumerate(L.scatter_points(22, lambda r: free_spot(r, 40, 140), seed=1, min_d=30)):
    L.instance(GT[i % 3], (x, y, height(x, y) - 0.5), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.9, 1.1))
for i, (x, y) in enumerate(L.scatter_points(160, lambda r: free_spot(r, 75, 230), seed=2, min_d=10)):
    L.instance(MT[i % 4], (x, y, height(x, y) - 0.2), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.8, 1.25))
for i, (x, y) in enumerate(L.scatter_points(2500, lambda r: free_spot(r, 30, 160), seed=4)):
    L.instance(FERN[i % 3], (x, y, height(x, y)), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.7, 1.4))
for i, (x, y) in enumerate(L.scatter_points(500, lambda r: free_spot(r, 30, 160), seed=5)):
    L.instance(BUSH[i % 3], (x, y, height(x, y) - 0.3), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.5, 1.1))
# forest outside the alcove (south) - the beast pushes through it in 320
for i, (x, y) in enumerate(L.scatter_points(260, lambda r: (lambda x, y: (x, y) if (y < -60 and abs(x) > 6) else None)(r.uniform(-220, 220), r.uniform(-230, -50)), seed=6, min_d=11)):
    L.instance((MT + GT)[i % 7] if i % 9 else GT[i % 3], (x, y, height(x, y) - 0.3), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.85, 1.2))
L.canopy(M, (-220, 220), (-230, -70), z=(40, 58), count=500, seed=52, gap_fn=lambda x, y, r: abs(x) < 8 or r.random() < 0.3)

# ---------------------------------------------------------------- village
vil = L.collection("SETTLE_VILLAGE"); L.use(vil)
HOUSE = L.prop_proto("settle_house.glb", height=7.0, grade=(0.8, 0.95, (1.0, 0.96, 0.92)))
TOWER = L.prop_proto("settle_tower.glb", height=34.0, grade=(0.75, 0.95, (1.0, 0.96, 0.92)))
BELL = L.prop_proto("bell_platform.glb", height=11.0, grade=(0.8, 0.95, (1, 0.97, 0.94)))
CRATES = L.prop_proto("offering_crates.glb", height=1.6, grade=(0.7, 0.9, (1, 0.97, 0.94)))
LANTERN_M = L.flat_mat("lantern_glass", (1, 0.6, 0.25), emit=14, emit_color=(1.0, 0.55, 0.22))
IRON = L.flat_mat("iron", (0.03, 0.03, 0.03), rough=0.5, metal=0.8)
LANTERNS = []


def lantern(loc, light=True, energy=40):
    L.cyl("lantern", loc, 0.11, 0.26, LANTERN_M, verts=8)
    L.cyl("lantern_cap", (loc[0], loc[1], loc[2] + 0.17), 0.14, 0.06, IRON, verts=8, r2=0.03)
    if light:
        LANTERNS.append(L.point("lantern_l", loc, energy, (1.0, 0.56, 0.24), radius=0.08))


houses = []
for i, (x, y) in enumerate(L.scatter_points(110, lambda r: free_spot(r, R_SQ + 6, 105), seed=7, min_d=11.5)):
    rz = math.atan2(-y, -x) + rnd.uniform(-0.35, 0.35)      # face the square
    s = rnd.uniform(0.85, 1.2)
    o = L.instance(HOUSE, (x, y, height(x, y) - 0.25), rot_z=rz + math.radians(-90), scale=s)
    houses.append((x, y, rz, s))
    if i % 2 == 0:
        lantern((x + math.cos(rz) * 4.2 * s, y + math.sin(rz) * 4.2 * s, height(x, y) + 2.6), light=(math.hypot(x, y) < 60))
# rock pillars with towers (the vertical settlement), linked by walkways
PILLARS = []
for k, (a, r) in enumerate([(0.35, 62), (0.8, 78), (1.25, 70), (1.95, 74), (2.45, 66), (2.85, 80), (1.6, 92), (0.1, 88), (3.05, 58)]):
    x, y = math.cos(a) * r, math.sin(a) * r + 15
    h = rnd.uniform(10, 22)
    sc_ = rnd.uniform(1.0, 1.4)       # Tripo tower includes its own limestone pillar: 34-48 m overall
    t = L.instance(TOWER, (x, y, height(x, y) - 0.5), rot_z=rnd.uniform(0, 6.28), scale=sc_)
    PILLARS.append(Vector((x, y, height(x, y) + 34 * sc_ * 0.55)))
    for j in range(3):
        lantern((x + rnd.uniform(-3, 3), y + rnd.uniform(-3, 3), height(x, y) + 34 * sc_ * rnd.uniform(0.45, 0.85)), light=(j == 0), energy=120)


def walkway(p1, p2, sag=3.0, w=1.4):
    d = p2 - p1; n = max(6, int(d.length / 0.9)); side = Vector((-d.y, d.x, 0)).normalized()
    pts = []
    for i in range(n + 1):
        t = i / n; p = p1 + d * t; p.z -= sag * 4 * t * (1 - t); pts.append(p)
    for i in range(n):
        c = (pts[i] + pts[i + 1]) / 2
        L.box("plank", c, (w, 0.28, 0.06), M["plank"], rot=(0, 0, math.atan2(d.y, d.x) + math.pi / 2))
    for sgn in (-1, 1):
        L.tube("rope", [p + side * sgn * w * 0.5 + Vector((0, 0, 1.0)) for p in pts], [0.035] * len(pts), M["rope"], segs=5)


order = sorted(PILLARS, key=lambda v: math.atan2(v.y - 15, v.x))
for i in range(len(order) - 1):
    if (order[i] - order[i + 1]).length < 40:
        walkway(order[i], order[i + 1] + Vector((0, 0, -2)), sag=2.5)

# bell watch platform at the forest entrance; communal fire + kitchens
L.instance(BELL, (9, -34, height(9, -34)), rot_z=math.radians(180), name="bell_platform")
STONE = M["pillar"]
FIRE_M = L.flat_mat("fire", (1, 0.4, 0.1), emit=2.5, emit_color=(1.0, 0.34, 0.06))


def fireplace(loc, r=1.3, light=True):
    for k in range(12):
        a = 2 * math.pi * k / 12
        L.blob("hearthstone", (loc[0] + math.cos(a) * r, loc[1] + math.sin(a) * r, loc[2] + 0.15), 0.32, STONE, subdiv=2, amp=0.3, seed=k)
    L.blob("embers", (loc[0], loc[1], loc[2] + 0.2), r * 0.7, FIRE_M, subdiv=2, amp=0.4, seed=3, squash=(1, 1, 0.25))
    for k in range(5):
        L.blob("flame", (loc[0] + rnd.uniform(-0.3, 0.3), loc[1] + rnd.uniform(-0.3, 0.3), loc[2] + 0.6 + k * 0.12), 0.25 - k * 0.03, FIRE_M,
               subdiv=2, amp=0.5, seed=10 + k, squash=(1, 1, 2.2))
    if light:
        L.point("fire_l", (loc[0], loc[1], loc[2] + 1.2), 900, (1.0, 0.5, 0.18), radius=0.6)


FIRES = [(-12, -9), (13, -6), (-26, 14), (24, 18)]
for (x, y) in FIRES:
    fireplace((x, y, height(x, y)))
# smoke from communal kitchens
if VOL:   # one broad, thin haze layer under the overhang (kitchen smoke hanging in the alcove)
    L.volume_box("alcove_haze", (0, 70, 30), (220, 120, 40), density=0.0025, color=(0.75, 0.72, 0.7), aniso=0.3, soft=True)
# hen cages, crates, benches, laundry lines, banners: life in the square
for k in range(14):
    a = rnd.uniform(0, 6.28); r = rnd.uniform(R_SQ - 3, R_SQ + 4)
    x, y = math.cos(a) * r, math.sin(a) * r
    if 18 < y and abs(x) < 26: continue
    L.instance(CRATES, (x, y, height(x, y)), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.7, 1.0))
for k in range(16):  # lanterns on posts around the square
    a = 2 * math.pi * k / 16
    x, y = math.cos(a) * (R_SQ + 1), math.sin(a) * (R_SQ + 1)
    if 18 < y and abs(x) < 26: continue
    L.cyl("post", (x, y, 1.6), 0.08, 3.2, M["plank"], verts=8)
    lantern((x, y, 3.3), light=True, energy=60)
for k in range(10):   # laundry / bunting lines between houses
    h1, h2 = rnd.sample(houses[:40], 2)
    p1 = Vector((h1[0], h1[1], height(h1[0], h1[1]) + 5)); p2 = Vector((h2[0], h2[1], height(h2[0], h2[1]) + 5))
    if (p1 - p2).length > 22: continue
    n = 12; pts = [p1.lerp(p2, i / n) - Vector((0, 0, 1.2 * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
    L.tube("line", pts, [0.02] * len(pts), M["rope"], segs=4)
    for i in range(1, n, 2):
        L.box("cloth", pts[i] - Vector((0, 0, 0.35)), (0.5, 0.04, 0.6), M["cloth"] if i % 4 == 1 else L.flat_mat("cloth2", (0.55, 0.5, 0.4), 0.9),
              rot=(0, 0, math.atan2((p2 - p1).y, (p2 - p1).x)))

# ---------------------------------------------------------------- the beast's place + elder's platform
story = L.collection("SETTLE_STORY"); L.use(story)
BEAST_LOC = (0, 36, 0)
RIG = L.beast((BEAST_LOC[0], BEAST_LOC[1], height(*BEAST_LOC[:2]) - 0.3), math.radians(-90), eye_glow=0.25)
bpy.context.view_layer.update()


def bone_world(bone, tail=True):
    b = RIG.pose.bones[bone]
    return RIG.matrix_world @ (b.tail if tail else b.head)


def surface_below(p, up=30):
    hit = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), (p.x, p.y, p.z + up), (0, 0, -1))
    return hit[1] if hit[0] else p


HAND_R = bone_world("hand.R"); HAND_L = bone_world("hand.L")
SHACKLE = bpy.data.objects.get("beast_shackle.R")
def bbox_center(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return sum(pts, Vector()) / 8


SH_P = bbox_center(SHACKLE) if SHACKLE else HAND_R
BAND = bpy.data.objects.get("beast_bandage")
BAND_P = bbox_center(BAND) if BAND else HAND_R
# elder's treatment platform: timber scaffold with ladder beside the bandaged claw
plat_p = Vector((BAND_P.x + 2.6 * (1 if BAND_P.x >= HAND_R.x else -1), BAND_P.y - 1.5, 0))
plat_h = max(1.2, BAND_P.z - 1.0)
for dx in (-1.1, 1.1):
    for dy in (-1.1, 1.1):
        L.cyl("plat_leg", (plat_p.x + dx, plat_p.y + dy, plat_h / 2), 0.1, plat_h, M["plank"], verts=8)
L.box("plat_deck", (plat_p.x, plat_p.y, plat_h), (2.6, 2.6, 0.12), M["plank"])
L.box("plat_rail", (plat_p.x - 1.25, plat_p.y, plat_h + 0.5), (0.08, 2.6, 0.08), M["plank"])
for k in range(int(plat_h / 0.35)):
    L.box("ladder_rung", (plat_p.x, plat_p.y - 1.45, 0.3 + k * 0.35), (0.6, 0.05, 0.05), M["plank"])
BUCKET_M = L.tex_mat("bucket", "dark_wooden_planks", scale=0.4, tint=(0.8, 0.65, 0.5), sat=0.7, bump=0.4)
L.cyl("bucket", (plat_p.x + 0.6, plat_p.y + 0.5, plat_h + 0.25), 0.22, 0.38, BUCKET_M, verts=16)
L.cyl("cloth_pile", (plat_p.x - 0.5, plat_p.y + 0.6, plat_h + 0.1), 0.25, 0.1, L.flat_mat("clean_cloth", (0.7, 0.66, 0.58), 0.9), verts=12)
# the delivered carriage, set down in the square by the beast
L.use(story)
WAGON = L.prop_proto("tribute_wagon.glb", length=7.5, grade=(0.8, 0.9, (1, 0.97, 0.95)))
WAGON_P = (-7.5, 8.0)
L.instance(WAGON, (WAGON_P[0], WAGON_P[1], 0.1), rot_z=math.radians(70), name="tribute_wagon")
WAGON_TOP = Vector((WAGON_P[0], WAGON_P[1], 3.4))

# ---------------------------------------------------------------- light
L.use(set_col)
L.world_sky("kloofendal_misty_morning_puresky.hdr", strength=1.3, sat=0.5, tint=(0.9, 0.95, 1.0), rot_z=120)
SUN = L.sun("sun", (38, 0, 195), 4.5, (1.0, 0.88, 0.7), angle=1.5)
L.mist(40, 420)
DAY = dict(sun=3.5, sky=0.7, lant=1.0)


def time_of_day(kind):
    w = bpy.context.scene.world.node_tree.nodes["Background"]
    if kind == "day":
        SUN.data.energy = 4.5; SUN.rotation_euler = [math.radians(a) for a in (38, 0, 195)]; SUN.data.color = (1.0, 0.88, 0.7)
        w.inputs[1].default_value = 1.3; k = 1.0
    elif kind == "dusk":   # last daylight through the canopy, fire glow
        SUN.data.energy = 4.0; SUN.rotation_euler = [math.radians(a) for a in (80, 0, 250)]; SUN.data.color = (1.0, 0.55, 0.28)
        w.inputs[1].default_value = 0.45; k = 3.0
    for l in BASE_LANTERNS: l.data.energy = l["e0"] * k


BASE_LANTERNS = list(LANTERNS)
for l in BASE_LANTERNS: l["e0"] = l.data.energy

SETUPS = {}


def shot(fn):
    SETUPS[fn.__name__.split("_")[1]] = fn
    return fn


def warm_key(target, offset, energy=4000, size=30):
    k = L.point("warm_key", Vector(target) + Vector(offset), energy, (1.0, 0.72, 0.45), kind="SPOT", radius=0.6)
    k.data.spot_size = math.radians(size); k.rotation_euler = (Vector(target) - k.location).to_track_quat("-Z", "Y").to_euler()
    return k


BODY_C = Vector((BEAST_LOC[0], BEAST_LOC[1], 8))


def ch(blend, x, y, rz_deg, z=None):
    return L.append_char(blend, (x, y, height(x, y) if z is None else z), rot_z=math.radians(rz_deg))


@shot
def s_320():
    # OTS from the carriage high in the beast's hand: branches part, the village under the rock is revealed.
    time_of_day("day")
    cp = Vector((5, -88, 19)); tg = Vector((0, 30, 14))
    dirv = (tg - cp).normalized()
    for o in veg.objects:   # the beast has pushed the branches aside: clear the cone in front of the lens
        v = (o.location - cp).xy; d2 = dirv.xy.normalized()
        along = v.dot(d2)
        if along > -4 and (v - d2 * along).length < 10 + along * 0.4: o.hide_render = True
    cam = L.camera("320", cp, tg)
    for k in range(6):   # foreground branches parting at frame edges
        side = -1 if k % 2 else 1
        p0 = Vector((5 + side * rnd.uniform(8.5, 11), -84 + rnd.uniform(-1, 2), 19 + rnd.uniform(1, 6)))
        L.tube("fg_branch", [p0 + Vector((side * 6, -2, 1)), p0 + Vector((side * 2, 0, 0.3)), p0], [0.5, 0.35, 0.15], M["bark"], segs=8)
        L.blob("fg_leaves", p0 + Vector((side * 0.5, 0.5, 0.3)), 1.8, M["leaf"], subdiv=3, amp=0.4, seed=80 + k, squash=(1.2, 1, 0.6))
    return cam


@shot
def s_330():
    # Ground-level wide toward the beast's great hand ("foot") planted at the square; children in its path.
    time_of_day("day")
    for k, (dx, dy) in enumerate([(-3, -6), (2.5, -7.5)]):
        ch("sec_child_refugee.blend", HAND_L.x + dx, HAND_L.y + dy, 90 + 40 * k)
    ch("sec_woman_friend.blend", HAND_L.x + 11, HAND_L.y - 9, 150)
    return L.camera("330", (HAND_L.x + 1.5, HAND_L.y - 17, 0.35), (HAND_L.x - 1, HAND_L.y, 5.5))


@shot
def s_340():
    # MS tracking with Rowan climbing down; bread handed out, hen cages, carpenter on a roof.
    time_of_day("day")
    ch("rowan.blend", WAGON_P[0] + 3.4, WAGON_P[1] - 3.2, -40)
    ch("sec_carpenter.blend", -18, -14, 30)
    ch("sec_elder_healer.blend", -4, -6, 120)
    return L.camera("340", (WAGON_P[0] + 6.5, WAGON_P[1] - 6.5, 1.55), (WAGON_P[0] - 4, WAGON_P[1] + 6, 2.2), fstop=4, focus=7)


@shot
def s_350():
    # Long lens across the settlement: the old prisoner by the communal fire; the red-scarf woman with water.
    time_of_day("day")
    fx, fy = FIRES[0]
    ch("sec_prisoner_elderly.blend", fx + 1.8, fy + 0.6, 200)
    ch("elara.blend", fx + 2.8, fy + 2.2, 220)
    ch("sec_woman_offended.blend", fx - 1.8, fy - 0.5, 10)
    ch("sec_vegetable_merchant.blend", 7, 4.5, 200)   # foreground mover (frame edge, soft)
    cp = (14, 9, 1.6)
    return L.camera("350", cp, (fx + 2, fy + 1, 1.3), fstop=2.8, focus=(Vector(cp) - Vector((fx + 2, fy + 1, 1.3))).length)


@shot
def s_360():
    # Reunion two-shot (Elara's side), 50 mm; the square behind them.
    time_of_day("day")
    ch("rowan.blend", -2, -12, 0)
    ch("elara.blend", -0.9, -12.2, 180)
    return L.camera("360", (-5.5, -15.2, 1.55), (-1.4, -12.0, 1.35), fstop=2.8, focus=5.0)


@shot
def s_370():
    # End of the pull-back: the whole square, the beast seated beside it, villagers at its hand.
    time_of_day("day")
    ch("rowan.blend", -2, -12, 0); ch("elara.blend", -0.9, -12.2, 180)
    ch("sec_elder_healer.blend", plat_p.x, plat_p.y, 0, z=plat_h + 0.06)
    ch("sec_child_refugee.blend", HAND_L.x, HAND_L.y, -90, z=surface_below(HAND_L).z)
    return L.camera("370", (-14, -62, 26), (0, 14, 9))


@shot
def s_380():
    # Side-tracking with Rowan and Elara; scouts back from the forest with stretchers + lanterns.
    time_of_day("day")
    ch("rowan.blend", 10, -16, 90); ch("elara.blend", 10, -14.9, 90)
    ch("sec_scout.blend", 20, -26, 160)
    lantern((20.3, -26.3, 1.1), energy=30)
    for k in range(2):
        L.box("stretcher_pole", (16 + k * 0.7, -27, 0.4), (0.06, 2.4, 0.06), M["plank"])
    return L.camera("380", (14, -21.5, 1.45), (8, -12, 1.4))


@shot
def s_390():
    # Wide from behind Rowan pushing toward the resting hand: the elder on his platform cleaning the wound.
    time_of_day("day")
    ch("sec_elder_healer.blend", plat_p.x, plat_p.y, 90, z=plat_h + 0.06)
    ch("rowan.blend", plat_p.x - 1, plat_p.y - 8, 80)
    warm_key(BAND_P, (-4, -5, 4), energy=6000, size=40)
    L.point("hang_lantern", (plat_p.x - 1.2, plat_p.y - 1.2, plat_h + 2.0), 150, (1.0, 0.56, 0.24), radius=0.1)
    return L.camera("390", (plat_p.x - 1.6, plat_p.y - 13, 1.7), (BAND_P.x, BAND_P.y, BAND_P.z))


@shot
def s_400():
    # Insert: the imperial crest under the rust of the broken restraint.
    time_of_day("day")
    vs = [SHACKLE.matrix_world @ v.co for v in SHACKLE.data.vertices]
    vs = [p for p in vs if abs(p.z - SH_P.z) < 0.6] or vs
    far = sorted(vs, key=lambda p: -((p - SH_P).xy.length))[:max(1, len(vs) // 50)]
    plate = sum(far, Vector()) / len(far)
    out = plate - SH_P; out.normalize()
    side = out.cross(Vector((0, 0, 1))).normalized()
    L.point("raking", plate + out * 1.2 + side * 1.8 + Vector((0, 0, 1.2)), 1500, (1.0, 0.72, 0.42), radius=0.3)
    L.point("fill", plate + out * 2.5 - side * 1.5 + Vector((0, 0, 0.3)), 250, (0.6, 0.7, 0.9), radius=1.0)
    print("SHACKLE", SH_P, "out", out)
    a = math.radians(55); d2 = (out * math.cos(a) + side * math.sin(a)).normalized()
    plate2 = SH_P + d2 * 1.45
    return L.camera("400", plate2 + d2 * 5.5 + Vector((0, 0, 0.4)), plate2, fstop=5.6)


@shot
def s_410():
    # Low and intimate beside the giant finger: the bucket, the cloth, Rowan's hand on the finger.
    time_of_day("day")
    ch("rowan.blend", plat_p.x - 2.2, plat_p.y + 0.2, 60)
    warm_key(BAND_P, (-3, -4, 3), energy=5000, size=45)
    L.point("hang_lantern", (plat_p.x - 1.2, plat_p.y - 1.2, plat_h + 2.0), 150, (1.0, 0.56, 0.24), radius=0.1)
    out = (BAND_P - BODY_C); out.z = 0; out.normalize()
    cp = BAND_P + out * 6.5; cp.z = 0.8
    return L.camera("410", cp, (BAND_P.x, BAND_P.y, BAND_P.z + 0.8), fstop=2.8)


@shot
def s_420():
    # Dusk silhouette: Rowan beside the resting hand, a child brings fruit; fires and lanterns behind.
    time_of_day("dusk")
    ch("rowan.blend", HAND_L.x - 3, HAND_L.y - 9, 0)
    ch("sec_child_refugee.blend", HAND_L.x - 1.8, HAND_L.y - 9.5, 180)
    ch("elara.blend", HAND_L.x - 9, HAND_L.y - 17, 60)
    warm_key(Vector((HAND_L.x - 3, HAND_L.y - 9, 1)), (5, -6, 3), energy=1500, size=40)
    return L.camera("420", (HAND_L.x + 5, HAND_L.y - 29, 1.6), (HAND_L.x - 4, HAND_L.y, 8.5))


if not os.environ.get("NOCOMP"):
    L.comp(fog_color=(0.6, 0.63, 0.64), fog=0.4, bloom=0.45, vignette=0.25, lift=(1.0, 1.0, 1.0), gain=(1.03, 1.01, 0.97))
if "--save" in A:
    L.save("settlement.blend")

base_objs = set(bpy.data.objects); base_cols = set(bpy.data.collections)
veg_state = {o.name: o.hide_render for o in veg.objects}
for sid in IDS:
    cam = SETUPS[sid]()
    L.render_cam(cam)
    for o in veg.objects: o.hide_render = veg_state[o.name]
    for o in list(bpy.data.objects):
        if o not in base_objs: bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections):
        if c not in base_cols: bpy.data.collections.remove(c)
