"""Procedural hero props for C30: pill tin + tablets, wooden skis, ski poles, broken ski, muzzle flash, outlines."""
import bpy, bmesh, math
from mathutils import Vector, Matrix, Euler
from lib import *

def _obj(name, me, coll_):
    o = bpy.data.objects.new(name, me); coll_.objects.link(o); return o

def mat_paint(name, hexc, rough=0.45, metal=0.35, wear=True):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P_ = N['Principled BSDF']
    P_.inputs['Base Color'].default_value = (*srgb(hexc), 1); P_.inputs['Roughness'].default_value = rough; P_.inputs['Metallic'].default_value = metal
    if wear:
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 90; nz.inputs['Detail'].default_value = 8
        rr = N.new('ShaderNodeMapRange'); L.new(nz.outputs['Fac'], rr.inputs['Value']); rr.inputs['From Min'].default_value = 0.62; rr.inputs['From Max'].default_value = 0.7
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(rr.outputs['Result'], mx.inputs['Factor'])
        mx.inputs[6].default_value = (*srgb(hexc), 1); mx.inputs[7].default_value = (*srgb('#A8A49A'), 1); L.new(mx.outputs[2], P_.inputs['Base Color'])
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.08; L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], P_.inputs['Normal'])
    return m

def mat_wood(name='SkiWood', hexc='#8A5A32'):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P_ = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (2.0, 40.0, 40.0)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Y'; wv.inputs['Scale'].default_value = 1.5
    wv.inputs['Distortion'].default_value = 7; wv.inputs['Detail'].default_value = 5; L.new(mp.outputs[0], wv.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); L.new(wv.outputs['Fac'], cr.inputs['Fac'])
    cr.color_ramp.elements[0].color = (*srgb('#5E3A1E'), 1); cr.color_ramp.elements[1].color = (*srgb(hexc), 1)
    L.new(cr.outputs['Color'], P_.inputs['Base Color']); P_.inputs['Roughness'].default_value = 0.35; P_.inputs['Coat Weight'].default_value = 0.4
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.05; L.new(wv.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], P_.inputs['Normal'])
    return m

def mat_leather(name='Strap', hexc='#3B2414'):
    m = bpy.data.materials.new(name); m.use_nodes = True; P_ = m.node_tree.nodes['Principled BSDF']
    P_.inputs['Base Color'].default_value = (*srgb(hexc), 1); P_.inputs['Roughness'].default_value = 0.5; return m

def mat_tablet():
    m = bpy.data.materials.new('Tablet'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P_ = N['Principled BSDF']
    P_.inputs['Base Color'].default_value = (*srgb('#F2F0EA'), 1); P_.inputs['Roughness'].default_value = 0.7
    P_.inputs['Subsurface Weight'].default_value = 0.25; P_.inputs['Subsurface Radius'].default_value = (1, 1, 1); P_.inputs['Subsurface Scale'].default_value = 0.002
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900; bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.15
    L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], P_.inputs['Normal'])
    return m

def tablet_mesh():
    """9 mm round tablet, 3.4 mm thick, domed faces, bevelled rim, a score line on top."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=0.0045, radius2=0.0045, depth=0.0026)
    for v in bm.verts:
        r = math.hypot(v.co.x, v.co.y)
        if abs(v.co.z) > 0.001: v.co.z += math.copysign(0.0006 * (1 - (r / 0.0045) ** 2), v.co.z)
    me = bpy.data.meshes.new('Tablet'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(mat_tablet())
    return me

def pill_tin(coll_):
    """round olive tin (r 4.6 cm, h 3.2 cm) with a hinged lid (pivot = back edge, axis Y), plain (no text); tablet bed inside."""
    paint = mat_paint('TinPaint', '#56603A', 0.42, 0.55)
    inner = mat_paint('TinInner', '#9A9C98', 0.3, 0.9, wear=False)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=48, radius1=0.046, radius2=0.046, depth=0.032)
    for v in bm.verts: v.co.z += 0.016
    # floor
    ring = [v for v in bm.verts if v.co.z < 0.001]
    bm.faces.new(sorted(ring, key=lambda v: math.atan2(v.co.y, v.co.x)))
    me = bpy.data.meshes.new('TinBody'); bm.to_mesh(me); bm.free()
    body = _obj('PillTin', me, coll_)
    so = body.modifiers.new('Solid', 'SOLIDIFY'); so.thickness = 0.0012; so.offset = 1.0
    bv = body.modifiers.new('Bevel', 'BEVEL'); bv.width = 0.0008; bv.segments = 2
    me.materials.append(paint); me.materials.append(inner)
    for p in me.polygons: p.use_smooth = True
    so.material_offset = 1
    # lid: shallow cap, pivot at the back edge (-X)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=0.0478, radius2=0.0478, depth=0.008)
    for v in bm.verts: v.co.x += 0.0478; v.co.z += 0.002
    me2 = bpy.data.meshes.new('TinLid'); bm.to_mesh(me2); bm.free()
    lid = _obj('PillTinLid', me2, coll_); lid.parent = body; lid.location = (-0.0478, 0, 0.031)
    lb = lid.modifiers.new('Bevel', 'BEVEL'); lb.width = 0.0015; lb.segments = 3
    me2.materials.append(paint)
    for p in me2.polygons: p.use_smooth = True
    # embossed ring on the lid (no text)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.034, minor_radius=0.0012, major_segments=48, minor_segments=6)
    t = bpy.context.active_object; t.name = 'TinLidRing'; link(t, coll_); t.parent = lid; t.location = (0.0478, 0, 0.0062); t.data.materials.append(paint)
    return body, lid

def tablet_bed(tin, coll_, tme, n=110, seed=4, top=0.024):
    import random
    rnd = random.Random(seed); objs = []
    pts = []
    while len(pts) < n:
        r = 0.041 * math.sqrt(rnd.random()); a = rnd.uniform(0, 6.28)
        x, y = r * math.cos(a), r * math.sin(a)
        layer = len(pts) // 38
        z = 0.004 + layer * 0.0034 + rnd.uniform(0, 0.0015)
        if z > top: z = top
        pts.append((x, y, z))
    for k, (x, y, z) in enumerate(pts):
        o = bpy.data.objects.new('BedTablet', tme); coll_.objects.link(o); o.parent = tin
        o.location = (x, y, z); o.rotation_euler = (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), rnd.uniform(0, 6.28)); objs.append(o)
    return objs

def ski_mesh(name='Ski'):
    """period wooden cross-country ski, 2.05 m x 7 cm, length along +X, binding centre at the origin, tip turned up at +X."""
    bm = bmesh.new()
    L_, back, W, T = 2.05, 0.95, 0.07, 0.022
    n = 60; rows = []
    for i in range(n + 1):
        t = i / n; x = -back + L_ * t
        tip = max(0.0, (x - (L_ - back - 0.32)) / 0.32)
        z = 0.11 * tip ** 2.2
        w = W * (1.0 - 0.55 * tip ** 1.5) * (0.92 if x < -back + 0.05 else 1.0)
        th = T * (1.0 - 0.45 * tip) * (0.75 + 0.25 * (1 - abs(x) / L_))
        rows.append([bm.verts.new((x, s * w / 2, z + zz)) for s, zz in ((-1, 0), (1, 0), (1, th), (-1, th))])
    for i in range(n):
        a, b = rows[i], rows[i + 1]
        for k in range(4):
            bm.faces.new((a[k], b[k], b[(k + 1) % 4], a[(k + 1) % 4]))
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(bpy.data.materials.get('SkiWood') or mat_wood())
    return me

def ski(name, coll_):
    me = ski_mesh(name)
    o = _obj(name, me, coll_)
    bv = o.modifiers.new('Bevel', 'BEVEL'); bv.width = 0.004; bv.segments = 2
    # leather toe strap + heel strap (around the boot)
    for k, (x0, rx, rz) in enumerate(((0.10, 0.065, 0.055), (-0.13, 0.05, 0.075))):
        bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.12, major_segments=24, minor_segments=6)
        s = bpy.context.active_object; s.name = name + '_Strap%d' % k; link(s, coll_)
        s.scale = (0.012, 0.052, rz); s.rotation_euler = (math.radians(90), 0, 0); s.location = (x0, 0, 0.03 + rz * 0.8)
        s.rotation_euler = (0, math.radians(90), 0); s.data.materials.append(bpy.data.materials.get('Strap') or mat_leather())
        s.parent = o
    return o

def ski_pole(name, coll_):
    """1.42 m pole along +X from the grip top (origin) to the tip, cane shaft, leather grip + wrist loop, ring basket 11 cm above the tip."""
    o = bpy.data.objects.new(name, None); coll_.objects.link(o); o.empty_display_size = 0.05
    wood = bpy.data.materials.get('PoleCane') or mat_wood('PoleCane', '#B88A4E')
    lea = bpy.data.materials.get('Strap') or mat_leather()
    def cyl(nm, r1, r2, x0, x1, mat):
        bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=r1, radius2=r2, depth=x1 - x0)
        c = bpy.context.active_object; c.name = nm; link(c, coll_)
        c.rotation_euler = (0, math.radians(90), 0); c.location = ((x0 + x1) / 2, 0, 0); c.data.materials.append(mat); c.parent = o
        for p in c.data.polygons: p.use_smooth = True
        return c
    cyl(name + '_Shaft', 0.0095, 0.006, 0.02, 1.42, wood)
    cyl(name + '_Grip', 0.0145, 0.013, -0.01, 0.14, lea)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.058, minor_radius=0.004, major_segments=28, minor_segments=6)
    b = bpy.context.active_object; b.name = name + '_Basket'; link(b, coll_); b.rotation_euler = (0, math.radians(90), 0); b.location = (1.31, 0, 0); b.parent = o
    b.data.materials.append(lea)
    for k in range(4):
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.0025, depth=0.11)
        sp = bpy.context.active_object; sp.name = name + '_Spoke%d' % k; link(sp, coll_)
        a = k * math.pi / 2; sp.rotation_euler = (a, 0, 0); sp.location = (1.31, 0, 0); sp.data.materials.append(lea); sp.parent = o
    cyl(name + '_Tip', 0.004, 0.0005, 1.42, 1.45, mat_paint('PoleTip', '#3A3A3A', 0.3, 0.9, False))
    return o

def outline(o, hexc, thick=0.006, coll_=None, strength=8.0):
    """inverted-hull neon outline (emission, back faces only via flipped normals + backface culling)"""
    m = bpy.data.materials.get('OL_' + hexc)
    if m is None:
        # inverted hull: the shell faces turned toward the camera are 'backfacing' (normals flipped) -> transparent;
        # only the far side of the shell shows, as a rim around the silhouette (works in Cycles, no backface culling needed)
        m = bpy.data.materials.new('OL_' + hexc); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
        for n in list(N):
            if n.type == 'BSDF_PRINCIPLED': N.remove(n)
        e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*srgb(hexc), 1); e.inputs['Strength'].default_value = strength
        t = N.new('ShaderNodeBsdfTransparent'); g = N.new('ShaderNodeNewGeometry'); mx = N.new('ShaderNodeMixShader')
        L.new(g.outputs['Backfacing'], mx.inputs['Fac']); L.new(e.outputs[0], mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2])
        L.new(mx.outputs[0], N['Material Output'].inputs['Surface'])
    me = o.data
    oc = bpy.data.objects.new(o.name + '_OL', me); (coll_ or o.users_collection[0]).objects.link(oc)
    oc.parent = o.parent; oc.parent_type = o.parent_type; oc.parent_bone = o.parent_bone
    oc.matrix_parent_inverse = o.matrix_parent_inverse.copy(); oc.matrix_basis = o.matrix_basis.copy()
    for md in o.modifiers:
        if md.type == 'ARMATURE':
            a = oc.modifiers.new('Armature', 'ARMATURE'); a.object = md.object
    so = oc.modifiers.new('OL', 'SOLIDIFY'); so.thickness = thick; so.offset = 1.0; so.use_flip_normals = True; so.material_offset = 0
    oc.material_slots[0].link = 'OBJECT' if len(oc.material_slots) else None
    for sl in oc.material_slots:
        sl.link = 'OBJECT'; sl.material = m
    oc.visible_shadow = False
    try:
        oc.visible_diffuse = False; oc.visible_glossy = False
    except Exception: pass
    return oc
