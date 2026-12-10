"""Rescuer acting + hand-held props (putty/mold, tweezers+pin, printed tip, glue syringe), CAD screen, printer growth, UV cure.
blender -b anim.blend --python 05_rescuer.py -- out.blend"""
import bpy, bmesh, sys, math, os
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
OUT = sys.argv[sys.argv.index("--") + 1]
PIPE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../pipeline"))
exec(open(os.path.join(PIPE, "anim_lib.py")).read())
exec(open(os.path.join(PIPE, "hand_poses.py")).read())
sc = bpy.context.scene; D = bpy.data.objects
FZ = 1.0; TZ = FZ + 0.88
ground_z = lambda x, y: FZ                         # clinic floor for key_foot
rig = D["Eagle"]; HBR = rig.data.bones["head"].matrix_local.inverted()
def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
def link(o, c):
    for uc in list(o.users_collection): uc.objects.unlink(o)
    col(c).objects.link(o); return o
def headM(f):
    sc.frame_set(int(f)); return rig.matrix_world @ rig.pose.bones["head"].matrix @ HBR   # maps head-REST coords -> world
def mat(name, color, rough=0.5, metal=0.0, sss=0.0, emit=None, ew=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = color; p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    p.inputs["Subsurface Weight"].default_value = sss
    if emit: p.inputs["Emission Color"].default_value = emit; p.inputs["Emission Strength"].default_value = ew
    return m
def key_vis(o, f, visible):
    o.hide_render = not visible; o.hide_viewport = not visible
    o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
def keyM(o, f, M):
    o.matrix_world = M; o.keyframe_insert("location", frame=f); o.rotation_mode = 'QUATERNION'; o.keyframe_insert("rotation_quaternion", frame=f)
def follow(o, getM, f0, f1, off, step=2):
    for f in list(range(f0, f1, step)) + [f1]: keyM(o, f, getM(f) @ off)

# ------------------------------------------------------------------ rescuer rig + IK
RR = D["Rescuer"]
Rg = make_human_ctrl(RR)
add_hand_limits(RR)
H = Human(Rg)
for s in "LR":   # MPFB rest elbow ~46 deg: let the arm open fully (LESSONS: mannequin arms)
    pb = RR.pose.bones["lowerarm01." + s]; pb.use_ik_limit_x = True; pb.ik_min_x = 0.0; pb.ik_max_x = math.radians(145)
ROOT = Vector((-0.12, 7.62, 0))
def stand(f, lean=12.0, yaw=0.0, dx=0.0, dy=0.0, head=(18.0, 0.0), twist=0.0, crouch=0.04):
    p = ROOT + Vector((dx, dy, 0)); p.z = FZ + H.root_head.z - crouch
    H.key_root(f, p, yaw=yaw, flex=lean * 0.4)
    H.key_spine(f, flex=lean, twist=twist, head=head)
    for s in "LR": H.key_foot(s, f, H.foot_xy(s, ROOT + Vector((dx, dy, 0)), yaw), yaw)
def hand(s, f, palm, normal, fdir, pose=None):
    place_hand(RR, s, f, Vector(palm), Vector(normal), Vector(fdir))
    if pose: apply_pose(RR, s, pose, f)
def pinch_pt(f, s_="R"):
    sc.frame_set(int(f)); M = RR.matrix_world
    return (M @ RR.pose.bones["finger1-3." + s_].tail + M @ RR.pose.bones["finger2-3." + s_].tail) / 2
def reach_pinch(f, target, palm_n, finger_d, pose="pinch", s_="R"):
    """place the hand so the thumb-index pinch point lands exactly on `target` (world)"""
    target = Vector(target)
    place_hand(RR, s_, f, target - Vector(finger_d).normalized() * 0.07, Vector(palm_n), Vector(finger_d))
    apply_pose(RR, s_, pose, f)
    pb = RR.pose.bones["IK_hand." + s_]; Rl = RR.data.bones["IK_hand." + s_].matrix_local.to_3x3().inverted()
    for _ in range(10):
        e = target - pinch_pt(f, s_)
        pb.location = pb.location + Rl @ (RR.matrix_world.inverted().to_3x3() @ e)
        pb.keyframe_insert("location", frame=f, group=pb.name)
    err = (target - pinch_pt(f, s_)).length
    print("REACH", f, round(err * 1000, 1), "mm")
    return err
def towel_top(x, y):
    dg = bpy.context.evaluated_depsgraph_get(); tw = D["Towel"]
    hit, loc, *_ = sc.ray_cast(dg, Vector((x, y, 3.5)), Vector((0, 0, -1)))
    return loc.z if hit else TZ + 0.12

# ------------------------------------------------------------------ props in head-rest space
# putty mold: blob around the stump front with the stump boolean'ed out (the cavity = the mold)
st = D["Beak_stump"]
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1); pu = bpy.context.object; pu.name = "Putty"
for v in pu.data.vertices: v.co = Vector((v.co.x * 0.024, v.co.y * 0.020, v.co.z * 0.027)) + Vector((0, -0.466, 0.066))
txp = bpy.data.textures.new("puttylump", 'CLOUDS'); txp.noise_scale = 0.01
dp = pu.modifiers.new("Lumps", 'DISPLACE'); dp.texture = txp; dp.strength = 0.004; dp.texture_coords = 'OBJECT'
bpy.context.view_layer.objects.active = pu; bpy.ops.object.modifier_apply(modifier="Lumps")
stc = st.copy(); stc.data = st.data.copy(); stc.modifiers.clear(); stc.parent = None; stc.matrix_world = Matrix.Identity(4); sc.collection.objects.link(stc)
bo = pu.modifiers.new("Cavity", 'BOOLEAN'); bo.object = stc; bo.operation = 'DIFFERENCE'; bo.solver = 'EXACT'
bpy.ops.object.modifier_apply(modifier="Cavity"); bpy.data.objects.remove(stc)
bpy.ops.object.shade_smooth()
mp = mat("Putty_violet", (0.50, 0.10, 0.42, 1), 0.5)
# laser band (red emission) driven by a keyed value along the putty's local X
nt = mp.node_tree; pp = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
val = nt.nodes.new("ShaderNodeValue"); val.name = "LaserPos"; val.outputs[0].default_value = -1.0
sub = nt.nodes.new("ShaderNodeMath"); sub.operation = 'SUBTRACT'; nt.links.new(sp.outputs[1], sub.inputs[0]); nt.links.new(val.outputs[0], sub.inputs[1])
ab = nt.nodes.new("ShaderNodeMath"); ab.operation = 'ABSOLUTE'; nt.links.new(sub.outputs[0], ab.inputs[0])
lt = nt.nodes.new("ShaderNodeMath"); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.0012; nt.links.new(ab.outputs[0], lt.inputs[0])
ms = nt.nodes.new("ShaderNodeMath"); ms.operation = 'MULTIPLY'; ms.inputs[1].default_value = 25.0; nt.links.new(lt.outputs[0], ms.inputs[0])
pp.inputs["Emission Color"].default_value = (1.0, 0.05, 0.02, 1); nt.links.new(ms.outputs[0], pp.inputs["Emission Strength"])
pu.data.materials.clear(); pu.data.materials.append(mp)
for poly in pu.data.polygons: poly.material_index = 0
link(pu, "Props")
# re-centre the putty object at its own centre (so a hand can carry it); keep rest-space placement in the offset
c = Vector(np.mean([v.co[:] for v in pu.data.vertices], 0)); pu.data.transform(Matrix.Translation(-c)); PU_OFF = Matrix.Translation(c)

# steel pin (2.2 mm x 22 mm) along the beak axis (local Y), sitting in the stump front
bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.0011, depth=0.022); pin = bpy.context.object; pin.name = "Steel_pin"
pin.data.transform(Euler((math.radians(90), 0, 0)).to_matrix().to_4x4()); bpy.ops.object.shade_smooth()
pin.data.materials.append(mat("Steel_polished", (0.85, 0.86, 0.88, 1), 0.12, 1.0)); link(pin, "Props")
AX = (Vector((0, -1, -0.35))).normalized()          # beak axis (toward the tip) in head-rest space
PIN_SEAT = Vector((0, -0.492, 0.074))              # half the pin buried in the stump
def pin_rest(seat):  # rest-space matrix with local Y along AX (pin points forward)
    q = AX.to_track_quat('Y', 'Z'); return Matrix.Translation(seat) @ q.to_matrix().to_4x4()
# tweezers: two tapered steel blades joined at the back (pencil hold), 11 cm
bm = bmesh.new()
for sx in (-1, 1):
    pts = [(0.0, 0.0), (0.0035, 0.03), (0.0028, 0.08), (0.0008, 0.11)]
    prev = None
    for i, (dx, y) in enumerate(pts):
        w = 0.0025 if i < 3 else 0.0012
        vs = [bm.verts.new((sx * dx + sx * a * 0.0004, y, b * w)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        if prev:
            for k in range(4): bm.faces.new((prev[k], prev[(k + 1) % 4], vs[(k + 1) % 4], vs[k]))
        else: bm.faces.new(vs[::-1])
        prev = vs
    bm.faces.new(prev)
tme = bpy.data.meshes.new("Tweezers"); bm.to_mesh(tme); bm.free()
twz = bpy.data.objects.new("Tweezers", tme); twz.data.materials.append(bpy.data.materials["Steel_polished"]); link(twz, "Props")
bv = twz.modifiers.new("Bevel", 'BEVEL'); bv.width = 0.0005; bv.segments = 2
# printed tip = Beak_tip mesh (already PLA material); glue syringe from the Toucan set
tip = D["Beak_tip"]; syr = D["Glue_syringe"]

# ------------------------------------------------------------------ timeline
F_TP = 655
B3, B4, B5, B6, B7, B8 = 594, 819, 1044, 1269, 1518, 1843
key_vis(pu, 1, False); key_vis(pu, F_TP, True)
# putty sits on the stump from F_TP to the peel (B4+30)
F_PEEL = B4 + 36
follow(pu, headM, F_TP, F_PEEL - 6, PU_OFF, step=4)
# pin hidden until B6; tweezers lie on the table, picked during B5 (off camera)
key_vis(pin, 1, False); key_vis(twz, 1, False); key_vis(twz, F_TP, True)
def tw_rot(d):
    y_ = Vector(d).normalized(); x_ = y_.cross(Vector((0, 0, 1))).normalized(); z_ = x_.cross(y_)
    return Matrix((x_, y_, z_)).transposed().to_4x4()
sc.frame_set(1330); _Hm = rig.matrix_world @ rig.pose.bones["head"].matrix @ HBR
AXW0 = (_Hm.to_3x3() @ Vector((0, -1, -0.35)).normalized()).normalized()      # beak axis (forward) in world at the pin beat
TW_DIR0 = Vector((-AXW0.x, -AXW0.y, 0)).normalized()                           # tweezers point back into the stump
TW_TABLE = Matrix.Translation(Vector((-0.58, 7.22, TZ + 0.0035))) @ tw_rot(TW_DIR0)
keyM(twz, F_TP, TW_TABLE)
key_vis(tip, 1, False)

# ---------------- body: standing behind the table, leaning in to work
for f, kw in ((F_TP, dict(lean=10, head=(16, -8))), (700, dict(lean=16, head=(22, -10))), (790, dict(lean=18, head=(24, -12))),
              (860, dict(lean=12, head=(10, -16), twist=-6)), (980, dict(lean=12, head=(12, -10), twist=-4)),
              (1040, dict(lean=10, head=(14, -6))), (1150, dict(lean=8, head=(10, 4))), (1262, dict(lean=12, head=(14, -6))), (1290, dict(lean=30, head=(10, -12), dx=-0.18, dy=-0.05)),
              (1400, dict(lean=30, head=(10, -12), dx=-0.18, dy=-0.05)), (1518, dict(lean=30, head=(10, -12), dx=-0.18, dy=-0.05)), (1640, dict(lean=30, head=(10, -12), dx=-0.18, dy=-0.05)), (1675, dict(lean=30, head=(8, -14), dx=-0.18, dy=-0.05)), (1770, dict(lean=30, head=(8, -14), dx=-0.18, dy=-0.05)), (1805, dict(lean=18, head=(24, -12))),
              (1843, dict(lean=14, head=(18, -6))), (1900, dict(lean=4, head=(6, 0), dy=0.12)), (1960, dict(lean=2, head=(-2, 6), dy=0.18)),
              (2010, dict(lean=0, head=(-8, 10), dy=0.2)), (2060, dict(lean=0, head=(-4, 4), dy=0.2)), (2400, dict(lean=0, head=(-2, 2), dy=0.2))):
    stand(f, **kw)
stand(1, lean=10, head=(16, -8))

# ---------------- left hand: flat on the towelled back, palm down, fingers toward the camera side (-Y)
def left_on_towel(f, dx=0.0):
    x, y = 0.30 + dx, 7.26
    hand("L", f, (x, y, TZ + 0.012 + 0.137 + 0.016), (0, 0, -1), (0, -1, 0.0), "flat_palm")
sc.frame_set(F_TP)
for f in (1, F_TP, 760, 900, 1044, 1269, 1600, 1843):
    left_on_towel(f, 0.01 * math.sin(f * 0.01))
hand("L", 1880, (0.12, 7.42, TZ + 0.18), (0, 0, -1), (0, -1, 0), "relaxed")   # lifts off as the eagle stands
hand("L", 1960, (0.05, 7.62, FZ + 0.85), (-0.3, 0, -1), (0, -0.2, -1), "relaxed")
hand("L", 2400, (0.05, 7.82, FZ + 0.85), (-0.3, 0, -1), (0, -0.2, -1), "relaxed")

# ---------------- right hand
def R_on(f, palm, n, d, pose): hand("R", f, palm, n, d, pose)
def rest_R(f, y=7.30): R_on(f, (-0.55, y, TZ + 0.04), (0, 0, -1), (-0.2, -1, 0), "relaxed")
rest_R(1); rest_R(F_TP)
# B3: press the putty with the fingertips (palm above, fingers pointing down-forward onto the putty)
sc.frame_set(700); P0 = headM(700) @ (PU_OFF @ Vector((0, 0, 0)))
for f, dz in ((690, 0.012), (712, 0.0), (735, 0.008), (752, 0.0), (775, 0.008), (795, 0.0), (819, 0.004)):
    Pp = headM(f) @ PU_OFF.translation
    R_on(f, Pp + Vector((0.0, 0.035, 0.045 + dz)), (0, -0.25, -1), (0, -1, -0.6), "tripod")
# B4: pinch the mold edge, peel it off and turn the cavity to the lens, hold for the laser, set it down
sc.frame_set(F_PEEL - 6)
reach_pinch(F_PEEL - 6, headM(F_PEEL - 6) @ (PU_OFF @ Vector((0.0, 0.004, 0.026))), (0, 0.2, -1), (-0.3, -1, 0.1))
sc.frame_set(F_PEEL - 6)
wr = lambda f: (sc.frame_set(int(f)), RR.matrix_world @ RR.pose.bones["wrist.R"].matrix)[1]
OFF = wr(F_PEEL - 6).inverted() @ (sc.frame_set(F_PEEL - 6), pu.matrix_world.copy())[1]
W0 = wr(F_PEEL - 6)
# carry path for the wrist: lift up/forward, then roll so the cavity faces the camera (camera sits at -Y, -X side)
def wristkey(f, dp, rot):
    M = Matrix.Translation(W0.translation + Vector(dp)) @ (Euler([math.radians(r) for r in rot]).to_matrix().to_4x4() @ W0.to_3x3().to_4x4())
    # place IK_hand so the wrist lands on M (IK_hand rest = wrist rest)
    Rg.key_world("IK_hand.R", f, RR.matrix_world.inverted() @ M)
wristkey(F_PEEL + 10, (0.0, 0.01, 0.03), (0, 0, 0))
wristkey(F_PEEL + 40, (-0.10, -0.10, 0.03), (0, -25, 35))
wristkey(960, (-0.11, -0.11, 0.04), (0, -30, 45))
wristkey(1010, (-0.11, -0.10, 0.03), (0, -28, 42))
apply_pose(RR, "R", "pinch", F_PEEL - 6); apply_pose(RR, "R", "pinch", 1044)
sc.frame_set(1010); pz = pu.matrix_world.translation.z
wristkey(1044, (-0.20, 0.10, 0.03 + (TZ + 0.026) - pz), (0, -28, 42))
follow(pu, wr, F_PEEL - 4, 1044, OFF, step=2)
sc.frame_set(1044); Mdown = pu.matrix_world.copy(); keyM(pu, 2400, Mdown)
apply_pose(RR, "R", "relaxed", 1056)
# laser sweep across the mold (band position in the putty's local Y)
lp = mp.node_tree.nodes["LaserPos"].outputs[0]
for f, v in ((1, -1.0), (905, -1.0), (906, -0.03), (985, 0.03), (986, -1.0)):
    lp.default_value = v; lp.keyframe_insert("default_value", frame=f)
# B5 idle (off camera mostly): right hand picks up the tweezers and the pin (pin already in the tweezer tips)
rest_R(1060)
sc.frame_set(1150)
reach_pinch(1150, TW_TABLE @ Vector((0, 0.045, 0.003)), (0, 0, -1), (TW_TABLE.to_3x3() @ Vector((0, 1, 0))))
OFFT = None
def twz_on_hand(f0, f1):
    global OFFT
    if OFFT is None: OFFT = wr(f0).inverted() @ TW_TABLE
    follow(twz, wr, f0, f1, OFFT)
apply_pose(RR, "R", "pinch", 1150)
# carry: tweezers tips to the stump front, pin enters along the axis 1300->1380, release the pin at 1390
def tip_target(f, along):
    Hm = headM(f); return Hm @ (PIN_SEAT + AX * along)
# wrist keys: move the wrist so the tweezer tip (local +Y 0.11 m) reaches the target, keeping the hand orientation of the grab
def wrist_for_tip(f, target, extra_rot=(0, 0, 0), dirw=None):
    Hm_ = headM(f); axw_ = (Hm_.to_3x3() @ AX).normalized()
    Mtw = tw_rot(dirw if dirw is not None else (-axw_ + Vector((0, 0, -0.15))))
    Mtw.translation = target - Mtw.to_3x3() @ Vector((0, 0.108, 0))
    M = Mtw @ OFFT.inverted()
    Rg.key_world("IK_hand.R", f, RR.matrix_world.inverted() @ M)
    pb_ = RR.pose.bones["IK_hand.R"]; Rl_ = RR.data.bones["IK_hand.R"].matrix_local.to_3x3().inverted()
    for _ in range(10):
        e = target - (wr(f) @ OFFT) @ Vector((0, 0.108, 0))
        pb_.location = pb_.location + Rl_ @ (RR.matrix_world.inverted().to_3x3() @ e); pb_.keyframe_insert("location", frame=f, group=pb_.name)
    print("TWZ", f, round((target - (wr(f) @ OFFT) @ Vector((0, 0.108, 0))).length * 1000, 1), "mm")
OFFT = wr(1150).inverted() @ TW_TABLE
ROT_T = (0, 0, 40)
Rg.key_world("IK_hand.R", 1200, RR.matrix_world.inverted() @ (Matrix.Translation(Vector((0, 0, 0.06))) @ TW_TABLE @ OFFT.inverted()))
wrist_for_tip(1300, tip_target(1300, 0.070), ROT_T)
wrist_for_tip(1330, tip_target(1330, 0.040), ROT_T)
wrist_for_tip(1360, tip_target(1360, 0.030), ROT_T)
wrist_for_tip(1385, tip_target(1385, 0.020), ROT_T)
wrist_for_tip(1395, tip_target(1395, 0.020), ROT_T)
DISH = Vector((-0.44, 7.04, TZ + 0.012))
wrist_for_tip(1430, tip_target(1430, 0.05), ROT_T)
apply_pose(RR, "R", "pinch", 1200); apply_pose(RR, "R", "pinch", 1440)
twz_on_hand(1150, 1658)
# pin: in the tweezer tips until 1390, then seated in the stump (follows the head)
sc.frame_set(1270)
key_vis(pin, 1269, True)
def pin_in_tweezers(f):
    return wr(f) @ OFFT @ Matrix.Translation(Vector((0, 0.104, 0))) @ (Matrix.Rotation(math.radians(0), 4, 'Z'))
# pin world orientation should match the beak axis while carried: compute from the target frames
for f in list(range(1269, 1391, 2)):
    tw_tip = (wr(f) @ OFFT) @ Vector((0, 0.108, 0))
    Hm = headM(f); axw = (Hm.to_3x3() @ AX).normalized()
    M = Matrix.Translation(tw_tip - axw * 0.009) @ axw.to_track_quat('Y', 'Z').to_matrix().to_4x4()
    keyM(pin, f, M)
follow(pin, headM, 1392, 1612, pin_rest(PIN_SEAT + AX * 0.002), step=6)
key_vis(pin, 1613, False)   # covered by the seated tip from here
# B7: pinch the printed tip from a tray on the table, slide it onto the pin, release; syringe glue bead; UV cure
tray = D.get("Exam_mat")
sc.frame_set(1560); _Hs = rig.matrix_world @ rig.pose.bones["head"].matrix @ HBR
TIP_TRAY = Matrix.Translation(Vector((-0.50, 7.02, TZ + 0.012))) @ _Hs.to_3x3().to_4x4()
key_vis(tip, 1400, True)
SEATED = pin_rest(PIN_SEAT) @ Matrix.Identity(4)   # the tip mesh is in head-rest space already: seated == identity offset
# tip mesh vertices are in rest space -> world = headM(f) @ I when seated; on the tray we move its centre
tipc = Vector(np.mean([v.co[:] for v in tip.data.vertices], 0))
def tip_world_from_centre(Mc):  # Mc: world matrix of the tip centre -> object matrix (mesh offset by -tipc)
    return Mc @ Matrix.Translation(-tipc)

sc.frame_set(1530)
tipobj_eval = tip
# the tweezers (still in the right hand) pick the printed tip off the tray and slide it onto the pin
GRIP = Vector((0.014, -0.508, 0.072))                   # camera-side face of the printed tip (head-rest space)
def tipobj_on_tray(): return tip_world_from_centre(TIP_TRAY)
twf = lambda f: wr(f) @ OFFT @ Matrix.Translation(Vector((0, 0.108, 0)))
def seat_frame(f, along):
    return headM(f) @ Matrix.Translation(AX * along)
wrist_for_tip(1470, DISH + Vector((0, 0, 0.004)), ROT_T, dirw=Vector((0.25, -0.2, -1.0)))
wrist_for_tip(1478, DISH + Vector((0, 0, 0.004)), ROT_T, dirw=Vector((0.25, -0.2, -1.0)))
wrist_for_tip(1500, DISH + Vector((0, 0, 0.03)), ROT_T, dirw=Vector((0.25, -0.2, -1.0)))
# the tip is picked up off camera at the top of the retract (1470): from then on it sits in the tweezer tips
_Rh = headM(1560).to_3x3()
M_pick = Matrix.Translation(DISH) @ _Rh.to_4x4() @ Matrix.Translation(-GRIP)
keyM(tip, 1400, M_pick); keyM(tip, 1474, M_pick)
sc.frame_set(1474); OFFX = twf(1474).inverted() @ M_pick
print('PICK_GAP', round((twf(1474).translation - DISH).length * 1000, 1), 'mm')
def seat_frame(f, along):
    return headM(f) @ Matrix.Translation(AX * along)
for f, al in ((1580, 0.035), (1592, 0.02), (1604, 0.008), (1612, 0.0)):
    wrist_for_tip(f, seat_frame(f, al) @ GRIP, ROT_T)
follow(tip, twf, 1475, 1579, OFFX)
for f in range(1580, 1613, 2):
    u = (f - 1580) / 32.0; keyM(tip, f, seat_frame(f, 0.035 * (1 - u)))
follow(tip, headM, 1613, 2400, Matrix.Identity(4), step=4)
# release, retract and lay the tweezers down (1612-1650), hand free for the syringe at 1660
wrist_for_tip(1626, seat_frame(1626, 0.035) @ GRIP, ROT_T)
TW_DOWN = Matrix.Translation(Vector((-0.58, 7.22, TZ + 0.0035))) @ tw_rot(TW_DIR0)
Rg.key_world("IK_hand.R", 1646, RR.matrix_world.inverted() @ (TW_DOWN @ OFFT.inverted()))
sc.frame_set(1646); keyM(twz, 1660, TW_DOWN); keyM(twz, 2400, TW_DOWN)
# syringe: lies on the table; wrap grip at 1660, glue along the seam 1690-1770, put back 1790
sc.frame_set(1650); bpy.context.view_layer.update(); SY0 = syr.matrix_world.copy(); print('SY0', SY0.translation)
grip_object(RR, "R", 1660, syr, SY0 @ Vector((0, 0, -0.03)), (0, 0, -1))
apply_pose(RR, "R", "wrap_grip", 1660)
OFFS = wr(1660).inverted() @ SY0
# seam points (head-rest space) around the joint on the camera side
CUT_CO_, CUT_NO_ = Vector((0, -0.488, 0.07)), Vector((0, 1, 0.35)).normalized()
edge = sorted([v.co.copy() for v in D["Beak_stump"].data.vertices if abs((v.co - CUT_CO_).dot(CUT_NO_)) < 0.0008 and v.co.x > 0.004],
              key=lambda c: -c.z)
SEAM = [edge[int(i * (len(edge) - 1) / 3)] + Vector((0.0012, 0, 0)) for i in range(4)] if len(edge) >= 4 else [Vector((0.02, -0.49, 0.08 - 0.01 * i)) for i in range(4)]
print("SEAM", [tuple(round(x, 4) for x in s_) for s_ in SEAM])
def wrist_for_nozzle(f, target):
    nozL = Vector((0, 0, 0.060))    # syringe needle tip in its local space (along +Z, 12 cm long, origin centred)
    Ms = Matrix.Translation(target) @ (Vector((0.15, -0.45, -0.88)).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()) @ Matrix.Translation(-nozL)
    M = Ms @ OFFS.inverted(); Rg.key_world("IK_hand.R", f, RR.matrix_world.inverted() @ M)
    pb = RR.pose.bones["IK_hand.R"]; Rl = RR.data.bones["IK_hand.R"].matrix_local.to_3x3().inverted()
    for _ in range(12):
        tipw = wr(f) @ OFFS @ nozL
        e = target - tipw
        pb.location = pb.location + Rl @ (RR.matrix_world.inverted().to_3x3() @ e); pb.keyframe_insert("location", frame=f, group=pb.name)
    print("NOZZLE", f, round((target - wr(f) @ OFFS @ nozL).length * 1000, 1), "mm")
for i, f in enumerate((1690, 1716, 1742, 1768)):
    wrist_for_nozzle(f, headM(f) @ SEAM[i])
wrist_for_nozzle(1780, headM(1780) @ (SEAM[-1] + Vector((-0.02, 0.01, 0.03))))
# put the syringe back down: the hand carries it to its table spot, then lets go
pbh = RR.pose.bones["IK_hand.R"]; Rlh = RR.data.bones["IK_hand.R"].matrix_local.to_3x3().inverted()
Rg.key_world("IK_hand.R", 1796, RR.matrix_world.inverted() @ (SY0 @ OFFS.inverted()))
for _ in range(10):
    e = SY0.translation - (wr(1796) @ OFFS).translation
    pbh.location = pbh.location + Rlh @ (RR.matrix_world.inverted().to_3x3() @ e); pbh.keyframe_insert("location", frame=1796, group=pbh.name)
print("SYRINGE_DOWN_ERR", round((SY0.translation - (wr(1796) @ OFFS).translation).length * 1000, 1), "mm")
follow(syr, wr, 1660, 1796, OFFS)
keyM(syr, 1798, SY0); keyM(syr, 2400, SY0)
apply_pose(RR, "R", "wrap_grip", 1796); apply_pose(RR, "R", "relaxed", 1806); rest_R(1818, y=7.28)
# glue bead: a curve along the seam (head-rest space), growing with the nozzle, then baked to the head
cu = bpy.data.curves.new("Glue_bead", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0016; cu.bevel_resolution = 3
spl = cu.splines.new('POLY'); spl.points.add(len(SEAM) - 1)
for i, p in enumerate(SEAM): spl.points[i].co = (p.x, p.y, p.z, 1)
gb = bpy.data.objects.new("Glue_bead", cu); link(gb, "Props")
cu.materials.append(mat("Dental_glue", (0.85, 0.92, 1.0, 1), 0.05, sss=0.2))
cu.bevel_factor_end = 0.0; cu.keyframe_insert("bevel_factor_end", frame=1690)
cu.bevel_factor_end = 1.0; cu.keyframe_insert("bevel_factor_end", frame=1768)
key_vis(gb, 1, False); key_vis(gb, 1690, True)
follow(gb, headM, 1688, 2400, Matrix.Identity(4), step=4)
# UV cure: the exam lamp head turns UV-blue 1795-1840
lamp = bpy.data.lights.new("UV_cure", 'SPOT'); lamp.energy = 0; lamp.color = (0.35, 0.35, 1.0); lamp.spot_size = math.radians(35)
lo = bpy.data.objects.new("UV_cure", lamp); link(lo, "Lights")
sc.frame_set(1800); tgt = headM(1800) @ Vector((0, -0.475, 0.07))
lo.location = tgt + Vector((0.10, 0.12, 0.25)); lo.rotation_euler = (tgt - lo.location).to_track_quat('-Z', 'Y').to_euler()
for f, e in ((1, 0), (1792, 0), (1800, 25), (1838, 25), (1846, 0)):
    lamp.energy = e; lamp.keyframe_insert("energy", frame=f)

# ------------------------------------------------------------------ B5: CAD screen (monitor turned to face -Y) + the print
mon = D["Monitor"]; bpy.context.view_layer.update()
ps = [p for p in mon.data.polygons if mon.data.materials[p.material_index].name == "Screen_glass"]
P = np.array([(mon.matrix_world @ mon.data.vertices[j].co)[:] for p in ps for j in p.vertices])
SC = Vector(((P.min(0) + P.max(0)) / 2)); SW = float(max(P.max(0)[0] - P.min(0)[0], P.max(0)[1] - P.min(0)[1])); SH = float(P.max(0)[2] - P.min(0)[2])
SN = (mon.matrix_world.to_3x3() @ ps[0].normal).normalized()
print("SCREEN", SC, SW, SH, SN)
bpy.ops.mesh.primitive_plane_add(size=1); bg = bpy.context.object; bg.name = "CAD_bg"
bg.scale = (SW * 0.97, SH * 0.95, 1); bg.rotation_euler = SN.to_track_quat('Z', 'Y').to_euler(); bg.location = SC + SN * 0.002
mb = bpy.data.materials.new("CAD_screen"); mb.use_nodes = True; nt = mb.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.4
tcd = nt.nodes.new("ShaderNodeTexCoord"); gr = nt.nodes.new("ShaderNodeTexBrick")
gr.inputs["Scale"].default_value = 14; gr.inputs["Mortar Size"].default_value = 0.015; gr.offset = 0.0
gr.inputs["Color1"].default_value = (0.02, 0.05, 0.16, 1); gr.inputs["Color2"].default_value = (0.02, 0.05, 0.16, 1); gr.inputs["Mortar"].default_value = (0.08, 0.22, 0.45, 1)
gr.inputs["Brick Width"].default_value = 0.5; gr.inputs["Row Height"].default_value = 0.5
nt.links.new(tcd.outputs["UV"], gr.inputs["Vector"]); nt.links.new(gr.outputs["Color"], em.inputs["Color"])
nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0]); bg.data.materials.append(mb); link(bg, "Clinic")
# CAD model: stump (grey solid) + missing tip (cyan wire, then solid), turning, 4 mm in front of the screen
cadp = bpy.data.objects.new("CAD_pivot", None); link(cadp, "Clinic")
cadp.location = SC + SN * 0.03 + Vector((0, 0, -0.005)); cadp.scale = (1.5, 1.5, 1.5)
UPV = Vector((0, 0, 1)); CADB = Matrix((SN, UPV.cross(SN), UPV)).transposed()
cadp.rotation_euler = CADB.to_euler()
def cad_copy(src, nm, m):
    o = bpy.data.objects.new(nm, src.data.copy()); link(o, "Clinic"); o.parent = cadp
    o.data.materials.clear(); o.data.materials.append(m)
    c_ = Vector(np.mean([v.co[:] for v in o.data.vertices], 0)); o.location = -Vector((0, -0.47, 0.07))
    return o
m_grey = mat("CAD_grey", (0.55, 0.58, 0.62, 1), 0.4, emit=(0.25, 0.28, 0.32, 1), ew=0.6)
m_cyan = mat("CAD_cyan", (0.1, 0.8, 1.0, 1), 0.3, emit=(0.1, 0.8, 1.0, 1), ew=4.0)
cs = cad_copy(D["Beak_stump"], "CAD_stump", m_grey); cs.modifiers.clear(); cs.vertex_groups.clear()
ct = cad_copy(D["Beak_tip"], "CAD_tip_wire", m_cyan); wf = ct.modifiers.new("Wire", 'WIREFRAME'); wf.thickness = 0.00025; wf.use_replace = True
cf = cad_copy(D["Beak_tip"], "CAD_tip_fill", mat("CAD_fill", (0.2, 0.7, 1.0, 1), 0.3, emit=(0.05, 0.4, 0.8, 1), ew=1.5))
# draw-on: wire builds 1060-1100, fill appears by a sweep (alpha clip on local -Y) 1095-1125
ct.hide_render = True; ct.hide_viewport = True
key_vis(cf, 1, False); key_vis(cf, 1066, True)
fn = cf.data.materials[0].node_tree; fp_ = fn.nodes["Principled BSDF"]
tco = fn.nodes.new("ShaderNodeTexCoord"); sp2 = fn.nodes.new("ShaderNodeSeparateXYZ"); fn.links.new(tco.outputs["Object"], sp2.inputs[0])
lvl = fn.nodes.new("ShaderNodeValue"); lvl.name = "FillLevel"
gt = fn.nodes.new("ShaderNodeMath"); gt.operation = 'GREATER_THAN'; fn.links.new(sp2.outputs[1], gt.inputs[0]); fn.links.new(lvl.outputs[0], gt.inputs[1])
fn.links.new(gt.outputs[0], fp_.inputs["Alpha"])
for f, v in ((1066, -0.47), (1120, -0.54)):
    lvl.outputs[0].default_value = v; lvl.outputs[0].keyframe_insert("default_value", frame=f)
for f, rz in ((1044, -35), (1150, 35)):
    cadp.rotation_euler = (Matrix.Rotation(math.radians(rz), 3, 'Z') @ CADB).to_euler()
    cadp.keyframe_insert("rotation_euler", frame=f)
for o in (bg, cs, ct, cf, cadp): pass
# the print: a copy of the tip lying on its side on the bed, growing by height (alpha clip + glowing layer line)
D["Printing_beak"].hide_render = True; D["Printing_beak"].hide_viewport = True
prt = bpy.data.objects.new("Print_part", D["Beak_tip"].data.copy()); link(prt, "Clinic")
pm = bpy.data.materials.new("PLA_print"); pm.use_nodes = True; nt = pm.node_tree; pp2 = nt.nodes["Principled BSDF"]
pp2.inputs["Base Color"].default_value = (0.93, 0.88, 0.74, 1); pp2.inputs["Roughness"].default_value = 0.35
tco = nt.nodes.new("ShaderNodeTexCoord"); sp3 = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tco.outputs["Object"], sp3.inputs[0])
lv = nt.nodes.new("ShaderNodeValue"); lv.name = "PrintLevel"
lt2 = nt.nodes.new("ShaderNodeMath"); lt2.operation = 'LESS_THAN'; nt.links.new(sp3.outputs[2], lt2.inputs[0]); nt.links.new(lv.outputs[0], lt2.inputs[1])
nt.links.new(lt2.outputs[0], pp2.inputs["Alpha"])
d2 = nt.nodes.new("ShaderNodeMath"); d2.operation = 'SUBTRACT'; nt.links.new(lv.outputs[0], d2.inputs[0]); nt.links.new(sp3.outputs[2], d2.inputs[1])
band = nt.nodes.new("ShaderNodeMath"); band.operation = 'LESS_THAN'; band.inputs[1].default_value = 0.0012; nt.links.new(d2.outputs[0], band.inputs[0])
bs = nt.nodes.new("ShaderNodeMath"); bs.operation = 'MULTIPLY'; bs.inputs[1].default_value = 6.0; nt.links.new(band.outputs[0], bs.inputs[0])
pp2.inputs["Emission Color"].default_value = (1.0, 0.45, 0.08, 1); nt.links.new(bs.outputs[0], pp2.inputs["Emission Strength"])
wv2 = nt.nodes.new("ShaderNodeTexWave"); wv2.wave_type = 'BANDS'; wv2.bands_direction = 'Z'; wv2.inputs["Scale"].default_value = 60
nt.links.new(tco.outputs["Object"], wv2.inputs["Vector"])
bp2 = nt.nodes.new("ShaderNodeBump"); bp2.inputs["Strength"].default_value = 0.25; nt.links.new(wv2.outputs["Fac"], bp2.inputs["Height"]); nt.links.new(bp2.outputs["Normal"], pp2.inputs["Normal"])
prt.data.materials.clear(); prt.data.materials.append(pm)
for poly in prt.data.polygons: poly.material_index = 0
# lie it on its side (local X up): rotate -90 about Y, sit on the bed under the nozzle
co = np.array([v.co[:] for v in prt.data.vertices]); cc = Vector((co.min(0) + co.max(0)) / 2)
prt.data.transform(Matrix.Translation(-cc)); prt.data.transform(Vector((0, 1, 0.35)).normalized().rotation_difference(Vector((0, 0, -1))).to_matrix().to_4x4())
co = np.array([v.co[:] for v in prt.data.vertices]); zmin = float(co[:, 2].min())
nz_ = D["Nozzle"]; bpy.context.view_layer.update(); NZ0 = nz_.matrix_world.copy()
dg_ = bpy.context.evaluated_depsgraph_get()
for _o in (D['Nozzle'], D['Nozzle_block']): _o.hide_render = True; _o.hide_viewport = True
bpy.context.view_layer.update(); dg_ = bpy.context.evaluated_depsgraph_get()
okb, hitb, *_ = sc.ray_cast(dg_, Vector((2.25, 10.60, 2.20)), Vector((0, 0, -1)))
BED = Vector((2.24, 10.60, 1.825 + 0.159 + 0.001))   # bed plate top (Printer_void local z 0.159); print("BED", BED, okb)
prt.location = BED - Vector((0, 0, zmin)); prt.rotation_euler = (0, 0, math.radians(90))
H_PRINT = float(co[:, 2].max() - zmin)
zmax_ = float(co[:, 2].max())
for f, v in ((1, zmin - 0.002), (1150, zmin - 0.002), (1262, zmax_ + 0.002)):
    lv.outputs[0].default_value = v; lv.outputs[0].keyframe_insert("default_value", frame=f)
bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.0012, radius2=0.004, depth=0.008); hn = bpy.context.object; hn.name = "Hotend_nozzle"
hn.data.transform(Matrix.Translation((0, 0, 0.004))); hn.data.materials.append(mat("Brass", (0.9, 0.65, 0.25, 1), 0.25, 1.0))
bpy.ops.mesh.primitive_cube_add(size=1); hb = bpy.context.object; hb.name = "Hotend_block"; hb.scale = (0.022, 0.018, 0.012); bpy.ops.object.transform_apply(scale=True)
hb.data.transform(Matrix.Translation((0, 0, 0.014))); hb.data.materials.append(mat("Alu", (0.8, 0.82, 0.85, 1), 0.3, 1.0))
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.009, depth=1.0); hr = bpy.context.object; hr.name = "Hotend_rod"
hr.data.transform(Matrix.Translation((0, 0, 0.52))); hr.data.materials.append(bpy.data.materials["Alu"])
for o in (hb, hr): o.parent = hn; link(o, "Clinic")
link(hn, "Clinic")
# nozzle: rises with the layer, small raster in X; stays under its carriage
for f in range(1140, 1270, 3):
    u = max(0.0, min(1.0, (f - 1150) / 112.0))
    hn.location = Vector((BED.x + 0.012 * math.sin(f * 0.9), BED.y + 0.008 * math.cos(f * 0.55), BED.z + H_PRINT * u + 0.0008)); hn.keyframe_insert("location", frame=f)
hn.location.z = BED.z + H_PRINT + 0.03; hn.keyframe_insert("location", frame=1290)
hn.location.z = BED.z + H_PRINT + 0.02; hn.keyframe_insert("location", frame=1140 - 20)
pl = bpy.data.lights.new("Printer_key", 'AREA'); pl.energy = 40; pl.size = 0.5; pl.color = (1.0, 0.95, 0.9)
plo = bpy.data.objects.new("Printer_key", pl); link(plo, "Lights"); plo.location = BED + Vector((-0.3, -0.6, 0.7))
plo.rotation_euler = (BED - plo.location).to_track_quat('-Z', 'Y').to_euler()
# nozzle glow
ng = bpy.data.lights.new("Nozzle_glow", 'POINT'); ng.energy = 0.0; ng.color = (1.0, 0.5, 0.15); ng.shadow_soft_size = 0.005
ngo = bpy.data.objects.new("Nozzle_glow", ng); link(ngo, "Lights"); ngo.parent = hn; ngo.location = (0, 0.0, -0.004)
for f, e in ((1, 0), (1145, 0), (1152, 1.2), (1262, 1.2), (1268, 0)):
    ng.energy = e; ng.keyframe_insert("energy", frame=f)
# ---- DA KRAS FILMS logo: chest print on the scrub top (follows the chest bone) + CAD software wallpaper corner
LOGO_W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/brand/DaKrasFilms_logo_white.png"))
def logo_mat(name, path, emit=0.0):
    img = bpy.data.images.load(path); m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; nt.links.new(t.outputs["Color"], p.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], p.inputs["Alpha"])
    p.inputs["Roughness"].default_value = 0.6
    if emit: nt.links.new(t.outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = emit
    return m, img.size[1] / img.size[0]
mL, asp = logo_mat("Logo_chest_mat", LOGO_W)
sc.frame_set(1); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
shirt = next(o for o in RR.children if "casualsuit" in o.name)
chest_b = next(n for n in ("spine02", "spine03", "spine01") if n in RR.pose.bones)
sb = RR.matrix_world @ RR.pose.bones[chest_b].head
orig = Vector((sb.x + 0.085, sb.y - 0.5, sb.z + 0.10))
se = shirt.evaluated_get(dg); inv = shirt.matrix_world.inverted()
ok, loc, nrm, _ = se.ray_cast(inv @ orig, (inv.to_3x3() @ Vector((0, 1, 0))).normalized())
hitw = shirt.matrix_world @ loc; nw = (shirt.matrix_world.to_3x3() @ nrm).normalized()
print("CHEST_LOGO", ok, hitw, nw)
bpy.ops.mesh.primitive_plane_add(size=1); lg = bpy.context.object; lg.name = "Logo_chest"; lg.scale = (0.10, 0.10 * asp, 1)
bpy.ops.object.transform_apply(scale=True)
lg.data.materials.append(mL)
lg.matrix_world = Matrix.Translation(hitw + nw * 0.004) @ nw.to_track_quat('Z', 'Y').to_matrix().to_4x4()
mw = lg.matrix_world.copy(); lg.parent = RR; lg.parent_type = 'BONE'; lg.parent_bone = chest_b
bpy.context.view_layer.update(); lg.matrix_world = mw
link(lg, "Rescuer")
# CAD wallpaper logo (top-left of the screen content)
mS, asp2 = logo_mat("Logo_screen_mat", LOGO_W, emit=1.2)
bpy.ops.mesh.primitive_plane_add(size=1); ls_ = bpy.context.object; ls_.name = "Logo_screen"
ls_.scale = (SW * 0.30, SW * 0.30 * asp2, 1); bpy.ops.object.transform_apply(scale=True); ls_.data.materials.append(mS)
right = Vector((0, 0, 1)).cross(SN).normalized()
ls_.matrix_world = Matrix.Translation(SC + SN * 0.004 - right * SW * 0.30 + Vector((0, 0, SH * 0.33))) @ SN.to_track_quat('Z', 'Y').to_matrix().to_4x4()
link(ls_, "Clinic")
print("RESCUER_DONE")
bpy.ops.wm.save_as_mainfile(filepath=OUT)
