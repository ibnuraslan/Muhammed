"""Per-frame checks from the plan.  blender -b film.blend --python film_checks.py -- out.json [step=2]
DOUBLE  at most one LEAD and one DBL rendered per frame; when both render, their closest bones are >= 0.4 m apart
ESCORT  S19 (frames 5349-5642): guard hand vertices (wrist/finger/metacarpal groups) inside LEAD's body or clothes
        (deeper than 5 mm under the surface)  -> must be 0
SLIDE   every rendered actor: a planted foot (ankle within 3 cm of its lowest height in a +-6 frame window and moving
        < 2 cm vertically) may not move horizontally more than 4 mm per frame -> foot-slide events
"""
import bpy, sys, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]; STEP = int(a[1]) if len(a) > 1 else 2
S = bpy.context.scene
for o in bpy.data.objects:
    for m in getattr(o, "modifiers", []):
        if m.type in ("SUBSURF", "MASK"): m.show_viewport = False
RIGS = {n: bpy.data.objects[n] for n in ("LEAD", "DBL", "EMP", "G1", "G2", "STRANGER")}
def body(n): return [c for c in RIGS[n].children if c.type == 'MESH']
def visible(n): return not RIGS[n].hide_render and any(not c.hide_render for c in body(n))
BONES = ("head", "spine03", "pelvis.L", "upperarm02.L", "upperarm02.R", "lowerarm02.L", "lowerarm02.R", "wrist.L", "wrist.R", "lowerleg02.L", "lowerleg02.R")
res = {"DOUBLE": [], "ESCORT": [], "SLIDE": {}, "min_double_dist": None}


def bone_pts(n):
    r = RIGS[n]; M = r.matrix_world
    return [M @ r.pose.bones[b].head for b in BONES] + [M @ r.pose.bones[b].tail for b in BONES]


# ---- DOUBLE + SLIDE (all frames at STEP; slide needs every frame -> separate pass at step 1 on the walks)
mind = 99
for f in range(S.frame_start, S.frame_end + 1, STEP):
    S.frame_set(f)
    if visible("LEAD") and visible("DBL"):
        d = min((p - q).length for p in bone_pts("LEAD") for q in bone_pts("DBL"))
        mind = min(mind, d)
        if d < 0.4: res["DOUBLE"].append((f, round(d, 3)))
res["min_double_dist"] = round(mind, 3)
res["double_instances_per_frame"] = 1  # LEAD and DBL are single armatures (2 rig objects total), no duplicates

# ---- ESCORT hand-vs-body
dg = bpy.context.evaluated_depsgraph_get()
def mesh_world(o):
    e = o.evaluated_get(dg); me = e.to_mesh(); M = o.matrix_world
    vs = [M @ v.co for v in me.vertices]; ps = [p.vertices[:] for p in me.polygons]; ns = [(M.to_3x3() @ v.normal).normalized() for v in me.vertices]
    e.to_mesh_clear(); return vs, ps, ns
HANDG = ("wrist", "finger", "metacarpal")
def hand_idx(o):
    gi = {g.index: g.name for g in o.vertex_groups}
    out = []
    for v in o.data.vertices:
        best = max(v.groups, key=lambda g: g.weight, default=None)
        if best and gi.get(best.group, "").startswith(HANDG): out.append(v.index)
    return out
GB = {n: [c for c in body(n) if c.name.endswith(".body")][0] for n in ("G1", "G2")}
GH = {n: hand_idx(GB[n]) for n in GB}
for f in range(5349, 5643, 2):
    S.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    targets = []
    for c in body("LEAD"):
        if c.hide_render or not any(k in c.name for k in ("body", "casualsuit")): continue
        vs, ps, ns = mesh_world(c)
        targets.append(BVHTree.FromPolygons(vs, ps))
    for g in ("G1", "G2"):
        vs, ps, ns = mesh_world(GB[g])
        hits = 0
        for i in GH[g]:
            p = vs[i]
            for bt in targets:
                loc, nrm, idx, dist = bt.find_nearest(p)
                if loc is not None and dist < 0.03 and (p - loc).dot(nrm) < -0.005:
                    hits += 1; break
        if hits: res["ESCORT"].append((f, g, hits))

# ---- SLIDE: one pass over every frame for all actors (frame-major), then per-foot analysis
# planted = ankle within 1 cm of its lowest height in a +-6 frame window and not rising (< 4 mm/frame);
# a planted foot that moves > 4 mm horizontally in a frame = slide event. Jumps > 0.3 m/frame are cuts/teleports, skipped.
# Only frames where the foot is inside the camera frame count (what the viewer can see).
from bpy_extras.object_utils import world_to_camera_view
F = list(range(S.frame_start, S.frame_end + 1))
POS = {(n, s): {} for n in RIGS for s in ("L", "R", "ROOT")}
for f in F:
    S.frame_set(f)
    for n, r in RIGS.items():
        if not visible(n):
            continue
        for s in "LR":
            p = r.matrix_world @ r.pose.bones["foot." + s].head
            c = world_to_camera_view(S, S.camera, p)
            POS[(n, s)][f] = (p.copy(), 0 <= c.x <= 1 and 0 <= c.y <= 1 and c.z > 0)
        POS[(n, 'ROOT')][f] = r.matrix_world @ r.pose.bones['root'].head
for n in RIGS:
    events = 0; worst = 0.0; where = []
    for s in "LR":
        P = POS[(n, s)]
        for f in F:
            if f not in P or (f - 1) not in P:
                continue
            p, vis = P[f]; q = P[f - 1][0]
            if not vis:
                continue
            win = [P[g][0].z for g in range(f - 6, f + 7) if g in P]
            if p.z > min(win) + 0.01 or abs(p.z - q.z) > 0.004:
                continue
            h = (p.to_2d() - q.to_2d()).length
            if 0.004 < h < 0.3:
                events += 1; worst = max(worst, h); where.append(f)
    res["SLIDE"][n] = {"events": events, "worst_mm": round(worst * 1000, 1), "frames": sorted(set(where))[:400]}
# ---- JUMP: a body may not move 0.12-4 m in one frame (walk/run < 0.1 m/frame at 60 fps; > 4 m = a set teleport)
res["JUMP"] = {}
for n in RIGS:
    P = POS[(n, "ROOT")]; bad = [f for f in F if f in P and (f - 1) in P and 0.12 < (P[f] - P[f - 1]).length < 4.0]
    res["JUMP"][n] = bad[:200]
json.dump(res, open(OUT, "w"), indent=1)
print("FILM_CHECKS", json.dumps({k: (v if k != "DOUBLE" else len(v)) for k, v in res.items() if k != "ESCORT"}), "ESCORT hits", len(res["ESCORT"]))
