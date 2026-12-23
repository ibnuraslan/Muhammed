"""MAIN as the mime (C31 MimePolice v201): texture/shader wardrobe only, no new garment meshes except the beret.
- white greasepaint face + neck (dark moustache/brow pixels kept), black mime marks above/below the eyes, red lip line
- white gloves (hand + finger weights)
- black/white Breton stripes on the tee, continued down the forearms as 'long sleeves' (rings along the arm axis)
- black trousers, black shoes
All masks are baked into point attributes from the REST pose, so they follow the armature deformation."""
import bpy, math
from mathutils import Vector

P_ = 'mixamorig:'

def _dominant(o, bone_names):
    """per vertex: name of the heaviest vertex group among bone_names (or None)."""
    gi = {g.index: g.name for g in o.vertex_groups if g.name in bone_names}
    out = []
    for v in o.data.vertices:
        best, bw = None, 0.0
        for g in v.groups:
            if g.group in gi and g.weight > bw: best, bw = gi[g.group], g.weight
        out.append(best)
    return out

def _attr(o, name, vals):
    a = o.data.attributes.get(name) or o.data.attributes.new(name, 'FLOAT', 'POINT')
    a.data.foreach_set('value', vals)

def _stripe_coord(o, rig):
    """torso: rest z ; arms: distance along the upper-arm -> hand axis (rings around the arm)."""
    names = [b.name for b in rig.data.bones]
    arm_b = {s: [P_ + s + n for n in ('Arm', 'ArmTwist', 'ArmSwing', 'ForeArm', 'ForeArmTwist')] for s in ('Left', 'Right')}
    dom = _dominant(o, set(names))
    mw = rig.matrix_world.inverted() @ o.matrix_world
    ax = {}
    for s in ('Left', 'Right'):
        a = rig.data.bones[P_ + s + 'Arm'].head_local; b = rig.data.bones[P_ + s + 'Hand'].head_local
        ax[s] = (a, (b - a).normalized())
    vals = []; arm_flag = []
    for v, d in zip(o.data.vertices, dom):
        p = mw @ v.co
        side = 'Left' if d in arm_b['Left'] else ('Right' if d in arm_b['Right'] else None)
        if side:
            a, u = ax[side]; vals.append(1.30 - (p - a).dot(u)); arm_flag.append(1.0)   # continuous-ish with the torso near the shoulder
        else:
            vals.append(p.z); arm_flag.append(0.0)
    _attr(o, 'stripe_t', vals); _attr(o, 'arm_flag', arm_flag)
    return dom

def _stripes_node(N, L, period=0.044):
    at = N.new('ShaderNodeAttribute'); at.attribute_name = 'stripe_t'
    m = N.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; m.inputs[1].default_value = 1.0 / period; L.new(at.outputs['Fac'], m.inputs[0])
    fr = N.new('ShaderNodeMath'); fr.operation = 'FRACT'; L.new(m.outputs[0], fr.inputs[0])
    # soft-edged band (anti-aliased): 0 = black stripe, 1 = white
    sm = N.new('ShaderNodeMapRange'); sm.interpolation_type = 'SMOOTHSTEP'; L.new(fr.outputs[0], sm.inputs['Value'])
    sm.inputs['From Min'].default_value = 0.46; sm.inputs['From Max'].default_value = 0.54
    return sm.outputs['Result']

def _mix(N, L, fac, a, b):
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    if isinstance(fac, float): mx.inputs['Factor'].default_value = fac
    else: L.new(fac, mx.inputs['Factor'])
    for sock, val in ((6, a), (7, b)):
        if isinstance(val, tuple): mx.inputs[sock].default_value = val
        else: L.new(val, mx.inputs[sock])
    return mx.outputs[2]

def _lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple([x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1.0])

WHITE = _lin('#F3F0EA'); BLACK = _lin('#141418'); GLOVE = _lin('#F7F7F4'); LIP = _lin('#B3202A')

def apply(rig, prefix='Main_'):
    body = bpy.data.objects[prefix + 'Body']; shirt = bpy.data.objects[prefix + 'Shirt']
    trou = bpy.data.objects[prefix + 'Trousers']; foot = bpy.data.objects[prefix + 'Footwear']
    names = set(b.name for b in rig.data.bones)
    # ---------------- body masks
    dom = _stripe_coord(body, rig)
    mw = rig.matrix_world.inverted() @ body.matrix_world
    eyes = []
    for s in ('L', 'R'):
        e = bpy.data.objects[prefix + 'Eye_' + s]
        pts = [rig.matrix_world.inverted() @ e.matrix_world @ v.co for v in e.data.vertices]
        c = sum(pts, Vector()) / len(pts); eyes.append(c)
    face, glove, mark, lip = [], [], [], []
    hand_b = {n for n in names if 'Hand' in n}
    mouth_z = min(e.z for e in eyes) - 0.075
    for v, d in zip(body.data.vertices, dom):
        p = mw @ v.co
        # face paint: everything above the neck band
        t = (p.z - 1.455) / 0.035; face.append(max(0.0, min(1.0, t)))
        glove.append(1.0 if d in hand_b else 0.0)
        mk = 0.0
        for c in eyes:
            if p.x > c.x - 0.04:   # front of the face only (rig faces +X)
                dy = abs(p.y - c.y); dz = p.z - c.z
                # thin vertical tear-drop marks: above (brow) and below the eye
                if dy < 0.0045 and (0.018 < dz < 0.040 or -0.042 < dz < -0.017): mk = 1.0
        mark.append(mk)
        lp = 0.0
        if p.x > eyes[0].x - 0.02 and abs(p.y - (eyes[0].y + eyes[1].y) / 2) < 0.024 and abs(p.z - mouth_z) < 0.006: lp = 1.0
        lip.append(lp)
    _attr(body, 'facepaint', face); _attr(body, 'glove', glove); _attr(body, 'mimemark', mark); _attr(body, 'lipline', lip)
    print('MIME masks: face', sum(1 for x in face if x > 0.5), 'glove', int(sum(glove)), 'marks', int(sum(mark)), 'lip', int(sum(lip)))

    m = bpy.data.materials[prefix + 'Skin']; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    src = P.inputs['Base Color'].links[0].from_socket
    lum = N.new('ShaderNodeRGBToBW'); L.new(N['TEX_color'].outputs['Color'], lum.inputs[0])
    keep = N.new('ShaderNodeMapRange'); L.new(lum.outputs[0], keep.inputs['Value'])      # dark hair pixels stay dark
    keep.inputs['From Min'].default_value = 0.09; keep.inputs['From Max'].default_value = 0.17
    a_face = N.new('ShaderNodeAttribute'); a_face.attribute_name = 'facepaint'
    f1 = N.new('ShaderNodeMath'); f1.operation = 'MULTIPLY'; L.new(a_face.outputs['Fac'], f1.inputs[0]); L.new(keep.outputs['Result'], f1.inputs[1])
    # greasepaint keeps a little of the skin shading (pores) : white x (0.86 + 0.14*lum)
    tint = N.new('ShaderNodeMapRange'); L.new(lum.outputs[0], tint.inputs['Value']); tint.inputs['To Min'].default_value = 0.88; tint.inputs['To Max'].default_value = 1.02
    wcol = N.new('ShaderNodeMix'); wcol.data_type = 'RGBA'; wcol.blend_type = 'MULTIPLY'; wcol.inputs['Factor'].default_value = 1.0
    wcol.inputs[6].default_value = WHITE; L.new(tint.outputs['Result'], wcol.inputs[7])
    c1 = _mix(N, L, f1.outputs[0], src, wcol.outputs[2])
    a_mk = N.new('ShaderNodeAttribute'); a_mk.attribute_name = 'mimemark'
    c2 = _mix(N, L, a_mk.outputs['Fac'], c1, BLACK)
    a_lp = N.new('ShaderNodeAttribute'); a_lp.attribute_name = 'lipline'
    c3 = _mix(N, L, a_lp.outputs['Fac'], c2, LIP)
    # sleeves on the forearms (stripes) and gloves
    a_arm = N.new('ShaderNodeAttribute'); a_arm.attribute_name = 'arm_flag'
    st = _stripes_node(N, L)
    scol = _mix(N, L, st, BLACK, WHITE)
    c4 = _mix(N, L, a_arm.outputs['Fac'], c3, scol)
    a_gl = N.new('ShaderNodeAttribute'); a_gl.attribute_name = 'glove'
    c5 = _mix(N, L, a_gl.outputs['Fac'], c4, GLOVE)
    L.new(c5, P.inputs['Base Color'])
    # greasepaint/glove/cloth are matte: roughness up, SSS down where painted
    rmix = N.new('ShaderNodeMath'); rmix.operation = 'MAXIMUM'
    rsrc = P.inputs['Roughness'].links[0].from_socket if P.inputs['Roughness'].links else None
    if rsrc: L.new(rsrc, rmix.inputs[0])
    else: rmix.inputs[0].default_value = P.inputs['Roughness'].default_value
    mx = N.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; L.new(a_gl.outputs['Fac'], mx.inputs[0]); L.new(a_arm.outputs['Fac'], mx.inputs[1])
    mr = N.new('ShaderNodeMath'); mr.operation = 'MULTIPLY'; mr.inputs[1].default_value = 0.62; L.new(mx.outputs[0], mr.inputs[0])
    L.new(mr.outputs[0], rmix.inputs[1]); L.new(rmix.outputs[0], P.inputs['Roughness'])
    # ---------------- shirt: Breton stripes (folds kept through the texture luminance)
    _stripe_coord(shirt, rig)
    m = bpy.data.materials[prefix + 'Shirt']; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    lum = N.new('ShaderNodeRGBToBW'); L.new(N['TEX_color'].outputs['Color'], lum.inputs[0])
    fold = N.new('ShaderNodeMapRange'); L.new(lum.outputs[0], fold.inputs['Value'])
    fold.inputs['From Min'].default_value = 0.15; fold.inputs['From Max'].default_value = 0.75
    fold.inputs['To Min'].default_value = 0.70; fold.inputs['To Max'].default_value = 1.05
    st = _stripes_node(N, L)
    scol = _mix(N, L, st, _lin('#16161C'), _lin('#F4F2EC'))
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    L.new(scol, mul.inputs[6]); L.new(fold.outputs['Result'], mul.inputs[7])
    L.new(mul.outputs[2], P.inputs['Base Color'])
    # ---------------- trousers + shoes black (texture shading kept)
    for ob, val, hue_sat in ((trou, 0.16, 0.0), (foot, 0.12, 0.0)):
        m = bpy.data.materials[ob.active_material.name]; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
        hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = hue_sat; hs.inputs['Value'].default_value = val
        L.new(N['TEX_color'].outputs['Color'], hs.inputs['Color']); L.new(hs.outputs['Color'], P.inputs['Base Color'])
    return body
