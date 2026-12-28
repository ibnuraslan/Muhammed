"""MAIN (suit layers) + the mother vs furniture / set pieces: a body vertex counts as THROUGH a prop when it lies >= 2 cm
under the prop's surface (nearest point + normal test on a BVH of the prop's evaluated mesh). Frames where the vertex is
outside the camera frustum are reported separately (off). blender -b film.blend --python furniture_check.py -- OUT.json STEP F0 F1"""
import bpy, sys, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index('--') + 1:]
OUT, STEP, F0, F1 = a[0], int(a[1]), int(a[2]), int(a[3])
sc = bpy.context.scene; cam = sc.camera; OB = bpy.data.objects
PROP_ROOTS = ['DiningTable', 'Chair0', 'Chair2', 'Chair3', 'Sofa', 'ArmChair', 'CoffeeTable', 'TVCabinet', 'Sideboard', 'CRT', 'PlantB']
SINGLE = ['HeroModule', 'Int_Back', 'Int_Front', 'Int_SideL', 'Int_SideR', 'Int_Floor', 'Int_Ceil', 'Int_FrontVest', 'MintDoor']
import os; SINGLE += [n for n in os.environ.get('EXTRA_PROPS', '').split(',') if n]
props = []
for r in PROP_ROOTS:
    o = OB.get(r)
    if o: props += [(r, c) for c in o.children_recursive if c.type == 'MESH' and not c.hide_render]
for n in SINGLE:
    o = OB.get(n)
    if o: props.append((n, o))
bodies = [OB[n] for n in ('Suit_Torso', 'Suit_Legs', 'Suit_Boots', 'Suit_Arms', 'Suit_Pack', 'Suit_Helmet') if n in OB]
bodies += [o for o in OB if o.name.startswith('Woman_') and o.type == 'MESH' and any(k in o.name for k in ('Body', 'Shirt', 'Trousers', 'Footwear'))]
res = {}; ranges = []
for f in range(F0, F1 + 1, STEP):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    pb = []
    for nm, p in props:
        if p.hide_render: continue
        pe = p.evaluated_get(dg); me = pe.to_mesh(); mw = p.matrix_world
        vs = [mw @ v.co for v in me.vertices]; fs = [tuple(pl.vertices) for pl in me.polygons]; pe.to_mesh_clear()
        if fs:
            mn = Vector([min(v[i] for v in vs) for i in range(3)]); mx = Vector([max(v[i] for v in vs) for i in range(3)])
            pb.append((nm, BVHTree.FromPolygons(vs, fs), mn, mx))
    hits = {}
    for b in bodies:
        if b.hide_render: continue
        be = b.evaluated_get(dg); me = be.to_mesh(); mw = b.matrix_world
        pts = [mw @ v.co for v in list(me.vertices)[::3]]; be.to_mesh_clear()
        for nm, bvh, mn, mx in pb:
            for p in pts:
                if not all(mn[i] - 0.05 <= p[i] <= mx[i] + 0.05 for i in range(3)): continue
                loc, nor, idx, dist = bvh.find_nearest(p)
                if loc is None or dist < 0.02: continue
                if (p - loc).dot(nor) < 0:
                    c = world_to_camera_view(sc, cam, p); vis = 0 <= c.x <= 1 and 0 <= c.y <= 1 and c.z > 0
                    k = f"{b.name}|{nm}|{'VIS' if vis else 'off'}"; hits[k] = hits.get(k, 0) + 1
    if hits:
        res[f] = hits; print('HIT', f, hits)
json.dump(res, open(OUT, 'w'), indent=1)
vis = sorted(f for f, h in res.items() if any(k.endswith('VIS') for k in h))
print('FURNITURE_CHECK frames', F0, F1, 'step', STEP, 'visible-hit frames', vis)
