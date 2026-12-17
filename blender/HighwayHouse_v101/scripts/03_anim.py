"""C32 v101 animation: characters, props, traffic, construction, cameras, markers, render settings.
blender -b set3.blend --python 03_anim.py -- RIGDIR OUT.blend
Frames follow the VO (frame = 1 + round(t*60)). Shots: see TIMING.md."""
import bpy, math, sys, os, json, random
from mathutils import Vector, Matrix, Euler
a = sys.argv[sys.argv.index('--')+1:]; RIGDIR, OUT = a[0], a[1]
HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(HERE)
exec(open(os.path.join(HERE, 'lib_anim.py')).read())
AS = ''
exec(open(os.path.join(HERE, 'lib_mat.py')).read())
sc = bpy.context.scene; R_ = math.radians
D = json.load(open(bpy.data.filepath.replace('set3.blend', 'set_dims.json')))
DX, RI, RO, RS, H, mid, TL1 = D['DX'], D['RI'], D['RO'], D['RS'], D['H'], D['mid'], D['TL1']
KX = 600.0
S = dict(S1=(1, 174), S2=(175, 434), S3=(435, 521), S4=(522, 916), S5=(917, 1214), S6=(1215, 1370),
         S7=(1371, 1646), S8=(1647, 1889), S9=(1890, 2162), S10=(2163, 2574))
sc.frame_start, sc.frame_end = 1, 2574; sc.render.fps = 60
def const(obj):
    ad = obj.animation_data
    if ad and ad.action:
        for fc in all_fcurves(ad.action):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
def all_fcurves(act):
    try:
        return list(act.fcurves)
    except AttributeError:
        out = []
        for l in act.layers:
            for s in l.strips:
                for cb in s.channelbags: out += list(cb.fcurves)
        return out
def vis(obj, f, on):
    obj.hide_render = not on; obj.hide_viewport = not on
    obj.keyframe_insert('hide_render', frame=f); obj.keyframe_insert('hide_viewport', frame=f)
def vis_ranges(obj, ranges):
    """visible only inside [(f0,f1),...]"""
    vis(obj, 1, False)
    for f0, f1 in ranges:
        vis(obj, f0, True); vis(obj, f1+1, False)
def P(k): return bpy.data.collections['P_'+k]
def inst(key, name, loc=(0, 0, 0), rz=0.0, coll=None, scale=1.0):
    e = bpy.data.objects.new(name, None); e.instance_type = 'COLLECTION'; e.instance_collection = P(key)
    e.location = loc; e.rotation_euler = (0, 0, rz); e.scale = (scale,)*3
    (coll or sc.collection).objects.link(e); return e
random.seed(7)
# =====================================================================================  characters
def append_rig(path, name):
    with bpy.data.libraries.load(path, link=False) as (src, dst): dst.objects = [n for n in src.objects]
    for o in dst.objects: sc.collection.objects.link(o)
    return bpy.data.objects[name+'_rig'], bpy.data.objects[name]
leo, leo_mesh = append_rig(f'{RIGDIR}/leo_rig.blend', 'leo')
ben, ben_mesh = append_rig(f'{RIGDIR}/benny_rig.blend', 'benny')
for pb in list(leo.pose.bones) + list(ben.pose.bones): pb.rotation_mode = 'QUATERNION'
# skin stays true: no tint; slight sheen so the key light gives speculars
def place(rig, f, loc, rz):
    rig.location = loc; rig.rotation_euler = (0, 0, R_(rz))
    rig.keyframe_insert('location', frame=f); rig.keyframe_insert('rotation_euler', frame=f)
def reset(rig, f, legs=True):
    for pb in rig.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0); pb.keyframe_insert('rotation_quaternion', frame=f, group=pb.name)
        if pb.name in ('root', 'foot_ik.L', 'foot_ik.R'):
            pb.location = (0, 0, 0); pb.keyframe_insert('location', frame=f, group=pb.name)
    idle(rig, f) if legs else None
HL = leo['H']
# ----- door pivot (house_b glazed front door: frame/glass/knob/screen/curtain objects)
door = bpy.data.objects.new('DoorPivot', None); bpy.data.collections['EXT'].objects.link(door)
door.location = (-4.91, -4.20, 0.64); bpy.context.view_layer.update()
for n in ('Object_33', 'Object_34', 'Object_35', 'Object_36', 'Object_37'):
    o = bpy.data.objects.get(n)
    if o:
        mw = o.matrix_world.copy(); o.parent = door; o.matrix_world = mw
bpy.context.view_layer.update()
door.rotation_euler = (0, 0, R_(100)); door.keyframe_insert('rotation_euler', frame=1)   # open, swung into the hall
# ----- Leo per shot
PORCH = 0.64
LOCS = {}
def hold(rig, f, bones=('root', 'foot_ik.L', 'foot_ik.R')):
    sc.frame_set(f)
    for n in bones:
        rig.pose.bones[n].keyframe_insert('location', frame=f, group=n)
        rig.pose.bones[n].keyframe_insert('rotation_quaternion', frame=f, group=n)
def rebase(rig, f, base_loc, rz, dy, dz=0.0):
    """after a walk that moved root/feet to armature y=dy: move the object there and zero root/feet at f"""
    hold(rig, f-1)
    w = Matrix.Rotation(R_(rz), 3, 'Z') @ Vector((0, dy, 0))
    nl = Vector(base_loc) + w
    place(rig, f, tuple(nl), rz)
    lkey(rig, 'root', f, (0, 0, dz)); lkey(rig, 'foot_ik.L', f, (0, 0, 0)); lkey(rig, 'foot_ik.R', f, (0, 0, 0))
    qkey(rig, 'foot_ik.L', f, []); qkey(rig, 'foot_ik.R', f, [])
    return tuple(nl)
def leo_s2_s3():
    f0, f1 = S['S2']; reset(leo, f0); place(leo, f0, (-4.55, -4.95, PORCH), 50)
    idle(leo, 205, {'head': [('X', 6), ('Z', -6)]})            # looks down at the cheque
    idle(leo, 300, {'head': [('X', 9), ('Z', -4)]}, breathe=1.5)
    idle(leo, 434, {'head': [('X', 4), ('Z', 0)]})
    # S3: two head shakes (440-472), turn (472-484), walk inside through the open door
    for f, z in ((440, 0), (447, 16), (455, -16), (463, 15), (470, -10), (475, 0)):
        qkey(leo, 'head', f, [('X', 3), ('Z', z)]); qkey(leo, 'neck', f, [('Z', z*0.3)])
    place(leo, 474, (-4.55, -4.95, PORCH), 50)
    for f, rz in ((476, 80), (480, 130), (484, 180)):
        leo.rotation_euler = (0, 0, R_(rz)); leo.keyframe_insert('rotation_euler', frame=f)
    walk(leo, 484, 4, stride=1.3, steps_per_s=2.3)
leo_s2_s3()
def leo_s5():
    f0, f1 = S['S5']; reset(leo, f0); base = (DX, -20.7, 0.0); place(leo, f0, base, 180)
    lkey(leo, 'root', f0, (0, 0, -0.225))
    fe, fl = walk(leo, f0, 10, stride=1.0, steps_per_s=60/24, crouch=0.75, lean=14, swing=22)
    fe = int(fe)+1
    nl = rebase(leo, fe, base, 180, fl, dz=-0.225)
    idle(leo, fe, {'chest': [('X', 27)], 'head': [('X', -8)]})
    idle(leo, fe+22, {'head': [('X', -12)], 'neck': [('X', -3)]})
    lkey(leo, 'root', fe+22, (0, 0, 0))
    idle(leo, 1214, {'head': [('X', -14)], 'neck': [('X', -4)]})
leo_s5()
def leo_s6():
    f0, f1 = S['S6']; reset(leo, f0); place(leo, f0, (DX, -13.2, 0.0), 180)
    idle(leo, 1240, {'head': [('X', -14)], 'neck': [('X', -4)]}, breathe=1)   # looks up at the house
    idle(leo, 1290, {'head': [('X', -10)], 'neck': [('X', -3)]})
    idle(leo, 1297, {'head': [('X', -2)], 'neck': [('X', -2)]})            # nod
    idle(leo, 1304, {'head': [('X', -12)], 'neck': [('X', -3)]})
    # one open hand toward the house (right arm), hold, relax
    idle(leo, 1310, {'head': [('X', -12)], 'upperarm.R': [('Y', 22), ('X', -48)], 'forearm.R': [('X', -14)], 'hand.R': []})
    idle(leo, 1345, {'head': [('X', -10)], 'upperarm.R': [('Y', 24), ('X', -50)], 'forearm.R': [('X', -12)], 'hand.R': []})
    idle(leo, 1370, {'head': [('X', -8)]})
leo_s6()
def leo_s7():
    f0, f1 = S['S7']; reset(leo, f0); place(leo, f0, (-4.46, -11.6, 0.0), 0)
    keys = [(1371, 0, 0), (1405, 25, 0), (1430, -20, 2), (1452, 22, 3), (1490, -25, 6), (1520, 20, 8), (1545, -15, 10), (1575, 18, 13), (1605, -10, 15), (1646, 5, 18)]
    for f, z, droop in keys:
        idle(leo, f, {'head': [('X', droop*0.6), ('Z', z)], 'neck': [('X', droop*0.4), ('Z', z*0.3)], 'chest': [('X', droop*0.3)]}, breathe=0.8 if f % 2 else 0)
leo_s7()
def leo_sit(rig, f, seat_drop=0.44, feet_fwd=0.44, hands='lap'):
    lkey(rig, 'root', f, (0, 0.0, -seat_drop))
    lkey(rig, 'foot_ik.L', f, (0, -feet_fwd, 0)); lkey(rig, 'foot_ik.R', f, (0, -feet_fwd, 0))
    qkey(rig, 'foot_ik.L', f, []); qkey(rig, 'foot_ik.R', f, [])
def leo_s8():
    f0, f1 = S['S8']; reset(leo, f0); place(leo, f0, (KX-1.25, 1.18, 0.0), 0)
    for f in (f0, 1700, 1760, 1800, 1812):
        leo_sit(leo, f)
    base = {'hips': [('X', -4)], 'spine': [('X', 8)], 'chest': [('X', 10)], 'upperarm.L': [('Y', -8), ('X', -24)], 'upperarm.R': [('Y', 8), ('X', -24)],
            'forearm.L': [('X', -58), ('Z', 12)], 'forearm.R': [('X', -58), ('Z', -12)], 'hand.L': [('X', 16)], 'hand.R': [('X', 16)]}
    def pz(f, extra):
        d = dict(base); d.update(extra); idle(leo, f, d)
    pz(f0, {'head': [('X', 4)]}); pz(1700, {'head': [('X', 0)]})
    pz(1745, {'head': [('X', -4), ('Z', 8)], 'neck': [('Z', 4)]})       # hears the truck, lifts head
    pz(1800, {'head': [('X', -6), ('Z', 10)]})
    pz(1822, {'head': [('X', -2), ('Z', 60)], 'neck': [('Z', 22)]})   # snaps to the falling frame
    pz(1860, {'head': [('X', 8), ('Z', 52)], 'neck': [('Z', 20)]})
    for f in (1822, 1860, 1889): leo_sit(leo, f)
leo_s8()
def leo_s9():
    f0, f1 = S['S9']; reset(leo, f0); base = (DX, -47.8, 0.0); place(leo, f0, base, 0)
    lkey(leo, 'root', f0, (0, 0, -0.30))
    fe, fl = walk(leo, f0, 3, stride=0.8, steps_per_s=60/28, crouch=1.0); fe = int(fe)+1
    nl = rebase(leo, fe, base, 0, fl, dz=-0.30)
    idle(leo, fe, {'chest': [('X', 22)], 'head': [('X', -14)]})
    idle(leo, fe+22, {'head': [('X', 14)], 'neck': [('X', 6)]}); lkey(leo, 'root', fe+22, (0, 0, 0))
    f2 = fe+24
    nl2 = rebase(leo, f2, nl, 0, 0.0)
    fe2, fl2 = walk(leo, f2, 3, stride=1.0, steps_per_s=1.5, droop=16, swing=10); fe2 = int(fe2)+1
    idle(leo, fe2+4, {'head': [('X', 12)], 'neck': [('X', 6)], 'chest': [('X', 4)]})
    idle(leo, fe2+30, {'head': [('X', 2), ('Z', 58)], 'neck': [('Z', 24)], 'chest': [('Z', 6)]})
    idle(leo, 2162, {'head': [('X', 4), ('Z', 60)], 'neck': [('Z', 24)], 'chest': [('Z', 6)]})
leo_s9()
LEO_R = [S['S2'], (S['S3'][0], S['S3'][1]), S['S5'], S['S6'], S['S7'], S['S8'], S['S9'], S['S10']]
vis_ranges(leo, LEO_R); vis_ranges(leo_mesh, LEO_R)
# Benny: porch, in front of Leo, holds the cheque in his LEFT hand toward the camera side
reset(ben, 175, legs=False); place(ben, 175, (-3.92, -5.80, PORCH), -72)
def bpose(f, up):
    qkey(ben, 'forearm.L', f, [('X', -78*up), ('Z', -12*up)]); qkey(ben, 'upperarm.L', f, [('X', -14*up), ('Y', 3)])
    qkey(ben, 'hand.L', f, [('Y', -60*up), ('X', 8*up)])
    for n in ('forearm.R', 'upperarm.R', 'hand.R', 'head', 'neck', 'chest', 'spine', 'hips'): qkey(ben, n, f, [])
bpose(175, 0.0); bpose(196, 0.0); bpose(214, 1.0); bpose(434, 1.0); bpose(450, 1.0); bpose(492, 0.55); bpose(521, 0.5)
for f, z, x in ((175, 0, 0), (240, -4, 4), (300, -6, 6), (360, -3, 5), (440, 0, 0), (470, -2, 3), (521, -4, 6)):
    qkey(ben, 'head', f, [('X', x), ('Z', z)])
vis_ranges(ben, [(175, 521)]); vis_ranges(ben_mesh, [(175, 521)])
# cheque: child of Benny's left hand bone
img = bpy.data.images.load(os.path.join(FILM, 'tex', 'cheque.png'))
bpy.ops.mesh.primitive_plane_add(size=1); chq = bpy.context.object; chq.name = 'Cheque'
chq.scale = (0.24, 0.108, 1); bpy.ops.object.transform_apply(scale=True)
m = bpy.data.materials.new('cheque'); m.use_nodes = True; N = m.node_tree.nodes; t = N.new('ShaderNodeTexImage'); t.image = img
m.node_tree.links.new(t.outputs[0], N['Principled BSDF'].inputs['Base Color']); N['Principled BSDF'].inputs['Roughness'].default_value = 0.45
chq.data.materials.append(m)
sol = chq.modifiers.new('thick', 'SOLIDIFY'); sol.thickness = 0.0015
CHQ = dict(off=[-0.095, 0.012, 0.018], rot=[86, 0, -8])
if os.path.exists(os.path.join(HERE, 'cheque_offset.json')): CHQ = json.load(open(os.path.join(HERE, 'cheque_offset.json')))
for f in range(175, 522):
    sc.frame_set(f)
    tail = ben.matrix_world @ ben.pose.bones['hand.L'].tail
    chq.location = tail + Vector(CHQ['off']); chq.rotation_euler = [R_(x) for x in CHQ['rot']]
    chq.keyframe_insert('location', frame=f); chq.keyframe_insert('rotation_euler', frame=f)
vis_ranges(chq, [(175, 521)])
bpy.ops.object.light_add(type='POINT', location=(-4.46, -1.6, 2.2)); hl = bpy.context.object; hl.name = 'HallLight'
hl.data.energy = 250; hl.data.color = srgb('FFD9A8'); hl.data.shadow_soft_size = 0.5
logo = bpy.data.images.load(os.path.join(os.path.dirname(os.path.dirname(FILM)), 'blender', 'assets', 'brand', 'DaKrasFilms_logo_dark.png') if False else '/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_dark.png')
ml = bpy.data.materials.new('logo_decal'); ml.use_nodes = True; nt = ml.node_tree; N = nt.nodes
ti = N.new('ShaderNodeTexImage'); ti.image = logo; tr = N.new('ShaderNodeBsdfTransparent'); mxs = N.new('ShaderNodeMixShader'); pr = N['Principled BSDF']
pr.inputs['Roughness'].default_value = 0.35
nt.links.new(ti.outputs['Color'], pr.inputs['Base Color']); nt.links.new(ti.outputs['Alpha'], mxs.inputs[0])
nt.links.new(tr.outputs[0], mxs.inputs[1]); nt.links.new(pr.outputs[0], mxs.inputs[2]); nt.links.new(mxs.outputs[0], N['Material Output'].inputs['Surface'])
for sx in (1, -1):
    bpy.ops.mesh.primitive_plane_add(size=1); d = bpy.context.object; d.name = f'TruckLogo{sx}'
    d.scale = (4.4, 1.88, 1); bpy.ops.object.transform_apply(scale=True)
    d.rotation_euler = (R_(90), 0, R_(90 if sx > 0 else -90)); d.location = (sx*1.565, 2.9, 2.35)
    d.data.materials.append(ml)
    for u in list(d.users_collection): u.objects.unlink(d)
    P('truck').objects.link(d)
# hatchback glass: clear so Leo reads through the rear window in S10
g = bpy.data.materials.get('Glass.001')
if g:
    pg = g.node_tree.nodes.get('Principled BSDF')
    if pg:
        for l in list(pg.inputs['Alpha'].links): g.node_tree.links.remove(l)
        pg.inputs['Alpha'].default_value = 0.06; pg.inputs['Roughness'].default_value = 0.05
        pg.inputs['Base Color'].default_value = (0.75, 0.85, 0.9, 1)
# S5 only: tunnel point lights move up onto the side wall so Leo's head never passes through a light (S9 keeps them as they were)
for lt in [o for o in bpy.data.objects if o.name.startswith('TunnelLight')]:
    p0 = lt.location.copy(); p1 = p0 + Vector((0.62, 0, -0.05))
    for f, p in ((1, p0), (917, p1), (1215, p0)):
        lt.location = p; lt.keyframe_insert('location', frame=f)
    for fc in all_fcurves(lt.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
# =====================================================================================  traffic on the ring
C_T = bpy.data.collections['TRAFFIC']
lanes = [(RI+0.7+1.725+3.45*k, -1) for k in range(3)] + [(mid+0.3+1.725+3.45*k, +1) for k in range(3)]
models = ['car_sedan_a', 'car_sedan_b', 'car_suv', 'car_sedan_a', 'car_suv', 'car_sedan_b', 'truck']
V = 21.0/60  # m per frame
cars = []
for li, (r, d) in enumerate(lanes):
    piv = bpy.data.objects.new(f'LanePivot{li}', None); C_T.objects.link(piv); piv.location = (0, 0, H)
    w = d*V/r
    piv.rotation_euler = (0, 0, 0); piv.keyframe_insert('rotation_euler', index=2, frame=1)
    piv.rotation_euler = (0, 0, w*3000); piv.keyframe_insert('rotation_euler', index=2, frame=3001)
    for fc in all_fcurves(piv.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    n = 5 if li in (0, 5) else 6
    for j in range(n):
        t0 = 2*math.pi*j/n + random.uniform(-0.15, 0.15) + li*0.4
        mdl = models[(li*3+j) % 6] if not (j == 2 and li in (1, 4)) else 'truck'
        e = inst(mdl, f'Car_{li}_{j}', (r*math.cos(t0), r*math.sin(t0), 0), t0 + (math.pi if d > 0 else 0), C_T)
        e.parent = piv; cars.append((e, r, d, t0, w))
# visibility: S1 all; hidden S2..S5; S6 two cars; S7 trickle-in from beyond the frame edge; all from S8 on
def angle_at(t0, w, f): return (t0 + w*(f-1)) % (2*math.pi)
VIEW7 = R_(-90) % (2*math.pi)   # S7 camera looks out toward -Y
def first_hidden_entry(t0, w, d, fs):
    edge = (VIEW7 - d*R_(36)) % (2*math.pi)     # sector edge the car drives in through
    for f in range(fs, 1646):
        aa = angle_at(t0, w, f); dd = ((aa - edge + math.pi) % (2*math.pi)) - math.pi
        if -0.06 < dd*d < 0.0: return f
    return None
order = list(range(len(cars))); random.shuffle(order)
for rank, i in enumerate(order):
    e, r, d, t0, w = cars[i]
    rng = [S['S1']]
    if rank < 2: rng.append((S['S6'][0], 1370))
    fs = 1371 + int(rank*70/len(cars))
    fe_ = first_hidden_entry(t0, w, d, fs) if rank >= 2 else 1371
    if fe_: rng.append((fe_, 1646))
    rng.append((S['S8'][0], 2574))
    vis_ranges(e, rng)
# S7 convoy: extra cars on the two lanes nearest the yard, entering from beyond the frame edge after "traffic" (1400)
conv = []
for li in (0, 1):
    r, d = lanes[li]; piv = bpy.data.objects[f'LanePivot{li}']; w = d*V/r
    for j in range(9):
        t0 = 2*math.pi*j/9 + 0.35*li + 0.11
        if j == 0:   # lead car reaches the frame edge right on "traffic" (1400) / a second lane at 1430
            t0 = (VIEW7 - d*R_(36) + 0.01*d) - w*((1392 if li == 0 else 1425) - 1)
        e = inst(['car_sedan_b', 'car_suv', 'car_sedan_a'][(j+li) % 3], f'Conv_{li}_{j}', (r*math.cos(t0), r*math.sin(t0), 0), t0 + (math.pi if d > 0 else 0), C_T)
        e.parent = piv; conv.append((e, r, d, t0, w))
order2 = sorted(range(len(conv)), key=lambda i: conv[i][3])
for rank, i in enumerate(order2):
    e, r, d, t0, w = conv[i]
    fe_ = first_hidden_entry(t0, w, d, 1385)
    rng = []   # S7 only (S8-S10 keep the base traffic)
    if fe_: rng.append((fe_, 1646))
    vis_ranges(e, rng)
# =====================================================================================  construction (S4)
emb = bpy.data.objects['Embankment']
road_objs = [o for o in bpy.data.collections['ROAD'].objects if o.name != 'TunnelHole']
for o in road_objs:
    if o.name.startswith(('Tunnel',)): vis_ranges(o, [S['S1'], (700, 2574)])
    elif o is not emb: vis_ranges(o, [S['S1'], (560, 2574)])
for f, s in ((1, 1.0), (174, 1.0), (175, 0.02), (640, 0.02), (730, 1.0)):
    emb.scale = (1, 1, s); emb.keyframe_insert('scale', index=2, frame=f)
const_frames = [(174, 175)]
for fc in all_fcurves(emb.animation_data.action):
    for k in fc.keyframe_points:
        if k.co[0] in (174, 175): k.interpolation = 'CONSTANT'
mt = bpy.data.materials['asphalt'].node_tree.nodes
for nm, keys in (('Build', ((1, 1), (174, 1), (175, 0), (700, 0), (790, 1))), ('Paint', ((1, 1), (174, 1), (175, 0), (795, 0), (860, 1)))):
    s = mt[nm].outputs[0]
    for f, v in keys: s.default_value = v; s.keyframe_insert('default_value', frame=f)
# excavator: drives in, stops short of the fence at "demolishing" (554), swings away and leaves
exc = inst('excavator', 'Excavator', coll=bpy.data.collections['EXT'])
ang_e = math.atan2(-17.6, -13.2); dir_in = Vector((-math.cos(ang_e), -math.sin(ang_e), 0))
def epos(r): return Vector((r*math.cos(ang_e), r*math.sin(ang_e), 0))
rz_in = math.atan2(-dir_in.y, -dir_in.x)  # local -X (arm) along dir_in
for f, r, rz in ((522, 34, rz_in), (553, 22.2, rz_in), (561, 22.2, rz_in), (598, 22.6, rz_in+R_(150)), (640, 48, rz_in+R_(180))):
    exc.location = epos(r); exc.rotation_euler = (0, 0, rz); exc.keyframe_insert('location', frame=f); exc.keyframe_insert('rotation_euler', frame=f)
vis_ranges(exc, [(522, 640)])
doz = inst('bulldozer', 'Bulldozer', coll=bpy.data.collections['EXT'])
for f, th in ((650, R_(200)), (790, R_(330))):
    rr = 30.0
    doz.location = (rr*math.cos(th), rr*math.sin(th), 0.0); doz.rotation_euler = (0, 0, th+math.pi)  # blade forward (-Y) along +theta tangent
    doz.keyframe_insert('location', frame=f); doz.keyframe_insert('rotation_euler', frame=f)
dz = doz.driver_add('location', 2).driver; dz.type = 'SCRIPTED'
vv = dz.variables.new(); vv.name = 's'; vv.targets[0].id = emb; vv.targets[0].data_path = 'scale[2]'
dz.expression = f's*{H}'
vis_ranges(doz, [(650, 790)])
# =====================================================================================  sun: time-lapse sweep in S4, dusk arc in S7
sun = bpy.data.objects['Sun']
def sunk(f, el, az, e=6.2, col=(1.0, 0.93, 0.84)):
    sun.rotation_euler = (R_(90-el), 0, R_(az)); sun.keyframe_insert('rotation_euler', frame=f)
    sun.data.energy = e; sun.data.keyframe_insert('energy', frame=f)
    sun.data.color = col; sun.data.keyframe_insert('color', frame=f)
sunk(1, 48, -35); sunk(521, 48, -35); sunk(522, 30, -110); sunk(916, 52, -10); sunk(917, 48, -35)
sunk(1558, 48, -35); sunk(1600, 14, 60, 4.6, (1.0, 0.62, 0.32)); sunk(1630, 30, 10, 5.4, (1.0, 0.85, 0.7)); sunk(1646, 48, -35)
# =====================================================================================  kitchen: truck, rattles, picture frame
C_K = bpy.data.collections['KITCHEN']
ktr = inst('truck', 'K_truck', coll=C_K)
for f, x in ((1647, -26), (1790, 6)):
    ktr.location = (KX+x, 17.6, 1.2); ktr.rotation_euler = (0, 0, R_(90)); ktr.keyframe_insert('location', frame=f)
ktr.keyframe_insert('rotation_euler', frame=1647)
dishes = inst('dishes', 'K_dishes', (KX-1.40, 0.40, 0.76), 0, C_K, scale=0.55)
rack = bpy.data.objects.get('K_rack')
def rattle(obj, f0, f1, amp_loc=0.003, amp_rot=1.2, seed=1):
    rnd = random.Random(seed); base_l = obj.location.copy(); base_r = obj.rotation_euler.copy()
    obj.keyframe_insert('location', frame=f0); obj.keyframe_insert('rotation_euler', frame=f0)
    for f in range(f0+2, f1, 2):
        k = math.sin(math.pi*(f-f0)/(f1-f0))
        obj.location = base_l + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), abs(rnd.uniform(0, 1))))*amp_loc*k
        obj.rotation_euler = Euler((base_r.x+R_(rnd.uniform(-1, 1)*amp_rot*k*0.3), base_r.y+R_(rnd.uniform(-1, 1)*amp_rot*k*0.3), base_r.z+R_(rnd.uniform(-1, 1)*amp_rot*k)))
        obj.keyframe_insert('location', frame=f); obj.keyframe_insert('rotation_euler', frame=f)
    obj.location = base_l; obj.rotation_euler = base_r; obj.keyframe_insert('location', frame=f1); obj.keyframe_insert('rotation_euler', frame=f1)
rattle(dishes, 1736, 1832, seed=3)
if rack: rattle(rack, 1740, 1832, 0.004, 1.5, seed=5)
pf = inst('picture_frame', 'K_frame', (KX-0.25, 1.985, 1.62), 0, C_K, scale=1.0)
pf.rotation_euler = (R_(90), 0, 0) if False else (0, 0, 0)
# tilt on its nail (1790-1815), then drop and land face-down on the floor at 1822 (no glass break)
for f, loc, rot in ((1647, (KX-0.25, 1.985, 1.62), (0, 0, 0)), (1780, (KX-0.25, 1.985, 1.62), (0, 0, 0)), (1796, (KX-0.25, 1.985, 1.62), (0, R_(4), 0)),
                    (1806, (KX-0.25, 1.985, 1.62), (0, R_(-7), 0)), (1815, (KX-0.23, 1.975, 1.60), (0, R_(11), 0)), (1819, (KX-0.22, 1.93, 1.40), (R_(-25), R_(14), 0)),
                    (1824, (KX-0.20, 1.80, 0.02), (R_(-90), R_(16), 0)), (1827, (KX-0.20, 1.78, 0.04), (R_(-86), R_(16), 0)), (1830, (KX-0.20, 1.78, 0.015), (R_(-90), R_(16), 0))):
    pf.location = loc; pf.rotation_euler = rot; pf.keyframe_insert('location', frame=f); pf.keyframe_insert('rotation_euler', frame=f)
# =====================================================================================  S9/S10 hatchback with boxes
car = inst('hatchback', 'HeroCar', (DX-1.3, -51.6, 0.0), R_(-90), bpy.data.collections['EXT'])
boxes = []
for i, (lx, ly, lz, rz) in enumerate(((0.10, 0.85, 1.43, 8), (-0.25, -0.25, 1.43, -6), (0.15, -0.05, 1.77, 20))):
    b = inst('cardboard_box', f'RoofBox{i}', (lx, ly, lz), R_(rz), bpy.data.collections['EXT'], scale=1.15)
    b.parent = car; boxes.append(b)
for f, x in ((2162, DX-1.3), (2185, DX-1.3), (2260, DX-9.0), (2400, DX-46.0), (2543, DX-100.0)):
    car.location = (x, -51.6, 0.0); car.keyframe_insert('location', frame=f)
# Leo rides in the driver's seat in S10 (seated pose, parented via constraint-free keyed location following the car)
def leo_s10():
    f0, f1 = S['S10']; reset(leo, f0)
    for f in range(f0, f1+1, 6):
        sc.frame_set(f); c = car.matrix_world.translation
        leo.location = (c.x+0.12, c.y-0.47, -0.12); leo.rotation_euler = (0, 0, R_(-90)); leo.keyframe_insert('location', frame=f); leo.keyframe_insert('rotation_euler', frame=f)
    for f in (f0, 2300, 2382, 2420, f1): leo_sit(leo, f, seat_drop=0.47, feet_fwd=0.5)
    base = {'upperarm.L': [('X', -38)], 'upperarm.R': [('X', -38)], 'forearm.L': [('X', -45)], 'forearm.R': [('X', -45)]}
    for f, z in ((f0, 0), (2300, 5), (2382, 70), (2460, 75), (f1, 70)):
        d = dict(base); d['head'] = [('Z', z*0.6), ('X', 4)]; d['neck'] = [('Z', z*0.25)]; d['chest'] = [('Z', z*0.15)]; idle(leo, f, d)
leo_s10()
# =====================================================================================  cameras (one per shot, hard cuts by markers)
def camera(name, keys, lens=30, fstop=None, focus=None):
    """keys: [(frame, loc, target)] ; Track To (world up) keeps the horizon level"""
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_start = 0.05; cd.clip_end = 2000
    cam = bpy.data.objects.new(name, cd); sc.collection.objects.link(cam)
    tg = bpy.data.objects.new(name+'_tgt', None); sc.collection.objects.link(tg)
    c = cam.constraints.new('TRACK_TO'); c.target = tg; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    for k in keys:
        f, loc, tgt = k[0], k[1], k[2]
        cam.location = loc; cam.keyframe_insert('location', frame=f); tg.location = tgt; tg.keyframe_insert('location', frame=f)
        if len(k) > 3: cd.lens = k[3]; cd.keyframe_insert('lens', frame=f)
    if fstop:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop; cd.dof.focus_object = focus
    return cam
cams = {}
H0 = Vector((0, -2, 2))
cams['S1'] = camera('CAM_S1', [(1, (0, -6, 125), (0, -1.5, 0), 30), (60, (0, -14, 95), (0, -2, 0), 30), (174, (-2, -44, 24), (-1.5, -2, 2.5), 30)])
cams['S2'] = camera('CAM_S2', [(175, (-4.35, -10.4, 1.8), (-4.3, -5.3, 1.75), 32), (262, (-4.3, -9.5, 1.75), (-4.25, -5.35, 1.7), 34),
                               (330, (-4.3, -8.2, 1.62), (-4.15, -5.6, 1.52), 38)])
cams['S3'] = camera('CAM_S3', [(435, (-2.4, -5.95, 1.95), (-4.6, -4.85, 1.8), 30), (521, (-2.45, -5.98, 1.95), (-4.6, -4.6, 1.8), 30)])
# push-in: the cheque in the foreground, Leo's face behind it (computed from the evaluated cheque/head)
sc.frame_set(372); cq = chq.matrix_world.translation.copy(); lh = leo.matrix_world @ leo.pose.bones['head'].head
dv = (cq - lh); dv.z = 0; dv.normalize()
cp = cq + dv*0.95 + Vector((0, 0, 0.02)); ct = cq.lerp(lh, 0.35)
c2 = bpy.data.objects['CAM_S2']; t2 = bpy.data.objects['CAM_S2_tgt']
for f in (372, 434):
    c2.location = cp + Vector((0, 0, 0.0 if f == 372 else -0.01)); c2.keyframe_insert('location', frame=f); t2.location = ct; t2.keyframe_insert('location', frame=f)
    c2.data.lens = 34; c2.data.keyframe_insert('lens', frame=f)
cams['S4'] = camera('CAM_S4', [(522, (-6.8, -12.8, 2.0), (-12.8, -18.6, 2.4), 26), (575, (-5.5, -13.5, 3.2), (-11.5, -18.5, 2.2), 26),
                               (620, (4, -24, 8), (-3, -6, 1.5), 26), (680, (6, -40, 20), (0, -4, 0.5), 26), (740, (2, -50, 36), (0, -4, 0), 26), (800, (0, -30, 72), (0, -2.5, 0), 28),
                               (860, (0, -9, 94), (0, -1.5, 0), 28), (916, (0, -7.5, 97), (0, -1.5, 0), 28)])
cams['S5'] = camera('CAM_S5', [])
cams['S6'] = camera('CAM_S6', [(1215, (DX+1.3, -15.75, 1.15), (DX-1.6, -3, 3.4), 24), (1370, (DX+1.2, -15.1, 1.2), (DX-1.6, -3, 3.5), 24)])
cams['S7'] = camera('CAM_S7', [(1371, (-3.0, -7.9, 2.9), (-5.2, -20, 0.8), 24), (1646, (-3.8, -8.0, 2.85), (-6.2, -20, 0.8), 24)])
cams['S8'] = camera('CAM_S8', [(1647, (KX-1.05, -1.25, 1.32), (KX-1.0, 1.6, 1.38), 22), (1889, (KX-1.02, -1.05, 1.32), (KX-1.0, 1.6, 1.38), 22)])
cams['S9'] = camera('CAM_S9', [(1890, (DX+3.4, -55.2, 1.55), (DX-0.4, -47.6, 1.25), 30), (2162, (DX+3.0, -54.6, 1.55), (DX-0.6, -48.6, 1.25), 30)])
cams['S10'] = camera('CAM_S10', [])
# S5: track backward in front of Leo inside the pipe, then swing to his side at the mouth for the house reveal
def bake_s5_camera():
    cs5 = cams['S5']; tg5 = bpy.data.objects['CAM_S5_tgt']
    for ob in (cs5, tg5):
        if ob.animation_data: ob.animation_data_clear()
    for f in range(917, 1215, 6):
        sc.frame_set(f); hp = leo.matrix_world @ leo.pose.bones['head'].head
        if f < 1160:
            loc = Vector((DX+0.1, hp.y+1.3, 1.36)); tgt = Vector((DX, hp.y, hp.z-0.2))
        else:
            u = min(1.0, (f-1160)/40); u = u*u*(3-2*u)
            loc = Vector((DX+0.1, hp.y+1.3, 1.38)).lerp(Vector((DX-1.6, hp.y+0.5, 1.3)), u)
            tgt = Vector((DX, hp.y, hp.z-0.25)).lerp(Vector((DX+0.5, -4.0, 3.2)), u)
        cs5.location = loc; cs5.keyframe_insert('location', frame=f); tg5.location = tgt; tg5.keyframe_insert('location', frame=f)
bake_s5_camera()
cams['S5'].data.lens = 45
cs10 = cams['S10']; tg10 = bpy.data.objects['CAM_S10_tgt']
for f in range(2163, 2544, 6):
    sc.frame_set(f); c = car.matrix_world.translation.copy()
    u = max(0.0, min(1.0, (f-2300)/(2490-2300))); u = u*u*(3-2*u)
    near = c + Vector((4.6, -1.7, 1.6)); far = Vector((0, -6, 125))
    sv = max(0.0, min(1.0, (f-2290)/(2370-2290))); sv = sv*sv*(3-2*sv)   # turn onto the ring early: no empty frames
    loc = near.lerp(far, u); tgt = (c + Vector((0, 0, 1.0))).lerp(Vector((0, -1.5, 0)), sv)
    cs10.location = loc; cs10.keyframe_insert('location', frame=f); tg10.location = tgt; tg10.keyframe_insert('location', frame=f)
cs10.data.lens = 28; cams['S10'].data.lens = 30
cams['S1'].data.lens = 30
for k, (f0, f1) in S.items():
    mk = sc.timeline_markers.new(k, frame=f0); mk.camera = cams[k]
sc.camera = cams['S1']
# =====================================================================================  render settings + grade
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.cycles.samples = 128; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 8
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.4
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Very High Contrast'; sc.view_settings.exposure = 0.15
sc.render.image_settings.file_format = 'PNG'
# grade: AgX Very High Contrast (passes style_check 5/5; no curve mapping: it clips scene-linear at 1.0)
sc.view_settings.use_curve_mapping = False
sc.render.use_compositing = False
# hold every pose channel up to each shot start, so nothing drifts toward the next shot's keys during a shot
CUTS = [S[k][0] for k in ('S2', 'S4', 'S5', 'S6', 'S7', 'S8', 'S9', 'S10')]
for o in (leo, ben):
    for fc in all_fcurves(o.animation_data.action):
        if not fc.data_path.startswith('pose.bones'): continue
        for f0 in CUTS:
            prev = [k for k in fc.keyframe_points if k.co[0] < f0 - 0.5]
            if not prev: continue
            last = max(prev, key=lambda k: k.co[0])
            has_reset = any(abs(k.co[0] - f0) < 0.5 for k in fc.keyframe_points)
            if has_reset and last.co[0] < f0 - 1.5:
                fc.keyframe_points.insert(f0 - 1, last.co[1], options={'FAST'})
        fc.update()
for o in (leo, ben):
    for fc in all_fcurves(o.animation_data.action):
        if fc.data_path in ('location', 'rotation_euler'):
            for k in fc.keyframe_points:
                f = k.co[0]
                k.interpolation = 'LINEAR' if (o is leo and ((474 <= f < 484 and fc.data_path == 'rotation_euler') or f >= 2163)) else 'CONSTANT'
bake_s5_camera()   # re-bake after the final key passes (constant object keys) so the camera tracks Leo's final motion
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('ANIM_OK')
