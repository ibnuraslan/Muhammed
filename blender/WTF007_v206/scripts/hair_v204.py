"""WTF-007 v204: MAIN's hair near-black, no silver sheen (director review round 3). Exec'd on the v203 package:
blender -b WTF007_v203_60fps.blend --python hair_v204.py -- OUT.blend   (also applied in film.py for rebuilds)"""
import bpy, sys
def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)
def fix_main_hair():
    m = bpy.data.materials['Main_Hair']; N = m.node_tree.nodes; L = m.node_tree.links
    p = N['Principled BSDF']; src = p.inputs['Base Color'].links[0].from_socket
    if N.get('HairDark'): return
    bw = N.new('ShaderNodeRGBToBW'); L.new(src, bw.inputs[0])
    rp = N.new('ShaderNodeValToRGB'); rp.name = 'HairDark'; L.new(bw.outputs[0], rp.inputs[0])
    rp.color_ramp.elements[0].color = (*srgb('#120C0A'), 1); rp.color_ramp.elements[1].color = (*srgb('#2E211B'), 1)
    L.new(rp.outputs[0], p.inputs['Base Color'])
    p.inputs['Sheen Weight'].default_value = 0.0
    p.inputs['Specular IOR Level'].default_value = 0.28
    if p.inputs['Roughness'].is_linked:
        mx = N.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; mx.inputs[1].default_value = 0.5
        L.new(p.inputs['Roughness'].links[0].from_socket, mx.inputs[0]); L.new(mx.outputs[0], p.inputs['Roughness'])
if __name__ == '__main__' and '--' in sys.argv:
    fix_main_hair()
    bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--') + 1], compress=True); print('HAIR_V204_SAVED')
