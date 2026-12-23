"""HighwayHouse v201 stage 2: the film.  blender -b set.blend --python film.py -- RIG.blend ASSETS_DIR OUT.blend
World/time of day, construction stages, traffic, props (cheque, mug, photo, box), the Grafter + developer arm, devices
(compositor outlines, rings, counter, ghost cheque), grade, then shots.py (performance + camera)."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hlib import *
from char import *

A = sys.argv[sys.argv.index('--') + 1:]
RIG, AS, OUT = os.path.abspath(A[0]), os.path.abspath(A[1]), os.path.abspath(A[2])
PH = os.path.join(AS, 'ph')
FEND = 2543
rnd = random.Random(320)
sc = bpy.context.scene; vl = bpy.context.view_layer
sc.frame_start, sc.frame_end = 1, FEND
vl.layer_collection.children['LIB'].exclude = False
C_CH = coll('CHAR'); C_FX = coll('FX'); C_DEV = coll('DEVICES'); C_TRAF = bpy.data.collections['TRAFFIC']
C_LIB = bpy.data.collections['LIB']; C_BUILD = bpy.data.collections['BUILD']; C_ROAD = bpy.data.collections['ROAD']
K = Vector(sc['K'])
SH = {1: (1, 121), 2: (122, 342), 3: (343, 520), 4: (521, 788), 5: (789, 936), 6: (937, 1214), 7: (1215, 1370),
      8: (1371, 1484), 9: (1485, 1646), 10: (1647, 1889), 11: (1890, 2069), 12: (2070, 2162), 13: (2163, 2366), 14: (2367, FEND)}
OB = bpy.data.objects
def frame_from(y_dir, x_hint):
    Y = Vector(y_dir).normalized(); X = Vector(x_hint); X = (X - X.dot(Y) * Y).normalized(); Z = X.cross(Y)
    return Matrix((X, Y, Z)).transposed()

# ================================================================== time-of-day states
# NIGHT: 1-121 (blue hour hook) ; DAY 122-1579 ; dusk blend 1580-1646 ; NIGHT 1647-2097 (kitchen) ; DAY 2098-end
NIGHT_KEYS = [(1, 1.0), (121, 1.0), (122, 0.0), (1580, 0.0), (1646, 1.0), (2097, 1.0), (2098, 0.0), (FEND, 0.0)]
sc['night'] = 1.0
for f, v in NIGHT_KEYS:
    sc['night'] = v; sc.keyframe_insert('["night"]', frame=f)
set_interp(sc, 'LINEAR')
# constant jumps at the hidden switches (121->122, 2097->2098)
for fc in iter_fcurves(sc.animation_data.action):
    for k in fc.keyframe_points:
        if int(k.co.x) in (121, 2097): k.interpolation = 'CONSTANT'

def drive(idb, path, expr='night', index=-1):
    fc = idb.driver_add(path, index) if index >= 0 else idb.driver_add(path)
    d = fc.driver; d.type = 'SCRIPTED'
    v = d.variables.new(); v.name = 'night'; v.targets[0].id_type = 'SCENE'; v.targets[0].id = sc; v.targets[0].data_path = '["night"]'
    d.expression = expr
    return fc

# world: day HDRI <-> dusk HDRI, mixed by night
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links
bg = N['Background']; out_w = N['World Output']
tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['Generated'], mp.inputs['Vector'])
mp.inputs['Rotation'].default_value = (0, 0, math.radians(200))
tday = N.new('ShaderNodeTexEnvironment'); tday.image = bpy.data.images.load(f'{PH}/hdri/kloofendal_48d_partly_cloudy_puresky_2k.hdr'); L.new(mp.outputs[0], tday.inputs[0])
tdsk = N.new('ShaderNodeTexEnvironment'); tdsk.image = bpy.data.images.load(f'{PH}/hdri/qwantani_dusk_2_2k.hdr'); L.new(mp.outputs[0], tdsk.inputs[0])
# dusk lifted toward blue hour (cool) so the hook never reads dark
dsk_tint = N.new('ShaderNodeMix'); dsk_tint.data_type = 'RGBA'; dsk_tint.blend_type = 'MULTIPLY'; dsk_tint.inputs['Factor'].default_value = 0.6
L.new(tdsk.outputs[0], dsk_tint.inputs[6]); dsk_tint.inputs[7].default_value = (*srgb('#5F86D8'), 1)
mixw = N.new('ShaderNodeMix'); mixw.data_type = 'RGBA'; mixw.name = 'DayNight'
L.new(tday.outputs[0], mixw.inputs[6]); L.new(dsk_tint.outputs[2], mixw.inputs[7]); L.new(mixw.outputs[2], bg.inputs['Color'])
drive(mixw.inputs['Factor'], 'default_value', 'night')
drive(bg.inputs['Strength'], 'default_value', '0.55*(1-night) + 0.9*night')
# sun: day key, off at night (a cool moon fill stays)
sun = OB.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.angle = math.radians(1.2); sun.data.color = srgb('#FFF1DC')
drive(sun.data, 'energy', '4.2*(1-night) + 0.35*night')
drive(sun.data, 'color', '1.0*(1-night)+0.62*night', 0); drive(sun.data, 'color', '0.95*(1-night)+0.74*night', 1); drive(sun.data, 'color', '0.86*(1-night)+1.0*night', 2)
SUN_KEYS = [(1, 35, 200), (520, 48, 150), (560, 30, 80), (600, 60, 150), (640, 35, 230), (690, 55, 120), (740, 42, 160), (789, 48, 150), (FEND, 48, 150)]
for f, elev, az in SUN_KEYS:      # S4 time-lapse: the sun arcs twice, shadows race
    sun.rotation_euler = Euler((math.radians(90 - elev), 0, math.radians(az)), 'XYZ'); sun.keyframe_insert('rotation_euler', frame=f)
# lamps, tunnel lights
for o in OB:
    if o.name.startswith('LampLight'):
        drive(o.data, 'energy', '900*night')
for m in bpy.data.materials:
    if m.name.startswith('Sodium'):
        drive(m.node_tree.nodes['E'].inputs['Strength'], 'default_value', '25*night')

# ================================================================== construction stages (EXT)
CWN, CWS = OB['Carriageway_North'], OB['Carriageway_South']
ROAD_DETAIL = [o for o in C_ROAD.objects if o not in (CWN, CWS)]
# road objects hidden in the survey stage (S2-S3), rising through S4
for o in (CWN, CWS):
    key_hide(o, 1, False); key_hide(o, 122, True); key_hide(o, 566, False)
    for f, s in ((1, 1.0), (565, 1.0), (566, 0.04), (600, 0.3), (640, 0.62), (690, 0.86), (720, 1.0), (FEND, 1.0)):
        o.scale = (1, 1, s); o.keyframe_insert('scale', frame=f)
    set_interp(o, 'BEZIER')
    for fc in iter_fcurves(o.animation_data.action):
        if fc.data_path == 'scale':
            for k in fc.keyframe_points:
                if int(k.co.x) in (1, 565): k.interpolation = 'CONSTANT'
for o in ROAD_DETAIL:
    key_hide(o, 1, False); key_hide(o, 122, True); key_hide(o, 745, False)
# asphalt laid by the paver: deck material reveals asphalt behind a moving x threshold (gravel base before)
M_ASPH = bpy.data.materials['Asphalt']; Na = M_ASPH.node_tree.nodes; La = M_ASPH.node_tree.links
Pa = Na['Principled BSDF']
gtc = Na.new('ShaderNodeTexCoord'); gsx = Na.new('ShaderNodeSeparateXYZ'); La.new(gtc.outputs['Object'], gsx.inputs[0])
reveal = Na.new('ShaderNodeValue'); reveal.name = 'Reveal'
for f, v in ((1, 200.0), (566, -200.0), (690, -200.0), (745, 200.0)):
    reveal.outputs[0].default_value = v; reveal.outputs[0].keyframe_insert('default_value', frame=f)
cmp_ = Na.new('ShaderNodeMath'); cmp_.operation = 'LESS_THAN'; La.new(gsx.outputs['X'], cmp_.inputs[0]); La.new(reveal.outputs[0], cmp_.inputs[1])
M_DIRT = bpy.data.materials['Dirt']
dimg = [n for n in M_DIRT.node_tree.nodes if n.type == 'TEX_IMAGE'][0].image
gimg = Na.new('ShaderNodeTexImage'); gimg.image = dimg
gmap = Na.new('ShaderNodeMapping'); gmap.inputs['Scale'].default_value = (0.25, 0.25, 0.25); La.new(gtc.outputs['UV'], gmap.inputs['Vector']); La.new(gmap.outputs[0], gimg.inputs['Vector'])
mixa = Na.new('ShaderNodeMix'); mixa.data_type = 'RGBA'
src = Pa.inputs['Base Color'].links[0].from_socket
La.new(cmp_.outputs[0], mixa.inputs['Factor']); La.new(gimg.outputs['Color'], mixa.inputs[6]); La.new(src, mixa.inputs[7]); La.new(mixa.outputs[2], Pa.inputs['Base Color'])
# survey stage dressing: wooden stakes with red tape along the future road line
M_STAKE = pbr('StakeWood', f'{PH}/wood_floor_worn', scale=3.0)
M_TAPE = mat_basic('SurveyTape', '#E23B2E', 0.4)
STAKES = []
for i in range(14):
    for side in (1, -1):
        x = -26 + i * 4.0; y = side * (7.2 + 10.3 * math.exp(-(x / 48.0) ** 2))
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=(0.05, 0.05, 0.9), verts=bm.verts)
        me = bpy.data.meshes.new('Stake'); bm.to_mesh(me); bm.free(); me.materials.append(M_STAKE); me.materials.append(M_TAPE)
        for p in me.polygons:
            if p.center.z > 0.33: p.material_index = 1
        s = OB.new('Stake', me); C_BUILD.objects.link(s); s.location = (x, y, 0.4); s.rotation_euler = (rnd.uniform(-0.06, 0.06), rnd.uniform(-0.06, 0.06), rnd.uniform(0, 3))
        show_ranges(s, [(122, 600)]); STAKES.append(s)
# machines: only in the construction stage
LOADER, EXCAV, ROLLER = OB['Loader'], OB['Excavator'], OB['Roller']
for o in (LOADER, EXCAV, ROLLER):
    show_ranges(o, [(521, 788)])
# the loader (blade) pushes dirt over the torn cheque, stops at the fence; then retreats behind the rising embankment
for f, x, y, rz in ((521, -1.0, -9.6, 180), (554, -1.0, -6.9, 180), (575, -1.0, -6.9, 180), (610, -3.0, -9.0, 200), (788, -3.0, -9.0, 200)):
    LOADER.location = (x, y, LOADER.location.z); LOADER.rotation_euler = (0, 0, math.radians(rz))
    LOADER.keyframe_insert('location', frame=f); LOADER.keyframe_insert('rotation_euler', frame=f)
for f, x, y, rz in ((521, 9.0, -8.5, 230), (630, 9.0, -8.5, 250), (680, 9.0, -8.5, 215), (788, 9.0, -8.5, 230)):
    EXCAV.location = (x, y, EXCAV.location.z); EXCAV.rotation_euler = (0, 0, math.radians(rz))
    EXCAV.keyframe_insert('location', frame=f); EXCAV.keyframe_insert('rotation_euler', frame=f)
for f, x in ((521, -40.0), (690, -40.0), (745, 25.0), (788, 34.0)):   # roller follows the asphalt front on the south deck
    ROLLER.location = (x, -17.5 + 0.0, 6.0 + 0.02); ROLLER.keyframe_insert('location', frame=f)
ROLLER.rotation_euler = (0, 0, math.radians(90))
# dirt pile in front of the loader blade
M_MUD = bpy.data.materials.get('MudTracks') or pbr('MudTracks', f'{PH}/muddy_tracks', scale=0.5)
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
for v in bm.verts:
    v.co.z = max(0.0, v.co.z) * 0.45; v.co *= 1 + 0.12 * math.sin(v.co.x * 9) * math.cos(v.co.y * 7)
me = bpy.data.meshes.new('DirtPile'); bm.to_mesh(me); bm.free(); me.materials.append(M_MUD)
for p in me.polygons: p.use_smooth = True
PILE = OB.new('DirtPile', me); C_BUILD.objects.link(PILE); PILE.scale = (1.6, 0.9, 1.0)
PILE.parent = LOADER; PILE.location = (0, -4.6, 0.0) ; show_ranges(PILE, [(521, 600)])

# ================================================================== traffic
def lens_pts(side, n=300, L=150.0):
    pts = []
    for i in range(n + 1):
        x = -L + 2 * L * i / n; b = math.exp(-(x / 48.0) ** 2); pts.append(Vector((x, side * (7.2 + 10.3 * b), 0)))
    return pts[::-1] if side == 1 else pts
def offset(pts, lat, z):
    out = []
    for i, p in enumerate(pts):
        a = pts[max(0, i - 1)]; b = pts[min(len(pts) - 1, i + 1)]
        t = (b - a); t.z = 0; t.normalize(); out.append(p + Vector((-t.y, t.x, 0)) * lat + Vector((0, 0, z)))
    return out
def arclen(pts):
    s = [0.0]
    for i in range(1, len(pts)): s.append(s[-1] + (pts[i] - pts[i - 1]).length)
    return s
def at(pts, S, d):
    d = max(0.0, min(S[-1] - 0.01, d))
    i = max(0, min(len(S) - 2, next((k for k in range(len(S) - 1) if S[k + 1] >= d), len(S) - 2)))
    t = (d - S[i]) / max(1e-6, S[i + 1] - S[i]); p = pts[i].lerp(pts[i + 1], t)
    tang = (pts[i + 1] - pts[i]).normalized(); return p, math.atan2(tang.y, tang.x)
LANES = []
for side in (1, -1):
    c = lens_pts(side)
    for lat in (3.9, 0.0, -3.9):
        lp = offset(c, lat, 6.02); LANES.append((lp, arclen(lp)))

# car library: bake each model into one mesh, forward = +X, origin bottom centre
def bake_car(root_name, fwd, name, split=None):
    r = OB[root_name]; ms = [o for o in r.children_recursive if o.type == 'MESH']
    vl.update()
    bm = bmesh.new(); mats = []
    for o in ms:
        me = o.data.copy(); me.transform(o.matrix_world)
        if split is not None:
            cx = sum((o.matrix_world @ Vector(c)).x for c in o.bound_box) / 8
            if (cx < 0) != (split < 0): continue
        remap = {}
        for i, m in enumerate(me.materials):
            if m not in mats: mats.append(m)
            remap[i] = mats.index(m)
        for p in me.polygons: p.material_index = remap.get(p.material_index, 0)
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    rot = {'+X': 0, '-X': 180, '+Y': -90, '-Y': 90}[fwd]
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(rot), 3, 'Z'))
    xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]; zs = [v.co.z for v in bm.verts]
    c = Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(zs)))
    bmesh.ops.translate(bm, verts=bm.verts, vec=-c)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    o = OB.new(name, me); C_LIB.objects.link(o)
    return o, (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))
CARS = {}
CARS['BMW'] = bake_car('CarBMWImport', '-X', 'Lib_BMW')
CARS['VAZ'] = bake_car('CarVAZImport', '-Y', 'Lib_VAZ')
CARS['WAGON'] = bake_car('CarWagonImport', '+Y', 'Lib_Wagon')
CARS['LORRY'] = bake_car('LorryImport', '-X', 'Lib_Lorry')
for nm in list(CARS): print('CARLIB', nm, [round(v, 2) for v in CARS[nm][1]])
_rm = set()
for r in [o for o in C_LIB.objects if o.type == 'EMPTY']:
    _rm |= set(r.children_recursive) | {r}
for o in _rm: bpy.data.objects.remove(o, do_unlink=True)
# glass: no refraction blackness, slight tint
for m in bpy.data.materials:
    nl = m.name.lower()
    p = m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None
    if p and (any(k in nl for k in ('glass', 'window', 'windshield', 'lens')) or (p.inputs['Alpha'].default_value < 0.99 and not p.inputs['Alpha'].links)):
        p.inputs['Transmission Weight'].default_value = 0.0; p.inputs['Alpha'].default_value = 0.10; p.inputs['Roughness'].default_value = 0.03
# head/tail light material driven by night
M_HEAD = emit_mat('HeadLight', '#FFF4DA', 0.0); drive(M_HEAD.node_tree.nodes['E'].inputs['Strength'], 'default_value', '2+38*night')
M_TAIL = emit_mat('TailLight', '#FF2A1C', 0.0); drive(M_TAIL.node_tree.nodes['E'].inputs['Strength'], 'default_value', '1+22*night')
def lamp_mesh(name, mat, r=0.09):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=r)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat); return me
ME_HEAD = lamp_mesh('HeadLamp', M_HEAD); ME_TAIL = lamp_mesh('TailLamp', M_TAIL)
PAINTS = ['#B8BCC0', '#20252B', '#8C1C1C', '#2E4E7A', '#D8D6CE', '#5A6B4A', '#C6A13A']
def car_instance(kind, name):
    src, dims = CARS[kind]
    o = OB.new(name, src.data); C_TRAF.objects.link(o)
    Lx, Ly, Lz = dims
    if kind == 'LORRY': return o          # this model's bounds include mirrors/steps: no generic lamp spheres
    for sx, me, z in ((Lx / 2 - 0.05, ME_HEAD, Lz * 0.42), (-Lx / 2 + 0.05, ME_TAIL, Lz * 0.48)):
        for sy in (Ly * 0.33, -Ly * 0.33):
            l = OB.new(name + '_L', me); C_TRAF.objects.link(l); l.parent = o; l.location = (sx, sy, z)
    return o
TRAFFIC_WINDOWS = [(1, 121), (1381, 1646), (2163, FEND)]
def traffic_old(n_cars, seed):
    r2 = random.Random(seed); cars = []
    kinds = ['BMW', 'VAZ', 'WAGON', 'BMW', 'VAZ', 'WAGON', 'VAZ']
    for i in range(n_cars):
        lane = r2.randrange(len(LANES)); pts, S = LANES[lane]
        v = r2.uniform(19.0, 27.0)               # m/s (70-95 km/h)
        d0 = r2.uniform(0, S[-1])
        kind = 'LORRY' if i % 9 == 4 else kinds[i % len(kinds)]
        o = car_instance(kind, f'Car{i:02d}')
        # first appearance in S8 (traffic started): cars enter one after another
        f_enter = 1381 + 4 + i * 2 if i < 40 else 1381
        for (a, b) in TRAFFIC_WINDOWS:
            for f in range(a, b + 1, 2):
                d = (d0 + v * (f - 1) / 60.0) % S[-1]
                p, yaw = at(pts, S, d)
                o.location = p; o.rotation_euler = (0, 0, yaw)
                o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
        set_interp(o, 'LINEAR')
        # no wrap-around streak: hide frames where the car jumps from the lane end to its start
        rng = []
        for (a, b) in TRAFFIC_WINDOWS:
            a2 = max(a, f_enter) if a == 1381 else a
            rng.append((a2, b))
        show_ranges(o, rng)
        for ch in o.children: show_ranges(ch, rng)
        cars.append(o)
    return cars
def traffic(n_cars, seed):
    r2 = random.Random(seed); cars = []
    kinds = ['BMW', 'VAZ', 'WAGON', 'BMW', 'VAZ', 'WAGON', 'VAZ']
    per_lane = n_cars // len(LANES)
    i = 0
    for lane in range(len(LANES)):
        pts, S = LANES[lane]
        for k in range(per_lane):
            v = r2.uniform(20.0, 26.0); kind = 'LORRY' if (i % 9 == 4) else kinds[i % len(kinds)]
            o = car_instance(kind, f'Car{i:02d}'); i += 1
            sp = 300.0 / per_lane
            rng = []
            for (a, b) in TRAFFIC_WINDOWS:
                if a == 1381:      # traffic starts: cars flood in from the far end of the lens
                    s0 = 132 - k * 17 + r2.uniform(-4, 4); fa = 1385
                else:
                    s0 = (k * sp + r2.uniform(0, sp * 0.6)) % (300 - v * (b - a) / 60.0 - 5); fa = a
                vis0 = None
                for f in range(a, b + 1, 2):
                    d = s0 + v * (f - fa) / 60.0
                    if d < 0: continue
                    if vis0 is None: vis0 = f
                    p, yaw = at(pts, S, d)
                    o.location = p; o.rotation_euler = (0, 0, yaw)
                    o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
                if vis0 is not None: rng.append((vis0, b))
            set_interp(o, 'LINEAR')
            show_ranges(o, rng)
            for ch in o.children: show_ranges(ch, rng)
            cars.append(o)
    return cars
TRAF = traffic(42, 9)
# the barrier arm on the south deck entry (S8): first car waits behind it
print('TRAFFIC', len(TRAF))

# ================================================================== light streaks (hook + night): emissive ribbons with moving dashes
def streak(name, pts, z, col, speed, width=0.22):
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); S = arclen(pts)
    Lp = offset(pts, -width / 2, z); Rp = offset(pts, width / 2, z)
    for i in range(len(pts) - 1):
        vs = [bm.verts.new(v) for v in (Lp[i], Lp[i + 1], Rp[i + 1], Rp[i])]
        f = bm.faces.new(vs)
        for lp_, (s_, t_) in zip(f.loops, ((S[i], 0), (S[i + 1], 0), (S[i + 1], 1), (S[i], 1))): lp_[uv].uv = (s_, t_)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    m = bpy.data.materials.new(name + '_M'); m.use_nodes = True; Nn = m.node_tree.nodes; Ln = m.node_tree.links
    for n in list(Nn):
        if n.type == 'BSDF_PRINCIPLED': Nn.remove(n)
    tcn = Nn.new('ShaderNodeTexCoord'); mpn = Nn.new('ShaderNodeMapping'); Ln.new(tcn.outputs['UV'], mpn.inputs['Vector'])
    wv = Nn.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.wave_profile = 'SAW'
    wv.inputs['Scale'].default_value = 0.02; Ln.new(mpn.outputs[0], wv.inputs['Vector'])
    for f in (1, FEND):
        mpn.inputs['Location'].default_value = (-speed * (f - 1) / 60.0, 0, 0); mpn.inputs['Location'].keyframe_insert('default_value', frame=f)
    set_interp(m.node_tree, 'LINEAR')
    pw = Nn.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 3.0; Ln.new(wv.outputs['Fac'], pw.inputs[0])
    em = Nn.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb(col), 1)
    st = Nn.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; Ln.new(pw.outputs[0], st.inputs[0]); st.name = 'Str'
    drive(st.inputs[1], 'default_value', '30*night')
    Ln.new(st.outputs[0], em.inputs['Strength'])
    tr = Nn.new('ShaderNodeBsdfTransparent'); mx = Nn.new('ShaderNodeMixShader'); Ln.new(pw.outputs[0], mx.inputs[0])
    Ln.new(tr.outputs[0], mx.inputs[1]); Ln.new(em.outputs[0], mx.inputs[2]); Ln.new(mx.outputs[0], Nn['Material Output'].inputs[0])
    me.materials.append(m); o = OB.new(name, me); C_FX.objects.link(o); return o
STREAKS = []
for k, (pts, S) in enumerate(LANES):
    north = k < 3
    for lat, colh in ((0.7, '#FFF1D0'), (-0.7, '#FFF1D0')) if north else ((0.7, '#FF3A22'), (-0.7, '#FF3A22')):
        s_ = streak(f'Streak{k}_{lat}', offset(pts, lat, 0.55), 0.0, colh, rnd.uniform(24, 30))
        show_ranges(s_, [(1, 121), (1600, 1646), (2163, 2163)][:2]); STREAKS.append(s_)

exec(open(os.path.join(HERE, 'props_fx.py')).read())
