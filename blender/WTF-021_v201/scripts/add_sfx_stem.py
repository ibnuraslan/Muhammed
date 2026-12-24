"""blender -b PACKED.blend --python add_sfx_stem.py -- SFX_STEM.wav : add the SFX stem (already at its final level) as a packed
sound strip on channel 2 under the VO, then save in place. Audio only; pixels are unchanged."""
import bpy, sys
stem = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene; se = sc.sequence_editor
strips = getattr(se, 'strips', None) or se.sequences
for s in list(strips):
    if s.name == 'SFX': strips.remove(s)
st = strips.new_sound('SFX', stem, 2, 1)
st.sound.pack()
bpy.ops.wm.save_mainfile(compress=True)
print('SFX STEM ADDED', [s.name for s in strips])
