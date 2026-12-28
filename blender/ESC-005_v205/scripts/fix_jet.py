"""v9 patch on v8: on the globe the jet token (orbit radius 7.5 m around a 6 m globe) was so large that its wing swept
across MAIN and the lens (f3159-3165, f3223-3237). Scaled to 0.35 about its own origin: same orbit and timing.
Frames before the token appears (f3130) are identical to v8.   blender -b IN --python fix_jet.py -- [OUT.blend]"""
import bpy, sys
tp = bpy.data.objects['TokPlane']
assert not (tp.animation_data and tp.animation_data.action and any(c.data_path == 'scale' for c in getattr(tp.animation_data.action, 'fcurves', [])))
tp.scale = (0.35, 0.35, 0.35)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if argv and argv[0].endswith('.blend'):
    bpy.ops.wm.save_as_mainfile(filepath=argv[0], compress=True); print('SAVED', argv[0])
