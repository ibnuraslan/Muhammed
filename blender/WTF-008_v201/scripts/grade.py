"""Style-gate grade in the compositor (so the RenderStreet render matches the preview): saturation x1.45, contrast +, gamma 0.97.
blender -b IN.blend --python grade.py -- OUT.blend"""
import bpy, sys, os
OUT = os.path.abspath(sys.argv[sys.argv.index('--') + 1])
sc = bpy.context.scene
ng = bpy.data.node_groups.new('WTF008_Grade', 'CompositorNodeTree')
N = ng.nodes; L = ng.links
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
rl = N.new('CompositorNodeRLayers')
hs = N.new('CompositorNodeHueSat')
def setin(node, names, v):
    for nm in names:
        if nm in node.inputs: node.inputs[nm].default_value = v; return
setin(hs, ('Saturation',), 1.45)
bc = N.new('CompositorNodeBrightContrast'); setin(bc, ('Contrast',), 12.0)
gm = N.new('ShaderNodeGamma'); setin(gm, ('Gamma',), 0.97)
out = N.new('NodeGroupOutput')
L.new(rl.outputs['Image'], hs.inputs['Image']); L.new(hs.outputs['Image'], bc.inputs['Image'])
L.new(bc.outputs['Image'], gm.inputs['Color']); L.new(gm.outputs['Color'], out.inputs[0])
sc.compositing_node_group = ng
sc.render.use_compositing = True
sc.render.compositor_device = 'CPU'; sc.render.compositor_precision = 'AUTO'
print('INPUTS', [i.name for i in hs.inputs], [i.name for i in bc.inputs])
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('GRADED', OUT, round(os.path.getsize(OUT) / 1e6, 1))
