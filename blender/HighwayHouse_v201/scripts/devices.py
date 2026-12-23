# exec'd from shots.py: highlight devices (compositor outlines/fills by object index, rings, the $ counter, the survey line,
# the barrier arm), the grade (NL-K), then camera.py.
vl.use_pass_object_index = True
LIME, PINK, CYAN, RED = '#B6FF3A', '#FF5FB0', '#38E8F0', '#FF3A3A'
HOUSE.pass_index = 1; OB['Plinth'].pass_index = 1
PIPE = OB['Pipe']; PIPE.pass_index = 4
for o in OB:
    if o.name.startswith('PipeJoint') or o.name.startswith('Headwall'): o.pass_index = 4
CWN.pass_index = 7; CWS.pass_index = 7

def pop(o, f_in, dur=7, f_out=None, s1=1.0, over=1.18):
    key_hide(o, max(1, f_in - 1), True); key_hide(o, f_in, False)
    for f, s in ((max(1, f_in - 1), 0.001), (f_in, 0.001), (f_in + int(dur * 0.65), s1 * over), (f_in + dur, s1)):
        o.scale = (s, s, s); o.keyframe_insert('scale', frame=f)
    if f_out:
        o.scale = (s1, s1, s1); o.keyframe_insert('scale', frame=f_out - 6); o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=f_out)
        key_hide(o, f_out + 1, True)

def ring(name, loc, normal, radius, col, f_in, f_out, minor=0.004, strength=10.0):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = minor; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(63); sp.use_cyclic_u = True
    for i in range(64):
        a = 2 * math.pi * i / 64; sp.points[i].co = (radius * math.cos(a), radius * math.sin(a), 0, 1)
    o = OB.new(name, cu); C_DEV.objects.link(o); cu.materials.append(emit_mat(name + '_M', col, strength))
    o.location = loc; o.rotation_euler = V(normal).to_track_quat('Z', 'Y').to_euler()
    o.visible_shadow = False
    pop(o, f_in, 7, f_out=f_out, over=1.2)
    return o

# D8 cyan vibration rings round the dish rack (expanding, staggered), "vibration" 1736-1780
RACKW = OB['DishRack'].matrix_world.translation
for k in range(3):
    r_ = ring('VibRing%d' % k, RACKW + V((0, 0, 0.012)), V((0, 0, 1)), 0.16, CYAN, 1738 + k * 12, 1738 + k * 12 + 26, 0.004)
    for f, s in ((1738 + k * 12 + 5, 1.0), (1738 + k * 12 + 26, 2.3)):
        r_.scale = (s, s, s); r_.keyframe_insert('scale', frame=f)
# rings on the kitchen table under his palms too (the house shakes), 1700-1730
for k, sg in enumerate((-1, 1)):
    ring('TableRing%d' % k, V((K.x + sg * 0.20, K.y + 0.40, TT + 0.006)), V((0, 0, 1)), 0.09, CYAN, 1704 + k * 6, 1732 + k * 6, 0.003)

# barrier arm across the north deck at x = +20 (S8: lifts at 1388-1400), red ring on it
bx, by = 20.0, 7.2 + 10.3 * math.exp(-(20 / 48.0) ** 2)
M_BAR = bpy.data.materials.new('BarrierArm'); M_BAR.use_nodes = True
Nb = M_BAR.node_tree.nodes; Lb = M_BAR.node_tree.links; Pb = Nb['Principled BSDF']
tcb = Nb.new('ShaderNodeTexCoord'); wvb = Nb.new('ShaderNodeTexWave'); wvb.wave_type = 'BANDS'; wvb.bands_direction = 'Y'; wvb.wave_profile = 'SAW'
wvb.inputs['Scale'].default_value = 1.2; Lb.new(tcb.outputs['Object'], wvb.inputs['Vector'])
crb = Nb.new('ShaderNodeValToRGB'); crb.color_ramp.interpolation = 'CONSTANT'; crb.color_ramp.elements[0].color = (*srgb('#E8E8E8'), 1)
crb.color_ramp.elements[1].position = 0.5; crb.color_ramp.elements[1].color = (*srgb('#C8201C'), 1)
Lb.new(wvb.outputs['Fac'], crb.inputs['Fac']); Lb.new(crb.outputs['Color'], Pb.inputs['Base Color']); Pb.inputs['Roughness'].default_value = 0.35
ARM_P = OB.new('BarrierPivot', None); C_DEV.objects.link(ARM_P); ARM_P.location = (bx, by - 6.6, 6.0 + 1.05)
arm_ = wbox('BarrierArm', (0.12, 12.4, 0.12), (0, 6.2, 0), M_BAR, c=C_DEV, bev=0.01); arm_.parent = ARM_P
post_ = wbox('BarrierPost', (0.35, 0.35, 1.1), (bx, by - 6.6, 6.55), mat_basic('BarrierBox', '#D9D4C6', 0.4), c=C_DEV, bev=0.02)
for f, a in ((1, 0), (1388, 0), (1402, 80), (FEND, 80)):
    ARM_P.rotation_euler = (math.radians(a), 0, 0); ARM_P.keyframe_insert('rotation_euler', frame=f)
for o in (ARM_P, arm_, post_): show_ranges(o, [(FEND + 5, FEND + 6)])
lead = OB['Car00']
rl0 = ring('LeadCarRing', V((0, 0, 0.8)), V((0, 0, 1)), 3.0, RED, 1392, 1430, 0.05, 14.0)
rl0.parent = lead

# D7 red dotted survey line through his front door (S2, "road" ~f131): dashes pop along the line toward the terrace
M_DASH = emit_mat('SurveyDash', '#FF3A2A', 6.0)
for k in range(22):
    y = -28.0 + k * 1.1
    if y > -4.7: break
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(0.12, 0.55, 0.02), verts=bm.verts)
    me = bpy.data.meshes.new('Dash'); bm.to_mesh(me); bm.free(); me.materials.append(M_DASH)
    d_ = OB.new('SurveyDash%02d' % k, me); C_DEV.objects.link(d_); d_.location = (2.0, y, 0.03); d_.visible_shadow = False
    pop(d_, 122 + k * 2, 5, f_out=236, over=1.3)

# D6 lime "$k,000" counter over the cheque, 254-300 counts 1 -> 200 (thousand), "+" from 300, holds to 342
cnt = OB.new('Counter', bpy.data.meshes.new('Counter')); C_DEV.objects.link(cnt)
md = cnt.modifiers.new('GN', 'NODES'); ng = bpy.data.node_groups.new('CounterGN', 'GeometryNodeTree'); md.node_group = ng
ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
ng.interface.new_socket('Count', in_out='INPUT', socket_type='NodeSocketInt')
ng.interface.new_socket('Plus', in_out='INPUT', socket_type='NodeSocketBool')
ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
Nn = ng.nodes; Ln = ng.links; gi = Nn.new('NodeGroupInput'); go = Nn.new('NodeGroupOutput')
vs = Nn.new('FunctionNodeValueToString'); Ln.new(gi.outputs['Count'], vs.inputs[0])
sw = Nn.new('GeometryNodeSwitch'); sw.input_type = 'STRING'; Ln.new(gi.outputs['Plus'], sw.inputs['Switch'])
sw.inputs['False'].default_value = ',000'; sw.inputs['True'].default_value = ',000+'
js = Nn.new('GeometryNodeStringJoin')
s_d = Nn.new('FunctionNodeInputString'); s_d.string = '$'
Ln.new(sw.outputs[0], js.inputs['Strings']); Ln.new(vs.outputs[0], js.inputs['Strings']); Ln.new(s_d.outputs[0], js.inputs['Strings'])
s2c = Nn.new('GeometryNodeStringToCurves'); Ln.new(js.outputs[0], s2c.inputs['String'])
s2c.inputs['Font'].default_value = logo_font; s2c.inputs['Size'].default_value = 0.075
try:
    s2c.inputs['Align X'].default_value = 'Center'; s2c.inputs['Align Y'].default_value = 'Middle'
except Exception:
    s2c.align_x = 'CENTER'; s2c.align_y = 'MIDDLE'
rl = Nn.new('GeometryNodeRealizeInstances'); Ln.new(s2c.outputs['Curve Instances'], rl.inputs[0])
fcn = Nn.new('GeometryNodeFillCurve'); Ln.new(rl.outputs[0], fcn.inputs[0])
ex = Nn.new('GeometryNodeExtrudeMesh'); ex.mode = 'FACES'; Ln.new(fcn.outputs[0], ex.inputs['Mesh']); ex.inputs['Offset Scale'].default_value = 0.006
jn = Nn.new('GeometryNodeJoinGeometry'); Ln.new(ex.outputs['Mesh'], jn.inputs[0]); Ln.new(fcn.outputs[0], jn.inputs[0])
smt = Nn.new('GeometryNodeSetMaterial'); Ln.new(jn.outputs[0], smt.inputs['Geometry']); smt.inputs['Material'].default_value = emit_mat('CounterM', '#C8FF5A', 6.0)
Ln.new(smt.outputs[0], go.inputs[0])
ids_ = {s.name: s.identifier for s in ng.interface.items_tree if getattr(s, 'in_out', '') == 'INPUT'}
for f in range(250, 343):
    v = max(1, min(200, 1 + round((f - 256) * 199 / 42))) if f >= 256 else 1
    getattr(md.properties.inputs, ids_['Count']).value = v; cnt.keyframe_insert(f'modifiers["GN"].properties.inputs.{ids_["Count"]}.value', frame=f)
    getattr(md.properties.inputs, ids_['Plus']).value = f >= 300; cnt.keyframe_insert(f'modifiers["GN"].properties.inputs.{ids_["Plus"]}.value', frame=f)
for fcu in iter_fcurves(cnt.animation_data.action):
    for k in fcu.keyframe_points: k.interpolation = 'CONSTANT'
cnt.visible_shadow = False
CNT_P = V((1.94, -3.42, 1.90)); cnt.location = CNT_P
_z = (V((2.55, -2.95, 2.25)) - CNT_P).normalized(); _x = (-_z).cross(V((0, 0, 1))); _x = (_x - _x.dot(_z) * _z).normalized(); _y = _z.cross(_x)
cnt.rotation_euler = Matrix((_x, _y, _z)).transposed().to_euler()
show_ranges(cnt, [(262, 342)])

# ---------------- compositor: outlines / fills by object index, then the grade
ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
N = ng.nodes; Lk = ng.links
rl_ = N.new('CompositorNodeRLayers'); out_ = N.new('NodeGroupOutput')
cur = rl_.outputs['Image']
DEV = []
def dev(name, idx, col, kind, ramp): DEV.append((name, idx, col, kind, ramp))
def on(f, hold=36, peak=1.0, r=8): return [(1, 0.0), (f, 0.0), (f + r, peak), (f + r + hold, peak * 0.85), (f + 2 * r + hold, 0.0)]
dev('house_hook', 1, CYAN, 'outline', on(12, 30))
dev('cheque', 3, LIME, 'outline', on(343, 18))
dev('house_s4', 1, CYAN, 'outline', on(588, 40))
dev('pipe', 4, CYAN, 'outline', on(930, 40))
dev('home', 1, LIME, 'outline', on(1150, 30))
dev('photo_fall', 5, CYAN, 'outline', on(1798, 24))
dev('photo_look', 5, LIME, 'outline', on(1944, 34))
dev('road_ring', 7, CYAN, 'outline', on(2265, 45, 0.9))
def comp_dev(name, idx, col, kind, ramp):
    global cur
    idm = N.new('CompositorNodeIDMask'); idm.name = 'IDM_' + name
    Lk.new(rl_.outputs['Object Index'] if 'Object Index' in rl_.outputs else rl_.outputs['IndexOB'], idm.inputs['ID value'])
    idm.inputs['Index'].default_value = idx; idm.inputs['Anti-Alias'].default_value = True
    mb_ = N.new('CompositorNodeBlur'); mb_.name = 'MBL_' + name; Lk.new(idm.outputs['Alpha'], mb_.inputs['Image']); mb_.inputs['Size'].default_value = (4, 4)
    th = N.new('ShaderNodeMapRange'); th.clamp = True; th.inputs['From Min'].default_value = 0.3; th.inputs['From Max'].default_value = 0.65
    Lk.new(mb_.outputs['Image'], th.inputs['Value']); msk = th.outputs['Result']
    st = N.new('ShaderNodeValue'); st.name = 'STR_' + name
    for f, v in ramp:
        st.outputs[0].default_value = v; st.outputs[0].keyframe_insert('default_value', frame=f)
    dl = N.new('CompositorNodeDilateErode'); dl.name = 'DIL_' + name; Lk.new(msk, dl.inputs['Mask'])
    try: dl.inputs['Type'].default_value = 'Distance'
    except Exception: pass
    dl.inputs['Size'].default_value = 5
    sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.use_clamp = True; Lk.new(dl.outputs['Mask'], sub.inputs[0]); Lk.new(msk, sub.inputs[1])
    bl = N.new('CompositorNodeBlur'); bl.name = 'BLR_' + name; Lk.new(sub.outputs[0], bl.inputs['Image']); bl.inputs['Size'].default_value = (3, 3)
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; Lk.new(bl.outputs['Image'], mul.inputs[0]); Lk.new(st.outputs[0], mul.inputs[1])
    mul2 = N.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; Lk.new(mul.outputs[0], mul2.inputs[0]); mul2.inputs[1].default_value = 1.6
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'ADD'; mx.clamp_factor = False
    Lk.new(mul2.outputs[0], mx.inputs['Factor']); Lk.new(cur, mx.inputs[6]); mx.inputs[7].default_value = (*srgb(col), 1)
    cur = mx.outputs[2]
for d_ in DEV: comp_dev(*d_)
gl = N.new('CompositorNodeGlare'); gl.name = 'Glare'; Lk.new(cur, gl.inputs['Image'])
try:
    gl.inputs['Type'].default_value = 'Fog Glow'; gl.inputs['Threshold'].default_value = 1.0; gl.inputs['Strength'].default_value = 0.55
except Exception as e: print('glare', e)
cur = gl.outputs['Image']
cv = N.new('CompositorNodeCurveRGB'); cv.name = 'Grade'; Lk.new(cur, cv.inputs['Image'])
c = cv.mapping.curves[3]; c.points[0].location = (0.0, 0.0); c.points[1].location = (1.0, 1.0)
c.points.new(0.06, 0.045); c.points.new(0.25, 0.175); c.points.new(0.75, 0.835); cv.mapping.update()
hs = N.new('CompositorNodeHueSat'); hs.name = 'Sat'; Lk.new(cv.outputs['Image'], hs.inputs['Image']); hs.inputs['Saturation'].default_value = 1.08
el = N.new('CompositorNodeEllipseMask'); el.inputs['Size'].default_value = (0.95, 0.85)
bl = N.new('CompositorNodeBlur'); Lk.new(el.outputs['Mask'], bl.inputs['Image']); bl.inputs['Size'].default_value = (220, 220)
vm = N.new('ShaderNodeMapRange'); Lk.new(bl.outputs['Image'], vm.inputs['Value']); vm.inputs['To Min'].default_value = 0.82; vm.inputs['To Max'].default_value = 1.0
vx = N.new('ShaderNodeMix'); vx.data_type = 'RGBA'; vx.blend_type = 'MULTIPLY'; vx.inputs['Factor'].default_value = 1.0
Lk.new(hs.outputs['Image'], vx.inputs[6]); Lk.new(vm.outputs['Result'], vx.inputs[7])
Lk.new(vx.outputs[2], out_.inputs[0])
sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.view_settings.exposure = 0.85
print('DEVICES_DONE', len(DEV))
exec(open(os.path.join(HERE, 'camera.py')).read())
