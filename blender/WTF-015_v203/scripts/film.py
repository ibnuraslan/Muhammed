"""WTF-015 v201 stage 2: cast, acting, voice orbs, devices, camera. Built to the client VO (words.json) from the start.
blender -b set.blend --python film.py -- WOMAN_RIG MAIN_SRC OLDER_RIG TEX_DIR OUT.blend
Blocks (VO s): HOME 0-6.30 | OFFICE 6.30-11.70 | BALCONY 11.70-19.90 | CAR 19.90-21.90 | HOSPITAL 21.90-28.00 | MRI 28.00-34.90
| RECOVERY 34.90-46.50 (VO ends 44.20; live end card 44.4-46.5 added in post)."""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slib import *
from char import *
from mathutils import Vector, Euler, Matrix
WR, MS, ORr, TX, OUT = sys.argv[sys.argv.index('--') + 1:][:5]
TX = os.path.abspath(TX)
R = math.radians; V = Vector
sc = bpy.context.scene
FEND = F(46.5)
sc.frame_start, sc.frame_end = 1, FEND
sc.render.fps = 60; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = 100
sc.render.engine = 'CYCLES'; sc.cycles.samples = 64; sc.cycles.use_denoising = True; sc.render.use_motion_blur = False
C_CH = coll('CAST'); C_PR = bpy.data.collections['PROPS']; C_DEV = bpy.data.collections['DEVICES']
B = dict(HOME=(0.0, 6.30), OFFICE=(6.30, 11.70), BALC=(11.70, 19.90), CAR=(19.90, 21.90), HOSP=(21.90, 28.00),
         MRI=(28.00, 34.90), REC=(34.90, 46.50))
def fb(k, side=0): return F(B[k][side]) if side == 0 else F(B[k][1]) - 1
def mid(k): return (F(B[k][0]) + F(B[k][1])) // 2
FAR = V((0, -300, -300))

# ---------------- cast
WROOT, WRIG, WBODY, WC = append_char(WR, 'Woman', C_CH, 'WOMAN_ROOT')
MROOT, MRIG, MBODY, MC = append_char(MS, 'Main', C_CH, 'MAIN_ROOT')
OROOT, ORIG, OBODY, OC = append_char(ORr, 'Older', C_CH, 'OLDER_ROOT')
for rig, body in ((WRIG, WBODY), (MRIG, MBODY), (ORIG, OBODY)):          # the MAIN source is a finished film: clear its animation
    rig.animation_data_clear()
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    for o in [c for c in rig.children]:
        if o.type == 'MESH' and o.data.shape_keys:
            o.data.shape_keys.animation_data_clear()
            for kb in o.data.shape_keys.key_blocks[1:]:
                if not kb.name.startswith('shoulder_corr'): kb.value = 0.0
for o in list(bpy.data.objects):                                           # stray roots that came with the MAIN source
    if o.type == 'EMPTY' and ('ROOT' in o.name) and o not in (WROOT, MROOT, OROOT) and not o.children:
        bpy.data.objects.remove(o)

def place_key(root, f, loc, rot=(0, 0, 0)):
    root.rotation_euler = Euler([R(a) for a in rot], 'XYZ'); root.keyframe_insert('rotation_euler', frame=f)
    root.location = loc; root.keyframe_insert('location', frame=f)
# per-block placements (CONSTANT interpolation: characters only change sets on the cut)
MRI_TOP = 0.89; LIE = 0.14
dg = bpy.context.evaluated_depsgraph_get()
hit, hl, *_ = sc.ray_cast(dg, V((239.7, 0.9, 2.0)), V((0, 0, -1))); MATT = hl.z if hit else 0.62
print('MATTRESS', MATT)
W_PL = {'HOME': ((0.0, 0.64, 0), (0, 0, -90)), 'OFFICE': ((39.0, 0.35, 0), (0, 0, -30)), 'BALC': ((79.55, 0.25, 0), (0, 0, -90)),
        'CAR': (tuple(FAR), (0, 0, 0)), 'HOSP': ((139.4, 1.2, 0), (0, 0, -75)), 'MRI': ((200.95, 1.0, MRI_TOP + LIE), (0, -90, 0)),
        'REC': ((240.72, 0.9, MATT + LIE), (0, -90, 0))}
M_PL = {'HOME': (tuple(FAR), (0, 0, 0)), 'OFFICE': (tuple(FAR), (0, 0, 0)), 'BALC': ((80.55, 0.3, 0), (0, 0, -105)),
        'CAR': (tuple(FAR), (0, 0, 0)), 'HOSP': ((140.6, 1.25, 0), (0, 0, -105)), 'MRI': ((203.0, 1.05, 0), (0, 0, 90)),
        'REC': ((240.0, 1.78, 0), (0, 0, -90))}
O_PL = {k: (tuple(FAR), (0, 0, 0)) for k in B}; O_PL['OFFICE'] = ((40.55, 1.65, 0), (0, 0, -105))
for root, PL in ((WROOT, W_PL), (MROOT, M_PL), (OROOT, O_PL)):
    for k in B:
        place_key(root, fb(k), *PL[k])
# MRI table slides into the bore (29.0-30.4 s)
place_key(WROOT, F(29.0), W_PL['MRI'][0], W_PL['MRI'][1])
place_key(WROOT, F(30.4), (200.35, 1.0, MRI_TOP + LIE), W_PL['MRI'][1])
for root in (WROOT, MROOT, OROOT):
    set_interp(root, 'CONSTANT')
fcs = [fc for fc in iter_fcurves(WROOT.animation_data.action) if fc.data_path == 'location' and fc.array_index == 0]
for fc in fcs:
    for kp in fc.keyframe_points:
        if abs(kp.co.x - F(29.0)) < 0.5: kp.interpolation = 'BEZIER'
bpy.context.view_layer.update()
WT = add_ik(WRIG, C_CH, 'W'); MT = add_ik(MRIG, C_CH, 'M'); OT = add_ik(ORIG, C_CH, 'O')

def bone_world(rig, b):
    return rig.matrix_world @ rig.pose.bones[P + b].head
def head_at(rig, f):
    sc.frame_set(f); return bone_world(rig, 'Head') + V((0, 0, 0.06)) if rig.matrix_world.to_3x3()[2][2] > 0.5 else bone_world(rig, 'Head')

# ---------------- body idle (spine/neck FK) with per-character look tracks
def seg(f, pts):
    pts = sorted(pts)
    if f <= pts[0][0]: return pts[0][1]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if f <= b:
            u = (f - a) / max(1e-6, (b - a)); u = u * u * (3 - 2 * u)
            return tuple(x + (y - x) * u for x, y in zip(va, vb))
    return pts[-1][1]
def idle(rig, look, seed=0.0, step=10, legs=True):
    for f in range(1, FEND + 1, step):
        t = f / 60.0 + seed
        yaw, pitch, tilt, lean = look(f)
        br = math.sin(t * 1.6) * 1.2
        pose = {'Spine': (br * 0.5 + lean * 0.3, yaw * 0.1, math.sin(t * 0.7) * 1.0),
                'Spine1': (br * 0.5 + lean * 0.35, yaw * 0.15, 0), 'Spine2': (br * 0.3 + lean * 0.35, yaw * 0.2, 0),
                'Neck': (pitch * 0.4, yaw * 0.35, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.5, tilt * 0.6)}
        if legs: pose.update({'LeftUpLeg': (1.5, 0, 0), 'RightUpLeg': (1.5, 0, 0), 'LeftLeg': (-2.5, 0, 0), 'RightLeg': (-2.5, 0, 0)})
        key_pose(rig, f, pose)
T = lambda s: F(s)
# yaw + = toward the character's own left; pitch + = down
W_LOOK = [(1, (0, 22, 0, 6)), (T(1.30), (0, 24, 0, 6)), (T(1.62), (-38, -4, -6, -3)), (T(2.6), (-42, -2, -4, -2)),   # reads, then snaps to the orb (her right)
          (T(3.6), (-30, 0, 4, 0)), (T(4.5), (-40, -3, -3, -1)), (T(5.6), (-20, 2, 0, 2)), (T(6.29), (-20, 2, 0, 2)),
          (T(6.30), (40, 0, 0, 0)), (T(8.2), (38, 4, 0, 2)), (T(8.9), (20, 18, 0, 4)), (T(9.7), (36, 2, 0, 0)),         # office: OLDER, the pills, OLDER
          (T(10.5), (-30, -2, -4, 0)), (T(11.2), (10, 0, 3, 0)), (T(11.69), (10, 0, 3, 0)),                          # orb vanishes (her right)
          (T(11.70), (0, 4, 0, 0)), (T(13.6), (0, 2, 0, 0)), (T(13.9), (-25, -4, -4, -2)), (T(14.6), (25, -4, 4, -2)),  # two voices: right, left
          (T(15.2), (-28, 0, 0, 0)), (T(16.3), (-35, -2, 0, 0)), (T(17.0), (-8, -12, 0, -2)), (T(18.4), (-6, -10, 0, -2)),  # to MAIN (her right), then up the arrow
          (T(18.9), (0, 6, 0, 2)), (T(19.89), (0, 4, 0, 2)),
          (T(21.90), (-25, -6, 0, 0)), (T(23.2), (30, -10, 0, 0)), (T(24.3), (10, -16, 0, -2)), (T(25.2), (-30, 2, 0, 0)),   # hospital: sign, up, MAIN
          (T(26.3), (-30, 10, 0, 2)), (T(27.99), (-34, 8, 0, 2)),                                                        # hologram
          (T(28.0), (0, 0, 0, 0)), (T(30.0), (6, 0, 2, 0)), (T(34.89), (0, 0, 0, 0)),                                     # MRI: calm
          (T(34.9), (8, 0, 0, 0)), (T(36.4), (25, 2, 0, 0)), (T(37.5), (32, 0, 0, 0)), (T(38.3), (0, -18, 0, 0)),          # wakes, to MAIN (her left), up to orbs
          (T(40.4), (10, -20, 0, 0)), (T(42.4), (30, -10, 0, 0)), (T(43.3), (45, -6, 0, 0)), (T(46.5), (42, -4, 0, 0))]   # to the window (her left)
idle(WRIG, lambda f: seg(f, W_LOOK), seed=0.3, step=6)
M_LOOK = [(1, (0, 0, 0, 0)), (T(11.70), (-20, 4, 0, 0)), (T(13.8), (-30, 0, 0, 0)), (T(15.0), (-28, -2, 5, 0)), (T(16.4), (-24, -12, 0, -2)),
          (T(17.4), (-10, -14, 0, -2)), (T(18.9), (-30, 4, 0, 0)), (T(19.89), (-30, 4, 0, 0)),
          (T(21.90), (20, -10, 0, 0)), (T(23.4), (35, -14, 0, -2)), (T(24.4), (0, -18, 0, -3)), (T(25.2), (30, 2, 0, 0)),   # sign, hospital, her
          (T(26.2), (28, 8, 0, -6)), (T(27.99), (30, 8, 0, -7)),                                                        # leans back at the hologram
          (T(28.0), (0, 0, 0, 0)), (T(31.0), (0, 0, 0, 0)), (T(32.9), (0, -4, 0, -5)), (T(33.5), (55, 2, 0, 0)), (T(34.89), (55, 2, 0, 0)),  # screen, then to her
          (T(34.9), (-10, 16, 0, 4)), (T(37.2), (-4, 22, 0, 14)), (T(38.4), (0, -10, 0, 2)), (T(40.5), (5, -16, 0, 0)), (T(43.3), (-30, -6, 0, 0)),
          (T(46.5), (-26, -4, 0, 0))]
idle(MRIG, lambda f: seg(f, M_LOOK), seed=1.1, step=6)
O_LOOK = [(1, (-20, 4, 0, 0)), (T(7.4), (-32, 6, 0, 2)), (T(8.3), (-20, 16, 0, 6)), (T(9.4), (-34, 4, 3, 2)), (T(10.4), (-30, 2, 4, 0)), (T(11.7), (-30, 2, 4, 0))]
idle(ORIG, lambda f: seg(f, O_LOOK), seed=2.0, step=6)

# ---------------- arms
def rest(Tk, side, f):
    tgt, po, ik, cr = Tk[side]
    ik.influence = 0.0; ik.keyframe_insert('influence', frame=f); cr.influence = 0.0; cr.keyframe_insert('influence', frame=f)
def arm(Tk, side, f, loc, pole, infl=1.0):
    key_ik(Tk, side, f, loc, (0, 0, 0), pole, infl, rot_infl=0.0)
for Tk, rig in ((WT, WRIG), (MT, MRIG), (OT, ORIG)):
    for sd in 'LR':
        rest(Tk, sd, 1); grip(rig, 1, sd, 'relaxed')
# OLDER points at the pill bottle (8.1-9.5 s), arm toward it, low and clear of the desk
sc.frame_set(mid('OFFICE')); bpy.context.view_layer.update()
OSH = bone_world(ORIG, 'RightArm'); PILL = bpy.data.objects['PillBottle'].location.copy()
pdir = (V((PILL.x, PILL.y, OSH.z - 0.35)) - OSH).normalized()
OTGT = OSH + pdir * 0.50; OPOLE = OSH + V((0.0, 0.0, -0.6)) + pdir.cross(V((0, 0, 1))) * -0.4
arm(OT, 'R', T(7.9), OTGT, OPOLE, 0.0); grip(ORIG, T(7.9), 'R', 'relaxed')
arm(OT, 'R', T(8.4), OTGT, OPOLE, 1.0); grip(ORIG, T(8.3), 'R', 'point')
arm(OT, 'R', T(9.3), OTGT + V((0, 0, -0.02)), OPOLE, 1.0)
arm(OT, 'R', T(9.9), OTGT, OPOLE, 0.0); grip(ORIG, T(9.9), 'R', 'relaxed')
# lying poses: hands rest beside the hips on the MRI table, on the blanket in recovery; the wave at the end
def lying_targets(f, mode):
    sc.frame_set(f); bpy.context.view_layer.update()
    hips = bone_world(WRIG, 'Hips'); sp = bone_world(WRIG, 'Spine1')
    out = {}
    for sd, s in (('L', 1), ('R', -1)):
        if mode == 'MRI':
            out[sd] = (V((hips.x - 0.02, hips.y + s * 0.27, MRI_TOP + 0.05)), V((hips.x - 0.25, hips.y + s * 0.6, MRI_TOP + 0.3)))
        else:
            out[sd] = (V((sp.x + 0.18, sp.y + s * 0.12, MATT + 0.30)), V((sp.x - 0.1, sp.y + s * 0.6, MATT + 0.45)))
    return out
for f0, f1, mode in ((fb('MRI'), fb('MRI', 1), 'MRI'), (fb('REC'), fb('REC', 1), 'REC')):
    for f in range(f0, f1 + 1, 30) if mode == 'MRI' else (f0, f1):
        tg = lying_targets(f, mode)
        for sd in 'LR':
            arm(WT, sd, f, tg[sd][0], tg[sd][1], 1.0)
    for sd in 'LR':
        rest(WT, sd, f0 - 1); rest(WT, sd, f1 + 1) if f1 + 1 <= FEND else None
        grip(WRIG, f0, sd, 'relaxed')
tgR = lying_targets(T(43.0), 'REC')
base, pole = tgR['R']
arm(WT, 'R', T(43.3), base, pole, 1.0)
up = base + V((-0.12, -0.10, 0.38))
arm(WT, 'R', T(43.8), up, pole + V((0, 0, 0.3)), 1.0); grip(WRIG, T(43.7), 'R', 'open')
for k, t in enumerate((44.1, 44.45, 44.8, 45.15, 45.5, 45.85, 46.2)):
    arm(WT, 'R', T(t), up + V((0, 0.07 if k % 2 == 0 else -0.05, 0.0)), pole + V((0, 0, 0.3)), 1.0)
arm(WT, 'R', FEND, up, pole + V((0, 0, 0.3)), 1.0)
for Tk in (WT, MT, OT):
    for sd in 'LR':
        tgt, po, ik, cr = Tk[sd]
        for fc in iter_fc(ik.id_data) if False else []: pass

# ---------------- faces + blinks
face_beats(WBODY, [(1, 'calm', 8), (T(1.5), 'surprise', 6), (T(2.2), 'eyeswide', 8), (T(3.2), 'worried', 10), (T(4.5), 'disbelief', 10),
                   (T(5.4), 'worried', 12), (T(6.3), 'worried', 6), (T(7.4), 'talk_A', 8), (T(7.9), 'worried', 10), (T(9.0), 'think', 10),
                   (T(10.6), 'surprise', 8), (T(11.0), 'relief', 12), (T(11.7), 'smile', 8), (T(13.75), 'surprise', 6), (T(14.4), 'eyeswide', 8),
                   (T(15.3), 'worried', 10), (T(16.4), 'disbelief', 10), (T(17.5), 'focus', 10), (T(19.0), 'eyeswide', 8),
                   (T(21.9), 'worried', 8), (T(23.0), 'focus', 10), (T(24.2), 'disbelief', 10), (T(25.2), 'worried', 8), (T(26.8), 'surprise', 8),
                   (T(28.0), 'calm', 8), (T(29.4), 'halfsmile', 12), (T(31.0), 'calm', 12), (T(34.9), 'sleep', 6), (T(36.3), 'calm', 12),
                   (T(37.4), 'warm', 12), (T(38.3), 'surprise', 10), (T(40.5), 'disbelief', 10), (T(41.4), 'halfsmile', 12),
                   (T(42.3), 'smile', 10), (T(43.3), 'warm', 12), (T(44.6), 'smile', 12), (T(45.6), 'happy' if False else 'grin', 12)], FEND)
blinks(WBODY, [T(t) for t in (0.9, 3.9, 6.8, 9.6, 12.4, 15.9, 18.3, 22.6, 25.9, 29.0, 31.8, 33.6, 37.0, 39.4, 41.7, 44.0, 45.8)])
kb = WBODY.data.shape_keys.key_blocks
for k in ('blink_L', 'blink_R'):                                 # eyes closed after surgery, open on "regained consciousness" (36.0-36.5)
    for f, v in ((fb('REC') - 1, 0.0), (fb('REC'), 1.0), (T(35.95), 1.0), (T(36.15), 0.6), (T(36.3), 0.75), (T(36.6), 0.0)):
        kb[k].value = v; kb[k].keyframe_insert('value', frame=f)
face_beats(MBODY, [(1, 'calm', 8), (T(11.7), 'halfsmile', 10), (T(13.9), 'think', 10), (T(15.0), 'disbelief', 10), (T(16.2), 'stern', 10),
                   (T(17.4), 'think', 12), (T(21.9), 'focus', 10), (T(23.5), 'think', 10), (T(24.4), 'eyeswide', 10), (T(25.3), 'worried', 10),
                   (T(26.4), 'surprise', 8), (T(27.2), 'disbelief', 10), (T(28.0), 'focus', 10), (T(32.9), 'surprise', 6), (T(33.5), 'eyeswide', 8),
                   (T(34.9), 'worried', 10), (T(36.4), 'relief', 10), (T(37.4), 'warm', 12), (T(38.4), 'disbelief', 10), (T(41.0), 'eyeswide', 10),
                   (T(42.4), 'halfsmile', 10), (T(43.4), 'grin', 12), (T(45.0), 'warm', 12)], FEND)
blinks(MBODY, [T(t) for t in (12.8, 15.6, 18.0, 23.0, 26.0, 29.5, 33.0, 36.2, 39.0, 42.0, 44.8)])
face_beats(OBODY, [(1, 'calm', 8), (T(7.0), 'warm', 10), (T(8.3), 'talk_E', 8), (T(8.8), 'halfsmile', 10), (T(9.6), 'talk_A', 8), (T(10.2), 'warm', 12)], FEND)
blinks(OBODY, [T(t) for t in (7.6, 9.9)])

# ---------------- emissive device materials
def glow(name, hexc, strength, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; Nn = m.node_tree.nodes; Ll = m.node_tree.links
    for n in list(Nn):
        if n.type == 'BSDF_PRINCIPLED': Nn.remove(n)
    e = Nn.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*srgb(hexc), 1); e.inputs['Strength'].default_value = strength
    if alpha < 1.0:
        tr = Nn.new('ShaderNodeBsdfTransparent'); mx = Nn.new('ShaderNodeMixShader'); mx.inputs[0].default_value = alpha
        Ll.new(tr.outputs[0], mx.inputs[1]); Ll.new(e.outputs[0], mx.inputs[2]); Ll.new(mx.outputs[0], Nn['Material Output'].inputs[0])
    else:
        Ll.new(e.outputs[0], Nn['Material Output'].inputs[0])
    return m
def sphere(name, r, mat, loc=(0, 0, 0), c=C_DEV):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=24, ring_count=12)
    o = bpy.context.object; o.name = name; link_to(o, c); o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return o
def key_scale(o, f, s):
    o.scale = (s, s, s); o.keyframe_insert('scale', frame=f)
def pop(o, f_in, f_out=None, s=1.0, ramp=10):
    key_scale(o, 1, 0.0); key_scale(o, max(1, f_in - 1), 0.0); key_scale(o, f_in + ramp, s * 1.15); key_scale(o, f_in + ramp + 6, s)
    if f_out:
        key_scale(o, f_out - 12, s); key_scale(o, f_out, 0.0)

# ---------------- voice orbs: A cyan-white (one voice), B warm gold (second voice). Child Of her Head bone.
sc.frame_set(mid('HOME')); bpy.context.view_layer.update()
hb = WRIG.pose.bones[P + 'Head']; HM = WRIG.matrix_world @ hb.matrix
WRM = WROOT.matrix_world.to_3x3()
right = (WRM @ V((0, -1, 0))).normalized(); fwd = (WRM @ V((1, 0, 0))).normalized()
orbs = []
for name, hexc, side in (('OrbA', '#bff6ff', -1), ('OrbB', '#ffd36b', 1)):
    loc = HM.translation + (right * (0.24 if side < 0 else -0.24)) + V((0, 0, 0.10)) + fwd * 0.05
    o = sphere(name, 0.03, glow(name + 'Mat', hexc, 9.0), loc)
    halo = sphere(name + 'Halo', 0.045, glow(name + 'HaloMat', hexc, 2.0, alpha=0.22), loc)
    halo.parent = o; halo.matrix_parent_inverse = o.matrix_world.inverted()
    bpy.ops.mesh.primitive_torus_add(major_radius=0.045, minor_radius=0.0025, location=loc, rotation=(0, R(90), 0))
    ring = bpy.context.object; ring.name = name + 'Ring'; link_to(ring, C_DEV); ring.data.materials.append(glow(name + 'RingMat', hexc, 6.0))
    ring.parent = o; ring.matrix_parent_inverse = o.matrix_world.inverted()
    cn = o.constraints.new('CHILD_OF'); cn.target = WRIG; cn.subtarget = P + 'Head'
    cn.inverse_matrix = HM.inverted()
    base = o.location.copy()
    for f in range(1, FEND + 1, 8):                                    # gentle bob (bone space)
        t = f / 60.0 + (0 if side < 0 else 1.3)
        o.location = base + V((math.sin(t * 2.1) * 0.012, math.cos(t * 1.7) * 0.012, math.sin(t * 2.6) * 0.015)); o.keyframe_insert('location', frame=f)
    orbs.append((o, ring))
OA, RA = orbs[0]; OB, RB = orbs[1]
def orb_vis(o, spans):
    key_scale(o, 1, 0.0)
    for a, b, kind in spans:
        key_scale(o, a - 1, 0.0); key_scale(o, a + 8, 1.25); key_scale(o, a + 14, 1.0)
        key_scale(o, b - (18 if kind == 'shrink' else 8), 1.0)
        if kind == 'shrink': key_scale(o, b - 10, 1.3)
        key_scale(o, b, 0.0)
orb_vis(OA, [(T(1.50), T(6.30), 'cut'), (T(6.30), T(10.85), 'shrink'), (T(13.72), T(19.90), 'cut'), (T(21.90), T(28.0), 'cut'), (T(38.18), T(42.55), 'cut')])
# v201 review fix: in the office close-up her head turns into the orb; it becomes a small spark from f603 and fades into her head on "disappeared"
def orb_spark(o):
    fcs = [fc for fc in o.animation_data.action.fcurves if fc.data_path == 'scale'] if hasattr(o.animation_data.action, 'fcurves') else []
    for fc in fcs:
        for k in [k for k in fc.keyframe_points if 589 < k.co.x <= 651][::-1]: fc.keyframe_points.remove(k)
    for f, s_ in ((589, 1.0), (603, 0.30), (640, 0.16), (651, 0.0)): key_scale(o, f, s_)
orb_spark(OA)
orb_vis(OB, [(T(13.86), T(19.90), 'cut'), (T(21.90), T(28.0), 'cut'), (T(38.30), T(42.55), 'cut')])
# rings pulse while a voice speaks
def pulses(ring, windows, step=0.26):
    key_scale(ring, 1, 0.0)
    for a, b in windows:
        t = a
        while t < b:
            f = T(t); key_scale(ring, f - 1, 0.0); key_scale(ring, f, 0.6); key_scale(ring, f + 13, 1.5); key_scale(ring, f + 14, 0.0); t += step
SPEAK_A = [(4.48, 5.8), (16.18, 17.9), (18.86, 19.8), (25.14, 27.3), (40.38, 42.5)]
SPEAK_B = [(16.30, 17.9), (19.0, 19.8), (25.3, 27.3), (40.5, 42.5)]
pulses(RA, SPEAK_A); pulses(RB, SPEAK_B, 0.31)
# free orbs that fly out of the recovery window on "Goodbye"
sc.frame_set(T(42.5)); bpy.context.view_layer.update()
for o, nm_, hexc in ((OA, 'OrbAExit', '#bff6ff'), (OB, 'OrbBExit', '#ffd36b')):
    p0 = o.matrix_world.translation.copy()
    e = sphere(nm_, 0.03, glow(nm_ + 'Mat', hexc, 9.0), p0)
    hl_ = sphere(nm_ + 'Halo', 0.065, glow(nm_ + 'HaloMat', hexc, 2.5, alpha=0.35), p0); hl_.parent = e; hl_.matrix_parent_inverse = e.matrix_world.inverted()
    e.location = p0; e.keyframe_insert('location', frame=T(42.5))
    off = 0.12 if nm_ == 'OrbAExit' else -0.12
    for t, p in ((42.9, V((239.6 + off, 1.6, 1.75))), (43.4, V((239.7 + off, 2.6, 1.9))), (44.4, V((239.9 + off, 6.0, 2.6)))):
        e.location = p; e.keyframe_insert('location', frame=T(t))
    key_scale(e, 1, 0.0); key_scale(e, T(42.5) - 1, 0.0); key_scale(e, T(42.5), 1.0); key_scale(e, T(44.4), 0.6); key_scale(e, T(44.5), 0.0)

# ---------------- BALCONY: homeward arrow over the sea (16.5-18.6 s)
sc.frame_set(T(16.5)); bpy.context.view_layer.update()
a0 = OA.matrix_world.translation.copy()
cd = bpy.data.curves.new('ArrowC', 'CURVE'); cd.dimensions = '3D'; cd.bevel_depth = 0.022; cd.bevel_resolution = 3
sp = cd.splines.new('BEZIER'); sp.bezier_points.add(2)
for bp, p in zip(sp.bezier_points, (a0, V((80.0, 3.0, 2.6)), V((80.8, 14.0, 4.2)))):
    bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
arrow = bpy.data.objects.new('Arrow', cd); C_DEV.objects.link(arrow); arrow.data.materials.append(glow('ArrowMat', '#9ff3ff', 7.0))
cd.bevel_factor_end = 0.0; cd.keyframe_insert('bevel_factor_end', frame=T(16.45))
cd.bevel_factor_end = 1.0; cd.keyframe_insert('bevel_factor_end', frame=T(17.5))
cd.bevel_factor_start = 0.0; cd.keyframe_insert('bevel_factor_start', frame=T(18.3))
cd.bevel_factor_start = 1.0; cd.keyframe_insert('bevel_factor_start', frame=T(19.3))
bpy.ops.mesh.primitive_cone_add(radius1=0.16, depth=0.4, vertices=24, location=(80.8, 14.0, 4.2))
head = bpy.context.object; head.name = 'ArrowHead'; link_to(head, C_DEV); head.data.materials.append(glow('ArrowMat2', '#9ff3ff', 7.0))
d = (V((80.8, 14.0, 4.2)) - V((80.0, 3.0, 2.6))).normalized(); head.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
pop(head, T(17.4), T(19.3), 1.0, 6)
# ---------------- address pin (18.9-19.9 s): forms in front of her
PIN_LOC = V((79.88, -0.28, 1.42))
pin = sphere('PinHead', 0.07, glow('PinMat', '#8ff0ff', 6.0), PIN_LOC + V((0, 0, 0.06)))
bpy.ops.mesh.primitive_cone_add(radius1=0.06, depth=0.14, vertices=24, location=PIN_LOC + V((0, 0, -0.03)), rotation=(R(180), 0, 0))
pc = bpy.context.object; pc.name = 'PinTip'; link_to(pc, C_DEV); pc.data.materials.append(glow('PinMat2', '#8ff0ff', 6.0))
pdot = sphere('PinDot', 0.03, glow('PinDotMat', '#ffffff', 3.0), PIN_LOC + V((0, -0.06, 0.06)))
pinroot = bpy.data.objects.new('Pin', None); C_DEV.objects.link(pinroot); pinroot.location = PIN_LOC; bpy.context.view_layer.update()
for o in (pin, pc, pdot): o.parent = pinroot; o.matrix_parent_inverse = pinroot.matrix_world.inverted()
pop(pinroot, T(18.95), None, 1.0, 10)
pinroot.rotation_euler = (0, 0, 0); pinroot.keyframe_insert('rotation_euler', frame=T(19.0))
pinroot.rotation_euler = (0, 0, R(200)); pinroot.keyframe_insert('rotation_euler', frame=T(19.9))
key_scale(pinroot, T(19.9), 1.0); key_scale(pinroot, T(19.9) + 1, 0.0)

# ---------------- CAR (19.9-21.9): drives in along the lane and parks; DA KRAS FILMS on the near door (logo read #2)
car = bpy.data.objects['CarRig']
cx = pchip([T(19.9), T(21.0), T(21.6), T(21.9)], [117.0, 131.5, 136.8, 137.0])
for f in range(T(19.9), T(21.9) + 1):
    car.location = (cx(f), -3.2, 0.0); car.keyframe_insert('location', frame=f)
car.location = (137.0, -3.2, 0.0); car.keyframe_insert('location', frame=1)
car.location = (117.0, -3.2, 0.0); car.keyframe_insert('location', frame=T(19.9) - 1)
car.location = (137.0, -3.2, 0.0); car.keyframe_insert('location', frame=1)
set_interp(car, 'LINEAR')
# v201 review fix: the parked car leaves the set at the hospital cut (its body sat over the hospital camera's start: black f1315/1317)
car.location = (137.0, -40.0, 0.0); car.keyframe_insert('location', frame=T(21.9) + 1); set_interp(car, 'LINEAR')
# wheels spin: rotate wheel meshes about their own centres is costly to rig; the shot is a side track, motion reads from the background
sc.frame_set(T(21.9)); bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
hit, hl, hn, *_ = sc.ray_cast(dg, V((136.75, -8.0, 0.72)), V((0, 1, 0)))
print('DOOR_HIT', hit, hl)
LOGO_W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'brand', 'DaKrasFilms_logo_white.png')
bpy.ops.mesh.primitive_plane_add(size=1, location=(hl if hit else V((136.75, -4.08, 0.72))) + V((0, -0.012, 0)), rotation=(R(90), 0, 0))
dl = bpy.context.object; dl.name = 'LogoCarDoor'; dl.scale = (0.62, 0.18, 1); link_to(dl, C_PR)
m = bpy.data.materials.new('LogoCarMat'); m.use_nodes = True; Nn = m.node_tree.nodes; Ll = m.node_tree.links; Pb = Nn['Principled BSDF']
ti = Nn.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(LOGO_W); Ll.new(ti.outputs['Color'], Pb.inputs['Base Color']); Ll.new(ti.outputs['Alpha'], Pb.inputs['Alpha'])
Pb.inputs['Roughness'].default_value = 0.3; dl.data.materials.append(m)
mw = dl.matrix_world.copy(); dl.parent = car; dl.matrix_parent_inverse = car.matrix_world.inverted()

# ---------------- HOSPITAL: brain-icon sign (no text) + the orbs' hologram brain with the amber midline dot
src = bpy.data.objects['BrainSrc']
def brain_copy(name, size, loc, mat, rotz=0):
    o = src.copy(); o.data = src.data; o.name = name; C_PR.objects.link(o)          # shared mesh, object-linked material
    o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = mat
    o.scale = (size,) * 3; o.location = loc; o.rotation_euler = (0, 0, R(rotz)); return o
bpy.ops.mesh.primitive_cube_add(size=1, location=(137.0, 3.3, 0.55)); ped = bpy.context.object; ped.name = 'SignPedestal'
ped.scale = (1.3, 0.35, 1.1); link_to(ped, C_PR); ped.data.materials.append(mat_basic('SignWhite', '#ffffff', 0.3)); bevel_all(ped, 0.04, 3)
bpy.ops.mesh.primitive_cube_add(size=1, location=(137.0, 3.3, 0.55)); band = bpy.context.object; band.name = 'SignBand'
band.scale = (1.32, 0.36, 0.16); link_to(band, C_PR); band.data.materials.append(mat_basic('SignTeal', '#16a9c4', 0.35)); bevel_all(band, 0.02, 2)
sign_brain = brain_copy('SignBrain', 0.85, V((137.0, 3.3, 1.52)), mat_basic('SignBrainMat', '#ff8fb0', 0.3, coat=0.5), rotz=90)
holo = brain_copy('HoloBrain', 0.42, V((140.0, 0.80, 1.42)), glow('HoloMat', '#59e6ff', 3.0, alpha=0.45), rotz=90)
amber = sphere('HoloTumor', 0.045, glow('AmberMat', '#ffae1f', 7.0), (140.0, 0.80, 1.50))
pop(holo, T(25.45), T(28.0), 1.0, 14); pop(amber, T(26.5), T(28.0), 1.0, 8)
key_scale(holo, T(25.45) + 20, 1.0)
holo.scale = (0.42,) * 3
for o in (holo,):
    fcs = [fc for fc in iter_fcurves(o.animation_data.action) if fc.data_path == 'scale']
    for fc in fcs:
        for kp in fc.keyframe_points: kp.co.y *= 0.42; kp.handle_left.y *= 0.42; kp.handle_right.y *= 0.42
holo.rotation_euler = (0, 0, R(60)); holo.keyframe_insert('rotation_euler', frame=T(25.4))
holo.rotation_euler = (0, 0, R(150)); holo.keyframe_insert('rotation_euler', frame=T(28.0))

# ---------------- MRI: wall scan screen (grey slice -> cyan, amber midline tumour found 32.6 s), lift-out sphere 34.0-34.9
bpy.ops.mesh.primitive_cube_add(size=1, location=(201.9, 2.36, 1.6)); fr = bpy.context.object; fr.name = 'ScanFrame'
fr.scale = (1.42, 0.05, 0.9); link_to(fr, C_PR); fr.data.materials.append(mat_basic('ScanFrameM', '#2b3440', 0.3)); bevel_all(fr, 0.015, 2)
bpy.ops.mesh.primitive_plane_add(size=1, location=(201.9, 2.33, 1.6), rotation=(R(90), 0, 0)); scr = bpy.context.object; scr.name = 'ScanScreen'
scr.scale = (1.32, 0.80, 1); link_to(scr, C_PR)
m = bpy.data.materials.new('ScanMat'); m.use_nodes = True; Nn = m.node_tree.nodes; Ll = m.node_tree.links
for n in list(Nn):
    if n.type == 'BSDF_PRINCIPLED': Nn.remove(n)
t1 = Nn.new('ShaderNodeTexImage'); t1.image = bpy.data.images.load(os.path.join(TX, 'scan_grey.png'))
t2 = Nn.new('ShaderNodeTexImage'); t2.image = bpy.data.images.load(os.path.join(TX, 'scan_found.png'))
t3 = Nn.new('ShaderNodeTexImage'); t3.image = bpy.data.images.load(os.path.join(TX, 'scan_clear.png'))
mxa = Nn.new('ShaderNodeMix'); mxa.data_type = 'RGBA'; mxa.name = 'MIXA'; Ll.new(t1.outputs[0], mxa.inputs[6]); Ll.new(t2.outputs[0], mxa.inputs[7])
mxb = Nn.new('ShaderNodeMix'); mxb.data_type = 'RGBA'; mxb.name = 'MIXB'; Ll.new(mxa.outputs[2], mxb.inputs[6]); Ll.new(t3.outputs[0], mxb.inputs[7])
em = Nn.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.6; Ll.new(mxb.outputs[2], em.inputs[0]); Ll.new(em.outputs[0], Nn['Material Output'].inputs[0])
scr.data.materials.append(m)
def kv(sock, f, v): sock.default_value = v; sock.keyframe_insert('default_value', frame=f)
kv(mxa.inputs[0], 1, 0.0); kv(mxa.inputs[0], T(31.3), 0.0); kv(mxa.inputs[0], T(32.7), 1.0)
kv(mxb.inputs[0], 1, 0.0); kv(mxb.inputs[0], T(34.25), 0.0); kv(mxb.inputs[0], T(34.45), 1.0)
TUM = V((201.9 + 0.0, 2.32, 1.6 + 0.11))                             # matches the amber spot in make_tex.py (centre-top midline)
lift = sphere('TumorLift', 0.05, glow('AmberMat2', '#ffae1f', 7.0), TUM)
pop(lift, T(34.0), None, 1.0, 6)
lift.location = TUM; lift.keyframe_insert('location', frame=T(34.05))
lift.location = TUM + V((0, -0.55, 0.12)); lift.keyframe_insert('location', frame=T(34.6))
key_scale(lift, T(34.6), 1.4); key_scale(lift, T(34.85), 0.0)

# ---------------- RECOVERY: pillow + blanket, the quote as in-scene glowing text (VO caption suppressed for it)
sc.frame_set(mid('REC')); bpy.context.view_layer.update()
WHR = bone_world(WRIG, 'Head'); HIPR = bone_world(WRIG, 'Hips'); SPR = bone_world(WRIG, 'Spine1')
print('REC_HEAD', WHR, 'HIPS', HIPR)
bpy.ops.mesh.primitive_cube_add(size=1, location=(WHR.x - 0.02, 0.9, MATT + 0.06)); pil = bpy.context.object; pil.name = 'Pillow'
pil.scale = (0.38, 0.62, 0.12); link_to(pil, C_PR); pil.data.materials.append(mat_basic('PillowM', '#ffffff', 0.6))
bpy.ops.object.transform_apply(scale=True); bevel_all(pil, 0.05, 3); pil.modifiers.new('Sub', 'SUBSURF').levels = 2
bx0 = SPR.x + 0.05; bx1 = 240.95
bpy.ops.mesh.primitive_cube_add(size=1, location=((bx0 + bx1) / 2, 0.9, MATT + 0.13)); bl = bpy.context.object; bl.name = 'Blanket'
bl.scale = (bx1 - bx0, 0.92, 0.26); link_to(bl, C_PR); bl.data.materials.append(mat_basic('BlanketM', '#7fc8e8', 0.7))
bpy.ops.object.transform_apply(scale=True); bevel_all(bl, 0.08, 3); bl.modifiers.new('Sub', 'SUBSURF').levels = 2
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
fnt = bpy.data.fonts.load(FONT)
QUOTE = [('We are pleased to', 40.38, 2.42), ('have helped you.', 41.06, 2.22), ('Goodbye.', 42.16, 1.98)]
for k, (txt, t0, z) in enumerate(QUOTE):
    cu = bpy.data.curves.new(f'Quote{k}', 'FONT'); cu.body = txt; cu.font = fnt; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.size = 0.17 if k < 2 else 0.22; cu.extrude = 0.006
    o = bpy.data.objects.new(f'Quote{k}', cu); C_DEV.objects.link(o); o.location = (239.75, 1.05, z); o.rotation_euler = (R(90), 0, 0)
    o.data.materials.append(glow(f'QuoteMat{k}', '#fff6d8' if k < 2 else '#bff6ff', 4.0))
    key_scale(o, 1, 0.0); key_scale(o, T(t0) - 1, 0.0); key_scale(o, T(t0) + 8, 1.08); key_scale(o, T(t0) + 14, 1.0)
    key_scale(o, T(43.05), 1.0); key_scale(o, T(43.5), 0.0)
    o.keyframe_insert('location', frame=T(43.05)); o.location = (239.75, 1.05, z + 0.35); o.keyframe_insert('location', frame=T(43.5))

bpy.data.objects.remove(src)
# ---------------- camera: one camera, PCHIP per set block; hard cuts between sets (key every frame, no motion blur)
cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera')); C_DEV.objects.link(cam); sc.camera = cam
cam.data.sensor_width = 36; cam.data.dof.use_dof = True; cam.data.clip_start = 0.02
aim = bpy.data.objects.new('CamAim', None); C_DEV.objects.link(aim)
tt = cam.constraints.new('TRACK_TO'); tt.target = aim; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
cam.data.dof.focus_object = aim
WH = {k: head_at(WRIG, mid(k)) for k in ('HOME', 'OFFICE', 'BALC', 'HOSP', 'REC')}
WH['MRI0'] = head_at(WRIG, T(28.5)); WH['MRI1'] = head_at(WRIG, T(31.0))
MH = {k: head_at(MRIG, mid(k)) for k in ('BALC', 'HOSP', 'MRI', 'REC')}
OH = head_at(ORIG, mid('OFFICE'))
print('HEADS', WH, MH, OH)
SCR = V((201.9, 2.33, 1.6)); HOLO = V((140.0, 0.80, 1.45)); BOOKS = V((0.48, 0.02, 0.84))
w = WH['HOME']; o_ = WH['OFFICE']; b_ = WH['BALC']; mb = MH['BALC']; h_ = WH['HOSP']; mh = MH['HOSP']; r_ = WH['REC']; mr = MH['REC']
SHOTS = {
 'HOME': [(0.00, V((0.62, -1.05, 1.30)), V((0.15, 0.30, 1.05)), 26), (1.30, V((-0.25, -0.80, 1.42)), w + V((-0.10, 0, -0.14)), 32),
          (1.70, V((-0.55, -0.62, 1.58)), w + V((-0.14, 0, -0.04)), 35), (2.70, V((-0.40, -0.52, 1.62)), w + V((-0.12, 0, -0.04)), 40),
          (3.70, V((0.22, -0.62, 1.58)), w + V((-0.10, 0, -0.06)), 38), (4.70, V((0.05, -0.40, 1.60)), w + V((-0.04, 0, -0.04)), 46),
          (5.60, V((-0.38, -0.55, 1.55)), w + V((-0.10, 0, -0.06)), 40), (6.30, V((-0.45, -0.70, 1.50)), w + V((-0.10, 0, -0.08)), 36)],
 'OFFICE': [(6.30, V((39.35, -2.60, 1.55)), V((39.85, 1.0, 1.30)), 26), (7.50, V((39.65, -2.0, 1.52)), (o_ + OH) / 2 + V((0, 0, -0.12)), 30),
            (8.40, V((39.25, -0.75, 1.30)), (PILL + OH) / 2 + V((0, 0, 0.05)), 26), (9.20, V((39.45, -0.55, 1.22)), (PILL * 0.6 + OH * 0.4) + V((0, 0, 0.0)), 28),
            (9.80, V((39.55, -0.55, 1.58)), o_ + V((-0.04, 0, -0.06)), 38), (10.55, V((39.20, -0.45, 1.66)), o_ + V((-0.14, -0.10, 0.02)), 40),
            (11.20, V((39.45, -0.68, 1.62)), o_ + V((0, 0, -0.06)), 36), (11.70, V((39.55, -0.85, 1.60)), o_ + V((0, 0, -0.08)), 34)],
 'BALC': [(11.70, V((80.35, -2.30, 2.60)), V((80.05, 1.2, 1.15)), 22), (12.60, V((80.20, -1.65, 1.78)), (b_ + mb) / 2 + V((0, 0, -0.12)), 28),
          (13.70, V((79.05, -0.95, 1.68)), b_ + V((0.0, 0, -0.04)), 32), (14.70, V((79.95, -0.85, 1.66)), b_ + V((0.05, 0, -0.04)), 34),
          (15.60, V((80.05, -0.80, 1.72)), mb + V((0, 0, -0.06)), 35), (16.40, V((80.45, -1.25, 1.55)), V((80.05, 1.6, 2.05)), 26),
          (17.50, V((80.10, -1.00, 1.30)), V((80.25, 8.0, 3.70)), 24), (18.50, V((79.85, -0.95, 1.60)), b_ + V((0, -0.2, -0.04)), 32),
          (19.30, V((79.75, -1.30, 1.70)), PIN_LOC + V((0, 0.2, 0)), 32), (19.90, V((79.70, -1.15, 1.70)), PIN_LOC + V((0, 0.2, 0)), 34)],
 'CAR': [(19.90, V((118.6, -8.2, 1.15)), V((118.0, -3.2, 0.85)), 30), (21.0, V((131.5, -8.0, 1.10)), V((132.0, -3.2, 0.85)), 30),
         (21.6, V((136.0, -7.8, 1.05)), V((136.9, -3.2, 0.80)), 32), (21.9, V((136.2, -7.7, 1.05)), V((137.0, -3.2, 0.80)), 33)],
 'HOSP': [(21.90, V((140.30, -1.70, 0.90)), V((140.0, 4.0, 3.40)), 22), (23.10, V((138.55, -0.60, 1.30)), V((137.3, 3.3, 1.45)), 28),
          (24.30, V((139.85, -1.30, 1.35)), V((140.0, 17.0, 11.0)), 22), (25.20, V((140.3, -1.75, 1.52)), (h_ + mh) / 2 + V((0, 0, -0.16)), 24),
          (26.20, V((140.0, -0.95, 1.55)), HOLO + V((0, 0, 0.05)), 30), (27.20, V((140.45, -1.05, 1.58)), HOLO + V((0.1, 0, 0.05)), 28), (28.0, V((140.5, -1.0, 1.60)), HOLO + V((0.1, 0, 0.05)), 28)],
 'MRI': [(28.00, V((201.9, -1.00, 2.30)), V((200.0, 1.0, 1.0)), 26), (29.30, V((199.45, 0.25, 1.38)), WH['MRI0'], 40),
         (30.40, V((200.1, -0.25, 1.60)), V((198.9, 1.0, 1.05)), 28), (31.20, V((201.9, 0.95, 1.70)), SCR, 32),
         (32.10, V((201.9, 1.30, 1.62)), SCR, 36), (33.00, V((201.9, 1.40, 1.62)), SCR, 36),
         (33.40, V((202.65, 2.00, 1.66)), MH['MRI'] + V((0, 0, -0.06)), 32), (33.95, V((202.55, 2.00, 1.66)), MH['MRI'] + V((0, 0, -0.06)), 34),
         (34.25, V((201.9, 1.15, 1.62)), SCR + V((0, 0, 0.08)), 34), (34.90, V((201.9, 0.95, 1.62)), SCR + V((0, -0.3, 0.10)), 32)],
 'REC': [(34.90, V((239.95, 0.25, 2.55)), V((239.7, 0.9, 0.75)), 24), (36.00, V((239.30, 0.22, 1.18)), r_ + V((0, 0, 0.02)), 40),
         (37.20, V((239.95, 0.05, 1.72)), mr + V((0, 0, 0.06)), 26), (38.20, V((239.75, -0.10, 1.35)), r_ + V((0.10, 0, 0.18)), 30),
         (39.70, V((241.9, -0.85, 1.25)), V((239.8, 1.0, 1.70)), 24), (40.80, V((241.0, -1.60, 1.45)), V((239.85, 1.05, 2.05)), 24),
         (42.40, V((240.4, -1.20, 1.60)), V((239.75, 1.6, 1.85)), 24), (43.30, V((240.9, -0.80, 1.45)), V((239.6, 1.6, 1.30)), 26),
         (44.40, V((240.2, -2.40, 1.80)), V((239.9, 1.2, 1.15)), 24), (46.50, V((240.4, -3.10, 2.00)), V((239.9, 1.2, 1.15)), 24)],
}
for kname, K in SHOTS.items():
    a, b = fb(kname), fb(kname, 1)
    xs = [T(k[0]) for k in K]
    fl = [pchip(xs, [k[1][i] for k in K]) for i in range(3)]
    fa = [pchip(xs, [k[2][i] for k in K]) for i in range(3)]
    fln = pchip(xs, [k[3] for k in K])
    for f in range(a, b + 1):
        cam.location = [g(f) for g in fl]; cam.keyframe_insert('location', frame=f)
        aim.location = [g(f) for g in fa]; aim.keyframe_insert('location', frame=f)
        cam.data.lens = fln(f); cam.data.keyframe_insert('lens', frame=f)
cam.data.dof.aperture_fstop = 8.0
for idb in (cam, aim, cam.data):
    set_interp(idb, 'LINEAR')

# ---------------- VO + markers
sc.sequence_editor_create()
VO = os.environ.get('VO')
if VO and os.path.exists(VO):
    sc.sequence_editor.strips.new_sound('VO', VO, 1, 1)
for k, (a, b) in B.items():
    sc.timeline_markers.new(k, frame=F(a))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT, FEND)
