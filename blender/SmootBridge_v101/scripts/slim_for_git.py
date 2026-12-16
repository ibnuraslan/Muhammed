"""Shrink the packed farm file under GitHub's 100 MB limit without changing the look:
PNG/EXR textures -> packed JPEG q92 (same resolution), tower piece decimated (seen at >= 7 m), orphans purged.
blender -b X_60fps.blend --python slim_for_git.py -- OUT.blend"""
import bpy, sys, os, tempfile
out = sys.argv[sys.argv.index("--") + 1]
tmp = tempfile.mkdtemp()
import subprocess
CONV = """
import sys
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src)
if im.mode in ('RGBA', 'LA', 'P'):
    im = im.convert('RGBA')
    if im.getchannel('A').getextrema()[0] < 250:
        print('ALPHA'); sys.exit(0)
im.convert('RGB').save(dst, quality=92)
print('OK')
"""
for im in list(bpy.data.images):
    if not im.packed_file or im.file_format in ('JPEG', 'OPEN_EXR') or im.packed_file.size < 300 * 1024: continue
    src = os.path.join(tmp, "src_" + str(abs(hash(im.name))) + ".png"); dst = src[:-4] + ".jpg"
    open(src, "wb").write(im.packed_file.data)
    r = subprocess.run(["python3", "-I", "-c", CONV, src, dst], capture_output=True, text=True).stdout.strip()
    if r != "OK": print("keep", im.name, r); continue
    old = im.packed_file.size; nc = im.colorspace_settings.name
    im.unpack(method='REMOVE'); im.filepath = dst; im.source = 'FILE'; im.reload(); im.pack()
    im.colorspace_settings.name = nc
    print("JPEG", im.name, old // 1024, "->", im.packed_file.size // 1024, "KB")
for nm, ratio in (("smoot_piece", 0.16), ("smoot_leg", 0.3)):
    me = bpy.data.meshes.get(nm)
    if not me: continue
    o = bpy.data.objects.new("tmp_dec", me); bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new("d", 'DECIMATE'); m.ratio = ratio
    dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me_old_verts = len(me.vertices)
    me.clear_geometry(); 
    import bmesh
    bm = bmesh.new(); bm.from_mesh(new); bm.to_mesh(me); bm.free()
    for mat in new.materials: pass
    bpy.data.objects.remove(o); bpy.data.meshes.remove(new)
    print("DECIMATED", nm, me_old_verts, "->", len(me.vertices))
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("SLIM_SAVED", out, os.path.getsize(out) // 2**20, "MB")
