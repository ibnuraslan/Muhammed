# exec'd from film.py: highlight devices (compositor outlines / glow fills by object index, from C27), a cyan ring round
# the raft on "raft", the "past" cue (warm flare + cyan edge vignette) for the flashback, and the NL-K grade.
vl.use_pass_object_index = True
LIME, PINK, CYAN, RED = '#B6FF3A', '#FF5FB0', '#38E8F0', '#FF3A3A'
# the "almost nothing" items share one index
for o in (TORCH_DECK, KN_DECK, TIN_D2): set_index(o, 40)
bpy.data.objects['RopeCoil'].pass_index = 40
# cyan ring device round the raft (S37 "raft")
cu = bpy.data.curves.new('RaftRing', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.02; cu.bevel_resolution = 2
sp = cu.splines.new('POLY'); sp.points.add(64); sp.use_cyclic_u = True
for i in range(65):
    a = 2 * math.pi * i / 64; sp.points[i].co = (1.75 * math.cos(a), 1.75 * math.sin(a), 0, 1)
RRG = bpy.data.objects.new('RaftRing', cu); C_DEV.objects.link(RRG); cu.materials.append(emit_mat('RaftRingM', CYAN, 9.0)); RRG.location = (0, 0, 0.08)
key_hide(RRG, 1, True); key_hide(RRG, 1699, True); key_hide(RRG, 1700, False); key_hide(RRG, 1740, True)
key_scale(RRG, 1700, 0.01); key_scale(RRG, 1706, 1.12); key_scale(RRG, 1710, 1.0); key_scale(RRG, 1734, 1.0); key_scale(RRG, 1740, 0.01)

ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
N = ng.nodes; Lk = ng.links
rl_ = N.new('CompositorNodeRLayers'); out_ = N.new('NodeGroupOutput')
cur = rl_.outputs['Image']
DEV = []
def dev(name, idx, col, kind, ramp): DEV.append((name, idx, col, kind, ramp))
def on(f, hold=36, peak=1.0, r=6): return [(1, 0.0), (f, 0.0), (f + r, peak), (f + r + hold, peak * 0.85), (f + 2 * r + hold, 0.0)]
dev('spring', 1, LIME, 'outline', on(30, 40))
dev('hook', 1, LIME, 'outline', on(178, 34))
dev('smallfish', 3, LIME, 'outline', on(286, 40))
dev('bait', 3, LIME, 'outline', on(428, 20))
dev('bigfish', 4, LIME, 'outline', on(484, 40))
dev('strips', 5, LIME, 'fill', on(596, 34, 0.8))
dev('strips_sun', 5, LIME, 'outline', on(705, 30, 0.7))
dev('bird', 6, LIME, 'outline', on(826, 40))
dev('shark', 7, RED, 'outline', on(1062, 38))
dev('container', 8, LIME, 'outline', on(1330, 34))
dev('ship', 10, RED, 'outline', on(1558, 34, 0.8))
dev('items', 40, LIME, 'outline', on(1755, 50))
for k, f0 in enumerate((1893, 1914, 1951, 1983)):
    dev('chain%d' % k, 20 + k, LIME, 'fill', on(f0, 22, 0.8))
dev('ring', 31, LIME, 'outline', on(2238, 30))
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
c.points.new(0.25, 0.21); c.points.new(0.75, 0.79); cv.mapping.update()
hs = N.new('CompositorNodeHueSat'); Lk.new(cv.outputs['Image'], hs.inputs['Image']); hs.inputs['Saturation'].default_value = 1.0
# vignette: corners x0.85 always; in the flashback (1503-1825) a cyan edge tint = the "past" cue
el = N.new('CompositorNodeEllipseMask'); el.inputs['Size'].default_value = (0.95, 0.85)
bl = N.new('CompositorNodeBlur'); Lk.new(el.outputs['Mask'], bl.inputs['Image']); bl.inputs['Size'].default_value = (220, 220)
try: bl.inputs['Type'].default_value = 'Fast Gaussian'
except Exception: pass
bl.name = 'VIG_BLUR'
vm = N.new('ShaderNodeMapRange'); Lk.new(bl.outputs['Image'], vm.inputs['Value']); vm.inputs['To Min'].default_value = 0.85; vm.inputs['To Max'].default_value = 1.0
vx = N.new('ShaderNodeMix'); vx.data_type = 'RGBA'; vx.blend_type = 'MULTIPLY'; vx.inputs['Factor'].default_value = 1.0
Lk.new(hs.outputs['Image'], vx.inputs[6]); Lk.new(vm.outputs['Result'], vx.inputs[7])
inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; Lk.new(bl.outputs['Image'], inv.inputs[1])
past = N.new('ShaderNodeValue'); past.name = 'PAST'
for f, v in ((1, 0), (1502, 0), (1503, 1), (1825, 1), (1826, 0)):
    past.outputs[0].default_value = v; past.outputs[0].keyframe_insert('default_value', frame=f)
pm = N.new('ShaderNodeMath'); pm.operation = 'MULTIPLY'; Lk.new(inv.outputs[0], pm.inputs[0]); Lk.new(past.outputs[0], pm.inputs[1])
pm2 = N.new('ShaderNodeMath'); pm2.operation = 'MULTIPLY'; Lk.new(pm.outputs[0], pm2.inputs[0]); pm2.inputs[1].default_value = 0.0
cx = N.new('ShaderNodeMix'); cx.data_type = 'RGBA'; cx.blend_type = 'SCREEN'; Lk.new(pm2.outputs[0], cx.inputs['Factor'])
Lk.new(vx.outputs[2], cx.inputs[6]); cx.inputs[7].default_value = (*srgb('#2CC8D8'), 1)
Lk.new(cx.outputs[2], out_.inputs[0])
sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.view_settings.exposure = 0.0
print('DEVICES_DONE', len(DEV))
