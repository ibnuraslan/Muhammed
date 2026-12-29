"""v203 director audit: MAIN's hair texture is brown; it read light-brown (and his face pale) in the bright apartment.
Hair albedo x0.5 everywhere (near-black, MASTER_CHECKLIST), x0.2 in the apartment, where exposure also drops 0.8 stop."""
import bpy
APT_RANGES = ((1631, 1815), (2091, 2502))
def apt_look(exposure=-0.8, hair_mul=0.06, hair_base=0.5, spec_apt=0.15):
    sc = bpy.context.scene; vs = sc.view_settings
    base = vs.exposure
    m = bpy.data.materials.get('Main_Hair'); mul = None
    if m and m.use_nodes:
        nt = m.node_tree; bs = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]; inp = bs.inputs['Base Color']
        mul = nt.nodes.get('HairDarken')
        if mul is None:
            mul = nt.nodes.new('ShaderNodeMix'); mul.name = 'HairDarken'; mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
            mul.inputs['Factor'].default_value = 1.0
            if inp.is_linked: nt.links.new(inp.links[0].from_socket, mul.inputs['A'])
            else: mul.inputs['A'].default_value = inp.default_value
            nt.links.new(mul.outputs['Result'], inp)
    spec = None
    if m and m.use_nodes:
        _bs = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]; spec = _bs.inputs.get('Specular IOR Level'); spec_base = spec.default_value if spec else 0.5
    def key(f, on):
        if spec is not None: spec.default_value = spec_apt if on else spec_base; spec.keyframe_insert('default_value', frame=f)   # the warm lamps' sheen carried the brown
        vs.exposure = base + (exposure if on else 0.0); vs.keyframe_insert('exposure', frame=f)
        if mul:
            v = hair_mul if on else hair_base; mul.inputs['B'].default_value = (v, v, v, 1.0); mul.inputs['B'].keyframe_insert('default_value', frame=f)
    key(1, False)
    for a, b in APT_RANGES:
        key(a - 1, False); key(a, True); key(b, True); key(b + 1, False)
    for idb in [sc] + ([m.node_tree] if mul else []):
        ad = idb.animation_data
        act = ad.action if ad else None
        fcs = []
        try:
            for layer in act.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags: fcs += list(cb.fcurves)
        except AttributeError:
            fcs = list(act.fcurves) if act else []
        for fc in fcs:
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    vs.exposure = base
    print('APT_LOOK', exposure, hair_mul, 'base exposure', base)

def darken_hair(v=0.5):
    """static version for the portrait renders (the UI/ad photos must show MAIN's near-black hair)"""
    m = bpy.data.materials.get('Main_Hair')
    if not m or not m.use_nodes: return
    nt = m.node_tree; bs = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]; inp = bs.inputs['Base Color']
    mul = nt.nodes.new('ShaderNodeMix'); mul.name = 'HairDarken'; mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    if inp.is_linked: nt.links.new(inp.links[0].from_socket, mul.inputs['A'])
    else: mul.inputs['A'].default_value = inp.default_value
    mul.inputs['B'].default_value = (v, v, v, 1.0); nt.links.new(mul.outputs['Result'], inp); print('HAIR_DARKEN', v)
