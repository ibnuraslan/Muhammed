# Bald-eagle recolour of the CC0 golden eagle scan: white head/neck (R of attribute M), yellow beak (G of M).
import bpy
def bald_material(mat):
    nt=mat.node_tree; N=nt.nodes; L=nt.links
    bsdf=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    tex=next(n for n in N if n.type=='TEX_IMAGE')
    if 'baldmix' in N: return
    at=N.new('ShaderNodeAttribute'); at.attribute_name='M'; at.attribute_type='GEOMETRY'
    sep=N.new('ShaderNodeSeparateColor'); L.new(at.outputs['Color'],sep.inputs[0])
    lum=N.new('ShaderNodeRGBToBW'); L.new(tex.outputs['Color'],lum.inputs[0])
    # white feathers keep texture detail: white*(0.55+0.6*lum)
    mw=N.new('ShaderNodeMath'); mw.operation='MULTIPLY_ADD'; L.new(lum.outputs[0],mw.inputs[0]); mw.inputs[1].default_value=0.75; mw.inputs[2].default_value=0.45
    wc=N.new('ShaderNodeMix'); wc.data_type='RGBA'; wc.blend_type='MULTIPLY'; wc.inputs['Factor'].default_value=1
    wc.inputs[6].default_value=(0.93,0.92,0.88,1); L.new(mw.outputs[0],wc.inputs[7])
    # keep the dark eye: factor = R * step(lum>0.07)
    gt=N.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=0.06; L.new(lum.outputs[0],gt.inputs[0])
    dk=N.new('ShaderNodeMath'); dk.operation='SUBTRACT'; dk.inputs[0].default_value=1; L.new(gt.outputs[0],dk.inputs[1])
    bd=N.new('ShaderNodeMath'); bd.operation='MULTIPLY'; L.new(sep.outputs[2],bd.inputs[0]); L.new(dk.outputs[0],bd.inputs[1])
    kp=N.new('ShaderNodeMath'); kp.operation='SUBTRACT'; kp.inputs[0].default_value=1; L.new(bd.outputs[0],kp.inputs[1])
    f1=N.new('ShaderNodeMath'); f1.operation='MULTIPLY'; L.new(sep.outputs[0],f1.inputs[0]); L.new(kp.outputs[0],f1.inputs[1])
    # glossy eyes (catchlight): roughness low where dark+eye zone
    ey=N.new('ShaderNodeMapRange'); L.new(bd.outputs[0],ey.inputs[0]); ey.inputs[3].default_value=0.0; ey.inputs[4].default_value=1.0
    m1=N.new('ShaderNodeMix'); m1.data_type='RGBA'; m1.name='baldmix'; L.new(f1.outputs[0],m1.inputs['Factor'])
    # body darker richer brown
    br=N.new('ShaderNodeHueSaturation'); br.inputs['Saturation'].default_value=1.4; br.inputs['Value'].default_value=0.34; L.new(tex.outputs['Color'],br.inputs['Color'])
    hb=N.new('ShaderNodeMix'); hb.data_type='RGBA'; hb.blend_type='MULTIPLY'; hb.inputs['Factor'].default_value=0.85; L.new(br.outputs[0],hb.inputs[6]); hb.inputs[7].default_value=(0.40,0.22,0.11,1)
    # body: chocolate brown modulated by the scan's feather luminance (consistent under any light)
    bb=N.new('ShaderNodeMath'); bb.operation='MULTIPLY_ADD'; L.new(lum.outputs[0],bb.inputs[0]); bb.inputs[1].default_value=1.2; bb.inputs[2].default_value=0.4
    bc=N.new('ShaderNodeMix'); bc.data_type='RGBA'; bc.blend_type='MULTIPLY'; bc.inputs['Factor'].default_value=1
    bc.inputs[6].default_value=(0.085,0.042,0.018,1); L.new(bb.outputs[0],bc.inputs[7])
    L.new(bc.outputs[2],m1.inputs[6]); L.new(wc.outputs[2],m1.inputs[7])
    yc=N.new('ShaderNodeMix'); yc.data_type='RGBA'; yc.blend_type='MULTIPLY'; yc.inputs['Factor'].default_value=1
    yc.inputs[6].default_value=(1.0,0.68,0.08,1); L.new(mw.outputs[0],yc.inputs[7])
    m2=N.new('ShaderNodeMix'); m2.data_type='RGBA'; L.new(sep.outputs[1],m2.inputs['Factor']); L.new(m1.outputs[2],m2.inputs[6]); L.new(yc.outputs[2],m2.inputs[7])
    L.new(m2.outputs[2],bsdf.inputs['Base Color'])
    # beak glossier
    rg=N.new('ShaderNodeMapRange'); L.new(sep.outputs[1],rg.inputs[0]); rg.inputs[3].default_value=0.6; rg.inputs[4].default_value=0.28
    rmin=N.new('ShaderNodeMix'); rmin.data_type='FLOAT'; L.new(bd.outputs[0],rmin.inputs['Factor']); L.new(rg.outputs[0],rmin.inputs[2]); rmin.inputs[3].default_value=0.05
    L.new(rmin.outputs[0],bsdf.inputs['Roughness'])
    bsdf.inputs['Specular IOR Level'].default_value=0.5
