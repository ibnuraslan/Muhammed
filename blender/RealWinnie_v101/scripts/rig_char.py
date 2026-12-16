# rig_char.py -- hand-built armature + automatic weights for a prepped Tripo cast mesh (faces +X on input).
# blender -b --factory-startup in_dec.blend --python rig_char.py -- out.blend testimg_prefix
import bpy, sys, math, mathutils
from mathutils import Vector
a = sys.argv[sys.argv.index("--")+1:]
out, img = a[0], a[1]
me = bpy.data.objects["Body"]
# face -Y (Blender convention)
me.data.transform(mathutils.Matrix.Rotation(math.radians(-90), 4, 'Z')); me.data.update()
for o in list(bpy.data.objects):
    if o.name != "Body": bpy.data.objects.remove(o)
V = [v.co.copy() for v in me.data.vertices]
H = max(v.z for v in V)
import json
LM = json.loads(a[2])   # landmarks: name -> [x, z] (front view, his left = +x)
def ycen(x, z, r=0.045):
    pts = [v.y for v in V if abs(v.x - x) < r and abs(v.z - z) < r]
    return sum(pts)/len(pts) if pts else 0.0
L = {}
for k, (x, z) in LM.items():
    for s, side in (("L", 1), ("R", -1)):
        if k in ("neck", "head", "hips", "top"):
            L[k] = Vector((0, ycen(0, z, 0.08), z)); continue
        L[k+s] = Vector((side*x, ycen(side*x, z), z))
for s, side in (("L", 1), ("R", -1)):
    toe = [v for v in V if 0.0 < side*v.x < 0.25 and v.z < 0.05]
    ty = min(v.y for v in toe)
    L["toe"+s] = Vector((L["an"+s].x, ty + 0.06, 0.03)); L["toeend"+s] = Vector((L["an"+s].x, ty, 0.025))
    L["an"+s].y = L["toe"+s].y + 0.13
mid = L["hips"]
arm = bpy.data.armatures.new("Rig"); ao = bpy.data.objects.new("Rig", arm)
bpy.context.scene.collection.objects.link(ao)
bpy.context.view_layer.objects.active = ao
bpy.ops.object.mode_set(mode='EDIT')
E = arm.edit_bones
def bone(n, h, t, par=None, conn=False, roll=0):
    b = E.new(n); b.head = h; b.tail = t; b.roll = roll
    if par: b.parent = E[par]; b.use_connect = conn
    return b
y0 = mid.y; zh = mid.z; zn = L["neck"].z
f = lambda t: zh + (zn - zh)*t
bone("root", Vector((0, 0, 0)), Vector((0, 0.3, 0)))
bone("hips", Vector((0, y0, zh)), Vector((0, y0, f(0.2))), "root")
bone("spine", Vector((0, y0, f(0.2))), Vector((0, y0, f(0.45))), "hips", True)
bone("spine1", Vector((0, y0, f(0.45))), Vector((0, y0, f(0.7))), "spine", True)
bone("chest", Vector((0, y0, f(0.7))), Vector((0, L["neck"].y, zn)), "spine1", True)
nk = L["head"]
bone("neck", Vector((0, L["neck"].y, zn)), nk, "chest", True)
bone("head", nk, Vector((0, nk.y, H)), "neck", True)
for s, side in (("L", 1), ("R", -1)):
    bone("clav"+s, Vector((side*0.03, L["neck"].y, zn - 0.04)), L["sh"+s], "chest")
    bone("upperarm"+s, L["sh"+s], L["el"+s], "clav"+s, True)
    bone("forearm"+s, L["el"+s], L["wr"+s], "upperarm"+s, True)
    bone("hand"+s, L["wr"+s], L["tip"+s], "forearm"+s, True)
    bone("thigh"+s, L["hip"+s], L["kn"+s], "hips")
    bone("shin"+s, L["kn"+s], L["an"+s], "thigh"+s, True)
    bone("foot"+s, L["an"+s], L["toe"+s], "shin"+s, True)
    bone("toe"+s, L["toe"+s], L["toeend"+s], "foot"+s, True)
# rolls: arms so local X bends elbow consistently
bpy.ops.armature.select_all(action='SELECT')
bpy.ops.armature.calculate_roll(type='GLOBAL_NEG_Y')
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.select_all(action='DESELECT')
me.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active = ao
# weights on a watertight voxel proxy, then transfer to the body
px = me.copy(); px.data = me.data.copy(); bpy.context.scene.collection.objects.link(px); px.name = "Proxy"
for o in (me,): o.select_set(False)
bpy.context.view_layer.objects.active = px; px.select_set(True)
rm = px.modifiers.new("vr", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.012
bpy.ops.object.modifier_apply(modifier="vr")
print("PROXY", len(px.data.vertices))
px.select_set(True); ao.select_set(True); bpy.context.view_layer.objects.active = ao
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
print("PROXY_UNWEIGHTED", sum(1 for v in px.data.vertices if not v.groups))
for b in arm.bones: me.vertex_groups.new(name=b.name)
dt = me.modifiers.new("dt", 'DATA_TRANSFER'); dt.object = px; dt.use_vert_data = True
dt.data_types_verts = {'VGROUP_WEIGHTS'}; dt.vert_mapping = 'POLYINTERP_NEAREST'
dt.layers_vgroup_select_src = 'ALL'; dt.layers_vgroup_select_dst = 'NAME'
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = me; me.select_set(True)
bpy.ops.object.modifier_apply(modifier="dt")
bpy.data.objects.remove(px)
me.parent = ao; am = me.modifiers.new("Armature", 'ARMATURE'); am.object = ao
empty = [g.name for g in me.vertex_groups if not any(g.index == gg.group for v in me.data.vertices[:1] for gg in v.groups)]
# count verts without weights
nw = sum(1 for v in me.data.vertices if not v.groups)
print("UNWEIGHTED", nw, "of", len(me.data.vertices))
bpy.ops.wm.save_as_mainfile(filepath=out)
