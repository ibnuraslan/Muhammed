# exec'd by film_world.py: highlight devices (one per beat), sky day->night->day, grade.
CNT2S_LOC = (0.32, -0.12, 1.70)
FONT = bpy.data.fonts.load(REPO + '/blender/assets/fonts/Montserrat-ExtraBold.ttf')
LIME, CYAN, RED = '#B8FF3A', '#5FF2FF', '#FF3B3B'

def ramp_vis(objs, f0, f1):
    for o in objs:
        key_hide(o, 1, True); key_hide(o, f0, False); key_hide(o, f1, True)

def ring(name, r, thick, hexc, strength=6.0):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=thick, major_segments=64, minor_segments=8)
    o = bpy.context.active_object; o.name = name; link(o, C_DEV)
    m = bpy.data.materials.get('DEV_' + hexc) or emit_mat('DEV_' + hexc, hexc, strength)
    o.data.materials.append(m); o.visible_shadow = False
    return o

def pop_scale(o, f0, f1, s=1.0, dur=8):
    o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=f0)
    o.scale = (s * 1.15,) * 3; o.keyframe_insert('scale', frame=f0 + int(dur * 0.65))
    o.scale = (s,) * 3; o.keyframe_insert('scale', frame=f0 + dur); o.keyframe_insert('scale', frame=f1 - 6)
    o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=f1)
    ramp_vis([o], f0, f1 + 1)

def text_obj(name, body_, hexc, size, parent=None, loc=(0, 0, 0), strength=4.0):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body_; cu.font = FONT; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.extrude = size * 0.04; cu.bevel_depth = size * 0.012
    o = bpy.data.objects.new(name, cu); C_DEV.objects.link(o)
    m = bpy.data.materials.get('TXT_' + hexc)
    if m is None:
        m = bpy.data.materials.new('TXT_' + hexc); m.use_nodes = True; N_ = m.node_tree.nodes; L_ = m.node_tree.links
        P_ = N_['Principled BSDF']; P_.inputs['Base Color'].default_value = (*srgb(hexc), 1)
        P_.inputs['Emission Color'].default_value = (*srgb(hexc), 1); P_.inputs['Emission Strength'].default_value = strength
    cu.materials.append(m)
    if parent: o.parent = parent
    o.location = loc; o.visible_shadow = False
    tt = o.constraints.new('TRACK_TO'); tt.target = CAM; tt.track_axis = 'TRACK_Z'; tt.up_axis = 'UP_Y'
    return o

CAM = bpy.data.objects.new('FilmCam', bpy.data.cameras.new('FilmCam')); sc.collection.objects.link(CAM); sc.camera = CAM

# D2 lime outline on the tin (b3 "stimulant pills") and again in the snow (b28 "the drugs")
OL_T, OL_T2 = [], []    # v203 director review: no glowing rim on the pill tin
# D8 ring on the single pinched pill (b8 "a single pill")
rp = ring('PillRing', 0.012, 0.0009, LIME); rp.parent = pinch_t; rp.location = (0, 0, 0); rp.rotation_euler = (0, 0, 0)
pop_scale(rp, 527, 567)
# D3 lime fill on the 30 tablets (staggered 3 f) + D6 "30" count-up readout (b10)
TL = bpy.data.materials.new('TabletLime'); TL.use_nodes = True
Nt = TL.node_tree.nodes; Lt = TL.node_tree.links; Pt_ = Nt['Principled BSDF']
Pt_.inputs['Base Color'].default_value = (*srgb('#F2F0EA'), 1); Pt_.inputs['Roughness'].default_value = 0.7
at_ = Nt.new('ShaderNodeAttribute'); at_.attribute_type = 'OBJECT'; at_.attribute_name = 'lime'
# v205 client highlight rule: each tablet keeps its white colour; only its OWN outline glows lime while lit (edge glow, no fill)
lwt = Nt.new('ShaderNodeLayerWeight'); lwt.inputs['Blend'].default_value = 0.5
mrt = Nt.new('ShaderNodeMapRange'); mrt.inputs['From Min'].default_value = 0.55; mrt.inputs['From Max'].default_value = 0.85
Lt.new(lwt.outputs['Facing'], mrt.inputs['Value'])
mlt = Nt.new('ShaderNodeMath'); mlt.operation = 'MULTIPLY'; Lt.new(mrt.outputs[0], mlt.inputs[0]); Lt.new(at_.outputs['Fac'], mlt.inputs[1])
mst = Nt.new('ShaderNodeMath'); mst.operation = 'MULTIPLY'; Lt.new(mlt.outputs[0], mst.inputs[0]); mst.inputs[1].default_value = 8.0
Pt_.inputs['Emission Color'].default_value = (*srgb(LIME), 1); Lt.new(mst.outputs[0], Pt_.inputs['Emission Strength'])
for k, t_ in enumerate(PT):
    t_.material_slots[0].link = 'OBJECT'; t_.material_slots[0].material = TL
    t_['lime'] = 0.0; t_.keyframe_insert('["lime"]', frame=642 + 2 * k - 1); t_.keyframe_insert('["lime"]', frame=722)
    t_['lime'] = 1.0; t_.keyframe_insert('["lime"]', frame=642 + 2 * k + 2); t_.keyframe_insert('["lime"]', frame=716)
CNT30 = []
hand_anchor = bpy.data.objects.new('PalmAnchor', None); C_DEV.objects.link(hand_anchor)
hand_anchor.location = PALM + Vector((0.0, 0.0, 0.12))
for k in range(1, 31):
    t_ = text_obj('Cnt30_%02d' % k, str(k), LIME, 0.05, hand_anchor)
    f0 = 642 + int(round(1.8 * (k - 1))); f1 = 642 + int(round(1.8 * k)) if k < 30 else 722
    ramp_vis([t_], f0, f1); CNT30.append(t_)
# D4-style cyan iris ring pulse (b12 pupils dilate) on the R eye
eyeR = bpy.data.objects['Main_Eye_R']
er = ring('IrisRing', 0.0145, 0.0007, CYAN, 8.0)
def bone_attach(o, bone, rest_loc, R=Matrix.Identity(4)):
    """bone-parent o so that at the REST pose it sits at rest_loc (rig space) with rotation R (independent of the current pose)"""
    o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = 'mixamorig:' + bone; o.matrix_parent_inverse = Matrix.Identity(4)
    b_ = rig.data.bones['mixamorig:' + bone]
    o.matrix_basis = (b_.matrix_local @ Matrix.Translation((0, b_.length, 0))).inverted() @ (Matrix.Translation(rest_loc) @ R)
RY90 = Matrix.Rotation(math.radians(90), 4, 'Y'); RZ90 = Matrix.Rotation(math.radians(90), 4, 'Z')
bone_attach(er, "Head", Vector((0.1045, -0.0325, 1.6365)), RY90)
pop_scale(er, 870, 902)
# D2 red outline on the enemy silhouettes (b14)
OL_E = []    # v203 director review: enemies are distant dark figures, no glow
# D4 X-ray window on his chest: dark-blue glass disc with a cyan rim and a racing heart (b17 "meth in his system")
xr_root = bpy.data.objects.new('XRay', None); C_DEV.objects.link(xr_root)
bone_attach(xr_root, 'Spine2', Vector((0.172, 0.02, 1.37)), RY90 @ RZ90)
bpy.ops.mesh.primitive_circle_add(vertices=48, radius=0.085, fill_type='NGON'); xd = bpy.context.active_object; xd.name = 'XRayDisc'; link(xd, C_DEV)
xm = bpy.data.materials.new('XRayGlass'); xm.use_nodes = True; Nx = xm.node_tree.nodes; Lx = xm.node_tree.links
for n in list(Nx):
    if n.type == 'BSDF_PRINCIPLED': Nx.remove(n)
ex_ = Nx.new('ShaderNodeEmission'); ex_.inputs['Color'].default_value = (*srgb('#0B2A4A'), 1); ex_.inputs['Strength'].default_value = 1.2
Lx.new(ex_.outputs[0], Nx['Material Output'].inputs['Surface']); xd.data.materials.append(xm); xd.parent = xr_root; xd.visible_shadow = False
xrr = ring('XRayRim', 0.086, 0.0035, CYAN, 8.0); xrr.parent = xr_root
heart_c = bpy.data.curves.new('Heart', 'CURVE'); heart_c.dimensions = '2D'; sp = heart_c.splines.new('POLY'); hp = []
for i in range(64):
    t = i / 64 * 2 * math.pi
    hp.append((16 * math.sin(t) ** 3 / 16 * 0.035, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16 * 0.035))
sp.points.add(len(hp) - 1)
for p, (x, y) in zip(sp.points, hp): p.co = (x, y, 0, 1)
sp.use_cyclic_u = True; heart_c.fill_mode = 'BOTH'; heart_c.extrude = 0.006; heart_c.bevel_depth = 0.003
ho = bpy.data.objects.new('XRayHeart', heart_c); C_DEV.objects.link(ho); ho.parent = xr_root; ho.location = (0, 0.005, 0.01)
heart_c.materials.append(emit_mat('HeartGlow', '#FF4A6A', 6.0)); ho.visible_shadow = False
for f in range(1236, 1290, 7):      # racing heart: 2 beats in 7 frames
    for d_, s_ in ((0, 1.0), (2, 1.35), (4, 1.05), (5, 1.25), (7, 1.0)):
        ho.scale = (s_,) * 3; ho.keyframe_insert('scale', frame=f + d_)
XR = [xd, xrr, ho]
ramp_vis(XR, 1236, 1286)
# D7 dotted cyan line along his lone track (b20 "continued alone"), dashes pop in from behind him forward
DASH = []
for k in range(26):
    bpy.ops.mesh.primitive_cube_add(size=1.0); d_ = bpy.context.active_object; d_.name = 'Dash%d' % k; link(d_, C_DEV)
    d_.scale = (0.45, 0.07, 0.012); d_.data.materials.append(bpy.data.materials.get('DEV_' + CYAN) or emit_mat('DEV_' + CYAN, CYAN, 6.0))
    x = rxB(1502) - 26 + k * 1.0 + rxB(1502 + 3 * k) - rxB(1502)
    d_.location = (rxB(1500 + 3 * k) - 1.2, 0.0, 0.02); d_.visible_shadow = False
    ramp_vis([d_], 1502 + 3 * k, 1586); DASH.append(d_)
# D6 distance counter (b21 0->60 mi, b24 60->250 mi), floating beside him (root child), camera-facing
CNT = []
anchor = bpy.data.objects.new('CounterAnchor', None); C_DEV.objects.link(anchor); anchor.parent = root; anchor.location = (0.55, -0.85, 2.05)
vals1 = list(range(0, 61, 2))
for k, v in enumerate(vals1):
    t_ = text_obj('Mi_a%02d' % k, '%d mi' % v, LIME, 0.32, anchor)
    f0 = 1602 + k * 2; f1 = f0 + 2 if k < len(vals1) - 1 else 1689
    ramp_vis([t_], f0, f1); CNT.append(t_)
vals2 = list(range(60, 251, 5))
anchor2 = bpy.data.objects.new('CounterAnchor2', None); C_DEV.objects.link(anchor2); anchor2.parent = root; anchor2.location = (0.7, -1.0, 2.3)
anchor2s = bpy.data.objects.new('CounterAnchor2s', None); C_DEV.objects.link(anchor2s); anchor2s.parent = root; anchor2s.location = CNT2S_LOC
for k, v in enumerate(vals2):          # counts beside his face during the close-up (f1908-1990)
    t_ = text_obj('Mi_b%02d' % k, '%d mi' % v, LIME, 0.06, anchor2s)
    f0 = 1908 + k * 2; f1 = f0 + 2 if v < 250 else 1991
    ramp_vis([t_], f0, f1); CNT.append(t_)
t_ = text_obj('Mi_250', '250 mi', LIME, 0.52, anchor2)      # big payoff on the pull-back
ramp_vis([t_], 1991, 2066); CNT.append(t_)
t_.scale = (1.25, 1.25, 1.25); t_.keyframe_insert('scale', frame=1991); t_.scale = (1, 1, 1); t_.keyframe_insert('scale', frame=2001)
# D8 lime ring around him on the empty plateau (b22 "completely isolated")
lr = ring('IsoRing', 1.6, 0.03, LIME, 6.0); lr.parent = root; lr.location = (0, 0, 0.04)
pop_scale(lr, 1707, 1771)
# D8 red ring on the half-buried mine, 0.5 s before he stops on it (b26)
mr = ring('MineRing', 0.36, 0.008, RED, 3.0); mr.location = MINE + Vector((0, 0, 0.03))
pop_scale(mr, 2140, 2209)
# D2 lime outline on the plane (b31 "a plane"): the biggest parts
pl_parts = sorted([o for o in pobjs if o.type == 'MESH'], key=lambda o: -len(o.data.polygons))[:5]
OL_P = []    # outline dropped: on the thin plane it filled the whole silhouette (read as a toy)
# v202 outline rule: the plane still gets its highlight, as a Fresnel rim glow in its paint (no hull shell, so thin wings stay clean)
def plane_rim(mat, hexc, f_in=2651, f_out=2717, ramp=12, strength=9.0):
    N_ = mat.node_tree.nodes; L_ = mat.node_tree.links; P_ = N_['Principled BSDF']
    lw = N_.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    mr_ = N_.new('ShaderNodeMapRange'); mr_.inputs['From Min'].default_value = 0.55; mr_.inputs['From Max'].default_value = 0.80
    L_.new(lw.outputs['Facing'], mr_.inputs['Value'])
    amt = N_.new('ShaderNodeValue'); amt.name = 'RimAmt'; amt.outputs[0].default_value = 0.0
    mul = N_.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; L_.new(mr_.outputs['Result'], mul.inputs[0]); L_.new(amt.outputs[0], mul.inputs[1])
    L_.new(mul.outputs[0], P_.inputs['Emission Strength']); P_.inputs['Emission Color'].default_value = (*srgb(hexc), 1)
    dp = 'nodes["RimAmt"].outputs[0].default_value'
    for f_, v_ in ((f_in, 0.0), (f_in + ramp, strength), (f_out - ramp, strength), (f_out, 0.0)):
        amt.outputs[0].default_value = v_; mat.node_tree.keyframe_insert(dp, frame=f_)
# v205 client rule (Dec 28) HIGHLIGHT STYLE: no rings; the subject's OWN outline glows neon (edge glow on its silhouette, original
# colours kept) only while the VO names it, fading in/out over ~0.3 s (18 frames)
def rim_glow(mats, hexc, f_on, f_off, ramp=18, strength=7.0, name='HL', fmin=0.55, fmax=0.82):
    done = 0
    for mat in mats:
        if not mat or not mat.use_nodes or mat.get('rim_' + name): continue
        N_ = mat.node_tree.nodes; L_ = mat.node_tree.links
        P_ = next((n for n in N_ if n.type == 'BSDF_PRINCIPLED'), None)
        if P_ is None or P_.inputs['Emission Strength'].links: continue
        lw = N_.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
        mr_ = N_.new('ShaderNodeMapRange'); mr_.inputs['From Min'].default_value = fmin; mr_.inputs['From Max'].default_value = fmax
        L_.new(lw.outputs['Facing'], mr_.inputs['Value'])
        amt = N_.new('ShaderNodeValue'); amt.name = 'Rim_' + name; amt.outputs[0].default_value = 0.0
        mul = N_.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; L_.new(mr_.outputs['Result'], mul.inputs[0]); L_.new(amt.outputs[0], mul.inputs[1])
        L_.new(mul.outputs[0], P_.inputs['Emission Strength']); P_.inputs['Emission Color'].default_value = (*srgb(hexc), 1)
        dp = 'nodes["Rim_%s"].outputs[0].default_value' % name
        for f_, v_ in ((1, 0.0), (f_on, 0.0), (f_on + ramp, strength), (f_off - ramp, strength), (f_off, 0.0)):
            amt.outputs[0].default_value = v_; mat.node_tree.keyframe_insert(dp, frame=f_)
        mat['rim_' + name] = 1; done += 1
    return done
def mats_of(objs):
    out = []
    for o in objs:
        if o.type == 'MESH':
            for sl in o.material_slots:
                if sl.material and sl.material not in out and 'Eye' not in sl.material.name: out.append(sl.material)
    return out
_main_objs = [o for o in root.children_recursive if o.type == 'MESH' and not o.name.endswith('_OL') and o.visible_get() is not None]
print('HL main', rim_glow(mats_of(_main_objs), LIME, 1707, 1806, strength=6.0, name='Iso', fmin=0.62, fmax=0.86))          # "completely isolated" f1707-1806
print('HL mine', rim_glow(mats_of([o for o in mobjs if o.type == 'MESH']), RED, 2175, 2209, ramp=12, strength=14.0, name='Mine', fmin=0.74, fmax=0.94))   # "on a land mine"
print('HL plane', rim_glow([bpy.data.materials['PlanePaint']], LIME, 2651, 2679, ramp=12, strength=9.0, name='Plane'))  # "finally a plane"

# ======================= SKY: day -> dusk -> moonlit night -> dawn -> day (b23-b24) =======================
W = sc.world.node_tree; WN = W.nodes
sky_mix = WN['SkyMix']; wl = WN['WorldLight']; lt = WN['LightTint']
sun = bpy.data.objects['Sun']; moon = bpy.data.objects['Moon']
SKY = [  # frame, horizon, top, world strength, light tint, sun energy, sun colour, moon energy
    (1, '#B8D8E0', '#2CD3D9', 0.8, '#FFFFFF', 3.2, '#FFF2DC', 0.0),
    (1838, '#B8D8E0', '#2CD3D9', 0.8, '#FFFFFF', 3.2, '#FFF2DC', 0.0),
    (1858, '#F3B27A', '#3FA6C8', 0.6, '#FFD9B0', 2.4, '#FFB070', 0.0),
    (1880, '#5A9AC2', '#22628E', 0.75, '#A8CBFF', 0.0, '#FFB070', 5.0),
    (1955, '#5A9AC2', '#22628E', 0.75, '#A8CBFF', 0.0, '#FFB070', 5.0),
    (1975, '#F2A98A', '#4AA3C4', 0.6, '#FFD2C0', 2.0, '#FFA878', 0.8),
    (2000, '#C4DCE2', '#2CD3D9', 0.75, '#FFFFFF', 3.0, '#FFE8CC', 0.0),
    (2064, '#B8D8E0', '#2CD3D9', 0.8, '#FFFFFF', 3.2, '#FFF2DC', 0.0)]
for f, hz, top, ws, tint, se, scol, me_ in SKY:
    sky_mix.inputs[6].default_value = (*srgb(hz), 1); sky_mix.inputs[7].default_value = (*srgb(top), 1)
    W.keyframe_insert('nodes["SkyMix"].inputs[6].default_value', frame=f); W.keyframe_insert('nodes["SkyMix"].inputs[7].default_value', frame=f)
    wl.inputs['Strength'].default_value = ws; W.keyframe_insert('nodes["WorldLight"].inputs[1].default_value', frame=f)
    lt.inputs[7].default_value = (*srgb(tint), 1); W.keyframe_insert('nodes["LightTint"].inputs[7].default_value', frame=f)
    sun.data.energy = se; sun.data.color = srgb(scol); sun.data.keyframe_insert('energy', frame=f); sun.data.keyframe_insert('color', frame=f)
    moon.data.energy = me_; moon.data.keyframe_insert('energy', frame=f)
# the sun swings low and round for dusk/dawn (long shadows), back to the day angle
for f, d in ((1, (-0.30, 0.70, -0.65)), (1838, (-0.30, 0.70, -0.65)), (1860, (-0.9, 0.3, -0.18)), (1975, (0.85, 0.35, -0.2)), (2005, (-0.30, 0.70, -0.65))):
    sun.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); sun.keyframe_insert('rotation_euler', frame=f)

# ======================= GRADE (NL-K) =======================
ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
N = ng.nodes; Lk = ng.links
rl_ = N.new('CompositorNodeRLayers'); out_ = N.new('NodeGroupOutput')
gl = N.new('CompositorNodeGlare'); gl.name = 'Glare'; Lk.new(rl_.outputs['Image'], gl.inputs['Image'])
try:
    gl.inputs['Type'].default_value = 'Fog Glow'; gl.inputs['Threshold'].default_value = 1.2; gl.inputs['Strength'].default_value = 0.5
except Exception as e: print('glare', e)
cv = N.new('CompositorNodeCurveRGB'); cv.name = 'Grade'; Lk.new(gl.outputs['Image'], cv.inputs['Image'])
c = cv.mapping.curves[3]; c.points[0].location = (0.0, 0.0); c.points[1].location = (1.0, 0.97)
c.points.new(0.22, 0.17); c.points.new(0.72, 0.76); cv.mapping.update()
hs = N.new('CompositorNodeHueSat'); Lk.new(cv.outputs['Image'], hs.inputs['Image']); hs.inputs['Saturation'].default_value = 1.0
el = N.new('CompositorNodeEllipseMask'); el.inputs['Size'].default_value = (0.95, 0.85)
bl = N.new('CompositorNodeBlur'); Lk.new(el.outputs['Mask'], bl.inputs['Image']); bl.inputs['Size'].default_value = (220, 220)
try: bl.inputs['Type'].default_value = 'Fast Gaussian'
except Exception: pass
vm = N.new('ShaderNodeMapRange'); Lk.new(bl.outputs['Image'], vm.inputs['Value']); vm.inputs['To Min'].default_value = 0.82; vm.inputs['To Max'].default_value = 1.0
vx = N.new('ShaderNodeMix'); vx.data_type = 'RGBA'; vx.blend_type = 'MULTIPLY'; vx.inputs['Factor'].default_value = 1.0
Lk.new(hs.outputs['Image'], vx.inputs[6]); Lk.new(vm.outputs['Result'], vx.inputs[7])
Lk.new(vx.outputs[2], out_.inputs[0])
sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.view_settings.exposure = 0.0
for f_, x_ in ((1, 0.0), (1852, 0.0), (1874, 0.55), (1960, 0.55), (1990, 0.0)):
    sc.view_settings.exposure = x_; sc.view_settings.keyframe_insert('exposure', frame=f_)
fill = bpy.data.objects.new('CamFill', bpy.data.lights.new('CamFill', 'SUN')); sc.collection.objects.link(fill)
fill.data.energy = 0.7; fill.data.angle = math.radians(40); fill.data.color = (1.0, 0.97, 0.93); fill.parent = CAM
# moon from the camera side (front-right of his face), extra soft fill through the night
moon.rotation_euler = Vector((-0.4, 0.75, -0.5)).to_track_quat('-Z', 'Y').to_euler()
for f_, e_, c_ in ((1, 0.7, (1.0, 0.97, 0.93)), (1850, 0.7, (1.0, 0.97, 0.93)), (1872, 1.6, (0.75, 0.85, 1.0)), (1960, 1.6, (0.75, 0.85, 1.0)), (1990, 0.7, (1.0, 0.97, 0.93))):
    fill.data.energy = e_; fill.data.color = c_; fill.data.keyframe_insert('energy', frame=f_); fill.data.keyframe_insert('color', frame=f_)
try:
    fill.data.visible_glossy = False
except Exception: pass
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
try: sc.render.motion_blur_position = 'START'
except Exception: pass
# ======================= v205 director audit: no logos, no flat HUD numbers, no rings, no chest badge =======================
_kill = [o for o in bpy.data.objects if o.name.startswith(('Cnt30_', 'Mi_', 'IrisRing', 'IsoRing', 'MineRing', 'PillRing', 'XRay',
                                                           'PlaneLogo', 'LogoStencil'))]
_kill += [o for o in CNT if o.name in bpy.data.objects]
for o in set(_kill):
    if o.name in bpy.data.objects: bpy.data.objects.remove(o, do_unlink=True)
print('V205 removed', len(set(_kill)), 'device/logo objects')
# (a hull outline on the flat mine renders as a solid disc: no highlight on the mine; checklist: no glows)
print('DEVICES_DONE')
