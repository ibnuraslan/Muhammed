"""C17 contact scan: every hand / knuckle contact, signed distance from the contact vertices to the touched surface.
blender -b film.blend --python contact_scan.py -- out.json [frame_offset_map.json]
Frames are on the BLOCKED timeline (run it on the film before retime_to_vo). PASS = min signed distance in [0, 3] mm
(touching, never inside). Signed distance: closest point on the target's evaluated surface, sign from its normal.
Knuckles: gorilla hand + foot vertices vs the Ground on every frame where that limb is planted (lowest vertex < 4 cm)."""
import bpy, sys, json, math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; OB = bpy.data.objects

def ev(o, dg):
    return o.evaluated_get(dg)

def no_subsurf(objs):
    for o in objs:
        for m in o.modifiers:
            if m.type in ("SUBSURF", "MASK"): m.show_viewport = False

def verts(o, dg, groups, wmin=0.5, side=None):
    gi = {vg.index for vg in o.vertex_groups if any(vg.name == g or vg.name.startswith(g) for g in groups) and (side is None or vg.name.endswith("." + side))}
    e = ev(o, dg); mw = e.matrix_world
    return [mw @ e.data.vertices[v.index].co for v in o.data.vertices if any(g.group in gi and g.weight > wmin for g in v.groups)]

def bvh(objs, dg):
    trees = []
    for o in objs:
        e = ev(o, dg); m = e.to_mesh(); m.transform(e.matrix_world)
        trees.append(BVHTree.FromPolygons([v.co.copy() for v in m.vertices], [tuple(p.vertices) for p in m.polygons]))
        e.to_mesh_clear()
    return trees

def min_signed(pts, trees):
    """most negative distance if anything is inside, else the smallest positive gap"""
    inside, gap = 0.0, 9.0
    for p in pts:
        for t in trees:
            loc, n, i, d = t.find_nearest(p, 0.3)
            if loc is None: continue
            if (p - loc).dot(n) < 0: inside = min(inside, -d)
            else: gap = min(gap, d)
    return inside if inside < 0 else gap

CONTACTS = [
    ("keeper R hand on bottle", "Young.body", ["finger1-", "finger2-", "finger3-", "finger4-", "finger5-"], "R", ["Bottle"], (130, 250, 400, 450)),
    ("juvenile hands on keeper shoulders", "Juvenile.mesh", ["hand.L", "hand.R"], None, ["Young.male_casualsuit03", "Young.body"], (480, 540, 620)),
    ("juvenile feet on keeper hips", "Juvenile.mesh", ["foot.L", "foot.R"], None, ["Young.male_casualsuit03", "Young.body"], (480, 540, 620)),
    ("gorilla hands on his back (hug 1)", "Silverback.mesh", ["hand.L", "hand.R"], None, ["Old.male_casualsuit01"], (2030, 2200, 2394)),
    ("his hands on gorilla back (hug 1)", "Old.body", ["finger", "metacarpal"], None, ["Silverback.mesh"], (2030, 2200, 2394)),
    ("gorilla hand on his hand (goodbye)", "Silverback.mesh", ["hand.L"], None, ["Old.body"], (2885, 2910, 2930)),
    ("gorilla hands on his back (hug 2)", "Silverback.mesh", ["hand.L", "hand.R"], None, ["Old.male_casualsuit01"], (3040, 3120, 3180)),
    ("his hands on gorilla back (hug 2)", "Old.body", ["finger", "metacarpal"], None, ["Silverback.mesh"], (3040, 3120, 3180)),
]
res = {"contacts": [], "knuckles": {}}
allobjs = [OB[n] for n in ("Young.body", "Old.body", "Juvenile.mesh", "Silverback.mesh", "SilverbackOpen.mesh", "Female.mesh", "Kid.mesh",
                           "Young.male_casualsuit03", "Old.male_casualsuit01") if n in OB]
no_subsurf(allobjs)
for name, src, groups, side, targets, frames in CONTACTS:
    for f in frames:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        pts = verts(OB[src], dg, groups, side=side)
        if not pts: res["contacts"].append(dict(name=name, frame=f, error="no vertices")); continue
        d = min_signed(pts, bvh([OB[t] for t in targets if t in OB], dg))
        res["contacts"].append(dict(name=name, frame=f, mm=round(d * 1000, 1), ok=(0.0 <= d <= 0.003)))
        print("CONTACT", name, f, round(d * 1000, 1), "mm")
g_tree = bvh([OB["Ground"]], bpy.context.evaluated_depsgraph_get())
for rig, mesh, rng in (("SilverbackOpen", "SilverbackOpen.mesh", range(1, 136, 2)), ("Silverback", "Silverback.mesh", range(1300, 1901, 6)),
                       ("Juvenile", "Juvenile.mesh", range(715, 845, 4)), ("Female", "Female.mesh", range(2470, 2661, 6)), ("Kid", "Kid.mesh", range(2470, 2661, 6))):
    if mesh not in OB: continue
    rows = []
    for f in rng:
        sc.frame_set(f)
        if OB[mesh].hide_render: continue
        dg = bpy.context.evaluated_depsgraph_get()
        for limb in ("hand.L", "hand.R", "foot.L", "foot.R"):
            pts = verts(OB[mesh], dg, [limb])
            if not pts: continue
            low = min(pts, key=lambda p: p.z)
            loc, n, i, d = g_tree[0].find_nearest(low, 1.0)
            if loc is None: continue
            s = d if (low - loc).dot(n) >= 0 else -d
            if s < 0.04: rows.append((f, limb, round(s * 1000, 1)))
    bad = [r for r in rows if not (0.0 <= r[2] / 1000 <= 0.003)]
    res["knuckles"][rig] = dict(planted=len(rows), bad=len(bad), worst=sorted(bad, key=lambda r: abs(r[2]))[-8:])
    print("KNUCKLES", rig, len(rows), "planted,", len(bad), "outside 0-3 mm", sorted(bad, key=lambda r: abs(r[2]))[-5:])
json.dump(res, open(out, "w"), indent=1)
print("CONTACT_SCAN_DONE")
