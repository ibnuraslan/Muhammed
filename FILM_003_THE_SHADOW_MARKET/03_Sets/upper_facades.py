"""VEYR — Upper City close-up facade grammar (street-level quality) for upper_street.py.

Director note: windows must look real.  Every window here is a true opening in a thick wall (reveal), with a painted
wooden frame, mullion/transom + glazing bars, reflective glass, curtains, and a real room behind it (back/side walls,
ceiling, floor, pictures, chandelier or sconce, sometimes a figure).  Rooms are warm / dim / dark at random, lit by a
self-illuminated wallpaper shader whose brightness never clips (no flat white slabs).
Facades: rusticated ground floor with shopfronts (jewellery / lantern displays, gilt fascia signs, awnings), piano
nobile with pedimented windows and balustraded balconies, giant pilasters, string courses, modillion cornice, mansard
roof with dormers and chimneys, quoins.

Frame of a facade: origin o on the wall plane at ground, U along the facade, N outward (toward the street), Z up.
"""
import math, random
import bpy
from mathutils import Vector, Matrix

R = math.radians
Z = Vector((0, 0, 1))


class Batch:
    """linear-time batch with optional per-face float attributes (set .cur[name] before adding)"""
    _CV = [(-.5, -.5, -.5), (.5, -.5, -.5), (.5, .5, -.5), (-.5, .5, -.5), (-.5, -.5, .5), (.5, -.5, .5), (.5, .5, .5), (-.5, .5, .5)]
    _CF = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]

    def __init__(self, attrs=()):
        self.v = []; self.f = []; self.attrs = {a: [] for a in attrs}; self.cur = {a: 0.0 for a in attrs}

    @staticmethod
    def mat(loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
        r = Matrix.Rotation(R(rot[2]), 4, "Z") @ Matrix.Rotation(R(rot[1]), 4, "Y") @ Matrix.Rotation(R(rot[0]), 4, "X")
        return Matrix.Translation(loc) @ r @ Matrix.Diagonal((*scale, 1))

    def add(self, verts, faces):
        o = len(self.v); self.v.extend(verts); self.f.extend(tuple(i + o for i in fc) for fc in faces)
        for a, lst in self.attrs.items(): lst.extend([self.cur[a]] * len(faces))

    def box(self, loc, size, rot=(0, 0, 0)):
        m = self.mat(loc, rot, size); self.add([tuple(m @ Vector(c)) for c in self._CV], self._CF)

    def boxm(self, m):
        self.add([tuple(m @ Vector(c)) for c in self._CV], self._CF)

    def cyl(self, loc, radius, depth, rot=(0, 0, 0), seg=10, r2=None):
        r2 = radius if r2 is None else r2; m = self.mat(loc, rot); vs = []
        for rad, zz in ((radius, -depth / 2), (r2, depth / 2)):
            for k in range(seg):
                a = 2 * math.pi * k / seg; vs.append(tuple(m @ Vector((rad * math.cos(a), rad * math.sin(a), zz))))
        fs = [tuple(range(seg - 1, -1, -1)), tuple(range(seg, 2 * seg))] + [(k, (k + 1) % seg, seg + (k + 1) % seg, seg + k) for k in range(seg)]
        self.add(vs, fs)

    def lathe(self, m, prof, seg=12):
        vs, fs = [], []
        for (r, z) in prof:
            for k in range(seg):
                a = 2 * math.pi * k / seg; vs.append(tuple(m @ Vector((r * math.cos(a), r * math.sin(a), z))))
        for i in range(len(prof) - 1):
            for k in range(seg):
                a, b = i * seg + k, i * seg + (k + 1) % seg; fs.append((a, b, b + seg, a + seg))
        self.add(vs, fs)

    def sphere(self, loc, radius, scale=(1, 1, 1), seg=8, rings=6):
        m = self.mat(loc, (0, 0, 0), scale)
        vs = [tuple(m @ Vector((0, 0, -radius))), tuple(m @ Vector((0, 0, radius)))]
        for r in range(1, rings):
            ph = -math.pi / 2 + math.pi * r / rings
            for k in range(seg):
                a = 2 * math.pi * k / seg
                vs.append(tuple(m @ Vector((radius * math.cos(ph) * math.cos(a), radius * math.cos(ph) * math.sin(a), radius * math.sin(ph)))))
        ring = lambda r, k: 2 + (r - 1) * seg + (k % seg); fs = []
        for k in range(seg):
            fs.append((0, ring(1, k + 1), ring(1, k))); fs.append((1, ring(rings - 1, k), ring(rings - 1, k + 1)))
        for r in range(1, rings - 1):
            for k in range(seg): fs.append((ring(r, k), ring(r, k + 1), ring(r + 1, k + 1), ring(r + 1, k)))
        self.add(vs, fs)

    def quad(self, pts):
        self.add([tuple(p) for p in pts], [(0, 1, 2, 3)])

    def finish(self, name, mat, coll, smooth=False):
        if not self.v: return None
        me = bpy.data.meshes.new(name); me.from_pydata(self.v, [], self.f)
        for a, lst in self.attrs.items():
            at = me.attributes.new(a, "FLOAT", "FACE"); at.data.foreach_set("value", lst)
        me.validate(clean_customdata=False); me.update()
        if mat: me.materials.append(mat)
        if smooth:
            for p in me.polygons: p.use_smooth = True
        o = bpy.data.objects.new(name, me); coll.objects.link(o); return o


class Bank(dict):
    ATTR = {"room": ("lvl", "rnd", "shade"), "curtain": ("lvl", "rnd", "shade"), "glass": ("lvl",), "shopin": ("lvl", "rnd", "shade")}

    def __missing__(self, k):
        self[k] = Batch(self.ATTR.get(k, ())); return self[k]


class F:
    """facade frame"""
    def __init__(self, o, U, N):
        self.o = Vector(o); self.U = Vector(U).normalized(); self.N = Vector(N).normalized()
        self.rz = math.degrees(math.atan2(self.U.y, self.U.x))

    def P(self, u, v, z):
        return self.o + self.U * u + self.N * v + Z * z

    def box(self, b, u, v, z, su, sv, sz, tilt=0.0):
        """box centred at (u, v, z) with sizes along U, N, Z; tilt (deg) leans the top toward the street (+N)"""
        c = self.P(u, v, z); U = self.U; t = R(tilt)
        Nt = self.N * math.cos(t) - Z * math.sin(t); Zt = Z * math.cos(t) + self.N * math.sin(t)
        vs = [tuple(c + U * (x * su) + Nt * (y * sv) + Zt * (w * sz)) for (x, y, w) in Batch._CV]
        fs = Batch._CF if U.dot(Nt.cross(Zt)) > 0 else [tuple(reversed(f)) for f in Batch._CF]
        b.add(vs, fs)

    def cyl(self, b, u, v, z, r, h, seg=10, r2=None, axis="Z"):
        rot = {"Z": (0, 0, self.rz), "U": (0, 90, self.rz), "N": (90, 0, self.rz)}[axis]
        b.cyl(self.P(u, v, z), r, h, rot, seg=seg, r2=r2)

    def mtx(self, u, v, z):
        Y = Z.cross(self.U)
        return Matrix.Translation(self.P(u, v, z)) @ Matrix((tuple(self.U) + (0,), tuple(Y) + (0,), (0, 0, 1, 0), (0, 0, 0, 1))).transposed()


TEXTS = []          # (body, location, rotation_euler, size, material key)
LIGHTS = []         # (loc, energy, colour, radius, shadow)
SILH = []           # (loc, facing_deg) real cast figures inside near rooms
PALETTES = [  # (wall, trim, frame) material keys
    ("lime", "lime_trim", "frame_w"), ("stucco", "lime_trim", "frame_g"), ("lime", "lime_trim", "frame_k"),
    ("stucco2", "lime_trim", "frame_w"), ("lime", "lime_trim", "frame_g"),
]


# ------------------------------------------------------------------ window with a room behind it
def room_level(rng, bias=0.0):
    r = rng.random() + bias
    if r < 0.30: return 0.03          # dark (empty / shutters closed inside)
    if r < 0.52: return 0.45          # dim (candle / far lamp)
    if r < 0.8: return 1.1            # warm lit
    return 1.6                        # bright party room (chandelier)


def window(f, B, u, z, w, h, frame="frame_w", trim="lime_trim", hood="cornice", rng=None, T=0.42, lvl=None, door=False,
           room=True, near=False, shutters=False, deep=3.4):
    rng = rng or random.Random(1)
    lvl = room_level(rng) if lvl is None else lvl
    rnd = rng.random()
    fb = B[frame]; tb = B[trim]
    # architrave surround
    f.box(tb, u - w / 2 - 0.08, 0.04, z + h / 2, 0.16, 0.1, h + 0.16)
    f.box(tb, u + w / 2 + 0.08, 0.04, z + h / 2, 0.16, 0.1, h + 0.16)
    f.box(tb, u, 0.04, z + h + 0.08, w + 0.32, 0.1, 0.16)
    if not door:
        f.box(tb, u, 0.1, z - 0.06, w + 0.42, 0.26, 0.12)                     # sill
        for s in (-1, 1): f.box(tb, u + s * (w / 2 + 0.05), 0.07, z - 0.22, 0.14, 0.16, 0.22)   # sill consoles
    # hood
    if hood == "pediment":
        f.box(tb, u, 0.12, z + h + 0.3, w + 0.6, 0.3, 0.14)
        for s in (-1, 1):
            m = f.mtx(u + s * (w / 2 + 0.3) * 0.5, 0.12, z + h + 0.52) @ Matrix.Rotation(R(-s * 17), 4, "Y")
            tb.boxm(m @ Matrix.Diagonal(((w + 0.6) / 2 / math.cos(R(17)) + 0.05, 0.28, 0.12, 1)))
        f.box(tb, u, 0.06, z + h + 0.5, w * 0.5, 0.05, 0.25)                    # tympanum fill
        for s in (-1, 1): f.box(tb, u + s * (w / 2 + 0.2), 0.14, z + h + 0.08, 0.16, 0.24, 0.42)   # consoles
    elif hood == "segment":
        n = 9
        for k in range(n):
            a = math.pi * (0.15 + 0.7 * k / (n - 1))
            f.box(tb, u + math.cos(a) * (w / 2 + 0.25), 0.1, z + h + 0.12 + math.sin(a) * 0.38, 0.32, 0.24, 0.14)
        f.box(tb, u, 0.14, z + h + 0.52, 0.22, 0.28, 0.34)                      # keystone
    elif hood == "cornice":
        f.box(tb, u, 0.14, z + h + 0.34, w + 0.55, 0.32, 0.12); f.box(tb, u, 0.08, z + h + 0.24, w + 0.4, 0.2, 0.1)
        f.box(tb, u, 0.05, z + h + 0.12, w + 0.3, 0.1, 0.1)
    elif hood == "key":
        f.box(tb, u, 0.1, z + h + 0.1, 0.24, 0.22, 0.36)
    # frame (recessed in the reveal), mullion, transom, glazing bars
    vf = -T * 0.55; ft = 0.075
    for s in (-1, 1): f.box(fb, u + s * (w / 2 - ft / 2), vf, z + h / 2, ft, 0.1, h)
    f.box(fb, u, vf, z + h - ft / 2, w, 0.1, ft); f.box(fb, u, vf, z + ft / 2, w, 0.12, ft)
    f.box(fb, u, vf, z + h / 2, 0.06, 0.08, h)                                 # mullion (casement meeting stile)
    tz = z + h * (0.76 if h > 1.6 else 0.7)
    f.box(fb, u, vf, tz, w, 0.09, 0.07)                                         # transom
    nb = 3 if h > 2.4 else 2
    for k in range(1, nb):
        f.box(fb, u, vf + 0.005, z + (tz - z) * k / nb, w, 0.05, 0.035)          # glazing bars
    for s in (-1, 1): f.box(fb, u + s * w / 4, vf + 0.005, z + h / 2, 0.035, 0.05, h)
    if door: f.box(fb, u, vf, z + 0.45, w, 0.1, 0.9)                            # solid lower panels of the french door
    g = B["glass"]; g.cur["lvl"] = lvl
    f.box(g, u, vf - 0.01, z + h / 2, w - 0.05, 0.01, h - 0.05)
    if shutters and lvl < 0.1 and not door:                                    # closed louvred shutters on dark ones
        for s in (-1, 1):
            f.box(B["shutter"], u + s * (w / 4 + 0.02), 0.02, z + h / 2, w / 2 - 0.02, 0.06, h)
            for k in range(int(h / 0.12)):
                f.box(B["shutter"], u + s * (w / 4 + 0.02), 0.06, z + 0.08 + k * 0.12, w / 2 - 0.1, 0.03, 0.05, tilt=30)
    if not room: return lvl
    # ---- the room
    rb = B["room"]; rb.cur.update(lvl=lvl, rnd=rnd)
    rw = w + 1.8; fl = z - (0.0 if door else 0.85); ch = z + h + 0.55; dv = -T - deep
    rb.cur["shade"] = 1.0; f.box(rb, u, dv, (fl + ch) / 2, rw, 0.05, ch - fl)                  # back wall
    rb.cur["shade"] = 0.72
    for s in (-1, 1): f.box(rb, u + s * rw / 2, (dv - T) / 2, (fl + ch) / 2, 0.05, deep, ch - fl)
    rb.cur["shade"] = 0.85; f.box(rb, u, (dv - T) / 2, ch, rw, deep, 0.05)                     # ceiling
    rb.cur["shade"] = 0.4; f.box(rb, u, (dv - T) / 2, fl, rw, deep, 0.05)                      # floor
    if lvl > 0.1:
        gl = B["gilt"]
        k = rng.random()
        if k < 0.45:                                                            # gilt picture frames / mirrors
            for s in (-0.5, 0.5):
                f.box(gl, u + s * rw * 0.45, dv + 0.04, fl + 1.7, 0.7, 0.04, 0.9)
                rb.cur["shade"] = 0.55; f.box(rb, u + s * rw * 0.45, dv + 0.06, fl + 1.7, 0.56, 0.02, 0.76)
        elif k < 0.75:                                                          # bookshelves
            f.box(B["wood"], u, dv + 0.2, fl + 1.2, rw * 0.6, 0.35, 2.2)
            for r in range(4):
                rb.cur["shade"] = 0.35 + 0.15 * (r % 2); f.box(rb, u, dv + 0.4, fl + 0.4 + r * 0.5, rw * 0.55, 0.02, 0.32)
        if lvl > 1.0 and rng.random() < 0.7:                                     # chandelier
            c = f.P(u, (dv - T) / 2 + 0.3, ch - 0.55)
            B["gilt"].cyl(c + Z * 0.3, 0.012, 0.6, seg=5)
            for a in range(8):
                t = 2 * math.pi * a / 8
                p = c + f.U * math.cos(t) * 0.38 + f.N * math.sin(t) * 0.38
                B["candle"].sphere(p + Z * 0.06, 0.035, seg=6, rings=4)
                B["gilt"].box((c + p) / 2, (0.4, 0.02, 0.02), (0, 0, f.rz + math.degrees(t)))
            B["candle"].sphere(c, 0.09, (1, 1, 1.4), seg=8, rings=5)
            B["crystal"].sphere(c - Z * 0.2, 0.12, (1, 1, 1.6), seg=8, rings=5)
            if near: LIGHTS.append((c - f.N * 0.2, 25, (1.0, 0.62, 0.3), 0.3, False))
        elif lvl > 0.3:                                                          # wall sconces / table lamp
            for s in (-1, 1): B["candle"].sphere(f.P(u + s * rw * 0.3, dv + 0.12, fl + 1.9), 0.05, (1, 1, 1.5), seg=6, rings=4)
            f.box(B["wood"], u, (dv - T) / 2 - 0.6, fl + 0.4, 0.9, 0.5, 0.8)
            B["shade_l"].cyl(f.P(u + 0.25, (dv - T) / 2 - 0.6, fl + 1.05), 0.16, 0.22, seg=10, r2=0.08)
        if rng.random() < (0.35 if lvl > 0.6 else 0.12):                         # a figure in the room (backlit silhouette)
            if near and len(SILH) < 14:
                SILH.append((f.P(u + rng.uniform(-0.4, 0.4), dv * rng.uniform(0.4, 0.65), fl), f.rz + 90 + rng.uniform(-60, 60)))
            else:
                silhouette(B["silh"], f, u + rng.uniform(-0.5, 0.5), dv * rng.uniform(0.45, 0.7), fl, rng)
        # curtains drawn to the sides (folded velvet, backlit by the room) + valance
        cb = B["curtain"]; cb.cur.update(lvl=lvl, rnd=rnd)
        gap = w * rng.uniform(0.25, 0.55)
        for s in (-1, 1):
            u0 = u + s * gap / 2; u1 = u + s * (w / 2 + 0.25)
            n = 7
            for k in range(n):
                a = u0 + (u1 - u0) * k / n; b = u0 + (u1 - u0) * (k + 1) / n
                vv = -T - 0.12 - (0.07 if k % 2 else 0.0); vv2 = -T - 0.12 - (0.0 if k % 2 else 0.07)
                cb.cur["shade"] = 0.55 if k % 2 else 1.0
                pa0 = f.P(a, vv, fl + 0.05); pb0 = f.P(b, vv2, fl + 0.05); pa1 = f.P(a, vv, ch - 0.1); pb1 = f.P(b, vv2, ch - 0.1)
                # tie-back pinch at 1 m: pull the inner edge outward
                cb.quad([pa0, pb0, pb1, pa1])
        cb.cur["shade"] = 0.8; f.box(cb, u, -T - 0.18, ch - 0.25, w + 0.6, 0.06, 0.32)
    return lvl


def silhouette(b, f, u, v, fl, rng):
    """distant room figure: head, torso, skirt/coat - reads as a dark backlit person through the glass"""
    s = rng.uniform(0.92, 1.05)
    f.box(b, u, v, fl + 1.05 * s, 0.42 * s, 0.22, 0.75 * s)
    b.sphere(f.P(u, v, fl + 1.62 * s), 0.11 * s, (1, 1, 1.15), seg=8, rings=5)
    f.box(b, u, v, fl + 0.4 * s, 0.36 * s if rng.random() < 0.5 else 0.6 * s, 0.24, 0.8 * s)
    for sd in (-1, 1): f.box(b, u + sd * 0.24 * s, v, fl + 1.0 * s, 0.09, 0.1, 0.62 * s)


# ------------------------------------------------------------------ shopfront
def shopfront(f, B, u0, L, z0, H, kind, name, rng, lac="lacquer", near=True):
    """lacquered timber shopfront filling a ground-floor bay: pilasters, fascia with gilt lettering, cornice,
    stall riser, two display windows with glazing bars, recessed door with fanlight; display interior (jewellery
    trays on velvet, glowing shadow lanterns or teacups/books), warm back wall, interior light."""
    lb = B[lac]; gl = B["gilt"]
    uc = u0 + L / 2
    f.box(lb, u0 + 0.2, 0.12, z0 + H / 2, 0.4, 0.24, H)                         # side pilasters
    f.box(lb, u0 + L - 0.2, 0.12, z0 + H / 2, 0.4, 0.24, H)
    for uu in (u0 + 0.2, u0 + L - 0.2):
        f.box(gl, uu, 0.25, z0 + H - 1.05, 0.46, 0.06, 0.08); f.box(lb, uu, 0.2, z0 + H - 0.9, 0.52, 0.34, 0.25)   # capitals
    f.box(lb, uc, 0.16, z0 + H - 0.55, L, 0.3, 0.8)                             # fascia
    f.box(gl, uc, 0.32, z0 + H - 0.17, L + 0.2, 0.18, 0.06); f.box(lb, uc, 0.3, z0 + H - 0.08, L + 0.3, 0.3, 0.16)  # cornice
    f.box(gl, uc, 0.315, z0 + H - 0.93, L - 0.6, 0.02, 0.035); f.box(gl, uc, 0.315, z0 + H - 0.2, L - 0.6, 0.02, 0.035)
    TEXTS.append((name, f.P(uc, 0.33, z0 + H - 0.58), (R(90), 0, R(f.rz)), min(0.42, (L - 1.2) / max(4, len(name)) * 1.45), "sign"))
    f.box(lb, uc, 0.06, z0 + 0.3, L - 0.8, 0.14, 0.6)                           # stall riser
    f.box(gl, uc, 0.14, z0 + 0.62, L - 0.7, 0.05, 0.05)
    dw = 1.2; wh = H - 1.0 - 0.62
    # door in the middle, windows either side
    segs = [(u0 + 0.4, uc - dw / 2), (uc + dw / 2, u0 + L - 0.4)]
    sb = B["shopin"]; sb.cur.update(lvl=1.0, rnd=rng.choice((0.1, 0.2, 0.4, 0.45)), shade=1.0)
    for (a, b) in segs:
        cu = (a + b) / 2; ww = b - a
        f.box(lb, a, 0.0, z0 + 0.62 + wh / 2, 0.1, 0.12, wh); f.box(lb, b, 0.0, z0 + 0.62 + wh / 2, 0.1, 0.12, wh)
        f.box(lb, cu, 0.0, z0 + 0.62 + wh * 0.8, ww, 0.1, 0.06)                 # transom
        for k in range(1, 3): f.box(lb, a + ww * k / 3, -0.01, z0 + 0.62 + wh * 0.8 + 0.25, 0.04, 0.06, wh * 0.2)
        g = B["glass"]; g.cur["lvl"] = 1.5; f.box(g, cu, -0.04, z0 + 0.62 + wh / 2, ww, 0.01, wh)
        # display: velvet stepped deck, trays, busts, lanterns
        f.box(B["velvet"], cu, -0.6, z0 + 0.7, ww, 1.0, 0.16)
        f.box(B["velvet"], cu, -0.95, z0 + 0.95, ww, 0.5, 0.5)
        f.box(B["velvet"], cu, -1.3, z0 + 1.35, ww, 0.4, 1.3)
        if kind in ("jewel", "gold"):
            for k in range(int(ww / 0.45)):
                uu = a + 0.25 + k * 0.45
                f.box(gl, uu, -0.55, z0 + 0.8, 0.3, 0.22, 0.03)
                for j in range(3): B["glint"].sphere(f.P(uu - 0.09 + j * 0.09, -0.55, z0 + 0.83), 0.018, seg=5, rings=3)
                if k % 2 == 0:                                                  # bust with necklace
                    B["velvet_k"].cyl(f.P(uu, -0.95, z0 + 1.38), 0.05, 0.35, seg=8)
                    B["velvet_k"].sphere(f.P(uu, -0.95, z0 + 1.6), 0.12, (1.3, 0.8, 0.9), seg=10, rings=6)
                    for j in range(7):
                        t = math.pi * (0.15 + 0.7 * j / 6)
                        B["glint"].sphere(f.P(uu + math.cos(t) * 0.11, -0.86, z0 + 1.62 - math.sin(t) * 0.08), 0.014, seg=5, rings=3)
        if kind in ("lantern", "jewel"):
            n = int(ww / (0.55 if kind == "lantern" else 1.1))
            for k in range(n):
                uu = a + ww * (k + 0.5) / n; zz = z0 + (1.05 if k % 2 else 1.75 if kind == "lantern" else 1.05)
                m = f.mtx(uu, -0.95 if k % 2 else -1.3, zz)
                hgt = 0.42 if kind == "lantern" else 0.36
                B["stormglow"].lathe(m, [(0.0, 0.0), (0.09, 0.01), (0.11, hgt * 0.4), (0.09, hgt * 0.85), (0.0, hgt * 0.9)], 10)
                B["bronze"].lathe(m, [(0.0, -0.05), (0.1, -0.04), (0.12, 0.0), (0.06, 0.02)], 10)
                B["bronze"].lathe(m, [(0.08, hgt * 0.86), (0.11, hgt * 0.9), (0.07, hgt * 1.05), (0.0, hgt * 1.15)], 10)
                B["silh"].box(m @ Vector((0, 0, hgt * 0.42)), (0.05, 0.05, hgt * 0.55), (0, 0, f.rz))
        if kind == "cafe":
            for k in range(int(ww / 0.4)):
                B["glint"].cyl(f.P(a + 0.2 + k * 0.4, -0.6, z0 + 0.86), 0.05, 0.1, seg=8)
        rbk = -1.6
        sb.cur["shade"] = 1.0; f.box(sb, cu, rbk, z0 + 0.62 + wh / 2, ww + 0.2, 0.04, wh + 0.6)
        sb.cur["shade"] = 0.7; f.box(sb, cu, rbk / 2, z0 + 0.62 + wh + 0.3, ww + 0.2, -rbk, 0.04)
    # door: panelled, glazed upper, fanlight, brass handle, step
    f.box(lb, uc - dw / 2, 0.0, z0 + (H - 1.0) / 2, 0.12, 0.14, H - 1.0); f.box(lb, uc + dw / 2, 0.0, z0 + (H - 1.0) / 2, 0.12, 0.14, H - 1.0)
    f.box(lb, uc, -0.5, z0 + 1.15, dw - 0.1, 0.08, 2.3)
    g = B["glass"]; g.cur["lvl"] = 1.2; f.box(g, uc, -0.44, z0 + 1.6, dw - 0.4, 0.01, 1.0)
    f.box(g, uc, -0.1, z0 + 2.75, dw - 0.15, 0.01, H - 1.0 - 2.5)
    sb.cur["shade"] = 0.9; f.box(sb, uc, -1.6, z0 + 1.4, dw, 0.04, 2.8)
    B["glint"].sphere(f.P(uc + 0.35, -0.42, z0 + 1.1), 0.035, seg=6, rings=4)
    f.box(B["trim"], uc, 0.2, z0 + 0.08, dw + 0.4, 0.5, 0.16)
    if near:
        LIGHTS.append((f.P(uc - L * 0.25, -0.9, z0 + 2.2), 70, (1.0, 0.62, 0.32), 0.5, False))
        LIGHTS.append((f.P(uc + L * 0.25, -0.9, z0 + 2.2), 70, (1.0, 0.62, 0.32), 0.5, False))
    if rng.random() < 0.5:                                                      # striped awning
        aw = B["awn_a"]; ab = B["awn_b"]
        n = int(L / 0.4)
        for k in range(n):
            uu = u0 + 0.2 + (k + 0.5) * (L - 0.4) / n
            f.box(aw if k % 2 else ab, uu, 0.95, z0 + H - 1.25, (L - 0.4) / n + 0.005, 1.7, 0.04, tilt=24)
            f.box(aw if k % 2 else ab, uu, 1.72, z0 + H - 1.72, (L - 0.4) / n + 0.005, 0.03, 0.28)
        f.box(B["bronze"], uc, 1.75, z0 + H - 1.58, L - 0.3, 0.04, 0.04)


# ------------------------------------------------------------------ whole building
def building(B, f, L, floors, rng, kind="shop", shopname=None, palette=None, near=True, roof="mansard", gfH=5.2,
             depth=14.0, balcony="stone", rooms=True):
    """neoclassical town house / block of length L along U.  floors = upper floors above the ground floor."""
    wall, trim, frame = palette or rng.choice(PALETTES)
    wb = B[wall]; tb = B[trim]
    T = 0.42
    bay = L / max(1, round(L / rng.uniform(2.7, 3.2))); nb = int(round(L / bay))
    fh = [gfH] + [4.3] + [3.9] * max(0, floors - 2) + ([3.5] if floors > 2 else [])
    fh = fh[:floors + 1]
    zs = [0.0]
    for h in fh: zs.append(zs[-1] + h)
    Ht = zs[-1]
    # body behind the facade (only the street face is seen)
    f.box(B["body"], L / 2, -T - 3.6 - depth / 2, Ht / 2, L, depth, Ht)
    # ---- ground floor: rusticated piers + shopfronts / arched door
    gz = gfH
    for k in range(nb):
        u0 = k * bay
        f.box(B["rustic"], u0 + 0.35, 0.05, gz / 2, 0.7, 0.3, gz)                 # rusticated pier
        for r in range(int(gz / 0.55)):
            f.box(B["rustic"], u0 + 0.35, 0.22, 0.28 + r * 0.55, 0.74, 0.06, 0.47)
    f.box(B["rustic"], L - 0.35, 0.05, gz / 2, 0.7, 0.3, gz)
    f.box(tb, L / 2, 0.2, gz - 0.2, L, 0.45, 0.4)                                 # ground-floor cornice
    f.box(tb, L / 2, 0.3, gz + 0.02, L + 0.1, 0.6, 0.1)
    f.box(B["rustic"], L / 2, 0.15, 0.2, L, 0.35, 0.4)                            # plinth
    if kind == "shop":
        k = 0
        while k < nb:
            span = min(nb - k, rng.choice((1, 2, 2)))
            if k == nb // 2 and nb > 2:                                           # carriage door / entrance
                u = k * bay + 0.35 + bay / 2; dw_ = bay - 1.5
                window(f, B, u, 0.0, dw_, gz - 1.1, frame="lacquer", trim=trim, hood="key", rng=rng, door=True, lvl=0.6,
                       room=rooms, near=near)
                f.box(B["rustic"], u, -T / 2, gz - 0.55, bay - 0.7, T, 1.1)
                for s_ in (-1, 1): f.box(B["rustic"], u + s_ * (dw_ / 2 + 0.2), -T / 2, (gz - 1.1) / 2, 0.4, T, gz - 1.1)
                k += 1; continue
            u0 = k * bay + 0.7; Ls = span * bay - 0.7
            f.box(wb, u0 + Ls / 2, -T - 1.8, gz / 2, Ls, 0.1, gz)
            shopfront(f, B, u0, Ls, 0.0, gz - 0.42, rng.choice(("jewel", "jewel", "lantern", "gold", "cafe")) if not shopname else shopname[1],
                      shopname[0] if shopname and k == 0 else rng.choice(SHOPNAMES), rng, lac=rng.choice(("lacquer", "oxblood", "lacquer_k")), near=near)
            k += span
    elif kind == "arcade":   # arched windows ground floor (plaza blocks)
        for k in range(nb):
            u = k * bay + 0.35 + bay / 2; aw_ = bay - 1.5
            window(f, B, u, 0.9, aw_, gz - 2.2, frame=frame, trim=trim, hood="key", rng=rng, room=rooms, near=near)
            f.box(B["rustic"], u, -T / 2, 0.45, bay - 0.7, T, 0.9); f.box(B["rustic"], u, -T / 2, gz - 0.65, bay - 0.7, T, 1.3)
            for s_ in (-1, 1): f.box(B["rustic"], u + s_ * (aw_ / 2 + 0.2), -T / 2, gz / 2, 0.4, T, gz)
    # ---- upper floors
    for fl in range(1, floors + 1):
        z0, z1 = zs[fl], zs[fl + 1]; h = z1 - z0
        wh = h * (0.62 if fl == 1 else 0.55); ww = min(1.35, bay * 0.45)
        sill = z0 + (0.15 if fl == 1 else 0.85)
        if fl == 1: wh = h - 1.0
        hood = "pediment" if fl == 1 else ("cornice" if fl == 2 else ("segment" if fl == 3 else "key"))
        # wall pieces around the openings (real reveals)
        f.box(wb, L / 2, -T / 2, (z0 + sill) / 2, L, T, sill - z0)
        f.box(wb, L / 2, -T / 2, (sill + wh + z1) / 2, L, T, z1 - sill - wh)
        for k in range(nb + 1):
            a = 0.0 if k == 0 else (k - 0.5) * bay + ww / 2; b_ = L if k == nb else (k + 0.5) * bay - ww / 2
            f.box(wb, (a + b_) / 2, -T / 2, sill + wh / 2, b_ - a, T, wh)
        for k in range(nb):
            u = (k + 0.5) * bay
            door = fl == 1 and balcony == "stone" and (k % 2 == 1 or nb <= 3)
            window(f, B, u, sill, ww, wh, frame=frame, trim=trim, hood=hood, rng=rng, door=door, room=rooms,
                   near=near and fl <= 2, shutters=(fl >= 3 and rng.random() < 0.5))
            if door:                                                              # balustraded stone balcony
                f.box(tb, u, 0.5, z0 + 0.12, ww + 1.0, 1.1, 0.22)
                for s in (-1, 1):
                    f.box(tb, u + s * (ww / 2 + 0.2), 0.35, z0 - 0.25, 0.22, 0.8, 0.5)
                nbal = int((ww + 0.8) / 0.2)
                for j in range(nbal):
                    uu = u - (ww + 0.8) / 2 + (j + 0.5) * (ww + 0.8) / nbal
                    tb.lathe(f.mtx(uu, 0.95, z0 + 0.23), [(0.05, 0.0), (0.035, 0.08), (0.065, 0.3), (0.03, 0.62), (0.05, 0.7)], 8)
                f.box(tb, u, 0.95, z0 + 0.98, ww + 1.0, 0.24, 0.1)
                for s in (-1, 1): f.box(tb, u + s * (ww / 2 + 0.42), 0.95, z0 + 0.6, 0.18, 0.2, 0.8)
            elif fl in (2, 3) and rng.random() < 0.35:                            # little iron balcony
                f.box(B["iron"], u, 0.3, sill - 0.05, ww + 0.5, 0.55, 0.06)
                for j in range(9):
                    f.box(B["iron"], u - (ww + 0.4) / 2 + j * (ww + 0.4) / 8, 0.55, sill + 0.4, 0.025, 0.025, 0.85)
                f.box(B["iron"], u, 0.55, sill + 0.85, ww + 0.5, 0.04, 0.04)
                for s in (-1, 1):
                    f.box(B["iron"], u + s * 0.15, 0.55, sill + 0.45, 0.25, 0.02, 0.25, tilt=0)
        # pilasters (giant order across floors 1-2) and string courses
        if fl in (1, 2):
            for k in range(nb + 1):
                u = k * bay
                f.box(tb, u, 0.1, (z0 + z1) / 2, 0.45, 0.2, h)
                if fl == 2:
                    f.box(tb, u, 0.16, z1 - 0.22, 0.62, 0.3, 0.16); f.box(tb, u, 0.14, z1 - 0.4, 0.52, 0.26, 0.2)
                else:
                    f.box(tb, u, 0.15, z0 + 0.15, 0.6, 0.28, 0.3)
        f.box(tb, L / 2, 0.12, z1 - 0.1, L + 0.1, 0.26, 0.22)                     # string course
    # ---- main cornice: frieze, dentils, modillions, corona, cymatium
    f.box(tb, L / 2, 0.08, Ht + 0.3, L + 0.1, 0.18, 0.6)
    for k in range(int(L / 0.22)):
        f.box(tb, 0.11 + k * 0.22, 0.25, Ht + 0.66, 0.1, 0.16, 0.12)
    for k in range(int(L / 0.7)):
        f.box(tb, 0.35 + k * 0.7, 0.42, Ht + 0.82, 0.18, 0.62, 0.2)
    f.box(tb, L / 2, 0.45, Ht + 1.0, L + 0.5, 0.95, 0.18); f.box(tb, L / 2, 0.5, Ht + 1.14, L + 0.6, 1.0, 0.1)
    # quoins
    for uu in (0.25, L - 0.25):
        for r in range(int((Ht - gz) / 0.6)):
            f.box(tb, uu, 0.04, gz + 0.3 + r * 0.6, 0.55 if r % 2 else 0.85, 0.12, 0.5)
    top = Ht + 1.2
    if roof == "mansard":
        f.box(B["copper"], L / 2, -0.75, top + 1.5, L, 0.4, 3.3, tilt=-22)
        f.box(B["copper"], L / 2, -1.5, top + 0.4, L, 3.0, 0.8)
        f.box(B["slate"], L / 2, -4.5, top + 3.4, L, 5.0, 0.6)
        for k in range(nb):                                                       # dormers
            u = (k + 0.5) * bay
            f.box(B["copper"], u, -0.25, top + 1.4, 1.1, 1.2, 1.9)
            window(f, B, u, top + 0.9, 0.7, 1.1, frame=frame, trim="copper", hood=None, rng=rng, T=0.35, room=rooms, deep=1.6)
            for s in (-1, 1):
                m = f.mtx(u + s * 0.32, 0.25, top + 2.45) @ Matrix.Rotation(R(-s * 30), 4, "Y")
                B["copper"].boxm(m @ Matrix.Diagonal((0.8, 0.5, 0.1, 1)))
        for k in range(max(1, nb // 2)):                                         # chimney stacks
            u = rng.uniform(1, L - 1)
            f.box(B["brick"], u, -4.0, top + 4.6, 0.9, 0.6, 2.4); f.box(tb, u, -4.0, top + 5.85, 1.05, 0.75, 0.15)
            for j in range(3): B["terracotta"].cyl(f.P(u - 0.25 + j * 0.25, -4.0, top + 6.1), 0.07, 0.4, seg=8)
    else:   # attic balustrade with urns
        f.box(tb, L / 2, 0.2, top + 0.15, L, 0.5, 0.3)
        for j in range(int(L / 0.24)):
            tb.lathe(f.mtx(0.12 + j * 0.24, 0.25, top + 0.3), [(0.06, 0.0), (0.04, 0.08), (0.075, 0.3), (0.035, 0.6), (0.06, 0.68)], 8)
        f.box(tb, L / 2, 0.25, top + 1.05, L, 0.36, 0.14)
        for j in range(int(L / bay) + 1):
            u = j * bay
            f.box(tb, u, 0.25, top + 0.6, 0.4, 0.4, 0.9)
            tb.lathe(f.mtx(u, 0.25, top + 1.1), [(0.0, 0.0), (0.12, 0.02), (0.2, 0.25), (0.14, 0.45), (0.08, 0.5), (0.1, 0.58), (0.0, 0.6)], 10)
        f.box(B["slate"], L / 2, -4.0, top + 1.5, L - 1, 6.0, 3.0)
    return Ht


SHOPNAMES = ["ORFEVRE", "BIJOUX", "MAISON VERT", "AUREL & FILS", "LANTERNS", "HORLOGER", "PARFUMS", "GALERIE", "ATELIER",
             "SALON DE THE", "DORMANT & CO", "COUTURE", "LIBRAIRIE", "CHOCOLAT"]
