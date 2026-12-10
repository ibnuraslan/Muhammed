"""NeverBathed v005, step 6 (director note on v004): matted clumped hair and beard instead of straw strands, clean nails.

blender -b NeverBathed_v004_60fps.blend --python 06_hair_clumps.py -- out.blend

- The old hermit's hair and beard were ~8k thin curve strands (white, stiff, spiky: "a broom head").
  They are replaced by SOLID CLUMP MESHES:
    * the strand roots are grouped into clumps (k-means: 250 hair clumps, 170 beard clumps);
    * each clump is a tapered, slightly flattened tube along the mean of its strands, re-grown under gravity:
      hair falls down the sides and back of the head (swept back so the face stays clear), the beard hangs
      dense over the chest, both about 1.6-1.9x the old strand length;
    * every point is pushed clear of the rest-pose body (head, face, neck, chest) by the clump radius + 4 mm;
    * matted dirty grey-brown material, darker at the roots, per-clump shade variation and fine strand grooves
      (bump 0.25), no grit. The clumps keep the strands' parenting (head bone), so they follow every head move.
  Gravity follows the head: for every shot where his head is pitched or rolled more than 14 deg, a shape key
  re-grows the same clumps under that shot's real gravity (tilt capped at 50 deg so hair never curtains the
  face), keyed (constant) for that shot only; the switch happens inside the whip at the shot change.
  In the bath (10b) the villager's hands rest on his shoulders: that shot's shape keeps every lock clear of them.
  The MakeHuman short hair cap under them stays as the scalp base, re-tinted to the same grey-brown.
- Dark nails: the old-skin texture paints the fingernails almost black. A nail mask (the body's own
  "fingernails" vertex group, copied to a float attribute) mixes in a clean pale nail colour.
"""
import bpy, sys, math, random
import numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

out = sys.argv[sys.argv.index("--") + 1]
OB = bpy.data.objects
rng = np.random.default_rng(31)
random.seed(31)

body = OB["AmouO.body"]
# rest surface of the body (basis + MPFB shape keys, no armature / masks / subdivision)
st = [(m, m.show_viewport) for m in body.modifiers]
for m, _ in st:
    m.show_viewport = False
dg = bpy.context.evaluated_depsgraph_get(); dg.update()
ev = body.evaluated_get(dg); em = ev.to_mesh()
BV = BVHTree.FromPolygons([v.co.copy() for v in em.vertices], [list(p.vertices) for p in em.polygons])
ev.to_mesh_clear()
for m, s in st:
    m.show_viewport = s


def strands(o):
    d = o.data
    P = np.array([p.position[:] for p in d.points])
    return [P[c.first_point_index:c.first_point_index + c.points_length] for c in d.curves]


def kmeans(X, k, it=12):
    C = X[rng.choice(len(X), k, replace=False)]
    for _ in range(it):
        lab = np.argmin(((X[:, None, :] - C[None, :, :]) ** 2).sum(-1), axis=1)
        for j in range(k):
            m = X[lab == j]
            if len(m):
                C[j] = m.mean(0)
    return lab


def push_out(p, clear):
    loc, nor, idx, dist = BV.find_nearest(V(p), 0.5)
    if loc is None:
        return V(p)
    d = V(p) - loc
    side = d.dot(nor)
    if side < clear:
        return loc + nor * clear
    return V(p)


def grow(member, kind, head_c, G=V((0, 0, -1)), SPH=()):
    """centerline of a clump (12 points), re-grown with gravity and pushed clear of the body"""
    M = np.mean(np.stack(member), axis=0)                    # mean strand, 6 points
    root = V(M[0]); segs = [V(M[i + 1]) - V(M[i]) for i in range(len(M) - 1)]
    L0 = sum(s.length for s in segs)
    if kind == "hair":
        L = L0 * RNG_L.uniform(1.6, 1.95)
        radial = V((root.x - head_c.x, root.y - head_c.y, 0.0))
        radial = radial.normalized() if radial.length > 1e-4 else V((0, 1, 0))
        target = (G * 0.9 + radial * 0.22 + V((0, 0.12, 0))).normalized()   # down the sides and back
        if root.y < head_c.y - 0.02:                                         # front: swept back over the top
            target = (V((math.copysign(0.35, root.x - head_c.x), 1.0, 0.0)) + G * 0.3).normalized()
    else:
        L = L0 * RNG_L.uniform(1.45, 1.75)
        target = (G + V((0, -0.22, 0))).normalized()                        # hangs over the chest
    n = 12; step = L / (n - 1)
    pts = [root]
    d0 = segs[0].normalized() if segs[0].length > 1e-6 else target
    for i in range(1, n):
        u = i / (n - 1)
        w = (0.25 + 0.7 * u) if kind == "hair" else (0.45 + 0.5 * u)
        k = min(len(segs) - 1, int(u * len(segs)))
        od = segs[k].normalized() if segs[k].length > 1e-6 else d0
        d = (od * (1 - w) + target * w).normalized()
        if kind == "hair" and (pts[-1] - head_c).dot(-G) > -0.06:
            # on the skull: lie along the scalp (drop most of the outward component), matted flat
            loc, nor, idx_, dist_ = BV.find_nearest(pts[-1], 0.3)
            if loc is not None and d.dot(nor) > 0:
                d = (d - nor * d.dot(nor) * 0.9).normalized()
        p = pts[-1] + d * step
        if kind == "hair" and p.y < head_c.y - 0.03 and p.z < head_c.z + 0.02 and abs(p.x - head_c.x) < 0.07:
            p.y = head_c.y - 0.03                                                         # never across the face
        r = radius_at(kind, u)
        p = push_out(p, r + 0.004)
        for c_, rad_ in SPH:                       # keep clear of another character's hands (10b)
            dv = p - c_
            if dv.length < rad_ + r:
                p = c_ + (dv.normalized() if dv.length > 1e-6 else V((0, 1, 0))) * (rad_ + r + 0.003)
        pts.append(p)
    return pts


def radius_at(kind, u, r0=None):
    r0 = r0 or (0.010 if kind == "hair" else 0.009)
    return r0 * (1.0 - 0.72 * u ** 1.3)


def tube(pts, r0, kind, shade, verts, faces, uvs, shades):
    """tapered, slightly flattened 7-sided tube along pts; returns nothing, appends to the buffers"""
    S = 7
    base = len(verts)
    n = len(pts)
    flat = RNG_T.uniform(0.55, 0.8)
    tw = RNG_T.uniform(-1.2, 1.2)
    prev_x = None
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        x = (prev_x - t * prev_x.dot(t)).normalized() if prev_x is not None else t.orthogonal().normalized()
        prev_x = x
        y = t.cross(x)
        u = i / (n - 1)
        r = r0 * (1.0 - 0.72 * u ** 1.3)
        for s in range(S):
            a = 2 * math.pi * s / S + tw * u
            off = x * (math.cos(a) * r) + y * (math.sin(a) * r * flat)
            verts.append(p + off)
            uvs.append((s / S, u))
            shades.append((shade, u))
    for i in range(n - 1):
        for s in range(S):
            a = base + i * S + s; b = base + i * S + (s + 1) % S
            c = base + (i + 1) * S + (s + 1) % S; d = base + (i + 1) * S + s
            faces.append((a, b, c, d))
    faces.append(tuple(base + (n - 1) * S + s for s in range(S)))       # tip cap


def hair_material():
    m = bpy.data.materials.new("M_MattedHair")
    m.use_nodes = True
    nt = m.node_tree; L = nt.links
    p = nt.nodes["Principled BSDF"]
    a_sh = nt.nodes.new("ShaderNodeAttribute"); a_sh.attribute_name = "clump_shade"
    a_u = nt.nodes.new("ShaderNodeAttribute"); a_u.attribute_name = "along"
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position = 0.0; e[0].color = (0.085, 0.068, 0.05, 1)
    e[1].position = 1.0; e[1].color = (0.22, 0.185, 0.14, 1)
    L.new(a_sh.outputs["Fac"], ramp.inputs["Fac"])
    rootdark = nt.nodes.new("ShaderNodeMapRange")
    rootdark.inputs["From Min"].default_value = 0.0; rootdark.inputs["From Max"].default_value = 0.35
    rootdark.inputs["To Min"].default_value = 0.55; rootdark.inputs["To Max"].default_value = 1.0
    L.new(a_u.outputs["Fac"], rootdark.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1.0
    L.new(ramp.outputs["Color"], mul.inputs[6]); L.new(rootdark.outputs[0], mul.inputs[7])
    L.new(mul.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.62
    # fine strand grooves running along each clump
    uv = nt.nodes.new("ShaderNodeUVMap")
    wave = nt.nodes.new("ShaderNodeTexWave"); wave.wave_type = 'BANDS'; wave.bands_direction = 'X'
    wave.inputs["Scale"].default_value = 3.5; wave.inputs["Distortion"].default_value = 2.0; wave.inputs["Detail"].default_value = 1.0
    L.new(uv.outputs["UV"], wave.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25; bump.inputs["Distance"].default_value = 0.002
    L.new(wave.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], p.inputs["Normal"])
    return m


MAT = hair_material()
sc = bpy.context.scene
rig = OB["AmouO"]
starts = sorted(m.frame for m in sc.timeline_markers) + [sc.frame_end + 1]


def head_gravity(f):
    """world down, expressed in the hair's rest space for the head pose at frame f"""
    sc.frame_set(f)
    pb = rig.pose.bones["head"]
    R = (rig.matrix_world.to_3x3() @ pb.matrix.to_3x3() @ pb.bone.matrix_local.to_3x3().inverted())
    return (R.inverted() @ V((0, 0, -1))).normalized()


# shots where the old hermit is on screen with his head pitched or rolled > 14 deg get their own gravity shape
SHOT_G = []
for a, b in zip(starts[:-1], starts[1:]):
    g = head_gravity((a + b) // 2)
    sc.frame_set((a + b) // 2)
    vis = abs(rig.location.x) < 50 and not OB["AmouO.body"].hide_render
    ang = math.degrees(g.angle(V((0, 0, -1))))
    if vis and ang > 14:
        # at most 50 deg of tilt, so hair hanging off a bowed head never curtains the face (LESSONS: faces read)
        down = V((0, 0, -1))
        if ang > 50:
            g = down.slerp(g, 50.0 / ang).normalized()
        SHOT_G.append((a, b - 1, g, round(ang)))
# 10b: the villager's hands rest on the hermit's shoulders -> a shape for that shot with the locks kept clear of
# his hand bones (spheres in the hair's rest space)
HANDS = {}
for a, b in zip(starts[:-1], starts[1:]):
    sc.frame_set((a + b) // 2)
    v1 = OB["V1"]
    if abs(v1.location.x) > 50 or abs(rig.location.x) > 50:
        continue
    hp = []
    for f in (a, (a + b) // 2, b - 1):
        sc.frame_set(f)
        Mh = OB["AmouO.hair"].matrix_world.inverted()
        dvec = []
        for bn in [x.name for x in v1.pose.bones if x.name.startswith(("finger", "wrist", "metacarpal"))]:
            pb_ = v1.pose.bones[bn]
            for q in (pb_.head, pb_.tail):
                hp.append((Mh @ (v1.matrix_world @ q), 0.022 if bn.startswith("finger") else 0.035))
    HANDS[(a, b - 1)] = hp
if HANDS:
    have = {(a, b) for a, b, g, ang in SHOT_G}
    for (a, b) in HANDS:
        if (a, b) not in have:
            SHOT_G.append((a, b, head_gravity((a + b) // 2), 0))
print("GRAVITY_SHAPES", [(a, b, ang) for a, b, g, ang in SHOT_G], "hand-clear shots", list(HANDS))
report = {}
for src_name, kind, k, r0 in (("AmouO.hair", "hair", 250, 0.0125), ("AmouO.beard", "beard", 170, 0.0095)):
    src = OB[src_name]
    S = strands(src)
    roots = np.array([s[0] for s in S])
    dd = sorted(BV.find_nearest(V(r))[3] for r in roots[::25])
    print("ROOT_TO_BODY", src_name, "median %.4f m" % dd[len(dd) // 2])
    lab = kmeans(roots, k)
    head_c = V(roots.mean(0))
    shapes = []
    for gi, (G, SPH) in enumerate([(V((0, 0, -1)), ())] + [(g, HANDS.get((a, b), ())) for a, b, g, ang in SHOT_G]):
        verts, faces, uvs, shades = [], [], [], []
        for j in range(k):
            mem = [S[i] for i in np.where(lab == j)[0]]
            if not mem:
                continue
            RNG_L = random.Random(1000 + j); RNG_T = random.Random(5000 + j)
            globals()["RNG_L"] = RNG_L; globals()["RNG_T"] = RNG_T
            pts = grow(mem, kind, head_c, G, SPH)
            rr = r0 * random.Random(9000 + j).uniform(0.8, 1.2)
            sh = random.Random(7000 + j).random()
            tube(pts, rr, kind, sh, verts, faces, uvs, shades)
        shapes.append((verts, faces, uvs, shades))
    verts, faces, uvs, shades = shapes[0]
    me = bpy.data.meshes.new(src_name + "_clumps")
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            uvl.data[li].uv = uvs[me.loops[li].vertex_index]
    a1 = me.attributes.new("clump_shade", 'FLOAT', 'POINT'); a2 = me.attributes.new("along", 'FLOAT', 'POINT')
    a1.data.foreach_set("value", [s_[0] for s_ in shades]); a2.data.foreach_set("value", [s_[1] for s_ in shades])
    for poly in me.polygons:
        poly.use_smooth = True
    me.materials.append(MAT)
    o = bpy.data.objects.new(src_name + "Clumps", me)
    for c in src.users_collection:
        c.objects.link(o)
    o.parent = src.parent; o.parent_type = src.parent_type; o.parent_bone = src.parent_bone
    o.matrix_parent_inverse = src.matrix_parent_inverse.copy()
    o.matrix_local = src.matrix_local.copy()
    if SHOT_G:
        o.shape_key_add(name="Basis", from_mix=False)
        for (a, b, g, ang), (vv, ff, uu, ss_) in zip(SHOT_G, shapes[1:]):
            kb = o.shape_key_add(name="gravity_%d_%d" % (a, b), from_mix=False)
            for i_, v_ in enumerate(vv):
                kb.data[i_].co = v_
            for f, val in ((1, 0.0), (a, 1.0), (b + 1, 0.0)):
                kb.value = val; kb.keyframe_insert("value", frame=f)
        for fc in (me.shape_keys.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if me.shape_keys.animation_data else []):
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT'
    sd = o.modifiers.new("Subdivision", 'SUBSURF'); sd.levels = 1; sd.render_levels = 1
    o.hide_render = src.hide_render; o.hide_viewport = src.hide_viewport
    report[src_name] = (len(S), k, len(verts), len(SHOT_G))
    bpy.data.objects.remove(src, do_unlink=True)
print("CLUMPS", report)

# the MakeHuman short-hair cap under the clumps: same grey-brown, so no bright scalp shows between clumps
m = bpy.data.materials.get("PrisonerOld.short02")
if m:
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            for l in list(n.inputs["Base Color"].links):
                m.node_tree.links.remove(l)
            n.inputs["Base Color"].default_value = (0.13, 0.105, 0.08, 1)
            n.inputs["Roughness"].default_value = 0.7

# ---------------------------------------------------------------- clean nails (both hermit bodies)
for bn, mn in (("AmouO.body", "PrisonerOld.body"), ("AmouY.body", "Prisoner.body")):
    b = OB[bn]; g = b.vertex_groups.get("fingernails")
    if g is None:
        continue
    w = np.zeros(len(b.data.vertices), np.float32)
    for v in b.data.vertices:
        for e in v.groups:
            if e.group == g.index:
                w[v.index] = e.weight
    at = b.data.attributes.get("nailmask") or b.data.attributes.new("nailmask", 'FLOAT', 'POINT')
    at.data.foreach_set("value", w.tolist())
    grp = next(n for n in bpy.data.materials[mn].node_tree.nodes if n.type == 'GROUP').node_tree
    p = next(n for n in grp.nodes if n.type == 'BSDF_PRINCIPLED')
    bc = p.inputs["Base Color"]
    srcs = bc.links[0].from_socket
    an = grp.nodes.new("ShaderNodeAttribute"); an.attribute_name = "nailmask"
    mx = grp.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
    grp.links.new(an.outputs["Fac"], mx.inputs[0]); grp.links.new(srcs, mx.inputs[6])
    mx.inputs[7].default_value = (0.62, 0.42, 0.36, 1)
    grp.links.new(mx.outputs[2], bc)
    print("NAILS", bn, int((w > 0.5).sum()), "nail verts")

bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("HAIR_OK", out)
