"""VEYR seq01 — animated Lower City shots 030-100 on the procedural lower_market set.

    blender -b -P 07_Animation/seq01_lower.py -- <shot> [--test] [--frames a-b] [--pct N] [--samples N]

Opens 03_Sets/lower_market.blend (build it first: blender -b -P 03_Sets/lower_market.py), replaces the static mid-stride
extras with walking ones (procedural walk, real foot plants), adds idle motion to the posed extras, loads the hero rigs
(Mara, Elias, Baker, Butcher) and keys their acting from the shot list, drifts fog/steam/smoke, makes it rain, keys the
camera move, then renders the shot on twos (every 2nd frame) to review/film/frames/<shot>/f_####.png.
"""
import os, sys, math, random, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
from mathutils import Vector, Matrix, Euler
import anim_lib as A

R = math.radians
FILM = A.FILM
LM = os.path.join(FILM, "03_Sets", "lower_market.blend")
OUTF = os.path.join(FILM, "review", "film", "frames")
SW = 5.0; COUNTER_Z = 1.02
FPS = 24
SHOT_SEC = {"030": 6, "040": 5, "050": 6, "060": 3, "070": 3.5, "080": 3.5, "090": 3.5, "100": 3.5}
DLG = os.path.join(FILM, "05_Audio", "dialogue")
rnd = random.Random(3)


def W(side, u, v, z):
    return Vector((side * (SW - v), u, z))


def nframes(shot):
    return int(round(SHOT_SEC[shot] * FPS))


def frames(shot):
    return range(1, nframes(shot) + 1, A.STEP)


def T(f):
    return (f - 1) / FPS


# ------------------------------------------------------------------ scene prep
def open_set():
    bpy.ops.wm.open_mainfile(filepath=LM)
    sc = bpy.context.scene
    return sc


def render_setup(sc, shot, samples=8, pct=100):
    sc.render.fps = FPS
    sc.frame_start = 1; sc.frame_end = nframes(shot); sc.frame_step = A.STEP
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.render.resolution_percentage = pct
    e = sc.eevee
    e.taa_render_samples = samples
    try: e.volumetric_samples = 24
    except Exception: pass
    try: e.shadow_pool_size = "1024"
    except Exception: pass
    try: e.use_motion_blur = False
    except Exception: pass
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGB"
    d = os.path.join(OUTF, shot); os.makedirs(d, exist_ok=True)
    sc.render.filepath = os.path.join(d, "f_")
    sc.render.use_overwrite = True


def coll(name):
    c = bpy.data.collections.get(name)
    if c: return c
    c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); return c


def cap_textures(mx):
    for img in bpy.data.images:
        try:
            if img.size[0] > mx or img.size[1] > mx:
                f = mx / max(img.size); img.scale(max(1, int(img.size[0] * f)), max(1, int(img.size[1] * f)))
        except Exception as ex:
            print("img", img.name, ex)


def desaturate(mat, sat=0.4, val=0.8):
    if not mat or not mat.use_nodes or mat.get("_desat"): return
    nt = mat.node_tree
    for n in list(nt.nodes):
        if n.type == "TEX_IMAGE":
            for lk in list(n.outputs["Color"].links):
                hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = sat; hs.inputs["Value"].default_value = val
                ts = lk.to_socket; nt.links.new(n.outputs["Color"], hs.inputs["Color"]); nt.links.new(hs.outputs[0], ts)
    mat["_desat"] = 1


def camera(name, lens, loc, look, fstop=None, focus=None):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_start = 0.02; cd.clip_end = 3000
    o = bpy.data.objects.new(name, cd); bpy.context.scene.collection.objects.link(o)
    o.location = loc; A.look_at(o, look)
    if fstop:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = focus or (Vector(look) - Vector(loc)).length
    bpy.context.scene.camera = o
    return o


def key_cam(cam, f, loc, look, focus=None, lens=None):
    cam.location = loc; A.look_at(cam, look)
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    if focus is not None:
        cam.data.dof.focus_distance = focus; cam.data.dof.keyframe_insert("focus_distance", frame=f)
    if lens is not None:
        cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=f)


def light(name, kind, loc, en, col, size=0.3, target=None, shadow=False, spec=1.0):
    d = bpy.data.lights.new(name, kind); d.energy = en; d.color = col; d.use_shadow = shadow
    if kind == "AREA": d.size = size
    elif kind in ("POINT", "SPOT"): d.shadow_soft_size = size
    try: d.specular_factor = spec
    except Exception: pass
    o = bpy.data.objects.new(name, d); coll("ShotLights").objects.link(o); o.location = loc
    if target is not None: A.look_at(o, target)
    return o


# ------------------------------------------------------------------ crowd
class Crowd:
    """low-poly walking extras: one source per cast member, many rigs sharing a pre-decimated mesh"""

    def __init__(self, names=("crowd_a", "crowd_c", "crowd_d", "pedestrian"), ratio=0.22):
        self.src = {}
        self.C = coll("AnimCrowd"); self.Csrc = coll("AnimCrowdSrc")
        for nm in names:
            rig, mesh = A.load_hero(nm, self.Csrc, tag=f"src_{nm}")
            for sl in mesh.material_slots: desaturate(sl.material, 0.35, 0.78)
            bpy.context.view_layer.update()
            arm = [m for m in mesh.modifiers if m.type == "ARMATURE"]
            for m in arm: m.show_viewport = False; m.show_render = False
            if mesh.data.shape_keys:
                mesh.shape_key_clear() if hasattr(mesh, "shape_key_clear") else None
            d = mesh.modifiers.new("lp", "DECIMATE"); d.ratio = ratio
            dg = bpy.context.evaluated_depsgraph_get()
            me = bpy.data.meshes.new_from_object(mesh.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
            mesh.modifiers.remove(d)
            for m in arm: m.show_viewport = True; m.show_render = True
            me.name = f"lp_{nm}"
            self.src[nm] = (rig, mesh, me)
        lc = bpy.context.view_layer.layer_collection.children.get("AnimCrowdSrc")
        if lc: lc.exclude = True
        self.n = 0

    def make(self, nm, loc, heading, scale=1.0):
        rig, mesh, me = self.src[nm]
        self.n += 1
        r2 = rig.copy(); r2.data = rig.data; self.C.objects.link(r2); r2.name = f"W{self.n:02d}_{nm}_rig"
        m2 = bpy.data.objects.new(f"W{self.n:02d}_{nm}", me); self.C.objects.link(m2)
        m2.parent = r2; m2.matrix_parent_inverse = mesh.matrix_parent_inverse.copy()
        md = m2.modifiers.new("arm", "ARMATURE"); md.object = r2
        r2.animation_data_clear(); r2.animation_data_create()
        r2.location = loc; r2.rotation_euler = (0, 0, heading); r2.scale = (scale, scale, scale)
        R_ = A.Rig(r2, mesh)
        return R_, m2

    def walker(self, nm, loc, heading, frs, speed=1.1, phase=None, tired=0.3, carry=False, scale=1.0, stop=None, look=0.0):
        R_, m2 = self.make(nm, loc, heading, scale)
        phase = rnd.random() if phase is None else phase
        sack = None
        if carry:
            sack = carry_sack(R_)
        for f in frs:
            t = T(f)
            if stop is not None and t > stop:
                P, x = A.walk_pose(R_, stop, speed=speed, phase=phase, tired=tired, carry=("L", "R") if carry else None)
                P2 = A.stand_pose(R_, t, tired=tired); P2["@root"] = Vector((x, 0, P2["@root"].z))
                for s in "LR":
                    hip = R_.hipj[s] + P2["@root"]; ank = R_.ankle[s] + Vector((x, 0, 0))
                    P2.update(R_.leg_dirs(s, hip, ank))
                P = P2
            else:
                P, x = A.walk_pose(R_, t, speed=speed, phase=phase, tired=tired, carry=("L", "R") if carry else None, look=look)
            if carry:
                for s in "LR":
                    P[f"upper_arm.{s}"] = (0.25, 0.12 * A.sg(s), -1); P[f"forearm.{s}"] = (1, -0.35 * A.sg(s), 0.55)
                    P[f"hand.{s}"] = (0.6, -0.5 * A.sg(s), 0.3)
            R_.key(P, f)
        R_.finish()
        return R_


def carry_sack(R_):
    me = bpy.data.meshes.get("CarrySackMesh")
    if me is None:
        import bmesh
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=7, radius=0.2)
        me = bpy.data.meshes.new("CarrySackMesh"); bm.to_mesh(me); bm.free()
        mat = bpy.data.materials.get("Burlap")
        if mat: me.materials.append(mat)
        for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new("Sack_" + R_.ob.name, me); coll("AnimCrowd").objects.link(o)
    o.parent = R_.ob; o.parent_type = "BONE"; o.parent_bone = "chest"
    h = R_.H
    o.scale = (1.0 * h / 1.7, 0.95 * h / 1.7, 0.8 * h / 1.7)
    # bone-parent offset is from the bone tail; place the sack in front of the chest
    o.location = (0.0, -R_.len["chest"] * 0.6, 0.2 * h / 1.7)
    return o


def static_instances():
    out = []
    for o in bpy.data.objects:
        if o.instance_type == "COLLECTION" and o.instance_collection and o.name.startswith("X_"):
            pose = o.instance_collection.name.rsplit("_", 1)[-1]
            nm = o.instance_collection.name.rsplit("_", 1)[0].lower()
            out.append((o, nm, pose))
    return out


def in_view(cam, p, margin=0.15, maxd=80):
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    co = world_to_camera_view(sc, cam, Vector(p))
    return co.z > 0 and co.z < maxd and -margin < co.x < 1 + margin and -margin < co.y < 1 + margin


def replace_static_walkers(crowd, cams, frs, maxd=70, maxn=26, exclude=()):
    """every frozen mid-stride extra seen by the shot camera(s) becomes a walking extra on the same line"""
    sacks = [o for o in bpy.data.objects if o.name.startswith("CarrySack")]
    n = 0
    for (o, nm, pose) in static_instances():
        if pose not in ("walk", "carry"): continue
        p = o.location.copy()
        seen = any(in_view(c, p + Vector((0, 0, 1.0)), 0.3, maxd) for c in cams)
        if not seen or any((p.xy - Vector(e).xy).length < 1.2 for e in exclude):
            continue
        o.hide_render = True; o.hide_viewport = True
        for s_ in sacks:
            if (s_.location.xy - p.xy).length < 0.6: s_.hide_render = True
        if n >= maxn: continue
        if nm not in crowd.src: nm = rnd.choice(list(crowd.src))
        hd = o.rotation_euler.z
        # start half a shot behind so they pass through their placed spot mid-shot
        sp = rnd.uniform(0.95, 1.25)
        back = sp * len(frs) * A.STEP / FPS * 0.5
        start = p - Vector((math.cos(hd), math.sin(hd), 0)) * back
        crowd.walker(nm, start, hd, frs, speed=sp, tired=rnd.uniform(0.2, 0.5), carry=(pose == "carry"), scale=o.scale.x)
        n += 1
    print("walkers", n)


def animate_idle_extras(frs):
    """subtle breathing / weight shifts / gestures on the posed-extra variant rigs (shared by their instances)"""
    for c in bpy.data.collections:
        if not c.name.split("_")[-1] in ("huddle", "stand", "haggle", "sit", "beg"): continue
        for o in c.objects:
            if o.type != "ARMATURE": continue
            pose = c.name.split("_")[-1]
            base = {pb.name: pb.matrix_basis.copy() for pb in o.pose.bones}
            ph = rnd.random() * 6
            for f in frs:
                t = T(f) + ph
                rots = {"chest": ("X", 1.5 * math.sin(t * 2 * math.pi / 3.4)), "head": ("Z", 6 * math.sin(t * 2 * math.pi / 5.1))}
                if pose == "haggle":
                    rots["forearm.R"] = ("X", 18 * math.sin(t * 2 * math.pi / 1.3))
                    rots["upper_arm.R"] = ("Z", 10 * math.sin(t * 2 * math.pi / 2.6))
                    rots["head"] = ("Z", 10 * math.sin(t * 2 * math.pi / 1.9))
                for bn, (ax, deg) in rots.items():
                    pb = o.pose.bones.get(bn)
                    if not pb: continue
                    pb.rotation_mode = "QUATERNION"
                    pb.matrix_basis = base[bn] @ Matrix.Rotation(R(deg), 4, ax)
                    pb.keyframe_insert("rotation_quaternion", frame=f)
            A.set_constant(o)


def atmosphere(shot):
    n = nframes(shot)
    A.animate_volumes((1, n), wind=(0.03, 0.0, 0.02))
    A.animate_rain(("Rain",), (1, n), drop=0.8, wrap=3.2)


# ------------------------------------------------------------------ heroes
def hero(name, tex=2048, sat=None):
    C = coll("Heroes")
    rig, mesh = A.load_hero(name, C)
    if sat:
        for sl in mesh.material_slots: desaturate(sl.material, sat[0], sat[1])
    cap_textures(tex)
    return A.Rig(rig, mesh)


def place(R_, loc, heading_deg):
    R_.ob.location = loc; R_.ob.rotation_euler = (0, 0, R(heading_deg))
    bpy.context.view_layer.update()


def to_local(R_, p):
    """world point -> armature space of the rig"""
    return R_.ob.matrix_world.inverted() @ Vector(p)


def face_mix(*dicts):
    out = {}
    for d in dicts:
        for k, v in d.items(): out[k] = max(out.get(k, 0.0), v)
    return out


def blink_face(t, times, extra=None):
    b = A.blinks(t, times)
    d = {"blink_L": b, "blink_R": b}
    if extra: d.update({k: v for k, v in extra.items() if k not in d})
    return d


def lipsync(env, t, start):
    j = A.jaw_at(env, t, FPS, start)
    return {"jaw_open": 0.75 * j, "mouth_wide": 0.25 * j, "mouth_O": 0.2 * max(0, j - 0.5)}


def hide_near(p, r, prefixes=("X_",)):
    for o in bpy.data.objects:
        if any(o.name.startswith(x) for x in prefixes) and (o.location.xy - Vector(p).xy).length < r:
            o.hide_render = True; o.hide_viewport = True


# ================================================================== shots
def shot_030(sc, test):
    """WS locked through the foundry gate bars: the grey tide of workers pours out; Mara among them stops, scans."""
    frs = frames("030")
    cam = bpy.data.objects["CAM_030"]; sc.camera = cam
    crowd = Crowd()
    replace_static_walkers(crowd, [cam], frs, maxd=60)
    # the tide: workers pouring out through the gate (just past the bars), walking away up the street
    for k in range(22):
        x = rnd.uniform(-3.0, 3.0); y = rnd.uniform(-4.0, 9.0)
        hd = R(90 + rnd.uniform(-12, 12))
        if abs(x - 0.4) < 0.75: continue          # keep a lane around Mara so she reads in the tide
        crowd.walker(rnd.choice(list(crowd.src)), (x, y - 3.5, 0), hd, frs, speed=rnd.uniform(1.0, 1.35),
                     tired=rnd.uniform(0.35, 0.6), carry=rnd.random() < 0.25)
    mara = hero("mara", 1024, (0.7, 0.85))
    place(mara, (0.4, -3.2, 0), 90)
    stop = 3.0
    for f in frs:
        t = T(f)
        if t < stop:
            P, x = A.walk_pose(mara, t, speed=1.05, tired=0.55)
            face = blink_face(t, [1.1])
        else:
            P0, x = A.walk_pose(mara, stop, speed=1.05, tired=0.55)
            P = A.stand_pose(mara, t, tired=0.6, breathe=1.6)
            P["@root"] = Vector((x, 0, P["@root"].z))
            for s in "LR":
                P.update(mara.leg_dirs(s, mara.hipj[s] + P["@root"], mara.ankle[s] + Vector((x + (0.12 if s == "L" else -0.1), 0, 0))))
            # scanning: head turns left, then right, then a tired exhale (shoulders drop)
            u = t - stop
            turn = 38 * math.sin(min(u / 2.2, 1) * math.pi * 1.5) if u < 2.2 else -38 + 30 * A.smooth((u - 2.2) / 0.8)
            P["head"] = [P["head"], ("turn", turn)]
            P["neck"] = [P["neck"], ("turn", turn * 0.4)]
            P["chest"] = [P["chest"], ("lean", 6 * A.smooth((u - 1.6) / 0.6))]
            face = blink_face(t, [3.5, 5.2], {"sad": 0.4, "brows_up": 0.25})
        mara.key(P, f, face)
    mara.finish()
    breath_puff(mara, [3.9, 5.4])
    # the single cold gas-lamp pool she stops in (isolates her in the grey tide)
    light("MaraPool", "SPOT", Vector((0.6, 0.6, 4.6)), 900, (0.55, 0.7, 1.0), 0.3, target=Vector((0.4, 0.0, 0.8)))
    bpy.data.lights["MaraPool"].spot_size = R(32); bpy.data.lights["MaraPool"].spot_blend = 0.6


def breath_puff(R_, times):
    """tired exhale visible in the cold air: a small volume puff that grows and fades"""
    mat = bpy.data.materials.new("BreathPuff"); nt = mat.node_tree; n = nt.nodes
    n.remove(n["Principled BSDF"])
    v = n.new("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value = (0.85, 0.88, 0.95, 1)
    v.inputs["Density"].default_value = 3.0
    nt.links.new(v.outputs[0], n["Material Output"].inputs["Volume"])
    import bmesh
    for i, t0 in enumerate(times):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.06)
        me = bpy.data.meshes.new(f"Puff{i}"); bm.to_mesh(me); bm.free(); me.materials.append(mat)
        o = bpy.data.objects.new(f"Puff{i}", me); coll("Heroes").objects.link(o)
        eye = Vector(R_.mesh.get("eye_world", (0.1, 0, R_.H * 0.9)))
        p0 = R_.ob.matrix_world @ (eye + Vector((0.1, 0, -0.09 * R_.H)))
        f0 = int(t0 * FPS) + 1
        for k, (df, s, dz) in enumerate(((-2, 0.01, 0), (0, 0.6, 0), (6, 1.4, 0.05), (12, 2.2, 0.12), (16, 0.01, 0.15))):
            o.location = p0 + Vector((0.08 * k, 0, dz)); o.scale = (s, s, s * 0.7)
            o.keyframe_insert("location", frame=f0 + df); o.keyframe_insert("scale", frame=f0 + df)
        o.visible_shadow = False


def toy_objects(parent_rig=None):
    """hero scrap-tin bird: separate pieces so the wing can be fitted on camera"""
    C = coll("Heroes")
    tin = bpy.data.materials.get("Brass") or bpy.data.materials.new("Tin")
    rust = bpy.data.materials.get("RustIron") or tin
    wingm = bpy.data.materials.get("PosterTeal") or tin
    iron = bpy.data.materials.get("Iron") or rust
    import bmesh
    def cyl(name, r, d, mat):
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r, radius2=r, depth=d)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat)
        for p in me.polygons: p.use_smooth = True
        o = bpy.data.objects.new(name, me); C.objects.link(o); return o
    body = cyl("Toy_body", 0.035, 0.1, tin); body.rotation_euler = (0, R(90), 0)
    head = cyl("Toy_head", 0.022, 0.03, rust); head.parent = body; head.location = (0.0, 0.0, 0.055)
    beak = cyl("Toy_beak", 0.006, 0.035, iron); beak.parent = body; beak.location = (0.0, 0.0, 0.085)
    def wing(name, sgn):
        me = bpy.data.meshes.new(name)
        vs = [(-0.02, 0, 0.0), (0.03, 0, 0.0), (0.01, sgn * 0.09, 0.03), (-0.05, sgn * 0.07, 0.02)]
        me.from_pydata(vs, [], [(0, 1, 2, 3)]); me.materials.append(wingm)
        o = bpy.data.objects.new(name, me); C.objects.link(o); return o
    wl = wing("Toy_wingL", 1); wr = wing("Toy_wingR", -1)
    return body, wl, wr


def strip_set_toy():
    """remove the baked-in toy from the batched set meshes (we animate our own)"""
    import bmesh
    c = W(1, 9.5, 1.15, 0.62); top = c.z + 0.02
    for o in bpy.data.objects:
        if not o.name.startswith("Set_") or o.type != "MESH": continue
        me = o.data
        bm = bmesh.new(); bm.from_mesh(me)
        dv = [v for v in bm.verts if (v.co.xy - c.xy).length < 0.42 and top - 0.001 < v.co.z < top + 0.2]
        if dv:
            bmesh.ops.delete(bm, geom=dv, context="VERTS"); bm.to_mesh(me); me.update()
        bm.free()
    return c, top


def shot_040(sc, test):
    """HAND INSERT 1, top: Elias's small fingers twist wire + a tin can into a scrap bird; the wing goes on."""
    frs = frames("040")
    c, top = strip_set_toy()
    el = hero("elias", 2048)
    # Elias sits on the sack right behind the bench (wall side), facing the street (-X world), leaning in
    seat = W(1, 9.5, 0.86, 0.0)
    place(el, seat, 180)
    sit_drop = 0.22
    body, wl, wr = toy_objects()
    hold0 = el.ob.matrix_world @ Vector((0.33, 0.0, 0.0)); hold0.z = top + 0.07
    for o in (body, wl, wr): o.scale = (0.65, 0.65, 0.65)
    cam = camera("CAM040", 50, hold0 + Vector((-0.05, 0.0, 0.36)), hold0 + Vector((-0.05, 0.0, 0.0)), fstop=3.5)
    cam.rotation_euler = (R(-8), 0, R(90))
    for f in frs:
        t = T(f)
        P = A.base_pose(el, 0.5)
        P["@root"] = Vector((0.02, 0, -sit_drop))
        for s in "LR":
            P[f"thigh.{s}"] = (1, 0.15 * A.sg(s), -0.12); P[f"shin.{s}"] = (0.1, 0.03 * A.sg(s), -1)
        P["spine"] = (0.12, 0, 1); P["chest"] = (0.15, 0, 1); P["neck"] = (0.15, 0, 1)
        P["head"] = [(0.35, 0, 1), ("turn", 6 * math.sin(t * 1.3))]
        hold = hold0 + Vector((0, 0.01 * math.sin(t * 2.0), 0.01 * math.sin(t * 3)))
        if t > 3.9:
            hold = hold.lerp(Vector((hold0.x - 0.06, hold0.y, top + 0.036)), A.smooth((t - 3.9) / 0.5))
        twist = math.sin(t * 2 * math.pi * 1.6) * (1.0 if t < 2.6 else 0.3)
        tl = to_local(el, hold)
        shL = el.posed_point(P, "upper_arm.L"); shR = el.posed_point(P, "upper_arm.R")
        hl = tl + Vector((0.0, 0.035, -0.005))
        hr = tl + Vector((0.01 + 0.01 * twist, -0.035 + 0.01 * math.cos(t * 7), 0.02 + 0.012 * twist))
        if 2.6 < t < 3.9:      # fit the wing: right hand fetches it from the bench and presses it on
            u = A.smooth((t - 2.6) / 0.9)
            hr = (tl + Vector((0.03, -0.09, -0.06))).lerp(tl + Vector((0.0, -0.03, 0.02)), u)
        if t >= 3.9:
            off = A.smooth((t - 4.3) / 0.4)
            hr = tl + Vector((0.0, -0.03, 0.02)) + Vector((-0.06, -0.04, 0.04)) * off
            hl = tl + Vector((0.0, 0.035, -0.005)) + Vector((-0.06, 0.04, 0.04)) * off
        P.update(el.arm_dirs("L", shL, hl, pole=Vector((-0.3, 1, -1)), hand_dir=Vector((0.4, -0.7, -0.3))))
        P.update(el.arm_dirs("R", shR, hr, pole=Vector((-0.3, -1, -1)), hand_dir=Vector((0.4, 0.7 + 0.3 * twist, -0.2))))
        el.key(P, f, blink_face(t, [1.4, 3.3], {"brows_down": 0.3}))
        yaw = R(-90 + 10 * math.sin(t * 2))
        A.key_obj(body, f, loc=hold, rot=Euler((R(8 * twist), R(90), yaw)))
        wpos = hold + Vector((0.0, 0.0, 0.03))
        A.key_obj(wr, f, loc=wpos, rot=Euler((0, 0, yaw)))
        lay = hold0 + Vector((-0.02, -0.09, -0.068))
        if t < 2.6:
            wl_loc = lay; wl_rot = Euler((0, 0, R(40)))
        elif t < 3.5:
            u = A.smooth((t - 2.6) / 0.9)
            wl_loc = lay.lerp(wpos, u); wl_rot = Euler((0, 0, lerp(R(40), yaw, u)))
        else:
            wl_loc = wpos; wl_rot = Euler((0, 0, yaw))
        A.key_obj(wl, f, loc=wl_loc, rot=wl_rot)
    el.finish()
    for o in (body, wl, wr): A.set_constant(o)
    light("ToyWarmSpill", "AREA", W(1, 9.0, 0.3, 1.2), 30, (1.0, 0.6, 0.3), 0.6, target=hold0)
    light("ToyRim", "SPOT", W(1, 10.4, 1.8, 1.3), 25, (0.5, 0.65, 1.0), 0.1, target=hold0)


def lerp(a, b, t):
    return a + (b - a) * t


def shot_050(sc, test):
    """MCU, push + pan: Elias looks up from his toy, sees her - eyes widen, brows up, a held breath, then the grin; he
    pockets the toy, scrambles out and runs into her coat; she lifts him off his feet."""
    frs = frames("050")
    c, top = strip_set_toy()
    el = hero("elias", 2048)
    mara = hero("mara", 1024, (0.7, 0.85))
    crowd = Crowd()
    S = W(1, 9.5, 0.86, 0.0)                       # his seat (sack under the shelter), facing the street (-X)
    place(el, S, 180)
    M = Vector((3.2, 8.4, 0.0))                   # where she stops, facing him
    hdM = math.degrees(math.atan2(S.y - M.y, S.x - M.x))
    m_walk = 3.3
    m_start = M - Vector((math.cos(R(hdM)), math.sin(R(hdM)), 0)) * (1.0 * m_walk)
    place(mara, m_start, hdM)
    body, wl, wr = toy_objects()
    for o in (wl, wr): o.hide_render = True
    body.scale = (0.65, 0.65, 0.65)
    body.parent = el.ob; body.parent_type = "BONE"; body.parent_bone = "hand.L"
    body.location = (0.0, -0.02, 0.03); body.rotation_euler = (0, 0, R(90))
    head0 = S + Vector((-0.08, 0, 0.7))
    C0 = Vector((2.25, 10.25, 1.32))
    cam = camera("CAM050", 50, C0, head0, fstop=2.2)
    stand_t, run_t0 = 3.3, 3.85
    dEM = (M - S); hdE = math.degrees(math.atan2(dEM.y, dEM.x)); dist = dEM.length - 0.42
    run_dur = dist / 2.2
    for f in frs:
        t = T(f)
        if t < run_t0:
            P = A.base_pose(el, 0.3)
            P["@root"] = Vector((0, 0, -0.22))
            for sd in "LR":
                P[f"thigh.{sd}"] = (1, 0.15 * A.sg(sd), -0.12); P[f"shin.{sd}"] = (0.1, 0.03 * A.sg(sd), -1)
            look = A.smooth((t - 0.9) / 0.35)
            P["spine"] = (0.15 - 0.1 * look, 0, 1); P["chest"] = (0.25 - 0.2 * look, 0, 1)
            P["neck"] = (0.5 - 0.45 * look, 0, 0.8 + 0.2 * look)
            P["head"] = [(0.75 - 0.72 * look, 0, 0.6 + 0.4 * look), ("turn", 38 * look)]
            # hands: toy in the lap, then the left hand slips it into the coat pocket
            pocket = A.smooth((t - 2.5) / 0.45)
            shL = el.posed_point(P, "upper_arm.L"); shR = el.posed_point(P, "upper_arm.R")
            lap = Vector((0.26, 0.0, 0.36))
            P.update(el.arm_dirs("L", shL, lap.lerp(Vector((0.06, 0.15, 0.25)), pocket) + Vector((0, 0.03, 0)), pole=Vector((-0.3, 1, -1))))
            P.update(el.arm_dirs("R", shR, lap + Vector((0.0, -0.04, 0.01)) if pocket < 0.5 else shR + Vector((0.08, -0.06, -0.3)), pole=Vector((-0.3, -1, -1))))
            if t > stand_t:            # scramble up, turning toward her
                u = A.smooth((t - stand_t) / (run_t0 - stand_t))
                P["@root"] = Vector((0.05 * u, 0, -0.22 * (1 - u)))
                for sd in "LR":
                    P[f"thigh.{sd}"] = Vector((1, 0.15 * A.sg(sd), -0.12)).lerp(Vector((0.25, 0.03 * A.sg(sd), -1)), u)
                    P[f"shin.{sd}"] = Vector((0.1, 0, -1)).lerp(Vector((-0.1, 0, -1)), u)
                P["chest"] = (0.3, 0, 1)
            grin = A.smooth((t - 1.65) / 0.45)
            held = look * (1 - A.smooth((t - 1.6) / 0.25))
            face = blink_face(t, [0.5, 2.9], {"brows_up": 0.9 * look * (1 - 0.4 * grin), "smile": grin,
                                              "jaw_open": 0.04 * held + 0.06 * grin, "mouth_O": 0.15 * held, "mouth_wide": 0.35 * grin})
            el.ob.location = S; el.ob.rotation_euler = (0, 0, R(180 if t < stand_t else lerp(180, hdE + 360 if hdE < 0 else hdE, A.smooth((t - stand_t) / 0.5))))
        else:
            u = t - run_t0
            el.ob.location = S; el.ob.rotation_euler = (0, 0, R(hdE))
            if u < run_dur:
                P, x = A.walk_pose(el, u, speed=2.2, stride=0.5 * el.H, tired=-0.2, arm_amp=1.6, bob=1.5)
                face = {"smile": 1.0, "jaw_open": 0.08, "mouth_wide": 0.4}
            else:
                v = A.smooth((u - run_dur) / 0.45)
                P = A.base_pose(el, 0.0)
                P["@root"] = Vector((dist + 0.2 * v, 0, 0.5 * v))
                for sd in "LR":
                    P[f"upper_arm.{sd}"] = Vector((0.05, 0.22 * A.sg(sd), -1)).lerp(Vector((0.7, 0.4 * A.sg(sd), 0.6)), v)
                    P[f"forearm.{sd}"] = Vector((0.18, 0.1 * A.sg(sd), -1)).lerp(Vector((0.4, -1 * A.sg(sd), 0.3)), v)
                    P[f"thigh.{sd}"] = Vector((0, 0.03 * A.sg(sd), -1)).lerp(Vector((0.45, 0.12 * A.sg(sd), -1)), v)
                    P[f"shin.{sd}"] = Vector((0, 0, -1)).lerp(Vector((-0.5, 0, -1)), v)
                P["head"] = [(0.25 * v, 0, 1), ("turn", -25 * v)]
                face = {"smile": 1.0, "jaw_open": 0.06}
            face = blink_face(t, [5.3], face)
        el.ob.keyframe_insert("location", frame=f); el.ob.keyframe_insert("rotation_euler", frame=f)
        el.key(P, f, face)
        A.key_obj(body, f, scale=Vector((0.65, 0.65, 0.65)) * (1 - 0.999 * A.smooth((t - 2.85) / 0.12)))
    el.finish(); A.set_constant(el.ob); A.set_constant(body)
    # Mara: walks across to him, sees him, stops, opens her arms, crouches and lifts him
    for f in frs:
        t = T(f)
        if t < m_walk:
            P, x = A.walk_pose(mara, t, speed=1.0, tired=0.4 * (1 - A.smooth((t - 1.6) / 1.0)), arm_amp=0.8)
            face = blink_face(t, [1.0], {"smile": 0.5 * A.smooth((t - 2.0) / 0.8)})
        else:
            P0, x = A.walk_pose(mara, m_walk, speed=1.0, tired=0.0)
            P = A.stand_pose(mara, t, tired=0.0)
            u = t - m_walk
            lift = A.smooth((u - (run_t0 + run_dur - m_walk) - 0.05) / 0.45)
            crouch = A.smooth((u - 0.2) / 0.4) * (1 - lift * 0.85)
            P["@root"] = Vector((x, 0, -0.2 * crouch))
            for sd in "LR":
                P.update(mara.leg_dirs(sd, mara.hipj[sd] + P["@root"], mara.ankle[sd] + Vector((x + (0.16 if sd == "L" else -0.12), 0, 0))))
                op = A.smooth((u - 0.1) / 0.4)
                P[f"upper_arm.{sd}"] = Vector((0.05, 0.22 * A.sg(sd), -1)).lerp(Vector((0.6, 0.55 * A.sg(sd), -0.45)), op).lerp(Vector((0.7, 0.35 * A.sg(sd), 0.05)), lift)
                P[f"forearm.{sd}"] = Vector((0.18, 0.1 * A.sg(sd), -1)).lerp(Vector((0.8, 0.35 * A.sg(sd), -0.1)), op).lerp(Vector((0.3, -1 * A.sg(sd), 0.2)), lift)
                P[f"hand.{sd}"] = P[f"forearm.{sd}"]
            P["chest"] = [P["chest"], ("lean", 28 * crouch - 6 * lift)]
            P["head"] = [P["head"], ("nod", 18 * crouch - 12 * lift)]
            face = blink_face(t, [5.6], {"smile": 0.6 + 0.4 * lift, "brows_up": 0.35, "jaw_open": 0.15 * lift})
        mara.key(P, f, face)
    mara.finish()
    replace_static_walkers(crowd, [cam], frs, maxd=40, maxn=10)
    for k in range(5):
        crowd.walker(rnd.choice(list(crowd.src)), (rnd.choice((-2.4, -1.5, 0.5)), rnd.uniform(4, 18), 0), R(rnd.choice((90, -90))), frs,
                     speed=rnd.uniform(1.0, 1.3), tired=0.4)
    # camera: slow push on him; as he runs, pan right onto the reunion and rack focus
    hug = (M + S) * 0.5 + Vector((-0.1, -0.15, 1.0))
    keys = [(0.0, C0, head0), (run_t0 - 0.1, C0 + Vector((0.35, -0.12, -0.06)), head0 + Vector((0, 0, 0.02))),
            (run_t0 + run_dur + 0.5, C0 + Vector((-1.0, -0.85, 0.15)), hug + Vector((0, 0, 0.25))), (SHOT_SEC["050"], C0 + Vector((-1.25, -1.0, 0.2)), hug + Vector((0, 0, 0.3)))]
    for (tk, loc, look) in keys:
        f = 1 + int(round(tk * FPS))
        key_cam(cam, f, loc, look, focus=(look - loc).length)
    for fc in A.iter_fcurves(cam.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = "BEZIER"
    for fc in A.iter_fcurves(cam.data.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = "BEZIER"
    light("ElRim", "SPOT", W(1, 11.5, 1.2, 2.2), 60, (1.0, 0.7, 0.4), 0.1, target=head0)
    light("ElFill", "AREA", Vector((2.6, 9.8, 1.4)), 18, (0.6, 0.7, 1.0), 0.8, target=head0)
    light("HugRim", "SPOT", Vector((4.4, 6.8, 2.6)), 80, (1.0, 0.65, 0.35), 0.1, target=hug)


def mara_pos_at(start, stop_t, speed):
    _x = 2 * (0.36 * 1.65) / (2 * (0.36 * 1.65) / speed) * stop_t
    return Vector(start) + Vector((0, -_x, 0))


def shot_060(sc, test):
    """WS pan: mother and son weave through the crowded market; the Butcher shouts 'That's robbery!' at a customer."""
    frs = frames("060")
    cam = bpy.data.objects["CAM_060"]; sc.camera = cam
    crowd = Crowd()
    replace_static_walkers(crowd, [cam], frs, maxd=60, maxn=22)
    for k in range(10):
        crowd.walker(rnd.choice(list(crowd.src)), (rnd.uniform(-3, 3), rnd.uniform(16, 40), 0), R(rnd.choice((90, -90)) + rnd.uniform(-10, 10)),
                     frs, speed=rnd.uniform(1.0, 1.3), tired=0.4, carry=rnd.random() < 0.3)
    mara = hero("mara", 1024, (0.7, 0.85)); el = hero("elias", 1024)
    m0 = Vector((0.9, 12.6, 0)); hd = 92
    place(mara, m0, hd); place(el, m0 + Vector((-0.42, 0.0, 0)), hd)
    for f in frs:
        t = T(f)
        Pm, xm = A.walk_pose(mara, t, speed=1.05, tired=0.45, arm_amp=0.6)
        Pe, xe = A.walk_pose(el, t, speed=1.05, stride=0.45 * el.H, tired=0.0, arm_amp=0.8, look=20 * math.sin(t * 2))
        # holding hands: Mara's left hand meets Elias's right hand between them
        el_off = to_local(mara, el.ob.matrix_world @ Vector((0, 0, 0)))
        hand_pt = Vector((xm + 0.12, el_off.y * 0.55, 0.62))
        sh = mara.posed_point(Pm, "upper_arm.L")
        Pm.update(mara.arm_dirs("L", sh, hand_pt, pole=Vector((-0.5, 0.3, -1))))
        hp_e = to_local(el, mara.ob.matrix_world @ hand_pt)
        she = el.posed_point(Pe, "upper_arm.R")
        Pe.update(el.arm_dirs("R", she, hp_e, pole=Vector((-0.5, -0.3, -1))))
        mara.key(Pm, f, blink_face(t, [1.2])); el.key(Pe, f, blink_face(t, [0.6, 2.4]))
    mara.finish(); el.finish()
    # Butcher: animated rig replaces the posed one, shouting at a customer with a cleaver-arm gesture
    bu_loc = W(1, 16.5, -1.0, 0.0)
    hide_near(bu_loc, 0.6)
    bu = hero("butcher", 1024, (0.6, 0.78))
    place(bu, bu_loc, 180)
    env = A.audio_env(os.path.join(DLG, "060_butcher_take3.mp3"))
    l0 = 0.25
    for f in frs:
        t = T(f)
        P = A.stand_pose(bu, t, tired=0.0, breathe=1.5)
        g = math.sin(max(0, t - l0) * 2 * math.pi * 1.4) * (1 if l0 < t < l0 + 1.8 else 0.2)
        P["upper_arm.R"] = (0.7, -0.6, 0.1 + 0.25 * g); P["forearm.R"] = (0.6, 0.1, 0.8 + 0.3 * g); P["hand.R"] = (0.5, 0, 1)
        P["upper_arm.L"] = (0.3, 0.3, -1); P["forearm.L"] = (0.8, 0.0, -0.2)
        P["chest"] = [P["chest"], ("lean", 8 + 6 * A.jaw_at(env, t, FPS, l0))]
        P["head"] = [P["head"], ("nod", -8 * A.jaw_at(env, t, FPS, l0)), ("turn", 10 * math.sin(t * 3))]
        bu.key(P, f, face_mix(lipsync(env, t, l0), {"brows_down": 0.9}))
    bu.finish()
    # camera pan following the pair up the street
    for f in (1, nframes("060")):
        t = T(f)
        key_cam(cam, f, Vector((2.2, 10.6, 1.6)), Vector((-0.6 + 0.9 * t / 3, 40, 8.5 - 5.5 * 0)).lerp(m0 + Vector((0, 3.2 * t / 3 + 3, 1.0)), 0.55))
    for fc in A.iter_fcurves(cam.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = "BEZIER"


def shot_070(sc, test):
    """MCU from inside the bakery window: Elias's face lit warm; eyes on bread, slow blink, a swallow, stomach growl,
    embarrassed glance up at his mother."""
    frs = frames("070")
    el = hero("elias", 2048); mara = hero("mara", 1024, (0.7, 0.85))
    eloc = W(-1, 28.0, 0.75, 0.0)
    place(el, eloc, 180)     # facing -X world = toward the bakery window
    place(mara, W(-1, 28.55, 1.05, 0.0), 180 + 15)
    eye = el.ob.matrix_world @ Vector(el.mesh.get("eye_world", (0.1, 0, 0.93)))
    cam = camera("CAM070", 85, W(-1, 28.08, -1.6, 1.3), eye + Vector((0, 0, -0.03)), fstop=2.2)
    for f in frs:
        t = T(f)
        P = A.stand_pose(el, t, tired=0.1, breathe=1.3)
        swallow = A.smooth((t - 1.4) / 0.15) * (1 - A.smooth((t - 1.75) / 0.2))
        growl = A.smooth((t - 1.8) / 0.25) * (1 - A.smooth((t - 2.6) / 0.3))
        glance = A.smooth((t - 2.5) / 0.35)
        P["head"] = [P["head"], ("nod", 6 + 7 * swallow - 22 * glance), ("turn", -28 * glance)]
        P["neck"] = [P["neck"], ("nod", 4 * swallow - 8 * glance), ("turn", -8 * glance)]
        # hand to the tummy when it growls, hides it
        sh = el.posed_point(P, "upper_arm.R")
        if growl > 0.01:
            P.update(el.arm_dirs("R", sh, Vector((0.12, -0.02, 0.5)).lerp(sh + Vector((0.02, -0.06, -0.38)), 1 - growl), pole=Vector((0, -1, -0.5))))
        P["chest"] = [P["chest"], ("lean", 6 * growl)]
        face = blink_face(t, [0.9], {"brows_up": 0.35 * glance + 0.15, "sad": 0.25 * glance, "jaw_open": 0.08 * swallow})
        b = A.blinks(t, [0.9], dur=0.45)        # slow blink
        face["blink_L"] = face["blink_R"] = max(b, 0.25 * (1 - glance))      # heavy lids on the bread
        el.key(P, f, face)
    el.finish()
    for f in frs:
        t = T(f)
        P = A.stand_pose(mara, t, tired=0.5)
        P["head"] = [P["head"], ("nod", 12), ("turn", 10)]
        mara.key(P, f, blink_face(t, [1.6]))
    mara.finish()
    light("BakeryGlowFace", "AREA", W(-1, 28.0, -1.2, 1.0), 55, (1.0, 0.58, 0.25), 0.8, target=eye)
    light("StreetRimCold", "SPOT", W(-1, 27.0, 3.5, 2.6), 90, (0.45, 0.6, 1.0), 0.1, target=eye)
    for f in (1, nframes("070")):
        u = (f - 1) / (nframes("070") - 1)
        key_cam(cam, f, W(-1, 28.08 - 0.03 * u, -1.6 + 0.12 * u, 1.3), eye + Vector((0, 0, -0.03)))


def shot_080(sc, test):
    """HAND INSERT 2, top: Mara's hand counts coins onto the counter, one by one, slower; the last one rolls away."""
    frs = frames("080")
    mara = hero("mara", 2048, (0.7, 0.85))
    mloc = W(-1, 31.22, 0.42, 0.0)
    place(mara, mloc, 180)
    cx, cy = mloc.x - 0.36, mloc.y + 0.24          # in front of her right hand, on the oak top
    zc = COUNTER_Z + 0.0011
    coins = [bpy.data.objects[f"Coin_{k:02d}"] for k in range(1, 6)]
    slots = [Vector((cx, cy + (k - 1.5) * 0.034, zc)) for k in range(4)]
    roll_start = Vector((cx + 0.01, cy + 2.7 * 0.034, zc + 0.0109))
    for cn in coins: cn.rotation_euler = (0, 0, cn.rotation_euler.z)
    cc = Vector((cx + 0.06, cy + 0.06, COUNTER_Z))
    cam = camera("CAM080", 50, cc + Vector((0.04, -0.02, 0.6)), cc, fstop=4.5)
    times = [0.45, 1.1, 1.85, 2.7]        # each coin slower
    pouch = Vector((cx + 0.2, cy - 0.12, COUNTER_Z + 0.12))
    for f in frs:
        t = T(f)
        P = A.stand_pose(mara, t, tired=0.3)
        P["chest"] = [P["chest"], ("lean", 22)]; P["head"] = [P["head"], ("nod", 25)]
        k = min(4, sum(1 for x in times if t >= x - 0.45))
        if k < 4:
            tgt = slots[k] + Vector((0.0, 0.0, 0.012))
            prev = slots[k - 1] + Vector((0.01, 0, 0.03)) if k > 0 else pouch
            u = A.smooth((t - (times[k] - 0.45)) / 0.4)
            hand = prev.lerp(tgt, u) + Vector((0, 0, 0.02 * math.sin(math.pi * u)))
        else:
            hand = (slots[3] + Vector((0.01, 0.0, 0.03))).lerp(roll_start + Vector((0.0, -0.015, 0.02)), A.smooth((t - 2.75) / 0.25))
            hand = hand.lerp(slots[3] + Vector((0.07, 0.02, 0.06)), A.smooth((t - 3.15) / 0.3))
        sh = mara.posed_point(P, "upper_arm.R")
        P.update(mara.arm_dirs("R", sh, to_local(mara, hand), pole=Vector((0.0, -1, -0.4)), hand_dir=None))
        mats = mara.key(P, f, blink_face(t, [1.3], {"sad": 0.5}))
        tip = mara.ob.matrix_world @ (mats["hand.R"] @ Vector((0, mara.len["hand.R"] * 0.92, 0)))
        for i, cn in enumerate(coins[:4]):
            ti = times[i]
            if t < ti - 0.45:
                cn.location = (tip + Vector((0, 0, -0.012))) if i == k else slots[i] + Vector((0, 0, -0.5))
            elif t < ti:
                cn.location = tip + Vector((0, 0, -0.012))
                cn.location.z = max(cn.location.z, zc)
            else:
                cn.location = slots[i]
            cn.keyframe_insert("location", frame=f)
        c5 = coins[4]
        if t < 2.25:
            c5.location = Vector((0, 0, -5)); c5.rotation_euler = (0, 0, 0)
        elif t < 2.95:
            c5.location = tip + Vector((0, 0, -0.012)); c5.location.z = max(c5.location.z, roll_start.z)
            c5.rotation_euler = (R(90), 0, R(90)) if t > 2.75 else (0, 0, 0)
        else:
            u = t - 2.95
            dist = min(0.24, 0.2 * u + 0.04 * u * u)
            c5.location = roll_start + Vector((0.0, dist, 0))
            wob = R(90)
            if u > 0.35: wob = R(90) - R(min(25, 60 * (u - 0.35)))
            c5.rotation_euler = Euler((wob, dist / 0.012, R(90)))
            if u > 0.5:
                fall = A.smooth((u - 0.5) / 0.12)
                c5.location.z = lerp(roll_start.z, zc, fall); c5.rotation_euler.x = lerp(wob, 0.0, fall)
        c5.keyframe_insert("location", frame=f); c5.keyframe_insert("rotation_euler", frame=f)
    mara.finish()
    for cn in coins: A.set_constant(cn)
    light("CounterKey", "AREA", Vector((cx - 0.4, cy, COUNTER_Z + 1.4)), 40, (1.0, 0.65, 0.35), 0.8, target=cc, shadow=True)
    for f in (1, nframes("080")):
        u = (f - 1) / (nframes("080") - 1)
        key_cam(cam, f, cc + Vector((0.04, -0.02, 0.6 - 0.04 * u)), cc + Vector((0, 0.02 * u, 0)))


def _cr(keys, t):
    """Catmull-Rom through (time, value) keys; value may be float or tuple. Clamped at the ends."""
    ts = [k[0] for k in keys]
    vals = [Vector(k[1]) if isinstance(k[1], (tuple, list, Vector)) else Vector((k[1], 0.0)) for k in keys]
    scalar = not isinstance(keys[0][1], (tuple, list, Vector))
    if t <= ts[0]: v = vals[0]
    elif t >= ts[-1]: v = vals[-1]
    else:
        i = max(j for j in range(len(ts) - 1) if ts[j] <= t)
        t0, t1 = ts[i], ts[i + 1]; u = (t - t0) / (t1 - t0)
        p0 = vals[i - 1] if i > 0 else vals[i]; p1 = vals[i]; p2 = vals[i + 1]
        p3 = vals[i + 2] if i + 2 < len(vals) else vals[i + 1]
        d0 = (ts[i + 1] - ts[i - 1]) if i > 0 else (t1 - t0)
        d1 = (ts[i + 2] - ts[i]) if i + 2 < len(ts) else (t1 - t0)
        m1 = (p2 - p0) * ((t1 - t0) / d0); m2 = (p3 - p1) * ((t1 - t0) / d1)
        u2, u3 = u * u, u * u * u
        v = p1 * (2 * u3 - 3 * u2 + 1) + m1 * (u3 - 2 * u2 + u) + p2 * (-2 * u3 + 3 * u2) + m2 * (u3 - u2)
    return v[0] if scalar else v


def _step(t, t0, t1, a, b, lift):
    u = A.smooth((t - t0) / (t1 - t0))
    p = Vector(a).lerp(Vector(b), u)
    if t0 < t < t1: p.z += lift * math.sin(math.pi * (t - t0) / (t1 - t0))
    return p


def _box(name, loc, size, mat, C):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if mat: me.materials.append(mat)
    o = bpy.data.objects.new(name, me); C.objects.link(o); o.location = loc; o.scale = size
    return o


def _loaf(name, loc, mat, C, s=1.0, rz=0.0):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=18, v_segments=11, radius=0.12)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if mat: me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); C.objects.link(o)
    o.scale = (0.62 * s, 1.05 * s, 0.58 * s); o.location = loc; o.rotation_euler = (0, 0, rz)
    return o


def shot_090(sc, test):
    """MS low: the Baker turns, takes a loaf from the shelf behind her (reach, grab, weight), turns back, sets it on
    the counter, glances at the coins - brows soften, short exhale, head shake - and slides the loaf back toward
    herself.  'You're three short.'  v2: full-body pose-to-pose acting, splined key poses sampled on twos, head leads /
    chest / hips drag, real foot step, loaf locked to the hand while carried."""
    frs = frames("090")
    bloc = W(-1, 31.6, -1.0, 0.0)
    hide_near(bloc, 0.8)
    bk = hero("baker", 2048, (0.6, 0.78))
    place(bk, bloc, 0)
    for nm in ("Bakery_loaf_hero", "Set_crust"):
        o = bpy.data.objects.get(nm)
        if o: o.hide_render = True
    hl = bpy.data.objects.get("Bakery_loaf_hero")
    bread = (hl.data.materials[0] if hl and hl.data.materials else None) or bpy.data.materials.get("Bread") \
        or bpy.data.materials.get("BreadDark")
    ct = bpy.data.objects.get("Bakery_counter_top")
    wood = (ct.data.materials[0] if ct and ct.data.materials else None) or next(
        (m for m in bpy.data.materials if "wood" in m.name.lower()), None)
    C = coll("Heroes")
    L = lambda x, y, z: bloc + Vector((x, y, z))          # baker-local (faces +X) -> world (heading 0)
    # ---- the shelf behind her (back-left), loaves on it
    shx, shy = -0.82, 0.48
    for z in (0.78, 1.20, 1.62):
        _box(f"BakerShelf_{z:.2f}", L(shx, shy, z), (0.42, 1.25, 0.035), wood, C)
    for dy in (-0.6, 0.6):
        _box(f"BakerShelfPost_{dy}", L(shx, shy + dy, 0.9), (0.04, 0.04, 1.8), wood, C)
    rr = random.Random(9)
    for z in (0.78, 1.20, 1.62):
        for k in range(4):
            yy = shy - 0.45 + k * 0.3
            if z == 1.20 and k == 1: continue                  # the gap she takes the loaf from
            _loaf(f"ShelfLoaf_{z}_{k}", L(shx + rr.uniform(-0.04, 0.04), yy, z + 0.09), bread, C, rr.uniform(0.85, 1.0), rr.uniform(-0.3, 0.3))
    loaf_shelf = L(shx + 0.02, shy - 0.15, 1.20 + 0.0175 + 0.068)
    lo = _loaf("HeroLoaf", loaf_shelf, bread, C, 1.0, 0.0)
    env = A.audio_env(os.path.join(DLG, "090_baker_take3.mp3"))
    l0 = 1.45
    # ---- timing (s)
    TG, TR, TS0, TS1, TOFF = 0.70, 1.38, 2.02, 2.72, 2.86      # grab, release on counter, slide start/end, hand off
    cz = COUNTER_Z + 0.0705
    loaf_counter = [(TR, (0.74, -0.04, cz)), (TS0, (0.74, -0.04, cz)), (TS0 + 0.25, (0.67, -0.02, cz)), (TS1, (0.56, 0.02, cz))]
    loaf_rz = [(TG, 0.0), (1.0, 0.6), (TR, 0.15), (TS1, 0.25)]
    HOFF = Vector((-0.05, 0.0, 0.082))                           # hand tip sits on the top-back of the loaf
    K = {
        "head_turn": [(0, 0), (.12, -7), (.30, 42), (.48, 64), (.60, 58), (.78, 50), (.90, 38), (1.05, 4), (1.20, -9), (1.36, -3),
                      (1.48, -16), (1.62, -24), (1.76, -20), (1.92, -2), (2.07, -22), (2.22, -4), (2.38, -15), (2.55, -9),
                      (2.9, -12), (3.2, -16), (3.5, -14)],
        "chest_turn": [(0, 0), (.17, -6), (.40, 34), (.60, 52), (.76, 50), (.92, 40), (1.15, 6), (1.30, -5), (1.45, 0),
                       (1.95, 3), (2.10, -3), (2.28, 2), (2.5, 0), (3.5, 0)],
        "hip_yaw": [(0, 0), (.22, -4), (.47, 26), (.66, 36), (.86, 33), (1.02, 24), (1.26, 2), (1.42, -2), (1.6, 0), (3.5, 0)],
        "head_nod": [(0, 4), (.17, 7), (.40, -4), (.58, -8), (.74, 4), (.90, 6), (1.18, 10), (1.36, 16), (1.55, 28), (1.68, 26),
                     (1.85, 14), (2.2, 12), (2.55, 20), (2.88, 4), (3.2, 1), (3.5, 3)],
        "head_tilt": [(0, 0), (.5, -6), (.8, 0), (1.55, 6), (1.85, 2), (2.9, -5), (3.5, -3)],
        "chest_lean": [(0, 4), (.17, 9), (.45, 0), (.60, -5), (.74, -2), (.86, 8), (1.0, 4), (1.28, 13), (1.42, 19), (1.58, 21),
                       (1.72, 15), (2.0, 15), (2.4, 13), (2.7, 7), (2.95, 3), (3.5, 4)],
        "root": [(0, (0, 0, 0)), (.17, (0.012, -0.02, -0.028)), (.48, (-0.06, 0.05, 0.004)), (.62, (-0.075, 0.055, 0.016)),
                 (.84, (-0.07, 0.05, -0.034)), (1.0, (-0.03, 0.03, -0.012)), (1.2, (0.03, 0.0, -0.01)), (1.38, (0.03, -0.015, -0.04)),
                 (1.6, (0.035, -0.01, -0.022)), (1.78, (0.035, -0.005, -0.008)), (2.05, (0.035, 0.0, -0.016)), (2.7, (0.02, 0.01, -0.028)),
                 (3.0, (0.02, 0.0, -0.006)), (3.5, (0.015, -0.005, -0.01))],
        # R hand target (local) in the free phases; L hand
        "handR_pre": [(0, (0.42, -0.2, 1.145)), (.17, (0.4, -0.22, 1.16)), (.40, (-0.12, 0.10, 1.40)),
                      (.60, tuple(Vector(loaf_shelf - bloc) + HOFF + Vector((-0.04, 0.02, 0.02)))),
                      (TG, tuple(Vector(loaf_shelf - bloc) + HOFF))],
        "handR_carry": [(TG, tuple(Vector(loaf_shelf - bloc) + HOFF)), (.80, tuple(Vector(loaf_shelf - bloc) + HOFF + Vector((0.03, 0, 0.05)))),
                        (.90, tuple(Vector(loaf_shelf - bloc) + HOFF + Vector((0.16, -0.06, 0.03)))), (1.06, (0.22, 0.44, 1.42)),
                        (1.20, (0.56, 0.06, 1.34)), (1.30, (0.70, -0.02, 1.27)), (TR, tuple(Vector(loaf_counter[0][1]) + HOFF))],
        "handR_post": [(TOFF, None), (3.05, (0.56, -0.1, 1.24)), (3.25, (0.44, -0.2, 1.135)), (3.5, (0.43, -0.2, 1.125))],
        "handL": [(0, (0.42, 0.22, 1.145)), (.20, (0.42, 0.22, 1.14)), (.45, (0.12, 0.34, 0.86)), (.65, (0.10, 0.36, 0.84)),
                  (.85, (0.14, 0.14, 0.86)), (1.1, (0.24, 0.18, 1.08)), (1.25, (0.36, 0.26, 1.21)), (1.35, (0.44, 0.24, 1.18)), (1.6, (0.43, 0.22, 1.125)),
                  (2.1, (0.43, 0.24, 1.125)), (2.6, (0.43, 0.2, 1.125)), (3.5, (0.43, 0.2, 1.125))],
    }
    import json
    fixp = os.path.join(HERE, "090_contact_fix.json")         # per-frame hand-on-loaf correction written by --check
    FIX = {int(k): v for k, v in json.load(open(fixp)).items()} if os.path.exists(fixp) else {}
    lead = {"head_turn": 0.0, "head_nod": 0.0, "head_tilt": 0.0, "chest_turn": 0.0, "chest_lean": 0.0, "hip_yaw": 0.0}
    loafs = []
    last_tip = None
    held_off = None
    for f in frs:
        t = T(f)
        HF = HOFF + Vector((0, 0, FIX.get(f, 0.0)))
        P = A.base_pose(bk, 0.0)
        br = math.sin(t * 2 * math.pi / 2.4)
        exhale = A.smooth((t - 1.42) / 0.12) * (1 - A.smooth((t - 1.6) / 0.3))
        root = _cr(K["root"], t) + Vector((0, 0, 0.003 * br - 0.012 * exhale))
        P["@root"] = root
        P["@yaw"] = _cr(K["hip_yaw"], t)
        P["spine"] = [P["spine"], ("lean", 0.35 * _cr(K["chest_lean"], t - 0.03))]
        P["chest"] = [P["chest"], ("nod", -1.5 * br + 4 * exhale), ("lean", 0.65 * _cr(K["chest_lean"], t)),
                      ("turn", _cr(K["chest_turn"], t))]
        P["neck"] = [P["neck"], ("turn", 0.3 * _cr(K["head_turn"], t + 0.04)), ("nod", 0.3 * _cr(K["head_nod"], t + 0.04))]
        P["head"] = [P["head"], ("tilt", _cr(K["head_tilt"], t)), ("nod", 0.7 * _cr(K["head_nod"], t + 0.04)),
                     ("turn", 0.7 * _cr(K["head_turn"], t + 0.04))]
        # ---- legs: L steps back toward the shelf and returns; R pivots
        aL0 = bk.ankle["L"].copy(); aR0 = bk.ankle["R"].copy()
        if t < 1.0:
            aL = _step(t, 0.22, 0.46, aL0, aL0 + Vector((-0.2, 0.1, 0)), 0.07); yL = 38 * A.smooth((t - 0.22) / 0.24)
        else:
            aL = _step(t, 1.02, 1.26, aL0 + Vector((-0.2, 0.1, 0)), aL0 + Vector((0.03, 0.0, 0)), 0.06)
            yL = 38 * (1 - A.smooth((t - 1.02) / 0.24))
        yR = 22 * A.smooth((t - 0.3) / 0.3) * (1 - A.smooth((t - 1.05) / 0.3))
        heelR = 18 * (A.smooth((t - 0.38) / 0.18) - A.smooth((t - 0.9) / 0.2))      # R heel peels up while she reaches
        for s, ank, yw, ta in (("L", aL, yL, 25 * math.sin(math.pi * max(0, min(1, (t - 0.22) / 0.24))) if t < 1 else
                                 25 * math.sin(math.pi * max(0, min(1, (t - 1.02) / 0.24)))),
                               ("R", aR0, yR, heelR)):
            hip = bk.posed_point(P, f"thigh.{s}")
            fw = Matrix.Rotation(R(yw), 3, "Z") @ Vector((1, 0, 0))
            a2 = ank.copy()
            if ta > 0: a2.z += 0.05 * bk.len[f"foot.{s}"] * ta / 18 * 2
            d = bk.leg_dirs(s, hip, a2, fwd=fw, toe_angle=ta)
            rz = Matrix.Rotation(R(yw), 3, "Z")
            d[f"foot.{s}"] = rz @ Vector(d[f"foot.{s}"]); d[f"toe.{s}"] = rz @ Vector(d[f"toe.{s}"])
            P.update(d)
        # ---- R arm: reach / carry / slide / release
        if t < TG:
            hR = _cr(K["handR_pre"], t)
        elif t < TR:
            hR = _cr(K["handR_carry"], t)
        elif t < TOFF:
            hR = _cr(loaf_counter, t) + HF
        else:
            kk = list(K["handR_post"]); kk[0] = (TOFF, tuple(_cr(loaf_counter, TOFF) + HOFF))
            hR = _cr(kk, t)
        shR = bk.posed_point(P, "upper_arm.R")
        on_loaf = t >= TG - 0.06 and t < TOFF + 0.08
        hd = None
        if on_loaf:                                   # mitten lies flat along the top of the loaf, fingers forward-down
            hz = hR - shR; hd = Vector((hz.x, hz.y, 0)).normalized() + Vector((0, 0, -0.35))
        poleR = Vector((-0.3, -1, -0.8)) if t < TR else Vector((-0.3, -1, 0.15))
        tgt = hR.copy()
        for _it in range(5):                         # bent wrist: correct the IK target until the tip lands on hR
            P.update(bk.arm_dirs("R", shR, tgt, pole=poleR, hand_dir=hd))
            _, mats = bk.solve(P)
            tipR = mats["hand.R"] @ Vector((0, bk.len["hand.R"] * 0.92, 0))
            err = hR - tipR
            if err.length < 0.002: break
            tgt = tgt + err
        # loaf: on the shelf / locked to the hand / on the counter
        if t < TG:
            lp = Vector(loaf_shelf); lrz = 0.0
        elif t < TR:
            lp = bk.ob.matrix_world @ (tipR - HF); lrz = _cr(loaf_rz, t)
            lp.z = max(lp.z, cz) if t > 1.25 else lp.z
        else:
            lp = bk.ob.matrix_world @ _cr(loaf_counter, t)
            lrz = _cr(loaf_rz, t)
        # weight of the bread: squash on set-down
        sq = math.exp(-((t - TR - 0.04) / 0.06) ** 2) * 0.12
        lo.scale = (0.62 * (1 + sq * 0.5), 1.05 * (1 + sq * 0.5), 0.58 * (1 - sq))
        lo.keyframe_insert("scale", frame=f)
        A.key_obj(lo, f, loc=lp - Vector((0, 0, 0.072 * sq)), rot=(0, 0, lrz))
        # ---- L arm: swings back as she turns, joins the carry, rests on the counter
        hL = _cr(K["handL"], t)
        if False:                                    # L-hand support removed: it intersected the loaf (QA)
            sup = bk.ob.matrix_world.inverted() @ lp + Vector((0.0, 0.05, -0.115))
            w = A.smooth((t - 0.84) / 0.12) * (1 - A.smooth((t - TR + 0.14) / 0.14))
            hL = hL.lerp(sup, w)
        shL = bk.posed_point(P, "upper_arm.L")
        P.update(bk.arm_dirs("L", shL, hL, pole=Vector((-0.3, 1, -0.8)) if 0.3 < t < 1.3 else Vector((-0.3, 1, 0.15))))
        # ---- face
        face = {"smile": 0.25 * (1 - A.smooth((t - 0.2) / 0.3)) + 0.18 * A.smooth((t - 3.0) / 0.3),
                "brows_down": 0.25 * A.smooth((t - 0.3) / 0.2) * (1 - A.smooth((t - 1.4) / 0.2)),
                "brows_up": 0.45 * A.smooth((t - 1.45) / 0.2),
                "sad": 0.65 * A.smooth((t - 1.45) / 0.25),
                "jaw_open": 0.18 * exhale, "mouth_O": 0.35 * exhale}
        face = face_mix(lipsync(env, t, l0), blink_face(t, [0.30, 1.02, 2.95]), face)
        bk.key(P, f, face)
    bk.finish(); A.set_constant(lo)
    eye = bk.ob.matrix_world @ Vector(bk.mesh.get("eye_world", (0.1, 0, 1.46)))
    camp = L(1.6, 1.0, 1.42)
    cam = camera("CAM090", 28, camp, L(-0.15, 0.2, 1.18), fstop=4.0)
    for (f, dp, look) in ((1, (0, 0, 0), (-0.1, 0.15, 1.16)), (18, (-0.03, 0.03, 0.0), (-0.3, 0.26, 1.2)),
                          (36, (0.02, -0.03, 0.0), (0.05, 0.05, 1.14)), (nframes("090"), (-0.12, -0.06, -0.02), (0.12, 0.0, 1.16))):
        key_cam(cam, f, camp + Vector(dp), L(*look), focus=(Vector(L(0, 0.1, 1.3)) - (camp + Vector(dp))).length)
    light("BakerKey", "AREA", L(1.5, -1.2, 1.9), 70, (1.0, 0.62, 0.3), 0.8, target=eye)
    light("BakerRim", "SPOT", L(-1.4, -1.6, 2.2), 70, (1.0, 0.55, 0.25), 0.1, target=eye)
    light("BakerCold", "AREA", L(2.6, 1.4, 1.6), 20, (0.5, 0.6, 1.0), 1.0, target=eye)
    light("ShelfFill", "AREA", L(-0.1, 1.0, 2.0), 25, (1.0, 0.7, 0.4), 0.8, target=L(shx, shy, 1.2))


def shot_100(sc, test):
    """CU Mara: pride swallowed - jaw tight, then a forced smile; eyes don't smile. 'Come along, darling.'
    Elias's shoulder (rust scarf) soft in the foreground; cold street behind."""
    frs = frames("100")
    mara = hero("mara", 2048, (0.8, 0.9)); el = hero("elias", 1024)
    mloc = W(-1, 31.2, 0.55, 0.0)
    place(mara, mloc, -78)               # turned to her son (and the lens behind him)
    place(el, W(-1, 30.25, 0.75, 0.0), 102)
    for nm in ("Bakery_scale",):
        o = bpy.data.objects.get(nm)
        if o: o.hide_render = True
    env = A.audio_env(os.path.join(DLG, "100_mara_take3.mp3"))
    l0 = 1.6
    eye = mara.ob.matrix_world @ Vector(mara.mesh.get("eye_world", (0.12, 0, 1.477)))
    camp = W(-1, 29.55, 0.92, 1.22)
    cam = camera("CAM100", 85, camp, eye + Vector((0, 0, -0.06)), fstop=2.0)
    for f in frs:
        t = T(f)
        P = A.stand_pose(mara, t, tired=0.2, breathe=1.2)
        look_down = A.smooth((t - 1.1) / 0.4)
        P["head"] = [P["head"], ("nod", 4 + 18 * look_down), ("turn", -6 * look_down), ("tilt", 5 * look_down)]
        P["neck"] = [P["neck"], ("nod", 5 * look_down)]
        # she takes his hand (left hand down toward him)
        sh = mara.posed_point(P, "upper_arm.L")
        hand_w = el.ob.matrix_world @ Vector((0.05, -0.2, 0.55))
        P.update(mara.arm_dirs("L", sh, sh.lerp(to_local(mara, hand_w), 0.2 + 0.8 * A.smooth((t - 0.9) / 0.6)), pole=Vector((-0.3, 0.4, -1))))
        tight = 1 - A.smooth((t - 0.9) / 0.5)
        smile = A.smooth((t - 1.0) / 0.5) * 0.75
        face = face_mix(lipsync(env, t, l0), blink_face(t, [0.5, 3.1]),
                        {"sad": 0.55 + 0.2 * tight, "brows_down": 0.35 * tight, "smile": smile, "mouth_wide": 0.2 * tight})
        mara.key(P, f, face)
    mara.finish()
    for f in frs:
        t = T(f)
        P = A.stand_pose(el, t, tired=0.2)
        P["head"] = [P["head"], ("nod", -22), ("turn", 4)]
        sh = el.posed_point(P, "upper_arm.R")
        P.update(el.arm_dirs("R", sh, sh + Vector((0.05, -0.08, -0.25 + 0.1 * A.smooth((t - 1.2) / 0.5))), pole=Vector((0, -1, -1))))
        el.key(P, f, blink_face(t, [1.9]))
    el.finish()
    light("MaraColdKey", "AREA", W(-1, 29.0, 2.6, 1.8), 60, (0.45, 0.6, 1.0), 1.2, target=eye)
    light("MaraWarmRim", "SPOT", W(-1, 32.4, -1.6, 1.9), 80, (1.0, 0.58, 0.25), 0.1, target=eye)
    for f in (1, nframes("100")):
        u = (f - 1) / (nframes("100") - 1)
        key_cam(cam, f, camp + Vector((0.0, 0.04 * u, 0.0)), eye + Vector((0, 0, -0.06)))


# ------------------------------------------------------------------ QA: penetration check (090)
def _aabb(o):
    vs = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return (Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs))),
            Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs))))


def _box_bvh(lo, hi):
    from mathutils.bvhtree import BVHTree
    vs = [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return BVHTree.FromPolygons(vs, fs)


def penetration_check_090(sc, frs, out_path, tol=0.01):
    """per frame: BVHTree overlap of the baker's evaluated (deformed) mesh against the counter (top, body, back lip),
    the shelf boards/posts, the hero loaf and the shelf loaves; penetration depth = deepest baker vertex inside the
    obstacle solid (boxes: distance to the nearest face; loaves: ellipsoid radial depth).  Fails above `tol`."""
    import numpy as np
    from mathutils.bvhtree import BVHTree
    side = -1; uh0, uh1 = 26 + 4.5, 26 + 8 - 0.3; cl = uh1 - uh0
    Wv = lambda u, v, z: W(side, u, v, z)
    boxes = {}
    ct = bpy.data.objects.get("Bakery_counter_top")
    if ct: boxes["counter_top"] = _aabb(ct)
    c = Wv((uh0 + uh1) / 2, -0.25, COUNTER_Z / 2 - 0.03)
    boxes["counter_body"] = (c - Vector((0.3, cl / 2, (COUNTER_Z - 0.06) / 2)), c + Vector((0.3, cl / 2, (COUNTER_Z - 0.06) / 2)))
    c = Wv((uh0 + uh1) / 2, -0.58, COUNTER_Z + 0.03)
    boxes["counter_lip"] = (c - Vector((0.03, cl / 2, 0.03)), c + Vector((0.03, cl / 2, 0.03)))
    for o in bpy.data.objects:
        if o.name.startswith("BakerShelf"): boxes[o.name] = _aabb(o)
    loaves = [o for o in bpy.data.objects if o.name.startswith("ShelfLoaf_") or o.name == "HeroLoaf"]
    bk_mesh = bpy.data.objects["baker"]
    gi_hand = bk_mesh.vertex_groups["hand.R"].index
    hand_idx = np.array([v.index for v in bk_mesh.data.vertices
                         if v.groups and max(v.groups, key=lambda g: g.weight).group == gi_hand])
    gaps = []; gap_tol = 0.015
    lines = []; worst_all = 0.0; fails = 0
    for f in frs:
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        ev = bk_mesh.evaluated_get(dg); me = ev.to_mesh()
        n = len(me.vertices); co = np.empty(n * 3, dtype=np.float64); me.vertices.foreach_get("co", co)
        M = np.array(ev.matrix_world); P = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        bvh = BVHTree.FromPolygons([Vector(p) for p in P], [tuple(p.vertices) for p in me.polygons])
        ev.to_mesh_clear()
        hits = []
        for nm, (lo, hi) in boxes.items():
            lo_ = np.array(lo); hi_ = np.array(hi)
            ins = np.all((P > lo_) & (P < hi_), axis=1)
            d = 0.0
            if ins.any():
                Q = P[ins]; d = float(np.max(np.min(np.concatenate([Q - lo_, hi_ - Q], axis=1), axis=1)))
            ov = len(bvh.overlap(_box_bvh(lo, hi)))
            if d > 0 or ov: hits.append((d, nm, ov))
        for o in loaves:
            Mi = np.array(o.matrix_world.inverted())
            L_ = (P @ Mi[:3, :3].T + Mi[:3, 3]) / 0.12
            r = np.linalg.norm(L_, axis=1); ins = r < 1.0
            d = 0.0
            if ins.any():
                semi = 0.12 * min(o.scale)
                d = float(np.max((1.0 - r[ins]) * semi))
            if d > 0:
                gi = int(np.flatnonzero(ins)[np.argmax((1.0 - r[ins]))])
                vg = bk_mesh.data.vertices[gi].groups
                gname = bk_mesh.vertex_groups[max(vg, key=lambda g: g.weight).group].name if len(vg) else "?"
                hits.append((d, f"{o.name}<{gname}>", 0))
        t = T(f); held = 0.70 <= t <= 2.86
        if held:
            o = bpy.data.objects["HeroLoaf"]
            Mi = np.array(o.matrix_world.inverted()); Sv = np.array(o.scale)
            Lh = (P[hand_idx] @ Mi[:3, :3].T + Mi[:3, 3]) / 0.12
            rh = np.linalg.norm(Lh, axis=1); k = int(np.argmin(rh))
            gap = (rh[k] - 1.0) / rh[k] * float(np.linalg.norm(Sv * Lh[k])) * 0.12
            if gap > gap_tol: hits.append((gap, "GAP_hand_to_loaf", 0))
            gaps.append((f, gap))
        lf = bpy.data.objects.get("HeroLoaf")
        if lf:
            lev = lf.evaluated_get(dg); lme = lev.to_mesh()
            LP = np.array([tuple(lev.matrix_world @ v.co) for v in lme.vertices]); lev.to_mesh_clear()
            for nm, (lo, hi) in boxes.items():
                lo_ = np.array(lo); hi_ = np.array(hi)
                ins = np.all((LP > lo_) & (LP < hi_), axis=1)
                if ins.any():
                    Q = LP[ins]; d = float(np.max(np.min(np.concatenate([Q - lo_, hi_ - Q], axis=1), axis=1)))
                    hits.append((d, "LOAF_in_" + nm, 0))
        hits.sort(reverse=True)
        gtxt = f" gap {gaps[-1][1] * 100:+.2f}cm" if gaps and gaps[-1][0] == f else ""
        worst = hits[0][0] if hits else 0.0
        pen = max([d for d, nm, _ in hits if not nm.startswith("GAP")] or [0.0])
        worst_all = max(worst_all, pen); bad = pen > tol or any(nm.startswith("GAP") for _, nm, _ in hits); fails += bad
        lines.append(f"f{f:03d} {'FAIL' if bad else 'ok  '} max {worst * 100:5.2f} cm{gtxt}  " +
                     ", ".join(f"{nm} {d * 100:.2f}cm/ov{ov}" for d, nm, ov in hits[:4]))
    import json
    fixp = os.path.join(HERE, "090_contact_fix.json")
    fix = {int(k): v for k, v in json.load(open(fixp)).items()} if os.path.exists(fixp) else {}
    for f, g in gaps:
        fix[f] = round(fix.get(f, 0.0) - (g - 0.005), 4)       # aim for 5 mm of air between mitten and crust
    json.dump({str(k): v for k, v in sorted(fix.items())}, open(fixp, "w"), indent=0)
    head = (f"PENETRATION + CONTACT CHECK 090: {len(frs)} frames, penetration tol {tol * 100:.1f} cm, hand-loaf gap tol "
            f"{gap_tol * 100:.1f} cm while held/on loaf (f18-f69), fails {fails}, worst penetration {worst_all * 100:.2f} cm")
    txt = head + "\n" + "\n".join(lines) + "\n"
    open(out_path, "w").write(txt); print(txt, flush=True)
    return fails


SHOTS = {"030": shot_030, "040": shot_040, "050": shot_050, "060": shot_060, "070": shot_070, "080": shot_080,
         "090": shot_090, "100": shot_100}


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    shot = a[0]
    test = "--test" in a
    pct = int(a[a.index("--pct") + 1]) if "--pct" in a else 100
    samples = int(a[a.index("--samples") + 1]) if "--samples" in a else 8
    t0 = time.time()
    sc = open_set()
    render_setup(sc, shot, samples, pct)
    frs = list(frames(shot))
    animate_idle_extras(frs)
    atmosphere(shot)
    SHOTS[shot](sc, test)
    if shot not in ("030", "050", "060") and not ("--check" in a and "--norender" in a):          # close shots: frozen mid-stride extras in the background walk too
        bpy.context.view_layer.update(); sc.frame_set(1)
        left = [o for (o, nm, pose) in static_instances() if pose in ("walk", "carry") and not o.hide_render
                and in_view(sc.camera, o.location + Vector((0, 0, 1.0)), 0.3, 60)]
        if left:
            replace_static_walkers(Crowd(), [sc.camera], frs, maxd=60, maxn=12)
    print(f"SETUP {shot} {time.time() - t0:.1f}s", flush=True)
    if "--check" in a and shot == "090":
        fails = penetration_check_090(sc, frs, os.path.join(FILM, "review", "film", "shots", "090_penetration.txt"))
        if "--norender" in a or fails:
            print("CHECK_FAILS", fails); sys.exit(0 if not fails else 3)
    if "--frames" in a:
        f0, f1 = map(int, a[a.index("--frames") + 1].split("-")); sc.frame_start, sc.frame_end = f0, f1
    if "--step" in a:
        sc.frame_step = int(a[a.index("--step") + 1])
    if "--save" in a:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, f"_shot_{shot}.blend"))
    if "--norender" not in a:
        if test:
            sc.render.filepath = os.path.join(FILM, "review", "film", "_tests", f"{shot}_")
        T0 = [time.time()]
        def post(s, d=None):
            print("FRAME", s.frame_current, round(time.time() - T0[0], 1), flush=True); T0[0] = time.time()
        bpy.app.handlers.render_write.append(post)
        bpy.ops.render.render(animation=True)
    print("DONE", shot, round(time.time() - t0, 1))
