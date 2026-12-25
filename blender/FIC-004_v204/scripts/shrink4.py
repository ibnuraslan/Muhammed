"""Decimate heavy non-character set meshes (>20k verts) to 35% for the git size limit. blender -b in.blend --python shrink4.py -- OUT.blend"""
import bpy, bmesh, sys, os
OUT = sys.argv[sys.argv.index('--') + 1]; sc = bpy.context.scene
charm = {o.data for c in ('Grafter', 'Rich') for o in bpy.data.collections[c].all_objects if o.type == 'MESH'}
for me in [m for m in bpy.data.meshes if len(m.vertices) > 20000 and m not in charm and not m.name.startswith(('Main_', 'Second_'))]:
    tmp = bpy.data.objects.new('dec_tmp', me); sc.collection.objects.link(tmp)
    d = tmp.modifiers.new('Dec', 'DECIMATE'); d.ratio = 0.35
    dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    n0 = len(me.vertices); bm = bmesh.new(); bm.from_mesh(new); me.clear_geometry(); bm.to_mesh(me); bm.free(); bpy.data.meshes.remove(new)
    bpy.data.objects.remove(tmp); print('dec', me.name, n0, '->', len(me.vertices))
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print('SHRUNK4', round(os.path.getsize(OUT) / 1e6, 1), 'MB')
