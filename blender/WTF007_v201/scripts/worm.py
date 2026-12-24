"""WTF-007: the Loa loa eye worm on the 10x macro eye (eyeball radius 0.12 m, centre EyeRoot, face looks -Y).
A bezier curve with ~14 points that lies just above the sclera (under the clear conjunctiva layer), with a travelling
S-wave keyed on the control points (wriggle), a tapered bevel (head/tail), and a pale translucent material.
Also: a clear conjunctiva shell (thin glossy sphere cap) so the worm reads as UNDER the surface, a raised ridge.
Functions are called from film.py; key_wriggle(f0, f1, ...) and key_extract(f0, f1, tip_fn) write the motion."""
import bpy, math
from mathutils import Vector, Matrix, Quaternion

V = Vector
NPTS = 16
R_EYE = 0.1215          # sclera radius at 10x (measured on EyeBall) + under-conjunctiva offset


def _mat_worm():
    m = bpy.data.materials.get('WormSkin')
    if m: return m
    m = bpy.data.materials.new('WormSkin'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    p = N['Principled BSDF']
    p.inputs['Base Color'].default_value = (0.95, 0.80, 0.66, 1)
    p.inputs['Roughness'].default_value = 0.32
    p.inputs['Subsurface Weight'].default_value = 0.35
    p.inputs['Subsurface Radius'].default_value = (0.02, 0.012, 0.008)
    p.inputs['Coat Weight'].default_value = 0.6
    # faint segment rings along the body (UV along the curve length) so it reads as a living worm, not a noodle
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['UV'], sep.inputs[0])
    wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.inputs['Scale'].default_value = 30
    L.new(tc.outputs['UV'], wv.inputs['Vector'])
    rmp = N.new('ShaderNodeValToRGB'); rmp.color_ramp.elements[0].color = (0.78, 0.58, 0.46, 1); rmp.color_ramp.elements[1].color = (0.98, 0.88, 0.76, 1)
    L.new(wv.outputs['Fac'], rmp.inputs[0]); L.new(rmp.outputs[0], p.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; L.new(wv.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], p.inputs['Normal'])
    return m


def _mat_conj():
    m = bpy.data.materials.get('Conjunctiva')
    if m: return m
    m = bpy.data.materials.new('Conjunctiva'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL': N.remove(n)
    g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = 0.04
    t = N.new('ShaderNodeBsdfTransparent'); fr = N.new('ShaderNodeLayerWeight'); fr.inputs['Blend'].default_value = 0.25
    mx = N.new('ShaderNodeMixShader'); L.new(fr.outputs['Fresnel'], mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(g.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N['Material Output'].inputs['Surface'])
    m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else None
    return m


def sph(theta, phi, r=R_EYE):
    """point on the eye sphere in EyeRoot space. theta: around the vertical axis from the front (-Y), +right of screen (x+);
    phi: elevation (+up)."""
    return V((r * math.cos(phi) * math.sin(theta), -r * math.cos(phi) * math.cos(theta), r * math.sin(phi)))


def make_curve(name, bevel):
    """NURBS tube (order 4, endpoint) with a tapered radius: no bezier handles, so keyed points stay smooth."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.resolution_u = 8; cu.twist_mode = 'MINIMUM'
    cu.bevel_depth = bevel; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new('NURBS'); sp.points.add(NPTS - 1); sp.order_u = 4; sp.use_endpoint_u = True
    for i, b in enumerate(sp.points):
        s = i / (NPTS - 1); b.radius = max(0.3, min(1.0, 4 * s, 4 * (1 - s)) ** 0.6); b.co = (s, 0, 0, 1)
    cu.materials.append(_mat_worm())
    return cu


def build(root):
    cu = make_curve('WormCurve', 0.0052)
    w = bpy.data.objects.new('Worm', cu); root.users_collection[0].objects.link(w); w.parent = root
    # clear conjunctiva shell over the front of the eyeball (thin, glossy, mostly transparent)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=R_EYE + 0.0055, location=(0, 0, 0))
    c = bpy.context.object; c.name = 'ConjShell'
    for u in list(c.users_collection): u.objects.unlink(c)
    root.users_collection[0].objects.link(c); c.parent = root
    c.rotation_euler = (math.radians(90), 0, 0)
    c.data.materials.append(_mat_conj())
    for pl in c.data.polygons: pl.use_smooth = True
    return w, c


def path_pts(t, s0=0.0, amp=0.012, k=3.0, speed=1.6, centre=(0.10, -0.02), heading=-20.0, length=0.26, crawl=0.0):
    """NPTS points of a crawling S-wave on the sphere at time t (s). centre=(theta, phi) of the worm's midpoint (rad),
    heading = direction of travel in the tangent plane (deg, 0 = toward screen right), length along the surface (m),
    crawl = metres advanced along the heading (moves the whole worm)."""
    out = []
    th0, ph0 = centre; h = math.radians(heading)
    for i in range(NPTS):
        s = (i / (NPTS - 1) - 0.5) * length + crawl
        lat = amp * math.sin(k * 2 * math.pi * (s / length) - speed * 2 * math.pi * t)
        dth = (s * math.cos(h) - lat * math.sin(h)) / R_EYE
        dph = (s * math.sin(h) + lat * math.cos(h)) / R_EYE
        out.append(sph(th0 + dth, ph0 + dph))
    return out


def key_points(w, f, pts):
    sp = w.data.splines[0]
    for b, p in zip(sp.points, pts):
        b.co = (p[0], p[1], p[2], 1.0); b.keyframe_insert('co', frame=f)


def key_wriggle(w, f0, f1, step=3, fps=60, **kw):
    for f in range(f0, f1 + 1, step):
        key_points(w, f, path_pts((f - f0) / fps, **kw))
