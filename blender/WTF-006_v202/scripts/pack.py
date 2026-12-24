"""Pack everything (images, VO sound strip), purge, save compressed. blender -b in.blend --python pack.py -- OUT.blend VO.mp3"""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]; out, vo = a[0], os.path.abspath(a[1])
sc = bpy.context.scene
if not sc.sequence_editor: sc.sequence_editor_create()
for s in list(sc.sequence_editor.strips_all if hasattr(sc.sequence_editor, 'strips_all') else sc.sequence_editor.sequences_all):
    (sc.sequence_editor.strips if hasattr(sc.sequence_editor, 'strips') else sc.sequence_editor.sequences).remove(s)
seqs = sc.sequence_editor.strips if hasattr(sc.sequence_editor, 'strips') else sc.sequence_editor.sequences
st = seqs.new_sound('VO', vo, 3, 1)
for im in bpy.data.images:
    if im.source == 'GENERATED' and im.name in ('portal_in', 'portal_out'): print('WARN generated portal', im.name)
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print('PACKED', out, os.path.getsize(out) / 1e6, 'MB')
