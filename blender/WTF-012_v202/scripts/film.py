"""WTF-012 v201 stage 2: cast, acting, screens, devices, camera (built to the client VO from the start).
blender -b set.blend --python film.py -- RIGS_DIR OUT.blend
VO beats (s): 0.00 Scientists grew | 2.62 living human brain cells | 4.96 and connected | 8.28 Whenever an enemy (8.80)
| 10.44 the computer sent | 14.12 Depending | 16.88 turn | 17.62 move forward | 18.58 shoot | 19.42 The cells were actually able
| 21.98 fire | 22.96 despite | 25.84 And these cells | 29.68 Scientists had grown | 30.90 blood | 31.34 donated | 32.90 CEO | 33.36 end."""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *
from char import *
from mathutils import Vector, Euler, Matrix
RIGS, OUT = sys.argv[sys.argv.index('--') + 1:][:2]
sc = bpy.context.scene
FEND = F(36.6)   # v202: live 2 s end card (CEO keeps acting under the credit)
sc.frame_start, sc.frame_end = 1, FEND
sc.render.fps = 60; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = 100
sc.render.engine = 'CYCLES'; sc.cycles.samples = 64; sc.cycles.use_denoising = True
C_CH = coll('CAST')
C_PR = bpy.data.collections['PROPS']; C_DEV = bpy.data.collections['DEVICES']

# ---------------- cast
MR, MRIG, MBODY, MC = append_char(os.path.join(RIGS, 'Main_rig.blend'), 'Main', C_CH, 'MAIN_ROOT')
OR_, ORIG, OBODY, OC = append_char(os.path.join(RIGS, 'Older_rig.blend'), 'Older', C_CH, 'OLDER_ROOT')
try:
    import hairfix; hairfix.apply(); print('HAIRFIX ok')
except Exception as e:
    print('HAIRFIX skipped', e)
MPOS = Vector((-0.70, -0.45, 0)); MROT = -75          # facing the camera (-Y), turned a little toward the bench centre
MR.location = MPOS; MR.rotation_euler = (0, 0, math.radians(MROT))
OPOS = Vector((1.92, -0.42, 0)); OROT = -118           # CEO beside the IV stand, facing the camera, a little toward the bench
OR_.location = OPOS; OR_.rotation_euler = (0, 0, math.radians(OROT))
bpy.context.view_layer.update()
MT = add_ik(MRIG, C_CH, 'M'); OT = add_ik(ORIG, C_CH, 'O')

def wpt(root, local):
    """character-local (x fwd, y left, z up) -> world"""
    return root.matrix_world @ Vector(local)
def bone_world(rig, b):
    return rig.matrix_world @ rig.pose.bones[P + b].head

# ---------------- body idle: breathing, weight shift, head look (spine/neck FK keys)
def idle(rig, f0, f1, look, seed=0.0, step=20):
    """look: function(frame)->(yaw, pitch, tilt, lean) in degrees"""
    for f in range(f0, f1 + 1, step):
        t = f / 60.0 + seed
        yaw, pitch, tilt, lean = look(f)
        br = math.sin(t * 1.6) * 1.2
        key_pose(rig, f, {'Spine': (br * 0.5 + lean * 0.3, yaw * 0.1, math.sin(t * 0.7) * 1.0),
                          'Spine1': (br * 0.5 + lean * 0.35, yaw * 0.15, 0), 'Spine2': (br * 0.3 + lean * 0.35, yaw * 0.2, 0),
                          'Neck': (pitch * 0.4, yaw * 0.35, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.5, tilt * 0.6),
                          'LeftUpLeg': (1.5, 0, 0), 'RightUpLeg': (1.5, 0, 0), 'LeftLeg': (-2.5, 0, 0), 'RightLeg': (-2.5, 0, 0)})

def seg(f, pts):
    """piecewise-smooth value from [(frame, value)]"""
    pts = sorted(pts)
    if f <= pts[0][0]: return pts[0][1]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if f <= b:
            u = (f - a) / (b - a); u = u * u * (3 - 2 * u)
            return tuple(x + (y - x) * u for x, y in zip(va, vb))
    return pts[-1][1]

# MAIN look track: (yaw +left/-right in rig space, pitch +down, tilt, lean)
# yaw > 0 turns his head toward his left = +X side = the bench centre / game monitor.
M_LOOK = [(F(0.0), (8, -4, 3, 0)), (F(1.2), (10, -6, 4, 2)), (F(2.4), (30, 8, 0, 4)),      # hook: wide-eyed, points at the culture
          (F(5.0), (38, 6, 0, 4)), (F(8.0), (44, 2, 0, 3)), (F(10.0), (44, 4, 0, 3)),      # watches the game monitor
          (F(13.6), (0, -2, 0, 0)), (F(14.3), (-30, 0, -3, 6)), (F(16.0), (-34, 2, -3, 8)),  # leans to the culture monitor (behind-right)
          (F(16.6), (40, 2, 0, 3)), (F(19.2), (42, 2, 0, 2)), (F(19.8), (6, -2, 3, 0)),   # back to the game, then to camera
          (F(21.7), (36, 0, 0, 2)), (F(22.7), (10, -6, 4, 0)), (F(23.6), (8, -3, 2, 0)),  # watches the kills, fist pump to camera
          (F(25.9), (55, 6, 0, 2)), (F(26.4), (10, 0, 0, 0)), (F(26.7), (-14, 0, 0, 0)), (F(27.0), (12, 0, 0, 0)),
          (F(27.3), (-12, 0, 0, 0)), (F(27.6), (8, -2, 2, 0)), (F(28.6), (50, 4, 0, 2)), (F(30.0), (40, 0, 0, 0)), (F(34.6), (42, 0, 0, 0))]
idle(MRIG, 1, FEND, lambda f: seg(f, M_LOOK), seed=0.3, step=12)
O_LOOK = [(1, (-10, 0, 0, 0)), (F(29.0), (-14, 0, 0, 0)), (F(31.0), (-30, 4, 0, 2)), (F(32.0), (4, -2, 3, 0)), (F(34.2), (6, -3, 3, 0)),
          (F(34.5), (4, 6, 0, 3)), (F(34.8), (4, -4, 0, 0)), (F(35.1), (4, 6, 0, 3)), (F(35.4), (4, -4, 0, 0)), (F(35.8), (-8, -2, -4, 0)), (F(36.6), (-4, -3, -2, 0))]   # laugh nods, then a head tilt
idle(ORIG, 1, FEND, lambda f: seg(f, O_LOOK), seed=1.7, step=12)

# ---------------- arms (IK, character-local targets). Rest (influence 0) = relaxed hanging arms.
def arm(T, root, side, f, local, pole_local, infl=1.0, M3=None):
    loc = wpt(root, local); pole = wpt(root, pole_local)
    if M3 is None:
        key_ik(T, side, f, loc, (0, 0, 0), pole, infl, rot_infl=0.0)
    else:
        key_ik_m(T, side, f, loc, M3, pole, infl)
def rest(T, root, side, f):
    tgt, po, ik, cr = T[side]
    ik.influence = 0.0; ik.keyframe_insert('influence', frame=f); cr.influence = 0.0; cr.keyframe_insert('influence', frame=f)

# hand orientation helper: world rotation for a hand whose palm faces `palm` and fingers point `fing` (world vectors)
def hand_rot(fing, palm, side):
    y = Vector(fing).normalized()            # mixamo hand bone: +Y along the fingers
    z = Vector(palm).normalized() * (1.0 if side == 'L' else -1.0)   # checked at 540 px: palms to camera
    x = y.cross(z).normalized(); z = x.cross(y).normalized()
    return Matrix((x, y, z)).transposed()

RW = MR.matrix_world.to_3x3()
def L2W(v): return RW @ Vector(v)
rest(MT, MR, 'L', 1); rest(MT, MR, 'R', 1)
grip(MRIG, 1, 'L', 'relaxed'); grip(MRIG, 1, 'R', 'relaxed')
# --- S6 (14.1-16.2): leans toward the culture monitor, right hand gestures at it (open palm, low)
arm(MT, MR, 'R', F(14.4), (0.28, -0.34, 1.12), (-0.3, -0.7, 0.9), infl=0.0)
arm(MT, MR, 'R', F(14.9), (0.28, -0.34, 1.12), (-0.3, -0.7, 0.9), infl=1.0)
grip(MRIG, F(14.4), 'R', 'relaxed'); grip(MRIG, F(14.9), 'R', 'open')
arm(MT, MR, 'R', F(16.1), (0.30, -0.36, 1.14), (-0.3, -0.7, 0.9), infl=1.0)
arm(MT, MR, 'R', F(16.8), (0.30, -0.36, 1.14), (-0.3, -0.7, 0.9), infl=0.0)
grip(MRIG, F(16.8), 'R', 'relaxed')
# --- S8 (19.4-23.4): hands-off proof: both open hands raised beside the shoulders, palms to the camera ("look, no hands")
FW = (MR.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
PALM_SIGN = float(os.environ.get('PALM_SIGN', '1'))
for sd, yl in (('L', 0.30), ('R', -0.30)):
    M3 = hand_rot(Vector((0, 0, 1)) + FW * 0.15, FW * PALM_SIGN, sd)
    arm(MT, MR, sd, F(19.5), (0.18, yl, 1.05), (-0.4, yl * 2.5, 0.8), infl=0.0, M3=M3)
    arm(MT, MR, sd, F(20.1), (0.20, yl, 1.36), (-0.4, yl * 2.5, 0.8), infl=1.0, M3=M3)
    grip(MRIG, F(19.5), sd, 'relaxed'); grip(MRIG, F(20.0), sd, 'open')
    arm(MT, MR, sd, F(21.6), (0.21, yl * 1.05, 1.38), (-0.4, yl * 2.5, 0.8), infl=1.0, M3=M3)
arm(MT, MR, 'L', F(22.1), (0.20, 0.30, 1.00), (-0.4, 0.7, 0.8), infl=0.0); grip(MRIG, F(22.1), 'L', 'relaxed')
# fist pump: right hand rises to beside the shoulder (elbow bent ~90), pulls down on 22.7
arm(MT, MR, 'R', F(22.2), (0.22, -0.30, 1.30), (-0.2, -0.7, 0.9), infl=1.0); grip(MRIG, F(22.2), 'R', 'fist')
arm(MT, MR, 'R', F(22.75), (0.24, -0.27, 1.12), (-0.2, -0.7, 0.9), infl=1.0)
arm(MT, MR, 'R', F(23.1), (0.22, -0.29, 1.22), (-0.2, -0.7, 0.9), infl=1.0)
arm(MT, MR, 'R', F(23.9), (0.20, -0.30, 1.00), (-0.2, -0.7, 0.9), infl=0.0); grip(MRIG, F(23.9), 'R', 'relaxed')
for sd in 'LR':
    tgt, po, ik, cr = MT[sd]
    ik.influence = 0.0; ik.keyframe_insert('influence', frame=FEND)

# --- OLDER (CEO): relaxed, then a thumbs-up on "CEO" (32.4) held to the end
rest(OT, OR_, 'L', 1); rest(OT, OR_, 'R', 1); grip(ORIG, 1, 'L', 'relaxed'); grip(ORIG, 1, 'R', 'relaxed')
OFW = (OR_.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized(); OLF = (OR_.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
M3W = hand_rot(Vector((0, 0, 1)) + OFW * 0.15, OFW, 'R')      # open palm to camera (same convention as MAIN's hands-off)
arm(OT, OR_, 'R', F(31.8), (0.18, -0.30, 1.02), (-0.3, -0.8, 0.8), infl=0.0, M3=M3W); grip(ORIG, F(31.8), 'R', 'relaxed')
arm(OT, OR_, 'R', F(32.4), (0.30, -0.25, 1.30), (0.0, -0.45, 0.5), infl=1.0, M3=M3W); grip(ORIG, F(32.3), 'R', 'open')
for k, t in enumerate((32.75, 33.1, 33.45, 33.8)):                 # a small friendly wave
    arm(OT, OR_, 'R', F(t), (0.30, -0.25 + (0.045 if k % 2 == 0 else -0.01), 1.31), (0.0, -0.45, 0.5), infl=1.0, M3=M3W)
arm(OT, OR_, 'R', F(33.9), (0.30, -0.24, 1.30), (0.0, -0.45, 0.5), infl=1.0, M3=M3W)
arm(OT, OR_, 'R', F(34.6), (0.18, -0.30, 1.02), (0.0, -0.45, 0.5), infl=0.0, M3=M3W); grip(ORIG, F(34.5), 'R', 'relaxed')
arm(OT, OR_, 'R', FEND, (0.18, -0.30, 1.02), (0.0, -0.45, 0.5), infl=0.0, M3=M3W)

# ---------------- faces (expression changes every ~0.3-1 s on story words) + blinks
face_beats(MBODY, [(1, 'surprise', 8), (F(0.9), 'disbelief', 10), (F(1.8), 'eyeswide', 10), (F(2.7), 'think', 12),
                   (F(4.2), 'halfsmile', 12), (F(6.4), 'delight', 12), (F(7.3), 'grin', 10), (F(8.5), 'focus', 10),
                   (F(9.4), 'eyeswide', 8), (F(11.0), 'focus', 12), (F(14.2), 'think', 12), (F(15.3), 'surprise', 10),
                   (F(16.9), 'focus', 8), (F(18.5), 'eyeswide', 6), (F(19.6), 'delight', 10), (F(20.6), 'grin', 10),
                   (F(22.0), 'laugh', 6), (F(23.2), 'proud', 12), (F(24.4), 'disbelief', 10), (F(25.9), 'think', 12),
                   (F(26.5), 'stern', 10), (F(27.8), 'disbelief', 10), (F(29.7), 'halfsmile', 12), (F(31.5), 'grin', 12)], FEND)
blinks(MBODY, [F(t) for t in (1.9, 4.6, 7.9, 10.2, 13.4, 16.3, 19.0, 21.2, 24.0, 26.6, 29.2, 31.9, 34.0)])
face_beats(OBODY, [(1, 'calm', 8), (F(30.6), 'warm', 12), (F(31.6), 'halfsmile', 10), (F(32.3), 'proud', 10), (F(33.4), 'grin', 12), (F(34.3), 'laugh', 8), (F(35.5), 'proud', 12), (F(36.1), 'warm', 12)], FEND)
blinks(OBODY, [F(t) for t in (2.5, 6.0, 11.0, 15.5, 20.0, 25.0, 28.5, 31.1, 33.8, 35.6)])

# CEO badge on OLDER's chest (rigid on Spine2)
def parent_to_bone(o, rig, bone):
    mw = o.matrix_world.copy(); o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = P + bone
    bpy.context.view_layer.update(); o.matrix_world = mw
bpy.context.view_layer.update()
sp2 = bone_world(ORIG, 'Spine2'); fwd = (OR_.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
side = (OR_.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
dg = bpy.context.evaluated_depsgraph_get()
probe = sp2 + side * -0.07 + Vector((0, 0, 0.02))
hit, hl, hn, *_ = sc.ray_cast(dg, probe + fwd * 0.5, -fwd)
print('BADGE_HIT', hit, hl)
bpy.ops.mesh.primitive_plane_add(size=1)
bd = bpy.context.object; bd.name = 'CEOBadge'; bd.scale = (0.075, 0.047, 1); link_to(bd, C_PR)
bd.rotation_euler = (math.radians(90), 0, math.atan2(fwd.y, fwd.x) + math.radians(90))
bd.location = (hl if hit else probe) + fwd * 0.012
bm = bpy.data.materials.new('BadgeMat'); bm.use_nodes = True; Nb = bm.node_tree.nodes; Lb = bm.node_tree.links
tb = Nb.new('ShaderNodeTexImage'); tb.image = bpy.data.images.load(os.path.join(os.path.dirname(bpy.data.images['label_donor.png'].filepath), 'badge_ceo.png'))
Lb.new(tb.outputs[0], Nb['Principled BSDF'].inputs['Base Color']); bm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.3
bd.data.materials.append(bm)
bpy.context.view_layer.update()
co = bd.constraints.new('CHILD_OF'); co.target = ORIG; co.subtarget = P + 'Spine2'
co.inverse_matrix = (ORIG.matrix_world @ ORIG.pose.bones[P + 'Spine2'].matrix).inverted()

# ---------------- screens: game atlas frame (30 fps game -> tile n = floor(t*30)), culture monitor spikes
gm = bpy.data.materials['ScreenGameMat']; gv = gm.node_tree.nodes['GFRAME']
for f in range(1, FEND + 1):
    n = min(1034, int((f - 1) / 60 * 30))
    gv.outputs[0].default_value = n; gv.outputs[0].keyframe_insert('default_value', frame=f)
set_interp(gm.node_tree, 'CONSTANT')
nm = bpy.data.materials['ScreenNeuroMat']; ne = nm.node_tree.nodes['EM']
def key_val(sock, f, v):
    sock.default_value = v; sock.keyframe_insert('default_value', frame=f)
key_val(ne.inputs['Strength'], 1, 1.6)
for t in (1.0, 3.0, 11.0, 11.7, 12.4, 13.1, 14.6, 15.2, 15.8, 16.9, 17.7, 18.6, 21.9, 22.5):   # culture spikes flash on the monitor
    key_val(ne.inputs['Strength'], F(t) - 2, 1.6); key_val(ne.inputs['Strength'], F(t) + 2, 2.8); key_val(ne.inputs['Strength'], F(t) + 12, 1.6)
# electrode group glows on the chip (signals in: 10.8-13.3; responses: 16.9/17.6/18.6 and 21.98/22.56)
for gi, times in enumerate([(10.9, 16.9, 21.98), (11.6, 17.62), (12.3, 18.58, 22.56), (13.0, 20.9)]):
    mx = bpy.data.materials[f'ZoneGlow{gi}'].node_tree.nodes['ZMIX']
    key_val(mx.inputs[0], 1, 0.0)
    for t in times:
        key_val(mx.inputs[0], F(t) - 3, 0.0); key_val(mx.inputs[0], F(t) + 3, 0.75); key_val(mx.inputs[0], F(t) + 30, 0.0)
# cyan pulse along the ribbon: chip -> game (10.45-11.0) and game -> chip (8.8-9.3: the enemy appears)
pulse = bpy.data.objects['Pulse']; fp = pulse.constraints['FP']
key_hide(pulse, 1, True)
for (a, b, s0, s1) in ((8.85, 9.4, 1.0, 0.0), (10.45, 11.0, 1.0, 0.0), (16.7, 17.2, 0.0, 1.0), (18.2, 18.6, 0.0, 1.0), (21.6, 22.0, 0.0, 1.0)):
    key_hide(pulse, F(a), False); fp.offset_factor = s0; fp.keyframe_insert('offset_factor', frame=F(a))
    fp.offset_factor = s1; fp.keyframe_insert('offset_factor', frame=F(b)); key_hide(pulse, F(b) + 1, True)

# ---------------- camera: one continuous move, PCHIP through key poses (VO seconds), level horizon (Track To world up)
cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera')); C_DEV.objects.link(cam); sc.camera = cam
cam.data.sensor_width = 36; cam.data.dof.use_dof = True; cam.data.clip_start = 0.02
aim = bpy.data.objects.new('CamAim', None); C_DEV.objects.link(aim)
tt = cam.constraints.new('TRACK_TO'); tt.target = aim; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
cam.data.dof.focus_object = aim
bpy.context.view_layer.update()
HEAD = bone_world(MRIG, 'Head') + Vector((0, 0, 0.08))
SN = bpy.data.objects['ScreenNeuro'].location.copy(); SG = bpy.data.objects['ScreenGame'].location.copy()
CHIP = bpy.data.objects['ChipDie'].location.copy()
BRAIN = bpy.data.objects['BrainModel'].location.copy() + Vector((0, 0, 0.06))
TUBES = bpy.data.objects['TubeRack'].location.copy() + Vector((0, 0, 0.03))
OHEAD = bone_world(ORIG, 'Head') + Vector((0, 0, 0.0))
BAG = bpy.data.objects['BloodBag'].location.copy()
print('KEYPTS', HEAD, SN, SG, CHIP, BRAIN, TUBES, OHEAD, BAG)
V = Vector
# (time, cam location, aim point, lens, fstop)
K = [
 (0.00, HEAD + V((0.34, -1.05, -0.12)), HEAD + V((0.08, 0, -0.16)), 40, 8),     # hook (client rule): push-in on MAIN's reaction
 (1.60, HEAD + V((0.16, -0.62, -0.08)), HEAD + V((0.06, 0, -0.12)), 42, 8),
 (2.15, V((0.10, -1.05, 1.52)), CHIP + V((0.0, 0.0, 0.06)), 45, 11),          # swing right, clear of MAIN, then descend
 (2.62, CHIP + V((-0.10, -0.32, 0.30)), CHIP + V((0, 0, 0.0)), 50, 11),          # living human brain cells on a chip
 (4.40, CHIP + V((0.02, -0.18, 0.17)), CHIP + V((0, 0.0, 0.0)), 50, 11),
 (5.40, CHIP + V((0.05, -0.80, 0.32)), (CHIP * 0.6 + SG * 0.4), 32, 11),                  # follow the ribbon to the game
 (7.00, SG + V((-0.05, -0.95, 0.02)), SG, 35, 11),                                # game boots / "video game"
 (8.28, SG + V((0.00, -0.86, 0.0)), SG, 35, 11),
 (9.45, SG + V((0.02, -0.66, -0.02)), SG + V((0.05, 0, -0.03)), 38, 11),          # v202: push in on the enemy, <= 1.2 s on the screen
 (10.30, V((-0.30, -1.40, 1.55)), HEAD + V((0.06, 0, -0.12)), 40, 8),             # v202: MAIN reacts (eyes wide)
 (10.75, V((0.22, -1.20, 1.45)), CHIP + V((0.0, 0.0, 0.05)), 36, 11),             # via front-right, clear of MAIN
 (11.30, CHIP + V((0.16, -0.20, 0.16)), CHIP, 50, 11),                            # signals to groups of cells
 (12.30, CHIP + V((-0.06, -0.24, 0.17)), CHIP, 50, 11),                           # v202: orbit while the groups light
 (13.20, CHIP + V((-0.18, -0.14, 0.19)), CHIP, 50, 11),
 (13.85, V((0.20, -1.30, 1.45)), V((-0.45, -0.25, 1.38)), 32, 8),            # pull out front-right, clear of MAIN, then to him
 (14.30, HEAD + V((-0.10, -1.10, -0.28)), (HEAD + SN) / 2 + V((0.05, 0, 0.0)), 30, 8),  # how those cells responded (MAIN + culture monitor)
 (16.00, HEAD + V((-0.08, -1.00, -0.26)), (HEAD + SN) / 2 + V((0.05, 0, 0.0)), 30, 8),
 (16.35, V((-0.30, -1.60, 1.45)), SG + V((-0.20, 0, 0)), 30, 8),             # back off and pan to the game; MAIN exits whole, not across the lens
 (16.70, SG + V((-0.04, -0.82, 0.0)), SG, 35, 11),                                # turn / move forward / shoot
 (19.20, SG + V((0.00, -0.74, 0.0)), SG, 35, 11),
 (19.60, V((-0.55, -1.65, 1.50)), HEAD + V((0.10, 0, -0.25)), 28, 8),           # v202: aim stays on MAIN
 (20.00, V((-1.25, -2.00, 1.52)), V((0.0, 0.2, 1.25)), 24, 8),                  # hands-off proof: MAIN + game monitor
 (22.90, V((-1.15, -1.85, 1.52)), V((0.0, 0.2, 1.27)), 24, 8),
 (23.35, V((0.30, -1.25, 1.50)), V((-0.10, 0.10, 1.10)), 32, 11),            # detour front-right, clear of MAIN
 (23.80, CHIP + V((0.02, -0.10, 0.15)), CHIP, 70, 16),                            # no eyes, ears or hands: the cells
 (25.40, CHIP + V((-0.02, -0.08, 0.13)), CHIP, 70, 16),
 (26.40, V((0.45, -1.75, 1.52)), V((-0.50, -0.10, 1.42)), 30, 8),                         # never inside a human brain
 (29.20, V((0.40, -1.62, 1.50)), V((-0.50, -0.10, 1.40)), 30, 8),
 (29.65, V((0.95, -0.95, 1.35)), TUBES, 40, 11),                                # v202: aim on the tube rack early
 (30.10, TUBES + V((-0.10, -0.40, 0.10)), TUBES, 45, 11),                         # grown from blood: DONOR 001
 (31.20, V((1.00, -0.85, 1.30)), TUBES, 42, 11),                                 # v202: pull back from the rack (CEO enters right)
 (31.55, V((0.95, -1.35, 1.42)), (TUBES + OHEAD) / 2 + V((0, 0, 0.02)), 32, 8),   # v202: rack + CEO share the frame
 (32.20, OHEAD + V((-0.48, -1.28, -0.16)), OHEAD + V((-0.16, -0.05, -0.20)), 35, 8),  # the company's own CEO
 (34.20, OHEAD + V((-0.40, -1.02, -0.13)), OHEAD + V((-0.14, -0.05, -0.17)), 35, 8),
 (36.60, OHEAD + V((-0.26, -0.70, -0.08)), OHEAD + V((-0.08, -0.03, -0.12)), 38, 8),  # v202: push in to head and shoulders
]
xs = [F(k[0]) for k in K]
fl = [pchip(xs, [k[1][i] for k in K]) for i in range(3)]
fa = [pchip(xs, [k[2][i] for k in K]) for i in range(3)]
fln = pchip(xs, [k[3] for k in K]); ffs = pchip(xs, [k[4] for k in K])
for f in range(1, FEND + 1, 2):
    cam.location = [g(f) for g in fl]; cam.keyframe_insert('location', frame=f)
    aim.location = [g(f) for g in fa]; aim.keyframe_insert('location', frame=f)
    cam.data.lens = fln(f); cam.data.keyframe_insert('lens', frame=f)
    cam.data.dof.aperture_fstop = ffs(f); cam.data.dof.keyframe_insert('aperture_fstop', frame=f)
for idb in (cam, aim, cam.data):
    set_interp(idb, 'LINEAR')

# ---------------- VO in the sequencer (packed with the file), markers on the beats
sc.sequence_editor_create()
VO = os.environ.get('VO')
if VO and os.path.exists(VO):
    s_ = sc.sequence_editor.strips.new_sound('VO', VO, 1, 1)
for t, n in [(0, 'S1 hook'), (2.62, 'S2 chip'), (5.4, 'S3 ribbon->game'), (8.28, 'S4 enemy'), (11.2, 'S5 signals'), (14.3, 'S6 response'),
             (16.7, 'S7 turn/move/shoot'), (20.0, 'S8 hands-off'), (23.8, 'S9 no eyes/ears/hands'), (26.6, 'S10 brain'),
             (30.1, 'S11 donor blood'), (32.2, 'S12 CEO')]:
    sc.timeline_markers.new(n, frame=F(t))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT, FEND)
