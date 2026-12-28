"""Build v14 patch, applied to the retimed package (frames = film/VO frames).
blender -b IN.blend --python patch_mother_walk.py -- OUT.blend

Fixes found by watching range 4 (v12/v13):
  1. The childhood door (1.16 m leaf, opens inward f2583-2640) swept THROUGH the mother: she stood 0.83 m from the hinge.
     She now waits 1.53 m from the hinge, deeper in the hall, clear of the leaf arc (+0.28 m body radius).
  2. She glided onto the porch with no leg motion, and early (during "and his mother"). She now walks three real steps
     (hip/knee/foot cycle, body bob, counter arm swing) from f2690, through MAIN's insert, crossing the threshold on
     "steps outside" (f2783-2823) and stopping on her old porch mark at f2800, so all later framing is unchanged.
  3. The warm hall-glow card (1.1 m inside) would hide her at the new spot: moved behind her (1.95 m; back wall 3.95 m).
  4. MAIN's grief insert: tighter lens (42 mm), aimed at the nose (the collar hole under his chin read as a floating head).
"""
import bpy, sys, math
from mathutils import Vector as V, Euler
from bpy_extras import anim_utils
OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
P = 'mixamorig:'
wr = bpy.data.objects['Woman_ROOT']; rig = bpy.data.objects['Woman_Rig']
YAW = 0.617; EX = V((math.cos(YAW), math.sin(YAW), 0)); EY = V((-math.sin(YAW), math.cos(YAW), 0))
HINGE = V((1.07, 0.92, 0.0))
Z0 = 1.40
START = HINGE + EX * -1.40 + EY * 0.62; START.z = Z0          # 1.53 m from the hinge (leaf 1.16 m + 0.28 m clearance)
F_WAIT, F_ARRIVE = 2690, 2800
CONTACTS = [F_WAIT + round(i * (F_ARRIVE - F_WAIT) / 3) for i in range(4)]   # 2690, 2727, 2763, 2800


def cbag(ob):
    ad = ob.animation_data
    return anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)


def drop(c, lo, hi):
    for i in reversed(range(len(c.keyframe_points))):
        if lo < c.keyframe_points[i].co.x < hi: c.keyframe_points.remove(c.keyframe_points[i])


def fc(ob, path, idx):
    cb = cbag(ob)
    c = cb.fcurves.find(path, index=idx)
    return c if c else cb.fcurves.new(path, index=idx)


# ---------------------------------------------------------------- root path
sc.frame_set(F_ARRIVE); END = V([fc(wr, 'location', i).evaluate(2695.6) for i in range(3)])
for i in range(3):
    c = fc(wr, 'location', i)
    drop(c, 2540, 3000)
    c.keyframe_points.insert(2540.7, START[i]); c.keyframe_points.insert(F_WAIT, START[i])
    if i == 2:   # bob: low at each contact, high at each passing
        for j in range(3):
            c.keyframe_points.insert(CONTACTS[j] + (CONTACTS[j + 1] - CONTACTS[j]) / 2, Z0 + 0.012)
            if j: c.keyframe_points.insert(CONTACTS[j], Z0 - 0.006)
        c.keyframe_points.insert(F_ARRIVE, Z0)
    else:        # constant-speed walk with a short ease at both ends
        for j, fr in enumerate(CONTACTS[1:-1], 1):
            c.keyframe_points.insert(fr, START[i] + (END[i] - START[i]) * j / 3)
        c.keyframe_points.insert(F_ARRIVE, END[i])
    for k in c.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
    c.update()
print('ROOT start', tuple(round(v, 2) for v in START), 'end', tuple(round(v, 2) for v in END),
      'hinge dist %.2f' % (V((START.x, START.y)) - HINGE.xy).length)

# ---------------------------------------------------------------- leg sign check (+X on UpLeg must swing the foot forward)
sc.frame_set(F_WAIT)
pb = rig.pose.bones[P + 'LeftUpLeg']; pb.rotation_mode = 'QUATERNION'; q0 = pb.rotation_quaternion.copy()
foot = rig.pose.bones[P + 'LeftFoot']
bpy.context.view_layer.update(); a = (rig.matrix_world @ foot.head).copy()
pb.rotation_quaternion = Euler((math.radians(30), 0, 0)).to_quaternion(); bpy.context.view_layer.update()
b = (rig.matrix_world @ foot.head).copy(); pb.rotation_quaternion = q0
SG = 1.0 if (b - a).dot(EX) > 0 else -1.0
pb2 = rig.pose.bones[P + 'LeftLeg']; pb2.rotation_mode = 'QUATERNION'; q1 = pb2.rotation_quaternion.copy()
pb2.rotation_quaternion = Euler((math.radians(-40), 0, 0)).to_quaternion(); bpy.context.view_layer.update()
c_ = (rig.matrix_world @ foot.head).copy(); pb2.rotation_quaternion = q1
KS = 1.0 if (c_ - a).dot(EX) < 0 else -1.0     # knee bend must carry the foot backward
print('LEG SIGNS hip', SG, 'knee', KS, 'foot fwd %.3f' % (b - a).dot(EX), 'knee back %.3f' % (c_ - a).dot(EX))


def legkey(f, side, hip, knee, ank):
    for bn, x in (('UpLeg', hip * SG), ('Leg', knee * KS), ('Foot', ank * SG)):
        p = rig.pose.bones[P + side + bn]; p.rotation_mode = 'QUATERNION'
        p.rotation_quaternion = Euler((math.radians(x), 0, 0)).to_quaternion()
        p.keyframe_insert('rotation_quaternion', frame=f)


NEUTRAL = (0, 0, 0)
for side in ('Left', 'Right'):
    legkey(1, side, *NEUTRAL); legkey(F_WAIT, side, *NEUTRAL)
# step j: swing leg = Right for j=0,2 (her right foot leads), Left for j=1
for j in range(3):
    f0, f1 = CONTACTS[j], CONTACTS[j + 1]; mid = (f0 + f1) / 2
    sw, st = ('Right', 'Left') if j % 2 == 0 else ('Left', 'Right')
    legkey(round(f0 + (f1 - f0) * 0.18), sw, -14, -18, -10)   # toe-off
    legkey(round(f0 + (f1 - f0) * 0.18), st, 8, -4, 0)
    legkey(round(mid), sw, 16, -42, 6)                         # passing: knee lifted
    legkey(round(mid), st, -2, -3, 0)
    if j < 2:
        legkey(f1, sw, 18, -4, -6)                             # heel contact
        legkey(f1, st, -16, -8, 8)
legkey(F_ARRIVE, 'Right', 6, -4, -2); legkey(F_ARRIVE, 'Left', -6, -6, 4)
for side in ('Left', 'Right'): legkey(F_ARRIVE + 16, side, *NEUTRAL)       # settle, weight on both feet
# small pelvis rotation per step (spine keeps its acting keys)
for j, f in enumerate(CONTACTS):
    s = 1 if j % 2 == 0 else -1
    for bn, e in (('Hips', (0, 0, 3 * s * SG)),):
        p = rig.pose.bones[P + bn]; p.rotation_mode = 'QUATERNION'
        p.rotation_quaternion = Euler([math.radians(a) for a in e]).to_quaternion(); p.keyframe_insert('rotation_quaternion', frame=f)
for bn in ('Hips',):
    p = rig.pose.bones[P + bn]; p.rotation_quaternion = (1, 0, 0, 0)
    p.keyframe_insert('rotation_quaternion', frame=F_WAIT - 1); p.keyframe_insert('rotation_quaternion', frame=F_ARRIVE + 16)

# ---------------------------------------------------------------- arms: counter-swing through the IK targets (root space, +x = forward)
for s_, other in (('L', 'Right'), ('R', 'Left')):
    t = bpy.data.objects['Woman_IK_' + s_]; c = fc(t, 'location', 0)
    base = c.evaluate(F_WAIT)
    drop(c, F_WAIT, F_ARRIVE + 16)
    c.keyframe_points.insert(F_WAIT, base)
    for j in range(1, 3):    # at contact j the leg that just swung is forward -> the opposite arm forward
        leg_fwd = 'Right' if (j - 1) % 2 == 0 else 'Left'
        c.keyframe_points.insert(CONTACTS[j], base + (0.07 if leg_fwd == other else -0.05))
    c.keyframe_points.insert(F_ARRIVE + 16, base)
    for k in c.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
    c.update()

# ---------------------------------------------------------------- the warm hall-glow card stood at 1.1 m inside, in front of her
# new waiting spot (1.40 m): move it behind her, in front of the hall's back wall (found by raycast)
g = bpy.data.objects['HomeHallGlow']; hv = g.hide_viewport; g.hide_viewport = True; bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
o_ = HINGE + EY * 0.62 + V((0, 0, 2.5)) - EX * 0.2
p_ = o_.copy()
for _ in range(20):
    hit = sc.ray_cast(dg, p_, -EX, distance=6.0)
    if hit[0] and hit[4].name.startswith('Woman'): p_ = hit[1] - EX * 0.01; continue
    break
wall = (hit[1] - o_).dot(-EX) + 0.2 if hit[0] else 9.0
print('BACK WALL at local x -%.2f (%s)' % (wall, hit[4].name if hit[0] else 'none'))
g.hide_viewport = hv
gx = -min(1.95, wall - 0.06)
assert -gx > 1.40 + 0.30, 'no room behind her for the glow card'
cur = (g.matrix_world.translation - HINGE).dot(EX)
mw = g.matrix_world.copy(); mw.translation += EX * (gx - cur); g.matrix_world = mw
print('GLOW moved from local x %.2f to %.2f' % (cur, gx))

# ---------------------------------------------------------------- MAIN's grief insert (~2726-2772): the 30 mm lens at 0.48 m showed the
# collar ring's hole under his chin (a "floating head" read). Tighten to 42 mm and aim at the nose, so the face fills the frame.
cam = sc.camera; rigM = bpy.data.objects['Main_Rig']
cad = cam.animation_data; ccb = anim_utils.action_get_channelbag_for_slot(cad.action, cad.action_slot)
loc_c = [ccb.fcurves.find('location', index=i) for i in range(3)]
rm = cam.rotation_mode
rot_c = [ccb.fcurves.find('rotation_quaternion' if rm == 'QUATERNION' else 'rotation_euler', index=i) for i in range(4 if rm == 'QUATERNION' else 3)]
dcb = None
for ad_owner in (cam.data,):
    if ad_owner.animation_data and ad_owner.animation_data.action:
        dcb = anim_utils.action_get_channelbag_for_slot(ad_owner.animation_data.action, ad_owner.animation_data.action_slot)
lens_c = dcb.fcurves.find('lens') if dcb else None
times = sorted({round(k.co.x, 3) for k in rot_c[0].keyframe_points if 2716 <= k.co.x <= 2784})
n_ins = 0; prev_e = None
for t in times:
    sc.frame_set(int(t), subframe=t - int(t))
    c = V([fc_.evaluate(t) for fc_ in loc_c]); hd = rigM.matrix_world @ rigM.pose.bones[P + 'Head'].head
    if (c - hd).length > 1.0: continue
    q = (hd + V((0, 0, 0.075)) - c).to_track_quat('-Z', 'Y')
    if rm == 'QUATERNION': vals = list(q)
    else:
        e = q.to_euler(rm, prev_e) if prev_e else q.to_euler(rm); prev_e = e; vals = list(e)
    for fc_, v in zip(rot_c, vals):
        for k in fc_.keyframe_points:
            if abs(k.co.x - t) < 1e-3: k.co.y = v; k.handle_left.y = v; k.handle_right.y = v
    if lens_c:
        for k in lens_c.keyframe_points:
            if abs(k.co.x - t) < 1e-3: k.co.y = k.handle_left.y = k.handle_right.y = 42.0
    n_ins += 1
for fc_ in rot_c + ([lens_c] if lens_c else []): fc_.update()
print('INSERT keys re-aimed', n_ins, 'of', len(times), 'lens fcurve', bool(lens_c), 'rot mode', rm)

bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT)
