"""MAIN as a skier: costume, rucksack, arm + leg IK targets parented to the ROOT (so every key is root-local and a
cloned skier can reuse it), wooden skis carried by the foot targets, poles bone-parented to the hands in a pole fist."""
import bpy, math
from mathutils import Vector, Matrix, Euler, Quaternion
from lib import *
from char import *
import props

C_FIST = Vector((0.0, 0.068, -0.022))      # hand-local fist centre (C27 measurement on this rig)

def build_main(RIG, AS, coll_):
    root, rig, body, cc = append_main(RIG, coll_)
    cap, _ = costume(body, rig, cc, AS)
    # rucksack (CC-BY, TwilightFox) on the back, bone-parented to Spine2
    pack_root, objs = import_glb(AS + '/../sf/models/backpack.glb', cc, 'Rucksack')
    bpy.context.view_layer.update()
    ms = [o for o in objs if o.type == 'MESH']
    pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    s = 0.46 / (mx.z - mn.z)
    pack_root.scale = (s, s, s); pack_root.rotation_euler = (0, 0, math.radians(-90))
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    # back surface of the tunic at chest height is x ~ -0.15
    pack_root.location += Vector((-0.115 - mx.x, -(mn.y + mx.y) / 2, 0.98 - mn.z))
    bpy.context.view_layer.update()
    mw = pack_root.matrix_world.copy()
    pack_root.parent = rig; pack_root.parent_type = 'BONE'; pack_root.parent_bone = 'mixamorig:Spine2'
    bpy.context.view_layer.update()
    pack_root.matrix_world = mw
    for o in ms:
        for sl in o.material_slots:
            m = sl.material
            if m and m.use_nodes:
                P_ = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
                if P_: P_.inputs['Roughness'].default_value = 0.85
    # IK
    T = add_arm_ik(rig, cc)
    for s_ in ('R', 'L'):
        T[s_][0].parent = root; T[s_][1].parent = root
    FT = add_leg_ik(rig, root, cc)
    # skis on the foot targets (binding under the ball of the foot; target sits at the ankle)
    skis = {}
    for s_ in ('L', 'R'):
        sk = props.ski('Ski_' + s_, cc)
        sk.parent = FT[s_][0]; sk.location = (0.06, 0.0, -FT[s_][0].location.z - 0.005)
        skis[s_] = sk
    poles = {}
    for s_, S in (('L', 'Left'), ('R', 'Right')):
        p = props.ski_pole('Pole_' + s_, cc)
        # pole axis = hand-local +X through the fist (thumb on -X): grip top 4 cm above the fist on the thumb side
        p.parent = rig; p.parent_type = 'BONE'; p.parent_bone = 'mixamorig:' + S + 'Hand'
        pb = rig.pose.bones['mixamorig:' + S + 'Hand']
        # bone-parent space origin is the bone TAIL; offset back by the bone length
        p.matrix_parent_inverse = Matrix.Identity(4)
        p.location = C_FIST + Vector((-0.06, -pb.bone.length, 0))
        p.rotation_euler = (0, 0, 0)
        poles[s_] = p
    return dict(root=root, rig=rig, body=body, coll=cc, T=T, FT=FT, skis=skis, poles=poles, cap=cap, pack=pack_root)

# ---------------- hand frames
def hand_basis(forearm_dir, pole_dir):
    """world rotation for the hand bone: Y along the forearm (wrist -> knuckles), X along the pole (toward the tip)."""
    x = pole_dir.normalized()
    y = forearm_dir - forearm_dir.dot(x) * x
    if y.length < 0.2: y = Vector((1, 0, 0)) - x.x * x      # pole along the forearm: knuckles forward
    y = y.normalized()
    z = x.cross(y)
    return Matrix((x, y, z)).transposed()

def wrist_for_grip(grip_world, M):
    return grip_world - M @ C_FIST
