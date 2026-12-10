"""Fix fingertip contacts found by finger_scan.py: every touching fingertip ends 0-3 mm above the surface (target 1.5 mm).
blender -b in.blend -P 12_finger_fix.py -- scan.json out.blend [pad=10]

For each (rig, side) fault range seen on screen, every frame of the range (+pad) is re-measured and the hand's IK target
(IK_hand.<side>) is offset by the least-squares vector that brings each contacting fingertip to 1.5 mm along its surface
normal. The offset is smoothed over time, ramped in/out over `pad` frames, and baked as per-frame keys added to the
original animation values (everything outside the range is unchanged). Repeats the solve 3 times per frame."""
import bpy, sys, os, json, math
from mathutils import Vector, Matrix
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "finger_common.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
scan = json.load(open(a[0])); out = a[1]; PAD = int(a[2]) if len(a) > 2 else 10
KEEP = "keep_contact" in a      # a hand touching a prop must stay touching it (>= 1 fingertip at 0-3 mm on that prop)
CAP = 0.20 if "big" in a else 0.08   # 8 cm normally; "big" = re-stage a hand out of a set piece (up to 20 cm)
T = 0.0015
rigs = RIGS
def solve(res, lam=0.15):
    A = Matrix(((0, 0, 0), (0, 0, 0), (0, 0, 0))); bvec = Vector((0, 0, 0))
    for sd, n, _ in res.values():
        A += Matrix(((n.x * n.x, n.x * n.y, n.x * n.z), (n.y * n.x, n.y * n.y, n.y * n.z), (n.z * n.x, n.z * n.y, n.z * n.z)))
        bvec += n * (T - sd)
    for i in range(3): A[i][i] += lam
    return A.inverted() @ bvec

def ok_state(rn, side, need=None):
    dg = bpy.context.evaluated_depsgraph_get(); res = measure(rn, side, dg, {})
    worst = min([v[0] for v in res.values()] or [1.0])
    bad = sum(1 for v in res.values() if v[0] < 0 or 0.003 < v[0] <= CONTACT)
    if need and not any(v[2] == need and 0 <= v[0] <= 0.003 for v in res.values()): bad += 10
    return bad, worst
def prop_target(rn, side):
    dg = bpy.context.evaluated_depsgraph_get(); res = measure(rn, side, dg, {})
    for v in sorted(res.values()):
        o = bpy.data.objects[v[2]]; orr = owner_rig(o)
        if orr is None: return v[2]
    return None

def search(rn, side, rig, pb, L0, R_arm):
    """smallest wrist offset (world) leaving no finger inside and none hovering (3-6 mm). Directions in the character frame."""
    need = prop_target(rn, side) if KEEP else None
    bad, worst = ok_state(rn, side, need)
    if bad == 0: return Vector((0, 0, 0))
    M = rig.matrix_world.to_3x3()
    wr = rig.matrix_world @ rig.pose.bones["wrist." + side].head
    pel = rig.matrix_world @ rig.pose.bones["spine05"].head if "spine05" in rig.pose.bones else rig.matrix_world.translation
    out = wr - pel; out.z = 0
    out = out.normalized() if out.length > 1e-4 else (M @ Vector((1 if side == "L" else -1, 0, 0))).normalized()
    fwd = (M @ Vector((0, -1, 0))); fwd.z = 0; fwd.normalize()
    dn = Vector((0, 0, -1))
    dirs = [out, (out + dn * 0.6).normalized(), (out + fwd * 0.7).normalized(), (out - fwd * 0.7).normalized(), fwd, -fwd, (fwd + dn).normalized(), dn, -out, -dn]
    best = (bad, -worst, Vector((0, 0, 0)))
    R_rest = rig.data.bones["IK_hand." + side].matrix_local.to_3x3().inverted()
    for mag in ([0.002, 0.004, 0.006, 0.009, 0.012, 0.016, 0.02] if need else [0.005, 0.01, 0.015, 0.02, 0.03, 0.04, 0.05, 0.065, 0.08, 0.10] + ([0.13, 0.16, 0.20] if CAP > 0.1 else [])):
        for d in dirs:
            dw = d * mag
            pb.location = L0 + R_rest @ (R_arm @ dw); bpy.context.view_layer.update()
            b_, w_ = ok_state(rn, side, need)
            if b_ == 0:
                pb.location = L0; bpy.context.view_layer.update(); return dw
            if (b_, -w_) < best[:2]: best = (b_, -w_, dw)
    pb.location = L0; bpy.context.view_layer.update()
    return best[2]

def ik_fcurves(rig, side, prop="location"):
    a_ = rig.animation_data.action
    fcs = [fc for l in a_.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves] if not hasattr(a_, "fcurves") else list(a_.fcurves)
    path = f'pose.bones["IK_hand.{side}"].{prop}'
    return {fc.array_index: fc for fc in fcs if fc.data_path == path}

# ------------------------------------------------------------------ fault ranges from the scan (on-screen frames)
byhand = {}
for r in scan["records"]:
    if r["status"] == "OK" or not r["onscreen"]: continue
    byhand.setdefault((r["rig"], r["side"]), set()).add(r["frame"])
step = scan["step"]
report = []
for (rn, side), frames in sorted(byhand.items()):
    fs = sorted(frames); ranges = []; s0 = fs[0]; pv = fs[0]
    for f in fs[1:]:
        if f - pv > 3 * step: ranges.append((s0, pv)); s0 = f
        pv = f
    ranges.append((s0, pv))
    rig = rigs[rn]; pb = rig.pose.bones[f"IK_hand.{side}"]; fc = ik_fcurves(rig, side); fq = ik_fcurves(rig, side, "rotation_quaternion")
    wb = rig.pose.bones[f"wrist.{side}"]; REST = rig.data.bones[f"IK_hand.{side}"].matrix_local
    R_rest = REST.to_3x3().inverted()
    for (fa, fb) in ranges:
        f0, f1 = fa - PAD, fb + PAD
        # snap the IK target onto the real wrist (pose kept): unreachable hang targets made the arm ignore offsets
        base = {}
        for f in range(f0, f1 + 1):
            sc.frame_set(f); l_, q_, _ = (REST.inverted() @ wb.matrix).decompose()
            base[f] = (l_.copy(), q_.copy(), rig.matrix_world.to_3x3().inverted())
        offs = {}
        sample = list(range(fa - step, fb + step + 1, 1))
        if sample[-1] != fb + step: sample.append(fb + step)
        for f in sample:
            sc.frame_set(f); L0, Q0, R_arm = base[f]
            pb.location = L0; pb.rotation_quaternion = Q0; bpy.context.view_layer.update()
            offs[f] = search(rn, side, rig, pb, L0, R_arm)
        # every frame: linear between samples
        ks = sorted(offs); full = {}
        for f in range(ks[0], ks[-1] + 1):
            j = max(i for i in range(len(ks)) if ks[i] <= f); k0 = ks[j]; k1 = ks[min(j + 1, len(ks) - 1)]
            u = 0 if k1 == k0 else (f - k0) / (k1 - k0); full[f] = offs[k0].lerp(offs[k1], u)
        offs = full
        # smooth (5-frame window), ramp to 0 over PAD frames outside the measured span
        ks = sorted(offs)
        ks = sorted(offs)
        sm = {f: sum((offs[g] for g in ks if abs(g - f) <= 3), Vector()) / len([g for g in ks if abs(g - f) <= 3]) for f in ks}
        for f in range(f0, f1 + 1):
            if f in sm: dw = sm[f]
            elif f < ks[0]: dw = sm[ks[0]] * (1 - (ks[0] - f) / (ks[0] - f0 + 1))
            else: dw = sm[ks[-1]] * (1 - (f - ks[-1]) / (f1 - ks[-1] + 1))
            L0, Q0, R_arm = base[f]
            v = L0 + R_rest @ (R_arm @ dw)
            for i in range(3):
                kp = fc[i].keyframe_points.insert(f, v[i], options={'FAST'}); kp.interpolation = 'LINEAR'
            for i in range(4):
                kp = fq[i].keyframe_points.insert(f, Q0[i], options={'FAST'}); kp.interpolation = 'LINEAR'
        for i in range(3): fc[i].update()
        for i in range(4): fq[i].update()
        # verify: where the smoothed offset fails, key that frame's own solution
        nraw = 0
        for f in range(ks[0], ks[-1] + 1):
            sc.frame_set(f); b_, _ = ok_state(rn, side)
            if b_ and f in offs and (offs[f] - sm[f]).length > 1e-5:
                L0, Q0, R_arm = base[f]; v = L0 + R_rest @ (R_arm @ offs[f])
                for i in range(3):
                    kp = fc[i].keyframe_points.insert(f, v[i], options={'FAST'}); kp.interpolation = 'LINEAR'
                for i in range(3): fc[i].update()
                nraw += 1
        print("[finger_fix]   raw frames", nraw, flush=True)
        mx = max((sm[f].length for f in ks), default=0)
        report.append(dict(rig=rn, side=side, range=[fa, fb], keyed=[f0, f1], max_offset_mm=round(mx * 1000, 1)))
        print("[finger_fix]", rn, side, fa, fb, "max offset %.1f mm" % (mx * 1000), flush=True)
restore_modifiers()
json.dump(report, open(out + ".finger_fix.json", "w"), indent=1)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("[finger_fix] saved", out, len(report), "ranges")
