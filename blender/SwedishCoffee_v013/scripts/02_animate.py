"""SwedishCoffee v013 stage B: all acting, props in hands, set switches, the ONE camera, the VO.
blender -b a.blend --python 02_animate.py -- <vo.mp3> <out.blend> [stage]
Built to the client's VO (the v012 sync): beats at frames 1/143/308/541/641/807/936/1056/1309/1433/1562/1649/1835, end 1995.
Set switches happen while the camera frames something both dressings share (a candle flame inside a 0.1 s warm flash at
S1, the chandelier at S2 and S3)."""
import bpy, sys, math, random, os
from mathutils import Vector, Matrix, Quaternion, Euler
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
exec(open(HERE + "/lib_people.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
VO, OUT = args[0], args[1]
random.seed(27)
END = 1995
S1, S2, S3 = 1300, 1437, 1560          # set switches: chamber->chapel (flame flash), chapel->ball, ball->bed (chandelier)
EXT_ON = [(1, 735), (1560, END)]
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
O = bpy.data.objects
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, END
def coll_objs(name): return [o for o in bpy.data.collections[name].all_objects]

# ================================================================== set visibility and the shell colours per dressing
set_vis(coll_objs("EXT"), EXT_ON)
set_vis(coll_objs("CHAMBER"), [(560, S1 - 1)])
set_vis(coll_objs("CHAPEL"), [(S1, S2 - 1)])
set_vis(coll_objs("BALL"), [(S2, S3 - 1)])
set_vis(coll_objs("BED"), [(S3, END)])
# shell wall colour: a multiply node keyed per dressing (constant)
mw = bpy.data.materials["M_InWall"]; nt = mw.node_tree
ramp = [n for n in nt.nodes if n.type == 'VALTORGB'][0]
ramp.color_ramp.elements[0].color = (0.80, 0.80, 0.80, 1); ramp.color_ramp.elements[1].color = (0.95, 0.95, 0.95, 1)
mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 1.0; mx.name = "Dressing"
pr = nt.nodes["Principled BSDF"]
nt.links.new(ramp.outputs["Color"], mx.inputs["A"]); nt.links.new(mx.outputs["Result"], pr.inputs["Base Color"])
for f, c in ((1, (0.03, 0.30, 0.20)), (S1, (0.05, 0.09, 0.40)), (S2, (0.50, 0.03, 0.06)), (S3, (0.60, 0.25, 0.12))):
    mx.inputs["B"].default_value = (*c, 1); mx.inputs["B"].keyframe_insert("default_value", frame=f)
set_interp(mw.node_tree, 'CONSTANT')
# interior light rig per dressing; the window light runs the time-lapse (day/night) in beat 8
IW, IK, IF, IR = O["IN_Window"], O["IN_Key"], O["IN_Fill"], O["IN_Rim"]
def kl(o, f, e=None, c=None):
    if e is not None: o.data.energy = e; o.data.keyframe_insert("energy", frame=f)
    if c is not None: o.data.color = c; o.data.keyframe_insert("color", frame=f)
for f in (1, 1056):
    kl(IW, f, 500, (0.85, 0.90, 1.0)); kl(IK, f, 260, (1.0, 0.85, 0.65))
# time-lapse: day -> dusk -> night (candles) -> dawn -> day -> dusk, then the flame push
for f, e, c, k in ((1100, 25, (0.25, 0.32, 0.9), 50), (1135, 600, (0.95, 0.95, 1.0), 300), (1170, 160, (1.0, 0.50, 0.25), 140),
                   (1205, 25, (0.25, 0.32, 0.9), 50), (1240, 600, (0.95, 0.95, 1.0), 300), (1275, 160, (1.0, 0.50, 0.25), 140)):
    kl(IW, f, e, c); kl(IK, f, k)
kl(IW, S1, 260, (0.6, 0.65, 0.95)); kl(IK, S1, 240, (1.0, 0.8, 0.6))
kl(IW, S2, 200, (0.85, 0.9, 1.0)); kl(IK, S2, 300, (1.0, 0.82, 0.6))
kl(IW, S3, 450, (1.0, 0.92, 0.80)); kl(IK, S3, 240, (1.0, 0.85, 0.65))

# ================================================================== the cast
P = {n: Person(n) for n in ("TwinA", "TwinB", "OldA", "OldB", "King", "Guard", "Merchant", "Man1", "Woman2", "Man3", "Doctor1", "Doctor2")}
log("cast rigged")
def acc(name): return [o for o in bpy.data.objects if o.name.startswith(name + ".") and o.parent == O[name] and o.type == 'MESH']
for n in ("Man1", "Woman2", "Man3", "King"):
    m = O.get(n + ".mask")
    if m: set_vis([m], [(S2, S3 - 1)])

TW_A_SCAF = (-3.0, 2.0); TW_B_SCAF = (-1.85, 2.0); SCZ = 1.2
SEAT = {}
for nm in ("A", "B"):
    ch_ = O["CH_Chair" + nm]
    h = ray_hit([ch_], ch_.location + Vector((0, -0.06, 2.0)), (0, 0, -1))
    SEAT[nm] = h[0]; log("seat", nm, tuple(round(x, 3) for x in h[0]))

# ---------------------------------------------------------------- visibility
P["TwinA"].visible([(1, 430), (560, S2 - 1)]); P["TwinB"].visible([(1, 430), (560, S2 - 1)])
P["OldA"].visible([(S3, END)]); P["OldB"].visible([(S3, END)])
P["King"].visible([(1, 735), (S2, S3 - 1)])
P["Guard"].visible([(1, 735)])
P["Merchant"].visible(EXT_ON)
for n in ("Man1", "Woman2", "Man3"):
    P[n].visible(EXT_ON + [(S2, S3 - 1)])
P["Doctor1"].visible([(560, S1 - 1)]); P["Doctor2"].visible([(560, S1 - 1)])
for n in ("Man1", "Woman2", "Man3", "King"):
    m = O.get(n + ".mask")
    if m: set_vis([m], [(S2, S3 - 1)])

# hair greys during the time-lapse (the twins), stays grey in the chapel
for n in ("TwinA", "TwinB"):
    for c in O[n].children:
        if c.type == 'MESH' and "pony" in c.name:
            for m in c.data.materials:
                mxn = m.node_tree.nodes.get(m.get("hair_mix", ""))
                if not mxn: continue
                for f, col_ in ((1, (0.22, 0.11, 0.05)), (1090, (0.22, 0.11, 0.05)), (1290, (0.75, 0.74, 0.72))):
                    mxn.inputs["B"].default_value = (*col_, 1); mxn.inputs["B"].keyframe_insert("default_value", frame=f)

# ================================================================== BODY KEYS (root, feet, spine, head, face) per person
def breath_spine(Pp, f0, f1, base=2.0, amp=1.0, per=200, twist=0.0, step=20, side=0.0):
    for f in list(range(f0, f1 + 1, step)) + [f1]:
        Pp.spine(f, flex=base + amp * math.sin(2 * math.pi * f / per), twist=twist, side=side)

# ---- twins on the scaffold (b1-b2): facing the crowd; at "stopped it" both look up and back at the balcony
for nm, xy, ph in (("TwinA", TW_A_SCAF, 0), ("TwinB", TW_B_SCAF, 40)):
    T = P[nm]
    for f, fl, sd, dz in ((1, 4, 0.5, 0), (60, 5, -0.4, -0.005), (143, 3, 0, 0), (175, -3, 0, 0), (300, -2, 0.3, 0), (430, -2, 0, 0)):
        T.stand(f, xy, 0, floor=SCZ, flex=fl, side=sd, dz=dz)
    breath_spine(T, 1, 430, base=5, amp=1.2, per=180 + ph)
    sgn = 1 if nm == "TwinA" else -1
    for f, y, p in ((1, sgn * 6, 8), (50 + ph, -sgn * 5, 12), (110, sgn * 8, 6), (143, 0, 0), (165, 30 * sgn, -30), (230, 24 * sgn, -32), (300, 20 * sgn, -28), (430, 20 * sgn, -28)):
        T.head(f, y, p)
    for f, sm, br, jw in ((1, -0.3, -0.5, 0.0), (143, -0.2, -0.4, 0.05), (165, 0.0, 0.8, 0.3), (250, 0.2, 0.5, 0.1), (430, 0.2, 0.4, 0.05)):
        key_face(T.rig, f, smile=sm, brow=br, jaw=jw)
    blinks(T.rig, [30 + ph, 120 + ph // 2, 260, 380])
# ---- the king on the balcony (b2-b3): steps to the rail, raises his hand; turns to his cup and glares (skull)
K = P["King"]; KXY0 = Vector((-2.4, 5.62)); KXY1 = Vector((-2.4, 5.36)); BZ = 4.2
for f, xy, yw, fl, sd in ((1, KXY0, 0, 1, 0), (143, KXY0, 0, 1, 0), (172, KXY1, 0, 5, 0), (300, KXY1, 0, 3, 0), (330, KXY1, 22, 6, 0),
                          (360, KXY1, 27, 9, 1.5), (390, KXY1, 22, 7, -1.5), (420, KXY1, 30, 10, 0), (460, KXY1, 34, 11, 1.0), (520, KXY1, 30, 8, 0), (735, KXY1, 30, 8, 0)):
    K.root(f, Vector((xy.x, xy.y, BZ + K.H.root_head.z - 0.012)), yaw=yw, flex=fl, side=sd)
GZ["v"] = BZ
# feet: right foot planted, left foot steps forward at 150-168 (then the right follows 160-176)
for f, fy in ((1, (0.0, 0.0)), (143, (0.0, 0.0))):
    K.feet(f, KXY0, 0, BZ)
def kfeet(f, xy, yaw, lift=(0, 0)):
    K.feet(f, xy, yaw, BZ, lift=lift)
kfeet(152, KXY0.lerp(KXY1, 0.1), 0, lift=(0.06, 0.0)); kfeet(162, KXY0.lerp(KXY1, 0.6), 0, lift=(0.03, 0.03)); kfeet(172, KXY1, 0)
for f in (300, 330, 420, 735):
    kfeet(f, KXY1, 0 if f <= 300 else 15)
breath_spine(K, 172, 735, base=4, amp=1.0, per=150)
for f, y, p in ((1, 0, 6), (143, 0, 4), (175, 0, 10), (300, 0, 8), (330, 14, 14), (352, 24, 18), (368, 4, 16), (384, 22, 18), (430, 16, 20), (470, 12, 22), (500, 20, 16), (530, 8, 14), (735, 8, 14)):
    K.head(f, y, p)
for f, sm, br, jw, sq in ((1, 0.0, 0.0, 0.0, 0), (160, -0.4, -0.6, 0.4, 0.2), (200, -0.5, -0.9, 0.25, 0.3), (300, -0.3, -0.6, 0.0, 0.2),
                          (340, -0.6, -1.0, 0.0, 0.5), (450, -0.7, -1.0, 0.15, 0.6), (540, -0.6, -1.0, 0.0, 0.5), (735, -0.5, -0.8, 0.0, 0.4)):
    key_face(K.rig, f, smile=sm, brow=br, jaw=jw, squint=sq)
blinks(K.rig, [60, 250, 360, 500])
# ---- the guard: on the scaffold beside the twins, then by the stall (b4: kicks the bean sack over)
G = P["Guard"]; GXY0 = (-2.42, 2.85); GY0 = 0
GXY1 = Vector((-1.25, 4.45)); GY1 = 58
for f, fl, sd in ((1, 3, 0), (80, 4, 0.6), (143, 3, 0), (200, 2, -0.4), (430, 2, 0)):
    G.stand(f, GXY0, GY0, floor=SCZ, flex=fl, side=sd)
for f, y, p in ((1, -15, 5), (90, 10, 4), (143, 0, 0), (170, 35, -25), (300, 30, -25), (430, 30, -20)):
    G.head(f, y, p)
breath_spine(G, 1, 430, base=3)
# at the stall (431-735): stance, wind-up (565), kick (582), follow-through, recover
GZ["v"] = 0.0
F1 = fwd_of(GY1); L1_ = left_of(GY1)
for f, fl in ((431, 3), (540, 3), (565, -6), (582, 10), (600, 6), (640, 3), (735, 3)):
    G.root(f, Vector((GXY1.x, GXY1.y, G.H.root_head.z - 0.012 - (0.02 if f in (582, 600) else 0))) + F1 * (0.06 if f in (582, 600) else 0), yaw=GY1, flex=fl)
def gfoot(f, s, xy, lift=0.0, pitch=0.0, yaw=GY1):
    sg = 1 if s == "L" else -1
    a = G.CT.BN["foot." + s].head_local
    tgt = Vector((xy.x, xy.y, a.z + lift))
    M = Matrix.Translation(tgt) @ Rz(yaw).to_4x4() @ Matrix.Rotation(math.radians(pitch), 4, 'X') @ Matrix.Translation(-a) @ G.CT.rest("IK_foot." + s)
    G.CT.key_world("IK_foot." + s, f, M); G.pole(s, f, tgt + Rz(yaw) @ Vector((sg * 0.05, -0.8, 0.45)), "knee")
GLf = GXY1 + L1_.to_2d() * 0.12; GRf = GXY1 - L1_.to_2d() * 0.12
for f in (431, 540, 735): gfoot(f, "L", GLf)
SACK = O["EX_Sack0"]; SK0 = SACK.location.copy()
to_sack = (SK0.to_2d() - GXY1).normalized()
KICK = SK0.to_2d() - to_sack * 0.30
for f, xy, lf, pt in ((431, GRf, 0, 0), (548, GRf, 0, 0), (566, GRf - F1.to_2d() * 0.25, 0.10, -20), (582, KICK, 0.20, 25), (594, KICK + to_sack * 0.08, 0.24, 30),
                      (612, GRf + F1.to_2d() * 0.1, 0.05, 0), (626, GRf + F1.to_2d() * 0.1, 0.0, 0), (735, GRf + F1.to_2d() * 0.1, 0.0, 0)):
    gfoot(f, "R", xy, lift=lf, pitch=pt)
gfoot(612, "L", GLf); gfoot(626, "L", GLf)
for f, y, p in ((431, 0, 20), (560, 0, 28), (585, -5, 30), (620, 15, 10), (735, 15, 10)):
    G.head(f, y, p)
for f, sm, br, jw in ((1, -0.2, -0.3, 0), (431, -0.4, -0.8, 0.0), (582, -0.6, -1.0, 0.3), (640, -0.3, -0.6, 0.0)):
    key_face(G.rig, f, smile=sm, brow=br, jaw=jw)
blinks(G.rig, [50, 200, 520, 680])
# the sack tips over the far base edge (582-604) and the beans pour out into the street
piv = bpy.data.objects.new("EX_SackPivot", None); bpy.data.collections["EXT"].objects.link(piv)
edge = SK0 + to_sack.to_3d() * 0.24
piv.location = edge; bpy.context.view_layer.update()
for o in (SACK, O["EX_SackBeans"]):
    mw_ = o.matrix_world.copy(); o.parent = piv; o.matrix_parent_inverse = piv.matrix_world.inverted()
axis = Vector((0, 0, 1)).cross(to_sack.to_3d()).normalized()
piv.rotation_mode = 'QUATERNION'
for f, ang in ((1, 0), (582, 0), (590, 25), (598, 62), (604, 90), (608, 84), (612, 90)):
    piv.rotation_quaternion = Quaternion(axis, math.radians(ang)); piv.keyframe_insert("rotation_quaternion", frame=f)
mouth = edge + to_sack.to_3d() * 0.55
SP = O["EX_BeanSpill"]; SP.location = mouth + to_sack.to_3d() * 0.25
for f, s_ in ((1, 0.001), (598, 0.001), (606, 0.35), (625, 0.75), (650, 1.0)):
    SP.scale = (s_, s_, min(1.0, s_ * 1.5)); SP.keyframe_insert("scale", frame=f)
rnd = random.Random(5)
for i, b in enumerate(O[n] for n in sorted(o.name for o in O if o.name.startswith("EX_FlyBean"))):
    t0 = 598 + rnd.randint(0, 10); v = to_sack.to_3d() * rnd.uniform(1.2, 2.6) + axis * rnd.uniform(-0.8, 0.8) + Vector((0, 0, rnd.uniform(0.8, 1.8)))
    p0 = edge + to_sack.to_3d() * 0.45 + Vector((0, 0, 0.12))
    b.rotation_mode = 'XYZ'
    for k in range(0, 31, 2):
        t = k / 60.0; p = p0 + v * t + Vector((0, 0, -4.9 * t * t))
        if p.z < 0.006: p.z = 0.006
        b.location = p; b.keyframe_insert("location", frame=t0 + k)
        b.rotation_euler = (k * 0.5, k * 0.3, 0); b.keyframe_insert("rotation_euler", frame=t0 + k)
    set_vis([b], [(t0, 735), (S3, END)])
    b.location = p0; b.keyframe_insert("location", frame=t0 - 1)
# ---- the merchant behind her counter: calm, then alarmed (b4), smiling and toasting at the end (b13)
M_ = P["Merchant"]; MXY = (0.95, 5.42)
for f, fl, sd in ((1, 3, 0), (300, 4, 0.5), (580, 3, 0), (596, -8, 0), (640, -4, 0), (735, -3, 0), (S3, 3, 0), (1900, 2, 0.5), (END, 3, 0)):
    M_.stand(f, MXY, 0, flex=fl, side=sd, dz=(-0.01 if f in (596, 640) else 0))
breath_spine(M_, 1, 735, base=3); breath_spine(M_, S3, END, base=3, per=160)
for f, y, p in ((1, 10, 10), (200, -15, 5), (500, 10, 8), (585, 25, 10), (600, 35, 18), (735, 30, 15), (S3, 0, 0), (1880, -10, 0), (END, -5, 2)):
    M_.head(f, y, p)
for f, sm, br, jw in ((1, 0.4, 0.2, 0), (585, 0.0, 0.9, 0.35), (600, -0.3, 1.0, 0.45), (640, -0.4, 0.8, 0.3), (S3, 0.8, 0.4, 0.05), (END, 0.9, 0.4, 0.05)):
    key_face(M_.rig, f, smile=sm, brow=br, jaw=jw)
blinks(M_.rig, [40, 300, 520, 660, 1850, 1960])
# ---- the crowd: around the scaffold (b1-b2), then toasting in front of the stall (b13); masked dancers / assassin in the ball
CROWD0 = {"Man1": ((-5.0, 0.7), 138), "Woman2": ((0.25, 0.4), -140), "Man3": ((-4.3, -0.9), 160)}
CROWD1 = {"Man1": ((-0.15, 3.35), -12), "Woman2": ((0.75, 3.15), 8), "Man3": ((1.65, 3.45), 25)}
for i, n in enumerate(("Man1", "Woman2", "Man3")):
    C = P[n]; xy, yw = CROWD0[n]
    for f, fl, sd in ((1, 3, 0.8), (70 + 20 * i, 2, -0.6), (150, -2, 0), (300, -3, 0.4), (735, -3, 0)):
        C.stand(f, xy, yw, flex=fl, side=sd)
    breath_spine(C, 1, 735, base=3, per=170 + 20 * i)
    for f, y, p in ((1, 5 - 8 * i, 0), (90 + 15 * i, -6 + 5 * i, 3), (150, 0, -20), (240, 4, -25), (735, 0, -20)):
        C.head(f, y, p)
    for f, sm, br, jw in ((1, -0.2, -0.2, 0.1), (150, 0.0, 0.9, 0.4), (260, 0.1, 0.6, 0.15), (735, 0.1, 0.6, 0.1)):
        key_face(C.rig, f, smile=sm, brow=br, jaw=jw)
    xy, yw = CROWD1[n]
    for f, fl, sd in ((S3, 2, 0), (1880 + 10 * i, -3, 0.6), (1930, 4, -0.4), (END, 2, 0)):
        C.stand(f, xy, yw, flex=fl, side=sd)
    breath_spine(C, S3, END, base=2, per=120 + 15 * i)
    for f, y, p in ((S3, 10 - 10 * i, -2), (1890, 0, -12), (1940, -8 + 8 * i, 5), (END, -5 + 5 * i, 0)):
        C.head(f, y, p)
    for f, sm, br, jw in ((S3, 0.7, 0.4, 0.1), (1900, 1.0, 0.6, 0.3), (END, 0.9, 0.4, 0.1)):
        key_face(C.rig, f, smile=sm, brow=br, jaw=jw)
    blinks(C.rig, [40 + 30 * i, 400 + 20 * i, 1840 + 15 * i, 1950])
BALL = {"Man1": ((1.70, 10.55), 90), "Woman2": ((2.50, 10.55), -90), "Man3": ((4.25, 11.35), yaw_to(-1.25, -0.95))}
KB = Vector((3.0, 10.4))
for n, (xy, yw) in BALL.items():
    C = P[n]
    if n == "Man3":
        for f, fl in ((S2, 2), (1470, 4), (1478, -3), (1500, 0), (S3 - 1, 0)):
            C.stand(f, xy, yw, flex=fl)
        for f, y, p in ((S2, 0, 8), (1478, 0, 8), (1520, 25, 0), (S3 - 1, 30, 0)):
            C.head(f, y, p)
    else:
        sgn = 1 if n == "Man1" else -1
        for k, f in enumerate(range(S2, 1484, 12)):          # a slow minuet sway
            C.stand(f, xy, yw, flex=2, side=4 * math.sin(k * 1.1) * sgn, dz=-0.01 * (k % 2))
        for f, fl, yy in ((1488, -6, 0), (1500, -8, 18), (1530, -6, 24), (S3 - 1, -6, 24)):
            C.stand(f, xy, yw + sgn * yy * 0, flex=fl)
        for f, y, p in ((S2, 0, 4), (1478, 0, 4), (1488, -sgn * 40, 0), (1530, -sgn * 45, 10), (S3 - 1, -sgn * 45, 12)):
            C.head(f, y, p)
        for f, sm, br, jw in ((S2, 0.6, 0.3, 0.05), (1478, 0.6, 0.3, 0.05), (1490, -0.3, 1.0, 0.5), (S3 - 1, -0.3, 0.9, 0.4)):
            key_face(C.rig, f, smile=sm, brow=br, jaw=jw)
# the king at the ball: hit at 1478, clutches his chest, sinks to his knees (1490-1522), slumps onto his left hand (1522-1550)
KNEEL_Z = (K.H.root_head.z - K.hip_h) + K.L1 + 0.075
for f, z, fl in ((S2, K.H.root_head.z - 0.012, 2), (1478, K.H.root_head.z - 0.012, 2), (1484, K.H.root_head.z - 0.02, -8), (1492, K.H.root_head.z - 0.06, 10),
                 (1522, KNEEL_Z, 14), (1545, KNEEL_Z - 0.03, 32), (S3 - 1, KNEEL_Z - 0.035, 34)):
    K.root(f, Vector((KB.x, KB.y - (0.0 if f < 1492 else 0.08), z)), yaw=0, flex=fl)
GZ["v"] = 0.0
for f in (S2, 1478, 1488):
    K.feet(f, KB, 0, 0.0)
# kneeling feet: ankles behind the knees, toes on the floor (pitched)
for f in (1522, 1545, S3 - 1):
    for s, sg in (("L", 1), ("R", -1)):
        a = K.CT.BN["foot." + s].head_local
        knee = Vector((KB.x + sg * 0.13, KB.y - 0.08 - K.L1 * 0.12, 0.06))
        ank = knee + Vector((0, K.L2 * 0.97, 0.0)); ank.z = 0.075
        M = Matrix.Translation(ank) @ Matrix.Rotation(math.radians(70), 4, 'X') @ Matrix.Translation(-a) @ K.CT.rest("IK_foot." + s)
        K.CT.key_world("IK_foot." + s, f, M); K.pole(s, f, knee + Vector((0, -0.8, 0.1)), "knee")
for f, y, p in ((S2, 0, 2), (1478, 0, 2), (1484, 0, -12), (1500, 0, 10), (1530, 0, 25), (S3 - 1, 0, 30)):
    K.head(f, y, p)
for f, sm, br, jw, sq in ((S2, 0.5, 0.2, 0.05, 0), (1478, 0.5, 0.2, 0.05, 0), (1483, -0.5, 1.0, 0.6, 0), (1510, -0.6, 0.6, 0.5, 0.5), (S3 - 1, -0.5, 0.4, 0.4, 0.7)):
    key_face(K.rig, f, smile=sm, brow=br, jaw=jw, squint=sq)
blinks(K.rig, [S2 + 10, 1465])
# ---- the twins at the experiment table (seated, 431-1299) and in the chapel (1300-1436)
for nm, ch in (("TwinA", "A"), ("TwinB", "B")):
    T = P[nm]
    for f in (431, 700, 900, 1100, 1299):
        T.sit(f, SEAT[ch], 0, flex=6)
    breath_spine(T, 431, 1299, base=8, amp=1.2, per=150)
CP_XY = {"TwinA": (2.55, 10.55), "TwinB": (3.45, 10.55)}
for nm in ("TwinA", "TwinB"):
    T = P[nm]
    for f, fl in ((S1, 10), (1380, 12), (S2 - 1, 11)):
        T.stand(f, CP_XY[nm], 0, flex=fl, dz=-0.01)
    breath_spine(T, S1, S2 - 1, base=12, amp=1.5, per=110)
    for f, y, p in ((S1, 0, 14), (1370, 10 if nm == "TwinA" else -10, 16), (S2 - 1, 0, 12)):
        T.head(f, y, p)
    for f, sm, br in ((S1, -0.5, -0.4), (S2 - 1, -0.5, -0.4)):
        key_face(T.rig, f, smile=sm, brow=br)
    blinks(T.rig, [S1 + 30, 1400])
# twins' heads and faces at the table: look at each other, at their cups, at the doctors; content smiles
for nm, sgn in (("TwinA", 1), ("TwinB", -1)):
    T = P[nm]
    for f, y, p in ((431, 0, 6), (700, 6 * sgn, 4), (760, 0, 4), (1056, -12 * sgn, 6), (1100, 0, 8), (1180, -15 * sgn, 6), (1250, 0, 6), (1299, 0, 6)):
        T.head(f, y, p)
    for f, sm in ((431, 0.2), (800, 0.5), (1000, 0.4), (1299, 0.4)):
        key_face(T.rig, f, smile=sm, brow=0.2)
    blinks(T.rig, [470, 640, 760, 870, 980, 1090, 1190, 1280])
# ---- the doctors stand at their desk, watching and writing
DK = Vector((5.55, 9.25, 0.0)); DROT = -37.0
DF = fwd_of(yaw_to(-0.6, -0.8)); DYAW = yaw_to(-0.6, -0.8)
XP = Vector((math.cos(math.radians(DROT)), math.sin(math.radians(DROT)), 0))
DOC_XY = {"Doctor1": DK - DF * 0.52 - XP * 0.33, "Doctor2": DK - DF * 0.52 + XP * 0.33}
for i, n in enumerate(("Doctor1", "Doctor2")):
    D_ = P[n]; xy = DOC_XY[n]
    for f, fl in ((431, 12), (800, 14), (1056, 13), (1299, 12)):
        D_.stand(f, (xy.x, xy.y), DYAW, flex=fl)
    breath_spine(D_, 431, 1299, base=13, per=170 + 30 * i)
    for k, f in enumerate(range(431, 1300, 70 + 10 * i)):        # down to the ledger, up at the twins
        down = (k + i) % 2 == 0
        D_.head(f, (8 if i == 0 else -12) * (0 if down else 1), 34 if down else 4)
    for f, sm, br in ((431, 0.0, 0.3), (900, -0.1, -0.4), (1200, 0.1, 0.5), (1299, 0.0, 0.3)):
        key_face(D_.rig, f, smile=sm, brow=br)
    blinks(D_.rig, [480 + 20 * i, 700, 950, 1150 + 10 * i])
# ---- old twins in the bedroom: B lies under the blanket (eyes closed); A sits beside him, then sips his coffee by the window
BED = O["BE_Bed"]
BED.location = (3.95, 8.45, 0.0); bpy.context.view_layer.update()
bb = [BED.matrix_world @ Vector(c) for c in BED.bound_box]
bx0, bx1 = min(p.x for p in bb), max(p.x for p in bb); by0, by1 = min(p.y for p in bb), max(p.y for p in bb)
# headboard end: the higher end along the bed's long axis (y after the 90 deg turn -> long axis is x)
vs = [BED.matrix_world @ v.co for v in BED.data.vertices]
hx_lo = max(p.z for p in vs if p.x < bx0 + 0.2); hx_hi = max(p.z for p in vs if p.x > bx1 - 0.2)
HEAD_AT_HI = hx_hi >= hx_lo
mid = Vector(((bx0 + bx1) / 2, (by0 + by1) / 2, 0))
mz = ray_hit([BED], mid + Vector((0, 0, 3)), (0, 0, -1))[0].z
log("bed x", round(bx0, 2), round(bx1, 2), "y", round(by0, 2), round(by1, 2), "mattress z", round(mz, 3), "head at +x", HEAD_AT_HI)
B_ = P["OldB"]
hd_dir = Vector((1, 0, 0)) if HEAD_AT_HI else Vector((-1, 0, 0))
pelvis = mid - hd_dir * 0.06 + Vector((0, 0, mz + 0.14))
yaw_lie = -90 if HEAD_AT_HI else 90
for f in (S3, END):
    B_.root(f, pelvis + Vector((0, 0, B_.H.root_head.z - B_.hip_h)), yaw=yaw_lie, flex=-90)
# the lying body: legs straight along the bed, arms along the sides (all under the blanket)
bpy.context.scene.frame_set(S3)
Mroot = B_.rig.pose.bones["root"].matrix @ B_.CT.rest("root").inverted()
for s in "LR":
    for f in (S3, END):
        B_.CT.key_world("IK_foot." + s, f, Mroot @ (Matrix.Translation(Vector((0, 0, 0.14))) @ B_.CT.rest("IK_foot." + s)))     # knees a little up: feet clear of the footboard
        B_.pole(s, f, Mroot @ (B_.CT.BN["lowerleg01." + s].head_local + Vector((0, -0.6, 0))), "knee")
        wr = B_.CT.BN["wrist." + s].head_local; tgt_ = Vector(((0.27 if s == "L" else -0.27), wr.y + 0.16, B_.hip_h - 0.02))     # hands flat at mattress level, well under the blanket
        B_.CT.key_world("IK_hand." + s, f, Mroot @ (Matrix.Translation(tgt_ - wr) @ B_.CT.rest("IK_hand." + s)))
breath_spine(B_, S3, END, base=0, amp=0.6, per=240)
B_.head(S3, 0, -6); B_.head(END, 0, -6)
for s in "LR":                      # eyelids closed along the LYING head (lid-down = toward his feet)
    b_ = "orbicularis03." + s; pb_ = B_.rig.pose.bones[b_]; q_ = nudge_q(B_.rig, b_, -hd_dir, 26)
    for f in (S3 - 20, END + 20):
        pb_.rotation_quaternion = q_; pb_.keyframe_insert("rotation_quaternion", frame=f)
for s in "LR":
    apply_pose(B_.rig, s, "power_fist", S3); apply_pose(B_.rig, s, "power_fist", END)
key_face(B_.rig, S3, smile=0.15, brow=-0.1); key_face(B_.rig, END, smile=0.15, brow=-0.1)
A_ = P["OldA"]
CHB = O["BE_Chair"]
# chair beside the bed side nearest the window, facing the sleeper; window table to his right
CHB.location = (mid.x - 0.35, by0 - 0.84, 0); CHB.rotation_euler = (0, 0, math.radians(180))
SEAT_OLD = ray_hit([CHB], CHB.location + Vector((0, 0.06, 2.0)), (0, 0, -1))[0]
AYAW = 180.0   # facing +Y (the bed)
for f, fl, tw in ((S3, 14, 0), (1640, 14, 0), (1670, 8, 0), (1760, 6, 0), (END, 6, 0)):
    A_.sit(f, SEAT_OLD + Vector((0, 0, 0.03)), AYAW, flex=fl, side=0)
breath_spine(A_, S3, 1650, base=14, per=170); breath_spine(A_, 1652, END, base=6, per=150, twist=0)
for f, y, p in ((S3, -10, 12), (1610, -14, 14), (1650, 0, 10), (1675, 30, 10), (1700, 25, 0), (1800, 30, -2), (1840, 35, -4), (END, 35, -4)):
    A_.head(f, y, p)
for f, sm, br in ((S3, -0.5, -0.5), (1640, -0.4, -0.4), (1700, 0.3, 0.2), (1760, 0.9, 0.4), (END, 1.0, 0.4)):
    key_face(A_.rig, f, smile=sm, brow=br)
blinks(A_.rig, [S3 + 20, 1630, 1690, 1790, 1900])
log("body keys done")

# ================================================================== HANDS AND PROPS (after all bodies are keyed)
def cup_target(Pp, f, cup, tilt=22.0, gap=0.012):
    """the cup's world matrix with its near rim at the lower lip (1.2 cm off), top tilted toward the drinker"""
    lip = Pp.lip(f); fd = Pp.face_dir(f); fh = Vector((fd.x, fd.y, 0)).normalized()
    t = math.radians(tilt); Z = Vector((0, 0, 1))
    u = (Z * math.cos(t) - fh * math.sin(t)).normalized()
    d = (-fh - u * u.dot(-fh)).normalized()
    rim = lip + fh * gap - Z * 0.004
    O_ = rim - u * 0.062 - d * 0.040
    R0 = cup.matrix_world.to_quaternion()
    q = Z.rotation_difference(u) @ R0
    return Matrix.LocRotScale(O_, q, cup.matrix_world.to_scale())

def hold_cup(Pp, s, f, cup, yaw):
    """grip the cup (palm on the side away from the body midline, fingers around the front), own it by the wrist"""
    L = left_of(yaw); F = fwd_of(yaw); sx = 1 if s == "L" else -1
    c = cup.matrix_world.translation + Vector((0, 0, 0.032))
    contact = c - L * (-sx) * 0.0 + (L * sx) * 0.036 * -1 if False else c + L * sx * 0.036 * (-1) * (-1)
    contact = c + (L * sx) * 0.036               # outer side of the cup (right side for the right hand)
    rep = grip_object(Pp.rig, s, f, cup, contact, -L * sx, finger_dir=F)
    owner_switch(cup, f, Pp.rig, "wrist." + s, log=log)
    bpy.context.scene.frame_set(f)
    Off = Pp.bw("wrist." + s).inverted() @ cup.matrix_world
    log("grip", Pp.n, cup.name, f, rep)
    return Off

def drink(Pp, s, cup, yaw, f_grip, f_up, f_sip, f_down, f_rel, Off=None, release=True, rest_cb=None, tilt=22.0):
    """one drink: grip at f_grip, up to the lips by f_up, sip until f_sip (tilt more), down by f_down, release at f_rel"""
    if Off is None: Off = hold_cup(Pp, s, f_grip, cup, yaw)
    bpy.context.scene.frame_set(f_grip); Mrest = cup.matrix_world.copy()
    Wrest = Mrest @ Off.inverted()
    Pp.wrist_world_key(s, f_grip, Wrest)
    T1 = cup_target(Pp, f_up, cup, tilt=tilt * 0.6, gap=0.05)
    mid = Matrix.LocRotScale(T1.translation + fwd_of(yaw) * 0.12 - Vector((0, 0, 0.09)), T1.to_quaternion(), T1.to_scale())
    Pp.wrist_world_key(s, (f_grip + f_up) // 2, (Mrest.lerp(mid, 0.5) if False else Matrix.LocRotScale(Mrest.translation.lerp(mid.translation, 0.55) + Vector((0, 0, 0.05)), Mrest.to_quaternion().slerp(mid.to_quaternion(), 0.5), Mrest.to_scale())) @ Off.inverted())
    Pp.wrist_world_key(s, f_up, cup_target(Pp, f_up, cup, tilt=tilt, gap=0.014) @ Off.inverted())
    Pp.wrist_world_key(s, f_sip, cup_target(Pp, f_sip, cup, tilt=tilt + 8, gap=0.012) @ Off.inverted())
    Pp.wrist_world_key(s, f_down, Wrest)
    if release and f_rel:
        Pp.wrist_world_key(s, f_rel, Wrest)
    Pp.pole(s, f_grip, Pp.bh("upperarm01." + s) + left_of(yaw) * (-0.5 if s == "R" else 0.5) - Vector((0, 0, 0.4)) - fwd_of(yaw) * 0.2)
    Pp.pole(s, f_up, Pp.bh("upperarm01." + s) + left_of(yaw) * (-0.6 if s == "R" else 0.6) - Vector((0, 0, 0.5)))
    return Off

# ---- twins on the scaffold: shackled hands in front at the belt (cuffs + chain), palms in, 14 cm apart
def shackle_hands(T, f, yaw, floor):
    bpy.context.scene.frame_set(f)
    pel = T.bh("spine03")
    F = fwd_of(yaw); L = left_of(yaw)
    hit = ray_hit([o for o in (T.clothes, T.body) if o], pel + F * 0.6 + Vector((0, 0, 0.02)), -F)
    front = hit[0] if hit else pel + F * 0.15
    for s, sx in (("L", 1), ("R", -1)):
        palm = front + F * 0.09 + L * sx * 0.065 - Vector((0, 0, 0.04))
        T.hand(s, f, palm, -L * sx * 0.6 - F * 0.4, (F * 0.55 - L * sx * 0.25 - Vector((0, 0, 0.35))).normalized(), pose="relaxed", skin=0.0,
               pole=T.bh("upperarm01." + s) + L * sx * 0.35 - F * 0.2 - Vector((0, 0, 0.3)))
for nm, xy in (("TwinA", TW_A_SCAF), ("TwinB", TW_B_SCAF)):
    for f in (1, 143, 175, 300, 430):
        shackle_hands(P[nm], f, 0, SCZ)
# cuffs (parented to the wrist bones) and a hooked chain between them
M_IRON = bpy.data.materials["M_Iron"]
for nm in ("TwinA", "TwinB"):
    T = P[nm]; bpy.context.scene.frame_set(1); cuff_objs = []
    hooks = []
    for s in "LR":
        W_ = T.bw("lowerarm02." + s); tip = T.bh("wrist." + s); base = W_.translation
        axis = (tip - base).normalized()
        bpy.ops.mesh.primitive_torus_add(major_radius=0.05, minor_radius=0.012, location=tip - axis * 0.01)
        cf = bpy.context.active_object; cf.name = nm + ".cuff" + s
        cf.rotation_mode = 'QUATERNION'; cf.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(axis); cf.data.materials.append(M_IRON)
        bpy.context.view_layer.update()
        mwc = cf.matrix_world.copy(); cf.parent = T.rig; cf.parent_type = 'BONE'; cf.parent_bone = "lowerarm02." + s
        bpy.context.view_layer.update(); cf.matrix_world = mwc
        e = bpy.data.objects.new(nm + ".chainhook" + s, None); bpy.data.collections["CAST"].objects.link(e)
        e.location = tip - axis * 0.035 - Vector((0, 0, 0.045)); bpy.context.view_layer.update()
        mwe = e.matrix_world.copy(); e.parent = T.rig; e.parent_type = 'BONE'; e.parent_bone = "lowerarm02." + s
        bpy.context.view_layer.update(); e.matrix_world = mwe
        cuff_objs.append(cf); hooks.append(e)
        for c_ in [cf]: bpy.data.collections["CAST"].objects.link(c_) if c_.name not in bpy.data.collections["CAST"].objects else None
    pL, pR = hooks[0].matrix_world.translation, hooks[1].matrix_world.translation
    cu = bpy.data.curves.new(nm + ".chain", 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.006; cu.bevel_resolution = 2
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
    pts = [pL, (pL + pR) / 2 - Vector((0, 0, 0.06)), pR]
    for bp_, q in zip(sp.bezier_points, pts):
        bp_.co = q; bp_.handle_left_type = bp_.handle_right_type = 'AUTO'
    ch = bpy.data.objects.new(nm + ".chain", cu); bpy.data.collections["CAST"].objects.link(ch); ch.data.materials.append(M_IRON)
    for i, hk in enumerate(hooks):
        md = ch.modifiers.new("hook%d" % i, 'HOOK'); md.object = hk
    # bezier hooks: assign control points (each bezier point = 3 verts: handle_l, co, handle_r)
    ch.modifiers["hook0"].vertex_indices_set([0, 1, 2]); ch.modifiers["hook1"].vertex_indices_set([6, 7, 8])
    md = ch.modifiers.new("hookmidL", 'HOOK'); md.object = hooks[0]; md.vertex_indices_set([3, 4, 5]); md.strength = 0.5
    md = ch.modifiers.new("hookmidR", 'HOOK'); md.object = hooks[1]; md.vertex_indices_set([3, 4, 5]); md.strength = 0.5
    for md in ch.modifiers:
        md.center = md.object.matrix_world.translation; md.matrix_inverse = md.object.matrix_world.inverted()
    set_vis(cuff_objs + [ch], [(1, 430)])

# ---- the guard's halberd: one object, standing on the floor at his left side; his left hand grips the shaft
def halberd():
    parts = [tube("Halberd_shaft", [(0, 0, 0), (0, 0, 2.15)], 0.017, bpy.data.materials["M_DarkWood"])]
    bm_ = bpy.data.meshes.new("Halberd_blade_m"); import bmesh as _bm
    b = _bm.new()
    pts = [(0.0, 0.0, 1.88), (0.20, 0.0, 1.80), (0.24, 0.0, 1.95), (0.20, 0.0, 2.10), (0.0, 0.0, 2.03)]
    vv = [b.verts.new(p) for p in pts]; b.faces.new(vv); b.to_mesh(bm_); b.free()
    bl_ = bpy.data.objects.new("Halberd_blade", bm_); sc.collection.objects.link(bl_); bl_.data.materials.append(bpy.data.materials["M_Steel"])
    so = bl_.modifiers.new("s", 'SOLIDIFY'); so.thickness = 0.008; so.offset = 0
    bpy.context.view_layer.objects.active = bl_; bpy.ops.object.select_all(action='DESELECT'); bl_.select_set(True); bpy.ops.object.modifier_apply(modifier="s")
    parts.append(bl_)
    parts.append(lathe_simple("Halberd_spike", [(0.0, 2.15), (0.02, 2.15), (0.0, 2.40)]))
    return join(parts, "EX_Halberd")
def lathe_simple(name, prof):
    import bmesh as _bm
    b = _bm.new(); rings = []
    for r, z in prof:
        rings.append([b.verts.new((r * math.cos(2 * math.pi * i / 16), r * math.sin(2 * math.pi * i / 16), z)) for i in range(16)])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(16):
            j = (i + 1) % 16; b.faces.new((r0[i], r0[j], r1[j], r1[i]))
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.data.materials.append(bpy.data.materials["M_Steel"]); return o
def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.active_object; o.name = name
    return o
def tube(name, pts, r, material):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); o.data.materials.append(material)
    bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.ops.object.convert(target='MESH'); return bpy.context.active_object
HAL = halberd(); bpy.data.collections["EXT"].objects.link(HAL); sc.collection.objects.unlink(HAL)
def halberd_at(f, xy, floor, yaw):
    L = left_of(yaw); F = fwd_of(yaw)
    p = Vector((xy[0], xy[1], floor)) + L * 0.27 + F * 0.10
    HAL.rotation_mode = 'XYZ'
    key_loc_rot(HAL, f, loc=p, rot=(0, 0, math.radians(yaw + 90)))
    return p
hp0 = halberd_at(1, GXY0, SCZ, GY0); halberd_at(430, GXY0, SCZ, GY0)
hp1 = halberd_at(431, GXY1, 0.0, GY1)
for f, hp, yw, fl in ((1, hp0, GY0, SCZ), (143, hp0, GY0, SCZ), (300, hp0, GY0, SCZ), (430, hp0, GY0, SCZ),
                      (431, hp1, GY1, 0.0), (548, hp1, GY1, 0.0), (566, hp1, GY1, 0.0), (582, hp1, GY1, 0.0), (612, hp1, GY1, 0.0), (735, hp1, GY1, 0.0)):
    bpy.context.scene.frame_set(f)
    gp = hp + Vector((0, 0, 1.12))
    rep = grip_object(G.rig, "L", f, HAL, gp, left_of(yw), finger_dir=fwd_of(yw))
    G.pole("L", f, G.bh("upperarm01.L") + left_of(yw) * 0.4 - fwd_of(yw) * 0.1 - Vector((0, 0, 0.35)))
log("halberd grips done")
# guard's free right hand: relaxed by his side; flung out for balance in the kick
for f in (1, 143, 300, 430, 431, 548):
    G.hang("R", f, GY0 if f <= 430 else GY1)
bpy.context.scene.frame_set(582)
shR = G.bh("upperarm01.R")
G.hand("R", 582, shR - left_of(GY1) * 0.45 - Vector((0, 0, 0.25)) + fwd_of(GY1) * 0.1, fwd_of(GY1), (-left_of(GY1) - Vector((0, 0, 0.6))).normalized(), pose="relaxed", skin=0.0,
       pole=shR - left_of(GY1) * 0.3 - fwd_of(GY1) * 0.3)
for f in (626, 735): G.hang("R", f, GY1)

# ---- king: arms by his sides; the "stop!" hand (right) raised palm out 160-290; pointing at the cup (left) 400-500
for f in (1, 143, 152):
    K.hang("R", f, 0); K.hang("L", f, 0)
def stop_hand(f, lift=1.0):
    bpy.context.scene.frame_set(f)
    sh = K.bh("upperarm01.R")
    palm = sh + Vector((-0.16, -0.36, 0.30 * lift))
    K.hand("R", f, palm, Vector((0, -1, 0.1)), Vector((0.05, -0.1, 1.0)).normalized(), pose="flat_palm", skin=0.0, pole=sh + Vector((-0.5, 0.1, -0.4)))
for f in (172, 200, 285): stop_hand(f, 1.0 if f != 285 else 0.9)
for f, off in ((157, (-0.40, -0.02, -0.40)), (163, (-0.45, -0.10, -0.22)), (298, (-0.45, -0.10, -0.22)), (305, (-0.40, -0.02, -0.40))):
    bpy.context.scene.frame_set(f); sh_ = K.bh("upperarm01.R")
    K.hand("R", f, sh_ + Vector(off), Vector((0, -0.3, -1)).normalized(), Vector((-0.4, -0.3, -0.6)).normalized(), pose="relaxed", skin=0.0, pole=sh_ + Vector((-0.5, 0.2, -0.3)))
for f in (310, 330, 735): K.hang("R", f, 0 if f < 330 else 30)
for f in (172, 330, 390): K.hang("L", f, 0 if f < 330 else 30)
CUPK = O["EX_KingCup"]
for f in (420, 500):
    bpy.context.scene.frame_set(f)
    sh = K.bh("upperarm01.L"); tgt = CUPK.matrix_world.translation + Vector((0, 0, 0.10))
    d = (tgt - sh).normalized()
    K.hand("L", f, tgt - d * 0.20, Vector((0, 0, -1)), d, pose="point", skin=0.0, pole=sh + Vector((0.5, 0.2, -0.4)))
for f in (540, 735): K.hang("L", f, 30)
# ---- king at the ball: arms relaxed, then the right hand to his chest (clutch) and the left hand to the floor
for f in (S2, 1478): K.hang("R", f, 0); K.hang("L", f, 0)
def chest_hand(f, s="R"):
    bpy.context.scene.frame_set(f)
    c = K.bh("spine02") if "spine02" in K.rig.pose.bones else K.bh("spine03")
    F = (K.bw("spine02").to_3x3() @ Vector((0, 0, 1))).normalized() if False else fwd_of(0)
    hit = ray_hit([o for o in (K.clothes, K.body) if o], c + Vector((-0.04, -0.7, 0.10)), Vector((0, 1, -0.05)))
    p = hit[0] if hit else c + Vector((0, -0.15, 0.1)); n = hit[1] if hit else Vector((0, -1, 0))
    K.hand(s, f, p + n * (0.045 if f < 1500 else 0.025), -n, Vector((0.6, 0, 0.8)).normalized(), pose="flat_palm", skin=0.02, pole=K.bh("upperarm01." + s) + Vector((-0.4, -0.1, -0.4)))
for f in (1486, 1500, 1522, 1545, S3 - 1): chest_hand(f)
for f in (1490, 1522): K.hang("L", f, 0, out=0.07)
for f in (1545, S3 - 1):
    bpy.context.scene.frame_set(f)
    shl = K.bh("upperarm01.L"); fl_pt = Vector((shl.x + 0.12, shl.y - 0.32, 0.0))
    K.hand("L", f, fl_pt + Vector((0, 0, 0.012)), Vector((0, 0, -1)), Vector((0.1, -1, 0)).normalized(), pose="flat_palm", skin=0.0, pole=shl + Vector((0.5, 0.3, 0.0)))
# ---- the merchant: hands resting on the counter, flung up in alarm in b4; holds and raises a cup in b13
ctop = 0.95
for f in (1, 300, 580, S3):
    bpy.context.scene.frame_set(f)
    for s, sx in (("L", 1), ("R", -1)):
        sh = M_.bh("upperarm01." + s)
        M_.hand(s, f, Vector((sh.x + sx * 0.06, 4.98, ctop + 0.025)), Vector((0, 0, -1)), Vector((0, -1, 0)), pose="flat_palm", skin=0.0, pole=sh + Vector((sx * 0.45, 0.3, -0.3)))
for f in (596, 640, 735):
    bpy.context.scene.frame_set(f)
    for s, sx in (("L", 1), ("R", -1)):
        sh = M_.bh("upperarm01." + s)
        M_.hand(s, f, sh + Vector((-sx * 0.04, -0.30, -0.06)), Vector((0, 1, 0)), Vector((sx * 0.1, 0, 1)).normalized(), pose="open_alarm", skin=0.0, pole=sh + Vector((sx * 0.5, 0.2, -0.35)))
# ---- crowd hands: relaxed at their sides at the scaffold; the women and men hold cups for the final toast
for n in ("Man1", "Woman2", "Man3"):
    C = P[n]; xy, yw = CROWD0[n]
    for f in (1, 150, 300, 735): C.hang("L", f, yw); C.hang("R", f, yw)
# the toast cups (b13): one cup each, gripped from the start of b13, raised high on the cheer, then a sip
TOAST = {}
cup_src = O["EX_StCup0"]
for i, n in enumerate(("Man1", "Woman2", "Man3", "Merchant")):
    C = P[n]; yw = CROWD1[n][1] if n in CROWD1 else 0
    cu = cup_src.copy(); cu.data = cup_src.data; cu.name = "EX_ToastCup_" + n; bpy.data.collections["EXT"].objects.link(cu)
    if cu.animation_data: cu.animation_data_clear()
    bpy.context.scene.frame_set(S3)
    sh = C.bh("upperarm01.R"); F = fwd_of(yw); L = left_of(yw)
    hold = sh + F * (0.24 if n == "Merchant" else 0.30) - L * 0.02 - Vector((0, 0, 0.24 if n == "Merchant" else 0.36))
    cu.location = hold; cu.rotation_mode = 'XYZ'; cu.rotation_euler = (0, 0, math.radians(yw))
    for c_ in list(cu.constraints): cu.constraints.remove(c_)
    bpy.context.view_layer.update()
    set_vis([cu], [(S3, END)])
    Off = hold_cup(C, "R", S3, cu, yw)
    bpy.context.scene.frame_set(S3); W0 = C.bw("wrist.R")
    up = Matrix.Translation(F * 0.10 + Vector((0, 0, 0.32)) - L * 0.06) @ W0
    t_up = 1888 + 6 * i
    C.wrist_world_key("R", S3, W0); C.wrist_world_key("R", t_up - 22, W0)
    C.wrist_world_key("R", t_up, up); C.wrist_world_key("R", t_up + 10, Matrix.Translation(Vector((0, 0, 0.04))) @ up)
    C.wrist_world_key("R", t_up + 28, up)
    drink(C, "R", cu, yw, t_up + 28, t_up + 58, t_up + 80, END + 30, None, Off=Off, release=False)
    C.wrist_world_key("R", t_up + 28, up)
    C.pole("R", S3, sh - L * 0.4 - Vector((0, 0, 0.4)) - F * 0.1); C.pole("R", t_up, sh - L * 0.5 - Vector((0, 0, 0.1)) + F * 0.1)
    if n != "Merchant":
        C.hang("L", S3, yw); C.hang("L", END, yw)
    else:
        pass
    TOAST[n] = cu
for f in (S3, END):
    bpy.context.scene.frame_set(f)
    sh = M_.bh("upperarm01.L")
    M_.hand("L", f, Vector((sh.x + 0.06, 4.98, ctop + 0.025)), Vector((0, 0, -1)), Vector((0, -1, 0)), pose="flat_palm", skin=0.0, pole=sh + Vector((0.45, 0.3, -0.3)))
# ---- ball: dancers hold one hand up (palms toward the partner, 30 cm apart, never touching); alarm after the shot
for n, (xy, yw) in BALL.items():
    if n == "Man3": continue
    C = P[n]; sgn = 1 if n == "Man1" else -1
    for f in (S2, 1460, 1478):
        bpy.context.scene.frame_set(f)
        sh = C.bh("upperarm01.R"); F = fwd_of(yw)
        C.hand("R", f, sh + F * 0.22 + Vector((0, 0, 0.12)), F, Vector((0, 0, 1)), pose="relaxed", skin=0.0, pole=sh - left_of(yw) * 0.4 - Vector((0, 0, 0.3)))
        C.hang("L", f, yw, out=0.06)
    for f in (1492, S3 - 1):
        bpy.context.scene.frame_set(f)
        for s, sx in (("L", 1), ("R", -1)):
            sh = C.bh("upperarm01." + s); F = fwd_of(yw); L = left_of(yw)
            C.hand(s, f, sh + F * 0.22 + L * sx * 0.06 - Vector((0, 0, 0.02)), F, (Vector((0, 0, 1)) + L * sx * 0.2).normalized(), pose="open_alarm", skin=0.0, pole=sh + L * sx * 0.4 - Vector((0, 0, 0.35)))
# assassin: pistol in the right hand, arm raised toward the king's back, the shot at 1478; left hand at his side
AS = P["Man3"]; axy, ayw = BALL["Man3"]
PIS = O["BA_Pistol"]
for f in (S2, 1440):
    AS.hang("L", f, ayw); AS.hang("R", f, ayw)
AS.hang("L", S3 - 1, ayw)
for f in (1462, 1478, 1500, S3 - 1):
    bpy.context.scene.frame_set(f)
    sh = AS.bh("upperarm01.R"); tgt = Vector((KB.x, KB.y, 1.25))
    d = (tgt - sh).normalized(); d.z = max(d.z, -0.15); d.normalize()
    reach = 0.50 if f >= 1478 else 0.45
    AS.hand("R", f, sh + d * reach + Vector((0, 0, -0.03)), Vector((0, 0, -1)).cross(d).cross(d) * -1 if False else left_of(ayw), d, pose="power_fist", skin=0.0,
            pole=sh - left_of(ayw) * 0.4 - Vector((0, 0, 0.35)))
bpy.context.scene.frame_set(1462)
W_ = AS.bw("wrist.R"); d = (Vector((KB.x, KB.y, 1.25)) - AS.bh("upperarm01.R")).normalized()
grip_pt = AS.bh("finger3-1.R").lerp(AS.bh("finger5-1.R"), 0.3)
PIS.rotation_mode = 'QUATERNION'
PIS.rotation_quaternion = Vector((1, 0, 0)).rotation_difference(d)
PIS.location = grip_pt - (PIS.rotation_quaternion.to_matrix() @ Vector((-0.11, 0, -0.10)))
bpy.context.view_layer.update()
owner_switch(PIS, 1462, AS.rig, "wrist.R", log=log)
set_vis([PIS], [(S2, S3 - 1)])
bpy.context.scene.frame_set(1478)
muzzle = PIS.matrix_world @ Vector((0.27, 0, 0))
FL = O["FX_MuzzleFlash"]; FL.rotation_mode = 'QUATERNION'; FL.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(PIS.matrix_world.to_3x3() @ Vector((1, 0, 0)))
FL.location = muzzle; set_vis([FL], [(1478, 1481)])
fl_l = bpy.data.lights.new("BA_MuzzleLight", 'POINT'); fl_l.color = (1.0, 0.7, 0.35); fl_l.shadow_soft_size = 0.05
flo = bpy.data.objects.new("BA_MuzzleLight", fl_l); bpy.data.collections["BALL"].objects.link(flo); flo.location = muzzle
for f, e in ((1, 0), (1477, 0), (1478, 1500), (1480, 800), (1483, 0)):
    fl_l.energy = e; fl_l.keyframe_insert("energy", frame=f)
for f, s_ in ((1478, 1.6), (1479, 2.6), (1481, 1.6)):
    FL.scale = (s_,) * 3; FL.keyframe_insert("scale", frame=f)
PUF = O["FX_GunSmoke"]; PUF.location = muzzle + (PIS.matrix_world.to_3x3() @ Vector((0.05, 0, 0.02)))
for f, s_ in ((1478, 0.15), (1484, 0.6), (1510, 1.0), (1559, 1.3)):
    PUF.scale = (s_,) * 3; PUF.keyframe_insert("scale", frame=f)
for f, z in ((1478, 0), (1559, 0.25)):
    PUF.location.z = muzzle.z + z; PUF.keyframe_insert("location", index=2, frame=f)
set_vis([PUF], [])
log("ball done")

# ---- the twins drink at the table: A coffee (right hand), B tea (right hand); left hands rest on the cloth
TABLE = O["CH_Table"]
def rest_hand_on_table(T, s, f, yaw, inward=0.10, reach=0.30):
    bpy.context.scene.frame_set(f)
    sh = T.bh("upperarm01." + s); sx = 1 if s == "L" else -1
    p = sh + fwd_of(yaw) * reach - left_of(yaw) * sx * (-inward)
    h = ray_hit([TABLE], Vector((p.x, p.y, 2.0)), (0, 0, -1))
    z = h[0].z if h else 0.877
    T.hand(s, f, Vector((p.x, p.y, z + 0.012)), Vector((0, 0, -1)), (fwd_of(yaw) + left_of(yaw) * sx * 0.3).normalized(), pose="relaxed", skin=0.0,
           pole=sh + left_of(yaw) * sx * 0.45 + fwd_of(yaw) * 0.1 - Vector((0, 0, 0.3)))
for nm in ("TwinA", "TwinB"):
    for f in (431, 700, 900, 1100, 1299):
        rest_hand_on_table(P[nm], "L", f, 0)
CUPS = {"TwinA": O["CH_CupA"], "TwinB": O["CH_CupB"]}
# drink schedule: one slow drink each in their beat, then quicker repeats in the time-lapse
SCHED = {"TwinA": [(820, 850, 880, 905, 915), (1060, 1080, 1092, 1110, 1116), (1135, 1152, 1164, 1180, 1186), (1210, 1227, 1239, 1255, 1261)],
         "TwinB": [(945, 975, 1003, 1028, 1036), (1095, 1112, 1124, 1140, 1146), (1170, 1187, 1199, 1215, 1221), (1245, 1262, 1272, 1286, 1292)]}
for nm in ("TwinA", "TwinB"):
    T = P[nm]; cup = CUPS[nm]
    rest_hand_on_table(T, "R", 431, 0, inward=-0.02); rest_hand_on_table(T, "R", 700, 0, inward=-0.02)
    for k, (g, u, sp_, dn, rl) in enumerate(SCHED[nm]):
        rest_hand_on_table(T, "R", g - (14 if k == 0 else 8), 0, inward=-0.02)
        drink(T, "R", cup, 0, g, u, sp_, dn, rl)
        owner_switch(cup, rl, None, log=log)
        rest_hand_on_table(T, "R", rl + (10 if k == 0 else 6), 0, inward=-0.02)
        # head tips back on the sip
        T.head(u, 0, -6); T.head(sp_, 0, -12); T.head(dn, 0, 4)
    rest_hand_on_table(T, "R", 1299, 0, inward=-0.02)
log("drinks done")
# the twins in the chapel: hands hang at their sides
for nm in ("TwinA", "TwinB"):
    for f in (S1, S2 - 1):
        shackle_hands(P[nm], f, 0, 0.0)

# ---- the doctors write: quill (right hand, tripod grip) on the ledger page; left hand flat on the desk
DT = 1.05 + 0.025
LEDG = [O["CH_Ledger0"], O["CH_Ledger1"]]
for i, n in enumerate(("Doctor1", "Doctor2")):
    D_ = P[n]; Q = O["CH_Quill%d" % i]; lg = LEDG[i]
    page = sum((lg.matrix_world @ Vector(c_) for c_ in lg.bound_box), Vector()) / 8; ptop = ray_hit([lg], page + Vector((0, 0, 1)), (0, 0, -1))[0]
    Fd = fwd_of(DYAW); Ld = left_of(DYAW)
    f0 = 431
    def write_hand(f, du=0.0, dv=0.0):
        bpy.context.scene.frame_set(f)
        sh = D_.bh("upperarm01.R")
        nib = ptop + XP * du + Fd * dv
        palm = nib - Fd * 0.07 + Ld * 0.05 + Vector((0, 0, 0.055))
        D_.hand("R", f, palm, Vector((0, 0, -1)), (Fd - Ld * 0.3).normalized(), pose="tripod", skin=0.0, pole=sh - Ld * 0.45 - Vector((0, 0, 0.3)))
        return nib
    nib0 = write_hand(f0)
    bpy.context.scene.frame_set(f0)
    th = D_.bh("finger1-3.R") if False else (D_.rig.matrix_world @ D_.rig.pose.bones["finger1-3.R"].tail)
    ix = D_.rig.matrix_world @ D_.rig.pose.bones["finger2-3.R"].tail
    gp = (th + ix) / 2
    ax_ = (gp - nib0).normalized()
    Q.rotation_mode = 'QUATERNION'; Q.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(ax_)
    Q.location = nib0 + Vector((0, 0, 0.0015)) + ax_ * 0.012
    bpy.context.view_layer.update()
    owner_switch(Q, f0, D_.rig, "wrist.R", log=log)
    rr = random.Random(10 + i)
    for k, f in enumerate(range(f0 + 12, 1300, 14)):
        write_hand(f, du=0.05 * math.sin(k * 0.9) + rr.uniform(-0.01, 0.01), dv=0.03 * ((k // 4) % 4) - 0.04)
    for f in (f0, 800, 1100, 1299):
        bpy.context.scene.frame_set(f)
        sh = D_.bh("upperarm01.L")
        p = lg.location + XP * (0.22 if i == 0 else -0.22) * (-1) + Fd * 0.02
        p = ptop + XP * (-0.21 if i == 0 else 0.21) * (-1)
        D_.hand("L", f, Vector((p.x, p.y, 1.075 + 0.012)), Vector((0, 0, -1)), Fd, pose="flat_palm", skin=0.0, pole=sh + Ld * 0.45 - Vector((0, 0, 0.3)))
log("doctors done")

# ---- old A: hands on his knees, then he picks up his coffee from the window table and sips with a smile
WT_CUP = O["BE_CupOld"]
def knee_hands(f):
    bpy.context.scene.frame_set(f)
    for s, sx in (("L", 1), ("R", -1)):
        kn = A_.bh("lowerleg01." + s)
        A_.hand(s, f, kn + Vector((0, 0, 0.10)) - fwd_of(AYAW) * 0.06, Vector((0, 0, -1)), fwd_of(AYAW), pose="flat_palm", skin=0.015,
                pole=A_.bh("upperarm01." + s) + left_of(AYAW) * sx * 0.4 - Vector((0, 0, 0.3)))
for f in (S3, 1640, 1665): knee_hands(f)
# the window table sits at his right hand
bpy.context.scene.frame_set(1665)
shR = A_.bh("upperarm01.R")
wt = O["BE_WinTable"]
wt_xy = shR - left_of(AYAW) * 0.42 + fwd_of(AYAW) * 0.18
dxy = Vector((wt_xy.x, wt_xy.y, 0)) - Vector((2.45, 7.0, 0))
for nm in ("BE_WinTable", "BE_CupOld", "BE_CupOld_saucer", "BE_Pot"):
    O[nm].location += dxy
bpy.context.view_layer.update()
drink(A_, "R", WT_CUP, AYAW, 1690, 1725, 1752, 1790, 1798, tilt=20)
owner_switch(WT_CUP, 1798, None, log=log)
knee_hands(1815); knee_hands(END)
A_.head(1725, 30, -6); A_.head(1752, 30, -10); A_.head(1790, 32, 0)
log("old A drink done")

# ---- the blanket over old B: a draped sheet from his chest to past his feet, laid over body and mattress (ray-cast), solid
bpy.context.scene.frame_set(S3)
import bmesh
def drape(name, x0, x1, y0, y1, nx=110, ny=70, over=(), hang=0.35, floor_z=0.45, edge=None):
    bm = bmesh.new(); grid = {}
    sources = [bvh_eval(o) for o in over]
    for i in range(nx + 1):
        for j in range(ny + 1):
            x = x0 + (x1 - x0) * i / nx; y = y0 + (y1 - y0) * j / ny
            z = None
            for b in sources:
                h = b.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1)), 5.0)
                if h[0] is not None and (z is None or h[0].z > z): z = h[0].z
            fz = floor_z if (edge is None or edge[0] <= y <= edge[1]) else floor_z - 2.2 * min(abs(y - edge[0]), abs(y - edge[1]))
            grid[i, j] = [x, y, max(z if z is not None else 0.0, fz) + 0.06]
    # smooth the top so it drapes (no body-hugging), keep the minimum clearance
    for _ in range(6):
        new = {}
        for (i, j), p in grid.items():
            nb = [grid[k] for k in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)) if k in grid]
            new[i, j] = [p[0], p[1], max(p[2], sum(q[2] for q in nb) / len(nb))]
        grid = new
    vv = {k: bm.verts.new(v) for k, v in grid.items()}
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((vv[i, j], vv[i + 1, j], vv[i + 1, j + 1], vv[i, j + 1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.data.collections["BED"].objects.link(o)
    o.data.materials.append(bpy.data.materials["M_ClothBlue"])
    so = o.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.012; so.offset = 1.0
    sd = o.modifiers.new("sd", 'SUBSURF'); sd.levels = 1; sd.render_levels = 2
    for p in o.data.polygons: p.use_smooth = True
    return o
bpy.context.scene.frame_set(S3)
neck = B_.bh("neck01"); chest_x = neck.x - hd_dir.x * 0.02
lo_x, hi_x = (bx0 + 0.05, chest_x) if HEAD_AT_HI else (chest_x, bx1 - 0.05)
bl = drape("BE_Blanket", lo_x, hi_x, by0 - 0.04, by1 + 0.04, edge=(by0 + 0.10, by1 - 0.10), over=[o for o in (B_.clothes, B_.body) if o], floor_z=mz)
set_vis([bl], [(S3, END)])
log("blanket", round(lo_x, 2), round(hi_x, 2))

# ================================================================== steam: the skull over the king's cup, wisps
SKL = O["FX_SteamSkull"]
mat_sk = bpy.data.materials["M_SteamSkull"]; opn = mat_sk.node_tree.nodes["Opacity"]
for f, v in ((1, 0.0), (360, 0.0), (400, 0.7), (470, 1.0), (505, 0.8), (540, 0.0)):
    opn.outputs[0].default_value = v; opn.outputs[0].keyframe_insert("default_value", frame=f)
for f, s_ in ((360, 0.6), (470, 1.15), (540, 1.35)):
    SKL.scale = (s_,) * 3; SKL.keyframe_insert("scale", frame=f)
for f, dz in ((360, 0.12), (470, 0.25), (540, 0.33)):
    SKL.location = CUPK.matrix_world.translation + Vector((0, 0, dz)); SKL.keyframe_insert("location", frame=f)
SKL.rotation_euler = (0, 0, math.radians(-20)); SKL.keyframe_insert("rotation_euler", frame=360)
SKL.rotation_euler = (0, 0, math.radians(-35)); SKL.keyframe_insert("rotation_euler", frame=540)
set_vis([SKL], [(360, 540)])
WP = O["FX_WispProto"]
def wisps(at, n, ranges, tag, h=0.2):
    for i in range(n):
        w = WP.copy(); w.data = WP.data; w.name = "FX_Wisp_%s%d" % (tag, i); bpy.data.collections["FX"].objects.link(w)
        w.hide_render = False; w.hide_viewport = False
        w.location = at + Vector(((i - n / 2) * 0.015, 0, 0.01)); w.rotation_mode = 'XYZ'
        for f in range(ranges[0][0], ranges[-1][1] + 1, 30):
            w.rotation_euler = (0.08 * math.sin(f * 0.05 + i), 0.08 * math.cos(f * 0.04 + i), f * 0.03 + i * 2)
            w.keyframe_insert("rotation_euler", frame=f)
        w.scale = (1, 1, h / 0.22)
        set_vis([w], ranges)
wisps(CUPK.matrix_world.translation + Vector((0, 0, 0.06)), 2, [(1, 350), (545, 735)], "king", 0.15)
for i, p in enumerate(O["EX_StPot%d" % k] for k in range(3)):
    wisps(p.matrix_world.translation + Vector((0.13, 0, 0.21)), 2, [(S3, END)], "pot%d" % i, 0.3)
wisps(O["CH_CupA"].matrix_world.translation + Vector((0, 0, 0.06)), 2, [(560, 800)], "cupA", 0.18)
wisps(O["CH_CupB"].matrix_world.translation + Vector((0, 0, 0.06)), 2, [(560, 930)], "cupB", 0.18)
# candles burn down in the time-lapse
for c in [O["CH_TabCandle0"], O["CH_TabCandle1"]]:
    fl_ = O[c.name + "_flame"]
    h0 = c.dimensions.z
    for f, s_ in ((1, 1.0), (1056, 1.0), (1290, 0.35)):
        c.scale = (1, 1, s_); c.keyframe_insert("scale", frame=f)
        fl_.location.z = c.location.z + h0 * s_ + 0.006 - (h0 - (c.dimensions.z if False else h0)) ; fl_.keyframe_insert("location", index=2, frame=f)
# all flames flicker
for o in O:
    if o.get("flame"):
        o.rotation_mode = 'XYZ'
        for f in range(1, END + 1, 6):
            s_ = 1.0 + 0.12 * math.sin(f * 0.9 + hash(o.name) % 7)
            o.scale = (1.0, 1.0, s_); o.keyframe_insert("scale", frame=f)

# ================================================================== THE ONE CAMERA
CAM = O["CAM_Film"]
CK = [  # (frame, position, target, lens)
    (1, (-2.45, -2.6, 2.10), (-2.4, 2.0, 2.45), 28),
    (70, (-2.35, -1.2, 2.40), (-2.4, 2.0, 2.65), 28),
    (135, (-2.30, -0.40, 2.75), (-2.4, 2.0, 2.80), 28),
    (175, (-2.40, -2.40, 3.30), (-2.4, 3.6, 3.60), 24),
    (205, (-2.10, -1.20, 4.20), (-2.4, 4.6, 4.60), 26),
    (235, (-1.40, 1.60, 4.80), (-2.4, 5.4, 5.55), 34),
    (300, (-1.55, 3.10, 5.55), (-2.4, 5.4, 5.80), 38),
    (360, (-1.20, 3.50, 5.60), (-2.30, 5.35, 5.45), 32),
    (430, (-1.45, 3.80, 5.45), (-2.15, 5.32, 5.35), 33),
    (500, (-1.15, 3.70, 5.50), (-2.20, 5.35, 5.40), 32),
    (527, (-0.50, 2.70, 4.40), (-1.0, 4.6, 2.4), 28),
    (548, (-0.20, 1.70, 3.00), (-0.7, 4.5, 1.4), 24),
    (580, (0.35, 2.20, 1.95), (-0.5, 4.5, 1.0), 22),
    (630, (0.45, 2.30, 1.85), (-0.1, 4.6, 1.05), 22),
    (655, (2.20, 2.60, 1.90), (2.9, 6.2, 1.90), 26),
    (672, (2.50, 3.80, 2.00), (3.0, 6.4, 1.95), 30),
    (705, (3.00, 5.40, 2.00), (3.0, 8.0, 1.65), 28),
    (745, (3.00, 7.10, 1.70), (3.0, 10.2, 1.25), 28),
    (800, (2.60, 8.05, 1.50), (2.6, 10.3, 1.25), 32),
    (870, (2.05, 8.45, 1.40), (2.45, 10.4, 1.35), 36),
    (935, (3.10, 8.45, 1.40), (3.40, 10.4, 1.35), 36),
    (1000, (3.85, 8.45, 1.40), (3.55, 10.4, 1.35), 36),
    (1056, (5.20, 7.40, 1.85), (3.8, 10.2, 1.20), 20),
    (1140, (5.90, 7.30, 1.85), (4.4, 10.2, 1.25), 18),
    (1230, (4.70, 7.90, 1.65), (5.4, 9.5, 1.30), 26),
]
def flame_c(name):
    fo = O[name + "_flame"]; return fo.matrix_world.translation + Vector((0, 0, 0.03))
FL1 = flame_c("CH_DeskCandle"); FL2 = flame_c("CP_MatchStand_c")
d1 = (FL1 - Vector((4.60, 8.20, 1.55))).normalized()
CK += [(1270, tuple(FL1 - d1 * 0.65), tuple(FL1), 36), (1292, tuple(FL1 - d1 * 0.12), tuple(FL1), 40), (S1 - 1, tuple(FL1 - d1 * 0.035), tuple(FL1), 40)]
CK2 = [(S1, tuple(FL2 - d1 * 0.035), tuple(FL2), 40), (1310, tuple(FL2 - d1 * 0.25), tuple(FL2), 38),
       (1322, (5.30, 7.90, 2.05), (3.4, 10.3, 1.35), 28), (1350, (4.70, 7.70, 2.05), (3.0, 10.1, 1.30), 26), (1400, (3.20, 7.55, 1.85), (3.0, 10.5, 1.40), 28),
       (1431, (3.00, 8.70, 2.10), (3.0, 10.2, 3.10), 30), (S2 - 1, (3.00, 9.20, 2.55), (3.0, 10.2, 3.70), 30)]
CK3 = [(S2, (3.00, 9.20, 2.55), (3.0, 10.2, 3.70), 30), (1443, (2.60, 8.30, 2.15), (2.6, 10.5, 1.90), 26), (1458, (2.70, 7.75, 1.90), (2.7, 10.5, 1.60), 24),
       (1478, (3.10, 7.65, 1.80), (3.55, 10.8, 1.55), 24), (1500, (2.80, 8.15, 1.50), (3.05, 10.4, 1.25), 34),
       (1528, (2.90, 8.45, 1.30), (3.0, 10.3, 0.85), 32), (1554, (3.00, 8.85, 1.90), (3.0, 10.2, 3.1), 30), (S3 - 1, (3.00, 9.20, 2.55), (3.0, 10.2, 3.70), 30)]
fs(S3)
SO = SEAT_OLD; Bface = B_.bh("head") + Vector((0, 0, 0.05)); Aface = A_.bh("head") + Vector((0, 0, 0.06))
CK4 = [(S3, (3.00, 9.20, 2.55), (3.0, 10.2, 3.70), 30),
       (1576, (3.20, 9.50, 2.40), tuple(mid + Vector((0, 0, 1.0))), 28),
       (1600, (3.90, 9.90, 1.90), tuple(Bface.lerp(Aface, 0.5) - Vector((0, 0, 0.1))), 28),
       (1645, (3.75, 9.55, 1.70), tuple(Bface.lerp(Aface, 0.6)), 32),
       (1690, (SO.x + 1.00, SO.y + 1.55, 1.70), tuple(Aface - Vector((0, 0, 0.15))), 26),
       (1760, (SO.x + 0.80, SO.y + 1.45, 1.60), tuple(Aface - Vector((0, 0, 0.12))), 28),
       (1825, (SO.x + 0.50, SO.y + 1.30, 1.70), tuple(Aface + Vector((0, -0.3, -0.1))), 26),
       (1845, (SO.x - 0.05, SO.y + 0.20, 1.95), (2.0, 4.5, 1.60), 28),
       (1862, (3.20, 6.15, 2.00), (1.4, 4.2, 1.50), 28),
       (1882, (3.90, 3.00, 2.40), (0.9, 4.5, 1.85), 28),
       (1945, (2.10, 1.40, 2.30), (0.65, 4.2, 1.65), 26),
       (END, (1.85, 0.85, 2.60), (0.65, 4.3, 1.75), 26)]
def bake_cam(keys, f0, f1):
    px = [pchip([(k[0], k[1][i]) for k in keys]) for i in range(3)]
    tx = [pchip([(k[0], k[2][i]) for k in keys]) for i in range(3)]
    ln = pchip([(k[0], k[3]) for k in keys])
    CAM.rotation_mode = 'QUATERNION'; prev = None
    for f in range(f0, f1 + 1):
        p = Vector([g(f) for g in px]); t = Vector([g(f) for g in tx])
        q = (t - p).to_track_quat('-Z', 'Y')
        if prev is not None and prev.dot(q) < 0: q = -q
        prev = q
        CAM.location = p; CAM.rotation_quaternion = q; CAM.data.lens = ln(f)
        CAM.keyframe_insert("location", frame=f); CAM.keyframe_insert("rotation_quaternion", frame=f); CAM.data.keyframe_insert("lens", frame=f)
bake_cam(CK, 1, S1 - 1); bake_cam(CK2, S1, S2 - 1); bake_cam(CK3, S2, S3 - 1); bake_cam(CK4, S3, END)
set_interp(CAM, 'LINEAR'); set_interp(CAM.data, 'LINEAR')
# warm flash card in front of the lens around the flame switch (S1): fades in 1294-1299, out 1300-1305
fm = bpy.data.materials.new("M_FlashCard"); fm.use_nodes = True; nt = fm.node_tree
for n in list(nt.nodes):
    if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.72, 0.38, 1); em.inputs["Strength"].default_value = 6.0
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); ms = nt.nodes.new("ShaderNodeMixShader"); ms.name = "FlashMix"
nt.links.new(tr.outputs[0], ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
for f, v in ((1, 0.0), (1295, 0.0), (1298, 1.0), (1302, 1.0), (1305, 0.0)):
    ms.inputs["Fac"].default_value = v; ms.inputs["Fac"].keyframe_insert("default_value", frame=f)
bpy.ops.mesh.primitive_plane_add(size=0.3, location=(0, 0, 0))
card = bpy.context.active_object; card.name = "FX_FlashCard"; card.data.materials.append(fm)
card.parent = CAM; card.location = (0, 0, -0.03); card.rotation_euler = (0, 0, 0)
set_vis([card], [(1295, 1305)])
flush_vis()
# ================================================================== tidy: quaternion continuity, VO, save
for p_ in P.values(): quat_continuity(p_.rig)
for o in O:
    if o.animation_data and o.animation_data.action and o.type != 'ARMATURE' and o.name != "CAM_Film":
        quat_continuity(o)
sc.sequence_editor_create()
se = sc.sequence_editor; strips = se.strips if hasattr(se, "strips") else se.sequences
for s_ in list(strips): strips.remove(s_)
snd = strips.new_sound("VO", VO, 2, 1)
sc.render.fps = 60; sc.frame_start, sc.frame_end = 1, END
open(os.path.join(os.path.dirname(OUT), "animate_log.txt"), "w").write("\n".join(LOG))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("ANIM_DONE", OUT)
