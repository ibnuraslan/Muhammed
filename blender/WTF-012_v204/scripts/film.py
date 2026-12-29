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
    hm = bpy.data.materials['Main_Hair']; Nh = hm.node_tree.nodes; Lh = hm.node_tree.links; Ph = Nh['Principled BSDF']
    src = Ph.inputs['Base Color'].links[0].from_socket
    dk = Nh.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.blend_type = 'MULTIPLY'; dk.inputs['Factor'].default_value = 1.0
    Lh.new(src, dk.inputs[6]); dk.inputs[7].default_value = (0.16, 0.15, 0.15, 1); Lh.new(dk.outputs[2], Ph.inputs['Base Color'])   # v203: hair reads near-black
    Ph.inputs['Sheen Weight'].default_value = 0.0; Ph.inputs['Specular IOR Level'].default_value = 0.28   # no silver sheen
    print('HAIR darkened')
except Exception as e:
    print('HAIRFIX skipped', e)
MPOS = Vector((-0.70, -0.45, 0)); MROT = -75          # facing the camera (-Y), turned a little toward the bench centre
MR.location = MPOS; MR.rotation_euler = (0, 0, math.radians(MROT))
OPOS = Vector((0.32, -0.58, 0)); OROT = -105           # v204: CEO ~1 m to MAIN's left (two-shot ending); enters off-camera at 29.62 s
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
          (F(25.9), (55, 6, 0, 2)), (F(27.9), (40, 4, 0, 2)), (F(28.2), (10, 0, 0, 0)), (F(28.45), (-14, 0, 0, 0)), (F(28.7), (12, 0, 0, 0)),
          (F(28.95), (-12, 0, 0, 0)), (F(29.2), (6, -2, 2, 0)), (F(30.0), (40, 0, 0, 0)), (F(33.9), (40, 0, 0, 0)), (F(34.3), (48, 2, 0, 2)), (F(35.1), (10, -4, 3, 0)), (F(35.8), (38, 0, -2, 2)), (F(36.6), (30, -2, 0, 1))]   # ending: at the CEO, laugh to camera, back to him
idle(MRIG, 1, FEND, lambda f: seg(f, M_LOOK), seed=0.3, step=12)
O_LOOK = [(1, (-10, 0, 0, 0)), (F(31.3), (-6, 0, 0, 0)), (F(32.0), (-28, -14, 4, 0)), (F(32.9), (-30, -16, 6, 0)), (F(33.4), (2, -2, 2, 0)), (F(33.7), (2, 7, 0, 2)), (F(34.0), (2, -3, 0, 0)), (F(34.2), (20, 0, 0, 0)),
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
M3N = hand_rot(FW * 0.6 + (MR.matrix_world.to_3x3() @ Vector((0, 1, 0))) * 0.4, Vector((0, 0, -1)), 'L')   # palm down, LEFT hand (sweeps toward the frame centre)
arm(MT, MR, 'L', F(27.95), (0.20, 0.30, 1.00), (-0.2, 0.7, 0.9), infl=0.0, M3=M3N); grip(MRIG, F(27.95), 'L', 'relaxed')
arm(MT, MR, 'L', F(28.35), (0.30, 0.14, 1.30), (-0.2, 0.7, 0.9), infl=1.0, M3=M3N); grip(MRIG, F(28.3), 'L', 'flat')
arm(MT, MR, 'L', F(28.95), (0.24, 0.50, 1.26), (-0.2, 0.7, 0.9), infl=1.0, M3=M3N)   # chest-high 'never' sweep
arm(MT, MR, 'L', F(29.6), (0.20, 0.30, 1.00), (-0.2, 0.7, 0.9), infl=0.0, M3=M3N); grip(MRIG, F(29.6), 'L', 'relaxed')
LFT = (MR.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
M3P = hand_rot(LFT * 0.7 + FW * 0.3, Vector((0, 0, 1)), 'L')    # palm up, fingers toward the CEO
arm(MT, MR, 'L', F(34.5), (0.20, 0.30, 1.00), (-0.2, 0.7, 0.9), infl=0.0, M3=M3P); grip(MRIG, F(34.5), 'L', 'relaxed')
arm(MT, MR, 'L', F(35.1), (0.30, 0.34, 1.16), (-0.2, 0.7, 0.9), infl=1.0, M3=M3P); grip(MRIG, F(35.0), 'L', 'open')
arm(MT, MR, 'L', F(36.6), (0.31, 0.36, 1.18), (-0.2, 0.7, 0.9), infl=1.0, M3=M3P)
for sd in 'R':
    tgt, po, ik, cr = MT[sd]
    ik.influence = 0.0; ik.keyframe_insert('influence', frame=FEND)

# --- OLDER (CEO): relaxed, then a thumbs-up on "CEO" (32.4) held to the end
rest(OT, OR_, 'L', 1); rest(OT, OR_, 'R', 1); grip(ORIG, 1, 'L', 'relaxed'); grip(ORIG, 1, 'R', 'relaxed')
OFW = (OR_.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized(); OLF = (OR_.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
OLF2 = (OR_.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
M3T = hand_rot(OFW * 0.75 + Vector((0, 0, 0.35)), OLF2, 'R')                        # fist, fingers forward, palm to his left -> tube upright
arm(OT, OR_, 'R', F(30.6), (0.18, -0.30, 1.02), (0.0, -0.45, 0.5), infl=0.0, M3=M3T); grip(ORIG, F(30.6), 'R', 'relaxed')
arm(OT, OR_, 'R', F(31.3), (0.22, -0.26, 1.10), (0.0, -0.45, 0.5), infl=1.0, M3=M3T); grip(ORIG, F(31.3), 'R', 'wrap')
arm(OT, OR_, 'R', F(32.1), (0.30, -0.20, 1.40), (0.0, -0.45, 0.5), infl=1.0, M3=M3T)   # raises it to eye level
arm(OT, OR_, 'R', F(32.9), (0.31, -0.19, 1.43), (0.0, -0.45, 0.5), infl=1.0, M3=M3T)   # studies it
arm(OT, OR_, 'R', F(33.6), (0.32, -0.22, 1.24), (0.0, -0.45, 0.5), infl=1.0, M3=M3T)   # brings it down, to camera
arm(OT, OR_, 'R', F(35.0), (0.34, -0.22, 1.22), (0.0, -0.45, 0.5), infl=1.0, M3=M3T)
arm(OT, OR_, 'R', FEND, (0.36, -0.20, 1.20), (0.0, -0.45, 0.5), infl=1.0, M3=M3T)
TUBE_FRAME = F(32.9)

# ---------------- faces (expression changes every ~0.3-1 s on story words) + blinks
MCAP = {'eyes_wide': 0.0, 'surprised': 0.0, 'brows_up': 0.0}   # v204: these keys leave a dark double-brow band that reads as glasses
face_beats(MBODY, [(1, 'surprise', 8), (F(0.9), 'disbelief', 10), (F(1.8), 'eyeswide', 10), (F(2.7), 'think', 12),
                   (F(4.2), 'halfsmile', 12), (F(6.4), 'delight', 12), (F(7.3), 'grin', 10), (F(8.5), 'focus', 10),
                   (F(9.4), 'eyeswide', 8), (F(11.0), 'focus', 12), (F(14.2), 'think', 12), (F(15.3), 'surprise', 10),
                   (F(16.9), 'focus', 8), (F(18.5), 'eyeswide', 6), (F(19.6), 'delight', 10), (F(20.6), 'grin', 10),
                   (F(22.0), 'laugh', 6), (F(23.2), 'proud', 12), (F(24.4), 'disbelief', 10), (F(25.9), 'think', 12),
                   (F(27.9), 'stern', 10), (F(28.9), 'disbelief', 10), (F(29.7), 'halfsmile', 12), (F(31.5), 'grin', 12), (F(34.1), 'laugh', 8), (F(35.2), 'grin', 10), (F(36.0), 'delight', 12)], FEND, cap=MCAP)
blinks(MBODY, [F(t) for t in (1.9, 4.6, 7.9, 10.2, 13.4, 16.3, 19.0, 21.2, 24.0, 26.6, 29.2, 31.9, 34.0)])
face_beats(OBODY, [(1, 'calm', 8), (F(31.2), 'warm', 10), (F(32.0), 'think', 10), (F(32.9), 'proud', 10), (F(33.5), 'grin', 8), (F(34.3), 'laugh', 8), (F(35.5), 'proud', 12), (F(36.1), 'warm', 12)], FEND)
blinks(OBODY, [F(t) for t in (31.5, 35.6)])
blinks(OBODY, [F(33.75)], keys=('blink_L',))   # the wink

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
for gi, times in enumerate([(11.25, 16.9, 21.98), (11.65, 17.62), (12.05, 18.58, 22.56), (12.45, 20.9)]):
    mx = bpy.data.materials[f'ZoneGlow{gi}'].node_tree.nodes['ZMIX']
    key_val(mx.inputs[0], 1, 0.0)
    for t in times:
        key_val(mx.inputs[0], F(t) - 3, 0.0); key_val(mx.inputs[0], F(t) + 3, 0.75); key_val(mx.inputs[0], F(t) + 30, 0.0)
# cyan pulse along the ribbon: chip -> game (10.45-11.0) and game -> chip (8.8-9.3: the enemy appears)
pulse = bpy.data.objects['Pulse']; fp = pulse.constraints['FP']
key_hide(pulse, 1, True)
for (a, b, s0, s1) in ((8.85, 9.4, 1.0, 0.0), (10.75, 11.15, 1.0, 0.0), (16.7, 17.2, 0.0, 1.0), (18.2, 18.6, 0.0, 1.0), (21.6, 22.0, 0.0, 1.0)):
    key_hide(pulse, F(a), False); fp.offset_factor = s0; fp.keyframe_insert('offset_factor', frame=F(a))
    fp.offset_factor = s1; fp.keyframe_insert('offset_factor', frame=F(b)); key_hide(pulse, F(b) + 1, True)


# v204: CEO enters off-camera at 29.62 s (never shown before the VO introduces him)
for o in list(OC.all_objects) + [bpy.data.objects['CEOBadge']]:
    if o.type in ('MESH',):
        key_hide(o, 1, True); key_hide(o, F(29.62), False)
# ---------------- v203: 3D story props timing
def key_scale(o, f, s):
    o.scale = (s, s, s); o.keyframe_insert('scale', frame=f)
# v204: wall numbers removed (they read as floating text)
for nm in ('Num50k', 'Num120k', 'Num200k', 'NumSub'):
    bpy.data.objects.remove(bpy.data.objects[nm], do_unlink=True)
# eye / ear / hand models (and their stands) grow up out of the bench as the camera arrives (23.30-23.62): never shown before the VO
for nm in ('ModelEye', 'ModelEar', 'ModelHand'):
    for on in (nm, nm + 'Stand'):
        o = bpy.data.objects[on]; s0 = tuple(o.scale)
        o.scale = tuple(v * 0.001 for v in s0); o.keyframe_insert('scale', frame=1); o.keyframe_insert('scale', frame=F(23.30))
        o.scale = tuple(v * 1.08 for v in s0); o.keyframe_insert('scale', frame=F(23.52))
        o.scale = s0; o.keyframe_insert('scale', frame=F(23.62))
        key_hide(o, 1, True); key_hide(o, F(23.28), False)
        for ch in o.children_recursive:
            key_hide(ch, 1, True); key_hide(ch, F(23.28), False)
# v204: no X crosses. On its word each model's OWN outline glows red (~0.3 s fade), then it switches off (greys out) as the glow fades
for x in [o for o in bpy.data.objects if o.name.startswith(('ModelEyeX', 'ModelEarX', 'ModelHandX', 'BrainX'))]:
    bpy.data.objects.remove(x, do_unlink=True)
def keyv(sock, pts):
    for fr, v in pts: sock.default_value = v; sock.keyframe_insert('default_value', frame=fr)
for nm, t in (('ModelEye', 23.72), ('ModelEar', 24.30), ('ModelHand', 24.88)):
    for m in [m for m in bpy.data.materials if m.name.startswith(nm + '_') and m.use_nodes and 'PROP_RIM' in m.node_tree.nodes]:
        Nn = m.node_tree.nodes
        keyv(Nn['PROP_RIM'].outputs[0], [(1, 0.0), (F(t) - 2, 0.0), (F(t) + 16, 1.0), (F(t) + 40, 1.0), (F(t) + 58, 0.0)])
        keyv(Nn['PROP_OFF'].outputs[0], [(1, 0.0), (F(t) + 30, 0.0), (F(t) + 50, 0.85)])
# brain: own outline glows red (fade ~0.3 s) + red X on "never" (26.58)
for m in bpy.data.materials:
    if m.use_nodes and 'BRAIN_FADE' in m.node_tree.nodes:
        bn = m.node_tree.nodes['BRAIN_FADE'].outputs[0]
        for fr, v in ((1, 0.0), (F(26.45), 0.0), (F(26.75), 1.0), (F(27.9), 1.0), (F(28.2), 0.0)):
            bn.default_value = v; bn.keyframe_insert('default_value', frame=fr)
# the CEO's tube: Child Of his right hand, placed in the fist at TUBE_FRAME; hidden until he is about to enter the frame
ct = bpy.data.objects['CEOTube']
sc.frame_set(TUBE_FRAME); bpy.context.view_layer.update()
hb = ORIG.pose.bones[P + 'RightHand']; HM = ORIG.matrix_world @ hb.matrix
hy = (HM.to_3x3() @ Vector((0, 1, 0))).normalized()
TO = [float(x) for x in os.environ.get('TUBE_OFF', '0.075,0.022').split(',')]
ct.location = HM.translation + hy * TO[0] + OLF2 * TO[1] + Vector((0, 0, 0.0))
ct.rotation_euler = (0, 0, math.atan2(OFW.y, OFW.x) + math.radians(90))   # label faces forward
bpy.context.view_layer.update()
co = ct.constraints.new('CHILD_OF'); co.target = ORIG; co.subtarget = P + 'RightHand'
co.inverse_matrix = HM.inverted()
for o in [ct] + list(ct.children):
    key_hide(o, 1, True); key_hide(o, F(30.5), False)
sc.frame_set(1)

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
TA = Vector((-0.66, -1.90, 1.50)); TA_AIM = Vector((-0.24, 0.10, 1.30))   # v203 room two-shot: MAIN (near, left) + game monitor (right)
PROPS3 = Vector((0.12, 0.14, bpy.data.objects['ChipDie'].location.z + 0.03))   # centre of chip + eye/ear/hand
BS = bpy.data.objects['BrainStand'].location + Vector((0, 0, 0.10))
# (time, cam location, aim point, lens, fstop)
K = [
 (0.00, HEAD + V((0.45, -1.42, -0.12)), HEAD + V((0.06, 0, -0.04)), 55, 8),     # hook (client rule): push-in on MAIN's reaction, 55 mm; 3D 200,000 on the wall above
 (1.60, HEAD + V((0.30, -1.08, -0.06)), HEAD + V((0.02, 0, 0.10)), 52, 8),
 (2.15, V((0.10, -1.05, 1.52)), CHIP + V((0.0, 0.0, 0.06)), 45, 11),          # swing right, clear of MAIN, then descend
 (2.62, CHIP + V((-0.10, -0.32, 0.30)), CHIP + V((0, 0, 0.0)), 50, 11),        # living human brain cells on a chip
 (4.30, CHIP + V((0.02, -0.18, 0.17)), CHIP + V((0, 0.0, 0.0)), 50, 11),
 (5.10, CHIP + V((0.05, -0.80, 0.32)), (CHIP * 0.6 + SG * 0.4), 32, 11),        # follow the ribbon
 (6.05, TA, TA_AIM, 24, 8),                                                    # ROOM two-shot: MAIN + the game monitor
 (6.35, TA + V((0.02, 0.02, 0)), SG, 70, 11),                                 # <=1 s zoom insert: "video game"
 (7.15, TA + V((0.03, 0.05, 0)), SG, 72, 11),
 (7.45, TA + V((0.05, 0.08, 0)), TA_AIM, 24, 8),                               # back to the room, MAIN grins
 (8.45, TA + V((0.06, 0.12, 0)), TA_AIM, 25, 8),
 (8.70, TA + V((0.07, 0.14, 0)), SG, 70, 11),                                 # <=1 s insert: the enemy appears (8.8)
 (9.50, TA + V((0.08, 0.16, 0)), SG, 72, 11),
 (9.80, TA + V((0.06, 0.20, 0)), HEAD + V((0.04, 0, -0.10)), 55, 8),          # MAIN reacts, eyes wide (55 mm)
 (10.40, TA + V((0.10, 0.28, 0)), HEAD + V((0.04, 0, -0.10)), 55, 8),
 (10.80, V((0.22, -1.20, 1.45)), CHIP + V((0.0, 0.0, 0.05)), 36, 11),          # via front-right, clear of MAIN
 (11.15, CHIP + V((0.16, -0.20, 0.16)), CHIP, 50, 11),                         # signals to groups of cells (<= 2 s on the chip)
 (12.10, CHIP + V((-0.04, -0.24, 0.17)), CHIP, 50, 11),
 (12.75, CHIP + V((-0.12, -0.20, 0.18)), CHIP, 50, 11),
 (13.10, V((0.20, -1.30, 1.45)), V((-0.45, -0.25, 1.38)), 32, 8),              # out front-right, clear of MAIN
 (13.50, HEAD + V((-0.10, -1.10, -0.28)), (HEAD + SN) / 2 + V((0.05, 0, 0.0)), 30, 8),  # MAIN + culture monitor: how the cells responded
 (16.00, HEAD + V((-0.08, -1.00, -0.26)), (HEAD + SN) / 2 + V((0.05, 0, 0.0)), 30, 8),
 (16.40, TA, TA_AIM, 24, 8),                                                   # room two-shot
 (16.65, TA + V((0.02, 0.02, 0)), SG, 70, 11),                                # <=0.85 s insert: turn (16.88)
 (17.45, TA + V((0.03, 0.04, 0)), SG, 72, 11),
 (17.70, TA + V((0.04, 0.06, 0)), TA_AIM, 25, 8),                              # room: MAIN leans in (move forward plays on the monitor)
 (18.15, TA + V((0.05, 0.08, 0)), TA_AIM, 25, 8),
 (18.30, TA + V((0.05, 0.09, 0)), SG, 70, 11),                                # <=0.8 s insert: shoot (18.4), splat
 (19.05, TA + V((0.06, 0.10, 0)), SG, 72, 11),
 (19.45, V((-1.10, -2.05, 1.52)), V((0.0, 0.2, 1.25)), 24, 8),                 # hands-off two-shot
 (22.90, V((-1.15, -1.85, 1.52)), V((0.0, 0.2, 1.27)), 24, 8),
 (23.35, V((0.30, -1.25, 1.50)), V((0.10, 0.10, 1.10)), 32, 11),               # detour front-right, clear of MAIN
 (23.80, PROPS3 + V((-0.02, -0.68, 0.22)), PROPS3, 30, 11),  # chip + 3D eye / ear / hand, crossed on each word
 (25.50, PROPS3 + V((-0.04, -0.60, 0.20)), PROPS3, 30, 11),
 (26.10, (BS + CHIP) / 2 + V((0.18, -0.62, 0.14)), (BS + CHIP) / 2 + V((-0.07, 0, 0)), 23, 11),   # from front-right, clear of MAIN; brain fully in frame  # dish beside the brain model; brain outlined red + crossed on "never"
 (27.55, (BS + CHIP) / 2 + V((0.15, -0.56, 0.12)), (BS + CHIP) / 2 + V((-0.07, 0, 0)), 23, 11),
 (28.10, V((0.30, -1.55, 1.52)), V((-0.55, -0.15, 1.42)), 32, 8),              # MAIN: head shake + open-palm "never" gesture
 (29.20, V((0.25, -1.42, 1.50)), V((-0.55, -0.15, 1.40)), 32, 8),
 (29.65, V((0.95, -0.95, 1.35)), TUBES, 40, 11),                               # aim on the tube rack early
 (30.10, TUBES + V((-0.10, -0.40, 0.10)), TUBES, 45, 11),                      # grown from blood: DONOR 001
 (30.95, V((1.12, -0.62, 1.25)), TUBES + V((0.06, 0, 0)), 38, 11),            # ease back from the rack (earlier: slower swing to the CEO)
 (31.45, V((1.10, -1.55, 1.48)), OHEAD + V((-0.10, 0, -0.10)), 32, 8),          # back off before turning to the CEO (no body across the lens)
 (31.75, OHEAD + V((0.02, -1.30, -0.10)), OHEAD + V((-0.22, 0, -0.14)), 38, 8),   # the company's own CEO (enters frame right-to-left swing)
 (33.80, OHEAD + V((-0.06, -1.05, -0.06)), OHEAD + V((-0.20, 0, -0.08)), 42, 8),   # he raises the tube, studies it, nods + winks
 (34.60, V((-0.14, -2.75, 1.55)), V((-0.19, -0.50, 1.28)), 26, 8),               # pull back: MAIN + CEO two-shot, both fully in frame
 (36.60, V((-0.20, -2.50, 1.52)), V((-0.19, -0.50, 1.30)), 27, 8),               # final action shot: MAIN laughs + gestures to the CEO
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

# v203 speed: decorative emitters are not sampled as lights (only ceiling panels + windows light the room)
for m in bpy.data.materials:
    if m.name.startswith(('CeilPanel', 'WindowLight')): continue
    try: m.cycles.emission_sampling = 'NONE'
    except Exception as e: pass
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
