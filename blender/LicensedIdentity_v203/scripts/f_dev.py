# ---- stage 4: highlight devices (rings, panels, grid sweeps, floor pulse, ghost), HUD overlays, compositor outlines + NL-K grade
vl.use_pass_object_index = True
LIME, PINK, CYAN, RED, GREEN = '#B6FF3A', '#FF5FB0', '#38E8F0', '#FF3A3A', '#38EF7D'
def pop(o, f_in, dur=7, f_out=None, s1=1.0, over=1.18):
    key_hide(o, max(1, f_in - 1), True); key_hide(o, f_in, False)
    for f, s in ((max(1, f_in - 1), 0.001), (f_in, 0.001), (f_in + int(dur * 0.65), s1 * over), (f_in + dur, s1)):
        o.scale = (s, s, s); o.keyframe_insert('scale', frame=f)
    if f_out:
        o.scale = (s1, s1, s1); o.keyframe_insert('scale', frame=f_out - 6); o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=f_out)
        key_hide(o, f_out + 1, True)
def ring(name, loc, normal, radius, col, f_in, f_out, minor=0.004, strength=10.0, parent=None, aspect=1.0):
    # v203 director audit: no circles. A thin neon OUTLINE that frames the named subject (rounded rectangle, half-width
    # = radius, half-height = radius * aspect), only while the VO names it.
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = minor * 0.6; cu.bevel_resolution = 3
    hx, hy = radius, radius * aspect; rc = min(hx, hy) * 0.22; pts = []
    for cx, cy, a0 in ((hx - rc, hy - rc, 0), (-hx + rc, hy - rc, 90), (-hx + rc, -hy + rc, 180), (hx - rc, -hy + rc, 270)):
        for k in range(9):
            a = math.radians(a0 + 90 * k / 8); pts.append((cx + rc * math.cos(a), cy + rc * math.sin(a)))
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = True
    for i, (x, y) in enumerate(pts): sp.points[i].co = (x, y, 0, 1)
    o = OB.new(name, cu); C_DEV.objects.link(o); cu.materials.append(emit_mat(name + '_M', col, strength))
    if parent: o.parent = parent; o.location = loc; o.rotation_euler = (0, 0, 0)
    else: o.location = loc; o.rotation_euler = V(normal).to_track_quat('Z', 'Y').to_euler()
    o.visible_shadow = False
    # client rule Dec 28: the outline fades in and out over ~0.3 s (18 frames), no pop/scale, only while the VO names it
    E = cu.materials[0].node_tree.nodes['E'].inputs['Strength']; fd = 18
    for f_, v_ in ((f_in - 1, 0.0), (f_in + fd, strength), (max(f_in + fd, f_out - fd), strength), (f_out, 0.0)):
        E.default_value = v_; E.keyframe_insert('default_value', frame=f_)
    key_hide(o, 1, True); key_hide(o, f_in - 1, False); key_hide(o, f_out + 1, True)
    return o
def at(o, f, d=(0, 0, 0)): sc.frame_set(f); return o.matrix_world @ V(d)
def nrm(o, f): sc.frame_set(f); return (o.matrix_world.to_3x3() @ V((0, 0, 1))).normalized()
# --- rings on named objects (child of the moving prop where it moves)
ring('RingAI', V((0.0, 0.03, 0.006)), None, 0.05, CYAN, 427, 465, parent=TAB, aspect=0.6)
ring('RingAssistant', V((0.0, 0.02, 0.006)), None, 0.028, PINK, 1091, 1140, 0.0025, parent=PH_F)
_tf = EYES(LEAD, 1598); sc.frame_set(1598); _cd = (CAM.matrix_world.translation - _tf).normalized()
pass   # v203: ring on a person removed (no outline possible on a body without a stray rim glow): 'RingThief'
ring('RingThumb', PADP + V((0, 0.01, 0)), V((0, 1, 0)), 0.09, CYAN, 3951, 3995, 0.003, aspect=1.45)
ring('RingApp', V((0.0, -0.03, 0.006)), None, 0.014, LIME, 4232, 4268, 0.0018, parent=PH_L)
ring('RingPhoto', V((-0.05, 0.0, 0.004)), None, 0.03, RED, 4599, 4630, 0.002, parent=PASS, aspect=1.25)
ring('RingPadGreen', PADP + V((0, 0.012, 0)), V((0, 1, 0)), 0.09, GREEN, 5004, 5045, 0.003, aspect=1.45)
ring('RingSignature', V((0.0, -0.065, 0.006)), None, 0.045, CYAN, 2851, 2895, 0.0025, parent=TAB, aspect=0.45)
ring('RingContract2', V((0.0, -0.0, 0.006)), None, 0.10, LIME, 5857, 5900, 0.003, parent=TAB, aspect=1.3)
pass   # v203: ring on a person removed (no outline possible on a body without a stray rim glow): 'RingRally'
# laptop-screen rings (thumbnail / bulletin photo): on the screen plane
ring('RingThumbnail', V((-0.045, 0.02, 0.002)), None, 0.025, RED, 1790, 1815, 0.0018, parent=LAPS, aspect=0.75)
ring('RingBulletin', V((-0.08, -0.01, 0.002)), None, 0.035, RED, 2377, 2410, 0.002, parent=LAPS, aspect=0.75)
# --- verdict / UI panels (emissive RGBA planes in 3D), letters >= 60 px at 1080
def panel(name, img, w, h, loc_fn, f_in, f_out, emit=5.0, face_fn=None):
    p = plane_uv(name, w, h, C_DEV); m = img_mat(name + '_m', U(img), emit=emit); Nn = m.node_tree.nodes
    m.node_tree.links.new(Nn['IMG'].outputs['Alpha'], Nn['Principled BSDF'].inputs['Alpha']); p.data.materials.append(m); p.visible_shadow = False
    for f in range(f_in, f_out + 1, 4):
        p.location = loc_fn(f)
        if face_fn: p.rotation_euler = face_fn(f)
        p.keyframe_insert('location', frame=f); p.keyframe_insert('rotation_euler', frame=f)
    pop(p, f_in, 8, f_out=f_out, over=1.12); return p
def face_cam(f):
    sc.frame_set(f); d = CAM.matrix_world.translation - OB['FilmCam'].matrix_world.translation
    return None
def toward_cam(pos_fn):
    def r(f):
        sc.frame_set(f); c = CAM.matrix_world.translation; p = pos_fn(f); d = (c - p); d.z = 0; d.normalize()
        return Euler((0, 0, math.atan2(d.y, d.x) + math.radians(90)))
    return r
# v203 director audit: no HUD pills in mid-air. The verdict shows on a PHYSICAL wall screen (bezel + display) mounted on
# the wall behind the character: a ray from the camera through a point beside the head finds that wall at build time.
def _wall_hit(c_, d_, start):
    dg_ = bpy.context.evaluated_depsgraph_get(); p_ = c_ + d_ * start
    for _ in range(12):
        hit, loc_, n_, _, ob_, _ = sc.ray_cast(dg_, p_, d_, distance=30.0)
        if not hit: return None
        if ob_.hide_render or ob_.name.startswith(('Main_', 'Dbl_', 'G1_', 'G2_', 'Sup', 'X_', 'Extra_', 'Panel', 'Ring', 'Waveform')) or (ob_.parent and ob_.parent.type == 'ARMATURE') or ob_.name in ('FilmCam',):
            p_ = loc_ + d_ * 0.02; continue
        return loc_, n_.normalized(), ob_.name
    return None
def wall_screen(name, img, f_in, f_out, anchor_fn, w=0.56, h=0.168):
    fm = (f_in + f_out) // 2; sc.frame_set(fm); c_ = CAM.matrix_world.translation.copy(); a_ = anchor_fn(fm)
    d_ = (a_ - c_).normalized(); r_ = _wall_hit(c_, d_, (a_ - c_).length + 0.35)
    if r_ is None: print('WALL_SCREEN none', name); return None
    loc_, n_, hit_ = r_
    if abs(n_.z) > 0.5: print('WALL_SCREEN not a wall', name, hit_); return None
    rot_ = (-n_).to_track_quat('Y', 'Z').to_euler()
    bz = bpy.data.objects.new(name + 'Bezel', bpy.data.meshes.new(name + 'Bezel')); C_DEV.objects.link(bz)
    import bmesh as _bm; bm_ = _bm.new(); _bm.ops.create_cube(bm_, size=1.0); bm_.to_mesh(bz.data); bm_.free()
    bz.scale = (w + 0.05, 0.03, h + 0.05); bz.location = loc_ + n_ * 0.016; bz.rotation_euler = rot_
    bz.data.materials.append(mat_basic(name + 'Bezel_m', '#0E0F12', rough=0.35, metal=0.4))
    sp = plane_uv(name, w, h, C_DEV); sp.location = loc_ + n_ * 0.032; sp.rotation_euler = rot_
    m_ = img_mat(name + '_m', U(img), emit=3.0); sp.data.materials.append(m_); sp.visible_shadow = False
    key_hide(sp, 1, True); key_hide(sp, f_in, False); key_hide(sp, f_out + 1, True)
    print('WALL_SCREEN', name, hit_, tuple(round(x, 2) for x in loc_)); return sp
NRpos = lambda f: EYES(LEAD, f) + V((0, 0, 0.36))
pass   # v203: placed by mcu_pass.py after the final camera: ScreenNotRecognized'
VPpos = lambda f: EYES(DBL, f) + V((0, 0, 0.36))
pass   # v203: placed by mcu_pass.py after the final camera: ScreenVerified'
MPpos = lambda f: EYES(DBL, 1915) + V((0, 0, 0.22))
panel('PanelMatch', 'panel_match.png', 0.36, 0.094, MPpos, 1912, 1955, face_fn=toward_cam(MPpos))
LSv = lambda d: (lambda f, d=V(d): (sc.frame_set(f), LAPS.matrix_world @ d)[1])
LSr = lambda f: (sc.frame_set(f), LAPS.matrix_world.to_euler())[1]
panel('PanelViral', 'panel_viral.png', 0.16, 0.038, LSv((0.0, 0.06, 0.006)), 2105, 2154, 3.5, face_fn=LSr)
panel('PanelWanted', 'panel_wanted.png', 0.14, 0.042, LSv((0.05, 0.05, 0.006)), 2454, 2483, 3.5, face_fn=LSr)
# v203: the floating waveform (with its circle) is removed; the DOUBLE's close-up carries 'same voice'
# cyan scan grid sweeping down the face (S14 f3707-3759 on LEAD, S18 f5177-5217 on the DOUBLE)
def grid_sweep(name, act, f0, f1, col=CYAN):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0012
    for i in range(9):
        sp = cu.splines.new('POLY'); sp.points.add(1); x = -0.12 + 0.03 * i; sp.points[0].co = (x, -0.02, 0, 1); sp.points[1].co = (x, 0.02, 0, 1)
    for j in range(2):
        sp = cu.splines.new('POLY'); sp.points.add(1); sp.points[0].co = (-0.13, -0.02 + 0.04 * j, 0, 1); sp.points[1].co = (0.13, -0.02 + 0.04 * j, 0, 1)
    o = OB.new(name, cu); C_DEV.objects.link(o); cu.materials.append(emit_mat(name + '_M', col, 14.0)); o.visible_shadow = False
    for f in range(f0, f1 + 1, 2):
        t = (f - f0) / max(1, f1 - f0); e = EYES(act, f)
        sc.frame_set(f); fwd = act.WD(f, (1, 0, 0))
        o.location = e + fwd * 0.115 + V((0, 0, 0.14 - 0.30 * t)); o.rotation_euler = Euler((0, 0, math.atan2(fwd.y, fwd.x) + math.radians(90)))
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    show_ranges(o, [(f0, f1)]); return o
grid_sweep('ScanGridLead', LEAD, 3707, 3759); grid_sweep('ScanGridDbl', DBL, 5177, 5217, CYAN)
# blue floor pulse from the desk to the door (S13f-S14a, f3505-3548)
pulse = plane_uv('FloorPulse', 0.6, 0.12, C_DEV); pulse.data.materials.append(emit_mat('FloorPulseM', '#3A8BFF', 12.0)); pulse.visible_shadow = False
pulse.rotation_euler = (math.radians(90), 0, math.radians(90))
for f, x in ((3505, -0.2), (3548, -6.9)):
    pulse.location = OL(x, -0.32, 0.006); pulse.keyframe_insert('location', frame=f)
set_interp(pulse, 'LINEAR'); show_ranges(pulse, [(3505, 3548)])
# lime fill staggered across the screen wall on "every version" (f2655-2725): emission tint on each wall panel
for k, (fr_, pl_) in enumerate(OFF['WALL']):
    m_ = pl_.data.materials[0].copy(); pl_.data.materials[0] = m_; Nn = m_.node_tree.nodes; Ll = m_.node_tree.links; Pn = Nn['Principled BSDF']
    src = Pn.inputs['Emission Color'].links[0].from_socket
    mx = Nn.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (*srgb(LIME), 1); Ll.new(src, mx.inputs[6]); Ll.new(mx.outputs[2], Pn.inputs['Emission Color'])
    f0 = 2655 + k * 7
    for f, v in ((1, 0.0), (f0, 0.0), (f0 + 5, 0.65), (2732, 0.55), (2745, 0.0)):
        mx.inputs['Factor'].default_value = v; mx.inputs['Factor'].keyframe_insert('default_value', frame=f)
    Pn.inputs['Emission Strength'].default_value = 1.2
# ghost reflection of LEAD in the closing glass door (D1), f5590-5680: his baked body as a fading hologram
sc.frame_set(5560); vl.update()
GH = cast.bake_pose(RIGO, [o for o in MAIN.objects if o.type == 'MESH'], 'GhostLead', C_DEV, decimate=0.25)
GH.data.materials.clear(); GH.data.materials.append(holo); GH['holo'] = 0.0; GH.visible_shadow = False
GH.location = (0, 0, 0)
for f, h, dx in ((5588, 0.0, 0.0), (5596, 0.9, 0.0), (5640, 0.8, -0.6), (5680, 0.0, -1.2)):
    GH['holo'] = h; GH.location = V((dx, 0, 0)); GH.keyframe_insert('["holo"]', frame=f); GH.keyframe_insert('location', frame=f)
show_ranges(GH, [(5588, 5680)])
# --- HUD overlays on the camera: CCTV (f1816-1955) and the rally phone video (f1956-2090)
def hud(name, img, f0, f1):
    p = plane_uv(name, 1.0, 1.0, C_DEV); m = img_mat(name + '_m', U(img), emit=1.0); Nn = m.node_tree.nodes; Ll = m.node_tree.links
    Ll.new(Nn['IMG'].outputs['Alpha'], Nn['Principled BSDF'].inputs['Alpha']); Nn['Principled BSDF'].inputs['Base Color'].default_value = (0, 0, 0, 1)
    p.data.materials.append(m); p.visible_shadow = False; p.parent = CAM
    show_ranges(p, [(f0, f1)])
    # keep it filling the frame for the keyed lens: distance 0.1 m, size from the vertical FOV
    for f in range(f0, f1 + 1, 2):
        sc.frame_set(f); lens = camd.lens; h = 2 * 0.1 * (36.0 / 2) / lens; w = h * 9 / 16
        p.location = (0, 0, -0.1); p.rotation_euler = (math.radians(-90), 0, 0); p.scale = (w, 1, h)
        p.keyframe_insert('location', frame=f); p.keyframe_insert('rotation_euler', frame=f); p.keyframe_insert('scale', frame=f)
    return p
HUDS = [('hud_cctv.png', 1816, 1955), ('hud_phone.png', 1956, 2090)]   # composited (a 3D plane at the lens is lost in DOF)
# handheld shake on the rally phone video (camera rotation noise added on top of the keys)
for f in range(1956, 2091):
    sc.frame_set(f); e = CAM.rotation_euler.copy()
    e.x += math.radians(0.9 * math.sin(f * 0.53) + 0.5 * math.sin(f * 1.31)); e.z += math.radians(0.8 * math.sin(f * 0.41 + 1) + 0.4 * math.sin(f * 1.7))
    CAM.rotation_euler = e; CAM.keyframe_insert('rotation_euler', frame=f)
# --- cool rim light on the DOUBLE (follows his head), warm key on the LEAD (follows his head), both on all shots
def follow_light(name, act, off, col, energy, size=0.6, tgt_off=(0, 0, 0)):
    l = OB.new(name, bpy.data.lights.new(name, 'AREA')); C_CH.objects.link(l); l.data.size = size; l.data.color = srgb(col); l.data.energy = energy
    l.parent = act.root; l.location = off; l.rotation_euler = (V(tgt_off) + V((0, 0, 1.5)) - V(off)).to_track_quat('-Z', 'Y').to_euler()
    return l
follow_light('DblRim', DBL, (-0.9, 0.7, 2.0), '#6FE6FF', 90.0); follow_light('DblRim2', DBL, (-0.8, -0.8, 1.9), '#6FE6FF', 60.0)
follow_light('LeadKey', LEAD, (1.0, 0.8, 2.1), '#FFE2C4', 28.0, 0.8)
# --- compositor: outlines by object index (billboard, game screen, DOUBLE's face), glare, NL-K grade
# director rule (Dec 24): no glowing outlines on people or objects -> no object gets an outline index
# ST['billboard'].pass_index = 1; ST['game'][1].pass_index = 2
# for o in C_DBL.objects:
#     if o.type == 'MESH': o.pass_index = 3
ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
N = ng.nodes; Lk = ng.links; rl_ = N.new('CompositorNodeRLayers'); out_ = N.new('NodeGroupOutput'); cur = rl_.outputs['Image']
DEV = []
def dev(name, idx, col, ramp): DEV.append((name, idx, col, ramp))
def on(f, hold=36, peak=1.0, r=8): return [(1, 0.0), (f, 0.0), (f + r, peak), (f + r + hold, peak * 0.85), (f + 2 * r + hold, 0.0)]
dev('billboard', 1, LIME, on(826, 40)); dev('game', 2, CYAN, on(960, 40)); dev('dblface', 3, CYAN, on(4882, 22, 0.8))
for name, idx, col, ramp in DEV:
    idm = N.new('CompositorNodeIDMask'); Lk.new(rl_.outputs['Object Index'] if 'Object Index' in rl_.outputs else rl_.outputs['IndexOB'], idm.inputs['ID value'])
    idm.inputs['Index'].default_value = idx; idm.inputs['Anti-Alias'].default_value = True
    mb_ = N.new('CompositorNodeBlur'); Lk.new(idm.outputs['Alpha'], mb_.inputs['Image']); mb_.inputs['Size'].default_value = (4, 4)
    th = N.new('ShaderNodeMapRange'); th.clamp = True; th.inputs['From Min'].default_value = 0.3; th.inputs['From Max'].default_value = 0.65; Lk.new(mb_.outputs['Image'], th.inputs['Value'])
    st = N.new('ShaderNodeValue')
    for f, v in ramp: st.outputs[0].default_value = v; st.outputs[0].keyframe_insert('default_value', frame=f)
    dl = N.new('CompositorNodeDilateErode'); Lk.new(th.outputs['Result'], dl.inputs['Mask'])
    try: dl.inputs['Type'].default_value = 'Distance'
    except Exception: pass
    dl.inputs['Size'].default_value = 5
    sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.use_clamp = True; Lk.new(dl.outputs['Mask'], sub.inputs[0]); Lk.new(th.outputs['Result'], sub.inputs[1])
    bl = N.new('CompositorNodeBlur'); Lk.new(sub.outputs[0], bl.inputs['Image']); bl.inputs['Size'].default_value = (3, 3)
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; Lk.new(bl.outputs['Image'], mul.inputs[0]); Lk.new(st.outputs[0], mul.inputs[1])
    mul2 = N.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; Lk.new(mul.outputs[0], mul2.inputs[0]); mul2.inputs[1].default_value = 1.6
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'ADD'; mx.clamp_factor = False
    Lk.new(mul2.outputs[0], mx.inputs['Factor']); Lk.new(cur, mx.inputs[6]); mx.inputs[7].default_value = (*srgb(col), 1); cur = mx.outputs[2]
# CCTV look: lens distortion only while the HUD is up
ld_ = N.new('CompositorNodeLensdist'); Lk.new(cur, ld_.inputs['Image'])
try:
    for f, v in ((1, 0.0), (1815, 0.0), (1816, -0.10), (1955, -0.10), (1956, 0.0)):
        ld_.inputs['Distortion'].default_value = v; ld_.inputs['Distortion'].keyframe_insert('default_value', frame=f)
except Exception as e: print('lensdist', e)
cur = ld_.outputs['Image']
gl = N.new('CompositorNodeGlare'); Lk.new(cur, gl.inputs['Image'])
try: gl.inputs['Type'].default_value = 'Fog Glow'; gl.inputs['Threshold'].default_value = 1.0; gl.inputs['Strength'].default_value = 0.5
except Exception as e: print('glare', e)
cur = gl.outputs['Image']
cv = N.new('CompositorNodeCurveRGB'); cv.name = 'Grade'; Lk.new(cur, cv.inputs['Image'])
c = cv.mapping.curves[3]; c.points[0].location = (0.0, 0.0); c.points[1].location = (1.0, 1.0)
c.points.new(0.06, 0.04); c.points.new(0.25, 0.20); c.points.new(0.75, 0.80); cv.mapping.update()
hs = N.new('CompositorNodeHueSat'); hs.name = 'Sat'; Lk.new(cv.outputs['Image'], hs.inputs['Image']); hs.inputs['Saturation'].default_value = 0.95
el = N.new('CompositorNodeEllipseMask'); el.inputs['Size'].default_value = (0.95, 0.85)
bl = N.new('CompositorNodeBlur'); Lk.new(el.outputs['Mask'], bl.inputs['Image']); bl.inputs['Size'].default_value = (220, 220)
vm = N.new('ShaderNodeMapRange'); Lk.new(bl.outputs['Image'], vm.inputs['Value']); vm.inputs['To Min'].default_value = 0.85; vm.inputs['To Max'].default_value = 1.0
vx = N.new('ShaderNodeMix'); vx.data_type = 'RGBA'; vx.blend_type = 'MULTIPLY'; vx.inputs['Factor'].default_value = 1.0
Lk.new(hs.outputs['Image'], vx.inputs[6]); Lk.new(vm.outputs['Result'], vx.inputs[7])
cur = vx.outputs[2]
for img, f0, f1 in HUDS:
    im_ = N.new('CompositorNodeImage'); im_.image = bpy.data.images.load(U(img), check_existing=True)
    scl = N.new('CompositorNodeScale'); Lk.new(im_.outputs['Image'], scl.inputs['Image'])
    try: scl.inputs['Type'].default_value = 'Render Size'
    except Exception:
        try: scl.space = 'RENDER_SIZE'
        except Exception as e: print('scale', e)
    try: scl.inputs['Frame Type'].default_value = 'Stretch'
    except Exception:
        try: scl.frame_method = 'STRETCH'
        except Exception: pass
    ao = N.new('CompositorNodeAlphaOver'); Lk.new(cur, ao.inputs[0 if 'Background' not in ao.inputs else 'Background'])
    fg = ao.inputs['Foreground'] if 'Foreground' in ao.inputs else ao.inputs[2]
    Lk.new(scl.outputs['Image'], fg)
    fac = ao.inputs['Factor'] if 'Factor' in ao.inputs else ao.inputs['Fac']
    for f, v in ((1, 0.0), (f0 - 1, 0.0), (f0, 1.0), (f1, 1.0), (f1 + 1, 0.0)):
        fac.default_value = v; fac.keyframe_insert('default_value', frame=f)
    cur = ao.outputs[0]
Lk.new(cur, out_.inputs[0])
sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.view_settings.exposure = -0.2
print('DEV_DONE')
# v203: MAIN's hair near-black everywhere, apartment exposure down (after the base exposure above)
import importlib, apt_look; importlib.reload(apt_look); apt_look.apt_look()
