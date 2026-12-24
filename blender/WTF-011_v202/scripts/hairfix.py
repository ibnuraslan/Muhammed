"""Hair and moustache detail for the Grafter (C27 director fault: hair read as dark clay in close-ups).
Adds fine anisotropic strand bump + roughness/colour variation to Main_Hair, and the same strand detail on the
moustache/brow pixels of Main_Skin (masked by the dark texture colour and head-height band)."""
import bpy

def _strands(N, L, coord_out, scale_vec, detail=6):
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = scale_vec
    L.new(coord_out, mp.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = detail
    nz.inputs['Roughness'].default_value = 0.65; L.new(mp.outputs[0], nz.inputs['Vector'])
    wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
    wv.inputs['Scale'].default_value = 1.0; wv.inputs['Distortion'].default_value = 6.0; wv.inputs['Detail'].default_value = 4
    L.new(mp.outputs[0], wv.inputs['Vector'])
    mx = N.new('ShaderNodeMath'); mx.operation = 'MULTIPLY'; L.new(nz.outputs['Fac'], mx.inputs[0]); L.new(wv.outputs['Fac'], mx.inputs[1])
    return mx.outputs[0], nz.outputs['Fac']

def fix_hair():
    m = bpy.data.materials['Main_Hair']; N = m.node_tree.nodes; L = m.node_tree.links
    P = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord')
    # strands run front-to-back (rig faces +X): stretch the noise along X
    st, nz = _strands(N, L, tc.outputs['Object'], (6.0, 420.0, 300.0))
    # roughness 0.30-0.62
    rr = N.new('ShaderNodeMapRange'); L.new(st, rr.inputs['Value']); rr.inputs['To Min'].default_value = 0.42; rr.inputs['To Max'].default_value = 0.72
    L.new(rr.outputs['Result'], P.inputs['Roughness'])
    # colour: base texture x 0.72..1.25 strand variation, slightly lighter tips
    cm = N.new('ShaderNodeMapRange'); L.new(st, cm.inputs['Value']); cm.inputs['To Min'].default_value = 0.55; cm.inputs['To Max'].default_value = 1.0
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    L.new(N['TEX_color'].outputs['Color'], mul.inputs[6]); L.new(cm.outputs['Result'], mul.inputs[7])
    L.new(mul.outputs[2], P.inputs['Base Color'])
    # fine strand bump on top of the baked normal
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.55; bp.inputs['Distance'].default_value = 0.0015
    L.new(st, bp.inputs['Height']); L.new(N['Normal Map'].outputs['Normal'], bp.inputs['Normal'])
    L.new(bp.outputs['Normal'], P.inputs['Normal'])
    P.inputs['Metallic'].default_value = 0.0
    for l in list(L):
        if l.to_node == P and l.to_socket.name == 'Metallic': L.remove(l)
    P.inputs['Coat Weight'].default_value = 0.0
    P.inputs['Sheen Weight'].default_value = 0.12; P.inputs['Sheen Roughness'].default_value = 0.5
    P.inputs['Specular IOR Level'].default_value = 0.32

def fix_moustache():
    m = bpy.data.materials['Main_Skin']; N = m.node_tree.nodes; L = m.node_tree.links
    P = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord')
    # dark-pixel mask (moustache, brows): luminance < 0.18 -> 1
    sep = N.new('ShaderNodeRGBToBW'); L.new(N['TEX_color'].outputs['Color'], sep.inputs[0])
    dm = N.new('ShaderNodeMapRange'); L.new(sep.outputs[0], dm.inputs['Value']); dm.inputs['From Min'].default_value = 0.10
    dm.inputs['From Max'].default_value = 0.22; dm.inputs['To Min'].default_value = 1.0; dm.inputs['To Max'].default_value = 0.0
    # head band only (object z 1.40-1.70)
    xyz = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], xyz.inputs[0])
    zb = N.new('ShaderNodeMapRange'); zb.interpolation_type = 'SMOOTHSTEP'; L.new(xyz.outputs['Z'], zb.inputs['Value'])
    zb.inputs['From Min'].default_value = 1.40; zb.inputs['From Max'].default_value = 1.44
    zc = N.new('ShaderNodeMapRange'); zc.interpolation_type = 'SMOOTHSTEP'; L.new(xyz.outputs['Z'], zc.inputs['Value'])
    zc.inputs['From Min'].default_value = 1.72; zc.inputs['From Max'].default_value = 1.68
    mk = N.new('ShaderNodeMath'); mk.operation = 'MULTIPLY'; L.new(dm.outputs['Result'], mk.inputs[0]); L.new(zb.outputs['Result'], mk.inputs[1])
    mk2 = N.new('ShaderNodeMath'); mk2.operation = 'MULTIPLY'; L.new(mk.outputs[0], mk2.inputs[0]); L.new(zc.outputs['Result'], mk2.inputs[1])
    # moustache strands run sideways (Y) and slightly down
    st, _ = _strands(N, L, tc.outputs['Object'], (380.0, 9.0, 260.0))
    hm = N.new('ShaderNodeMath'); hm.operation = 'MULTIPLY'; L.new(st, hm.inputs[0]); L.new(mk2.outputs[0], hm.inputs[1])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.7; bp.inputs['Distance'].default_value = 0.0012
    L.new(hm.outputs[0], bp.inputs['Height']); L.new(N['Normal Map'].outputs['Normal'], bp.inputs['Normal'])
    L.new(bp.outputs['Normal'], P.inputs['Normal'])
    # colour variation in the hair pixels only
    cm = N.new('ShaderNodeMapRange'); L.new(st, cm.inputs['Value']); cm.inputs['To Min'].default_value = 0.7; cm.inputs['To Max'].default_value = 1.35
    mixf = N.new('ShaderNodeMix'); mixf.data_type = 'FLOAT'; L.new(mk2.outputs[0], mixf.inputs['Factor']); mixf.inputs[2].default_value = 1.0
    L.new(cm.outputs['Result'], mixf.inputs[3])
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    src = P.inputs['Base Color'].links[0].from_socket
    L.new(src, mul.inputs[6]); L.new(mixf.outputs[0], mul.inputs[7]); L.new(mul.outputs[2], P.inputs['Base Color'])
    # skin realism: SSS + roughness variation (NL skin recipe)
    # pores + micro roughness (kills the waxy read in close-ups)
    pn = N.new('ShaderNodeTexNoise'); pn.inputs['Scale'].default_value = 2600.0; pn.inputs['Detail'].default_value = 3; pn.inputs['Roughness'].default_value = 0.7
    L.new(tc.outputs['Object'], pn.inputs['Vector'])
    vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 1400.0; L.new(tc.outputs['Object'], vo.inputs['Vector'])
    mixp = N.new('ShaderNodeMath'); mixp.operation = 'MULTIPLY_ADD'; L.new(vo.outputs['Distance'], mixp.inputs[0]); mixp.inputs[1].default_value = 0.6; L.new(pn.outputs['Fac'], mixp.inputs[2])
    bp2 = N.new('ShaderNodeBump'); bp2.inputs['Strength'].default_value = 0.22; bp2.inputs['Distance'].default_value = 0.0006
    L.new(mixp.outputs[0], bp2.inputs['Height']); L.new(bp.outputs['Normal'], bp2.inputs['Normal']); L.new(bp2.outputs['Normal'], P.inputs['Normal'])
    rv = N.new('ShaderNodeMapRange'); L.new(pn.outputs['Fac'], rv.inputs['Value']); rv.inputs['To Min'].default_value = 0.36; rv.inputs['To Max'].default_value = 0.58
    for l in list(P.inputs['Roughness'].links): L.remove(l)
    L.new(rv.outputs['Result'], P.inputs['Roughness'])
    P.inputs['Specular IOR Level'].default_value = 0.45
    P.inputs['Subsurface Weight'].default_value = 0.28
    P.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.2); P.inputs['Subsurface Scale'].default_value = 0.008

def apply():
    fix_hair(); fix_moustache()
