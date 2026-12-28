"""blender -b --python crowd_variants.py -- crowd_lib.blend OUT.blend
Cast crowd (studio cast GLBs, decimated by crowd_lib.py) -> three variants per person, each ONE mesh:
  CRS_<name>: thin yellow arc stream (lands 1.1-1.5 m ahead, rows are 2 m apart so no stream reaches the next row)
  CRW_<name>: stream arcs ~1.5 m forward then falls 60 m (front row on the wall top, over the inner edge)
  CRN_<name>: no stream (back rows)
People face +X; origin between the feet. The stream is never anatomy: it starts 3 cm in front of the pelvis."""
import bpy, bmesh, sys, random
from mathutils import Vector as V
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
src = [o for o in bpy.data.collections['CROWD_LIB'].objects if o.type == 'MESH' and o.parent is None]
M_ST = bpy.data.materials.new('PeeStream'); M_ST.use_nodes = True
p = M_ST.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (0.95, 0.62, 0.06, 1); p.inputs['Roughness'].default_value = 0.15
p.inputs['Emission Color'].default_value = (1.0, 0.72, 0.12, 1); p.inputs['Emission Strength'].default_value = 0.8
rnd = random.Random(3)
cols = {k: bpy.data.collections.new(k) for k in ('CROWD_S', 'CROWD_W', 'CROWD_N')}
def stream_mesh(x0, zs, pts, bev=0.012):
    cu = bpy.data.curves.new('st', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = bev; cu.bevel_resolution = 1; cu.resolution_u = 12
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for bp, (co, hl, hr) in zip(sp.bezier_points, pts): bp.co = co; bp.handle_left = hl; bp.handle_right = hr
    o = bpy.data.objects.new('st', cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return me
def joined(base, st_me, name):
    me = base.data.copy(); me.name = name
    if st_me is not None:
        me.materials.append(M_ST); mi = len(me.materials) - 1
        bm = bmesh.new(); bm.from_mesh(me); nf0 = len(bm.faces); bm.from_mesh(st_me); bm.faces.ensure_lookup_table()
        for f in bm.faces[nf0:]: f.material_index = mi; f.smooth = True
        bm.to_mesh(me); bm.free()
    return bpy.data.objects.new(name, me)
for o in src:
    H = o.dimensions.z; nm = o.name[3:]
    x0 = max(v.co.x for v in o.data.vertices if 0.47 * H < v.co.z < 0.53 * H and abs(v.co.y) < 0.06) + 0.03; zs = 0.50 * H
    L = rnd.uniform(1.1, 1.45)
    s1 = stream_mesh(x0, zs, [((x0, 0, zs), (x0 - 0.1, 0, zs), (x0 + 0.35 * L, 0, zs + 0.12)),
                              ((x0 + L, 0, 0.0), (x0 + 0.85 * L, 0, 0.25), (x0 + L + 0.1, 0, -0.1))])
    s2 = stream_mesh(x0, zs, [((x0, 0, zs), (x0 - 0.1, 0, zs), (x0 + 0.6, 0, zs + 0.15)),
                              ((x0 + 1.5, 0, -0.6), (x0 + 1.2, 0, 0.1), (x0 + 1.75, 0, -2.0)),
                              ((x0 + 2.6, 0, -60.0), (x0 + 2.4, 0, -40.0), (x0 + 2.7, 0, -70.0))], bev=0.022)
    for key, st in (('CROWD_S', s1), ('CROWD_W', s2), ('CROWD_N', None)):
        ob = joined(o, st, key.replace('CROWD_', 'CR') + '_' + nm); cols[key].objects.link(ob)
    print('VARIANTS', nm, round(L, 2), flush=True)
for o in src: bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    if c.name == 'CROWD_LIB': bpy.data.collections.remove(c)
for c in cols.values(): bpy.context.scene.collection.children.link(c)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=a[1]); print('SAVED', a[1])
