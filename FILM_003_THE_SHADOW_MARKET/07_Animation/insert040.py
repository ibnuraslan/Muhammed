"""Shot 040 (HAND INSERT 1) props + hands, rebuilt.

The final rigs have mitten hands (single hand bone, fused fingers) that read as a flat orange blob in a macro insert.
For this insert the rig's own hand skin is masked out at the wrist and replaced by a jointed, skin-toned 5-finger hand
(palm + 3 phalanges per finger + thumb + nails) that rides Elias's rig wrist every frame, so arm/sleeve/wrist stay the
character rig's and only the fingers are new.

The scrap bird is modelled (tin can with a printed paper label, rolled rims, cap head, beak, rivet eyes, paper tail fan,
twisted wire collar) and its wings are folded printed paper with thickness. Paper textures are generated procedurally
(numpy -> bpy image), so nothing has to be downloaded.
"""
import math, random
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix, Quaternion, Euler

R = math.radians


# ------------------------------------------------------------------ textures
def _img(name, arr):
    h, w, _ = arr.shape
    im = bpy.data.images.new(name, w, h, alpha=True)
    rgba = np.ones((h, w, 4), np.float32); rgba[..., :3] = np.clip(arr, 0, 1)
    im.pixels.foreach_set(rgba[::-1].ravel())     # bpy images are bottom-up
    im.pack()
    return im


def _noise(h, w, rng, scale=8):
    """cheap value noise (bilinear upsampled random grid), 0..1"""
    g = rng.random((h // scale + 2, w // scale + 2)).astype(np.float32)
    ys = np.linspace(0, g.shape[0] - 1.001, h); xs = np.linspace(0, g.shape[1] - 1.001, w)
    y0 = ys.astype(int); x0 = xs.astype(int); fy = (ys - y0)[:, None]; fx = (xs - x0)[None, :]
    a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
    return a * (1 - fx) * (1 - fy) + b * fx * (1 - fy) + c * (1 - fx) * fy + d * fx * fy


def _paper_base(h, w, rng, col=(0.86, 0.80, 0.64)):
    n = 0.55 * _noise(h, w, rng, 64) + 0.3 * _noise(h, w, rng, 12) + 0.15 * rng.random((h, w))
    arr = np.ones((h, w, 3), np.float32) * np.array(col, np.float32)
    arr *= (0.88 + 0.16 * n)[..., None]
    # tea stains / foxing
    st = _noise(h, w, rng, 96)
    arr *= (1 - 0.18 * np.clip((st - 0.62) * 4, 0, 1))[..., None] * np.array((1.0, 0.96, 0.88))
    # fibres
    for _ in range(int(h * w / 900)):
        y, x = rng.integers(0, h), rng.integers(0, w); L = rng.integers(4, 14); dy = rng.choice((-1, 0, 1))
        for k in range(L):
            yy, xx = min(h - 1, max(0, y + (k * dy) // 3)), min(w - 1, x + k)
            arr[yy, xx] *= 0.93
    return arr


def _print_text(arr, rng, x0, y0, x1, y1, line=9, ink=(0.12, 0.10, 0.09), gap=4, cols=1):
    """rows of 'words' (ink blocks with letter gaps) — reads as printed text at film scale"""
    cw = (x1 - x0) // cols
    for c in range(cols):
        cx0 = x0 + c * cw + (6 if c else 0); cx1 = x0 + (c + 1) * cw - 6
        y = y0
        while y + line < y1:
            x = cx0
            while x < cx1 - 6:
                wl = int(rng.integers(8, 36))
                if x + wl > cx1: break
                for lx in range(x, x + wl, 4):          # letters
                    lh = int(rng.integers(line // 2, line - 2))
                    arr[y + (line - lh): y + line - 1, lx: lx + 3] = ink
                x += wl + gap + int(rng.integers(0, 3))
            y += line + 3
    return arr


def tex_newsprint(seed=1, w=512, h=512):
    rng = np.random.default_rng(seed)
    a = _paper_base(h, w, rng)
    a[18:44, 20:w - 20] = (0.14, 0.11, 0.10)                        # masthead bar
    _print_text(a, rng, 30, 22, w - 30, 40, line=14, ink=(0.86, 0.80, 0.64))
    a[50:53, 20:w - 20] = (0.2, 0.17, 0.15)
    _print_text(a, rng, 20, 62, w - 20, h - 20, line=8, cols=3)
    # an engraving block (cross-hatched picture)
    yy, xx = np.mgrid[0:150, 0:150]
    hatch = ((xx + yy) % 6 < 2) | (((xx - yy) % 7 < 2) & (_noise(150, 150, rng, 30) > 0.45))
    a[200:350, 180:330][hatch] = (0.16, 0.13, 0.11)
    return _img(f"Tex_Newsprint{seed}", a)


def tex_label(seed=3, w=1024, h=256):
    """tin-can label: red band, cream panel with a fish stamp + brand text, gold pinstripes, scuffs"""
    rng = np.random.default_rng(seed)
    a = _paper_base(h, w, rng, (0.88, 0.82, 0.66))
    red = np.array((0.62, 0.12, 0.08)); gold = np.array((0.78, 0.6, 0.22)); teal = np.array((0.15, 0.36, 0.38))
    a[:48] = red; a[-48:] = red
    a[48:54] = gold; a[-54:-48] = gold
    for cx in (w // 4, 3 * w // 4):                                  # two panels around the can
        yy, xx = np.mgrid[0:h, 0:w]
        fish = ((xx - cx) / 120.0) ** 2 + ((yy - h / 2) / 38.0) ** 2 < 1
        tail = (xx > cx + 105) & (xx < cx + 160) & (np.abs(yy - h / 2) < (xx - cx - 105) * 0.8)
        a[fish | tail] = teal
        eye = ((xx - cx + 80) ** 2 + (yy - h / 2 + 8) ** 2) < 49
        a[eye] = (0.9, 0.85, 0.7)
        for k in range(-3, 4):                                       # scale marks
            a[(np.abs(xx - cx - 20 * k) < 2) & fish] = teal * 0.6
        _print_text(a, rng, cx - 170, 62, cx + 170, 84, line=16, ink=red * 0.9)
        _print_text(a, rng, cx - 120, h - 84, cx + 120, h - 62, line=10)
    _print_text(a, rng, 20, 8, w - 20, 40, line=18, ink=(0.95, 0.88, 0.6))
    scuff = _noise(h, w, rng, 20) > 0.78
    a[scuff] = a[scuff] * 0.6 + np.array((0.7, 0.68, 0.62)) * 0.4
    return _img("Tex_CanLabel", a)


def tex_card(seed=5, w=256, h=384):
    """worn playing card (back: lattice; used for the tail fan / bench scraps)"""
    rng = np.random.default_rng(seed)
    a = _paper_base(h, w, rng, (0.92, 0.89, 0.8))
    yy, xx = np.mgrid[0:h, 0:w]
    inner = (xx > 14) & (xx < w - 14) & (yy > 14) & (yy < h - 14)
    lat = (((xx + yy) % 18 < 3) | ((xx - yy) % 18 < 3)) & inner
    a[inner] = (0.55, 0.14, 0.12)
    a[lat] = (0.9, 0.84, 0.72)
    border = inner & ~((xx > 20) & (xx < w - 20) & (yy > 20) & (yy < h - 20))
    a[border] = (0.9, 0.84, 0.72)
    wear = _noise(h, w, rng, 16) > 0.7
    a[wear & inner] = a[wear & inner] * 0.5 + 0.45
    return _img(f"Tex_Card{seed}", a)


def tex_tin(seed=7, w=512, h=512):
    rng = np.random.default_rng(seed)
    n = _noise(h, w, rng, 40); n2 = _noise(h, w, rng, 10)
    a = np.ones((h, w, 3), np.float32) * np.array((0.62, 0.62, 0.6))
    a *= (0.85 + 0.2 * n2)[..., None]
    rust = np.clip((n - 0.6) * 4, 0, 1)[..., None]
    a = a * (1 - rust) + np.array((0.42, 0.2, 0.08)) * rust
    a[::24] *= 0.8                                                   # rolled ribs
    return _img("Tex_Tin", a)


# ------------------------------------------------------------------ materials
def mat_image(name, img, rough=0.75, metal=0.0, bump=0.15, sheen=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img; t.interpolation = "Cubic"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if bump:
        bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = bump; bm.inputs["Distance"].default_value = 0.0005
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 900; nz.inputs["Detail"].default_value = 4
        nt.links.new(nz.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    try: b.inputs["Sheen Weight"].default_value = sheen
    except Exception: pass
    return m


def mat_skin():
    m = bpy.data.materials.new("ElHandSkin"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    # child skin, cold-flushed knuckles: base + noise mottling
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 260; nz.inputs["Detail"].default_value = 6
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.50, 0.24, 0.15, 1); ramp.color_ramp.elements[1].color = (0.64, 0.33, 0.22, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs[0]); nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.45
    for k, v in (("Subsurface Weight", 0.35), ("Subsurface Scale", 0.004)):
        try: b.inputs[k].default_value = v
        except Exception: pass
    try: b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
    except Exception: pass
    bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = 0.12; bm.inputs["Distance"].default_value = 0.0003
    nz2 = nt.nodes.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 1800
    nt.links.new(nz2.outputs["Fac"], bm.inputs["Height"]); nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    return m


def mat_plain(name, col, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    return m


# ------------------------------------------------------------------ mesh helpers
def _obj(name, bm, mat, coll, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if mat: me.materials.append(mat)
    for p in me.polygons: p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); coll.objects.link(o)
    return o


def ellipsoid(name, r, ly, mat, coll, offset=(0, 0, 0), seg=18, flat=1.0, taper=1.0, pad=0.0):
    """finger segment: soft capsule from y=0 to y=ly (pivot at the joint), radius r tapering to r*taper, z squashed by
    flat; pad>0 fattens the palm side (fleshy pads) so the finger is not a mechanical tube"""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(8, seg // 2), radius=1.0)
    for v in bm.verts:
        rho = math.hypot(v.co.x, v.co.z)
        if rho > 1e-6:   # capsule profile: full radius along the length, round only at the very ends
            tgt = (max(0.0, 1.0 - abs(v.co.y) ** 3)) ** (1.0 / 3.0)
            v.co.x *= tgt / rho; v.co.z *= tgt / rho
        u = (v.co.y + 1) * 0.5
        k = 1.0 + (taper - 1.0) * u
        zz = v.co.z * flat * (1.0 + pad * max(0.0, -v.co.z) * math.sin(math.pi * u))
        v.co = Vector((v.co.x * r * k, u * (ly + r * 0.9) - r * 0.45, zz * r * k)) + Vector(offset)
    return _obj(name, bm, mat, coll)


# ------------------------------------------------------------------ the hand
# proportions for a 1.1 m child (metres); hand frame: wrist at origin, +Y toward fingertips, +Z = back of hand,
# thumb on the -X side for the RIGHT hand (palm down), mirrored for the left.
FINGERS = [  # name, knuckle x (thumb side negative for R), knuckle y, radius, segment lengths
    ("index", -0.0170, 0.058, 0.0084, (0.022, 0.015, 0.012)),
    ("middle", -0.0056, 0.060, 0.0087, (0.024, 0.016, 0.013)),
    ("ring", 0.0058, 0.058, 0.0082, (0.022, 0.015, 0.012)),
    ("pinky", 0.0165, 0.053, 0.0072, (0.017, 0.012, 0.011)),
]


class Hand:
    def __init__(self, side, coll, skin, nail, scale=1.0):
        self.side = side
        self.root = bpy.data.objects.new(f"ElHand_{side}", None); coll.objects.link(self.root)
        self.root.rotation_mode = "QUATERNION"; self.root.empty_display_size = 0.02
        # palm: rounded box, slightly cupped, thicker at the heel
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            x, y, z = v.co
            v.co = Vector((x * 0.048, (y + 0.5) * 0.062 - 0.002, z * (0.020 - 0.004 * (y + 0.5))))
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
        for v in bm.verts:   # taper to the wrist, dome the back, cup the palm
            u = max(0.0, min(1.0, v.co.y / 0.06))
            v.co.x *= 0.72 + 0.28 * u
            dome = max(0.0, 1 - (v.co.x / 0.024) ** 2)
            v.co.z += (0.004 * dome) if v.co.z > 0 else (0.002 * dome)
        self.palm = _obj(f"ElPalm_{side}", bm, skin, coll)
        sub = self.palm.modifiers.new("sub", "SUBSURF"); sub.levels = 2; sub.render_levels = 2
        self.palm.parent = self.root
        # wrist stub so the sleeve cuff overlaps skin, never a gap
        self.wrist = ellipsoid(f"ElWrist_{side}", 0.016, 0.045, skin, coll, offset=(0, -0.035, 0), flat=0.75)
        self.wrist.parent = self.root
        self.segs = {}
        for (nm, kx, ky, r, lens) in FINGERS:     # knuckle bumps on the back of the hand
            kb = ellipsoid(f"ElKnuckle_{side}_{nm}", r * 0.8, 0.008, skin, coll, offset=(kx if side == "R" else -kx, ky - 0.010, 0.004), flat=0.45)
            kb.parent = self.root
        for (nm, kx, ky, r, lens) in FINGERS:
            par = self.root; chain = []
            for i, L in enumerate(lens):
                rr = r * (1.0 - 0.09 * i)
                tp = (0.93, 0.92, 0.72)[i]
                o = ellipsoid(f"ElF_{side}_{nm}{i}", rr, L, skin, coll, flat=0.88, taper=tp, pad=0.25)
                o.parent = par; o.rotation_mode = "XYZ"
                o.location = (kx if side == "R" else -kx, ky, 0.002) if i == 0 else (0, lens[i - 1], 0)
                if i == 2:
                    n_ = ellipsoid(f"ElNail_{side}_{nm}", rr * 0.6, L * 0.55, nail, coll, offset=(0, L * 0.33, rr * 0.58), flat=0.22, taper=0.85)
                    n_.parent = o
                chain.append(o); par = o
            self.segs[nm] = chain
        # thumb: metacarpal from the heel of the palm, angled out and under
        tx = -0.021 if side == "R" else 0.021
        par = self.root; chain = []
        for i, (L, r) in enumerate(((0.026, 0.0085), (0.018, 0.0075), (0.015, 0.007))):
            o = ellipsoid(f"ElF_{side}_thumb{i}", r * 1.12, L, skin, coll, flat=0.88, taper=(0.95, 0.9, 0.74)[i], pad=0.25)
            o.parent = par; o.rotation_mode = "XYZ"
            o.location = (tx, 0.014, -0.004) if i == 0 else (0, (0.026, 0.018)[i - 1], 0)
            if i == 2:
                n_ = ellipsoid(f"ElNail_{side}_thumb", r * 0.72, L * 0.6, nail, coll, offset=(0, L * 0.3, r * 0.6), flat=0.3)
                n_.parent = o
            chain.append(o); par = o
        self.segs["thumb"] = chain
        # fleshy thenar pad at the thumb root on the palm side
        pad_ = ellipsoid(f"ElThenar_{side}", 0.012, 0.028, skin, coll, offset=(tx * 0.62, 0.008, -0.006), flat=0.75)
        pad_.parent = self.root
        self.ts = -1 if side == "R" else 1        # thumb splay direction (x)
        self.scale = scale
        self.root.scale = (scale, scale, scale)
        self.all = [self.root, self.palm, self.wrist] + [o for c in self.segs.values() for o in c]

    def pose(self, curl, thumb=(30, 20, 15), splay=6.0, thumb_opp=45.0):
        """curl: dict finger -> (deg, deg, deg) flexion per joint (positive = toward the palm)"""
        sp = {"index": -1.0, "middle": -0.3, "ring": 0.4, "pinky": 1.0}
        for nm, chain in self.segs.items():
            if nm == "thumb": continue
            c = curl.get(nm, (10, 10, 5))
            var = {"index": (-3, -2, 0), "middle": (0, 1, 2), "ring": (4, 4, 3), "pinky": (8, 7, 5)}[nm]
            c = (c[0] + var[0], c[1] + var[1], max(c[2], 0.62 * c[1]) + var[2])
            for i, o in enumerate(chain):
                z = R(splay * sp[nm] * (1 if self.side == "L" else -1)) if i == 0 else 0
                o.rotation_euler = (-R(c[i]), 0, z)
        a, b, c = thumb
        t0 = self.segs["thumb"][0]
        # out to the side, rolled under the palm (opposition), then flex
        t0.rotation_euler = Euler((-R(15 + 0.4 * a), R(thumb_opp) * (-self.ts), R(38) * self.ts))
        self.segs["thumb"][1].rotation_euler = (-R(b), 0, 0)
        self.segs["thumb"][2].rotation_euler = (-R(c), 0, 0)

    def key(self, f):
        for o in self.all:
            if o is self.root:
                o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
            elif o.rotation_mode == "XYZ" and o.parent is not None and o.name.startswith("ElF_"):
                o.keyframe_insert("rotation_euler", frame=f)

    def place(self, wrist_w, fwd_w, dorsal_w):
        y = Vector(fwd_w).normalized()
        z = (Vector(dorsal_w) - Vector(dorsal_w).dot(y) * y).normalized()
        x = y.cross(z)
        m = Matrix((x, y, z)).transposed()
        self.root.location = wrist_w
        self.root.rotation_quaternion = m.to_quaternion()

    def tip(self, finger, which=2):
        """world position of a fingertip (call after view_layer.update)"""
        o = self.segs[finger][which]
        L = 0.011 if finger != "thumb" else 0.015
        return o.matrix_world @ Vector((0, L * 0.9, 0))


def mask_rig_hands(R_, sides=("L", "R"), cut=0.010):
    """hide the rig's mitten hand skin past the wrist (rest pose), so the jointed hand takes over"""
    mesh = R_.mesh
    for s in sides:
        hb = R_.ob.data.bones[f"hand.{s}"]
        h0 = hb.head_local; d = (hb.tail_local - hb.head_local).normalized()
        g = mesh.vertex_groups.get(f"hand.{s}")
        if g is None: continue
        gi = g.index
        cutg = mesh.vertex_groups.get("_handcut") or mesh.vertex_groups.new(name="_handcut")
        # rest coords: mesh is parented to the rig with identity-ish inverse; use mesh-space coords in armature space
        mw = R_.ob.matrix_world.inverted() @ mesh.matrix_world
        ids = []
        for v in mesh.data.vertices:
            w = 0.0
            for gg in v.groups:
                if gg.group == gi: w = gg.weight
            if w > 0.25 and (mw @ v.co - h0).dot(d) > cut:
                ids.append(v.index)
        cutg.add(ids, 1.0, "REPLACE")
        print("masked", s, len(ids))
    if not any(m.type == "MASK" for m in mesh.modifiers):
        mk = mesh.modifiers.new("handcut", "MASK"); mk.vertex_group = "_handcut"; mk.invert_vertex_group = True


# ------------------------------------------------------------------ the bird
def build_bird(coll):
    """returns dict: body (parent of can/head/beak/eyes/tail/wire collar), wingL, wingR, wire_tail, mats"""
    tin = mat_image("BirdTin", tex_tin(), rough=0.35, metal=0.85, bump=0.3)
    label = mat_image("BirdLabel", tex_label(), rough=0.7, bump=0.2)
    paper = mat_image("BirdWingPaper", tex_newsprint(1), rough=0.8, bump=0.35, sheen=0.2)
    card = mat_image("BirdCard", tex_card(5), rough=0.6, bump=0.2)
    wire = mat_plain("BirdWire", (0.45, 0.32, 0.22), 0.35, 0.9)
    dark = mat_plain("BirdRivet", (0.05, 0.045, 0.04), 0.3, 0.6)
    # can: axis +Z (head end at +Z); r 0.023, length 0.064 (scaled-down sardine/bean tin)
    r, L = 0.023, 0.064
    body = bpy.data.objects.new("Bird_root", None); coll.objects.link(body); body.empty_display_size = 0.03
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=r, radius2=r, depth=L)
    can = _obj("Bird_can", bm, tin, coll); can.parent = body
    # label: slightly larger open cylinder with UVs wrapping once around
    bm = bmesh.new(); seg = 48; ring = []
    uv = bm.loops.layers.uv.new()
    for i in range(seg + 1):
        a = 2 * math.pi * i / seg
        ring.append((bm.verts.new((math.cos(a) * r * 1.012, math.sin(a) * r * 1.012, -L * 0.33)),
                     bm.verts.new((math.cos(a) * r * 1.012, math.sin(a) * r * 1.012, L * 0.33))))
    for i in range(seg):
        f = bm.faces.new((ring[i][0], ring[i + 1][0], ring[i + 1][1], ring[i][1]))
        for lp, (u, v) in zip(f.loops, ((i / seg, 0), ((i + 1) / seg, 0), ((i + 1) / seg, 1), (i / seg, 1))):
            lp[uv].uv = (u, v)
    bm.normal_update(); bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.calc_center_median().xy.dot(f.normal.xy) < 0])   # outward normals
    lab = _obj("Bird_label", bm, label, coll); lab.parent = body
    for z in (-L / 2, L / 2):                                         # rolled rims
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=40, radius1=r * 1.04, radius2=r * 1.04, depth=0.003)
        bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, z))
        bm.normal_update(); bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.calc_center_median().xy.dot(f.normal.xy) < 0])
        o = _obj("Bird_rim", bm, tin, coll); o.parent = body
    # head: bottle-cap dome on a short neck, beak = cone (a bent nail), rivet eyes
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=0.016)
    head = _obj("Bird_head", bm, tin, coll); head.parent = body; head.location = (0, 0.004, L / 2 + 0.012); head.scale = (1, 1, 0.95)
    # crimped tin beak: a cone whose rim is pleated (alternating radius), flattened like snipped can lid
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.0075, radius2=0.0, depth=0.026)
    for v in bm.verts:
        if v.co.z < 0:
            a = math.atan2(v.co.y, v.co.x); k = 1.0 + 0.22 * (1 if int(round(a / (2 * math.pi / 16))) % 2 else -1)
            v.co.x *= k; v.co.y *= k * 0.7
    beak = _obj("Bird_beak", bm, tin, coll, smooth=False); beak.parent = head; beak.location = (0, 0.002, 0.021); beak.rotation_euler = (R(-12), 0, 0)
    button = mat_plain("BirdButton", (0.08, 0.05, 0.035), 0.35, 0.0)
    for sx in (-1, 1):   # button eyes: flat discs with a raised rim and two thread holes
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=0.0052, radius2=0.0046, depth=0.0018)
        e = _obj("Bird_eye", bm, button, coll); e.parent = head; e.location = (sx * 0.0128, 0.007, 0.006)
        e.rotation_euler = (0, R(90 * sx), 0)
        for hy in (-0.0013, 0.0013):
            bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=4, radius=0.0007)
            h_ = _obj("Bird_eyehole", bm, dark, coll); h_.parent = e; h_.location = (0, hy, 0.0009)
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=4, radius=0.0012)
        g_ = _obj("Bird_eyeglint", bm, mat_plain("BirdGlint", (0.9, 0.85, 0.75), 0.2), coll); g_.parent = e; g_.location = (0.0018, 0.0016, 0.0008); g_.scale = (1, 1, 0.3)
    # wire legs: two bent wire legs under the can with three-toed feet
    for sx in (-1, 1):
        cu = bpy.data.curves.new("Bird_leg", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.0009; cu.bevel_resolution = 2
        pts = [(sx * 0.008, -r * 0.95, 0.004), (sx * 0.010, -r - 0.004, -0.008), (sx * 0.011, -r - 0.005, -0.020)]   # tucked back, in flight
        for toe in (-0.008, 0.0, 0.008):
            pass
        sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
        for toe in (-25, 0, 25):
            s2 = cu.splines.new("POLY"); s2.points.add(1)
            s2.points[0].co = (*pts[-1], 1)
            s2.points[1].co = (pts[-1][0] + 0.008 * math.sin(R(toe)), pts[-1][1] - 0.001, pts[-1][2] - 0.008 * math.cos(R(toe)), 1)
        cu.materials.append(wire)
        lg = bpy.data.objects.new("Bird_leg", cu); coll.objects.link(lg); lg.parent = body
    # tail: fan of three printed card strips at the back end
    for k, a in enumerate((-22, 0, 22)):
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
        vs = [bm.verts.new(p) for p in ((-0.007, 0, 0), (0.007, 0, 0), (0.011, 0, -0.042), (-0.011, 0, -0.042))]
        fc = bm.faces.new(vs)
        for lp, uvv in zip(fc.loops, ((0, 1), (1, 1), (1, 0), (0, 0))): lp[uvl].uv = uvv
        o = _obj(f"Bird_tail{k}", bm, card, coll, smooth=False)
        so = o.modifiers.new("th", "SOLIDIFY"); so.thickness = 0.0006
        o.parent = body; o.location = (0, 0.012, -L / 2 + 0.004); o.rotation_euler = (R(-35), R(a), 0)
    # wire collar: a few coils round the neck end
    cu = bpy.data.curves.new("Bird_wire", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.0011; cu.bevel_resolution = 3
    sp = cu.splines.new("POLY"); n = 90; sp.points.add(n - 1)
    for i in range(n):
        a = i / n * 3.2 * 2 * math.pi
        sp.points[i].co = (math.cos(a) * r * 1.08, math.sin(a) * r * 1.08, L / 2 - 0.012 + 0.0024 * i / n * 3.2, 1)
    cu.materials.append(wire)
    coil = bpy.data.objects.new("Bird_wire", cu); coll.objects.link(coil); coil.parent = body
    # loose wire tail (the end he twists): unit-length along +Y, aimed + scaled per frame
    cu2 = bpy.data.curves.new("Bird_wiretail", "CURVE"); cu2.dimensions = "3D"; cu2.bevel_depth = 0.0011; cu2.bevel_resolution = 3
    sp = cu2.splines.new("POLY"); sp.points.add(7)
    for i in range(8):
        u = i / 7; sp.points[i].co = (0.04 * math.sin(u * math.pi) * 0.15, u, 0.02 * math.sin(u * 2 * math.pi), 1)
    cu2.materials.append(wire)
    wtail = bpy.data.objects.new("Bird_wiretail", cu2); coll.objects.link(wtail); wtail.rotation_mode = "QUATERNION"
    # wings: folded paper (crease along the leading edge, slight camber), printed newsprint, with thickness
    def wing(name, sgn, seed):
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
        nu, nv = 8, 4
        V = []
        for j in range(nv + 1):
            row = []
            for i in range(nu + 1):
                u, v = i / nu, j / nv                 # u: root->tip span, v: leading->trailing chord
                span = 0.075 * u; chord = (0.042 - 0.02 * u) * v
                x = -0.012 - chord - 0.016 * u * u    # swept back
                z = 0.006 * math.sin(math.pi * v) * (1 - 0.5 * u) + 0.012 * u * u - (0.004 if v < 0.25 else 0) * (1 - u)
                row.append(bm.verts.new((x + 0.02, sgn * span, z)))
            V.append(row)
        for j in range(nv):
            for i in range(nu):
                f = bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]) if sgn > 0 else (V[j][i], V[j + 1][i], V[j + 1][i + 1], V[j][i + 1]))
                cs = ((i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv))
                if sgn < 0: cs = (cs[0], cs[3], cs[2], cs[1])
                for lp, uvv in zip(f.loops, cs): lp[uvl].uv = (0.15 + 0.6 * uvv[0] + 0.2 * seed, 0.2 + 0.5 * uvv[1])
        o = _obj(name, bm, paper, coll, smooth=True)
        so = o.modifiers.new("th", "SOLIDIFY"); so.thickness = 0.0007
        o.rotation_mode = "QUATERNION"
        return o
    wl = wing("Bird_wingL", 1, 0); wr = wing("Bird_wingR", -1, 1)
    body.rotation_mode = "QUATERNION"
    return dict(body=body, wingL=wl, wingR=wr, wtail=wtail, paper=paper, card=card, coil=coil, L=L, r=r)


def bench_scraps(coll, center, top, paper, card, rng=None):
    """printed paper scraps + a worn card + a wire offcut lying on the bench around the work"""
    rng = rng or random.Random(11)
    news2 = mat_image("ScrapNews2", tex_newsprint(2), rough=0.85, bump=0.35)
    for k, (dx, dy, sz, rz, m) in enumerate(((-0.11, 0.08, 0.07, 25, paper), (0.09, -0.12, 0.06, -40, news2),
                                              (0.13, 0.1, 0.05, 70, card), (-0.06, -0.15, 0.055, 10, news2))):
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
        w, h = (sz * 0.66, sz) if m is card else (sz, sz * (0.6 + 0.4 * rng.random()))
        nu = 4
        V = [[bm.verts.new(((i / nu - 0.5) * w, (j / nu - 0.5) * h, 0.0015 * math.sin(i / nu * math.pi) * (1 + j % 2)))
              for i in range(nu + 1)] for j in range(nu + 1)]
        for j in range(nu):
            for i in range(nu):
                f = bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
                for lp, uvv in zip(f.loops, ((i / nu, j / nu), ((i + 1) / nu, j / nu), ((i + 1) / nu, (j + 1) / nu), (i / nu, (j + 1) / nu))):
                    lp[uvl].uv = uvv if m is card else (0.1 + 0.5 * uvv[0] + 0.1 * k, 0.1 + 0.5 * uvv[1])
        o = _obj(f"BenchScrap{k}", bm, m, coll)
        so = o.modifiers.new("th", "SOLIDIFY"); so.thickness = 0.0005
        o.location = Vector((center.x + dx, center.y + dy, top + 0.0012)); o.rotation_euler = (0, 0, R(rz))
