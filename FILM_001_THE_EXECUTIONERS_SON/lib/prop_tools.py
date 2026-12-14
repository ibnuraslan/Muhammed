"""Helpers for building props: mesh/curve builders (paths, tubes, strips, twisted rope, lathe, Coons
patches) and add-ons for lib/look.toon materials (painted specular highlights, wood grain, colour
attribute tint, weave, decal slot). look.toon is never modified; the add-ons splice extra nodes in
front of its final Emission node.
"""
import math
import random

import bmesh
import bpy
from mathutils import Vector, Matrix, noise

from look import toon, flat


# ----------------------------------------------------------------------------------------------- objects
def link(o, parent=None, coll=None):
    (coll or bpy.context.scene.collection).objects.link(o)
    if parent is not None:
        o.parent = parent
    return o


def mesh_obj(name, bm, mat=None, parent=None, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    link(o, parent)
    if mat is not None:
        for m in (mat if isinstance(mat, (list, tuple)) else [mat]):
            me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = smooth
    return o


def bevel(o, width=0.003, segments=2, angle=35, limit="ANGLE"):
    m = o.modifiers.new("bevel", "BEVEL")
    m.width = width
    m.segments = segments
    m.limit_method = limit
    if limit == "ANGLE":
        m.angle_limit = math.radians(angle)
    m.harden_normals = False
    return m


def subsurf(o, level=1):
    m = o.modifiers.new("subd", "SUBSURF")
    m.levels = m.render_levels = level
    return m


def auto_smooth(o, angle=40):
    """Shade-smooth with sharp edges above `angle` (keeps bevel highlights crisp)."""
    me = o.data
    for e in me.edges:
        pass
    try:
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], selected_editable_objects=[o]):
            bpy.ops.object.shade_auto_smooth(angle=math.radians(angle))
    except Exception:
        try:
            with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], selected_editable_objects=[o]):
                bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))
        except Exception as ex:
            print("auto_smooth failed", ex)
    o.select_set(False)


def empty(name, loc=(0, 0, 0), parent=None, size=0.1):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = size
    e.location = loc
    return link(e, parent)


def set_color_attr(o, fn, name="paint"):
    """Per-corner colour attribute from fn(local co, normal) -> (r,g,b), evaluated once per vertex."""
    me = o.data
    ca = me.color_attributes.get(name) or me.color_attributes.new(name, "FLOAT_COLOR", "CORNER")
    cols = [(*fn(v.co, v.normal), 1.0) for v in me.vertices]
    for lp in me.loops:
        ca.data[lp.index].color = cols[lp.vertex_index]
    return ca


# ------------------------------------------------------------------------------------------------ curves
def catmull(pts, n_per=8, closed=False):
    """Smooth path through control points (centripetal-ish Catmull-Rom)."""
    P = [Vector(p) for p in pts]
    out = []
    m = len(P)
    rng = range(m) if closed else range(m - 1)
    for i in rng:
        p0 = P[(i - 1) % m] if closed else P[max(i - 1, 0)]
        p1 = P[i]
        p2 = P[(i + 1) % m]
        p3 = P[(i + 2) % m] if closed else P[min(i + 2, m - 1)]
        for k in range(n_per):
            t = k / n_per
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    if not closed:
        out.append(P[-1].copy())
    return out


def frames(path, closed=False, up=Vector((0, 0, 1))):
    """Parallel-transport frames (tangent, normal, binormal) along a polyline."""
    n = len(path)
    T = []
    for i in range(n):
        if closed:
            d = path[(i + 1) % n] - path[i - 1]
        else:
            d = path[min(i + 1, n - 1)] - path[max(i - 1, 0)]
        T.append(d.normalized())
    N0 = T[0].cross(up)
    if N0.length < 1e-4:
        N0 = T[0].cross(Vector((1, 0, 0)))
    N0.normalize()
    Ns = [N0]
    for i in range(1, n):
        q = T[i - 1].rotation_difference(T[i])
        Ns.append((q @ Ns[-1]).normalized())
    Bs = [T[i].cross(Ns[i]).normalized() for i in range(n)]
    return T, Ns, Bs


def path_length(path):
    return sum((path[i + 1] - path[i]).length for i in range(len(path) - 1))


def tube(name, path, radius, mat, parent=None, seg=10, closed=False, radius_fn=None, cap=True,
         ellipse=(1.0, 1.0), twist=0.0, bump=None):
    """Mesh tube along a polyline. radius_fn(t)->scale, bump(t, angle)->scale (for twisted/knotted looks)."""
    path = [Vector(p) for p in path]
    T, N, B = frames(path, closed)
    bm = bmesh.new()
    rings = []
    n = len(path)
    L = path_length(path)
    acc = 0.0
    for i, p in enumerate(path):
        if i:
            acc += (path[i] - path[i - 1]).length
        t = acc / max(L, 1e-6)
        r = radius * (radius_fn(t) if radius_fn else 1.0)
        ring = []
        for k in range(seg):
            a = 2 * math.pi * k / seg + twist * acc
            s = bump(t, a) if bump else 1.0
            off = N[i] * math.cos(a) * r * ellipse[0] * s + B[i] * math.sin(a) * r * ellipse[1] * s
            ring.append(bm.verts.new(p + off))
        rings.append(ring)
    nr = len(rings) if closed else len(rings) - 1
    for i in range(nr):
        r0, r1 = rings[i], rings[(i + 1) % len(rings)]
        for k in range(seg):
            bm.faces.new((r0[k], r0[(k + 1) % seg], r1[(k + 1) % seg], r1[k]))
    if cap and not closed:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    o = mesh_obj(name, bm, mat, parent)
    return o


def twisted_rope(name, path, radius, mat, parent=None, strands=3, twist_len=0.035, seg=8, closed=False,
                 n_per=None):
    """Rope from `strands` helical strands around `path` (a polyline). Returns one joined mesh object."""
    path = [Vector(p) for p in path]
    T, N, B = frames(path, closed)
    L = path_length(path)
    sr = radius * 0.56
    bm = bmesh.new()
    for s in range(strands):
        ph = 2 * math.pi * s / strands
        rings = []
        acc = 0.0
        for i, p in enumerate(path):
            if i:
                acc += (path[i] - path[i - 1]).length
            a = ph + 2 * math.pi * acc / twist_len
            c = p + (N[i] * math.cos(a) + B[i] * math.sin(a)) * radius * 0.48
            # strand cross-section: circle in the plane spanned by radial dir and tangent-ish
            rad = (N[i] * math.cos(a) + B[i] * math.sin(a))
            tan = T[i].cross(rad).normalized()
            ring = []
            for k in range(seg):
                b = 2 * math.pi * k / seg
                ring.append(bm.verts.new(c + (rad * math.cos(b) + tan * math.sin(b)) * sr))
            rings.append(ring)
        nr = len(rings) if closed else len(rings) - 1
        for i in range(nr):
            r0, r1 = rings[i], rings[(i + 1) % len(rings)]
            for k in range(seg):
                bm.faces.new((r0[k], r0[(k + 1) % seg], r1[(k + 1) % seg], r1[k]))
        if not closed:
            bm.faces.new(list(reversed(rings[0])))
            bm.faces.new(rings[-1])
    return mesh_obj(name, bm, mat, parent)


def resample(path, step):
    """Resample a polyline at roughly uniform spacing."""
    path = [Vector(p) for p in path]
    out = [path[0]]
    carry = 0.0
    for i in range(len(path) - 1):
        a, b = path[i], path[i + 1]
        d = (b - a).length
        pos = step - carry
        while pos <= d:
            out.append(a.lerp(b, pos / d))
            pos += step
        carry = d - (pos - step)
    if (out[-1] - path[-1]).length > step * 0.3:
        out.append(path[-1])
    return out


def strip(name, path, width_fn, thick, mat, parent=None, side_fn=None):
    """A flat strip (leather wrap, trim) along `path`. side_fn(i, point)->unit vector for the width
    direction; default is the frame normal."""
    path = [Vector(p) for p in path]
    T, N, B = frames(path)
    bm = bmesh.new()
    n = len(path)
    rows = []
    for i, p in enumerate(path):
        t = i / (n - 1)
        w = width_fn(t) if callable(width_fn) else width_fn
        sd = side_fn(i, p) if side_fn else N[i]
        up = T[i].cross(sd).normalized()
        row = [bm.verts.new(p + sd * w / 2 + up * thick / 2), bm.verts.new(p - sd * w / 2 + up * thick / 2),
               bm.verts.new(p - sd * w / 2 - up * thick / 2), bm.verts.new(p + sd * w / 2 - up * thick / 2)]
        rows.append(row)
    for i in range(n - 1):
        a, b = rows[i], rows[i + 1]
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bm.faces.new(list(reversed(rows[0])))
    bm.faces.new(rows[-1])
    return mesh_obj(name, bm, mat, parent)


def lathe(name, profile, mat, parent=None, seg=48, wobble=0.0, seed=0):
    """Revolve a (r, z) profile around Z. Optional organic wobble."""
    bm = bmesh.new()
    rings = []
    for j, (r, z) in enumerate(profile):
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            w = 1 + wobble * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, z * 4 + seed)))
            if r < 1e-5:
                ring = [bm.verts.new((0, 0, z))]
                break
            ring.append(bm.verts.new((math.cos(a) * r * w, math.sin(a) * r * w, z)))
        rings.append(ring)
    for j in range(len(rings) - 1):
        r0, r1 = rings[j], rings[j + 1]
        if len(r0) == 1 and len(r1) == 1:
            continue
        if len(r0) == 1:
            for i in range(seg):
                bm.faces.new((r0[0], r1[(i + 1) % seg], r1[i]))
        elif len(r1) == 1:
            for i in range(seg):
                bm.faces.new((r0[i], r0[(i + 1) % seg], r1[0]))
        else:
            for i in range(seg):
                bm.faces.new((r0[i], r0[(i + 1) % seg], r1[(i + 1) % seg], r1[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_obj(name, bm, mat, parent)


def coons(top, bot, left, right, u, v):
    """Bilinear Coons patch; top/bot are functions of u, left/right of v (v=0 top, v=1 bottom)."""
    a = top(u) * (1 - v) + bot(u) * v
    b = left(v) * (1 - u) + right(v) * u
    c = (top(0) * (1 - u) * (1 - v) + top(1) * u * (1 - v) + bot(0) * (1 - u) * v + bot(1) * u * v)
    return a + b - c


def polyline_fn(pts):
    """Arc-length parametrised function f(t), t in 0..1, through a polyline (Vector list)."""
    pts = [Vector(p) for p in pts]
    acc = [0.0]
    for i in range(1, len(pts)):
        acc.append(acc[-1] + (pts[i] - pts[i - 1]).length)
    L = acc[-1]

    def f(t):
        s = max(0.0, min(1.0, t)) * L
        for i in range(1, len(pts)):
            if s <= acc[i] or i == len(pts) - 1:
                d = acc[i] - acc[i - 1]
                k = 0 if d < 1e-9 else (s - acc[i - 1]) / d
                return pts[i - 1].lerp(pts[i], min(1, max(0, k)))
    return f


# --------------------------------------------------------------------------------------- material add-ons
def _emit(m):
    for nd in m.node_tree.nodes:
        if nd.type == "EMISSION":
            return nd


def _splice(m):
    """Return (nodes, links, socket currently feeding the emission colour, emission colour input)."""
    em = _emit(m)
    nt = m.node_tree
    src = em.inputs["Color"].links[0].from_socket
    return nt.nodes, nt.links, src, em.inputs["Color"]


def add_spec(m, color=(1.0, 0.97, 0.9), rough=0.25, lo=0.25, hi=0.45, amount=1.0, streak=0.0,
             streak_scale=(60, 4), aniso=0.0, streak_cover=0.5):
    """Painted specular highlight: a glossy lobe from the real lights, thresholded into a hard-edged
    painted shape and screened over the toon colour. `streak` breaks it into vertical rain streaks."""
    n, l, src, dst = _splice(m)
    g = n.new("ShaderNodeBsdfGlossy")
    g.inputs["Roughness"].default_value = rough
    if aniso:
        g.inputs["Anisotropy"].default_value = aniso
    s2r = n.new("ShaderNodeShaderToRGB")
    l.new(g.outputs[0], s2r.inputs[0])
    bw = n.new("ShaderNodeRGBToBW")
    l.new(s2r.outputs[0], bw.inputs[0])
    # brush breakup of the highlight edge
    tc = n.new("ShaderNodeTexCoord")
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 90.0
    nz.inputs["Detail"].default_value = 2.0
    l.new(tc.outputs["Object"], nz.inputs["Vector"])
    br = n.new("ShaderNodeMath")
    br.operation = "MULTIPLY_ADD"
    br.inputs[1].default_value = 0.35
    br.inputs[2].default_value = 0.82
    l.new(nz.outputs["Fac"], br.inputs[0])
    ad = n.new("ShaderNodeMath")
    ad.operation = "MULTIPLY"
    l.new(br.outputs[0], ad.inputs[0])
    l.new(bw.outputs[0], ad.inputs[1])
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = lo
    mr.inputs["From Max"].default_value = hi
    mr.inputs["To Max"].default_value = amount
    l.new(ad.outputs[0], mr.inputs["Value"])
    fac = mr.outputs["Result"]
    if streak:
        mp = n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (streak_scale[0], streak_scale[0], streak_scale[1])
        l.new(tc.outputs["Object"], mp.inputs["Vector"])
        st = n.new("ShaderNodeTexNoise")
        st.inputs["Scale"].default_value = 1.0
        st.inputs["Detail"].default_value = 1.0
        l.new(mp.outputs[0], st.inputs["Vector"])
        sr = n.new("ShaderNodeMapRange")
        sr.inputs["From Min"].default_value = 0.62 - 0.2 * streak_cover
        sr.inputs["From Max"].default_value = 0.70 - 0.2 * streak_cover
        sr.inputs["To Min"].default_value = 1 - streak
        l.new(st.outputs["Fac"], sr.inputs["Value"])
        mul = n.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        l.new(fac, mul.inputs[0])
        l.new(sr.outputs["Result"], mul.inputs[1])
        fac = mul.outputs[0]
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "SCREEN"
    mix.clamp_result = True
    l.new(fac, mix.inputs["Factor"])
    l.new(src, mix.inputs["A"])
    mix.inputs["B"].default_value = (*color, 1)
    l.new(mix.outputs["Result"], dst)
    return m


def add_grain(m, scale=9.0, axis="Z", dark=0.55, distortion=6.0, stretch=12.0, knots=0.0, light=None):
    """Wood grain breakup: stretched, distorted bands multiplied (and optionally lightened) into the colour."""
    n, l, src, dst = _splice(m)
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    sc = {"X": (1 / stretch, 1, 1), "Y": (1, 1 / stretch, 1), "Z": (1, 1, 1 / stretch)}[axis]
    mp.inputs["Scale"].default_value = sc
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 6.0
    nz.inputs["Distortion"].default_value = distortion * 0.2
    l.new(mp.outputs[0], nz.inputs["Vector"])
    wv = n.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = scale * 0.5
    wv.inputs["Distortion"].default_value = distortion
    wv.inputs["Detail"].default_value = 3.0
    wv.wave_profile = "SAW"
    wv.bands_direction = "X" if axis != "X" else "Y"
    l.new(mp.outputs[0], wv.inputs["Vector"])
    mx = n.new("ShaderNodeMath")
    mx.operation = "MULTIPLY"
    l.new(wv.outputs["Factor"], mx.inputs[0])
    l.new(nz.outputs["Factor"], mx.inputs[1])
    cr = n.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.12
    cr.color_ramp.elements[0].color = (dark, dark * 0.95, dark * 0.9, 1)
    cr.color_ramp.elements[1].position = 0.5
    cr.color_ramp.elements[1].color = (1, 1, 1, 1)
    l.new(mx.outputs[0], cr.inputs[0])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    l.new(src, mix.inputs["A"])
    l.new(cr.outputs["Color"], mix.inputs["B"])
    l.new(mix.outputs["Result"], dst)
    return m


def add_attr_tint(m, attr="paint", amount=1.0):
    """Multiply the painted colour by a colour attribute (hand-'painted' scars, stains, wear)."""
    n, l, src, dst = _splice(m)
    at = n.new("ShaderNodeAttribute")
    at.attribute_name = attr
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    # factor = attribute alpha (1 where painted, 0 when the object has no such attribute)
    fm = n.new("ShaderNodeMath")
    fm.operation = "MULTIPLY"
    fm.inputs[1].default_value = amount
    l.new(at.outputs["Alpha"], fm.inputs[0])
    l.new(fm.outputs[0], mix.inputs["Factor"])
    l.new(src, mix.inputs["A"])
    l.new(at.outputs["Color"], mix.inputs["B"])
    l.new(mix.outputs["Result"], dst)
    return m


def add_weave(m, scale=900.0, amount=0.25):
    """Coarse sack-cloth weave + slubs (darkening threads), object space."""
    n, l, src, dst = _splice(m)
    tc = n.new("ShaderNodeTexCoord")
    wa = n.new("ShaderNodeTexWave")
    wa.inputs["Scale"].default_value = scale
    wa.bands_direction = "X"
    wb = n.new("ShaderNodeTexWave")
    wb.inputs["Scale"].default_value = scale
    wb.bands_direction = "Z"
    for w in (wa, wb):
        w.inputs["Distortion"].default_value = 1.5
        l.new(tc.outputs["Object"], w.inputs["Vector"])
    mx = n.new("ShaderNodeMath")
    mx.operation = "MULTIPLY"
    l.new(wa.outputs["Factor"], mx.inputs[0])
    l.new(wb.outputs["Factor"], mx.inputs[1])
    sl = n.new("ShaderNodeTexNoise")
    sl.inputs["Scale"].default_value = 25
    sl.inputs["Detail"].default_value = 4
    l.new(tc.outputs["Object"], sl.inputs["Vector"])
    ad = n.new("ShaderNodeMath")
    ad.operation = "MULTIPLY_ADD"
    ad.inputs[1].default_value = 0.6
    l.new(mx.outputs[0], ad.inputs[0])
    l.new(sl.outputs["Factor"], ad.inputs[2])
    cr = n.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.2
    cr.color_ramp.elements[0].color = (1 - amount, 1 - amount, 1 - amount, 1)
    cr.color_ramp.elements[1].position = 0.75
    cr.color_ramp.elements[1].color = (1 + amount * 0.6, 1 + amount * 0.6, 1 + amount * 0.6, 1)
    l.new(ad.outputs[0], cr.inputs[0])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    l.new(src, mix.inputs["A"])
    l.new(cr.outputs["Color"], mix.inputs["B"])
    l.new(mix.outputs["Result"], dst)
    return m


def add_uv_mark(m, ink=(0.05, 0.05, 0.06), amount=0.85):
    """Placeholder engraving for a decal slot, drawn from UVs (0..1): a stamped ring, an inner ring
    and a single bar. Replace the 'logo' node group input with the studio logo image later."""
    n, l, src, dst = _splice(m)
    uv = n.new("ShaderNodeUVMap")
    sub = n.new("ShaderNodeVectorMath")
    sub.operation = "SUBTRACT"
    sub.inputs[1].default_value = (0.5, 0.5, 0)
    l.new(uv.outputs[0], sub.inputs[0])
    ln = n.new("ShaderNodeVectorMath")
    ln.operation = "LENGTH"
    l.new(sub.outputs[0], ln.inputs[0])

    def band(c, w):
        a = n.new("ShaderNodeMath")
        a.operation = "SUBTRACT"
        a.inputs[1].default_value = c
        l.new(ln.outputs["Value"], a.inputs[0])
        b = n.new("ShaderNodeMath")
        b.operation = "ABSOLUTE"
        l.new(a.outputs[0], b.inputs[0])
        c2 = n.new("ShaderNodeMath")
        c2.operation = "LESS_THAN"
        c2.inputs[1].default_value = w
        l.new(b.outputs[0], c2.inputs[0])
        return c2.outputs[0]

    r1 = band(0.40, 0.05)
    r2 = band(0.24, 0.035)
    # vertical bar through the centre (simple anvil/hammer-like glyph)
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(sub.outputs[0], sep.inputs[0])
    ax = n.new("ShaderNodeMath")
    ax.operation = "ABSOLUTE"
    l.new(sep.outputs[0], ax.inputs[0])
    bx = n.new("ShaderNodeMath")
    bx.operation = "LESS_THAN"
    bx.inputs[1].default_value = 0.05
    l.new(ax.outputs[0], bx.inputs[0])
    ay = n.new("ShaderNodeMath")
    ay.operation = "ABSOLUTE"
    l.new(sep.outputs[1], ay.inputs[0])
    by = n.new("ShaderNodeMath")
    by.operation = "LESS_THAN"
    by.inputs[1].default_value = 0.17
    l.new(ay.outputs[0], by.inputs[0])
    bar = n.new("ShaderNodeMath")
    bar.operation = "MULTIPLY"
    l.new(bx.outputs[0], bar.inputs[0])
    l.new(by.outputs[0], bar.inputs[1])
    mx1 = n.new("ShaderNodeMath")
    mx1.operation = "MAXIMUM"
    l.new(r1, mx1.inputs[0])
    l.new(r2, mx1.inputs[1])
    mx2 = n.new("ShaderNodeMath")
    mx2.operation = "MAXIMUM"
    l.new(mx1.outputs[0], mx2.inputs[0])
    l.new(bar.outputs[0], mx2.inputs[1])
    mx2.label = "logo_mask"
    am = n.new("ShaderNodeMath")
    am.operation = "MULTIPLY"
    am.inputs[1].default_value = amount
    l.new(mx2.outputs[0], am.inputs[0])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MIX"
    l.new(am.outputs[0], mix.inputs["Factor"])
    l.new(src, mix.inputs["A"])
    mix.inputs["B"].default_value = (*ink, 1)
    l.new(mix.outputs["Result"], dst)
    return m


def mat_cache():
    return {}


def ellipsoid_mesh(name, loc, radii, mat, parent=None, seg=16, rings=10):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * radii[0], v.co.y * radii[1], v.co.z * radii[2])) + Vector(loc)
    return mesh_obj(name, bm, mat, parent)


def add_droplets(m, scale=55.0, keep=0.55, size=0.32, stretch=2.4, hi=(1.0, 1.0, 1.0)):
    """Painted rain droplets (no geometry, so no ink outlines): sparse voronoi cells become small drops,
    each with a darker meniscus ring and a bright painted catch-light. The Mapping node is named
    'rain_offset': animate its Location Z (object space, metres*scale) to make the drops run down."""
    n, l, src, dst = _splice(m)
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.name = mp.label = "rain_offset"
    mp.inputs["Scale"].default_value = (scale, scale, scale / stretch)
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    vo = n.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 1.0
    vo.inputs["Randomness"].default_value = 0.9
    l.new(mp.outputs[0], vo.inputs["Vector"])
    # keep only some cells
    sep = n.new("ShaderNodeSeparateColor")
    l.new(vo.outputs["Color"], sep.inputs[0])
    kp = n.new("ShaderNodeMath")
    kp.operation = "LESS_THAN"
    kp.inputs[1].default_value = keep
    l.new(sep.outputs[0], kp.inputs[0])
    # per-cell size variation
    sz = n.new("ShaderNodeMath")
    sz.operation = "MULTIPLY_ADD"
    sz.inputs[1].default_value = size * 0.8
    sz.inputs[2].default_value = size * 0.45
    l.new(sep.outputs[1], sz.inputs[0])
    body = n.new("ShaderNodeMath")
    body.operation = "LESS_THAN"
    l.new(vo.outputs["Distance"], body.inputs[0])
    l.new(sz.outputs[0], body.inputs[1])
    bodyk = n.new("ShaderNodeMath")
    bodyk.operation = "MULTIPLY"
    l.new(body.outputs[0], bodyk.inputs[0])
    l.new(kp.outputs[0], bodyk.inputs[1])
    # ring = body minus inner
    inner_r = n.new("ShaderNodeMath")
    inner_r.operation = "MULTIPLY"
    inner_r.inputs[1].default_value = 0.62
    l.new(sz.outputs[0], inner_r.inputs[0])
    inner = n.new("ShaderNodeMath")
    inner.operation = "LESS_THAN"
    l.new(vo.outputs["Distance"], inner.inputs[0])
    l.new(inner_r.outputs[0], inner.inputs[1])
    ring = n.new("ShaderNodeMath")
    ring.operation = "SUBTRACT"
    ring.use_clamp = True
    l.new(bodyk.outputs[0], ring.inputs[0])
    l.new(inner.outputs[0], ring.inputs[1])
    # catch-light: a small dot offset up-left inside the drop
    pos = n.new("ShaderNodeVectorMath")
    pos.operation = "SUBTRACT"
    l.new(mp.outputs[0], pos.inputs[0])
    l.new(vo.outputs["Position"], pos.inputs[1])
    off = n.new("ShaderNodeVectorMath")
    off.operation = "ADD"
    off.inputs[1].default_value = (0.12, 0.0, -0.10)
    l.new(pos.outputs[0], off.inputs[0])
    dl = n.new("ShaderNodeVectorMath")
    dl.operation = "LENGTH"
    l.new(off.outputs[0], dl.inputs[0])
    dot_r = n.new("ShaderNodeMath")
    dot_r.operation = "MULTIPLY"
    dot_r.inputs[1].default_value = 0.30
    l.new(sz.outputs[0], dot_r.inputs[0])
    dot = n.new("ShaderNodeMath")
    dot.operation = "LESS_THAN"
    l.new(dl.outputs["Value"], dot.inputs[0])
    l.new(dot_r.outputs[0], dot.inputs[1])
    dotk = n.new("ShaderNodeMath")
    dotk.operation = "MULTIPLY"
    l.new(dot.outputs[0], dotk.inputs[0])
    l.new(bodyk.outputs[0], dotk.inputs[1])
    # rivulet: a thin wet trail running up from the drop (where it came from)
    sp = n.new("ShaderNodeSeparateXYZ")
    l.new(pos.outputs[0], sp.inputs[0])
    ax = n.new("ShaderNodeMath")
    ax.operation = "ABSOLUTE"
    l.new(sp.outputs[0], ax.inputs[0])
    tw = n.new("ShaderNodeMath")
    tw.operation = "MULTIPLY"
    tw.inputs[1].default_value = 0.16
    l.new(sz.outputs[0], tw.inputs[0])
    tx = n.new("ShaderNodeMath")
    tx.operation = "LESS_THAN"
    l.new(ax.outputs[0], tx.inputs[0])
    l.new(tw.outputs[0], tx.inputs[1])
    tz = n.new("ShaderNodeMath")
    tz.operation = "COMPARE"                       # 0 < z < 0.4: a short tail above the drop
    tz.inputs[1].default_value = 0.2
    tz.inputs[2].default_value = 0.2
    l.new(sp.outputs[2], tz.inputs[0])
    trail = n.new("ShaderNodeMath")
    trail.operation = "MULTIPLY"
    l.new(tx.outputs[0], trail.inputs[0])
    l.new(tz.outputs[0], trail.inputs[1])
    trk = n.new("ShaderNodeMath")
    trk.operation = "MULTIPLY"
    l.new(trail.outputs[0], trk.inputs[0])
    l.new(kp.outputs[0], trk.inputs[1])
    tr2 = n.new("ShaderNodeMath")
    tr2.operation = "SUBTRACT"
    tr2.use_clamp = True
    l.new(trk.outputs[0], tr2.inputs[0])
    l.new(bodyk.outputs[0], tr2.inputs[1])
    m0 = n.new("ShaderNodeMix")
    m0.data_type = "RGBA"
    m0.blend_type = "SCREEN"
    l.new(tr2.outputs[0], m0.inputs["Factor"])
    l.new(src, m0.inputs["A"])
    m0.inputs["B"].default_value = (0.16, 0.19, 0.24, 1)
    src = m0.outputs["Result"]
    # compose: drop body slightly darker+cooler, ring darker, catch-light white
    m1 = n.new("ShaderNodeMix")
    m1.data_type = "RGBA"
    m1.blend_type = "MULTIPLY"
    l.new(bodyk.outputs[0], m1.inputs["Factor"])
    l.new(src, m1.inputs["A"])
    m1.blend_type = "SCREEN"
    m1.inputs["B"].default_value = (0.10, 0.13, 0.17, 1)
    m2 = n.new("ShaderNodeMix")
    m2.data_type = "RGBA"
    m2.blend_type = "MULTIPLY"
    l.new(ring.outputs[0], m2.inputs["Factor"])
    l.new(m1.outputs["Result"], m2.inputs["A"])
    m2.inputs["B"].default_value = (0.7, 0.75, 0.85, 1)
    m3 = n.new("ShaderNodeMix")
    m3.data_type = "RGBA"
    m3.blend_type = "MIX"
    l.new(dotk.outputs[0], m3.inputs["Factor"])
    l.new(m2.outputs["Result"], m3.inputs["A"])
    m3.inputs["B"].default_value = (*hi, 1)
    l.new(m3.outputs["Result"], dst)
    return m


def add_scratches(m, scale=40.0, width=0.035, dark=0.55, light=1.35, stretch=(1.0, 1.0, 3.0), seed=0.0,
                  stains=0.0, stain_col=(0.55, 0.32, 0.2)):
    """Use and wear: a network of fine scratches (voronoi cell edges, stretched so they run mostly one way),
    alternating dark gouges and bright scuffs, plus optional rusty/old-blood stains (low-frequency noise)."""
    n, l, src, dst = _splice(m)
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale * stretch[0], scale * stretch[1], scale * stretch[2])
    mp.inputs["Rotation"].default_value = (0.3, 0.5, 0.4)
    mp.inputs["Location"].default_value = (seed, seed * 0.7, 0)
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    vo = n.new("ShaderNodeTexVoronoi")
    vo.feature = "DISTANCE_TO_EDGE"
    l.new(mp.outputs[0], vo.inputs["Vector"])
    th = n.new("ShaderNodeMath")
    th.operation = "LESS_THAN"
    th.inputs[1].default_value = width
    l.new(vo.outputs["Distance"], th.inputs[0])
    # only some of the edges: break the network with noise
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale * 0.25
    l.new(tc.outputs["Object"], nz.inputs["Vector"])
    gate = n.new("ShaderNodeMath")
    gate.operation = "GREATER_THAN"
    gate.inputs[1].default_value = 0.5
    l.new(nz.outputs["Factor"], gate.inputs[0])
    msk = n.new("ShaderNodeMath")
    msk.operation = "MULTIPLY"
    l.new(th.outputs[0], msk.inputs[0])
    l.new(gate.outputs[0], msk.inputs[1])
    # dark or light per cell
    sep = n.new("ShaderNodeSeparateColor")
    vo2 = n.new("ShaderNodeTexVoronoi")
    l.new(mp.outputs[0], vo2.inputs["Vector"])
    l.new(vo2.outputs["Color"], sep.inputs[0])
    col = n.new("ShaderNodeMix")
    col.data_type = "RGBA"
    l.new(sep.outputs[0], col.inputs["Factor"])
    col.inputs["A"].default_value = (dark, dark, dark, 1)
    col.inputs["B"].default_value = (light, light, light, 1)
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    l.new(msk.outputs[0], mix.inputs["Factor"])
    l.new(src, mix.inputs["A"])
    l.new(col.outputs["Result"], mix.inputs["B"])
    out = mix.outputs["Result"]
    if stains:
        sn = n.new("ShaderNodeTexNoise")
        sn.inputs["Scale"].default_value = scale * 0.12
        sn.inputs["Detail"].default_value = 6
        sn.inputs["Roughness"].default_value = 0.7
        l.new(tc.outputs["Object"], sn.inputs["Vector"])
        sr = n.new("ShaderNodeMapRange")
        sr.inputs["From Min"].default_value = 0.56
        sr.inputs["From Max"].default_value = 0.64
        sr.inputs["To Max"].default_value = stains
        l.new(sn.outputs["Factor"], sr.inputs["Value"])
        sm = n.new("ShaderNodeMix")
        sm.data_type = "RGBA"
        sm.blend_type = "MULTIPLY"
        l.new(sr.outputs["Result"], sm.inputs["Factor"])
        l.new(out, sm.inputs["A"])
        sm.inputs["B"].default_value = (*stain_col, 1)
        out = sm.outputs["Result"]
    l.new(out, dst)
    return m
