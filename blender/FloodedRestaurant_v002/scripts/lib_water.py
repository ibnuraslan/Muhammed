# Water surfaces for FloodedRestaurant (Geometry Nodes, every animated value is a keyable modifier input).
import bpy

def _sock(ng, io, name, typ, default=None, mn=None, mx=None):
    s = ng.interface.new_socket(name, in_out=io, socket_type=typ)
    if default is not None: s.default_value = default
    if mn is not None: s.min_value = mn
    if mx is not None: s.max_value = mx
    return s

def water_group():
    ng = bpy.data.node_groups.get("WaterSurf")
    if ng: return ng
    ng = bpy.data.node_groups.new("WaterSurf", 'GeometryNodeTree')
    _sock(ng, 'OUTPUT', "Geometry", 'NodeSocketGeometry')
    _sock(ng, 'INPUT', "Geometry", 'NodeSocketGeometry')
    for n, d in (("SizeX", 10.0), ("SizeY", 10.0), ("Step", 0.1), ("Level", 1.0), ("Front", 1000.0), ("FrontWidth", 1.0),
                 ("Amp", 0.03), ("AmpRiver", 0.0), ("RiverX", 1e4), ("Scale", 0.6), ("Time", 0.0), ("CutY", -1000.0), ("Lip", 0.0)):
        _sock(ng, 'INPUT', n, 'NodeSocketFloat', d)
    _sock(ng, 'INPUT', "Flow", 'NodeSocketVector', (0.0, 0.0, 0.0))
    _sock(ng, 'INPUT', "HoleMin", 'NodeSocketVector', (1e4, 1e4, -1e4))
    _sock(ng, 'INPUT', "HoleMax", 'NodeSocketVector', (1e4, 1e4, 1e4))
    _sock(ng, 'INPUT', "Material", 'NodeSocketMaterial')
    N = ng.nodes; L = ng.links.new
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    def math(op, a, b=None, c=None):
        m = N.new("ShaderNodeMath"); m.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): m.inputs[i].default_value = v
            else: L(v, m.inputs[i])
        return m.outputs[0]
    # grid with ~Step spacing
    vx = math('ADD', math('FLOOR', math('DIVIDE', gi.outputs["SizeX"], gi.outputs["Step"])), 2.0)
    vy = math('ADD', math('FLOOR', math('DIVIDE', gi.outputs["SizeY"], gi.outputs["Step"])), 2.0)
    g = N.new("GeometryNodeMeshGrid")
    L(gi.outputs["SizeX"], g.inputs["Size X"]); L(gi.outputs["SizeY"], g.inputs["Size Y"])
    f2i = N.new("FunctionNodeFloatToInt"); L(vx, f2i.inputs[0]); L(f2i.outputs[0], g.inputs["Vertices X"])
    f2j = N.new("FunctionNodeFloatToInt"); L(vy, f2j.inputs[0]); L(f2j.outputs[0], g.inputs["Vertices Y"])
    pos = N.new("GeometryNodeInputPosition")
    sep = N.new("ShaderNodeSeparateXYZ"); L(pos.outputs[0], sep.inputs[0])
    # wave front ramp: 1 behind the front (y < Front), 0 ahead of it
    d = math('SUBTRACT', gi.outputs["Front"], sep.outputs["Y"])
    mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = 'SMOOTHERSTEP'
    L(d, mr.inputs["Value"]); mr.inputs["From Min"].default_value = 0.0; L(gi.outputs["FrontWidth"], mr.inputs["From Max"])
    ramp = mr.outputs["Result"]
    # flowing turbulence (4D noise, moved by Flow*Time)
    fl = N.new("ShaderNodeVectorMath"); fl.operation = 'SCALE'; L(gi.outputs["Flow"], fl.inputs[0]); L(gi.outputs["Time"], fl.inputs["Scale"])
    sub = N.new("ShaderNodeVectorMath"); sub.operation = 'SUBTRACT'; L(pos.outputs[0], sub.inputs[0]); L(fl.outputs[0], sub.inputs[1])
    nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = '4D'
    L(sub.outputs[0], nz.inputs["Vector"]); L(gi.outputs["Scale"], nz.inputs["Scale"]); nz.inputs["Detail"].default_value = 4.0
    nz.inputs["Roughness"].default_value = 0.55
    L(math('MULTIPLY', gi.outputs["Time"], 0.35), nz.inputs["W"])
    nz2 = N.new("ShaderNodeTexNoise"); nz2.noise_dimensions = '4D'
    L(sub.outputs[0], nz2.inputs["Vector"]); L(math('MULTIPLY', gi.outputs["Scale"], 4.0), nz2.inputs["Scale"]); nz2.inputs["Detail"].default_value = 2.0
    L(math('MULTIPLY', gi.outputs["Time"], 0.9), nz2.inputs["W"])
    turb = math('ADD', math('SUBTRACT', nz.outputs["Fac"], 0.5), math('MULTIPLY', math('SUBTRACT', nz2.outputs["Fac"], 0.5), 0.35))
    # lip: a raised roll just behind the front
    lipd = math('DIVIDE', math('SUBTRACT', d, math('MULTIPLY', gi.outputs["FrontWidth"], 0.8)), math('MULTIPLY', gi.outputs["FrontWidth"], 0.45))
    lip = math('MULTIPLY', math('EXPONENT', math('MULTIPLY', math('MULTIPLY', lipd, lipd), -1.0)), gi.outputs["Lip"])
    rv = N.new("ShaderNodeMapRange"); rv.interpolation_type = 'SMOOTHSTEP'; L(sep.outputs["X"], rv.inputs["Value"])
    L(math('SUBTRACT', gi.outputs["RiverX"], 3.0), rv.inputs["From Min"]); L(math('ADD', gi.outputs["RiverX"], 1.5), rv.inputs["From Max"])
    amp = math('ADD', gi.outputs["Amp"], math('MULTIPLY', gi.outputs["AmpRiver"], rv.outputs["Result"]))
    z = math('ADD', math('MULTIPLY', gi.outputs["Level"], ramp), math('MULTIPLY', math('MULTIPLY', amp, turb), math('SQRT', ramp)))
    z = math('ADD', z, math('MULTIPLY', lip, ramp))
    off = N.new("ShaderNodeCombineXYZ"); L(z, off.inputs["Z"])
    sp = N.new("GeometryNodeSetPosition"); L(g.outputs["Mesh"], sp.inputs["Geometry"]); L(off.outputs[0], sp.inputs["Offset"])
    # deletion: ahead of the front, inside the hole box, in front of the section cut
    ahead = math('LESS_THAN', ramp, 0.01)
    def between(v, a, b):
        return math('MULTIPLY', math('GREATER_THAN', v, a), math('LESS_THAN', v, b))
    hmin = N.new("ShaderNodeSeparateXYZ"); L(gi.outputs["HoleMin"], hmin.inputs[0])
    hmax = N.new("ShaderNodeSeparateXYZ"); L(gi.outputs["HoleMax"], hmax.inputs[0])
    inhole = math('MULTIPLY', between(sep.outputs["X"], hmin.outputs["X"], hmax.outputs["X"]), between(sep.outputs["Y"], hmin.outputs["Y"], hmax.outputs["Y"]))
    cut = math('LESS_THAN', sep.outputs["Y"], gi.outputs["CutY"])
    kill = math('GREATER_THAN', math('ADD', math('ADD', ahead, inhole), cut), 0.5)
    dg = N.new("GeometryNodeDeleteGeometry"); dg.domain = 'POINT'
    L(sp.outputs[0], dg.inputs["Geometry"]); L(kill, dg.inputs["Selection"])
    # foam attribute for the shader
    st = N.new("GeometryNodeStoreNamedAttribute"); st.data_type = 'FLOAT'; st.domain = 'POINT'; st.inputs["Name"].default_value = "foam"
    L(dg.outputs[0], st.inputs["Geometry"]); L(math('ADD', math('MULTIPLY', math('ADD', turb, math('MULTIPLY', rv.outputs["Result"], 0.12)), 2.2), math('MULTIPLY', lip, 3.0)), st.inputs["Value"])
    sm = N.new("GeometryNodeSetShadeSmooth"); L(st.outputs[0], sm.inputs["Geometry"])
    sm_ = N.new("GeometryNodeSetMaterial"); L(sm.outputs[0], sm_.inputs["Geometry"]); L(gi.outputs["Material"], sm_.inputs["Material"])
    L(sm_.outputs[0], go.inputs["Geometry"])
    return ng

def water_obj(name, loc, size, step, mat, coll, **inputs):
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); coll.objects.link(o); o.location = loc
    m = o.modifiers.new("Water", 'NODES'); m.node_group = water_group()
    ws = {s.name: s.identifier for s in m.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    o["_ws"] = ws
    me.materials.append(mat); getattr(m.properties.inputs, ws["Material"]).value = mat
    wset(o, SizeX=size[0], SizeY=size[1], Step=step, **inputs)
    return o

def wset(o, **vals):
    m = o.modifiers["Water"]; ws = o["_ws"]
    for k, v in vals.items():
        getattr(m.properties.inputs, ws[k]).value = tuple(float(x) for x in v) if isinstance(v, (tuple, list)) else float(v)

def wkey(o, f, **vals):
    """key modifier inputs on frame f (they live on the object's action, so a VO retime moves them)"""
    ws = o["_ws"]
    for k, v in vals.items():
        wset(o, **{k: v})
        o.keyframe_insert('modifiers["Water"].properties.inputs.%s.value' % ws[k], frame=f)

def water_mat(name, col, clear=False, rough=0.04, foam_col=None, spec=0.12):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new
    p = N["Principled BSDF"]; out = N["Material Output"]
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough
    if clear:
        p.inputs["Transmission Weight"].default_value = 1.0; p.inputs["IOR"].default_value = 1.33
        p.inputs["Specular IOR Level"].default_value = 0.35
    else:
        p.inputs["Specular IOR Level"].default_value = spec
        p.inputs["Subsurface Weight"].default_value = 0.0
    if foam_col:
        at = N.new("ShaderNodeAttribute"); at.attribute_name = "foam"
        cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[0].color = (*col, 1)
        cr.color_ramp.elements[1].position = 0.75; cr.color_ramp.elements[1].color = (*foam_col, 1)
        L(at.outputs["Fac"], cr.inputs["Fac"]); L(cr.outputs["Color"], p.inputs["Base Color"])
    # shadow and diffuse rays pass straight through (no caustics needed for lit floors under water / behind glass)
    lp = N.new("ShaderNodeLightPath"); tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    mxm = N.new("ShaderNodeMath"); mxm.operation = 'MAXIMUM'
    L(lp.outputs["Is Shadow Ray"], mxm.inputs[0]); L(lp.outputs["Is Diffuse Ray"], mxm.inputs[1])
    L(mxm.outputs[0], mx.inputs["Fac"]); L(p.outputs["BSDF"], mx.inputs[1]); L(tr.outputs["BSDF"], mx.inputs[2])
    L(mx.outputs["Shader"], out.inputs["Surface"])
    return m
