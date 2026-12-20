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
    try: e.volumetric_samples = int(os.environ.get("VOLSAMP", "24"))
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


SKIP_GROUND = ("Smoke", "Steam", "Fog", "Rain", "Haze", "Volume")


def ground_z(x, y, top=1.0):
    """height of the set's walkable surface under (x, y): first solid hit going down (skips volumes, rain, heroes)"""
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    o = Vector((x, y, top))
    for _ in range(12):
        hit, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, o, Vector((0, 0, -1)), distance=top + 1.0)
        if not hit: return 0.0
        if ob.name.startswith(SKIP_GROUND) or ob.parent and ob.parent.type == "ARMATURE" or ob.hide_render or nrm.z < 0.5:
            o = loc + Vector((0, 0, -0.002)); continue
        return loc.z
    return 0.0


def place(R_, loc, heading_deg):
    loc = Vector(loc)
    sole = min(v.co.z for v in R_.mesh.data.vertices) if R_.mesh else 0.0     # lowest shoe vertex relative to the rig origin
    gz = ground_z(loc.x, loc.y) - sole + 0.003
    if abs(gz - loc.z) > 0.005:
        print(f"GROUND {R_.ob.name}: z {loc.z:.3f} -> {gz:.3f} (feet were {'in' if gz > loc.z else 'above'} the set)", flush=True)
        loc.z = gz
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


def kv(t, pts):
    """acting curve: (time, value) keys, eased (smoothstep) between successive keys; author overshoot as extra keys"""
    if t <= pts[0][0]: return pts[0][1]
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t <= t1: return v0 + (v1 - v0) * A.smooth((t - t0) / max(1e-6, t1 - t0))
    return pts[-1][1]


def wob(t, seed, amp=1.0):
    """low-frequency organic drift (sum of incommensurate sines) - keeps a held pose alive"""
    return amp * (0.55 * math.sin(t * 1.7 + seed) + 0.3 * math.sin(t * 3.1 + seed * 2.3) + 0.15 * math.sin(t * 5.3 + seed * 0.7))


def sg_(s):
    return 1 if s == "L" else -1


def spread_arms(P, out=0.42, fwd=0.1):
    """hanging arms clear of a wide coat/hips (v2 penetration fix): upper arm out to the side, forearm/hand follow"""
    for s in "LR":
        P[f"upper_arm.{s}"] = (fwd, out * sg_(s), -1)
        P[f"forearm.{s}"] = (fwd + 0.15, (out - 0.08) * sg_(s), -1)
        P[f"hand.{s}"] = (fwd + 0.12, (out - 0.14) * sg_(s), -1)


def bump(t, t0, up, hold, down):
    return A.smooth((t - t0) / up) * (1 - A.smooth((t - t0 - up - hold) / down))


SILL_DZ = float(os.environ.get("SILL_DZ", "0.062"))
TUMMY_X = float(os.environ.get("TUMMY_X", "0.195"))


def shot_070(sc, test):
    """MCU from inside the bakery window (bread soft in the foreground): Elias presses close, eyes go wide and lock on the
    bread, slow blink, swallow; stomach growls -> hand to tummy, hunch; embarrassed glance up at his mother.  v2 acting:
    anticipation, overshoot/settle, head saccades, blinks on head turns, quick hungry breathing, no holds > ~0.5 s."""
    frs = frames("070")
    el = hero("elias", 2048); mara = hero("mara", 1024, (0.7, 0.85))
    eloc = W(-1, 28.0, 0.52, 0.0)      # v2: close enough to put a palm on the window glass (x = -4.85)
    place(el, eloc, 180)     # facing -X world = toward the bakery window
    place(mara, W(-1, 28.55, 1.05, 0.0), 180 + 15)
    eye = el.ob.matrix_world @ Vector(el.mesh.get("eye_world", (0.1, 0, 0.93)))
    aim = eye + Vector((0, 0, 0.0))
    cam = camera("CAM070", 78, W(-1, 28.08, -1.6, 1.22), aim, fstop=2.0)
    cam.data.dof.focus_distance = (eye - cam.location).length - 0.12
    for f in frs:
        t = T(f)
        P = A.stand_pose(el, t, tired=0.05, breathe=0.0)
        # quick, shallow hungry breathing (~2.1 s), held during the swallow, a catch on the growl
        br = math.sin(2 * math.pi * t / 2.1) * (1 - 0.8 * bump(t, 1.55, 0.1, 0.25, 0.15))
        # press close: anticipation back (0-0.25), surge in with overshoot (0.55), settle (0.8); recoil a hair on the growl
        lean = kv(t, [(0, 0), (0.22, -3.5), (0.55, 11), (0.8, 8.5), (2.0, 9.5), (2.25, 6), (2.6, 13), (2.95, 10), (3.5, 9)])
        push = kv(t, [(0, 0), (0.22, -0.015), (0.55, 0.06), (0.8, 0.05), (3.5, 0.045)])
        P["@root"] = Vector(P["@root"]) + Vector((push, 0, 0.004 * br - 0.02 * bump(t, 2.15, 0.2, 0.5, 0.4)))
        for s in "LR":
            P.update(el.leg_dirs(s, el.hipj[s] + Vector(P["@root"]), el.ankle[s].copy()))
        growl = bump(t, 2.05, 0.3, 0.9, 0.4)                     # hand on tummy
        jolt = bump(t, 1.98, 0.05, 0.0, 0.18)                    # the growl hits the body first
        hunch = kv(t, [(0, 0), (2.0, 0), (2.12, 0.6), (2.35, 1.15), (2.55, 1.0), (3.5, 0.85)])
        # eye darts across the loaves = head saccades (the painted eyes have no aim control): fast move, hold, drift
        dart = kv(t, [(0, 0), (0.62, 0), (0.68, 3.0), (0.92, 3.4), (0.98, -2.2), (1.22, -2.6), (1.28, 0.8), (1.6, 0.4), (3.5, 0)])
        swallow = bump(t, 1.55, 0.12, 0.08, 0.2)
        # embarrassed glance: anticipation dip (2.55), head leads up/turn to mum (2.95) with overshoot, settle
        g_turn = kv(t, [(0, 0), (2.55, 3), (2.92, -44), (3.1, -38), (3.5, -40)])   # - = toward +Y world = screen-left = Mara
        g_nod = kv(t, [(0, 0), (2.55, 4), (2.92, -20), (3.1, -16.5), (3.5, -17.5)])
        P["spine"] = [P["spine"], ("lean", 0.4 * lean + 7 * hunch)]
        P["chest"] = [P["chest"], ("lean", 0.6 * lean + 9 * hunch + 4 * jolt), ("nod", -1.6 * br), ("turn", 0.25 * g_turn)]
        P["neck"] = [P["neck"], ("nod", 0.3 * lean + 5 * swallow - 6 * hunch + 0.35 * g_nod), ("turn", 0.3 * g_turn)]
        P["head"] = [P["head"], ("nod", 4 - 0.5 * lean + 6 * swallow - 3 * jolt + 0.65 * g_nod + 0.8 * wob(t, 1.0)),
                     ("turn", dart + 0.7 * g_turn + 0.8 * wob(t, 4.0)), ("tilt", -3 * swallow + 5 * hunch * (1 - A.smooth((t - 2.6) / 0.3)) + 0.6 * wob(t, 7.0))]
        for s in "LR":       # shoulders come up and forward with the hunch
            P[f"shoulder.{s}"] = [("rot", (1, 0, 0), sg_(s) * 7 * hunch), ("turn", -sg_(s) * 6 * hunch)]
        # right hand: hangs, then flies to the tummy (overshoot into the belly) as it growls; left hand to the sill/glass
        sh = el.posed_point(P, "upper_arm.R")
        rest_h = sh + Vector((0.08, -0.15, -0.34 + 0.01 * br))
        tummy = Vector((TUMMY_X, -0.05, 0.53))      # on the belly surface (v1 target was 6-7 cm inside the body)
        over = kv(t, [(0, 0), (2.25, 0), (2.35, -0.008), (2.5, 0), (3.5, 0.0)])          # presses in, settles
        over -= 0.034 * (1 - A.smooth((t - 2.3) / 0.6))           # belly surface comes forward as the hunch builds: keep contact
        over -= 0.012 * bump(t, 2.45, 0.15, 0.15, 0.2)
        _, mats_ = el.solve(P)            # the contact point rides on the posed spine, so the hunch can't fold the belly over the hand
        tummy_p = mats_["spine"] @ el.rest["spine"].inverted() @ (tummy + Vector((over, 0, 0.01 * br)))
        hp = rest_h.lerp(tummy_p, growl)
        P.update(el.arm_dirs("R", sh, hp, pole=Vector((0.3, -1, -0.4)), hand_dir=None))   # hand stays in line with the forearm: the forearm mesh rides on the hand bone, so a bent wrist drives it into the belly
        shL = el.posed_point(P, "upper_arm.L")
        press = kv(t, [(0, 0), (0.3, 0), (0.6, 1), (2.0, 1), (2.3, 0.35), (3.5, 0.3)])
        # window sill ledge: top z 0.90, front edge x -4.855, glass set back at x -5.01 (probed).  Palm rests on the ledge.
        sill_lx = el.ob.location.x - (-4.92)
        sill = Vector((sill_lx - push, 0.13, 0.90 - el.ob.location.z + SILL_DZ + 0.003 * math.sin(t * 2.3)))
        P.update(el.arm_dirs("L", shL, (shL + Vector((0.08, 0.15, -0.34))).lerp(sill, press), pole=Vector((0, 1, -0.6)),
                             hand_dir=None if press < 0.5 else Vector((1, 0.05, -0.12))))
        # face: eyes go wide (lids up, brows up), lock; slow blink; swallow; growl wince; glance with sheepish smile
        wide = kv(t, [(0, 0.2), (0.3, 0.15), (0.5, 0.75), (0.65, 0.65), (2.0, 0.55), (2.6, 0.2), (3.5, 0.2)])
        blink = max(A.blinks(t, [0.12], 0.14), A.blinks(t, [1.05], 0.5), A.blinks(t, [2.62], 0.15))
        face = {"brows_up": max(wide, kv(t, [(0, 0), (2.7, 0), (3.0, 0.6), (3.5, 0.5)])),
                "sad": kv(t, [(0, 0.1), (2.0, 0.15), (2.3, 0.45), (2.8, 0.55), (3.5, 0.5)]),
                "brows_down": 0.45 * bump(t, 2.0, 0.12, 0.25, 0.3),
                "smile": kv(t, [(0, 0), (2.8, 0), (3.1, 0.3), (3.5, 0.24)]),
                "jaw_open": 0.12 * kv(t, [(0, 0), (0.45, 0.6), (0.7, 0.4), (1.5, 0.3), (1.6, 0), (1.8, 0), (1.95, 0.15), (3.5, 0.05)]) + 0.08 * swallow,
                "mouth_O": 0.25 * bump(t, 0.4, 0.15, 0.5, 0.4),
                "blink_L": blink, "blink_R": blink}
        el.key(P, f, face)
    el.finish()
    for f in frs:
        t = T(f)
        P = A.stand_pose(mara, t, tired=0.5, breathe=1.3)
        spread_arms(P)
        P["head"] = [P["head"], ("nod", 12 + 1.5 * wob(t, 2.0)), ("turn", 10 + 3 * wob(t, 5.0) - 8 * A.smooth((t - 3.0) / 0.4))]
        P["chest"] = [P["chest"], ("turn", 2 * wob(t, 9.0))]
        mara.key(P, f, blink_face(t, [0.7, 2.3, 3.2]))
    mara.finish()
    light("BakeryGlowFace", "AREA", W(-1, 28.0, -1.2, 1.0), 55, (1.0, 0.58, 0.25), 0.8, target=eye)
    light("StreetRimCold", "SPOT", W(-1, 27.0, 3.5, 2.6), 90, (0.45, 0.6, 1.0), 0.1, target=eye)
    # slow push in, a touch of drift
    for f in (1, 30, 60, nframes("070")):
        u = (f - 1) / (nframes("070") - 1)
        key_cam(cam, f, W(-1, 28.08 - 0.04 * u + 0.006 * math.sin(6 * u), -1.6 + 0.16 * u, 1.22 + 0.004 * math.sin(5 * u)), aim)
    for fc in A.iter_fcurves(cam.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = "BEZIER"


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
    """CU Mara: pride swallowed - jaw tightens, swallow, forced smile (eyes don't smile, sad brows), looks down to Elias:
    'Come along, darling.' (jaw from 100_mara_take3 at l0).  Elias's shoulder soft in the foreground.  v2 acting."""
    frs = frames("100")
    mara = hero("mara", 2048, (0.8, 0.9)); el = hero("elias", 1024)
    mloc = W(-1, 31.2, 0.72, 0.0)        # v2: 17 cm off the counter - at 0.55 her right arm hung inside the counter cabinet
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
        P = A.stand_pose(mara, t, tired=0.2, breathe=0.0)
        spread_arms(P)
        # her right side faces the bakery counter: that arm hangs forward and in, clear of the counter and her coat
        P["upper_arm.R"] = (0.16, -0.2, -1); P["forearm.R"] = (0.42, -0.1, -1); P["hand.R"] = (0.36, -0.06, -1)
        # visible breathing: a held breath while the jaw is clenched, a deep in-breath before the line, a long out after
        br = kv(t, [(0, 0.2), (0.5, 0.5), (0.9, 0.45), (1.25, 1.0), (1.55, 0.85), (2.9, -0.4), (3.5, 0.1)]) + 0.25 * math.sin(2 * math.pi * t / 2.8)
        P["@root"] = Vector(P["@root"]) + Vector((0, 0, 0.006 * br))
        for s in "LR":
            P.update(mara.leg_dirs(s, mara.hipj[s] + Vector(P["@root"]), mara.ankle[s].copy()))
        tight = kv(t, [(0, 0.15), (0.25, 0.2), (0.55, 1.0), (0.85, 0.9), (1.1, 0.25), (1.4, 0.0)])
        swallow = bump(t, 0.82, 0.12, 0.1, 0.2)
        # head: pride lift with the clench, swallow dip, anticipation up, then leads down to Elias with overshoot/settle
        nod = kv(t, [(0, 2), (0.55, -3.5), (0.85, -2.5), (1.0, 1.5), (1.2, -2.5), (1.55, 19), (1.75, 16), (2.0, 17)])
        turn = kv(t, [(0, 0), (1.2, -3), (1.6, 7), (1.8, 5), (3.5, 6)])
        tilt = kv(t, [(0, 0), (1.25, -1), (1.7, 7), (1.9, 5.5), (3.0, 7.5), (3.5, 6.5)])
        # speech accents: head nods into the stressed syllables
        acc = A.jaw_at(env, t - 0.06, FPS, l0)
        P["spine"] = [P["spine"], ("lean", 1.5 * br * 0.3)]
        P["chest"] = [P["chest"], ("nod", -2.4 * br), ("lean", 3 * A.smooth((t - 1.3) / 0.5))]
        P["neck"] = [P["neck"], ("nod", 0.3 * nod + 4 * swallow), ("turn", 0.3 * turn)]
        P["head"] = [P["head"], ("nod", 0.7 * nod + 4 * swallow + 3.5 * acc + 0.9 * wob(t, 3.0)),
                     ("turn", 0.7 * turn + 0.9 * wob(t, 6.0)), ("tilt", tilt + 0.5 * wob(t, 8.0))]
        for s in "LR":
            P[f"shoulder.{s}"] = ("rot", (1, 0, 0), sg_(s) * (2.5 * tight + 1.5 * br))
        # she reaches her left hand down toward him (anticipation, then follow-through)
        sh = mara.posed_point(P, "upper_arm.L")
        hand_w = el.ob.matrix_world @ Vector((0.05, -0.2, 0.55))
        reach = kv(t, [(0, 0.15), (1.5, 0.12), (2.2, 1.0), (2.45, 0.93), (3.5, 0.97)])
        P.update(mara.arm_dirs("L", sh, sh.lerp(to_local(mara, hand_w), 0.15 + 0.85 * reach), pole=Vector((-0.3, 0.4, -1))))
        smile = kv(t, [(0, 0), (1.0, 0), (1.3, 0.72), (1.45, 0.62), (2.9, 0.55), (3.2, 0.38), (3.5, 0.42)])
        blink = max(A.blinks(t, [0.15], 0.15), A.blinks(t, [1.22], 0.17), A.blinks(t, [3.05], 0.16))
        face = face_mix(lipsync(env, t, l0),
                        {"sad": 0.6 + 0.15 * tight, "brows_up": kv(t, [(0, 0.15), (0.9, 0.1), (1.3, 0.45), (3.5, 0.4)]),
                         "brows_down": 0.45 * tight, "smile": smile * (1 - 0.35 * A.jaw_at(env, t, FPS, l0)),
                         "mouth_wide": 0.3 * tight, "jaw_open": 0.1 * swallow, "blink_L": blink, "blink_R": blink})
        face["jaw_open"] = face.get("jaw_open", 0) * (1 - 0.8 * tight)       # clenched jaw stays shut
        mara.key(P, f, face)
    mara.finish()
    for f in frs:
        t = T(f)
        P = A.stand_pose(el, t, tired=0.2, breathe=1.3)
        spread_arms(P, out=0.36)
        P["head"] = [P["head"], ("nod", -22 + 1.5 * wob(t, 1.5)), ("turn", 4 + 2 * wob(t, 3.5))]
        sh = el.posed_point(P, "upper_arm.R")
        P.update(el.arm_dirs("R", sh, sh + Vector((0.08, -0.15, -0.24 + 0.12 * A.smooth((t - 2.0) / 0.5))), pole=Vector((0, -1, -1))))
        el.key(P, f, blink_face(t, [1.9]))
    el.finish()
    light("MaraColdKey", "AREA", W(-1, 29.0, 2.6, 1.8), 30, (0.45, 0.6, 1.0), 1.2, target=eye)
    light("MaraWarmRim", "SPOT", W(-1, 32.4, -1.6, 1.9), 80, (1.0, 0.58, 0.25), 0.1, target=eye)
    light("MaraWarmFill", "AREA", W(-1, 29.6, -0.6, 1.6), 25, (1.0, 0.78, 0.6), 1.0, target=eye)   # v2: keeps skin from going lilac
    # slow push, tilting down a touch as she looks down
    for f in (1, 40, nframes("100")):
        u = (f - 1) / (nframes("100") - 1)
        key_cam(cam, f, camp + Vector((0.0, 0.05 * u, -0.01 * u)), eye + Vector((0, 0, -0.06 - 0.03 * A.smooth((u - 0.3) / 0.4))))
    for fc in A.iter_fcurves(cam.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = "BEZIER"


# ------------------------------------------------------------------ QA: interpenetration
PEN_BODY = ("hips", "spine", "chest", "thigh.L", "thigh.R")
PEN_HAND = ("forearm.L", "hand.L", "forearm.R", "hand.R")
PEN_FOOT = ("shin.L", "foot.L", "toe.L", "shin.R", "foot.R", "toe.R")


def _dominant_groups(mesh_ob):
    names = {g.index: g.name for g in mesh_ob.vertex_groups}
    dom = []
    for v in mesh_ob.data.vertices:
        best = max(v.groups, key=lambda g: g.weight, default=None)
        dom.append(names.get(best.group) if best else None)
    return dom


def key_name(R_):
    return R_.ob.name.split("_")[0]


def penetration_check(shot, rigs, frs, tol=0.01, report=None):
    """Per-frame BVHTree check: every hand vertex (forearm/hand groups) against every character's torso/thighs and the
    set geometry around the actors (window, sill, counter), and every hair vertex (head-weighted, below the neck joint)
    against the torso.  Inside test = nearest-surface normal sign; fails on any depth > tol (1 cm)."""
    from mathutils.bvhtree import BVHTree
    sc = bpy.context.scene
    info = []
    for R_ in rigs:
        dom = _dominant_groups(R_.mesh)
        neck_z = R_.head["neck"].z
        rest = [v.co for v in R_.mesh.data.vertices]
        hand_i = [i for i, g in enumerate(dom) if g in PEN_HAND]
        hair_i = [i for i, g in enumerate(dom) if g in ("head", "neck") and rest[i].z < R_.head["head"].z - 0.02 and abs(rest[i].x - R_.head["head"].x) > 0.0 and (rest[i].x < R_.head["head"].x - 0.02 or abs(rest[i].y - R_.head["head"].y) > 0.06)]
        body_f = [p.index for p in R_.mesh.data.polygons if all(dom[k] in PEN_BODY for k in p.vertices)]
        R_._foot = [i for i, g in enumerate(dom) if g in PEN_FOOT]
        info.append((R_, hand_i, hair_i, body_f)); R_._dom = dom
    # static set geometry near the actors
    sc.frame_set(frs[0]); dg = bpy.context.evaluated_depsgraph_get()
    cen = [R_.ob.matrix_world.translation.copy() for R_ in rigs]
    lo = Vector((min(c.x for c in cen) - 1.2, min(c.y for c in cen) - 1.2, -0.1))
    hi = Vector((max(c.x for c in cen) + 1.2, max(c.y for c in cen) + 1.2, 2.2))
    hero_obs = {R_.mesh.name for R_ in rigs}
    sv, sp = [], []
    for o in bpy.data.objects:
        if o.type != "MESH" or o.hide_render or o.name in hero_obs or o.name.startswith(("Smoke", "Steam", "Fog", "Rain", "X_")):
            continue
        if any(m.type == "ARMATURE" for m in o.modifiers):
            continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        if any(max(b[k] for b in bb) < lo[k] or min(b[k] for b in bb) > hi[k] for k in range(3)):
            continue
        oe = o.evaluated_get(dg); me = oe.to_mesh(); mw = o.matrix_world
        base = len(sv); vv = [mw @ v.co for v in me.vertices]; sv += vv
        for p in me.polygons:                       # keep a polygon if its bounds overlap the box (big sill/counter faces too)
            pv = [vv[k] for k in p.vertices]
            if all(min(v[k] for v in pv) <= hi[k] and max(v[k] for v in pv) >= lo[k] for k in range(3)):
                sp.append([base + k for k in p.vertices])
                if "--pendebug" in sys.argv and len(sp) % 400 == 1: print("PENSET", o.name, flush=True)
        oe.to_mesh_clear()
    set_bvh = BVHTree.FromPolygons(sv, sp) if sp else None
    print(f"PENCHECK {shot}: set polys near actors {len(sp)}", flush=True)

    HOR = [Vector(d) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))]
    VER = [Vector((0, 0, 1)), Vector((0, 0, -1))]

    def inside(V, idx, bvh):
        """inside = behind the nearest surface (normal sign) AND enclosed: rays in all 4 horizontal directions and at
        least one vertical direction hit the surface.  The enclosure test stops open cloth (collar undersides, coat
        hems) from flagging points that are merely 'behind' a one-sided panel."""
        out = {}
        for i in idx:
            p = V[i]
            hit = bvh.find_nearest(p, 0.08)
            if hit[0] is None or (p - hit[0]).dot(hit[1]) >= 0 or hit[3] <= tol: continue
            if all(bvh.ray_cast(p, d, 1.0)[0] is not None for d in HOR) and any(bvh.ray_cast(p, d, 1.0)[0] is not None for d in VER):
                out[i] = hit[3]
        return out
    def through(R_, V, idx, bvh):
        """thin set geometry (window glass, sill, counter edge) has no inside: a hand vertex is THROUGH it when the ray
        from its own shoulder to the vertex hits set geometry more than tol before reaching the vertex"""
        out = {}
        mw = R_.ob.matrix_world
        shs = {s_: mw @ R_.ob.pose.bones[f"{'thigh' if R_._dom[idx[0]] in PEN_FOOT else 'upper_arm'}.{s_}"].head for s_ in "LR"} if idx else {}
        for i in idx:
            s_ = "L" if R_._dom[i].endswith(".L") else "R"
            o = shs[s_]; d = V[i] - o; L_ = d.length
            if L_ < 1e-4: continue
            hit = bvh.ray_cast(o, d / L_, L_)
            if hit[0] is not None and L_ - hit[3] > tol: out[i] = L_ - hit[3]
        return out

    # baseline: vertices that already sit inside the torso in the bind pose are layered model geometry (cuffs under the
    # coat, hair tucked into the collar) - excluded, so the check measures what the ANIMATION pushes through
    for R_ in rigs: R_.ob.data.pose_position = "REST"
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for n, (R_, hand_i, hair_i, body_f) in enumerate(info):
        oe = R_.mesh.evaluated_get(dg); me = oe.to_mesh(); mw = R_.mesh.matrix_world
        V = [mw @ v.co for v in me.vertices]; bvh = BVHTree.FromPolygons(V, [list(me.polygons[i].vertices) for i in body_f])
        oe.to_mesh_clear()
        bad = set(inside(V, hand_i, bvh)) | set(inside(V, hair_i, bvh))
        info[n] = (R_, [i for i in hand_i if i not in bad], [i for i in hair_i if i not in bad], body_f)
        print(f"PENCHECK {shot}: {R_.ob.name} hand {len(hand_i)} hair {len(hair_i)} verts, {len(bad)} inside at bind pose (excluded)", flush=True)
    for R_ in rigs: R_.ob.data.pose_position = "POSE"
    if "--penframes" in sys.argv:
        f0, f1 = map(int, sys.argv[sys.argv.index("--penframes") + 1].split("-")); frs = [f for f in frs if f0 <= f <= f1]
    fails, worst = [], {}
    for f in frs:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        posed = []
        for R_, hand_i, hair_i, body_f in info:
            oe = R_.mesh.evaluated_get(dg); me = oe.to_mesh(); mw = R_.mesh.matrix_world
            V = [mw @ v.co for v in me.vertices]
            polys = [list(me.polygons[i].vertices) for i in body_f]
            oe.to_mesh_clear()
            posed.append((R_, V, BVHTree.FromPolygons(V, polys), hand_i, hair_i))
        for R_, V, _, hand_i, hair_i in posed:
            tests = [("hand", hand_i, [(o.ob.name.split("_")[0] + " body", b) for o, _, b, _, _ in posed])]
            if set_bvh: tests[0][2].append(("set/window", set_bvh))
            if set_bvh: tests.append(("feet", R_._foot, [("set/window", set_bvh)]))
            tests.append(("hair", hair_i, [(R_.ob.name.split("_")[0] + " body", next(b for o, _, b, _, _ in posed if o is R_))]))
            for part, idx, targets in tests:
                for tname, bvh in targets:
                    if tname == "set/window":
                        ins = through(R_, V, idx, bvh)
                    else:
                        ins = inside(V, idx, bvh)
                    if part == "hand" and "--pendebug" in sys.argv:
                        gap = min((h[3] for h in (bvh.find_nearest(V[i], 0.3) for i in idx) if h[0] is not None), default=None)
                        print(f"PENGAP f{f} {key_name(R_)} hand -> {tname}: closest {gap if gap is None else round(gap * 100, 2)} cm", flush=True)
                        if tname == "set/window" and key_name(R_) == "elias" and f in (1, 31):
                            pL = R_.ob.matrix_world @ R_.ob.pose.bones["hand.L"].tail
                            for dd in ((-1, 0, 0), (0, 0, -1), (-1, 0, -1)):
                                h = bvh.ray_cast(pL, Vector(dd).normalized(), 2.0)
                                print("PENPROBE", f, tuple(round(x, 3) for x in pL), dd, None if h[0] is None else (tuple(round(x, 3) for x in h[0]), round(h[3], 3)), flush=True)
                    d_max = max(ins.values(), default=0.0)
                    if d_max > tol and "--pendebug" in sys.argv:
                        i = max(ins, key=ins.get)
                        pb = R_.ob.pose.bones["hand.R"]; mw_ = R_.ob.matrix_world
                        print(f"PENDBG f{f} {key_name(R_)} {part} vs {tname}: v{i} [{R_._dom[i]}] at {tuple(round(x, 3) for x in V[i])} depth {d_max:.3f} n={len(ins)} handR head {tuple(round(x, 3) for x in mw_ @ pb.head)} tail {tuple(round(x, 3) for x in mw_ @ pb.tail)} rig {tuple(round(x,3) for x in mw_.translation)}", flush=True)
                    key = (R_.ob.name.split("_")[0], part, tname)
                    worst[key] = max(worst.get(key, 0.0), d_max)
                    if d_max > tol: fails.append((f, key, d_max))
    lines = [f"PENCHECK {shot}: {len(frs)} frames, tol {tol * 100:.0f} cm"]
    for k, v in sorted(worst.items()):
        lines.append(f"  {k[0]:7s} {k[1]:5s} vs {k[2]:12s} max depth {v * 100:5.2f} cm  {'FAIL' if v > tol else 'ok'}")
    for f, k, d in fails[:40]:
        lines.append(f"  FAIL frame {f}: {k[0]} {k[1]} in {k[2]} {d * 100:.2f} cm")
    lines.append(f"PENCHECK {shot}: {'FAIL' if fails else 'PASS'} ({len(fails)} frame-pairs over tolerance)")
    txt = "\n".join(lines); print(txt, flush=True)
    if report:
        with open(report, "w") as fh: fh.write(txt + "\n")
    return not fails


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
    RIGS = []
    _orig_hero = hero
    def hero(name, tex=2048, sat=None):            # record the shot's hero rigs for the penetration check
        r = _orig_hero(name, tex, sat); RIGS.append(r); return r
    globals()["hero"] = hero
    SHOTS[shot](sc, test)
    if (shot in ("070", "100") or "--check" in a) and "--nocheck" not in a:
        ok = penetration_check(shot, RIGS, frs, report=os.path.join(FILM, "review", "film", "_logs", f"pen_{shot}.txt") if os.path.isdir(os.path.join(FILM, "review", "film", "_logs")) else None)
        if not ok and "--force" not in a:
            print("PENCHECK FAILED - not rendering", flush=True); sys.exit(3)
    if shot not in ("030", "050", "060"):          # close shots: frozen mid-stride extras in the background walk too
        bpy.context.view_layer.update(); sc.frame_set(1)
        left = [o for (o, nm, pose) in static_instances() if pose in ("walk", "carry") and not o.hide_render
                and in_view(sc.camera, o.location + Vector((0, 0, 1.0)), 0.3, 60)]
        if left:
            replace_static_walkers(Crowd(), [sc.camera], frs, maxd=60, maxn=12)
    print(f"SETUP {shot} {time.time() - t0:.1f}s", flush=True)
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
