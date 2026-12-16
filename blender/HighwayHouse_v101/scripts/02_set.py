"""Build the C32 v101 sets (exterior ring highway + kitchen). blender -b --python 02_set.py -- ASSETS_DIR OUT.blend"""
import bpy, bmesh, math, sys, os, glob, json
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--')+1:]; AS, OUT = a[0], a[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene
R_ = math.radians
def coll(n):
    c = bpy.data.collections.new(n); sc.collection.children.link(c); return c
C_EXT, C_ROAD, C_KIT, C_TRAF = coll('EXT'), coll('ROAD'), coll('KITCHEN'), coll('TRAFFIC')
def link(o, c):
    for u in list(o.users_collection): u.objects.unlink(o)
    c.objects.link(o)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib_mat.py')).read())
M_GRASS = pbr('grass', 'grass', 0.25, tint='#7FD14A', sat=1.3, coords='Object')
M_CONC = pbr('concrete', 'concrete', 0.25, tint='#F4F7F8', coords='Object', sat=0.6)
soften(M_CONC, 'DCE3E6', 0.6)
M_DIRT = pbr('dirt', 'dirt', 0.3, tint='#C79A62', fallback='#B58A55', coords='Object')
# ---------- world: sky-blue gradient, no clouds
w = bpy.data.worlds.new('Sky'); sc.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes; L = nt.links
bg = N['Background']; tc = N.new('ShaderNodeTexCoord'); sep = N.new('ShaderNodeSeparateXYZ'); rp = N.new('ShaderNodeValToRGB')
L.new(tc.outputs['Generated'], sep.inputs[0])  # world Generated = view direction
L.new(sep.outputs['Z'], rp.inputs[0])
e = rp.color_ramp.elements; e[0].position = 0.02; e[0].color = (*srgb('5CCFF5'), 1); e[1].position = 0.62; e[1].color = (*srgb('0E8FCF'), 1)
e.new(0.22).color = (*srgb('36B4EA'), 1)
L.new(rp.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0
# sun
bpy.ops.object.light_add(type='SUN'); sun = bpy.context.object; sun.name = 'Sun'
sun.data.energy = 4.5; sun.data.color = srgb('FFF1DC'); sun.data.angle = R_(1.5); sun.rotation_euler = (R_(42), 0, R_(-35))
# ---------- exterior: ground + island + ring embankment
RI, RO, RS, H = 18.0, 40.0, 47.0, 3.2   # inner wall, outer road edge, slope foot, road height
def annulus(name, r0, r1, z0, z1=None, seg=256, mat=None):
    bm = bmesh.new(); z1 = z0 if z1 is None else z1
    vi = [bm.verts.new((r0*math.cos(t), r0*math.sin(t), z0)) for t in [2*math.pi*i/seg for i in range(seg)]]
    vo = [bm.verts.new((r1*math.cos(t), r1*math.sin(t), z1)) for t in [2*math.pi*i/seg for i in range(seg)]]
    for i in range(seg):
        j = (i+1) % seg; bm.faces.new((vi[i], vi[j], vo[j], vo[i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if mat: me.materials.append(mat)
    for f in me.polygons: f.use_smooth = True
    return o
def cyl_wall(name, r, z0, z1, seg=256, mat=None, inward=True, skip=None):
    bm = bmesh.new()
    lo = [bm.verts.new((r*math.cos(2*math.pi*i/seg), r*math.sin(2*math.pi*i/seg), z0)) for i in range(seg)]
    hi = [bm.verts.new((r*math.cos(2*math.pi*i/seg), r*math.sin(2*math.pi*i/seg), z1)) for i in range(seg)]
    for i in range(seg):
        j = (i+1) % seg
        if skip:
            am = (2*math.pi*(i+0.5)/seg) % (2*math.pi)
            if skip[0] <= am <= skip[1]: continue
        f = (lo[i], lo[j], hi[j], hi[i]) if inward else (lo[j], lo[i], hi[i], hi[j]); bm.faces.new(f)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o
ground = annulus('Ground', 0.0, 380.0, 0.0, mat=M_GRASS); link(ground, C_EXT)
# road deck material: asphalt + procedural lane paint; 'Build' value (0..1) wipes dirt -> asphalt around the ring
M_ROAD = pbr('asphalt', 'asphalt', 0.35, tint='#9AA3AD', coords='Object', rough_mult=0.8)
nt = M_ROAD.node_tree; N = nt.nodes; L = nt.links; p = N['Principled BSDF']
asph_col = p.inputs['Base Color'].links[0].from_socket if p.inputs['Base Color'].links else None
tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sx.inputs[0])
def math_(op, a, b=None):
    m = N.new('ShaderNodeMath'); m.operation = op
    for k, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[k].default_value = v
        else: L.new(v, m.inputs[k])
    return m.outputs[0]
r = math_('SQRT', math_('ADD', math_('MULTIPLY', sx.outputs[0], sx.outputs[0]), math_('MULTIPLY', sx.outputs[1], sx.outputs[1])))
ang = math_('ADD', math_('DIVIDE', math_('ARCTAN2', sx.outputs[1], sx.outputs[0]), 2*math.pi), 0.5)   # 0..1
# lane lines: edges white solid at RI+0.6 / RO-0.6, dashed lanes every 3.6 m, double yellow at centre
mid = (RI+RO)/2
def band(c, wdt):
    return math_('LESS_THAN', math_('ABSOLUTE', math_('SUBTRACT', r, c)), wdt)
dash = math_('LESS_THAN', math_('FRACT', math_('DIVIDE', math_('MULTIPLY', ang, 2*math.pi*mid), 6.0)), 0.45)
white = math_('MAXIMUM', band(RI+0.7, 0.08), band(RO-0.7, 0.08))
for k in (1, 2):
    white = math_('MAXIMUM', white, math_('MULTIPLY', dash, band(RI+0.7+k*3.45, 0.07)))
    white = math_('MAXIMUM', white, math_('MULTIPLY', dash, band(mid+0.3+k*3.45, 0.07)))
yellow = math_('MAXIMUM', band(mid-0.15, 0.07), band(mid+0.15, 0.07))
val = N.new('ShaderNodeValue'); val.name = 'Build'; val.outputs[0].default_value = 1.0
paint = N.new('ShaderNodeValue'); paint.name = 'Paint'; paint.outputs[0].default_value = 1.0
built = math_('LESS_THAN', ang, val.outputs[0])
paint_on = math_('LESS_THAN', ang, paint.outputs[0])
mixd = N.new('ShaderNodeMix'); mixd.data_type = 'RGBA'; mixd.inputs[6].default_value = (*srgb('B98F5E'), 1)
L.new(built, mixd.inputs['Factor']); 
if asph_col: L.new(asph_col, mixd.inputs[7])
mw = N.new('ShaderNodeMix'); mw.data_type = 'RGBA'; L.new(mixd.outputs[2], mw.inputs[6]); mw.inputs[7].default_value = (0.9, 0.9, 0.88, 1)
L.new(math_('MULTIPLY', math_('MULTIPLY', white, paint_on), built), mw.inputs['Factor'])
my = N.new('ShaderNodeMix'); my.data_type = 'RGBA'; L.new(mw.outputs[2], my.inputs[6]); my.inputs[7].default_value = (*srgb('F2B705'), 1)
L.new(math_('MULTIPLY', math_('MULTIPLY', yellow, paint_on), built), my.inputs['Factor'])
L.new(my.outputs[2], p.inputs['Base Color'])
# embankment group (scaled in Z during construction via parent empty)
emb = bpy.data.objects.new('Embankment', None); sc.collection.objects.link(emb); link(emb, C_ROAD)
deck = annulus('RoadDeck', RI, RO, H, mat=M_ROAD); slope = annulus('Slope', RO, RS, H, 0.0, mat=M_GRASS)
shoulder = annulus('Shoulder', RO, RO+0.6, H, H, mat=M_CONC)
DX = -4.46
A_P = math.atan2(-math.sqrt(RI**2-DX**2), DX) % (2*math.pi)
wall = cyl_wall('RetainWall', RI, 0.0, H+0.35, mat=M_CONC, inward=False, skip=(A_P-0.095, A_P+0.095))
wall_top = annulus('WallTop', RI-0.25, RI, H+0.35, mat=M_CONC)
# jersey barriers: low concrete parapets on both deck edges and the median
def parapet(name, r0, r1, h):
    o1 = annulus(name+'_top', r0, r1, H+h); o2 = cyl_wall(name+'_a', r0, H, H+h, mat=None); o3 = cyl_wall(name+'_b', r1, H, H+h, mat=None, inward=False)
    for o in (o1, o2, o3): o.data.materials.append(M_CONC); link(o, C_ROAD); o.parent = emb
parapet('ParapetOuter', RO+0.1, RO+0.4, 0.85)
parapet('Median', mid-0.3, mid+0.3, 0.8)
for o in (deck, slope, shoulder, wall, wall_top): link(o, C_ROAD); o.parent = emb
# tunnel: concrete pipe along -Y under the deck (x=0), inner radius 0.95, from the wall to the slope foot
TR, TL0, TL1 = 0.98, RI-0.7, RS+1.0
PZ = TR-0.20   # pipe axis height: the walkway sits at ground level
bpy.ops.mesh.primitive_cylinder_add(radius=TR+0.18, depth=TL1-TL0, vertices=48, location=(DX, -(TL0+TL1)/2, PZ), rotation=(R_(90), 0, 0))
pipe = bpy.context.object; pipe.name = 'TunnelPipe'
bpy.ops.mesh.primitive_cylinder_add(radius=TR, depth=TL1-TL0+0.2, vertices=48, location=(DX, -(TL0+TL1)/2, PZ), rotation=(R_(90), 0, 0))
hole = bpy.context.object; hole.name = 'TunnelHole'
bm_ = pipe.modifiers.new('hole', 'BOOLEAN'); bm_.object = hole; bm_.operation = 'DIFFERENCE'; bm_.solver = 'EXACT'
pipe.data.materials.append(M_CONC); link(pipe, C_ROAD)
for o in (slope,):
    b = o.modifiers.new('tunnel', 'BOOLEAN'); b.object = hole; b.operation = 'DIFFERENCE'; b.solver = 'EXACT'
# concrete headwall portal filling the wall gap round the pipe mouth (manifold box -> clean boolean)
yw = -math.sqrt(RI**2-DX**2)
bpy.ops.mesh.primitive_cube_add(size=1, location=(DX, yw-0.05, (H+0.35)/2)); portal = bpy.context.object; portal.name = 'TunnelPortal'
portal.scale = (2*0.095*RI+0.5, 0.5, H+0.35); bpy.ops.object.transform_apply(scale=True)
b = portal.modifiers.new('hole', 'BOOLEAN'); b.object = hole; b.operation = 'DIFFERENCE'; b.solver = 'EXACT'
portal.data.materials.append(M_CONC); link(portal, C_ROAD); portal.parent = emb
hole.hide_render = True; hole.hide_viewport = False; hole.display_type = 'WIRE'; link(hole, C_ROAD)
# pipe floor: flat concrete walkway inside the pipe
bpy.ops.mesh.primitive_plane_add(size=1, location=(DX, -(TL0+TL1)/2, 0.006)); fl = bpy.context.object; fl.name = 'TunnelFloor'
fl.scale = (1.16, TL1-TL0, 1); fl.data.materials.append(M_CONC); link(fl, C_ROAD)
# warm practical lamps along the pipe crown
M_LAMP = flat('lamp', 'FFC27A', emit=12.0)
for i in range(6):
    y = -(TL0 + 2.5 + i*(TL1-TL0-5)/5)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.5, location=(DX, y, PZ+TR-0.07), rotation=(R_(90), 0, 0))
    l = bpy.context.object; l.name = f'TunnelLamp{i}'; l.data.materials.append(M_LAMP); link(l, C_ROAD)
    bpy.ops.object.light_add(type='POINT', location=(DX, y, PZ+TR-0.25)); pl = bpy.context.object; pl.name = f'TunnelLight{i}'
    pl.data.energy = 60; pl.data.color = srgb('FFD6A0'); pl.data.shadow_soft_size = 0.3; link(pl, C_ROAD)
# yard path: concrete stepping path from the tunnel mouth to the porch
bpy.ops.mesh.primitive_plane_add(size=1, location=(DX, -12.45, 0.015)); pth = bpy.context.object; pth.name = 'YardPath'
pth.scale = (1.4, 10.4, 1); pth.data.materials.append(pbr('paving', 'paving', 0.6, tint='#E8DCC8', coords='Object')); link(pth, C_EXT)
# service road outside the ring (S9/S10): straight along X at y=-53
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -53.0, 0.02)); srd = bpy.context.object; srd.name = 'ServiceRoad'
srd.scale = (220, 7.0, 1); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); srd.data.materials.append(pbr('asphalt_s', 'asphalt', 0.35, tint='#9AA3AD', coords='Object')); link(srd, C_EXT)
bpy.ops.mesh.primitive_plane_add(size=1, location=(DX, -(RS+0.5+ (53-3.5-RS-0.5)/2), 0.012)); sp_ = bpy.context.object; sp_.name = 'ServicePath'
sp_.scale = (1.4, 53-3.5-RS-0.5, 1); sp_.data.materials.append(bpy.data.materials['paving']); link(sp_, C_EXT)
json.dump(dict(DX=DX, TL0=TL0, TL1=TL1, RI=RI, RO=RO, RS=RS, H=H, TR=TR, mid=mid), open(OUT.replace('.blend', '_dims.json'), 'w'))
# ---------- render defaults
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.fps = 60
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
sc.cycles.samples = 64; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SET_OK')
