"""VEYR seq01 shot 010 — HOOK: a trapped shadow pounds silently inside a golden lantern; fists slow to a stop, head
drops; slow pull reveals the lantern hanging on its bracket in front of the teal, rainy, bokeh street.

    blender -b -P 07_Animation/seq01_lantern.py -- [--test] [--pct N] [--samples N] [--step N]
Builds 03_Sets/upper_insert.py "010" (lantern insert set from branch claude/veyr-upper-street), then animates:
ghost rig (pound -> press -> slump, keyed on twos), lantern sway on each blow, storm swirl, smoke aura shimmer,
falling rain, camera pull (100 mm ECU -> 60 mm reveal) with focus follow.
"""
import os, sys, math, random, time
HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(FILM, "03_Sets"))
import bpy
from mathutils import Vector, Matrix, Euler
import anim_lib as A
import upper_insert as UI

R = math.radians
FPS = 24; SEC = 6.0; NF = int(SEC * FPS)
OUT = os.path.join(FILM, "review", "film", "frames", "010")


def T(f):
    return (f - 1) / FPS


def nlerp(a, b, t):
    return Vector(a).lerp(Vector(b), t)


# ------------------------------------------------------------------ v2 acting: spline channels
# Each channel is a list of keys (t, value, kind).  kind "s" = smooth (Fritsch-Carlson monotone cubic: no overshoot
# through the glass), "h" = hit (velocity carried straight into / out of the key: sharp impact + bounce).
class Chan:
    def __init__(self, keys):
        self.k = sorted(keys, key=lambda x: x[0])

    def __call__(self, t):
        k = self.k
        if t <= k[0][0]: return k[0][1]
        if t >= k[-1][0]: return k[-1][1]
        n = len(k); T = [x[0] for x in k]; V = [x[1] for x in k]
        d = [(V[i + 1] - V[i]) / max(1e-6, T[i + 1] - T[i]) for i in range(n - 1)]
        i = max(j for j in range(n - 1) if T[j] <= t)
        def tan(j, side):
            if k[j][2] == "h":
                if side == "out" and j < n - 1: return 1.6 * d[j]
                if side == "in" and j > 0: return 1.6 * d[j - 1]
            if j == 0 or j == n - 1: return 0.0
            if d[j - 1] * d[j] <= 0: return 0.0
            return 3 * d[j - 1] * d[j] / (2 * d[j - 1] + d[j]) if abs(d[j]) > abs(d[j - 1]) else 3 * d[j - 1] * d[j] / (d[j - 1] + 2 * d[j])
        h = T[i + 1] - T[i]; u = (t - T[i]) / h
        m0, m1 = tan(i, "out") * h, tan(i + 1, "in") * h
        h00 = 2 * u ** 3 - 3 * u ** 2 + 1; h10 = u ** 3 - 2 * u ** 2 + u; h01 = -2 * u ** 3 + 3 * u ** 2; h11 = u ** 3 - u ** 2
        return h00 * V[i] + h10 * m0 + h01 * V[i + 1] + h11 * m1


def spring(sig, ts, f=5.0, z=0.42):
    """second-order follow-through: sig sampled at ts -> lagging, overshooting response (head/chest overlap)"""
    w = 2 * math.pi * f; y = sig[0]; v = 0.0; out = []; dt = ts[1] - ts[0]; sub = 8
    for x in sig:
        for _ in range(sub):
            a = w * w * (x - y) - 2 * z * w * v; v += a * dt / sub; y += v * dt / sub
        out.append(y)
    return out


# blows: (impact time, arm, strength).  rhythm slows and weakens; R = camera-left hand of the ghost
BLOWS = [(1.50, "R", 1.0), (1.98, "L", 1.0), (2.44, "R", 0.95), (2.95, "L", 0.85), (3.55, "R", 0.7), (4.25, "L", 0.5), (4.95, "R", 0.3)]
PRESS_T = 0.86        # first both-palm slap onto the glass (wakes, lunges)
SLIDE_T = 5.15        # gives up: palms slide down the glass


def build_channels():
    """keyposes for the performance (cast frame: X toward the glass, +Y = ghost's left, Z up).
    hand channels: y,z = palm position on the glass (cast m), off = distance pulled back off the glass, cock = wrist."""
    C = {}
    # --- body: asleep -> anticipation dip -> head snaps up -> lunge -> pounding (coil/uncoil per blow) -> slump
    drop = [(0, 0.20, "s"), (0.28, 0.24, "s"), (0.55, 0.02, "s"), (0.86, 0.0, "h"), (5.05, 0.03, "s"), (5.6, 0.30, "s"), (6.0, 0.42, "s")]
    fwd = [(0, -0.02, "s"), (0.5, -0.06, "s"), (0.86, 0.10, "h"), (1.05, 0.06, "s"), (5.1, 0.07, "s"), (6.0, 0.10, "s")]
    lean = [(0, 24, "s"), (0.28, 30, "s"), (0.52, -4, "s"), (0.86, 14, "h"), (1.1, 8, "s"), (5.1, 10, "s"), (5.7, 22, "s"), (6.0, 26, "s")]
    twist = [(0, 0, "s"), (1.1, 0, "s"), (5.1, 0, "s"), (6.0, -4, "s")]
    hnod = [(0, 42, "s"), (0.3, 50, "s"), (0.5, -8, "s"), (0.86, 6, "h"), (1.0, 0, "s"), (1.15, -6, "s"), (5.1, 8, "s"), (5.5, 30, "s"), (6.0, 40, "s")]
    hturn = [(0, 0, "s"), (0.55, 0, "s"), (0.95, 18, "s"), (1.15, -14, "s"), (1.3, 0, "s"), (5.1, 0, "s"), (5.6, 12, "s"), (6.0, 16, "s")]
    hand = {s: dict(y=[], z=[], off=[], cock=[]) for s in "LR"}
    for s in "LR":
        sy = 1 if s == "L" else -1
        hand[s]["y"] += [(0, 0.20 * sy, "s"), (0.55, 0.24 * sy, "s"), (PRESS_T, 0.19 * sy, "h")]
        hand[s]["z"] += [(0, 0.55, "s"), (0.55, 1.05, "s"), (PRESS_T, 1.28, "h")]
        hand[s]["off"] += [(0, 0.30, "s"), (0.5, 0.32, "s"), (PRESS_T - 0.06, 0.12, "s"), (PRESS_T, 0.0, "h"), (PRESS_T + 0.07, 0.025, "s"), (1.2, 0.0, "s")]
        hand[s]["cock"] += [(0, 0.8, "s"), (0.55, 0.5, "s"), (PRESS_T, 0.0, "s")]
    impacts = []
    for (tb, arm, k) in BLOWS:
        sy = 1 if arm == "L" else -1
        H = hand[arm]
        wu = 0.30 + 0.12 * (1 - k)             # wind-up gets slower as it tires
        a0 = tb - wu; ap = tb - 0.11 - 0.05 * (1 - k)
        H["off"] += [(a0, 0.01, "s"), (ap, 0.10 + 0.30 * k, "s"), (tb, 0.0, "h"), (tb + 0.07, 0.04 + 0.07 * k, "s"), (tb + 0.24, 0.015, "s")]
        H["z"] += [(a0, 1.25, "s"), (ap, 1.32 + 0.20 * k, "s"), (tb, 1.22 + 0.06 * k, "h"), (tb + 0.24, 1.2, "s")]
        H["y"] += [(a0, 0.19 * sy, "s"), (ap, 0.25 * sy, "s"), (tb, 0.15 * sy, "h"), (tb + 0.24, 0.17 * sy, "s")]
        H["cock"] += [(a0, 0.0, "s"), (ap, 0.7 * k, "s"), (tb, 0.0, "h")]
        # whole body coils back + twists into the wind-up, uncoils into the blow
        lean += [(ap, 2 - 2 * k, "s"), (tb, 10 + 10 * k, "h"), (tb + 0.2, 9, "s")]
        twist += [(ap, -16 * k * sy, "s"), (tb, 6 * k * sy, "h"), (tb + 0.25, 0, "s")]
        fwd += [(ap, 0.02, "s"), (tb, 0.06 + 0.05 * k, "h"), (tb + 0.22, 0.06, "s")]
        hnod += [(ap, -14 * k, "s"), (tb, 10 * k, "h"), (tb + 0.22, 2, "s")]
        impacts.append((tb, arm, k))
    # the other palm stays planted on the glass while one hand strikes (supports the body)
    # ... slide: both palms drag down the glass; the right falls away, the left trails to the bottom
    for s in "LR":
        sy = 1 if s == "L" else -1
        H = hand[s]
        H["off"] += [(SLIDE_T, 0.0, "s")] + ([(5.55, 0.0, "s"), (6.0, 0.0, "s")] if s == "L" else [(5.45, 0.02, "s"), (5.75, 0.3, "s"), (6.0, 0.4, "s")])
        H["z"] += [(SLIDE_T, 1.2, "s")] + ([(5.6, 0.92, "s"), (6.0, 0.62, "s")] if s == "L" else [(5.5, 1.02, "s"), (5.8, 0.55, "s"), (6.0, 0.42, "s")])
        H["y"] += [(SLIDE_T, 0.17 * sy, "s"), (6.0, (0.15 if s == "L" else -0.22), "s")]
        H["cock"] += [(SLIDE_T, 0.0, "s"), (6.0, 0.15 if s == "L" else 0.9, "s")]
    for s in "LR":
        for c in hand[s]:
            C[f"{c}.{s}"] = Chan(_dedupe(hand[s][c]))
    for nm, ks in (("drop", drop), ("fwd", fwd), ("lean", lean), ("twist", twist), ("hnod", hnod), ("hturn", hturn)):
        C[nm] = Chan(_dedupe(ks))
    return C, impacts


def _dedupe(keys):
    keys = sorted(keys, key=lambda x: x[0]); out = []
    for k in keys:
        if out and abs(out[-1][0] - k[0]) < 0.02:
            out[-1] = k if k[2] == "h" else out[-1]
        else:
            out.append(k)
    return out


GHOST_DY, GHOST_Z0 = -0.085, 0.04


def glass_x(G, s_, y, z, gap=0.006):
    """cast-frame X of the glass inner surface at cast (y, z) - palm contact (the glass is curved)"""
    wz = GHOST_Z0 + s_ * z; wx = s_ * y
    r = UI.UL.glass_r(wz) - 0.018 - gap
    return (math.sqrt(max(1e-6, r * r - wx * wx)) + GHOST_DY) / s_


def wrist_ik(G, s, shoulder, wrist, pole):
    A1, A2 = G.A1[s], G.A2[s]
    d = wrist - shoulder; dist = min(max(d.length, abs(A1 - A2) + 1e-3), (A1 + A2) * 0.999)
    u = d.normalized(); a = (A1 * A1 - A2 * A2 + dist * dist) / (2 * dist); h = math.sqrt(max(0.0, A1 * A1 - a * a))
    f = pole - pole.dot(u) * u; f = f.normalized() if f.length > 1e-6 else Vector((0, 0, -1))
    el = shoulder + u * a + f * h
    return el - shoulder, shoulder + u * dist - el


def ghost_pose(G, C, t, sp, s_):
    """sp = spring-filtered overlap channels at this frame"""
    P = A.base_pose(G, 0.0)
    drop, fwd = C["drop"](t), C["fwd"](t)
    P["@root"] = Vector((fwd, 0.0, -drop))
    P["spine"] = [(0.03, 0, 1), ("lean", sp["lean"] * 0.4), ("turn", sp["twist"] * 0.4)]
    P["chest"] = [(0.02, 0, 1), ("lean", sp["lean"] * 0.6), ("turn", sp["twist"] * 0.6)]
    P["neck"] = [(0.1, 0, 1), ("nod", sp["hnod"] * 0.4)]
    P["head"] = [(0.02, 0, 1), ("nod", sp["hnod"] * 0.6), ("turn", sp["hturn"])]
    # legs: feet stay on the floor, knees fold as the pelvis sinks
    for sd in "LR":
        hip = G.hipj[sd] + Vector((fwd, 0, -drop)); ank = G.ankle[sd] + Vector((0.02, 0.02 * A.sg(sd), 0))
        P.update(G.leg_dirs(sd, hip, ank, fwd=Vector((1, 0, 0))))
    for sd in "LR":
        sh = G.posed_point(P, f"upper_arm.{sd}")
        y, z, off, cock = C[f"y.{sd}"](t), C[f"z.{sd}"](t) - drop * 0.15, C[f"off.{sd}"](t), C[f"cock.{sd}"](t)
        gx = glass_x(G, s_, y, z)
        hn = G.len[f"hand.{sd}"]
        hd = Vector((0.18 - 0.9 * cock, 0.12 * A.sg(sd), 1.0)).normalized()     # fingers up, palm to glass; cocked back on wind-up
        palm = Vector((gx - 0.028 - off, y, z))
        wrist = palm - hd * (hn * 0.45)
        pole = Vector((-0.35, 0.9 * A.sg(sd), -0.5))
        ua, fa = wrist_ik(G, sd, sh, wrist, pole)
        P[f"upper_arm.{sd}"] = ua; P[f"forearm.{sd}"] = fa; P[f"hand.{sd}"] = hd
    return P


def sim_swing(impacts, ts):
    """pendulum about the hook: fore/aft (X axis), side (Y axis), twist (Z) - impulses at each blow + palm slap"""
    w0 = 3.3; c = 0.55; dt = 1 / 480.0
    st = dict(ax=0.0, vx=0.0, ay=0.0, vy=0.0, az=0.0, vz=0.0)
    ev = [(PRESS_T, "C", 0.35)] + impacts
    out = []; t = 0.0; ei = 0
    ev = sorted(ev)
    for tt in ts:
        while t < tt:
            while ei < len(ev) and ev[ei][0] <= t:
                tb, arm, k = ev[ei]; sgn = 0 if arm == "C" else (1 if arm == "L" else -1)
                st["vx"] += -0.30 * k                              # pushes the lantern bottom toward the camera (-Y)
                st["vy"] += 0.12 * k * sgn
                st["vz"] += 0.5 * k * sgn
                ei += 1
            for a_, v_, ww in (("ax", "vx", w0), ("ay", "vy", w0), ("az", "vz", 4.2)):
                acc = -ww * ww * math.sin(st[a_]) - c * st[v_]; st[v_] += acc * dt; st[a_] += st[v_] * dt
            t += dt
        out.append((st["ax"], st["ay"], st["az"]))
    return out


def main():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    test = "--test" in a
    pct = int(a[a.index("--pct") + 1]) if "--pct" in a else 100
    samples = int(a[a.index("--samples") + 1]) if "--samples" in a else 16
    t0 = time.time()
    sc = UI.build("010")
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.render.resolution_percentage = pct
    sc.eevee.taa_render_samples = samples
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = NF; sc.frame_step = A.STEP
    # ---- ghost performance
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o.name.startswith("Herog"))
    mesh = next(o for o in bpy.data.objects if o.type == "MESH" and o.parent == rig and "aura" not in o.name)
    G = A.Rig(rig, mesh)
    s_ = rig.matrix_world.to_scale().x
    C, impacts = build_channels()
    frames = list(range(1, NF + 1))
    ts = [T(f) for f in frames]
    sp = {nm: spring([C[nm](t) for t in ts], ts, f, z) for nm, f, z in (("lean", 3.2, 0.45), ("twist", 3.6, 0.4), ("hnod", 4.0, 0.38), ("hturn", 3.0, 0.5))}
    rig.animation_data_create()
    for i, f in enumerate(frames):
        if (f - 1) % A.STEP: continue
        G.key(ghost_pose(G, C, ts[i], {k: v[i] for k, v in sp.items()}, s_), f)
    G.finish()
    # ---- hanging rig: hook pivot -> link2 -> link1 -> link0 -> lantern ring.  Pendulum swing about the hook; each
    # joint lags the one above it (chain follow-through), lantern jolts on impact.
    J = UI.UI_RIG["joints"]          # bottom-up: ring contact, L0 top, L1 top, hook contact
    piv = []
    parent = None
    for k, nm in enumerate(("PivHook", "PivL1", "PivL0", "PivRing")):
        e = bpy.data.objects.new(nm, None); sc.collection.objects.link(e); e.location = J[3 - k]
        if parent:
            e.parent = parent; e.matrix_parent_inverse = parent.matrix_world.inverted() if False else Matrix.Identity(4)
            e.location = J[3 - k] - J[4 - k]
        bpy.context.view_layer.update(); piv.append(e); parent = e
    def attach(o, p):
        mw = o.matrix_world.copy(); o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted(); o.matrix_world = mw
    attach(bpy.data.objects["Chain2"], piv[0]); attach(bpy.data.objects["Chain1"], piv[1]); attach(bpy.data.objects["Chain0"], piv[2])
    skip = set(UI.UI_RIG["static"]) | set(UI.UI_RIG["links"])
    for o in [o for o in bpy.data.collections["Lantern"].objects if o.parent is None and o.name not in skip]:
        attach(o, piv[3])
    sw = sim_swing(impacts, ts)
    lag = 2   # frames of lag per joint
    def at(i): return sw[max(0, i)]
    for i, f in enumerate(frames):
        if (f - 1) % A.STEP: continue
        prev = (0.0, 0.0, 0.0)
        for k, e in enumerate(piv):
            cur = at(i - lag * k)
            rel = [cur[j] - prev[j] for j in range(3)]
            if k == 3:          # impact jolt: lantern rattles on its ring
                for (tb, arm, kk) in [(PRESS_T, "C", 0.35)] + impacts:
                    u = ts[i] - tb
                    if 0 <= u < 0.4:
                        rel[0] += R(0.9) * kk * math.exp(-u * 12) * math.sin(u * 2 * math.pi * 7)
            e.rotation_euler = (rel[0], rel[1], rel[2] if k == 0 else 0.0)
            e.keyframe_insert("rotation_euler", frame=f); prev = cur
    for e in piv: A.set_constant(e)
    # ---- storm swirls harder with every blow (cumulative 4D noise W), core light flares on impact
    energy = []
    for t in ts:
        e_ = 0.0
        for (tb, arm, k) in impacts + [(PRESS_T, "C", 0.4)]:
            if t >= tb: e_ += k * math.exp(-(t - tb) * 1.8)
        energy.append(e_)
    for m in bpy.data.materials:
        if not m.name.startswith("Storm_") or not m.node_tree: continue
        for n in m.node_tree.nodes:
            if n.bl_idname == "ShaderNodeTexNoise" and n.noise_dimensions == "4D":
                w = n.inputs["W"].default_value
                for i, f in enumerate(frames):
                    w += (0.12 + 0.9 * energy[i]) / FPS
                    if (f - 1) % A.STEP == 0:
                        n.inputs["W"].default_value = w; n.inputs["W"].keyframe_insert("default_value", frame=f)
        if m.node_tree.animation_data and m.node_tree.animation_data.action:
            for fc in A.iter_fcurves(m.node_tree.animation_data.action):
                for kp in fc.keyframe_points: kp.interpolation = "CONSTANT"
    core = bpy.data.objects["LanternCore"]
    core.parent = piv[3]; core.matrix_parent_inverse = piv[3].matrix_world.inverted()
    bpy.data.objects["LanternCoreLow"].parent = piv[3]; bpy.data.objects["LanternCoreLow"].matrix_parent_inverse = piv[3].matrix_world.inverted()
    for i, f in enumerate(frames):
        if (f - 1) % A.STEP: continue
        core.data.energy = 60 + 70 * min(1.5, energy[i]); core.data.keyframe_insert("energy", frame=f)
    drift = bpy.data.objects.new("AuraDrift", None); sc.collection.objects.link(drift)
    drift.location = (0, 0, 0); drift.keyframe_insert("location", frame=1)
    drift.location = (0.05, 0.02, 0.35); drift.keyframe_insert("location", frame=NF)
    for o in bpy.data.objects:
        for md in getattr(o, "modifiers", []):
            if md.type == "DISPLACE":
                md.texture_coords = "OBJECT"; md.texture_coords_object = drift
    # ---- rain falling
    A.animate_rain(("Rain",), (1, NF), drop=0.55, wrap=2.2)
    # ---- camera pull: ECU on the palms/face -> lantern on its bracket
    cam = sc.camera
    lan = Vector((0, 0, 2.2))
    c0 = lan + Vector((0.55, -3.9, 0.66)); t0_ = lan + Vector((0.02, 0, 0.58))
    c1 = lan + Vector((1.15, -6.0, 0.6)); t1_ = lan + Vector((0.2, 0, 0.9))
    for f in range(1, NF + 1, A.STEP):
        t = T(f); u = A.smooth(max(0.0, (t - 1.0) / (SEC - 1.0)))
        cam.location = c0.lerp(c1, u); A.look_at(cam, t0_.lerp(t1_, u))
        cam.data.lens = 100 - 50 * u
        cam.data.dof.focus_distance = (t0_.lerp(t1_, u) - cam.location).length
        cam.data.dof.aperture_fstop = 0.9 - 0.25 * u
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)
        cam.data.dof.keyframe_insert("focus_distance", frame=f); cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    print(f"SETUP 010 {time.time() - t0:.1f}s", flush=True)
    if "--check" in a:      # contact close-ups of arm/hook/chain/ring from two angles, mid-swing
        J = UI.UI_RIG["joints"]; mid = (J[0] + J[3]) / 2 + Vector((0, 0, 0.05))
        sc.render.resolution_percentage = 60
        for nm, off in (("front", Vector((0.25, -1.1, -0.05))), ("side", Vector((1.0, 0.45, 0.1)))):
            cd = bpy.data.cameras.new(nm); cd.lens = 70; cd.clip_start = 0.01
            co = bpy.data.objects.new(nm, cd); sc.collection.objects.link(co); co.location = mid + off; A.look_at(co, mid)
            sc.camera = co
            for f in (int(a[a.index("--check") + 1]),):
                sc.frame_set(f); sc.render.filepath = os.path.join(FILM, "review", "film", "_tests", f"010_check_{nm}_{f}.png")
                bpy.ops.render.render(write_still=True)
        return
    os.makedirs(OUT, exist_ok=True)
    sc.render.filepath = os.path.join(OUT, "f_") if not test else os.path.join(FILM, "review", "film", "_tests", "010_")
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGB"
    if "--step" in a: sc.frame_step = int(a[a.index("--step") + 1])
    if "--frames" in a:
        f0, f1 = map(int, a[a.index("--frames") + 1].split("-")); sc.frame_start, sc.frame_end = f0, f1
    T0 = [time.time()]
    def post(s, d=None):
        print("FRAME", s.frame_current, round(time.time() - T0[0], 1), flush=True); T0[0] = time.time()
    bpy.app.handlers.render_write.append(post)
    bpy.ops.render.render(animation=True)
    print("DONE 010", round(time.time() - t0, 1))


main()
