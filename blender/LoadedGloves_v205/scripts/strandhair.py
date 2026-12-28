"""v203 (director: YOUNG's curly hair read as clay / brain-like blobs): real strand hair.
A scalp emitter is cut from the body mesh (dark-textured faces round the head), deformed by the same armature, and grows short
curly Cycles curves with a Principled Hair BSDF (melanin). The mesh hair under it is darkened and roughened so it reads as the
dense root layer, not as sculpted lumps. exec'd after the characters are built (needs bpy, V, the rig/body objects)."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector

def _tex_image(mat):
    for n in mat.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image: return n.image
def strand_hair(body, rig, name, density=420000.0, length=0.018, curl=0.010, curl_scale=170.0, root_r=0.00035, normal_f=0.45, comb=(0.65, 0.30), smooth_iter=30, melanin=0.88, redness=0.25, lum_max=0.30, radius=0.26,
                up_min=0.0, front_min=0.012):
    me = body.data; img = _tex_image(me.materials[0])
    W, H = img.size; px = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, img.channels)
    hb = rig.data.bones['mixamorig:Head']; hc = hb.head_local + (hb.tail_local - hb.head_local) * 0.35  # head centre (rest, rig space; the head bone runs neck->crown)
    inv = body.matrix_world.inverted() @ rig.matrix_world
    hcl = inv @ hc; upl = (inv.to_3x3() @ (hb.tail_local - hb.head_local)).normalized()
    uv = me.uv_layers.active.data
    def lum(p):
        u = sum(uv[i].uv[0] for i in p.loop_indices) / p.loop_total; v = sum(uv[i].uv[1] for i in p.loop_indices) / p.loop_total
        r, g, b = px[min(H - 1, int(v * H)) % H, min(W - 1, int(u * W)) % W, :3]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    # the face's forward direction: mean offset of the bright (skin) faces round the head, flattened to the horizontal
    acc = Vector((0, 0, 0)); n_ = 0
    for p in me.polygons:
        d = p.center - hcl
        if d.length < 0.16 and abs(d.dot(upl)) < 0.06 and lum(p) > 0.35: acc += d; n_ += 1
    fwd = (acc - upl * acc.dot(upl)).normalized()
    print('STRANDHAIR', name, 'forward', [round(x, 2) for x in fwd], 'from', n_)
    keep = []; edge = []
    for p in me.polygons:
        c = p.center
        if (c - hcl).length > radius: continue
        d = c - hcl
        if d.dot(upl) < up_min and d.dot(fwd) > -0.02: continue      # front/sides below the brow line (eyes, brows) stay out; the back can go lower
        if d.dot(fwd) > 0.05 and d.dot(upl) < front_min:             # the fringe stays above the brow (the bruise must read):
            if lum(p) < lum_max: edge.append(p.index)                 # no strands there, but melted + darkened with the rest
            continue
        if lum(p) < lum_max: keep.append(p.index)
    print('STRANDHAIR', name, 'scalp faces', len(keep))
    # melt the sculpted worm curls: weighted Laplacian smooth on the hair region, before the armature (rest pose)
    vg = body.vertex_groups.new(name='HairRegion'); vs = set()
    for i in keep + edge: vs.update(me.polygons[i].vertices)
    vg.add(list(vs), 1.0, 'REPLACE')
    sm_ = body.modifiers.new('HairMelt', 'LAPLACIANSMOOTH'); sm_.vertex_group = 'HairRegion'; sm_.iterations = smooth_iter
    sm_.lambda_factor = 1.2; sm_.lambda_border = 0.0; sm_.use_volume_preserve = True; sm_.use_normalized = True
    body.modifiers.move(body.modifiers.find(sm_.name), 0)
    em = body.copy(); em.data = me.copy(); em.name = name + '_Scalp'; em.data.name = em.name
    for c in body.users_collection: c.objects.link(em)
    bm = bmesh.new(); bm.from_mesh(em.data); bm.faces.ensure_lookup_table()
    ks = set(keep); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in ks], context='FACES'); bm.to_mesh(em.data); bm.free()
    for md in list(em.modifiers):
        if md.type not in ('ARMATURE', 'LAPLACIANSMOOTH'): em.modifiers.remove(md)
    em.data.materials.clear()
    hm = bpy.data.materials.new(name + '_Strands'); hm.use_nodes = True; N = hm.node_tree.nodes; L = hm.node_tree.links
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL': N.remove(n)
    hp = N.new('ShaderNodeBsdfPrincipled')
    hp.inputs['Roughness'].default_value = 0.48; hp.inputs['Specular IOR Level'].default_value = 0.32
    try:
        hp.inputs['Anisotropic'].default_value = 0.5; hp.inputs['Coat Weight'].default_value = 0.0
    except Exception: pass
    tc_ = N.new('ShaderNodeTexCoord'); nzc = N.new('ShaderNodeTexNoise'); nzc.inputs['Scale'].default_value = 900.0
    L.new(tc_.outputs['Object'], nzc.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB'); L.new(nzc.outputs['Fac'], ramp.inputs['Fac'])
    ramp.color_ramp.elements[0].position = 0.3; ramp.color_ramp.elements[0].color = (0.010, 0.0065, 0.0045, 1)
    ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (0.032, 0.020, 0.013, 1)
    L.new(ramp.outputs['Color'], hp.inputs['Base Color'])
    L.new(hp.outputs[0], N['Material Output'].inputs['Surface'])
    em.data.materials.append(hm)
    # strands: Geometry Nodes curves rebuilt every frame on the armature-deformed scalp (particle hair mis-places its keys on
    # this deformed copy): points on the faces -> a short curve along each normal -> curl noise -> tapered radius -> hair shader
    ng = bpy.data.node_groups.new(name + '_StrandGN', 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    G = ng.nodes; GL = ng.links; gi = G.new('NodeGroupInput'); go = G.new('NodeGroupOutput')
    dp = G.new('GeometryNodeDistributePointsOnFaces'); dp.distribute_method = 'RANDOM'; dp.inputs['Density'].default_value = density
    GL.new(gi.outputs[0], dp.inputs['Mesh'])
    cl = G.new('GeometryNodeCurvePrimitiveLine'); cl.inputs['Start'].default_value = (0, 0, -0.004); cl.inputs['End'].default_value = (0, 0, length)
    rs = G.new('GeometryNodeResampleCurve'); rs.inputs['Count'].default_value = 7; GL.new(cl.outputs[0], rs.inputs['Curve'])
    io = G.new('GeometryNodeInstanceOnPoints'); GL.new(dp.outputs['Points'], io.inputs['Points']); GL.new(rs.outputs[0], io.inputs['Instance'])
    cmb = G.new('ShaderNodeVectorMath'); cmb.operation = 'SCALE'; GL.new(dp.outputs['Normal'], cmb.inputs[0]); cmb.inputs['Scale'].default_value = normal_f
    add = G.new('ShaderNodeVectorMath'); add.operation = 'ADD'; GL.new(cmb.outputs[0], add.inputs[0]); add.inputs[1].default_value = tuple(-fwd * comb[0] - upl * comb[1])
    jit = G.new('FunctionNodeRandomValue'); jit.data_type = 'FLOAT_VECTOR'; jit.inputs['Min'].default_value = (-0.35, -0.35, -0.35); jit.inputs['Max'].default_value = (0.35, 0.35, 0.35)
    add2 = G.new('ShaderNodeVectorMath'); add2.operation = 'ADD'; GL.new(add.outputs[0], add2.inputs[0]); GL.new(jit.outputs['Value'], add2.inputs[1])
    al = G.new('FunctionNodeAlignRotationToVector'); al.axis = 'Z'; GL.new(add2.outputs[0], al.inputs['Vector'])
    GL.new(al.outputs['Rotation'], io.inputs['Rotation'])
    rnd = G.new('FunctionNodeRandomValue'); rnd.data_type = 'FLOAT'; rnd.inputs['Min'].default_value = 0.6; rnd.inputs['Max'].default_value = 1.15
    GL.new(rnd.outputs['Value'], io.inputs['Scale'])
    ri = G.new('GeometryNodeRealizeInstances'); GL.new(io.outputs[0], ri.inputs[0])
    # curl: two noise octaves on the strand position, growing from root (0) to tip (1)
    pos = G.new('GeometryNodeInputPosition'); sp = G.new('GeometryNodeSplineParameter')
    nz = G.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = curl_scale; nz.inputs['Detail'].default_value = 3
    GL.new(pos.outputs[0], nz.inputs['Vector'])
    sub = G.new('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'; GL.new(nz.outputs['Color'], sub.inputs[0]); sub.inputs[1].default_value = (0.5, 0.5, 0.5)
    sc_ = G.new('ShaderNodeVectorMath'); sc_.operation = 'SCALE'; GL.new(sub.outputs[0], sc_.inputs[0])
    amp = G.new('ShaderNodeMath'); amp.operation = 'MULTIPLY'; GL.new(sp.outputs['Factor'], amp.inputs[0]); amp.inputs[1].default_value = curl
    GL.new(amp.outputs[0], sc_.inputs['Scale'])
    setp = G.new('GeometryNodeSetPosition'); GL.new(ri.outputs[0], setp.inputs['Geometry']); GL.new(sc_.outputs[0], setp.inputs['Offset'])
    rad = G.new('ShaderNodeMapRange'); GL.new(sp.outputs['Factor'], rad.inputs['Value']); rad.inputs['To Min'].default_value = root_r; rad.inputs['To Max'].default_value = root_r * 0.25
    scr = G.new('GeometryNodeSetCurveRadius'); GL.new(setp.outputs[0], scr.inputs['Curve']); GL.new(rad.outputs['Result'], scr.inputs['Radius'])
    # Cycles here does not render curve instances coming out of a mesh object's modifier: thin 3-sided tubes instead
    prof = G.new('GeometryNodeCurvePrimitiveCircle'); prof.inputs['Resolution'].default_value = 3; prof.inputs['Radius'].default_value = 1.0
    c2m = G.new('GeometryNodeCurveToMesh'); GL.new(scr.outputs[0], c2m.inputs['Curve']); GL.new(prof.outputs['Curve'], c2m.inputs['Profile Curve'])
    if 'Scale' in c2m.inputs: GL.new(rad.outputs['Result'], c2m.inputs['Scale'])      # 4.2+: Curve to Mesh ignores the radius attribute
    try: c2m.inputs['Fill Caps'].default_value = False
    except Exception: pass
    shs = G.new('GeometryNodeSetShadeSmooth'); GL.new(c2m.outputs[0], shs.inputs['Geometry'])
    sm = G.new('GeometryNodeSetMaterial'); GL.new(shs.outputs[0], sm.inputs['Geometry']); sm.inputs['Material'].default_value = hm
    GL.new(sm.outputs[0], go.inputs[0])
    gm = em.modifiers.new('Strands', 'NODES'); gm.node_group = ng
    # the mesh hair underneath: darker and rougher (root layer), so the clay lumps stop reading
    mm = me.materials[0]; Nn = mm.node_tree.nodes; Ll = mm.node_tree.links; P = Nn.get('Principled BSDF')
    # the melted mesh hair under the strands goes near-black and matte (no purple bruise tint or old curl edges showing through)
    at = Nn.new('ShaderNodeAttribute'); at.attribute_type = 'GEOMETRY'; at.attribute_name = 'HairRegion'
    src = P.inputs['Base Color'].links[0].from_socket
    dk = Nn.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MIX'
    Ll.new(at.outputs['Fac'], dk.inputs['Factor']); Ll.new(src, dk.inputs[6]); dk.inputs[7].default_value = (0.010, 0.0068, 0.0050, 1)
    Ll.new(dk.outputs[2], P.inputs['Base Color'])
    rsrc = P.inputs['Roughness'].links[0].from_socket if P.inputs['Roughness'].links else None
    rr_ = Nn.new('ShaderNodeMix'); rr_.data_type = 'FLOAT'; Ll.new(at.outputs['Fac'], rr_.inputs['Factor'])
    if rsrc: Ll.new(rsrc, rr_.inputs[2])
    else: rr_.inputs[2].default_value = P.inputs['Roughness'].default_value
    rr_.inputs[3].default_value = 0.85; Ll.new(rr_.outputs[0], P.inputs['Roughness'])
    return em
