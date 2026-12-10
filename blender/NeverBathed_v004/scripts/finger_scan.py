"""FINGER SCAN: every fingertip near a surface must sit 0-3 mm above it, never inside.

blender -b film.blend --python finger_scan.py -- out.json [step=1] [f0] [f1]

For every visible character and frame:
- fingertip points = the body vertices of the distal finger bones (finger1-3 .. finger5-3, L and R), taken from the
  deformed body cage (mask and subdivision off, so indices are stable; the subdivided render surface sits up to
  ~1 mm inside the cage at a tip, so the cage distance is the conservative one for "never inside");
- surfaces = every other visible mesh within 25 cm of the hand: set, props, other characters' bodies and garments,
  and the character's OWN garments (hands on thighs, knees, chest). Water, smoke, flames and flies are not surfaces.
- signed distance to the nearest surface point (sign from the surface normal). Per finger the minimum is kept.
Classes per finger and frame:
  INSIDE  d < 0           (fail)
  CONTACT 0 <= d <= 3 mm  (pass)
  HOVER   3 < d <= 8 mm   (a near-touch: listed for the close-up review)
"""
import bpy, sys, json, math
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

sc = bpy.context.scene
RADIUS = globals().get("SCAN_RADIUS", 0.02)
OB = bpy.data.objects
CH = [o.name for o in OB if o.type == 'ARMATURE']
SKIP = ("Water", "Smoke", "Flame", "Fly", "TwigFlame", "LogoDecal")
FINGERS = [f"finger{i}-3.{s}" for i in range(1, 6) for s in "LR"]

bodies = {n: OB[n + ".body"] for n in CH}
# body vertices the render keeps (the scan turns the masks off for stable indices; as a SURFACE, a body only counts
# where its mask modifiers keep it, i.e. not under the garments)
keep = {}
for n, b in bodies.items():
    gi = {g.name: g.index for g in b.vertex_groups}
    k = np.ones(len(b.data.vertices), bool)
    for m in b.modifiers:
        if m.type == 'MASK' and m.mode == 'VERTEX_GROUP' and m.vertex_group in gi and m.show_render:
            g = gi[m.vertex_group]
            ing = np.array([any(e.group == g and e.weight > m.threshold for e in v.groups) for v in b.data.vertices])
            k &= (~ing) if m.invert_vertex_group else ing
    keep[b.name] = k
VIS_RESTORE = []
for b in bodies.values():
    for m in b.modifiers:
        if m.type in ('MASK', 'SUBSURF'):
            VIS_RESTORE.append((m, m.show_viewport))
            m.show_viewport = False
tips = {}
for n, b in bodies.items():
    gidx = {g.index: g.name for g in b.vertex_groups}
    bones = set(x.name for x in OB[n].data.bones)
    helper = {g.index for g in b.vertex_groups if g.name in ("HelperGeometry", "JointCubes") or g.name.startswith("joint-")}
    per = {fn: [] for fn in FINGERS}
    for v in b.data.vertices:
        if any(e.group in helper and e.weight > 0 for e in v.groups):
            continue
        best = max((e for e in v.groups if gidx[e.group] in bones), key=lambda e: e.weight, default=None)
        if best is not None and best.weight > 0.6 and gidx[best.group] in per:
            per[gidx[best.group]].append(v.index)
    tips[n] = per
own = {n: [o for o in OB if o.parent is OB[n] and o.type == 'MESH' and not o.name.endswith(".body")
           and any(k in o.name for k in ("suit", "worksuit", "shoes"))] for n in CH}
cands = [o for o in OB if o.type == 'MESH' and not any(k in o.name for k in SKIP)]
static_cache = {}


def animated(o):
    p = o
    while p is not None:
        if p.animation_data and p.animation_data.action:
            return True
        if p.constraints:
            return True
        if p.type == 'ARMATURE':
            return True
        p = p.parent
    return any(m.type in ('ARMATURE',) for m in o.modifiers)


def bvh_of(o, dg):
    key = o.name
    if key in static_cache:
        return static_cache[key]
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    M = ev.matrix_world
    verts = [M @ v.co for v in me.vertices]
    kp = keep.get(o.name)
    if kp is not None and len(kp) == len(verts):
        polys = [list(p.vertices) for p in me.polygons if all(kp[i] for i in p.vertices)]
    else:
        polys = [list(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    if not polys:
        return None
    t = (BVHTree.FromPolygons(verts, polys), np.array([v[:] for v in verts]))
    if not animated(o):
        static_cache[key] = t
    return t


def visible(o):
    p = o
    while p is not None:
        if p.hide_render:
            return False
        p = p.parent
    return True




def scan_frame(f):
    """records [character, finger, signed distance (m), surface object, surface normal (world)] for fingertips
    within RADIUS of a surface"""
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    cam = sc.camera
    recs = []
    for n in CH:
        rig = OB[n]; b = bodies[n]
        if not visible(b):
            continue
        eb = b.evaluated_get(dg); me = eb.to_mesh(); M = eb.matrix_world
        pts = {fn: [M @ me.vertices[i].co for i in idx] for fn, idx in tips[n].items() if idx}
        eb.to_mesh_clear()
        allp = [p for ps in pts.values() for p in ps]
        if not allp:
            continue
        cx = sum((p for p in allp), V()) / len(allp)
        if (cx - cam.matrix_world.translation).length > 60:
            continue                      # parked off-set
        lo = V((min(p.x for p in allp), min(p.y for p in allp), min(p.z for p in allp))) - V((0.25,) * 3)
        hi = V((max(p.x for p in allp), max(p.y for p in allp), max(p.z for p in allp))) + V((0.25,) * 3)
        surf = []
        for o in cands:
            if o is b or (o.parent is rig and o not in own[n]) or not visible(o):
                continue
            eo = o.evaluated_get(dg)
            bb = [eo.matrix_world @ V(c) for c in eo.bound_box]
            if any(min(c[k] for c in bb) > hi[k] or max(c[k] for c in bb) < lo[k] for k in range(3)):
                continue
            t = bvh_of(o, dg)
            if t:
                surf.append((o.name, t[0]))
        for fn, ps in pts.items():
            best = None
            for p in ps:
                for name, bv in surf:
                    hit = bv.find_nearest(p, RADIUS)
                    if hit[0] is None:
                        continue
                    loc, nor, idx, dist = hit
                    sd = dist if (p - loc).dot(nor) >= 0 else -dist
                    if best is None or sd < best[0]:
                        best = (sd, name, nor.copy())
            if best is not None:
                recs.append([n, fn, best[0], best[1], best[2]])
    return recs


def classify(d):
    return "INSIDE" if d < 0 else ("CONTACT" if d <= 0.003 else ("HOVER" if d <= 0.008 else None))

# ---- MAIN
if __name__ == "__main__" and not globals().get("FINGER_LIB"):
    a = sys.argv[sys.argv.index("--") + 1:]
    out = a[0]; step = int(a[1]) if len(a) > 1 else 1
    f0 = int(a[2]) if len(a) > 2 else sc.frame_start
    f1 = int(a[3]) if len(a) > 3 else sc.frame_end
    res = {"frames": {}, "summary": {}}
    counts = {"INSIDE": 0, "CONTACT": 0, "HOVER": 0}
    worst = 0.0
    for f in range(f0, f1 + 1, step):
        for n, fn, d, obj, nor in scan_frame(f):
            cls = classify(d)
            if cls is None:
                continue
            counts[cls] += 1; worst = min(worst, d)
            res["frames"].setdefault(str(f), []).append([n, fn, round(d * 1000, 2), obj, cls])
        if f % 100 < step:
            print("SCAN", f, counts, flush=True)
    res["summary"] = dict(counts, deepest_mm=round(worst * 1000, 2), frames=[f0, f1], step=step)
    json.dump(res, open(out, "w"), indent=0)
    print("FINGER_SCAN_DONE", res["summary"])
