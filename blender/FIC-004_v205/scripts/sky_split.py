"""Aqua sky seen by the camera (and in glossy reflections), neutral daylight for diffuse lighting, so the aqua
does not tint skin, cars and the yellow backpack.  blender -b film.blend --python sky_split.py -- OUT.blend CAM_STRENGTH LIGHT_STRENGTH"""
import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:]; OUT, CS, LS = a[0], float(a[1]), float(a[2])
w = bpy.context.scene.world; N = w.node_tree.nodes; L = w.node_tree.links
out = next(n for n in N if n.type == 'OUTPUT_WORLD')
bg = next(n for n in N if n.type == 'BACKGROUND'); bg.inputs['Strength'].default_value = CS
lit = N.new('ShaderNodeBackground'); lit.inputs['Color'].default_value = (0.86, 0.90, 0.95, 1); lit.inputs['Strength'].default_value = LS
lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'
L.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); L.new(lp.outputs['Is Glossy Ray'], mx.inputs[1])
mix = N.new('ShaderNodeMixShader'); L.new(mx.outputs[0], mix.inputs['Fac'])
L.new(lit.outputs[0], mix.inputs[1]); L.new(bg.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], out.inputs['Surface'])
print('SKY_SPLIT', CS, LS); bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
