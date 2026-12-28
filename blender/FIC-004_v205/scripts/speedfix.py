"""Speed pass: emissive screens/LEDs/signs/backdrops are not sampled as lights (they still glow and reflect), big glass panes
become a cheap transparent+glossy mix (no refraction), extras sway keys thinned.  Applied by f_final and to built files."""
import bpy
KEEP_LIGHT = ('FlashDiffuser', 'RingKey', 'LEDBar', 'LEDRing', 'StringBulb', 'CabCeilGlow')
def apply():
    n_e = n_g = 0
    for m in bpy.data.materials:
        if not m.node_tree: continue
        emits = False
        for nd in m.node_tree.nodes:
            if nd.type == 'EMISSION': emits = True
            if nd.type == 'BSDF_PRINCIPLED':
                es = nd.inputs['Emission Strength']
                if es.is_linked or es.default_value > 0: emits = True
        if emits and not m.name.startswith(KEEP_LIGHT):
            m.cycles.emission_sampling = 'NONE'; n_e += 1
        if m.name.startswith(('WindowGlass', 'PartitionGlass', 'ShopGlass', 'AptGlass', 'BankGlass', 'UpperWin')):
            N = m.node_tree.nodes; L = m.node_tree.links
            out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
            tr = N.new('ShaderNodeBsdfTransparent'); gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.02
            fr = N.new('ShaderNodeFresnel'); fr.inputs['IOR'].default_value = 1.45
            mx = N.new('ShaderNodeMixShader'); L.new(fr.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2])
            L.new(mx.outputs[0], out.inputs['Surface']); n_g += 1
    print('SPEEDFIX emissive', n_e, 'glass', n_g)
