# exec'd from perf.py: highlight devices (compositor outlines by object index, rings, X), the grade (NL-K), then cam.py.
vl.use_pass_object_index = True
GRADE_EXPOSURE = float(os.environ.get('GRADE_EXPOSURE', '-0.5'))
LIME, PINK, CYAN, RED, WHITE, BLUE = '#B6FF3A', '#FF5FB0', '#38E8F0', '#FF3A3A', '#F4F4F4', '#4FA8FF'
def pidx(objs, i):
    for o in objs:
        if o is None: continue
        o.pass_index = i
        for c in getattr(o, 'children_recursive', []): c.pass_index = i
pidx([STREAM, TRAY], 1)
pidx([OB[n] for n in ('ThroatBeam', 'RimBack', 'RimW', 'RimE')], 2)
pidx([OB['HeroHouse']], 3)
pidx([TRICK] + CRUMBS, 4)
pidx([FILL], 5)
pidx([OB['Riser_2'], OB['TrunkPipe']], 6)
pidx([PLUG_T, PLUG_R], 7)
pidx([MQI, SWARM], 8)
pidx([NOTICE], 9)
pidx([OB['House_1']], 10)
pidx([SEAL_R, SEAL_T], 11)

def pop(o, f_in, dur=7, f_out=None, s1=1.0, over=1.18):
    key_hide(o, max(1, f_in - 1), True); key_hide(o, f_in, False)
    for f, s in ((max(1, f_in - 1), 0.001), (f_in, 0.001), (f_in + int(dur * 0.65), s1 * over), (f_in + dur, s1)):
        o.scale = (s, s, s); o.keyframe_insert('scale', frame=f)
    if f_out:
        o.scale = (s1, s1, s1); o.keyframe_insert('scale', frame=f_out - 6); o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=f_out)
        key_hide(o, f_out + 1, True)
def ring(name, loc, normal, radius, col, f_in, f_out, minor=0.006, strength=10.0):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = minor; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(63); sp.use_cyclic_u = True
    for i in range(64):
        a = 2 * math.pi * i / 64; sp.points[i].co = (radius * math.cos(a), radius * math.sin(a), 0, 1)
    o = OB.new(name, cu); C_DEV.objects.link(o); cu.materials.append(emit_mat(name + '_M', col, strength))
    o.location = loc; o.rotation_euler = V(normal).to_track_quat('Z', 'Y').to_euler()
    o.visible_shadow = False
    pop(o, f_in, 7, f_out=f_out, over=1.2)
    return o
# D8 red ring round the pipe bore at "sealed" (276), just inside the mouth
ring('BoreRing', V((0, 1.02, PIPE_Z)), V((0, -1, 0)), 0.33, RED, 271, 300, 0.012)
# D8 red ring round the sinkhole at "sinkholes" (547)
ring('SinkRing', V((1.65, 0.70, ZL + 0.02)), V((0, 0, 1)), 0.42, RED, 543, 600, 0.01)
# D8 pin ring on the pond at "pond" (1269)
ring('PondRing', V((SX + 49.0, 2.6, -1.70)), V((0, 0, 1)), 4.2, CYAN, 1265, 1336, 0.06, 8.0)
# D7 red X on the plug face at "nowhere" (1477)
M_X = emit_mat('PlugX_M', RED, 12.0)
for k, ang in enumerate((45, -45)):
    me = bpy.data.meshes.new('PlugX%d' % k); bm = bmesh.new(); g = bmesh.ops.create_cube(bm, size=1.0)
    for v in g['verts']: v.co = V((v.co.x * 0.08, v.co.y * 0.01, v.co.z * 0.75))
    bm.to_mesh(me); bm.free(); me.materials.append(M_X)
    o = OB.new('PlugX%d' % k, me); C_DEV.objects.link(o); o.location = (SX + 0.6, -0.02, TRUNK_Z); o.rotation_euler = (0, math.radians(ang), 0)
    o.visible_shadow = False; pop(o, 1473 + k * 3, 6, f_out=1519)
# D8 cyan rings spreading on the street water over the plugged inlet at "street" (1623)
for k in range(3):
    r_ = ring('StreetRing%d' % k, V((0.0, 0.55, 0.135)), V((0, 0, 1)), 0.35, CYAN, 1556 + k * 10, 1556 + k * 10 + 30, 0.008)
    for f, z in ((1556, 0.08), (1600, 0.13)):
        r_.location = (0, 0.55, z); r_.keyframe_insert('location', frame=f)
    for f, s in ((1556 + k * 10 + 6, 1.0), (1556 + k * 10 + 30, 2.6)):
        r_.scale = (s, s, s); r_.keyframe_insert('scale', frame=f)

# ---------------- compositor: outlines by object index, then the grade
ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
N = ng.nodes; Lk = ng.links
rl_ = N.new('CompositorNodeRLayers'); out_ = N.new('NodeGroupOutput')
cur = rl_.outputs['Image']
DEV = []
def dev(name, idx, col, ramp): DEV.append((name, idx, col, ramp))
def on(f, hold=36, peak=1.0, r=8): return [(1, 0.0), (f, 0.0), (f + r, peak), (f + r + hold, peak * 0.85), (f + 2 * r + hold, 0.0)]
dev('concrete', 1, WHITE, on(40, 30))
dev('drain', 2, RED, on(149, 40))
dev('yard', 3, LIME, on(199, 30))
dev('trickle', 4, CYAN, on(389, 110))
dev('plug', 5, LIME, on(617, 34))
dev('pipe_sec', 6, CYAN, on(806, 60))
dev('plug_sec', 7, RED, on(1382, 40))
dev('flood_yard', 10, BLUE, on(1702, 40))
dev('seal', 11, LIME, on(296, 60))
dev('swarm', 8, PINK, on(1900, 46))
dev('notice', 9, RED, on(2143, 34))
def comp_dev(name, idx, col, ramp):
    global cur
    idm = N.new('CompositorNodeIDMask'); idm.name = 'IDM_' + name
    Lk.new(rl_.outputs['Object Index'] if 'Object Index' in rl_.outputs else rl_.outputs['IndexOB'], idm.inputs['ID value'])
    idm.inputs['Index'].default_value = idx; idm.inputs['Anti-Alias'].default_value = True
    mb_ = N.new('CompositorNodeBlur'); Lk.new(idm.outputs['Alpha'], mb_.inputs['Image']); mb_.inputs['Size'].default_value = (4, 4)
    th = N.new('ShaderNodeMapRange'); th.clamp = True; th.inputs['From Min'].default_value = 0.3; th.inputs['From Max'].default_value = 0.65
    Lk.new(mb_.outputs['Image'], th.inputs['Value']); msk = th.outputs['Result']
    st = N.new('ShaderNodeValue'); st.name = 'STR_' + name
    for f, v in ramp:
        st.outputs[0].default_value = v; st.outputs[0].keyframe_insert('default_value', frame=f)
    dl = N.new('CompositorNodeDilateErode'); Lk.new(msk, dl.inputs['Mask'])
    try: dl.inputs['Type'].default_value = 'Distance'
    except Exception: pass
    dl.inputs['Size'].default_value = 5
    sub_ = N.new('ShaderNodeMath'); sub_.operation = 'SUBTRACT'; sub_.use_clamp = True; Lk.new(dl.outputs['Mask'], sub_.inputs[0]); Lk.new(msk, sub_.inputs[1])
    bl = N.new('CompositorNodeBlur'); Lk.new(sub_.outputs[0], bl.inputs['Image']); bl.inputs['Size'].default_value = (3, 3)
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; Lk.new(bl.outputs['Image'], mul.inputs[0]); Lk.new(st.outputs[0], mul.inputs[1])
    mul2 = N.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; Lk.new(mul.outputs[0], mul2.inputs[0]); mul2.inputs[1].default_value = 1.6
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'ADD'; mx.clamp_factor = False
    Lk.new(mul2.outputs[0], mx.inputs['Factor']); Lk.new(cur, mx.inputs[6]); mx.inputs[7].default_value = (*srgb(col), 1)
    cur = mx.outputs[2]
for d_ in DEV: comp_dev(*d_)
gl = N.new('CompositorNodeGlare'); gl.name = 'Glare'; Lk.new(cur, gl.inputs['Image'])
try:
    gl.inputs['Type'].default_value = 'Fog Glow'; gl.inputs['Threshold'].default_value = 1.0; gl.inputs['Strength'].default_value = 0.5
except Exception as e: print('glare', e)
cur = gl.outputs['Image']
cv = N.new('CompositorNodeCurveRGB'); cv.name = 'Grade'; Lk.new(cur, cv.inputs['Image'])
c = cv.mapping.curves[3]; c.points[0].location = (0.0, 0.0); c.points[1].location = (1.0, 1.0)
c.points.new(0.06, 0.03); c.points.new(0.25, 0.15); c.points.new(0.75, 0.87); cv.mapping.update()   # real blacks, no point near 1.0 (it inverted emissive hues)
hs = N.new('CompositorNodeHueSat'); hs.name = 'Sat'; Lk.new(cv.outputs['Image'], hs.inputs['Image']); hs.inputs['Saturation'].default_value = 1.0
el = N.new('CompositorNodeEllipseMask'); el.inputs['Size'].default_value = (0.95, 0.85)
bl = N.new('CompositorNodeBlur'); Lk.new(el.outputs['Mask'], bl.inputs['Image']); bl.inputs['Size'].default_value = (220, 220)
vm = N.new('ShaderNodeMapRange'); Lk.new(bl.outputs['Image'], vm.inputs['Value']); vm.inputs['To Min'].default_value = 0.84; vm.inputs['To Max'].default_value = 1.0
vx = N.new('ShaderNodeMix'); vx.data_type = 'RGBA'; vx.blend_type = 'MULTIPLY'; vx.inputs['Factor'].default_value = 1.0
Lk.new(hs.outputs['Image'], vx.inputs[6]); Lk.new(vm.outputs['Result'], vx.inputs[7])
Lk.new(vx.outputs[2], out_.inputs[0])
sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.view_settings.exposure = GRADE_EXPOSURE
print('DEVICES_DONE', len(DEV))
exec(open(os.path.join(HERE, 'cam.py')).read())
