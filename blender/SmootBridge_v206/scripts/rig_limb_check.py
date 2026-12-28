"""(from C32 HighwayHouse_v201, generalised to several characters + a cross-character check) Cast-rig (Mixamo bones) limb check: arm/hand vertices inside the torso/head/legs, left arm vs right arm, and hand
vertices inside listed props.  blender -b film.blend --python rig_limb_check.py -- OUT.json STEP [Prop1,Prop2,...]
A probe vertex counts as inside when it lies >= 2 cm under the target surface (closest point + normal test on a BVH of
the target region). Only frames where the body is in the camera frustum are counted. Writes per-frame hits and ranges."""
import bpy, sys, json, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index('--') + 1:]
OUT, STEP = a[0], int(a[1]); PROPS = a[2].split(',') if len(a) > 2 and a[2] else []
BODIES = a[3].split(',') if len(a) > 3 else ['Main_Body']
sc = bpy.context.scene; cam = sc.camera
P = 'mixamorig:'
def region(name):
    n = name.replace(P, '')
    if any(k in n for k in ('Hand', 'ForeArm')): return 'L_arm' if n.startswith('Left') else 'R_arm'
    if n.startswith(('LeftArm', 'RightArm')): return 'L_up' if n.startswith('Left') else 'R_up'
    if any(k in n for k in ('Spine', 'Hips', 'Neck', 'Head', 'Jaw')): return 'torso'
    if any(k in n for k in ('UpLeg', 'Leg', 'Foot', 'Toe')): return 'legs'
    return 'other'
def prep(body):
    gi = {g.index: region(g.name) for g in body.vertex_groups}
    vr = []
    for v in body.data.vertices:
        bones = [g for g in v.groups if body.vertex_groups[g.group].name.startswith(P)]
        best = max(bones, key=lambda g: g.weight, default=None)
        vr.append(gi.get(best.group, 'other') if best else 'other')
    return vr
VREG = {n: prep(bpy.data.objects[n]) for n in BODIES}
def bvh_of(vreg, idx, verts, faces):
    fs = [f for f in faces if all(vreg[i] in idx for i in f)]
    return BVHTree.FromPolygons(verts, fs) if fs else None
def inview(v):
    c = world_to_camera_view(sc, cam, v); return 0 < c.z and 0 <= c.x <= 1 and 0 <= c.y <= 1
hits = {}; frames = list(range(sc.frame_start, sc.frame_end + 1, STEP))
if len(a) > 4:   # optional ranges 'a-b,c-d'
    frames = [f for r in a[4].split(',') for f in range(int(r.split('-')[0]), int(r.split('-')[1]) + 1, STEP)]
for f in frames:
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    G = {}
    for bn in BODIES:
        body = bpy.data.objects[bn]
        if body.hide_render: continue
        ev = body.evaluated_get(dg); me = ev.to_mesh()
        mw = body.matrix_world; verts = [mw @ v.co for v in me.vertices]; faces = [tuple(p.vertices) for p in me.polygons]
        ev.to_mesh_clear()
        if not any(inview(v) for v in verts[::50]): continue
        G[bn] = (verts, faces)
    res = {}
    for bn, (verts, faces) in G.items():
        vreg = VREG[bn]
        T = {k: bvh_of(vreg, {k}, verts, faces) for k in ('torso', 'legs', 'L_arm', 'R_arm')}
        for side, other in (('L_arm', 'R_arm'), ('R_arm', 'L_arm')):
            probes = [verts[i] for i in range(0, len(verts), 3) if vreg[i] == side]
            for tname in ('torso', 'legs', other):
                t = T[tname]
                if t is None: continue
                n = 0
                for p in probes:
                    loc, nrm, idx, d = t.find_nearest(p, 0.06)
                    if loc is not None and (p - loc).dot(nrm) < -0.02: n += 1
                if n > 3: res[f'{bn}:{side}>{tname}'] = n
        # cross-character: this body's arms/legs inside any other body
        for bn2, (v2, f2) in G.items():
            if bn2 == bn: continue
            t = BVHTree.FromPolygons(v2, f2); n = 0
            for i in range(0, len(verts), 4):
                if vreg[i] not in ('L_arm', 'R_arm', 'legs'): continue
                loc, nrm, idx, d = t.find_nearest(verts[i], 0.06)
                if loc is not None and (verts[i] - loc).dot(nrm) < -0.02: n += 1
            if n > 3: res[f'{bn}>{bn2}'] = n
        for pn in PROPS:
            o = bpy.data.objects.get(pn)
            if not o or o.hide_render or o.type != 'MESH': continue
            oe = o.evaluated_get(dg); pm = oe.to_mesh(); pv = [o.matrix_world @ v.co for v in pm.vertices]
            t = BVHTree.FromPolygons(pv, [tuple(p.vertices) for p in pm.polygons]); oe.to_mesh_clear()
            n = 0
            for i in range(0, len(verts), 3):
                if vreg[i] not in ('L_arm', 'R_arm', 'legs', 'torso'): continue
                loc, nrm, idx, d = t.find_nearest(verts[i], 0.06)
                if loc is not None and (verts[i] - loc).dot(nrm) < -0.02: n += 1
            if n > 3: res[f'{bn}>{pn}'] = n
    if res: hits[f] = res
    print('LC', f, res, flush=True)
ranges = []
for f in sorted(hits):
    if ranges and f - ranges[-1][1] <= STEP: ranges[-1][1] = f
    else: ranges.append([f, f])
json.dump({'step': STEP, 'frames_checked': len(frames), 'hits': hits, 'ranges': ranges}, open(OUT, 'w'), indent=1)
print('LIMB_DONE', len(hits), 'frames with hits; ranges', ranges)
