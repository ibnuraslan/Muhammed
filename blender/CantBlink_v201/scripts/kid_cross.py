import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sc = bpy.context.scene; OB = bpy.data.objects
kids = [o for o in OB if o.name.startswith('Kid') and o.name.endswith('_Body')]
res = {}
for f in range(1775, 1858, 6):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    KV = {}
    for o in kids:
        ev = o.evaluated_get(dg); me = ev.to_mesh(); mw = o.matrix_world
        KV[o.name] = ([mw @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); ev.to_mesh_clear()
    allk = [p for v, _ in KV.values() for p in v]
    lo = Vector([min(p[i] for p in allk) - 0.3 for i in range(3)]); hi = Vector([max(p[i] for p in allk) + 0.3 for i in range(3)])
    cands = []
    for o in OB:
        if o.type != 'MESH' or o.hide_render or o.name in KV or o.name.startswith(('Whisper',)): continue
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        if all(any(lo[i] <= c[i] <= hi[i] for c in cs) or (min(c[i] for c in cs) <= lo[i] and max(c[i] for c in cs) >= hi[i]) for i in range(3)):
            cands.append(o)
    T = {}
    for o in cands:
        oe = o.evaluated_get(dg); m = oe.to_mesh(); w = o.matrix_world
        T[o.name] = BVHTree.FromPolygons([w @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons]); oe.to_mesh_clear()
    for n, (v, fs) in KV.items():
        T[n] = BVHTree.FromPolygons(v, fs)
    for n, (v, _) in KV.items():
        for tn, t in T.items():
            if tn == n: continue
            c = 0
            for p in v[::5]:
                h = t.ray_cast(p + Vector((0, 0, 0.0005)), Vector((0, 0, 1)), 2.0)
                if h[0] is None or h[1].z <= 0.2: continue
                h2 = t.find_nearest(p, 0.05)
                if h2[0] is not None and (p - h2[0]).dot(h2[1]) < -0.01: c += 1
            if c > 3: res.setdefault(f, {})[f'{n}>{tn}'] = c
    print('KC', f, res.get(f, {}), flush=True)
print('KC_DONE', res)
