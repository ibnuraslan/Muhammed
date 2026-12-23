# exec'd from film_growth.py: S06 longitudinal cross-section of the graft, S12 sap pulses, S13 root cutaway set,
# S18 old T-scar on the trunk, logo crate.
C_SEC = coll('SECTION')
M_CYAN = emit_mat('NeonCyan', '#38E8F0', 9.0)
M_CYAN_SOFT = emit_mat('NeonCyanSoft', '#5FE0E8', 4.0)

# ---------------- S06 cross-section: the branch cut lengthwise through the graft (plane holds the axis and the bud)
T1 = D1.cross(N1).normalized()
sec_frame = bpy.data.objects.new('SecFrame', None); C_SEC.objects.link(sec_frame)
Msf = Matrix((N1, T1, D1)).transposed().to_4x4(); Msf.translation = G1; sec_frame.matrix_world = Msf
def section_mat(name, frame_obj, r):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; p = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); tc.object = frame_obj
    sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sp.inputs['Vector'])
    x2 = N.new('ShaderNodeMath'); x2.operation = 'MULTIPLY'; L.new(sp.outputs['X'], x2.inputs[0]); L.new(sp.outputs['X'], x2.inputs[1])
    y2 = N.new('ShaderNodeMath'); y2.operation = 'MULTIPLY'; L.new(sp.outputs['Y'], y2.inputs[0]); L.new(sp.outputs['Y'], y2.inputs[1])
    ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'; L.new(x2.outputs[0], ad.inputs[0]); L.new(y2.outputs[0], ad.inputs[1])
    rho = N.new('ShaderNodeMath'); rho.operation = 'SQRT'; L.new(ad.outputs[0], rho.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = r
    L.new(rho.outputs[0], mr.inputs['Value'])
    cr = N.new('ShaderNodeValToRGB'); L.new(mr.outputs['Result'], cr.inputs['Fac']); E = cr.color_ramp.elements
    E[0].position = 0.0; E[0].color = (*srgb('#B98A52'), 1)       # heartwood
    E[1].position = 0.70; E[1].color = (*srgb('#E8D7A6'), 1)      # sapwood
    for pos, col in ((0.80, '#E2D49A'), (0.83, '#7DC24A'), (0.87, '#5FA83A'), (0.89, '#6B4A32'), (1.0, '#4A3424')):
        e = E.new(pos); e.color = (*srgb(col), 1)
    rings = N.new('ShaderNodeMath'); rings.operation = 'SINE'
    sc_ = N.new('ShaderNodeMath'); sc_.operation = 'MULTIPLY'; sc_.inputs[1].default_value = 1400; L.new(rho.outputs[0], sc_.inputs[0])
    L.new(sc_.outputs[0], rings.inputs[0])
    rr = N.new('ShaderNodeMapRange'); rr.inputs['From Min'].default_value = -1; rr.inputs['From Max'].default_value = 1
    rr.inputs['To Min'].default_value = 0.88; rr.inputs['To Max'].default_value = 1.0; L.new(rings.outputs[0], rr.inputs['Value'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    L.new(cr.outputs['Color'], mx.inputs[6]); L.new(rr.outputs['Result'], mx.inputs[7])
    # longitudinal grain
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60; nz.inputs['Detail'].default_value = 4
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (30, 30, 0.6); L.new(tc.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs[0], nz.inputs['Vector'])
    gr = N.new('ShaderNodeMapRange'); gr.inputs['To Min'].default_value = 0.85; gr.inputs['To Max'].default_value = 1.05; L.new(nz.outputs['Fac'], gr.inputs['Value'])
    mx2 = N.new('ShaderNodeMix'); mx2.data_type = 'RGBA'; mx2.blend_type = 'MULTIPLY'; mx2.inputs['Factor'].default_value = 1.0
    L.new(mx.outputs[2], mx2.inputs[6]); L.new(gr.outputs['Result'], mx2.inputs[7]); L.new(mx2.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.35; p.inputs['Coat Weight'].default_value = 0.4
    return m
M_SECTION = section_mat('SectionWood', sec_frame, R1)

def mesh_copy_of(o, name):
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev); ob = bpy.data.objects.new(name, me); C_SEC.objects.link(ob)
    ob.matrix_world = o.matrix_world.copy(); return ob
cut_branch = mesh_copy_of(PB, 'PlumBranchCut')
cutter_me = bpy.data.meshes.new('Cutter'); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(cutter_me); bm.free()
cutter = bpy.data.objects.new('Cutter', cutter_me); C_SEC.objects.link(cutter); cutter_me.materials.append(M_SECTION)
# TRANSVERSE cut at the graft: everything of the branch beyond G1 (tip side) is removed, the face looks toward the tip
Mc = Matrix((N1, T1, D1)).transposed().to_4x4(); Mc.translation = G1 + D1 * 1.0
cutter.matrix_world = Mc @ Matrix.Diagonal((0.4, 0.4, 2.0, 1))
cutter.hide_render = True; cutter.hide_viewport = True
cut_branch.data.materials.append(M_SECTION)
bo = cut_branch.modifiers.new('Cut', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cutter; bo.solver = 'EXACT'
try: bo.material_mode = 'TRANSFER'
except Exception: pass
bud_cut = mesh_copy_of(BUD, 'BudCut'); bud_cut.matrix_world = SEAT1
bo2 = bud_cut.modifiers.new('Cut', 'BOOLEAN'); bo2.operation = 'DIFFERENCE'; bo2.object = cutter; bo2.solver = 'EXACT'
budb_cut = mesh_copy_of(BUDB, 'BudCutBud'); budb_cut.matrix_world = SEAT1 @ Matrix.Translation((0.001, 0, 0.0005))
# swap visibility during S06 (camera pushed into the bark at 573, back out at 719)
for o in (cut_branch, bud_cut, budb_cut):
    key_hide(o, 1, True); key_hide(o, 573, False); key_hide(o, 720, True)
for o in (PB, BUD, BUDB, TAPE1, SH1['branch']):
    key_hide(o, 573, True); key_hide(o, 720, False)
key_hide(BUD, 1, True); key_hide(BUD, 229, False); key_hide(BUDB, 1, True); key_hide(BUDB, 229, False)
for o in (BUD, BUDB): key_hide(o, 573, True); key_hide(o, 720, False)
key_hide(TAPE1, 1, True); key_hide(TAPE1, 463, False); key_hide(TAPE1, 573, True); key_hide(TAPE1, 720, False)
for o in PLUMS: key_hide(o, 1, False); key_hide(o, 573, True); key_hide(o, 720, False)
for o in list(CUT1[:2]) + [ob for ob in bpy.data.objects if ob.name.startswith('Sap')]:
    key_hide(o, 573, True); key_hide(o, 720, False)
# glowing veins on the section face: cambium of the bud shield joins the branch cambium (grow 596-626, pulse on "fused")
def vein(name, pts, w=0.00045, mat=M_CYAN):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = w; cu.bevel_resolution = 2
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new(name, cu); C_SEC.objects.link(o); cu.materials.append(mat); cu.bevel_factor_mapping_end = 'SPLINE'
    return o
VEINS = []
FACE0 = G1 + D1 * 0.0008
rc = R1 * 0.83
ang0 = 0.0   # N1 direction = where the bud sits
for k in range(5):     # from the bud shield's cambium inward to the branch's cambium ring
    a_ = ang0 + (k - 2) * 0.09
    dirv = N1 * math.cos(a_) + T1 * math.sin(a_)
    pts = [FACE0 + dirv * (R1 + 0.0004 - (R1 + 0.0004 - rc) * u) for u in [j / 10 for j in range(11)]]
    VEINS.append(vein('Vein%d' % k, pts, 0.00045))
for k in range(2):     # along the cambium ring both ways from the junction
    sgn = 1 if k else -1
    pts = [FACE0 + (N1 * math.cos(sgn * t) + T1 * math.sin(sgn * t)) * rc for t in [j / 24 * math.pi for j in range(25)]]
    VEINS.append(vein('VeinRing%d' % k, pts, 0.0005))
for k, v in enumerate(VEINS):
    v.data.bevel_factor_end = 0.0; v.data.keyframe_insert('bevel_factor_end', frame=1); v.data.keyframe_insert('bevel_factor_end', frame=596 + k * 2)
    v.data.bevel_factor_end = 1.0; v.data.keyframe_insert('bevel_factor_end', frame=622 + k)
    key_hide(v, 1, True); key_hide(v, 595, False); key_hide(v, 720, True)
em = M_CYAN.node_tree.nodes['E'].inputs['Strength']
for f, val in ((1, 6.0), (624, 6.0), (628, 22.0), (636, 9.0), (660, 7.0), (664, 16.0), (672, 7.0)):
    em.default_value = val; em.keyframe_insert('default_value', frame=f)

# ---------------- S12 sap pulses: bright segments travel from the branches down into the one trunk
def trunk_line(x_off, z_top):
    pts = []
    for k in range(12):
        z = z_top - (z_top - 0.05) * k / 11
        loc, nrm, ob = ray_surface((x_off, -2.0, z), (0, 1, 0))
        if loc is None: loc = Vector((x_off, -0.25, z))
        pts.append(loc + (nrm or Vector((0, -1, 0))) * 0.006)
    return pts
PULSES = []
for k, (o, x_off) in enumerate(((PB, 0.05), (bpy.data.objects['BranchB'], -0.07), (bpy.data.objects['BranchC'], 0.12))):
    bp = [o.matrix_world @ p.co for p in o.data.splines[0].bezier_points][::-1]
    rr = [p.radius for p in o.data.splines[0].bezier_points][::-1]
    pts = [p + Vector((0.3, -1, 0.7)).normalized() * (r + 0.003) for p, r in zip(bp, rr)]   # on the bark, branch tip -> trunk
    cu = bpy.data.curves.new('Pulse%d' % k, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.006; cu.bevel_resolution = 2
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    po = bpy.data.objects.new('Pulse%d' % k, cu); C_FX.objects.link(po); cu.materials.append(M_CYAN)
    cu.bevel_factor_mapping_start = 'SPLINE'; cu.bevel_factor_mapping_end = 'SPLINE'
    for (f0, f1) in ((1372 + k * 14, 1440 + k * 14), (1440 + k * 12, 1510 + k * 10)):
        for f, a in ((f0, 0.0), (f1, 1.0)):
            cu.bevel_factor_start = max(0.0, a - 0.12); cu.bevel_factor_end = min(1.0, a + 0.001 + (0.0 if a == 0 else 0))
            cu.bevel_factor_end = a if a > 0 else 0.0001
            cu.keyframe_insert('bevel_factor_start', frame=f); cu.keyframe_insert('bevel_factor_end', frame=f)
    key_hide(po, 1, True); key_hide(po, 1370, False); key_hide(po, 1526, True)
    PULSES.append(po)

# ---------------- S13 root cutaway set (off at x=+60): same tree, soil block with a section face, glowing root network
CX = Vector((60.0, 0.0, 0.0))
C_RT = C_CUT
ht2 = bpy.data.objects.new('HeroTreeCut', None); ht2.instance_type = 'COLLECTION'; ht2.instance_collection = bpy.data.collections['TreeAsset']
ht2.location = CX; ht2.rotation_euler = (0, 0, math.pi); C_RT.objects.link(ht2)
M_SOIL = bpy.data.materials.new('SoilSection'); M_SOIL.use_nodes = True
N = M_SOIL.node_tree.nodes; L = M_SOIL.node_tree.links; p = N['Principled BSDF']
tc = N.new('ShaderNodeTexCoord'); spz = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], spz.inputs['Vector'])
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 14; nz.inputs['Detail'].default_value = 8; L.new(tc.outputs['Object'], nz.inputs['Vector'])
vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 22; L.new(tc.outputs['Object'], vo.inputs['Vector'])
ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; L.new(nz.outputs['Fac'], ad.inputs[0]); ad.inputs[1].default_value = 0.25; L.new(spz.outputs['Z'], ad.inputs[2])
cr = N.new('ShaderNodeValToRGB'); L.new(ad.outputs[0], cr.inputs['Fac']); E = cr.color_ramp.elements
E[0].position = 0.0; E[0].color = (*srgb('#4A3626'), 1); E[1].position = 1.0; E[1].color = (*srgb('#2A1E16'), 1)
for pos, col in ((0.55, '#6B4E36'), (0.78, '#3A2A1E'), (0.9, '#2E2218')):
    e = E.new(pos); e.color = (*srgb(col), 1)
mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1.6; mr.inputs['From Max'].default_value = 0.0
mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = 1.0
L.new(ad.outputs[0], mr.inputs['Value']); L.new(mr.outputs['Result'], cr.inputs['Fac'])
st = N.new('ShaderNodeMath'); st.operation = 'LESS_THAN'; L.new(vo.outputs['Distance'], st.inputs[0]); st.inputs[1].default_value = 0.05
mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(st.outputs[0], mx.inputs['Factor']); L.new(cr.outputs['Color'], mx.inputs[6])
mx.inputs[7].default_value = (*srgb('#4E4236'), 1); L.new(mx.outputs[2], p.inputs['Base Color']); p.inputs['Roughness'].default_value = 0.95
bpn = N.new('ShaderNodeBump'); bpn.inputs['Strength'].default_value = 0.6; L.new(nz.outputs['Fac'], bpn.inputs['Height']); L.new(bpn.outputs['Normal'], p.inputs['Normal'])
SEC_Y = -0.30
def box(name, mn, mx_, mat):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C_RT.objects.link(o)
    o.location = CX + (Vector(mn) + Vector(mx_)) / 2; o.scale = Vector(mx_) - Vector(mn); me.materials.append(mat); return o
box('SoilBlock', (-3.2, SEC_Y, -2.2), (3.2, 4.0, -0.002), M_SOIL)
box('PitFloor', (-3.2, -4.0, -2.3), (3.2, SEC_Y, -2.2), M_SOIL)
for sx in (-1, 1): box('PitWall%d' % sx, (sx * 3.2 - 0.1, -4.0, -2.3), (sx * 3.2 + 0.1, SEC_Y, 0.0), M_SOIL)
bpy.ops.mesh.primitive_plane_add(size=1, location=CX + Vector((0, 4.0 + SEC_Y, 0))); gtop = bpy.context.object; gtop.name = 'CutTopGround'
gtop.scale = (30, 8.6, 1); link(gtop, C_RT); gtop.data.materials.append(bpy.data.materials['Ground'])
gtop.location = CX + Vector((0, SEC_Y + 4.3, 0))
# grass on the top ground right up to the section edge
scat = bpy.data.objects['ScatterCore'].copy(); scat.data = bpy.data.objects['ScatterCore'].data.copy(); C_RT.objects.link(scat)
scat.name = 'CutScatter'; scat.location = CX + Vector((0, SEC_Y + 2.1, 0)); scat.scale = (0.45, 0.36, 1)
for k, (dx, dy) in enumerate(((-4.5, 3.4), (4.2, 3.8), (-8.6, 8.0), (8.8, 7.6), (0.4, 9.0), (-2.5, 14), (3.0, 13.5))):
    t = bpy.data.objects.new('CutOrch%d' % k, None); t.instance_type = 'COLLECTION'; t.instance_collection = bpy.data.collections['TreeAsset']
    t.location = CX + Vector((dx, dy, 0)); t.rotation_euler = (0, 0, rnd.uniform(0, 6.28)); C_RT.objects.link(t)
# root network drawn on the section face (bark-brown roots, each with a cyan glow copy that lights tip -> base)
M_ROOT = bpy.data.materials.new('RootBark'); M_ROOT.use_nodes = True
pr = M_ROOT.node_tree.nodes['Principled BSDF']; pr.inputs['Base Color'].default_value = (*srgb('#6A4A34'), 1); pr.inputs['Roughness'].default_value = 0.8
RG = random.Random(5); ROOTS = []
M_ROOTGLOW = emit_mat('RootGlow', '#1E9FB0', 1.6)
def grow_root(p, d, length, rad, depth):
    pts = [p]; q = p.copy(); dd = d.copy()
    nseg = 8
    for i in range(nseg):
        dd = (dd + Vector((RG.uniform(-0.35, 0.35), 0, RG.uniform(-0.25, 0.1)))).normalized(); dd.y = 0; dd.normalize()
        q = q + dd * (length / nseg); q.z = min(q.z, -0.04); q.x = max(-2.9, min(2.9, q.x)); q.z = max(q.z, -2.0); pts.append(q.copy())
    ROOTS.append((pts, rad))
    if depth < 3:
        for j in range(2 if depth < 2 else 3):
            k = RG.randint(3, nseg - 1); nd = (dd + Vector((RG.uniform(-1, 1), 0, RG.uniform(-0.8, 0.2)))).normalized(); nd.y = 0; nd.normalize()
            grow_root(pts[k], nd, length * 0.6, rad * 0.55, depth + 1)
for k, ang in enumerate((-150, -125, -100, -80, -55, -30)):
    a = math.radians(ang); grow_root(Vector((0.12 * math.cos(a), 0, -0.05)), Vector((math.cos(a), 0, math.sin(a))), 1.2, 0.035, 0)
ROOT_GLOW = []
for i, (pts, rad) in enumerate(ROOTS):
    wp = [CX + Vector((p.x, SEC_Y - 0.004, p.z)) for p in pts]
    cu = bpy.data.curves.new('Root%d' % i, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1.0; cu.bevel_resolution = 3
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(wp) - 1)
    for j, p in enumerate(wp):
        bp = sp.bezier_points[j]; bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'; bp.radius = rad * (1 - 0.75 * j / (len(wp) - 1))
    ro = bpy.data.objects.new('Root%d' % i, cu); C_RT.objects.link(ro); cu.materials.append(M_ROOT)
    g = ro.copy(); g.data = cu.copy(); g.name = 'RootGlow%d' % i; C_RT.objects.link(g); g.data.materials[0] = M_ROOTGLOW
    for j, bp in enumerate(g.data.splines[0].bezier_points): bp.radius *= 1.12
    sp2 = g.data.splines[0]
    g.data.bevel_factor_mapping_start = 'SPLINE'; g.data.bevel_factor_mapping_end = 'SPLINE'
    # tips light first (start factor sweeps 1 -> 0 toward the trunk), from 1540
    fs = 1540 + int(6 * (len(ROOTS) - i) / len(ROOTS) * 3)
    g.data.bevel_factor_start = 1.0; g.data.keyframe_insert('bevel_factor_start', frame=1); g.data.keyframe_insert('bevel_factor_start', frame=fs)
    g.data.bevel_factor_start = 0.0; g.data.keyframe_insert('bevel_factor_start', frame=fs + 22)
    g.pass_index = 0; ROOT_GLOW.append(g)
print('ROOTS', len(ROOTS))
# root pulses rising into the trunk (two waves)
for k in range(5):
    pts, rad = ROOTS[k * 3 % len(ROOTS)]
    wp = [CX + Vector((p.x, SEC_Y - 0.02, p.z)) for p in pts][::-1] + [CX + Vector((0.0, SEC_Y - 0.02, -0.04))]
    cu = bpy.data.curves.new('RootPulse%d' % k, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.012
    sp = cu.splines.new('POLY'); sp.points.add(len(wp) - 1)
    for j, p in enumerate(wp): sp.points[j].co = (*p, 1)
    po = bpy.data.objects.new('RootPulse%d' % k, cu); C_RT.objects.link(po); cu.materials.append(M_CYAN)
    cu.bevel_factor_mapping_start = 'SPLINE'; cu.bevel_factor_mapping_end = 'SPLINE'
    key_hide(po, 1, True); key_hide(po, 1586, False); key_hide(po, 1656, True)
    for f, a in ((1588 + k * 7, 0.0), (1650 + k * 5, 1.0)):
        cu.bevel_factor_start = max(0.0, a - 0.15); cu.bevel_factor_end = max(0.0001, a); cu.keyframe_insert('bevel_factor_start', frame=f); cu.keyframe_insert('bevel_factor_end', frame=f)

# ---------------- S18: an old healed T-scar on the trunk (the loop back to frame 1), and the logo crate
SCAR_P, SCAR_N, _ = ray_surface((1.0, -1.1, 1.05), (-0.75, 1.0, 0.0))
if SCAR_P is None: SCAR_P, SCAR_N = Vector((0.2, -0.2, 1.08)), Vector((0, -1, 0))
up = Vector((0, 0, 1)); tt = SCAR_N.cross(up).normalized()
M_SCAR = bpy.data.materials.new('Scar'); M_SCAR.use_nodes = True
ps_ = M_SCAR.node_tree.nodes['Principled BSDF']; ps_.inputs['Base Color'].default_value = (*srgb('#8A7454'), 1); ps_.inputs['Roughness'].default_value = 0.7
for nm, a, b in (('ScarV', SCAR_P + up * 0.02, SCAR_P - up * 0.03), ('ScarH', SCAR_P + up * 0.02 - tt * 0.015, SCAR_P + up * 0.02 + tt * 0.015)):
    cu = bpy.data.curves.new(nm, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0025
    sp = cu.splines.new('POLY'); sp.points.add(1); sp.points[0].co = (*a, 1); sp.points[1].co = (*b, 1)
    o = bpy.data.objects.new(nm, cu); C_FX.objects.link(o); cu.materials.append(M_SCAR)
print('SCAR', SCAR_P, SCAR_N)
crate = bpy.data.objects.get('Crate2')
crate.location = (1.3, -0.85, 0); crate.rotation_euler = (0, 0, 0.45)
logo_img = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'brand', 'DaKrasFilms_logo_white.png'))
M_LOGO = bpy.data.materials.new('LogoStamp'); M_LOGO.use_nodes = True; N = M_LOGO.node_tree.nodes; L = M_LOGO.node_tree.links
ti = N.new('ShaderNodeTexImage'); ti.image = logo_img; pl = N['Principled BSDF']
L.new(ti.outputs['Color'], pl.inputs['Base Color']); L.new(ti.outputs['Alpha'], pl.inputs['Alpha']); pl.inputs['Roughness'].default_value = 0.8
aspect = logo_img.size[0] / max(1, logo_img.size[1])
bpy.ops.mesh.primitive_plane_add(size=1); lg = bpy.context.object; lg.name = 'LogoStamp'; link(lg, C_FX)
lg.data.materials.append(M_LOGO)
lg.rotation_euler = (math.radians(90), 0, 0.45); lg.scale = (0.46, 0.46 / aspect, 1)
lg.location = Vector((1.3, -0.85, 0.17)) + Matrix.Rotation(0.45, 3, 'Z') @ Vector((0, -(0.41 * 0.9 / 2 + 0.003), 0))
print('LOGO aspect', aspect)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'film_devices.py')).read())
