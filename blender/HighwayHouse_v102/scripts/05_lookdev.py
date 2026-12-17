"""Look tweaks: grass tone, night emissives on vehicle lamps (driven by the world NIGHT value), soil tone.
blender -b in.blend --python 05_lookdev.py -- OUT.blend"""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
g = bpy.data.materials.get('MAT_grass')
if g:
    for n in g.node_tree.nodes:
        if n.bl_idname == 'ShaderNodeHueSaturation':
            n.inputs['Value'].default_value = 0.78; n.inputs['Saturation'].default_value = 1.05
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
