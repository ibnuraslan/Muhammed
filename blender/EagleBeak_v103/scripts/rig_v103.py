# EagleBeak_v102: full eagle rig on the CC0 scan + a new modelled beak (upper/lower mandible, broken stump with a
# jagged fracture, prosthetic tip that shares the exact fracture line), eyeballs and blinking lids.
# Everything is in the eagle's object space (armature space == eagle space); exec() this file inside Blender.
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, Quaternion, Euler, noise

def _sm(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1,)

# ---------------------------------------------------------------- landmarks (eagle object space, measured on the scan)
UPV = Vector((0, 0, 1))
F_HEAD = Vector((-0.625, -0.781, 0.0)).normalized()          # head/beak forward (horizontal)
S_HEAD = F_HEAD.cross(UPV).normalized()
HIP = Vector((-0.172, 0.36, 0.33)); CHEST = Vector((-0.175, 0.205, 0.62))
F_BODY = Vector((0.0, -1.0, 0.0)); S_BODY = Vector((-1.0, 0.0, 0.0))
N1 = Vector((-0.176, 0.16, 0.70)); N2 = Vector((-0.182, 0.155, 0.765)); HB = Vector((-0.19, 0.15, 0.825))
EYE_R_SURF = Vector((-0.2314, 0.1261, 0.8857)); EYE_R_N = Vector((-1.03, 0.31, -0.10)).normalized()
EYE_L_SURF = Vector((-0.1665, 0.0926, 0.883)); EYE_L_N = Vector((0.53, -0.93, -0.10)).normalized()

def mirror(p, c0, n):
    return p - 2 * (p - c0).dot(n) * n

# ---------------------------------------------------------------- beak frame + profiles (beak-local: x fwd, y side, z up)
class BeakFrame:
    def __init__(self, me):
        M = me.attributes["M"].data
        stub = [v.co.copy() for v, c in zip(me.vertices, M) if c.color[1] > 0.5]
        self.stub_idx = [v.index for v, c in zip(me.vertices, M) if c.color[1] > 0.5]
        cen = sum(stub, Vector()) / len(stub)
        xs = [(p - cen).dot(F_HEAD) for p in stub]; zs = [p.z for p in stub]
        self.O = cen + F_HEAD * (min(xs) - 0.004)
        self.O.z = (min(zs) + max(zs)) / 2 + 0.001
        self.f = F_HEAD.copy(); self.s = S_HEAD.copy(); self.u = UPV.copy()
        self.stub = stub; self.cen = cen
        self.M = Matrix((self.f, self.s, self.u)).transposed()       # local -> eagle rotation
    def w(self, x, y, z):
        return self.O + self.M @ Vector((x, y, z))
    def wd(self, d):
        return self.M @ Vector(d)

L_UP = 0.047          # base -> hook tip (beak-local x)
X0 = -0.010           # upper starts inside the face
def top_u(x): t = max(0.0, x / L_UP); return 0.0245 - 0.0605 * t ** 1.9
def bot_u(x):
    t = max(0.0, x / L_UP)
    return -0.0205 - (0.0158 * ((t - 0.5) / 0.5) ** 1.6 if t > 0.5 else 0.0) + 0.0010 * math.sin(math.pi * min(t, 0.5) / 0.5)
def wid_u(x):
    t = min(1.0, max(0.0, x / L_UP)); return 0.0150 * (1 - t ** 1.5) ** 0.6 + 0.0007
X_BREAK = 0.56 * L_UP  # the bullet took everything in front of this (± jag)
L_LO = 0.036; XL0 = -0.005
def top_l(x): return bot_u(min(x, 0.5 * L_UP)) + 0.0040
def bot_l(x):
    t = max(0.0, (x - XL0) / (L_LO - XL0)); r = _sm(0.0, 0.18, t)
    return top_l(x) - (0.0112 * (1 - t ** 1.7) * (0.45 + 0.55 * r) + 0.0020)
def wid_l(x):
    t = max(0.0, (x - XL0) / (L_LO - XL0)); return max(0.0008, (wid_u(min(x, 0.6 * L_UP)) - 0.0021) * (1 - 0.75 * t ** 2.2))
NJ = 28                # outline points across the outer arch
def jag(j):
    """fracture line: x offset of the break per outline column (jagged, deterministic)"""
    r = random.Random(1000 + j)
    return 0.0040 * math.sin(j * 2.3 + 0.7) + 0.0034 * (r.random() - 0.5) + (0.0020 if j % 4 == 1 else -0.0008)
def cap_offset(k, n):
    """shared fracture surface: x offset of the mid ring point k (stump cap and prosthetic cap use the same numbers)"""
    r = random.Random(500 + k); return -0.0016 + 0.0016 * (r.random() - 0.5)

def upper_section(x):
    """closed outline: outer arch (NJ+1 pts, right tomium -> culmen -> left tomium) then skirt+palate"""
    t, b, w = top_u(x), bot_u(x), wid_u(x)
    h = max(t - b, 0.0006)
    pts = []
    for j in range(NJ + 1):
        ph = -math.pi / 2 + math.pi * j / NJ
        y = w * math.sin(ph); c = math.cos(ph)
        z = b + h * (c ** 0.62 if c > 0 else 0.0)
        pts.append((y, z))
    sk = min(0.0048, h * 0.45); th = min(0.0016, w * 0.35)
    inner = [(-(w - th), b), (-(w - th) * 0.92, b + sk * 0.8), (0.0, b + sk + 0.0012), ((w - th) * 0.92, b + sk * 0.8), ((w - th), b)]
    return pts, inner

def loft(name, stations, sec_fn, frame, x_clip=None, cap_start=True, cap_end=True, mat_ids=None, fracture=None):
    """stations: list of x; sec_fn(x)->(outer, inner) ; x_clip(j, x) per outer column -> clamp x (for the fracture)"""
    bm = bmesh.new(); rings = []
    for x in stations:
        outer, inner = sec_fn(x)
        ring = []
        for j, (y, z) in enumerate(outer + inner):
            xx = x
            if x_clip is not None:
                xx = x_clip(j, x)
                if xx != x:
                    o2, i2 = sec_fn(xx); y, z = (o2 + i2)[j]
            ring.append(bm.verts.new(frame.w(xx, y, z)))
        rings.append(ring)
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            try:
                f = bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])); f.smooth = True
                f.material_index = 0 if k < NJ else 1
            except ValueError: pass
    caps = []
    ax = frame.wd((1, 0, 0))
    for ring, do, rev in ((rings[0], cap_start, True), (rings[-1], cap_end, False)):
        if not do: continue
        cc = sum((v.co for v in ring), Vector()) / n
        frac_cap = fracture is not None and ((fracture == "end" and not rev) or (fracture == "start" and rev))
        if frac_cap:
            mid = [bm.verts.new(cc.lerp(ring[k].co, 0.55) + ax * cap_offset(k, n)) for k in range(n)]
            c = bm.verts.new(cc + ax * -0.0024)
            for k in range(n):
                quads = [(ring[k], ring[(k + 1) % n], mid[(k + 1) % n], mid[k]), (mid[k], mid[(k + 1) % n], c)]
                for vs in quads:
                    if rev: vs = tuple(reversed(vs))
                    try:
                        f = bm.faces.new(vs); f.material_index = 2; f.smooth = False
                    except ValueError: pass
            caps.append(c); continue
        c = bm.verts.new(cc)
        caps.append(c)
        for k in range(n):
            vs = (ring[k], ring[(k + 1) % n], c) if not rev else (ring[(k + 1) % n], ring[k], c)
            try:
                f = bm.faces.new(vs); f.material_index = 2; f.smooth = False
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o, caps

def lower_section(x):
    t, b, w = top_l(x), bot_l(x), wid_l(x)
    pts = []
    for j in range(NJ + 1):
        ph = math.pi / 2 - math.pi * j / NJ       # left top -> bottom keel -> right top
        y = w * math.sin(ph); c = math.cos(ph)
        z = t - (t - b) * (c ** 0.7 if c > 0 else 0.0)
        pts.append((y, z))
    inner = [(-w * 0.6, t + 0.0003), (0.0, t - 0.0012), (w * 0.6, t + 0.0003)]       # floor of the mouth, slight trough
    return pts, inner

def beak_materials():
    def pm(name, col, rough, spec=0.5, coat=0.0):
        m = bpy.data.materials.get(name)
        if m: return m
        m = bpy.data.materials.new(name); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = col; b.inputs["Roughness"].default_value = rough
        b.inputs["Specular IOR Level"].default_value = spec
        b.inputs["Coat Weight"].default_value = coat
        return m
    ker = pm("v102_keratin", lin("F2B320"), 0.30, 0.6, 0.45)
    _kb = ker.node_tree.nodes["Principled BSDF"]
    _kb.inputs["Subsurface Weight"].default_value = 0.12; _kb.inputs["Subsurface Radius"].default_value = (1.0, 0.6, 0.2)
    _kb.inputs["Subsurface Scale"].default_value = 0.003; _kb.inputs["Coat Roughness"].default_value = 0.12
    # subtle darker tip / base gradient + fine keratin streaks (low bump: STYLE_ANIMATED)
    nt = ker.node_tree; N = nt.nodes; L = nt.links; b = N["Principled BSDF"]
    if "kn" not in N:
        no = N.new("ShaderNodeTexNoise"); no.name = "kn"; no.inputs["Scale"].default_value = 180; no.inputs["Detail"].default_value = 3
        tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (6, 1, 1)
        L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], no.inputs["Vector"])
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.12; bp.inputs["Distance"].default_value = 0.0004
        L.new(no.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    mouth = pm("v102_mouth", lin("9E4A55"), 0.55, 0.4, 0.2)
    frac = pm("v102_fracture", lin("E9D3A0"), 0.75, 0.3)
    nt = frac.node_tree; N = nt.nodes; L = nt.links; b = N["Principled BSDF"]
    if "fn" not in N:
        no = N.new("ShaderNodeTexNoise"); no.name = "fn"; no.inputs["Scale"].default_value = 900; no.inputs["Detail"].default_value = 6
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.6; bp.inputs["Distance"].default_value = 0.0006
        L.new(no.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
        cr = N.new("ShaderNodeValToRGB"); L.new(no.outputs["Fac"], cr.inputs[0])
        cr.color_ramp.elements[0].color = lin("D9BC82"); cr.color_ramp.elements[1].color = lin("F4E6C4")
        L.new(cr.outputs[0], b.inputs["Base Color"])
    pla = pm("v102_printed", lin("F1DFA8"), 0.42, 0.5, 0.1)
    nt = pla.node_tree; N = nt.nodes; L = nt.links; b = N["Principled BSDF"]
    if "ll" not in N:      # 0.2 mm print layer lines along the beak's vertical axis (object space z)
        tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0])
        mz = N.new("ShaderNodeMath"); mz.name = "ll"; mz.operation = 'MULTIPLY'; mz.inputs[1].default_value = 2 * math.pi / 0.0004
        L.new(sp.outputs[2], mz.inputs[0])
        sn = N.new("ShaderNodeMath"); sn.operation = 'SINE'; L.new(mz.outputs[0], sn.inputs[0])
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.18; bp.inputs["Distance"].default_value = 0.00006
        L.new(sn.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    return dict(ker=ker, mouth=mouth, frac=frac, pla=pla)

def build_beak(BF):
    MT = beak_materials()
    xs = [X0 + (L_UP - X0) * (i / 60) ** 0.8 for i in range(61)]
    full, _ = loft("Beak_upper_full", xs, upper_section, BF, cap_start=True, cap_end=False)
    # broken stump: columns of the outer arch stop at X_BREAK + jag(j); the skirt/palate columns follow the nearest arch column
    def clip_stump(j, x):
        jj = min(j, NJ) if j <= NJ else (0 if j - NJ - 1 < 3 else NJ)
        return min(x, X_BREAK + jag(jj))
    def clip_tip(j, x):
        jj = min(j, NJ) if j <= NJ else (0 if j - NJ - 1 < 3 else NJ)
        return max(x, X_BREAK + jag(jj))
    xb_max = X_BREAK + 0.007
    xs_s = [x for x in xs if x < xb_max] + [xb_max]
    stump, _ = loft("Beak_stump", xs_s, upper_section, BF, x_clip=clip_stump, cap_start=True, cap_end=True, fracture="end")
    xb_min = X_BREAK - 0.007
    xs_t = [xb_min] + [x for x in xs if x > xb_min]
    tip, _ = loft("Beak_tip_piece", xs_t, upper_section, BF, x_clip=clip_tip, cap_start=True, cap_end=False, fracture="start")
    # fracture surfaces: recess the cap centres a little (broken keratin is concave/rough)
    ax = BF.wd((1, 0, 0))
    for o, sgn in ((stump, -1), (tip, 1)):
        bm = bmesh.new(); bm.from_mesh(o.data)
        pass
        bm.free()
    xl = [XL0 + (L_LO - XL0) * (i / 40) for i in range(41)]
    lower, _ = loft("Beak_lower", xl, lower_section, BF, cap_start=True, cap_end=False)
    for o, mats in ((full, ("ker", "mouth", "ker")), (stump, ("ker", "mouth", "frac")), (tip, ("ker", "mouth", "frac")), (lower, ("ker", "mouth", "ker"))):
        for k in mats: o.data.materials.append(MT[k])
    return dict(full=full, stump=stump, tip=tip, lower=lower, mats=MT)

# ---------------------------------------------------------------- eyes + lids
def build_eyes(BF):
    c0 = BF.O; n = BF.s
    out = {}
    iris = bpy.data.materials.new("v102_eye"); iris.use_nodes = True
    N = iris.node_tree.nodes; L = iris.node_tree.links; b = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); gr = N.new("ShaderNodeTexGradient"); gr.gradient_type = 'SPHERICAL'
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / 0.0125,) * 3
    L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], gr.inputs[0])
    sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0])
    # object +Y = gaze axis; radial distance from the axis decides pupil / iris / sclera
    vv = N.new("ShaderNodeCombineXYZ"); L.new(sp.outputs[0], vv.inputs[0]); L.new(sp.outputs[2], vv.inputs[2])
    ln = N.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'; L.new(vv.outputs[0], ln.inputs[0])
    cr = N.new("ShaderNodeValToRGB"); mr = N.new("ShaderNodeMapRange"); mr.inputs[2].default_value = 0.0125
    L.new(ln.outputs["Value"], mr.inputs[0]); L.new(mr.outputs[0], cr.inputs[0])
    e = cr.color_ramp.elements; e[0].position = 0.0; e[0].color = (0.004, 0.003, 0.003, 1)
    e[1].position = 1.0; e[1].color = lin("2A1A0C")
    e.new(0.30).color = (0.004, 0.003, 0.003, 1)
    e.new(0.34).color = lin("E7B92E"); e.new(0.62).color = lin("F2D36A"); e.new(0.86).color = lin("D9A83A")
    e.new(0.93).color = lin("6B4A1A")
    L.new(cr.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.08
    b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = 0.02
    lidm = bpy.data.materials.new("v102_lid"); lidm.use_nodes = True
    lb = lidm.node_tree.nodes["Principled BSDF"]; lb.inputs["Base Color"].default_value = lin("C9CDD2"); lb.inputs["Roughness"].default_value = 0.75
    if EYE_SKIN_COL: lb.inputs["Base Color"].default_value = EYE_SKIN_COL[0]      # lids = the head white around the eye (no grey ring)
    for side, surf, nrm in (("R", EYE_R_SURF, EYE_R_N), ("L", EYE_L_SURF, EYE_L_N)):
        R = 0.0165
        ctr = surf - nrm * float(os.environ.get("EYE_INSET", "0.0105"))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=R)
        eye = bpy.context.active_object; eye.name = "Eye_" + side
        for p in eye.data.polygons: p.use_smooth = True
        eye.data.materials.append(iris)
        # gaze axis +Y -> nrm, object up ~ world up
        q = nrm.to_track_quat('Y', 'Z')
        eye.matrix_world = Matrix.Translation(ctr) @ q.to_matrix().to_4x4()
        # upper lid: spherical shell cap (0..80 deg from its axis), slightly bigger than the eyeball
        bm = bmesh.new(); rl = R * 1.10; rows = 10; cols = 32; vs = []
        for i in range(rows + 1):
            th = math.radians(84) * i / rows; row = []
            for k in range(cols):
                ph = 2 * math.pi * k / cols
                row.append(bm.verts.new((rl * math.sin(th) * math.cos(ph), rl * math.cos(th), rl * math.sin(th) * math.sin(ph))))
            vs.append(row)
        for a, b2 in zip(vs, vs[1:]):
            for k in range(cols):
                try: bm.faces.new((a[k], a[(k + 1) % cols], b2[(k + 1) % cols], b2[k]))
                except ValueError: pass
        me = bpy.data.meshes.new("Lid_" + side); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        lid = bpy.data.objects.new("Lid_" + side, me); bpy.context.scene.collection.objects.link(lid)
        lid.data.materials.append(lidm)
        sol = lid.modifiers.new("th", 'SOLIDIFY'); sol.thickness = 0.0008
        lid.parent = eye; lid.matrix_parent_inverse = Matrix.Identity(4)
        lid.rotation_mode = 'XYZ'
        out[side] = dict(eye=eye, lid=lid, nrm=nrm, ctr=ctr)
    return out
LID_OPEN = math.radians(-168)     # cap axis rotated up over the top, into the brow
LID_SHUT = math.radians(0)

# ---------------------------------------------------------------- armature
def build_rig(E, BF):
    sc = bpy.context.scene
    arm = bpy.data.armatures.new("Eagle_rig_v102"); rig = bpy.data.objects.new("Eagle_rig", arm)
    sc.collection.objects.link(rig); rig.matrix_world = E.matrix_world.copy()
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.edit_bones
    def nb(n, h, t, p=None, deform=True, roll_up=True):
        b = eb.new(n); b.head = h; b.tail = t; b.parent = p; b.use_deform = deform
        if p is not None and (p.tail - Vector(h)).length < 1e-5: b.use_connect = True
        b.align_roll(UPV if abs((Vector(t) - Vector(h)).normalized().dot(UPV)) < 0.95 else F_HEAD)
        return b
    root = nb("root", Vector((HIP.x, HIP.y, 0.0)), Vector((HIP.x, HIP.y, 0.12)))
    body = nb("body", HIP, CHEST, root)
    n1 = nb("neck1", CHEST, N1, body); n2 = nb("neck2", N1, N2, n1); n3 = nb("neck3", N2, HB, n2)
    head = nb("head", HB, BF.O, n3)
    hinge = BF.w(-0.012, 0.0, bot_u(0.0) + 0.0035)
    jaw = nb("jaw", hinge, BF.w(L_LO, 0.0, top_l(L_LO) - 0.004), head)
    jaw.use_connect = False
    br = nb("breath", HIP + (CHEST - HIP) * 0.35 + F_BODY * 0.10, HIP + (CHEST - HIP) * 0.75 + F_BODY * 0.13, body)
    sh = CHEST - (CHEST - HIP) * 0.12
    for sd, sg in (("L", 1), ("R", -1)):
        s0 = sh + S_BODY * sg * 0.15 - F_BODY * 0.02
        nb("wing." + sd, s0, s0 - F_BODY * 0.25 - UPV * 0.25 + S_BODY * sg * 0.01, body)
    nb("tail", HIP - F_BODY * 0.10, HIP - F_BODY * 0.45 - UPV * 0.25, body)
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
    return rig

def weight_eagle(E, rig, BF):
    me = E.data
    # shrink the scan's yellow stub well inside the new beak
    cs = BF.cen
    for i in BF.stub_idx:
        v = me.vertices[i]; v.co = BF.O + (v.co - cs) * 0.12 - BF.f * 0.012
    names = ["root", "body", "neck1", "neck2", "neck3", "head", "jaw", "breath", "wing.L", "wing.R", "tail"]
    for nm in names + ["ruffle"]:
        if nm not in E.vertex_groups: E.vertex_groups.new(name=nm)
    G = {g.name: g for g in E.vertex_groups}
    knots = [HIP, CHEST, N1, N2, HB, BF.O]
    segs = ["body", "neck1", "neck2", "neck3", "head"]
    lens = [(b - a).length for a, b in zip(knots, knots[1:])]
    cum = [0.0]
    for l in lens: cum.append(cum[-1] + l)
    BL = 0.028
    def chain_w(p):
        best = None
        for i, (a, b) in enumerate(zip(knots, knots[1:])):
            ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
            d = (a + ab * t - p).length
            if best is None or d < best[0]: best = (d, cum[i] + t * lens[i])
        u = best[1]
        w = {}
        for i, nm in enumerate(segs):
            lo, hi = cum[i], cum[i + 1]
            a = _sm(lo - BL, lo + BL, u) if i > 0 else 1.0
            b = 1 - _sm(hi - BL, hi + BL, u) if i < len(segs) - 1 else 1.0
            if a * b > 0: w[nm] = a * b
        return w, u
    wings_on = []
    for v in me.vertices:
        p = v.co
        w, u = chain_w(p)
        # head: everything in front of the head base (incl. face, crown, chin) is rigid head
        if (p - HB).dot((BF.O - HB).normalized()) > 0.02 and p.z > 0.80:
            w = {"head": 1.0}
        lat = (p - HIP).dot(S_BODY); back = (p - HIP).dot(-F_BODY)
        # legs + perch + feet stay planted
        wr = (1 - _sm(0.20, 0.28, p.z)) * (1 - _sm(0.20, 0.30, back))
        # folded wings: lateral, below the shoulders
        wl = _sm(0.10, 0.15, abs(lat)) * (1 - _sm(0.62, 0.70, p.z)) * _sm(0.18, 0.26, p.z)
        wt = _sm(0.10, 0.22, back) * (1 - _sm(0.30, 0.40, p.z))
        tot = {k: x * (1 - wr) * (1 - wl) * (1 - wt) for k, x in w.items()}
        if wr > 0: tot["root"] = tot.get("root", 0) + wr
        if wl > 0:
            k = "wing.L" if lat > 0 else "wing.R"; tot[k] = tot.get(k, 0) + wl * (1 - wr) * (1 - wt)
        if wt > 0: tot["tail"] = tot.get("tail", 0) + wt * (1 - wr)
        # chin under the beak follows the jaw
        q = BF.M.transposed() @ (p - BF.O)
        if q.z < -0.015 and -0.03 < q.x < 0.05 and abs(q.y) < 0.03:
            wj = _sm(-0.024, -0.034, q.z) * (1 - _sm(0.018, 0.030, abs(q.y))) * (1 - _sm(-0.006, -0.026, q.x)) * 0.85
            if wj > 0:
                for k in list(tot): tot[k] *= (1 - wj)
                tot["jaw"] = wj
        # breathing on the breast
        fr = (p - HIP).dot(F_BODY)
        wb = _sm(0.10, 0.20, fr) * _sm(0.36, 0.42, p.z) * (1 - _sm(0.62, 0.68, p.z)) * 0.6
        if wb > 0 and "body" in tot:
            m = tot["body"] * wb; tot["body"] -= m; tot["breath"] = m
        s = sum(tot.values())
        for k, x in tot.items():
            if x > 1e-4: G[k].add([v.index], x / s, 'REPLACE')
        rf = (tot.get("head", 0) + tot.get("neck3", 0) + tot.get("neck2", 0) + tot.get("neck1", 0) * 0.8 + tot.get("breath", 0)) / s
        if p.z > 0.5 and rf > 0.02:
            G["ruffle"].add([v.index], min(1.0, rf) * (1 - _sm(-0.022, -0.030, q.z) if abs(q.y) < 0.03 and q.x > -0.03 else 1.0), 'REPLACE')
    for m in list(E.modifiers):
        if m.type == 'ARMATURE': E.modifiers.remove(m)
    mw = E.matrix_world.copy(); E.parent = rig; E.matrix_parent_inverse = rig.matrix_world.inverted(); E.matrix_world = mw
    am = E.modifiers.new("Armature", 'ARMATURE'); am.object = rig
    # feather ruffle: displacement along the normal, noise, strength keyed per beat (head + neck + breast)
    tex = bpy.data.textures.new("Ruffle_noise", 'CLOUDS'); tex.noise_scale = 0.012; tex.noise_depth = 2
    d = E.modifiers.new("Ruffle", 'DISPLACE'); d.texture = tex; d.vertex_group = "ruffle"; d.mid_level = 0.35; d.strength = 0.0
    d.texture_coords = 'OBJECT'
    em = bpy.data.objects.new("Ruffle_coords", None); bpy.context.scene.collection.objects.link(em)
    em.parent = rig; d.texture_coords_object = em
    return d, em

def skin_to(obj, rig, bone):
    """rigid-skin an accessory to one bone through an Armature modifier (same deformation as weight-1 eagle verts)"""
    mw = obj.matrix_world.copy()
    obj.parent = rig; obj.matrix_parent_inverse = rig.matrix_world.inverted(); obj.matrix_world = mw
    vg = obj.vertex_groups.get(bone) or obj.vertex_groups.new(name=bone)
    vg.add(list(range(len(obj.data.vertices))), 1.0, 'REPLACE')
    for m in list(obj.modifiers):
        if m.type == 'ARMATURE': obj.modifiers.remove(m)
    am = obj.modifiers.new("Armature", 'ARMATURE'); am.object = rig
    # keep it first in the stack
    while obj.modifiers.find("Armature") > 0:
        obj.modifiers.move(obj.modifiers.find("Armature"), 0)
    return obj
