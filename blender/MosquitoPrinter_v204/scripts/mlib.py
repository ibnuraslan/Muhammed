"""MosquitoPrinter v201 helpers on top of hlib (C32): asset import that drops Sketchfab stray cubes, Poly Haven .blend append,
procedural mesh helpers, backdrop shader, stage registry."""
import bpy, bmesh, math, os, glob
from mathutils import Vector, Matrix, Euler
from hlib import *

SCR = os.path.dirname(os.path.abspath(__file__))

def clean_strays(objs):
    keep = []
    for o in objs:
        if o.type == 'MESH' and ((o.name.startswith('Cube') and len(o.data.vertices) == 8 and o.parent is None)
                                 or (o.name.startswith('Icosphere') and len(o.data.materials) == 0)):
            bpy.data.objects.remove(o, do_unlink=True)
        else:
            keep.append(o)
    return keep

def glb(path, coll_, name, size=None, axis='max', ground=True):
    """import_glb without the stray default cube / icosphere that Objaverse GLBs carry."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = clean_strays([o for o in bpy.data.objects if o not in before])
    for o in new:
        if o.type in ('LIGHT', 'CAMERA'):
            bpy.data.objects.remove(o, do_unlink=True)
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name, None); coll_.objects.link(root)
    for o in new:
        link_to(o, coll_)
        if o.parent is None: o.parent = root
    bpy.context.view_layer.update()
    ms = [o for o in new if o.type == 'MESH']
    def bb():
        pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
        return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])
    mn, mx = bb()
    if size:
        d = mx - mn; s = size / (max(d) if axis == 'max' else d['xyz'.index(axis)])
        root.scale = (s, s, s); bpy.context.view_layer.update(); mn, mx = bb()
    c = (mn + mx) / 2
    root.location = (root.location.x - c.x, root.location.y - c.y, root.location.z - (mn.z if ground else c.z))
    bpy.context.view_layer.update()
    # wrap: the centring/grounding offset lives on an inner empty, so place() can set the outer root freely
    root.name = name + '_inner'; outer = bpy.data.objects.new(name, None); coll_.objects.link(outer)
    root.parent = outer
    return outer, ms

def bbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == 'MESH' for c in o.bound_box]
    return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])

def ph_append(blend, coll_, name):
    """append every object of a Poly Haven model .blend under one empty"""
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.objects = list(src.objects)
    root = bpy.data.objects.new(name, None); coll_.objects.link(root)
    ms = []
    for o in dst.objects:
        if o is None: continue
        if o.type in ('LIGHT', 'CAMERA'): continue
        coll_.objects.link(o)
        if o.parent is None: o.parent = root
        if o.type == 'MESH': ms.append(o)
    bpy.context.view_layer.update()
    return root, ms

def place(root, loc, rz=0.0, s=None):
    root.location = loc; root.rotation_euler = (0, 0, math.radians(rz))
    if s: root.scale = (s, s, s)
    bpy.context.view_layer.update()

def mesh_obj(name, bm, mats, coll_, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); coll_.objects.link(o); return o

def box(name, size, loc, mat, coll_, bev=0.004, seg=2):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    o = mesh_obj(name, bm, [mat], coll_, smooth=False); o.location = loc
    if bev: bevel_all(o, bev, seg)
    return o

def cyl(name, r, h, loc, mat, coll_, seg=32, r2=None, bev=0.0, cap=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=seg, radius1=r, radius2=(r if r2 is None else r2), depth=h)
    o = mesh_obj(name, bm, [mat], coll_); o.location = loc
    if bev: bevel_all(o, bev, 2)
    return o

def tube_mesh(name, path_pts, radii, coll_, mats, seg=24, inner=None):
    """lofted tube along a polyline: radii per point; inner radii -> hollow (with ring caps)"""
    bm = bmesh.new(); rings_o = []; rings_i = []
    n = len(path_pts)
    for i, p in enumerate(path_pts):
        t = (path_pts[min(n - 1, i + 1)] - path_pts[max(0, i - 1)]).normalized()
        a = Vector((1, 0, 0)) if abs(t.x) < 0.9 else Vector((0, 1, 0))
        u = t.cross(a).normalized(); v = t.cross(u)
        ro = [bm.verts.new(p + (u * math.cos(2 * math.pi * k / seg) + v * math.sin(2 * math.pi * k / seg)) * radii[i]) for k in range(seg)]
        rings_o.append(ro)
        if inner:
            ri = [bm.verts.new(p + (u * math.cos(2 * math.pi * k / seg) + v * math.sin(2 * math.pi * k / seg)) * inner[i]) for k in range(seg)]
            rings_i.append(ri)
    for i in range(n - 1):
        for k in range(seg):
            k2 = (k + 1) % seg
            bm.faces.new((rings_o[i][k], rings_o[i][k2], rings_o[i + 1][k2], rings_o[i + 1][k]))
            if inner:
                f = bm.faces.new((rings_i[i][k], rings_i[i + 1][k], rings_i[i + 1][k2], rings_i[i][k2])); f.material_index = min(1, len(mats) - 1)
    if inner:
        for i in (0, n - 1):
            for k in range(seg):
                k2 = (k + 1) % seg
                f = bm.faces.new((rings_o[i][k], rings_i[i][k], rings_i[i][k2], rings_o[i][k2]) if i == 0 else (rings_o[i][k], rings_o[i][k2], rings_i[i][k2], rings_i[i][k]))
                f.material_index = min(2, len(mats) - 1)
    else:
        bm.faces.new(rings_o[0][::-1]); bm.faces.new(rings_o[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return mesh_obj(name, bm, mats, coll_)

def backdrop_mat(name, edge='#2CD3D9', glow='#B8D8E0', power=3.0, strength=1.0):
    """radial glow centred behind the subject for any camera inside a sphere centred on the subject:
    fac = dot(Incoming, -normalize(objcoord))^power  (1 straight behind the subject)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    tc = N.new('ShaderNodeTexCoord'); geo = N.new('ShaderNodeNewGeometry')
    nrm = N.new('ShaderNodeVectorMath'); nrm.operation = 'NORMALIZE'; L.new(tc.outputs['Object'], nrm.inputs[0])
    neg = N.new('ShaderNodeVectorMath'); neg.operation = 'SCALE'; neg.inputs['Scale'].default_value = -1; L.new(nrm.outputs[0], neg.inputs[0])
    dp = N.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'; L.new(geo.outputs['Incoming'], dp.inputs[0]); L.new(neg.outputs[0], dp.inputs[1])
    cl = N.new('ShaderNodeMath'); cl.operation = 'MAXIMUM'; cl.inputs[1].default_value = 0.0; L.new(dp.outputs['Value'], cl.inputs[0])
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = power; L.new(cl.outputs[0], pw.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(pw.outputs[0], mx.inputs['Factor'])
    mx.inputs[6].default_value = (*srgb(edge), 1); mx.inputs[7].default_value = (*srgb(glow), 1)
    e = N.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = strength; L.new(mx.outputs[2], e.inputs['Color'])
    # camera sees the gradient; everything else gets a soft cyan bounce
    lp = N.new('ShaderNodeLightPath'); e2 = N.new('ShaderNodeEmission'); e2.inputs['Color'].default_value = (*srgb(glow), 1); e2.inputs['Strength'].default_value = 0.35 * strength
    ms = N.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Camera Ray'], ms.inputs[0]); L.new(e2.outputs[0], ms.inputs[1]); L.new(e.outputs[0], ms.inputs[2])
    L.new(ms.outputs[0], N['Material Output'].inputs[0])
    return m

def backdrop(name, center, radius, coll_, **kw):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=radius)
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    o = mesh_obj(name, bm, [backdrop_mat(name + '_M', **kw)], coll_); o.location = center
    o.visible_shadow = False
    try: o.visible_diffuse = True; o.visible_glossy = True
    except Exception: pass
    return o

def area(name, loc, target, energy, size, coll_, col='#FFFFFF', shape='RECTANGLE', size_y=None):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size; l.color = srgb(col)
    if size_y: l.shape = shape; l.size_y = size_y
    o = bpy.data.objects.new(name, l); coll_.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    try: l.cycles.is_caustics_light = False
    except Exception: pass
    o.visible_camera = False if hasattr(o, 'visible_camera') else None
    return o

def glossy(name, hexc, rough=0.3, metal=0.0, coat=0.0, sss=0.0, trans=0.0, ior=1.45, alpha=1.0, thin_film=0.0):
    m = mat_basic(name, hexc, rough, metal, coat=coat)
    P = m.node_tree.nodes['Principled BSDF']
    if sss: P.inputs['Subsurface Weight'].default_value = sss; P.inputs['Subsurface Scale'].default_value = 0.01
    if trans: P.inputs['Transmission Weight'].default_value = trans; P.inputs['IOR'].default_value = ior
    if alpha < 1: P.inputs['Alpha'].default_value = alpha
    if thin_film: P.inputs['Thin Film Thickness'].default_value = thin_film; P.inputs['Thin Film IOR'].default_value = 1.4
    return m

def logo_mat(name, img_path, plate='#F4F2EC', ink_glow=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img_path, check_existing=True); t.extension = 'CLIP'
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(t.outputs['Alpha'], mx.inputs['Factor'])
    mx.inputs[6].default_value = (*srgb(plate), 1); L.new(t.outputs['Color'], mx.inputs[7]); L.new(mx.outputs[2], P.inputs['Base Color'])
    P.inputs['Roughness'].default_value = 0.35; P.inputs['Coat Weight'].default_value = 0.4
    return m
