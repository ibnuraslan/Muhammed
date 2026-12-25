"""Re-aim camera framings in a built/packed film (keys every frame, smoothstep between two set-ups, look-at target).
blender -b film.blend --python cam_patch.py -- OUT.blend PATCH.json
PATCH.json: [[f0, f1, [P0], [P1], [T0], [T1], lens0, lens1, fstop], ...]   (world coordinates, film frames in the final timeline)"""
import bpy, sys, json, math
from mathutils import Vector as V
sys.path.insert(0, __import__('os').path.dirname(__file__))
from hlib import iter_fcurves
a = sys.argv[sys.argv.index('--') + 1:]; OUT = a[0]; PATCH = json.load(open(a[1]))
cam = bpy.data.objects['FilmCam']; cd = cam.data
for f0, f1, P0, P1, T0, T1, L0, L1, FS in PATCH:
    for idb in (cam, cd, cd.dof):
        ad = idb.animation_data if hasattr(idb, 'animation_data') else None
    for fc in list(iter_fcurves(cam.animation_data.action)) + list(iter_fcurves(cd.animation_data.action)):
        for k in [k for k in fc.keyframe_points if f0 - 0.5 <= k.co.x <= f1 + 0.5][::-1]: fc.keyframe_points.remove(k)
    prev = None
    for f in range(f0, f1 + 1):
        t = (f - f0) / max(1, f1 - f0); t = t * t * (3 - 2 * t)
        loc = V(P0).lerp(V(P1), t); tgt = V(T0).lerp(V(T1), t)
        e = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
        if prev is not None: e.make_compatible(prev)
        prev = e
        cam.location = loc; cam.rotation_euler = e; cd.lens = L0 + (L1 - L0) * t
        cd.dof.focus_distance = (tgt - loc).length; cd.dof.aperture_fstop = FS
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
        cd.dof.keyframe_insert('focus_distance', frame=f); cd.dof.keyframe_insert('aperture_fstop', frame=f)
    for fc in list(iter_fcurves(cam.animation_data.action)) + list(iter_fcurves(cd.animation_data.action)):
        for k in fc.keyframe_points:
            if f0 <= k.co.x <= f1: k.interpolation = 'LINEAR'
            if abs(k.co.x - f1) < 0.01: k.interpolation = 'CONSTANT'
        fc.update()
    print('PATCHED', f0, f1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
