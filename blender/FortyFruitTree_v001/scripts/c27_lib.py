"""C27 FortyFruitTree: shared geometry + material helpers (exec'd by build_c27.py inside Blender)."""
import bpy, bmesh, math, random, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion, Euler, noise

ASSETS = os.environ.get("C27_ASSETS", "/tmp/claude-0/s/912789064906/scratchpad/c27/assets")
FPS = 60
def F(sec): return 1 + round(sec * FPS)

# ------------------------------------------------------------------ basics
def link(ob, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob); return ob

def new_mesh_obj(name, verts, faces, coll=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces]); me.update()
    if smooth:
        me.shade_smooth()
    ob = bpy.data.objects.new(name, me); link(ob, coll); return ob

def fix_normals(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(ob.data); bm.free(); ob.data.update()

def img(path, noncolor=False):
    im = bpy.data.images.load(path, check_existing=True)
    if noncolor: im.colorspace_settings.name = 'Non-Color'
    return im

def mat_new(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_fake_user = True
    nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]; return m, nt, bsdf

def setin(node, key, val):
    if key in node.inputs: node.inputs[key].default_value = val

def pbr_box(name, tex_dir, base, scale=1.0, tint=None, bump=0.4, rough_min=0.35, coord_obj=None, sat=1.0, rough_mul=1.0):
    """Poly Haven PBR set, box-projected in object space (scale = tiles per metre)."""
    m, nt, b = mat_new(name); N, L = nt.nodes, nt.links
    tc = N.new("ShaderNodeTexCoord")
    if coord_obj is not None: tc.object = coord_obj
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    files = os.listdir(tex_dir)
    def tex(key, nc):
        f = [x for x in files if key in x]
        if not f: return None
        t = N.new("ShaderNodeTexImage"); t.image = img(os.path.join(tex_dir, f[0]), nc); t.projection = 'BOX'; t.projection_blend = 0.3
        L.new(mp.outputs["Vector"], t.inputs["Vector"]); return t
    d = tex("_diff_", False) or tex("_col_", False)
    col = d.outputs["Color"]
    if sat != 1.0 or tint is not None:
        hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = sat; L.new(col, hs.inputs["Color"]); col = hs.outputs["Color"]
        if tint is not None:
            mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 1.0
            L.new(col, mx.inputs[6]); mx.inputs[7].default_value = (*tint, 1); col = mx.outputs[2]
    L.new(col, b.inputs["Base Color"])
    r = tex("_rough_", True)
    if r:
        mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = rough_min; mr.inputs["To Max"].default_value = min(1.0, rough_mul)
        L.new(r.outputs["Color"], mr.inputs["Value"]); L.new(mr.outputs["Result"], b.inputs["Roughness"])
    n = tex("_nor_gl_", True)
    if n:
        nm = N.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = bump
        L.new(n.outputs["Color"], nm.inputs["Color"]); L.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m

def simple_mat(name, col, rough=0.5, metal=0.0, sss=0.0, sss_r=(0.05, 0.02, 0.01), sheen=0.0, emit=None, emit_s=0.0, coat=0.0, alpha=1.0, trans=0.0):
    m, nt, b = mat_new(name)
    setin(b, "Base Color", (*col, 1)); setin(b, "Roughness", rough); setin(b, "Metallic", metal)
    if sss > 0: setin(b, "Subsurface Weight", sss); setin(b, "Subsurface Radius", sss_r); setin(b, "Subsurface Scale", 0.02)
    if sheen > 0: setin(b, "Sheen Weight", sheen); setin(b, "Sheen Roughness", 0.4)
    if coat > 0: setin(b, "Coat Weight", coat); setin(b, "Coat Roughness", 0.1)
    if trans > 0: setin(b, "Transmission Weight", trans)
    if emit is not None: setin(b, "Emission Color", (*emit, 1)); setin(b, "Emission Strength", emit_s)
    if alpha < 1: setin(b, "Alpha", alpha)
    return m

# ------------------------------------------------------------------ tubes (branches)
def frames_along(pts):
    """parallel-transport frames along a polyline"""
    T = [(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(len(pts))]
    up = Vector((0, 0, 1)) if abs(T[0].z) < 0.9 else Vector((1, 0, 0))
    N0 = T[0].cross(up).normalized(); Ns = [N0]
    for i in range(1, len(pts)):
        n = Ns[-1] - T[i] * Ns[-1].dot(T[i]); Ns.append(n.normalized())
    return T, Ns

def tube(pts, radii, sides=12, cap_start=True, cap_end=True):
    """verts, faces, uvs for a swept tube (closed if both caps)"""
    T, Ns = frames_along(pts); V, Fc = [], []
    for i, p in enumerate(pts):
        B = T[i].cross(Ns[i])
        for k in range(sides):
            a = 2 * math.pi * k / sides
            V.append(p + (Ns[i] * math.cos(a) + B * math.sin(a)) * radii[i])
    n = len(pts)
    for i in range(n - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            Fc.append((a, b, b + sides, a + sides))
    if cap_start:
        c = len(V); V.append(pts[0] - T[0] * radii[0] * 0.3)
        for k in range(sides): Fc.append((c, (k + 1) % sides, k))
    if cap_end:
        c = len(V); V.append(pts[-1] + T[-1] * radii[-1] * 0.6)
        base = (n - 1) * sides
        for k in range(sides): Fc.append((base + k, base + (k + 1) % sides, c))
    return V, Fc

def bez(p0, p1, p2, p3, n):
    out = []
    for i in range(n):
        t = i / (n - 1); u = 1 - t
        out.append(p0 * u ** 3 + p1 * 3 * u * u * t + p2 * 3 * u * t * t + p3 * t ** 3)
    return out

def branch_curve(base, direction, length, bend=0.25, droop=0.0, n=14, rng=None, wobble=0.02):
    rng = rng or random
    d = direction.normalized()
    side = d.cross(Vector((0, 0, 1)));
    if side.length < 1e-3: side = Vector((1, 0, 0))
    side.normalize()
    p0 = base.copy(); p3 = base + d * length + Vector((0, 0, -droop * length))
    p1 = base + d * length * 0.35 + side * length * bend * 0.3
    p2 = base + d * length * 0.7 + Vector((0, 0, length * bend * 0.3)) - side * length * bend * 0.15
    pts = bez(p0, p1, p2, p3, n)
    for i in range(1, n):
        t = i / (n - 1)
        pts[i] += Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * wobble * length * t * 0.5
    return pts

# ------------------------------------------------------------------ templates (leaf, blossom, fruit)
def leaf_template(L=0.08, W=0.032, a=0.8, tip=1.6, fold=0.25, curl=0.15, n=10, petiole=0.012):
    """leaf lying along +Y from origin (petiole base at origin), up = +Z; returns verts, faces, (u,v)"""
    V, Fc = [], []
    m = 3
    for i in range(n + 1):
        t = i / n
        w = W * 0.5 * (math.sin(math.pi * t ** (1 / tip))) ** a
        y = petiole + L * t
        for j in range(-m, m + 1):
            s = j / m; x = s * w
            z = abs(x) * fold - curl * L * t * t + 0.0 * x
            V.append(Vector((x, y, z)))
    row = 2 * m + 1
    for i in range(n):
        for j in range(2 * m):
            a_, b_ = i * row + j, i * row + j + 1
            Fc.append((a_, b_, b_ + row, a_ + row))
    # petiole: thin 4-sided stalk
    pv = len(V); r = 0.0012
    for y in (0.0, petiole + 0.002):
        for k in range(4):
            ang = k * math.pi / 2; V.append(Vector((math.cos(ang) * r, y, math.sin(ang) * r)))
    for k in range(4): Fc.append((pv + k, pv + (k + 1) % 4, pv + 4 + (k + 1) % 4, pv + 4 + k))
    return V, Fc

def blossom_template(R=0.013, cup=0.35):
    """5-petal blossom facing +Z, centre at origin"""
    V, Fc = [], []
    for p in range(5):
        a0 = 2 * math.pi * p / 5
        rot = Matrix.Rotation(a0, 3, 'Z')
        start = len(V); nr, nc = 5, 4
        for i in range(nr + 1):
            t = i / nr; r = 0.002 + R * t
            hw = R * 0.42 * math.sin(math.pi * min(1, t * 1.05) ** 0.8) + 0.0008
            for j in range(-nc // 2, nc // 2 + 1):
                s = j / (nc / 2)
                x = s * hw; z = cup * R * t * t + abs(s) * 0.15 * hw
                V.append(rot @ Vector((x, r, z)))
        row = nc + 1
        for i in range(nr):
            for j in range(nc):
                a_ = start + i * row + j; Fc.append((a_, a_ + 1, a_ + 1 + row, a_ + row))
    cstart = len(V)
    # centre: stamen tufts (small pyramids)
    for k in range(9):
        ang = 2 * math.pi * k / 9; r = 0.0035
        b0 = Vector((math.cos(ang) * 0.0015, math.sin(ang) * 0.0015, 0.001)); tipv = Vector((math.cos(ang) * r, math.sin(ang) * r, 0.007))
        i0 = len(V); V += [b0 + Vector((0.0005, 0, 0)), b0 + Vector((-0.0005, 0, 0)), b0 + Vector((0, 0.0005, 0)), tipv]
        Fc += [(i0, i0 + 1, i0 + 3), (i0 + 1, i0 + 2, i0 + 3), (i0 + 2, i0, i0 + 3)]
    return V, Fc, cstart

def uv_sphere(rx, ry, rz, nu=20, nv=14):
    V, Fc = [], []
    V.append(Vector((0, 0, -rz)))
    for i in range(1, nv):
        th = math.pi * i / nv - math.pi / 2
        for j in range(nu):
            ph = 2 * math.pi * j / nu
            V.append(Vector((math.cos(th) * math.cos(ph) * rx, math.cos(th) * math.sin(ph) * ry, math.sin(th) * rz)))
    V.append(Vector((0, 0, rz))); top = len(V) - 1
    for j in range(nu): Fc.append((0, 1 + (j + 1) % nu, 1 + j))
    for i in range(nv - 2):
        for j in range(nu):
            a_ = 1 + i * nu + j; b_ = 1 + i * nu + (j + 1) % nu
            Fc.append((a_, b_, b_ + nu, a_ + nu))
    base = 1 + (nv - 2) * nu
    for j in range(nu): Fc.append((base + j, base + (j + 1) % nu, top))
    return V, Fc

def fruit_template(kind):
    """fruit hanging from origin (stem top at origin), body below (-Z). returns verts, faces"""
    if kind in ("peach", "apricot", "nectarine"):
        r = {"peach": 0.036, "apricot": 0.026, "nectarine": 0.032}[kind]
        V, Fc = uv_sphere(r, r * 0.96, r * 1.02, 24, 16)
        out = []
        for v in V:
            # suture groove along the x=0 plane, top dimple at the stem
            g = math.exp(-(v.x / (r * 0.12)) ** 2) * (0.06 if kind != "nectarine" else 0.035) * r
            vv = v.copy(); vv -= Vector((0, 0, 0))
            n = v.normalized(); vv = v - n * g
            top = max(0.0, v.z / r) ** 6; vv -= n * top * 0.18 * r
            tipb = max(0.0, -v.z / r) ** 10; vv += Vector((0, 0, -1)) * tipb * 0.06 * r
            out.append(vv)
        V = [v - Vector((0, 0, r * 0.88)) for v in out]
        stem = 0.006
    elif kind in ("plum", "yplum", "gplum"):
        r = {"plum": 0.024, "yplum": 0.017, "gplum": 0.02}[kind]
        V, Fc = uv_sphere(r * 0.92, r * 0.88, r * 1.12, 22, 14)
        V = [v - v.normalized() * math.exp(-(v.x / (r * 0.1)) ** 2) * 0.03 * r - Vector((0, 0, r * 1.0)) for v in V]
        stem = 0.012
    elif kind == "cherry":
        r = 0.011
        V, Fc = uv_sphere(r, r, r * 0.92, 18, 12)
        V = [v - v.normalized() * max(0.0, v.z / r) ** 8 * 0.25 * r - Vector((0, 0, 0.034 + r * 0.8)) for v in V]
        stem = 0.034
    elif kind == "almond":
        r = 0.016
        V, Fc = uv_sphere(r * 0.75, r * 1.0, r * 1.7, 18, 14)
        V = [Vector((v.x, v.y, v.z - (max(0, -v.z / (r * 1.7)) ** 3) * 0.25 * r)) - Vector((0, 0, r * 1.6)) for v in V]
        stem = 0.006
    # stem: small 5-sided tube from origin down to the body top
    sv = len(V); rs = 0.0013 if kind != "cherry" else 0.0009
    for z in (0.002, -stem - 0.004):
        for k in range(5):
            a = 2 * math.pi * k / 5; V.append(Vector((math.cos(a) * rs + (0.003 if z < 0 and kind == "cherry" else 0), math.sin(a) * rs, z)))
    for k in range(5): Fc.append((sv + k, sv + (k + 1) % 5, sv + 5 + (k + 1) % 5, sv + 5 + k))
    return V, Fc

# ------------------------------------------------------------------ instance assembler with growth attributes
class Batch:
    """collects template instances into one mesh; per-vertex attributes piv (pivot), birth, life, col, mat index per face"""
    def __init__(self, name):
        self.name = name; self.V = []; self.Fc = []; self.piv = []; self.birth = []; self.life = []; self.col = []; self.fmat = []
    def add(self, tmpl, M, pivot, birth, life=99.0, col=(1, 1, 1), mat=0):
        V, Fc = tmpl[0], tmpl[1]; o = len(self.V)
        for v in V:
            self.V.append(M @ v); self.piv.append(pivot); self.birth.append(birth); self.life.append(life); self.col.append(col)
        for f in Fc:
            self.Fc.append(tuple(i + o for i in f)); self.fmat.append(mat)
    def build(self, mats, coll=None, parent=None):
        ob = new_mesh_obj(self.name, self.V, self.Fc, coll)
        me = ob.data
        for m in mats: me.materials.append(m)
        me.polygons.foreach_set("material_index", self.fmat)
        a = me.attributes.new("piv", 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set("vector", [c for p in self.piv for c in p])
        a = me.attributes.new("birth", 'FLOAT', 'POINT'); a.data.foreach_set("value", self.birth)
        a = me.attributes.new("life", 'FLOAT', 'POINT'); a.data.foreach_set("value", self.life)
        a = me.attributes.new("fcol", 'FLOAT_COLOR', 'POINT'); a.data.foreach_set("color", [c for p in self.col for c in (*p, 1.0)])
        if parent is not None:
            ob.parent = parent; ob.matrix_parent_inverse = parent.matrix_world.inverted()
        return ob

def growth_group():
    g = bpy.data.node_groups.get("C27_Grow")
    if g: return g
    g = bpy.data.node_groups.new("C27_Grow", 'GeometryNodeTree')
    g.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    s = g.interface.new_socket("Grow", in_out='INPUT', socket_type='NodeSocketFloat'); s.default_value = 1.0
    s = g.interface.new_socket("Ramp", in_out='INPUT', socket_type='NodeSocketFloat'); s.default_value = 0.12
    g.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, L = g.nodes, g.links
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    def attr(name, dt):
        n = N.new("GeometryNodeInputNamedAttribute"); n.data_type = dt; n.inputs["Name"].default_value = name; return n
    piv = attr("piv", 'FLOAT_VECTOR'); bi = attr("birth", 'FLOAT'); li = attr("life", 'FLOAT')
    pos = N.new("GeometryNodeInputPosition")
    def math_(op, a, b):
        n = N.new("ShaderNodeMath"); n.operation = op
        for k, x in enumerate((a, b)):
            if isinstance(x, (int, float)): n.inputs[k].default_value = x
            else: L.new(x, n.inputs[k])
        return n.outputs[0]
    # s_in = smoothstep((G - b)/ramp), s_out = 1 - smoothstep((G - b - life)/ramp)
    G = gi.outputs["Grow"]; R = gi.outputs["Ramp"]
    t_in = math_('DIVIDE', math_('SUBTRACT', G, bi.outputs["Attribute"]), R)
    t_out = math_('DIVIDE', math_('SUBTRACT', math_('SUBTRACT', G, bi.outputs["Attribute"]), li.outputs["Attribute"]), R)
    def smooth(t):
        mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = 'SMOOTHERSTEP'; mr.clamp = True
        L.new(t, mr.inputs["Value"]); return mr.outputs["Result"]
    s = math_('MULTIPLY', smooth(t_in), math_('SUBTRACT', 1.0, smooth(t_out)))
    d = N.new("ShaderNodeVectorMath"); d.operation = 'SUBTRACT'; L.new(pos.outputs[0], d.inputs[0]); L.new(piv.outputs["Attribute"], d.inputs[1])
    sc = N.new("ShaderNodeVectorMath"); sc.operation = 'SCALE'; L.new(d.outputs[0], sc.inputs[0]); L.new(s, sc.inputs["Scale"])
    ad = N.new("ShaderNodeVectorMath"); ad.operation = 'ADD'; L.new(sc.outputs[0], ad.inputs[0]); L.new(piv.outputs["Attribute"], ad.inputs[1])
    sp = N.new("GeometryNodeSetPosition"); L.new(gi.outputs["Geometry"], sp.inputs["Geometry"]); L.new(ad.outputs[0], sp.inputs["Position"])
    L.new(sp.outputs[0], go.inputs[0])
    return g

def add_grow(ob, keys=None, ramp=0.12):
    md = ob.modifiers.new("Grow", 'NODES'); md.node_group = growth_group()
    ids = {it.name: it.identifier for it in md.node_group.interface.items_tree if getattr(it, "in_out", "") == 'INPUT'}
    getattr(md.properties.inputs, ids["Ramp"]).value = ramp
    if keys: key_grow(ob, keys)
    return md

def key_grow(ob, keys, mod="Grow", sock="Grow"):
    md = ob.modifiers[mod]
    ids = {it.name: it.identifier for it in md.node_group.interface.items_tree if getattr(it, "in_out", "") == 'INPUT'}
    s = getattr(md.properties.inputs, ids[sock])
    for f, v in keys:
        s.value = v; ob.keyframe_insert('modifiers["%s"].properties.inputs.%s.value' % (mod, ids[sock]), frame=f)

def fcurves_of(idb):
    """Blender 5.x layered actions: iterate every F-curve of an ID's action"""
    ad = idb.animation_data
    if not ad or not ad.action: return []
    act = ad.action
    if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])):
        return list(act.fcurves)
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                out += list(cb.fcurves)
    return out

def ease_all(idb, interp='BEZIER', easing='AUTO'):
    for fc in fcurves_of(idb):
        for k in fc.keyframe_points:
            k.interpolation = interp
