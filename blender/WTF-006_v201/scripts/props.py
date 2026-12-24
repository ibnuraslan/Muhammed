"""The knife (CC-BY model, rescaled), gauze ring + eye pad (rigid on the head bone), head bandage, scrub caps, masks."""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix, Euler, Quaternion
from slib import *

P = 'mixamorig:'

def bone_world(rig, bname):
    pb = rig.pose.bones[P + bname]; return rig.matrix_world @ pb.matrix

def parent_to_bone(o, rig, bname):
    """parent keeping the current world transform (evaluated at the current frame)"""
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy()
    o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = P + bname
    bpy.context.view_layer.update()
    o.matrix_world = mw

def make_knife(glb, coll_):
    """returns (pivot, mesh). pivot origin = the bolster (handle/blade junction); local +Y = toward the tip.
    Total length 0.29 m: handle 0.125, blade 0.165."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb)
    new = [o for o in bpy.data.objects if o not in before]
    ms = [o for o in new if o.type == 'MESH']; k = ms[0]
    for o in new:
        link_to(o, coll_)
    mw = k.matrix_world.copy(); k.parent = None; k.matrix_world = mw
    for o in new:
        if o != k: bpy.data.objects.remove(o)
    k.data.transform(k.matrix_world); k.matrix_world = Matrix.Identity(4)
    s = 0.29 / 1.99
    k.data.transform(Matrix.Translation((0, 0.15, 0)))        # bolster to origin
    k.data.transform(Matrix.Scale(s, 4)); k.name = 'Knife'
    # walnut handle look + polished blade: tint the texture slightly warm, roughness down
    for m in k.data.materials:
        if m and m.use_nodes:
            Pn = m.node_tree.nodes.get('Principled BSDF')
            if Pn:
                Pn.inputs['Coat Weight'].default_value = 0.0
    pv = bpy.data.objects.new('KnifePivot', None); coll_.objects.link(pv); pv.empty_display_size = 0.05
    k.parent = pv
    return pv, k

def torus(name, R, r, coll_, mat):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=40, minor_segments=14)
    o = bpy.context.active_object; o.name = name
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(mat); link_to(o, coll_); return o

def shrink_patch(name, coll_, target, center, normal, rx, ry, offset, mat, up=Vector((0, 0, 1)), res=24, apply=True, method='PROJECT'):
    """an elliptical patch shrinkwrapped onto `target` around `center`, then applied (rigid). For pads, masks, bandages."""
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=res, y_segments=res, size=1.0)
    for v in list(bm.verts):
        x, y = v.co.x, v.co.y
        if (x * x + y * y) > 1.0: bm.verts.remove(v)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); coll_.objects.link(o)
    n = normal.normalized(); u = (up - up.dot(n) * n).normalized(); xax = u.cross(n)
    M = Matrix((xax * rx, u * ry, n)).transposed().to_4x4(); M.translation = center + n * 0.05
    o.matrix_world = M
    sw = o.modifiers.new('SW', 'SHRINKWRAP'); sw.target = target; sw.wrap_method = method; sw.offset = offset
    if method == 'PROJECT':
        sw.use_negative_direction = True; sw.use_positive_direction = True; sw.use_project_z = True
    sol = o.modifiers.new('Sol', 'SOLIDIFY'); sol.thickness = 0.003; sol.offset = 1
    sm = o.modifiers.new('Smooth', 'SMOOTH'); sm.factor = 0.5; sm.iterations = 3
    if apply:
        bpy.context.view_layer.objects.active = o
        for md in list(o.modifiers):
            with bpy.context.temp_override(object=o, active_object=o):
                bpy.ops.object.modifier_apply(modifier=md.name)
    for p in o.data.polygons: p.use_smooth = True
    o.data.materials.append(mat); return o

def pad_ellipsoid(name, coll_, center, normal, rx, ry, rz, mat, up=Vector((0, 0, 1))):
    """a soft convex gauze pad (flattened ellipsoid) sitting over the eye"""
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=32, ring_count=16)
    o = bpy.context.active_object; o.name = name; link_to(o, coll_)
    for v in o.data.vertices:
        if v.co.z < 0: v.co.z *= 0.25
    for p in o.data.polygons: p.use_smooth = True
    n = normal.normalized(); u = (up - up.dot(n) * n).normalized(); x = u.cross(n)
    M = Matrix((x * rx, u * ry, n * rz)).transposed().to_4x4(); M.translation = center
    o.matrix_world = M; o.data.materials.append(mat); return o
