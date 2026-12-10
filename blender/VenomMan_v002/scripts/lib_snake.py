# VenomMan v001: procedural, RIGGED snakes (cobra, black mamba, western diamondback rattlesnake).
# Each snake = one skinned mesh (tapered body, shaped head with a real split mouth, belly plates, scale bump)
# + an armature of NB parentless bones along the spine + a jaw bone; fangs, tongue, eyes and the rattle are
# parented to bones. Motion is baked per frame from a centre-line shape (head tip -> tail tip), so every
# pose (coil, rear, strike, bite, slither) is a real bend of the whole body, never a stiff tube.
import bpy, bmesh, math
from mathutils import Vector, Matrix, Quaternion

NB = 44            # spine bones
NV = 24            # verts per ring (+2 mouth-split duplicates)

def _smooth(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

class SnakeSpec:
    def __init__(self, name, L, R, kind):
        self.name, self.L, self.R, self.kind = name, L, R, kind
        self.hl = {"cobra": 0.060, "mamba": 0.056, "rattle": 0.070}[kind] * L     # head length
        self.hw = {"cobra": 1.20, "mamba": 1.05, "rattle": 1.60}[kind]              # head half-width / R

def _width(sp, s):
    """half-width and half-height of the body at arclength s (from the snout tip)"""
    L, R, hl = sp.L, sp.R, sp.hl
    if s <= hl:
        u = s / hl
        hw = sp.hw * R
        # a clear wedge: narrow rounded snout widening straight back to the jaw hinge, then a pinched neck
        if sp.kind == "rattle":          # broad triangular viper head
            w = hw * (0.22 + 0.78 * (u / 0.82) ** 0.9) if u < 0.82 else hw * (1.0 - 0.50 * _smooth((u - 0.82) / 0.18))
        elif sp.kind == "mamba":         # long coffin-shaped head
            w = hw * (0.38 + 0.62 * (u / 0.75)) if u < 0.75 else hw * (1.0 - 0.22 * _smooth((u - 0.75) / 0.25))
        else:
            w = hw * (0.32 + 0.68 * (u / 0.78)) if u < 0.78 else hw * (1.0 - 0.28 * _smooth((u - 0.78) / 0.22))
        w *= (0.45 + 0.55 * math.sqrt(min(1.0, u / 0.08)))        # rounded snout tip
        h = w * (0.66 if sp.kind != "rattle" else 0.52)
        h *= (0.72 + 0.28 * _smooth(u / 0.7))
        return w, h
    neck = 0.72 * R if sp.kind != "rattle" else 0.62 * R
    s2 = s - hl
    if s2 < 0.25 * L:
        w = neck + (R - neck) * _smooth(s2 / (0.25 * L))
    elif s < 0.62 * L:
        w = R
    else:
        u = (s - 0.62 * L) / (0.38 * L)
        tipr = 0.16 * R if sp.kind == "rattle" else 0.03 * R
        w = tipr + (R - tipr) * (1 - u) ** 1.25
    return w, w * 0.86

def _ring_s(sp, n_head=16, n_body=120):
    ss = [sp.hl * (i / n_head) ** 1.0 for i in range(n_head)]
    ss[0] = sp.hl * 0.012
    for i in range(n_body + 1):
        ss.append(sp.hl + (sp.L - sp.hl) * (i / n_body))
    return ss

def build_snake(sp, mats, coll):
    """mats: dict body (scale material), eye, fang, tongue, rattle. Returns (rig, mesh)."""
    L, hl = sp.L, sp.hl
    me = bpy.data.meshes.new(sp.name + "_mesh"); ob = bpy.data.objects.new(sp.name + "_mesh", me); coll.objects.link(ob)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    ss = _ring_s(sp)
    mouth_end = hl * 0.98
    TH_M = -0.22                       # mouth line just under the equator
    # ring angles: start at the belly (-pi/2), go round; duplicates at the two mouth angles
    angs = []
    for i in range(NV):
        angs.append(-math.pi / 2 + 2 * math.pi * i / NV)
    # insert mouth split angles (right side TH_M, left side pi - TH_M) as duplicate pairs
    tr, tl = TH_M, math.pi - TH_M
    full = []
    for a in angs:
        full.append((a, None))
    full += [(tr, "lo"), (tr, "up"), (tl, "up"), (tl, "lo")]
    full.sort(key=lambda x: (x[0], 0 if x[1] == "lo" else 1) if x[0] < 0 else (x[0], 0 if x[1] == "up" else 1))
    rings = []
    for k, s in enumerate(ss):
        w, h = _width(sp, s)
        ring = []
        for a, tag in full:
            ca, sa = math.cos(a), math.sin(a)
            z = h * sa if sa > 0 else h * 0.80 * (-(abs(sa) ** 0.75))     # flatter belly
            x = w * ca
            if s < hl and sa > 0:                                           # flat crown, squared canthus, brow ridge
                u_ = s / hl
                z = h * (sa ** 0.45)
                x = w * math.copysign(abs(ca) ** 0.8, ca)
                brow = (0.10 if sp.kind == "rattle" else 0.05) * math.exp(-((u_ - 0.42) / 0.16) ** 2)
                z += h * brow * math.exp(-((abs(ca) - 0.62) / 0.22) ** 2)
            if s < hl and sa <= 0:                                          # narrower lower jaw
                x *= 0.88
            v = bm.verts.new((x, s, z))
            ring.append((v, a, tag))
        rings.append(ring)
    bm.verts.ensure_lookup_table()
    nr = len(full)
    # faces between rings; skip faces that bridge the two mouth duplicates (the lips) inside the mouth region
    def is_bridge(i):
        ta, tb = full[i][1], full[(i + 1) % nr][1]
        return ta is not None and tb is not None and full[i][0] == full[(i + 1) % nr][0]
    faces = []
    for k in range(len(ss) - 1):
        for i in range(nr):
            j = (i + 1) % nr
            if is_bridge(i) and ss[k] < mouth_end:
                continue
            f = bm.faces.new((rings[k][i][0], rings[k][j][0], rings[k + 1][j][0], rings[k + 1][i][0]))
            faces.append((f, k, i))
    # snout caps: the upper shell and the lower shell each closed by a fan to their own tip vertex
    s0 = ss[0]
    w0, h0 = _width(sp, s0)
    tip_up = bm.verts.new((0, -0.002 * L, h0 * 0.25)); tip_lo = bm.verts.new((0, -0.001 * L, -h0 * 0.35))
    def side_of(i):          # upper or lower shell of ring index i
        a, tag = full[i]
        if tag == "up": return "up"
        if tag == "lo": return "lo"
        return "up" if TH_M < a < math.pi - TH_M else "lo"
    for i in range(nr):
        j = (i + 1) % nr
        if is_bridge(i): continue
        si, sj = side_of(i), side_of(j)
        if si != sj: continue
        tip = tip_up if si == "up" else tip_lo
        bm.faces.new((rings[0][j][0], rings[0][i][0], tip))
    # tail tip
    tail = bm.verts.new((0, L + 0.004 * L, 0))
    for i in range(nr):
        j = (i + 1) % nr
        if is_bridge(i): continue
        try: bm.faces.new((rings[-1][i][0], rings[-1][j][0], tail))
        except ValueError: pass
    # weld the mouth duplicates behind the mouth
    weld = []
    for k, s in enumerate(ss):
        if s >= mouth_end:
            weld += [v for v, a, tag in rings[k] if tag is not None]
    bmesh.ops.remove_doubles(bm, verts=weld, dist=1e-6)
    # UVs: u around (0 = belly), v along
    for f in bm.faces:
        for lp in f.loops:
            co = lp.vert.co
            a = math.atan2(co.z, co.x)
            u = ((a + math.pi / 2) / (2 * math.pi)) % 1.0
            lp[uvl].uv = (u, co.y / L)
    for f in bm.faces: f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    me.materials.append(mats["body"])
    # ---- armature
    arm = bpy.data.armatures.new(sp.name + "_arm"); rig = bpy.data.objects.new(sp.name, arm); coll.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    for o in bpy.context.selected_objects: o.select_set(False)
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    joints = bone_joints(sp)
    for i in range(NB):
        b = arm.edit_bones.new("sp%02d" % i); b.head = (0, joints[i], 0); b.tail = (0, joints[i + 1], 0); b.roll = 0.0
    jw = arm.edit_bones.new("jaw"); jw.head = (0, hl * 0.95, -0.15 * _width(sp, hl * 0.8)[1]); jw.tail = (0, 0.0, jw.head[2]); jw.roll = 0.0
    jw.parent = arm.edit_bones["sp00"]
    bpy.ops.object.mode_set(mode='OBJECT')
    # ---- weights: smooth along the spine; the lower head shell to the jaw
    vgs = [ob.vertex_groups.new(name="sp%02d" % i) for i in range(NB)]
    vj = ob.vertex_groups.new(name="jaw")
    mids = [(joints[i] + joints[i + 1]) / 2 for i in range(NB)]
    for v in me.vertices:
        y = v.co.y
        if y < joints[1]:
            vgs[0].add([v.index], 1.0, 'REPLACE')
        else:
            # linear between bone mid points
            k = 0
            while k < NB - 1 and mids[k + 1] < y: k += 1
            if k >= NB - 1:
                vgs[NB - 1].add([v.index], 1.0, 'REPLACE')
            else:
                u = (y - mids[k]) / max(1e-6, mids[k + 1] - mids[k]); u = max(0.0, min(1.0, u))
                vgs[k].add([v.index], 1 - u, 'REPLACE'); vgs[k + 1].add([v.index], u, 'REPLACE')
    # lower shell inside the mouth region -> jaw (pure), fading back to sp00 near the hinge
    lower = set()
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    up_tip = None
    for v in bm.verts:
        if v.co.y < mouth_end:
            a = math.atan2(v.co.z, v.co.x)
            a2 = a if a >= TH_M - 1e-4 else a + 2 * math.pi
            on_lower = not (a2 < math.pi - TH_M + 1e-4)
            # duplicates: the lower copy of a pair is the one whose linked faces lie below
            if abs(a - TH_M) < 1e-3 or abs(a + math.pi + TH_M) < 1e-3:
                fz = [f.calc_center_median().z for f in v.link_faces]
                on_lower = bool(fz) and sum(fz) / len(fz) < v.co.z
            if on_lower: lower.add(v.index)
    bm.free()
    for i in lower:
        y = me.vertices[i].co.y
        u = _smooth((y - hl * 0.80) / (hl * 0.18))
        vj.add([i], 1 - u, 'REPLACE')
        if u < 1: vgs[0].add([i], u, 'REPLACE')
    md = ob.modifiers.new("Armature", 'ARMATURE'); md.object = rig
    ob.parent = rig
    sub = ob.modifiers.new("subd", 'SUBSURF'); sub.levels = 0; sub.render_levels = 1
    # ---- hood (cobra): a shape key spreading the neck ribs
    if sp.kind == "cobra":
        ob.shape_key_add(name="Basis")
        hk = ob.shape_key_add(name="hood")
        for v in me.vertices:
            y = v.co.y
            u = (y - hl * 1.05) / (0.085 * L)
            if 0 < u < 1:
                g = math.sin(math.pi * u ** 0.6) ** 1.1
                hk.data[v.index].co.x = v.co.x * (1 + 1.55 * g)
                hk.data[v.index].co.z = v.co.z * (1 - 0.35 * g)
    # ---- eyes, fangs, tongue
    w_e, h_e = _width(sp, hl * 0.42)
    er = 0.21 * sp.hw * sp.R if sp.kind != "rattle" else 0.16 * sp.hw * sp.R
    parts = []
    for sx in (1, -1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=er, segments=20, ring_count=12, location=(sx * (w_e * 0.80), hl * 0.40, h_e * 0.38))
        e = bpy.context.active_object; e.name = "%s_eye%s" % (sp.name, "L" if sx > 0 else "R"); e.data.materials.append(mats["eye"])
        e.rotation_euler = (0, 0, math.radians(90 * sx)); bpy.ops.object.shade_smooth(); parts.append((e, "sp00"))
    fangs = []
    w_f, h_f = _width(sp, hl * 0.16)
    fl = (0.40 if sp.kind == "rattle" else 0.27) * hl
    for sx in (1, -1):
        fang = _fang(sp.name + "_fang" + ("L" if sx > 0 else "R"), fl, 0.055 * fl * 3.0, mats["fang"])
        fang.location = (sx * w_f * 0.55, hl * 0.16, -0.18 * h_f)
        fangs.append(fang); parts.append((fang, "sp00"))
    tongue = _tongue(sp.name + "_tongue", 0.85 * hl, 0.035 * sp.R * 2.2, mats["tongue"])
    tongue.location = (0, hl * 0.55, -0.20 * _width(sp, hl * 0.5)[1]); parts.append((tongue, "jaw"))
    rattle = None
    if sp.kind == "rattle":
        rattle = _rattle(sp.name + "_rattle", 0.16 * sp.R, mats["rattle"])
        rattle.location = (0, L - 0.004 * L, 0); parts.append((rattle, "sp%02d" % (NB - 1)))
    bpy.context.view_layer.update()
    for o, bn in parts:
        for c in list(o.users_collection): c.objects.unlink(o)
        coll.objects.link(o)
        Mw = o.matrix_world.copy()
        o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = bn
        bpy.context.view_layer.update()
        o.matrix_world = Mw
    rig["L"] = L; rig["hl"] = hl; rig["kind"] = sp.kind
    rig.data.display_type = 'STICK'
    S = {"rig": rig, "mesh": ob, "fangs": fangs, "tongue": tongue, "rattle": rattle, "spec": sp, "joints": joints}
    return S

def bone_joints(sp):
    hl, L = sp.hl, sp.L
    out = [0.0, hl * 0.98]
    rest = (L - out[-1]) / (NB - 1)
    for i in range(1, NB):
        out.append(out[1] + rest * i)
    return out

def _fang(name, length, r, m):
    bm = bmesh.new(); n = 8; segs = 6
    rings = []
    for k in range(segs + 1):
        t = k / segs
        rr = r * (1 - t) ** 0.9 + 0.0004
        c = Vector((0, length * 0.25 * t * t, -length * t))           # curved back toward the throat
        rings.append([bm.verts.new(c + Vector((rr * math.cos(2 * math.pi * i / n), rr * math.sin(2 * math.pi * i / n), 0))) for i in range(n)])
    for k in range(segs):
        for i in range(n):
            j = (i + 1) % n; bm.faces.new((rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return o

def _tongue(name, length, w, m):
    bm = bmesh.new()
    pts = []
    n = 10
    for k in range(n + 1):
        t = k / n
        y = -length * t
        ww = w * (1 - 0.5 * t)
        pts.append((y, ww))
    rows = []
    for y, ww in pts[:7]:
        rows.append([bm.verts.new((-ww, y, 0)), bm.verts.new((ww, y, 0)), bm.verts.new((0, y, ww * 0.6))])
    for k in range(len(rows) - 1):
        a, b = rows[k], rows[k + 1]
        for i in range(3):
            j = (i + 1) % 3; bm.faces.new((a[i], a[j], b[j], b[i]))
    # the fork: two tines
    y0 = pts[6][0]
    for sx in (1, -1):
        base = rows[-1]
        tip = bm.verts.new((sx * w * 1.6, y0 - length * 0.40, 0))
        mid = base[0] if sx < 0 else base[1]
        bm.faces.new((base[2], mid, tip))
        bm.faces.new((mid, base[2], tip)) if False else None
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(m)
    so = o.modifiers.new("solid", 'SOLIDIFY'); so.thickness = w * 0.5
    return o

def _rattle(name, r, m):
    objs = []
    bm = bmesh.new()
    y = 0.0
    for k in range(9):
        rr = r * (1.0 - 0.06 * k); ln = r * 0.9
        res = bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=1.0)
        vs = res["verts"]
        for v in vs:
            v.co = Vector((v.co.x * rr * 1.25, y + ln * 0.5 + v.co.y * ln * 0.62, v.co.z * rr * 0.75))
        y += ln * 0.78
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return o

# ------------------------------------------------------------------ materials
def snake_material(name, kind, hl_frac=0.06):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; Lk = nt.links
    p = N["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.38
    p.inputs["Coat Weight"].default_value = 0.35
    p.inputs["Coat Roughness"].default_value = 0.25
    uv = N.new("ShaderNodeUVMap"); uv.uv_map = "UVMap"
    sep = N.new("ShaderNodeSeparateXYZ"); Lk.new(uv.outputs["UV"], sep.inputs[0])
    # belly factor: u near 0/1 = belly
    m1 = N.new("ShaderNodeMath"); m1.operation = 'SUBTRACT'; m1.inputs[1].default_value = 0.5; Lk.new(sep.outputs[0], m1.inputs[0])
    m2 = N.new("ShaderNodeMath"); m2.operation = 'ABSOLUTE'; Lk.new(m1.outputs[0], m2.inputs[0])       # 0 top .. 0.5 belly
    belly = N.new("ShaderNodeMapRange"); belly.inputs["From Min"].default_value = 0.30; belly.inputs["From Max"].default_value = 0.38
    Lk.new(m2.outputs[0], belly.inputs["Value"])
    # scales: voronoi on (u*a, v*b)
    cmb = N.new("ShaderNodeCombineXYZ")
    mu = N.new("ShaderNodeMath"); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 40.0; Lk.new(sep.outputs[0], mu.inputs[0])
    mv = N.new("ShaderNodeMath"); mv.operation = 'MULTIPLY'; mv.inputs[1].default_value = {"cobra": 330.0, "mamba": 380.0, "rattle": 300.0}[kind]
    Lk.new(sep.outputs[1], mv.inputs[0]); Lk.new(mu.outputs[0], cmb.inputs[0]); Lk.new(mv.outputs[0], cmb.inputs[1])
    vor = N.new("ShaderNodeTexVoronoi"); vor.feature = 'DISTANCE_TO_EDGE'; vor.inputs["Scale"].default_value = 1.0
    Lk.new(cmb.outputs[0], vor.inputs["Vector"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.6 if kind == "mamba" else 0.35; bump.inputs["Distance"].default_value = 0.002
    edge = N.new("ShaderNodeMapRange"); edge.inputs["From Min"].default_value = 0.0; edge.inputs["From Max"].default_value = 0.12
    Lk.new(vor.outputs["Distance"], edge.inputs["Value"]); Lk.new(edge.outputs["Result"], bump.inputs["Height"])
    # belly plates: bands along v
    wv = N.new("ShaderNodeTexWave"); wv.wave_type = 'BANDS'; wv.bands_direction = 'Y'; wv.inputs["Scale"].default_value = 1.0
    cmb2 = N.new("ShaderNodeCombineXYZ"); mv2 = N.new("ShaderNodeMath"); mv2.operation = 'MULTIPLY'; mv2.inputs[1].default_value = 140.0
    Lk.new(sep.outputs[1], mv2.inputs[0]); Lk.new(mv2.outputs[0], cmb2.inputs[1]); Lk.new(cmb2.outputs[0], wv.inputs["Vector"])
    # colour pattern
    if kind == "cobra":
        top1, top2, bel = (0.16, 0.085, 0.035), (0.62, 0.47, 0.24), (0.82, 0.70, 0.42)       # cobra: brown with pale bands
        bands = N.new("ShaderNodeTexWave"); bands.wave_type = 'BANDS'; bands.bands_direction = 'Y'; bands.inputs["Scale"].default_value = 1.0
        cmb3 = N.new("ShaderNodeCombineXYZ"); mv3 = N.new("ShaderNodeMath"); mv3.operation = 'MULTIPLY'; mv3.inputs[1].default_value = 22.0
        Lk.new(sep.outputs[1], mv3.inputs[0]); Lk.new(mv3.outputs[0], cmb3.inputs[1]); Lk.new(cmb3.outputs[0], bands.inputs["Vector"])
        cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].position = 0.68; cr.color_ramp.elements[0].color = (*top1, 1)
        cr.color_ramp.elements[1].position = 0.80; cr.color_ramp.elements[1].color = (*top2, 1)
        Lk.new(bands.outputs["Fac"], cr.inputs["Fac"]); topc = cr.outputs["Color"]
    elif kind == "mamba":
        top1, bel = (0.10, 0.10, 0.08), (0.55, 0.56, 0.42)
        ns = N.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 40.0
        cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.20, 0.21, 0.13, 1); cr.color_ramp.elements[1].color = (0.34, 0.35, 0.24, 1)   # olive-grey
        Lk.new(ns.outputs["Fac"], cr.inputs["Fac"]); topc = cr.outputs["Color"]
    else:
        bel = (0.75, 0.66, 0.44)
        # diamonds: |frac(v*n)-0.5| + |u-0.5|*k < t
        mvd = N.new("ShaderNodeMath"); mvd.operation = 'MULTIPLY'; mvd.inputs[1].default_value = 34.0; Lk.new(sep.outputs[1], mvd.inputs[0])
        fr = N.new("ShaderNodeMath"); fr.operation = 'FRACT'; Lk.new(mvd.outputs[0], fr.inputs[0])
        fr2 = N.new("ShaderNodeMath"); fr2.operation = 'SUBTRACT'; fr2.inputs[1].default_value = 0.5; Lk.new(fr.outputs[0], fr2.inputs[0])
        fa = N.new("ShaderNodeMath"); fa.operation = 'ABSOLUTE'; Lk.new(fr2.outputs[0], fa.inputs[0])
        ua = N.new("ShaderNodeMath"); ua.operation = 'MULTIPLY'; ua.inputs[1].default_value = 2.6; Lk.new(m2.outputs[0], ua.inputs[0])
        sm = N.new("ShaderNodeMath"); sm.operation = 'ADD'; Lk.new(fa.outputs[0], sm.inputs[0]); Lk.new(ua.outputs[0], sm.inputs[1])
        cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = 'LINEAR'
        e = cr.color_ramp.elements
        e[0].position = 0.30; e[0].color = (0.07, 0.035, 0.012, 1)
        e[1].position = 0.38; e[1].color = (0.80, 0.70, 0.42, 1)
        e2 = e.new(0.45); e2.color = (0.32, 0.20, 0.09, 1)
        Lk.new(sm.outputs[0], cr.inputs["Fac"])
        # black & white tail rings in the last 8 %
        tb = N.new("ShaderNodeMath"); tb.operation = 'GREATER_THAN'; tb.inputs[1].default_value = 0.92; Lk.new(sep.outputs[1], tb.inputs[0])
        tw = N.new("ShaderNodeTexWave"); tw.wave_type = 'BANDS'; tw.bands_direction = 'Y'; tw.inputs["Scale"].default_value = 1.0
        cmb4 = N.new("ShaderNodeCombineXYZ"); mv4 = N.new("ShaderNodeMath"); mv4.operation = 'MULTIPLY'; mv4.inputs[1].default_value = 90.0
        Lk.new(sep.outputs[1], mv4.inputs[0]); Lk.new(mv4.outputs[0], cmb4.inputs[1]); Lk.new(cmb4.outputs[0], tw.inputs["Vector"])
        cr2 = N.new("ShaderNodeValToRGB"); cr2.color_ramp.interpolation = 'CONSTANT'
        cr2.color_ramp.elements[0].color = (0.03, 0.03, 0.03, 1); cr2.color_ramp.elements[1].position = 0.5; cr2.color_ramp.elements[1].color = (0.9, 0.9, 0.85, 1)
        Lk.new(tw.outputs["Fac"], cr2.inputs["Fac"])
        mxt = N.new("ShaderNodeMix"); mxt.data_type = 'RGBA'
        Lk.new(tb.outputs[0], mxt.inputs["Factor"]); Lk.new(cr.outputs["Color"], mxt.inputs["A"]); Lk.new(cr2.outputs["Color"], mxt.inputs["B"])
        topc = mxt.outputs["Result"]
    # belly colour with plate lines
    pl = N.new("ShaderNodeMix"); pl.data_type = 'RGBA'; pl.blend_type = 'MULTIPLY'; pl.inputs["Factor"].default_value = 0.25
    pl.inputs["A"].default_value = (*bel, 1)
    Lk.new(wv.outputs["Fac"], pl.inputs["B"])
    mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'
    Lk.new(belly.outputs["Result"], mx.inputs["Factor"]); Lk.new(topc, mx.inputs["A"]); Lk.new(pl.outputs["Result"], mx.inputs["B"])
    # scale edges slightly darker
    ed = N.new("ShaderNodeMix"); ed.data_type = 'RGBA'; ed.blend_type = 'MULTIPLY'
    inv = N.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; Lk.new(edge.outputs["Result"], inv.inputs[1])
    sc_ = N.new("ShaderNodeMath"); sc_.operation = 'MULTIPLY'; sc_.inputs[1].default_value = 0.55 if kind == "mamba" else 0.35; Lk.new(inv.outputs[0], sc_.inputs[0])
    Lk.new(sc_.outputs[0], ed.inputs["Factor"]); Lk.new(mx.outputs["Result"], ed.inputs["A"]); ed.inputs["B"].default_value = (0.35, 0.3, 0.25, 1)
    # the head: a dark lip line along the mouth and a pale chin/lower jaw, so the head reads as a head
    hm = N.new("ShaderNodeMath"); hm.operation = 'LESS_THAN'; hm.inputs[1].default_value = hl_frac * 0.98; Lk.new(sep.outputs[1], hm.inputs[0])
    lp = N.new("ShaderNodeMath"); lp.operation = 'SUBTRACT'; lp.inputs[1].default_value = 0.285; Lk.new(m2.outputs[0], lp.inputs[0])
    la = N.new("ShaderNodeMath"); la.operation = 'ABSOLUTE'; Lk.new(lp.outputs[0], la.inputs[0])
    ll = N.new("ShaderNodeMath"); ll.operation = 'LESS_THAN'; ll.inputs[1].default_value = 0.012; Lk.new(la.outputs[0], ll.inputs[0])
    lh = N.new("ShaderNodeMath"); lh.operation = 'MULTIPLY'; Lk.new(ll.outputs[0], lh.inputs[0]); Lk.new(hm.outputs[0], lh.inputs[1])
    ch = N.new("ShaderNodeMath"); ch.operation = 'GREATER_THAN'; ch.inputs[1].default_value = 0.297; Lk.new(m2.outputs[0], ch.inputs[0])
    chh = N.new("ShaderNodeMath"); chh.operation = 'MULTIPLY'; Lk.new(ch.outputs[0], chh.inputs[0]); Lk.new(hm.outputs[0], chh.inputs[1])
    cmix = N.new("ShaderNodeMix"); cmix.data_type = 'RGBA'; cmix.inputs["B"].default_value = (*bel, 1)
    Lk.new(chh.outputs[0], cmix.inputs["Factor"]); Lk.new(ed.outputs["Result"], cmix.inputs["A"])
    lmix = N.new("ShaderNodeMix"); lmix.data_type = 'RGBA'; lmix.inputs["B"].default_value = (0.02, 0.015, 0.012, 1)
    Lk.new(lh.outputs[0], lmix.inputs["Factor"]); Lk.new(cmix.outputs["Result"], lmix.inputs["A"])
    # mouth inside (backfaces): pink, the black mamba's famous inky black
    geo = N.new("ShaderNodeNewGeometry")
    mo = N.new("ShaderNodeMix"); mo.data_type = 'RGBA'
    Lk.new(geo.outputs["Backfacing"], mo.inputs["Factor"]); Lk.new(lmix.outputs["Result"], mo.inputs["A"])
    mo.inputs["B"].default_value = (0.02, 0.02, 0.025, 1) if kind == "mamba" else (0.85, 0.38, 0.42, 1)
    Lk.new(mo.outputs["Result"], p.inputs["Base Color"])
    Lk.new(bump.outputs["Normal"], p.inputs["Normal"])
    return m

def eye_material(name, kind):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; Lk = nt.links
    p = N["Principled BSDF"]; p.inputs["Roughness"].default_value = 0.05; p.inputs["Coat Weight"].default_value = 1.0
    if kind == "rattle":
        # gold iris with a vertical slit pupil (eye local: pupil looks along the sphere's local +Z after rotation)
        tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); Lk.new(tc.outputs["Object"], sep.inputs[0])
        ax = N.new("ShaderNodeMath"); ax.operation = 'ABSOLUTE'; Lk.new(sep.outputs[1], ax.inputs[0])
        sl = N.new("ShaderNodeMath"); sl.operation = 'LESS_THAN'; sl.inputs[1].default_value = 0.0035; Lk.new(ax.outputs[0], sl.inputs[0])
        fwd = N.new("ShaderNodeMath"); fwd.operation = 'GREATER_THAN'; fwd.inputs[1].default_value = 0.0; Lk.new(sep.outputs[0], fwd.inputs[0])
        mm = N.new("ShaderNodeMath"); mm.operation = 'MULTIPLY'; Lk.new(sl.outputs[0], mm.inputs[0]); Lk.new(fwd.outputs[0], mm.inputs[1])
        mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs["A"].default_value = (0.75, 0.55, 0.12, 1); mx.inputs["B"].default_value = (0.01, 0.01, 0.01, 1)
        Lk.new(mm.outputs[0], mx.inputs["Factor"]); Lk.new(mx.outputs["Result"], p.inputs["Base Color"])
    else:
        p.inputs["Base Color"].default_value = (0.02, 0.018, 0.015, 1)
    return m

# ------------------------------------------------------------------ centre-line shapes and baking
def catmull_pts(ctrl, per=12):
    P = [Vector(c) for c in ctrl]
    if len(P) < 2: return P
    P2 = [P[0] + (P[0] - P[1])] + P + [P[-1] + (P[-1] - P[-2])]
    out = []
    for i in range(1, len(P2) - 2):
        p0, p1, p2, p3 = P2[i - 1], P2[i], P2[i + 1], P2[i + 2]
        for k in range(per):
            t = k / per
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1])
    return out

def resample(pts, joints):
    """points along the polyline (head tip first) at the arclengths `joints`; extended straight past the end"""
    cum = [0.0]
    for a, b in zip(pts, pts[1:]): cum.append(cum[-1] + (b - a).length)
    out = []; k = 0
    for s in joints:
        while k < len(pts) - 2 and cum[k + 1] < s: k += 1
        a, b = pts[k], pts[k + 1]; seg = max(1e-9, cum[k + 1] - cum[k])
        u = (s - cum[k]) / seg
        out.append(a + (b - a) * u)
    return out

def spiral(center, r0, r1, turns, z, a0=0.0, n=60, cw=1):
    """flat coil on a surface, from radius r0 (start) to r1 (end)"""
    c = Vector(center); out = []
    for i in range(n + 1):
        t = i / n; a = a0 + cw * 2 * math.pi * turns * t; r = r0 + (r1 - r0) * t
        out.append(Vector((c.x + r * math.cos(a), c.y + r * math.sin(a), z)))
    return out

def frames_along(P, up_end=Vector((0, 0, 1)), up_head=None):
    """orthonormal frames at each joint: Y = toward the tail, Z = dorsal by parallel transport from the tail;
    if up_head is given the head end is blended toward it (keeps the head level)"""
    n = len(P); T = []
    for i in range(n - 1):
        d = P[i + 1] - P[i]
        T.append(d.normalized() if d.length > 1e-9 else (T[-1] if T else Vector((0, 1, 0))))
    Z = [None] * (n - 1)
    z = Vector(up_end); t = T[-1]; z = (z - t * z.dot(t)).normalized()
    Z[-1] = z
    for i in range(n - 3, -1, -1):
        q = T[i + 1].rotation_difference(T[i]); z = q @ z
        z = (z - T[i] * z.dot(T[i])).normalized(); Z[i] = z
    if up_head is not None:
        for i in range(min(6, n - 1)):
            w = 1.0 - i / 6.0
            zz = Vector(up_head); zz = (zz - T[i] * zz.dot(T[i]))
            if zz.length > 1e-6:
                zz.normalize(); Z[i] = (Z[i] * (1 - w) + zz * w); Z[i] = (Z[i] - T[i] * Z[i].dot(T[i])).normalized()
    return T, Z

def key_snake(S, f, pts, jaw=0.0, hood=None, up_head=Vector((0, 0, 1)), tongue=0.0, fang=None):
    """pose the snake at frame f from a polyline (head tip first, world space; the rig object sits at the origin)"""
    rig = S["rig"]; joints = S["joints"]
    P = resample(pts, joints)
    T, Z = frames_along(P, up_head=up_head)
    for i in range(NB):
        pb = rig.pose.bones["sp%02d" % i]
        y = T[i]; z = Z[i]; x = y.cross(z).normalized(); z = x.cross(y).normalized()
        M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = P[i]
        rest = rig.data.bones[pb.name].matrix_local
        B = rest.inverted() @ M
        loc, q, _ = B.decompose()
        pb.rotation_mode = 'QUATERNION'
        if pb.rotation_quaternion.dot(q) < 0: q = -q
        pb.location = loc; pb.rotation_quaternion = q
        pb.keyframe_insert("location", frame=f, group=pb.name); pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)
    jb = rig.pose.bones["jaw"]; jb.rotation_mode = 'QUATERNION'
    jb.rotation_quaternion = Quaternion((1, 0, 0), math.radians(-62 * jaw))
    jb.keyframe_insert("rotation_quaternion", frame=f, group="jaw")
    if hood is not None and S["mesh"].data.shape_keys:
        kb = S["mesh"].data.shape_keys.key_blocks["hood"]; kb.value = hood; kb.keyframe_insert("value", frame=f)
    if S["tongue"] is not None:
        tg = S["tongue"]; tg.scale = (1, max(0.02, tongue), 1); tg.keyframe_insert("scale", frame=f)
    fe = jaw if fang is None else fang
    for fg in S["fangs"]:
        fg.rotation_euler = (math.radians(75 * (1 - min(1.0, fe * 1.6))), 0, 0); fg.keyframe_insert("rotation_euler", frame=f)
