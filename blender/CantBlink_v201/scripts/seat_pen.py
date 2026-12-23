import bpy, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
JOBS = sys.argv[sys.argv.index('--') + 1].split(';')
sc = bpy.context.scene; OB = bpy.data.objects; P = 'mixamorig:'
for job in JOBS:
    c, f, so, fo = job.split(','); f = int(f); sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    def T(on):
        o = OB[on]; oe = o.evaluated_get(dg); m = oe.to_mesh(); w = o.matrix_world
        vs = [w @ v.co for v in m.vertices]; t = BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in m.polygons]); oe.to_mesh_clear(); return t, vs
    ts, sv = T(so); tf, _ = T(fo)
    lo = Vector([min(v[i] for v in sv) for i in range(3)]); hi = Vector([max(v[i] for v in sv) for i in range(3)])
    rig = OB[c + '_Rig']; hip = rig.matrix_world @ rig.pose.bones[P + 'Hips'].head
    fwd = rig.matrix_world.to_3x3() @ Vector((1, 0, 0)); fwd.z = 0; fwd.normalize()
    pen = []; fl = []; gaps = []
    for nm in (c + '_Trousers', c + '_Body', c + '_Shirt', c + '_Footwear'):
        o = OB.get(nm)
        if not o: continue
        ev = o.evaluated_get(dg); me = ev.to_mesh(); w = o.matrix_world
        for i in range(0, len(me.vertices), 3):
            v = w @ me.vertices[i].co
            if v.z < 0.15:
                h = tf.ray_cast(Vector((v.x, v.y, 0.5)), Vector((0, 0, -1)), 1.0)
                if h[0]: fl.append(h[0].z - v.z)
            if not (lo.x <= v.x <= hi.x and lo.y <= v.y <= hi.y) or v.z > hip.z + 0.05 or v.z < 0.2: continue
            hd = ts.ray_cast(v, Vector((0, 0, -1)), 0.3)
            if hd[0] is not None and hd[1].z > 0.5 and nm.endswith('Trousers'): gaps.append(v.z - hd[0].z)
            h = ts.ray_cast(v + Vector((0, 0, 0.0005)), Vector((0, 0, 1)), 0.3)
            if h[0] is None or h[1].z <= 0.2: continue  # first surface above faces down/none -> outside
            nm_ = nm.split('_')[1]
            pen.append((h[0].z - v.z, round((v - hip).dot(fwd), 2), round(v.z, 2), nm_))
        ev.to_mesh_clear()
    pen.sort(reverse=True); fl.sort(reverse=True)
    n = len(pen); top = pen[:5]; p99 = pen[max(0, n // 100)] if pen else None
    print('PEN', c, f, so, 'n', n, 'max', [(round(a[0], 3),) + a[1:] for a in top], 'p99', p99 and round(p99[0], 3), '| min gap above seat', gaps and round(min(gaps), 3), '| floor pen max', fl and round(fl[0], 3), 'p99', fl and round(fl[len(fl) // 100], 3), flush=True)
