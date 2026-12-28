"""v204: director full audit + client rule of Dec 28, applied on the packed v203 file.
blender -b WTF-015_v204_60fps.blend --python patch5_v204.py [-- --nosave] [-- --only=A,B,...]
Sections: A removals/look, B glow (voice), C HOME, D OFFICE, E BALCONY, F HOSPITAL+HALL, G MRI+doctor, H RECOVERY, Z camera finish."""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v204_lib import *
from mathutils import Vector as V, Matrix, Euler

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
NOSAVE = '--nosave' in ARGS
ONLY = None
for a in ARGS:
    if a.startswith('--only='): ONLY = set(a[7:].split(','))
def run(sec): return ONLY is None or sec in ONLY
PH = os.environ.get('PH', '/tmp/claude-0/s/033285381466/scratchpad/ph')
SECOND = os.environ.get('SECOND_BLEND', '/tmp/claude-0/s/033285381466/scratchpad/second/Second_rig.blend')
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf')
C_PR = bpy.data.collections['PROPS']; C_DEV = bpy.data.collections['DEVICES']; C_CH = bpy.data.collections['CAST']
cam = Cam()
W = Actor('Woman_Rig', 'WOMAN_ROOT'); M = Actor('Main_Rig', 'MAIN_ROOT.001'); O = Actor('Older_Rig', 'OLDER_ROOT')
FAR = V((0, -300, -300))

def mat_rgb(name, rgb, rough=0.5, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    if emit: b.inputs['Emission Color'].default_value = (*rgb, 1); b.inputs['Emission Strength'].default_value = emit
    return m
def box(name, loc, size, mat, rot=(0, 0, 0), coll=None, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = size
    for c in list(o.users_collection): c.objects.unlink(o)
    (coll or C_PR).objects.link(o); bpy.ops.object.transform_apply(scale=True) if False else None
    o.data.materials.append(mat)
    if bevel:
        m = o.modifiers.new('Bevel', 'BEVEL'); m.width = bevel; m.segments = 3; m.limit_method = 'NONE'
    return o
def text_obj(name, body, loc, rot, size, mat, coll=None, align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    cu.align_x = align; cu.align_y = 'CENTER'; cu.size = size; cu.extrude = 0.002
    o = bpy.data.objects.new(name, cu); (coll or C_PR).objects.link(o); o.location = loc; o.rotation_euler = rot
    o.data.materials.append(mat); return o
def raycast_down(x, y, z=3.0):
    upd(); dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, *_ = sc.ray_cast(dg, V((x, y, z)), V((0, 0, -1)))
    return loc.z if hit else None
def infl_span(rig, side, f0, f1):
    for f, v in ((f0 - 1, 0.0), (f0, 1.0), (f1, 1.0), (f1 + 1, 0.0)): key_infl(rig, side, f, v)
def const_at(idb, frames):
    for fc in fcurves(idb):
        for k in fc.keyframe_points:
            if int(round(k.co.x)) in frames: k.interpolation = 'CONSTANT'
def tgt_names(tag):
    return {'W': ('W_IKT_%s', 'W_IKP_%s'), 'M': ('M_IKT_%s.001', 'M_IKP_%s.001'), 'O': ('O_IKT_%s', 'O_IKP_%s')}[tag]
def arm_track(tag, rig, side, f0, f1, tfn, pfn, step=1):
    """IK target/pole follow world functions over [f0,f1] (influence 1 inside, 0 outside), constant at the ends"""
    tn, pn = tgt_names(tag); tn %= side; pn %= side
    for o in (tn, pn):
        clear_keys(bpy.data.objects[o], f0 - 1, f1 + 1, lambda fc: fc.data_path == 'location')
    fr = list(range(f0, f1 + 1, step))
    if fr[-1] != f1: fr.append(f1)
    for f in fr:
        key_target(tn, f, tfn(f)); key_target(pn, f, pfn(f))
    infl_span(rig, side, f0, f1)
    c = ik_con(rig, side)
    tgt = bpy.data.objects[tn]
    # hand rotation copy stays off (natural wrists)
    hr = [cn for cn in bpy.data.objects[rig].pose.bones[P + ('Left' if side == 'L' else 'Right') + 'Hand'].constraints if cn.type == 'COPY_ROTATION']
    for cn in hr:
        cn.influence = 0.0; cn.keyframe_insert('influence', frame=f0)

# ====================================================================== A: removals + look
if run('A'):
    hide(['OrbA', 'OrbB', 'OrbAExit', 'OrbBExit', 'Arrow', 'ArrowHead', 'Pin', 'PinHead', 'PinTip', 'PinDot',
          'SignBrain', 'SignPedestal', 'SignBand', 'LogoCarDoor', 'LogoBook', 'TumorLift', 'Book'])
    for o in bpy.data.objects:
        if o.name.startswith(('OrbA', 'OrbB')): o.hide_render = True; o.hide_viewport = True
    # MAIN's hair reads near-black
    hm = bpy.data.materials['Main_Hair']; nt = hm.node_tree; b = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    src = b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].is_linked else None
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1.0
    mul.inputs[7].default_value = (0.13, 0.12, 0.11, 1)
    if src: nt.links.new(src, mul.inputs[6])
    else: mul.inputs[6].default_value = b.inputs['Base Color'].default_value
    nt.links.new(mul.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.55
    if 'Specular IOR Level' in b.inputs: b.inputs['Specular IOR Level'].default_value = 0.25
    if 'Coat Weight' in b.inputs: b.inputs['Coat Weight'].default_value = 0.0
    if 'Sheen Weight' in b.inputs: b.inputs['Sheen Weight'].default_value = 0.0

# ====================================================================== B: the voice = neon glow at her ear/temple + her own outline
GLOW_OBJS = ['Woman_Body', 'Woman_Hair', 'Woman_Shirt', 'Woman_Trousers', 'Woman_Footwear']
EAR = {}
if run('B'):
    wr = bpy.data.objects['Woman_Rig']
    sc.frame_set(F(3.0)); upd()
    hb = wr.pose.bones[P + 'Head']; HM = wr.matrix_world @ hb.matrix
    for nm, side in (('EarA', -1), ('EarB', 1)):
        e = bpy.data.objects.new(nm, None); C_DEV.objects.link(e)
        e.parent = wr; e.parent_type = 'BONE'; e.parent_bone = P + 'Head'
        # bone space: x = lateral (character's left +), y = along the head up; z = forward. ear: lateral 0.075, up 0.07
        e.location = V((0.078 * side, 0.07 - hb.length, -0.005)); EAR[nm] = e
    def add_glow(mat, with_ears):
        nt = mat.node_tree; N = nt.nodes; L = nt.links
        out = [n for n in N if n.type == 'OUTPUT_MATERIAL' and n.is_active_output][0]
        surf = out.inputs['Surface'].links[0].from_socket
        lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.45
        pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.2; L.new(lw.outputs['Facing'], pw.inputs[0])
        at = N.new('ShaderNodeAttribute'); at.attribute_type = 'OBJECT'; at.attribute_name = 'rim'
        m1 = N.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; L.new(pw.outputs[0], m1.inputs[0]); L.new(at.outputs['Fac'], m1.inputs[1])
        em = N.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.35, 0.95, 1.0, 1); L.new(m1.outputs[0], em.inputs['Strength'])
        add = N.new('ShaderNodeAddShader'); L.new(surf, add.inputs[0]); L.new(em.outputs[0], add.inputs[1])
        last = add
        if with_ears:
            for nm, col, attr in (('EarA', (0.35, 0.95, 1.0), 'earA'), ('EarB', (1.0, 0.78, 0.35), 'earB')):
                tc = N.new('ShaderNodeTexCoord'); tc.object = EAR[nm]
                ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(tc.outputs['Object'], ln.inputs[0])
                mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.065
                mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.0; L.new(ln.outputs['Value'], mr.inputs['Value'])
                sq = N.new('ShaderNodeMath'); sq.operation = 'POWER'; sq.inputs[1].default_value = 1.6; L.new(mr.outputs['Result'], sq.inputs[0])
                a2 = N.new('ShaderNodeAttribute'); a2.attribute_type = 'OBJECT'; a2.attribute_name = attr
                m2 = N.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; L.new(sq.outputs[0], m2.inputs[0]); L.new(a2.outputs['Fac'], m2.inputs[1])
                e2 = N.new('ShaderNodeEmission'); e2.inputs['Color'].default_value = (*col, 1); L.new(m2.outputs[0], e2.inputs['Strength'])
                ad2 = N.new('ShaderNodeAddShader'); L.new(last.outputs[0], ad2.inputs[0]); L.new(e2.outputs[0], ad2.inputs[1]); last = ad2
        L.new(last.outputs[0], out.inputs['Surface'])
    for on in GLOW_OBJS:
        o = bpy.data.objects[on]
        for s in o.material_slots:
            if s.material and 'Mouth' not in s.material.name and not s.material.get('v204_glow'):
                add_glow(s.material, on in ('Woman_Body', 'Woman_Hair')); s.material['v204_glow'] = 1
    # windows (VO s): ear pulses while a voice speaks, rim while the VO names the voice in her head
    RIM = [(2.30, 4.10), (13.70, 15.60), (25.10, 25.90), (37.65, 38.50)]
    EARA = [(2.30, 6.10), (10.30, 11.10), (13.70, 15.60), (16.15, 18.15), (18.85, 19.85), (25.10, 27.45), (37.65, 39.35), (40.35, 41.70)]
    EARB = [(13.85, 15.60), (16.25, 18.15), (19.00, 19.85), (25.30, 27.45), (37.80, 39.35), (40.45, 41.70)]
    def key_prop(attr, windows, peak, pulse):
        for on in GLOW_OBJS:
            o = bpy.data.objects[on]; o[attr] = 0.0; o.keyframe_insert('["%s"]' % attr, frame=1)
            for a, b in windows:
                fa, fb = F(a), F(b)
                o[attr] = 0.0; o.keyframe_insert('["%s"]' % attr, frame=fa - 1)
                f = fa + 18; k = 0
                o[attr] = peak; o.keyframe_insert('["%s"]' % attr, frame=fa + 12)
                while pulse and f < fb - 18:
                    o[attr] = peak * (0.45 if k % 2 == 0 else 1.0); o.keyframe_insert('["%s"]' % attr, frame=f); f += 9; k += 1
                o[attr] = peak; o.keyframe_insert('["%s"]' % attr, frame=fb - 18)
                o[attr] = 0.0; o.keyframe_insert('["%s"]' % attr, frame=fb)
    key_prop('rim', RIM, 2.2, False)
    key_prop('earA', EARA, 5.0, True)
    key_prop('earB', EARB, 4.0, True)
    # the medication: the voice fades on "disappeared" (10.3-11.1) - a weaker, shrinking glow
    for on in GLOW_OBJS:
        o = bpy.data.objects[on]
        for fc in fcurves(o):
            if fc.data_path == '["earA"]':
                for k in fc.keyframe_points:
                    if F(10.3) <= k.co.x <= F(11.1): k.co.y *= 0.55

# ====================================================================== C: HOME (0-6.30) - armchair, open book, push-in, startled look up
HOME0, HOME1 = 1, F(6.30) - 1
if run('C'):
    ac = append_objects(os.path.join(PH, 'ArmChair_01', 'ArmChair_01_1k.blend'), C_PR)[0]
    ac.name = 'HomeArmchair'; ac.location = (0.0, 1.20, 0.0); ac.rotation_euler = (0, 0, 0)
    seat_z = raycast_down(0.0, 1.12, 0.8)
    print('ARMCHAIR seat', seat_z)
    HIP = V((0.0, 1.16, seat_z + 0.085))
    W.seat(HOME0, HOME1, HIP, -90, thigh=-84, knee=82, foot=2)
    # open book: two page blocks + cover, held at chest height in front of her
    sc.frame_set(F(0.5)); upd()
    sp = world_bone('Woman_Rig', 'Spine2'); hd = world_bone('Woman_Rig', 'Head')
    BK = V((sp.x, sp.y - 0.30, sp.z - 0.10))
    bk = bpy.data.objects.new('OpenBook', None); C_PR.objects.link(bk); bk.location = BK; bk.rotation_euler = (math.radians(-55), 0, 0)
    cover = mat_rgb('BookCover', (0.45, 0.10, 0.08), 0.5); paper = mat_rgb('BookPaper', (0.93, 0.90, 0.82), 0.7)
    for k, sgn in enumerate((-1, 1)):
        pg = box('BookPages%d' % k, (0, 0, 0), (0.105, 0.15, 0.012), paper, coll=C_PR)
        pg.parent = bk; pg.location = (sgn * 0.056, 0, 0.004); pg.rotation_euler = (0, math.radians(-sgn * 12), 0)
        cv = box('BookCover%d' % k, (0, 0, 0), (0.112, 0.158, 0.004), cover, coll=C_PR)
        cv.parent = bk; cv.location = (sgn * 0.058, 0, -0.004); cv.rotation_euler = (0, math.radians(-sgn * 12), 0)
    # the book drops a little when she startles (1.5-1.9 s)
    bk.keyframe_insert('location', frame=1); bk.keyframe_insert('location', frame=F(1.50))
    bk.location = BK + V((0, 0.03, -0.07)); bk.keyframe_insert('location', frame=F(1.90)); bk.keyframe_insert('location', frame=HOME1)
    bk.rotation_euler = (math.radians(-55), 0, 0); bk.keyframe_insert('rotation_euler', frame=F(1.50))
    bk.rotation_euler = (math.radians(-35), 0, 0); bk.keyframe_insert('rotation_euler', frame=F(1.90))
    bk.location = FAR; bk.keyframe_insert('location', frame=HOME1 + 1)
    interp_all(bk, 'BEZIER'); const_at(bk, {HOME1})
    def bookpt(f, side):
        sc.frame_set(f); upd()
        m = bk.matrix_world
        return m @ V((0.115 * side, -0.02, 0.0))
    # her right hand = book's -x edge (she faces -y: her right is -x)
    arm_track('W', 'Woman_Rig', 'R', HOME0, HOME1, lambda f: bookpt(f, -1), lambda f: V((sp.x - 0.45, sp.y + 0.05, sp.z - 0.35)), step=3)
    arm_track('W', 'Woman_Rig', 'L', HOME0, HOME1, lambda f: bookpt(f, 1), lambda f: V((sp.x + 0.45, sp.y + 0.05, sp.z - 0.35)), step=3)
    for n in ('W_IKT_L', 'W_IKT_R', 'W_IKP_L', 'W_IKP_R'):
        interp_all(bpy.data.objects[n], 'LINEAR', HOME0, HOME1 - 1)
    sc.frame_set(F(2.5)); upd(); hd = world_bone('Woman_Rig', 'Head')
    HOME_HEAD = hd + V((0, 0, 0.07))
    # camera: push in on her face while she reads; she looks up startled (1.5 s); voice close-ups with the ear glow
    cam.shot(0.00, 1.55, V((0.35, -1.15, 1.25)), V((0.18, -0.55, 1.18)), BK.lerp(HOME_HEAD, 0.45), BK.lerp(HOME_HEAD, 0.75), 40, 48)
    cam.shot(1.55, 2.35, V((0.18, -0.55, 1.18)), V((0.10, -0.25, 1.17)), BK.lerp(HOME_HEAD, 0.75), HOME_HEAD, 48, 55)
    cam.shot(2.35, 4.40, V((-0.55, 0.30, 1.20)), V((-0.42, 0.42, 1.16)), HOME_HEAD + V((-0.02, 0.02, -0.02)), HOME_HEAD, 55, 60)
    cam.shot(4.40, 6.30, V((0.40, -0.50, 1.22)), V((0.25, -0.20, 1.18)), HOME_HEAD + V((0, 0, -0.05)), HOME_HEAD, 50, 58)

# ====================================================================== D: OFFICE (6.30-11.70) - seated across the desk, OLDER writes and hands the pills
OFF0, OFF1 = F(6.30), F(11.70) - 1
if run('D'):
    from char import grip
    ac1 = append_objects(os.path.join(PH, 'ArmChair_01', 'ArmChair_01_1k.blend'), C_PR)[0]
    ac1.name = 'OfficeChairW'; ac1.location = (40.30, 0.30, 0.0); ac1.rotation_euler = (0, 0, math.pi)
    ac2 = ac1.copy(); ac2.data = ac1.data; C_PR.objects.link(ac2); ac2.name = 'OfficeChairO'
    ac2.location = (40.40, 1.55, 0.0); ac2.rotation_euler = (0, 0, 0)
    upd()
    sw = raycast_down(40.30, 0.22, 0.8); so = raycast_down(40.40, 1.47, 0.8)
    print('OFFICE seats', sw, so)
    W.seat(OFF0, OFF1, V((40.30, 0.26, sw + 0.085)), 90)
    O.seat(OFF0, OFF1, V((40.40, 1.59, so + 0.085)), -90)
    for side in 'LR':
        clear_infl('Older_Rig', side, OFF0 - 1, OFF1 + 1); clear_infl('Woman_Rig', side, OFF0 - 1, OFF1 + 1)
        key_infl('Woman_Rig', side, OFF1 + 1, 0.0); key_infl('Older_Rig', side, OFF1 + 1, 0.0)
    pad = box('RxPad', (40.28, 1.07, 0.865), (0.15, 0.21, 0.006), mat_rgb('RxPaper', (0.95, 0.95, 0.92), 0.7))
    pen = box('RxPen', (0, 0, 0), (0.008, 0.008, 0.13), mat_rgb('RxPenM', (0.05, 0.08, 0.2), 0.3))
    PB = bpy.data.objects['PillBottle']; clear_keys(PB, 1, 99999)
    BOT0 = V((40.14, 1.04, PB.location.z)); PB.location = BOT0; PB.keyframe_insert('location', frame=1)
    PADP = V((40.28, 1.08, 0.90)); HAND_OFF = V((40.27, 0.92, 0.97)); BOTTOP = BOT0 + V((0, 0, 0.08))
    def seg_(f, pts):
        for (fa, pa), (fb, pb_) in zip(pts, pts[1:]):
            if f <= fb: return V(pa).lerp(V(pb_), ss((f - fa) / max(1, fb - fa)))
        return V(pts[-1][1])
    def o_right(f):
        t = f / 60.0
        if F(8.55) <= f < F(9.25): return PADP + V((0.03 * math.sin(t * 26), 0.012 * math.sin(t * 13), 0.0))
        return seg_(f, [(OFF0, PADP + V((0.06, 0.06, 0.05))), (F(8.55), PADP), (F(9.25), PADP), (F(9.50), BOTTOP),
                        (F(10.0), HAND_OFF), (F(10.12), HAND_OFF), (F(10.60), PADP + V((0.06, 0.06, 0.05))), (OFF1, PADP + V((0.06, 0.06, 0.05)))])
    W_REST = V((40.18, 0.52, 0.62))
    def w_right(f):
        return seg_(f, [(OFF0, W_REST), (F(9.70), W_REST), (F(10.02), HAND_OFF + V((0.0, -0.07, -0.01))), (F(10.15), HAND_OFF + V((0.0, -0.07, -0.01))),
                        (F(10.85), V((40.24, 0.58, 0.72))), (OFF1, V((40.24, 0.58, 0.72)))])
    arm_track('O', 'Older_Rig', 'R', OFF0, OFF1, o_right, lambda f: V((40.80, 1.40, 0.60)), step=2)
    arm_track('O', 'Older_Rig', 'L', OFF0, OFF1, lambda f: V((40.60, 1.10, 0.89)), lambda f: V((40.95, 1.45, 0.55)), step=30)
    arm_track('W', 'Woman_Rig', 'R', OFF0, OFF1, w_right, lambda f: V((39.85, 0.25, 0.72)), step=2)
    arm_track('W', 'Woman_Rig', 'L', OFF0, OFF1, lambda f: V((40.43, 0.52, 0.62)), lambda f: V((40.75, 0.25, 0.72)), step=30)
    lean(O, F(9.35), F(10.45), 22); lean(W, F(9.60), F(10.70), 28)
    hand_flip('Older_Rig', 'R', 'O_IKT_R', OFF0, F(9.55))
    grip(bpy.data.objects['Older_Rig'], OFF0, 'R', 'pinch'); grip(bpy.data.objects['Older_Rig'], F(9.40), 'R', 'pinch')
    grip(bpy.data.objects['Older_Rig'], F(9.52), 'R', 'wrap'); grip(bpy.data.objects['Older_Rig'], F(10.12), 'R', 'wrap')
    grip(bpy.data.objects['Older_Rig'], F(10.30), 'R', 'relaxed')
    grip(bpy.data.objects['Woman_Rig'], F(9.90), 'R', 'open'); grip(bpy.data.objects['Woman_Rig'], F(10.08), 'R', 'wrap')
    def hand_world(rig, side, f):
        sc.frame_set(f); return world_bone(rig, ('Left' if side == 'L' else 'Right') + 'Hand')
    def pb_at(f):
        if f < F(9.50): return BOT0
        if f < F(10.06): return hand_world('Older_Rig', 'R', f) + V((0.0, -0.03, -0.10))
        return hand_world('Woman_Rig', 'R', f) + V((0.0, 0.05, -0.08))
    pts = [(f, pb_at(f)) for f in range(OFF0, OFF1 + 1, 2)]
    for f, p_ in pts: PB.location = p_; PB.keyframe_insert('location', frame=f)
    PB.location = pts[-1][1]; PB.keyframe_insert('location', frame=OFF1 + 1)
    # pen in his right hand (Child Of the hand bone), hidden outside the office
    cn = pen.constraints.new('CHILD_OF'); cn.target = bpy.data.objects['Older_Rig']; cn.subtarget = P + 'RightHand'
    sc.frame_set(F(9.0)); upd()
    hm = bpy.data.objects['Older_Rig'].matrix_world @ bpy.data.objects['Older_Rig'].pose.bones[P + 'RightHand'].matrix
    lo, ro, _ = hm.decompose(); hn = Matrix.Translation(lo) @ ro.to_matrix().to_4x4()
    cn.inverse_matrix = hm.inverted()
    pen.matrix_basis = hn @ Matrix.Translation(V((0.0, 0.08, 0.025))) @ Matrix.Rotation(math.radians(70), 4, 'X') @ Matrix.Diagonal((0.008, 0.008, 0.13, 1.0))
    sc.frame_set(F(8.0)); upd()
    WOH = world_bone('Woman_Rig', 'Head') + V((0, 0, 0.07)); OOH = world_bone('Older_Rig', 'Head') + V((0, 0, 0.07))
    cam.shot(6.30, 7.50, V((40.68, -1.05, 1.55)), V((40.58, -0.85, 1.50)), V((40.38, 1.40, 1.00)), V((40.38, 1.40, 1.02)), 30, 32)
    cam.shot(7.50, 8.55, V((40.12, 2.08, 1.36)), V((40.16, 1.98, 1.34)), WOH + V((0, 0, -0.04)), WOH + V((0, 0, -0.02)), 50, 55)
    cam.shot(8.55, 9.40, V((40.00, 0.30, 1.17)), V((40.04, 0.40, 1.17)), (OOH + PADP) / 2, (OOH + PADP) / 2 + V((0, 0, -0.03)), 34, 38)
    cam.shot(9.40, 10.35, V((41.75, 0.95, 1.25)), V((41.60, 0.92, 1.22)), V((40.30, 1.00, 1.00)), V((40.30, 0.90, 0.99)), 24, 26)
    cam.shot(10.35, 11.70, V((40.78, 0.85, 1.25)), V((40.68, 0.72, 1.23)), WOH + V((0, 0, -0.06)), WOH + V((0, 0, -0.03)), 48, 54)

# ====================================================================== E: BALCONY (11.70-19.90) - two voices, suitcases, hurry out, the address on a notepad
BAL0, BAL1 = F(11.70), F(19.90) - 1
if run('E'):
    from char import grip
    parts = append_objects(os.path.join(PH, 'vintage_suitcase', 'vintage_suitcase_1k.blend'), C_PR)
    upd()
    cases = {}
    for tag in ('01', '02'):
        ps = [o for o in parts if o.name.startswith('vintage_suitcase_%s' % tag)]
        hdl = [o for o in ps if 'handle' in o.name][0]
        ws = [hdl.matrix_world @ v.co for v in hdl.data.vertices]
        top = V((sum(w.x for w in ws) / len(ws), sum(w.y for w in ws) / len(ws), max(w.z for w in ws)))
        e = bpy.data.objects.new('Case' + tag, None); C_PR.objects.link(e); e.location = top; upd()
        for o in ps:
            mw = o.matrix_world.copy(); o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted()
        cases[tag] = e
    HOFF = 0.012     # hand grip point above the handle top
    # standing spots (v201 placements): W (79.55,0.25) facing -y; M (80.55,0.30)
    W_CASE0 = V((79.22, -0.05, 0.0)); M_CASE0 = V((80.92, -0.02, 0.0))
    hz = cases['01'].location.z * 0.78
    for e, p0 in ((cases['01'], W_CASE0), (cases['02'], M_CASE0)):
        e.rotation_euler = (0, 0, math.radians(90)); e.scale = (0.78, 0.78, 0.78)
        e.location = p0 + V((0, 0, hz)); e.keyframe_insert('location', frame=1); e.keyframe_insert('rotation_euler', frame=1)
    WALK0, WALK1 = F(17.35), F(18.80)
    WP0 = V((79.55, 0.25)); WP1 = V((79.62, -1.25)); MP0 = V((80.55, 0.30)); MP1 = V((80.42, -1.10))
    def wpos(f): return WP0.lerp(WP1, ss((f - WALK0) / (WALK1 - WALK0)) * 0.15 + 0.85 * max(0, min(1, (f - WALK0) / (WALK1 - WALK0))))
    def mpos(f): return MP0.lerp(MP1, ss((f - WALK0 - 6) / (WALK1 - WALK0)) * 0.15 + 0.85 * max(0, min(1, (f - WALK0 - 6) / (WALK1 - WALK0))))
    W.walk(WALK0, WALK1, wpos, lambda f: -90)
    M.walk(WALK0 + 6, WALK1, mpos, lambda f: -90)
    sc.frame_set(F(16.0)); upd()
    # grab (bend at the hips) 16.35-16.85, lift 16.85-17.2, carry while walking
    lean(W, F(16.25), F(17.15), 24, ramp=14); lean(M, F(16.45), F(17.30), 22, ramp=14)
    def carry_target(actor_rig, side, f):
        sc.frame_set(f); sh = world_bone(actor_rig, ('Left' if side == 'L' else 'Right') + 'Arm')
        return V((sh.x, sh.y, 0.0))
    def w_hand(f):
        grabp = W_CASE0 + V((0, 0, hz + HOFF))
        if f < F(16.35): return grabp + V((0.10, 0.12, 0.25))
        if f < F(16.85): return grabp
        sc.frame_set(f); sh = world_bone('Woman_Rig', 'RightArm')
        carry = V((sh.x - 0.02, sh.y + 0.02, hz + 0.16))
        u = ss((f - F(16.85)) / (F(17.25) - F(16.85)))
        return grabp.lerp(carry, u)
    def m_hand(f):
        grabp = M_CASE0 + V((0, 0, hz + HOFF))
        if f < F(16.55): return grabp + V((-0.10, 0.12, 0.30))
        if f < F(17.05): return grabp
        sc.frame_set(f); sh = world_bone('Main_Rig', 'LeftArm')
        carry = V((sh.x + 0.02, sh.y + 0.02, hz + 0.20))
        u = ss((f - F(17.05)) / (F(17.45) - F(17.05)))
        return grabp.lerp(carry, u)
    for side in 'LR':
        clear_infl('Woman_Rig', side, BAL0, BAL1); clear_infl('Main_Rig', side, BAL0, BAL1)
        key_infl('Main_Rig', side, BAL0, 0.0); key_infl('Woman_Rig', side, BAL0, 0.0)
    G0 = F(16.20)
    arm_track('W', 'Woman_Rig', 'R', G0, F(18.83), w_hand, lambda f: (lambda p: V((p.x - 0.35, p.y + 0.25, 0.75)))(V(wpos(f))), step=2)
    arm_track('M', 'Main_Rig', 'L', G0, BAL1 - 1, m_hand, lambda f: (lambda p: V((p.x + 0.35, p.y + 0.25, 0.80)))(V(mpos(f))), step=2)
    grip(bpy.data.objects['Woman_Rig'], F(16.75), 'R', 'open'); grip(bpy.data.objects['Woman_Rig'], F(16.85), 'R', 'wrap')
    grip(bpy.data.objects['Main_Rig'], F(16.95), 'L', 'open'); grip(bpy.data.objects['Main_Rig'], F(17.05), 'L', 'wrap')
    def hand_pt(rig, side, f):
        sc.frame_set(f); return world_bone(rig, ('Left' if side == 'L' else 'Right') + 'Hand')
    for e, rig, side, fg, p0 in ((cases['01'], 'Woman_Rig', 'R', F(16.85), W_CASE0), (cases['02'], 'Main_Rig', 'L', F(17.05), M_CASE0)):
        pts = []
        for f in range(fg, BAL1 + 1, 2):
            h = hand_pt(rig, side, f); pts.append((f, h - V((0, 0, HOFF + 0.035))))
        for f, p_ in pts: e.location = p_; e.keyframe_insert('location', frame=f)
        e.location = p0 + V((0, 0, hz)); e.keyframe_insert('location', frame=fg - 2)
    # her suitcase is set down out of shot for the address insert
    cases['01'].location = V((79.30, -1.15, hz)); cases['01'].keyframe_insert('location', frame=F(18.84) + 1)
    interp_all(cases['01'], 'CONSTANT', F(18.84), F(18.84) + 1)
    # notepad + pen for the address (18.85-19.90): she writes it down
    A0, A1 = F(18.85), BAL1
    pad = box('AddrPad', (0, 0, 0), (0.11, 0.15, 0.008), mat_rgb('AddrPaper', (0.97, 0.96, 0.90), 0.7))
    sc.frame_set(A0); upd()
    sp = world_bone('Woman_Rig', 'Spine2'); hd = world_bone('Woman_Rig', 'Head')
    PADC = V((sp.x + 0.02, sp.y - 0.33, sp.z - 0.12))
    pad.location = FAR; pad.keyframe_insert('location', frame=A0 - 1)
    pad.location = PADC; pad.rotation_euler = (math.radians(-38), 0, 0); pad.keyframe_insert('location', frame=A0); pad.keyframe_insert('rotation_euler', frame=A0)
    pad.location = FAR; pad.keyframe_insert('location', frame=A1 + 1)
    interp_all(pad, 'CONSTANT')
    nrm = V((0, math.sin(math.radians(38)), math.cos(math.radians(38))))       # pad normal (tilted toward her face)
    yax = V((0, -math.cos(math.radians(38)), math.sin(math.radians(38))))      # text 'up' as she reads it
    ADDR = '14 Willow Lane, London'
    tmat = mat_rgb('AddrInk', (0.05, 0.08, 0.30), 0.4)
    n = 8
    for k in range(1, n + 1):
        sub = ADDR[:max(1, round(len(ADDR) * k / n))]
        lines = sub.split(', ')
        body = lines[0] + ('\n' + lines[1] if len(lines) > 1 else '')
        t = text_obj('Addr%d' % k, body, PADC + nrm * 0.006 + yax * 0.025 + V((0.046, 0, 0)), (0, 0, 0), 0.016, tmat, align='LEFT')
        t.data.space_line = 1.1
        t.rotation_mode = 'ZYX'; t.rotation_euler = (math.radians(-38), 0, math.pi)
        fk = A0 + round((A1 - A0 - 12) * k / n)
        fprev = A0 + round((A1 - A0 - 12) * (k - 1) / n)
        t.hide_render = True; t.keyframe_insert('hide_render', frame=1)
        t.hide_render = (k != 1); t.keyframe_insert('hide_render', frame=fprev)
        t.hide_render = False if k == 1 else False; t.keyframe_insert('hide_render', frame=fk if k > 1 else A0)
        if k < n:
            t.hide_render = True; t.keyframe_insert('hide_render', frame=A0 + round((A1 - A0 - 12) * (k + 1) / n))
        t.hide_render = True; t.keyframe_insert('hide_render', frame=A1 + 1)
        interp_all(t, 'CONSTANT')
    apen = box('AddrPen', (0, 0, 0), (0.008, 0.008, 0.13), mat_rgb('AddrPenM', (0.85, 0.15, 0.12), 0.3))
    def wr_hand(f):
        u = (f - A0) / max(1, A1 - A0 - 12); u = min(1.0, u)
        return PADC + nrm * 0.035 + V((0.04 - 0.09 * u, 0, 0)) + yax * (0.01 + 0.006 * math.sin(f * 1.4)) + V((0.004 * math.sin(f * 2.1), 0, 0))
    arm_track('W', 'Woman_Rig', 'R', A0, A1, wr_hand, lambda f: V((sp.x - 0.40, sp.y + 0.10, sp.z - 0.30)), step=1)
    arm_track('W', 'Woman_Rig', 'L', A0, A1, lambda f: PADC + V((0.065, 0.075, -0.035)), lambda f: V((sp.x + 0.40, sp.y + 0.10, sp.z - 0.30)), step=6)
    grip(bpy.data.objects['Woman_Rig'], A0, 'R', 'pinch'); grip(bpy.data.objects['Woman_Rig'], A0, 'L', 'cup')
    for f in range(A0, A1 + 1, 2):
        sc.frame_set(f); tip = world_bone('Woman_Rig', 'RightHandIndex3'); wr = world_bone('Woman_Rig', 'RightHand')
        d = ((wr - tip).normalized() + V((0, 0, 0.6))).normalized()
        apen.location = tip + d * 0.055 - nrm * 0.004
        apen.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        apen.keyframe_insert('location', frame=f); apen.keyframe_insert('rotation_euler', frame=f)
    apen.location = FAR; apen.keyframe_insert('location', frame=A0 - 1); apen.keyframe_insert('location', frame=A1 + 1)
    interp_all(apen, 'CONSTANT', A1 - 1, A1 + 1); interp_all(apen, 'CONSTANT', A0 - 1, A0 - 1)
    # cameras (11.70-16.20 keep the v201 balcony shots); new: grab, hurry toward camera, address insert
    sc.frame_set(F(16.6)); upd()
    WH_ = world_bone('Woman_Rig', 'Head'); MH_ = world_bone('Main_Rig', 'Head')
    cam.shot(16.20, 17.35, V((80.05, -2.15, 1.70)), V((80.05, -2.30, 1.62)), V((80.05, 0.10, 0.85)), V((80.05, 0.00, 0.95)), 24, 25)
    def hurry(f, u):
        sc.frame_set(f); upd()
        mid = (world_bone('Woman_Rig', 'Head') + world_bone('Main_Rig', 'Head')) / 2
        return V((80.08, -2.70, 1.58)), mid + V((0, 0, -0.30)), lerp(25, 27, u)
    cam.track(17.35, 18.85, hurry)
    sc.frame_set(A0 + 20); upd()
    hd = world_bone('Woman_Rig', 'Head')
    cam.shot(18.85, 19.90, hd + V((0.30, 0.02, 0.02)), hd + V((0.27, -0.02, 0.0)), PADC + V((0.0, 0.0, 0.0)), PADC + V((0.0, -0.01, 0.0)), 40, 46)

# ====================================================================== F: HOSPITAL (21.90-24.30 outside) + HALL (24.30-28.00 inside, new set at x=172)
HOS0, HOS1 = F(21.90), F(28.00) - 1
IN0 = F(24.30)
if run('F'):
    from char import grip
    # ---- exterior walk to the entrance, her right hand clutching his left arm
    WA, WB = V((139.45, 0.10)), V((139.62, 3.55)); MA, MB = V((139.95, 0.12)), V((140.12, 3.57))
    def lin(a, b_, f, f0, f1): return a.lerp(b_, max(0.0, min(1.0, (f - f0) / (f1 - f0))))
    E0, E1 = HOS0, IN0 - 1
    M.walk(E0, E1, lambda f: lin(MA, MB, f, E0, E1), lambda f: 90, step_len=0.60)
    W.walk(E0, E1, lambda f: lin(WA, WB, f, E0, E1), lambda f: 90, step_len=0.56)
    # ---- hall set (x 170.7-173.3, y 0-8.4)
    HX = 172.0
    wallm = bpy.data.materials['MRIWall']; floorm = bpy.data.materials['MRIFloor']
    box('Hall_Floor', (HX, 4.2, -0.05), (2.8, 8.6, 0.1), floorm)
    box('Hall_WallL', (HX - 1.35, 4.2, 1.5), (0.1, 8.6, 3.0), wallm); box('Hall_WallR', (HX + 1.35, 4.2, 1.5), (0.1, 8.6, 3.0), wallm)
    box('Hall_WallEnd', (HX, 8.45, 1.5), (2.8, 0.1, 3.0), wallm); box('Hall_WallBack', (HX, -0.05, 1.5), (2.8, 0.1, 3.0), wallm)
    band = mat_rgb('HallBand', (0.09, 0.66, 0.77), 0.4)
    box('Hall_BandL', (HX - 1.295, 4.2, 1.05), (0.012, 8.6, 0.16), band); box('Hall_BandR', (HX + 1.295, 4.2, 1.05), (0.012, 8.6, 0.16), band)
    door = mat_rgb('HallDoor', (0.80, 0.84, 0.86), 0.35)
    box('Hall_DoorL', (HX - 0.46, 8.38, 1.07), (0.88, 0.05, 2.12), door, bevel=0.01)
    box('Hall_DoorR', (HX + 0.46, 8.38, 1.07), (0.88, 0.05, 2.12), door, bevel=0.01)
    box('Hall_DoorFrame', (HX, 8.40, 2.18), (1.98, 0.06, 0.08), band)
    win = mat_rgb('HallDoorWin', (0.55, 0.72, 0.78), 0.1)
    box('Hall_DoorWinL', (HX - 0.46, 8.35, 1.45), (0.30, 0.01, 0.45), win); box('Hall_DoorWinR', (HX + 0.46, 8.35, 1.45), (0.30, 0.01, 0.45), win)
    sign = box('Hall_Sign', (HX, 8.37, 2.55), (2.10, 0.04, 0.52), mat_rgb('HallSignM', (0.06, 0.42, 0.55), 0.4), bevel=0.01)
    white = mat_rgb('HallSignTxt', (1, 1, 1), 0.3, emit=0.6)
    t1 = text_obj('Hall_SignTxt1', 'BRAIN SCANNING', (HX, 8.345, 2.63), (math.radians(90), 0, 0), 0.20, white)
    t2 = text_obj('Hall_SignTxt2', 'MRI', (HX, 8.345, 2.41), (math.radians(90), 0, 0), 0.15, white)
    for nm, x in (('Hall_Bench', HX - 1.05),):
        box(nm, (x, 4.6, 0.23), (0.42, 1.5, 0.06), mat_rgb('HallBench', (0.62, 0.45, 0.30), 0.5), bevel=0.01)
        box(nm + 'Leg0', (x, 4.0, 0.10), (0.38, 0.05, 0.2), mat_rgb('HallMetal', (0.6, 0.62, 0.64), 0.3))
        box(nm + 'Leg1', (x, 5.2, 0.10), (0.38, 0.05, 0.2), bpy.data.materials['HallMetal'])
    for k, y in enumerate((2.3, 5.8)):
        fr_ = box('Hall_Pic%d' % k, (HX + 1.285, y, 1.65), (0.03, 0.7, 0.5), mat_rgb('HallPic%d' % k, (0.35 + 0.2 * k, 0.6, 0.65 - 0.2 * k), 0.5))
    pl = bpy.data.objects['PlantO'].copy(); C_PR.objects.link(pl); pl.location = (HX - 1.0, 7.8, 0.0)
    for ch in bpy.data.objects['PlantO'].children:
        c2 = ch.copy(); C_PR.objects.link(c2); c2.parent = pl
    # ---- inside: walk to the door 24.30-25.10, stop on "The voices told her" (25.14); hand to the temple; thought bubble 26.5-27.6
    WI0, WI1 = V((HX - 0.28, 1.6)), V((HX - 0.26, 4.15)); MI0, MI1 = V((HX + 0.24, 1.62)), V((HX + 0.26, 4.20))
    S1 = F(25.15)
    W.walk(IN0, S1, lambda f: lin(WI0, WI1, f, IN0, S1 - 6), lambda f: 90, step_len=0.52)
    M.walk(IN0, S1, lambda f: lin(MI0, MI1, f, IN0, S1 - 6), lambda f: 90, step_len=0.56)
    # stand still after the stop (roots hold, legs back to the standing idle), MAIN turns to her at 25.6
    wr = bpy.data.objects['WOMAN_ROOT']; mroot = bpy.data.objects['MAIN_ROOT.001']
    sc.frame_set(S1); wl = wr.location.copy(); ml = mroot.location.copy()
    for f in (S1 + 1, HOS1):
        W.key_root(f, wl, 90)
    hrM = M.hips_rest()
    for f in range(S1 + 1, HOS1 + 1, 2):
        u = ss((f - F(25.6)) / 30.0); yaw = 90 + 35 * u
        hp = V((MI1.x, MI1.y, 0)); R = Matrix.Rotation(math.radians(yaw), 3, 'Z')
        M.key_root(f, hp - R @ V((hrM.x, hrM.y, 0.0)), yaw)
    interp_all(wr, 'CONSTANT'); interp_all(mroot, 'CONSTANT')
    # her right hand on his left forearm while walking (outside + inside); free at the stop, left hand to her temple
    def clutch(f):
        sc.frame_set(f); a = world_bone('Main_Rig', 'LeftForeArm'); h = world_bone('Main_Rig', 'LeftHand')
        return a.lerp(h, 0.35) + V((-0.03, 0.0, 0.02))
    def pole_w(f):
        sc.frame_set(f); hp = world_bone('Woman_Rig', 'Hips'); return hp + V((0.05, -0.45, 0.20))
    for side in 'LR':
        clear_infl('Woman_Rig', side, HOS0, HOS1); clear_infl('Main_Rig', side, HOS0, HOS1)
        key_infl('Main_Rig', side, HOS0, 0.0); key_infl('Woman_Rig', side, HOS0, 0.0)
    arm_track('W', 'Woman_Rig', 'R', HOS0, IN0 - 1, clutch, pole_w, step=1)
    arm_track('W', 'Woman_Rig', 'R', IN0, F(25.40), clutch, pole_w, step=1)
    def temple(f):
        sc.frame_set(f); hd = world_bone('Woman_Rig', 'Head'); sh = world_bone('Woman_Rig', 'LeftArm')
        rest_ = sh + V((0.02, 0.0, -0.55)); up = hd + V((-0.09, 0.02, 0.10))
        u = ss((f - F(25.25)) / 18.0) * (1 - ss((f - F(26.9)) / 24.0))
        return rest_.lerp(up, u)
    arm_track('W', 'Woman_Rig', 'L', F(25.20), HOS1, temple, lambda f: (lambda hp: hp + V((-0.45, 0.10, 0.35)))(world_bone('Woman_Rig', 'Hips')), step=2)
    grip(bpy.data.objects['Woman_Rig'], HOS0, 'R', 'cup'); grip(bpy.data.objects['Woman_Rig'], F(25.4), 'R', 'relaxed')
    grip(bpy.data.objects['Woman_Rig'], F(25.3), 'L', 'flat')
    # thought bubble: the hologram brain grows out of her temple, 26.45-27.60
    holo = bpy.data.objects['HoloBrain']; tum = bpy.data.objects['HoloTumor']
    for o in (holo, tum): clear_keys(o, 1, 99999)
    for f in range(F(26.3), HOS1 + 1, 2):
        sc.frame_set(f); hd = world_bone('Woman_Rig', 'Head')
        u = ss((f - F(26.45)) / 22.0)
        p = hd + V((-0.05, 0.10, 0.06)).lerp(V((0.0, 0.18, 0.40)), u)
        holo.location = p; holo.keyframe_insert('location', frame=f)
        tum.location = p + V((0, 0, 0.07)); tum.keyframe_insert('location', frame=f)
    for o, s_ in ((holo, 0.24), (tum, 0.6)):
        for f, v in ((1, 0.0), (F(26.45), 0.0), (F(26.80), s_ * 1.1), (F(26.95), s_), (F(27.35), s_), (F(27.62), 0.0)):
            o.scale = (v, v, v); o.keyframe_insert('scale', frame=f)
    holo.rotation_euler = (0, 0, math.radians(90)); holo.keyframe_insert('rotation_euler', frame=F(26.4))
    holo.rotation_euler = (0, 0, math.radians(150)); holo.keyframe_insert('rotation_euler', frame=F(27.6))
    # ---- cameras
    def ext(f, u):
        sc.frame_set(f); m_ = (world_bone('Woman_Rig', 'Head') + world_bone('Main_Rig', 'Head')) / 2
        return V((141.35, m_.y - 1.35 + 0.4 * u, 1.45)), m_ + V((-0.05, 0.55, -0.05)), 28
    cam.track(21.90, 23.15, ext)
    def ext2(f, u):
        sc.frame_set(f); m_ = (world_bone('Woman_Rig', 'Head') + world_bone('Main_Rig', 'Head')) / 2
        return V((139.85, m_.y - 2.3 - 0.2 * u, 1.25)), m_ + V((0.0, 4.0, 2.4 + 1.2 * u)), 22
    cam.track(23.15, 24.30, ext2)
    def inn(f, u):
        sc.frame_set(f); m_ = (world_bone('Woman_Rig', 'Head') + world_bone('Main_Rig', 'Head')) / 2
        return V((HX + 0.15, m_.y - 1.55, 1.62)), V((HX, 8.3, 1.85)).lerp(m_ + V((0, 0.8, 0.2)), 0.35), 24
    cam.track(24.30, 25.20, inn)
    sc.frame_set(F(25.6)); upd(); wh = world_bone('Woman_Rig', 'Head') + V((0, 0, 0.07))
    cam.shot(25.20, 26.40, wh + V((0.55, 0.85, -0.02)), wh + V((0.45, 0.70, -0.02)), wh + V((0, 0, -0.03)), wh, 50, 56)
    sc.frame_set(F(27.0)); upd(); wh = world_bone('Woman_Rig', 'Head'); mh = world_bone('Main_Rig', 'Head')
    mid = (wh + mh) / 2
    cam.shot(26.40, 28.00, V((HX + 0.05, mid.y + 1.75, 1.55)), V((HX + 0.05, mid.y + 1.45, 1.55)), mid + V((0, 0, 0.12)), mid + V((0, 0, 0.14)), 30, 33)

# ====================================================================== G: MRI (28.0-34.9) - doctor SECOND in scrubs points at the scan, MAIN reacts
MRI0, MRI1 = F(28.0), F(34.90) - 1
if run('G'):
    from char import append_char, add_ik, grip, key_pose, face_beats, blinks
    sroot, srig, sbody, scoll = append_char(SECOND, 'Second', C_CH, 'SECOND_ROOT')
    for pb_ in srig.pose.bones: pb_.rotation_mode = 'QUATERNION'; pb_.rotation_quaternion = (1, 0, 0, 0); pb_.location = (0, 0, 0)
    if srig.animation_data: srig.animation_data_clear()
    ST = add_ik(srig, C_CH, 'S')
    # scrubs: hoodie + joggers recoloured teal (shading kept from the original texture's luminance)
    TEAL = (0.10, 0.42, 0.42)
    for on in ('Second_Shirt', 'Second_Trousers'):
        o = bpy.data.objects.get(on)
        if not o: continue
        for sl in o.material_slots:
            m = sl.material; nt = m.node_tree; bsdf = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
            src_ = bsdf.inputs['Base Color'].links[0].from_socket if bsdf.inputs['Base Color'].is_linked else None
            bw = nt.nodes.new('ShaderNodeRGBToBW')
            if src_: nt.links.new(src_, bw.inputs[0])
            else: bw.inputs[0].default_value = bsdf.inputs['Base Color'].default_value
            mr = nt.nodes.new('ShaderNodeMath'); mr.operation = 'MULTIPLY'; mr.inputs[1].default_value = 2.4 if on == 'Second_Shirt' else 1.6
            nt.links.new(bw.outputs[0], mr.inputs[0])
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
            mx.inputs[7].default_value = (*TEAL, 1); nt.links.new(mr.outputs[0], mx.inputs[6])
            nt.links.new(mx.outputs[2], bsdf.inputs['Base Color'])
    TEXF = os.path.join(HERE, '..', 'tex', 'scan_found.png')
    for im in bpy.data.images:
        if im.name.startswith('scan_found') or im.filepath.endswith('scan_found.png'):
            if im.packed_file: im.unpack(method='REMOVE')
            im.filepath = os.path.abspath(TEXF); im.reload(); im.pack()
    S_ = Actor('Second_Rig', 'SECOND_ROOT')
    S_.key_root(1, FAR, 0)
    SPOS = V((202.02, 1.38, 0.0)); SYAW = 99
    hr = S_.hips_rest(); R = Matrix.Rotation(math.radians(SYAW), 3, 'Z')
    S_.key_root(F(30.40), SPOS - R @ V((hr.x, hr.y, 0.0)), SYAW)
    S_.key_root(MRI1 + 1, FAR, 0)
    interp_all(sroot, 'CONSTANT')
    # head/neck: looks at the screen, then turns to MAIN on "found one" (33.0)
    for f, yaw_, pit in ((F(30.4), 8, 4), (F(32.9), 8, 2), (F(33.2), -40, 0), (MRI1, -42, 0)):
        key_pose(srig, f, {'Neck': (pit * 0.4, yaw_ * 0.4, 0), 'Head': (pit * 0.6, yaw_ * 0.6, 0)})
    # left hand points at the tumour spot on the wall scan, 31.30-33.10, below shoulder height
    TIP = V((201.80, 2.22, 1.50))
    def s_left(f):
        sc.frame_set(f); sh = world_bone('Second_Rig', 'LeftArm')
        rest_ = sh + V((-0.02, 0.05, -0.58))
        u = ss((f - F(31.30)) / 20.0) * (1 - ss((f - F(33.10)) / 20.0))
        return rest_.lerp(sh + (TIP - sh).normalized() * 0.56, u)
    def s_pole(f):
        sc.frame_set(f); sh = world_bone('Second_Rig', 'LeftArm'); return sh + V((0.15, -0.35, -0.45))
    arm_track('S', 'Second_Rig', 'L', F(30.40), MRI1, s_left, s_pole, step=2) if False else None
    tn, pn = 'S_IKT_L', 'S_IKP_L'
    for f in range(F(30.40), MRI1 + 1, 2):
        key_target(tn, f, s_left(f)); key_target(pn, f, s_pole(f))
    tgt, po, ik, cr = ST['L']
    for f, v in ((F(30.40), 1.0), (MRI1, 1.0)):
        ik.influence = v; ik.keyframe_insert('influence', frame=f)
    grip(srig, F(30.4), 'L', 'relaxed'); grip(srig, F(31.5), 'L', 'point'); grip(srig, F(33.2), 'L', 'relaxed')
    grip(srig, F(30.4), 'R', 'relaxed')
    blinks(sbody, [F(t) for t in (30.9, 32.2, 33.6)]) if sbody.data.shape_keys else None
    # cameras: doctor + MAIN + scan (31.0-33.25) replaces the MAIN-only shot
    sc.frame_set(F(32.0)); upd()
    SH = world_bone('Second_Rig', 'Head'); MH2 = world_bone('Main_Rig', 'Head'); SCR = V((201.9, 2.33, 1.6))
    C3 = (SH + MH2 + SCR) / 3
    T2 = (SH + MH2) / 2 * 0.62 + SCR * 0.38 + V((0, 0, -0.05))
    cam.shot(31.00, 33.25, V((200.75, -0.75, 1.72)), V((200.95, -0.55, 1.70)), V((202.45, 1.75, 1.45)), V((202.45, 1.75, 1.47)), 24, 26)
    cam.shot(34.20, 34.90, V((201.70, 1.15, 1.62)), V((201.70, 0.95, 1.62)), SCR + V((-0.1, 0, 0.08)), SCR + V((-0.1, -0.3, 0.10)), 34, 32)

# ====================================================================== H: RECOVERY (34.90-46.50) - under the blanket, MAIN comes to her bedside and holds her hand
REC0, REC1 = F(34.90), F(46.50)
if run('H'):
    from char import grip, key_pose
    import bmesh
    MATT = 0.62
    hide(['Blanket'])
    wrig = bpy.data.objects['Woman_Rig']
    # her hands rest low on her body first (so the height field sees the torso, not the arms)
    sc.frame_set(F(36.0)); upd()
    sp1 = world_bone('Woman_Rig', 'Spine1'); hips = world_bone('Woman_Rig', 'Hips')
    # ---- height field of her body (arm vertices excluded) -> draped blanket from the chest down
    ARM = ('Arm', 'ForeArm', 'Hand', 'Shoulder', 'Head', 'Neck')
    dg = bpy.context.evaluated_depsgraph_get()
    X0, X1, Y0, Y1 = sp1.x - 0.02, 240.98, 0.36, 1.44
    NX, NY = 72, 44
    hf = [[MATT + 0.02 for _ in range(NY + 1)] for _ in range(NX + 1)]
    for on in ('Woman_Body', 'Woman_Shirt', 'Woman_Trousers', 'Woman_Footwear'):
        o = bpy.data.objects[on]; ev = o.evaluated_get(dg); me = ev.to_mesh()
        gid = {g.index: g.name for g in o.vertex_groups}
        armg = {i for i, n in gid.items() if any(k in n for k in ARM)}
        mw = o.matrix_world
        for v_src, v in zip(o.data.vertices, me.vertices):
            wsum = sum(g.weight for g in v_src.groups if g.group in armg)
            if wsum > 0.25: continue
            w = mw @ v.co
            if not (X0 - 0.05 <= w.x <= X1 and Y0 <= w.y <= Y1): continue
            i = round((w.x - X0) / (X1 - X0) * NX); j = round((w.y - Y0) / (Y1 - Y0) * NY)
            if 0 <= i <= NX and 0 <= j <= NY: hf[i][j] = max(hf[i][j], w.z + 0.022)
        ev.to_mesh_clear()
    # smooth (never below the body), drop over the bed sides and the foot end
    import copy
    raw = copy.deepcopy(hf)
    for it in range(5):
        h2 = copy.deepcopy(hf)
        for i in range(1, NX):
            for j in range(1, NY):
                nb = [hf[i + a][j + b] for a in (-1, 0, 1) for b in (-1, 0, 1)]
                h2[i][j] = max(sum(nb) / 9.0, raw[i][j])
        hf = h2
    bm = bmesh.new()
    verts = {}
    for i in range(NX + 1):
        for j in range(NY + 1):
            x = X0 + (X1 - X0) * i / NX; y = Y0 + (Y1 - Y0) * j / NY
            z = hf[i][j]
            over = max(0.0, 0.43 - y, y - 1.37); z -= min(0.30, over * 4.0)        # hangs over the mattress edges
            if x > 240.86: z -= min(0.30, (x - 240.86) * 2.5)
            verts[i, j] = bm.verts.new((x, y, z))
    for i in range(NX):
        for j in range(NY):
            bm.faces.new((verts[i, j], verts[i + 1, j], verts[i + 1, j + 1], verts[i, j + 1]))
    me = bpy.data.meshes.new('BlanketDrape'); bm.to_mesh(me); bm.free()
    bd = bpy.data.objects.new('BlanketDrape', me); C_PR.objects.link(bd)
    bd.data.materials.append(bpy.data.materials['BlanketM'])
    sol = bd.modifiers.new('Thick', 'SOLIDIFY'); sol.thickness = 0.012; sol.offset = 1.0
    bd.modifiers.new('Sub', 'SUBSURF').levels = 1
    for pg in me.polygons: pg.use_smooth = True
    # turned-down top hem (a lighter band at the chest edge)
    def drape_z(x, y):
        i = max(0, min(NX, round((x - X0) / (X1 - X0) * NX))); j = max(0, min(NY, round((y - Y0) / (Y1 - Y0) * NY)))
        return hf[i][j] + 0.012
    # ---- her arms on top of the blanket; left hand goes to the bed edge when MAIN takes it (37.45)
    for side in 'LR':
        clear_infl('Woman_Rig', side, REC0, REC1); key_infl('Woman_Rig', side, REC0 - 1, 0.0)
    RH = V((hips.x - 0.10, 0.80, 0.0)); RH.z = drape_z(RH.x, RH.y) + 0.035
    LH0 = V((hips.x - 0.12, 1.00, 0.0)); LH0.z = drape_z(LH0.x, LH0.y) + 0.035
    LH1 = V((hips.x - 0.26, 1.33, 0.93))
    HOLD0 = F(37.45)
    def w_left(f):
        u = ss((f - (HOLD0 - 20)) / 26.0)
        base = LH0.lerp(LH1, u)
        return base + V((0.0, 0.0, 0.015 * math.sin(f * 0.11) * u))
    arm_track('W', 'Woman_Rig', 'R', REC0, REC1, lambda f: RH, lambda f: V((sp1.x - 0.05, 0.30, MATT + 0.40)), step=40)
    arm_track('W', 'Woman_Rig', 'L', REC0, REC1, w_left, lambda f: V((sp1.x - 0.05, 1.50, MATT + 0.40)), step=2)
    grip(wrig, REC0, 'L', 'relaxed'); grip(wrig, REC0, 'R', 'relaxed'); grip(wrig, HOLD0, 'L', 'cup')
    # ---- MAIN: at the window (back to the room), turns at 36.35 when she wakes, two steps to the bedside, takes her hand
    mrig = bpy.data.objects['Main_Rig']
    MW = V((239.95, 2.02)); MB = V((239.78, 1.57))
    T0, T1 = F(36.35), F(37.20)
    M.walk(T0, T1, lambda f: MW.lerp(MB, ss((f - T0) / (T1 - T0))), lambda f: 90 - 180 * ss((f - T0) / 22.0), step_len=0.30, amp=16)
    hrM = M.hips_rest()
    def mroot_at(p, yaw):
        R = Matrix.Rotation(math.radians(yaw), 3, 'Z'); return V((p.x, p.y, 0.0)) - R @ V((hrM.x, hrM.y, 0.0))
    M.key_root(REC0, mroot_at(MW, 90), 90); M.key_root(T0 - 1, mroot_at(MW, 90), 90)
    M.key_root(T1 + 1, mroot_at(MB, -90), -90); M.key_root(REC1, mroot_at(MB, -90), -90)
    interp_all(bpy.data.objects['MAIN_ROOT.001'], 'CONSTANT')
    lean(M, HOLD0 - 30, REC1, 18, ramp=28)
    for side in 'LR':
        clear_infl('Main_Rig', side, REC0, REC1); key_infl('Main_Rig', side, REC0 - 1, 0.0)
    def m_right(f):
        sc.frame_set(f); h = world_bone('Woman_Rig', 'LeftHand')
        return h + V((0.02, 0.05, 0.04))
    def m_pole(f):
        sc.frame_set(f); sh = world_bone('Main_Rig', 'RightArm'); return sh + V((-0.30, 0.25, -0.45))
    arm_track('M', 'Main_Rig', 'R', HOLD0 - 12, REC1, m_right, m_pole, step=2)
    grip(mrig, HOLD0 - 12, 'R', 'open'); grip(mrig, HOLD0 + 4, 'R', 'cup')
    # his left hand rests on the bed rail
    arm_track('M', 'Main_Rig', 'L', HOLD0, REC1, lambda f: V((240.18, 1.42, 0.86)), lambda f: V((240.45, 1.95, 0.55)), step=60)
    # head looks: window, then her
    # ---- the quote, close on her face (40.38-43.05)
    sc.frame_set(F(41.0)); upd(); face = world_bone('Woman_Rig', 'Head') + V((0.06, 0.0, 0.08))
    QCAM0 = face + V((0.42, -0.58, 0.48)); QCAM1 = face + V((0.36, -0.50, 0.42))
    for k, (nm, dz) in enumerate((('Quote0', 0.17), ('Quote1', 0.12), ('Quote2', 0.06))):
        q = bpy.data.objects[nm]; q.data.size = 0.042 if k < 2 else 0.05
        clear_keys(q, 1, 99999, lambda fc: fc.data_path == 'location')
        loc = face + V((-0.22, 0.0, dz + 0.02))
        q.location = loc; q.keyframe_insert('location', frame=1)
        d = (QCAM0 - loc); q.rotation_mode = 'QUATERNION'; q.rotation_quaternion = d.to_track_quat('Z', 'Y')
    # ---- cameras
    sc.frame_set(F(35.5)); upd(); mh0 = world_bone('Main_Rig', 'Head'); wf = world_bone('Woman_Rig', 'Head') + V((0.05, 0, 0.06))
    cam.shot(34.90, 36.00, V((241.55, -0.55, 1.75)), V((241.40, -0.35, 1.70)), (mh0 + wf) / 2 + V((0, 0, -0.25)), (mh0 + wf) / 2 + V((0, 0, -0.22)), 26, 27)
    cam.shot(36.00, 37.40, wf + V((0.50, -0.62, 0.48)), wf + V((0.44, -0.55, 0.43)), wf + V((0.04, 0, 0)), wf + V((0.04, 0, 0.01)), 44, 48)
    sc.frame_set(F(38.2)); upd(); mh1 = world_bone('Main_Rig', 'Head'); hh = world_bone('Woman_Rig', 'LeftHand')
    two = (mh1 + wf) / 2 * 0.7 + hh * 0.3
    cam.shot(37.40, 39.40, V((241.15, -0.25, 1.55)), V((241.00, -0.10, 1.52)), two, two + V((0, 0, 0.02)), 28, 30)
    cam.shot(39.40, 40.35, wf + V((0.34, -0.52, 0.36)), wf + V((0.30, -0.46, 0.32)), wf, wf, 52, 56)
    qa = (face + V((-0.12, 0, 0.06)))
    cam.shot(40.35, 43.05, QCAM0, QCAM1, qa, qa + V((0.01, 0, 0)), 34, 37)
    cam.shot(43.05, 44.30, V((240.95, -0.05, 1.42)), V((240.80, 0.05, 1.40)), two, two + V((0, 0, 0.01)), 30, 32)
    endA = (mh1 * 0.5 + wf * 0.5) + V((0, 0, -0.10))
    cam.shot(44.30, 46.50, V((241.50, 0.30, 1.68)), V((241.10, 0.48, 1.58)), endA + V((0, 0, 0.08)), endA + V((-0.04, 0.02, 0.08)), 24, 27, last=True)

# ====================================================================== finalize: constraint influences are steps
for rn in ('Woman_Rig', 'Main_Rig', 'Older_Rig', 'Second_Rig'):
    r = bpy.data.objects.get(rn)
    if not r: continue
    for fc in fcurves(r):
        if 'constraints' in fc.data_path and fc.data_path.endswith('influence'):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
if not NOSAVE:
    cam.linear()
    bpy.ops.wm.save_mainfile()
print('PATCH5 DONE', ONLY)
