import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sc = bpy.context.scene; OB = bpy.data.objects
root = OB['OR_toolcart']; cart = [o for o in root.children_recursive if o.type == 'MESH'] + [OB['OR_dish']]
others = [OB[n] for n in ('Main_Body', 'Main_Shirt', 'Main_Trousers', 'Woman_Body', 'Woman_Shirt', 'Woman_Trousers') if OB.get(n)]
sc.frame_set(700); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
# static: cart vs OR table / stool / IV etc (any mesh whose bbox overlaps the cart bbox)
cs = [o.matrix_world @ Vector(c) for o in cart for c in o.bound_box]
lo = Vector([min(p[i] for p in cs) for i in range(3)]); hi = Vector([max(p[i] for p in cs) for i in range(3)])
print('CART bbox', [round(x, 2) for x in lo], [round(x, 2) for x in hi])
for o in OB:
    if o.type != 'MESH' or o in cart or o.name.startswith(('Main', 'Woman', 'Kid')): continue
    b = [o.matrix_world @ Vector(c) for c in o.bound_box]
    olo = [min(p[i] for p in b) for i in range(3)]; ohi = [max(p[i] for p in b) for i in range(3)]
    if all(olo[i] < hi[i] and ohi[i] > lo[i] for i in range(3)) and (Vector(ohi) - Vector(olo)).length < 8:
        print('OVERLAP bbox', o.name, [round(x, 2) for x in olo], [round(x, 2) for x in ohi])
T = []
for o in cart:
    m = o.evaluated_get(dg).to_mesh(); w = o.matrix_world
    T.append((o.name, BVHTree.FromPolygons([w @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons]))); o.evaluated_get(dg).to_mesh_clear()
for f in range(606, 948, 10):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); hits = {}
    for o in others:
        if o.hide_render: continue
        m = o.evaluated_get(dg).to_mesh(); w = o.matrix_world
        for i in range(0, len(m.vertices), 4):
            p = w @ m.vertices[i].co
            if not all(lo[k] - 0.05 <= p[k] <= hi[k] + 0.05 for k in range(3)): continue
            for n, t in T:
                h = t.find_nearest(p, 0.05)
                if h[0] is not None and (p - h[0]).dot(h[1]) < -0.01: hits[f'{o.name}>{n}'] = hits.get(f'{o.name}>{n}', 0) + 1
        o.evaluated_get(dg).to_mesh_clear()
    if hits: print('HIT', f, hits)
print('CART_DONE')
