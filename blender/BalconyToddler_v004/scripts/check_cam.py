"""Per-frame camera audit for CAM_Film (BalconyToddler v004).
blender -b film.blend --python check_cam.py -- report.json [step=1] [f0] [f1]
Per frame: which people are visible (head/body points in frame and unoccluded), lens clearance
(ray grid, nearest hit), camera turn (deg/frame) and travel (m/frame). Pops: any character bone or
animated prop that jumps > 8 cm in one frame while visible in the frame before or after.
"""
import bpy, sys, json, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
A = sys.argv[sys.argv.index("--") + 1:]
rep = A[0]; step = int(A[1]) if len(A) > 1 else 1
sc = bpy.context.scene; cam = sc.camera
f0 = int(A[2]) if len(A) > 2 else sc.frame_start; f1 = int(A[3]) if len(A) > 3 else sc.frame_end
arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
BONES = ['head', 'spine03', 'spine05', 'wrist.L', 'wrist.R', 'foot.L', 'foot.R', 'lowerleg01.L', 'lowerleg01.R']
props = [bpy.data.objects[n] for n in ('ChairCarry', 'ChairTop', 'Table', 'ChairStep') if n in bpy.data.objects]
def char_of(o):
    while o is not None:
        if o.type == 'ARMATURE': return o.name
        o = o.parent
    return None
def visible(dg, P, owner_name, campos):
    v = world_to_camera_view(sc, cam, P)
    if not (0.0 <= v.x <= 1.0 and 0.0 <= v.y <= 1.0 and v.z > 0.05): return False
    d = P - campos; dist = d.length
    hit, loc, nor, idx, ob, mat = sc.ray_cast(dg, campos, d.normalized(), distance=dist + 0.2)
    if not hit: return True
    if (loc - campos).length >= dist - 0.10: return True
    return char_of(ob.original if hasattr(ob, 'original') else ob) == owner_name or (ob.name == owner_name)
out = []; prev = None
for f in range(f0, f1 + 1, step):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    M = cam.matrix_world; C = M.translation.copy()
    fw = (M.to_3x3() @ Vector((0, 0, -1))).normalized()
    pts = {}
    for a in arms:
        pts[a.name] = [(a.matrix_world @ a.pose.bones[b].head).copy() for b in BONES if b in a.pose.bones]
    for p in props: pts[p.name] = [p.matrix_world.translation.copy()]
    vis = {}
    for n, L in pts.items():
        k = sum(1 for P in L if visible(dg, P, n, C))
        headv = n in [a.name for a in arms] and visible(dg, L[0], n, C)
        vis[n] = (k, headv)
    # lens clearance: 7x11 ray grid through the frame
    cd = cam.data; frame = cd.view_frame(scene=sc); mnd = 99; mno = ""
    for i in range(7):
        for j in range(11):
            u, w = i / 6.0, j / 10.0
            loc = (frame[2].lerp(frame[1], u)).lerp(frame[3].lerp(frame[0], u), w)  # local plane
            dirw = (M.to_3x3() @ loc).normalized()
            hit, L2, nn, ii, ob, mm = sc.ray_cast(dg, C, dirw, distance=50)
            if hit and (L2 - C).length < mnd: mnd = (L2 - C).length; mno = ob.name
    rec = dict(f=f, C=list(C), fw=list(fw), lens=cd.lens, vis={n: v for n, v in vis.items() if v[0]}, clear=round(mnd, 3), clear_obj=mno,
               people=[n for n, v in vis.items() if n in [a.name for a in arms] and (v[1] or v[0] >= 2)])
    if prev:
        rec["turn"] = round(math.degrees(fw.angle(Vector(prev["fw"]))), 2); rec["move"] = round((C - Vector(prev["C"])).length, 3)
        jumps = []
        for n, L in pts.items():
            for idx, P in enumerate(L):
                Q = Vector(prev["pts"][n][idx]); dj = (P - Q).length
                if dj > 0.08 and (n in prev["vis"] or n in rec["vis"]):
                    jumps.append((n, idx, round(dj, 2)))
        rec["pops"] = jumps
    rec["pts"] = {n: [list(P) for P in L] for n, L in pts.items()}
    out.append(rec); prev = rec
for r in out: r.pop("pts", None)
json.dump(out, open(rep, "w"))
# summary
noper = []; run = 0; best = (0, 0)
for r in out:
    if r["people"]: run = 0
    else:
        run += step
        if run > best[0]: best = (run, r["f"])
print("SUMMARY longest no-person run frames", best)
print("SUMMARY pops", [(r["f"], r["pops"][:4]) for r in out if r.get("pops")][:60])
print("SUMMARY clearance<0.35", [(r["f"], r["clear"], r["clear_obj"]) for r in out if r["clear"] < 0.35][:60])
print("SUMMARY turn>6deg/frame", [(r["f"], r.get("turn")) for r in out if r.get("turn", 0) > 6][:80])
