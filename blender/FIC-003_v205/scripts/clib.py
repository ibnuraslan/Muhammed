"""Shared helpers for ConcreteDrain v201 (C22), adapted from C32 HighwayHouse v201 hlib.py."""
import bpy, bmesh, math, os, glob
from mathutils import Vector, Matrix, Euler

FPS = 60
def F(t):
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

def link_to(o, c):
    for u in list(o.users_collection):
        u.objects.unlink(o)
    c.objects.link(o)
    return o

def mat_basic(name, hexc, rough=0.5, metal=0.0, emit=0.0, emit_col=None, coat=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*srgb(hexc), 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    p.inputs['Coat Weight'].default_value = coat
    if emit:
        p.inputs['Emission Color'].default_value = (*srgb(emit_col or hexc), 1)
        p.inputs['Emission Strength'].default_value = emit
    return m

def emit_mat(name, hexc, strength=6.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    e = N.new('ShaderNodeEmission'); e.name = 'E'; e.inputs['Color'].default_value = (*srgb(hexc), 1)
    e.inputs['Strength'].default_value = strength
    L.new(e.outputs[0], N['Material Output'].inputs[0]); return m

def _tex(folder, key):
    fs = sorted(glob.glob(os.path.join(folder, 'textures', f'*_{key}_*')))
    jp = [f for f in fs if f.endswith('.jpg') or f.endswith('.png')]
    return (jp or fs or [None])[0]

def pbr(name, folder, scale=1.0, tint=None, tint_fac=0.0, rough_mul=1.0, bump=1.0, coord='UV', bright=1.0):
    """Poly Haven texture set -> Principled material. coord 'UV' or 'Object' (box-projected)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale)
    L.new(tc.outputs['UV' if coord == 'UV' else 'Object'], mp.inputs['Vector'])
    def img(key, non_color):
        p = _tex(folder, key)
        if not p: return None
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p, check_existing=True)
        if non_color: t.image.colorspace_settings.name = 'Non-Color'
        if coord != 'UV': t.projection = 'BOX'; t.projection_blend = 0.25
        L.new(mp.outputs[0], t.inputs['Vector']); return t
    d = img('diff', False) or img('col_1', False) or img('col', False); n = img('nor_gl', True); r = img('rough', True)
    col = d.outputs['Color']
    if tint:
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = tint_fac
        L.new(col, mx.inputs[6]); mx.inputs[7].default_value = (*srgb(tint), 1); col = mx.outputs[2]
    if bright != 1.0:
        hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value = bright; L.new(col, hs.inputs['Color']); col = hs.outputs['Color']
    L.new(col, P.inputs['Base Color'])
    if r:
        mr = N.new('ShaderNodeMath'); mr.operation = 'MULTIPLY'; mr.inputs[1].default_value = rough_mul; mr.use_clamp = True
        L.new(r.outputs['Color'], mr.inputs[0]); L.new(mr.outputs[0], P.inputs['Roughness'])
    if n:
        nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = bump
        L.new(n.outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], P.inputs['Normal'])
    m['diff_node'] = d.name
    return m

def import_glb(path, coll_, name, target_size=None, axis='max', ground=True, keep_empties=False):
    """Import a GLB, join nothing, parent everything under one empty named `name`, scale to target_size (m) and drop on z=0."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name, None); coll_.objects.link(root)
    for o in new:
        link_to(o, coll_)
        if o.parent is None: o.parent = root
    bpy.context.view_layer.update()
    meshes = [o for o in new if o.type == 'MESH']
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    if target_size:
        dim = mx - mn
        s = target_size / (max(dim) if axis == 'max' else dim['xyz'.index(axis)])
        root.scale = (s, s, s)
        bpy.context.view_layer.update()
        pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
        mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    c = (mn + mx) / 2
    root.location = (root.location.x - c.x, root.location.y - c.y, root.location.z - (mn.z if ground else c.z))
    bpy.context.view_layer.update()
    return root, meshes

def bake_root(root, coll_, name):
    """Join all meshes under an import root into one mesh object (applies transforms). Returns the object."""
    ms = [o for o in root.children_recursive if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms:
        o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]
    for o in ms:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active; ob.name = name
    for e in [o for o in root.children_recursive] + [root]:
        if e.name in bpy.data.objects and e != ob and e.type != 'MESH':
            bpy.data.objects.remove(e, do_unlink=True)
    bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
    link_to(ob, coll_)
    return ob

def iter_fcurves(action):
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

def set_interp(idb, interp='LINEAR'):
    ad = getattr(idb, 'animation_data', None)
    if not ad or not ad.action: return
    for fc in iter_fcurves(ad.action):
        for k in fc.keyframe_points: k.interpolation = interp

def key_hide(o, frame, hidden):
    ad = o.animation_data
    has = ad is not None and ad.action is not None and any(fc.data_path == 'hide_render' for fc in iter_fcurves(ad.action))
    if not has and frame > 1:
        o.hide_render = not hidden; o.hide_viewport = not hidden
        o.keyframe_insert('hide_render', frame=1); o.keyframe_insert('hide_viewport', frame=1)
    o.hide_render = hidden; o.hide_viewport = hidden
    o.keyframe_insert('hide_render', frame=frame); o.keyframe_insert('hide_viewport', frame=frame)

def show_ranges(o, ranges, f_end=2600):
    """visible only inside [(a,b),...]"""
    key_hide(o, 1, True)
    for a, b in ranges:
        key_hide(o, max(1, a), False); key_hide(o, b + 1, True)

def pchip(xs, ys):
    n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n
    m[0] = d[0] if n > 1 else 0; m[-1] = d[-1] if n > 1 else 0
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0: m[i] = 0.0
        else:
            w1 = 2 * h[i] + h[i - 1]; w2 = h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    def f(x):
        if n == 1: return ys[0]
        if x <= xs[0]: return ys[0]
        if x >= xs[-1]: return ys[-1]
        i = max(j for j in range(n - 1) if xs[j] <= x)
        t = (x - xs[i]) / h[i]
        h00 = 2 * t ** 3 - 3 * t ** 2 + 1; h10 = t ** 3 - 2 * t ** 2 + t
        h01 = -2 * t ** 3 + 3 * t ** 2; h11 = t ** 3 - t ** 2
        return h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1]
    return f

def bevel_all(o, w=0.01, seg=2):
    if o.type != 'MESH': return
    b = o.modifiers.new('Bevel', 'BEVEL'); b.width = w; b.segments = seg; b.limit_method = 'ANGLE'; b.harden_normals = False
