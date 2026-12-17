"""Assemble HighwayHouse v102: append the asset library, place the static set (house, trees, fence),
machines on the road fronts, traffic, crane + tunnel section lowering.
blender -b rt.blend --python 03_assemble.py -- ASSETS.blend OUT.blend"""
import bpy, sys, os, math, random, json
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from lib_anim import *
a = sys.argv[sys.argv.index('--') + 1:]; ASSETS, OUT = a[0], a[1]
sc = bpy.context.scene
CFG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'layout.json')))

# ---------------- append asset collections (kept in an excluded ASSET_SRC collection)
with bpy.data.libraries.load(ASSETS, link=False) as (src, dst):
    dst.collections = [c for c in src.collections]
    dst.materials = [m for m in src.materials if m.startswith('MAT_')]
SRC = coll('ASSET_SRC')
for c in bpy.data.collections:
    if c.name.isupper() and c.name not in ('SET', 'ROAD', 'TUNNEL', 'ASSET_SRC', 'ASSETS') and c.users == 1 and c.library is None:
        try: SRC.children.link(c)
        except Exception: pass
lc = bpy.context.view_layer.layer_collection.children['ASSET_SRC']; lc.exclude = True
C_PROPS = coll('PROPS'); C_MACH = coll('MACHINES'); C_TRAF = coll('TRAFFIC')

def place(asset, name, loc, rot_z=0.0, c=C_PROPS, scale=1.0):
    root, objs = copy_asset(asset, name, c)
    if root is None: return None, {}
    root.location = loc; root.rotation_euler = (0, 0, math.radians(rot_z)); root.scale = (scale,) * 3
    return root, objs

def wheels_of(objs):
    out = []
    for n, o in objs.items():
        if '_wheel_' in n.lower():
            r = max(o.dimensions.y, o.dimensions.z) / 2.0
            out.append((o, r))
    return out

# ---------------- static set
H = CFG['house']
house, _ = place('HOUSE', 'House', tuple(H['loc']), H['rot_z'])
for i, t in enumerate(CFG['trees']):
    place(t[0], f'Tree{i}', (t[1], t[2], 0), t[3], scale=t[4])
for i, fz in enumerate(CFG.get('fence', [])):
    place('FENCE', f'Fence{i}', (fz[0], fz[1], 0), fz[2])

# ---------------- machine convoy on the road fronts (continuous "global front" along each crew route)
CL = {o.name[3:]: o for o in bpy.data.objects if o.name.startswith('CL_')}
for o in CL.values(): o.data.use_path = True
LEN = {k: curve_length(o) for k, o in CL.items()}
R = {o.name: o for o in bpy.data.objects if o.name.startswith('RD_')}

def sock_fc(obj, sock):
    sid = gn_ids(obj)[sock]
    for fc in iter_fcurves(obj.animation_data.action):
        if f'.{sid}.value' in fc.data_path: return fc
    return None
def seg_dist(rk, part, f):
    """metres built along a segment at frame f (reversed segments build via Start)"""
    o = R[f'RD_{rk}_{part}']; L = LEN[rk]
    fs = sock_fc(o, 'Start')
    if fs is not None:
        return (1.0 - fs.evaluate(f)) * L
    return sock_fc(o, 'Progress').evaluate(f) * L
ROUTES = {1: [('TS', 'TS'), ('BL', 'BL'), ('BR2', 'BR2R'), ('BRG', 'BRGR')], 2: [('TS', 'TS'), ('BR1', 'BR1')]}
def G(crew, part, f):
    return sum(seg_dist(rk, part, f) for rk, _ in ROUTES[crew])
def smooth(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)
CAP = {1: LEN['TS'] + LEN['BL'] + LEN['BR2'] - 1.0, 2: LEN['TS'] + LEN['BR1'] - 1.0}
HIDE = {1: 1210, 2: 901}
WORK = {  # crew-2 working lags on BR1 (after f700); crew-1 always works with its own lag
    'M2_paver': ('DECK', -3.4, 2.9), 'M2_roller': ('DECK', 9.0, 3.04), 'M2_grader': ('EMB', 4.0, 2.9)}
for m in CFG['machines']:
    crew = m['crew']; segs = ROUTES[crew]
    cum = [0.0]
    for rk, ck in segs: cum.append(cum[-1] + LEN[rk])
    root, objs = copy_asset(m['asset'], m['name'], C_MACH)
    if root is None: continue
    cons = []
    for li, (rk, ck) in enumerate(segs):
        con = root.constraints.new('FOLLOW_PATH'); con.name = f'Path{li}'; con.target = CL[ck]
        con.use_curve_follow = True; con.use_fixed_location = True; con.forward_axis = 'FORWARD_Y'; con.up_axis = 'UP_Z'
        con.influence = 0.0; cons.append(con)
    prevD = 0.0; prev_leg = -1
    for f in list(range(1, HIDE[crew] + 1, 2)) + [HIDE[crew]]:
        if crew == 1:
            D = G(1, m['front'], f) - m['lag']; z = m['z']
        else:
            wpart, wlag, wz = WORK[m['name']]
            d_trav = G(2, m['front'], f) - m['lag']; d_work = G(2, wpart, f) - wlag
            w = smooth(640, 700, f); D = (1 - w) * d_trav + w * d_work
        cap = (cum[3] - m['cap_back']) if 'cap_back' in m else (CAP[crew] - (17.0 if crew == 1 else 0.0))
        if 'cap_back' in m:   # the crane closes up to the gap once BR2 is paved
            w = smooth(862, 905, f); D = (1 - w) * D + w * cap
        D = max(prevD, min(cap, max(0.0, D))); prevD = D
        leg = max(i for i in range(len(segs)) if cum[i] <= D + 1e-6) if D > 0 else 0
        leg = min(leg, len(segs) - 1)
        if crew == 2: z = m['z'] if leg == 0 else WORK[m['name']][2]
        for li, con in enumerate(cons):
            loc = min(max(D - cum[li], 0.0), LEN[segs[li][0]]) / LEN[segs[li][0]]
            con.offset_factor = loc; root.keyframe_insert(f'constraints["Path{li}"].offset_factor', frame=f)
            if leg != prev_leg:
                con.influence = 1.0 if li == leg else 0.0
                root.keyframe_insert(f'constraints["Path{li}"].influence', frame=f)
        if leg != prev_leg:
            root.location = (m['lat'], 0.0, z); root.keyframe_insert('location', frame=f)
        prev_leg = leg
    for fc in iter_fcurves(root.animation_data.action):
        interp = 'CONSTANT' if ('influence' in fc.data_path or fc.data_path == 'location') else 'LINEAR'
        for k in fc.keyframe_points: k.interpolation = interp
    for o in [root] + list(objs.values()):
        key_hide(o, 1, False); key_hide(o, HIDE[crew], True)
        for fc in iter_fcurves(o.animation_data.action):
            if 'hide' in fc.data_path:
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    for w_, r in wheels_of(objs):
        fc = w_.driver_add('rotation_euler', 0); d = fc.driver; d.type = 'SCRIPTED'
        terms = []
        for li, (rk, ck) in enumerate(segs):
            v = d.variables.new(); v.name = f'p{li}'; v.type = 'SINGLE_PROP'
            v.targets[0].id_type = 'OBJECT'; v.targets[0].id = root
            v.targets[0].data_path = f'constraints["Path{li}"].offset_factor'
            terms.append(f'p{li}*{LEN[rk] / r:.3f}')
        d.expression = '-(' + '+'.join(terms) + ')'
    print('MACHINE', m['name'], 'final D %.1f' % prevD)
    if m['asset'] == 'CRANE': CRANE_ROOT, CRANE_OBJS = root, objs

# ---------------- crane: hook hangs from the boom tip; lowers TUN_2 into the trench f935-1000
def crane_rig():
    body = CRANE_OBJS['CRANE_body']; hook = CRANE_OBJS['CRANE_hook']; cable = CRANE_OBJS['CRANE_cable']
    vs = [v.co for v in body.data.vertices]
    top = [v for v in vs if v.z > 3.0]
    tipy = max(v.y for v in top); tip = [v for v in top if v.y > tipy - 0.25]
    T = Vector((sum(v.x for v in tip) / len(tip), tipy - 0.1, min(v.z for v in tip)))   # body-local boom tip (underside)
    sc.frame_set(1200); Mw = body.matrix_world.copy(); Mi = Mw.inverted()
    Tw = Mw @ T; print('CRANE tip world', [round(x, 2) for x in Tw])
    sec = bpy.data.objects['TUN_2']
    HB = 1.47   # hook block height (origin at its top)
    def hook_world(p_top):   # hook origin world pos for a section-top point
        return Vector((p_top.x, p_top.y, p_top.z + HB))
    land = Vector((25.7, 0.0, 2.6)); start = Vector((Tw.x, Tw.y, Tw.z - 0.35 - HB))
    keys = [(1, None), (930, start), (945, start), (985, land + Vector((0, 0, 0.12))), (1000, land), (1006, land + Vector((0, 0, 0.03))), (1012, land)]
    # hook local keys: rest under the tip until 930, follow the section, then rise back after release
    for f, top_ in keys:
        if top_ is None:
            hook.location = T - Vector((0, 0, 0.35)); 
        else:
            hook.location = Mi @ hook_world(top_)
        hook.keyframe_insert('location', frame=f)
        if top_ is not None:
            sec.location = Vector((top_.x, top_.y, top_.z - 1.3)); sec.keyframe_insert('location', frame=f)
    for f, up in ((1030, 0.0), (1060, 2.4)):
        hook.location = Mi @ (hook_world(land) + Vector((0, 0, up))); hook.keyframe_insert('location', frame=f)
    sec.location = (25.7, 0, 1.3); sec.keyframe_insert('location', frame=1)   # before: hidden anyway
    key_hide(sec, 1, True); key_hide(sec, 880, False)
    # cable: from the tip to the hook top, simple keyed scale/rotation each 2 frames
    cable.location = T; cable.rotation_mode = 'QUATERNION'
    for f in range(1, 1062, 2):
        sc.frame_set(f); hl = hook.location.copy()
        d = hl - T; L_ = max(d.length, 0.05)
        cable.scale = (1, 1, L_); cable.rotation_quaternion = (-d).to_track_quat('Z', 'Y')
        cable.keyframe_insert('scale', frame=f); cable.keyframe_insert('rotation_quaternion', frame=f)
    for ob in (hook, sec, cable):
        for fc in iter_fcurves(ob.animation_data.action):
            if 'hide' in fc.data_path:
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
crane_rig()

# ---------------- road workers (rigged, hammering loop) beside the working fronts; each with its own phase
WORKERS = [  # asset, x, y, z, yaw, visible from, to, phase
    ('WORKER', 6.6, -98.0, 2.9, 90, 1, 640, 0), ('WORKER_B', -6.4, -94.0, 2.9, -80, 1, 640, 60),
    ('WORKER', 7.2, -112.0, 3.04, 100, 1, 640, 120),
    ('WORKER_B', -21.0, -36.0, 2.9, 60, 700, 900, 30), ('WORKER', -30.5, 12.0, 2.9, -100, 700, 900, 90),
    ('WORKER_B', 31.5, -20.0, 2.9, -120, 700, 900, 10), ('WORKER', 22.0, 40.0, 2.9, 70, 790, 900, 150)]
for i, (asset, x, y, z, yaw, f0, f1, ph) in enumerate(WORKERS):
    root, objs = copy_asset(asset, f'WK{i}_{asset}', C_MACH)
    if root is None: continue
    dd = math.hypot(x, y - 4.0); hh = max(0.0, min(1.0, (72.0 - dd) / 30.0)); hh = hh * hh * (3 - 2 * hh)
    root.location = (x, y, z + 2.9 * (hh - 1.0) + 0.03); root.rotation_euler = (0, 0, math.radians(yaw))
    for o in objs.values():
        if o.type == 'ARMATURE' and o.animation_data and o.animation_data.action:
            act = o.animation_data.action; o.animation_data.action = None
            tr = o.animation_data.nla_tracks.new(); st = tr.strips.new(act.name, int(f0 - ph), act)
            st.repeat = max(1.0, (f1 - f0 + ph + 10) / max(1, act.frame_range[1] - act.frame_range[0]))
    for o in [root] + list(objs.values()):
        key_hide(o, 1, f0 > 1); key_hide(o, max(f0, 2), False); key_hide(o, f1, True)
        for fc in iter_fcurves(o.animation_data.action):
            if 'hide' in fc.data_path:
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

# ---------------- traffic
MZ_DECK = DECK_Z
def cl_pts(k):
    o = CL[k]; return [o.matrix_world @ Vector(p.co[:3]) for p in o.data.splines[0].points]
def join(*segs):
    out = []
    for s in segs:
        for p in s:
            if out and (p - out[-1]).length < 0.3: continue
            out.append(p)
    return out
routes = {
    'NA': join(cl_pts('TS'), cl_pts('BR1'), cl_pts('BRG'), cl_pts('BR2'), cl_pts('TN')),
    'NB': join(cl_pts('TS'), cl_pts('BL'), cl_pts('TN')),
}
routes['SA'] = routes['NA'][::-1]; routes['SB'] = routes['NB'][::-1]
LANES = {}
for rk, pts in routes.items():
    for li, off in enumerate((1.75, 5.25)):
        LANES[(rk, li)] = lane_path(f'LANE_{rk}{li}', pts, off, MZ_DECK, C_TRAF)
LLEN = {k: curve_length(o) for k, o in LANES.items()}
def route_s_of_point(rk, li, p):
    """distance along lane nearest to point p"""
    o = LANES[(rk, li)]; pts = [Vector(q.co[:3]) for q in o.data.splines[0].points]
    best, bd, acc = 0, 1e9, 0.0
    for i in range(len(pts) - 1):
        seg = pts[i + 1] - pts[i]; t = max(0, min(1, (p - pts[i]).dot(seg) / max(seg.length_squared, 1e-9)))
        q = pts[i] + seg * t; dd = (q - p).length
        if dd < bd: bd, best = dd, acc + seg.length * t
        acc += seg.length
    return best
T0 = CFG['traffic_start']
def lane_pos(rk, li, s_):
    o = LANES[(rk, li)]; pts = [Vector(q.co[:3]) for q in o.data.splines[0].points]
    acc = 0.0
    for i in range(len(pts) - 1):
        sl = (pts[i + 1] - pts[i]).length
        if acc + sl >= s_: return pts[i].lerp(pts[i + 1], (s_ - acc) / max(sl, 1e-9))
        acc += sl
    return pts[-1]
kept = []; tracks = []
GAP = CFG.get('traffic_min_gap', 14.0)  # same direction + lane only
for v in CFG['traffic']:
    rk, li, asset, speed, fpass, px, py = v
    L_ = LLEN[(rk, li)]; s_pass = route_s_of_point(rk, li, Vector((px, py, DECK_Z)))
    fe = fpass - s_pass / speed * 60.0
    samp = {}
    for f in range(max(T0, int(fe)), 2575, 6):
        s_ = (f - fe) / 60.0 * speed
        if 0 <= s_ <= L_: samp[f] = lane_pos(rk, li, s_)
    clash = False
    for okey, other in tracks:
        if okey != (rk[0], li): continue
        for f, p in samp.items():
            q = other.get(f)
            if q is not None and (p - q).length < GAP: clash = True; break
        if clash: break
    if clash and not (asset == 'TRUCK' and fpass == 1720): print('DROP vehicle', v); continue
    kept.append(v); tracks.append(((rk[0], li), samp))
print('TRAFFIC kept', len(kept), 'of', len(CFG['traffic']))
for i, v in enumerate(kept):
    rk, li, asset, speed, fpass, px, py = v
    L = LLEN[(rk, li)]; s_pass = route_s_of_point(rk, li, Vector((px, py, MZ_DECK)))
    fe = fpass - s_pass / speed * 60.0           # frame at s=0
    fx = fe + L / speed * 60.0                   # frame at s=L
    root, objs = copy_asset(asset, f'TR{i:02d}_{asset}', C_TRAF)
    if root is None: continue
    con = root.constraints.new('FOLLOW_PATH'); con.name = 'Path'; con.target = LANES[(rk, li)]
    con.use_curve_follow = True; con.use_fixed_location = True; con.forward_axis = 'FORWARD_Y'; con.up_axis = 'UP_Z'
    root.location = (0, 0, 0)
    for f, val in ((fe, 0.0), (fx, 1.0)):
        con.offset_factor = val; root.keyframe_insert('constraints["Path"].offset_factor', frame=f)
    for fc in iter_fcurves(root.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        fc.extrapolation = 'CONSTANT'
    vis_on = max(T0, int(math.ceil(fe))); vis_off = int(fx)
    for o in [root] + list(objs.values()):
        for f, h in ((1, True), (vis_on, False), (vis_off, True)):
            o.hide_render = h; o.hide_viewport = h
            o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
        for fc in iter_fcurves(o.animation_data.action):
            if 'hide' in fc.data_path:
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    for w, r in wheels_of(objs):
        add_wheel_driver(w, root, L, r, axis=0, sign=-1.0)
    # headlights at night: emissive material handled in 05_lookdev

# ---------------- tunnel sections: outer ones appear during the S5 time-lapse; TUN_2 is lowered by the crane (06_crane)
for i in range(6):
    o = bpy.data.objects[f'TUN_{i}']
    key_hide(o, 1, True)
    if i != 2: key_hide(o, 720, False)
for nm in ('TUN_ramp_in', 'TUN_ramp_out', 'TUN_head_in', 'TUN_head_out'):
    key_hide(bpy.data.objects[nm], 1, True); key_hide(bpy.data.objects[nm], 720, False)
# textured grass from the library (v101 Poly Haven leafy_grass), toned to the style
mc = None   # boxes have no UVs: keep the procedural concrete (01_set), toned darker there
if mc:
    for o in bpy.data.objects:
        if o.name.startswith('TUN_') and o.type == 'MESH': o.data.materials[0] = mc
for o in bpy.data.objects:
    if o.name.startswith('TUN_light'): o.data.energy = 22
mg = bpy.data.materials.get('MAT_grass')
if mg: bpy.data.objects['Ground'].data.materials[0] = mg
for o in bpy.data.objects:
    if o.animation_data and o.animation_data.action:
        for fc in iter_fcurves(o.animation_data.action):
            if 'hide' in fc.data_path:
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
# front door open all film (pre-opened: no handle grips)
for o in bpy.data.objects:
    if o.name.endswith('__HOUSE_door'): o.rotation_euler.z += math.radians(100)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('ASSEMBLE_OK')
