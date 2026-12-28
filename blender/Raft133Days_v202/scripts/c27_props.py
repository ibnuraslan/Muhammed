"""Hand props and helpers: budding knife, bud shield, grafting tape, T-cut, sap beads; hand-frame math."""
import bpy, bmesh, math
from mathutils import Vector, Matrix
from lib import *

def mat_steel():
    m = bpy.data.materials.get('Steel') or bpy.data.materials.new('Steel'); m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (0.75, 0.76, 0.78, 1)
    p.inputs['Metallic'].default_value = 1.0; p.inputs['Roughness'].default_value = 0.22; return m

def mat_wood():
    m = bpy.data.materials.get('KnifeWood') or bpy.data.materials.new('KnifeWood'); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links; p = N['Principled BSDF']
    w = N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 9; w.inputs['Distortion'].default_value = 6
    w.inputs['Detail'].default_value = 4
    cr = N.new('ShaderNodeValToRGB'); L.new(w.outputs['Fac'], cr.inputs['Fac'])
    cr.color_ramp.elements[0].color = (*srgb('#5A3418'), 1); cr.color_ramp.elements[1].color = (*srgb('#9A6030'), 1)
    L.new(cr.outputs['Color'], p.inputs['Base Color']); p.inputs['Roughness'].default_value = 0.45; return m

def knife(coll_):
    """budding knife built in its own frame: handle along +X (0..0.10), blade along -X (0..-0.065), edge down (-Z)."""
    bm = bmesh.new()
    h = bmesh.ops.create_cube(bm, size=1.0)['verts']
    for v in h: v.co = Vector((v.co.x * 0.10 + 0.05, v.co.y * 0.022, v.co.z * 0.016))
    me = bpy.data.meshes.new('KnifeHandle'); bm.to_mesh(me); bm.free()
    ho = bpy.data.objects.new('KnifeHandle', me); coll_.objects.link(ho); me.materials.append(mat_wood())
    bv = ho.modifiers.new('Bev', 'BEVEL'); bv.width = 0.006; bv.segments = 4
    ho.modifiers.new('Sub', 'SUBSURF').levels = 1
    # blade: tapered, curved edge
    bm = bmesh.new(); prof = []
    n = 14
    for i in range(n + 1):
        t = i / n; x = -0.065 * t
        top = 0.008 * (1 - t ** 3) + 0.0005
        bot = -0.008 + 0.006 * t ** 2.2
        prof.append((x, top, bot))
    vs = []
    for x, top, bot in prof:
        row = [bm.verts.new((x, s * (0.0011 if z == top else 0.00012), z)) for z in (top, bot) for s in (-1, 1)]
        vs.append(row)
    for i in range(n):
        a, b = vs[i], vs[i + 1]
        for q in ((a[0], a[2], b[2], b[0]), (a[1], b[1], b[3], a[3]), (a[0], b[0], b[1], a[1]), (a[2], a[3], b[3], b[2])):
            bm.faces.new(q)
    bm.faces.new((vs[0][0], vs[0][1], vs[0][3], vs[0][2])); bm.faces.new((vs[-1][0], vs[-1][2], vs[-1][3], vs[-1][1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new('KnifeBlade'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    bo = bpy.data.objects.new('KnifeBlade', me); coll_.objects.link(bo); me.materials.append(mat_steel())
    root = bpy.data.objects.new('Knife', None); coll_.objects.link(root); root.empty_display_size = 0.03
    ho.parent = root; bo.parent = root
    return root, ho, bo

def frame_from(y_dir, x_hint):
    """orthonormal frame with Y = y_dir and X as close as possible to x_hint (right-handed)."""
    Y = Vector(y_dir).normalized(); X = Vector(x_hint); X = (X - X.dot(Y) * Y).normalized(); Z = X.cross(Y)
    M = Matrix((X, Y, Z)).transposed(); return M

def parent_to_bone(obj, rig, bone, world_matrix):
    """parent obj to a pose bone keeping world_matrix as evaluated NOW."""
    bpy.context.view_layer.update()
    pb = rig.pose.bones[bone]
    tail = rig.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.bone.length, 0))
    obj.parent = rig; obj.parent_type = 'BONE'; obj.parent_bone = bone
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.matrix_basis = tail.inverted() @ world_matrix
