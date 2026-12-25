"""Seat check: body points of each character inside any furniture mesh near its pelvis (depth > 1 cm), every STEP frames in seated ranges.
Also prints pelvis height above the seat top, and whether the character is on camera."""
import bpy, sys, json, re
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index('--') + 1:]; OUT, STEP = a[0], int(a[1])
sc = bpy.context.scene; OB = bpy.data.objects
RANGES = {'Main': [(606, 947), (948, 2098), (2099, 2290)], 'Woman': [(1, 605), (606, 947), (948, 1630), (1933, 2290)]}
CH = {'Main': ['Main_Body', 'Main_Shirt', 'Main_Trousers'], 'Woman': ['Woman_Body', 'Woman_Shirt', 'Woman_Trousers']}
RIG = {'Main': 'Main_Rig', 'Woman': 'Woman_Rig'}
PAT = re.compile(r'chair|stool|seat|sofa|bench|table|bed|desk|cushion|pillow|mattress|drape', re.I)
SKIP = re.compile(r'^(Main|Woman)|Ring|Heart|Caption|Card|Whisper|Sling|Ghost|Tear|Chev|Eye|Lid|Brow|Skin|Tissue|Frontalis|Slot|Plaster|Win', re.I)
furn = [o for o in OB if o.type == 'MESH' and not SKIP.search(o.name)]
print('FURN', len(furn), sorted(o.name for o in furn)[:80])
cache = {}
def tree(o, dg, f):
    k = o.name
    if k in cache and cache[k][0] == f: return cache[k][1:]
    oe = o.evaluated_get(dg); m = oe.to_mesh(); mw = o.matrix_world
    vs = [mw @ v.co for v in m.vertices]; t = BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in m.polygons]) if m.polygons else None
    bb = (Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs))), Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))) if vs else None
    oe.to_mesh_clear(); cache[k] = (f, t, bb); return t, bb
def visible(o):
    while o:
        if o.hide_render: return False
        o = o.parent
    return True
res = {}
frames = sorted({f for c in RANGES for (s, e) in RANGES[c] for f in range(s, e + 1, STEP)})
for f in frames:
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cam = sc.camera
    for c, rr in RANGES.items():
        if not any(s <= f <= e for s, e in rr): continue
        rig = OB.get(RIG[c]); pel = rig.matrix_world @ rig.pose.bones['mixamorig:Hips'].head
        pts = []
        for nm in CH[c]:
            o = OB.get(nm)
            if not o or o.hide_render: continue
            ev = o.evaluated_get(dg); me = ev.to_mesh(); mw = o.matrix_world
            pts += [mw @ me.vertices[i].co for i in range(0, len(me.vertices), 4)]; ev.to_mesh_clear()
        if not pts: continue
        oncam = any((lambda q: q.z > 0 and 0 <= q.x <= 1 and 0 <= q.y <= 1)(world_to_camera_view(sc, cam, p)) for p in pts[::150])
        for o in furn:
            if not visible(o): continue
            cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
            lo = Vector([min(c[i] for c in cs) for i in range(3)]); hi = Vector([max(c[i] for c in cs) for i in range(3)])
            if any(pel[i] < lo[i] - 1.0 or pel[i] > hi[i] + 1.0 for i in range(3)): continue
            if (hi - lo).length > 12: continue
            t, bb = tree(o, dg, f)
            if t is None: continue
            near = [p for p in pts if all(bb[0][i] - 0.05 <= p[i] <= bb[1][i] + 0.05 for i in range(3))]
            n = 0; deep = 0.0
            for p in near:
                h = t.find_nearest(p, 0.10)
                if h[0] is None: continue
                d = (p - h[0]).dot(h[1])
                if d < -0.01: n += 1; deep = max(deep, -d)
            if n > 3:
                res.setdefault(f, {})[f'{c}>{o.name}'] = (n, round(deep, 3), oncam)
    print('SC', f, res.get(f, {}), flush=True)
json.dump({'step': STEP, 'hits': res}, open(OUT, 'w'), indent=1)
print('SEAT_DONE', len(res))
