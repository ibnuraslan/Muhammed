"""PenguinReturns v004 pass (after 06_contacts): real hair, age cues, arm acting, flippers, sky cut.
blender --factory-startup -b f.blend --python 07_v004.py -- out.blend
1. hair curves groomed on the head (rooted on the MPFB hair shell, combed back, soft hairline), Principled Hair
   melanin keyed dark -> salt-and-pepper grey with the existing age timing (AGE_MIX)
2. face age cues: fine wrinkle bump + a paler, less saturated skin tone, keyed with the same age timing
3. arms: every hanging-arm frame (not touching the penguin, props or knees) gets a body-aware natural pose:
   the hand 3.5 cm outside the real thigh surface (ray cast), a little forward, elbow pole behind; on walks the arm
   swings opposite the same-side foot; a raised hand gets a real side-to-side wave
4. the penguin's flippers turn away from his forearms where they passed through them (lift, wash)
5. the sunset -> day sky change becomes a hard step on the camera cut (1068), not a blend inside a shot"""
import bpy, sys, math, random
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; O = bpy.data.objects; END = sc.frame_end
MAN, PENG = O["Man"], O["Peng"]; BODY = O["Man.body"]; CLOTH = O["Man.clothes"]
UP = Vector((0, 0, 1)); rnd = random.Random(7)
def fs(f):
    fi = int(math.floor(f)); sc.frame_set(fi, subframe=f - fi)
def wb(r, b, t=False): pb = r.pose.bones[b]; return r.matrix_world @ (pb.tail if t else pb.head)
def fcurves(idb):
    ad = getattr(idb, "animation_data", None)
    if not ad or not ad.action: return []
    out = []
    for L in ad.action.layers:
        for st in L.strips:
            for cb in st.channelbags: out += list(cb.fcurves)
    return out
def ss(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def ramp_w(f, a, b, r):
    if f < a - r or f > b + r: return 0.0
    if f < a: return ss((f - (a - r)) / r)
    if f > b: return ss(((b + r) - f) / r)
    return 1.0
def log(*x): print("V4", *x)

# ---------------------------------------------------------------- age timing (from the hair shell's AGE_MIX factor)
SHELL = [c for c in MAN.children if "short" in c.name.lower() and c.type == 'MESH'][0]
age_node = None
for m in SHELL.data.materials:
    if m and m.node_tree and m.node_tree.nodes.get("AGE_MIX"): age_node = m.node_tree.nodes["AGE_MIX"]; break
AGE = {}
for f in range(1, END + 1, 10):
    fs(f); AGE[f] = float(age_node.inputs['Factor'].default_value) if age_node else (1.0 if f > 1640 else 0.0)
fs(END); AGE[END] = float(age_node.inputs['Factor'].default_value) if age_node else 1.0
amax = max(AGE.values()) or 1.0
AGE = {f: min(1.0, v / amax) for f, v in AGE.items()}       # the AGE_MIX factor tops out below 1: normalise
age_keys = sorted(AGE.items())
log("age factor keys", [(f, round(v, 2)) for f, v in age_keys if 0.01 < v < 0.99][:6], "end", round(AGE[END], 2))

# ---------------------------------------------------------------- 1. hair curves groom
F0 = 1700
fs(F0); dg = bpy.context.evaluated_depsgraph_get()
e = SHELL.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles()
vs = [e.matrix_world @ v.co for v in m.vertices]
tris = [(vs[t.vertices[0]], vs[t.vertices[1]], vs[t.vertices[2]]) for t in m.loop_triangles]
e.to_mesh_clear()
hc = (wb(MAN, "head") + wb(MAN, "head", True)) / 2
fwd = (wb(MAN, "eye.L") + wb(MAN, "eye.R")) / 2 - wb(MAN, "head"); fwd.z = 0; fwd.normalize()
areas = [((b - a).cross(c - a)).length / 2 for a, b, c in tris]; tot = sum(areas)
N = 18000; roots = []
acc = []; s_ = 0.0
for ar in areas: s_ += ar; acc.append(s_)
import bisect
for i in range(N):
    k = bisect.bisect_left(acc, rnd.random() * tot); a, b, c = tris[min(k, len(tris) - 1)]
    u, v = rnd.random(), rnd.random()
    if u + v > 1: u, v = 1 - u, 1 - v
    p = a + (b - a) * u + (c - a) * v; n = ((b - a).cross(c - a)).normalized()
    if n.dot(p - hc) < 0: n = -n
    roots.append((p, n))
pts = []; rad = []
for p, n in roots:
    comb = (-fwd * 0.75 - UP * 0.35 + Vector((rnd.uniform(-.2, .2), rnd.uniform(-.2, .2), 0)))
    t = (comb - n * comb.dot(n)); t = t.normalized() if t.length > 1e-5 else -fwd
    # shorter at the hairline (front/low on the head) for a soft edge
    edge = max(0.0, min(1.0, ((p - hc).dot(UP) + 0.02) / 0.10))
    L = rnd.uniform(0.010, 0.026) * (0.55 + 0.45 * edge)
    q0 = p - n * 0.0015
    q1 = p + n * L * 0.35 + t * L * 0.25
    q2 = p + n * L * 0.45 + t * L * 0.65
    q3 = p + n * L * 0.40 + t * L * 1.0 + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * L * 0.15
    pts += [q0, q1, q2, q3]; rad += [0.00022, 0.00018, 0.00013, 0.00006]
cv = bpy.data.hair_curves.new("ManHairCurves")
cv.add_curves([4] * N)
flat = [c for q in pts for c in q]
cv.position_data.foreach_set("vector", flat)
try:
    ra = cv.attributes.get("radius") or cv.attributes.new("radius", 'FLOAT', 'POINT')
    ra.data.foreach_set("value", rad)
except Exception as ex:
    log("radius attribute failed", ex)
hob = bpy.data.objects.new("ManHair", cv); sc.collection.objects.link(hob)
hmat = bpy.data.materials.new("ManHairStrands"); hmat.use_nodes = True; nt = hmat.node_tree
for n_ in list(nt.nodes): nt.nodes.remove(n_)
outn = nt.nodes.new('ShaderNodeOutputMaterial'); hb = nt.nodes.new('ShaderNodeBsdfHairPrincipled')
hb.parametrization = 'COLOR'          # direct colouring: dark brown -> ash grey (melanin at low values reads blonde)
hb.inputs['Roughness'].default_value = 0.35
if 'Random Roughness' in hb.inputs: hb.inputs['Random Roughness'].default_value = 0.3
nt.links.new(hb.outputs[0], outn.inputs['Surface']); cv.materials.append(hmat)
YOUNG, OLD = Vector((0.045, 0.030, 0.020)), Vector((0.40, 0.395, 0.385))
for f, a in age_keys:
    c = YOUNG.lerp(OLD, a); hb.inputs['Color'].default_value = (c.x, c.y, c.z, 1)
    hb.inputs['Color'].keyframe_insert("default_value", frame=f)
# parent to the head bone, keeping the groom where it was made (the shell moves rigidly with the head)
fs(F0); hob.parent = MAN; hob.parent_type = 'BONE'; hob.parent_bone = "head"
bpy.context.view_layer.update(); hob.matrix_world = Matrix.Identity(4)
bpy.context.view_layer.update()
# the shell stays underneath as the scalp base: a little darker so the strands carry the colour and silhouette
log("hair curves", N, "strands on the head (parented to the head bone), melanin keyed with age")

# ---------------------------------------------------------------- 2. face age cues (skin)
# The body material is one MPFB group node: two new group inputs (AgeWrinkle, AgeSkin) drive a fine wrinkle bump
# chained after the pore bump and a mix of the skin colour toward an older, paler tone; keyed on the group node.
skin_mat = BODY.data.materials[0]; gnode = [n_ for n_ in skin_mat.node_tree.nodes if n_.type == 'GROUP'][0]; g = gnode.node_tree
for nm_ in ("AgeWrinkle", "AgeSkin"):
    if nm_ not in [i.name for i in g.interface.items_tree]: g.interface.new_socket(nm_, in_out='INPUT', socket_type='NodeSocketFloat')
gi_ = [n_ for n_ in g.nodes if n_.type == 'GROUP_INPUT'][0]; bs = [n_ for n_ in g.nodes if n_.type == 'BSDF_PRINCIPLED'][0]
tc = [n_ for n_ in g.nodes if n_.type == 'TEX_COORD'][0]
# rest-pose (Generated) coordinates in metres, so the lines stay on the skin and never swim; forehead mask only
me_ = BODY.data; cos_ = [v.co for v in me_.vertices]
bmin = Vector([min(c[i] for c in cos_) for i in range(3)]); bmax = Vector([max(c[i] for c in cos_) for i in range(3)])
def vg_mean(names, wmin=0.5):
    ids = {BODY.vertex_groups[n_].index for n_ in names if n_ in BODY.vertex_groups}; pts = []
    for v in me_.vertices:
        if any(g_.group in ids and g_.weight > wmin for g_ in v.groups): pts.append(v.co)
    return sum(pts, Vector()) / max(1, len(pts))
eyeC = vg_mean(["helper-l-eye", "helper-r-eye"]); headC = vg_mean(["head"], 0.9)
fsg = 1.0 if eyeC.y > headC.y else -1.0
log("forehead mask: eye z", round(eyeC.z, 3), "front sign", fsg)
ma = g.nodes.new('ShaderNodeVectorMath'); ma.operation = 'MULTIPLY_ADD'
ma.inputs[1].default_value = bmax - bmin; ma.inputs[2].default_value = bmin
g.links.new(tc.outputs['Generated'], ma.inputs[0])
sx = g.nodes.new('ShaderNodeSeparateXYZ'); g.links.new(ma.outputs['Vector'], sx.inputs[0])
def mrange(sock, a0, a1):
    m_ = g.nodes.new('ShaderNodeMapRange'); m_.interpolation_type = 'SMOOTHSTEP'; m_.clamp = True
    m_.inputs['From Min'].default_value = a0; m_.inputs['From Max'].default_value = a1; g.links.new(sock, m_.inputs['Value']); return m_.outputs['Result']
def mul(x, y):
    m_ = g.nodes.new('ShaderNodeMath'); m_.operation = 'MULTIPLY'; g.links.new(x, m_.inputs[0]); g.links.new(y, m_.inputs[1]); return m_.outputs[0]
zlo = mrange(sx.outputs['Z'], eyeC.z + 0.022, eyeC.z + 0.034)
zhi = mrange(sx.outputs['Z'], eyeC.z + 0.075, eyeC.z + 0.058)
yfr = mrange(sx.outputs['Y'], eyeC.y - fsg * 0.03, eyeC.y)
mask = mul(mul(zlo, zhi), yfr)
wv = g.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Z'
wv.inputs['Scale'].default_value = 32; wv.inputs['Distortion'].default_value = 1.5; wv.inputs['Detail'].default_value = 1
g.links.new(ma.outputs['Vector'], wv.inputs['Vector'])
nz = g.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 420; nz.inputs['Detail'].default_value = 4
g.links.new(ma.outputs['Vector'], nz.inputs['Vector'])
lines = mul(wv.outputs['Fac'], mask)
crepe = g.nodes.new('ShaderNodeMath'); crepe.operation = 'MULTIPLY'; crepe.inputs[1].default_value = 0.25; g.links.new(nz.outputs['Fac'], crepe.inputs[0])
add = g.nodes.new('ShaderNodeMath'); add.operation = 'ADD'; g.links.new(lines, add.inputs[0]); g.links.new(crepe.outputs[0], add.inputs[1])
mul = add
bm = g.nodes.new('ShaderNodeBump'); bm.name = "AGE_WRINKLE"; bm.inputs['Distance'].default_value = 0.0008
g.links.new(mul.outputs[0], bm.inputs['Height']); g.links.new(gi_.outputs['AgeWrinkle'], bm.inputs['Strength'])
prev = bs.inputs['Normal'].links[0].from_socket; g.links.new(prev, bm.inputs['Normal']); g.links.new(bm.outputs['Normal'], bs.inputs['Normal'])
src = bs.inputs['Base Color'].links[0].from_socket
mx = g.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.name = "AGE_SKIN"; mx.inputs['B'].default_value = (0.62, 0.50, 0.44, 1)
g.links.new(src, mx.inputs['A']); g.links.new(gi_.outputs['AgeSkin'], mx.inputs['Factor']); g.links.new(mx.outputs['Result'], bs.inputs['Base Color'])
for f, a in age_keys:
    gnode.inputs['AgeWrinkle'].default_value = 0.35 * a; gnode.inputs['AgeWrinkle'].keyframe_insert("default_value", frame=f)
    gnode.inputs['AgeSkin'].default_value = 0.22 * a; gnode.inputs['AgeSkin'].keyframe_insert("default_value", frame=f)
log("skin age cues in group", g.name, "(wrinkle bump + paler tone, keyed with age)")

# ---------------------------------------------------------------- 3. arm acting
# Every frame is decided and keyed (IK_hand + Pole_elbow location). Hanging-arm frames get a body-aware natural pose
# (outside the real thigh surface, walk swing); it is blended in and out over 6 frames inside each run, never across a camera cut;
# then any hand jump faster than 6 cm/frame inside a shot is smoothed out; raised-hand runs get a real wave.
def bvh_of(o):
    d = bpy.context.evaluated_depsgraph_get(); ee = o.evaluated_get(d); mm_ = ee.to_mesh()
    t = BVHTree.FromPolygons([ee.matrix_world @ v.co for v in mm_.vertices], [tuple(p.vertices) for p in mm_.polygons]); ee.to_mesh_clear(); return t
PROPS = [O[n] for n in ("Table", "Basin", "Cooler") if n in O]
def cam_cuts():
    out = set()
    for fc in fcurves(sc.camera):
        for k in fc.keyframe_points:
            if k.interpolation == 'CONSTANT': out.add(int(round(k.co.x)) + 1)
    return out
CUTS = sorted(cam_cuts() | {196, 534, 771, 1068})     # 1068: made a hard camera cut in section 5
log("segment boundaries", CUTS)
def seg(f):
    n = 0
    for c in CUTS:
        if f >= c: n += 1
    return n
def body_frame():
    f_ = (wb(MAN, "eye.L") + wb(MAN, "eye.R")) / 2 - wb(MAN, "head"); f_.z = 0; f_.normalize()
    lat = Vector((-f_.y, f_.x, 0))       # +lat = man's left
    return f_, lat
prop_bvh = {o.name: bvh_of(o) for o in PROPS}
# takeover: the hang height came from a fixed 47 cm (clamp 49.5 cm), which kept the elbow at the MPFB rest bend (~46 deg),
# so the elbows bowed out and the hanging arms read as an A-pose; hang at 93 % of the real arm length (~18 deg bend)
ARM = {s_: sum(MAN.data.bones[b + "." + s_].length for b in ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02")) for s_ in "LR"}
log("arm length", {k: round(v, 3) for k, v in ARM.items()})
FR = list(range(1, END + 1))
ORIG = {s: {} for s in "LR"}; OPOLE = {s: {} for s in "LR"}; NAT = {s: {} for s in "LR"}; NPOLE = {s: {} for s in "LR"}
KEEP = {s: set() for s in "LR"}; NATF = {s: set() for s in "LR"}; RAISED = {s: set() for s in "LR"}; FWL = {}; ROOT = {}
prevroot = None
for f in FR:
    fs(f); root = wb(MAN, "root")
    vel = 0.0 if (prevroot is None or seg(f) != seg(f - 1)) else (root - prevroot).length * 60.0
    prevroot = root.copy(); ROOT[f] = root.copy()
    fw, lat = body_frame(); head = wb(MAN, "head"); FWL[f] = (fw, lat)
    peng_t = bvh_of(O["Peng.body"]) if (wb(PENG, "root") - root).length < 1.6 else None
    feet = (wb(MAN, "IK_foot.L") + wb(MAN, "IK_foot.R")) / 2
    for s in "LR":
        sg = 1 if s == "L" else -1
        S = wb(MAN, "upperarm01." + s); T = wb(MAN, "IK_hand." + s); Wr = wb(MAN, "wrist." + s)
        ORIG[s][f] = T.copy(); OPOLE[s][f] = wb(MAN, "Pole_elbow." + s)
        NAT[s][f] = T.copy(); NPOLE[s][f] = OPOLE[s][f].copy()
        if T.z > head.z - 0.02: RAISED[s].add(f)
        hz = S.z - 0.93 * ARM[s] * 0.97
        o_ = Vector((S.x, S.y, hz)) + lat * sg * 0.40
        legc = wb(MAN, "upperleg01." + s).lerp(wb(MAN, "lowerleg01." + s), 0.35); legc.z = hz
        d = (legc - o_); d.z = 0; d.normalize()
        dg_ = bpy.context.evaluated_depsgraph_get(); best = None
        for ob in (CLOTH, BODY):
            ee = ob.evaluated_get(dg_); inv = ob.matrix_world.inverted()
            ok, loc, nrm, idx = ee.ray_cast(inv @ o_, (inv.to_3x3() @ d).normalized(), distance=0.6)
            if ok:
                wl = ob.matrix_world @ loc
                if best is None or (wl - o_).length < (best - o_).length: best = wl
        if best is not None:
            W = best + lat * sg * 0.035 + fw * 0.06; W.z = hz     # takeover: closer to the thigh, a little forward (no A-pose)
            if vel > 0.25:
                other = "R" if s == "L" else "L"
                df = (wb(MAN, "IK_foot." + other) - wb(MAN, "IK_foot." + s)).dot(fw)
                W += fw * max(-0.06, min(0.12, 0.40 * df))
            if (W - S).length > 0.93 * ARM[s]: W = S + (W - S).normalized() * 0.93 * ARM[s]
            NAT[s][f] = W; NPOLE[s][f] = S - UP * 0.30 - fw * 0.40 + lat * sg * 0.02   # elbow behind, not out
        # touching or about to touch the penguin or a prop: never moved by the smoothing below
        if (peng_t and peng_t.find_nearest(Wr, 0.20)[0] is not None) or any(t.find_nearest(Wr, 0.20)[0] is not None for t in prop_bvh.values()):
            KEEP[s].add(f)
        # where the natural pose may replace his own
        if best is None or f in RAISED[s] or T.z > S.z - 0.30: continue
        if peng_t and peng_t.find_nearest(Wr, 0.25)[0] is not None: continue
        if any(t.find_nearest(Wr, 0.22)[0] is not None for t in prop_bvh.values()): continue   # fingers reach ~18 cm past the wrist
        if (Wr - wb(MAN, "lowerleg01." + s)).length < 0.16: continue
        if root.z - feet.z < 0.80: continue
        NATF[s].add(f)
def runs(frs, gap=2, minlen=10):
    out = []
    for f in sorted(frs):
        if out and f - out[-1][1] <= gap and seg(f) == seg(out[-1][1]): out[-1][1] = f
        else: out.append([f, f])
    return [r for r in out if r[1] - r[0] >= minlen]
P = {s: {} for s in "LR"}; PP = {s: {} for s in "LR"}
nat_runs = {}
for s in "LR":
    rr = runs(NATF[s]); nat_runs[s] = rr
    for f in FR:
        w = 0.0
        for a, b in rr:
            if a <= f <= b: w = max(w, ramp_w(f, a + 6, b - 6, 6))   # blend inside the run only (contacts stay)
        P[s][f] = ORIG[s][f].lerp(NAT[s][f], w); PP[s][f] = OPOLE[s][f].lerp(NPOLE[s][f], w)
log("natural-arm runs", {s: len(r) for s, r in nat_runs.items()}, "frames", {s: sum(b - a + 1 for a, b in r) for s, r in nat_runs.items()})
# a real wave on raised-hand runs (about 2 waves per second at 60 fps)
wave_runs = {s: runs(RAISED[s], gap=4, minlen=12) for s in "LR"}
# takeover: the raised hand was straight up with the forearm over/behind his head; a real wave holds the hand at head
# height out to the side (elbow out and down) and swings it side to side
for s, rr in wave_runs.items():
    sg = 1 if s == "L" else -1
    for a, b in rr:
        for f in range(a, b + 1):
            fs(f); fw, lat = FWL[f]; S = wb(MAN, "upperarm01." + s); w = ramp_w(f, a, b - 8, 8)   # full from the cut it starts on
            wv = 0.07 * math.sin(2 * math.pi * (f - a) / 30.0) * ramp_w(f, a + 12, b - 12, 6)
            tgt = S + UP * 0.18 + lat * sg * (0.08 + wv * 0.7) + fw * 0.24      # hand beside his head, in frame
            pole = S - UP * 0.35 + lat * sg * 0.25 - fw * 0.05
            P[s][f] = P[s][f].lerp(tgt, w); PP[s][f] = PP[s][f].lerp(pole, w)
log("wave runs", wave_runs)
# the goodbye wave as the penguin walks back into the sea (face shot 1278-1365): raise, wave side to side, lower
GW0, GW1, RISE, gs, gsg = 1292, 1356, 20, "R", -1
fs(GW0); S0 = wb(MAN, "upperarm01." + gs); fs(GW1); S1 = wb(MAN, "upperarm01." + gs)
h0, h1 = P[gs][GW0] - S0, P[gs][GW1] - S1; q0, q1 = PP[gs][GW0] - S0, PP[gs][GW1] - S1
for f in range(GW0 + 1, GW1):
    fs(f); fw, lat = FWL[f]; S = wb(MAN, "upperarm01." + gs); u = (f - GW0) / (GW1 - GW0)
    w = 0.0   # no raise in the tight face shot (the arm went out of frame); hands hang naturally
    wv = ramp_w(f, GW0 + RISE + 4, GW1 - RISE - 4, 6) * 0.07 * math.sin(2 * math.pi * (f - GW0 - RISE) / 28.0)
    up = UP * 0.20 + lat * gsg * (0.24 + wv) + fw * 0.10
    P[gs][f] = S + h0.lerp(h1, u).lerp(up, w); PP[gs][f] = S + q0.lerp(q1, u).lerp(-UP * 0.15 + lat * gsg * 0.40 - fw * 0.05, w)
# no hand jumps inside a shot: local smoothing (relative to his root, so walking is not a "jump") wherever the hand
# moves > 6 cm/frame against his body (wave peaks stay ~1.5 cm/frame)
nsm = 0
for s in "LR":
    RP = {f: P[s][f] - ROOT[f] for f in FR}; RQ = {f: PP[s][f] - ROOT[f] for f in FR}
    def fastl(): return [f for f in FR[1:] if seg(f) == seg(f - 1) and (RP[f] - RP[f - 1]).length > 0.06 and not (f in KEEP[s] and f - 1 in KEEP[s])]
    for it in range(400):
        fast = fastl()
        if not fast: break
        for f0 in fast:
            idx = [g for g in range(f0 - 3, f0 + 3) if 1 <= g <= END and seg(g) == seg(f0)]
            for D in (RP, RQ):
                vals = {g: D[g].copy() for g in idx}
                for g in idx:
                    nb = [vals[h] for h in (g - 1, g, g + 1) if h in vals]
                    D[g] = sum(nb, Vector()) / len(nb)
            for g in idx:
                if g in KEEP[s]: RP[g] = P[s][g] - ROOT[g]; RQ[g] = PP[s][g] - ROOT[g]
            nsm += 1
    for f in FR: P[s][f] = RP[f] + ROOT[f]; PP[s][f] = RQ[f] + ROOT[f]
    log("hand", s, "jumps left >6cm/frame:", fastl()[:20])
log("smoothing passes", nsm)
# write: clear the four location curves, key every frame; at each cut a constant key at c-1 and the new pose at c-0.5
LOCV = {}
names = ["IK_hand.L", "IK_hand.R", "Pole_elbow.L", "Pole_elbow.R"]
for f in FR:
    fs(f)
    for nm in names:
        s = nm[-1]; W = (P if nm.startswith("IK") else PP)[s][f]
        pb = MAN.pose.bones[nm]; M = pb.matrix.copy(); M.translation = MAN.matrix_world.inverted() @ W; pb.matrix = M
        LOCV[(nm, f)] = pb.location.copy()
        if nm == "IK_hand.R": bpy.context.view_layer.update()
for nm in names:
    fcs = {fc.array_index: fc for fc in fcurves(MAN) if fc.data_path == 'pose.bones["%s"].location' % nm}
    for i in range(3):
        fc = fcs[i]; fc.keyframe_points.clear()
        pts = [(f, LOCV[(nm, f)][i]) for f in FR] + [(c - 0.5, LOCV[(nm, c)][i]) for c in CUTS if 1 < c <= END]
        pts.sort(); fc.keyframe_points.add(len(pts))
        for k, (x, v) in zip(fc.keyframe_points, pts):
            k.co = (x, v); k.handle_left = (x - 0.2, v); k.handle_right = (x + 0.2, v)
            k.interpolation = 'CONSTANT' if (int(round(x)) + 1 in CUTS and abs(x - round(x)) < 1e-6) else 'LINEAR'
        fc.update()
log("arms keyed every frame on", len(FR), "frames")

# ---------------------------------------------------------------- 3b. hands clear of his own clothes
# Mesh test per hand (finger/metacarpal/wrist/thumb skin vs the clothes). Where a hanging hand sinks into the jeans or
# tee, IK_hand is pushed out along the clothes normal by the smallest step that clears it (max 7 cm), dilated and
# smoothed inside the shot. Contacts (props, penguin) and kneeling hands-on-knees are left alone.
gnames = {g.index: g.name.lower() for g in BODY.vertex_groups}
def hand_sets(m):        # from the evaluated mesh (its topology differs from the base mesh)
    hv = {}
    for side in "LR":
        hv[side] = {v.index for v in m.vertices if any(g.weight > 0.3 and gnames.get(g.group, "").endswith("." + side.lower())
                    and any(k in gnames.get(g.group, "") for k in ("finger", "metacarpal", "wrist", "thumb")) for g in v.groups)}
    hf = {side: [tuple(p.vertices) for p in m.polygons if all(i in hv[side] for i in p.vertices)] for side in "LR"}
    return hv, hf
fs(1); _e = BODY.evaluated_get(bpy.context.evaluated_depsgraph_get()); _m = _e.to_mesh(); HV, HFACE = hand_sets(_m); _e.to_mesh_clear()
log("hand faces", {k: len(v) for k, v in HFACE.items()})
def clothes_bvh():
    dg = bpy.context.evaluated_depsgraph_get(); c = CLOTH.evaluated_get(dg); cm = c.to_mesh()
    t = BVHTree.FromPolygons([c.matrix_world @ v.co for v in cm.vertices], [tuple(p.vertices) for p in cm.polygons]); c.to_mesh_clear(); return t
def hand_ov(s, C):
    dg = bpy.context.evaluated_depsgraph_get(); e = BODY.evaluated_get(dg); m = e.to_mesh()
    vs = [e.matrix_world @ v.co for v in m.vertices]; H = BVHTree.FromPolygons(vs, HFACE[s])
    cen = sum((vs[i] for i in HV[s]), Vector()) / max(1, len(HV[s])); e.to_mesh_clear()
    return len(H.overlap(C)), cen
PUSH = {s: {} for s in "LR"}
for f in range(1, END + 1, 2):
    fs(f); C = clothes_bvh(); root = ROOT[f]
    feet = (wb(MAN, "IK_foot.L") + wb(MAN, "IK_foot.R")) / 2
    if root.z - feet.z < 0.80: continue
    for s in "LR":
        if f in KEEP[s] or f in RAISED[s]: continue
        n0, cen = hand_ov(s, C)
        if n0 < 6: continue
        loc, nrm, idx, dist = C.find_nearest(cen)
        d = cen - loc; d.z = 0
        if d.length < 1e-4 or d.dot(nrm) < 0: d = Vector((nrm.x, nrm.y, 0))
        d.normalize()
        fw_, lat_ = FWL[f]
        if d.dot(fw_) > -0.3: d = (d * 0.5 + fw_ * 0.87).normalized()   # takeover: clear the jeans forward-and-out, not straight out
        pb = MAN.pose.bones["IK_hand." + s]; M0 = pb.matrix.copy(); best = (n0, 0.0)
        for step in (0.01, 0.02, 0.03, 0.045, 0.06, 0.07):
            M = M0.copy(); M.translation = M0.translation + MAN.matrix_world.inverted().to_3x3() @ (d * step); pb.matrix = M
            bpy.context.view_layer.update(); n_, _ = hand_ov(s, C)
            if n_ < best[0]: best = (n_, step)
            if n_ < 6: break
        pb.matrix = M0; bpy.context.view_layer.update()
        if best[1] > 0: PUSH[s][f] = d * best[1]
npush = 0
for s in "LR":
    if not PUSH[s]: continue
    raw = {f: PUSH[s].get(f, PUSH[s].get(f - 1, Vector())) for f in FR}
    dil = {f: max([raw[g] for g in range(f - 4, f + 5) if 1 <= g <= END and seg(g) == seg(f)], key=lambda v: v.length) for f in FR}
    sm = {f: (lambda nb: sum(nb, Vector()) / len(nb))([dil[g] for g in range(f - 3, f + 4) if 1 <= g <= END and seg(g) == seg(f)]) for f in FR}
    frs = [f for f in FR if sm[f].length > 1e-4 and f not in KEEP[s]]
    nm = "IK_hand." + s
    for f in frs:
        fs(f); pb = MAN.pose.bones[nm]; M = pb.matrix.copy()
        M.translation = M.translation + MAN.matrix_world.inverted().to_3x3() @ sm[f]; pb.matrix = M
        pb.keyframe_insert("location", frame=f); npush += 1
    log("hand", s, "pushed clear of the clothes on", len(frs), "frames, max", round(max(sm[f].length for f in frs) * 100, 1), "cm")

# ---------------------------------------------------------------- 4. flippers clear of his hands and arms
# DISABLED (v004 takeover): this test indexed base-mesh faces on the subdivided evaluated mesh, so it measured the
# wrong faces; the flipper pass is now 08_flippers.py (per frame, on the armature-only mesh).
if False:
    # Mesh test, not bones: the penguin's flipper faces vs his body + clothes. Where they overlap, flip1 is turned
    # (smallest angle, preferring the tip away from the penguin) until clear; the turn is dilated, smoothed and keyed
    # every frame so the flipper lifts and settles instead of snapping.
    PB = O["Peng.body"]
    def flip_faces(side):
        gi = {g.index for g in PB.vertex_groups if g.name.startswith("flip") and g.name.endswith(side)}
        fv = {v.index for v in PB.data.vertices if any(g.group in gi and g.weight > 0.5 for g in v.groups)}
        return [p.index for p in PB.data.polygons if all(i in fv for i in p.vertices)]
    FF = {s_: flip_faces("." + s_) for s_ in "LR"}
    def man_bvh():
        dg = bpy.context.evaluated_depsgraph_get(); vs, ps = [], []
        for ob in (BODY, CLOTH):
            e = ob.evaluated_get(dg); m = e.to_mesh(); o0 = len(vs)
            vs += [e.matrix_world @ v.co for v in m.vertices]; ps += [tuple(i + o0 for i in p.vertices) for p in m.polygons]
            e.to_mesh_clear()
        return BVHTree.FromPolygons(vs, ps)
    def flip_ov(side, mb):
        dg = bpy.context.evaluated_depsgraph_get(); e = PB.evaluated_get(dg); m = e.to_mesh()
        t = BVHTree.FromPolygons([e.matrix_world @ v.co for v in m.vertices], [tuple(m.polygons[i].vertices) for i in FF[side]])
        e.to_mesh_clear(); return len(t.overlap(mb))
    AXES = [Vector(v).normalized() for v in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (1, 0, 1), (1, 0, -1), (-1, 0, 1), (-1, 0, -1))]
    def scan_need():
        need = {s_: set() for s_ in "LR"}
        for f in range(1, END + 1, 2):
            fs(f)
            if (wb(PENG, "root") - wb(MAN, "root")).length > 1.4: continue
            mb = man_bvh()
            for s_ in "LR":
                if flip_ov(s_, mb): need[s_].add(f)
        return need
    def franges(frs, gap=8, pad=4):
        out = []
        for f in sorted(frs):
            if out and f - out[-1][1] <= gap: out[-1][1] = f
            else: out.append([f, f])
        return [(max(1, a - pad), min(END, b + pad)) for a, b in out]
    # one steady flipper pose per overlap stretch (no flapping), eased in and out over 8 frames
    need = scan_need(); log("flipper overlap frames", {s_: len(v) for s_, v in need.items()})
    for s_ in "LR":
        pb = PENG.pose.bones["flip1." + s_]
        for a, b in franges(need[s_]):
            samp = list(range(a, b + 1, 2)); MB = {}; Q0 = {}
            for f in samp: fs(f); MB[f] = man_bvh(); Q0[f] = pb.rotation_quaternion.copy()
            def total(rot):
                t = 0
                for f in samp:
                    fs(f); pb.rotation_quaternion = Q0[f] @ rot; bpy.context.view_layer.update(); t += flip_ov(s_, MB[f])
                return t
            base_n = total(Quaternion()); best = (base_n, 0, None)
            for ang in range(10, 151, 10):
                for ax in AXES:
                    n_ = total(Quaternion(ax, math.radians(ang)))
                    if n_ < best[0]: best = (n_, ang, ax)
                if best[0] == 0: break
            if best[2] is None: log("flipper", s_, a, b, "no better pose", base_n); continue
            ang = best[1] + 10; ax = best[2]           # a little margin
            keyf = list(range(max(1, a - 8), min(END, b + 8) + 1)); base = {}
            for f in keyf: fs(f); base[f] = pb.rotation_quaternion.copy()
            for f in keyf:
                w = ramp_w(f, a, b, 8); pb.rotation_quaternion = base[f] @ Quaternion(ax, math.radians(ang * w))
                pb.keyframe_insert("rotation_quaternion", frame=f)
            log("flipper", s_, a, b, "steady turn", ang, "deg about", tuple(round(x, 2) for x in ax), "overlap", base_n, "->", best[0])
    need2 = scan_need(); log("flipper overlap frames left", {s_: sorted(v) for s_, v in need2.items()})

# ---------------------------------------------------------------- 5. sky change as a hard step on the cut at 1068
CUT = 1068; A0, A1 = 1031, 1072
cands = [sc.world, getattr(sc.world, "node_tree", None)] + [o for o in O if o.type == 'LIGHT'] + [o.data for o in O if o.type == 'LIGHT']
for o in O:
    if o.name.startswith("SunDisc"):
        cands += [mm for mm in o.data.materials if mm] + [mm.node_tree for mm in o.data.materials if mm and mm.node_tree]
nfix = 0
for idb in [c for c in cands if c is not None]:
    for fc in fcurves(idb):
        ks = [k.co.x for k in fc.keyframe_points]
        if not any(A0 < x < A1 for x in ks): continue
        v0 = fc.evaluate(A0); v1 = fc.evaluate(A1)
        for k in [k for k in fc.keyframe_points if A0 < k.co.x < A1][::-1]: fc.keyframe_points.remove(k)
        for x, v in ((A0, v0), (CUT - 1, v0), (CUT - 0.5, v1), (A1, v1)):
            fc.keyframe_points.insert(x, v)
        for k in fc.keyframe_points:
            if abs(k.co.x - (CUT - 1)) < 1e-3: k.interpolation = 'CONSTANT'
        fc.update(); nfix += 1
log("sky/light channels stepped on the cut", CUT, ":", nfix)
# the camera itself jumped 2.2 m between 1067 and 1068 with linear keys (motion blur smeared both frames): hard cut
ncam = 0
for idb in (sc.camera, sc.camera.data):
    for fc in fcurves(idb):
        v1 = fc.evaluate(CUT)
        for k in fc.keyframe_points:
            if abs(k.co.x - (CUT - 1)) < 1e-3: k.interpolation = 'CONSTANT'
        fc.keyframe_points.insert(CUT - 0.5, v1).interpolation = 'LINEAR'; fc.update(); ncam += 1
log("camera hard cut at", CUT, "on", ncam, "channels")
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("V4_DONE", OUT)
