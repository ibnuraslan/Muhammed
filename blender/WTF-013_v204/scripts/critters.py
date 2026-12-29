# exec'd after set.py. Procedural critters at macro scale (enlarged case ~2.6 cm for readability):
# two case-bearing caterpillars (A = hero, B = rival), the orb-weaver spider, a trapped fly, silk-wrapped "previous victims",
# the dry fly whose head A picks up, and the moth that blunders into the web. Everything on the web is parented to WEBROOT.
C_CR = coll('CRITTERS')
def ell(name, r, loc, mat, parent=None, seg=24, rings=16, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1.0, location=(0, 0, 0))
    o = bpy.context.active_object; o.name = name; link_to(o, C_CR); o.scale = r; o.data.materials.append(mat)
    bpy.ops.object.shade_smooth(); o.parent = parent; o.location = loc; o.rotation_euler = rot; return o
def cyl(name, rad, length, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), verts=8):
    """cylinder along local +X starting at the origin"""
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=rad, depth=length, location=(0, 0, 0), rotation=(0, math.radians(90), 0))
    o = bpy.context.active_object; o.name = name; link_to(o, C_CR)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    for v in o.data.vertices: v.co.x += length / 2
    o.data.materials.append(mat); bpy.ops.object.shade_smooth(); o.parent = parent; o.location = loc; o.rotation_euler = rot; return o
def empty(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); C_CR.objects.link(e); e.empty_display_size = 0.003; e.parent = parent; e.location = loc; e.rotation_euler = rot; return e

# ------------------------------------------------------------------ materials
def glossy(name, hexc, rough=0.25, coat=0.6, emit=0.0):
    return mat_basic(name, hexc, rough=rough, coat=coat, emit=emit)
M_BLACKG = glossy('ChitinBlack', '#1A1A1E', 0.22, 0.8)
M_HEADC = glossy('CatHead', '#7A4A1E', 0.3, 0.7)
M_FLYB = glossy('FlyBody', '#4A4F57', 0.35, 0.5)
def eye_mat(name):
    m = mat_basic(name, '#C21E14', rough=0.2, coat=0.9)
    N = m.node_tree.nodes; Lk = m.node_tree.links; vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 3500.0
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*srgb('#7A0D08'), 1); mx.inputs[7].default_value = (*srgb('#E4352A'), 1)
    Lk.new(vo.outputs['Distance'], mx.inputs['Factor']); Lk.new(mx.outputs[2], N['Principled BSDF'].inputs['Base Color'])
    return m
M_EYE = eye_mat('FlyEye')
def wing_mat(name, hexc='#DDE8F0', alpha=0.5, veins='#2B2B30', scale=900.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; Lk = m.node_tree.links
    P = N['Principled BSDF']; P.inputs['Roughness'].default_value = 0.08; P.inputs['Coat Weight'].default_value = 0.6
    P.inputs['Thin Film Thickness'].default_value = 520.0; P.inputs['Thin Film IOR'].default_value = 1.45
    vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = scale
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.06
    Lk.new(vo.outputs['Distance'], mr.inputs['Value'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*srgb(veins), 1); mx.inputs[7].default_value = (*srgb(hexc), 1)
    Lk.new(mr.outputs['Result'], mx.inputs['Factor']); Lk.new(mx.outputs[2], P.inputs['Base Color'])
    tcw = N.new('ShaderNodeTexCoord'); Lk.new(tcw.outputs['Object'], vo.inputs['Vector'])
    P.inputs['Alpha'].default_value = alpha
    return m
M_WING = wing_mat('FlyWing', alpha=0.42, scale=2600.0)
def silk_case_mat(name, base='#CFC6B4', speck='#5B4A38'):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; Lk = m.node_tree.links; P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord')
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900.0; nz.inputs['Detail'].default_value = 8; Lk.new(tc.outputs['Object'], nz.inputs['Vector'])
    vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 1400.0; Lk.new(tc.outputs['Object'], vo.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[0].color = (*srgb(speck), 1)
    cr.color_ramp.elements[1].position = 0.6; cr.color_ramp.elements[1].color = (*srgb(base), 1)
    Lk.new(nz.outputs['Fac'], cr.inputs[0]); Lk.new(cr.outputs['Color'], P.inputs['Base Color'])
    P.inputs['Roughness'].default_value = 0.65; P.inputs['Sheen Weight'].default_value = 0.8; P.inputs['Sheen Tint'].default_value = (1, 1, 1, 1)
    bm = N.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = 0.6; bm.inputs['Distance'].default_value = 0.0004
    Lk.new(vo.outputs['Distance'], bm.inputs['Height']); Lk.new(bm.outputs['Normal'], P.inputs['Normal'])
    e = P.inputs['Emission Color']; e.default_value = (*srgb('#FFF4C2'), 1); P.inputs['Emission Strength'].default_value = 0.0
    return m
M_WRAP = silk_case_mat('Wrap', base='#F4F1EA', speck='#C9C2B4')

def pulse(mat, frames, peak=2.5, col=None):
    """highlight (client style, Dec 28): the subject's OWN OUTLINE glows neon (rim emission from the facing angle), base colours
    unchanged, only while the VO names it: fade in 0.3 s, hold, fade out 0.3 s."""
    nt = mat.node_tree; N = nt.nodes; Lk = nt.links; P = N['Principled BSDF']
    P.inputs['Emission Color'].default_value = (*srgb(col or '#7CF9FF'), 1)
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.3
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.2; Lk.new(lw.outputs['Facing'], pw.inputs[0])
    val = N.new('ShaderNodeValue'); val.name = 'RimAmt'; val.outputs[0].default_value = 0.0
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; Lk.new(pw.outputs[0], mu.inputs[0]); Lk.new(val.outputs[0], mu.inputs[1])
    Lk.new(mu.outputs[0], P.inputs['Emission Strength'])
    o = val.outputs[0]; o.keyframe_insert('default_value', frame=1)
    pk = 10.0 + peak * 5.0
    for f in frames:
        for ff, v in ((f - 9, 0.0), (f + 9, pk), (f + 27, pk), (f + 45, 0.0)):
            o.default_value = v; o.keyframe_insert('default_value', frame=ff)

# ------------------------------------------------------------------ insect parts (decorations)
def part_head(name, parent, s=1.0, eyem=None):
    r = empty(name, parent)
    ell(name + '_c', (0.00095 * s, 0.0009 * s, 0.0008 * s), (0, 0, 0), M_FLYB, r)
    for sd in (-1, 1):
        ell(name + f'_eye{sd}', (0.0008 * s, 0.00062 * s, 0.00085 * s), (0.0002 * s, sd * 0.00065 * s, 0.0001 * s), eyem or M_EYE, r, seg=20, rings=12)
    return r
def part_wing(name, parent, s=1.0, mat=None):
    bpy.ops.mesh.primitive_circle_add(vertices=24, radius=1.0, fill_type='NGON', location=(0, 0, 0)); o = bpy.context.active_object
    o.name = name; link_to(o, C_CR)
    for v in o.data.vertices: v.co.x = (v.co.x + 1.0) * 0.0032 * s; v.co.y *= 0.0012 * s
    o.data.materials.append(mat or M_WING); o.parent = parent; return o
def part_leg(name, parent, s=1.0):
    r = empty(name, parent)
    a = cyl(name + '_1', 0.00017 * s, 0.0021 * s, M_BLACKG, r, rot=(0, 0, 0))
    b = cyl(name + '_2', 0.00014 * s, 0.0024 * s, M_BLACKG, a, loc=(0.0021 * s, 0, 0), rot=(0, math.radians(55), 0))
    c = cyl(name + '_3', 0.00011 * s, 0.0016 * s, M_BLACKG, b, loc=(0.0024 * s, 0, 0), rot=(0, math.radians(-30), 0))
    for k in range(3):   # spines
        cyl(name + f'_sp{k}', 0.00003 * s, 0.0005 * s, M_BLACKG, b, loc=(0.0006 * s * (k + 1), 0, 0), rot=(0, math.radians(-50), 0), verts=4)
    return r

# ------------------------------------------------------------------ case-bearing caterpillar
CASE_L, CASE_R = 0.026, 0.0042
def case_mesh(name, L=CASE_L, R=CASE_R, rings=34, seg=20, seed=0):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); rr = random.Random(seed); rows = []
    for i in range(rings):
        t = i / (rings - 1); x = -L / 2 + L * t
        prof = R * (0.18 + 0.82 * math.sin(math.pi * min(1.0, t * 1.08)) ** 0.55)
        if t > 0.9: prof = max(prof, R * 0.48)        # open front (the head comes out here)
        row = []
        for j in range(seg):
            a = 2 * math.pi * j / seg; w = prof * (1 + 0.08 * math.sin(5 * a + i * 0.9 + seed) + rr.uniform(-0.04, 0.04))
            row.append(bm.verts.new((x, math.cos(a) * w * 0.86, math.sin(a) * w)))
        rows.append(row)
    for i in range(rings - 1):
        for j in range(seg): bm.faces.new((rows[i][j], rows[i][(j + 1) % seg], rows[i + 1][(j + 1) % seg], rows[i + 1][j]))
    bm.faces.new(list(reversed(rows[0])))
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); C_CR.objects.link(o)
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return o
def case_surface(u, phi, L=CASE_L, R=CASE_R):
    """point + outward normal on the case at u in [0,1] (tail->front) and angle phi (0 = +Z top, pi/2 = -Y camera side)"""
    x = -L / 2 + L * u; prof = R * (0.18 + 0.82 * math.sin(math.pi * min(1.0, u * 1.08)) ** 0.55)
    n = V((0, -math.sin(phi) * 0.86, math.cos(phi))).normalized()
    return V((x, -math.sin(phi) * prof * 0.86, math.cos(phi) * prof)), n
def make_cat(tag, seed, wing_mat_, eye_m, deco):
    root = empty(f'Cat{tag}_ROOT', WEBROOT)
    body = empty(f'Cat{tag}_BODY', root, loc=(0, -CASE_R * 0.86 - 0.0002, 0))   # sits on the camera side of the strand
    case = case_mesh(f'Cat{tag}_Case', seed=seed); case.parent = body
    cm = silk_case_mat(f'Case{tag}', base=('#CDBFA6' if tag == 'A' else '#B9A58A')); case.data.materials.append(cm)
    dsp = case.modifiers.new('Lumps', 'DISPLACE'); tx = bpy.data.textures.new(f'lump{tag}', 'CLOUDS'); tx.noise_scale = 0.0025
    dsp.texture = tx; dsp.strength = 0.0005; dsp.texture_coords = 'OBJECT'
    sd = case.modifiers.new('Sub', 'SUBSURF'); sd.levels = 1; sd.render_levels = 1
    # new-silk sleeve at the front (grows on "builds a protective casing")
    slv_piv = empty(f'Cat{tag}_SleevePiv', body, loc=(CASE_L * 0.36, 0, 0))
    slv = case_mesh(f'Cat{tag}_Sleeve', L=0.0075, R=CASE_R * 0.62, rings=10, seg=20, seed=seed + 5); slv.parent = slv_piv
    for v in slv.data.vertices: v.co.x += 0.0075 / 2
    slv.data.materials.append(silk_case_mat(f'Sleeve{tag}', base='#FBF8F0', speck='#E6DFD0'))
    # head (on a pivot at the case mouth): capsule, mandibles, stemmata, 3 pairs of thoracic legs
    hp = empty(f'Cat{tag}_HeadPiv', body, loc=(CASE_L / 2 - 0.0012, 0, 0))
    hx = empty(f'Cat{tag}_HeadX', hp)                               # slides out/in along +X
    head = ell(f'Cat{tag}_Head', (0.0019, 0.0016, 0.0016), (0.0014, 0, 0), M_HEADC, hx)
    ell(f'Cat{tag}_Collar', (0.0016, 0.0019, 0.0019), (0.0, 0, 0), mat_basic(f'Collar{tag}', '#E2C79A', rough=0.5), hx)
    ell(f'Cat{tag}_Face', (0.0006, 0.0011, 0.0010), (0.0029, 0, -0.0002), M_BLACKG, hx)
    mand = []
    for sd_ in (-1, 1):
        m = empty(f'Cat{tag}_Mand{sd_}', hx, loc=(0.0031, sd_ * 0.0004, -0.0006))
        cyl(f'Cat{tag}_MandC{sd_}', 0.00022, 0.0010, M_BLACKG, m, rot=(0, math.radians(30), sd_ * math.radians(-18)), verts=6)
        mand.append((m, sd_))
        for k in range(3):
            ell(f'Cat{tag}_St{sd_}{k}', (0.00018,) * 3, (0.0024 + 0.0003 * k, sd_ * 0.0010, 0.0007 - 0.0002 * k), M_BLACKG, hx, seg=8, rings=6)
        for k in range(3):
            lg = empty(f'Cat{tag}_Leg{sd_}{k}', hx, loc=(-0.0004 - 0.0007 * k, sd_ * 0.0010, -0.0012))
            cyl(f'Cat{tag}_LegC{sd_}{k}', 0.00023, 0.0011, M_HEADC, lg, rot=(0, math.radians(70), sd_ * math.radians(25)), verts=6)
    # decorations
    parts = {'head': [], 'wing': [], 'leg': []}
    rr = random.Random(seed + 11)
    for k, (kind, u, phi, spin) in enumerate(deco):
        pnt, n = case_surface(u, phi)
        if kind == 'head': o = part_head(f'Cat{tag}_pHead{k}', body, 1.0, eye_m)
        elif kind == 'wing': o = part_wing(f'Cat{tag}_pWing{k}', body, rr.uniform(0.9, 1.2), wing_mat_)
        else: o = part_leg(f'Cat{tag}_pLeg{k}', body, rr.uniform(0.9, 1.15))
        q = n.to_track_quat('Z', 'X') @ Euler((0, 0, spin), 'XYZ').to_quaternion()
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q
        o.location = pnt + n * (0.0004 if kind == 'head' else 0.0001)
        if kind == 'wing':   # wings lie on the case, pointing back, slightly lifted
            o.rotation_quaternion = n.to_track_quat('Z', 'X') @ Euler((0, math.radians(-8), spin), 'XYZ').to_quaternion()
        parts[kind].append(o)
    return dict(root=root, body=body, case=case, cmat=cm, sleeve=slv, slv_piv=slv_piv, hp=hp, hx=hx, mand=mand, parts=parts)

PI = math.pi
DECO_A = [('head', 0.30, 0.9, 0.3), ('head', 0.55, -0.2, 1.2), ('head', 0.78, 1.6, 2.0), ('wing', 0.45, 1.3, PI), ('wing', 0.62, 0.3, PI + 0.3),
          ('wing', 0.22, -0.6, PI - 0.2), ('leg', 0.35, 0.0, 0.5), ('leg', 0.68, 1.1, -0.7), ('leg', 0.50, 2.1, 2.2), ('leg', 0.18, 1.5, 1.0),
          ('head', 0.12, 0.4, 0.0), ('leg', 0.85, 0.5, 2.7)]
M_EYE_B = eye_mat('FlyEyeB'); M_EYE_B.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*srgb('#8C2A10'), 1)
M_MOTHW = wing_mat('MothScale', hexc='#C29B62', alpha=1.0, veins='#8A6339', scale=5000.0)
M_MOTHW.node_tree.nodes['Principled BSDF'].inputs['Thin Film Thickness'].default_value = 0.0
M_MOTHW.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.7; M_MOTHW.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value = 0.0
DECO_B = [('wing', 0.40, 1.2, PI), ('wing', 0.62, 0.0, PI + 0.4), ('wing', 0.25, 0.6, PI - 0.3), ('leg', 0.30, 1.8, 0.4), ('leg', 0.52, 0.9, -0.5),
          ('leg', 0.72, 1.4, 2.0), ('leg', 0.45, -0.3, 1.5), ('head', 0.58, 1.6, 0.8), ('head', 0.22, 1.0, 2.1), ('leg', 0.82, 0.2, 2.5)]
CAT_A = make_cat('A', 3, M_WING, M_EYE, DECO_A)
CAT_B = make_cat('B', 9, M_MOTHW, M_EYE_B, DECO_B)
# per-kind pulse materials on A (heads / wings / legs light up on their words)
def remat(objs, base_mat_name, newname):
    nm = bpy.data.materials[base_mat_name].copy(); nm.name = newname
    for o in objs:
        for ob in [o] + list(o.children_recursive):
            if ob.type == 'MESH':
                for i, m in enumerate(ob.data.materials):
                    if m and m.name == base_mat_name: ob.data.materials[i] = nm
    return nm
for o in CAT_A['parts']['head']:          # heads: give them their own eye + body material copies so only A's pulse
    pass
M_PH_EYE = remat(CAT_A['parts']['head'], 'FlyEye', 'A_HeadEye'); M_PH_BODY = remat(CAT_A['parts']['head'], 'FlyBody', 'A_HeadBody')
M_PW = remat(CAT_A['parts']['wing'], 'FlyWing', 'A_Wing'); M_PL = remat(CAT_A['parts']['leg'], 'ChitinBlack', 'A_Leg')

# ------------------------------------------------------------------ spider (garden orb-weaver look: yellow/black abdomen)
def spider_abd_mat():
    m = bpy.data.materials.new('SpiderAbd'); m.use_nodes = True; N = m.node_tree.nodes; Lk = m.node_tree.links; P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); wv = N.new('ShaderNodeTexWave'); wv.bands_direction = 'X'; wv.inputs['Scale'].default_value = 3.2
    wv.inputs['Distortion'].default_value = 3.0; Lk.new(tc.outputs['Generated'], wv.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'
    cr.color_ramp.elements[0].color = (*srgb('#1C1A17'), 1); cr.color_ramp.elements[1].position = 0.55; cr.color_ramp.elements[1].color = (*srgb('#F2C81E'), 1)
    e3 = cr.color_ramp.elements.new(0.82); e3.color = (*srgb('#F7F3E4'), 1)
    Lk.new(wv.outputs['Fac'], cr.inputs[0]); Lk.new(cr.outputs['Color'], P.inputs['Base Color'])
    P.inputs['Roughness'].default_value = 0.35; P.inputs['Coat Weight'].default_value = 0.5; return m
M_SPA = spider_abd_mat(); M_SPC = glossy('SpiderCeph', '#D9CFAE', 0.4, 0.4); M_SPL = glossy('SpiderLeg', '#2A241C', 0.35, 0.5)
M_SPBAND = glossy('SpiderBand', '#E8C640', 0.4, 0.4)
SP_ROOT = empty('Spider_ROOT', WEBROOT)
SP_BODY = empty('Spider_BODY', SP_ROOT, loc=(0, -0.0045, 0))
ell('Spider_Ceph', (0.0042, 0.0026, 0.0034), (0.0, 0, 0), M_SPC, SP_BODY)
ABD = ell('Spider_Abd', (0.0072, 0.0046, 0.0058), (-0.0098, -0.0006, 0), M_SPA, SP_BODY)
for k in range(8):
    a = (k - 3.5) * 0.35
    ell(f'Spider_Eye{k}', (0.00045,) * 3, (0.0040, -0.0016 - 0.0003 * (k % 2), 0.0013 * (k - 3.5) / 3.5), M_BLACKG, SP_BODY, seg=10, rings=8)
for sd in (-1, 1):
    cyl(f'Spider_Fang{sd}', 0.00045, 0.0022, M_SPL, SP_BODY, loc=(0.0038, -0.0003, sd * 0.0009), rot=(0, math.radians(35), 0), verts=8)
SP_LEGS = []
LEG_ANG = [35, 70, 110, 150]          # in-plane angle from the body axis (+X), degrees
for sd in (-1, 1):                    # sd = side in the web plane (+Z / -Z of the body)
    for k, ang in enumerate(LEG_ANG):
        a = math.radians(ang) * sd
        hip = empty(f'Spider_Hip{sd}{k}', SP_BODY, loc=(0.0018 - 0.0010 * k, -0.0004, sd * 0.0022))
        hip.rotation_mode = 'XYZ'; hip.rotation_euler = (0, 0, 0)
        L1 = (0.011 if k in (0, 3) else 0.0085); L2 = L1 * 0.9; L3 = L1 * 0.7
        fem = cyl(f'Spider_Fem{sd}{k}', 0.00055, L1, M_SPL, hip)
        fem.rotation_mode = 'ZYX'; fem.rotation_euler = (0, -a, math.radians(-24))   # rises toward the camera (-Y) ...
        tib = cyl(f'Spider_Tib{sd}{k}', 0.00042, L2, M_SPL, fem, loc=(L1, 0, 0), rot=(0, 0, math.radians(52)))   # ... and back down to the web
        cyl(f'Spider_Band{sd}{k}', 0.00048, L2 * 0.25, M_SPBAND, tib, loc=(L2 * 0.1, 0, 0))
        tar = cyl(f'Spider_Tar{sd}{k}', 0.0003, L3, M_SPL, tib, loc=(L2, 0, 0), rot=(0, 0, math.radians(10)))
        SP_LEGS.append((hip, fem, tib, sd, k))

# ------------------------------------------------------------------ flies: the trapped fly (eaten), the dry victim, wrapped mummies
def make_fly(name, parent, s=1.0, wrapped=0.0, eyem=None):
    r = empty(name, parent)
    th = ell(name + '_Th', (0.0022 * s, 0.0018 * s, 0.0019 * s), (0, 0, 0), M_FLYB, r)
    ab = ell(name + '_Ab', (0.0030 * s, 0.0020 * s, 0.0021 * s), (-0.0040 * s, 0, 0), glossy(name + 'AbM', '#6B6F78', 0.35, 0.5), r)
    hd = part_head(name + '_Hd', r, 1.25 * s, eyem); hd.location = (0.0028 * s, 0, 0)
    wings = []
    for sd in (-1, 1):
        w = part_wing(name + f'_W{sd}', r, 1.3 * s); w.location = (0.0, -0.0012 * s, sd * 0.0006 * s)
        w.rotation_euler = (math.radians(90), math.radians(180 - sd * 25), 0); wings.append(w)
    for sd in (-1, 1):
        for k in range(3):
            lg = part_leg(name + f'_L{sd}{k}', r, 0.85 * s); lg.location = (0.0012 * s - 0.0012 * s * k, 0.0006 * s, sd * 0.0012 * s)
            lg.rotation_euler = (sd * math.radians(70), math.radians(-30), math.radians(-60 + 40 * k))
    if wrapped > 0:
        for k in range(int(10 * wrapped)):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.0026 * s, minor_radius=0.00012, major_segments=24, minor_segments=4)
            t = bpy.context.active_object; t.name = name + f'_wrap{k}'; link_to(t, C_CR); t.data.materials.append(M_SILK); t.parent = r
            t.location = (-0.0055 * s + 0.0011 * s * k, 0, 0); t.rotation_euler = (rnd.uniform(-0.4, 0.4), math.radians(90) + rnd.uniform(-0.4, 0.4), 0)
            t.scale = (0.9, 0.85, 1.0)
    return dict(root=r, ab=ab, wings=wings, head=hd)
FLY1 = make_fly('Fly1', WEBROOT, 1.0, wrapped=0.6)
def mummy(name, loc, rot, s, extra=None):
    r = empty(name, WEBROOT, loc=loc, rot=(0, rot, 0))
    ell(name + '_M', (0.0055 * s, 0.0028 * s, 0.0030 * s), (0, -0.003 * s, 0), M_WRAP, r)
    if extra == 'wing':
        w = part_wing(name + '_w', r, 1.2 * s); w.location = (0.002 * s, -0.004 * s, 0.001 * s); w.rotation_euler = (math.radians(70), 0, math.radians(20))
    elif extra == 'leg':
        lg = part_leg(name + '_l', r, 1.0 * s); lg.location = (0.004 * s, -0.004 * s, 0); lg.rotation_euler = (math.radians(80), 0, math.radians(-20))
    return r
VICTIMS = [mummy('Victim1', (0.030, -0.001, -0.072), 0.4, 1.0, 'wing'), mummy('Victim2', (-0.036, -0.001, -0.074), -0.7, 0.9, 'leg'),
           mummy('Victim3', (0.020, -0.001, -0.098), 1.2, 1.1, None), mummy('Victim4', (-0.040, -0.001, -0.060), 2.0, 0.8, 'wing')]
DRYFLY = make_fly('DryFly', WEBROOT, 0.95, wrapped=0.0, eyem=M_EYE)       # the broken old victim whose head A takes
# the loose head A picks up (two copies: on the strand, carried; the attached copy is part of A's decorations)
LOOSE = part_head('LooseHead', WEBROOT, 1.0)
CARRY = part_head('CarryHead', CAT_A['hx'], 1.0)
ATT = part_head('AttHead', CAT_A['body'], 1.0)

# ------------------------------------------------------------------ moth (flies in, hits the web, stuck)
# v204 (director: no flat toy moth): a noctuid-style moth: real forewing/hindwing outlines, patterned scaled wings (mottled tan,
# wavy cross-lines, kidney spot, dark margin), furry thorax and ringed abdomen (hair particles), feathered antennae, six legs.
MOTH = empty('Moth_ROOT', WEBROOT)
MB = empty('Moth_BODY', MOTH)
def moth_fur_mat(name, base, tip):
    m = mat_basic(name, base, rough=0.85); N = m.node_tree.nodes; Lk = m.node_tree.links; P = N['Principled BSDF']
    P.inputs['Sheen Weight'].default_value = 1.0; P.inputs['Sheen Tint'].default_value = (*srgb(tip), 1)
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2500.0; tc = N.new('ShaderNodeTexCoord'); Lk.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*srgb(base), 1); cr.color_ramp.elements[1].color = (*srgb(tip), 1)
    Lk.new(nz.outputs['Fac'], cr.inputs[0]); Lk.new(cr.outputs['Color'], P.inputs['Base Color'])
    return m
M_FUZZ = moth_fur_mat('MothFuzz', '#7A5C3A', '#C7A777')
M_ABD = moth_fur_mat('MothAbd', '#6E5235', '#B39064')
nt = M_ABD.node_tree; wvA = nt.nodes.new('ShaderNodeTexWave'); wvA.bands_direction = 'X'; wvA.inputs['Scale'].default_value = 1400.0
tcA = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tcA.outputs['Object'], wvA.inputs['Vector'])
mxA = nt.nodes.new('ShaderNodeMix'); mxA.data_type = 'RGBA'; mxA.blend_type = 'MULTIPLY'; mxA.inputs['Factor'].default_value = 0.55
P_ = nt.nodes['Principled BSDF']; src = P_.inputs['Base Color'].links[0].from_socket
nt.links.new(src, mxA.inputs[6]); nt.links.new(wvA.outputs['Color'], mxA.inputs[7]); nt.links.new(mxA.outputs[2], P_.inputs['Base Color'])
def add_fur(ob, count, length, mat):
    ob.data.materials.append(mat)
    ps = ob.modifiers.new('fur', 'PARTICLE_SYSTEM').particle_system; st = ps.settings
    sc_ = sum(ob.scale) / 3.0        # particle hair radius is in the emitter's (scaled) object space; the length is in world units
    st.type = 'HAIR'; st.count = count; st.hair_length = length; st.use_advanced_hair = True
    st.material = len(ob.data.materials); st.root_radius = 1.0; st.tip_radius = 0.1; st.radius_scale = 0.000045 / sc_
    st.child_type = 'INTERPOLATED'; st.child_percent = 3; st.rendered_child_count = 3; st.clump_factor = 0.15; st.roughness_2 = 0.25; st.roughness_endpoint = 0.15
    st.display_step = 2; st.render_step = 3
    return ps
th = ell('Moth_Th', (0.0028, 0.0024, 0.0026), (0, 0, 0), M_FUZZ, MB); add_fur(th, 900, 0.0012, M_FUZZ)
ab = ell('Moth_Ab', (0.0048, 0.0019, 0.0020), (-0.0060, 0.0008, 0), M_ABD, MB); add_fur(ab, 800, 0.0007, M_ABD)
hd = ell('Moth_Hd', (0.0017, 0.0018, 0.0019), (0.0036, 0, 0), M_FUZZ, MB); add_fur(hd, 300, 0.0008, M_FUZZ)
M_MEYE = glossy('MothEye', '#141210', 0.12, 1.0)
for sd in (-1, 1):
    ell(f'Moth_Eye{sd}', (0.0010, 0.0010, 0.0010), (0.0043, -0.0002, sd * 0.0012), M_MEYE, MB, seg=16, rings=10)
# feathered (bipectinate) antennae
M_ANT = mat_basic('MothAnt', '#8C6C45', rough=0.7)
for sd in (-1, 1):
    ar = empty(f'Moth_Ant{sd}', MB, loc=(0.0048, -0.0008, sd * 0.0007), rot=(0, math.radians(-10), math.radians(0)))
    ar.rotation_euler = (0, math.radians(8), sd * math.radians(-32))
    ar.rotation_mode = 'XYZ'
    shaft = cyl(f'Moth_AntS{sd}', 0.00008, 0.0062, M_ANT, ar, verts=6)
    for k in range(16):
        x = 0.0006 + k * 0.00033; ln = 0.00055 * (1.0 - abs(k - 6) / 12.0)
        for bs in (-1, 1):
            cyl(f'Moth_AntB{sd}{k}{bs}', 0.00003, ln * 1.4, M_ANT, ar, loc=(x, 0, 0), rot=(0, 0, math.radians(55) * bs), verts=4)
def catmull(pts, n=6):
    out = []; P = pts + pts[:3]
    for i in range(len(pts)):
        p0, p1, p2, p3 = [V((*P[i + k], 0)) for k in range(4)]
        for t in [j / n for j in range(n)]:
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    return out
LW = 0.0125
FORE = [(0.0008, 0.0), (0.0021, 0.25), (0.0031, 0.55), (0.0037, 0.84), (0.0031, 0.97), (0.0017, 1.0), (-0.0006, 0.93), (-0.0031, 0.79),
        (-0.0046, 0.63), (-0.0043, 0.40), (-0.0031, 0.18), (-0.0012, 0.03)]
HIND = [(-0.0004, 0.0), (-0.0009, 0.30), (-0.0017, 0.58), (-0.0034, 0.72), (-0.0058, 0.69), (-0.0075, 0.55), (-0.0081, 0.35), (-0.0069, 0.15), (-0.0040, 0.03)]
def moth_wing_mat(name, c1, c2, lines, spot, margin):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; Lk = m.node_tree.links; P = N['Principled BSDF']
    P.inputs['Roughness'].default_value = 0.75; P.inputs['Sheen Weight'].default_value = 0.6; P.inputs['Sheen Tint'].default_value = (*srgb(c2), 1)
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); Lk.new(tc.outputs['Object'], sp.inputs[0])
    ay = N.new('ShaderNodeMath'); ay.operation = 'ABSOLUTE'; Lk.new(sp.outputs['Y'], ay.inputs[0])
    sy = N.new('ShaderNodeMath'); sy.operation = 'DIVIDE'; sy.inputs[1].default_value = LW; Lk.new(ay.outputs[0], sy.inputs[0])   # span 0..1
    sx = N.new('ShaderNodeMath'); sx.operation = 'DIVIDE'; sx.inputs[1].default_value = LW; Lk.new(sp.outputs['X'], sx.inputs[0])
    cmb = N.new('ShaderNodeCombineXYZ'); Lk.new(sx.outputs[0], cmb.inputs['X']); Lk.new(sy.outputs[0], cmb.inputs['Y'])
    # mottled scales
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 14.0; nz.inputs['Detail'].default_value = 9.0; nz.inputs['Roughness'].default_value = 0.62
    Lk.new(cmb.outputs[0], nz.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.32; cr.color_ramp.elements[0].color = (*srgb(c1), 1)
    cr.color_ramp.elements[1].position = 0.72; cr.color_ramp.elements[1].color = (*srgb(c2), 1); Lk.new(nz.outputs['Fac'], cr.inputs[0])
    col = cr.outputs['Color']
    # wavy cross-lines along the span
    wv = N.new('ShaderNodeTexWave'); wv.bands_direction = 'Y'; wv.inputs['Scale'].default_value = 0.42; wv.inputs['Distortion'].default_value = 2.2
    wv.inputs['Detail'].default_value = 1.5; wv.inputs['Detail Scale'].default_value = 1.2; Lk.new(cmb.outputs[0], wv.inputs['Vector'])
    lr = N.new('ShaderNodeValToRGB'); lr.color_ramp.elements[0].position = 0.0; lr.color_ramp.elements[0].color = (*srgb('#3A2614'), 1)
    lr.color_ramp.elements[1].position = 0.12; lr.color_ramp.elements[1].color = (1, 1, 1, 1); Lk.new(wv.outputs['Fac'], lr.inputs[0])
    m1 = N.new('ShaderNodeMix'); m1.data_type = 'RGBA'; m1.blend_type = 'MULTIPLY'; m1.inputs['Factor'].default_value = lines
    Lk.new(col, m1.inputs[6]); Lk.new(lr.outputs['Color'], m1.inputs[7]); col = m1.outputs[2]
    # kidney spot (dark ring, pale centre)
    if spot:
        d = N.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'; d.inputs[1].default_value = (-0.05, 0.56, 0); Lk.new(cmb.outputs[0], d.inputs[0])
        kr = N.new('ShaderNodeValToRGB'); E = kr.color_ramp.elements
        E[0].position = 0.0; E[0].color = (*srgb('#D9C29A'), 1); E[1].position = 0.17; E[1].color = (1, 1, 1, 1)
        e2 = E.new(0.07); e2.color = (*srgb('#2E1D10'), 1); e3 = E.new(0.045); e3.color = (*srgb('#E8D7B5'), 1)
        Lk.new(d.outputs['Value'], kr.inputs[0])
        m2 = N.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'MULTIPLY'; m2.inputs['Factor'].default_value = 1.0
        Lk.new(col, m2.inputs[6]); Lk.new(kr.outputs['Color'], m2.inputs[7]); col = m2.outputs[2]
    # dark outer margin + fringe
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.80; mr.inputs['From Max'].default_value = 0.98
    mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 1.0 - margin; Lk.new(sy.outputs[0], mr.inputs['Value'])
    m3 = N.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'
    m4 = N.new('ShaderNodeMix'); m4.data_type = 'RGBA'; m4.blend_type = 'MULTIPLY'; m4.inputs['Factor'].default_value = 1.0
    cm = N.new('ShaderNodeCombineColor'); Lk.new(mr.outputs['Result'], cm.inputs[0]); Lk.new(mr.outputs['Result'], cm.inputs[1]); Lk.new(mr.outputs['Result'], cm.inputs[2])
    Lk.new(col, m4.inputs[6]); Lk.new(cm.outputs[0], m4.inputs[7]); col = m4.outputs[2]
    Lk.new(col, P.inputs['Base Color'])
    bm = N.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = 0.25; bm.inputs['Distance'].default_value = 0.0002
    vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 260.0; Lk.new(cmb.outputs[0], vo.inputs['Vector'])
    Lk.new(vo.outputs['Distance'], bm.inputs['Height']); Lk.new(bm.outputs['Normal'], P.inputs['Normal'])
    return m
M_MOTHFW = moth_wing_mat('MothForewing', '#7E6241', '#C3A272', 0.85, True, 0.45)
M_MOTHHW = moth_wing_mat('MothHindwing', '#9C8463', '#D3BE98', 0.35, False, 0.35)
def wing_mesh(name, pts, sd, mat):
    out = catmull([(x, s * LW) for x, s in pts], 6)
    me = bpy.data.meshes.new(name); me.from_pydata([(p.x, p.y * sd, 0.0) for p in out], [], [list(range(len(out)))] if sd > 0 else [list(reversed(range(len(out))))])
    o = bpy.data.objects.new(name, me); link_to(o, C_CR); o.data.materials.append(mat)
    sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.00008
    return o
MOTH_W = []
for sd in (-1, 1):
    piv = empty(f'Moth_WPiv{sd}', MB, loc=(0.0004, -0.0016, sd * 0.0010))
    for k, (pts, mat, dy) in enumerate(((FORE, M_MOTHFW, -0.00012), (HIND, M_MOTHHW, 0.00010))):
        w = wing_mesh(f'Moth_W{sd}{k}', pts, sd, mat); w.parent = piv; w.rotation_euler = (math.radians(90), 0, 0); w.location = (0, dy, 0)
    MOTH_W.append((piv, sd))
for sd in (-1, 1):
    for k in range(3):
        lg = part_leg(f'Moth_L{sd}{k}', MB, 0.95); lg.location = (0.0016 - 0.0016 * k, 0.0012, sd * 0.0014)
        lg.rotation_euler = (sd * math.radians(-70), math.radians(-25), math.radians(-50 + 45 * k))
print('CRITTERS_DONE')
