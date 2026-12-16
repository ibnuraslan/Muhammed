# C27 shared helpers (exec'd by the stage scripts; expects A, HERE, PIPE, sc, R_ in scope)
import bpy, math, os, random, bmesh
from mathutils import Vector, Matrix, Quaternion

def lin(c): return ((c / 12.92) if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
def basis(xdir, zdir):
    """rotation matrix with local X along xdir and local Z along zdir (orthogonalised)"""
    x = Vector(xdir).normalized(); z = Vector(zdir); z = (z - x * z.dot(x)).normalized(); y = z.cross(x)
    return Matrix((x, y, z)).transposed()
def orient(o, loc, xdir, zdir):
    o.matrix_world = Matrix.Translation(loc) @ basis(xdir, zdir).to_4x4()
def key_scale(o, f, s):
    o.scale = s; o.keyframe_insert("scale", frame=f)
def key_vis(o, f, vis):
    o.hide_render = not vis; o.hide_viewport = not vis
    o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
    for fc in (o.animation_data.action.fcurves if hasattr(o.animation_data.action, "fcurves") else []):
        if fc.data_path in ("hide_render", "hide_viewport"):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
def link(o):
    if o.name not in sc.collection.objects: sc.collection.objects.link(o)
    return o

# ------------------------------------------------------------------ materials
def _box_tex(nt, path, colorspace=None):
    N, L = nt.nodes, nt.links
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True); t.projection = 'BOX'; t.projection_blend = 0.3
    if colorspace: t.image.colorspace_settings.name = colorspace
    return t
def bark_mat(name, tint=(0.6, 0.4, 0.3, 1), scale=22.0, xray=False, pulse=False):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links
    bs = N["Principled BSDF"]; out = N["Material Output"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3
    L.new(tc.outputs["Object"], mp.inputs[0])
    d = os.path.join(A, "ph/bark_brown_02/textures"); fs = os.listdir(d)
    dif = _box_tex(nt, os.path.join(d, [f for f in fs if "diff" in f][0])); L.new(mp.outputs[0], dif.inputs[0])
    nor = _box_tex(nt, os.path.join(d, [f for f in fs if "nor_gl" in f][0]), 'Non-Color'); L.new(mp.outputs[0], nor.inputs[0])
    mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
    L.new(dif.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = tuple(min(1, c * 2.0) for c in tint[:3]) + (1,)
    L.new(mx.outputs[2], bs.inputs["Base Color"])
    nm = N.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.2; L.new(nor.outputs[0], nm.inputs["Color"]); L.new(nm.outputs[0], bs.inputs["Normal"])
    bs.inputs["Roughness"].default_value = 0.45; bs.inputs["Specular IOR Level"].default_value = 0.55
    if pulse: add_pulse(m)
    if xray:
        geo = N.new("ShaderNodeNewGeometry"); cen = N.new("ShaderNodeCombineXYZ"); cen.name = "XrayCentre"
        dist = N.new("ShaderNodeVectorMath"); dist.operation = 'DISTANCE'; L.new(geo.outputs["Position"], dist.inputs[0]); L.new(cen.outputs[0], dist.inputs[1])
        mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 0.07; mr.inputs[2].default_value = 0.11; mr.inputs[3].default_value = 1; mr.inputs[4].default_value = 0
        L.new(dist.outputs["Value"], mr.inputs[0])
        amt = N.new("ShaderNodeValue"); amt.name = "XrayAmt"; amt.outputs[0].default_value = 0.0
        mul = N.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; L.new(mr.outputs[0], mul.inputs[0]); L.new(amt.outputs[0], mul.inputs[1])
        mul2 = N.new("ShaderNodeMath"); mul2.operation = 'MULTIPLY'; mul2.inputs[1].default_value = 0.85; L.new(mul.outputs[0], mul2.inputs[0])
        tr = N.new("ShaderNodeBsdfTransparent")
        fr = N.new("ShaderNodeFresnel"); fr.inputs[0].default_value = 1.2
        em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = (0.3, 1.0, 0.9, 1); em.inputs[1].default_value = 1.5
        rim = N.new("ShaderNodeMixShader"); L.new(fr.outputs[0], rim.inputs[0]); L.new(tr.outputs[0], rim.inputs[1]); L.new(em.outputs[0], rim.inputs[2])
        ms = N.new("ShaderNodeMixShader"); L.new(mul2.outputs[0], ms.inputs[0])
        src = out.inputs[0].links[0].from_socket
        L.new(src, ms.inputs[1]); L.new(rim.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], out.inputs[0])
    return m
def add_pulse(m):
    """root-to-crown light pulses: bands in world Z rising with PulseT, coloured per band index, gated by PulseOn"""
    nt = m.node_tree; N, L = nt.nodes, nt.links; out = N["Material Output"]
    if "PulseT" in N: return
    geo = N.new("ShaderNodeNewGeometry"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    t = N.new("ShaderNodeAttribute"); t.attribute_type = 'VIEW_LAYER'; t.attribute_name = "PulseT"; t.name = "PulseT"
    on = N.new("ShaderNodeAttribute"); on.attribute_type = 'VIEW_LAYER'; on.attribute_name = "PulseOn"
    sub = N.new("ShaderNodeMath"); sub.operation = 'SUBTRACT'; L.new(sep.outputs[2], sub.inputs[0]); L.new(t.outputs["Fac"], sub.inputs[1])
    div = N.new("ShaderNodeMath"); div.operation = 'DIVIDE'; div.inputs[1].default_value = 1.1; L.new(sub.outputs[0], div.inputs[0])
    fr = N.new("ShaderNodeMath"); fr.operation = 'FRACT'; L.new(div.outputs[0], fr.inputs[0])
    fl = N.new("ShaderNodeMath"); fl.operation = 'FLOOR'; L.new(div.outputs[0], fl.inputs[0])
    band = N.new("ShaderNodeMapRange"); band.interpolation_type = 'SMOOTHERSTEP'
    band.inputs[1].default_value = 0.0; band.inputs[2].default_value = 0.18; band.inputs[3].default_value = 1; band.inputs[4].default_value = 0
    L.new(fr.outputs[0], band.inputs[0])
    hue = N.new("ShaderNodeMath"); hue.operation = 'MULTIPLY'; hue.inputs[1].default_value = 0.137; L.new(fl.outputs[0], hue.inputs[0])
    hf = N.new("ShaderNodeMath"); hf.operation = 'FRACT'; L.new(hue.outputs[0], hf.inputs[0])
    cr = N.new("ShaderNodeCombineColor"); cr.mode = 'HSV'; L.new(hf.outputs[0], cr.inputs[0]); cr.inputs[1].default_value = 0.75; cr.inputs[2].default_value = 1.0
    st = N.new("ShaderNodeMath"); st.operation = 'MULTIPLY'; L.new(band.outputs[0], st.inputs[0]); L.new(on.outputs["Fac"], st.inputs[1])
    st2 = N.new("ShaderNodeMath"); st2.operation = 'MULTIPLY'; st2.inputs[1].default_value = 9.0; L.new(st.outputs[0], st2.inputs[0])
    em = N.new("ShaderNodeEmission"); L.new(cr.outputs[0], em.inputs[0]); L.new(st2.outputs[0], em.inputs[1])
    add = N.new("ShaderNodeAddShader"); src = out.inputs[0].links[0].from_socket
    L.new(src, add.inputs[0]); L.new(em.outputs[0], add.inputs[1]); L.new(add.outputs[0], out.inputs[0])
def cambium_mat():
    m = bpy.data.materials.new("Cambium"); m.use_nodes = True; bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.62, 0.78, 0.30, 1); bs.inputs["Roughness"].default_value = 0.12
    bs.inputs["Coat Weight"].default_value = 0.8; bs.inputs["Coat Roughness"].default_value = 0.05
    nz = m.node_tree.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 250
    bp = m.node_tree.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.15
    m.node_tree.links.new(nz.outputs[0], bp.inputs["Height"]); m.node_tree.links.new(bp.outputs[0], bs.inputs["Normal"])
    return m
def glow_mat(name, col, strength):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes
    N.remove(N["Principled BSDF"]); em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = col; em.inputs[1].default_value = strength
    m.node_tree.links.new(em.outputs[0], N["Material Output"].inputs[0]); return m
def sap_mat():
    if "Sap" in bpy.data.materials: return bpy.data.materials["Sap"]
    m = bpy.data.materials.new("Sap"); m.use_nodes = True; bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (1.0, 0.85, 0.45, 1); bs.inputs["Roughness"].default_value = 0.02
    bs.inputs["Transmission Weight"].default_value = 0.85; bs.inputs["IOR"].default_value = 1.45; bs.inputs["Specular IOR Level"].default_value = 1.0
    return m
def tape_mat():
    m = bpy.data.materials.new("GraftTape"); m.use_nodes = True; bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.55, 0.95, 0.45, 1); bs.inputs["Roughness"].default_value = 0.15
    bs.inputs["Transmission Weight"].default_value = 0.35; bs.inputs["Coat Weight"].default_value = 0.6
    nt = m.node_tree; out = nt.nodes["Material Output"]; tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader"); v = nt.nodes.new("ShaderNodeValue"); v.name = "TapeXray"; v.outputs[0].default_value = 0.0
    nt.links.new(v.outputs[0], mx.inputs[0]); nt.links.new(bs.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    return m

# ------------------------------------------------------------------ geometry
def curve_obj(name, pts, radii, mat=None, res=8):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1.0; cu.bevel_resolution = res // 2
    cu.use_fill_caps = True; cu.bevel_factor_mapping_end = 'SPLINE'
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, P, r in zip(sp.points, pts, radii): p.co = (P[0], P[1], P[2], 1); p.radius = r
    o = bpy.data.objects.new(name, cu); link(o)
    if mat: cu.materials.append(mat)
    return o
def sliver(name, L_, W_, T_, mat=None):
    """a thin shield-shaped sliver (lens outline, domed top), local X = length, Z = thickness"""
    bm = bmesh.new(); seg = 24; rings = 5
    verts = []
    for j in range(rings + 1):
        v = j / rings; row = []
        for i in range(seg + 1):
            u = i / seg; x = (u - 0.5) * L_; w = W_ * 0.5 * math.sin(math.pi * u) ** 0.8
            y = (v - 0.5) * 2 * w; z = T_ * (1 - (2 * v - 1) ** 2) * math.sin(math.pi * u) ** 0.5
            row.append(bm.verts.new((x, y, z)))
        verts.append(row)
    for j in range(rings):
        for i in range(seg):
            try: bm.faces.new((verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]))
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); link(o)
    if mat: me.materials.append(mat)
    return o
def bead(name, r):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=r); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(sap_mat()); o = bpy.data.objects.new(name, me); link(o); return o
def bud_obj(name):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=12, radius=0.0032)
    for v in bm.verts:
        z = v.co.z / 0.0032; v.co.z = (z + 1) * 0.0042; s = 1 - 0.55 * max(0, z); v.co.x *= s; v.co.y *= s
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    m = bpy.data.materials.new("BudMat"); m.use_nodes = True; bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.45, 0.55, 0.12, 1); bs.inputs["Roughness"].default_value = 0.25; bs.inputs["Coat Weight"].default_value = 0.5
    gr = m.node_tree.nodes.new("ShaderNodeTexGradient"); tc = m.node_tree.nodes.new("ShaderNodeTexCoord")
    mp = m.node_tree.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, R_(-90), 0); mp.inputs["Scale"].default_value = (120, 120, 120)
    cr = m.node_tree.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.35, 0.55, 0.08, 1); cr.color_ramp.elements[1].color = (0.75, 0.18, 0.15, 1)
    m.node_tree.links.new(tc.outputs["Object"], mp.inputs[0]); m.node_tree.links.new(mp.outputs[0], gr.inputs[0])
    m.node_tree.links.new(gr.outputs[0], cr.inputs[0]); m.node_tree.links.new(cr.outputs[0], bs.inputs["Base Color"])
    me.materials.append(m); o = bpy.data.objects.new(name, me); link(o); return o
def stalk_obj(name):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.0011, radius2=0.0008, depth=0.022)
    for v in bm.verts: v.co.z += 0.011
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    m = bpy.data.materials.new("StalkMat"); m.use_nodes = True; bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.35, 0.5, 0.1, 1); bs.inputs["Roughness"].default_value = 0.35
    me.materials.append(m); o = bpy.data.objects.new(name, me); link(o)
    o.rotation_euler = (0, R_(35), 0); return o
def import_glb(path, name, join=True):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == 'MESH']
    for o in meshes:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    for o in new:
        if o.type != 'MESH': bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if join and len(meshes) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.name = name
    for c in list(o.users_collection):
        if c != sc.collection: c.objects.unlink(o)
    link(o); return o
def straighten_knife(kn):
    """the downloaded pocket knife is half open: rotate the blade's loose part about the pivot (X axis at origin) to fully open"""
    bm = bmesh.new(); bm.from_mesh(kn.data); bm.verts.ensure_lookup_table()
    seen = set(); parts = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; comp = []; seen.add(v.index)
        while st:
            a = st.pop(); comp.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in seen: seen.add(b.index); st.append(b)
        parts.append(comp)
    blade = [p for p in parts if sum(v.co.z for v in p) / len(p) < -0.03]
    bl = [v for p in blade for v in p]
    c = sum((v.co for v in bl), Vector()) / max(1, len(bl))
    ang = math.atan2(c.z, c.y)                      # blade direction in the YZ plane
    R = Matrix.Rotation(-ang, 4, 'X')
    for v in bl: v.co = R @ v.co
    print("KNIFE parts", len(parts), "blade verts", len(bl), "rotated", math.degrees(-ang))
    bm.to_mesh(kn.data); bm.free()
    for mat in kn.data.materials:
        bs = mat.node_tree.nodes.get("Principled BSDF")
        if bs: bs.inputs["Roughness"].default_value = 0.22
def helix_tape(name, C, axis, r, length, turns, ref):
    x = Vector(ref).normalized(); x = (x - axis * x.dot(axis)).normalized(); y = axis.cross(x)
    n = int(turns * 32); pts = []
    for i in range(n + 1):
        t = i / n; a = t * turns * 2 * math.pi
        pts.append(C + axis * (length * (t - 0.5)) + (x * math.cos(a) + y * math.sin(a)) * r)
    o = curve_obj(name, pts, [1.0] * len(pts), mat=tape_mat())
    o.data.bevel_depth = 0.0; o.data.extrude = 0.0
    prof = bpy.data.curves.new(name + "_prof", 'CURVE'); sp = prof.splines.new('POLY'); sp.points.add(4)
    for p, (u, v) in zip(sp.points, ((-0.0003, -0.0045), (0.0003, -0.0045), (0.0003, 0.0045), (-0.0003, 0.0045), (-0.0003, -0.0045))): p.co = (u, v, 0, 1)
    po = bpy.data.objects.new(name + "_prof", prof); link(po); po.hide_render = po.hide_viewport = True
    o.data.bevel_mode = 'OBJECT'; o.data.bevel_object = po; o.data.use_fill_caps = False
    return o

# ------------------------------------------------------------------ leaves, blossoms, growing branches
_LEAF = None
def leaf_src():
    global _LEAF
    if _LEAF is None:
        _LEAF = import_glb(os.path.join(A, "sf/leaf.glb"), "LeafSrc")
        me = _LEAF.data
        zmin = min(v.co.z for v in me.vertices); zmax = max(v.co.z for v in me.vertices); h = zmax - zmin
        cx = sum(v.co.x for v in me.vertices) / len(me.vertices); cy = sum(v.co.y for v in me.vertices) / len(me.vertices)
        for v in me.vertices: v.co = (v.co - Vector((cx, cy, zmin))) / h        # 1 m tall, stem at origin, tip +Z
        for mat in me.materials:
            nt = mat.node_tree; bs = nt.nodes.get("Principled BSDF")
            for nd in list(nt.nodes):
                if nd.type == 'TEX_IMAGE' and bs and any(l.to_socket == bs.inputs["Base Color"] for l in nd.outputs[0].links):
                    hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Hue"].default_value = 0.56; hs.inputs["Saturation"].default_value = 1.5; hs.inputs["Value"].default_value = 1.1
                    nt.links.new(nd.outputs[0], hs.inputs["Color"]); nt.links.new(hs.outputs[0], bs.inputs["Base Color"])
            if bs: bs.inputs["Roughness"].default_value = 0.35; bs.inputs["Coat Weight"].default_value = 0.3
        _LEAF.hide_render = _LEAF.hide_viewport = True; _LEAF.location = (0, 0, -50)
    return _LEAF
def leaf_copy(name, size):
    o = bpy.data.objects.new(name, leaf_src().data); link(o); o.scale = (size,) * 3; return o
_FLOWER = None
def flower_src():
    global _FLOWER
    if _FLOWER is None:
        _FLOWER = import_glb(os.path.join(A, "sf/flower_white.glb"), "FlowerSrc")
        me = _FLOWER.data; vs = [v.co for v in me.vertices]
        c = sum(vs, Vector()) / len(vs); top = max(v.z for v in vs); h = max(max(v.x for v in vs) - min(v.x for v in vs), max(v.y for v in vs) - min(v.y for v in vs))
        for v in me.vertices: v.co = (v.co - Vector((c.x, c.y, top - 0.15 * h))) / h      # 1 m across, petal plane near origin
        # petals tinted per object colour (Object Info > Color); stamens and stem keep their own colour
        for mat in me.materials:
            nt = mat.node_tree; bs = nt.nodes.get("Principled BSDF")
            if not bs: continue
            src = bs.inputs["Base Color"].links[0].from_socket if bs.inputs["Base Color"].links else None
            oi = nt.nodes.new("ShaderNodeObjectInfo"); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
            mx.inputs[0].default_value = 1.0
            if src: nt.links.new(src, mx.inputs[6])
            else: mx.inputs[6].default_value = bs.inputs["Base Color"].default_value[:]
            nt.links.new(oi.outputs["Color"], mx.inputs[7]); nt.links.new(mx.outputs[2], bs.inputs["Base Color"])
            bs.inputs["Roughness"].default_value = 0.4
            if "Subsurface Weight" in bs.inputs: bs.inputs["Subsurface Weight"].default_value = 0.2
            nt.links.new(mx.outputs[2], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = 0.35
        _FLOWER.hide_render = _FLOWER.hide_viewport = True; _FLOWER.location = (0, 0, -50)
    return _FLOWER
def flower_copy(name, size, colour):
    o = bpy.data.objects.new(name, flower_src().data); link(o); o.scale = (size,) * 3; o.color = colour; return o
def grow_branch(name, pts, r0, r1, mat, f0, f1):
    o = curve_obj(name, pts, [r0 * (1 - i / (len(pts) - 1)) + r1 * i / (len(pts) - 1) for i in range(len(pts))], mat=mat)
    o.data.bevel_factor_mapping_end = 'SPLINE'
    o.data.bevel_factor_end = 0.0; o.data.keyframe_insert("bevel_factor_end", frame=f0)
    o.data.bevel_factor_end = 1.0; o.data.keyframe_insert("bevel_factor_end", frame=f1)
    key_vis(o, 1, False); key_vis(o, f0, True)
    return o
def _pt(pts, t):
    f = t * (len(pts) - 1); i = min(len(pts) - 2, int(f)); u = f - i; return pts[i].lerp(pts[i + 1], u), (pts[i + 1] - pts[i]).normalized()
def _ease(t): return t * t * (3 - 2 * t)
def add_leaves(branch, pts, f0, f1, n, size, seed, tag="L"):
    rnd = random.Random(seed); out = []
    pts = [Vector(p) for p in pts]
    for k in range(n):
        t = 0.15 + 0.85 * (k + 0.5) / n; P, d = _pt(pts, t)
        side = d.cross(Vector((0, 0, 1))).normalized() * (1 if k % 2 else -1)
        ldir = (side * 0.8 + d * 0.5 + Vector((0, 0, 0.25))).normalized()
        lf = leaf_copy("%s_%s%d" % (branch.name, tag, k), size * (0.8 + 0.4 * rnd.random()))
        lf.matrix_world = Matrix.Translation(P) @ basis(d.cross(ldir), ldir).to_4x4() @ Matrix.Rotation(rnd.uniform(-0.4, 0.4), 4, 'Z') @ Matrix.Diagonal((lf.scale[0],) * 3 + (1,))
        fa = int(f0 + (f1 - f0) * _ease(t)) ; s = lf.scale.copy()
        key_scale(lf, 1, (0, 0, 0)); key_scale(lf, fa, (0, 0, 0)); key_scale(lf, fa + 40, s)
        out.append(lf)
    return out
BLOSSOMS = []
def add_blossoms(name, pts, f0, f1, n, colour, size, seed, tag, cluster=1, spread=0.03):
    rnd = random.Random(seed); out = []
    pts = [Vector(p) for p in pts]
    for k in range(n):
        t = 0.25 + 0.75 * rnd.random(); P, d = _pt(pts, t)
        for c in range(cluster):
            off = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.3, 1))) * spread
            ang_ = rnd.uniform(0, 6.283); up = Vector((math.cos(ang_), math.sin(ang_), rnd.uniform(0.2, 0.9))).normalized()
            fl = flower_copy("%s%d_%d" % (name, k, c), size * rnd.uniform(0.8, 1.2), colour)
            s = fl.scale.copy(); fl.matrix_world = Matrix.Translation(P + off) @ basis(up.orthogonal(), up).to_4x4() @ Matrix.Diagonal(tuple(s) + (1,))
            fa = int(f0 + (f1 - f0) * rnd.random())
            key_scale(fl, 1, (0, 0, 0)); key_scale(fl, fa, (0, 0, 0)); key_scale(fl, fa + 18, s)
            fl["tag"] = tag; out.append(fl); BLOSSOMS.append(fl)
    return out

# ------------------------------------------------------------------ MPFB hand actor
exec(open(os.path.join(PIPE, "anim_lib.py")).read(), globals())
exec(open(os.path.join(PIPE, "hand_poses.py")).read(), globals())
def make_hand_actor():
    from bl_ext.user_default.mpfb.services.humanservice import HumanService
    before = set(bpy.data.objects)
    info = HumanService._create_default_human_info_dict(); info["name"] = "HandActor"; info["rig"] = "default"
    info["phenotype"] = {"gender": 1.0, "age": 0.62, "muscle": 0.55, "weight": 0.45, "proportions": 0.6, "height": 0.7, "cupsize": 0.5, "firmness": 0.5,
                         "race": {"asian": 0.0, "caucasian": 1.0, "african": 0.0}}
    info["skin_mhmat"] = "middleage_caucasian_male/middleage_caucasian_male.mhmat"; info["skin_material_type"] = "ENHANCED_SSS"
    st = HumanService.get_default_deserialization_settings(); st["subdiv_levels"] = 1
    HumanService.deserialize_from_dict(info, st)
    new = [o for o in bpy.data.objects if o not in before]
    rig = next(o for o in new if o.type == 'ARMATURE')
    body = max((o for o in new if o.type == 'MESH'), key=lambda o: len(o.data.vertices))
    for o in new:
        if o.type == 'MESH' and o != body: o.hide_render = o.hide_viewport = True
    for c in list(rig.users_collection):
        if c != sc.collection: pass
    # mask: keep only the right forearm and hand
    keep = [vg.index for vg in body.vertex_groups if vg.name.endswith(".R") and vg.name.split(".")[0].startswith(("lowerarm", "wrist", "finger", "metacarpal"))]
    vg = body.vertex_groups.new(name="FOREARM_R")
    sel = []
    for v in body.data.vertices:
        w = sum(g.weight for g in v.groups if g.group in keep)
        if w > 0.5: sel.append(v.index)
    vg.add(sel, 1.0, 'REPLACE')
    mk = body.modifiers.new("ForearmOnly", 'MASK'); mk.vertex_group = "FOREARM_R"
    # move the mask to the top of the stack
    while body.modifiers.find("ForearmOnly") > 0: bpy.ops.object.modifier_move_up({"object": body}, modifier="ForearmOnly") if False else body.modifiers.move(body.modifiers.find("ForearmOnly"), 0)
    print("HAND actor", rig.name, body.name, "forearm verts", len(sel), "mods", [m.type for m in body.modifiers])
    R = make_human_ctrl(rig); add_hand_limits(rig)
    rig["R"] = 1
    return rig, body
def place_actor(rig, shoulder_world, face):
    f = Vector(face); f.z = 0; f.normalize()
    yaw = math.atan2(f.y, f.x) - math.atan2(-1, 0)       # MPFB faces -Y
    rig.rotation_euler = (0, 0, yaw); bpy.context.view_layer.update()
    sh = rig.matrix_world @ rig.data.bones["upperarm01.R"].head_local
    rig.location = rig.location + (Vector(shoulder_world) - sh); bpy.context.view_layer.update()
def hide_actor_outside(rig, body, ranges):
    key_vis(body, 1, False)
    for a, b in ranges:
        key_vis(body, a, True); key_vis(body, b + 1, False)
class HandDriver:
    def __init__(self, rig, s):
        self.rig = rig; self.s = s; self.pb = rig.pose.bones["IK_hand." + s]
    def ik_world(self):
        bpy.context.view_layer.update(); return self.rig.matrix_world @ self.pb.matrix
    def key_ik_world(self, f, Mw):
        self.pb.matrix = self.rig.matrix_world.inverted() @ Mw
        bpy.context.view_layer.update()
        self.pb.keyframe_insert("location", frame=f, group=self.pb.name); self.pb.keyframe_insert("rotation_quaternion", frame=f, group=self.pb.name)
    def _follow(self, obj, fgrip, frames):
        sc.frame_set(fgrip); O = obj.matrix_world.inverted() @ self.ik_world()
        for f in frames:
            sc.frame_set(f); self.key_ik_world(f, obj.matrix_world @ O)
        self.last = frames[-1]
    def grip_follow(self, obj, fgrip, frames, contact_local, handle=True):
        sc.frame_set(fgrip)
        C = obj.matrix_world @ contact_local
        sh = self.rig.matrix_world @ self.rig.pose.bones["upperarm01." + self.s].head
        ax = (obj.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
        appr = (C - sh); appr = (appr - ax * appr.dot(ax)).normalized()
        rep = grip_object(self.rig, self.s, fgrip, obj, C, appr, grip="wrap")
        print("GRIP knife", rep)
        self._follow(obj, fgrip, frames)
    def pinch_follow(self, obj, fgrip, frames):
        sc.frame_set(fgrip)
        C = obj.matrix_world @ Vector((0, 0, 0.016))
        sh = self.rig.matrix_world @ self.rig.pose.bones["upperarm01." + self.s].head
        appr = (C - sh).normalized()
        rep = grip_object(self.rig, self.s, fgrip, obj, C, appr, grip="pinch")
        print("PINCH stalk", rep)
        self._follow(obj, fgrip, frames)
    def index_press(self, obj, f0, f1, local_pt):
        """release the stalk, then the index fingertip presses the chip face (key at f0..f1)"""
        rig, s = self.rig, self.s
        apply_pose(rig, s, "pinch", f0 - 6); apply_pose(rig, s, "point", f0)
        for f, push in ((f0, 0.0012), (f0 + 8, -0.0004), (f1 - 8, -0.0004), (f1, 0.004)):
            sc.frame_set(f)
            T = obj.matrix_world @ local_pt
            nrm = (obj.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
            T = T + nrm * (0.0055 + push)          # fingertip pad radius
            M = self.ik_world() if f == f0 else self.ik_world()
            for _ in range(3):
                bpy.context.view_layer.update()
                tip = rig.matrix_world @ rig.pose.bones["finger2-3." + s].tail
                M = Matrix.Translation(T - tip) @ self.ik_world()
                self.key_ik_world(f, M)
        self.last = f1
    def leave(self, f0, f1, away):
        sc.frame_set(f0); M = self.ik_world(); self.key_ik_world(f0, M)
        apply_pose(self.rig, self.s, "relaxed", f1)
        self.key_ik_world(f1, Matrix.Translation(away) @ M)
def handle_point(kn): return Vector((0, -0.065, 0))

# ------------------------------------------------------------------ rigid hand: fingers posed once, the whole (masked) arm moves locked to the prop
class RigidHand:
    def __init__(self, rig, s="R"):
        self.rig = rig; self.s = s
        for c in [c for pb in rig.pose.bones for c in pb.constraints if c.type == 'IK']: c.influence = 0.0
    def _pts(self):
        bpy.context.view_layer.update(); P = self.rig.pose.bones; s = self.s; I = self.rig.matrix_world.inverted()
        g = lambda n, tail=False: (P[n].tail if tail else P[n].head).copy()
        return g, P
    def frame_for(self, pose, f):
        """pose fingers at frame f (keyed) and return (grip frame in rig space as 4x4, elbow dir in rig space)"""
        s = self.s; save = self.rig.matrix_world.copy(); self.rig.matrix_world = Matrix.Identity(4)
        apply_pose(self.rig, s, pose, f); sc.frame_set(f); g, P = self._pts()
        wr = g("wrist." + s); el = g("lowerarm01." + s)
        if pose == "wrap_grip":
            c = sum((g("finger%d-2.%s" % (k, s)) for k in (2, 3, 4, 5)), Vector()) / 4
            palm = wr.lerp(g("finger3-1." + s), 0.65)
            cen = c.lerp(palm, 0.45)
            a = (g("finger2-1." + s) - g("finger5-1." + s)).normalized()
            n = (cen - palm); n = (n - a * n.dot(a)).normalized()
            Y = a; Z = -n; X = Y.cross(Z).normalized(); Z = X.cross(Y)
        else:   # pinch: stalk between thumb tip and index tip, along the finger direction
            t = g("finger1-3." + s, True); i = g("finger2-3." + s, True); cen = (t + i) / 2
            pl = (t - i).normalized(); fd = (g("finger2-3." + s, True) - g("finger2-1." + s)).normalized()
            Z = (fd - pl * fd.dot(pl)).normalized(); X = pl; Y = Z.cross(X).normalized()
        R = Matrix((X, Y, Z)).transposed()
        self.rig.matrix_world = save
        return Matrix.Translation(cen) @ R.to_4x4(), (el - wr).normalized()
    def key_rig(self, f, Mw):
        self.rig.matrix_world = Mw; bpy.context.view_layer.update()
        self.rig.keyframe_insert("location", frame=f); self.rig.keyframe_insert("rotation_euler", frame=f)

def tape_mesh(name, C, axis, r, length, turns, ref, width=0.009, build=None):
    """flat grafting-tape ribbon lying on the branch surface (helix); build=(f0, f1) reveals it in wrap order"""
    axis = Vector(axis).normalized(); x = Vector(ref).normalized(); x = (x - axis * x.dot(axis)).normalized(); y = axis.cross(x)
    n = int(turns * 40); vs = []; fs = []
    for i in range(n + 1):
        t = i / n; a = t * turns * 2 * math.pi
        rad = (x * math.cos(a) + y * math.sin(a)) * r; c = C + axis * (length * (t - 0.5)) + rad
        vs += [tuple(c - axis * width / 2), tuple(c + axis * width / 2)]
        if i: fs.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    me = bpy.data.meshes.new(name); me.from_pydata(vs, [], fs)
    for p in me.polygons: p.use_smooth = True
    me.materials.append(tape_mat()); o = bpy.data.objects.new(name, me); link(o)
    so = o.modifiers.new("Thick", 'SOLIDIFY'); so.thickness = 0.0006; so.offset = 1.0
    if build:
        b = o.modifiers.new("Wrap", 'BUILD'); b.frame_start = build[0]; b.frame_duration = build[1] - build[0]
        o.modifiers.move(1, 0)
    return o
