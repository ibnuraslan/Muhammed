"""Characters for the animatic: decimated Tripo meshes + quick 11-bone rig with procedural (region) weights.

build_library()  -> cache/chars.blend  (run once: python3 FILM_003_THE_SHADOW_MARKET/06_Animatic/characters.py)
add_char(name)   -> armature object (mesh child)
pose(arm, name)  -> aim bones to a named pose (directions in armature space; char faces +X, left = +Y)
bake_static(arm) -> static mesh copy of the current pose (for crowds / flat shadows)
"""
import os, math
import numpy as np
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
RAW = os.path.join(FILM, "02_Characters", "raw")
CACHE = os.path.join(HERE, "cache")
LIB = os.path.join(CACHE, "chars.blend")

MERCHANT = "merchant_v2_fixed.glb" if os.path.exists(os.path.join(RAW, "merchant_v2_fixed.glb")) else None
# glb, height, decimate ratio, landmarks in normalised coords (z: -0.5..0.5, y: half-width) measured from
# front orthographic renders: shoulder(y,z) elbow(y,z) hand(y,z) neckZ hipZ kneeZ legY armRadius
CHARS = {
    "elias": ("elias_v2.glb", 1.10, 0.03, dict(S=(0.165, 0.14), E=(0.31, 0.14), Hd=(0.45, 0.14), neck=0.30,
                                                hip=-0.13, knee=-0.32, leg=0.06, rad=0.085)),
    "mara": ("mara.glb", 1.65, 0.03, dict(S=(0.10, 0.19), E=(0.24, 0.135), Hd=(0.39, 0.08), neck=0.29,
                                           hip=-0.07, knee=-0.29, leg=0.045, rad=0.15)),
    # merchant_v2_fixed (12:04, arm-shortened + legs)
    "merchant": (MERCHANT, 1.95, 0.14, dict(S=(0.11, 0.24), E=(0.22, 0.14), Hd=(0.33, 0.15), neck=0.33,
                                             hip=-0.09, knee=-0.26, leg=0.06, rad=0.08)),
    "officer": ("officer.glb", 1.80, 0.03, dict(S=(0.17, 0.22), E=(0.32, 0.16), Hd=(0.47, 0.10), neck=0.34,
                                                 hip=-0.09, knee=-0.31, leg=0.09, rad=0.10)),
}
BONES = ["hips", "spine", "head", "thigh.L", "shin.L", "thigh.R", "shin.R", "uarm.L", "farm.L", "uarm.R", "farm.R"]


def _smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _matte(mat):
    """cheap matte look, faces kept readable with a little self-emission of the albedo."""
    if not (mat and mat.use_nodes):
        return
    nt = mat.node_tree
    img = next((n for n in nt.nodes if n.bl_idname == "ShaderNodeTexImage"), None)
    for nd in nt.nodes:
        if nd.bl_idname == "ShaderNodeBsdfPrincipled":
            nd.inputs["Roughness"].default_value = 0.9
            for l in list(nd.inputs["Roughness"].links) + list(nd.inputs["Metallic"].links):
                nt.links.remove(l)
            nd.inputs["Metallic"].default_value = 0.0
            if "Specular IOR Level" in nd.inputs:
                nd.inputs["Specular IOR Level"].default_value = 0.15
            if img is not None and "Emission Color" in nd.inputs:
                nt.links.new(img.outputs["Color"], nd.inputs["Emission Color"])
                nd.inputs["Emission Strength"].default_value = 0.22


def _build_one(name):
    glb, H, ratio, L = CHARS[name]
    if glb is None:
        raise SystemExit("merchant_v2_fixed.glb missing - never render the legless Merchant")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(RAW, glb))
    new = [o for o in bpy.data.objects if o not in before]
    ob = [o for o in new if o.type == "MESH"][0]
    for o in new:
        if o is not ob:
            bpy.data.objects.remove(o)
    ob.parent = None
    for o in bpy.context.selected_objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    m = ob.modifiers.new("dec", "DECIMATE"); m.ratio = ratio
    bpy.ops.object.modifier_apply(modifier="dec")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if name == "merchant":   # fixed mesh surface is noisy: relax it a little
        sm = ob.modifiers.new("sm", "SMOOTH"); sm.factor = 0.8; sm.iterations = 14
        bpy.ops.object.modifier_apply(modifier="sm")
        import bmesh
        bm = bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0015)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(ob.data); bm.free()
        for p in ob.data.polygons:
            p.use_smooth = True
    me = ob.data
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    lo, hi = co.min(0), co.max(0)
    n = (co - (lo + hi) / 2) / (hi[2] - lo[2])
    co2 = n * H; co2[:, 2] += H / 2
    me.vertices.foreach_set("co", co2.ravel()); me.update()
    ob.name = me.name = name
    for mat in me.materials:
        _matte(mat)
    if name == "merchant":   # fixed mesh texture is speckled after decimation -> flat coat + skin
        coat = bpy.data.materials.new("merchant_coat"); coat.use_nodes = True
        bs = coat.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (0.035, 0.03, 0.035, 1); bs.inputs["Roughness"].default_value = 0.8
        skin = bpy.data.materials.new("merchant_skin"); skin.use_nodes = True
        bs = skin.node_tree.nodes["Principled BSDF"]
        bs.inputs["Base Color"].default_value = (0.42, 0.36, 0.33, 1); bs.inputs["Roughness"].default_value = 1.0
        bs.inputs["Emission Color"].default_value = (0.62, 0.52, 0.46, 1); bs.inputs["Emission Strength"].default_value = 0.18
        gold = bpy.data.materials.new("merchant_gold"); gold.use_nodes = True
        gold.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.8, 0.55, 0.15, 1)
        for mm in (coat, skin):
            mm.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.0
        me.materials.clear(); me.materials.append(coat); me.materials.append(skin); me.materials.append(gold)
        zc = np.array([p.center.z for p in me.polygons]); yc = np.array([abs(p.center.y) for p in me.polygons])
        xc = np.array([p.center.x for p in me.polygons])
        zn = zc / H - 0.5
        idx = np.where(zn > L["neck"] + 0.01, 1, 0)
        idx = np.where((yc / H > L["Hd"][0] - 0.06) & (zn > 0.05), 1, idx)            # hands
        idx = np.where((zn > 0.05) & (zn < 0.16) & (yc / H < 0.03) & (xc > 0), 2, idx)  # chain/medallion
        me.polygons.foreach_set("material_index", idx.astype(np.int32))

    def P(y, z):
        return Vector((0.0, y * H, (z + 0.5) * H))
    arm_d = bpy.data.armatures.new(name + "_rig")
    arm = bpy.data.objects.new(name + "_rig", arm_d)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_d.edit_bones

    def bone(nm, a, b, parent=None):
        e = eb.new(nm); e.head = a; e.tail = b
        if parent:
            e.parent = eb[parent]; e.use_connect = False
    bone("hips", P(0, L["hip"]), P(0, L["hip"] + 0.1))
    bone("spine", P(0, L["hip"] + 0.1), P(0, L["neck"]), "hips")
    bone("head", P(0, L["neck"]), P(0, 0.5), "spine")
    for s, sg in (("L", 1), ("R", -1)):
        bone("thigh." + s, P(sg * L["leg"], L["hip"]), P(sg * L["leg"], L["knee"]), "hips")
        bone("shin." + s, P(sg * L["leg"], L["knee"]), P(sg * L["leg"], -0.48), "thigh." + s)
        bone("uarm." + s, P(sg * L["S"][0], L["S"][1]), P(sg * L["E"][0], L["E"][1]), "spine")
        bone("farm." + s, P(sg * L["E"][0], L["E"][1]), P(sg * L["Hd"][0], L["Hd"][1]), "uarm." + s)
    bpy.ops.object.mode_set(mode="OBJECT")

    y, z, ay = n[:, 1], n[:, 2], np.abs(n[:, 1])
    W = {b: np.zeros(len(n)) for b in BONES}
    S, E, Hd = np.array(L["S"]), np.array(L["E"]), np.array(L["Hd"])
    p = np.stack([ay, z], 1)
    # distance to the 2-segment arm polyline, param t along it (0 shoulder .. 1 hand)
    l1, l2 = np.linalg.norm(E - S), np.linalg.norm(Hd - E)
    def seg(a, b):
        ab = b - a
        t = ((p - a) @ ab) / (ab @ ab)
        return np.linalg.norm(p - (a + np.clip(t, 0, 1)[:, None] * ab), axis=1), t
    d1, t1 = seg(S, E); d2, t2 = seg(E, Hd)
    use2 = d2 < d1
    dist = np.where(use2, d2, d1)
    t = np.where(use2, (l1 + np.clip(t2, 0, 1.3) * l2), t1 * l1) / (l1 + l2)
    te = l1 / (l1 + l2)
    armw = _smooth(t, -0.06, 0.10) * (1 - _smooth(dist, L["rad"], L["rad"] * 1.5)) * (ay > S[0] * 0.5)
    lower = _smooth(t, te - 0.07, te + 0.07)
    headw = _smooth(z, L["neck"] - 0.025, L["neck"] + 0.02) * (1 - armw)
    legw = _smooth(-z, -L["hip"] - 0.02, -L["hip"] + 0.05) * (1 - armw)
    shin = _smooth(-z, -L["knee"] - 0.04, -L["knee"] + 0.04)
    rest = np.clip(1 - armw - headw - legw, 0, 1)
    hipw = 1 - _smooth(z, L["hip"] + 0.04, L["hip"] + 0.16)
    W["head"] = headw
    W["hips"] = rest * hipw
    W["spine"] = rest * (1 - hipw)
    for s, msk in (("L", y >= 0), ("R", y < 0)):
        W["uarm." + s] = armw * (1 - lower) * msk
        W["farm." + s] = armw * lower * msk
        W["thigh." + s] = legw * (1 - shin) * msk
        W["shin." + s] = legw * shin * msk
    tot = sum(W.values()) + 1e-9
    for b in BONES:
        vg = ob.vertex_groups.new(name=b)
        w = W[b] / tot
        for i in np.nonzero(w > 0.002)[0]:
            vg.add([int(i)], float(w[i]), "REPLACE")
    ob.parent = arm
    md = ob.modifiers.new("arm", "ARMATURE"); md.object = arm
    arm["H"] = H
    return arm


def build_library():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    os.makedirs(CACHE, exist_ok=True)
    for nm in CHARS:
        arm = _build_one(nm)
        print("built", nm, len(arm.children[0].data.polygons), "faces")
    bpy.ops.wm.save_as_mainfile(filepath=LIB)


_LOADED = {}


def add_char(name, loc=(0, 0, 0), rot=0.0, pose_name="stand", scale=1.0):
    """Append (first time) or duplicate a character rig. rot = degrees about Z (0 faces +X)."""
    if name not in _LOADED:
        with bpy.data.libraries.load(LIB, link=False) as (src, dst):
            dst.objects = [o for o in src.objects if o in (name, name + "_rig")]
        objs = {o.name: o for o in dst.objects}
        arm, ob = objs[name + "_rig"], objs[name]
        for o in (arm, ob):
            bpy.context.scene.collection.objects.link(o)
        _LOADED[name] = arm
    else:
        src = _LOADED[name]
        arm = src.copy()
        arm.animation_data_clear()
        bpy.context.scene.collection.objects.link(arm)
        ob = src.children[0].copy()
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = arm
        ob.matrix_parent_inverse = src.children[0].matrix_parent_inverse.copy()
        ob.modifiers["arm"].object = arm
    arm.hide_render = arm.hide_viewport = False
    for o in arm.children:
        o.hide_render = o.hide_viewport = False
    arm.location = loc
    arm.rotation_euler = (0, 0, math.radians(rot))
    arm.scale = (scale,) * 3
    if pose_name:
        pose(arm, pose_name)
    return arm


def mesh_of(arm):
    return arm.children[0]


STAND = {"uarm.L": (0.06, 0.2, -1), "farm.L": (0.18, 0.08, -1), "uarm.R": (0.06, -0.2, -1), "farm.R": (0.18, -0.08, -1),
         "thigh.L": (0, 0.03, -1), "shin.L": (0, 0, -1), "thigh.R": (0, -0.03, -1), "shin.R": (0, 0, -1),
         "spine": (0, 0, 1), "head": (0, 0, 1)}


def _m(d):
    out = dict(d)
    for k, v in d.items():
        if k.endswith(".L"):
            out[k[:-2] + ".R"] = (v[0], -v[1], v[2])
    return out


SIT_LEGS = {"thigh.L": (1, 0.1, -0.05), "shin.L": (0.1, 0.02, -1), "thigh.R": (1, -0.1, -0.05), "shin.R": (0.1, -0.02, -1)}
KNEEL_LEGS = {"thigh.L": (1, 0.1, -0.1), "shin.L": (0, 0.02, -1), "thigh.R": (0.05, -0.1, -1), "shin.R": (-1, -0.05, -0.05)}
POSES = {
    "stand": {},
    "walkA": {"thigh.L": (0.4, 0.03, -1), "shin.L": (0.1, 0, -1), "thigh.R": (-0.35, -0.03, -1), "shin.R": (-0.7, 0, -1),
              "uarm.L": (-0.3, 0.18, -1), "farm.L": (-0.15, 0.1, -1), "uarm.R": (0.35, -0.18, -1), "farm.R": (0.6, -0.1, -1),
              "spine": (0.08, 0, 1)},
    "walkB": {"thigh.R": (0.4, -0.03, -1), "shin.R": (0.1, 0, -1), "thigh.L": (-0.35, 0.03, -1), "shin.L": (-0.7, 0, -1),
              "uarm.R": (-0.3, -0.18, -1), "farm.R": (-0.15, -0.1, -1), "uarm.L": (0.35, 0.18, -1), "farm.L": (0.6, 0.1, -1),
              "spine": (0.08, 0, 1)},
    # passing poses of the walk cycle: one leg planted under the body, the other swinging through, knee bent
    "passR": {"thigh.L": (0.0, 0.03, -1), "shin.L": (0, 0, -1), "thigh.R": (0.25, -0.03, -1), "shin.R": (-0.45, 0, -1),
              "uarm.L": (0.02, 0.18, -1), "farm.L": (0.15, 0.1, -1), "uarm.R": (0.02, -0.18, -1), "farm.R": (0.15, -0.1, -1),
              "spine": (0.06, 0, 1)},
    "passL": {"thigh.R": (0.0, -0.03, -1), "shin.R": (0, 0, -1), "thigh.L": (0.25, 0.03, -1), "shin.L": (-0.45, 0, -1),
              "uarm.L": (0.02, 0.18, -1), "farm.L": (0.15, 0.1, -1), "uarm.R": (0.02, -0.18, -1), "farm.R": (0.15, -0.1, -1),
              "spine": (0.06, 0, 1)},
    "runA": {"thigh.L": (0.9, 0.03, -0.6), "shin.L": (0.0, 0, -1), "thigh.R": (-0.5, -0.03, -1), "shin.R": (-1, 0, -0.5),
             "uarm.L": (-0.5, 0.2, -1), "farm.L": (0.4, 0.1, -0.2), "uarm.R": (0.6, -0.2, -1), "farm.R": (1, -0.1, 0.6),
             "spine": (0.25, 0, 1), "head": (0.1, 0, 1)},
    "runB": {"thigh.R": (0.9, -0.03, -0.6), "shin.R": (0.0, 0, -1), "thigh.L": (-0.5, 0.03, -1), "shin.L": (-1, 0, -0.5),
             "uarm.R": (-0.5, -0.2, -1), "farm.R": (0.4, -0.1, -0.2), "uarm.L": (0.6, 0.2, -1), "farm.L": (1, 0.1, 0.6),
             "spine": (0.25, 0, 1), "head": (0.1, 0, 1)},
    "sit": dict(SIT_LEGS, **{"uarm.L": (0.3, 0.2, -1), "farm.L": (1, 0.05, -0.2), "uarm.R": (0.3, -0.2, -1), "farm.R": (1, -0.05, -0.2)}),
    "sit_eat": dict(SIT_LEGS, **{"uarm.L": (0.3, 0.2, -1), "farm.L": (1, 0.05, -0.2), "uarm.R": (0.3, -0.25, -1),
                                 "farm.R": (0.5, 0.3, 1), "head": (0.15, 0, 1)}),
    "sit_slice": dict(SIT_LEGS, **{"uarm.L": (0.5, 0.2, -1), "farm.L": (1, -0.2, 0.0), "uarm.R": (0.5, -0.2, -1),
                                   "farm.R": (1, 0.2, 0.0), "spine": (0.2, 0, 1), "head": (0.4, 0, 1)}),
    "sit_shiver": dict(SIT_LEGS, **{"uarm.L": (0.4, 0.15, -1), "farm.L": (0.5, -1, 0.2), "uarm.R": (0.4, -0.15, -1),
                                    "farm.R": (0.5, 1, 0.35), "spine": (0.2, 0, 1), "head": (0.25, 0, 1)}),
    "sit_brush": dict(SIT_LEGS, **{"uarm.L": (0.3, 0.2, -1), "farm.L": (1, 0.05, -0.2), "uarm.R": (0.8, -0.1, 0.2),
                                   "farm.R": (0.8, 0.4, 0.3)}),
    "kneel": dict(KNEEL_LEGS, **{"uarm.L": (0.5, 0.2, -1), "farm.L": (1, 0.05, -0.1), "uarm.R": (0.5, -0.2, -1),
                                 "farm.R": (1, -0.05, -0.1), "spine": (0.1, 0, 1)}),
    "kneel_give": dict(KNEEL_LEGS, **{"uarm.L": (0.9, 0.1, -0.4), "farm.L": (1, -0.1, 0.1), "uarm.R": (0.9, -0.1, -0.4),
                                      "farm.R": (1, 0.1, 0.1), "spine": (0.1, 0, 1)}),
    "kneel_hug": dict(KNEEL_LEGS, **{"uarm.L": (1, 0.5, -0.15), "farm.L": (0.3, -1, 0.05), "uarm.R": (1, -0.5, -0.15),
                                     "farm.R": (0.3, 1, 0.05), "spine": (0.15, 0, 1)}),
    "hug": {"uarm.L": (1, 0.45, -0.25), "farm.L": (0.3, -1, 0.05), "uarm.R": (1, -0.45, -0.25), "farm.R": (0.3, 1, 0.05),
            "spine": (0.1, 0, 1)},
    "hug_up": {"uarm.L": (0.7, 0.45, 0.6), "farm.L": (0.3, -1, 0.3), "uarm.R": (0.7, -0.45, 0.6), "farm.R": (0.3, 1, 0.3),
               "head": (-0.2, 0, 1)},
    "reach": {"uarm.R": (1, -0.15, -0.05), "farm.R": (1, 0, 0.0), "spine": (0.12, 0, 1)},
    "reach_low": {"uarm.R": (0.8, -0.2, -0.7), "farm.R": (1, 0, -0.4), "spine": (0.3, 0, 1), "head": (0.4, 0, 1)},
    "give": {"uarm.R": (0.8, -0.1, -0.6), "farm.R": (1, 0.1, 0.1), "uarm.L": (0.8, 0.1, -0.6), "farm.L": (1, -0.1, 0.1)},
    "reach_up": {"uarm.R": (0.3, -0.15, 1), "farm.R": (0.3, 0, 1), "head": (-0.3, 0, 1)},
    "toy_up": {"uarm.R": (0.5, -0.3, 1), "farm.R": (0.3, 0.2, 1), "uarm.L": (0.6, 0.2, 0.3), "farm.L": (1, 0, 0.6),
               "head": (-0.3, 0, 1)},
    "palms_glass": {"uarm.L": (1, 0.3, 0.2), "farm.L": (0.6, 0, 1), "uarm.R": (1, -0.3, 0.2), "farm.R": (0.6, 0, 1)},
    "point_up": {"uarm.R": (0.7, -0.2, 0.75), "farm.R": (0.6, -0.1, 0.9), "spine": (-0.05, 0, 1), "head": (-0.2, 0, 1)},
    "arms_up": _m({"uarm.L": (0.2, 0.5, 1), "farm.L": (0.1, 0.2, 1)}),
    "lift": {"uarm.L": (0.9, 0.25, 0.1), "farm.L": (0.4, -0.3, 0.8), "uarm.R": (0.9, -0.25, 0.1), "farm.R": (0.4, 0.3, 0.8),
             "spine": (-0.1, 0, 1)},
    "lean_down": {"spine": (0.55, 0, 1), "head": (0.9, 0, 0.6), "uarm.L": (0.4, 0.25, -1), "farm.L": (0.8, 0.1, -0.5),
                  "uarm.R": (0.4, -0.25, -1), "farm.R": (0.8, -0.1, -0.5)},
    "lean": {"spine": (0.25, 0, 1), "head": (0.35, 0, 1)},
    "look_up": {"head": (-0.4, 0, 1)},
    "look_down": {"head": (0.6, 0, 1), "spine": (0.1, 0, 1)},
    "hands_low": {"head": (0.6, 0, 1), "spine": (0.15, 0, 1), "uarm.L": (0.5, 0.15, -1), "farm.L": (1, -0.3, 0.1),
                  "uarm.R": (0.5, -0.15, -1), "farm.R": (1, 0.3, 0.1)},
    "slump": {"spine": (0.3, 0, 1), "head": (0.6, 0, 0.8), "uarm.L": (0.1, 0.1, -1), "uarm.R": (0.1, -0.1, -1)},
    "crouch": {"thigh.L": (0.9, 0.2, -0.3), "shin.L": (-0.5, 0.05, -1), "thigh.R": (0.9, -0.2, -0.3), "shin.R": (-0.5, -0.05, -1),
               "spine": (0.4, 0, 1), "head": (0.3, 0, 1), "uarm.L": (0.7, 0.2, -1), "farm.L": (1, 0, -0.2),
               "uarm.R": (0.7, -0.2, -1), "farm.R": (1, 0, -0.2)},
    "crouch_up": {"thigh.L": (0.9, 0.2, -0.3), "shin.L": (-0.5, 0.05, -1), "thigh.R": (0.9, -0.2, -0.3), "shin.R": (-0.5, -0.05, -1),
                  "spine": (0.3, 0, 1), "head": (-0.2, 0, 1), "uarm.L": (0.7, 0.2, -1), "farm.L": (1, 0, -0.2),
                  "uarm.R": (0.7, -0.2, -1), "farm.R": (1, 0, -0.2)},
    "climb": {"thigh.L": (1, 0.1, 0.1), "shin.L": (0.0, 0.02, -1), "uarm.L": (0.5, 0.2, 1), "farm.L": (0.3, 0, 1),
              "uarm.R": (0.8, -0.2, 0.3), "farm.R": (1, 0, 0.1), "spine": (0.2, 0, 1)},
    "broad": {"thigh.L": (0.1, 0.45, -1), "thigh.R": (-0.1, -0.45, -1), "uarm.R": (0.4, -0.4, 1), "farm.R": (0.2, -0.2, 1),
              "uarm.L": (0.2, 0.9, 0.3), "farm.L": (0.1, 1, 0.4), "head": (-0.3, 0, 1)},
    "drag": {"spine": (-0.25, 0, 1), "uarm.L": (1, 0.2, -0.4), "farm.L": (1, 0, -0.2), "uarm.R": (1, -0.2, -0.4),
             "farm.R": (1, 0, -0.2), "thigh.L": (-0.3, 0.05, -1), "thigh.R": (0.3, -0.05, -1)},
    "shrug": _m({"uarm.L": (0.3, 0.6, -0.8), "farm.L": (1, 0.3, 0.4)}),
    "push": {"uarm.L": (1, 0.3, -0.1), "farm.L": (1, 0, 0.1), "spine": (0.1, 0, 1)},
    "sweep": {"uarm.L": (0.6, 0.0, 0.6), "farm.L": (0.5, -0.4, 0.7), "uarm.R": (0.6, -0.3, 0.2), "farm.R": (0.8, 0.2, 0.4),
              "spine": (0.1, 0, 1)},
    "stagger": {"spine": (0.3, 0.15, 1), "head": (0.6, 0.2, 0.8), "uarm.L": (0.0, 0.15, -1), "uarm.R": (0.0, -0.15, -1),
                "thigh.L": (0.25, 0.03, -1), "thigh.R": (-0.2, -0.03, -1), "shin.R": (-0.4, 0, -1)},
    "fall": {"spine": (-0.3, -0.3, 1), "uarm.L": (0.0, 0.9, 0.5), "uarm.R": (0.3, -0.9, 0.6), "farm.R": (0.3, -0.6, 1),
             "thigh.L": (0.4, 0.2, -1), "head": (-0.4, -0.2, 1)},
    "pound": {"uarm.L": (1, 0.3, 0.5), "farm.L": (0.5, 0, 1), "uarm.R": (1, -0.3, 0.5), "farm.R": (0.5, 0, 1), "head": (0.3, 0, 1)},
    "pound_b": {"uarm.L": (1, 0.3, 0.1), "farm.L": (1, 0, 0.4), "uarm.R": (1, -0.3, 0.1), "farm.R": (1, 0, 0.4), "head": (0.5, 0, 0.8),
                "spine": (0.2, 0, 1)},
}
# how far the root drops for poses whose legs fold (fraction of height)
DROP = {"sit": 0.27, "sit_eat": 0.27, "sit_slice": 0.27, "sit_shiver": 0.25, "sit_brush": 0.27,
        "kneel": 0.2, "kneel_give": 0.2, "kneel_hug": 0.2, "crouch": 0.15, "crouch_up": 0.15, "runA": 0.05, "runB": 0.05}


def pose(arm, name, key=None):
    """Aim each bone at its target direction (parents first). key=frame -> insert keyframes."""
    d = dict(STAND); d.update(POSES[name] if isinstance(name, str) else name)
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    for bn in BONES:
        pb = arm.pose.bones[bn]
        pb.rotation_quaternion = (1, 0, 0, 0)
        if bn == "hips":
            continue
        bpy.context.view_layer.update()
        M = pb.matrix.to_3x3().normalized()
        cur = (M @ Vector((0, 1, 0))).normalized()
        tgt = Vector(d[bn]).normalized() if bn in d else cur
        r = cur.rotation_difference(tgt).to_matrix()
        pb.rotation_quaternion = (M.inverted() @ r @ M).to_quaternion()
    bpy.context.view_layer.update()
    if key is not None:
        for pb in arm.pose.bones:
            pb.keyframe_insert("rotation_quaternion", frame=key)


def bake_static(arm, name=None, material=None):
    """Evaluated (posed) mesh as a static object at the same world transform."""
    ob = mesh_of(arm)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    st = bpy.data.objects.new(name or (ob.name + "_static"), me)
    bpy.context.scene.collection.objects.link(st)
    st.matrix_world = ob.matrix_world.copy()
    if material:
        me.materials.clear(); me.materials.append(material)
    return st


if __name__ == "__main__":
    build_library()
