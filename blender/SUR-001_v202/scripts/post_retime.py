"""After retime_to_vo.py: the VO ends after "...move his arms and legs" (the recorded VO has no B26/B27), so the S17 callback
devices that illustrate those lines are removed (ghost knife), FEND is updated, and the warped keys stay as they are.
blender -b retimed.blend --python post_retime.py -- OUT.blend END"""
import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:]; OUT, END = a[0], int(a[1])
for n in ('Dev_GhostKnife', 'Dev_GhostKnifePivot'):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o)
sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, END; sc['FEND'] = END
bpy.ops.wm.save_as_mainfile(filepath=OUT); print('POST_RETIME', END)
