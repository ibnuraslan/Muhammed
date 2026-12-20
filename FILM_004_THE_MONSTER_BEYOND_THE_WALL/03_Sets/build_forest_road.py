"""FILM_004 set: ROAD BEYOND THE WALL / ANCIENT FOREST (shots 220, 310, 440, 450, 460).
    /opt/bin/blender -b -P FILM_004_THE_MONSTER_BEYOND_THE_WALL/03_Sets/build_forest_road.py -- [ids...] [--save]
Renders review/sets/shot_<id>.jpg (1920x1080). Geography: 03_Sets/LAYOUT.txt (road runs +Y away from the wall;
this set = the first forest kilometre, forest edge at y=-150, grassland beyond).
Scale: giant trees 50-62 m (Tripo root base + procedural trunk), young stands 16-24 m so the 30 m Hollow Beast
stands above them (Sc05 S5 "trees reach only partway up its body").
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import lib04 as L

A = L.args()
IDS = [a for a in A if a.isdigit()] or ["220", "310", "440", "450", "460"]

sc = L.reset()
L.render_settings(samples=int(os.environ.get("SAMPLES", 64)))
M = L.kit_materials()
set_col = L.collection("ROAD_SET"); L.use(set_col)
rnd = random.Random(4)

ROAD_W = 6.0
EDGE_Y = -150.0


def road_dist(x, y):
    return abs(x - L.road_curve(y).x)


def height(x, y):
    d = road_dist(x, y)
    h = L.fbm(x, y, 0.012, 4, 1) * 7.0 + L.fbm(x, y, 0.06, 2, 2) * 0.8
    road_h = L.fbm(0, y, 0.012, 3, 1) * 2.0
    k = min(1.0, max(0.0, (d - ROAD_W * 0.6) / 18.0))
    k = k * k * (3 - 2 * k)
    return road_h * (1 - k) + h * k - 0.15 * (1 - k)


# ---------------------------------------------------------------- terrain + road
ground = L.terrain("ground", 600, 300, height, M["ground"])
ground.data.materials.append(M["mud"])
# mud verge: faces near the road get the mud material
for p in ground.data.polygons:
    c = p.center
    if road_dist(c.x, c.y) < ROAD_W * 1.1 + L.fbm(c.x, c.y, 0.2, 2, 5) * 2.5:
        p.material_index = 1

# road ribbon (cracked imperial paving -> broken by mud/roots): strip mesh following road_curve
import bmesh
bm = bmesh.new(); rows = []
for i in range(0, 241):
    y = -260 + i * 2.5
    c = L.road_curve(y)
    row = []
    for j in range(7):
        x = c.x - ROAD_W / 2 + ROAD_W * j / 6
        z = height(x, y) + 0.06 + L.fbm(x, y, 0.8, 2, 9) * 0.05
        row.append(bm.verts.new((x, y, z)))
    rows.append(row)
for i in range(len(rows) - 1):
    for j in range(6):
        # drop cells randomly -> broken paving, mud shows through (more broken deeper into the forest)
        y = rows[i][j].co.y
        broken = 0.25 + 0.3 * min(1, max(0, (y + 150) / 300))
        if L.fbm(rows[i][j].co.x, y, 0.35, 2, 3) * 0.5 + 0.5 < broken: continue
        bm.faces.new((rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
road = L.mesh_obj("road_paving", bm, M["road"])
sol = road.modifiers.new("thick", "SOLIDIFY"); sol.thickness = 0.12; sol.offset = 1

# puddles in the broken road
for k in range(28):
    y = rnd.uniform(-240, 330); c = L.road_curve(y)
    x = c.x + rnd.uniform(-2.2, 2.2)
    o = L.blob(f"puddle{k}", (x, y, height(x, y) + 0.09), rnd.uniform(0.5, 1.4), M["water"], subdiv=2, amp=0.3,
               freq=1.5, seed=k, squash=(1.6, 1, 0.01))

M["colstone"] = L.tex_mat("colstone", "large_sandstone_blocks_01", scale=6.0, tint=(0.8, 0.82, 0.8), sat=0.35, val=0.9,
                          bump=0.6, moss=0.35, moss_color=L.PAL["moss"], hue_var=0.3)
# ---------------------------------------------------------------- vegetation prototypes
GT = [L.giant_tree_proto(f"GT{k}", M, height=rnd.uniform(52, 62), seed=k) for k in range(3)]
MT = [L.mid_tree_proto(f"MT{k}", M, height=rnd.uniform(18, 26), seed=10 + k) for k in range(4)]
FT = [L.mid_tree_proto(f"FT{k}", M, height=rnd.uniform(30, 40), seed=20 + k, far=True) for k in range(3)]
TRIPO_TREE = L.prop_proto("forest_tree.glb", height=24, grade=(0.55, 0.7, (0.75, 0.85, 0.8)))
FERN = [L.fern_proto(f"FERN{k}", M, size=rnd.uniform(0.9, 1.5), seed=30 + k) for k in range(3)]
BUSH = [L.bush_proto(f"BUSH{k}", M, size=rnd.uniform(1.2, 2.2), seed=40 + k) for k in range(3)]
BOULDER = L.prop_proto("mossy_boulder.glb", height=3.0, grade=(0.5, 0.75, (0.85, 0.9, 0.85)))
RUIN = L.prop_proto("ruin_arch_roots.glb", height=11.0, grade=(0.6, 0.9, (0.95, 0.95, 0.95)))

veg = L.collection("ROAD_VEG"); L.use(veg)
VEG_STATE = None


def in_forest(rnd, xr=280, yr=(-140, 300), clear=ROAD_W + 4):
    x = rnd.uniform(-xr, xr); y = rnd.uniform(*yr)
    if road_dist(x, y) < clear: return None
    return (x, y)


# giant trees: line the road (corridor of colossi) + scattered
gpts = L.scatter_points(60, lambda r: in_forest(r, 220, (-130, 300), ROAD_W + 9), seed=1, min_d=28)
for i, (x, y) in enumerate(gpts):
    L.instance(GT[i % 3], (x, y, height(x, y) - 0.5), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.85, 1.1))
mpts = L.scatter_points(420, lambda r: in_forest(r, 280, (-140, 300), ROAD_W + 5), seed=2, min_d=9)
for i, (x, y) in enumerate(mpts):
    p = MT[i % 4] if road_dist(x, y) < 70 or i % 5 else TRIPO_TREE
    L.instance(p, (x, y, height(x, y) - 0.2), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.8, 1.25),
               tilt=(rnd.uniform(-0.04, 0.04), rnd.uniform(-0.04, 0.04)))
fpts = L.scatter_points(260, lambda r: (lambda x, y: (x, y) if abs(x) > 150 or y > 250 else None)(r.uniform(-300, 300), r.uniform(-140, 300)), seed=3, min_d=14)
for i, (x, y) in enumerate(fpts):
    L.instance(FT[i % 3], (x, y, height(x, y)), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.9, 1.3))
def near_road(r, band=45, clear=ROAD_W * 0.7):
    y = r.uniform(-140, 300); x = L.road_curve(y).x + r.choice((-1, 1)) * r.uniform(clear, band) ** 1.0
    return (x, y)
for i, (x, y) in enumerate(L.scatter_points(9000, near_road, seed=9)):
    L.instance(FERN[i % 3], (x, y, height(x, y)), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.9, 2.0))
for i, (x, y) in enumerate(L.scatter_points(1500, lambda r: near_road(r, 50, ROAD_W + 4), seed=10)):
    L.instance(BUSH[i % 3], (x, y, height(x, y) - 0.4), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.5, 1.1))
for i, (x, y) in enumerate(L.scatter_points(4000, lambda r: in_forest(r, 200, (-140, 260), ROAD_W * 0.7), seed=4)):
    L.instance(FERN[i % 3], (x, y, height(x, y)), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.7, 1.4))
for i, (x, y) in enumerate(L.scatter_points(900, lambda r: in_forest(r, 200, (-140, 260), ROAD_W + 1), seed=5)):
    L.instance(BUSH[i % 3], (x, y, height(x, y) - 0.2), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.6, 1.3))
for i, (x, y) in enumerate(L.scatter_points(120, lambda r: in_forest(r, 160, (-140, 260), ROAD_W + 1), seed=6, min_d=6)):
    L.instance(BOULDER, (x, y, height(x, y) - 0.4), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.5, 1.8))

from mathutils import Euler as _E
SUN_ROT = (50, 0, 235)
SUN_DIR = Vector((0, 0, -1)); SUN_DIR.rotate(_E([math.radians(a) for a in SUN_ROT]))
SHAFT_TARGETS = []      # ground points that must receive a sun shaft (filled per shot below)
for y in (52,):
    c0 = L.road_curve(y); SHAFT_TARGETS.append((c0.x + 30, y + 13))
for y in (40, 30):
    c0 = L.road_curve(y); SHAFT_TARGETS.append((c0.x, y + 12))
def in_shaft_hole(x, y):
    for tx, ty in SHAFT_TARGETS:
        for zc in (40, 50, 60):
            k = zc / -SUN_DIR.z
            hx, hy = tx - SUN_DIR.x * k, ty - SUN_DIR.y * k
            if (x - hx) ** 2 + (y - hy) ** 2 < 14 ** 2: return True
    return False

# canopy ceiling (gaps over the road and random holes -> shafts)
L.canopy(M, (-260, 260), (-130, 300), z=(40, 60), count=1400, seed=51,
         gap_fn=lambda x, y, r: in_shaft_hole(x, y) or road_dist(x, y) < 10 + r.uniform(0, 8) or L.fbm(x, y, 0.02, 2, 12) > 0.15 or r.random() < 0.3)

# grassland beyond the forest edge (y < EDGE_Y): sparse low tufts
GRASS = L.bush_proto("GRASS", {"fern": L.foliage_mat("grass", (0.05, 0.06, 0.025), (0.16, 0.17, 0.07), 0.2, 3.0)}, size=0.6, seed=7, mat="fern")
for i, (x, y) in enumerate(L.scatter_points(2500, lambda r: (lambda x, y: (x, y) if road_dist(x, y) > ROAD_W else None)(r.uniform(-250, 250), r.uniform(-300, EDGE_Y + 10)), seed=8)):
    L.instance(GRASS, (x, y, height(x, y) - 0.1), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.6, 1.6))

# ---------------------------------------------------------------- ruins grown through by roots (Sc04 S2)
ruins = L.collection("ROAD_RUINS"); L.use(ruins)
for k, (y, side, rz) in enumerate([(20, 1, 1.9), (66, 1, 2.6), (55, -1, -1.2), (95, 1, 1.4), (140, -1, -1.7), (190, 1, 2.2), (240, -1, -1.4)]):
    c = L.road_curve(y); x = c.x + side * (30 if k == 1 else rnd.uniform(14, 22))
    L.instance(RUIN, (x, y, height(x, y) - 0.5), rot_z=rz, scale=rnd.uniform(0.9, 1.3))
# broken columns + fallen drums
for k in range(26):
    y = rnd.uniform(-60, 260); side = rnd.choice((-1, 1)); c = L.road_curve(y)
    x = c.x + side * rnd.uniform(8, 30); z = height(x, y)
    h = rnd.uniform(2, 9)
    if rnd.random() < 0.6:   # ancient column: stacked, slightly shifted drums on a square plinth
        L.box(f"plinth{k}", (x, y, z + 0.2), (2.4, 2.4, 1.2), M["rock"], rot=(0, 0, rnd.uniform(0, 1.5)), bevel=0.08)
        zz = z + 0.8; nd = max(1, int(h / 2.4)); tl = (rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05))
        for d in range(nd):
            L.cyl(f"col{k}_{d}", (x + d * tl[0] * 2.4 + rnd.uniform(-0.06, 0.06), y + d * tl[1] * 2.4, zz + 1.2), 0.82 - d * 0.015, 2.36,
                  M["colstone"], verts=28, rot=(tl[0], -tl[1], rnd.uniform(0, 6)))
            zz += 2.4
    else:
        L.cyl(f"drum{k}", (x, y, z + 0.5), 0.85, rnd.uniform(1.2, 2.5), M["rock"], verts=24,
              rot=(math.pi / 2, 0, rnd.uniform(0, 6.28)))
# roots crossing the road (exposed roots through cracked paving)
for k in range(22):
    y = rnd.uniform(-100, 300); c = L.road_curve(y)
    pts = []
    for j in range(7):
        t = j / 6; x = c.x - 9 + 18 * t
        yy = y + math.sin(t * 3 + k) * 1.5
        pts.append((x, yy, height(x, yy) + 0.05 + 0.25 * math.sin(t * math.pi)))
    L.tube(f"root{k}", pts, [0.35, 0.3, 0.25, 0.22, 0.2, 0.25, 0.3], M["bark"], segs=8, noise_amp=0.2, seed=k)

# ---------------------------------------------------------------- light
L.use(set_col)
L.world_sky("kloofendal_overcast_puresky.hdr", strength=1.3, sat=0.5, tint=(0.85, 0.95, 0.92), rot_z=40)
SUN = L.sun("sun", SUN_ROT, 6.0, (1.0, 0.86, 0.66), angle=1.0)
L.mist(14, 320)
VOL = os.environ.get("VOL", "1") == "1"
fog = None

# ---------------------------------------------------------------- story elements
story = L.collection("ROAD_STORY"); L.use(story)
WAGON = L.prop_proto("tribute_wagon.glb", length=7.5, grade=(0.8, 0.9, (1, 0.97, 0.95)))
S = L.shots()


def canvas_frame(cam, gap=0.5):
    """Dark canvas edges around a small opening, parented to the camera (Rowan's POV through the canvas)."""
    m = L.tex_mat("canvas", "brown_planks_05", scale=0.5, tint=(0.35, 0.3, 0.26), sat=0.4, val=0.5, bump=0.3, coords="uv")
    m = L.flat_mat("canvas_back", (0.2, 0.16, 0.11), rough=0.95, noise_var=0.5, noise_scale=4, emit=0.12,
                   emit_color=(0.5, 0.4, 0.28))
    parts = []
    for k, (x, y, sx, sy, rz) in enumerate([(-0.55, 0, 0.6, 1.2, 0.1), (0.55, 0.02, 0.6, 1.2, -0.08),
                                             (0, 0.42, 1.6, 0.4, 0.05), (0, -0.45, 1.6, 0.4, -0.04)]):
        o = L.blob(f"canvas{k}", (x * gap * 1.4, y * gap * 1.3, -0.35), 1.0, m, subdiv=4, amp=0.3, freq=3.0, seed=k,
                   squash=(sx * gap * 0.9, sy * gap * 0.9, 0.03))
        o.rotation_euler.z = rz; o.parent = cam
        parts.append(o)
    return parts


def lantern(name, loc, warm=(1.0, 0.55, 0.22), energy=25):
    m = L.flat_mat("lantern_glass", (1, 0.6, 0.25), emit=12, emit_color=warm)
    mf = L.flat_mat("lantern_iron", (0.03, 0.03, 0.03), rough=0.5, metal=0.8)
    L.cyl(name + "_glass", loc, 0.09, 0.22, m, verts=8)
    L.cyl(name + "_cap", (loc[0], loc[1], loc[2] + 0.14), 0.12, 0.05, mf, verts=8, r2=0.03)
    L.point(name + "_l", (loc[0], loc[1], loc[2]), energy, warm, radius=0.05)


SETUPS = {}


def shafts(target, size=(40, 40, 40), density=0.01, energy=60000, spread=14):
    """Sun shaft: spot key under the canopy aimed along SUN_DIR at `target` (x, y, z) + a local volume so the beam
    reads. Volume kept 15+ m from the lens (no fog wash, low noise)."""
    L.shaft_spot("shaft_key", target, SUN_DIR, energy=energy, spread=spread)
    if VOL:
        c = Vector(target) - SUN_DIR * 14
        L.volume_box("shafts", c, size, density=density, color=(0.9, 0.92, 1.0), aniso=0.75, soft=True)


def shot(fn):
    SETUPS[fn.__name__.split("_")[1]] = fn
    return fn


def gz(x, y): return height(x, y)


@shot
def s_220():
    # Rowan's POV from the moving carriage, side-on (+X) into the colossi and the root-split ruins; mist beyond.
    y = 52; c = L.road_curve(y)
    # (Rowan is inside the last wagon: only its canvas edges are in frame, so no wagon mesh around the lens)
    eye = (c.x + 0.6, y + 1.0, gz(c.x, y) + 2.3)
    tx, ty = c.x + 30, y + 13
    L.shaft_spot("shaft_key", (tx, ty, gz(tx, ty) + 2), SUN_DIR, energy=60000, spread=14)   # (volume dropped: grain at this range)
    cam = L.camera("220", eye, (c.x + 40, y + 14, gz(c.x, y) + 7))
    L.canvas_sheet(cam, opening=(0.72, 0.44), center=(0.03, 0.03), dist=0.5, color=(0.42, 0.34, 0.24))
    # relight: warm key on the ruin + giant base, cool rim, sky fill up
    ruin_p = Vector((c.x + 30, y + 14, gz(c.x + 30, y + 14) + 4))
    k = L.point("ruin_key", ruin_p + Vector((-10, -16, 14)), 2.5e5, (1.0, 0.82, 0.6), kind="SPOT", radius=1.0)
    k.data.spot_size = math.radians(30); k.rotation_euler = (ruin_p - k.location).to_track_quat("-Z", "Y").to_euler()
    r_ = L.point("ruin_rim", ruin_p + Vector((14, 18, 10)), 1.5e5, (0.6, 0.75, 1.0), kind="SPOT", radius=1.0)
    r_.data.spot_size = math.radians(35); r_.rotation_euler = (ruin_p - r_.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.view_settings.exposure = 0.85
    return cam


@shot
def s_310():
    # Monumental wide from inside the forest, 3 m up: the beast above a young stand, carrying the carriage.
    y = 120; c = L.road_curve(y)
    bx, by = c.x + 6, y + 10
    rig = L.beast((bx, by, gz(bx, by) - 0.3), rot_z=math.radians(100), eye_glow=0.35)
    for o in veg.objects:   # thin young stand: trees near the beast only reach partway up its body
        if (Vector(o.location[:2]) - Vector((bx, by))).length < 45 and o.name.startswith(("MT", "forest_tree")):
            o.scale = (o.scale[0] * 0.55,) * 3
        if (Vector(o.location[:2]) - Vector((bx, by))).length < 9 and not o.name.startswith(("FERN", "BUSH", "GRASS")):
            o.hide_render = True
    bpy.context.view_layer.update()
    h = rig.matrix_world @ rig.pose.bones["hand.L"].tail
    w = L.instance(WAGON, (h.x, h.y, h.z + 2.5), rot_z=math.radians(15), tilt=(0.1, -0.08))
    # warm specks far ahead (the settlement, through the trees)
    for k in range(14):
        lantern(f"far_light{k}", (c.x + rnd.uniform(-40, 40), 230 + rnd.uniform(0, 30), gz(c.x, 240) + rnd.uniform(2, 16)), energy=1500)
    cam = L.camera("310", (c.x - 32, y - 52, gz(c.x - 32, y - 52) + 3.0), (bx, by, gz(bx, by) + 15))
    return cam


@shot
def s_440():
    # MS tracking from the prisoner's front as he backs along the abandoned road into the forest.
    y = -95; c = L.road_curve(y)
    L.append_char("sec_teen_exile.blend", (c.x, y + 3.0, gz(c.x, y + 3)), rot_z=math.radians(-90))
    cam = L.camera("440", (c.x + 0.4, y - 1.5, gz(c.x, y) + 1.55), (c.x, y + 20, gz(c.x, y + 20) + 3.0))
    return cam


@shot
def s_450():
    # Ground POV of the prisoner: the beast's hand comes down; Rowan stands in the palm.
    y = 40; c = L.road_curve(y)
    bx, by = c.x + 2, y + 16
    rig = L.beast((bx, by, gz(bx, by) - 0.3), rot_z=math.radians(-90), eye_glow=0.3)
    bpy.context.view_layer.update()
    hb = rig.pose.bones.get("hand.R") or rig.pose.bones.get("hand.L")
    hp = rig.matrix_world @ hb.tail
    hit = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), (hp.x, hp.y, hp.z + 30), (0, 0, -1))
    top = hit[1] if hit[0] else hp
    L.append_char("rowan.blend", (top.x, top.y, top.z), rot_z=math.radians(-90))
    head = rig.matrix_world @ rig.pose.bones["head"].head
    k = L.point("face_key", head + Vector((10, -18, 4)), 1.2e5, (0.95, 0.88, 0.8), kind="SPOT", radius=1.5)
    k.data.spot_size = math.radians(16); k.rotation_euler = (head - k.location).to_track_quat("-Z", "Y").to_euler()
    r_ = L.point("rim", head + Vector((-10, 16, 12)), 3e5, (0.6, 0.75, 1.0), kind="SPOT", radius=1.5)
    r_.data.spot_size = math.radians(18); r_.rotation_euler = (head - r_.location).to_track_quat("-Z", "Y").to_euler()
    cam = L.camera("450", (top.x + 1.5, top.y - 15, gz(top.x, top.y - 15) + 0.4), (top.x, top.y, top.z + 9))
    return cam


@shot
def s_460():
    # MS at the prisoner's eye level, 65 mm: two scouts' lanterns wait between the trees behind.
    y = 30; c = L.road_curve(y)
    L.append_char("sec_teen_exile.blend", (c.x + 0.6, y, gz(c.x, y)), rot_z=math.radians(-90))
    for k, (dx, dy) in enumerate([(-9, 22), (-6.5, 24)]):
        L.append_char("sec_scout.blend", (c.x + dx, y + dy, gz(c.x + dx, y + dy)), rot_z=math.radians(-60))
        lantern(f"scout_lantern{k}", (c.x + dx + 0.35, y + dy - 0.3, gz(c.x + dx, y + dy) + 1.05))
    cam = L.camera("460", (c.x + 1.9, y - 3.0, gz(c.x, y) + 1.5), (c.x - 2.5, y + 12, gz(c.x, y) + 1.25), fstop=2.8, focus=3.3)
    return cam


if not os.environ.get("NOCOMP"): L.comp(fog_color=(0.40, 0.48, 0.47), fog=0.55, bloom=0.4, vignette=0.3, lift=(1.0, 1.0, 1.0), gain=(1.03, 1.0, 0.97))

if "--save" in A:
    L.save("forest_road.blend")

# one shot at a time: story objects added by a setup are removed before the next shot
base_objs = set(bpy.data.objects)
base_cols = set(bpy.data.collections)
veg_state = {o.name: (tuple(o.scale), o.hide_render) for o in veg.objects}
for sid in IDS:
    cam = SETUPS[sid]()
    L.render_cam(cam)
    for o in veg.objects:
        o.scale, o.hide_render = veg_state[o.name]
    bpy.context.scene.view_settings.exposure = 0.35
    for o in list(bpy.data.objects):
        if o not in base_objs: bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections):
        if c not in base_cols: bpy.data.collections.remove(c)
