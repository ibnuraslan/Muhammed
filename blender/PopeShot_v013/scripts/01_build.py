"""PopeShot v013 stage A (from scratch): characters, garments, five sets. Nothing is animated here.
blender -b --python 01_build.py -- <out.blend>

World layout (each set far from the others; the ONE camera jumps between them only inside a full-frame light flash):
  SQUARE  (0,0,0)    sunny square: the open white vehicle at the origin (long axis +X), the Pope standing in its rear bed facing -Y.
                     Crowd + shooter behind barriers at y<-2.9 (camera side); crowd, barriers and a double colonnade beyond (+Y).
  ANATOMY (100,0,0)  clean explainer: skeleton, stomach + intestines, aorta, on a sky-blue gradient card.
  THEATRE (200,0,0)  teal-tiled operating room: table, lamp, monitor.
  CELL    (300,0,0)  prison cell: two-tone painted walls, barred window with warm sun, cot, barred door.
  SHRINE  (400,0,0)  deep-red chapel: the statue of Mary on a pedestal with the gold crown, candles.
"""
import bpy, bmesh, sys, math, random, os
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree
HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(PKG, "..", ".."))
exec(open(os.path.join(HERE, "lib_build.py")).read())
OUT = sys.argv[sys.argv.index("--") + 1]
V012 = os.path.join(REPO, "blender/PopeShot_v012/PopeShot_v012_60fps.blend")
BRAND = os.path.join(REPO, "blender/assets/brand/")
random.seed(31)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
sc = bpy.context.scene
sc.render.fps = 60
sc.frame_start, sc.frame_end = 1, 1475
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
AX, TX, CX, HX = Vector((100, 0, 0)), Vector((200, 0, 0)), Vector((300, 0, 0)), Vector((400, 0, 0))

def col(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in sc.collection.children: sc.collection.children.link(c)
    return c
C_CHAR, C_SQ, C_AN, C_TH, C_CE, C_SH = col("CHARS"), col("SQUARE"), col("ANATOMY"), col("THEATRE"), col("CELL"), col("SHRINE")
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)
    return o

# ================================================================== materials
def noise_mat(name, c1, c2, scale=40.0, rough=0.8, bump=0.15, metal=0.0, coat=0.0, det=6.0, vor=False, coords="Object"):
    m = mat(name, c1, rough=rough, metal=metal, coat=coat)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if vor:
        nz = nt.nodes.new("ShaderNodeTexVoronoi"); nz.feature = 'DISTANCE_TO_EDGE'; nz.inputs["Scale"].default_value = scale
        out = nz.outputs["Distance"]
    else:
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = det
        out = nz.outputs["Fac"]
    nt.links.new(tc.outputs[coords], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1)
    if vor: cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[1].position = 0.08
    nt.links.new(out, cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.002
    nt.links.new(out, bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m

def tiles(name, c1, c2, mortar, scale=4.0, rough=0.35):
    m = mat(name, c1, rough=rough, coat=0.3)
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = scale; br.offset = 0.0
    br.inputs["Color1"].default_value = (*c1, 1); br.inputs["Color2"].default_value = (*c2, 1); br.inputs["Mortar"].default_value = (*mortar, 1)
    br.inputs["Mortar Size"].default_value = 0.015; br.inputs["Brick Width"].default_value = 0.5; br.inputs["Row Height"].default_value = 0.5
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], p.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25; bp.inputs["Distance"].default_value = 0.003
    nt.links.new(br.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m

def grad_card_mat(name, top, bot, z0, z1, strength=1.0):
    """emissive vertical gradient (object z) for backdrop cards"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sp.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = z0; mr.inputs["From Max"].default_value = z1
    nt.links.new(sp.outputs["Z"], mr.inputs["Value"])
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (*bot, 1); cr.color_ramp.elements[1].color = (*top, 1)
    nt.links.new(mr.outputs["Result"], cr.inputs["Fac"])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength
    nt.links.new(cr.outputs["Color"], em.inputs["Color"]); nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m

def logo_board(name, w, h, loc, rotz, board_mat, logo_path, depth=0.02, emit=0.0):
    """a board facing -Y (before rotz) with the logo on its front face"""
    b = box(name, (w, depth, h), (0, 0, 0), board_mat, bevel=0.004)
    im = bpy.data.images.load(logo_path); ar = im.size[1] / im.size[0]
    lw = min(w * 0.88, h * 0.88 / ar)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    pl = bpy.context.active_object; pl.name = name + "_logo"
    pl.data.transform(Matrix.Diagonal((lw, lw * ar, 1, 1))); pl.data.transform(Matrix.Rotation(math.pi / 2, 4, 'X'))
    pl.data.transform(Matrix.Translation((0, -depth / 2 - 0.0015, 0)))
    tm = bpy.data.materials.new(name + "_M"); tm.use_nodes = True; nt = tm.node_tree; p = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = im; tx.extension = 'CLIP'
    nt.links.new(tx.outputs["Color"], p.inputs["Base Color"]); nt.links.new(tx.outputs["Alpha"], p.inputs["Alpha"])
    p.inputs["Roughness"].default_value = 0.5
    if emit:
        nt.links.new(tx.outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = emit
    pl.data.materials.append(tm); pl.parent = b
    b.location = loc; b.rotation_euler = (0, 0, rotz)
    return b, pl

def lathe(name, profile, material, segs=40, loc=(0, 0, 0), smooth=True):
    """profile: [(r, z), ...] bottom->top; returns a closed solid of revolution"""
    bm = bmesh.new(); rings = []
    for r, z in profile:
        ring = [bm.verts.new((r * math.cos(2 * math.pi * k / segs), r * math.sin(2 * math.pi * k / segs), z)) for k in range(segs)]
        rings.append(ring)
    for a, b_ in zip(rings, rings[1:]):
        for k in range(segs):
            bm.faces.new((a[k], a[(k + 1) % segs], b_[(k + 1) % segs], b_[k]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = loc
    me.materials.append(material)
    for p in me.polygons: p.use_smooth = smooth
    return o

def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join()
    o = bpy.context.active_object; o.name = name; return o

def append_v012(names):
    with bpy.data.libraries.load(V012, link=False) as (df, dt):
        dt.objects = [n for n in df.objects if n in names]
    out = {}
    for o in dt.objects:
        sc.collection.objects.link(o); o.parent = None; o.animation_data_clear()
        for c in list(o.constraints): o.constraints.remove(c)
        out[o.name] = o
    return out


# ================================================================== characters (ONE model each, whole film)
def dress(rig, tints, solid=("casualsuit", "elegantsuit", "worksuit", "sportsuit", "shoes")):
    """tints: {name-substring: multiply colour}; garments get real thickness (no paper edges)"""
    for c in rig.children:
        if c.type != 'MESH': continue
        n = c.name.lower()
        for k, t in tints.items():
            if k in n:
                for m in c.data.materials: tint(m, t)
        if any(k in n for k in solid):
            so = c.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.003; so.offset = 1.0; so.use_rim = True
            i = c.modifiers.find("solid")
            while i > c.modifiers.find("Armature") + 1:
                c.modifiers.move(i, i - 1); i -= 1
    for c in list(rig.children): to_col(c, C_CHAR)
    to_col(rig, C_CHAR)

def make(name, gender, age, race, hair, skin, brow, clothes, height=0.5, weight=0.5, muscle=0.5):
    r, b = human(name, gender, age, race, hair, skin, brow, height=height, weight=weight, muscle=muscle, clothes=clothes)
    eye_fix(r); bake_keys(b)
    return r, b

POPE, PB = make("Pope", 1.0, 0.80, {"asian": 0.0, "caucasian": 1.0, "african": 0.0}, "short04/short04.mhclo",
                "old_caucasian_male/old_caucasian_male.mhmat", "eyebrow001/eyebrow001.mhclo",
                ["male_casualsuit01/male_casualsuit01.mhclo", "shoes02/shoes02.mhclo"], height=0.45, weight=0.62)
SHOOT, SB = make("Shooter", 1.0, 0.42, {"asian": 0.0, "caucasian": 0.75, "african": 0.25}, "short04/short04.mhclo",
                 "young_caucasian_male2/young_caucasian_male2.mhmat", "eyebrow009/eyebrow009.mhclo",
                 ["male_casualsuit05/male_casualsuit05.mhclo", "shoes01/shoes01.mhclo"], height=0.55, weight=0.45)
AIDEA, AB = make("AideA", 1.0, 0.55, {"asian": 0.0, "caucasian": 1.0, "african": 0.0}, "short01/short01.mhclo",
                 "middleage_caucasian_male/middleage_caucasian_male.mhmat", "eyebrow003/eyebrow003.mhclo",
                 ["male_elegantsuit01/male_elegantsuit01.mhclo", "shoes01/shoes01.mhclo"], height=0.6, muscle=0.6)
AIDEB, AB2 = make("AideB", 1.0, 0.48, {"asian": 0.0, "caucasian": 0.4, "african": 0.6}, "short03/short03.mhclo",
                  "middleage_african_male/middleage_african_male.mhmat", "eyebrow005/eyebrow005.mhclo",
                  ["male_elegantsuit01/male_elegantsuit01.mhclo", "shoes01/shoes01.mhclo"], height=0.62, muscle=0.6)
SURG, SGB = make("Surgeon", 1.0, 0.45, {"asian": 0.6, "caucasian": 0.4, "african": 0.0}, "short03/short03.mhclo",
                 "middleage_asian_male/middleage_asian_male.mhmat", "eyebrow005/eyebrow005.mhclo",
                 ["male_casualsuit06/male_casualsuit06.mhclo", "shoes01/shoes01.mhclo"], height=0.5)
eye_group_fix()
def recolor(o, col, keep=0.25):
    for m in o.data.materials:
        nt = m.node_tree
        for p in [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED']:
            bc = p.inputs["Base Color"]
            src = bc.links[0].from_socket if bc.is_linked else None
            mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs["Factor"].default_value = keep
            mx.inputs["A"].default_value = (*col, 1)
            if src: nt.links.new(src, mx.inputs["B"])
            else: mx.inputs["B"].default_value = (*col, 1)
            nt.links.new(mx.outputs["Result"], bc)
for c in POPE.children:
    if c.type == 'MESH' and ("short04" in c.name or "eyebrow" in c.name): recolor(c, (0.82, 0.81, 0.78))
dress(POPE, { "shoes": (0.75, 0.05, 0.04), ".body": (1.0, 0.86, 0.76)})
dress(SHOOT, {"short04": (0.10, 0.07, 0.05), "eyebrow": (0.12, 0.08, 0.05), "casualsuit05": (0.95, 1.05, 0.9)})
dress(AIDEA, {"elegantsuit": (0.10, 0.12, 0.22), "short01": (0.35, 0.22, 0.12)})
dress(AIDEB, {"elegantsuit": (0.14, 0.14, 0.16), "short03": (0.08, 0.06, 0.05)})
dress(SURG, {"casualsuit06": (0.12, 0.62, 0.52), "short03": (0.06, 0.04, 0.03)})

M_WHITE_ROBE = fabric("M_PopeRobe", (0.93, 0.92, 0.88), scale=700, bump=0.15)
M_SASH = fabric("M_PopeSash", (0.95, 0.94, 0.90), scale=900, bump=0.25)
# ---- the Pope's robes: white shirt base -> white fabric; loose cassock skirt + shoulder cape (lathe envelopes off the body),
# sash, zucchetto. Weights copied from the nearest body vertices and smoothed around each ring.
for c in POPE.children:
    if c.type == 'MESH' and "casualsuit01" in c.name:
        c.data.materials.clear(); c.data.materials.append(M_WHITE_ROBE); c.name = "Pope.shirt"
        # client fix 2: cut the shirt collar away (the cassock bodice closes the neck) and smooth the crumpled sleeve folds
        zc = (c.matrix_world.inverted() @ (POPE.matrix_world @ POPE.data.bones["neck01"].head_local)).z - 0.035
        bm_ = bmesh.new(); bm_.from_mesh(c.data)
        bmesh.ops.delete(bm_, geom=[v for v in bm_.verts if v.co.z > zc and abs(v.co.x) < 0.11], context='VERTS')
        bm_.to_mesh(c.data); bm_.free()
        sm = c.modifiers.new("smooth_folds", 'CORRECTIVE_SMOOTH'); sm.factor = 1.0; sm.iterations = 12; sm.smooth_type = 'SIMPLE'
        sm.use_only_smooth = True
        i = c.modifiers.find("smooth_folds")
        while i > c.modifiers.find("Armature") + 1:
            c.modifiers.move(i, i - 1); i -= 1
BONES = {b.name for b in POPE.data.bones}
def body_pts(body, rig, exclude=("upperarm", "lowerarm", "wrist", "finger", "metacarpal", "thumb")):
    i2n = {vg.index: vg.name for vg in body.vertex_groups if vg.name in BONES}
    hg = body.vertex_groups["HelperGeometry"].index; jc = body.vertex_groups["JointCubes"].index
    pts = []
    for v in body.data.vertices:
        gs = {g.group: g.weight for g in v.groups}
        if gs.get(hg, 0) > 0.5 or gs.get(jc, 0) > 0.5: continue
        bn = dom_bone(gs.items(), i2n)
        if bn is None or any(bn.startswith(e) for e in exclude): continue
        pts.append((body.matrix_world @ v.co, v.index))
    return pts

def envelope_garment(name, rig, body, z_top, z_bot, nring, segs, margin, flare, fold_amp, folds, window, material,
                     exclude=("upperarm", "lowerarm", "wrist", "finger", "metacarpal", "thumb"), center=None, top_r=None, weight_bones=None):
    pts = body_pts(body, rig, exclude)
    cx = center or Vector((sum(p.x for p, _ in pts) / len(pts), sum(p.y for p, _ in pts) / len(pts), 0))
    bm = bmesh.new(); rings = []
    for j in range(nring):
        u = j / (nring - 1); zr = z_top + (z_bot - z_top) * u
        sel = [p for p, _ in pts if zr - 0.01 <= p.z <= min(z_top, zr + window)]
        rad = []
        for k in range(segs):
            th = 2 * math.pi * k / segs; dvec = Vector((math.cos(th), math.sin(th)))
            best = 0.06
            for p in sel:
                q = (p - cx).to_2d()
                if q.length < 1e-4: continue
                if q.normalized().dot(dvec) > math.cos(math.radians(14)): best = max(best, q.length)
            rad.append(best)
        for _ in range(4):
            rad = [max(rad[k], 0.5 * rad[k] + 0.25 * rad[k - 1] + 0.25 * rad[(k + 1) % segs]) for k in range(segs)]
        ring = []
        for k in range(segs):
            th = 2 * math.pi * k / segs
            r = rad[k] + margin + flare * u * u + fold_amp * (0.3 + u) * math.sin(folds * th + 1.3 * u)
            if j == 0 and top_r: r = top_r[k] if isinstance(top_r, list) else rad[k] + top_r
            ring.append(bm.verts.new((cx.x + r * math.cos(th), cx.y + r * math.sin(th), zr)))
        rings.append(ring)
    for a, b_ in zip(rings, rings[1:]):
        for k in range(segs):
            bm.faces.new((a[k], b_[k], b_[(k + 1) % segs], a[(k + 1) % segs]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    g = bpy.data.objects.new(name, me); C_CHAR.objects.link(g)
    for p in me.polygons: p.use_smooth = True
    me.materials.append(material)
    # weights: average of the 10 nearest body verts (all deform groups), then smoothed along each ring
    kd = KDTree(len(body.data.vertices))
    for v in body.data.vertices: kd.insert(body.matrix_world @ v.co, v.index)
    kd.balance()
    gnames = [vg.name for vg in body.vertex_groups if vg.name in BONES and (weight_bones is None or vg.name.startswith(weight_bones))]
    gidx = {body.vertex_groups[n].index: n for n in gnames}
    W = []
    for v in me.vertices:
        acc = {}; used = 0
        for co, i, d in kd.find_n(v.co, 10 if weight_bones is None else 400):
            got = False
            for gg in body.data.vertices[i].groups:
                if gg.group in gidx and gg.weight > 0.01:
                    acc[gidx[gg.group]] = acc.get(gidx[gg.group], 0) + gg.weight / (d + 0.01); got = True
            used += got
            if used >= 10: break
        tot = sum(acc.values()) or 1
        W.append({k: w / tot for k, w in acc.items()})
    for _ in range(6):
        W2 = []
        for vi in range(len(W)):
            j, k = divmod(vi, segs); nb = [j * segs + (k - 1) % segs, j * segs + (k + 1) % segs]
            acc = {}
            for wi, f in ((vi, 0.5), (nb[0], 0.25), (nb[1], 0.25)):
                for n_, w in W[wi].items(): acc[n_] = acc.get(n_, 0) + w * f
            W2.append(acc)
        W = W2
    for n_ in {n for w in W for n in w}:
        vg = g.vertex_groups.new(name=n_)
        for vi, w in enumerate(W):
            if w.get(n_, 0) > 0.01: vg.add([vi], w[n_], 'REPLACE')
    g.parent = rig
    am = g.modifiers.new("Armature", 'ARMATURE'); am.object = rig
    so = g.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.004; so.offset = 1.0; so.use_rim = True
    sd = g.modifiers.new("subd", 'SUBSURF'); sd.levels = 1; sd.render_levels = 2
    return g

def bz(rig, n): return (rig.matrix_world @ rig.data.bones[n].head_local)
z_waist = bz(POPE, "spine04").z - 0.02
z_ank = bz(POPE, "foot.L").z + 0.03
SKIRT = envelope_garment("Pope.cassock", POPE, PB, z_waist, z_ank, 24, 56, 0.010, 0.05, 0.009, 9, 0.45, M_WHITE_ROBE)
z_neck = bz(POPE, "neck01").z + 0.015
z_sh = bz(POPE, "upperarm01.L").z

BODICE = envelope_garment("Pope.bodice", POPE, PB, bz(POPE, "neck01").z - 0.005, z_waist - 0.03, 18, 56, 0.006, 0.0, 0.0, 1, 0.02, M_WHITE_ROBE, top_r=0.006,
                          weight_bones=("spine", "neck", "pelvis", "root", "breast"))   # torso bones only: no balloon round the arm
_bs = BODICE.modifiers.new("smooth", 'CORRECTIVE_SMOOTH'); _bs.factor = 0.8; _bs.iterations = 6; _bs.smooth_type = 'SIMPLE'
BODICE.modifiers.move(BODICE.modifiers.find("smooth"), BODICE.modifiers.find("Armature") + 1)
_bs2 = BODICE.modifiers.new("round", 'SMOOTH'); _bs2.factor = 0.5; _bs2.iterations = 5     # round the squared shoulder corner
BODICE.modifiers.move(BODICE.modifiers.find("round"), BODICE.modifiers.find("smooth") + 1)
# sash: a band at the waist over the skirt top
SASH = envelope_garment("Pope.sash", POPE, PB, z_waist + 0.05, z_waist - 0.05, 5, 56, 0.020, 0.0, 0.0, 1, 0.10, M_SASH)
# zucchetto: a shallow white skull cap on top of the hair, Child Of the head bone
def head_verts(rig, body, above):
    hg = body.vertex_groups["HelperGeometry"].index; jc = body.vertex_groups["JointCubes"].index
    out = []
    for v in body.data.vertices:
        gs = {g.group: g.weight for g in v.groups}
        if gs.get(hg, 0) > 0.5 or gs.get(jc, 0) > 0.5: continue
        co = body.matrix_world @ v.co
        if co.z > above: out.append(co)
    return out
hd_ = head_verts(POPE, PB, bz(POPE, "eye.L").z + 0.03)
hz = max(v.z for v in hd_)
hc = Vector((sum(v.x for v in hd_) / len(hd_), sum(v.y for v in hd_) / len(hd_), 0))
phx = max(abs(v.x - hc.x) for v in hd_); phy = max(abs(v.y - hc.y) for v in hd_)
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0, location=(0, 0, 0))
ZU = bpy.context.active_object; ZU.name = "Pope.zucchetto"
bm = bmesh.new(); bm.from_mesh(ZU.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-4], context='VERTS'); bm.to_mesh(ZU.data); bm.free()
ZU.scale = (0.066, 0.072, 0.040); bpy.ops.object.transform_apply(scale=True)
bm = bmesh.new(); bm.from_mesh(ZU.data); bmesh.ops.holes_fill(bm, edges=bm.edges[:], sides=0); bm.to_mesh(ZU.data); bm.free()
for p in ZU.data.polygons: p.use_smooth = True
ZU.data.materials.append(fabric("M_Zucchetto", (0.96, 0.95, 0.93), scale=1500, bump=0.1))
head_c = bz(POPE, "head")
phair = [c for c in POPE.children if "short04" in c.name][0]
hv_ = [phair.matrix_world @ v.co for v in phair.data.vertices]
hzt = max(v.z for v in hv_); top_ = [v for v in hv_ if v.z > hzt - 0.03]
hc = Vector((sum(v.x for v in top_) / len(top_), sum(v.y for v in top_) / len(top_), 0))
ZU.location = Vector((hc.x, hc.y + 0.01, hzt - 0.030)); ZU.rotation_euler = (math.radians(-10), 0, 0)
to_col(ZU, C_CHAR)
bpy.context.view_layer.update()
cz = ZU.constraints.new('CHILD_OF'); cz.target = POPE; cz.subtarget = "head"
cz.inverse_matrix = (POPE.matrix_world @ POPE.data.bones["head"].matrix_local).inverted()

# ---- the surgeon: scrub cap + mask (cut from her own face, offset; follows the jaw), sport suit as scrubs
sh_hair = [c for c in SURG.children if "short03" in c.name][0]
shz = max((sh_hair.matrix_world @ v.co).z for v in sh_hair.data.vertices)
sv = [sh_hair.matrix_world @ v.co for v in sh_hair.data.vertices]
shc = Vector((sum(v.x for v in sv) / len(sv), sum(v.y for v in sv) / len(sv), 0))
bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=1.0, location=(0, 0, 0))
CAP = bpy.context.active_object; CAP.name = "Surgeon.cap"
bm = bmesh.new(); bm.from_mesh(CAP.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.25], context='VERTS'); bm.to_mesh(CAP.data); bm.free()
eyz = bz(SURG, "eye.L").z
hdv = head_verts(SURG, SGB, eyz + 0.02)
shc = Vector((sum(v.x for v in hdv) / len(hdv), sum(v.y for v in hdv) / len(hdv), 0)); htop = max(v.z for v in hdv)
hx_ = max(abs(v.x - shc.x) for v in hdv); hy_ = max(abs(v.y - shc.y) for v in hdv)
shv = [sh_hair.matrix_world @ v.co for v in sh_hair.data.vertices]
shtop = max(v.z for v in shv); shv2 = [v for v in shv if v.z > shtop - 0.10]
cx_ = (min(v.x for v in shv2) + max(v.x for v in shv2)) / 2; cy_ = (min(v.y for v in shv2) + max(v.y for v in shv2)) / 2
CAP.scale = ((max(v.x for v in shv2) - min(v.x for v in shv2)) / 2 + 0.008, (max(v.y for v in shv2) - min(v.y for v in shv2)) / 2 + 0.008, 0.095)
CAP.location = (cx_, cy_, shtop - 0.085); bpy.ops.object.transform_apply(location=True, scale=True)
tex = bpy.data.textures.new("capfolds", 'CLOUDS'); tex.noise_scale = 0.03
d_ = CAP.modifiers.new("folds", 'DISPLACE'); d_.texture = tex; d_.strength = 0.006
so = CAP.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.002; so.use_rim = True
for p in CAP.data.polygons: p.use_smooth = True
CAP.data.materials.append(fabric("M_ScrubCap", (0.10, 0.45, 0.85), scale=900))
to_col(CAP, C_CHAR); bpy.context.view_layer.update()
cc_ = CAP.constraints.new('CHILD_OF'); cc_.target = SURG; cc_.subtarget = "head"
cc_.inverse_matrix = (SURG.matrix_world @ SURG.data.bones["head"].matrix_local).inverted()
sh_hair.hide_render = True; sh_hair.hide_viewport = True        # hair tucked under the cap
eyes_l = bz(SURG, "eye.L"); jaw_ = bz(SURG, "jaw")
nose_z = eyes_l.z - 0.014; face_y = eyes_l.y
i2n_s = {vg.index: vg.name for vg in SGB.vertex_groups if vg.name in {b.name for b in SURG.data.bones}}
fz = [(SGB.matrix_world @ v.co).z for v in SGB.data.vertices if in_region(dom_bone(((g.group, g.weight) for g in v.groups), i2n_s), ("head", "jaw")) and (SGB.matrix_world @ v.co).y < face_y + 0.02]
chin_z = min(fz) - 0.01
MASK, _cov = garment(SURG, SGB, "Surgeon.mask",
                     lambda co, bn: in_region(bn, HEADB) and co.z < nose_z and co.z > chin_z and co.y < face_y + 0.075,
                     [], 0.007, fabric("M_Mask", (0.55, 0.80, 0.95), scale=1200), thick=0.002)
to_col(MASK, C_CHAR)

# ---- crowd: six extras (each copied once in stage B with its own pose)
EXTRA_SPECS = [
    ("Ex0", 0.0, 0.40, {"caucasian": 0.9, "african": 0.1, "asian": 0.0}, "ponytail01/ponytail01.mhclo", "young_caucasian_female/young_caucasian_female.mhmat", "eyebrow010/eyebrow010.mhclo", ["female_casualsuit01/female_casualsuit01.mhclo", "shoes03/shoes03.mhclo"], {"casualsuit": (1.0, 0.35, 0.25), "ponytail": (0.35, 0.2, 0.08)}),
    ("Ex1", 1.0, 0.60, {"caucasian": 0.8, "african": 0.0, "asian": 0.2}, "short01/short01.mhclo", "middleage_caucasian_male/middleage_caucasian_male.mhmat", "eyebrow001/eyebrow001.mhclo", ["male_casualsuit03/male_casualsuit03.mhclo", "shoes01/shoes01.mhclo"], {"short01": (0.5, 0.48, 0.45)}),
    ("Ex2", 0.0, 0.70, {"caucasian": 0.3, "african": 0.7, "asian": 0.0}, "bob01/bob01.mhclo", "middleage_african_female/middleage_african_female.mhmat", "eyebrow006/eyebrow006.mhclo", ["female_elegantsuit01/female_elegantsuit01.mhclo", "shoes03/shoes03.mhclo"], {"elegantsuit": (0.15, 0.35, 0.95)}),
    ("Ex3", 1.0, 0.35, {"caucasian": 0.2, "african": 0.0, "asian": 0.8}, "short03/short03.mhclo", "young_asian_male/young_asian_male.mhmat", "eyebrow005/eyebrow005.mhclo", ["male_casualsuit01/male_casualsuit01.mhclo", "shoes01/shoes01.mhclo"], {"casualsuit": (1.1, 0.75, 0.3)}),
    ("Ex4", 0.0, 0.50, {"caucasian": 1.0, "african": 0.0, "asian": 0.0}, "bob02/bob02.mhclo", "middleage_caucasian_female/middleage_caucasian_female.mhmat", "eyebrow010/eyebrow010.mhclo", ["female_casualsuit02/female_casualsuit02.mhclo", "shoes03/shoes03.mhclo"], {"casualsuit": (0.6, 1.1, 0.5), "bob02": (0.6, 0.35, 0.12)}),
    ("Ex5", 1.0, 0.75, {"caucasian": 0.6, "african": 0.4, "asian": 0.0}, "short02/short02.mhclo", "old_african_male/old_african_male.mhmat", "eyebrow003/eyebrow003.mhclo", ["male_elegantsuit01/male_elegantsuit01.mhclo", "shoes01/shoes01.mhclo"], {"elegantsuit": (0.45, 0.30, 0.18), "short02": (0.6, 0.6, 0.6)}),
]
EXTRAS = []
for nm, g_, age, race, hair_, skin, brow, clothes, tints in EXTRA_SPECS:
    r_, b_ = make(nm, g_, age, race, hair_, skin, brow, clothes, height=random.uniform(0.35, 0.65), weight=random.uniform(0.4, 0.65))
    dress(r_, tints); EXTRAS.append(r_)
eye_group_fix()

# ================================================================== props carried across sets
M_GOLD = mat("M_Gold", (1.0, 0.70, 0.22), rough=0.22, metal=1.0)
M_BULLET = mat("M_Bullet", (0.62, 0.63, 0.66), rough=0.18, metal=1.0)
def bullet():
    """a 9 mm round-nose, origin at its base centre, nose along local +Z (one object for the whole film)"""
    prof = [(0.0, 0.0), (0.0045, 0.0), (0.0046, 0.0004), (0.0046, 0.0085)]
    for k in range(1, 9):
        a = k / 8 * math.pi / 2; prof.append((0.0046 * math.cos(a), 0.0085 + 0.0062 * math.sin(a)))
    prof[-1] = (0.0, prof[-1][1])
    bm = bmesh.new(); segs = 32; rings = []
    for r, z in prof:
        rings.append([bm.verts.new((max(r, 1e-5) * math.cos(2 * math.pi * k / segs), max(r, 1e-5) * math.sin(2 * math.pi * k / segs), z)) for k in range(segs)])
    for a, b_ in zip(rings, rings[1:]):
        for k in range(segs): bm.faces.new((a[k], a[(k + 1) % segs], b_[(k + 1) % segs], b_[k]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
    me = bpy.data.meshes.new("Bullet"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("Bullet", me); C_CHAR.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    me.materials.append(M_BULLET)
    return o
BUL = bullet()
tr_m = mat("M_Trail", (1, 0.85, 0.6), emit=((1.0, 0.8, 0.5), 3.0))
TRAIL = cyl("BulletTrail", 0.0012, 1.0, (0, 0, -0.5), tr_m, verts=12); to_col(TRAIL, C_CHAR)
TRAIL.visible_shadow = False

# ================================================================== SQUARE
bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children["SQUARE"]
M_COBBLE = noise_mat("M_Cobble", (0.20, 0.10, 0.05), (0.52, 0.30, 0.16), scale=7.0, rough=0.6, bump=0.5, vor=True)
M_TRAV = noise_mat("M_Travertine", (0.86, 0.66, 0.40), (0.95, 0.80, 0.55), scale=3.0, rough=0.7, bump=0.12)
M_TRAV2 = noise_mat("M_Travertine2", (0.80, 0.58, 0.34), (0.90, 0.72, 0.47), scale=4.0, rough=0.7, bump=0.12)
M_STEEL = mat("M_Steel", (0.75, 0.77, 0.80), rough=0.25, metal=1.0)
M_LEAD = noise_mat("M_DomeLead", (0.20, 0.38, 0.55), (0.30, 0.50, 0.68), scale=8, rough=0.45, bump=0.1)
ground = box("SQ_Ground", (120, 120, 0.1), (0, 10, -0.05), M_COBBLE, bevel=0.0)
# double colonnade beyond the vehicle (+Y)
col_prof = [(0.78, 0.0), (0.78, 0.30), (0.70, 0.36), (0.66, 0.42), (0.62, 0.55)]
for k in range(12):
    u = k / 11; col_prof.append((0.62 - 0.08 * u * u, 0.55 + 8.2 * u))
col_prof += [(0.60, 8.85), (0.66, 8.95), (0.74, 9.15), (0.86, 9.30), (0.86, 9.55)]
COLSRC = lathe("SQ_ColumnSrc", col_prof, M_TRAV, segs=32)
fl_ = COLSRC.modifiers.new("flute", 'DISPLACE'); ftex = bpy.data.textures.new("flutes", 'WOOD'); ftex.wood_type = 'RINGS'
cols = []
for row, yy in enumerate((16.0, 19.5)):
    for i in range(-12, 13):
        c_ = COLSRC.copy(); c_.data = COLSRC.data; c_.location = (i * 2.7 + row * 1.35, yy, 0); C_SQ.objects.link(c_); cols.append(c_)
COLSRC.modifiers.clear(); bpy.data.objects.remove(COLSRC)
for c_ in cols:
    for m_ in list(c_.modifiers): c_.modifiers.remove(m_)
box("SQ_Stylobate", (72, 6.0, 0.35), (0, 17.75, 0.17), M_TRAV2, bevel=0.03)
box("SQ_Architrave", (72, 5.0, 1.0), (0, 17.75, 9.55 + 0.5), M_TRAV, bevel=0.03)
box("SQ_Frieze", (72, 4.8, 0.9), (0, 17.75, 10.55 + 0.45), M_TRAV2, bevel=0.03)
box("SQ_Cornice", (73, 5.6, 0.35), (0, 17.75, 11.45 + 0.17), M_TRAV, bevel=0.06)
bal_prof = [(0.11, 0), (0.11, 0.06), (0.07, 0.10), (0.06, 0.18), (0.12, 0.40), (0.07, 0.62), (0.06, 0.70), (0.10, 0.75), (0.11, 0.82)]
BALSRC = lathe("SQ_BalSrc", bal_prof, M_TRAV, segs=16)
for i in range(-110, 111):
    b_ = BALSRC.copy(); b_.data = BALSRC.data; b_.location = (i * 0.32, 15.6, 11.62); C_SQ.objects.link(b_)
bpy.data.objects.remove(BALSRC)
box("SQ_BalRail", (72, 0.32, 0.12), (0, 15.6, 12.5), M_TRAV, bevel=0.02)
# basilica-like dome far behind (drum with pilasters, ribbed lead dome, lantern)
DX = Vector((0, 70, 0))
lathe("SQ_DomeBase", [(22, 0), (22, 26), (20, 26), (20, 30)], M_TRAV2, segs=64, loc=DX)
lathe("SQ_Drum", [(15, 30), (15, 40), (16, 40.5), (16, 41.5)], M_TRAV, segs=64, loc=DX)
dome_prof = [(15.5, 41.5)] + [(15.5 * math.cos(a), 41.5 + 17 * math.sin(a)) for a in [k / 14 * math.pi / 2 for k in range(1, 14)]] + [(2.6, 58.5)]
dome = lathe("SQ_Dome", dome_prof, M_LEAD, segs=64, loc=DX)
for k in range(16):
    a = k / 16 * 2 * math.pi
    r_ = box("SQ_Rib%d" % k, (0.7, 0.7, 1.0), DX, M_TRAV, bevel=0.0)
    bmr = bmesh.new(); bmr.from_mesh(r_.data); bmesh.ops.delete(bmr, geom=bmr.verts[:], context='VERTS'); bmr.to_mesh(r_.data); bmr.free()
    pts_ = [(15.7 * math.cos(t), 41.5 + 17.2 * math.sin(t)) for t in [j / 12 * math.pi / 2 for j in range(13)]]
    prof = [(rr * math.cos(a), rr * math.sin(a), zz) for rr, zz in pts_]
    cu = bpy.data.curves.new("rib%d" % k, 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(len(prof) - 1)
    for p_, q_ in zip(sp.points, prof): p_.co = (q_[0], q_[1], q_[2], 1)
    cu.bevel_depth = 0.45; cu.bevel_resolution = 1
    ro = bpy.data.objects.new("SQ_Rib%d" % k, cu); ro.location = DX; C_SQ.objects.link(ro); ro.data.materials.append(M_TRAV)
    bpy.data.objects.remove(r_)
lathe("SQ_Lantern", [(2.8, 58.4), (2.8, 63), (3.2, 63.4), (0.4, 66), (0.15, 68)], M_TRAV, segs=32, loc=DX)
# crowd barriers (galvanised steel, tube frame + uprights) on both sides of the route
def barrier(name, loc, rotz=0.0):
    parts = [cyl(name + "_t", 0.02, 2.2, (0, 0, 1.05), M_STEEL, rot=(0, math.pi / 2, 0), verts=12),
             cyl(name + "_b", 0.02, 2.2, (0, 0, 0.22), M_STEEL, rot=(0, math.pi / 2, 0), verts=12)]
    for k in range(-5, 6):
        parts.append(cyl(name + "_u%d" % k, 0.008, 0.83, (k * 0.2, 0, 0.635), M_STEEL, verts=8))
    for s_ in (-1.05, 1.05):
        parts.append(cyl(name + "_l", 0.022, 1.05, (s_, 0, 0.525), M_STEEL, verts=12))
        parts.append(box(name + "_f", (0.06, 0.6, 0.03), (s_, 0, 0.015), M_STEEL, bevel=0.005))
    o = join(parts, name); o.location = loc; o.rotation_euler = (0, 0, rotz); to_col(o, C_SQ); return o
for i in range(-5, 6):
    barrier("SQ_BarrierN%d" % i, (i * 2.25, -2.9, 0))
    barrier("SQ_BarrierS%d" % i, (i * 2.25, 2.9, 0))
# banners tied to the barriers (cloth with real folds), the logo banner in front of the shooter's row
def banner(name, x, y, w, h, material, face=-1):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=40, y_subdivisions=14, size=1, location=(0, 0, 0))
    g = bpy.context.active_object; g.name = name
    g.data.transform(Matrix.Diagonal((w, h, 1, 1))); g.data.transform(Matrix.Rotation(math.pi / 2, 4, 'X'))
    for v in g.data.vertices:
        v.co.y += 0.025 * math.sin(v.co.x * 9.0) * (0.4 + (0.5 - (v.co.z / h + 0.5)) * 0.6)
    g.location = (x, y + face * 0.03, 0.62); g.data.materials.append(material)
    so = g.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.004; so.use_rim = True
    for p in g.data.polygons: p.use_smooth = True
    to_col(g, C_SQ); return g
def logo_cloth(name, base, logo_path):
    m = fabric(name, base, scale=800, bump=0.2); nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.12, 1.12, 1); mp.inputs["Location"].default_value = (-0.06, -0.06, 0)
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(logo_path); tx.extension = 'CLIP'
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs["A"].default_value = (*base, 1)
    nt.links.new(tx.outputs["Alpha"], mx.inputs["Factor"]); nt.links.new(tx.outputs["Color"], mx.inputs["B"])
    nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
    return m
LOGO_BANNER = banner("SQ_LogoBanner", 2.6, -2.9, 2.0, 0.86, logo_cloth("M_LogoBanner", (0.70, 0.02, 0.04), BRAND + "DaKrasFilms_logo_white.png"))
banner("SQ_BannerY", -1.9, -2.9, 1.8, 0.7, fabric("M_BannerY", (1.0, 0.78, 0.02), scale=800))
banner("SQ_BannerB", 6.8, -2.9, 1.8, 0.7, fabric("M_BannerB", (0.03, 0.20, 0.85), scale=800))
banner("SQ_BannerW", -4.5, 2.9, 1.8, 0.7, fabric("M_BannerW", (0.95, 0.93, 0.88), scale=800), face=1)
banner("SQ_BannerY2", 0.6, 2.9, 1.8, 0.7, fabric("M_BannerY2", (1.0, 0.78, 0.02), scale=800), face=1)
banner("SQ_BannerR", 4.8, 2.9, 1.8, 0.7, fabric("M_BannerR", (0.75, 0.03, 0.05), scale=800), face=1)

# the open white vehicle (CC-BY jeep, repainted: glossy white body, red seats, black tyres, chrome)
J = append_v012(["jeep"])["jeep"]; J.name = "SQ_Vehicle"; to_col(J, C_SQ)
J.location = (0, 0, 0); J.rotation_euler = (0, 0, 0)
bpy.context.view_layer.update()
print("VEHICLE dims", tuple(round(v, 2) for v in J.dimensions))
for m in J.data.materials:
    if "Glass" in m.name: continue
    nt = m.node_tree; p = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    # keep the texture for detail but lift it toward glossy white paint
    tx = [n for n in nt.nodes if n.type == 'TEX_IMAGE']
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.0; hsv.inputs["Value"].default_value = 1.6
    src = p.inputs["Base Color"].links[0].from_socket if p.inputs["Base Color"].is_linked else None
    if src:
        nt.links.new(src, hsv.inputs["Color"]); nt.links.new(hsv.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Coat Weight"].default_value = 0.6; p.inputs["Coat Roughness"].default_value = 0.08
# logo panel on the vehicle's side (facing the crowd, -Y) -- placed against the body by ray in stage B check
bb = [J.matrix_world @ Vector(c) for c in J.bound_box]
jy0 = min(v.y for v in bb)
VLOGO, VLOGO_L = logo_board("SQ_VehicleLogo", 0.70, 0.30, (-0.95, jy0 - 0.012, 0.78), 0.0,
                            mat("M_VehPanel", (0.60, 0.01, 0.03), rough=0.3, coat=0.5), BRAND + "DaKrasFilms_logo_white.png", depth=0.012)
to_col(VLOGO, C_SQ); to_col(VLOGO_L, C_SQ)
# pigeons on the cobbles near the vehicle (CC-BY pigeon)
PG = append_v012(["pigeon"])["pigeon"]; PG.name = "SQ_Pigeon0"; to_col(PG, C_SQ)
for k in range(1, 9):
    p2 = PG.copy(); p2.name = "SQ_Pigeon%d" % k; C_SQ.objects.link(p2)
# the pistol (CC-BY)
GUNP = append_v012(["pistol"])["pistol"]; GUNP.name = "Pistol"; to_col(GUNP, C_CHAR)
print("PISTOL dims", tuple(round(v, 3) for v in GUNP.dimensions))
# muzzle flash: emissive star + light, parented to the pistol in stage B
bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.05, radius2=0.0, depth=0.22, location=(0, 0, 0.11))
fl = bpy.context.active_object; fl.name = "MuzzleFlash"
fl.data.materials.append(mat("M_Flash", (1, 0.8, 0.4), emit=((1.0, 0.72, 0.30), 60.0)))
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.035, location=(0, 0, 0.02)); fb = bpy.context.active_object
fb.data.materials.append(fl.data.materials[0]); fl = join([fl, fb], "MuzzleFlash"); to_col(fl, C_CHAR)
fl.visible_shadow = False
L = bpy.data.lights.new("FlashLight", 'POINT'); L.energy = 0.0; L.color = (1.0, 0.7, 0.35); L.shadow_soft_size = 0.05
flo = bpy.data.objects.new("FlashLight", L); C_CHAR.objects.link(flo)
sun = bpy.data.lights.new("Sun", 'SUN'); sun.energy = 4.2; sun.angle = math.radians(2.0); sun.color = (1.0, 0.94, 0.84)
so_ = bpy.data.objects.new("SQ_Sun", sun); so_.rotation_euler = (math.radians(42), 0, math.radians(-35)); C_SQ.objects.link(so_)

# ================================================================== ANATOMY (clean explainer, sky-blue gradient)
bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children["ANATOMY"]
M_BONE = mat("M_Bone", (0.92, 0.84, 0.66), rough=0.35, coat=0.3)
M_GUT = mat("M_Gut", (0.95, 0.30, 0.28), rough=0.3, coat=0.5, sss=0.1)
M_STOM = mat("M_Stomach", (0.95, 0.55, 0.30), rough=0.3, coat=0.5, sss=0.1)
M_AORTA = mat("M_Aorta", (0.85, 0.02, 0.03), rough=0.25, coat=0.6)
def imp_group(path, name, target_h, material_fn):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == 'MESH']
    for o in meshes:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    for o in new:
        if o not in meshes: bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in meshes:
        o.data.materials.clear(); o.data.materials.append(material_fn(o)); to_col(o, C_AN)
        for p in o.data.polygons: p.use_smooth = True
    o = join(meshes, name)
    pts = [v.co for v in o.data.vertices]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    s = target_h / (mx.z - mn.z)
    o.data.transform(Matrix.Translation(-Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))))
    o.data.transform(Matrix.Scale(s, 4))
    return o, (mx - mn) * s
SKEL, skd = imp_group(os.path.join(PKG, "assets/skeleton.glb"), "AN_Skeleton", 1.75, lambda o: M_BONE)
SKEL.location = AX
print("SKEL dims", tuple(round(v, 3) for v in skd))
GUT, gd = imp_group(os.path.join(PKG, "assets/intestine.glb"), "AN_Gut", 0.40,
                    lambda o: M_STOM if "esoph" in o.name else M_GUT)
print("GUT dims", tuple(round(v, 3) for v in gd))
GUT.location = AX + Vector((0.0, -0.035, 0.86))
# stage B places the gut inside the abdomen (measured off the skeleton), and draws the aorta + bullet paths
card = box("AN_Backdrop", (14, 0.05, 9), AX + Vector((0, 3.0, 0.9)), grad_card_mat("M_AnBackdrop", (0.0, 0.30, 1.0), (0.45, 0.85, 1.0), -4.5, 4.5, 1.2), bevel=0.0)
card.visible_shadow = False
for nm, loc, e in (("AN_Key", AX + Vector((-1.5, -2.5, 2.5)), 260), ("AN_Fill", AX + Vector((2.0, -2.0, 1.0)), 120), ("AN_Rim", AX + Vector((0.5, 1.5, 2.5)), 160)):
    Ld = bpy.data.lights.new(nm, 'AREA'); Ld.energy = e; Ld.size = 1.5
    lo = bpy.data.objects.new(nm, Ld); lo.location = loc; C_AN.objects.link(lo)
    tt = lo.constraints.new('TRACK_TO'); tt.target = SKEL; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'

# ================================================================== THEATRE
bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children["THEATRE"]
M_TTILE = tiles("M_TheatreTile", (0.02, 0.42, 0.42), (0.03, 0.48, 0.47), (0.75, 0.85, 0.82), scale=6.0)
M_TFLOOR = noise_mat("M_TheatreFloor", (0.10, 0.30, 0.38), (0.14, 0.36, 0.44), scale=20, rough=0.3, bump=0.05)
M_CEILW = mat("M_CeilW", (0.85, 0.88, 0.88), rough=0.8)
def room(prefix, origin, w, d, h, wall_m, floor_m, ceil_m, coll, skip=()):
    o = Vector(origin); out = {}
    for nm, size, loc, m_ in (("Floor", (w, d, 0.1), (0, 0, -0.05), floor_m), ("Ceil", (w, d, 0.1), (0, 0, h + 0.05), ceil_m),
                              ("WallB", (w, 0.1, h), (0, d / 2 + 0.05, h / 2), wall_m), ("WallF", (w, 0.1, h), (0, -d / 2 - 0.05, h / 2), wall_m),
                              ("WallL", (0.1, d, h), (-w / 2 - 0.05, 0, h / 2), wall_m), ("WallR", (0.1, d, h), (w / 2 + 0.05, 0, h / 2), wall_m)):
        if nm in skip: continue
        out[nm] = to_col(box(prefix + nm, size, o + Vector(loc), m_, bevel=0.0), coll)
    return out
room("TH_", TX, 7, 7, 3.2, M_TTILE, M_TFLOOR, M_CEILW, C_TH)
M_STEELM = mat("M_SteelMatte", (0.72, 0.74, 0.76), rough=0.35, metal=1.0)
M_PAD = mat("M_TablePad", (0.05, 0.10, 0.14), rough=0.5)
TBL_TOP = TX + Vector((0, 0, 0.92))
tparts = [box("TH_TableBase", (0.55, 0.9, 0.08), TX + Vector((0, 0.1, 0.04)), M_STEELM, bevel=0.02),
          cyl("TH_TableCol", 0.11, 0.78, TX + Vector((0, 0.1, 0.47)), M_STEELM, verts=24),
          box("TH_TableFrame", (0.58, 2.0, 0.06), TX + Vector((0, 0, 0.83)), M_STEELM, bevel=0.015)]
join(tparts, "TH_Table")
box("TH_TablePad", (0.54, 1.96, 0.06), TBL_TOP + Vector((0, 0, -0.03)), M_PAD, bevel=0.025, segs=4)
# surgical lamp: ceiling arm + a dish of 7 glowing cells
M_LAMPGLOW = mat("M_LampGlow", (1, 1, 1), emit=((1.0, 0.98, 0.94), 14.0))
LC = TX + Vector((0.35, -0.25, 2.05))
lp = [cyl("TH_LampArm", 0.03, 1.1, LC + Vector((0, 0, 0.63)), M_STEELM, verts=16),
      lathe("TH_LampDish", [(0.05, 0.16), (0.36, 0.05), (0.38, 0.0), (0.36, -0.02), (0.05, 0.02)], mat("M_LampShell", (0.85, 0.88, 0.9), rough=0.3), segs=48, loc=LC)]
for k in range(7):
    a = k / 6 * 2 * math.pi
    pos = LC + (Vector((0.2 * math.cos(a), 0.2 * math.sin(a), -0.018)) if k < 6 else Vector((0, 0, -0.018)))
    lp.append(cyl("TH_LampCell%d" % k, 0.07, 0.01, pos, M_LAMPGLOW, verts=24))
join(lp, "TH_Lamp")
Ls = bpy.data.lights.new("TH_LampLight", 'SPOT'); Ls.energy = 700; Ls.spot_size = math.radians(70); Ls.shadow_soft_size = 0.3
lo = bpy.data.objects.new("TH_LampLight", Ls); lo.location = LC + Vector((0, 0, -0.05)); C_TH.objects.link(lo)
lo.rotation_euler = (0, 0, 0); lo.rotation_euler = (math.radians(0), 0, 0)
lo.rotation_euler = Vector((0, 0, -1)).to_track_quat('-Z', 'Y').to_euler()
for nm, loc, e in (("TH_Fill", TX + Vector((-2.0, -2.0, 2.6)), 300), ("TH_Fill2", TX + Vector((2.2, 1.5, 2.6)), 220)):
    Ld = bpy.data.lights.new(nm, 'AREA'); Ld.energy = e; Ld.size = 2.0
    lo2 = bpy.data.objects.new(nm, Ld); lo2.location = loc; C_TH.objects.link(lo2)
    tt = lo2.constraints.new('TRACK_TO'); tt.target = bpy.data.objects["TH_Table"]; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
# vital-signs monitor on a pole beside the head end; the ECG trace is drawn by the shader from a keyed phase (stage B)
MON = TX + Vector((-0.62, 0.85, 1.45))
mp_ = [box("TH_MonHousing", (0.46, 0.08, 0.34), MON, mat("M_MonHousing", (0.12, 0.13, 0.15), rough=0.4), bevel=0.02),
       cyl("TH_MonPole", 0.018, 1.45, MON + Vector((0, 0.06, -0.72)), M_STEELM, verts=12),
       box("TH_MonFoot", (0.4, 0.4, 0.04), MON + Vector((0, 0.06, -1.43)), M_STEELM, bevel=0.01)]
join(mp_, "TH_Monitor")
def ecg_mat():
    m = bpy.data.materials.new("M_ECG"); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["UV"], sp.inputs[0])
    ph = nt.nodes.new("ShaderNodeValue"); ph.name = "Phase"; ph.label = "Phase"; ph.outputs[0].default_value = 0.0
    irr = nt.nodes.new("ShaderNodeValue"); irr.name = "Irregular"; irr.label = "Irregular"; irr.outputs[0].default_value = 1.0
    def M(op, a, b=None, c=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, x in enumerate((a, b, c)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: nt.links.new(x, n.inputs[i])
        return n.outputs[0]
    t = M('ADD', M('MULTIPLY', sp.outputs["X"], 3.0), ph.outputs[0])          # 3 beats across the screen
    fr = M('FRACT', t)
    # spike: narrow triangle around fr=0.5, plus a small wave; irregular adds a wobble
    spike = M('MAXIMUM', M('SUBTRACT', 1.0, M('MULTIPLY', M('ABSOLUTE', M('SUBTRACT', fr, 0.5)), 22.0)), 0.0)
    dip = M('MULTIPLY', M('MAXIMUM', M('SUBTRACT', 1.0, M('MULTIPLY', M('ABSOLUTE', M('SUBTRACT', fr, 0.56)), 30.0)), 0.0), -0.35)
    tw = M('MULTIPLY', M('SINE', M('MULTIPLY', t, 12.0)), M('MULTIPLY', irr.outputs[0], 0.18))
    y = M('ADD', M('ADD', M('MULTIPLY', spike, 0.32), M('MULTIPLY', dip, 0.32)), M('ADD', tw, 0.42))
    d = M('ABSOLUTE', M('SUBTRACT', sp.outputs["Y"], y))
    line = M('LESS_THAN', d, 0.03)
    grid = M('MULTIPLY', M('LESS_THAN', M('FRACT', M('MULTIPLY', sp.outputs["X"], 12.0)), 0.04), 0.15)
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.1, 1.0, 0.3, 1)
    st = M('ADD', M('MULTIPLY', line, 6.0), grid); nt.links.new(st, em.inputs["Strength"])
    bg = nt.nodes.new("ShaderNodeEmission"); bg.inputs["Color"].default_value = (0.0, 0.03, 0.03, 1); bg.inputs["Strength"].default_value = 1.0
    ad = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(em.outputs[0], ad.inputs[0]); nt.links.new(bg.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m
bpy.ops.mesh.primitive_plane_add(size=1, location=MON + Vector((0, -0.041, 0)), rotation=(math.pi / 2, 0, 0))
scr = bpy.context.active_object; scr.name = "TH_MonScreen"; scr.scale = (0.40, 0.27, 1); bpy.ops.object.transform_apply(scale=True)
scr.data.materials.append(ecg_mat())
# instrument trolley with a cloth (no loose instruments to animate)
join([box("TH_TrolleyTop", (0.7, 0.45, 0.03), TX + Vector((0.9, 1.25, 0.9)), M_STEELM, bevel=0.01),
      box("TH_TrolleyShelf", (0.7, 0.45, 0.02), TX + Vector((0.9, 1.25, 0.35)), M_STEELM, bevel=0.01)] +
     [cyl("TH_TrolleyLeg%d" % k, 0.012, 0.9, TX + Vector((0.9 + sx * 0.33, 1.25 + sy * 0.2, 0.45)), M_STEELM, verts=10) for k, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))],
     "TH_Trolley")
box("TH_TrolleyCloth", (0.66, 0.42, 0.01), TX + Vector((0.9, 1.25, 0.92)), fabric("M_GreenCloth", (0.05, 0.45, 0.38), scale=700), bevel=0.003)
M_DRAPE = fabric("M_Drape", (0.05, 0.42, 0.62), scale=600, bump=0.2)

# ================================================================== CELL
bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children["CELL"]
def two_tone(name, low, high, split_z):
    m = noise_mat(name, low, low, scale=6, rough=0.75, bump=0.1); nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeNewGeometry"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Position"], sp.inputs[0])
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = 'GREATER_THAN'; lt.inputs[1].default_value = split_z; nt.links.new(sp.outputs["Z"], lt.inputs[0])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs["A"].default_value = (*low, 1); mx.inputs["B"].default_value = (*high, 1)
    nt.links.new(lt.outputs[0], mx.inputs["Factor"]); nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
    return m
CW, CD, CH = 3.4, 3.8, 3.0
M_CWALL = two_tone("M_CellWall", (0.02, 0.22, 0.42), (0.92, 0.78, 0.55), 1.2)
M_CFLOOR = noise_mat("M_CellFloor", (0.35, 0.16, 0.08), (0.48, 0.24, 0.12), scale=5, rough=0.6, bump=0.2)
cell = room("CE_", CX, CW, CD, CH, M_CWALL, M_CFLOOR, mat("M_CellCeil", (0.85, 0.80, 0.70), rough=0.9), C_CE, skip=("WallB",))
# back wall with a barred window (wall pieces around a 0.9 x 0.8 opening at z 1.7-2.5)
WX0, WX1, WZ0, WZ1 = -0.45, 0.45, 1.75, 2.55
yb = CX.y + CD / 2 + 0.05
for nm, x0, x1, z0, z1 in (("L", -CW / 2, WX0, 0, CH), ("R", WX1, CW / 2, 0, CH), ("B", WX0, WX1, 0, WZ0), ("T", WX0, WX1, WZ1, CH)):
    o = box("CE_WallB" + nm, (x1 - x0, 0.25, z1 - z0), CX + Vector(((x0 + x1) / 2, CD / 2 + 0.125, (z0 + z1) / 2)), M_CWALL, bevel=0.0)
    to_col(o, C_CE)
    # the wall material splits by object z: shift its texture space so the split stays at 1.2 m above the floor
for k in range(5):
    to_col(cyl("CE_Bar%d" % k, 0.014, WZ1 - WZ0, CX + Vector((WX0 + (k + 1) * (WX1 - WX0) / 6, CD / 2 + 0.12, (WZ0 + WZ1) / 2)), mat("M_Iron", (0.06, 0.06, 0.07), rough=0.4, metal=0.8), verts=10), C_CE)
# warm sun through the window (outside: a bright sky card)
to_col(box("CE_Outside", (3, 0.05, 2), CX + Vector((0, CD / 2 + 2.2, 2.1)), grad_card_mat("M_CellSky", (0.35, 0.70, 1.0), (1.0, 0.92, 0.75), -1, 1, 3.0), bevel=0.0), C_CE)
Lsun = bpy.data.lights.new("CE_SunLight", 'SPOT'); Lsun.energy = 2500; Lsun.spot_size = math.radians(30); Lsun.color = (1.0, 0.82, 0.55); Lsun.shadow_soft_size = 0.05
lo = bpy.data.objects.new("CE_SunLight", Lsun); lo.location = CX + Vector((0.3, CD / 2 + 1.8, 3.4)); C_CE.objects.link(lo)
lo.rotation_euler = (Vector((-0.2, -2.6, -2.3))).to_track_quat('-Z', 'Y').to_euler()
for nm, loc, e in (("CE_Fill", CX + Vector((-1.0, -1.2, 2.6)), 160), ("CE_Fill2", CX + Vector((1.2, 0.2, 2.6)), 90)):
    Ld = bpy.data.lights.new(nm, 'AREA'); Ld.energy = e; Ld.size = 1.6; Ld.color = (1.0, 0.9, 0.8)
    lo2 = bpy.data.objects.new(nm, Ld); lo2.location = loc; C_CE.objects.link(lo2)
    lo2.rotation_euler = (Vector((0, 0, 0)) - Vector((0, 0, 1))).to_track_quat('-Z', 'Y').to_euler()
# cot with mattress + blanket against the left wall
M_WOOD = noise_mat("M_CotWood", (0.30, 0.12, 0.04), (0.42, 0.18, 0.06), scale=30, rough=0.5)
join([box("CE_CotFrame", (0.8, 1.9, 0.06), CX + Vector((-CW / 2 + 0.45, 0.6, 0.42)), M_WOOD, bevel=0.01)] +
     [box("CE_CotLeg%d" % k, (0.05, 0.05, 0.42), CX + Vector((-CW / 2 + 0.45 + sx * 0.36, 0.6 + sy * 0.9, 0.21)), M_WOOD, bevel=0.005) for k, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))],
     "CE_Cot")
box("CE_Mattress", (0.76, 1.86, 0.12), CX + Vector((-CW / 2 + 0.45, 0.6, 0.51)), fabric("M_Mattress", (0.85, 0.80, 0.68), scale=500), bevel=0.04, segs=4)
box("CE_Blanket", (0.80, 1.0, 0.03), CX + Vector((-CW / 2 + 0.45, 1.0, 0.585)), fabric("M_Blanket", (0.55, 0.06, 0.06), scale=500, bump=0.35), bevel=0.012, segs=3)
box("CE_Shelf", (0.6, 0.25, 0.03), CX + Vector((CW / 2 - 0.35, 1.2, 1.5)), M_WOOD, bevel=0.005)
box("CE_Book", (0.16, 0.2, 0.035), CX + Vector((CW / 2 - 0.40, 1.2, 1.535)), mat("M_Book", (0.05, 0.25, 0.10), rough=0.5), bevel=0.003)
# barred door in the front wall (CC-BY prison cell door), set into a door opening
CELLDOOR = append_v012(["celldoor"])["celldoor"]; CELLDOOR.name = "CE_Door"; to_col(CELLDOOR, C_CE)
print("DOOR dims", tuple(round(v, 3) for v in CELLDOOR.dimensions))

# ================================================================== SHRINE
bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children["SHRINE"]
M_SWALL = noise_mat("M_ShrineWall", (0.42, 0.02, 0.05), (0.55, 0.04, 0.08), scale=5, rough=0.6, bump=0.08)
M_MARBLE = noise_mat("M_Marble", (0.93, 0.90, 0.85), (0.99, 0.97, 0.93), scale=12, rough=0.3, bump=0.03, coat=0.3)
M_SFLOOR = tiles("M_ShrineFloor", (0.90, 0.86, 0.78), (0.20, 0.08, 0.10), (0.6, 0.55, 0.5), scale=3.0)
room("SH_", HX, 6, 6, 4.5, M_SWALL, M_SFLOOR, mat("M_ShrineCeil", (0.10, 0.05, 0.30), rough=0.6), C_SH)
# apse niche: a gold-trimmed arch frame on the back wall behind the statue
SB_Y = HX.y + 2.6
box("SH_Niche", (1.9, 0.2, 3.6), HX + Vector((0, SB_Y - HX.y + 0.25, 1.8)), mat("M_NicheBlue", (0.02, 0.10, 0.55), rough=0.5), bevel=0.0)
for sx in (-1, 1):
    to_col(lathe("SH_Pil%d" % sx, [(0.13, 0), (0.13, 0.2), (0.10, 0.3)] + [(0.10, 0.3 + 2.6 * u) for u in (0.3, 0.6, 1.0)] + [(0.14, 3.0), (0.14, 3.15)], M_GOLD, segs=24, loc=HX + Vector((sx * 1.0, SB_Y - HX.y, 0))), C_SH)
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.07, location=HX + Vector((0, SB_Y - HX.y, 3.15)), rotation=(math.pi / 2, 0, 0))
arch = bpy.context.active_object; arch.name = "SH_Arch"; arch.data.materials.append(M_GOLD)
bm = bmesh.new(); bm.from_mesh(arch.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.0], context='VERTS'); bm.to_mesh(arch.data); bm.free()
ped = lathe("SH_Pedestal", [(0.45, 0), (0.45, 0.12), (0.38, 0.2), (0.32, 0.3), (0.32, 0.95), (0.38, 1.02), (0.44, 1.1), (0.44, 1.18)], M_MARBLE, segs=48, loc=HX + Vector((0, SB_Y - HX.y, 0)))
MARY_ROT = float(os.environ.get('MARY_ROT', '0'))
STAT = append_v012(["crown", "candles"])
_before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(PKG, "assets/mary.glb"))
_new = [o for o in bpy.data.objects if o not in _before]
_meshes = [o for o in _new if o.type == 'MESH']
for o in _meshes:
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for o in _new:
    if o not in _meshes: bpy.data.objects.remove(o, do_unlink=True)
MARY = join(_meshes, "SH_Mary") if len(_meshes) > 1 else _meshes[0]
MARY.name = "SH_Mary"; to_col(MARY, C_SH)
bpy.context.view_layer.objects.active = MARY; MARY.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
MARY.rotation_mode = 'XYZ'
soften(MARY, rough_min=0.35)
for p_ in MARY.data.polygons: p_.use_smooth = True
CROWN = STAT["crown"]; CROWN.name = "SH_Crown"; to_col(CROWN, C_SH); CROWN.rotation_mode = 'XYZ'; CROWN.rotation_euler = (0, 0, 0)
CANDLES = STAT["candles"]; CANDLES.name = "SH_Candles0"; to_col(CANDLES, C_SH)
bpy.context.view_layer.update()
s_ = 1.35 / MARY.dimensions.z
MARY.scale = (s_, s_, s_); MARY.rotation_mode = 'XYZ'; MARY.rotation_euler = (0, 0, math.radians(MARY_ROT)); bpy.context.view_layer.update()
bbm = [MARY.matrix_world @ Vector(c) for c in MARY.bound_box]
MARY.location += HX + Vector((0, SB_Y - HX.y, 1.18)) - Vector(((min(v.x for v in bbm) + max(v.x for v in bbm)) / 2, (min(v.y for v in bbm) + max(v.y for v in bbm)) / 2, min(v.z for v in bbm)))
bpy.context.view_layer.update()
mv = [MARY.matrix_world @ v.co for v in MARY.data.vertices]
mtop = max(v.z for v in mv)
headv = [v for v in mv if v.z > mtop - 0.07]
hcx = sorted(v.x for v in headv)[len(headv) // 2]; hcy = sorted(v.y for v in headv)[len(headv) // 2]
headv = [v for v in mv if v.z > mtop - 0.09 and (v.x - hcx) ** 2 + (v.y - hcy) ** 2 < 0.09 ** 2]
hw = max(max(abs(v.x - hcx) for v in headv), max(abs(v.y - hcy) for v in headv)) * 2
cs = (hw * 1.12) / max(CROWN.dimensions.x, CROWN.dimensions.y)
CROWN.scale = (cs, cs, cs); bpy.context.view_layer.update()
bbc = [CROWN.matrix_world @ Vector(c) for c in CROWN.bound_box]
CROWN.location += Vector((hcx, hcy, mtop - 0.50 * (max(v.z for v in bbc) - min(v.z for v in bbc)))) - Vector(((min(v.x for v in bbc) + max(v.x for v in bbc)) / 2, (min(v.y for v in bbc) + max(v.y for v in bbc)) / 2, min(v.z for v in bbc)))
print("MARY head", round(hcx, 3), round(hcy, 3), round(mtop, 3), "width", round(hw, 3), "crown scale", round(cs, 3))
for k, (x_, y_) in enumerate(((-0.75, -0.35), (0.75, -0.35), (-1.15, 0.0), (1.15, 0.0))):
    st_ = box("SH_CandleStand%d" % k, (0.5, 0.3, 0.04), HX + Vector((x_, SB_Y - HX.y + y_, 0.9)), M_GOLD, bevel=0.01)
    to_col(cyl("SH_CandleLeg%d" % k, 0.02, 0.88, HX + Vector((x_, SB_Y - HX.y + y_, 0.44)), M_GOLD, verts=12), C_SH)
    cd_ = CANDLES if k == 0 else CANDLES.copy()
    if k: C_SH.objects.link(cd_); cd_.name = "SH_Candles%d" % k
    bbx = [CANDLES.matrix_world @ Vector(c) for c in CANDLES.bound_box] if k == 0 else None
    cd_.location = HX + Vector((x_, SB_Y - HX.y + y_, 0.92)); cd_.rotation_euler = (0, 0, k * 1.1)
    Lc = bpy.data.lights.new("SH_CandleLight%d" % k, 'POINT'); Lc.energy = 8; Lc.color = (1.0, 0.62, 0.25); Lc.shadow_soft_size = 0.02
    lc_ = bpy.data.objects.new("SH_CandleLight%d" % k, Lc); lc_.location = HX + Vector((x_, SB_Y - HX.y + y_, 1.32)); C_SH.objects.link(lc_)
print("MARY dims", tuple(round(v, 3) for v in MARY.dimensions), "CROWN", tuple(round(v, 3) for v in CROWN.dimensions), "CANDLES", tuple(round(v, 3) for v in CANDLES.dimensions))
for nm, loc, e, c_ in (("SH_Key", HX + Vector((-1.6, -1.0, 3.2)), 260, (1.0, 0.85, 0.65)), ("SH_Fill", HX + Vector((1.8, -2.0, 2.0)), 120, (1.0, 0.8, 0.6)),
                       ("SH_StatueSpot", HX + Vector((0.4, 0.6, 4.2)), 160, (1.0, 0.95, 0.85))):
    Ld = bpy.data.lights.new(nm, 'AREA'); Ld.energy = e; Ld.size = 1.0; Ld.color = c_
    lo2 = bpy.data.objects.new(nm, Ld); lo2.location = loc; C_SH.objects.link(lo2)
    tt = lo2.constraints.new('TRACK_TO'); tt.target = ped; tt.track_axis = 'TRACK_NEGATIVE_Z'; tt.up_axis = 'UP_Y'
# a high round window (bright) at the left wall for the light bridge into the shrine
bpy.ops.mesh.primitive_circle_add(vertices=48, radius=0.5, fill_type='NGON', location=HX + Vector((-2.98, 0.6, 3.2)), rotation=(0, math.pi / 2, 0))
win = bpy.context.active_object; win.name = "SH_RoundWindow"; win.data.materials.append(mat("M_ShWin", (1, 0.95, 0.85), emit=((1.0, 0.92, 0.75), 12.0)))

# ================================================================== world, colour, render
w = bpy.data.worlds.new("Sky"); sc.world = w; w.use_nodes = True; nt = w.node_tree
bg = nt.nodes["Background"]
tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sp.inputs[0])
mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 0.6
nt.links.new(sp.outputs["Z"], mr.inputs["Value"])
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.75, 0.90, 1.0, 1); cr.color_ramp.elements[1].color = (0.08, 0.42, 0.95, 1)
nt.links.new(mr.outputs["Result"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 1.0
sc.render.engine = 'CYCLES'; sc.cycles.samples = 28; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.05
sc.cycles.adaptive_min_samples = 14
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 4
sc.cycles.transparent_max_bounces = 12; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
sc.render.use_persistent_data = True; sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 1
sc.cycles.texture_limit_render = '2048'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.0
cam_d = bpy.data.cameras.new("CAM_Film"); cam_d.lens = 35; cam_d.clip_start = 0.004; cam_d.clip_end = 300
cam = bpy.data.objects.new("CAM_Film", cam_d); sc.collection.objects.link(cam); sc.camera = cam
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("BUILD_DONE", OUT)
