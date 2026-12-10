"""FINGER SCAN: every fingertip touching a surface must sit 0-3 mm above it, never inside.
For each frame and each on-stage person, the distal finger bones (finger1-3 ... finger5-3, both hands) are tested against
every set piece, prop and other person (and the person's own clothes and own head/torso/leg skin, '#trunk'). Where a tip bone comes within 4 cm of a surface,
the deformed SKIN of that distal segment (body vertices weighted > 0.5 to the bone) is measured as a signed distance
to the surface (negative = inside; beyond 4 mm a point only counts as inside when it is enclosed by the
surface, see enclosed()). Reported: INSIDE (< 0 mm, fail), TOUCH (0-3 mm, pass), HOVER (3-10 mm, a near-touch
that must be checked as intended or not on the close-up crops).
  blender -b film.blend --python qa_finger_scan.py -- [f0 f1 step] [report.txt] [events.json]
"""
import bpy, sys, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sc = bpy.context.scene
f0, f1, step = (int(a[0]), int(a[1]), int(a[2])) if len(a) >= 3 else (sc.frame_start, sc.frame_end, 1)
rep = a[3] if len(a) > 3 else None; evp = a[4] if len(a) > 4 else None
TIPS = ["finger%d-3.%s" % (i, s) for s in "LR" for i in range(1, 6)]
rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE' and not o.name.startswith("S1_Statue")]
rig_of = {}
for r in rigs:
    for c in r.children_recursive: rig_of[c.name] = r
bodies = {r.name: next(c for c in r.children if c.type == 'MESH' and c.name.endswith(".body")) for r in rigs}
gidx = {r.name: {g.name: g.index for g in bodies[r.name].vertex_groups} for r in rigs}

DIRS6 = [Vector(v) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
def enclosed(tr, p, reach=0.6):
    """a point is inside a (possibly open) shell only when rays in at least 4 of the 6 axis directions hit it
    (a hand below a jacket hem is NOT inside the jacket even though the hem's normal says so)"""
    return sum(1 for d in DIRS6 if tr.ray_cast(p, d, reach)[0] is not None) >= 4

ARMKEYS = ("clavicle", "shoulder", "upperarm", "lowerarm", "wrist", "finger", "metacarpal", "hand")
_trunkpolys = {}
def trunk_bvh(body, dg):
    """the person's own skin WITHOUT the arms and hands (head, neck, torso, legs): a hand must never enter it"""
    be = body.evaluated_get(dg); me = be.to_mesh(); mw = be.matrix_world
    if body.name not in _trunkpolys:
        names = {g.index: g.name for g in body.vertex_groups}
        keep = []
        for v in me.vertices:
            gs = [(g.weight, names.get(g.group, "")) for g in v.groups if names.get(g.group, "") in body.parent.pose.bones]
            dom = max(gs)[1] if gs else ""
            keep.append(not any(k in dom for k in ARMKEYS))
        _trunkpolys[body.name] = [tuple(p.vertices) for p in me.polygons if all(keep[i] for i in p.vertices)]
    tr = BVHTree.FromPolygons([mw @ v.co for v in me.vertices], _trunkpolys[body.name]); be.to_mesh_clear(); return tr

def is_dynamic(o):
    p = o
    while p:
        if p.animation_data and p.animation_data.action: return True
        if any(c.type in ('CHILD_OF', 'COPY_LOCATION', 'COPY_TRANSFORMS') for c in p.constraints): return True
        p = p.parent
    return False

def bvh_of(o, dg):
    oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = oe.matrix_world
    t = BVHTree.FromPolygons([mw @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    oe.to_mesh_clear(); return t

dg = bpy.context.evaluated_depsgraph_get()
sc.frame_set(f0)
surf = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and o.name not in rig_of
        and not o.name.startswith("FX_") and len(o.data.polygons) > 0]
static = [o for o in surf if not is_dynamic(o)]
dynamic = [o for o in surf if is_dynamic(o)]
SB = {o.name: bvh_of(o, dg) for o in static}
print("FINGERSCAN static %d dynamic %d rigs %d tipgroups ok %d" % (len(static), len(dynamic), len(rigs),
      sum(1 for r in rigs for t in TIPS if t in gidx[r.name])))
events = []
for f in range(f0, f1 + 1, step):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    on = [r for r in rigs if abs((r.matrix_world @ r.pose.bones["root"].head).x) < 100 and (r.matrix_world @ r.pose.bones["root"].head).z > -5]
    dyncache = {}
    for r in on:
        tips = {t: r.matrix_world @ r.pose.bones[t].tail for t in TIPS}
        cands = {}
        for t, p in tips.items():
            for n, tr in SB.items():
                hit = tr.find_nearest(p, 0.04)
                if hit[0] is not None: cands.setdefault(t, set()).add(n)
            for o in dynamic:
                c = o.matrix_world.translation
                if (Vector(o.matrix_world @ Vector(o.bound_box[0])) - p).length < 2.0 or (c - p).length < 1.0:
                    if o.name not in dyncache: dyncache[o.name] = bvh_of(o, dg)
                    if dyncache[o.name].find_nearest(p, 0.04)[0] is not None: cands.setdefault(t, set()).add(o.name)
            for r2 in on:
                near = r2 is not r and min((r2.matrix_world @ pb.head - p).length for pb in r2.pose.bones if pb.name.startswith(("spine", "head", "neck", "upperarm", "lowerarm", "wrist", "pelvis", "upperleg", "clavicle"))) < 0.3
                own = r2 is r
                if own:
                    tn = bodies[r.name].name + "#trunk"
                    if tn not in dyncache: dyncache[tn] = trunk_bvh(bodies[r.name], dg)
                    if dyncache[tn].find_nearest(p, 0.04)[0] is not None: cands.setdefault(t, set()).add(tn)
                for c in r2.children:
                    if c.type != 'MESH' or c.hide_render: continue
                    if own and (c.name.endswith(".body") or "eyelash" in c.name or "eyebrow" in c.name): continue
                    if not (near or own): continue
                    if c.name not in dyncache: dyncache[c.name] = bvh_of(c, dg)
                    if dyncache[c.name].find_nearest(p, 0.04)[0] is not None: cands.setdefault(t, set()).add(c.name)
        if not cands: continue
        b = bodies[r.name].evaluated_get(dg); me = b.to_mesh(); mw = b.matrix_world
        for t, names in cands.items():
            k = gidx[r.name][t]
            pts = [mw @ v.co for v in me.vertices if any(g.group == k and g.weight > 0.5 for g in v.groups)]
            for n in names:
                tr = SB.get(n) or dyncache[n]; best = None
                for p in pts:
                    loc, nrm, idx, d = tr.find_nearest(p, 0.05)
                    if loc is None: continue
                    sd = (p - loc).dot(nrm)
                    sd = d if (sd >= 0 or (d > 0.004 and not enclosed(tr, p))) else -d
                    if best is None or sd < best: best = sd
                if best is not None and best < 0.010:
                    events.append({"f": f, "rig": r.name, "tip": t, "surf": n, "mm": round(best * 1000, 1)})
        b.to_mesh_clear()
def cls(mm): return "INSIDE" if mm < 0 else ("TOUCH" if mm <= 3 else "HOVER")
lines = []
groups = {}
for e in events: groups.setdefault((e["rig"], e["tip"][-1], e["surf"]), []).append(e)
for (rig, side, surf), es in sorted(groups.items(), key=lambda kv: kv[1][0]["f"]):
    fr = [e["f"] for e in es]; mn = min(e["mm"] for e in es); mx = max(e["mm"] for e in es)
    worst = min(es, key=lambda e: e["mm"])
    lines.append("%-7s %-12s hand.%s on %-28s frames %d-%d (%d hits) skin %.1f..%.1f mm (worst %s f%d)" % (
        cls(mn), rig, side, surf, min(fr), max(fr), len(es), mn, mx, worst["tip"], worst["f"]))
ni = sum(1 for e in events if e["mm"] < 0); nt = sum(1 for e in events if 0 <= e["mm"] <= 3); nh = len(events) - ni - nt
lines.append("FINGERSCAN frames %d-%d step %d: %d tip-frames inside, %d touching 0-3 mm, %d hovering 3-10 mm -> %s" % (
    f0, f1, step, ni, nt, nh, "PASS" if ni == 0 else "FAIL"))
print("\n".join(lines))
if rep: open(rep, "w").write("\n".join(lines) + "\n")
if evp: json.dump(events, open(evp, "w"))
