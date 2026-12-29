"""v15 patch (ESC-005_v205), director full audit (Dec 28). Applied after fix_v13.py + fix_v14.py on pack v12.
1 MAIN's tee: plain yellow, no print (logo mix bypassed).
2 in-scene logos: tower-base plaque plain dark grey (no DA KRAS FILMS box/sign).
4 no giant MAIN on the Earth: during both globe stretches (f824-998, f2764-3376) MAIN stays in the terminal (all his
  rig/IK curves held at a terminal pose); the globe shots show the queue ribbon / route lines with no person; the
  intercuts are MAIN reacting in the terminal (<= 2 s each), 55 mm, head + face reactions.
5 generations in 3D: gen_figures.py (pregnant WOMAN, children, grown children with their own children, by stands 1-6),
  each group's own outline glowing neon while the VO names it.
6 the flat '2,500,000 KM' counter removed.
7 static: f1546-1645 camera arcs round MAIN; finale f3377-3647 arcs and pushes in onto MAIN.
+ checklist: close-ups at 55 mm (no wide-lens faces); the two duplicate walkers' broken skin/hair material copies
  (rendered white, mannequin-like) replaced by the working ones.
blender -b v12.blend --python fix_v13.py --python fix_v14.py --python fix_v15.py -- OUT.blend"""
import bpy, sys, math, os
from mathutils import Vector, Matrix, Quaternion
sc = bpy.context.scene; cam = sc.camera; R = bpy.data.objects['Main_Rig']
def fcs(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    a = ad.action
    try: return list(a.fcurves)
    except Exception: pass
    out = []
    for l in a.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out
# ---- 1, 2, 6
nt = bpy.data.materials['Main_Shirt'].node_tree; N = nt.nodes
nt.links.new(N['ShirtSwap'].outputs['Colour'], N['Principled BSDF'].inputs['Base Color'])
grey = bpy.data.materials['DarkGrey']
for n in ('LogoPlaque', 'LogoPlaqueBack'):
    o = bpy.data.objects[n]
    for s in o.material_slots: s.material = grey
for o in bpy.data.objects:
    if o.name.startswith('Odo_'):
        if o.animation_data: o.animation_data_clear()
        o.hide_render = True; o.hide_viewport = True
# walkers' broken material copies
nw = 0
for rn in ('Woman_Rig.001', 'Second_Rig.001'):
    for c in bpy.data.objects[rn].children_recursive:
        for s in getattr(c, 'material_slots', []):
            m = s.material
            if s.link == 'OBJECT' and m and m.name.endswith('.002') and 'Shirt' not in m.name:
                alt = bpy.data.materials.get(m.name[:-4] + '.001')
                if alt: s.material = alt; nw += 1
print('V15 walker slots fixed', nw)
# ---- generic curve hold: value v_fn(curve) inside [a, b]; outside untouched except the two boundary keys
def hold_curve(c, a, b, val):
    va, vb = c.evaluate(a - 1), c.evaluate(b + 1)
    prev = [k for k in c.keyframe_points if k.co.x <= b + 1]
    after_interp = prev[-1].interpolation if prev else 'BEZIER'
    idx = [i for i, k in enumerate(c.keyframe_points) if a - 1 <= k.co.x <= b + 1]
    for i in sorted(idx, reverse=True): c.keyframe_points.remove(c.keyframe_points[i], fast=True)
    for f, v, it in ((a - 1, va, 'CONSTANT'), (a, val, 'LINEAR'), (b, val, 'LINEAR'), (b + 1, vb, after_interp)):
        k = c.keyframe_points.insert(f, v, options={'FAST'}); k.interpolation = it
    c.update()
MAIN_OBJS = ['MAIN_ROOT', 'Main_Rig', 'FootIK_L', 'FootIK_R', 'IK_L', 'IK_R', 'KneePole_L', 'KneePole_R', 'Pole_L', 'Pole_R']
def hold_main(a, b, ref):
    n = 0
    for nm in MAIN_OBJS:
        for c in fcs(bpy.data.objects[nm]):
            hold_curve(c, a, b, c.evaluate(ref)); n += 1
    print('V15 MAIN held', a, b, 'ref', ref, 'curves', n)
def arm_ik(f):
    sc.frame_set(f)
    return sum(pb.constraints['IK'].influence for pb in (R.pose.bones['mixamorig:LeftForeArm'], R.pose.bones['mixamorig:RightForeArm']))
refA = min(range(640, 792, 2), key=lambda f: (arm_ik(f), abs(f - 760)))
hold_main(824, 998, refA)
hold_main(2764, 3376, refA)   # same terminal spot by the queue rope (the finale spot is too close to the front wall)
# head reactions in the terminal close-ups (additive to the held head pose)
HB = 'pose.bones["mixamorig:Head"].rotation_quaternion'
hc = sorted([c for c in fcs(R) if c.data_path == HB], key=lambda c: c.array_index)
def head_moves(s, e, yaw=9, pitch=-6):
    if len(hc) != 4: return
    for t, y, p in ((0.0, 0, 0), (0.35, yaw, pitch), (0.7, -yaw * 0.6, -pitch * 0.5), (1.0, 0, 0)):
        f = round(s + (e - s) * t); q0 = Quaternion([c.evaluate(f) for c in hc])
        q = q0 @ Quaternion((0, 1, 0), math.radians(y)) @ Quaternion((1, 0, 0), math.radians(p))
        for i, c in enumerate(hc):
            k = c.keyframe_points.insert(f, q[i], options={'FAST'}); k.interpolation = 'BEZIER'
    for c in hc: c.update()
# ---- camera shots on the CamHold rig
hold = bpy.data.objects['CamHold']; con = cam.constraints['HoldShot']
def head(f): sc.frame_set(f); return R.matrix_world @ R.pose.bones['mixamorig:Head'].head
def orig(f):
    m = con.mute; con.mute = True; sc.frame_set(f); M = cam.matrix_world.copy(); con.mute = m; return M
def look(pos, tgt): return Matrix.Translation(pos) @ (tgt - pos).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def hdir(v): return Vector((v.x, v.y, 0)).normalized()
def rot(v, deg):
    a = math.radians(deg); return Vector((v.x * math.cos(a) - v.y * math.sin(a), v.x * math.sin(a) + v.y * math.cos(a), 0))
mats = {}
def facing(f):                                # MAIN's own facing (head bone local +Z = forward on these Mixamo rigs)
    sc.frame_set(f); pb = R.pose.bones['mixamorig:Head']
    return hdir((R.matrix_world.to_3x3() @ pb.matrix.to_3x3()).col[2] * float(os.environ.get('FACE_SIGN', '1')))
dirA = facing(refA); dirB = dirA
CU = [(741, 791, dirA, -10), (920, 998, dirA, 25), (2791, 2858, dirB, 50), (2859, 2950, dirB, 5), (2990, 3060, dirB, 30),
      (3146, 3214, dirB, -20), (3271, 3305, dirB, 15)]
for s, e, d, orb in CU:
    for f in range(s, e + 1):
        t = (f - s) / max(1, e - s); h = head(f); dr = rot(d, orb + 8 * t)
        mats[f] = look(h + dr * (2.9 - 0.35 * ease(t)) + Vector((0, 0, 0.05)), h - Vector((0, 0, 0.18)))
    head_moves(s, e, yaw=9 if orb >= 0 else -9)
# S13: front-on beat -> slow arc + push and back (eases out to the original camera at f1646)
for f in range(1546, 1646):
    t = math.sin(math.pi * (f - 1546) / 100); O = orig(f); h = head(f); op = O.translation   # 0 -> 1 -> 0: no snap at either end
    fwd = -O.col[2].xyz.normalized(); tgt = op + fwd * (h - op).length
    off = rot(op - h, 24 * t); off = Vector((off.x, off.y, (op - h).z)) * (1 - 0.18 * t)
    mats[f] = look(h + off, h + rot(tgt - h, 24 * t))
# S9: finale -> arc + push onto MAIN
for f in range(3377, 3648):
    t = ease((f - 3377) / 170); O = orig(3377); h = head(f); op = O.translation
    fwd = -O.col[2].xyz.normalized(); tgt0 = op + fwd * (h - op).length
    r0 = op - h; ang = 32 * t + 6 * max(0, (f - 3547) / 100)
    pv = rot(r0, ang); pz = r0.z * (1 - 0.5 * t) + 0.1 * t
    dist = (Vector((r0.x, r0.y, 0)).length) * (1 - t) + 2.6 * t
    p = h + pv.normalized() * dist + Vector((0, 0, pz))
    mats[f] = look(p, tgt0.lerp(h - Vector((0, 0, 0.25)), t))
for f, M in sorted(mats.items()):
    hold.matrix_world = M; hold.keyframe_insert('location', frame=f); hold.keyframe_insert('rotation_euler', frame=f)
con.influence = 1.0; con.keyframe_insert('influence', frame=1546)
con.influence = 0.0; con.keyframe_insert('influence', frame=1646)
for c in fcs(hold):
    for k in c.keyframe_points: k.interpolation = 'CONSTANT'
    c.update()
# 55 mm in the close-ups
lc = [c for c in fcs(cam.data) if c.data_path == 'lens']
if not lc:
    cam.data.keyframe_insert('lens', frame=1); lc = [c for c in fcs(cam.data) if c.data_path == 'lens']
for s, e, _, _ in CU: hold_curve(lc[0], s, e, 55.0)
# finale push-in on the lens too (the film's lens there is 22-28 mm, which kept MAIN small): 30 -> 50 mm
c = lc[0]
for i in sorted([i for i, k in enumerate(c.keyframe_points) if 3377 <= k.co.x <= 3647], reverse=True): c.keyframe_points.remove(c.keyframe_points[i], fast=True)
for f, v in ((3377, 30.0), (3560, 50.0), (3647, 50.0)):
    k = c.keyframe_points.insert(f, v, options={'FAST'}); k.interpolation = 'BEZIER'
c.update()
print('V15 shots', len(mats))
# soft key light that rides with the camera, on only in the terminal close-ups (faces were dull against the windows)
kl = bpy.data.lights.new('CUKey', 'AREA'); kl.shape = 'DISK'; kl.size = 1.2; kl.energy = 0.0; kl.color = (1.0, 0.95, 0.88)
ko = bpy.data.objects.new('CUKey', kl); sc.collection.objects.link(ko); ko.parent = cam
ko.location = (-0.6, 0.5, 0.2); ko.rotation_euler = (0, math.radians(-12), 0)
kl.keyframe_insert('energy', frame=1)
for s_, e_, _, _ in CU:
    kl.energy = 0.0; kl.keyframe_insert('energy', frame=s_ - 1); kl.energy = 70.0; kl.keyframe_insert('energy', frame=s_)
    kl.keyframe_insert('energy', frame=e_); kl.energy = 0.0; kl.keyframe_insert('energy', frame=e_ + 1)
for c in fcs(kl):
    for k in c.keyframe_points: k.interpolation = 'CONSTANT'
# ---- 5 generations
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gen_figures.py')).read())
sc.frame_set(1)
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
if argv and argv[0].endswith('.blend'):
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=argv[0], compress=True); print('SAVED', argv[0])
