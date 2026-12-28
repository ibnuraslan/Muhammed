"""MASTER CHECKLIST: MAIN's hair must read dark (near-black). Darken + desaturate the Main_Hair base colour after the strand mix.
Called from f_setup (and usable on a saved build: blender -b in.blend --python darkhair.py -- out.blend)."""
import bpy, sys
def apply():
    m = bpy.data.materials['Main_Hair']; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    if 'DarkHair' in N: return
    src = P.inputs['Base Color'].links[0].from_socket
    hs = N.new('ShaderNodeHueSaturation'); hs.name = 'DarkHair'; hs.inputs['Saturation'].default_value = 0.55; hs.inputs['Value'].default_value = 0.42
    L.new(src, hs.inputs['Color']); L.new(hs.outputs['Color'], P.inputs['Base Color'])
    P.inputs['Sheen Weight'].default_value = 0.06
if __name__ == '__main__' and '--' in sys.argv:
    apply(); bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--') + 1])
