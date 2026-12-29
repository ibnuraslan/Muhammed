"""WTF-009 artery interior (stylised, clean): wall tube, red blood cells (GN instances driven by the keyed FLOW empty),
clot with fibrin strands, amber medicine blobs (GN, driven by the keyed MED empty), rice-shaped robots, dashed field rings."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler
from slib import srgb, coll, mat_basic, emit_mat
V = Vector
R = 4.0            # artery inner radius (scene units)
L = 80.0           # artery length along +X
CLOT_X = 60.0      # clot front face (x, local)

def _mat(name, base, rough=0.35, coat=0.5, sss=0.0, sheen=0.0, emit=0.0, emit_col=None):
    m = mat_basic(name, base, rough=rough, coat=coat, emit=emit, emit_col=emit_col)
    p = m.node_tree.nodes['Principled BSDF']
    if sheen: p.inputs['Sheen Weight'].default_value = sheen; p.inputs['Sheen Tint'].default_value = (1, 0.85, 0.9, 1)
    return m

def wall_mat():
    m = bpy.data.materials.new('Art_Wall'); m.use_nodes = True
    N = m.node_tree.nodes; Lk = m.node_tree.links; P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.35, 1.0, 1.0)
    Lk.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 6
    Lk.new(mp.outputs[0], nz.inputs['Vector'])
    vr = N.new('ShaderNodeTexVoronoi'); vr.feature = 'DISTANCE_TO_EDGE'; vr.inputs['Scale'].default_value = 0.9
    Lk.new(mp.outputs[0], vr.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*srgb('#ff6f7d'), 1); cr.color_ramp.elements[1].color = (*srgb('#ffb1a8'), 1)
    Lk.new(nz.outputs['Fac'], cr.inputs['Fac'])
    vein = N.new('ShaderNodeMapRange'); vein.inputs['From Min'].default_value = 0.0; vein.inputs['From Max'].default_value = 0.06
    Lk.new(vr.outputs['Distance'], vein.inputs['Value'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (*srgb('#d9344f'), 1)
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; Lk.new(vein.outputs[0], inv.inputs[1])
    Lk.new(inv.outputs[0], mx.inputs['Factor']); Lk.new(cr.outputs['Color'], mx.inputs[6])
    Lk.new(mx.outputs[2], P.inputs['Base Color'])
    P.inputs['Roughness'].default_value = 0.32; P.inputs['Coat Weight'].default_value = 0.6; P.inputs['Coat Roughness'].default_value = 0.15
    P.inputs['Sheen Weight'].default_value = 0.3; P.inputs['Subsurface Weight'].default_value = 0.0
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35
    Lk.new(nz.outputs['Fac'], bp.inputs['Height']); Lk.new(bp.outputs['Normal'], P.inputs['Normal'])
    return m

def build_tube(C, O):
    bm = bmesh.new(); seg, rings = 72, 240
    for j in range(rings + 1):
        x = L * j / rings
        for i in range(seg):
            a = 2 * math.pi * i / seg
            r = R * (1 + 0.025 * math.sin(3 * a + x * 0.4) + 0.02 * math.sin(x * 0.9 + a * 7))
            bm.verts.new((x, r * math.cos(a), r * math.sin(a)))
    bm.verts.ensure_lookup_table()
    for j in range(rings):
        for i in range(seg):
            a, b = j * seg + i, j * seg + (i + 1) % seg
            bm.faces.new((bm.verts[a], bm.verts[a + seg], bm.verts[b + seg], bm.verts[b]))
    me = bpy.data.meshes.new('Art_Tube'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('Art_Tube', me); C.objects.link(o); o.location = O
    o.data.materials.append(wall_mat())
    # fine longitudinal grooves
    d = o.modifiers.new('sub', 'SUBSURF'); d.levels = 1; d.render_levels = 1
    return o

def rbc_mesh():
    """biconcave disc (Evans-Fung profile), diameter 1.0"""
    bm = bmesh.new(); seg, rs = 40, 14; R0 = 0.5
    def h(r):
        x = min(r / R0, 1.0)
        if x >= 1.0: return 0.0
        return R0 * math.sqrt(1 - x * x) * (0.05 + 1.6 * x * x - 1.2 * x ** 4) * 0.9
    top, bot = [], []
    for k in range(rs + 1):
        r = R0 * k / rs
        rowt, rowb = [], []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            if k == 0 and i > 0: rowt.append(rowt[0]); rowb.append(rowb[0]); continue
            rowt.append(bm.verts.new((r * math.cos(a), r * math.sin(a), h(r))))
            rowb.append(bm.verts.new((r * math.cos(a), r * math.sin(a), -h(r))))
        top.append(rowt); bot.append(rowb)
    for rows, flip in ((top, False), (bot, True)):
        for k in range(rs):
            for i in range(seg):
                q = [rows[k][i], rows[k + 1][i], rows[k + 1][(i + 1) % seg], rows[k][(i + 1) % seg]]
                q = list(dict.fromkeys(q))
                if len(q) >= 3: bm.faces.new(q[::-1] if flip else q)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = bpy.data.meshes.new('RBC'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(_mat('Art_RBC', '#e0142c', rough=0.28, coat=0.7, sheen=0.25))
    return me

def robot_mesh():
    """rice-grain capsule (length 1.0) with a cyan emissive band and chrome-teal body"""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=0.5)
    o = bpy.context.object; o.scale = (1.0, 0.36, 0.33); bpy.ops.object.transform_apply(scale=True)
    me = o.data; me.name = 'Robot'
    body = mat_basic('Robot_Body', '#9ff3ee', rough=0.22, metal=0.25, coat=0.9)
    band = emit_mat('Robot_Band', '#00e1ff', 4.0)
    me.materials.append(body); me.materials.append(band)
    for p in me.polygons:
        c = p.center
        p.material_index = 1 if abs(c.x) < 0.06 else 0
        p.use_smooth = True
    bpy.data.objects.remove(o)
    return me

def gn_flow(name, pts_obj, inst_me, driver_obj, x0, x1, scale_attr=True, stop_x=None, cam=None):
    """instances on points; x = base.x + driver.x*spd wrapped into [x0,x1] (or clamped at stop_x - per-point gap)."""
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; Lk = ng.links
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    pos = N.new('GeometryNodeInputPosition'); sep = N.new('ShaderNodeSeparateXYZ'); Lk.new(pos.outputs[0], sep.inputs[0])
    oi = N.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = driver_obj; oi.transform_space = 'ORIGINAL'
    dsep = N.new('ShaderNodeSeparateXYZ'); Lk.new(oi.outputs['Location'], dsep.inputs[0])
    def attr(n, t='FLOAT'):
        a = N.new('GeometryNodeInputNamedAttribute'); a.data_type = t; a.inputs['Name'].default_value = n; return a
    spd = attr('spd'); ph = attr('ph')
    m1 = N.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; Lk.new(dsep.outputs[0], m1.inputs[0]); Lk.new(spd.outputs['Attribute'], m1.inputs[1])
    ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'; Lk.new(sep.outputs[0], ad.inputs[0]); Lk.new(m1.outputs[0], ad.inputs[1])
    if stop_x is None:
        wr = N.new('ShaderNodeMath'); wr.operation = 'WRAP'; Lk.new(ad.outputs[0], wr.inputs[0]); wr.inputs[1].default_value = x1; wr.inputs[2].default_value = x0
        xo = wr.outputs[0]
    else:
        gap = attr('gap')
        sx = N.new('ShaderNodeMath'); sx.operation = 'SUBTRACT'; sx.inputs[0].default_value = stop_x; Lk.new(gap.outputs['Attribute'], sx.inputs[1])
        # driver.y in [0,1] blends the stop off (medicine reaches the clot when y -> 1)
        st = N.new('ShaderNodeMath'); st.operation = 'ADD'; Lk.new(sx.outputs[0], st.inputs[0])
        my = N.new('ShaderNodeMath'); my.operation = 'MULTIPLY'; Lk.new(dsep.outputs[1], my.inputs[0]); Lk.new(gap.outputs['Attribute'], my.inputs[1])
        Lk.new(my.outputs[0], st.inputs[1])
        mn = N.new('ShaderNodeMath'); mn.operation = 'MINIMUM'; Lk.new(ad.outputs[0], mn.inputs[0]); Lk.new(st.outputs[0], mn.inputs[1])
        xo = mn.outputs[0]
    # wobble (z of the driver = time in seconds): y,z += 0.12*sin(t*1.7+ph)
    sw = N.new('ShaderNodeMath'); sw.operation = 'MULTIPLY_ADD'; Lk.new(dsep.outputs[2], sw.inputs[0]); sw.inputs[1].default_value = 1.7; Lk.new(ph.outputs['Attribute'], sw.inputs[2])
    sn = N.new('ShaderNodeMath'); sn.operation = 'SINE'; Lk.new(sw.outputs[0], sn.inputs[0])
    am = N.new('ShaderNodeMath'); am.operation = 'MULTIPLY'; Lk.new(sn.outputs[0], am.inputs[0]); am.inputs[1].default_value = 0.12
    cs = N.new('ShaderNodeMath'); cs.operation = 'COSINE'; Lk.new(sw.outputs[0], cs.inputs[0])
    am2 = N.new('ShaderNodeMath'); am2.operation = 'MULTIPLY'; Lk.new(cs.outputs[0], am2.inputs[0]); am2.inputs[1].default_value = 0.10
    ay = N.new('ShaderNodeMath'); ay.operation = 'ADD'; Lk.new(sep.outputs[1], ay.inputs[0]); Lk.new(am.outputs[0], ay.inputs[1])
    az = N.new('ShaderNodeMath'); az.operation = 'ADD'; Lk.new(sep.outputs[2], az.inputs[0]); Lk.new(am2.outputs[0], az.inputs[1])
    cmb = N.new('ShaderNodeCombineXYZ'); Lk.new(xo, cmb.inputs[0]); Lk.new(ay.outputs[0], cmb.inputs[1]); Lk.new(az.outputs[0], cmb.inputs[2])
    sp = N.new('GeometryNodeSetPosition'); Lk.new(gi.outputs[0], sp.inputs['Geometry']); Lk.new(cmb.outputs[0], sp.inputs['Position'])
    rot = attr('rot', 'FLOAT_VECTOR')
    # tumble: rot + (driver.x*spd*0.6 + t*0.5) about x and y
    tm = N.new('ShaderNodeMath'); tm.operation = 'MULTIPLY'; Lk.new(m1.outputs[0], tm.inputs[0]); tm.inputs[1].default_value = 0.35
    tt = N.new('ShaderNodeMath'); tt.operation = 'MULTIPLY_ADD'; Lk.new(dsep.outputs[2], tt.inputs[0]); tt.inputs[1].default_value = 0.25; Lk.new(tm.outputs[0], tt.inputs[2])
    tv = N.new('ShaderNodeCombineXYZ'); Lk.new(tt.outputs[0], tv.inputs[1]); Lk.new(tt.outputs[0], tv.inputs[0])
    va = N.new('ShaderNodeVectorMath'); va.operation = 'ADD'; Lk.new(rot.outputs['Attribute'], va.inputs[0]); Lk.new(tv.outputs[0], va.inputs[1])
    e2r = N.new('FunctionNodeEulerToRotation'); Lk.new(va.outputs[0], e2r.inputs[0])
    sc = attr('scl')
    oi2 = N.new('GeometryNodeObjectInfo'); oi2.inputs['Object'].default_value = inst_me
    iop = N.new('GeometryNodeInstanceOnPoints'); Lk.new(sp.outputs[0], iop.inputs['Points']); Lk.new(oi2.outputs['Geometry'], iop.inputs['Instance'])
    Lk.new(e2r.outputs[0], iop.inputs['Rotation'])
    if cam is not None:   # shrink instances that come within ~2 units of the lens (the camera never passes through a cell)
        co = N.new('GeometryNodeObjectInfo'); co.inputs['Object'].default_value = cam; co.transform_space = 'ORIGINAL'
        so = N.new('ShaderNodeVectorMath'); so.operation = 'SUBTRACT'; Lk.new(co.outputs['Location'], so.inputs[0]); so.inputs[1].default_value = tuple(pts_obj.location)
        dv = N.new('ShaderNodeVectorMath'); dv.operation = 'DISTANCE'; Lk.new(pos.outputs[0], dv.inputs[0]); Lk.new(so.outputs[0], dv.inputs[1])
        mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 1.3; mr.inputs['From Max'].default_value = 3.2; mr.clamp = True
        Lk.new(dv.outputs['Value'], mr.inputs['Value'])
        mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; Lk.new(mr.outputs['Result'], mm.inputs[0]); Lk.new(sc.outputs['Attribute'], mm.inputs[1])
        Lk.new(mm.outputs[0], iop.inputs['Scale'])
    else:
        Lk.new(sc.outputs['Attribute'], iop.inputs['Scale'])
    Lk.new(iop.outputs[0], go.inputs[0])
    md = pts_obj.modifiers.new(name, 'NODES'); md.node_group = ng
    return ng

def make_pts(name, C, O, rows):
    """rows: list of dicts with co, spd, ph, rot, scl, gap"""
    me = bpy.data.meshes.new(name); me.from_pydata([r['co'] for r in rows], [], [])
    for k, t in (('spd', 'FLOAT'), ('ph', 'FLOAT'), ('scl', 'FLOAT'), ('gap', 'FLOAT'), ('rot', 'FLOAT_VECTOR')):
        a = me.attributes.new(k, t, 'POINT')
        for i, r in enumerate(rows):
            v = r.get(k, 0.0)
            if t == 'FLOAT': a.data[i].value = v
            else: a.data[i].vector = v
    o = bpy.data.objects.new(name, me); C.objects.link(o); o.location = O
    return o

def proto(me, C, name):
    o = bpy.data.objects.new(name, me); C.objects.link(o); o.location = (0, 0, -500)
    return o

def build_clot(C, O):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1.0)
    o = bpy.context.object; o.name = 'Clot'
    for c in list(o.users_collection): c.objects.unlink(o)
    C.objects.link(o)
    o.scale = (4.0, R * 1.04, R * 1.04); o.location = O + V((CLOT_X + 3.6, 0, 0))
    tx = bpy.data.textures.new('ClotNoise', 'VORONOI'); tx.noise_scale = 0.35
    d = o.modifiers.new('disp', 'DISPLACE'); d.texture = tx; d.strength = 0.18; d.mid_level = 0.5
    tx2 = bpy.data.textures.new('ClotNoise2', 'CLOUDS'); tx2.noise_scale = 0.5
    d2 = o.modifiers.new('disp2', 'DISPLACE'); d2.texture = tx2; d2.strength = 0.22
    for p in o.data.polygons: p.use_smooth = True
    m = _mat('Art_Clot', '#9c0b22', rough=0.45, coat=0.4, sheen=0.4)
    # glow where the medicine eats the clot (keyed 'Emission Strength' later)
    p = m.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value = (*srgb('#ffb02e'), 1)
    o.data.materials.append(m)
    # shape key: front face eroded (front verts pushed back + down the sides)
    o.shape_key_add(name='Basis'); sk = o.shape_key_add(name='eroded')
    for v in sk.data:
        if v.co.x < 0.2:
            k = (0.2 - v.co.x) / 1.2
            v.co.x = v.co.x + 0.55 * k
            rr = math.hypot(v.co.y, v.co.z)
            if rr > 1e-4:
                s = 1 - 0.35 * k * (1 - min(1, rr))
                v.co.y *= s; v.co.z *= s
    # fibrin strands: wireframe of a coarse icosphere wrapping the clot front
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0)
    f = bpy.context.object; f.name = 'Fibrin'
    for c in list(f.users_collection): c.objects.unlink(f)
    C.objects.link(f)
    bm = bmesh.new(); bm.from_mesh(f.data)
    random.seed(9)
    for v in bm.verts: v.co *= 1.0 + random.uniform(-0.06, 0.1)
    bm.to_mesh(f.data); bm.free()
    f.scale = (4.15, R * 1.06, R * 1.06); f.location = o.location.copy()
    w = f.modifiers.new('wire', 'WIREFRAME'); w.thickness = 0.012; w.use_even_offset = True
    s = f.modifiers.new('sub', 'SUBSURF'); s.levels = 1; s.render_levels = 2
    f.data.materials.append(_mat('Art_Fibrin', '#fff0c8', rough=0.35, coat=0.3, emit=0.4, emit_col='#fff2d0'))
    f.parent = None
    return o, f

def field_ring(C, O, x, name):
    """dashed cyan ring with arrow heads just inside the wall (rotates about the artery axis)"""
    bm = bmesh.new(); n = 12; rr = 2.4
    for k in range(n):
        a0 = 2 * math.pi * k / n; a1 = a0 + 2 * math.pi / n * 0.55
        ret = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.07, radius2=0.07, depth=1.0)
        # bend: build as a short arc by placing a series of spheres instead (cheap and clean)
        bmesh.ops.delete(bm, geom=ret['verts'], context='VERTS')
        steps = 7
        for s in range(steps):
            a = a0 + (a1 - a0) * s / (steps - 1)
            r_ = 0.075 if s < steps - 1 else 0.14
            sph = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=r_)
            for v in sph['verts']: v.co += V((0, rr * math.cos(a), rr * math.sin(a)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); C.objects.link(o); o.location = O + V((x, 0, 0))
    me.materials.append(emit_mat('Art_Field', '#00e5ff', 4.0))
    return o
