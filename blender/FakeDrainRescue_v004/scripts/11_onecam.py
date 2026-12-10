"""FakeDrainRescue v004, step 11: one continuous camera.

v003 switched 23 shot cameras with timeline markers (hard cuts). v004 bakes every shot
camera's framing, frame by frame, into ONE camera, CAM_Film. Each beat change is covered by
a transition of 0.25 s or less on that same camera:
  * whip-pan: the camera yaws fast away from beat A and arrives into beat B from the
    other side (WHIP frames each side, at most ~25 deg per frame, rotation only, no travel)
    The jump itself sits under a 2-frame white cover at the centre of the whip (card at full
    strength on the last frame of A and the first frame of B), so no camera jump is ever
    visible (qa_check CAMJUMP: "only a fully covered wipe may hide a jump").
  * white flash (set changes: into and out of the office): a camera-only white card that
    ramps up and back down within FLASH frames total.
The VO and every beat frame stay exactly where v003 had them (no retime, no time warp).

blender -b in.blend --python 11_onecam.py -- out.blend
"""
import bpy, sys, math
from mathutils import Matrix, Vector

out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
WHIP = 6            # frames on each side of the boundary -> 12 frames = 0.20 s
WHIP_DEG = 75.0
FLASH_UP, FLASH_DOWN = 4, 9   # 4 up (incl. the boundary frame) + 9 down = 13 frames = 0.217 s
FLASH_INTO = {"S15", "S17"}   # beats entered with a white flash (office in, office out)
NO_WHIP = {"S25"}             # S23 flows into S25 as one move (logo read, then crane-up)

# Re-framed beats: (frame, camera location, look-at point, lens). Catmull-Rom through the
# keys, look-at with a level horizon. Everything else keeps the v003 shot camera framing.
OVR = {
    "S09": [(494, (1.25, -11.75, 0.25), (-0.35, -13.1, -0.15), 30),
            (550, (1.15, -12.00, 0.18), (-0.40, -13.3, -0.20), 30),
            (604, (1.05, -12.25, 0.12), (-0.45, -13.45, -0.25), 30)],
    "S14": [(861, (0.90, -7.6, 2.6), (1.50, -12.8, 0.0), 32),
            (940, (0.65, -8.3, 2.35), (1.55, -12.9, 0.0), 32),
            (1022, (0.45, -9.0, 2.1), (1.60, -13.0, 0.05), 32)],
    "S17": [(1122, (-1.00, -9.6, 0.9), (1.60, -12.6, 0.5), 30),
            (1174, (-0.80, -10.0, 0.8), (1.75, -12.6, 0.5), 30),
            (1226, (-0.60, -10.4, 0.7), (1.95, -12.5, 0.5), 30)],
    "S23": [(1530, (2.60, 22.9, 1.5), (7.05, 24.2, 1.75), 26),
            (1600, (2.20, 23.7, 1.8), (7.05, 24.1, 1.75), 26),
            (1650, (2.00, 23.9, 2.3), (7.00, 24.0, 1.70), 26),
            (1700, (1.20, 20.0, 7.0), (0.40, 13.0, 0.0), 28),
            (1752, (0.30, 12.5, 13.0), (0.30, 10.5, 0.0), 28)],
}
OVR["S25"] = OVR["S23"]

TILT = {"S16": 7.0}   # degrees up, about the camera's own X axis (level horizon kept)

def catmull(keys, f):
    """keys: [(frame, vec)] sorted; uniform Catmull-Rom by frame, clamped ends."""
    fr = [k[0] for k in keys]; P = [Vector(k[1]) for k in keys]
    if f <= fr[0]: return P[0].copy()
    if f >= fr[-1]: return P[-1].copy()
    i = max(j for j in range(len(fr) - 1) if fr[j] <= f)
    t = (f - fr[i]) / (fr[i + 1] - fr[i])
    p0 = P[i - 1] if i > 0 else P[i]; p1, p2 = P[i], P[i + 1]
    p3 = P[i + 2] if i + 2 < len(P) else P[i + 1]
    # tangents scaled by segment length so speed stays continuous
    m1 = (p2 - p0) * 0.5 if i > 0 else (p2 - p1)
    m2 = (p3 - p1) * 0.5 if i + 2 < len(P) else (p2 - p1)
    t2, t3 = t * t, t * t * t
    return (2*t3 - 3*t2 + 1) * p1 + (t3 - 2*t2 + t) * m1 + (-2*t3 + 3*t2) * p2 + (t3 - t2) * m2

def look_matrix(loc, tgt):
    d = (Vector(tgt) - Vector(loc)).normalized()
    q = d.to_track_quat("-Z", "Y")
    return Matrix.Translation(Vector(loc)) @ q.to_matrix().to_4x4()

mk = sorted(sc.timeline_markers, key=lambda m: m.frame)
bounds = [m.frame for m in mk] + [sc.frame_end + 1]
shots = [(m.name, m.camera, bounds[i], bounds[i + 1] - 1) for i, m in enumerate(mk)]

# ---- sample every shot camera on its own frames
samples = {}
for name, cam, f0, f1 in shots:
    for f in range(f0, f1 + 1):
        if name in OVR:
            k = OVR[name]
            loc = catmull([(a, b) for a, b, c, d in k], f); tgt = catmull([(a, c) for a, b, c, d in k], f)
            lens = catmull([(a, (d, 0, 0)) for a, b, c, d in k], f).x
            samples[f] = (look_matrix(loc, tgt), lens, 0.03, 300.0, name)
            continue
        sc.frame_set(f)
        m = cam.matrix_world.copy()
        if name in TILT:
            m = m @ Matrix.Rotation(math.radians(TILT[name]), 4, "X")
        samples[f] = (m, cam.data.lens, cam.data.clip_start, cam.data.clip_end, name)

camd = bpy.data.cameras.new("CAM_Film")
camd.sensor_fit = shots[0][1].data.sensor_fit
camd.sensor_width = shots[0][1].data.sensor_width
camd.dof.use_dof = False
film = bpy.data.objects.new("CAM_Film", camd)
sc.collection.objects.link(film)
film.rotation_mode = "XYZ"

def yaw_about(mat, deg):
    loc = mat.to_translation()
    R = Matrix.Rotation(math.radians(deg), 4, "Z")
    return Matrix.Translation(loc) @ R @ Matrix.Translation(-loc) @ mat

# whip offsets per frame
yaw = {}
starts = [s[2] for s in shots]
for i, (name, cam, f0, f1) in enumerate(shots):
    if i == 0 or name in FLASH_INTO or name in NO_WHIP:
        continue
    for j in range(WHIP):                      # leaving the previous beat: ease in
        f = f0 - WHIP + j
        yaw[f] = -WHIP_DEG * ((j + 1) / WHIP) ** 2
    for j in range(WHIP):                      # arriving into this beat: ease out
        f = f0 + j
        yaw[f] = WHIP_DEG * (1 - j / WHIP) ** 2

prev = None
for f in range(sc.frame_start, sc.frame_end + 1):
    m, lens, cs, ce, name = samples[f]
    if f in yaw:
        m = yaw_about(m, yaw[f])
    film.matrix_world = m
    if prev is not None:   # keep Euler continuity so interpolation never spins the long way
        film.rotation_euler.make_compatible(prev)
    prev = film.rotation_euler.copy()
    film.keyframe_insert("location", frame=f)
    film.keyframe_insert("rotation_euler", frame=f)
    camd.lens = lens; camd.clip_start = min(cs, 0.03); camd.clip_end = ce
    camd.keyframe_insert("lens", frame=f)
    camd.keyframe_insert("clip_end", frame=f)
camd.clip_start = 0.03

def set_linear(idb):
    ad = idb.animation_data
    for l in ad.action.layers:
        for s in l.strips:
            for cb in s.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points:
                        k.interpolation = "LINEAR"
set_linear(film); set_linear(camd)

# ---- white flash card (camera rays only), parented to the film camera
bpy.ops.mesh.primitive_plane_add(size=1)
card = bpy.context.active_object
card.name = "FX_FlashCard"
card.parent = film
card.matrix_parent_inverse = Matrix.Identity(4)
card.location = (0, 0, -0.06)
card.scale = (0.2, 0.2, 1)
for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
    setattr(card, a, False)
mat = bpy.data.materials.new("FX_Flash")
mat.use_nodes = True
nt = mat.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
o = nt.nodes.new("ShaderNodeOutputMaterial")
mix = nt.nodes.new("ShaderNodeMixShader"); mix.name = "FlashMix"
tr = nt.nodes.new("ShaderNodeBsdfTransparent")
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.6
em.inputs["Color"].default_value = (1, 1, 1, 1)
nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
nt.links.new(mix.outputs[0], o.inputs["Surface"])
card.data.materials.append(mat)
fac = mix.inputs["Fac"]
fac.default_value = 0.0; fac.keyframe_insert("default_value", frame=sc.frame_start)
flash_frames = []; cover_frames = []
for i, (name, cam, f0, f1) in enumerate(shots):
    if i == 0 or name in NO_WHIP:
        continue
    if name in FLASH_INTO:      # white flash
        keys = {f0 - FLASH_UP: 0.0, f0 - 1: 1.0, f0: 1.0, f0 + FLASH_DOWN - 1: 0.0}
        flash_frames.append((f0 - FLASH_UP, f0 + FLASH_DOWN - 1))
    else:                       # whip: the camera jump is fully covered (qa_check CAMJUMP rule)
        keys = {f0 - 3: 0.0, f0 - 1: 1.0, f0: 1.0, f0 + 2: 0.0}
        cover_frames.append((f0 - 3, f0 + 2))
    for f, v in keys.items():
        fac.default_value = v; fac.keyframe_insert("default_value", frame=f)
set_linear(nt)
# the card only exists during flashes (hide it otherwise: no extra ray work)
card.hide_render = True; card.hide_viewport = True
card.keyframe_insert("hide_render", frame=sc.frame_start); card.keyframe_insert("hide_viewport", frame=sc.frame_start)
for a, b in flash_frames + cover_frames:
    for f, h in ((a, False), (b + 1, True)):
        card.hide_render = h; card.hide_viewport = h
        card.keyframe_insert("hide_render", frame=f); card.keyframe_insert("hide_viewport", frame=f)

# ---- one catchlight follows the film camera; the per-shot ones go
keep = bpy.data.objects.get("Catch_S13")
if keep:
    mw = keep.matrix_local.copy()
    keep.parent = film; keep.matrix_parent_inverse = Matrix.Identity(4); keep.matrix_local = mw
    keep.name = "Catch_Film"
for o in list(bpy.data.objects):
    if o.name.startswith("Catch_S") or o.name.startswith("CAM_S") or o.name.startswith("TGT_S"):
        bpy.data.objects.remove(o, do_unlink=True)
for m in sc.timeline_markers:
    m.camera = None
sc.camera = film
print("ONECAM", len(shots), "beats; whips", len(cover_frames), "flashes", flash_frames)
sc["transitions"] = str({"whip_covers": cover_frames, "flashes": flash_frames})
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
