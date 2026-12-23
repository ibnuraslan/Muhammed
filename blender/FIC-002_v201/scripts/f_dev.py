# exec'd from film.py after f_perf: per-range set visibility, highlight devices (compositor outlines by object index), grade
vl.use_pass_object_index = True
def _has_hide(o_):
    ad = o_.animation_data
    return ad is not None and ad.action is not None and any(fc.data_path == 'hide_render' for fc in iter_fcurves(ad.action))
_SETR = {'SET_R': (1, 1366), 'SET_H': (1367, 2582), 'SET_C': (2583, 3510)}
# merge each set's static meshes into one object (fewer objects with keyed visibility = much faster per-frame sync)
def merge_static(cname):
    c = bpy.data.collections[cname]
    obs = [o_ for o_ in sc.objects if c in o_.users_collection and o_.type == 'MESH' and o_.parent is None and not o_.children
           and o_.animation_data is None and not o_.constraints and o_.pass_index == 0 and not o_.hide_render
           and not o_.name.startswith(('C_Sky',))]
    if len(obs) < 2: return
    bpy.ops.object.select_all(action='DESELECT')
    for o_ in obs: o_.select_set(True)
    vl.objects.active = obs[0]
    bpy.ops.object.convert(target='MESH')          # applies modifiers, makes data single-user
    bpy.ops.object.join()
    j = vl.objects.active; j.name = cname + '_MERGED'
    print('MERGED', cname, len(obs), 'objects ->', len(j.data.polygons), 'faces')
if not os.environ.get('FM_NOMERGE'):
    for cn in _SETR: merge_static(cn)
def _set_of(o_):
    for c_ in o_.users_collection:
        if c_.name in _SETR: return c_.name
    return None
for o_ in list(sc.objects):
    sn = _set_of(o_)
    if sn is None or o_.hide_render or _has_hide(o_): continue
    show_ranges(o_, [_SETR[sn]])
GOLD, LIME, PINK, CYAN, RED, WHITE, ORANGE = '#FFC94A', '#B6FF3A', '#FF5FB0', '#38E8F0', '#FF3A3A', '#F4F4F4', '#FF9A2A'
def pidx(objs, i):
    for o_ in objs:
        if o_ is None: continue
        o_.pass_index = i
        for c in getattr(o_, 'children_recursive', []): c.pass_index = i
pidx([mpage, mpage3, covi], 1)
pidx([CLO_W, CLO_M], 2)
pidx([PLATE_W], 3)
pidx([PLATE_M, CAKE, PLATE_H2, CAKE2], 4)
pidx([rose, STK, rose2, STK2], 5)
pidx([ban], 6)
pidx([FORK], 7)
pidx([CRUMB], 8)
pidx([TL_RED] + ([OBJ.get('C_TrafficLight')] if OBJ.get('C_TrafficLight') else []), 9)
pidx([RC2], 10)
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
    for f, hold, col_ in segs: out += [(f, 0.0), (f + 8, 1.0), (f + 8 + hold, 0.85), (f + 16 + hold, 0.0)]
    return out
dev('menu_page', 1, GOLD, on(66, 40))
dev('cloches', 2, WHITE, on(396, 40))
dev('soup', 3, CYAN, on(826, 60))
dev('cake', 4, LIME, on2((1056, 26, 0), (1782, 30, 0)))
dev('cake_no', 4, RED, on(1244, 34))
dev('marks', 5, PINK, on2((1088, 40, 0), (1800, 40, 0)))
dev('banner', 6, LIME, on(1596, 40))
dev('fork', 7, RED, on(2028, 60))
dev('crumb', 8, ORANGE, on(2400, 22))
dev('redlight', 9, RED, on(2696, 40))
dev('receipt', 10, LIME, on2((3096, 60, 0), (3296, 90, 0)))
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
c.points.new(0.06, 0.045); c.points.new(0.25, 0.20); c.points.new(0.75, 0.82); cv.mapping.update()
hs = N.new('CompositorNodeHueSat'); hs.name = 'Sat'; Lk.new(cv.outputs['Image'], hs.inputs['Image']); hs.inputs['Saturation'].default_value = 1.10
Lk.new(hs.outputs['Image'], out_.inputs[0])
sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
sc.view_settings.exposure = 0.2
# B10 cold rim light on his face (ramps 0 -> on 1861-1900, off at 2018)
COLD = area('ColdRim', (HX + 0.9, -0.3, 1.6), (HX, 0.1, 1.15), 0.0, 0.6, '#9FD0FF', C_H)
for f, e in ((1, 0), (1861, 0), (1900, 90), (2018, 90), (2019, 0)): COLD.data.energy = e; COLD.data.keyframe_insert('energy', frame=f)
print('DEVICES_DONE', len(DEV))
