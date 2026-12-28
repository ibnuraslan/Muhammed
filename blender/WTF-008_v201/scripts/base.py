"""WTF-008 v201 stage 1: the sets + cast.   blender -b SUR-001_v201_60fps.blend --python base.py -- ASSETS WOMAN_RIG TEX OUT.blend
Starts from the packed SUR-001 v201 film (its hybrid OR = Set A, CT gantry, boom/vitals monitors, MAIN + SECOND rigs with the
hair fix, scrub recolours, gloves, SECOND's cap + mask), strips that story (knife, ward, brain section, OLDER, all animation),
then adds: WOMAN (patient), Set H living room (Poly Haven CC0), Set C cross-sections (skin, abdomen + colon), Set L scope view,
the needle, hoop, grasper, port, tray + ruler."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector as V, Matrix, Euler
A = sys.argv[sys.argv.index('--') + 1:]
AS, WRIG, TEX, OUT = [os.path.abspath(x) for x in A]
OB = bpy.data.objects; sc = bpy.context.scene

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)
def coll(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in [x.name for x in (parent or sc.collection).children]: (parent or sc.collection).children.link(c)
    return c
def mat(name, hexc, rough=0.5, metal=0.0, emit=0.0, sss=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; P = m.node_tree.nodes['Principled BSDF']
    P.inputs['Base Color'].default_value = (*srgb(hexc), 1); P.inputs['Roughness'].default_value = rough; P.inputs['Metallic'].default_value = metal
    if emit: P.inputs['Emission Color'].default_value = (*srgb(hexc), 1); P.inputs['Emission Strength'].default_value = emit
    if sss: P.inputs['Subsurface Weight'].default_value = sss; P.inputs['Subsurface Radius'].default_value = (0.02, 0.008, 0.005)
    if coat: P.inputs['Coat Weight'].default_value = coat
    return m
def noise_bump(m, scale=40.0, strength=0.3, col2=None, fac=0.25):
    N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 6
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], P.inputs['Normal'])
    if col2:
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = P.inputs['Base Color'].default_value
        mx.inputs[7].default_value = (*srgb(col2), 1); cr = N.new('ShaderNodeMapRange'); L.new(nz.outputs['Fac'], cr.inputs['Value'])
        cr.inputs['To Max'].default_value = fac * 2; L.new(cr.outputs[0], mx.inputs['Factor']); L.new(mx.outputs[2], P.inputs['Base Color'])
def link(o, c):
    for u in list(o.users_collection): u.objects.unlink(o)
    c.objects.link(o)
def smooth(o):
    for p in o.data.polygons: p.use_smooth = True

# ------------------------------------------------------------------ strip the SUR story
for cn in ('SET_B', 'DEVICES', 'PROPS', 'Older'):
    c = bpy.data.collections.get(cn)
    if not c: continue
    keep = {'S_ScrubCap', 'S_Mask'}
    for o in list(c.all_objects):
        if o.name not in keep: bpy.data.objects.remove(o, do_unlink=True)
    if cn != 'PROPS': bpy.data.collections.remove(c)
for o in list(bpy.data.collections['SET_C'].all_objects):
    if o.name not in ('Cyc', 'SC_Key', 'SC_Fill', 'SC_Rim'): bpy.data.objects.remove(o, do_unlink=True)
for n in ('O_IKT_R', 'O_IKP_R', 'O_IKT_L', 'O_IKP_L'):
    if n in OB: bpy.data.objects.remove(OB[n])
for o in list(OB):
    if o.name.startswith('Logo_') or o.name in ('DrapeArch',): bpy.data.objects.remove(o)
# all animation off (objects, shape keys, materials, node groups, scene, world)
def clear_anim(idb):
    if getattr(idb, 'animation_data', None): idb.animation_data_clear()
for coll_ in (bpy.data.objects, bpy.data.materials, bpy.data.node_groups, bpy.data.lights, bpy.data.cameras, bpy.data.worlds):
    for i in coll_:
        clear_anim(i)
        nt = getattr(i, 'node_tree', None)
        if nt: clear_anim(nt)
for k in bpy.data.shape_keys: clear_anim(k)
clear_anim(sc)
for o in OB:
    if o.type == 'ARMATURE':
        for pb in o.pose.bones:
            pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
OB['TableBack'].rotation_euler = (0, 0, 0)
sc['gloves'] = 1.0; sc['gown'] = 0.0
for o in OB:                      # nothing keyed hidden any more
    o.hide_render = False; o.hide_viewport = False
for k in [k for k in sc.keys() if k not in ('TOP', 'gloves', 'gown', 'MAYO', 'TRAY_TOP')]: del sc[k]
bpy.ops.outliner.orphans_purge(do_recursive=True)
SC0 = V((0, 40, 0)); sc['SC0'] = SC0

# ------------------------------------------------------------------ WOMAN
C_CH = bpy.data.collections['CHAR']
with bpy.data.libraries.load(WRIG, link=False) as (src, dst):
    dst.collections = [c for c in src.collections if c == 'Woman']
    dst.texts = [t for t in src.texts]
cw = bpy.data.collections['Woman']; C_CH.children.link(cw)
wr = OB['Woman_Rig']
for pb in wr.pose.bones:
    for cn in list(pb.constraints):
        if cn.type in ('IK', 'COPY_ROTATION', 'DAMPED_TRACK', 'TRACK_TO'): pb.constraints.remove(cn)
for o in list(cw.objects):
    if o.type == 'EMPTY' and ('_IK_' in o.name or '_Pole_' in o.name): bpy.data.objects.remove(o)
root = OB.new('WOMAN_ROOT', None); cw.objects.link(root); off = wr.location.copy(); wr.parent = root; wr.location = off
# gown: ShirtSwap driven by scene['gown'] (0 = rugby shirt at home, 1 = pale blue hospital gown)
mt = bpy.data.materials['Woman_Shirt']
for n in mt.node_tree.nodes:
    if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap'):
        d = n.inputs['Use Original'].driver_add('default_value'); v = d.driver.variables.new(); v.name = 'g'
        v.targets[0].id_type = 'SCENE'; v.targets[0].id = sc; v.targets[0].data_path = '["gown"]'; d.driver.expression = '1 - g'
        n.inputs['Shirt Colour'].default_value = (*srgb('#A9CBE6'), 1)
        if 'Pattern Mix' in n.inputs:
            d2 = n.inputs['Pattern Mix'].driver_add('default_value'); v2 = d2.driver.variables.new(); v2.name = 'g'
            v2.targets[0].id_type = 'SCENE'; v2.targets[0].id = sc; v2.targets[0].data_path = '["gown"]'; d2.driver.expression = '0'
# MAIN: scrubs (tee -> scrub top teal-blue, chinos -> scrub trousers), cap
for n in bpy.data.materials['Main_Shirt'].node_tree.nodes:
    if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap'):
        for fc in list(getattr(bpy.data.materials['Main_Shirt'].node_tree, 'animation_data', None) and [] or []): pass
        try: n.inputs['Shirt Colour'].driver_remove('default_value')
        except Exception: pass
        n.inputs['Use Original'].default_value = 0.0; n.inputs['Shirt Colour'].default_value = (*srgb('#2F6FB5'), 1)
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scrubify.py')).read(), 'scrubify', 'exec'))
scrubify('Main_Trousers', '#2C63AE')

# ------------------------------------------------------------------ assets
def append_asset(aid, coll_):
    p = [os.path.join(AS, aid, f) for f in os.listdir(os.path.join(AS, aid)) if f.endswith('.blend')][0]
    with bpy.data.libraries.load(p, link=False) as (s, d): d.objects = list(s.objects)
    objs = [o for o in d.objects if o is not None]
    for o in objs: coll_.objects.link(o)
    return objs
def append_mat(aid):
    p = [os.path.join(AS, aid, f) for f in os.listdir(os.path.join(AS, aid)) if f.endswith('.blend')][0]
    with bpy.data.libraries.load(p, link=False) as (s, d): d.materials = list(s.materials)
    return d.materials[0]
def group(objs, name, coll_):
    e = OB.new(name, None); coll_.objects.link(e)
    for o in objs:
        if o.parent is None: o.parent = e
    return e

# ================================================================== Set H: living room (bright, warm), origin H0
H0 = V((-20, 0, 0)); sc['H0'] = H0
CH = coll('SET_H')
def plane(name, size, loc, rot, m, coll_=CH, sub=0):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.active_object; o.name = name
    o.scale = (size[0], size[1], 1); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m); link(o, coll_); return o
wood = append_mat('wood_floor_deck'); plaster = append_mat('plastered_wall')
# tint the plaster soft teal
Pn = plaster.node_tree.nodes.get('Principled BSDF')
lk = [l for l in plaster.node_tree.links if l.to_node == Pn and l.to_socket.name == 'Base Color']
if lk:
    N = plaster.node_tree.nodes; L = plaster.node_tree.links
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
    L.new(lk[0].from_socket, mx.inputs[6]); mx.inputs[7].default_value = (*srgb('#8FD3CF'), 1); L.new(mx.outputs[2], Pn.inputs['Base Color'])
floor = plane('H_Floor', (6, 6), H0, (0, 0, 0), wood)
wallN = plane('H_WallN', (6, 3), H0 + V((0, 1.25, 1.5)), (math.radians(90), 0, 0), plaster)
wallW = plane('H_WallW', (6, 3), H0 + V((-2.2, 0, 1.5)), (math.radians(90), 0, math.radians(90)), plaster)
wallE = plane('H_WallE', (6, 3), H0 + V((2.4, 0, 1.5)), (math.radians(90), 0, math.radians(-90)), plaster)
ceil = plane('H_Ceil', (6, 6), H0 + V((0, 0, 2.7)), (math.radians(180), 0, 0), mat('H_CeilM', '#F4F1EA', 0.8))
# skirting board + rug
plane('H_Skirt', (6, 0.1), H0 + V((0, 1.24, 0.05)), (math.radians(90), 0, 0), mat('H_SkirtM', '#F7F4EE', 0.4))
rugm = mat('H_RugM', '#E9DCC4', 0.9); noise_bump(rugm, 220, 0.25, '#D8C3A0', 0.3)
bpy.ops.mesh.primitive_cube_add(size=1, location=H0 + V((0, -0.35, 0.006))); rug = bpy.context.active_object; rug.name = 'H_Rug'
rug.scale = (2.4, 1.7, 0.012); bpy.ops.object.transform_apply(scale=True); rug.data.materials.append(rugm); link(rug, CH)
bv = rug.modifiers.new('B', 'BEVEL'); bv.width = 0.005; bv.segments = 2
# window (wall W): bright frame + emissive sky panel + sun
skym = mat('H_Sky', '#CFE9FF', 0.5, emit=4.0)
win = plane('H_WindowSky', (1.4, 1.5), H0 + V((-2.18, -0.2, 1.55)), (math.radians(90), 0, math.radians(90)), skym)
fr = mat('H_Frame', '#FFFFFF', 0.35)
for i, (dx, dz, sx, sz) in enumerate(((0, 0.78, 1.5, 0.06), (0, -0.78, 1.5, 0.06), (0.73, 0, 0.06, 1.6), (-0.73, 0, 0.06, 1.6), (0, 0, 1.5, 0.04), (0, 0, 0.04, 1.6))):
    bpy.ops.mesh.primitive_cube_add(size=1, location=H0 + V((-2.16, -0.2 + dx, 1.55 + dz))); b = bpy.context.active_object
    b.name = f'H_WinBar{i}'; b.scale = (0.05, sx, sz); b.data.materials.append(fr); link(b, CH)
curm = mat('H_Curtain', '#F2E6CF', 0.8, sss=0.1)
for i, dy in enumerate((-1.08, 0.68)):
    bpy.ops.mesh.primitive_plane_add(size=1); c_ = bpy.context.active_object; c_.name = f'H_Curtain{i}'
    c_.scale = (0.45, 2.3, 1); bpy.ops.object.transform_apply(scale=True)
    bm = bmesh.new(); bm.from_mesh(c_.data); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=24, use_grid_fill=True); bm.to_mesh(c_.data); bm.free()
    for v in c_.data.vertices: v.co.z = 0.035 * math.sin(v.co.x * 40)
    c_.rotation_euler = (math.radians(90), 0, math.radians(90)); c_.location = H0 + V((-2.1, -0.2 + dy, 1.35))
    c_.data.materials.append(curm); smooth(c_); link(c_, CH)
sun = bpy.data.lights.new('H_Sun', 'SUN'); sun.energy = 4.5; sun.color = (1.0, 0.93, 0.82); sun.angle = math.radians(3)
so = OB.new('H_Sun', sun); CH.objects.link(so); so.rotation_euler = (math.radians(55), 0, math.radians(-70))
def area(name, loc, tgt, size, energy, col, coll_):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size; l.color = col; o = OB.new(name, l); coll_.objects.link(o)
    o.location = loc; o.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
area('H_WinFill', H0 + V((-1.9, -0.2, 1.6)), H0 + V((0.5, 0.4, 0.8)), 1.6, 260, (0.85, 0.93, 1.0), CH)
area('H_Key', H0 + V((0.9, -2.2, 2.2)), H0 + V((0, 0.6, 0.8)), 1.5, 220, (1.0, 0.92, 0.82), CH)
area('H_Ceil', H0 + V((0, 0, 2.55)), H0 + V((0, 0, 0)), 2.0, 150, (1.0, 0.95, 0.88), CH)
# furniture
sofa = group(append_asset('Sofa_01', CH), 'H_Sofa', CH)
tab = group(append_asset('coffee_table_round_01', CH), 'H_Table', CH)
plant = group(append_asset('potted_plant_01', CH), 'H_Plant', CH)
pil = append_asset('throw_pillows_01', CH)
bask = group(append_asset('wicker_basket_01', CH), 'H_Basket', CH)
pic = group(append_asset('fancy_picture_frame_01', CH), 'H_Picture', CH)
lamp = group(append_asset('modern_ceiling_lamp_01', CH), 'H_Lamp', CH)
bpy.context.view_layer.update()
def bbox(objs):
    pts = [o.matrix_world @ V(c) for o in objs for c in o.bound_box if o.type == 'MESH']
    return V([min(p[i] for p in pts) for i in range(3)]), V([max(p[i] for p in pts) for i in range(3)])
def kids(e): return [e] + list(e.children_recursive)
mn, mx_ = bbox(kids(sofa)); print('SOFA_BB', tuple(mn), tuple(mx_))
sc['SOFA_BB'] = list(mn) + list(mx_)
sofa.location = H0 + V((0, 0.55, 0)) - V(((mn.x + mx_.x) / 2, (mn.y + mx_.y) / 2, mn.z))
tab.location = H0 + V((0.25, -0.75, 0)); plant.location = H0 + V((1.75, 0.85, 0)); plant.scale = (1.2, 1.2, 1.2)
bask.location = H0 + V((-0.05, -0.62, 0.0)); pic.location = H0 + V((0, 1.22, 1.55)); pic.rotation_euler = (math.radians(90), 0, 0)
lamp.location = H0 + V((0, -0.2, 2.7))
bpy.context.view_layer.update()
mn, mx_ = bbox(kids(sofa)); print('SOFA_BB_PLACED', tuple(mn), tuple(mx_)); sc['SOFA_BB'] = list(mn) + list(mx_)
mn2, mx2 = bbox(kids(tab)); bask.location.z = mx2.z; bask.location.x = H0.x + 0.12; bask.location.y = H0.y - 0.78
bask.scale = (0.8, 0.8, 0.8)
for i, p in enumerate(pil):
    p.parent = None
    p.location = H0 + V((-0.60 if i == 0 else 0.62, 0.66, 0.40)); p.rotation_euler = (math.radians(-15), 0, math.radians(8 if i == 0 else -10))
sc['TABLE_TOP'] = mx2.z

# ================================================================== the needle (hero), thread, hoop, fabric
CN = coll('NEEDLE')
steel = mat('Steel', '#E8ECF0', 0.18, 1.0)
def needle(name, L=0.04, r=0.00045, coll_=CN):
    """a sewing needle along +Y, tip at y=0, eye at y=L (local units = metres)."""
    bm = bmesh.new()
    segs = 12; rings = [(0.0, 0.0), (0.004 * L / 0.04, r * 0.55), (0.012 * L / 0.04, r), (L - 0.004 * L / 0.04, r), (L, r * 0.9)]
    prev = None; tipv = bm.verts.new((0, 0, 0))
    for y, rr in rings[1:]:
        ring = [bm.verts.new((math.cos(a) * rr, y, math.sin(a) * rr)) for a in [i * 2 * math.pi / segs for i in range(segs)]]
        if prev is None:
            for i in range(segs): bm.faces.new((tipv, ring[i], ring[(i + 1) % segs]))
        else:
            for i in range(segs): bm.faces.new((prev[i], prev[(i + 1) % segs], ring[(i + 1) % segs], ring[i]))
        prev = ring
    c = bm.verts.new((0, L + r * 0.4, 0))
    for i in range(segs): bm.faces.new((prev[i], c, prev[(i + 1) % segs]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = OB.new(name, me); coll_.objects.link(o)
    o.data.materials.append(steel); smooth(o)
    # the eye: a dark slot near the top
    bpy.ops.mesh.primitive_cube_add(size=1); e = bpy.context.active_object; e.name = name + '_Eye'
    e.scale = (r * 0.5, L * 0.07, r * 1.4); e.location = (0, L - L * 0.07, 0); bpy.ops.object.transform_apply(scale=True)
    e.data.materials.append(mat(name + '_EyeM', '#202428', 0.6)); link(e, coll_); e.parent = o
    return o
NEEDLE_REAL = needle('Needle_Real')                           # real scale: home + tray
# thread through the eye (red)
threadm = mat('Thread', '#D7263D', 0.6)
# hoop with cream fabric (embroidery)
hoopm = mat('Hoop', '#C99A62', 0.45); noise_bump(hoopm, 80, 0.15, '#A97B48', 0.2)
bpy.ops.mesh.primitive_torus_add(major_radius=0.10, minor_radius=0.006, major_segments=64, minor_segments=12); hoop = bpy.context.active_object
hoop.name = 'Hoop'; hoop.data.materials.append(hoopm); link(hoop, CN)
fab = mat('Fabric', '#F4EEDF', 0.85); noise_bump(fab, 600, 0.12)
bpy.ops.mesh.primitive_circle_add(radius=0.098, vertices=64, fill_type='NGON'); cl = bpy.context.active_object; cl.name = 'Hoop_Fabric'
cl.data.materials.append(fab); link(cl, CN); cl.parent = hoop
# embroidered flower: red/green stitched dots on the fabric
emb = mat('Embroidery', '#E0475A', 0.7); embg = mat('EmbroideryG', '#4FA35B', 0.7)
rnd = random.Random(8)
for i in range(26):
    a = i / 26 * 2 * math.pi * 2; rr = 0.012 + 0.025 * (i % 13) / 13
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0035, segments=8, ring_count=6, location=(math.cos(a) * rr - 0.01, math.sin(a) * rr + 0.01, 0.001))
    d_ = bpy.context.active_object; d_.scale.z = 0.4; d_.data.materials.append(emb if i < 18 else embg); link(d_, CN); d_.parent = hoop; d_.name = f'Hoop_Stitch{i}'
# spools in the basket (procedural)
for i, col in enumerate(('#E94B5A', '#3FA7D6', '#F6C445', '#7BC67E')):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.016, depth=0.04, vertices=24); s_ = bpy.context.active_object; s_.name = f'Spool{i}'
    s_.data.materials.append(mat(f'SpoolM{i}', col, 0.7)); link(s_, CH)
    s_.location = bask.location + V((-0.05 + i * 0.033, 0.0, 0.10)); s_.rotation_euler = (math.radians(90), 0, math.radians(20 * i))

# ================================================================== Set C: cross-sections (stylised, clean anatomy), origin SC0
CC = bpy.data.collections['SET_C']
def slab(name, x0, x1, z0, z1, depth, m, lumpy=0.0, seed=0):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.active_object; o.name = name
    o.scale = (x1 - x0, depth, z1 - z0); o.location = SC0 + V(((x0 + x1) / 2, depth / 2, (z0 + z1) / 2)); bpy.ops.object.transform_apply(scale=True)
    if lumpy:
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=18, use_grid_fill=True); bm.to_mesh(o.data); bm.free()
        tx = bpy.data.textures.new(name + '_N', 'VORONOI'); tx.noise_scale = 0.03
        dm = o.modifiers.new('D', 'DISPLACE'); dm.texture = tx; dm.strength = lumpy; dm.mid_level = 0.5
    bv = o.modifiers.new('B', 'BEVEL'); bv.width = 0.004; bv.segments = 3
    o.data.materials.append(m); smooth(o); link(o, CC); return o
M_EPI = mat('Sec_Epi', '#F2B79E', 0.45, sss=0.2); noise_bump(M_EPI, 120, 0.2)
M_DER = mat('Sec_Derm', '#F59A9A', 0.5, sss=0.2); noise_bump(M_DER, 60, 0.2, '#E9827F', 0.3)
M_FAT = mat('Sec_Fat', '#FFD34E', 0.35, sss=0.15, coat=0.3); noise_bump(M_FAT, 30, 0.6, '#F7B92E', 0.35)
M_MUS = mat('Sec_Muscle', '#C9443F', 0.4, sss=0.1, coat=0.2); noise_bump(M_MUS, 90, 0.35, '#A8302E', 0.35)
M_COL = mat('Sec_Colon', '#F08C8C', 0.3, sss=0.25, coat=0.5); noise_bump(M_COL, 25, 0.3, '#E57373', 0.3)
M_INT = mat('Sec_Intest', '#F7A9A0', 0.3, sss=0.25, coat=0.5); noise_bump(M_INT, 35, 0.25)
M_BACK = mat('Sec_Cavity', '#7A2E3A', 0.6)
# --- skin section (S5): x -0.25..0.25, top surface z=1.0 (local, above SC0)
SK = V((0, 0, 0))
slab('SkinEpi', -0.25, 0.25, 0.975, 1.0, 0.16, M_EPI)
slab('SkinDerm', -0.25, 0.25, 0.90, 0.975, 0.16, M_DER)
slab('SkinFat', -0.25, 0.25, 0.74, 0.90, 0.16, M_FAT, lumpy=0.006)
slab('SkinMuscle', -0.25, 0.25, 0.60, 0.74, 0.16, M_MUS)
# cushion surface above the skin (S4->S5 continuity): a fabric sheet the needle starts on is not needed; the needle starts in air
NEEDLE_SK = needle('Needle_Skin', L=0.16, r=0.0028); NEEDLE_SK.location = SC0 + V((0, 0.0, 1.2))
# --- abdomen section (S8-S10): offset +1.2 m in x
AB = V((1.2, 0, 0)); sc['AB'] = AB
def slabA(name, x0, x1, z0, z1, depth, m, lumpy=0.0):
    return slab(name, x0 + AB.x, x1 + AB.x, z0, z1, depth, m, lumpy)
slabA('AbEpi', -0.30, 0.30, 1.13, 1.15, 0.22, M_EPI)
slabA('AbDerm', -0.30, 0.30, 1.08, 1.13, 0.22, M_DER)
slabA('AbFat', -0.30, 0.30, 0.86, 1.08, 0.22, M_FAT, lumpy=0.010)
slabA('AbMuscle', -0.30, 0.30, 0.76, 0.86, 0.22, M_MUS)
slabA('AbBack', -0.30, 0.30, 0.38, 0.76, 0.22, M_BACK)
slab('AbBackWall', AB.x - 0.30, AB.x + 0.30, 0.38, 0.76, 0.02, M_BACK).location.y = SC0.y + 0.20
# colon: a fat tube along x through the cavity's upper part + haustra rings; small intestine loops behind
def tube(name, pts, r, m, coll_=CC, res=20):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 6; cu.resolution_u = res
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for b, p in zip(sp.bezier_points, pts): b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'
    cu.use_fill_caps = True
    o = OB.new(name, cu); coll_.objects.link(o); cu.materials.append(m); return o
COLON_Z = 0.66
colon = tube('Colon', [SC0 + AB + V((x, 0.0, COLON_Z + 0.01 * math.sin(x * 9))) for x in (-0.32, -0.15, 0.0, 0.15, 0.32)], 0.075, M_COL)
for i in range(9):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.074, minor_radius=0.012, major_segments=40, minor_segments=10)
    t = bpy.context.active_object; t.name = f'Colon_Haustra{i}'; t.rotation_euler = (0, math.radians(90), 0)
    t.location = SC0 + AB + V((-0.28 + i * 0.07, 0.0, COLON_Z + 0.01 * math.sin((-0.28 + i * 0.07) * 9))); t.data.materials.append(M_COL); link(t, CC)
rr = random.Random(3)
for k in range(5):
    pts = [SC0 + AB + V((-0.28 + j * 0.14, 0.09 + 0.03 * rr.random(), 0.45 + 0.07 * k * 0.6 + 0.03 * math.sin(j * 2 + k))) for j in range(5)]
    tube(f'Intest{k}', pts, 0.035, M_INT)
# needle in the fat beside (above) the colon, on the cut plane, tip toward the colon (1 cm away)
NEEDLE_AB = needle('Needle_Ab', L=0.16, r=0.0028)
sc['NEEDLE_AB_REST'] = list(SC0 + AB + V((-0.07, 0.0, 0.895)))
# 5 mm port (trocar) through the abdominal wall, above the needle
portm = mat('Port', '#9AA4AE', 0.25, 0.9)
bpy.ops.mesh.primitive_cylinder_add(radius=0.022, depth=0.42, vertices=32); port = bpy.context.active_object; port.name = 'Port'
port.location = SC0 + AB + V((-0.07, 0.0, 1.2)); port.data.materials.append(portm); link(port, CC)
bm = bmesh.new(); bm.from_mesh(port.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.normal.z) > 0.9], context='FACES'); bm.to_mesh(port.data); bm.free()
sol = port.modifiers.new('S', 'SOLIDIFY'); sol.thickness = 0.004; smooth(port)
bpy.ops.mesh.primitive_cylinder_add(radius=0.045, depth=0.05, vertices=32); ph = bpy.context.active_object; ph.name = 'Port_Head'
ph.location = SC0 + AB + V((-0.07, 0.0, 1.42)); ph.data.materials.append(mat('PortHead', '#2E3A46', 0.4)); link(ph, CC)
# grasper: shaft + two jaws, comes down the port
grm = mat('Grasper', '#C9D1D8', 0.2, 1.0)
bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.9, vertices=24); gs = bpy.context.active_object; gs.name = 'Grasper'
gs.data.materials.append(grm); link(gs, CC)
for o_ in gs.data.vertices: o_.co.z += 0.45            # origin at the jaw end
for i, sg in enumerate((-1, 1)):
    bpy.ops.mesh.primitive_cube_add(size=1); j = bpy.context.active_object; j.name = f'Grasper_Jaw{i}'
    j.scale = (0.006, 0.010, 0.05); bpy.ops.object.transform_apply(scale=True)
    for v in j.data.vertices: v.co.z -= 0.025
    j.data.materials.append(grm); link(j, CC); j.parent = gs; j.location = (sg * 0.006, 0, 0)
bv = gs.modifiers.new('B', 'BEVEL'); bv.width = 0.002
# section lights: keep the Cyc + key/fill/rim, retarget to the stages
for n_, loc in (('SC_Key', V((-0.9, -1.4, 1.9))), ('SC_Fill', V((1.2, -1.2, 1.2))), ('SC_Rim', V((0.3, 1.0, 1.8)))):
    o = OB[n_]; o.location = SC0 + loc + V((0.6, 0, 0))
    o.rotation_euler = ((SC0 + V((0.6, 0, 0.85))) - o.location).to_track_quat('-Z', 'Y').to_euler()
OB['Cyc'].location = SC0 + V((0.6, 0.4, 0))

# ================================================================== Set L: the scope's view (S6/S10 monitor image is rendered from it)
L0 = V((0, 60, 0)); sc['L0'] = L0; CL = coll('SET_L')
M_WALL = mat('Lap_Wall', '#A2454F', 0.35, sss=0.1, coat=0.8); noise_bump(M_WALL, 18, 0.3)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.6, segments=48, ring_count=24, location=L0); dome = bpy.context.active_object; dome.name = 'Lap_Dome'
dome.data.materials.append(M_WALL); link(dome, CL); smooth(dome)
for f_ in dome.data.polygons: f_.flip() if False else None
rr = random.Random(11)
M_LOOP = mat('Lap_Loop', '#EE8C94', 0.18, sss=0.15, coat=0.9); noise_bump(M_LOOP, 30, 0.15)
M_FATL = mat('Lap_Fat', '#F2C25A', 0.25, sss=0.1, coat=0.8); noise_bump(M_FATL, 25, 0.4)
# v8: the Set L loops/fat/grasper are rebuilt by scripts/lap_v8.py (smooth loops crossing the view, no cut ends, a probing grasper)
for k in range(9):
    a = k * 0.7; pts = [L0 + V((math.cos(a + j * 0.9) * 0.3, 0.15 + 0.1 * math.sin(j + k), -0.25 + 0.06 * k + 0.05 * math.sin(a + j))) for j in range(5)]
    tube(f'Lap_Loop{k}', pts, 0.05 + 0.01 * (k % 3), M_FATL if k == 4 else M_LOOP, CL)
pl = bpy.data.lights.new('Lap_Light', 'SPOT'); pl.energy = 5; pl.spot_size = math.radians(90); pl.shadow_soft_size = 0.03; pl.color = (1, 0.97, 0.92)
plo = OB.new('Lap_Light', pl); CL.objects.link(plo); plo.location = L0 + V((0.03, -0.36, 0.06)); plo.rotation_euler = (math.radians(86), 0, 0)

# ================================================================== tray + ruler (S11) on the Mayo tray
tt = sc['TRAY_TOP']; MY = V(sc['MAYO'])
rulm = mat('Ruler', '#DDE3E8', 0.25, 0.9)
bpy.ops.mesh.primitive_cube_add(size=1); ru = bpy.context.active_object; ru.name = 'Ruler'
ru.scale = (0.016, 0.16, 0.0015); bpy.ops.object.transform_apply(scale=True); ru.data.materials.append(rulm); link(ru, CN)
ru.location = MY + V((0.03, 0.0, tt + 0.012))
# ruler markings via an image texture (mm ticks + 0..10 numbers), generated with PIL by make_scans? draw in blender instead:
ri = bpy.data.images.new('RulerMarks', 1024, 128, alpha=True)
px = [0.0] * (1024 * 128 * 4)
def put(x, y, c):
    if 0 <= x < 1024 and 0 <= y < 128:
        i = (y * 1024 + x) * 4; px[i:i + 4] = c
for mm in range(0, 161):
    x = int(20 + mm * 6.0); h = 60 if mm % 10 == 0 else (40 if mm % 5 == 0 else 24)
    for y in range(128 - h, 128):
        for dx in (0, 1, 2): put(x + dx, y, (0.05, 0.05, 0.05, 1))
ri.pixels = px; ri.pack()
sc['RULER_IMG'] = 'RulerMarks'
# decal plane for the marks
bpy.ops.mesh.primitive_plane_add(size=1); rd = bpy.context.active_object; rd.name = 'Ruler_Marks'
rd.scale = (0.016, 0.16, 1); bpy.ops.object.transform_apply(scale=True); link(rd, CN); rd.parent = ru; rd.location = (0, 0, 0.0009)
m_ = bpy.data.materials.new('RulerMarksM'); m_.use_nodes = True; N = m_.node_tree.nodes; L = m_.node_tree.links; P = N['Principled BSDF']
P.inputs['Base Color'].default_value = (0.05, 0.05, 0.05, 1)
ti = N.new('ShaderNodeTexImage'); ti.image = ri
tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(90))
L.new(tc.outputs['UV'], mp.inputs['Vector']); L.new(mp.outputs[0], ti.inputs['Vector'])
L.new(ti.outputs['Alpha'], P.inputs['Alpha']); rd.data.materials.append(m_)
sc['NEEDLE_TRAY'] = list(MY + V((0.008, -0.075, tt + 0.0105)))

# ================================================================== monitor screens: fresh emissive image materials
def screen_mat(obj, name):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); E = N.new('ShaderNodeEmission'); E.name = 'E'; E.inputs['Strength'].default_value = 1.6
    tc = N.new('ShaderNodeTexCoord'); MP = N.new('ShaderNodeMapping'); MP.name = 'MAP'; L.new(tc.outputs['UV'], MP.inputs['Vector'])
    gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.15; fr_ = N.new('ShaderNodeFresnel'); fr_.inputs[0].default_value = 1.5
    mx = N.new('ShaderNodeMixShader'); L.new(fr_.outputs[0], mx.inputs[0]); L.new(E.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs['Surface'])
    obj.data.materials.clear(); obj.data.materials.append(m); return m
screen_mat(OB['BoomMon_Screen'], 'BoomScreen')
for f in sorted(os.listdir(TEX)):
    if f.endswith('.png'): bpy.data.images.load(os.path.join(TEX, f), check_existing=True)

bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False)
print('BASE_SAVED', OUT)
