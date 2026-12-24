"""SECOND (Tripo 01a2a2e3-fa13, rig from claude/cast-nl-rigs) as MAIN's squad mate: white snow-smock recolour of the hoodie (hood kept),
dark boots, wooden skis on leg-IK foot targets, cane poles in the pole fist, the same double-pole cycle with his own timing, and a
ghost-dissolve shader wrapper (object attributes 'ghost' / 'dissolve') for "lost the rest of his men"."""
import bpy, math
from mathutils import Vector, Matrix
from lib import *
from char import add_leg_ik, grip
import props
from skier import C_FIST

def build_second(blend, coll_):
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == 'Second']
    c = bpy.data.collections['Second']; coll_.children.link(c)
    rig = bpy.data.objects['Second_Rig']
    root = bpy.data.objects.new('Second_ROOT', None); c.objects.link(root); rig.parent = root
    for im in bpy.data.images:
        if im.name.startswith('Second_') and im.size[0] > 2048: im.scale(2048, 2048)
    # hoodie -> off-white snow smock (the recolour node keeps folds); sneakers -> dark leather boots
    ms = bpy.data.materials['Second_Shirt']
    for n in ms.node_tree.nodes:
        if n.type == 'MIX':
            for i in n.inputs:
                if i.type == 'RGBA' and not i.links:
                    v = i.default_value
                    if v[0] > v[1] * 2 and v[0] > 0.02: i.default_value = (*srgb('#B9B6AC'), 1)
    mf = bpy.data.materials['Second_Footwear']; N = mf.node_tree.nodes; L = mf.node_tree.links; P_ = N['Principled BSDF']
    bw = N.new('ShaderNodeRGBToBW'); src_ = P_.inputs['Base Color'].links[0].from_socket if P_.inputs['Base Color'].links else None
    if src_: L.new(src_, bw.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    mx.inputs[6].default_value = (*srgb('#4A2F1C'), 1); L.new(bw.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], P_.inputs['Base Color'])
    # IK: his own targets, parented to the root (root-local keys like MAIN)
    T = {}
    for s_, S_ in (('L', 'Left'), ('R', 'Right')):
        tgt = bpy.data.objects['Second_IK_' + s_]; pole = bpy.data.objects['Second_Pole_' + s_]
        for o in (tgt, pole):
            o.parent = root; o.matrix_parent_inverse = Matrix.Identity(4)
        ik = [k for k in rig.pose.bones['mixamorig:' + S_ + 'ForeArm'].constraints if k.type == 'IK'][0]
        cr = [k for k in rig.pose.bones['mixamorig:' + S_ + 'Hand'].constraints if k.name == 'HandRot'][0]
        ik.target = tgt; ik.pole_target = pole; cr.target = tgt
        T[s_] = (tgt, pole, ik, cr)
    FT = add_leg_ik(rig, root, c)
    skis, poles = {}, {}
    for s_, S_ in (('L', 'Left'), ('R', 'Right')):
        sk = props.ski('SecSki_' + s_, c); sk.parent = FT[s_][0]; sk.location = (0.06, 0.0, -FT[s_][0].location.z - 0.005); skis[s_] = sk
        p = props.ski_pole('SecPole_' + s_, c); p.parent = rig; p.parent_type = 'BONE'; p.parent_bone = 'mixamorig:' + S_ + 'Hand'
        pb = rig.pose.bones['mixamorig:' + S_ + 'Hand']; p.matrix_parent_inverse = Matrix.Identity(4)
        p.location = C_FIST + Vector((-0.06, -pb.bone.length, 0)); poles[s_] = p
    return dict(root=root, rig=rig, body=bpy.data.objects['Second_Body'], coll=c, T=T, FT=FT, skis=skis, poles=poles)

def ghostify(m):
    """wrap a material: original -> cyan fresnel ghost (attr 'ghost') -> dissolve upward (attr 'dissolve')"""
    if m is None or not m.use_nodes or m.get('ghosted'): return
    m['ghosted'] = 1
    N = m.node_tree.nodes; L = m.node_tree.links; out = next(n for n in N if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
    if not out.inputs['Surface'].links: return
    base = out.inputs['Surface'].links[0].from_socket
    ag = N.new('ShaderNodeAttribute'); ag.attribute_type = 'OBJECT'; ag.attribute_name = 'ghost'
    ad = N.new('ShaderNodeAttribute'); ad.attribute_type = 'OBJECT'; ad.attribute_name = 'dissolve'
    em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb('#5FF2FF'), 1); em.inputs['Strength'].default_value = 2.5
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    tr = N.new('ShaderNodeBsdfTransparent'); gm = N.new('ShaderNodeMixShader')
    gf = N.new('ShaderNodeMath'); gf.operation = 'MULTIPLY_ADD'; L.new(lw.outputs['Facing'], gf.inputs[0]); gf.inputs[1].default_value = 0.5; gf.inputs[2].default_value = 0.35
    L.new(gf.outputs[0], gm.inputs['Fac']); L.new(tr.outputs[0], gm.inputs[1]); L.new(em.outputs[0], gm.inputs[2])
    ga = N.new('ShaderNodeMixShader'); L.new(ag.outputs['Fac'], ga.inputs['Fac']); L.new(base, ga.inputs[1]); L.new(gm.outputs[0], ga.inputs[2])
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sx.inputs[0])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9.0; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    hs = N.new('ShaderNodeMath'); hs.operation = 'MULTIPLY_ADD'; L.new(nz.outputs['Fac'], hs.inputs[0]); hs.inputs[1].default_value = 0.6; L.new(sx.outputs['Z'], hs.inputs[2])
    th = N.new('ShaderNodeMath'); th.operation = 'GREATER_THAN'; L.new(hs.outputs[0], th.inputs[0]); L.new(ad.outputs['Fac'], th.inputs[1])
    tr2 = N.new('ShaderNodeBsdfTransparent'); fin = N.new('ShaderNodeMixShader')
    L.new(th.outputs[0], fin.inputs['Fac']); L.new(tr2.outputs[0], fin.inputs[1]); L.new(ga.outputs[0], fin.inputs[2])
    L.new(fin.outputs[0], out.inputs['Surface'])
