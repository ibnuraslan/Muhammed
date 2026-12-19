"""Render v1 vs v2 comparison panels of the raw Tripo GLBs (reuses review_characters helpers' approach).
Run from the repo root:  python3 FILM_003_THE_SHADOW_MARKET/tools/review_v1_v2.py
Writes panels to review/panels_v2/ ; assemble with tools/assemble_v1_vs_v2.py.
Face close-up is framed on the eyes: frontmost head vertices in the 80-95% height band."""
import os, math, json
import bpy
from mathutils import Vector

FILM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(FILM, "02_Characters", "raw")
PAN = os.path.join(FILM, "review", "panels_v2")
os.makedirs(PAN, exist_ok=True)
NAMES = ["elias", "mara", "merchant", "officer"]
TARGET = dict(elias=1.20, mara=1.65, merchant=2.00, officer=1.80)
H = 480


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_y = H
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.35, 0.35, 0.35, 1); bg.inputs[1].default_value = 0.6
    sc.view_settings.view_transform = "Standard"


def load(fn):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(RAW, fn + ".glb"))
    objs = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in objs if o.type == "MESH"]
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return objs, meshes, lo, hi


def lights():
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
    sc.camera = o; sc.render.resolution_x = int(H * aspect)
    return o


def shoot(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def eye_point(meshes, lo, hi):
    """Front camera sits at +X. Take verts in the 80-95% height band, keep the frontmost 3%
    (nose/brow), and aim slightly above their median height -> eye line."""
    h = hi.z - lo.z; vs = []
    for o in meshes:
        M = o.matrix_world
        for v in o.data.vertices:
            p = M @ v.co
            if lo.z + 0.80 * h <= p.z <= lo.z + 0.95 * h:
                vs.append(p)
    if not vs:
        return Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z + 0.88 * h))
    xmax = max(p.x for p in vs); xmin = min(p.x for p in vs)
    front = [p for p in vs if p.x >= xmax - 0.06 * (xmax - xmin)]
    zs = sorted(p.z for p in front); ys = sorted(p.y for p in front)
    z = zs[len(zs) // 2] + 0.02 * h
    return Vector(((lo.x + hi.x) / 2, ys[len(ys) // 2], min(z, lo.z + 0.93 * h)))


# Per-model eye-line nudge (fraction of height) where the frontmost head verts are a hair fringe,
# checked visually against the first render.
EYE_NUDGE = {"elias_v1": -0.09, "elias_v2": -0.06, "mara_v2": -0.025}
FACE_ONLY = bool(os.environ.get("FACE_ONLY"))
info = json.load(open(os.path.join(PAN, "dims.json"))) if FACE_ONLY else {}
for n in NAMES:
    for ver, fn in [("v1", n), ("v2", n + "_v2")]:
        reset(); objs, meshes, lo, hi = load(fn)
        h = hi.z - lo.z; c = (lo + hi) / 2
        lights()
        views = [("front", 90), ("34", 55)] if ver == "v2" else [("front", 90)]
        for view, az in ([] if FACE_ONLY else views):
            o = cam(c, 10, az, h * 1.08, 0.75); shoot(os.path.join(PAN, f"{n}_{ver}_{view}.png"))
            bpy.data.objects.remove(o)
        e = eye_point(meshes, lo, hi); e.z += EYE_NUDGE.get(f"{n}_{ver}", 0.0) * h
        cam(e, 10, 75, h * 0.22, 1.0); shoot(os.path.join(PAN, f"{n}_{ver}_face.png"))
        info[f"{n}_{ver}"] = dict(height=round(h, 3), width=round(hi.x - lo.x, 3), depth=round(hi.y - lo.y, 3),
                                  eye_z_frac=round((e.z - lo.z) / h, 3),
                                  verts=sum(len(m.data.vertices) for m in meshes))

if FACE_ONLY:
    json.dump(info, open(os.path.join(PAN, "dims.json"), "w"), indent=1); raise SystemExit
reset(); y = 0.0
for n in NAMES:
    objs, meshes, lo, hi = load(n + "_v2")
    k = TARGET[n] / (hi.z - lo.z)
    roots = [o for o in objs if o.parent is None]
    for r in roots: r.scale *= k; r.location = r.location * k
    bpy.context.view_layer.update()
    off = Vector((-(lo.x + hi.x) / 2 * k, y - lo.y * k, -lo.z * k))
    for r in roots: r.location += off
    y += (hi.y - lo.y) * k + 0.15
top = max(TARGET.values()); lights()
cam(Vector((0, y / 2, top / 2)), 10, 90, max(top * 1.1 * 3.0, y * 1.05), 3.0)
shoot(os.path.join(PAN, "lineup_v2.png"))
info["lineup_target_heights"] = TARGET
json.dump(info, open(os.path.join(PAN, "dims.json"), "w"), indent=1); print(json.dumps(info))
