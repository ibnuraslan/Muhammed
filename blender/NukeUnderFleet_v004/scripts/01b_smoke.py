"""NukeUnderFleet v004 stage A2: real-smoke look for the blast column, cap, dome and base surge.

The director's v003 note: the column, dome and surge read as stacked white balls and smooth mounds. Here every puff cloud
is fused into ONE surface (points -> volume -> mesh, so no individual ball silhouette survives). The surface is then
pushed around by animated world-space fractal noise that scrolls upward (rising, billowing, churning). The shader
gives grey-white density variation and soft, noise-broken (wispy) edges. Everything is mesh + surface shader (no
volumes, no grain) to hold the 120 s/frame budget.

Run:  blender -b a3.blend --python 01b_smoke.py -- a4.blend
"""
import bpy, sys, math

out_path = sys.argv[sys.argv.index("--") + 1]
O = bpy.data.objects
FX_T = O["FX_Time"]


def new_mathf(N, L):
    def M(op, a_, b_=None, c_=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a_, b_, c_)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    return M


def store_snrm(N, L, geo, iters):
    nr = N.new("GeometryNodeInputNormal")
    bl = N.new("GeometryNodeBlurAttribute"); bl.data_type = 'FLOAT_VECTOR'; bl.inputs["Iterations"].default_value = iters
    L.new(nr.outputs[0], bl.inputs["Value"])
    st = N.new("GeometryNodeStoreNamedAttribute"); st.data_type = 'FLOAT_VECTOR'; st.domain = 'POINT'
    st.inputs["Name"].default_value = "snrm"; L.new(geo, st.inputs["Geometry"]); L.new(bl.outputs[0], st.inputs["Value"])
    return st.outputs[0]


def churn(N, L, M, geo, ref, amp_k, freq_k, rise_k, w_k=0.12, detail=6.0, rough=0.62, smooth_iter=0, snrm_iter=25, zsq=1.0):
    """Displace geo along its normal by animated fractal noise. ref = a single float socket (the effect's size, m):
    noise feature size = ref*freq_k, amplitude = ref*amp_k, the noise field scrolls up at ref*rise_k m/s."""
    if smooth_iter:
        sm = N.new("GeometryNodeBlurAttribute"); sm.data_type = 'FLOAT_VECTOR'
        pos0 = N.new("GeometryNodeInputPosition"); L.new(pos0.outputs[0], sm.inputs["Value"])
        sm.inputs["Iterations"].default_value = smooth_iter
        sp0 = N.new("GeometryNodeSetPosition"); L.new(geo, sp0.inputs["Geometry"]); L.new(sm.outputs[0], sp0.inputs["Position"])
        geo = sp0.outputs[0]
    geo = store_snrm(N, L, geo, snrm_iter)
    ti = N.new("GeometryNodeObjectInfo"); ti.inputs["Object"].default_value = FX_T; ti.transform_space = 'ORIGINAL'
    ts = N.new("ShaderNodeSeparateXYZ"); L.new(ti.outputs["Location"], ts.inputs[0]); t = ts.outputs["X"]
    pos = N.new("GeometryNodeInputPosition")
    up = N.new("ShaderNodeCombineXYZ"); L.new(M('MULTIPLY', M('MULTIPLY', t, ref), -rise_k), up.inputs["Z"])
    sh = N.new("ShaderNodeVectorMath"); sh.operation = 'ADD'; L.new(pos.outputs[0], sh.inputs[0]); L.new(up.outputs[0], sh.inputs[1])
    sq = N.new("ShaderNodeVectorMath"); sq.operation = 'MULTIPLY'; sq.inputs[1].default_value = (1.0, 1.0, zsq)
    L.new(sh.outputs[0], sq.inputs[0]); sh = sq
    nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = '4D'
    L.new(sh.outputs[0], nz.inputs["Vector"]); L.new(M('MULTIPLY', t, w_k), nz.inputs["W"])
    L.new(M('DIVIDE', 1.0, M('MAXIMUM', M('MULTIPLY', ref, freq_k), 0.01)), nz.inputs["Scale"])
    nz.inputs["Detail"].default_value = detail; nz.inputs["Roughness"].default_value = rough
    # ridged-ish: |fac-0.5| pushes billows outward and carves crevices
    nf = N.new("ShaderNodeTexNoise"); nf.noise_dimensions = '4D'; nf.inputs["Detail"].default_value = 4; nf.inputs["Roughness"].default_value = 0.7
    L.new(sh.outputs[0], nf.inputs["Vector"]); L.new(M('MULTIPLY', t, w_k * 2.0), nf.inputs["W"])
    L.new(M('DIVIDE', 3.2, M('MAXIMUM', M('MULTIPLY', ref, freq_k), 0.01)), nf.inputs["Scale"])
    d = M('ADD', M('SUBTRACT', nz.outputs["Fac"], 0.47), M('MULTIPLY', M('SUBTRACT', nf.outputs["Fac"], 0.5), 0.45))
    amp = M('MULTIPLY', ref, amp_k)
    nrm = N.new("GeometryNodeInputNormal")
    vs = N.new("ShaderNodeVectorMath"); vs.operation = 'SCALE'; L.new(nrm.outputs[0], vs.inputs[0]); L.new(M('MULTIPLY', d, amp), vs.inputs["Scale"])
    sp = N.new("GeometryNodeSetPosition"); L.new(geo, sp.inputs["Geometry"]); L.new(vs.outputs[0], sp.inputs["Offset"])
    return sp.outputs[0]


def haze_shell(N, L, M, geo, ref, k, mat_):
    """A copy of the surface pushed out along the smoothed normal, in a faint noisy material: a soft wispy fringe."""
    na = N.new("GeometryNodeInputNamedAttribute"); na.data_type = 'FLOAT_VECTOR'; na.inputs["Name"].default_value = "snrm"
    vs = N.new("ShaderNodeVectorMath"); vs.operation = 'SCALE'; L.new(na.outputs["Attribute"], vs.inputs[0]); L.new(M('MULTIPLY', ref, k), vs.inputs["Scale"])
    sp = N.new("GeometryNodeSetPosition"); L.new(geo, sp.inputs["Geometry"]); L.new(vs.outputs[0], sp.inputs["Offset"])
    sm = N.new("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = mat_; L.new(sp.outputs[0], sm.inputs["Geometry"])
    return sm.outputs[0]


def fuse_cloud(obj_name, size_k, vox_ref, vox_k, vox_min, amp_k, freq_k, rise_k, thresh=0.3, fill=False, zsq=1.0, haze=0.0, big=None):
    """Replace the puff instancing of a gn_cloud object by a fused, churned surface."""
    o = O[obj_name]; g = o.modifiers["GN"].node_group; N, L = g.nodes, g.links
    M = new_mathf(N, L)
    inst = next(n for n in N if n.bl_idname == "GeometryNodeInstanceOnPoints")
    smat = next(n for n in N if n.bl_idname == "GeometryNodeSetMaterial")
    pts_src = inst.inputs["Points"].links[0].from_socket
    sc_link = inst.inputs["Scale"].links[0].from_socket          # the puff radius field (a float)
    kn = sc_link.node                                              # size * keep (keep = stochastic dissolve)
    if kn.bl_idname == "ShaderNodeMath" and kn.inputs[0].links:
        sc_link = kn.inputs[0].links[0].from_socket                # dissolve by alpha instead of shrinking balls
    if fill:                                                       # fill the hollow tube: an inner copy of the points
        tr = N.new("GeometryNodeTransform"); tr.inputs["Scale"].default_value = (0.5, 0.5, 1.0); L.new(pts_src, tr.inputs["Geometry"])
        jn = N.new("GeometryNodeJoinGeometry"); L.new(pts_src, jn.inputs[0]); L.new(tr.outputs[0], jn.inputs[0])
        pts_src = jn.outputs[0]
    # reference size for this effect (single value from the driver empty)
    ri = N.new("GeometryNodeObjectInfo"); ri.inputs["Object"].default_value = O[vox_ref[0]]; ri.transform_space = 'ORIGINAL'
    rs = N.new("ShaderNodeSeparateXYZ"); L.new(ri.outputs["Scale"], rs.inputs[0]); ref = rs.outputs[vox_ref[1]]
    p2v = N.new("GeometryNodePointsToVolume"); p2v.inputs["Resolution Mode"].default_value = 'Size'
    L.new(pts_src, p2v.inputs["Points"]); L.new(M('MULTIPLY', sc_link, size_k), p2v.inputs["Radius"])
    p2v.inputs["Density"].default_value = 1.0
    L.new(M('MAXIMUM', M('MULTIPLY', ref, vox_k), vox_min), p2v.inputs["Voxel Size"])
    v2m = N.new("GeometryNodeVolumeToMesh"); v2m.inputs["Resolution Mode"].default_value = 'Grid'
    v2m.inputs["Threshold"].default_value = thresh
    L.new(p2v.outputs[0], v2m.inputs["Volume"])
    geo = v2m.outputs[0]
    if big:     # large, slow, irregular swell first: the silhouette wanders (no straight tube, no even bump lattice)
        geo = churn(N, L, M, geo, ref, big[0], big[1], big[2], w_k=0.05, detail=3.0, rough=0.5, smooth_iter=big[4], snrm_iter=10, zsq=big[3])
    geo = churn(N, L, M, geo, ref, amp_k, freq_k, rise_k, smooth_iter=0 if big else 2, zsq=zsq)
    # dissolve (FX_Fall.y 0..1): patchy world-noise alpha, so the cloud thins and tears apart instead of shrinking
    fi = N.new("GeometryNodeObjectInfo"); fi.inputs["Object"].default_value = O["FX_Fall"]; fi.transform_space = 'ORIGINAL'
    fsx = N.new("ShaderNodeSeparateXYZ"); L.new(fi.outputs["Location"], fsx.inputs[0])
    pz = N.new("GeometryNodeInputPosition"); dn = N.new("ShaderNodeTexNoise"); dn.inputs["Detail"].default_value = 4
    L.new(pz.outputs[0], dn.inputs["Vector"]); L.new(M('DIVIDE', 1.0, M('MAXIMUM', M('MULTIPLY', ref, 0.8), 0.5)), dn.inputs["Scale"])
    dis = M('MINIMUM', M('MAXIMUM', M('MULTIPLY', M('SUBTRACT', M('MULTIPLY', fsx.outputs["Y"], 1.3), M('SUBTRACT', dn.outputs["Fac"], 0.2)), 3.0), 0.0), 1.0)
    sd = N.new("GeometryNodeStoreNamedAttribute"); sd.data_type = 'FLOAT'; sd.domain = 'POINT'; sd.inputs["Name"].default_value = "dissolve"
    L.new(geo, sd.inputs["Geometry"]); L.new(dis, sd.inputs["Value"]); geo = sd.outputs[0]
    ssm = N.new("GeometryNodeSetShadeSmooth"); L.new(geo, ssm.inputs["Geometry"])
    L.new(ssm.outputs[0], smat.inputs["Geometry"])
    if haze:
        mo = smat.outputs[0].links[0].to_socket
        jn = N.new("GeometryNodeJoinGeometry"); L.new(smat.outputs[0], jn.inputs[0])
        L.new(haze_shell(N, L, M, ssm.outputs[0], ref, haze, M_HAZE), jn.inputs[0]); L.new(jn.outputs[0], mo)
    N.remove(inst)
    print("SMOKE fused", obj_name)


def haze_mat():
    m = bpy.data.materials.new("M_SmokeHaze"); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; M = new_mathf(N, L)
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); geo = N.new("ShaderNodeNewGeometry")
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "snrm"
    vt = N.new("ShaderNodeVectorTransform"); vt.vector_type = 'NORMAL'; vt.convert_from = 'OBJECT'; vt.convert_to = 'WORLD'; L.new(at.outputs["Vector"], vt.inputs[0])
    nn = N.new("ShaderNodeVectorMath"); nn.operation = 'NORMALIZE'; L.new(vt.outputs[0], nn.inputs[0])
    dt = N.new("ShaderNodeVectorMath"); dt.operation = 'DOT_PRODUCT'; L.new(nn.outputs[0], dt.inputs[0]); L.new(geo.outputs["Incoming"], dt.inputs[1])
    fs = M('ABSOLUTE', dt.outputs["Value"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.035; nz.inputs["Detail"].default_value = 8; nz.inputs["Roughness"].default_value = 0.72
    L.new(geo.outputs["Position"], nz.inputs["Vector"])
    wis = M('MINIMUM', M('MAXIMUM', M('MULTIPLY', M('SUBTRACT', nz.outputs["Fac"], 0.42), 2.6), 0.0), 1.0)
    ad = N.new("ShaderNodeAttribute"); ad.attribute_name = "dissolve"
    a = M('MULTIPLY', M('MULTIPLY', M('MULTIPLY', wis, M('POWER', fs, 1.3)), 0.55), M('SUBTRACT', 1.0, ad.outputs["Fac"]))
    df = N.new("ShaderNodeBsdfDiffuse"); df.inputs["Color"].default_value = (0.85, 0.86, 0.87, 1)
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.78, 0.82, 0.86, 1); em.inputs["Strength"].default_value = 0.35
    ad2 = N.new("ShaderNodeAddShader"); L.new(df.outputs[0], ad2.inputs[0]); L.new(em.outputs[0], ad2.inputs[1])
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    L.new(a, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(ad2.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    return m
M_HAZE = haze_mat()

# column: puffs radius R0*(0.06..0.19) -> fused tube with billows; feature size ~0.45 R0
fuse_cloud("FX_ColumnCloud", 2.8, ("FX_Column", "X"), 0.05, 0.6, 0.14, 0.35, 0.12, fill=True, zsq=0.16, haze=0.0,
           big=(0.36, 1.4, 0.06, 0.45, 30))   # 30 blur passes melt the source puffs away
# cap: cauliflower crown
fuse_cloud("FX_CapCloud", 1.8, ("FX_Cap", "X"), 0.022, 0.6, 0.22, 0.16, 0.03, zsq=0.7, haze=0.0)
# surge puff crest along the mist bank (low, wide): reference = surge height
fuse_cloud("FX_SurgeCloud", 1.5, ("FX_Surge", "Z"), 0.16, 0.3, 0.40, 1.0, 0.06, haze=0.5)

# ------------------------------------------------------------------ dome: fine subdivision + churned spray surface
dome = O["FX_DomeMesh"]
for m_ in list(dome.modifiers):
    dome.modifiers.remove(m_)
g = bpy.data.node_groups.new("GN_DomeSpray", 'GeometryNodeTree')
g.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
g.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
N, L = g.nodes, g.links; M = new_mathf(N, L)
gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
sub = N.new("GeometryNodeSubdivideMesh"); sub.inputs["Level"].default_value = 3; L.new(gi.outputs[0], sub.inputs["Mesh"])
# the dome mesh is a unit sphere scaled by FX_Dome via a constraint, so it is displaced in its own unit space:
# streaky spray -- noise stretched along the outward normal (radial jets), scrolling outward with time
ti = N.new("GeometryNodeObjectInfo"); ti.inputs["Object"].default_value = FX_T; ti.transform_space = 'ORIGINAL'
ts = N.new("ShaderNodeSeparateXYZ"); L.new(ti.outputs["Location"], ts.inputs[0]); t = ts.outputs["X"]
pos = N.new("GeometryNodeInputPosition"); nrm = N.new("GeometryNodeInputNormal")
ln = N.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'; L.new(pos.outputs[0], ln.inputs[0])
dirn = N.new("ShaderNodeVectorMath"); dirn.operation = 'NORMALIZE'; L.new(pos.outputs[0], dirn.inputs[0])
# jets: 3D noise of the direction only (constant along a ray) = radial streaks; plus 4D churn
nz1 = N.new("ShaderNodeTexNoise"); nz1.noise_dimensions = '4D'; nz1.inputs["Scale"].default_value = 7.0
nz1.inputs["Detail"].default_value = 2.5; nz1.inputs["Roughness"].default_value = 0.5
L.new(dirn.outputs[0], nz1.inputs["Vector"]); L.new(M('MULTIPLY', t, 0.6), nz1.inputs["W"])
nz2 = N.new("ShaderNodeTexNoise"); nz2.noise_dimensions = '4D'; nz2.inputs["Scale"].default_value = 5.0
nz2.inputs["Detail"].default_value = 3; nz2.inputs["Roughness"].default_value = 0.5
L.new(pos.outputs[0], nz2.inputs["Vector"]); L.new(M('MULTIPLY', t, 0.9), nz2.inputs["W"])
d = M('ADD', M('MULTIPLY', M('SUBTRACT', nz1.outputs["Fac"], 0.42), 0.30), M('MULTIPLY', M('SUBTRACT', nz2.outputs["Fac"], 0.5), 0.07))
# keep the foot under the water seated (no lift below z~0)
sz = N.new("ShaderNodeSeparateXYZ"); L.new(pos.outputs[0], sz.inputs[0])
fz = M('MINIMUM', M('MAXIMUM', M('MULTIPLY', M('ADD', sz.outputs["Z"], 0.3), 3.0), 0.0), 1.0)
vs = N.new("ShaderNodeVectorMath"); vs.operation = 'SCALE'; L.new(dirn.outputs[0], vs.inputs[0]); L.new(M('MULTIPLY', d, fz), vs.inputs["Scale"])
sp = N.new("GeometryNodeSetPosition"); L.new(store_snrm(N, L, sub.outputs[0], 6), sp.inputs["Geometry"]); L.new(vs.outputs[0], sp.inputs["Offset"])
ssm = N.new("GeometryNodeSetShadeSmooth"); L.new(sp.outputs[0], ssm.inputs["Geometry"]); L.new(ssm.outputs[0], go.inputs[0])
dome.modifiers.new("GN", 'NODES').node_group = g
print("SMOKE dome")

# ------------------------------------------------------------------ surge body: churned, higher-frequency billows
sb = O["FX_SurgeBody"]; g = sb.modifiers["GN"].node_group; N, L = g.nodes, g.links; M = new_mathf(N, L)
smat = next(n for n in N if n.bl_idname == "GeometryNodeSetMaterial")
src = smat.inputs["Geometry"].links[0].from_socket
ri = N.new("GeometryNodeObjectInfo"); ri.inputs["Object"].default_value = O["FX_Surge"]; ri.transform_space = 'ORIGINAL'
rs = N.new("ShaderNodeSeparateXYZ"); L.new(ri.outputs["Scale"], rs.inputs[0])
geo = churn(N, L, M, src, rs.outputs["Z"], 0.55, 1.1, 0.05)
L.new(geo, smat.inputs["Geometry"])
print("SMOKE surge body")


# ------------------------------------------------------------------ smoke shader
def smoke_shader(mat, base=(0.93, 0.94, 0.95), deep=(0.40, 0.40, 0.42), edge_lo=0.02, edge_hi=0.55, feat=60.0, wisp=0.7,
                 trans=0.30, emit_k=0.5, streak=0.35, bump=0.4):
    """Keeps the material's existing colour chain (height ramp, underside shade, the GREEN mix node 02_animate keys)
    and replaces what follows it: density variation (grey crevices), a fine billow bump, translucency, and soft,
    noise-broken edges (alpha falls off toward the silhouette, broken up by world noise -> wisps)."""
    nt = mat.node_tree; N, L = nt.nodes, nt.links; M = new_mathf(N, L)
    out = next(n for n in N if n.bl_idname == "ShaderNodeOutputMaterial")
    green = next((n for n in N if n.bl_idname == "ShaderNodeMix" and n.name.endswith("GREEN")), None)
    col = green.outputs["Result"] if green else None
    em_old = next((n for n in N if n.bl_idname == "ShaderNodeEmission"), None)
    shadow = tuple(em_old.inputs["Color"].default_value) if em_old else (0.5, 0.55, 0.6, 1)
    emit = em_old.inputs["Strength"].default_value if em_old else 0.25
    for n in list(N):     # drop everything downstream of the colour chain
        if n.bl_idname in ("ShaderNodeBsdfDiffuse", "ShaderNodeBsdfTranslucent", "ShaderNodeEmission", "ShaderNodeMixShader",
                           "ShaderNodeAddShader", "ShaderNodeBsdfTransparent", "ShaderNodeLayerWeight", "ShaderNodeBump"):
            N.remove(n)
    tc = N.new("ShaderNodeTexCoord")
    geo = N.new("ShaderNodeNewGeometry")
    # density variation: large world noise -> grey-white patches; small noise -> crevice darkening
    n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.0 / feat; n1.inputs["Detail"].default_value = 6
    n1.inputs["Roughness"].default_value = 0.6; L.new(geo.outputs["Position"], n1.inputs["Vector"])
    n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 7.0 / feat; n2.inputs["Detail"].default_value = 8
    n2.inputs["Roughness"].default_value = 0.65; sq2 = N.new("ShaderNodeVectorMath"); sq2.operation = 'MULTIPLY'; sq2.inputs[1].default_value = (1.0, 1.0, streak)
    L.new(geo.outputs["Position"], sq2.inputs[0]); L.new(sq2.outputs[0], n2.inputs["Vector"])
    dens = M('ADD', M('MULTIPLY', n1.outputs["Fac"], 0.6), M('MULTIPLY', n2.outputs["Fac"], 0.4))
    dr = N.new("ShaderNodeMapRange"); dr.inputs["From Min"].default_value = 0.30; dr.inputs["From Max"].default_value = 0.68
    L.new(dens, dr.inputs["Value"])
    mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; L.new(dr.outputs[0], mx.inputs["Factor"])
    mx.inputs["A"].default_value = (*deep, 1)
    if col is not None: L.new(col, mx.inputs["B"])
    else: mx.inputs["B"].default_value = (*base, 1)
    # billow bump from the same field
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = feat * 0.05
    L.new(n2.outputs["Fac"], bp.inputs["Height"])
    df = N.new("ShaderNodeBsdfDiffuse"); L.new(mx.outputs["Result"], df.inputs["Color"]); L.new(bp.outputs[0], df.inputs["Normal"])
    tl = N.new("ShaderNodeBsdfTranslucent"); L.new(mx.outputs["Result"], tl.inputs["Color"])
    a1 = N.new("ShaderNodeMixShader"); a1.inputs[0].default_value = trans; L.new(df.outputs[0], a1.inputs[1]); L.new(tl.outputs[0], a1.inputs[2])
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = shadow; em.inputs["Strength"].default_value = emit * emit_k
    a2 = N.new("ShaderNodeAddShader"); L.new(a1.outputs[0], a2.inputs[0]); L.new(em.outputs[0], a2.inputs[1])
    # soft wispy edges: facing (1 at face-on) + world noise -> alpha
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    n3 = N.new("ShaderNodeTexNoise"); n3.inputs["Scale"].default_value = 2.5 / feat; n3.inputs["Detail"].default_value = 7
    n3.inputs["Roughness"].default_value = 0.7; L.new(geo.outputs["Position"], n3.inputs["Vector"])
    at = N.new("ShaderNodeAttribute"); at.attribute_name = "snrm"
    vt = N.new("ShaderNodeVectorTransform"); vt.vector_type = 'NORMAL'; vt.convert_from = 'OBJECT'; vt.convert_to = 'WORLD'
    L.new(at.outputs["Vector"], vt.inputs[0])
    nn = N.new("ShaderNodeVectorMath"); nn.operation = 'NORMALIZE'; L.new(vt.outputs[0], nn.inputs[0])
    dt = N.new("ShaderNodeVectorMath"); dt.operation = 'DOT_PRODUCT'; L.new(nn.outputs[0], dt.inputs[0]); L.new(geo.outputs["Incoming"], dt.inputs[1])
    fs = M('ABSOLUTE', dt.outputs["Value"])
    ln_ = N.new("ShaderNodeVectorMath"); ln_.operation = 'LENGTH'; L.new(at.outputs["Vector"], ln_.inputs[0])
    has = M('GREATER_THAN', ln_.outputs["Value"], 0.3)
    facing = M('ADD', M('MULTIPLY', has, fs), M('MULTIPLY', M('SUBTRACT', 1.0, has), M('SUBTRACT', 1.0, lw.outputs["Facing"])))
    fac = M('ADD', facing, M('MULTIPLY', M('SUBTRACT', n3.outputs["Fac"], 0.5), wisp))
    sr = N.new("ShaderNodeMapRange"); sr.inputs["From Min"].default_value = edge_lo; sr.inputs["From Max"].default_value = edge_hi
    sr.interpolation_type = 'SMOOTHSTEP'; L.new(fac, sr.inputs["Value"])
    trn = N.new("ShaderNodeBsdfTransparent"); a3 = N.new("ShaderNodeMixShader")
    ad = N.new("ShaderNodeAttribute"); ad.attribute_name = "dissolve"
    alpha = M('MULTIPLY', sr.outputs[0], M('SUBTRACT', 1.0, ad.outputs["Fac"]))
    L.new(alpha, a3.inputs[0]); L.new(trn.outputs[0], a3.inputs[1]); L.new(a2.outputs[0], a3.inputs[2])
    L.new(a3.outputs[0], out.inputs["Surface"])
    print("SMOKE shader", mat.name)


# spray jets get their own, much softer copy (thin streaks of mist, not shards)
_jm = bpy.data.materials["M_Spray"].copy(); _jm.name = "M_SprayJet"
O["FX_SprayJets"].modifiers["GN"].node_group.nodes[next(n.name for n in O["FX_SprayJets"].modifiers["GN"].node_group.nodes
    if n.bl_idname == "GeometryNodeSetMaterial")].inputs["Material"].default_value = _jm
for _n in O["FX_SprayJets"].modifiers["GN"].node_group.nodes:      # longer, thinner jets
    if _n.bl_idname == "ShaderNodeMath" and _n.operation == 'MULTIPLY' and abs(_n.inputs[1].default_value - 1.9) < 1e-6:
        _n.inputs[1].default_value = 4.5
smoke_shader(_jm, feat=40.0, trans=0.3, edge_lo=0.25, edge_hi=1.05, wisp=0.9, streak=0.2)
smoke_shader(bpy.data.materials["M_Spray"], feat=70.0, trans=0.45, edge_lo=0.03, edge_hi=0.62, wisp=0.85, streak=0.08, emit_k=0.9, bump=0.2)
smoke_shader(bpy.data.materials["M_CapCloud"], feat=160.0, trans=0.1, edge_hi=0.38, wisp=0.5)
smoke_shader(bpy.data.materials["M_SurgePuff"], feat=14.0)
smoke_shader(bpy.data.materials["M_Surge"], feat=22.0, edge_lo=0.05, edge_hi=0.55, wisp=0.7)
smoke_shader(bpy.data.materials["M_Dome"], feat=25.0, deep=(0.46, 0.52, 0.56), wisp=1.1, edge_lo=0.2, edge_hi=1.25, emit_k=0.6, trans=0.45, streak=0.12, bump=0.1)

# ------------------------------------------------------------------ flash core: a soft glow, not a white disk
fm = bpy.data.materials["M_FlashCore"]; N, L = fm.node_tree.nodes, fm.node_tree.links; M = new_mathf(N, L)
out = next(n for n in N if n.bl_idname == "ShaderNodeOutputMaterial")
for n in list(N):
    if n.name != out.name: N.remove(n)
lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 4
tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["Object"], nz.inputs["Vector"])
fa = M('POWER', M('MINIMUM', M('MAXIMUM', M('ADD', M('SUBTRACT', 1.0, lw.outputs["Facing"]), M('MULTIPLY', M('SUBTRACT', nz.outputs["Fac"], 0.5), 0.5)), 0.0), 1.0), 2.2)
em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.85, 0.97, 1.0, 1); L.new(M('MULTIPLY', fa, 40.0), em.inputs["Strength"])
tr = N.new("ShaderNodeBsdfTransparent"); ad = N.new("ShaderNodeAddShader"); L.new(tr.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1])
mx = N.new("ShaderNodeMixShader"); L.new(M('MINIMUM', M('MULTIPLY', fa, 1.6), 1.0), mx.inputs[0]); L.new(ad.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
L.new(mx.outputs[0], out.inputs["Surface"])
fc = O["FX_FlashCore"]
for p_ in fc.data.polygons: p_.use_smooth = True
if not any(m_.type == 'SUBSURF' for m_ in fc.modifiers):
    ss_ = fc.modifiers.new("smooth", 'SUBSURF'); ss_.levels = ss_.render_levels = 2
print("SMOKE flash")

if "--hide-shells" in sys.argv:          # test builds only: stage B (02_animate) keeps them hidden itself
    for nm in ("FX_ColumnShell", "FX_CapShell"):
        o_ = O[nm]; o_.animation_data_clear(); o_.hide_render = True
bpy.ops.wm.save_as_mainfile(filepath=out_path)
print("SMOKE_DONE", out_path)
