"""CantBlink v201 stage 2: the film.  blender -b set.blend --python film.py -- MAIN_RIG.blend WOMAN_RIG.blend TEX_DIR VO.mp3 OUT.blend
Appends the cast (MAIN = the surgeon, WOMAN = the patient), costumes (teal scrubs, scrub cap, patient gown, plaster), props
(procedural laptop with the logo sticker, screens, hearts, comment bubbles, whisper bubbles, silhouette kids), then
shots.py (performance + eye macro + devices) and camera.py (one camera, grade, render settings)."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lib import *
import cast, hairfix, eye_nl
from cast import Character, child_of

A = sys.argv[sys.argv.index('--') + 1:]
MAIN_RIG, WOMAN_RIG, TEX, VO, OUT = [os.path.abspath(x) for x in A[:5]]
TEX += '/'
FEND = 2290
rnd = random.Random(2501)
sc = bpy.context.scene; vl = bpy.context.view_layer; OB = bpy.data.objects
sc.frame_start, sc.frame_end = 1, FEND
C_CH = coll('CHAR'); C_FX = coll('FX'); C_DEV = coll('DEVICES')
V = Vector
EXAM, ORX, CORR, BED = V((20, 0, 0)), V((40, 0, 0)), V((60, 0, 0)), V((80, 0, 0))


def emit_mat(name, hexc, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL': N.remove(n)
    e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*srgb(hexc), 1); e.inputs[1].default_value = strength; e.name = 'E'
    m.node_tree.links.new(e.outputs[0], N['Material Output'].inputs['Surface'])
    return m


def img_emit(name, path, strength=1.0, alpha=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL': N.remove(n)
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True); t.name = 'IMG'
    t.extension = 'CLIP'
    e = N.new('ShaderNodeEmission'); e.name = 'E'; L.new(t.outputs['Color'], e.inputs[0]); e.inputs[1].default_value = strength
    if alpha:
        tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader')
        L.new(t.outputs['Alpha'], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2])
        L.new(mx.outputs[0], N['Material Output'].inputs['Surface'])
    else:
        L.new(e.outputs[0], N['Material Output'].inputs['Surface'])
    return m


def img_surface(name, path, rough=0.4, alpha=False, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True); t.extension = 'CLIP'
    p = N['Principled BSDF']; L.new(t.outputs['Color'], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough
    p.inputs['Coat Weight'].default_value = coat
    if alpha: L.new(t.outputs['Alpha'], p.inputs['Alpha'])
    return m


def plane(name, w, h, loc, rot, m_, c, parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    o = bpy.context.object; o.name = name; o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(m_); link(o, c)
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = rot
    return o


def rbox(name, size, loc, m_, c, bevel=0.01, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bv = o.modifiers.new('bev', 'BEVEL'); bv.width = bevel; bv.segments = 4; bv.limit_method = 'ANGLE'
    o.data.materials.append(m_); link(o, c)
    if parent: o.parent = parent
    o.location = loc
    return o


def show_ranges(o, ranges):
    """visible only inside [a, b] ranges (hide_render + hide_viewport keyed together)."""
    key_hide(o, 1, True)
    for a, b in ranges:
        key_hide(o, a, False); key_hide(o, b + 1, True)


def pop(o, f_in, dur=7, f_out=None, s1=1.0, over=1.18):
    key_hide(o, max(1, f_in - 1), True); key_hide(o, f_in, False)
    for f, s in ((max(1, f_in - 1), 0.001), (f_in, 0.001), (f_in + int(dur * 0.65), s1 * over), (f_in + dur, s1)):
        o.scale = (s, s, s); o.keyframe_insert('scale', frame=f)
    if f_out:
        o.scale = (s1, s1, s1); o.keyframe_insert('scale', frame=f_out - 6); o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=f_out)
        key_hide(o, f_out + 1, True)


# ======================================================================== cast
cm = cast.append_char(MAIN_RIG, 'Main', C_CH, 'MAIN')
M_RIG, M_BODY = OB['Main_Rig'], OB['Main_Body']
M_ROOT = OB.new('MAIN_ROOT', None); cm.objects.link(M_ROOT); M_RIG.parent = M_ROOT; M_RIG.location = (0, 0, 0)
hairfix.apply()
# hair: dark brown, not grey (client: "short dark hair")
for n in bpy.data.materials['Main_Hair'].node_tree.nodes:
    if n.type == 'MAP_RANGE' and abs(n.inputs['To Min'].default_value - 0.72) < 1e-3:
        n.inputs['To Min'].default_value = 0.42; n.inputs['To Max'].default_value = 0.78
M = Character('Main', M_RIG, M_BODY, M_ROOT, cm)
# skin: clamp texture saturation (an orange baked patch on both wrists/forearms read as a glow under the punchy grade)
_m = bpy.data.materials['Main_Skin']; _N = _m.node_tree.nodes; _L = _m.node_tree.links; _p = _N['Principled BSDF']
_src = _p.inputs['Base Color'].links[0].from_socket
_sp = _N.new('ShaderNodeSeparateColor'); _sp.mode = 'HSV'; _L.new(_src, _sp.inputs[0])
_mn = _N.new('ShaderNodeMath'); _mn.operation = 'MINIMUM'; _mn.inputs[1].default_value = 0.52; _L.new(_sp.outputs[1], _mn.inputs[0])
_cb = _N.new('ShaderNodeCombineColor'); _cb.mode = 'HSV'; _L.new(_sp.outputs[0], _cb.inputs[0]); _L.new(_mn.outputs[0], _cb.inputs[1]); _L.new(_sp.outputs[2], _cb.inputs[2])
_L.new(_cb.outputs[0], _p.inputs['Base Color'])
# shirt: teal scrubs (doctor scenes) <-> mustard tee (years later, S22) keyed on the ShirtSwap colour
SHIRT_SWAP = None
for n in bpy.data.materials['Main_Shirt'].node_tree.nodes:
    if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap'):
        SHIRT_SWAP = n; n.inputs['Use Original'].default_value = 0.0
for f, hx in ((1, '#2FA39B'), (2098, '#2FA39B'), (2099, '#C9961E'), (FEND, '#C9961E')):
    SHIRT_SWAP.inputs['Shirt Colour'].default_value = (*srgb(hx), 1); SHIRT_SWAP.inputs['Shirt Colour'].keyframe_insert('default_value', frame=f)
for fc in iter_fcurves(bpy.data.materials['Main_Shirt'].node_tree.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
# scrub cap: a copy of his hair shell pushed out 5 mm (follows the head through the same armature), OR only
mh = OB['Main_Hair']
CAP = mh.copy(); CAP.data = mh.data.copy(); CAP.name = 'Main_ScrubCap'; cm.objects.link(CAP)
sm_ = CAP.modifiers.new('blob', 'SMOOTH'); sm_.factor = 1.0; sm_.iterations = 40
CAP.modifiers.move(len(CAP.modifiers) - 1, 0)
dsp = CAP.modifiers.new('push', 'DISPLACE'); dsp.strength = 0.010; dsp.mid_level = 0.0
CAP.modifiers.move(len(CAP.modifiers) - 1, 1)
capm = bpy.data.materials.new('ScrubCap'); capm.use_nodes = True; N_ = capm.node_tree.nodes; L_ = capm.node_tree.links
pc = N_['Principled BSDF']; pc.inputs['Roughness'].default_value = 0.85; pc.inputs['Sheen Weight'].default_value = 0.4
wv = N_.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 60; wv.inputs['Distortion'].default_value = 1.5
rmp = N_.new('ShaderNodeValToRGB'); rmp.color_ramp.elements[0].color = (*srgb('#1F6F8A'), 1); rmp.color_ramp.elements[1].color = (*srgb('#2A86A6'), 1)
L_.new(wv.outputs['Fac'], rmp.inputs[0])
# printed fabric (small white/yellow dots, like a patterned scrub cap) so it never reads as hair
tcc = N_.new('ShaderNodeTexCoord'); vo_ = N_.new('ShaderNodeTexVoronoi'); vo_.inputs['Scale'].default_value = 140; L_.new(tcc.outputs['Object'], vo_.inputs['Vector'])
dot_ = N_.new('ShaderNodeMapRange'); L_.new(vo_.outputs['Distance'], dot_.inputs['Value']); dot_.inputs['From Min'].default_value = 0.10; dot_.inputs['From Max'].default_value = 0.16
dot_.inputs['To Min'].default_value = 1.0; dot_.inputs['To Max'].default_value = 0.0
mxp = N_.new('ShaderNodeMix'); mxp.data_type = 'RGBA'; L_.new(dot_.outputs['Result'], mxp.inputs['Factor']); L_.new(rmp.outputs[0], mxp.inputs[6]); mxp.inputs[7].default_value = (*srgb('#F3F0D8'), 1)
L_.new(mxp.outputs[2], pc.inputs['Base Color'])
bp_ = N_.new('ShaderNodeBump'); bp_.inputs['Strength'].default_value = 0.3; L_.new(wv.outputs['Fac'], bp_.inputs['Height']); L_.new(bp_.outputs[0], pc.inputs['Normal'])
CAP.data.materials.clear(); CAP.data.materials.append(capm)
# v201: the cap read as teal hair in test renders (pumpkin-helmet risk) -> no cap; his own hair stays visible
CAP.hide_render = True; CAP.hide_viewport = True

HAS_W = os.path.exists(WOMAN_RIG)
W = None
if HAS_W:
    cw = cast.append_char(WOMAN_RIG, 'Woman', C_CH, 'WOMAN')
    W_RIG = next(o for o in cw.all_objects if o.type == 'ARMATURE')
    W_BODY = OB.get('Woman_Body') or next(o for o in cw.all_objects if o.type == 'MESH' and o.data.shape_keys)
    W_ROOT = OB.new('WOMAN_ROOT', None); cw.objects.link(W_ROOT); W_RIG.parent = W_ROOT; W_RIG.location = (0, 0, 0)
    W = Character('Woman', W_RIG, W_BODY, W_ROOT, cw)
    # patient gown: pale blue recolour of her shirt in the OR only
    wsm = None
    for o in cw.all_objects:
        if o.type == 'MESH' and 'Shirt' in o.name: wsm = o.data.materials[0] if o.data.materials else None
    W_SWAP = None
    if wsm:
        for n in wsm.node_tree.nodes:
            if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap'): W_SWAP = n
    if W_SWAP:
        for f, uo, hx in ((1, 1.0, '#9CCFE8'), (605, 1.0, '#9CCFE8'), (606, 0.0, '#9CCFE8'), (947, 0.0, '#9CCFE8'), (948, 1.0, '#9CCFE8')):
            W_SWAP.inputs['Use Original'].default_value = uo; W_SWAP.inputs['Use Original'].keyframe_insert('default_value', frame=f)
            W_SWAP.inputs['Shirt Colour'].default_value = (*srgb(hx), 1)
        for fc in iter_fcurves(wsm.node_tree.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

# ======================================================================== props
# --- exam wall monitor + tablet screens (pre-rendered eye diagrams), desk monitor post
def set_screen(obj_name, img, strength=1.4):
    o = OB[obj_name]; o.data.materials.clear(); o.data.materials.append(img_emit(obj_name + '_M', TEX + img, strength))
    return o
set_screen('EX_mon_screen', 'diag_normal.png', 1.5)
set_screen('EX_tablet_screen', 'diag_ptosis.png', 1.3)
set_screen('EX_deskmon_screen', 'post_desk.png', 1.4)
# lime loop drawn on the tablet (S07): a curve on the screen plane, bevel grows
tscr = OB['EX_tablet_screen']
cu = bpy.data.curves.new('TabLoop', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0026; cu.bevel_resolution = 2
sp = cu.splines.new('BEZIER'); pts = [(-0.042, -0.018), (-0.044, 0.02), (0.0, 0.052), (0.044, 0.02), (0.042, -0.018)]
sp.bezier_points.add(len(pts) - 1)
for bp, (x, z) in zip(sp.bezier_points, pts):
    bp.co = (x, -0.0095, z); bp.handle_left_type = bp.handle_right_type = 'AUTO'
TABLOOP = OB.new('TabLoop', cu); C_DEV.objects.link(TABLOOP); TABLOOP.parent = OB['EX_tablet']
cu.materials.append(emit_mat('TabLoop_M', '#B6FF3A', 6.0)); cu.bevel_factor_mapping_end = 'SPLINE'
for f, v in ((1, 0.0), (515, 0.0), (570, 1.0)):
    cu.bevel_factor_end = v; cu.keyframe_insert('bevel_factor_end', frame=f)

# --- procedural laptop (bedroom desk) with the logo sticker on the lid
LAPTOP = OB.new('Laptop', None); C_FX.objects.link(LAPTOP)
alu = bpy.data.materials.new('Alu'); alu.use_nodes = True; pa = alu.node_tree.nodes['Principled BSDF']
pa.inputs['Base Color'].default_value = (*srgb('#C9CED3'), 1); pa.inputs['Metallic'].default_value = 0.9; pa.inputs['Roughness'].default_value = 0.28
LBASE = rbox('LaptopBase', (0.235, 0.33, 0.014), (0, 0, 0.007), alu, C_FX, 0.004, LAPTOP)
KB = plane('LaptopKeys', 0.30, 0.13, (-0.01, 0.0, 0.0142), (0, 0, math.radians(90)), img_surface('Keys', TEX + 'keyboard.png', 0.5), C_FX, LAPTOP)
LHINGE = OB.new('LaptopHinge', None); C_FX.objects.link(LHINGE); LHINGE.parent = LAPTOP; LHINGE.location = (0.115, 0, 0.014)
LHINGE.rotation_euler = (0, math.radians(-105 + 90), 0)
LLID = rbox('LaptopLid', (0.008, 0.33, 0.225), (0.004, 0, 0.1125), alu, C_FX, 0.004, LHINGE)
LSCREEN = plane('LaptopScreen', 0.30, 0.19, (-0.0006, 0, 0.115), (math.radians(90), 0, math.radians(-90)), img_emit('LaptopScreen_M', TEX + 'post_compose.png', 1.5), C_FX, LHINGE)
STICKER = plane('LogoSticker', 0.085, 0.085, (0.0086, 0.0, 0.172), (math.radians(90), 0, math.radians(90)), img_surface('Sticker', TEX + 'sticker.png', 0.35, alpha=True, coat=0.5), C_FX, LHINGE)
# screen content swap: compose -> posted (after "shared", f2062)
scr_img_posted = bpy.data.images.load(TEX + 'post_posted.png'); scr_img_compose = LSCREEN.data.materials[0].node_tree.nodes['IMG'].image
SCREEN_POSTED = plane('LaptopScreenPosted', 0.30, 0.19, (-0.0007, 0, 0.115), (math.radians(90), 0, math.radians(-90)), img_emit('LaptopScreenP_M', TEX + 'post_posted.png', 1.5), C_FX, LHINGE)
show_ranges(SCREEN_POSTED, [(2062, FEND)]); show_ranges(LSCREEN, [(1, 2061)])

# --- hearts and comment bubbles (S22-S24)
def heart_mesh(name, size, hexc, c):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = size * 0.18
    cu.bevel_depth = size * 0.12; cu.bevel_resolution = 4
    sp = cu.splines.new('BEZIER'); sp.use_cyclic_u = True
    P_ = [(0, -1.0), (1.0, 0.1), (0.5, 0.9), (0, 0.45), (-0.5, 0.9), (-1.0, 0.1)]
    sp.bezier_points.add(len(P_) - 1)
    for bp, (x, y) in zip(sp.bezier_points, P_):
        bp.co = (x * size, y * size, 0); bp.handle_left_type = bp.handle_right_type = 'AUTO'
    sp.bezier_points[0].handle_left_type = sp.bezier_points[0].handle_right_type = 'VECTOR'
    sp.bezier_points[3].handle_left_type = sp.bezier_points[3].handle_right_type = 'VECTOR'
    o = OB.new(name, cu); c.objects.link(o)
    m = bpy.data.materials.get('HeartGloss')
    if m is None:
        m = bpy.data.materials.new('HeartGloss'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
        p.inputs['Base Color'].default_value = (*srgb(hexc), 1); p.inputs['Roughness'].default_value = 0.12; p.inputs['Coat Weight'].default_value = 1.0
        p.inputs['Emission Color'].default_value = (*srgb(hexc), 1); p.inputs['Emission Strength'].default_value = 0.8
    cu.materials.append(m)
    return o


def bubble_mesh(name, w, h, img, c):
    o = rbox(name, (w, 0.012, h), (0, 0, 0), img_surface(name + '_M', TEX + img, 0.3, coat=0.4), c, h * 0.45)
    # face texture on the front (box UVs: use a plane for the face)
    face = plane(name + '_face', w * 0.92, h * 0.86, (0, -0.0065, 0), (math.radians(90), 0, 0), img_emit(name + '_F', TEX + img, 1.0), c, o)
    o.data.materials.clear(); o.data.materials.append(bpy.data.materials.get('BubbleWhite') or (lambda m: (setattr(m, 'use_nodes', True), m)[1])(bpy.data.materials.new('BubbleWhite')))
    return o

# whisper bubbles (S19) and silhouette kids (flat teal cards with a white rim, no faces)
WHISPER_M = img_emit('Whisper_M', TEX + 'whisper.png', 1.3, alpha=True)

# render only the set that is on screen (smaller BVH per frame)
SET_RANGES = {'EYE': [(1, 132), (339, 400), (756, 886), (1080, 1255), (1301, 1340), (1446, 1476), (2263, FEND)],
              'EXAM': [(133, 338), (401, 605), (948, 1079), (1256, 1300), (1341, 1445), (1477, 1630), (2099, 2183)],
              'OR': [(606, 947)], 'CORR': [(1631, 1932)], 'BED': [(1933, 2098), (2184, 2262)]}
def apply_set_ranges():
    for cn, rr in SET_RANGES.items():
        names = [o.name for o in bpy.data.collections[cn].all_objects if o is not None]
        for nm_ in names:
            o = OB.get(nm_)
            if o is None or o.hide_render: continue          # statically hidden asset parts stay hidden
            ad = o.animation_data
            if ad and ad.action and any(fc.data_path == 'hide_render' for fc in iter_fcurves(ad.action)): continue
            show_ranges(o, rr)
print('FILM_SETUP_DONE', 'woman' if HAS_W else 'NO WOMAN RIG')
exec(open(os.path.join(HERE, 'shots.py')).read())
