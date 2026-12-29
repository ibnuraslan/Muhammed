"""WTF-009 v202 build (director audit Dec 28: cutaways, clinic patient + ring magnet, hero robot, no logos/rings, MAIN acting, dark hair, lower lab exposure):
blender -b BASE.blend --python build.py -- OUT.blend [MONITOR_IMG]
BASE = the WTF-005_v201 package (lab set + MAIN rig with the C27/C32 hair fix); everything WTF-005-specific is removed here.
Timed to the client VO (timing/WTF-009_VO.words.json): frame = 1 + round(s*60). Plan: blender/director/plans/WTF-009_PLAN.md
(build deviations listed in STATUS.md)."""
import bpy, sys, os, math, random, json
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from slib import *
from char import *
import mperf, artery as art
V = Vector
A = sys.argv[sys.argv.index('--') + 1:]
OUT = os.path.abspath(A[0]); MONIMG = os.path.abspath(A[1]) if len(A) > 1 and A[1] != 'none' else None
OLDER_BLEND = os.path.abspath(A[2]) if len(A) > 2 else '/tmp/claude-0/s/648545638604/scratchpad/older/Older_rig.blend'
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
FEND = 2014          # VO ends 31.56 s (f1894); f1895-2014 = moving end-card tail (logo + credit overlay in post)
sc = bpy.context.scene

# ---------------- shots (film frames, VO word onsets)
SH = {1: (1, 157), 'A1': (158, 336), 'M1': (337, 386), 'P1': (387, 493), 'A2': (494, 700), 'P2': (701, 776), 'A3': (777, 866),
      5: (867, 1080), 6: (1081, 1199), 'CA': (1200, 1290), '6b': (1291, 1400), 'CB': (1401, 1460), '6c': (1461, 1510), 7: (1511, FEND)}
KS = {'A1': 2, 'A2': 2, 'A3': 2, '6b': 6, '6c': 6}   # artery cut-ins share one continuous camera path per stretch
ART_SHOTS = ('A1', 'A2', 'A3', 6, '6b', '6c')
LAB_SHOTS = (1, 5, 7)

# ================= clean the base file
for cn in ('MICRO', 'DEVICES'):
    c = bpy.data.collections.get(cn)
    if c:
        for o in list(c.all_objects): bpy.data.objects.remove(o)
        bpy.data.collections.remove(c)
for o in list(bpy.data.objects):
    if o.name.startswith(('M_IKT', 'M_IKP')) or o.type == 'CAMERA': bpy.data.objects.remove(o)
for o in bpy.data.objects:
    if o.animation_data: o.animation_data_clear()
    if o.type == 'MESH' and o.data.shape_keys and o.data.shape_keys.animation_data: o.data.shape_keys.animation_data_clear()
for m in bpy.data.materials:
    if m.node_tree and m.node_tree.animation_data: m.node_tree.animation_data_clear()
for l in bpy.data.lights:
    if l.animation_data: l.animation_data_clear()
MRIG = bpy.data.objects['Main_Rig']; MBODY = bpy.data.objects['Main_Body']; MR = bpy.data.objects['MAIN_ROOT.001']; MR.name = 'MAIN_ROOT'
for pb in MRIG.pose.bones:
    for cn in list(pb.constraints): pb.constraints.remove(cn)
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
JAWB = MRIG.pose.bones.get('mixamorig:Jaw')
for kb in MBODY.data.shape_keys.key_blocks[1:]: kb.value = 0
if sc.sequence_editor:
    for s in list(sc.sequence_editor.strips_all): sc.sequence_editor.strips.remove(s)
for im in list(bpy.data.images):
    if im.users == 0: bpy.data.images.remove(im)
sc.frame_start, sc.frame_end = 1, FEND; sc.render.fps = 60
C_LAB = bpy.data.collections['LAB']; C_CH = bpy.data.collections['CHAR']
C_DEV = coll('DEVICES9'); C_ART = coll('ARTERY')
top = 1.0
DY = -0.62                      # MAIN's second bench position (S5, S7)

# monitor: the robot-next-to-a-red-cell still (pass 2) or a calm teal screen
scr = [o for o in bpy.data.objects if o.name.startswith('Mon_Screen')]
for i, o in enumerate(scr):
    if i > 0: bpy.data.objects.remove(o); continue
    m = bpy.data.materials.new('Mon9'); m.use_nodes = True; N = m.node_tree.nodes; Lk = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    e = N.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = 1.6
    if MONIMG and os.path.exists(MONIMG):
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(MONIMG); Lk.new(t.outputs[0], e.inputs['Color'])
    else: e.inputs['Color'].default_value = (*srgb('#2bb7c9'), 1)
    Lk.new(e.outputs[0], N['Material Output'].inputs[0]); o.data.materials.clear(); o.data.materials.append(m)

# ================= lab devices (S5 + S7): two clear vessel-model tubes, ring magnet on tube A, control box with dial
def cyl(name, r, depth, loc, rot=(0, 0, 0), mat=None, verts=40, C=C_DEV):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; link_to(o, C)
    for p in o.data.polygons: p.use_smooth = True
    if mat: o.data.materials.append(mat)
    return o
def box(name, size, loc, mat=None, bev=0.006, C=C_DEV):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True); link_to(o, C)
    if bev: bevel_all(o, bev, 3)
    if mat: o.data.materials.append(mat)
    return o
glass = bpy.data.materials.new('Glass9'); glass.use_nodes = True
gp = glass.node_tree.nodes['Principled BSDF']; gp.inputs['Transmission Weight'].default_value = 1.0; gp.inputs['Roughness'].default_value = 0.04
gp.inputs['IOR'].default_value = 1.08; gp.inputs['Base Color'].default_value = (*srgb('#f2feff'), 1); gp.inputs['Specular IOR Level'].default_value = 0.6
plasma = mat_basic('Plasma9', '#ffe6d8', rough=0.15); pp = plasma.node_tree.nodes['Principled BSDF']
pp.inputs['Transmission Weight'].default_value = 0.9; pp.inputs['IOR'].default_value = 1.02
white = mat_basic('DevWhite', '#f4f7f8', rough=0.35, coat=0.4)
teal = mat_basic('DevTeal', '#14a8b8', rough=0.3, coat=0.5)
clotm = mat_basic('LabClot', '#8e0a1e', rough=0.45, coat=0.3)
TZ = top + 0.075; TL = 0.44
TA = V((0.66, DY, TZ)); TB = V((0.80, DY, TZ))     # v202: robot tube A at the back (its 6x sign reads against the clear background)
for nm, c in (('TubeA', TA), ('TubeB', TB)):
    cyl(nm, 0.022, TL, c, (math.pi / 2, 0, 0), glass, 48)
    cyl(nm + '_Plasma', 0.0185, TL - 0.01, c, (math.pi / 2, 0, 0), plasma, 32)
    for s in (-1, 1):
        box(nm + '_Cradle%d' % s, (0.05, 0.03, 0.05), c + V((0, s * (TL / 2 - 0.04), -0.045)), white)
CLOT = {}
for nm, c in (('A', TA), ('B', TB)):
    o = cyl('LabClot' + nm, 0.0184, 0.075, c + V((0, 0.06, 0)), (math.pi / 2, 0, 0), clotm, 32)
    tx = bpy.data.textures.new('LabClotN', 'CLOUDS'); tx.noise_scale = 0.012
    s = o.modifiers.new('sub', 'SUBSURF'); s.levels = 2; s.render_levels = 2
    d = o.modifiers.new('d', 'DISPLACE'); d.texture = tx; d.strength = 0.004
    CLOT[nm] = o
# v202: no rings on the bench. The lab experiment's rotating field comes from a spinning bar magnet in a base under tube A
# (a physical, non-glowing part), and the controls are a plain box with a dial. No logos anywhere (client, Dec 28).
coil_m = emit_mat('Coil9', '#38f2ff', 0.0)          # used by the clinic ring magnet's coil
RING_C = TA + V((0, -0.09, 0))
box('Spin_Base', (0.09, 0.10, 0.028), V((TA.x, RING_C.y, top + 0.014)), teal, 0.006)
COIL = bpy.data.objects.new('Spin_Pivot', None); C_DEV.objects.link(COIL); COIL.location = V((TA.x, RING_C.y, top + 0.034))
mag_r = mat_basic('MagRed', '#d8312c', rough=0.3, coat=0.5); mag_s = mat_basic('MagSteel', '#c9d2d8', rough=0.25, metal=0.8)
for k, (m_, sgn) in enumerate(((mag_r, 1), (mag_s, -1))):
    o = box('Spin_Bar%d' % k, (0.035, 0.014, 0.012), V((0, 0, 0)), m_, 0.003)
    o.parent = COIL; o.location = V((sgn * 0.0175, 0, 0))
CB = V((0.47, DY - 0.30, top + 0.045))
box('Ctrl_Box', (0.085, 0.17, 0.09), CB + V((-0.0175, 0, 0)), white, 0.012)
box('Ctrl_Panel', (0.004, 0.15, 0.05), CB + V((0.026, 0, 0.008)), teal, 0.002)
DIAL = CB + V((-0.02, 0.02, 0.045 + 0.012))
dial = cyl('Ctrl_Dial', 0.024, 0.024, DIAL, mat=mat_basic('DialGrey', '#3a4148', rough=0.3, metal=0.4))
nub = box('Ctrl_DialMark', (0.004, 0.018, 0.004), DIAL + V((0, 0.012, 0.013)), mat_basic('DialMark', '#e8f0f2', rough=0.3), 0); nub.parent = dial
nub.matrix_parent_inverse = dial.matrix_world.inverted()
# 6x / 1x result signs: solid 3D objects standing on the bench on small stands (no glow, no stickers)
def tag_text(name, txt, loc, col, size):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = txt; cu.size = size; cu.align_x = 'CENTER'; cu.extrude = size * 0.12
    cu.bevel_depth = size * 0.015; cu.bevel_resolution = 2
    o = bpy.data.objects.new(name, cu); C_DEV.objects.link(o); o.location = loc; o.rotation_euler = (math.pi / 2, 0, math.radians(90 - 28))
    o.data.materials.append(mat_basic(name + 'M', col, rough=0.25, coat=0.8)); return o
T6 = tag_text('Tag_6x', '6\u00d7', V((TA.x, DY + 0.06, top + 0.115)), '#7ed321', 0.085)   # on a thin post right above the robot tube's (dissolved) clot
T1 = tag_text('Tag_1x', '1\u00d7', V((TB.x, DY - 0.10, top + 0.115)), '#f2f4f5', 0.065)   # above the slow (medicine-only) tube
for tg in (T6, T1):      # sign holder post, parented so it pops in with its sign
    bpy.context.view_layer.update(); L = tg.location
    px = L.x + (0.030 if tg is T6 else 0.036)        # beside its tube (between the tubes for 6x, camera side for 1x)
    po = cyl(tg.name + '_Post', 0.004, 0.118, V((px, L.y, top + 0.059)), mat=white, verts=12)
    po.parent = tg; po.matrix_parent_inverse = tg.matrix_world.inverted()
def pop(o, f, s1=1.0):
    for ff, s in ((f - 1, 0.0), (f, 0.0), (f + 8, 1.12 * s1), (f + 14, 0.97 * s1), (f + 20, s1)):
        o.scale = (s, s, s); o.keyframe_insert('scale', frame=ff)
pop(T6, 1737); pop(T1, 1846)
# robot specks + amber medicine specks in the tubes (S5/S7 visual cue)
spk_m = emit_mat('Speck', '#45f4ff', 2.5); med_m = emit_mat('MedSpeck', '#ffb02e', 2.5)
SPECKS = []
random.seed(4)
for k in range(9):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.0035, location=TA)
    o = bpy.context.object; o.name = 'TubeRobot%d' % k; link_to(o, C_DEV); o.scale = (2.0, 1, 1); o.data.materials.append(spk_m)
    SPECKS.append((o, random.uniform(0, 6.28), random.uniform(-0.15, -0.02)))
for k in range(14):
    for nm, c in (('A', TA), ('B', TB)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.003, location=c)
        o = bpy.context.object; o.name = 'TubeMed%s%d' % (nm, k); link_to(o, C_DEV); o.data.materials.append(med_m)
        a = random.uniform(0, 6.28); r = random.uniform(0.002, 0.014); y0 = random.uniform(-0.12, 0.0)
        SPECKS.append((o, a, y0, r, nm))

# lights for the second bench position (lab rig lights aim at the scope; add a soft key + rim for DY)
def area(name, energy, size, loc, tgt, col='#ffffff', C=C_DEV, shape='DISK'):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size; l.color = srgb(col); l.shape = shape
    o = bpy.data.objects.new(name, l); C.objects.link(o); o.location = loc
    o.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
area('L9_Key', 240, 1.4, (1.5, DY - 1.2, 2.5), (0.5, DY, 1.15), '#fff1dc')
area('L9_Rim', 160, 1.0, (-0.9, DY - 0.9, 2.2), (0.3, DY, 1.4), '#9fefff')

# ================= MAIN
mperf.palm_info(MRIG)
T = add_ik(MRIG, C_CH, 'M')
Y, Z, X = (0, 1, 0), (0, 0, 1), (1, 0, 0)
def eyes():
    bpy.context.view_layer.update(); r = MRIG.matrix_world; pb = MRIG.pose.bones
    return (r @ pb['mixamorig:LeftEye'].head + r @ pb['mixamorig:RightEye'].head) / 2
SCOPE = (0.68, 0.0)
ms = [o for o in bpy.data.objects['Microscope'].children_recursive if o.type == 'MESH']
pts = [o.matrix_world @ v.co for o in ms for v in o.data.vertices]
zmax = max(p.z for p in pts); EP = sum([p for p in pts if p.z > zmax - 0.05], V()) / len([p for p in pts if p.z > zmax - 0.05])
LEAN = [('Hips', Y, 32), ('LeftUpLeg', Y, -32), ('RightUpLeg', Y, -32), ('Spine', Y, 7), ('Spine1', Y, 5), ('Spine2', Y, 4), ('Neck', Y, 6), ('Head', Y, 10)]
MR.location = (0, 0, 0); bpy.context.view_layer.update()
mperf.key_body(MRIG, 1, LEAN, (-0.06, 0, -0.02))
e = eyes(); ROOTX = EP.x - e.x - 0.045 + MR.location.x
exec(open(os.path.join(HERE, 'clinic.py')).read())
def root_at(f, y):
    MR.location = (ROOTX, y, 0); MR.keyframe_insert('location', frame=f)
def root_c(f):
    MR.location = (CMX, CO.y, 0); MR.keyframe_insert('location', frame=f)
root_at(1, 0.0); root_at(866, 0.0); root_c(867); root_c(1018); root_c(1080); root_at(1081, DY)
root_c(1200); root_c(1290); root_at(1291, DY); root_c(1401); root_c(1460); root_at(1461, DY)
for fc in iter_fcurves(MR.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
bpy.context.scene.frame_set(1)
def lean_var(back=0.0, look_left=0.0, brow_head=0.0):
    return [('Hips', Y, 32 - back), ('LeftUpLeg', Y, -(32 - back)), ('RightUpLeg', Y, -(32 - back)), ('Spine', Y, 7), ('Spine1', Y, 5),
            ('Spine2', Y, 4 - back * 0.3), ('Neck', Y, 6), ('Head', Y, 10 - brow_head), ('Neck', Z, look_left * 0.4), ('Head', Z, look_left * 0.6)]
STAND = lambda look=0.0, tilt=0.0: [('Spine1', Y, 3), ('Spine2', Z, look * 0.25), ('Neck', Z, look * 0.35), ('Head', Z, look * 0.4), ('Head', Y, tilt)]
BENDW = lambda bend, look=0.0, tilt=0.0: [('Hips', Y, bend), ('LeftUpLeg', Y, -bend), ('RightUpLeg', Y, -bend), ('Spine', Y, 4), ('Spine1', Y, 3),
                                          ('Spine2', Z, look * 0.25), ('Neck', Z, look * 0.35), ('Head', Z, look * 0.4), ('Head', Y, tilt)]
LAUGH_BACK = lambda s: [('Spine', Y, 2), ('Spine1', Y, 1), ('Spine2', Z, -2), ('Neck', Z, -4 + s * 0.6), ('Head', Z, -6 + s * 0.6), ('Head', Y, -8)]
def body(f, rots, off=(-0.06, 0, -0.02)): mperf.key_body(MRIG, f, rots, off)
# S1 (f1-157): at the eyepieces, pulls back + looks to the camera side on "robots", eyes wide, back to the scope
body(1, lean_var(back=12, look_left=-24, brow_head=10)); body(26, lean_var(back=13, look_left=-28, brow_head=10)); body(50, lean_var(back=3, look_left=-6, brow_head=2))
body(74, lean_var()); body(98, lean_var(back=6, look_left=-12, brow_head=5)); body(124, lean_var(back=13, look_left=-28, brow_head=10)); body(157, lean_var(back=14, look_left=-30, brow_head=11))
# M1 cutaway (f337-386): pulls back from the eyepiece, worried glance toward the camera side, then back to the scope
body(337, lean_var(back=13, look_left=-28, brow_head=10)); body(355, lean_var(back=16, look_left=-34, brow_head=12)); body(386, lean_var(back=12, look_left=-22, brow_head=9))
# S5 clinic (f867-1018): at the console, right hand on the dial, left arm relaxed; looks from the dial to the ring and the patient
S5 = (0.05, 0, 0)
body(867, BENDW(8, -10, 4), S5); body(900, BENDW(10, -6, 6), S5); body(935, BENDW(10, 12, 4), S5); body(975, BENDW(9, 18, 2), S5); body(1018, BENDW(9, 14, 2), S5); body(1050, BENDW(8, 4, -2), S5); body(1080, BENDW(9, 10, 2), S5)   # v203: 'doctors could make' on MAIN
# v203 cutaways in the clinic: CA (f1200-1290) watches the ring spin around the patient; CB (f1401-1460) close-up, relieved nod
body(1200, BENDW(9, 16, 2), S5); body(1245, BENDW(8, 20, 0), S5); body(1290, BENDW(9, 14, 2), S5)
body(1401, BENDW(7, 6, -2), S5); body(1425, BENDW(6, 2, 4), S5); body(1445, BENDW(6, 0, -3), S5); body(1460, BENDW(6, 2, 2), S5)
# S7 (f1511-2014): checks the tubes, straightens and turns to the camera on "six", points at the robot tube, laughs,
# points at the slow tube on "medication alone", then grins and nods to the camera (camera keeps moving)
body(1511, BENDW(14, 6, 8), S5); body(1560, BENDW(18, 10, 10), S5); body(1620, BENDW(20, 2, 12), S5); body(1680, BENDW(22, -2, 13), S5); body(1712, BENDW(22, 0, 12), S5)
body(1737, BENDW(8, -16, 0), S5); body(1752, BENDW(5, -22, -2), S5); body(1768, LAUGH_BACK(-14), (0.04, 0, 0)); body(1790, LAUGH_BACK(-22), (0.04, 0, 0)); body(1812, BENDW(6, -18, 0), S5)
body(1840, BENDW(10, 6, 6), S5); body(1870, BENDW(11, 8, 7), S5); body(1900, BENDW(6, -14, 0), S5)
# v203 ending (director): straightens, turns to the camera and fist-pumps, grinning, while the camera keeps moving
body(1914, STAND(-22, -6), (0.05, 0, 0)); body(1932, STAND(-24, -2), (0.06, 0, 0.01)); body(1950, STAND(-21, -7), (0.05, 0, 0))
body(1970, STAND(-20, -3), (0.06, 0, 0.01)); body(1990, STAND(-18, -5), (0.05, 0, 0)); body(FEND, STAND(-16, -2), (0.05, 0, 0))

KNOB = V((SCOPE[0] - 0.10, -0.14, top + 0.12))
def shoulder(s):
    bpy.context.view_layer.update(); return MRIG.matrix_world @ MRIG.pose.bones['mixamorig:' + ('Left' if s == 'L' else 'Right') + 'Arm'].head
def palm_down(s, f, loc, fwd=(1, 0.15, 0)):
    M = mperf.hand_rot(s, V(fwd), V((0, 0, 1)) if s == 'L' else V((0, 0, -1)))
    key_ik_m(T, s, f, V(loc), M, shoulder(s) + V((-0.35, 0.4 if s == 'L' else -0.4, -0.35)))
def on_knob(f, roll=0.0):
    M = mperf.hand_rot('R', V((0.6, 0.6, -0.3)), V((0.3, 0.7, 0)))
    M = Matrix.Rotation(math.radians(roll), 3, V((0, 1, 0))) @ M
    key_ik_m(T, 'R', f, KNOB, M, shoulder('R') + V((-0.3, -0.35, -0.3)))
LPALM = (0.50, 0.26, top + 0.032)
for f, r in ((1, 0), (14, 12), (28, 0), (120, 0), (140, 10), (157, 0), (337, 0), (360, 6), (386, 0)):
    bpy.context.scene.frame_set(f); on_knob(f, r)
for f in (1, 157, 337, 386):
    bpy.context.scene.frame_set(f); palm_down('L', f, LPALM)
grip(MRIG, 1, 'R', 'pinch'); grip(MRIG, 1, 'L', 'flat')
# S5: pinch on the dial top, turn it on "magnets" (f903)
def on_dial(f, turn=0.0, dpos=None):
    M = mperf.hand_rot('R', V((0.85, 0.35, -0.25)), V((0.15, 0.1, -1.0)))
    M = Matrix.Rotation(math.radians(turn), 3, V((0, 0, 1))) @ M
    key_ik_m(T, 'R', f, (dpos or DIAL) + V((-0.016, 0.0, 0.05)), M, shoulder('R') + V((-0.3, -0.4, -0.35)))
def release(s, f):
    tgt, po, ik, cr = T[s]; ik.influence = 0; ik.keyframe_insert('influence', frame=f); cr.influence = 0; cr.keyframe_insert('influence', frame=f)
for f, t in ((867, 0), (890, 0), (912, 22), (1018, 22), (1080, 22)):
    bpy.context.scene.frame_set(f); on_dial(f, t, DIALc)
grip(MRIG, 867, 'R', 'pinch')
release('L', 867); release('L', 1018); release('L', 1080); grip(MRIG, 867, 'L', 'relaxed')
for f in (1200, 1290, 1401, 1460):
    bpy.context.scene.frame_set(f); on_dial(f, 22, DIALc)
for f in (1200, 1290, 1401, 1460): release('L', f)
grip(MRIG, 1200, 'R', 'pinch'); grip(MRIG, 1460, 'R', 'pinch')
dialc.rotation_mode = 'XYZ'
for f, t in ((890, 0), (912, 22)):
    dialc.rotation_euler = (0, 0, math.radians(t)); dialc.keyframe_insert('rotation_euler', frame=f)
# S7: left palm flat on the bench edge throughout; right hand on the box, then points (robot tube, slow tube), back on the box
BOXP = (0.44, DY - 0.31, top + 0.09 + 0.032)
def point_at(f, p, reach=0.50):
    sh = shoulder('R'); d = (V(p) - sh).normalized()
    M = mperf.hand_rot('R', d, V((0, 0, -1)))
    key_ik_m(T, 'R', f, sh + d * reach, M, sh + V((-0.25, -0.30, -0.40)))
for f in (1511, 1640, 1735, 1800, 1880, 1925, FEND):
    bpy.context.scene.frame_set(f); palm_down('L', f, (0.44, DY + 0.30, top + 0.032), (0.9, 0.4, 0))
for f in (1511, 1640, 1712, 1735):
    bpy.context.scene.frame_set(f); palm_down('R', f, BOXP, (1, 0.1, 0))
for f in (1750, 1790, 1812):
    bpy.context.scene.frame_set(f); point_at(f, CLOT['A'].location + V((0, 0, 0.02)))
for f in (1845, 1880):
    bpy.context.scene.frame_set(f); point_at(f, CLOT['B'].location + V((0, 0, 0.02)), 0.47)
def pump(f, up=True):
    sh = shoulder('R'); M = mperf.hand_rot('R', V((0.25, -0.1, 1.0)), V((-1.0, 0.2, 0.0)))
    tgt = sh + (V((0.20, -0.07, -0.01)) if up else V((0.22, -0.07, -0.15)))
    key_ik_m(T, 'R', f, tgt, M, sh + V((0.05, -0.30, -0.42)))
for f, up in ((1912, True), (1922, False), (1932, True), (1942, False), (1952, True), (1990, True), (FEND, True)):
    bpy.context.scene.frame_set(f); pump(f, up)
grip(MRIG, 1511, 'R', 'flat'); grip(MRIG, 1511, 'L', 'flat'); grip(MRIG, 1735, 'R', 'flat'); grip(MRIG, 1746, 'R', 'point')
grip(MRIG, 1885, 'R', 'point'); grip(MRIG, 1900, 'R', 'relaxed'); grip(MRIG, 1910, 'R', 'fist')
set_interp(MRIG, 'BEZIER')
CUTS = (157, 386, 866, 1080, 1290, 1460)
for s in 'LR':
    for o in T[s][:2]: set_interp(o, 'BEZIER')
# cuts: hold the IK targets constant across the shot changes (no smear)
for s in 'LR':
    for o in T[s][:2]:
        for fc in iter_fcurves(o.animation_data.action):
            for k in fc.keyframe_points:
                if int(round(k.co.x)) in CUTS: k.interpolation = 'CONSTANT'
for fc in iter_fcurves(MRIG.animation_data.action):
    for k in fc.keyframe_points:
        if int(round(k.co.x)) in CUTS: k.interpolation = 'CONSTANT'

# face: expressions every ~0.3 s in the lab shots, blinks, jaw
FB = [(1, 'eyeswide', 2), (18, 'delight', 6), (42, 'grin', 6), (64, 'focus', 6), (88, 'squint', 6), (110, 'eyeswide', 6), (130, 'surprise', 6), (148, 'delight', 6),
      (337, 'worried', 4), (352, 'eyeswide', 5), (370, 'worried', 6),
      (1022, 'eyeswide', 6), (1050, 'delight', 6), (868, 'focus', 6), (888, 'press', 6), (905, 'eyeswide', 6), (925, 'surprise', 6), (950, 'delight', 6), (980, 'grin', 8), (1005, 'eyeswide', 6),
      (1512, 'focus', 6), (1545, 'squint', 8), (1590, 'think', 8), (1640, 'focus', 6), (1680, 'eyeswide', 6), (1712, 'surprise', 6), (1737, 'disbelief', 5),
      (1756, 'laugh', 6), (1785, 'grin', 6), (1812, 'laugh', 6), (1840, 'think', 6), (1872, 'halfsmile', 8), (1905, 'grin', 6), (1916, 'laugh', 6), (1936, 'grin', 6), (1956, 'laugh', 6), (1980, 'proud', 8), (2000, 'grin', 8),
      (1202, 'focus', 6), (1230, 'eyeswide', 6), (1262, 'delight', 6), (1402, 'delight', 5), (1425, 'grin', 6), (1448, 'proud', 6)]
for k, v in list(EXPR.items()): EXPR[k] = {kk: min(1.6, vv * 1.5) for kk, vv in v.items()}
face_beats(MBODY, FB, FEND)
blinks(MBODY, [50, 128, 362, 880, 960, 1530, 1620, 1700, 1830, 1900, 1965])
if JAWB:
    JAWB.rotation_mode = 'QUATERNION'
    for f, d in ((1, 3), (20, 5), (40, 1), (64, 0), (118, 0), (132, 6), (157, 4), (868, 0), (920, 6), (945, 4), (980, 2), (1511, 0), (1720, 0), (1740, 9), (1752, 5),
                 (1764, 10), (1776, 5), (1790, 9), (1804, 4), (1818, 8), (1832, 2), (1900, 3), (1950, 4), (FEND, 3)):
        JAWB.rotation_quaternion = Quaternion((1, 0, 0), math.radians(-d)); JAWB.keyframe_insert('rotation_quaternion', frame=f)

# ---- lab device animation
cs = coil_m.node_tree.nodes['E'].inputs['Strength']
for f, v in ((1, 0.6), (898, 0.6), (912, 6.0), (FEND, 6.0)): cs.default_value = v; cs.keyframe_insert('default_value', frame=f)
COIL.rotation_mode = 'XYZ'
def phi_lab(f):   # coil rotation (rad) about the tube axis (Y)
    if f < 905: return 0.0
    t = (f - 905) / 60.0; return 2 * math.pi * 1.5 * (t - 0.4 * (1 - math.exp(-t / 0.4)))
for f in range(900, FEND + 1, 2):
    COIL.rotation_euler = (0, 0, phi_lab(f)); COIL.keyframe_insert('rotation_euler', frame=f)
# clots: A dissolves fast from "dissolve" (f1681) to "faster" (f1788); B barely shrinks
for nm, ks in (('A', ((1, 1, 1), (1660, 1, 1), (1700, 0.62, 0.92), (1745, 0.22, 0.75), (1790, 0.0, 0.5))),
               ('B', ((1, 1, 1), (1660, 1, 1), (1790, 0.88, 0.98), (FEND, 0.8, 0.97)))):
    o = CLOT[nm]
    for f, ln, rad in ks:
        o.scale = (rad, rad, max(ln, 0.001)); o.keyframe_insert('scale', frame=f)
    if nm == 'A':
        o.keyframe_insert('hide_render', frame=1); o.hide_render = True; o.keyframe_insert('hide_render', frame=1791)
# specks: robots tumble in tube A near the ring once the coil spins; medicine drifts toward the clot (fast in A after f1660)
for it in SPECKS:
    o = it[0]
    for f in list(range(1, FEND + 1, 4)) + [FEND]:
        t = f / 60.0
        if len(it) == 3:
            _, ph, y0 = it
            th = phi_lab(f); adv = 0.0 if f < 905 else min(0.11, 0.006 * th)
            y = y0 + adv; a = ph + 0.3 * math.sin(t * 2 + ph)
            o.location = TA + V((0.015 * math.cos(a), y, 0.015 * math.sin(a))); o.rotation_euler = (0, 0, th + ph)
            o.keyframe_insert('rotation_euler', frame=f)
        else:
            _, a, y0, r, nm = it; c = TA if nm == 'A' else TB
            push = 0.0
            if nm == 'A' and f > 905: push = min(1.0, (f - 905) / 500.0) * (0.06 - y0 * 0.5)
            if nm == 'B': push = 0.004 * math.sin(t + a)
            y = min(y0 + push, 0.018)
            o.location = c + V((r * math.cos(a + 0.2 * t), y, r * math.sin(a + 0.2 * t)))
        o.keyframe_insert('location', frame=f)

cam_d = bpy.data.cameras.new('CAM'); CAMOBJ = bpy.data.objects.new('CAM', cam_d); sc.collection.objects.link(CAMOBJ); sc.camera = CAMOBJ
# ================= ARTERY (S2 + S6)
AO = V((200, 0, 0)); R = art.R; CX = art.CLOT_X
tube = art.build_tube(C_ART, AO)
for x in (0.0, art.L):    # end caps (never seen head-on, they stop the world showing through)
    bpy.ops.mesh.primitive_circle_add(vertices=72, radius=R * 1.1, fill_type='NGON', location=AO + V((x, 0, 0)), rotation=(0, math.pi / 2, 0))
    o = bpy.context.object; o.name = 'Art_Cap'; link_to(o, C_ART); o.data.materials.append(tube.data.materials[0])
clot, fib = art.build_clot(C_ART, AO)
rbc_me = art.rbc_mesh(); RBCP = art.proto(rbc_me, C_ART, 'RBC_Proto')
rob_me = art.robot_mesh()
med_me = bpy.data.meshes.new('MedBlob')
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.22); tmp = bpy.context.object; med_me = tmp.data; med_me.name = 'MedBlob'
for p in med_me.polygons: p.use_smooth = True
med_me.materials.append(mat_basic('Art_Med', '#ff8a00', rough=0.25, coat=0.6, emit=1.6, emit_col='#ff7a00'))
bpy.data.objects.remove(tmp)
MEDP = art.proto(med_me, C_ART, 'Med_Proto')
# driver empties (keyed): FLOW.x = flow distance, FLOW.z = time (s); MED.x = medicine progress, MED.y = stop release, MED.z = time
FLOW = bpy.data.objects.new('FLOW', None); C_ART.objects.link(FLOW)
MED = bpy.data.objects.new('MED', None); C_ART.objects.link(MED)
def flow_speed(f):          # units / s
    if f < 330: return 3.5
    if f < 790: return 3.5 * max(0.0, (790 - f) / 460.0) ** 1.3 + 0.08
    if f < 1290: return 0.08
    if f < 1510: return 0.08 + 1.6 * min(1.0, (f - 1290) / 90.0)
    return 0.3
fx = 0.0; med = 0.0
def med_speed(f):
    if f < 480: return 0.0
    if f < 700: return 15.0
    if f < 780: return 15.0 * (780 - f) / 80.0
    if f < 860: return -1.2          # curl back
    if f < 1290: return 0.0
    if f < 1470: return 5.0
    return 1.0
for f in range(1, FEND + 1):
    fx += flow_speed(f) / 60.0; med += med_speed(f) / 60.0
    if f % 2 == 1 or f == FEND:
        FLOW.location = (fx, 0, f / 60.0); FLOW.keyframe_insert('location', frame=f)
        rel = 0.0 if f < 1300 else min(1.0, (f - 1300) / 160.0)
        MED.location = (med, rel, f / 60.0); MED.keyframe_insert('location', frame=f)
set_interp(FLOW, 'LINEAR'); set_interp(MED, 'LINEAR')
random.seed(7)
rows = []
for k in range(300):
    x = random.uniform(-38, CX - 24); a = random.uniform(0, 6.283); r = R * math.sqrt(random.uniform(0.0, 0.62))
    rows.append(dict(co=(x, r * math.cos(a), r * math.sin(a)), spd=random.uniform(0.85, 1.15), ph=random.uniform(0, 6.28),
                     rot=(random.uniform(0, 6.28), random.uniform(0, 6.28), random.uniform(0, 6.28)), scl=random.uniform(0.9, 1.1),
                     gap=random.uniform(0.3, 1.3)))
RBCS = art.make_pts('RBC_Flow', C_ART, AO, rows)
art.gn_flow('GN_RBC', RBCS, RBCP, FLOW, -40, CX, stop_x=CX - 0.2, cam=CAMOBJ)
rows = []
for k in range(110):
    x = random.uniform(-6, 26) - 26; a = random.uniform(0, 6.283); r = R * math.sqrt(random.uniform(0.0, 0.5))
    rows.append(dict(co=(x, r * math.cos(a), r * math.sin(a)), spd=random.uniform(0.9, 1.1), ph=random.uniform(0, 6.28),
                     rot=(0, 0, 0), scl=random.uniform(0.6, 1.25), gap=random.uniform(3.2, 7.5)))
MEDS = art.make_pts('Med_Flow', C_ART, AO, rows)
art.gn_flow('GN_MED', MEDS, MEDP, MED, -40, CX, stop_x=CX - 0.05, cam=CAMOBJ)
# clot erosion + amber glow where the medicine arrives (S6 end)
sk = clot.data.shape_keys.key_blocks['eroded']
for f, v in ((1, 0), (1430, 0), (1510, 0.9)): sk.value = v; sk.keyframe_insert('value', frame=f)
ce = clot.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for f, v in ((1, 0), (1420, 0), (1480, 1.2), (1510, 1.6)): ce.default_value = v; ce.keyframe_insert('default_value', frame=f)

# field rings (S6): dashed, rotate about the artery axis; phi drives the robots' tumble
RINGS = []
def phi(f):
    if f < 1030: return 0.0
    t = (f - 1030) / 60.0; w = 2 * math.pi * 1.1
    return w * (t - 0.5 * (1 - math.exp(-t / 0.5)))
# rotating magnetic-field cue = cyan dash bands painted on the artery wall (x 34-60), rotating about the axis with phi
wm = tube.data.materials[0]; N = wm.node_tree.nodes; Lk = wm.node_tree.links; P = N['Principled BSDF']
tc = [n for n in N if n.type == 'TEX_COORD'][0]
sx = N.new('ShaderNodeSeparateXYZ'); Lk.new(tc.outputs['Object'], sx.inputs[0])
at = N.new('ShaderNodeMath'); at.operation = 'ARCTAN2'; Lk.new(sx.outputs[2], at.inputs[0]); Lk.new(sx.outputs[1], at.inputs[1])
PHV = N.new('ShaderNodeValue'); PHV.name = 'PHI'; ONV = N.new('ShaderNodeValue'); ONV.name = 'FIELD_ON'
sb = N.new('ShaderNodeMath'); sb.operation = 'SUBTRACT'; Lk.new(at.outputs[0], sb.inputs[0]); Lk.new(PHV.outputs[0], sb.inputs[1])
m12 = N.new('ShaderNodeMath'); m12.operation = 'MULTIPLY'; Lk.new(sb.outputs[0], m12.inputs[0]); m12.inputs[1].default_value = 16.0
sa = N.new('ShaderNodeMath'); sa.operation = 'SINE'; Lk.new(m12.outputs[0], sa.inputs[0])
g1 = N.new('ShaderNodeMath'); g1.operation = 'GREATER_THAN'; Lk.new(sa.outputs[0], g1.inputs[0]); g1.inputs[1].default_value = 0.55
bx = N.new('ShaderNodeMath'); bx.operation = 'MULTIPLY'; Lk.new(sx.outputs[0], bx.inputs[0]); bx.inputs[1].default_value = 0.75
sbx = N.new('ShaderNodeMath'); sbx.operation = 'SINE'; Lk.new(bx.outputs[0], sbx.inputs[0])
g2 = N.new('ShaderNodeMath'); g2.operation = 'GREATER_THAN'; Lk.new(sbx.outputs[0], g2.inputs[0]); g2.inputs[1].default_value = 0.93
lo = N.new('ShaderNodeMath'); lo.operation = 'GREATER_THAN'; Lk.new(sx.outputs[0], lo.inputs[0]); lo.inputs[1].default_value = 33.0
hi = N.new('ShaderNodeMath'); hi.operation = 'LESS_THAN'; Lk.new(sx.outputs[0], hi.inputs[0]); hi.inputs[1].default_value = 58.5
mm = g1
for nn in (g2, lo, hi, ONV):
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; Lk.new(mm.outputs[0], mu.inputs[0]); Lk.new(nn.outputs[0], mu.inputs[1]); mm = mu
P.inputs['Emission Color'].default_value = (*srgb('#00c8f0'), 1)
em = N.new('ShaderNodeMath'); em.operation = 'MULTIPLY'; Lk.new(mm.outputs[0], em.inputs[0]); em.inputs[1].default_value = 0.35; Lk.new(em.outputs[0], P.inputs['Emission Strength'])
bl = [l for l in Lk if l.to_node == P and l.to_socket.name == 'Base Color'][0]; src = bl.from_socket
cm = N.new('ShaderNodeMix'); cm.data_type = 'RGBA'; cm.clamp_factor = True; Lk.new(src, cm.inputs[6]); cm.inputs[7].default_value = (*srgb('#00b6dc'), 1)
Lk.new(mm.outputs[0], cm.inputs['Factor']); Lk.new(cm.outputs[2], P.inputs['Base Color'])
for f, v in ((1, 0.0), (1030, 0.0), (1060, 1.1), (1510, 1.1), (1511, 0.0)):
    ONV.outputs[0].default_value = v; ONV.outputs[0].keyframe_insert('default_value', frame=f)
for f in list(range(1019, 1512, 2)) + [1, 1018]:
    PHV.outputs[0].default_value = phi(f) if f >= 1019 else 0.0; PHV.outputs[0].keyframe_insert('default_value', frame=f)
for rg in RINGS:
    rg.rotation_mode = 'XYZ'
    for f in range(1019, 1512, 2):
        rg.rotation_euler = (phi(f), 0, 0); rg.keyframe_insert('rotation_euler', frame=f)
    show_ranges(rg, [(1019, 1510)], FEND)

# needle (S2 "injected", f248): enters through the top wall, releases the robots, retracts
needle_m = mat_basic('Needle', '#dfe6ec', rough=0.15, metal=1.0)
NX = 12.0
nd = cyl('Needle', 0.09, 6.0, (0, 0, 0), mat=needle_m, verts=24, C=C_ART)
bev = nd.modifiers.new('b', 'BEVEL'); bev.width = 0.02
# bevelled tip: cut the bottom with a slanted plane via a simple shear of the lowest ring
for v in nd.data.vertices:
    if v.co.z < -2.9: v.co.z -= 0.35 * (v.co.x / 0.09)
nd.rotation_euler = (0, math.radians(-18), 0)
for f, d in ((1, 0.0), (140, 0.0), (165, 1.35), (262, 1.35), (300, 0.0)):
    nd.location = AO + V((NX, 0, R + 3.0 - d)) + V((0.0, 0, 0)); nd.keyframe_insert('location', frame=f)
show_ranges(nd, [(140, 300)], FEND)

# robots: 6, injected at f244-262 (out of the needle tip), carried by the flow, settle on the lower wall, idle,
# then flip end-over-end along the wall from "flip" (driven by the field phase), arriving at the clot face by "blockage" (f1463)
ROBOTS = []
ANG = [-90, -66, -114, -42, -138, -90]
X_SETTLE = [43.0, 42.0, 41.2, 40.0, 39.4, 37.6]
HL, HT = 0.6, 0.2        # half length / half thickness of the scaled robot (length 1.2)
PH0 = phi(1095)
def robot_state(i, f):
    """returns (local pos, rot matrix 3x3, scale)"""
    a = math.radians(ANG[i]); n = V((0, math.cos(a), math.sin(a))); t = V((0, -math.sin(a), math.cos(a)))
    tip = V((NX + 0.93 + 0.05 * i, 0.06 * (i - 2.5), R - 1.35))
    if i == 0 and 166 <= f < 262:      # hero robot: slides out of the needle first, floats beside a red cell (size comparison)
        start = tip + V((0.0, -0.25, -0.9))
        if f < 186:
            u = (f - 166) / 20.0; p = tip + V((0.05 * u, -0.1 * u, -0.55 * u)); s = min(1.0, 0.3 + 0.7 * u)
        else:
            u = (f - 186) / 76.0; w = u * u * (3 - 2 * u); p = (tip + V((0.05, -0.1, -0.55))).lerp(start, w); s = 1.0
        Mh = Matrix.Rotation(-0.80 + 0.10 * math.sin(f / 18.0), 3, 'Z') @ Matrix.Rotation(0.30, 3, 'X')   # long axis across the frame
        if f >= 226:
            M262 = Matrix.Rotation(262 / 9.0, 3, 'Y') @ Matrix.Rotation(262 / 9.0 * 0.6, 3, 'Z')
            k = (f - 226) / 36.0; Mh = Mh.to_quaternion().slerp(M262.to_quaternion(), k * k * (3 - 2 * k)).to_matrix()
        return p, Mh, s
    if f < 244:
        return None
    if f < 262:
        u = (f - 244) / 18.0; p = tip + V((0.25 * u * i, 0.1 * (i - 2.5) * u, -0.9 * u)); s = min(1.0, 0.2 + u)
        th = 1.5 + u * 2; M = Matrix.Rotation(th, 3, 'Y') @ Matrix.Rotation(0.3 * i, 3, 'Z'); return p, M, s
    wall = n * (R - HT - 0.04)
    if f < 640:
        u = (f - 262) / (640 - 262); w = u * u * (3 - 2 * u)
        start = tip + V((0.25 * i, 0.1 * (i - 2.5), -0.9))
        p = start.lerp(V((X_SETTLE[i], 0, 0)) + wall, w)
        p.x = start.x + (X_SETTLE[i] - start.x) * (1 - (1 - u) ** 2.2)
        spin = (1 - w) * (f / 9.0 + i); M = Matrix.Rotation(spin, 3, 'Y') @ Matrix.Rotation(spin * 0.6, 3, 'Z')
        Mw = Matrix((V((1, 0, 0)), t, -n)).transposed()
        Ml = M.to_quaternion().slerp(Mw.to_quaternion(), w).to_matrix()
        return p, Ml, 1.0
    th = max(0.0, phi(f) - PH0) + 0.35 * i * (1 if phi(f) > PH0 else 0)
    th0 = 0.35 * i if phi(f) > PH0 else 0.0
    adv = (th - th0) * (2 * HL / math.pi) * 0.95
    d = HL * abs(math.sin(th)) + HT * abs(math.cos(th))
    bob = 0.02 * math.sin(f / 13.0 + i)
    p = V((X_SETTLE[i] + adv, 0, 0)) + n * (R - d - 0.04 + bob)
    axis = V((1, 0, 0)) * math.cos(th) - n * math.sin(th)
    b = axis.cross(t)
    M = Matrix((axis, t, -b)).transposed() if False else Matrix((axis, t, axis.cross(t))).transposed()
    return p, M, 1.0
for i in range(6):
    o = bpy.data.objects.new('Robot%d' % i, rob_me); C_ART.objects.link(o); o.rotation_mode = 'QUATERNION'
    o.scale = (1.2, 1.2, 1.2)
    for f in list(range(160, 1512)) :
        st = robot_state(i, f)
        if st is None: continue
        p, M, s = st
        if f % 2 and f not in (167, 241, 244, 262, 640): continue
        o.location = AO + p; o.rotation_quaternion = M.to_quaternion(); o.scale = (1.2 * s,) * 3
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f); o.keyframe_insert('scale', frame=f)
    set_interp(o, 'LINEAR')
    show_ranges(o, [(166 if i == 0 else 244, 1510)], FEND)
    ROBOTS.append(o)
# hero robot outline: its own silhouette glows neon cyan (rim), original colours kept, only while the VO names the size (client highlight style)
hero = ROBOTS[0]
hm_ = bpy.data.materials['Robot_Body'].copy(); hm_.name = 'Robot_BodyHero'
hm_.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*srgb('#2fb7b2'), 1)
N = hm_.node_tree.nodes; Lk = hm_.node_tree.links; P = N['Principled BSDF']
lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
cr_ = N.new('ShaderNodeMapRange'); cr_.inputs['From Min'].default_value = 0.45; cr_.inputs['From Max'].default_value = 0.75; cr_.clamp = True
Lk.new(lw.outputs['Facing'], cr_.inputs['Value'])
HGL = N.new('ShaderNodeValue'); HGL.name = 'HERO_GLOW'
mu_ = N.new('ShaderNodeMath'); mu_.operation = 'MULTIPLY'; Lk.new(cr_.outputs['Result'], mu_.inputs[0]); Lk.new(HGL.outputs[0], mu_.inputs[1])
P.inputs['Emission Color'].default_value = (*srgb('#19f0ff'), 1); Lk.new(mu_.outputs[0], P.inputs['Emission Strength'])
for f, v in ((1, 0.0), (168, 0.0), (186, 16.0), (214, 16.0), (232, 0.0)):
    HGL.outputs[0].default_value = v; HGL.outputs[0].keyframe_insert('default_value', frame=f)
hero.material_slots[0].link = 'OBJECT'; hero.material_slots[0].material = hm_
hero.material_slots[1].link = 'OBJECT'; hero.material_slots[1].material = bpy.data.materials['Robot_Band']
# the red cell it is compared with: drifts beside it, disc face toward the camera, then on downstream
hrbc = bpy.data.objects.new('HeroRBC', rbc_me); C_ART.objects.link(hrbc); hrbc.rotation_mode = 'XYZ'
for f in range(156, 338, 2):
    st = robot_state(0, max(f, 166)); p = st[0] if st else V((NX + 0.93, -0.15, R - 1.35))
    drift = 0.0 if f < 262 else (f - 262) / 60.0 * 2.2
    hrbc.location = AO + p + V((0.15 + drift, 0.05, -1.02)) if f >= 166 else AO + V((NX + 1.1, -0.1, R - 2.4))
    hrbc.rotation_euler = (math.radians(75 + 8 * math.sin(f / 20.0)), math.radians(10 * math.sin(f / 27.0)), 0)
    hrbc.scale = (1.0, 1.0, 1.0)
    hrbc.keyframe_insert('location', frame=f); hrbc.keyframe_insert('rotation_euler', frame=f)
show_ranges(hrbc, [(150, 336)], FEND)
# quaternion continuity
for o in ROBOTS:
    prev = None
    for fc in iter_fcurves(o.animation_data.action): pass

# gap marker (S2 end): 5 pulsing dots on the lower wall between the stalled medicine and the clot
dot_m = emit_mat('GapDot', '#ffffff', 6.0)
for k in range(5):
    x = CX - 5.4 + k * 1.15
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.11, location=AO + V((x, 0, R - 0.5)))
    o = bpy.context.object; o.name = 'GapDot%d' % k; link_to(o, C_ART); o.data.materials.append(dot_m)
    for f in range(640, 868, 6):
        s = 0.0 if f < 640 + k * 8 else 0.75 + 0.35 * math.sin((f - k * 8) / 5.0)
        o.scale = (s, s, s); o.keyframe_insert('scale', frame=f)
    show_ranges(o, [(640, 866)], FEND)

# artery lights: soft warm keys along the top, cyan fill from below (fake glow, no volumes)
for x in range(4, int(art.L), 8):
    area('A_Key%d' % x, 260, 3.0, AO + V((x, 0, R * 0.8)), AO + V((x + 1, 0, -R)), '#fff4ea', C_ART)
    area('A_Fill%d' % x, 120, 3.0, AO + V((x + 4, 0, -R * 0.8)), AO + V((x + 4, 0, R)), '#7fe9ff', C_ART)
area('A_ClotKey', 420, 3.0, AO + V((56, 1.0, R * 0.8)), AO + V((60, 0, 0)), '#fff4ea', C_ART)
for x in (40, 46, 52, 57):
    pl = bpy.data.lights.new('A_Robo%d' % x, 'POINT'); pl.energy = 60; pl.color = srgb('#5ff3ff'); pl.shadow_soft_size = 0.5
    o = bpy.data.objects.new('A_Robo%d' % x, pl); C_ART.objects.link(o); o.location = AO + V((x, 0, -R + 1.0))

# ================= CAMERA
CAM = CAMOBJ
def rpos(i, f):
    st = robot_state(i, f); return AO + st[0]
K = {s: [] for s in SH}; K[2] = []
def ck(s, f, loc, tgt, lens=35.0): K[s].append((f, V(loc), V(tgt), lens))
# S1 lab hook: front-right of MAIN at the eyepieces, fast push, slight arc
ck(1, 1, (1.40, -1.00, 1.52), (0.48, 0.10, 1.28), 24); ck(1, 80, (1.12, -0.74, 1.46), (0.46, 0.12, 1.30), 24)
ck(1, 157, (0.96, -0.50, 1.42), (0.45, 0.08, 1.30), 26)
a = AO
# S2 artery: cells streaming past -> needle -> robots carried -> fly to the clot -> medicine stalls -> gap
# A1: the hero robot (neon outline) beside a red cell, then the needle pours the rest in
_hp = lambda f: AO + robot_state(0, f)[0]
ck(2, 158, a + V((11.45, -1.75, 1.95)), _hp(172) + V((0.05, 0.0, -0.40)), 32)
ck(2, 200, a + V((11.75, -1.85, 1.60)), _hp(200) + V((0.05, 0.0, -0.48)), 34)
ck(2, 228, a + V((11.40, -1.95, 1.50)), _hp(228) + V((0.1, 0.0, -0.40)), 32)
ck(2, 252, a + V((9.2, -2.1, 1.5)), a + V((13.0, 0.0, 2.0)), 26)
ck(2, 300, a + V((10.0, -1.8, 0.4)), a + V((16.0, 0.0, 0.6)), 26)
ck(2, 345, a + V((14.0, 1.4, -0.6)), a + V((22.0, 0.0, -0.4)), 26)
ck(2, 395, a + V((26.0, 0.6, 2.2)), a + V((40.0, 0.0, 0.8)), 24)
ck(2, 440, a + V((40.0, -0.6, 2.3)), a + V((58.0, 0.0, -0.2)), 24)
ck(2, 492, a + V((48.5, 1.6, 0.9)), a + V((59.5, 0.0, -0.3)), 26)
ck(2, 560, a + V((44.0, -2.0, -1.0)), a + V((52.0, 0.4, -0.3)), 26)
ck(2, 625, a + V((47.0, 2.2, 1.2)), a + V((55.0, 0.0, -0.2)), 26)
ck(2, 700, a + V((50.0, -2.2, 1.6)), a + V((57.0, 0.0, -1.2)), 24)
ck(2, 780, a + V((49.0, 2.0, 2.4)), a + V((57.5, 0.0, -1.8)), 24)
ck(2, 866, a + V((47.5, -0.6, 2.6)), a + V((57.0, 0.0, -1.4)), 24)
# M1 lab cutaway: MAIN pulls back from the eyepiece, worried (50-55 mm, face)
def eyes_at(f):
    sc.frame_set(f); return eyes()
ck('M1', 337, (1.12, -0.66, 1.50), tuple(eyes_at(337) + V((0, 0, -0.05))), 50); ck('M1', 386, (1.02, -0.50, 1.46), tuple(eyes_at(386) + V((0, 0, -0.05))), 55)
# P1 / P2 clinic cutaways: OLDER clutching his chest (face + hand), slow push / arc
def opt(f):
    sc.frame_set(f); bpy.context.view_layer.update()
    h = ORIG.matrix_world @ ORIG.pose.bones['mixamorig:Head'].head; c = chest_point(); return (h + c) / 2 + V((0, 0.02, 0))
ck('P1', 387, CO + V((CCX - 0.95, 0.42, 1.78)), opt(387), 46); ck('P1', 493, CO + V((CCX - 0.82, 0.72, 1.70)), opt(493), 50)
ck('P2', 701, CO + V((CCX - 0.80, -0.02, 1.82)), opt(701), 46); ck('P2', 776, CO + V((CCX - 0.72, 0.12, 1.76)), opt(776), 50)
# S5 clinic: MAIN at the console behind the patient; the ring slides up the couch and spins; push to the ring at the chest
ck(5, 867, CO + V((1.95, -0.95, 2.25)), CO + V((CMX + 0.62, -0.05, 1.05)), 22)
ck(5, 940, CO + V((1.95, -0.55, 2.22)), CO + V((CMX + 0.66, 0.10, 1.03)), 22)
ck(5, 1018, CO + V((1.92, -0.10, 2.15)), CO + V((CMX + 0.72, 0.32, 1.05)), 23)
ck(5, 1080, CO + V((1.88, 0.12, 2.08)), CO + V((CMX + 0.55, 0.12, 1.15)), 24)   # v203: on to MAIN at the console ('doctors could make')
# v203 cutaways: CA (f1200-1290) the ring's coil spins around the patient's chest, MAIN at the console behind; CB (f1401-1460) MAIN close-up
ck('CA', 1200, CO + V((1.86, 0.25, 2.12)), CO + V((CMX + 0.70, 0.22, 1.06)), 24); ck('CA', 1290, CO + V((1.84, 0.45, 2.06)), CO + V((CMX + 0.74, 0.28, 1.04)), 25)
ck('CB', 1401, CO + V((CMX + 0.95, -0.35, 1.52)), tuple(V(eyes_at(1430)) + V((0, 0, -0.10))), 40); ck('CB', 1460, CO + V((CMX + 0.88, -0.20, 1.50)), tuple(V(eyes_at(1445)) + V((0, 0, -0.10))), 44)
# S6 artery: low on the wall beside the robots -> macro on one flipping robot -> rise to the swirl -> push to the clot face
ck(6, 1019, a + V((35.5, 0.0, -0.6)), a + V((42.0, 0.0, -3.2)), 24)
ck(6, 1080, a + V((37.0, 0.8, -0.8)), a + V((43.0, 0.0, -3.4)), 24)
for f in (1140, 1180, 1225):
    p = rpos(0, f); ck(6, f, p + V((-2.4, -0.3 + (f - 1140) * 0.008, 1.9)), p + V((0.3, 0, 0.1)), 28)
p = rpos(0, 1270); ck(6, 1270, p + V((-3.0, 0.4, 2.4)), p + V((1.5, 0, 0.6)), 26)
ck(6, 1330, a + V((48.0, -2.0, 1.2)), a + V((55.0, 0.0, -1.0)), 24)
ck(6, 1400, a + V((51.0, 1.8, 0.8)), a + V((58.0, 0.0, -0.8)), 24)
ck(6, 1460, a + V((50.5, -0.4, 1.9)), a + V((59.8, 0.0, -0.6)), 26)
ck(6, 1510, a + V((50.0, 0.3, 2.0)), a + V((59.8, 0.0, -0.4)), 26)
# S7 lab: close on the clots -> pull back to MAIN -> punch-in on 6x -> pan to the slow tube -> slow orbit to MAIN's face (moving end)
CA = CLOT['A'].location; CBp = CLOT['B'].location
ck(7, 1511, (1.26, DY - 0.50, 1.46), (0.60, DY + 0.02, 1.20), 30)   # MAIN's head in frame from the first frame
ck(7, 1600, (1.42, DY - 0.72, 1.44), (0.58, DY + 0.0, 1.20), 26)
ck(7, 1700, (1.30, DY - 0.40, 1.34), (0.66, DY + 0.02, 1.16), 28)
ck(7, 1745, (1.34, DY - 0.44, 1.44), (0.60, DY + 0.04, 1.25), 26)
ck(7, 1800, (1.42, DY - 0.62, 1.46), (0.54, DY + 0.02, 1.26), 26)
ck(7, 1850, (1.34, DY - 0.50, 1.43), (0.60, DY - 0.02, 1.24), 26)
ck(7, 1920, (1.38, DY - 0.20, 1.46), (0.50, DY + 0.02, 1.26), 26)
ck(7, FEND, (1.36, DY + 0.24, 1.48), (0.44, DY + 0.0, 1.28), 26)
def key_camera():
    CAM.rotation_mode = 'XYZ'; cd = CAM.data; cd.sensor_fit = 'AUTO'; cd.sensor_width = 36; cd.clip_start = 0.02; cd.clip_end = 300
    for s, (a_, b_) in SH.items():
        ks = sorted(K[KS.get(s, s)], key=lambda k: k[0]); fs = [k[0] for k in ks]
        if fs[0] > a_: ks.insert(0, (a_,) + ks[0][1:]); fs.insert(0, a_)
        if fs[-1] < b_: ks.append((b_,) + ks[-1][1:]); fs.append(b_)
        fl = [pchip(fs, [k[1][i] for k in ks]) for i in range(3)]
        ft = [pchip(fs, [k[2][i] for k in ks]) for i in range(3)]
        fn = pchip(fs, [k[3] for k in ks])
        for f in range(a_, b_ + 1):
            loc = V([g(f) for g in fl]); tgt = V([g(f) for g in ft])
            CAM.location = loc; CAM.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
            cd.lens = fn(f); cd.dof.focus_distance = (tgt - loc).length
            cd.dof.keyframe_insert('focus_distance', frame=f)
            CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
    cuts = {b_ for (a_, b_) in SH.values()}
    for idb in (CAM, cd):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT' if int(round(k.co.x)) in cuts else 'LINEAR'
    for fc in iter_fcurves(CAM.animation_data.action):
        if fc.data_path == 'rotation_euler':
            prev = None
            for k in fc.keyframe_points:
                if prev is not None:
                    while k.co.y - prev > math.pi: k.co.y -= 2 * math.pi
                    while k.co.y - prev < -math.pi: k.co.y += 2 * math.pi
                prev = k.co.y
    cd.dof.use_dof = True; cd.dof.aperture_fstop = 11.0
key_camera()
# exposure per shot: lab + clinic -0.45 (the whites were blown, audit item 9), artery unchanged
vs = sc.view_settings
for s_, (a_, b_) in SH.items():
    vs.exposure = 0.0 if s_ in ART_SHOTS else -0.45; vs.keyframe_insert('exposure', frame=a_)
for fc in iter_fcurves(sc.animation_data.action):
    if fc.data_path.endswith('exposure'):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
# MAIN's hair: near-black (audit item 8)
hm = bpy.data.materials.get('Main_Hair')
if hm:
    N = hm.node_tree.nodes; P = N['Principled BSDF']
    for n in N:
        if n.type == 'MIX' and n.data_type == 'RGBA': n.inputs[7].default_value = (*srgb('#1a1410'), 1)
    P.inputs['Roughness'].default_value = 0.5; P.inputs['Specular IOR Level'].default_value = 0.22
    P.inputs['Sheen Weight'].default_value = 0.0; P.inputs['Coat Weight'].default_value = 0.0

# ================= render + sound
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100; r.engine = 'CYCLES'
cy = sc.cycles; cy.samples = 64; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.04; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.transparent_max_bounces = 16; cy.caustics_reflective = False; cy.caustics_refractive = False
r.use_persistent_data = True; r.use_simplify = True; r.simplify_subdivision_render = 2; cy.texture_limit_render = '2048'
r.filepath = '//render/WTF-009_v203_'; r.image_settings.file_format = 'PNG'
if not sc.sequence_editor: sc.sequence_editor_create()
snd = sc.sequence_editor.strips.new_sound('VO', os.path.join(HERE, '..', 'WTF-009_v203_VO.mp3'), 1, 1)
sc.frame_set(1)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('BUILT', OUT)
