# scrubify() from SUR-001 v201 film.py (needs srgb)
def scrubify(mname, hexc='#2C5FB3', fac=1.0):
    m = bpy.data.materials.get(mname)
    if not m or not m.use_nodes: return
    N = m.node_tree.nodes; L = m.node_tree.links; Pn = N.get('Principled BSDF')
    if Pn is None: return
    lk = [l for l in L if l.to_node == Pn and l.to_socket.name == 'Base Color']
    if not lk: Pn.inputs['Base Color'].default_value = (*srgb(hexc), 1); return
    src = lk[0].from_socket
    bw = N.new('ShaderNodeRGBToBW'); L.new(src, bw.inputs[0])
    mr = N.new('ShaderNodeMapRange'); L.new(bw.outputs[0], mr.inputs['Value']); mr.inputs['From Min'].default_value = 0.02
    mr.inputs['From Max'].default_value = 0.55; mr.inputs['To Min'].default_value = 0.55; mr.inputs['To Max'].default_value = 1.15
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    mul.inputs[6].default_value = (*srgb(hexc), 1); L.new(mr.outputs['Result'], mul.inputs[7])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['Factor'].default_value = fac
    L.new(src, mx.inputs[6]); L.new(mul.outputs[2], mx.inputs[7]); L.new(mx.outputs[2], Pn.inputs['Base Color'])
