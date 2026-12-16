# Simple armature for the eagle scan: root (feet/legs) -> body (hip pivot) -> neck -> head.
# Weights are computed from smooth distance/height falloffs (no bone heat on the scan).
import bpy, math
from mathutils import Vector, Matrix

def _sm(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

def rig_eagle(e):
    me = e.data
    H = Vector((0.1472, -0.1939, 0.7967)); Rc = Vector((0.0509, -0.3646, 0.7622))
    def cen(f):
        P = [v.co for v in me.vertices if f(v.co)]
        return sum(P, Vector()) / max(1, len(P))
    hip = cen(lambda p: 0.24 < p.z < 0.30)
    chest = cen(lambda p: 0.50 < p.z < 0.56)
    neck0 = cen(lambda p: 0.60 < p.z < 0.64 and (p - H).length < 0.25)
    hpiv = H + (neck0 - H) * 0.35
    arm = bpy.data.armatures.new("Eagle_rig"); rig = bpy.data.objects.new("Eagle_rig", arm)
    bpy.context.scene.collection.objects.link(rig)
    rig.matrix_world = e.matrix_world.copy()
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.edit_bones
    def nb(n, h, t, p=None):
        b = eb.new(n); b.head = h; b.tail = t; b.parent = p; return b
    r = nb("root", Vector((hip.x, hip.y, 0.0)), Vector((hip.x, hip.y, 0.12)))
    b = nb("body", hip, chest, r)
    n = nb("neck", neck0, hpiv, b)
    h = nb("head", hpiv, Rc, n)
    bpy.ops.object.mode_set(mode='OBJECT')
    for nm in ("root", "body", "neck", "head"):
        e.vertex_groups.new(name=nm)
    G = {g.name: g for g in e.vertex_groups}
    for v in me.vertices:
        p = v.co
        wh = 1 - _sm(0.075, 0.12, (p - H).length)
        wn = (1 - wh) * _sm(0.56, 0.66, p.z) * (1 - _sm(0.18, 0.26, (p - H).length))
        wb = (1 - wh - wn) * _sm(0.20, 0.32, p.z)
        wr = max(0.0, 1 - wh - wn - wb)
        for nm, w in (("head", wh), ("neck", wn), ("body", wb), ("root", wr)):
            if w > 0.001:
                G[nm].add([v.index], w, 'REPLACE')
    mw = e.matrix_world.copy()
    e.parent = rig; e.matrix_parent_inverse = rig.matrix_world.inverted(); e.matrix_world = mw
    m = e.modifiers.new("Armature", 'ARMATURE'); m.object = rig
    for pb in rig.pose.bones:
        pb.rotation_mode = 'XYZ'
    return rig

def parent_to_bone(obj, rig, bone):
    """bone-parent keeping the current world transform: the mesh is baked into the bone's (tail) space,
    parent inverse and basis are identity, so world = rig @ posed bone tail matrix @ mesh."""
    bpy.context.view_layer.update()
    mw = obj.matrix_world.copy()
    pb = rig.pose.bones[bone]
    P = rig.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.bone.length, 0))
    obj.parent = None
    obj.data.transform(P.inverted() @ mw); obj.data.update()
    obj.parent = rig; obj.parent_type = 'BONE'; obj.parent_bone = bone
    obj.matrix_parent_inverse = Matrix.Identity(4)
    obj.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
