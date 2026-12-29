"""v204 director full audit (Dec 28), part A. Applied after patch_highlights_v204.py, on final film frames (60 fps).
 1  MAIN's hair reads near-black (darken the base colour, drop the whitish sheen).
 3  Knife continuity: in the overhead move (f811-907) and the millimetre macro (f2246-2392) the camera rolls so the knife keeps
    the opening shots' sideways screen angle (~20 deg, sticking out to the right) instead of pointing straight up.
 5  Static holds: ward OLDER checks the wall monitor, then leans in to the patient (47.6-52 s); MAIN opens his eye, talks and
    looks around (53-56.5 s).
 6  Plain gown (the in-scene logo decal is removed).
 7  MAIN's mouth moves while 'the man kept talking' / 'he could answer questions' (4.6-10 s).
usage: blender -b --factory-startup IN.blend --python patch_audit_v204.py -- OUT.blend"""
import bpy, sys, math, random
from mathutils import Vector as V, Quaternion as Q
OUT = sys.argv[-1]; D = bpy.data; sc = bpy.context.scene
def fcs_of(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    return [fc for l in ad.action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
def F(s): return round(s * 60) + 1

# ---- 1. hair: near-black
m = D.materials['Main_Hair']; N = m.node_tree.nodes; L = m.node_tree.links; P = N['Principled BSDF']
src = P.inputs['Base Color'].links[0].from_socket
hsv = N.new('ShaderNodeHueSaturation'); hsv.name = 'HAIR_DARK'
hsv.inputs['Value'].default_value = 0.18; hsv.inputs['Saturation'].default_value = 0.80
L.new(src, hsv.inputs['Color']); L.new(hsv.outputs['Color'], P.inputs['Base Color'])
P.inputs['Sheen Weight'].default_value = 0.03
print('HAIR dark')

# ---- 6. plain gown
if 'Logo_Gown' in D.objects: D.objects.remove(D.objects['Logo_Gown'], do_unlink=True); print('GOWN plain')

# ---- 3. knife screen angle: roll the camera about its view axis in two spans
cam = sc.camera; ca = cam.animation_data.action
cfc = [fc for l in ca.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
QF = sorted([fc for fc in cfc if fc.data_path == 'rotation_quaternion'], key=lambda f: f.array_index)
def roll_span(alpha_of):
    """alpha_of(frame) -> roll in degrees (0 outside the span). Applied to every baked quaternion key."""
    n = len(QF[0].keyframe_points); done = 0
    for i in range(n):
        x = QF[0].keyframe_points[i].co.x; a = alpha_of(x)
        if a == 0: continue
        q = Q([QF[c].keyframe_points[i].co.y for c in range(4)])
        q2 = q @ Q((0, 0, 1), math.radians(a))
        if q2.dot(q) < 0: q2.negate()
        for c in range(4): QF[c].keyframe_points[i].co.y = q2[c]
        done += 1
    for fc in QF: fc.update()
    return done
ROLL_SIGN = float(sys.argv[-2]) if len(sys.argv) > 2 and sys.argv[-2] in ('1', '-1') else 1.0
# overhead move: measured knife angles (deg) every 6 frames f811..907 (kang.py on v203) -> roll to bring them to ~20
MEAS = {811: 4, 817: 2, 823: 3, 829: 9, 835: 18, 841: 28, 847: 38, 853: 47, 859: 53, 865: 57, 871: 58, 877: 56, 883: 53,
        889: 49, 895: 47, 901: 45, 907: 43}
def a_overhead(x):
    if not (811 <= x <= 911): return 0
    ks = sorted(MEAS); x0 = max([k for k in ks if k <= x] or [ks[0]]); x1 = min([k for k in ks if k >= x] or [ks[-1]])
    m_ = MEAS[x0] if x1 == x0 else MEAS[x0] + (MEAS[x1] - MEAS[x0]) * (x - x0) / (x1 - x0)
    w = min(1.0, (x - 811) / 24.0)                                # ease in from the side view (where it is already sideways)
    return ROLL_SIGN * (m_ - 20) * w
def a_macro(x):
    return ROLL_SIGN * (94 - 20) if 2246 <= x <= 2392 else 0      # macro: knife at ~92-97 deg -> ~20 deg
print('ROLL overhead keys', roll_span(a_overhead), 'macro keys', roll_span(a_macro))

# ---- 7 + 5b. MAIN mouth (visemes) while talking; eye open + look around in the ward
key = D.objects['Main_Body'].data.shape_keys
SK = {fc.data_path.split('"')[1]: fc for fc in fcs_of(key) if fc.data_path.startswith('key_blocks')}
def ensure_fc(name):
    if name in SK: return SK[name]
    kb = key.key_blocks[name]; kb.value = 0.0; kb.keyframe_insert('value', frame=1)
    SK[name] = [fc for fc in fcs_of(key) if fc.data_path == f'key_blocks["{name}"].value'][0]; return SK[name]
VIS = ['vis_A', 'vis_E', 'vis_O', 'vis_M']
def talk(f0, f1, seed):
    rnd = random.Random(seed)
    fcs = {v: ensure_fc(v) for v in VIS}
    for fc in fcs.values():
        for k in reversed(list(fc.keyframe_points)):
            if f0 - 1 <= k.co.x <= f1 + 1: fc.keyframe_points.remove(k, fast=True)
        fc.keyframe_points.insert(f0 - 1, 0.0, options={"FAST"})
        fc.keyframe_points.insert(f1 + 1, 0.0, options={'FAST'})
    t = f0; last = None
    while t < f1 - 6:
        v = rnd.choice([x for x in VIS if x != last]); last = v; amp = rnd.uniform(0.35, 0.65) if v != 'vis_M' else rnd.uniform(0.5, 0.8)
        dur = rnd.choice([5, 6, 7, 8])
        for vv, fc in fcs.items():
            fc.keyframe_points.insert(t + dur * 0.45, amp if vv == v else 0.0, options={'FAST'})
        t += dur
        if rnd.random() < 0.12: t += rnd.choice([6, 9])          # small pauses between phrases
    for fc in fcs.values():
        for k in fc.keyframe_points: k.interpolation = 'BEZIER'
        fc.update()
talk(F(4.6), F(10.0), 7)                                           # 'but instead of collapsing, the man kept talking... he could answer questions'
talk(F(53.8), F(55.0), 11)                                         # 'he could speak normally'
talk(F(55.9), F(56.5), 13)                                         # a few words while looking around ('everything around him')
# eye: blink_L is already keyed open at 3206 ('he opened his eyes'); widen a touch while he looks around
ew = ensure_fc('eyes_wide')
for f, v in ((F(53.2), 0.0), (F(53.5), 0.35), (F(56.6), 0.35), (F(57.0), 0.0)): ew.keyframe_points.insert(f, v, options={'FAST'})
ew.update()

def empty(name, loc):
    e = D.objects.new(name, None); sc.collection.objects.link(e); e.empty_display_size = 0.05; e.location = loc; return e
def key_infl(c, keys):
    for f, v in keys: c.influence = v; c.keyframe_insert('influence', frame=f)
# MAIN looks around (Track To on the head toward a target gliding above his face; his face points up in the bed)
MR = D.objects['Main_Rig']
look = empty('A_MainLook', (19.93, 6.13, 1.9))
for f, dx, dy in ((F(55.0), 0.0, 0.0), (F(55.4), 0.35, -0.25), (F(55.9), 0.35, -0.25), (F(56.4), -0.30, -0.20), (F(56.9), -0.30, -0.20), (F(57.3), 0.0, 0.0)):
    look.location = (19.93 + dx, 6.13 + dy, 1.9); look.keyframe_insert('location', frame=f)
c = MR.pose.bones['mixamorig:Head'].constraints.new('TRACK_TO'); c.name = 'LookAround'; c.target = look
c.track_axis = 'TRACK_Z'; c.up_axis = 'UP_Y'
key_infl(c, ((1, 0.0), (F(54.9), 0.0), (F(55.3), 0.55), (F(57.0), 0.55), (F(57.4), 0.0)))

# ---- 5a. ward OLDER: checks the wall monitor, then leans in toward the patient (47.6-52 s, 'had to wait... still worked')
OR_ = D.objects['Older_Rig']
mon = empty('A_WardMonLook', D.objects['WardMon_Screen'].matrix_world.translation.copy())
face = empty('A_OlderToMain', (19.93, 6.13, 1.04))
c1 = OR_.pose.bones['mixamorig:Head'].constraints.new('TRACK_TO'); c1.name = 'LookMonitor'; c1.target = mon; c1.track_axis = 'TRACK_Z'; c1.up_axis = 'UP_Y'
key_infl(c1, ((1, 0.0), (F(47.5), 0.0), (F(47.9), 0.8), (F(49.3), 0.8), (F(49.7), 0.0)))
c2 = OR_.pose.bones['mixamorig:Head'].constraints.new('TRACK_TO'); c2.name = 'LookPatient'; c2.target = face; c2.track_axis = 'TRACK_Z'; c2.up_axis = 'UP_Y'
key_infl(c2, ((1, 0.0), (F(49.5), 0.0), (F(49.9), 0.7), (F(52.6), 0.7), (F(53.0), 0.0)))
lean = empty('A_OlderLean', (20.25, 5.85, 2.35))                   # above the patient's chest: the spine's up axis tilts toward it
c3 = OR_.pose.bones['mixamorig:Spine2'].constraints.new('DAMPED_TRACK'); c3.name = 'LeanIn'; c3.target = lean; c3.track_axis = 'TRACK_Y'
key_infl(c3, ((1, 0.0), (F(49.6), 0.0), (F(50.4), 0.55), (F(52.4), 0.55), (F(53.0), 0.0)))
for idb in (MR, OR_):
    for fc in fcs_of(idb):
        if 'influence' in fc.data_path:
            for k in fc.keyframe_points: k.interpolation = 'BEZIER'
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('AUDIT_A_DONE')
