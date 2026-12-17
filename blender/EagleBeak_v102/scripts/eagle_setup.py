# Stage A (exec'd by build_v102.py and by tests): remove the v101 eagle rig + its children, place the eagle in its
# clinic rest transform, build the v102 rig, beak, eyes. Defines: E, RIG, BF, BEAK, EYES, RUFFLE, RUFFLE_EMPTY.
import bpy, math, os
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else SCRIPTS
exec(open(os.path.join(SCRIPTS, "rig_v102.py")).read())
sc = bpy.context.scene
E = bpy.data.objects["Eagle_body"]
old = bpy.data.objects.get("Eagle_rig")
CLINIC_EAGLE = Vector((7.0, 0.10, 0.905)); ES = 0.82
for o in list(bpy.data.objects):
    if o.parent == old and o != E:
        if o.name == "Trout":
            mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
            if o.animation_data: o.animation_data_clear()
            continue
        bpy.data.objects.remove(o)
for n in ("Beak_tip",):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
E.parent = None
if E.animation_data: E.animation_data_clear()
E.matrix_world = Matrix.Translation(CLINIC_EAGLE) @ Matrix.Rotation(math.radians(-20), 4, 'Z') @ Matrix.Scale(ES, 4)
if old: bpy.data.objects.remove(old)
for g in list(E.vertex_groups): E.vertex_groups.remove(g)
bpy.context.view_layer.update()
BF = BeakFrame(E.data)
RIG = build_rig(E, BF)
# helper bones (children of head): prosthetic slide, pin, mould -> accessories skinned to them deform exactly like the head
bpy.context.view_layer.objects.active = RIG; bpy.ops.object.mode_set(mode='EDIT')
_eb = RIG.data.edit_bones
for _n, _x0 in (("pros", X_BREAK), ("pin", X_BREAK - 0.004), ("mold", X_BREAK)):
    _b = _eb.new(_n); _b.head = BF.w(_x0, 0, 0); _b.tail = BF.w(_x0 + 0.02, 0, 0); _b.parent = _eb["head"]; _b.use_deform = True
    _b.align_roll(UPV)
bpy.ops.object.mode_set(mode='OBJECT')
for pb in RIG.pose.bones: pb.rotation_mode = 'QUATERNION'

RUFFLE, RUFFLE_EMPTY = weight_eagle(E, RIG, BF)
BEAK = build_beak(BF)
for k, bn in (("full", "head"), ("stump", "head"), ("tip", "pros")):
    o = BEAK[k]; o.matrix_world = E.matrix_world.copy(); skin_to(o, RIG, bn)
o = BEAK["lower"]; o.matrix_world = E.matrix_world.copy(); skin_to(o, RIG, "jaw")
EYES = build_eyes(BF)
def bone_parent(obj, rig, bone):
    bpy.context.view_layer.update()
    mw = obj.matrix_world.copy()
    obj.parent = rig; obj.parent_type = 'BONE'; obj.parent_bone = bone
    bpy.context.view_layer.update()
    pb = rig.pose.bones[bone]
    P = rig.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.bone.length, 0))
    obj.matrix_parent_inverse = P.inverted()
    obj.matrix_world = mw
for sd, d in EYES.items():
    # eye objects were placed in eagle-local coords: move to world
    d["eye"].matrix_world = E.matrix_world @ d["eye"].matrix_world
    bone_parent(d["eye"], RIG, "head")
    d["lid"].rotation_euler = (LID_OPEN, 0, 0)
bpy.context.view_layer.update()
print("EAGLE_SETUP_OK beakO", tuple(round(x, 4) for x in BF.O))
