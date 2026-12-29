# exec'd from anim.py: face lights, the one camera (per-shot PCHIP keys, hard cuts between shots), compositor devices + grade,
# double-vision POV, render settings, save.
for n in list(OB):
    pass
def face_lights(ch, name, energy=35):
    k = OB.new(name + 'Key', bpy.data.lights.new(name + 'Key', 'AREA')); bpy.data.collections['CHAR'].objects.link(k); k.data.size = 0.8
    k.data.color = srgb('#FFE8D2'); k.parent = ch.root; k.location = (1.2, 0.8, 2.1); k.data.energy = energy
    k.rotation_euler = (V((0.1, 0, 1.4)) - V((1.2, 0.8, 2.1))).to_track_quat('-Z', 'Y').to_euler()
    r = OB.new(name + 'Rim', bpy.data.lights.new(name + 'Rim', 'AREA')); bpy.data.collections['CHAR'].objects.link(r); r.data.size = 0.5
    r.data.color = srgb('#BFE8FF'); r.parent = ch.root; r.location = (-1.0, -0.8, 2.0); r.data.energy = energy * 0.7
    r.rotation_euler = (V((0.0, 0, 1.4)) - V((-1.0, -0.8, 2.0))).to_track_quat('-Z', 'Y').to_euler()
face_lights(M, 'Main'); face_lights(W, 'Woman', 30)

camd = bpy.data.cameras.new('FilmCam'); cam = OB.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.02; camd.clip_end = 300; camd.dof.use_dof = True
CK = {s: [] for s in SH}
def ck(s, f, loc, tgt, lens, fs=2.8): CK[s].append((f, V(loc), V(tgt), lens, fs))
def hm(f, up=0.06, fwd=0.05): return M.head(f, up, fwd)
def hw(f, up=0.07, fwd=0.05): return W.head(f, up, fwd)
def em(dx, dy, dz): return E + V((dx, dy, dz))
def mid(a, b, t=0.5): return V(a).lerp(V(b), t)
R = R0
# S1 hook: bright medium close, 3/4 front-left (branch side), slow push; S2 pull back wide: river, rod, bobber
ck(1, 1, R + V((-1.50, 2.05, 1.74)), hm(1, 0.0, 0.0) + V((-0.25, 0.25, 0.05)), 30, 5.6); ck(1, 42, R + V((-0.95, 1.45, 1.66)), hm(42, 0.0, 0.0), 42, 4)
ck(1, 88, R + V((-0.70, 1.15, 1.64)), hm(88, 0.0, 0.0), 50, 4)
ck(2, 89, R + V((1.7, -1.7, 1.8)), R + V((0.05, 0.9, 1.0)), 22, 5.6); ck(2, 144, R + V((1.5, -1.4, 1.75)), R + V((0.1, 1.1, 0.95)), 24, 5.6)
# S3 pour: front-right close on his tilted face, slow orbit + push
ck(3, 145, R + V((-0.55, 0.95, 1.28)), hm(145, 0.12, 0.0), 30, 4); ck(3, 262, R + V((-0.42, 0.90, 1.30)), hm(262, 0.12, 0.0), 36, 4)
# S4 eye macro: bark sliver on the lashes, drops, slip; seed glint under the lid
# S5 front medium: flick, shrug, grin; recast -> follow the line to the bobber plop
ck(5, 364, R + V((-0.90, 1.35, 1.60)), hm(364, 0.0, 0.0), 38, 4); ck(5, 430, R + V((-0.78, 1.22, 1.60)), hm(430, 0.0, 0.0), 44, 4)
ck(5, 436, R + V((1.7, -1.7, 1.8)), R + V((0.15, 1.2, 0.9)), 22, 5.6); ck(5, 474, R + V((1.6, -1.55, 1.75)), R + V((0.12, 1.45, 0.75)), 23, 5.6)
# S6 bedroom calendar, tilt down to the bed
CALP = OB['Calendar'].location.copy()
# S6 3D bedroom: MAIN asleep in bed, the calendar flips on the wall above him (never full-frame)
ck(6, 475, V((80.80, 0.95, 1.50)), V((80.15, 2.15, 1.22)), 24, 4); ck(6, 574, V((80.70, 1.10, 1.46)), V((80.15, 2.15, 1.20)), 28, 4)
# S7 MAIN waking: high side, push in
ck(65, 575, V((80.85, 1.25, 1.50)) + V((0.05, -0.04, 0.03)), hm(595, 0.0, 0.0), 38, 4); ck(65, 594, V((80.85, 1.25, 1.50)) + V((0.01, -0.01, 0.006)), hm(595, 0.0, 0.0), 39.6, 4)
ck(7, 595, V((80.85, 1.25, 1.50)), hm(595, 0.0, 0.0), 40, 4); ck(7, 726, V((80.60, 1.45, 1.42)), hm(726, 0.0, 0.0), 58, 4)
# S8 clinic: over his shoulder to the chart, dolly round to profile
CH = V((20.55, 0.85, 1.42))      # chart on its stand in front of him
ck(8, 727, V((20.35, 0.10, 1.38)), hm(727, 0.0, 0.0), 40, 4); ck(8, 864, V((20.15, 0.28, 1.36)), hm(864, 0.0, 0.0), 55, 4)
# S9 POV double vision of the chart
POV0 = hm(958, 0.0, 0.0) + (CH - hm(958, 0.0, 0.0)).normalized() * 0.22   # in front of his eyes (never inside the head)
ck(9, 865, V((20.35, -0.95, 1.42)), V((19.94, 0.87, 1.36)), 23, 4); ck(9, 957, V((20.32, -0.82, 1.41)), V((19.96, 0.87, 1.36)), 25, 4)
ck(95, 958, POV0, CH, 28, 8); ck(95, 1017, POV0 + V((0.03, 0, 0)), CH, 31, 8)
# S10 doctor + penlight: two-shot from his front-right, then her face reacting
ck(10, 1018, V((20.55, 0.05, 1.45)), mid(hm(1018), hw(1018), 0.5), 32, 4); ck(10, 1100, V((20.45, 0.15, 1.42)), mid(hm(1100), hw(1100), 0.5), 36, 4)
wdir = V((math.cos(math.radians(-135 + 45)), math.sin(math.radians(-135 + 45)), 0))
ck(10, 1104, hw(1104, 0.0, 0.0) + wdir * 1.05 + V((0, 0, -0.25)), hw(1104, 0.0, 0.0), 60, 2.8); ck(10, 1149, hw(1149, 0.0, 0.0) + wdir * 0.95 + V((0, 0, -0.25)), hw(1149, 0.0, 0.0), 66, 2.8)
# eye macro shots
SP = OB['SeedPivot']
def seedw(f): sc.frame_set(f); bpy.context.view_layer.update(); return SP.matrix_world.translation.copy()
ck(111, 1240, V((20.26, 0.21, 1.37)), hm(1240, 0.0, 0.0), 54, 2.8); ck(111, 1353, V((20.15, 0.30, 1.36)), hm(1353, 0.0, 0.0), 65, 2.8)
ck(121, 1531, hw(1531, 0.0, 0.0) + wdir * 1.0 + V((0, 0, -0.25)), hw(1531, 0.0, 0.0), 60, 2.8); ck(121, 1620, hw(1620, 0.0, 0.0) + wdir * 0.9 + V((0, 0, -0.25)), hw(1620, 0.0, 0.0), 66, 2.8)
ck(131, 1691, V((20.20, 0.26, 1.37)), hm(1691, 0.0, 0.0), 65, 2.8); ck(131, 1760, V((20.12, 0.32, 1.36)), hm(1760, 0.0, 0.0), 75, 2.8)
ck(15, 1900, V((20.60, -0.16, 1.60)), hm(1900, 0.0, 0.0), 32, 2.8); ck(15, FEND, V((20.08, 0.33, 1.52)), hm(FEND, 0.0, 0.0), 58, 2.8)
ck(122, 1444, V((20.25, 0.22, 1.37)), hm(1444, 0.0, 0.0), 58, 2.8); ck(122, 1500, V((20.16, 0.29, 1.36)), hm(1500, 0.0, 0.0), 68, 2.8)
ck(141, 1851, hw(1851, 0.0, 0.0) + wdir * 1.0 + V((0, 0, -0.25)), hw(1851, 0.0, 0.0), 60, 2.8); ck(141, 1899, hw(1899, 0.0, 0.0) + wdir * 0.9 + V((0, 0, -0.25)), hw(1899, 0.0, 0.0), 66, 2.8)


# v207: eye close-ups on MAIN's real face (left eye, brow and nose bridge in frame), camera pushing in, no DoF blur
def eyec(f):
    sc.frame_set(f); bpy.context.view_layer.update(); return M_RIG.matrix_world @ M_RIG.pose.bones[P + 'LeftEye'].head
def eyecam(f, dist, side=0.33, up=0.18):
    sc.frame_set(f); bpy.context.view_layer.update(); R3 = OB['MAIN_ROOT'].matrix_world.to_3x3().normalized()
    pb = M_RIG.pose.bones[P + 'Head']; Dh = (M_RIG.matrix_world @ pb.matrix).to_3x3().normalized() @ (M_RIG.matrix_world @ pb.bone.matrix_local).to_3x3().normalized().inverted()
    fw, lf, upv = Dh @ (R3 @ V((1, 0, 0))), Dh @ (R3 @ V((0, 1, 0))), Dh @ V((0, 0, 1)); c = eyec(f)   # follows the head's own tilt / turn
    return c + (fw + lf * side + upv * up).normalized() * dist, c + upv * 0.003 - lf * 0.006
def ckeye(s_, f, dist, lens=85, side=0.33, up=0.18):
    loc, tgt = eyecam(f, dist, side, up); ck(s_, f, loc, tgt, lens, 64)

ckeye(4, 274, 0.38, side=0.5, up=0.25); ckeye(4, 363, 0.31, side=0.5, up=0.25)
ckeye(11, 1150, 0.44); ckeye(11, 1239, 0.34)
ckeye(12, 1354, 0.38); ckeye(12, 1443, 0.31)
ckeye(123, 1501, 0.33); ckeye(123, 1530, 0.30)
ckeye(13, 1621, 0.42); ckeye(13, 1690, 0.34)
ckeye(14, 1761, 0.42); ckeye(14, 1850, 0.35)
def key_camera():
    prev = None; cuts = set()
    for s, (a, b) in SH.items():
        ks = sorted(CK[s], key=lambda k: k[0])
        segs = [[ks[0]]]
        for k in ks[1:]:
            if k[0] - segs[-1][-1][0] <= 6: segs.append([k])
            else: segs[-1].append(k)
        for si, seg in enumerate(segs):
            f0 = a if si == 0 else seg[0][0]
            f1 = (segs[si + 1][0][0] - 1) if si + 1 < len(segs) else b
            if si + 1 < len(segs): cuts.add(f1)
            fr = [k[0] for k in seg]
            if len(fr) == 1: fr, seg = [fr[0], fr[0] + 1], [seg[0], seg[0]]
            ch = [pchip(fr, [k[1][i] for k in seg]) for i in range(3)]; ct = [pchip(fr, [k[2][i] for k in seg]) for i in range(3)]
            cl = pchip(fr, [k[3] for k in seg]); cf = pchip(fr, [k[4] for k in seg])
            for f in range(f0, f1 + 1):
                loc = V([c(f) for c in ch]); tgt = V([c(f) for c in ct])
                e = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
                if prev is not None: e.make_compatible(prev)
                prev = e
                cam.location = loc; cam.rotation_euler = e; camd.lens = cl(f)
                camd.dof.focus_distance = max(0.1, (tgt - loc).length); camd.dof.aperture_fstop = max(2.0, cf(f))
                cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
                camd.keyframe_insert('lens', frame=f); camd.dof.keyframe_insert('focus_distance', frame=f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
        cuts.add(b)
    for idb in (cam, camd):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT' if int(round(k.co.x)) in cuts else 'LINEAR'
    return cuts
CUTS = key_camera(); sc['cuts'] = sorted(CUTS)

# ---------------------------------------------------------------- compositor: outlines by object index, double vision, glare, grade
ng = bpy.data.node_groups.new('CompWTF', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
N = ng.nodes; Lk = ng.links
rl_ = N.new('CompositorNodeRLayers'); out_ = N.new('NodeGroupOutput')
vl = sc.view_layers[0]; vl.use_pass_object_index = True
cur = rl_.outputs['Image']
LIME, PINK, CYAN = '#B6FF3A', '#FF4FA3', '#38E1FF'
def on(f, hold=36, peak=1.0, r=8): return [(1, 0.0), (f, 0.0), (f + r, peak), (f + r + hold, peak * 0.85), (f + 2 * r + hold, 0.0)]
def glow(spans, r=18):
    # own-outline glow only while the VO names the subject, ~0.3 s fade in/out (client rule Dec 28)
    k = [(1, 0.0)]
    for a_, b_ in spans: k += [(a_ - r, 0.0), (a_, 1.0), (b_, 1.0), (b_ + r, 0.0)]
    return k
DEV = [('root', 12, CYAN, glow([(T(29.24), T(30.5))])),                          # "3 millimeter root"
       ('bark', 13, '#FFB13A', glow([(T(5.34), T(5.9))])),                            # "piece of bark"
       ('needle', 14, PINK, glow([(T(27.36), T(28.0))]))]                             # "a needle"
DEV = [d_ for d_ in DEV if d_[3]]
def comp_dev(name, idx, col, ramp):
    global cur
    idm = N.new('CompositorNodeIDMask'); idm.name = 'IDM_' + name
    Lk.new(rl_.outputs['Object Index'] if 'Object Index' in rl_.outputs else rl_.outputs['IndexOB'], idm.inputs['ID value'])
    idm.inputs['Index'].default_value = idx; idm.inputs['Anti-Alias'].default_value = True
    mb_ = N.new('CompositorNodeBlur'); mb_.name = 'MBL_' + name; Lk.new(idm.outputs['Alpha'], mb_.inputs['Image']); mb_.inputs['Size'].default_value = (4, 4)
    th = N.new('ShaderNodeMapRange'); th.clamp = True; th.inputs['From Min'].default_value = 0.3; th.inputs['From Max'].default_value = 0.65
    Lk.new(mb_.outputs['Image'], th.inputs['Value']); msk = th.outputs['Result']
    st = N.new('ShaderNodeValue'); st.name = 'STR_' + name
    for f, v in ramp: st.outputs[0].default_value = v; st.outputs[0].keyframe_insert('default_value', frame=f)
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
# double vision (S9 POV only): a shifted second copy mixed in; the split widens on "twice"
tr = N.new('CompositorNodeTranslate'); tr.name = 'DV_shift'; Lk.new(cur, tr.inputs['Image'])
dvx = N.new('ShaderNodeValue'); dvx.name = 'DV_X'; dvf = N.new('ShaderNodeValue'); dvf.name = 'DV_F'
for f, x, fa in ((1, 0, 0), (957, 0, 0), (958, 14, 0.40), (968, 30, 0.5), (990, 70, 0.5), (1017, 78, 0.5), (1018, 0, 0)):
    dvx.outputs[0].default_value = x; dvx.outputs[0].keyframe_insert('default_value', frame=f)
    dvf.outputs[0].default_value = fa; dvf.outputs[0].keyframe_insert('default_value', frame=f)
for nd_ in (dvx, dvf):
    for fc in iter_fcurves(ng.animation_data.action):
        if nd_.name in fc.data_path:
            for k in fc.keyframe_points:
                if int(k.co.x) in (957, 1017): k.interpolation = 'CONSTANT'
Lk.new(dvx.outputs[0], tr.inputs['X'])
try: tr.inputs['Y'].default_value = 0
except Exception: pass
dvm = N.new('ShaderNodeMix'); dvm.data_type = 'RGBA'; dvm.blend_type = 'MIX'; Lk.new(dvf.outputs[0], dvm.inputs['Factor'])
Lk.new(cur, dvm.inputs[6]); Lk.new(tr.outputs['Image'], dvm.inputs[7]); cur = dvm.outputs[2]
gl = N.new('CompositorNodeGlare'); gl.name = 'Glare'; Lk.new(cur, gl.inputs['Image'])
try: gl.inputs['Type'].default_value = 'Fog Glow'; gl.inputs['Threshold'].default_value = 1.0; gl.inputs['Strength'].default_value = 0.5
except Exception as e_: print('glare', e_)
cur = gl.outputs['Image']
cv = N.new('CompositorNodeCurveRGB'); cv.name = 'Grade'; Lk.new(cur, cv.inputs['Image'])
c_ = cv.mapping.curves[3]; c_.points[0].location = (0.0, 0.0); c_.points[1].location = (1.0, 1.0)
c_.points.new(0.06, 0.035); c_.points.new(0.25, 0.18); c_.points.new(0.75, 0.82); cv.mapping.update()
hs = N.new('CompositorNodeHueSat'); hs.name = 'Sat'; Lk.new(cv.outputs['Image'], hs.inputs['Image']); hs.inputs['Saturation'].default_value = 1.3
el = N.new('CompositorNodeEllipseMask'); el.inputs['Size'].default_value = (0.95, 0.85)
blv = N.new('CompositorNodeBlur'); Lk.new(el.outputs['Mask'], blv.inputs['Image']); blv.inputs['Size'].default_value = (220, 220)
vm = N.new('ShaderNodeMapRange'); Lk.new(blv.outputs['Image'], vm.inputs['Value']); vm.inputs['To Min'].default_value = 0.85; vm.inputs['To Max'].default_value = 1.0
vx = N.new('ShaderNodeMix'); vx.data_type = 'RGBA'; vx.blend_type = 'MULTIPLY'; vx.inputs['Factor'].default_value = 1.0
Lk.new(hs.outputs['Image'], vx.inputs[6]); Lk.new(vm.outputs['Result'], vx.inputs[7])
Lk.new(vx.outputs[2], out_.inputs[0])
sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = -1.75

# ---------------------------------------------------------------- render settings (final) + VO
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = FEND
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 16
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = 'START'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
r.filepath = '//render/WTF-004_####.png'
if 'LIB' in bpy.data.collections: bpy.data.collections['LIB'].hide_render = True
if not sc.sequence_editor: sc.sequence_editor_create()
for s_ in list(sc.sequence_editor.strips_all): sc.sequence_editor.strips.remove(s_)
try: sc.sequence_editor.strips.new_sound('VO', VO, 1, 1)
except Exception as e_: print('VO strip', e_)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT)
