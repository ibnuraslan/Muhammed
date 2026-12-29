"""WTF-010 v201 stage 1: the lab set + story props. blender -b --factory-startup --python set.py -- ASSETS_DIR OUT.blend
Bench (Poly Haven metal_office_desk) centred at the origin, top z=0.788, long axis X. MAIN stands behind it (y>0) facing -Y;
the camera works from the front (y<0). Back wall y=1.55 (aqua tiles), shelves, clock, day pad, tank, petri dish, microscope,
stimulator box with logo, mug with logo, DC motor, tweezers, two robots, muscle strips (shape keys)."""
import bpy, bmesh, math, os, sys, glob
from mathutils import Vector as V, Matrix, Euler
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from lib import *

A = sys.argv[sys.argv.index('--') + 1:]
ASSETS, OUT = A[0], A[1]
HERE = os.path.dirname(os.path.abspath(__file__))
BRAND = os.path.join(HERE, '..', '..', 'assets', 'brand')
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene
C_SET = coll('SET'); C_PROP = coll('PROPS'); C_STORY = coll('STORY')
TOP = 0.788

def ph(name, loc=(0, 0, 0), rot=0.0, scale=1.0, c=None, keep=None):
    bl = glob.glob(os.path.join(ASSETS, name, '*.blend'))[0]
    with bpy.data.libraries.load(bl) as (s, t): t.objects = list(s.objects)
    root = bpy.data.objects.new(name, None); (c or C_PROP).objects.link(root)
    for o in t.objects:
        if o is None: continue
        if o.type not in ('MESH',) or (keep and not keep(o.name)):
            bpy.data.objects.remove(o); continue
        (c or C_PROP).objects.link(o)
        if o.parent is None: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, math.radians(rot)); root.scale = (scale,) * 3
    return root

# ---------------- room
def plane(name, size, loc, rot, mat, c=C_SET):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = (size[0], size[1], 1); link_to(o, c); o.data.materials.append(mat); return o

def tile_mat(name, base, grout, scale):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = scale
    br.inputs['Mortar Size'].default_value = 0.012; br.inputs['Color1'].default_value = (*srgb(base), 1)
    br.inputs['Color2'].default_value = (*[c * 0.93 for c in srgb(base)], 1); br.inputs['Mortar'].default_value = (*srgb(grout), 1)
    br.offset = 0.0; br.squash = 1.0; br.inputs['Brick Width'].default_value = 0.5; br.inputs['Row Height'].default_value = 0.5
    L.new(tc.outputs['Object'], br.inputs['Vector']); L.new(br.outputs['Color'], P.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; bp.invert = True
    L.new(br.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], P.inputs['Normal'])
    P.inputs['Roughness'].default_value = 0.28; P.inputs['Coat Weight'].default_value = 0.2
    return m

M_WALL = tile_mat('WallTile', '#5FC9CF', '#E8F4F4', 6.0)
M_WALL2 = tile_mat('WallTile2', '#7FD3D8', '#EEF7F7', 6.0)
M_FLOOR = mat_basic('Floor', '#D9E2E4', rough=0.35, coat=0.25)
M_CEIL = mat_basic('Ceiling', '#F2F6F7', rough=0.8)
plane('Floor', (12, 12), (0, 0, 0), (0, 0, 0), M_FLOOR)
plane('BackWall', (12, 4), (0, 1.55, 2.0), (math.radians(90), 0, 0), M_WALL)
plane('SideWallL', (12, 4), (-2.6, 0, 2.0), (math.radians(90), 0, math.radians(90)), M_WALL2)
plane('SideWallR', (12, 4), (2.6, 0, 2.0), (math.radians(90), 0, math.radians(-90)), M_WALL2)
plane('Ceiling', (12, 12), (0, 0, 3.0), (math.radians(180), 0, 0), M_CEIL)
# floor tiles via the same brick node, subtle
M_FLOOR.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*srgb('#DCE6E8'), 1)

# ---------------- CC0 furniture and lab gear
ph('metal_office_desk', (0, 0, 0), 0, c=C_SET)
ph('steel_frame_shelves_01', (-1.2, 1.28, 0), 180, c=C_SET)
ph('steel_frame_shelves_01', (1.35, 1.28, 0), 180, c=C_SET)
ph('chemistry_set', (-1.2, 1.25, 1.03), 180)
ph('plastic_container', (1.35, 1.25, 0.06), 180, scale=0.9)
ph('medical_box', (1.35, 1.25, 1.03), 180)
ph('chemistry_set', (1.35, 1.25, 1.52), 180, scale=0.9)
ph('potted_plant_02', (2.15, 1.0, 0), 30)
ph('metal_stool_02', (-0.75, -0.95, 0), 20)
ph('industrial_microscope', (-0.62, 0.20, TOP), 160)
ph('stationery_supplies', (-0.92, -0.10, TOP + 0.074), 70)
for i, x in enumerate((-1.0, 1.0)):
    ph('mounted_fluorescent_lights', (x, 0.2, 2.995), 0, c=C_SET)
CLOCK = bpy.data.objects.new('wall_clock', None); C_PROP.objects.link(CLOCK); CLOCK.location = (-0.45, 1.545, 2.02)

# ---------------- materials
def thin_glass(name, refl, tint='#F2FDFF'):
    """thin glass / flat water: mostly transparent (shadow rays pass, no caustics needed) + a faint gloss. No mirror-like reflections."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (*srgb(tint), 1)
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.12; gl.inputs['Color'].default_value = (1, 1, 1, 1)
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.25
    mf = N.new('ShaderNodeMath'); mf.operation = 'MULTIPLY'; mf.inputs[1].default_value = refl; L.new(lw.outputs['Fresnel'], mf.inputs[0])
    mx = N.new('ShaderNodeMixShader'); L.new(mf.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N['Material Output'].inputs['Surface'])
    return m
M_GLASS = thin_glass('TankGlass', 0.35)
M_WATER = thin_glass('WaterSurf', 0.30, '#E4FBFD')
M_GEL = mat_basic('Gel', '#2CD3D9', rough=0.18, coat=0.6)
M_GEL_T = mat_basic('GelTank', '#8FE6EA', rough=0.3, coat=0.4)
M_ALU = mat_basic('Alu', '#C9D2D6', rough=0.3, metal=1.0)
M_BLACK = mat_basic('BlackPlastic', '#1E2326', rough=0.45)
M_WHITE = mat_basic('WhitePlastic', '#F4F6F6', rough=0.35, coat=0.3)
M_BOX = mat_basic('BoxOrange', '#F26B2A', rough=0.35, coat=0.35)
M_RED = mat_basic('ButtonRed', '#E8262B', rough=0.25, coat=0.6)
M_GOLD = mat_basic('Gold', '#E8B54A', rough=0.22, metal=1.0)
M_ROBOT = mat_basic('RobotBody', '#F7F7F2', rough=0.3, coat=0.5)
M_TAIL = mat_basic('RobotTail', '#7ED9E6', rough=0.3, coat=0.5)
M_CABLE = mat_basic('Cable', '#2A6FD6', rough=0.4)
M_MOTOR = mat_basic('Motor', '#8A9095', rough=0.32, metal=0.9)
M_COPPER = mat_basic('Copper', '#C8743A', rough=0.3, metal=1.0)
M_MUG = mat_basic('Mug', '#FFFFFF', rough=0.25, coat=0.5)

def muscle_mat(name, hexc, glow_name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (4, 260, 260)
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Y'; wv.inputs['Distortion'].default_value = 3
    wv.inputs['Detail'].default_value = 3; wv.inputs['Scale'].default_value = 1; L.new(mp.outputs[0], wv.inputs['Vector'])
    cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*[c * 0.62 for c in srgb(hexc)], 1)
    cr.color_ramp.elements[1].color = (*srgb(hexc), 1); L.new(wv.outputs['Fac'], cr.inputs[0])
    L.new(cr.outputs['Color'], P.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.45; L.new(wv.outputs['Fac'], bp.inputs['Height'])
    L.new(bp.outputs['Normal'], P.inputs['Normal'])
    P.inputs['Roughness'].default_value = 0.3; P.inputs['Coat Weight'].default_value = 0.7; P.inputs['Coat Roughness'].default_value = 0.12
    P.inputs['Subsurface Weight'].default_value = 0.15; P.inputs['Subsurface Radius'].default_value = (1.0, 0.3, 0.2)
    P.inputs['Emission Color'].default_value = (*srgb('#FF5C8A'), 1); P.inputs['Emission Strength'].default_value = 0.0
    m[glow_name] = 1
    return m
M_MUSCLE = muscle_mat('Muscle', '#E8506A', 'glow')
M_MUSCLE_PALE = muscle_mat('MusclePale', '#F2A7B2', 'glow')

def decal_mat(name, img_path):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img_path, check_existing=True); t.extension = 'CLIP'
    L.new(t.outputs['Color'], P.inputs['Base Color']); L.new(t.outputs['Alpha'], P.inputs['Alpha'])
    P.inputs['Roughness'].default_value = 0.3
    return m
M_LOGO_D = decal_mat('LogoDark', os.path.join(BRAND, 'DaKrasFilms_logo_dark.png'))
M_LOGO_W = decal_mat('LogoWhite', os.path.join(BRAND, 'DaKrasFilms_logo_white.png'))
LOGO_AR = (lambda im: im.size[0] / im.size[1])(bpy.data.images['DaKrasFilms_logo_dark.png'])

def logo_decal(name, mat, center, normal_rot, width, c=C_PROP):
    bpy.ops.mesh.primitive_plane_add(size=1, location=center, rotation=normal_rot)
    o = bpy.context.object; o.name = name; o.scale = (width, width / LOGO_AR, 1); link_to(o, c); o.data.materials.append(mat)
    return o

def rbox(name, size, loc, mat, bev=0.01, c=C_PROP):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True); link_to(o, c); o.data.materials.append(mat)
    b = o.modifiers.new('Bevel', 'BEVEL'); b.width = bev; b.segments = 4
    bpy.ops.object.shade_smooth(); return o

def cyl(name, r, d, loc, mat, rot=(0, 0, 0), verts=48, bev=0.0, c=C_PROP):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, vertices=verts, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; link_to(o, c); o.data.materials.append(mat)
    if bev:
        b = o.modifiers.new('Bevel', 'BEVEL'); b.width = bev; b.segments = 3
    bpy.ops.object.shade_smooth(); o.data.shade_smooth() if hasattr(o.data, 'shade_smooth') else None
    return o

# ---------------- tank (open top, thin walls), gel floor with unnumbered tick strip, flat water surface
TK = V((0.30, -0.05, TOP)); TW, TD, TH = 0.46, 0.24, 0.20; WATER_Z = TK.z + 0.15
tank = bpy.data.objects.new('Tank', None); C_STORY.objects.link(tank); tank.location = TK
def glass_wall(name, size, loc):
    o = rbox(name, size, TK + V(loc), M_GLASS, bev=0.002, c=C_STORY); o.parent = tank; o.matrix_parent_inverse = tank.matrix_world.inverted(); return o
t = 0.006
glass_wall('TankFront', (TW, t, TH), (0, -TD / 2, TH / 2)); glass_wall('TankBack', (TW, t, TH), (0, TD / 2, TH / 2))
glass_wall('TankL', (t, TD, TH), (-TW / 2, 0, TH / 2)); glass_wall('TankR', (t, TD, TH), (TW / 2, 0, TH / 2))
base = rbox('TankBase', (TW + 0.02, TD + 0.02, 0.014), TK + V((0, 0, 0.007)), M_BLACK, bev=0.003, c=C_STORY)
gel = rbox('TankGel', (TW - 0.012, TD - 0.012, 0.012), TK + V((0, 0, 0.02)), M_GEL_T, bev=0.002, c=C_STORY)
for i in range(23):     # tick strip, no numerals
    long_ = (i % 5 == 0)
    rbox(f'Tick{i:02d}', (0.002, 0.03 if long_ else 0.016, 0.0008), TK + V((-0.2 + i * 0.4 / 22, -0.07 + (0.007 if long_ else 0), 0.0265)),
         M_WHITE, bev=0.0003, c=C_STORY)
bpy.ops.mesh.primitive_plane_add(size=1, location=(TK.x, TK.y, WATER_Z)); ws = bpy.context.object; ws.name = 'WaterSurface'
ws.scale = (TW - 0.012, TD - 0.012, 1); link_to(ws, C_STORY); ws.data.materials.append(M_WATER)
bpy.ops.object.transform_apply(scale=True)
sub = ws.modifiers.new('Sub', 'SUBSURF'); sub.subdivision_type = 'SIMPLE'; sub.levels = sub.render_levels = 5
wt = bpy.data.textures.new('Ripple', 'CLOUDS'); wt.noise_scale = 0.03
dsp = ws.modifiers.new('Disp', 'DISPLACE'); dsp.texture = wt; dsp.strength = 0.0015; dsp.texture_coords = 'GLOBAL'
# the robot ripples move: texture coords via an empty that slides
rip_e = bpy.data.objects.new('RippleDriver', None); C_STORY.objects.link(rip_e); dsp.texture_coords = 'OBJECT'; dsp.texture_coords_object = rip_e

# ---------------- petri dish with aqua gel in front of the microscope
DC = V((-0.40, 0.0, TOP)); DR = 0.075
dish = bpy.data.objects.new('Dish', None); C_STORY.objects.link(dish); dish.location = DC
bpy.ops.mesh.primitive_cylinder_add(radius=DR, depth=0.016, vertices=96, location=DC + V((0, 0, 0.008)))
dw = bpy.context.object; dw.name = 'DishWall'; link_to(dw, C_STORY); dw.data.materials.append(M_GLASS)
sol = dw.modifiers.new('Sol', 'SOLIDIFY'); sol.thickness = 0.0015
bm = bmesh.new(); bm.from_mesh(dw.data)
for f in [f for f in bm.faces if f.normal.z > 0.9]: bm.faces.remove(f)
bm.to_mesh(dw.data); bm.free(); bpy.ops.object.shade_smooth()
cyl('DishGel', DR - 0.002, 0.008, DC + V((0, 0, 0.005)), M_GEL, verts=96, bev=0.0015, c=C_STORY)
cyl('DishPad', DR + 0.025, 0.004, DC + V((0, 0, 0.002)), M_WHITE, verts=96, bev=0.001, c=C_STORY)

# ---------------- muscle strip mesh: fibre bundle (spindle with grooves), shape keys Contract / Stretch / Thick
def muscle(name, length, rad, mat, c=C_STORY):
    bm = bmesh.new()
    nu, nv = 64, 24
    rings = []
    for i in range(nu + 1):
        u = i / nu; x = (u - 0.5) * length
        prof = (math.sin(math.pi * u) ** 0.55) * 0.85 + 0.15           # spindle, tapering to tendon ends
        ring = []
        for j in range(nv):
            a = 2 * math.pi * j / nv
            groove = 1 - 0.07 * (0.5 + 0.5 * math.cos(a * 7))           # fibre bundles
            ry = rad * prof * groove; rz = rad * 0.62 * prof * groove
            ring.append(bm.verts.new((x, ry * math.cos(a), rz * math.sin(a) + rad * 0.62 * prof)))
        rings.append(ring)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((rings[i][j], rings[i][(j + 1) % nv], rings[i + 1][(j + 1) % nv], rings[i + 1][j]))
    for i in (0, nu):
        bm.faces.new(rings[i] if i == nu else list(reversed(rings[i])))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); c.objects.link(o); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    o.shape_key_add(name='Basis')
    def sk(kname, fx, fr):
        k = o.shape_key_add(name=kname, from_mix=False)
        for v, b in zip(k.data, me.vertices):
            co = b.co.copy(); u = co.x / length + 0.5; prof = math.sin(math.pi * min(max(u, 0), 1))
            k_ = fx(co, u, prof); v.co = k_
    sk('Contract', lambda co, u, p: V((co.x * 0.80, co.y * (1 + 0.32 * p), co.z * (1 + 0.32 * p))), 0)
    sk('Stretch', lambda co, u, p: V((co.x * 1.12, co.y * (1 - 0.14 * p), co.z * (1 - 0.14 * p))), 0)
    sk('Thick', lambda co, u, p: V((co.x, co.y * (1 + 0.55 * p), co.z * (1 + 0.55 * p))), 0)
    sk('Thin', lambda co, u, p: V((co.x, co.y * (1 - 0.6 * p), co.z * (1 - 0.6 * p))), 0)
    return o

# dish strips (2) on a white flexible bow frame (two posts + a thin flexible bow)
SA = muscle('StripA', 0.075, 0.0065, M_MUSCLE); SA.location = DC + V((0, 0.016, 0.0095))
SB = muscle('StripB', 0.075, 0.0065, M_MUSCLE); SB.location = DC + V((0, -0.016, 0.0095))
POSTS = []
for sx in (-1, 1):
    p = rbox(f'FramePost{"L" if sx < 0 else "R"}', (0.006, 0.044, 0.012), DC + V((sx * 0.0405, 0, 0.0155)), M_WHITE, bev=0.002, c=C_STORY)
    POSTS.append(p)
# ---------------- robot: soft rounded body, two flexible fin tails (bone chain each), strip on top, two gold electrodes
def robot(name, strip_mat, loc):
    root = bpy.data.objects.new(name, None); C_STORY.objects.link(root); root.location = loc
    # body: rounded capsule-like hull with a flat underside and a moulded spine groove
    bm = bmesh.new(); L_, W_, H_ = 0.060, 0.022, 0.011
    nu, nv = 48, 32; rings = []
    for i in range(nu + 1):
        u = i / nu; x = (u - 0.5) * L_
        prof = math.sqrt(max(0.0, 1 - (2 * u - 1) ** 6)); nose = 1 - 0.25 * max(0, u - 0.7) / 0.3
        ring = []
        for j in range(nv):
            a = 2 * math.pi * j / nv; cy, sy = math.cos(a), math.sin(a)
            r = prof * nose
            z = (H_ * sy if sy > 0 else H_ * 0.25 * sy) * r
            ring.append(bm.verts.new((x, W_ / 2 * cy * r, z + 0.003)))
        rings.append(ring)
    for i in range(nu):
        for j in range(nv):
            bm.faces.new((rings[i][j], rings[i][(j + 1) % nv], rings[i + 1][(j + 1) % nv], rings[i + 1][j]))
    me = bpy.data.meshes.new(name + '_Body'); bm.to_mesh(me); bm.free()
    body = bpy.data.objects.new(name + '_Body', me); C_STORY.objects.link(body); body.parent = root; me.materials.append(M_ROBOT)
    for p in me.polygons: p.use_smooth = True
    body.modifiers.new('Sub', 'SUBSURF').levels = 1
    st = muscle(name + '_Strip', 0.044, 0.0042, strip_mat); st.parent = root; st.location = (0.002, 0, 0.0118)
    for sx in (-1, 1):
        e = cyl(f'{name}_Electrode{sx}', 0.0018, 0.008, (0, 0, 0), M_GOLD, verts=24, bev=0.0005, c=C_STORY)
        e.parent = root; e.location = (sx * 0.0235 + 0.002, 0.0, 0.0145)
    tails = []
    for sy in (-1, 1):   # tails trail behind (-X), one per side, fin-shaped thin flap, armature-bent
        bm = bmesh.new(); TL = 0.045; nu = 24
        top, bot = [], []
        for i in range(nu + 1):
            u = i / nu; w = 0.0075 * (1 - 0.55 * u) + 0.004 * math.sin(math.pi * u) * u
            top.append(bm.verts.new((-u * TL, -w / 2, 0))); bot.append(bm.verts.new((-u * TL, w / 2, 0)))
        for i in range(nu):
            bm.faces.new((top[i], top[i + 1], bot[i + 1], bot[i]))
        me = bpy.data.meshes.new(f'{name}_Tail{sy}'); bm.to_mesh(me); bm.free()
        tl = bpy.data.objects.new(f'{name}_Tail{"L" if sy < 0 else "R"}', me); C_STORY.objects.link(tl); me.materials.append(M_TAIL)
        so = tl.modifiers.new('Sol', 'SOLIDIFY'); so.thickness = 0.0012; so.offset = 0
        tl.modifiers.new('Sub', 'SUBSURF').levels = 1
        for p in me.polygons: p.use_smooth = True
        # bend: SimpleDeform BEND around Z with an origin empty at the root -> keyed angle = the stroke
        org = bpy.data.objects.new(f'{name}_TailOrg{sy}', None); C_STORY.objects.link(org); org.parent = root
        org.location = (-0.028, sy * 0.006, 0.004); org.rotation_euler = (0, 0, math.radians(sy * 12))
        tl.parent = org
        sd = tl.modifiers.new('Bend', 'SIMPLE_DEFORM'); sd.deform_method = 'BEND'; sd.deform_axis = 'Z'; sd.angle = 0.0
        tl.modifiers.move(len(tl.modifiers) - 1, 0)
        tails.append((tl, sd, org))
    return root, body, st, tails

R1, R1B, R1S, R1T = robot('Robot', M_MUSCLE, TK + V((-0.12, 0.02, 0.026)))
R2, R2B, R2S, R2T = robot('Twin', M_MUSCLE_PALE, TK + V((-0.17, -0.05, 0.026)))
BDC = V((-0.12, 0.20, TOP))
cyl('BuildDishGel', 0.058, 0.006, BDC + V((0, 0, 0.004)), M_GEL, verts=96, bev=0.0012, c=C_STORY)
bpy.ops.mesh.primitive_cylinder_add(radius=0.060, depth=0.012, vertices=96, location=BDC + V((0, 0, 0.006)))
bdw = bpy.context.object; bdw.name = 'BuildDishWall'; link_to(bdw, C_STORY); bdw.data.materials.append(M_GLASS)
bdw.modifiers.new('Sol', 'SOLIDIFY').thickness = 0.0015
bm = bmesh.new(); bm.from_mesh(bdw.data)
for f in [f for f in bm.faces if f.normal.z > 0.9]: bm.faces.remove(f)
bm.to_mesh(bdw.data); bm.free()
R3, R3B, R3S, R3T = robot('Build', M_MUSCLE, BDC + V((0, 0, 0.007)))
R3.rotation_euler = (0, 0, math.radians(15))
LOOSE = muscle('LooseStrip', 0.044, 0.0042 * 1.5, M_MUSCLE)   # the trained strip carried by the tweezers

# ---------------- stimulator box (orange, big red button, logo on the front), cable to the tank
BX = V((0.72, 0.18, TOP))
box = rbox('StimBox', (0.20, 0.14, 0.10), BX + V((0, 0, 0.05)), M_BOX, bev=0.012)
btn_base = cyl('ButtonRing', 0.030, 0.008, BX + V((0.03, 0.01, 0.103)), M_BLACK, bev=0.002)
btn = cyl('Button', 0.022, 0.014, BX + V((0.03, 0.01, 0.110)), M_RED, bev=0.004)
knob = cyl('Knob', 0.012, 0.012, BX + V((-0.05, 0.03, 0.106)), M_BLACK, bev=0.002)
lamp = cyl('Lamp', 0.007, 0.006, BX + V((-0.06, -0.035, 0.103)), mat_basic('LampG', '#3BFF7A', rough=0.2, emit=0.0), bev=0.002)
logo_decal('LogoBox', M_LOGO_D, BX + V((0, -0.0712, 0.052)), (math.radians(90), 0, 0), 0.16)
for sx in (-1, 1):   # rubber feet
    for sy in (-1, 1): cyl('Foot', 0.01, 0.004, BX + V((sx * 0.08, sy * 0.055, 0.002)), M_BLACK)
# cable: from the box's left side over the bench to the tank rim and down into the water to the robot start
cu = bpy.data.curves.new('Cable', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0025; cu.bevel_resolution = 3
sp = cu.splines.new('BEZIER'); pts = [BX + V((-0.10, 0.02, 0.04)), BX + V((-0.18, 0.05, 0.004)), TK + V((0.26, 0.06, 0.004)),
                                      TK + V((0.235, 0.09, 0.21)), TK + V((0.20, 0.09, 0.17)), TK + V((0.17, 0.09, 0.13))]
sp.bezier_points.add(len(pts) - 1)
for bp_, p in zip(sp.bezier_points, pts): bp_.co = p; bp_.handle_left_type = bp_.handle_right_type = 'AUTO'
cable = bpy.data.objects.new('Cable', cu); C_STORY.objects.link(cable); cu.materials.append(M_CABLE)
# electrode plates in the water (field electrodes) at the tank ends: the signal source is visible
for sx in (-1, 1):
    rbox(f'FieldPlate{sx}', (0.004, 0.16, 0.10), TK + V((sx * 0.215, 0.0, 0.08)), M_COPPER, bev=0.001, c=C_STORY)
# ---------------- mug with logo
MG = V((0.92, 0.0, TOP))
bm = bmesh.new(); prof = [(0.0, 0.0), (0.040, 0.0), (0.043, 0.004), (0.043, 0.095), (0.039, 0.098), (0.036, 0.095), (0.036, 0.008), (0.0, 0.008)]
verts = [bm.verts.new((r, 0, z)) for r, z in prof]
for i in range(len(verts) - 1): bm.edges.new((verts[i], verts[i + 1]))
bmesh.ops.spin(bm, geom=bm.verts[:] + bm.edges[:], cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=64)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
me = bpy.data.meshes.new('Mug'); bm.to_mesh(me); bm.free()
mug = bpy.data.objects.new('Mug', me); C_PROP.objects.link(mug); mug.location = MG; me.materials.append(M_MUG)
for p in me.polygons: p.use_smooth = True
tor = bpy.ops.mesh.primitive_torus_add(major_radius=0.026, minor_radius=0.006, location=MG + V((0.048, 0, 0.05)), rotation=(math.radians(90), 0, 0))
hd = bpy.context.object; hd.name = 'MugHandle'; link_to(hd, C_PROP); hd.data.materials.append(M_MUG); bpy.ops.object.shade_smooth()
# wrap the logo on the mug front (curved decal: plane + simple deform bend)
lg = logo_decal('LogoMug', M_LOGO_D, MG + V((0, -0.0436, 0.05)), (math.radians(90), 0, 0), 0.062)
lg.data.materials[0] = M_LOGO_D
bpy.ops.object.transform_apply(scale=True)
s2 = lg.modifiers.new('Sub', 'SUBSURF'); s2.subdivision_type = 'SIMPLE'; s2.levels = s2.render_levels = 4
bd = lg.modifiers.new('Bend', 'SIMPLE_DEFORM'); bd.deform_method = 'BEND'; bd.deform_axis = 'Z'; bd.angle = math.radians(-85)
mug.rotation_euler = (0, 0, math.radians(8))
for o in (hd, lg): o.parent = mug; o.matrix_parent_inverse = mug.matrix_world.inverted()
# ---------------- small DC motor (can + end cap + shaft + two solder tabs), lying on the bench
MT = V((-0.05, -0.30, TOP))
motor = bpy.data.objects.new('Motor', None); C_STORY.objects.link(motor); motor.location = MT + V((0, 0, 0.0125)); motor.rotation_euler = (0, math.radians(90), math.radians(25))
can = cyl('MotorCan', 0.0125, 0.032, (0, 0, 0), M_MOTOR, verts=48, bev=0.0015, c=C_STORY); can.parent = motor
cap = cyl('MotorCap', 0.0105, 0.004, (0, 0, -0.018), M_BLACK, verts=48, bev=0.001, c=C_STORY); cap.parent = motor
sh = cyl('MotorShaft', 0.0012, 0.012, (0, 0, 0.022), M_ALU, verts=16, c=C_STORY); sh.parent = motor
bos = cyl('MotorBoss', 0.004, 0.003, (0, 0, 0.0172), M_MOTOR, verts=24, bev=0.0006, c=C_STORY); bos.parent = motor
for sx in (-1, 1):
    tb = rbox(f'MotorTab{sx}', (0.0025, 0.0006, 0.005), (sx * 0.005, 0, -0.022), M_COPPER, bev=0.0002, c=C_STORY); tb.parent = motor
# ---------------- tweezers (two tapered blades joined at the back)
def tweezers(name):
    root = bpy.data.objects.new(name, None); C_STORY.objects.link(root)
    for sy in (-1, 1):
        bm = bmesh.new(); n = 12; L_ = 0.12
        sec = []
        for i in range(n + 1):
            u = i / n; w = 0.0045 * (1 - 0.7 * u); t_ = 0.0009; y = sy * (0.0012 + 0.0045 * math.sin(math.pi * u * 0.9) * (1 - u) + 0.0004)
            sec.append([bm.verts.new((u * L_, y + dy, dz)) for dy, dz in ((-t_, -w), (t_, -w), (t_, w), (-t_, w))])
        for i in range(n):
            for j in range(4):
                bm.faces.new((sec[i][j], sec[i][(j + 1) % 4], sec[i + 1][(j + 1) % 4], sec[i + 1][j]))
        bm.faces.new(list(reversed(sec[0]))); bm.faces.new(sec[-1])
        me = bpy.data.meshes.new(f'{name}{sy}'); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(f'{name}_Blade{sy}', me); C_STORY.objects.link(o); o.parent = root; me.materials.append(M_ALU)
    return root
TWZ = tweezers('Tweezers'); TWZ.location = (-0.02, 0.30, TOP + 0.005)
# ---------------- tear-off day pad on a little stand (blank coloured pages, one big dot each, no numerals)
PD = V((-0.70, 0.30, TOP))
stand = rbox('PadStand', (0.13, 0.05, 0.012), PD + V((0, 0, 0.006)), M_WHITE, bev=0.003)
back = rbox('PadBack', (0.13, 0.008, 0.16), PD + V((0, 0.012, 0.09)), M_WHITE, bev=0.003); back.rotation_euler = (math.radians(-12), 0, 0)
ring = cyl('PadBinding', 0.004, 0.13, PD + V((0, -0.006, 0.168)), M_ALU, rot=(0, math.radians(90), 0), verts=16)
PAGE_COLS = ['#FF7A59', '#FFC145', '#7BD389', '#5BC0EB', '#9B7BFF', '#FF6FAE', '#F4F4F4']
PAGES = []
for i, hc in enumerate(PAGE_COLS):
    piv = bpy.data.objects.new(f'PagePiv{i}', None); C_STORY.objects.link(piv); piv.location = PD + V((0, -0.006, 0.168))
    piv.rotation_euler = (math.radians(-12), 0, 0)
    pg = rbox(f'Page{i}', (0.12, 0.0012, 0.15), (0, 0.0, -0.077), mat_basic(f'PageM{i}', hc, rough=0.6), bev=0.0004)
    pg.parent = piv; pg.location = (0, -0.0007 * (len(PAGE_COLS) - i), -0.077)
    dot = cyl(f'PageDot{i}', 0.022, 0.0006, (0, -0.0012, 0.0), mat_basic(f'DotM{i}', '#FFFFFF' if i < 6 else '#E8506A', rough=0.5),
              rot=(math.radians(90), 0, 0), verts=32, c=C_STORY)
    dot.parent = pg; dot.location = (0, -0.0008, 0.0)
    PAGES.append(piv)
# ---------------- wall clock (procedural, no numerals): rim, face, 12 ticks, three hands on pivots (spun in film.py)
CL0 = CLOCK.location.copy()
rim = cyl('ClockRim', 0.185, 0.045, CL0 + V((0, -0.022, 0)), mat_basic('ClockRim', '#F2F4F5', rough=0.3, coat=0.4), rot=(math.radians(90), 0, 0), verts=96, bev=0.012)
face = cyl('ClockFace', 0.165, 0.004, CL0 + V((0, -0.046, 0)), mat_basic('ClockFace', '#FFFFFF', rough=0.45), rot=(math.radians(90), 0, 0), verts=96)
for i in range(12):
    a_ = 2 * math.pi * i / 12
    tk_ = rbox(f'ClockTick{i}', (0.007, 0.002, 0.03 if i % 3 == 0 else 0.017),
               CL0 + V((math.sin(a_) * 0.138, -0.0492, math.cos(a_) * 0.138)), M_BLACK, bev=0.0005)
    tk_.rotation_euler = (0, a_, 0)
for nm, L_, W_, dy, col in (('hours', 0.075, 0.009, -0.051, '#1E2326'), ('minute', 0.115, 0.006, -0.053, '#1E2326'), ('second', 0.13, 0.0025, -0.055, '#E8262B')):
    pv = bpy.data.objects.new(f'Clock_{nm}_hand', None); C_PROP.objects.link(pv); pv.parent = CLOCK; pv.location = (0, dy, 0)
    h = rbox(f'ClockHand_{nm}', (W_, 0.0015, L_), (0, 0, 0), mat_basic(f'Hand_{nm}', col, rough=0.4), bev=0.0006)
    h.parent = pv; h.location = (0, 0, L_ / 2 - 0.015)
    pv.rotation_euler = (0, {'hours': 1.9, 'minute': 0.6, 'second': 3.5}[nm], 0)
cap = cyl('ClockCap', 0.008, 0.004, CL0 + V((0, -0.057, 0)), M_BLACK, rot=(math.radians(90), 0, 0), verts=24)
sc['TOP'] = TOP
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SET_SAVED', OUT)
