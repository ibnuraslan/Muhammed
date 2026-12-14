"""Shared painted look for all films: painted cel shading (toon) and flat emissive materials."""
import bpy


def toon(name, base, shadow, hi=None, rim=(1.0, 0.62, 0.35), rim_amt=0.35, paint=0.08, emit=0.0, brush=None):
    """Painted-look material.

    Light amount (from real scene lights) is turned into a soft 2-tone painted
    ramp whose shadow edge is broken up by brush-like noise; colours are tinted
    by the light colour (warm key / cool fill), crevices darkened by AO, and a
    warm rim is added where the key light grazes the form.
    """
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*base, 1)
    m.use_nodes = True
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    hi = hi or tuple(min(1, c * 1.22 + 0.04) for c in base)

    diff = n.new("ShaderNodeBsdfDiffuse")
    s2r = n.new("ShaderNodeShaderToRGB")
    l.new(diff.outputs[0], s2r.inputs[0])
    lum = n.new("ShaderNodeRGBToBW")
    l.new(s2r.outputs["Color"], lum.inputs[0])

    # brush breakup of the terminator
    tc = n.new("ShaderNodeTexCoord")
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 38.0
    noise.inputs["Detail"].default_value = 3.0
    noise.inputs["Distortion"].default_value = 2.5
    l.new(tc.outputs["Object"], noise.inputs["Vector"])
    brush_amt = brush
    brush = n.new("ShaderNodeMath")
    brush.operation = "MULTIPLY_ADD"
    brush.inputs[1].default_value = (0.18 + paint * 0.6) if brush_amt is None else brush_amt
    l.new(noise.outputs["Fac"], brush.inputs[0])
    l.new(lum.outputs[0], brush.inputs[2])
    shift = n.new("ShaderNodeMath")
    shift.operation = "SUBTRACT"
    shift.inputs[1].default_value = (0.09 + paint * 0.3) if brush_amt is None else brush_amt / 2
    l.new(brush.outputs[0], shift.inputs[0])

    ramp = n.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "EASE"
    cr.elements[0].position = 0.10
    cr.elements[0].color = (*shadow, 1)
    cr.elements[1].position = 0.26
    cr.elements[1].color = (*base, 1)
    e = cr.elements.new(0.75)
    e.color = (*base, 1)
    e2 = cr.elements.new(0.95)
    e2.color = (*hi, 1)
    l.new(shift.outputs[0], ramp.inputs[0])

    # tint by the colour of the light that hits it (normalised)
    norm = n.new("ShaderNodeMix")
    norm.data_type = "RGBA"
    norm.blend_type = "DIVIDE"
    norm.inputs["Factor"].default_value = 1.0
    l.new(s2r.outputs["Color"], norm.inputs["A"])
    mx = n.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    mx.inputs[1].default_value = 0.05
    l.new(lum.outputs[0], mx.inputs[0])
    l.new(mx.outputs[0], norm.inputs["B"])
    clampc = n.new("ShaderNodeMix")
    clampc.data_type = "RGBA"
    clampc.blend_type = "MIX"
    clampc.clamp_result = True
    clampc.inputs["Factor"].default_value = 0.0
    l.new(norm.outputs["Result"], clampc.inputs["A"])
    tint = n.new("ShaderNodeMix")
    tint.data_type = "RGBA"
    tint.blend_type = "MULTIPLY"
    tint.inputs["Factor"].default_value = 0.45
    l.new(ramp.outputs["Color"], tint.inputs["A"])
    l.new(clampc.outputs["Result"], tint.inputs["B"])

    # ambient occlusion in creases
    ao = n.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.25
    aom = n.new("ShaderNodeMix")
    aom.data_type = "RGBA"
    aom.blend_type = "MULTIPLY"
    l.new(ao.outputs["AO"], aom.inputs["Factor"])
    aom.inputs["Factor"].default_value = 1.0
    inv = n.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    l.new(ao.outputs["AO"], inv.inputs[1])
    aof = n.new("ShaderNodeMath")
    aof.operation = "MULTIPLY"
    aof.inputs[1].default_value = 0.6
    l.new(inv.outputs[0], aof.inputs[0])
    l.new(aof.outputs[0], aom.inputs["Factor"])
    l.new(tint.outputs["Result"], aom.inputs["A"])
    aom.inputs["B"].default_value = (*shadow, 1)

    # paint texture over the surface (low-frequency colour variation)
    pn = n.new("ShaderNodeTexNoise")
    pn.inputs["Scale"].default_value = 6.0
    pn.inputs["Detail"].default_value = 8.0
    l.new(tc.outputs["Object"], pn.inputs["Vector"])
    mixp = n.new("ShaderNodeMix")
    mixp.data_type = "RGBA"
    mixp.blend_type = "SOFT_LIGHT"
    mixp.inputs["Factor"].default_value = paint * 1.6
    l.new(aom.outputs["Result"], mixp.inputs["A"])
    l.new(pn.outputs["Color"], mixp.inputs["B"])

    # rim where lit and grazing
    lw = n.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.3
    rr = n.new("ShaderNodeMapRange")
    rr.inputs["From Min"].default_value = 0.55
    rr.inputs["From Max"].default_value = 0.75
    l.new(lw.outputs["Facing"], rr.inputs["Value"])
    rl = n.new("ShaderNodeMath")
    rl.operation = "MULTIPLY"
    l.new(rr.outputs["Result"], rl.inputs[0])
    l.new(lum.outputs[0], rl.inputs[1])
    rim_mix = n.new("ShaderNodeMix")
    rim_mix.data_type = "RGBA"
    rim_mix.blend_type = "SCREEN"
    rim_amt_node = n.new("ShaderNodeMath")
    rim_amt_node.operation = "MULTIPLY"
    rim_amt_node.inputs[1].default_value = rim_amt * 1.6
    l.new(rl.outputs[0], rim_amt_node.inputs[0])
    l.new(rim_amt_node.outputs[0], rim_mix.inputs["Factor"])
    l.new(mixp.outputs["Result"], rim_mix.inputs["A"])
    rim_mix.inputs["B"].default_value = (*rim, 1)

    em = n.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = emit or 1.0
    l.new(rim_mix.outputs["Result"], em.inputs["Color"])
    l.new(em.outputs[0], out.inputs[0])
    return m


def flat(name, color, strength=1.0, alpha=None):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    if alpha is None:
        nt.links.new(em.outputs[0], out.inputs[0])
    else:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
        m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    return m


