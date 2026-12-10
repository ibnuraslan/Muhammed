"""BulletInBrain v001 stage D (director timing notes, after the VO retime). Works in FINAL (retimed) frames.
blender -b retimed.blend --python 04_recut.py -- out.blend
1. Opening x-ray (f1-450): his face is cut in at the bullet hit (f97-170) and as it buries itself (f331-390),
   so no x-ray stretch is longer than 2.7 s.
2. Later-years x-ray (f1283-1639): his ageing face at home is cut in at the midpoint (f1431-1495).
3. Tent entry: the empty door/crate pass is shortened; the DA KRAS FILMS crate is held in the foreground with the
   seated soldier and doctor 1 in shot (about f838-935).
Each intercut is hidden behind a 7-frame light flash, the same device as the scene changes."""
import bpy, sys, math
from mathutils import Vector, Quaternion, Matrix
a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]
sc = bpy.context.scene; O = bpy.data.objects
S = O["Sol"]; C = O["CAM_Film"]; cd = C.data
def P(*v): return Vector(v)
def eye_mid(f):
    sc.frame_set(f); m = S.matrix_world
    return (m @ S.pose.bones["eye.L"].head + m @ S.pose.bones["eye.R"].head) / 2
def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    out = []
    for L in ad.action.layers:
        for st in L.strips:
            for cb in st.channelbags: out += list(cb.fcurves)
    return out
def clear(idb, f0, f1, paths=None):
    for fc in fcurves(idb):
        if paths and not any(fc.data_path.startswith(p) for p in paths): continue
        for kp in [k for k in fc.keyframe_points if f0 - 0.5 <= k.co.x <= f1 + 0.5][::-1]:
            fc.keyframe_points.remove(kp)
        fc.update()
def cam_now(f):
    sc.frame_set(f); m = C.matrix_world
    p = m.translation.copy(); d = m.to_3x3() @ Vector((0, 0, -1))
    return p, p + d * cd.dof.focus_distance, cd.lens
def smooth(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def hermite(keys, f):
    """Catmull-Rom through (frame, value) keys; values are Vectors or floats"""
    fs_ = [k[0] for k in keys]
    if f <= fs_[0]: return keys[0][1]
    if f >= fs_[-1]: return keys[-1][1]
    i = max(j for j in range(len(keys) - 1) if fs_[j] <= f)
    (f0, v0), (f1, v1) = keys[i], keys[i + 1]
    def tan(j):
        a_ = keys[max(j - 1, 0)]; b_ = keys[min(j + 1, len(keys) - 1)]
        return (b_[1] - a_[1]) / max(1e-6, b_[0] - a_[0])
    h = f1 - f0; t = (f - f0) / h
    m0 = tan(i) * h; m1 = tan(i + 1) * h
    if i == 0: m0 = (v1 - v0) * 0.0 + m0 * 0.0
    if i + 1 == len(keys) - 1: m1 = m1 * 0.0
    return (2*t**3 - 3*t**2 + 1) * v0 + (t**3 - 2*t**2 + t) * m0 + (-2*t**3 + 3*t**2) * v1 + (t**3 - t**2) * m1
def camkey(f, p, t, lens):
    q = (t - p).to_track_quat('-Z', 'Y')
    C.location = p; C.rotation_quaternion = q; cd.lens = lens
    C.keyframe_insert("location", frame=f); C.keyframe_insert("rotation_quaternion", frame=f); cd.keyframe_insert("lens", frame=f)
    cd.dof.focus_distance = max(0.05, (t - p).length)
    cd.dof.aperture_fstop = 2.8 if lens >= 38 else (4.0 if lens >= 30 else 5.6)
    cd.dof.keyframe_insert("focus_distance", frame=f); cd.dof.keyframe_insert("aperture_fstop", frame=f)
def shot(f0, f1, fn):
    """re-key the camera on every frame f0..f1 from fn(f) -> (pos, target, lens)"""
    vals = [(f, *fn(f)) for f in range(f0, f1 + 1)]          # evaluate first (fn may frame_set)
    clear(C, f0, f1); clear(cd, f0, f1)
    for f, p, t, l in vals: camkey(f, p, t, l)
def constant_all():
    for idb in (C, cd):
        for fc in fcurves(idb):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
# ---------------------------------------------------------------- flashes on the intercuts
FM = bpy.data.materials["M_Flash"].node_tree
fmx = [n for n in FM.nodes if n.type == 'MIX_SHADER'][0]; fe = [n for n in FM.nodes if n.type == 'EMISSION'][0]
def flash(b, col=(1.0, 0.96, 0.9)):
    for f, v in ((b - 4, 0.0), (b - 1, 1.0), (b, 1.0), (b + 3, 0.0)):
        fmx.inputs["Fac"].default_value = v; fmx.inputs["Fac"].keyframe_insert("default_value", frame=f)
    for f in (b - 4, b + 3):
        fe.inputs["Color"].default_value = (*col, 1); fe.inputs["Color"].keyframe_insert("default_value", frame=f)
# ---------------------------------------------------------------- lights for the forest face cut-ins
def light_on(name, ranges, power):
    ld = O[name].data
    for f0, f1 in ranges:
        for f, e in ((f0 - 1, 0.0), (f0, power), (f1, power), (f1 + 1, 0.0)):
            ld.energy = e; ld.keyframe_insert("energy", frame=f)
    for fc in fcurves(ld):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
FACE1, FACE2, FACE3 = (97, 170), (331, 390), (1431, 1495)
light_on("FOR_FaceKey", (FACE1, FACE2), 70.0)
light_on("FOR_FireRim", (FACE1, FACE2), 160.0)
# impact flash at his right cheekbone
il = bpy.data.lights.new("XC_Impact", 'POINT'); il.color = (1.0, 0.72, 0.45); il.shadow_soft_size = 0.02
IO = bpy.data.objects.new("XC_Impact", il); sc.collection.objects.link(IO)
h0 = eye_mid(FACE1[0])
IO.location = h0 + P(-0.075, 0.09, -0.02)
for f, e in ((1, 0.0), (FACE1[0] - 1, 0.0), (FACE1[0], 60.0), (FACE1[0] + 2, 35.0), (FACE1[0] + 6, 8.0), (FACE1[0] + 14, 0.0)):
    il.energy = e; il.keyframe_insert("energy", frame=f)
# ---------------------------------------------------------------- head recoil (bullet from his right) and reeling
def base_q(bn, f): sc.frame_set(f); return S.pose.bones[bn].rotation_quaternion.copy()
HEADB = ("neck02", "head")
BASE = {bn: base_q(bn, FACE1[0] - 1) for bn in HEADB + ("spine02",)}
def key_head(f, pitch, yaw, roll, spine=0.0):
    for bn, share in (("neck02", 0.4), ("head", 0.6)):
        r = Quaternion((1, 0, 0), math.radians(pitch * share)) @ Quaternion((0, 1, 0), math.radians(yaw * share)) @ Quaternion((0, 0, 1), math.radians(roll * share))
        pb = S.pose.bones[bn]; pb.rotation_quaternion = BASE[bn] @ r; pb.keyframe_insert("rotation_quaternion", frame=f)
    pb = S.pose.bones["spine02"]; pb.rotation_quaternion = BASE["spine02"] @ Quaternion((1, 0, 0), math.radians(spine))
    pb.keyframe_insert("rotation_quaternion", frame=f)
HP = 1.0   # + bows the head on this rig (local X)
LIFT = -18.0   # the held forest pose looks down ~22 deg; lift the face to camera inside the cut-ins
for f, p_, y_, r_, s_ in ((FACE1[0] - 1, 0, 0, 0, 0), (FACE1[0] + 2, -22, 18, -10, -6), (FACE1[0] + 7, -26, 22, -12, -8),
                          (FACE1[0] + 16, -14, 12, -6, -4), (FACE1[0] + 30, -5, 6, 2, -1), (FACE1[0] + 50, -2, 3, 4, 0),
                          (FACE1[1], 0, 2, 3, 0), (FACE1[1] + 1, 0, 0, 0, 0),
                          (FACE2[0] - 1, 0, 0, 0, 0), (FACE2[0], -4, -4, 8, 0), (FACE2[0] + 20, -6, -8, 12, -2),
                          (FACE2[0] + 42, -2, 6, 2, 0), (FACE2[1], 0, 10, -4, 0), (FACE2[1] + 1, 0, 0, 0, 0)):
    inside = FACE1[0] <= f <= FACE1[1] or FACE2[0] <= f <= FACE2[1]
    key_head(f, (p_ + (LIFT if inside else 0.0)) * HP, y_, r_, s_ * HP)
# ---------------------------------------------------------------- camera: face cut-ins
def face1(f):
    k = smooth((f - FACE1[0]) / (FACE1[1] - FACE1[0])); h = eye_mid(f)
    sh = max(0.0, 1 - (f - FACE1[0]) / 22.0)
    jit = P(math.sin(f * 2.3), 0, math.cos(f * 3.1)) * 0.012 * sh
    p = h0 + P(0.10, 0.42, 0.02).lerp(P(0.05, 0.30, 0.0), k) + jit
    return p, h.lerp(h0, 0.35) + jit * 0.5, 30 + 6 * k
def face2(f):
    k = smooth((f - FACE2[0]) / (FACE2[1] - FACE2[0])); h = eye_mid(f); hr = eye_mid(FACE2[0] - 1)
    p = hr + P(-0.16, 0.36, 0.05).lerp(P(0.02, 0.27, 0.01), k)
    return p, h, 36 + 6 * k
def face3(f):
    k = smooth((f - FACE3[0]) / (FACE3[1] - FACE3[0])); h = eye_mid(f); hr = eye_mid(FACE3[0])
    p = hr + P(0.16, -0.58, 0.03).lerp(P(0.07, -0.44, 0.02), k)
    return p, h + P(0, 0, -0.01), 46 + 6 * k
shot(*FACE1, face1); shot(*FACE2, face2); shot(*FACE3, face3)
for b in (FACE1[0], FACE1[1] + 1, FACE2[0], FACE2[1] + 1, FACE3[0], FACE3[1] + 1): flash(b)
# ---------------------------------------------------------------- tent entry: logo crate with people in shot
LA, LB, LE = 842, 935, 965
p0, t0, l0 = cam_now(819); pe, te, le = cam_now(LE)
CA = P(0.35, 6.25, 1.20); CB = P(0.30, 6.45, 1.16)
TA = CA + P(0.13, 1.0, -0.30) * 2.0; TB = CB + P(0.12, 1.0, -0.26) * 2.0
KP = [(819, p0), (LA, CA), (LB, CB), (LE, pe)]
KT = [(819, t0), (LA, TA), (LB, TB), (LE, te)]
KL = [(819, l0), (LA, 18.0), (LB, 19.0), (LE, le)]
shot(820, LE - 1, lambda f: (hermite(KP, f), hermite(KT, f), hermite(KL, f)))
constant_all()
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("RECUT_DONE")
