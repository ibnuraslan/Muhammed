"""Proximity audit (round 3): every `step` frames
  DOGGIRL  a dog body mesh within 3 cm of (or inside) the girl's body
  DOGBOWL  a dog body vertex inside a bowl's bounding cylinder
  CAMNEAR  the camera closer than 0.9 m to a rescuer bone, a dog body, the van or the shed (intended girl close-ups excluded)
blender -b B.blend --python proximity_check.py -- [step]"""
import bpy, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
STEP = int(a[0]) if a else 5
sc = bpy.context.scene; O = bpy.data.objects
DOGS = [n for n in ("DogBlack", "DogFawn", "DogBrindle", "DogWhite")]
def body(d): return [c for c in O[d].children if c.name.endswith("Body")][0]
def pts(o, dg, every=1):
    e = o.evaluated_get(dg); me = e.to_mesh(); M = o.matrix_world
    p = [M @ v.co for i, v in enumerate(me.vertices) if i % every == 0]; e.to_mesh_clear(); return p
def tree(o, dg):
    e = o.evaluated_get(dg); me = e.to_mesh(); M = o.matrix_world
    t = BVHTree.FromPolygons([M @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); e.to_mesh_clear(); return t
def visible(o): return not o.hide_render
bowls = [O["Bowl1"], O["Bowl2"]]
res = {"DOGGIRL": [], "DOGBOWL": [], "CAMNEAR": []}
for f in range(sc.frame_start, sc.frame_end + 1, STEP):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    cam = sc.camera.matrix_world.translation
    G = O["Girl.body"]; gt = tree(G, dg) if visible(G) else None
    for d in DOGS:
        b = body(d)
        if not visible(b): continue
        P = pts(b, dg, 7)
        if gt:
            n = 0
            for p in P:
                loc, nr, i, dist = gt.find_nearest(p, 0.05)
                if loc is not None and (dist < 0.03 or (p - loc).dot(nr) < 0): n += 1
            if n > 3: res["DOGGIRL"].append((f, d, n))
        for bw in bowls:
            c = bw.matrix_world.translation; r = bw.dimensions.x / 2
            k = sum(1 for p in P if (Vector((p.x, p.y)) - Vector((c.x, c.y))).length < r and p.z < c.z + bw.dimensions.z)
            if k > 2: res["DOGBOWL"].append((f, d, bw.name, k))
        dmin = min((p - cam).length for p in P)
        if dmin < 0.9: res["CAMNEAR"].append((f, d, round(dmin, 2)))
    for r in ("Resc1", "Resc2"):
        R = O[r]
        if R.hide_render: continue
        dmin = min((R.matrix_world @ pb.head - cam).length for pb in R.pose.bones if pb.bone.use_deform)
        if dmin < 0.9: res["CAMNEAR"].append((f, r, round(dmin, 2)))
    for o in [x for x in O if x.type == 'MESH' and x.parent and x.parent.name == "Van" or x.name == "Shed"]:
        if o.hide_render: continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        mn = Vector([min(p[i] for p in bb) for i in range(3)]); mx = Vector([max(p[i] for p in bb) for i in range(3)])
        q = Vector([min(max(cam[i], mn[i]), mx[i]) for i in range(3)])
        if (q - cam).length < 0.6 and not (mn.x < cam.x < mx.x and mn.y < cam.y < mx.y and mn.z < cam.z < mx.z and o.name == "Shed"):
            res["CAMNEAR"].append((f, o.name[:20], round((q - cam).length, 2)))
for k, v in res.items():
    if k == "CAMNEAR":
        rng = {}
        for f, n, dd in v:
            if n == "Shed": continue
            r = rng.setdefault(n, []); 
            if r and f - r[-1][1] <= STEP: r[-1] = (r[-1][0], f, min(r[-1][2], dd))
            else: r.append((f, f, dd))
        print("PROX CAMNEAR(non-shed ranges)", rng)
    else: print("PROX", k, len(v), v[:200])
