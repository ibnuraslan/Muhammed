"""v203: the grief insert (film 2726-2770) still read cartoonish at 109 mm: dead-frontal eye-level view + a heavy
expression (brows_sad 0.7, pressed lips vis_M 0.6). Orbit the camera rigidly around the head centre to a 3/4 view from
slightly above (head stays at the same place in frame), lens to LENS mm at the same image scale, and soften the
expression. blender -b v202.blend --python patch_insert_v203.py -- OUT.blend [YAW_DEG PITCH_DEG LENS]"""
import bpy, sys, math
from mathutils import Matrix, Quaternion, Vector
from bpy_extras import anim_utils
a = sys.argv[sys.argv.index('--') + 1:]; OUT = a[0]
YAW, PITCH, LENS = (float(a[1]), float(a[2]), float(a[3])) if len(a) > 3 else (25.0, 8.0, 85.0)
F0, F1 = 2726, 2770
SOFT = {'brows_sad': 0.55, 'vis_M': 0.25, 'sad': 0.75}          # multiply these shape-key values inside the shot
sc = bpy.context.scene; cam = sc.camera; arm = bpy.data.objects['Main_Rig']
hb = [b for b in arm.pose.bones if b.name.endswith('Head')][0]
def cbag(idb):
    ad = idb.animation_data; return anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
cf = {(f.data_path, f.array_index): f for f in cbag(cam).fcurves}
df = {f.data_path: f for f in cbag(cam.data).fcurves}
new = {}
for f in range(F0, F1 + 1):
    sc.frame_set(f)
    hc = arm.matrix_world @ ((hb.head + hb.tail) / 2)
    mw = cam.matrix_world.copy(); p = mw.translation.copy(); q = mw.to_quaternion()
    right = (q @ Vector((1, 0, 0))).normalized()
    R = Quaternion(Vector((0, 0, 1)), math.radians(YAW)) @ Quaternion(right, math.radians(PITCH))
    d = (p - hc); dist0 = d.length
    k = LENS / cam.data.lens                                    # keep the head's image size
    np_ = hc + (R @ d) * k; nq = R @ q
    new[f] = (np_, nq, LENS, df['dof.focus_distance'].evaluate(f) + dist0 * (k - 1))
for f, (np_, nq, L, FD) in new.items():
    for i in range(3): cf[('location', i)].keyframe_points.insert(f, np_[i], options={'FAST'})
    for i in range(4): cf[('rotation_quaternion', i)].keyframe_points.insert(f, nq[i], options={'FAST'})
    df['lens'].keyframe_points.insert(f, L, options={'FAST'}); df['dof.focus_distance'].keyframe_points.insert(f, FD, options={'FAST'})
for fc in list(cf.values()) + [df['lens'], df['dof.focus_distance']]:
    v0 = fc.evaluate(F0)
    for kp in fc.keyframe_points:
        if F0 - 1 < kp.co.x < F0: kp.co.y = kp.handle_left.y = kp.handle_right.y = v0      # cut-hold sub-frame key
        if F0 <= kp.co.x <= F1 or F0 - 1 < kp.co.x < F0: kp.interpolation = 'CONSTANT' if kp.co.x == F1 else 'LINEAR'
    fc.update()
body = bpy.data.objects['Main_Body']; sk = body.data.shape_keys
for fc in cbag(sk).fcurves:
    nm = fc.data_path.split('"')[1] if '"' in fc.data_path else ''
    if nm in SOFT:
        for kp in fc.keyframe_points:
            if F0 - 2 <= kp.co.x <= F1 + 2:
                kp.co.y *= SOFT[nm]; kp.handle_left.y *= SOFT[nm]; kp.handle_right.y *= SOFT[nm]
        fc.update(); print('SOFT', nm)
for f in (F0, 2748, F1):
    sc.frame_set(f); hc = arm.matrix_world @ ((hb.head + hb.tail) / 2)
    d = cam.matrix_world.translation - hc
    print('CHK', f, 'dist %.2f elev %.0f lens %.0f' % (d.length, math.degrees(math.asin(d.z / d.length)), cam.data.lens),
          [(k.name, round(k.value, 2)) for k in sk.key_blocks if k.name in SOFT])
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print('SAVED', OUT)
