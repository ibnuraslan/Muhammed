"""Rig the Filip eagle (rest = flight pose, faces -Y), split the upper beak, upgrade eye/beak/feather shading.
blender -b eagle_base.blend --python 02_rig_eagle.py -- out.blend"""
import bpy, bmesh, sys, math
import numpy as np
from mathutils import Vector, Matrix

out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene

# ---------------------------------------------------------------- armature
arm = bpy.data.armatures.new("EagleRig"); rig = bpy.data.objects.new("Eagle", arm)
sc.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
E = arm.edit_bones
def bone(n, h, t, par=None, conn=False, roll=0):
    b = E.new(n); b.head = Vector(h); b.tail = Vector(t); b.roll = roll
    if par: b.parent = E[par]; b.use_connect = conn
    return b
bone("root", (0, 0.05, -0.02), (0, -0.10, -0.02))
bone("spine", (0, 0.10, 0.06), (0, -0.17, 0.07), "root")
bone("neck", (0, -0.17, 0.07), (0, -0.31, 0.085), "spine", True)
bone("head", (0, -0.31, 0.085), (0, -0.43, 0.10), "neck", True)
bone("jaw", (0, -0.39, 0.075), (0, -0.50, 0.08), "head")
bone("tail", (0, 0.12, 0.05), (0, 0.32, 0.045), "spine")
bone("tail2", (0, 0.32, 0.045), (0, 0.53, 0.04), "tail", True)
for s, sx in (("L", 1), ("R", -1)):
    bone("shoulder." + s, (0.03 * sx, -0.10, 0.08), (0.10 * sx, -0.11, 0.08), "spine")
    bone("upperwing." + s, (0.10 * sx, -0.11, 0.08), (0.36 * sx, -0.16, 0.09), "shoulder." + s, True)
    bone("forewing." + s, (0.36 * sx, -0.16, 0.09), (0.66 * sx, -0.30, 0.11), "upperwing." + s, True)
    bone("handwing." + s, (0.66 * sx, -0.30, 0.11), (1.0 * sx, -0.30, 0.12), "forewing." + s, True)
    bone("thigh." + s, (0.06 * sx, 0.04, 0.02), (0.08 * sx, 0.12, -0.06), "spine")
    bone("foot." + s, (0.08 * sx, 0.12, -0.06), (0.09 * sx, 0.22, -0.12), "thigh." + s, True)
bpy.ops.object.mode_set(mode='OBJECT')

def segd(P, a, b):
    ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1)

ALLOW = {
    "E_body": ["root", "spine", "neck", "head", "tail", "shoulder.L", "shoulder.R", "upperwing.L", "upperwing.R", "thigh.L", "thigh.R"],
    "E_wing": ["spine", "shoulder.L", "shoulder.R", "upperwing.L", "upperwing.R", "forewing.L", "forewing.R", "handwing.L", "handwing.R"],
    "E_wingfeathers": ["spine", "upperwing.L", "upperwing.R", "forewing.L", "forewing.R", "handwing.L", "handwing.R", "tail"],
    "E_feet": ["thigh.L", "thigh.R", "foot.L", "foot.R"],
    "E_backfeathers": ["tail", "tail2", "spine"],
    "E_beak_upper": ["head"], "E_eyes": ["head"], "E_beak_lower": ["jaw"],
}
bones = {b.name: (np.array(b.head_local), np.array(b.tail_local)) for b in arm.bones}
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    key = next(k for k in sorted(ALLOW, key=len, reverse=True) if o.name.startswith(k))
    names = ALLOW[key]
    P = np.array([v.co[:] for v in o.data.vertices])
    D = np.stack([segd(P, *bones[n]) for n in names], 1)
    # side restriction: x>0 vertices cannot take .R bones and vice versa
    for j, n in enumerate(names):
        if n.endswith(".L"): D[P[:, 0] < -0.02, j] = 9
        if n.endswith(".R"): D[P[:, 0] > 0.02, j] = 9
    W = 1.0 / (D + 0.01) ** 4
    K = min(3, len(names)); top = np.argsort(-W, 1)[:, :K]
    Wt = np.take_along_axis(W, top, 1); Wt /= Wt.sum(1, keepdims=True)
    for n in names: o.vertex_groups.new(name=n)
    for i in range(len(P)):
        for k in range(K):
            if Wt[i, k] > 0.02: o.vertex_groups[names[top[i, k]]].add([i], float(Wt[i, k]), 'REPLACE')
    o.parent = rig
    m = o.modifiers.new("Armature", 'ARMATURE'); m.object = rig
    print("WEIGHTED", o.name, key)

# ---------------------------------------------------------------- beak split
up = bpy.data.objects["E_beak_upper"]
CUT_CO, CUT_NO = Vector((0, -0.488, 0.07)), Vector((0, 1, 0.35)).normalized()   # normal points back toward the head
def split(src, name, keep_front):
    me = src.data.copy(); me.name = name
    bm = bmesh.new(); bm.from_mesh(me)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=CUT_CO, plane_no=CUT_NO, clear_inner=not keep_front, clear_outer=keep_front)
    edges = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    # cap: fan from the centroid over the angle-sorted cut vertices, with a jittered middle ring (rough fracture)
    cv = list({v for e in edges for v in e.verts})
    cen = sum((v.co for v in cv), Vector()) / len(cv)
    u = CUT_NO.orthogonal().normalized(); w = CUT_NO.cross(u)
    cv.sort(key=lambda v: math.atan2((v.co - cen).dot(w), (v.co - cen).dot(u)))
    rng = np.random.default_rng(3 if keep_front else 4)
    sgn = 1 if keep_front else -1   # fracture bulges slightly outward from each piece
    mid = []
    for v in cv:
        p_ = cen.lerp(v.co, 0.55) + CUT_NO * float(rng.uniform(-0.0018, 0.0018)) * -sgn
        mid.append(bm.verts.new(p_))
    c0 = bm.verts.new(cen + CUT_NO * 0.0015 * -sgn)
    n = len(cv); cap = []
    for i in range(n):
        j = (i + 1) % n
        for quad in ((cv[i], cv[j], mid[j], mid[i]), (mid[i], mid[j], c0)):
            try: cap.append(bm.faces.new(quad))
            except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    print("CAP", name, len(edges), len(cap))
    for fc in cap: fc.material_index = 1
    bm.to_mesh(me); bm.free()
    o = src.copy(); o.data = me; o.name = name; sc.collection.objects.link(o)
    g = o.vertex_groups.get("head") or o.vertex_groups.new(name="head")
    g.add(list(range(len(me.vertices))), 1.0, 'REPLACE')   # the new cap verts must follow the head too
    return o
stump = split(up, "Beak_stump", keep_front=False)
tip = split(up, "Beak_tip", keep_front=True)
for o in (stump,):
    o.parent = rig
# the tip used for the shards / prosthetic is a free mesh (no armature)
tip.modifiers.clear(); tip.parent = None; tip.vertex_groups.clear()
tip.matrix_world = rig.matrix_world
up.name = "Beak_intact"

# ---------------------------------------------------------------- materials
def tex_linear():
    for img_node_mat in bpy.data.materials:
        if not img_node_mat.use_nodes: continue
        for n in img_node_mat.node_tree.nodes:
            if n.type == 'TEX_IMAGE': n.interpolation = 'Cubic'
tex_linear()

def keratin(name, col, sss=0.25):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = col
    p.inputs["Roughness"].default_value = 0.32
    p.inputs["Subsurface Weight"].default_value = sss
    p.inputs["Subsurface Radius"].default_value = (0.01, 0.006, 0.002)
    p.inputs["Subsurface Scale"].default_value = 0.01
    p.inputs["Coat Weight"].default_value = 0.25
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 180; n.inputs["Detail"].default_value = 6
    bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.08; bmp.inputs["Distance"].default_value = 0.0005
    nt.links.new(n.outputs["Fac"], bmp.inputs["Height"]); nt.links.new(bmp.outputs["Normal"], p.inputs["Normal"])
    return m
# keep the scanned beak texture, add SSS + coat + micro bump
for o in (up, stump, bpy.data.objects["E_beak_lower"]):
    for m in o.data.materials:
        p = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if p:
            p.inputs["Subsurface Weight"].default_value = 0.2
            p.inputs["Subsurface Radius"].default_value = (0.01, 0.006, 0.002)
            p.inputs["Subsurface Scale"].default_value = 0.01
            p.inputs["Coat Weight"].default_value = 0.2
            p.inputs["Roughness"].default_value = 0.35
tip.data.materials.clear(); tip.data.materials.append(up.data.materials[0])
# fracture cap colour: pale keratin inside
fr = keratin("Keratin_fracture", (0.95, 0.85, 0.62, 1), 0.4)
for o in (stump,): o.data.materials.append(fr)
tip.data.materials.append(fr)

# ---------------------------------------------------------------- new eyes
old = bpy.data.objects["E_eyes"]
P = np.array([v.co[:] for v in old.data.vertices])
for s, sx in (("L", 1), ("R", -1)):
    side = P[P[:, 0] * sx > 0]
    c = side.mean(0); r = float(np.linalg.norm(side - c, axis=1).max()) * 0.92
    me = bpy.data.meshes.new("Eye_" + s); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=24, radius=r); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    eo = bpy.data.objects.new("Eye." + s, me); sc.collection.objects.link(eo)
    # sphere axis points outward-forward (eagle eyes face forward-sideways)
    look = Vector((0.75 * sx, -0.66, 0.05)).normalized()
    eo.matrix_world = Matrix.Translation(Vector(c)) @ look.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    eo.parent = rig; eo.parent_type = 'BONE'; eo.parent_bone = "head"
    hb = rig.data.bones["head"]
    eo.matrix_parent_inverse = (rig.matrix_world @ hb.matrix_local @ Matrix.Translation((0, hb.length, 0))).inverted()
    eo["look"] = list(look)
bpy.data.objects.remove(old)
# eye material: gold iris + black pupil (by local Z), glossy wet coat
m = bpy.data.materials.new("EagleEye"); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
# radial distance from the local Z axis, normalised by radius via a map range (pupil < 0.35r, iris < 0.85r)
mth = nt.nodes.new("ShaderNodeVectorMath"); mth.operation = 'LENGTH'
cmb = nt.nodes.new("ShaderNodeCombineXYZ"); nt.links.new(sep.outputs[0], cmb.inputs[0]); nt.links.new(sep.outputs[1], cmb.inputs[1])
nt.links.new(cmb.outputs[0], mth.inputs[0])
ramp = nt.nodes.new("ShaderNodeValToRGB"); mr = nt.nodes.new("ShaderNodeMapRange")
mr.inputs["From Max"].default_value = r
nt.links.new(mth.outputs["Value"], mr.inputs["Value"]); nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
el = ramp.color_ramp.elements
el[0].position = 0.0; el[0].color = (0.003, 0.002, 0.001, 1)
el[1].position = 0.92; el[1].color = (0.15, 0.10, 0.05, 1)
e2 = el.new(0.36); e2.color = (0.005, 0.003, 0.001, 1)
e3 = el.new(0.40); e3.color = (0.85, 0.55, 0.08, 1)
e4 = el.new(0.75); e4.color = (0.95, 0.75, 0.25, 1)
e5 = el.new(0.86); e5.color = (0.55, 0.30, 0.04, 1)
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 600
mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs["Factor"].default_value = 0.35
nt.links.new(ramp.outputs["Color"], mix.inputs["A"]); nt.links.new(nz.outputs["Color"], mix.inputs["B"])
nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
p.inputs["Roughness"].default_value = 0.35
p.inputs["Coat Weight"].default_value = 1.0; p.inputs["Coat Roughness"].default_value = 0.02; p.inputs["Coat IOR"].default_value = 1.38
for s in "LR": bpy.data.objects["Eye." + s].data.materials.append(m)

# brow ridge: thicken the head feathers above the eye is skipped; rely on lighting. Fine feather bump on body/wings:
for mname in ("Mainbody", "Winngs", "Wingsfeathers", "backfeathers"):
    mm = bpy.data.materials.get(mname)
    if not mm: continue
    nt = mm.node_tree; p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs["Roughness"].default_value = 0.6
    p.inputs["Sheen Weight"].default_value = 0.4; p.inputs["Sheen Roughness"].default_value = 0.4
    if not p.inputs["Normal"].is_linked:
        w = nt.nodes.new("ShaderNodeTexWave"); w.wave_type = 'BANDS'; w.inputs["Scale"].default_value = 260; w.inputs["Distortion"].default_value = 6
        b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.25; b.inputs["Distance"].default_value = 0.0006
        nt.links.new(w.outputs["Fac"], b.inputs["Height"]); nt.links.new(b.outputs["Normal"], p.inputs["Normal"])

# ---- the scanned head is a triangle soup (every face separate) -> blocky shading. Transfer smooth normals from a
#      remeshed, rig-deformed proxy of the head/neck (geometry untouched).
bo_ = bpy.data.objects["E_body"]
# orient every soup triangle outward from the body centreline (spine/neck/head bones)
segs = [(np.array(rig.data.bones[n].head_local), np.array(rig.data.bones[n].tail_local)) for n in ("spine", "neck", "head", "tail", "tail2")]
bmf = bmesh.new(); bmf.from_mesh(bo_.data); nflip = 0
for fc in bmf.faces:
    c = np.array(fc.calc_center_median()[:])
    best = None
    for a_, b_ in segs:
        ab = b_ - a_; t = np.clip(((c - a_) @ ab) / (ab @ ab), 0, 1); q = a_ + t * ab; d = np.linalg.norm(c - q)
        if best is None or d < best[0]: best = (d, q)
    if np.dot(np.array(fc.normal[:]), c - best[1]) < 0: fc.normal_flip(); nflip += 1
bmf.to_mesh(bo_.data); bmf.free(); print("FLIPPED", nflip, "of", len(bo_.data.polygons))
hs = bo_.vertex_groups.new(name="headsmooth")
for v in bo_.data.vertices:
    w = min(1.0, max(0.0, (-v.co.y - 0.15) / 0.06))
    if w > 0: hs.add([v.index], w, 'REPLACE')
# smooth shading normals: every vertex gets the area-weighted average normal of the faces within 6 mm
import mathutils
me_ = bo_.data; me_.update()
fc_c = [p.center.copy() for p in me_.polygons]; fc_n = [p.normal.copy() * p.area for p in me_.polygons]
kd = mathutils.kdtree.KDTree(len(fc_c))
for i, c in enumerate(fc_c): kd.insert(c, i)
kd.balance()
vn = []
for v in me_.vertices:
    acc = mathutils.Vector()
    for (co, i, d) in kd.find_range(v.co, 0.006): acc += fc_n[i] * (1.0 - d / 0.006)
    vn.append(acc.normalized() if acc.length > 1e-12 else v.normal.copy())
for p in me_.polygons: p.use_smooth = True
me_.normals_split_custom_set_from_vertices([tuple(n) for n in vn])
print("SMOOTHNORMALS", len(vn))
# ---- procedural white head feathers (the scan texture is too low-res for macros)
bo_ = bpy.data.objects["E_body"]
att = bo_.data.attributes.new("restpos", 'FLOAT_VECTOR', 'POINT')
att.data.foreach_set("vector", [c for v in bo_.data.vertices for c in v.co])
mm = bo_.data.materials[0]; nt = mm.node_tree; p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
A = nt.nodes.new("ShaderNodeAttribute"); A.attribute_name = "restpos"
sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(A.outputs["Vector"], sep.inputs[0])
mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.13; mr.inputs["From Max"].default_value = -0.20
mr.interpolation_type = 'SMOOTHSTEP'; nt.links.new(sep.outputs[1], mr.inputs["Value"])
mp_ = nt.nodes.new("ShaderNodeMapping"); mp_.inputs["Scale"].default_value = (140, 70, 140); nt.links.new(A.outputs["Vector"], mp_.inputs["Vector"])
vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = 'F1'; vo.inputs["Randomness"].default_value = 0.9
nt.links.new(mp_.outputs["Vector"], vo.inputs["Vector"])
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 25; nt.links.new(A.outputs["Vector"], nz.inputs["Vector"])
rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.elements[0].color = (0.97, 0.97, 0.95, 1); rp.color_ramp.elements[1].color = (0.72, 0.72, 0.70, 1)
rp.color_ramp.elements[0].position = 0.35; rp.color_ramp.elements[1].position = 1.0
nt.links.new(vo.outputs["Distance"], rp.inputs["Fac"])
mixn = nt.nodes.new("ShaderNodeMix"); mixn.data_type = 'RGBA'; mixn.blend_type = 'MULTIPLY'; mixn.inputs["Factor"].default_value = 0.12
nt.links.new(rp.outputs["Color"], mixn.inputs["A"]); nt.links.new(nz.outputs["Color"], mixn.inputs["B"])
tex_link = p.inputs["Base Color"].links[0].from_socket if p.inputs["Base Color"].links else None
mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
nt.links.new(mr.outputs["Result"], mx.inputs["Factor"])
if tex_link: nt.links.new(tex_link, mx.inputs["A"])
nt.links.new(mixn.outputs["Result"], mx.inputs["B"]); nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = 0.35; bmp.inputs["Distance"].default_value = 0.0015
nt.links.new(vo.outputs["Distance"], bmp.inputs["Height"])
old_n = p.inputs["Normal"].links[0].from_socket if p.inputs["Normal"].links else None
pass  # drop the blocky scan normal map
nt.links.new(bmp.outputs["Normal"], p.inputs["Normal"])
p.inputs["Sheen Weight"].default_value = 0.5

for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith(("E_", "Beak_", "Eye.")):
        for poly in o.data.polygons: poly.use_smooth = True
print("RIG_DONE", [o.name for o in bpy.data.objects])
bpy.ops.wm.save_as_mainfile(filepath=out)
