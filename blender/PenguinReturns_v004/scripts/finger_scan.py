"""Finger/hand penetration scan (mandatory check): every frame, every hand-skin vertex of the man vs every surface prop.
blender --factory-startup -b file.blend --python finger_scan.py -- out.json [step]
Uses the deformed body mesh (skin, not bones): vertices weighted to the hand/finger/wrist groups.
Signed distance to the nearest face of each surface (negative = inside). Flags anything deeper than 0.5 mm."""
import bpy, sys, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]; STEP = int(a[1]) if len(a) > 1 else 1
sc = bpy.context.scene; O = bpy.data.objects
BODY = O["Man.body"]
SURF = [n for n in ("Table", "Cooler", "Logo_Cooler", "Basin", "Sand", "PerchRock", "Rock_A", "Rock_B", "Rock_C", "Rock_D", "Boat", "House") if n in O]
HANDG = [g.index for g in BODY.vertex_groups if any(k in g.name.lower() for k in ("finger", "metacarpal", "wrist", "thumb"))]
sc.frame_set(1); _e = BODY.evaluated_get(bpy.context.evaluated_depsgraph_get()); _m = _e.to_mesh()
hv = [v.index for v in _m.vertices if any(g.group in HANDG and g.weight > 0.3 for g in v.groups)]; _e.to_mesh_clear()
print("SCAN hand-skin vertices", len(hv), "surfaces", SURF)
def bvh_of(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh()
    vs = [e.matrix_world @ v.co for v in m.vertices]; ps = [tuple(p.vertices) for p in m.polygons]
    lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs))); hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    t = BVHTree.FromPolygons(vs, ps); e.to_mesh_clear(); return t, lo, hi
animated = {n for n in SURF if O[n].animation_data or (O[n].parent and O[n].parent.animation_data) or any(m.type in ('NODES', 'ARMATURE') for m in O[n].modifiers)}
static = {}
sc.frame_set(1)
for n in SURF:
    if n not in animated: static[n] = bvh_of(O[n])
worst = {}; flags = []; contacts = {}
for f in range(sc.frame_start, sc.frame_end + 1, STEP):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); e = BODY.evaluated_get(dg); m = e.to_mesh()
    pts = [e.matrix_world @ m.vertices[i].co for i in hv]; e.to_mesh_clear()
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))) - Vector((0.05,) * 3)
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))) + Vector((0.05,) * 3)
    for n in SURF:
        t, slo, shi = static[n] if n in static else bvh_of(O[n])
        if any(hi[i] < slo[i] or lo[i] > shi[i] for i in range(3)): continue
        dmin = 9.0
        for p in pts:
            co, nrm, idx, d = t.find_nearest(p, 0.05)
            if co is None: continue
            sd = d if (p - co).dot(nrm) >= 0 else -d
            if sd < 0:
                # confirm with ray parity (normals on downloaded meshes can be flipped or shells open)
                ins = 0
                for dv in (Vector((0, 0, 1)), Vector((1, 0, 0)), Vector((0, -1, 0))):
                    o_, hits = p.copy(), 0
                    for _ in range(12):
                        loc, nn, ii, dd = t.ray_cast(o_, dv, 3.0)
                        if loc is None: break
                        hits += 1; o_ = loc + dv * 1e-5
                    ins += hits % 2
                if ins < 2: sd = abs(sd)
            dmin = min(dmin, sd)
        if dmin < 0.05:
            contacts.setdefault(n, []).append((f, round(dmin * 1000, 1)))
            if n not in worst or dmin < worst[n][1]: worst[n] = (f, dmin)
            if dmin < -0.0005: flags.append((f, n, round(dmin * 1000, 1)))
json.dump(dict(flags=flags, contacts=contacts, worst={k: (v[0], round(v[1] * 1000, 1)) for k, v in worst.items()}), open(OUT, "w"))
print("SCAN near-contact frames per surface:", {k: (v[0][0], v[-1][0], len(v)) for k, v in contacts.items()})
print("SCAN worst signed distance (mm):", {k: (v[0], round(v[1] * 1000, 1)) for k, v in worst.items()})
print("SCAN penetrations > 0.5 mm:", len(flags), flags[:40])
print("SCAN_DONE")
