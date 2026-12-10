"""MeteorDagger v001 stage B: acting, effects and the one continuous camera.
blender -b build.blend --python 02_animate.py -- <out.blend>"""
import bpy, bmesh, sys, os, math, random, json
from mathutils import Vector, Matrix, Quaternion, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); PKG = os.path.dirname(HERE); PIPE = os.path.join(os.path.dirname(PKG), "pipeline")
exec(open(os.path.join(PIPE, "anim_lib.py")).read())
exec(open(os.path.join(PIPE, "hand_poses.py")).read())
exec(open(os.path.join(HERE, "lib_anim.py")).read())
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; O = bpy.data.objects; R_ = math.radians
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); print("LOG", s); LOG.append(s)
# the BUILD timeline (placeholder 2.4 words/s); 04_postretime maps it onto the client VO through anchors.json
BF = {"B3": {"f0": 494, "f1": 687}, "B5": {"f0": 1012, "f1": 1237}}
F_END = 2545; sc.frame_start, sc.frame_end = 1, F_END
GZ = 3.8; BZ = 0.72
rnd = random.Random(7)

def kv(obj, path, f, val, idx=None, interp=None):
    if idx is None: setattr(obj, path, val); obj.keyframe_insert(path, frame=f)
    else:
        getattr(obj, path)[idx] = val; obj.keyframe_insert(path, index=idx, frame=f)
def vis_range(obj, f0, f1):
    """visible only in [f0, f1)"""
    for o in [obj] + list(obj.children):
        o.hide_render = o.hide_viewport = True
        for k in ("hide_render", "hide_viewport"): o.keyframe_insert(k, frame=1)
        if f0 > 1:
            o.hide_render = o.hide_viewport = True
            for k in ("hide_render", "hide_viewport"): o.keyframe_insert(k, frame=f0 - 1)
        o.hide_render = o.hide_viewport = False
        for k in ("hide_render", "hide_viewport"): o.keyframe_insert(k, frame=f0)
        o.hide_render = o.hide_viewport = True
        for k in ("hide_render", "hide_viewport"): o.keyframe_insert(k, frame=f1)
        set_interp(o, 'CONSTANT', "hide")

# ================================================================== MUMMY: FK pose (arms crossed), lie it in the trough
MUM = O["Mummy"]; MUM_B = O["Mummy.body"] if "Mummy.body" in O else [c for c in MUM.children if c.type == 'MESH'][0]
for pb in MUM.pose.bones: pb.rotation_mode = 'QUATERNION'
def aim_fk(rig, name, d):
    upd(); pb = rig.pose.bones[name]; cur = pb.matrix.copy(); y = cur.col[1].to_3d().normalized()
    q = y.rotation_difference(Vector(d).normalized()); R = q.to_matrix() @ cur.to_3x3().normalized()
    M = R.to_4x4(); M.translation = cur.translation; pb.matrix = M; upd()
for s, sx in (("L", 1), ("R", -1)):
    aim_fk(MUM, "upperarm01." + s, (0.10 * sx, -0.02, -1.0)); aim_fk(MUM, "upperarm02." + s, (0.10 * sx, -0.02, -1.0))
    aim_fk(MUM, "lowerarm01." + s, (0.02 * sx, -0.12, -1.0)); aim_fk(MUM, "lowerarm02." + s, (0.02 * sx, -0.12, -1.0))
    aim_fk(MUM, "wrist." + s, (0.0, -0.10, -1.0))
    for b_ in ("upperleg01.", "upperleg02.", "lowerleg01.", "lowerleg02."):
        aim_fk(MUM, b_ + s, (-0.035 * sx, 0.0, -1.0))
for s_ in "LR":
    for k_ in (1, 2, 3, 4, 5):
        for j_ in (1, 2, 3):
            bn_ = "finger%d-%d.%s" % (k_, j_, s_)
            if bn_ in MUM.pose.bones: MUM.pose.bones[bn_].rotation_quaternion = Quaternion((1, 0, 0), R_(-8 if k_ > 1 else -4))
upd()
for pb in MUM.pose.bones:
    pb.keyframe_insert("rotation_quaternion", frame=1); pb.keyframe_insert("location", frame=1)
MUM.rotation_euler = (R_(-90), 0, R_(90)); MUM.location = (0.80, 0.0, 0.0); upd()
pts = [MUM_B.matrix_world @ v.co for v in MUM_B.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices]
zmin = min(p.z for p in pts); xmin = min(p.x for p in pts)
MUM.location.z += (BZ + 0.031) - zmin; MUM.location.x += (-0.98 - xmin); upd()
log("mummy x range", round(xmin, 3), "-> head at -0.98; zmin", round(zmin, 3))
HEAD_W = MUM.matrix_world @ MUM.pose.bones["head"].head
# gold mask over the face: mask front faces -Y in its asset frame; rotate it face-up
MASK = O["GoldMask"]; MASK.rotation_euler = (R_(-90), 0, R_(90))
upd()
hb = MUM.matrix_world @ MUM.pose.bones["head"].tail; hh = MUM.matrix_world @ MUM.pose.bones["head"].head
MASK.scale = (1.3, 1.3, 1.3); MASK.location = hh.lerp(hb, 0.55) + Vector((-0.03, 0, 0.075))
pass
# dagger on the near-side (-Y) thigh, blade toward the feet
DAG = O["Dagger"]
bvh_m = world_bvh(MUM_B)
def top_of(x, y, objs):
    best = None
    for b in objs:
        h = b.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1)), 5.0)
        if h[0] is not None and (best is None or h[0].z > best): best = h[0].z
    return best if best is not None else BZ + 0.031
TROUGH = O["T_TroughBase"]; bvh_t = world_bvh(TROUGH)
DAG_X, DAG_Y = 0.0, -0.115
dz = max(top_of(DAG_X + dx, DAG_Y, [bvh_m, bvh_t]) for dx in (-0.18, -0.09, 0, 0.09, 0.18))
DAG.location = (DAG_X, DAG_Y, dz + 0.014); DAG.rotation_euler = (0, R_(-3), R_(-4))
log("dagger at", tuple(round(v, 3) for v in DAG.location))

# ================================================================== SHROUD peeled from the waist toward the feet (analytic fold, shape keys)
X0, X1, YW = -0.22, 0.58, 0.33; NU, NV = 40, 14; TH = 0.012; RF = 0.028
def drape(x, y):
    return top_of(x, y, [bvh_m, bvh_t]) + TH
H = {}
for i in range(NU + 1):
    for j in range(NV + 1):
        x = X0 + (X1 - X0) * i / NU; y = -YW + 2 * YW * j / NV; H[(i, j)] = drape(x, y)
# smooth the drape a little so it reads as cloth over the body, not shrinkwrap
for _ in range(3):
    H2 = dict(H)
    for (i, j), z in H.items():
        nb = [H[(a, b)] for a, b in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)) if (a, b) in H]
        H2[(i, j)] = max(z, 0.5 * z + 0.5 * sum(nb) / len(nb))
    H = H2
def hx(x, j):
    u = (x - X0) / (X1 - X0) * NU; i = max(0, min(NU - 1, int(u))); t = max(0.0, min(1.0, u - i))
    return H[(i, j)] * (1 - t) + H[(i + 1, j)] * t
def shroud_state(xf, lift):
    vs = []
    for j in range(NV + 1):
        for i in range(NU + 1):
            x = X0 + (X1 - X0) * i / NU; y = -YW + 2 * YW * j / NV
            if x >= xf: vs.append((x, y, hx(x, j)))
            else:
                s_ = xf - x
                base = hx(min(xf, X1), j)
                if s_ < math.pi * RF:
                    a = s_ / RF; vs.append((xf - RF * math.sin(a), y, base + RF * (1 - math.cos(a))))
                else:
                    xx = xf + (s_ - math.pi * RF); zz = (hx(min(xx, X1), j) if xx <= X1 else hx(X1, j)) + 2 * RF
                    e = max(0.0, 1.0 - x / 1.0) if False else 0.0
                    tail = max(0.0, (s_ - math.pi * RF)) / max(1e-3, (xf - X0 - math.pi * RF))
                    vs.append((xx, y, zz + lift * smoothstep((tail - 0.55) / 0.45) * tail))
    return vs
faces = [(j * (NU + 1) + i, j * (NU + 1) + i + 1, (j + 1) * (NU + 1) + i + 1, (j + 1) * (NU + 1) + i) for j in range(NV) for i in range(NU)]
me = bpy.data.meshes.new("Shroud"); me.from_pydata(shroud_state(X0 - 0.001, 0.0), [], faces); me.update()
SHR = bpy.data.objects.new("Shroud", me); bpy.data.collections["Tomb"].objects.link(SHR)
SHR.data.materials.append(bpy.data.materials["Linen"])
for p_ in me.polygons: p_.use_smooth = True
so = SHR.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.005; so.offset = 0
wr_ = SHR.modifiers.new("wrinkle", 'DISPLACE'); wt_ = bpy.data.textures.new("shroudtex", 'CLOUDS'); wt_.noise_scale = 0.05; wr_.texture = wt_; wr_.strength = 0.012; wr_.texture_coords = 'LOCAL'
SHR.modifiers.move(1, 0)
sd = SHR.modifiers.new("subd", 'SUBSURF'); sd.levels = 1; sd.render_levels = 2
SHR.shape_key_add(name="Basis")
STAGES = 16; PEEL0, PEEL1 = 1, 236
XF_END = 0.20
xf_of = lambda k: X0 + (XF_END - X0) * k / STAGES
lift_of = lambda k: 0.03 + 0.05 * math.sin(math.pi * min(1.0, k / STAGES))
for k in range(1, STAGES + 1):
    kb = SHR.shape_key_add(name="peel%02d" % k)
    for vi, co in enumerate(shroud_state(xf_of(k), lift_of(k))): kb.data[vi].co = co
def peel_k(f):
    u = smoothstep((f - PEEL0) / (PEEL1 - PEEL0)); return 3.5 + (STAGES - 3.5) * u   # already peeling at frame 1
def key_peel(f):
    kk = peel_k(f)
    for k in range(1, STAGES + 1):
        kb = SHR.data.shape_keys.key_blocks["peel%02d" % k]
        kb.value = max(0.0, 1.0 - abs(kk - k)) if kk < STAGES or k < STAGES else 1.0
        kb.keyframe_insert("value", frame=f)
for f in range(1, PEEL1 + 1, 3): key_peel(f)
key_peel(PEEL1)
def edge_point(f, y=-0.24):
    """held corner of the hem (world) at frame f, interpolated like the shape keys"""
    kk = peel_k(f); k0 = int(math.floor(kk)); t = kk - k0
    j = round((y + YW) / (2 * YW) * NV)
    def p(k):
        vs = shroud_state(xf_of(k), lift_of(k)); return Vector(vs[j * (NU + 1)])
    a = p(max(1, k0)); b = p(min(STAGES, k0 + 1)); return a.lerp(b, t)
# hem: a rolled edge the hand can grip (rides the held edge)
bpy.ops.mesh.primitive_cylinder_add(radius=0.011, depth=0.62, vertices=16, location=(0, 0, 0), rotation=(R_(90), 0, 0))
HEM = bpy.context.active_object; HEM.name = "ShroudHem"; HEM.data.materials.append(bpy.data.materials["Linen"])
for c_ in list(HEM.users_collection): c_.objects.unlink(HEM)
bpy.data.collections["Tomb"].objects.link(HEM)
for f in range(1, PEEL1 + 1, 3):
    e0 = edge_point(f, -YW); e1 = edge_point(f, YW)
    HEM.location = (e0 + e1) / 2 + Vector((0, 0, 0.004)); HEM.keyframe_insert("location", frame=f)
HEM.location = (edge_point(PEEL1, -YW) + edge_point(PEEL1, YW)) / 2 + Vector((0, 0, 0.004)); HEM.keyframe_insert("location", frame=PEEL1)

# ================================================================== characters: controls
def ctrl(name):
    rig = O[name]; R = make_human_ctrl(rig); add_hand_limits(rig); return rig, R, Human(R)
ARCH, ARCH_R, ARCH_H = ctrl("Arch")
SMITH, SMITH_R, SMITH_H = ctrl("Smith")
SCI, SCI_R, SCI_H = ctrl("Sci")
SM2, SM2_R, SM2_H = ctrl("Smith2")
def key_pole(rig, s, f, wpos):
    n = "Pole_elbow." + s; pb = rig.pose.bones[n]; bn = rig.data.bones[n]
    pb.location = bn.matrix_local.to_3x3().inverted() @ (Vector(wpos) - bn.head_local); pb.keyframe_insert("location", frame=f, group=n)
def key_ik_world(rig, s, f, M):
    pb = rig.pose.bones["IK_hand." + s]; pb.rotation_mode = 'QUATERNION'
    pb.matrix = rig.matrix_world.inverted() @ M; upd()
    pb.keyframe_insert("location", frame=f, group=pb.name); pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)

def stand(Hm, f, pos, yaw, flex=0.0, twist=0.0, head=(0, 0), side=0.0, crouch=0.0):
    Hm.key_root(f, Vector((pos[0], pos[1], Hm.root_head.z - crouch + pos[2])), yaw=yaw)
    Hm.key_spine(f, flex=flex, twist=twist, head=head, side=side)
def feet(Hm, f, pos, yaw, spread=1.0):
    for s in "LR":
        Hm.key_foot(s, f, Hm.foot_xy(s, Vector(pos), yaw) , yaw)
ground_z_override = {}
GZ_BOX = []   # (x, y, half-size, z): local ground heights for characters standing on the dunes
def ground_z(x, y):  # noqa: F811 (anim_lib terrain replaced: flat floors per set)
    for (x0, y0, r0, z0) in GZ_BOX:
        if abs(x - x0) < r0 and abs(y - y0) < r0: return z0
    if abs(x) < 3.7 and abs(y) < 2.7: return 0.0
    if 280 < x < 420: return 0.0
    return GZ

# ---------------- ARCHAEOLOGIST (tomb, f1-492): leans over the bier, right hand peels the shroud hem, left hand braced on the bier
AP = (0.10, -0.80, 0.0); AY = 180.0    # yaw 180: faces +Y
for f in (1, 492):
    feet(ARCH_H, f, AP, AY)
    key_pole(ARCH, "R", f, Vector((AP[0] + 0.55, AP[1] - 0.45, 1.0))); key_pole(ARCH, "L", f, Vector((AP[0] - 0.6, AP[1] - 0.45, 1.0)))
def arch_body(f, flex, twist, head, crouch=0.10):
    stand(ARCH_H, f, AP, AY, flex=flex, twist=twist, head=head, crouch=crouch + 0.06)
arch_body(1, 40, -14, (16, 8), 0.12); arch_body(90, 42, -4, (18, 0), 0.12); arch_body(180, 40, 8, (16, -6), 0.12); arch_body(236, 36, 12, (10, -10), 0.11)
arch_body(300, 32, 8, (4, -14), 0.10); arch_body(369, 34, 4, (10, -10), 0.10); arch_body(430, 38, 0, (16, -4), 0.11); arch_body(492, 36, 0, (14, 0), 0.11)
# left hand flat on the bier top, outside the trough
place_hand(ARCH, "L", 1, Vector((-0.12, -0.47, BZ + 0.0)), Vector((0, 0, -1)), Vector((-0.2, 1, 0)), skin=0.012)
apply_pose(ARCH, "L", "flat_palm", 1)
place_hand(ARCH, "L", 492, Vector((-0.12, -0.47, BZ + 0.0)), Vector((0, 0, -1)), Vector((-0.2, 1, 0)), skin=0.012)
GRIP = {}
for f in list(range(1, PEEL1 + 1, 12)) + [PEEL1]:
    sc.frame_set(f); e = edge_point(f, -0.22)
    GRIP[f] = grip_object(ARCH, "R", f, HEM, e + Vector((0, 0, 0.004)), Vector((0, 0.15, -1)), finger_dir=Vector((0, 1, -0.2)))
# hold the lifted hem after the peel
for f in (300, 369, 430, 492):
    sc.frame_set(PEEL1); e = edge_point(PEEL1, -0.22)
    grip_object(ARCH, "R", f, HEM, e + Vector((0, 0, 0.004)), Vector((0, 0.15, -1)), finger_dir=Vector((0, 1, -0.2)))
blinks(ARCH, [60, 250, 400]); key_face(ARCH, 1, jaw=0.15, brow=0.3); key_face(ARCH, 200, jaw=0.45, brow=0.9); key_face(ARCH, 330, jaw=0.35, brow=0.8, smile=0.1)
key_face(ARCH, 492, jaw=0.3, brow=0.7)
# the archaeologist again (fills the empty valley and night beats): a silhouette at the tomb door, looking at the cliff / up at the stars
DOORP = (0.9, 3.4, GZ)
def const_at(rig, f):
    for fc in iter_fcurves(rig.animation_data.action):
        for kp in fc.keyframe_points:
            if abs(kp.co.x - f) < 0.5: kp.interpolation = 'CONSTANT'
def hang_hands(rig, Hm, f, yaw):
    """relaxed arms beside the thighs (palm toward the leg, fingers down)"""
    sc.frame_set(f); upd()
    for s_, sx in (("L", 1), ("R", -1)):
        th = rig.matrix_world @ rig.pose.bones["upperleg01." + s_].head
        side = Matrix.Rotation(R_(yaw), 3, 'Z') @ Vector((sx, 0, 0))
        fwd = Matrix.Rotation(R_(yaw), 3, 'Z') @ Vector((0, -1, 0))
        place_hand(rig, s_, f, th + side * 0.15 + fwd * 0.02 + Vector((0, 0, -0.14)), -side, Vector((0, 0, -1)) + fwd * 0.15, skin=0.025)
        apply_pose(rig, s_, "relaxed", f)
        key_pole(rig, s_, f, th + side * 0.5 - fwd * 0.5 + Vector((0, 0, 0.35)))
NP = (0.6, -6.0, GZ)     # night: out on the sand in front of the tomb, facing the cliff (+Y), gazing up at the sky
for f in (493, 700):
    feet(ARCH_H, f, (DOORP[0], DOORP[1]), 0.0)
for f in (2280, F_END):
    feet(ARCH_H, f, (NP[0], NP[1]), 180.0)
for f, hd in ((493, (4, 0)), (560, (0, 12)), (640, (-4, -10)), (700, (2, 0))):
    stand(ARCH_H, f, (DOORP[0], DOORP[1], GZ), 0.0, flex=2, head=hd)
    hang_hands(ARCH, ARCH_H, f, 0.0)
for f, hd in ((2280, (-14, 0)), (2380, (-26, 6)), (2470, (-28, -8)), (F_END, (-24, 0))):
    stand(ARCH_H, f, NP, 180.0, flex=-4, head=hd)
    hang_hands(ARCH, ARCH_H, f, 180.0)
for f in (493, 700): key_face(ARCH, f, brow=0.3)
key_face(ARCH, 2280, brow=0.6, jaw=0.15); key_face(ARCH, 2400, brow=0.9, jaw=0.3, smile=0.25); key_face(ARCH, F_END, brow=0.8, jaw=0.2, smile=0.4)
blinks(ARCH, [2330, 2440, 2520])
const_at(ARCH, 492); const_at(ARCH, 700)
for o in [ARCH] + list(ARCH.children):
    vis_range(o, 1, 701)
    o.hide_render = o.hide_viewport = False
    for k in ("hide_render", "hide_viewport"): o.keyframe_insert(k, frame=2280)
    set_interp(o, 'CONSTANT', "hide")

# ---------------- SMITH (workshop, bronze f700-1012; meteoric iron f2038-2200): seated, hammer strikes on the anvil
WX, WY = 26.0, -24.0
SEAT = Vector((WX, WY - 0.2, GZ + 0.38))
HAM = O["Hammer"]
WB = O["W_WorkBlade"]
for f in (1, F_END):
    for s, dx in (("L", -0.26), ("R", 0.26)):
        SMITH_H.key_foot(s, f, Vector((SEAT.x + dx, SEAT.y + 0.40)), 180.0)
# hammer asset: handle along local +Y (head at +Y), head block along local X, striking face at local +X end of the head
hv = [v.co for v in HAM.data.vertices]
log("hammer dims", tuple(round(x, 3) for x in HAM.dimensions))
hy1 = max(v.y for v in hv); head_vs = [v for v in hv if v.y > hy1 - 0.06]
FACE_L = Vector((max(v.x for v in head_vs), sum(v.y for v in head_vs) / len(head_vs), 0.0))
GRIP_L = Vector((0.0, min(v.y for v in hv) + 0.09, 0.0))
log("hammer face local", tuple(round(x, 3) for x in FACE_L), "grip local", tuple(round(x, 3) for x in GRIP_L))
STRIKE = Vector((WB.location.x + 0.03, WB.location.y, WB.location.z + 0.012))
def hammer_strike_matrix():
    yw = Vector((0.0, 1.0, -0.22)).normalized()          # handle -> head points away from the smith, a little down
    xw = Vector((0, 0, -1)); xw = (xw - yw * xw.dot(yw)).normalized()   # face normal down onto the blade
    zw = xw.cross(yw)
    R = Matrix((xw, yw, zw)).transposed().to_4x4()
    return Matrix.Translation(STRIKE - R.to_3x3() @ FACE_L) @ R
HAM.rotation_mode = 'QUATERNION'
def smith_pose(f, lean, head=(18, 0), twist=0.0):
    SMITH_H.key_root(f, Vector((SEAT.x, SEAT.y + 0.02, SEAT.z + 0.10)), yaw=180.0, flex=0)
    SMITH_H.key_spine(f, flex=lean, twist=twist, head=head)
F_REF = 700
smith_pose(F_REF, 22, (26, 0))
for f in (1, F_END):
    key_pole(SMITH, "R", f, Vector((WX + 0.6, WY - 0.45, GZ + 0.6))); key_pole(SMITH, "L", f, Vector((WX - 0.6, WY - 0.45, GZ + 0.6)))
HAM.matrix_world = hammer_strike_matrix(); upd(); key_basis(HAM, 1, HAM.matrix_world.copy())
sc.frame_set(F_REF)
gp = HAM.matrix_world @ GRIP_L
rep = grip_object(SMITH, "R", F_REF, HAM, gp, Vector((-1, 0, 0)), finger_dir=Vector((0, 0, -1)))
log("smith grip", rep)
for j in (1, 2, 3):   # the index touched the handle first and stayed open: curl it like the middle finger
    q = SMITH.pose.bones["finger3-%d.R" % j].rotation_quaternion.copy(); pb = SMITH.pose.bones["finger2-%d.R" % j]
    pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=F_REF, group=pb.name)
sc.frame_set(F_REF); upd()
M_IK = SMITH.matrix_world @ SMITH.pose.bones["IK_hand.R"].matrix
wr = SMITH.matrix_world @ SMITH.pose.bones["wrist.R"].head
log("smith wrist vs IK at strike (mm)", round((wr - M_IK.translation).length * 1000, 1))
# hammer rides the right hand (Child Of the wrist bone) from frame 1
c = HAM.constraints.new('CHILD_OF'); c.target = SMITH; c.subtarget = "wrist.R"; upd()
c.inverse_matrix = (SMITH.matrix_world @ SMITH.pose.bones["wrist.R"].matrix).inverted() @ HAM.matrix_world @ HAM.matrix_basis.inverted() if False else (SMITH.matrix_world @ SMITH.pose.bones["wrist.R"].matrix).inverted()
upd()
PIV = M_IK.translation + Vector((0.0, -0.26, 0.10))     # roughly the elbow: the forearm swings the hammer up and down
def swing_M(deg):
    return Matrix.Translation(PIV) @ Matrix.Rotation(R_(deg), 4, 'X') @ Matrix.Translation(-PIV) @ M_IK
def strikes(f0, f1, period=26):
    f = f0; n = 0
    while f + period <= f1:
        for df, sw in ((0, 0), (4, 10), (12, 48), (19, 30), (period, 0)):
            key_ik_world(SMITH, "R", f + df, swing_M(sw))
        n += 1; f += period
    key_ik_world(SMITH, "R", f, swing_M(0))
    return n
key_ik_world(SMITH, "R", 1, swing_M(0))
hits = strikes(F_REF, 1012) + strikes(2038, 2205)
log("smith strikes", hits)
# contact audit: hammer face to the blade on every strike frame
sc.frame_set(F_REF); upd(); log("strike face gap mm", round(((HAM.matrix_world @ FACE_L) - STRIKE).length * 1000, 1))
# tongs: jaws clamp the tail of the work blade on the anvil, handles run back toward his left hand
TONG = O["W_Tongs"]; TB0 = O["W_TongBar0"]
jaw = Vector((WB.location.x - 0.13, WB.location.y, WB.location.z + 0.006))
hdir = Vector((-0.80, -0.60, 0.12)).normalized()
TONG.matrix_world = Matrix.Translation(jaw) @ Vector((1, 0, 0)).rotation_difference(hdir).to_matrix().to_4x4(); upd()
for f in (1, F_REF, 1012, 2038, 2205):
    sc.frame_set(f); upd()
    hp = TONG.matrix_world @ Vector((0.36, 0.0, 0.06))
    rep_l = grip_object(SMITH, "L", f, TB0, hp, Vector((0, 0, -1)))
    apply_pose(SMITH, "L", "wrap_grip", f, amount=0.6)
    if f == F_REF: log("tong grip", rep_l)
for f, ln, hd in ((700, 20, (26, 0)), (800, 24, (30, 6)), (900, 20, (24, -4)), (1012, 22, (26, 0)), (2038, 22, (28, 0)), (2120, 26, (30, 4)), (2205, 22, (26, 0))):
    smith_pose(f, ln, hd)
blinks(SMITH, [760, 880, 2080, 2170]); key_face(SMITH, 700, jaw=0.1, brow=-0.3, squint=0.3); key_face(SMITH, 2038, jaw=0.15, brow=-0.4, squint=0.4)
vis_range(SMITH, 600, 1013)
# second appearance handled by keys: visible again 2038-2206
for o in [SMITH] + list(SMITH.children):
    o.hide_render = o.hide_viewport = False
    for k in ("hide_render", "hide_viewport"): o.keyframe_insert(k, frame=2030)
    o.hide_render = o.hide_viewport = True
    for k in ("hide_render", "hide_viewport"): o.keyframe_insert(k, frame=2206)
    set_interp(o, 'CONSTANT', "hide")
# work blade: bronze (golden) in the first visit, glowing meteoric iron in the second
mb = bpy.data.materials["HotIron"]; pb_ = mb.node_tree.nodes["Principled BSDF"]
for f, col_, st in ((600, (1.0, 0.55, 0.15), 1.5), (1012, (1.0, 0.55, 0.15), 1.5), (2030, (1.0, 0.40, 0.06), 9.0), (2205, (1.0, 0.35, 0.05), 7.0)):
    pb_.inputs["Emission Color"].default_value = (*col_, 1); pb_.inputs["Emission Strength"].default_value = st
    pb_.inputs["Emission Color"].keyframe_insert("default_value", frame=f); pb_.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
pb_.inputs["Base Color"].default_value = (0.8, 0.45, 0.15, 1); pb_.inputs["Metallic"].default_value = 1.0
# sparks at every strike (small emissive beads on ballistic arcs, keyed)
SPARK_M = bpy.data.materials.new("Spark"); SPARK_M.use_nodes = True
SPARK_M.node_tree.nodes.clear(); e_ = SPARK_M.node_tree.nodes.new("ShaderNodeEmission"); e_.inputs[0].default_value = (1.0, 0.7, 0.25, 1); e_.inputs[1].default_value = 30
o_ = SPARK_M.node_tree.nodes.new("ShaderNodeOutputMaterial"); SPARK_M.node_tree.links.new(e_.outputs[0], o_.inputs[0])
def spark_burst(f, origin, n=10, tag="s"):
    for i in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.006, location=origin)
        sp = bpy.context.active_object; sp.name = "Spark_%s_%d_%d" % (tag, f, i); sp.data.materials.append(SPARK_M); sp.visible_shadow = False
        for c_ in list(sp.users_collection): c_.objects.unlink(sp)
        bpy.data.collections["Workshop"].objects.link(sp)
        v = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.6, 1.6))).normalized() * rnd.uniform(1.2, 2.6)
        life = rnd.randint(10, 22)
        for k in range(0, life + 1, 2):
            t = k / 60.0; sp.location = Vector(origin) + v * t + Vector((0, 0, -4.9 * t * t)); sp.keyframe_insert("location", frame=f + k)
        sp.scale = (1, 1, 1); sp.keyframe_insert("scale", frame=f + life - 3); sp.scale = (0.01,) * 3; sp.keyframe_insert("scale", frame=f + life)
        vis_range(sp, f, f + life + 1)
for f0, f1, tag in ((700, 1012, "b"), (2038, 2205, "i")):
    f = f0
    while f + 26 <= f1:
        spark_burst(f + 13, STRIKE + Vector((0, 0, 0.01)), n=8 if tag == "b" else 14, tag=tag); f += 26

# ---------------- SCIENTIST (lab, f1238-1537): behind the bench, hands braced on it, watches the scan, leans to the monitor
LX = 400.0
SP = (LX - 0.35, 0.78, 0.0)
for f in (1, F_END):
    feet(SCI_H, f, SP, 0.0)
    key_pole(SCI, "R", f, Vector((SP[0] - 0.55, SP[1] + 0.5, 1.0))); key_pole(SCI, "L", f, Vector((SP[0] + 0.55, SP[1] + 0.5, 1.0)))
for f, flex, tw, hd in ((1238, 16, 0, (24, 0)), (1300, 18, -4, (26, 6)), (1370, 14, -6, (8, -8)), (1410, 8, -10, (-6, -22)), (1480, 8, -12, (-8, -26)), (1537, 8, -12, (-8, -26))):
    stand(SCI_H, f, SP, 0.0, flex=flex, twist=tw, head=hd, crouch=0.02)
for f in (1238, 1537):
    place_hand(SCI, "L", f, Vector((LX - 0.05, 0.30, 0.92)), Vector((0, 0, -1)), Vector((0.1, -1, 0)), skin=0.012)
    place_hand(SCI, "R", f, Vector((LX - 0.65, 0.30, 0.92)), Vector((0, 0, -1)), Vector((-0.1, -1, 0)), skin=0.012)
    apply_pose(SCI, "L", "relaxed", f); apply_pose(SCI, "R", "relaxed", f)
blinks(SCI, [1270, 1350, 1460]); key_face(SCI, 1238, brow=0.2); key_face(SCI, 1380, brow=0.4, jaw=0.1); key_face(SCI, 1430, brow=1.0, jaw=0.6, squint=0.0); key_face(SCI, 1537, brow=0.9, jaw=0.35, smile=0.1)
vis_range(SCI, 1000, 1540)
# the scientist first visits the museum: leans in at the case (hands relaxed), then the lab
MP = (300.0 + 0.0, -0.78)
for f in (1000, 1237): feet(SCI_H, f, MP, 180.0)
for f, flex, hd in ((1000, 18, (18, 0)), (1100, 26, (24, 8)), (1180, 28, (26, -6)), (1237, 26, (24, 0))):
    stand(SCI_H, f, (MP[0], MP[1], 0.0), 180.0, flex=flex, head=hd, crouch=0.02)
    hang_hands(SCI, SCI_H, f, 180.0)
for f in (1238,): feet(SCI_H, f, SP, 0.0)
const_at(SCI, 1237)
# gantry scan + screen reveal
GAN = O["L_Gantry"]; rv = bpy.data.materials["ScanScreen"].node_tree.nodes["ScanReveal"].outputs[0]
for f, gx, r in ((1238, LX - 0.62, 0.0), (1262, LX - 0.62, 0.0), (1420, LX + 0.22, 1.02), (1537, LX + 0.22, 1.02)):
    GAN.location.x = gx; GAN.keyframe_insert("location", index=0, frame=f)
    rv.default_value = r; rv.keyframe_insert("default_value", frame=f)
beam = O["L_ScanBeam"]; vis_range(beam, 1262, 1421)

# ================================================================== TOMB torches flicker; tomb dressing visibility
for i in range(4):
    fl, lt = O["TorchFlame%d" % i], O["TorchLight%d" % i]
    for f in range(1, F_END + 1, 6):
        k = 1.0 + 0.18 * math.sin(f * 0.37 + i * 1.7) + 0.1 * math.sin(f * 1.31 + i)
        lt.data.energy = 160 * k; lt.data.keyframe_insert("energy", frame=f)
        fl.scale = (1.0, 1.0, 2.0 * k); fl.keyframe_insert("scale", frame=f)

# ================================================================== VALLEY: time-lapse (sun arcs, sky cycles, sand drift), meteor fall + impact, night ending
SUN, SUND, MOON, STARS = O["Sun"], O["SunDisc"], O["MoonLight"], O["V_StarDome"]
ramp = sc.world.node_tree.nodes["SkyRamp"].color_ramp; bgw = sc.world.node_tree.nodes["Background"]
DAY = ((0.70, 0.88, 1.0), (0.05, 0.38, 0.95)); DUSK = ((1.0, 0.55, 0.25), (0.35, 0.22, 0.55)); NIGHT = ((0.22, 0.16, 0.50), (0.04, 0.07, 0.30))
def key_sky(f, pal, strength=0.8, sun_e=5.0, moon_e=0.0):
    ramp.elements[0].color = (*pal[0], 1); ramp.elements[1].color = (*pal[1], 1)
    ramp.elements[0].keyframe_insert("color", frame=f); ramp.elements[1].keyframe_insert("color", frame=f)
    bgw.inputs["Strength"].default_value = strength; bgw.inputs["Strength"].keyframe_insert("default_value", frame=f)
    SUN.data.energy = sun_e; SUN.data.keyframe_insert("energy", frame=f); MOON.data.energy = moon_e; MOON.data.keyframe_insert("energy", frame=f)
def key_sun(f, az, el):
    d = Vector((math.cos(R_(el)) * math.sin(R_(az)), math.cos(R_(el)) * math.cos(R_(az)), math.sin(R_(el))))
    SUN.rotation_mode = 'XYZ'; SUN.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); SUN.keyframe_insert("rotation_euler", frame=f)
    SUND.location = Vector((0, 10, GZ)) + d * 600; SUND.keyframe_insert("location", frame=f)
# frames 493-687: two fast days (sun across the northern sky behind the cliff), then day for the workshop
TL0, TL1 = BF["B3"]["f0"], BF["B3"]["f1"]
key_sky(1, DAY); key_sun(1, 20, 18)
for k in range(0, 2):
    a = TL0 + 20 + k * 87
    key_sun(a, -80, 2); key_sky(a, DUSK, 0.8, 1.5)
    key_sun(a + 25, -30, 30); key_sky(a + 25, DAY, 0.9, 5.5)
    key_sun(a + 50, 30, 34); key_sky(a + 50, DAY, 0.9, 5.5)
    key_sun(a + 75, 80, 3); key_sky(a + 75, DUSK, 0.8, 1.5)
    key_sky(a + 86, NIGHT, 0.35, 0.0, 0.8); key_sun(a + 86, 100, -10)
key_sky(TL0, DAY); key_sun(TL0, 8, 40)   # the frame the camera comes out of the sun: disc high in the north
key_sun(TL0 + 194, -60, 30); key_sky(TL0 + 194, DAY, 0.9, 5.5)
key_sun(1012, -50, 35); key_sky(1012, DAY)
# meteor fall in the desert: dusk-gold afternoon
key_sky(1700, DAY); key_sun(1700, 150, 25); key_sky(2037, DAY); key_sun(2037, 150, 25)
key_sky(2280, NIGHT, 1.0, 0.0, 2.0); key_sun(2280, 150, -20)
vis_range(STARS, 2280, F_END + 1)
set_interp(SUN, 'LINEAR'); set_interp(SUND, 'LINEAR')
DRIFT = O["V_SandDrift"]
for f, z in ((1, GZ - 1.6), (TL0, GZ - 1.6), (TL1, GZ - 0.2), (F_END, GZ - 0.2)):
    DRIFT.location.z = z; DRIFT.keyframe_insert("location", index=2, frame=f)
# meteor fall + impact
FALL, FTR, FB, DUST, CR = O["V_FallingMeteor"], O["V_FallTrail"], O["V_Fireball"], O["V_DustRing"], O["V_CraterRim"]
IMP = Vector((-30.0, -150.0, GZ)); F_IMP = 1935; F_FALL0 = 1645
START = IMP + Vector((180.0, 260.0, 330.0))
dirv = (IMP - START).normalized()
def fall_at(f):
    u = max(0.0, min(1.0, (f - F_FALL0) / (F_IMP - F_FALL0))); return START.lerp(IMP + Vector((0, 0, 0.8)), u ** 1.15)
for f in range(F_FALL0, F_IMP + 1, 3):
    u = (f - F_FALL0) / (F_IMP - F_FALL0); FALL.location = START.lerp(IMP + Vector((0, 0, 0.8)), u ** 1.15); FALL.keyframe_insert("location", frame=f)
    FALL.rotation_euler = (f * 0.05, f * 0.03, 0); FALL.keyframe_insert("rotation_euler", frame=f)
FTR.rotation_mode = 'QUATERNION'; FTR.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(-dirv)
FTR.scale = (3.0, 3.0, 6.0); c = FTR.constraints.new('COPY_LOCATION'); c.target = FALL
FTR.data = FTR.data.copy()
for v in FTR.data.vertices: v.co.z += 5.2      # trail extends behind the meteor
vis_range(FALL, F_FALL0, F_IMP + 2); vis_range(FTR, F_FALL0, F_IMP + 1)
for nm in ("V_FallTrail_Core",):
    o_ = O[nm]; o_.rotation_mode = 'QUATERNION'; o_.rotation_quaternion = FTR.rotation_quaternion
    o_.constraints.new('COPY_LOCATION').target = FALL; vis_range(o_, F_FALL0, F_IMP + 1)
O["V_FallTrail_Core"].scale = (1.0, 1.0, 5.0)
# sparks shedding off the meteor (keyed, drift back along the trail and fade)
for i in range(40):
    f0 = F_FALL0 + rnd.randint(0, F_IMP - F_FALL0 - 12)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.12, location=(0, 0, -300)); sp = bpy.context.active_object; sp.name = "V_MetSpark%d" % i
    sp.data.materials.append(SPARK_M); sp.visible_shadow = False
    for c_ in list(sp.users_collection): c_.objects.unlink(sp)
    bpy.data.collections["Valley"].objects.link(sp)
    off = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * 1.5
    for k in range(0, 13, 3):
        sp.location = fall_at(f0 + k) - dirv * (4 + k * 1.4) + off * (1 + k * 0.15); sp.keyframe_insert("location", frame=f0 + k)
    vis_range(sp, f0, f0 + 13)
VOLP = O["V_DustVolume"]; VOLP.location = IMP + Vector((0, 0, 2))
for f, r, h in ((F_IMP, 1.0, 1.0), (F_IMP + 15, 14, 10), (F_IMP + 50, 26, 22), (2040, 32, 30)):
    VOLP.scale = (r, r, h); VOLP.location = IMP + Vector((0, 0, h * 1.05)); VOLP.keyframe_insert("scale", frame=f); VOLP.keyframe_insert("location", frame=f)
vis_range(VOLP, F_IMP, 2038)
for n_ in ["V_Plume%d" % i for i in range(6)] + ["V_DustRing"]: bpy.data.objects.remove(O[n_], do_unlink=True)   # replaced by the volume plume

FB.location = IMP + Vector((0, 0, 1.0)); CR.location = IMP + Vector((0, 0, -0.2))
for f, s in ((F_IMP, 0.5), (F_IMP + 8, 6.0), (F_IMP + 30, 8.0), (F_IMP + 70, 7.0), (2040, 6.0)):
    FB.scale = (s, s, s * 0.8); FB.keyframe_insert("scale", frame=f)
vis_range(FB, F_IMP, 2038); vis_range(CR, F_IMP, 2038)
RING = O["V_Shockwave"]; RING.location = IMP + Vector((0, 0, 0.6))
for f, sc_ in ((F_IMP, 1.0), (F_IMP + 12, 35.0), (F_IMP + 40, 90.0)):
    RING.scale = (sc_, sc_, 0.4 + sc_ * 0.02); RING.keyframe_insert("scale", frame=f)
vis_range(RING, F_IMP, F_IMP + 41)
for i in range(0):
    pl = O["V_Plume%d" % i]; ang = i * 1.047; off = Vector((math.cos(ang) * 3, math.sin(ang) * 3, 0))
    for f, u in ((F_IMP + 2, 0.0), (F_IMP + 25, 0.5), (2040, 1.0)):
        pl.location = IMP + off * (1 + 2 * u) + Vector((0, 0, 2 + 26 * u * (0.7 + 0.1 * i))); pl.keyframe_insert("location", frame=f)
        r = 1 + 9 * u; pl.scale = (r, r, r * 1.2); pl.keyframe_insert("scale", frame=f)
    vis_range(pl, F_IMP + 2, 2038)
GLOW = O["V_CraterGlow"]; GLOW.location = IMP + Vector((0, 0, 0.25)); vis_range(GLOW, F_IMP, 2038)
CR.scale = (1.4, 1.4, 0.5)
for i, d_ in enumerate(O[n] for n in sorted(n for n in O.keys() if n.startswith("V_Debris"))):
    v = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.8, 1.8))).normalized() * rnd.uniform(25, 45)
    for k in range(0, 100, 4):
        t = k / 60.0; p_ = IMP + Vector((0, 0, 1)) + v * t + Vector((0, 0, -9.8 * t * t))
        p_.z = max(p_.z, GZ + 0.3); d_.location = p_; d_.keyframe_insert("location", frame=F_IMP + k)
        d_.rotation_euler = (k * 0.2, k * 0.13, 0); d_.keyframe_insert("rotation_euler", frame=F_IMP + k)
    vis_range(d_, F_IMP, 2038)
# shooting star in the ending
SH = O["ShootingStar"]; SH.rotation_mode = 'QUATERNION'
s0 = Vector(NP) + Vector((-45, -130, 95)); s1 = Vector(NP) + Vector((25, -150, 60)); sd_ = (s1 - s0).normalized()
SH.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(-sd_)
for f, u in ((2390, 0.0), (2470, 1.0)):
    SH.location = s0.lerp(s1, u); SH.keyframe_insert("location", frame=f)
vis_range(SH, 2390, 2471)
SH2 = SH.copy(); SH2.name = "ShootingStar2"; bpy.data.collections["Valley"].objects.link(SH2); SH2.animation_data_clear()
a2, b2 = Vector(NP) + Vector((40, -140, 105)), Vector(NP) + Vector((-30, -160, 70)); SH2.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(-(b2 - a2).normalized())
for f, u in ((2470, 0.0), (2535, 1.0)):
    SH2.location = a2.lerp(b2, u); SH2.keyframe_insert("location", frame=f)
vis_range(SH2, 2470, 2536)

# ---------------- ONLOOKER (f1641-2037): the smith, standing in the open desert, watches the meteorite fall and strike
def ground_hit(x, y):
    g = O["V_Ground"]; ge = g.evaluated_get(bpy.context.evaluated_depsgraph_get()); mi = g.matrix_world.inverted()
    ok, loc, nor, idx = ge.ray_cast(mi @ Vector((x, y, GZ + 300)), (mi.to_3x3() @ Vector((0, 0, -1))).normalized())
    return (g.matrix_world @ loc).z if ok else GZ
hz = Vector((START.x - IMP.x, START.y - IMP.y, 0)).normalized()          # horizontal: impact -> where it came from
sz = Vector((hz.y, -hz.x, 0))
ONL = IMP + hz * 158 + sz * 200                                          # side-on to the whole path: start and impact both in front
ONL.z = ground_hit(ONL.x, ONL.y); GZ_BOX.append((ONL.x, ONL.y, 2.0, ONL.z))
MID = IMP + hz * 158
FWD2 = Vector((MID.x - ONL.x, MID.y - ONL.y, 0)).normalized()
YAW2 = math.degrees(math.atan2(FWD2.x, -FWD2.y))
log("onlooker", tuple(round(x, 1) for x in ONL), "yaw", round(YAW2, 1))
def look_angles(f):
    tgt = fall_at(f) if f < F_IMP else IMP + Vector((0, 0, 6))
    d = tgt - (ONL + Vector((0, 0, 1.6))); dh = Vector((d.x, d.y, 0))
    yaw_off = math.degrees(math.atan2(FWD2.cross(dh.normalized()).z, FWD2.dot(dh.normalized())))
    elev = math.degrees(math.atan2(d.z, dh.length)); return yaw_off, elev
# which sign of head yaw turns the head to the left (+Z rotation)?
stand(SM2_H, 5, (ONL.x, ONL.y, ONL.z), YAW2, head=(0, 0)); sc.frame_set(5); upd(); h0 = SM2.pose.bones["head"].matrix.to_3x3()
stand(SM2_H, 5, (ONL.x, ONL.y, ONL.z), YAW2, head=(0, 20)); sc.frame_set(5); upd(); h1 = SM2.pose.bones["head"].matrix.to_3x3()
YS = 1.0 if (h1 @ h0.inverted()).to_euler().z > 0 else -1.0
for f in (1, F_END):
    feet(SM2_H, f, (ONL.x, ONL.y), YAW2)
for f in (1641, 1700, 1760, 1820, 1880, 1935, 1960, 2000, 2037):
    yo, el = look_angles(f)
    stand(SM2_H, f, (ONL.x, ONL.y, ONL.z), YAW2, flex=-min(10, el * 0.15), twist=YS * yo * 0.35, head=(-min(35, el * 0.75), YS * yo * 0.55))
    hang_hands(SM2, SM2_H, f, YAW2)
key_face(SM2, 1641, brow=0.5, jaw=0.2); key_face(SM2, 1760, brow=1.0, jaw=0.6, squint=0.0); key_face(SM2, 1935, brow=1.0, jaw=0.7, squint=0.5)
key_face(SM2, 2037, brow=0.8, jaw=0.4, squint=0.3); blinks(SM2, [1690, 1850, 1990])
for o in [SM2] + list(SM2.children): vis_range(o, 1641, 2038)
# warm flickering fall-light on his face (the meteor's glow), then the impact flash
fl = bpy.data.lights.new("OnlookerGlow", 'AREA'); fl.size = 1.5; fl.color = (1.0, 0.55, 0.22)
FLO = bpy.data.objects.new("OnlookerGlow", fl); bpy.data.collections["Valley"].objects.link(FLO)
for f in range(1641, 2038, 6):
    yo, el = look_angles(f); hd_ = ONL + Vector((0, 0, 1.6))
    d = (Matrix.Rotation(R_(yo), 3, 'Z') @ FWD2); d.z = math.tan(R_(min(el, 60))); d.normalize()
    FLO.location = hd_ + d * 2.5; FLO.keyframe_insert("location", frame=f)
    FLO.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); FLO.keyframe_insert("rotation_euler", frame=f)
    e = 20 + 80 * min(1.0, max(0.0, (f - 1641) / 290)) + rnd.uniform(-15, 15)
    if F_IMP <= f < F_IMP + 30: e = 400
    fl.energy = e; fl.keyframe_insert("energy", frame=f)
vis_range(FLO, 1641, 2038)
# ================================================================== SPACE: the meteorite tumbles, then dives and ignites
MET = O["Meteorite"]; TR = O["S_Trail"]; SX = 2000.0
MET.rotation_mode = 'XYZ'
for f, rz, z in ((1537, 0, 0), (1600, R_(-8), 0), (1687, R_(-40), -2), (1770, R_(-90), -40)):
    MET.rotation_euler = (0, 0, rz); MET.keyframe_insert("rotation_euler", frame=f)
    MET.location = (SX, 0, z); MET.keyframe_insert("location", frame=f)
mm = [m for m in MET.data.materials if m and m.name != "MeteorCut"][0]
pm = [n for n in mm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
pm.inputs["Emission Color"].default_value = (1.0, 0.4, 0.08, 1)
for f, e in ((1, 0.0), (1690, 0.0), (1740, 3.0), (1770, 6.0), (F_END, 6.0)):
    pm.inputs["Emission Strength"].default_value = e; pm.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
TR.rotation_euler = (0, 0, 0); c = TR.constraints.new('COPY_LOCATION'); c.target = MET
TR.data = TR.data.copy()
for v in TR.data.vertices: v.co.z += 5.4
for f, s in ((1690, 0.05), (1730, 0.6), (1770, 0.9)):
    TR.scale = (s, s, s * 3.0); TR.keyframe_insert("scale", frame=f)
vis_range(TR, 1690, 1691)
co_ = O["S_Trail_Core"]; co_.constraints.new('COPY_LOCATION').target = MET; vis_range(co_, 1690, 1691)

for f, s_ in ((1690, 0.03), (1730, 0.3), (1770, 0.45)):
    co_.scale = (s_, s_, s_ * 3.0); co_.keyframe_insert("scale", frame=f)
for n in ("S_Earth", "S_Clouds", "S_Atmosphere", "S_StarDome", "Meteorite"):
    vis_range(O[n], 1500, 1641)
SS = O["S_Sun"]
for f, e in ((1, 0.0), (1536, 0.0), (1537, 5.0), (1640, 5.0), (1641, 0.0)):
    SS.data.energy = e; SS.data.keyframe_insert("energy", frame=f)
for fc in iter_fcurves(SS.data.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
FALL.scale = (3.0, 3.0, 3.0); bpy.data.objects.remove(FTR, do_unlink=True)

# ================================================================== MUSEUM: decades pass (window light cycles)
MS = O["M_SunBeam"]; WG = bpy.data.materials["WindowGlow"].node_tree.nodes["Emission"]
F_MU0, F_MU1 = BF["B5"]["f0"], BF["B5"]["f1"]
for k in range(0, 7):
    f = F_MU0 + k * 34
    MS.data.energy = 2500 if k % 2 == 0 else 60; MS.data.keyframe_insert("energy", frame=f)
    WG.inputs[0].default_value = (0.85, 0.93, 1.0, 1) if k % 2 == 0 else (0.15, 0.2, 0.55, 1); WG.inputs[0].keyframe_insert("default_value", frame=f)
    MS.location = (300 - 5.5, -1.5 + 3.0 * (k % 2 == 0) * (k / 6), 4.2); MS.keyframe_insert("location", frame=f)

for m in bpy.data.materials:
    if m.node_tree and "Flicker" in m.node_tree.nodes:
        fl_ = m.node_tree.nodes["Flicker"].inputs["Location"]
        for f in (1, F_END):
            fl_.default_value = (0, 0, -0.08 * f) if "Dust" not in m.name else (0, 0, -0.01 * f); fl_.keyframe_insert("default_value", frame=f)
        for fc in iter_fcurves(m.node_tree.animation_data.action):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
# ================================================================== the ONE camera
cam_d = bpy.data.cameras.new("CAM_Film"); cam_d.lens = 28; cam_d.sensor_fit = 'AUTO'; cam_d.sensor_width = 36; cam_d.clip_start = 0.02; cam_d.clip_end = 3000
cam_d.dof.use_dof = False
CAM = bpy.data.objects.new("CAM_Film", cam_d); sc.collection.objects.link(CAM); sc.camera = CAM
TGT = bpy.data.objects.new("CAM_Target", None); sc.collection.objects.link(TGT)
tt = CAM.constraints.new('TRACK_TO'); tt.target = TGT; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
def P(*a): return Vector(a)
sc.frame_set(1); upd()
def bone_w(rig, b): return rig.matrix_world @ rig.pose.bones[b].head
def arch_head(f): sc.frame_set(f); return bone_w(ARCH, "head") + Vector((0, 0, 0.08))
DG = Vector(DAG.location)
FL1 = O["TorchFlame1"].location.copy()
# workshop / museum / lab daggers: macro framings relative to each dagger (same framing = seamless match)
def macro(dag, back=0.12, up=0.16, side=0.0):
    c_ = dag.matrix_world.translation; return (c_ + Vector((side, -back, up)), c_ + Vector((0.03, 0, 0)))
DW, DM, DL = O["Dagger_Workshop"], O["Dagger_Museum"], O["Dagger_Lab"]
SEG = []   # list of segments: each a list of (frame, cam_pos, target, lens)
sc.frame_set(300); AH = arch_head(300)
SMH = bone_w(SMITH, "head") if False else None
def headw(rig, f): sc.frame_set(f); return bone_w(rig, "head") + Vector((0, 0, 0.07))
SMH = headw(SMITH, 830); SCH = headw(SCI, 1380); AHD = headw(ARCH, 600); SCHM = headw(SCI, 1150); NPH = headw(ARCH, 2400); log("heads", AH, SMH, SCH, AHD, SCHM, NPH)
# cool moonlight fill on his face for the night ending (from the camera side)
ml = bpy.data.lights.new("MoonFill", 'AREA'); ml.size = 1.2; ml.energy = 35; ml.color = (0.62, 0.72, 1.0)
MLO = bpy.data.objects.new("MoonFill", ml); bpy.data.collections["Valley"].objects.link(MLO)
MLO.location = NPH + Vector((0.9, 2.2, 0.6)); MLO.rotation_euler = (NPH - MLO.location).to_track_quat('-Z', 'Y').to_euler()
vis_range(MLO, 2280, F_END + 1)
SEG.append([
    (1, P(-1.30, 0.30, 1.48), P(-0.86, 0.0, 0.98), 35, 4.0),      # the gold mask gleaming in torchlight, the linen tearing back beyond
    (70, P(-1.10, 0.55, 1.50), P(-0.55, -0.1, 0.98), 30),         # pull along: mask in the foreground, the archaeologist pulling
    (150, P(-0.45, 0.62, 1.40), P(0.05, -0.25, 1.0), 26),       # gliding down the body with the hand pulling the hem
    (220, P(0.06, 0.36, 1.13), DG + P(0.02, -0.05, 0.03), 30, 2.8),          # low on the revealed dagger
    (300, AH + P(0.22, 0.85, -0.04), AH + P(0, 0, -0.10), 40, 2.8),      # rise to his awed face across the mummy
    (369, P(0.85, 0.65, 1.28), DG.lerp(AH, 0.35), 28),           # orbit
    (432, DG + P(0.10, 0.17, 0.11), DG + P(0.04, 0, 0), 30, 2.8),  # push into the blade (macro)
    (470, P(1.35, 1.55, 1.85), FL1, 40),                         # rise to the torch flame
    (492, FL1 + P(0, -0.42, 0.04), FL1, 60)])                    # flame fills the frame
TOMB_EXIT = 492
SUN0 = Vector((0, 10, GZ)) + Vector((math.cos(R_(40)) * math.sin(R_(8)), math.cos(R_(40)) * math.cos(R_(8)), math.sin(R_(40)))) * 600
CV = P(4.0, -26.0, GZ + 5.0)
CLIFFTOP = P(0, 30, GZ + 24)
SEG.append([
    (493, CV + P(0, 3, -1.0), CLIFFTOP.lerp(SUN0, 0.02), 60),         # out of the torch fire: the sun blazing over the cliff
    (528, P(DOORP[0] + 1.3, DOORP[1] - 5.2, GZ + 1.7), P(DOORP[0], DOORP[1] + 1.0, GZ + 1.5), 30),   # the archaeologist at the door
    (580, AHD + P(0.75, -1.6, -0.15), AHD + P(0, 0, -0.12), 40, 2.8),     # close on him while the days race by (light sweeping)
    (640, AHD + P(-0.70, -1.5, -0.20), AHD + P(0, 0, -0.15), 40, 2.8),
    (687, P(DOORP[0] + 1.0, DOORP[1] - 4.4, GZ + 1.8), P(DOORP[0], DOORP[1], GZ + 1.2), 28),     # sand drifts over the door
    (745, P(WX + 4.2, WY - 2.0, GZ + 2.4), P(WX, WY + 0.4, GZ + 0.9), 26),     # around the open corner, under the awning
    (830, SMH + P(0.55, 1.25, -0.05), SMH + P(0.05, 0.2, -0.25), 30),    # the smith hammering bronze, face
    (900, P(WX - 0.6, WY + 1.4, GZ + 1.35), STRIKE + P(-0.05, 0, 0.02), 35, 2.8),
    (930, P(WX - 1.2, WY + 0.5, GZ + 1.65), P(WX - 1.8, WY + 1.5, GZ + 0.8), 30),   # macro on the strike, sparks
    (960, P(WX - 1.6, WY + 0.75, GZ + 1.25), P(WX - 1.9, WY + 1.6, GZ + 0.78), 28),   # bronze, copper and gold
    (1012, macro(DW)[0], macro(DW)[1], 30, 2.8)])
SEG.append([
    (1013, macro(DM)[0], macro(DM)[1], 30, 2.8),
    (1045, DM.location + P(0.0, -0.16, 0.78), DM.location + P(0.02, 0, 0), 30, 4.0),     # up out of the open-top case
    (1105, SCHM + P(-0.95, 1.30, 0.05), SCHM.lerp(DM.location, 0.3), 30),       # her face 3/4 as she leans in over the case
    (1175, SCHM + P(0.85, 1.35, 0.10), SCHM.lerp(DM.location, 0.3), 30),
    (1210, DM.location + P(0.0, -0.16, 0.78), DM.location + P(0.02, 0, 0), 30, 4.0),
    (1237, macro(DM)[0], macro(DM)[1], 30, 2.8)])
SCR = O["L_Screen"]
def scr_c(): sc.frame_set(1500); return SCR.matrix_world.translation.copy(), (SCR.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
SCC, SCN = scr_c()
SEG.append([
    (1238, macro(DL)[0], macro(DL)[1], 30, 2.8),
    (1262, P(LX - 0.15, -1.50, 1.22), P(LX - 0.2, -0.27, 1.08), 30),                  # the scanner case: the logo reads in full
    (1400, P(LX - 0.22, -1.42, 1.21), P(LX - 0.2, -0.27, 1.09), 30),
    (1432, SCH + P(0.20, -0.95, -0.10), SCH + P(0, 0, -0.10), 45, 2.8),      # close on her face over the scanner
    (1468, SCH + P(0.35, -0.85, -0.12), SCH + P(0, 0, -0.10), 50, 2.8),      # her eyes widen
    (1503, SCC + SCN * 1.3 + P(0.1, -0.2, 0.30), SCC.lerp(SCH, 0.35), 26),
    (1537, SCC + SCN * 1.0 + P(0.2, -0.35, 0.15), SCC.lerp(SCH, 0.3), 26)])     # monitor + her, the pattern on screen
WR = float(O["Meteorite"].get("win_r", 0.12)); WIN = Vector(O["Meteorite"]["window"]) + Vector((SX, 0, 0)) if "window" in O["Meteorite"] else Vector((SX, -0.3, 0))
SEG.append([
    (1538, WIN + P(0.0, -WR * 4.0, WR * 0.6), WIN, 35, 4.0),     # the same pattern, now a polished window in a pitted meteorite
    (1600, P(SX + 1.0, -2.4, 0.6), P(SX, 0, 0), 30),
    (1640, P(SX + 1.4, -2.9, 1.4), P(SX, 0, -0.8), 28)])          # Earth below (2 s of space in all)
def fall_at(f):
    u = max(0.0, min(1.0, (f - F_FALL0) / (F_IMP - F_FALL0))); return START.lerp(IMP + Vector((0, 0, 0.8)), u ** 1.15)
# the onlooker: over his shoulder as the streak comes down, his awed face, then the impact past him
RT2 = FWD2.cross(Vector((0, 0, 1)))
def in_frame(cam, head, tgt, lim=20.0):
    a_ = (head - cam).normalized(); b_ = (tgt - cam).normalized(); t_ = tgt
    for _ in range(12):
        if math.degrees(a_.angle(b_)) <= lim: break
        t_ = t_.lerp(head, 0.25); b_ = (t_ - cam).normalized()
    return t_
segA = []
for f in (1641, 1675, 1710, 1745):
    H2 = headw(SM2, f); c_ = H2 - FWD2 * 1.5 - RT2 * 0.55 + P(0, 0, -0.55)
    segA.append((f, c_, in_frame(c_, H2, H2 + (fall_at(f) - H2).normalized() * 6.0, 24.0), 24))
SEG.append(segA)
segB = []
for f in (1746, 1800, 1850):
    H2 = headw(SM2, f); yo, el = look_angles(f); gz_ = Matrix.Rotation(R_(yo * 0.6), 3, 'Z') @ FWD2
    segB.append((f, H2 + gz_ * 1.05 + RT2 * 0.35 + P(0, 0, -0.22), H2 + P(0, 0, -0.03), 42, 2.8))
SEG.append(segB)
dI = Vector((IMP.x - ONL.x, IMP.y - ONL.y, 0)).normalized(); rI = dI.cross(Vector((0, 0, 1)))
segC = []
for f in (1851, 1900, 1935, 1980, 2022):
    H2 = headw(SM2, f); c_ = H2 - dI * 1.4 - rI * 0.6 + P(0, 0, 0.05)
    segC.append((f, c_, in_frame(c_, H2, IMP + P(0, 0, 9), 22.0), 30))
H2 = headw(SM2, 2037); c_ = H2 - dI * 1.4 - rI * 0.6 + P(0, 0, 0.05)
segC.append((2037, c_, IMP + P(0, 0, 3), 140))                  # zoom into the fireball (fire match to the forge)
SEG.append(segC)
CO = Vector((WX + 1.6, WY + 1.8, GZ + 0.64))
SEG.append([
    (2038, CO + P(-0.2, -0.55, 0.35), CO, 34),                      # out of the forge fire
    (2080, P(WX + 1.2, WY + 1.3, GZ + 1.35), SMH + P(0.0, 0.0, -0.25), 30),
    (2150, P(WX - 0.7, WY + 1.1, GZ + 1.25), STRIKE, 30, 2.8),
    (2200, STRIKE + P(-0.25, 0.45, 0.28), STRIKE, 34, 2.8)])
SEG.append([
    (2201, DG + P(0.10, 0.17, 0.11), DG + P(0.04, 0, 0), 30, 2.8),
    (2262, P(-1.30, 0.32, 1.48), P(-0.86, 0.0, 0.98), 35, 4.0),             # the gold mask gleaming again, the pharaoh with his dagger
    (2290, P(-0.3, 0.3, 3.25), P(-0.3, 0.4, 7.0), 24),                       # rising to the ceiling
    (2294, P(-0.3, 0.3, 4.05), P(-0.3, -2.0, 7.0), 24),                      # through it (4 frames)
    (2304, P(-0.2, -0.3, GZ + 1.3), NPH + P(0, 0, -0.3), 24),               # out into the night: he stands on the sand ahead
    (2340, NPH + P(0.6, 2.4, -0.1), NPH + P(0, -0.6, 0.5), 30),
    (2380, NPH + P(0.45, 1.30, -0.35), NPH + P(-0.1, -1.0, 0.9), 32),       # his upturned face against the stars
    (2460, NPH + P(0.38, 1.18, -0.32), NPH + P(-0.1, -1.0, 0.92), 34),
    (F_END, NPH + P(0.32, 1.06, -0.30), NPH + P(-0.1, -1.0, 0.95), 35)])
cam_d.dof.use_dof = True; cam_d.dof.focus_object = TGT
SEG_ENDS = []
for seg in SEG:
    fx = [k[0] for k in seg]
    fp = [pchip([(k[0], k[1][i]) for k in seg]) for i in range(3)]
    ft = [pchip([(k[0], k[2][i]) for k in seg]) for i in range(3)]
    fl = pchip([(k[0], k[3]) for k in seg])
    fa = pchip([(k[0], (k[4] if len(k) > 4 else 11.0)) for k in seg])
    for f in range(fx[0], fx[-1] + 1):
        CAM.location = Vector([fp[i](f) for i in range(3)]); CAM.keyframe_insert("location", frame=f)
        TGT.location = Vector([ft[i](f) for i in range(3)]); TGT.keyframe_insert("location", frame=f)
        cam_d.lens = fl(f); cam_d.keyframe_insert("lens", frame=f)
        cam_d.dof.aperture_fstop = fa(f); cam_d.dof.keyframe_insert("aperture_fstop", frame=f)
    SEG_ENDS.append(fx[-1])
set_interp(CAM, 'LINEAR'); set_interp(TGT, 'LINEAR'); set_interp(cam_d, 'LINEAR')
# segment changes happen inside fire / light / blade matches: hold the last frame (no motion-blur smear across the change)
for ob in (CAM, TGT, cam_d):
    for fc in iter_fcurves(ob.animation_data.action):
        for kp in fc.keyframe_points:
            if int(round(kp.co.x)) in SEG_ENDS: kp.interpolation = 'CONSTANT'
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.3
try: sc.cycles.motion_blur_position = 'START'
except Exception: sc.render.motion_blur_position = 'START'
log("segment ends", SEG_ENDS)
for o in (ARCH, SMITH, SCI):
    quat_continuity(o)
sc.frame_set(1)
json.dump(LOG, open(OUT + ".log.json", "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("ANIM_DONE", OUT)
