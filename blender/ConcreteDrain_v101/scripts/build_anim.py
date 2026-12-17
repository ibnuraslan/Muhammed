"""C22 story animation: characters, camera, FX keys. Called from build.py with its globals."""
import bpy, math, os, random
from mathutils import Vector, Matrix, Quaternion, Euler
import cast_pose as cp

R = math.radians


def fcurves_of(idblock):
    ad = idblock.animation_data
    if not ad or not ad.action:
        return []
    act = ad.action
    if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])):
        return list(act.fcurves)
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out


def set_interp(idblock, interp, frames=None, path_sub=None):
    for fc in fcurves_of(idblock):
        if path_sub and path_sub not in fc.data_path:
            continue
        for k in fc.keyframe_points:
            if frames is None or int(round(k.co[0])) in frames:
                k.interpolation = interp


def load_char(CH, name, col):
    path = os.path.join(CH, f"{name}_rig.blend")
    with bpy.data.libraries.load(path) as (fr, to):
        to.objects = [n for n in fr.objects if n.startswith(name + "_")]
    rig = body = None
    for o in to.objects:
        col.objects.link(o)
        if o.type == 'ARMATURE':
            rig = o
        else:
            body = o
    body.parent = rig
    for m in body.data.materials:
        b = m.node_tree.nodes.get("Principled BSDF")
        if b:
            for l in list(b.inputs["Metallic"].links):
                m.node_tree.links.remove(l)
            b.inputs["Metallic"].default_value = 0.0
            b.inputs["Specular IOR Level"].default_value = 0.4
            if name == "mia" and b.inputs["Roughness"].links:
                src = b.inputs["Roughness"].links[0].from_socket
                mx = m.node_tree.nodes.new("ShaderNodeMath")
                mx.operation = 'MAXIMUM'
                mx.inputs[1].default_value = 0.62
                m.node_tree.links.new(src, mx.inputs[0])
                m.node_tree.links.new(mx.outputs[0], b.inputs["Roughness"])
                b.inputs["Specular IOR Level"].default_value = 0.25
            if name == "mia" and b.inputs["Base Color"].links:
                nt = m.node_tree
                src = b.inputs["Base Color"].links[0].from_socket
                tc = nt.nodes.new("ShaderNodeTexCoord")
                sz = nt.nodes.new("ShaderNodeSeparateXYZ")
                nt.links.new(tc.outputs["Object"], sz.inputs[0])
                hs = nt.nodes.new("ShaderNodeSeparateColor")
                hs.mode = 'HSV'
                nt.links.new(src, hs.inputs[0])
                def mnode(op, a, bv=None, bsock=None):
                    n = nt.nodes.new("ShaderNodeMath"); n.operation = op
                    nt.links.new(a, n.inputs[0])
                    if bsock is not None: nt.links.new(bsock, n.inputs[1])
                    else: n.inputs[1].default_value = bv
                    return n.outputs[0]
                hi = mnode('GREATER_THAN', sz.outputs[2], 1.20)
                h1 = mnode('GREATER_THAN', hs.outputs[0], 0.45)
                h2 = mnode('LESS_THAN', hs.outputs[0], 0.80)
                lowsat = mnode('LESS_THAN', hs.outputs[1], 0.92)
                notwhite = mnode('LESS_THAN', hs.outputs[2], 0.97)
                mk = mnode('MULTIPLY', hi, bsock=h1)
                mk = mnode('MULTIPLY', mk, bsock=h2)
                mk = mnode('MULTIPLY', mk, bsock=lowsat)
                mk = mnode('MULTIPLY', mk, bsock=notwhite)
                dk = nt.nodes.new("ShaderNodeHueSaturation")
                dk.inputs["Hue"].default_value = 0.08 + 0.5
                dk.inputs["Saturation"].default_value = 0.35
                dk.inputs["Value"].default_value = 0.16
                nt.links.new(src, dk.inputs["Color"])
                mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'
                nt.links.new(mk, mx.inputs[0]); nt.links.new(src, mx.inputs[6]); nt.links.new(dk.outputs[0], mx.inputs[7])
                nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    return rig, body


def look_quat(loc, tgt, prev=None):
    d = Vector(tgt) - Vector(loc)
    q = d.to_track_quat('-Z', 'Y')
    if prev is not None and q.dot(prev) < 0:
        q.negate()
    return q


def run(G):
    sc = bpy.context.scene
    CH, C_CH, C_FX, C_SET = G["CH"], G["C_CH"], G["C_FX"], G["C_SET"]
    YC, F_END = G["YC"], G["F_END"]
    key_val, node_key, hide_key, visible_between = G["key_val"], G["node_key"], G["hide_key"], G["visible_between"]

    # ------------------------------------------------------------ characters
    mia, mia_body = load_char(CH, "mia", C_CH)
    leo, leo_body = load_char(CH, "leo", C_CH)
    adam, adam_body = load_char(CH, "adam", C_CH)
    bpy.context.view_layer.objects.active = adam_body
    dca = adam_body.modifiers.new("dec", 'DECIMATE'); dca.ratio = 0.45
    bpy.ops.object.modifier_move_to_index(modifier="dec", index=0)
    bpy.ops.object.modifier_apply(modifier="dec")
    for r in (mia, leo, adam):
        r.rotation_mode = 'XYZ'
        cp.reset(r)

    def place(rig, f, loc, yaw_deg, const=False):
        rig.location = loc
        rig.rotation_euler = (0, 0, R(yaw_deg))
        rig.keyframe_insert("location", frame=f)
        rig.keyframe_insert("rotation_euler", frame=f)

    def breathe(rig, f, amp=1.0, ph=0.0):
        cp.rot_world(rig, "chest", rig.matrix_world.to_3x3() @ Vector((1, 0, 0)), R(1.2 * amp * math.sin(f / 52.0 + ph)))

    # --- Mia S1: tipping the wheelbarrow at the drain (only real grip in the film)
    wbp, wbr = bpy.data.objects["wheelbarrow_pivot"], bpy.data.objects["wheelbarrow"]

    def tilt(f):
        # handles lift 0 -> 15 deg (f20-90), small pushes on each glug
        if f <= 20:
            return 0.0
        t = min(1.0, (f - 20) / 70.0)
        base = 15.0 * (0.5 - 0.5 * math.cos(math.pi * t))
        for g in (100, 160, 210):
            base += 2.0 * math.exp(-((f - g) / 9.0) ** 2)
        return base

    place(mia, 1, (0, 8.62, 0.15), 0)
    for f in range(1, 401, 3):
        th = tilt(f)
        wbp.rotation_euler = (R(th), 0, 0)
        wbp.keyframe_insert("rotation_euler", frame=f)
    wbp.location = (0, 6.95, 0.15)
    wbp.keyframe_insert("location", frame=1)
    bpy.context.view_layer.update()

    def grip(side, th):
        loc = Vector((0.22 * side, wbr.location.y + 0.75, 0.80))      # handle grip in pivot space
        Rm = Matrix.Rotation(R(th), 3, 'X')
        return Vector((0, 6.95, 0.15)) + Rm @ loc

    for f in list(range(1, 401, 3)) + [400]:
        sc.frame_set(f)
        cp.reset(mia)
        th = tilt(f)
        lift = th / 15.0
        mia.pose.bones["hips"].location = (0, 0, 0)
        cp.rot_world(mia, "spine", (1, 0, 0), R(10 + 4 * lift))
        cp.rot_world(mia, "chest", (1, 0, 0), R(4))
        cp.rot_world(mia, "head", (1, 0, 0), R(14))
        Rm = Matrix.Rotation(R(th), 3, 'X')
        for s, sd in (("L", 1), ("R", -1)):
            # hand rests ON the handle end, pointing along the bar (no finger curl on these meshes -> never around it)
            g = grip(sd, th) + Rm @ Vector((0, 0.06, 0.075))
            cp.arm(mia, s, g, pole_offset=(sd * 0.35, 0.25, -0.5), hand_dir=Rm @ Vector((0, -1.0, -0.12)))
        for s, sd in (("L", 1), ("R", -1)):
            ank = Vector((sd * 0.13, 8.62 + (0.12 if s == "L" else -0.05), 0.15 + 0.09))
            cp.leg(mia, s, ank, pole_offset=(0, -0.6, 0))
        cp.key(mia, f)

    sc.frame_set(130)
    lip = wbr.matrix_world @ Vector((0, -0.42, 0.47))
    cu = bpy.data.curves["pour"]
    pts = cu.splines[0].bezier_points
    pts[0].co = lip
    pts[1].co = lip.lerp(Vector((0, YC, 0.0)), 0.5) + Vector((0, -0.05, 0.05))
    pts[2].co = Vector((0, YC, -0.35))
    print("TRAY_LIP", tuple(round(x, 3) for x in lip))

    # --- S3: Mia satisfied beside the sealed drain (two slow nods). Teleport during S2 (interior cut).
    place(mia, 401, (0.95, 9.45, 0.15), -28)
    wbp.location = (2.25, 9.9, 0.15)
    wbp.rotation_euler = (0, 0, R(-62))
    wbp.keyframe_insert("location", frame=401)
    wbp.keyframe_insert("rotation_euler", frame=401)
    for f in range(401, 1891, 12):
        sc.frame_set(f)
        cp.reset(mia)
        breathe(mia, f)
        yaw = mia.matrix_world.to_3x3()
        # head: looks down at the dip (f560-700), then at the slab, nods at 760 and 820
        hd = 0.0
        turn = 0.0
        if 520 <= f < 720:
            turn, hd = 18, 16
        elif f >= 720:
            turn, hd = 4, 8
        for c in (775, 835):
            hd += 13 * math.exp(-((f - c) / 13.0) ** 2)
        cp.rot_world(mia, "head", (0, 0, 1), R(turn))
        cp.rot_world(mia, "neck", yaw @ Vector((1, 0, 0)), R(hd * 0.4))
        cp.rot_world(mia, "head", yaw @ Vector((1, 0, 0)), R(hd * 0.6))
        # hands on hips is a contact risk; relaxed arms, slightly away from the body
        for s, sd in (("L", 1), ("R", -1)):
            cp.rot_world(mia, "upperarm." + s, yaw @ Vector((0, 1, 0)), R(-sd * 4))
            cp.rot_world(mia, "forearm." + s, yaw @ Vector((1, 0, 0)), R(-10))
        cp.key(mia, f)

    # --- S8: Mia from behind facing Leo (teleport hidden by the swarm wipe)
    place(mia, 1891, (2.2, 9.2, 0.15), 180)
    place(leo, 1, (2.2, 10.75, 0.15), 0)
    for f in range(2425, 3061, 12):
        sc.frame_set(f)
        cp.reset(mia)
        breathe(mia, f, 1.0, 1.0)
        yaw = mia.matrix_world.to_3x3()
        cp.rot_world(mia, "head", yaw @ Vector((1, 0, 0)), R(6))
        for s, sd in (("L", 1), ("R", -1)):
            cp.rot_world(mia, "upperarm." + s, yaw @ Vector((0, 1, 0)), R(-sd * 4))
            cp.rot_world(mia, "forearm." + s, yaw @ Vector((1, 0, 0)), R(-12))
        cp.key(mia, f)
    set_interp(mia, 'CONSTANT', path_sub="location")
    set_interp(mia, 'CONSTANT', path_sub="rotation_euler")

    # --- Leo, county code officer: holds the clipboard, then extends it toward her (f2470-2510)
    clip = bpy.data.objects["clipboard"]
    for f in range(2425, 3061, 6):
        sc.frame_set(f)
        cp.reset(leo)
        breathe(leo, f, 1.0, 2.0)
        yaw = leo.matrix_world.to_3x3()
        t = min(1.0, max(0.0, (f - 2465) / 45.0))
        t = 0.5 - 0.5 * math.cos(math.pi * t)
        sh = cp.head_w(leo, "upperarm.R")
        fwd = yaw @ Vector((0, -1, 0))
        side = yaw @ Vector((-1, 0, 0))
        low = sh + fwd * 0.30 + side * 0.10 + Vector((0, 0, -0.42))
        high = sh + fwd * 0.50 + side * 0.02 + Vector((0, 0, -0.22))
        tgt = low.lerp(high, t)
        cp.arm(leo, "R", tgt, pole_offset=tuple(side * 0.4 + Vector((0, 0, -0.5)) - fwd * 0.2), hand_dir=fwd * 0.9 + Vector((0, 0, -0.25)))
        cp.rot_world(leo, "head", yaw @ Vector((1, 0, 0)), R(-4 + 3 * t))
        cp.rot_world(leo, "upperarm.L", yaw @ Vector((0, 1, 0)), R(4))
        cp.rot_world(leo, "forearm.L", yaw @ Vector((1, 0, 0)), R(-12))
        cp.key(leo, f)
    # clipboard in Leo's right hand: board face toward Mia/camera (+Y), text upright
    sc.frame_set(2520)
    hb = leo.pose.bones["hand.R"]
    Mh = leo.matrix_world @ hb.matrix
    palm = Mh @ Vector((0, hb.length * 0.55, 0))
    bb = [Vector(c) for c in clip.bound_box]
    dims = Vector((max(c.x for c in bb) - min(c.x for c in bb), max(c.y for c in bb) - min(c.y for c in bb), max(c.z for c in bb) - min(c.z for c in bb)))
    print("CLIPBOARD_DIMS", tuple(round(x, 3) for x in dims))
    # the board lies in its local XY plane (thin Z), top edge +Y. World: local X->-X, Y->+Z, Z->+Y (faces Mia/camera)
    Rcols = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0))).transposed()
    Rw = Matrix.Rotation(R(-12), 3, 'X') @ Rcols
    W = Matrix.Translation(palm + Vector((0.0, -0.03, 0.12))) @ Rw.to_4x4()
    clip.parent = leo
    clip.parent_type = 'BONE'
    clip.parent_bone = "hand.R"
    bpy.context.view_layer.update()
    clip.matrix_world = W
    bpy.context.view_layer.update()
    zt = max(c.z for c in bb) + 0.003
    for t in G["NOTE"]:
        t.parent = clip
        t.location = (0, t.location.z * (dims.y / 0.32) + dims.y * 0.02, zt)
        t.scale = (0.72 * dims.x / 0.23,) * 3
    sc.frame_set(2600)
    CP = clip.matrix_world.translation.copy()
    print('CLIP_AT', tuple(round(x, 3) for x in CP))
    visible_between(leo, 2425, F_END)
    visible_between(clip, 2425, F_END)

    # --- Adam wading in the street (S7), shin-deep: water hides the feet
    def walk(rig, f0, f1, p0, p1, yaw_deg, period=40, stride=0.55, lift=0.22):
        tot = f1 - f0
        d = (Vector(p1) - Vector(p0))
        fwd = d.normalized()
        side = Vector((fwd.y, -fwd.x, 0))   # right-hand side
        rig.rotation_euler = (0, 0, R(yaw_deg))
        rig.keyframe_insert("rotation_euler", frame=f0)
        for f in range(f0, f1 + 1, 2):
            sc.frame_set(f)
            u = (f - f0) / tot
            base = Vector(p0) + d * u
            ph = (f - f0) / period * 2 * math.pi
            rig.location = base + Vector((0, 0, -0.025 * abs(math.cos(ph))))
            rig.keyframe_insert("location", frame=f)
            bpy.context.view_layer.update()
            cp.reset(rig)
            yaw = rig.matrix_world.to_3x3()
            cp.rot_world(rig, "spine", yaw @ Vector((1, 0, 0)), R(6))
            cp.rot_world(rig, "hips", (0, 0, 1), R(5 * math.sin(ph)))
            for s, sd, off in (("L", -1, 0.0), ("R", 1, math.pi)):
                p = ph + off
                fx = math.sin(p) * stride * 0.5
                up = max(0.0, math.cos(p)) * lift
                hip = cp.head_w(rig, "thigh." + s)
                ank = Vector((hip.x, hip.y, 0)) + fwd * fx + Vector((0, 0, 0.09 + up))
                ank.z = max(ank.z, 0.09)
                cp.leg(rig, s, ank, pole_offset=tuple(fwd * 0.6))
                sh = cp.head_w(rig, "upperarm." + s)
                hand = sh + Vector((0, 0, -0.52)) - fwd * math.sin(p) * 0.16 + (side * sd) * 0.13 + fwd * 0.05
                cp.arm(rig, s, hand, pole_offset=tuple(-fwd * 0.4 + Vector((0, 0, -0.3)) + side * sd * 0.2))
            cp.key(rig, f)

    walk(adam, 1891, 2431, (-7.6, 3.4, 0.0), (-3.7, 2.9, 0.0), 82)
    visible_between(adam, 1891, 2431)

    # ------------------------------------------------------------ FX keys
    # flow ribbons scroll; her pipe never flows. Red ring pulses at 1450.
    FM = G["FLOW_MAP"]
    for f, x in [(1, 0.0), (F_END, -120.0)]:
        FM.inputs["Location"].default_value = (x, 0, 0)
        FM.inputs["Location"].keyframe_insert("default_value", frame=f)
    set_interp(bpy.data.materials["flow_ribbon"].node_tree, 'LINEAR')
    set_interp(bpy.data.materials["concrete_pour_flow"].node_tree, 'LINEAR')
    for o in G["flows"]:
        visible_between(o, 990, 1890)
    red = bpy.data.materials["plug_glow"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    node_key(red, [(1, 0.0), (1440, 0.0), (1455, 9.0), (1475, 2.0), (1490, 9.0), (1510, 3.5), (1890, 3.5), (1891, 0.0)])
    set_interp(bpy.data.materials["plug_glow"].node_tree, 'CONSTANT', frames={1890})
    visible_between(bpy.data.objects["plug_glow_ring"], 1000, 1890)

    # tray concrete empties during the pour; mouth fills
    tf = bpy.data.objects["tray_concrete"]
    key_val(tf, "location", [(1, (0, -0.15, 0.45)), (90, (0, -0.15, 0.45)), (395, (0, -0.15, 0.28))])
    visible_between(tf, 1, 400)

    # rain: on from 1640 to 2150 (sun-shower); the sky deepens a little
    RO = G["RAIN_ON"]
    node_key(RO, [(1, 0.0), (1640, 0.0), (1680, 1.0), (2110, 1.0), (2160, 0.0)])
    RM = G["RAIN_MAP"]
    for f, y in [(1600, 0.0), (2200, -260.0)]:
        RM.inputs["Location"].default_value = (0, y, 0)
        RM.inputs["Location"].keyframe_insert("default_value", frame=f)
    set_interp(bpy.data.materials["rain_streaks"].node_tree, 'LINEAR', path_sub="Location")
    sky = G["SKY_DEEP"].inputs["From Max"]
    node_key(sky, [(1, 0.75), (1620, 0.75), (1700, 0.45), (2100, 0.45), (2250, 0.75)])
    import bmesh
    # rain = falling drop streaks: dupliverts on two tall point clouds that fall at ~9 m/s (keyed, no sim)
    dm = bpy.data.meshes.new("raindrop")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.0035, radius2=0.0035, depth=0.32)
    bm.to_mesh(dm)
    bm.free()
    mdrop = bpy.data.materials.new("raindrop")
    mdrop.use_nodes = True
    pb = mdrop.node_tree.nodes["Principled BSDF"]
    pb.inputs["Base Color"].default_value = (0.85, 0.95, 1.0, 1)
    pb.inputs["Emission Color"].default_value = (0.85, 0.95, 1.0, 1)
    pb.inputs["Emission Strength"].default_value = 1.6
    pb.inputs["Roughness"].default_value = 0.1
    dm.materials.append(mdrop)
    random.seed(7)
    for nm, (xa, xb, ya, yb), (v0, v1), n in [("rain_back", (-11, 8, 6.3, 15), (1640, 2160), 9000),
                                             ("rain_front", (-11, 3, -4, 6.3), (1891, 2160), 7000)]:
        pts = [(random.uniform(xa, xb), random.uniform(ya, yb), random.uniform(0, 84)) for _ in range(n)]
        me = bpy.data.meshes.new(nm)
        me.from_pydata(pts, [], [])
        cl = bpy.data.objects.new(nm, me)
        C_FX.objects.link(cl)
        cl.instance_type = 'VERTS'
        cl.show_instancer_for_render = False
        dob = bpy.data.objects.new(nm + "_drop", dm)
        C_FX.objects.link(dob)
        dob.parent = cl
        dob.rotation_euler = (0, R(4), 0)
        dob.visible_shadow = False
        for f, z in [(v0 - 1, 0.0), (v1 + 1, -9.0 * (v1 - v0 + 2) / 60.0)]:
            cl.location = (0, 0, z)
            cl.keyframe_insert("location", frame=f)
        set_interp(cl, 'LINEAR')
        visible_between(cl, v0, v1)

    # water column in her shaft above the plug, then the overflow and the lake
    wc = bpy.data.objects["shaft_rain_water"]
    key_val(wc, "scale", [(1, (1, 1, 0.01)), (1700, (1, 1, 0.01)), (1830, (1, 1, 0.47))])
    visible_between(wc, 1700, 1890)
    flood = bpy.data.objects["flood_water"]
    fb = flood.copy()
    fb.data = flood.data.copy()
    fb.name = "flood_water_back"
    C_FX.objects.link(fb)
    G["bisect"](fb, True)
    fb.modifiers["ripple"].strength = 0.02
    key_val(fb, "location", [(1, (0, 0, -0.08)), (1800, (0, 0, -0.08)), (1890, (0, 0, 0.06))])
    visible_between(fb, 1790, 1890)
    key_val(flood, "location", [(1891, (0, 0, 0.08)), (2120, (0, 0, 0.30)), (F_END, (0, 0, 0.31))])
    visible_between(flood, 1891, F_END)
    rip = bpy.data.objects["ripple_ctl"]
    key_val(rip, "location", [(1, (0, 0, 0)), (F_END, (3.0, 2.0, 1.5))])
    set_interp(rip, 'LINEAR')

    # swarm: rises from the standing water by the lawn, thickens, rushes the lens (wipe into S8), disperses
    sw = bpy.data.objects["mosquito_swarm"]
    key_val(sw, "location", [(2170, (-3.0, 9.7, 0.32)), (2300, (-3.0, 9.5, 0.95)), (2380, (-2.7, 8.3, 0.85)), (2430, (-2.45, 6.6, 0.62))])
    key_val(sw, "scale", [(2170, (0.15, 0.15, 0.1)), (2300, (0.9, 0.9, 0.7)), (2380, (1.0, 1.0, 0.8)), (2430, (0.7, 0.7, 0.7))])
    # S8 side of the wipe: the cloud sits in front of the S8 lens and blows away to the right
    key_val(sw, "location", [(2431, (2.65, 8.45, 1.6)), (2470, (6.0, 9.6, 2.8))])
    key_val(sw, "scale", [(2431, (0.6, 0.6, 0.6)), (2470, (1.8, 1.8, 1.4))])
    set_interp(sw, 'CONSTANT', frames={2430})
    visible_between(sw, 2170, 2470)
    for o in sw.children_recursive:
        pass

    # counter digits roll (S8)
    rolls = [2653, 2700, 2740, 2775, 2805, 2830, 2855]
    for i, o in enumerate(G["CNT"]):
        f0 = rolls[i]
        f1 = rolls[i + 1] - 1 if i + 1 < len(rolls) else F_END
        visible_between(o, f0, f1)
    croot = bpy.data.objects["counter"]
    visible_between(bpy.data.objects["counter_perday"], 2653, F_END)
    visible_between(bpy.data.objects["logo_end"], 2653, F_END)
    key_val(croot, "scale", [(2653, (0.6, 0.6, 0.6)), (2668, (1.0, 1.0, 1.0))])

    # wheelbarrow at the end: back beside the drain, logo side to the lens (loop frame)
    wbp.location = (1.35, 7.55, 0.15)
    wbp.rotation_euler = (0, 0, R(-12))
    wbp.keyframe_insert("location", frame=2431)
    wbp.keyframe_insert("rotation_euler", frame=2431)
    set_interp(G['SLAB_ROOT'], 'CONSTANT', frames={1890})
    for fc in fcurves_of(wbp):
        for k in fc.keyframe_points:
            if int(k.co[0]) in (241 - 3, 240, 2425):
                pass
    # make the teleports hard: constant before each teleport key
    for fc in fcurves_of(wbp):
        pts = list(fc.keyframe_points)
        for a, b in zip(pts, pts[1:]):
            if int(b.co[0]) in (401, 2431):
                a.interpolation = 'CONSTANT'

    # logo decal on the tray front
    lg = bpy.data.objects["logo_wheelbarrow"]
    lg.parent = wbr
    lg.location = (0.0, -0.70, 0.43)       # sloped front panel of the tray, above the wheels (faces the S1 lens)
    lg.rotation_euler = (R(60), 0, 0)
    lg.scale = (0.40, 0.40 / 2.34, 1)

    # S2 interior: camera falls down the shaft, the concrete front chases and fills the bore
    S2X = G["S2X"]
    fr = bpy.data.objects["s2_concrete_front"]
    key_val(fr, "location", [(241, (S2X, 0, 0.55)), (300, (S2X, 0, -0.15)), (380, (S2X, 0, -2.25)), (430, (S2X, 0, -3.35)), (456, (S2X, 0, -3.6))])
    fill = bpy.data.objects["s2_fill"]
    key_val(fill, "location", [(241, (S2X, 0.1, -1.3)), (430, (S2X, 0.1, -4.35)), (456, (S2X, 0.1, -4.5))])

    # S1 fill: soft area light from the lens side so the barrow, Mia and the pour read bright on the opening frames
    fl = bpy.data.lights.new("S1_fill", 'AREA')
    fl.energy = 380
    fl.size = 3.0
    fl.color = (1.0, 0.97, 0.92)
    flo = bpy.data.objects.new("S1_fill", fl)
    C_SET.objects.link(flo)
    flo.location = (1.4, 5.2, 3.4)
    flo.rotation_mode = 'QUATERNION'
    flo.rotation_quaternion = (Vector((0.0, 8.0, 1.1)) - flo.location).to_track_quat('-Z', 'Y')
    visible_between(flo, 1, 400)

    # ------------------------------------------------------------ camera
    cam_d = bpy.data.cameras.new("CAM")
    cam_d.sensor_fit = 'AUTO'
    cam_d.clip_start = 0.02
    cam_d.dof.use_dof = False
    cam = bpy.data.objects.new("CAM", cam_d)
    C_SET.objects.link(cam)
    sc.camera = cam
    cam.rotation_mode = 'QUATERNION'
    K = [
        # S1 pour, low in the gutter (hard cut at 241)
        (1, (0.95, 4.75, 0.85), (0.0, 7.45, 0.78), 26), (120, (0.78, 4.95, 0.75), (0.0, 7.3, 0.65), 26),
        (240, (0.55, 5.2, 0.62), (0.0, 7.0, 0.45), 26),
        # S1 continues (client review): push down into the drain mouth while the concrete pools and seals it
        # S2 inside the shaft looking up
        # S2 (client review): no pipe interior; the street grate from above while the concrete rises in it and seals it
        (320, (0.42, 5.35, 0.62), (0.0, 6.4, 0.12), 26), (400, (0.22, 5.62, 0.95), (0.0, 6.2, 0.0), 24),
        # S3 above the sealed mouth -> the dip -> Mia nods
        (457, (0.25, 5.55, 1.25), (0.0, 6.25, 0.0), 24), (560, (-0.55, 7.35, 1.15), (-1.6, 9.05, 0.1), 24),
        (660, (-2.25, 7.75, 0.9), (-1.6, 9.1, 0.12), 24), (740, (-0.65, 7.05, 1.45), (0.9, 9.45, 1.25), 35),
        (937, (-0.35, 7.40, 1.48), (0.9, 9.45, 1.28), 35),
        # S4 rise + look down at the street front as the slab sinks, then drop in front of the cut face
        (1000, (0.6, 0.8, 4.2), (0.2, 7.2, -0.4), 24), (1080, (0.7, 0.4, 1.0), (0.1, 6.15, -0.9), 24),
        (1250, (0.75, 1.55, -0.75), (0.1, 6.15, -0.95), 24),
        # S5 pan along the section: inlets feed the main pipe, which pours into the pond; back to her plug as it glows red
        (1330, (3.0, -1.5, -0.8), (6.0, 6.15, -1.2), 18), (1410, (8.5, -1.8, -0.6), (12.5, 6.15, -1.4), 18),
        (1480, (4.0, -2.4, -0.7), (0.6, 6.15, -1.0), 18), (1560, (2.4, -1.0, -0.7), (0.2, 6.15, -0.9), 20),
        (1660, (0.8, 1.6, -0.55), (0.0, 6.15, -0.55), 24),
        # S6 rain: ride up the cut face with the rising water to the curb
        (1760, (0.75, 2.2, -0.5), (0.0, 6.15, -0.4), 24), (1890, (0.6, 2.8, 0.65), (0.0, 7.2, 0.0), 24),
        # S7 street lake, Adam wades; then low over the standing water, swarm rushes the lens
        (1891, (-0.4, 0.2, 1.55), (-6.0, 4.0, 0.45), 28), (2140, (-0.8, 0.6, 1.4), (-4.6, 3.5, 0.55), 28),
        (2200, (-2.45, 6.35, 0.62), (-3.0, 9.6, 0.45), 24), (2430, (-2.45, 6.55, 0.62), (-3.0, 9.6, 0.55), 24),
        # S8 over Mia's shoulder -> push to the notice -> whip to the counter -> crane down to the loop frame
        (2431, (2.75, 7.7, 1.62), (2.25, 10.8, 1.35), 35), (2540, (2.72, 7.85, 1.6), (2.25, 10.8, 1.33), 35),
        # push-in from BESIDE Mia (never through her hair), whip arcs in front of her and clear of Leo to the counter
        (2630, tuple(CP + Vector((0.76, -0.70, 0.10))), tuple(CP), 35), (2653, tuple(CP + Vector((0.78, -0.68, 0.10))), tuple(CP), 35),
        (2668, (2.0, 9.9, 1.95), (-1.5, 16.0, 2.3), 35), (2760, (1.0, 9.0, 1.9), (-1.5, 16.0, 2.2), 30),
        (2917, (0.9, 7.6, 1.5), (-1.2, 15.0, 2.0), 28), (3000, (0.9, 5.4, 0.75), (-0.5, 10.5, 1.3), 20),
        (3060, (0.7, 4.7, 0.55), (-0.3, 9.5, 1.25), 18),
    ]
    prev = None
    for f, loc, tgt, lens in K:
        cam.location = loc
        q = look_quat(loc, tgt, prev)
        prev = q
        cam.rotation_quaternion = q
        cam_d.lens = lens
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        cam_d.keyframe_insert("lens", frame=f)
    # swarm rush: keep every mosquito > 0.6 m from the lens (no body interiors / black discs at the wipe)
    for f, c in [(2370, 0.02), (2395, 0.33), (2430, 0.33), (2431, 0.02)]:
        cam_d.clip_start = c
        cam_d.keyframe_insert("clip_start", frame=f)
    cuts = {1890, 2430}
    for idb in (cam, cam_d):
        for fc in fcurves_of(idb):
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT' if int(round(k.co[0])) in cuts else 'BEZIER'
                k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
    # S2 set + fill only during S2
    for o in bpy.data.collections["S2_PIPE_INTERIOR"].all_objects:
        pass
    s2objs = [o for o in bpy.data.collections["S2_PIPE_INTERIOR"].objects if o.parent is None]
    for o in s2objs:
        visible_between(o, 241, 456)
    sc.frame_set(1)
    print("ANIM_DONE")
