"""v13 patch on v12 (ESC-005_v203), after the director review of v202 (FAIL: character-less board/road shots, globe wide
held 2.8 s and 10 s, near-static finale wide). Shots are added on the CamHold rig (Copy Transforms, influence 1 only in
the window, every frame keyed), so frames outside the windows are unchanged:
  S1 f391-435    over-the-shoulder: MAIN in front of the 5,000,000,000+ board
  S2 f1373-1545  over-the-shoulder: MAIN looking up at the generations board
  S3 f793-823    MAIN close-up (f824-828: road hold, MAIN is already on the globe stage) in the hall reacting ("the queue would stretch"), cut from the road
  S4 f920-998    MAIN close-up on the globe ("million kilometers"), cut from the 1.5 s globe wide
  S5 f2501-2575  MAIN at the tail of the queue ("the person at the very back"), cut from the road
  S6 f2859-2950, S7 f3101-3173, S8 f3246-3305   MAIN close-ups on the globe between <= 1.7 s globe wides
  S10 f2791-2858, S11 f2990-3060, S12 f3174-3214: more MAIN close-ups so the globe wides are 27/40/30/40/31 frames
  S9 f3377-3647  finale: slow push-in from the wide onto MAIN for his closing point
Plus: MAIN's concourse->tail jump moved from f2549.5 to f2457 (he is off-screen at the concourse then) so he is at the
tail for S5; the woman's knee-pole stray tail key (f2544.7) removed; face reactions keyed in the close-ups.
blender -b IN --python fix_v13.py -- [OUT.blend]"""
import bpy, sys, math
from mathutils import Vector, Matrix
sc = bpy.context.scene; cam = sc.camera; R = bpy.data.objects['Main_Rig']; vl = bpy.context.view_layer
def fcs(o, data=False):
    a = (o.data if data else o).animation_data.action
    try: return list(a.fcurves)
    except Exception: pass
    out = []
    for l in a.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out
# ---- key fixes
for n in ('MAIN_ROOT', 'FootIK_L', 'FootIK_R', 'KneePole_L', 'KneePole_R'):
    o = bpy.data.objects[n]
    for c in fcs(o):
        for k in c.keyframe_points:
            if abs(k.co.x - 2549.5) < 0.6:
                dx = 2457.0 - k.co.x; k.co.x += dx; k.handle_left.x += dx; k.handle_right.x += dx
        c.update()
for n in ('KneePole_L.001', 'KneePole_R.001'):
    o = bpy.data.objects[n]
    for c in fcs(o):
        idx = [i for i, k in enumerate(c.keyframe_points) if 2544.4 <= k.co.x <= 2545.0]
        for i in sorted(idx, reverse=True): c.keyframe_points.remove(c.keyframe_points[i], fast=True)
        c.update()
# ---- helpers
hold = bpy.data.objects['CamHold']; con = cam.constraints['HoldShot']
def head(f):
    sc.frame_set(f); return R.matrix_world @ R.pose.bones['mixamorig:Head'].head
def orig(f):
    m = con.mute; con.mute = True; sc.frame_set(f); M = cam.matrix_world.copy(); con.mute = m; return M
def look(pos, tgt):
    q = (tgt - pos).to_track_quat('-Z', 'Y'); return Matrix.Translation(pos) @ q.to_matrix().to_4x4()
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def hdir(v): v = Vector((v.x, v.y, 0)); return v.normalized()
def rot(v, deg):
    a = math.radians(deg); return Vector((v.x * math.cos(a) - v.y * math.sin(a), v.x * math.sin(a) + v.y * math.cos(a), 0))
TOWER = Vector((-4.85, -1.56, 3.98))
mats = {}
def ots(f0, f1, tgt, d0, d1, side, up, w):
    for f in range(f0, f1 + 1):
        t = (f - f0) / max(1, f1 - f0); h = head(f); dr = hdir(h - tgt); sd = Vector((-dr.y, dr.x, 0))
        p = h + dr * (d0 + (d1 - d0) * ease(t)) + sd * side + Vector((0, 0, up))
        mats[f] = look(p, h.lerp(tgt, w))
def cu(f0, f1, ref, d0, d1, up, orbit=0.0, drop=0.12):
    dr = Vector((0, 0, 0))
    for g in range(ref[0], ref[1] + 1, 4): dr += hdir(orig(g).translation - head(g))
    dr = rot(dr.normalized(), orbit)
    for f in range(f0, f1 + 1):
        t = (f - f0) / max(1, f1 - f0); h = head(f)
        p = h + dr * (d0 + (d1 - d0) * ease(t)) + Vector((0, 0, up))
        mats[f] = look(p, h - Vector((0, 0, drop)))
ots(391, 435, TOWER, 2.1, 1.8, 0.35, 0.1, 0.42)                 # S1
ots(1373, 1545, TOWER, 2.4, 2.0, 0.6, 0.3, 0.42)                 # S2
cu(793, 828, (741, 751), 1.6, 1.35, 0.05)                        # S3
R823 = orig(823)                                                 # MAIN is moved to the globe stage at f824:
for f in range(824, 829): mats[f] = R823                         # f824-828 keep v12's road hold (f823 framing)
cu(920, 998, (900, 998), 1.8, 1.5, 0.12)                         # S4
cu(2859, 2950, (2859, 2950), 1.8, 1.5, 0.12, 0)                  # S6
cu(3101, 3173, (3101, 3173), 1.7, 1.45, 0.12, 35)                # S7
cu(2791, 2858, (2791, 2858), 2.2, 1.9, 0.15, -40)               # S10 globe wide 2764-2790 then MAIN
cu(2990, 3060, (2990, 3060), 1.9, 1.6, 0.12, 20)                 # S11 'SEVERAL' wide 2951-2989 then MAIN
cu(3174, 3214, (3174, 3214), 1.8, 1.55, 0.12, -20)               # S12 jet beat: wide 3215-3245 only
cu(3246, 3305, (3246, 3305), 1.7, 1.4, 0.10, -30)                # S8
# S5: MAIN at the tail, the WAIT board behind him
TB = bpy.data.objects['TailBoard'].matrix_world.translation.copy()
ref = orig(2577).translation
for f in range(2501, 2576):
    t = (f - 2501) / 74; h = head(f); dr = hdir(ref - h)
    p = h + dr * (2.3 - 0.4 * ease(t)) + Vector((0, 0, 0.25)); mats[f] = look(p, h.lerp(TB, 0.3) - Vector((0, 0, 0.1)))
# S9: finale push-in onto MAIN
h0 = head(3377); A = Vector((0.0, 0.0, 1.4))
for f in range(3377, 3648):
    t = ease((f - 3377) / (3600 - 3377)); O = orig(f); op = O.translation; od = -O.col[2].xyz.normalized(); h = head(f)
    ot = op + od * (h - op).length
    cp = h + hdir(op - h) * 2.0 + Vector((0, 0, 0.1))
    mats[f] = look(op.lerp(cp, t), ot.lerp(h.lerp(A, 0.2), t))
WINDOWS = [(391, 435), (793, 828), (920, 998), (1373, 1545), (2501, 2575), (2791, 2858), (2859, 2950), (2990, 3060), (3101, 3214), (3246, 3305), (3377, 3647)]
for f, M in sorted(mats.items()):
    hold.matrix_world = M; hold.keyframe_insert('location', frame=f); hold.keyframe_insert('rotation_euler', frame=f)
for a, b in WINDOWS:
    con.influence = 1.0; con.keyframe_insert('influence', frame=a)
    if b < sc.frame_end: con.influence = 0.0; con.keyframe_insert('influence', frame=b + 1)
con.influence = 1.0; con.keyframe_insert('influence', frame=829)   # keep v12's hold f829-838 (S3 ends at f828)
for c in fcs(hold) + [c for c in fcs(cam) if 'HoldShot' in c.data_path]:
    for k in c.keyframe_points: k.interpolation = 'CONSTANT'
    c.update()
# ---- face reactions in the close-ups
B = bpy.data.objects['Main_Body']; KB = B.data.shape_keys.key_blocks
EX = {'wow': {'surprised': 0.9, 'eyes_wide': 0.6, 'brows_up': 0.5, 'vis_O': 0.3},
      'amazed': {'eyes_wide': 0.7, 'brows_up': 0.6, 'smile': 0.3},
      'grin': {'happy': 0.8, 'smile': 0.4, 'brows_up': 0.3}}
REACT = [(797, 826, 'wow'), (924, 996, 'amazed'), (2505, 2573, 'wow'), (2863, 2948, 'amazed'), (3105, 3171, 'wow'), (3250, 3303, 'grin'), (2795, 2856, 'amazed'), (2994, 3058, 'grin'), (3178, 3212, 'amazed')]
skf = {c.data_path: c for c in fcs(B.data.shape_keys, False)} if B.data.shape_keys.animation_data else {}
for a, b, e in REACT:
    for name, v in EX[e].items():
        dp = f'key_blocks["{name}"].value'; c = skf.get(dp)
        if c:
            idx = [i for i, k in enumerate(c.keyframe_points) if a - 1 < k.co.x < b + 1]
            for i in sorted(idx, reverse=True): c.keyframe_points.remove(c.keyframe_points[i], fast=True)
        kb = KB[name]
        for f, val in ((a - 1, 0.0), (a + 8, v), (b - 8, v), (b + 1, 0.0)):
            kb.value = val; kb.keyframe_insert('value', frame=f)
sc.frame_set(1)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if argv and argv[0].endswith('.blend'):
    bpy.ops.wm.save_as_mainfile(filepath=argv[0], compress=True); print('SAVED', argv[0])
