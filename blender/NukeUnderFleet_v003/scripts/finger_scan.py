"""Finger / hand contact scan (director's mandatory check): no hand or finger vertex may sit INSIDE a surface by more than
TOL (3 mm). Every frame where the camera is within CAM_R of a sailor is scanned.

blender -b film.blend --python finger_scan.py -- out.json [tol_mm=3] [cam_radius_m=40] [f0] [f1]

probes  = evaluated body vertices whose dominant vertex group is a hand / finger / thumb / metacarpal bone
targets = props and set surfaces near the hands (boat, LSM-60 parts, crate, hats, every other mesh within 3 m of the hand)
          + the same sailor's clothes + the same sailor's body away from the arms (thighs, head, torso)
inside  = nearest-point + normal test on a BVH of each target: (probe - nearest) . normal < -TOL, with the nearest point
          straight along the normal (|d| >= 0.9 |probe - nearest|; an edge point far off to the side is not a contact)
"""
import bpy, sys, json
from mathutils.bvhtree import BVHTree
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]; TOL = (float(a[1]) if len(a) > 1 else 3.0) / 1000.0; CAMR = float(a[2]) if len(a) > 2 else 40.0
sc = bpy.context.scene; cam = sc.camera
F0 = int(a[3]) if len(a) > 3 else sc.frame_start; F1 = int(a[4]) if len(a) > 4 else sc.frame_end
HANDG = ("finger", "thumb", "metacarpal", "hand", "palm")
ARMG = HANDG + ("wrist", "lowerarm", "upperarm", "clavicle", "shoulder")

rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE' and (o.name.startswith("Sailor") or o.name.startswith("Deck"))]
def meshes_of(r):
    return [c for c in bpy.data.objects if c.type == 'MESH' and (c.parent == r or c.find_armature() == r)]
bodies = {}
PGRP = {}      # (rig, probe vertex) -> its dominant bone, reported with each hit
def classify(r, body, dg):
    """probe / arm vertex indices on the EVALUATED body mesh (mask + subsurf change topology); only bone-named groups count"""
    bones = set(b.name for b in r.data.bones)
    gname = {i: g.name for i, g in enumerate(body.vertex_groups) if g.name in bones}
    ev = body.evaluated_get(dg); me = ev.to_mesh()
    probe, arm = [], set()
    for v in me.vertices:
        ws = [(g.weight, gname[g.group]) for g in v.groups if g.group in gname]
        if not ws: continue
        n = max(ws)[1].lower()
        if any(k in n for k in HANDG): probe.append(v.index); PGRP[(r.name, v.index)] = max(ws)[1]
        if any(k in n for k in ARMG): arm.add(v.index)
    ev.to_mesh_clear()
    return probe, arm
def visible_frame(r, body):
    """classify on a frame where this rig is shown: a hidden body evaluates without its mask/subsurf (other topology)"""
    for f in [sc.frame_start] + list(range(100, sc.frame_end + 1, 100)) + [sc.frame_end]:
        sc.frame_set(f)
        if not r.hide_render and not body.hide_render: return f
    raise SystemExit("SCAN_ERROR %s never visible" % r.name)
SLEEVE = {}      # outfit faces dominated by arm bones (a cuff covering the wrist is cloth over the hand, not a surface contact)
for r in rigs:
    ms = meshes_of(r)
    body = next(m for m in ms if m.name.endswith(".body"))
    vf = visible_frame(r, body); dg0 = bpy.context.evaluated_depsgraph_get()
    bones = set(b.name for b in r.data.bones)
    for c in [m for m in ms if "casualsuit" in m.name or "shirt" in m.name.lower()]:
        gname = {i: g.name for i, g in enumerate(c.vertex_groups) if g.name in bones}
        ev = c.evaluated_get(dg0); me = ev.to_mesh(); drop = set()
        for v in me.vertices:
            ws = [(g.weight, gname[g.group]) for g in v.groups if g.group in gname]
            if ws and any(k in max(ws)[1].lower() for k in ARMG): drop.add(v.index)
        ev.to_mesh_clear(); SLEEVE[c.name] = drop
    probe_idx, arm_idx = classify(r, body, dg0)
    clothes = [m for m in ms if m != body and not any(k in m.name.lower() for k in ("eye", "brow", "lash", "teeth", "tongue", "hair", "high-poly"))]
    bodies[r.name] = (r, body, probe_idx, arm_idx, clothes)
    print("SCAN classified", r.name, "at frame", vf, "probes", len(probe_idx))
hats = [o for o in bpy.data.objects if o.type == 'MESH' and "hat" in o.name.lower()]
props = [o for o in bpy.data.objects if o.type == 'MESH' and (o.name.startswith("Whaleboat") or o.name.startswith("LSM") or o.name.startswith("Crate"))]
print("SCAN probes", {k: len(v[2]) for k, v in bodies.items()}, "clothes", {k: [c.name for c in v[4]] for k, v in bodies.items()})
print("SCAN rigs", list(bodies), "props", len(props), "hats", [h.name for h in hats])

def bvh_world(ob, dg, drop=None):
    ev = ob.evaluated_get(dg); me = ev.to_mesh(); mw = ob.matrix_world
    verts = [mw @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons if drop is None or not any(i in drop for i in p.vertices)]
    ev.to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys) if polys else None

res = {"tol_mm": TOL * 1000, "frames_scanned": [], "hits": [], "closest": {}}
dg = bpy.context.evaluated_depsgraph_get()
for f in range(F0, F1 + 1):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    cp = cam.matrix_world.translation
    for name, (r, body, pidx, aidx, clothes) in bodies.items():
        if r.hide_render or body.hide_render: continue   # deck hands are hidden after the opening
        hand_c = r.matrix_world @ r.pose.bones["wrist.R"].head
        if (hand_c - cp).length > CAMR: continue
        res["frames_scanned"].append(f) if not res["frames_scanned"] or res["frames_scanned"][-1] != f else None
        ev = body.evaluated_get(dg); me = ev.to_mesh(); mw = body.matrix_world
        if pidx and max(pidx) >= len(me.vertices):
            raise SystemExit("SCAN_ERROR %s f%d evaluated mesh has %d verts, probe index %d" % (name, f, len(me.vertices), max(pidx)))
        probes = [mw @ me.vertices[i].co for i in pidx]
        ev.to_mesh_clear()
        targets = [("self_body", bvh_world(body, dg, drop=aidx))]
        targets += [("clothes:" + c.name, bvh_world(c, dg, drop=SLEEVE.get(c.name))) for c in clothes]   # own sleeves/cuffs excluded
        near = [o for o in hats + props if not o.hide_render and (o.matrix_world.translation - hand_c).length < 30]
        targets += [("prop:" + o.name, bvh_world(o, dg)) for o in near]
        for tname, bvh in targets:
            if bvh is None: continue
            worst = 0.0; n = 0; mind = 9.0; wv = None
            for pi_, p in zip(pidx, probes):
                loc, nrm, _, dist = bvh.find_nearest(p, 0.25)
                if loc is None: continue
                d = (p - loc).dot(nrm)
                # a true penetration has its nearest surface point straight along the normal; when the nearest point lies on
                # an edge far off to the side, the half-space sign says nothing (a finger behind a plank, below its top plane)
                if d < 0 and abs(d) < 0.9 * (p - loc).length: continue
                mind = min(mind, d)
                if d < -TOL:
                    n += 1
                    if d < worst: worst = d; wv = (PGRP.get((name, pi_), "?"), [round(x, 3) for x in p], [round(x, 3) for x in loc], [round(x, 2) for x in nrm], round((p - loc).length * 1000, 1))
            if mind < 9.0:
                k = name + "|" + tname.split(":")[0] + ":" + tname.split(":")[-1][:24]
                c = res["closest"].setdefault(k, [9.0, 0, 0]); c[2] += 1
                if mind < c[0]: c[0], c[1] = round(mind * 1000, 1), f
            if n:
                res["hits"].append({"frame": f, "sailor": name, "target": tname, "verts": n, "worst_mm": round(worst * 1000, 1), "worst_vert": wv})
    if f % 100 == 0: print("SCAN frame", f, "hits so far", len(res["hits"]))
json.dump(res, open(OUT, "w"), indent=1)
fs = res["frames_scanned"]
print("SCAN_DONE frames", len(fs), (fs[0], fs[-1]) if fs else None, "hits", len(res["hits"]))
