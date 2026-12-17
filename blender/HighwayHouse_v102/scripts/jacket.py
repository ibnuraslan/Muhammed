"""Suit jacket for the salesperson (developer role), painted through vertex masks (no extra geometry):
 - <P>_Shirt: navy jacket everywhere except a front V where the original dark-red tee shows (+ a thin lapel edge)
 - <P>_Body: navy long sleeves from the shoulder to the wrist (hands, neck and face untouched)
Called from 07_chars.py:  make_jacket(prefix)"""
import bpy, math
from mathutils import Vector

NAVY = (0.028, 0.05, 0.13, 1)
LAPEL = (0.02, 0.035, 0.09, 1)

def _dominant(obj):
    names = {g.index: g.name for g in obj.vertex_groups}
    out = []
    for v in obj.data.vertices:
        best, bw = '', 0.0
        for g in v.groups:
            n = names.get(g.group, '')
            if n.startswith('mixamorig:') and g.weight > bw: best, bw = n, g.weight
        out.append(best)
    return out

def _attr(me, name, vals):
    a = me.attributes.get(name) or me.attributes.new(name, 'FLOAT', 'POINT')
    a.data.foreach_set('value', vals)

def _mix_into(mat, attr, color, name):
    nt = mat.node_tree; N = nt.nodes; L = nt.links
    p = next(n for n in N if n.bl_idname == 'ShaderNodeBsdfPrincipled')
    bc = p.inputs['Base Color']
    src = bc.links[0].from_socket if bc.links else None
    at = N.new('ShaderNodeAttribute'); at.attribute_name = attr
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.name = name
    if src is not None: L.new(src, mx.inputs[6])
    else: mx.inputs[6].default_value = bc.default_value[:]
    mx.inputs[7].default_value = color
    L.new(at.outputs['Fac'], mx.inputs[0]); L.new(mx.outputs[2], bc)
    rg = p.inputs['Roughness']
    return mx

def make_jacket(P):
    shirt = bpy.data.objects.get(P + '_Shirt'); body = bpy.data.objects.get(P + '_Body')
    if shirt is None or body is None:
        print('JACKET skip'); return
    # ---- shirt: navy except a front V (rest pose: +X forward)
    me = shirt.data; co = [v.co for v in me.vertices]
    zs = [c.z for c in co]; z0, z1 = min(zs), max(zs); xf = max(c.x for c in co)
    zw, zn = z0 + 0.02 * (z1 - z0), z1 - 0.02 * (z1 - z0)
    vals = []; lap = []
    for c in co:
        front = c.x > 0.0
        zb = zw + 0.30 * (zn - zw)                     # button line: narrowest
        if c.z < zb: half = 0.03 + 0.05 * (zb - c.z) / max(zb - zw, 1e-6)
        else: half = 0.03 + 0.075 * ((c.z - zb) / max(zn - zb, 1e-6)) ** 1.0
        inside = front and zw < c.z < zn and abs(c.y) < half
        edge = front and zw < c.z < zn and half <= abs(c.y) < half + 0.018
        vals.append(0.0 if inside else 1.0); lap.append(1.0 if edge else 0.0)
    _attr(me, 'jacket_mask', vals); _attr(me, 'lapel_mask', lap)
    for m in me.materials:
        if m and m.use_nodes and not m.get('jacket_done'):
            _mix_into(m, 'jacket_mask', NAVY, 'JacketMix'); _mix_into(m, 'lapel_mask', LAPEL, 'LapelMix'); m['jacket_done'] = 1
    # ---- body: long sleeves (arm bones, not hands)
    dom = _dominant(body)
    def arm(n): return ('Left' in n or 'Right' in n) and ('Arm' in n) and 'Hand' not in n
    bv = [1.0 if arm(d) else 0.0 for d in dom]
    # pull the cuff back 2 cm from the wrist: vertices near a hand-dominant vertex stay skin
    _attr(body.data, 'jacket_mask', bv)
    for m in body.data.materials:
        if m and m.use_nodes and not m.get('jacket_done'):
            _mix_into(m, 'jacket_mask', NAVY, 'JacketMix'); m['jacket_done'] = 1
    print('JACKET painted: shirt V verts', vals.count(0.0), 'sleeve verts', int(sum(bv)))
