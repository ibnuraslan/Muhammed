"""v205 story-order fix (client rule Dec 28: never show a character or event before the VO introduces it).
1. The mother was revealed by the opening door at film ~2618 (43.6 s), before 'his mother' (44.42 s = f2666).
   Re-time the door swing: slow from its start to the reveal angle so the leaf uncovers her at REVEAL_NEW, then the
   original speed to the same final angle (reached at 2691, as she starts to walk).
2. 'MISSING' tags 1979/1986 popped at 23.5/24.3 s, before 'reported missing' (24.22 s = f1454): pop at f1454.
blender -b v204.blend --python patch_story_v205.py -- OUT.blend"""
import bpy, sys
from bpy_extras import anim_utils
OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene; OB = bpy.data.objects
def cb(o):
    ad = o.animation_data; return anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
# --- 1. door
D0, REVEAL_OLD, REVEAL_NEW, DEND = 2588.86, 2618.0, 2671.0, 2640.65
fc = [f for f in cb(OB['HomeDoor_Hinge']).fcurves if f.data_path == 'rotation_euler' and f.array_index == 2][0]
def warp_inv(t):   # new time -> old time
    if t <= D0: return t
    if t <= REVEAL_NEW: return D0 + (t - D0) * (REVEAL_OLD - D0) / (REVEAL_NEW - D0)
    return t - (REVEAL_NEW - REVEAL_OLD)
end_new = DEND + (REVEAL_NEW - REVEAL_OLD)
samples = [(t, fc.evaluate(warp_inv(t))) for t in [D0] + list(range(int(D0) + 1, int(end_new) + 1)) + [end_new]]
for k in [k for k in fc.keyframe_points if k.co.x > D0 - 0.5][::-1]: fc.keyframe_points.remove(k)
for t, v in samples:
    k = fc.keyframe_points.insert(t, v, options={'FAST'}); k.interpolation = 'LINEAR'
fc.update(); print('DOOR', D0, '->', round(end_new, 2), 'reveal', REVEAL_NEW, 'final', round(samples[-1][1], 3))
# --- 2. tags
POP = 1454.0
for n, old in (('Tag1979', 1407.28), ('Tag1986', 1458.02)):
    d = POP - old
    for f in cb(OB[n]).fcurves:
        ks = [k for k in f.keyframe_points if k.co.x < 1500]
        for k in sorted(ks, key=lambda k: -k.co.x):
            k.co.x += d; k.handle_left.x += d; k.handle_right.x += d
        f.update()
    print('TAG', n, 'pop', POP)
for f in (1440, 1454, 1462, 2620, 2660, 2667, 2691):
    sc.frame_set(f); print('CHK', f, 'door %.3f' % OB['HomeDoor_Hinge'].rotation_euler[2], 'tag79 %.2f' % OB['Tag1979'].scale[0], 'tag86 %.2f' % OB['Tag1986'].scale[0])
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print('SAVED', OUT)
