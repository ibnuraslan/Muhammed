"""Shared helpers (from C27 FortyFruitTree v201 lib.py, reused for C30 PillSkier v201)."""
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
    """key hide_render + hide_viewport together (LESSONS 2.14). The first key after frame 1 also keys the
    opposite state at frame 1, so an object is never hidden before its first event by extrapolation."""
    ad = o.animation_data
    has = ad is not None and ad.action is not None and any(fc.data_path == 'hide_render' for fc in iter_fcurves(ad.action))
    if not has and frame > 1:
        o.hide_render = not hidden; o.hide_viewport = not hidden
        o.keyframe_insert('hide_render', frame=1); o.keyframe_insert('hide_viewport', frame=1)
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
def look_euler(loc, tgt, roll=0.0):
    d = (Vector(tgt) - Vector(loc))
    q = d.to_track_quat('-Z', 'Y')
    e = q.to_euler('XYZ')
    if roll:
        e.y += 0  # roll is applied around view axis below
    return e

def camera_from_keys(cam, keys, f0=1, f1=2574):
    """keys: list of (frame, (x,y,z), (tx,ty,tz), lens). Monotone cubic per channel, keyed every frame (level horizon)."""
    keys = sorted(keys, key=lambda k: k[0])
    kl = [k for k in keys if k[1] is not None]          # target-only keys (loc None) steer the aim, e.g. a level pan
    fr = [k[0] for k in kl]; frt = [k[0] for k in keys]
    ch = [pchip(fr, [k[1][i] for k in kl]) for i in range(3)]
    ct = [pchip(frt, [k[2][i] for k in keys]) for i in range(3)]
    cl = pchip(fr, [k[3] for k in kl])
    prev = None
    for f in range(f0, f1 + 1):
        loc = Vector([c(f) for c in ch]); tgt = Vector([c(f) for c in ct])
        e = look_euler(loc, tgt)
        if prev is not None:
            e.make_compatible(prev)
        prev = e
        cam.location = loc; cam.rotation_euler = e; cam.data.lens = cl(f)
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
        cam.data.keyframe_insert('lens', frame=f)
    for idb in (cam, cam.data):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'

# ---------------- face: shape key beats
FACE_KEYS = ['eyes_wide', 'brows_up', 'brows_down', 'brows_angry', 'brows_sad', 'smile', 'smile_L', 'smile_R', 'frown',
             'vis_A', 'vis_E', 'vis_O', 'vis_M', 'happy', 'sad', 'angry', 'surprised', 'stubborn', 'annoyed', 'regret']
EXPR = {
    'neutral': {},
    'content': {'smile': 0.25, 'happy': 0.1},
    'friendly': {'happy': 0.75, 'brows_up': 0.25},
    'sell': {'happy': 0.9, 'brows_up': 0.6, 'eyes_wide': 0.2},
    'surprise': {'surprised': 1.0},
    'suspicious': {'brows_down': 0.5, 'brows_angry': 0.3, 'frown': 0.2},
    'stubborn': {'stubborn': 1.0},
    'disappointed': {'brows_sad': 0.7, 'brows_up': 0.3, 'frown': 0.45},
    'proud': {'happy': 0.6, 'brows_up': 0.3},
    'smug': {'smile_L': 0.7, 'smile': 0.3, 'brows_up': 0.25},
    'annoyed': {'annoyed': 1.0},
    'angry': {'angry': 0.9},
    'tired': {'sad': 0.35, 'brows_sad': 0.4, 'frown': 0.3},
    'sad': {'sad': 0.85},
    'regret': {'regret': 1.0},
    'sigh': {'sad': 0.6, 'brows_sad': 0.6, 'vis_O': 0.25},
}
def face_beats(body, beats, f_end):
    """beats: list of (frame, expr_name, ramp_frames). Keys every FACE_KEY at the start (previous expr) and end of each ramp."""
    kb = body.data.shape_keys.key_blocks
    cur = {k: 0.0 for k in FACE_KEYS}
    def key_all(f, vals):
        for k in FACE_KEYS:
            if k in kb:
                kb[k].value = vals.get(k, 0.0); kb[k].keyframe_insert('value', frame=f)
    key_all(1, cur)
    for f, name, ramp in sorted(beats):
        key_all(f, cur)
        new = {k: 0.0 for k in FACE_KEYS}; new.update(EXPR[name])
        key_all(f + ramp, new); cur = new
    key_all(f_end, cur)

def blinks(body, frames, dur=None):
    """standard blink 10 f: close 3, hold 2, open 5; (frame, 'slow') -> 20 f"""
    kb = body.data.shape_keys.key_blocks
    for item in frames:
        f, slow = (item, False) if isinstance(item, int) else (item[0], True)
        c, h, o = (5, 6, 9) if slow else (3, 2, 5)
        for k in ('blink_L', 'blink_R'):
            if k not in kb: continue
            for ff, v in ((f - 1, 0.0), (f + c, 1.0), (f + c + h, 1.0), (f + c + h + o, 0.0)):
                kb[k].value = v; kb[k].keyframe_insert('value', frame=ff)

def auto_blinks(explicit, f0, f1, gap=(130, 210), seed=1):
    import random
    rnd = random.Random(seed); allf = list(explicit)
    fr = [e if isinstance(e, int) else e[0] for e in explicit]
    f = f0 + 40
    while f < f1:
        if all(abs(f - e) > 70 for e in fr): allf.append(f)
        f += rnd.randint(*gap)
    return sorted(allf, key=lambda x: x if isinstance(x, int) else x[0])

def mat_pbr(name, tdir, base=None, rough=None, scale=1.0, tint=None, bump=0.4, proj='BOX'):
    """Poly Haven texture folder -> material with box projection in object space (diff/rough/nor_gl)."""
    import glob, os
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    def tex(pat, cs):
        fs = sorted(glob.glob(os.path.join(tdir, pat)) + glob.glob(os.path.join(tdir, 'textures', pat)))
        if not fs: return None
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(fs[0], check_existing=True)
        t.image.colorspace_settings.name = cs; t.projection = proj; t.projection_blend = 0.3
        L.new(mp.outputs['Vector'], t.inputs['Vector']); return t
    d = tex('*diff*', 'sRGB'); r = tex('*rough*', 'Non-Color'); n = tex('*nor_gl*', 'Non-Color')
    if d:
        if tint:
            mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
            L.new(d.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (*srgb(tint), 1); L.new(mx.outputs[2], P.inputs['Base Color'])
        else: L.new(d.outputs['Color'], P.inputs['Base Color'])
    if r: L.new(r.outputs['Color'], P.inputs['Roughness'])
    if rough is not None and not r: P.inputs['Roughness'].default_value = rough
    if n:
        nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = bump; L.new(n.outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], P.inputs['Normal'])
    return m

def emit_mat(name, hexc, strength=6.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    e = N.new('ShaderNodeEmission'); e.name = 'E'; e.inputs['Color'].default_value = (*srgb(hexc), 1); e.inputs['Strength'].default_value = strength
    L.new(e.outputs[0], N['Material Output'].inputs[0]); return m

def import_glb(path, coll_, name):
    """import a GLB under one empty root; returns root (objects moved into coll_)."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name, None); coll_.objects.link(root)
    for o in new:
        link(o, coll_)
        if o.parent is None: o.parent = root
    return root, new
