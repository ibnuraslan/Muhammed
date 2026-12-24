"""Seating rule check: WOMAN body/clothes vertices inside the sofa or pillows (>= 1.5 cm under the surface), every STEP frames.
blender -b film.blend --python seat_check.py -- OUT.json F0 F1 STEP"""
import bpy, sys, json
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; OUT, F0, F1, STEP = a[0], int(a[1]), int(a[2]), int(a[3])
sc = bpy.context.scene
props = [o for o in bpy.data.objects if o.type == 'MESH' and (o.name.startswith('Sofa_01') or o.name.startswith('throw_pillows'))]
bodies = [bpy.data.objects[n] for n in ('Woman_Body', 'Woman_Shirt', 'Woman_Trousers', 'Woman_Footwear', 'Woman_Hair')]
res = {}
for f in range(F0, F1 + 1, STEP):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    trees = []
    for p in props:
        e = p.evaluated_get(dg); me = e.to_mesh(); M = e.matrix_world
        trees.append((p.name, BVHTree.FromPolygons([M @ v.co for v in me.vertices], [tuple(pl.vertices) for pl in me.polygons])))
        e.to_mesh_clear()
    hits = {}
    for b in bodies:
        e = b.evaluated_get(dg); me = e.to_mesh(); M = e.matrix_world
        for k, v in enumerate(me.vertices):
            if k % 3: continue
            w = M @ v.co
            for nm, t in trees:
                loc, nor, i, d = t.find_nearest(w, 0.2)
                if loc is not None and (w - loc).dot(nor) < -0.015:
                    hits[f'{b.name}>{nm}'] = hits.get(f'{b.name}>{nm}', 0) + 1
        e.to_mesh_clear()
    if hits: res[f] = hits
    print('F', f, hits, flush=True)
json.dump({'frames': list(range(F0, F1 + 1, STEP)), 'hits': res}, open(OUT, 'w'), indent=1)
print('SEAT_DONE', len(res), 'frames with hits')
