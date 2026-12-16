"""Character library for C31: append rigged cast blends, wardrobe recolours (shader masks keyed to the
texture's own colours + rest-pose position), IK posing in armature space, walk / jump generators.
Rig convention (char_rig.py): faces -Y, .L on +X, IK_hand.* / pole_arm.* re-parented to 'chest',
IK_foot.* / pole_leg.* unparented (armature space) so feet stay planted while 'hips' moves."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix, Euler

def hexc(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

class Char:
    pass

_LOADED = {}
def _fix_pants(rig, body):
    """vertices skinned to hand/forearm whose texture is trouser-coloured belong to the thigh (hand/thigh contact)."""
    me = body.data; H = rig["H"]
    mat = body.data.materials[0]
    im = next(n.image for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and "basecolor" in n.image.name.lower())
    W_, Hh = im.size; px = np.array(im.pixels[:]).reshape(Hh, W_, 4)[..., :3]
    nv = len(me.vertices)
    li = np.zeros(len(me.loops), dtype=np.int64); me.loops.foreach_get("vertex_index", li)
    uv = np.zeros(len(me.loops) * 2); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    vuv = np.zeros((nv, 2)); vuv[li] = uv
    col = px[np.clip((vuv[:, 1] * Hh).astype(int), 0, Hh - 1), np.clip((vuv[:, 0] * W_).astype(int), 0, W_ - 1)]
    co = np.zeros(nv * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    def ref(z, x):
        s_ = co[(np.abs(co[:, 2] - z) < 0.01) & (np.abs(co[:, 0] - x) < 0.02)]
        if not len(s_): return None
        i = np.argmin(np.linalg.norm(co - s_[np.argmin(s_[:, 1])], axis=1)); return col[i]
    lm = {k[3:]: v for k, v in rig.items() if k.startswith("lm_")}
    pants = ref(0.40 * H, lm["knee.L"][0]); skin = ref(0.925 * H, 0.025 * H)
    if pants is None or skin is None: return
    gi = {g.name: g.index for g in body.vertex_groups}
    moved = 0; kill = set()
    for s_ in (".L", ".R"):
        hg = [body.vertex_groups[n] for n in ("hand" + s_, "forearm" + s_) if n in gi]
        th = body.vertex_groups.get("thigh" + s_)
        if not hg or th is None: continue
        for v in me.vertices:
            if v.co.z > lm["wrist" + s_][2] + 0.02 * H: continue
            w = sum(g.weight for g in v.groups if g.group in [x.index for x in hg])
            if w < 0.3: continue
            c_ = col[v.index]
            if np.linalg.norm(c_ - pants) + 0.03 < np.linalg.norm(c_ - skin):
                kill.add(v.index); moved += 1
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in kill], context='VERTS')
    bm.to_mesh(me); bm.free(); me.update()
    print("PANTS FIX", body.name, moved)
def load(path, name, coll, dec_ratio=1.0):
    """append a rigged cast blend once (decimated for package size), duplicates share the mesh; materials per object."""
    if path not in _LOADED:
        with bpy.data.libraries.load(path) as (fr, to):
            to.objects = list(fr.objects)
        rig0 = next(o for o in to.objects if o.type == 'ARMATURE'); body0 = next(o for o in to.objects if o.type == 'MESH')
        coll.objects.link(rig0); coll.objects.link(body0)
        bpy.context.view_layer.objects.active = body0
        for o in bpy.context.selected_objects: o.select_set(False)
        body0.select_set(True)
        try: bpy.ops.mesh.customdata_custom_splitnormals_clear()
        except Exception: pass
        if dec_ratio < 1.0:
            dm = body0.modifiers.new("dec", 'DECIMATE'); dm.ratio = dec_ratio
            while body0.modifiers[0].name != "dec": bpy.ops.object.modifier_move_up(modifier="dec")
            bpy.ops.object.modifier_apply(modifier="dec")
        me = body0.data
        for at in list(me.color_attributes): me.color_attributes.remove(at)
        for p in me.polygons: p.use_smooth = True
        if any(k in path for k in ("adam", "mia")): _fix_pants(rig0, body0)
        _LOADED[path] = (rig0, body0, True)
        rig, body = rig0, body0
    else:
        rig0, body0, fresh = _LOADED[path]
        rig = rig0.copy(); rig.data = rig0.data.copy(); rig.animation_data_clear()
        body = body0.copy(); body.parent = rig; body.matrix_parent_inverse = body0.matrix_parent_inverse.copy()
        coll.objects.link(rig); coll.objects.link(body)
        body.modifiers["Armature"].object = rig
    rig.name = name + "_rig"; body.name = name + "_body"
    slot = body.material_slots[0]
    base = slot.material
    slot.link = 'OBJECT'; slot.material = base.copy()
    bpy.context.view_layer.objects.active = rig
    for o in bpy.context.selected_objects: o.select_set(False)
    rig.select_set(True)
    if rig is rig0 or True:
        bpy.ops.object.mode_set(mode='EDIT')
        E = rig.data.edit_bones
        for s_ in (".L", ".R"):
            E["IK_hand" + s_].parent = E["chest"]; E["pole_arm" + s_].parent = E["chest"]
            E["IK_foot" + s_].parent = None; E["pole_leg" + s_].parent = E["hips"]
        bpy.ops.object.mode_set(mode='OBJECT')
    for pb in rig.pose.bones: pb.rotation_mode = 'XYZ'
    me = body.data
    if True:
        uvl = me.uv_layers.active.data
        for p in me.polygons:
            if p.loop_total > 4:
                u0 = uvl[p.loop_start].uv.copy()
                for li in range(p.loop_start, p.loop_start + p.loop_total): uvl[li].uv = u0
    c = Char(); c.rig = rig; c.body = body; c.name = name; c.H = rig["H"]
    c.lm = {k[3:]: Vector(v) for k, v in rig.items() if k.startswith("lm_")}
    c.rest = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in rig.data.bones}
    return c

def sample_tex(c, pt):
    """texture colour (linear) at the surface point nearest to pt (armature space, rest)."""
    me = c.body.data; co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    vi = int(np.argmin(np.linalg.norm(co - np.array(pt), axis=1)))
    uvl = me.uv_layers.active.data
    li = next(l.index for l in me.loops if l.vertex_index == vi)
    u, v = uvl[li].uv
    mat = c.body.material_slots[0].material
    im = next(n.image for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and "basecolor" in n.image.name.lower())
    W, Hh = im.size; px = np.array(im.pixels[:]).reshape(Hh, W, 4)
    x = min(W - 1, int(u * W)); y = min(Hh - 1, int(v * Hh))
    patch = px[max(0, y - 6):y + 6, max(0, x - 6):x + 6, :3].reshape(-1, 3)
    srgb = np.median(patch, 0)
    return srgb  # sRGB-encoded values as stored

def front_point(c, z, x=0.0):
    me = c.body.data; co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    s = co[(np.abs(co[:, 2] - z) < 0.01) & (np.abs(co[:, 0] - x) < 0.02)]
    return s[np.argmin(s[:, 1])]

def _regions(c):
    """per-vertex rest-pose regions -> attribute 'reg' = (arm, below_wrist, 0)."""
    me = c.body.data
    if "reg" in me.color_attributes: return
    co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    arm = np.zeros(len(co), bool); low = np.zeros(len(co), bool)
    for s in (".L", ".R"):
        chain = [c.lm[k + s] for k in ("shoulder", "elbow", "wrist", "tip")]
        dmin = np.full(len(co), 9.0)
        for p, q in zip(chain[:-1], chain[1:]):
            p = np.array(p); q = np.array(q); d = q - p
            t = np.clip(((co - p) @ d) / (d @ d), 0, 1)
            dmin = np.minimum(dmin, np.linalg.norm(co - (p + t[:, None] * d), axis=1))
        side = (co[:, 0] * (1 if s == ".L" else -1)) > abs(c.lm["shoulder" + s].x) * 0.75
        a_ = (dmin < 0.045 * c.H) & side & (co[:, 2] < c.lm["shoulder" + s].z - 0.02 * c.H)
        arm |= a_
        low |= a_ & (co[:, 2] < c.lm["wrist" + s].z + 0.012 * c.H)
    at = me.color_attributes.new("reg", 'BYTE_COLOR', 'POINT')
    at.data.foreach_set("color", np.stack([arm, low, np.zeros(len(co)), np.ones(len(co))], 1).astype(float).ravel())

def wardrobe(c, shirt=None, shirt_ref_z=0.70, zband=(0.50, 0.835), face_white=False, gloves=False, **_):
    """Region masks from rest-pose geometry; colour only decides skin vs cloth at sleeve edges and skin vs hair on
    the head (nearest of two sampled reference colours). Shading kept via the texture's luminance ratio."""
    H = c.H; _regions(c)
    mat = c.body.material_slots[0].material; nt = mat.node_tree; N = nt.nodes; L = nt.links
    bsdf = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    texn = next(n for n in N if n.type == 'TEX_IMAGE' and n.image and "basecolor" in n.image.name.lower())
    src = texn.outputs["Color"]
    me_ = c.body.data; co_ = np.zeros(len(me_.vertices) * 3); me_.vertices.foreach_get("co", co_); co_ = co_.reshape(-1, 3)
    lo_, hi_ = co_.min(0), co_.max(0)
    tcn = N.new("ShaderNodeTexCoord")      # Generated = undeformed (rest) coordinates, 0..1 over the rest bounding box
    mad = N.new("ShaderNodeVectorMath"); mad.operation = 'MULTIPLY_ADD'
    L.new(tcn.outputs["Generated"], mad.inputs[0]); mad.inputs[1].default_value = list(hi_ - lo_); mad.inputs[2].default_value = list(lo_)
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(mad.outputs[0], sep.inputs[0])
    rg = N.new("ShaderNodeVertexColor"); rg.layer_name = "reg"
    rsep = N.new("ShaderNodeSeparateColor"); L.new(rg.outputs["Color"], rsep.inputs[0])
    def lin(srgb): return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in srgb]
    def dist(ref):
        sub = N.new("ShaderNodeVectorMath"); sub.operation = 'SUBTRACT'; L.new(src, sub.inputs[0]); sub.inputs[1].default_value = ref
        ln = N.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'; L.new(sub.outputs[0], ln.inputs[0]); return ln.outputs["Value"]
    def nearer(a_ref, b_ref):          # 1 where the texture is closer to a than to b
        m = N.new("ShaderNodeMath"); m.operation = 'SUBTRACT'; L.new(dist(b_ref), m.inputs[0]); L.new(dist(a_ref), m.inputs[1])
        k = N.new("ShaderNodeMapRange"); k.inputs["From Min"].default_value = -0.03; k.inputs["From Max"].default_value = 0.03
        L.new(m.outputs[0], k.inputs["Value"]); return k.outputs[0]
    def math(op, a, b):
        m = N.new("ShaderNodeMath"); m.operation = op
        for i, x in enumerate((a, b)):
            if isinstance(x, (int, float)): m.inputs[i].default_value = x
            else: L.new(x, m.inputs[i])
        return m.outputs[0]
    def band(z0, z1):
        a = N.new("ShaderNodeMapRange"); a.inputs["From Min"].default_value = z0 - 0.004; a.inputs["From Max"].default_value = z0 + 0.004
        L.new(sep.outputs["Z"], a.inputs["Value"])
        b = N.new("ShaderNodeMapRange"); b.inputs["From Min"].default_value = z1 + 0.004; b.inputs["From Max"].default_value = z1 - 0.004
        L.new(sep.outputs["Z"], b.inputs["Value"]); return math('MULTIPLY', a.outputs[0], b.outputs[0])
    def lumratio(ref_lin, lo=0.6, hi=1.3, pw=0.6):
        rl = 0.2126 * ref_lin[0] + 0.7152 * ref_lin[1] + 0.0722 * ref_lin[2]
        bw = N.new("ShaderNodeRGBToBW"); L.new(src, bw.inputs[0])
        r = math('POWER', math('DIVIDE', bw.outputs[0], max(rl, 1e-3)), pw)
        cm = N.new("ShaderNodeClamp"); cm.inputs["Min"].default_value = lo; cm.inputs["Max"].default_value = hi; L.new(r, cm.inputs[0]); return cm.outputs[0]
    def mixin(base, newcol, mask, ratio):
        col = N.new("ShaderNodeMix"); col.data_type = 'RGBA'; col.blend_type = 'MULTIPLY'; col.inputs["Factor"].default_value = 1.0
        if isinstance(newcol, tuple): col.inputs["A"].default_value = (*newcol, 1)
        else: L.new(newcol, col.inputs["A"])
        rr = N.new("ShaderNodeCombineXYZ"); [L.new(ratio, rr.inputs[i]) for i in range(3)]
        L.new(rr.outputs[0], col.inputs["B"])
        m = N.new("ShaderNodeMix"); m.data_type = 'RGBA'; L.new(mask, m.inputs["Factor"]); L.new(base, m.inputs["A"]); L.new(col.outputs["Result"], m.inputs["B"])
        return m.outputs["Result"]
    skin = lin(sample_tex(c, front_point(c, 0.925 * H, 0.025 * H)))
    hair = lin(sample_tex(c, front_point(c, H - 0.015, 0.0)))
    cur = src
    notarm = math('SUBTRACT', 1.0, rsep.outputs["Red"])
    if shirt:
        sref = lin(sample_tex(c, front_point(c, shirt_ref_z * H)))
        # torso: all cloth; arms: cloth only where nearer the shirt colour than skin (sleeves)
        nothair = math('MAXIMUM', nearer(sref, hair), math('LESS_THAN', sep.outputs['Z'], 0.76 * H))
        sleeve = math('MULTIPLY', math('SUBTRACT', rsep.outputs["Red"], rsep.outputs["Green"]), nothair)
        if shirt[0] != 'stripes': sleeve = math('MULTIPLY', sleeve, 0.0)   # tints: torso only (keeps arm skin/tattoos clean)
        torso = math('MULTIPLY', notarm, nothair)
        region = math('MAXIMUM', torso, sleeve)
        mk = math('MULTIPLY', region, band(zband[0] * H, zband[1] * H))
        if shirt[0] == 'stripes':
            fr = math('FRACT', math('MULTIPLY', sep.outputs["Z"], 1.0 / 0.075), 0.0)
            st = math('GREATER_THAN', fr, 0.5)
            sc_ = N.new("ShaderNodeMix"); sc_.data_type = 'RGBA'; L.new(st, sc_.inputs["Factor"])
            sc_.inputs["A"].default_value = (*hexc(shirt[1]), 1); sc_.inputs["B"].default_value = (*hexc(shirt[2]), 1)
            cur = mixin(cur, sc_.outputs["Result"], mk, lumratio(sref, 0.75, 1.15, 0.5))
        else:
            cur = mixin(cur, hexc(shirt[1]), mk, lumratio(sref))
    if face_white:
        head = math('MULTIPLY', band(zband[1] * H - 0.01, 1.05 * H), nearer(skin, hair))
        neck = math('MULTIPLY', band(0.78 * H, zband[1] * H), nearer(skin, sref if shirt else hair))
        mk = math('MULTIPLY', math('MAXIMUM', head, neck), notarm)
        cur = mixin(cur, hexc("#F3F0EA"), mk, lumratio(skin, 0.7, 1.15, 0.5))
    if gloves:
        pants = lin(sample_tex(c, front_point(c, 0.40 * H, c.lm["knee.L"].x)))
        cur = mixin(cur, hexc("#F5F5F2"), math('MULTIPLY', rsep.outputs["Green"], nearer(skin, pants)), lumratio(skin, 0.7, 1.15, 0.5))
    L.new(cur, bsdf.inputs["Base Color"])
    bsdf.inputs["Specular IOR Level"].default_value = 0.55

# ------------------------------------------------------------------ posing
def pb(c, n): return c.rig.pose.bones[n]

def set_loc(c, bone, arm_pos, frame, interp=None):
    """put a (non-deform) control bone's head at an ARMATURE-space position, as if its parent were at rest pose.
    For IK_hand (parent chest) this means: position relative to the chest at rest (we keep chest motions small)."""
    p = pb(c, bone); b = c.rig.data.bones[bone]
    p.location = b.matrix_local.to_3x3().inverted() @ (Vector(arm_pos) - b.head_local)
    p.keyframe_insert("location", frame=frame)

def rest_head(c, bone): return c.rest[bone][0].copy()

def rot(c, bone, xyz_deg, frame):
    p = pb(c, bone); p.rotation_euler = Euler([math.radians(a) for a in xyz_deg])
    p.keyframe_insert("rotation_euler", frame=frame)

def hips(c, off, frame):
    p = pb(c, "hips"); p.location = Vector(off)  # hips bone is vertical: local axes x=X, y=Z(up), z=-Y?  use world-ish via matrix
    b = c.rig.data.bones["hips"]
    p.location = b.matrix_local.to_3x3().inverted() @ Vector(off)
    p.keyframe_insert("location", frame=frame)

def place(c, loc, rotz_deg, frame):
    c.rig.location = loc; c.rig.rotation_euler = (0, 0, math.radians(rotz_deg))
    c.rig.keyframe_insert("location", frame=frame); c.rig.keyframe_insert("rotation_euler", frame=frame)

def hand(c, side, off_from_shoulder, frame, pole=None):
    """hand target = shoulder + offset (armature space: -Y forward, +Z up, +X = character's left)."""
    s = ".L" if side == "L" else ".R"
    tgt = c.lm["shoulder" + s] + Vector(off_from_shoulder)
    set_loc(c, "IK_hand" + s, tgt, frame)
    if pole is not None:
        set_loc(c, "pole_arm" + s, c.lm["elbow" + s] + Vector(pole), frame)

def hand_rest(c, side, frame, out=0.0, fwd=0.0):
    s = ".L" if side == "L" else ".R"; sg = 1 if side == "L" else -1
    set_loc(c, "IK_hand" + s, c.lm["wrist" + s] + Vector((sg * out, -fwd, 0.01)), frame)
    set_loc(c, "pole_arm" + s, c.lm["elbow" + s] + Vector((sg * 0.1, 0.5, 0)), frame)

def foot(c, side, pos, frame, lift=0.0):
    s = ".L" if side == "L" else ".R"
    set_loc(c, "IK_foot" + s, Vector(pos) + Vector((0, 0, lift)), frame)

def feet_rest(c, frame, dy=0.0):
    for side, s in (("L", ".L"), ("R", ".R")):
        foot(c, side, c.lm["ankle" + s] + Vector((0, dy, 0)), frame)
        set_loc(c, "pole_leg" + s, c.lm["knee" + s] + Vector((0, -0.5, 0)), frame)

def neutral(c, frame):
    hand_rest(c, "L", frame); hand_rest(c, "R", frame); feet_rest(c, frame); hips(c, (0, 0, 0), frame)
    for b in ("spine", "chest", "neck", "head", "hips"): rot(c, b, (0, 0, 0), frame)

def walk(c, f0, f1, y0, y1, stride=0.62, lift=0.09, bob=0.025, arm=0.16, x=0.0, big=1.0):
    """walk along armature -Y from y0 to y1 (y decreasing = forward). Feet planted (no sliding)."""
    n = max(2, int(round(abs(y1 - y0) / stride)))
    st = (y1 - y0) / n; dur = (f1 - f0) / n
    lmL, lmR = c.lm["ankle.L"], c.lm["ankle.R"]
    # body
    for k in range(n + 1):
        f = f0 + k * dur
        hips(c, (x, y0 + k * st, 0), round(f))
        if k < n: hips(c, (x, y0 + (k + 0.5) * st, bob * big), round(f + dur / 2))
    # feet: L steps on even steps, R on odd; each foot lands half a step ahead of the body
    posL = y0; posR = y0
    foot(c, "L", Vector((lmL.x + x, lmL.y + posL, lmL.z)), round(f0)); foot(c, "R", Vector((lmR.x + x, lmR.y + posR, lmR.z)), round(f0))
    for k in range(n):
        fa = f0 + k * dur; fb = fa + dur
        side, lm = (("L", lmL) if k % 2 == 0 else ("R", lmR))
        last = (k == n - 1)
        tgt = y0 + (k + 1) * st + (0 if last else st * 0.5)
        old = posL if side == "L" else posR
        foot(c, side, Vector((lm.x + x, lm.y + old, lm.z)), round(fa))
        foot(c, side, Vector((lm.x + x, lm.y + (old + tgt) / 2, lm.z)), round((fa + fb) / 2), lift=lift * big)
        foot(c, side, Vector((lm.x + x, lm.y + tgt, lm.z)), round(fb))
        if side == "L": posL = tgt
        else: posR = tgt
        # arms swing opposite
        a = arm * big * (1 if side == "L" else -1)
        hand_rest(c, "R", round((fa + fb) / 2), out=0.03, fwd=a)
        hand_rest(c, "L", round((fa + fb) / 2), out=0.03, fwd=-a)
    # final: bring the other foot alongside
    for side, lm, pos in (("L", lmL, posL), ("R", lmR, posR)):
        foot(c, side, Vector((lm.x + x, lm.y + y1, lm.z)), round(f1 + dur * 0.6))
    hand_rest(c, "L", round(f1 + dur * 0.6), out=0.03); hand_rest(c, "R", round(f1 + dur * 0.6), out=0.03)

def ease_all(obj, kind='BEZIER'):
    ad = obj.animation_data
    if not ad or not ad.action: return
    for fc in fcurves_of(ad.action):
        for k in fc.keyframe_points:
            k.interpolation = kind
            k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'

def fcurves_of(action):
    try:
        return list(action.fcurves)
    except AttributeError:
        out = []
        for layer in action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out += list(cb.fcurves)
        return out
