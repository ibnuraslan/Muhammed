# Stage A (exec'd by build_v103.py and by tests): remove the v101 eagle rig + its children, place the eagle in its
# clinic rest transform, build the v102 rig, beak, eyes. Defines: E, RIG, BF, BEAK, EYES, RUFFLE, RUFFLE_EMPTY.
import bpy, math, os
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in dir() else SCRIPTS
exec(open(os.path.join(SCRIPTS, "rig_v103.py")).read())
exec(open(os.path.join(SCRIPTS, "beak_v103.py")).read())
sc = bpy.context.scene
# v103: the Sketchfab bald eagle replaces the v101 scan
_old_body = bpy.data.objects["Eagle_body"]; _old_body.name = "Eagle_body_v101"
with bpy.data.libraries.load(EAGLE103, link=False) as (_src, _dst):
    _dst.objects = ["Eagle_body", "Eagle_perch"]
for _o in _dst.objects: sc.collection.objects.link(_o)
E = bpy.data.objects["Eagle_body"]; PERCH = bpy.data.objects["Eagle_perch"]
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
if "Eagle_body_v101" in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects["Eagle_body_v101"])
PERCH.matrix_world = E.matrix_world.copy()
# v103: the model's perch = driftwood branch (the talons wrap it) + a rock disc. Split them; seat the disc on the exam top.
import bmesh as _bm
def _islands(me):
    b = _bm.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); seen = set(); out = []
    for v in b.verts:
        if v.index in seen: continue
        st = [v]; seen.add(v.index); comp = []
        while st:
            x = st.pop(); comp.append(x.index)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
        out.append(comp)
    b.free(); return out
_isl = _islands(PERCH.data)
_rock_v = set()
for _c in _isl:
    if max(PERCH.data.vertices[i].co.z for i in _c) < -0.005: _rock_v |= set(_c)      # disc + its under-plate
def _sub_mesh(src, keep, name):
    b = _bm.new(); b.from_mesh(src.data)
    _bm.ops.delete(b, geom=[v for v in b.verts if (v.index in keep) is False], context='VERTS')
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free()
    for m in src.data.materials: me.materials.append(m)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.matrix_world = src.matrix_world.copy(); return o
PERCH_ROCK = _sub_mesh(PERCH, _rock_v, "Perch_rock")
PERCH_BRANCH = _sub_mesh(PERCH, set(range(len(PERCH.data.vertices))) - _rock_v, "Perch_branch")
bpy.data.objects.remove(PERCH); PERCH = PERCH_BRANCH
_P = [PERCH_ROCK.matrix_world @ v.co for v in PERCH_ROCK.data.vertices]
_c = Vector((sum(p.x for p in _P) / len(_P), sum(p.y for p in _P) / len(_P), min(p.z for p in _P)))
TABLE_TOP = 0.8865; TABLE_C = Vector((7.0, 0.0))
SEAT_DELTA = Vector((TABLE_C.x - _c.x, TABLE_C.y - _c.y, TABLE_TOP - _c.z))
for _o in (E, PERCH_BRANCH, PERCH_ROCK): _o.matrix_world = Matrix.Translation(SEAT_DELTA) @ _o.matrix_world
print("PERCH_SPLIT rock verts", len(_rock_v), "branch verts", len(PERCH_BRANCH.data.vertices), "seat delta", tuple(round(x, 3) for x in SEAT_DELTA))
for g in list(E.vertex_groups): E.vertex_groups.remove(g)
bpy.context.view_layer.update()
BF = BeakFrame(E.data)
BEAK = build_beak(BF, E)
print("EYE_SKIN faces", clean_eyes(E))
print("FACE_PLUMAGE verts", face_plumage(E, BF))
print("WHITEN_UNDER_PLUMAGE faces", whiten_under_plumage(E, reach=0.035))
print("STRAY_CARDS", recolour_stray_cards(E))
print("PLUMAGE_OPAQUE", plumage_opaque(E))
print("PLUMAGE_NO_SHADOW", plumage_no_shadow(E))
print("S2_PLUMAGE_DIM", s2_plumage_dim(E))
RIG = build_rig(E, BF)
for _o in (PERCH_BRANCH, PERCH_ROCK):
    _mw = _o.matrix_world.copy(); _o.parent = RIG; _o.matrix_parent_inverse = RIG.matrix_world.inverted(); _o.matrix_world = _mw
# helper bones (children of head): prosthetic slide, pin, mould -> accessories skinned to them deform exactly like the head
bpy.context.view_layer.objects.active = RIG; bpy.ops.object.mode_set(mode='EDIT')
_eb = RIG.data.edit_bones
for _n, _x0 in (("pros", X_BREAK), ("pin", X_BREAK - 0.004), ("mold", X_BREAK)):
    _b = _eb.new(_n); _b.head = BF.w(_x0, 0, 0); _b.tail = BF.w(_x0 + 0.02, 0, 0); _b.parent = _eb["head"]; _b.use_deform = True
    _b.align_roll(UPV)
bpy.ops.object.mode_set(mode='OBJECT')
for pb in RIG.pose.bones: pb.rotation_mode = 'QUATERNION'

RUFFLE, RUFFLE_EMPTY = weight_eagle(E, RIG, BF)
for k, bn in (("full", "head"), ("stump", "head"), ("tip", "pros"), ("palate", "head")):
    o = BEAK[k]; o.matrix_world = E.matrix_world.copy(); skin_to(o, RIG, bn)
for k in ("lower", "floor"):
    o = BEAK[k]; o.matrix_world = E.matrix_world.copy(); skin_to(o, RIG, "jaw")
EYES = build_eyes(BF)
smooth_beak(BEAK, BF)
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
