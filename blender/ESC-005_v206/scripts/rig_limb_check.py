"""(ESC-005: all rigged bodies, plus body-vs-body between characters) Cast-rig (Mixamo bones) limb check: arm/hand vertices inside the torso/head/legs, left arm vs right arm, and hand
vertices inside listed props.  blender -b film.blend --python rig_limb_check.py -- OUT.json STEP [Prop1,Prop2,...]
A probe vertex counts as inside when it lies >= 2 cm under the target surface (closest point + normal test on a BVH of
the target region). Only frames where the body is in the camera frustum are counted. Writes per-frame hits and ranges."""
import bpy, sys, json, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index('--') + 1:]
OUT, STEP = a[0], int(a[1]); PROPS = a[2].split(',') if len(a) > 2 and a[2] else []
F0, F1 = (int(x) for x in a[3].split('-')) if len(a) > 3 else (None, None)
sc = bpy.context.scene; cam = sc.camera
BODIES = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.split('.')[0] in ('Main_Body', 'Woman_Body', 'Second_Body', 'Older_Body')]
hits = {}; frames = list(range(F0 or sc.frame_start, (F1 or sc.frame_end) + 1, STEP))
def body_check(body):
    P = 'mixamorig:'
    def region(name):
        n = name.replace(P, '')
        if any(k in n for k in ('Hand', 'ForeArm')): return 'L_arm' if n.startswith('Left') else 'R_arm'
        if n.startswith(('LeftArm', 'RightArm')): return 'L_up' if n.startswith('Left') else 'R_up'
        if any(k in n for k in ('Spine', 'Hips', 'Neck', 'Head', 'Jaw')): return 'torso'
        if any(k in n for k in ('UpLeg', 'Leg', 'Foot', 'Toe')): return 'legs'
        return 'other'
    gi = {g.index: region(g.name) for g in body.vertex_groups}
    vreg = []
    for v in body.data.vertices:
        bones = [g for g in v.groups if body.vertex_groups[g.group].name.startswith(P)]
        best = max(bones, key=lambda g: g.weight, default=None)
        vreg.append(gi.get(best.group, 'other') if best else 'other')
    def bvh_of(idx, verts, faces):
        vs = [verts[i] for i in range(len(verts))]
        fs = [f for f in faces if all(vreg[i] in idx for i in f)]
        return BVHTree.FromPolygons(vs, fs) if fs else None
    for f in frames:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        ev = body.evaluated_get(dg); me = ev.to_mesh()
        mw = body.matrix_world; verts = [mw @ v.co for v in me.vertices]; faces = [tuple(p.vertices) for p in me.polygons]
        ev.to_mesh_clear()
        vis = [v for v in verts[::50] if 0 < world_to_camera_view(sc, cam, v).z and 0 <= world_to_camera_view(sc, cam, v).x <= 1 and 0 <= world_to_camera_view(sc, cam, v).y <= 1]
        if not vis or body.hide_render: continue
        T = {'torso': bvh_of({'torso'}, verts, faces), 'legs': bvh_of({'legs'}, verts, faces),
             'L_arm': bvh_of({'L_arm'}, verts, faces), 'R_arm': bvh_of({'R_arm'}, verts, faces)}
        res = {}
        for side, other in (('L_arm', 'R_arm'), ('R_arm', 'L_arm')):
            probes = [verts[i] for i in range(0, len(verts), 3) if vreg[i] == side]
            for tname in ('torso', 'legs', other):
                t = T[tname]
                if t is None: continue
                n = 0
                for p in probes:
                    loc, nrm, idx, d = t.find_nearest(p, 0.06)
                    if loc is not None and (p - loc).dot(nrm) < -0.02: n += 1
                if n > 3: res[f'{side}>{tname}'] = n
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
            if n > 3: res[f'body>{pn}'] = n
        if res: hits.setdefault(f, {}).update({body.name + ':' + k: v for k, v in res.items()})
        if res: print('LC', body.name, f, res, flush=True)
    return
for b in BODIES: body_check(b)
ranges = []
for f in sorted(hits):
    if ranges and f - ranges[-1][1] <= STEP: ranges[-1][1] = f
    else: ranges.append([f, f])
json.dump({'step': STEP, 'frames_checked': len(frames), 'hits': hits, 'ranges': ranges}, open(OUT, 'w'), indent=1)
print('LIMB_DONE', len(hits), 'frames with hits; ranges', ranges)
