# v203_fixes.py: WTF-022 v203 = the packed v202 file + the director's full audit (Dec 28) + MASTER_CHECKLIST (Dec 28).
#   blender -b --factory-startup ../WTF-022_v202/WTF-022_v202_60fps.blend --python v203_fixes.py -- CREDIT_PNG OUT.blend
# (build.py rebuilds v202 from scratch; this script then applies every v203 change, so the film stays reproducible.)
#  1 logo plate on the chamber stand removed          5 rotating field = glowing field lines sweeping round the ball
#  2 every highlight ring / circle removed; highlight = the subject's own outline glowing neon (0.3 s fades, on the VO word)
#  3 floating HUD panels -> one real ceiling-hung lab display (bezel + screen); 343 m/s = a solid 3D number object
#  4 blank glass frame at 9.75 s removed (S4 dive stops with the porthole rim framed)
#  6 MAIN acts at 21.75-24.0 s (hand to chin, points at the display, open-arms "wow" to camera)
#  7 one-line credit (0.008 x H, white 55 %, soft shadow, 60 px from the bottom) over the last 2 s, via the compositor
import bpy, sys, os, math
from mathutils import Vector as V, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hlib import srgb, mat_basic, iter_fcurves, pchip, show_ranges, set_interp
import char as CH
CREDIT_PNG, OUT = sys.argv[-2], sys.argv[-1]
sc = bpy.context.scene; OB = bpy.data.objects; FEND = sc.frame_end
CC = V((1.20, 0.12, 0)); M = V((60, 0, 0)); MH = V((200, 0, 0)); MG = CC + V((-0.62, -0.25, 1.38)); SPH_R = 0.10
FADE = 18   # 0.3 s

def emit(name, hexc, s=6.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N_ = m.node_tree.nodes; L_ = m.node_tree.links
    for n in list(N_):
        if n.type == 'BSDF_PRINCIPLED': N_.remove(n)
    sv = N_.new('ShaderNodeValue'); sv.name = 'S'; sv.outputs[0].default_value = s
    e = N_.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*srgb(hexc), 1); L_.new(sv.outputs[0], e.inputs['Strength'])
    mr_ = N_.new('ShaderNodeMapRange'); mr_.inputs['From Max'].default_value = 1.5; mr_.inputs['To Max'].default_value = alpha; mr_.clamp = True
    L_.new(sv.outputs[0], mr_.inputs['Value'])
    tr_ = N_.new('ShaderNodeBsdfTransparent'); ms_ = N_.new('ShaderNodeMixShader')
    L_.new(mr_.outputs['Result'], ms_.inputs[0]); L_.new(tr_.outputs[0], ms_.inputs[1]); L_.new(e.outputs[0], ms_.inputs[2])
    L_.new(ms_.outputs[0], N_['Material Output'].inputs[0]); return m
def ekey(m, f, v):
    e = m.node_tree.nodes['S']; e.outputs[0].default_value = v; e.outputs[0].keyframe_insert('default_value', frame=f)
def coll_of(name): return OB[name].users_collection[0]
def box(name, c_, size, loc, rz=0.0, mat=None, bev=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name
    for u in list(o.users_collection): u.objects.unlink(o)
    c_.objects.link(o); o.scale = size; o.rotation_euler = (0, 0, rz)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bev: md = o.modifiers.new('Bev', 'BEVEL'); md.width = bev; md.segments = 3
    if mat: o.data.materials.append(mat)
    return o
def cyl(name, c_, r, d, loc, mat=None, verts=24):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, vertices=verts); o = bpy.context.active_object; o.name = name
    for u in list(o.users_collection): u.objects.unlink(o)
    c_.objects.link(o)
    if mat: o.data.materials.append(mat)
    return o

# ---------------------------------------------------------------- 1 + 2 + 3: remove logo, rings, circles, floating panels
gone = [n for n in OB.keys() if n.startswith('HL_')]
gone += ['MagnifierRing', 'MagnifierDisc', 'MagnifierSphere', 'LogoPlate', 'LogoFrame', 'SweepRing', 'SweepTrack']
gone += [f'FieldRing_{k}' for k in range(3)] + [f'FieldPiv_{k}' for k in range(3)] + [f'Streak_{k}' for k in range(3)]
gone += [f'SoundWave_{k}' for k in range(6)]
for p in ('TempPanel', 'RPMPanel', 'PerSecPanel'): gone += [p] + [f'{p}_Edge{k}' for k in range(4)]
for n in gone:
    if n in OB: bpy.data.objects.remove(OB[n], do_unlink=True)
    else: print('WARN missing', n)
print('REMOVED', len(gone))

# ---------------------------------------------------------------- 2: highlight = the subject's own outline glows neon
def add_rim(mat, ranges, col='#52F7FF', peak=10.0, power=2.2):
    nt = mat.node_tree; N_ = nt.nodes; L_ = nt.links
    outs = [n for n in N_ if n.type == 'OUTPUT_MATERIAL']; out = ([n for n in outs if n.is_active_output] or outs)[0]
    src = out.inputs['Surface'].links[0].from_socket
    lw = N_.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.3
    pw = N_.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = power; L_.new(lw.outputs['Facing'], pw.inputs[0])
    v = N_.new('ShaderNodeValue'); v.name = 'RimS'
    mu = N_.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L_.new(pw.outputs[0], mu.inputs[0]); L_.new(v.outputs[0], mu.inputs[1])
    e = N_.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*srgb(col), 1); L_.new(mu.outputs[0], e.inputs['Strength'])
    ad = N_.new('ShaderNodeAddShader'); L_.new(src, ad.inputs[0]); L_.new(e.outputs[0], ad.inputs[1]); L_.new(ad.outputs[0], out.inputs['Surface'])
    def k(f, val): v.outputs[0].default_value = val; v.outputs[0].keyframe_insert('default_value', frame=f)
    k(1, 0.0)
    for a, b in ranges: k(a, 0.0); k(a + FADE, peak); k(b - FADE, peak); k(b, 0.0)
M_ = bpy.data.materials
add_rim(M_['GoldGlint'], [(62, 124)], peak=14)                          # "a magnetic ball" (the bead on the tray)
add_rim(M_['MagBall'], [(150, 236), (862, 922), (1832, 1902)])            # "as a human hair" / "spin" / "its outer surface"
add_rim(OB['HairStrand'].data.materials[0], [(150, 236)])                # the hair, same width
add_rim(M_['ChamberSteelFrost'], [(282, 352)], peak=12)                   # "vacuum chamber"
add_rim(M_['Superconductor'], [(668, 742)], peak=8)                       # "superconductor"
add_rim(M_['industrial_microscope'], [(1712, 1782)], peak=6)              # "microscope"

# ---------------------------------------------------------------- 3: one real lab display (ceiling-hung, bezel + screen)
C_HOL = coll_of('PerSec'); C_MAC = coll_of('MagSphere')
RZ = math.radians(25); AX = V((math.cos(RZ), math.sin(RZ), 0)); BACK = V((-math.sin(RZ), math.cos(RZ), 0))
DS = CC + V((0, -0.30, 2.09))
m_bez = mat_basic('DisplayBezel', '#1C2328', 0.35, 0.3)
m_scr = mat_basic('DisplayScreen', '#06151F', 0.12, 0.0, emit=0.7, emit_col='#0B3A55')
m_rod = M_['Steel']
box('DisplayBody', C_HOL, (1.54, 0.07, 0.60), DS + BACK * 0.062, RZ, m_bez, 0.012)
box('DisplayScreen', C_HOL, (1.44, 0.006, 0.50), DS + BACK * 0.024, RZ, m_scr)
for k, s in enumerate((-1, 1)):
    top = DS + BACK * 0.062 + AX * (0.55 * s) + V((0, 0, 0.30)); h = 4.15 - top.z
    cyl(f'DisplayRod_{k}', C_HOL, 0.011, h, top + V((0, 0, h / 2)), m_rod)
    box(f'DisplayMount_{k}', C_HOL, (0.10, 0.10, 0.02), V((top.x, top.y, 4.14)), RZ, m_rod)
    box(f'DisplayClamp_{k}', C_HOL, (0.06, 0.08, 0.04), top + V((0, 0, 0.0)), RZ, m_bez)
# 343 m/s: a solid 3D number object (chunky, lit, white with a soft glow) instead of a flat floating label
mach = OB['Mach']; mc = mach.data; mc.extrude = 0.028; mc.bevel_depth = 0.004; mc.bevel_resolution = 2
mm = mat_basic('MachSolid', '#F4FBFF', 0.3, 0.0, emit=0.5, emit_col='#DDF6FF'); mc.materials.clear(); mc.materials.append(mm)

# ---------------------------------------------------------------- 5: magnetic field lines sweeping round the ball
fl_m = emit('FieldLine', '#1FC8FF', 0.0)
for f, v in ((1, 0), (760, 0), (800, 4), (1822, 3.5), (1825, 0), (FEND, 0)): ekey(fl_m, f, v)
piv = bpy.data.objects.new('FieldLinesPiv', None); C_MAC.objects.link(piv); piv.location = M + V((0, 0, 0.47)); piv.rotation_mode = 'XYZ'
NL = 0
for L in (0.19, 0.27):
    th0 = math.asin(math.sqrt((SPH_R + 0.012) / L))
    for psi_d in (-26, -8, 10, 28, 152, 170, 188, 206):
        psi = math.radians(psi_d); cu = bpy.data.curves.new(f'FieldLine_{NL}', 'CURVE'); cu.dimensions = '3D'
        cu.bevel_depth = 0.0032; cu.bevel_resolution = 2; cu.use_fill_caps = True
        sp = cu.splines.new('POLY'); n = 48; sp.points.add(n)
        for i in range(n + 1):
            th = th0 + (math.pi - 2 * th0) * i / n; r = L * math.sin(th) ** 2
            x = r * math.cos(th); rho = r * math.sin(th)
            sp.points[i].co = (x, rho * math.cos(psi), rho * math.sin(psi), 1)
        cu.materials.append(fl_m)
        for f, v in ((1, 0.0), (770 + NL % 8 * 3, 0.0), (812 + NL % 8 * 3, 1.0)):
            cu.bevel_factor_end = v; cu.keyframe_insert('bevel_factor_end', frame=f)
        o = bpy.data.objects.new(f'FieldLine_{NL}', cu); C_MAC.objects.link(o); o.parent = piv; NL += 1
for f in (1, FEND):
    piv.rotation_euler = (0, 0, max(0, f - 760) * 0.035); piv.keyframe_insert('rotation_euler', frame=f)
set_interp(piv, 'LINEAR'); show_ranges(piv, [(760, 1824)])
for c in piv.children: show_ranges(c, [(760, 1824)])
print('FIELD LINES', NL)

# ---------------------------------------------------------------- 6: MAIN acts at 21.75-24.0 s (f1305-1440)
rig = OB['Main_Rig']; P = next(b.name for b in rig.pose.bones if b.name.endswith('Hips'))[:-4]
def key_ik(side, f, loc, pole=None):
    S = 'Right' if side == 'R' else 'Left'
    tgt = OB['IK_' + side]; po = OB['Pole_' + side]
    ik = rig.pose.bones[P + S + 'ForeArm'].constraints['IK']; cr = rig.pose.bones[P + S + 'Hand'].constraints['HandRot']
    tgt.location = loc; tgt.rotation_euler = (0, 0, 0); tgt.keyframe_insert('location', frame=f); tgt.keyframe_insert('rotation_euler', frame=f)
    po.location = pole or (-0.35, -0.55 if side == 'R' else 0.55, 1.0); po.keyframe_insert('location', frame=f)
    ik.influence = 1.0; ik.keyframe_insert('influence', frame=f); cr.influence = 0.0; cr.keyframe_insert('influence', frame=f)
def kp(f, pose):
    for bn, e in pose.items():
        pb = rig.pose.bones[P + bn]; pb.rotation_quaternion = Euler([math.radians(a) for a in e]).to_quaternion(); pb.keyframe_insert('rotation_quaternion', frame=f)
def body_pose(f, sp=(0, 0, 0), nk=(0, 0, 0), hd=(0, 0, 0)):
    kp(f, {'Spine': sp, 'Spine1': sp, 'Spine2': (sp[0] * 0.5, sp[1] * 0.5, sp[2] * 0.5), 'Neck': nk, 'Head': hd})
REL = {'R': (0.04, -0.26, 0.88), 'L': (0.04, 0.26, 0.88)}
key_ik('R', 1304, REL['R']); key_ik('R', 1324, (0.20, -0.10, 1.44)); key_ik('R', 1352, (0.20, -0.09, 1.46))      # hand to the chin, thinking
key_ik('R', 1368, (0.46, -0.20, 1.70)); key_ik('R', 1382, (0.49, -0.20, 1.73)); key_ik('R', 1396, (0.46, -0.20, 1.70))  # points at the display
key_ik('R', 1412, (0.18, -0.46, 1.24)); key_ik('R', 1440, (0.16, -0.46, 1.20)); key_ik('R', 1462, REL['R'])         # open-arms "wow"
key_ik('L', 1396, REL['L']); key_ik('L', 1412, (0.24, 0.42, 1.12)); key_ik('L', 1440, (0.22, 0.40, 1.08)); key_ik('L', 1470, REL['L'])
for f, s, g in ((1304, 'R', 'relaxed'), (1318, 'R', 'relaxed'), (1360, 'R', 'point'), (1398, 'R', 'point'), (1408, 'R', 'flat'),
                (1452, 'R', 'flat'), (1470, 'R', 'relaxed'), (1396, 'L', 'relaxed'), (1408, 'L', 'flat'), (1452, 'L', 'flat'), (1472, 'L', 'relaxed')):
    CH.grip(rig, f, s, g)
body_pose(1335, (-3, -4, 0), (-8, -2, 0), (-12, -4, 0)); body_pose(1362, (-2, 2, 0), (-8, 4, 0), (-14, 6, 0))
body_pose(1390, (-2, 4, 0), (-8, 6, 0), (-14, 8, 0)); body_pose(1415, (-2, -6, 0), (2, -8, 0), (4, -14, 0))
body_pose(1440, (-2, -4, 0), (0, -6, 0), (2, -10, 0))
kp(1405, {'LeftShoulder': (0, 0, 0), 'RightShoulder': (0, 0, 0)}); kp(1418, {'LeftShoulder': (0, 0, 7), 'RightShoulder': (0, 0, -7)})
kp(1445, {'LeftShoulder': (0, 0, 0), 'RightShoulder': (0, 0, 0)})

# ---------------------------------------------------------------- 1 (camera) + 4: new S1 push on the bead, S4 dive without blank glass
# the tray holds outside the slot through S1 (the camera pushes in on the bead), slides in during S2 (off screen)
tray = OB['Tray']; tray.animation_data.action.fcurves if False else None
for fc in [fc for fc in iter_fcurves(tray.animation_data.action) if fc.data_path == 'location']:
    fc.keyframe_points.clear()
SLp = CC + V((-0.43, -0.10, 1.05))
for f, dx in ((1, -0.22), (122, -0.22), (175, 0.06)):
    tray.location = SLp + V((dx, 0, -0.022)); tray.keyframe_insert('location', frame=f)
BEAD = {}
for f in (62, 95, 122):
    sc.frame_set(f); BEAD[f] = OB['GoldGlint'].matrix_world.translation.copy()
print('BEAD', {k: tuple(round(c, 3) for c in v) for k, v in BEAD.items()})
old = OB['FilmCam']; print('cam children', [c.name for c in old.children])
camdata = old.data; bpy.data.objects.remove(old, do_unlink=True); bpy.data.cameras.remove(camdata)
exec(open(os.path.join(HERE, 'camera_v203.py')).read(), dict(bpy=bpy, OB=OB, sc=sc, V=V, M=M, MH=MH, MG=MG, FEND=FEND, pchip=pchip,
                                                            iter_fcurves=iter_fcurves, BEAD=BEAD))
print('camera', sc.camera.name, len(sc['cuts']))

# ---------------------------------------------------------------- 7: credit line over the last 2 s (compositor overlay)
ng = sc.compositing_node_group
if ng is None:
    ng = bpy.data.node_groups.new('Compositing', 'CompositorNodeTree'); sc.compositing_node_group = ng
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
N_ = ng.nodes; L_ = ng.links
rl = next((n for n in N_ if n.bl_idname == 'CompositorNodeRLayers'), None) or N_.new('CompositorNodeRLayers')
go = next((n for n in N_ if n.bl_idname == 'NodeGroupOutput'), None) or N_.new('NodeGroupOutput')
im = N_.new('CompositorNodeImage'); im.image = bpy.data.images.load(os.path.abspath(CREDIT_PNG)); im.image.name = 'CreditLine'; im.image.pack()
scl = N_.new('CompositorNodeScale')
for val in ('Render Size', 'RENDER_SIZE', 'Render'):
    try: scl.inputs['Type'].default_value = val; break
    except Exception: pass
for val in ('Stretch', 'STRETCH'):
    try: scl.inputs['Frame Type'].default_value = val; break
    except Exception: pass
ao = N_.new('CompositorNodeAlphaOver')
L_.new(rl.outputs['Image'], ao.inputs['Background']); L_.new(im.outputs['Image'], scl.inputs['Image']); L_.new(scl.outputs['Image'], ao.inputs['Foreground'])
L_.new(ao.outputs['Image'], go.inputs[0])
fi = ao.inputs['Factor']
for f, v in ((1, 0.0), (FEND - 120, 0.0), (FEND - 120 + FADE, 1.0), (FEND, 1.0)):
    fi.default_value = v; fi.keyframe_insert('default_value', frame=f)
sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'   # headless + any farm node: CPU compositing
print('COMP', scl.inputs['Type'].default_value, scl.inputs['Frame Type'].default_value, 'credit from', FEND - 120)

bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT), compress=True)
print('SAVED', OUT)
