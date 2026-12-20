"""FILM_004 set: OLD MONUMENT CLEARING - the tribute drop (shots 230-300, Sc04 S3-S6, Sc05 S1-S4).
    ./run.sh build_monument.py [ids...] [--save]          (from 03_Sets/)
Clearing ~64 m across (design brief: a 30 m figure must reach a wagon), ringed by 50-62 m giants so the
crouched 23 m Hollow Beast is framed by trees that still overtop it. The forest road enters from -Y.
Monument: Tripo hero (carved monolith, hand-cupping-flame emblem, root-consumed side) scaled to 21 m, on an old
broken plaza with fallen pillars; previous offering crates rot around it.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Euler
import lib04 as L

A = L.args()
IDS = [a for a in A if a.isdigit()] or ["230", "240", "250", "260", "270", "280", "290", "300"]
VOL = os.environ.get("VOL", "1") == "1"

sc = L.reset()
L.render_settings(samples=int(os.environ.get("SAMPLES", 64)))
M = L.kit_materials()
M["colstone"] = L.tex_mat("colstone", "large_sandstone_blocks_01", scale=6.0, tint=(0.8, 0.82, 0.8), sat=0.35, val=0.9,
                          bump=0.6, moss=0.35, moss_color=L.PAL["moss"], hue_var=0.3)
M["plaza"] = L.tex_mat("plaza", "cobblestone_floor_04", scale=3.0, tint=(0.85, 0.85, 0.82), sat=0.4, val=0.85,
                       bump=0.8, moss=0.3, moss_color=L.PAL["moss"], hue_var=0.35)
set_col = L.collection("MON_SET"); L.use(set_col)
rnd = random.Random(7)
R_CLEAR = 32.0


def road_x(y):
    return math.sin(y * 0.02) * 3.0


def height(x, y):
    r = math.hypot(x, y)
    h = L.fbm(x, y, 0.015, 4, 3) * 5.0 + L.fbm(x, y, 0.08, 2, 4) * 0.5
    k = min(1, max(0, (r - R_CLEAR * 0.7) / 25))
    flat = L.fbm(x, y, 0.05, 2, 6) * 0.4
    hh = flat * (1 - k) + h * k
    if y < 0:  # road cut
        d = abs(x - road_x(y)); kr = min(1, max(0, (d - 3) / 12))
        hh = hh * kr + flat * (1 - kr)
    return hh


ground = L.terrain("ground", 420, 280, height, M["ground"])
ground.data.materials.append(M["mud"])
for p in ground.data.polygons:
    c = p.center
    if (c.y < -8 and abs(c.x - road_x(c.y)) < 4 + L.fbm(c.x, c.y, 0.2, 2, 5) * 2) or math.hypot(c.x, c.y) < 9:
        p.material_index = 1

# broken plaza around the monument: scattered paving slabs, tilted, many missing
for k in range(260):
    a = rnd.uniform(0, 6.28); r = math.sqrt(rnd.uniform(0, 1)) * 20
    x, y = math.cos(a) * r, math.sin(a) * r
    if L.fbm(x, y, 0.15, 2, 8) < -0.15: continue
    s = rnd.uniform(1.0, 1.8)
    L.box(f"slab{k}", (x, y, height(x, y) + 0.05), (s, s * rnd.uniform(0.7, 1.1), 0.25), M["plaza"],
          rot=(rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), a), bevel=0.05)

MON = L.prop_proto("monument.glb", height=28.0, grade=(0.55, 0.95, (0.95, 0.96, 0.95)))
L.instance(MON, (0, 4, height(0, 4) - 0.4), rot_z=math.radians(-8), name="MONUMENT")
# ruined pillars ring (old precinct) + fallen drums
for k in range(10):
    a = math.radians(-60 + k * 33 + rnd.uniform(-6, 6)); r = 19 + rnd.uniform(-1.5, 1.5)
    x, y = math.cos(a) * r, math.sin(a) * r + 4
    if abs(x - road_x(y)) < 6 and y < 0: continue
    h = rnd.choice((2.4, 4.8, 7.2, 9.6, 12.0))
    z = height(x, y)
    L.box(f"plinth{k}", (x, y, z + 0.3), (2.6, 2.6, 1.2), M["colstone"], rot=(0, 0, a), bevel=0.08)
    zz = z + 0.9; tl = (rnd.uniform(-0.04, 0.04), rnd.uniform(-0.04, 0.04))
    for d in range(int(h / 2.4)):
        L.cyl(f"col{k}_{d}", (x + d * tl[0] * 2.4, y + d * tl[1] * 2.4, zz + 1.2), 0.9, 2.36, M["colstone"], verts=28,
              rot=(tl[0], -tl[1], rnd.uniform(0, 6)))
        zz += 2.4
    if h < 7:
        for d in range(2):
            a2 = a + rnd.uniform(-0.8, 0.8)
            L.cyl(f"fallen{k}_{d}", (x + math.cos(a2) * (3 + d * 2.5), y + math.sin(a2) * (3 + d * 2.5), height(x, y) + 0.8), 0.9, 2.36,
                  M["colstone"], verts=28, rot=(math.pi / 2, 0, a2 + math.pi / 2 + rnd.uniform(-0.2, 0.2)))

# old offering crates (previous tributes) rotting near the monument
CRATES = L.prop_proto("offering_crates.glb", height=2.2, grade=(0.6, 0.8, (0.9, 0.88, 0.85)))
for k, (x, y, rz) in enumerate([(-7, -2, 0.4), (6, -3, 2.0), (9, 9, 3.1), (-10, 8, 4.4), (-3, -8, 1.2)]):
    L.instance(CRATES, (x, y, height(x, y) - 0.1), rot_z=rz, scale=rnd.uniform(0.8, 1.15))

# ---------------------------------------------------------------- forest ring
veg = L.collection("MON_VEG"); L.use(veg)
GT = [L.giant_tree_proto(f"GT{k}", M, height=rnd.uniform(52, 62), seed=k) for k in range(3)]
MT = [L.mid_tree_proto(f"MT{k}", M, height=rnd.uniform(20, 28), seed=10 + k) for k in range(4)]
FT = [L.mid_tree_proto(f"FT{k}", M, height=rnd.uniform(30, 40), seed=20 + k, far=True) for k in range(3)]
FERN = [L.fern_proto(f"FERN{k}", M, size=rnd.uniform(0.9, 1.5), seed=30 + k) for k in range(3)]
BUSH = [L.bush_proto(f"BUSH{k}", M, size=rnd.uniform(1.2, 2.2), seed=40 + k) for k in range(3)]
BOULDER = L.prop_proto("mossy_boulder.glb", height=3.0, grade=(0.5, 0.75, (0.85, 0.9, 0.85)))
RUIN = L.prop_proto("ruin_arch_roots.glb", height=11.0, grade=(0.6, 0.9, (0.95, 0.95, 0.95)))


BEAST_GAP = (21.0, -27.0, 17.0)   # trees thin where the beast steps out of the forest


def outside(r0, rnd, xr=200):
    x = rnd.uniform(-xr, xr); y = rnd.uniform(-xr, xr)
    if math.hypot(x, y) < r0: return None
    if math.hypot(x - BEAST_GAP[0], y - BEAST_GAP[1]) < BEAST_GAP[2] and r0 > 10: return None
    if y < -R_CLEAR * 0.5 and abs(x - road_x(y)) < 7: return None
    return (x, y)


for i, (x, y) in enumerate(L.scatter_points(70, lambda r: outside(R_CLEAR + 4, r, 160), seed=1, min_d=24)):
    L.instance(GT[i % 3], (x, y, height(x, y) - 0.5), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.9, 1.12))
for i, (x, y) in enumerate(L.scatter_points(380, lambda r: outside(R_CLEAR + 2, r, 200), seed=2, min_d=8)):
    L.instance(MT[i % 4], (x, y, height(x, y) - 0.2), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.8, 1.2),
               tilt=(rnd.uniform(-0.04, 0.04), rnd.uniform(-0.04, 0.04)))
for i, (x, y) in enumerate(L.scatter_points(200, lambda r: outside(110, r, 210), seed=3, min_d=14)):
    L.instance(FT[i % 3], (x, y, height(x, y)), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.9, 1.3))
for i, (x, y) in enumerate(L.scatter_points(7000, lambda r: outside(14, r, 110), seed=4)):
    L.instance(FERN[i % 3], (x, y, height(x, y)), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.8, 1.8) * (0.6 if math.hypot(x, y) < R_CLEAR else 1))
for i, (x, y) in enumerate(L.scatter_points(1200, lambda r: outside(R_CLEAR - 4, r, 120), seed=5)):
    L.instance(BUSH[i % 3], (x, y, height(x, y) - 0.3), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.6, 1.4))
for i, (x, y) in enumerate(L.scatter_points(40, lambda r: outside(16, r, 90), seed=6, min_d=8)):
    L.instance(BOULDER, (x, y, height(x, y) - 0.4), rot_z=rnd.uniform(0, 6.28), scale=rnd.uniform(0.6, 1.8))
for k, (a, r) in enumerate([(2.2, 40), (0.6, 44), (3.9, 42)]):
    x, y = math.cos(a) * r, math.sin(a) * r
    L.instance(RUIN, (x, y, height(x, y) - 0.5), rot_z=a + math.pi, scale=1.3)
L.canopy(M, (-200, 200), (-200, 200), z=(42, 62), count=1300, seed=51,
         gap_fn=lambda x, y, r: math.hypot(x, y) < R_CLEAR + 10 + r.uniform(0, 10) or r.random() < 0.3)

# ---------------------------------------------------------------- light
L.use(set_col)
SUN_ROT = (48, 0, 215)
SUN_DIR = Vector((0, 0, -1)); SUN_DIR.rotate(Euler([math.radians(a) for a in SUN_ROT]))
L.world_sky("kloofendal_overcast_puresky.hdr", strength=1.4, sat=0.5, tint=(0.88, 0.95, 0.93), rot_z=40)
SUN = L.sun("sun", SUN_ROT, 6.0, (1.0, 0.88, 0.7), angle=1.2)
L.mist(20, 300)

# ---------------------------------------------------------------- story elements
story = L.collection("MON_STORY"); L.use(story)
WAGON = L.prop_proto("tribute_wagon.glb", length=7.5, grade=(0.8, 0.9, (1, 0.97, 0.95)))
# the convoy: three carriages stopped on the road at the clearing edge (Rowan's = the last, southernmost)
CONVOY = [(road_x(-14), -14, 92), (road_x(-24), -24, 90), (road_x(-34), -34, 88)]
BARREL_M = L.tex_mat("barrel_wood", "dark_wooden_planks", scale=0.6, tint=(0.8, 0.68, 0.55), sat=0.7, val=1.0, bump=0.5)


def convoy(skip_last=False):
    for k, (x, y, rz) in enumerate(CONVOY):
        if skip_last and k == 2: continue
        L.instance(WAGON, (x, y, height(x, y)), rot_z=math.radians(rz), name=f"wagon{k}")


def water_mat():
    m = L.flat_mat("barrel_water", (0.01, 0.012, 0.012), rough=0.02)
    if "rings" not in m:
        N = m.node_tree.nodes; Lk = m.node_tree.links
        tc = N.new("ShaderNodeTexCoord"); w = N.new("ShaderNodeTexWave"); w.wave_type = "RINGS"
        w.inputs["Scale"].default_value = 9.0; w.inputs["Distortion"].default_value = 0.8
        Lk.new(tc.outputs["Object"], w.inputs[0])
        b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.6
        Lk.new(w.outputs[0], b.inputs["Height"]); Lk.new(b.outputs[0], N["Principled BSDF"].inputs["Normal"])
        m["rings"] = 1
    return m


def barrel(name, loc, r=0.38, h=0.9, water=False):
    if not water:
        L.cyl(name, (loc[0], loc[1], loc[2] + h / 2), r, h, BARREL_M, verts=24)
    else:   # open-topped: staved wall (no lid) + bottom
        import bmesh
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=32, radius1=r * 0.92, radius2=r, depth=h)
        o = L.mesh_obj(name, bm, BARREL_M); o.location = (loc[0], loc[1], loc[2] + h / 2)
        sol = o.modifiers.new("wall", "SOLIDIFY"); sol.thickness = 0.035
        L.cyl(name + "_bottom", (loc[0], loc[1], loc[2] + 0.03), r * 0.92, 0.06, BARREL_M, verts=32)
        for k in range(3):
            L.cyl(name + f"_hoop{k}", (loc[0], loc[1], loc[2] + 0.12 + k * 0.33), r * (0.94 + 0.03 * k) + 0.02, 0.05,
                  L.flat_mat("hoop_iron", (0.05, 0.045, 0.04), rough=0.5, metal=0.7), verts=32)
    if water:
        L.cyl(name + "_water", (loc[0], loc[1], loc[2] + h - 0.06), r * 0.93, 0.02, water_mat(), verts=48)


def shaft(target, energy=60000, spread=14, density=0.018, size=(30, 30, 46)):
    L.shaft_spot("shaft_key", target, SUN_DIR, energy=energy, spread=spread)
    if VOL:
        L.volume_box("shafts", Vector(target) - SUN_DIR * 14, size, density=density, color=(0.9, 0.92, 1.0), aniso=0.75, soft=True)


def place_beast(loc, rot_z, eye_glow=0.3, pose=None):
    rig = L.beast(loc, rot_z, eye_glow, pose)
    bpy.context.view_layer.update()
    return rig


def bone_world(rig, bone, tail=True):
    b = rig.pose.bones[bone]
    return rig.matrix_world @ (b.tail if tail else b.head)


def surface_below(p, up=30):
    hit = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), (p.x, p.y, p.z + up), (0, 0, -1))
    return hit[1] if hit[0] else p


BEAST_P = (21.0, -27.0)      # the beast steps out of the east forest beside Rowan's (last) carriage, facing -X
BEAST_RZ = math.radians(180)


def beast_here(eye_glow=0.3):
    return place_beast((BEAST_P[0], BEAST_P[1], height(*BEAST_P) - 0.3), BEAST_RZ, eye_glow)


def key_spot(name, target, offset, energy=3e5, size=18, color=(0.95, 0.88, 0.8)):
    k = L.point(name, Vector(target) + Vector(offset), energy, color, kind="SPOT", radius=1.5)
    k.data.spot_size = math.radians(size); k.rotation_euler = (Vector(target) - k.location).to_track_quat("-Z", "Y").to_euler()
    return k


SETUPS = {}


def shot(fn):
    SETUPS[fn.__name__.split("_")[1]] = fn
    return fn


@shot
def s_230():
    # Wide low from behind the convoy: the root-eaten monument centre frame, old crates, workers unloading.
    convoy()
    for k, (x, y) in enumerate([(-2.5, -6), (2.5, -8), (4.5, -3)]):
        barrel(f"b{k}", (x, y, height(x, y)))
    L.append_char("sec_convoy_supervisor.blend", (3.5, -10, height(3.5, -10)), rot_z=math.radians(150))
    L.append_char("sec_scout.blend", (-2.0, -9.0, height(-2, -9)), rot_z=math.radians(80))  # stand-in worker
    L.shaft_spot("shaft_key", (-1, 2, 2), SUN_DIR, energy=40000, spread=16)
    x, y = road_x(-48) - 4.2, -48
    return L.camera("230", (x, y, height(x, y) + 3.4), (1.5, 4, 9.0))


@shot
def s_240():
    # CU of the old brown mare, rack to the far trees (render = end of rack: trees sharp, mare soft).
    convoy()
    x, y = road_x(-14) + 3.4, -17.5
    before = set(bpy.data.objects)
    root, cols = L.append_char("horse_mare.blend", (x, y, height(x, y)), rot_z=math.radians(90))
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in bpy.data.objects if o not in before and o.type == "MESH" for c in o.bound_box]
    print("HORSE", len(pts), [o.name for o in bpy.data.objects if o not in before])
    ymax = max(p.y for p in pts); zmax = max(p.z for p in pts)
    print("HORSEBB", min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts), ymax, min(p.z for p in pts), zmax)
    head = Vector((x, ymax - 0.35, zmax - 0.35))
    cp = head + Vector((5.0, 2.6, 0.15))
    L.shaft_spot("shaft_key", (x - 6, y - 25, height(x, y - 25)), SUN_DIR, energy=60000, spread=16)
    print("HORSECAM", cp, head)
    return L.camera("240", cp, head + Vector((-0.5, -0.9, 0.05)), fstop=2.0, focus=(head - cp).length)


@shot
def s_250():
    # Waist-height handheld among the abandoned wagons: barrel rolling to a tree, the road out.
    convoy()
    for k, (x, y) in enumerate([(-2.0, -18), (1.5, -21)]):
        barrel(f"b{k}", (x, y, height(x, y)))
    o = L.cyl("rolling_barrel", (4.5, -30, height(4.5, -30) + 0.38), 0.38, 0.9, BARREL_M, verts=24, rot=(math.pi / 2, 0, 0.5))
    # moody key: warm sun shaft raking across the wagon wheel + road; cool rim from the open road behind
    L.shaft_spot("shaft_key", (0.5, -20, height(0.5, -20)), SUN_DIR, energy=1.2e5, spread=22)
    key_spot("rim", (road_x(-20), -20, 1.5), (-6, -18, 5), energy=1.5e4, size=40, color=(0.62, 0.75, 1.0))
    key_spot("fill", (1.5, -16, 1.0), (6, 6, 3), energy=2500, size=60, color=(0.8, 0.85, 0.95))
    bpy.context.scene.view_settings.exposure = 0.75
    return L.camera("250", (2.6, -8, height(2.6, -8) + 1.0), (road_x(-60), -60, 2.5), roll=4)


@shot
def s_260():
    # ECU across the water of an open barrel; the clearing beyond falls into the beast's shadow; one eye lit.
    convoy()
    x, y = road_x(-34) + 3.4, -29.0
    barrel("water_barrel", (x, y, height(x, y)), water=True)
    rig = beast_here(eye_glow=1.0)
    sun = bpy.data.objects["sun"]; sun.data.energy = 2.5          # shadow swallows the light (sun still rims the far trees)
    z = height(x, y) + 0.9
    head = bone_world(rig, "head", tail=False)
    wz = z - 0.05
    # moody key: low warm light on the rim + water (reflected), cool rim on the staves; the eye's glow reflects in the water
    key_spot("rim_key", (x, y, wz), (-1.4, -0.6, 1.1), energy=180, size=45, color=(1.0, 0.75, 0.5))
    key_spot("cool_rim", (x, y, wz - 0.2), (1.2, 1.0, 0.4), energy=120, size=50, color=(0.6, 0.72, 1.0))
    bpy.context.scene.view_settings.exposure = 1.0
    cp = Vector((x - 0.15, y - 0.95, wz + 0.62)); tg = Vector((x, y + 0.05, wz))
    return L.camera("260", cp, tg, fstop=8, focus=(tg - cp).length)


@shot
def s_270():
    # Rowan's POV from inside the lifted wagon: the eye through the canvas gap.
    rig = beast_here(eye_glow=0.3)
    eye = bpy.data.objects.get("beast_eye.R") or bpy.data.objects.get("beast_eye.L")
    bpy.context.view_layer.update()
    e = eye.matrix_world.translation
    cam_p = e + Vector((-11.0, -1.2, -0.8))
    key_spot("eye_key", e, (-12, -10, 6), energy=2500, size=14, color=(0.75, 0.82, 0.95))
    cam = L.camera("270", cam_p, e + Vector((0, 0.9, -0.2)), fstop=2.8, focus=11.0)
    L.canvas_sheet(cam, opening=(0.34, 0.14), center=(0.0, 0.0), dist=0.6, color=(0.34, 0.28, 0.19))
    return cam


@shot
def s_280():
    # Wide from above the carriage: the carriage held aloft, tilting; the forest floor far below.
    rig = beast_here(eye_glow=0.4)
    h = bone_world(rig, "hand.R")
    w = L.instance(WAGON, (h.x - 4.5, h.y, h.z + 5.5), rot_z=math.radians(95), tilt=(0.2, -0.15), name="held_wagon")
    convoy(skip_last=True)
    key_spot("wagon_key", (h.x - 4.5, h.y, h.z + 5), (-10, -14, 16), energy=5e4, size=24)
    head = bone_world(rig, "head", tail=False)
    key_spot("face_key", head, (-14, -12, 8), energy=3e5, size=18)
    key_spot("rim", head, (10, 12, 12), energy=2.5e5, size=24, color=(0.6, 0.75, 1.0))
    bpy.context.scene.view_settings.exposure = 0.7
    return L.camera("280", (h.x - 13, h.y - 9, h.z + 14), (h.x - 4, h.y, h.z + 2))


@shot
def s_290():
    # Low wide from the palm, 24 mm: first full reveal of face + upper body, broken shackle chains; canopy beyond.
    rig = beast_here(eye_glow=0.45)
    h = bone_world(rig, "hand.R")
    top = surface_below(h)
    L.append_char("rowan.blend", (top.x, top.y, top.z), rot_z=math.radians(0))
    head = bone_world(rig, "head", tail=False)
    key_spot("face_key", head, (-14, -10, 6), energy=2.5e5, size=18)
    key_spot("rim", head, (8, 14, 14), energy=4e5, size=20, color=(0.6, 0.75, 1.0))
    key_spot("body_fill", head - Vector((0, 0, 8)), (-16, -4, -2), energy=6e4, size=40, color=(0.8, 0.82, 0.95))
    key_spot("palm_key", top, (-4, -5, 6), energy=3000, size=30)
    return L.camera("290", (top.x - 2.2, top.y - 0.8, top.z + 0.45), head + Vector((0, 0, 1)))


@shot
def s_300():
    # Side-profile medium-wide: the hand returning Rowan to the carriage; bandaged claw; carriage on the ground.
    rig = beast_here(eye_glow=0.3)
    h = bone_world(rig, "hand.R")
    x, y, rz = CONVOY[2]
    L.instance(WAGON, (x, y, height(x, y)), rot_z=math.radians(rz), name="rowan_wagon")
    convoy(skip_last=True)
    head = bone_world(rig, "head", tail=False)
    key_spot("face_key", head, (-14, -16, 6), energy=3e5, size=20)
    return L.camera("300", ((h.x + x) / 2 + 3, h.y - 36, height(x, y) + 5), ((h.x + x) / 2 + 2, h.y, height(x, y) + 7))


if not os.environ.get("NOCOMP"):
    L.comp(fog_color=(0.40, 0.48, 0.47), fog=0.5, bloom=0.4, vignette=0.3, lift=(1.0, 1.0, 1.0), gain=(1.03, 1.0, 0.96))
if "--save" in A:
    L.save("monument.blend")

base_objs = set(bpy.data.objects); base_cols = set(bpy.data.collections)
sun_e = bpy.data.objects["sun"].data.energy
for sid in IDS:
    cam = SETUPS[sid]()
    L.render_cam(cam)
    bpy.data.objects["sun"].data.energy = sun_e
    bpy.context.scene.view_settings.exposure = 0.35
    for o in list(bpy.data.objects):
        if o not in base_objs: bpy.data.objects.remove(o, do_unlink=True)
    for c in list(bpy.data.collections):
        if c not in base_cols: bpy.data.collections.remove(c)
