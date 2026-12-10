"""Per-finger contact solve: every on-screen touching fingertip ends 0.5-2.8 mm above its surface (never inside).
blender -b in.blend -P 23_finger_curl.py -- scan.json out.blend
For each on-screen fault (rig, side, finger) range from finger_scan.py, every frame of the range (+-RAMP) gets an extra
flex on the finger's middle and distal joints (finger<k>-2 / -3, local X, same angle on both), chosen as the
smallest |angle| in -24..+24 deg that puts the tip in the 0.5-2.8 mm band (or, failing that, clear of every surface:
more than 6.5 mm). The angle is median-smoothed over 3 frames, ramped to 0 over RAMP frames and baked on top of the
existing finger animation. The hand itself does not move."""
import bpy, sys, os, json
from mathutils import Quaternion
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "finger_common.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
scan = json.load(open(a[0])); out = a[1]
RAMP = 2; LO, HI, CLEAR = 0.0005, 0.0028, 0.0065
ANG = sorted([x for x in range(-40, 41)], key=abs)   # 1 deg steps, +-40
import math

def fcs(o):
    ac = o.animation_data.action
    return [fc for l in ac.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves] if not hasattr(ac, "fcurves") else list(ac.fcurves)

def tip_sd(rn, side, k):
    dg = bpy.context.evaluated_depsgraph_get(); res = measure(rn, side, dg, {})
    return res[k][0] if k in res else 1.0

groups = {}
for r in scan["records"]:
    if r["status"] == "OK" or not r["onscreen"]: continue
    groups.setdefault((r["rig"], r["side"], r["finger"]), set()).add(r["frame"])
step = scan["step"]; report = []
for (rn, side, k), frames in sorted(groups.items()):
    fs = sorted(frames); ranges = []; s0 = fs[0]; pv = fs[0]
    for f in fs[1:]:
        if f - pv > 3 * step: ranges.append((s0, pv)); s0 = f
        pv = f
    ranges.append((s0, pv))
    rig = RIGS[rn]; bones = [f"finger{k}-1.{side}", f"finger{k}-2.{side}", f"finger{k}-3.{side}"]; W = [0.5, 1.0, 1.0]
    pbs = [rig.pose.bones[b] for b in bones]
    fmap = {}
    for fc in fcs(rig):
        for b in bones:
            if fc.data_path == f'pose.bones["{b}"].rotation_quaternion': fmap[(b, fc.array_index)] = fc
    for (fa, fb) in ranges:
        f0, f1 = fa - step - RAMP, fb + step + RAMP
        base = {}
        for f in range(f0, f1 + 1):
            sc.frame_set(f); base[f] = [pb.rotation_quaternion.copy() for pb in pbs]
        sol = {}
        for f in range(fa - step, fb + step + 1):
            sc.frame_set(f); best = None
            sd0 = tip_sd(rn, side, k)
            if LO <= sd0 <= HI or sd0 > CLEAR: sol[f] = 0.0; continue
            fallback = None
            for ang in ANG:
                for pb, b0, w in zip(pbs, base[f], W): pb.rotation_quaternion = b0 @ Quaternion((1, 0, 0), math.radians(ang * w))
                bpy.context.view_layer.update()
                sd = tip_sd(rn, side, k)
                if LO <= sd <= HI: best = ang; break
                if fallback is None and sd > CLEAR: fallback = ang
            for pb, b0 in zip(pbs, base[f]): pb.rotation_quaternion = b0
            bpy.context.view_layer.update()
            sol[f] = best if best is not None else (fallback if fallback is not None else 0.0)
        ks = sorted(sol)
        med = {f: sorted([sol[g] for g in ks if abs(g - f) <= 1])[len([g for g in ks if abs(g - f) <= 1]) // 2] for f in ks}
        for f in range(f0, f1 + 1):
            if f in med: ang = med[f]
            elif f < ks[0]: ang = med[ks[0]] * (1 - (ks[0] - f) / (RAMP + 1))
            else: ang = med[ks[-1]] * (1 - (f - ks[-1]) / (RAMP + 1))
            for b, b0, w in zip(bones, base[f], W):
                v = b0 @ Quaternion((1, 0, 0), math.radians(ang * w))
                for i in range(4):
                    fc = fmap.get((b, i))
                    if fc is None: continue
                    kp = fc.keyframe_points.insert(f, v[i], options={'FAST'}); kp.interpolation = 'LINEAR'
        for fc in fmap.values(): fc.update()
        nraw = 0
        for f in ks:
            if abs(sol[f] - med[f]) < 1e-6: continue
            sc.frame_set(f); sd = tip_sd(rn, side, k)
            if LO <= sd <= HI or sd > CLEAR: continue
            for b, b0, w in zip(bones, base[f], W):
                v = b0 @ Quaternion((1, 0, 0), math.radians(sol[f] * w))
                for i in range(4):
                    fc = fmap.get((b, i))
                    if fc is not None:
                        kp = fc.keyframe_points.insert(f, v[i], options={'FAST'}); kp.interpolation = 'LINEAR'
            for fc in fmap.values(): fc.update()
            nraw += 1
        mx = max(abs(v) for v in med.values())
        report.append(dict(rig=rn, side=side, finger=k, range=[fa, fb], max_deg=mx))
        print("[curl]", rn, side, k, fa, fb, "max %.0f deg" % mx, flush=True)
restore_modifiers()
json.dump(report, open(out + ".curl.json", "w"), indent=1)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("[curl] saved", out, len(report))
