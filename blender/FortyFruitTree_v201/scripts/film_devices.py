# exec'd from film_sections.py: highlight devices (compositor outlines / glow fills by object index, ring pops, dotted arc,
# the "40" counter), and the measured grade (NL-K: mid-key, real blacks, moderate colour).
vl.use_pass_object_index = True
LIME, PINK, CYAN, RED = '#B6FF3A', '#FF5FB0', '#38E8F0', '#FF3A3A'

# ---------------- 3D devices
def ring(name, loc, normal, radius, col, f_in, f_out, minor=0.0025):
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=False, segments=48, radius=radius)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); C_DEV.objects.link(o)
    sk = o.modifiers.new('Skin', 'SKIN') if False else None
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = minor; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(48); sp.use_cyclic_u = True
    for i in range(49):
        a = 2 * math.pi * i / 48; sp.points[i].co = (radius * math.cos(a), radius * math.sin(a), 0, 1)
    bpy.data.objects.remove(o); o = bpy.data.objects.new(name, cu); C_DEV.objects.link(o)
    cu.materials.append(emit_mat(name + '_M', col, 10.0))
    o.location = loc; o.rotation_euler = Vector(normal).to_track_quat('Z', 'Y').to_euler()
    pop(o, f_in, 7, f_out=f_out, over=1.2)
    return o
ring('Ring_Cut2', G2 + N2 * (R2 + 0.004), N2, 0.03, LIME, 944, 962)
ring('Ring_Cut3', G3 + N3 * (R3 + 0.004), N3, 0.03, LIME, 969, 990)
FORK_C = (SH1['fruits'][0].location + PLUMS[3].location + SH2['fruits'][0].location + SH3['fruits'][0].location) / 4
ring('Ring_Peach', SH1['fruits'][1].location, Vector((0.1, -1, -0.3)), 0.05, LIME, 1191, 1220)
_pk = max(PEACHES, key=lambda o: -(o.location - Vector((0.6, -1.4, 1.5))).length)
ring('Ring_PeachTree', _pk.location, (Vector((0.6, -1.4, 1.5)) - _pk.location).normalized(), 0.09, LIME, 274, 330, 0.005)
ring('Ring_Trunk', Vector((0.02, 0.03, 0.36)), Vector((0, 0, 1)), 0.38, CYAN, 1478, 1522, 0.006)
ring('Ring_Trunk2', Vector((0.07, 0.18, 1.25)), Vector((0, 0, 1)), 0.34, LIME, 1680, 1716, 0.006)
ring('Ring_Fork', FORK_C, Vector((0, -1, 0.25)), 0.16, CYAN, 1936, 1985, 0.003)
# dotted cyan arc "closely related": from the peach bud to the plum cluster, with a small leaf icon at the top
a0 = BUD.matrix_world.translation + N1 * 0.01; a1 = PLUMS[2].location
dots = []
for k in range(15):
    u = k / 14; p = a0 + (a1 - a0) * u + Vector((0, 0, 0.09)) * math.sin(math.pi * u)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=0.0035)
    me = bpy.data.meshes.new('Dot'); bm.to_mesh(me); bm.free(); me.materials.append(bpy.data.materials.get('NeonCyanSoft'))
    d = bpy.data.objects.new('ArcDot%02d' % k, me); C_DEV.objects.link(d); d.location = p
    pop(d, 400 + k, 5, f_out=452, over=1.3); dots.append(d)
bm = bmesh.new()
lv = [bm.verts.new((0.022 * math.cos(math.pi * t / 12) * (1 - abs(t - 12) / 12) ** 0.3 * 0 + (t / 24 - 0.5) * 0.04,
                    0.012 * math.sin(math.pi * t / 24) * (1 if t <= 24 else -1), 0)) for t in range(25)]
lv2 = [bm.verts.new(((t / 24 - 0.5) * 0.04, -0.012 * math.sin(math.pi * t / 24), 0)) for t in range(1, 24)]
bm.faces.new(lv + lv2[::-1]); me = bpy.data.meshes.new('LeafIcon'); bm.to_mesh(me); bm.free()
me.materials.append(bpy.data.materials.get('NeonCyanSoft'))
icon = bpy.data.objects.new('LeafIcon', me); C_DEV.objects.link(icon)
icon.location = (a0 + a1) / 2 + Vector((0, 0, 0.105)); icon.rotation_euler = (math.radians(90), 0, math.radians(-30))
pop(icon, 408, 7, f_out=452, over=1.3)

# "40" counter above the canopy (GN text from a keyed integer), faces the camera
cnt = bpy.data.objects.new('Counter40', bpy.data.meshes.new('Counter40')); C_DEV.objects.link(cnt)
md = cnt.modifiers.new('GN', 'NODES'); ng = bpy.data.node_groups.new('CounterGN', 'GeometryNodeTree'); md.node_group = ng
ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
ng.interface.new_socket('Count', in_out='INPUT', socket_type='NodeSocketInt')
ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
Nn = ng.nodes; Ln = ng.links; gi = Nn.new('NodeGroupInput'); go = Nn.new('NodeGroupOutput')
vs = Nn.new('FunctionNodeValueToString'); Ln.new(gi.outputs['Count'], vs.inputs[0])
s2c = Nn.new('GeometryNodeStringToCurves'); Ln.new(vs.outputs[0], s2c.inputs['String'])
font = bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf'))
s2c.inputs['Font'].default_value = font; s2c.inputs['Size'].default_value = 0.6; s2c.inputs['Align X'].default_value = 'Center'; s2c.inputs['Align Y'].default_value = 'Middle'
rl = Nn.new('GeometryNodeRealizeInstances'); Ln.new(s2c.outputs['Curve Instances'], rl.inputs[0])
fc = Nn.new('GeometryNodeFillCurve'); Ln.new(rl.outputs[0], fc.inputs[0])
ex = Nn.new('GeometryNodeExtrudeMesh'); ex.mode = 'FACES'; Ln.new(fc.outputs[0], ex.inputs['Mesh']); ex.inputs['Offset Scale'].default_value = 0.05
jn = Nn.new('GeometryNodeJoinGeometry'); Ln.new(ex.outputs['Mesh'], jn.inputs[0]); Ln.new(fc.outputs[0], jn.inputs[0])
sm = Nn.new('GeometryNodeSetMaterial'); Ln.new(jn.outputs[0], sm.inputs['Geometry']); sm.inputs['Material'].default_value = emit_mat('CounterM', '#FFF2C0', 7.0)
Ln.new(sm.outputs[0], go.inputs[0])
sid = gn_ids(cnt)['Count']
for f in range(2196, 2240):
    v = max(1, min(40, 1 + round((f - 2200) * 39 / 38)))
    getattr(md.properties.inputs, sid).value = v; cnt.keyframe_insert(f'modifiers["GN"].properties.inputs.{sid}.value', frame=f)
for fcu in iter_fcurves(cnt.animation_data.action):
    for k in fcu.keyframe_points: k.interpolation = 'CONSTANT'
cnt.location = (0.25, -0.55, 3.55); cnt.rotation_euler = (math.radians(90), 0, 0)
pop(cnt, 2200, 8, f_out=2300, over=1.12)

# ---------------- compositor: outlines / fills by object index, then the grade
ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
N = ng.nodes; Lk = ng.links
rl_ = N.new('CompositorNodeRLayers'); out_ = N.new('NodeGroupOutput')
cur = rl_.outputs['Image']
DEV = []   # (name, index, colour, kind, [(frame, strength)...])
def dev(name, idx, col, kind, ramp):
    DEV.append((name, idx, col, kind, ramp))
def on(f, hold=36, peak=1.0, r=8): return [(1, 0.0), (f, 0.0), (f + r, peak), (f + r + hold, peak * 0.85), (f + 2 * r + hold, 0.0)]
dev('cut_T', 1, LIME, 'outline', on(42, 34))
dev('plums', 2, LIME, 'outline', on(124, 34))
dev('bud', 3, PINK, 'outline', on(210, 24))
dev('bud_fill', 3, LIME, 'fill', on(517, 30, 0.8))
dev('shoot1', 6, LIME, 'outline', on(812, 44))
dev('cherries', 8, RED, 'outline', on(1090, 28))
dev('almonds', 9, LIME, 'outline', on(1150, 16))
dev('plums2', 2, LIME, 'outline', on(1229, 14))
for k in range(3):
    dev('canopy_fill%d' % k, 12 + k, LIME, 'fill', on(1276 + k * 10, 26, 0.7))
for k, f0 in enumerate((1791, 1821, 1851, 1881)):
    dev('canopy_fill_b%d' % k, 12 + k % 3, LIME, 'fill', on(f0, 10, 0.6))
# object indices (instances take the index of their instancer)
bpy.data.objects['HeroTree'].pass_index = 20
for o in SH1['fruits']: o.pass_index = 10
for o in SH1['leaves'] + [SH1['branch']]: o.pass_index = 6
for o in SH2['fruits']: o.pass_index = 8
for o in SH3['fruits']: o.pass_index = 9
def comp_dev(name, idx, col, kind, ramp):
    global cur
    idm = N.new('CompositorNodeIDMask'); idm.name = 'IDM_' + name
    Lk.new(rl_.outputs['Object Index'] if 'Object Index' in rl_.outputs else rl_.outputs['IndexOB'], idm.inputs['ID value'])
    idm.inputs['Index'].default_value = idx; idm.inputs['Anti-Alias'].default_value = True
    mb_ = N.new('CompositorNodeBlur'); mb_.name = 'MBL_' + name; Lk.new(idm.outputs['Alpha'], mb_.inputs['Image'])
    mb_.inputs['Size'].default_value = (4, 4)
    try: mb_.inputs['Type'].default_value = 'Fast Gaussian'
    except Exception: pass
    th = N.new('ShaderNodeMapRange'); th.clamp = True; th.inputs['From Min'].default_value = 0.3; th.inputs['From Max'].default_value = 0.65
    Lk.new(mb_.outputs['Image'], th.inputs['Value']); msk = th.outputs['Result']
    st = N.new('ShaderNodeValue'); st.name = 'STR_' + name
    for f, v in ramp:
        st.outputs[0].default_value = v; st.outputs[0].keyframe_insert('default_value', frame=f)
    if kind == 'outline':
        dl = N.new('CompositorNodeDilateErode'); dl.name = 'DIL_' + name
        Lk.new(msk, dl.inputs['Mask'])
        try: dl.inputs['Type'].default_value = 'Distance'
        except Exception: pass
        dl.inputs['Size'].default_value = 5
        sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.use_clamp = True; Lk.new(dl.outputs['Mask'], sub.inputs[0]); Lk.new(msk, sub.inputs[1])
        bl = N.new('CompositorNodeBlur'); bl.name = 'BLR_' + name; Lk.new(sub.outputs[0], bl.inputs['Image']); bl.inputs['Size'].default_value = (3, 3)
        src = bl.outputs['Image']; gain = 1.6
    else:
        src = msk; gain = 0.35
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; Lk.new(src, mul.inputs[0]); Lk.new(st.outputs[0], mul.inputs[1])
    mul2 = N.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; mul2.use_clamp = False; Lk.new(mul.outputs[0], mul2.inputs[0]); mul2.inputs[1].default_value = gain
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'ADD' if kind == 'outline' else 'SCREEN'
    Lk.new(mul2.outputs[0], mx.inputs['Factor']); Lk.new(cur, mx.inputs[6]); mx.inputs[7].default_value = (*srgb(col), 1)
    mx.clamp_factor = False
    cur = mx.outputs[2]
for d_ in DEV: comp_dev(*d_)
# glare on emissives only (threshold 1.0)
gl = N.new('CompositorNodeGlare'); gl.name = 'Glare'; Lk.new(cur, gl.inputs['Image'])
try:
    gl.inputs['Type'].default_value = 'Fog Glow'; gl.inputs['Threshold'].default_value = 1.0; gl.inputs['Strength'].default_value = 0.6
except Exception as e: print('glare', e)
cur = gl.outputs['Image']
# S-curve + slight desaturation + vignette (corners x0.85)
cv = N.new('CompositorNodeCurveRGB'); cv.name = 'Grade'; Lk.new(cur, cv.inputs['Image'])
c = cv.mapping.curves[3]; c.points[0].location = (0.0, 0.0); c.points[1].location = (1.0, 1.0)
c.points.new(0.25, 0.20); c.points.new(0.75, 0.80); cv.mapping.update()
hs = N.new('CompositorNodeHueSat'); Lk.new(cv.outputs['Image'], hs.inputs['Image']); hs.inputs['Saturation'].default_value = 1.05
el = N.new('CompositorNodeEllipseMask'); el.inputs['Size'].default_value = (0.95, 0.85)
bl = N.new('CompositorNodeBlur'); Lk.new(el.outputs['Mask'], bl.inputs['Image']); bl.inputs['Size'].default_value = (220, 220)
try: bl.inputs['Type'].default_value = 'Fast Gaussian'
except Exception: pass
vm = N.new('ShaderNodeMapRange'); Lk.new(bl.outputs['Image'], vm.inputs['Value']); vm.inputs['To Min'].default_value = 0.84; vm.inputs['To Max'].default_value = 1.0
vx = N.new('ShaderNodeMix'); vx.data_type = 'RGBA'; vx.blend_type = 'MULTIPLY'; vx.inputs['Factor'].default_value = 1.0
Lk.new(hs.outputs['Image'], vx.inputs[6]); Lk.new(vm.outputs['Result'], vx.inputs[7])
Lk.new(vx.outputs[2], out_.inputs[0])
sc.render.use_compositing = True
sc.render.compositor_device = 'CPU'
# exposure / look (AgX, Punchy); measured on the preview and tuned there
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.view_settings.exposure = 1.1
print('DEVICES_DONE', len(DEV))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'film_camera.py')).read())
