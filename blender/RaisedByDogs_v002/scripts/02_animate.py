"""RaisedByDogs v001 stage B: staging, acting, the pack, light eras, then the ONE camera (02c_camera.py).
blender -b A.blend --python 02_animate.py -- <out.blend> [vo.mp3]
Timing comes from scripts/vo_words.json (frame = 1 + round(t*60)); each beat is keyed in its own block from its words.
Scene changes happen inside the camera move, through a light that fills the frame (a flashlight beam, the van headlights)."""
import bpy, bmesh, sys, math, random, json, os
from mathutils import Vector, Matrix, Quaternion, Euler
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]; VO = args[1] if len(args) > 1 else None
random.seed(5)
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
O = bpy.data.objects
WORDS = json.load(open(os.path.join(HERE, "vo_words.json")))
def WF(i): return 1 + round(WORDS[i]["t0"] * 60)
END = json.load(open(os.path.join(os.path.dirname(HERE), "beats.json")))["end"]
sc.frame_start, sc.frame_end = 1, END
for o in O:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
RX = 60.0
GIRL, R1, R2 = O["Girl"], O["Resc1"], O["Resc2"]
DOGS = {n: O[n] for n in ("DogBlack", "DogFawn", "DogBrindle", "DogWhite")}

# ================================================================== rigs
CTRL = {}
for r in (GIRL, R1, R2):
    CTRL[r.name] = make_human_ctrl(r)
    add_hand_limits(r)
    for pb in r.pose.bones: pb.rotation_mode = 'QUATERNION'
    for s in "LR":
        lo = r.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
GC, C1, C2 = CTRL["Girl"], CTRL["Resc1"], CTRL["Resc2"]
# v002 (finger scan): on all fours the girl's palm must lie flat on the snow, which needs ~90 deg wrist extension; the
# default +-60 deg wrist limit bent her fingers 7 cm into the ground. Widen her wrist flex range only.
for s_ in "LR":
    c_ = GIRL.pose.bones["wrist." + s_].constraints.get("HandLimit")
    if c_: c_.mute = True   # the hand follows its IK target exactly (targets are placed by place_hand / surface_hand)
HG, H1, H2 = Human(GC), Human(C1), Human(C2)
HUM = {"Girl": HG, "Resc1": H1, "Resc2": H2}
exec(open(HERE + "/lib_story.py").read())
exec(open(HERE + "/lib_girl.py").read())

def rig_vis(rig, f, show):
    for o in [rig] + [c for c in rig.children]:
        vis(o, f, show)
def key_const(obj, path, f, val, idx=-1):
    obj.path_resolve(path) if False else None
    setattr(obj, path, val) if idx < 0 else None
    obj.keyframe_insert(path, frame=f)
    set_interp(obj, 'CONSTANT', path)

# ================================================================== the girl: scale (small child in the flashback), outfits, faces
T1 = WF(14) - 8          # the flashlight flash into the past (peak), just before "Years"
T2 = WF(99) - 8          # the headlight flash into the room, just before "She was brought back"
GROW0, GROW1 = WF(33), WF(39)    # "stayed" .. "five"
def key_scale(f, s, const=False):
    GIRL.scale = (s, s, s); GIRL.keyframe_insert("scale", frame=f)
key_scale(1, 1.0); key_scale(T1 - 1, 1.0); key_scale(T1, 0.7); key_scale(GROW0, 0.7); key_scale(GROW1, 1.0)
for fc in iter_fcurves(GIRL.animation_data.action):
    if fc.data_path == "scale":
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT' if kp.co.x in (T1 - 1,) else 'BEZIER'
GB = O["Girl.body"]
OUT_FERAL = [O["Girl.male_casualsuit05"]]
OUT_ROOM = [O["Girl.female_elegantsuit01"]]
for o in OUT_FERAL: vis(o, 1, True); vis(o, T2, False)
for o in OUT_ROOM: vis(o, 1, False); vis(o, T2, True)
for mn, on_feral in (("Delete.male_casualsuit05", True), ("Delete.female_elegantsuit01", False)):
    md = GB.modifiers[mn]
    for f, v in ((1, on_feral), (T2, not on_feral)):
        md.show_render = v; md.show_viewport = v
        md.keyframe_insert("show_render", frame=f); md.keyframe_insert("show_viewport", frame=f)
set_interp(GB, 'CONSTANT', "show_")
# the jacket fades and dirties over the five years (the tint mix moves toward a dusty grey-brown)
JM = O["Girl.male_casualsuit05"].data.materials[0]
mixn = [n for n in JM.node_tree.nodes if n.type == 'MIX' and n.data_type == 'RGBA' and n.blend_type == 'MIX' and tuple(n.inputs['B'].default_value)[:3] == (0.55, 1.05, 0.75)]
if mixn:
    up = mixn[0].inputs['B']
    for f, c in ((1, (0.75, 0.80, 0.62)), (T1 - 1, (0.75, 0.80, 0.62)), (T1, (0.55, 1.05, 0.75)), (GROW0, (0.55, 1.05, 0.75)), (GROW1, (0.75, 0.80, 0.62))):
        up.default_value = (*c, 1); up.keyframe_insert("default_value", frame=f)
    set_interp(JM.node_tree, 'CONSTANT') if False else None

nt_ = JM.node_tree; P_ = [n for n in nt_.nodes if n.type == 'BSDF_PRINCIPLED'][0]
if P_.inputs["Base Color"].is_linked:
    src_ = P_.inputs["Base Color"].links[0].from_socket
    tc_ = nt_.nodes.new("ShaderNodeTexCoord"); nz_ = nt_.nodes.new("ShaderNodeTexNoise"); nz_.inputs["Scale"].default_value = 22.0; nz_.inputs["Detail"].default_value = 6
    nt_.links.new(tc_.outputs["Object"], nz_.inputs["Vector"])
    cr_ = nt_.nodes.new("ShaderNodeValToRGB"); cr_.color_ramp.elements[0].position = 0.45; cr_.color_ramp.elements[1].position = 0.62
    nt_.links.new(nz_.outputs["Fac"], cr_.inputs["Fac"])
    rag = nt_.nodes.new("ShaderNodeMath"); rag.operation = 'MULTIPLY'; rag.name = "RAG"; rag.inputs[1].default_value = 0.0
    nt_.links.new(cr_.outputs["Color"], rag.inputs[0])
    mx_ = nt_.nodes.new("ShaderNodeMix"); mx_.data_type = 'RGBA'; mx_.inputs['B'].default_value = (0.30, 0.33, 0.22, 1)
    nt_.links.new(rag.outputs[0], mx_.inputs['Factor']); nt_.links.new(src_, mx_.inputs['A']); nt_.links.new(mx_.outputs['Result'], P_.inputs["Base Color"])
    for f, v in ((1, 0.18), (T1 - 1, 0.18), (T1, 0.0), (GROW0, 0.0), (GROW1, 0.18)):
        rag.inputs[1].default_value = v; rag.inputs[1].keyframe_insert("default_value", frame=f)
    for fc in iter_fcurves(nt_.animation_data.action):
        for kp in fc.keyframe_points:
            if int(kp.co.x) == T1 - 1: kp.interpolation = 'CONSTANT'
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.3

def face(f, rig=GIRL, smile=0.0, jaw=0.0, brow=0.0, squint=0.0):
    key_face(rig, f, smile=smile, jaw=jaw, brow=brow, squint=squint)
def bark_face(f0, f1, n=3, rig=GIRL, open_=0.95):
    """barks: jaw snaps open n times with a snarl (brows down, lips up)"""
    L = (f1 - f0) / n
    for i in range(n):
        a = f0 + i * L
        face(round(a), rig, smile=-0.4, jaw=0.15, brow=-1.0, squint=0.5)
        face(round(a + L * 0.25), rig, smile=-0.8, jaw=open_, brow=-1.0, squint=0.7)
        face(round(a + L * 0.6), rig, smile=-0.6, jaw=0.35, brow=-1.0, squint=0.6)
    face(round(f1), rig, smile=-0.5, jaw=0.2, brow=-1.0, squint=0.5)
def growl_face(f0, f1, rig=GIRL):
    for f in range(f0, f1 + 1, 10):
        face(f, rig, smile=-0.75 - 0.15 * math.sin(f), jaw=0.28 + 0.06 * math.sin(f * 0.9), brow=-1.0, squint=0.6)

# ================================================================== the dogs: NLA clips + object paths
ACT = {}
for a in bpy.data.actions:
    for k in ("Bark", "Die", "Eat", "IDdle", "Run", "Sit", "Stand up", "Walkl"):
        if "|" + k in a.name: ACT[k] = a
CLIPLEN = {k: a.frame_range[1] - a.frame_range[0] for k, a in ACT.items()}
for d in DOGS.values():
    d.animation_data_clear(); ad = d.animation_data_create()
    ad.action = bpy.data.actions.new(d.name + "_move")
    for pb in d.pose.bones: pb.rotation_mode = 'QUATERNION'
for a in list(ACT.values()): a.use_fake_user = True
DOG_Z = {n: d.location.z for n, d in DOGS.items()}
def dog_clip(dog, clip, f0, f1, speed=1.0, blend=8, start_at=0.0):
    """play `clip` from f0 to f1 (repeated), at real speed (glTF clips are 24 fps; the scene is 60 fps)"""
    ad = dog.animation_data or dog.animation_data_create()
    tr = ad.nla_tracks.new(); tr.name = "%s_%d" % (clip, f0)
    a = ACT[clip]
    st = tr.strips.new(clip + "_%d" % f0, int(f0), a)
    try:
        if a.slots: st.action_slot = a.slots[0]
    except Exception: pass
    st.action_frame_start = a.frame_range[0] + start_at * CLIPLEN[clip]; st.action_frame_end = a.frame_range[1]
    st.scale = 2.5 / speed
    seg = (st.action_frame_end - st.action_frame_start) * st.scale
    st.repeat = max(0.05, (f1 - f0) / max(1e-3, seg))
    st.blend_in = blend; st.blend_out = 0
    st.extrapolation = 'HOLD_FORWARD' if clip in ("Die", "Sit") else 'NOTHING'
    return st
def dog_hold(dog, clip, frame_in_clip, f0, f1, blend=8):
    """hold one pose of a clip (e.g. the lying end of Die) from f0 to f1"""
    ad = dog.animation_data or dog.animation_data_create()
    tr = ad.nla_tracks.new(); a = ACT[clip]
    st = tr.strips.new("%s_hold_%d" % (clip, f0), int(f0), a)
    try:
        if a.slots: st.action_slot = a.slots[0]
    except Exception: pass
    st.action_frame_start = frame_in_clip - 1; st.action_frame_end = frame_in_clip
    st.repeat = 1.0; st.scale = max(1.0, float(f1 - f0))
    st.blend_in = blend; st.extrapolation = 'NOTHING'
    return st
def dog_key(dog, f, xy, yaw_deg, z=None):
    dog.location = (xy[0], xy[1], DOG_Z[dog.name] if z is None else z); dog.rotation_euler = (0, 0, math.radians(yaw_deg))
    dog.keyframe_insert("location", frame=f); dog.keyframe_insert("rotation_euler", frame=f)
def yaw_to(a, b):
    a = Vector(a); b = Vector(b); d = b.to_2d() - a.to_2d(); return math.degrees(math.atan2(d.x, -d.y))
def dog_path(dog, pts, face_path=True, yaw_override=None, step=2):
    """pts = [(frame, (x, y))...]; keyed every `step` frames along a PCHIP path, heading along the path"""
    fx = pchip([(f, p[0]) for f, p in pts]); fy = pchip([(f, p[1]) for f, p in pts])
    f0, f1 = pts[0][0], pts[-1][0]; prev = None
    for f in list(range(f0, f1, step)) + [f1]:
        p = (fx(f), fy(f))
        a = (fx(max(f0, f - 3)), fy(max(f0, f - 3))); b = (fx(min(f1, f + 3)), fy(min(f1, f + 3)))
        if yaw_override is not None: yw = yaw_override(f)
        elif (Vector(b) - Vector(a)).length > 1e-3: yw = yaw_to(a, b)
        else: yw = prev if prev is not None else 0.0
        if prev is not None:
            while yw - prev > 180: yw -= 360
            while yw - prev < -180: yw += 360
        prev = yw
        dog_key(dog, f, p, yw)
def dog_vis(dog, f, show):
    for o in [dog] + list(dog.children): vis(o, f, show)

# ================================================================== light eras (world, sun, moon, fills)
WN = sc.world.node_tree
SKY = WN.nodes["SKY"]; AMB = WN.nodes["AMB"]; SKYBG = WN.nodes["SKYBG"]
DM = O["SkyDome"].data.materials[0].node_tree; DR = DM.nodes["DOMERAMP"]; DEM = DM.nodes["DOMEEM"]
SUN, MOON, KF, FK = O["Sun"], O["Moon"], O["KennelFill"], O["FaceKey"]
GM = O["Ground"].data.materials[0].node_tree; SNOW = GM.nodes["SNOW"]
ERA = {   # dome low, dome high, amb colour, amb strength, sun, moon, kennel fill
    "night":  ((0.10, 0.20, 0.55), (0.02, 0.05, 0.22), (0.35, 0.48, 1.0), 0.40, 0.0, 2.6, 30.0),
    "blizz":  ((0.18, 0.30, 0.62), (0.05, 0.10, 0.32), (0.45, 0.58, 1.0), 0.50, 0.0, 2.3, 22.0),
    "morning": ((0.95, 0.75, 0.55), (0.25, 0.55, 0.95), (0.8, 0.85, 1.0), 0.7, 2.2, 0.0, 10.0),
    "day":    ((0.80, 0.93, 1.0), (0.08, 0.45, 0.98), (0.75, 0.85, 1.0), 0.85, 3.6, 0.0, 6.0),
    "dusk":   ((1.0, 0.55, 0.30), (0.20, 0.18, 0.55), (0.85, 0.6, 0.6), 0.55, 1.2, 0.3, 14.0),
}
def era(f, name):
    lo, hi, ac, ast, sun, moon, kf = ERA[name]
    DR.color_ramp.elements[0].color = (*lo, 1); DR.color_ramp.elements[1].color = (*hi, 1)
    for el in DR.color_ramp.elements: el.keyframe_insert("color", frame=f)
    AMB.inputs["Color"].default_value = (*ac, 1); AMB.inputs["Color"].keyframe_insert("default_value", frame=f)
    AMB.inputs["Strength"].default_value = ast; AMB.inputs["Strength"].keyframe_insert("default_value", frame=f)
    SUN.data.energy = sun; SUN.data.keyframe_insert("energy", frame=f)
    MOON.data.energy = moon; MOON.data.keyframe_insert("energy", frame=f)
    KF.data.energy = kf; KF.data.keyframe_insert("energy", frame=f)
def snow_cover(f, v):
    SNOW.outputs[0].default_value = v; SNOW.outputs[0].keyframe_insert("default_value", frame=f)
def sun_dir(f, elev, azim):
    SUN.rotation_euler = (math.radians(90 - elev), 0, math.radians(azim)); SUN.keyframe_insert("rotation_euler", frame=f)

# ================================================================== B1: found (night, the kennel, she lunges out at us)
b1a = 1
era(1, "night"); snow_cover(1, 1.0); sun_dir(1, 40, -30)
DOOR_X = 0.70; DOOR_Y = sc["DOOR_Y"]
GROUND[0] = 0.0
p_b1 = [(1, (0.70, 2.30)), (40, (0.70, 1.80)), (100, (0.70, 0.75)), (150, (0.72, -0.35)), (200, (0.95, -1.10)),
        (260, (0.55, -1.75)), (320, (-0.25, -1.85)), (T1 - 1, (-0.55, -1.60))]
gx = pchip([(f, p[0]) for f, p in p_b1]); gy = pchip([(f, p[1]) for f, p in p_b1])
path_b1 = lambda f: Vector((gx(f), gy(f), 0))
def yaw_b1(f):
    a = path_b1(max(1, f - 4)); b = path_b1(min(T1 - 1, f + 4)); d = b - a
    return math.degrees(math.atan2(d.x, -d.y)) if d.length > 1e-3 else 0.0
crawl(path_b1, yaw_b1, 1, T1 - 1, stride=0.40, hip_h=0.35, pitch=76.0, head_pitch=-62.0, step=2,
      head_yaw_fn=lambda f: 12 * math.sin(f / 23.0))
bark_face(1, 70, n=3); growl_face(72, 160); bark_face(WF(6) - 4, WF(7) + 14, n=2); growl_face(WF(7) + 16, T1 - 2)
blinks(GIRL, [130, 236, 300])
# the two dogs inside flank her and follow her out; the other two wait in the run
DB, DBr, DF, DW = DOGS["DogBlack"], DOGS["DogBrindle"], DOGS["DogFawn"], DOGS["DogWhite"]
dog_clip(DB, "Bark", 1, 120); dog_clip(DBr, "Bark", 1, 140, start_at=0.4)
dog_path(DB, [(1, (0.22, 2.50)), (110, (0.25, 2.25)), (150, (0.50, 1.05)), (200, (0.80, 0.05)), (250, (1.45, -0.45)), (300, (1.20, -1.10)), (T1 - 1, (0.45, -0.85))])
dog_clip(DB, "Walkl", 120, 300, speed=1.3); dog_clip(DB, "Bark", 296, T1 + 2)
dog_path(DBr, [(1, (1.18, 2.52)), (150, (1.15, 2.20)), (200, (0.78, 0.95)), (240, (0.85, 0.45)), (300, (0.95, 0.25)), (T1 - 1, (0.60, 0.0))])
dog_clip(DBr, "Walkl", 140, 310, speed=1.3); dog_clip(DBr, "Bark", 306, T1 + 2)
dog_path(DF, [(1, (-2.6, -2.4)), (200, (-2.4, -2.3)), (T1 - 1, (-1.9, -2.6))], yaw_override=lambda f: 60.0)
dog_clip(DF, "IDdle", 1, 200); dog_clip(DF, "Bark", 196, T1 + 2, start_at=0.2)
dog_path(DW, [(1, (3.3, -1.2)), (T1 - 1, (3.0, -1.5))], yaw_override=lambda f: -100.0)
dog_clip(DW, "IDdle", 1, 220); dog_clip(DW, "Bark", 216, T1 + 2, start_at=0.6)
# rescuers are off-screen in B1: their flashlight beams sweep in from behind the camera
def beam(name, loc, energy=350.0, size=24.0):
    bpy.ops.object.light_add(type='SPOT', location=loc); b = bpy.context.active_object; b.name = name
    b.data.energy = energy; b.data.spot_size = math.radians(size); b.data.spot_blend = 0.3; b.data.color = (1.0, 0.95, 0.82)
    b.data.shadow_soft_size = 0.03
    tg = bpy.data.objects.new(name + "_Tgt", None); sc.collection.objects.link(tg)
    c = b.constraints.new('TRACK_TO'); c.target = tg; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    return b, tg
BM1, BT1 = beam("SearchBeam1", (1.6, -5.2, 1.55)); BM2, BT2 = beam("SearchBeam2", (-0.6, -5.6, 1.6))
for f, p1, p2 in ((1, (0.3, 1.8, 0.3), (1.3, 2.2, 0.6)), (40, (0.8, 1.3, 0.3), (0.5, 1.6, 0.4)), (100, (0.7, 0.5, 0.3), (0.9, 0.8, 0.3)),
                  (160, (0.8, -0.4, 0.2), (0.6, -0.2, 0.3)), (230, (0.9, -1.2, 0.2), (0.5, -1.4, 0.2)), (290, (0.3, -1.8, 0.2), (-0.1, -1.6, 0.3)),
                  (T1 - 14, (-0.4, -1.7, 0.3), (-0.6, -1.5, 0.3))):
    BT1.location = p1; BT1.keyframe_insert("location", frame=f); BT2.location = p2; BT2.keyframe_insert("location", frame=f)
for b in (BM1, BM2):
    b.data.keyframe_insert("energy", frame=T1); b.data.energy = 0.0; b.data.keyframe_insert("energy", frame=T1 + 1)
    set_interp(b.data, 'CONSTANT')

# ================================================================== B2: years earlier, the blizzard; she crawls in; the black dog
era(T1, "blizz"); snow_cover(T1, 1.0)
for d in (DF, DW, DBr): dog_vis(d, 1, True); dog_vis(d, T1, False)
G2_START = Vector((3.4, -3.1, 0)); G2_KNEEL = Vector((0.72, -0.70, 0))
F_WALK1 = WF(18) - 6      # "crawled"
# small girl stumbling through the snow (standing walk at scale 0.8, positions in her armature space)
wp = [(T1, G2_START), (F_WALK1, G2_KNEEL)]
def path2(f):
    u = smooth((f - T1) / (F_WALK1 - T1)) * 0.25 + 0.75 * (f - T1) / (F_WALK1 - T1)
    w = G2_START.lerp(G2_KNEEL, max(0.0, min(1.0, u)))
    return LOC(w, f)
yaw2 = yaw_to(G2_START, G2_KNEEL)
HG.walk(path2, lambda f: yaw2, T1, F_WALK1, stride=0.55, lift=0.06, bob=0.02, crouch=0.05, lean=14.0)
for f in range(T1, F_WALK1 + 1, 4):        # hunched, shivering
    key_spine(GC, f, flex=14 + 2 * math.sin(f * 1.7), twist=3 * math.sin(f * 2.3), side=2 * math.sin(f * 3.1))
    key_head(GC, f, 5 * math.sin(f / 17.0), 8 + 2 * math.sin(f * 2.0))
    face(f, smile=-0.3, jaw=0.05 + 0.05 * abs(math.sin(f * 2.2)), brow=0.6, squint=0.3)
# arms hug the body: hands on the opposite upper arms, forearms crossed in front of the chest
def hug(f):
    fs(f)
    for s, o in (("L", "R"), ("R", "L")):
        ua = Wh(GIRL, "upperarm01." + o).lerp(Wh(GIRL, "lowerarm01." + o), 0.55)
        fw = fwd_of(yaw2); sg = 1 if s == "L" else -1
        P = ua + fw * 0.045 * SC() + Vector((0, 0, 0.0))
        apply_pose(GIRL, s, "cup_hold", f)
        place_hand(GIRL, s, f, P, (Wh(GIRL, "upperarm01." + o) - Wh(GIRL, "upperarm01." + s)).normalized(), (Vector((0, 0, 1)) + fw * 0.3).normalized(), skin=0.03)
        key_pole(GC, s, f, LOC(Wh(GIRL, "lowerarm01." + s) + left_of(yaw2) * sg * 0.3 + Vector((0, 0, -0.2))), kind="elbow")
def girl_hang(f, s_, yaw, swing=0.04, lift=0.06):
    """arms hanging close to the body, elbows a little bent, hunched against the cold (armature space: she is scaled)"""
    fs(f); sh = LOC(Wh(GIRL, "upperarm01." + s_)); fw = fwd_of(yaw); sg = 1 if s_ == "L" else -1
    lat = Vector((-fw.y, fw.x, 0)) * sg
    Wp = sh + Vector((0, 0, -0.44 + lift)) + lat * 0.03 + fw * (0.07 + swing)
    d = (Vector((0, 0, -1)) + fw * 0.35).normalized()
    apply_pose(GIRL, s_, "relaxed", f)
    HG.key_hand(s_, f, Wp, d, -lat, pole=sh + Vector((0, 0, -0.3)) - fw * 0.5 + lat * 0.25)
for i, f in enumerate(range(T1, F_WALK1 + 4, 8)):
    for s_ in "LR": girl_hang(f, s_, yaw2, swing=0.05 * math.sin(i * 1.3 + (0 if s_ == "L" else math.pi)))
blinks(GIRL, [T1 + 30, T1 + 70])
# she drops to hands and knees at the door and crawls in
F_IN0 = F_WALK1 + 18
quad_pose(F_IN0, G2_KNEEL + Vector((0, 0.05, 0)), yaw_to(G2_KNEEL, (0.70, 1.2)), hip_h=0.36, pitch=74, head_pitch=-40)
p_b2 = [(F_IN0, (0.72, -0.65)), (WF(21), (0.70, 0.10)), (WF(23), (0.68, 0.95)), (WF(25) - 10, (0.55, 1.55))]
g2x = pchip([(f, p[0]) for f, p in p_b2]); g2y = pchip([(f, p[1]) for f, p in p_b2])
path_b2 = lambda f: Vector((g2x(f), g2y(f), 0))
F_IN1 = WF(25) - 10
crawl(path_b2, lambda f: 2.0, F_IN0 + 2, F_IN1, stride=0.36, hip_h=0.35, pitch=76, head_pitch=-40, step=2)
# the black dog lies in the straw (the end pose of its Die clip), she curls up against its belly
dog_vis(DB, T1, True)
dog_path(DB, [(T1, (0.04, 2.40)), (WF(31) + 36, (0.04, 2.40))], yaw_override=lambda f: 150.0)
dog_hold(DB, "Die", ACT["Die"].frame_range[1], T1, WF(31) + 50)
# lying curled on her side (left side down), facing the camera side (+x / -y), knees drawn up
def lie(f, P, yaw, curl=1.0, head_lift=0.0):
    HG.key_root(f, LOC(Vector((P.x, P.y, 0)), f) + Vector((0, 0, 0.13)), yaw=yaw, flex=8 * curl, side=-88)
    key_spine(GC, f, flex=28 * curl, twist=0, side=0)
    key_head(GC, f, 0, 15 * curl - head_lift, 0)
    fs(f)
    fwv = fwd_of(yaw); lf = left_of(yaw)
    for s in "LR":
        sg = 1 if s == "L" else -1
        hp = Wh(GIRL, "upperleg01." + s)
        A = Vector((hp.x, hp.y, 0.0)) + fwv * 0.25 * SC() - fwv * 0.05 + Vector((0, 0, 0.08 + (0.12 if s == "R" else 0.0)))
        a = HG.ankle[s]
        Al = LOC(A)
        M = Matrix.Translation(Al) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(-88), 4, 'Y') @ Matrix.Translation(-a) @ GC.rest("IK_foot." + s)
        GC.key_world("IK_foot." + s, f, M)
        key_pole(GC, s, f, LOC(Wh(GIRL, "upperleg01." + s) + fwv * 0.7 + Vector((0, 0, 0.1))), kind="knee")
        sh = Wh(GIRL, "upperarm01." + s)
        Hp = Vector((sh.x, sh.y, 0)) + fwv * 0.22 * SC() + (Vector((0, 0, 0.0)) if s == "L" else lf * 0.05)
        surface_hand(GC, s, f, Vector((Hp.x, Hp.y, 0.0 if s == "L" else 0.12)), fwv, pose="relaxed", skin=0.012, normal=(0, 0, -1))
        key_pole(GC, s, f, LOC(sh - fwv * 0.3 + Vector((0, 0, -0.2))), kind="elbow")
LIE_P = Vector((0.50, 1.80, 0)); LIE_YAW = 60.0
F_LIE = WF(26)
def curl(f, P, yaw, breathe=0.0, head_lift=0.0):
    """curled up like a dog against the black dog: knees under her, chest folded over the thighs, forearms on the straw,
    her cheek resting on her forearms (face turned to the camera side)"""
    hands = {"L": P + fwd_of(yaw) * 0.42 + left_of(yaw) * 0.12, "R": P + fwd_of(yaw) * 0.40 - left_of(yaw) * 0.10}
    quad_pose(f, P, yaw, hip_h=0.26 + breathe, pitch=86 - head_lift * 0.5, arch=-6, head_pitch=-56 - head_lift, head_yaw=-18, head_roll=-6,
              hands=hands, knees={"L": P + left_of(yaw) * 0.10 + fwd_of(yaw) * 0.10, "R": P - left_of(yaw) * 0.10 + fwd_of(yaw) * 0.10})
quad_pose(F_IN1 + 10, Vector((0.55, 1.62, 0)), 40.0, hip_h=0.33, pitch=72, head_pitch=-35)
curl(F_LIE, LIE_P, LIE_YAW)
for i, f in enumerate(range(F_LIE + 24, WF(29) + 1, 24)): curl(f, LIE_P, LIE_YAW, breathe=0.008 * (i % 2))
face(F_IN1, smile=-0.2, jaw=0.08, brow=0.8, squint=0.2); face(F_LIE + 30, smile=0.1, jaw=0.02, brow=0.3)
eyes_closed(GIRL, F_LIE + 30, WF(28) + 14, ramp=12)

# ================================================================== B3: she stays (morning), the time-lapse of five years
F_WAKE = WF(28) + 4
era(WF(28) - 20, "blizz"); era(WF(28) + 40, "morning"); sun_dir(WF(28), 8, 100)
curl(F_WAKE + 16, LIE_P, LIE_YAW, head_lift=14)
face(F_WAKE + 16, smile=0.0, jaw=0.0, brow=0.2)
F_OUT0 = WF(31) + 6; F_OUT1 = WF(33) + 24
quad_pose(F_OUT0, Vector((0.62, 1.60, 0)), 0.0, hip_h=0.34, pitch=76, head_pitch=-45)
for d in (DF, DW, DBr): dog_vis(d, F_OUT1, True)
p_b3 = [(F_OUT0 + 2, (0.66, 1.55)), (F_OUT1, (0.72, -0.60)), (WF(38), (1.9, -2.0)), (WF(40), (1.0, -4.0)), (WF(40) + 36, (-1.9, -3.4)),
        (WF(41) - 6, (-1.2, -2.4))]
g3x = pchip([(f, p[0]) for f, p in p_b3]); g3y = pchip([(f, p[1]) for f, p in p_b3])
path_b3 = lambda f: Vector((g3x(f), g3y(f), 0))
def yaw_b3(f):
    a = path_b3(max(F_OUT0 + 2, f - 4)); b = path_b3(min(WF(41) - 6, f + 4)); d = b - a
    return math.degrees(math.atan2(d.x, -d.y)) if d.length > 1e-3 else 0.0
crawl(path_b3, yaw_b3, F_OUT0 + 2, WF(41) - 6, stride=0.55, hip_h=0.35, pitch=74, head_pitch=-50, step=2, lift_h=0.07, lift_k=0.05)
# the pack runs with her (time-lapse: everybody fast)
def follow(dog, off_back, off_side, f0, f1, clip="Run", speed=1.0, lead=None):
    pts = [] if lead is None else [lead]
    for f in range(f0 if lead is None else lead[0] + 40, f1 + 1, 10):
        yw = yaw_b3(f); p = path_b3(f) - fwd_of(yw) * off_back + left_of(yw) * off_side
        # round 3: keep clear of the bowls (0.6 m) and of the girl (0.85 m)
        for c, r in (((-1.15, -3.05), 0.6), ((-0.55, -2.95), 0.6), ((path_b3(f).x, path_b3(f).y), 0.85)):
            v = Vector((p.x - c[0], p.y - c[1], 0))
            if v.length < r: p = Vector((c[0], c[1], 0)) + (v.normalized() if v.length > 1e-3 else left_of(yw)) * r
        pts.append((f, (p.x, p.y)))
    dog_path(dog, pts); dog_clip(dog, clip, f0, f1, speed=speed)
    return pts[-1]
F_FE = WF(40) + 30     # round 3: three dogs peel off east at the end of the time-lapse (out of shot) and walk to their B4 spots
FE = {}
FE["DogBlack"] = follow(DB, 1.2, 0.8, F_OUT0 + 40, F_FE, clip="Walkl", speed=1.6, lead=(WF(31) + 36, (0.04, 2.40)))
FE["DogFawn"] = follow(DF, 0.8, 0.95, F_OUT1, F_FE, clip="Walkl", speed=1.6)
FE["DogBrindle"] = follow(DBr, 1.6, -0.1, F_OUT1, F_FE, clip="Walkl", speed=1.6)
FE["DogWhite"] = follow(DW, 1.4, 1.1, F_OUT1, F_FE, clip="Walkl", speed=1.6)
# seasons: snow melts -> green summer -> orange autumn -> bare -> snow, twice; the sun swings round fast
LEAVES = [o for o in O if o.name.startswith("SeasonLeaves")]
LEAF_T = []
for o in LEAVES:
    for m in o.data.materials:
        n = m.node_tree.nodes.get("LEAFTINT")
        if n and n not in LEAF_T: LEAF_T.append(n)
def leaves(f, size, col):
    for o in LEAVES:
        o.scale = (size, size, size); o.keyframe_insert("scale", frame=f)
    for n in LEAF_T:
        n.inputs['B'].default_value = (*col, 1); n.inputs['B'].keyframe_insert("default_value", frame=f)
# leaves scale about the crown: put each leaves object's origin at the crown centre
for o in LEAVES:
    vs = [v.co for v in o.data.vertices]; c = sum(vs, Vector()) / len(vs)
    o.data.transform(Matrix.Translation(-c)); o.location = c
TL0, TL1 = WF(33), WF(40)
seasons = [(0.0, "winter"), (0.12, "spring"), (0.25, "summer"), (0.38, "autumn"), (0.48, "winter"), (0.6, "spring"), (0.72, "summer"),
           (0.84, "autumn"), (0.95, "winter")]
SEAS = {"winter": (1.0, 0.0, (0.9, 1.25, 0.5)), "spring": (0.25, 0.7, (0.9, 1.3, 0.45)), "summer": (0.0, 1.0, (0.75, 1.25, 0.35)),
        "autumn": (0.0, 0.85, (1.6, 0.7, 0.15))}
GRASS = GM.nodes["GRASS"]
GRASSC = {"winter": ((0.10, 0.42, 0.06), (0.20, 0.55, 0.08)), "spring": ((0.12, 0.24, 0.08), (0.20, 0.33, 0.10)),
          "summer": ((0.10, 0.20, 0.07), (0.16, 0.28, 0.09)), "autumn": ((0.30, 0.17, 0.07), (0.42, 0.26, 0.10))}
def grass(f, sname):
    a_, b_ = GRASSC[sname]
    GRASS.inputs["A"].default_value = (*a_, 1); GRASS.inputs["A"].keyframe_insert("default_value", frame=f)
    GRASS.inputs["B"].default_value = (*b_, 1); GRASS.inputs["B"].keyframe_insert("default_value", frame=f)
leaves(1, 0.0, (0.9, 1.25, 0.5)); leaves(TL0, 0.0, (0.9, 1.25, 0.5))
snow_cover(TL0, 1.0)
for u, sname in seasons:
    f = round(TL0 + u * (TL1 - TL0)); sn, lv, lc = SEAS[sname]
    snow_cover(f, 1.0)   # director: the snow stays white in every frame (the time-lapse reads through the sun, the growth and the jacket)
snow_cover(TL1 + 10, 1.0); leaves(TL1 + 10, 0.0, (0.9, 1.25, 0.5))
era(TL0, "day")
for i, f in enumerate(range(TL0, TL1 + 1, 12)):
    sun_dir(f, 25 + 25 * math.sin(i * 0.9), -60 + i * 42)
sun_dir(TL1 + 20, 42, -35)

# ================================================================== B4: copying the dogs (bright winter day)
era(WF(41), "day")
G4 = Vector((-1.2, -2.4, 0)); Y4 = -25.0
F4 = WF(41)
D4 = Vector((-2.2, -2.05, 0))
# round 3: the fawn comes round BEHIND her (far side from the lens), through the gap between the bowls, then to its spot
dog_path(DF, [FE["DogFawn"], (WF(40) + 44, (-0.1, -3.3)), (WF(40) + 58, (-0.25, -2.3)), (WF(40) + 76, (-0.9, -1.5)), (F4 + 24, (-1.95, -1.95))])
dog_clip(DF, "Walkl", FE["DogFawn"][0], F4 + 28, speed=1.3)
dog_path(DF, [(F4 + 24, (-1.95, -1.95)), (F4 + 50, (D4.x, D4.y)), (WF(55), (D4.x, D4.y))], yaw_override=lambda f: -10.0)
dog_clip(DF, "IDdle", F4 + 24, WF(43)); dog_clip(DF, "Bark", WF(43), WF(46) + 10); dog_clip(DF, "Eat", WF(48), WF(52))
dog_clip(DF, "IDdle", WF(52), WF(55))
F_B4D = WF(41) + 50
for d, p, yw, way in ((DB, (1.6, -2.2), -100, [(0.9, -3.3)]), (DBr, (-2.9, -1.2), 40, [(0.5, -1.7), (-0.6, -0.6)]), (DW, (0.9, -1.3), -110, [(1.4, -2.8)])):
    f_, xy_ = FE[d.name]
    ws = [(round(f_ + (F_B4D - f_) * (k + 1) / (len(way) + 1)), w) for k, w in enumerate(way)]
    dog_path(d, [(f_, xy_)] + ws + [(F_B4D, p)])
    dog_clip(d, "Walkl", f_, F_B4D + 4, speed=1.3)
    dog_path(d, [(F_B4D, p), (WF(56), (p[0] + 0.2, p[1])), (WF(72) - 10, (p[0] + 0.2, p[1]))], yaw_override=lambda f, yw=yw: yw)
    dog_clip(d, "IDdle", F_B4D, WF(56), start_at=random.random() * 0.5)
def girl_hold(f0, f1, P, yaw, step=20, **kw):
    hh = kw.pop("hip_h", 0.35)
    for f in range(f0, f1 + 1, step):
        quad_pose(f, P, yaw, hip_h=hh + 0.005 * math.sin(f / 9.0), **kw)
girl_hold(F4, WF(44), G4, Y4, head_pitch=-50)
key_head(GC, WF(44), 35, -45)    # watches the barking dog
# she copies the bark: head up, barks
quad_pose(WF(45), G4, Y4, head_pitch=-70, arch=-6, head_yaw=10)
bark_face(WF(45) + 4, WF(47) + 10, n=3)
quad_pose(WF(47) + 12, G4, Y4, head_pitch=-60)
# the dog sniffs the snow, she sniffs the snow beside it
quad_pose(WF(49), G4, Y4, head_pitch=-10, pitch=80, hip_h=0.36)
quad_pose(WF(51), G4, Y4, head_pitch=-5, pitch=82, hip_h=0.37)
face(WF(49), squint=0.4, brow=-0.2)
# "stopped behaving like a normal child": a dog's head shake, then a growl at us
F_SH = WF(53)
for i, f in enumerate(range(F_SH, F_SH + 42, 5)):
    quad_pose(f, G4, Y4, head_pitch=-58, head_yaw=(28 if i % 2 else -28) * (1 - i / 10), head_roll=(18 if i % 2 else -18) * (1 - i / 10))
quad_pose(F_SH + 48, G4, Y4, head_pitch=-60, head_yaw=0)
growl_face(F_SH + 46, WF(55) + 2)
girl_hold(F_SH + 54, WF(55), G4, Y4, step=12, head_pitch=-62)
blinks(GIRL, [F4 + 20, WF(48), WF(55)])

# ================================================================== B5: eating like them, panting, licking, no words
B1P = O["Bowl1"].location.copy(); B2P = O["Bowl2"].location.copy()
B2P = Vector((-0.55, -2.95, 0)); O["Bowl2"].location = B2P
B1P = Vector((-1.15, -3.05, 0)); O["Bowl1"].location = B1P
for k in [o for o in O if o.name.startswith("Kib_Bowl")]:
    pass
F5 = WF(55) + 2
G5 = Vector((B2P.x, B2P.y + 0.56, 0)); Y5 = 0.0
p_b5 = [(F5, (G4.x, G4.y)), (WF(58) - 10, (G5.x, G5.y))]
g5x = pchip([(f, p[0]) for f, p in p_b5]); g5y = pchip([(f, p[1]) for f, p in p_b5])
crawl(lambda f: Vector((g5x(f), g5y(f), 0)), lambda f: Y4 + (Y5 - Y4) * smooth((f - F5) / (WF(58) - 10 - F5)), F5 + 2, WF(58) - 10, stride=0.38, hip_h=0.35, pitch=76, head_pitch=-50)
dog_path(DF, [(WF(55), (D4.x, D4.y)), (WF(58) - 10, (B1P.x, B1P.y + 0.64)), (WF(64), (B1P.x, B1P.y + 0.64))])
dog_clip(DF, "Walkl", WF(55), WF(58) - 10); dog_clip(DF, "Eat", WF(58) - 10, WF(61)); dog_clip(DF, "IDdle", WF(61), WF(66))
# face in the bowl (no hands): hands flat either side of the bowl, head down, eating bobs
F_EAT0, F_EAT1 = WF(58), WF(61) - 8
HW = {"L": Vector((B2P.x + 0.20, B2P.y + 0.12, 0)), "R": Vector((B2P.x - 0.20, B2P.y + 0.12, 0))}
for i, f in enumerate(range(F_EAT0, F_EAT1, 8)):
    quad_pose(f, G5 + Vector((0, 0.06, 0)), Y5, hip_h=0.37 + (0.015 if i % 2 else 0), pitch=80 + (2 if i % 2 else 0), arch=6, head_pitch=-44 + (4 if i % 2 else 0), hands=HW)
    face(f, jaw=0.25 if i % 2 else 0.05, smile=-0.2, squint=0.5)
# kibble scatter
kib = sorted([o for o in O if o.name.startswith("Kib_Bowl2")], key=lambda o: o.name)
for o in kib:      # the kibble sits in the moved bowl
    o.location.x += B2P.x - (-0.62); o.location.y += B2P.y - (-2.5)
for o in kib[:10]:
    a_ = random.uniform(0, 6.28); r_ = random.uniform(0.15, 0.32); f0 = random.randint(F_EAT0 + 4, F_EAT1 - 10)
    p0 = o.location.copy(); p1 = Vector((B2P.x + r_ * math.cos(a_), B2P.y + r_ * math.sin(a_), 0.008))
    o.keyframe_insert("location", frame=f0)
    for k_ in range(1, 9):
        u = k_ / 8; o.location = p0.lerp(p1, u) + Vector((0, 0, 0.09 * math.sin(math.pi * u))); o.keyframe_insert("location", frame=f0 + k_)
for o in [o for o in O if o.name.startswith("Kib_Bowl1")]:
    o.location.x += B1P.x - (-1.1); o.location.y += B1P.y - (-2.6)
# lifts her head, panting (fast small jaw + chest heave)
F_P0 = WF(61) - 4
for i, f in enumerate(range(F_P0, WF(62) + 10, 4)):
    quad_pose(f, G5, Y5, hip_h=0.355, pitch=76 + 2 * math.sin(i * 1.6), head_pitch=-48, arch=2 * math.sin(i * 1.6))
    face(f, jaw=0.45 + 0.15 * math.sin(i * 1.6), smile=0.0, brow=0.1, squint=0.2)
# licks the back of her right wrist like a dog grooming (sitting back on her heels, the hand raised to her mouth)
F_L0, F_L1 = WF(62) + 8, WF(64) + 10
def lick_pose(f, amt):
    quad_pose(f, G5, Y5, hip_h=0.36 - 0.04 * amt, pitch=76 - 24 * amt, head_pitch=-48 - 6 * amt, head_yaw=-8 * amt)
    if amt > 0.01:
        fs(f)
        eye = (Wh(GIRL, "eye.L") + Wh(GIRL, "eye.R")) / 2; hd = Wh(GIRL, "head")
        ff = (eye - hd); ff.normalize()
        mouth = Wh(GIRL, "tongue00") + ff * 0.045 * SC()
        sh = Wh(GIRL, "upperarm01.R"); Hrest = Vector((sh.x, sh.y, 0)) + fwd_of(Y5) * 0.03
        # palm down, fingers to her left: the back of the wrist sits 2-3 cm in front of and below the lips
        P = mouth + ff * 0.03 + Vector((0, 0, -0.045)) + left_of(Y5) * 0.07
        P = Hrest.lerp(P, amt)
        apply_pose(GIRL, "R", "relaxed", f)
        place_hand(GIRL, "R", f, P, Vector((0, 0, -1)), left_of(Y5), skin=0.012)
        key_pole(GC, "R", f, LOC(sh + Vector((0, 0, -0.25)) - left_of(Y5) * 0.3 + fwd_of(Y5) * 0.1), kind="elbow")
# (director note 6: the wrist lick crossed her face in the preview, so the no-hand fallback: a dog's lick of the lips)
TG = GIRL.pose.bones["tongue00"]
def tongue(f, out):
    TG.location = (0, out, 0); TG.keyframe_insert("location", frame=f)
tongue(1, 0.0); tongue(F_L0, 0.0)
for i, f in enumerate(range(F_L0, F_L1, 8)):
    quad_pose(f, G5, Y5, hip_h=0.36, pitch=74, head_pitch=-58 + (4 if i % 2 else 0), head_yaw=-6)
    lk = (i % 3 != 2)
    face(f, jaw=0.32 if lk else 0.12, smile=-0.1, squint=0.6, brow=0.0); tongue(f, 0.028 if lk else 0.0)
tongue(F_L1, 0.0)
# "lost the ability to properly speak": lips work, no words, frustration, a hoarse growl
F_S0 = WF(65)
girl_hold(F_S0, WF(72) - 6, G5, Y5, step=16, head_pitch=-62, head_yaw=-8)
rnd = random.Random(7)
for f in range(F_S0 + 8, WF(70), 7):
    face(f, jaw=rnd.uniform(0.05, 0.35), smile=rnd.uniform(-0.3, 0.1), brow=0.6, squint=0.2)
face(WF(70) + 4, jaw=0.1, brow=-0.6, smile=-0.4); growl_face(WF(70) + 10, WF(72) - 6)
blinks(GIRL, [F5 + 30, WF(63), WF(68)])
era(WF(66), "day"); era(WF(70), "dusk"); era(WF(72) - 4, "night"); snow_cover(WF(72), 1.0)

# ================================================================== B6: the van, the rescuers, the ring of dogs
VAN = O["Van"]; VP = VAN.location.copy()
def all_children(o): return [o] + [g for c in o.children for g in all_children(c)]
for o in all_children(VAN) + [O["LogoVan"]]:
    if o.type in ('MESH', 'LIGHT', 'CURVE'): vis(o, 1, False); vis(o, WF(66), True)
VAN.location = VP + Vector((10, 0, 0)); VAN.keyframe_insert("location", frame=WF(66))
VAN.location = VP; VAN.keyframe_insert("location", frame=WF(72) + 6)
HL = [O["HeadlightL"], O["HeadlightR"]]
for h in HL:
    h.data.energy = 0; h.data.keyframe_insert("energy", frame=WF(68)); h.data.energy = 300; h.data.keyframe_insert("energy", frame=WF(70))
# she snaps her head to the lights
quad_pose(WF(72) - 4, G5, Y5, head_pitch=-60, head_yaw=-8)
quad_pose(WF(72) + 8, G5, Y5, head_pitch=-62, head_yaw=-45)
face(WF(72) + 8, brow=0.9, jaw=0.2, squint=0.0)
# rescuers: out by the van's side, through the gate, toward her
for r in (R1, R2): rig_vis(r, 1, False); rig_vis(r, WF(72) - 30, True); rig_vis(r, T2, False)   # visible (and evaluated) before their props are attached
FR0 = WF(72) + 14; FR1 = WF(80) - 8
r1a, r1b = Vector((3.9, -6.7, 0)), Vector((-0.05, -4.1, 0))
r2a, r2b = Vector((4.6, -6.95, 0)), Vector((1.4, -4.8, 0))
def walk_line(H, ctrl, a, b, f0, f1, end_yaw=None):
    gate = Vector((2.3, -5.7, 0))
    pts = [(f0, a), ((f0 + f1) // 2, gate + Vector((0.0, -0.1, 0))), (f1, b)]
    px = pchip([(f, p.x) for f, p in pts]); py = pchip([(f, p.y) for f, p in pts])
    path = lambda f: Vector((px(f), py(f), 0))
    yf = yaw_from_path(path, f0, f1, end_yaw=end_yaw)
    stand(H, ctrl, f0 - 20, a, yf(f0)); stand(H, ctrl, f0, a, yf(f0))
    H.walk(path, yf, f0, f1, stride=0.72)
    walk_arms(ctrl, path, f0, f1, sides="L")
    return path, yf
p1, yf1 = walk_line(H1, C1, r1a, r1b, FR0, FR1, end_yaw=yaw_to(r1b, G5))
p2, yf2 = walk_line(H2, C2, r2a, r2b, FR0 + 12, FR1 + 14, end_yaw=yaw_to(r2b, G5))
# flashlight in Rescuer 1's right hand (Child Of the wrist via the calibrated wrap grip), aimed at the girl
FL1 = O["Flashlight1"]; FLB = O["Flashlight1_Beam"]
R_FL = wrap_rel(R1, "R", handle_local=Vector((0.0, 0.0, 0.0)))
# the beam: a separate spot that rides on the flashlight and always aims at the girl's face
GHT = bpy.data.objects.new("GirlHeadTgt", None); sc.collection.objects.link(GHT)
ch = GHT.constraints.new('CHILD_OF'); ch.target = GIRL; ch.subtarget = "head"; ch.inverse_matrix = Matrix.Identity(4)
FLB.parent = None; FLB.matrix_world = Matrix.Identity(4)
cl = FLB.constraints.new('COPY_LOCATION'); cl.target = FL1
tt = FLB.constraints.new('TRACK_TO'); tt.target = GHT; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
def carry(ctrl, H, rig, s, f, yaw, swing=0.12, out=0.06, lift=0.0, fwd_extra=0.0):
    """a carrying arm: hanging slightly forward, fist closed, palm facing in (the prop's long axis points forward)"""
    fs(f); sh = Wh(rig, "upperarm01." + s); fw = yaw_dir(yaw); sg = 1 if s == "L" else -1; lat = Vector((-fw.y, fw.x, 0)) * sg
    P = sh + Vector((0, 0, -0.50 + lift)) + lat * (0.06 + out) + fw * (0.10 + swing + fwd_extra)
    d = (Vector((0, 0, -1)) + fw * (0.35 + swing * 1.5 + fwd_extra * 2)).normalized()
    apply_pose(rig, s, "wrap_grip", f)
    H.key_hand(s, f, P, d, -lat, pole=sh + Vector((0, 0, -0.3)) - fw * 0.5 + lat * 0.25)
for f in range(FR0 - 20, WF(83) + 1, 6):
    yw = yf1(min(max(f, FR0), FR1))
    carry(C1, H1, R1, "R", f, yw, swing=0.12 + 0.05 * math.sin(f / 10.0), fwd_extra=0.08)
fs(FR0 - 22); key_basis(FL1, FR0 - 22, W(R1, "wrist.R") @ R_FL)
owner_switch(FL1, FR0 - 21, R1, "wrist.R")
FLB.data.energy = 0; FLB.data.keyframe_insert("energy", frame=FR0 - 22); FLB.data.energy = 150; FLB.data.keyframe_insert("energy", frame=FR0 - 20)
FLB.data.keyframe_insert("energy", frame=T2 - 1); FLB.data.energy = 0; FLB.data.keyframe_insert("energy", frame=T2)
# Rescuer 1 reaches out an open left hand ("take her away")
F_RE0 = FR1 - 6
def reach(f, amt):
    fs(f); sh = Wh(R1, "upperarm01.L"); tgt = Wh(GIRL, "head")
    d = (tgt - sh); d.z = 0; d.normalize()
    P = sh + Vector((0, 0, -0.5)).lerp(d * 0.5 + Vector((0, 0, -0.15)), amt)
    apply_pose(R1, "L", "relaxed" if amt < 0.5 else "open_alarm", f)
    place_hand(R1, "L", f, P + d * 0.05, Vector((0, 0, -1)).lerp(-d + Vector((0, 0, -0.5)), amt).normalized(), (d + Vector((0, 0, -0.6))).lerp(d, amt).normalized(), skin=0.0)
    key_pole(C1, "L", f, sh + Vector((0, 0, -0.35)) + Vector((-d.y, d.x, 0)) * 0.3 - d * 0.3, kind="elbow")
for f, amt in ((F_RE0, 0.0), (F_RE0 + 16, 0.7), (F_RE0 + 28, 1.0), (WF(83) - 8, 1.0)):
    reach(f, amt)
# the ring of dogs: they rush in and face out, barking, teeth bared; the black dog lunges at Rescuer 1
F_D0 = WF(80); F_D1 = WF(82)
RING = {"DogBlack": (0.62, 0.10), "DogFawn": (-0.85, 0.30), "DogBrindle": (0.05, 1.10), "DogWhite": (1.25, 1.0)}
STARTS = {"DogBlack": (1.8, -2.2), "DogFawn": (B1P.x, B1P.y + 0.64), "DogBrindle": (-2.7, -1.2), "DogWhite": (1.1, -1.3)}
for n, d in DOGS.items():
    dog_vis(d, WF(72) - 10, True)
    s0 = STARTS[n]; ro = RING[n]; tgt = (G5.x + ro[0], G5.y + ro[1])
    out_yaw = yaw_to(G5, tgt) if n != "DogBlack" else yaw_to(tgt, p1(FR1))
    dog_path(d, [(WF(72) - 10, s0), (F_D0, s0), (F_D0 + 34, tgt)])
    dog_path(d, [(F_D0 + 36, tgt), (F_D1 + 30, tgt)], yaw_override=lambda f, y=out_yaw: y)
    dog_clip(d, "IDdle", WF(72) - 10, F_D0); dog_clip(d, "Run", F_D0, F_D0 + 36); dog_clip(d, "Bark", F_D0 + 30, WF(85) + 10, start_at=random.random())
# the lunge (slow motion): the black dog springs 0.5 m at Rescuer 1 and back; he steps back, hands up
F_LG = WF(83) - 6
tgtB = (G5.x + RING["DogBlack"][0], G5.y + RING["DogBlack"][1]); dirB = (p1(FR1) - Vector((*tgtB, 0))).normalized()
lb = (tgtB[0] + dirB.x * 0.55, tgtB[1] + dirB.y * 0.55)
yB = yaw_to(tgtB, p1(FR1))
dog_path(DB, [(F_LG, tgtB), (F_LG + 30, lb), (F_LG + 70, tgtB), (WF(85) + 10, tgtB)], yaw_override=lambda f: yB)
dog_clip(DB, "Bark", F_LG, F_LG + 80, speed=0.45)
# round 3: the black dog's barks must read: an extra jaw opening (NLA Combine on top of the clip) on every one of its barks
JAW_T = [f for f in range(F_D0 + 30, WF(85), 26) if not (F_LG - 4 < f < F_LG + 70)] + [F_LG + 18]
ad_ = DB.animation_data; mv_ = ad_.action; mvs_ = ad_.action_slot
ja_ = bpy.data.actions.new("DogBlack_jaw"); ad_.action = ja_
pbj = DB.pose.bones["Jaw_M_027"]
def jawq(f, deg):
    a_ = math.radians(deg); pbj.rotation_quaternion = (math.cos(a_ / 2), 0, 0, -math.sin(a_ / 2)); pbj.keyframe_insert("rotation_quaternion", frame=f)
jawq(F_D0 + 20, 0)
for f in sorted(JAW_T):
    jawq(f - 5, 0); jawq(f, 24); jawq(f + 5, 22); jawq(f + 13, 0)
jawq(WF(85) + 12, 0)
ad_.action = mv_
try: ad_.action_slot = mvs_
except Exception: pass
trj = ad_.nla_tracks.new(); trj.name = "jaw"
stj = trj.strips.new("jaw", int(F_D0 + 20), ja_)
try: stj.action_slot = ja_.slots[0]
except Exception: pass
stj.blend_type = 'COMBINE'; stj.extrapolation = 'NOTHING'
stand(H1, C1, F_LG + 10, r1b, yf1(FR1))
stand(H1, C1, F_LG + 40, r1b - yaw_dir(yf1(FR1)) * 0.35, yf1(FR1), flex=-4)
for f in (F_LG + 26, F_LG + 60):
    fs(f)
    for s in "LR":
        sh = Wh(R1, "upperarm01." + s); fw = yaw_dir(yf1(FR1)); sg = 1 if s == "L" else -1
        if s == "R": continue
        apply_pose(R1, s, "open_alarm", f)
        place_hand(R1, s, f, sh + fw * 0.30 + Vector((0, 0, 0.12)) + Vector((-fw.y, fw.x, 0)) * sg * 0.1, fw, Vector((0, 0, 1)), skin=0.0)
        key_pole(C1, s, f, sh + Vector((0, 0, -0.4)) + Vector((-fw.y, fw.x, 0)) * sg * 0.4, kind="elbow")
quad_pose(WF(80), G5, Y5, head_pitch=-60, head_yaw=-30); growl_face(WF(80), WF(85))
girl_hold(WF(80) + 20, WF(85), G5, Y5, step=20, head_pitch=-62, head_yaw=-30, hip_h=0.30)
stand(H2, C2, FR1 + 30, r2b, yf2(FR1 + 14)); stand(H2, C2, WF(85), r2b, yf2(FR1 + 14))

# ================================================================== B7: the meat lure; the pack runs to it; a hand to sniff
MEAT = O["Meat"]
R_MEAT = wrap_rel(R2, "R", handle_local=Vector((0.0, 0.0, 0.0)))
F_TH0 = WF(87); F_REL = WF(89)
YW2 = None
def meat_hand(f, back):
    """back 0: carried at her side; 1: wound back behind the hip; -1: released forward at shoulder height"""
    yw = yf2(min(max(f, FR0 + 12), FR1 + 14))
    if back == 0: carry(C2, H2, R2, "R", f, yw, swing=0.08, out=0.13); return
    fs(f); sh = Wh(R2, "upperarm01.R"); fw = yaw_dir(yw); lat = Vector((-fw.y, fw.x, 0)) * -1
    if back > 0:
        P = sh + Vector((0, 0, -0.42)) - fw * 0.30 + lat * 0.14; d = (Vector((0, 0, -1)) - fw * 0.6).normalized()
    else:
        P = sh + Vector((0, 0, 0.10)) + fw * 0.52 + lat * 0.05; d = (fw + Vector((0, 0, 0.35))).normalized()
    apply_pose(R2, "R", "wrap_grip", f)
    H2.key_hand("R", f, P, d, -lat, pole=sh + Vector((0, 0, -0.4)) + lat * 0.4 - fw * 0.2)
for f in range(FR0 - 20, F_TH0, 6): meat_hand(f, 0.0)
# the throw: wind-up behind the hip, release forward at shoulder height, follow-through, arm back down
meat_hand(F_TH0, 0.0); meat_hand(F_REL - 18, 1.0); meat_hand(F_REL, -1.0); meat_hand(F_REL + 10, -1.0); meat_hand(F_REL + 34, 0.0)
stand(H2, C2, F_REL - 18, r2b, yf2(FR1 + 14), flex=-6); stand(H2, C2, F_REL + 2, r2b + yaw_dir(yf2(FR1 + 14)) * 0.15, yf2(FR1 + 14), flex=14)
fs(FR0 - 22); key_basis(MEAT, FR0 - 22, W(R2, "wrist.R") @ R_MEAT)
owner_switch(MEAT, FR0 - 21, R2, "wrist.R")
# release and the arc (keyed per frame), landing on the snow with a puff
LAND = Vector((-4.3, -2.0, 0.04)); F_LAND = F_REL + 40
owner_switch(MEAT, F_REL + 1, None)
fs(F_REL + 1); P0 = MEAT.matrix_world.translation.copy(); R0 = MEAT.matrix_world.to_quaternion()
for k_ in range(0, F_LAND - F_REL):
    u = k_ / (F_LAND - F_REL - 1)
    p = P0.lerp(LAND, u) + Vector((0, 0, 1.9 * math.sin(math.pi * u) * (1 - 0.3 * u)))
    M = Matrix.Translation(p) @ (R0 @ Quaternion((1, 0, 0), u * 6.0)).to_matrix().to_4x4()
    key_basis(MEAT, F_REL + 1 + k_, M)
key_basis(MEAT, F_LAND + 1, Matrix.Translation(LAND) @ Matrix.Rotation(0.3, 4, 'Z'))
MEAT.location = LAND; MEAT.keyframe_insert("location", frame=T2 + 5)
vis(MEAT, 1, False); vis(MEAT, FR0 - 22, True); vis(MEAT, T2, False)
# snow puff at the landing (a few hand-keyed snow clods)
puff_m = bpy.data.materials.get("M_Snow")
for i in range(10):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.03 + random.uniform(0, 0.03), subdivisions=2, location=LAND)
    o = bpy.context.active_object; o.name = "Puff%d" % i; o.data.materials.append(puff_m)
    a_ = i * 0.63; dv = Vector((math.cos(a_), math.sin(a_), 0)) * random.uniform(0.25, 0.5)
    vis(o, 1, False); vis(o, F_LAND, True); vis(o, F_LAND + 30, False)
    for k_ in range(0, 26, 2):
        u = k_ / 25; o.location = LAND + dv * u + Vector((0, 0, 0.35 * math.sin(math.pi * u))); o.scale = Vector((1, 1, 1)) * (1 - 0.6 * u)
        o.keyframe_insert("location", frame=F_LAND + k_); o.keyframe_insert("scale", frame=F_LAND + k_)
# the pack sprints after it and crowds round it
for i, (n, d) in enumerate(DOGS.items()):
    ro = RING[n]; tgt = (G5.x + ro[0], G5.y + ro[1]); end = (LAND.x + 0.45 * math.cos(i * 1.57 + 0.4), LAND.y + 0.45 * math.sin(i * 1.57 + 0.4))
    f0 = F_REL + 8 + {"DogBrindle": 0, "DogWhite": 5, "DogFawn": 10, "DogBlack": 18}[n]
    WAY = {"DogFawn": (-2.0, -1.6), "DogBrindle": (-1.6, -1.05), "DogWhite": (-0.6, -0.65)}.get(n)
    if n == "DogBlack": dog_path(d, [(WF(85) + 10, tgt), (f0, tgt), (f0 + 16, (-0.1, -1.55)), (f0 + 32, (-1.5, -1.05)), (f0 + 62, end)])
    else: dog_path(d, [(WF(85) + 10, tgt), (f0, tgt), (f0 + 22, WAY), (f0 + 50, end)])
    fe = f0 + (62 if n == "DogBlack" else 50)
    dog_clip(d, "Run", f0, fe + 2)
    dog_path(d, [(fe + 2, end), (T2, end)], yaw_override=lambda f, e=end: yaw_to(e, LAND))
    dog_clip(d, "Eat", fe, T2 + 2, start_at=random.random())
# the girl watches them go, then the kneeling rescuer offers his open hand; she creeps forward and sniffs it
quad_pose(F_LAND, G5, Y5, head_pitch=-55, head_yaw=60)
quad_pose(F_LAND + 18, G5, Y5, head_pitch=-55, head_yaw=40)
F_KN = WF(93) - 30
R1K = G5 + (Matrix.Rotation(math.radians(38), 3, 'Z') @ (r1b - G5).normalized()) * 1.55   # off the bowl line, so she never crawls through the bowl
kyaw = yaw_to(R1K, G5)
def kneel(H, ctrl, f, pos, yaw, amt, down="L"):
    """round 3: a real kneel. The `down` knee on the snow under the hip, that shin flat behind it (toes tucked); the other
    foot planted forward with its shin vertical; hips down at knee-on-ground + thigh height. amt 0 = standing at pos."""
    up = "R" if down == "L" else "L"
    fw = yaw_dir(yaw); lf = Vector((-fw.y, fw.x, 0)); B = ctrl.BN
    sd = 1 if down == "L" else -1
    hip = B["upperleg01." + down].head_local; kn = B["lowerleg01." + down].head_local; an = B["foot." + down].head_local
    thigh = (kn - hip).length; shin = (an - kn).length
    hip_z = 0.075 + thigh * 0.96
    z = H.root_head.z - 0.015 - (hip.z - hip_z) * amt
    H.key_root(f, Vector((pos.x, pos.y, z)), yaw=yaw, flex=6 + 6 * amt)
    aU = B["foot." + up].head_local; aD = B["foot." + down].head_local
    pU0 = pos - lf * sd * 0.12; pU1 = pos - lf * sd * 0.14 + fw * thigh * 0.92
    pU = pU0.lerp(pU1, amt)
    MU = Matrix.Translation(Vector((pU.x, pU.y, aU.z))) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Translation(-aU) @ ctrl.rest("IK_foot." + up)
    ctrl.key_world("IK_foot." + up, f, MU); key_pole(ctrl, up, f, pU1 + fw * 0.5 + Vector((0, 0, 0.9)), kind="knee")
    pD0 = pos + lf * sd * 0.12; pD1 = pos + lf * sd * 0.12 + fw * 0.04 - fw * shin * 0.93
    pD = pD0.lerp(pD1, amt); zD = aD.z + (0.115 - aD.z) * amt
    MD = Matrix.Translation(Vector((pD.x, pD.y, zD))) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(62 * amt), 4, 'X') @ Matrix.Translation(-aD) @ ctrl.rest("IK_foot." + down)
    ctrl.key_world("IK_foot." + down, f, MD); key_pole(ctrl, down, f, pos + lf * sd * 0.12 + fw * 0.9 + Vector((0, 0, 0.05 + 0.6 * (1 - amt))), kind="knee")
# after the lunge he walks round to her side (off the bowl line) and goes down on one knee
R1W = r1b - yaw_dir(yf1(FR1)) * 0.35
F_KW0 = F_KN - 92; F_KW1 = F_KN - 34
kp_ = [(F_KW0, R1W), ((F_KW0 + F_KW1) // 2, R1W.lerp(R1K, 0.5) + Vector((0.15, -0.12, 0))), (F_KW1, R1K)]
kpx = pchip([(f, p.x) for f, p in kp_]); kpy = pchip([(f, p.y) for f, p in kp_])
kpath = lambda f: Vector((kpx(f), kpy(f), 0))
kyf = yaw_from_path(kpath, F_KW0, F_KW1, end_yaw=kyaw)
stand(H1, C1, F_KW0 - 6, R1W, kyf(F_KW0))
H1.walk(kpath, kyf, F_KW0, F_KW1, stride=0.5)
walk_arms(C1, kpath, F_KW0, F_KW1, sides="L")
kneel(H1, C1, F_KN - 30, R1K, kyaw, 0.0, down="L"); kneel(H1, C1, F_KN + 16, R1K, kyaw, 1.0, down="L"); kneel(H1, C1, T2, R1K, kyaw, 1.0, down="L")
for f in range(F_KN + 16, T2, 40): look_at(C1, f, G5 + Vector((0, 0, 0.35)))
# his right hand keeps the flashlight low at his side, follows him down into the kneel, then sets it on the snow by his knee
fwK = yaw_dir(kyaw); lfK = Vector((-fwK.y, fwK.x, 0))
for f in range(WF(83) + 6, F_KN + 15, 6):
    yw_ = yf1(FR1) if f < F_KW0 else (kyf(min(f, F_KW1)) if f <= F_KW1 else kyaw)
    kn_ = 0.0 if f < F_KN - 30 else min(1.0, (f - F_KN + 30) / 46.0)
    carry(C1, H1, R1, "R", f, yw_, swing=0.10 + 0.10 * kn_, out=0.08, lift=0.12 * kn_, fwd_extra=0.08)
F_TD = F_KN + 24
PG = R1K - lfK * 0.36 + fwK * 0.22
fs(F_TD); sh = Wh(R1, "upperarm01.R")
apply_pose(R1, "R", "wrap_grip", F_TD)
H1.key_hand("R", F_TD, PG + Vector((0, 0, 0.09)), (fwK + Vector((0, 0, -0.4))).normalized(), lfK, pole=sh - lfK * 0.4 + Vector((0, 0, -0.2)) - fwK * 0.2)
fs(F_TD + 1); MT = FL1.matrix_world.copy()
owner_switch(FL1, F_TD + 2, None)
# lay the torch flat on the snow beside his right knee, pointing at her (long axis along the ground)
bb = [Vector(c) for c in FL1.bound_box]; dims = [max(v[i] for v in bb) - min(v[i] for v in bb) for i in range(3)]
ax = dims.index(max(dims)); ctr = sum(bb, Vector()) / 8
loc_axis = Vector([1.0 if i == ax else 0.0 for i in range(3)])
tip = (MT.to_3x3() @ loc_axis); tip.z = 0; tip.normalize()
q = tip.rotation_difference((fwK - lfK * 0.3).normalized())
Rm = (q.to_matrix() @ MT.to_3x3()).to_4x4()
# flatten: rotate so the long axis is horizontal
la = (Rm.to_3x3() @ loc_axis); la_h = Vector((la.x, la.y, 0)).normalized()
Rm = (la.rotation_difference(la_h).to_matrix() @ Rm.to_3x3()).to_4x4()
PGf = R1K - lfK * 0.42 + fwK * 0.12
MT = Matrix.Translation(PGf) @ Rm @ Matrix.Translation(-ctr)
zmin = min((MT @ Vector(c)).z for c in FL1.bound_box); MT.translation.z += 0.012 - zmin
key_basis(FL1, F_TD + 2, MT); key_basis(FL1, T2, MT)
# cleanup round: the torch on the snow is close to her face, so its beam drops to a soft glow
FLB.data.energy = 150; FLB.data.keyframe_insert("energy", frame=F_TD); FLB.data.energy = 12; FLB.data.keyframe_insert("energy", frame=F_TD + 12)
# his left arm: relaxed, elbow bent, the open palm held low at her nose height, fingers toward her
HANDK = R1K + fwK * 0.52 + lfK * 0.17 + Vector((0, 0, 0.40))
for f, amt in ((F_TD + 6, 0.0), (F_TD + 26, 0.6), (F_TD + 44, 1.0), (T2, 1.0)):
    fs(f); sh = Wh(R1, "upperarm01.L")
    P = (sh + Vector((0, 0, -0.42)) + fwK * 0.10).lerp(HANDK, amt)
    apply_pose(R1, "L", "relaxed", f)
    nrm = Vector((0, 0, -1)).lerp((Vector((0, 0, 1)) + fwK * 0.5).normalized(), amt).normalized()
    fdir = Vector((0, 0, -1)).lerp((fwK + Vector((0, 0, -0.15))).normalized(), amt).normalized()
    place_hand(R1, "L", f, P, -nrm if amt < 0.5 else nrm, fdir, skin=0.0)
    key_pole(C1, "L", f, sh + Vector((0, 0, -0.45)) + lfK * 0.35 - fwK * 0.15, kind="elbow")
# after setting the torch down, his right hand rests on his raised right knee
for f in (F_TD + 12, T2):
    fs(f); kn = Wh(R1, "lowerleg01.R"); sh = Wh(R1, "upperarm01.R")
    apply_pose(R1, "R", "relaxed", f)
    place_hand(R1, "R", f, kn + Vector((0, 0, 0.06)) + fwK * 0.02, Vector((0, 0, -1)), fwK, skin=0.01)
    key_pole(C1, "R", f, sh + Vector((0, 0, -0.3)) - lfK * 0.4, kind="elbow")
# the girl creeps to him and leans her face into his palm (her nose ~6 cm past the palm centre, above it)
y7 = yaw_to(R1K, G5) + 180.0
G7 = HANDK + fwK * 0.68; G7 = Vector((G7.x, G7.y, 0)); Y7 = yaw_to(G7, R1K)
quad_pose(WF(94), G5, Y5 + (Y7 - Y5) * 0.6, head_pitch=-55, head_yaw=0)
p7 = [(WF(94) + 6, G5), (WF(96) + 10, G7)]
p7x = pchip([(f, p.x) for f, p in p7]); p7y = pchip([(f, p.y) for f, p in p7])
crawl(lambda f: Vector((p7x(f), p7y(f), 0)), lambda f: Y7, WF(94) + 6, WF(96) + 10, stride=0.30, hip_h=0.35, pitch=76, head_pitch=-55, step=2)
for i, f in enumerate(range(WF(96) + 16, T2, 6)):
    lean = min(1.0, (f - WF(96) - 16) / 40.0)
    quad_pose(f, G7 - fwK * 0.02 * lean, Y7, head_pitch=-46 + (4 if i % 2 else 0) - 6 * lean, hip_h=0.34, pitch=78 + 6 * lean)
    face(f, brow=0.5, squint=0.3 if i % 2 else 0.1, jaw=0.05)
blinks(GIRL, [WF(86), WF(92)])
# Rescuer 2 straightens after the throw and watches
MOON.data.angle = math.radians(12.0)   # cleanup round: soft moon shadows in the night rescue (no hard light/shadow bars on the snow)
KF.data.energy = 30.0; KF.data.keyframe_insert("energy", frame=WF(72) + 30); KF.data.energy = 0.0; KF.data.keyframe_insert("energy", frame=WF(72) + 60)
# Rescuer 2 straightens after the throw, then backs off toward the gate to give the girl room (and leaves the two-shot clear)
stand(H2, C2, F_REL + 40, r2b, yf2(FR1 + 14))
R2E = Vector((1.9, -5.6, 0))
p2b = lambda f, a=r2b + yaw_dir(yf2(FR1 + 14)) * 0.15: a.lerp(R2E, max(0.0, min(1.0, (f - F_REL - 50) / 80.0)))
y2b = yaw_to(r2b, R2E)
H2.walk(p2b, lambda f: y2b, F_REL + 50, F_REL + 130, stride=0.5)
walk_arms(C2, p2b, F_REL + 50, F_REL + 130, sides="LR")
stand(H2, C2, F_REL + 140, R2E, yaw_to(R2E, G5)); stand(H2, C2, T2, R2E, yaw_to(R2E, G5))
for f in range(F_REL + 150, T2, 30): look_at(C2, f, G5 + Vector((0, 0, 0.3)))

# round 3 (should-fix "a shadow with no caster"): the shed's long moon shadow lay across the yard with the shed out of shot
SHED = O["Shed"]
for f, v in ((1, True), (WF(72) - 30, False)):
    SHED.visible_shadow = v; SHED.keyframe_insert("visible_shadow", frame=f)
set_interp(SHED, 'CONSTANT', "visible_shadow")

# ================================================================== B8: the clean room
ROOM_ERA = T2
O["ChairB"].location = (1.05, -1.4, 0); O["ChairB"].rotation_euler = (0, 0, math.radians(35))
TT = sc["TABLE_TOP"]
for nm, xy in (("Plate", (RX, 0.20)), ("Milk", (RX + 0.24, 0.10)), ("Glass", (RX + 0.24, 0.10)), ("Mug", (RX - 0.30, 0.06)), ("MugHandle", (RX - 0.30 + 0.05, 0.06)),
               ("LogoMug", (RX - 0.30, 0.06))):
    o = O[nm]; c = o.location
    o.location = (xy[0], xy[1], c.z)
for i in range(3):
    o = O["Food%d" % i]; o.location.y += 0.20
CHA = sc["ChairA_BB"]
SEAT = Vector(((CHA[0] + CHA[1]) / 2, (CHA[2] + CHA[3]) / 2 - 0.02, 0.50))   # hips on the seat centre, back near the chair back, 12 cm clear of the table edge
def sit(f, lean=0.0, head_pitch=4.0, head_yaw=0.0, head_roll=0.0, sniff=0.0):
    HG.key_root(f, LOC(Vector((SEAT.x, SEAT.y, 0)), f) + Vector((0, 0, SEAT.z + 0.07)), yaw=0.0, flex=-2 + lean * 0.4)
    key_spine(GC, f, flex=lean, twist=0)
    key_head(GC, f, head_yaw, head_pitch + sniff, head_roll)
    fs(f)
    for s in "LR":
        sg = 1 if s == "L" else -1
        kn = Vector((SEAT.x + sg * 0.11, SEAT.y - 0.36, 0))
        a = HG.ankle[s]
        A = Vector((kn.x, kn.y + 0.04, 0.09))
        M = Matrix.Translation(LOC(A)) @ Matrix.Rotation(math.radians(25), 4, 'X') @ Matrix.Translation(-a) @ GC.rest("IK_foot." + s)
        GC.key_world("IK_foot." + s, f, M)
        key_pole(GC, s, f, LOC(Vector((kn.x, kn.y - 0.6, 0.5))), kind="knee")
        sh = Wh(GIRL, "upperarm01." + s)
        Hp = Vector((SEAT.x + sg * (0.16 - lean * 0.002), 0.43 - lean * 0.002, TT + 0.0))   # v002: palms rest on the table top, never in it (the hand-fix pass lifts any dip)
        surface_hand(GC, s, f, Hp, Vector((-sg * 0.35, -1, 0)).normalized(), pose="flat_palm", skin=0.033, normal=(0, 0, -1))
        key_pole(GC, s, f, LOC(sh + Vector((sg * 0.25, 0.45, -0.35))), kind="elbow")
F8 = T2
sit(F8, 0, 4); sit(WF(101), 0, 2, head_yaw=-15); sit(WF(103), 0, 4, head_yaw=-25); sit(WF(105) - 6, 0, 4, head_yaw=0)
face(F8, smile=0.25, brow=0.2); face(WF(103), smile=0.15, brow=0.1)
# "but some of those behaviours": the head tilt and the dog sniffs at the air, then she sniffs the plate
sit(WF(105) + 10, 0, 0, head_roll=22)
for i, f in enumerate(range(WF(106), WF(109), 6)):
    sit(f, 2, -6 - (5 if i % 2 else 0), head_roll=22, head_yaw=5)
    face(f, squint=0.6 if i % 2 else 0.4, brow=-0.2, smile=-0.1)
sit(WF(109) + 30, 18, 16, head_roll=10)
for i, f in enumerate(range(WF(109) + 36, WF(111) + 10, 6)):
    sit(f, 22, 20 + (4 if i % 2 else 0), head_roll=6)
sit(WF(112) + 4, 8, 0, head_roll=14); sit(END, 6, -2, head_roll=16)
face(WF(112) + 4, brow=0.4, squint=0.1, smile=0.0); face(END, brow=0.4, squint=0.2, smile=0.05)
blinks(GIRL, [F8 + 40, WF(102), WF(110), END - 40])
for o in (MEAT, FL1): pass
for n, d in DOGS.items(): dog_vis(d, T2, False)

# ================================================================== the flashes (scene changes inside a light that fills the frame)
sc["T1"] = T1; sc["T2"] = T2
# relocate: in B1/B2 the rescuers are hidden; in B8 every dog is hidden
for r in (R1, R2):
    pass
for o in (O["Flashlight1"], O["Flashlight2"]):
    vis(o, 1, False)
vis(O["Flashlight1"], FR0 - 22, True); vis(O["Flashlight1"], T2, False)
vis(O["Blanket"], 1, False)
# ================================================================== v002: finger scan + correction (client rule: no fingers in surfaces)
# Every girl hand key: the lowest hand vertex (fingers, palm, wrist) must sit 1-3 mm above the snow / table top. Keys that dip are
# raised by the deficit (two passes, then the scan in review/finger_scan.txt checks every frame).
from mathutils.bvhtree import BVHTree
def _hand_fix():
    gb = GB; mfc = []
    for fc in iter_fcurves(gb.animation_data.action) if gb.animation_data and gb.animation_data.action else []:
        if fc.data_path.startswith("modifiers"): fc.mute = True; mfc.append(fc)
    masks = [m for m in gb.modifiers if m.type == 'MASK']
    for m in masks: m.show_viewport = False
    gi = {g.index for g in gb.vertex_groups if g.name.startswith(("finger", "metacarpal", "wrist")) and g.name[-2:] in (".L", ".R")}
    side_of = {g.index: g.name[-1] for g in gb.vertex_groups if g.index in gi}
    idx = {"L": [], "R": []}
    for v in gb.data.vertices:
        best = max(((g.weight, g.group) for g in v.groups if g.group in gi), default=None)
        if best and best[0] > 0.3: idx[side_of[best[1]]].append(v.index)
    dg0 = bpy.context.evaluated_depsgraph_get(); Gd = O["Ground"]; ge = Gd.evaluated_get(dg0); gm = ge.to_mesh()
    GT = BVHTree.FromPolygons([Gd.matrix_world @ v.co for v in gm.vertices], [pl.vertices[:] for pl in gm.polygons]); ge.to_mesh_clear()
    tb = O["Table"]; bbx = [tb.matrix_world @ Vector(c) for c in tb.bound_box]
    tx0, tx1 = min(v.x for v in bbx), max(v.x for v in bbx); ty0, ty1 = min(v.y for v in bbx), max(v.y for v in bbx)
    def surf(p):
        if tx0 < p.x < tx1 and ty0 < p.y < ty1: return TT
        loc, nn, ii, dd = GT.ray_cast(Vector((p.x, p.y, p.z + 1.0)), Vector((0, 0, -1)), 3.0)
        return loc.z if loc is not None else 0.0
    keyf = {s_: set(range(1, END + 1)) for s_ in "LR"}   # every frame
    fixed = 0
    for pass_ in range(5):
        for s_ in "LR":
            for f in sorted(keyf.get(s_, [])):
                if f < 1 or f > END: continue
                sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
                if gb.hide_render: continue
                e = gb.evaluated_get(dg); me = e.to_mesh(); M = gb.matrix_world
                pts = [M @ me.vertices[i].co for i in idx[s_] if i < len(me.vertices)]; e.to_mesh_clear()
                low = sorted(pts, key=lambda q: q.z)[:30]
                d = min(q.z - surf(q) for q in low) if low else 1.0
                on_table = f >= T2
                tgt = 0.0022 if on_table else 0.004
                if d < (0.0008 if on_table else 0.0015) and d > -0.25:
                    pb = GIRL.pose.bones["IK_hand." + s_]
                    Mi = pb.matrix.copy(); Mi.translation += GIRL.matrix_world.inverted().to_3x3() @ Vector((0, 0, tgt - d))
                    pb.matrix = Mi; pb.keyframe_insert("location", frame=f, group=pb.name); fixed += 1
    for fc in mfc: fc.mute = False
    for m in masks: m.show_viewport = True
    log("hand_fix raised", fixed, "keys")
_hand_fix()
GIRL["staged"] = True
quat_continuity(GIRL); quat_continuity(R1); quat_continuity(R2)
for d in DOGS.values(): quat_continuity(d)
sc["LOG"] = "\n".join(LOG[-400:])
# ================================================================== SFX events (synthesised bed, scripts/sfx.py), seconds from frame 1
SFX = []
def sfx(f, k, g=0.5, **kw): SFX.append(dict(t=round((f - 1) / 60.0, 3), k=k, g=g, **kw))
sfx(1, "wind", 0.25, d=(T1 - 1) / 60); sfx(T1, "wind", 0.45, d=(WF(28) - T1) / 60, p=1.3)
for f in (2, 24, 47): sfx(f, "bark", 0.8, p=1.35)                       # the girl's barks (higher, smaller voice)
for f in (8, 30, 58, 90, 112): sfx(f, "bark", 0.55, p=0.95, pan=-0.4)   # the black dog
for f in (16, 44, 76, 104, 134): sfx(f, "bark", 0.5, p=0.85, pan=0.4)   # the brindle
sfx(72, "growl", 0.6, d=1.4, p=1.3); sfx(WF(6) - 4, "bark", 0.8, p=1.35); sfx(WF(6) + 10, "bark", 0.7, p=1.35)
sfx(WF(7) + 16, "growl", 0.6, d=(T1 - WF(7) - 20) / 60, p=1.3)
sfx(110, "paws", 0.35, d=2.5); sfx(300, "bark", 0.4, p=0.9, pan=-0.6); sfx(330, "bark", 0.4, p=1.05, pan=0.6)
sfx(T1 - 8, "whoosh", 0.6, d=0.45); sfx(T2 - 8, "whoosh", 0.6, d=0.45)
for f in range(T1 + 10, F_WALK1, 26): sfx(f, "step_snow", 0.45, p=0.9)
sfx(F_IN0, "paws", 0.3, d=(F_IN1 - F_IN0) / 60, p=0.8); sfx(F_LIE + 10, "whimper", 0.35, p=1.4); sfx(F_LIE + 40, "breath", 0.25, d=1.2)
sfx(F_OUT0, "paws", 0.3, d=(F_OUT1 - F_OUT0) / 60, p=0.8); sfx(F_OUT1, "paws", 0.4, d=(WF(41) - F_OUT1) / 60, p=1.1)
sfx(TL0, "wind", 0.2, d=(TL1 - TL0) / 60, p=0.8)
for f in (WF(43) + 2, WF(43) + 22, WF(44) + 10): sfx(f, "bark", 0.65, p=0.9, pan=-0.3)
for f in (WF(45) + 6, WF(46) + 4, WF(47) + 2): sfx(f, "bark", 0.7, p=1.35)
sfx(WF(49), "sniff", 0.5, d=0.8, p=1.1); sfx(F_SH, "paws", 0.2, d=0.6, p=1.5); sfx(F_SH + 46, "growl", 0.6, d=(WF(55) - F_SH - 44) / 60, p=1.3)
sfx(F5, "paws", 0.3, d=(WF(58) - F5) / 60, p=0.9); sfx(F_EAT0, "crunch_bowl", 0.5, d=(F_EAT1 - F_EAT0) / 60)
sfx(WF(58), "crunch_bowl", 0.3, d=1.0, pan=-0.4); sfx(F_P0, "pant", 0.55, d=(F_L0 - F_P0) / 60, p=1.25); sfx(F_P0 + 10, "pant", 0.35, d=1.2, p=0.85, pan=-0.4)
sfx(F_L0 + 26, "breath", 0.3, d=0.9, p=1.4)
for f in (F_S0 + 10, F_S0 + 40, F_S0 + 70): sfx(f, "whimper", 0.3, d=0.4, p=1.2)
sfx(WF(70) + 10, "growl", 0.5, d=(WF(72) - WF(70) - 14) / 60, p=1.3)
sfx(WF(66), "engine", 0.45, d=(WF(72) + 50 - WF(66)) / 60); sfx(WF(72) + 46, "thud", 0.5, p=1.3); sfx(WF(72) + 56, "thud", 0.45, p=1.2)
sfx(WF(72), "wind", 0.25, d=(T2 - WF(72)) / 60)
for f in range(FR0, FR1, 24): sfx(f, "step_snow", 0.4); sfx(f + 12, "step_snow", 0.35, p=1.1)
sfx(F_D0, "paws", 0.5, d=0.7, p=1.2)
for i, f in enumerate(range(F_D0 + 30 + 13, WF(85), 26)): sfx(f, "bark", 0.55, p=(1.0, 1.08, 0.92)[i % 3], pan=(-0.5, 0.5, -0.2)[i % 3])
for f in JAW_T:
    if f != F_LG + 18: sfx(f - 1, "bark", 0.65, p=0.85, pan=0.15)
sfx(F_LG + 18, "bark", 0.9, d=0.4, p=0.7); sfx(F_LG + 10, "growl", 0.5, d=1.2, p=0.8); sfx(WF(80), "growl", 0.4, d=1.5, p=1.3)
sfx(F_REL - 2, "whoosh", 0.5, d=0.35); sfx(F_LAND, "thud", 0.6); sfx(F_LAND - 4, "paws", 0.5, d=1.2, p=1.1)
sfx(F_LAND + 50, "crunch_bowl", 0.25, d=1.5, pan=-0.6)
sfx(WF(97), "sniff", 0.5, d=0.8, p=1.2)
sfx(WF(106), "sniff", 0.45, d=0.7, p=1.2); sfx(WF(109) + 20, "sniff", 0.5, d=0.9, p=1.2)
json.dump(sorted(SFX, key=lambda e: e["t"]), open(os.path.join(os.path.dirname(HERE), "review", "sfx_events.json"), "w"), indent=0)
exec(open(HERE + "/02c_camera.py").read())
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("ANIM_OK", OUT)
