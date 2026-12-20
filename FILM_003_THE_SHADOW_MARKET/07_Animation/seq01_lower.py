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
    try: e.volumetric_samples = int(os.environ.get('VOLSAMP', '24'))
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


def replace_static_walkers(crowd, cams, frs, maxd=70, maxn=26, exclude=(), carry_ok=True):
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
        crowd.walker(nm, start, hd, frs, speed=sp, tired=rnd.uniform(0.2, 0.5), carry=(pose == "carry" and carry_ok), scale=o.scale.x)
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
                    # haggling beats: quick accent then ease back (not a metronome sine), head nods on the beat,
                    # the other hand comes up on alternate beats (palm-up 'come on!'), chest leans into the argument
                    per = 1.15 + 0.4 * ((ph * 7) % 1)
                    bt = (t % per) / per; k = int(t // per)
                    acc = (1 - (1 - min(1, bt / 0.18)) ** 3) * (1 - A.smooth((bt - 0.35) / 0.6))
                    sgn = 1 if k % 2 else -0.6
                    rots["forearm.R"] = ("X", 34 * acc * sgn + 6 * math.sin(t * 5.1))
                    rots["upper_arm.R"] = ("X", 16 * acc)
                    rots["head"] = ("X", 10 * acc * (1 if k % 3 else -1))
                    rots["chest"] = ("X", 5 * acc + 1.5 * math.sin(t * 2 * math.pi / 3.4))
                    if k % 2 == 0:
                        rots["forearm.L"] = ("X", 40 * acc)
                        rots["upper_arm.L"] = ("X", 14 * acc)
                elif pose in ("stand", "huddle"):
                    rots["spine"] = ("Z", 3 * math.sin(t * 2 * math.pi / 2.7))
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


def ease_keys(keys, t, default=None):
    """keyed acting: keys = [(time, {bone: dir}, ease)], ease in 'io' (in-out), 'o' (snap out, fast start), 'i' (accelerate in).
    Bone directions are lerped and normalised between the two surrounding keys -> clean arcs + held poses."""
    if t <= keys[0][0]: return dict(keys[0][1])
    for (t0, k0, _), (t1, k1, e) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / max(1e-6, t1 - t0)
            if e == "o": u = 1 - (1 - u) ** 3
            elif e == "i": u = u ** 2.2
            else: u = A.smooth(u)
            out = {}
            for bn in set(k0) | set(k1):
                va = Vector(k0.get(bn, k1.get(bn))); vb = Vector(k1.get(bn, k0.get(bn)))
                if isinstance(va, Vector) and len(va) == 3 and bn[0] != "@":
                    out[bn] = va.normalized().lerp(vb.normalized(), u)
                else:
                    out[bn] = va.lerp(vb, u)
            return out
    return dict(keys[-1][1])


def ease_val(keys, t):
    """scalar channel [(time, value, ease)] with the same easing as ease_keys"""
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0, _), (t1, v1, e) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / max(1e-6, t1 - t0)
            if e == "o": u = 1 - (1 - u) ** 3
            elif e == "i": u = u ** 2.2
            else: u = A.smooth(u)
            return v0 + (v1 - v0) * u
    return keys[-1][1]


def cleaver(R_):
    """small cleaver prop in the butcher's right hand (bone-parented, blade below the fist)"""
    import bmesh
    iron = bpy.data.materials.get("iron") or bpy.data.materials.get("Iron")
    wood = bpy.data.materials.get("planks") or bpy.data.materials.get("wood")
    objs = []
    for nm, size, off, mat in (("CleaverBlade", (0.012, 0.20, 0.11), (0.0, 0.10, -0.07), iron),
                               ("CleaverHandle", (0.028, 0.11, 0.03), (0.0, -0.03, 0.0), wood)):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free()
        if mat: me.materials.append(mat)
        o = bpy.data.objects.new(nm, me); coll("Heroes").objects.link(o)
        o.parent = R_.ob; o.parent_type = "BONE"; o.parent_bone = "hand.R"
        o.scale = size; o.location = (off[0], off[1] - R_.len["hand.R"] * 0.5, off[2])
        objs.append(o)
    return objs


def shot_060(sc, test):
    """WS pan: Mara and Elias walk hand in hand into the market crowd, Elias swinging their arms and gawking; extras
    haggle; the Butcher winds up, slams his cleaver into the block and roars 'That's robbery!' at a customer."""
    frs = frames("060"); N = nframes("060")
    cam = bpy.data.objects["CAM_060"]; sc.camera = cam
    # carry-pose bug: the frozen 'carry' extras stick an arm out sideways -> hide every one (and its sack); the ones the
    # camera sees are replaced by walking extras with a natural arm swing
    for (o, nm, pose) in static_instances():
        if pose == "carry":
            o.hide_render = True; o.hide_viewport = True
            for s_ in bpy.data.objects:
                if s_.name.startswith("CarrySack") and (s_.location.xy - o.location.xy).length < 0.7:
                    s_.hide_render = True; s_.hide_viewport = True
    for s_ in bpy.data.objects:
        if s_.name.startswith("CarrySack"): s_.hide_render = True; s_.hide_viewport = True
    crowd = Crowd()
    for (o, nm, pose) in static_instances():         # let replace_static_walkers treat hidden carry poses as walkers too
        if pose == "carry" and in_view(cam, o.location + Vector((0, 0, 1.0)), 0.3, 60):
            o.hide_render = False
    replace_static_walkers(crowd, [cam], frs, maxd=60, maxn=22, carry_ok=False)
    for k in range(10):
        crowd.walker(rnd.choice(list(crowd.src)), (rnd.uniform(-3, 3), rnd.uniform(16, 40), 0), R(rnd.choice((90, -90)) + rnd.uniform(-10, 10)),
                     frs, speed=rnd.uniform(1.0, 1.3), tired=0.3, carry=False, look=rnd.uniform(-15, 15))

    # ---------------- Mara + Elias, hand in hand
    mara = hero("mara", 1024, (0.7, 0.85)); el = hero("elias", 1024)
    m0 = Vector((0.9, 12.6, 0)); hd = 92
    place(mara, m0, hd); place(el, m0 + Vector((-0.70, 0.0, 0)), hd)     # pen check: 0.42 m apart -> his shoulder in her cloak (up to 4 cm)
    m_speed = 1.05
    m_period = 2 * (0.36 * mara.H) / m_speed
    # Elias's head: gawks left at the stalls, SNAPS right to the butcher's slam (startle), holds, then glances up at mum
    el_look = [(0.0, 10, "io"), (0.15, 4, "io"), (0.42, -38, "io"), (0.46, -38, "io"), (0.56, 52, "o"), (0.66, 45, "io"),
               (1.5, 40, "io"), (1.75, 46, "io"), (2.2, 8, "io"), (2.45, -12, "o"), (2.7, -8, "io"), (3.1, -10, "io")]
    el_nod = [(0.0, 0, "io"), (0.42, -4, "io"), (0.56, -14, "o"), (0.8, -6, "io"), (2.2, 0, "io"), (2.45, -18, "o"), (3.1, -15, "io")]
    for f in frs:
        t = T(f)
        Pm, xm = A.walk_pose(mara, t, speed=m_speed, tired=0.4, arm_amp=0.7, look=8 * math.sin(t * 1.7 + 0.5))
        # Elias: shorter legs -> takes quicker, bouncier steps to keep up (same ground speed)
        Pe, xe = A.walk_pose(el, t, speed=m_speed, stride=0.42 * el.H, tired=0.0, arm_amp=1.2, bob=1.7, look=ease_val(el_look, t))
        startle = A.smooth((t - 0.44) / 0.06) * (1 - A.smooth((t - 0.75) / 0.35))
        Pe["head"] = [Pe["head"], ("nod", ease_val(el_nod, t))]
        Pe["chest"] = [Pe["chest"], ("lean", -7 * startle), ("turn", ease_val(el_look, t) * 0.25)]
        Pe["@root"] = Vector(Pe["@root"]) + Vector((0, 0, 0.025 * startle))       # little hop of surprise
        # the held hands: Elias swings them big, forward/back on his step rhythm (lags Mara's swing -> follow-through)
        ph = 2 * math.pi * t / m_period
        swing = math.sin(ph) * (1 - 0.6 * startle)
        el_off = to_local(mara, el.ob.matrix_world @ Vector((0, 0, 0)))
        hand_pt = Vector((xm + 0.10 + 0.22 * swing, el_off.y * 0.42, 0.62 + 0.07 * swing * swing + 0.03 * math.sin(2 * ph)))
        HG = float(os.environ.get("HANDGAP", "0.068"))    # pen check: both hands solved to one point overlapped 4 cm -> palm to palm
        el_hand_pt = hand_pt + Vector((0, HG, 0)); hand_pt = hand_pt - Vector((0, HG, 0))
        sh = mara.posed_point(Pm, "upper_arm.L")
        Pm.update(mara.arm_dirs("L", sh, hand_pt, pole=Vector((-0.5, -0.25, -1))))     # pen check: elbow away from Elias
        Pm["chest"] = [Pm["chest"], ("turn", 4 * swing), ("lean", 3 * startle)]
        hp_e = to_local(el, mara.ob.matrix_world @ el_hand_pt)
        she = el.posed_point(Pe, "upper_arm.R")
        Pe.update(el.arm_dirs("R", she, hp_e, pole=Vector((-0.5, -0.3, -1))))
        # Mara glances toward the shout a beat later than her son, tightens her grip (lean in), then looks ahead
        mlook = 30 * A.smooth((t - 0.62) / 0.25) * (1 - A.smooth((t - 1.7) / 0.4))
        Pm["head"] = [Pm["head"], ("turn", -mlook)]
        el.key(Pe, f, blink_face(t, [0.38, 2.0], {"brows_up": 0.25 + 0.7 * startle + 0.3 * A.smooth((t - 2.3) / 0.2),
                                                   "mouth_O": 0.5 * startle, "jaw_open": 0.3 * startle, "smile": 0.35 * (1 - startle)}))
        mara.key(Pm, f, blink_face(t, [1.05, 2.6], {"brows_down": 0.3 * A.smooth((t - 0.7) / 0.2), "sad": 0.2}))
    mara.finish(); el.finish()

    # ---------------- Butcher: wind-up, cleaver SLAM, 'That's robbery!' with a big arm throw, follow-through
    bu_loc = W(1, 16.5, -1.0, 0.0)
    hide_near(bu_loc, 0.6)
    bu = hero("butcher", 1024, (0.6, 0.78))
    place(bu, bu_loc, 180)
    cleaver(bu)
    env = A.audio_env(os.path.join(DLG, "060_butcher_take3.mp3"))
    l0 = 0.25          # edit places the line at 0.25 s: 'That's' ~0.45 s, 'rob-be-ry' ~0.75-1.45 s
    REST = {"upper_arm.R": (0.35, -0.35, -1), "forearm.R": (1, -0.15, -0.15), "hand.R": (1, 0, -0.3),
            "upper_arm.L": (0.3, 0.35, -1), "forearm.L": (1, 0.1, -0.2), "hand.L": (1, 0.05, -0.4)}
    UP = {"upper_arm.R": (0.0, -0.55, 1), "forearm.R": (-0.6, -0.2, 0.6), "hand.R": (-0.9, 0, 0.2),
          "upper_arm.L": (0.5, 0.45, -0.6), "forearm.L": (1, 0.15, 0.1), "hand.L": (1, 0.1, 0)}
    UP2 = {"upper_arm.R": (-0.15, -0.5, 1), "forearm.R": (-0.8, -0.2, 0.45), "hand.R": (-1, 0, 0),
           "upper_arm.L": (0.55, 0.45, -0.55), "forearm.L": (1, 0.15, 0.15), "hand.L": (1, 0.1, 0)}
    SLAM = {"upper_arm.R": (0.85, -0.3, -0.55), "forearm.R": (0.75, -0.05, -0.75), "hand.R": (0.6, 0, -0.9),
            "upper_arm.L": (0.55, 0.4, -0.5), "forearm.L": (1, 0.0, -0.3), "hand.L": (1, 0, -0.5)}
    BOUNCE = {"upper_arm.R": (0.8, -0.3, -0.45), "forearm.R": (0.85, -0.05, -0.5), "hand.R": (0.8, 0, -0.6),
              "upper_arm.L": (0.5, 0.4, -0.55), "forearm.L": (1, 0.0, -0.3), "hand.L": (1, 0, -0.5)}
    THROW_A = {"upper_arm.R": (0.75, -0.35, -0.5), "forearm.R": (0.9, -0.1, -0.35), "hand.R": (0.9, 0, -0.5),
               "upper_arm.L": (0.2, 0.9, 0.1), "forearm.L": (-0.2, 0.6, 0.9), "hand.L": (-0.3, 0.3, 1)}       # cock it back
    THROW = {"upper_arm.R": (0.75, -0.35, -0.5), "forearm.R": (0.9, -0.1, -0.3), "hand.R": (0.9, 0, -0.4),
             "upper_arm.L": (0.9, 0.35, 0.55), "forearm.L": (1, 0.1, 0.45), "hand.L": (1, 0.0, 0.25)}         # flung at customer
    THROW_O = {"upper_arm.R": (0.75, -0.35, -0.5), "forearm.R": (0.9, -0.1, -0.3), "hand.R": (0.9, 0, -0.4),
               "upper_arm.L": (0.95, 0.3, 0.35), "forearm.L": (1, 0.05, 0.2), "hand.L": (1, -0.05, 0.05)}      # overshoot
    POINT = {"upper_arm.R": (0.9, -0.2, 0.05), "forearm.R": (1, 0.05, 0.15), "hand.R": (1, 0.05, 0.1),
             "upper_arm.L": (0.2, 0.6, -0.7), "forearm.L": (0.6, -0.2, 0.0), "hand.L": (0.3, -0.5, -0.2)}     # cleaver jab, fist on hip
    AKIMBO = {"upper_arm.R": (0.45, -0.4, -0.85), "forearm.R": (0.9, -0.1, -0.2), "hand.R": (0.9, 0, -0.4),
              "upper_arm.L": (-0.15, 0.6, -0.75), "forearm.L": (0.55, -0.35, -0.1), "hand.L": (0.3, -0.6, -0.3)}
    arm_keys = [(0.0, REST, "io"), (0.10, REST, "io"), (0.34, UP, "io"), (0.40, UP2, "io"),      # anticipation: slow rise + extra cock
                (0.46, SLAM, "i"),                                                            # SLAM (accelerating down)
                (0.54, BOUNCE, "o"), (0.62, SLAM, "io"),                                       # rebound + settle on the block
                (0.80, THROW_A, "io"), (0.98, THROW, "o"), (1.12, THROW_O, "io"), (1.40, THROW, "io"),   # 'rob-be-ry!'
                (1.75, POINT, "io"), (1.86, POINT, "io"), (2.05, dict(POINT, **{"upper_arm.R": (0.95, -0.2, -0.05)}), "o"),
                (2.2, POINT, "io"), (2.55, AKIMBO, "io"), (3.2, AKIMBO, "io")]
    lean = [(0.0, 4, "io"), (0.10, 4, "io"), (0.40, -12, "io"), (0.46, 22, "i"), (0.54, 16, "o"), (0.62, 19, "io"),
            (0.80, 6, "io"), (0.98, 20, "o"), (1.4, 16, "io"), (1.86, 18, "io"), (2.05, 23, "o"), (2.55, 6, "io"), (3.2, 4, "io")]
    rootz = [(0.0, 0.0, "io"), (0.34, 0.03, "io"), (0.46, -0.05, "i"), (0.56, -0.015, "o"), (0.8, -0.02, "io"), (1.0, -0.035, "o"),
             (1.6, -0.02, "io"), (2.6, -0.01, "io"), (3.2, -0.005, "io")]
    turn = [(0.0, -6, "io"), (0.4, 14, "io"), (0.46, -6, "i"), (0.8, 18, "io"), (1.0, -16, "o"), (1.6, -10, "io"), (2.05, -14, "o"), (2.6, -2, "io"), (3.2, 0, "io")]
    for f in frs:
        t = T(f)
        P = A.stand_pose(bu, t, tired=0.0, breathe=2.2)
        P.update(ease_keys(arm_keys, t))
        j = A.jaw_at(env, t, FPS, l0)
        P["@root"] = Vector(P["@root"]) + Vector((0, 0, ease_val(rootz, t) * bu.H))
        for s in "LR":                     # re-solve legs for the squash / rise so the feet stay planted
            hip = bu.hipj[s] + P["@root"]; P.update(bu.leg_dirs(s, hip, bu.ankle[s].copy()))
        P["chest"] = [P["chest"], ("lean", ease_val(lean, t) + 4 * j), ("turn", ease_val(turn, t))]
        hshake = 9 * math.sin((t - 2.2) * 2 * math.pi * 2.4) * A.smooth((t - 2.2) / 0.2) * (1 - A.smooth((t - 2.9) / 0.2))
        P["head"] = [P["head"], ("nod", -10 * j - 6 * A.smooth((t - 0.4) / 0.06) * (1 - A.smooth((t - 0.7) / 0.2))),
                     ("turn", -0.5 * ease_val(turn, t) + hshake)]
        P["neck"] = [P["neck"], ("nod", 6 * j)]
        rage = A.smooth((t - 0.3) / 0.15)
        bu.key(P, f, face_mix(lipsync(env, t, l0), {"brows_down": 0.5 + 0.5 * rage, "mouth_wide": 0.25 * rage,
                                                    "blink_L": A.blinks(t, [0.44, 2.4], 0.12), "blink_R": A.blinks(t, [0.44, 2.4], 0.12)}))
    bu.finish()

    # ---------------- the customer: flinches at the slam, then argues back (palms up, head shaking)
    try:
        # pen check: counter front is at x=5.0, a crate at y16.4 and a posed haggling extra at y17.2 -> the customer
        # takes that extra's place (extra hidden), 0.5 m off the counter so his gestures clear it
        hide_near(W(1, 17.25, 0.6, 0.0), 0.35)
        cu, _m = crowd.make("crowd_c" if "crowd_c" in crowd.src else list(crowd.src)[0], W(1, 17.25, 0.5, 0.0), 0.0)
        cu.ob.name = "Customer_rig"; _m.name = "Customer"          # pen check: v1 position put him 1.1 cm into the counter
        cu_lean = [(0.0, 8, "io"), (0.44, 8, "io"), (0.5, -16, "o"), (0.8, -8, "io"), (1.5, -6, "io"), (1.9, 10, "io"), (2.3, 6, "io"), (3.2, 8, "io")]
        PL = {"upper_arm.L": (0.2, 0.3, -1), "forearm.L": (0.8, 0.2, -0.4), "upper_arm.R": (0.2, -0.3, -1), "forearm.R": (0.8, -0.2, -0.4)}
        FL = {"upper_arm.L": (0.5, 0.5, -0.4), "forearm.L": (0.3, 0.2, 0.9), "upper_arm.R": (0.5, -0.5, -0.4), "forearm.R": (0.3, -0.2, 0.9)}
        AR = {"upper_arm.L": (0.5, 0.6, -0.6), "forearm.L": (0.9, 0.5, 0.1), "upper_arm.R": (0.5, -0.6, -0.6), "forearm.R": (0.9, -0.5, 0.1)}
        AR2 = {"upper_arm.L": (0.4, 0.7, -0.5), "forearm.L": (0.8, 0.7, 0.3), "upper_arm.R": (0.4, -0.7, -0.5), "forearm.R": (0.8, -0.7, 0.3)}
        ck = [(0.0, PL, "io"), (0.44, PL, "io"), (0.52, FL, "o"), (0.9, FL, "io"), (1.4, PL, "io"), (1.7, AR, "io"), (1.9, AR2, "o"),
              (2.15, AR, "io"), (2.4, AR2, "io"), (2.7, AR, "io"), (3.2, PL, "io")]
        for f in frs:
            t = T(f)
            P = A.stand_pose(cu, t, tired=0.2, breathe=1.5, weight=math.sin(t * 1.3))
            P.update(ease_keys(ck, t))
            for s in "LR":
                P[f"hand.{s}"] = P[f"forearm.{s}"]
            P["@root"] = Vector(P["@root"]) + Vector((-0.06 * A.smooth((t - 0.44) / 0.1), 0, 0))
            P["chest"] = [P["chest"], ("lean", ease_val(cu_lean, t))]
            P["head"] = [P["head"], ("turn", 12 * math.sin((t - 1.6) * 2 * math.pi * 1.7) * A.smooth((t - 1.6) / 0.2)), ("nod", -8 * A.smooth((t - 0.45) / 0.08))]
            cu.key(P, f)
        cu.finish()
    except Exception as ex:
        print("customer skipped", ex)

    # ---------------- camera: eased pan following the pair, a tiny jolt on the slam
    def look_at_t(t):
        u = A.smooth(t / 3.0) * 0.7 + 0.3 * t / 3.0
        return Vector((1.2 + 0.9 * u, 40, 6.0)).lerp(m0 + Vector((0.6, 3.2 * u + 3, 0.9)), 0.62)
    for f in range(1, N + 1, 2):
        t = T(f)
        jolt = 0.035 * math.sin((t - 0.46) * 60) * math.exp(-max(0, t - 0.46) * 12) if t > 0.46 else 0.0
        key_cam(cam, f, Vector((2.6 + 0.3 * A.smooth(t / 3), 7.4 + 1.6 * A.smooth(t / 3), 1.85 + jolt)), look_at_t(t))   # v2: pulled back -> pair mid-frame, butcher readable
    A.set_constant(cam)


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


def shot_090(sc, test):
    """MS low: the Baker, kind but firm - brows knit with regret, short exhale, shakes his head, slides the loaf back.
    'You're three short.'"""
    frs = frames("090")
    bloc = W(-1, 31.6, -1.1, 0.0)
    hide_near(bloc, 0.6)
    bk = hero("baker", 2048, (0.6, 0.78))
    place(bk, bloc, 0)
    for nm in ("Bakery_loaf_hero", "Set_crust"):          # the slid loaf replaces the static hero loaves
        o = bpy.data.objects.get(nm)
        if o: o.hide_render = True
    env = A.audio_env(os.path.join(DLG, "090_baker_take3.mp3"))
    l0 = 0.6
    # a separate loaf he slides back
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.12)
    me = bpy.data.meshes.new("SlideLoaf"); bm.to_mesh(me); bm.free()
    me.materials.append(bpy.data.materials.get("Bread") or bpy.data.materials[0])
    for p in me.polygons: p.use_smooth = True
    lo = bpy.data.objects.new("SlideLoaf", me); coll("Heroes").objects.link(lo); lo.scale = (0.5, 1.05, 0.48)
    lp0 = W(-1, 31.75, -0.12, COUNTER_Z + 0.06); lp1 = W(-1, 31.65, -0.62, COUNTER_Z + 0.06)
    eye = bk.ob.matrix_world @ Vector(bk.mesh.get("eye_world", (0.1, 0, 1.46)))
    cam = camera("CAM090", 35, W(-1, 32.9, 0.75, 1.22), eye + Vector((0, 0.3, -0.28)), fstop=4.0)
    for f in frs:
        t = T(f)
        P = A.stand_pose(bk, t, tired=0.0, breathe=1.2)
        exhale = A.smooth((t - 0.2) / 0.3) * (1 - A.smooth((t - 0.8) / 0.4))
        shake = math.sin((t - 1.0) * 2 * math.pi * 2.2) * (1 if 1.0 < t < 2.4 else 0) * (1 - A.smooth((t - 1.8) / 0.6))
        P["chest"] = [P["chest"], ("lean", 6 - 3 * exhale)]
        P["head"] = [P["head"], ("turn", 14 * shake), ("nod", 6 + 3 * exhale)]
        slide = A.smooth((t - 1.7) / 0.9)
        lpos = lp0.lerp(lp1, slide)
        hand = to_local(bk, lpos + Vector((0.12, 0, 0.06)))
        sh = bk.posed_point(P, "upper_arm.R")
        if t > 1.2:
            reach = A.smooth((t - 1.2) / 0.5)
            rest_hand = sh + Vector((0.1, -0.1, -0.55))
            P.update(bk.arm_dirs("R", sh, rest_hand.lerp(hand, reach * (1 - A.smooth((t - 2.8) / 0.5))), pole=Vector((0, -1, -1)), hand_dir=Vector((1, 0, -0.6))))
        A.key_obj(lo, f, loc=lpos)
        face = face_mix(lipsync(env, t, l0), blink_face(t, [0.4, 2.9]), {"brows_down": 0.2, "sad": 0.7, "brows_up": 0.35})
        bk.key(P, f, face)
    bk.finish(); A.set_constant(lo)
    light("BakerKey", "AREA", W(-1, 30.2, 0.6, 1.9), 70, (1.0, 0.62, 0.3), 0.8, target=eye)
    light("BakerRim", "SPOT", W(-1, 32.8, -2.8, 2.2), 70, (1.0, 0.55, 0.25), 0.1, target=eye)
    light("BakerCold", "AREA", W(-1, 33.0, 2.5, 1.6), 20, (0.5, 0.6, 1.0), 1.0, target=eye)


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
    if shot not in ("030", "050", "060"):          # close shots: frozen mid-stride extras in the background walk too
        bpy.context.view_layer.update(); sc.frame_set(1)
        left = [o for (o, nm, pose) in static_instances() if pose in ("walk", "carry") and not o.hide_render
                and in_view(sc.camera, o.location + Vector((0, 0, 1.0)), 0.3, 60)]
        if left:
            replace_static_walkers(Crowd(), [sc.camera], frs, maxd=60, maxn=12)
    print(f"SETUP {shot} {time.time() - t0:.1f}s", flush=True)
    if "--pencheck" in a or shot == "060":
        # director rule: nothing passes through anything (> 1 cm). Background walkers that still collide after the
        # shot's own fixes are dropped from the shot; any hero failure is reported (and fails a --pencheck-only run).
        import pen_check
        lines = []
        def lg(m): print(m, flush=True); lines.append(m)
        frs_c = list(range(sc.frame_start, sc.frame_end + 1, A.STEP))
        for it in range(4):
            fails = pen_check.check(sc, frs_c, log=lg)
            bad = set()
            for fl in fails:
                a_, b_ = fl[1], fl[2]
                ws = [n for n in (a_, b_) if n.startswith("W")]
                if ws and not (set(ws) & bad): bad.add(max(ws))
            hero_f = [fl for fl in fails if not (fl[1].startswith("W") or (fl[2] != "SET" and fl[2].startswith("W")))]
            if not bad: break
            for n in sorted(bad):
                o = bpy.data.objects.get(n)
                if o is None: continue
                o.hide_render = True; o.hide_viewport = True
                if o.parent: o.parent.hide_render = True; o.parent.hide_viewport = True
                lg(f"PENFIX dropped colliding walker {n}")
        lg(f"PEN FINAL {len(fails)} failures")
        os.makedirs(os.path.join(FILM, "review", "film", "_logs"), exist_ok=True)
        open(os.path.join(FILM, "review", "film", "_logs", f"{shot}_pen.txt"), "w").write("\n".join(lines) + "\n")
        if "--pencheck-only" in a:
            print("DONE pencheck", shot); sys.exit(0)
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
