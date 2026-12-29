import bpy, sys
from mathutils.bvhtree import BVHTree
sc = bpy.context.scene
PAIRS = [('Young_Body', 'CornerStool', range(1595, 2115, 30)), ('Second_Body', 'Mattress', range(2115, 2447, 30)), ('Second_Body', 'Cot', range(2115, 2447, 30)),
         ('Older_Body', 'Mattress', range(2115, 2447, 30)), ('Older_Body', 'Cot', range(2115, 2447, 30)), ('Second_Body', 'Blanket', range(2115, 2447, 30)), ('Older_Body', 'Blanket', range(2115, 2447, 30)), ('Young_Body', 'Canvas', range(1595, 2115, 60))]
for bn, sn, frs in PAIRS:
    worst = 0; wf = None
    for f in frs:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        s = bpy.data.objects[sn]; se = s.evaluated_get(dg); sm = se.to_mesh()
        sv = [s.matrix_world @ v.co for v in sm.vertices]; t = BVHTree.FromPolygons(sv, [tuple(p.vertices) for p in sm.polygons]); se.to_mesh_clear()
        b = bpy.data.objects[bn]; be = b.evaluated_get(dg); bm = be.to_mesh()
        n = 0
        for v in list(bm.vertices)[::3]:
            p = b.matrix_world @ v.co
            loc, nrm, i, d = t.find_nearest(p, 0.10)
            if loc is not None and (p - loc).dot(nrm) < -0.01: n += 1
        be.to_mesh_clear()
        if n > worst: worst, wf = n, f
    print('SEAT', bn, 'vs', sn, 'worst', worst, 'at', wf)
# pelvis vs seat top
for bn, sn, f in (('Young', 'CornerStool', 1700), ('Second', 'Mattress', 2240), ('Older', 'Mattress', 2240)):
    sc.frame_set(f); r = bpy.data.objects[bn + '_Rig']; h = r.matrix_world @ r.pose.bones['mixamorig:Hips'].head
    s = bpy.data.objects[sn]; top = max((s.matrix_world @ v.co).z for v in s.data.vertices)
    print('PELVIS', bn, 'hips z', round(h.z, 3), 'seat top', round(top, 3), 'diff', round(h.z - top, 3))
