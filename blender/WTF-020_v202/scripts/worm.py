"""WTF-020 worm tree (Ramisyllis): 2D branching tree on the sponge cut face, groove mask image, curve objects with growth,
glow pulse, tip glow, wriggle (shape keys + simple-expression drivers), head with palps/eyes, stolons."""
import bpy, math, random
import numpy as np
from mathutils import Vector as V
from slib import srgb, mat_basic, emit_mat

ELL = (2.1, 3.1)            # tree must stay inside this ellipse (slab coords, metres)

def inside(p, m=0.0):
    return (p.x / (ELL[0] - m)) ** 2 + (p.y / (ELL[1] - m)) ** 2 < 1.0

def gen_tree(seed=4, gmax=6):
    rnd = random.Random(seed)
    segs = []            # dict: pts (list of V 2D), r0, r1, gen, parent, children, tip
    allpts = []
    def clear(p, own):
        for q, sid in allpts:
            if sid in own: continue
            if (q - p).length < 0.075: return False
        return True
    def grow(p0, d, gen, r, L, parent):
        n = max(6, int(L / 0.07))
        pts = [p0.copy()]; ang = math.atan2(d.y, d.x); p = p0.copy()
        for i in range(n):
            ang += rnd.uniform(-0.16, 0.16)
            p = p + V((math.cos(ang), math.sin(ang))) * (L / n)
            pts.append(p.copy())
        sid = len(segs)
        own = {sid, parent}
        if not all(inside(q, 0.05) for q in pts): return None
        if not all(clear(q, own) for q in pts[2:]): return None
        seg = dict(pts=pts, r0=r, r1=r * 0.86, gen=gen, parent=parent, children=[], tip=True, id=sid)
        segs.append(seg)
        for q in pts: allpts.append((q, sid))
        if gen < gmax:
            dend = (pts[-1] - pts[-2]).normalized()
            nk = 3 if (gen >= 1 and rnd.random() < 0.5) else 2
            spreads = [-1, 1] if nk == 2 else [-1, 0, 1]
            for s in spreads:
                for tr in range(6):
                    a = math.radians(rnd.uniform(24, 42)) * s + (math.radians(rnd.uniform(-12, 12)) if s == 0 else 0)
                    a += (tr % 2 * 2 - 1) * math.radians(14) * (tr // 2 + (tr % 2))
                    c, sn = math.cos(a), math.sin(a)
                    nd = V((dend.x * c - dend.y * sn, dend.x * sn + dend.y * c))
                    ch = grow(pts[-1], nd, gen + 1, r * 0.87, L * rnd.uniform(0.70, 0.82), sid)
                    if ch is not None:
                        seg['children'].append(ch); seg['tip'] = False; break
        return sid
    grow(V((0.0, -2.55)), V((0.0, 1.0)), 0, 0.058, 0.95, -1)
    for sg in segs:                      # stretch along the face so the tree fills it (head stays at the bottom)
        sg['pts'] = [V((p.x, -2.55 + (p.y + 2.55) * 1.36)) for p in sg['pts']]
    return segs

def mask_image(segs, name, W=1024, H=1536, sx=4.4, sy=6.6, pores=(), path=None):
    """greyscale: 1 = flat cut face, lower = groove (depth ~ worm radius), pores deeper. image covers x in [-sx/2,sx/2], y in [-sy/2,sy/2]."""
    m = np.ones((H, W), np.float32)
    ppm = W / sx
    def stamp(p, rad, depth):
        cx = (p.x + sx / 2) * ppm; cy = (p.y + sy / 2) * ppm; rp = rad * ppm
        x0, x1 = int(max(0, cx - rp - 2)), int(min(W, cx + rp + 3)); y0, y1 = int(max(0, cy - rp - 2)), int(min(H, cy + rp + 3))
        if x1 <= x0 or y1 <= y0: return
        yy, xx = np.mgrid[y0:y1, x0:x1]
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / max(rp, 1e-3)
        v = 1.0 - depth * np.clip(1.0 - d ** 2, 0, 1) ** 0.5
        m[y0:y1, x0:x1] = np.minimum(m[y0:y1, x0:x1], v)
    for s in segs:
        pts = s['pts']; n = len(pts)
        for i in range(n - 1):
            a, b = pts[i], pts[i + 1]; L = (b - a).length; k = max(2, int(L / 0.012))
            for j in range(k):
                t = (i + j / k) / (n - 1); r = s['r0'] + (s['r1'] - s['r0']) * t
                stamp(a.lerp(b, j / k), r * 1.55, 0.55 * r / 0.058 + 0.25)
    for p, rad in pores: stamp(p, rad, 1.0)
    # blur (separable box x2) for soft groove edges
    for _ in range(2):
        k = 3; m = (np.roll(m, k, 1) + np.roll(m, -k, 1) + m) / 3; m = (np.roll(m, k, 0) + np.roll(m, -k, 0) + m) / 3
    img = bpy.data.images.new(name, W, H, alpha=False, float_buffer=False)
    px = np.ones((H, W, 4), np.float32); px[..., 0] = m; px[..., 1] = m; px[..., 2] = m
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = path; img.file_format = 'PNG'; img.save()
    bpy.data.images.remove(img)
    img = bpy.data.images.load(path); img.name = name; img.colorspace_settings.name = 'Non-Color'; img.pack()
    return img

def worm_mat(name, base='#F2A36B'):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    P.inputs['Roughness'].default_value = 0.32; P.inputs['Coat Weight'].default_value = 0.35
    P.inputs['Subsurface Weight'].default_value = 0.15; P.inputs['Subsurface Radius'].default_value = (0.02, 0.01, 0.006)
    uv = N.new('ShaderNodeUVMap'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs[0], sep.inputs[0])
    def attr(nm):
        a = N.new('ShaderNodeAttribute'); a.attribute_type = 'OBJECT'; a.attribute_name = nm; return a.outputs['Fac']
    def math_(op, a, b=None, clamp=False):
        n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L.new(x, n.inputs[i])
        return n.outputs[0]
    U = sep.outputs['X']
    # segment rings: sin(U * rings * 2pi) -> bump + slight colour banding
    # v202: the rings scroll along the body (peristaltic crawl), ~1.3 rings/s, direction per object ('crawl' = +-1)
    tv = N.new('ShaderNodeValue'); tv.name = 'Time'
    fct = tv.outputs[0].driver_add('default_value'); fct.driver.type = 'SCRIPTED'; fct.driver.expression = 'frame/60'
    phase = math_('SUBTRACT', math_('MULTIPLY', U, attr('rings')), math_('MULTIPLY', tv.outputs[0], math_('MULTIPLY', attr('crawl'), 1.3)))
    ring = math_('SINE', math_('MULTIPLY', phase, 6.2832))
    rb = math_('MULTIPLY', math_('ADD', ring, 1.0), 0.5)
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.55; bump.inputs['Distance'].default_value = 0.01
    L.new(rb, bump.inputs['Height']); L.new(bump.outputs[0], P.inputs['Normal'])
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.inputs[6].default_value = (*srgb('#E8835A'), 1); mix.inputs[7].default_value = (*srgb(base), 1)
    L.new(rb, mix.inputs['Factor']); L.new(mix.outputs[2], P.inputs['Base Color'])
    # glow: travelling pulse (object prop 'pulse' = U position) + tip glow (object prop 'glow')
    dpul = math_('DIVIDE', math_('SUBTRACT', U, attr('pulse')), 0.10)
    win = math_('EXPONENT', math_('MULTIPLY', math_('MULTIPLY', dpul, dpul), -1.0))
    tipw = math_('MULTIPLY', attr('glow'), math_('POWER', U, 6.0))
    em = math_('ADD', math_('MULTIPLY', win, 5.0), math_('MULTIPLY', tipw, 7.0))
    P.inputs['Emission Color'].default_value = (*srgb('#FFD25A'), 1); L.new(em, P.inputs['Emission Strength'])
    add_neon(m, attr)
    return m

def add_neon(m, attr=None):
    """v202 highlight (client, Dec 28): the object's OWN outline glows neon (rim / edge glow), keeps its colours.
    Strength = object prop 'neon' (0..1, keyed only while the VO names it)."""
    N = m.node_tree.nodes; L = m.node_tree.links; out = N['Material Output']
    src = out.inputs['Surface'].links[0].from_socket
    if attr is None:
        def attr(nm):
            a = N.new('ShaderNodeAttribute'); a.attribute_type = 'OBJECT'; a.attribute_name = nm; return a.outputs['Fac']
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.2; L.new(lw.outputs['Facing'], pw.inputs[0])
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(pw.outputs[0], mu.inputs[0]); L.new(attr('neon'), mu.inputs[1])
    mu2 = N.new('ShaderNodeMath'); mu2.operation = 'MULTIPLY'; mu2.inputs[1].default_value = 14.0; L.new(mu.outputs[0], mu2.inputs[0])
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb('#8CFFF4'), 1); L.new(mu2.outputs[0], em.inputs['Strength'])
    ad = N.new('ShaderNodeAddShader'); L.new(src, ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], out.inputs['Surface'])

def drv(idb, path, expr, idx=-1):
    fc = idb.driver_add(path) if idx < 0 else idb.driver_add(path, idx)
    fc.driver.type = 'SCRIPTED'; fc.driver.expression = expr
    return fc

def make_curve(name, pts3, radii, coll, mat, bevel_res=3):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1.0; cu.bevel_resolution = bevel_res
    cu.use_fill_caps = True; cu.resolution_u = 6; cu.bevel_factor_mapping_end = 'SPLINE'
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts3) - 1)
    for p, q, r in zip(sp.points, pts3, radii): p.co = (q.x, q.y, q.z, 1.0); p.radius = r
    sp.use_endpoint_u = True; sp.order_u = 4
    o = bpy.data.objects.new(name, cu); coll.objects.link(o); cu.materials.append(mat)
    o['pulse'] = -1.0; o['glow'] = 0.0; o['neon'] = 0.0; o['crawl'] = 1.0
    L = sum((pts3[i + 1] - pts3[i]).length for i in range(len(pts3) - 1)); o['rings'] = L / (max(radii) * 1.5); o['length'] = L
    o.visible_shadow = True
    return o

def wriggle(o, pts3, amp, w, ph, env='tip'):
    """two lateral shape keys (sin / cos phase along the body) driven by sin/cos(frame*w+ph): a travelling wave."""
    o.shape_key_add(name='Basis')
    n = len(pts3)
    ks = []
    for kname, sh in (('wA', 0.0), ('wB', math.pi / 2)):
        k = o.shape_key_add(name=kname); k.value = 0.0
        for i in range(n):
            t = i / (n - 1)
            d = (pts3[min(i + 1, n - 1)] - pts3[max(i - 1, 0)]); d.z = 0; d.normalize()
            side = V((-d.y, d.x, 0))
            e = {'tip': t ** 1.3, 'mid': math.sin(math.pi * t), 'all': 1.0}[env]
            off = side * amp * e * math.sin(t * 2 * math.pi * 1.3 + sh)
            k.data[i].co = pts3[i] + off
        ks.append(k)
    drv(ks[0], 'value', f'sin(frame*{w:.3f}+{ph:.2f})'); drv(ks[1], 'value', f'cos(frame*{w:.3f}+{ph:.2f})')
    # the two keys add: keep both non-negative-safe by allowing the slider range
    for k in ks: k.slider_min = -1.0; k.slider_max = 1.0

def key_prop(o, prop, pairs, interp='LINEAR'):
    for f, v in pairs:
        o[prop] = v; o.keyframe_insert(f'["{prop}"]', frame=f)
    if o.animation_data and o.animation_data.action:
        from slib import iter_fcurves
        for fc in iter_fcurves(o.animation_data.action):
            if fc.data_path == f'["{prop}"]':
                for k in fc.keyframe_points: k.interpolation = interp

def eye_mat():
    m = bpy.data.materials.new('WormEye'); m.use_nodes = True; P = m.node_tree.nodes['Principled BSDF']
    P.inputs['Base Color'].default_value = (0.01, 0.008, 0.008, 1); P.inputs['Roughness'].default_value = 0.08; P.inputs['Coat Weight'].default_value = 1.0
    add_neon(m)
    return m

def sphere(name, r, loc, mat, coll, seg=16):
    me = bpy.data.meshes.new(name); import bmesh
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); coll.objects.link(o); o.location = loc; me.materials.append(mat); return o

def make_head(name, coll, wmat, emat, r=0.07):
    """worm front end: rounded prostomium + 3 antennae + 2 palps + 4 eye dots. local +X = forward."""
    root = bpy.data.objects.new(name, None); coll.objects.link(root)
    h = sphere(name + '_Pro', r, (0, 0, 0), wmat, coll, 24); h.scale = (1.35, 1.0, 0.85); h.parent = root
    h['rings'] = 0.0; h['pulse'] = -1.0; h['glow'] = 0.0; h['neon'] = 0.0; h['crawl'] = 0.0
    for i, (y, z) in enumerate(((0.32, 0.42), (-0.32, 0.42), (0.18, 0.62), (-0.18, 0.62))):
        e = sphere(f'{name}_Eye{i}', r * (0.17 if i < 2 else 0.13), (r * (0.55 if i < 2 else 0.25), r * y * 1.6, r * z), emat, coll, 12)
        e.parent = root
    parts = []
    for i, (yy, zz, ln, rr) in enumerate(((0.0, 0.55, 2.6, 0.10), (0.42, 0.45, 2.1, 0.09), (-0.42, 0.45, 2.1, 0.09),
                                          (0.55, -0.25, 1.1, 0.22), (-0.55, -0.25, 1.1, 0.22))):
        p0 = V((r * 1.0, r * yy, r * zz)); dirv = V((1.0, yy * 0.8, 0.5 if i < 3 else -0.1)).normalized()
        pts = [p0 + dirv * (r * ln * t) + V((0, 0, r * 0.4 * math.sin(t * 2.5))) for t in (0, 0.33, 0.66, 1.0)]
        c = make_curve(f'{name}_Ant{i}', pts, [rr * r, rr * r * 0.8, rr * r * 0.55, rr * r * 0.3], coll, wmat, 2)
        c.parent = root; c['rings'] = 3.0 if i < 3 else 1.5
        parts.append(c)
    return root, h, parts
