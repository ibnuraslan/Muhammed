"""v14 patch (ESC-005_v205), client STORY ORDER rule (Dec 28): nothing appears before the VO introduces it.
Applied after fix_v13.py. Frame numbers are film frames (60 fps), VO word times from VO_words.json:
- counter tower: '1 YEAR' lands on 'in a single year' (f198, was f114); '5,000,000,000+' on 'more than five billion'
  (f441, was f389); '160+ YEARS' counts on 'keep running for' and lands on 'more than 160 years' (f1524);
  label 'ONE GATE' with the count (f1451)
- generations stands 1 and 2 rise on 'a pregnant woman' (f1734) and 'her child could' (f1839)
- '100 GATES' sign on '100 security gates' (f2255)
- globe: walk trail on 'you could walk' (f2829), bike on 'cycle around it' (f2951), 'SEVERAL' on 'several times'
  (f2988), boat on 'sail around it' (f3055), '10+' on 'more than ten times' (f3101), '100s' on 'hundreds of times' (f3246)
blender -b IN --python fix_v13.py --python fix_v14.py -- OUT.blend"""
import bpy, sys
sc = bpy.context.scene
def fcs(o):
    ad = o.animation_data
    if not ad or not ad.action: return []
    a = ad.action
    try: return list(a.fcurves)
    except Exception: pass
    out = []
    for l in a.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out
def remap_obj(o, fn, lo=-1e9, hi=1e9):
    for c in fcs(o):
        for k in c.keyframe_points:
            if lo <= k.co.x <= hi:
                nx = fn(k.co.x); d = nx - k.co.x; k.co.x = nx; k.handle_left.x += d; k.handle_right.x += d
        c.update()
def pw(anchors):
    A = sorted(anchors)
    def f(x):
        if x <= A[0][0]: return x
        for (a0, b0), (a1, b1) in zip(A, A[1:]):
            if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
        return x
    return f
# tower: piecewise remap of all state-switch keys (identity outside the changed spans)
T = pw([(1, 1), (100.0, 184.0), (116.0, 200.0), (340.0, 425.0), (392.0, 441.0), (880.0, 880.0),
        (1338.0, 1338.0), (1339.0, 1451.0), (1498.7, 1524.0), (1558.5, 1558.5)])   # 160+ spin on 'keep running for'
n = 0
for o in bpy.data.objects:
    if o.name.startswith(('Tower_', 'TowerLbl_')): remap_obj(o, T); n += 1
print('TOWER objs remapped', n)
def shift_on(name_prefix, old_on, new_on):
    for o in bpy.data.objects:
        if o.name.startswith(name_prefix):
            for c in fcs(o):
                if c.data_path in ('hide_render', 'hide_viewport'):
                    for k in c.keyframe_points:
                        if abs(k.co.x - old_on) < 1.0: k.co.x = new_on; k.handle_left.x = new_on - 1; k.handle_right.x = new_on + 1
                    c.update()
for nm, a, b in (('Badge_SEVERAL', 2888.1, 2988), ('Badge_10+', 3014.7, 3101), ('Badge_100s', 3144.8, 3246)): shift_on(nm, a, b)
for o in bpy.data.objects:                                   # 100 GATES state switch (empty -> text) on the VO word
    if o.name.startswith('GatesSign_'):
        remap_obj(o, lambda x: 2255.0 if abs(x - 2231.9) < 1.0 else x)
# walk trail: appears and starts growing on 'you could walk'
tw = bpy.data.objects['TrailWalk0']
remap_obj(tw, lambda x: 2829.0 if abs(x - 2773.7) < 1.0 else x)
# tokens: hidden until their VO line
for nm, f_on in (('TokBike', 2951), ('TokBoat', 3055)):
    o = bpy.data.objects[nm]
    for ob in [o] + list(o.children_recursive):
        ob.hide_render = True; ob.keyframe_insert('hide_render', frame=1)
        ob.hide_render = False; ob.keyframe_insert('hide_render', frame=f_on)
        for c in fcs(ob):
            if c.data_path == 'hide_render':
                for k in c.keyframe_points: k.interpolation = 'CONSTANT'
# generations stands 1 and 2 rise on their VO words (all keys before the hide-at-end key shift)
for nm, d in (('Stand1', 65.0), ('Stand2', 70.0)):
    st = bpy.data.objects[nm]
    for ob in [st] + list(st.children_recursive):
        remap_obj(ob, lambda x, d=d: x + d if 1.5 < x < 2000 else x)
sc.frame_set(1)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if argv and argv[0].endswith('.blend'):
    bpy.ops.wm.save_as_mainfile(filepath=argv[0], compress=True); print('SAVED', argv[0])
