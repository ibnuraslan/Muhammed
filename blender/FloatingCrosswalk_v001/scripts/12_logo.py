"""12_logo: make the van logo decals sit on the van.
The flat decals from 01_set were placed at the van's bbox (mirrors, bumpers) and floated 7-35 cm off the body:
the side logo read as letters in the air and the rear logo threw a ghost shadow on the doors.
Each decal becomes a fine grid whose vertices are projected along the decal normal onto the van meshes
(+4 mm), the side decal moves 0.30 m back, 5 cm up and to 0.8 size onto the flat cargo panel, and decals cast no shadow.
usage: blender -b in.blend --python 12_logo.py -- out.blend
"""
import bpy, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree

out = sys.argv[sys.argv.index("--") + 1]
SHIFT = {"Logo_VanSide": (0.30, 0.05, 0.8)}  # local x shift, y shift, scale
NX, NY, OFF = 48, 20, 0.004
dg = bpy.context.evaluated_depsgraph_get()


def van_meshes(root):
    st, res = [root], []
    while st:
        o = st.pop(); st += list(o.children)
        if o.type == 'MESH' and not o.name.startswith("Logo_"): res.append(o)
    return res


for o in [o for o in bpy.data.objects if o.name.startswith("Logo_")]:
    van = o.parent
    xs = [v.co.x for v in o.data.vertices]; ys = [v.co.y for v in o.data.vertices]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    sh, shy, k = SHIFT.get(o.name, (0.0, 0.0, 1.0))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; x0, x1 = cx + (x0 - cx) * k, cx + (x1 - cx) * k; y0, y1 = cy + (y0 - cy) * k + shy, cy + (y1 - cy) * k + shy
    inv = o.matrix_world.inverted()
    verts, polys = [], []
    for ch in van_meshes(van):
        ev = ch.evaluated_get(dg); me = ev.to_mesh(); T = inv @ ch.matrix_world; b = len(verts)
        verts += [T @ v.co for v in me.vertices]
        polys += [[b + i for i in p.vertices] for p in me.polygons]
        ev.to_mesh_clear()
    bvh = BVHTree.FromPolygons(verts, polys)
    co, uvs, miss, gaps = [], [], 0, []
    for j in range(NY + 1):
        for i in range(NX + 1):
            u, v = i / NX, j / NY
            p = Vector((x0 + (x1 - x0) * u + sh, y0 + (y1 - y0) * v, 0.0))
            loc, nor, idx, d = bvh.ray_cast(p + Vector((0, 0, 0.8)), Vector((0, 0, -1)), 1.6)
            if loc is None: miss += 1; z = 0.0
            else: z = loc.z + OFF; gaps.append(-loc.z)
            co.append((p.x, p.y, z)); uvs.append((u, v))
    faces = [(j * (NX + 1) + i, j * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i)
             for j in range(NY) for i in range(NX)]
    me = bpy.data.meshes.new(o.name + "_conform"); me.from_pydata(co, [], faces)
    uv = me.uv_layers.new()
    for poly in me.polygons:
        for li, vi in zip(poly.loop_indices, poly.vertices): uv.data[li].uv = uvs[vi]
    for m in o.data.materials: me.materials.append(m)
    old = o.data; o.data = me; bpy.data.meshes.remove(old)
    o.visible_shadow = False
    print("LOGO", o.name, "missed", miss, "gap range", round(min(gaps), 3), round(max(gaps), 3))
bpy.ops.wm.save_as_mainfile(filepath=out)
