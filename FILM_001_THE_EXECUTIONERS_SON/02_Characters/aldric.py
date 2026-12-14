"""ALDRIC - protagonist, the royal executioner (original character, Film 001 bible, section 1).
46, ~190 cm, huge and tired: very broad shoulders/chest, thick neck and forearms, big hands.
Long rectangular face, heavy brow, deep-set tired eyes, broken nose, scar through the LEFT eyebrow.
Long dark greying hair in a rough topknot with loose strands; full thick dark beard, grey at chin/jaw.
Costume (inside -> out): charcoal wool tunic -> leather jerkin + apron with buckled chest strap ->
forearm bracers/wraps -> wide belt -> dark trousers, worn boots -> deep wine-red hooded mantle (hood down).

Style: stylised and painted, not realistic. The MPFB human is the skeleton and base proportions; hair,
beard and clothes are sculpted graphic masses measured on the shaped body (lib/costume_aldric.py)
and weighted to the rig so they deform with it."""
import os, sys, math, random
import bpy
from mathutils import Vector, Matrix, noise
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
from mpfb_tools import build_human, equip
from stylize import restyle_materials
from look import toon, flat
import costume_aldric as C
from costume_aldric import set_attr, two_tone, lin, Shaped, shell, drape, lock_mesh, blob, box, bind_bone, bind_nearest, paint_skin, poly_dist

MACRO = {
    "gender": 1.0, "age": 0.68, "muscle": 0.85, "weight": 0.72, "height": 0.62, "proportions": 1.0,
    "race": {"caucasian": 0.6, "asian": 0.15, "african": 0.25},
}
BODY = {   # huge frame: wide shoulders and chest, thick neck and forearms, big hands, narrower legs
    "torso/torso-scale-horiz-incr": 0.55,
    "torso/torso-vshape-incr": 0.8,
    "torso/measure-shoulder-dist-incr": 0.7,
    "torso/torso-scale-depth-incr": 0.35,
    "torso/torso-muscle-pectoral-incr": 0.5,
    "stomach/stomach-pregnant-incr": 0.25,
    "neck/neck-scale-horiz-incr": 0.9,
    "neck/measure-neck-circ-incr": 0.7,
    "arms/l-lowerarm-muscle-incr": 0.9, "arms/r-lowerarm-muscle-incr": 0.9,
    "arms/l-lowerarm-scale-horiz-incr": 0.5, "arms/r-lowerarm-scale-horiz-incr": 0.5,
    "arms/l-upperarm-muscle-incr": 0.6, "arms/r-upperarm-muscle-incr": 0.6,
    "hands/l-hand-scale-incr": 0.6, "hands/r-hand-scale-incr": 0.6,
    "hip/hip-scale-horiz-decr": 0.15,
}
FACE = {   # exaggerated for a graphic, angular, long face
    "head/head-rectangular": 0.8,
    "head/head-scale-vert-incr": 0.25,
    "chin/chin-width-incr": 0.8,
    "chin/chin-prominent-incr": 0.5,
    "chin/chin-height-incr": 0.3,
    "cheek/l-cheek-bones-incr": 0.9, "cheek/r-cheek-bones-incr": 0.9,
    "cheek/l-cheek-volume-decr": 0.6, "cheek/r-cheek-volume-decr": 0.6,
    "eyebrows/eyebrows-trans-down": 0.6,
    "eyebrows/eyebrows-trans-forward": 0.7,
    "eyebrows/eyebrows-angle-down": 0.4,
    "forehead/forehead-scale-vert-incr": 0.4,
    "nose/nose-width2-incr": 0.5,
    "nose/nose-hump-incr": 0.6,
    "mouth/mouth-angles-down": 0.5,
    "mouth/mouth-scale-horiz-incr": 0.2,
    "eyes/l-eye-height2-decr": 0.1, "eyes/r-eye-height2-decr": 0.1,
}
FACE.update(BODY)

# palette (spec: cloak #632E35, leather #4A3326, tunic #23262B, skin warm tan)
PAL = {
    "skin": (0.33, 0.19, 0.12), "skin_shadow": (0.13, 0.05, 0.05), "rim": (1.0, 0.62, 0.38),
    "brow": (0.025, 0.02, 0.02),
    "hair": lin("#1E1A1A"), "hair_sh": lin("#0B0A0C"), "hair_hi": lin("#38322F"),
    "grey": lin("#7D7873"), "grey_sh": lin("#3A3A40"), "grey_hi": lin("#B0AAA3"),
    "cloak": lin("#632E35"), "cloak_sh": lin("#2A1820"), "cloak_hi": lin("#8A4448"),
    "leather": lin("#4A3326"), "leather_sh": lin("#1E1512"), "leather_hi": lin("#6E4E38"),
    "leather_dk": lin("#33241C"),
    "tunic": lin("#23262B"), "tunic_sh": lin("#101218"), "tunic_hi": lin("#3A3E46"),
    "trousers": lin("#2B2724"), "wrap": lin("#5A5048"), "metal": lin("#8A7A5A"),
    "scar": lin("#C49A86"),
}


def mats():
    P = PAL
    M = {}
    M["hair"] = toon("Aldric_hair", P["hair"], P["hair_sh"], hi=P["hair_hi"], rim_amt=0.25, paint=0.1)
    two_tone(M["hair"], P["grey_sh"], P["grey"], P["grey_hi"])
    M["grey"] = toon("Aldric_grey", P["grey"], P["grey_sh"], hi=P["grey_hi"], rim_amt=0.25, paint=0.1)
    M["cloak"] = toon("Aldric_cloak", P["cloak"], P["cloak_sh"], hi=P["cloak_hi"], rim_amt=0.3, paint=0.14)
    M["leather"] = toon("Aldric_leather", P["leather"], P["leather_sh"], hi=P["leather_hi"], rim_amt=0.3, paint=0.14)
    M["leather_dk"] = toon("Aldric_leather_dk", P["leather_dk"], P["leather_sh"], rim_amt=0.25, paint=0.12)
    M["tunic"] = toon("Aldric_tunic", P["tunic"], P["tunic_sh"], hi=P["tunic_hi"], rim_amt=0.25, paint=0.12)
    M["trousers"] = toon("Aldric_trousers", P["trousers"], P["tunic_sh"], rim_amt=0.2, paint=0.12)
    M["wrap"] = toon("Aldric_wrap", P["wrap"], P["tunic_sh"], rim_amt=0.2, paint=0.12)
    M["metal"] = toon("Aldric_metal", P["metal"], (0.08, 0.06, 0.04), hi=(0.9, 0.8, 0.6), rim_amt=0.4, paint=0.05)
    M["scar"] = toon("Aldric_scar", P["scar"], (0.3, 0.15, 0.12), rim_amt=0.0, paint=0.0)
    return M


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def _eval_bbox(o):
    dg = bpy.context.evaluated_depsgraph_get()
    oe = o.evaluated_get(dg)
    pts = [oe.matrix_world @ v.co for v in oe.data.vertices]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi, pts


class Landmarks:
    """Face and body landmarks measured on the shaped body, rig and fitted assets."""

    def __init__(self, S, rig, parts):
        mw = rig.matrix_world
        B = lambda n: mw @ rig.data.bones[n].head_local
        Bt = lambda n: mw @ rig.data.bones[n].tail_local
        self.B, self.Bt = B, Bt
        self.eyeL, self.eyeR = B("eye.L"), B("eye.R")
        bones = set(b.name for b in rig.data.bones)
        body_pref = ("neck", "spine", "clavicle", "shoulder", "upperarm", "root", "breast")
        self.facebones = set(b.name for b in rig.data.bones if b.name == "head" or any(pb.name == "head" for pb in b.parent_recursive))
        self.headw = lambda i: sum(w for k, w in S.g[i].items() if k in self.facebones)
        self.eye_z = (self.eyeL.z + self.eyeR.z) / 2
        self.head_lo, self.head_hi = S.bbox(("head",))
        lo, hi = self.head_lo, self.head_hi
        self.top = hi.z
        self.front, self.back = lo.y, hi.y
        self.hc = Vector((0, (lo.y + hi.y) / 2, (lo.z + hi.z) / 2))
        self.lips_lo, self.lips_hi = S.bbox(("lips",), 0.3)
        self.mouth_z = (self.lips_lo.z + self.lips_hi.z) / 2
        self.corner_x = self.lips_hi.x
        self.ears_lo, self.ears_hi = S.bbox(("ears",), 0.3)
        blo, bhi, bpts = _eval_bbox(parts["eyebrows"])
        self.brow_lo, self.brow_hi, self.brow_pts = blo, bhi, bpts
        self.brow_z = (blo.z + bhi.z) / 2
        head_ids = [i for i in range(len(S.co)) if not S.helper[i] and S.g[i].get("head", 0) + S.g[i].get("jaw", 0) > 0.5]
        self.head_ids = head_ids
        mid = [i for i in head_ids if abs(S.co[i].x) < 0.008]
        nose = min((i for i in mid if self.mouth_z < S.co[i].z < self.eye_z), key=lambda i: S.co[i].y)
        self.nose_tip = S.co[nose].copy()
        chin = min((i for i in mid if S.co[i].y < self.hc.y - 0.06), key=lambda i: S.co[i].z)
        self.chin = S.co[chin].copy()
        cf = min((i for i in mid if S.co[i].z < self.mouth_z - 0.015), key=lambda i: S.co[i].y)
        self.chin_front = S.co[cf].copy()
        self.neck = B("neck01")
        self.shL, self.shR = B("shoulder01.L"), B("shoulder01.R")
        self.clavL = B("clavicle.L")
        self.elbowL, self.elbowR = B("lowerarm01.L"), B("lowerarm01.R")
        self.wristL, self.wristR = B("wrist.L"), B("wrist.R")
        self.armL0, self.armR0 = B("upperarm01.L"), B("upperarm01.R")
        self.root = B("root")
        self.knee_z = B("lowerleg01.L").z
        self.ankle_z = B("foot.L").z
        self.hip_z = B("upperleg01.L").z
        self.belt_z = self.root.z + 0.035
        tlo, thi = S.bbox(("spine01", "spine02", "spine03"))
        self.torso_lo, self.torso_hi = tlo, thi

    def report(self):
        for k in ("eyeL", "eye_z", "top", "front", "back", "mouth_z", "corner_x", "brow_z", "nose_tip", "chin",
                  "chin_front", "neck", "shL", "elbowL", "wristL", "root", "knee_z", "ankle_z", "belt_z"):
            v = getattr(self, k)
            print("LM", k, [round(x, 3) for x in v] if hasattr(v, "__len__") else round(v, 3))
        print("LM ears", [round(x, 3) for x in self.ears_lo], [round(x, 3) for x in self.ears_hi])
        print("LM torso", [round(x, 3) for x in self.torso_lo], [round(x, 3) for x in self.torso_hi])


def arm_t(L, p, side):
    sh = L.armL0 if side > 0 else L.armR0
    wr = L.wristL if side > 0 else L.wristR
    d = wr - sh
    return (p - sh).dot(d) / d.length_squared


# ------------------------------------------------------------------ head: hair, beard, brows, scar, paint
def beard_block(name, L, mats):
    """Squared hanging beard under the chin: a tapered rounded block with combed grooves."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
    z0, z1 = L.lips_lo.z - 0.006, L.chin.z - 0.042       # from under the lower lip to a squared tip
    yb = L.chin_front.y
    for v in bm.verts:
        x, y, z = v.co
        t = (1 - z) / 2                                   # 0 top .. 1 bottom
        hw = (L.corner_x + 0.016) * (1 - 0.35 * t ** 1.5)
        zz = z0 + (z1 - z0) * t
        if t > 0.95:
            zz -= 0.009 * abs(math.sin(x * 4.5)) + 0.004 * (1 - abs(x))
        yf = yb - 0.02 - 0.01 * t                         # front juts forward toward the bottom
        yy = yf + (y + 1) / 2 * 0.04
        groove = 0.003 * abs(math.sin(x * 7)) if y < 0 else 0
        v.co = Vector((x * hw, yy - groove, zz))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return C.finish(o, mats, 0, 2)


def build_head(body, rig, S, L, M, skin_mat, parts):
    objs = []
    hc = L.hc
    sx = L.head_hi.x
    depth = L.back - L.front
    bun = Vector((0.0, hc.y + depth * 0.22, L.top + 0.012))
    axis = (bun - hc).normalized()
    e1 = Vector((1, 0, 0))
    e2 = axis.cross(e1).normalized()

    def phi(p):
        q = p - hc
        q = q - axis * q.dot(axis)
        return math.atan2(q.dot(e1), q.dot(e2))

    def fb(p):
        return (p.y - L.front) / depth

    front_hl = L.brow_z + 0.068
    nape_z = L.mouth_z + 0.005
    ear_top = L.ears_hi.z

    def hairline(p):
        side = min(1.0, abs(p.x) / sx)
        f = front_hl - 0.028 * side ** 2              # lower at the temples
        f = max(f, ear_top - 0.01) if 0.38 < fb(p) < 0.62 and side > 0.6 else f
        return f + (nape_z - f) * smoothstep(0.5, 0.72, fb(p))

    def keep_hair(i):
        g = S.g[i]
        if g.get("head", 0) + g.get("neck01", 0) + g.get("neck02", 0) + g.get("neck03", 0) < 0.5:
            return False
        if g.get("ears", 0) > 0.2:
            return False
        p = S.co[i]
        return p.z > hairline(p)

    def hair_off(i):
        p = S.co[i]
        h = hairline(p)
        return 0.003 + 0.007 * smoothstep(h, h + 0.06, p.z)

    def hair_def(co, n, i):
        r = abs(math.sin(phi(co) * 12 + 0.6 * math.sin(phi(co) * 31)))
        return co + n * (0.004 * r ** 0.35)

    def hair_mat(c, f):
        side = abs(c.x) / sx
        if side > 0.62 and c.z < front_hl + 0.045 and fb(c) < 0.75:
            return 1                                   # grey temples
        ph = phi(c)
        if math.sin(ph * 5 + 1.1) > 0.82 or math.sin(ph * 3 - 0.4) > 0.93:
            return 1                                   # grey streaks combed back
        return 0

    def hair_tone(c):
        side = abs(c.x) / sx
        t = smoothstep(0.5, 0.78, side) * smoothstep(front_hl + 0.075, front_hl + 0.02, c.z) * (1 - smoothstep(0.6, 0.85, fb(c)))
        ph = phi(c)
        t = max(t, 0.75 * smoothstep(0.82, 0.97, math.sin(ph * 11 + 2 * math.sin(ph * 3))),
                0.3 * smoothstep(0.55, 0.95, math.sin(ph * 26 + 1.5 * math.sin(ph * 7))))
        return t

    hair = shell(S, "Aldric_hair", keep_hair, [M["hair"]], rig, offset=hair_off, thickness=0.006,
                 smooth=2, clear=0.004, subd=1, only=("head",), deform=hair_def, smooth_edge=4)
    set_attr(hair, hair_tone)
    objs.append(hair)

    # combed-back locks: big sculpted clumps from the hairline sweeping up into the topknot
    for k, ang in enumerate(()):
        a = math.radians(ang)
        g = Vector((math.sin(a) * 0.1, hc.y - math.cos(a) * 0.13, front_hl + 0.012 - 0.03 * abs(math.sin(a))))
        p0, _ = S.surf(g, 0.0)
        p0.z = max(p0.z, hairline(p0) + 0.006)
        pts = []
        for t in (0.0, 0.25, 0.5, 0.75, 1.0):
            q = p0.lerp(bun + Vector((0, 0, -0.01)), t)
            q = hc + (q - hc) * 1.05
            sp, n = S.surf(q, 0.008 + 0.004 * math.sin(t * math.pi) - 0.003 * t)
            pts.append(sp)
        lk = lock_mesh(f"Aldric_lock{k}", pts, 0.03 - 0.006 * abs(math.sin(a)), 0.006, [M["hair"]],
                       up=lambda t, c: (c - hc).normalized(), taper=0.7, root_taper=0.35, n=20, ring=8)
        set_attr(lk, lambda c, k=k, a=a: 0.75 if abs(math.sin(a)) > 0.85 else 0.04)
        objs.append(lk)
    # topknot: lumpy twisted bun + tie + spiky tufts
    knot = blob("Aldric_topknot", bun + Vector((0, 0.004, 0.018)), (0.046, 0.042, 0.04), [M["hair"]],
                rot=(math.radians(-25), 0, 0), bump=0.14, grooves=9, groove_amt=0.18, seed=2.0)
    set_attr(knot, lambda c: 0.8 * smoothstep(0.25, 0.6, noise.noise(c * 45)))
    objs.append(knot)
    tie = blob("Aldric_hairtie", bun + Vector((0, 0.0, -0.006)), (0.03, 0.028, 0.011), [M["leather_dk"]],
               rot=(math.radians(-25), 0, 0), bump=0.05)
    objs.append(tie)
    rnd = random.Random(7)
    top = bun + Vector((0, 0.004, 0.05))
    for k, (dx, dy, dz) in enumerate(((0.03, 0.04, 0.012), (-0.035, 0.035, 0.008), (0.0, 0.06, -0.01), (0.012, 0.02, 0.022),
                                      (-0.014, 0.05, 0.018))):
        root = bun + Vector((dx * 0.3, dy * 0.2 - 0.005, 0.04))
        tip = root + Vector((dx, dy, dz))
        midp = (root + tip) / 2 + Vector((0, 0, 0.014))
        tuft = lock_mesh(f"Aldric_tuft{k}", [root, midp, tip], 0.026, 0.009, [M["hair"]],
                         up=lambda t, c: (0, -0.3, 1), taper=0.97)
        set_attr(tuft, lambda c, k=k: 0.7 if k in (1, 3) else 0.1)
        objs.append(tuft)
    # loose strands over the forehead / temples (character's right = -x gets two, left gets one)
    for k, (x0, x1, drop, w) in enumerate(((-0.048, -0.08, 0.09, 0.018), (-0.022, -0.052, 0.06, 0.014),
                                           (0.052, 0.08, 0.08, 0.015))):
        p0 = Vector((x0, L.front + 0.02, front_hl + 0.02))
        pts = []
        for t in (0.0, 0.3, 0.6, 1.0):
            guess = Vector((x0 + (x1 - x0) * t, L.front + 0.01, front_hl + 0.015 - drop * t))
            sp, n = S.surf(guess, 0.014 + 0.024 * math.sin(t * math.pi * 0.8))
            pts.append(sp)
        st = lock_mesh(f"Aldric_strand{k}", pts, w, 0.006, [M["hair"]],
                       up=lambda t, c: (c - hc).normalized(), taper=0.9, twist=0.6)
        set_attr(st, lambda c, k=k: 0.75 if k == 2 else 0.15)
        objs.append(st)

    # ---- beard
    ear_fx = L.ears_lo.y        # front of the ear
    jaw_back_y = L.ears_hi.y

    def beard_line(p):
        ux = abs(p.x)
        a = smoothstep(L.corner_x + 0.004, L.ears_hi.x * 0.88, ux)
        return L.mouth_z + 0.02 + (L.ears_hi.z - 0.002 - L.mouth_z - 0.02) * a

    def keep_beard(i):
        g = S.g[i]
        p = S.co[i]
        hd = L.headw(i)
        nk = g.get("neck01", 0) + g.get("neck02", 0) + g.get("neck03", 0)
        if hd + nk < 0.5 or g.get("ears", 0) > 0.1 or g.get("lips", 0) > 0.5:
            return False
        if p.y > jaw_back_y:
            return False
        if (p - Vector((0, L.hc.y, p.z))).dot(S.n[i]) < 0:     # mouth interior faces inward
            return False
        if hd < 0.5:   # neck: front half, just under the jaw
            return p.y < L.neck.y - 0.02 and p.z > L.chin.z - 0.03 and abs(p.x) < 0.06
        if abs(p.x) < L.corner_x - 0.002 and p.z > L.lips_lo.z - 0.003:
            return False
        return p.z < beard_line(p)

    def beard_off(i):
        p = S.co[i]
        t = smoothstep(L.mouth_z + 0.01, L.chin.z - 0.005, p.z)
        side = smoothstep(0.03, 0.08, abs(p.x))
        return 0.003 + 0.013 * t * (1 - 0.4 * side)

    def beard_def(co, n, i):
        # square it off: gather toward a flat bottom and a flat front
        # the chin part of the beard hangs: pulled down and forward, then squared off at the bottom
        k = smoothstep(L.mouth_z - 0.005, L.chin.z - 0.005, co.z)
        cx = 1 - smoothstep(0.025, 0.08, abs(co.x))
        co = co + Vector((0, -0.012 * k * cx, -0.032 * k * cx ** 0.7))
        zb = L.chin.z - 0.042 + 0.006 * abs(math.sin(co.x * 120))
        if co.z < zb:
            co.z = zb + (co.z - zb) * 0.25
        return co

    def beard_mat(c, f):
        g = noise.noise(Vector((c.x * 70, c.y * 30, c.z * 12)))
        if c.z < L.mouth_z - 0.022 + 0.012 * g:
            return 1
        if abs(c.x) > L.corner_x + 0.02 and c.z < L.mouth_z + 0.005 and g > 0.25:
            return 1
        return 0

    def beard_tone(c):
        g = noise.noise(Vector((c.x * 70, c.y * 30, c.z * 12)))
        streak = smoothstep(-0.1, 0.45, noise.noise(Vector((c.x * 110, c.y * 40, c.z * 8))))
        low = smoothstep(L.mouth_z - 0.02, L.mouth_z - 0.07, c.z)
        chin = 1 - smoothstep(0.03, 0.07, abs(c.x))
        return low * (0.25 + 0.65 * chin) * (0.35 + 0.65 * streak)

    if os.environ.get("ALDRIC_PROBE"):
        ids = [i for i in L.head_ids if S.co[i].y < -0.03 and S.co[i].z < L.eye_z]
        print("BEARD cand", len(ids), "kept", sum(1 for i in ids if keep_beard(i)))
        for i in ids[::40]:
            p = S.co[i]; g = S.g[i]
            print("BV", [round(x, 3) for x in p], round(beard_line(p), 3), {k: round(w, 2) for k, w in g.items() if w > 0.05}, keep_beard(i))
    beard = shell(S, "Aldric_beard", keep_beard, [M["hair"]], rig, offset=beard_off, thickness=0.008,
                  smooth=1, clear=0.003, subd=1, only=None, deform=beard_def, smooth_edge=4)
    set_attr(beard, beard_tone)
    if os.environ.get("ALDRIC_PROBE"):
        lo_, hi_, pts_ = _eval_bbox(beard)
        print("BEARDOBJ", len(beard.data.vertices), [round(x, 3) for x in lo_], [round(x, 3) for x in hi_])
        for zz in range(16, 19):
            band = [q for q in pts_ if zz / 10 + 0.0 <= q.z < zz / 10 + 0.1]
        import collections
        hist = collections.Counter(round(q.z, 2) for q in beard.data.vertices for q in [q.co])
        print("BEARDZ", sorted(hist.items()))
        dg = bpy.context.evaluated_depsgraph_get()
        oe = beard.evaluated_get(dg)
        fc = [f for f in oe.data.polygons if abs(f.center.x) < 0.03 and f.center.y < -0.14 and 1.64 < f.center.z < 1.70]
        print("BFACES", len(oe.data.polygons), len(fc), [round(x, 3) for x in fc[0].normal] if fc else None)
        print("BMODS", [(m.name, m.type) for m in beard.modifiers], beard.hide_render, beard.visible_get())
        for q in []:
            loc, nrm, idx, d = S.bvh.find_nearest(q)
            print("BD", [round(x, 3) for x in q], round((q - loc).dot(nrm), 4), [round(x, 2) for x in nrm])
    objs.append(beard)
    # hanging squared beard mass under the chin
    bm_c = Vector((0, L.chin_front.y + 0.04, L.chin.z - 0.02))

    # moustache: two heavy drooping locks joining the beard
    nose_base_z = L.nose_tip.z - 0.016
    for s in (-1, 1):
        pts = []
        for (x, z) in ((0.002, nose_base_z - 0.002), (0.016, L.lips_hi.z + 0.0), (L.corner_x + 0.004, L.mouth_z - 0.002),
                       (L.corner_x + 0.009, L.mouth_z - 0.03)):
            sp, n = S.surf(Vector((s * x, L.lips_lo.y, z)), 0.007)
            pts.append(sp)
        mo = lock_mesh(f"Aldric_moustache{s}", pts, 0.027, 0.012, [M["hair"]],
                       up=lambda t, c: (c - Vector((0, hc.y, c.z))).normalized(), taper=0.45, root_taper=0.15)
        set_attr(mo, lambda c: 0.2 * smoothstep(L.mouth_z, L.mouth_z - 0.03, c.z) + 0.02)
        objs.append(mo)

    # ---- brows: sculpted heavy brows on the brow ridge; LEFT brow (+x) cut by the scar
    from mathutils.kdtree import KDTree
    kd = KDTree(len(L.brow_pts))
    for k, p in enumerate(L.brow_pts):
        kd.insert(p, k)
    kd.balance()
    gap_x = L.eyeL.x + 0.006

    browmat = toon("Aldric_browmat", PAL["hair_sh"], (0.005, 0.004, 0.005), hi=PAL["hair"], rim_amt=0.1, paint=0.05)

    def brow_center(x):
        side = [q for q in L.brow_pts if abs(q.x - x) < 0.005 and q.x * x > 0]
        if not side:
            side = sorted(L.brow_pts, key=lambda q: abs(q.x - x))[:6]
        z = sum(q.z for q in side) / len(side)
        return Vector((x, min(q.y for q in side), z))

    xin, xout = 0.012, L.brow_hi.x - 0.004
    segs = [(-1, xin, xout), (1, xin, gap_x - 0.0045), (1, gap_x + 0.0045, xout)]
    for k, (sg, a, b) in enumerate(segs):
        pts = []
        for t in (0.0, 0.33, 0.66, 1.0):
            x = a + (b - a) * t
            c = brow_center(sg * x)
            c.z += 0.002 * math.sin(t * math.pi)        # heavy arch, low at the ends
            sp, n = S.surf(c, 0.0035)
            pts.append(sp)
        full = (a == xin and b == xout)
        wid = 0.015
        brow = lock_mesh(f"Aldric_brow{k}", pts, wid, 0.006, [browmat],
                         up=lambda t, c: (c - hc).normalized(), taper=0.55 if (full or a > xin) else 0.15,
                         root_taper=0.0, n=16, ring=8)
        objs.append(brow)
    eb = parts.get("eyebrows")
    if eb:
        bpy.data.objects.remove(eb, do_unlink=True)
    # scar: pale raised line through the left brow gap, from forehead to the upper lid
    pts = []
    for t in (0.0, 0.5, 1.0):
        guess = Vector((gap_x - 0.006 + 0.012 * t, L.front, L.brow_z + 0.024 - 0.036 * t))
        sp, n = S.surf(guess, 0.0012)
        pts.append(sp)
    objs.append(lock_mesh("Aldric_scar", pts, 0.0035, 0.0012, [M["scar"]],
                          up=lambda t, c: (c - hc).normalized(), taper=0.5, root_taper=0.3, n=12, ring=6))

    # ---- painted skin: dark tired under-eyes, deep-set sockets, forehead lines, crow's feet, scar
    cols = []
    lines = []
    fy = L.front
    for k in range(3):
        z = L.brow_z + 0.022 + k * 0.011
        lines.append([Vector((-0.04, 0, z - 0.003)), Vector((0, 0, z + 0.002)), Vector((0.04, 0, z - 0.003))])
    for s in (-1, 1):
        e = L.eyeL if s > 0 else L.eyeR
        for k in range(2):
            lines.append([Vector((e.x + s * 0.022, 0, e.z + 0.004 - k * 0.008)), Vector((e.x + s * 0.034, 0, e.z + 0.008 - k * 0.014))])
    for i, p in enumerate(S.co):
        m = [1.0, 1.0, 1.0]
        if S.g[i].get("head", 0) > 0.3 and p.y < L.hc.y:
            for e in (L.eyeL, L.eyeR):
                d = Vector((p.x - e.x, 0, (p.z - (e.z - 0.012)) * 1.6)).length
                if p.z < e.z - 0.004 and d < 0.02:
                    k = 1 - smoothstep(0.006, 0.02, d)
                    m = [m[0] * (1 - 0.22 * k), m[1] * (1 - 0.26 * k), m[2] * (1 - 0.14 * k)]
                d2 = Vector((p.x - e.x, 0, (p.z - e.z))).length
                if d2 < 0.026 and p.z > e.z - 0.004:
                    k = 1 - smoothstep(0.012, 0.026, d2)
                    m = [m[0] * (1 - 0.1 * k), m[1] * (1 - 0.12 * k), m[2] * (1 - 0.08 * k)]
            q = Vector((p.x, 0, p.z))
            dl = min(poly_dist(q, ln) for ln in lines)
            if dl < 0.0025:
                k = 1 - smoothstep(0.0008, 0.0025, dl)
                m = [m[0] * (1 - 0.2 * k), m[1] * (1 - 0.24 * k), m[2] * (1 - 0.2 * k)]
            # weathered red nose and cheeks
            dn = (p - L.nose_tip).length
            if dn < 0.03:
                k = 1 - smoothstep(0.0, 0.03, dn)
                m = [m[0] * (1 + 0.08 * k), m[1] * (1 - 0.08 * k), m[2] * (1 - 0.06 * k)]
        cols.append(m)
    paint_skin(body, skin_mat, cols)
    return objs


# ------------------------------------------------------------------ costume
def build_costume(body, rig, S, L, M):
    objs = []
    tors = ("spine", "root", "pelvis", "clavicle", "shoulder01", "neck")
    armp = ("upperarm", "lowerarm", "wrist", "finger", "metacarpal")
    legp = ("upperleg", "lowerleg", "foot", "toe")

    def side_of(p):
        return 1 if p.x > 0 else -1

    # tunic: torso, long sleeves to the wrist, collar at the neck base
    def keep_tunic(i):
        p = S.co[i]
        g = S.g[i]
        if S.gsum(i, ("head",)) > 0.3:
            return False
        if p.z > L.neck.z - 0.005:
            return False
        if S.gsum(i, armp) > 0.3:
            return arm_t(L, p, side_of(p)) < 0.985 and S.gsum(i, ("finger", "metacarpal")) < 0.2
        if S.gsum(i, legp) > 0.5:
            return p.z > L.hip_z - 0.02
        return p.z > L.hip_z - 0.06

    objs.append(shell(S, "Aldric_tunic", keep_tunic, [M["tunic"]], rig, offset=0.004, thickness=0.003, smooth=2,
                      clear=0.004))
    # tunic skirt (hangs from the belt to above the knee)
    hipc = (0.0, (L.torso_lo.y + L.torso_hi.y) / 2 + 0.01)
    skirt, _ = drape(S, "Aldric_tunicskirt", [M["tunic"]], rig, hipc, L.belt_z + 0.02, L.knee_z + 0.07,
                     lambda s, z: s * 2 * math.pi, rows=22, cols=56, margin=0.008, flare=0.09, closed=True,
                     folds=lambda a, z, t: 0.008 * t * math.sin(a * 9), only=("root", "spine", "upperleg01", "pelvis"),
                     thickness=0.004)
    objs.append(skirt)
    # trousers
    def keep_trousers(i):
        p = S.co[i]
        return S.gsum(i, legp) > 0.5 and S.gsum(i, ("foot", "toe")) < 0.3 and L.boot_top - 0.04 < p.z < L.hip_z + 0.02
    objs.append(shell(S, "Aldric_trousers", keep_trousers, [M["trousers"]], rig, offset=0.006, thickness=0.003,
                      smooth=2, clear=0.005))
    # boots (mid-calf, rolled top)
    boot_top = L.boot_top

    def keep_boot(i):
        p = S.co[i]
        return S.gsum(i, ("lowerleg", "foot", "toe")) > 0.5 and p.z < boot_top

    def boot_def(co, n, i):
        if co.z > boot_top - 0.035:
            co = co + n * 0.006 * smoothstep(boot_top - 0.035, boot_top - 0.01, co.z)
        return co
    # tall worn boot shafts over the trousers (MPFB boots give the foot), rolled top cuff
    shaft_top = L.boot_top + 0.13

    def keep_shaft(i):
        p = S.co[i]
        return S.gsum(i, ("lowerleg",)) > 0.5 and L.ankle_z + 0.06 < p.z < shaft_top

    def shaft_def(co, n, i):
        k = smoothstep(shaft_top - 0.03, shaft_top - 0.005, co.z)
        return co + n * 0.006 * k
    if L.boots is not None:
        objs.append(shell(S, "Aldric_bootshafts", keep_shaft, [M["leather_dk"]], rig, offset=0.016, thickness=0.005,
                          smooth=3, clear=0.014, deform=shaft_def))
    if L.boots is None:
        objs.append(shell(S, "Aldric_boots", keep_boot, [M["leather_dk"]], rig, offset=0.013, thickness=0.005,
                          smooth=8, clear=0.011, deform=boot_def))

    # leather jerkin: chest to hips, open V neck, sleeveless
    zV = L.torso_hi.z - 0.10

    def keep_jerkin(i):
        p = S.co[i]
        if S.gsum(i, armp) > 0.25 or S.gsum(i, ("head", "neck")) > 0.3:
            return False
        if S.gsum(i, legp) > 0.3 or p.z < L.belt_z - 0.06:
            return False
        if p.z > L.neck.z - 0.03:
            return False
        if abs(p.x) > L.shL.x - 0.035 and p.z > L.shL.z - 0.06:
            return False
        if p.y < 0 and p.z > zV and abs(p.x) < 0.03 + (p.z - zV) * 0.55:
            return False
        return True
    objs.append(shell(S, "Aldric_jerkin", keep_jerkin, [M["leather"]], rig, offset=0.011, thickness=0.006,
                      smooth=3, clear=0.010))
    # leather apron flap over the front of the skirt
    apron, _ = drape(S, "Aldric_apron", [M["leather"]], rig, hipc, L.belt_z + 0.0, L.knee_z - 0.06,
                     lambda s, z: math.pi + (s - 0.5) * 1.9, rows=22, cols=24, margin=0.034, flare=0.09,
                     folds=lambda a, z, t: 0.005 * t * math.sin(a * 5), only=("root", "spine"), thickness=0.006)
    objs.append(apron)
    # belt
    def keep_belt(i):
        p = S.co[i]
        return S.gsum(i, armp) < 0.3 and abs(p.z - L.belt_z) < 0.026 and S.gsum(i, ("head",)) < 0.1
    objs.append(shell(S, "Aldric_belt", keep_belt, [M["leather_dk"]], rig, offset=0.03, thickness=0.007,
                      smooth=4, clear=0.026))
    # chest strap: left shoulder -> right hip, all the way round
    a2 = Vector((L.clavL.x + 0.07, 0, L.shL.z + 0.02))
    b2 = Vector((-0.2, 0, L.belt_z))

    def keep_strap(i):
        p = S.co[i]
        if S.gsum(i, armp) > 0.2 or S.gsum(i, ("head", "neck")) > 0.2 or p.z < L.belt_z:
            return False
        return C.seg_dist(Vector((p.x, 0, p.z)), a2, b2) < 0.028
    strap = shell(S, "Aldric_strap", keep_strap, [M["leather_dk"]], rig, offset=0.02, thickness=0.005, smooth=3,
                  clear=0.019)
    objs.append(strap)
    # buckles on belt and strap
    bc, bn = S.surf(Vector((0, L.torso_lo.y - 0.05, L.belt_z)), 0.04)
    objs.append(box("Aldric_beltbuckle", bc, (0.05, 0.01, 0.04), [M["metal"]]))
    sp = a2.lerp(b2, 0.42)
    sc, sn = S.surf(Vector((sp.x, L.torso_lo.y - 0.05, sp.z)), 0.03)
    ang = math.atan2(b2.z - a2.z, b2.x - a2.x)
    objs.append(box("Aldric_strapbuckle", sc, (0.04, 0.01, 0.034), [M["metal"]], rot=Matrix.Rotation(ang, 3, "Y")))
    for o in objs[-2:]:
        bind_nearest(o, S, rig, only=("spine", "root"))

    # bracers: leather over the forearm with cloth wraps at the wrist
    for side in (1, -1):
        def keep_br(i, side=side):
            p = S.co[i]
            if side_of(p) != side or S.gsum(i, ("lowerarm", "wrist")) < 0.4:
                return False
            if S.gsum(i, ("finger", "metacarpal")) > 0.2:
                return False
            t = arm_t(L, p, side)
            return 0.66 < t < 0.995

        def br_mat(c, f, side=side):
            t = arm_t(L, c, side)
            return 1 if t > 0.93 else 0

        def br_def(co, n, i, side=side):
            t = arm_t(L, co, side)
            return co + n * 0.0025 * abs(math.sin(t * 60))
        objs.append(shell(S, f"Aldric_bracer{side}", keep_br, [M["leather"], M["wrap"]], rig, offset=0.012,
                          thickness=0.004, smooth=3, clear=0.011, matidx=br_mat, deform=br_def))

    # ---- mantle: deep red, over the shoulders, open at the front, bunched hood at the back of the neck
    c0 = (0.0, L.neck.y + 0.01)
    z_top = L.neck.z - 0.015
    z_arm = L.armL0.z - 0.03
    z_bot = L.knee_z - 0.18

    def theta(s, z):
        a = smoothstep(z_arm - 0.1, z_top - 0.03, z)
        tm = 1.3 + 0.7 * a
        return (s - 0.5) * 2 * tm

    rnd = random.Random(3)
    notches = [rnd.random() for _ in range(80)]

    def hem(s):
        k = int(s * 79)
        return 0.06 * notches[k] ** 3 + 0.015 * math.sin(s * 37)

    def folds(a, z, t):
        shoulder = 0.035 * smoothstep(z_arm - 0.12, z_arm + 0.02, z) * abs(math.sin(a))   # room for the deltoids when the arms move
        return shoulder + 0.02 * t ** 0.8 * math.sin(a * 6 + 0.7) + 0.008 * t * math.sin(a * 13)

    def cloak_mat(c, f):
        return 0
    mantle, mpts = drape(S, "Aldric_mantle", [M["cloak"]], rig, c0, z_top, z_bot, theta, rows=46, cols=60,
                         margin=0.04, flare=0.17, flare_from=z_arm, folds=folds, arms_above=z_arm - 0.02,
                         only=("spine", "neck", "clavicle", "shoulder01"), hem=hem, thickness=0.01, weight_z=z_arm,
                         z_power=1.3)
    objs.append(mantle)
    # bunched hood / cowl around the back and sides of the neck
    ring = []
    for k in range(9):
        a = -2.0 + 4.0 * k / 8
        r = S.radius(c0, a, z_top + 0.01, arms=True) + 0.045
        ring.append(Vector((c0[0] + math.sin(a) * r, c0[1] + math.cos(a) * r, z_top + 0.012 - 0.03 * abs(a) / 2)))
    cowl = lock_mesh("Aldric_cowl", ring, 0.07, 0.055, [M["cloak"]], up=lambda t, c: (0, 0, 1), taper=0.35, n=30,
                     ring=10)
    bpy.data.objects.remove(cowl, do_unlink=True)      # hood bunch at the back reads better alone
    hood = blob("Aldric_hood", Vector((0, L.neck.y + 0.11, z_top - 0.07)), (0.13, 0.05, 0.1), [M["cloak"]],
                rot=(math.radians(-12), 0, 0), bump=0.15, bump_scale=2.5, seed=8.0)
    objs.append(bind_nearest(hood, S, rig, only=("spine", "neck")))
    return objs


def pose_relaxed(rig, arms=34.0, elbow=-20.0, stoop=5.0):
    """Default 'tired giant' stance for stills: arms hanging from the A-pose, elbows soft, head a little
    forward. Pose only (rest pose stays the MPFB A-pose); animation simply overrides these bones."""
    def rot(bone, axis, deg):
        pb = rig.pose.bones.get(bone)
        if not pb:
            return
        bpy.context.view_layer.update()
        h = pb.head.copy()
        R = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-h)
        pb.matrix = R @ pb.matrix
    rot("upperarm01.L", "Y", arms)
    rot("upperarm01.R", "Y", -arms)
    rot("lowerarm01.L", "X", -elbow)
    rot("lowerarm01.R", "X", -elbow)
    rot("spine01", "X", stoop)
    rot("neck01", "X", -stoop * 0.6)
    bpy.context.view_layer.update()


def build():
    body, rig = build_human("Aldric", MACRO, FACE)
    if os.environ.get("ALDRIC_SHOTS"):
        C.only_shots(os.environ["ALDRIC_SHOTS"].split(","))
    parts = equip(body, skin=None, eyes="brown", eyebrows="eyebrow010", eyelashes="eyelashes02", hair=None)
    skin = restyle_materials(body, parts, PAL)
    boots = None
    try:   # CC0 MakeHuman boots, fitted and weighted by MPFB, repainted as worn leather
        from mpfb_tools import _svc, data_dir
        HS = _svc()[0]
        boots = HS.add_mhclo_asset(os.path.join(data_dir(), "clothes", "shoes03", "shoes03.mhclo"), body,
                                   asset_type="Clothes")
        boots.name = "Aldric_boots"
    except Exception as ex:
        print("boots fallback:", ex)
    M = mats()
    if boots:
        boots.data.materials.clear()
        boots.data.materials.append(M["leather_dk"])
    S = Shaped(body)
    if os.environ.get("ALDRIC_PROBE3"):
        print("NV", len(S.co), len(body.data.vertices))
        for i in range(0, len(S.co), 997):
            print("VG", i, [round(x, 2) for x in S.co[i]], sorted(S.g[i].items(), key=lambda kv: -kv[1])[:2])
        sys.exit(0)
    L = Landmarks(S, rig, parts)
    L.boots = boots
    L.boot_top = _eval_bbox(boots)[1].z if boots else L.ankle_z + 0.3
    L.report()
    head_objs = build_head(body, rig, S, L, M, skin, parts)
    for o in head_objs:
        if not o.modifiers.get("Armature"):
            bind_bone(o, rig, "head")
        if o.name.startswith(("Aldric_strand", "Aldric_lock", "Aldric_tuft", "Aldric_brow", "Aldric_moustache", "Aldric_scar")):
            o.visible_shadow = False          # no painted-shadow streaks on the face
    costume = build_costume(body, rig, S, L, M)
    if os.environ.get("ALDRIC_PROBE"):
        bpy.context.view_layer.update()
        bd = bpy.data.objects["Aldric_beard"]
        lo_, hi_, pts_ = _eval_bbox(bd)
        front = [q for q in pts_ if abs(q.x) < 0.02 and 1.64 < q.z < 1.70]
        print("END beard", [round(x, 3) for x in lo_], [round(x, 3) for x in hi_], "chinfront miny", round(min(q.y for q in front), 3) if front else None)
        for nm in ("jaw", "head", "neck01"):
            pb = rig.pose.bones[nm]
            print("POSE", nm, [round(x, 3) for x in pb.matrix.to_translation()], [round(x, 3) for x in pb.matrix_basis.to_euler()])
        cheek = [q for q in pts_ if 0.035 < abs(q.x) < 0.07 and 1.69 < q.z < 1.74]
        print("CHEEK", len(cheek), sorted(set((round(q.x, 2), round(q.y, 2), round(q.z, 2)) for q in cheek))[:30])
        ids = [i for i in L.head_ids if 0.035 < abs(S.co[i].x) < 0.07 and 1.69 < S.co[i].z < 1.74 and S.co[i].y < -0.09]
        print("CHEEKSRC", len(ids), [(round(S.co[i].x, 3), round(S.co[i].y, 3), round(S.co[i].z, 3), S.helper[i]) for i in ids[:12]])
        print("BODYMODS", [(m.name, m.type, m.show_render) for m in body.modifiers])
        sys.exit(0)
    if not os.environ.get("ALDRIC_REST"):
        pose_relaxed(rig)
    if os.environ.get("ALDRIC_PROBE2"):
        bpy.context.view_layer.update()
        for o in bpy.data.objects:
            if o.type == "MESH":
                lo_, hi_, _ = _eval_bbox(o)
                if o.name == "Aldric_beard": print("BGROUPS", [g.name for g in o.vertex_groups])
                print("OBJ", o.name, [round(x, 2) for x in lo_], [round(x, 2) for x in hi_], o.parent.name if o.parent else None)
        sys.exit(0)
    return body, rig
