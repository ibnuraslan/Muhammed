"""VEYR — the shadow lantern (hero prop of shots 010 / 330 / 380-400) + the trapped-shadow ghost.

Director note (ref 01_Preproduction/concept/ref_lantern_bottle_style.webp): a hot amber swirling storm inside thick
curved glass against cold teal surroundings.  The trapped shadow is a faded translucent GHOST of a real person: a real
posed cast mesh from 02_Characters/final (natural anatomy + hands), dark semi-transparent body with the amber storm
glowing through it, soft smoky edges (fresnel/noise alpha + a mesh-to-volume smoke halo), desperate pose with both
palms on the glass.  Ornate brass filigree cage (lathe-turned base/crown, curved ribs, scroll-work as bevelled curves).

Used by upper_street.py (insert shots and the street lantern posts).  Local frame of a lantern: origin = bottom of
the glass, +Z up, the ghost faces local -Y (toward the viewer the lantern is turned to).
"""
import os, sys, math, random
import bpy
from mathutils import Vector, Matrix

R = math.radians
HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
FINAL = os.path.join(FILM, "02_Characters", "final")
sys.path.insert(0, os.path.join(FILM, "tools", "final")); sys.path.insert(0, os.path.join(FILM, "tools"))

# glass silhouette (r, z) for a lantern 1 unit tall: narrow foot, swelling belly, shoulder, neck
GLASS = [(0.20, 0.0), (0.235, 0.05), (0.27, 0.16), (0.292, 0.32), (0.296, 0.48), (0.285, 0.64), (0.255, 0.78),
         (0.215, 0.88), (0.19, 0.95), (0.185, 1.0)]


def glass_r(z):
    for (r0, z0), (r1, z1) in zip(GLASS, GLASS[1:]):
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0); return r0 + (r1 - r0) * t
    return GLASS[-1][0] if z > 1 else GLASS[0][0]


# ------------------------------------------------------------------ node helpers
class NT:
    def __init__(self, mat):
        mat.use_nodes = True; self.nt = mat.node_tree; self.nt.nodes.clear(); self.m = mat
    def n(self, t, **kw):
        nd = self.nt.nodes.new(t)
        for k, v in kw.items():
            if k.startswith("i_"):
                key = k[2:].replace("_", " ")
                key = int(key) if key.isdigit() else key
                nd.inputs[key].default_value = v
            else:
                setattr(nd, k, v)
        return nd
    def l(self, a, b): self.nt.links.new(a, b)
    def math(self, op, a, b=None, clamp=False):
        nd = self.nt.nodes.new("ShaderNodeMath"); nd.operation = op; nd.use_clamp = clamp
        for i, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): nd.inputs[i].default_value = x
            else: self.l(x, nd.inputs[i])
        return nd.outputs[0]
    def ramp(self, fac, stops):
        rp = self.nt.nodes.new("ShaderNodeValToRGB"); c = rp.color_ramp
        c.elements[0].position, c.elements[0].color = stops[0][0], (*stops[0][1], 1)
        c.elements[1].position, c.elements[1].color = stops[-1][0], (*stops[-1][1], 1)
        for p, col in stops[1:-1]: c.elements.new(p).color = (*col, 1)
        self.l(fac, rp.inputs[0]); return rp.outputs[0]
    def smooth(self, x, a, b):
        mr = self.nt.nodes.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"
        mr.inputs["From Min"].default_value = a; mr.inputs["From Max"].default_value = b
        self.l(x, mr.inputs[0]); return mr.outputs[0]


def blended(m, backface=False):
    for k, v in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND"), ("use_backface_culling", backface),
                 ("show_transparent_back", False), ("use_transparency_overlap", False)):
        try: setattr(m, k, v)
        except Exception: pass


# ------------------------------------------------------------------ materials
def mat_brass(name="LanternBrass", base=(0.78, 0.5, 0.2), rough=0.28):
    m = bpy.data.materials.new(name); t = NT(m)
    out = t.n("ShaderNodeOutputMaterial"); b = t.n("ShaderNodeBsdfPrincipled")
    # hand-worn brass: polished highs, darker tarnish in the crevices (AO), slight hammered roughness variation
    ao = t.n("ShaderNodeAmbientOcclusion", i_Distance=0.03)
    nz = t.n("ShaderNodeTexNoise", i_Scale=60.0, i_Detail=4.0)
    col = t.ramp(ao.outputs["AO"], [(0.0, (0.08, 0.04, 0.015)), (0.6, (base[0] * 0.6, base[1] * 0.55, base[2] * 0.45)), (1.0, base)])
    t.l(col, b.inputs["Base Color"]); b.inputs["Metallic"].default_value = 1.0
    t.l(t.math("ADD", t.math("MULTIPLY", nz.outputs["Fac"], 0.25), rough - 0.1), b.inputs["Roughness"])
    t.l(b.outputs[0], out.inputs[0]); return m


def mat_glass(name="LanternGlass", tint=(0.9, 0.97, 0.95), glow=(1.0, 0.45, 0.1), edge=3.0, streak=0.7):
    """Thick curved glass: transparent body, fresnel reflection (glossy picks up the strip lights), hot amber edge where
    the light inside travels through the glass thickness, and two painted vertical highlight streaks locked to the
    camera-space normal (always read as curved glass, like the ref)."""
    m = bpy.data.materials.new(name); t = NT(m)
    out = t.n("ShaderNodeOutputMaterial")
    tr = t.n("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (*tint, 1)
    gl = t.n("ShaderNodeBsdfGlossy", i_Roughness=0.06); gl.inputs[0].default_value = (0.6, 0.75, 0.75, 1)
    fr = t.n("ShaderNodeLayerWeight", i_Blend=0.12)
    mx = t.n("ShaderNodeMixShader"); t.l(t.math("POWER", fr.outputs["Fresnel"], 1.5), mx.inputs[0])
    t.l(tr.outputs[0], mx.inputs[1]); t.l(gl.outputs[0], mx.inputs[2])
    geo = t.n("ShaderNodeNewGeometry"); vt = t.n("ShaderNodeVectorTransform", vector_type="NORMAL", convert_from="WORLD", convert_to="CAMERA")
    t.l(geo.outputs["Normal"], vt.inputs[0]); sx = t.n("ShaderNodeSeparateXYZ"); t.l(vt.outputs[0], sx.inputs[0])
    s1 = t.math("MULTIPLY", t.smooth(sx.outputs["X"], 0.44, 0.49), t.math("SUBTRACT", 1.0, t.smooth(sx.outputs["X"], 0.51, 0.56)))
    s2 = t.math("MULTIPLY", t.smooth(sx.outputs["X"], -0.74, -0.7), t.math("SUBTRACT", 1.0, t.smooth(sx.outputs["X"], -0.66, -0.62)))
    sy = t.smooth(sx.outputs["Y"], -0.75, -0.2)             # streaks fade out at the bottom curve
    hi = t.math("MULTIPLY", t.math("ADD", s1, t.math("MULTIPLY", s2, 0.6)), sy)
    eh = t.n("ShaderNodeEmission"); eh.inputs[0].default_value = (0.85, 1.0, 0.97, 1); t.l(t.math("MULTIPLY", hi, streak), eh.inputs[1])
    lw = t.n("ShaderNodeLayerWeight", i_Blend=0.3)
    eg = t.n("ShaderNodeEmission"); eg.inputs[0].default_value = (*glow, 1)
    t.l(t.math("MULTIPLY", t.math("POWER", lw.outputs["Facing"], 4.0), edge), eg.inputs[1])
    a1 = t.n("ShaderNodeAddShader"); t.l(mx.outputs[0], a1.inputs[0]); t.l(eh.outputs[0], a1.inputs[1])
    a2 = t.n("ShaderNodeAddShader"); t.l(a1.outputs[0], a2.inputs[0]); t.l(eg.outputs[0], a2.inputs[1])
    t.l(a2.outputs[0], out.inputs[0]); blended(m, backface=True); return m


def mat_storm(name="LanternStorm", strength=1.7, seed=0.0):
    """Swirling amber storm painted on the far inner wall (backfaces only), spiral-sheared noise + crackling veins,
    hottest low in the belly (ref: molten glow under the ship)."""
    m = bpy.data.materials.new(name); t = NT(m)
    out = t.n("ShaderNodeOutputMaterial"); tc = t.n("ShaderNodeTexCoord"); sx = t.n("ShaderNodeSeparateXYZ")
    t.l(tc.outputs["Object"], sx.inputs[0])
    X, Y, Z = sx.outputs["X"], sx.outputs["Y"], sx.outputs["Z"]
    ang = t.math("ARCTAN2", Y, X)
    sw = t.math("ADD", ang, t.math("MULTIPLY", Z, 3.2))                         # spiral shear
    cx = t.n("ShaderNodeCombineXYZ"); t.l(t.math("COSINE", sw), cx.inputs[0]); t.l(t.math("SINE", sw), cx.inputs[1])
    t.l(t.math("MULTIPLY", Z, 1.6), cx.inputs[2])
    nz = t.n("ShaderNodeTexNoise", noise_dimensions="4D", i_Scale=1.3, i_Detail=6.0, i_Roughness=0.55, i_Distortion=1.6, i_W=seed)
    t.l(cx.outputs[0], nz.inputs["Vector"])
    big = t.n("ShaderNodeTexNoise", noise_dimensions="4D", i_Scale=0.9, i_Detail=2.0, i_Roughness=0.5, i_Distortion=0.8, i_W=seed + 5.0)
    t.l(tc.outputs["Object"], big.inputs["Vector"])
    hot = t.smooth(Z, 0.95, 0.12)                                                # 1 low, 0 near the neck
    f = t.math("ADD", t.math("ADD", t.math("MULTIPLY", nz.outputs["Fac"], 0.55), t.math("MULTIPLY", big.outputs["Fac"], 0.6)),
               t.math("SUBTRACT", t.math("MULTIPLY", hot, 0.22), 0.17))
    col = t.ramp(f, [(0.38, (0.01, 0.002, 0.0)), (0.47, (0.16, 0.025, 0.004)), (0.55, (0.7, 0.15, 0.01)),
                     (0.63, (1.0, 0.42, 0.06)), (0.74, (1.0, 0.75, 0.38)), (0.85, (1.0, 0.95, 0.8))])
    vo = t.n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE", i_Scale=3.2)
    t.l(nz.outputs["Color"], vo.inputs["Vector"])
    vein = t.math("MULTIPLY", t.smooth(vo.outputs["Distance"], 0.018, 0.0), t.smooth(f, 0.5, 0.62))
    em = t.n("ShaderNodeEmission"); t.l(col, em.inputs[0])
    st = t.math("ADD", t.math("MULTIPLY", t.math("ADD", 0.6, t.math("MULTIPLY", hot, 0.8)), strength), t.math("MULTIPLY", vein, strength * 2.5))
    t.l(st, em.inputs[1])
    t.l(em.outputs[0], out.inputs[0])
    m.use_backface_culling = True
    return m


def mat_storm_volume(name="StormHaze", dens=0.8, emit=0.35):
    """amber glowing haze filling the glass: gives the storm depth around/in front of the ghost"""
    m = bpy.data.materials.new(name); t = NT(m)
    out = t.n("ShaderNodeOutputMaterial"); tc = t.n("ShaderNodeTexCoord"); sx = t.n("ShaderNodeSeparateXYZ")
    t.l(tc.outputs["Object"], sx.inputs[0]); X, Y, Z = sx.outputs["X"], sx.outputs["Y"], sx.outputs["Z"]
    sw = t.math("ADD", t.math("ARCTAN2", Y, X), t.math("MULTIPLY", Z, 6.0))
    cx = t.n("ShaderNodeCombineXYZ"); t.l(t.math("COSINE", sw), cx.inputs[0]); t.l(t.math("SINE", sw), cx.inputs[1]); t.l(t.math("MULTIPLY", Z, 2.0), cx.inputs[2])
    nz = t.n("ShaderNodeTexNoise", i_Scale=2.2, i_Detail=4.0, i_Distortion=2.0); t.l(cx.outputs[0], nz.inputs["Vector"])
    d = t.smooth(nz.outputs["Fac"], 0.45, 0.72)
    v = t.n("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (1.0, 0.5, 0.2, 1)
    t.l(t.math("MULTIPLY", d, dens), v.inputs["Density"])
    v.inputs["Emission Color"].default_value = (1.0, 0.42, 0.08, 1); t.l(t.math("MULTIPLY", d, emit), v.inputs["Emission Strength"])
    t.l(v.outputs[0], out.inputs["Volume"]); return m


def mat_ghost(name="ShadowGhost", top=1.0, opacity=0.92, glow=(1.0, 0.42, 0.08)):
    """Faded translucent ghost: dark smoky body (alpha ~0.6-0.8 in the core), soft transparent silhouette edges (facing
    ramp), drifting smoke breakup, amber light bleeding through thin parts + a hot rim, legs dissolving to smoke.
    `top` = figure height in object space (for the feet fade)."""
    m = bpy.data.materials.new(name); t = NT(m)
    out = t.n("ShaderNodeOutputMaterial"); tc = t.n("ShaderNodeTexCoord")
    rc = t.n("ShaderNodeAttribute", attribute_name="rest_co")         # cast meshes store rest coords (noise sticks to body)
    mp = t.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 1.0, 0.35)
    t.l(tc.outputs["Object"], mp.inputs[0])
    nz = t.n("ShaderNodeTexNoise", i_Scale=7.0, i_Detail=8.0, i_Roughness=0.6, i_Distortion=0.9); t.l(mp.outputs[0], nz.inputs["Vector"])
    nz2 = t.n("ShaderNodeTexNoise", i_Scale=22.0, i_Detail=4.0); t.l(tc.outputs["Object"], nz2.inputs["Vector"])
    lw = t.n("ShaderNodeLayerWeight", i_Blend=0.35)
    core = t.math("SUBTRACT", 1.0, t.smooth(lw.outputs["Facing"], 0.72, 1.0))
    sx = t.n("ShaderNodeSeparateXYZ"); t.l(tc.outputs["Object"], sx.inputs[0])
    feet = t.smooth(sx.outputs["Z"], top * 0.02, top * 0.42)
    smoke = t.smooth(t.math("ADD", nz.outputs["Fac"], t.math("MULTIPLY", nz2.outputs["Fac"], 0.25)), 0.38, 0.72)
    alpha = t.math("MULTIPLY", t.math("MULTIPLY", core, feet), t.math("ADD", 0.72, t.math("MULTIPLY", smoke, 0.28)))
    alpha = t.math("MULTIPLY", alpha, opacity)
    body = t.ramp(smoke, [(0.0, (0.06, 0.02, 0.012)), (0.6, (0.018, 0.01, 0.012)), (1.0, (0.004, 0.004, 0.008))])
    eb = t.n("ShaderNodeEmission"); t.l(body, eb.inputs[0]); eb.inputs[1].default_value = 1.0
    # amber bleeding through: strongest where the body is thin (edges) and in smoke gaps
    thin = t.math("POWER", t.smooth(lw.outputs["Facing"], 0.7, 1.0), 2.0)
    eg = t.n("ShaderNodeEmission"); eg.inputs[0].default_value = (*glow, 1); t.l(t.math("MULTIPLY", thin, 1.2), eg.inputs[1])
    add = t.n("ShaderNodeAddShader"); t.l(eb.outputs[0], add.inputs[0]); t.l(eg.outputs[0], add.inputs[1])
    tr = t.n("ShaderNodeBsdfTransparent"); mx = t.n("ShaderNodeMixShader")
    t.l(alpha, mx.inputs[0]); t.l(tr.outputs[0], mx.inputs[1]); t.l(add.outputs[0], mx.inputs[2])
    t.l(mx.outputs[0], out.inputs[0])
    for k, v in (("surface_render_method", "DITHERED"), ("blend_method", "HASHED"), ("use_backface_culling", True)):
        try: setattr(m, k, v)
        except Exception: pass
    return m


def mat_aura(name, alpha, top):
    """soft smoky aura shell: dark, low alpha broken into wisps that stretch upward, fading at the silhouette"""
    m = bpy.data.materials.new(name); t = NT(m)
    out = t.n("ShaderNodeOutputMaterial"); tc = t.n("ShaderNodeTexCoord")
    mp = t.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 1.0, 0.3); t.l(tc.outputs["Object"], mp.inputs[0])
    nz = t.n("ShaderNodeTexNoise", i_Scale=6.0, i_Detail=6.0, i_Distortion=1.5); t.l(mp.outputs[0], nz.inputs["Vector"])
    lw = t.n("ShaderNodeLayerWeight", i_Blend=0.4)
    sx = t.n("ShaderNodeSeparateXYZ"); t.l(tc.outputs["Object"], sx.inputs[0])
    edge = t.math("SUBTRACT", 1.0, t.smooth(lw.outputs["Facing"], 0.35, 0.95))
    wisp = t.smooth(nz.outputs["Fac"], 0.48, 0.68)
    a = t.math("MULTIPLY", t.math("MULTIPLY", edge, wisp), alpha)
    a = t.math("MULTIPLY", a, t.smooth(sx.outputs["Z"], 0.0, top * 0.25))
    em = t.n("ShaderNodeEmission"); em.inputs[0].default_value = (0.03, 0.012, 0.006, 1); em.inputs[1].default_value = 1.0
    tr = t.n("ShaderNodeBsdfTransparent"); mx = t.n("ShaderNodeMixShader")
    t.l(a, mx.inputs[0]); t.l(tr.outputs[0], mx.inputs[1]); t.l(em.outputs[0], mx.inputs[2]); t.l(mx.outputs[0], out.inputs[0])
    for k, v in (("surface_render_method", "DITHERED"), ("blend_method", "HASHED"), ("use_backface_culling", True)):
        try: setattr(m, k, v)
        except Exception: pass
    return m


def mat_smoke(name="GhostSmoke", dens=40.0):
    m = bpy.data.materials.new(name); t = NT(m)
    out = t.n("ShaderNodeOutputMaterial"); tc = t.n("ShaderNodeTexCoord")
    mp = t.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 1.0, 0.4); t.l(tc.outputs["Object"], mp.inputs[0])
    nz = t.n("ShaderNodeTexNoise", i_Scale=9.0, i_Detail=6.0, i_Distortion=1.2); t.l(mp.outputs[0], nz.inputs["Vector"])
    at = t.n("ShaderNodeAttribute", attribute_name="density", attribute_type="GEOMETRY")
    d = t.math("MULTIPLY", at.outputs["Fac"], t.smooth(nz.outputs["Fac"], 0.42, 0.7))
    v = t.n("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (0.05, 0.03, 0.03, 1)
    v.inputs["Absorption Color"].default_value = (0.02, 0.01, 0.01, 1)
    t.l(t.math("MULTIPLY", d, dens), v.inputs["Density"])
    v.inputs["Emission Color"].default_value = (1.0, 0.35, 0.06, 1); t.l(t.math("MULTIPLY", d, 0.25), v.inputs["Emission Strength"])
    t.l(v.outputs[0], out.inputs["Volume"]); return m


# ------------------------------------------------------------------ geometry helpers
def lathe(name, prof, seg=48, coll=None, mat=None, smooth=True, cap=False, mtx=None, flip=False):
    vs, fs = [], []
    for (r, z) in prof:
        for k in range(seg):
            a = 2 * math.pi * k / seg; vs.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(len(prof) - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            fs.append((a, b, b + seg, a + seg))
    if cap:
        fs.append(tuple(range(seg - 1, -1, -1))); n = len(prof) - 1; fs.append(tuple(n * seg + k for k in range(seg)))
    if flip: fs = [tuple(reversed(f)) for f in fs]
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs); me.validate()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    if mat: me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(o)
    if mtx is not None: o.matrix_world = mtx
    return o


def curve_obj(name, polylines, bevel, coll, mat, cyclic=False, res=4):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = bevel; cu.bevel_resolution = 2
    cu.resolution_u = res; cu.use_fill_caps = True
    for pts in polylines:
        sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1)
        for p, q in zip(sp.points, pts): p.co = (*q, 1)
        sp.order_u = 3; sp.use_endpoint_u = True; sp.use_cyclic_u = cyclic
    if mat: cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu); coll.objects.link(o); return o


def spiral(cx, cy, r0, turns, sign=1, start=0.0, n=26, shrink=0.75):
    pts = []
    for i in range(n):
        u = i / (n - 1); a = start + sign * u * turns * 2 * math.pi
        r = r0 * (shrink ** (u * turns * 2))
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def scroll_motif(w, h):
    """one period of a running (Vitruvian) scroll, w long, h tall: a tail sweeping up from the lower left into a
    1.4-turn spiral curl + a small leaf on the opposite side; tiled round a band it reads as continuous fret-work"""
    L = []
    cx, cy, r = w * 0.55, h * 0.55, h * 0.42
    sp = spiral(cx, cy, r, 1.45, sign=1, start=-math.pi / 2, n=34, shrink=0.66)
    tail = [(-w * 0.45, h * 0.1), (-w * 0.1, h * 0.02), (cx * 0.6, h * 0.08)]
    L.append(tail + sp)
    L.append([(w * 0.05, h * 0.55), (w * 0.16, h * 0.85), (w * 0.02, h * 0.98), (-w * 0.08, h * 0.8), (w * 0.05, h * 0.55)])
    return L


def wrap(pts2d, R0, z0, u0, rfun=None, out=0.0):
    """wrap (u, v) points onto a cylinder/lathe surface of radius R0 (or rfun(z)) starting at arc length u0, base z0"""
    res = []
    for (u, v) in pts2d:
        z = z0 + v; rr = (rfun(z) if rfun else R0) + out; a = (u0 + u) / R0
        res.append((rr * math.cos(a), rr * math.sin(a), z))
    return res


# ------------------------------------------------------------------ the ghost (real posed cast mesh)
_SRC = {}


def load_cast(name):
    if name in _SRC: return _SRC[name]
    with bpy.data.libraries.load(os.path.join(FINAL, name + ".blend")) as (src, dst):
        dst.collections = [c for c in src.collections if c.upper() == name.upper()]
    col = dst.collections[0]
    _SRC[name] = col
    return col


def pose_press(rig, variant="press"):
    """both palms flat on the glass in front of the face, chest bowed in, head dropped and tilted: despair.
    Directions in the cast's frame (faces +X, left = +Y)."""
    import check_character as CC
    dirs = dict(CC.pose_defs()["arms_down"][0])
    if variant == "press":
        dirs.update({"upper_arm.R": (0.8, -0.42, 0.0), "forearm.R": (0.75, 0.12, 0.65), "hand.R": (0.35, 0.05, 1),
                     "upper_arm.L": (0.82, 0.4, -0.08), "forearm.L": (0.78, -0.1, 0.6), "hand.L": (0.38, -0.02, 1),
                     "chest": ("lean", 10), "neck": (0.35, 0.05, 1), "head": (0.45, 0.12, 1)})
    elif variant == "pound":              # one palm high and flat, the other fist raised mid-blow, head thrown back
        dirs.update({"upper_arm.R": (0.85, -0.38, 0.12), "forearm.R": (0.6, 0.05, 0.8), "hand.R": (0.35, 0.0, 1),
                     "upper_arm.L": (0.88, 0.36, -0.12), "forearm.L": (0.75, -0.08, 0.62), "hand.L": (0.42, 0, 1),
                     "chest": ("lean", 8), "neck": (0.3, 0, 1), "head": (0.2, -0.1, 1)})
    elif variant == "slump":              # palms sliding down the glass, head pressed to it
        dirs.update({"upper_arm.R": (0.6, -0.4, -0.2), "forearm.R": (0.55, 0.0, 0.6), "hand.R": (0.3, 0, 1),
                     "upper_arm.L": (0.65, 0.42, -0.1), "forearm.L": (0.5, -0.05, 0.7), "hand.L": (0.3, 0, 1),
                     "chest": ("lean", 16), "neck": (0.5, 0, 1), "head": (0.75, 0.15, 0.8),
                     "thigh.L": (0.25, 0.05, -1), "shin.L": (-0.15, 0, -1), "thigh.R": (0.05, -0.05, -1)})
    CC.apply_pose(rig, dirs, 0.0)


def ghost(name, coll, mtx_world, height, variant="press", smoke=True, decimate=None, tag="G"):
    """Instance the cast collection, pose it, give it the ghost material + smoke halo.  The figure faces local -Y of
    mtx_world (cast +X is rotated to -Y), feet at the origin, scaled to `height` metres."""
    src = load_cast(name)
    mp = {}
    for o in src.all_objects:
        c = o.copy()
        if o.type == "ARMATURE": c.data = o.data.copy()
        mp[o] = c; coll.objects.link(c); c.name = f"{tag}_{o.name}"
    for o, c in mp.items():
        if o.parent in mp: c.parent = mp[o.parent]
        for md in c.modifiers:
            if getattr(md, "object", None) in mp: md.object = mp[md.object]
    rig = next(c for c in mp.values() if c.type == "ARMATURE")
    mesh = next(c for c in mp.values() if c.type == "MESH")
    if mesh.data.shape_keys:
        mesh.data = mesh.data.copy()
        for kb in mesh.data.shape_keys.key_blocks: kb.value = 0.0
    if decimate:
        d = mesh.modifiers.new("lod", "DECIMATE"); d.ratio = decimate
    bpy.context.view_layer.update()
    pose_press(rig, variant)
    H = mesh.get("height_m", mesh.dimensions.z) or 1.7
    s = height / H
    rig.matrix_world = mtx_world @ Matrix.Rotation(R(-90), 4, "Z") @ Matrix.Diagonal((s, s, s, 1))
    gm = mat_ghost(f"Ghost_{tag}", top=H)
    if mesh.data.users == 1:
        mesh.data.materials.clear(); mesh.data.materials.append(gm)
    else:
        for sl in mesh.material_slots:
            sl.link = "OBJECT"; sl.material = gm
    mesh.visible_shadow = False
    try: mesh.hide_probe_volume = True
    except Exception: pass
    sm = []
    if smoke:                                  # smoky aura: noise-displaced, soft-alpha shells of the same posed mesh
        for i, (off, al) in enumerate(((0.010, 0.5), (0.022, 0.3), (0.04, 0.16))):
            c = mesh.copy(); coll.objects.link(c); c.name = f"{tag}_aura{i}"; c.parent = rig
            c.matrix_parent_inverse = mesh.matrix_parent_inverse.copy()
            for md in c.modifiers:
                if md.type == "DECIMATE": md.ratio = 0.25
            if not any(md.type == "DECIMATE" for md in c.modifiers):
                d = c.modifiers.new("lod", "DECIMATE"); d.ratio = 0.3
            tx = bpy.data.textures.new(f"{tag}_turb{i}", "CLOUDS"); tx.noise_scale = 0.12 + 0.06 * i; tx.noise_depth = 2
            dm = c.modifiers.new("puff", "DISPLACE"); dm.texture = tx; dm.direction = "NORMAL"; dm.mid_level = 0.3
            dm.strength = off / s; dm.texture_coords = "LOCAL"
            am = mat_aura(f"Aura_{tag}{i}", al, H)
            c.material_slots[0].link = "OBJECT"; c.material_slots[0].material = am
            c.visible_shadow = False
            sm.append(c)
    return rig, mesh, sm


# ------------------------------------------------------------------ the lantern
def lantern(coll, mtx, H=1.0, ghost_name=None, variant="press", M=None, detail=1.0, smoke=True, tag="L", storm_seed=0.0,
            volume=False, ghost_h=None, ghost_dy=-0.085):
    """Hero shadow lantern, glass H tall, built in local space and placed by matrix `mtx` (4x4).
    Returns dict(objects, light_pos, ghost)."""
    M = M or {}
    brass = M.get("brass") or mat_brass(); gold = M.get("gilt") or mat_brass("LanternGilt", (0.95, 0.66, 0.28), 0.2)
    glass = M.get("glass") or mat_glass(); storm = mat_storm(f"Storm_{tag}", seed=storm_seed)
    seg = max(24, int(64 * detail))
    S = Matrix.Diagonal((H, H, H, 1)); W = mtx @ S
    objs = []
    gp = [(r, z) for r, z in GLASS]
    objs.append(lathe(f"{tag}_glass_out", gp, seg, coll, glass, mtx=W))
    objs.append(lathe(f"{tag}_glass_in", [(r - 0.018, z) for r, z in gp], seg, coll, glass, mtx=W))
    objs.append(lathe(f"{tag}_storm", [(r * 0.93, z) for r, z in gp[1:-1]], seg, coll, storm, mtx=W, flip=True, cap=True))
    # base: turned ogee foot + drop finial; crown: gallery ring, onion cupola, finial, hanging ring
    base = [(0.0, -0.36), (0.03, -0.355), (0.05, -0.33), (0.045, -0.3), (0.07, -0.27), (0.1, -0.25), (0.13, -0.23),
            (0.17, -0.2), (0.2, -0.17), (0.24, -0.15), (0.27, -0.12), (0.3, -0.1), (0.31, -0.085), (0.3, -0.07),
            (0.265, -0.06), (0.25, -0.045), (0.27, -0.03), (0.27, 0.0), (0.24, 0.01), (0.2, 0.01)]
    objs.append(lathe(f"{tag}_base", base, seg, coll, brass, mtx=W))
    objs.append(lathe(f"{tag}_basering", [(0.205, -0.005), (0.25, 0.0), (0.255, 0.03), (0.21, 0.035)], seg, coll, gold, mtx=W))
    crown = [(0.17, 0.985), (0.215, 0.99), (0.23, 1.01), (0.23, 1.04), (0.205, 1.05), (0.24, 1.07), (0.25, 1.09),
             (0.235, 1.11), (0.2, 1.12), (0.21, 1.15), (0.2, 1.19), (0.17, 1.24), (0.13, 1.29), (0.09, 1.33),
             (0.06, 1.37), (0.045, 1.41), (0.05, 1.43), (0.035, 1.45), (0.0, 1.46)]
    objs.append(lathe(f"{tag}_crown", crown, seg, coll, brass, mtx=W))
    objs.append(lathe(f"{tag}_finial", [(0.0, 1.45), (0.03, 1.46), (0.045, 1.49), (0.04, 1.53), (0.02, 1.56), (0.008, 1.6),
                                        (0.0, 1.62)], 16, coll, gold, mtx=W))
    ring = bpy.data.meshes.new(f"{tag}_ring"); ro = bpy.data.objects.new(f"{tag}_ring", ring); coll.objects.link(ro)
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.006, radius2=0.006, depth=0.01)
    bm.free()
    tor = curve_obj(f"{tag}_hangring", [[(0.05 * math.cos(a), 0, 1.67 + 0.05 * math.sin(a)) for a in [2 * math.pi * i / 12 for i in range(12)]]],
                    0.012, coll, gold, cyclic=True)
    tor.matrix_world = W; objs.append(tor)
    bpy.data.objects.remove(ro)
    # curved ribs following the glass + scrolled brackets top and bottom
    ribs = []
    nrib = 6
    for k in range(nrib):
        a = 2 * math.pi * k / nrib
        ribs.append([((glass_r(z) + 0.012) * math.cos(a), (glass_r(z) + 0.012) * math.sin(a), z) for z in [i / 14 for i in range(15)]])
    objs.append(curve_obj(f"{tag}_ribs", ribs, 0.011, coll, brass))
    for o in objs[-1:]: o.matrix_world = W
    # filigree: lyre scroll units round the crown gallery and the foot, C-scroll lace round the waist
    fil = []
    n = max(8, int(16 * detail))
    for k in range(n):
        u0 = 2 * math.pi * 0.245 * k / n
        for pl in scroll_motif(2 * math.pi * 0.245 / n, 0.06):
            fil.append(wrap(pl, 0.245, 1.05, u0, rfun=lambda z: 0.235, out=0.0))
        u1 = 2 * math.pi * 0.29 * k / n
        for pl in scroll_motif(2 * math.pi * 0.29 / n, 0.07):
            fil.append(wrap([(u, -v) for u, v in pl], 0.29, -0.115, u1, rfun=lambda z: 0.235 + (z + 0.19) * 0.6, out=0.008))
    if detail >= 0.7:
        m2 = n * 2
        for k in range(m2):                                     # lace on the glass shoulder and foot
            u0 = 2 * math.pi * 0.25 * k / m2
            for pl in scroll_motif(2 * math.pi * 0.25 / m2, 0.055):
                fil.append(wrap([(u, -v) for u, v in pl], 0.25, 0.905, u0, rfun=lambda z: glass_r(z), out=0.01))
                fil.append(wrap(pl, 0.25, 0.04, u0, rfun=lambda z: glass_r(z), out=0.01))
    for (rz, rr_) in ((1.115, 0.24), (1.0, 0.232), (0.89, 0.268), (0.1, 0.262), (-0.122, 0.305)):  # bead rings
        fil.append([(rr_ * math.cos(a), rr_ * math.sin(a), rz) for a in [2 * math.pi * i / 64 for i in range(65)]])
    fo = curve_obj(f"{tag}_filigree", fil, 0.0042 if detail >= 1 else 0.006, coll, gold, res=3 if detail >= 1 else 2)
    fo.matrix_world = W; objs.append(fo)
    for k in range(nrib):                                       # gilt bosses at the rib ends
        a = 2 * math.pi * k / nrib
        for z in (0.03, 0.985):
            b = lathe(f"{tag}_boss{k}{int(z)}", [(0.0, -0.025), (0.018, -0.018), (0.025, 0.0), (0.018, 0.018), (0.0, 0.025)], 10, coll, gold,
                      mtx=W @ Matrix.Translation(((glass_r(z) + 0.02) * math.cos(a), (glass_r(z) + 0.02) * math.sin(a), z)))
            objs.append(b)
    if volume:
        vb = lathe(f"{tag}_haze", [(r * 0.9, z) for r, z in gp[1:-1]], 24, coll, None, cap=True, mtx=W)
        vb.data.materials.append(mat_storm_volume(f"Haze_{tag}")); objs.append(vb)
    g = None
    if ghost_name:
        gh = ghost_h or H * 0.78
        g = ghost(ghost_name, coll, mtx @ Matrix.Translation((0, ghost_dy * H, 0.04 * H)), gh, variant, smoke=smoke, tag=tag + "g")
    return dict(objects=objs, light=mtx @ Vector((0, 0, 0.45 * H)), ghost=g, top=mtx @ Vector((0, 0, 1.67 * H)))
