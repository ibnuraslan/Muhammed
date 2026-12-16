"""Auto-rig a Tripo A-pose biped (Tripo auto-rig failed for C32).
blender -b --factory-startup --python rig_char.py -- in.glb out.blend NAME HEIGHT_M [target_faces]
- decimates the HD mesh, turns it to face -Y, scales to HEIGHT_M
- detects joints from mesh slices (legs, spine, arms via the wrist's thinnest section)
- builds a mixamo-named armature, weights it through a voxel-remeshed proxy (bone heat) + data transfer
- adds face shape keys (smile, frown, brows_up, brows_down, jaw_open, squint) as soft displacements"""
import bpy, bmesh, sys, math, statistics
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree

a = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT, NAME, HM = a[0], a[1], a[2], float(a[3])
TARGET = int(a[4]) if len(a) > 4 else 90000

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
body = [o for o in bpy.data.objects if o.type == "MESH"][0]
for o in list(bpy.data.objects):
    if o is not body:
        bpy.data.objects.remove(o)
body.name = NAME + "_Body"; body.data.name = NAME + "_BodyMesh"
body.parent = None
nf = len(body.data.polygons)
dec = body.modifiers.new("dec", "DECIMATE"); dec.ratio = min(1.0, TARGET / nf)
bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.modifier_apply(modifier="dec")
print("DECIMATED", nf, "->", len(body.data.polygons))
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.customdata_custom_splitnormals_clear() if body.data.has_custom_normals else None
bpy.ops.object.mode_set(mode="OBJECT")
for p_ in body.data.polygons:
    p_.use_smooth = True
# skin/cloth must not look wet: floor the roughness
mat = body.data.materials[0]; nt = mat.node_tree
bsdf = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]
ri = bsdf.inputs["Roughness"]
if ri.links:
    src_ = ri.links[0].from_socket
    mx_ = nt.nodes.new("ShaderNodeMath"); mx_.operation = "MAXIMUM"; mx_.inputs[1].default_value = 0.55
    nt.links.new(src_, mx_.inputs[0]); nt.links.new(mx_.outputs[0], ri)
else:
    ri.default_value = max(ri.default_value, 0.55)
bsdf.inputs["Specular IOR Level"].default_value = 0.35
print("MAT inputs linked:", [i.name for i in bsdf.inputs if i.links])
# orient: Tripo front is +X -> Blender front -Y; scale to height; feet at z=0
body.rotation_mode = "XYZ"
body.rotation_euler = (0, 0, -math.pi / 2)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
vs = [v.co.copy() for v in body.data.vertices]
zmin = min(v.z for v in vs); zmax = max(v.z for v in vs)
s = HM / (zmax - zmin)
for v in body.data.vertices:
    v.co = Vector((v.co.x * s, v.co.y * s, (v.co.z - zmin) * s))
body.data.update()
vs = [v.co.copy() for v in body.data.vertices]
H = HM
cx = statistics.median(v.x for v in vs if v.z > 0.6 * H and abs(v.x) < 0.1 * H)
for v in body.data.vertices:
    v.co.x -= cx
body.data.update()
vs = [v.co.copy() for v in body.data.vertices]

def slab(z, tol=0.006, cond=lambda v: True):
    return [v for v in vs if abs(v.z - z) < tol * H and cond(v)]

def centroid(pts):
    n = len(pts)
    return Vector((sum(p.x for p in pts) / n, sum(p.y for p in pts) / n, sum(p.z for p in pts) / n))

J = {}
# ---- legs
for side, sg in (("Left", 1), ("Right", -1)):
    def leg(z, sg=sg):
        p = slab(z, 0.008, lambda v: sg * v.x > 0.005 * H and sg * v.x < 0.16 * H)
        c = centroid(p); return Vector((c.x, c.y, z))
    J[side + "UpLeg"] = leg(0.50 * H)
    J[side + "Leg"] = leg(0.285 * H)
    J[side + "Foot"] = leg(0.06 * H)
    foot = [v for v in vs if v.z < 0.05 * H and sg * v.x > 0]
    toe = min(foot, key=lambda v: v.y)
    J[side + "ToeBase"] = Vector((J[side + "Foot"].x, toe.y + 0.06 * H, 0.018 * H))
    J[side + "ToeEnd"] = Vector((J[side + "Foot"].x, toe.y, 0.015 * H))
# hip joints a bit inward/higher than the slab centroid
for side in ("Left", "Right"):
    J[side + "UpLeg"].z = 0.515 * H
# ---- spine (torso centroid y at each height, x = 0)
def torso_y(z):
    p = slab(z, 0.008, lambda v: abs(v.x) < 0.09 * H)
    return statistics.median(v.y for v in p)
for nm, fz in (("Hips", 0.535), ("Spine", 0.60), ("Spine1", 0.67), ("Spine2", 0.74), ("Neck", 0.835), ("Head", 0.875)):
    J[nm] = Vector((0, torso_y(fz * H) + (0.0 if nm not in ("Neck", "Head") else 0.0), fz * H))
J["HeadTop"] = Vector((0, J["Head"].y, H))
# ---- arms
for side, sg in (("Left", 1), ("Right", -1)):
    tip = max(vs, key=lambda v: sg * v.x)
    w80 = max(sg * v.x for v in slab(0.80 * H, 0.008, lambda v: sg * v.x > 0 and abs(v.y - J["Spine2"].y) < 0.12 * H))
    sh = Vector((sg * (w80 - 0.045 * H), J["Spine2"].y + 0.005 * H, 0.805 * H))
    axis = (tip - sh).normalized()
    # wrist = thinnest section 0.07..0.16 H back from the tip
    best = None
    for k in range(17, 26):
        d = k * 0.005 * H
        c = tip - axis * d
        ring = [v for v in vs if abs((v - c).dot(axis)) < 0.006 * H and ((v - c) - axis * (v - c).dot(axis)).length < 0.05 * H]
        if len(ring) < 8:
            continue
        cc = centroid(ring)
        r = sum(((v - cc) - axis * (v - cc).dot(axis)).length for v in ring) / len(ring)
        if best is None or r < best[0]:
            best = (r, cc, d)
    wr = best[1]
    el = sh.lerp(wr, 0.54) + Vector((0, 0.012 * H, 0))
    J[side + "Shoulder"] = Vector((sg * 0.02 * H, J["Spine2"].y + 0.01 * H, 0.81 * H))
    J[side + "Arm"] = sh
    J[side + "ForeArm"] = el
    J[side + "Hand"] = wr
    J[side + "HandEnd"] = wr + (tip - wr) * 0.95
    print("ARM", side, "shoulder", sh, "wrist", wr, "tip", tip, "wrist_r", best[0])

# ---- armature
arm = bpy.data.armatures.new(NAME + "_Armature")
rig = bpy.data.objects.new(NAME + "_Rig", arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
for o in bpy.context.selected_objects:
    o.select_set(False)
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
eb = arm.edit_bones
def bone(n, h, t, parent=None, conn=False, roll=0.0):
    b = eb.new("mixamorig:" + n); b.head = h; b.tail = t; b.roll = roll
    if parent:
        b.parent = eb["mixamorig:" + parent]; b.use_connect = conn
    return b
root = eb.new("root"); root.head = (0, 0, 0); root.tail = (0, 0.25 * H, 0)
bone("Hips", J["Hips"], J["Spine"]); eb["mixamorig:Hips"].parent = root
bone("Spine", J["Spine"], J["Spine1"], "Hips", True)
bone("Spine1", J["Spine1"], J["Spine2"], "Spine", True)
bone("Spine2", J["Spine2"], J["Neck"], "Spine1", True)
bone("Neck", J["Neck"], J["Head"], "Spine2", True)
bone("Head", J["Head"], J["HeadTop"], "Neck", True)
for side in ("Left", "Right"):
    bone(side + "UpLeg", J[side + "UpLeg"], J[side + "Leg"], "Hips")
    bone(side + "Leg", J[side + "Leg"], J[side + "Foot"], side + "UpLeg", True)
    bone(side + "Foot", J[side + "Foot"], J[side + "ToeBase"], side + "Leg", True)
    bone(side + "ToeBase", J[side + "ToeBase"], J[side + "ToeEnd"], side + "Foot", True)
    bone(side + "Shoulder", J[side + "Shoulder"], J[side + "Arm"], "Spine2")
    bone(side + "Arm", J[side + "Arm"], J[side + "ForeArm"], side + "Shoulder", True)
    bone(side + "ForeArm", J[side + "ForeArm"], J[side + "Hand"], side + "Arm", True)
    bone(side + "Hand", J[side + "Hand"], J[side + "HandEnd"], side + "ForeArm", True)
# consistent rolls: legs/spine Z axis forward(-Y) handled by calc roll
bpy.ops.armature.select_all(action="SELECT")
bpy.ops.armature.calculate_roll(type="GLOBAL_NEG_Y")
for side in ("Left", "Right"):
    for n in ("Shoulder", "Arm", "ForeArm", "Hand"):
        b = eb["mixamorig:" + side + n]
        b.align_roll(Vector((0, 0, 1)))
bpy.ops.object.mode_set(mode="OBJECT")

# ---- weights via voxel proxy
proxy = body.copy(); proxy.data = body.data.copy(); bpy.context.scene.collection.objects.link(proxy)
for k in list(proxy.data.shape_keys.key_blocks) if proxy.data.shape_keys else []:
    pass
rm = proxy.modifiers.new("vox", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = 0.0085 * H
bpy.context.view_layer.objects.active = proxy
for o in bpy.context.selected_objects:
    o.select_set(False)
proxy.select_set(True)
bpy.ops.object.modifier_apply(modifier="vox")
print("PROXY faces", len(proxy.data.polygons))
proxy.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
print("PROXY groups", len(proxy.vertex_groups))
# root bone must not deform
for vg in list(proxy.vertex_groups):
    if vg.name == "root":
        proxy.vertex_groups.remove(vg)
arm.bones["root"].use_deform = False
# transfer to the real mesh
for o in bpy.context.selected_objects:
    o.select_set(False)
for vg in proxy.vertex_groups:
    body.vertex_groups.new(name=vg.name)
dt = body.modifiers.new("dt", "DATA_TRANSFER"); dt.object = proxy
dt.use_vert_data = True; dt.data_types_verts = {"VGROUP_WEIGHTS"}
dt.vert_mapping = "POLYINTERP_NEAREST"
dt.layers_vgroup_select_src = "ALL"; dt.layers_vgroup_select_dst = "NAME"
bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.modifier_apply(modifier="dt")
bpy.data.objects.remove(proxy)
body.parent = rig
md = body.modifiers.new("Armature", "ARMATURE"); md.object = rig
# smooth weights a little at joints
bpy.ops.object.mode_set(mode="WEIGHT_PAINT")
bpy.ops.object.vertex_group_smooth(group_select_mode="ALL", factor=0.5, repeat=2)
bpy.ops.object.vertex_group_normalize_all(lock_active=False)
bpy.ops.object.mode_set(mode="OBJECT")

# ---- weight cleanup: a vertex may only follow bones that are near it (kills stretched strands)
from mathutils.geometry import intersect_point_line
segs = {}
for bn in arm.bones:
    if bn.use_deform:
        segs[bn.name] = (bn.head_local.copy(), bn.tail_local.copy())
def segd(p, ab):
    q, t = intersect_point_line(p, ab[0], ab[1]); t = max(0.0, min(1.0, t))
    return (p - ab[0].lerp(ab[1], t)).length
gi = {g.index: g.name for g in body.vertex_groups}
removed = 0
for v in body.data.vertices:
    ds = {gi[g.group]: segd(v.co, segs[gi[g.group]]) for g in v.groups if gi.get(g.group) in segs}
    if not ds:
        continue
    near = min(ds.values())
    for g in list(v.groups):
        n = gi.get(g.group)
        if n in ds and ds[n] > near + 0.06 * H / 1.7:
            body.vertex_groups[n].remove([v.index]); removed += 1
print("WEIGHT_CLEANUP removed", removed)
bpy.context.view_layer.objects.active = body
bpy.ops.object.mode_set(mode="WEIGHT_PAINT")
bpy.ops.object.vertex_group_normalize_all(lock_active=False)
bpy.ops.object.mode_set(mode="OBJECT")

# ---- face shape keys (soft displacements around detected landmarks)
head = [v for v in vs if v.z > J["Neck"].z + 0.03 * H]
front = [v for v in head if v.z < J["Head"].z + 0.09 * H]
nose = min((v for v in front if abs(v.x) < 0.02 * H and J["Head"].z + 0.035 * H < v.z < J["Head"].z + 0.075 * H), key=lambda v: v.y)
print("NOSE", nose)
mouth = Vector((0, nose.y + 0.022 * H, nose.z - 0.034 * H))
brow = Vector((0, nose.y + 0.03 * H, nose.z + 0.045 * H))
body.shape_key_add(name="Basis")
kd = KDTree(len(body.data.vertices))
for i, v in enumerate(body.data.vertices):
    kd.insert(v.co, i)
kd.balance()
def fall(d, r):
    return max(0.0, 1 - (d / r) ** 2) ** 2
def sk(name, fn):
    k = body.shape_key_add(name=name, from_mix=False)
    for i, v in enumerate(body.data.vertices):
        if v.co.z < J["Neck"].z or v.co.y > nose.y + 0.09 * H:
            continue
        dlt = fn(v.co)
        if dlt is not None:
            k.data[i].co = v.co + dlt
    return k
u = 0.01 * H
def smile(p):
    out = Vector((0, 0, 0))
    for sg in (1, -1):
        c = mouth + Vector((sg * 0.026 * H, 0.004 * H, 0))
        w = fall((p - c).length, 0.028 * H)
        out += Vector((sg * 0.25 * u, 0.15 * u, 0.55 * u)) * w
    # cheeks lift
    for sg in (1, -1):
        c = mouth + Vector((sg * 0.035 * H, 0.0, 0.03 * H))
        out += Vector((0, -0.1 * u, 0.3 * u)) * fall((p - c).length, 0.03 * H)
    return out
def frown(p):
    out = Vector((0, 0, 0))
    for sg in (1, -1):
        c = mouth + Vector((sg * 0.026 * H, 0.004 * H, 0))
        out += Vector((sg * 0.05 * u, 0.05 * u, -0.5 * u)) * fall((p - c).length, 0.026 * H)
    return out
def brows(sign):
    def fn(p):
        out = Vector((0, 0, 0))
        for sg in (1, -1):
            c = brow + Vector((sg * 0.03 * H, 0.002 * H, 0))
            out += Vector((0, 0, sign * 0.5 * u)) * fall((p - c).length, 0.03 * H)
        if sign < 0:  # inner brows pull together and down (stubborn/angry)
            c = brow + Vector((0, 0.002 * H, -0.004 * H))
            out += Vector((0, 0, -0.25 * u)) * fall((p - c).length, 0.022 * H)
        return out
    return fn
def jaw(p):
    c = mouth + Vector((0, 0.01 * H, -0.035 * H))
    if p.z < mouth.z + 0.002 * H:
        return Vector((0, 0.15 * u, -0.6 * u)) * fall((p - c).length, 0.05 * H)
    return None
def squint(p):
    out = Vector((0, 0, 0))
    for sg in (1, -1):
        c = brow + Vector((sg * 0.03 * H, 0.004 * H, -0.022 * H))
        out += Vector((0, 0, -0.18 * u)) * fall((p - c).length, 0.018 * H)
    return out
sk("smile", smile); sk("frown", frown); sk("brows_up", brows(1)); sk("brows_down", brows(-1)); sk("jaw_open", jaw); sk("squint", squint)
# store landmarks for the build (face camera targets etc.)
rig["nose"] = list(nose); rig["H"] = H
for nm, p in J.items():
    rig["J_" + nm] = list(p)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("RIG_SAVED", OUT, "faces", len(body.data.polygons))
