"""WTF-016 sets: (A) the vacation-rental living room at the origin, (B) the beach at BX (+ the photo figures).
Poly Haven CC0 furniture/textures + Sketchfab CC-BY (drone, phone, umbrellas, palms, beach house). Restyled to STYLE_ANIMATED."""
import bpy, math, os, random
from mathutils import Vector, Matrix, Euler
from slib import *
V = Vector

def append_ph(AS, aid, coll_, name, loc, rot_z=0.0, scale=1.0):
    """append all objects of a Poly Haven model blend under one empty"""
    import glob
    f = sorted(glob.glob(os.path.join(AS, 'ph', aid, '*.blend')))[0]
    with bpy.data.libraries.load(f, link=False) as (s, d): d.objects = [n for n in s.objects]
    root = bpy.data.objects.new(name, None); coll_.objects.link(root)
    for o in d.objects:
        if o is None: continue
        coll_.objects.link(o)
        if o.parent is None: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, math.radians(rot_z)); root.scale = (scale,) * 3
    return root, [o for o in d.objects if o and o.type == 'MESH']

def tint_meshes(ms, sat=1.15, rough_min=0.35, bump=0.35):
    for o in ms:
        for sl in o.material_slots:
            m = sl.material
            if not m or not m.use_nodes or m.get('_tinted'): continue
            m['_tinted'] = 1
            for n in m.node_tree.nodes:
                if n.type == 'NORMAL_MAP': n.inputs['Strength'].default_value = min(n.inputs['Strength'].default_value, bump)
                if n.type == 'BSDF_PRINCIPLED':
                    r = n.inputs['Roughness']
                    if not r.is_linked: r.default_value = max(r.default_value, rough_min)

def recolor(ms, hexc, fac=1.0, rough=None):
    """replace the base colour of every material on these meshes (keeps the texture as a value pattern when fac<1)"""
    for o in ms:
        for sl in o.material_slots:
            m = sl.material
            if not m: continue
            m = m.copy(); sl.material = m
            P = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if not P: continue
            L = m.node_tree.links; N = m.node_tree.nodes
            lk = [l for l in L if l.to_socket == P.inputs['Base Color']]
            if lk and fac < 1.0:
                mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
                bw = N.new('ShaderNodeRGBToBW'); L.new(lk[0].from_socket, bw.inputs[0])
                g = N.new('ShaderNodeMath'); g.operation = 'MULTIPLY_ADD'; g.inputs[1].default_value = 1 - fac; g.inputs[2].default_value = fac
                L.new(bw.outputs[0], g.inputs[0])
                cr = N.new('ShaderNodeCombineColor'); [L.new(g.outputs[0], cr.inputs[i]) for i in range(3)]
                L.new(cr.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*srgb(hexc), 1); L.new(mx.outputs[2], P.inputs['Base Color'])
            else:
                for l in lk: L.remove(l)
                P.inputs['Base Color'].default_value = (*srgb(hexc), 1)
            if rough is not None:
                for l in [l for l in L if l.to_socket == P.inputs['Roughness']]: L.remove(l)
                P.inputs['Roughness'].default_value = rough

def box(name, size, loc, mat, coll_, bev=0.01):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(scale=True); link_to(o, coll_)
    o.data.materials.append(mat)
    if bev: bevel_all(o, bev, 3)
    return o

def plane(name, size, loc, rot, mat, coll_):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(scale=True); link_to(o, coll_)
    o.data.materials.append(mat); return o

def img_mat(name, path, rough=0.6, emit=0.0, alpha=False, sat=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True); t.extension = 'CLIP' if alpha else 'EXTEND'
    col = t.outputs['Color']
    if sat != 1.0:
        hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = sat; L.new(col, hs.inputs['Color']); col = hs.outputs['Color']
    L.new(col, P.inputs['Base Color']); P.inputs['Roughness'].default_value = rough
    if emit:
        L.new(col, P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = emit
    if alpha:
        L.new(t.outputs['Alpha'], P.inputs['Alpha'])
    m['img'] = t.name
    return m

# ======================================================================= ROOM (set A)
# Room interior x -3.0..2.6, y -1.5..3.0, h 2.7. Canvas wall y=3.0 (canvas centre x=0, z=1.55). Door in the left wall x=-3.0, y 0.4..1.4.
ROOM = dict(x0=-3.0, x1=2.6, y0=-1.6, y1=3.0, h=2.75, door_y=(0.45, 1.45), door_h=2.15)
CANVAS = dict(c=V((0.0, 2.985, 1.52)), w=1.70, h=1.06)
MAT_POS = V((-2.45, 0.95, 0.0))

def build_room(AS, C, logo_path):
    R = ROOM
    wall = pbr('Wall', os.path.join(AS, 'ph', 'painted_plaster_wall'), scale=1.2, tint='#bfe9e6', tint_fac=1.0, bump=0.25, coord='Object', bright=1.25)
    wall_w = pbr('WallWarm', os.path.join(AS, 'ph', 'painted_plaster_wall'), scale=1.2, tint='#f4efe6', tint_fac=1.0, bump=0.25, coord='Object', bright=1.25)
    floor = pbr('Floor', os.path.join(AS, 'ph', 'laminate_floor_02'), scale=0.55, tint='#f1dcc0', tint_fac=0.45, bump=0.3, bright=1.1)
    trim = mat_basic('Trim', '#fbfbf7', rough=0.35)
    W, D, H = R['x1'] - R['x0'], R['y1'] - R['y0'], R['h']
    cx, cy = (R['x0'] + R['x1']) / 2, (R['y0'] + R['y1']) / 2
    fl = box('Floor', (W + 0.4, D + 0.4, 0.04), (cx, cy, -0.02), floor, C, 0)
    box('Ceiling', (W + 0.4, D + 0.4, 0.04), (cx, cy, H + 0.02), trim, C, 0)
    box('Wall_Back', (W + 0.4, 0.1, H), (cx, R['y1'] + 0.05, H / 2), wall, C, 0)
    box('Wall_Right', (0.1, D + 0.4, H), (R['x1'] + 0.05, cy, H / 2), wall_w, C, 0)
    box('Wall_Front', (W + 0.4, 0.1, H), (cx, R['y0'] - 0.05, H / 2), wall_w, C, 0)
    # left wall with the door opening
    dy0, dy1 = R['door_y']; dh = R['door_h']
    box('WallL_a', (0.1, dy0 - R['y0'] + 0.2, H), (R['x0'] - 0.05, (R['y0'] - 0.2 + dy0) / 2, H / 2), wall_w, C, 0)
    box('WallL_b', (0.1, R['y1'] + 0.2 - dy1, H), (R['x0'] - 0.05, (dy1 + R['y1'] + 0.2) / 2, H / 2), wall_w, C, 0)
    box('WallL_top', (0.1, dy1 - dy0, H - dh), (R['x0'] - 0.05, (dy0 + dy1) / 2, dh + (H - dh) / 2), wall_w, C, 0)
    # door frame (casing) + open door leaf (swung inward against the wall, toward -y)
    for nm, sz, lc in (('Case_a', (0.14, 0.08, dh + 0.06), (R['x0'] + 0.02, dy0 - 0.04, dh / 2)),
                       ('Case_b', (0.14, 0.08, dh + 0.06), (R['x0'] + 0.02, dy1 + 0.04, dh / 2)),
                       ('Case_t', (0.14, dy1 - dy0 + 0.16, 0.08), (R['x0'] + 0.02, (dy0 + dy1) / 2, dh + 0.04))):
        box(nm, sz, lc, trim, C, 0.006)
    doorm = mat_basic('Door', '#2f8fa0', rough=0.4)
    dr = box('DoorLeaf', (0.92, 0.045, dh - 0.02), (R['x0'] - 0.50, dy1 + 0.06, dh / 2), doorm, C, 0.008)   # swung open outward
    # skirting
    sk = mat_basic('Skirt', '#ffffff', rough=0.4)
    box('Skirt_B', (W, 0.02, 0.1), (cx, R['y1'] - 0.01, 0.05), sk, C, 0.003)
    box('Skirt_R', (0.02, D, 0.1), (R['x1'] - 0.01, cy, 0.05), sk, C, 0.003)
    # outside: porch deck, sand, palms (visible through the door); the sky is the world gradient
    deck = mat_basic('Deck', '#d9b98c', rough=0.55)
    box('Porch', (2.2, 4.0, 0.06), (R['x0'] - 1.15, (dy0 + dy1) / 2, -0.03), deck, C, 0.005)
    sand = pbr('SandOut', os.path.join(AS, 'ph', 'coast_sand_01'), scale=4, tint='#f6dfae', tint_fac=0.6, bump=0.3, coord='Object', bright=1.2)
    box('SandOut', (30, 30, 0.04), (R['x0'] - 16.0, 1.0, -0.08), sand, C, 0)
    for i, (x, y, s, rz) in enumerate(((-5.2, -0.6, 4.2, 20), (-6.8, 2.6, 5.0, 110), (-9.0, 0.4, 5.6, 200), (-4.6, 3.6, 3.4, 300))):
        r, ms = import_glb(os.path.join(AS, 'glb', 'palm.glb'), C, f'PalmOut{i}', target_size=s, axis='z')
        r.location = (x, y, -0.06); r.rotation_euler = (0, 0, math.radians(rz)); tint_meshes(ms)
    # ---- doormat (coir) with the DA KRAS FILMS logo printed on it (natural surface)
    coir = pbr('Coir', os.path.join(AS, 'ph', 'coast_sand_01'), scale=6, tint='#e2b578', tint_fac=1.0, bump=0.5, coord='Object', bright=1.35)
    mat = box('Doormat', (0.62, 0.95, 0.022), (MAT_POS.x, MAT_POS.y, 0.011), coir, C, 0.008)
    # (v203: no logo on the doormat - client rule: no logos in the scene)
    # ---- furniture
    so, ms = append_ph(AS, 'sofa_02', C, 'Sofa', (1.95, 0.70, 0), rot_z=90); tint_meshes(ms); recolor(ms, '#3fb7b0', fac=0.8)
    pi, ms2 = append_ph(AS, 'throw_pillows_01', C, 'Pillows', (2.05, 0.30, 0.47), rot_z=-90 + 15, scale=0.8); recolor(ms2, '#ffcf5a', fac=0.7)
    ct, ms = append_ph(AS, 'modern_coffee_table_01', C, 'CoffeeTable', (1.10, 0.70, 0), rot_z=90); tint_meshes(ms)
    st, ms = append_ph(AS, 'side_table_01', C, 'SideTable', (0.0, 2.72, 0), rot_z=0, scale=1.0); tint_meshes(ms)
    vs, ms = append_ph(AS, 'ceramic_vase_01', C, 'Vase', (0.18, 2.74, 0.55), scale=0.8); recolor(ms, '#f08a5d', fac=0.6)
    bk, ms = append_ph(AS, 'decorative_book_set_01', C, 'Books', (-0.15, 2.76, 0.55), rot_z=90, scale=0.8); tint_meshes(ms)
    p1, ms = append_ph(AS, 'potted_plant_01', C, 'Plant1', (2.20, 2.55, 0), scale=1.05); tint_meshes(ms)
    p2, ms = append_ph(AS, 'potted_plant_02', C, 'Plant2', (1.80, -1.05, 0), scale=1.2); tint_meshes(ms)
    p3, ms = append_ph(AS, 'potted_plant_01', C, 'Plant3', (-2.55, 2.55, 0), rot_z=140, scale=0.95); tint_meshes(ms)
    # (v203: ceiling lamp removed - it intruded on the daughters' shots)
    # (v203: the floor suitcase was a lens blocker in the arrival shot - the family brings their own trolleys)
    # window in the right wall (bright aqua sky + palm beyond): a frame and an opening look (sky emission panel)
    sky_panel = mat_basic('WinSky', '#9fe6f0', rough=1.0, emit=2.2, emit_col='#9fe6f0')
    plane('WinSky', (1.3, 1.1), (R['x1'] - 0.002, 1.0 + 1.0, 1.55), (math.radians(90), 0, math.radians(-90)), sky_panel, C)
    for nm, sz, lc in (('Win_t', (0.06, 1.42, 0.07), (R['x1'] - 0.03, 2.0, 2.13)), ('Win_b', (0.12, 1.42, 0.07), (R['x1'] - 0.05, 2.0, 0.97)),
                       ('Win_l', (0.06, 0.07, 1.2), (R['x1'] - 0.03, 1.32, 1.55)), ('Win_r', (0.06, 0.07, 1.2), (R['x1'] - 0.03, 2.68, 1.55)),
                       ('Win_m', (0.05, 0.04, 1.14), (R['x1'] - 0.03, 2.0, 1.55))):
        box(nm, sz, lc, trim, C, 0.004)
    return fl

def build_canvas(C, photo_path):
    """the big aerial beach print: wrapped canvas (photo texture with a fine weave bump) in a thin natural-wood floater frame"""
    c, w, h = CANVAS['c'], CANVAS['w'], CANVAS['h']
    m = img_mat('CanvasPrint', photo_path, rough=0.55, sat=1.05)
    N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    # canvas weave: a fine wave texture as bump (reads only in the macro pushes)
    tc = N.new('ShaderNodeTexCoord'); wv = N.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 900; wv.wave_type = 'BANDS'
    wv2 = N.new('ShaderNodeTexWave'); wv2.inputs['Scale'].default_value = 900; wv2.bands_direction = 'Y'
    L.new(tc.outputs['UV'], wv.inputs['Vector']); L.new(tc.outputs['UV'], wv2.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'ADD'; L.new(wv.outputs['Fac'], ad.inputs[0]); L.new(wv2.outputs['Fac'], ad.inputs[1])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.08; bp.inputs['Distance'].default_value = 0.0004
    L.new(ad.outputs[0], bp.inputs['Height']); L.new(bp.outputs['Normal'], P.inputs['Normal'])
    P.inputs['Emission Strength'].default_value = 0.0
    cv = box('Canvas', (w, 0.035, h), c, mat_basic('CanvasEdge', '#f4f1ea', rough=0.7), C, 0.003)
    face = plane('CanvasFace', (w, h), c + V((0, -0.0185, 0)), (math.radians(90), 0, 0), m, C)
    # UV: plane default UVs map 0..1 across -> fine. Floater frame (natural oak), 2 cm gap
    oak = mat_basic('Oak', '#c89b68', rough=0.45)
    t, g = 0.035, 0.02
    for nm, sz, dx, dz in (('Fr_t', (w + 2 * g + 2 * t, 0.055, t), 0, h / 2 + g + t / 2), ('Fr_b', (w + 2 * g + 2 * t, 0.055, t), 0, -(h / 2 + g + t / 2)),
                           ('Fr_l', (t, 0.055, h + 2 * g), -(w / 2 + g + t / 2), 0), ('Fr_r', (t, 0.055, h + 2 * g), w / 2 + g + t / 2, 0)):
        box(nm, sz, c + V((dx, -0.005, dz)), oak, C, 0.005)
    box('Fr_back', (w + 2 * g, 0.01, h + 2 * g), c + V((0, 0.013, 0)), mat_basic('FrBack', '#2b2b2b', rough=0.8), C, 0)
    return face

def canvas_point(u, v):
    """world point on the canvas face for photo UV (u right, v up, 0..1)"""
    c, w, h = CANVAS['c'], CANVAS['w'], CANVAS['h']
    return c + V(((u - 0.5) * w, -0.02, (v - 0.5) * h))

# ======================================================================= BEACH (set B)
BX = V((300.0, 0.0, 0.0))
SHORE_Y = 4.5          # sand for y > SHORE_Y (relative), water for y < SHORE_Y
FAM = V((0.0, 0.0, 0.0))   # family centre in the water (relative to BX)

def water_mat():
    m = bpy.data.materials.new('Sea'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
    # depth by distance from the shore: shallow (near y=SHORE) -> deep
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = SHORE_Y; mr.inputs['From Max'].default_value = SHORE_Y - 13
    L.new(sep.outputs['Y'], mr.inputs['Value'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.22; nz.inputs['Detail'].default_value = 5
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.30; L.new(nz.outputs['Fac'], ad.inputs[0]); L.new(mr.outputs[0], ad.inputs[2])
    cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements
    e[0].position = 0.0; e[0].color = (*srgb('#62f2df'), 1); e[1].position = 1.0; e[1].color = (*srgb('#0072ad'), 1)
    e2 = e.new(0.30); e2.color = (*srgb('#00c2d1'), 1)
    L.new(ad.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], P.inputs['Base Color'])
    P.inputs['Roughness'].default_value = 0.08; P.inputs['Specular IOR Level'].default_value = 0.35
    P.inputs['Coat Weight'].default_value = 0.3
    # waves: animated noise bump (W follows the frame via a driver-free 4D noise keyed later)
    wn = N.new('ShaderNodeTexNoise'); wn.noise_dimensions = '4D'; wn.inputs['Scale'].default_value = 2.2; wn.inputs['Detail'].default_value = 4
    wn.name = 'WaveNoise'; L.new(tc.outputs['Object'], wn.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.22; L.new(wn.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], P.inputs['Normal'])
    # shoreline foam band (white) near y = SHORE_Y
    fm = N.new('ShaderNodeMapRange'); fm.inputs['From Min'].default_value = SHORE_Y - 1.6; fm.inputs['From Max'].default_value = SHORE_Y + 0.2
    fn = N.new('ShaderNodeTexNoise'); fn.inputs['Scale'].default_value = 3.0; fn.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], fn.inputs['Vector'])
    ad2 = N.new('ShaderNodeMath'); ad2.operation = 'MULTIPLY_ADD'; ad2.inputs[1].default_value = 0.9; L.new(fn.outputs['Fac'], ad2.inputs[0])
    L.new(sep.outputs['Y'], ad2.inputs[2])
    L.new(ad2.outputs[0], fm.inputs['Value'])
    gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.62; L.new(fm.outputs[0], gt.inputs[0])
    lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.80; L.new(fm.outputs[0], lt.inputs[0])
    fb = N.new('ShaderNodeMath'); fb.operation = 'MULTIPLY'; L.new(gt.outputs[0], fb.inputs[0]); L.new(lt.outputs[0], fb.inputs[1])
    # wave lines parallel to the shore (lighter streaks)
    wl = N.new('ShaderNodeTexWave'); wl.bands_direction = 'Y'; wl.inputs['Scale'].default_value = 0.13; wl.inputs['Distortion'].default_value = 6
    wl.inputs['Detail'].default_value = 3; L.new(tc.outputs['Object'], wl.inputs['Vector'])
    wr = N.new('ShaderNodeMapRange'); wr.inputs['From Min'].default_value = 0.82; wr.inputs['From Max'].default_value = 1.0; wr.inputs['To Max'].default_value = 0.16
    L.new(wl.outputs['Fac'], wr.inputs[0])
    mw = N.new('ShaderNodeMix'); mw.data_type = 'RGBA'; L.new(wr.outputs[0], mw.inputs['Factor']); L.new(cr.outputs[0], mw.inputs[6])
    mw.inputs[7].default_value = (*srgb('#c8fff6'), 1)
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(fb.outputs[0], mx.inputs['Factor'])
    L.new(mw.outputs[2], mx.inputs[6]); mx.inputs[7].default_value = (*srgb('#ffffff'), 1); L.new(mx.outputs[2], P.inputs['Base Color'])
    return m

def foam_ring_mat():
    m = bpy.data.materials.new('FoamRing'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    P.inputs['Base Color'].default_value = (1, 1, 1, 1); P.inputs['Roughness'].default_value = 0.6
    tc = N.new('ShaderNodeTexCoord'); g = N.new('ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0, 1.0, 1.0)
    L.new(tc.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs[0], g.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    # ring: alpha = band of the spherical gradient (0 at the rim) broken by noise
    cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements
    e[0].position = 0.0; e[0].color = (0, 0, 0, 1); e[1].position = 0.30; e[1].color = (1, 1, 1, 1); e3 = e.new(0.55); e3.color = (0, 0, 0, 1)
    L.new(g.outputs['Fac'], cr.inputs[0])
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(cr.outputs[0], mu.inputs[0])
    gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0.42; L.new(nz.outputs['Fac'], gt.inputs[0]); L.new(gt.outputs[0], mu.inputs[1])
    L.new(mu.outputs[0], P.inputs['Alpha'])
    return m

def sand_mat(name, hexc):
    """clean stylised sand: flat warm colour, soft value noise, fine grain bump (no debris)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord')
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.4; nz.inputs['Detail'].default_value = 4; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements
    e[0].position = 0.3; e[0].color = (*srgb('#f0c98a'), 1); e[1].position = 0.7; e[1].color = (*srgb(hexc), 1)
    L.new(nz.outputs['Fac'], cr.inputs[0]); L.new(cr.outputs[0], P.inputs['Base Color']); P.inputs['Roughness'].default_value = 0.85
    gr = N.new('ShaderNodeTexNoise'); gr.inputs['Scale'].default_value = 300; L.new(tc.outputs['Object'], gr.inputs['Vector'])
    rp = N.new('ShaderNodeTexWave'); rp.inputs['Scale'].default_value = 0.5; rp.inputs['Distortion'].default_value = 4; L.new(tc.outputs['Object'], rp.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.4; L.new(rp.outputs['Fac'], ad.inputs[0]); L.new(gr.outputs['Fac'], ad.inputs[2])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; L.new(ad.outputs[0], bp.inputs['Height']); L.new(bp.outputs['Normal'], P.inputs['Normal'])
    return m

def build_beach(AS, C):
    """sand + sea + houses + umbrellas + palms; returns dict of anchors. Family figures are added by build.py."""
    o = BX
    sand = sand_mat('Sand', '#fbdca4')
    # sand: a gently sloping plane from the shore up the beach (z 0 at the waterline -> +0.8 at y=+40)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=60, size=1, location=o)
    sd = bpy.context.object; sd.name = 'BeachSand'; sd.scale = (160, 110, 1); bpy.ops.object.transform_apply(scale=True); link_to(sd, C)
    for v in sd.data.vertices:
        y = v.co.y
        v.co.y += 55 + SHORE_Y - 4.0       # spans y SHORE-4 .. SHORE+106
        yy = v.co.y - SHORE_Y
        v.co.z = -0.35 + 0.35 * min(1, max(0, (yy + 4) / 4)) + 0.012 * max(0, yy) + 0.06 * math.sin(v.co.x * 0.3) * min(1, max(0, yy / 10))
    sd.data.materials.append(sand); bpy.ops.object.shade_smooth()
    sea_m = water_mat()
    sea = plane('Sea', (400, 300), o + V((0, SHORE_Y + 1.0 - 150, 0.0)), (0, 0, 0), sea_m, C)
    # wet sand darkening strip is implied by the foam band; houses along the back of the beach
    houses = []
    for i, (x, rz, tint) in enumerate(()):        # beach-house model removed (read as an odd structure)
        r, ms = import_glb(os.path.join(AS, 'glb', 'house.glb'), C, f'House{i}', target_size=15.0, axis='max')
        r.location = o + V((x, SHORE_Y + 24, 0.0 + 0.012 * 24)); r.rotation_euler = (0, 0, math.radians(rz)); tint_meshes(ms)
        houses.append(r)
    # umbrellas + palms on the sand (bright colours, no text)
    rr = random.Random(4)
    for i in range(9):
        x = -24 + i * 6.0 + rr.uniform(-1.5, 1.5); y = SHORE_Y + 3.5 + rr.uniform(0, 5)
        r, ms = import_glb(os.path.join(AS, 'glb', 'umbrella.glb'), C, f'Umb{i}', target_size=2.4, axis='z')
        if i % 2 == 0: recolor(ms, ['#ff7a59', '#2fb8e8', '#ffd23f'][i % 3], fac=0.55)
        r.location = o + V((x, y, 0.012 * (y - SHORE_Y) - 0.02)); r.rotation_euler = (0, 0, rr.uniform(0, 6.28)); tint_meshes(ms)
    for i in range(10):
        x = -34 + i * 9 + rr.uniform(-3, 3); y = SHORE_Y + 22 + rr.uniform(0, 4)
        r, ms = import_glb(os.path.join(AS, 'glb', 'palm.glb'), C, f'PalmB{i}', target_size=rr.uniform(6, 9), axis='z')
        r.location = o + V((x, y, 0.012 * (y - SHORE_Y) - 0.05)); r.rotation_euler = (0, 0, rr.uniform(0, 6.28)); tint_meshes(ms)
    # beach towels (flat coloured, slight bevel) under the umbrellas
    cols = ['#ff5e7a', '#ffd23f', '#3ec1ff', '#7be07b', '#ff9f43']
    for i in range(9):
        x = -22 + i * 6.5 + rr.uniform(-1, 1); y = SHORE_Y + 2.8 + rr.uniform(0, 4.5)
        t = box(f'Towel{i}', (0.9, 1.8, 0.015), o + V((x, y, 0.012 * (y - SHORE_Y) + 0.0)), mat_basic(f'Towel{i}', cols[i % 5], rough=0.8), C, 0.004)
        t.rotation_euler = (0, 0, rr.uniform(-0.4, 0.4))
    # extra dressing west of the photo frame (separate random stream, so the photographed area stays identical)
    r2 = random.Random(77)
    for i in range(7):
        x = -62 + i * 6.0 + r2.uniform(-1.5, 1.5); y = SHORE_Y + 3.0 + r2.uniform(0, 6)
        r, ms = import_glb(os.path.join(AS, 'glb', 'umbrella.glb'), C, f'UmbW{i}', target_size=2.4, axis='z')
        if i % 2 == 0: recolor(ms, ['#ff7a59', '#2fb8e8', '#ffd23f'][i % 3], fac=0.55)
        r.location = o + V((x, y, 0.012 * (y - SHORE_Y) - 0.02)); r.rotation_euler = (0, 0, r2.uniform(0, 6.28)); tint_meshes(ms)
        t = box(f'TowelW{i}', (0.9, 1.8, 0.015), o + V((x + 1.6, y - 1.0, 0.012 * (y - 1.0 - SHORE_Y))), mat_basic(f'TowelW{i}', cols[(i + 2) % 5], rough=0.8), C, 0.004)
        t.rotation_euler = (0, 0, r2.uniform(-0.4, 0.4))
    for i in range(6):
        x = -66 + i * 7.0 + r2.uniform(-2, 2); y = SHORE_Y + 12 + r2.uniform(0, 6)
        r, ms = import_glb(os.path.join(AS, 'glb', 'palm.glb'), C, f'PalmW{i}', target_size=r2.uniform(6, 9), axis='z')
        r.location = o + V((x, y, 0.012 * (y - SHORE_Y) - 0.05)); r.rotation_euler = (0, 0, r2.uniform(0, 6.28)); tint_meshes(ms)
    return dict(sand=sd, sea=sea, sea_mat=sea_m, houses=houses)

def key_waves(sea_mat, f0, f1):
    wn = sea_mat.node_tree.nodes['WaveNoise']; s = wn.inputs['W']
    s.default_value = 0.0; s.keyframe_insert('default_value', frame=f0)
    s.default_value = (f1 - f0) / 60 * 0.35; s.keyframe_insert('default_value', frame=f1)
    fc = sea_mat.node_tree.animation_data.action
    for c in iter_fcurves(fc):
        for k in c.keyframe_points: k.interpolation = 'LINEAR'


# ======================================================================= v203: the owner's room (OLDER answers the call) and the house exterior
def build_office(AS, C, o):
    """a small warm study at origin o: two walls, floor, bookshelf (Poly Haven CC0 if present, else boxes of books), plant, lamp, window"""
    o = V(o)
    wall = pbr('OfficeWall', os.path.join(AS, 'ph', 'painted_plaster_wall'), scale=1.2, tint='#f3dcb8', tint_fac=1.0, bump=0.25, coord='Object', bright=1.2)
    floor = pbr('OfficeFloor', os.path.join(AS, 'ph', 'laminate_floor_02'), scale=0.55, tint='#d9b48a', tint_fac=0.5, bump=0.3, bright=1.0)
    box('OffFloor', (6, 6, 0.04), o + V((0, 0, -0.02)), floor, C, 0)
    box('OffWallB', (6, 0.1, 2.8), o + V((0, 1.6, 1.4)), wall, C, 0)
    box('OffWallL', (0.1, 6, 2.8), o + V((-1.8, 0, 1.4)), wall, C, 0)
    box('OffCeil', (6, 6, 0.04), o + V((0, 0, 2.82)), mat_basic('OffCeil', '#fbf7f0'), C, 0)
    sp, ms = append_ph(AS, 'potted_plant_02', C, 'OffPlant', o + V((-1.35, 1.15, 0)), scale=1.4); tint_meshes(ms)
    st, ms = append_ph(AS, 'side_table_01', C, 'OffTable', o + V((0.9, 1.25, 0))); tint_meshes(ms)
    vs, ms = append_ph(AS, 'ceramic_vase_01', C, 'OffVase', o + V((0.95, 1.27, 0.55)), scale=0.9); recolor(ms, '#3fb7b0', fac=0.6)
    bk, ms = append_ph(AS, 'decorative_book_set_01', C, 'OffBooks', o + V((0.72, 1.30, 0.55)), rot_z=90, scale=0.8); tint_meshes(ms)
    # a small framed beach print on his wall too (he decorates rentals with them)
    m = mat_basic('OffPrint', '#3cc6c8', rough=0.5)
    box('OffFrame', (0.62, 0.03, 0.42), o + V((-0.2, 1.53, 1.62)), mat_basic('OffOak', '#c89b68', rough=0.45), C, 0.006)
    win = mat_basic('OffWin', '#bdeef5', rough=1.0, emit=2.0, emit_col='#bdeef5')
    plane('OffWinSky', (1.0, 1.2), o + V((-1.745, 0.3, 1.55)), (math.radians(90), 0, math.radians(90)), win, C)
    for nm, sz, lc in (('OffWin_t', (0.06, 1.12, 0.07), (-1.75, 0.3, 2.18)), ('OffWin_b', (0.1, 1.12, 0.07), (-1.75, 0.3, 0.93)),
                       ('OffWin_l', (0.06, 0.07, 1.3), (-1.75, -0.24, 1.55)), ('OffWin_r', (0.06, 0.07, 1.3), (-1.75, 0.84, 1.55))):
        box(nm, sz, o + V(lc), mat_basic('OffTrim', '#ffffff', rough=0.35), C, 0.004)

def build_house(AS, C, o):
    """the rental's exterior (Sketchfab CC-BY 'Modern House Low Poly', restyled): white modern beach house on sand with palms"""
    o = V(o)
    r, ms = import_glb(os.path.join(AS, 'glb', 'house2.glb'), C, 'HouseExt', target_size=16.0, axis='max')
    r.location = o; tint_meshes(ms)
    sand = sand_mat('HouseSand', '#fbdca4')
    box('HouseGround', (80, 80, 0.04), o + V((0, 0, -0.03)), sand, C, 0)
    rr = random.Random(5)
    for i, (x, y) in enumerate(((-11, -4), (12, -3), (-12, 6), (12, 7), (-15, -9), (15, -8))):
        p, pm = import_glb(os.path.join(AS, 'glb', 'palm.glb'), C, f'HousePalm{i}', target_size=rr.uniform(6.5, 9.0), axis='z')
        p.location = o + V((x, y, 0)); p.rotation_euler = (0, 0, rr.uniform(0, 6.28)); tint_meshes(pm)
    return r
