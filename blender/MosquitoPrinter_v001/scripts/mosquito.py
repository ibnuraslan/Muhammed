"""Procedural stylized Aedes mosquito (1 unit = 1 mm). Head toward +Y, lateral X, up Z.
Root origin = thorax centre; feet rest on z = -FEET_Z. Parts are separate objects in a hierarchy so they can be keyed:
parts['abdomen'], parts['wingL'/'wingR'] (hinge empties), parts['antL'/'antR'], parts['legs'] (6 hip empties), parts['proboscis']."""
import bpy, bmesh, math
from mathutils import Vector, Matrix

V = lambda *a: Vector(a)
FEET_Z = 1.55
PROB_BASE = V(0.0, 1.32, -0.12)
PROB_DIR = V(0.0, 0.83, -0.56).normalized()
PROB_LEN = 2.25
PROB_TIP = PROB_BASE + PROB_DIR * PROB_LEN


def _mat(name, base, rough=0.35, **kw):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Roughness'].default_value = rough
    for k, v in kw.items(): b.inputs[k].default_value = v
    return m


def materials():
    chitin = _mat('MQ2_Chitin', (0.035, 0.03, 0.035), 0.5, **{'Coat Weight': 0.15, 'Coat Roughness': 0.35,
                                                               'Sheen Weight': 0.5, 'Sheen Tint': (0.6, 0.75, 1.0, 1)})
    scales = _mat('MQ2_WhiteScales', (0.92, 0.93, 0.97), 0.35, **{'Sheen Weight': 0.8, 'Coat Weight': 0.3})
    # compound eyes: dark red-bronze, hex facets (Voronoi bump) with thin-film iridescence
    eye = _mat('MQ2_Eye', (0.18, 0.03, 0.02), 0.18, **{'Thin Film Thickness': 380.0, 'Thin Film IOR': 1.6, 'Coat Weight': 1.0})
    nt = eye.node_tree
    if not any(n.type == 'TEX_VORONOI' for n in nt.nodes):
        vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 28.0; vo.feature = 'DISTANCE_TO_EDGE'
        tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Max'].default_value = 0.08
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.8; bp.inputs['Distance'].default_value = 0.01
        nt.links.new(vo.outputs['Distance'], mr.inputs['Value']); nt.links.new(mr.outputs[0], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], nt.nodes['Principled BSDF'].inputs['Normal'])
    # wings: clear membrane, rainbow thin film, dark veins (wave bands along the span + a few cross veins)
    wing = _mat('MQ2_Wing', (0.8, 0.88, 0.95), 0.06, **{'Transmission Weight': 1.0, 'Thin Film Thickness': 520.0,
                                                         'Thin Film IOR': 1.45, 'IOR': 1.3})
    nt = wing.node_tree; b = nt.nodes['Principled BSDF']
    if not any(n.type == 'TEX_WAVE' for n in nt.nodes):
        tc = nt.nodes.new('ShaderNodeTexCoord')
        wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
        wv.inputs['Scale'].default_value = 3.2; wv.inputs['Distortion'].default_value = 1.5; wv.inputs['Detail'].default_value = 1.0
        nt.links.new(tc.outputs['UV'], wv.inputs['Vector'])
        vr = nt.nodes.new('ShaderNodeMapRange'); vr.inputs['From Min'].default_value = 0.9; vr.inputs['From Max'].default_value = 0.97
        nt.links.new(wv.outputs['Fac'], vr.inputs['Value'])
        vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 2.5
        nt.links.new(tc.outputs['UV'], vo.inputs['Vector'])
        vr2 = nt.nodes.new('ShaderNodeMapRange'); vr2.inputs['From Min'].default_value = 0.02; vr2.inputs['From Max'].default_value = 0.0
        nt.links.new(vo.outputs['Distance'], vr2.inputs['Value'])
        mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'
        nt.links.new(vr.outputs[0], mx.inputs[0]); nt.links.new(vr2.outputs[0], mx.inputs[1])
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
        mix.inputs[6].default_value = (0.8, 0.88, 0.95, 1); mix.inputs[7].default_value = (0.05, 0.04, 0.05, 1)
        nt.links.new(mx.outputs[0], mix.inputs['Factor']); nt.links.new(mix.outputs[2], b.inputs['Base Color'])
        inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
        nt.links.new(mx.outputs[0], inv.inputs[1]); nt.links.new(inv.outputs[0], b.inputs['Transmission Weight'])
        al = nt.nodes.new('ShaderNodeMapRange'); al.inputs['To Min'].default_value = 0.45; al.inputs['To Max'].default_value = 1.0
        nt.links.new(mx.outputs[0], al.inputs['Value']); nt.links.new(al.outputs[0], b.inputs['Alpha'])
    hair = _mat('MQ2_Hair', (0.12, 0.1, 0.09), 0.4)
    leg = _mat('MQ2_Leg', (0.04, 0.032, 0.03), 0.55, **{'Sheen Weight': 0.3})
    return dict(chitin=chitin, scales=scales, eye=eye, wing=wing, hair=hair, leg=leg)


def _obj(name, bm, col, mats, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); col.objects.link(o)
    if any(k in name for k in ('Thorax', 'Head', 'Abdomen', 'Eyes')):
        sd = o.modifiers.new('sub', 'SUBSURF'); sd.levels = 1; sd.render_levels = 2
    for m in mats: me.materials.append(m)
    return o


def _tube(bm, pts, radii, seg=10, mat_fn=None, cap=True):
    """Tapered tube through points. mat_fn(t) -> material index per ring band."""
    rings = []
    n = len(pts)
    for i, (p, r) in enumerate(zip(pts, radii)):
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        a = d.orthogonal().normalized(); b = d.cross(a)
        rings.append([bm.verts.new(p + (a * math.cos(k * 2 * math.pi / seg) + b * math.sin(k * 2 * math.pi / seg)) * r) for k in range(seg)])
    for i in range(n - 1):
        mi = mat_fn(i / (n - 1)) if mat_fn else 0
        for k in range(seg):
            f = bm.faces.new((rings[i][k], rings[i][(k + 1) % seg], rings[i + 1][(k + 1) % seg], rings[i + 1][k]))
            f.material_index = mi
    if cap:
        f = bm.faces.new(list(reversed(rings[0]))); f.material_index = mat_fn(0) if mat_fn else 0
        f = bm.faces.new(rings[-1]); f.material_index = mat_fn(1) if mat_fn else 0


def _ellipsoid(bm, c, rx, ry, rz, u=24, v=16, fn=None, mi=0):
    m = Matrix.Translation(c) @ Matrix.Diagonal((rx, ry, rz, 1))
    res = bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1.0, matrix=m)
    for f in {f for vv in res['verts'] for f in vv.link_faces}: f.material_index = mi
    if fn:
        for vv in res['verts']: vv.co = fn(vv.co)
    return res


def _poly(t, pts):
    """Polyline interpolation of control points by parameter t in [0,1]."""
    n = len(pts) - 1; x = t * n; i = min(int(x), n - 1); f = x - i
    return pts[i].lerp(pts[i + 1], f)


def build(tag, col):
    M = materials()
    root = bpy.data.objects.new('Mosquito' + tag, None); col.objects.link(root); root.empty_display_size = 2
    def child(o, parent=root):
        o.parent = parent; return o
    # thorax: hunched ellipsoid with a raised scutum
    bm = bmesh.new()
    _ellipsoid(bm, V(0, 0.05, 0.0), 0.5, 0.78, 0.62, 32, 20,
               fn=lambda co: co + V(0, 0, 0.14 * max(0.0, co.z) * max(0.0, 1 - abs(co.y - 0.1) / 0.8)))
    # white lyre-shaped scale stripes on the scutum (Aedes) as thin raised strips
    for sx in (-0.17, 0.17):
        pts = [V(sx * 0.6, 0.55, 0.42), V(sx, 0.2, 0.68), V(sx, -0.3, 0.6), V(sx * 0.8, -0.6, 0.35)]
        _tube(bm, [p for p in pts], [0.035] * 4, 6, lambda t: 1)
    tho = child(_obj('MQ_Thorax' + tag, bm, col, [M['chitin'], M['scales']]))
    # head with two big faceted compound eyes
    hd = bpy.data.objects.new('MQ_HeadPivot' + tag, None); col.objects.link(hd); child(hd); hd.location = (0, 0.82, 0.05)
    bm = bmesh.new(); _ellipsoid(bm, V(0, 0.22, 0), 0.34, 0.33, 0.33, 24, 16)
    head = child(_obj('MQ_Head' + tag, bm, col, [M['chitin']]), hd)
    bm = bmesh.new()
    for sx in (-1, 1): _ellipsoid(bm, V(sx * 0.17, 0.26, 0.04), 0.24, 0.27, 0.3, 32, 24)
    eyes = child(_obj('MQ_Eyes' + tag, bm, col, [M['eye']]), hd)
    # proboscis (slender, slightly tapered, dark) and two short palps
    bm = bmesh.new()
    pts = [PROB_BASE - hd.location + PROB_DIR * (PROB_LEN * t) for t in [i / 16 for i in range(17)]]
    _tube(bm, pts, [0.05 - 0.028 * (i / 16) ** 0.8 for i in range(17)], 10, None)
    prob = child(_obj('MQ_Proboscis' + tag, bm, col, [M['chitin']]), hd)
    bm = bmesh.new()
    for sx in (-0.07, 0.07):
        p0 = PROB_BASE - hd.location + V(sx, 0, 0.02)
        _tube(bm, [p0 + PROB_DIR * (0.55 * t) + V(sx * 0.4 * t, 0, 0) for t in (0, 0.5, 1)], [0.03, 0.028, 0.02], 8, lambda t: 1 if t > 0.6 else 0)
    child(_obj('MQ_Palps' + tag, bm, col, [M['chitin'], M['scales']]), hd)
    # feathery antennae: a filament with whorls of fine hairs
    ants = {}
    for side, sx in (('L', -1), ('R', 1)):
        piv = bpy.data.objects.new(f'MQ_Ant{side}{tag}', None); col.objects.link(piv); child(piv, hd)
        piv.location = (sx * 0.07, 0.48, 0.12)
        bm = bmesh.new()
        dirv = V(sx * 0.35, 0.75, 0.55).normalized(); L = 1.35
        pts = [dirv * (L * t) + V(0, 0, -0.12 * t * t) for t in [i / 14 for i in range(15)]]
        _tube(bm, pts, [0.022 - 0.012 * i / 14 for i in range(15)], 6, None)
        for w in range(1, 13):
            t = w / 13; c = _poly(t, pts); hl = 0.22 * (1 - 0.55 * t)
            for k in range(8):
                a = k * 2 * math.pi / 8
                ax = dirv.orthogonal().normalized(); bx = dirv.cross(ax)
                out = (ax * math.cos(a) + bx * math.sin(a)) * hl + dirv * 0.05
                _tube(bm, [c, c + out * 0.5, c + out], [0.006, 0.004, 0.002], 4, None, cap=False)
        ants[side] = piv
        child(_obj(f'MQ_Antenna{side}{tag}', bm, col, [M['hair']]), piv)
    # abdomen: 8 tapered segments, black with white basal bands, slightly drooping
    abd_p = bpy.data.objects.new('MQ_AbdPivot' + tag, None); col.objects.link(abd_p); child(abd_p); abd_p.location = (0, -0.55, -0.05)
    bm = bmesh.new()
    spine = [V(0, -0.0, 0.0), V(0, -0.9, -0.12), V(0, -1.9, -0.18), V(0, -2.8, -0.12), V(0, -3.5, 0.0)]
    rad = lambda t: 0.36 * (1 - 0.62 * t ** 1.3)
    nseg = 8
    for sgi in range(nseg):
        t0 = sgi / nseg; t1 = (sgi + 1) / nseg
        ts = [t0 + (t1 - t0) * k / 6 for k in range(7)]
        pts = [_poly(t, spine) for t in ts]
        rr = [rad(t) * (0.88 + 0.12 * math.sin(math.pi * k / 6)) for k, t in enumerate(ts)]
        _tube(bm, pts, rr, 16, lambda t: 1 if t < 0.12 else 0)
    abd = child(_obj('MQ_Abdomen' + tag, bm, col, [M['chitin'], M['scales']]), abd_p)
    # wings: veined membranes on hinge empties; rest pose folded back over the abdomen
    wings = {}
    for side, sx in (('L', -1), ('R', 1)):
        hinge = bpy.data.objects.new(f'MQ_WingHinge{side}{tag}', None); col.objects.link(hinge); child(hinge)
        hinge.location = (sx * 0.28, 0.1, 0.5); hinge.rotation_mode = 'ZXY'
        bm = bmesh.new(); nu, nv = 24, 6; Lw, Ww = 3.1, 0.62
        uvl = bm.loops.layers.uv.new()
        grid = []
        for i in range(nu + 1):
            u = i / nu; half = Ww * (math.sin(math.pi * min(1, u * 1.08)) ** 0.7) * (0.35 + 0.65 * u ** 0.4) / 2 + 0.02
            row = []
            for j in range(nv + 1):
                v = j / nv
                row.append(bm.verts.new(V(sx * (-half + 2 * half * v) * 0.0 + 0.0, -u * Lw, 0.0) + V(sx * (2 * v - 1) * half, 0, 0)))
            grid.append(row)
        for i in range(nu):
            for j in range(nv):
                f = bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
                for lp, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))):
                    lp[uvl].uv = (a / nu, b / nv)
        w = _obj(f'MQ_Wing{side}{tag}', bm, col, [M['wing']], True)
        sol = w.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.004
        child(w, hinge)
        wings[side] = hinge
    # six banded legs: hip empty -> leg mesh (coxa, femur, tibia, 5 tarsi), white rings at the tarsal joints
    legs = []
    hips = [(0.32, 0.4), (0.38, 0.02), (0.32, -0.32)]           # (lateral offset, y) for fore, mid, hind
    for li, (hx, hy) in enumerate(hips):
        for sx in (-1, 1):
            hip = bpy.data.objects.new(f'MQ_Hip{li}{"LR"[sx > 0]}{tag}', None); col.objects.link(hip); child(hip)
            hip.location = (sx * hx * 0.6, hy, -0.42); hip.rotation_mode = 'XYZ'
            if li == 0:   # fore legs reach forward
                J = [V(0, 0, 0), V(sx * 0.35, 0.2, -0.2), V(sx * 0.9, 1.5, 0.75), V(sx * 1.3, 2.9, -0.4), V(sx * 1.45, 3.9, -1.13)]
            elif li == 1:  # mid legs out to the side
                J = [V(0, 0, 0), V(sx * 0.35, 0.0, -0.2), V(sx * 1.6, 0.3, 0.75), V(sx * 2.7, 0.2, -0.3), V(sx * 3.5, 0.1, -1.13)]
            else:         # hind legs back and raised at the tips (typical Aedes)
                J = [V(0, 0, 0), V(sx * 0.3, -0.2, -0.2), V(sx * 1.2, -1.5, 0.7), V(sx * 1.6, -3.0, -0.3), V(sx * 1.7, -3.9, -1.13),
                     V(sx * 1.75, -4.6, -0.6)]
            for _ in range(3):   # Chaikin smoothing: rounded knee and ankle joints
                NJ = [J[0]]
                for k in range(len(J) - 1):
                    NJ += [J[k].lerp(J[k + 1], 0.25), J[k].lerp(J[k + 1], 0.75)]
                NJ.append(J[-1]); J = NJ
            bm = bmesh.new()
            # dense samples along the polyline
            seglen = [(J[k + 1] - J[k]).length for k in range(len(J) - 1)]; tot = sum(seglen)
            samples = 60; pts, rr = [], []
            for i in range(samples + 1):
                d = tot * i / samples; k = 0
                while k < len(seglen) - 1 and d > seglen[k]: d -= seglen[k]; k += 1
                p = J[k].lerp(J[k + 1], min(1, d / seglen[k]))
                pts.append(p); rr.append(0.036 * (1 - 0.75 * i / samples) + 0.008)
            def band(t, tot=tot):
                # white rings near the joints of the tarsi (last ~40% of the leg)
                return 1 if (t > 0.5 and (t * 16) % 1.0 < 0.3) or (0.28 < t < 0.31) else 0
            _tube(bm, pts, rr, 8, band)
            leg = child(_obj(f'MQ_Leg{li}{"LR"[sx > 0]}{tag}', bm, col, [M['leg'], M['scales']]), hip)
            legs.append(hip)
    # fine bristles on the thorax
    bm = bmesh.new()
    import random
    rnd = random.Random(7)
    for k in range(120):
        a = rnd.uniform(0, 2 * math.pi); z = rnd.uniform(0.0, 0.9)
        p = V(0.5 * math.cos(a) * math.sqrt(1 - z * z), 0.05 + 0.78 * math.sin(a) * math.sqrt(1 - z * z) * 0.9, 0.62 * z)
        n = V(p.x / 0.5, (p.y - 0.05) / 0.78, p.z / 0.62).normalized()
        _tube(bm, [p, p + n * 0.12 + V(0, -0.06, 0), p + n * 0.22 + V(0, -0.15, 0)], [0.008, 0.005, 0.002], 4, None, cap=False)
    child(_obj('MQ_Bristles' + tag, bm, col, [M['hair']]))
    root.rotation_mode = 'XYZ'
    return root, dict(abdomen=abd_p, wingL=wings['L'], wingR=wings['R'], antL=ants['L'], antR=ants['R'], legs=legs,
                      proboscis=prob, head=hd, all=[o for o in col.objects])


def wings_rest(parts, f):
    for side, sx in (('wingL', -1), ('wingR', 1)):
        h = parts[side]; h.rotation_euler = (0.06, 0, sx * -0.12); h.keyframe_insert('rotation_euler', frame=f)


def wings_flap(parts, f0, f1):
    """Fast flap (blurs with motion blur): wings swing out to the side and beat up/down every 2 frames."""
    for f in range(f0, f1 + 1, 2):
        s = 1 if ((f - f0) // 2) % 2 == 0 else -1
        for side, sx in (('wingL', -1), ('wingR', 1)):
            h = parts[side]; h.rotation_euler = (0.0, sx * s * 0.9, sx * 1.25); h.keyframe_insert('rotation_euler', frame=f)
