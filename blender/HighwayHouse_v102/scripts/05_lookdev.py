"""Look tweaks: grass tone, night emissives on vehicle lamps (driven by the world NIGHT value), soil tone.
blender -b in.blend --python 05_lookdev.py -- OUT.blend"""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
g = bpy.data.materials.get('MAT_grass')
if g:
    nt = g.node_tree; N = nt.nodes; L = nt.links
    for n in N:
        if n.bl_idname == 'ShaderNodeHueSaturation':
            n.inputs['Value'].default_value = 0.82; n.inputs['Saturation'].default_value = 1.0
    p = N['Principled BSDF']; src = p.inputs['Base Color'].links[0].from_socket
    # large-scale meadow variation (patches 15-40 m) so far ground reads as real terrain, not flat green
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.035; nz.inputs['Detail'].default_value = 3
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    rp = N.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements
    e[0].position = 0.25; e[0].color = (*srgb('A6B86A'), 1); e[1].position = 0.75; e[1].color = (*srgb('4F8A3C'), 1)
    L.new(nz.outputs['Fac'], rp.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 0.85
    L.new(src, mx.inputs[6]); L.new(rp.outputs[0], mx.inputs[7])
    lum0 = N.new('ShaderNodeHueSaturation'); lum0.inputs['Value'].default_value = 0.92; lum0.inputs['Saturation'].default_value = 0.72
    L.new(mx.outputs[2], lum0.inputs['Color'])
    # mow stripes inside the yard (within ~24 m of the house): alternating 2.5 m light/dark bands
    pos = N.new('ShaderNodeTexCoord'); sxyz = N.new('ShaderNodeSeparateXYZ'); L.new(pos.outputs['Object'], sxyz.inputs[0])
    wv = N.new('ShaderNodeMath'); wv.operation = 'SINE'
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 1.2566
    L.new(sxyz.outputs['X'], mul.inputs[0]); L.new(mul.outputs[0], wv.inputs[0])
    dx = N.new('ShaderNodeMath'); dx.operation = 'MULTIPLY'; L.new(sxyz.outputs['X'], dx.inputs[0]); L.new(sxyz.outputs['X'], dx.inputs[1])
    dyo = N.new('ShaderNodeMath'); dyo.operation = 'SUBTRACT'; L.new(sxyz.outputs['Y'], dyo.inputs[0]); dyo.inputs[1].default_value = 4.0
    dy = N.new('ShaderNodeMath'); dy.operation = 'MULTIPLY'; L.new(dyo.outputs[0], dy.inputs[0]); L.new(dyo.outputs[0], dy.inputs[1])
    r2_ = N.new('ShaderNodeMath'); r2_.operation = 'ADD'; L.new(dx.outputs[0], r2_.inputs[0]); L.new(dy.outputs[0], r2_.inputs[1])
    msk = N.new('ShaderNodeMath'); msk.operation = 'LESS_THAN'; msk.inputs[1].default_value = 22.0 * 22.0; L.new(r2_.outputs[0], msk.inputs[0])
    amp = N.new('ShaderNodeMath'); amp.operation = 'MULTIPLY'; L.new(wv.outputs[0], amp.inputs[0]); L.new(msk.outputs[0], amp.inputs[1])
    amp2 = N.new('ShaderNodeMath'); amp2.operation = 'MULTIPLY_ADD'; L.new(amp.outputs[0], amp2.inputs[0]); amp2.inputs[1].default_value = 0.07; amp2.inputs[2].default_value = 1.0
    lum = N.new('ShaderNodeHueSaturation'); lum.inputs['Saturation'].default_value = 1.0
    L.new(amp2.outputs[0], lum.inputs['Value']); L.new(lum0.outputs[0], lum.inputs['Color'])
    # neutral bounce: indirect rays see a desaturated grass (kills the green cast on walls and skin)
    lp = N.new('ShaderNodeLightPath'); grey = N.new('ShaderNodeHueSaturation'); grey.inputs['Saturation'].default_value = 0.15
    L.new(lum.outputs[0], grey.inputs['Color'])
    sw = N.new('ShaderNodeMix'); sw.data_type = 'RGBA'
    L.new(lp.outputs['Is Camera Ray'], sw.inputs[0]); L.new(grey.outputs[0], sw.inputs[6]); L.new(lum.outputs[0], sw.inputs[7])
    L.new(sw.outputs[2], p.inputs['Base Color'])
def night_driver(sock, scale):
    fc = sock.driver_add('default_value'); d = fc.driver; d.type = 'SCRIPTED'
    v = d.variables.new(); v.name = 'n'; v.type = 'SINGLE_PROP'
    v.targets[0].id_type = 'WORLD'; v.targets[0].id = sc.world
    v.targets[0].data_path = 'node_tree.nodes["NIGHT"].outputs[0].default_value'
    d.expression = 'n*%.2f' % scale
LAMPS = {'Body_Glass_Red': ('FF2A1A', 6), 'Azura_Glass_Red': ('FF2A1A', 6), 'LightR': ('FF2A1A', 6),
         'Body_Glass_Orange': ('FFA020', 3), 'Azura_Glass_Orange': ('FFA020', 3), 'LightO': ('FFA020', 3), 'LightW': ('FFF2D0', 10)}
n = 0
for m in bpy.data.materials:
    base = m.name.split('.')[0]
    if base in LAMPS and m.use_nodes:
        p = m.node_tree.nodes.get('Principled BSDF')
        if not p: continue
        col, s = LAMPS[base]
        p.inputs['Emission Color'].default_value = (*srgb(col), 1)
        night_driver(p.inputs['Emission Strength'], s); n += 1
print('LAMP materials', n)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('LOOKDEV_OK')
