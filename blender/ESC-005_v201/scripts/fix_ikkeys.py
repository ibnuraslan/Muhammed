"""v10 patch on v9: the VO retime left stray IK-target keys inside two stands (found while watching f3405 and by an
IK-reach scan of every rig/frame: target > 1.3 m from the hips):
- MAIN FootIK_L: globe-stage keys at f3377.2 and f3387 after he arrives in the hall -> his left leg pointed straight back
  toward the globe (60 km away) on f3379-3537.
- green-shirt Woman FootIK_R.001 / FootIK_L.001: a tail-position key at f2544.7 inside her concourse stand (f2545-2555).
The stray keys are removed; the neighbouring keys already hold the planted stance.  Then frames f3420-3560 get a camera
truck-left (delta_location along the camera's local -X) so MAIN stays in frame while the woman walks through the arch.
blender -b IN --python fix_ikkeys.py -- [OUT.blend]"""
import bpy, sys
from mathutils import Vector
def fcs(o):
    a = o.animation_data.action
    try: return list(a.fcurves)
    except Exception: pass
    out = []
    for l in a.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out
def drop(name, frames):
    n = 0
    for c in fcs(bpy.data.objects[name]):
        if c.data_path != 'location': continue
        idx = [i for i, k in enumerate(c.keyframe_points) if frames[0] <= k.co.x <= frames[-1]]   # (lo, hi) window
        for i in sorted(idx, reverse=True):      # by index, last first (references go stale after a removal)
            c.keyframe_points.remove(c.keyframe_points[i], fast=True); n += 1
        c.update()
        print('KEPT', name, c.array_index, [(round(k.co.x, 1), round(k.co.y, 2)) for k in c.keyframe_points if frames[0] - 15 < k.co.x < frames[-1] + 160])
    print('DROP', name, n)
drop('FootIK_L', (3376.5, 3390.0))
drop('FootIK_R.001', (2544.4, 2545.0))
drop('FootIK_L.001', (2544.4, 2545.0))
drop('W_ROOT_G', (2544.4, 2545.0))   # same stray tail key on her root (found by a spike scan of every location curve)
exec(open(__file__.replace('fix_ikkeys.py', 'fix_ikkeys_cam.py')).read()) if __import__('os').path.exists(__file__.replace('fix_ikkeys.py', 'fix_ikkeys_cam.py')) else None
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if argv and argv[0].endswith('.blend'):
    bpy.ops.wm.save_as_mainfile(filepath=argv[0], compress=True); print('SAVED', argv[0])
