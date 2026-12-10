"""Shared fingertip measurement for finger_scan.py and 14_fingers.py."""
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

NEAR_MAX, OK_MAX, REACH = 0.010, 0.003, 0.06
# water: hands are meant to be in it; decals: thin cards laid on another object's face
# (phone screen on the phone body, logo on the truck), measured through that object instead
EXCLUDE = ("Water_", "FX_", "Catch_", "Phone_Screen", "Logo_")
TIPS = [f"finger{i}-3.{s}" for s in "LR" for i in range(1, 6)]
_closed = {}

def owners(sc):
    arms = [o for o in sc.objects if o.type == "ARMATURE"]
    own = {}
    for ar in arms:
        for c in sc.objects:
            if c.parent == ar or any(m.type == "ARMATURE" and m.object == ar for m in getattr(c, "modifiers", [])) \
                    or c.name.startswith(ar.name + "_") or c.name.startswith(ar.name + "."):
                own[c.name] = ar.name
    return arms, own

def is_closed(me, key):
    if key not in _closed:
        cnt = {}
        for p in me.polygons:
            for e in p.edge_keys: cnt[e] = cnt.get(e, 0) + 1
        _closed[key] = bool(cnt) and all(v == 2 for v in cnt.values())
    return _closed[key]

def tip_verts(sc, ar, body, ref):
    sc.frame_set(ref)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(dg); me = ev.to_mesh(); mw = ev.matrix_world
    res = {}
    for t in TIPS:
        pb = ar.pose.bones[t]
        H = ar.matrix_world @ pb.head; T = ar.matrix_world @ pb.tail; d = (T - H); L = d.length; d.normalize()
        res[t] = [v.index for v in me.vertices if ((mw @ v.co) - T).length < 0.011 and ((mw @ v.co) - H).dot(d) > 0.75 * L]
    ev.to_mesh_clear()
    return res

def first_visible(sc, ar):
    for f in range(sc.frame_start, sc.frame_end + 1, 10):
        sc.frame_set(f)
        if not ar.hide_render: return f
    return sc.frame_start

def bbox_world(o):
    c = [o.matrix_world @ Vector(v) for v in o.bound_box]
    return Vector([min(p[i] for p in c) for i in range(3)]), Vector([max(p[i] for p in c) for i in range(3)])

def surfaces_near(sc, dg, ar, own, points):
    trees = []
    for o in sc.objects:
        if o.type != "MESH" or o.name.startswith(EXCLUDE) or own.get(o.name) == ar.name or o.hide_render: continue
        lo, hi = bbox_world(o)
        if not any(all(lo[i] - REACH <= p[i] <= hi[i] + REACH for i in range(3)) for p in points): continue
        eo = o.evaluated_get(dg); me = eo.to_mesh()
        if len(me.polygons):
            mw = eo.matrix_world
            trees.append((o.name, BVHTree.FromPolygons([mw @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]),
                          is_closed(me, o.data.name)))
        eo.to_mesh_clear()
    return trees

def clearance(trees, pts):
    """Smallest clearance of the points to the surfaces: signed for closed meshes (negative
    inside), unsigned for open sheets. Returns (metres, object name) or None."""
    best = None
    for name, tree, closed in trees:
        for p in pts:
            loc, nor, idx, dist = tree.find_nearest(p, REACH)
            if loc is None: continue
            sd = (dist if (p - loc).dot(nor) >= 0 else -dist) if closed else dist
            if best is None or sd < best[0]: best = (sd, name)
    return best

def status(d):
    return "INSIDE" if d < 0 else ("OK" if d <= OK_MAX else ("NEAR" if d <= NEAR_MAX else None))
