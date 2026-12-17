"""Shared helpers for HighwayHouse v102 (exec'd or imported from the build scripts)."""
import bpy, math
from mathutils import Vector

FPS = 60
def F(t):
    """VO seconds -> film frame"""
    return 1 + round(t * FPS)

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c

def link(o, c):
    for u in list(o.users_collection):
        u.objects.unlink(o)
    c.objects.link(o)
    return o

def flat(name, hexc, rough=0.5, emit=0.0, metal=0.0, spec=0.5):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*srgb(hexc), 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    if emit:
        p.inputs['Emission Color'].default_value = (*srgb(hexc), 1)
        p.inputs['Emission Strength'].default_value = emit
    return m

def key_hide(o, frame, hidden):
    """key hide_render + hide_viewport together (LESSONS 2.14)"""
    o.hide_render = hidden; o.hide_viewport = hidden
    o.keyframe_insert('hide_render', frame=frame); o.keyframe_insert('hide_viewport', frame=frame)
    for fc in (o.animation_data.action.fcurves if hasattr(o.animation_data.action, 'fcurves') else []):
        pass

def set_interp(obj_or_id, interp='BEZIER'):
    ad = getattr(obj_or_id, 'animation_data', None)
    if not ad or not ad.action:
        return
    for fc in iter_fcurves(ad.action):
        for k in fc.keyframe_points:
            k.interpolation = interp

def iter_fcurves(action):
    """Blender 5 layered actions: walk layers/strips/channelbags; fall back to .fcurves"""
    try:
        for layer in action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    for fc in cb.fcurves:
                        yield fc
        return
    except AttributeError:
        pass
    for fc in action.fcurves:
        yield fc

def pchip(xs, ys):
    """monotone cubic (Fritsch-Carlson) interpolator, no overshoot (LESSONS 2.11)"""
    n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n
    m[0] = d[0] if n > 1 else 0; m[-1] = d[-1] if n > 1 else 0
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0:
            m[i] = 0.0
        else:
            w1 = 2 * h[i] + h[i - 1]; w2 = h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    def f(x):
        if x <= xs[0]: return ys[0]
        if x >= xs[-1]: return ys[-1]
        i = max(j for j in range(n - 1) if xs[j] <= x)
        t = (x - xs[i]) / h[i]
        h00 = 2 * t ** 3 - 3 * t ** 2 + 1; h10 = t ** 3 - 2 * t ** 2 + t
        h01 = -2 * t ** 3 + 3 * t ** 2; h11 = t ** 3 - t ** 2
        return h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1]
    return f

def gn_ids(o, mod='GN'):
    ng = o.modifiers[mod].node_group
    return {s.name: s.identifier for s in ng.interface.items_tree if getattr(s, 'in_out', '') == 'INPUT'}

def gn_set(o, name, val, mod='GN'):
    sid = gn_ids(o, mod)[name]
    getattr(o.modifiers[mod].properties.inputs, sid).value = val

def gn_key(o, name, frame, val=None, mod='GN', interp=None):
    sid = gn_ids(o, mod)[name]
    if val is not None:
        getattr(o.modifiers[mod].properties.inputs, sid).value = val
    o.keyframe_insert(f'modifiers["{mod}"].properties.inputs.{sid}.value', frame=frame)
