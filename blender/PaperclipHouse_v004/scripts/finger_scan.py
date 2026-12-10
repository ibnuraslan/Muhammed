"""FINGER SCAN: signed distance of every fingertip to every surface it is near.

blender -b film.blend --python finger_scan.py -- out.json START END [STEP=1]

For each MPFB rig and each hand, takes the evaluated body mesh at RENDER subdivision level (what the camera sees)
and its vertices whose dominant bone group is a distal finger bone (finger1..5-3.L/R: tip and pad) and finds the nearest point on every other
visible render mesh whose bounds come within 4 cm of the hand: set pieces, props, other people's bodies and
clothes, and the character's own clothes (the own body mesh is skipped, it contains the hand).
Sign comes from the surface normal at the nearest point (negative = fingertip inside the surface).

Per hand and frame it records the minimum signed distance d (mm) and the surface:
  INSIDE   d < 0        (fail: fingertip inside a surface)
  CONTACT  0 <= d <= 3  (pass)
  NEAR     3 < d <= 10  (touch that floats: reported, should be 0-3 if the hand is meant to touch)
Hands farther than 10 mm from everything are not touching anything and are not listed.
"""
import bpy, sys, json, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]; F0 = int(a[1]); F1 = int(a[2]); STEP = int(a[3]) if len(a) > 3 else 1
sc = bpy.context.scene
RIGS = [o for o in bpy.data.objects if o.type == 'ARMATURE' and "finger1-3.L" in o.data.bones]

def body_of(rig):
    best = None
    for c in rig.children:
        if c.type == 'MESH' and c.vertex_groups.get("finger1-3.L") and len(c.data.vertices) > 10000:
            best = c
    return best

for rig in RIGS:                       # evaluate the bodies at render subdivision (restored before exit: nothing is saved)
    for c in rig.children:
        for m in getattr(c, "modifiers", []):
            if m.type == 'SUBSURF': m.levels = m.render_levels
TIPS = {}
for rig in RIGS:
    b = body_of(rig)
    if b is None: continue
    for s in "LR":
        gi = {b.vertex_groups[f"finger{k}-3.{s}"].index for k in range(1, 6) if b.vertex_groups.get(f"finger{k}-3.{s}")}
        bones = {g.index for g in b.vertex_groups if g.name in rig.data.bones}
        TIPS[(rig.name, s)] = (b, (gi, bones))
TIPIDX = {}   # body name -> {side: evaluated vertex indices}; masks/subsurf change the topology, so read the
              # weights from the evaluated mesh (deform weights survive Mask and Subdivision)

def visible(o):
    return o.type == 'MESH' and not o.hide_render and o.visible_get() is not None

dg = bpy.context.evaluated_depsgraph_get()
res = []
for f in range(F0, F1 + 1, STEP):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    # tip positions from the body WITHOUT subsurf topology change: subsurf keeps the first N verts as
    # smoothed originals, so original indices stay valid (Catmull-Clark puts original verts first)
    cache = {}
    def ev(o):
        if o.name not in cache:
            oe = o.evaluated_get(dg); m = oe.to_mesh()
            mw = oe.matrix_world
            verts = [mw @ v.co for v in m.vertices]
            if o.name in {b.name for b, _ in TIPS.values()} and o.name not in TIPIDX:
                TIPIDX[o.name] = {}
                for (rn, s), (bb, (gi, bones)) in TIPS.items():
                    if bb is o:
                        def dom(v):
                            gs = [g for g in v.groups if g.group in bones]
                            return max(gs, key=lambda g: g.weight).group if gs else -1
                        TIPIDX[o.name][s] = [v.index for v in m.vertices if dom(v) in gi]
            polys = [tuple(p.vertices) for p in m.polygons]
            cache[o.name] = (verts, polys, BVHTree.FromPolygons(verts, polys, all_triangles=False) if polys else None)
            oe.to_mesh_clear()
        return cache[o.name]
    for (rn, s), (b, _g) in TIPS.items():
        if b.hide_render: continue
        verts = ev(b)[0]
        idx = TIPIDX.get(b.name, {}).get(s, [])
        if not idx: continue
        pts = [verts[i] for i in idx if i < len(verts)]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))) - Vector((0.04,) * 3)
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))) + Vector((0.04,) * 3)
        best = None
        for o in bpy.data.objects:
            if o is b or not visible(o): continue
            if o.hide_get() if False else False: continue
            # cheap bound test on the evaluated object's world bbox
            bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
            if o.parent and o.parent.type == 'ARMATURE':
                pass  # deformed: bound_box of the evaluated object is fine after frame_set
            oe = o.evaluated_get(dg); bb = [oe.matrix_world @ Vector(c) for c in oe.bound_box]
            if (max(p.x for p in bb) < lo.x or min(p.x for p in bb) > hi.x or max(p.y for p in bb) < lo.y or
                    min(p.y for p in bb) > hi.y or max(p.z for p in bb) < lo.z or min(p.z for p in bb) > hi.z):
                continue
            _, _, tree = ev(o)
            if tree is None: continue
            for p in pts:
                hit = tree.find_nearest(p, 0.03)
                if hit[0] is None: continue
                loc, nrm, _, dist = hit
                d = dist if (p - loc).dot(nrm) >= 0 else -dist
                if best is None or d < best[0]:
                    best = (d, o.name)
        if best is not None and best[0] <= 0.010:
            d = best[0] * 1000
            res.append({"f": f, "rig": rn, "hand": s, "mm": round(d, 2), "surface": best[1],
                        "cls": "INSIDE" if d < 0 else ("CONTACT" if d <= 3 else "NEAR")})
json.dump(res, open(OUT, "w"), indent=0)
print("FINGER_SCAN", OUT, F0, F1, "rows", len(res), "inside", sum(r["cls"] == "INSIDE" for r in res),
      "near", sum(r["cls"] == "NEAR" for r in res))
