"""WTF-022 "The Ball Spinning 138 Million Times a Minute" v202 (from v201 + director notes): builds the whole film from scratch.
blender -b --factory-startup --python build.py -- ASSETS_DIR RIG_BLEND OUT.blend
Plan: blender/director/plans/WTF-022_PLAN.md (shots retimed to the real VO words, vo/words.json)."""
import bpy, sys, os, math, glob, random
from mathutils import Vector as V, Euler, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hlib import *
import char as CH

A, RIG, OUT = sys.argv[sys.argv.index('--') + 1:][:3]
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
FONT = os.path.join(REPO, 'blender', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
LOGO = os.path.join(REPO, 'blender', 'assets', 'brand', 'DaKrasFilms_logo_dark.png')
FEND = 2100
random.seed(22)
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
OB = bpy.data.objects
C_LAB = coll('LAB'); C_CHAM = coll('CHAMBER'); C_MAC = coll('MACRO'); C_CHR = coll('CHAR'); C_HOL = coll('HOLO'); C_LT = coll('LIGHTS')
M = V((60, 0, 0))        # macro trap stage
MH = V((200, 0, 0))      # hair comparison stage

# ------------------------------------------------------------------ helpers
def mesh_obj(name, c_, fn, **kw):
    fn(**kw); o = bpy.context.active_object; o.name = name; link_to(o, c_); return o
def cyl(name, c_, r, d, loc, rot=(0, 0, 0), mat=None, verts=64, bev=0.004):
    o = mesh_obj(name, c_, bpy.ops.mesh.primitive_cylinder_add, radius=r, depth=d, location=loc, rotation=rot, vertices=verts)
    if mat: o.data.materials.append(mat)
    if bev: bevel_all(o, bev, 2)
    bpy.ops.object.shade_smooth_by_angle(); return o
def box(name, c_, size, loc, rot=(0, 0, 0), mat=None, bev=0.01):
    o = mesh_obj(name, c_, bpy.ops.mesh.primitive_cube_add, size=1, location=loc, rotation=rot)
    o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat: o.data.materials.append(mat)
    if bev: bevel_all(o, bev, 3)
    return o
def torus(name, c_, R, r, loc, rot=(0, 0, 0), mat=None, seg=96):
    o = mesh_obj(name, c_, bpy.ops.mesh.primitive_torus_add, major_radius=R, minor_radius=r, location=loc, rotation=rot,
                 major_segments=seg, minor_segments=16)
    if mat: o.data.materials.append(mat)
    bpy.ops.object.shade_smooth(); return o
def sphere(name, c_, r, loc, mat=None, seg=64):
    o = mesh_obj(name, c_, bpy.ops.mesh.primitive_uv_sphere_add, radius=r, location=loc, segments=seg, ring_count=seg // 2)
    if mat: o.data.materials.append(mat)
    bpy.ops.object.shade_smooth(); return o
def ph(aid, loc, rz=0.0, s=1.0, c_=None, sz=None):
    f = glob.glob(f'{A}/{aid}/*.blend')[0]
    with bpy.data.libraries.load(f) as (src, dst): dst.objects = src.objects
    root = OB.new('PH_' + aid, None); (c_ or C_LAB).objects.link(root)
    for o in dst.objects:
        if o is None: continue
        (c_ or C_LAB).objects.link(o)
        if o.parent is None: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, math.radians(rz)); root.scale = (s, s, sz or s)
    return root
def emit(name, hexc, s=6.0, alpha=1.0):
    # emission that fades to TRANSPARENT (never black) as its strength goes to 0
    m = bpy.data.materials.new(name); m.use_nodes = True; N_ = m.node_tree.nodes; L_ = m.node_tree.links
    for n in list(N_):
        if n.type == 'BSDF_PRINCIPLED': N_.remove(n)
    sv = N_.new('ShaderNodeValue'); sv.name = 'S'; sv.outputs[0].default_value = s
    e = N_.new('ShaderNodeEmission'); e.name = 'E'; e.inputs['Color'].default_value = (*srgb(hexc), 1); L_.new(sv.outputs[0], e.inputs['Strength'])
    mr_ = N_.new('ShaderNodeMapRange'); mr_.inputs['From Max'].default_value = 1.5; mr_.inputs['To Max'].default_value = alpha; mr_.clamp = True
    L_.new(sv.outputs[0], mr_.inputs['Value'])
    tr_ = N_.new('ShaderNodeBsdfTransparent'); ms_ = N_.new('ShaderNodeMixShader')
    L_.new(mr_.outputs['Result'], ms_.inputs[0]); L_.new(tr_.outputs[0], ms_.inputs[1]); L_.new(e.outputs[0], ms_.inputs[2])
    L_.new(ms_.outputs[0], N_['Material Output'].inputs[0]); return m
def ekey(m, f, v):
    e = m.node_tree.nodes['S']; e.outputs[0].default_value = v; e.outputs[0].keyframe_insert('default_value', frame=f)
def skey(o, f, s):
    o.scale = (s, s, s) if not isinstance(s, tuple) else s; o.keyframe_insert('scale', frame=f)
def pop(o, f_in, f_out=None, s1=1.0, over=1.2, dur=8):
    skey(o, 1, 0.0001); skey(o, f_in, 0.0001); skey(o, f_in + dur * 0.6, s1 * over); skey(o, f_in + dur, s1)
    if f_out: skey(o, f_out - dur, s1); skey(o, f_out, 0.0001)
def ring(name, loc, rot, R, col, f_in, f_out, c_=None, r=0.006, strength=12):
    m = emit('M_' + name, col, strength); o = torus(name, c_ or C_HOL, R, r, loc, rot, m)
    pop(o, f_in, f_out, 1.0, 1.25, 10); show_ranges(o, [(f_in, f_out)]); return o

# ------------------------------------------------------------------ world: aqua gradient, no clouds
w = bpy.data.worlds.new('AquaSky'); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links; bg = N['Background']
tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
cr = N.new('ShaderNodeValToRGB'); L.new(sep.outputs['Z'], cr.inputs[0])
cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[0].color = (*srgb('#8FE2FF'), 1)
cr.color_ramp.elements[1].position = 0.55; cr.color_ramp.elements[1].color = (*srgb('#0A9BEF'), 1)
hsw = N.new('ShaderNodeHueSaturation'); hsw.inputs['Saturation'].default_value = 1.25; L.new(cr.outputs[0], hsw.inputs['Color']); L.new(hsw.outputs[0], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.0

# ------------------------------------------------------------------ LAB set (teal walls, big windows to the aqua sky)
m_floor = pbr('Floor', f'{A}/concrete_floor_02', 2.0, tint='#D8E4EA', tint_fac=0.5, rough_mul=0.7, bump=0.3, coord='Object', bright=1.15)
m_wall = mat_basic('WallTeal', '#2E9FB0', 0.6)
m_trim = mat_basic('Trim', '#F2F5F7', 0.4)
m_steel = mat_basic('Steel', '#C9D3DC', 0.22, 1.0)
m_steeld = mat_basic('SteelDark', '#5E6B78', 0.3, 1.0)
m_copper = mat_basic('Copper', '#E08A4A', 0.25, 1.0)
m_glass = bpy.data.materials.new('Glass'); m_glass.use_nodes = True
pg = m_glass.node_tree.nodes['Principled BSDF']; pg.inputs['Transmission Weight'].default_value = 1.0; pg.inputs['Roughness'].default_value = 0.05
pg.inputs['Base Color'].default_value = (*srgb('#DFF6FF'), 1)
fl = box('Floor', C_LAB, (14, 12, 0.1), (0.5, 0, -0.05), mat=m_floor, bev=0)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(); bpy.ops.object.mode_set(mode='OBJECT')
# back wall (+Y) with pipes and shelves, right wall (+X) teal, window wall behind MAIN (-X)
box('WallBack', C_LAB, (14, 0.2, 4.2), (0.5, 3.0, 2.1), mat=m_wall, bev=0)
box('WallRight', C_LAB, (0.2, 12, 4.2), (5.0, 0, 2.1), mat=m_wall, bev=0)
box('Skirt', C_LAB, (14, 0.04, 0.16), (0.5, 2.88, 0.08), mat=m_trim, bev=0.004)
box('Ceiling', C_LAB, (14, 12, 0.1), (0.5, 0, 4.2), mat=m_trim, bev=0)
# window wall at x=-3: frame bars, sky beyond
for z0, z1 in ((0, 0.9), (3.4, 4.2)):
    box(f'WinWall_{z0}', C_LAB, (0.2, 12, z1 - z0), (-3.0, 0, (z0 + z1) / 2), mat=m_wall, bev=0)
for y in (-4.5, -2.7, -0.9, 0.9, 2.7):
    box(f'Mullion_{y}', C_LAB, (0.14, 0.12, 2.5), (-3.0, y, 2.15), mat=m_trim, bev=0.01)
box('Transom', C_LAB, (0.14, 12, 0.1), (-3.0, 0, 2.2), mat=m_trim, bev=0.01)
# window wall at y=-4 behind camera side (so reverse angles never see void)
box('WallFront', C_LAB, (14, 0.2, 4.2), (0.5, -4.5, 2.1), mat=m_wall, bev=0)
for x in (-1.5, 0.5, 2.5):
    ph('mounted_fluorescent_lights', (x, 0.0, 4.15), 90, 1.4)
lp_m = emit('PanelLight', '#FFFFFF', 8)
for x in (-1.5, 0.5, 2.5):
    for y in (-1.6, 1.4):
        box(f'CeilPanel_{x}_{y}', C_LAB, (1.1, 0.5, 0.02), (x, y, 4.14), mat=lp_m, bev=0)
# back wall dressing
ph('steel_frame_shelves_01', (-1.2, 2.62, 0), 0, 1.0)
ph('steel_frame_shelves_01', (2.6, 2.62, 0), 0, 1.0)
ph('drawer_cabinet', (0.7, 2.62, 0), 0, 0.9)
ph('power_box_01', (3.8, 2.85, 1.6), 0, 1.0)
for x in (-2.4, 4.3):
    ph('modular_industrial_pipes_01', (x, 2.8, 1.98), 0, 1.0, sz=2.0)
ph('propane_tank', (4.4, 2.2, 0), 0, 1.0)
ph('propane_tank', (4.4, 1.7, 0), 30, 1.0)
ph('metal_tool_chest', (3.9, -1.6, 0.47), -90, 1.0)
ph('plastic_crate_01', (-1.9, 2.3, 0), 10, 1.2)
ph('plastic_crate_01', (-1.9, 2.3, 0.31), -5, 1.2)
ph('modular_electric_cables', (1.6, 2.86, 2.4), 0, 1.4)
# second bench (background, right) with chemistry set + multimeter + instrument
ph('metal_office_desk', (3.3, 1.9, 0), 0, 1.0, sz=1.15)
ph('chemistry_set', (2.9, 1.9, 0.91), 20, 1.3)
ph('retro_multimeter', (3.5, 1.8, 0.91), -30, 1.3)
ph('vintage_spacecraft_instrument', (3.85, 2.0, 1.04), 180, 1.2)
ph('circuit_board', (3.2, 1.6, 0.91), 15, 0.8)

# ------------------------------------------------------------------ VACUUM CHAMBER (cryostat) at CC
CC = V((1.20, 0.12, 0))
m_frost = bpy.data.materials.new('ChamberSteelFrost'); m_frost.use_nodes = True
Nf = m_frost.node_tree.nodes; Lf = m_frost.node_tree.links; Pf = Nf['Principled BSDF']
Pf.inputs['Metallic'].default_value = 1.0; Pf.inputs['Roughness'].default_value = 0.2
Pf.inputs['Base Color'].default_value = (*srgb('#D5DEE6'), 1)
# frost: noise mask rises with keyed value FrostLevel (object Z), white rough sparkly crust
tco = Nf.new('ShaderNodeTexCoord'); sxyz = Nf.new('ShaderNodeSeparateXYZ'); Lf.new(tco.outputs['Object'], sxyz.inputs[0])
nz = Nf.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9; nz.inputs['Detail'].default_value = 8; Lf.new(tco.outputs['Object'], nz.inputs['Vector'])
lvl = Nf.new('ShaderNodeValue'); lvl.name = 'FrostLevel'; lvl.outputs[0].default_value = -1.0
add = Nf.new('ShaderNodeMath'); add.operation = 'ADD'; Lf.new(sxyz.outputs['Z'], add.inputs[0]); Lf.new(nz.outputs['Fac'], add.inputs[1])
sub = Nf.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; Lf.new(lvl.outputs[0], sub.inputs[0]); Lf.new(add.outputs[0], sub.inputs[1])
mr = Nf.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.05; mr.inputs['From Max'].default_value = 0.08
Lf.new(sub.outputs[0], mr.inputs['Value'])
mix = Nf.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[7].default_value = (*srgb('#F4FBFF'), 1)
mix.inputs[6].default_value = (*srgb('#D5DEE6'), 1); Lf.new(mr.outputs['Result'], mix.inputs['Factor']); Lf.new(mix.outputs[2], Pf.inputs['Base Color'])
mt = Nf.new('ShaderNodeMapRange'); mt.inputs['To Min'].default_value = 1.0; mt.inputs['To Max'].default_value = 0.0
Lf.new(mr.outputs['Result'], mt.inputs['Value']); Lf.new(mt.outputs['Result'], Pf.inputs['Metallic'])
rr = Nf.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.2; rr.inputs['To Max'].default_value = 0.55
Lf.new(mr.outputs['Result'], rr.inputs['Value']); Lf.new(rr.outputs['Result'], Pf.inputs['Roughness'])
vn = Nf.new('ShaderNodeTexVoronoi'); vn.inputs['Scale'].default_value = 140; Lf.new(tco.outputs['Object'], vn.inputs['Vector'])
bm = Nf.new('ShaderNodeBump'); bm.inputs['Distance'].default_value = 0.002
bmul = Nf.new('ShaderNodeMath'); bmul.operation = 'MULTIPLY'; Lf.new(vn.outputs['Distance'], bmul.inputs[0]); Lf.new(mr.outputs['Result'], bmul.inputs[1])
Lf.new(bmul.outputs[0], bm.inputs['Height']); bm.inputs['Strength'].default_value = 0.5; Lf.new(bm.outputs['Normal'], Pf.inputs['Normal'])
def frost_key(f, v):
    lvl.outputs[0].default_value = v; lvl.outputs[0].keyframe_insert('default_value', frame=f)
frost_key(1, -0.2); frost_key(370, -0.2); frost_key(560, 1.05); frost_key(FEND, 1.15)

m_stand = mat_basic('StandWhite', '#EEF2F5', 0.35)
stand = box('ChamberStand', C_CHAM, (0.95, 0.95, 0.72), CC + V((0, 0, 0.36)), mat=m_stand, bev=0.03)
box('StandKick', C_CHAM, (0.98, 0.98, 0.06), CC + V((0, 0, 0.03)), mat=m_steeld, bev=0.01)
body = cyl('ChamberBody', C_CHAM, 0.42, 0.82, CC + V((0, 0, 1.13)), mat=m_frost, bev=0)
dome = sphere('ChamberDome', C_CHAM, 0.42, CC + V((0, 0, 1.54)), mat=m_frost)
dome.scale = (1, 1, 0.45)
for z in (0.74, 1.52):
    torus(f'Flange_{z}', C_CHAM, 0.44, 0.03, CC + V((0, 0, z)), mat=m_steel)
    for k in range(24):
        a = k / 24 * 2 * math.pi
        cyl(f'Bolt_{z}_{k}', C_CHAM, 0.012, 0.04, CC + V((0.465 * math.cos(a), 0.465 * math.sin(a), z)), mat=m_steeld, verts=6, bev=0)
# round viewport on the -Y face (camera side), at z 1.16: frame ring + glass, glowing inside light
VP = CC + V((0, -0.43, 1.16))
torus('ViewportRim', C_CHAM, 0.13, 0.025, VP, (math.radians(90), 0, 0), m_steel)
vp_glass = cyl('ViewportGlass', C_CHAM, 0.125, 0.01, VP + V((0, 0.005, 0)), (math.radians(90), 0, 0), mat=emit('ViewportGlow', '#5FEAFF', 4.0), bev=0)
for k in range(8):
    a = k / 8 * 2 * math.pi
    cyl(f'VPBolt_{k}', C_CHAM, 0.01, 0.03, VP + V((0.16 * math.cos(a), -0.01, 0.16 * math.sin(a))), (math.radians(90), 0, 0), m_steeld, 6, 0)
# side load slot on the -X face (toward MAIN) with a short rail + tray
SL = CC + V((-0.43, -0.10, 1.05))
box('SlotFrame', C_CHAM, (0.06, 0.24, 0.10), SL, mat=m_steel, bev=0.008)
box('SlotDark', C_CHAM, (0.065, 0.18, 0.04), SL, mat=mat_basic('SlotDark', '#1A2630', 0.5), bev=0)
box('Rail', C_CHAM, (0.30, 0.10, 0.015), SL + V((-0.18, 0, -0.035)), mat=m_steel, bev=0.004)
box('RailArm', C_CHAM, (0.03, 0.03, 0.20), SL + V((-0.30, 0, -0.14)), mat=m_steeld, bev=0.004)
tray = box('Tray', C_CHAM, (0.12, 0.08, 0.012), SL + V((-0.22, 0, -0.022)), mat=m_steel, bev=0.003)
needle = cyl('Needle', C_CHAM, 0.004, 0.05, (0, 0, 0), mat=m_steeld, verts=12, bev=0)
needle.parent = tray; needle.location = (0, 0, 0.03)
m_gold = mat_basic('GoldGlint', '#FFC437', 0.15, 1.0, emit=0.6, emit_col='#FFB020')
glint = sphere('GoldGlint', C_CHAM, 0.006, (0, 0, 0), m_gold, 24); glint.parent = tray; glint.location = (0, 0, 0.058)
tray.location = SL + V((-0.22, 0, -0.022)); tray.keyframe_insert('location', frame=1); tray.keyframe_insert('location', frame=34)
tray.location = SL + V((0.06, 0, -0.022)); tray.keyframe_insert('location', frame=118)
show_ranges(tray, [(1, 300)]); show_ranges(needle, [(1, 300)]); show_ranges(glint, [(1, 300)])
# shutter that seals the slot (S3)
shutter = box('SlotShutter', C_CHAM, (0.02, 0.22, 0.10), SL + V((-0.035, 0, 0.11)), mat=m_steeld, bev=0.004)
shutter.keyframe_insert('location', frame=1); shutter.keyframe_insert('location', frame=262)
shutter.location = SL + V((-0.035, 0, 0.0)); shutter.keyframe_insert('location', frame=280)
# lid clamps (4) that snap down on the top flange (S3)
for k in range(4):
    a = (k / 4 + 0.125) * 2 * math.pi
    cl = box(f'Clamp_{k}', C_CHAM, (0.05, 0.03, 0.12), CC + V((0.47 * math.cos(a), 0.47 * math.sin(a), 1.52)), (0, 0, a), m_steeld, 0.005)
    cl.rotation_mode = 'XYZ'; cl.rotation_euler = (0, math.radians(-70), a); cl.keyframe_insert('rotation_euler', frame=1)
    cl.keyframe_insert('rotation_euler', frame=284 + k * 4); cl.rotation_euler = (0, 0, a); cl.keyframe_insert('rotation_euler', frame=292 + k * 4)
# pressure gauge on the -Y face (needle drops in S3)
GP = CC + V((0.26, -0.37, 1.36))
gface = cyl('GaugeFace', C_CHAM, 0.06, 0.02, GP, (math.radians(90), 0, math.radians(-35)), mat_basic('GaugeFace', '#F7F7F2', 0.4), bev=0.002)
torus('GaugeRim', C_CHAM, 0.06, 0.008, GP, (math.radians(90), 0, math.radians(-35)), m_steel)
gpiv = OB.new('GaugePivot', None); C_CHAM.objects.link(gpiv); gpiv.location = GP + V((0.005, -0.008, 0)); gpiv.rotation_mode = 'XYZ'
gn = box('GaugeNeedle', C_CHAM, (0.004, 0.002, 0.05), (0, 0, 0.022), mat=mat_basic('GaugeRed', '#E53935', 0.4), bev=0)
gn.parent = gpiv
gpiv.rotation_euler = (math.radians(90), math.radians(-60), math.radians(-35)); gpiv.rotation_euler = (0, 0, 0)
def gkey(f, ang):
    gpiv.rotation_euler = Euler((0, 0, math.radians(-35))).to_matrix().to_euler()
    gpiv.rotation_euler = (0, 0, math.radians(-35)); gpiv.rotation_euler.rotate_axis('Y', math.radians(ang)); gpiv.keyframe_insert('rotation_euler', frame=f)
gkey(1, 60); gkey(300, 60); gkey(350, -60); gkey(FEND, -62)
# pump (cabinet with a spinning flywheel) beside the chamber, hoses
PP = CC + V((0.25, 0.85, 0))
box('PumpBody', C_CHAM, (0.5, 0.35, 0.42), PP + V((0, 0, 0.21)), mat=mat_basic('PumpBlue', '#1E5AA8', 0.35), bev=0.02)
cyl('PumpMotor', C_CHAM, 0.11, 0.3, PP + V((0, 0, 0.53)), (0, math.radians(90), 0), m_steeld, 48, 0.006)
fw = cyl('Flywheel', C_CHAM, 0.13, 0.03, PP + V((0.19, 0, 0.53)), (0, math.radians(90), 0), mat_basic('FlyRed', '#D63A2F', 0.3), 48, 0.004)
spoke = box('FlySpoke', C_CHAM, (0.035, 0.24, 0.03), PP + V((0.21, 0, 0.53)), mat=m_trim, bev=0.004)
spoke.rotation_mode = 'XYZ'
for o_ in (spoke,):
    o_.rotation_euler = (0, 0, 0); o_.keyframe_insert('rotation_euler', frame=1); o_.keyframe_insert('rotation_euler', frame=300)
    o_.rotation_euler = (math.radians(360 * 6), 0, 0); o_.keyframe_insert('rotation_euler', frame=420)
    o_.rotation_euler = (math.radians(360 * 6 + 360 * 0.12 * (FEND - 420)), 0, 0); o_.keyframe_insert('rotation_euler', frame=FEND)
    set_interp(o_, 'BEZIER')
    for fc in iter_fcurves(o_.animation_data.action):
        fc.keyframe_points[-1].interpolation = 'LINEAR'; fc.keyframe_points[-2].interpolation = 'LINEAR'
hose = bpy.data.curves.new('Hose', 'CURVE'); hose.dimensions = '3D'; hose.bevel_depth = 0.035; hose.bevel_resolution = 4
sp = hose.splines.new('BEZIER'); sp.bezier_points.add(2)
for bp, p in zip(sp.bezier_points, [PP + V((-0.1, -0.1, 0.42)), CC + V((0.25, 0.55, 0.9)), CC + V((0.2, 0.36, 1.3))]):
    bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
ho = OB.new('Hose', hose); C_CHAM.objects.link(ho); hose.materials.append(mat_basic('HoseBlack', '#2B2F36', 0.5))
# logo plate on the stand's -Y face
img = bpy.data.images.load(LOGO); asp = img.size[0] / max(1, img.size[1])
m_logo = bpy.data.materials.new('LogoPlate'); m_logo.use_nodes = True
Nl = m_logo.node_tree.nodes; Ll = m_logo.node_tree.links; Pl = Nl['Principled BSDF']; Pl.inputs['Roughness'].default_value = 0.35
ti = Nl.new('ShaderNodeTexImage'); ti.image = img; ti.extension = 'CLIP'
mx2 = Nl.new('ShaderNodeMix'); mx2.data_type = 'RGBA'; mx2.inputs[6].default_value = (*srgb('#FAFAF7'), 1)
Ll.new(ti.outputs['Alpha'], mx2.inputs['Factor']); Ll.new(ti.outputs['Color'], mx2.inputs[7]); Ll.new(mx2.outputs[2], Pl.inputs['Base Color'])
bpy.ops.mesh.primitive_plane_add(size=1, location=CC + V((0, -0.492, 0.40)), rotation=(math.radians(90), 0, 0))
lg = bpy.context.active_object; lg.name = 'LogoPlate'; link_to(lg, C_CHAM); lg.scale = (0.62, 0.62 / asp, 1)
lg.data.materials.append(m_logo)
box('LogoFrame', C_CHAM, (0.68, 0.016, 0.62 / asp + 0.06), CC + V((0, -0.482, 0.40)), mat=m_steel, bev=0.004)
# vapour puffs (cards of soft white) from the vents at the base during cooling
m_vap = bpy.data.materials.new('Vapour'); m_vap.use_nodes = True; Nv = m_vap.node_tree.nodes; Lv = m_vap.node_tree.links
for n in list(Nv):
    if n.type == 'BSDF_PRINCIPLED': Nv.remove(n)
tcv = Nv.new('ShaderNodeTexCoord'); grad = Nv.new('ShaderNodeTexGradient'); grad.gradient_type = 'SPHERICAL'; Lv.new(tcv.outputs['Object'], grad.inputs[0])
nzv = Nv.new('ShaderNodeTexNoise'); nzv.inputs['Scale'].default_value = 3; Lv.new(tcv.outputs['Object'], nzv.inputs['Vector'])
mul = Nv.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; Lv.new(grad.outputs['Fac'], mul.inputs[0]); Lv.new(nzv.outputs['Fac'], mul.inputs[1])
op = Nv.new('ShaderNodeValue'); op.name = 'Op'; op.outputs[0].default_value = 0.0
mul2 = Nv.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; mul2.use_clamp = True; Lv.new(mul.outputs[0], mul2.inputs[0]); Lv.new(op.outputs[0], mul2.inputs[1])
tr = Nv.new('ShaderNodeBsdfTransparent'); em = Nv.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb('#F2FAFF'), 1); em.inputs['Strength'].default_value = 1.2
mxs = Nv.new('ShaderNodeMixShader'); Lv.new(mul2.outputs[0], mxs.inputs[0]); Lv.new(tr.outputs[0], mxs.inputs[1]); Lv.new(em.outputs[0], mxs.inputs[2])
Lv.new(mxs.outputs[0], Nv['Material Output'].inputs[0])
m_vap.blend_method = 'BLEND' if hasattr(m_vap, 'blend_method') else None
for f, v in ((1, 0), (380, 0), (430, 1.6), (640, 1.6), (720, 0.9), (FEND, 0.9)):
    op.outputs[0].default_value = v; op.outputs[0].keyframe_insert('default_value', frame=f)
for k in range(5):
    a = k / 5 * 2 * math.pi + 0.4
    vc = sphere(f'Vapour_{k}', C_CHAM, 0.18, CC + V((0.55 * math.cos(a), 0.55 * math.sin(a), 0.12)), m_vap, 24)
    vc.visible_shadow = False; show_ranges(vc, [(380, FEND)])
    for f0 in range(380, FEND, 150):
        ph_ = (f0 + k * 30)
        vc.location = CC + V((0.55 * math.cos(a), 0.55 * math.sin(a), 0.10)); vc.scale = (0.6, 0.6, 0.5)
        vc.keyframe_insert('location', frame=ph_); vc.keyframe_insert('scale', frame=ph_)
        vc.location = CC + V((0.75 * math.cos(a), 0.75 * math.sin(a), 0.32)); vc.scale = (1.5, 1.5, 1.0)
        vc.keyframe_insert('location', frame=ph_ + 148); vc.keyframe_insert('scale', frame=ph_ + 148)
    set_interp(vc, 'LINEAR')

# ------------------------------------------------------------------ CONTROL PANEL (MAIN's right) with the big green button
PN = V((0.42, -0.42, 0))
m_panel = mat_basic('PanelGrey', '#3C4A57', 0.4)
box('ConsoleBody', C_LAB, (0.36, 0.55, 0.86), PN + V((0, 0, 0.43)), mat=m_stand, bev=0.02)
top = box('ConsoleTop', C_LAB, (0.40, 0.58, 0.05), PN + V((0, 0, 0.90)), (0, math.radians(18), 0), m_panel, 0.01)
BTN0 = PN + V((-0.06, 0.07, 0.948))
nrm = V((math.sin(math.radians(18)) * -1, 0, math.cos(math.radians(18))))
BTN = BTN0 + nrm * 0.11          # big button on a raised housing, so the pressing hand stays clear of the panel
cyl('ButtonHousing', C_LAB, 0.058, 0.084, BTN0 + nrm * 0.042, (0, math.radians(18), 0), mat=m_steeld, bev=0.004)
btn_base = cyl('ButtonBase', C_LAB, 0.05, 0.01, BTN0 + nrm * 0.088, (0, math.radians(18), 0), mat=m_steel, bev=0.003)
btn = cyl('ButtonGreen', C_LAB, 0.04, 0.05, BTN - nrm * 0.01, (0, math.radians(18), 0), mat=mat_basic('BtnGreen', '#2BD46A', 0.3, emit=0.0, emit_col='#2BFF6A'), bev=0.006)
bm_ = btn.data.materials[0]; bp_ = bm_.node_tree.nodes['Principled BSDF']
for f, v in ((1, 0.3), (20, 0.3), (24, 2.5), (60, 1.2), (FEND, 1.2)):
    bp_.inputs['Emission Strength'].default_value = v; bp_.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
nrm = V((math.sin(math.radians(18)) * -1, 0, math.cos(math.radians(18))))
for f, d in ((1, 0), (19, 0), (23, -0.014), (40, -0.014), (46, 0), (2060, 0), (2100, 0)):
    btn.location = BTN - nrm * 0.01 + nrm * d; btn.keyframe_insert('location', frame=f)
cyl('ButtonRed', C_LAB, 0.028, 0.025, PN + V((-0.02, -0.12, 0.96)), (0, math.radians(18), 0), mat=mat_basic('BtnRed', '#E53935', 0.3), bev=0.004)
for k in range(5):     # status lamps (chase while the pump runs)
    lm = emit(f'Lamp{k}', ['#FFC107', '#00E5FF', '#76FF03', '#FF4081', '#FFC107'][k], 0.5)
    cyl(f'Lamp_{k}', C_LAB, 0.012, 0.012, PN + V((0.07, -0.18 + k * 0.08, 0.93)), (0, math.radians(18), 0), mat=lm, verts=16, bev=0)
    for f0 in range(300, FEND, 40):
        ekey(lm, f0 + k * 8, 0.5); ekey(lm, f0 + k * 8 + 4, 5.0); ekey(lm, f0 + k * 8 + 12, 0.5)
scr = box('PanelScreen', C_LAB, (0.12, 0.16, 0.005), PN + V((0.08, 0.12, 0.93)), (0, math.radians(18), 0), emit('Screen', '#29E0FF', 2.0), 0)

# ------------------------------------------------------------------ BENCH + MICROSCOPE (MAIN's left, used in S10)
BN = V((0.25, 1.55, 0))
ph('metal_office_desk', BN, 0, 1.0, sz=1.15)
MSC = BN + V((0.0, -0.40, 0.91))
micro = ph('industrial_microscope', MSC, 180, 1.25)
ph('clipboard', BN + V((0.55, -0.1, 0.91)), 20, 1.1)
bpy.context.view_layer.update()
_pts = [o.matrix_world @ V(v.co) for o in micro.children_recursive if o.type == 'MESH' for v in o.data.vertices]
EYE = max(_pts, key=lambda p: p.z); print('EYEPIECE_TOP', tuple(round(x, 3) for x in EYE))
ph('retro_multimeter', BN + V((-0.6, 0.05, 0.91)), 40, 1.2)

# ------------------------------------------------------------------ MACRO TRAP STAGE (E2): superconductor disc, coils, sphere, field rings
m_cer = mat_basic('Superconductor', '#5D6873', 0.45)
cyl('ColdPlate', C_MAC, 0.50, 0.22, M + V((0, 0, 0.11)), mat=m_copper, verts=96, bev=0.01)
for k in range(24):
    a = k / 24 * 2 * math.pi
    box(f'Fin_{k}', C_MAC, (0.10, 0.012, 0.18), M + V((0.52 * math.cos(a), 0.52 * math.sin(a), 0.11)), (0, 0, a), m_copper, 0.003)
puck = cyl('SCDisc', C_MAC, 0.38, 0.08, M + V((0, 0, 0.26)), mat=m_cer, verts=96, bev=0.01)
m_rim = emit('DiscRimGlow', '#4FC3F7', 0.0)
torus('DiscRim', C_MAC, 0.385, 0.012, M + V((0, 0, 0.30)), mat=m_rim)
for f, v in ((1, 0), (640, 0), (680, 12), (760, 6), (FEND, 6)): ekey(m_rim, f, v)
# frost speckle on the disc
fdisc = cyl('DiscFrost', C_MAC, 0.36, 0.004, M + V((0, 0, 0.301)), mat=mat_basic('DiscFrostMat', '#EAF6FF', 0.6), verts=96, bev=0)
# 4 coils around (copper windings on dark cores, glowing tips in a chase)
COILS = []
for k in range(4):
    a = k / 4 * 2 * math.pi + math.radians(45)
    p = M + V((0.78 * math.cos(a), 0.78 * math.sin(a), 0.55))
    core = cyl(f'CoilCore_{k}', C_MAC, 0.07, 0.42, p, (0, math.radians(90), a), mat=m_steeld, verts=32)
    wm = mat_basic(f'CoilWind_{k}', '#D9822B', 0.3, 1.0)
    wnd = cyl(f'CoilWind_{k}', C_MAC, 0.13, 0.26, p, (0, math.radians(90), a), mat=wm, verts=64, bev=0.01)
    wv = wm.node_tree.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 40; wv.wave_type = 'RINGS'
    tcw = wm.node_tree.nodes.new('ShaderNodeTexCoord'); wm.node_tree.links.new(tcw.outputs['Object'], wv.inputs['Vector'])
    bmw = wm.node_tree.nodes.new('ShaderNodeBump'); bmw.inputs['Strength'].default_value = 0.4
    wm.node_tree.links.new(wv.outputs['Fac'], bmw.inputs['Height']); wm.node_tree.links.new(bmw.outputs['Normal'], wm.node_tree.nodes['Principled BSDF'].inputs['Normal'])
    gm = emit(f'CoilGlow_{k}', '#FF4FD8' if k % 2 else '#4FE3FF', 0.0)
    tip = cyl(f'CoilTip_{k}', C_MAC, 0.072, 0.02, M + V((0.56 * math.cos(a), 0.56 * math.sin(a), 0.55)), (0, math.radians(90), a), mat=gm, verts=32, bev=0)
    COILS.append(gm)
    ekey(gm, 1, 0); ekey(gm, 760, 0)
    for f0 in range(770, FEND, 24):
        ekey(gm, f0 + k * 6, 0.8); ekey(gm, f0 + k * 6 + 4, 14); ekey(gm, f0 + k * 6 + 14, 0.8)
# the sphere (gold, with a dark-red stripe band + white marker dots so the spin reads), on a spin pivot
SPH_R = 0.10
m_ball = bpy.data.materials.new('MagBall'); m_ball.use_nodes = True
Nb = m_ball.node_tree.nodes; Lb = m_ball.node_tree.links; Pb = Nb['Principled BSDF']
Pb.inputs['Metallic'].default_value = 1.0; Pb.inputs['Roughness'].default_value = 0.30
tcb = Nb.new('ShaderNodeTexCoord'); sb = Nb.new('ShaderNodeSeparateXYZ'); Lb.new(tcb.outputs['Object'], sb.inputs[0])
at = Nb.new('ShaderNodeMath'); at.operation = 'ARCTAN2'; Lb.new(sb.outputs['Y'], at.inputs[0]); Lb.new(sb.outputs['X'], at.inputs[1])
sn = Nb.new('ShaderNodeMath'); sn.operation = 'SINE'; mul3 = Nb.new('ShaderNodeMath'); mul3.operation = 'MULTIPLY'; mul3.inputs[1].default_value = 3
Lb.new(at.outputs[0], mul3.inputs[0]); Lb.new(mul3.outputs[0], sn.inputs[0])
stripe = Nb.new('ShaderNodeMapRange'); stripe.inputs['From Min'].default_value = 0.3; stripe.inputs['From Max'].default_value = 0.45
Lb.new(sn.outputs[0], stripe.inputs['Value'])
blur = Nb.new('ShaderNodeValue'); blur.name = 'Blur'; blur.outputs[0].default_value = 0.0
mixs = Nb.new('ShaderNodeMix'); mixs.data_type = 'FLOAT'; Lb.new(blur.outputs[0], mixs.inputs['Factor']); Lb.new(stripe.outputs['Result'], mixs.inputs[2]); mixs.inputs[3].default_value = 0.35
band = Nb.new('ShaderNodeMapRange'); band.inputs['From Min'].default_value = 0.035; band.inputs['From Max'].default_value = 0.03   # |z| < 0.03 -> band
absz = Nb.new('ShaderNodeMath'); absz.operation = 'ABSOLUTE'; Lb.new(sb.outputs['Z'], absz.inputs[0]); Lb.new(absz.outputs[0], band.inputs['Value'])
bm2 = Nb.new('ShaderNodeMath'); bm2.operation = 'MULTIPLY'; Lb.new(band.outputs['Result'], bm2.inputs[0]); Lb.new(mixs.outputs[0], bm2.inputs[1])
cola = Nb.new('ShaderNodeMix'); cola.data_type = 'RGBA'; cola.inputs[6].default_value = (*srgb('#FFB21C'), 1); cola.inputs[7].default_value = (*srgb('#C62828'), 1)
Lb.new(bm2.outputs[0], cola.inputs['Factor']); Lb.new(cola.outputs[2], Pb.inputs['Base Color'])
# polar stripes (meridians) on the upper/lower caps too, so the turn reads from above
mer = Nb.new('ShaderNodeMapRange'); mer.inputs['From Min'].default_value = 0.85; mer.inputs['From Max'].default_value = 0.95
Lb.new(sn.outputs[0], mer.inputs['Value'])
merb = Nb.new('ShaderNodeMix'); merb.data_type = 'FLOAT'; Lb.new(blur.outputs[0], merb.inputs['Factor']); Lb.new(mer.outputs['Result'], merb.inputs[2]); merb.inputs[3].default_value = 0.0
emw = Nb.new('ShaderNodeMath'); emw.operation = 'MULTIPLY'; emw.inputs[1].default_value = 1.2; Lb.new(merb.outputs[0], emw.inputs[0])
Pb.inputs['Emission Color'].default_value = (*srgb('#FFF3C4'), 1); Lb.new(emw.outputs[0], Pb.inputs['Emission Strength'])
def blur_key(f, v):
    blur.outputs[0].default_value = v; blur.outputs[0].keyframe_insert('default_value', frame=f)
blur_key(1, 0); blur_key(930, 0); blur_key(990, 1.0); blur_key(FEND, 1.0)
spiv = OB.new('SpherePivot', None); C_MAC.objects.link(spiv)
ball = sphere('MagSphere', C_MAC, SPH_R, (0, 0, 0), m_ball, 96); ball.parent = spiv
# lift: sits on a thin needle above the disc, needle lowers, sphere rises and hovers with a lit gap (never touches)
spiv.location = M + V((0, 0, 0.42)); spiv.keyframe_insert('location', frame=1); spiv.keyframe_insert('location', frame=620)
spiv.location = M + V((0, 0, 0.47)); spiv.keyframe_insert('location', frame=700)
for f in range(730, FEND, 60):          # gentle hover bob
    spiv.location = M + V((0, 0, 0.47 + 0.006 * math.sin(f / 23))); spiv.keyframe_insert('location', frame=f)
mn_ = cyl('LiftNeedle', C_MAC, 0.006, 0.16, M + V((0, 0, 0.30)), mat=m_steeld, verts=12, bev=0)
mn_.location = M + V((0, 0, 0.30 + 0.04)); mn_.keyframe_insert('location', frame=1); mn_.keyframe_insert('location', frame=625)
mn_.location = M + V((0, 0, 0.30 - 0.10)); mn_.keyframe_insert('location', frame=690)
show_ranges(mn_, [(1, 690)])
# spin: starts on "spin" (f866), accelerates; the stripe streaks out (Blur) as it gets fast
spiv.rotation_mode = 'XYZ'; ang = 0.0; vel = 0.0
for f in range(1, FEND + 1):
    if f >= 860: vel = min(0.9, vel + 0.0045 * (1 + (f - 860) / 40))
    ang += vel
    if f % 2 == 1 or f == FEND:
        spiv.rotation_euler = (0, 0, ang); spiv.keyframe_insert('rotation_euler', frame=f)
set_interp(spiv, 'LINEAR')
# lit gap under the sphere (cyan sliver = "nothing touches")
gapm = emit('GapGlow', '#7FF7FF', 0.0)
gap = cyl('GapLight', C_MAC, 0.09, 0.002, M + V((0, 0, 0.305)), mat=gapm, verts=64, bev=0)
for f, v in ((1, 0), (690, 0), (720, 4), (950, 4), (990, 14), (1060, 8), (FEND, 6)): ekey(gapm, f, v)
# field rings (3 tilted loops) fade in on "rotating magnetic field" and spin around the sphere
FR = []
for k, (col, tilt) in enumerate((('#4FE3FF', 70), ('#FF4FD8', 50), ('#FFD54F', 85))):
    fm = emit(f'FieldRing{k}', col, 0.0)
    piv = OB.new(f'FieldPiv_{k}', None); C_MAC.objects.link(piv); piv.location = M + V((0, 0, 0.47)); piv.rotation_mode = 'XYZ'
    rg = torus(f'FieldRing_{k}', C_MAC, 0.20 + k * 0.05, 0.004, (0, 0, 0), (math.radians(tilt), 0, k * 1.1), fm); rg.parent = piv
    for f, v in ((1, 0), (760, 0), (800, 10), (1824, 8), (1825, 0), (FEND, 0)): ekey(fm, f, v)
    for f in (1, FEND):
        piv.rotation_euler = (0, 0, (f - 760) * 0.05 * (1 + 0.3 * k)); piv.keyframe_insert('rotation_euler', frame=f)
    set_interp(piv, 'LINEAR'); FR.append(rg)
# speed streak rings hugging the equator (appear as it blurs)
for k in range(3):
    sm = emit(f'Streak{k}', '#FFF1B8', 0.0)
    st = torus(f'Streak_{k}', C_MAC, SPH_R + 0.012 + k * 0.012, 0.0025, M + V((0, 0, 0.47 + (k - 1) * 0.02)), mat=sm)
    st.parent = spiv; st.matrix_parent_inverse = spiv.matrix_world.inverted()
    for f, v in ((1, 0), (950, 0), (1000, 6 - k), (FEND, 5 - k)): ekey(sm, f, v)
# floating dust motes in the macro stage (depth, never empty)
m_mote = emit('Mote', '#FFFFFF', 3.0)
for k in range(40):
    p = M + V((random.uniform(-1.6, 1.6), random.uniform(-1.2, 1.8), random.uniform(0.1, 1.4)))
    if (p - (M + V((0, 0, 0.47)))).length < 0.4: continue
    mo = sphere(f'Mote_{k}', C_MAC, random.uniform(0.004, 0.009), p, m_mote, 12)
    mo.keyframe_insert('location', frame=1); mo.location = p + V((random.uniform(-.1, .1), random.uniform(-.1, .1), 0.15)); mo.keyframe_insert('location', frame=FEND)
    set_interp(mo, 'LINEAR')
# sound-wave rings (S11): white-cyan rings expanding from the equator on the beat
for k in range(6):
    f0 = 1880 + k * 22
    wm2 = emit(f'Wave{k}', '#E0FFFF', 0.0)
    wr = torus(f'SoundWave_{k}', C_MAC, 0.15, 0.006, M + V((0, 0, 0.47)), mat=wm2)
    skey(wr, 1, 0.8); skey(wr, f0, 0.8); skey(wr, f0 + 50, 6.0)
    for f, v in ((1, 0), (f0, 0), (f0 + 3, 10), (f0 + 50, 0)): ekey(wm2, f, v)
    set_interp(wr, 'LINEAR')
# marker dot riding the equator (S11)
mk = sphere('MarkerDot', C_MAC, 0.012, (SPH_R + 0.004, 0, 0), emit('Marker', '#FFFFFF', 12), 16)
mkp = OB.new('MarkerPiv', None); C_MAC.objects.link(mkp); mkp.location = M + V((0, 0, 0.47)); mk.parent = mkp; mkp.rotation_mode = 'XYZ'
for f in (1, FEND):
    mkp.rotation_euler = (0, 0, (f - 1830) * 0.09); mkp.keyframe_insert('rotation_euler', frame=f)
set_interp(mkp, 'LINEAR'); show_ranges(mk, [(1830, 1990)])
# backdrop: big soft disc floor (light aqua) under the trap so the stage is never floating in nothing
bpy.ops.mesh.primitive_circle_add(vertices=96, radius=22, fill_type='NGON', location=M)
sf = bpy.context.active_object; sf.name = 'StageFloor'; link_to(sf, C_MAC); sf.data.materials.append(mat_basic('StageFloor', '#6FD3F2', 0.45))

# ------------------------------------------------------------------ HAIR STAGE (E3): hair strand next to the sphere, same width
m_hair = bpy.data.materials.new('HairStrand'); m_hair.use_nodes = True
Nh = m_hair.node_tree.nodes; Lh = m_hair.node_tree.links; Ph = Nh['Principled BSDF']
Ph.inputs['Base Color'].default_value = (*srgb('#6B4329'), 1); Ph.inputs['Roughness'].default_value = 0.35; Ph.inputs['Coat Weight'].default_value = 0.3
tch = Nh.new('ShaderNodeTexCoord'); wvh = Nh.new('ShaderNodeTexWave'); wvh.wave_type = 'BANDS'; wvh.bands_direction = 'X'
wvh.inputs['Scale'].default_value = 9; wvh.inputs['Distortion'].default_value = 1.5; wvh.wave_profile = 'SAW'
Lh.new(tch.outputs['Object'], wvh.inputs['Vector'])
bmh = Nh.new('ShaderNodeBump'); bmh.inputs['Strength'].default_value = 0.6; Lh.new(wvh.outputs['Fac'], bmh.inputs['Height']); Lh.new(bmh.outputs['Normal'], Ph.inputs['Normal'])
hc = bpy.data.curves.new('Hair', 'CURVE'); hc.dimensions = '3D'; hc.bevel_depth = SPH_R; hc.bevel_resolution = 8
sp = hc.splines.new('BEZIER'); pts = [MH + V((-3.0, 0.25, 0.32)), MH + V((-1.2, 0.05, 0.30)), MH + V((0.0, 0.14, 0.31)), MH + V((0.9, 0.35, 0.30))]
sp.bezier_points.add(len(pts) - 1)
for bp, p, rad in zip(sp.bezier_points, pts, (1.0, 1.0, 1.0, 0.25)):
    bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'; bp.radius = rad
ho2 = OB.new('HairStrand', hc); C_MAC.objects.link(ho2); hc.materials.append(m_hair)
sphere('HairRoot', C_MAC, SPH_R * 1.45, MH + V((-3.0, 0.25, 0.32)), m_hair, 48)
hball = sphere('HairBall', C_MAC, SPH_R, MH + V((-0.3, -0.135, 0.31)), m_ball, 96)
bpy.ops.mesh.primitive_circle_add(vertices=96, radius=22, fill_type='NGON', location=MH)
link_to(bpy.context.active_object, C_MAC).data.materials.append(OB['StageFloor'].data.materials[0])
slide = box('GlassSlide', C_MAC, (5.0, 1.6, 0.06), MH + V((-0.8, 0, 0.18)), mat=mat_basic('SlideBlue', '#A9E7FF', 0.15), bev=0.02)
ring('HL_HairBall', MH + V((-0.3, -0.135, 0.31)), (0, 0, 0), SPH_R * 1.5, '#FF8A1A', 150, 236, C_MAC)
for k in range(30):
    p = MH + V((random.uniform(-2.5, 1.5), random.uniform(-1.0, 1.4), random.uniform(0.3, 1.3)))
    mo = sphere(f'HMote_{k}', C_MAC, random.uniform(0.004, 0.008), p, m_mote, 12)

# ------------------------------------------------------------------ CHARACTER: MAIN as the lead scientist
with bpy.data.libraries.load(RIG, link=False) as (src, dst):
    dst.collections = ['Grafter']
gc = bpy.data.collections['Grafter']; C_CHR.children.link(gc)
for o in list(gc.all_objects):
    if o.animation_data: o.animation_data_clear()
    if o.type == 'MESH' and o.data.shape_keys and o.data.shape_keys.animation_data: o.data.shape_keys.animation_data_clear()
rig = OB['Main_Rig']; mbody = OB['Main_Body']; GROOT = OB['Grafter_ROOT']
# v202 (director): hair rendered silver-grey under the bright aqua light -> darker, warmer, less sheen (dark hair on model)
_hm = bpy.data.materials['Main_Hair']; _hn = _hm.node_tree.nodes; _hl = _hm.node_tree.links
_hn['Map Range.001'].inputs['To Min'].default_value = 0.30; _hn['Map Range.001'].inputs['To Max'].default_value = 0.42
_hn['Map Range'].inputs['To Min'].default_value = 0.45; _hn['Map Range'].inputs['To Max'].default_value = 0.72
_tint = _hn.new('ShaderNodeMix'); _tint.data_type = 'RGBA'; _tint.blend_type = 'MIX'; _tint.inputs['Factor'].default_value = 0.82
_tint.inputs[7].default_value = (*srgb('#1C120C'), 1)
_pb = _hn['Principled BSDF']; _src = _pb.inputs['Base Color'].links[0].from_socket
_hl.new(_src, _tint.inputs[6]); _hl.new(_tint.outputs[2], _pb.inputs['Base Color'])
_pb.inputs['Specular IOR Level'].default_value = 0.25; _pb.inputs['Sheen Weight'].default_value = 0.0  # sheen 0.35 washed it grey
for nm in ('IK_L', 'IK_R', 'Pole_L', 'Pole_R'):
    if nm in OB:
        o = OB[nm]
        if o.animation_data: o.animation_data_clear()
P = 'mixamorig:'
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
# re-use the rig's own IK targets (already wired: ForeArm IK + Hand copy-rot)
T = {}
for s, S in (('R', 'Right'), ('L', 'Left')):
    tgt = OB['IK_' + s]; pole = OB['Pole_' + s]
    for o in (tgt, pole):
        if o.name not in C_CHR.objects: C_CHR.objects.link(o)
        o.parent = GROOT
    ik = rig.pose.bones[P + S + 'ForeArm'].constraints['IK']; cr_ = rig.pose.bones[P + S + 'Hand'].constraints['HandRot']
    T[s] = (tgt, pole, ik, cr_)
def key_ik(side, f, loc, rot=(0, 0, 0), pole=None, infl=1.0, rinfl=0.0):
    tgt, po, ik, cr_ = T[side]
    tgt.location = loc; tgt.rotation_euler = Euler([math.radians(a) for a in rot]); tgt.keyframe_insert('location', frame=f); tgt.keyframe_insert('rotation_euler', frame=f)
    if pole is None: pole = (-0.35, -0.55 if side == 'R' else 0.55, 1.0)
    po.location = pole; po.keyframe_insert('location', frame=f)
    ik.influence = infl; ik.keyframe_insert('influence', frame=f); cr_.influence = rinfl; cr_.keyframe_insert('influence', frame=f)
REL = {'R': (0.04, -0.26, 0.88), 'L': (0.04, 0.26, 0.88)}
def relaxed(side, f): key_ik(side, f, REL[side])
def kp(f, pose):
    for bn, e in pose.items():
        pb = rig.pose.bones[P + bn]; pb.rotation_quaternion = Euler([math.radians(a) for a in e]).to_quaternion(); pb.keyframe_insert('rotation_quaternion', frame=f)
# root positions: P1 at the console (S1-S9, S12), P2 at the microscope bench (S10). Jumps are hidden by the macro/whip set-ups.
P1 = (0.0, 0.0, 0.0); P2 = (BN.x - 0.02, BN.y - 0.75, 90.0)
def root_at(f, p):
    GROOT.location = (p[0], p[1], 0); GROOT.rotation_euler = (0, 0, math.radians(p[2]))
    GROOT.keyframe_insert('location', frame=f); GROOT.keyframe_insert('rotation_euler', frame=f)
root_at(1, P1); root_at(1606, P2); root_at(1991, P1)
for fc in iter_fcurves(GROOT.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
# hand targets in ROOT space (facing +X). Button in root space at P1 = world.
BTN_W = BTN + nrm * 0.03
PRESS_UP = BTN_W + V((-0.09, 0.0, 0.19)); PRESS = BTN_W + V((-0.140, -0.035, 0.032))
# --- S1 (1-122): hand already high over the button at f1 (hook mid-action), slams on f20, lifts f50-80
key_ik('R', 1, PRESS_UP + V((-0.02, 0, 0.08))); key_ik('R', 14, PRESS_UP); key_ik('R', 21, PRESS); key_ik('R', 40, PRESS)
key_ik('R', 60, PRESS_UP + V((-0.05, -0.02, 0.0))); relaxed('R', 95)
relaxed('L', 1)
CH.grip(rig, 1, 'R', 'point'); CH.grip(rig, 60, 'R', 'point'); CH.grip(rig, 95, 'R', 'relaxed'); CH.grip(rig, 1, 'L', 'relaxed')
NEUT = {'Spine': (0, 0, 0), 'Spine1': (0, 0, 0), 'Spine2': (0, 0, 0), 'Neck': (0, 0, 0), 'Head': (0, 0, 0)}
def body_pose(f, sp=(0, 0, 0), nk=(0, 0, 0), hd=(0, 0, 0)):
    kp(f, {'Spine': sp, 'Spine1': sp, 'Spine2': (sp[0] * 0.5, sp[1] * 0.5, sp[2] * 0.5), 'Neck': nk, 'Head': hd})
# head looks: (x = nod, y = turn, z = tilt) are verified in test renders
body_pose(1, (0, 0, 0), (0, 0, 0), (0, -10, 0)); body_pose(30, (0, 0, 0), (0, -5, 0), (0, -12, 0)); body_pose(80, (0, 0, 0), (0, 5, 0), (0, 8, 0))
body_pose(122, (0, 0, 0), (0, 4, 0), (0, 10, 0))
# --- S3 (237-357): satisfied nod while the chamber seals
body_pose(240, (0, 0, 0), (0, 4, 0), (0, 10, 0)); body_pose(262, (0, 0, 0), (0, 4, 0), (8, 10, 0)); body_pose(280, (0, 0, 0), (0, 2, 0), (0, 6, 0))
relaxed('R', 240); relaxed('L', 240)
# --- S4 (358-592): shiver at the cold, looks up at the -269 number (above the chamber)
for f in range(400, 480, 8):
    kp(f, {'LeftShoulder': (0, 0, 3 if (f // 8) % 2 else -3), 'RightShoulder': (0, 0, -3 if (f // 8) % 2 else 3)})
kp(488, {'LeftShoulder': (0, 0, 0), 'RightShoulder': (0, 0, 0)})
body_pose(420, (0, 0, 0), (0, 4, 0), (0, 8, 0)); body_pose(470, (0, 0, 0), (-8, 4, 0), (-10, 8, 0)); body_pose(592, (0, 0, 0), (-8, 4, 0), (-10, 6, 0))
# --- S8 (1069-1303): looks up at the RPM counter, points at it, then awe
body_pose(1069, (0, 0, 0), (-8, 4, 0), (-12, 8, 0)); body_pose(1150, (0, 0, 0), (-8, 0, 0), (-12, 2, 0)); body_pose(1200, (0, 0, 0), (-8, 8, 0), (-14, 12, 0))
body_pose(1250, (0, 0, 0), (-8, 6, 0), (-14, 10, 0)); body_pose(1268, (-5, 0, 0), (-10, 6, 0), (-16, 10, 0))      # leans back as it locks
for k_, f_ in enumerate(range(1276, 1300, 8)): body_pose(f_, (-4, 0, 0), (-6, 4 + (8 if k_ % 2 else -8), 0), (-8, 6 + (10 if k_ % 2 else -10), 0))   # head shake: unbelievable
body_pose(1303, (0, 0, 0), (-6, 4, 0), (-8, 6, 0))
kp(1250, {'LeftShoulder': (0, 0, 0), 'RightShoulder': (0, 0, 0)}); kp(1266, {'LeftShoulder': (0, 0, 6), 'RightShoulder': (0, 0, -6)}); kp(1290, {'LeftShoulder': (0, 0, 0), 'RightShoulder': (0, 0, 0)})
relaxed('R', 1069); relaxed('R', 1250)
CH.grip(rig, 1069, 'R', 'relaxed')
relaxed('L', 1069)
# --- S9 (1304-1605): one finger up for "one second", follows the sweep ring with his head
relaxed('R', 1304); relaxed('R', 1460); key_ik('R', 1495, (0.30, -0.24, 1.42), pole=(-0.2, -0.7, 0.9)); key_ik('R', 1560, (0.31, -0.23, 1.44), pole=(-0.2, -0.7, 0.9)); relaxed('R', 1600)
CH.grip(rig, 1304, 'R', 'relaxed'); CH.grip(rig, 1470, 'R', 'relaxed'); CH.grip(rig, 1492, 'R', 'point'); CH.grip(rig, 1565, 'R', 'point'); CH.grip(rig, 1595, 'R', 'relaxed')
body_pose(1304, (0, 0, 0), (-4, 4, 0), (-6, 6, 0)); body_pose(1335, (-3, -7, 0), (-8, -6, 0), (-12, -10, 0)); body_pose(1362, (2, 5, 0), (-2, 6, 0), (6, 10, 0))
body_pose(1390, (-4, -6, 0), (-6, -4, 0), (-10, -8, 0)); body_pose(1415, (1, 6, 0), (-4, 8, 0), (-6, 12, 0)); body_pose(1440, (-2, 0, 0), (-8, 4, 0), (-12, 6, 0))
kp(1370, {'LeftShoulder': (0, 0, 0), 'RightShoulder': (0, 0, 0)}); kp(1387, {'LeftShoulder': (0, 0, 6), 'RightShoulder': (0, 0, -6)}); kp(1410, {'LeftShoulder': (0, 0, 0), 'RightShoulder': (0, 0, 0)}); body_pose(1500, (0, 0, 0), (-6, 0, 0), (-8, 2, 0)); body_pose(1600, (0, 0, 0), (-4, 6, 0), (-6, 8, 0))
# --- S10 (1606-1823) at P2 facing the bench: bends to the eyepiece, palms flat on the desk either side
DESK_Z = 0.91
relaxed('R', 1606); relaxed('L', 1606); body_pose(1606, (0, 0, 0), (0, 0, 0), (0, 0, 0))
body_pose(1680, (12, 0, 0), (4, 0, 0), (16, 0, 0)); body_pose(1823, (12.5, 0, 0), (4, 0, 0), (17, 0, 0))
key_ik('R', 1680, (0.36, -0.27, DESK_Z + 0.05), pole=(0.0, -0.8, 1.2)); key_ik('R', 1823, (0.36, -0.27, DESK_Z + 0.05), pole=(0.0, -0.8, 1.2))
key_ik('L', 1680, (0.36, 0.27, DESK_Z + 0.05), pole=(0.0, 0.8, 1.2)); key_ik('L', 1823, (0.36, 0.27, DESK_Z + 0.05), pole=(0.0, 0.8, 1.2))
CH.grip(rig, 1606, 'R', 'relaxed'); CH.grip(rig, 1606, 'L', 'relaxed'); CH.grip(rig, 1680, 'R', 'flat'); CH.grip(rig, 1680, 'L', 'flat')
CH.grip(rig, 1823, 'R', 'flat'); CH.grip(rig, 1823, 'L', 'flat')
# --- S12 (1991-2100) back at P1: grins at the camera, hand rises toward the button again
body_pose(1991, (0, 0, 0), (0, -10, 0), (0, -18, 0)); body_pose(2015, (0, 0, 0), (4, -12, 0), (10, -20, 0)); body_pose(2035, (0, 0, 0), (0, -12, 0), (-2, -20, 0)); body_pose(2070, (0, 0, 0), (0, 2, 0), (0, 6, 0)); body_pose(2100, (0, 0, 0), (0, 4, 0), (0, 10, 0))
relaxed('R', 1991); relaxed('L', 1991); relaxed('R', 2040); key_ik("R", 2070, (0.10, -0.30, 1.08)); key_ik('R', 2100, PRESS_UP + V((-0.06, -0.04, 0.06)))
CH.grip(rig, 1991, 'R', 'relaxed'); CH.grip(rig, 1991, 'L', 'relaxed'); CH.grip(rig, 2060, 'R', 'relaxed'); CH.grip(rig, 2100, 'R', 'flat')
# breathing on the chest all film long
for f in range(1, FEND + 1, 45):
    kp(f, {'Spine2': (1.5 if (f // 45) % 2 else -0.5, 0, 0)}) if False else None
# face beats (expression change about every 0.3-0.6 s on key words)
CH.face_beats(mbody, [
    (1, 'determined', 6), (22, 'focus', 8), (60, 'aha', 10), (100, 'awe_smile', 12),
    (237, 'knowing', 10), (262, 'halfsmile', 10), (300, 'proud', 12),
    (358, 'focus', 10), (400, 'effort', 8), (440, 'aha', 10), (500, 'awe', 10), (540, 'awe_smile', 12),
    (1069, 'focus', 8), (1105, 'aha', 10), (1165, 'awe', 10), (1230, 'awe_smile', 10), (1262, 'proud_peak', 10),
    (1304, 'knowing', 10), (1340, 'aha', 10), (1390, 'awe', 10), (1450, 'halfsmile', 10), (1500, 'determined', 10), (1560, 'proud', 12),
    (1606, 'concentrate', 10), (1660, 'focus', 10), (1716, 'squint', 10), (1776, 'aha', 8),
    (1991, 'proud', 8), (2010, 'proud_peak', 10), (2060, 'warm', 12)], FEND)
CH.blinks(mbody, [70, 160, 330, 470, 560, 1150, 1290, 1380, 1480, 1590, 1640, 1700, 2030, 2085])
# face key + rim lights travelling with him
key_l = OB.new('FaceKey', bpy.data.lights.new('FaceKey', 'AREA')); C_LT.objects.link(key_l); key_l.data.size = 0.9
key_l.data.color = srgb('#FFE9D2'); key_l.data.energy = 30; key_l.parent = GROOT; key_l.location = (1.2, -0.9, 2.2)
key_l.rotation_euler = (V((0.1, 0, 1.6)) - V((1.2, -0.9, 2.2))).to_track_quat('-Z', 'Y').to_euler()
rim_l = OB.new('FaceRim', bpy.data.lights.new('FaceRim', 'AREA')); C_LT.objects.link(rim_l); rim_l.data.size = 0.6
rim_l.data.color = srgb('#BFEFFF'); rim_l.data.energy = 25; rim_l.parent = GROOT; rim_l.location = (-1.1, 0.9, 2.1)
rim_l.rotation_euler = (V((0.0, 0, 1.6)) - V((-1.1, 0.9, 2.1))).to_track_quat('-Z', 'Y').to_euler()

# ------------------------------------------------------------------ HOLOGRAMS (in-world numbers above the chamber)
font = bpy.data.fonts.load(FONT)
def holo_text(name, txt, loc, size, col='#7FF3FF', rot=(90, 0, 25), strength=6, c_=None):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = txt; cu.font = font; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.extrude = size * 0.04; o = OB.new(name, cu); (c_ or C_HOL).objects.link(o); o.location = loc
    o.rotation_euler = [math.radians(a) for a in rot]; cu.materials.append(emit('M_' + name, col, strength)); return o
def counter(prefix, values, fmt, loc, size, f0, f1, f_hold_end, col='#7FF3FF', rot=(90, 0, 25)):
    n = len(values); objs = []
    for i, v in enumerate(values):
        a = round(f0 + (f1 - f0) * i / max(1, n - 1)); b = round(f0 + (f1 - f0) * (i + 1) / max(1, n - 1)) - 1 if i < n - 1 else f_hold_end
        o = holo_text(f'{prefix}_{i:03d}', fmt(v), loc, size, col, rot); show_ranges(o, [(a, b)]); objs.append(o)
    return objs
def holo_panel(name, loc, w, h, f_in, f_out, rot=(90, 0, 25), col='#29B6F6'):
    o = box(name, C_HOL, (w, 0.004, h), loc, (math.radians(rot[0] - 90), 0, math.radians(rot[2])), emit('M_' + name, '#0AA8E8', 1.5, 0.45), 0)
    pop(o, f_in, f_out, 1.0, 1.1, 10); show_ranges(o, [(f_in, f_out)])
    nb = V((math.sin(math.radians(rot[2])), -math.cos(math.radians(rot[2])), 0)) * -0.006
    ax = V((math.cos(math.radians(rot[2])), math.sin(math.radians(rot[2])), 0))
    em_ = emit('M_' + name + 'B', '#BFF8FF', 6.0)
    for k_, (off, sz) in enumerate(((ax * 0 + V((0, 0, h / 2)), (w + 0.02, 0.006, 0.012)), (V((0, 0, -h / 2)), (w + 0.02, 0.006, 0.012)),
                                    (ax * (w / 2), (0.012, 0.006, h + 0.02)), (ax * (-w / 2), (0.012, 0.006, h + 0.02)))):
        fr_ = box(f'{name}_Edge{k_}', C_HOL, sz, loc + nb + off, (0, 0, math.radians(rot[2])), em_, 0)
        pop(fr_, f_in, f_out, 1.0, 1.1, 10); show_ranges(fr_, [(f_in, f_out)])
    return o
# S1: round magnifier hologram above the slot, the gold sphere big inside (f60-~140)
MG = CC + V((-0.62, -0.25, 1.38))
mgr = torus('MagnifierRing', C_HOL, 0.16, 0.008, MG, (math.radians(90), 0, math.radians(-30)), emit('MagRing', '#7FF3FF', 8))
pop(mgr, 64, 150, 1.0, 1.2, 10); show_ranges(mgr, [(64, 150)])
mgd = cyl('MagnifierDisc', C_HOL, 0.155, 0.002, MG, (math.radians(90), 0, math.radians(-30)), mat=emit('MagDisc', '#C8FAFF', 1.2, 0.35), bev=0)
pop(mgd, 64, 150, 1.0, 1.2, 10); show_ranges(mgd, [(64, 150)])
mgs = sphere('MagnifierSphere', C_HOL, 0.055, MG + V((0.01, 0.02, 0)), m_ball, 48); pop(mgs, 70, 150, 1.0, 1.3, 10); show_ranges(mgs, [(70, 150)])
ring('HL_Glint', SL + V((0.0, 0, 0.04)), (0, math.radians(90), 0), 0.05, '#FF8A1A', 70, 125)
# S3: highlight ring on the chamber at "vacuum chamber"
ring('HL_Chamber', CC + V((0, 0, 1.13)), (0, 0, 0), 0.52, '#FF8A1A', 282, 350, r=0.01)
# S4: -269 degC countdown (20 -> -269) above the chamber
TP = CC + V((0, -0.30, 2.08))
temps = [20 - (289) * (1 - (1 - i / 34) ** 2) for i in range(35)]
temps[-1] = -269
holo_panel('TempPanel', TP + V((0, 0.02, 0)), 0.78, 0.26, 405, 600)
counter('Temp', temps, lambda v: f'{int(round(v))}°C', TP, 0.16, 425, 527, 600, '#9FF6FF')
ring('HL_Temp', TP, (math.radians(90), 0, math.radians(25)), 0.5, '#FF8A1A', 527, 590, r=0.008)
# S5/S6 highlight rings in the macro: disc on "superconductor", coils/rings on "magnetic field"
ring('HL_Disc', M + V((0, 0, 0.31)), (0, 0, 0), 0.46, '#FF8A1A', 668, 740, C_MAC, 0.01)
ring('HL_Field', M + V((0, 0, 0.47)), (math.radians(90), 0, 0), 0.46, '#FF8A1A', 786, 850, C_MAC, 0.008)
ring('HL_Spin', M + V((0, 0, 0.47)), (0, 0, 0), 0.17, '#FF8A1A', 862, 920, C_MAC, 0.006)
ring('HL_Gap', M + V((0, 0, 0.33)), (0, 0, 0), 0.13, '#FF8A1A', 972, 1040, C_MAC, 0.005)
# S8: RPM counter rolls to 138,000,000 and locks with a pulse
RP = CC + V((0, -0.30, 2.10))
holo_panel('RPMPanel', RP + V((0, 0.02, 0)), 1.30, 0.44, 1085, 1303)
rpm = [138e6 * (1 - (1 - i / 50) ** 3) for i in range(51)]; rpm[-1] = 138e6
counter('RPM', rpm, lambda v: f'{int(round(v, -3 if v > 1e4 else 0)):,}', RP + V((0, 0, 0.04)), 0.16, 1100, 1255, 1303, '#9FF6FF')
holo_text('RPM_unit', 'RPM', RP + V((0, 0, -0.13)), 0.09, '#FFD54F'); show_ranges(OB['RPM_unit'], [(1100, 1303)])
ring('HL_RPM', RP, (math.radians(90), 0, math.radians(25)), 0.75, '#FF8A1A', 1255, 1303, r=0.009)
# S9: 2,300,000 / s + a one-second sweep ring around the viewport
SP = CC + V((0, -0.30, 2.08))
holo_panel('PerSecPanel', SP + V((0, 0.02, 0)), 0.98, 0.30, 1330, 1605)
ps = holo_text('PerSec', '2,300,000 / s', SP, 0.11, '#9FF6FF'); pop(ps, 1335, None, 1.0, 1.25, 10); show_ranges(ps, [(1335, 1605)])
swc = bpy.data.curves.new('Sweep', 'CURVE'); swc.dimensions = '3D'; swc.bevel_depth = 0.012
spl = swc.splines.new('POLY'); npt = 64; spl.points.add(npt)
for i in range(npt + 1):
    a = math.pi / 2 - i / npt * 2 * math.pi; spl.points[i].co = (0.26 * math.cos(a), 0, 0.26 * math.sin(a), 1)
sw = OB.new('SweepRing', swc); C_HOL.objects.link(sw); sw.location = VP + V((0, -0.04, 0)); swc.materials.append(emit('SweepM', '#FFD54F', 10))
for f, v in ((1, 0), (1500, 0), (1560, 1.0)):
    swc.bevel_factor_end = v; swc.keyframe_insert('bevel_factor_end', frame=f)
show_ranges(sw, [(1495, 1605)])
torus('SweepTrack', C_HOL, 0.26, 0.004, VP + V((0, -0.04, 0)), (math.radians(90), 0, 0), emit('SweepTrackM', '#7FF3FF', 3))
show_ranges(OB['SweepTrack'], [(1480, 1605)])
# S10: highlight ring on the microscope ("microscope")
ring('HL_Micro', MSC + V((0, 0, 0.012)), (0, 0, 0), 0.15, '#FF8A1A', 1712, 1780, r=0.008)
# S11: ~343 m/s in the macro
holo_text('Mach', '343 m/s', M + V((0.0, 0.0, 0.95)), 0.13, '#FFFFFF', (90, 0, 15), 8, C_MAC); pop(OB['Mach'], 1943, None, 1.0, 1.25, 10)
show_ranges(OB['Mach'], [(1943, 1990)])
ring('HL_Surface', M + V((0, 0, 0.47)), (0, 0, 0), SPH_R + 0.03, '#FF8A1A', 1832, 1900, C_MAC, 0.006)

# ------------------------------------------------------------------ LIGHTS
sun = OB.new('Sun', bpy.data.lights.new('Sun', 'SUN')); C_LT.objects.link(sun); sun.data.energy = 3.5; sun.data.angle = math.radians(6)
sun.data.color = srgb('#FFF1DC'); sun.rotation_euler = (math.radians(55), 0, math.radians(-110))
for k, (p, e, sz) in enumerate(((V((0.5, -1.0, 3.9)), 220, 3.0), (V((1.5, 1.2, 3.9)), 160, 2.5), (V((-1.8, 0.5, 3.9)), 140, 2.5))):
    l = OB.new(f'Ceil_{k}', bpy.data.lights.new(f'Ceil_{k}', 'AREA')); C_LT.objects.link(l); l.location = p; l.data.size = sz; l.data.energy = e
    l.data.color = srgb('#F4FAFF')
win = OB.new('WindowFill', bpy.data.lights.new('WindowFill', 'AREA')); C_LT.objects.link(win); win.location = (-2.8, 0, 2.0)
win.data.size = 4; win.data.energy = 300; win.data.color = srgb('#CDEFFF'); win.rotation_euler = (0, math.radians(-90), 0)
# chamber inner glow (cool) seen at the viewport
vpl = OB.new('ViewportLight', bpy.data.lights.new('ViewportLight', 'POINT')); C_LT.objects.link(vpl); vpl.location = VP + V((0, -0.15, 0))
vpl.data.energy = 5; vpl.data.color = srgb('#7FE3FF'); vpl.data.shadow_soft_size = 0.1
# macro stage lights
for k, (p, e, col) in enumerate(((V((1.6, -1.8, 2.2)), 260, '#FFF4E0'), (V((-1.8, -0.6, 1.6)), 160, '#BFEFFF'), (V((0.2, 1.8, 2.4)), 200, '#FFFFFF'))):
    for base, tag in ((M, 'M'), (MH, 'H')):
        l = OB.new(f'Mac{tag}_{k}', bpy.data.lights.new(f'Mac{tag}_{k}', 'AREA')); C_LT.objects.link(l); l.location = base + p
        l.data.size = 1.5; l.data.energy = e; l.data.color = srgb(col)
        l.rotation_euler = ((base + V((0, 0, 0.4))) - l.location).to_track_quat('-Z', 'Y').to_euler()

exec(open(os.path.join(HERE, 'camera.py')).read())

# ------------------------------------------------------------------ render settings (final) + VO strip
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = FEND
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 64; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6
sc.cycles.transparent_max_bounces = 16; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
r.use_persistent_data = True; r.use_motion_blur = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.0
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.filepath = '//render/WTF022_####'
sc.sequence_editor_create()
vo = os.path.join(REPO, 'blender', 'WTF-022_v202', 'vo', 'WTF-022_VO.mp3')
st_ = sc.sequence_editor.strips.new_sound('VO', vo, 1, 1) if hasattr(sc.sequence_editor, 'strips') else sc.sequence_editor.sequences.new_sound('VO', vo, 1, 1)
bpy.ops.file.make_paths_relative() if False else None
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('BUILD_OK', OUT)
