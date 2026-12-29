"""WTF-007 new set pieces, exec'd from film.py (needs OB, sc, TEX, AS, coll, link, srgb, flat, V, math, bpy).
BATH  x=100  her bathroom: teal tiled walls, marble floor, CC-BY white vanity + sink, real glossy mirror, light bar, frosted window,
             Poly Haven dressing (vase, plant, basket)
CUT   x=-30  sky-blue gradient cutaway: colour-coded skin cross-section block (skin / fat / muscle), CC0 Musca fly, larvae, worm
EXAM  (CantBlink set) + desk globe (NASA Blue Marble, public domain) with Nigeria glow, travel arc and four year rings,
             glass dish + tick-only ruler + real-scale worm, the logo on the wall monitor, the tablet hidden
EYE   (CantBlink macro eye) + worm, conjunctiva shell, incision slit, needle and forceps (10x scale)"""
import bmesh
BX = V((100, 0, 0)); CX = V((-30, 0, 0))
C_BATH = coll('BATH'); C_CUT = coll('CUT'); C_NEW = coll('NEWPROPS')


def glb(path, name, c, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(name, None); c.objects.link(root)
    for o in new:
        for u in list(o.users_collection): u.objects.unlink(o)
        c.objects.link(o)
        if o.parent is None: o.parent = root
    root.location = loc; root.rotation_euler = rot; root.scale = (scale,) * 3
    return root, [o for o in new if o.type == 'MESH']


def ph_model(d, name, c, loc, rot=(0, 0, 0), scale=1.0):
    bl = [f for f in os.listdir(d) if f.endswith('.blend')][0]
    with bpy.data.libraries.load(os.path.join(d, bl), link=False) as (src, dst):
        dst.objects = list(src.objects)
    root = bpy.data.objects.new(name, None); c.objects.link(root)
    for o in dst.objects:
        if o is None: continue
        c.objects.link(o)
        if o.parent is None: o.parent = root
    root.location = loc; root.rotation_euler = rot; root.scale = (scale,) * 3
    for img in bpy.data.images:
        if img.filepath and not os.path.isabs(bpy.path.abspath(img.filepath)): pass
    return root


def bounds(objs):
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ V(cn) for o in objs for cn in o.bound_box]
    return (V([min(p[i] for p in pts) for i in range(3)]), V([max(p[i] for p in pts) for i in range(3)]))


def tex_mat(name, d, tint=None, scale=1.0, rough_min=0.35, bump=0.3):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    p = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3
    L.new(tc.outputs['UV'], mp.inputs['Vector'])
    def img(kind):
        dd = os.path.join(d, 'textures') if os.path.isdir(os.path.join(d, 'textures')) else d
        f = [x for x in os.listdir(dd) if kind in x.lower()]
        if not f: return None
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(dd, f[0]), check_existing=True)
        if kind != 'diff': t.image.colorspace_settings.name = 'Non-Color'
        L.new(mp.outputs['Vector'], t.inputs['Vector']); return t
    dif = img('diff'); rgh = img('rough'); nor = img('nor_gl')
    if dif:
        if tint:
            mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
            L.new(dif.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (*srgb(tint), 1); L.new(mx.outputs[2], p.inputs['Base Color'])
        else: L.new(dif.outputs['Color'], p.inputs['Base Color'])
    if rgh:
        mr = N.new('ShaderNodeMath'); mr.operation = 'MAXIMUM'; mr.inputs[1].default_value = rough_min
        L.new(rgh.outputs['Color'], mr.inputs[0]); L.new(mr.outputs[0], p.inputs['Roughness'])
    if nor:
        nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = bump; L.new(nor.outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], p.inputs['Normal'])
    return m


def box(name, size, loc, m_, c, bevel=0.01, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        bv = o.modifiers.new('bev', 'BEVEL'); bv.width = bevel; bv.segments = 3; bv.limit_method = 'ANGLE'
    o.data.materials.append(m_); link(o, c); o.location = loc; o.rotation_euler = rot
    return o


def plane_uv(name, w, h, loc, rot, m_, c, uv_scale=1.0):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    o = bpy.context.object; o.name = name; o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for lp in o.data.uv_layers.active.data: lp.uv = (lp.uv[0] * w * uv_scale, lp.uv[1] * h * uv_scale)
    o.data.materials.append(m_); link(o, c); o.location = loc; o.rotation_euler = rot
    return o


def emit_m(name, hexc, s):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL': N.remove(n)
    e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*srgb(hexc), 1); e.inputs[1].default_value = s; e.name = 'E'
    m.node_tree.links.new(e.outputs[0], N['Material Output'].inputs['Surface'])
    return m


def area(name, c, loc, tgt, energy, size=1.0, col='#FFFFFF'):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, 'AREA')); c.objects.link(l)
    l.data.energy = energy; l.data.size = size; l.data.color = srgb(col); l.location = loc
    l.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    return l


# ============================================================== BATH
TILE = tex_mat('BathTile', AS + 'ph/long_white_tiles', tint='#5ED0D2', scale=1.6, bump=0.3)
FLOORM = tex_mat('BathFloor', AS + 'ph/marble_tiles', tint='#F4EEE6', scale=1.2, bump=0.25)
CEIL = flat('BathCeil', '#F6F4EE', 0.8)
WY = 0.62   # mirror wall (faces -Y)
plane_uv('BA_floor', 3.0, 3.0, BX + V((0, -0.6, 0.0)), (0, 0, 0), FLOORM, C_BATH, 1.0)
plane_uv('BA_ceil', 3.0, 3.0, BX + V((0, -0.6, 2.7)), (math.pi, 0, 0), CEIL, C_BATH)
plane_uv('BA_wall_back', 3.0, 2.7, BX + V((0, WY, 1.35)), (math.radians(90), 0, math.pi), TILE, C_BATH, 1.0)
plane_uv('BA_wall_L', 3.0, 2.7, BX + V((-1.4, -0.6, 1.35)), (math.radians(90), 0, math.radians(-90)), TILE, C_BATH, 1.0)
plane_uv('BA_wall_R', 3.0, 2.7, BX + V((1.4, -0.6, 1.35)), (math.radians(90), 0, math.radians(90)), TILE, C_BATH, 1.0)
plane_uv('BA_wall_F', 3.0, 2.7, BX + V((0, -2.1, 1.35)), (math.radians(90), 0, 0), TILE, C_BATH, 1.0)
# frosted window on the right wall (bright, cool)
WIN = plane_uv('BA_window', 0.9, 0.9, BX + V((1.395, -0.35, 1.75)), (math.radians(90), 0, math.radians(90)), emit_m('BathWindow', '#EAF8FF', 2.6), C_BATH)
WINF = box('BA_window_frame', (0.03, 0.98, 0.98), BX + V((1.39, -0.35, 1.75)), flat('WinFrame', '#FFFFFF', 0.4), C_BATH, 0.006)
WINF.modifiers.new('sol', 'SOLIDIFY')
for o_ in (WIN, WINF): o_.visible_glossy = False   # the window lights the room but never shows in the mirror
bpy.context.view_layer.objects.active = WINF
# vanity (CC-BY) against the mirror wall
VAN, vms = glb(AS + 'glb/vanity.glb', 'BA_vanity', C_BATH)
mn, mx = bounds(vms)
VAN.location = BX + V((-(mn.x + mx.x) / 2, WY - mx.y - 0.005, -mn.z))
for o in vms:
    for ms in o.material_slots:
        if ms.material:
            p = ms.material.node_tree.nodes.get('Principled BSDF')
            if p and not p.inputs['Base Color'].links: p.inputs['Base Color'].default_value = (*srgb('#FBFBF8'), 1)
            if p: p.inputs['Roughness'].default_value = max(0.25, p.inputs['Roughness'].default_value)
bpy.context.view_layer.update(); vmn, vmx = bounds(vms)
VAN_TOP = vmx.z; VAN_FRONT = vmn.y
print('VANITY', tuple(vmn), tuple(vmx))
# mirror: real glossy glass, white frame, its own light bar above
MIRM = bpy.data.materials.new('MirrorGlass'); MIRM.use_nodes = True; pm = MIRM.node_tree.nodes['Principled BSDF']
pm.inputs['Base Color'].default_value = (0.92, 0.95, 0.96, 1); pm.inputs['Metallic'].default_value = 1.0; pm.inputs['Roughness'].default_value = 0.0
MZ = 1.62
MIR = plane_uv('BA_mirror', 0.66, 0.84, BX + V((0, WY - 0.012, MZ)), (math.radians(90), 0, math.pi), MIRM, C_BATH)
MIRF = box('BA_mirror_frame', (0.74, 0.03, 0.92), BX + V((0, WY - 0.008, MZ)), flat('MirFrame', '#F2EFE8', 0.35), C_BATH, 0.012)
bm_ = bmesh.new(); bm_.from_mesh(MIRF.data)
bmesh.ops.delete(bm_, geom=[f for f in bm_.faces if abs(f.normal.y) > 0.9 and abs(f.calc_center_median().x) < 0.33 and abs(f.calc_center_median().z) < 0.42], context='FACES')
bm_.to_mesh(MIRF.data); bm_.free()
# frame as a real ring: inner hole via boolean-free construction (4 bars)
bpy.data.objects.remove(MIRF, do_unlink=True)
FR = flat('MirFrame', '#F2EFE8', 0.35)
MFRAME = []
for nm, sz, off in (('t', (0.76, 0.035, 0.05), (0, 0, 0.445)), ('b', (0.76, 0.035, 0.05), (0, 0, -0.445)),
                    ('l', (0.05, 0.034, 0.84), (-0.355, 0.0005, 0)), ('r', (0.05, 0.034, 0.84), (0.355, 0.0005, 0))):
    MFRAME.append(box('BA_mirror_frame_' + nm, sz, BX + V((0, WY - 0.018, MZ)) + V(off), FR, C_BATH, 0.004))
LBAR = box('BA_lightbar', (0.62, 0.06, 0.05), BX + V((0, WY - 0.05, MZ + 0.53)), emit_m('LightBar', '#FFF4E4', 5.0), C_BATH, 0.015)
# dressing: plant + vase on the vanity top, basket on the floor, a small round rug
PL = ph_model(AS + 'ph/potted_plant_02', 'BA_plant', C_BATH, BX + V((1.05, 0.30, 0.0)), scale=1.1)   # floor corner (out of the mirror shot)
VS = ph_model(AS + 'ph/ceramic_vase_01', 'BA_vase', C_BATH, BX + V((-0.25, WY - 0.12, VAN_TOP)), scale=0.7)
BK = ph_model(AS + 'ph/wicker_basket_01', 'BA_basket', C_BATH, BX + V((-0.85, 0.25, 0)), scale=1.0)
TOW = box('BA_towel', (0.05, 0.36, 0.55), BX + V((-1.36, -0.2, 1.05)), flat('Towel', '#FF8A5C', 0.9), C_BATH, 0.02)
TOWB = box('BA_towel_bar', (0.03, 0.46, 0.025), BX + V((-1.37, -0.2, 1.33)), flat('Chrome', '#D8DDE2', 0.2, metal=1.0), C_BATH, 0.008)
area('BA_key', C_BATH, BX + V((0.55, 0.25, 2.05)), BX + V((0, -0.15, 1.55)), 70, 0.8, '#FFF1E2')
area('BA_fill', C_BATH, BX + V((-0.7, -0.6, 1.8)), BX + V((0, -0.15, 1.5)), 35, 1.2, '#E4F4FF')
area('BA_win', C_BATH, BX + V((1.3, -0.35, 1.75)), BX + V((0, -0.2, 1.4)), 60, 0.9, '#DDF2FF')
area('BA_top', C_BATH, BX + V((0, -0.7, 2.6)), BX + V((0, -0.4, 0.0)), 40, 1.6, '#FFFFFF')
area('BA_bar', C_BATH, BX + V((0, WY - 0.12, MZ + 0.48)), BX + V((0, -0.3, 1.45)), 40, 0.6, '#FFF4E4')

# ============================================================== CUT (gradient cutaway)
GR = bpy.data.materials.new('SkyGradient'); GR.use_nodes = True; N = GR.node_tree.nodes; L = GR.node_tree.links
for n in list(N):
    if n.type != 'OUTPUT_MATERIAL': N.remove(n)
tc = N.new('ShaderNodeTexCoord'); sp_ = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp_.inputs[0])
rp = N.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = (*srgb('#E8F7FF'), 1); rp.color_ramp.elements[1].color = (*srgb('#4FC3F7'), 1)
rp.color_ramp.elements[0].position = 0.25; rp.color_ramp.elements[1].position = 0.85
L.new(sp_.outputs['Y'], rp.inputs[0]); em = N.new('ShaderNodeEmission'); em.inputs[1].default_value = 3.2; L.new(rp.outputs[0], em.inputs[0])
L.new(em.outputs[0], N['Material Output'].inputs['Surface'])
BD = plane_uv('CU_backdrop', 14, 12, CX + V((0, 4.0, 2.0)), (math.radians(90), 0, 0), GR, C_CUT)
BDF = plane_uv('CU_floor', 14, 10, CX + V((0, -1.0, -0.6)), (0, 0, 0), emit_m('CutFloor', '#E8F7FF', 3.0), C_CUT)
# skin cross-section block: skin (peach) / fat (yellow-orange lumpy) / muscle (red-pink fibres), front face is the cut
def layer_mat(name, hexc, kind):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; p = N['Principled BSDF']
    p.inputs['Base Color'].default_value = (*srgb(hexc), 1); p.inputs['Roughness'].default_value = 0.38; p.inputs['Coat Weight'].default_value = 0.5
    tc = N.new('ShaderNodeTexCoord')
    if kind == 'fat':
        vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 9; L.new(tc.outputs['Object'], vo.inputs['Vector'])
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; bp.invert = True; L.new(vo.outputs['Distance'], bp.inputs['Height']); L.new(bp.outputs[0], p.inputs['Normal'])
        rm = N.new('ShaderNodeValToRGB'); rm.color_ramp.elements[0].color = (*srgb('#FFB531'), 1); rm.color_ramp.elements[1].color = (*srgb('#FFD866'), 1)
        L.new(vo.outputs['Distance'], rm.inputs[0]); L.new(rm.outputs[0], p.inputs['Base Color'])
    elif kind == 'muscle':
        wv = N.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 14; wv.inputs['Distortion'].default_value = 2; wv.bands_direction = 'X'
        L.new(tc.outputs['Object'], wv.inputs['Vector'])
        rm = N.new('ShaderNodeValToRGB'); rm.color_ramp.elements[0].color = (*srgb('#C9304A'), 1); rm.color_ramp.elements[1].color = (*srgb('#F2667A'), 1)
        L.new(wv.outputs['Fac'], rm.inputs[0]); L.new(rm.outputs[0], p.inputs['Base Color'])
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; L.new(wv.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], p.inputs['Normal'])
    else:
        p.inputs['Subsurface Weight'].default_value = 0.2
        no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 40; L.new(tc.outputs['Object'], no.inputs['Vector'])
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.12; L.new(no.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], p.inputs['Normal'])
    return m
BW, BDp = 1.6, 0.9      # block width (x), depth (y); front cut face at y = -BDp/2
SK = box('CU_skin', (BW, BDp, 0.08), CX + V((0, 0, 0.36)), layer_mat('Skin', '#F2B48C', 'skin'), C_CUT, 0.02)
FA = box('CU_fat', (BW, BDp, 0.26), CX + V((0, 0, 0.19)), layer_mat('Fat', '#FFC23D', 'fat'), C_CUT, 0.015)
MU = box('CU_muscle', (BW, BDp, 0.30), CX + V((0, 0, -0.095)), layer_mat('Muscle', '#E04A5E', 'muscle'), C_CUT, 0.015)
# fine hairs on the skin top (a few short strands, they read "skin" at a glance)
area('CU_key', C_CUT, CX + V((1.6, -2.4, 2.6)), CX + V((0, 0, 0.3)), 900, 2.0, '#FFF3E6')
area('CU_fill', C_CUT, CX + V((-2.2, -1.8, 1.4)), CX + V((0, 0, 0.3)), 380, 2.5, '#E0F2FF')
area('CU_rim', C_CUT, CX + V((0, 2.0, 2.2)), CX + V((0, 0, 0.3)), 500, 2.0, '#FFFFFF')
# the fly (CC0 Musca domestica scan), restyled toward a Chrysops look (amber body, green-gold eyes are in the scan's texture)
FLY, fms = glb(AS + 'glb2/fly.glb', 'CU_fly', C_CUT)
mn, mx = bounds(fms); s_ = 0.55 / max(mx - mn)
for o in fms:
    for pl in o.data.polygons: pl.use_smooth = True
FLY_PIV = bpy.data.objects.new('CU_fly_ctl', None); C_CUT.objects.link(FLY_PIV)
FLY.parent = FLY_PIV; FLY.scale = (s_,) * 3; FLY.location = -((mn + mx) / 2) * s_ + V((0, 0, (mx.z - mn.z) / 2 * s_))
for o in fms:
    for ms in o.material_slots:
        if ms.material and ms.material.node_tree:
            p = ms.material.node_tree.nodes.get('Principled BSDF')
            if p: p.inputs['Roughness'].default_value = 0.4; p.inputs['Coat Weight'].default_value = 0.4
            ms.material.blend_method = 'HASHED' if hasattr(ms.material, 'blend_method') else None
print('FLY dims', tuple(mx - mn), 'scale', s_)

# ============================================================== EXAM additions
EXD = OB['EX_desk']
for n in ('EX_tablet', 'EX_tablet_screen', 'EX_tablet_stand', 'EX_tablet_post', 'EX_deskmon', 'EX_deskmon_screen', 'EX_deskmon_post', 'EX_deskmon_base'):
    pass
for n in ('EX_tablet', 'EX_tablet_screen', 'EX_tablet_stand', 'EX_tablet_post', 'EX_deskmon', 'EX_deskmon_screen', 'EX_deskmon_post', 'EX_deskmon_base', 'EX_notepads'):
    for o_ in ([OB[n]] + list(OB[n].children_recursive)) if OB.get(n) else []:
        o_.hide_render = True; o_.hide_viewport = True
for n in ():
    if OB.get(n): OB[n].hide_render = True; OB[n].hide_viewport = True
# logo on the wall monitor (the clinic's screen shows its brand mark; dark logo on a white screen, read upright, never in a mirror)
lm = bpy.data.materials.new('LogoScreen'); lm.use_nodes = True; N = lm.node_tree.nodes; L = lm.node_tree.links
for n in list(N):
    if n.type != 'OUTPUT_MATERIAL': N.remove(n)
t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(TEX + 'med_screen.png'); t.extension = 'CLIP'   # v206: neutral medical image, no logo (client Dec 28)
e = N.new('ShaderNodeEmission'); e.inputs[1].default_value = 1.6; L.new(t.outputs['Color'], e.inputs[0]); L.new(e.outputs[0], N['Material Output'].inputs['Surface'])
ms_ = OB['EX_mon_screen']; ms_.data.materials.clear(); ms_.data.materials.append(lm)
# the eye chart behind the patient's chair becomes a portrait logo panel (seen behind her in the over-the-shoulder shots)
lp = lm.copy(); lp.name = 'LogoPanel'; lp.node_tree.nodes['Image Texture'].image = bpy.data.images.load(TEX + 'med_poster.png')   # v206: neutral medical poster
for o_ in [OB['EX_eyechart']] + ([OB['EX_chart_frame']] if OB.get('EX_chart_frame') else []):
    o_.hide_render = True; o_.hide_viewport = True
LPAN = plane_uv('EX_logo_panel', 0.60, 0.90, V((22.772, 1.22, 1.60)), (math.radians(90), 0, math.radians(-90)), lp, C_NEW)
for lp_ in LPAN.data.uv_layers.active.data: lp_.uv = (lp_.uv[0] / 0.60, lp_.uv[1] / 0.90)
LPF = box('EX_logo_panel_frame', (0.02, 0.64, 0.94), V((22.785, 1.22, 1.60)), flat('PanelFrame', '#2B2F33', 0.4), C_NEW, 0.005)
# desk globe (public-domain NASA Blue Marble texture), on the free end of the desk, Nigeria toward the doctor
GLOBE_C = V((18.42, 2.17, 0.67 + 0.27)); GR_ = 0.15
gm = bpy.data.materials.new('Globe'); gm.use_nodes = True; N = gm.node_tree.nodes; L = gm.node_tree.links; p = N['Principled BSDF']
t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(AS + 'earth.jpg')
hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1.35; hs.inputs["Value"].default_value = 1.6
L.new(t.outputs['Color'], hs.inputs['Color']); L.new(hs.outputs['Color'], p.inputs['Base Color']); p.inputs['Roughness'].default_value = 0.3; p.inputs['Coat Weight'].default_value = 0.8
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=GR_, location=(0, 0, 0))
GLB_ = bpy.context.object; GLB_.name = 'EX_globe'; link(GLB_, C_NEW); GLB_.data.materials.append(gm)
for pl in GLB_.data.polygons: pl.use_smooth = True
GPIV = bpy.data.objects.new('EX_globe_piv', None); C_NEW.objects.link(GPIV); GPIV.location = GLOBE_C
GPIV.rotation_euler = (0, math.radians(23.4), 0); GLB_.parent = GPIV
CHR = flat('GlobeBrass', '#D9A441', 0.25, metal=1.0)
bpy.ops.mesh.primitive_torus_add(major_radius=GR_ + 0.018, minor_radius=0.005, major_segments=96, minor_segments=12)
mer = bpy.context.object; mer.name = 'EX_globe_meridian'; link(mer, C_NEW); mer.data.materials.append(CHR); mer.parent = GPIV; mer.rotation_euler = (math.radians(90), 0, 0)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.075, depth=0.03, location=(GLOBE_C.x, GLOBE_C.y, 0.67 + 0.015))
gb = bpy.context.object; gb.name = 'EX_globe_base'; link(gb, C_NEW); gb.data.materials.append(flat('GlobeBase', '#3A2B22', 0.4))
bv = gb.modifiers.new('bev', 'BEVEL'); bv.width = 0.008; bv.segments = 3
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.008, depth=GLOBE_C.z - 0.67 - GR_ - 0.01, location=(GLOBE_C.x, GLOBE_C.y, (0.67 + GLOBE_C.z - GR_) / 2 + 0.01))
gs = bpy.context.object; gs.name = 'EX_globe_stem'; link(gs, C_NEW); gs.data.materials.append(CHR)
def latlon(lat, lon, r=GR_ * 1.004):
    """point on the globe in GLB_ local space (equirect UV sphere: +X at lon 0? Blender UV sphere u=0 at -Y... measured below)"""
    la, lo = math.radians(lat), math.radians(lon + GLOBE_LON0)
    return V((r * math.cos(la) * math.cos(lo), r * math.cos(la) * math.sin(lo), r * math.sin(la)))
GLOBE_LON0 = -15.0   # calibrated: texture longitude = direction angle + 15 deg (test render gt.jpg)
# glass dish + tick ruler on the desk, the real-scale worm (3 cm) in it
DISH_C = V((18.86, 2.32, 0.672))
glass = bpy.data.materials.new('DishGlass'); glass.use_nodes = True; pg = glass.node_tree.nodes['Principled BSDF']
pg.inputs['Transmission Weight'].default_value = 1.0; pg.inputs['Roughness'].default_value = 0.05; pg.inputs['IOR'].default_value = 1.45
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.055, depth=0.012, location=DISH_C + V((0, 0, 0.006)))
DISH = bpy.context.object; DISH.name = 'EX_dish'; link(DISH, C_NEW); DISH.data.materials.append(glass)
sol = DISH.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.0015
bm_ = bmesh.new(); bm_.from_mesh(DISH.data); bmesh.ops.delete(bm_, geom=[f for f in bm_.faces if f.normal.z > 0.9], context='FACES'); bm_.to_mesh(DISH.data); bm_.free()
bv = DISH.modifiers.new('bev', 'BEVEL'); bv.width = 0.001; bv.segments = 2
DISHF = box('EX_dish_floor', (0.10, 0.10, 0.001), DISH_C + V((0, 0, 0.0018)), flat('DishFloor', '#FFFFFF', 0.25), C_NEW, 0)
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.052, depth=0.001, location=DISH_C + V((0, 0, 0.0018)))
bpy.data.objects.remove(DISHF, do_unlink=True); DISHF = bpy.context.object; DISHF.name = 'EX_dish_floor'; link(DISHF, C_NEW)
DISHF.data.materials.append(flat('DishFloor', '#FFFFFF', 0.25))
rm = bpy.data.materials.new('Ruler'); rm.use_nodes = True; N = rm.node_tree.nodes; L = rm.node_tree.links
t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(TEX + 'ruler.png'); L.new(t.outputs['Color'], N['Principled BSDF'].inputs['Base Color'])
N['Principled BSDF'].inputs['Roughness'].default_value = 0.3
# 40 ticks at 1 mm -> ruler 4.3 cm long, ticks on top
RUL = plane_uv('EX_ruler', 0.0430, 0.0043, DISH_C + V((0, -0.012, 0.0026)), (0, 0, 0), rm, C_NEW)
for lp in RUL.data.uv_layers.active.data: lp.uv = (lp.uv[0] / (0.043), lp.uv[1] / 0.0043)
RUL3 = plane_uv('EX_ruler_glow', 0.0300, 0.0012, DISH_C + V((-0.0215 + 0.040 * 28 / 1200 + 0.015, -0.0098, 0.0028)), (0, 0, 0), emit_m('RulerGlow', '#B6FF3A', 5.0), C_NEW)
# exam room front wall (cameras on the desk side now look toward y = -2): same wall material, a framed picture, a plant
wb = OB['EX_wall_back']; FW_ = wb.copy(); FW_.data = wb.data; FW_.name = 'EX_wall_front'; C_NEW.objects.link(FW_)
FW_.location = wb.location.copy(); FW_.location.y = -2.0 - (wb.location.y - 3.0)
FW_.rotation_euler = wb.rotation_euler.copy(); FW_.rotation_euler.z += math.pi
for src, dx in (('EX_frame1', -2.2), ('EX_frame1', 0.6)):
    s0 = OB[src]; grp = [s0] + list(s0.children_recursive)
    cp = s0.copy(); C_NEW.objects.link(cp); cp.location = (s0.location.x + dx, -1.99, s0.location.z); cp.rotation_euler = (s0.rotation_euler.x, s0.rotation_euler.y, s0.rotation_euler.z + math.pi)
    for ch in s0.children:
        c2 = ch.copy(); C_NEW.objects.link(c2); c2.parent = cp
print('SETS_NEW_DONE')
