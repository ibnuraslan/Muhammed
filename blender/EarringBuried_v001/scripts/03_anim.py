"""03: animate EarringBuried (camera, story rig, outlines, peel, visibility). Timed to the reference caption
timings (no client VO yet); see TIMING.md. blender -b build.blend --python 03_anim.py -- out.blend"""
import bpy, sys, os, math, json
from mathutils import Vector, Matrix
ARGS = sys.argv[sys.argv.index('--') + 1:]
HERE = os.path.dirname(os.path.abspath(__file__))
fr = json.load(open(os.path.join(HERE, 'frame.json')))
O, A, Np, ZB, Lm, N = (Vector(fr[k]) for k in ('O', 'A', 'Np', 'ZB', 'Lm', 'N'))
T = fr['T']; Lc = O + A * T
Z = Vector((0, 0, 1))
sc = bpy.context.scene
FPS = 60
def F(t): return 1 + round(t * FPS)
ob = bpy.data.objects
H, RigA, RigB = ob['Head'], ob['RigA'], ob['RigB']
BackCtrl, StudCtrl = ob['BackCtrl'], ob['StudCtrl']
S_MAX = 0.0098 + 0.0012

def key(o, path, t, val, index=-1, interp=None):
    if isinstance(t, (int,)) and False: pass
    frame = F(t) if isinstance(t, float) else t
    if path.startswith('['):
        o[path[2:-2]] = val; o.keyframe_insert(path, frame=frame)
    else:
        if index >= 0:
            getattr(o, path)[index] = val
        else:
            setattr(o, path, val)
        o.keyframe_insert(path, frame=frame, index=index)
    if interp:
        ad = o.animation_data
        for fc in ad.action.fcurves if hasattr(ad.action, 'fcurves') else []:
            pass
def set_interp(o, mode, only=None):
    ad = o.animation_data
    if not ad or not ad.action: return
    for fc in iter_fcurves(ad.action):
        if only and only not in fc.data_path: continue
        for kp in fc.keyframe_points: kp.interpolation = mode
def iter_fcurves(act):
    if hasattr(act, 'fcurves'):
        yield from act.fcurves
    else:   # layered actions (Blender 4.4+/5.x)
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    yield from cb.fcurves

# ------------------------------------------------------------------ story parameter tracks
# each track: list of (time_s, value[, 'C' constant step after])
def track(o, path, index, pts, ease='AUTO_CLAMPED'):
    for p in pts:
        t, v = p[0], p[1]
        if path.startswith('['):
            o[path[2:-2]] = v; o.keyframe_insert(path, frame=F(t))
        else:
            getattr(o, path)[index] = v; o.keyframe_insert(path, frame=F(t), index=index)
RESET = 3.38
s_pts = [(0.0, 0.0008), (0.75, 0.0012), (1.6, 0.0045), (2.4, 0.0085), (3.05, S_MAX), (RESET - 1 / 60, S_MAX), (RESET, 0.0),
         (6.85, 0.0), (7.6, 0.0018), (10.0, 0.0030), (11.0, 0.0032), (13.0, 0.0038), (14.0, 0.0042), (15.6, 0.0080),
         (16.1, 0.0082), (17.4, S_MAX), (23.6, S_MAX)]
track(RigA, 'location', 0, s_pts)
sl_pts = [(0.0, 0.0), (2.0, 0.0), (3.05, 0.78), (RESET - 1 / 60, 0.78), (RESET, 0.0), (17.45, 0.0), (18.35, 1.0), (23.6, 1.0)]
sr_pts = [(0.0, 0.0), (2.2, 0.0), (3.05, 0.72), (RESET - 1 / 60, 0.72), (RESET, 0.0), (17.95, 0.0), (18.85, 1.0), (23.6, 1.0)]
track(RigA, 'location', 1, sl_pts); track(RigA, 'location', 2, sr_pts)
ring_pts = [(0.0, 0.0002), (1.2, 0.0001), (2.0, 0.0), (6.9, 0.0), (7.6, 0.0006), (10.0, 0.0004), (14.0, 0.0002), (16.5, 0.0), (23.6, 0.0)]
track(RigB, 'location', 0, ring_pts)
sw_pts = [(0.0, 0.0), (16.0, 0.0), (17.6, 1.0), (23.6, 1.0)]
track(RigB, 'location', 1, sw_pts)
br_pts = [(0.0, 0.0), (13.0, 0.0), (13.35, 1.0), (23.6, 1.0)]
track(RigB, 'location', 2, br_pts)
H['halo'] = 0.0
halo_pts = [(0.0, 0.0), (0.75, 0.05), (3.05, 0.6), (RESET - 1 / 60, 0.6), (RESET, 0.0), (11.0, 0.0), (13.5, 0.5), (15.6, 0.7), (17.6, 1.0), (23.6, 1.0)]
track(H, '["halo"]', -1, halo_pts)
# back position along the post (local z of BackCtrl in world N direction): follows the floor when sunk
base_m = BackCtrl.matrix_world.copy()
def back_off(t):
    return None
bo_pts = [(0.0, -0.0008), (0.75, -0.0012), (1.6, -0.0045), (2.4, -0.0085), (3.05, -S_MAX), (RESET - 1 / 60, -S_MAX), (RESET, 0.0012),
          (4.9, 0.0012), (5.5, 0.0065), (5.7, 0.0066), (6.85, 0.0), (7.6, -0.0018), (10.0, -0.0030), (11.0, -0.0032), (13.0, -0.0038),
          (14.0, -0.0042), (15.6, -0.0080), (16.1, -0.0082), (17.4, -S_MAX), (23.6, -S_MAX)]
for t, v in bo_pts:
    BackCtrl.location = base_m.translation + N * v
    BackCtrl.keyframe_insert('location', frame=F(t))
st_m = StudCtrl.matrix_world.copy()
for t, v in ((0.0, 0.0), (20.0, 0.0), (21.0, 0.075), (23.6, 0.075)):
    StudCtrl.location = st_m.translation + A * v
    StudCtrl.keyframe_insert('location', frame=F(t))
# constant steps at the hidden reset frame (camera is on the stud side; the back's side is not visible)
for o in (RigA, RigB, BackCtrl, H):
    ad = o.animation_data
    if not ad: continue
    for fc in iter_fcurves(ad.action):
        for kp in fc.keyframe_points:
            if F(RESET) - 1 == int(kp.co[0]): kp.interpolation = 'CONSTANT'
# ------------------------------------------------------------------ peel (skin wipe) + section visibility
H['peel'] = 0.0
peel_pts = [(0.0, 0.0), (3.40, 0.0), (3.75, 1.0), (4.85, 1.0), (5.20, 0.0), (11.0, 0.0), (11.4, 1.0), (15.3, 1.0), (15.7, 0.0),
            (19.5, 0.0), (19.85, 1.0), (23.6, 1.0)]
track(H, '["peel"]', -1, peel_pts)
ob['Section']['peel'] = 0.0
track(ob['Section'], '["peel"]', -1, peel_pts)
SECTION = [ob['Section'], ob['Lobules'], ob['Vessels']]
wins = [(3.45, 5.17), (11.05, 15.65), (19.55, 99)]
def vis_key(o, t, hidden):
    o.hide_render = hidden; o.hide_viewport = hidden
    o.keyframe_insert('hide_render', frame=F(t)); o.keyframe_insert('hide_viewport', frame=F(t))
for o in SECTION:
    vis_key(o, 0.0, True)
    for a_, b_ in wins:
        vis_key(o, a_, False)
        if b_ < 90: vis_key(o, b_, True)
    set_interp(o, 'CONSTANT', only='hide')

# ------------------------------------------------------------------ outlines: 3-frame pop, hold, 8-frame fade
GROUPS = {'back': ['BackPlate', 'BackLoops'], 'loops': ['BackLoops'], 'lobe': ['Head'], 'hole': ['HoleHull'],
          'post': ['StudPost'], 'stud': ['StudSetting', 'StudGem']}
EVENTS = [('back', 0.12, 0.80), ('lobe', 2.25, 2.95), ('back', 3.80, 4.25), ('hole', 4.30, 4.95), ('post', 7.25, 7.95),
          ('lobe', 8.75, 9.30), ('back', 9.40, 9.95), ('stud', 10.0, 10.75), ('lobe', 13.0, 13.65), ('back', 14.05, 14.75),
          ('lobe', 16.0, 16.6), ('loops', 17.95, 18.65), ('stud', 20.0, 20.75), ('back', 21.0, 21.8)]
for o in ob:
    if 'glow' in o.keys():
        o['glow'] = 0.0; o.keyframe_insert('["glow"]', frame=1)
for grp, t0, t1 in EVENTS:
    for name in GROUPS[grp]:
        o = ob[name]; pn = 'lglow' if name == 'Head' else 'glow'
        for fr_, v in ((F(t0) - 1, 0.0), (F(t0) + 2, 1.0), (F(t1) - 8, 1.0), (F(t1), 0.0)):
            o[pn] = v; o.keyframe_insert(f'["{pn}"]', frame=fr_)
ob['LobeHull'].hide_render = True; ob['LobeHull'].hide_viewport = True
for nm in ('HoleHull',):
    o = ob[nm]; vis_key(o, 0.0, True)
    for grp, t0, t1 in EVENTS:
        if nm in GROUPS[grp]: vis_key(o, t0 - 0.05, False); vis_key(o, t1 + 0.05, True)
    set_interp(o, 'CONSTANT', only='hide')
json.dump({'events': EVENTS, 'peel': peel_pts, 'reset': RESET}, open(os.path.join(HERE, 'events.json'), 'w'), indent=1)

# ------------------------------------------------------------------ hair sway phase (keyed, so it survives a VO retime)
PH = ob['HairPhase']
PH.location.x = 0.0; PH.keyframe_insert('location', index=0, frame=1)
PH.location.x = 23.6 * 0.35; PH.keyframe_insert('location', index=0, frame=F(23.6))
for fc in iter_fcurves(PH.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# ------------------------------------------------------------------ camera
camd = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.lens = 40; camd.sensor_fit = 'VERTICAL'; camd.sensor_height = 36; camd.clip_start = 0.002; camd.clip_end = 5
tgt = bpy.data.objects.new('CamTgt', None); sc.collection.objects.link(tgt); tgt.empty_display_size = 0.003
camd.dof.use_dof = True; camd.dof.focus_object = tgt; camd.dof.aperture_fstop = 16.0
con = cam.constraints.new('TRACK_TO'); con.target = tgt; con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
def rot(v, yaw, pitch):
    v = Matrix.Rotation(math.radians(yaw), 3, 'Z') @ v
    ax = v.cross(Z).normalized()
    return (Matrix.Rotation(math.radians(pitch), 3, ax) @ v).normalized()
SIDE = (Np * math.cos(math.radians(8)) + ZB * math.sin(math.radians(8)) + A * 0.08).normalized()
REAR = (N * 0.75 - Z * 1.0 + Vector((0, 1, 0)) * 0.1).normalized()
LOW = (A * 0.55 - Z * 1.0 + Np * 0.25).normalized()
R34 = (-Z + Np * 0.3 + N * 0.45).normalized()
LAT = (A + Np * 0.5 - Z * 0.2).normalized()
L34 = (A * 0.6 + Np * 0.8 - Z * 0.2).normalized()
TS = Lm - ZB * 0.004 + Np * 0.008
CAM = [  # (t, base dir, yaw, pitch, dist, target)
    (0.00, SIDE, 0, 0, 0.130, TS), (0.62, SIDE, -7, 2, 0.112, TS), (0.80, LOW, 0, 0, 0.085, Lm),
    (0.95, REAR, 6, 0, 0.078, O), (1.90, REAR, -4, 0, 0.064, O), (2.65, REAR, -12, 6, 0.054, O), (3.10, REAR, -16, 8, 0.050, O), (3.25, LOW, 10, 0, 0.080, Lm),
    (RESET, LAT, -10, 0, 0.090, Lc), (3.78, SIDE, 12, 0, 0.115, TS), (4.15, SIDE, -4, 4, 0.094, TS - A * 0.004), (4.60, SIDE, 12, -4, 0.110, TS - A * 0.006), (5.25, SIDE, -6, -5, 0.098, TS), (5.45, LOW, 6, 0, 0.088, Lm),
    (5.65, R34, -10, 0, 0.085, O), (6.60, R34, 8, 4, 0.077, O), (7.55, R34, 24, 6, 0.070, O),
    (8.05, SIDE, -18, -6, 0.170, TS), (8.75, SIDE, -2, 5, 0.138, TS), (9.40, LOW, -22, 0, 0.100, Lm), (9.95, SIDE, 12, 0, 0.122, TS + A * 0.008),
    (10.75, L34, 0, 0, 0.088, Lc), (11.35, SIDE, 8, 0, 0.118, TS), (12.45, SIDE, -6, -3, 0.104, TS),
    (13.35, SIDE, -2, -6, 0.088, TS - A * 0.010), (14.05, SIDE, 4, -4, 0.080, O + Np * 0.0), (15.00, SIDE, 10, 0, 0.074, O),
    (15.60, SIDE, 2, 0, 0.100, TS), (15.82, LOW, 0, 0, 0.085, Lm), (16.05, REAR, -10, 0, 0.072, O), (17.00, REAR, 4, 4, 0.061, O), (18.00, REAR, 12, 6, 0.053, O),
    (18.90, REAR, 4, 2, 0.049, O), (19.15, LOW, 0, 0, 0.090, Lm), (19.40, SIDE, -12, 0, 0.140, TS), (19.95, SIDE, -4, 0, 0.118, TS), (20.85, SIDE, 5, -2, 0.135, TS),
    (21.65, SIDE, 0, -4, 0.094, O), (22.55, SIDE, 8, -2, 0.100, TS), (23.55, SIDE, 0, 0, 0.130, TS)]
for t, d, yw, pt, dist, tg in CAM:
    dd = rot(d, yw, pt)
    if d is SIDE: dist *= 1.22
    cam.location = tg + dd * dist; tgt.location = tg
    cam.keyframe_insert('location', frame=F(t)); tgt.keyframe_insert('location', frame=F(t))
for o in (cam, tgt):
    for fc in iter_fcurves(o.animation_data.action):
        for kp in fc.keyframe_points:
            kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
# f-stop per framing: deeper on the rear macros (high magnification)
for t, d, yw, pt, dist, tg in CAM:
    camd.dof.aperture_fstop = 32.0 if d is REAR or d is R34 or d is LOW else 16.0
    camd.dof.keyframe_insert('aperture_fstop', frame=F(t))
json.dump([(t, tuple(rot(d, yw, pt)), dist, tuple(tg)) for t, d, yw, pt, dist, tg in CAM], open(os.path.join(HERE, 'camera_keys.json'), 'w'))
# hair strands that come within 2.5 cm (model units) of the camera path are hidden (radius 0)
from mathutils.kdtree import KDTree
cps = []
for fr_ in range(sc.frame_start, sc.frame_end + 1, 2):
    cps.append(Vector([fc.evaluate(fr_) for fc in sorted([c for c in iter_fcurves(cam.animation_data.action) if c.data_path == 'location'], key=lambda c: c.array_index)]))
kd = KDTree(len(cps))
for i, p in enumerate(cps): kd.insert(p, i)
kd.balance()
hc = ob['Hair'].data; HPn = hc.curves[0].points_length if hasattr(hc.curves[0], 'points_length') else 14
pos = hc.attributes['position'].data; rad = hc.attributes['radius'].data
n_cut = 0
for c in range(len(hc.curves)):
    st0 = c * HPn
    if any(kd.find(Vector(pos[st0 + j].vector))[2] < 0.025 for j in range(HPn)):
        for j in range(HPn): rad[st0 + j].value = 0.0
        n_cut += 1
print('hair strands hidden near camera path', n_cut)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=ARGS[0])
print('ANIM_DONE', sc.frame_start, sc.frame_end)
