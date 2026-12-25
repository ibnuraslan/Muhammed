# exec'd after skel.py. Keyed re-dressing of the one set (frames from the plan):
#   PRESENT f1-1215 | PAST (burning) f1216-1504 | fire out + REBUILD f1505-1690 | SECTION f1690-2106 (+ strata f1842-1973) | PRESENT f2107-
C_PAST = coll('PAST'); C_REB = coll('REBUILD'); C_SEC = coll('SECTION')
F_PAST0, F_PAST1 = 1216, 1504; F_REB0, F_REB1 = 1505, 1690; F_SEC0, F_SEC1 = 1600, 2106; F_RET = 2107   # v202: the section opens at 'survivors rebuilt' (director review)
# ------------------------------------------------------------------ visibility of the present set
STRUCT_F = [bpy.data.objects[o.name] for o in C_FRONT.objects if o.name.split('_')[0] in ('Ground', 'Trench', 'Top', 'Floor', 'Mosaic', 'WallLeft', 'WallRight', 'WallBack', 'Spoil', 'RimWall3', 'RimWall2', 'Loose')]
PROPS_F = [bpy.data.objects[o.name] for o in C_FRONT.objects if o.name not in [x.name for x in STRUCT_F]]
for o in STRUCT_F: show_ranges(o, [(1, F_SEC0 + 14), (F_RET, FEND)])
for o in PROPS_F: show_ranges(o, [(1, F_PAST0 - 1), (F_RET, FEND)])
for o in [bpy.data.objects[n] for n in [x.name for x in C_EVID.all_objects]]: show_ranges(o, [(1, F_PAST0 - 1), (F_RET, FEND)])
for o in (OB['FindsCrate'], OB['CrateLogo'], OB['Bucket']): show_ranges(o, [(1, F_PAST0 - 1), (F_RET, FEND)])
show_ranges(JAR_F, [(1, F_SEC0 + 14), (F_RET, FEND)])
show_ranges(mound, [(1, 262), (F_RET, FEND)])
mound.location.z = -0.80; mound.keyframe_insert('location', index=2, frame=F_RET - 1)
mound.location.z = 0.0; mound.keyframe_insert('location', index=2, frame=F_RET)
for fc in iter_fcurves(mound.animation_data.action):
    for k in fc.keyframe_points:
        if k.co[0] >= F_RET - 1: k.interpolation = 'CONSTANT'
# lid: present keys are set in cast.py; past/section = closed on the jar (half lid in the section)
LID_B = lathe('Lid_Back', [(0.001, 0), (0.46, 0), (0.465, 0.035), (0.42, 0.055), (0.08, 0.075), (0.07, 0.12), (0.001, 0.13)], 0, math.pi, 24, C_SEC, [M_CLAY, M_CLAY_CUT])
LID_B.location = (0, 0, JH)

# ------------------------------------------------------------------ PAST: tall walls (painted plaster, sooty), beam, fire, smoke, embers, ash, footprints
M_PL_SOOT = M_STONE_SOOT
PW = []
PW += box_split('PastWallB_a', -2.15, -0.55, 1.22, 1.50, 1.05, 3.0, M_PL_SOOT)
PW += box_split('PastWallB_b', 0.45, 2.15, 1.22, 1.50, 1.05, 3.0, M_PL_SOOT)
PW += box_split('PastWallB_c', -0.55, 0.45, 1.22, 1.50, 2.35, 3.0, M_PL_SOOT)     # opening (window/door) -0.55..0.45 between 1.05 and 2.35
PW += box_split('PastWallL', -2.20, -1.92, -1.55, 1.22, 0.80, 3.0, M_PL_SOOT)
PW += box_split('PastWallR', 1.92, 2.20, -0.9, 1.22, 1.0, 3.0, M_PL_SOOT)
M_CHW = mat_basic('CharredWood', '#2A1A12', rough=0.8)
DEB = []
for i, (x, y, a_, l_) in enumerate([(-1.55, 0.95, 20, 0.9), (-1.45, 0.85, -35, 0.7), (-1.65, 0.80, 75, 0.6)]):
    d_ = box(f'PastDebris_{i}', -l_ / 2, l_ / 2, -0.06, 0.06, 0.0, 0.11, M_CHW, C_PAST, 0.01)
    d_.location = (x, y, 0.02 + 0.08 * i); d_.rotation_euler = (0, math.radians(6 * i), math.radians(a_)); DEB.append(d_)
for o in PW + DEB:
    link_to(o, C_PAST) if o.users_collection[0] not in (C_FRONT,) else None
    show_ranges(o, [(F_PAST0, 1630)])
# walls drop to ruin height in the rebuild (f1600-1630): slide down into the ground
for o in PW:
    for f, z in ((1600, 0.0), (1630, -2.2)):
        o.location.z = z; o.keyframe_insert('location', index=2, frame=f)
# ash floor in the past: grey noise-masked layer
M_ASHF = bpy.data.materials.new('AshFloor'); M_ASHF.use_nodes = True; Na = M_ASHF.node_tree.nodes; La = M_ASHF.node_tree.links
Pa = Na['Principled BSDF']; Pa.inputs['Base Color'].default_value = (*srgb('#5E5A56'), 1); Pa.inputs['Roughness'].default_value = 0.95
tca = Na.new('ShaderNodeTexCoord'); nza = Na.new('ShaderNodeTexNoise'); nza.inputs['Scale'].default_value = 2.5; nza.inputs['Detail'].default_value = 6
La.new(tca.outputs['Object'], nza.inputs['Vector'])
cra = Na.new('ShaderNodeValToRGB'); cra.color_ramp.elements[0].position = 0.55; cra.color_ramp.elements[1].position = 0.62
La.new(nza.outputs['Fac'], cra.inputs[0]); La.new(cra.outputs['Color'], Pa.inputs['Alpha'])
ashf = box('PastAshFloor', TX0 + 0.3, TX1 - 0.3, -1.5, 1.2, 0.013, 0.016, M_ASHF, C_PAST)
show_ranges(ashf, [(F_PAST0, 1600)])
# ash footprints (sandal prints) from the opening to the jar base, and a scrape on the rim
M_FOOT = mat_basic('Footprint', '#3E3A37', rough=0.95)
FOOTPRINTS = []
path = [V((-0.05, 1.05, 0)), V((-0.25, 0.95, 0)), V((-0.42, 0.78, 0)), V((-0.55, 0.58, 0)), V((-0.66, 0.36, 0)), V((-0.70, 0.12, 0))]
for i, p in enumerate(path):
    nxt = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]; yaw = math.atan2(nxt.y, nxt.x)
    side = V((-math.sin(yaw), math.cos(yaw), 0)) * (0.07 if i % 2 else -0.07)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.5, depth=0.004, location=p + side + V((0, 0, 0.018)))
    fp = bpy.context.object; fp.name = f'Footprint_{i}'; fp.scale = (0.13, 0.05, 1); fp.rotation_euler.z = yaw
    link_to(fp, C_PAST); fp.data.materials.append(M_FOOT); FOOTPRINTS.append(fp)
    show_ranges(fp, [(F_PAST0, 1600)])
# fire: emissive flame cards (animated 4D noise), flickering lights
def flame_mat(name, seed):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    out = N['Material Output']
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['UV'], sx.inputs[0])
    nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 4
    nz.inputs['Distortion'].default_value = 1.2; nz.name = 'FN'
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0, 1.0, 0.6); L.new(tc.outputs['UV'], mp.inputs['Vector']); L.new(mp.outputs[0], nz.inputs['Vector'])
    nz.inputs['W'].default_value = seed
    nz.inputs['W'].keyframe_insert('default_value', frame=1)
    nz.inputs['W'].default_value = seed + 40.0; nz.inputs['W'].keyframe_insert('default_value', frame=FEND)
    for fc in iter_fcurves(m.node_tree.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    # vertical falloff (flame shape): 1 at the bottom -> 0 at the top, narrowed toward the sides
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L.new(sx.outputs['Z'], inv.inputs[1])
    cx = N.new('ShaderNodeMath'); cx.operation = 'SUBTRACT'; L.new(sx.outputs['X'], cx.inputs[0]); cx.inputs[1].default_value = 0.5
    ax_ = N.new('ShaderNodeMath'); ax_.operation = 'ABSOLUTE'; L.new(cx.outputs[0], ax_.inputs[0])
    sd = N.new('ShaderNodeMath'); sd.operation = 'MULTIPLY_ADD'; L.new(ax_.outputs[0], sd.inputs[0]); sd.inputs[1].default_value = -1.7; sd.inputs[2].default_value = 0.95
    sh = N.new('ShaderNodeMath'); sh.operation = 'MULTIPLY'; L.new(inv.outputs[0], sh.inputs[0]); L.new(sd.outputs[0], sh.inputs[1])
    mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; L.new(sh.outputs[0], mm.inputs[0]); L.new(nz.outputs['Fac'], mm.inputs[1])
    cr = N.new('ShaderNodeValToRGB'); E = cr.color_ramp.elements
    E[0].position = 0.22; E[0].color = (*srgb('#E85A0A'), 1); E[1].position = 0.50; E[1].color = (*srgb('#FFD34A'), 1)
    e = E.new(0.34); e.color = (*srgb('#FF9A1E'), 1)
    L.new(mm.outputs[0], cr.inputs[0])
    em = N.new('ShaderNodeEmission'); L.new(cr.outputs['Color'], em.inputs['Color']); em.inputs['Strength'].default_value = 1.6; em.name = 'FE'
    tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
    ga = N.new('ShaderNodeMapRange'); L.new(mm.outputs[0], ga.inputs['Value']); ga.inputs['From Min'].default_value = 0.20; ga.inputs['From Max'].default_value = 0.34
    ga.clamp = True
    L.new(ga.outputs['Result'], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
    return m
FLAMES = []
def flame(name, loc, w, h, yaw, seed):
    m = flame_mat(name + '_m', seed)
    for k in range(2):
        bpy.ops.mesh.primitive_plane_add(size=1, location=loc + V((0, 0, h / 2)))
        o = bpy.context.object; o.name = f'{name}_{k}'; o.scale = (w, 1, h); o.rotation_euler = (math.radians(90), 0, math.radians(yaw + 90 * k))
        link_to(o, C_PAST); o.data.materials.append(m); o.visible_shadow = False; FLAMES.append(o)
        show_ranges(o, [(F_PAST0, 1580)])
        for f, s in ((F_PAST0, 0.6), (1335, 1.0), (1400, 1.2), (1505, 1.1), (1575, 0.05)):
            o.scale = (w * s, 1, h * s); o.keyframe_insert('scale', frame=f)
flame('FlameDoor', V((-0.05, 1.36, 1.05)), 1.1, 1.5, 0, 1.0)
flame('FlameWallL', V((-2.06, 0.3, 0.80)), 1.2, 1.3, 90, 7.0)
flame('FlameWallL2', V((-2.06, -0.8, 0.80)), 0.7, 0.7, 90, 13.0)
flame('FlameBeam', V((-1.55, 0.95, 0.15)), 0.9, 1.1, 30, 21.0)
flame('FlameWallR', V((2.06, 0.55, 1.0)), 1.1, 1.2, 90, 33.0)
FIRE_L = []
for i, p in enumerate([V((-0.05, 1.1, 1.5)), V((-1.8, 0.2, 1.1)), V((1.8, 0.6, 1.3)), V((-1.4, 0.8, 0.5))]):
    l = light(f'FireLight_{i}', 'POINT', p, (0, 0, 0), 0.0, '#FF8A30', size=0.3, coll_=C_PAST); FIRE_L.append(l)
    r_ = random.Random(100 + i)
    l.data.energy = 0.0; l.data.keyframe_insert('energy', frame=F_PAST0 - 1)
    for f in range(F_PAST0, 1580, 4):
        base = 220 if f < 1335 else 380
        if f > 1505: base *= max(0.0, 1 - (f - 1505) / 70.0)
        l.data.energy = base * (0.75 + 0.5 * r_.random()); l.data.keyframe_insert('energy', frame=f)
    l.data.energy = 0.0; l.data.keyframe_insert('energy', frame=1580)
# sun warmer + a touch lower during the fire (still bright: aqua sky key + warm fire fill)
for f, e, c in ((F_PAST0 - 1, 4.2, '#FFE6C2'), (F_PAST0, 3.2, '#FFC890'), (1505, 3.2, '#FFC890'), (1575, 4.2, '#FFE6C2')):
    SUN.data.energy = e; SUN.data.color = srgb(c); SUN.data.keyframe_insert('energy', frame=f); SUN.data.keyframe_insert('color', frame=f)
for fc in iter_fcurves(SUN.data.animation_data.action):
    for k in fc.keyframe_points:
        if k.co[0] in (F_PAST0 - 1, F_PAST0): k.interpolation = 'CONSTANT'
# smoke: soft grey alpha cards rising behind the walls (no volumes)
M_SMOKE = bpy.data.materials.new('Smoke'); M_SMOKE.use_nodes = True; Ns = M_SMOKE.node_tree.nodes; Ls = M_SMOKE.node_tree.links
for n in list(Ns):
    if n.type == 'BSDF_PRINCIPLED': Ns.remove(n)
tcs = Ns.new('ShaderNodeTexCoord'); nzs = Ns.new('ShaderNodeTexNoise'); nzs.inputs['Scale'].default_value = 2.2; nzs.inputs['Detail'].default_value = 5
Ls.new(tcs.outputs['UV'], nzs.inputs['Vector'])
grd = Ns.new('ShaderNodeTexGradient'); grd.gradient_type = 'SPHERICAL'; mps = Ns.new('ShaderNodeMapping'); mps.inputs['Location'].default_value = (-1.0, -1.0, 0.0); mps.inputs['Scale'].default_value = (2.0, 2.0, 1.0)
Ls.new(tcs.outputs['UV'], mps.inputs['Vector']); Ls.new(mps.outputs[0], grd.inputs['Vector'])
mls = Ns.new('ShaderNodeMath'); mls.operation = 'MULTIPLY'; Ls.new(nzs.outputs['Fac'], mls.inputs[0]); Ls.new(grd.outputs['Fac'], mls.inputs[1])
mls2 = Ns.new('ShaderNodeMath'); mls2.operation = 'MULTIPLY'; Ls.new(mls.outputs[0], mls2.inputs[0]); mls2.inputs[1].default_value = 1.1; mls2.use_clamp = True
dif = Ns.new('ShaderNodeBsdfDiffuse'); dif.inputs['Color'].default_value = (*srgb('#8C8580'), 1)
trs = Ns.new('ShaderNodeBsdfTransparent'); mxs = Ns.new('ShaderNodeMixShader')
Ls.new(mls2.outputs[0], mxs.inputs[0]); Ls.new(trs.outputs[0], mxs.inputs[1]); Ls.new(dif.outputs[0], mxs.inputs[2]); Ls.new(mxs.outputs[0], Ns['Material Output'].inputs['Surface'])
# embers: small emissive particles rising over the trench
M_EMB = emit_mat('Ember', '#FFB040', 25.0)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.008, location=(0, 0, -5)); ember = bpy.context.object; ember.name = 'EmberInst'
ember.data.materials.append(M_EMB); link_to(ember, C_PAST); ember.hide_render = True
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0.3, 0.3)); emi = bpy.context.object; emi.name = 'EmberEmitter'; emi.scale = (4.0, 2.6, 1)
link_to(emi, C_PAST); emi.hide_render = True
ps = emi.modifiers.new('Embers', 'PARTICLE_SYSTEM').particle_system; pst = ps.settings
pst.count = 500; pst.frame_start = F_PAST0 - 60; pst.frame_end = 1560; pst.lifetime = 110; pst.emit_from = 'FACE'
pst.normal_factor = 0.6; pst.factor_random = 0.4; pst.effector_weights.gravity = -0.03
pst.render_type = 'OBJECT'; pst.instance_object = ember; pst.particle_size = 1.0; pst.size_random = 0.6; pst.use_rotations = False
pst.display_method = 'DOT'
emi.show_instancer_for_render = False
# the jar in the past: intact (front half on), lid closed; the lid seam is a device target
for f in (F_PAST0 - 1,):
    pass
LID.location = (0, 0, JH); LID.rotation_euler = (0, 0, 0)
LID.keyframe_insert('location', frame=F_PAST0); LID.keyframe_insert('rotation_euler', frame=F_PAST0)
show_ranges(LID, [(1, F_SEC0 + 14), (F_RET, FEND)])
show_ranges(LID_B, [(F_SEC0, F_SEC1)])

# ------------------------------------------------------------------ REBUILD (f1600-1690): soil fill rises over the jar, tiles slide in, new wall courses
FILL_TOP = GZ - 0.06
fill_b = box('Fill_B', TX0, TX1, 0, TY1, 0.0, FILL_TOP, M_SOIL, C_REB)
bo = fill_b.modifiers.new('JarCavity', 'BOOLEAN'); bo.object = JAR_SOLID; bo.operation = 'DIFFERENCE'; bo.solver = 'EXACT'
vl.update(); bpy.context.view_layer.objects.active = fill_b
with bpy.context.temp_override(object=fill_b, active_object=fill_b):
    bpy.ops.object.modifier_apply(modifier='JarCavity')
show_ranges(fill_b, [(1700, F_SEC1)])            # static final fill (same as v201 from f1700 on)
# v202: the fill goes in as 4 soil layers seen in the section (each cut around the jar, settling in place), f1606-1699
FILL_SLABS = []
zs = [0.0, 0.40, 0.80, 1.20, FILL_TOP]
for i in range(4):
    sl = box(f'FillLayer_{i}', TX0, TX1, 0, TY1, zs[i], zs[i + 1], M_SOIL, C_REB)
    for cut in ([JAR_SOLID] + ([LID] if i == 3 else [])):
        m_ = sl.modifiers.new('Cut', 'BOOLEAN'); m_.object = cut; m_.operation = 'DIFFERENCE'; m_.solver = 'EXACT'
        vl.update(); bpy.context.view_layer.objects.active = sl
        with bpy.context.temp_override(object=sl, active_object=sl):
            bpy.ops.object.modifier_apply(modifier='Cut')
    fa = 1606 + 9 * i
    for f, dz in ((fa, -0.14), (fa + 5, 0.01), (fa + 7, 0.0)):       # v203: rises from below (no dark underside on show)
        sl.location.z = dz; sl.keyframe_insert('location', index=2, frame=f)
    sl.location.y = 0.004                                            # 4 mm behind the cut: no coplanar overlap with the layer below
    show_ranges(sl, [(fa, 1699)]); FILL_SLABS.append(sl)
TILES = []
NR = 6; tw = (TX1 - TX0) / 8
for r_ in range(NR):
    y0 = TY0 + (TY1 - TY0) * r_ / NR; y1 = TY0 + (TY1 - TY0) * (r_ + 1) / NR
    fa = 1645 + r_ * 7
    if y1 <= 0: continue                         # v202: only the rows behind the cut (the front half is gone by now)
    for cpart in box_split(f'TileRow{r_}', TX0, TX1, max(y0, 0.0), y1, FILL_TOP, GZ + 0.005, M_TILE, 0.004):
        link_to(cpart, C_REB); TILES.append(cpart)
        for f, dx in ((fa, -5.5), (fa + 8, 0.25), (fa + 12, 0.0)):
            cpart.location.x = dx; cpart.keyframe_insert('location', index=0, frame=f)
        show_ranges(cpart, [(fa, F_SEC0 + 14 if cpart.name.endswith('_F') else F_SEC1)])
NEWW = []
for k in range(3):
    for j in range(6):
        x0 = TX0 + (TX1 - TX0) * j / 6 + (0.18 if k % 2 else 0)
        x1 = min(TX1, x0 + (TX1 - TX0) / 6 - 0.01)
        b = box(f'NewCourse_{k}_{j}', x0, x1, TY1 - 0.05, TY1 + 0.25, GZ + k * 0.22, GZ + (k + 1) * 0.22 - 0.01, M_STONE, C_REB, 0.012)
        fa = 1648 + k * 12 + j * 2
        for f, dz in ((fa, 0.30), (fa + 5, -0.015), (fa + 8, 0.0)):
            b.location.z = dz; b.keyframe_insert('location', index=2, frame=f)
        show_ranges(b, [(fa, F_SEC1)]); NEWW.append(b)

# ------------------------------------------------------------------ SECTION: strata stacking on top (f1842-1973)
STRATA = []
for i, (hexc, fa) in enumerate([('#A8794F', 1850), ('#C9A27A', 1890), ('#7E6A45', 1930)]):
    m = pbr(f'Strata{i}', os.path.join(PH, 'brown_mud_dry' if i != 1 else 'dirt_floor'), scale=0.7, tint=hexc, tint_fac=0.6, bump=0.4, coord='Object', bright=1.2)
    z0 = GZ + 0.006 + i * 0.26
    s_ = box(f'Stratum_{i}', -7, 7, 0, 7, z0, z0 + 0.25, m, C_SEC)
    s_.data.update()
    for f, dz in ((fa, -0.25), (fa + 10, 0.015), (fa + 14, 0.0)):        # grows up out of the layer below (no underside on show)
        s_.location.z = dz; s_.keyframe_insert('location', index=2, frame=f)
    # v202: 4 mm behind the cut while rising (no coplanar overlap with the face below = no black band), flush once settled
    s_.location.y = 0.004; s_.keyframe_insert('location', index=1, frame=fa)
    s_.location.y = 0.004; s_.keyframe_insert('location', index=1, frame=fa + 14)
    s_.location.y = 0.0; s_.keyframe_insert('location', index=1, frame=fa + 15)
    for fc in iter_fcurves(s_.animation_data.action):
        if fc.data_path == 'location' and fc.array_index == 1:
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    show_ranges(s_, [(fa, F_SEC1)]); STRATA.append(s_)
# section base: excavated pit floor far below, in front of the cut, so the dropping front half never reveals empty sky
base = box('Section_Base', -12, 12, -14, 0, -2.5, -2.4, M_SOIL, C_SEC)
show_ranges(base, [(F_SEC0, F_SEC1)])
base_w = box('Section_BaseWall', -12, 12, -14.1, -14, -2.5, GZ, M_SOIL, C_SEC)
show_ranges(base_w, [(F_SEC0, F_SEC1)])
for o in (base, base_w):     # v202: camera-only (no bounce light/shadow on the section face; matches the helper-rendered section frames)
    o.visible_diffuse = o.visible_glossy = o.visible_transmission = o.visible_volume_scatter = o.visible_shadow = False
# sun sweeps (time-lapse) during the strata
for f, a in ((1842, -35), (1973, 325)):
    SUN.rotation_euler.z = math.radians(a); SUN.keyframe_insert('rotation_euler', index=2, frame=f)
# section reveal device: the whole front half drops away (f1690-1704) instead of popping; it is back (un-dropped) at F_RET
DROP = STRUCT_F + [JAR_F, LID]
for o in DROP:
    def zat(f):
        ad = o.animation_data
        if ad and ad.action:
            for fc in iter_fcurves(ad.action):
                if fc.data_path == 'location' and fc.array_index == 2: return fc.evaluate(f)
        return o.location.z
    z0 = zat(F_SEC0)
    for f, z in ((F_SEC0, z0), (F_SEC0 + 14, z0 - 3.2), (F_RET - 1, z0 - 3.2)):
        o.location.z = z; o.keyframe_insert('location', index=2, frame=f)
    o.location.z = zat(1); o.keyframe_insert('location', index=2, frame=F_RET)
    for fc in iter_fcurves(o.animation_data.action):
        if fc.data_path == 'location' and fc.array_index == 2:
            for k in fc.keyframe_points:
                if k.co[0] in (F_RET - 1,): k.interpolation = 'CONSTANT'
                if k.co[0] == F_SEC0: k.interpolation = 'CUBIC' if False else 'BEZIER'
# a fallen rubble block in the past (the 'hiding' eye level, S8)
rub = box('PastRubble', -1.25, -0.45, -2.05, -1.70, 0.0, 0.42, M_STONE_SOOT, C_PAST, 0.03)
rub.rotation_euler.z = math.radians(8); show_ranges(rub, [(F_PAST0, 1600)])
# v203: the jar interior reads in the close section shots (no near-black cavity), ramped in/out inside the re-rendered window
for f, e in ((1690, JARIN.data.energy), (1712, 110.0), (2098, 110.0), (2106, JARIN.data.energy)):     # v204: lit through the whole section push
    JARIN.data.energy = e; JARIN.data.keyframe_insert('energy', frame=f)
JARIN.data.energy = 9.0
print('STORY_DONE')
