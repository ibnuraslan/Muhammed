# exec'd from film.py: highlight devices (compositor outlines by object index, 3D rings, the BANNED stamp, the vision blur),
# the NL-K grade, then camera.py.
vl.use_pass_object_index = True
LIME, PINK, CYAN, RED = '#B6FF3A', '#FF5FB0', '#38E8F0', '#FF3A3A'
for g in GL['S']: g.pass_index = 2
GT.pass_index = 3; GN.pass_index = 3; GC_.pass_index = 3
for p_ in PAD: p_.pass_index = 5
WR.pass_index = 6
for g in GH: g.pass_index = 7

def pop(o, f_in, dur=7, f_out=None, s1=1.0, over=1.18):
    key_hide(o, max(1, f_in - 1), True); key_hide(o, f_in, False)
    for f, s in ((max(1, f_in - 1), 0.001), (f_in, 0.001), (f_in + int(dur * 0.65), s1 * over), (f_in + dur, s1)):
        o.scale = (s, s, s); o.keyframe_insert('scale', frame=f)
    if f_out:
        o.scale = (s1, s1, s1); o.keyframe_insert('scale', frame=f_out - 6); o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=f_out)
        key_hide(o, f_out + 1, True)

def ring(name, loc, normal, radius, col, f_in, f_out, minor=0.004, strength=10.0, parent=None):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = minor; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(63); sp.use_cyclic_u = True
    for i in range(64):
        a = 2 * math.pi * i / 64; sp.points[i].co = (radius * math.cos(a), radius * math.sin(a), 0, 1)
    o = OB.new(name, cu); C_DEV.objects.link(o); cu.materials.append(emit_mat(name + '_M', col, strength))
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = V(normal).to_track_quat('Z', 'Y').to_euler()
    o.visible_shadow = False
    pop(o, f_in, 7, f_out=f_out, over=1.2)
    return o

# D: red alarm pulse ring round SECOND's right glove at "far more damage" (f195), expanding twice
for k in range(2):
    r_ = ring('DamageRing%d' % k, (0, 0, 0.17), (0, 0, 1), 0.09, RED, 192 + k * 10, 192 + k * 10 + 24, 0.004, 12.0, parent=GL['S'][0])
    for f, s in ((192 + k * 10 + 5, 1.0), (192 + k * 10 + 24, 2.0)):
        r_.scale = (s, s, s); r_.keyframe_insert('scale', frame=f)
# D: pink ring on the son's bruise (f605 "unusually damaged") and again at the macro (f652)
for k, (fa, fb) in enumerate(((605, 648), (652, 716))):
    r_ = ring('BruiseRing%d' % k, (0, 0, 0), (0, 0, 1), 0.034, PINK, fa, fb, 0.0022, 10.0, parent=br)
    r_.rotation_euler = (0, 0, 0)
    for f, s in ((fa + 7, 1.0), (fb - 6, 1.12)):
        r_.scale = (s, s, s); r_.keyframe_insert('scale', frame=f)
# D: red rings round the three holes (1437 / 1447 / 1457 "small holes")
for i, (hd, tf) in enumerate(HOLES):
    rh = ring('HoleRing%d' % i, (0, 0, 0), (0, 0, 1), 0.016, RED, 1437 + 10 * i, 1488, 0.0016, 12.0, parent=hd)
# v202 (director review: no glowing outlines): the damage / bruise / hole highlight rings are removed
for o_ in [o_ for o_ in bpy.data.objects if o_.name.startswith(('DamageRing', 'BruiseRing', 'HoleRing'))]: bpy.data.objects.remove(o_, do_unlink=True)
# D: BANNED stamp over the gloves on the hook (f2271), red ring + text, non-mirrored, facing the corridor (+Y)
cu = bpy.data.curves.new('BannedText', 'FONT'); cu.body = 'BANNED'; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.size = 0.13
cu.font = bpy.data.fonts.load(os.path.join(REPO, 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')); cu.extrude = 0.004
bt = OB.new('BannedText', cu); C_DEV.objects.link(bt); cu.materials.append(emit_mat('BannedM', RED, 9.0))
bt.location = HOOK + V((0, 0.12, -0.32)); bt.rotation_euler = (math.radians(90), math.radians(12), math.radians(180))
bt.visible_shadow = False
pop(bt, 2272, 8, f_out=2446, over=1.35)
# v206 (client: no circles or rings): the BANNED ring is gone; the hooked gloves' own outline glows (DEV hook_gloves below)
# D: lime outline on the plaster wrap (f2666 "plaster"), cyan on the padding pieces (2520), lime on the loaded glove (f67, f960)

# ---------------- compositor: outlines by object index, vision blur (S11 POV), grade
ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
N = ng.nodes; Lk = ng.links
rl_ = N.new('CompositorNodeRLayers'); out_ = N.new('NodeGroupOutput')
cur = rl_.outputs['Image']
DEV = []
def dev(name, idx, col, ramp): DEV.append((name, idx, col, ramp))
def on(f, hold=36, peak=1.0, r=8): return [(1, 0.0), (f, 0.0), (f + r, peak), (f + r + hold, peak * 0.85), (f + 2 * r + hold, 0.0)]
dev('glove_s01', 2, LIME, on(67, 40))
dev('glove_s06', 2, LIME, on(958, 70))
dev('glove_s08', 3, LIME, on(1150, 30))
dev('glove_table', 3, LIME, on(1330, 50))
dev('padding', 5, CYAN, on(2522, 90, 0.9))
dev('plaster', 6, LIME, on(2664, 56))
dev('hook_gloves', 7, RED, on(2268, 60, 0.8))
def comp_dev(name, idx, col, ramp):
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
DEV = [('hook_gloves', 7, '#FF2E6E', on(2272, 22, 1.0, r=18))]   # v206: the one highlight: neon edge on the BANNED gloves while the VO names them, 0.3 s fades
for d_ in DEV: comp_dev(*d_)
# vision blur (S11 POV 1890-2004): blurred + ghost-offset double image, keyed amount
vb = N.new('ShaderNodeValue'); vb.name = 'VisionAmt'
for f, v in ((1, 0.0), (FEND, 0.0)):          # v202: POV in focus (director review)
    vb.outputs[0].default_value = v; vb.outputs[0].keyframe_insert('default_value', frame=f)
bl_v = N.new('CompositorNodeBlur'); bl_v.name = 'VisionBlur'; Lk.new(cur, bl_v.inputs['Image']); bl_v.inputs['Size'].default_value = (14, 14)
tr_v = N.new('CompositorNodeTranslate'); tr_v.name = 'VisionGhost'; Lk.new(bl_v.outputs['Image'], tr_v.inputs['Image'])
try:
    tr_v.inputs['X'].default_value = 38; tr_v.inputs['Y'].default_value = 6
except Exception as e: print('translate', e)
gh_ = N.new('ShaderNodeMix'); gh_.data_type = 'RGBA'; gh_.inputs['Factor'].default_value = 0.42
Lk.new(bl_v.outputs['Image'], gh_.inputs[6]); Lk.new(tr_v.outputs['Image'], gh_.inputs[7])
vm_ = N.new('ShaderNodeMix'); vm_.data_type = 'RGBA'; Lk.new(vb.outputs[0], vm_.inputs['Factor']); Lk.new(cur, vm_.inputs[6]); Lk.new(gh_.outputs[2], vm_.inputs[7])
cur = vm_.outputs[2]
gl = N.new('CompositorNodeGlare'); gl.name = 'Glare'; Lk.new(cur, gl.inputs['Image'])
try:
    gl.inputs['Type'].default_value = 'Fog Glow'; gl.inputs['Threshold'].default_value = 1.0; gl.inputs['Strength'].default_value = 0.5
except Exception as e: print('glare', e)
cur = gl.outputs['Image']
cv = N.new('CompositorNodeCurveRGB'); cv.name = 'Grade'; Lk.new(cur, cv.inputs['Image'])
c = cv.mapping.curves[3]; c.points[0].location = (0.0, 0.0); c.points[1].location = (1.0, 1.0)
c.points.new(0.06, 0.05); c.points.new(0.25, 0.19); c.points.new(0.75, 0.83); cv.mapping.update()
hs = N.new('CompositorNodeHueSat'); hs.name = 'Sat'; Lk.new(cv.outputs['Image'], hs.inputs['Image']); hs.inputs['Saturation'].default_value = 1.06
el = N.new('CompositorNodeEllipseMask'); el.inputs['Size'].default_value = (0.95, 0.85)
bl = N.new('CompositorNodeBlur'); Lk.new(el.outputs['Mask'], bl.inputs['Image']); bl.inputs['Size'].default_value = (220, 220)
vm = N.new('ShaderNodeMapRange'); Lk.new(bl.outputs['Image'], vm.inputs['Value']); vm.inputs['To Min'].default_value = 0.85; vm.inputs['To Max'].default_value = 1.0
vx = N.new('ShaderNodeMix'); vx.data_type = 'RGBA'; vx.blend_type = 'MULTIPLY'; vx.inputs['Factor'].default_value = 1.0
Lk.new(hs.outputs['Image'], vx.inputs[6]); Lk.new(vm.outputs['Result'], vx.inputs[7])
Lk.new(vx.outputs[2], out_.inputs[0])
sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.view_settings.exposure = -0.35
print('DEVICES_DONE', len(DEV))
exec(open(os.path.join(HERE, 'camera.py')).read())
