# v003 round 2: real strand hair (the MPFB short01 card cap read as a helmet / beanie in every close-up).
# A hair-curves object per character (child of the rig) grows ~N short strands with Geometry Nodes from the DEFORMED
# "<rig>.short01" cap (Object Info, relative; a GN curves output on a mesh object is not rendered as hair by Cycles):
#   * roots are distributed on the REST cap (rest_position), so the strand count and roots never flicker when the head
#     moves; each root carries the deformed position/normal of the cap (interpolated vertex attributes) -> it rides the head;
#   * each strand leaves the scalp at a low angle and is combed back (away from an anchor empty on the head bone in front
#     of the brow), bending back onto the scalp toward its tip, so it reads as a short real crop, not a shell;
#   * the strand material is a Principled BSDF (dark hair) blended into a Principled Hair BSDF (grey hair); the colour and
#     the blend go through Mix nodes called AGE_MIX_strands / AGE_MIX_strandshader, so the soldier's hair greys with the rest of his ageing (02_animate keys every AGE_MIX*).
# The cap mesh stays underneath as the scalp shadow between the strands.
import bpy, math

def hair_strand_material(name, young, old, grey_factor=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    # a Principled BSDF on the strands (dark hair stays dark: the hair BSDF's white R-lobe turned black hair grey at 540x960)
    hb = nt.nodes.new('ShaderNodeBsdfPrincipled')
    hb.inputs['Roughness'].default_value = 0.55
    if 'Specular IOR Level' in hb.inputs: hb.inputs['Specular IOR Level'].default_value = 0.30
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'
    mx.inputs['A'].default_value = (*young, 1); mx.inputs['B'].default_value = (*old, 1)
    if grey_factor is None:
        mx.name = "AGE_MIX_strands"; mx.inputs['Factor'].default_value = 0.0
    else:
        mx.name = "GREY_FIX_strands"; mx.inputs['Factor'].default_value = grey_factor
    # per-strand brightness variation (a few lighter/darker strands)
    rnd = nt.nodes.new('ShaderNodeHairInfo')
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 1.0
    mr.inputs['To Min'].default_value = 0.80; mr.inputs['To Max'].default_value = 1.20
    nt.links.new(rnd.outputs['Random'], mr.inputs['Value'])
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    cmb = nt.nodes.new('ShaderNodeCombineColor')
    for i in range(3): nt.links.new(mr.outputs[0], cmb.inputs[i])
    nt.links.new(mx.outputs['Result'], mul.inputs['A']); nt.links.new(cmb.outputs[0], mul.inputs['B'])
    nt.links.new(mul.outputs['Result'], hb.inputs['Base Color'])
    # grey hair: the Principled Hair BSDF (its sheen shows the strands; matte grey strands read as a knit cap)
    hh = nt.nodes.new('ShaderNodeBsdfHairPrincipled')
    try: hh.parametrization = 'COLOR'
    except Exception: pass
    hh.inputs['Roughness'].default_value = 0.32
    if 'Radial Roughness' in hh.inputs: hh.inputs['Radial Roughness'].default_value = 0.55
    if 'Coat' in hh.inputs: hh.inputs['Coat'].default_value = 0.0
    nt.links.new(mul.outputs['Result'], hh.inputs['Color'])
    # dark -> grey also blends the shader (a float Mix whose Factor is keyed with the AGE_MIX* nodes)
    fx = nt.nodes.new('ShaderNodeMix'); fx.data_type = 'FLOAT'; fx.inputs['A'].default_value = 0.0; fx.inputs['B'].default_value = 1.0
    if grey_factor is None: fx.name = "AGE_MIX_strandshader"; fx.inputs['Factor'].default_value = 0.0
    else: fx.name = "GREY_FIX_strandshader"; fx.inputs['Factor'].default_value = 1.0
    ms = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(fx.outputs['Result'], ms.inputs['Fac']); nt.links.new(hb.outputs[0], ms.inputs[1]); nt.links.new(hh.outputs[0], ms.inputs[2])
    nt.links.new(ms.outputs[0], out.inputs['Surface'])
    return m

def _n(ng, t, **kw):
    n = ng.nodes.new(t)
    for k, v in kw.items(): setattr(n, k, v)
    return n

def strand_tree(name, cap_obj, anchor, mat, count, area, length=(0.012, 0.024), lift=0.45, bend=0.55, r_root=0.00028, r_tip=0.00008, seed=18):
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    ng.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    L = ng.links.new
    gi_ = _n(ng, 'NodeGroupInput'); go = _n(ng, 'NodeGroupOutput')
    gi = _n(ng, 'GeometryNodeObjectInfo', transform_space='RELATIVE'); gi.inputs['Object'].default_value = cap_obj
    if 'As Instance' in gi.inputs: gi.inputs['As Instance'].default_value = False
    class _GI: outputs = [gi.outputs['Geometry']]
    gi = _GI
    # 1. the deformed cap keeps its deformed position / normal as attributes
    pos = _n(ng, 'GeometryNodeInputPosition'); nrm = _n(ng, 'GeometryNodeInputNormal')
    s1 = _n(ng, 'GeometryNodeStoreNamedAttribute', data_type='FLOAT_VECTOR', domain='POINT'); s1.inputs['Name'].default_value = "dpos"
    L(gi.outputs[0], s1.inputs['Geometry']); L(pos.outputs[0], s1.inputs['Value'])
    s2 = _n(ng, 'GeometryNodeStoreNamedAttribute', data_type='FLOAT_VECTOR', domain='POINT'); s2.inputs['Name'].default_value = "dnrm"
    L(s1.outputs[0], s2.inputs['Geometry']); L(nrm.outputs[0], s2.inputs['Value'])
    # 2. back to the rest shape (rest_position) so the roots are distributed identically on every frame
    rp = _n(ng, 'GeometryNodeInputNamedAttribute', data_type='FLOAT_VECTOR'); rp.inputs['Name'].default_value = "rest_position"
    sp = _n(ng, 'GeometryNodeSetPosition'); L(s2.outputs[0], sp.inputs['Geometry']); L(rp.outputs['Attribute'], sp.inputs['Position'])
    dist = _n(ng, 'GeometryNodeDistributePointsOnFaces', distribute_method='RANDOM')
    dist.inputs['Density'].default_value = count / max(area, 1e-4); dist.inputs['Seed'].default_value = seed
    L(sp.outputs[0], dist.inputs['Mesh'])
    # 3. roots back onto the deformed cap
    dp = _n(ng, 'GeometryNodeInputNamedAttribute', data_type='FLOAT_VECTOR'); dp.inputs['Name'].default_value = "dpos"
    dn = _n(ng, 'GeometryNodeInputNamedAttribute', data_type='FLOAT_VECTOR'); dn.inputs['Name'].default_value = "dnrm"
    sp2 = _n(ng, 'GeometryNodeSetPosition'); L(dist.outputs['Points'], sp2.inputs['Geometry']); L(dp.outputs['Attribute'], sp2.inputs['Position'])
    nN = _n(ng, 'ShaderNodeVectorMath', operation='NORMALIZE'); L(dn.outputs['Attribute'], nN.inputs[0])
        # comb anchor: an empty on the head bone in front of the brow -> the hair is combed back from the hairline
    anc = _n(ng, 'GeometryNodeObjectInfo', transform_space='RELATIVE'); anc.inputs['Object'].default_value = anchor
    class _ST: outputs = {'Mean': anc.outputs['Location']}
    stat = _ST
    # comb direction: away from the anchor, in the tangent plane, plus a little per-strand jitter
    sub = _n(ng, 'ShaderNodeVectorMath', operation='SUBTRACT'); L(dp.outputs['Attribute'], sub.inputs[0]); L(stat.outputs['Mean'], sub.inputs[1])
    dot = _n(ng, 'ShaderNodeVectorMath', operation='DOT_PRODUCT'); L(sub.outputs[0], dot.inputs[0]); L(nN.outputs[0], dot.inputs[1])
    scl = _n(ng, 'ShaderNodeVectorMath', operation='SCALE'); L(nN.outputs[0], scl.inputs[0]); L(dot.outputs['Value'], scl.inputs['Scale'])
    tan = _n(ng, 'ShaderNodeVectorMath', operation='SUBTRACT'); L(sub.outputs[0], tan.inputs[0]); L(scl.outputs[0], tan.inputs[1])
    tN = _n(ng, 'ShaderNodeVectorMath', operation='NORMALIZE'); L(tan.outputs[0], tN.inputs[0])
    jit = _n(ng, 'FunctionNodeRandomValue', data_type='FLOAT_VECTOR'); jit.inputs['Min'].default_value = (-0.45, -0.45, -0.45); jit.inputs['Max'].default_value = (0.45, 0.45, 0.45)
    jit.inputs['Seed'].default_value = seed + 1
    lN = _n(ng, 'ShaderNodeVectorMath', operation='SCALE'); L(nN.outputs[0], lN.inputs[0]); lN.inputs['Scale'].default_value = lift
    a1 = _n(ng, 'ShaderNodeVectorMath', operation='ADD'); L(tN.outputs[0], a1.inputs[0]); L(lN.outputs[0], a1.inputs[1])
    a2 = _n(ng, 'ShaderNodeVectorMath', operation='ADD'); L(a1.outputs[0], a2.inputs[0]); L(jit.outputs['Value'], a2.inputs[1])
    dirN = _n(ng, 'ShaderNodeVectorMath', operation='NORMALIZE'); L(a2.outputs[0], dirN.inputs[0])
    ln = _n(ng, 'FunctionNodeRandomValue', data_type='FLOAT'); ln.inputs['Min'].default_value = length[0]; ln.inputs['Max'].default_value = length[1]
    ln.inputs['Seed'].default_value = seed + 2
    # capture root normal, direction and length on the points (they ride into the realised curves)
    cap = _n(ng, 'GeometryNodeCaptureAttribute', domain='POINT')
    for nm_, st_ in (("nrm", 'VECTOR'), ("dir", 'VECTOR'), ("len", 'FLOAT')):
        cap.capture_items.new(st_, nm_)
    L(sp2.outputs[0], cap.inputs['Geometry'])
    L(nN.outputs[0], cap.inputs[1]); L(dirN.outputs[0], cap.inputs[2]); L(ln.outputs['Value'], cap.inputs[3])
    sN = _n(ng, 'GeometryNodeStoreNamedAttribute', data_type='FLOAT_VECTOR', domain='POINT'); sN.inputs['Name'].default_value = "h_nrm"
    L(cap.outputs[0], sN.inputs['Geometry']); L(cap.outputs[1], sN.inputs['Value'])
    sD = _n(ng, 'GeometryNodeStoreNamedAttribute', data_type='FLOAT_VECTOR', domain='POINT'); sD.inputs['Name'].default_value = "h_dir"
    L(sN.outputs[0], sD.inputs['Geometry']); L(cap.outputs[2], sD.inputs['Value'])
    sL = _n(ng, 'GeometryNodeStoreNamedAttribute', data_type='FLOAT', domain='POINT'); sL.inputs['Name'].default_value = "h_len"
    L(sD.outputs[0], sL.inputs['Geometry']); L(cap.outputs[3], sL.inputs['Value'])
    # one 5-point curve per root (all points start at the root), shaped below
    line = _n(ng, 'GeometryNodeCurvePrimitiveLine'); line.inputs['Start'].default_value = (0, 0, 0); line.inputs['End'].default_value = (0, 0, 0.001)
    rs = _n(ng, 'GeometryNodeResampleCurve'); rs.inputs['Count'].default_value = 5; L(line.outputs[0], rs.inputs['Curve'])
    inst = _n(ng, 'GeometryNodeInstanceOnPoints'); L(sL.outputs[0], inst.inputs['Points']); L(rs.outputs[0], inst.inputs['Instance'])
    real = _n(ng, 'GeometryNodeRealizeInstances'); L(inst.outputs[0], real.inputs['Geometry'])
    # position along the strand: root + dir*len*t - nrm*bend*len*t^2   (t = spline parameter)
    par = _n(ng, 'GeometryNodeSplineParameter')
    hn = _n(ng, 'GeometryNodeInputNamedAttribute', data_type='FLOAT_VECTOR'); hn.inputs['Name'].default_value = "h_nrm"
    hd = _n(ng, 'GeometryNodeInputNamedAttribute', data_type='FLOAT_VECTOR'); hd.inputs['Name'].default_value = "h_dir"
    hl = _n(ng, 'GeometryNodeInputNamedAttribute', data_type='FLOAT'); hl.inputs['Name'].default_value = "h_len"
    tl = _n(ng, 'ShaderNodeMath', operation='MULTIPLY'); L(par.outputs['Factor'], tl.inputs[0]); L(hl.outputs['Attribute'], tl.inputs[1])
    t2 = _n(ng, 'ShaderNodeMath', operation='MULTIPLY'); L(par.outputs['Factor'], t2.inputs[0]); L(tl.outputs[0], t2.inputs[1])
    t2b = _n(ng, 'ShaderNodeMath', operation='MULTIPLY'); L(t2.outputs[0], t2b.inputs[0]); t2b.inputs[1].default_value = -bend
    v1 = _n(ng, 'ShaderNodeVectorMath', operation='SCALE'); L(hd.outputs['Attribute'], v1.inputs[0]); L(tl.outputs[0], v1.inputs['Scale'])
    v2 = _n(ng, 'ShaderNodeVectorMath', operation='SCALE'); L(hn.outputs['Attribute'], v2.inputs[0]); L(t2b.outputs[0], v2.inputs['Scale'])
    v3 = _n(ng, 'ShaderNodeVectorMath', operation='ADD'); L(v1.outputs[0], v3.inputs[0]); L(v2.outputs[0], v3.inputs[1])
    sp3 = _n(ng, 'GeometryNodeSetPosition'); L(real.outputs[0], sp3.inputs['Geometry']); L(v3.outputs[0], sp3.inputs['Offset'])
    rad = _n(ng, 'ShaderNodeMapRange'); rad.inputs['To Min'].default_value = r_root; rad.inputs['To Max'].default_value = r_tip
    L(par.outputs['Factor'], rad.inputs['Value'])
    scr = _n(ng, 'GeometryNodeSetCurveRadius'); L(sp3.outputs[0], scr.inputs['Curve']); L(rad.outputs['Result'], scr.inputs['Radius'])
    sm = _n(ng, 'GeometryNodeSetMaterial'); sm.inputs['Material'].default_value = mat; L(scr.outputs[0], sm.inputs['Geometry'])
    L(sm.outputs[0], go.inputs[0])
    return ng

def add_strand_hair(cap_obj, mat, anchor, count=45000, seed=18, **kw):
    cap_obj.add_rest_position_attribute = True
    area = sum(p.area for p in cap_obj.data.polygons)
    ng = strand_tree("HairStrands_" + cap_obj.name, cap_obj, anchor, mat, count, area, seed=seed, **kw)
    hc = bpy.data.hair_curves.new(cap_obj.name + ".strands"); hc.materials.append(mat)
    ho = bpy.data.objects.new(cap_obj.name + ".strands", hc)
    for c in cap_obj.users_collection: c.objects.link(ho)
    ho.parent = cap_obj.parent; ho.matrix_parent_inverse = cap_obj.parent.matrix_world.inverted() if cap_obj.parent else ho.matrix_parent_inverse
    md = ho.modifiers.new("strands", 'NODES'); md.node_group = ng
    return ho

def comb_anchor(rig, name):
    """an empty parented to the head bone, 12 cm in front of the brow (rest pose; the rig faces -Y)"""
    import mathutils
    e = bpy.data.objects.new(name, None); e.empty_display_size = 0.02
    for c in rig.users_collection: c.objects.link(e)
    B = rig.data.bones; eye = (B["eye.L"].head_local + B["eye.R"].head_local) / 2
    p = rig.matrix_world @ (eye + mathutils.Vector((0, -0.12, 0.03)))
    e.parent = rig; e.parent_type = 'BONE'; e.parent_bone = "head"
    bpy.context.view_layer.update()
    e.matrix_world = mathutils.Matrix.Translation(p)
    return e
