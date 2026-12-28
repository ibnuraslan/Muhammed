"""ESC-005 stage 2: the film.  blender -b set.blend --python film.py -- MAIN_RIG.blend RIG_DIR ASSETS_DIR OUT.blend
World (day HDRI <-> bright gradient sky for the globe), lights, MAIN + 5 rigged passengers (cast_nl), devices (counter tower,
pictogram stands, globe ribbon, orbit tokens, badges, 100 gates, 24 H ring, tail board), then acting.py and camera.py.
Timing: TIMING.md (script at 2.7 w/s; retime to the VO when it lands)."""
import bpy, sys, os, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hlib import *
import char as CH
import main_char as MC

A = sys.argv[sys.argv.index('--') + 1:]
MAIN_RIG, RIGDIR, AS, OUT = [os.path.abspath(a) for a in A[:4]]
PH = os.path.join(AS, 'ph'); GLB = os.path.join(AS, 'glb'); PIC = os.path.join(AS, 'picto')
FEND = 4270
sc = bpy.context.scene; vl = bpy.context.view_layer; OB = bpy.data.objects
sc.frame_start, sc.frame_end = 1, FEND; sc.render.fps = 60
rnd = random.Random(55)
C_CH = coll('CHAR'); C_FX = coll('FX'); C_DEV = bpy.data.collections['DEVICES']
GLOBE_C = Vector(sc['GLOBE_C']); GLOBE_R = sc['GLOBE_R']; TAIL_Y = sc['TAIL_Y']; CX = sc['CONC_X']
TOWER = Vector(sc['TOWER']); BTN = Vector(sc['BTN']); BTN2 = Vector(sc['BTN2'])
V_ = Vector
FONT = bpy.data.fonts.load(os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf'))

# ================================================================== scene states: 'globe' (0 hall/outside, 1 globe stage)
GLOBE_RANGES = [(949, 1069), (3165, 3948)]          # B08 ; B24-B28  (refined to the camera jumps in camera.py)
sc['globe'] = 0.0
def key_globe(ranges):
    sc['globe'] = 0.0; sc.keyframe_insert('["globe"]', frame=1)
    for a, b in ranges:
        sc['globe'] = 0.0; sc.keyframe_insert('["globe"]', frame=a - 1)
        sc['globe'] = 1.0; sc.keyframe_insert('["globe"]', frame=a)
        sc['globe'] = 1.0; sc.keyframe_insert('["globe"]', frame=b)
        sc['globe'] = 0.0; sc.keyframe_insert('["globe"]', frame=b + 1)
    for fc in iter_fcurves(sc.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

def drive(idb, path, expr, index=-1):
    fc = idb.driver_add(path, index) if index >= 0 else idb.driver_add(path)
    d = fc.driver; d.type = 'SCRIPTED'
    v = d.variables.new(); v.name = 'globe'; v.targets[0].id_type = 'SCENE'; v.targets[0].id = sc; v.targets[0].data_path = '["globe"]'
    d.expression = expr; return fc

# world: HDRI sky (hall + outside) <-> cyan-to-white gradient (globe stage), mixed by 'globe'
w = bpy.data.worlds.new('World'); sc.world = w; w.use_nodes = True
N = w.node_tree.nodes; L = w.node_tree.links; bg = N['Background']
tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['Generated'], mp.inputs['Vector'])
mp.inputs['Rotation'].default_value = (0, 0, math.radians(150))
env = N.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(f'{PH}/hdri/kloofendal_48d_partly_cloudy_puresky_2k.hdr'); L.new(mp.outputs[0], env.inputs[0])
sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sep.inputs[0])
mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.6; mr.inputs['From Max'].default_value = 0.9
L.new(sep.outputs['Z'], mr.inputs['Value'])
ramp = N.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (*srgb('#E8F7FF'), 1); ramp.color_ramp.elements[1].color = (*srgb('#2FB4F0'), 1)
L.new(mr.outputs['Result'], ramp.inputs['Fac'])
gsc = N.new('ShaderNodeMix'); gsc.data_type = 'RGBA'; gsc.blend_type = 'MULTIPLY'; gsc.inputs['Factor'].default_value = 1.0
L.new(ramp.outputs['Color'], gsc.inputs[6]); gsc.inputs[7].default_value = (1.6, 1.6, 1.6, 1)
mixw = N.new('ShaderNodeMix'); mixw.data_type = 'RGBA'; mixw.name = 'SkyMix'
L.new(env.outputs[0], mixw.inputs[6]); L.new(gsc.outputs[2], mixw.inputs[7]); L.new(mixw.outputs[2], bg.inputs['Color'])
drive(mixw.inputs['Factor'], 'default_value', 'globe')
bg.inputs['Strength'].default_value = 1.0
# lights: sun + hall area lights (ceiling) + a soft globe key (on only for the globe stage)
sun = OB.new('Sun', bpy.data.lights.new('Sun', 'SUN')); C_FX.objects.link(sun)
sun.rotation_euler = (math.radians(42), 0, math.radians(-62)); sun.data.energy = 4.2; sun.data.angle = math.radians(4)
sun.data.color = srgb('#FFF4E6')
for i, (x, y) in enumerate([(-9, -5), (0, -5), (9, -5), (-9, 4), (0, 4), (9, 4), (-9, 13), (0, 13), (9, 13), (-9, 21), (0, 21)]):
    l = OB.new('HallArea', bpy.data.lights.new(f'HallArea{i}', 'AREA')); C_FX.objects.link(l)
    l.location = (x, y, 11.6); l.data.energy = 1800; l.data.size = 5.5; l.data.color = srgb('#F4FBFF')
    drive(l.data, 'energy', '1800*(1-globe)')
for i, (x, y) in enumerate([(CX - 8, 6), (CX + 6, 6), (CX - 8, -6), (CX + 6, -6), (CX - 8, -18), (CX + 6, -18), (CX - 1, -32), (CX - 1, -50), (CX - 1, -75)]):
    l = OB.new('ConcArea', bpy.data.lights.new(f'ConcArea{i}', 'AREA')); C_FX.objects.link(l)
    l.location = (x, y, 8.7); l.data.energy = 2600; l.data.size = 6.0
gk = OB.new('GlobeKey', bpy.data.lights.new('GlobeKey', 'AREA')); C_FX.objects.link(gk)
gk.location = GLOBE_C + Vector((10, 14, 12)); gk.data.size = 12; gk.data.energy = 9000
d_ = (GLOBE_C - gk.location); gk.rotation_euler = d_.to_track_quat('-Z', 'Y').to_euler()
drive(gk.data, 'energy', '9000*globe')
# MAIN fill (soft frontal key that follows the camera side is added in camera.py as a camera child)

# ================================================================== MAIN
ROOT, RIG, BODY = MC.append_main(MAIN_RIG, C_CH)
IKT = CH.add_ik(RIG, C_CH)
LG = MC.LegIK(RIG, ROOT, C_CH)

# ================================================================== five rigged passengers (cast_nl)
def append_cast(ch, shirt_hex, tag):
    with bpy.data.libraries.load(os.path.join(RIGDIR, ch + '_rig.blend'), link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == ch]
    c = dst.collections[0]; c.name = f'W_{tag}'; C_CH.children.link(c)
    rig = next(o for o in c.objects if o.type == 'ARMATURE')
    for pb in rig.pose.bones:
        for cn in pb.constraints:
            if cn.type == 'IK' or cn.name == 'HandRot': cn.influence = 0.0
    if shirt_hex:
        sh = next(o for o in c.objects if o.name.startswith(ch + '_Shirt'))
        m = sh.material_slots[0].material.copy(); sh.material_slots[0].material = m
        for n in m.node_tree.nodes:
            if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap'):
                n.inputs['Use Original'].default_value = 0.0; n.inputs['Shirt Colour'].default_value = (*srgb(shirt_hex), 1)
    root = OB.new(f'W_ROOT_{tag}', None); c.objects.link(root); root.empty_display_size = 0.3
    rig.parent = root
    lg = MC.LegIK(rig, root, c)
    body = next(o for o in c.objects if o.name.startswith(ch + '_Body'))
    return dict(c=c, rig=rig, root=root, lg=lg, body=body, meshes=[o for o in c.objects if o.type == 'MESH'], tag=tag)
WALK = [append_cast('Woman', '#2FA36B', 'G'),      # the green-shirt passenger = the tail passenger (B22, B29-B30)
        append_cast('Second', None, 'S'),
        append_cast('Older', None, 'O'),
        append_cast('Woman', '#2E6FD8', 'B'),
        append_cast('Second', '#C8323A', 'R')]

def walker_hide(wk, ranges):
    """visible only inside ranges (keys hide_render + hide_viewport on every mesh)."""
    for o in wk['meshes']: show_ranges(o, ranges, FEND)

# ================================================================== devices
M_TXT = emit_mat('CounterText', '#FFFFFF', 4.0)
M_TXT_Y = emit_mat('CounterTextYellow', '#FFD21F', 5.0)
M_TXT_DARK = mat_basic('BadgeTextDark', '#0E3B4A', 0.4)
def text_obj(name, body, size, mat, c=C_DEV, extrude=0.008):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.font = FONT; cu.size = size
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = extrude; cu.materials.append(mat)
    o = OB.new(name, cu); c.objects.link(o); return o

def states(name, seq, size, mat, place, both_sides=False):
    """seq: [(f_from, text)] ; each text visible from its frame to the next. place(o, side) sets the transform."""
    objs = []
    seq = sorted(seq)
    for i, (f0, t) in enumerate(seq):
        f1 = seq[i + 1][0] - 1 if i + 1 < len(seq) else FEND
        for side in ((0, 1) if both_sides else (0,)):
            o = text_obj(f'{name}_{i}_{side}', t, size, mat); place(o, side)
            show_ranges(o, [(f0, f1)], FEND); objs.append(o)
    return objs

def spin(f0, f1, final, step=3, digits=None, seed=1):
    """flap-counter spin: random digit strings every `step` frames from f0, landing on `final` at f1."""
    r = random.Random(seed); out = []
    for f in range(f0, f1, step):
        s = ''.join(r.choice('0123456789') if ch.isdigit() else ch for ch in (digits or final))
        out.append((f, s))
    out.append((f1, final)); return out

# counter tower panel (faces +-X at TOWER, panel centre z 4.1). Lines: big value (y offset 0) + small label below
def tower_place(dz, size_scale=1.0):
    def pl(o, side):
        sx = 1 if side == 0 else -1
        o.location = TOWER + Vector((sx * 0.165, 0, 4.1 + dz))
        o.rotation_euler = (math.radians(90), 0, math.radians(90 if side == 0 else -90))
    return pl
TOWER_SEQ = ([(1, '0')] + spin(118, 132, '1 YEAR', 3, '0 0000', 3) +
             spin(400, 452, '5,000,000,000+', 3, '0,000,000,000+', 4) +
             [(1000, '5,000,000,000+')] +
             spin(1452, 1640, '160+ YEARS', 4, '000+ YEARS', 5) +
             [(1700, '160+ YEARS')] + [(4206, '0')])
states('Tower', TOWER_SEQ, 0.34, M_TXT_Y, tower_place(0.12), both_sides=True)
states('TowerLbl', [(1, 'PASSENGERS'), (118, 'ONE YEAR OF FLIGHTS'), (452, 'PASSENGERS'), (1452, 'ONE GATE'), (4206, 'PASSENGERS')],
       0.13, M_TXT, tower_place(-0.32), both_sides=True)

# pictogram stands (B14-B18): six stands along the aisle (y = 3.85), rising from the floor
STANDS = []
STAND_X = [-2.7, -4.0, -5.3, -6.6, -7.9, -9.2]
STAND_UP = [1800, 1930, 2060, 2110, 2160, 2200]
M_POLE = mat_basic('StandSteel', '#C9D1D8', 0.25, metal=1.0)
for g in range(6):
    img = bpy.data.images.load(f'{PIC}/gen{g + 1}.png')
    m = bpy.data.materials.new(f'Picto{g + 1}'); m.use_nodes = True; Np = m.node_tree.nodes; Lp = m.node_tree.links
    ti = Np.new('ShaderNodeTexImage'); ti.image = img; pb_ = Np['Principled BSDF']
    Lp.new(ti.outputs['Color'], pb_.inputs['Base Color']); Lp.new(ti.outputs['Color'], pb_.inputs['Emission Color'])
    pb_.inputs['Emission Strength'].default_value = 0.6; pb_.inputs['Roughness'].default_value = 0.4
    grp = OB.new(f'Stand{g + 1}', None); C_DEV.objects.link(grp)
    bpy.ops.mesh.primitive_plane_add(size=1); pl = bpy.context.object; pl.name = f'StandPanel{g + 1}'
    pl.scale = (0.75, 1.0, 1); bpy.ops.object.transform_apply(scale=True); pl.data.materials.append(m); link_to(pl, C_DEV)
    pl.rotation_euler = (math.radians(90), 0, 0); pl.location = (0, -0.03, 1.95); pl.parent = grp
    bpy.ops.mesh.primitive_cube_add(size=1); fr = bpy.context.object; fr.name = f'StandFrame{g + 1}'
    fr.scale = (0.84, 0.05, 1.09); bpy.ops.object.transform_apply(scale=True); fr.data.materials.append(M_POLE); link_to(fr, C_DEV)
    fr.location = (0, 0.0, 1.95); fr.parent = grp; bevel_all(fr, 0.015, 2)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.035, depth=1.4, location=(0, 0.02, 0.7)); po = bpy.context.object
    po.data.materials.append(M_POLE); link_to(po, C_DEV); po.parent = grp; bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.22, depth=0.04, location=(0, 0.02, 0.02)); ba = bpy.context.object
    ba.data.materials.append(M_POLE); link_to(ba, C_DEV); ba.parent = grp; bpy.ops.object.shade_smooth()
    x = STAND_X[g]; f_up = STAND_UP[g]
    grp.location = (x, 3.85, -2.7); grp.keyframe_insert('location', frame=1); grp.keyframe_insert('location', frame=f_up - 1)
    grp.location = (x, 3.85, 0.06); grp.keyframe_insert('location', frame=f_up + 14)
    grp.location = (x, 3.85, 0.0); grp.keyframe_insert('location', frame=f_up + 20)
    # hidden below the floor except B14-B18 (and never seen through the floor: hide when down)
    for o in [grp] + list(grp.children): show_ranges(o, [(f_up - 1, 2440)], FEND)
    STANDS.append(grp)
    slot = OB.new(f'StandSlot{g + 1}', bpy.data.meshes.new(f'StandSlot{g + 1}')); C_DEV.objects.link(slot)
    import bmesh as _bm
    bm_ = _bm.new(); _bm.ops.create_cube(bm_, size=1.0); bm_.to_mesh(slot.data); bm_.free()
    slot.scale = (0.95, 0.16, 0.004); slot.location = (x, 3.85, 0.002); slot.data.materials.append(mat_basic('SlotDark', '#2C3440', 0.4))

# globe ribbon (B08 onward): a helix of queue round the globe, growing
def helix(name, turns, r, lat_max, hexc, depth, f0, f1, ranges):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); n = int(turns * 64)
    sp.points.add(n - 1)
    for i in range(n):
        t = i / (n - 1); lon = 2 * math.pi * turns * t; lat = math.asin((1 - 2 * t) * math.sin(math.radians(lat_max)))
        p = Vector((math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat))) * r
        sp.points[i].co = (*p, 1)
    cu.bevel_depth = depth; cu.bevel_resolution = 2
    o = OB.new(name, cu); bpy.data.collections['GLOBE'].objects.link(o); o.location = GLOBE_C
    cu.materials.append(emit_mat(name + 'Mat', hexc, 6.0))
    cu.bevel_factor_end = 0.0; cu.keyframe_insert('bevel_factor_end', frame=f0)
    cu.bevel_factor_end = 1.0; cu.keyframe_insert('bevel_factor_end', frame=f1)
    show_ranges(o, ranges, FEND); return o
RIBBON = helix('QueueRibbon', 9, GLOBE_R * 1.035, 78, '#FF8A1F', 0.05, 955, 1062, [(940, 1075), (3150, 3960)])

# orbit tokens (B25 bike, B26 boat, B27 plane), with trails
def token(glb, name, size, axis='max'):
    r, ms = import_glb(f'{GLB}/{glb}.glb', bpy.data.collections['GLOBE'], name, target_size=size, axis=axis, ground=False)
    return r
BIKE = token('bicycle', 'TokBike', 1.2); BOAT = token('sailboat', 'TokBoat', 1.3); PLANE = token('airliner', 'TokPlane', 2.6)
def orbit(o, f0, f1, r, tilt_deg, laps, lon0=0.0, face_rot=0.0, hdg_fix=(0, 0, 0)):
    """keys an object on an inclined circle round the globe, heading along the orbit, belly to the globe."""
    tilt = math.radians(tilt_deg)
    Rt = Matrix.Rotation(tilt, 3, 'X')
    for f in range(f0, f1 + 1, 2):
        t = (f - f0) / (f1 - f0); a = lon0 + 2 * math.pi * laps * t
        p = Rt @ Vector((math.cos(a), math.sin(a), 0)) * r
        fwd = Rt @ Vector((-math.sin(a), math.cos(a), 0)); up = p.normalized()
        X = fwd; Z = up; Y = Z.cross(X)
        M = Matrix((X, Y, Z)).transposed().to_4x4() @ Euler(hdg_fix).to_matrix().to_4x4()
        o.matrix_world = Matrix.Translation(GLOBE_C + p) @ M
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    set_interp(o, 'LINEAR')
orbit(BIKE, 3313, 3960, GLOBE_R + 0.55, 35, 3.2, 0.3, hdg_fix=(0, 0, 0))
orbit(BOAT, 3457, 3960, GLOBE_R + 0.45, -20, 2.6, 2.0, hdg_fix=(0, 0, math.radians(90)))
orbit(PLANE, 3613, 3870, GLOBE_R + 1.4, 60, 3.0, 4.0, hdg_fix=(0, 0, math.radians(90)))
for o, rng in ((BIKE, [(3313, 3960)]), (BOAT, [(3457, 3960)]), (PLANE, [(3613, 3870)])):
    for ob in [o] + list(o.children_recursive): show_ranges(ob, rng, FEND)
def ring_trail(name, r, tilt_deg, hexc, f0, f1, n_rings=1, spread=0.0):
    out = []
    for k in range(n_rings):
        cu = bpy.data.curves.new(f'{name}{k}', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); n = 160
        sp.points.add(n - 1); tilt = math.radians(tilt_deg + (k - (n_rings - 1) / 2) * spread)
        Rt = Matrix.Rotation(tilt, 3, 'X') @ Matrix.Rotation(math.radians(k * 11), 3, 'Z')
        for i in range(n):
            a = 2 * math.pi * i / (n - 1); p = Rt @ Vector((math.cos(a), math.sin(a), 0)) * (r + 0.02 * k)
            sp.points[i].co = (*p, 1)
        cu.bevel_depth = 0.018; o = OB.new(f'{name}{k}', cu); bpy.data.collections['GLOBE'].objects.link(o); o.location = GLOBE_C
        cu.materials.append(emit_mat(f'{name}Mat{k}', hexc, 5.0))
        fa = f0 + round((f1 - f0) * k / max(1, n_rings)); fb = fa + round((f1 - f0) / max(1, n_rings))
        cu.bevel_factor_end = 0.0; cu.keyframe_insert('bevel_factor_end', frame=fa)
        cu.bevel_factor_end = 1.0; cu.keyframe_insert('bevel_factor_end', frame=fb)
        show_ranges(o, [(fa, 3960)], FEND); out.append(o)
    return out
ring_trail('TrailBike', GLOBE_R + 0.5, 35, '#22D3EE', 3313, 3450, 3, 5)
ring_trail('TrailBoat', GLOBE_R + 0.42, -20, '#FFFFFF', 3457, 3600, 5, 5)
ring_trail('TrailPlane', GLOBE_R + 1.35, 60, '#FFD21F', 3613, 3780, 12, 9)
# footprint loop (B24): a dotted white trail around the globe's equator band, grows as MAIN walks
ring_trail('TrailWalk', GLOBE_R + 0.02, 90, '#FFFFFF', 3180, 3900, 1)

# badges near the globe (face the camera; set in camera.py with Track To)
BADGES = []
for txt, f0, off in (('2,500,000 KM', 960, (0, 0, GLOBE_R + 2.4)), ('1x', 3190, (-7.6, -2, 4.0)), ('SEVERAL', 3330, (8.2, 0, 3.4)),
                     ('10+', 3480, (-7.6, 2, -2.0)), ('100s', 3640, (7.8, 2, -2.6))):
    o = text_obj('Badge_' + txt, txt, 0.75 if txt != '2,500,000 KM' else 0.6, M_TXT_Y, bpy.data.collections['GLOBE'], 0.05)
    o.location = GLOBE_C + Vector(off)
    end = 1069 if txt == '2,500,000 KM' else 3948
    show_ranges(o, [(f0, end)], FEND); BADGES.append(o)
# odometer ticking on the 2,500,000 KM badge (B08): digit spin, lands at 1040, holds to 1069
OB.remove(OB['Badge_2,500,000 KM'])
BADGES = [b for b in BADGES if b.name in OB and not b.name.startswith('Badge_2,5')] if False else [b for b in BADGES[1:]]
seq = spin(950, 1040, '2,500,000 KM', 3, '0,000,000 KM', 9)
for i, (f0, t) in enumerate(seq):
    f1 = seq[i + 1][0] - 1 if i + 1 < len(seq) else 1069
    o = text_obj(f'Odo_{i}', t, 0.6, M_TXT_Y, bpy.data.collections['GLOBE'], 0.04); o.location = GLOBE_C + V_((0, 0, GLOBE_R + 2.4))
    show_ranges(o, [(f0, f1)], FEND); BADGES.append(o)

# tail board (B23): '~1.5 YEARS' flips in
def tail_place(dz):
    def pl(o, side):
        o.location = (-7.35, TAIL_Y - 1.0, 2.1 + dz); o.rotation_euler = (math.radians(90), 0, math.radians(90))
    return pl
states('TailVal', [(1, 'WAIT')] + spin(3010, 3030, '~1.5 YEARS', 3, '~0.0 YEARS', 11), 0.2, M_TXT_Y, tail_place(0.1))
states('TailLbl', [(1, 'TIME')] + [(3030, 'WAIT TIME')], 0.09, M_TXT, tail_place(-0.2))

# concourse: 100 gates (instances of GATE_LIB, rotated so passage runs along X), rising in sequence in B19
GATE_LIB = bpy.data.collections['GATE_LIB']
GATE_OBJS = []
for k, (gx, gy) in enumerate(sc['GATES']):
    o = OB.new(f'Gate{k:03d}', None); o.instance_type = 'COLLECTION'; o.instance_collection = GATE_LIB
    bpy.data.collections['CONCOURSE'].objects.link(o); o.rotation_euler = (0, 0, math.radians(90))
    f_rise = 2465 + int(105 * (k / 99.0) ** 0.6)
    o.location = (gx, gy, -2.7); o.keyframe_insert('location', frame=1); o.keyframe_insert('location', frame=f_rise)
    o.location = (gx, gy, 0.04); o.keyframe_insert('location', frame=f_rise + 12)
    o.location = (gx, gy, 0.0); o.keyframe_insert('location', frame=f_rise + 16)
    GATE_OBJS.append(o)
# '100 GATES' and the 24 H ring
gsign = states('GatesSign', [(1, ''), (2470, '100 GATES')], 0.55, M_TXT_Y,
               lambda o, s: (setattr(o, 'location', Vector((CX + 3.43, -0.6, 7.45))), setattr(o, 'rotation_euler', (math.radians(90), 0, math.radians(90)))))
states('RingLbl', [(1, '24 H')], 0.5, M_TXT_Y,
       lambda o, s: (setattr(o, 'location', Vector((CX + 3.6, -0.6, 5.6))), setattr(o, 'rotation_euler', (math.radians(90), 0, math.radians(90)))))
for o in OB:
    if o.name.startswith('RingSeg'):
        i = o['ring']; m = emit_mat(f'RingSegMat{i:02d}', '#FFD21F', 0.0); o.data.materials[0] = m
        e = m.node_tree.nodes['E']
        f_on = 2600 + round(i * 120 / 24)
        e.inputs['Strength'].default_value = 0.0; e.inputs['Strength'].keyframe_insert('default_value', frame=f_on - 1)
        e.inputs['Strength'].default_value = 7.0; e.inputs['Strength'].keyframe_insert('default_value', frame=f_on + 2)

# arch pass light (cyan idle -> green flash per passenger), flaps, button press dip
ARCH_PASS = bpy.data.materials['ArchLight'].node_tree.nodes['Pass'].inputs['Factor']
def arch_flash(f, hold=14):
    ARCH_PASS.default_value = 0.0; ARCH_PASS.keyframe_insert('default_value', frame=f - 1)
    ARCH_PASS.default_value = 1.0; ARCH_PASS.keyframe_insert('default_value', frame=f + 1)
    ARCH_PASS.default_value = 1.0; ARCH_PASS.keyframe_insert('default_value', frame=f + hold)
    ARCH_PASS.default_value = 0.0; ARCH_PASS.keyframe_insert('default_value', frame=f + hold + 3)
FL, FR = OB['FlapHingeL'], OB['FlapHingeR']
def flaps(f, open_):
    for h, sx in ((FL, -1), (FR, 1)):
        h.rotation_euler = (0, 0, 0 if open_ else math.radians(sx * 88)); h.keyframe_insert('rotation_euler', frame=f)
        h.rotation_euler = (0, 0, math.radians(sx * 88) if open_ else 0); h.keyframe_insert('rotation_euler', frame=f + 14)
GBTN = OB['GreenButton']; GBTN2 = OB['GreenButton2']
def press(btn, f):
    z = btn.location.z
    for ff, dz in ((f - 2, 0), (f + 2, -0.018), (f + 10, -0.018), (f + 14, 0)):
        btn.location.z = z + dz; btn.keyframe_insert('location', index=2, frame=ff)
    btn.location.z = z

# jet climbing past the window (hook) ; parked jet stays
JET = OB['JetClimb']
for f, p, pitch in ((1, (-95, -30, 9), 10), (216, (-80, 55, 40), 16), (400, (-70, 120, 80), 18)):
    JET.location = p; JET.rotation_euler = (math.radians(pitch), 0, math.radians(90 - 90))
    JET.keyframe_insert('location', frame=f); JET.keyframe_insert('rotation_euler', frame=f)
set_interp(JET, 'LINEAR')

exec(open(os.path.join(HERE, 'acting.py')).read())
exec(open(os.path.join(HERE, 'camera.py')).read())

# ================================================================== render settings (preview defaults; package.py sets the farm values)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 64; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.04
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6
sc.cycles.transparent_max_bounces = 12; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = -1.0
# NL-K compositor grade (from C27): S-curve with a black point, slight saturation, soft vignette (corners x0.85)
ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
Nc = ng.nodes; Lc = ng.links
rl = Nc.new('CompositorNodeRLayers')
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
out_ = Nc.new('NodeGroupOutput')
cv = Nc.new('CompositorNodeCurveRGB'); cv.name = 'Grade'; Lc.new(rl.outputs['Image'], cv.inputs['Image'])
cc = cv.mapping.curves[3]; cc.points[0].location = (0.04, 0.0); cc.points[1].location = (1.0, 1.0)
cc.points.new(0.25, 0.19); cc.points.new(0.72, 0.78); cv.mapping.update()
hs = Nc.new('CompositorNodeHueSat'); Lc.new(cv.outputs['Image'], hs.inputs['Image']); hs.inputs['Saturation'].default_value = 1.15
el = Nc.new('CompositorNodeEllipseMask'); el.inputs['Size'].default_value = (0.95, 0.85)
bl = Nc.new('CompositorNodeBlur'); Lc.new(el.outputs['Mask'], bl.inputs['Image']); bl.inputs['Size'].default_value = (220, 220)
vm = Nc.new('ShaderNodeMapRange'); Lc.new(bl.outputs['Image'], vm.inputs['Value']); vm.inputs['To Min'].default_value = 0.85; vm.inputs['To Max'].default_value = 1.0
vx = Nc.new('ShaderNodeMix'); vx.data_type = 'RGBA'; vx.blend_type = 'MULTIPLY'; vx.inputs['Factor'].default_value = 1.0
Lc.new(hs.outputs['Image'], vx.inputs[6]); Lc.new(vm.outputs['Result'], vx.inputs[7]); Lc.new(vx.outputs[2], out_.inputs[0])
sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = '//render/ESC005_'
# decorative emitters (LED strips, ceiling panels, sign/counter text, trails) are not light-sampled: the area lights light the set
for m in bpy.data.materials:
    if m.node_tree and any(nd.type == 'EMISSION' for nd in m.node_tree.nodes) and not any(nd.type == 'BSDF_PRINCIPLED' for nd in m.node_tree.nodes):
        m.cycles.emission_sampling = 'NONE'
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM OK', OUT)
