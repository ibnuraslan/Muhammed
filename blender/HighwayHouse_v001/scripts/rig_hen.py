"""Rig the Tripo hen: root, body, neck, head, tail, 2-bone legs (+ IK feet), wing bones.
blender -b --factory-startup --python rig_hen.py -- hen.glb out.blend"""
import bpy, sys, math, statistics
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
SRC, OUT = a[0], a[1]
HEIGHT = 0.42
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
body = [o for o in bpy.data.objects if o.type == "MESH"][0]
for o in list(bpy.data.objects):
    if o is not body:
        bpy.data.objects.remove(o)
body.name = "Hen_Body"; body.parent = None
dec = body.modifiers.new("dec", "DECIMATE"); dec.ratio = min(1.0, 30000 / len(body.data.polygons))
bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.modifier_apply(modifier="dec")
for p in body.data.polygons:
    p.use_smooth = True
body.rotation_mode = "XYZ"; body.rotation_euler = (0, 0, math.pi)   # head +Y -> -Y
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
vs = [v.co.copy() for v in body.data.vertices]
zmin = min(v.z for v in vs); zmax = max(v.z for v in vs); s = HEIGHT / (zmax - zmin)
cxx = statistics.median(v.x for v in vs); cyy = statistics.median(v.y for v in vs)
for v in body.data.vertices:
    v.co = Vector(((v.co.x - cxx) * s, (v.co.y - cyy) * s, (v.co.z - zmin) * s))
body.data.update()
vs = [v.co.copy() for v in body.data.vertices]
H = HEIGHT
top = max(vs, key=lambda v: v.z)                       # comb top
beak = min((v for v in vs if v.z > 0.7 * H), key=lambda v: v.y)
legs = [v for v in vs if v.z < 0.12 * H]
lx = [v for v in legs if v.x > 0]; rx = [v for v in legs if v.x < 0]
def c(p):
    return Vector((sum(v.x for v in p) / len(p), sum(v.y for v in p) / len(p), sum(v.z for v in p) / len(p)))
footL, footR = c(lx), c(rx)
bodyc = c([v for v in vs if 0.3 * H < v.z < 0.6 * H])
tail = max((v for v in vs if v.z > 0.4 * H), key=lambda v: v.y)
print("HEN top", top, "beak", beak, "feet", footL, footR, "body", bodyc, "tail", tail)
arm = bpy.data.armatures.new("Hen_Arm"); rig = bpy.data.objects.new("Hen_Rig", arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
for o in bpy.context.selected_objects:
    o.select_set(False)
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
eb = arm.edit_bones
def bone(n, h, t, parent=None, conn=False, deform=True):
    b = eb.new(n); b.head = h; b.tail = t
    if parent:
        b.parent = eb[parent]; b.use_connect = conn
    b.use_deform = deform
    return b
root = bone("root", Vector((0, 0, 0)), Vector((0, 0.1, 0)), deform=False)
hip = Vector((0, bodyc.y + 0.03, bodyc.z))
bone("body", hip, Vector((0, bodyc.y - 0.08, bodyc.z + 0.03)), "root")
neck0 = Vector((0, beak.y + 0.10, 0.62 * H))
headb = Vector((0, beak.y + 0.055, 0.80 * H))
bone("neck", neck0, headb, "body")
bone("head", headb, Vector((0, beak.y, beak.z)), "neck", True)
bone("tail", Vector((0, bodyc.y + 0.06, bodyc.z + 0.02)), Vector((0, tail.y, tail.z)), "body")
for sd, f in (("L", footL), ("R", footR)):
    sx = 1 if sd == "L" else -1
    knee = Vector((f.x, f.y + 0.02, 0.33 * H))
    bone("thigh." + sd, Vector((f.x * 0.8, hip.y, 0.5 * H)), knee, "body")
    bone("shin." + sd, knee, Vector((f.x, f.y, 0.06 * H)), "thigh." + sd, True)
    bone("foot." + sd, Vector((f.x, f.y, 0.06 * H)), Vector((f.x, f.y - 0.06, 0.01)), "shin." + sd, True)
    bone("wing." + sd, Vector((sx * 0.06, bodyc.y - 0.04, 0.62 * H)), Vector((sx * 0.09, bodyc.y + 0.10, 0.55 * H)), "body")
    ik = bone("IK_foot." + sd, Vector((f.x, f.y, 0.06 * H)), Vector((f.x, f.y - 0.06, 0.01)), deform=False)
bpy.ops.object.mode_set(mode="OBJECT")
proxy = body.copy(); proxy.data = body.data.copy(); bpy.context.scene.collection.objects.link(proxy)
rm = proxy.modifiers.new("vox", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = 0.006
bpy.context.view_layer.objects.active = proxy
for o in bpy.context.selected_objects:
    o.select_set(False)
proxy.select_set(True)
bpy.ops.object.modifier_apply(modifier="vox")
proxy.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type="ARMATURE_AUTO")
for vg in proxy.vertex_groups:
    body.vertex_groups.new(name=vg.name)
dt = body.modifiers.new("dt", "DATA_TRANSFER"); dt.object = proxy
dt.use_vert_data = True; dt.data_types_verts = {"VGROUP_WEIGHTS"}; dt.vert_mapping = "POLYINTERP_NEAREST"
dt.layers_vgroup_select_src = "ALL"; dt.layers_vgroup_select_dst = "NAME"
for o in bpy.context.selected_objects:
    o.select_set(False)
bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.modifier_apply(modifier="dt")
bpy.data.objects.remove(proxy)
body.parent = rig
md = body.modifiers.new("Armature", "ARMATURE"); md.object = rig
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="POSE")
for sd in ("L", "R"):
    c_ = rig.pose.bones["shin." + sd].constraints.new("IK"); c_.target = rig; c_.subtarget = "IK_foot." + sd; c_.chain_count = 2
    c_.use_tail = True
    cr = rig.pose.bones["foot." + sd].constraints.new("COPY_ROTATION"); cr.target = rig; cr.subtarget = "IK_foot." + sd
for pb in rig.pose.bones:
    pb.rotation_mode = "QUATERNION"
bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("HEN_SAVED", OUT)
