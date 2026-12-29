"""FIC-005 sets: the museum hall (x -12..12, y -6..6, z 0..6) and the bright back lot outside its far wall (x > 12).
Exhibit vitrines (white plinth + clean glass + label), the frosted locked case, the empty case, the tall display tower,
the day screen, alarms, banners with the logo, the burn barrel. Returns a dict of handles/positions."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Euler
from hlib import srgb, coll, link_to, mat_basic, emit_mat, pbr
import assets as A
V = Vector

def img_mat(name, path, emit=0.0, rough=0.4, alpha=False, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    t = N.new('ShaderNodeTexImage'); t.name = 'IMG'; t.image = bpy.data.images.load(path, check_existing=True)
    L.new(t.outputs['Color'], P.inputs['Base Color']); P.inputs['Roughness'].default_value = rough; P.inputs['Coat Weight'].default_value = coat
    if emit:
        L.new(t.outputs['Color'], P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = emit
    if alpha:
        L.new(t.outputs['Alpha'], P.inputs['Alpha'])
    return m

def glass_mat(name, frosted=False, tint='#EAF6FA'):
    """clean thin glass: transparent + a faint gloss sheen (no refraction, no dark shadows); frosted = milky translucent"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (*srgb(tint), 1)
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.25 if frosted else 0.03
    fr = N.new('ShaderNodeLayerWeight'); fr.inputs['Blend'].default_value = 0.05
    fm = N.new('ShaderNodeMath'); fm.operation = 'MULTIPLY'; fm.inputs[1].default_value = 0.5; L.new(fr.outputs['Fresnel'], fm.inputs[0])
    mx = N.new('ShaderNodeMixShader'); L.new(fm.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2])
    out = mx
    if frosted:
        df = N.new('ShaderNodeBsdfDiffuse'); df.inputs['Color'].default_value = (*srgb('#EEF3F4'), 1)
        m2 = N.new('ShaderNodeMixShader'); m2.inputs[0].default_value = 0.82; L.new(mx.outputs[0], m2.inputs[1]); L.new(df.outputs[0], m2.inputs[2]); out = m2
    lp = N.new('ShaderNodeLightPath'); tr2 = N.new('ShaderNodeBsdfTransparent'); m3 = N.new('ShaderNodeMixShader')
    L.new(lp.outputs['Is Shadow Ray'], m3.inputs[0]); L.new(out.outputs[0], m3.inputs[1]); L.new(tr2.outputs[0], m3.inputs[2])
    L.new(m3.outputs[0], N['Material Output'].inputs[0])
    return m

def box(name, c, size, mat, coll_, bevel=0.0, seg=3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.active_object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        b = o.modifiers.new('Bevel', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'
    o.data.materials.append(mat); link_to(o, coll_)
    for p in o.data.polygons: p.use_smooth = True
    return o

def plane(name, c, size, mat, coll_, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=c, rotation=[math.radians(a) for a in rot]); o = bpy.context.active_object
    o.name = name; o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat); link_to(o, coll_); return o

def lathe(name, prof, mat, coll_, seg=48, loc=(0, 0, 0)):
    """profile [(r, z)] spun around Z"""
    bm = bmesh.new(); rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg; rings.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in prof])
    for i in range(seg):
        r0, r1 = rings[i], rings[(i + 1) % seg]
        for j in range(len(prof) - 1): bm.faces.new((r0[j], r1[j], r1[j + 1], r0[j + 1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); coll_.objects.link(o); o.location = loc; me.materials.append(mat); return o

M = {}
def mats(UI):
    M['plinth'] = mat_basic('Plinth', '#F4F1EA', rough=0.35, coat=0.2)
    M['steel'] = mat_basic('Steel', '#C9CDD2', rough=0.22, metal=1.0)
    M['brass'] = mat_basic('Brass', '#D9A441', rough=0.25, metal=1.0)
    M['gold'] = mat_basic('Gold', '#F2B632', rough=0.12, metal=1.0)
    M['black'] = mat_basic('BlackGloss', '#141518', rough=0.2, coat=0.4)
    M['glass'] = glass_mat('Glass'); M['frost'] = glass_mat('Frost', frosted=True)
    M['velvet'] = mat_basic('Velvet', '#9E1424', rough=0.8)
    M['trim'] = mat_basic('Trim', '#D8B45A', rough=0.3, metal=0.8)
    M['teal'] = mat_basic('WallTeal', '#0E6670', rough=0.6)
    M['ceil'] = mat_basic('Ceiling', '#F6F4EE', rough=0.7)
    M['sky'] = emit_mat('Skylight', '#F4FBFF', 9.0)
    for k in ('lab_phone', 'lab_news', 'lab_trophy', 'lab_lock', 'lab_blank', 'lab_acq', 'plaque', 'badge', 'newspaper',
              'day_tuesday', 'day_wednesday', 'day_thursday', 'phone_screen', 'banner_logo', 'poster_0', 'poster_1', 'poster_2'):
        e = 2.5 if k.startswith(('lab_lock', 'lab_acq', 'lab_blank', 'day_', 'phone')) else 0.0
        M[k] = img_mat('UI_' + k, os.path.join(UI, k + '.png'), emit=e, rough=0.35)

def vitrine(name, c, coll_, plinth=(0.7, 0.7, 1.0), glass=(0.62, 0.62, 0.55), frosted=False, label=None, yaw=0.0, case=True):
    """plinth + glass hood; label card on the plinth's front (+X local after yaw). returns dict"""
    c = V(c); R = Matrix.Rotation(math.radians(yaw), 3, 'Z'); out = {}
    p = box(name + '_Plinth', c + V((0, 0, plinth[2] / 2)), plinth, M['plinth'], coll_, bevel=0.012)
    p.rotation_euler.z = math.radians(yaw)
    base = box(name + '_Base', c + V((0, 0, 0.03)), (plinth[0] + 0.06, plinth[1] + 0.06, 0.06), M['black'], coll_, bevel=0.01)
    base.rotation_euler.z = math.radians(yaw)
    top = box(name + '_Top', c + V((0, 0, plinth[2] + 0.01)), (plinth[0] + 0.03, plinth[1] + 0.03, 0.02), M['black'], coll_, bevel=0.005)
    top.rotation_euler.z = math.radians(yaw)
    out['plinth'] = p; out['top_z'] = plinth[2] + 0.02
    if case:
        gz = plinth[2] + 0.02 + glass[2] / 2
        panes = {}
        for k, (off, sz) in {'front': ((glass[0] / 2, 0, 0), (0.008, glass[1], glass[2])), 'back': ((-glass[0] / 2, 0, 0), (0.008, glass[1], glass[2])),
                             'left': ((0, glass[1] / 2, 0), (glass[0], 0.008, glass[2])), 'right': ((0, -glass[1] / 2, 0), (glass[0], 0.008, glass[2])),
                             'lid': ((0, 0, glass[2] / 2), (glass[0], glass[1], 0.008))}.items():
            g = box(f'{name}_G_{k}', c + R @ V(off) + V((0, 0, gz)), sz, M['frost'] if frosted else M['glass'], coll_)
            g.rotation_euler.z = math.radians(yaw); panes[k] = g
        # steel edge frame (vertical posts + top rim)
        for sx in (-1, 1):
            for sy in (-1, 1):
                po = box(f'{name}_Post', c + R @ V((sx * glass[0] / 2, sy * glass[1] / 2, 0)) + V((0, 0, gz)), (0.014, 0.014, glass[2] + 0.01), M['steel'], coll_)
                po.rotation_euler.z = math.radians(yaw)
        out['panes'] = panes; out['glass_top'] = plinth[2] + 0.02 + glass[2]
    if label:
        lb = plane(name + '_Label', c + R @ V((plinth[0] / 2 + 0.002, 0, plinth[2] * 0.74)), (0.34, 0.17), M[label], coll_, rot=(90, 0, 90 + yaw))
        out['label'] = lb
    out['c'] = c; out['yaw'] = yaw
    return out

def build(UI, BRAND, ROOT='MUSEUM'):
    random.seed(3)
    mats(UI)
    C = coll(ROOT); H = {}
    # ---------------- hall shell
    fl = plane('HallFloor', (0, 0, 0), (24, 12), pbr('Marble', os.path.join(A.PH, 'terrazzo_tiles'), scale=5.0, rough_mul=0.35, bump=0.2, bright=1.15), C)
    for p in fl.data.polygons: p.use_smooth = True
    ce = plane('HallCeiling', (0, 0, 6.0), (24, 12), M['ceil'], C, rot=(180, 0, 0))
    plas = pbr('Plaster', os.path.join(A.PH, 'white_plaster_02'), scale=3.0, tint='#0E6670', tint_fac=1.0, bump=0.25, bright=1.4)
    def wall(nm, c, s, rot): return plane(nm, c, s, plas, C, rot=rot)
    wall('Wall_N', (0, 6.0, 3), (24, 6), (90, 0, 180)); wall('Wall_S', (0, -6.0, 3), (24, 6), (90, 0, 0))
    wall('Wall_W', (-12, 0, 3), (12, 6), (90, 0, -90))
    # far wall (x = 12) with the side door (y -4.4..-3.0) and a window (y -1.9..-0.3, z 1.0..2.4): built from panels
    for nm, yc, ys, zc, zs in (('Wall_E1', 2.85, 6.3, 3, 6), ('Wall_E2', -5.2, 1.6, 3, 6), ('Wall_E3', -3.7, 1.4, 4.12, 3.76),
                               ('Wall_E4', -1.1, 1.6, 4.2, 3.6), ('Wall_E5', -1.1, 1.6, 0.5, 1.0), ('Wall_E6', -2.45, 1.1, 3, 6)):
        wall(nm, (12, yc, zc), (ys, zs), (90, 0, 90))
    # wainscot + gold trim lines
    for nm, c, s, r in (('Wain_N', (0, 5.985, 0.5), (24, 1.0), (90, 0, 180)), ('Wain_S', (0, -5.985, 0.5), (24, 1.0), (90, 0, 0)), ('Wain_W', (-11.985, 0, 0.5), (12, 1.0), (90, 0, -90))):
        plane(nm, c, s, M['ceil'], C, rot=r)
    for y in (5.97, -5.97):
        box('TrimH', (0, y, 1.02), (24, 0.03, 0.04), M['trim'], C); box('TrimT', (0, y, 4.6), (24, 0.03, 0.05), M['trim'], C)
    # skylights: emissive panels + soft area lights
    for x in (-8, -2.5, 3, 8.5):
        plane('Skylight', (x, 0, 5.99), (3.6, 4.0), M['sky'], C, rot=(180, 0, 0))
        box('SkyFrame', (x, 0, 5.96), (3.8, 4.2, 0.06), M['ceil'], C)
        ld = bpy.data.lights.new('SkyA', 'AREA'); ld.shape = 'RECTANGLE'; ld.size = 3.4; ld.size_y = 3.8; ld.energy = 900; ld.color = srgb('#FFF6EA')
        lo = bpy.data.objects.new('SkyA', ld); C.objects.link(lo); lo.location = (x, 0, 5.85)
    # bounce fill from the floor up (lifts faces)
    ld = bpy.data.lights.new('HallFill', 'AREA'); ld.size = 18; ld.size_y = 9; ld.shape = 'RECTANGLE'; ld.energy = 600; ld.color = srgb('#FFEFE0')
    lo = bpy.data.objects.new('HallFill', ld); C.objects.link(lo); lo.location = (0, 0, 0.05); lo.rotation_euler = (math.pi, 0, 0)
    # door (steel, push bar) + window frame + glass
    door = box('SideDoor', (12.02, -3.7, 1.1), (0.05, 1.36, 2.2), mat_basic('DoorRed', '#B4262C', rough=0.35, coat=0.3), C, bevel=0.01)
    box('DoorBar', (11.96, -3.7, 1.05), (0.05, 1.1, 0.06), M['steel'], C, bevel=0.01)
    box('DoorBarO', (12.08, -3.95, 1.05), (0.05, 0.12, 0.2), M['steel'], C, bevel=0.01)
    for (yc, zc, ys, zs) in ((-3.0, 1.1, 0.08, 2.25), (-4.4, 1.1, 0.08, 2.25), (-3.7, 2.24, 1.48, 0.08)):
        box('DoorFrame', (12.0, yc, zc), (0.2, ys, zs), M['steel'], C)
    box('WinGlass', (12.0, -1.1, 1.7), (0.01, 1.6, 1.4), M['glass'], C)
    for (yc, zc, ys, zs) in ((-1.9, 1.7, 0.06, 1.46), (-0.3, 1.7, 0.06, 1.46), (-1.1, 1.0, 1.66, 0.06), (-1.1, 2.4, 1.66, 0.06), (-1.1, 1.7, 0.04, 1.4)):
        box('WinFrame', (12.0, yc, zc), (0.22, ys, zs), M['ceil'], C)
    H['door'] = door
    # ---------------- exhibits
    # phone 2041 on a turntable
    vp = vitrine('Phone', (-7.0, 0.0, 0), C, plinth=(0.7, 0.7, 1.05), glass=(0.6, 0.6, 0.5), label='lab_phone', yaw=0)
    bpy.ops.mesh.primitive_cube_add(size=1); ph = bpy.context.active_object; ph.name = 'Phone2041'
    ph.scale = (0.075, 0.0085, 0.16); bpy.ops.object.transform_apply(scale=True)
    b = ph.modifiers.new('B', 'BEVEL'); b.width = 0.003; b.segments = 4
    ph.data.materials.append(mat_basic('PhoneTi', '#D7DCE2', rough=0.18, metal=1.0)); link_to(ph, C)
    scr = plane('PhoneScreen', (0, 0, 0), (0.068, 0.152), M['phone_screen'], C, rot=(90, 0, 0)); scr.parent = ph; scr.location = (0, -0.0064, 0)
    stand = lathe('PhoneStand', [(0.0, 0.0), (0.09, 0.0), (0.09, 0.012), (0.03, 0.02), (0.012, 0.05), (0.0, 0.05)], M['steel'], C, loc=vp['c'] + V((0, 0, vp['top_z'])))
    ph.location = vp['c'] + V((0, 0, vp['top_z'] + 0.05 + 0.08)); ph.rotation_euler = (math.radians(-8), 0, math.radians(90))
    holo = plane('PhoneHolo', vp['c'] + V((0, 0, vp['top_z'] + 0.34)), (0.13, 0.13), img_mat('HoloM', os.path.join(UI, 'holo.png'), emit=4.0, alpha=True), C, rot=(90, 0, 90))
    H['phone'] = ph; H['phone_v'] = vp; H['holo'] = holo
    # newspaper on an angled stand
    vn = vitrine('News', (-3.0, 3.2, 0), C, plinth=(0.8, 0.8, 1.0), glass=(0.72, 0.72, 0.42), label='lab_news', yaw=-90)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=20, y_subdivisions=28, size=1); np_ = bpy.context.active_object; np_.name = 'Newspaper'
    np_.scale = (0.40, 0.54, 1); bpy.ops.object.transform_apply(scale=True)
    for v in np_.data.vertices: v.co.z = 0.012 * math.sin(v.co.x * 9.0) + 0.006 * math.cos(v.co.y * 7)
    np_.data.materials.append(M['newspaper']); link_to(np_, C)
    for p in np_.data.polygons: p.use_smooth = True
    np_.location = vn['c'] + V((0, -0.05, vn['top_z'] + 0.14)); np_.rotation_euler = (math.radians(55), 0, math.radians(0))
    box('NewsStand', vn['c'] + V((0, 0.06, vn['top_z'] + 0.1)), (0.3, 0.02, 0.2), M['black'], C).rotation_euler.x = math.radians(-35)
    H['news'] = np_; H['news_v'] = vn
    # championship trophy (lathe cup + handles + base + plaque)
    vt = vitrine('Trophy', (-3.0, -3.2, 0), C, plinth=(0.8, 0.8, 0.95), glass=(0.66, 0.66, 0.75), label='lab_trophy', yaw=90)
    tz = vt['top_z']
    base = box('TrophyBase', vt['c'] + V((0, 0, tz + 0.06)), (0.22, 0.22, 0.12), M['black'], C, bevel=0.01)
    pl = plane('TrophyPlaque', vt['c'] + V((0, 0.1115, tz + 0.06)), (0.16, 0.08), M['plaque'], C, rot=(90, 0, 180))
    cup = lathe('TrophyCup', [(0.0, 0.0), (0.075, 0.0), (0.07, 0.015), (0.022, 0.03), (0.018, 0.12), (0.03, 0.15), (0.03, 0.16), (0.06, 0.19),
                              (0.10, 0.26), (0.115, 0.34), (0.118, 0.40), (0.112, 0.402), (0.105, 0.34), (0.09, 0.27), (0.0, 0.24)], M['gold'], C,
                loc=vt['c'] + V((0, 0, tz + 0.12)))
    for s in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.06, minor_radius=0.011, location=vt['c'] + V((0, s * 0.13, tz + 0.12 + 0.31)), rotation=(math.radians(90), 0, 0))
        hd = bpy.context.active_object; hd.name = 'TrophyHandle'; hd.data.materials.append(M['gold']); link_to(hd, C)
    H['trophy'] = cup; H['trophy_v'] = vt
    # atmosphere exhibits (Poly Haven), each on a plinth with a label-free brass plate
    def show(aid, c, size, yaw=0, plinth=(0.6, 0.6, 0.9), case=False, glass=(0.5, 0.5, 0.6)):
        v = vitrine('Ex_' + aid, c, C, plinth=plinth, glass=glass, yaw=yaw, case=case)
        try:
            o = A.place(A.ph(aid, size=size), C, V(c) + V((0, 0, v['top_z'])), rot=(0, 0, yaw))
        except Exception as e: print('ASSET MISSING', aid, e); o = None
        return o
    show('marble_bust_01', (-9.6, 3.9, 0), 0.55, yaw=-90, case=True, glass=(0.5, 0.5, 0.7))
    show('bronze_whale_statue', (0.6, 3.9, 0), 0.6, yaw=-90, plinth=(0.9, 0.6, 0.8))
    show('horse_statue_01', (0.6, -3.9, 0), 0.6, yaw=90, plinth=(0.9, 0.6, 0.8))
    show('antique_ceramic_vase_01', (4.2, 3.9, 0), 0.45, yaw=-90, case=True)
    show('brass_vase_01', (4.2, -3.9, 0), 0.35, yaw=90, case=True)
    show('bronze_ray_statue', (-9.6, -3.9, 0), 0.6, yaw=90, plinth=(0.8, 0.6, 0.9))
    show('lion_head', (-5.2, -5.3, 0), 0.45, yaw=90, plinth=(0.6, 0.5, 1.1))
    try:
        A.place(A.ph('vintage_grandfather_clock_01', size=2.1), C, (2.4, 5.55, 0), rot=(0, 0, -90))
        for x, y in ((-11.2, 5.3), (-11.2, -5.3), (6.0, -5.3), (11.3, 5.4)):
            A.place(A.ph('pachira_aquatica_01', size=1.9), C, (x, y, 0), rot=(0, 0, random.uniform(0, 360)))
    except Exception as e: print('ASSET MISSING', e)
    # posters in gold frames on the walls
    for k, (x, y, r) in enumerate(((-6.0, 5.94, 0), (-1.0, -5.94, 180), (2.0, -5.94, 180), (-1.0, 5.94, 0))):
        pz = 2.6
        pp = plane('Poster', (x, y, pz), (1.1, 1.5), M['poster_%d' % (k % 3)], C, rot=(90, 0, r))
        box('PosterFrame', (x, y + (0.012 if y < 0 else -0.012), pz), (1.24, 0.03, 1.64), M['trim'], C, bevel=0.01)
    # rope stanchions around the phone (centre piece)
    for a in range(0, 360, 60):
        c = vp['c'] + V((1.0 * math.cos(math.radians(a)), 1.0 * math.sin(math.radians(a)), 0))
        lathe('Stanchion', [(0.0, 0), (0.15, 0), (0.15, 0.03), (0.025, 0.05), (0.025, 0.92), (0.045, 0.95), (0.0, 0.98)], M['brass'], C, loc=c)
    for a in range(0, 360, 60):
        p0 = vp['c'] + V((1.0 * math.cos(math.radians(a)), 1.0 * math.sin(math.radians(a)), 0.9))
        p1 = vp['c'] + V((1.0 * math.cos(math.radians(a + 60)), 1.0 * math.sin(math.radians(a + 60)), 0.9))
        cu = bpy.data.curves.new('Rope', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
        mid = (p0 + p1) / 2 + V((0, 0, -0.18))
        for bp, pt in zip(sp.bezier_points, (p0, mid, p1)): bp.co = pt; bp.handle_left_type = bp.handle_right_type = 'AUTO'
        cu.bevel_depth = 0.018; ro = bpy.data.objects.new('Rope', cu); C.objects.link(ro); ro.data.materials.append(M['velvet'])
    # hanging banners with the logo (entrance end)
    for y in (-3.4, 3.4):
        bn = plane('BannerLogo', (-10.4, y, 3.7), (1.0, 3.0), M['banner_logo'], C, rot=(90, 0, 90))
        box('BannerRod', (-10.41, y, 5.24), (0.04, 1.14, 0.04), M['brass'], C)
        H.setdefault('banners', []).append(bn)
    # ---------------- the locked exhibit (frosted case, padlock, red label) + the empty case + day screen
    vl = vitrine('Lock', (8.6, 4.7, 0), C, plinth=(0.8, 0.8, 0.95), glass=(0.68, 0.68, 0.62), frosted=True, label='lab_lock', yaw=-90)
    H['lock_v'] = vl
    # padlock + hasp on the front pane
    fz = vl['glass_top'] - 0.31
    body = box('Padlock', vl['c'] + V((0, -0.37, 0.95 + 0.06)), (0.07, 0.03, 0.06), M['brass'], C, bevel=0.008)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.025, minor_radius=0.006, location=vl['c'] + V((0, -0.37, 0.95 + 0.1)), rotation=(math.radians(90), 0, 0))
    sh = bpy.context.active_object; sh.name = 'Shackle'; sh.data.materials.append(M['steel']); link_to(sh, C)
    H['padlock'] = [body, sh]
    ve = vitrine('Empty', (10.4, 4.7, 0), C, plinth=(0.8, 0.8, 0.95), glass=(0.68, 0.68, 0.62), label='lab_blank', yaw=-90)
    H['empty_v'] = ve
    # day screen on the wall between the cases
    ds = plane('DayScreen', (6.9, 5.95, 2.1), (1.2, 0.675), M['day_tuesday'], C, rot=(90, 0, 0))
    box('DayBezel', (6.9, 5.975, 2.1), (1.28, 0.03, 0.75), M['black'], C, bevel=0.01)
    H['dayscreen'] = ds
    # alarms (Poly Haven fire alarm) with red strobes
    H['alarms'] = []
    for (x, y, r) in ((5.0, -5.9, 0), (11.88, 1.4, 90), (-4.0, 5.9, 180), (9.4, 5.9, 180)):
        try: al = A.place(A.ph('fire_alarm', size=0.22), C, (x, y, 2.3), rot=(90, 0, r))
        except Exception as e: print('ASSET MISSING', e)
        ld = bpy.data.lights.new('Strobe', 'POINT'); ld.energy = 0.0; ld.color = (1.0, 0.05, 0.03); ld.shadow_soft_size = 0.2
        lo = bpy.data.objects.new('Strobe', ld); C.objects.link(lo); lo.location = (x * 0.98, y * 0.97, 2.5)
        H['alarms'].append(lo)
    # the tall display tower that collapses (near the far wall): glass shelves with vases on a steel frame
    tw = {}
    tc = V((10.2, -1.6, 0))
    frame = []
    for sx in (-1, 1):
        for sy in (-1, 1): frame.append(box('TowerPost', tc + V((sx * 0.3, sy * 0.25, 1.1)), (0.03, 0.03, 2.2), M['steel'], C))
    shelves = [box('TowerShelf', tc + V((0, 0, z)), (0.64, 0.54, 0.012), M['glass'], C) for z in (0.5, 1.0, 1.5, 2.0)]
    vases = []
    for k, z in enumerate((0.5, 1.0, 1.5, 2.0)):
        try: vases.append(A.place(A.ph(('antique_ceramic_vase_01', 'brass_vase_01')[k % 2], size=0.3), C, tc + V((0.0, 0.0, z + 0.006)), rot=(0, 0, k * 40)))
        except Exception as e: print('ASSET MISSING', e)
    side = [box('TowerGlass', tc + V((0, s * 0.27, 1.1)), (0.6, 0.008, 2.1), M['glass'], C) for s in (-1, 1)]
    H['tower'] = dict(c=tc, parts=frame + shelves + vases + side, glass=side + shelves)
    # ---------------- back lot outside the far wall
    CL = coll('BACKLOT')
    g = plane('LotGround', (26, 0, 0), (28, 40), pbr('LotConc', os.path.join(A.PH, 'concrete_pavement'), scale=8.0, bump=0.3, bright=1.15), CL)
    brick = pbr('Brick', os.path.join(A.PH, 'red_brick'), scale=4.0, bump=0.35, bright=1.1, coord='Object')
    # exterior face of the museum's far wall (with the door + window openings)
    for nm, yc, ys, zc, zs in (('Ext_1', 6.85, 14.3, 3.5, 7), ('Ext_2', -11.7, 14.6, 3.5, 7), ('Ext_3', -3.7, 1.4, 4.62, 4.76),
                               ('Ext_4', -1.1, 1.6, 4.7, 4.6), ('Ext_5', -1.1, 1.6, 0.5, 1.0), ('Ext_6', -2.45, 1.1, 3.5, 7)):
        o = plane(nm, (12.12, yc, zc), (ys, zs), brick, CL, rot=(90, 0, -90))
    box('Parapet', (12.2, -2, 7.05), (0.4, 40, 0.15), mat_basic('Coping', '#D8D2C6', rough=0.6), CL)
    # other buildings around the lot
    for nm, c, s, r, col in (('Lot_N', (24, 16, 5), (28, 10), (90, 0, 180), '#E6B26A'), ('Lot_S', (24, -16, 5), (28, 10), (90, 0, 0), '#7FB7C9'),
                             ('Lot_E', (36, 0, 4), (32, 8), (90, 0, 90), '#D9826B')):
        plane(nm, c, s, pbr('Fac_' + nm, os.path.join(A.PH, 'painted_concrete'), scale=4.0, tint=col, tint_fac=1.0, bump=0.3, bright=1.3), CL, rot=r)
    # burn barrel (Poly Haven barrel stove), crates, bags, aircon, utility box, plants, bins
    H['barrel_c'] = V((13.9, -2.0, 0))
    try:
        H['barrel'] = A.place(A.ph('barrel_stove', size=0.95, axis='z'), CL, H['barrel_c'], rot=(0, 0, 30))
    except Exception as e: print('ASSET MISSING', e)
    for aid, c, s, r in (('wooden_crate_01', (13.2, 2.6, 0), 0.7, 10), ('wooden_crate_01', (13.3, 3.4, 0), 0.6, -15), ('trashbag', (13.0, -6.2, 0), 0.7, 0),
                         ('trashbag', (13.5, -6.8, 0), 0.6, 40), ('exterior_aircon_unit', (12.5, 1.2, 2.8), 0.9, -90), ('utility_box_01', (12.4, -6.0, 1.2), 0.7, -90),
                         ('metal_trash_can', (13.1, 5.0, 0), 0.9, 0), ('potted_plant_02', (15.6, -4.6, 0), 1.0, 0), ('potted_plant_04', (15.8, 1.6, 0), 1.1, 0),
                         ('pachira_aquatica_01', (16.6, -6.4, 0), 2.6, 30), ('cardboard_box_01', (13.6, 4.2, 0), 0.5, 20), ('WetFloorSign_01', (13.4, -4.9, 0), 0.6, 60),
                         ('korean_fire_extinguisher_01', (12.35, -2.6, 0), 0.55, 0), ('modular_street_seating', (19.0, -2.0, 0), 2.0, 90)):
        try: A.place(A.ph(aid, size=s), CL, c, rot=(0, 0, r))
        except Exception as e: print('ASSET MISSING', aid, e)
    sun = bpy.data.lights.new('Sun', 'SUN'); sun.energy = 4.5; sun.angle = math.radians(2.5); sun.color = srgb('#FFF1DC')
    so = bpy.data.objects.new('Sun', sun); CL.objects.link(so); so.rotation_euler = (math.radians(48), math.radians(12), math.radians(-60))
    H['sun'] = so; H['C'] = C; H['CL'] = CL
    return H
