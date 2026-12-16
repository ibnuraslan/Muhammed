# lib.py -- helpers for the RealWinnie_v101 build (Blender 5.2).
import bpy, math, os, mathutils
from mathutils import Vector, Matrix, Euler
D = "/home/user/Muhammed/blender/RealWinnie_v101"
DL = D + "/assets/dl"
PH = D + "/assets/ph"
RIG = "/tmp/claude-0/s/335269416869/scratchpad/rig"
r = math.radians


def hexc(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (c[0], c[1], c[2], a)


def coll(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c


def link(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)


def empty(name, loc=(0, 0, 0), c=None):
    e = bpy.data.objects.new(name, None); (c or bpy.context.scene.collection).objects.link(e); e.location = loc
    return e


def fcurves(act):
    out = []
    for l in act.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out


def objcurves(o):
    ad = o.animation_data
    if not ad or not ad.action: return []
    out = []
    for l in ad.action.layers:
        for s in l.strips:
            cb = s.channelbag(ad.action_slot)
            if cb: out += list(cb.fcurves)
    return out


def set_interp(o, kind='BEZIER'):
    for fc in objcurves(o):
        for k in fc.keyframe_points: k.interpolation = kind


# ---------------------------------------------------------------- import + normalise static assets
def imp(name, size, axis=2, c=None, exclude=(), only=None, join=True, maxv=None):
    """Import DL/name.glb, bake transforms, drop junk, join, scale so extent on `axis` == size,
    origin at bottom centre. Returns object (or list if join=False)."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f"{DL}/{name}.glb")
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    keep = []
    for o in new:
        if o.type == 'MESH' and o.name != 'Icosphere' and not any(e in o.name for e in exclude) and (only is None or any(k in o.name for k in only)):
            mw = o.matrix_world.copy(); o.data = o.data.copy(); o.data.transform(mw)
            keep.append(o)
    for o in keep: o.parent = None; o.matrix_world = Matrix.Identity(4)
    for o in new:
        if o not in keep: bpy.data.objects.remove(o)
    if join and len(keep) > 1:
        with bpy.context.temp_override(active_object=keep[0], selected_editable_objects=keep, object=keep[0]):
            bpy.ops.object.join()
        keep = [keep[0]]
    pts = [v.co for o in keep for v in o.data.vertices]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    s = size / (mx[axis] - mn[axis])
    ctr = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
    for o in keep:
        o.data.transform(Matrix.Scale(s, 4) @ Matrix.Translation(-ctr))
        o.name = name; link(o, c or bpy.context.scene.collection)
        if maxv and len(o.data.vertices) > maxv:
            dm = o.modifiers.new("dec", 'DECIMATE'); dm.ratio = maxv / len(o.data.vertices)
            with bpy.context.temp_override(object=o, active_object=o):
                bpy.ops.object.modifier_apply(modifier="dec")
    return keep[0] if join else keep


def place(o, loc, rz=0, s=1.0):
    o.location = loc; o.rotation_euler = (0, 0, r(rz)); o.scale = (s, s, s)
    return o


def inst(src, loc, rz=0, s=1.0, c=None):
    o = src.copy(); (c or src.users_collection[0]).objects.link(o)
    return place(o, loc, rz, s)


# ---------------------------------------------------------------- materials
def pbr(name, tex, scale=1.0, tint=None, rough_mul=1.0, sat=1.0, val=1.0):
    m = bpy.data.materials.new(name); nt = m.node_tree; N = nt.nodes; Lk = nt.links
    bs = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    Lk.new(tc.outputs["UV"], mp.inputs[0])
    t = f"{PH}/{tex}/textures/{tex}_"
    di = N.new("ShaderNodeTexImage"); di.image = bpy.data.images.load(t + "diff_1k.jpg", check_existing=True); Lk.new(mp.outputs[0], di.inputs[0])
    hs = N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = sat; hs.inputs["Value"].default_value = val
    Lk.new(di.outputs[0], hs.inputs["Color"])
    if tint:
        mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
        Lk.new(hs.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = hexc(tint); Lk.new(mx.outputs[2], bs.inputs["Base Color"])
    else:
        Lk.new(hs.outputs[0], bs.inputs["Base Color"])
    for ext in ("rough_1k.jpg", "rough_1k.exr"):
        if os.path.exists(t + ext):
            ro = N.new("ShaderNodeTexImage"); ro.image = bpy.data.images.load(t + ext, check_existing=True); ro.image.colorspace_settings.name = 'Non-Color'
            Lk.new(mp.outputs[0], ro.inputs[0])
            mm = N.new("ShaderNodeMath"); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = rough_mul
            Lk.new(ro.outputs[0], mm.inputs[0]); Lk.new(mm.outputs[0], bs.inputs["Roughness"]); break
    if os.path.exists(t + "nor_gl_1k.exr"):
        no = N.new("ShaderNodeTexImage"); no.image = bpy.data.images.load(t + "nor_gl_1k.exr", check_existing=True); no.image.colorspace_settings.name = 'Non-Color'
        nm = N.new("ShaderNodeNormalMap"); Lk.new(mp.outputs[0], no.inputs[0]); Lk.new(no.outputs[0], nm.inputs["Color"]); Lk.new(nm.outputs[0], bs.inputs["Normal"])
    return m


def flat(name, col, rough=0.5, metal=0.0, emit=0.0, spec=0.5):
    m = bpy.data.materials.new(name); bs = m.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = hexc(col); bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    if emit:
        bs.inputs["Emission Color"].default_value = hexc(col); bs.inputs["Emission Strength"].default_value = emit
    return m


def plane(name, sx, sy, mat, loc=(0, 0, 0), rot=(0, 0, 0), c=None, uv=1.0):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=[r(a) for a in rot])
    o = bpy.context.active_object; o.name = name; o.scale = (sx, sy, 1)
    bpy.ops.object.transform_apply(scale=True)
    for l in o.data.uv_layers[0].data: l.uv = (l.uv[0] * sx * uv, l.uv[1] * sy * uv)
    o.data.materials.append(mat)
    if c: link(o, c)
    return o


def recolor_shader(mat, target_hex, hue_lo=0.55, hue_hi=0.75, sat_min=0.18, gain=1.0):
    """Replace blue/navy texture regions (hue in range) by target colour keeping shading."""
    nt = mat.node_tree; N = nt.nodes; Lk = nt.links
    bs = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    src = bs.inputs["Base Color"].links[0].from_socket
    sep = N.new("ShaderNodeSeparateColor"); sep.mode = 'HSV'; Lk.new(src, sep.inputs[0])
    def sm(inp, a, b, invert=False):
        n = N.new("ShaderNodeMapRange"); n.interpolation_type = 'SMOOTHSTEP'
        n.inputs[1].default_value = a; n.inputs[2].default_value = b
        n.inputs[3].default_value = 1.0 if invert else 0.0; n.inputs[4].default_value = 0.0 if invert else 1.0
        Lk.new(inp, n.inputs[0]); return n.outputs[0]
    h1 = sm(sep.outputs[0], hue_lo - 0.04, hue_lo); h2 = sm(sep.outputs[0], hue_hi, hue_hi + 0.04, True)
    s1 = sm(sep.outputs[1], sat_min - 0.08, sat_min)
    m1 = N.new("ShaderNodeMath"); m1.operation = 'MULTIPLY'; Lk.new(h1, m1.inputs[0]); Lk.new(h2, m1.inputs[1])
    m2 = N.new("ShaderNodeMath"); m2.operation = 'MULTIPLY'; Lk.new(m1.outputs[0], m2.inputs[0]); Lk.new(s1, m2.inputs[1])
    # new colour = target * (V / 0.25) clamped
    vv = N.new("ShaderNodeMath"); vv.operation = 'MULTIPLY'; vv.inputs[1].default_value = 4.0 * gain; Lk.new(sep.outputs[2], vv.inputs[0])
    vc = N.new("ShaderNodeMath"); vc.operation = 'MINIMUM'; vc.inputs[1].default_value = 1.6; Lk.new(vv.outputs[0], vc.inputs[0])
    tm = N.new("ShaderNodeMix"); tm.data_type = 'RGBA'; tm.blend_type = 'MULTIPLY'; tm.inputs[0].default_value = 1.0
    tm.inputs[6].default_value = hexc(target_hex); Lk.new(vc.outputs[0], tm.inputs[7])
    mix = N.new("ShaderNodeMix"); mix.data_type = 'RGBA'; Lk.new(m2.outputs[0], mix.inputs[0])
    Lk.new(src, mix.inputs[6]); Lk.new(tm.outputs[2], mix.inputs[7])
    Lk.new(mix.outputs[2], bs.inputs["Base Color"])
    return mat


# ---------------------------------------------------------------- cast characters
def char(src, name, c, tint=None, loc=(0, 0, 0), rz=0):
    """Append Rig+Body from a rigged blend; returns rig object. tint=(hex,hue_lo,hue_hi,sat_min) recolours."""
    with bpy.data.libraries.load(f"{RIG}/{src}_rig.blend") as (fr, to):
        to.objects = ["Rig", "Body"]
    rig, body = to.objects
    rig.name = name + "_rig"; body.name = name + "_body"
    c.objects.link(rig); c.objects.link(body)
    body.parent = rig; body.modifiers["Armature"].object = rig
    if tint:
        m = body.data.materials[0].copy(); body.data = body.data.copy(); body.data.materials[0] = m
        recolor_shader(m, *tint)
    rig.location = loc; rig.rotation_euler = (0, 0, r(rz))
    for b in rig.pose.bones: b.rotation_mode = 'XYZ'
    return rig


def char_copy(rig, name, c, loc, rz=0):
    """Cheap extra copy (shared mesh + armature data, own pose)."""
    body = [o for o in rig.children if o.type == 'MESH' and o.name.endswith("_body")][0]
    r2 = rig.copy(); r2.animation_data_clear(); b2 = body.copy(); c.objects.link(r2); c.objects.link(b2)
    b2.parent = r2; b2.modifiers["Armature"].object = r2; r2.name = name + "_rig"; b2.name = name + "_body"
    r2.location = loc; r2.rotation_euler = (0, 0, r(rz))
    for b in r2.pose.bones: b.rotation_mode = 'XYZ'
    return r2


def pose(rig, f, P, root=None):
    """P: {bone: (x,y,z) degrees}. Keys ALL listed bones at frame f. root: (loc, rz) keys the object."""
    for n, v in P.items():
        b = rig.pose.bones[n]; b.rotation_euler = [r(a) for a in v]; b.keyframe_insert("rotation_euler", frame=f)
    if root:
        loc, rz = root
        if loc is not None: rig.location = loc; rig.keyframe_insert("location", frame=f)
        if rz is not None: rig.rotation_euler = (0, 0, r(rz)); rig.keyframe_insert("rotation_euler", frame=f)


BONES = ["hips", "spine", "spine1", "chest", "neck", "head", "clavL", "clavR", "upperarmL", "upperarmR", "forearmL", "forearmR",
         "handL", "handR", "thighL", "thighR", "shinL", "shinR", "footL", "footR"]


def P(**kw):
    """full pose dict: unspecified bones zero."""
    d = {b: (0, 0, 0) for b in BONES}
    for k, v in kw.items(): d[k] = v
    return d


# ---------------------------------------------------------------- animated sketchfab rigs (bear, crow, boy)
def rigged(name, ctrl_name, c, scale=1.0, loc=(0, 0, 0), rz=0):
    before = set(bpy.data.objects); acts0 = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=f"{DL}/{name}.glb")
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.name.startswith("Icosphere"): bpy.data.objects.remove(o)
    new = [o for o in bpy.data.objects if o not in before]
    tops = [o for o in new if o.parent is None]
    ctrl = empty(ctrl_name, loc, c); ctrl.rotation_euler = (0, 0, r(rz)); ctrl.scale = (scale,) * 3
    for o in tops: o.parent = ctrl
    for o in new: link(o, c)
    arm = next((o for o in new if o.type == 'ARMATURE'), None)
    import re
    acts = {re.sub(r'\.\d{3}$', '', a.name): a for a in bpy.data.actions if a not in acts0}
    if arm and arm.animation_data: arm.animation_data.action = None
    return ctrl, arm, acts, [o for o in new if o.type == 'MESH']


def strip_root(act, bone="RigRoot_01", keep_z=True):
    a2 = act.copy(); a2.name = act.name + "_inplace"
    for l in a2.layers:
        for s in l.strips:
            for cb in s.channelbags:
                for fc in list(cb.fcurves):
                    if fc.data_path == f'pose.bones["{bone}"].location' and not (keep_z and fc.array_index == 2):
                        cb.fcurves.remove(fc)
    return a2


def nla(arm, items):
    """items: list of (action, start, end). Sequential strips, each repeated to fill [start,end)."""
    ad = arm.animation_data_create(); ad.action = None
    tr = ad.nla_tracks.new()
    for act, s, e in items:
        a0, a1 = act.frame_range
        st = tr.strips.new(act.name, int(s), act)
        st.action_frame_start, st.action_frame_end = a0, a1
        ln = a1 - a0
        st.repeat = max(0.01, (e - s) / ln) if ln > 0 else 1
        if ln == 0: st.action_frame_end = a0 + 1; st.repeat = (e - s)
        st.extrapolation = 'HOLD_FORWARD'; st.blend_type = 'REPLACE'
    return tr


def hide_range(objs, ranges, total=4000):
    """visible only within the union of ranges [(a,b),...]; keys hide_render + hide_viewport."""
    for o in objs:
        o.hide_render = True; o.hide_viewport = True
        o.keyframe_insert("hide_render", frame=0); o.keyframe_insert("hide_viewport", frame=0)
        for a, b in ranges:
            o.hide_render = False; o.hide_viewport = False
            o.keyframe_insert("hide_render", frame=a); o.keyframe_insert("hide_viewport", frame=a)
            o.hide_render = True; o.hide_viewport = True
            o.keyframe_insert("hide_render", frame=b + 1); o.keyframe_insert("hide_viewport", frame=b + 1)
        for fc in objcurves(o):
            if fc.data_path.startswith("hide_"):
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'


def text_obj(name, body, size, mat, loc, rot=(90, 0, 0), font=None, c=None, extrude=0.0, align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'
    cu.extrude = extrude
    if font: cu.font = bpy.data.fonts.load(font, check_existing=True)
    o = bpy.data.objects.new(name, cu); (c or bpy.context.scene.collection).objects.link(o)
    o.location = loc; o.rotation_euler = [r(a) for a in rot]; cu.materials.append(mat)
    return o


# ---------------------------------------------------------------- child (Auto-Rig-Pro export with constraints lost): rebuild an FK chain
def boy(name, c, scale=1.0):
    ctrl, arm, acts, meshes = rigged("boy", name, c, scale)
    bpy.context.view_layer.objects.active = arm
    for o in bpy.context.view_layer.objects: o.select_set(False)
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    E = arm.data.edit_bones
    def B(p): return next((b for b in E if b.name.startswith(p + "_") or b.name == p), None)
    mp = {}
    for s in ("l", "r"):
        mp.update({f"thigh_stretch.{s}": "c_root_master.x", f"thigh_twist.{s}": f"thigh_stretch.{s}",
                   f"leg_stretch.{s}": f"thigh_stretch.{s}", f"leg_twist.{s}": f"leg_stretch.{s}",
                   f"foot.{s}": f"leg_stretch.{s}", f"toes_01.{s}": f"foot.{s}",
                   f"shoulder.{s}": "c_spine_03.x", f"arm_stretch.{s}": f"shoulder.{s}", f"arm_twist.{s}": f"arm_stretch.{s}",
                   f"forearm_stretch.{s}": f"arm_stretch.{s}", f"forearm_twist.{s}": f"forearm_stretch.{s}",
                   f"hand.{s}": f"forearm_stretch.{s}"})
    mp["head_scale_fix.x"] = "neck.x"
    done = []
    for ch, pa in mp.items():
        b, p = B(ch), B(pa)
        if b and p: b.use_connect = False; b.parent = p; done.append(ch)
    # fingers and anything else hanging on c_traj near a hand: attach to the nearest hand
    traj = B("c_traj")
    hands = [B("hand.l"), B("hand.r")]
    for b in E:
        if b.parent == traj and b not in hands and any(k in b.name for k in ("thumb", "index", "middle", "ring", "pinky", "c_hand")):
            b.parent = min(hands, key=lambda h: (h.head - b.head).length)
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in arm.pose.bones: pb.rotation_mode = 'XYZ'
    print("BOY_REPARENT", len(done))
    return ctrl, arm


def bpose(arm, f, P):
    for n, v in P.items():
        pb = next(b for b in arm.pose.bones if b.name.startswith(n + "_") or b.name == n)
        pb.rotation_euler = [r(a) for a in v]; pb.keyframe_insert("rotation_euler", frame=f)


def baim(ctrl, arm, f, dirs, order=None):
    """Pose FK bones so each bone's Y axis points along a CHARACTER-space direction
    (ctrl local: -Y front, +X the character's left, +Z up). dirs: {bone_prefix: (x,y,z)}; parents first."""
    sc = bpy.context.scene; sc.frame_set(f)
    def PB(p): return next(b for b in arm.pose.bones if b.name.startswith(p + "_") or b.name == p)
    rot_c = ctrl.matrix_world.to_quaternion()
    arm_inv = arm.matrix_world.to_quaternion().inverted()
    for name, d in dirs.items():
        pb = PB(name)
        pb.rotation_mode = 'XYZ'
        dw = rot_c @ Vector(d).normalized()          # world
        da = arm_inv @ dw                              # armature space
        if pb.parent:
            M0m = pb.parent.matrix @ pb.parent.bone.matrix_local.inverted() @ pb.bone.matrix_local
        else:
            M0m = pb.bone.matrix_local
        M0 = M0m.to_quaternion()                       # armature-space orientation with identity basis
        y0 = M0 @ Vector((0, 1, 0))
        q = y0.rotation_difference(da)
        basis = M0.inverted() @ q @ M0
        pb.rotation_euler = basis.to_euler('XYZ')
        bpy.context.view_layer.update()
        pb.keyframe_insert("rotation_euler", frame=f)
