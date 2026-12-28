# exec'd from film.py: highlight devices (compositor rims / fills by object index, rings, labels, bore dashes) + the NL-K grade.
vl.use_pass_object_index = True
LIME, CYAN, RED, WHITE = '#B6FF3A', '#38E8F0', '#FF3A3A', '#FFFFFF'
IDX = {'Tube': 1, 'CyCannula': 2, 'CyHub': 2, 'CyHubRing': 2, 'InkLine': 4, 'TubeCoat': 7, 'MP_LuerHub': 8, 'MP_Cannula': 8,
       'MP_MosqTip': 8, 'Spec_Proboscis': 9, 'SecTube': 11, 'SandGrain': 5}
for n, i in IDX.items():
    if n in OB: OB[n].pass_index = i
for o in OB['Lattice'].children: o.pass_index = 3
leafp = [o for o in OB['MQ_Leaf'].children_recursive if o.type == 'MESH' and o.data.materials and o.data.materials[0].name == 'MQ_Proboscis']
for o in leafp: o.pass_index = 10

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
    o.location = loc; o.rotation_euler = V(normal).to_track_quat('Z', 'Y').to_euler(); o.visible_shadow = False
    pop(o, f_in, 7, f_out=f_out, over=1.2); return o

FONT = bpy.data.fonts.load(os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf'))
def label(name, text, loc, size, col, f_in, f_out, cam_obj_name='FilmCam'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = text; cu.font = FONT; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.extrude = size * 0.02
    t = OB.new(name, cu); C_DEV.objects.link(t); cu.materials.append(emit_mat(name + '_M', col, 4.0)); t.location = loc
    # dark pill behind the text for legibility
    w = size * 0.62 * len(text) + size * 0.6
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(w, size * 1.35, size * 0.05), verts=bm.verts)
    pill = mesh_obj(name + '_Pill', bm, [glossy(name + '_PillM', '#0C2A33', 0.4, alpha=0.82)], C_DEV, smooth=False)
    bevel_all(pill, size * 0.3, 4); pill.parent = t; pill.location = (0, 0, -size * 0.06)
    t.visible_shadow = False; pill.visible_shadow = False
    for o_ in (t, pill): o_.visible_glossy = False; o_.visible_transmission = False
    pop(t, f_in, 7, f_out=f_out, over=1.15); key_hide(pill, max(1, f_in - 1), True); key_hide(pill, f_in, False); key_hide(pill, f_out + 1, True)
    return t
LABELS = []
# v205 (client rule Dec 28 + director audit): no DA KRAS FILMS logo on the printer base
_lp = OB['MP_LogoPlate']; _lp.animation_data_clear(); _lp.hide_render = True; _lp.hide_viewport = True
SC = ST['CY']
# v205 (client rule Dec 28): NO rings or circles. The three former ring highlights (lumen 'hollow' 373, monitor tube image
# 'useful' 247, sand grain 'grain' 1493) are now neon glows on the subject's OWN outline (compositor devices below), timed to the word.
OB['TubeSection'].pass_index = 12; OB['MonitorScreen'].pass_index = 13
# D6 labels (S4c "thin" 528; S11c "normal" 1748)
TIPW_ = SC + V((0.20 - 0.36, 0.0, 0.004))
# v205: floating label removed (director audit) # LABELS.append(label('LblHair', 'human hair', TIPW_ + V((0.012, 0.034, 0.024)), 0.0034, WHITE, 522, 584))
# v205: floating label removed (director audit) # LABELS.append(label('LblTube', 'mosquito tube', TIPW_ + V((0.016, -0.004, 0.011)), 0.0034, '#C8FF6A', 528, 584))
LX_, LY_ = OB['Lattice'].location.x, OB['Lattice'].location.y
# v205: floating label removed (director audit) # LABELS.append(label('LblNormal', 'normal nozzle', V((LX_ + 0.05, LY_ + 0.24, SC.z + 0.20)), 0.016, '#E8E8E8', 1745, 1800))
# v205: floating label removed (director audit) # LABELS.append(label('LblMosq', 'mosquito tube', V((LX_ + 0.055, LY_ - 0.06, SC.z + 0.055)), 0.009, '#C8FF6A', 1752, 1800))
# D7 cyan dashes racing down the bore (S4b "straight" 437)
SB = ST['BORE']; M_DASHC = emit_mat('BoreDash', CYAN, 12)
for k in range(26):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(0.03, 0.03, 0.22), verts=bm.verts)
    d_ = mesh_obj('BoreDash%02d' % k, bm, [M_DASHC], C_DEV, smooth=False); d_.location = SB + V((0, -0.42, -1.0 - k * 0.5)); d_.visible_shadow = False
    pop(d_, 420 + k * 2, 4, f_out=476 + k, over=1.4)

# ---------------- compositor: rims / fills by object index, glare, grade, vignette
ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
N = ng.nodes; Lk = ng.links
rl_ = N.new('CompositorNodeRLayers'); out_ = N.new('NodeGroupOutput')
cur = rl_.outputs['Image']
DEV = []
def dev(name, idx, col, kind, ramp): DEV.append((name, idx, col, kind, ramp))
def on(f, hold=12, peak=1.0, r=18): return [(1, 0.0), (f - r, 0.0), (f, peak), (f + hold, peak * 0.9), (f + hold + r, 0.0)]    # v205: 0.3 s fade in/out (client rule)
dev('spec_prob', 9, CYAN, 'outline', on(78, 16))
dev('monitor_tube', 13, LIME, 'outline', on(247, 10))      # v205: was RingMonitor
dev('lumen', 12, CYAN, 'outline', on(373, 18))             # v205: was RingLumen
dev('grain', 5, '#E8FFFF', 'outline', on(1493, 22))        # v205: was RingGrain
dev('tube_red', 1, RED, 'outline', on(699, 14))
dev('coat_lime', 7, LIME, 'outline', on(902, 20))
dev('needle', 2, CYAN, 'outline', on(1024, 16))
dev('printhead', 8, CYAN, 'outline', on(1114, 14))
# (S9b tube rim dropped: on the transparent cut walls both outline and fill shimmered; the ink front carries the beat)
dev('line', 4, LIME, 'outline', on(1422, 16))
dev('lattice_rim', 3, LIME, 'outline', on(1639, 18))    # v205: outline, not a colour fill (keeps its colours)
dev('leaf_prob', 10, CYAN, 'outline', on(1934, 18))
dev('nozzle_tube', 1, CYAN, 'outline', on(2062, 12))
dev('nozzle_luer', 2, CYAN, 'outline', on(2062, 12))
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
    if kind == 'outline':
        dl = N.new('CompositorNodeDilateErode'); dl.name = 'DIL_' + name; Lk.new(msk, dl.inputs['Mask'])
        try: dl.inputs['Type'].default_value = 'Distance'
        except Exception: pass
        dl.inputs['Size'].default_value = 6
        sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.use_clamp = True; Lk.new(dl.outputs['Mask'], sub.inputs[0]); Lk.new(msk, sub.inputs[1])
        bl = N.new('CompositorNodeBlur'); bl.name = 'BLR_' + name; Lk.new(sub.outputs[0], bl.inputs['Image']); bl.inputs['Size'].default_value = (3, 3)
        src = bl.outputs['Image']; gain = 1.8
    else:
        src = msk; gain = 0.9
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; Lk.new(src, mul.inputs[0]); Lk.new(st.outputs[0], mul.inputs[1])
    mul2 = N.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; Lk.new(mul.outputs[0], mul2.inputs[0]); mul2.inputs[1].default_value = gain
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'ADD' if kind == 'outline' else 'SCREEN'; mx.clamp_factor = False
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
c.points.new(0.06, 0.04); c.points.new(0.25, 0.20); c.points.new(0.75, 0.82); cv.mapping.update()
hs = N.new('CompositorNodeHueSat'); hs.name = 'Sat'; Lk.new(cv.outputs['Image'], hs.inputs['Image']); hs.inputs['Saturation'].default_value = 0.92
el = N.new('CompositorNodeEllipseMask'); el.inputs['Size'].default_value = (0.95, 0.85)
bl = N.new('CompositorNodeBlur'); Lk.new(el.outputs['Mask'], bl.inputs['Image']); bl.inputs['Size'].default_value = (220, 220)
vm = N.new('ShaderNodeMapRange'); Lk.new(bl.outputs['Image'], vm.inputs['Value']); vm.inputs['To Min'].default_value = 0.84; vm.inputs['To Max'].default_value = 1.0
vx = N.new('ShaderNodeMix'); vx.data_type = 'RGBA'; vx.blend_type = 'MULTIPLY'; vx.inputs['Factor'].default_value = 1.0
Lk.new(hs.outputs['Image'], vx.inputs[6]); Lk.new(vm.outputs['Result'], vx.inputs[7])
Lk.new(vx.outputs[2], out_.inputs[0])
sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - High Contrast'      # style gate 5/5 + NL-K (measured on sample EXRs, see STATUS 18:30)
sc.view_settings.exposure = -1.0
print('DEVICES_DONE', len(DEV))
