# exec'd from film.py: procedural props (spring -> hook with shape keys, fishing line on hooks, fish strips, life ring,
# feather tuft, shark strips, torpedo wake, fireball, smoke, splash sprites, debris) and held-prop helpers.
from c27_props import parent_to_bone, frame_from

M_STEEL = bpy.data.materials.new('SpringSteel'); M_STEEL.use_nodes = True
_p = M_STEEL.node_tree.nodes['Principled BSDF']; _p.inputs['Base Color'].default_value = (0.82, 0.84, 0.86, 1)
_p.inputs['Metallic'].default_value = 1.0; _p.inputs['Roughness'].default_value = 0.18

def poly_curve(name, pts, r, mat, coll_=None):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new(name, cu); (coll_ or C_FX).objects.link(o); cu.materials.append(mat)
    return o

# ---- spring -> straight wire -> J hook (one curve, 3 shape keys). Origin = the pinched end; the wire runs along -Z.
NP = 96
def coil_pts():
    pts = []
    for i in range(NP):
        t = i / (NP - 1); a = t * 2 * math.pi * 8.5
        pts.append((0.0052 * math.cos(a), 0.0052 * math.sin(a), -0.004 - 0.040 * t))
    pts[0] = (0.0, 0.0, 0.0); return pts
def straight_pts():
    return [(0.0006 * math.sin(i * 0.7), 0.0, -0.068 * i / (NP - 1)) for i in range(NP)]
def hook_pts():
    pts = []
    shank = int(NP * 0.62)
    for i in range(shank):   # shank 0 .. -0.046
        pts.append((0.0, 0.0, -0.046 * i / (shank - 1)))
    rest = NP - shank
    for j in range(1, rest + 1):   # J bend: radius 0.010, 200 degrees, ends pointing up (the point)
        th = math.pi * 1.15 * j / rest
        pts.append((0.010 - 0.010 * math.cos(th), 0.0, -0.046 - 0.010 * math.sin(th) + (0.004 * (j / rest) ** 3 if j > rest * 0.85 else 0)))
    return pts
SPRING = poly_curve('Spring', coil_pts(), 0.0014, M_STEEL)
SPRING.shape_key_add(name='Basis')
for nm, fn in (('straight', straight_pts), ('hook', hook_pts)):
    kb = SPRING.shape_key_add(name=nm)
    for i, p in enumerate(fn()): kb.data[i].co = p
SKS = SPRING.data.shape_keys.key_blocks
def spring_shape(f, straight, hookv):
    SKS['straight'].value = straight; SKS['straight'].keyframe_insert('value', frame=f)
    SKS['hook'].value = hookv; SKS['hook'].keyframe_insert('value', frame=f)

# ---- static hook for the line (same J shape, eye at the top)
HOOK = poly_curve('Hook', hook_pts(), 0.0014, M_STEEL)

# ---- fishing line: 2 control points on hook empties (hand end, far end) + a sag point
M_LINE = emit_mat('Line', '#EEF6F8', 0.6)
E_LH = bpy.data.objects.new('LineHand', None); C_FX.objects.link(E_LH); E_LH.empty_display_size = 0.02
E_LE = bpy.data.objects.new('LineEnd', None); C_FX.objects.link(E_LE); E_LE.empty_display_size = 0.02
E_LM = bpy.data.objects.new('LineMid', None); C_FX.objects.link(E_LM); E_LM.empty_display_size = 0.02
LINE = poly_curve('FishLine', [(0, 0, 0)] * 3, 0.0019, M_LINE)
for i, e in enumerate((E_LH, E_LM, E_LE)):
    hk = LINE.modifiers.new('H%d' % i, 'HOOK'); hk.object = e; hk.vertex_indices_set([i])
# the mid point follows the two ends (sag added by keys on its own offset child)
cmid = E_LM.constraints.new('COPY_LOCATION'); cmid.target = E_LH
cmid2 = E_LM.constraints.new('COPY_LOCATION'); cmid2.target = E_LE; cmid2.influence = 0.5
LINE_SAG = bpy.data.objects.new('LineSag', None); C_FX.objects.link(LINE_SAG)
# (sag: the hook modifier of the mid point uses LineMid; a small Z offset is keyed through a Transform constraint)
sag_c = E_LM.constraints.new('TRANSFORM'); sag_c.target = LINE_SAG; sag_c.map_from = 'LOCATION'; sag_c.map_to = 'LOCATION'
sag_c.from_min_z = -1; sag_c.from_max_z = 1; sag_c.to_min_z = -1; sag_c.to_max_z = 1; sag_c.mix_mode = 'ADD'
def line_sag(f, z):
    LINE_SAG.location = (0, 0, z); LINE_SAG.keyframe_insert('location', frame=f)
line_sag(1, 0.0)

# ---- fish strips (salmon pink, glossy wet -> matte dark when dried)
M_STRIP = bpy.data.materials.new('FishStrip'); M_STRIP.use_nodes = True
Ns_ = M_STRIP.node_tree.nodes; Ls_ = M_STRIP.node_tree.links; ps_ = Ns_['Principled BSDF']
sn = Ns_.new('ShaderNodeTexNoise'); sn.inputs['Scale'].default_value = 40; sn.inputs['Detail'].default_value = 6
sr = Ns_.new('ShaderNodeValToRGB'); Ls_.new(sn.outputs['Fac'], sr.inputs['Fac'])
sr.color_ramp.elements[0].color = (*srgb('#E8826A'), 1); sr.color_ramp.elements[1].color = (*srgb('#F6B29A'), 1)
dryc = Ns_.new('ShaderNodeMix'); dryc.data_type = 'RGBA'; dryc.name = 'Dry'
Ls_.new(sr.outputs['Color'], dryc.inputs[6]); dryc.inputs[7].default_value = (*srgb('#8A3E2A'), 1)
Ls_.new(dryc.outputs[2], ps_.inputs['Base Color'])
ps_.inputs['Subsurface Weight'].default_value = 0.3; ps_.inputs['Subsurface Radius'].default_value = (1.0, 0.4, 0.3)
ps_.inputs['Subsurface Scale'].default_value = 0.01
rmix = Ns_.new('ShaderNodeMapRange'); rmix.name = 'DryRough'; rmix.inputs['From Min'].default_value = 0; rmix.inputs['From Max'].default_value = 1
rmix.inputs['To Min'].default_value = 0.18; rmix.inputs['To Max'].default_value = 0.7
Ls_.new(rmix.outputs['Result'], ps_.inputs['Roughness'])
bmp = Ns_.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.4; Ls_.new(sn.outputs['Fac'], bmp.inputs['Height']); Ls_.new(bmp.outputs['Normal'], ps_.inputs['Normal'])
def strip_dry(f, v):
    dryc.inputs['Factor'].default_value = v * 0.75; dryc.inputs['Factor'].keyframe_insert('default_value', frame=f)
    rmix.inputs['Value'].default_value = v; rmix.inputs['Value'].keyframe_insert('default_value', frame=f)
strip_dry(1, 0.0)
def strip_mesh(name, L=0.22, W=0.04, T=0.009, bend=0.03, mat=M_STRIP):
    bm = bmesh.new(); nu, nv = 16, 3
    vs = [[bm.verts.new((-W / 2 + W * j / nv, -L / 2 + L * i / nu, 0)) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv): bm.faces.new((vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]))
    for v in bm.verts:
        y = v.co.y / (L / 2); v.co.z = -bend * y * y + 0.004 * math.sin(v.co.y * 60)
        v.co.x *= (1 - 0.35 * abs(y) ** 2)
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=T)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); C_FX.objects.link(o)
    o.modifiers.new('Sub', 'SUBSURF').levels = 1
    return o

# hanging strip (folded over the line: a long strip bent in an inverted V)
def hang_strip_mesh(name, L=0.30, W=0.04, T=0.008, mat=M_STRIP):
    bm = bmesh.new(); nu, nv = 24, 3
    vs = [[bm.verts.new((-W / 2 + W * j / nv, 0, 0)) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu + 1):
        u = (i / nu) * 2 - 1    # -1..1, fold at 0
        for j in range(nv + 1):
            v = vs[i][j]; d = abs(u) * L / 2
            v.co.y = math.copysign(0.012 * min(1, abs(u) * 6), u) + 0.004 * math.sin(i)
            v.co.z = -d + 0.006 * (1 - min(1, abs(u) * 8))
            v.co.x *= (1 - 0.3 * abs(u) ** 2)
    for i in range(nu):
        for j in range(nv): bm.faces.new((vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=T)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); C_FX.objects.link(o); o.modifiers.new('Sub', 'SUBSURF').levels = 1
    return o

LINE_PTS = [V3(p) for p in sc['line_pts']]
def on_line(u):
    """point on the drying line, u in 0..1 from PostL (+Y) to PostR (-Y), raft space"""
    k = u * (len(LINE_PTS) - 1); i = min(int(k), len(LINE_PTS) - 2); t = k - i
    return LINE_PTS[i] * (1 - t) + LINE_PTS[i + 1] * t

# ---- life ring (red/white torus) + its rope
def life_ring():
    bm = bmesh.new()
    R0, r0, nu, nv = 0.27, 0.06, 48, 16
    vs = []
    for i in range(nu):
        a = 2 * math.pi * i / nu; row = []
        for j in range(nv):
            b = 2 * math.pi * j / nv
            row.append(bm.verts.new(((R0 + r0 * math.cos(b)) * math.cos(a), (R0 + r0 * math.cos(b)) * math.sin(a), r0 * math.sin(b))))
        vs.append(row)
    for i in range(nu):
        for j in range(nv):
            f_ = bm.faces.new((vs[i][j], vs[(i + 1) % nu][j], vs[(i + 1) % nu][(j + 1) % nv], vs[i][(j + 1) % nv]))
            f_.material_index = 0 if (i // 6) % 2 == 0 else 1
    me = bpy.data.meshes.new('LifeRing'); bm.to_mesh(me); bm.free()
    me.materials.append(flat('RingRed', '#E3262B', 0.35)); me.materials.append(flat('RingWhite', '#F3F1EA', 0.4))
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('LifeRing', me); C_FX.objects.link(o)
    return o
RING = life_ring()

# ---- feather tuft (for the catch chain) and dark shark strips
M_FEATH = flat('Feather', '#F2F2EE', 0.6)
def feather(name):
    bm = bmesh.new()
    for k in range(5):
        a = (k - 2) * 0.22
        v0 = bm.verts.new((0, 0, 0)); v1 = bm.verts.new((0.012 * math.sin(a) - 0.004, 0, -0.09 * math.cos(a)))
        v2 = bm.verts.new((0.012 * math.sin(a) + 0.006, 0.002, -0.085 * math.cos(a))); bm.faces.new((v0, v1, v2))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(M_FEATH)
    o = bpy.data.objects.new(name, me); C_FX.objects.link(o); o.modifiers.new('Sol', 'SOLIDIFY').thickness = 0.002
    return o
M_SHSTRIP = M_STRIP.copy(); M_SHSTRIP.name = 'SharkStrip'
_n = M_SHSTRIP.node_tree.nodes; _n['Dry'].inputs[7].default_value = (*srgb('#6E3A30'), 1)
_cr = [n for n in _n if n.type == 'VALTORGB'][0]
_cr.color_ramp.elements[0].color = (*srgb('#C9A493'), 1); _cr.color_ramp.elements[1].color = (*srgb('#E2C3B4'), 1)

# ---- water FX: splash sprite (emissive-white droplets burst), ripple ring
M_SPRAY = bpy.data.materials.new('Spray'); M_SPRAY.use_nodes = True
_sp = M_SPRAY.node_tree.nodes['Principled BSDF']; _sp.inputs['Base Color'].default_value = (0.95, 0.99, 1, 1)
_sp.inputs['Roughness'].default_value = 0.05; _sp.inputs['Transmission Weight'].default_value = 0.6; _sp.inputs['Emission Color'].default_value = (1, 1, 1, 1)
_sp.inputs['Emission Strength'].default_value = 0.4
_drop_me = None
def splash(name, loc, f0, n=26, spread=0.35, up=1.3, dur=26, size=0.012, seed=0):
    """ballistic droplets from loc at f0; each droplet keyed (location + scale), hidden outside its life"""
    global _drop_me
    if _drop_me is None:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
        _drop_me = bpy.data.meshes.new('Drop'); bm.to_mesh(_drop_me); bm.free(); _drop_me.materials.append(M_SPRAY)
        for p in _drop_me.polygons: p.use_smooth = True
    r = random.Random(seed + f0)
    par = bpy.data.objects.new(name, None); C_FX.objects.link(par)
    for k in range(n):
        d = bpy.data.objects.new(f'{name}_{k}', _drop_me); C_FX.objects.link(d); d.parent = par
        a = r.uniform(0, 2 * math.pi); sp_ = r.uniform(0.3, 1.0) * spread; vz = r.uniform(0.5, 1.0) * up
        s = size * r.uniform(0.5, 1.6); fd = int(dur * r.uniform(0.7, 1.0))
        for j in range(0, fd + 1, 3):
            t = j / 60
            d.location = (loc[0] + math.cos(a) * sp_ * t * 3, loc[1] + math.sin(a) * sp_ * t * 3, loc[2] + vz * t * 3 - 4.9 * (t * 3) ** 2 * 0.35)
            d.keyframe_insert('location', frame=f0 + j)
        key_scale(d, f0, s * 0.6); key_scale(d, f0 + fd // 2, s); key_scale(d, f0 + fd, s * 0.2)
        key_hide(d, 1, True); key_hide(d, f0 - 1, True); key_hide(d, f0, False); key_hide(d, f0 + fd + 1, True)
    return par

M_RIP = emit_mat('Ripple', '#E6FBFF', 0.07)
def ripple(name, loc, f0, r1=0.6, dur=40):
    """v202 (director audit): the white ripple rings read as drawn rings round the fish; disabled (the splash stays)"""
    o = bpy.data.objects.new(name, None); C_FX.objects.link(o); return o
def _ripple_v201(name, loc, f0, r1=0.6, dur=40):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.003
    sp = cu.splines.new('POLY'); sp.points.add(48); sp.use_cyclic_u = True
    for i in range(49):
        a = 2 * math.pi * i / 48; sp.points[i].co = (math.cos(a), math.sin(a), 0, 1)
    o = bpy.data.objects.new(name, cu); C_FX.objects.link(o); cu.materials.append(M_RIP)
    o.location = loc
    key_scale(o, f0, (0.05, 0.05, 1)); key_scale(o, f0 + dur, (r1, r1, 1))
    key_hide(o, 1, True); key_hide(o, f0 - 1, True); key_hide(o, f0, False); key_hide(o, f0 + dur, True)
    return o

def wiggle(o, f0, f1, axis=2, amp=12.0, period=10, base=None, step=2, phase=0.0):
    """swim/flap wiggle: keyed oscillation of one rotation axis on top of base (deg tuple)"""
    base = base or tuple(math.degrees(a) for a in o.rotation_euler)
    for f in range(f0, f1 + 1, step):
        r = list(base); r[axis] += amp * math.sin(2 * math.pi * (f - f0) / period + phase)
        o.rotation_euler = [math.radians(a) for a in r]; o.keyframe_insert('rotation_euler', frame=f)

def hold_world(obj, side, frame, W):
    """parent obj to the hand bone keeping world matrix W as evaluated at frame"""
    sc.frame_set(frame)
    S = 'Right' if side == 'R' else 'Left'
    s_ = obj.matrix_world.to_scale()
    parent_to_bone(obj, rig, 'mixamorig:' + S + 'Hand', W @ Matrix.Diagonal((*s_, 1.0)))

def grip_world(side, frame, preset):
    """world grip point and fist axis at frame"""
    sc.frame_set(frame)
    S = 'Right' if side == 'R' else 'Left'
    pb = rig.pose.bones['mixamorig:' + S + 'Hand']; Mh = rig.matrix_world @ pb.matrix
    c, a = gl(side, preset)
    return Mh @ c, (Mh.to_3x3() @ a).normalized(), Mh
print('PROPS_DONE')
