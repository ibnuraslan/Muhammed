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


# poses in the cast frame (faces +X = toward the glass, left = +Y)
POUND_R = {"upper_arm.R": (0.85, -0.38, 0.12), "forearm.R": (0.6, 0.05, 0.8), "hand.R": (0.35, 0.0, 1)}
WIND_R = {"upper_arm.R": (0.45, -0.5, 0.45), "forearm.R": (-0.15, 0.0, 1), "hand.R": (-0.2, 0, 1)}
POUND_L = {"upper_arm.L": (0.88, 0.36, -0.05), "forearm.L": (0.8, -0.08, 0.55), "hand.L": (0.5, 0, 1)}
WIND_L = {"upper_arm.L": (0.45, 0.5, 0.45), "forearm.L": (-0.15, 0.0, 1), "hand.L": (-0.2, 0, 1)}
PRESS = {"upper_arm.R": (0.8, -0.42, 0.0), "forearm.R": (0.75, 0.12, 0.65), "hand.R": (0.35, 0.05, 1),
         "upper_arm.L": (0.82, 0.4, -0.08), "forearm.L": (0.78, -0.1, 0.6), "hand.L": (0.38, -0.02, 1)}
SLUMP = {"upper_arm.R": (0.6, -0.4, -0.2), "forearm.R": (0.55, 0.0, 0.6), "hand.R": (0.3, 0, 1),
         "upper_arm.L": (0.65, 0.42, -0.1), "forearm.L": (0.5, -0.05, 0.7), "hand.L": (0.3, 0, 1)}
# blows: (time of impact, arm, strength) - the rhythm slows and weakens
BLOWS = [(0.35, "L", 1.0), (0.8, "R", 1.0), (1.3, "L", 0.95), (1.85, "R", 0.9), (2.5, "L", 0.8), (3.3, "R", 0.6), (4.15, "L", 0.35)]


def arm_state(t, s):
    """0 = resting on glass (pound pose), 1 = full wind-up"""
    w = 0.0
    for (tb, arm, k) in BLOWS:
        if arm != s: continue
        up = 0.26 + 0.1 * (1 - k)
        if tb - up <= t < tb:
            w = max(w, k * math.sin(math.pi / 2 * (t - (tb - up)) / up))
        elif tb <= t < tb + 0.12:
            w = max(w, 0.0)
    return w


def ghost_pose(rig, t):
    P = A.base_pose(rig, 0.0)
    for s in "LR":
        P[f"thigh.{s}"] = (0.08, 0.05 * A.sg(s), -1); P[f"shin.{s}"] = (0.0, 0, -1)
    press = A.smooth((t - 4.3) / 0.5)
    slump = A.smooth((t - 4.9) / 1.0)
    for s, PO, WI in (("L", POUND_L, WIND_L), ("R", POUND_R, WIND_R)):
        w = arm_state(t, s)
        for b in PO:
            d = nlerp(PO[b], WI[b], w)
            d = d.lerp(Vector(PRESS[b]), press).lerp(Vector(SLUMP[b]), slump)
            P[b] = d
    # body: lunges into each blow, head thrown back during the frenzy, then drops
    hit = 0.0
    for (tb, arm, k) in BLOWS:
        if tb <= t < tb + 0.25: hit = max(hit, k * (1 - (t - tb) / 0.25))
    lean = 8 + 6 * hit
    P["chest"] = [(0.02, 0, 1), ("lean", lean * (1 - slump) + 16 * slump)]
    back = (1 - press) * (0.5 + 0.5 * math.sin(t * 3.1))
    P["neck"] = nlerp((0.25, 0, 1), (0.5, 0, 1), slump)
    P["head"] = [nlerp((0.15 - 0.25 * back, -0.1, 1), (0.8, 0.15, 0.7), max(press * 0.5, slump)), ("turn", 10 * math.sin(t * 2.3) * (1 - press))]
    P["@root"] = Vector((0.0, 0.0, -0.02 * slump * rig.H))
    if slump > 0:
        P["thigh.L"] = nlerp((0.08, 0.05, -1), (0.25, 0.05, -1), slump); P["shin.L"] = nlerp((0, 0, -1), (-0.15, 0, -1), slump)
    return P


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
    # ---- ghost
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o.name.startswith("Herog"))
    mesh = next(o for o in bpy.data.objects if o.type == "MESH" and o.parent == rig and "aura" not in o.name)
    G = A.Rig(rig, mesh)
    rig.animation_data_create()
    for f in range(1, NF + 1, A.STEP):
        G.key(ghost_pose(G, T(f)), f)
    G.finish()
    # ---- lantern sway: parent everything in the Lantern collection to a pivot at the hanging ring
    lan_objs = [o for o in bpy.data.collections["Lantern"].objects if o.parent is None]
    top = Vector((0, 0, 2.2 + 1.67))
    piv = bpy.data.objects.new("LanternPivot", None); sc.collection.objects.link(piv); piv.location = top
    bpy.context.view_layer.update()
    for o in lan_objs:
        mw = o.matrix_world.copy(); o.parent = piv; o.matrix_parent_inverse = piv.matrix_world.inverted(); o.matrix_world = mw
    for f in range(1, NF + 1, A.STEP):
        t = T(f); sx = sy = 0.0
        for (tb, arm, k) in BLOWS:
            if t >= tb:
                u = t - tb
                amp = 0.9 * k * math.exp(-u * 1.6)
                sx += amp * math.sin(u * 2 * math.pi * 0.9) * (1 if arm == "L" else -1)
                sy += 0.5 * amp * math.sin(u * 2 * math.pi * 0.9 + 0.7)
        piv.rotation_euler = (R(sx), R(sy * 0.6), 0); piv.keyframe_insert("rotation_euler", frame=f)
    A.set_constant(piv)
    # ---- storm swirl + aura shimmer
    for m in bpy.data.materials:
        if not m.name.startswith("Storm_") or not m.use_nodes: continue
        for n in m.node_tree.nodes:
            if n.bl_idname == "ShaderNodeTexNoise" and n.noise_dimensions == "4D":
                w0 = n.inputs["W"].default_value
                n.inputs["W"].default_value = w0; n.inputs["W"].keyframe_insert("default_value", frame=1)
                n.inputs["W"].default_value = w0 + 2.2; n.inputs["W"].keyframe_insert("default_value", frame=NF)
        if m.node_tree.animation_data and m.node_tree.animation_data.action:
            for fc in A.iter_fcurves(m.node_tree.animation_data.action):
                for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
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
    c0 = lan + Vector((0.55, -3.9, 0.66)); t0_ = lan + Vector((0.02, 0, 0.62))
    c1 = lan + Vector((1.25, -7.2, 0.15)); t1_ = lan + Vector((0.05, 0, 0.75))
    for f in range(1, NF + 1, A.STEP):
        t = T(f); u = A.smooth(max(0.0, (t - 0.6) / (SEC - 0.6))) ** 1.1
        cam.location = c0.lerp(c1, u); A.look_at(cam, t0_.lerp(t1_, u))
        cam.data.lens = 100 - 38 * u
        cam.data.dof.focus_distance = (t0_.lerp(t1_, u) - cam.location).length
        cam.data.dof.aperture_fstop = 0.9 + 0.45 * u
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.keyframe_insert("lens", frame=f)
        cam.data.dof.keyframe_insert("focus_distance", frame=f); cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
    print(f"SETUP 010 {time.time() - t0:.1f}s", flush=True)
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
