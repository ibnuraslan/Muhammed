"""SEATING RULE: body edges crossing seat surfaces on seated frames.
blender -b film.blend --python seat_cross.py -- out.json STEP JOB...   JOB = BODY:SEAT1+SEAT2:F0-F1
BODY = rig name (its mesh children are tested) or a mesh-name prefix (static seated extras, e.g. X_seated).
Seat objects include their mesh descendants. Prints SC lines; visible crossings must be 0."""
import bpy, sys, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index('--') + 1:]; OUT, STEP, JOBS = a[0], int(a[1]), a[2:]
sc = bpy.context.scene
for o in bpy.data.objects:
    for m in getattr(o, 'modifiers', []):
        if m.type in ('SUBSURF', 'MULTIRES'): m.show_viewport = False
def meshes(o): return [o] * (o.type == 'MESH') + [c for c in o.children_recursive if c.type == 'MESH']
def wm(o, dg):
    e = o.evaluated_get(dg); me = e.to_mesh(); mw = e.matrix_world
    vs = [mw @ v.co for v in me.vertices]; ps = [tuple(p.vertices) for p in me.polygons]; es = [tuple(x.vertices) for x in me.edges]
    e.to_mesh_clear(); return vs, ps, es
res = {}
for job in JOBS:
    body, seats, rng = job.split(':'); f0, f1 = map(int, rng.split('-'))
    if body in bpy.data.objects and bpy.data.objects[body].type == 'ARMATURE':
        B = [c for c in bpy.data.objects[body].children_recursive if c.type == 'MESH']
    else:
        B = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(body)]
    S = []
    for sn in seats.split('+'):
        S += [m for o in bpy.data.objects if o.name == sn or (sn.endswith('*') and o.name.startswith(sn[:-1])) for m in meshes(o)]
    tot = vtot = 0; worst = {}
    for f in list(range(f0, f1 + 1, STEP)) + [f1]:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); hits = 0; vh = 0
        trees = []
        for s in S:
            vs, ps, _ = wm(s, dg)
            if ps: trees.append((s.name, BVHTree.FromPolygons(vs, ps), Vector(map(min, *vs)) if len(vs) > 1 else vs[0], Vector(map(max, *vs)) if len(vs) > 1 else vs[0]))
        for b in B:
            vs, _, es = wm(b, dg)
            for sn, t, lo, hi in trees:
                near = [all(lo[k] - 0.03 <= p[k] <= hi[k] + 0.03 for k in range(3)) for p in vs]
                for i, j in es:
                    if not (near[i] or near[j]): continue
                    p, q = vs[i], vs[j]; d = q - p; L = d.length
                    if L < 1e-6: continue
                    loc = t.ray_cast(p, d / L, L)[0]
                    if loc is not None:
                        hits += 1; cv = world_to_camera_view(sc, sc.camera, loc)
                        if 0 <= cv.x <= 1 and 0 <= cv.y <= 1 and cv.z > 0: vh += 1
                        k = b.name + '|' + sn; worst[k] = worst.get(k, 0) + 1
        tot += hits; vtot += vh
        if hits: res.setdefault(job, {})[f] = [hits, vh]
    print('SC', job, 'crossings', tot, 'visible', vtot, sorted(worst.items(), key=lambda x: -x[1])[:6], flush=True)
json.dump(res, open(OUT, 'w'), indent=0); print('SC_DONE')
