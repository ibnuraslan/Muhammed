# exec'd after f_perf: highlight devices (compositor outlines by object index), static-merge, grade
vl.use_pass_object_index = True
GOLD, LIME, PINK, CYAN, RED, WHITE, ORANGE = '#FFC94A', '#B6FF3A', '#FF5FB0', '#38E8F0', '#FF3A3A', '#F4F4F4', '#FF9A2A'
def pidx(objs, i):
    for o_ in objs:
        if o_ is None: continue
        o_.pass_index = i
        for c in getattr(o_, 'children_recursive', []): c.pass_index = i
pidx([HATCH], 1); pidx([DRAW_WIN], 2); pidx([PHONE], 3); pidx(TVS + TVSCR, 4); pidx(CONSOLES + PADS + LEDS, 5)
pidx(KITCHEN + [coil], 6); pidx([hb for hb, _ in BULBS] + FAIRY, 7); pidx([CABLE, STRIP], 8); pidx([BILL], 9)
pidx([OB['FloorBoards'], OB['Subfloor']] + [OB['Joist%d' % k] for k in range(14)], 10); pidx([DRAW_UP, OB['Duck']], 11); pidx([CAL], 12)
def _has_anim(o_):
    return o_.animation_data is not None and o_.animation_data.action is not None
def merge_static(cname):
    c = bpy.data.collections[cname]
    obs = [o_ for o_ in sc.objects if c in o_.users_collection and o_.type == 'MESH' and o_.parent is None and not o_.children
           and not _has_anim(o_) and not o_.constraints and o_.pass_index == 0 and not o_.hide_render]
    if len(obs) < 2: return
    bpy.ops.object.select_all(action='DESELECT')
    for o_ in obs: o_.select_set(True)
    vl.objects.active = obs[0]
    bpy.ops.object.convert(target='MESH'); bpy.ops.object.join()
    j = vl.objects.active; j.name = cname + '_MERGED'
    print('MERGED', cname, len(obs), 'objects ->', len(j.data.polygons), 'faces')
if not os.environ.get('FM_NOMERGE'): merge_static('SET')
for o_ in list(bpy.data.collections['LIB'].objects): o_.hide_render = True; o_.hide_viewport = True
ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
N = ng.nodes; Lk = ng.links
rl_ = N.new('CompositorNodeRLayers'); out_ = N.new('NodeGroupOutput')
cur = rl_.outputs['Image']
DEV = []
def dev(name, idx, col, ramp): DEV.append((name, idx, col, ramp))
def on(f, hold=36, peak=1.0, r=8): return [(1, 0.0), (f, 0.0), (f + r, peak), (f + r + hold, peak * 0.85), (f + 2 * r + hold, 0.0)]
def on2(*segs):
    out = [(1, 0.0)]
    for f, hold in segs: out += [(f, 0.0), (f + 8, 1.0), (f + 8 + hold, 0.85), (f + 16 + hold, 0.0)]
    return out
dev('hatch', 1, GOLD, on2((96, 26), (380, 24)))
dev('drawing_win', 2, PINK, on(137, 30))
dev('phone', 3, LIME, on(222, 40))
dev('tvs', 4, CYAN, on(757, 50))
dev('consoles', 5, LIME, on(830, 40))
dev('kitchen', 6, ORANGE, on(890, 30))
dev('bulbs', 7, GOLD, on(955, 60))
dev('cable', 8, ORANGE, on(1083, 60))
dev('bill', 9, RED, on(1232, 44))
dev('floor', 10, CYAN, on2((1401, 40), (1558, 30)))
dev('family', 11, PINK, on(1800, 30))
dev('calendar', 12, RED, on(2000, 40))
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
# v202: director rule, no highlight outlines
# for d_ in DEV: comp_dev(*d_)
comp_dev('floor', 10, CYAN, on(1548, 50, 0.9, 18))   # v205: the floor's own outline glows on 'through the floor'
gl = N.new('CompositorNodeGlare'); gl.name = 'Glare'; Lk.new(cur, gl.inputs['Image'])
try:
    gl.inputs['Type'].default_value = 'Fog Glow'; gl.inputs['Threshold'].default_value = 1.0; gl.inputs['Strength'].default_value = 0.5
except Exception as e: print('glare', e)
cur = gl.outputs['Image']
cv = N.new('CompositorNodeCurveRGB'); cv.name = 'Grade'; Lk.new(cur, cv.inputs['Image'])
c = cv.mapping.curves[3]; c.points[0].location = (0.0, 0.0); c.points[1].location = (1.0, 1.0)
c.points.new(0.06, 0.04); c.points.new(0.25, 0.18); c.points.new(0.75, 0.85); cv.mapping.update()
hs = N.new('CompositorNodeHueSat'); hs.name = 'Sat'; Lk.new(cv.outputs['Image'], hs.inputs['Image']); hs.inputs['Saturation'].default_value = 1.12
Lk.new(hs.outputs['Image'], out_.inputs[0])
sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
sc.view_settings.exposure = 0.15
print('DEVICES_DONE', len(DEV))
