"""MountainTunnel v004, step 3: ONE continuous camera (CAM_MAIN) replaces v003's 22 marker-bound shot cameras.
blender -b --factory-startup s2b_drag.blend --python 03_camera.py -- out.blend

- Inside a shot the camera uses the v003 framing that was already checked (hands, faces, lens blockers), plus a gentle
  orbit about the aim point and a slow push, so the camera keeps moving. Five shots get a new path (1b, 6a, 7b, 10a,
  13c) because v003 showed nobody on screen there (or, for 13c, to frame the hospital logo).
- Between shots the camera FLIES to the next framing: a fast move of at most 14 frames (0.23 s) through open air, routed
  round the rock with via-points where needed, the horizon kept level (yaw/pitch interpolation, never roll).
- Where the next shot is at the same place (a pose would visibly jump), a white flash of at most 10 frames (0.17 s)
  covers the change. Three joins need no transition at all: 5d->6a, 7a->7b, 10a->10b run straight on.
- Catchlight: one small specular-only point light on the camera (the v003 per-shot catchlights are removed).
- f-stop 8 (11 on aerials), focus on the aim point. No motion blur.
"""
import bpy, sys, math, json
from mathutils import Vector as V, Matrix, Quaternion

OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
OBJ = bpy.data.objects
HERE = bpy.path.abspath("//")
VO = json.load(open(__file__.rsplit("/scripts/", 1)[0] + "/shots_vo.json"))
SH = {s["id"]: (s["f0"], s["f0"] + s["len"] - 1) for s in VO}
ORDER = [s["id"] for s in VO]
F_END = 1991

def ss(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def sss(x):
    x = max(0.0, min(1.0, x)); return x * x * x * (x * (6 * x - 15) + 10)
def lerp(a, b, t):
    return a + (b - a) * t

# ------------------------------------------------------------------ v003 framings (sampled before the cameras go)
BASE = {}
for sid in ORDER:
    cam = OBJ["CAM_" + sid]
    f0, f1 = SH[sid]
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        M = cam.matrix_world
        fwd = M.to_3x3() @ V((0, 0, -1))
        loc = M.translation.copy()
        fd = cam.data.dof.focus_distance
        BASE[f] = (loc, loc + fwd * fd, cam.data.lens, cam.data.dof.aperture_fstop)

def base_moved(sid, orbit=8.0, push=0.08, rise=0.0):
    """v003 framing + an orbit about the aim point (+-orbit/2 deg over the shot) and a slow push in"""
    f0, f1 = SH[sid]
    def fn(f):
        loc, aim, lens, fs = BASE[f]
        u = (f - f0) / max(1, f1 - f0)
        th = math.radians(orbit * (u - 0.5))
        r = loc - aim
        r = Matrix.Rotation(th, 3, "Z") @ r
        r *= (1.0 - push * sss(u))
        return aim + r + V((0, 0, rise * sss(u))), aim, lens, fs
    return fn

# ------------------------------------------------------------------ new paths
def pchip_path(keys):
    """keys: [(frame, loc, aim, lens)] -> fn(f), monotone-eased per segment (no overshoot)"""
    def fn(f):
        for (fa, la, aa, na), (fb, lb, ab, nb) in zip(keys, keys[1:]):
            if f <= fb:
                t = sss((f - fa) / max(1e-6, fb - fa))
                return lerp(V(la), V(lb), t), lerp(V(aa), V(ab), t), lerp(na, nb, t), 8.0
        fa, la, aa, na = keys[-1]
        return V(la), V(aa), na, 8.0
    return fn

def catmull_path(f0, f1, pts, aims, lenses, fstop=8.0):
    """smooth spline through pts (uniform in time), aims linearly blended between keyed aims"""
    n = len(pts) - 1
    P = [V(p) for p in pts]
    def cr(i, t):
        p0 = P[max(0, i - 1)]; p1 = P[i]; p2 = P[i + 1]; p3 = P[min(n, i + 2)]
        t2, t3 = t * t, t * t * t
        return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
    def fn(f):
        u = sss((f - f0) / max(1, f1 - f0)) * n
        i = min(n - 1, int(u)); t = u - i
        ua = (f - f0) / max(1, f1 - f0) * (len(aims) - 1)
        j = min(len(aims) - 2, int(ua)); ta = ss(ua - j)
        lu = (f - f0) / max(1, f1 - f0) * (len(lenses) - 1)
        k = min(len(lenses) - 2, int(lu)); tl = ss(lu - k)
        return cr(i, t), lerp(V(aims[j]), V(aims[j + 1]), ta), lerp(lenses[k], lenses[k + 1], tl), fstop
    return fn

def timed_path(times, pts, aims, lenses, fstop=8.0):
    """Catmull-Rom through pts, each point reached at its frame in `times` (frame -> index is piecewise linear and
    then eased), aims and lens blended per segment the same way"""
    P = [V(p) for p in pts]; A = [V(x) for x in aims]; n = len(P) - 1
    def idx(f):
        for i in range(n):
            if f <= times[i + 1]:
                return i, ss((f - times[i]) / max(1e-6, times[i + 1] - times[i]))
        return n - 1, 1.0
    def cr(i, t):
        p0 = P[max(0, i - 1)]; p1 = P[i]; p2 = P[i + 1]; p3 = P[min(n, i + 2)]
        t2, t3 = t * t, t * t * t
        return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
    def fn(f):
        i, t = idx(f)
        return cr(i, t), lerp(A[i], A[i + 1], t), lerp(lenses[i], lenses[i + 1], t), fstop
    return fn

SHOT = {sid: base_moved(sid) for sid in ORDER}
# gorge, ledge and macro framings: tighter places, smaller moves
for sid in ("4c", "5b", "10b", "10c", "11c", "13a"):
    SHOT[sid] = base_moved(sid, orbit=4.0, push=0.05)
SHOT["7a"] = base_moved("7a", orbit=0.0, push=0.0)      # tracking shot; 7b continues from it

# 1b "the mountain": low behind the man at the rock face, craning up and back, the ridge towering into the sky
SHOT["1b"] = pchip_path([(218, (-2.4, -59.4, 0.8), (0.0, -52.6, 4.6), 20.0),
                         (274, (-3.3, -62.6, 1.9), (0.0, -52.6, 8.5), 20.0)])

# 6a: (A) the wife still lying where she fell, the camera lifting off her; (B) up over the ridge (red X, blue arrow) to
# (C) the hospital on the other side, where two villagers walk to the door
l5, a5, n5, _ = SHOT["5d"](985)
wife = V((-17.6, -58.0, 0.25))
SHOT["6a"] = timed_path(
    [986, 1016, 1046, 1060, 1072, 1083, 1100, 1150],
    [l5, l5 + V((-0.8, -2.2, 2.2)), (-23.0, -70.0, 10.0), (-32.0, -50.0, 66.0), (-26.0, 30.0, 56.0), (-8.0, 62.0, 14.0),
     (-4.2, 77.0, 2.8), (-3.5, 79.5, 2.0)],
    [a5, wife + V((0, 1.0, 0.6)), wife + V((0, 6.0, 5.0)), (0.0, 15.0, 20.0), (0.0, 80.0, 4.0), (0.0, 88.0, 2.0),
     (0.2, 88.0, 1.45), (0.3, 88.5, 1.4)],
    [n5, 26.0, 24.0, 24.0, 24.0, 26.0, 26.0, 26.0])

# 7b: the drag goes on; the camera rises from the 7a side track to behind-above him, the road (and the white route
# line drawing along it) running ahead into the distance round the mountain
def man_path(f):
    return V((9.06 + 0.012 * (f - 1151), -71.91, 0.0))
def fn7b(f):
    u = sss((f - 1232) / (1378 - 1232))
    p = man_path(f)
    off = lerp(V((-0.9, -5.2, 1.3)), V((-7.5, -1.2, 6.8)), u)
    aim = lerp(V((-0.9, 0.0, 0.8)), V((11.0, 0.6, 0.3)), u)
    return p + off, p + aim, lerp(26.0, 22.0, u), 8.0
SHOT["7b"] = fn7b

# 10a "22 years": from high above the deep cut, down into the gorge onto him striking (the 10b strike, looped), the sun
# swinging round (time-lapse), landing exactly on the 10b framing
l10, a10, n10, _ = SHOT["10b"](1628)
SHOT["10a"] = catmull_path(1562, 1627,
    [(0.8, -6.0, 36.0), (0.9, -1.0, 24.0), (1.2, 4.0, 9.0), (1.45, 6.6, 3.2), l10],
    [(0.1, 7.6, 0.8), (0.1, 7.6, 0.9), a10],
    [26.0, 24.0, n10])

# 13c: the old man by the hospital crate (DA KRAS FILMS logo on its front), hospital behind; slow push in
SHOT["13c"] = pchip_path([(1889, (1.3, 82.4, 1.62), (3.7, 87.6, 1.3), 32.0),
                          (1991, (1.7, 83.5, 1.62), (3.65, 87.6, 1.4), 32.0)])

# 5b: from in front of her on the ledge (her face, the slipping foot and the pebbles breaking off the edge)
SHOT["5b"] = pchip_path([(817, (-20.6, -53.0, 6.75), (-18.0, -51.1, 6.55), 30.0),
                         (893, (-20.3, -52.8, 6.7), (-18.0, -51.1, 6.5), 32.0)])

AERIAL = set()
FSTOP = {sid: 8.0 for sid in ORDER}

# ------------------------------------------------------------------ joins
# (prev, next): pre frames, post frames, flash?, via points
JOIN = {
    ("1a", "4c"): dict(pre=6, post=6, flash=True, via=[(0.4, -55.0, 1.6), (-0.9, -54.6, 1.5)]),
    ("4c", "1b"): dict(pre=6, post=6, flash=True),
    ("1b", "2a"): dict(pre=6, post=6, flash=True),
    ("2a", "3a"): dict(pre=7, post=7, flash=False, via=[(-1.0, -60.5, 1.6)]),
    ("3a", "4a"): dict(pre=7, post=7, flash=True),
    ("4a", "4b"): dict(pre=6, post=6, flash=True, via=[(1.0, -54.9, 1.35)]),
    ("4b", "5a"): dict(pre=7, post=7, flash=False, via=[(1.0, -57.5, 2.5), (-9.0, -58.5, 6.5), (-15.0, -55.0, 7.4)]),
    ("5a", "5b"): dict(pre=6, post=6, flash=True),
    ("5b", "5d"): dict(pre=7, post=7, flash=True, via=[(-19.5, -56.5, 5.5)]),
    ("5d", "6a"): None,
    ("6a", "7a"): dict(pre=7, post=7, flash=False, via=[(-3.0, 50.0, 40.0), (4.0, -40.0, 40.0)]),
    ("7a", "7b"): None,
    ("7b", "8a"): dict(pre=7, post=7, flash=False, via=[(25.0, -76.0, 5.0)]),
    ("8a", "8b"): dict(pre=6, post=6, flash=True),
    ("8b", "9a"): dict(pre=7, post=7, flash=False, via=[(22.0, -68.0, 6.0)]),
    ("9a", "10a"): dict(pre=7, post=7, flash=False, via=[(1.5, -58.0, 20.0)]),
    ("10a", "10b"): None,
    ("10b", "10c"): dict(pre=1, post=12, flash=True),
    ("10c", "11c"): dict(pre=1, post=12, flash=True),
    ("11c", "13a"): dict(pre=7, post=7, flash=False),
    ("13a", "13c"): dict(pre=4, post=10, flash=False, via=[(0.3, 58.0, 2.2), (1.2, 72.0, 2.6)], turn=(0.45, 1.0)),
}

def yaw_pitch(d):
    d = d.normalized()
    return math.atan2(d.y, d.x), math.asin(max(-1.0, min(1.0, d.z)))
def dir_from(yaw, pitch):
    return V((math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch)))

POSE = {}
for sid in ORDER:
    f0, f1 = SH[sid]
    for f in range(f0, f1 + 1):
        loc, aim, lens, fs = SHOT[sid](f)
        POSE[f] = [V(loc), (V(aim) - V(loc)).normalized(), lens, (V(aim) - V(loc)).length, FSTOP[sid]]

FLASH = []
for a, b in zip(ORDER, ORDER[1:]):
    j = JOIN[(a, b)]
    if j is None:
        continue
    fb = SH[b][0]
    fa0, fb1 = fb - j["pre"], fb + j["post"] - 1
    if j["pre"] == 1:
        fa0 = fb - 1
    la, da, na, fda, sa = POSE[fa0]
    lb, db, nb, fdb, sb = POSE[fb1]
    pts = [la] + [V(p) for p in j.get("via", [])] + [lb]
    # arc-length parameterisation of the polyline through the via points, smoothed with Catmull-Rom
    seg = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]
    tot = sum(seg) or 1e-6
    ya, pa = yaw_pitch(da); yb, pb = yaw_pitch(db)
    dy = (yb - ya + math.pi) % (2 * math.pi) - math.pi
    def cr(P, i, t):
        n = len(P) - 1
        p0 = P[max(0, i - 1)]; p1 = P[i]; p2 = P[i + 1]; p3 = P[min(n, i + 2)]
        t2, t3 = t * t, t * t * t
        return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
    t0, t1 = j.get("turn", (0.0, 1.0))
    for f in range(fa0 + 1, fb1):
        s = sss((f - fa0) / (fb1 - fa0))
        so = sss((s - t0) / (t1 - t0))          # orientation may turn later than the move (fly back, then turn)
        d = s * tot; i = 0
        while i < len(seg) - 1 and d > seg[i]:
            d -= seg[i]; i += 1
        p = cr(pts, i, d / max(1e-6, seg[i]))
        POSE[f] = [p, dir_from(ya + dy * so, lerp(pa, pb, so)), lerp(na, nb, s), lerp(fda, fdb, s), min(sa, sb)]
    if j["flash"]:
        FLASH.append(fb)

# ------------------------------------------------------------------ remove the shot cameras + catchlights + marker binding
for o in [o for o in OBJ if o.name.startswith(("CAM_", "Catch_"))]:
    d = o.data
    OBJ.remove(o, do_unlink=True)
for m in sc.timeline_markers:
    m.camera = None

cd = bpy.data.cameras.new("CAM_MAIN")
cd.sensor_fit = "AUTO"; cd.clip_start = 0.02; cd.clip_end = 3000
cd.dof.use_dof = True
cam = OBJ.new("CAM_MAIN", cd); sc.collection.objects.link(cam)
cam.rotation_mode = "QUATERNION"
prev_q = None
for f in range(1, F_END + 1):
    loc, d, lens, fd, fs = POSE[f]
    q = d.to_track_quat("-Z", "Y")
    if prev_q is not None and prev_q.dot(q) < 0:
        q = -q
    prev_q = q
    cam.location = loc; cam.rotation_quaternion = q
    cd.lens = lens; cd.dof.focus_distance = max(0.3, fd); cd.dof.aperture_fstop = max(5.6, fs)
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
    cd.keyframe_insert("lens", frame=f); cd.keyframe_insert("dof.focus_distance", frame=f)
    cd.keyframe_insert("dof.aperture_fstop", frame=f)
for idb in (cam, cd):
    for layer in idb.animation_data.action.layers:
        for st in layer.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points:
                        k.interpolation = "LINEAR"
sc.camera = cam

# catchlight (specular only, eyes read)
L = bpy.data.lights.new("Catch_MAIN", "POINT"); L.energy = 3.0; L.shadow_soft_size = 0.02
lo = OBJ.new("Catch_MAIN", L); sc.collection.objects.link(lo); lo.parent = cam; lo.location = (0.08, 0.1, 0)
lo.visible_diffuse = False; lo.visible_transmission = False; lo.visible_volume_scatter = False

# ------------------------------------------------------------------ white flash card (camera rays only)
me = bpy.data.meshes.new("FlashCard")
s_ = 0.25
me.from_pydata([(-s_, -s_, 0), (s_, -s_, 0), (s_, s_, 0), (-s_, s_, 0)], [], [(0, 1, 2, 3)])
fl = OBJ.new("FlashCard", me); sc.collection.objects.link(fl); fl.parent = cam; fl.location = (0, 0, -0.03)
for attr in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
    setattr(fl, attr, False)
mat = bpy.data.materials.new("M_Flash"); mat.use_nodes = True
nt = mat.node_tree; nt.nodes.clear()
o_ = nt.nodes.new("ShaderNodeOutputMaterial"); mx = nt.nodes.new("ShaderNodeMixShader"); mx.name = "FlashMix"
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (1, 1, 1, 1); em.inputs["Strength"].default_value = 6.0
nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs[0])
me.materials.append(mat)
fac = mx.inputs["Fac"]
def kf(f, v):
    fac.default_value = v; fac.keyframe_insert("default_value", frame=f)
kf(1, 0.0)
PROFILE = [(-5, 0.0), (-4, 0.35), (-3, 0.75), (-2, 1.0), (-1, 1.0), (0, 1.0), (1, 0.75), (2, 0.45), (3, 0.2), (4, 0.0)]
for b in FLASH:
    for df, v in PROFILE:
        kf(b + df, v)
fl.hide_render = False

sc.frame_set(1)
print("CAMERA_OK", "flashes at", FLASH, "frames", len(POSE))
import os
json.dump({"flash": FLASH, "profile": PROFILE}, open(os.path.join(os.path.dirname(os.path.abspath(OUT)), "flash.json"), "w"))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
