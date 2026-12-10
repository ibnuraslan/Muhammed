"""Finger/hand-into-surface scan (director's mandatory check). Run on the delivered file:
blender --factory-startup -b <pkg>.blend --python finger_scan.py -- <out.json> [step]
For every frame, every fingertip / finger-joint point of every character is tested against the contact surfaces
(pool floor, drain collar, grate, stretcher) with a signed distance (BVH nearest point + face normal, in the
surface's local space so moving props are exact). Penetration = the point is below/inside the surface by > TOL."""
import bpy, sys, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; step = int(a[1]) if len(a) > 1 else 1
sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
TOL = 0.0005
HOLE_R = 0.175     # the drain opening (the collar's inner radius): fingers may go down into it
SURF = [n for n in ("PoolFloor", "DrainCollar", "Grate", "Stretcher") if n in bpy.data.objects]
bvh = {}
for n in SURF:
    o = bpy.data.objects[n]; e = o.evaluated_get(dg); me = e.to_mesh()
    bvh[n] = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); e.to_mesh_clear()
RIGS = [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name in ("Boy", "Dad", "Guard", "Medic", "Mom")]
def pts(rig):
    out_ = []
    for pb in rig.pose.bones:
        n = pb.name
        if n.startswith("finger") and n[-2:] in (".L", ".R"):
            out_.append((n + ":tail", rig.matrix_world @ pb.tail)); out_.append((n + ":head", rig.matrix_world @ pb.head))
    return out_
hits = []; worst = {}; near = {}
checked = 0
for f in range(sc.frame_start, sc.frame_end + 1, step):
    sc.frame_set(f)
    for rig in RIGS:
        if rig.hide_render: continue
        for nm, p in pts(rig):
            r_axis = (Vector((p.x, p.y)) - Vector((0.0, 0.0))).length
            for sn in SURF:
                if sn in ("PoolFloor", "DrainCollar") and r_axis < HOLE_R: continue   # over the drain opening: no surface there
                so = bpy.data.objects[sn]
                if so.hide_render: continue
                lp = so.matrix_world.inverted() @ p
                loc, nrm, idx, dist = bvh[sn].find_nearest(lp, 0.05)
                if loc is None: continue
                checked += 1
                if sn in ("PoolFloor", "DrainCollar"):  # flat, one-sided: a height test straight over the surface
                    if (lp - loc).to_2d().length > 0.002: continue      # not over the surface (beyond its edge / over the hole)
                    sd = lp.z - loc.z
                else:
                    sd = (lp - loc).dot(nrm)              # + outside, - inside (closed meshes)
                key = (rig.name, sn)
                near[key] = near.get(key, 0) + 1
                if sd < worst.get(key, (1, 0))[0]: worst[key] = (sd, f, nm)
                if sd < -TOL: hits.append((f, rig.name, nm, sn, round(sd * 1000, 2), round(r_axis, 3)))
print("SCAN checked", checked, "hits", len(hits))
for k, v in sorted(worst.items()): print("WORST", k, "%.2f mm" % (v[0] * 1000), "frame", v[1], v[2], "near-points", near[k])
fr = sorted({h[0] for h in hits})
import itertools
def runs(fs):
    out_ = []
    for k, g in itertools.groupby(enumerate(fs), lambda t: t[1] - t[0]):
        g = [x[1] for x in g]; out_.append((g[0], g[-1]))
    return out_
for key in sorted({(h[1], h[3]) for h in hits}):
    hs = [h for h in hits if (h[1], h[3]) == key]
    print("HITS", key, len(hs), "max %.1f mm" % min(h[4] for h in hs), "r %.3f-%.3f" % (min(h[5] for h in hs), max(h[5] for h in hs)), "ranges", runs(sorted({h[0] for h in hs}))[:30])
json.dump({"step": step, "checked": checked, "hits": hits, "worst": {"%s|%s" % k: v for k, v in worst.items()}}, open(out, "w"), indent=0)
