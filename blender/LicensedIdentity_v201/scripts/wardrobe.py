"""Wardrobe for LicensedIdentity v201.
LEAD = the Grafter as-is: mustard tee #C9961E, off-white chinos, grey slides (hair/skin fix from C32 hairfix.py).
DOUBLE = the same rig duplicated with its own materials: charcoal suit (jacket painted on the tee mesh with lapels,
white shirt V and slim black tie; charcoal sleeves + white cuffs on the arm skin), charcoal trousers, black shoes,
slicked glossy hair. Masks use a 'restpos' attribute (rest-pose positions copied before deformation)."""
import bpy
from hlib import srgb

def add_restpos(ob):
    me = ob.data
    if 'restpos' in me.attributes: return
    a = me.attributes.new('restpos', 'FLOAT_VECTOR', 'POINT')
    a.data.foreach_set('vector', [c for v in me.vertices for c in v.co])

def _shirtswap(m, hexc, orig=0.0):
    for n in m.node_tree.nodes:
        if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap'):
            n.inputs['Use Original'].default_value = orig
            n.inputs['Shirt Colour'].default_value = (*srgb(hexc), 1)

def _tint(m, hexc, fac=1.0, value=None, rough=None):
    """Multiply the base colour texture by a colour (keeps folds); optional value lift and roughness override."""
    N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    src = P.inputs['Base Color'].links[0].from_socket
    bw = N.new('ShaderNodeRGBToBW'); L.new(src, bw.inputs[0])
    # folds = texture luminance normalised around 1
    mr = N.new('ShaderNodeMapRange'); L.new(bw.outputs[0], mr.inputs['Value'])
    mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.55
    mr.inputs['To Min'].default_value = 0.80; mr.inputs['To Max'].default_value = 1.08
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    mx.inputs[6].default_value = (*srgb(hexc), 1); L.new(mr.outputs['Result'], mx.inputs[7])
    L.new(mx.outputs[2], P.inputs['Base Color'])
    if rough is not None:
        for l in list(P.inputs['Roughness'].links): L.remove(l)
        P.inputs['Roughness'].default_value = rough
    for l in list(P.inputs['Metallic'].links): L.remove(l)
    P.inputs['Metallic'].default_value = 0.0
    return mx

def teeth(prefix='Main_'):
    for n in ('TeethUpper_mat', 'TeethLower_mat'):
        m = bpy.data.materials.get(prefix + n)
        if m:
            P = m.node_tree.nodes['Principled BSDF']; P.inputs['Base Color'].default_value = (*srgb('#C9BFAE'), 1); P.inputs['Roughness'].default_value = 0.35

def lead(prefix='Main_'):
    teeth(prefix)
    _shirtswap(bpy.data.materials[prefix + 'Shirt'], '#C9961E')
    _tint(bpy.data.materials[prefix + 'Trousers'], '#E9E2D2', rough=0.8)        # off-white chinos

def _attr(N, name, kind='GEOMETRY'):
    a = N.new('ShaderNodeAttribute'); a.attribute_name = name; return a

def _suit_jacket(m):
    """Jacket on the tee mesh: wool charcoal, V opening with white shirt + tie, lapel band."""
    N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    for l in list(P.inputs['Base Color'].links): L.remove(l)
    for l in list(P.inputs['Metallic'].links): L.remove(l)
    P.inputs['Metallic'].default_value = 0.0
    rp = _attr(N, 'restpos'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(rp.outputs['Vector'], sx.inputs[0])
    # half-width of the V opening: 0 at z=1.17 -> 0.085 at z=1.48
    def node_math(op, a, b=None, clamp=False):
        n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    w = node_math('MULTIPLY', node_math('SUBTRACT', sx.outputs['Z'], 1.17), 0.085 / 0.31)
    ay = node_math('ABSOLUTE', node_math('SUBTRACT', sx.outputs['Y'], 0.0))
    front = node_math('GREATER_THAN', sx.outputs['X'], 0.045)
    inV = node_math('MULTIPLY', node_math('LESS_THAN', ay, w), front)
    lapel = node_math('MULTIPLY', node_math('MULTIPLY', node_math('LESS_THAN', ay, node_math('ADD', w, 0.028)), front),
                      node_math('SUBTRACT', 1.0, inV))
    lapel = node_math('MULTIPLY', lapel, node_math('GREATER_THAN', sx.outputs['Z'], 1.13))
    tiew = node_math('ADD', 0.011, node_math('MULTIPLY', node_math('SUBTRACT', 1.47, sx.outputs['Z']), 0.02))
    tie = node_math('MULTIPLY', inV, node_math('LESS_THAN', ay, tiew))
    # wool weave noise
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900; nz.inputs['Detail'].default_value = 2
    L.new(rp.outputs['Vector'], nz.inputs['Vector'])
    wool = N.new('ShaderNodeMix'); wool.data_type = 'RGBA'; L.new(nz.outputs['Fac'], wool.inputs['Factor'])
    wool.inputs[6].default_value = (*srgb('#2A2C31'), 1); wool.inputs[7].default_value = (*srgb('#3A3D44'), 1)
    # fold shading from the original texture luminance
    src = N['TEX_color'].outputs['Color']; bw = N.new('ShaderNodeRGBToBW'); L.new(src, bw.inputs[0])
    fr = N.new('ShaderNodeMapRange'); L.new(bw.outputs[0], fr.inputs['Value']); fr.inputs['From Max'].default_value = 0.6
    fr.inputs['To Min'].default_value = 0.6; fr.inputs['To Max'].default_value = 1.2
    fold = N.new('ShaderNodeMix'); fold.data_type = 'RGBA'; fold.blend_type = 'MULTIPLY'; fold.inputs['Factor'].default_value = 1.0
    L.new(wool.outputs[2], fold.inputs[6]); L.new(fr.outputs['Result'], fold.inputs[7])
    c1 = N.new('ShaderNodeMix'); c1.data_type = 'RGBA'; L.new(lapel, c1.inputs['Factor'])
    L.new(fold.outputs[2], c1.inputs[6]); c1.inputs[7].default_value = (*srgb('#1E2024'), 1)
    c2 = N.new('ShaderNodeMix'); c2.data_type = 'RGBA'; L.new(inV, c2.inputs['Factor'])
    L.new(c1.outputs[2], c2.inputs[6]); c2.inputs[7].default_value = (*srgb('#ECEEF0'), 1)
    c3 = N.new('ShaderNodeMix'); c3.data_type = 'RGBA'; L.new(tie, c3.inputs['Factor'])
    L.new(c2.outputs[2], c3.inputs[6]); c3.inputs[7].default_value = (*srgb('#101114'), 1)
    L.new(c3.outputs[2], P.inputs['Base Color'])
    for l in list(P.inputs['Roughness'].links): L.remove(l)
    rr = N.new('ShaderNodeMix'); rr.data_type = 'FLOAT'; L.new(lapel, rr.inputs['Factor']); rr.inputs[2].default_value = 0.72; rr.inputs[3].default_value = 0.38
    L.new(rr.outputs[0], P.inputs['Roughness'])
    P.inputs['Sheen Weight'].default_value = 0.3

def _suit_sleeves(m):
    """Arm skin (part 4/5) -> charcoal sleeve with a white cuff band at the wrist; hands/face untouched."""
    N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    pa = _attr(N, 'part')
    def cmp(v):
        n = N.new('ShaderNodeMath'); n.operation = 'COMPARE'; n.inputs[1].default_value = v; n.inputs[2].default_value = 0.1
        L.new(pa.outputs['Fac'], n.inputs[0]); return n.outputs[0]
    a = N.new('ShaderNodeMath'); a.operation = 'ADD'; a.use_clamp = True; L.new(cmp(4), a.inputs[0]); L.new(cmp(5), a.inputs[1])
    rp = _attr(N, 'restpos'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(rp.outputs['Vector'], sx.inputs[0])
    cuff = N.new('ShaderNodeMath'); cuff.operation = 'LESS_THAN'; cuff.inputs[1].default_value = 0.945; L.new(sx.outputs['Z'], cuff.inputs[0])
    src = P.inputs['Base Color'].links[0].from_socket
    sl = N.new('ShaderNodeMix'); sl.data_type = 'RGBA'; L.new(cuff.outputs[0], sl.inputs['Factor'])
    sl.inputs[6].default_value = (*srgb('#30333A'), 1); sl.inputs[7].default_value = (*srgb('#E8EAEC'), 1)
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(a.outputs[0], mx.inputs['Factor'])
    L.new(src, mx.inputs[6]); L.new(sl.outputs[2], mx.inputs[7]); L.new(mx.outputs[2], P.inputs['Base Color'])
    # no SSS / skin roughness on the cloth
    rsrc = P.inputs['Roughness'].links[0].from_socket if P.inputs['Roughness'].links else None
    rm = N.new('ShaderNodeMix'); rm.data_type = 'FLOAT'; L.new(a.outputs[0], rm.inputs['Factor']); rm.inputs[3].default_value = 0.75
    if rsrc: L.new(rsrc, rm.inputs[2])
    else: rm.inputs[2].default_value = P.inputs['Roughness'].default_value
    L.new(rm.outputs[0], P.inputs['Roughness'])
    sss = N.new('ShaderNodeMath'); sss.operation = 'MULTIPLY'; sss.inputs[0].default_value = P.inputs['Subsurface Weight'].default_value
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L.new(a.outputs[0], inv.inputs[1])
    L.new(inv.outputs[0], sss.inputs[1]); L.new(sss.outputs[0], P.inputs['Subsurface Weight'])

def make_double(coll_main, name='Dbl'):
    """Duplicate the LEAD's objects (incl. rig) into a new collection with copies of every material, then dress it."""
    c = bpy.data.collections.new(name)
    mp = {}
    for o in coll_main.objects:
        n = o.copy()
        if o.data: n.data = o.data.copy()
        n.name = name + '_' + o.name.split('_', 1)[-1]
        c.objects.link(n); mp[o] = n
    for o, n in mp.items():
        if o.parent in mp: n.parent = mp[o.parent]
        for md in n.modifiers:
            if md.type == 'ARMATURE' and md.object in mp: md.object = mp[md.object]
        for cn in getattr(n, 'constraints', []):
            if hasattr(cn, 'target') and cn.target in mp: cn.target = mp[cn.target]
        if n.type == 'ARMATURE':
            for pb in n.pose.bones:
                for cn in pb.constraints:
                    if hasattr(cn, 'target') and cn.target in mp: cn.target = mp[cn.target]
        if n.type == 'MESH':
            for s in n.material_slots:
                if s.material:
                    m2 = s.material.copy(); m2.name = name + '_' + s.material.name.split('_', 1)[-1]; s.material = m2
    rig = next(n for n in mp.values() if n.type == 'ARMATURE')
    M = {s.material.name: s.material for n in mp.values() if n.type == 'MESH' for s in n.material_slots if s.material}
    _suit_jacket(M[name + '_Shirt']); _suit_sleeves(M[name + '_Skin'])
    _tint(M[name + '_Trousers'], '#2E3036', rough=0.7)
    _tint(M[name + '_Footwear'], '#141416', rough=0.25)
    h = M[name + '_Hair'].node_tree.nodes['Principled BSDF']
    h.inputs['Coat Weight'].default_value = 0.55; h.inputs['Coat Roughness'].default_value = 0.18
    hs = M[name + '_Hair'].node_tree.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value = 0.6
    L = M[name + '_Hair'].node_tree.links; src = h.inputs['Base Color'].links[0].from_socket
    L.new(src, hs.inputs['Color']); L.new(hs.outputs['Color'], h.inputs['Base Color'])
    return c, rig, mp
