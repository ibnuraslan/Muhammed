# usage: blender -b --factory-startup IN.blend --python grade.py -- 1.25 6 OUT.blend 1.07   (saturation, contrast, out, value)
# Post grade (STYLE_BIBLE §3): saturation x S and an S-curve contrast, applied in the compositor before the AgX view transform.
import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:]; S = float(a[0]); C = float(a[1]); out = a[2] if len(a) > 2 else None
sc = bpy.context.scene
ng = bpy.data.node_groups.new('SUR_Grade', 'CompositorNodeTree')
N, L = ng.nodes, ng.links
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
rl = N.new('CompositorNodeRLayers')
hs = N.new('CompositorNodeHueSat')
print([i.name for i in hs.inputs])
hs.inputs['Saturation'].default_value = S; hs.inputs['Value'].default_value = float(a[3]) if len(a) > 3 else 1.0
bc = N.new('CompositorNodeBrightContrast'); print([i.name for i in bc.inputs])
bc.inputs['Contrast'].default_value = C
go = N.new('NodeGroupOutput')
L.new(rl.outputs['Image'], hs.inputs['Image']); L.new(hs.outputs['Image'], bc.inputs['Image']); L.new(bc.outputs['Image'], go.inputs[0])
sc.compositing_node_group = ng; sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
print('GRADE', S, C)
if out: bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
