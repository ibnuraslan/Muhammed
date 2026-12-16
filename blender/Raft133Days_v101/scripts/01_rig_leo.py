# Rig the Tripo Leo Hartley mesh (decimated ~210k, facing -Y, 1.88 m) with an MPFB-named armature.
# blender -b leo_dec.blend --python 01_rig_leo.py -- out.blend
import bpy, sys, math
from mathutils import Vector, Matrix
A_ = sys.argv[sys.argv.index("--") + 1:]
out = A_[0]
ZS = float(A_[1]) if len(A_) > 1 else 1.0   # height factor vs Leo (1.88 m): z landmarks scale
RIGN = A_[2] if len(A_) > 2 else "LeoRig"; BODYN = A_[3] if len(A_) > 3 else "Leo.body"
body = bpy.data.objects['Leo']; body.name = BODYN
arm = bpy.data.armatures.new(RIGN); rig = bpy.data.objects.new(RIGN, arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
E = arm.edit_bones
def B(n, h, t, parent=None, conn=False, zaxis=None):
    h = Vector(h); t = Vector(t); h.z *= ZS; t.z *= ZS
    b = E.new(n); b.head = h; b.tail = t
    if parent: b.parent = E[parent]; b.use_connect = conn
    if zaxis: b.align_roll(Vector(zaxis))
    return b
B("root", (0, 0.02, 0.0), (0, 0.02, 0.3))
B("pelvis", (0, 0.02, 0.95), (0, 0.02, 1.02), "root")
sp = [0.95, 1.08, 1.20, 1.32, 1.44, 1.54]
for i, n in enumerate(["spine05", "spine04", "spine03", "spine02", "spine01"]):
    B(n, (0, 0.02, sp[i]), (0, 0.02, sp[i+1]), "pelvis" if i == 0 else ["spine05","spine04","spine03","spine02"][i-1], i > 0, (0, -1, 0))
B("neck01", (0, 0.03, 1.54), (0, 0.02, 1.64), "spine01", True, (0, -1, 0))
B("head", (0, 0.02, 1.64), (0, 0.02, 1.88), "neck01", True, (0, -1, 0))
for s, k in (("L", 1), ("R", -1)):
    X = lambda x: k * x
    pn = (-k, 0, 0)  # palm normal (toward body)
    B("clavicle." + s, (X(0.03), 0.01, 1.47), (X(0.17), 0.03, 1.44), "spine01", False, (0, -1, 0))
    sh, el, wr = Vector((X(0.175), 0.035, 1.43)), Vector((X(0.238), 0.045, 1.165)), Vector((X(0.275), -0.02, 0.955))
    B("upperarm01." + s, sh, sh.lerp(el, .5), "clavicle." + s, False, (0, -1, 0))
    B("upperarm02." + s, sh.lerp(el, .5), el, "upperarm01." + s, True, (0, -1, 0))
    B("lowerarm01." + s, el, el.lerp(wr, .5), "upperarm02." + s, True, (0, -1, 0))
    B("lowerarm02." + s, el.lerp(wr, .5), wr, "lowerarm01." + s, True, (0, -1, 0))
    kn = Vector((X(0.282), -0.04, 0.865)); tip = Vector((X(0.258), -0.05, 0.77))
    B("wrist." + s, wr, kn, "lowerarm02." + s, True, pn)
    B("finger2-1." + s, kn, kn.lerp(tip, .5), "wrist." + s, True, pn)
    B("finger2-2." + s, kn.lerp(tip, .5), tip, "finger2-1." + s, True, pn)
    B("finger1-1." + s, (X(0.255), -0.05, 0.925), (X(0.235), -0.07, 0.875), "wrist." + s, False, pn)
    B("finger1-2." + s, (X(0.235), -0.07, 0.875), (X(0.225), -0.078, 0.835), "finger1-1." + s, True, pn)
    hp, kn_, an = Vector((X(0.09), 0.02, 0.95)), Vector((X(0.13), 0.0, 0.515)), Vector((X(0.15), 0.04, 0.10))
    B("upperleg01." + s, hp, hp.lerp(kn_, .5), "pelvis", False, (0, -1, 0))
    B("upperleg02." + s, hp.lerp(kn_, .5), kn_, "upperleg01." + s, True, (0, -1, 0))
    B("lowerleg01." + s, kn_, kn_.lerp(an, .5), "upperleg02." + s, True, (0, -1, 0))
    B("lowerleg02." + s, kn_.lerp(an, .5), an, "lowerleg01." + s, True, (0, -1, 0))
    B("foot." + s, an, (X(0.165), -0.075, 0.035), "lowerleg02." + s, True, (0, 0, 1))
    B("toe1-1." + s, (X(0.165), -0.075, 0.035), (X(0.17), -0.15, 0.03), "foot." + s, True, (0, 0, 1))
bpy.ops.object.mode_set(mode='OBJECT')
for b in arm.bones:
    if b.name == "root": b.use_deform = False
# Tripo meshes are non-manifold soup: bone heat fails. Weight a voxel-remeshed proxy, then transfer.
prox = body.copy(); prox.data = body.data.copy(); prox.name = "LeoProxy"
bpy.context.scene.collection.objects.link(prox)
rm = prox.modifiers.new("rm", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.007
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = prox; prox.select_set(True)
bpy.ops.object.modifier_apply(modifier="rm")
print("proxy verts", len(prox.data.vertices))
bpy.ops.object.select_all(action='DESELECT')
prox.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
print("PROXY UNWEIGHTED", sum(1 for v in prox.data.vertices if len(v.groups) == 0))
for g in prox.vertex_groups: body.vertex_groups.new(name=g.name)
dt = body.modifiers.new("dt", 'DATA_TRANSFER'); dt.object = prox; dt.use_vert_data = True
dt.data_types_verts = {'VGROUP_WEIGHTS'}; dt.vert_mapping = 'POLYINTERP_NEAREST'
dt.layers_vgroup_select_src = 'ALL'; dt.layers_vgroup_select_dst = 'NAME'
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.modifier_apply(modifier="dt")
bpy.data.objects.remove(prox)
body.parent = rig
am = body.modifiers.new("Armature", 'ARMATURE'); am.object = rig
nz = sum(1 for v in body.data.vertices if len(v.groups) == 0)
print("UNWEIGHTED", nz, "of", len(body.data.vertices), "groups", len(body.vertex_groups))
bpy.ops.wm.save_as_mainfile(filepath=out)
