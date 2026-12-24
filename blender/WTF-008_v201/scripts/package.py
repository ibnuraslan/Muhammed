"""Pack everything (images + VO) into the film and save the RenderStreet package.  blender -b film.blend --python package.py -- VO.mp3 OUT.blend"""
import bpy, sys, os
A = sys.argv[sys.argv.index('--') + 1:]; VO, OUT = os.path.abspath(A[0]), os.path.abspath(A[1])
sc = bpy.context.scene
if not sc.sequence_editor: sc.sequence_editor_create()
for s in list(sc.sequence_editor.strips_all): sc.sequence_editor.strips.remove(s)
snd = sc.sequence_editor.strips.new_sound('VO', VO, 1, 1)
sc.render.ffmpeg.audio_codec = 'AAC'
sc.render.filepath = '//render/WTF-008_'; sc.render.image_settings.file_format = 'PNG'
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True, relative_remap=True)
print('PACKED', OUT, os.path.getsize(OUT) / 1e6, 'MB', sc.frame_start, sc.frame_end, sc.render.resolution_x, sc.render.resolution_y, sc.render.fps)
