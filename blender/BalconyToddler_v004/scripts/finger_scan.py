"""FINGER SCAN (director rule): a fingertip that touches a surface must sit 0-3 mm above it, never inside.
blender -b film.blend --python finger_scan.py -- out.json [step=1] [f0] [f1] [chars=a,b]
For every frame, character (not parked) and finger: the distal-phalanx skin of the RENDER surface
(armature + clothes masks + subsurf level 1, i.e. what renders) is measured against
every other surface near the hand: set, props, other characters' skin and clothes, and the character's
own clothes (hands on knees, thighs). Signed distance from the closest face (+ outside, - inside).
Per finger tip: dmin < 0      -> INSIDE  (fail)
                0 <= dmin <= 3 mm -> CONTACT ok
                3 mm < dmin < 8 mm -> NEAR (looks like a touch but floats: fail if a contact is intended)
"""
import bpy, sys, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]
OUT = A[0]; STEP = int(A[1]) if len(A) > 1 else 1
sc = bpy.context.scene
F0 = int(A[2]) if len(A) > 2 else sc.frame_start; F1 = int(A[3]) if len(A) > 3 else sc.frame_end
ONLY = A[4].split(",") if len(A) > 4 else None
arms = [o for o in bpy.data.objects if o.type == 'ARMATURE' and (ONLY is None or o.name in ONLY)]
def char_of(o):
    while o is not None:
        if o.type == 'ARMATURE': return o
        o = o.parent
# scan setup: masks off, subsurf at render level on every character mesh
saved = []
for o in bpy.data.objects:
    if o.type == 'MESH' and char_of(o) is not None:
        for m in o.modifiers:
            if m.type == 'SUBSURF': saved.append((m, 'levels', m.levels)); m.levels = m.render_levels
dg = bpy.context.evaluated_depsgraph_get()
FING = [("finger%d-3.%s" % (i, s)) for s in "LR" for i in range(1, 6)]
# static / rigid meshes: local BVH once, queried through the object matrix
rigid = {}
for o in bpy.data.objects:
    if o.type != 'MESH' or char_of(o) is not None or o.hide_render: continue
    if o.name.startswith('PH_') or 'Proxy' in o.name: continue
    if o.name.startswith(('Logo_',)): continue
    me = o.evaluated_get(dg).to_mesh()
    if len(me.polygons) == 0: o.evaluated_get(dg).to_mesh_clear(); continue
    bvh = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    rigid[o.name] = (o, bvh); o.evaluated_get(dg).to_mesh_clear()
print("[scan] rigid surfaces", len(rigid))
def sd_bvh(bvh, P):
    loc, nor, idx, d = bvh.find_nearest(P, 0.06)
    if loc is None: return None
    s = (P - loc).dot(nor)
    return d if s >= 0 else -d
res = []
for f in range(F0, F1 + 1, STEP):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    # deformed character meshes this frame
    defo = {}
    for a in [o for o in bpy.data.objects if o.type == 'ARMATURE']:
        if (a.matrix_world @ a.pose.bones['root'].head).x > 20: continue      # parked off-set
        for ch in a.children:
            if ch.type != 'MESH' or ch.hide_render: continue
            if any(k in ch.name for k in ('eyebrow', 'eyelash', 'teeth', 'tongue', 'high-poly')): continue
            ev = ch.evaluated_get(dg); me = ev.to_mesh(); M = ch.matrix_world
            verts = [M @ v.co for v in me.vertices]
            entry = dict(char=a.name, verts=verts, polys=[tuple(p.vertices) for p in me.polygons])
            if ch.name.endswith('.body'):
                gi = {g.index: g.name for g in ch.vertex_groups}
                tips = {fn: [] for fn in FING}
                for v in me.vertices:
                    for g in v.groups:
                        nm = gi.get(g.group)
                        if nm in tips and g.weight > 0.5: tips[nm].append(v.index)
                entry["tips"] = tips
            defo[ch.name] = entry; ev.to_mesh_clear()
    for a in arms:
        if (a.matrix_world @ a.pose.bones['root'].head).x > 20: continue
        body = defo.get(a.name + ".body")
        if not body: continue
        for fn, idxs in body["tips"].items():
            if not idxs: continue
            pts = [body["verts"][i] for i in idxs]
            c = sum(pts, Vector()) / len(pts)
            best = (1.0, None, None)
            # rigid surfaces near the fingertip
            for name, (o, bvh) in rigid.items():
                bb = [o.matrix_world @ Vector(k) for k in o.bound_box]
                if any(c[i] < min(q[i] for q in bb) - 0.05 or c[i] > max(q[i] for q in bb) + 0.05 for i in range(3)): continue
                Mi = o.matrix_world.inverted()
                lc = Mi @ c
                loc, nor, ii, d = bvh.find_nearest(lc, 0.05 / max(o.matrix_world.to_scale()))
                if loc is None: continue
                for P in pts:
                    s = sd_bvh(bvh, Mi @ P)
                    if s is None: continue
                    s *= max(o.matrix_world.to_scale())
                    if s < best[0]: best = (s, name, P)
            # deforming meshes (other characters; own clothes, not own skin)
            wrist = a.matrix_world @ a.pose.bones["wrist." + fn[-1]].head
            for name, e in defo.items():
                if name == a.name + ".body": continue
                own = e["char"] == a.name
                if not any((v - c).length < 0.06 for v in e["verts"][::7]): continue
                if "bvh" not in e: e["bvh"] = BVHTree.FromPolygons(e["verts"], e["polys"])
                for P in pts:
                    if own:
                        loc_ = e["bvh"].find_nearest(P, 0.06)[0]
                        # own sleeve cuff around the wrist: an open cloth edge, the sign test is meaningless there
                        if loc_ is not None and (loc_ - wrist).length < 0.10: continue
                    s = sd_bvh(e["bvh"], P)
                    if s is not None and s < best[0]: best = (s, name, P)
            if best[1] is not None and best[0] < 0.008:
                res.append(dict(f=f, char=a.name, finger=fn, d_mm=round(best[0] * 1000, 2), surf=best[1], p=list(best[2])))
    if f % 50 == 0: print("[scan] frame", f, "records", len(res), flush=True)
for m, attr, v in saved: setattr(m, attr, v)
json.dump(res, open(OUT, "w"))
ins = [r for r in res if r["d_mm"] < 0]; near = [r for r in res if 3 < r["d_mm"] < 8]; ok = [r for r in res if 0 <= r["d_mm"] <= 3]
print("[scan] DONE frames %d-%d step %d: contact-ok %d, INSIDE %d, NEAR(3-8mm) %d" % (F0, F1, STEP, len(ok), len(ins), len(near)))
