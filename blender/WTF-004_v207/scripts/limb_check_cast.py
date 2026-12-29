"""Cast-rig limb check for BOTH characters (adapted from C32 rig_limb_check.py; Mixamo bones; WOMAN's arms live in her shirt).
blender -b film.blend --python limb_check_cast.py -- OUT.json STEP [Prop1,Prop2,...]
Per frame (every STEP, only when the character is on camera): arm/hand points >= 2 cm inside own torso / legs / other arm,
inside the OTHER character's body, and body points inside listed props. Writes per-frame hits + ranges."""
import bpy, sys, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index('--') + 1:]
OUT, STEP = a[0], int(a[1]); PROPS = a[2].split(',') if len(a) > 2 and a[2] else []
sc = bpy.context.scene; cam = sc.camera; OB = bpy.data.objects
P = 'mixamorig:'
def region(name):
    n = name.replace(P, '')
    if any(k in n for k in ('Hand', 'ForeArm')): return 'L_arm' if n.startswith('Left') else 'R_arm'
    if n.startswith(('LeftArm', 'RightArm')): return 'L_up' if n.startswith('Left') else 'R_up'
    if any(k in n for k in ('Spine', 'Hips', 'Neck', 'Head', 'Jaw')): return 'torso'
    if any(k in n for k in ('UpLeg', 'Leg', 'Foot', 'Toe')): return 'legs'
    return 'other'
CH = {'Main': ['Main_Body', 'Main_Shirt', 'Main_Trousers'], 'Woman': ['Woman_Body', 'Woman_Shirt', 'Woman_Trousers']}
VREG = {}
for c, names in CH.items():
    for nm in names:
        o = OB.get(nm)
        if not o: continue
        gi = {g.index: region(g.name) for g in o.vertex_groups}
        vr = []
        for v in o.data.vertices:
            bones = [g for g in v.groups if o.vertex_groups[g.group].name.startswith(P)]
            best = max(bones, key=lambda g: g.weight, default=None)
            vr.append(gi.get(best.group, 'other') if best else 'other')
        VREG[nm] = vr
def on_cam(pts):
    for p in pts:
        q = world_to_camera_view(sc, cam, p)
        if q.z > 0 and 0 <= q.x <= 1 and 0 <= q.y <= 1: return True
    return False
hits = {}; frames = list(range(sc.frame_start, sc.frame_end + 1, STEP))
for f in frames:
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    DATA = {}
    for c, names in CH.items():
        allv, allf, reg = [], [], []
        for nm in names:
            o = OB.get(nm)
            if not o or o.hide_render: continue
            ev = o.evaluated_get(dg); me = ev.to_mesh(); mw = o.matrix_world
            base = len(allv); vs = [mw @ v.co for v in me.vertices]
            if len(vs) != len(VREG[nm]): ev.to_mesh_clear(); continue
            allv += vs; reg += VREG[nm]; allf += [tuple(base + i for i in p.vertices) for p in me.polygons]
            ev.to_mesh_clear()
        if allv and on_cam(allv[::200]): DATA[c] = (allv, allf, reg)
    res = {}
    def bvh(c, keep):
        v, fs, r = DATA[c]; ff = [p for p in fs if all(r[i] in keep for i in p)]
        return BVHTree.FromPolygons(v, ff) if ff else None
    for c in DATA:
        v, fs, r = DATA[c]
        T = {'torso': bvh(c, {'torso'}), 'legs': bvh(c, {'legs'}), 'L_arm': bvh(c, {'L_arm'}), 'R_arm': bvh(c, {'R_arm'})}
        for side, other in (('L_arm', 'R_arm'), ('R_arm', 'L_arm')):
            probes = [v[i] for i in range(0, len(v), 3) if r[i] == side]
            for tname in ('torso', 'legs', other):
                t = T[tname]
                if t is None: continue
                n = sum(1 for p in probes if (lambda h: h[0] is not None and (p - h[0]).dot(h[1]) < -0.02)(t.find_nearest(p, 0.06)))
                if n > 3: res[f'{c}.{side}>{tname}'] = n
            for c2 in DATA:
                if c2 == c: continue
                t = BVHTree.FromPolygons(DATA[c2][0], DATA[c2][1])
                n = sum(1 for p in probes if (lambda h: h[0] is not None and (p - h[0]).dot(h[1]) < -0.02)(t.find_nearest(p, 0.06)))
                if n > 3: res[f'{c}.{side}>{c2}'] = n
        for pn in PROPS:
            o = OB.get(pn)
            if not o or o.hide_render or o.type != 'MESH': continue
            oe = o.evaluated_get(dg); pm = oe.to_mesh(); pv = [o.matrix_world @ x.co for x in pm.vertices]
            t = BVHTree.FromPolygons(pv, [tuple(p.vertices) for p in pm.polygons]); oe.to_mesh_clear()
            n = sum(1 for i in range(0, len(v), 3) if (lambda h: h[0] is not None and (v[i] - h[0]).dot(h[1]) < -0.02)(t.find_nearest(v[i], 0.06)))
            if n > 3: res[f'{c}>{pn}'] = n
    if res: hits[f] = res
    print('LC', f, sorted(DATA), res, flush=True)
ranges = []
for f in sorted(hits):
    if ranges and f - ranges[-1][1] <= STEP: ranges[-1][1] = f
    else: ranges.append([f, f])
json.dump({'step': STEP, 'frames_checked': len(frames), 'hits': hits, 'ranges': ranges}, open(OUT, 'w'), indent=1)
print('LIMB_DONE', len(hits), 'frames with hits; ranges', ranges)
