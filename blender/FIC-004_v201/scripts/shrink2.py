"""Second shrink pass: decimate the shared background tree mesh and the ghost bakes, character normal/rm maps to 1024.
blender -b in.blend --python shrink2.py -- OUT.blend TEXDIR"""
import bpy, bmesh, sys, os
a = sys.argv[sys.argv.index('--') + 1:]; OUT, TEX = a[0], a[1]; os.makedirs(TEX, exist_ok=True)
sc = bpy.context.scene
def dec(me, ratio):
    tmp = bpy.data.objects.new('dec_tmp', me); sc.collection.objects.link(tmp)
    d = tmp.modifiers.new('Dec', 'DECIMATE'); d.ratio = ratio
    dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    n0 = len(me.vertices); bm = bmesh.new(); bm.from_mesh(new); me.clear_geometry(); bm.to_mesh(me); bm.free(); bpy.data.meshes.remove(new)
    bpy.data.objects.remove(tmp); print('dec', me.name, n0, '->', len(me.vertices))
for m in [m for m in bpy.data.meshes if m.name.startswith('tree_small_02')]: dec(m, 0.3)
for o in bpy.data.objects:
    if o.name.startswith('Ghost') and o.type == 'MESH': dec(o.data, 0.35)
n = 0
for im in list(bpy.data.images):
    nm = (im.filepath or im.name)
    if (('Main_' in im.name or 'Second_' in im.name) and any(k in im.name for k in ('_rm', '_normal', 'normal'))) and max(im.size) > 1024:
        im.scale(1024, 1024); p = os.path.join(TEX, f'c_{n}.png'); cs = im.colorspace_settings.name; im.file_format = 'PNG'; im.save(filepath=p)
        new = bpy.data.images.load(p); new.colorspace_settings.name = cs; im.user_remap(new); n += 1
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print('SHRUNK2', n, round(os.path.getsize(OUT) / 1e6, 1), 'MB')
