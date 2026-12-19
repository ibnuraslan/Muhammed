"""Render a review sheet of the raw Tripo GLBs (textures as-is, EEVEE, grey bg, 3-point light).
Run from the repo root:  python3 FILM_003_THE_SHADOW_MARKET/tools/review_characters.py
Writes FILM_003_THE_SHADOW_MARKET/review/characters_v1.png (+ panels in review/panels/)."""
import os, math, json
import bpy
from mathutils import Vector

FILM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(FILM, "02_Characters", "raw")
OUT = os.path.join(FILM, "review")
PAN = os.path.join(OUT, "panels")
os.makedirs(PAN, exist_ok=True)
NAMES = ["elias", "mara", "merchant", "officer"]
H = 480


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_y = H
    sc.render.film_transparent = False
    w = bpy.data.worlds.new("w"); sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.35, 0.35, 0.35, 1); bg.inputs[1].default_value = 0.6
    sc.view_settings.view_transform = "Standard"
    return sc


def load(name):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(RAW, name + ".glb"))
    objs = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in objs if o.type == "MESH"]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return objs, lo, hi


def lights(center, size):
    for nm, d, e in [("key", (-1, -1.2, 1.0), 4.0), ("fill", (1.3, -1, 0.4), 1.5), ("rim", (0.3, 1.5, 1.2), 3.0)]:
        L = bpy.data.lights.new(nm, "SUN"); L.energy = e
        o = bpy.data.objects.new(nm, L); bpy.context.scene.collection.objects.link(o)
        o.rotation_euler = (Vector(d).normalized() * -1).to_track_quat("-Z", "Y").to_euler()


def cam(target, dist, azim_deg, ortho_scale, aspect):
    sc = bpy.context.scene
    c = bpy.data.cameras.new("cam"); c.type = "ORTHO"; c.ortho_scale = ortho_scale
    o = bpy.data.objects.new("cam", c); sc.collection.objects.link(o)
    a = math.radians(azim_deg)
    o.location = target + Vector((math.sin(a) * dist, -math.cos(a) * dist, 0))
    o.rotation_euler = (target - o.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = o
    sc.render.resolution_x = int(H * aspect)
    return o


def shoot(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


info = json.load(open(os.path.join(PAN, "dims.json"))) if os.environ.get("LINEUP_ONLY") else {}
for n in ([] if os.environ.get("LINEUP_ONLY") else NAMES):
    reset()
    objs, lo, hi = load(n)
    h = hi.z - lo.z; c = (lo + hi) / 2
    info[n] = dict(height=round(h, 3), width=round(hi.x - lo.x, 3), depth=round(hi.y - lo.y, 3))
    lights(c, h)
    for view, az in [("front", 90), ("34", 55), ("side", 0)]:
        o = cam(c, 10, az, h * 1.08, 0.75); shoot(os.path.join(PAN, f"{n}_{view}.png"))
        bpy.data.objects.remove(o)
    head = Vector((c.x, c.y, hi.z - h * 0.11))
    cam(head, 10, 75, h * 0.2, 1.0); shoot(os.path.join(PAN, f"{n}_face.png"))

# line-up at native import scale
reset()
# Tripo normalises every model to 1.0 m, so the line-up is scaled to the brief's target heights
TARGET = dict(elias=1.25, mara=1.65, merchant=2.00, officer=1.80)
y = 0.0; top = 0.0
for n in NAMES:
    objs, lo, hi = load(n)
    k = TARGET[n] / (hi.z - lo.z)
    roots = [o for o in objs if o.parent is None]
    for r in roots:
        r.scale *= k; r.location = r.location * k
    bpy.context.view_layer.update()
    off = Vector((-(lo.x + hi.x) / 2 * k, y - lo.y * k, -lo.z * k))
    for r in roots: r.location += off
    y += (hi.y - lo.y) * k + 0.05; top = max(top, TARGET[n])
info["lineup_target_heights"] = TARGET
lights(Vector((0, y / 2, top / 2)), top)
cam(Vector((0, y / 2, top / 2)), 10, 90, max(top * 1.1 * 3.0, y * 1.05), 3.0)  # ortho_scale spans the wider (x) axis
shoot(os.path.join(PAN, "lineup.png"))
json.dump(info, open(os.path.join(PAN, "dims.json"), "w"), indent=1)
print(json.dumps(info))
