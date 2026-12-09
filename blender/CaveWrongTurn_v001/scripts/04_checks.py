"""CaveWrongTurn checks (film-specific, complements the pipeline scripts).
blender -b film.blend --python 04_checks.py -- out.json [step=4]
ROCK   : evaluated body / suit / shoe / helmet vertices of each visible character deeper than 2 cm inside the rock
         (ROCK_Back always; ROCK_Front while it is shown and not moved), counted only if the camera can see the point.
BODY   : vertices of one character deeper than 2 cm inside another character's body or suit.
LENS   : nearest geometry along a 9x15 ray grid from the camera (< 0.08 m = something at the lens).
"""
import bpy, sys, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index("--") + 1:]; OUT = a[0]; STEP = int(a[1]) if len(a) > 1 else 4
sc = bpy.context.scene; O = bpy.data.objects; cam = sc.camera
RIGS = [o for o in O if o.type == 'ARMATURE']
def shown(o): return not o.hide_render and o.visible_get()
def ev_mesh(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh(); M = o.matrix_world
    vs = [M @ v.co for v in me.vertices]; fs = [p.vertices[:] for p in me.polygons]; e.to_mesh_clear(); return vs, fs
def inside(bvh, p, depth=0.02):
    loc, nrm, idx, d = bvh.find_nearest(p, 0.5)
    if loc is None: return False
    return (p - loc).dot(nrm) < 0 and d > depth
def visible(p):
    c = world_to_camera_view(sc, cam, p)
    return 0 <= c.x <= 1 and 0 <= c.y <= 1 and c.z > 0
res = {"ROCK": {}, "BODY": {}, "LENS": {}}
rock_static = {}
for f in range(sc.frame_start, sc.frame_end + 1, STEP):
    sc.frame_set(f)
    rocks = []
    for rn in ("ROCK_Back", "ROCK_Front"):
        r = O[rn]
        if shown(r):
            vs, fs = ev_mesh(r); rocks.append(BVHTree.FromPolygons(vs, fs))
    chars = {}
    for rg in RIGS:
        if not shown(rg): continue
        parts = [c for c in rg.children if c.type == 'MESH' and shown(c) and any(k in c.name for k in (".body", "casualsuit", "shoes", "Helmet"))]
        pts = []; bv = []
        for c in parts:
            vs, fs = ev_mesh(c); pts += vs[::3]
            if ".body" in c.name or "casualsuit" in c.name: bv.append(BVHTree.FromPolygons(vs, fs))
        chars[rg.name] = (pts, bv)
    for nm, (pts, bv) in chars.items():
        n = sum(1 for p in pts if visible(p) and any(inside(b, p) for b in rocks))
        if n: res["ROCK"].setdefault(nm, []).append((f, n))
        for nm2, (pts2, bv2) in chars.items():
            if nm2 == nm: continue
            n2 = sum(1 for p in pts if visible(p) and any(inside(b, p) for b in bv2))
            if n2: res["BODY"].setdefault(nm + ">" + nm2, []).append((f, n2))
    dg = bpy.context.evaluated_depsgraph_get(); M = cam.matrix_world; fr = cam.data.view_frame(scene=sc)
    near = 99.0
    for i in range(9):
        for j in range(15):
            u, v = i / 8.0, j / 14.0
            p = fr[2] + (fr[1] - fr[2]) * u + (fr[3] - fr[2]) * v
            d = (M.to_3x3() @ p).normalized()
            hit = sc.ray_cast(dg, M.translation, d, distance=0.5)
            if hit[0] and shown(hit[4]): near = min(near, (hit[1] - M.translation).length)
    if near < 0.08: res["LENS"][f] = round(near, 3)
json.dump(res, open(OUT, "w"), indent=0)
for k, v in res.items():
    print("CHK", k, {kk: (len(vv), vv[:12]) for kk, vv in v.items()} if isinstance(v, dict) and k != "LENS" else v)
