"""v202: the moustache tip caught the apartment lamp as a hard yellow highlight (f2209-2241, 'then he found').
A keyed roughness floor on Main_Hair (moustache, brows, hair) for that shot only; 0 = unchanged elsewhere."""
import bpy
def hair_matte(ranges=((2196, 2254, 0.8),)):
    m = bpy.data.materials.get('Main_Hair')
    if not m or not m.use_nodes: print('HAIR_MATTE skipped'); return
    nt = m.node_tree; bs = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]; inp = bs.inputs['Roughness']
    mx = nt.nodes.get('RoughFloor')
    if mx is None:
        mx = nt.nodes.new('ShaderNodeMath'); mx.name = 'RoughFloor'; mx.operation = 'MAXIMUM'
        if inp.is_linked: nt.links.new(inp.links[0].from_socket, mx.inputs[0])
        else: mx.inputs[0].default_value = inp.default_value
        nt.links.new(mx.outputs[0], inp)
    s = mx.inputs[1]
    for a, b, v in ranges:
        for f, val in ((a - 1, 0.0), (a, v), (b, v), (b + 1, 0.0)):
            s.default_value = val; s.keyframe_insert('default_value', frame=f)
    s.default_value = 0.0
    for fc in nt.animation_data.action.fcurves if hasattr(nt.animation_data.action, 'fcurves') else []:
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    print('HAIR_MATTE', ranges)
