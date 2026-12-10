# LincolnAssassination v004, part 2 (exec'd by v004_build.py): the ONE camera, CAM_Film.
# Keyed framings, interpolated per frame (monotone PCHIP on position, view yaw/pitch and lens: no overshoot, no snaps).
# Three segments joined by a short white flash (<= 0.22 s): theatre -> street at f893, street -> barn at f1131.
G = bpy.data.objects["Gunman"]; HO = bpy.data.objects["Horse"]
def bw(rig, bone, f, off=(0, 0, 0)):
    sc.frame_set(f); pb = rig.pose.bones[bone]; return rig.matrix_world @ pb.head + V(off)
def gh(f, off=(0, 0, 0)): return bw(G, "head", f, off)
def gs(f, off=(0, 0, 0)): return bw(G, "spine03" if "spine03" in G.pose.bones else "spine01", f, off)
SOLD = [bpy.data.objects["Soldier%d" % i] for i in (1, 2, 3)]
def sold(f, off=(0, 0, 0)):
    sc.frame_set(f); p = sum((s.matrix_world @ s.pose.bones["head"].head for s in SOLD), V()) / 3; return p + V(off)
GUN_T = V((10.60, -1.37, 3.00))           # between the muzzle and the top hat (S05 profile)
ACT = V((4.3, -0.7, 1.37))               # the two actors' faces (S05A)
SEGS = [
  [  # ---------------- theatre: box -> out over the rail to the actors -> back to the gun -> swoop to the stage
    (1,   lambda: V((12.34, -1.80, 3.57)), lambda: V((7.82, 0.01, 2.27)), 24),      # raised: the top hat sits below the playbill banner
    (40,  lambda: V((12.26, -1.70, 3.58)), lambda: V((8.90, -0.50, 2.50)), 24),
    (90,  lambda: V((12.13, -1.50, 3.55)), lambda: V((10.87, -1.51, 2.90)), 24),
    (106, lambda: V((12.02, -0.80, 3.40)), lambda: V((11.05, -1.65, 2.92)), 22),
    (122, lambda: V((11.63, 0.06, 3.08)), lambda: V((11.04, -1.83, 2.88)), 20),
    (160, lambda: V((11.61, -0.04, 3.09)), lambda: V((11.02, -1.82, 2.89)), 20),
    (180, lambda: V((11.20, 0.15, 3.45)), lambda: V((10.55, -1.55, 3.00)), 18),    # high on his right: the gun aimed at the back of the hat
    (262, lambda: V((11.00, 0.10, 3.40)), lambda: V((10.55, -1.55, 3.00)), 18),
    (282, lambda: V((10.75, -1.20, 3.85)), lambda: V((11.53, -2.06, 3.14)), 28),    # over the gun arm ...
    (305, lambda: V((10.55, -2.35, 3.12)), lambda: V((11.53, -2.06, 3.14)), 40),    # ... "Then, he waited": his face
    (352, lambda: V((10.64, -2.24, 3.12)), lambda: V((11.53, -2.06, 3.14)), 40),
    (380, lambda: V((8.45, -2.45, 3.25)), lambda: V((11.20, -1.70, 3.00)), 30),     # backs out of the box: gunman behind the president
    (405, lambda: V((5.45, -3.15, 1.55)), lambda: ACT, 55),
    (420, lambda: V((5.30, -3.10, 1.50)), lambda: ACT, 62),
    (438, lambda: V((5.22, -3.05, 1.50)), lambda: ACT, 62),
    (456, lambda: V((8.30, -2.55, 2.95)), lambda: GUN_T, 26),                        # back up into the box for the trigger
    (471, lambda: V((10.20, -3.15, 3.30)), lambda: V((10.95, -1.30, 3.00)), 16),     # front-left corner: his face, the gun, the hat
    (525, lambda: V((10.25, -3.10, 3.30)), lambda: V((10.95, -1.30, 3.00)), 16),
    (556, lambda: V((9.75, -2.80, 3.20)), lambda: gh(556, (0, 0, -0.25)), 28),
    (574, lambda: V((8.75, -2.78, 3.05)), lambda: gh(574, (0, 0, -0.25)), 26),
    (589, lambda: V((7.00, -3.00, 2.20)), lambda: V((5.50, 1.00, 1.40)), 24),     # swoop out over the stage (the actors)
    (634, lambda: V((5.40, -0.60, 1.30)), lambda: V((9.00, -1.60, 3.20)), 26),     # ... and round: he is on the ledge
    (660, lambda: V((5.35, -0.65, 1.25)), lambda: gs(650, (0, 0, 0.2)), 26),
    (684, lambda: V((5.10, -1.40, 1.15)), lambda: gs(684, (0, 0, 0.1)), 26),
    (705, lambda: V((4.60, -3.30, 0.95)), lambda: gs(705, (0, 0, 0.1)), 26),
    (738, lambda: V((4.95, -3.25, 0.78)), lambda: V((7.55, -1.75, 0.62)), 26),
    (772, lambda: V((7.24, 0.71, 1.38)), lambda: V((7.63, -1.87, 0.47)), 30),
    (796, lambda: V((7.26, 0.60, 1.34)), lambda: V((7.63, -1.87, 0.50)), 30),
    (818, lambda: V((5.00, -1.85, 1.28)), lambda: gs(818, (0, 0, 0.15)), 28),
    (850, lambda: V((4.46, -1.91, 1.32)), lambda: gs(850, (0, 0, 0.15)), 28),
    (892, lambda: V((3.95, -1.94, 1.36)), lambda: gs(892, (0, 0, 0.15)), 28),
  ],
  [  # ---------------- street: the horse comes at us, the rider on "horseback", past the poster, whip to the manhunt
    (893,  lambda: V((102.9, 11.0, 0.80)), lambda: bw(HO, "torso", 893), 30),
    (930,  lambda: V((102.7, 9.2, 1.00)), lambda: bw(HO, "torso", 930), 30),
    (952,  lambda: V((100.3, 7.2, 2.05)), lambda: gh(952), 40),
    (964,  lambda: V((99.8, 6.4, 2.25)), lambda: gh(964), 45),
    (982,  lambda: V((98.4, 4.6, 2.00)), lambda: gs(982), 35),
    (1000, lambda: V((96.8, 3.4, 1.60)), lambda: V((104.0, 3.2, 1.90)), 26),
    (1018, lambda: V((96.8, 2.6, 1.60)), lambda: V((104.0, 0.4, 1.80)), 26),
    (1026, lambda: V((97.9, 3.5, 1.30)), lambda: V((104.0, 6.0, 1.80)), 25),
    (1034, lambda: V((100.4, 5.4, 0.85)), lambda: V((100.6, 12.0, 1.50)), 24),
    (1080, lambda: V((100.4, 5.0, 0.87)), lambda: V((100.55, 10.0, 1.52)), 24),
    (1130, lambda: V((100.4, 4.4, 0.90)), lambda: V((100.50, 8.5, 1.55)), 24),
  ],
  [  # ---------------- barn: hiding behind the bales -> over his shoulder as they come in -> round to his raised hands
    (1131, lambda: V((199.60, 1.25, 0.55)), lambda: V((201.25, 2.50, 0.62)), 35),
    (1200, lambda: V((199.58, 1.15, 0.60)), lambda: V((201.29, 2.52, 0.65)), 35),
    (1250, lambda: V((199.45, 1.45, 0.95)), lambda: gh(1250), 32),
    (1270, lambda: V((199.60, 3.70, 1.95)), lambda: V((200.30, -4.00, 1.10)), 24),    # up behind his left shoulder (clear of his head)
    (1290, lambda: V((202.40, 3.90, 1.75)), lambda: V((200.30, -4.00, 1.10)), 22),    # over his shoulder: the soldiers come in
    (1306, lambda: V((202.30, 3.80, 1.72)), lambda: V((200.30, -4.00, 1.15)), 22),
    (1324, lambda: V((201.20, 4.60, 2.30)), lambda: V((199.80, -3.00, 1.20)), 22),    # up over his head, not round the back of it
    (1345, lambda: V((199.75, 2.40, 1.60)), lambda: gh(1345), 26),                    # "found him": his face
    (1370, lambda: V((200.55, 0.65, 1.17)), lambda: V((201.25, 2.30, 1.60)), 30),
    (1503, lambda: V((200.55, 0.80, 1.20)), lambda: V((201.25, 2.30, 1.75)), 30),
  ],
]
FLASH = [893, 1131]

def pchip(pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; n = len(xs)
    if n == 1: return lambda x: ys[0]
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]; d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [0.0] * n
    m[0] = d[0]; m[-1] = d[-1]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0: m[i] = 0.0
        else:
            w1 = 2 * h[i] + h[i - 1]; w2 = h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    if n > 2:
        for j in (0, n - 1): m[j] = 0.0   # ease in/out at segment ends
    def f(x):
        if x <= xs[0]: return ys[0]
        if x >= xs[-1]: return ys[-1]
        i = max(k for k in range(n - 1) if xs[k] <= x); t = (x - xs[i]) / h[i]
        h00 = 2 * t**3 - 3 * t**2 + 1; h10 = t**3 - 2 * t**2 + t; h01 = -2 * t**3 + 3 * t**2; h11 = t**3 - t**2
        return h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1]
    return f

CAMKEYS = []
PQ = [None]
for seg in SEGS:
    ks = [(f, V(pf()), V(tf()), lens) for f, pf, tf, lens in seg]
    yaws, pits = [], []; prev = None
    for f, p, t, l in ks:
        d = (t - p).normalized(); yw = math.atan2(d.y, d.x); pt = math.asin(max(-1, min(1, d.z)))
        if prev is not None:
            while yw - prev > math.pi: yw -= 2 * math.pi
            while yw - prev < -math.pi: yw += 2 * math.pi
        prev = yw; yaws.append(yw); pits.append(pt)
    fx = [pchip([(k[0], k[1][i]) for k in ks]) for i in range(3)]
    fy = pchip([(k[0], y) for k, y in zip(ks, yaws)]); fp = pchip([(k[0], p) for k, p in zip(ks, pits)])
    fl = pchip([(k[0], k[3]) for k in ks])
    for f in range(ks[0][0], ks[-1][0] + 1):
        p = V([fx[i](f) for i in range(3)]); yw, pt = fy(f), fp(f)
        d = V((math.cos(pt) * math.cos(yw), math.cos(pt) * math.sin(yw), math.sin(pt)))
        q = d.to_track_quat('-Z', 'Y')
        if CAMKEYS and getattr(CAM, '_pq', None) is not None and False: pass
        if PQ[0] is not None and PQ[0].dot(q) < 0: q = -q
        PQ[0] = q
        CAM.location = p; CAM.rotation_quaternion = q; cd.lens = fl(f)
        CAM.keyframe_insert("location", frame=f); CAM.keyframe_insert("rotation_quaternion", frame=f); cd.keyframe_insert("lens", frame=f)
        CAMKEYS.append((f, tuple(p), tuple(d), fl(f)))
set_interp(CAM, 'LINEAR'); set_interp(cd, 'LINEAR')
# quaternion sign continuity
for fc in fcurves(CAM): pass

# flash card: an emissive white card just in front of the lens, transparent except across the set changes
me = bpy.data.meshes.new("CAM_FlashCard")
me.from_pydata([(-0.05, -0.05, 0), (0.05, -0.05, 0), (0.05, 0.05, 0), (-0.05, 0.05, 0)], [], [(0, 1, 2, 3)])
FC = bpy.data.objects.new("CAM_FlashCard", me); bpy.data.collections["Cameras"].objects.link(FC)
FC.parent = CAM; FC.location = (0, 0, -0.035)
FC.visible_shadow = False; FC.visible_diffuse = False; FC.visible_glossy = False; FC.visible_transmission = False
mf = bpy.data.materials.new("M_FlashCard"); mf.use_nodes = True; nt_ = mf.node_tree
for n_ in list(nt_.nodes):
    if n_.type != 'OUTPUT_MATERIAL': nt_.nodes.remove(n_)
fe = nt_.nodes.new("ShaderNodeEmission"); fe.inputs["Strength"].default_value = 8.0; fe.inputs["Color"].default_value = (1, 1, 1, 1)
ftr = nt_.nodes.new("ShaderNodeBsdfTransparent"); fmx = nt_.nodes.new("ShaderNodeMixShader"); fmx.name = "FlashMix"
nt_.links.new(ftr.outputs[0], fmx.inputs[1]); nt_.links.new(fe.outputs[0], fmx.inputs[2]); nt_.links.new(fmx.outputs[0], nt_.nodes["Material Output"].inputs["Surface"])
me.materials.append(mf)
fmx.inputs["Fac"].default_value = 0.0; fmx.inputs["Fac"].keyframe_insert("default_value", frame=1)
for tf_ in FLASH:
    for f, v in ((tf_ - 7, 0.0), (tf_ - 3, 1.0), (tf_ + 2, 1.0), (tf_ + 6, 0.0)):
        fmx.inputs["Fac"].default_value = v; fmx.inputs["Fac"].keyframe_insert("default_value", frame=f)
sc["CAM_KEYS"] = json.dumps(CAMKEYS)
print("CAMERA keyed", len(CAMKEYS), "frames")
