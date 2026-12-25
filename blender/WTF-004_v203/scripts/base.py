"""WTF-004 v201 stage 1: base scene.
blender -b CantBlink_v201_60fps.blend --python base.py -- PH_DIR TEX_DIR OUT.blend
Reuses the packed C25 CantBlink v201 file (MAIN + WOMAN rigs, exam room, bedroom, eye macro). Strips the C25 story
(OR, corridor, story props, devices, all animation), restores each set's static visibility, and adds the CC0 riverbank."""
import bpy, sys, os, math, random
from mathutils import Vector as V, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lib import *
A = sys.argv[sys.argv.index('--') + 1:]
PH, TEX, OUT = [os.path.abspath(x) for x in A[:3]]
sc = bpy.context.scene; OB = bpy.data.objects
rnd = random.Random(404)

# ---------------------------------------------------------------- 1. remember static visibility per set, then strip animation
SET_VIS_FRAME = {'EXAM': 200, 'BED': 2200, 'EYE': 10, 'CHAR': 200}
static_hidden = {}
for cn, f in SET_VIS_FRAME.items():
    sc.frame_set(f)
    for o in bpy.data.collections[cn].all_objects:
        static_hidden[o.name] = o.hide_render
for o in list(OB):
    if o.animation_data: o.animation_data_clear()
    if o.type in ('CAMERA', 'LIGHT') and o.data.animation_data: o.data.animation_data_clear()
for m in bpy.data.materials:
    if m.node_tree and m.node_tree.animation_data: m.node_tree.animation_data_clear()
for k in bpy.data.shape_keys:
    if k.animation_data: k.animation_data_clear()
for c in bpy.data.curves:
    if c.animation_data: c.animation_data_clear()
ng = sc.compositing_node_group
if ng and ng.animation_data: ng.animation_data_clear()
# delete the C25-only sets / props / devices
def kill_coll(cn):
    c = bpy.data.collections.get(cn)
    if not c: return
    for o in list(c.all_objects): bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(c)
for cn in ('OR', 'CORR', 'FX', 'DEVICES'): kill_coll(cn)
for n in ('BrowRingS17', 'EyeRingS17', 'EyesRingS18', 'MonLidRing', 'HeartOffice', 'Main_ScrubCap', 'FilmCam'):
    if OB.get(n): bpy.data.objects.remove(OB[n], do_unlink=True)
for o in list(OB):
    if o.name.startswith(('Whisper', 'HeartBed', 'Laptop', 'MainKey', 'MainRim', 'WomanKey', 'WomanRim', 'TabLoop')):
        bpy.data.objects.remove(o, do_unlink=True)
for o in list(OB):
    if o.name in static_hidden:
        o.hide_render = o.hide_viewport = static_hidden[o.name]
# the bedroom's own asset laptop stays hidden (was hidden in C25 too), sling / slot / ghost / rings of the C25 macro hidden
for n in ('MissingMuscleSlot', 'SlotRecess', 'GhostLevator', 'SlingCurve', 'RingLid', 'RingBrow', 'RingAlarm', 'Frontalis', 'TissueBed'):
    if OB.get(n): OB[n].hide_render = OB[n].hide_viewport = True
def mv(mat, label):
    m = bpy.data.materials.get(mat)
    return m.node_tree.nodes[label].outputs[0] if m and label in m.node_tree.nodes else None
for mat, lab in (('EyeSkin', 'WINDOW'), ('SlotGlow', 'SLOT'), ('SlotRecess', 'RECESS'), ('GhostLevator', 'GHOST'), ('Frontalis', 'MUSCLE'),
                 ('SlingGlow', 'SLING'), ('SlingGlow', 'CHEV')):
    s = mv(mat, lab)
    if s: s.default_value = 0.0
bpy.data.orphans_purge(do_recursive=True)

C_RIV = coll('RIVER'); C_PROP = coll('PROPS'); C_DEV = coll('DEVICES')

# ---------------------------------------------------------------- 2. riverbank (CC0 Poly Haven), centred on R0, MAIN faces +Y (the water)
R0 = V((100, 0, 0))
def append_all(blend, pred=lambda n: True):
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if pred(n)]
    obs = [o for o in dst.objects if o is not None]
    keep = []
    for o in obs:
        if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o); continue
        C_RIV.objects.link(o); keep.append(o)
    return keep
def ph(a): return f'{PH}/{a}/{a}_1k.blend'
def roots(obs): return [o for o in obs if o.parent is None or o.parent not in obs]
def place(obs, loc, rz=0.0, s=1.0):
    for o in roots(obs):
        o.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(s, 4) @ o.matrix_world
def inst(src_obs, loc, rz, s, pick=True):
    new = []
    for o in ([rnd.choice(roots(src_obs))] if pick else roots(src_obs)):
        n = o.copy(); C_RIV.objects.link(n)
        n.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(s, 4) @ o.matrix_world
        new.append(n)
    return new

# ground: forest-ground material on a gently uneven plane that ends at the water's edge (y = 1.25), a bank lip, then water
gm = None
gobs = append_all(ph('forrest_ground_01'))   # material-only blend: borrow its material from any mesh
for o in gobs:
    if o.type == 'MESH' and o.data.materials: gm = o.data.materials[0]
for o in gobs: bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=80, y_subdivisions=60, size=1)
G = bpy.context.object; G.name = 'RV_ground'; link(G, C_RIV)
G.scale = (40, 30, 1); bpy.ops.object.transform_apply(scale=True)
for v in G.data.vertices:
    x, y = v.co.x, v.co.y
    v.co.y = y - 13.75                              # spans y -28.75 .. 1.25
    yy = v.co.y
    v.co.z = 0.04 * math.sin(x * 1.3) * math.cos(yy * 1.1) + (0.0 if yy < 0.9 else -0.55 * (yy - 0.9))
G.location = R0; G.data.materials.clear()
gm = bpy.data.materials.new('RV_ground_m'); gm.use_nodes = True; Ng = gm.node_tree.nodes; Lg = gm.node_tree.links
pg_ = Ng['Principled BSDF']; pg_.inputs['Roughness'].default_value = 0.85
tcg = Ng.new('ShaderNodeTexCoord'); n1 = Ng.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 1.2; n1.inputs['Detail'].default_value = 8
n2 = Ng.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 40; n2.inputs['Detail'].default_value = 4
Lg.new(tcg.outputs['Object'], n1.inputs['Vector']); Lg.new(tcg.outputs['Object'], n2.inputs['Vector'])
rg = Ng.new('ShaderNodeValToRGB'); rg.color_ramp.elements[0].color = (*srgb('#4C7A22'), 1); rg.color_ramp.elements[1].color = (*srgb('#8DB33A'), 1)
rg.color_ramp.elements.new(0.75).color = (*srgb('#7A6A3A'), 1)
Lg.new(n1.outputs['Fac'], rg.inputs[0]); Lg.new(rg.outputs[0], pg_.inputs['Base Color'])
bg_ = Ng.new('ShaderNodeBump'); bg_.inputs['Strength'].default_value = 0.6; Lg.new(n2.outputs['Fac'], bg_.inputs['Height']); Lg.new(bg_.outputs['Normal'], pg_.inputs['Normal'])
G.data.materials.append(gm)
for p in G.data.polygons: p.use_smooth = True
# UV: grid UVs repeat the texture once -> scale the mapping so the ground reads at ~1 m tiles
if gm:
    N = gm.node_tree.nodes
    mp = next((n for n in N if n.type == 'MAPPING'), None)
    if mp: mp.inputs['Scale'].default_value = (40, 30, 1)
    for n in N:
        if n.type == 'DISPLACEMENT': n.inputs['Scale'].default_value = 0.0
# water: wide glossy plane, slow moving ripples (keyed in the anim pass), teal-green, bright sky reflections
bpy.ops.mesh.primitive_plane_add(size=1); W_ = bpy.context.object; W_.name = 'RV_water'; link(W_, C_RIV)
W_.scale = (60, 40, 1); bpy.ops.object.transform_apply(scale=True); W_.location = R0 + V((0, 21.0, -0.16))
wm = bpy.data.materials.new('RV_water_m'); wm.use_nodes = True; Nw = wm.node_tree.nodes; Lw = wm.node_tree.links
pw = Nw['Principled BSDF']; pw.inputs['Base Color'].default_value = (*srgb('#1F5A55'), 1); pw.inputs['Roughness'].default_value = 0.04
pw.inputs['Specular IOR Level'].default_value = 0.5
tc = Nw.new('ShaderNodeTexCoord'); mpw = Nw.new('ShaderNodeMapping'); mpw.name = 'RIPPLE_MAP'; Lw.new(tc.outputs['Object'], mpw.inputs['Vector'])
nz = Nw.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.9; nz.inputs['Detail'].default_value = 6; Lw.new(mpw.outputs['Vector'], nz.inputs['Vector'])
bm_ = Nw.new('ShaderNodeBump'); bm_.inputs['Strength'].default_value = 0.18; Lw.new(nz.outputs['Fac'], bm_.inputs['Height']); Lw.new(bm_.outputs['Normal'], pw.inputs['Normal'])
W_.data.materials.append(wm)
# far bank: a strip of ground + trees across the water so the background is not empty water/sky
bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=6, size=1); FB = bpy.context.object; FB.name = 'RV_farbank'; link(FB, C_RIV)
FB.scale = (60, 6, 1); bpy.ops.object.transform_apply(scale=True)
gm = bpy.data.materials['RV_ground_m']
for v in FB.data.vertices: v.co.z = 0.3 + 0.5 * (v.co.y + 3) / 6 + 0.1 * math.sin(v.co.x * 0.7)
FB.location = R0 + V((0, 17.0, -0.25)); FB.data.materials.append(gm if gm else flat('RV_fb', '#4E6A2A', 0.9))
for p in FB.data.polygons: p.use_smooth = True

tree = append_all(ph('shrub_01'), lambda n: n in ('shrub_01_h_LOD1', 'shrub_01_g_LOD1'))
shrub = append_all(ph('shrub_01'), lambda n: n.endswith('_LOD2') and n[9] in 'ghi')
fern = append_all(ph('fern_02'))
grass = append_all(ph('grass_medium_01'), lambda n: n.endswith('_LOD1'))
rocks = append_all(ph('rock_moss_set_01'), lambda n: 'LOD0' not in n and 'LOD2' not in n and 'LOD3' not in n)
bark = []
for o in roots(tree + shrub + fern + grass + rocks): o.location = (0, 0, 0)
LIBPOS = V((100, -60, -20))     # source copies parked out of view (hidden)
def park(obs):
    for o in roots(obs): o.location = LIBPOS
    for o in obs: o.hide_render = o.hide_viewport = True
# hero tree behind-left of MAIN (its leafy branch reaches over his head), more trees on the near bank and far bank
T1 = inst(tree, R0 + V((-1.75, 0.10, 0)), math.radians(30), 2.4)
for loc, rz, s in (((-6.5, -2.5, 0), 1.2, 1.3), ((5.5, -3.0, 0), 2.4, 1.2), ((-9, 0.2, 0), 0.4, 1.1), ((9.5, -0.5, 0), 3.0, 1.25),
                   ((-14, 16.5, 0.6), 0.7, 1.6), ((-7, 17.5, 0.7), 2.0, 1.8), ((0.5, 18.5, 0.8), 1.1, 1.7), ((8, 17.2, 0.6), 2.9, 1.6),
                   ((15, 18.0, 0.7), 0.2, 1.9), ((-3.5, 19.5, 0.9), 2.6, 1.5), ((4.5, 20.0, 0.9), 1.8, 1.6)):
    inst(tree, R0 + V(loc), rz, s * 2.2)
for i in range(16):
    x = rnd.uniform(-10, 10); y = rnd.uniform(-6, 0.4)
    if abs(x) < 1.0 and y > -1.5: continue
    inst(shrub, R0 + V((x, y, 0)), rnd.uniform(0, 6.3), rnd.uniform(0.7, 1.2))
for i in range(30):
    x = rnd.uniform(-6, 6); y = rnd.uniform(-4, 1.0)
    if abs(x) < 0.7 and -0.8 < y < 0.8: continue
    inst(fern, R0 + V((x, y, 0)), rnd.uniform(0, 6.3), rnd.uniform(0.8, 1.3))
for i in range(900):
    if i < 500: x = rnd.uniform(-3.5, 3.5); y = rnd.uniform(-2.5, 1.15)
    else: x = rnd.uniform(-8, 8); y = rnd.uniform(-6, 1.15)
    if abs(x) < 0.45 and -0.45 < y < 0.45: continue          # MAIN's footprint stays clear
    inst(grass, R0 + V((x, y, 0.0 if y < 0.9 else -0.5 * (y - 0.9))), rnd.uniform(0, 6.3), rnd.uniform(0.8, 1.4))
for i in range(18):
    x = -8 + i * 0.95 + rnd.uniform(-0.3, 0.3)
    inst(rocks, R0 + V((x, 1.32 + rnd.uniform(-0.1, 0.12), -0.18)), rnd.uniform(0, 6.3), rnd.uniform(0.35, 0.6))
park(tree); park(shrub); park(fern); park(grass); park(rocks)

# sun + sky: HDRI on the world (camera sees it only in river frames, keyed in the anim pass), warm sun lamp
w = sc.world; Nn = w.node_tree.nodes; Ln = w.node_tree.links
env = Nn.new('ShaderNodeTexEnvironment'); env.name = 'RIVER_ENV'; env.image = bpy.data.images.load(f'{PH}/hdri/monbachtal_riverbank_2k.hdr')
bgR = Nn.new('ShaderNodeBackground'); bgR.name = 'RIVER_BG'; bgR.inputs['Strength'].default_value = 1.6; Ln.new(env.outputs['Color'], bgR.inputs['Color'])
mapE = Nn.new('ShaderNodeMapping'); tcE = Nn.new('ShaderNodeTexCoord'); Ln.new(tcE.outputs['Generated'], mapE.inputs['Vector']); Ln.new(mapE.outputs['Vector'], env.inputs['Vector'])
mapE.inputs['Rotation'].default_value = (0, 0, math.radians(200))
outn = Nn['World Output']; old = outn.inputs['Surface'].links[0].from_socket
mxR = Nn.new('ShaderNodeMixShader'); mxR.name = 'RIVER_MIX'; Ln.new(old, mxR.inputs[1]); Ln.new(bgR.outputs[0], mxR.inputs[2]); Ln.new(mxR.outputs[0], outn.inputs['Surface'])
mxR.inputs[0].default_value = 0.0
sun = OB.new('RV_sun', bpy.data.lights.new('RV_sun', 'SUN')); C_RIV.objects.link(sun)
sun.data.energy = 4.0; sun.data.angle = math.radians(2.5); sun.data.color = srgb('#FFF0D8')
sun.rotation_euler = Euler((math.radians(50), 0, math.radians(-150)))

fillR = OB.new('RV_fill', bpy.data.lights.new('RV_fill', 'AREA')); C_RIV.objects.link(fillR)
fillR.data.energy = 320; fillR.data.size = 3; fillR.data.color = srgb('#DDEBFF'); fillR.location = R0 + V((2.2, 2.4, 2.4))
fillR.rotation_euler = (R0 + V((0, 0, 1.4)) - fillR.location).to_track_quat('-Z', 'Y').to_euler()

# ---------------------------------------------------------------- 3. props
def mat_pbsdf(name, hexc, rough=0.5, metal=0.0, coat=0.0, emis=0.0, ehex=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*srgb(hexc), 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    p.inputs['Coat Weight'].default_value = coat
    if emis: p.inputs['Emission Color'].default_value = (*srgb(ehex or hexc), 1); p.inputs['Emission Strength'].default_value = emis
    return m
def emit_mat(name, hexc, strength, label='E'):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes
    for n in list(N):
        if n.type != 'OUTPUT_MATERIAL': N.remove(n)
    e = N.new('ShaderNodeEmission'); e.name = label; e.inputs[0].default_value = (*srgb(hexc), 1); e.inputs[1].default_value = strength
    m.node_tree.links.new(e.outputs[0], N['Material Output'].inputs['Surface']); return m
def cyl(name, r1, r2, length, m, c, verts=16):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=length, location=(0, 0, length / 2))
    o = bpy.context.object; o.name = name; bpy.ops.object.transform_apply(location=True)
    o.data.materials.append(m); link(o, c)
    for p in o.data.polygons: p.use_smooth = True
    return o
# fishing rod: origin = the grip point (where the fist closes), rod along local +Z
ROD = OB.new('Rod', None); C_PROP.objects.link(ROD); ROD.empty_display_size = 0.1
cork = cyl('RodCork', 0.016, 0.014, 0.34, mat_pbsdf('Cork', '#B98A55', 0.85), C_PROP); cork.parent = ROD; cork.location = (0, 0, -0.12)
blank = cyl('RodBlank', 0.009, 0.0025, 2.1, mat_pbsdf('RodBlank', '#1E3A6E', 0.25, 0.3, coat=1.0), C_PROP); blank.parent = ROD; blank.location = (0, 0, 0.2)
reel = cyl('RodReel', 0.032, 0.032, 0.035, mat_pbsdf('Reel', '#C9CED3', 0.3, 0.9), C_PROP, 24); reel.parent = ROD
reel.location = (0.045, 0.0, 0.02); reel.rotation_euler = (0, math.radians(90), 0)
foot = cyl('RodReelFoot', 0.006, 0.006, 0.05, mat_pbsdf('Reel2', '#2A2A2A', 0.4, 0.6), C_PROP); foot.parent = ROD; foot.location = (0.012, 0, 0.0); foot.rotation_euler = (0, math.radians(90), 0)
TIP = OB.new('RodTip', None); C_PROP.objects.link(TIP); TIP.parent = ROD; TIP.location = (0, 0, 2.3)
BOB = OB.new('Bobber', None); C_PROP.objects.link(BOB)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.045, segments=24, ring_count=12); bb_ = bpy.context.object; bb_.name = 'BobberBall'; link(bb_, C_PROP)
bbm = bpy.data.materials.new('Bobber_m'); bbm.use_nodes = True; Nb = bbm.node_tree.nodes; Lb = bbm.node_tree.links
gz = Nb.new('ShaderNodeSeparateXYZ'); tcb = Nb.new('ShaderNodeTexCoord'); Lb.new(tcb.outputs['Object'], gz.inputs[0])
gt = Nb.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; Lb.new(gz.outputs['Z'], gt.inputs[0]); gt.inputs[1].default_value = 0.0
mxb = Nb.new('ShaderNodeMix'); mxb.data_type = 'RGBA'; Lb.new(gt.outputs[0], mxb.inputs['Factor']); mxb.inputs[6].default_value = (1, 1, 1, 1); mxb.inputs[7].default_value = (*srgb('#E8341C'), 1)
Lb.new(mxb.outputs[2], Nb['Principled BSDF'].inputs['Base Color']); Nb['Principled BSDF'].inputs['Coat Weight'].default_value = 1.0
bb_.data.materials.append(bbm); bb_.parent = BOB
for p in bb_.data.polygons: p.use_smooth = True
# line: 2-point poly curve hooked to the rod tip and the bobber
lc = bpy.data.curves.new('Line', 'CURVE'); lc.dimensions = '3D'; lc.bevel_depth = 0.0009
spl = lc.splines.new('POLY'); spl.points.add(1)
LINE = OB.new('FishLine', lc); C_PROP.objects.link(LINE); lc.materials.append(emit_mat('Line_m', '#F4F4F4', 0.6))
for i, tgt in enumerate((TIP, BOB)):
    hk = LINE.modifiers.new(f'hook{i}', 'HOOK'); hk.object = tgt
LINE['hook_note'] = 'hook indices set in anim (vertex_indices_set)'
# leafy striking branch (pivot on the hero tree side), local +X = toward MAIN's face
BR = OB.new('BranchPivot', None); C_PROP.objects.link(BR); BR.empty_display_size = 0.15
bc = bpy.data.curves.new('BranchCurve', 'CURVE'); bc.dimensions = '3D'; bc.bevel_depth = 0.012; bc.bevel_resolution = 3
sp = bc.splines.new('BEZIER'); pts = [(0, 0, 0), (0.45, 0.05, -0.06), (0.9, -0.02, -0.08), (1.25, 0.04, -0.05)]
sp.bezier_points.add(len(pts) - 1)
for bp_, co in zip(sp.bezier_points, pts): bp_.co = co; bp_.handle_left_type = bp_.handle_right_type = 'AUTO'
for i, bp_ in enumerate(sp.bezier_points): bp_.radius = 1.0 - 0.75 * i / 3
barkm = mat_pbsdf('BranchBark', '#5A4130', 0.9)
BRC = OB.new('Branch', bc); C_PROP.objects.link(BRC); BRC.parent = BR; bc.materials.append(barkm)
leafm = bpy.data.materials.new('Leaf_m'); leafm.use_nodes = True; Nl = leafm.node_tree.nodes; pl = Nl['Principled BSDF']
pl.inputs['Base Color'].default_value = (*srgb('#4E9A2C'), 1); pl.inputs['Roughness'].default_value = 0.45
pl.inputs['Subsurface Weight'].default_value = 0.15; pl.inputs['Coat Weight'].default_value = 0.3
leafm.use_backface_culling = False
def leaf_mesh(name):
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    prof = [(0, 0), (0.02, 0.018), (0.05, 0.026), (0.08, 0.022), (0.105, 0.012), (0.125, 0)]
    vs = [bm.verts.new((0, 0, 0))]
    top = [bm.verts.new((x, y, 0.004 * math.sin(x / 0.125 * math.pi))) for x, y in prof[1:-1]]
    tipv = bm.verts.new((0.125, 0, 0)); bot = [bm.verts.new((x, -y, 0.004 * math.sin(x / 0.125 * math.pi))) for x, y in prof[1:-1]]
    ring = vs + top + [tipv] + bot[::-1]; bm.faces.new(ring); bm.to_mesh(me); bm.free(); return me
LM = leaf_mesh('LeafMesh'); LM.materials.append(leafm)
for i in range(34):
    t = 0.18 + 0.82 * i / 33
    x = 1.25 * t; y = rnd.uniform(-0.03, 0.03); z = -0.07 * math.sin(t * math.pi)
    lf = OB.new(f'Leaf{i:02d}', LM); C_PROP.objects.link(lf); lf.parent = BRC
    s = rnd.uniform(0.85, 1.35); lf.scale = (s, s, s); lf.location = (x, y, z)
    lf.rotation_euler = (rnd.uniform(-0.6, 0.6), rnd.uniform(-0.5, 0.2), rnd.uniform(-2.6, 2.6))
# water bottle (clear plastic, blue cap) for the rinse
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.034, depth=0.20, location=(0, 0, 0)); BOT = bpy.context.object; BOT.name = 'Bottle'; link(BOT, C_PROP)
bt = bpy.data.materials.new('BottlePET'); bt.use_nodes = True; pb = bt.node_tree.nodes['Principled BSDF']
pb.inputs['Base Color'].default_value = (0.85, 0.95, 1.0, 1); pb.inputs['Roughness'].default_value = 0.05; pb.inputs['Transmission Weight'].default_value = 0.85
pb.inputs['IOR'].default_value = 1.45; BOT.data.materials.append(bt)
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.016, depth=0.022, location=(0, 0, 0.11)); cap = bpy.context.object; cap.name = 'BottleCap'; link(cap, C_PROP)
cap.data.materials.append(mat_pbsdf('Cap', '#1F7BE0', 0.4)); cap.parent = BOT
lab = OB.new('BottleLabel', None)
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0352, depth=0.07, location=(0, 0, -0.01)); lb = bpy.context.object; lb.name = 'BottleLabel'; link(lb, C_PROP)
lb.data.materials.append(mat_pbsdf('Label', '#2FB3E8', 0.5)); lb.parent = BOT
# water stream (pour) + splash drops: simple tapered tube shown only while pouring
STREAM = cyl('PourStream', 0.007, 0.004, 0.22, bpy.data.materials.new('WaterStream'), C_PROP)
ws = STREAM.data.materials[0]; ws.use_nodes = True; pws = ws.node_tree.nodes['Principled BSDF']
pws.inputs['Transmission Weight'].default_value = 1.0; pws.inputs['Roughness'].default_value = 0.02; pws.inputs['IOR'].default_value = 1.33
pws.inputs['Base Color'].default_value = (0.9, 0.97, 1.0, 1)
# wall calendar (bedroom) with 4 month pages hinged at the top
CAL = OB.new('Calendar', None); C_PROP.objects.link(CAL)
def img_mat(name, path, emis=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True); t.extension = 'CLIP'
    p = N['Principled BSDF']; L.new(t.outputs['Color'], p.inputs['Base Color']); p.inputs['Roughness'].default_value = 0.6
    if emis: L.new(t.outputs['Color'], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = emis
    if 'Alpha' in t.outputs: L.new(t.outputs['Alpha'], p.inputs['Alpha'])
    return m
for i in range(4):
    hinge = OB.new(f'CalHinge{i}', None); C_PROP.objects.link(hinge); hinge.parent = CAL; hinge.location = (0, -0.004 * (4 - i), 0)
    bpy.ops.mesh.primitive_plane_add(size=1); pg = bpy.context.object; pg.name = f'CalPage{i}'; link(pg, C_PROP)
    pg.scale = (0.30, 0.42, 1); bpy.ops.object.transform_apply(scale=True)
    pg.data.materials.append(img_mat(f'Cal{i}_m', f'{TEX}/cal_{i}.png', 0.15)); pg.parent = hinge
    pg.rotation_euler = (math.radians(90), 0, 0); pg.location = (0, 0, -0.21)
bpy.ops.mesh.primitive_cube_add(size=1); cb_ = bpy.context.object; cb_.name = 'CalBack'; link(cb_, C_PROP)
cb_.scale = (0.32, 0.01, 0.46); cb_.data.materials.append(mat_pbsdf('CalBack', '#3A2E25', 0.6)); cb_.parent = CAL; cb_.location = (0, 0.012, -0.21)
# penlight for the doctor (held in her right fist; light at local +Z tip)
PEN = OB.new('Penlight', None); C_PROP.objects.link(PEN)
pbody = cyl('PenBody', 0.0075, 0.0075, 0.13, mat_pbsdf('PenSteel', '#D8DCE0', 0.25, 0.9), C_PROP); pbody.parent = PEN; pbody.location = (0, 0, -0.04)
ptip = cyl('PenTip', 0.006, 0.006, 0.006, emit_mat('PenGlow', '#FFF6DD', 25), C_PROP); ptip.parent = PEN; ptip.location = (0, 0, 0.09)
pl_ = OB.new('PenSpot', bpy.data.lights.new('PenSpot', 'SPOT')); C_PROP.objects.link(pl_); pl_.data.energy = 6; pl_.data.spot_size = math.radians(18)
pl_.data.shadow_soft_size = 0.004; pl_.parent = PEN; pl_.location = (0, 0, 0.1); pl_.rotation_euler = (math.radians(180), 0, 0)

# ---------------------------------------------------------------- 4. eye-macro props (macro scale ~10x: eyeball r 0.12)
E = V((0, 0, 1.5))
seedm = bpy.data.materials.new('Seed_m'); seedm.use_nodes = True; Ns = seedm.node_tree.nodes; Ls = seedm.node_tree.links
ps = Ns['Principled BSDF']; ps.inputs['Roughness'].default_value = 0.35; ps.inputs['Coat Weight'].default_value = 0.8
nzs = Ns.new('ShaderNodeTexNoise'); nzs.inputs['Scale'].default_value = 60; rps = Ns.new('ShaderNodeValToRGB')
rps.color_ramp.elements[0].color = (*srgb('#5A3A1E'), 1); rps.color_ramp.elements[1].color = (*srgb('#A9773F'), 1)
Ls.new(nzs.outputs['Fac'], rps.inputs[0]); Ls.new(rps.outputs[0], ps.inputs['Base Color'])
bps = Ns.new('ShaderNodeBump'); bps.inputs['Strength'].default_value = 0.4; Ls.new(nzs.outputs['Fac'], bps.inputs['Height']); Ls.new(bps.outputs['Normal'], ps.inputs['Normal'])
SEEDP = OB.new('SeedPivot', None); C_PROP.objects.link(SEEDP); SEEDP.empty_display_size = 0.02
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=32, ring_count=16); SEED = bpy.context.object; SEED.name = 'Seed'; link(SEED, C_PROP)
SEED.scale = (0.016, 0.009, 0.0075); bpy.ops.object.transform_apply(scale=True)
for v in SEED.data.vertices:
    if v.co.x > 0: v.co.x *= 1.0 + 0.4 * (v.co.x / 0.016)          # teardrop
SEED.data.materials.append(seedm); SEED.parent = SEEDP
for p in SEED.data.polygons: p.use_smooth = True
SEED.pass_index = 11
# root (white, hair-thin, 3 mm real = 0.03 macro) and sprout (two tiny leaves on a stem), grown with bevel_factor_end
rootm = mat_pbsdf('Root_m', '#F3EEDC', 0.35, emis=0.15, ehex='#F3EEDC'); rootm.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = 0.4
rc = bpy.data.curves.new('RootCurve', 'CURVE'); rc.dimensions = '3D'; rc.bevel_depth = 0.0016; rc.bevel_resolution = 2
sp = rc.splines.new('BEZIER'); rp = [(-0.012, 0, 0), (-0.021, 0.0, -0.003), (-0.031, 0.002, -0.006), (-0.040, -0.001, -0.010)]
sp.bezier_points.add(len(rp) - 1)
for bp_, co in zip(sp.bezier_points, rp): bp_.co = co; bp_.handle_left_type = bp_.handle_right_type = 'AUTO'
for i, bp_ in enumerate(sp.bezier_points): bp_.radius = 1.0 - 0.6 * i / 3
ROOT = OB.new('SeedRoot', rc); C_PROP.objects.link(ROOT); ROOT.parent = SEEDP; rc.materials.append(rootm); ROOT.pass_index = 12
stc = bpy.data.curves.new('SproutCurve', 'CURVE'); stc.dimensions = '3D'; stc.bevel_depth = 0.0014
sp = stc.splines.new('BEZIER'); spp_ = [(0.010, 0, 0.003), (0.016, 0, 0.012), (0.018, 0.0, 0.021)]
sp.bezier_points.add(len(spp_) - 1)
for bp_, co in zip(sp.bezier_points, spp_): bp_.co = co; bp_.handle_left_type = bp_.handle_right_type = 'AUTO'
sprm = mat_pbsdf('Sprout_m', '#9BD15A', 0.4); SPROUT = OB.new('Sprout', stc); C_PROP.objects.link(SPROUT); SPROUT.parent = SEEDP; stc.materials.append(sprm)
SPL = []
for i, sgn in enumerate((1, -1)):
    lf = OB.new(f'SproutLeaf{i}', LM.copy()); C_PROP.objects.link(lf); lf.parent = SEEDP
    lf.data.materials.clear(); lf.data.materials.append(sprm)
    lf.location = (0.018, 0, 0.021); lf.rotation_euler = (0, math.radians(-30), math.radians(90 + 80 * sgn)); lf.scale = (0.001,) * 3
    SPL.append(lf)
# bark sliver (rinse beat): small flat chip from the CC0 bark debris texture look
bpy.ops.mesh.primitive_cube_add(size=1); BK = bpy.context.object; BK.name = 'BarkSliver'; link(BK, C_PROP)
BK.scale = (0.026, 0.012, 0.0035); bpy.ops.object.transform_apply(scale=True)
bv = BK.modifiers.new('bev', 'BEVEL'); bv.width = 0.002; bv.segments = 2
BK.data.materials.append(mat_pbsdf('BarkChip', '#6B4A2E', 0.9)); BK.pass_index = 13
# needle with syringe hub (enters from frame right, no fingers)
NEED = OB.new('NeedleRig', None); C_PROP.objects.link(NEED)
nd = cyl('NeedleShaft', 0.0022, 0.0012, 0.30, mat_pbsdf('NeedleSteel', '#E6EAEE', 0.12, 1.0), C_PROP); nd.parent = NEED
nd.rotation_euler = (0, math.radians(-90), 0)                        # shaft runs along -X from the hub at the origin
hub = cyl('NeedleHub', 0.012, 0.009, 0.05, mat_pbsdf('Hub', '#F2C318', 0.35), C_PROP); hub.parent = NEED; hub.rotation_euler = (0, math.radians(90), 0)
barrel = cyl('SyringeBarrel', 0.026, 0.026, 0.45, bt, C_PROP, 32); barrel.parent = NEED; barrel.location = (0.05, 0, 0); barrel.rotation_euler = (0, math.radians(90), 0)
NEED.pass_index = 14
for o in (nd, hub): o.pass_index = 14
# eye drop (anaesthetic) from a dropper tip at the top edge
DROP = OB.new('DropTip', None); C_PROP.objects.link(DROP)
dt = cyl('DropperTip', 0.004, 0.012, 0.25, mat_pbsdf('DropperPE', '#F5F5F0', 0.35), C_PROP); dt.parent = DROP
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0065, segments=16, ring_count=8); DR = bpy.context.object; DR.name = 'Drop'; link(DR, C_PROP)
DR.data.materials.append(ws)
# rinse droplets
DROPS = []
for i in range(7):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=rnd.uniform(0.006, 0.011), segments=16, ring_count=8); d = bpy.context.object
    d.name = f'RinseDrop{i}'; link(d, C_PROP); d.data.materials.append(ws); DROPS.append(d)
    for p in d.data.polygons: p.use_smooth = True
# ruler with mm ticks + 3 mm bracket + label (scale device)
RUL = OB.new('Ruler', None); C_DEV.objects.link(RUL)
rb = OB.new('RulerBody', None)
bpy.ops.mesh.primitive_cube_add(size=1); rbm = bpy.context.object; rbm.name = 'RulerBody'; link(rbm, C_DEV)
rbm.scale = (0.11, 0.002, 0.016); bpy.ops.object.transform_apply(scale=True); rbm.parent = RUL; rbm.location = (0.03, 0, -0.012)
rm_ = mat_pbsdf('RulerM', '#F7F3E6', 0.4); rm_.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.92; rbm.data.materials.append(rm_)
tickm = emit_mat('Tick_m', '#202020', 0.0)
for i in range(11):
    bpy.ops.mesh.primitive_cube_add(size=1); t = bpy.context.object; t.name = f'Tick{i}'; link(t, C_DEV)
    h = 0.010 if i % 5 == 0 else 0.006
    t.scale = (0.0007, 0.0006, h); bpy.ops.object.transform_apply(scale=True); t.parent = RUL; t.location = (-0.02 + 0.01 * i, -0.0016, -0.004 + 0.5 * (0.010 - h) - 0.001)
    t.data.materials.append(tickm)
brk = emit_mat('Bracket_m', '#B6FF3A', 9.0, 'BR')
for nm, sx, sz, lx, lz in (('BrkTop', 0.030, 0.0012, -0.005, 0.012), ('BrkL', 0.0012, 0.008, -0.02, 0.008), ('BrkR', 0.0012, 0.008, 0.01, 0.008)):
    bpy.ops.mesh.primitive_cube_add(size=1); b = bpy.context.object; b.name = nm; link(b, C_DEV)
    b.scale = (sx, 0.001, sz); bpy.ops.object.transform_apply(scale=True); b.parent = RUL; b.location = (lx, -0.002, lz); b.data.materials.append(brk)
bpy.ops.mesh.primitive_plane_add(size=1); LBL = bpy.context.object; LBL.name = 'Label3mm'; link(LBL, C_DEV)
LBL.scale = (0.05, 0.0195, 1); bpy.ops.object.transform_apply(scale=True); LBL.rotation_euler = (math.radians(90), 0, 0)
lm_ = img_mat('Label3mm_m', f'{TEX}/label_3mm.png', 2.0); lm_.blend_method = 'BLEND' if hasattr(lm_, 'blend_method') else None
LBL.data.materials.append(lm_); LBL.parent = RUL; LBL.location = (-0.005, -0.003, 0.03)
# rings (highlight devices) for the macro + the headache throb
def torus(name, R, r, hexc, strength, coll_):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=64, minor_segments=8)
    o = bpy.context.object; o.name = name; link(o, coll_); o.data.materials.append(emit_mat(name + '_m', hexc, strength, 'RING')); return o
RSEED = torus('RingSeed', 0.04, 0.0018, '#B6FF3A', 10.0, C_DEV)
RTH = [torus(f'Throb{i}', 0.05, 0.004, '#FF7A1A', 8.0, C_DEV) for i in range(3)]
for o in [BOT, STREAM, ROD, BOB, LINE, BR, CAL, PEN, SEEDP, BK, NEED, DROP, DR, RUL, RSEED] + DROPS + RTH:
    o.location = o.location if o.parent else LIBPOS
ec = OB.get('EX_eyechart')
if ec:
    ecm = img_mat('EyeChart_m', f'{TEX}/eyechart.png', 0.2); Ne = ecm.node_tree.nodes
    ec.data.materials.clear(); ec.data.materials.append(ecm)
sc['R0'] = list(R0)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('BASE_SAVED', OUT)
