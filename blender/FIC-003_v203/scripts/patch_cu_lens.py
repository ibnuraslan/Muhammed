"""v202: MAIN's helmet close-ups read squashed (camera 0.47-0.69 m from the face, 32-42 mm). Pull the camera back along
its own line to the head centre by K and multiply the lens by K: same framing of the head, natural portrait perspective.
blender -b IN.blend --python patch_cu_lens.py -- OUT.blend"""
import bpy, sys
from mathutils import Vector
OUT = sys.argv[sys.argv.index('--') + 1]
SHOTS = [(1521, 1581, 2.6), (1582, 1665, 2.2), (2726, 2770, 2.6)]
sc = bpy.context.scene; cam = sc.camera; arm = bpy.data.objects['Main_Rig']
hb = [b for b in arm.pose.bones if b.name.endswith('Head')][0]
def fcs(idb, path):
    from bpy_extras import anim_utils
    ad = idb.animation_data; cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    return {(f.data_path, f.array_index): f for f in cb.fcurves if f.data_path == path}
loc = fcs(cam, 'location'); lens = fcs(cam.data, 'lens'); foc = list(fcs(cam.data, 'dof.focus_distance').values())[0]
assert len(loc) == 3 and lens, (loc.keys(), lens.keys())
lf = list(lens.values())[0]
skip = {o for o in bpy.data.objects if o.name.startswith(('Main_', 'Suit_')) or (o.parent and o.parent.name == 'Main_Rig')}
new = {}
for f0, f1, K in SHOTS:
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        hc = arm.matrix_world @ ((hb.head + hb.tail) / 2)
        p = cam.matrix_world.translation.copy(); np_ = hc + (p - hc) * K
        # occluder check between the head and the new camera position (skip MAIN + suit)
        o, d = hc, (np_ - hc).normalized(); dist = (np_ - hc).length; hit = None
        dg = bpy.context.evaluated_depsgraph_get()
        while dist > 0.01:
            ok, loc_, n, i, ob, m = sc.ray_cast(dg, o, d, distance=dist)
            if not ok: break
            if ob.original not in skip and not ob.hide_render: hit = ob.name; break
            step = (loc_ - o).length + 0.002; o = o + d * step; dist -= step
        if hit and f in (f0, f1, (f0 + f1) // 2): print('OCCLUDER', f, hit)
        new[f] = (np_, lf.evaluate(f) * K, foc.evaluate(f) + (np_ - p).length)  # keep the focus on the same spot of the face
interp = {id(fc): {round(k.co.x): k.interpolation for k in fc.keyframe_points} for fc in list(loc.values()) + [lf, foc]}
for f, (np_, L, FD) in new.items():
    foc.keyframe_points.insert(f, FD, options={'FAST'})
    for i in range(3): loc[('location', i)].keyframe_points.insert(f, np_[i], options={'FAST'})
    lf.keyframe_points.insert(f, L, options={'FAST'})
for fc in list(loc.values()) + [lf, foc]:
    for k in fc.keyframe_points:   # restore the original interpolation (CONSTANT at cuts keeps motion blur off the cut)
        k.interpolation = interp[id(fc)].get(round(k.co.x), k.interpolation)
    # the retime holds motion blur off each cut with a sub-frame key just before the shot's first frame (f0-0.45):
    # move it with the shot, extrapolated from the shot's own first two frames
    for f0, f1, K in SHOTS:
        v0, v1 = fc.evaluate(f0), fc.evaluate(f0 + 1)
        for k in fc.keyframe_points:
            if f0 - 1 < k.co.x < f0:
                k.co.y = v0 - (f0 - k.co.x) * (v1 - v0); k.handle_left.y = k.handle_right.y = k.co.y
    fc.update()
print('DOF', cam.data.dof.use_dof, cam.data.dof.focus_object, cam.data.dof.aperture_fstop)
for f in (1521, 1581, 1600, 2740):
    sc.frame_set(f); hc = arm.matrix_world @ ((hb.head + hb.tail) / 2)
    print('CHK', f, 'dist %.2f' % (cam.matrix_world.translation - hc).length, 'lens %.1f' % cam.data.lens, 'focus %.2f' % cam.data.dof.focus_distance)
# props the pulled-back camera now looks through (not in the original framing): hide them only for those shots
def hide_for(ob, f0, f1):
    for o in [ob] + list(ob.children_recursive):
        prev = o.hide_render
        for f, v in ((f0 - 1, prev), (f0, True), (f1, True), (f1 + 1, prev)):
            o.hide_render = v; o.keyframe_insert('hide_render', frame=f)
        o.hide_render = prev
        print('HIDE', o.name, f0, f1)
hide_for(bpy.data.objects['Tag1979'], 1521, 1581)
hide_for(bpy.data.objects['Cube_3_6_Mat.3_0.005'], 2726, 2770)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED', OUT)
