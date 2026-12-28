# exec'd from film.py after f_perf: per-range set visibility, highlight devices (compositor outlines by object index), grade
vl.use_pass_object_index = True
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
ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
N = ng.nodes; Lk = ng.links
rl_ = N.new('CompositorNodeRLayers'); out_ = N.new('NodeGroupOutput')
cur = rl_.outputs['Image']
DEV = []
def dev(name, idx, col, ramp): DEV.append((name, idx, col, ramp))
# client rule (Dec 28): no rings or circles; the subject's OWN silhouette edge glows neon (original colours kept), ONLY while the VO
# names it, fading in/out over ~0.3 s (18 frames). Windows are in VO frames (word start -> word end, from FIC-002_VO.words.json),
# mapped back to the provisional timeline through the anchors so that retime_to_vo.py lands them exactly on the words.
import json as _json, os as _os
_ANC = [(o, n) for o, n, _ in _json.load(open(_os.path.join(HERE, 'FIC-002.anchors.json')))['anchors']]
def _unwarp(v):
    for (a0, b0), (a1, b1) in zip(_ANC, _ANC[1:]):
        if v <= b1: return a0 + (v - b0) * (a1 - a0) / (b1 - b0)
    return _ANC[-1][0] + (v - _ANC[-1][1])
FADE = 18
def vo(*wins, peak=1.0):
    out = [(1, 0.0)]
    for a, b in wins:
        out += [(_unwarp(a), 0.0), (_unwarp(a + FADE), peak), (_unwarp(b), peak), (_unwarp(b + FADE), 0.0)]
    return out
dev('menu_page', 1, GOLD, vo((74, 130)))          # "has no menu"
dev('cloches', 2, WHITE, vo((239, 280)))          # "brings you the meal"
dev('soup', 3, CYAN, vo((594, 641)))              # "hospital soup"
dev('cake', 4, LIME, vo((822, 873), (1374, 1436)))  # "cheap birthday cake" / "the exact cake"
dev('cake_no', 4, RED, vo((945, 1000)))           # "he hates cake"
dev('marks', 5, PINK, vo((822, 873), (1374, 1436)))  # rose + $4.99 sticker are part of that cake: same words
dev('banner', 6, LIME, vo((1279, 1320)))          # "birthday party"
dev('crumb', 8, ORANGE, vo((1850, 1930)))         # "one tiny bite"
dev('redlight', 9, RED, vo((2142, 2176)))         # "red light"
dev('receipt', 10, LIME, vo((2444, 2500), (2601, 2680)))  # "restaurant receipt" / "final meal confirmed"
# (v203 'fork' highlight removed: the VO never names the fork)
def _fc_lin(tree, node):
    ad = tree.animation_data
    if not ad or not ad.action: return
    for fc in _iter_fc(ad.action):
        if node.name in fc.data_path:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
def _iter_fc(act):
    for layer in getattr(act, 'layers', []):
        for strip in layer.strips:
            for cb in getattr(strip, 'channelbags', []):
                yield from cb.fcurves
    yield from getattr(act, 'fcurves', [])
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
    _fc_lin(ng, st)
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
