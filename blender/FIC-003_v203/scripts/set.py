"""FIC-003 v201 stage 1: the sets.  blender -b --factory-startup --python set.py -- ASSETS_DIR OUT.blend
ORBIT: Earth (NASA Blue Marble, clouds, atmosphere rim), stars, sun; the ISS (CC-BY) + a hero module next to MAIN;
10 floating suburban lots (lawn slab + soil underside, driveway, picket fence, house, car, mailbox), one of them the
MINT house he enters (its ground floor has a real interior: dining + living room, CRT TV, photos, picture window that
looks at the station); the CHILDHOOD home (yellow house5, teal door, porch light) that materialises where the station was.
All world positions are defined here and stored as custom props on the scene for film.py."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clib import *

A = sys.argv[sys.argv.index('--') + 1:]
AS, OUT = os.path.abspath(A[0]), os.path.abspath(A[1])
PH = os.path.join(AS, 'ph'); GLB = os.path.join(AS, 'glb'); TEX = os.path.join(AS, 'tex')
rnd = random.Random(3)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
FEND = 3331
sc.render.engine = 'CYCLES'; sc.frame_start = 1; sc.frame_end = FEND; sc.render.fps = 60
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Punchy'
except Exception: pass
V = Vector
C_SPACE = coll('ORBIT'); C_ST = coll('STATION'); C_LOTS = coll('LOTS'); C_MINT = coll('MINT'); C_INT = coll('INTERIOR')
C_HOME = coll('CHILDHOOD'); C_LIB = coll('LIB')

# ------------------------------------------------------------------ layout (world)
SUN_DIR = V((0.45, 0.75, -0.48)).normalized()       # light travel: from behind MAIN toward the suburb
ST = V((0, 0, 0))                                      # station centre
MINT = V((110.0, 78.0, 4.0)); MINT_YAW = math.atan2(-(MINT - ST).y, -(MINT - ST).x)   # house +X (front) faces the station
HOME = V((0.0, 0.0, 0.0)); HOME_YAW = math.atan2(MINT.y - HOME.y, MINT.x - HOME.x)    # house5 front faces the mint house
EARTH_R = 6000.0; EARTH_C = V((0, 0, -6400.0))

def smat(name, hexc, rough=0.5, **kw): return mat_basic(name, hexc, rough=rough, **kw)

# ------------------------------------------------------------------ world: stars + faint blue
w = bpy.data.worlds.new('Space'); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links; bg = N['Background']
tc = N.new('ShaderNodeTexCoord'); vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 420.0
vo.feature = 'F1'; L.new(tc.outputs['Generated'], vo.inputs['Vector'])
st = N.new('ShaderNodeMapRange'); L.new(vo.outputs['Distance'], st.inputs['Value']); st.inputs['From Min'].default_value = 0.0
st.inputs['From Max'].default_value = 0.035; st.inputs['To Min'].default_value = 1.0; st.inputs['To Max'].default_value = 0.0
nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60; L.new(tc.outputs['Generated'], nz.inputs['Vector'])
mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; L.new(st.outputs['Result'], mm.inputs[0]); L.new(nz.outputs['Fac'], mm.inputs[1])
pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; L.new(mm.outputs[0], pw.inputs[0]); pw.inputs[1].default_value = 3.0
sm = N.new('ShaderNodeMath'); sm.operation = 'MULTIPLY_ADD'; L.new(pw.outputs[0], sm.inputs[0]); sm.inputs[1].default_value = 2.5; sm.inputs[2].default_value = 0.0
mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(sm.outputs[0], mx.inputs['Factor'])
mx.inputs[6].default_value = (0.006, 0.010, 0.022, 1); mx.inputs[7].default_value = (1, 1, 1, 1)
L.new(mx.outputs[2], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.0
# light paths: camera sees stars; diffuse/glossy rays see a soft blue Earth-shine fill
lp = N.new('ShaderNodeLightPath'); fill = N.new('ShaderNodeBackground'); fill.inputs['Color'].default_value = (0.30, 0.45, 0.75, 1)
fill.inputs['Strength'].default_value = 0.35
ms = N.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Camera Ray'], ms.inputs[0]); L.new(fill.outputs[0], ms.inputs[1]); L.new(bg.outputs[0], ms.inputs[2])
L.new(ms.outputs[0], N['World Output'].inputs[0])

sun_d = bpy.data.lights.new('Sun', 'SUN'); sun_d.energy = 5.0; sun_d.angle = math.radians(0.6); sun_d.color = (1.0, 0.97, 0.92)
sun = bpy.data.objects.new('Sun', sun_d); C_SPACE.objects.link(sun)
sun.rotation_euler = SUN_DIR.to_track_quat('-Z', 'Y').to_euler()

# ------------------------------------------------------------------ Earth
def img_node(N, path, non_color=False):
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True)
    if non_color: t.image.colorspace_settings.name = 'Non-Color'
    return t
bpy.ops.mesh.primitive_uv_sphere_add(radius=EARTH_R, segments=160, ring_count=80, location=EARTH_C)
earth = bpy.context.active_object; earth.name = 'Earth'; link_to(earth, C_SPACE); bpy.ops.object.shade_smooth()
earth.rotation_euler = (math.radians(12), math.radians(-28), math.radians(150))
m = bpy.data.materials.new('EarthMat'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; Pb = N['Principled BSDF']
tc = N.new('ShaderNodeTexCoord'); ed = img_node(N, f'{AS}/earth/2_no_clouds_4k.jpg'); L.new(tc.outputs['UV'], ed.inputs['Vector'])
hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1.3; hs.inputs['Value'].default_value = 0.8
L.new(ed.outputs['Color'], hs.inputs['Color']); L.new(hs.outputs['Color'], Pb.inputs['Base Color'])
# oceans glossy: blue-dominant pixels -> low roughness
sep = N.new('ShaderNodeSeparateColor'); L.new(ed.outputs['Color'], sep.inputs[0])
oc = N.new('ShaderNodeMath'); oc.operation = 'SUBTRACT'; L.new(sep.outputs[2], oc.inputs[0]); L.new(sep.outputs[0], oc.inputs[1])
orr = N.new('ShaderNodeMapRange'); L.new(oc.outputs[0], orr.inputs['Value']); orr.inputs['From Min'].default_value = 0.02; orr.inputs['From Max'].default_value = 0.12
orr.inputs['To Min'].default_value = 0.85; orr.inputs['To Max'].default_value = 0.35; L.new(orr.outputs['Result'], Pb.inputs['Roughness'])
Pb.inputs['Specular IOR Level'].default_value = 0.35
earth.data.materials.append(m)
# clouds
bpy.ops.mesh.primitive_uv_sphere_add(radius=EARTH_R * 1.0025, segments=160, ring_count=80, location=EARTH_C)
cl = bpy.context.active_object; cl.name = 'EarthClouds'; link_to(cl, C_SPACE); bpy.ops.object.shade_smooth(); cl.rotation_euler = earth.rotation_euler
m = bpy.data.materials.new('CloudMat'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; Pb = N['Principled BSDF']
tc = N.new('ShaderNodeTexCoord'); ci = img_node(N, f'{AS}/earth/fair_clouds_4k.png', True); L.new(tc.outputs['UV'], ci.inputs['Vector'])
bw = N.new('ShaderNodeRGBToBW'); L.new(ci.outputs['Color'], bw.inputs[0])
Pb.inputs['Base Color'].default_value = (0.62, 0.64, 0.68, 1); Pb.inputs['Roughness'].default_value = 0.9
cr = N.new('ShaderNodeMapRange'); L.new(bw.outputs[0], cr.inputs['Value']); cr.inputs['From Min'].default_value = 0.08; cr.inputs['To Max'].default_value = 0.95
L.new(cr.outputs['Result'], Pb.inputs['Alpha']); cl.data.materials.append(m); cl.visible_shadow = False
# atmosphere rim: transparent facing, blue emission at grazing
bpy.ops.mesh.primitive_uv_sphere_add(radius=EARTH_R * 1.016, segments=160, ring_count=80, location=EARTH_C)
at = bpy.context.active_object; at.name = 'Atmosphere'; link_to(at, C_SPACE); bpy.ops.object.shade_smooth()
m = bpy.data.materials.new('AtmoMat'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
for n in list(N):
    if n.type == 'BSDF_PRINCIPLED': N.remove(n)
lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; L.new(lw.outputs['Facing'], pw.inputs[0]); pw.inputs[1].default_value = 3.0
em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb('#5FA8FF'), 1); em.inputs['Strength'].default_value = 3.0
tr = N.new('ShaderNodeBsdfTransparent'); mxs = N.new('ShaderNodeMixShader')
L.new(pw.outputs[0], mxs.inputs[0]); L.new(tr.outputs[0], mxs.inputs[1]); L.new(em.outputs[0], mxs.inputs[2])
L.new(mxs.outputs[0], N['Material Output'].inputs[0]); at.data.materials.append(m)
at.visible_shadow = False; at.visible_diffuse = False; at.visible_glossy = False
for o in (earth, cl, at): o['earth'] = 1

# ------------------------------------------------------------------ dissolve node group (station out / home in)
def dissolve_group():
    g = bpy.data.node_groups.new('Dissolve', 'ShaderNodeTree')
    g.interface.new_socket('Shader', in_out='INPUT', socket_type='NodeSocketShader')
    g.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
    for nm in ('T', 'ZMin', 'ZMax', 'Invert'): g.interface.new_socket(nm, in_out='INPUT', socket_type='NodeSocketFloat')
    g.interface.new_socket('EdgeColor', in_out='INPUT', socket_type='NodeSocketColor')
    N = g.nodes; L = g.links; gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    geo = N.new('ShaderNodeNewGeometry'); sxyz = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'], sxyz.inputs[0])
    mr = N.new('ShaderNodeMapRange'); L.new(sxyz.outputs['Z'], mr.inputs['Value']); L.new(gi.outputs['ZMin'], mr.inputs['From Min']); L.new(gi.outputs['ZMax'], mr.inputs['From Max'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.35; nz.inputs['Detail'].default_value = 4; L.new(geo.outputs['Position'], nz.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; L.new(nz.outputs['Fac'], ad.inputs[0]); ad.inputs[1].default_value = 0.18; L.new(mr.outputs['Result'], ad.inputs[2])
    # h in [0,1.2]; visible where h > T (station: dissolves bottom-up) ; Invert=1: visible where h < T (home: builds bottom-up)
    d0 = N.new('ShaderNodeMath'); d0.operation = 'SUBTRACT'; L.new(ad.outputs[0], d0.inputs[0]); L.new(gi.outputs['T'], d0.inputs[1])
    d1 = N.new('ShaderNodeMath'); d1.operation = 'SUBTRACT'; L.new(gi.outputs['T'], d1.inputs[0]); L.new(ad.outputs[0], d1.inputs[1])
    d = N.new('ShaderNodeMix'); d.data_type = 'FLOAT'; L.new(gi.outputs['Invert'], d.inputs['Factor']); L.new(d0.outputs[0], d.inputs[2]); L.new(d1.outputs[0], d.inputs[3])
    vis = N.new('ShaderNodeMath'); vis.operation = 'GREATER_THAN'; L.new(d.outputs[0], vis.inputs[0]); vis.inputs[1].default_value = 0.0
    edge = N.new('ShaderNodeMapRange'); L.new(d.outputs[0], edge.inputs['Value']); edge.inputs['From Min'].default_value = 0.0; edge.inputs['From Max'].default_value = 0.035
    edge.inputs['To Min'].default_value = 1.0; edge.inputs['To Max'].default_value = 0.0
    em = N.new('ShaderNodeEmission'); L.new(gi.outputs['EdgeColor'], em.inputs['Color']); em.inputs['Strength'].default_value = 14.0
    mx1 = N.new('ShaderNodeMixShader'); L.new(edge.outputs['Result'], mx1.inputs[0]); L.new(gi.outputs['Shader'], mx1.inputs[1]); L.new(em.outputs[0], mx1.inputs[2])
    tr = N.new('ShaderNodeBsdfTransparent'); mx2 = N.new('ShaderNodeMixShader')
    L.new(vis.outputs[0], mx2.inputs[0]); L.new(tr.outputs[0], mx2.inputs[1]); L.new(mx1.outputs[0], mx2.inputs[2])
    L.new(mx2.outputs[0], go.inputs['Shader'])
    return g
DG = dissolve_group()

def add_dissolve(objs, tag, zmin, zmax, invert, edge_hex):
    """insert the Dissolve group before every material output of these objects (materials copied per tag).
    Each material's group node is named 'DISS' and its T input is driven by scene['%s_T' % tag]."""
    done = {}
    for o in objs:
        if o.type != 'MESH': continue
        for s in o.material_slots:
            m0 = s.material
            if m0 is None: continue
            if m0.name not in done:
                m = m0.copy(); m.name = m0.name + '_' + tag; m.use_nodes = True
                N = m.node_tree.nodes; L = m.node_tree.links; out = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]
                if not out.inputs[0].links: continue
                src = out.inputs[0].links[0].from_socket
                gn = N.new('ShaderNodeGroup'); gn.node_tree = DG; gn.name = 'DISS'
                L.new(src, gn.inputs['Shader']); L.new(gn.outputs['Shader'], out.inputs[0])
                gn.inputs['ZMin'].default_value = zmin; gn.inputs['ZMax'].default_value = zmax; gn.inputs['Invert'].default_value = invert
                gn.inputs['EdgeColor'].default_value = (*srgb(edge_hex), 1)
                fc = gn.inputs['T'].driver_add('default_value'); fc.driver.type = 'AVERAGE'
                var = fc.driver.variables.new(); var.type = 'SINGLE_PROP'; var.targets[0].id_type = 'SCENE'; var.targets[0].id = sc
                var.targets[0].data_path = '["%s_T"]' % tag
                done[m0.name] = m
            s.material = done[m0.name]
sc['STATION_T'] = 0.0; sc['HOME_T'] = 0.0

# ------------------------------------------------------------------ station (Sketchfab CC-BY ISS) + hero module
iss, iss_ms = import_glb(os.path.join(GLB, 'iss_b.glb'), C_ST, 'ISS', 95.0, ground=False)
iss.location = ST + V((iss.location.x, iss.location.y, iss.location.z)); iss.rotation_euler = (0, 0, math.radians(25))
bpy.context.view_layer.update()
pts = [o.matrix_world @ V(c) for o in iss_ms for c in o.bound_box]
smin = V([min(p[i] for p in pts) for i in range(3)]); smax = V([max(p[i] for p in pts) for i in range(3)])
print('ISS bbox', tuple(smin), tuple(smax))
# brighten the white modules a touch (style: bright)
for o in iss_ms:
    for s in o.material_slots:
        if s.material and s.material.use_nodes:
            p = s.material.node_tree.nodes.get('Principled BSDF')
            if p: p.inputs['Roughness'].default_value = max(0.35, p.inputs['Roughness'].default_value)
# hero module: MLI-blanket cylinder with yellow handrails, docked on the -Y side of the station
HM = V((ST.x + 6.0, smin.y - 3.2, ST.z + 1.0))
mli = bpy.data.materials.new('MLI'); mli.use_nodes = True; N = mli.node_tree.nodes; L = mli.node_tree.links; Pb = N['Principled BSDF']
Pb.inputs['Base Color'].default_value = (*srgb('#ECEAE4'), 1); Pb.inputs['Roughness'].default_value = 0.55
tcn = N.new('ShaderNodeTexCoord'); wvn = N.new('ShaderNodeTexWave'); wvn.wave_type = 'RINGS'; wvn.inputs['Scale'].default_value = 0.9
wvn.inputs['Distortion'].default_value = 1.2; L.new(tcn.outputs['Object'], wvn.inputs['Vector'])
nzn = N.new('ShaderNodeTexNoise'); nzn.inputs['Scale'].default_value = 3.0; nzn.inputs['Detail'].default_value = 6; L.new(tcn.outputs['Object'], nzn.inputs['Vector'])
mxh = N.new('ShaderNodeMath'); mxh.operation = 'MULTIPLY_ADD'; L.new(wvn.outputs['Fac'], mxh.inputs[0]); mxh.inputs[1].default_value = 0.3; L.new(nzn.outputs['Fac'], mxh.inputs[2])
bpn = N.new('ShaderNodeBump'); bpn.inputs['Strength'].default_value = 0.25; bpn.inputs['Distance'].default_value = 0.02
L.new(mxh.outputs[0], bpn.inputs['Height']); L.new(bpn.outputs['Normal'], Pb.inputs['Normal'])
bpy.ops.mesh.primitive_cylinder_add(radius=2.1, depth=8.0, vertices=96, location=HM, rotation=(math.radians(90), 0, 0))
hmod = bpy.context.active_object; hmod.name = 'HeroModule'; link_to(hmod, C_ST); hmod.data.materials.append(mli); bpy.ops.object.shade_smooth()
bv = hmod.modifiers.new('B', 'BEVEL'); bv.width = 0.12; bv.segments = 4; bv.limit_method = 'ANGLE'
# end ring + hatch
alu = smat('Alu', '#C9CDD3', 0.3, metal=1.0)
for dy, r in ((-4.05, 2.16), (4.05, 2.16), (-1.3, 2.13), (1.3, 2.13)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.06, major_segments=96, minor_segments=12, location=HM + V((0, dy, 0)), rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object; o.name = 'ModRing'; link_to(o, C_ST); o.data.materials.append(alu); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(radius=0.75, depth=0.3, vertices=48, location=HM + V((0, -4.1, 0)), rotation=(math.radians(90), 0, 0))
o = bpy.context.active_object; o.name = 'ModHatch'; link_to(o, C_ST); o.data.materials.append(alu)
rail = smat('Handrail', '#E8B21E', 0.35)
for k in range(5):
    a = math.radians(-35 + k * 22)
    p = HM + V((math.cos(a) * 2.22, 0, math.sin(a) * 2.22))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=3.4, vertices=12, location=p, rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object; o.name = 'Rail%d' % k; link_to(o, C_ST); o.data.materials.append(rail)
# solar-panel-gold blanket patches + flag-free label panel
gold = smat('GoldFoil', '#D9A441', 0.25, metal=1.0)
for k, (a, dy) in enumerate(((150, -2.6), (195, 2.4), (120, 1.0))):
    a = math.radians(a); p = HM + V((math.cos(a) * 2.11, dy, math.sin(a) * 2.11))
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=p); o = bpy.context.active_object; o.name = 'Foil%d' % k; link_to(o, C_ST)
    o.scale = (1.0, 1.4, 1.0); o.rotation_euler = (0, math.radians(90) - a, 0); o.data.materials.append(gold)
station_objs = iss_ms + [o for o in C_ST.objects if o.type == 'MESH' and o not in iss_ms]
add_dissolve(station_objs, 'STATION', smin.z - 2.0, smax.z + 2.0, 0.0, '#5FF6FF')
sc['HM'] = list(HM); sc['ST_MIN'] = list(smin); sc['ST_MAX'] = list(smax)

# ------------------------------------------------------------------ lot building blocks
M_GRASS = pbr('LawnGround', f'{PH}/leafy_grass', scale=0.45, coord='Object', tint='#7ACB45', tint_fac=1.0, bright=1.3)
M_SOIL = pbr('Soil', f'{PH}/brown_mud_02', scale=0.4, coord='Object', bright=1.25, tint='#B07A4A', tint_fac=0.4)
M_ROCK = pbr('SoilRock', f'{PH}/rocky_terrain_02', scale=0.25, coord='Object', bright=1.1)
M_ASPH = pbr('Asphalt', f'{PH}/asphalt_02', scale=0.25, coord='Object', bright=1.0)
M_WALK = pbr('Sidewalk', f'{PH}/concrete_pavement', scale=0.6, coord='Object', bright=1.05)
M_DRIVE = pbr('Driveway', f'{PH}/grooved_concrete_driveway', scale=0.4, coord='Object')
M_PICKET = smat('Picket', '#F4F2EC', 0.55)

def soil_mat():
    """grass on top band, soil + rock below (by object Z)."""
    m = bpy.data.materials.new('SlabSide'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    out = N['Material Output']; N.remove(N['Principled BSDF'])
    def sub(mat):
        g = N.new('ShaderNodeGroup'); return g
    tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sx.inputs[0])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.5; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; L.new(nz.outputs['Fac'], ad.inputs[0]); ad.inputs[1].default_value = 0.5; L.new(sx.outputs['Z'], ad.inputs[2])
    def pr(hexc, rough):
        p = N.new('ShaderNodeBsdfPrincipled'); p.inputs['Base Color'].default_value = (*srgb(hexc), 1); p.inputs['Roughness'].default_value = rough; return p
    # textured soil
    soil_img = N.new('ShaderNodeTexImage'); soil_img.image = bpy.data.images.load(sorted(__import__('glob').glob(f'{PH}/brown_mud_02/textures/*diff*'))[0], check_existing=True)
    soil_img.projection = 'BOX'; soil_img.projection_blend = 0.3
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.35, 0.35, 0.35); L.new(tc.outputs['Object'], mp.inputs['Vector']); L.new(mp.outputs[0], soil_img.inputs['Vector'])
    ps = pr('#8A5A36', 0.9); hs = N.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value = 1.3; L.new(soil_img.outputs['Color'], hs.inputs['Color']); L.new(hs.outputs['Color'], ps.inputs['Base Color'])
    pg = pr('#5DAE34', 0.8)
    mr = N.new('ShaderNodeMapRange'); L.new(ad.outputs[0], mr.inputs['Value']); mr.inputs['From Min'].default_value = -0.45; mr.inputs['From Max'].default_value = -0.28
    mix = N.new('ShaderNodeMixShader'); L.new(mr.outputs['Result'], mix.inputs[0]); L.new(ps.outputs[0], mix.inputs[1]); L.new(pg.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs[0]); return m
M_SIDE = soil_mat()

grass_lib = []
for nm in ('grass_medium_01', 'grass_bermuda_01'):
    p = f'{PH}/{nm}/{nm}_1k.blend'
    with bpy.data.libraries.load(p, link=False) as (s, d): d.objects = list(s.objects)
    for o in d.objects:
        if o and o.type == 'MESH': C_LIB.objects.link(o); grass_lib.append(o)
GRASS = bpy.data.collections.new('GrassSet'); C_LIB.children.link(GRASS)
for o in grass_lib:
    o.location = (0, 0, 0); C_LIB.objects.unlink(o); GRASS.objects.link(o)
C_LIB.hide_render = False

def lib_blend(name, blend):
    with bpy.data.libraries.load(blend, link=False) as (s, d): d.objects = list(s.objects)
    obs = [o for o in d.objects if o is not None]
    root = bpy.data.objects.new(name, None)
    return root, obs

def place_ph(asset, loc, rz, coll_, s=1.0, name=None, parent=None):
    root, obs = lib_blend(name or asset, f'{PH}/{asset}/{asset}_1k.blend')
    coll_.objects.link(root)
    for o in obs:
        coll_.objects.link(o)
        if o.parent is None: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, rz); root.scale = (s, s, s)
    if parent: root.parent = parent
    return root, obs

def slab(name, R, coll_, parent, seed):
    r = random.Random(seed)
    # top: flat lawn disc
    bpy.ops.mesh.primitive_circle_add(vertices=96, radius=R, fill_type='NGON', location=(0, 0, 0))
    top = bpy.context.active_object; top.name = name + '_Lawn'; link_to(top, coll_)
    bm = bmesh.new(); bm.from_mesh(top.data); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(top.data); bm.free()
    top.data.materials.append(M_GRASS); top.parent = parent
    sub = top.modifiers.new('S', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2; sub.subdivision_type = 'SIMPLE'
    # underside: half ellipsoid with noise displace
    bpy.ops.mesh.primitive_uv_sphere_add(radius=R, segments=64, ring_count=32, location=(0, 0, 0))
    und = bpy.context.active_object; und.name = name + '_Soil'; link_to(und, coll_)
    bm = bmesh.new(); bm.from_mesh(und.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 0.001], context='VERTS')
    for v in bm.verts:
        v.co.z *= 0.42; v.co.z -= 0.05
    bm.to_mesh(und.data); bm.free(); und.parent = parent
    tx = bpy.data.textures.new(name + '_n', 'CLOUDS'); tx.noise_scale = 2.2
    dm = und.modifiers.new('D', 'DISPLACE'); dm.texture = tx; dm.strength = 1.1; dm.texture_coords = 'OBJECT'
    und.data.materials.append(M_SIDE); bpy.ops.object.shade_smooth()
    # grass tufts (hair particles instancing the Poly Haven grass)
    return top, und
    ps = top.modifiers.new('Grass', 'PARTICLE_SYSTEM'); pset = ps.particle_system.settings
    pset.type = 'HAIR'; pset.use_advanced_hair = True; pset.count = int(14 * R * R); pset.hair_length = 1.0
    pset.render_type = 'COLLECTION'; pset.instance_collection = GRASS; pset.use_collection_pick_random = True
    pset.particle_size = 0.55; pset.size_random = 0.5; pset.use_rotations = True; pset.rotation_mode = 'NOR'
    pset.phase_factor_random = 2.0; ps.particle_system.seed = seed
    pset.display_method = 'NONE'
    return top, und

def picket_fence(name, R, a0, a1, coll_, parent):
    bpy.ops.mesh.primitive_cube_add(size=1); pk = bpy.context.active_object; pk.name = name + '_Pk'; link_to(pk, coll_)
    bm = bmesh.new(); bm.from_mesh(pk.data); bm.clear()
    n = int((a1 - a0) * R / 0.16)
    for i in range(n):
        a = a0 + (a1 - a0) * i / max(1, n - 1)
        c = V((math.cos(a) * R, math.sin(a) * R, 0)); t = V((-math.sin(a), math.cos(a), 0)); rad = V((math.cos(a), math.sin(a), 0))
        for (dz0, dz1, wdt, dep) in ((0.0, 1.0, 0.085, 0.025),):
            vs = []
            for dx, dy, dz in ((-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)):
                hz = dz1 if dz else dz0
                if dz and abs(dx) == 1: hz = dz1 - 0.0
                vs.append(bm.verts.new(c + t * (dx * wdt / 2) + rad * (dy * dep / 2) + V((0, 0, hz))))
            tip = bm.verts.new(c + V((0, 0, dz1 + 0.07)))
            for f in ((0, 1, 2, 3), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): bm.faces.new([vs[i] for i in f])
            for (i, j) in ((4, 5), (5, 6), (6, 7), (7, 4)): bm.faces.new([vs[i], vs[j], tip])
    # rails
    seg = 48
    for zr in (0.3, 0.75):
        for i in range(seg):
            aa = a0 + (a1 - a0) * i / seg; ab = a0 + (a1 - a0) * (i + 1) / seg
            p0 = V((math.cos(aa) * (R - 0.03), math.sin(aa) * (R - 0.03), zr)); p1 = V((math.cos(ab) * (R - 0.03), math.sin(ab) * (R - 0.03), zr))
            q = [bm.verts.new(p0), bm.verts.new(p1), bm.verts.new(p1 + V((0, 0, 0.07))), bm.verts.new(p0 + V((0, 0, 0.07)))]
            bm.faces.new(q)
    bm.to_mesh(pk.data); bm.free(); pk.data.materials.append(M_PICKET); pk.parent = parent
    return pk

def recolour(objs, hexc, keep_dark=0.12, names=None, strength=1.0, tag=''):
    """tint the brightest/largest painted surfaces (siding) by luminance x colour; trim stays white."""
    seen = {}
    for o in objs:
        for s in o.material_slots:
            m0 = s.material
            if not m0 or (names and m0.name not in names): continue
            if m0.name not in seen:
                m = m0.copy(); m.name = m0.name + '_' + tag; N = m.node_tree.nodes; L = m.node_tree.links
                p = N.get('Principled BSDF')
                if p is None: seen[m0.name] = m0; continue
                lk = p.inputs['Base Color'].links
                if lk:
                    src = lk[0].from_socket; bw = N.new('ShaderNodeRGBToBW'); L.new(src, bw.inputs[0])
                    mr = N.new('ShaderNodeMapRange'); L.new(bw.outputs[0], mr.inputs['Value']); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.55
                    mr.inputs['To Min'].default_value = 0.55; mr.inputs['To Max'].default_value = 1.15
                    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
                    mx.inputs[6].default_value = (*srgb(hexc), 1); L.new(mr.outputs['Result'], mx.inputs[7]); L.new(mx.outputs[2], p.inputs['Base Color'])
                else:
                    p.inputs['Base Color'].default_value = (*srgb(hexc), 1)
                seen[m0.name] = m
            s.material = seen[m0.name]

# --------------------------------------------------------------- houses
def house4(name, coll_, siding, size=11.0):
    root, ms = import_glb(os.path.join(GLB, 'house4.glb'), coll_, name, size)
    recolour(ms, siding, names={'Mat.4'}, tag=name)
    return root, ms
def house5(name, coll_, siding, size=16.5):
    root, ms = import_glb(os.path.join(GLB, 'house5.glb'), coll_, name, size)
    recolour(ms, siding, names={'Siding'}, tag=name)
    return root, ms
def house1(name, coll_, size=13.0):
    root, ms = import_glb(os.path.join(GLB, 'house1.glb'), coll_, name, size)
    for o in ms:
        if o.name.startswith('Object_6') or o.name.startswith('Object_7'): o.hide_render = True; o.hide_viewport = True
    return root, ms

def car(kind, coll_):
    if kind == 'sedan': r, ms = import_glb(os.path.join(GLB, 'sedan.glb'), coll_, 'Car', 9.6)
    elif kind == 'olds': r, ms = import_glb(os.path.join(GLB, 'olds.glb'), coll_, 'Car', 5.3)
    else: r, ms = import_glb(os.path.join(GLB, 'pickup.glb'), coll_, 'Car', 5.2)
    for o in ms:                     # baked ground/shadow planes inside the car models render as black panels
        if o.name.startswith('ground') or 'Dome' in o.name: o.hide_render = True; o.hide_viewport = True
    return r, ms

MAILBOX_COLS = ['#2B67C8', '#C8352B', '#2F8A4E', '#2B2B2B', '#E0E0E0']
def mailbox(coll_, hexc):
    r, ms = import_glb(os.path.join(GLB, 'mailbox.glb'), coll_, 'Mailbox', 1.25, 'z')
    m = smat('MailboxPaint' + hexc, hexc, 0.35)
    for o in ms:
        bb = [V(c) for c in o.bound_box]
        if (max(v.z for v in bb) - min(v.z for v in bb)) * o.matrix_world.to_scale().z < 0.6:   # the box, not the post
            for s in o.material_slots: s.material = m
    return r, ms

LOTS = []
def make_lot(name, kind, pos, yaw, siding, car_kind, mb_col, seed, R=13.0, spin=(0.0, 0.0, 0.0), coll_=C_LOTS):
    pivot = bpy.data.objects.new(name, None); coll_.objects.link(pivot); pivot.location = pos; pivot.rotation_euler = (0, 0, yaw)
    pivot['spin'] = list(spin)
    top, und = slab(name, R, coll_, pivot, seed)
    if kind == 'h4': hr, hm = house4(name + '_House', coll_, siding)
    elif kind == 'h5': hr, hm = house5(name + '_House', coll_, siding)
    else: hr, hm = house1(name + '_House', coll_)
    hr.parent = pivot; hr.location = (hr.location.x - 1.5, hr.location.y, hr.location.z - 0.12)
    pivot['hl_off'] = [-1.5, 0.0, -0.12]
    # driveway + front walk (toward local +X = front)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(R * 0.55, -7.0, 0.02)); dw = bpy.context.active_object; dw.name = name + '_Drive'
    dw.scale = (R * 0.9, 4.2, 1); link_to(dw, coll_); dw.data.materials.append(M_DRIVE); dw.parent = pivot
    bpy.ops.mesh.primitive_plane_add(size=1, location=(R * 0.72, 1.0, 0.025)); wk = bpy.context.active_object; wk.name = name + '_Walk'
    wk.scale = (R * 0.55, 1.2, 1); link_to(wk, coll_); wk.data.materials.append(M_WALK); wk.parent = pivot
    pf = picket_fence(name, R - 0.4, math.radians(100), math.radians(260), coll_, pivot)
    cr = None
    if car_kind:
        cr, cm = car(car_kind, coll_); cr.parent = pivot; cr.location = (R * 0.42 + cr.location.x, -7.0 + cr.location.y, 0.03 + cr.location.z)
        cr.rotation_euler = (0, 0, 0)
    mb, mbm = mailbox(coll_, mb_col); mb.parent = pivot; mb.location = (R - 1.2 + mb.location.x, 2.3 + mb.location.y, mb.location.z)
    mb.rotation_euler = (0, 0, math.radians(90))
    LOTS.append(dict(name=name, pivot=pivot, house=hr, car=cr, mailbox=mb, R=R))
    return pivot, hr, hm

# the suburb (beyond the station, seen from MAIN on the -Y side). A = first house (pastel blue), B = second (yellow-orange)
lot_defs = [
    ('LotA', 'h1', V((70.0, -28.0, 8.0)), '#9CC7E8', 'sedan', MAILBOX_COLS[0]),
    ('LotB', 'h4', V((92.0, -2.0, -4.0)), '#F2B35A', 'olds', MAILBOX_COLS[1]),
    ('LotC', 'h4', V((128.0, 22.0, 10.0)), '#E9A0A8', None, MAILBOX_COLS[3]),
    ('LotD', 'h1', V((150.0, -34.0, -8.0)), '#FFFFFF', None, MAILBOX_COLS[2]),
    ('LotE', 'h4', V((100.0, 40.0, 18.0)), '#B9A6E0', 'olds', MAILBOX_COLS[0]),
    ('LotF', 'h1', V((160.0, 60.0, 0.0)), '#FFFFFF', None, MAILBOX_COLS[4]),
    ('LotG', 'h4', V((70.0, 110.0, -6.0)), '#A8D8B9', None, MAILBOX_COLS[1]),
    ('LotH', 'h4', V((140.0, 112.0, 14.0)), '#F5D76E', None, MAILBOX_COLS[2]),
    ('LotI', 'h1', V((185.0, 15.0, 6.0)), '#FFFFFF', None, MAILBOX_COLS[3]),
]
for k, (nm, kind, pos, sid, ck, mbc) in enumerate(lot_defs):
    yaw = math.atan2(-pos.y, -pos.x) + rnd.uniform(-0.35, 0.35)
    make_lot(nm, kind, pos, yaw, sid, ck, mbc, 100 + k)

# ------------------------------------------------------------------ the MINT house (entered) + interior
mint_piv, mint_house, mint_ms = make_lot('LotMint', 'h4', MINT, MINT_YAW, '#9EE3CF', None, MAILBOX_COLS[0], 77, coll_=C_MINT)
# hinged front door replaces the model's door (Cube_40_2): door plane y 1.70-2.65, z 0.42-2.52 at x 2.43 (house-local)
for o in mint_ms:
    if o.name.startswith('Cube_40_2'):
        o.hide_render = True; o.hide_viewport = True
    if any(o.name.startswith(n) for n in ('Cube_3_6', 'Cube_4_6', 'Cube_50', 'Cube_51')):
        pass
# clear glass on the ground-floor front window (Mat.3) so the interior and the view out read
glass = bpy.data.materials.new('ClearGlass'); glass.use_nodes = True; N = glass.node_tree.nodes; L = glass.node_tree.links
for n in list(N):
    if n.type == 'BSDF_PRINCIPLED': N.remove(n)
trn = N.new('ShaderNodeBsdfTransparent'); gln = N.new('ShaderNodeBsdfGlossy'); gln.inputs['Roughness'].default_value = 0.03
lwn = N.new('ShaderNodeLayerWeight'); lwn.inputs['Blend'].default_value = 0.12
mrn = N.new('ShaderNodeMapRange'); L.new(lwn.outputs['Fresnel'], mrn.inputs['Value']); mrn.inputs['To Min'].default_value = 0.01; mrn.inputs['To Max'].default_value = 0.12
mxn = N.new('ShaderNodeMixShader'); L.new(mrn.outputs['Result'], mxn.inputs[0]); L.new(trn.outputs[0], mxn.inputs[1]); L.new(gln.outputs[0], mxn.inputs[2])
L.new(mxn.outputs[0], N['Material Output'].inputs[0])
for o in mint_ms:
    if o.name.startswith('Cube_3_6'):
        for s in o.material_slots: s.material = glass
        o['pane'] = 1
bpy.context.view_layer.update()
HL = mint_piv.matrix_world @ Matrix.Translation(V(mint_piv['hl_off']))   # measured house frame -> world (unscaled)
sc['MINT_HL'] = [v for row in HL for v in row]
door_mat = smat('MintDoor', '#FDFDFB', 0.4)
knob = smat('Brass', '#C9A24A', 0.25, metal=1.0)
def door_leaf(name, w, h, th, mat, coll_, hinge_world, hinge_matrix, panel_hex=None, parent=None):
    """door panel hinged at its local x=0 edge; returns hinge empty (rotate Z to open)."""
    hg = bpy.data.objects.new(name + '_Hinge', None); coll_.objects.link(hg); hg.empty_display_size = 0.2
    hg.matrix_world = hinge_matrix
    if parent is not None:
        hg.parent = parent; hg.matrix_parent_inverse = parent.matrix_world.inverted()
    bpy.ops.mesh.primitive_cube_add(size=1); d = bpy.context.active_object; d.name = name; link_to(d, coll_)
    d.scale = (th, w, h); bpy.ops.object.transform_apply(scale=True)
    d.location = (0, w / 2, h / 2); d.parent = hg
    bv = d.modifiers.new('B', 'BEVEL'); bv.width = 0.008; bv.segments = 2; d.data.materials.append(mat)
    # raised panels
    for (py, pz, pw, ph) in ((w * 0.27, h * 0.72, w * 0.36, h * 0.38), (w * 0.73, h * 0.72, w * 0.36, h * 0.38), (w * 0.27, h * 0.27, w * 0.36, h * 0.40), (w * 0.73, h * 0.27, w * 0.36, h * 0.40)):
        for sx in (1, -1):
            bpy.ops.mesh.primitive_cube_add(size=1); p = bpy.context.active_object; p.name = name + '_Panel'; link_to(p, coll_)
            p.scale = (0.012, pw * 0.8, ph * 0.8); bpy.ops.object.transform_apply(scale=True)
            p.location = (sx * (th / 2 + 0.004), py, pz); p.parent = hg; p.data.materials.append(mat)
            b2 = p.modifiers.new('B', 'BEVEL'); b2.width = 0.006; b2.segments = 2
    for sx in (1, -1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.032, location=(sx * (th / 2 + 0.05), w - 0.08, 1.0)); k = bpy.context.active_object
        k.name = name + '_Knob'; link_to(k, coll_); k.parent = hg; k.data.materials.append(knob); bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.05, location=(sx * (th / 2 + 0.025), w - 0.08, 1.0), rotation=(0, math.radians(90), 0))
        k2 = bpy.context.active_object; k2.name = name + '_KnobStem'; link_to(k2, coll_); k2.parent = hg; k2.data.materials.append(knob)
    return hg
# mint door: hinge on the y=1.70 edge, house-local, swings inward (-X) when the hinge rotates +Z
hm = HL @ Matrix.Translation(V((2.44, 1.70, 0.43)))
mint_door = door_leaf('MintDoor', 0.94, 2.08, 0.045, door_mat, C_MINT, None, hm, parent=mint_piv)
sc['MINT_DOOR'] = mint_door.name

# hollow the mint house's solid wall boxes: ground-floor room + picture window + door openings (exact booleans)
def cutter(name, mn, mx):
    bpy.ops.mesh.primitive_cube_add(size=1); c = bpy.context.active_object; c.name = name; link_to(c, C_MINT)
    mn = V(mn); mx = V(mx); c.scale = mx - mn; bpy.ops.object.transform_apply(scale=True); c.matrix_world = HL @ Matrix.Translation((mn + mx) / 2)
    c.hide_render = True; c.hide_viewport = True; return c
CUTS = [cutter('Cut_Room', (-5.0, -2.75, 0.40), (3.30, 2.77, 3.36)), cutter('Cut_Window', (3.0, -1.94, 1.21), (3.7, 0.56, 2.88)),
        cutter('Cut_Door', (2.2, 1.71, 0.43), (2.7, 2.64, 2.52)), cutter('Cut_Vest', (2.3, 1.40, 0.40), (3.6, 2.77, 3.36))]
for o in mint_ms:
    if o.name.startswith('Cube_1_5') or o.name.startswith('Cube_2_6'):
        for c in CUTS:
            bo = o.modifiers.new(c.name, 'BOOLEAN'); bo.object = c; bo.operation = 'DIFFERENCE'; bo.solver = 'EXACT'
# interior (house-local coordinates, parented to the house root): floor z 0.45, ceiling 3.35
INT = bpy.data.objects.new('InteriorRoot', None); C_INT.objects.link(INT)
INT.parent = mint_piv; INT.location = V(mint_piv['hl_off'])
def ibox(name, mn, mx, mat, hole=None):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.active_object; o.name = name; link_to(o, C_INT)
    mn = V(mn); mx = V(mx); o.scale = mx - mn; bpy.ops.object.transform_apply(scale=True); o.location = (mn + mx) / 2
    o.data.materials.append(mat); o.parent = INT
    if hole:
        for (hmn, hmx) in hole:
            bpy.ops.mesh.primitive_cube_add(size=1); c = bpy.context.active_object; c.name = name + '_cut'
            c.scale = V(hmx) - V(hmn); bpy.ops.object.transform_apply(scale=True); c.location = (V(hmn) + V(hmx)) / 2
            c.parent = INT; c.hide_render = True; c.hide_viewport = True
            bo = o.modifiers.new('cut', 'BOOLEAN'); bo.object = c; bo.operation = 'DIFFERENCE'; bo.solver = 'EXACT'
    return o
M_TEAL = pbr('TealPaint', f'{PH}/painted_plaster_wall', scale=1.0, coord='Object', tint='#3FA7A0', tint_fac=1.0, bright=1.25)
M_FLOOR = pbr('WoodFloor', f'{PH}/wood_floor', scale=0.7, coord='Object', bright=1.15)
M_CEIL = smat('Ceiling', '#F4F1EA', 0.8)
M_TRIM = smat('Trim', '#FAF8F2', 0.45)
FZ, CZ = 0.45, 3.30
X0, X1, Y0, Y1 = -4.95, 3.28, -2.70, 2.72
ibox('Int_Floor', (X0, Y0, FZ - 0.05), (X1, Y1, FZ), M_FLOOR)
ibox('Int_Ceil', (X0, Y0, CZ), (X1, Y1, CZ + 0.05), M_CEIL)
ibox('Int_Back', (X0 - 0.05, Y0, FZ), (X0, Y1, CZ), M_TEAL)
ibox('Int_SideL', (X0, Y1, FZ), (2.38, Y1 + 0.05, CZ), M_TEAL)
ibox('Int_SideR', (X0, Y0 - 0.05, FZ), (X1, Y0, CZ), M_TEAL)
# front wall: main part (x=3.28) with the picture window hole (y -1.96..0.58, z 1.19..2.90); vestibule wall at x=2.38 with the door hole
ibox('Int_Front', (X1, Y0, FZ), (X1 + 0.06, 1.44, CZ), M_TEAL, hole=[((X1 - 0.1, -1.94, 1.21), (X1 + 0.2, 0.56, 2.88))])
ibox('Int_FrontVest', (2.38, 1.44, FZ), (2.42, Y1, CZ), M_TEAL, hole=[((2.30, 1.71, FZ - 0.01), (2.50, 2.64, 2.52))])
ibox('Int_VestSide', (2.38, 1.40, FZ), (X1, 1.44, CZ), M_TEAL)
# baseboards + window trim
ibox('Int_Base1', (X0, Y0, FZ), (X0 + 0.02, Y1, FZ + 0.12), M_TRIM)
ibox('Int_Base2', (X0, Y0, FZ), (X1, Y0 + 0.02, FZ + 0.12), M_TRIM)
ibox('Int_Base3', (X0, Y1 - 0.02, FZ), (2.38, Y1, FZ + 0.12), M_TRIM)
ibox('Int_WinSill', (X1 - 0.16, -2.02, 1.15), (X1, 0.64, 1.21), M_TRIM)
ibox('Int_WinHeadT', (X1 - 0.03, -2.02, 2.88), (X1, 0.64, 2.96), M_TRIM)
# rug
M_RUG = pbr('Rug', f'{PH}/fabric_pattern_07', scale=1.2, coord='Object', bright=1.1)
ibox('Int_Rug', (-0.4, -2.3, FZ), (2.8, 0.4, FZ + 0.012), M_RUG)
sc['INT_BOUNDS'] = [X0, X1, Y0, Y1, FZ, CZ]

def iplace(asset, loc, rz, s=1.0, name=None):
    r, obs = place_ph(asset, (0, 0, 0), 0, C_INT, s, name)
    r.parent = INT; r.location = V(loc); r.rotation_euler = (0, 0, rz)
    return r, obs
# dining (+Y half, near the back): table centre (-2.6, 1.3)
iplace('dining_table', (-2.6, 1.35, FZ), math.radians(90), 1.0, 'DiningTable')
for k, (dx, dy, rz) in enumerate(((-0.75, 0.0, -90), (0.75, 0.0, 90), (0.0, -0.95, 0), (0.0, 0.95, 180))):
    if k == 1: continue          # MAIN floats at this side of the table
    iplace('dining_chair_02', (-2.6 + dx, 1.35 + dy, FZ), math.radians(rz + 90), 1.0, 'Chair%d' % k)
sc['TABLE'] = [-2.6, 1.35, FZ]
# lighting fixtures, sofa / TV corner (-Y half): sofa against the back, TV on a cabinet by the front-left
iplace('Sofa_01', (-3.9, -1.2, FZ), math.radians(90), 1.0, 'Sofa')
iplace('ArmChair_01', (-1.6, -2.15, FZ), math.radians(40), 1.0, 'ArmChair')
iplace('CoffeeTable_01', (-2.5, -1.15, FZ), math.radians(90), 1.0, 'CoffeeTable')
_r, _obs = iplace('modern_wooden_cabinet', (0.9, -2.45, FZ), math.radians(0), 1.0, 'TVCabinet')
for _o in _obs:
    if _o.type == 'MESH' and max(_o.dimensions) > 4.0:
        _o.hide_render = True; _o.hide_viewport = True; _o.name = 'HIDDEN_' + _o.name
iplace('potted_plant_04', (-4.6, 2.35, FZ), 0.0, 1.0, 'PlantB')
iplace('modern_ceiling_lamp_01', (-2.6, 1.35, CZ - 1.18), 0.0, 1.0, 'CeilLamp')
iplace('painted_wooden_cabinet', (-1.0, 2.45, FZ), math.radians(180), 1.0, 'Sideboard')

# dinner: pot centre, 4 plates with buns/apples, jug
TZ = FZ + 0.76
for asset, loc, rz, sc_ in (('pot_enamel_01', (-2.6, 1.35, TZ), 0.0, 1.0), ('jug_01', (-2.15, 1.65, TZ), 0.4, 1.0),
                            ('wooden_bowl_01', (-3.0, 1.05, TZ), 0.0, 1.0)):
    iplace(asset, loc, rz, sc_, asset)
for k, (dx, dy) in enumerate(((-0.52, 0.0), (0.52, 0.0), (0.0, -0.55), (0.0, 0.55))):
    iplace('carved_wooden_plate', (-2.6 + dx, 1.35 + dy, TZ), 0.0, 1.0, 'Plate%d' % k)
    iplace('hamburger_buns' if k % 2 == 0 else 'food_apple_01', (-2.6 + dx * 0.98, 1.35 + dy * 0.98, TZ + 0.025), k * 1.3, 1.0, 'Food%d' % k)
sc['POT'] = [-2.6, 1.35, TZ]
C_INT_LIGHTS = C_INT
def area(name, loc, rot, size, energy, col, parent=INT, shape='RECTANGLE', sy=None):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = col; ld.shape = shape
    if sy: ld.size_y = sy
    o = bpy.data.objects.new(name, ld); C_INT.objects.link(o); o.parent = parent; o.location = loc; o.rotation_euler = rot
    return o
area('Int_LampWarm', (-2.6, 1.35, CZ - 0.35), (0, 0, 0), 0.6, 140, (1.0, 0.78, 0.55))
area('Int_Fill', (0.0, 0.0, CZ - 0.05), (0, 0, 0), 3.0, 160, (1.0, 0.92, 0.82))
area('Int_FillBack', (-4.7, 0.0, 2.2), (0, math.radians(-90), 0), 2.0, 60, (0.95, 0.9, 0.85))

# ------------------------------------------------------------------ the CHILDHOOD home (materialises where the station was)
home_piv = bpy.data.objects.new('LotHome', None); C_HOME.objects.link(home_piv); home_piv.location = HOME; home_piv.rotation_euler = (0, 0, HOME_YAW)
htop, hund = slab('LotHome', 16.0, C_HOME, home_piv, 909)
hroot, hms = house5('HomeHouse', C_HOME, '#F2C64B')
hroot.parent = home_piv; hroot.location = (hroot.location.x - 2.0, hroot.location.y, hroot.location.z - 0.1)
HOFF = V((-2.0, 0.0, -0.1))
HF = bpy.data.objects.new('HomeFrame', None); C_HOME.objects.link(HF); HF.parent = home_piv; HF.location = HOFF
# remove the model's open door leaf (Misc faces in the doorway box), add the teal door
bpy.context.view_layer.update()
for o in hms:
    if o.name.startswith('Cube.044'):
        bm = bmesh.new(); bm.from_mesh(o.data); mw = o.matrix_world; hinv = (home_piv.matrix_world @ Matrix.Translation(HOFF)).inverted()
        kill = []
        for f in bm.faces:
            c = hinv @ (mw @ f.calc_center_median())
            if 3.45 < c.x < 4.7 and 0.38 < c.y < 1.05 and 1.55 < c.z < 3.85: kill.append(f)
        bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(o.data); bm.free()
teal = smat('TealDoor', '#178A86', 0.35)
H5 = home_piv.matrix_world @ Matrix.Translation(HOFF)
home_door = door_leaf('HomeDoor', 1.16, 2.20, 0.05, teal, C_HOME, None, H5 @ Matrix.Translation(V((3.40, 0.13, 1.52))), parent=home_piv)
# warm hall behind the door: emissive back wall + warm light
bpy.ops.mesh.primitive_plane_add(size=1); hb = bpy.context.active_object; hb.name = 'HomeHallGlow'; link_to(hb, C_HOME)
hb.scale = (1.0, 1.6, 2.4); hb.parent = HF; hb.location = (2.3, 0.9, 2.65); hb.rotation_euler = (0, math.radians(90), 0)
hb.data.materials.append(emit_mat('HallGlow', '#FFD9A0', 2.2))
ld = bpy.data.lights.new('HomeHallLight', 'POINT'); ld.energy = 140; ld.color = (1.0, 0.78, 0.5); ld.shadow_soft_size = 0.4
hl = bpy.data.objects.new('HomeHallLight', ld); C_HOME.objects.link(hl); hl.parent = HF; hl.location = (2.9, 0.9, 3.1)
# porch lamp (bulb + light) beside the door
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(3.45, 1.55, 3.3)); pb_ = bpy.context.active_object; pb_.name = 'PorchBulb'; link_to(pb_, C_HOME)
pb_.parent = HF; pb_.location = (3.48, 1.55, 3.3); pb_.data.materials.append(emit_mat('PorchBulbM', '#FFD27A', 30))
ld = bpy.data.lights.new('PorchLight', 'POINT'); ld.energy = 90; ld.color = (1.0, 0.8, 0.52); ld.shadow_soft_size = 0.15
pl = bpy.data.objects.new('PorchLight', ld); C_HOME.objects.link(pl); pl.parent = HF; pl.location = (3.75, 1.55, 3.25)
# soft key for the porch (the house front faces away from the sun): big warm-white area light in front-left
ld = bpy.data.lights.new('PorchKey', 'AREA'); ld.energy = 5200; ld.size = 7.0; ld.color = (1.0, 0.93, 0.84)
pk_ = bpy.data.objects.new('PorchKey', ld); C_HOME.objects.link(pk_); pk_.parent = HF; pk_.location = (13.0, -5.0, 7.5)
pk_.rotation_euler = (V((3.6, 0.9, 2.5)) - V((13.0, -5.0, 7.5))).to_track_quat('-Z', 'Y').to_euler()
ld = bpy.data.lights.new('PorchFill', 'AREA'); ld.energy = 1500; ld.size = 6.0; ld.color = (0.75, 0.85, 1.0)
pf_ = bpy.data.objects.new('PorchFill', ld); C_HOME.objects.link(pf_); pf_.parent = HF; pf_.location = (11.0, 8.0, 3.0)
pf_.rotation_euler = (V((3.6, 0.9, 2.5)) - V((11.0, 8.0, 3.0))).to_track_quat('-Z', 'Y').to_euler()
home_objs = [o for o in C_HOME.objects if o.type == 'MESH']
bpy.context.view_layer.update()
hz = [ (o.matrix_world @ V(c)).z for o in home_objs for c in o.bound_box]
add_dissolve(home_objs, 'HOME', min(hz) - 0.5, max(hz) + 0.5, 1.0, '#FFC34D')
sc['H5'] = [v for row in H5 for v in row]
sc['HOME_DOOR'] = home_door.name

# store lot info
sc['LOTS'] = ','.join(l['name'] for l in LOTS)
for c in (C_LIB,):
    c.hide_render = True
GRASS_parent = C_LIB
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SET SAVED', OUT)
