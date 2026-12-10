"""Shared keyframe helpers for the v004 build scripts (exec'd by 11_stage.py and 12_hands.py)."""
def kins(fc, f, v, options=None, interp='LINEAR'):
    """insert/replace a key and set its interpolation (insert() returns None when it replaces in some builds)"""
    k = fc.keyframe_points.insert(f, v, options=options or {'FAST', 'REPLACE'})
    if k is None: k = min(fc.keyframe_points, key=lambda x: abs(x.co.x - f))
    k.interpolation = interp; return k

def chans(idblock):
    ad = idblock.animation_data
    if not ad or not ad.action: return []
    act = ad.action
    try:
        return list(act.fcurves)
    except AttributeError:
        return [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]

def rig_curves(rig):
    out = [(rig, fc) for fc in chans(rig)]
    for c in rig.children_recursive:
        out += [(c, fc) for fc in chans(c)]
        if c.type == 'MESH' and c.data.shape_keys: out += [(c, fc) for fc in chans(c.data.shape_keys)]
    return out

def rekey(fc, f0, f1, samples, interp='LINEAR', cut=True):
    """replace keys in [f0, f1] by samples {frame: value}; hard cut at both ends (constant at f0-1 and f1)"""
    # the curve outside [f0, f1] must not move: removing keys re-shapes the neighbouring Bezier segments, so the
    # original values are baked on every frame from the last key before f0 and up to the first key after f1
    ks = [k.co.x for k in fc.keyframe_points]
    ka = max([x for x in ks if x < f0 - 1 - 1e-3], default=f0 - 1); kb = min([x for x in ks if x > f1 + 1 + 1e-3], default=f1 + 1)
    # (the boundary keys ka / kb themselves stay exactly as they are: value, interpolation and outer handle)
    keep = {f: fc.evaluate(f) for f in list(range(int(round(ka)) + 1, f0)) + list(range(f1 + 1, int(round(kb))))}
    if ka >= f0 - 1: keep[f0 - 1] = fc.evaluate(f0 - 1)
    if kb <= f1 + 1: keep[f1 + 1] = fc.evaluate(f1 + 1)
    hold = {}
    for k in fc.keyframe_points:
        if abs(k.co.x - ka) < 1e-3: hold["a"] = (k.handle_left_type, k.handle_left.copy())
        if abs(k.co.x - kb) < 1e-3: hold["b"] = (k.handle_right_type, k.handle_right.copy())
    idx = [i for i, k in enumerate(fc.keyframe_points) if ka + 1e-3 < k.co.x < kb - 1e-3]
    for i in reversed(idx):
        fc.keyframe_points.remove(fc.keyframe_points[i], fast=True)
    for f, v in sorted(samples.items()):
        kins(fc, f, v, options={'FAST'}, interp=interp)
    for f, v in keep.items():
        kins(fc, f, v, options={'FAST'}, interp='LINEAR')
    fc.update()
    for k in fc.keyframe_points:                 # the outer handles of the two boundary keys stay as they were
        if "a" in hold and abs(k.co.x - ka) < 1e-3: k.handle_left_type = 'FREE'; k.handle_left = hold["a"][1]
        if "b" in hold and abs(k.co.x - kb) < 1e-3: k.handle_right_type = 'FREE'; k.handle_right = hold["b"][1]
    if cut:
        for k in fc.keyframe_points:
            if abs(k.co.x - (f0 - 1)) < 1e-3 or abs(k.co.x - f1) < 1e-3: k.interpolation = 'CONSTANT'

