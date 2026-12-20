"""VEYR — procedural articulated hands for close inserts (080).

The 22-bone final rigs have mitten hands (one bone, no fingers), which read as a blob in a hand insert.  This module
builds a real hand mesh — palm with thenar pad, four jointed fingers + an opposable thumb, fingernails and a sleeve /
forearm — as lofted rings with subdivision.  Finger poses are shape keys on one topology (the generator is
deterministic), so a pose change is just a keyed shape-key value.

Hand space (right hand): origin at the wrist crease, +Y toward the fingertips, +Z = back of the hand, palm faces -Z,
thumb on -X.  Left hands are the X mirror.  `place_hand()` keys an object's world matrix from (wrist, forward, back).
"""
import math
import bpy, bmesh
from mathutils import Vector, Matrix, Quaternion

R = math.radians

# ---------------------------------------------------------------- anatomy (adult female right hand, metres)
FINGERS = {   # knuckle (x, y, z), segment lengths, base radius, spread (deg about Z, + = toward pinky side)
    "index":  ((-0.0255, 0.091, 0.002), (0.041, 0.024, 0.019), 0.0090, -4.0),
    "middle": ((-0.0080, 0.095, 0.004), (0.045, 0.028, 0.020), 0.0094, 0.0),
    "ring":   ((0.0100, 0.091, 0.002), (0.042, 0.026, 0.019), 0.0087, 4.0),
    "pinky":  ((0.0265, 0.083, -0.002), (0.033, 0.020, 0.017), 0.0077, 9.0),
}
THUMB_BASE = Vector((-0.019, 0.022, -0.009))
THUMB_LEN = (0.036, 0.031, 0.026)
THUMB_RAD = (0.0130, 0.0104, 0.0095, 0.0080)
PALM = [  # y, half width, half thickness, z centre
    (-0.035, 0.0225, 0.0165, 0.000), (0.000, 0.0250, 0.0150, 0.000), (0.035, 0.0330, 0.0145, -0.0010),
    (0.066, 0.0375, 0.0130, -0.0006), (0.084, 0.0360, 0.0115, 0.0005), (0.095, 0.0300, 0.0090, 0.0010)]

POSES = {
    # per finger: (curl at knuckle, mid joint, end joint) deg toward the palm; thumb: dict
    "relax": {"index": (14, 20, 10), "middle": (18, 24, 12), "ring": (22, 26, 12), "pinky": (26, 28, 12),
              "thumb": {"abd": 22, "flex": 14, "c1": 12, "c2": 10}},
    "pinch": {"index": (40, 44, 16), "middle": (46, 54, 24), "ring": (56, 62, 28), "pinky": (64, 66, 28),
              "thumb": "solve"},
    "open":  {"index": (6, 8, 4), "middle": (8, 10, 5), "ring": (10, 12, 6), "pinky": (12, 14, 6),
              "thumb": {"abd": 10, "flex": 4, "c1": 6, "c2": 4}},
    "cup":   {"index": (22, 26, 12), "middle": (24, 28, 14), "ring": (26, 30, 14), "pinky": (30, 32, 14),
              "thumb": {"abd": 30, "flex": 22, "c1": 14, "c2": 10}},
    "flat":  {"index": (2, 3, 2), "middle": (2, 3, 2), "ring": (3, 4, 2), "pinky": (4, 4, 2),
              "thumb": {"abd": 6, "flex": 2, "c1": 2, "c2": 2}},
    "press": {"index": (-6, 6, 10), "middle": (-6, 6, 10), "ring": (-4, 6, 10), "pinky": (-2, 8, 10),
              "thumb": {"abd": 6, "flex": 0, "c1": 2, "c2": 6}},
}


def _rot(v, axis, deg):
    return Quaternion(axis.normalized(), R(deg)) @ v


def _chain(base, d0, up0, lens, curls, pre=0.0):
    """points + frames along a jointed digit.  Each joint rotates the direction toward -up (palm)."""
    d = d0.normalized(); up = (up0 - up0.dot(d) * d).normalized()
    pts = []
    p = base - d * pre
    pts.append((p.copy(), d.copy(), up.copy(), 0, 0.0))
    p = base.copy()
    for j, (L, c) in enumerate(zip(lens, curls)):
        side = d.cross(up)
        dn = _rot(d, side, -c); upn = _rot(up, side, -c)
        # joint ring uses the averaged direction
        dj = (d + dn).normalized(); uj = (up + upn).normalized()
        pts.append((p.copy(), dj, uj, j, 0.0))
        d, up = dn, upn
        fr = (0.5,) if j < len(lens) - 1 else (0.45, 0.78, 0.95)
        for f in fr:
            pts.append((p + d * (L * f), d.copy(), up.copy(), j, f))
        p = p + d * L
    return pts, p, d, up


def _ring(bm, c, d, up, rx, rz, n, wobble=None):
    side = d.cross(up).normalized(); up2 = side.cross(d).normalized()
    vs = []
    for k in range(n):
        a = 2 * math.pi * k / n
        r = 1.0 + (wobble(a) if wobble else 0.0)
        vs.append(bm.verts.new(c + side * (math.cos(a) * rx * r) + up2 * (math.sin(a) * rz * r)))
    return vs


def _loft(bm, rings, cap0=True, tip=None, mat=0):
    faces = []
    for a, b in zip(rings[:-1], rings[1:]):
        n = len(a)
        for k in range(n):
            faces.append(bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])))
    if cap0:
        faces.append(bm.faces.new(list(reversed(rings[0]))))
    if tip is not None:
        tv = bm.verts.new(tip); last = rings[-1]; n = len(last)
        for k in range(n):
            faces.append(bm.faces.new((last[k], last[(k + 1) % n], tv)))
    for f in faces: f.material_index = mat
    return faces


def _digit(bm, pts, radii_fn, n=10, flat=0.86, nail=None, tip_extra=0.6):
    rings = []
    for (p, d, up, j, f) in pts:
        r = radii_fn(j, f)
        rings.append(_ring(bm, p, d, up, r, r * flat, n))
    p, d, up, j, f = pts[-1]
    r = radii_fn(j, f)
    _loft(bm, rings, cap0=True, tip=p + d * r * tip_extra - up * r * 0.15)
    if nail:
        # nail plate on the back of the distal segment, wrapped to the finger's curvature
        (p0, d0, up0, _, _), (p1, d1, up1, _, _) = pts[-3], pts[-1]
        c = p0.lerp(p1, 0.62); dd = (d0 + d1).normalized(); uu = (up0 + up1).normalized()
        side = dd.cross(uu).normalized()
        rr = radii_fn(2, 0.7)
        hl, hw = nail * 1.0, rr * 0.78
        rings2 = []
        for sc, lift in ((1.0, 0.00035), (0.93, 0.0006), (0.55, 0.00085)):
            ring = []
            for k in range(12):
                a = 2 * math.pi * k / 12
                x = math.cos(a) * hw * sc; y = math.sin(a) * hl * sc
                sag = rr - math.sqrt(max(rr * rr - x * x, 0.0))
                ring.append(bm.verts.new(c + side * x + dd * y + uu * (rr * flat - sag + lift)))
            rings2.append(ring)
        fs = _loft(bm, rings2, cap0=False, mat=1)
        cv = bm.verts.new(c + uu * (rr * flat + 0.001))
        last = rings2[-1]
        for k in range(12):
            f_ = bm.faces.new((last[k], last[(k + 1) % 12], cv)); f_.material_index = 1


def thumb_chain(t):
    d0 = Vector((-0.55, 0.80, -0.22)).normalized(); up0 = Vector((-0.87, 0.0, 0.5))
    for axis, deg in ((Vector((0, 0, 1)), -t["flex"]), (Vector((0, 1, 0)), -t["abd"])):
        d0 = _rot(d0, axis, deg); up0 = _rot(up0, axis, deg)
    return _chain(THUMB_BASE, d0, up0, THUMB_LEN, (t.get("c0", 0.0), t["c1"], t["c2"]), pre=0.006)


def solve_thumb(target, gap=0.0135):
    """grid search for a thumb pose whose tip pad meets `target` (opposition / pinch)"""
    best = None
    for abd in range(0, 85, 5):
        for flex in range(0, 75, 5):
            for c1 in range(0, 45, 5):
                t = {"abd": abd, "flex": flex, "c0": 6, "c1": c1, "c2": c1 * 0.8}
                _, tip, _, _ = thumb_chain(t)
                e = abs((tip - target).length - gap) + 0.00002 * (abd + flex + c1)
                if best is None or e < best[0]: best = (e, t)
    return best[1]


def build_geometry(pose, sleeve=None, forearm=0.0):
    """bmesh of one pose (right hand).  Returns (bm, pinch_point, palm_centre)."""
    P = POSES[pose]
    bm = bmesh.new()
    # palm: elliptic loft with a padded underside
    rings = []
    y0 = PALM[0][0] - forearm
    prof = ([(y0, PALM[0][1] * 1.08, PALM[0][2] * 1.08, 0.0)] if forearm > 0 else []) + PALM
    for (y, hw, ht, zc) in prof:
        def wob(a, y=y):
            s = math.sin(a)
            pad = 0.10 * max(0.0, -s) if y > 0.02 else 0.0          # fleshier palm side
            return pad
        rings.append(_ring(bm, Vector((0, y, zc)), Vector((0, 1, 0)), Vector((0, 0, 1)), hw, ht, 16, wob))
    _loft(bm, rings, cap0=True, tip=Vector((0, PALM[-1][0] + 0.006, 0.001)))
    # thenar pad (thumb's fleshy base) as a short fat loft
    th = [(Vector((-0.008, 0.012, -0.008)), 0.013, 0.010), (Vector((-0.016, 0.030, -0.011)), 0.0145, 0.0115),
          (Vector((-0.021, 0.046, -0.010)), 0.011, 0.009)]
    tr = [_ring(bm, c, Vector((-0.3, 1, 0)), Vector((0, 0, 1)), a, b, 10) for c, a, b in th]
    _loft(bm, tr, cap0=True, tip=Vector((-0.022, 0.056, -0.009)))
    tips = {}
    for nm, (k, lens, r0, spread) in FINGERS.items():
        base = Vector(k)
        d0 = _rot(Vector((0, 1, 0)), Vector((0, 0, 1)), -spread)
        pts, tip, dl, ul = _chain(base, d0, Vector((0, 0, 1)), lens, P[nm], pre=0.02)
        tips[nm] = (tip, dl, ul)

        def rad(j, f, r0=r0):
            prof_ = [(1.0, 0.92), (0.90, 0.82), (0.80, 0.66)]
            a, b = prof_[j]
            r = a + (b - a) * f
            if f == 0.0: r *= 1.05                     # knuckle swell
            return r0 * r
        _digit(bm, pts, rad, nail=lens[2] * 0.36)
    # thumb: metacarpal from the thenar pad; abd swings it under the palm, flex across toward the fingers
    t = P["thumb"]
    if t == "solve":
        it_, idl, iul = tips["index"]
        t = solve_thumb(it_ - iul * 0.004)
    pts, ttip, td, tu = thumb_chain(t)
    def trad(j, f):
        a, b = THUMB_RAD[j], THUMB_RAD[j + 1]
        return a + (b - a) * f
    _digit(bm, pts, trad, nail=THUMB_LEN[2] * 0.4, flat=0.82)
    # sleeve (cuff + forearm cloth)
    if sleeve:
        y_a, y_b, r_a, r_b = sleeve
        srings = []
        for i in range(7):
            u = i / 6
            y = y_a + (y_b - y_a) * u
            r = r_a + (r_b - r_a) * u
            srings.append(_ring(bm, Vector((0, y, -0.001)), Vector((0, 1, 0)), Vector((0, 0, 1)), r * 1.12, r * 0.92, 14,
                                lambda a, u=u: 0.06 * math.sin(5 * a + 2.0 * u) + 0.03 * math.sin(3 * a + 1)))
        fs = _loft(bm, srings, cap0=False, mat=2)
        # turned-back cuff: a lip at the front edge
        lip = _ring(bm, Vector((0, y_a - 0.004, -0.001)), Vector((0, 1, 0)), Vector((0, 0, 1)), r_a * 1.0, r_a * 0.8, 14)
        n = len(lip); a = srings[0]
        for k in range(n):
            f_ = bm.faces.new((lip[k], lip[(k + 1) % n], a[(k + 1) % n], a[k])); f_.material_index = 2
    it, _, iu = tips["index"]
    pinch = it.lerp(ttip, 0.5)
    palm_c = Vector((0.004, 0.058, -0.016))
    return bm, pinch, palm_c


def skin_material(name, col=(0.68, 0.42, 0.33), rough=0.48, sss=0.22):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    for nm, v in (("Subsurface Weight", sss), ("Subsurface Scale", 0.004)):
        if nm in b.inputs: b.inputs[nm].default_value = v
    if "Subsurface Radius" in b.inputs: b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
    # subtle skin mottling + redder knuckle/fingertip tone via noise
    tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 260.0; nz.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*col, 1)
    mix.inputs["B"].default_value = (col[0] * 1.02, col[1] * 0.80, col[2] * 0.78, 1)
    fac = nt.nodes.new("ShaderNodeMapRange")
    fac.inputs["From Min"].default_value = 0.35; fac.inputs["From Max"].default_value = 0.7
    fac.inputs["To Max"].default_value = 0.55
    nt.links.new(nz.outputs["Fac"], fac.inputs["Value"]); nt.links.new(fac.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.0004
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def flat_material(name, col, rough=0.7, sheen=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    if sheen and "Sheen Weight" in b.inputs: b.inputs["Sheen Weight"].default_value = sheen
    return m


def build_hand(name, coll, poses=("relax", "pinch", "open"), left=False, scale=1.0, skin=None, sleeve=None,
               sleeve_mat=None, forearm=0.0):
    """mesh object with one shape key per extra pose.  obj['pinch_<pose>'] / obj['palm'] hold hand-space points
    (already scaled/mirrored)."""
    skin = skin or skin_material("HandSkin")
    nail = flat_material(skin.name + "_nail", (0.56, 0.30, 0.22), rough=0.3)
    sl = sleeve_mat or flat_material("SleeveWool", (0.025, 0.024, 0.03), rough=0.9, sheen=0.3)
    me = bpy.data.meshes.new(name)
    data = {}
    for i, pz in enumerate(poses):
        bm, pinch, palm = build_geometry(pz, sleeve, forearm)
        if left:
            for v in bm.verts: v.co.x = -v.co.x
            bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
            pinch = Vector((-pinch.x, pinch.y, pinch.z)); palm = Vector((-palm.x, palm.y, palm.z))
        for v in bm.verts: v.co *= scale
        if i == 0:
            bm.to_mesh(me); base_n = len(me.vertices)
        else:
            co = [v.co.copy() for v in bm.verts]
            assert len(co) == base_n, (pz, len(co), base_n)
            data[pz] = co
        bm.free()
        data["pinch_" + pz] = pinch * scale
        data["palm"] = palm * scale
    for p in me.polygons: p.use_smooth = True
    for m in (skin, nail, sl): me.materials.append(m)
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    ob.shape_key_add(name="Basis", from_mix=False); ob["basis_pose"] = poses[0]
    for pz in poses[1:]:
        kb = ob.shape_key_add(name=pz, from_mix=False); kb.value = 0.0
        for v, c in zip(kb.data, data[pz]): v.co = c
    for k, v in data.items():
        if isinstance(v, Vector): ob[k] = list(v)
    sd = ob.modifiers.new("sub", "SUBSURF"); sd.levels = 1; sd.render_levels = 2
    return ob


def pose_point(ob, weights, which="pinch"):
    """hand-space point for a shape-key blend (weights: pose -> value; basis = first pose)"""
    if which == "palm": return Vector(ob["palm"])
    kbs = ob.data.shape_keys.key_blocks
    base = Vector(ob[f"{which}_{ob['basis_pose']}"])
    acc = base.copy()
    for kb in kbs[1:]:
        acc += (Vector(ob[f"{which}_{kb.name}"]) - base) * float(weights.get(kb.name, 0.0))
    return acc


def hand_matrix(wrist, fwd, back, scale=1.0):
    y = Vector(fwd).normalized()
    z = Vector(back); z = (z - z.dot(y) * y)
    if z.length < 1e-6: z = Vector((0, 0, 1)) - y.z * y
    z.normalize(); x = y.cross(z).normalized()
    M = Matrix((x, y, z)).transposed().to_4x4()
    M.translation = wrist
    return M


def key_hand(ob, frame, M, weights):
    loc, rot, _ = M.decompose()
    ob.location = loc; ob.rotation_mode = "QUATERNION"
    q = rot
    prev = ob.get("_q")
    if prev is not None and Quaternion(prev).dot(q) < 0: q = -q
    ob["_q"] = list(q)
    ob.rotation_quaternion = q
    ob.keyframe_insert("location", frame=frame); ob.keyframe_insert("rotation_quaternion", frame=frame)
    for kb in ob.data.shape_keys.key_blocks[1:]:
        kb.value = float(weights.get(kb.name, 0.0))
        kb.keyframe_insert("value", frame=frame)


def hide_mitten(mesh_ob, side="R", thr=0.5):
    """remove the rig's mitten hand from the render (vertices skinned mostly to hand.<side>)"""
    if f"hand.{side}" not in mesh_ob.vertex_groups: return
    m = mesh_ob.modifiers.new(f"nohand_{side}", "MASK")
    m.mode = "VERTEX_GROUP"; m.vertex_group = f"hand.{side}"; m.invert_vertex_group = True; m.threshold = thr
