"""WTF-012 v201 stage 1: the lab set + props + monitor feeds.
blender -b --factory-startup --python set.py -- ASSETS_DIR TEX_DIR OUT.blend
ASSETS_DIR: sf/*.glb + sf2/*.glb (Sketchfab CC-BY via Objaverse), ph/ (Poly Haven CC0). TEX_DIR: game atlas + neuron screen."""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *
from mathutils import Vector, Euler
AS, TX, OUT = sys.argv[sys.argv.index('--') + 1:][:3]
SF = os.path.join(AS, 'sf'); SF2 = os.path.join(AS, 'sf2'); PH = os.path.join(AS, 'ph')
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene
C_SET = coll('SET'); C_PR = coll('PROPS'); C_DEV = coll('DEVICES')

# ---------- world + render
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links
env = N.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(PH, 'hdri', 'brown_photostudio_02_1k.hdr'))
L.new(env.outputs[0], N['Background'].inputs[0]); N['Background'].inputs[1].default_value = 0.2

# ---------- room: floor, back wall (y=+1.0), left wall (x=-3.2), right wall (x=+4.2), ceiling
def plane(name, size, loc, rot, mat, c=C_SET):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = (size[0], size[1], 1); link_to(o, c); o.data.materials.append(mat); return o
floor_m = mat_basic('FloorVinyl', '#7f9aa6', rough=0.35)
wall_m = mat_basic('WallPaint', '#8fd3dd', rough=0.8)
wall2_m = mat_basic('WallAccent', '#2aa7b8', rough=0.6)
plane('Floor', (14, 10), (0.5, -2.0, 0), (0, 0, 0), floor_m)
plane('BackWall', (14, 3.4), (0.5, 1.05, 1.7), (math.radians(90), 0, 0), wall_m)
plane('LeftWall', (8, 3.4), (-3.2, -2.5, 1.7), (math.radians(90), 0, math.radians(90)), wall_m)
plane('RightWall', (8, 3.4), (4.6, -2.5, 1.7), (math.radians(90), 0, math.radians(-90)), wall_m)
plane('Ceiling', (14, 10), (0.5, -2.0, 3.4), (math.radians(180), 0, 0), mat_basic('Ceil', '#f2f6f7', rough=0.9))
# teal accent band along the back wall (lab look) + skirting
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.5, 1.03, 2.35)); b = bpy.context.object; b.name = 'AccentBand'; b.scale = (14, 0.02, 0.22); link_to(b, C_SET); b.data.materials.append(wall2_m)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.5, 1.03, 0.05)); b = bpy.context.object; b.name = 'Skirting'; b.scale = (14, 0.03, 0.1); link_to(b, C_SET); b.data.materials.append(mat_basic('Skirt', '#3c4a52', 0.5))
# big daylight windows on the left wall (bright, cool) + ceiling light panels
win_m = emit_mat('WindowLight', '#eaf6ff', 4.0)
for k, y in enumerate((-0.4, -2.4)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(-3.18, y, 1.75), rotation=(math.radians(90), 0, math.radians(90)))
    o = bpy.context.object; o.name = f'Window{k}'; o.scale = (1.6, 1.6, 1); link_to(o, C_SET); o.data.materials.append(win_m)
    for j in range(5):   # mullions / blinds read
        bpy.ops.mesh.primitive_cube_add(size=1, location=(-3.15, y, 1.0 + j * 0.375)); m_ = bpy.context.object; m_.name = f'Mull{k}_{j}'
        m_.scale = (0.03, 1.66, 0.035); link_to(m_, C_SET); m_.data.materials.append(mat_basic('Frame', '#f4f7f8', 0.4))
panel_m = emit_mat('CeilPanel', '#ffffff', 6.0)
for k, (x, y) in enumerate([(-1.5, -0.3), (0.8, -0.3), (3.0, -0.3), (-1.5, -2.6), (0.8, -2.6), (3.0, -2.6)]):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, 3.38), rotation=(math.radians(180), 0, 0))
    o = bpy.context.object; o.name = f'CeilPanel{k}'; o.scale = (1.2, 0.6, 1); link_to(o, C_SET); o.data.materials.append(panel_m)
# key + fill area lights (camera side, warm key, cool rim)
def area(name, loc, rot, energy, size, col):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = srgb(col)
    o = bpy.data.objects.new(name, ld); o.location = loc; o.rotation_euler = rot; C_SET.objects.link(o); return o
area('Key', (-1.6, -3.0, 2.6), (math.radians(60), 0, math.radians(-30)), 650, 2.5, '#fff1e0')
area('Fill', (2.5, -3.2, 2.0), (math.radians(65), 0, math.radians(35)), 300, 3.0, '#e0f0ff')
area('Rim', (0.5, 0.6, 3.0), (math.radians(-30), 0, 0), 250, 3.0, '#c8f4ff')

# ---------- bench: scaled so the worktop is at 0.92 m (real lab bench), back against the wall
bench, _ = import_glb(os.path.join(SF, 'bench.glb'), C_SET, 'Bench', 2.62, 'x')
bench.scale = (bench.scale.x * 1.25, bench.scale.y * 1.0, bench.scale.z * 1.0)
bench.location = (0.0, 0.0, 0.0); bpy.context.view_layer.update()
pts = [o.matrix_world @ Vector(c) for o in bench.children_recursive if o.type == 'MESH' for c in o.bound_box]
ymax = max(p.y for p in pts); ymin = min(p.y for p in pts); zmin = min(p.z for p in pts)
bench.location = (0.0, 1.0 - ymax - 0.005, -zmin); bpy.context.view_layer.update()
FRONT = ymin + bench.location.y
def top_z(x, y):
    dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, *_ = sc.ray_cast(dg, Vector((x, y, 1.25)), Vector((0, 0, -1)))
    return loc.z if hit else None
TOP = max(min((o.matrix_world @ Vector(c)).z for c in o.bound_box) for o in bench.children_recursive if o.type == 'MESH' and o.name.startswith('inhalt') and max((o.matrix_world @ Vector(c)).y for c in o.bound_box) > 0) if False else None
TOP = top_z(0.0, FRONT + 0.12) or 0.0
print('BENCH_TOP', TOP, 'FRONT', FRONT, 'X', min(p.x for p in pts), max(p.x for p in pts))
for o in bench.children_recursive:
    if o.type == 'MESH':
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        zlo = min(p.z for p in bb); zhi = max(p.z for p in bb)
        if TOP - 0.01 < zlo < TOP + 0.05 and zhi < TOP + 0.45:
            o.hide_render = True; o.hide_viewport = True; print('HIDE_CLUTTER', o.name)

def place(path, name, size, axis, loc, rotz=0.0, c=C_PR):
    r, ms = import_glb(path, c, name, size, axis); r.location = (r.location.x + loc[0], r.location.y + loc[1], r.location.z + loc[2]); r.rotation_euler = (0, 0, math.radians(rotz))
    bpy.context.view_layer.update(); return r, ms
bpy.context.view_layer.update(); TOP = top_z(0.0, FRONT + 0.12); print('TOP2', TOP, top_z(-0.7, 0.4), top_z(0.9, 0.3))
TOPZ = TOP
mon1, m1 = place(os.path.join(SF, 'monitor.glb'), 'MonitorNeuro', 0.62, 'x', (-1.30, 0.42, TOPZ), 14)
mon2, m2 = place(os.path.join(SF, 'monitor.glb'), 'MonitorGame', 0.62, 'x', (0.45, 0.42, TOPZ), -8)
for o in m1 + m2:
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    print('MON', o.name, [s.material.name for s in o.material_slots if s.material], [round(min(p[i] for p in bb),3) for i in range(3)], [round(max(p[i] for p in bb),3) for i in range(3)])
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = -0.45
# ---------- screens: our own quads on the monitor faces
def screen_quad(mon_meshes, name, mat, inset=0.012):
    o = [m for m in mon_meshes if 'Decal' not in m.material_slots[0].material.name][0]
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    # the display face is the front (min y) of the upper part; find it by rays from the front
    root = o
    while root.parent: root = root.parent
    rz = root.rotation_euler.z
    for d_ in mon_meshes:
        if 'Decal' in d_.material_slots[0].material.name: d_.hide_render = True; d_.hide_viewport = True
    cx = sum(p.x for p in bb) / 8; zmax = max(p.z for p in bb)
    dg = bpy.context.evaluated_depsgraph_get()
    fwd = Vector((math.sin(rz), -math.cos(rz), 0))   # monitor faces -Y rotated by rz
    c0 = Vector((cx, sum(p.y for p in bb) / 8, zmax - 0.19))
    hit, loc, nrm, *_ = sc.ray_cast(dg, c0 + fwd * 0.6, -fwd)
    print('SCREEN_HIT', name, hit, loc, nrm)
    W_, H_ = 0.606, 0.384
    bpy.ops.mesh.primitive_plane_add(size=1); q = bpy.context.object; q.name = name; link_to(q, C_PR)
    q.scale = (W_, H_, 1); q.rotation_euler = (math.radians(90), 0, rz)
    q.location = loc + fwd * 0.004 + Vector((0, 0, 0.028)); q.data.materials.append(mat)
    return q
TEX = TX
mon1, m1 = mon1, m1

def screen_mat(name, img_path, atlas=False, strength=1.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    out = N['Material Output']; em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = strength; em.name = 'EM'
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.12
    mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.0
    L.new(em.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    tex = N.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(img_path); tex.name = 'SCREEN'
    tex.extension = 'CLIP'
    tc = N.new('ShaderNodeTexCoord')
    if not atlas:
        L.new(tc.outputs['UV'], tex.inputs['Vector']); L.new(tex.outputs[0], em.inputs['Color']); return m
    tex.interpolation = 'Closest'
    v = N.new('ShaderNodeValue'); v.name = 'GFRAME'; v.label = 'GFRAME'
    COLS, ROWS = 32, 33
    def M(op, a, b=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L.new(x, n.inputs[i])
        return n.outputs[0]
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['UV'], sep.inputs[0])
    # keep 0.5 px inside each tile (no bleeding from neighbours)
    ux = M('ADD', M('MULTIPLY', sep.outputs['X'], 1 - 1 / 256), 0.5 / 256)
    uy = M('ADD', M('MULTIPLY', sep.outputs['Y'], 1 - 1 / 144), 0.5 / 144)
    col = M('MODULO', v.outputs[0], COLS); row = M('FLOOR', M('DIVIDE', v.outputs[0], COLS))
    u = M('DIVIDE', M('ADD', ux, col), COLS)
    vv = M('SUBTRACT', 1.0, M('DIVIDE', M('ADD', M('SUBTRACT', 1.0, uy), row), ROWS))
    cmb = N.new('ShaderNodeCombineXYZ'); L.new(u, cmb.inputs['X']); L.new(vv, cmb.inputs['Y'])
    L.new(cmb.outputs[0], tex.inputs['Vector']); L.new(tex.outputs[0], em.inputs['Color'])
    return m
SCR_N = screen_quad(m1, 'ScreenNeuro', screen_mat('ScreenNeuroMat', os.path.join(TX, 'neuron_screen.png')))
SCR_G = screen_quad(m2, 'ScreenGame', screen_mat('ScreenGameMat', os.path.join(TX, 'game_atlas.png'), atlas=True, strength=1.8))

# ---------- chip dish (MEA): PCB carrier, opaque white culture ring, gold electrode grid, pink cell film
DX, DY = -0.12, 0.25
def cube(name, loc, sc_, mat, c=C_PR, bev=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name; o.scale = sc_
    link_to(o, c); o.data.materials.append(mat)
    if bev: bevel_all(o, bev, 2)
    return o
pcb = cube('ChipPCB', (DX, DY, TOPZ + 0.004), (0.11, 0.11, 0.008), mat_basic('PCB', '#1f8a5a', 0.45), bev=0.002)
for i in range(10):   # gold edge contacts
    for side in (-1, 1):
        cube(f'Pad{side}_{i}', (DX - 0.045 + i * 0.01, DY + side * 0.05, TOPZ + 0.0085), (0.006, 0.008, 0.001), mat_basic('Gold', '#e0b040', 0.25, 1.0))
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.032, depth=0.016, location=(DX, DY, TOPZ + 0.016))
ring = bpy.context.object; ring.name = 'CultureRing'; link_to(ring, C_PR)
sol = ring.modifiers.new('S', 'SOLIDIFY'); sol.thickness = 0.003
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
for p in ring.data.polygons: p.select = abs(p.normal.z) > 0.9
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='FACE'); bpy.ops.object.mode_set(mode='OBJECT')
ring.data.materials.append(mat_basic('RingWhite', '#f2f4f6', 0.3))
chip = cube('ChipDie', (DX, DY, TOPZ + 0.0085), (0.028, 0.028, 0.002), mat_basic('Die', '#2b2f3a', 0.3, 0.6))
# cell film: pink culture with neurons (texture), sits on the die
bpy.ops.mesh.primitive_circle_add(vertices=64, radius=0.0295, fill_type='NGON', location=(DX, DY, TOPZ + 0.0098))
film = bpy.context.object; film.name = 'CellFilm'; link_to(film, C_PR)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.cube_project(cube_size=0.059); bpy.ops.object.mode_set(mode='OBJECT')
fm = bpy.data.materials.new('CellFilmMat'); fm.use_nodes = True; Nf = fm.node_tree.nodes; Lf = fm.node_tree.links
t = Nf.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TX, 'cell_film.png'))
tc = Nf.new('ShaderNodeTexCoord'); mpn = Nf.new('ShaderNodeMapping'); mpn.inputs['Location'].default_value = (0.5, 0.5, 0); mpn.inputs['Scale'].default_value = (1 / 0.059, 1 / 0.059, 1)
Lf.new(tc.outputs['Object'], mpn.inputs[0]); Lf.new(mpn.outputs[0], t.inputs[0])
Pf = Nf['Principled BSDF']; Lf.new(t.outputs[0], Pf.inputs['Base Color']); Pf.inputs['Roughness'].default_value = 0.25; Pf.inputs['Coat Weight'].default_value = 0.6
Pf.inputs['Subsurface Weight'].default_value = 0.3
film.data.materials.append(fm)
# electrode grid (8x8 gold dots) under the film, visible as raised bumps through gaps + 4 electrode GROUP glows (keyed in film.py)
for gx in range(8):
    for gy in range(8):
        x = DX - 0.021 + gx * 0.006; y = DY - 0.021 + gy * 0.006
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.0011, depth=0.0006, location=(x, y, TOPZ + 0.0102))
        e = bpy.context.object; e.name = f'Elec_{gx}_{gy}'; link_to(e, C_PR); e.data.materials.append(bpy.data.materials['Gold'])
for gi, (ox, oy) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)]):
    m_ = emit_mat(f'ZoneGlow{gi}', '#30e8ff', 0.0)
    bpy.ops.mesh.primitive_plane_add(size=0.022, location=(DX + ox * 0.0118, DY + oy * 0.0118, TOPZ + 0.0104))
    z = bpy.context.object; z.name = f'Zone{gi}'; link_to(z, C_DEV)
    m_.blend_method = 'BLEND' if hasattr(m_, 'blend_method') else None
    # glow = emission mixed with transparent so the film reads under it
    Nn = m_.node_tree.nodes; Ln = m_.node_tree.links
    Nn['E'].inputs['Strength'].default_value = 2.2
    tr = Nn.new('ShaderNodeBsdfTransparent'); mx = Nn.new('ShaderNodeMixShader'); mx.name = 'ZMIX'; mx.inputs[0].default_value = 0.0
    Ln.new(tr.outputs[0], mx.inputs[1]); Ln.new(Nn['E'].outputs[0], mx.inputs[2]); Ln.new(mx.outputs[0], Nn['Material Output'].inputs[0])
    z.data.materials.append(m_)
# ribbon cable from the chip carrier to the game monitor's base (a flat grey/rainbow ribbon on the bench)
crv = bpy.data.curves.new('RibbonC', 'CURVE'); crv.dimensions = '3D'; sp = crv.splines.new('BEZIER')
cpts = [(DX + 0.06, DY, TOPZ + 0.004), (0.16, 0.30, TOPZ + 0.003), (0.38, 0.40, TOPZ + 0.003)]
sp.bezier_points.add(len(cpts) - 1)
for bp, p in zip(sp.bezier_points, cpts): bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
crv.extrude = 0.012; crv.bevel_depth = 0.0; crv.twist_mode = 'Z_UP'
rib = bpy.data.objects.new('Ribbon', crv); C_PR.objects.link(rib); rib.data.materials.append(mat_basic('RibbonMat', '#9aa3ad', 0.5))
# a cyan pulse dot that travels along the ribbon (keyed in film.py along the curve via Follow Path)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.006, location=(0, 0, 0)); pulse = bpy.context.object; pulse.name = 'Pulse'; link_to(pulse, C_DEV)
pulse.data.materials.append(emit_mat('PulseMat', '#30f0ff', 30.0))
fp = pulse.constraints.new('FOLLOW_PATH'); fp.target = rib; fp.use_fixed_location = True; fp.name = 'FP'
# chip label card leaning beside the dish
bpy.ops.mesh.primitive_plane_add(size=1, location=(DX - 0.11, DY - 0.03, TOPZ + 0.03), rotation=(math.radians(75), 0, math.radians(12)))
lab = bpy.context.object; lab.name = 'ChipLabel'; lab.scale = (0.08, 0.025, 1); link_to(lab, C_PR)
lab.data.materials.append(screen_mat('ChipLabelMat', os.path.join(TX, 'label_chip.png'), strength=0.0))
lm = lab.data.materials[0]; Nl = lm.node_tree.nodes; Ll = lm.node_tree.links
pb_ = Nl.new('ShaderNodeBsdfPrincipled'); Ll.new(Nl['SCREEN'].outputs[0], pb_.inputs['Base Color']); Ll.new(pb_.outputs[0], Nl['Material Output'].inputs[0])
bpy.ops.mesh.primitive_cube_add(size=1, location=(DX - 0.11, DY - 0.02, TOPZ + 0.004)); st_ = bpy.context.object; st_.scale = (0.085, 0.03, 0.008); st_.name = 'LabelStand'; link_to(st_, C_PR); st_.data.materials.append(mat_basic('StandW', '#e8ecef', 0.4))

# ---------- microscope (left), interface box
mic, _ = place(os.path.join(SF, 'microscope.glb'), 'Microscope', 0.38, 'z', (-0.70, 0.45, TOPZ), 25)
box = cube('InterfaceBox', (0.0, 0.62, TOPZ + 0.06), (0.26, 0.2, 0.12), mat_basic('BoxGrey', '#dfe5ea', 0.35), bev=0.01)
for i in range(4):
    cube(f'BoxLed{i}', (-0.08 + i * 0.05, 0.519, TOPZ + 0.09), (0.02, 0.004, 0.008), emit_mat(f'Led{i}', ['#30f0ff', '#40ff80', '#30f0ff', '#ffb020'][i], 8.0))
# ---------- brain model on a display stand (right of the game monitor)
br, _ = place(os.path.join(SF2, 'brain.glb'), 'BrainModel', 0.16, 'max', (-0.40, 0.22, TOPZ + 0.10), 20)
cube('BrainStand', (-0.40, 0.22, TOPZ + 0.05), (0.1, 0.1, 0.1), mat_basic('StandBlack', '#26313a', 0.3), bev=0.006)
# ---------- donor blood tubes in a rack (right) with the DONOR 001 label
rack = cube('TubeRack', (1.42, 0.22, TOPZ + 0.035), (0.2, 0.06, 0.07), mat_basic('RackBlue', '#2a8fd6', 0.4), bev=0.004)
for i in range(5):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0075, depth=0.1, location=(1.34 + i * 0.04, 0.22, TOPZ + 0.075))
    tb = bpy.context.object; tb.name = f'Tube{i}'; link_to(tb, C_PR); tb.data.materials.append(mat_basic('BloodTube', '#a3101c', 0.15, coat=1.0))
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0085, depth=0.018, location=(1.34 + i * 0.04, 0.22, TOPZ + 0.132))
    cp = bpy.context.object; cp.name = f'Cap{i}'; link_to(cp, C_PR); cp.data.materials.append(mat_basic('CapPurple', '#7a3cc8', 0.4))
bpy.ops.mesh.primitive_plane_add(size=1, location=(1.42, 0.188, TOPZ + 0.035), rotation=(math.radians(90), 0, 0))
dl = bpy.context.object; dl.name = 'DonorLabel'; dl.scale = (0.12, 0.06, 1); link_to(dl, C_PR)
dmm = screen_mat('DonorLabelMat', os.path.join(TX, 'label_donor.png'), strength=0.0); Nl = dmm.node_tree.nodes; Ll = dmm.node_tree.links
pb_ = Nl.new('ShaderNodeBsdfPrincipled'); Ll.new(Nl['SCREEN'].outputs[0], pb_.inputs['Base Color']); Ll.new(pb_.outputs[0], Nl['Material Output'].inputs[0])
dl.data.materials.append(dmm)
# ---------- IV stand + blood bag (floor, right, beside the CEO)
ivs, _ = place(os.path.join(SF2, 'ivstand.glb'), 'IVStand', 1.9, 'z', (2.25, -0.05, 0), 0)
bpy.context.view_layer.update()
ivm = [o for o in ivs.children_recursive if o.type == 'MESH']; ivp = [o.matrix_world @ Vector(c) for o in ivm for c in o.bound_box]
ivtop = max(p.z for p in ivp); print('IV_TOP', ivtop)
bag = cube('BloodBag', (2.25 + 0.0, -0.05 - 0.03, ivtop - 0.32), (0.13, 0.022, 0.2), mat_basic('BagBlood', '#8e0d18', 0.12, coat=1.0), bev=0.02)
bpy.ops.mesh.primitive_plane_add(size=1, location=(2.25, -0.05 - 0.043, ivtop - 0.33), rotation=(math.radians(90), 0, 0))
bl = bpy.context.object; bl.name = 'BagLabel'; bl.scale = (0.11, 0.055, 1); link_to(bl, C_PR); bl.data.materials.append(bpy.data.materials['DonorLabelMat'])
bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.003, depth=0.12, location=(2.25, -0.08, ivtop - 0.17))
hk = bpy.context.object; hk.name = 'BagHook'; link_to(hk, C_PR); hk.data.materials.append(mat_basic('Chrome', '#d8dde2', 0.2, 1.0))

# ================= v203 additions (director full audit, Dec 28) =================
SF3 = os.path.join(AS, 'sf3')
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
fnt = bpy.data.fonts.load(FONT)
def text3d(name, body, size, loc, rot=(math.radians(90), 0, 0), extrude=0.012, mat=None, mat_side=None, c=C_DEV):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.font = fnt; cu.size = size; cu.extrude = extrude
    cu.bevel_depth = extrude * 0.25; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    o = bpy.data.objects.new(name, cu); c.objects.link(o); o.location = loc; o.rotation_euler = rot
    if mat: o.data.materials.append(mat)
    if mat_side: o.data.materials.append(mat_side)
    return o
# 1) the 200,000 count as 3D numbers mounted on the back wall above MAIN (no flat HUD)
num_face = mat_basic('NumFace', '#ffffff', 0.3, emit=1.2, emit_col='#ffffff')
num_side = mat_basic('NumSide', '#1aa6b8', 0.35)
WALLX = float(os.environ.get('WALLX', '-0.80')); WALLZ = float(os.environ.get('WALLZ', '2.06'))
for nm, body in (('Num50k', '50,000'), ('Num120k', '120,000'), ('Num200k', '200,000')):
    t = text3d(nm, body, 0.105, (WALLX, 0.90, WALLZ), mat=num_face, mat_side=num_side)
    t.data.extrude = 0.025
sub = text3d('NumSub', 'LIVING HUMAN BRAIN CELLS', 0.036, (WALLX, 0.90, WALLZ - 0.085), mat=num_face, mat_side=num_side)
# 2) eye / ear / hand anatomy models on display stands beside the chip, each crossed out by a red 3D X on its word
stand_m = bpy.data.materials['StandBlack']
x_m = emit_mat('CrossRed', '#ff2a3c', 6.0)
PROPS3 = [('ModelEye', 'eye.glb', 0.055, 0.06), ('ModelEar', 'ear.glb', 0.075, 0.17), ('ModelHand', 'hand.glb', 0.10, 0.28)]
for nm, fn, size, x in PROPS3:
    cube(nm + 'Stand', (x, 0.10, TOPZ + 0.025), (0.06, 0.06, 0.05), stand_m, bev=0.004)
    r, ms = place(os.path.join(SF3, fn), nm, size, 'max', (x, 0.10, TOPZ + 0.05), 0)
    for o in ms:
        for sl in o.material_slots:
            m0 = sl.material
            if not (m0 and m0.use_nodes and 'Principled BSDF' in m0.node_tree.nodes): continue
            m = m0.copy(); m.name = nm + '_' + m0.name; sl.material = m          # own copy per prop (keyed separately)
            N = m.node_tree.nodes; L = m.node_tree.links; Pp = N['Principled BSDF']; Pp.inputs['Roughness'].default_value = 0.4
            rim = N.new('ShaderNodeValue'); rim.name = 'PROP_RIM'; off = N.new('ShaderNodeValue'); off.name = 'PROP_OFF'
            lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.25
            pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.5; L.new(lw.outputs['Facing'], pw.inputs[0])
            mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(pw.outputs[0], mu.inputs[0]); L.new(rim.outputs[0], mu.inputs[1])
            mu2 = N.new('ShaderNodeMath'); mu2.operation = 'MULTIPLY'; mu2.inputs[1].default_value = 9.0; L.new(mu.outputs[0], mu2.inputs[0])
            Pp.inputs['Emission Color'].default_value = (*srgb('#ff2a3c'), 1); L.new(mu2.outputs[0], Pp.inputs['Emission Strength'])
            # switch off: base colour -> dull grey
            bc = Pp.inputs['Base Color']; src = bc.links[0].from_socket if bc.is_linked else None
            mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(off.outputs[0], mx.inputs[0])
            if src: L.new(src, mx.inputs[6])
            else: mx.inputs[6].default_value = bc.default_value[:]
            mx.inputs[7].default_value = (0.09, 0.09, 0.10, 1); L.new(mx.outputs[2], bc)
    # red X in front of the model (two crossed bars), scale keyed 0 -> 1 in film.py
    xr = bpy.data.objects.new(nm + 'X', None); C_DEV.objects.link(xr); xr.location = (x, 0.10 - 0.045, TOPZ + 0.05 + size * 0.5)
    for k, ang in enumerate((45, -45)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); b = bpy.context.object; b.name = f'{nm}X{k}'
        b.scale = (size * 1.25, 0.006, 0.010); b.rotation_euler = (0, math.radians(ang), 0); link_to(b, C_DEV)
        b.data.materials.append(x_m); b.parent = xr
    xr.scale = (0.001, 0.001, 0.001)
# 3) brain model: its OWN outline glows neon red on "never" (inverted-hull rim, client highlight style) + a red X
def neon_outline(src_root, name, hexc, thick=0.0025):
    ms = [o for o in src_root.children_recursive if o.type == 'MESH' and not any(k in o.name.upper() for k in ('INSIDE', 'MENINGES')) and not o.hide_render]
    m = bpy.data.materials.new(name + 'Mat'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    geo = N.new('ShaderNodeNewGeometry'); em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb(hexc), 1)
    em.inputs['Strength'].default_value = 8.0; tr = N.new('ShaderNodeBsdfTransparent')
    mx = N.new('ShaderNodeMixShader'); L.new(geo.outputs['Backfacing'], mx.inputs[0]); L.new(em.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2])   # inverted hull: only the far (front-facing) shell shows = rim
    fade = N.new('ShaderNodeMixShader'); fade.name = 'FADE'; fade.inputs[0].default_value = 0.0
    tr2 = N.new('ShaderNodeBsdfTransparent'); L.new(tr2.outputs[0], fade.inputs[1]); L.new(mx.outputs[0], fade.inputs[2])
    L.new(fade.outputs[0], N['Material Output'].inputs[0])
    for o in ms:
        d = o.copy(); d.data = o.data.copy(); d.name = name + '_' + o.name; C_DEV.objects.link(d)
        d.data.materials.clear(); d.data.materials.append(m)
        so = d.modifiers.new('Hull', 'SOLIDIFY'); so.thickness = thick; so.offset = 1.0; so.use_flip_normals = True; so.use_rim = False
        so.material_offset = 0
    return m
# rim glow inside the brain's own materials (its own outline glows; colours kept). Value node 'BRAIN_FADE' keyed in film.py.
fade_holder = bpy.data.materials.new('BrainNeonMat'); fade_holder.use_nodes = True
fv = fade_holder.node_tree.nodes.new('ShaderNodeValue'); fv.name = 'FADE_SRC'
seen = set()
for o in [o for o in br.children_recursive if o.type == 'MESH']:
    for sl in o.material_slots:
        m = sl.material
        if not m or m.name in seen or not m.use_nodes or 'Principled BSDF' not in m.node_tree.nodes: continue
        seen.add(m.name); N = m.node_tree.nodes; L = m.node_tree.links; Pp = N['Principled BSDF']
        lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.25
        pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.5; L.new(lw.outputs['Facing'], pw.inputs[0])
        fd = N.new('ShaderNodeValue'); fd.name = 'BRAIN_FADE'; fd.outputs[0].default_value = 0.0
        mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(pw.outputs[0], mu.inputs[0]); L.new(fd.outputs[0], mu.inputs[1])
        mu2 = N.new('ShaderNodeMath'); mu2.operation = 'MULTIPLY'; mu2.inputs[1].default_value = 9.0; L.new(mu.outputs[0], mu2.inputs[0])
        Pp.inputs['Emission Color'].default_value = (*srgb('#ff2a3c'), 1); L.new(mu2.outputs[0], Pp.inputs['Emission Strength'])
print('BRAIN_RIM_MATS', sorted(seen))
bx = bpy.data.objects.new('BrainX', None); C_DEV.objects.link(bx); bx.location = (-0.40, 0.22 - 0.10, TOPZ + 0.18)
for k, ang in enumerate((45, -45)):
    bpy.ops.mesh.primitive_cube_add(size=1); b = bpy.context.object; b.name = f'BrainX{k}'
    b.scale = (0.13, 0.006, 0.010); b.rotation_euler = (0, math.radians(ang), 0); link_to(b, C_DEV); b.data.materials.append(x_m); b.parent = bx
bx.scale = (0.001, 0.001, 0.001)
# 4) the DONOR 001 tube the CEO holds up (parented to his hand in film.py)
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.009, depth=0.11, location=(0, 0, 0)); ct = bpy.context.object; ct.name = 'CEOTube'; link_to(ct, C_PR)
ct.data.materials.append(bpy.data.materials['BloodTube'])
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0102, depth=0.02, location=(0, 0, 0.063)); cc = bpy.context.object; cc.name = 'CEOTubeCap'; link_to(cc, C_PR)
cc.data.materials.append(bpy.data.materials['CapPurple']); cc.parent = ct
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.0095, 0.0), rotation=(math.radians(90), 0, 0)); cl_ = bpy.context.object; cl_.name = 'CEOTubeLabel'
cl_.scale = (0.016, 0.05, 1); cl_.rotation_euler = (math.radians(90), 0, 0); link_to(cl_, C_PR); cl_.data.materials.append(bpy.data.materials['DonorLabelMat']); cl_.parent = ct

print('SET_DONE')
bpy.ops.wm.save_as_mainfile(filepath=OUT)
