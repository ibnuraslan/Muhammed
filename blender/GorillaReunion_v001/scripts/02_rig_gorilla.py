"""Rig the static 'Free Gorilla' sculpt (Filip, CC-BY) with a custom armature + automatic weights.
Mesh normalised to 1.45 m crouch height, facing -Y.  blender -b gorilla_norm.blend --python 02_rig_gorilla.py -- out.blend"""
import bpy, sys
from mathutils import Vector as V
out = sys.argv[sys.argv.index("--") + 1]
g = bpy.data.objects["GorillaMesh"]; eyes = bpy.data.objects["GorillaSphere"]
arm = bpy.data.armatures.new("GorillaRig"); rig = bpy.data.objects.new("Gorilla", arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
E = arm.edit_bones
def b(n, h, t, p=None, conn=False):
    e = E.new(n); e.head = V(h); e.tail = V(t)
    if p: e.parent = E[p]; e.use_connect = conn
    return e
b("root", (0, 0.1, 0), (0, 0.1, 0.25)).use_deform = False
b("hips", (0, 0.28, 0.52), (0, 0.16, 0.76), "root")
b("spine", (0, 0.16, 0.76), (0, 0.04, 0.97), "hips", True)
b("chest", (0, 0.04, 0.97), (0, -0.06, 1.12), "spine", True)
b("neck", (0, -0.06, 1.12), (0, -0.12, 1.24), "chest", True)
b("head", (0, -0.12, 1.24), (0, -0.2, 1.45), "neck", True)
b("jaw", (0, -0.12, 1.18), (0, -0.3, 1.1), "head")
for s, k in (("L", 1), ("R", -1)):
    b("clav." + s, (k * 0.08, -0.02, 1.05), (k * 0.3, -0.02, 1.02), "chest")
    b("uparm." + s, (k * 0.3, -0.02, 1.02), (k * 0.38, -0.2, 0.6), "clav." + s, True)
    b("forearm." + s, (k * 0.38, -0.2, 0.6), (k * 0.3, -0.37, 0.18), "uparm." + s, True)
    b("hand." + s, (k * 0.3, -0.37, 0.18), (k * 0.27, -0.44, 0.03), "forearm." + s, True)
    b("thigh." + s, (k * 0.16, 0.26, 0.5), (k * 0.3, -0.04, 0.46), "hips")
    b("shin." + s, (k * 0.3, -0.04, 0.46), (k * 0.25, 0.05, 0.09), "thigh." + s, True)
    b("foot." + s, (k * 0.25, 0.05, 0.09), (k * 0.22, -0.1, 0.02), "shin." + s, True)
# IK controls (non-deforming, unparented = armature space)
for s, k in (("L", 1), ("R", -1)):
    for src, nm in (("hand." + s, "IK_hand." + s), ("foot." + s, "IK_foot." + s)):
        e = E.new(nm); e.head = E[src].head.copy(); e.tail = E[src].tail.copy(); e.roll = E[src].roll; e.use_deform = False
    p = E.new("Pole_elbow." + s); p.head = V((k * 0.75, 0.25, 0.6)); p.tail = p.head + V((0, 0, 0.08)); p.use_deform = False
    p = E.new("Pole_knee." + s); p.head = V((k * 0.55, -0.6, 0.5)); p.tail = p.head + V((0, 0, 0.08)); p.use_deform = False
bpy.ops.object.mode_set(mode='OBJECT')
# heat weighting fails on the raw sculpt (non-manifold): weight a voxel-remeshed proxy, then transfer
px = g.copy(); px.data = g.data.copy(); bpy.context.scene.collection.objects.link(px)
for m in list(px.modifiers): px.modifiers.remove(m)
rm = px.modifiers.new("rm", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.012
bpy.ops.object.select_all(action='DESELECT'); px.select_set(True); bpy.context.view_layer.objects.active = px
bpy.ops.object.modifier_apply(modifier="rm")
print("PROXY verts", len(px.data.vertices))
bpy.ops.object.select_all(action='DESELECT'); px.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
for vg in px.vertex_groups: g.vertex_groups.new(name=vg.name)
dt = g.modifiers.new("dt", 'DATA_TRANSFER'); dt.object = px; dt.use_vert_data = True
dt.data_types_verts = {'VGROUP_WEIGHTS'}; dt.vert_mapping = 'POLYINTERP_NEAREST'
dt.layers_vgroup_select_src = 'ALL'; dt.layers_vgroup_select_dst = 'NAME'
bpy.ops.object.select_all(action='DESELECT'); g.select_set(True); bpy.context.view_layer.objects.active = g
bpy.ops.object.modifier_apply(modifier="dt")
bpy.data.objects.remove(px)
g.parent = rig; am = g.modifiers.new("Armature", 'ARMATURE'); am.object = rig
eyes.parent = rig; eyes.parent_type = 'BONE'; eyes.parent_bone = "head"
eyes.matrix_parent_inverse = (rig.matrix_world @ rig.pose.bones["head"].matrix @ __import__("mathutils").Matrix.Translation((0, rig.data.bones["head"].length, 0))).inverted()
empty = [vg.name for vg in g.vertex_groups if not any(vg.index in [x.group for x in v.groups] for v in g.data.vertices[:1])]
cnt = {vg.name: 0 for vg in g.vertex_groups}
for v in g.data.vertices:
    for x in v.groups:
        if x.weight > 0.01: cnt[g.vertex_groups[x.group].name] += 1
print("WEIGHTS", cnt)
for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
import math
for s_ in "LR":
    for end, tgt, pole, rb in (("forearm." + s_, "IK_hand." + s_, "Pole_elbow." + s_, "hand." + s_), ("shin." + s_, "IK_foot." + s_, "Pole_knee." + s_, "foot." + s_)):
        c = rig.pose.bones[end].constraints.new('IK'); c.target = rig; c.subtarget = tgt; c.pole_target = rig; c.pole_subtarget = pole
        c.chain_count = 2; c.iterations = 200
        best = (0, 9); ref = rig.data.bones[end].head_local.copy()
        for d in range(-180, 180, 2):
            c.pole_angle = math.radians(d); bpy.context.view_layer.update(); e_ = (rig.pose.bones[end].head - ref).length
            if e_ < best[1]: best = (d, e_)
        c.pole_angle = math.radians(best[0]); print("POLE", end, best)
        cr = rig.pose.bones[rb].constraints.new('COPY_ROTATION'); cr.target = rig; cr.subtarget = tgt
bpy.ops.wm.save_as_mainfile(filepath=out)
