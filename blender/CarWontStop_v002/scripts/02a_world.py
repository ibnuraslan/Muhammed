# CarWontStop v001 stage B part 1 (exec'd by 02_animate.py): the world scroll, wheels, brakes glow, sparks, traffic.
import random
rnd = random.Random(7)
SCROLL = O["SCROLL"]; HERO = O["HERO"]; INTX = O["INTX"]
Y_INT, MED_X, LANE, FRONT = sc["Y_INT"], sc["MED_X"], sc["LANE"], sc["FRONT"]
C_TRAF = bpy.data.collections["TRAFFIC"]; C_WORLD = bpy.data.collections["WORLD"]

def key_linear(obj, path, idx, pts):
    for f, v in pts:
        getattr(obj, path)[idx] = v; obj.keyframe_insert(path, index=idx, frame=f)
    set_interp(obj, 'LINEAR')

# ---- the world scrolls past the car: SCROLL.y = -S(f)
key_linear(SCROLL, "location", 1, [(f, -S(f)) for f in list(range(1, FRAME_END + 1, 3)) + [FRAME_END]])
# ---- wheels roll (about X), brake discs glow and pulse, the car body buzzes very slightly
R = sc["WHEEL_R"]
for k in ("FL", "FR", "RL", "RR"):
    w_ = O["Wheel_" + k]; w_.rotation_mode = 'XYZ'
    key_linear(w_, "rotation_euler", 0, [(f, -S(f) / R) for f in list(range(1, FRAME_END + 1, 2)) + [FRAME_END]])
MG = bpy.data.materials["M_BrakeGlow"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for f in range(1, FRAME_END + 1, 12):
    base = 6.0 if f < B["B3"][0] else 14.0
    MG.default_value = base * (0.8 + 0.2 * math.sin(f * 0.9)); MG.keyframe_insert("default_value", frame=f)

# ---- the speedometer needle pinned at 120 (quivering)
PIV = O["SpeedoPivot"]; PIV.rotation_mode = 'XYZ'
base_rot = PIV.rotation_euler.copy()
NDL = O["SpeedoNeedle"]; NDL.rotation_mode = 'XYZ'
for f in range(1, FRAME_END + 1, 4):
    v = 120.0 + 1.6 * math.sin(f * 0.83) + 0.8 * math.sin(f * 2.1)
    NDL.rotation_euler = (0, 0, math.radians(135.0 - 1.6875 * v)); NDL.keyframe_insert("rotation_euler", index=2, frame=f)
# ---- sparks: short glowing streaks thrown backward off the four brakes/wheels, looping (no particle sim, retime-safe)
M_SPARK = bpy.data.materials.new("M_Spark"); M_SPARK.use_nodes = True
t_ = M_SPARK.node_tree
for n_ in list(t_.nodes):
    if n_.type != 'OUTPUT_MATERIAL': t_.nodes.remove(n_)
em_ = t_.nodes.new("ShaderNodeEmission"); em_.inputs["Color"].default_value = (1.0, 0.55, 0.12, 1); em_.inputs["Strength"].default_value = 40
t_.links.new(em_.outputs[0], t_.nodes["Material Output"].inputs["Surface"])
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((0.006, 0.11, 0.006, 1)))
spark_me = bpy.data.meshes.new("Spark"); bm.to_mesh(spark_me); bm.free(); spark_me.materials.append(M_SPARK)
SPARKS = []
for k in ("FL", "FR", "RL", "RR"):
    w_ = O["Wheel_" + k]; c_ = w_.location.copy()
    side = -1 if k[1] == "L" else 1
    em = bpy.data.objects.new("SparkEmit_" + k, None); C_WORLD.objects.link(em); em.parent = HERO
    em.location = (c_.x + side * 0.05, c_.y - 0.22, 0.03)
    n_sp = 26 if k[0] == "F" else 14
    for i in range(n_sp):
        s_ = bpy.data.objects.new("Spark", spark_me); C_WORLD.objects.link(s_); s_.parent = em
        s_.visible_shadow = False; s_.visible_diffuse = False
        life = rnd.randint(9, 16); vy = -rnd.uniform(14, 30); vx = side * rnd.uniform(0.5, 4.0) + rnd.uniform(-1, 1); vz = rnd.uniform(0.8, 4.5)
        ph = rnd.randint(0, life - 1)
        for j in range(life + 1):
            t = j / 60.0
            s_.location = (vx * t, vy * t, max(0.0, vz * t - 4.9 * t * t)); s_.keyframe_insert("location", frame=1 + j)
            sc_ = 1.0 if j < life else 0.0
            s_.scale = (1, 1 + 0.6 * (1 - j / life), 1); s_.scale = s_.scale * (1.0 - 0.6 * j / life)
            s_.keyframe_insert("scale", frame=1 + j)
        s_.rotation_euler = (math.atan2(vz, -vy) * 0.6, 0, math.atan2(vx, -vy))
        ad = s_.animation_data
        for fc in iter_fcurves(ad.action):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
            m_ = fc.modifiers.new('CYCLES')
            for kp in fc.keyframe_points: kp.co.x += ph - life if ph else 0
        SPARKS.append(s_)
    # emitter on/off: the sparks show from frame 1 (the opening shock) and whenever the camera is outside
    em.scale = (1, 1, 1); em.keyframe_insert("scale", frame=1)
log("sparks", len(SPARKS))

# ---- traffic: linked copies of the CC-BY car pack with red tail lights / white headlights
TPL = [O[n] for n in sc["TEMPLATES"] if n in O and n != "TPL_Truck"]
M_TAILB = bpy.data.materials.get("M_TrafficTail")
M_HEADT = bpy.data.materials.get("M_Headlight")
def lamp_box(par, loc, size, m):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((*size, 1)))
    me = bpy.data.meshes.new("TLamp"); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = bpy.data.objects.new("TLamp", me); C_TRAF.objects.link(o); o.parent = par; o.location = loc; o.visible_shadow = False; return o
def traffic_car(tpl, name, brake=False):
    o = bpy.data.objects.new(name, tpl.data); C_TRAF.objects.link(o); o.parent = SCROLL
    pts = [v.co for v in tpl.data.vertices]
    yb = min(p.y for p in pts); yf = max(p.y for p in pts); xw = max(p.x for p in pts)
    zt = 0.72 if tpl.name != "TPL_Truck" else 0.95
    for sx in (-1, 1):
        lamp_box(o, (sx * (xw - 0.22), yb - 0.01, zt), (0.28, 0.03, 0.10), M_TAILB)
        lamp_box(o, (sx * (xw - 0.28), yf + 0.01, 0.68), (0.24, 0.03, 0.09), M_HEADT)
    return o
def drive(o, lane_x, f_pass, rel_y, v, f0=1, f1=None):
    """o drives at v (m/s, world) in lane_x; at frame f_pass it is at rel_y (car frame)"""
    f1 = f1 or FRAME_END
    y_pass = S(f_pass) + rel_y
    o.location = (lane_x, y_pass + v * (f0 - f_pass) / 60.0, 0); o.keyframe_insert("location", frame=f0)
    o.location = (lane_x, y_pass + v * (f1 - f_pass) / 60.0, 0); o.keyframe_insert("location", frame=f1)
    set_interp(o, 'LINEAR')
TR = []
# slower cars we tear past (right lane mostly; the left lane only when the camera is not on that side)
PASS = [(LANE, 150, 24), (LANE, 300, 26), (LANE, 430, 25), (-LANE, 610, 27), (LANE, 760, 25), (LANE, 930, 26),
        (-LANE, 1060, 28), (LANE, 1180, 24), (LANE, 1300, 27), (LANE, 1410, 22), (LANE, 1470, 24), (LANE, 1600, 25),
        (-LANE, 1660, 26), (LANE, 2010, 24), (-LANE, 2080, 25), (LANE, 2230, 22), (LANE, 2380, 24), (-LANE, 2470, 23)]
for i, (lx, fp, v) in enumerate(PASS):
    o = traffic_car(TPL[i % len(TPL)], "Traffic_%02d" % i); drive(o, lx, round(fp * G_RATIO), 0.0, v); TR.append(o)
# oncoming traffic on the far carriageway (headlights streaming past)
OPP_C = MED_X - 0.75 - 0.3 - LANE * 1.5
for i in range(22):
    o = traffic_car(TPL[(i * 3) % len(TPL)], "Oncoming_%02d" % i); o.rotation_euler = (0, 0, math.pi)
    lx = OPP_C + LANE * rnd.choice((-1, 0, 1)); fp = 40 + i * 125 + rnd.randint(-30, 30)
    drive(o, lx, fp, 0.0, -30.0); TR.append(o)
# the stopped queue at the red light (brake lights on), in INTX local space
QUEUE = [(-LANE, ["TPL_Truck", "TPL_sedan", "TPL_suv"]), (0.0, ["TPL_minivan", "TPL_wagon", "TPL_hatchback", "TPL_sedan"]),
         (LANE, ["TPL_pickup", "TPL_compact", "TPL_suv"])]
for lx, names in QUEUE:
    y = -1.2
    for j, n in enumerate(names):
        tpl = O[n]; pts = [v.co for v in tpl.data.vertices]; yb = min(p.y for p in pts); yf = max(p.y for p in pts)
        o = traffic_car(tpl, "Queue_%s_%d" % (n[4:], j)); o.parent = INTX
        o.location = (lx + rnd.uniform(-0.15, 0.15), y - yf, 0); o.rotation_euler = (0, 0, math.radians(rnd.uniform(-1.2, 1.2)))
        y = y - (yf - yb) - 1.6
    bpy.ops.object.light_add(type='POINT', location=(0, 0, 0)); L = bpy.context.active_object; L.name = "L_QueueBrake"
    L.data.energy = 250; L.data.color = (1.0, 0.04, 0.02); L.data.shadow_soft_size = 1.0; L.parent = INTX; L.location = (lx, y - 0.5, 0.8)
    for c in list(L.users_collection): c.objects.unlink(L)
    C_WORLD.objects.link(L)
log("traffic", len(TR), "queue done; Y_INT", Y_INT)
