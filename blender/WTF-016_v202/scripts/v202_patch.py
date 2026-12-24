"""WTF-016 v202 = v201 package + director review fixes (Dec 24). Patches the packed v201 file in place, so every frame outside the
changed ranges stays bit-identical (only those ranges are re-rendered and spliced into the v201 segments).
  blender -b v201.blend --python v202_patch.py -- OUT.blend
Fixes:
 1. 0:00-0:01 opened on legs only -> S1 opens on MAIN's upper body/face with a push-in (f1-186).
 2. 5.25-10.0 s: ~4.75 s of print/swimmer close-ups without a character -> print push cut to f238-315, NEW S2b f316-431 = MAIN's
    reaction close-up, print push + ring 1 f432-520 (1.5 s), side-by-side with MAIN from f521.
 3. 21.25-30.0 s: ~9 s of aerial beach -> aerial cut to 3.0 s in two moving bits (S7 f1297-1405 drone rising, S8 f1576-1647 drone POV
    + brackets + shutter on "captured"), intercut with the family reacting in the room: S7b f1406-1575 MAIN (on the call, looks up
    at the print), S8b f1648-1786 the daughter (looks to her father, laughs)."""
import bpy, sys, os, math
from mathutils import Vector as V, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import mperf
from slib import pchip, iter_fcurves
from char import EXPR
OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene; CAM = sc.camera; cd = CAM.data
MRIG = bpy.data.objects['Main_Rig']; WRIG = bpy.data.objects['Woman_Rig']
MBODY = bpy.data.objects['Main_Body']; WBODY = bpy.data.objects['Woman_Body']
YR = bpy.data.objects['Main_Y_ROOT']
FAMC = V((300.0, 0, 0)); PH_C = FAMC + V((2.4, 2.4, 0)); GW = 14.0 * 36 / 30; GH = GW / 1.6
CC = V((0.0, 2.985 - 0.02, 1.52)); CW, CH = 1.70, 1.06
ROT_B = -38.0
def fwd_of(rz): return V((math.cos(math.radians(rz)), math.sin(math.radians(rz)), 0))
def ground_to_canvas(p):
    u, v = 0.5 + (p.x - PH_C.x) / GW, 0.5 + (p.y - PH_C.y) / GH
    return V(((u - 0.5) * CW, 2.985 - 0.02, CC.z + (v - 0.5) * CH))
def headp(rig, f, dz=0.0):
    sc.frame_set(f); bpy.context.view_layer.update(); pb = rig.pose.bones['mixamorig:Head']
    return rig.matrix_world @ pb.head.lerp(pb.tail, 0.45) + V((0, 0, dz))

# ------------------------------------------------------------------ character keys (before the camera reads head positions)
Y_, Z_, X_ = (0, 1, 0), (0, 0, 1), (1, 0, 0)
def look(yaw=0.0, pitch=0.0, lean=0.0, side=0.0, tw=0.0):
    r = []
    if lean: r += [('Hips', Y_, lean), ('LeftUpLeg', Y_, -lean), ('RightUpLeg', Y_, -lean)]
    if side: r += [('Spine', X_, -side * 0.5), ('Spine1', X_, -side * 0.5)]
    r += [('Spine1', Z_, yaw * 0.15 + tw), ('Spine2', Z_, yaw * 0.2), ('Neck', Z_, yaw * 0.3), ('Head', Z_, yaw * 0.35),
          ('Neck', Y_, pitch * 0.4), ('Head', Y_, pitch * 0.6)]
    return r
def body(rig, f, kw): sc.frame_set(f); mperf.key_body(rig, f, look(**kw), (0, 0, 0))
# MAIN: on the call (looks at the phone), then up at the print; holds through the daughter's shot
for f, kw in ((1406, dict(yaw=-6, pitch=16)), (1450, dict(yaw=-10, pitch=12, tw=-3)), (1490, dict(yaw=30, pitch=-2)),
              (1530, dict(yaw=44, pitch=-4)), (1575, dict(yaw=40, pitch=-3)), (1700, dict(yaw=42, pitch=-2, lean=3)),
              (1786, dict(yaw=45, pitch=-2, lean=4))):
    body(MRIG, f, kw)
# WOMAN: turns to her father, laughs, back to the print
for f, kw in ((1600, dict(yaw=-44, pitch=2)), (1648, dict(yaw=-36, pitch=0)), (1700, dict(yaw=-40, pitch=-2)),
              (1745, dict(yaw=8, pitch=-4)), (1786, dict(yaw=-20, pitch=-2))):
    body(WRIG, f, kw)
for rig in (MRIG, WRIG):
    for fc in iter_fcurves(rig.animation_data.action):
        for k in fc.keyframe_points:
            if 1400 <= k.co.x <= 1790: k.interpolation = 'BEZIER'
# faces (same scaling as the build: x1.4, capped)
EX = {k: {kk: min(1.5, vv * 1.4) for kk, vv in v.items()} for k, v in EXPR.items()}
def face(body_, beats, cap):
    kb = body_.data.shape_keys.key_blocks
    names = [k.name for k in kb if k.name not in ('Basis', 'blink_L', 'blink_R') and not k.name.startswith('shoulder')]
    def vals_at(f):
        sc.frame_set(f); return {n: kb[n].value for n in names}
    for f, ex, ramp in beats:
        cur = vals_at(f)
        for n in names: kb[n].value = cur[n]; kb[n].keyframe_insert('value', frame=f)
        new = {n: 0.0 for n in names}
        for k2, v2 in EX[ex].items():
            if k2 in new: new[k2] = min(v2, cap.get(k2, 9))
        for n in names: kb[n].value = new[n]; kb[n].keyframe_insert('value', frame=f + ramp)
def clear_face(body_, a, b):
    ad = body_.data.shape_keys.animation_data
    for fc in iter_fcurves(ad.action):
        if 'blink' in fc.data_path or 'shoulder' in fc.data_path: continue
        for k in [k for k in fc.keyframe_points if a <= k.co.x <= b][::-1]: fc.keyframe_points.remove(k)
        fc.update()
clear_face(MBODY, 316, 431); clear_face(MBODY, 1406, 1786); clear_face(WBODY, 1600, 1786)
EX['wide_up'] = {'brows_up': 0.6}
EX['stunned'] = {'brows_up': 0.85, 'frown': 0.25}
EX['realize'] = {'brows_up': 0.5, 'smile': 0.3}
EX['listen'] = {'brows_sad': 0.4}
EX['listen2'] = {'brows_sad': 0.55, 'frown': 0.2}
face(MBODY, [(318, 'wide_up', 4), (346, 'stunned', 6), (382, 'wide_up', 6), (412, 'realize', 8),
             (1408, 'listen', 6), (1440, 'listen2', 8), (1488, 'wide_up', 5), (1520, 'stunned', 6), (1556, 'realize', 8)],
     {'happy': 0.6, 'eyes_wide': 0.7})
if False: face(MBODY, [(318, 'eyeswide', 4), (346, 'disbelief', 6), (382, 'surprise', 6), (412, 'think', 8),
             (1408, 'focus', 6), (1440, 'think', 8), (1488, 'eyeswide', 5), (1520, 'disbelief', 6), (1556, 'talk_O', 6)],
     {'happy': 0.6, 'eyes_wide': 0.7})
face(WBODY, [(1650, 'eyeswide', 5), (1680, 'delight', 6), (1712, 'laugh', 6), (1752, 'grin', 8)], {'happy': 0.7, 'eyes_wide': 0.7})
def blink(body_, frames):
    kb = body_.data.shape_keys.key_blocks
    for f in frames:
        for k in ('blink_L', 'blink_R'):
            if k not in kb: continue
            for ff, v in ((f - 1, 0.0), (f + 3, 1.0), (f + 5, 1.0), (f + 10, 0.0)):
                kb[k].value = v; kb[k].keyframe_insert('value', frame=ff)
blink(MBODY, [366, 1470, 1545]); blink(WBODY, [1665, 1735])
# MAIN's jaw on the surprise beats
JAW = MRIG.pose.bones.get('mixamorig:Jaw')
if JAW:
    for f, d in ():
        JAW.rotation_quaternion = Quaternion((1, 0, 0), math.radians(-d)); JAW.keyframe_insert('rotation_quaternion', frame=f)
# phone: stays in his right hand (palm up at the chest) through S8b; released on the cut to S9 (f1787)
def fcs(idb):
    ad = idb.animation_data
    return list(iter_fcurves(ad.action)) if ad and ad.action else []
for fc in fcs(MRIG):
    dp = fc.data_path
    right = ('RightForeArm' in dp and 'constraints' in dp) or ('RightHand"' in dp and 'constraints' in dp) or ('RightHand' in dp and ('Index' in dp or 'Middle' in dp or 'Ring' in dp or 'Pinky' in dp or 'Thumb' in dp))
    if not right: continue
    ks = {int(round(k.co.x)): k for k in fc.keyframe_points}
    if 1297 in ks and 1296 in ks:
        v1296, v1297 = ks[1296].co.y, ks[1297].co.y
        fc.keyframe_points.remove(ks[1297])
        fc.keyframe_points.insert(1786, v1296).interpolation = 'BEZIER'
        fc.keyframe_points.insert(1787, v1297).interpolation = 'BEZIER'
for name in ('Phone', 'PhoneScreen'):
    o = bpy.data.objects[name]
    for fc in fcs(o):
        if fc.data_path in ('hide_render', 'hide_viewport'):
            ks = {int(round(k.co.x)): k for k in fc.keyframe_points}
            if 1297 in ks:
                fc.keyframe_points.remove(ks[1297]); fc.keyframe_points.insert(1787, 1.0).interpolation = 'CONSTANT'
# MAIN's teeth sit visibly between his lips in tight frontal close-ups (rig trait): hidden only in the two new MAIN close-up shots
for tn in ('Main_TeethUpper', 'Main_TeethLower'):
    t = bpy.data.objects[tn]
    for f, h in ((1, False), (316, True), (432, False), (1406, True), (1576, False)):
        t.hide_render = h; t.hide_viewport = h; t.keyframe_insert('hide_render', frame=f); t.keyframe_insert('hide_viewport', frame=f)
    for fc in fcs(t):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
# viewfinder brackets: only in the drone POV (S8 f1576-1647)
for i in range(4):
    piv = bpy.data.objects[f'BrPiv{i}']
    loc0 = [fc for fc in fcs(piv) if fc.data_path == 'location']
    sx = 1 if piv.location.x >= 0 else -1
    # read the "open" offsets from the existing f1600 key
    sc.frame_set(1600); bpy.context.view_layer.update(); full = piv.location.copy()
    piv.animation_data_clear()
    for f, k in ((1, 0.0), (1574, 0.0), (1580, 1.35), (1592, 1.0), (1641, 1.0), (1647, 0.0)):
        piv.location = (full.x * (k if k else 1.0), full.y * (k if k else 1.0), full.z); piv.keyframe_insert('location', frame=f)
        piv.scale = (1, 1, 1) if k else (0, 0, 0); piv.keyframe_insert('scale', frame=f)
    for fc in fcs(piv):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# ------------------------------------------------------------------ camera: re-key only the changed shots
NEW = {'1': (1, 186), '2': (187, 315), '2b': (316, 431), '3a': (432, 520), '3b': (521, 658),
       '7': (1297, 1405), '7b': (1406, 1575), '8': (1576, 1647), '8b': (1648, 1786)}
K = {s: [] for s in NEW}
def ck(s, f, loc, tgt, lens=35.0): K[s].append((f, V(loc), V(tgt), lens))
def look_quat(loc, tgt):
    fwd = (tgt - loc).normalized()
    t = min(1.0, max(0.0, (abs(fwd.z) - 0.80) / 0.17)); t = t * t * (3 - 2 * t)
    up = (V((0, 0, 1)) * (1 - t) + V((0, 1, 0)) * t).normalized()
    right = fwd.cross(up).normalized(); upv = right.cross(fwd).normalized()
    return Matrix((right, upv, -fwd)).transposed().to_quaternion()
# S1: MAIN's upper body in the doorway, push in to his face
ck('1', 1, (-1.55, 0.62, 1.45), (-2.62, 0.97, 1.45), 28); ck('1', 90, (-1.42, 0.55, 1.55), (-2.62, 0.97, 1.55), 30)
ck('1', 186, (-1.30, 0.45, 1.60), (-2.62, 0.97, 1.60), 34)
# S2: MCU, double take, whip to the print, short push (ends f315)
ck('2', 187, (-1.58, 1.52, 1.62), (-2.62, 0.98, 1.60), 40); ck('2', 211, (-1.55, 1.55, 1.61), (-2.62, 0.98, 1.60), 40)
ck('2', 224, (-1.50, 1.50, 1.60), (-0.62, 2.98, 1.48), 33); ck('2', 238, (-1.44, 1.40, 1.57), (0.0, 2.98, 1.45), 30)
ck('2', 315, (-1.10, 1.45, 1.53), (-0.05, 2.98, 1.44), 30)
# S2b: MAIN's reaction close-up (he looks at the print, to his left): camera in front of his face, push in
for f, d in ((316, 1.08), (372, 0.98), (431, 0.90)):
    h = headp(MRIG, f); dirv = fwd_of(44); ck('2b', f, h + dirv * d + V((0, 0, 0.06)), h + V((0, 0, -0.03)), 38)
# S3a: into the print on the man (ring 1 f457), 1.5 s
PMc = ground_to_canvas(YR.location)
ck('3a', 432, PMc + V((0.03, -0.62, 0.03)), PMc, 35); ck('3a', 495, PMc + V((0.0, -0.30, 0.0)), PMc, 35)
ck('3a', 520, PMc + V((-0.01, -0.33, 0.01)), PMc, 35)
# S3b: side-by-side with MAIN's face
for f, back in ((521, 2.05), (570, 1.95), (612, 1.82), (658, 1.72)):
    hp = headp(MRIG, f); mid = hp.lerp(PMc, 0.36); ck('3b', f, mid + V((0.0, -back, -0.04)), mid + V((0, 0, -0.07)), 35)
# S7: the live beach, rising with the drone (moving all the way)
G7 = V((FAMC.x, FAMC.y, 0)); HB7 = 7.0
ck('7', 1297, G7 + V((0, 0, HB7)), G7 + V((0, 0.001, 0)), 35); ck('7', 1340, G7 + V((0.6, 0.2, 9.0)), G7 + V((1.0, 0.8, 0)), 35)
ck('7', 1385, G7 + V((0.4, -3.5, 10.5)), G7 + V((1.6, 3.0, 3.0)), 32); ck('7', 1405, G7 + V((0.2, -4.3, 10.9)), G7 + V((1.9, 4.5, 3.0)), 32)
# S7b: MAIN on the call, front-left, push in (the phone hand stays below the frame)
for f, d in ((1406, 1.02), (1490, 0.93), (1575, 0.86)):
    h = headp(MRIG, f); dirv = fwd_of(ROT_B + 18); ck('7b', f, h + dirv * d + V((0, 0, 0.06)), h + V((0, 0, -0.03)), 35)
# S8: drone POV straight down, rising, brackets close (f1580), shutter flash (f1626)
ck('8', 1576, G7 + V((-0.6, 0.15, 4.8)), G7 + V((-0.6, 0.151, 0)), 35); ck('8', 1647, G7 + V((-0.35, 0.40, 6.3)), G7 + V((-0.35, 0.401, 0)), 35)
# S8b: the daughter reacting (front of her face; she turns to her father, laughs), push in
WF = -142.0
for f, d in ((1648, 0.98), (1716, 0.86), (1786, 0.76)):
    h = headp(WRIG, f); dirv = fwd_of(WF - 14); ck('8b', f, h + dirv * d + V((0, 0, -0.05)), h + V((0, 0, -0.07)), 35)

for s, (a, b) in NEW.items():
    ks = sorted(K[s], key=lambda k: k[0]); fs = [k[0] for k in ks]
    if fs[0] > a: ks.insert(0, (a,) + ks[0][1:]); fs.insert(0, a)
    if fs[-1] < b: ks.append((b,) + ks[-1][1:]); fs.append(b)
    fl = [pchip(fs, [k[1][i] for k in ks]) for i in range(3)]; ft = [pchip(fs, [k[2][i] for k in ks]) for i in range(3)]
    fn = pchip(fs, [k[3] for k in ks]); prev = None
    sc.frame_set(a - 1 if a > 1 else 1); prev = CAM.rotation_quaternion.copy() if a > 1 else None
    for f in range(a, b + 1):
        loc = V([g(f) for g in fl]); tgt = V([g(f) for g in ft]); q = look_quat(loc, tgt)
        if prev is not None and prev.dot(q) < 0: q.negate()
        prev = q
        CAM.location = loc; CAM.rotation_quaternion = q; cd.lens = fn(f); cd.dof.focus_distance = (tgt - loc).length
        CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_quaternion', frame=f); cd.keyframe_insert('lens', frame=f)
        cd.dof.keyframe_insert('focus_distance', frame=f)
cuts = {b for (a, b) in NEW.values()}
for idb in (CAM, cd):
    for fc in iter_fcurves(idb.animation_data.action):
        for k in fc.keyframe_points:
            x = int(round(k.co.x))
            if any(a <= x <= b for (a, b) in NEW.values()):
                k.interpolation = 'CONSTANT' if x in cuts else 'LINEAR'
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('V202 PATCHED', OUT)
