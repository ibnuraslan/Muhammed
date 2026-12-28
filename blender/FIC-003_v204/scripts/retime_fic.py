"""Cut-aware retime of the built film onto the client VO (timemap.py).
- FilmCam (+ its data) and MAIN's root are RE-SAMPLED per new frame: t = unwarp(n), clamped inside the shot that owns n
  (so a hard cut never shows an in-between camera); everything else (sparse keys) is warped key by key.
- frame range -> timemap.END; the VO is put in the sequencer.
blender -b film.blend --python retime_fic.py -- VO.mp3 OUT.blend"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timemap as TM
from clib import iter_fcurves
a = sys.argv[sys.argv.index('--') + 1:]; VO, OUT = a[0], a[1]
sc = bpy.context.scene; OB = bpy.data.objects
cuts = sorted(sc['SHOT_STARTS'])
def shot_of(t):
    s = cuts[0]
    for c in cuts:
        if c <= t + 1e-6: s = c
    return s
def clamp_t(n):
    t = TM.unwarp(n); s = shot_of(TM.unwarp(n))
    # the new frame's own shot: the shot whose warped start is <= n
    own = cuts[0]
    for c in cuts:
        if TM.warp(c) <= n + 1e-6: own = c
    nxt = [c for c in cuts if c > own]; hi = (nxt[0] - 1) if nxt else TM.PLAN_END
    return min(max(t, own), hi)
RESAMPLE = [OB['FilmCam'], OB['FilmCam'].data, OB['Grafter_ROOT']]
done = set()
for idb in RESAMPLE:
    act = idb.animation_data.action
    if act.name in done: continue          # Blender 5: object + data can share one slotted action
    done.add(act.name)
    fcs = list(iter_fcurves(act))
    data = {}
    for fc in fcs:
        data[(fc.data_path, fc.array_index)] = [fc.evaluate(clamp_t(n)) for n in range(1, TM.END + 1)]
    for fc in fcs:
        vals = data[(fc.data_path, fc.array_index)]
        fc.keyframe_points.clear(); fc.keyframe_points.add(len(vals))
        for i, v in enumerate(vals):
            kp = fc.keyframe_points[i]; kp.co = (i + 1, v); kp.interpolation = 'LINEAR'
        fc.update()
NC = lambda c: math.ceil(TM.warp(c) - 1e-6)      # first new frame of the shot starting at plan frame c (camera rule above)
def wclamp(k):
    own = max([c for c in cuts if c <= k + 1e-6] or [cuts[0]]); nxt = [c for c in cuts if c > k + 1e-6]
    lo = NC(own) if own > 1 else -1e9; hi = (NC(nxt[0]) - 1) if nxt else 1e9
    return min(max(TM.warp(k), lo), hi)
n = 0
for act in bpy.data.actions:
    if act.name in done: continue
    for fc in iter_fcurves(act):
        for kp in fc.keyframe_points:
            x0 = kp.co.x; x1 = wclamp(x0)
            kp.handle_left.x = x1 + (kp.handle_left.x - x0) * 0.5; kp.handle_right.x = x1 + (kp.handle_right.x - x0) * 0.5
            kp.co.x = x1; n += 1
        fc.update()
# motion blur must never sample across a hard cut: for every new cut frame N, any channel whose keys straddle N within
# 1.5 frames holds its old value until N-0.45 and its new value from there (shutter 0.35 -> frame N samples N-0.175..N+0.175)
NEWCUTS = sorted({NC(c) for c in cuts if c > 1})
held = 0
for act in bpy.data.actions:
    for fc in iter_fcurves(act):
        kps = fc.keyframe_points
        if len(kps) < 2: continue
        for N in NEWCUTS:
            # resampled curves have keys at every integer: make N-1 constant and add N-0.45 with value(N)
            prev = [k for k in kps if N - 1.5 < k.co.x < N]; nxt = [k for k in kps if N <= k.co.x <= N + 1.5]
            if not prev or not nxt: continue
            kp0 = max(prev, key=lambda k: k.co.x); kp1 = min(nxt, key=lambda k: k.co.x)
            if abs(kp1.co.y - kp0.co.y) < 1e-6: continue
            kp0.interpolation = 'CONSTANT'
            if kp1.co.x > N - 0.45 + 1e-3:
                k = kps.insert(N - 0.45, kp1.co.y); k.interpolation = 'CONSTANT'
            held += 1
        fc.update()
print('cut holds', held)
sc.frame_start, sc.frame_end = 1, TM.END
sc['SHOT_STARTS_VO'] = [NC(c) for c in cuts]
se = sc.sequence_editor or sc.sequence_editor_create()
for s in list(se.strips): se.strips.remove(s)
se.strips.new_sound('VO', VO, 1, 1)
sc.frame_set(1)
print('RETIMED warped keys', n, 'resampled', len(RESAMPLE), 'end', TM.END)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
