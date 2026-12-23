"""CantBlink v201, stage 1: all sets in one file.  blender -b --python set_build.py -- PH_DIR V101_ASSETS.blend OUT.blend
World layout (sets far apart, one camera jumps between them on hard cuts / whips):
  EYE    x=0    10x eye-region macro (eye_nl.py) on a radial aqua backdrop
  EXAM   x=20   exam room: consult chair, stool, wall monitor, desk with tablet + desk monitor, shelves, plants (25+ props)
  OR     x=40   operating room: v101 CC-BY table + lamps, tool cart with the sling dish, stool, vitals monitor, IV pole, carts
  CORR   x=60   school corridor: v101 CC-BY lockers, terrazzo, ceiling lights, notice board, extinguisher, bins, doors, window
  BED    x=80   bedroom: v101 CC-BY bedroom interior (desk, chair, laptop, bed, window) + Poly Haven dressing
"""
import bpy, sys, os, math, random, bmesh
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import eye_nl

A = sys.argv[sys.argv.index('--') + 1:]
PH, V101, OUT = A[0].rstrip('/') + '/', A[1], A[2]
FEND = 2290
rnd = random.Random(25)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 60; sc.frame_start = 1; sc.frame_end = FEND
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.engine = 'CYCLES'; sc.cycles.samples = 96; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.unit_settings.system = 'METRIC'

C = {k: coll(k) for k in ('EYE', 'EXAM', 'OR', 'CORR', 'BED', 'LIB')}
C['LIB'].hide_render = True; C['LIB'].hide_viewport = True
OB = bpy.data.objects
EXAM, ORX, CORR, BED = Vector((20, 0, 0)), Vector((40, 0, 0)), Vector((60, 0, 0)), Vector((80, 0, 0))


# ---------------------------------------------------------------- materials
def tex_mat(name, tid, scale=1.0, tint=None, rough_mul=1.0, bump_str=0.25, proj='BOX', res='2k', bright=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    p = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    base = PH + tid + '/textures/' + tid
    def img(suf, cs):
        for ext in ('.jpg', '.png', '.exr'):
            pth = base + suf + '_' + res + ext
            if os.path.exists(pth):
                t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(pth, check_existing=True)
                t.image.colorspace_settings.name = cs; t.projection = proj; t.projection_blend = 0.3
                L.new(mp.outputs['Vector'], t.inputs['Vector']); return t
        return None
    d = img('_diff', 'sRGB')
    col = d.outputs['Color']
    if tint or bright != 1.0:
        mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1.0
        L.new(col, mix.inputs[6]); t = tint or (1, 1, 1); mix.inputs[7].default_value = (t[0] * bright, t[1] * bright, t[2] * bright, 1); col = mix.outputs[2]
    L.new(col, p.inputs['Base Color'])
    r = img('_rough', 'Non-Color')
    if r:
        rm = N.new('ShaderNodeMath'); rm.operation = 'MULTIPLY'; rm.inputs[1].default_value = rough_mul
        L.new(r.outputs['Color'], rm.inputs[0]); L.new(rm.outputs[0], p.inputs['Roughness'])
    nm = img('_nor_gl', 'Non-Color')
    if nm:
        nn = N.new('ShaderNodeNormalMap'); nn.inputs['Strength'].default_value = bump_str * 2
        L.new(nm.outputs['Color'], nn.inputs['Color']); L.new(nn.outputs['Normal'], p.inputs['Normal'])
    return m


def mat(name, hexc, rough=0.5, metal=0.0, emit=0.0, coat=0.0, alpha=1.0, trans=0.0):
    m = flat(name, hexc, rough=rough, emit=emit, metal=metal)
    p = m.node_tree.nodes['Principled BSDF']; p.inputs['Coat Weight'].default_value = coat
    if trans: p.inputs['Transmission Weight'].default_value = trans
    if alpha < 1: p.inputs['Alpha'].default_value = alpha
    return m


def emit_mat(name, rgb, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL': N.remove(n)
    e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*rgb, 1); e.inputs[1].default_value = strength
    m.node_tree.links.new(e.outputs[0], N['Material Output'].inputs['Surface'])
    return m


def img_mat(name, path, strength=1.0, emissive=True, rough=0.3):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True); t.name = 'IMG'
    p = N['Principled BSDF']; L.new(t.outputs['Color'], p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough
    if emissive:
        L.new(t.outputs['Color'], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = strength
    return m


# ---------------------------------------------------------------- geometry helpers
def box(name, size, loc, mats, c, bevel=0.01, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        bv = o.modifiers.new('bev', 'BEVEL'); bv.width = bevel; bv.segments = 3; bv.limit_method = 'ANGLE'
    for m_ in (mats if isinstance(mats, (list, tuple)) else [mats]): o.data.materials.append(m_)
    link(o, c); return o


def plane(name, w, h, loc, rot, m_, c):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(m_); link(o, c); return o


def cyl(name, r, h, loc, m_, c, rot=(0, 0, 0), verts=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object; o.name = name; o.data.materials.append(m_); bpy.ops.object.shade_smooth(); link(o, c); return o


_LIBCACHE = {}
def ph_objs(tid):
    """append a Poly Haven model's objects once into LIB; returns them (instanced later as linked duplicates)."""
    if tid in _LIBCACHE: return _LIBCACHE[tid]
    d = PH + tid + '/'
    bl = [f for f in os.listdir(d) if f.endswith('.blend')][0]
    with bpy.data.libraries.load(d + bl, link=False) as (src, dst):
        dst.objects = list(src.objects)
    obs = [o for o in dst.objects if o and o.type == 'MESH']
    for o in dst.objects:
        if o and o.type != 'MESH': bpy.data.objects.remove(o)
    for o in obs:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
        C['LIB'].objects.link(o)
    _LIBCACHE[tid] = obs
    return obs


def place(tid, loc, rz=0.0, s=1.0, c=None, name=None, pick=None):
    """place a linked-duplicate copy of a Poly Haven model under an empty (root) at loc, yaw rz (deg)."""
    obs = ph_objs(tid)
    if pick is not None: obs = [obs[i] for i in pick]
    root = OB.new(name or tid, None); (c or C['LIB']).objects.link(root); root.empty_display_size = 0.2
    for o in obs:
        cp = o.copy(); (c or C['LIB']).objects.link(cp); cp.parent = root
    root.location = loc; root.rotation_euler = (0, 0, math.radians(rz)); root.scale = (s, s, s)
    return root


def room(prefix, origin, sx, sy, sz, m_floor, m_wall, m_ceil, c, open_front=True, wall_mats=None):
    o = Vector(origin)
    f = box(prefix + '_floor', (sx, sy, 0.1), o + Vector((0, 0, -0.05)), m_floor, c, 0)
    ce = box(prefix + '_ceiling', (sx, sy, 0.1), o + Vector((0, 0, sz + 0.05)), m_ceil, c, 0)
    wm = wall_mats or {}
    walls = [box(prefix + '_wall_back', (sx, 0.12, sz), o + Vector((0, sy / 2 + 0.06, sz / 2)), wm.get('back', m_wall), c, 0),
             box(prefix + '_wall_L', (0.12, sy, sz), o + Vector((-sx / 2 - 0.06, 0, sz / 2)), wm.get('L', m_wall), c, 0),
             box(prefix + '_wall_R', (0.12, sy, sz), o + Vector((sx / 2 + 0.06, 0, sz / 2)), wm.get('R', m_wall), c, 0)]
    if not open_front:
        walls.append(box(prefix + '_wall_front', (sx, 0.12, sz), o + Vector((0, -sy / 2 - 0.06, sz / 2)), wm.get('front', m_wall), c, 0))
    # skirting
    sk = mat(prefix + '_skirt', '#E9EEF0', 0.4)
    for nm_, sz_, lc in (('B', (sx, 0.02, 0.10), (0, sy / 2 - 0.01, 0.05)), ('L', (0.02, sy, 0.10), (-sx / 2 + 0.01, 0, 0.05)), ('R', (0.02, sy, 0.10), (sx / 2 - 0.01, 0, 0.05))):
        box(prefix + '_skirt' + nm_, sz_, o + Vector(lc), sk, c, 0.003)
    return f, ce, walls


def area(name, loc, tgt, energy, size, c, color=(1, 1, 1), shape='RECTANGLE', size_y=None, spot=None):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.color = color; ld.shape = shape
    ld.size = size; ld.size_y = size_y or size
    o = OB.new(name, ld); c.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def ceiling_panel(name, loc, w, h, c, strength=6.0):
    m_ = bpy.data.materials.get('CeilPanel') or emit_mat('CeilPanel', (1.0, 0.97, 0.92), strength)
    frame = mat('PanelFrame', '#DADFE2', 0.4, 0.3) if 'PanelFrame' not in bpy.data.materials else bpy.data.materials['PanelFrame']
    box(name + '_frame', (w + 0.06, h + 0.06, 0.04), Vector(loc) + Vector((0, 0, 0.01)), frame, c, 0.005)
    p = plane(name, w, h, Vector(loc) + Vector((0, 0, -0.012)), (math.pi, 0, 0), m_, c)
    p.visible_shadow = False
    return p


# ---------------------------------------------------------------- shared materials
M_TERRAZZO = tex_mat('Terrazzo', 'terrazzo_tiles', 0.55, tint=(0.82, 0.90, 0.92))
M_WHITETILE = tex_mat('WhiteTiles', 'long_white_tiles', 0.6, tint=(0.80, 0.95, 0.94))
M_PLASTER_TEAL = tex_mat('PlasterTeal', 'painted_plaster_wall', 0.45, tint=(0.38, 0.80, 0.82), bump_str=0.15)
M_PLASTER_WHITE = tex_mat('PlasterWhite', 'white_plaster_02', 0.6, tint=(0.95, 0.97, 0.98), bump_str=0.1)
M_INTTILE = tex_mat('OrTiles', 'interior_tiles', 0.9, tint=(0.55, 0.88, 0.85))
M_WOODFLOOR = tex_mat('WoodFloor', 'wood_floor', 0.6, tint=(1.0, 0.92, 0.85))
M_CEIL = mat('Ceiling', '#EEF3F4', 0.8)
M_STEEL = mat('Steel', '#C9D0D4', 0.18, 1.0)
M_STEEL_D = mat('SteelDark', '#5A646A', 0.3, 0.9)
M_PLASTIC_W = mat('PlasticWhite', '#EEF1F2', 0.35, coat=0.3)
M_BLACK_GL = mat('BlackGloss', '#0E1012', 0.15, coat=0.6)
M_RUBBER = mat('Rubber', '#1C1F22', 0.7)
M_DRAPE = mat('Drape', '#2E8F95', 0.85)
M_WOODWARM = tex_mat('WoodWarm', 'oak_wood_planks', 1.5, tint=(1.0, 0.85, 0.7))
os.makedirs(os.path.dirname(OUT) + '/tex', exist_ok=True)
TEX = os.path.dirname(OUT) + '/tex/'


# images (screens, chart, board papers) are made by make_tex.py (system python + PIL) into OUT_DIR/tex


# ================================================================ EYE (x=0)
def build_eye():
    lc = bpy.context.view_layer.layer_collection.children['EYE']; bpy.context.view_layer.active_layer_collection = lc
    d = eye_nl.build((0, 0, 1.5))
    # radial aqua backdrop (sky spec: #B8D8E0 centre -> #2CD3D9 edge) far behind
    m_ = bpy.data.materials.new('EyeBackdrop'); m_.use_nodes = True; N = m_.node_tree.nodes; L = m_.node_tree.links
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL': N.remove(n)
    tc = N.new('ShaderNodeTexCoord'); gr = N.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.35, 0.35, 0.35); L.new(tc.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs[0], gr.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); E = ramp.color_ramp.elements
    E[0].position = 0.0; E[0].color = (*srgb('#2CD3D9'), 1); E[1].position = 0.85; E[1].color = (*srgb('#B8D8E0'), 1)
    L.new(gr.outputs['Color'], ramp.inputs[0])
    e = N.new('ShaderNodeEmission'); L.new(ramp.outputs[0], e.inputs[0]); e.inputs[1].default_value = 1.0
    L.new(e.outputs[0], N['Material Output'].inputs['Surface'])
    bd = plane('EyeBackdrop', 8, 8, (0, 2.5, 1.5), (math.radians(90), 0, 0), m_, C['EYE'])
    bd.visible_shadow = False; bd.visible_diffuse = False; bd.visible_glossy = False
    tgt = (0, 0, 1.58)
    area('EYE_key', (-1.1, -1.9, 2.5), tgt, 260, 1.2, C['EYE'], color=(1.0, 0.95, 0.88))
    area('EYE_fill', (1.6, -1.6, 1.3), tgt, 70, 2.0, C['EYE'], color=(0.80, 0.93, 1.0))
    area('EYE_rim', (0.9, 0.6, 2.4), tgt, 120, 0.8, C['EYE'], color=(0.75, 0.95, 1.0))
    cl = area('EYE_catch', (-0.25, -2.6, 1.85), (0, 0, 1.5), 22, 0.35, C['EYE'], shape='DISK')
    cl.visible_diffuse = False
    return d


# ================================================================ EXAM (x=20)
def build_exam():
    c = C['EXAM']; o = EXAM
    room('EX', o + Vector((0, 0.5, 0)), 5.6, 5.0, 3.0, M_TERRAZZO, M_PLASTER_TEAL, M_CEIL, c)
    # window (left wall) with sky + mullions
    sky = emit_mat('ExWindowSky', srgb('#9FE3EA'), 2.2)
    plane('EX_window_sky', 1.6, 1.3, o + Vector((-2.79, 1.2, 1.6)), (math.radians(90), 0, math.radians(90)), sky, c)
    fr = mat('WinFrame', '#F4F6F7', 0.35)
    for dz in (-0.67, 0.67):
        box('EX_win_h%+.0f' % dz, (0.08, 1.7, 0.06), o + Vector((-2.76, 1.2, 1.6 + dz)), fr, c, 0.01)
    for dy in (-0.82, 0.0, 0.82):
        box('EX_win_v%+.1f' % dy, (0.08, 0.06, 1.4), o + Vector((-2.76, 1.2 + dy, 1.6)), fr, c, 0.01)
    # ceiling panels
    for i, (x, y) in enumerate([(-1.2, -0.4), (1.2, -0.4), (-1.2, 1.8), (1.2, 1.8)]):
        ceiling_panel('EX_panel%d' % i, o + Vector((x, y, 2.99)), 1.1, 0.55, c)
    # big wall monitor (S03 diagnosis) on the back wall
    box('EX_mon_body', (1.30, 0.06, 0.78), o + Vector((0.1, 2.95, 1.75)), M_BLACK_GL, c, 0.012)
    scr = mat('ExMonScreen', '#101418', 0.2)
    plane('EX_mon_screen', 1.22, 0.70, o + Vector((0.1, 2.915, 1.75)), (math.radians(90), 0, 0), scr, c)
    box('EX_mon_arm', (0.12, 0.08, 0.12), o + Vector((0.1, 2.98, 1.75)), M_STEEL_D, c, 0.01)
    # eye chart (right wall) + light box
    plane('EX_eyechart', 0.6, 0.9, o + Vector((2.785, 1.4, 1.6)), (math.radians(90), 0, math.radians(-90)), img_mat('EyeChart', TEX + 'eyechart.png', 0.6), c)
    box('EX_chart_frame', (0.03, 0.66, 0.96), o + Vector((2.79, 1.4, 1.6)), M_PLASTIC_W, c, 0.005)
    # patient chair + doctor stool
    place('modern_arm_chair_01', o + Vector((0.85, 0.75, 0)), -90, 1.0, c, 'EX_patient_chair')
    place('metal_stool_01', o + Vector((-0.55, 0.75, 0)), 0, 0.72, c, 'EX_stool')
    # desk (left back) with tablet on a stand, desk monitor, props
    place('metal_office_desk', o + Vector((-1.75, 2.35, 0)), 0, 0.85, c, 'EX_desk')
    DZ = 0.79 * 0.85
    place('clipboard', o + Vector((-2.25, 2.25, DZ)), 15, 1.0, c, 'EX_clipboard')
    place('office_notepads', o + Vector((-1.15, 2.15, DZ)), -10, 1.0, c, 'EX_notepads')
    place('stationery_supplies', o + Vector((-1.0, 2.55, DZ)), 30, 1.0, c, 'EX_stationery')
    place('jug_01', o + Vector((-2.45, 2.55, DZ)), 0, 1.0, c, 'EX_jug')
    place('potted_plant_04', o + Vector((-2.55, 2.2, DZ)), 0, 1.0, c, 'EX_plant_desk')
    place('binder_notebook', o + Vector((-1.4, 2.6, DZ)), 80, 1.0, c, 'EX_binder')
    place('magnifying_glass_01', o + Vector((-1.25, 2.0, DZ + 0.01)), 0, 1.0, c, 'EX_magnifier').rotation_euler = (math.radians(90), 0, math.radians(20))
    # tablet on a desk stand, screen faces the stool (-Y,+X)
    tab = box('EX_tablet', (0.26, 0.012, 0.18), o + Vector((-1.62, 2.05, DZ + 0.17)), M_BLACK_GL, c, 0.006)
    tab.rotation_euler = (math.radians(-12), 0, math.radians(-25))
    tscr = mat('TabletScreen', '#0B1A22', 0.2)
    ts = plane('EX_tablet_screen', 0.24, 0.165, Vector((0, -0.0065, 0)), (math.radians(90), 0, 0), tscr, c); ts.parent = tab
    stand = box('EX_tablet_stand', (0.10, 0.10, 0.012), o + Vector((-1.62, 2.10, DZ + 0.006)), M_STEEL_D, c, 0.004)
    box('EX_tablet_post', (0.02, 0.02, 0.16), o + Vector((-1.62, 2.10, DZ + 0.08)), M_STEEL_D, c, 0.004)
    # desk monitor (S22 office beat: her post)
    dm = box('EX_deskmon', (0.62, 0.035, 0.38), o + Vector((-1.95, 2.62, DZ + 0.40)), M_BLACK_GL, c, 0.01)
    dsc = mat('DeskMonScreen', '#0E1418', 0.2)
    plane('EX_deskmon_screen', 0.58, 0.34, o + Vector((-1.95, 2.6, DZ + 0.40)), (math.radians(90), 0, 0), dsc, c)
    box('EX_deskmon_post', (0.05, 0.05, 0.22), o + Vector((-1.95, 2.66, DZ + 0.11)), M_STEEL_D, c, 0.01)
    box('EX_deskmon_base', (0.22, 0.16, 0.015), o + Vector((-1.95, 2.62, DZ + 0.008)), M_STEEL_D, c, 0.005)
    place('dining_chair_02', o + Vector((-1.95, 1.85, 0)), 180, 1.0, c, 'EX_desk_chair')
    # shelves right back + dressing
    place('steel_frame_shelves_01', o + Vector((1.95, 2.72, 0)), 0, 1.0, c, 'EX_shelves')
    for k, (dz, tid, sc_) in enumerate([(0.42, 'medical_box', 0.9), (0.98, 'medical_box', 0.9), (1.52, 'binder_notebook', 1.0), (2.14, 'potted_plant_02', 0.55)]):
        place(tid, o + Vector((1.85 + 0.1 * (k % 2), 2.72, dz)), 90 * k, sc_, c, 'EX_shelf_%d' % k)
    place('drawer_cabinet', o + Vector((-2.4, 0.2, 0)), 90, 0.75, c, 'EX_drawers')
    place('potted_plant_01', o + Vector((2.45, -0.6, 0)), 30, 1.1, c, 'EX_plant_tall')
    place('calathea_orbifolia_01', o + Vector((-2.35, -0.9, 0)), 0, 1.4, c, 'EX_plant_floor')
    place('metal_trash_can', o + Vector((-0.85, 2.7, 0)), 0, 0.6, c, 'EX_bin')
    place('wheelchair_01', o + Vector((2.2, 0.9, 0)), -120, 0.95, c, 'EX_wheelchair')
    place('wall_clock', o + Vector((-0.9, 2.94, 2.35)), 0, 1.0, c, 'EX_clock')
    place('hanging_picture_frame_01', o + Vector((1.25, 2.94, 1.75)), 0, 0.7, c, 'EX_frame1')
    place('hanging_picture_frame_02', o + Vector((-2.78, -0.4, 1.7)), 90, 0.8, c, 'EX_frame2')
    place('anthurium_botany_01', o + Vector((2.05, 2.72, 0.98 + 0.25)), 0, 0.45, c, 'EX_anthurium')
    # lights: warm key from the window side, cool fill, practical bounce
    area('EX_key', o + Vector((-2.0, -1.2, 2.6)), o + Vector((0.2, 0.8, 1.2)), 420, 1.6, c, color=(1.0, 0.94, 0.86))
    area('EX_fill', o + Vector((2.2, -1.8, 1.9)), o + Vector((0.1, 0.8, 1.2)), 140, 2.2, c, color=(0.82, 0.93, 1.0))
    area('EX_rim', o + Vector((0.4, 2.6, 2.6)), o + Vector((0.2, 0.7, 1.3)), 160, 1.0, c, color=(0.85, 0.97, 1.0))
    area('EX_top', o + Vector((0.0, 0.8, 2.92)), o + Vector((0.0, 0.8, 0.0)), 220, 3.0, c, color=(1.0, 0.98, 0.95))


# ================================================================ OR (x=40)
def build_or(v101):
    c = C['OR']; o = ORX
    room('OR', o + Vector((0, 0.4, 0)), 6.4, 6.0, 3.2, M_WHITETILE, M_INTTILE, M_CEIL, c)
    for i, (x, y) in enumerate([(-1.5, -1.0), (1.5, -1.0), (-1.5, 2.0), (1.5, 2.0)]):
        ceiling_panel('OR_panel%d' % i, o + Vector((x, y, 3.19)), 1.2, 0.6, c, 5.0)
    # v101 CC-BY table and lamps (re-placed)
    tbl = v101['OR_table']; link_tree(tbl, c)
    tbl.location = o + Vector((0.0, 0.6, 0.0)); tbl.rotation_euler = (0, 0, 0)
    lamps = v101['OR_lamps']; link_tree(lamps, c)
    lamps.location = o + Vector((-0.4, 1.2, 3.15))
    # tool cart beside the head end with the steel dish + sling coil (S09: no hands near it)
    tc_ = place('tool_cart', o + Vector((-1.25, 1.55, 0)), 90, 0.9, c, 'OR_toolcart')
    for ch in tc_.children: ch.data = ch.data.copy(); ch.data.materials.clear(); ch.data.materials.append(M_PLASTIC_W)
    TOP = 0.96 * 0.9
    tray = box('OR_tray', (0.46, 0.32, 0.018), o + Vector((-1.25, 1.55, TOP + 0.01)), M_STEEL, c, 0.008)
    # steel dish (lathe) + coil
    bm = bmesh.new()
    prof = [(0.0, 0.0), (0.075, 0.0), (0.085, 0.012), (0.092, 0.026), (0.095, 0.03)]
    verts = [bm.verts.new((r, 0, z)) for r, z in prof]
    for a_, b_ in zip(verts[:-1], verts[1:]): bm.edges.new((a_, b_))
    bmesh.ops.spin(bm, geom=bm.verts[:] + bm.edges[:], cent=(0, 0, 0), axis=(0, 0, 1), angle=math.radians(360), steps=48, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = bpy.data.meshes.new('Dish'); bm.to_mesh(me); bm.free()
    dish = OB.new('OR_dish', me); c.objects.link(dish); dish.location = o + Vector((-1.18, 1.55, TOP + 0.02))
    me.materials.append(M_STEEL); sol = dish.modifiers.new('s', 'SOLIDIFY'); sol.thickness = 0.002
    for pg in me.polygons: pg.use_smooth = True
    cu = bpy.data.curves.new('SlingCoil', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0016; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); n = 240; sp.points.add(n - 1)
    for i in range(n):
        t = i / (n - 1); a_ = t * 2 * math.pi * 3.4; r = 0.028 + 0.040 * t
        sp.points[i].co = (r * math.cos(a_), r * math.sin(a_), 0.0035 + 0.0012 * math.sin(a_ * 3), 1)
    coil = OB.new('SlingCoil', cu); c.objects.link(coil); coil.parent = dish
    sil = mat('SiliconeSling', '#5FE08A', 0.15, coat=0.8, trans=0.15); cu.materials.append(sil)
    place('medical_tape', o + Vector((-1.40, 1.48, TOP + 0.03)), 0, 1.0, c, 'OR_tape')
    gz = mat('Gauze', '#F7F7F2', 0.9)
    for k in range(3):
        box('OR_gauze%d' % k, (0.07, 0.07, 0.006), o + Vector((-1.36 + 0.015 * k, 1.66, TOP + 0.022 + 0.006 * k)), gz, c, 0.002)
    pk = mat('SuturePack', '#3FA9D8', 0.35, coat=0.4)
    box('OR_pack1', (0.09, 0.05, 0.004), o + Vector((-1.10, 1.68, TOP + 0.021)), pk, c, 0.001)
    box('OR_pack2', (0.09, 0.05, 0.004), o + Vector((-1.05, 1.44, TOP + 0.021)), pk, c, 0.001)
    # surgeon stool at the head end
    place('metal_stool_02', o + Vector((-2.15, 0.575, 0)), 0, 1.05, c, 'OR_stool')
    # vitals monitor on a pole + IV pole
    cyl('OR_mon_pole', 0.02, 1.5, o + Vector((1.25, 2.4, 0.75)), M_STEEL, c)
    cyl('OR_mon_base', 0.25, 0.04, o + Vector((1.25, 2.4, 0.02)), M_STEEL_D, c)
    vm = box('OR_vitals', (0.48, 0.07, 0.32), o + Vector((1.25, 2.36, 1.58)), M_PLASTIC_W, c, 0.015)
    vm.rotation_euler = (0, 0, math.radians(-20))
    vs = plane('OR_vitals_screen', 0.42, 0.26, Vector((0, -0.036, 0)), (math.radians(90), 0, 0), img_mat('Vitals', TEX + 'vitals.png', 1.6), c); vs.parent = vm
    cyl('OR_iv_pole', 0.012, 2.0, o + Vector((-1.05, -0.45, 1.0)), M_STEEL, c)
    cyl('OR_iv_base', 0.22, 0.03, o + Vector((-1.05, -0.45, 0.02)), M_STEEL_D, c)
    ivb = mat('IVBag', '#E8F6FF', 0.1, trans=0.7, coat=0.6)
    bag = box('OR_iv_bag', (0.12, 0.04, 0.2), o + Vector((-1.05, -0.45, 1.82)), ivb, c, 0.02)
    place('industrial_storage_cart', o + Vector((2.3, 2.85, 0)), 180, 0.8, c, 'OR_cart')
    place('steel_frame_shelves_02', o + Vector((-2.7, 2.9, 0)), 0, 1.0, c, 'OR_shelves')
    for k in range(3):
        place('medical_box', o + Vector((-2.7, 2.9, 0.42 + 0.56 * k)), 90 * k, 0.8, c, 'OR_mbox%d' % k)
    place('wall_clock', o + Vector((0.4, 3.33, 2.55)), 0, 1.1, c, 'OR_clock')
    place('metal_trash_can', o + Vector((2.6, 0.2, 0)), 0, 0.55, c, 'OR_bin')
    # drape over the patient (body from the chest down) is added in film.py (it depends on her pose)
    area('OR_key', o + Vector((-1.6, -1.6, 2.8)), o + Vector((0, 1.2, 1.0)), 380, 1.6, c, color=(1.0, 0.96, 0.9))
    area('OR_fill', o + Vector((2.2, -1.4, 1.8)), o + Vector((0, 1.2, 1.0)), 140, 2.4, c, color=(0.8, 0.94, 1.0))
    area('OR_surg', o + Vector((0.3, 1.2, 2.55)), o + Vector((0.0, 1.0, 0.9)), 650, 0.55, c, color=(1.0, 0.98, 0.95), shape='DISK')
    area('OR_rim', o + Vector((0.5, 3.0, 2.4)), o + Vector((0, 1.4, 1.1)), 180, 1.0, c, color=(0.8, 0.97, 1.0))


def link_tree(root, c):
    for ob in [root] + list(root.children_recursive):
        for u in list(ob.users_collection): u.objects.unlink(ob)
        c.objects.link(ob)


# ================================================================ CORRIDOR (x=60)
def build_corr(v101):
    c = C['CORR']; o = CORR
    L_, W_ = 24.0, 3.4
    room('CO', o + Vector((0, 8.5, 0)), W_, L_, 3.1, M_TERRAZZO, M_PLASTER_TEAL, M_CEIL, c, open_front=False)
    for i in range(7):
        ceiling_panel('CO_panel%d' % i, o + Vector((0, -1.0 + 3.0 * i, 3.09)), 0.6, 1.3, c, 5.5)
    # end window with sky
    sky = emit_mat('CoWindowSky', srgb('#8EDDE6'), 2.5)
    plane('CO_window_sky', 2.4, 1.6, o + Vector((0, 20.69, 1.7)), (math.radians(90), 0, 0), sky, c)
    fr = bpy.data.materials['WinFrame']
    for dx in (-1.2, 0, 1.2):
        box('CO_win_v%+.1f' % dx, (0.07, 0.08, 1.7), o + Vector((dx, 20.66, 1.7)), fr, c, 0.01)
    for dz in (-0.82, 0.82):
        box('CO_win_h%+.1f' % dz, (2.5, 0.08, 0.07), o + Vector((0, 20.66, 1.7 + dz)), fr, c, 0.01)
    # v101 lockers: they were around x=40, move by +20
    for ob in v101['lockers']:
        link_tree(ob, c); ob.location.x += 20.0
    # notice board, doors, extinguisher, alarm, bins, sign, clock, desk outside a classroom
    cork = mat('Cork', '#B98A5A', 0.9)
    box('CO_board', (0.03, 1.6, 0.9), o + Vector((1.68, 8.0, 1.55)), cork, c, 0.01)
    box('CO_board_frame', (0.035, 1.66, 0.96), o + Vector((1.685, 8.0, 1.55)), bpy.data.materials['WinFrame'], c, 0.01)
    for i in range(6):
        p = plane('CO_paper%d' % i, 0.2, 0.26, o + Vector((1.66, 7.4 + 0.25 * i, 1.55 + (0.18 if i % 2 else -0.15))), (math.radians(90), 0, math.radians(-90) + math.radians(rnd.uniform(-6, 6))),
                  img_mat('Paper%d' % i, TEX + f'paper{i}.png', 0.0, emissive=False, rough=0.8), c)
    door = mat('DoorWood', '#3B7FA8', 0.45, coat=0.2)
    for k, y in enumerate([3.0, 12.0]):
        box('CO_door%d' % k, (0.06, 1.0, 2.2), o + Vector((1.67, y, 1.1)), door, c, 0.01)
        box('CO_doorframe%d' % k, (0.07, 1.12, 2.28), o + Vector((1.69, y, 1.14)), bpy.data.materials['WinFrame'], c, 0.01)
        box('CO_doorwin%d' % k, (0.065, 0.35, 0.5), o + Vector((1.665, y, 1.55)), mat('DoorGlass%d' % k, '#BFEFF5', 0.05, trans=0.0, emit=0.6), c, 0.005)
    place('korean_fire_extinguisher_01', o + Vector((1.55, 5.6, 0.0)), -90, 1.0, c, 'CO_ext')
    place('fire_alarm', o + Vector((1.69, 5.6, 1.45)), -90, 1.6, c, 'CO_alarm')
    place('metal_trash_can', o + Vector((1.4, 9.6, 0)), 0, 0.6, c, 'CO_bin')
    place('WetFloorSign_01', o + Vector((-0.4, 13.5, 0)), 30, 1.0, c, 'CO_wet')
    place('wall_clock', o + Vector((1.69, 10.5, 2.4)), -90, 1.1, c, 'CO_clock')
    place('SchoolDesk_01', o + Vector((1.2, 14.6, 0)), -90, 1.0, c, 'CO_desk')
    place('SchoolChair_01', o + Vector((0.75, 14.6, 0)), 90, 1.0, c, 'CO_chair')
    place('potted_plant_01', o + Vector((1.35, 18.5, 0)), 0, 1.1, c, 'CO_plant')
    place('standing_chalkboard_01', o + Vector((1.1, 16.5, 0)), -100, 1.0, c, 'CO_chalk')
    area('CO_key', o + Vector((-1.2, -1.5, 2.7)), o + Vector((0, 4.5, 1.2)), 420, 1.8, c, color=(1.0, 0.95, 0.88))
    area('CO_fill', o + Vector((1.2, 1.0, 2.4)), o + Vector((-0.5, 5.0, 1.0)), 160, 2.0, c, color=(0.8, 0.94, 1.0))
    area('CO_mid', o + Vector((0, 8.0, 3.0)), o + Vector((0, 8.0, 0)), 300, 2.5, c, color=(1.0, 0.98, 0.95))
    area('CO_end', o + Vector((0, 19.5, 2.2)), o + Vector((0, 12.0, 1.0)), 380, 2.4, c, color=(0.9, 0.97, 1.0))


# ================================================================ BEDROOM (x=80)
def build_bed(v101):
    c = C['BED']; o = BED
    br = v101['Bedroom']; link_tree(br, c)
    # dressing (Poly Haven) placed in film.py after measuring the bedroom; lights here
    area('BD_window', o + Vector((2.6, -0.1, 1.6)), o + Vector((0.8, -0.4, 1.1)), 300, 1.6, c, color=(0.92, 0.97, 1.0))
    area('BD_key', o + Vector((1.5, -1.8, 2.3)), o + Vector((0.85, -0.45, 1.2)), 260, 1.2, c, color=(1.0, 0.94, 0.86))
    area('BD_fill', o + Vector((-0.6, -1.6, 1.7)), o + Vector((0.85, -0.45, 1.1)), 100, 2.0, c, color=(0.85, 0.94, 1.0))
    area('BD_top', o + Vector((0.5, 0.0, 2.5)), o + Vector((0.5, 0.0, 0.0)), 160, 2.5, c, color=(1.0, 0.97, 0.94))


# ---------------------------------------------------------------- v101 assets
with bpy.data.libraries.load(V101, link=False) as (src, dst):
    dst.objects = list(src.objects)
v101_obs = [ob for ob in dst.objects if ob]
for ob in v101_obs:
    C['LIB'].objects.link(ob); ob.hide_render = False; ob.hide_viewport = False
V = {'OR_table': OB['OR_table'], 'OR_lamps': OB['OR_lamps'], 'Bedroom': OB['Bedroom'],
     'lockers': [ob for ob in v101_obs if ob.parent is None and ob.name.startswith('SCHOOL LOCKER')]}
lk = OB.get('Lockers_src')
if lk:
    for ob in [lk] + list(lk.children_recursive): bpy.data.objects.remove(ob, do_unlink=True)

build_eye(); build_exam(); build_or(V); build_corr(V); build_bed(V)

# world: teal sky for camera rays, soft interior HDRI for light
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; L = w.node_tree.links
bg = N['Background']; env = N.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(PH + 'hdri/childrens_hospital_2k.hdr')
L.new(env.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 0.35
bg2 = N.new('ShaderNodeBackground'); bg2.inputs['Color'].default_value = (*srgb('#2CD3D9'), 1); bg2.inputs['Strength'].default_value = 1.0
lp = N.new('ShaderNodeLightPath'); mx = N.new('ShaderNodeMixShader')
L.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); L.new(bg.outputs[0], mx.inputs[1]); L.new(bg2.outputs[0], mx.inputs[2])
L.new(mx.outputs[0], N['World Output'].inputs['Surface'])
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SET_SAVED', OUT)
