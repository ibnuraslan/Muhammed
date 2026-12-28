# exec'd from film_props.py: highlight devices (3D rings/lines, HUD counters and chips, glowing curb numbers),
# compositor outlines/fills by object index, the grade.
vl = bpy.context.view_layer
vl.use_pass_object_index = True
LIME, PINK, CYAN, RED, CREAM = '#B6FF3A', '#FF5FB0', '#38E8F0', '#FF3A3A', '#FFF2C0'

def pop(o, f_in, dur=8, f_out=None, s1=1.0, over=1.15):
    vis(o, [(f_in, f_out or FEND)])
    o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=f_in)
    o.scale = (s1 * over,) * 3; o.keyframe_insert('scale', frame=f_in + int(dur * 0.65))
    o.scale = (s1,) * 3; o.keyframe_insert('scale', frame=f_in + dur)
    if f_out:
        o.keyframe_insert('scale', frame=f_out - 6); o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=f_out)

def ring(name, loc, normal, radius, col, f_in, f_out, minor=0.006):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = minor; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(48); sp.use_cyclic_u = True
    for i in range(49):
        a = 2 * math.pi * i / 48; sp.points[i].co = (radius * math.cos(a), radius * math.sin(a), 0, 1)
    o = bpy.data.objects.new(name, cu); C_DEV.objects.link(o); cu.materials.append(emit_mat(name + '_M', col, 8.0))
    o.location = loc; o.rotation_euler = V(normal).to_track_quat('Z', 'Y').to_euler()
    o.visible_shadow = False   # devices never cast shadows (a ring's shadow on his cheek read as a ghost face)
    pop(o, f_in, 7, f_out=f_out, over=1.2); return o

def line3d(name, pts, col, width, f0, f1, f_out=None, strength=6.0):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = width; cu.bevel_resolution = 2
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new(name, cu); C_DEV.objects.link(o); cu.materials.append(emit_mat(name + '_M', col, strength))
    cu.bevel_factor_mapping_end = 'SPLINE'; o.visible_shadow = False
    cu.bevel_factor_end = 0.0; cu.keyframe_insert('bevel_factor_end', frame=f0)
    cu.bevel_factor_end = 1.0; cu.keyframe_insert('bevel_factor_end', frame=f1)
    vis(o, [(f0, f_out or FEND)]); return o

# S02: lime measure line races along the sidewalk to the far end, "?" flag pops there
line3d('MeasureLine', [(0.35, 0.0, 0.03), (0.35, END, 0.03)], LIME, 0.05, 128, 172, 193, 8.0)
qm = bpy.data.curves.new('QFlag', 'FONT'); qm.body = '?'; qm.font = FONT; qm.size = 22; qm.align_x = 'CENTER'; qm.extrude = 0.6
qo = bpy.data.objects.new('QFlag', qm); C_DEV.objects.link(qo); qm.materials.append(emit_mat('QFlag_M', LIME, 6.0))
qo.visible_shadow = False; qo.location = (0.35, END, 4.0); qo.rotation_euler = (math.radians(90), 0, 0)   # faces -Y: reads from the start of the bridge
pop(qo, 168, 8, f_out=193)
# S05: cyan bracket head-to-toe beside him; S07: lime ring at the heels on line 1; S09: ring on his ear
# director audit (v206): the glowing cyan head-to-toe bracket is removed; the marks are the painted '0' start line and A's chalk line
# client rule Dec 28: no rings/circles. The heel ring is replaced by MAIN's own outline (legs and feet in the S07 feet shot) glowing while the VO says 'moved to that mark'.
Hm = WM[1040]['Head']
ear = Hm @ V((-0.085, 0.085, -0.005)); earn = (Hm.to_3x3() @ V((-1, 0, 0))).normalized()
# (the ear ring is removed: rings are banned and the VO never names the ear; the '± 1 EAR' chip stays)
# S11: cyan dimension line along the whole curb; S19: lime level line from the leg's toe to the spire tip
line3d('DimLine', [(0.35, END, 0.03), (0.35, 0.0, 0.03)], CYAN, 0.05, 1260, 1300, 1373, 8.0)
TOP = BASE.z + N_ST * SMOOT + 0.47 * SMOOT
TP = V(INFO['TOWER_P']); SPIRE = V((TP.x, TP.y, TP.z + INFO['TOWER_H']))
# "+ 1 LEG": a lime measuring bracket one leg long on top of the stack (director v2: the lone leg read as floating trousers)
Z0L = BASE.z + N_ST * SMOOT; BXL = BASE.x + 0.42
line3d('LegBracket', [(BXL, BASE.y, Z0L), (BXL, BASE.y, TOP)], LIME, 0.05, 2565, 2575, 2700, 8.0)
for nm, zz in (('LegBrT0', Z0L), ('LegBrT1', TOP)):
    line3d(nm, [(BXL - 0.16, BASE.y, zz), (BXL + 0.16, BASE.y, zz)], LIME, 0.05, 2565, 2568, 2700, 8.0)
line3d('LevelLine', [(BASE.x, BASE.y, SPIRE.z), (SPIRE.x, SPIRE.y, SPIRE.z)], LIME, 0.35, 2617, 2640, 2700, 8.0)
# curb numbers light up one by one (S11, back toward the start), fresh paint glows (S13)
MARKS = sorted([o for o in bpy.data.objects if o.name.startswith('mark_') and o.type == 'FONT'], key=lambda o: -o.location.y)
for i, o in enumerate(MARKS):
    m_ = M_PAINT.copy(); m_.name = 'paint_' + o.name; o.data.materials[0] = m_
    b_ = m_.node_tree.nodes['Principled BSDF']; b_.inputs['Emission Color'].default_value = (*srgb(LIME), 1)
    es = b_.inputs['Emission Strength']
    fl = 1298 + i * 2
    for f, v in ((1, 0.0), (fl, 0.0), (fl + 4, 6.0), (fl + 40, 2.0), (1373, 0.0)):
        es.default_value = v; es.keyframe_insert('default_value', frame=f)
    if o.name == 'mark_350':     # S13: the repainted mark wears and is repainted every year
        wr = m_.node_tree.nodes['WEAR'].outputs[0]
        for f0 in (1523, 1560, 1596, 1632):
            for f, v in ((f0, 0.0), (f0 + 18, 0.85), (f0 + 22, 0.85), (f0 + 34, 0.0)):
                wr.default_value = v; wr.keyframe_insert('default_value', frame=f)
        for f, v in ((1618, 0.0), (1622, 5.0), (1645, 1.0), (1656, 4.0), (1704, 3.0)):
            es.default_value = v; es.keyframe_insert('default_value', frame=f)
    elif 300 <= int(o.name.split('_')[1]) < 360:
        for f, v in ((1650, 0.0), (1656 + (350 - int(o.name.split('_')[1])) // 10, 4.0), (1704, 3.0)):
            es.default_value = v; es.keyframe_insert('default_value', frame=f)

# ---------------- HUD (camera-space overlays: counters, chips). Units: 1 = half the image height; captions live at y = -0.53
HUD = bpy.data.objects.new('HUD', None); sc.collection.objects.link(HUD)
def hud_text(name, body, size, y, col, x=0.0, f_in=1, f_out=None, gn_count=None, prefix='', suffix=''):
    return None   # director audit (v206): no flat HUD text overlays; the painted deck marks carry the numbers
    if gn_count is None:
        cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.font = FONT; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
        o = bpy.data.objects.new(name, cu); cu.materials.append(emit_mat(name + '_M', col, 4.0))
        sh = bpy.data.objects.new(name + '_sh', cu.copy()); sh.data.materials.clear(); sh.data.materials.append(emit_mat(name + '_shM', '#06222A', 0.0))
    else:
        o = bpy.data.objects.new(name, bpy.data.meshes.new(name))
        md = o.modifiers.new('GN', 'NODES'); ng = bpy.data.node_groups.new(name + 'GN', 'GeometryNodeTree'); md.node_group = ng
        ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
        ng.interface.new_socket('Count', in_out='INPUT', socket_type='NodeSocketInt')
        ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
        Nn = ng.nodes; Ln = ng.links; gi = Nn.new('NodeGroupInput'); go = Nn.new('NodeGroupOutput')
        vs_ = Nn.new('FunctionNodeValueToString'); Ln.new(gi.outputs['Count'], vs_.inputs[0])
        js = Nn.new('GeometryNodeStringJoin')
        for t in (suffix, None, prefix):   # multi-input sockets list the newest link first
            if t is None: Ln.new(vs_.outputs[0], js.inputs['Strings'])
            elif t:
                sn = Nn.new('FunctionNodeInputString'); sn.string = t; Ln.new(sn.outputs[0], js.inputs['Strings'])
        s2c = Nn.new('GeometryNodeStringToCurves'); Ln.new(js.outputs[0], s2c.inputs['String'])
        s2c.inputs['Font'].default_value = FONT; s2c.inputs['Size'].default_value = size
        s2c.inputs['Align X'].default_value = 'Center'; s2c.inputs['Align Y'].default_value = 'Middle'
        rl = Nn.new('GeometryNodeRealizeInstances'); Ln.new(s2c.outputs['Curve Instances'], rl.inputs[0])
        fc_ = Nn.new('GeometryNodeFillCurve'); Ln.new(rl.outputs[0], fc_.inputs[0])
        sm = Nn.new('GeometryNodeSetMaterial'); Ln.new(fc_.outputs[0], sm.inputs['Geometry']); sm.inputs['Material'].default_value = emit_mat(name + '_M', col, 4.0)
        Ln.new(sm.outputs[0], go.inputs[0])
        sid = gn_ids(o)['Count']
        for f, v in gn_count:
            getattr(md.properties.inputs, sid).value = v; o.keyframe_insert(f'modifiers["GN"].properties.inputs.{sid}.value', frame=f)
        for fcu in iter_fcurves(o.animation_data.action):
            for kk in fcu.keyframe_points: kk.interpolation = 'CONSTANT'
        sh = o.copy(); sh.data = o.data; sh.name = name + '_sh'
        sh.modifiers['GN'].node_group = ng.copy(); sng = sh.modifiers['GN'].node_group
        [n for n in sng.nodes if n.type == 'SET_MATERIAL'][0].inputs['Material'].default_value = emit_mat(name + '_shM', '#06222A', 0.0)
    for ob, dz, dx, dy in ((o, 0.0, 0.0, 0.0), (sh, -0.002, 0.006, -0.009)):
        C_DEV.objects.link(ob); ob.parent = HUD; ob.location = (x + dx, y + dy, dz); ob.visible_shadow = False
    pop(o, f_in, 6, f_out=f_out); pop(sh, f_in, 6, f_out=f_out)
    return o
TOPY = 0.70
hud_text('ChipSmoot', '1 SMOOT = 1.70 m', 0.14, TOPY, CYAN, f_in=488, f_out=548)
hud_text('ChipOne', '1 SMOOT', 0.17, TOPY, CYAN, f_in=847, f_out=898)
cnt = [(901, 2)]
for f in range(904, 1025, 2):
    u = (f - 904) / (1024 - 904); cnt.append((f, max(2, round(2 + 362 * u ** 2.2))))
hud_text('Count1', '', 0.19, TOPY, CYAN, f_in=901, f_out=1024, gn_count=cnt, suffix=' SMOOTS')
hud_text('CountEnd', '364.4 SMOOTS', 0.17, TOPY, CYAN, f_in=1025, f_out=1063)
hud_text('CountEar', '± 1 EAR', 0.15, TOPY - 0.2, LIME, f_in=1040, f_out=1063)
for i, (yr, f0, f1) in enumerate((('1958', 1465, 1540), ('1972', 1541, 1576), ('1989', 1577, 1612), ('2008', 1613, 1648), ('TODAY', 1649, 1704))):
    hud_text('Year%d' % i, yr, 0.22, (TOPY - 1.08) if yr != 'TODAY' else TOPY, CYAN, f_in=f0, f_out=f1)   # low, over the ground, just above the captions (A's squatting head fills the top)
cnt2 = [(2140, 0)] + [(f, round(12400 * ((f - 2140) / 55) ** 1.5)) for f in range(2142, 2196, 2)] + [(2196, 12400)]
hud_text('CountMap', '', 0.15, TOPY, CYAN, f_in=2140, f_out=2230, gn_count=cnt2, prefix='≈ ', suffix=' SMOOTS')
hud_text('ChipOne2', '1 SMOOT', 0.17, TOPY, CYAN, f_in=2297, f_out=2350)
cnt3 = [(2403, 1)] + [(f, max(1, round(260 * (f - 2403) / (2520 - 2403)))) for f in range(2405, 2521, 2)] + [(2521, 260)]
hud_text('CountStack', '', 0.19, TOPY, CYAN, f_in=2403, f_out=2729, gn_count=cnt3, suffix=' SMOOTS')
hud_text('PlusLeg', '+ 1 LEG', 0.16, TOPY - 0.22, LIME, f_in=2565, f_out=2729)
hud_text('Chip443', '≈ 443 m', 0.16, TOPY - 0.42, LIME, f_in=2664, f_out=2729)

# ---------------- compositor: outlines / fills by object index, glare, grade (C27 NL-K recipe)
bpy.data.objects['DecoTower'].pass_index = 11
ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
N = ng.nodes; Lk = ng.links
rl_ = N.new('CompositorNodeRLayers'); out_ = N.new('NodeGroupOutput')
cur = rl_.outputs['Image']
DEV = []
def on(f, hold=36, peak=1.0, r=18):   # client rule Dec 28: outlines fade in/out over ~0.3 s (18 frames)
 return [(1, 0.0), (f, 0.0), (f + r, peak), (f + r + hold, peak * 0.85), (f + 2 * r + hold, 0.0)]
DEV += [('tape', 5, LIME, 'outline', on(245, 12)), ('tape_red', 5, RED, 'outline', on(262, 30)),
        ('smoot', 30, LIME, 'outline', on(360, 30) + [(764, 0.0), (782, 1.0), (794, 0.85), (812, 0.0)]), ('chalk0', 6, LIME, 'outline', on(631, 30)), ('letters', 7, LIME, 'outline', on(1150, 50)),
        ('stack1', 9, LIME, 'outline', on(2357, 30)), ('tower', 11, LIME, 'outline', [(1, 0.0), (2668, 0.0), (2686, 1.0), (2700, 1.0), (2701, 0.0)])]
def comp_dev(name, idx, col, kind, ramp):
    global cur
    idm = N.new('CompositorNodeIDMask'); idm.name = 'IDM_' + name
    Lk.new(rl_.outputs['Object Index'] if 'Object Index' in rl_.outputs else rl_.outputs['IndexOB'], idm.inputs['ID value'])
    idm.inputs['Index'].default_value = idx; idm.inputs['Anti-Alias'].default_value = True
    mb_ = N.new('CompositorNodeBlur'); mb_.name = 'MBL_' + name; Lk.new(idm.outputs['Alpha'], mb_.inputs['Image'])
    mb_.inputs['Size'].default_value = (4, 4)
    th = N.new('ShaderNodeMapRange'); th.clamp = True; th.inputs['From Min'].default_value = 0.3; th.inputs['From Max'].default_value = 0.65
    Lk.new(mb_.outputs['Image'], th.inputs['Value']); msk = th.outputs['Result']
    st = N.new('ShaderNodeValue'); st.name = 'STR_' + name
    for f, v in ramp:
        st.outputs[0].default_value = v; st.outputs[0].keyframe_insert('default_value', frame=f)
    if kind == 'outline':
        dl = N.new('CompositorNodeDilateErode'); dl.name = 'DIL_' + name; Lk.new(msk, dl.inputs['Mask'])
        try: dl.inputs['Type'].default_value = 'Distance'
        except Exception: pass
        dl.inputs['Size'].default_value = 5
        sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.use_clamp = True; Lk.new(dl.outputs['Mask'], sub.inputs[0]); Lk.new(msk, sub.inputs[1])
        bl = N.new('CompositorNodeBlur'); bl.name = 'BLR_' + name; Lk.new(sub.outputs[0], bl.inputs['Image']); bl.inputs['Size'].default_value = (3, 3)
        src_ = bl.outputs['Image']; gain = 1.6
    else:
        src_ = msk; gain = 0.35
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; Lk.new(src_, mul.inputs[0]); Lk.new(st.outputs[0], mul.inputs[1])
    mul2 = N.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; Lk.new(mul.outputs[0], mul2.inputs[0]); mul2.inputs[1].default_value = gain
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'ADD' if kind == 'outline' else 'SCREEN'
    Lk.new(mul2.outputs[0], mx.inputs['Factor']); Lk.new(cur, mx.inputs[6]); mx.inputs[7].default_value = (*srgb(col), 1)
    mx.clamp_factor = False
    cur = mx.outputs[2]
for d_ in DEV: comp_dev(*d_)
gl = N.new('CompositorNodeGlare'); gl.name = 'Glare'; Lk.new(cur, gl.inputs['Image'])
try:
    gl.inputs['Type'].default_value = 'Fog Glow'; gl.inputs['Threshold'].default_value = 1.0; gl.inputs['Strength'].default_value = 0.5
except Exception as e: print('glare', e)
cur = gl.outputs['Image']
cv = N.new('CompositorNodeCurveRGB'); cv.name = 'Grade'; Lk.new(cur, cv.inputs['Image'])
c = cv.mapping.curves[3]; c.points[0].location = (0.0, 0.0); c.points[1].location = (1.0, 1.0)
c.points.new(0.25, 0.18); c.points.new(0.75, 0.80); cv.mapping.update()
hs = N.new('CompositorNodeHueSat'); hs.name = 'Sat'; Lk.new(cv.outputs['Image'], hs.inputs['Image']); hs.inputs['Saturation'].default_value = 1.0
Lk.new(hs.outputs['Image'], out_.inputs[0])
sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.view_settings.exposure = -0.6     # NL-K mid-key, measured on test frames (luma ~120, p2 ~13, S ~0.37)
print('DEVICES_DONE', len(DEV), flush=True)
exec(open(os.path.join(HERE, 'film_camera.py')).read())
