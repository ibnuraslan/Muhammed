"""Body checks for the hand-built cast rigs (the pipeline's clip_scan/limb_check/body_prop_cross expect MPFB bone
and vertex-group names, so this ports their tests to these rigs).
blender -b film.blend --python 04_checks.py -- out.json [step=4] [depth_cm=1.5]

Per sampled frame, only for characters visible in the shot camera:
  ARMBODY   forearm/hand vertices deeper than depth under the same character's torso/head/leg surface (arm through body)
  ARMARM    left forearm/hand vertices inside the right arm/hand and vice versa (crossed / interpenetrating arms)
  OTHER     forearm/hand vertices inside the other character's body
  PROP      body vertices inside a solid prop (table, chair, door leaf, picture frame, cheque, car body outside S10)
  PIPE      head/torso vertices outside the tunnel pipe radius while inside the pipe's length (head through the pipe wall)
Hits are reported as frame ranges with counts. Visible hits must be 0, or listed with a reason."""
import bpy, sys, json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index('--')+1:]
OUT = a[0]; STEP = int(a[1]) if len(a) > 1 else 4; DEPTH = (float(a[2]) if len(a) > 2 else 1.5)/100
F0 = int(a[3]) if len(a) > 3 else None; F1 = int(a[4]) if len(a) > 4 else None
sc = bpy.context.scene
CH = [('leo', bpy.data.objects['leo']), ('benny', bpy.data.objects['benny'])]
ARM_L = ('forearm.L', 'hand.L'); ARM_R = ('forearm.R', 'hand.R')
BODY = ('hips', 'spine', 'chest', 'neck', 'head', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R')
def dominant(o):
    names = {g.index: g.name for g in o.vertex_groups}; dom = np.full(len(o.data.vertices), '', dtype=object)
    for v in o.data.vertices:
        if v.groups:
            g = max(v.groups, key=lambda x: x.weight); dom[v.index] = names[g.group]
    return dom
DOM = {n: dominant(o) for n, o in CH}
def tri_faces(o):
    out = []
    for p in o.data.polygons:
        vs = p.vertices[:]
        for k in range(1, len(vs)-1): out.append((vs[0], vs[k], vs[k+1]))
    return np.array(out)
TRI = {n: tri_faces(o) for n, o in CH}
def sub_bvh(co, tris, dom, keep):
    m = np.isin(dom, keep); ft = tris[m[tris].all(1)]
    return BVHTree.FromPolygons([tuple(c) for c in co], [tuple(f) for f in ft]) if len(ft) else None
def inside(bvh, pts, depth):
    c = 0
    for p in pts:
        r = bvh.find_nearest(Vector(p), 0.25)
        if r[0] is not None and (Vector(p)-r[0]).dot(r[1]) < -depth: c += 1
    return c
def visible(cam, co):
    s = co[::400]; n = 0
    for p in s:
        v = world_to_camera_view(sc, cam, Vector(p))
        if 0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0: n += 1
    return n > 3
PROPS = [o for o in bpy.data.objects if o.name in ('Cheque', 'K_frame')]
def prop_meshes():
    """solid props as world-space BVHs (collection instances expanded)"""
    dg = bpy.context.evaluated_depsgraph_get(); out = []
    for inst in dg.object_instances:
        ob = inst.object; par = inst.parent.name if inst.parent else ob.name
        if ob.type != 'MESH': continue
        if not any(par.startswith(k) for k in ('K_table', 'K_chair', 'HeroCar', 'K_frame')) and not ob.name.startswith(('Object_33', 'Object_34')): continue
        me = ob.to_mesh(); mw = inst.matrix_world
        vs = [mw @ v.co for v in me.vertices]; fs = [tuple(p.vertices) for p in me.polygons]
        out.append((par, BVHTree.FromPolygons(vs, fs))); ob.to_mesh_clear()
    return out
hits = {}
def add(kind, f, n):
    if n: hits.setdefault(kind, []).append((f, n))
for f in range(F0 or sc.frame_start, (F1 or sc.frame_end)+1, STEP):
    sc.frame_set(f); cam = sc.camera
    for mk in sorted(sc.timeline_markers, key=lambda m: m.frame):
        if mk.frame <= f and mk.camera: cam = mk.camera
    dg = bpy.context.evaluated_depsgraph_get()
    cos = {}
    for n, o in CH:
        if o.hide_render: continue
        e = o.evaluated_get(dg); me = e.to_mesh(); mw = np.array(e.matrix_world)
        co = np.array([v.co for v in me.vertices]) @ mw[:3, :3].T + mw[:3, 3]; e.to_mesh_clear()
        if not visible(cam, co): continue
        cos[n] = co
    for n, co in cos.items():
        dom = DOM[n]; tris = TRI[n]
        body = sub_bvh(co, tris, dom, BODY)
        pl = co[np.isin(dom, ARM_L)][::6]; pr = co[np.isin(dom, ARM_R)][::6]
        if body is not None: add(f'ARMBODY|{n}', f, inside(body, np.vstack([pl, pr]), DEPTH))
        bl = sub_bvh(co, tris, dom, ARM_L); br = sub_bvh(co, tris, dom, ARM_R)
        if bl and br: add(f'ARMARM|{n}', f, inside(br, pl, DEPTH) + inside(bl, pr, DEPTH))
        for m, co2 in cos.items():
            if m == n: continue
            ob = sub_bvh(co2, TRI[m], DOM[m], BODY + ARM_L + ARM_R + ('upperarm.L', 'upperarm.R', 'foot.L', 'foot.R'))
            if ob: add(f'OTHER|{n}>{m}', f, inside(ob, np.vstack([pl, pr]), DEPTH))
        # props
        if not (2163 <= f <= 2543):
            for pn, bv in prop_meshes():
                add(f'PROP|{n}|{pn}', f, inside(bv, co[::8], DEPTH*2))
        # tunnel pipe (S5 / S9): axis x=-4.46, z=0.78, r=0.98, y in [-48.0, -17.3]
        if 917 <= f <= 1214 or 1890 <= f <= 2162:
            up = co[np.isin(dom, ('head', 'neck', 'chest'))][::10]
            inpipe = (up[:, 1] < -17.4) & (up[:, 1] > -47.9)
            rr = np.hypot(up[inpipe, 0]+4.46, up[inpipe, 2]-0.78)
            add(f'PIPE|{n}', f, int((rr > 0.98).sum()))
def ranges(lst):
    out = []
    for f, c in lst:
        if out and f - out[-1][1] <= STEP: out[-1][1] = f; out[-1][2] = max(out[-1][2], c)
        else: out.append([f, f, c])
    return out
res = {k: ranges(v) for k, v in hits.items()}
json.dump(res, open(OUT, 'w'), indent=1)
print('CHECKS_DONE')
for k, v in res.items(): print('HIT', k, v)
if not res: print('ALL CLEAR')
