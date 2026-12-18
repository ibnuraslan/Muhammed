"""Characters in the shots: Harold (owner) + Benny (developer). Root paths at measured walk speeds, NLA strips,
face beats on the VO words, blinks, cheque + box props.  blender -b env.blend --python 07_chars.py -- OUT.blend"""
import bpy, sys, os, math, json
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from lib_anim import *
from lib_char import *
OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
HERE = os.path.dirname(os.path.abspath(__file__))
CAST = os.path.join(HERE, '..', '..', 'characters', 'cast', 'rigged')
C_CH = coll('CHARS')
FZ = 0.646
CFG = json.load(open(os.path.join(HERE, 'chars.json')))

def ends(act):
    a = bpy.data.actions[act]; return a.frame_range[0], a.frame_range[1]

def walk_segment(track, name, f0, f1, speed_cycle, blend=8):
    a0, a1 = ends(name + '_walk')
    return strip(track, name + '_walk', f0, f1, blend_in=blend, blend_out=blend)

# ======================================================================== BENNY
B = CFG['dev']; DN = B['name']
broot, brig, bbody = append_char(B['blend'], DN, C_CH, B.get('rest_yaw', 0.0), B.get('actions'))
if B.get('jacket'):
    from jacket import make_jacket
    make_jacket(DN)
VB = B['speed']
x_arrive = 7.6; f_arrive = 250
x0 = x_arrive + VB * (f_arrive - 1) / 60.0
root_keys(broot, [(1, x0, -0.05, -90), (f_arrive, x_arrive, -0.05, -90), (256, x_arrive, -0.05, -90), (276, x_arrive - 0.35, -0.05, -80), (528, x_arrive - 0.35, -0.05, -80),   # cheated 25 deg open to the porch-side camera
                  (556, x_arrive - 0.3, -0.05, 90), (566, x_arrive - 0.2, -0.05, 90),
                  (800, x_arrive - 0.2 + VB * (800 - 566) / 60.0, -0.05, 90)],
          interp={1: 'LINEAR', 566: 'LINEAR', 250: 'BEZIER'})
for fc in iter_fcurves(broot.animation_data.action):   # constant walk speed segments
    for kp in fc.keyframe_points:
        if int(round(kp.co.x)) in (1, 566): kp.interpolation = 'LINEAR'
tb = nla_track(brig, 'base')
strip(tb, DN + '_walk', 1, f_arrive + 6, blend_out=10)
o0 = B['offer_start']
strip(nla_track(brig, 'b2'), DN + '_idle', f_arrive - 4, o0 + 2, blend_in=10, blend_out=8)
strip(nla_track(brig, 'b2s'), DN + '_walk', 254, 280, blend_in=4, blend_out=6)   # the step toward the owner
strip(nla_track(brig, 'b3'), DN + '_offer', o0, None, repeat=1.0, blend_in=8, hold='HOLD_FORWARD')
sd0 = B['drop_start']
strip(nla_track(brig, 'b4'), DN + '_offer_drop', sd0, None, repeat=1.0, blend_in=6, hold='HOLD_FORWARD')
# turn + walk away (track above everything)
strip(nla_track(brig, 'b5'), DN + '_idle', 526, 568, blend_in=10, blend_out=6)
strip(nla_track(brig, 'b6'), DN + '_walk', 562, 800, blend_in=8)
key_hide(broot, 1, False)
for o in [broot] + list(broot.children_recursive):
    key_hide(o, 1, False); key_hide(o, 640, True)
    for fc in iter_fcurves(o.animation_data.action):
        if 'hide' in fc.data_path:
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
if B.get('briefcase'):
    bc, bobjs = copy_asset('BRIEFCASE', 'DevBriefcase', C_CH)
    if bc:
        cl = bc.constraints.new('COPY_LOCATION'); cl.target = brig; cl.subtarget = 'mixamorig:LeftHand'; cl.head_tail = 1.0
        cl.use_offset = True; bc.location = (0, 0, -0.40)
        cr = bc.constraints.new('COPY_ROTATION'); cr.target = broot; cr.use_x = False; cr.use_y = False; cr.mix_mode = 'ADD'
        bc.rotation_euler = (0, 0, math.radians(-90))
        for o in [bc] + list(bobjs.values()):
            key_hide(o, 1, False); key_hide(o, 640, True)
            for fc in iter_fcurves(o.animation_data.action):
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
# remove the face actions the rig carries; we key our own beats
if bbody.data.shape_keys.animation_data: bbody.data.shape_keys.animation_data.action = None
face_beats(bbody, [(10, 'content', 10), (186, 'friendly', 10), (204, 'sell', 8), (264, 'sell', 6), (300, 'friendly', 12),
                   (378, 'friendly', 8), (478, 'disappointed', 10), (530, 'suspicious', 12), (554, 'annoyed', 12)], 820)
blinks(bbody, auto_blinks([200, 310, 420, 480, 530, 560], 1, 800, seed=3))

# cheque: a 0.20 x 0.09 m card held between thumb and index of R_Hand (offset from chars.json, tuned on renders)
img = bpy.data.images.load(os.path.join(HERE, '..', 'tex', 'cheque_v102.png')); img.pack()
cm = bpy.data.materials.new('MAT_cheque'); cm.use_nodes = True; nt = cm.node_tree
ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = img
nt.links.new(ti.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color']); nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.5
# double-sided card (front texture readable from both sides), 0.20 x 0.09 m, local X = long side, local Z = card normal
import bmesh as _bm
me_ = bpy.data.meshes.new('Cheque'); bm_ = _bm.new()
uv = bm_.loops.layers.uv.new('UVMap')
def quad(z, flip):
    vs = [bm_.verts.new((x, y, z)) for x, y in ((-0.1, -0.045), (0.1, -0.045), (0.1, 0.045), (-0.1, 0.045))]
    f = bm_.faces.new(vs if not flip else vs[::-1])
    for l in f.loops:
        u = (l.vert.co.x + 0.1) / 0.2; v = (l.vert.co.y + 0.045) / 0.09
        l[uv].uv = ((1 - u) if flip else u, v)
quad(0.0006, False); quad(-0.0006, True)
bm_.to_mesh(me_); bm_.free()
ch = bpy.data.objects.new('Cheque', me_); C_CH.objects.link(ch); me_.materials.append(cm)
# place it in the grip at a reference frame of the held offer, then bone-parent (follows the hand afterwards)
FREF = B['offer_start'] + 60
sc.frame_set(FREF); bpy.context.view_layer.update()
pb = brig.pose.bones; MW = brig.matrix_world
def wp(b, tail=False): return MW @ (pb[b].tail if tail else pb[b].head)
BN = B['bones']; T = wp(BN['thumb3'], True); I1 = wp(BN['index1']); I3 = wp(BN['index3'], True); I2 = wp(BN['index2'])
G = (T + I2) / 2
fwd = (I3 - I1); fwd.z = 0; fwd.normalize()
up = Vector((0, 0, 1)); nrm = fwd.cross(up).normalized()
cen = G + fwd * 0.075 + up * 0.01
M = Matrix((list(fwd) + [0], list(up) + [0], list(nrm) + [0], [0, 0, 0, 1])).transposed()   # columns: X=fwd, Y=up, Z=normal
M.translation = cen
ch.parent = brig; ch.parent_type = 'BONE'; ch.parent_bone = B['hand_bone']
ch.matrix_world = M
print('CHEQUE grip', [round(x, 3) for x in G], 'thumb-index gap %.3f' % (T - I2).length)
key_hide(ch, 1, True); key_hide(ch, B['cheque_on'], False); key_hide(ch, 640, True)

# ======================================================================== HAROLD
H = CFG.get('owner'); ON = H['name'] if H else None
if H and os.path.exists(H['blend']):
    hroot, hrig, hbody = append_char(H['blend'], ON, C_CH, H.get('rest_yaw', 0.0), H.get('actions'))
    VH = H['speed']
    th = nla_track(hrig, 'base')
    R = []          # root keys
    # S1-S2: inside -> out onto the porch (door at x=4.2), 1.14 m/s, stop at x=5.35 facing +X
    x_stop = 5.35; f_stop = 286; xa = x_stop - VH * (f_stop - 186) / 60.0
    R += [(1, xa, 0.0, 90, FZ), (186, xa, 0.0, 90, FZ), (f_stop, x_stop, 0.0, 90, FZ), (306, x_stop, 0.0, 45, FZ), (620, x_stop, 0.0, 45, FZ),
          (640, x_stop, 0.0, 90, FZ), (1060, x_stop, 0.0, 90, FZ)]   # 286-620 cheated 25 deg open to the porch-side camera
    strip(th, ON + '_idle', 1, 192, blend_out=8)
    strip(nla_track(hrig, 'h2'), ON + '_walk', 186, f_stop + 6, blend_in=8, blend_out=10)
    strip(nla_track(hrig, 'h3'), ON + '_idle', f_stop - 4, 441, blend_in=10, blend_out=6)
    strip(nla_track(hrig, 'h4'), ON + '_refuse', 428, None, repeat=1.0, blend_in=6, blend_out=12,
          a0=bpy.data.actions[ON + '_refuse'].frame_range[0] + 40)   # skip its own shake (overlay does it): arms cross ~f508, ends 568
    strip(nla_track(hrig, 'h5'), ON + '_idle', 556, 1061, blend_in=14)
    # clear head shake overlay (director): 3 shakes +-30 deg, ~6 f per swing, starting on "refused" (f444)
    sh = bpy.data.actions.new(ON + '_shake'); sh.use_fake_user = True
    hrig.animation_data.action = sh
    yaws = [(0, 0), (5, 28), (11, -30), (17, 30), (23, -26), (29, 14), (35, 0)]
    for bn, share in (('mixamorig:Head', 0.6), ('mixamorig:Neck', 0.4)):
        pbn = hrig.pose.bones[bn]; pbn.rotation_mode = 'QUATERNION'
        for f, yv in yaws:
            from mathutils import Quaternion
            pbn.rotation_quaternion = Quaternion((0, 1, 0), math.radians(yv * share))
            pbn.keyframe_insert('rotation_quaternion', frame=f + 1)
    hrig.animation_data.action = None
    st_ = strip(nla_track(hrig, 'h4s'), sh, 440, None, repeat=1.0, blend='COMBINE')
    # S7: walking through the tunnel (x 31.2 -> 29.0 by 1170 ...), floor z=0.25, facing -X (yaw -90)
    ft0, ft1 = 1060, 1189
    R += [(ft0 + 1, 31.4, 0.25, -90, 0.25), (ft1, 31.4 - VH * (ft1 - ft0 - 1) / 60.0, 0.25, -90, 0.25)]
    strip(nla_track(hrig, 'h6'), ON + '_walk', ft0 + 1, ft1 + 1, blend_in=0)
    # S8: out of the inner mouth (x=15.2) into the yard, stop at x=11.1, pride; S9 looks back at the cars
    fy0 = 1190; xs = 14.4; fy1 = fy0 + int(round((xs - 11.1) / VH * 60.0))
    R += [(fy0, xs, 0.25, -90, 0.0), (fy1, 11.1, 0.0, -90, 0.0), (1414, 11.1, 0.0, -90, 0.0),
          (1415, 11.4, 9.0, -80, 0.0), (1646, 11.4, 9.0, -80, 0.0)]   # S10: by the fence, busy road behind (cut on the whip)
    strip(nla_track(hrig, 'h7'), ON + '_walk', fy0, fy1 + 6, blend_out=10)
    strip(nla_track(hrig, 'h8'), ON + '_idle', fy1 - 4, 1395, blend_in=10, blend_out=8)
    strip(nla_track(hrig, 'h9'), ON + '_look_back', 1392, 1480, blend_in=8, blend_out=12, a0=1, a1=88)
    strip(nla_track(hrig, 'h10'), ON + '_idle', 1470, 1647, blend_in=12)
    # S11 kitchen: standing at the table corner, facing the camera corner (yaw toward (0.9, 3.9))
    KP = H['kitchen_pos']; kyaw = yaw_to(KP, (0.9, 3.9))
    R += [(1647, KP[0], KP[1], kyaw, FZ), (2024, KP[0], KP[1], kyaw, FZ), (2040, KP[0], KP[1], -90, FZ)]
    strip(nla_track(hrig, 'h11'), ON + '_idle', 1647, 2062, blend_in=0, blend_out=8)
    # S12: turn to the box (2024-2040), arms into the carry pose (2030-2046), lift 2046-2054, walk out 2058-2200
    door = (4.2, 0.0); dyaw = yaw_to(KP, door)
    R += [(2054, KP[0], KP[1], -90, FZ), (2062, KP[0], KP[1], dyaw, FZ)]
    VW = VH; fw0 = 2062; fw1 = 2200
    dd = VW * (fw1 - fw0) / 60.0; dvec = Vector((door[0] - KP[0], door[1] - KP[1], 0)); dl = dvec.length; dvec.normalize()
    end = Vector((KP[0], KP[1], 0)) + dvec * min(dd, dl)
    R += [(fw1, end.x, end.y, dyaw, FZ)]
    strip(nla_track(hrig, 'h12'), ON + '_walk', fw0 - 4, fw1 + 1, blend_in=8)
    carry = ON + '_carry_box_arms' if (ON + '_carry_box_arms') in bpy.data.actions else ON + '_carry_box'
    strip(nla_track(hrig, 'h12b'), carry, 2030, fw1 + 1, blend_in=14)
    # S13-S14: outer lot by the hatchback, facing south; the look-back turns him west to the house
    OL = H['lot_pos']
    R += [(2201, OL[0], OL[1], 0, 0.0), (2574, OL[0], OL[1], 0, 0.0)]
    strip(nla_track(hrig, 'h13'), ON + '_idle', 2201, 2268, blend_in=0, blend_out=10)
    strip(nla_track(hrig, 'h14'), ON + '_look_back', 2262, None, repeat=1.0, blend_in=12, hold='HOLD_FORWARD')
    root_keys(hroot, [(f, x, y, yaw, z) for f, x, y, yaw, z in R])
    # hidden while off camera (render time): inside before 186, S5 time-lapse, cutaway crane work
    for o in [hroot] + list(hroot.children_recursive):
        for f, h in ((1, True), (186, False), (640, True), (796, False), (905, True), (1060, False)):
            key_hide(o, f, h)
        for fc in iter_fcurves(o.animation_data.action):
            if 'hide' in fc.data_path:
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    for fc in iter_fcurves(hroot.animation_data.action):
        for kp in fc.keyframe_points:
            f = int(round(kp.co.x))
            kp.interpolation = 'CONSTANT' if f in (1060, 1189, 1414, 1646, 2200) else 'LINEAR'
    if hbody.data.shape_keys.animation_data: hbody.data.shape_keys.animation_data.action = None
    face_beats(hbody, [(10, 'content', 12), (205, 'neutral', 8), (210, 'surprise', 5), (266, 'surprise', 4), (300, 'neutral', 10),
                       (378, 'suspicious', 10), (398, 'surprise', 4), (414, 'suspicious', 8), (436, 'stubborn', 5), (498, 'stubborn', 6), (600, 'smug', 14), (850, 'proud', 12),
                       (1066, 'content', 12), (1095, 'proud', 10), (1226, 'content', 12), (1269, 'proud', 10), (1297, 'smug', 10),
                       (1340, 'proud', 14), (1371, 'surprise', 5), (1417, 'annoyed', 12), (1485, 'annoyed', 12), (1518, 'angry', 8),
                       (1560, 'annoyed', 10), (1608, 'tired', 20), (1660, 'tired', 10), (1738, 'surprise', 5), (1790, 'annoyed', 10),
                       (1819, 'angry', 6), (1850, 'annoyed', 12), (1890, 'sad', 30), (2015, 'sigh', 14), (2060, 'sad', 20),
                       (2174, 'sad', 20), (2270, 'sad', 14), (2313, 'regret', 20), (2382, 'regret', 30), (2455, 'regret', 10),
                       (2501, 'sad', 24)], 2574)
    blinks(hbody, auto_blinks([230, 330, 400, 441, 500, 540, 610, 1080, 1130, 1230, 1305, 1398, 1440, 1500, 1560, (1608, 's'),
                               1660, 1740, 1830, 1900, 1990, (2099, 's'), 2180, 2268, (2340, 's'), 2385, 2440, (2501, 's')],
                              1, 2574, seed=5))
    # box: on the table under his palms; child of the right hand from the lift (2048) to the walk-out end
    box = [o for o in bpy.data.objects if o.name.startswith('K_box') and o.type == 'EMPTY']
    if box:
        bx = box[0]
        sc.frame_set(2046); bpy.context.view_layer.update()
        pb = hrig.pose.bones; MW = hrig.matrix_world
        mid = (MW @ pb['mixamorig:LeftHand'].head + MW @ pb['mixamorig:RightHand'].head) / 2
        top = FZ + 0.85
        bx.location = (mid.x, mid.y, top); bx.rotation_euler = (0, 0, math.radians(90))
        key_hide(bx, 1, True); key_hide(bx, 1890, False); key_hide(bx, 2201, True)
        bpy.context.view_layer.update()
        # carried between the palms: location = midpoint of both hands (two Copy Location, 1.0 then 0.5),
        # lifted smoothly 2046-2054; world yaw keyed to follow his turn toward the door (2054-2062)
        c1 = bx.constraints.new('COPY_LOCATION'); c1.target = hrig; c1.subtarget = 'mixamorig:RightHand'; c1.head_tail = 0.6
        c2 = bx.constraints.new('COPY_LOCATION'); c2.target = hrig; c2.subtarget = 'mixamorig:LeftHand'; c2.head_tail = 0.6
        for c_, full in ((c1, 1.0), (c2, 0.5)):
            for f_, v_ in ((2045, 0.0), (2054, full)):
                c_.influence = v_; c_.keyframe_insert('influence', frame=f_)
        zt = top + 0.17 * 0.94
        bx.location = (mid.x, mid.y, zt)
        def yaw_at(f_):
            sc.frame_set(f_); return hroot.rotation_euler.z
        for f_ in (2054, 2058, 2062):
            bx.rotation_euler = (0, 0, math.radians(90) + (yaw_at(f_) - yaw_at(2054))); bx.keyframe_insert('rotation_euler', frame=f_)
        bx.scale = (0.94, 0.94, 0.94)
        for o in [bx] + list(bx.children_recursive):
            if o is not bx: key_hide(o, 1, True); key_hide(o, 1890, False); key_hide(o, 2201, True)
        print('BOX at', [round(v, 2) for v in mid])
    # hatchback parked on the outer lot (S13), trunk side toward him
    hb_root, _ = copy_asset('CAR_HATCH', 'LotCar', C_CH)
    if hb_root: hb_root.location = (H['lot_pos'][0] + 3.2, H['lot_pos'][1] + 1.0, 0); hb_root.rotation_euler = (0, 0, math.radians(180))

# hair: the rigs' hair is solid curl geometry; texture-driven metallic + full normal strength gave dark spiky streaks
# at preview spp (director, act1 review). Dielectric, softer roughness, light sheen, gentler normals, lifted value.
def soft_hair(name):
    m = bpy.data.materials.get(name)
    if not m or not m.use_nodes: return
    nt = m.node_tree; P = nt.nodes.get('Principled BSDF')
    if P is None: return
    for sock, val in (('Metallic', 0.0), ('Roughness', 0.62)):
        for l in list(P.inputs[sock].links): nt.links.remove(l)
        P.inputs[sock].default_value = val
    P.inputs['Sheen Weight'].default_value = 0.35; P.inputs['Sheen Roughness'].default_value = 0.5
    P.inputs['Specular IOR Level'].default_value = 0.35
    nm = next((n for n in nt.nodes if n.type == 'NORMAL_MAP'), None)
    if nm:
        for l in list(nm.inputs['Strength'].links): nt.links.remove(l)
        nm.inputs['Strength'].default_value = 0.35
    tex = nt.nodes.get('TEX_color')
    if tex:
        hsv = nt.nodes.new('ShaderNodeHueSaturation'); hsv.inputs['Value'].default_value = 1.18
        nt.links.new(tex.outputs['Color'], hsv.inputs['Color']); nt.links.new(hsv.outputs['Color'], P.inputs['Base Color'])
for _hn in (ON + '_Hair', DN + '_Hair'): soft_hair(_hn)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('CHARS_OK')
