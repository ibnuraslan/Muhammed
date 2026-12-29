"""OLDER (cast_nl rig, claude/cast-nl-rigs, READY with limits) as the enemy riflemen (v205 director audit: real rigs, no masked
mannequins). One append of `Older`, extra copies as linked duplicates (shared meshes, own armature pose and IK targets).
Costume: the cardigan and trousers recoloured to a dark field coat / trousers (knit pattern flattened), loafers to dark boots,
the flat cap darkened; face, glasses and hair untouched. Pose: rifle shouldered (IK on both hands, HandRot off), head on the stock."""
import bpy, math
from mathutils import Vector, Matrix
from lib import *

def _tint(mat, hexc, flatten=0.8):
    N = mat.node_tree.nodes; L = mat.node_tree.links
    P_ = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    src = P_.inputs['Base Color'].links[0].from_socket if P_.inputs['Base Color'].links else None
    bw = N.new('ShaderNodeRGBToBW')
    if src: L.new(src, bw.inputs[0])
    else: bw.inputs[0].default_value = P_.inputs['Base Color'].default_value
    fl = N.new('ShaderNodeMix'); fl.data_type = 'FLOAT'; fl.inputs['Factor'].default_value = flatten
    L.new(bw.outputs[0], fl.inputs[2]); fl.inputs[3].default_value = 0.45
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    mx.inputs[6].default_value = (*srgb(hexc), 1); L.new(fl.outputs[0], mx.inputs[7])
    L.new(mx.outputs[2], P_.inputs['Base Color'])

def build_older(blend, coll_, n=2):
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == 'Older']
    c0 = dst.collections[0]; coll_.children.link(c0)
    for im in bpy.data.images:
        if im.name.startswith('Older_') and im.size[0] > 2048: im.scale(2048, 2048)
    _tint(bpy.data.materials['Older_Shirt'], '#3C4236', 0.85)      # field coat
    _tint(bpy.data.materials['Older_Trousers'], '#3A3D35', 0.7)
    _tint(bpy.data.materials['Older_Footwear'], '#2E2219', 0.5)
    rig0 = bpy.data.objects['Older_Rig']
    kids0 = list(rig0.children)          # before instance 0 re-parents its IK empties to its root
    out = []
    for k in range(n):
        if k == 0:
            objs = {o: o for o in [rig0] + kids0}
            coll = c0
        else:
            coll = bpy.data.collections.new('Older.%d' % k); coll_.children.link(coll)
            objs = {}
            for o in [rig0] + kids0:
                c = o.copy()
                if c.animation_data: c.animation_data_clear()
                coll.objects.link(c); objs[o] = c
            for o, c in objs.items():
                if o is rig0: continue
                c.parent = objs[rig0]; c.matrix_parent_inverse = o.matrix_parent_inverse.copy()
                for m in getattr(c, 'modifiers', []):
                    if m.type == 'ARMATURE': m.object = objs[rig0]
            for pb in objs[rig0].pose.bones:
                for con in pb.constraints:
                    for a in ('target', 'pole_target'):
                        t = getattr(con, a, None)
                        if t is not None and t in objs: setattr(con, a, objs[t])
        rig = objs[rig0]
        root = bpy.data.objects.new('Older_ROOT.%d' % k, None); coll.objects.link(root); rig.parent = root
        T = {}
        for s_, S_ in (('L', 'Left'), ('R', 'Right')):
            tgt = objs[bpy.data.objects['Older_IK_' + s_]]; pole = objs[bpy.data.objects['Older_Pole_' + s_]]
            for o in (tgt, pole): o.parent = root; o.matrix_parent_inverse = Matrix.Identity(4)
            ik = [c for c in rig.pose.bones['mixamorig:' + S_ + 'ForeArm'].constraints if c.type == 'IK'][0]; ik.influence = 1.0
            hr = [c for c in rig.pose.bones['mixamorig:' + S_ + 'Hand'].constraints if c.name == 'HandRot'][0]; hr.influence = 0.0
            T[s_] = (tgt, pole)
        out.append(dict(root=root, rig=rig, objs=list(objs.values()), T=T, coll=coll))
    return out

def aim_pose(E, rifle_src, mat_dark=None, sway_seed=0, f0=985, f1=1050):
    """rifle shouldered, pointing along the root's +X; small breathing sway keyed on the root-local rifle rig"""
    rig, root, T = E['rig'], E['root'], E['T']
    rf = bpy.data.objects.new(root.name + '_Rifle', None); E['coll'].objects.link(rf); rf.parent = root
    for o in rifle_src:
        c = o.copy(); E['coll'].objects.link(c); c.parent = rf; c.matrix_parent_inverse = Matrix.Identity(4)
        E['objs'].append(c)
    E['objs'].append(rf)
    T['R'][1].location = (-0.3, -0.6, 1.0); T['L'][1].location = (-0.2, 0.7, 0.9)
    for f in range(f0, f1 + 1, 16):
        s = math.sin((f + 7 * sway_seed) * 0.21) * 0.006
        rf.location = (0.76, -0.15, 1.40 + s); rf.keyframe_insert('location', frame=f)
        T['R'][0].location = (0.36, -0.15, 1.35 + s); T['R'][0].keyframe_insert('location', frame=f)
        T['L'][0].location = (0.60, -0.13, 1.37 + s); T['L'][0].keyframe_insert('location', frame=f)
    for bn, a in (('Spine', 3), ('Spine1', 2), ('Spine2', 1), ('Head', 12)):
        pb = rig.pose.bones['mixamorig:' + bn]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(a), 0, 0)
    return rf
