"""WTF-005 micro world: Volvox colonies (mother -> 8 daughters -> granddaughters) in bright cyan water.
Colony = pivot empty (spin) + translucent gel shell + somatic cell mesh. The mother's rupture: shell tear (material threshold read from
the object's custom property 'tear', keyed) along 8 petal seams + rim flare shape key; cells in bands fly off via staged shape keys."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
from slib import *
V = Vector
GOLD = math.pi * (3 - math.sqrt(5))

def fib(n):
    out = []
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n; r = math.sqrt(1 - z * z); a = GOLD * i
        out.append(V((r * math.cos(a), r * math.sin(a), z)))
    return out

def shell_mat(name, tint, rim_col, alpha=0.18, rim=1.6, tear=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    out = N['Material Output']
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (*srgb(tint), 1)
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.12
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    # body: mostly see-through, glossy at grazing angles
    mx = N.new('ShaderNodeMixShader'); L.new(lw.outputs['Fresnel'], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2])
    # faint gel body colour (diffuse) so the sphere reads as a solid jelly ball
    df = N.new('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value = (*srgb(tint), 1)
    mb = N.new('ShaderNodeMixShader'); mb.inputs[0].default_value = alpha; L.new(mx.outputs[0], mb.inputs[1]); L.new(df.outputs[0], mb.inputs[2])
    # rim glow
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; L.new(lw.outputs['Facing'], pw.inputs[0]); pw.inputs[1].default_value = 3.0
    em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (*srgb(rim_col), 1)
    ms = N.new('ShaderNodeMath'); ms.operation = 'MULTIPLY'; L.new(pw.outputs[0], ms.inputs[0]); ms.inputs[1].default_value = rim
    # neon outline on demand (v202, director audit): object custom property 'glow' (0..1, keyed) adds a strong rim in the
    # colony's own rim colour: strength += glow * 7 * facing^2
    ga = N.new('ShaderNodeAttribute'); ga.attribute_type = 'OBJECT'; ga.attribute_name = 'glow'
    p2 = N.new('ShaderNodeMath'); p2.operation = 'POWER'; L.new(lw.outputs['Facing'], p2.inputs[0]); p2.inputs[1].default_value = 2.0
    gm = N.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'; L.new(ga.outputs['Fac'], gm.inputs[0]); gm.inputs[1].default_value = 7.0
    gm2 = N.new('ShaderNodeMath'); gm2.operation = 'MULTIPLY'; L.new(gm.outputs[0], gm2.inputs[0]); L.new(p2.outputs[0], gm2.inputs[1])
    tot = N.new('ShaderNodeMath'); tot.operation = 'ADD'; L.new(ms.outputs[0], tot.inputs[0]); L.new(gm2.outputs[0], tot.inputs[1])
    L.new(tot.outputs[0], em.inputs['Strength'])
    ad = N.new('ShaderNodeAddShader'); L.new(mb.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1])
    final = ad.outputs[0]
    if tear:
        # cut where (z_local > thr + 0.18*|cos(4*az)|): an 8-petal star opening around the local +Z pole
        tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
        nrm = N.new('ShaderNodeVectorMath'); nrm.operation = 'NORMALIZE'; L.new(tc.outputs['Object'], nrm.inputs[0])
        sn = N.new('ShaderNodeSeparateXYZ'); L.new(nrm.outputs[0], sn.inputs[0])
        at = N.new('ShaderNodeMath'); at.operation = 'ARCTAN2'; L.new(sep.outputs['Y'], at.inputs[0]); L.new(sep.outputs['X'], at.inputs[1])
        m4 = N.new('ShaderNodeMath'); m4.operation = 'MULTIPLY'; L.new(at.outputs[0], m4.inputs[0]); m4.inputs[1].default_value = 4.0
        cs = N.new('ShaderNodeMath'); cs.operation = 'COSINE'; L.new(m4.outputs[0], cs.inputs[0])
        ab = N.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L.new(cs.outputs[0], ab.inputs[0])
        k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; L.new(ab.outputs[0], k.inputs[0]); k.inputs[1].default_value = 0.22
        attr = N.new('ShaderNodeAttribute'); attr.attribute_type = 'OBJECT'; attr.attribute_name = 'tear'
        th = N.new('ShaderNodeMath'); th.operation = 'ADD'; L.new(attr.outputs['Fac'], th.inputs[0]); L.new(k.outputs[0], th.inputs[1])
        gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; L.new(sn.outputs['Z'], gt.inputs[0]); L.new(th.outputs[0], gt.inputs[1])
        tr2 = N.new('ShaderNodeBsdfTransparent')
        mc = N.new('ShaderNodeMixShader'); L.new(gt.outputs[0], mc.inputs[0]); L.new(final, mc.inputs[1]); L.new(tr2.outputs[0], mc.inputs[2])
        final = mc.outputs[0]
    L.new(final, out.inputs[0])
    m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else None
    return m

def cell_mat(name, hexc, emit=0.35, tear=False):
    m = mat_basic(name, hexc, rough=0.25)
    P = m.node_tree.nodes['Principled BSDF']
    P.inputs['Emission Color'].default_value = (*srgb(hexc), 1); P.inputs['Emission Strength'].default_value = emit
    P.inputs['Coat Weight'].default_value = 0.4
    return m

def sphere_mesh(name, r, seg=48, ring=24, C=None, mat=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=r)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); C.objects.link(o)
    if mat: me.materials.append(mat)
    return o

def cells_mesh(name, R, n, cr, C, mat, jitter=0.0, seed=1):
    """n small cells (icospheres) on a sphere of radius R. Returns the object and per-cell (centre dir, vertex index range)."""
    random.seed(seed)
    me = bpy.data.meshes.new(name); bm = bmesh.new(); info = []
    tmp = bmesh.new(); bmesh.ops.create_icosphere(tmp, subdivisions=1, radius=cr); base = [v.co.copy() for v in tmp.verts]
    faces = [[v.index for v in f.verts] for f in tmp.faces]; tmp.free()
    for d in fib(n):
        dd = (d + V((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * jitter).normalized()
        c = dd * R; s = random.uniform(0.85, 1.15)
        i0 = len(bm.verts)
        vs = [bm.verts.new(c + b * s) for b in base]
        for f in faces: bm.faces.new([vs[i] for i in f])
        info.append((dd, c, i0, i0 + len(base)))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); C.objects.link(o); me.materials.append(mat)
    return o, info

def colony(name, R, ncells, cr, C, shell_m, cell_m, parent=None, seed=1):
    piv = bpy.data.objects.new(name, None); C.objects.link(piv); piv.empty_display_size = R
    if parent: piv.parent = parent
    sh = sphere_mesh(name + '_Shell', R, C=C, mat=shell_m); sh.parent = piv
    ce, info = cells_mesh(name + '_Cells', R * 1.0, ncells, cr, C, cell_m, jitter=0.004, seed=seed); ce.parent = piv
    return piv, sh, ce, info

def key_scale(o, f, s):
    o.scale = (s, s, s); o.keyframe_insert('scale', frame=f)

def key_loc(o, f, loc):
    o.location = loc; o.keyframe_insert('location', frame=f)

def spin(o, f0, f1, axis, deg_per_s, fps=60, ease_end=None):
    """continuous rotation about a local axis (quaternion keys every 30 frames)."""
    o.rotation_mode = 'QUATERNION'; ang = 0.0; ax = V(axis).normalized()
    f = f0
    while True:
        rate = deg_per_s
        if ease_end and f > ease_end[0]:
            t = min(1, (f - ease_end[0]) / max(1, ease_end[1] - ease_end[0])); rate = deg_per_s * (1 - t)
        o.rotation_quaternion = Quaternion(ax, math.radians(ang)); o.keyframe_insert('rotation_quaternion', frame=f)
        if f >= f1: break
        nf = min(f1, f + 30); ang += rate * (nf - f) / fps; f = nf
    for fc in iter_fcurves(o.animation_data.action):
        if fc.data_path == 'rotation_quaternion':
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'

def background(C, center, seed=3, n_far=26):
    """cyan water dome + soft drifting colonies + motes."""
    random.seed(seed)
    m = bpy.data.materials.new('Water_Dome'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); nm = N.new('ShaderNodeVectorMath'); nm.operation = 'NORMALIZE'
    L.new(tc.outputs['Object'], nm.inputs[0]); L.new(nm.outputs[0], sep.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); L.new(sep.outputs['Z'], ramp.inputs[0])
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (*srgb('#1f8fb0'), 1)
    ramp.color_ramp.elements[1].position = 1.0; ramp.color_ramp.elements[1].color = (*srgb('#9be6ee'), 1)
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.5; nz.inputs['Detail'].default_value = 3
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    mixc = N.new('ShaderNodeMix'); mixc.data_type = 'RGBA'; mixc.blend_type = 'SOFT_LIGHT'; mixc.inputs['Factor'].default_value = 0.35
    L.new(ramp.outputs[0], mixc.inputs[6]); L.new(nz.outputs['Color'], mixc.inputs[7])
    em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0; L.new(mixc.outputs[2], em.inputs[0])
    L.new(em.outputs[0], N['Material Output'].inputs[0])
    dome = sphere_mesh('Water_Dome', 40, 64, 32, C, m); dome.location = center
    for p in dome.data.polygons: p.flip()
    dome.visible_shadow = False
    # distant colonies (simple, soft): a green ball with a cell texture
    fm = cell_mat('FarColony', '#58c94a', emit=0.6)
    far = []
    for i in range(n_far):
        d = V((random.uniform(-1, 1), random.uniform(0.2, 1), random.uniform(-0.6, 0.8))).normalized()
        dist = random.uniform(7, 22); r = random.uniform(0.35, 1.0)
        o = sphere_mesh(f'FarColony{i}', r, 24, 12, C, fm); o.location = V(center) + d * dist
        far.append(o)
        # drift
        o.keyframe_insert('location', frame=1)
        o.location = o.location + V((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-0.5, 0.5))) * 0.8
        o.keyframe_insert('location', frame=1800)
        for fc in iter_fcurves(o.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    # motes
    mm = emit_mat('Mote', '#e8fbff', 2.0)
    me = bpy.data.meshes.new('Motes'); bm = bmesh.new()
    for i in range(260):
        c = V(center) + V((random.uniform(-6, 6), random.uniform(-6, 9), random.uniform(-5, 5)))
        r = random.uniform(0.006, 0.02)
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=Matrix.Translation(c))
    bm.to_mesh(me); bm.free(); mo = bpy.data.objects.new('Motes', me); C.objects.link(mo); me.materials.append(mm)
    mo.keyframe_insert('location', frame=1); mo.location = (0.4, -0.3, 0.6); mo.keyframe_insert('location', frame=1800)
    for fc in iter_fcurves(mo.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    return dome
