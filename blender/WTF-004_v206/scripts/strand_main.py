"""v206 (director audit: MAIN's hair read clay / lumpy in the clinic close-ups): real near-black strand hair on MAIN.
Adapted from LoadedGloves v204 strandhair.py: the emitter is a copy of MAIN's hair shell (same armature), Geometry Nodes grow short
combed-back strands (thin tapered tubes, Cycles) every frame; the shell under it is smoothed (no sculpted lumps) and stays near-black.
exec'd from anim.py (needs bpy, OB, V, key_hide). Shown from f727 (clinic) on; the river / bed shots keep the v203 look."""
import bpy, math

def strand_main(hair, rig, density=330000.0, length=0.016, root_r=0.00032, normal_f=0.55, comb=(0.75, 0.15), curl=0.0025):
    inv = hair.matrix_world.inverted() @ rig.matrix_world
    fwd = (inv.to_3x3() @ V((1, 0, 0))).normalized(); up = (inv.to_3x3() @ V((0, 0, 1))).normalized()
    em = hair.copy(); em.data = hair.data.copy(); em.name = 'Main_HairStrands'
    em.animation_data_clear()                                  # the copy must not share the shell's visibility action
    bpy.data.collections['CHAR'].objects.link(em)              # not in MAIN: char_vis must not key it
    for md in list(em.modifiers):
        if md.type != 'ARMATURE': em.modifiers.remove(md)
    hm = bpy.data.materials.new('Main_HairStrands_m'); hm.use_nodes = True; N = hm.node_tree.nodes; L = hm.node_tree.links
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL': N.remove(n)
    hp = N.new('ShaderNodeBsdfPrincipled'); hp.inputs['Roughness'].default_value = 0.42; hp.inputs['Specular IOR Level'].default_value = 0.4
    tc_ = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900.0; L.new(tc_.outputs['Object'], nz.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB'); L.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    ramp.color_ramp.elements[0].position = 0.3; ramp.color_ramp.elements[0].color = (0.008, 0.0055, 0.004, 1)
    ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (0.024, 0.016, 0.011, 1)
    L.new(ramp.outputs['Color'], hp.inputs['Base Color']); L.new(hp.outputs[0], N['Material Output'].inputs['Surface'])
    em.data.materials.clear(); em.data.materials.append(hm)
    ng = bpy.data.node_groups.new('Main_StrandGN', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    G = ng.nodes; GL = ng.links; gi = G.new('NodeGroupInput'); go = G.new('NodeGroupOutput')
    dp = G.new('GeometryNodeDistributePointsOnFaces'); dp.distribute_method = 'RANDOM'; dp.inputs['Density'].default_value = density
    GL.new(gi.outputs[0], dp.inputs['Mesh'])
    cl = G.new('GeometryNodeCurvePrimitiveLine'); cl.inputs['Start'].default_value = (0, 0, -0.003); cl.inputs['End'].default_value = (0, 0, length)
    rs = G.new('GeometryNodeResampleCurve'); rs.inputs['Count'].default_value = 5; GL.new(cl.outputs[0], rs.inputs['Curve'])
    io = G.new('GeometryNodeInstanceOnPoints'); GL.new(dp.outputs['Points'], io.inputs['Points']); GL.new(rs.outputs[0], io.inputs['Instance'])
    cmb = G.new('ShaderNodeVectorMath'); cmb.operation = 'SCALE'; GL.new(dp.outputs['Normal'], cmb.inputs[0]); cmb.inputs['Scale'].default_value = normal_f
    add = G.new('ShaderNodeVectorMath'); add.operation = 'ADD'; GL.new(cmb.outputs[0], add.inputs[0]); add.inputs[1].default_value = tuple(-fwd * comb[0] - up * comb[1])
    jit = G.new('FunctionNodeRandomValue'); jit.data_type = 'FLOAT_VECTOR'; jit.inputs['Min'].default_value = (-0.2, -0.2, -0.2); jit.inputs['Max'].default_value = (0.2, 0.2, 0.2)
    add2 = G.new('ShaderNodeVectorMath'); add2.operation = 'ADD'; GL.new(add.outputs[0], add2.inputs[0]); GL.new(jit.outputs['Value'], add2.inputs[1])
    al = G.new('FunctionNodeAlignRotationToVector'); al.axis = 'Z'; GL.new(add2.outputs[0], al.inputs['Vector']); GL.new(al.outputs['Rotation'], io.inputs['Rotation'])
    rnd = G.new('FunctionNodeRandomValue'); rnd.data_type = 'FLOAT'; rnd.inputs['Min'].default_value = 0.6; rnd.inputs['Max'].default_value = 1.1
    GL.new(rnd.outputs['Value'], io.inputs['Scale'])
    ri = G.new('GeometryNodeRealizeInstances'); GL.new(io.outputs[0], ri.inputs[0])
    pos = G.new('GeometryNodeInputPosition'); sp = G.new('GeometryNodeSplineParameter')
    nz2 = G.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 120.0; GL.new(pos.outputs[0], nz2.inputs['Vector'])
    sub = G.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; GL.new(nz2.outputs['Color'], sub.inputs[0]); sub.inputs[1].default_value = (0.5, 0.5, 0.5)
    sc_ = G.new('ShaderNodeVectorMath'); sc_.operation = 'SCALE'; GL.new(sub.outputs[0], sc_.inputs[0])
    amp = G.new('ShaderNodeMath'); amp.operation = 'MULTIPLY'; GL.new(sp.outputs['Factor'], amp.inputs[0]); amp.inputs[1].default_value = curl
    GL.new(amp.outputs[0], sc_.inputs['Scale'])
    setp = G.new('GeometryNodeSetPosition'); GL.new(ri.outputs[0], setp.inputs['Geometry']); GL.new(sc_.outputs[0], setp.inputs['Offset'])
    rad = G.new('ShaderNodeMapRange'); GL.new(sp.outputs['Factor'], rad.inputs['Value']); rad.inputs['To Min'].default_value = root_r; rad.inputs['To Max'].default_value = root_r * 0.25
    prof = G.new('GeometryNodeCurvePrimitiveCircle'); prof.inputs['Resolution'].default_value = 3; prof.inputs['Radius'].default_value = 1.0
    c2m = G.new('GeometryNodeCurveToMesh'); GL.new(setp.outputs[0], c2m.inputs['Curve']); GL.new(prof.outputs['Curve'], c2m.inputs['Profile Curve'])
    if 'Scale' in c2m.inputs: GL.new(rad.outputs['Result'], c2m.inputs['Scale'])
    try: c2m.inputs['Fill Caps'].default_value = False
    except Exception: pass
    shs = G.new('GeometryNodeSetShadeSmooth'); GL.new(c2m.outputs[0], shs.inputs['Geometry'])
    sm = G.new('GeometryNodeSetMaterial'); GL.new(shs.outputs[0], sm.inputs['Geometry']); sm.inputs['Material'].default_value = hm
    GL.new(sm.outputs[0], go.inputs[0])
    em.modifiers.new('Strands', 'NODES').node_group = ng
    # smooth the sculpted lumps of the shell under the strands (clinic frames only: keyed with the strands)
    lap = hair.modifiers.new('HairMelt', 'LAPLACIANSMOOTH'); lap.iterations = 25; lap.lambda_factor = 1.0; lap.use_volume_preserve = True
    hair.modifiers.move(hair.modifiers.find('HairMelt'), 0)
    for f, v in ((1, False), (726, False), (727, True)):
        lap.show_render = v; lap.show_viewport = v; lap.keyframe_insert('show_render', frame=f); lap.keyframe_insert('show_viewport', frame=f)
    return em
