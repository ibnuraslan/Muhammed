"""Director rule (Dec 24): aqua, cloudless sky. Replace the world HDRI with a soft aqua gradient (no clouds), keeping a similar
ambient level.  blender -b film.blend --python aqua_sky.py -- OUT.blend"""
import bpy, sys
OUT = sys.argv[sys.argv.index('--') + 1]
def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)
w = bpy.context.scene.world; N = w.node_tree.nodes; L = w.node_tree.links
for n in list(N):
    if n.type not in ('OUTPUT_WORLD',): N.remove(n)
out = next(n for n in N if n.type == 'OUTPUT_WORLD')
tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sx.inputs[0])
nz = N.new('ShaderNodeVectorMath'); nz.operation = 'NORMALIZE'; L.new(tc.outputs['Generated'], nz.inputs[0])
# Generated on the world = direction; use Z of the normalized view direction
sx2 = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sx2.inputs[0])
mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.45; mr.inputs['From Max'].default_value = 0.95
L.new(sx2.outputs['Z'], mr.inputs['Value'])
cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*srgb('#86DDE6'), 1); cr.color_ramp.elements[1].color = (*srgb('#36C2D4'), 1)
L.new(mr.outputs['Result'], cr.inputs[0])
bg = N.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = 1.0; L.new(cr.outputs[0], bg.inputs['Color'])
L.new(bg.outputs[0], out.inputs['Surface'])
for im in [i for i in bpy.data.images if 'canary_wharf' in i.name]: bpy.data.images.remove(im)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print('AQUA_SKY_DONE')
