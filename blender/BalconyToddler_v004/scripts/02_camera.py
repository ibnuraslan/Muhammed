"""BalconyToddler v004: ONE continuous camera (CAM_Film) built from v003's 22 shot framings.
Inside each shot CAM_Film follows the v003 camera exactly; between shots it travels on a smooth
monotone (PCHIP) path through empty space, horizon level (yaw/pitch only, no roll).
Afterwards the 22 shot cameras and the camera markers are deleted.
blender -b in.blend --python 02_camera.py -- plan.json out.blend [--keep]
"""
import bpy, sys, json, math
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index("--") + 1:]
plan = json.load(open(A[0])); out = A[1] if len(A) > 1 else None; KEEP = "--keep" in A
sc = bpy.context.scene
mk = sorted(sc.timeline_markers, key=lambda m: m.frame)
shots = [(m.camera, m.frame, (mk[i + 1].frame - 1 if i + 1 < len(mk) else sc.frame_end)) for i, m in enumerate(mk)]
F0, F1 = sc.frame_start, sc.frame_end

def yawpitch(fw):
    return math.atan2(fw.y, fw.x), math.asin(max(-1, min(1, fw.z)))
def fwd(yaw, pitch):
    return Vector((math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch)))
def fov(lens): return 2 * math.atan(18.0 / lens)
def lens_of(fv): return 18.0 / math.tan(fv / 2)

# sample every shot camera on its own range plus a margin
S = {}
for cam, a, b in shots:
    rows = {}
    for f in range(max(F0 - 60, a - 90), b + 91):
        sc.frame_set(f); M = cam.matrix_world
        fw = (M.to_3x3() @ Vector((0, 0, -1))).normalized()
        y, p = yawpitch(fw)
        rows[f] = dict(P=M.translation.copy(), yaw=y, pitch=p, fov=fov(cam.data.lens),
                       fd=cam.data.dof.focus_distance, fs=cam.data.dof.aperture_fstop, cs=cam.data.clip_start)
    S[cam.name] = (a, b, rows)
OFFS = plan.get("shot_offsets", {})
def shot_state(name, f):
    a, b, rows = S[name]; f = min(max(f, min(rows)), max(rows)); r = rows[f]
    o = OFFS.get(name)
    if o:
        r = dict(r); r["yaw"] += math.radians(o.get("yaw", 0)); r["pitch"] += math.radians(o.get("pitch", 0))
    return r

def pchip(xs, ys, x):
    """monotone cubic (Fritsch-Carlson) through (xs, ys)"""
    n = len(xs)
    if x <= xs[0]: return ys[0]
    if x >= xs[-1]: return ys[-1]
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]; d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0: m[i] = 0.0
        else:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    m[0] = 0.0; m[-1] = 0.0                    # ease in / ease out at the window ends
    i = max(k for k in range(n - 1) if xs[k] <= x)
    t = (x - xs[i]) / h[i]; t2, t3 = t * t, t * t * t
    return ((2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h[i] * m[i]
            + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h[i] * m[i + 1])

def unwrap(prev, a):
    while a - prev > math.pi: a -= 2 * math.pi
    while a - prev < -math.pi: a += 2 * math.pi
    return a

trans = {t["b"]: t for t in plan["transitions"]}
names = [c.name for c, a, b in shots]
def owner(f):
    for i, (c, a, b) in enumerate(shots):
        if a <= f <= b: return i
    return len(shots) - 1

def state(f):
    i = owner(f)
    # inside a transition window?
    for j in range(1, len(shots)):
        b = shots[j][1]; t = trans.get(b)
        if not t: continue
        s, e = t["s"], t["e"]
        if s <= f <= e:
            A_, B_ = shot_state(names[j - 1], s), shot_state(names[j], e)
            u = (f - s) / float(e - s)
            us = [0.0] + [w[-1] for w in t.get("pos", [])] + [1.0]
            P = Vector([pchip(us, [A_["P"][k]] + [w[k] for w in t.get("pos", [])] + [B_["P"][k]], u) for k in range(3)])
            # moving end states: blend in each camera's own drift so velocity stays continuous
            dA = shot_state(names[j - 1], f)["P"] - A_["P"]; dB = shot_state(names[j], f)["P"] - B_["P"]
            P += dA * (1 - u) + dB * u
            ya, yb = A_["yaw"], B_["yaw"]
            dirs = t.get("dir", [])
            yk = [ya]; prev = ya
            for w in dirs:
                prev = unwrap(prev, math.radians(w[0])); yk.append(prev)
            yk.append(unwrap(prev, yb) if "spin" not in t else prev + math.radians(t["spin"]))
            pk = [A_["pitch"]] + [math.radians(w[1]) for w in dirs] + [B_["pitch"]]
            ud = [0.0] + [w[-1] for w in dirs] + [1.0]
            yaw = pchip(ud, yk, u); pitch = pchip(ud, pk, u)
            fvk = [A_["fov"]] + [fov(w[0]) for w in t.get("lens", [])] + [B_["fov"]]
            ul = [0.0] + [w[-1] for w in t.get("lens", [])] + [1.0]
            return dict(P=P, yaw=yaw, pitch=pitch, fov=pchip(ul, fvk, u),
                        fd=A_["fd"] + (B_["fd"] - A_["fd"]) * u, fs=max(5.6, min(A_["fs"], B_["fs"])),
                        cs=min(A_["cs"], B_["cs"]))
    return shot_state(names[i], f)

# ---- build CAM_Film
def build():
    cd = bpy.data.cameras.new("CAM_Film"); cam = bpy.data.objects.new("CAM_Film", cd)
    bpy.data.collections["CAMS"].objects.link(cam)
    src = shots[0][0].data
    cd.sensor_fit = src.sensor_fit; cd.sensor_width = src.sensor_width; cd.sensor_height = src.sensor_height
    cd.dof.use_dof = True; cd.clip_end = max(c.data.clip_end for c, a, b in shots)
    cam.rotation_mode = 'QUATERNION'
    log = []
    for f in range(F0, F1 + 1):
        st = state(f)
        fw = fwd(st["yaw"], st["pitch"])
        q = fw.to_track_quat('-Z', 'Y')                 # level horizon: camera up stays in the world-up plane
        cam.location = st["P"]; cam.rotation_quaternion = q
        cd.lens = lens_of(st["fov"]); cd.dof.focus_distance = st["fd"]; cd.dof.aperture_fstop = st["fs"]; cd.clip_start = st["cs"]
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
        for p in ("lens", "clip_start"): cd.keyframe_insert(p, frame=f)
        cd.dof.keyframe_insert("focus_distance", frame=f); cd.dof.keyframe_insert("aperture_fstop", frame=f)
        log.append([f, list(st["P"]), math.degrees(st["yaw"]), math.degrees(st["pitch"]), lens_of(st["fov"])])
    def linear(idb):
        ad = idb.animation_data
        if not ad or not ad.action: return
        for l in ad.action.layers:
            for stp in l.strips:
                for cb in stp.channelbags:
                    for fc in cb.fcurves:
                        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    linear(cam); linear(cd)
    json.dump(log, open(plan.get("log", "/tmp/cam_log.json"), "w"))
    sc.camera = cam
    if not KEEP:
        for m in list(sc.timeline_markers): sc.timeline_markers.remove(m)
        for c, a, b in shots:
            d = c.data; bpy.data.objects.remove(c); bpy.data.cameras.remove(d)
    print("[camera] CAM_Film keyed", F0, F1, "transitions", len(trans))
    if out:
        bpy.ops.wm.save_as_mainfile(filepath=out, compress=True); print("[camera] saved", out)

if not globals().get('CAM_NOBUILD'): build()
