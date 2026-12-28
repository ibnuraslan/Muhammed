"""MAIN (Tripo 01a29ec3 rig from C27, hair fix from C32) dressed as a WWII winter ski soldier for C30 PillSkier.
Costume = texture recolours + rigid/shrink overlays only (no cloth sim):
  tee -> olive-mustard wool tunic, arm skin -> tunic sleeves, hands -> knitted wool gloves (keyable, R glove off for the pills),
  feet -> leather boots, slides -> boot soles, knitted cap (hair-shell overlay), wool scarf, rucksack.
Also: leg IK with foot targets that carry the skis, arm IK, finger grips, face beats, blinks, pupil size."""
import bpy, bmesh, math, os
from mathutils import Vector, Euler, Quaternion, Matrix
from lib import *
import hairfix

P = 'mixamorig:'
TUNIC = '#7E6B33'; SLEEVE = '#4F4D3A'; TROUSER = '#4A4C42'; BOOT = '#4A2F1C'; GLOVE = '#3E2E21'; CAP = '#5A5A4A'

def append_main(blend, target_coll):
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == 'Main']
    c = bpy.data.collections['Main']; target_coll.children.link(c)
    rig = bpy.data.objects['Main_Rig']; body = bpy.data.objects['Main_Body']
    root = bpy.data.objects.new('Main_ROOT', None); c.objects.link(root); root.empty_display_size = 0.3
    rig.parent = root
    hairfix.apply()
    return root, rig, body, c

# ---------------- costume
def _weights(body, names):
    gi = {g.name: g.index for g in body.vertex_groups}
    idx = {gi[P + n] for n in names if P + n in gi}
    out = []
    for v in body.data.vertices:
        out.append(sum(g.weight for g in v.groups if g.group in idx))
    return out

def _attr(body, name, vals):
    a = body.data.attributes.get(name) or body.data.attributes.new(name, 'FLOAT', 'POINT')
    a.data.foreach_set('value', vals)

def costume(body, rig, coll_, assets):
    fing = ['Thumb1', 'Thumb2', 'Index1', 'Index2', 'Middle1', 'Middle2', 'Middle3', 'Ring1', 'Ring2', 'Ring3', 'Pinky1', 'Pinky2', 'Pinky3']
    out = {}
    for s, S in (('L', 'Left'), ('R', 'Right')):
        arm = _weights(body, [S + 'Shoulder', S + 'Arm', S + 'ForeArm', S + 'ArmTwist', S + 'ForeArmTwist'])
        hand = _weights(body, [S + 'Hand'] + [S + 'Hand' + f for f in fing])
        out['arm' + s] = arm; out['hand' + s] = hand
    feet = _weights(body, ['LeftFoot', 'LeftToeBase', 'RightFoot', 'RightToeBase'])
    co = [v.co for v in body.data.vertices]
    FA = {s_: (Vector(rig.data.bones[P + S_ + 'ForeArm'].head_local), Vector(rig.data.bones[P + S_ + 'Hand'].head_local)) for s_, S_ in (('L', 'Left'), ('R', 'Right'))}
    sleeve, gL, gR, boot = [], [], [], []
    for i in range(len(co)):
        # continuous ratios so the shader's step draws a clean cuff line across triangles
        for s_, lst in (('L', gL), ('R', gR)):
            a = out['arm' + s_][i]; h = out['hand' + s_][i]
            if (a + h) < 0.02: lst.append(0.0); continue
            e0, e1 = FA[s_]; ax = e1 - e0
            t = (co[i] - e0).dot(ax) / ax.length_squared          # 0 elbow .. 1 wrist joint
            lst.append(min(1.5, max(0.0, t)))
        a = out['armL'][i] + out['armR'][i] + out['handL'][i] + out['handR'][i]
        side = min(1.0, max(0.0, (abs(co[i].y) - 0.10) / 0.03))          # arms only, never the neck
        sleeve.append(min(1.0, a * 20.0) * side)
        boot.append(1.0 if (feet[i] > 0.2 or co[i].z < 0.16) else 0.0)
    _attr(body, 'c_sleeve', sleeve); _attr(body, 'c_gloveL', gL); _attr(body, 'c_gloveR', gR); _attr(body, 'c_boot', boot)

    knit_dir = os.path.join(assets, 'knitted_fleece')
    def knit_nodes(N, L, scale):
        import glob
        tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3
        L.new(tc.outputs['Object'], mp.inputs['Vector'])
        d = N.new('ShaderNodeTexImage'); d.image = bpy.data.images.load(glob.glob(knit_dir + '/textures/*diff*')[0], check_existing=True)
        d.projection = 'BOX'; d.projection_blend = 0.3; L.new(mp.outputs[0], d.inputs['Vector'])
        n = N.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(glob.glob(knit_dir + '/textures/*nor_gl*')[0], check_existing=True)
        n.image.colorspace_settings.name = 'Non-Color'; n.projection = 'BOX'; n.projection_blend = 0.3; L.new(mp.outputs[0], n.inputs['Vector'])
        bw = N.new('ShaderNodeRGBToBW'); L.new(d.outputs['Color'], bw.inputs[0])
        return bw.outputs[0], n.outputs['Color']

    # ---- skin material: sleeves, gloves, boots by attribute masks
    m = bpy.data.materials['Main_Skin']; N = m.node_tree.nodes; L = m.node_tree.links; Pb = N['Principled BSDF']
    def attr(nm):
        a = N.new('ShaderNodeAttribute'); a.attribute_name = nm; return a.outputs['Fac']
    knit_v, knit_n = knit_nodes(N, L, 9.0)
    gr = N.new('ShaderNodeValue'); gr.name = 'GloveR'; gr.outputs[0].default_value = 1.0
    gl = N.new('ShaderNodeValue'); gl.name = 'GloveL'; gl.outputs[0].default_value = 1.0
    def step(sock, a=0.90, b=0.915):
        r = N.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; L.new(sock, r.inputs['Value'])
        r.inputs['From Min'].default_value = a; r.inputs['From Max'].default_value = b; return r.outputs['Result']
    sgR = step(attr('c_gloveR')); sgL = step(attr('c_gloveL'))
    mr = N.new('ShaderNodeMath'); mr.operation = 'MULTIPLY'; L.new(sgR, mr.inputs[0]); L.new(gr.outputs[0], mr.inputs[1])
    ml = N.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; L.new(sgL, ml.inputs[0]); L.new(gl.outputs[0], ml.inputs[1])
    hand_any = N.new('ShaderNodeMath'); hand_any.operation = 'MAXIMUM'; L.new(sgR, hand_any.inputs[0]); L.new(sgL, hand_any.inputs[1])
    glove = N.new('ShaderNodeMath'); glove.operation = 'MAXIMUM'; L.new(mr.outputs[0], glove.inputs[0]); L.new(ml.outputs[0], glove.inputs[1])
    sl0 = attr('c_sleeve'); bt = attr('c_boot')
    # the sleeve ends a little past the glove start (no skin gap under a glove; bare hand below it when the glove is off)
    hR2 = step(attr('c_gloveR'), 0.92, 0.935); hL2 = step(attr('c_gloveL'), 0.92, 0.935)
    h2 = N.new('ShaderNodeMath'); h2.operation = 'MAXIMUM'; L.new(hR2, h2.inputs[0]); L.new(hL2, h2.inputs[1])
    nh = N.new('ShaderNodeMath'); nh.operation = 'SUBTRACT'; nh.inputs[0].default_value = 1.0; L.new(h2.outputs[0], nh.inputs[1])
    slm = N.new('ShaderNodeMath'); slm.operation = 'MULTIPLY'; L.new(sl0, slm.inputs[0]); L.new(nh.outputs[0], slm.inputs[1]); sl = slm.outputs[0]
    def tinted(hexc, lo, hi):
        rr = N.new('ShaderNodeMapRange'); L.new(knit_v, rr.inputs['Value']); rr.inputs['To Min'].default_value = lo; rr.inputs['To Max'].default_value = hi
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        mx.inputs[6].default_value = (*srgb(hexc), 1); L.new(rr.outputs['Result'], mx.inputs[7]); return mx.outputs[2]
    skin_col = Pb.inputs['Base Color'].links[0].from_socket
    c = skin_col
    for mask, colour in ((sl, tinted(SLEEVE, 0.75, 1.25)), (glove.outputs[0], tinted(GLOVE, 0.85, 1.12)), (bt, tinted(BOOT, 0.8, 1.15))):
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mask, mx.inputs['Factor']); L.new(c, mx.inputs[6]); L.new(colour, mx.inputs[7]); c = mx.outputs[2]
    L.new(c, Pb.inputs['Base Color'])
    cloth = N.new('ShaderNodeMath'); cloth.operation = 'MAXIMUM'; L.new(sl, cloth.inputs[0]); L.new(glove.outputs[0], cloth.inputs[1])
    cloth2 = N.new('ShaderNodeMath'); cloth2.operation = 'MAXIMUM'; L.new(cloth.outputs[0], cloth2.inputs[0]); L.new(bt, cloth2.inputs[1])
    # roughness
    rsrc = Pb.inputs['Roughness'].links[0].from_socket
    rm = N.new('ShaderNodeMix'); rm.data_type = 'FLOAT'; L.new(cloth2.outputs[0], rm.inputs['Factor']); L.new(rsrc, rm.inputs[2]); rm.inputs[3].default_value = 0.85
    L.new(rm.outputs[0], Pb.inputs['Roughness'])
    for l in list(L):
        if l.to_node == Pb and l.to_socket.name == 'Metallic': L.remove(l)
    Pb.inputs['Metallic'].default_value = 0.0
    # normal: knit normal in cloth areas
    nsrc = Pb.inputs['Normal'].links[0].from_socket
    knm = N.new('ShaderNodeNormalMap'); knm.inputs['Strength'].default_value = 0.8; L.new(knit_n, knm.inputs['Color'])
    nm = N.new('ShaderNodeMix'); nm.data_type = 'VECTOR'; L.new(cloth2.outputs[0], nm.inputs['Factor']); L.new(nsrc, nm.inputs[4]); L.new(knm.outputs['Normal'], nm.inputs[5])
    L.new(nm.outputs[1], Pb.inputs['Normal'])
    # SSS only on bare skin
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 0.2; L.new(cloth2.outputs[0], inv.inputs[1])
    cl = N.new('ShaderNodeClamp'); L.new(inv.outputs[0], cl.inputs['Value']); L.new(cl.outputs[0], Pb.inputs['Subsurface Weight'])

    # ---- tunic (ShirtSwap keeps the folds)
    ms = bpy.data.materials['Main_Shirt']
    for n in ms.node_tree.nodes:
        if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap'):
            n.inputs['Use Original'].default_value = 0.0
            n.inputs['Shirt Colour'].default_value = (*srgb(TUNIC), 1)
    _clothify(ms, knit_nodes, 6.0)
    # ---- trousers (wool field grey: luminance of the chino texture x tint)
    for mn, hexc, gain in (('Main_Trousers', TROUSER, 1.05), ('Main_Footwear', BOOT, 1.6)):
        mt = bpy.data.materials[mn]; N2 = mt.node_tree.nodes; L2 = mt.node_tree.links; P2 = N2['Principled BSDF']
        bw = N2.new('ShaderNodeRGBToBW'); L2.new(N2['TEX_color'].outputs['Color'], bw.inputs[0])
        g = N2.new('ShaderNodeMath'); g.operation = 'MULTIPLY'; g.inputs[1].default_value = gain; L2.new(bw.outputs[0], g.inputs[0])
        mx = N2.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
        mx.inputs[6].default_value = (*srgb(hexc), 1); L2.new(g.outputs[0], mx.inputs[7]); L2.new(mx.outputs[2], P2.inputs['Base Color'])
        for l in list(L2):
            if l.to_node == P2 and l.to_socket.name == 'Metallic': L2.remove(l)
        P2.inputs['Metallic'].default_value = 0.0
        if mn == 'Main_Trousers': _clothify(mt, knit_nodes, 6.0)
    cap = knit_cap(rig, coll_, knit_nodes)
    boots(body, rig, coll_)
    return cap, None

def _clothify(m, knit_nodes, scale):
    N = m.node_tree.nodes; L = m.node_tree.links; Pb = N['Principled BSDF']
    v, n = knit_nodes(N, L, scale)
    knm = N.new('ShaderNodeNormalMap'); knm.inputs['Strength'].default_value = 0.45; L.new(n, knm.inputs['Color'])
    src = Pb.inputs['Normal'].links[0].from_socket if Pb.inputs['Normal'].links else None
    if src:
        mx = N.new('ShaderNodeMix'); mx.data_type = 'VECTOR'; mx.inputs['Factor'].default_value = 0.5
        L.new(src, mx.inputs[4]); L.new(knm.outputs['Normal'], mx.inputs[5]); L.new(mx.outputs[1], Pb.inputs['Normal'])
    else: L.new(knm.outputs['Normal'], Pb.inputs['Normal'])
    for l in list(L):
        if l.to_node == Pb and l.to_socket.name == 'Roughness': L.remove(l)
    Pb.inputs['Roughness'].default_value = 0.82; Pb.inputs['Sheen Weight'].default_value = 0.3

def _knit_mat(name, hexc, knit_nodes, scale=14.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; Pb = N['Principled BSDF']
    v, n = knit_nodes(N, L, scale)
    rr = N.new('ShaderNodeMapRange'); L.new(v, rr.inputs['Value']); rr.inputs['To Min'].default_value = 0.7; rr.inputs['To Max'].default_value = 1.2
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    mx.inputs[6].default_value = (*srgb(hexc), 1); L.new(rr.outputs['Result'], mx.inputs[7]); L.new(mx.outputs[2], Pb.inputs['Base Color'])
    nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 1.0; L.new(n, nm.inputs['Color']); L.new(nm.outputs['Normal'], Pb.inputs['Normal'])
    Pb.inputs['Roughness'].default_value = 0.9; Pb.inputs['Sheen Weight'].default_value = 0.5
    return m

def boots(body, rig, coll_):
    """leather boots: per foot, the convex hull of the foot skin + slide + trouser hem (z < 0.19), voxel-remeshed and smoothed,
    rigidly bone-parented to the Foot bone (the hem reads as tucked in). The slides are hidden."""
    fw = bpy.data.objects['Main_Footwear']; tr = bpy.data.objects['Main_Trousers']
    mat = bpy.data.materials.new('Boot_Leather'); mat.use_nodes = True; N = mat.node_tree.nodes; L = mat.node_tree.links; Pb = N['Principled BSDF']
    Pb.inputs['Base Color'].default_value = (*srgb(BOOT), 1); Pb.inputs['Roughness'].default_value = 0.45; Pb.inputs['Coat Weight'].default_value = 0.25
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 220; bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.12
    L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], Pb.inputs['Normal'])
    out = []
    for side, sg in (('Left', 1), ('Right', -1)):
        pts = []
        for o, zmax in ((body, 0.115), (fw, 0.2)):
            for v in o.data.vertices:
                w = o.matrix_world @ v.co
                if w.z < zmax and w.y * sg > 0.02: pts.append(w)
        bm = bmesh.new()
        for p in pts: bm.verts.new(p)
        bmesh.ops.convex_hull(bm, input=bm.verts[:])
        me = bpy.data.meshes.new('Boot_' + side); bm.to_mesh(me); bm.free()
        b = bpy.data.objects.new('Main_Boot_' + side, me); coll_.objects.link(b)
        for p in me.polygons: p.use_smooth = True
        rm = b.modifiers.new('Remesh', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.006
        sm = b.modifiers.new('Smooth', 'SMOOTH'); sm.iterations = 25; sm.factor = 0.8
        dp = b.modifiers.new('Disp', 'DISPLACE'); dp.strength = 0.007; dp.mid_level = 0.0      # 7 mm clearance after smoothing
        me.materials.append(mat)
        place_on_bone(b, rig, side + 'Foot', Vector((0, 0, 0)))
        out.append(b)
    fw.hide_render = True; fw.hide_viewport = True
    return out

def knit_cap(rig, coll_, knit_nodes):
    """smooth knitted cap: a sphere shell that encloses the hair top by >= 7 mm (ray-tested), cut on a tilted plane clear of
    brows and ears, with a folded cuff; parented to the Head bone (it moves only with the head, never floats)."""
    hair = bpy.data.objects['Main_Hair']
    bpy.context.view_layer.update()
    hm = hair.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromPolygons([hair.matrix_world @ v.co for v in hm.vertices], [p.vertices[:] for p in hm.polygons])
    C0 = Vector((0.018, 0.0, 1.655))
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=40, radius=1.0)
    cut = lambda p: 1.668 + 0.32 * (p.x - 0.02)
    for v in bm.verts:
        d = v.co.normalized()
        r = 0.0
        for k in range(24):                                     # farthest hair hit along this ray from the centre
            hit = bvh.ray_cast(C0 + d * 0.30, -d, 0.30)
            break
        if hit[0] is not None: r = (hit[0] - C0).length
        v.co = C0 + d * max(r + 0.008, 0.085)
    # smooth the radius field (removes hair clumps) then re-enforce clearance
    for it in range(12):
        bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.6, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    for v in bm.verts:
        d = (v.co - C0).normalized(); hit = bvh.ray_cast(C0 + d * 0.30, -d, 0.30)
        if hit[0] is not None and (v.co - C0).length < (hit[0] - C0).length + 0.006:
            v.co = C0 + d * ((hit[0] - C0).length + 0.006)
    for it in range(3):
        bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.4, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    pn = Vector((-0.32, 0, 1)).normalized(); pc = Vector((0.02, 0, 1.668))
    res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=pc, plane_no=pn, clear_inner=True)
    # folded cuff: the lowest 3 cm pushed out 5 mm
    for v in bm.verts:
        h = (v.co - pc).dot(pn)
        if h < 0.03:
            d = Vector((v.co.x - C0.x, v.co.y - C0.y, 0)).normalized(); v.co += d * 0.005 * (1.0 - max(0.0, h - 0.026) / 0.004 if h > 0.026 else 1.0)
    me = bpy.data.meshes.new('Main_Cap'); bm.to_mesh(me); bm.free()
    cap = bpy.data.objects.new('Main_Cap', me); coll_.objects.link(cap)
    for p in me.polygons: p.use_smooth = True
    so = cap.modifiers.new('Solid', 'SOLIDIFY'); so.thickness = 0.009; so.offset = 1.0; so.use_rim = True
    cap.modifiers.new('Sub', 'SUBSURF').levels = 1
    m = _knit_mat('Cap_Knit', CAP, knit_nodes, 30.0)
    me.materials.append(m)
    place_on_bone(cap, rig, 'Head', Vector((0, 0, 0)))
    hm = None
    return cap

def wool_scarf(rig, coll_, knit_nodes):
    """thick wool collar-scarf round the neck base, bone-parented to Spine2 (does not move with the head)."""
    bpy.ops.mesh.primitive_torus_add(major_radius=0.078, minor_radius=0.028, major_segments=48, minor_segments=16)
    s = bpy.context.active_object; s.name = 'Main_Scarf'; link(s, coll_)
    bm = bmesh.new(); bm.from_mesh(s.data)
    for v in bm.verts:
        v.co.x *= 1.05; v.co.y *= 1.12
        v.co.z += 0.006 * math.sin(math.atan2(v.co.y, v.co.x) * 3)      # loose wool, not a perfect ring
    bm.to_mesh(s.data); bm.free()
    s.data.materials.append(_knit_mat('Scarf_Knit', SCARF, knit_nodes, 20.0))
    s.modifiers.new('Sub', 'SUBSURF').levels = 1
    for p in s.data.polygons: p.use_smooth = True
    place_on_bone(s, rig, 'Neck', Vector((0.005, 0.0, 1.475)), Euler((0, math.radians(-14), 0)))
    return s

def place_on_bone(o, rig, bone, world_loc, world_rot=Euler()):
    """bone-parent o keeping a rest-pose world placement (rig at rest when called)."""
    mw = Matrix.Translation(world_loc) @ world_rot.to_matrix().to_4x4()
    o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = P + bone
    bpy.context.view_layer.update()
    pb = rig.pose.bones[P + bone]
    bone_mw = rig.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.bone.length, 0))
    o.matrix_parent_inverse = Matrix.Identity(4)
    o.matrix_basis = bone_mw.inverted() @ mw

# ---------------- IK
def add_arm_ik(rig, coll_):
    T = {}
    for s, S in (('R', 'Right'), ('L', 'Left')):
        tgt = bpy.data.objects.new('IK_' + s, None); tgt.empty_display_type = 'ARROWS'; tgt.empty_display_size = 0.05; coll_.objects.link(tgt)
        pole = bpy.data.objects.new('Pole_' + s, None); pole.empty_display_size = 0.05; coll_.objects.link(pole)
        fa = rig.pose.bones[P + S + 'ForeArm']
        ik = fa.constraints.new('IK'); ik.name = 'IK'; ik.target = tgt; ik.pole_target = pole; ik.chain_count = 2
        ik.pole_angle = 0.0; ik.use_tail = True; ik.influence = 0.0
        hb = rig.pose.bones[P + S + 'Hand']
        cr = hb.constraints.new('COPY_ROTATION'); cr.name = 'HandRot'; cr.target = tgt; cr.influence = 0.0
        T[s] = (tgt, pole, ik, cr)
    return T

def key_ik(T, side, f, loc, rot_euler_deg, pole, infl=1.0, rot_infl=None):
    tgt, po, ik, cr = T[side]
    tgt.location = loc; tgt.rotation_euler = Euler([math.radians(a) for a in rot_euler_deg], 'XYZ'); po.location = pole
    tgt.keyframe_insert('location', frame=f); tgt.keyframe_insert('rotation_euler', frame=f); po.keyframe_insert('location', frame=f)
    ik.influence = infl; ik.keyframe_insert('influence', frame=f)
    cr.influence = infl if rot_infl is None else rot_infl; cr.keyframe_insert('influence', frame=f)

def add_leg_ik(rig, root, coll_):
    """foot targets parented to the character ROOT (so a stance moves with the root); the foot copies the target's rotation.
    Returns {side: (target, pole)}; target rest = ankle position, flat foot."""
    out = {}
    bpy.context.view_layer.update()
    for s, S, y in (('L', 'Left', 1), ('R', 'Right', -1)):
        fb = rig.data.bones[P + S + 'Foot']
        tgt = bpy.data.objects.new('FootIK_' + s, None); tgt.empty_display_type = 'CUBE'; tgt.empty_display_size = 0.04; coll_.objects.link(tgt)
        tgt.parent = root; tgt.location = Vector(fb.head_local) + Vector((0, 0, 0))
        pole = bpy.data.objects.new('KneePole_' + s, None); pole.empty_display_size = 0.04; coll_.objects.link(pole)
        pole.parent = root; pole.location = Vector((0.8, y * 0.12, 0.5))
        lg = rig.pose.bones[P + S + 'Leg']
        ik = lg.constraints.new('IK'); ik.name = 'LegIK'; ik.target = tgt; ik.pole_target = pole; ik.chain_count = 2
        ik.pole_angle = math.radians(-90); ik.use_tail = True
        out[s] = (tgt, pole)
    return out

# ---------------- FK
def key_pose(rig, f, pose):
    for bn, e in pose.items():
        pb = rig.pose.bones[P + bn]
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Euler([math.radians(a) for a in e], 'XYZ').to_quaternion()
        pb.keyframe_insert('rotation_quaternion', frame=f)

def key_loc(rig, f, bone, v):
    pb = rig.pose.bones[P + bone]; pb.location = v; pb.keyframe_insert('location', frame=f)

FINGERS = ['Index', 'Middle', 'Ring', 'Pinky']
GRIPS = {'relaxed': (12, 14, 10, 8, (10, 5, 5)),
         'fist': (80, 95, 70, 85, (25, 30, 25)),
         'pole': (72, 88, 62, 80, (30, 30, 20)),
         'pinch': (45, 40, 25, 60, (30, 25, 20)),
         'cup': (30, 30, 20, 25, (20, 10, 10)),
         'flat': (4, 4, 2, 2, (5, 0, 0)),
         'palm': (-4, 2, 2, 2, (0, 0, 0)),
         'claw': (35, 40, 30, 35, (15, 10, 10))}
def grip(rig, f, side, preset):
    S = 'Right' if side == 'R' else 'Left'
    base, mid, tip, others, th = GRIPS[preset]
    for k, fn in enumerate(FINGERS):
        a = (base, mid, tip)
        if preset == 'pinch' and fn != 'Index': a = (others, others * 0.9, others * 0.6)
        for j in range(3):
            nm = P + S + 'Hand' + fn + str(j + 1)
            if nm not in rig.pose.bones: continue
            pb = rig.pose.bones[nm]; pb.rotation_mode = 'QUATERNION'
            spread = (k - 1.5) * (4 if preset in ('flat', 'palm') else 0)
            pb.rotation_quaternion = Euler((math.radians(-a[j]), 0, math.radians(spread) if j == 0 else 0), 'XYZ').to_quaternion()
            pb.keyframe_insert('rotation_quaternion', frame=f)
    for j in range(3):
        pb = rig.pose.bones[P + S + 'HandThumb' + str(j + 1)]; pb.rotation_mode = 'QUATERNION'
        if preset == 'pinch' and side == 'R':
            e = (48, -48, -40) if j == 0 else (-28, 0, 0)
            pb.rotation_quaternion = Euler([math.radians(v) for v in e], 'XYZ').to_quaternion()
        else:
            pb.rotation_quaternion = Euler((math.radians(-th[j]), 0, 0), 'XYZ').to_quaternion()
        pb.keyframe_insert('rotation_quaternion', frame=f)

# ---------------- face
FACE_KEYS = ['eyes_wide', 'brows_up', 'brows_down', 'brows_angry', 'brows_sad', 'smile', 'smile_L', 'smile_R', 'frown',
             'vis_A', 'vis_E', 'vis_O', 'vis_M', 'happy', 'sad', 'angry', 'surprised', 'stubborn', 'annoyed', 'regret']
EXPR = {
    'neutral': {},
    'tired': {'brows_sad': 0.45, 'sad': 0.25, 'vis_M': 0.2},
    'yawn': {'vis_O': 0.9, 'vis_A': 0.5, 'brows_sad': 0.4, 'brows_up': 0.3},
    'heavy': {'brows_sad': 0.3, 'brows_down': 0.3, 'frown': 0.2},
    'awake': {'eyes_wide': 1.0, 'brows_up': 0.9, 'surprised': 0.35},          # caricature snap
    'curious': {'brows_up': 0.5, 'smile_L': 0.25},
    'focus': {'brows_down': 0.55, 'brows_angry': 0.25, 'vis_M': 0.35},
    'careful': {'brows_down': 0.4, 'vis_M': 0.5, 'smile_R': 0.2},
    'puzzled': {'brows_up': 0.6, 'brows_down': 0.0, 'frown': 0.35, 'smile_L': 0.15},
    'bug_eyes': {'surprised': 1.4, 'eyes_wide': 1.3, 'brows_up': 1.0, 'vis_A': 0.5},   # caricature peak
    'shrug': {'brows_up': 0.7, 'smile_R': 0.4, 'frown': 0.15},
    'gulp': {'vis_M': 0.8, 'brows_down': 0.3, 'eyes_wide': 0.2},
    'exhale': {'vis_O': 0.4, 'brows_up': 0.3},
    'wired': {'eyes_wide': 1.0, 'brows_up': 0.8, 'smile': 0.5},
    'manic': {'eyes_wide': 1.3, 'brows_up': 1.2, 'happy': 1.0, 'smile': 0.6},        # caricature peak
    'grin': {'happy': 0.9, 'smile': 0.5, 'eyes_wide': 0.5},
    'clench': {'stubborn': 0.8, 'eyes_wide': 0.7, 'brows_down': 0.3},
    'determined': {'brows_down': 0.5, 'stubborn': 0.6, 'eyes_wide': 0.3},
    'breath': {'vis_O': 0.55, 'eyes_wide': 0.6, 'brows_up': 0.3},
    'exhausted': {'brows_sad': 0.6, 'eyes_wide': 0.6, 'vis_A': 0.25, 'sad': 0.3},
    'stare': {'eyes_wide': 0.9, 'brows_up': 0.35},
    'pain': {'brows_sad': 0.8, 'brows_down': 0.5, 'vis_E': 0.6, 'regret': 0.4},
    'pain_peak': {'brows_sad': 1.2, 'brows_down': 0.6, 'vis_E': 0.9, 'regret': 0.6, 'angry': 0.3},
    'fight_sleep': {'brows_up': 0.9, 'eyes_wide': 0.4, 'brows_sad': 0.3},
    'weary': {'brows_sad': 0.45, 'brows_up': 0.25, 'vis_M': 0.55},                 # v202: lips pressed, no wide eyes
    'weary_fight': {'brows_up': 0.8, 'brows_sad': 0.3, 'vis_M': 0.55},
    'listen': {'brows_up': 0.55, 'vis_O': 0.15, 'eyes_wide': 0.4},
    'hope': {'brows_sad': 0.4, 'brows_up': 0.6, 'vis_O': 0.35, 'eyes_wide': 0.5},
    'relief': {'happy': 0.7, 'brows_up': 0.5, 'brows_sad': 0.2},
    'smile_tired': {'happy': 0.6, 'brows_sad': 0.35, 'smile': 0.3},
}
def face_beats(body, beats, f_end):
    kb = body.data.shape_keys.key_blocks
    cur = {k: 0.0 for k in FACE_KEYS}
    def key_all(f, vals):
        for k in FACE_KEYS:
            if k in kb:
                kb[k].value = vals.get(k, 0.0); kb[k].keyframe_insert('value', frame=f)
    key_all(1, cur)
    for f, name, ramp in sorted(beats):
        key_all(f, cur)
        new = {k: 0.0 for k in FACE_KEYS}; new.update(EXPR[name])
        key_all(f + ramp, new); cur = new
    key_all(f_end, cur)

def blinks(body, frames):
    kb = body.data.shape_keys.key_blocks
    for item in frames:
        f, slow = (item, False) if isinstance(item, int) else (item[0], True)
        c, h, o = (5, 6, 9) if slow else (3, 2, 5)
        for k in ('blink_L', 'blink_R'):
            for ff, v in ((f - 1, 0.0), (f + c, 1.0), (f + c + h, 1.0), (f + c + h + o, 0.0)):
                kb[k].value = v; kb[k].keyframe_insert('value', frame=ff)

def pupil_control():
    """pupil size driver value on the eye material (Main_Eye uses a colour ramp on a radial distance)."""
    m = bpy.data.materials['Main_Eye']; N = m.node_tree.nodes
    return N
