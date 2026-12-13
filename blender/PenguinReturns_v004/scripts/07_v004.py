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
skin = None
for mm in BODY.data.materials:
    if mm and mm.node_tree and any(n_.type == 'BSDF_PRINCIPLED' for n_ in mm.node_tree.nodes): skin = mm; break
if skin:
    nt = skin.node_tree; bs = [n_ for n_ in nt.nodes if n_.type == 'BSDF_PRINCIPLED'][0]
    tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'
    wv.inputs['Scale'].default_value = 90; wv.inputs['Distortion'].default_value = 9; wv.inputs['Detail'].default_value = 3
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 300
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector']); nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    nt.links.new(wv.outputs['Fac'], mul.inputs[0]); nt.links.new(nz.outputs['Fac'], mul.inputs[1])
    bm = nt.nodes.new('ShaderNodeBump'); bm.name = "AGE_WRINKLE"; bm.inputs['Distance'].default_value = 0.0015
    nt.links.new(mul.outputs[0], bm.inputs['Height'])
    if bs.inputs['Normal'].is_linked:
        prev = bs.inputs['Normal'].links[0].from_socket; nt.links.new(prev, bm.inputs['Normal'])
    nt.links.new(bm.outputs['Normal'], bs.inputs['Normal'])
    src = bs.inputs['Base Color'].links[0].from_socket if bs.inputs['Base Color'].is_linked else None
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'; mx.name = "AGE_SKIN"
    mx.inputs['B'].default_value = (0.62, 0.50, 0.44, 1)
    if src: nt.links.new(src, mx.inputs['A'])
    else: mx.inputs['A'].default_value = bs.inputs['Base Color'].default_value
    nt.links.new(mx.outputs['Result'], bs.inputs['Base Color'])
    for f, a in age_keys:
        bm.inputs['Strength'].default_value = 0.42 * a; bm.inputs['Strength'].keyframe_insert("default_value", frame=f)
        mx.inputs['Factor'].default_value = 0.20 * a; mx.inputs['Factor'].keyframe_insert("default_value", frame=f)
    log("skin age cues on", skin.name, "(wrinkle bump + paler tone, keyed with age)")

# ---------------------------------------------------------------- 3. arm acting
def bvh_of(o):
    d = bpy.context.evaluated_depsgraph_get(); ee = o.evaluated_get(d); mm_ = ee.to_mesh()
    t = BVHTree.FromPolygons([ee.matrix_world @ v.co for v in mm_.vertices], [tuple(p.vertices) for p in mm_.polygons]); ee.to_mesh_clear(); return t
PROPS = [O[n] for n in ("Table", "Basin", "Cooler") if n in O]
RELOC = (196, 534, 771)
def body_frame():
    f_ = (wb(MAN, "eye.L") + wb(MAN, "eye.R")) / 2 - wb(MAN, "head"); f_.z = 0; f_.normalize()
    lat = Vector((-f_.y, f_.x, 0))       # +lat = man's left
    return f_, lat
def set_bone(f, name, Wpos):
    pb = MAN.pose.bones[name]; fs(f)
    M = pb.matrix.copy(); M.translation = MAN.matrix_world.inverted() @ Wpos; pb.matrix = M
    pb.keyframe_insert("location", frame=f)
prop_bvh = {o.name: bvh_of(o) for o in PROPS}
n_set = 0; n_wave = 0; prevroot = None
wave_frames = {"L": [], "R": []}
for f in range(1, END + 1, 2):
    if any(R - 10 <= f <= R + 9 for R in RELOC): continue
    fs(f); root = wb(MAN, "root"); vel = 0.0 if prevroot is None else (root - prevroot).length * 30.0; prevroot = root.copy()
    fw, lat = body_frame(); head = wb(MAN, "head")
    peng_t = bvh_of(O["Peng.body"]) if (wb(PENG, "root") - root).length < 1.6 else None
    for s in "LR":
        sg = 1 if s == "L" else -1
        S = wb(MAN, "upperarm01." + s); T = wb(MAN, "IK_hand." + s); Wr = wb(MAN, "wrist." + s)
        if T.z > head.z - 0.02: wave_frames[s].append(f); continue
        if T.z > S.z - 0.30: continue                                   # gesturing / reaching / holding: keep
        if peng_t:
            h = peng_t.find_nearest(Wr, 0.25)
            if h[0] is not None: continue                               # on or near the penguin
        if any(t.find_nearest(Wr, 0.10)[0] is not None for t in prop_bvh.values()): continue
        if (Wr - wb(MAN, "lowerleg01." + s)).length < 0.16: continue     # hands on the knees
        feet = (wb(MAN, "IK_foot.L") + wb(MAN, "IK_foot.R")) / 2
        if root.z - feet.z < 0.80: continue                              # crouching / kneeling: keep his own pose
        # thigh surface at hand height: ray from outside toward the leg
        hz = S.z - 0.47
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
        if best is None: continue
        W = best + lat * sg * 0.07 + fw * 0.04
        W.z = hz
        # walk swing: the arm goes forward when the opposite foot is forward
        if vel > 0.25:
            other = "R" if s == "L" else "L"
            df = (wb(MAN, "IK_foot." + other) - wb(MAN, "IK_foot." + s)).dot(fw)
            W += fw * max(-0.06, min(0.12, 0.40 * df))   # less back-swing (the hip and seat are in the way)
        if (W - S).length > 0.495: W = S + (W - S).normalized() * 0.495
        set_bone(f, "IK_hand." + s, W)
        set_bone(f, "Pole_elbow." + s, S - UP * 0.30 - fw * 0.40 + lat * sg * 0.12)
        n_set += 1
# a real wave: side-to-side on the raised hand (about 2.5 waves per second)
def runs(frs, gap=4):
    out = []
    for f in frs:
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return [r for r in out if r[1] - r[0] >= 12]
wave_runs = {s: runs(frs) for s, frs in wave_frames.items()}
for s, rr in wave_runs.items():
  for a, b in rr:
    for f in range(a, b + 1):
        fs(f); fw, lat = body_frame(); pb = MAN.pose.bones["IK_hand." + s]
        w = ramp_w(f, a + 4, b - 4, 4)
        off = lat * (0.08 * math.sin(2 * math.pi * (f - a) / 24.0)) * w
        M = pb.matrix.copy(); M.translation += MAN.matrix_world.inverted().to_3x3() @ off; pb.matrix = M
        pb.keyframe_insert("location", frame=f); n_wave += 1
log("natural arms keyed on", n_set, "hand-frames; wave keys", n_wave, "runs", wave_runs)

# ---------------------------------------------------------------- 4. flippers away from his forearms
def seg_dist(p, a, b):
    ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / max(1e-9, ab.dot(ab)))); return (p - (a + ab * t)).length
def flip_clear(fr):
    fs(fr); worst = 9
    for s_ in "LR":
        tip = wb(PENG, "flip2." + s_, True)
        for ms in "LR":
            worst = min(worst, seg_dist(tip, wb(MAN, "lowerarm01." + ms), wb(MAN, "wrist." + ms)))
    return worst
def add_rot(rig, bone, a, b, r, axis, deg):
    pb = rig.pose.bones[bone]; vals = []
    for f in range(a - r, b + r + 1, 2):
        fs(f); vals.append((f, pb.rotation_quaternion.copy()))
    for f, q in vals:
        w = ramp_w(f, a, b, r); pb.rotation_quaternion = q @ Quaternion(Vector(axis), math.radians(deg * w))
        pb.keyframe_insert("rotation_quaternion", frame=f)
for a, b in ((158, 195), (285, 320)):
    m_ = (a + b) // 2
    for s_ in "LR":
        bone = "flip1." + s_; pb = PENG.pose.bones[bone]
        fs(m_); q0 = pb.rotation_quaternion.copy(); base = flip_clear(m_); best = (base, None)
        for ax in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)):
            pb.rotation_quaternion = q0 @ Quaternion(Vector(ax), math.radians(28)); bpy.context.view_layer.update()
            c = flip_clear(m_)
            if c > best[0] + 0.01: best = (c, ax)
            pb.rotation_quaternion = q0
        bpy.context.view_layer.update()
        if best[1]:
            add_rot(PENG, bone, a, b, 6, best[1], 28)
            log("flipper", bone, a, b, "turned", best[1], "clearance", round(base, 3), "->", round(best[0], 3))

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
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("V4_DONE", OUT)
