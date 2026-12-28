"""v203 director-review fixes, applied to the packed v202 file:
1. CAR 19.9-21.9 s ('and when her husband drove her there'): the husband drives with the woman beside him. Both are seated in
   the cab (thighs forward, shins down, keyed only inside the car shot), riding with the car; tinted glass made see-through and the
   black window backing hidden; camera tracks alongside at window height (her near, him at the wheel behind her).
2. Recovery bed: the wave is removed. Her right hand stays resting on her body under her chin to the end.
3. Ending 44.4-46.5 s: a stronger slow push-in on her and MAIN under the 2 s end card.
blender -b WTF-015_v203_60fps.blend --python review_patch4_v203.py   (saves in place)"""
import bpy, math, sys
from mathutils import Vector as V, Matrix
sc = bpy.context.scene
FPS = 60
def F(t): return 1 + round(t * FPS)
def fcurves(a):
    if a is None: return []
    if hasattr(a, 'fcurves') and len(a.fcurves): return list(a.fcurves)
    out = []
    for l in a.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out
def ss(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def clear_keys(idb, f0, f1, pred=lambda fc: True):
    a = idb.animation_data.action if idb.animation_data else None
    for fc in fcurves(a):
        if not pred(fc): continue
        for k in [k for k in fc.keyframe_points if f0 <= k.co.x <= f1][::-1]:
            fc.keyframe_points.remove(k)
def const_keys(idb, frames):
    a = idb.animation_data.action if idb.animation_data else None
    for fc in fcurves(a):
        for k in fc.keyframe_points:
            if int(round(k.co.x)) in frames: k.interpolation = 'CONSTANT'

C0, C1 = F(19.9), F(21.9) - 1            # car shot frames 1195..1314 (hospital starts at 1315)
car = bpy.data.objects['CarRig']
def carx(f):
    sc.frame_set(f); return car.matrix_world.translation.x

# ---------------- 2. recovery: remove the wave (right hand IK target/pole stay at the resting key of F(43.3))
for n in ('W_IKT_R', 'W_IKP_R'):
    o = bpy.data.objects[n]
    for fc in fcurves(o.animation_data.action):
        ks = sorted(fc.keyframe_points, key=lambda k: k.co.x)
        rest = [k for k in ks if k.co.x <= F(43.3) + 0.5]
        if not rest: continue
        v = rest[-1].co.y
        for k in ks:
            if k.co.x > F(43.3) + 0.5:
                k.co.y = v; k.handle_left.y = v; k.handle_right.y = v

# ---------------- 1. car: seat both characters
SEATS = {  # rig, root, hip-joint target (relative to car origin x; absolute y, z), IK side targets
    'Woman_Rig': ('WOMAN_ROOT', V((0.42, -4.02, 1.80))),
    'Main_Rig': ('MAIN_ROOT.001', V((0.42, -2.42, 1.66))),
}
legs = ['mixamorig:LeftUpLeg', 'mixamorig:LeftLeg', 'mixamorig:RightUpLeg', 'mixamorig:RightLeg']
for rn, (rootn, hip) in SEATS.items():
    rig = bpy.data.objects[rn]; root = bpy.data.objects[rootn]
    sc.frame_set(C0 - 1); before = (root.location.copy(), root.rotation_euler.copy())
    sc.frame_set(C1 + 1); after = (root.location.copy(), root.rotation_euler.copy())
    # standing hip height in rig space (root at origin, rotation 0)
    clear_keys(root, C0 - 1, C1 + 1)
    root.rotation_euler = (0, 0, 0)
    root.location = (0, 0, 0)
    bpy.context.view_layer.update()
    sc.frame_set(C0)
    root.rotation_euler = (0, 0, 0); root.location = (0, 0, 0); bpy.context.view_layer.update()
    hipz = rig.pose.bones['mixamorig:Hips'].head.z
    hipx = rig.pose.bones['mixamorig:Hips'].head.x; hipy = rig.pose.bones['mixamorig:Hips'].head.y
    for f in range(C0, C1 + 1):
        cx = carx(f)
        root.location = (cx + hip.x - hipx, hip.y - hipy, hip.z - hipz); root.rotation_euler = (0, 0, 0)
        root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
    for f, (l, r) in ((C0 - 1, before), (C1 + 1, after)):
        root.location = l; root.rotation_euler = r
        root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
    for fc in fcurves(root.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    # seated legs: thigh rotated to point forward (+x), shin back to its standing (vertical) orientation
    act = rig.animation_data.action
    sc.frame_set(C0); bpy.context.view_layer.update()
    orig = {b: rig.pose.bones[b].matrix.copy() for b in legs}
    keep = {}
    for f in (C0 - 1, C1 + 1):
        sc.frame_set(f); keep[f] = {b: rig.pose.bones[b].rotation_quaternion.copy() for b in legs}
    clear_keys(rig, C0 - 1, C1 + 1, lambda fc: any(('"%s"' % b) in fc.data_path for b in legs))
    sc.frame_set(C0)
    Ry = Matrix.Rotation(math.radians(-88), 4, 'Y')
    for side in ('Left', 'Right'):
        up = rig.pose.bones['mixamorig:%sUpLeg' % side]; lo = rig.pose.bones['mixamorig:%sLeg' % side]
        m = orig[up.name]; t = m.translation.copy()
        nm = Ry @ Matrix.Translation(-t) @ m; nm.translation = t
        up.matrix = nm; bpy.context.view_layer.update()
        m2 = orig[lo.name].copy(); m2.translation = lo.matrix.translation.copy()
        lo.matrix = m2; bpy.context.view_layer.update()
    seated = {b: rig.pose.bones[b].rotation_quaternion.copy() for b in legs}
    for b in legs:
        pb = rig.pose.bones[b]
        for f, q in ((C0 - 1, keep[C0 - 1][b]), (C0, seated[b]), (C1, seated[b]), (C1 + 1, keep[C1 + 1][b])):
            pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=f)
    const_keys(rig, {C0 - 1, C1})

# her hands rest on her lap, riding with the car
def key_follow(name, rel, f0=C0, f1=C1):
    o = bpy.data.objects[name]
    sc.frame_set(f0 - 1); b = o.location.copy()
    sc.frame_set(f1 + 1); a = o.location.copy()
    clear_keys(o, f0 - 1, f1 + 1, lambda fc: fc.data_path == 'location')
    for f in range(f0, f1 + 1):
        o.location = (carx(f) + rel.x, rel.y, rel.z); o.keyframe_insert('location', frame=f)
    o.location = b; o.keyframe_insert('location', frame=f0 - 1)
    o.location = a; o.keyframe_insert('location', frame=f1 + 1)
    const_keys(o, {f0 - 1, f1})
key_follow('W_IKT_L', V((0.66, -3.88, 1.86)))
key_follow('W_IKT_R', V((0.66, -4.16, 1.86)))
key_follow('W_IKP_L', V((0.20, -3.55, 2.00)))
key_follow('W_IKP_R', V((0.20, -4.50, 2.00)))
# the husband's hands on the wheel (his arm IK is off elsewhere; switched on only in the car shot)
key_follow('M_IKT_L.001', V((0.98, -2.24, 2.16)))
key_follow('M_IKT_R.001', V((0.98, -2.60, 2.16)))
mrig = bpy.data.objects['Main_Rig']
for side in ('Left', 'Right'):
    con = [c for c in mrig.pose.bones['mixamorig:%sForeArm' % side].constraints if c.type == 'IK'][0]
    for f, v in ((C0 - 1, 0.0), (C0, 1.0), (C1, 1.0), (C1 + 1, 0.0)):
        con.influence = v; con.keyframe_insert('influence', frame=f)
const_keys(mrig, {C0 - 1, C1})

# see-through cab: tinted glass made light, the black window backing hidden
g = bpy.data.materials['glass'].node_tree.nodes['Principled BSDF']
g.inputs['Alpha'].default_value = 0.10
g.inputs['Base Color'].default_value = (0.55, 0.70, 0.75, 1.0)
for n in ('Cube.019_black_0',):
    o = bpy.data.objects[n]; o.hide_render = True; o.hide_viewport = True

# ---------------- camera
cam = sc.camera
aim = [c.target for c in cam.constraints if c.type == 'TRACK_TO'][0]
def put(f, cl, al, lens):
    cam.location = cl; cam.keyframe_insert('location', frame=f)
    aim.location = al; aim.keyframe_insert('location', frame=f)
    cam.data.lens = lens; cam.data.keyframe_insert('lens', frame=f)
# car: tracking two-shot through the passenger window (rides with the car, slowly drifting forward along the cab)
for f in range(C0, C1 + 1):
    u = ss((f - C0) / (C1 - C0)); cx = carx(f)
    put(f, V((cx + lerp(1.45, 1.25, u), -6.7, 2.45)), V((cx + 0.40, -3.3, 2.36)), lerp(34, 37, u))
# ending push-in 44.4-46.5
def shot(t0, t1, c0, c1, a0, a1, l0, l1, last=False):
    f0, f1 = F(t0), F(t1)
    for f in range(f0, f1 + (1 if last else 0)):
        u = ss((f - f0) / max(1, f1 - f0))
        put(f, c0.lerp(c1, u), a0.lerp(a1, u), lerp(l0, l1, u))
shot(44.40, 46.50, V((240.2, -2.40, 1.80)), V((239.8, -1.25, 1.62)), V((239.9, 1.2, 1.15)), V((239.78, 1.2, 1.18)), 24, 26, last=True)
for idb in (cam, aim, cam.data):
    for fc in fcurves(idb.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
if '--nosave' not in sys.argv:
    bpy.ops.wm.save_mainfile()
print('PATCHED4')
