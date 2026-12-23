"""FIC-003: EVA suit overlay for MAIN (no cloth sim). Duplicates his shirt, trousers, footwear and the arm/hand skin of his
body, inflates them along the normal AFTER the armature (so they follow every pose), gives them white suit fabric; adds a
neck ring, a clear bubble helmet (face reads: mostly transparent with a thin gloss), a backpack (PLSS), a chest unit,
wrist cuffs and a mission patch. All rigid parts are Child Of / parented to bones."""
import bpy, bmesh, math
from mathutils import Vector, Matrix
from clib import srgb, mat_basic, link_to

P = 'mixamorig:'
ARM_BONES = ('Arm', 'ForeArm', 'Hand', 'ArmTwist', 'ForeArmTwist')

def suit_fabric(name='Suit_Fabric', hexc='#F2F1EC'):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; Pb = N['Principled BSDF']
    Pb.inputs['Base Color'].default_value = (*srgb(hexc), 1); Pb.inputs['Roughness'].default_value = 0.72
    Pb.inputs['Sheen Weight'].default_value = 0.35; Pb.inputs['Sheen Roughness'].default_value = 0.4
    tc = N.new('ShaderNodeTexCoord')
    # quilted ripstop: fine weave + broad soft folds
    wv = N.new('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value = 900.0; wv.inputs['Detail'].default_value = 2
    L.new(tc.outputs['Object'], wv.inputs['Vector'])
    fo = N.new('ShaderNodeTexNoise'); fo.inputs['Scale'].default_value = 9.0; fo.inputs['Detail'].default_value = 4; fo.inputs['Distortion'].default_value = 0.6
    L.new(tc.outputs['Object'], fo.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; L.new(fo.outputs['Fac'], ad.inputs[0]); ad.inputs[1].default_value = 4.0
    L.new(wv.outputs['Fac'], ad.inputs[2])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; bp.inputs['Distance'].default_value = 0.004
    L.new(ad.outputs[0], bp.inputs['Height']); L.new(bp.outputs['Normal'], Pb.inputs['Normal'])
    # slight AO-ish variation in the folds
    cr = N.new('ShaderNodeMapRange'); L.new(fo.outputs['Fac'], cr.inputs['Value']); cr.inputs['To Min'].default_value = 0.86; cr.inputs['To Max'].default_value = 1.0
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    mx.inputs[6].default_value = (*srgb(hexc), 1); L.new(cr.outputs['Result'], mx.inputs[7]); L.new(mx.outputs[2], Pb.inputs['Base Color'])
    return m

def visor_mat():
    """clear bubble: 90% transparent + thin glossy rim highlight (Fresnel), so the face always reads."""
    m = bpy.data.materials.new('Suit_Visor'); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.97, 0.985, 1.0, 1)
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.04; gl.inputs['Color'].default_value = (0.85, 0.92, 1.0, 1)
    fr = N.new('ShaderNodeLayerWeight'); fr.inputs['Blend'].default_value = 0.18
    mr = N.new('ShaderNodeMapRange'); L.new(fr.outputs['Fresnel'], mr.inputs['Value']); mr.inputs['To Min'].default_value = 0.008; mr.inputs['To Max'].default_value = 0.45
    mix = N.new('ShaderNodeMixShader'); L.new(mr.outputs['Result'], mix.inputs[0]); L.new(tr.outputs[0], mix.inputs[1]); L.new(gl.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], N['Material Output'].inputs[0])
    m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else None
    return m

def _dup(o, name, coll_, mat):
    n = o.copy(); n.data = o.data.copy(); n.name = name; coll_.objects.link(n)
    if n.data.shape_keys:
        n.shape_key_clear()
    for md in list(n.modifiers):
        if md.type == 'CORRECTIVE_SMOOTH': n.modifiers.remove(md)
    n.data.materials.clear(); n.data.materials.append(mat)
    for poly in n.data.polygons: poly.material_index = 0
    n.parent = o.parent; n.matrix_world = o.matrix_world.copy()
    return n

def _clean(o, zmax=None):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0004)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.0002)
    if zmax is not None:
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > zmax], context='VERTS')
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context='VERTS')
    # drop tiny islands (< 30 faces)
    seen = set(); kill = []
    for f in bm.faces:
        if f in seen: continue
        isl = []; st = [f]; seen.add(f)
        while st:
            g = st.pop(); isl.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h not in seen: seen.add(h); st.append(h)
        if len(isl) < 30: kill += isl
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bm.normal_update(); bm.to_mesh(o.data); bm.free()
    o.data.shade_smooth() if hasattr(o.data, 'shade_smooth') else None

def _inflate(o, amount, vgroup=None, mid=0.0):
    d = o.modifiers.new('SuitPuff', 'DISPLACE'); d.direction = 'NORMAL'; d.strength = amount; d.mid_level = mid
    if vgroup: d.vertex_group = vgroup
    # put displace + solidify after the armature
    return d

def _arm_mask(body):
    """vertex group 'SuitArm' on the body copy: weight = share of arm/hand bones; 'SuitHand' = share of hand bones."""
    names = {i: g.name for i, g in enumerate(body.vertex_groups)}
    ga = body.vertex_groups.new(name='SuitArm'); gh = body.vertex_groups.new(name='SuitPuffW')
    arm_v = []
    for v in body.data.vertices:
        tot = 0.0; arm = 0.0; hand = 0.0
        for g in v.groups:
            nm = names.get(g.group, '')
            if not nm.startswith(P): continue
            tot += g.weight
            b = nm[len(P):]
            for s in ('Left', 'Right'):
                if b.startswith(s):
                    r = b[len(s):]
                    if r.startswith('Hand'): hand += g.weight; arm += g.weight
                    elif r in ARM_BONES: arm += g.weight
        if tot > 0:
            a = arm / tot; h = hand / tot
            if a > 0.5:
                arm_v.append(v.index); ga.add([v.index], 1.0, 'REPLACE')
                gh.add([v.index], 1.0 - 0.78 * h, 'REPLACE')     # forearm puffs full, fingers only ~22%
    return arm_v

def build(rig, body, shirt, trousers, footwear, coll_):
    fab = suit_fabric(); glove = suit_fabric('Suit_Glove', '#D9DBDE'); boot = suit_fabric('Suit_Boot', '#CFCFCC')
    parts = []
    bpy.context.view_layer.update()
    neck_z = (rig.matrix_world @ rig.pose.bones[P + 'Neck'].head).z
    s = _dup(shirt, 'Suit_Torso', coll_, fab); _clean(s, zmax=(s.matrix_world.inverted() @ Vector((0, 0, neck_z - 0.035))).z); _inflate(s, 0.030); parts.append(s)
    t = _dup(trousers, 'Suit_Legs', coll_, fab); _clean(t); _inflate(t, 0.024); parts.append(t)
    f = _dup(footwear, 'Suit_Boots', coll_, boot); _clean(f); _inflate(f, 0.020); parts.append(f)
    # arms + gloves from the body skin
    a = _dup(body, 'Suit_Arms', coll_, fab)
    arm_v = _arm_mask(a)
    bm = bmesh.new(); bm.from_mesh(a.data); keep = set(arm_v)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in keep], context='VERTS'); bm.to_mesh(a.data); bm.free()
    _clean(a); _inflate(a, 0.020, 'SuitPuffW'); parts.append(a)
    # glove material on the hand area (by hand-bone weight -> the puff weight < 0.6)
    a.data.materials.append(glove)
    gi = a.vertex_groups['SuitPuffW'].index
    for poly in a.data.polygons:
        ws = []
        for vi in poly.vertices:
            for g in a.data.vertices[vi].groups:
                if g.group == gi: ws.append(g.weight)
        if ws and sum(ws) / len(ws) < 0.75: poly.material_index = 1
    for o in parts:
        # order: Armature first, then solidify + displace
        mods = o.modifiers
        arm_i = [i for i, m in enumerate(mods) if m.type == 'ARMATURE']
        if arm_i and arm_i[0] != 0:
            with bpy.context.temp_override(object=o):
                bpy.ops.object.modifier_move_to_index(modifier=mods[arm_i[0]].name, index=0)
        o['suit'] = 1
    # rigid parts on bones
    def on_bone(ob, bone):
        ob.parent = rig; ob.parent_type = 'BONE'; ob.parent_bone = P + bone
        return ob
    def place_world(ob, bone, loc_w):
        """parent to bone keeping a world location given in the REST pose."""
        bpy.context.view_layer.update()
        pb = rig.pose.bones[P + bone]
        mw_bone = rig.matrix_world @ pb.matrix @ Matrix.Translation(Vector((0, pb.length, 0)))
        on_bone(ob, bone); ob.matrix_parent_inverse = mw_bone.inverted(); ob.location = loc_w
        return ob
    bpy.context.view_layer.update()
    head = rig.matrix_world @ rig.pose.bones[P + 'Head'].head
    neck = rig.matrix_world @ rig.pose.bones[P + 'Neck'].head
    sp2 = rig.matrix_world @ rig.pose.bones[P + 'Spine2'].head
    metal = mat_basic('Suit_Metal', '#B8BEC6', rough=0.28, metal=1.0)
    blue = mat_basic('Suit_Blue', '#1E4FA8', rough=0.45)
    red = mat_basic('Suit_Red', '#C8282B', rough=0.45)
    dark = mat_basic('Suit_Dark', '#2A2D33', rough=0.5)
    # neck ring
    bpy.ops.mesh.primitive_torus_add(major_radius=0.118, minor_radius=0.022, major_segments=96, minor_segments=24, location=(neck.x + 0.005, neck.y, neck.z - 0.005))
    bpy.ops.object.shade_smooth()
    ring = bpy.context.active_object; ring.name = 'Suit_NeckRing'; ring.data.materials.append(metal); link_to(ring, coll_)
    ring.scale = (1.0, 1.08, 1.0); place_world(ring, 'Spine2', ring.location.copy())
    bpy.ops.mesh.primitive_cone_add(radius1=0.25, radius2=0.122, depth=0.11, vertices=96, location=(neck.x + 0.005, neck.y, neck.z - 0.075))
    bpy.ops.object.shade_smooth()
    col = bpy.context.active_object; col.name = 'Suit_NeckCollar'; col.data.materials.append(fab); link_to(col, coll_)
    col.scale = (1.0, 1.08, 1.0); place_world(col, 'Spine2', col.location.copy())
    # bubble helmet (on the neck ring, i.e. Spine2: the head turns inside it)
    hc = Vector((head.x + 0.012, head.y, head.z + 0.085))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.185, segments=64, ring_count=32, location=hc)
    hel = bpy.context.active_object; hel.name = 'Suit_Helmet'; link_to(hel, coll_)
    bm = bmesh.new(); bm.from_mesh(hel.data)
    cut_z = (neck.z - 0.0) - hc.z
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < cut_z], context='VERTS'); bm.to_mesh(hel.data); bm.free()
    hel.data.materials.append(visor_mat()); bpy.ops.object.shade_smooth()
    sol = hel.modifiers.new('S', 'SOLIDIFY'); sol.thickness = 0.004
    hel.visible_shadow = False
    place_world(hel, 'Spine2', hc)
    # backpack (PLSS)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(sp2.x - 0.24, sp2.y, sp2.z - 0.05))
    bp = bpy.context.active_object; bp.name = 'Suit_Pack'; bp.scale = (0.17, 0.40, 0.50); link_to(bp, coll_)
    bpy.ops.object.transform_apply(scale=True); bv = bp.modifiers.new('B', 'BEVEL'); bv.width = 0.045; bv.segments = 4
    bp.data.materials.append(fab); place_world(bp, 'Spine2', bp.location.copy())
    for k, (dz, sz, mt) in enumerate(((0.21, (0.19, 0.36, 0.07), glove), (-0.20, (0.19, 0.30, 0.10), glove), (0.0, (0.03, 0.30, 0.22), dark))):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(sp2.x - 0.24 - (0.09 if k == 2 else 0.0), sp2.y, sp2.z - 0.05 + dz))
        q = bpy.context.active_object; q.name = 'Suit_PackPart%d' % k; q.scale = sz; link_to(q, coll_)
        bpy.ops.object.transform_apply(scale=True); bv = q.modifiers.new('B', 'BEVEL'); bv.width = 0.012; bv.segments = 3
        q.data.materials.append(mt); place_world(q, 'Spine2', q.location.copy())
    bpy.ops.mesh.primitive_cylinder_add(radius=0.02, depth=0.30, vertices=24, location=(sp2.x - 0.12, sp2.y + 0.17, sp2.z + 0.03), rotation=(math.radians(20), 0, 0))
    hs = bpy.context.active_object; hs.name = 'Suit_Hose'; hs.data.materials.append(blue); link_to(hs, coll_); place_world(hs, 'Spine2', hs.location.copy())
    # chest unit
    bpy.ops.mesh.primitive_cube_add(size=1, location=(sp2.x + 0.20, sp2.y, sp2.z - 0.10))
    cu = bpy.context.active_object; cu.name = 'Suit_Chest'; cu.scale = (0.07, 0.24, 0.12); link_to(cu, coll_)
    bpy.ops.object.transform_apply(scale=True); bv = cu.modifiers.new('B', 'BEVEL'); bv.width = 0.015; bv.segments = 3
    cu.data.materials.append(glove); cu.data.materials.append(dark); place_world(cu, 'Spine2', cu.location.copy())
    # chest-unit knobs/lights
    for k, (dy, mt) in enumerate(((-0.07, red), (0.0, blue), (0.07, metal))):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.017, depth=0.02, vertices=24, location=(sp2.x + 0.245, sp2.y + dy, sp2.z - 0.10), rotation=(0, math.pi / 2, 0))
        kb = bpy.context.active_object; kb.name = 'Suit_Knob%d' % k; kb.data.materials.append(mt); link_to(kb, coll_)
        place_world(kb, 'Spine2', kb.location.copy())
    # wrist cuffs (metal rings at the glove line)
    for s in ('Left', 'Right'):
        pb = rig.pose.bones[P + s + 'Hand']; hw = rig.matrix_world @ pb.head
        fa = rig.matrix_world @ rig.pose.bones[P + s + 'ForeArm'].head
        d = (hw - fa).normalized()
        bpy.ops.mesh.primitive_torus_add(major_radius=0.052, minor_radius=0.013, major_segments=40, minor_segments=12, location=hw - d * 0.035)
        cf = bpy.context.active_object; cf.name = 'Suit_Cuff_' + s[0]; cf.data.materials.append(metal); link_to(cf, coll_)
        cf.rotation_mode = 'QUATERNION'; cf.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
        place_world(cf, s + 'ForeArm', cf.location.copy())
    # shoulder flag patch (left arm) + mission patch (chest left)
    return parts
