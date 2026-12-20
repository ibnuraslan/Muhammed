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


def render_setup(sc, shot, samples=8, pct=100, res=(1280, 720)):
    sc.render.fps = FPS
    sc.frame_start = 1; sc.frame_end = nframes(shot); sc.frame_step = A.STEP
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = pct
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

    def walker(self, nm, loc, heading, frs, speed=1.1, phase=None, tired=0.3, carry=False, scale=1.0, stop=None, look=0.0,
               heavy=0.0):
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
                P, x = A.walk_pose(R_, t, speed=speed, phase=phase, tired=tired, carry=("L", "R") if carry else None, look=look,
                                   arm_amp=1.0 - 0.55 * heavy, bob=1.0 + 0.8 * heavy + (0.6 if carry else 0.0))
            if heavy or carry:
                # exhausted: rounded shoulders, head hanging, a drag in each step; sack: lean back against the weight
                per = 2 * 0.36 * R_.H / speed; ph = ((t / per + phase) % 1.0)
                sag = math.sin(4 * math.pi * ph)
                P["chest"] = [P["chest"], ("nod", 10 * heavy + 2.5 * heavy * sag - (9 if carry else 0))]
                P["neck"] = [P.get("neck", (0, 0, 1)), ("nod", 14 * heavy + 3 * sag * heavy)]
                P["head"] = [P["head"], ("nod", 8 * heavy - 2 * sag), ("tilt", 3 * heavy * math.sin(t * 0.7 + phase * 6))]
            if carry:
                for s in "LR":
                    P[f"upper_arm.{s}"] = (0.25, 0.12 * A.sg(s), -1); P[f"forearm.{s}"] = (1, -0.35 * A.sg(s), 0.55)
                    P[f"hand.{s}"] = (0.6, -0.5 * A.sg(s), 0.3)
            R_.key(P, f)
        R_.finish()
        return R_


class Traffic:
    """2D crowd-path planner: every walker's path is sampled at the shot frames as body circles (plus a sack circle in
    front for carriers) and accepted only if it never comes closer than the sum of radii to an already-accepted path and
    never touches the gate / street furniture (BVH of the set meshes at knee, hip and chest height). Nothing passes
    through anything, by construction; penetration_check.py then verifies it on the deformed meshes."""

    def __init__(self, frs, names=("Set_gateiron", "Set_wood", "Set_iron", "Set_rust", "Set_sack")):
        from mathutils.bvhtree import BVHTree
        self.frs = list(frs); self.agents = []
        V, P = [], []
        for nm in names:
            o = bpy.data.objects.get(nm)
            if not o or o.type != "MESH": continue
            mw = o.matrix_world; vs = [mw @ v.co for v in o.data.vertices]; off = len(V); V += vs
            for p_ in o.data.polygons:
                c = sum((vs[i] for i in p_.vertices), Vector()) / len(p_.vertices)
                if 0.15 < c.z < 2.2 and abs(c.x) < 6.0 and -11 < c.y < 24: P.append(tuple(i + off for i in p_.vertices))
        self.bvh = BVHTree.FromPolygons(V, P) if P else None

    def path(self, start, hd, speed_fn, carry=False, scale=1.0, stop=None, rad=0.32):
        d = Vector((math.cos(hd), math.sin(hd), 0)); out = []
        for f in self.frs:
            t = T(f); tt = min(t, stop) if stop is not None else t
            c = Vector(start) + d * (speed_fn(tt) * tt * scale)
            # body + fore/aft lobes (stride feet and swinging hands reach ~0.3 m ahead/behind) + sack in front
            circ = [(c.xy.copy(), rad * scale), ((c + d * 0.3 * scale).xy.copy(), 0.2 * scale), ((c - d * 0.3 * scale).xy.copy(), 0.2 * scale),
                    ((c + d * 0.6 * scale).xy.copy(), 0.18 * scale)]     # the walk cycle plants the lead foot ~0.4-0.7 m ahead
            if carry: circ.append(((c + d * 0.35 * scale).xy.copy(), 0.26 * scale))
            out.append(circ)
        return out

    def blocked_static(self, circ):
        if self.bvh is None: return False
        for fr in circ:
            for c, rr in fr:
                for z in (0.3, 0.75, 1.1, 1.5):
                    if self.bvh.find_nearest(Vector((c.x, c.y, z)), rr + 0.1)[0] is not None: return True   # + arm swing
        return False

    def free(self, circ, margin=0.06):
        if self.blocked_static(circ): return False
        for other in self.agents:
            for fa, fb in zip(circ, other):
                for ca, ra in fa:
                    for cb, rb in fb:
                        if (ca - cb).length < ra + rb + margin: return False
        return True

    def add(self, circ):
        self.agents.append(circ)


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


def replace_static_walkers(crowd, cams, frs, maxd=70, maxn=26, exclude=(), traffic=None):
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
        ok = False
        for attempt in range(12 if traffic else 1):
            sp = rnd.uniform(0.95, 1.25) if attempt == 0 else rnd.uniform(0.7, 1.45)
            back = sp * len(frs) * A.STEP / FPS * rnd.uniform(0.2, 0.8 if attempt else 0.5)
            side = Vector((-math.sin(hd), math.cos(hd), 0)) * (rnd.uniform(-0.4, 0.4) if attempt else 0.0)
            start = p - Vector((math.cos(hd), math.sin(hd), 0)) * back + side
            if traffic is None: ok = True; break
            circ = traffic.path(start, hd, lambda t_, s_=sp: s_, carry=(pose == "carry"), scale=o.scale.x)
            if traffic.free(circ): traffic.add(circ); ok = True; break
        if not ok: continue
        crowd.walker(nm, start, hd, frs, speed=sp, tired=rnd.uniform(0.2, 0.5), carry=(pose == "carry"), scale=o.scale.x,
                     heavy=rnd.uniform(0.3, 0.8) if traffic else 0.0)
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
def warm_paint(mesh, shadow=(0.52, 0.38, 0.37), mid=(0.88, 0.76, 0.72)):
    """the paint shader's violet shadow / lavender mid tints turn skin purple in the dim Lower City light: warm them
    (shadow band 'Mix', mid band 'Mix.001' of the final-character paint material)"""
    for sl in mesh.material_slots:
        m = sl.material
        if not m or not m.use_nodes or m.get("_warm"): continue
        for nm, col, bt in (("Mix", shadow, "MULTIPLY"), ("Mix.001", mid, "MULTIPLY"), ("Mix.017", (0.2, 0.06, 0.045), "MIX")):
            n = m.node_tree.nodes.get(nm)       # Mix.017 = open-mouth mask colour (was a purple-black)
            if n and n.type == "MIX" and n.blend_type == bt:
                next(i for i in n.inputs if i.identifier == "B_Color").default_value = (*col, 1.0)
        m["_warm"] = 1


def hero(name, tex=2048, sat=None):
    C = coll("Heroes")
    rig, mesh = A.load_hero(name, C)
    if sat:
        for sl in mesh.material_slots: desaturate(sl.material, sat[0], sat[1])
    warm_paint(mesh)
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
    traffic = Traffic(frs)
    mara_sp = lambda t_: 1.0 - 0.12 * A.smooth((t_ - 1.4) / 1.0) if t_ < 2.4 else 0.88
    traffic.add(traffic.path((0.4, -3.2, 0), R(90), mara_sp, stop=2.45, rad=0.36))
    replace_static_walkers(crowd, [cam], frs, maxd=60, traffic=traffic)
    # the tide: workers pouring out through the gate, walking away up the street; heavy, varied speeds, sacks
    placed = 0
    for k in range(400):
        if placed >= 26: break
        x = rnd.uniform(-3.0, 3.0); y = rnd.uniform(-5.0, 9.0)
        hd = R(90 + rnd.uniform(-8, 8))
        if abs(x - 0.4) < 0.8 and y < 4.0: continue    # keep a lane around Mara so she reads in the tide
        carry = rnd.random() < 0.3
        sp = rnd.uniform(0.75, 1.0) if carry else rnd.choice((rnd.uniform(0.8, 1.0), rnd.uniform(1.0, 1.25), rnd.uniform(1.25, 1.45)))
        circ = traffic.path((x, y - 3.5, 0), hd, lambda t_, s_=sp: s_, carry=carry)
        if not traffic.free(circ): continue
        traffic.add(circ); placed += 1
        crowd.walker(rnd.choice(list(crowd.src)), (x, y - 3.5, 0), hd, frs, speed=sp,
                     tired=rnd.uniform(0.45, 0.75), carry=carry, heavy=rnd.uniform(0.5, 1.0))
    print("TRAFFIC tide placed", placed, "agents", len(traffic.agents), flush=True)
    mara = hero("mara", 1024, (0.7, 0.85))
    place(mara, (0.4, -3.2, 0), 90)
    # beats: walk out 0-2.4 (slowing) | stop + weight settle 2.4-2.9 | neck roll 2.9-3.75 | scan L 3.75-4.45
    #        scan R 4.45-5.15 | tired exhale 5.15-6.0 (chest rises, shoulders drop, head sinks)
    stop = 2.4
    def sm(t, a, b): return A.smooth((t - a) / (b - a))
    for f in frs:
        t = T(f)
        if t < stop:
            P, x = A.walk_pose(mara, t, speed=1.0 - 0.12 * sm(t, 1.4, 2.4), tired=0.6, arm_amp=0.7, bob=1.3)
            P["chest"] = [P["chest"], ("nod", 8)]
            face = blink_face(t, [1.1], {"sad": 0.25})
        else:
            P0, x = A.walk_pose(mara, stop, speed=0.88, tired=0.6)
            u = t - stop
            inhale = sm(t, 5.15, 5.45) * (1 - sm(t, 5.5, 6.0))
            drop = sm(t, 5.45, 5.95)
            P = A.stand_pose(mara, t, tired=0.6 + 0.2 * drop, breathe=1.6)
            settle = 0.03 * math.exp(-6 * u) * math.sin(9 * u) + 0.02 * math.exp(-5 * u)    # knees soak the stop
            P["@root"] = Vector((x + 0.03 * (1 - math.exp(-8 * u)), 0.01 * math.sin(t * 0.9), P["@root"].z - settle * mara.H * 0.5 + 0.008 * inhale * mara.H - 0.006 * drop * mara.H))
            for s_ in "LR":
                P.update(mara.leg_dirs(s_, mara.hipj[s_] + P["@root"], mara.ankle[s_] + Vector((x + (0.12 if s_ == "L" else -0.1), 0, 0))))
            # neck roll: tilt L -> down -> tilt R -> up, one slow circle
            rr = sm(t, 2.9, 3.75); ang = rr * 2 * math.pi; env = math.sin(math.pi * rr)
            roll_tilt = 16 * math.sin(ang) * env; roll_nod = 12 * (1 - math.cos(ang)) * 0.5 * env
            # scan: anticipation dip, look L, drift; snap to R with overshoot; settle front as she sighs
            scanL = sm(t, 3.75, 4.05); scanR = sm(t, 4.45, 4.75); back = sm(t, 5.15, 5.7)
            turn = 45 * scanL - 92 * scanR + 47 * back + 4 * math.sin(t * 2.1) * (scanL - back)
            if t > 4.45: turn += -8 * math.exp(-7 * (t - 4.75)) * math.sin(10 * (t - 4.45)) * (t > 4.6)
            dip = -5 * (sm(t, 3.6, 3.75) - sm(t, 3.75, 3.95))
            P["head"] = [P["head"], ("turn", turn * 0.65), ("tilt", roll_tilt + 3 * scanL - 3 * scanR), ("nod", roll_nod + dip + 10 * drop - 6 * inhale)]
            P["neck"] = [P["neck"], ("turn", turn * 0.35), ("tilt", roll_tilt * 0.5), ("nod", roll_nod * 0.4)]
            P["chest"] = [P["chest"], ("turn", turn * 0.15), ("nod", -7 * inhale + 9 * drop + 3 * env)]
            P["spine"] = [P["spine"], ("nod", 4 * drop)]
            for s_ in "LR":   # shoulders up with the breath in, then fall heavy; arms hang and swing a touch
                sw = 0.04 * math.exp(-4 * u) * math.sin(7 * u + (0 if s_ == "L" else 1.3)) + 0.02 * env * A.sg(s_)
                P[f"upper_arm.{s_}"] = (0.05 + sw - 0.04 * inhale, (0.2 - 0.06 * inhale + 0.04 * drop) * A.sg(s_), -1)
                P[f"forearm.{s_}"] = (0.16 + sw * 1.4, 0.1 * A.sg(s_), -1)
            face = blink_face(t, [3.0, 4.42, 5.6], {"sad": 0.35 + 0.25 * drop, "brows_up": 0.3 * (scanL + scanR) * (1 - back),
                                                     "jaw_open": 0.25 * sm(t, 5.4, 5.55) * (1 - sm(t, 5.8, 6.0)), "blink_L": 0.35 * drop, "blink_R": 0.35 * drop})
        mara.key(P, f, face)
    mara.finish()
    breath_puff(mara, [5.45])
    # the single cold gas-lamp pool she stops in (isolates her in the grey tide)
    ps = mara.ob.matrix_world @ Vector((x, 0, 0)); ps.z = 0.0
    light("MaraPool", "SPOT", ps + Vector((0.2, 0.6, 4.6)), 900, (0.55, 0.7, 1.0), 0.3, target=ps + Vector((0, 0, 0.8)))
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


def arm_to_wrist(R_, P, s, wrist, pole, hand_dir):
    """two-bone arm IK that lands the WRIST (hand bone head) exactly on `wrist` (armature space)"""
    sh = R_.posed_point(P, f"upper_arm.{s}")
    A1, A2 = R_.A1[s], R_.A2[s]
    d = wrist - sh; dist = min(max(d.length, abs(A1 - A2) + 1e-4), (A1 + A2) * 0.999)
    u = d.normalized()
    a = (A1 * A1 - A2 * A2 + dist * dist) / (2 * dist); h = math.sqrt(max(0.0, A1 * A1 - a * a))
    f = pole - pole.dot(u) * u
    f = f.normalized() if f.length > 1e-6 else Vector((0, 0, -1))
    elbow = sh + u * a + f * h
    return {f"upper_arm.{s}": elbow - sh, f"forearm.{s}": sh + u * dist - elbow, f"hand.{s}": hand_dir}


def shot_040(sc, test):
    """HAND INSERT 1, top: Elias's small fingers twist wire round a tin can into a scrap bird; the paper wing goes on.
    Rebuilt: jointed skin-toned 5-finger hands ride the rig wrists (mitten hand skin masked), modelled tin-can bird with
    printed label, folded printed-paper wings, wire collar + twisted loose end, printed scraps/card on the bench."""
    import insert040 as I
    frs = frames("040")
    c, top = strip_set_toy()
    el = hero("elias", 2048)
    # he stands at the plank (0.64 m = waist height for a 1.1 m child), stepped back off the crate, leaning in
    seat = W(1, 9.5, 0.52, 0.0)              # 4 cm further back than v1: his coat cleared the plank edge
    place(el, seat, 180)
    # per-shot set cheat: the low rusty crate behind his legs (off camera in this top-down insert) intersected his shins
    import bmesh as _bm
    for o in [bpy.data.objects.get("Set_rust")]:
        if not o: continue
        bm_ = _bm.new(); bm_.from_mesh(o.data)
        dead = [f for f in bm_.faces if (f.calc_center_median().xy - seat.xy).length < 0.45 and f.calc_center_median().z < 0.5]
        if dead: _bm.ops.delete(bm_, geom=dead, context="FACES"); bm_.to_mesh(o.data); o.data.update()
        bm_.free(); print("set cheat: removed", len(dead), "crate faces behind Elias")
    C = coll("Heroes")
    MW = el.ob.matrix_world; MWi = MW.inverted(); MW3 = MW.to_3x3()
    Fw = (MW3 @ Vector((1, 0, 0))).normalized()          # his forward (toward the street)
    Lw = (MW3 @ Vector((0, 1, 0))).normalized()          # his left
    Z = Vector((0, 0, 1))
    I.mask_rig_hands(el, cut=-0.008)
    skin = I.mat_skin(); nail = I.mat_plain("ElNail", (0.86, 0.66, 0.58), 0.35)
    HL = I.Hand("L", C, skin, nail); HR = I.Hand("R", C, skin, nail)
    B = I.build_bird(C)
    body, wl, wr, wtail = B["body"], B["wingL"], B["wingR"], B["wtail"]
    r, L = B["r"], B["L"]
    hold0 = MW @ Vector((0.34, 0.0, 0.0)); hold0.z = top + 0.05
    rest_bench = MW @ Vector((0.355, -0.01, 0.0)); rest_bench.z = top + r * 1.04
    I.bench_scraps(C, MW @ Vector((0.51, 0.0, 0.0)), top, B["paper"], B["card"])
    lay = rest_bench - Lw * 0.11 + Fw * 0.08; lay.z = top + 0.0016    # fully on the plank (its edge is ~6 cm in front of the hold)    # spare wing lies on the bench, his right side

    def bird_q(yaw_deg, roll_deg):
        fwd = (Matrix.Rotation(R(yaw_deg), 3, "Z") @ Fw).normalized()
        up = (Matrix.Rotation(R(roll_deg), 3, fwd) @ Z).normalized()
        left = up.cross(fwd)
        return Matrix((left, up, fwd)).transposed().to_quaternion()

    WING_ATT = {"L": (Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0))), Vector((r * 0.35, r * 0.92, 0.004))),
                "R": (Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0))), Vector((-r * 0.35, r * 0.92, 0.004)))}

    def wing_world(side, bq, bloc):
        m3, off = WING_ATT[side]
        return bloc + bq.to_matrix() @ off, (bq.to_matrix() @ m3).to_quaternion()

    lay_q = (Matrix.Rotation(R(-55), 3, "Z") @ Matrix(((Fw.x, Lw.x, 0), (Fw.y, Lw.y, 0), (0, 0, 1)))).to_quaternion()
    cam_look = hold0 + Vector((0, 0, -0.02)) - Lw * 0.01
    cam_look = cam_look - Fw * 0.03 - Lw * 0.0 + Z * 0.005
    cam = camera("CAM040", 60, cam_look + Fw * 0.26 - Lw * 0.1 + Z * 0.46, cam_look, fstop=8.0)
    if os.environ.get("DBG040"):
        cam.location = cam_look + Fw * 0.9 + Z * 0.5 + Lw * 0.6; cam.data.lens = 35; cam.data.dof.use_dof = False; A.look_at(cam, cam_look)
    sc.camera = cam
    # ---------------------------------------------------------------- v2 choreography (feature-acting pass)
    # beats (s): 0.0-0.3 settle+pinch | 0.3-2.0 four tight wire twists (tug each turn, bird counter-rolls)
    # 2.0-2.35 release, follow-through shake, anticipation lift | 2.35-2.7 reach + pinch the bench wing
    # 2.7-3.15 carry up (wing lags) and TRY it at a wrong angle | 3.15-3.55 pull back, ADJUST angle
    # 3.55-3.8 wind-up + SNAP on (bird jolts in the left hand) | 3.8-4.15 release, finger to wing tip
    # 4.15-5.0 test flaps x3 with decay, bird lifted in an arc to look at it
    from mathutils import Quaternion
    TOP = top
    # wire tail: a tight helix (rolling it around its axis reads as the wire twisting)
    sp0 = wtail.data.splines[0]; wtail.data.splines.remove(sp0)
    sp = wtail.data.splines.new("POLY"); NP = 48; sp.points.add(NP - 1)
    for i in range(NP):
        u = i / (NP - 1); a = u * 2 * math.pi * 5
        sp.points[i].co = (0.05 * math.cos(a) * (1 - 0.5 * u), u, 0.05 * math.sin(a) * (1 - 0.5 * u), 1)
    wtail.data.bevel_depth = 0.0009
    # the wing he fits goes on the bird's RIGHT side (his working right hand's side); the left wing is already on, on
    # the far side from the right hand, so the twisting hand never passes through it. SS = up-rotation sign of that side.
    SS = -1.0
    GRIP_L = Vector((0.004, -0.034, 0.006))     # leading edge, mid span (right-wing local)
    TIP_L = Vector((-0.010, -0.072, 0.013))     # wing tip (right-wing local)

    def seg(t, t0, t1): return A.smooth((t - t0) / (t1 - t0))

    def ring(t, t0, amp, freq=11.0, damp=7.0):
        """damped oscillation after an impulse at t0 (follow-through / settle)"""
        if t < t0: return 0.0
        u = t - t0; return amp * math.exp(-damp * u) * math.sin(freq * u)

    def mix(a_, b_, u): return tuple(lerp(x, y, u) for x, y in zip(a_, b_))

    def blend_pose(poses, ws):
        out = {}
        tot = sum(ws) or 1.0
        for k in poses[0]:
            out[k] = tuple(sum(p[k][i] * w for p, w in zip(poses, ws)) / tot for i in range(3))
        return out

    OPEN = {"index": (6, 6, 3), "middle": (8, 8, 4), "ring": (10, 10, 5), "pinky": (12, 12, 6)}
    PINCH = {"index": (34, 38, 22), "middle": (40, 48, 28), "ring": (50, 56, 32), "pinky": (56, 60, 34)}
    GRIPW = {"index": (24, 22, 10), "middle": (38, 44, 26), "ring": (52, 58, 34), "pinky": (58, 62, 36)}
    POINT = {"index": (4, 2, 0), "middle": (62, 72, 44), "ring": (68, 76, 46), "pinky": (72, 78, 48)}
    CRADLE = {"index": (30, 36, 22), "middle": (34, 40, 24), "ring": (38, 44, 26), "pinky": (42, 46, 28)}
    hand_min = [9.0, None]
    # ---- contact solver: fingers curl until they meet the can, never through it (capsule proxies of the bird)
    FR = {nm: rr for (nm, kx, ky, rr, lens) in I.FINGERS}; FR["thumb"] = 0.0085 * 1.12

    def hand_pts(H):
        M0 = Matrix.Translation(H.root.location) @ H.root.rotation_quaternion.to_matrix().to_4x4()
        out = {}
        for nm, chain in H.segs.items():
            M = M0; lst = []
            lens = [chain[1].location.y, chain[2].location.y, 0.015 if nm == "thumb" else 0.012]
            for i, o in enumerate(chain):
                M = M @ Matrix.Translation(o.location) @ o.rotation_euler.to_matrix().to_4x4()
                for u in (0.3, 0.65, 1.0): lst.append((M @ Vector((0, lens[i] * u, 0)), FR[nm] * (1 - 0.09 * i)))
            out[nm] = lst
        return out, M0

    def cap_pen(p, rad, caps):
        w = -1.0
        for a_, b_, rc in caps:
            ab = b_ - a_; L2 = ab.length_squared
            u = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, (p - a_).dot(ab) / L2))
            w = max(w, rc + rad - (p - (a_ + ab * u)).length)
        return w

    def solve_hand(H, curls, thumb, kw, caps, tol=0.004):
        ks = {k: 1.0 for k in list(curls) + ["thumb"]}
        def apply():
            H.pose({k: tuple(5 + (x - 5) * ks[k] for x in v) for k, v in curls.items()},
                   thumb=tuple(5 + (x - 5) * ks["thumb"] for x in thumb), **kw)
        def pen(nm):
            apply(); return max(cap_pen(p, rr, caps) for p, rr in hand_pts(H)[0][nm])
        for nm in ks:
            if pen(nm) <= tol: continue
            lo, hi = 0.0, 1.0
            for _ in range(7):
                ks[nm] = 0.5 * (lo + hi)
                if pen(nm) <= tol: lo = ks[nm]
                else: hi = ks[nm]
            ks[nm] = lo
        apply()
        P_, _ = hand_pts(H)
        return max(cap_pen(p, rr, caps) for v in P_.values() for p, rr in v)

    def bird_caps(bl_, fwd_, up_):
        return [(bl_ - fwd_ * (L / 2 + 0.002), bl_ + fwd_ * (L / 2 + 0.002), r * 1.05),
                (bl_ + fwd_ * (L / 2 + 0.012) + up_ * 0.004, bl_ + fwd_ * (L / 2 + 0.012) + up_ * 0.004, 0.0165)]
    PALM_PTS = [Vector((x, y, -0.013)) for x in (-0.016, 0.0, 0.016) for y in (0.012, 0.03, 0.05)] + [Vector((0.0, 0.008, -0.016))]

    def worst_info(H, caps):
        P_, M0 = hand_pts(H)
        pts = [q for v in P_.values() for q in v] + [(M0 @ q, 0.0) for q in PALM_PTS]
        best = (-1.0, None)
        for p_, rr in pts:
            for a_, b_, rc in caps:
                ab = b_ - a_; L2 = ab.length_squared
                u = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, (p_ - a_).dot(ab) / L2))
                c_ = a_ + ab * u; dd = (p_ - c_).length; pen = rc + rr - dd
                if pen > best[0]: best = (pen, (p_ - c_).normalized() if dd > 1e-6 else Vector((0, 0, 1)))
        return best
    pen_log = [0.0]
    hold_base = hold0.copy(); hold_base.z = TOP + 0.085     # bird held well clear of the plank
    for f in frs:
        t = T(f)
        P = A.stand_pose(el, t, tired=0.2, breathe=1.0)
        lean = 0.04 * seg(t, 2.7, 3.2) - 0.05 * seg(t, 4.1, 4.5)
        P["spine"] = (0.22 + lean, 0, 1); P["chest"] = (0.32 + lean, 0, 1); P["neck"] = (0.45, 0, 1)
        head_turn = -14 * (seg(t, 2.05, 2.35) - seg(t, 2.65, 2.95)) + 4 * math.sin(t * 1.3)
        P["head"] = [(0.9 - 0.25 * seg(t, 4.1, 4.5), 0, 1), ("turn", head_turn)]
        # ---- phases
        tw_u = seg(t, 0.3, 2.0) if t < 2.0 else 1.0
        tw_a = 2 * math.pi * 4 * ((t - 0.3) / 1.7 if 0.3 <= t < 2.0 else (0.0 if t < 0.3 else 1.0))
        twisting = 0.3 <= t < 2.0
        tw_env = seg(t, 0.25, 0.45) * (1 - seg(t, 1.85, 2.05))
        snap_t = 3.68
        flap_on = t >= 4.15
        fu = max(0.0, t - 4.2)
        flap = (32 * math.exp(-1.6 * fu) * max(0.0, math.sin(fu * 2 * math.pi * 2.6))) if flap_on else 0.0
        flap += 6 * seg(t, 4.1, 4.25) * (1 - seg(t, 4.85, 5.0))
        # ---- bird (in the left hand): counter-roll with each twist, jolt at the snap, lifted for the test flap
        lift = seg(t, 4.05, 4.55)
        bl = hold_base + Vector((0, 0, 0.004 * math.sin(t * 2.3))) - Lw * 0.003 * math.sin(t * 3.1)
        bl += Z * 0.035 * lift + Fw * 0.025 * lift - Lw * 0.015 * lift
        bl += Z * 0.006 * math.sin(fu * 2 * math.pi * 2.6) * math.exp(-1.6 * fu) * (1 if flap_on else 0)
        bl += -Lw * 0.004 * math.sin(tw_a) * tw_env                    # tug of each turn pulls the bird
        jolt = ring(t, snap_t, 0.006)
        roll = -9 * math.sin(tw_a) * tw_env + 600 * ring(t, snap_t, 0.006) * 0.0 + 900 * jolt / 1.0 * 0.01
        yaw = 6 * math.sin(t * 1.4) - 18 * seg(t, 2.6, 3.0) * (1 - seg(t, 3.9, 4.2)) + 10 * lift
        pitch_lift = 6 * lift
        bq = bird_q(yaw, roll - 8)
        bq = Quaternion((bq.to_matrix() @ Vector((1, 0, 0))), R(-pitch_lift)) @ bq
        bm3 = bq.to_matrix()
        bl += -(bm3 @ Vector((0, 1, 0))) * jolt                          # snap pushes the can down into the palm
        up = bm3 @ Vector((0, 1, 0)); fwd = bm3 @ Vector((0, 0, 1)); lft = bm3 @ Vector((1, 0, 0))
        neck = bl + fwd * (L / 2 - 0.006) + up * r * 1.05
        wing_on, wing_on_q = wing_world("R", bq, bl)
        hinge = fwd
        # ---- right hand target (pinch point between index and thumb tips)
        tail_len = lerp(0.034, 0.012, tw_u)
        ddir = (up + 0.55 * (lft * math.cos(tw_a) + fwd * math.sin(tw_a)) * tw_env).normalized()
        tug = 0.003 * max(0.0, math.sin(2 * tw_a)) * tw_env
        p_twist = neck + ddir * (tail_len + tug)
        wing_pick = lay + q_world_off(lay_q, GRIP_L) if False else lay + lay_q.to_matrix() @ GRIP_L
        # "try": wing held near the slot but 28 deg off and 1.2 cm proud; "adjust": rotate into the slot
        q_try = Quaternion(fwd, R(28 * SS)) @ Quaternion(up, R(-18)) @ wing_on_q
        q_adj = Quaternion(fwd, R(-6)) @ wing_on_q
        p_try = wing_on + up * 0.012 - lft * 0.004 * SS + Fw * 0.006
        p_adj = wing_on + up * 0.007
        p_wind = wing_on + up * 0.010 + lft * 0.006 * SS                    # anticipation before the snap
        if t < 2.0:
            pinch = p_twist
        elif t < 2.35:                                                  # release + shake + lift (anticipation)
            u = seg(t, 2.0, 2.35)
            pinch = neck + up * 0.012 + (up * 0.04 + Fw * 0.01 - Lw * 0.02) * math.sin(math.pi * u * 0.5) + Fw * 0.004 * math.sin(t * 40) * (1 - u)
            pinch = pinch.lerp(wing_pick + Z * 0.05, u * u)
        elif t < 2.7:                                                   # swoop down onto the wing (arc)
            u = seg(t, 2.35, 2.62)
            pinch = (wing_pick + Z * 0.05).lerp(wing_pick + Z * 0.002, u) + Fw * 0.012 * math.sin(math.pi * u)
        else:
            pinch = None                                                # wing-driven below
        # wing (left) pose in the world
        if t < 2.62:
            wq = lay_q; wloc_grip = wing_pick
        elif t < 3.15:                                                  # carry up, lagging + fluttering
            u = seg(t, 2.62, 3.1)
            wloc_grip = (wing_pick + Z * 0.002).lerp(p_try + q_try.to_matrix() @ GRIP_L, u) + Z * 0.035 * math.sin(math.pi * u)
            wq = lay_q.slerp(q_try, seg(t, 2.7, 3.15))
            wq = Quaternion(Fw, R(10 * math.sin(t * 30) * (1 - u))) @ wq
        elif t < 3.55:                                                  # try -> pull back -> adjust
            u = seg(t, 3.15, 3.55)
            back = math.sin(math.pi * u) * 0.008
            wq = q_try.slerp(q_adj, u)
            gp = p_try.lerp(p_adj, u) + up * back
            wloc_grip = gp + wq.to_matrix() @ GRIP_L
            wq = Quaternion(fwd, R(4 * math.sin(t * 22) * math.sin(math.pi * u))) @ wq
        elif t < snap_t:                                                # wind up
            u = seg(t, 3.55, snap_t)
            wq = q_adj.slerp(Quaternion(fwd, R(-10)) @ wing_on_q, u)
            gp = p_adj.lerp(p_wind, u)
            wloc_grip = gp + wq.to_matrix() @ GRIP_L
        else:                                                           # SNAP: on, with a little overshoot ring
            ov = ring(t, snap_t, 14.0, 22.0, 9.0)
            wq = Quaternion(hinge, R(SS * (ov + flap))) @ wing_on_q
            wloc_grip = wing_on + wq.to_matrix() @ GRIP_L
        held_wing = 2.62 <= t < snap_t
        if pinch is None:
            if t < 3.85:
                pinch = wloc_grip + up * 0.0
            elif t < 4.15:                                             # release, open, slide to the wing tip
                u = seg(t, 3.85, 4.15)
                tipw = wing_on + wq.to_matrix() @ TIP_L
                pinch = wloc_grip.lerp(tipw - up * 0.004, u) + up * 0.012 * math.sin(math.pi * u)
            else:                                                      # index lifts the wing tip: flaps
                tipw = wing_on + wq.to_matrix() @ TIP_L
                pinch = tipw - up * 0.005
        # ---- right hand wrist from the pinch point
        reachR = seg(t, 2.0, 2.4) * (1 - seg(t, 2.6, 2.9))
        wR = pinch - Lw * 0.06 - Fw * 0.05 + Z * (0.012 + 0.01 * reachR + 0.02 * seg(t, 3.9, 4.2))
        fR = (pinch + Z * 0.004 - wR).normalized()
        dR = (Z * 1.0 - Lw * 0.45).normalized()
        roll_tw = 38 * math.sin(tw_a) * tw_env
        dR = Matrix.Rotation(R(roll_tw), 3, fR) @ dR
        # ---- left hand: palm up under the can, fingers wrapping its sides
        wL = bl - Fw * 0.055 + Lw * 0.03 - Z * (r + 0.016)
        fL = (Fw * 1.0 - Lw * 0.45 + Z * 0.08).normalized()
        dL = (-Z + Lw * 0.25).normalized()
        P.update(arm_to_wrist(el, P, "L", MWi @ wL, Vector((-0.2, 1, -1)), MW3.inverted() @ fL))
        P.update(arm_to_wrist(el, P, "R", MWi @ wR, Vector((-0.2, -1, -1)), MW3.inverted() @ fR))
        face = blink_face(t, [1.0, 2.3, 4.45], {"brows_down": 0.35 * (1 - lift), "smile": 0.45 * seg(t, 4.2, 4.6), "brows_up": 0.3 * seg(t, 4.2, 4.5)})
        mats = el.key(P, f, face)
        wLa = MW @ mats["hand.L"].translation; wRa = MW @ mats["hand.R"].translation
        # props follow the ACTUAL wrist (the IK may fall short): keeps the can seated in the palm
        dLoff = wLa - wL
        bl = bl + dLoff; neck = neck + dLoff; wing_on = wing_on + dLoff
        if not held_wing: wloc_grip = wloc_grip + dLoff
        HL.place(wLa, fL, dL); HR.place(wRa, fR, dR)
        squeeze = 10 * math.exp(-8 * max(0.0, t - snap_t)) * (1 if t >= snap_t else 0) + 6 * abs(math.sin(tw_a)) * tw_env
        palmN = (-dL).normalized()
        M0L = hand_pts(HL)[1]
        caps = bird_caps(bl, fwd, up)
        need = max(cap_pen(M0L @ q, 0.0, caps) for q in PALM_PTS) + 0.002
        if need > 0:                     # can sits ON the palm, not in it
            sh = palmN * need; bl += sh; neck += sh; wing_on += sh
            if not held_wing: wloc_grip = wloc_grip + sh
            caps = bird_caps(bl, fwd, up)
        pl = solve_hand(HL, {k: (v[0] + squeeze, v[1] + squeeze * 0.6, v[2]) for k, v in CRADLE.items()},
                        (18 + squeeze, 18, 12), dict(thumb_opp=30, splay=8), caps)
        # right hand finger poses by beat
        wP = 1.0 if t < 2.0 else 0.0
        wO = seg(t, 1.95, 2.15) * (1 - seg(t, 2.45, 2.62)) + seg(t, 3.8, 3.95) * (1 - seg(t, 4.0, 4.15))
        wG = seg(t, 2.5, 2.64) * (1 - seg(t, 3.8, 3.95))
        wPt = seg(t, 4.0, 4.15)
        if t < 2.0: wO = 1 - seg(t, 0.0, 0.3); wP = seg(t, 0.0, 0.3)
        ws = [wP + 1e-4, wO, wG, wPt]
        cur = blend_pose([PINCH, OPEN, GRIPW, POINT], ws)
        if twisting:   # fingers roll the wire: index/thumb flex alternately each turn
            k = 8 * math.sin(tw_a)
            cur["index"] = (cur["index"][0] + k, cur["index"][1] + k, cur["index"][2])
        thumbP = blend_pose([{"t": (25, 28, 18)}, {"t": (5, 5, 5)}, {"t": (22, 24, 14)}, {"t": (30, 40, 30)}], ws)["t"]
        kwR = dict(thumb_opp=lerp(58, 25, ws[1] / (sum(ws) or 1)))
        kwL = dict(thumb_opp=30, splay=8)
        curL = {k: (v[0] + squeeze, v[1] + squeeze * 0.6, v[2]) for k, v in CRADLE.items()}; thL = (18 + squeeze, 18, 12)
        for it_ in range(4):     # left hand holds the can: the CAN moves off the hand
            pw, nw = worst_info(HL, caps)
            if pw <= 0.005: break
            sh = -nw * (pw - 0.003); bl += sh; neck += sh; wing_on += sh
            if not held_wing: wloc_grip = wloc_grip + sh
            caps = bird_caps(bl, fwd, up)
            pl = solve_hand(HL, curL, thL, kwL, caps)
        pr = solve_hand(HR, cur, thumbP, kwR, caps)
        for it_ in range(4):     # still touching too deep at full un-curl: move the free right hand off the can
            pw, nw = worst_info(HR, caps)
            if pw <= 0.005: break
            HR.root.location = HR.root.location + nw * (pw - 0.003)
            pr = solve_hand(HR, cur, thumbP, kwR, caps)
        pl = max(worst_info(HL, caps)[0], 0.0); pr = max(worst_info(HR, caps)[0], 0.0)
        pen_log[0] = max(pen_log[0], pl, pr)
        HL.key(f); HR.key(f)
        sc.frame_set(f)
        # ---- table check: no hand part may dip below the plank top; lift the hand if it does
        for H in (HL, HR):
            mz = min(min(o.matrix_world.translation.z for o in H.all), min(H.tip(n).z for n in H.segs))
            need = (TOP + 0.007) - mz
            if need > 0:
                H.root.location = H.root.location + Z * need; H.root.keyframe_insert("location", frame=f)
                if H is HL:
                    bl += Z * need; neck += Z * need; wing_on += Z * need
                sc.frame_set(f)
                mz += need
            if mz - TOP < hand_min[0]: hand_min[:] = [mz - TOP, (H.side, f)]
        tipm = (HR.tip("index") + HR.tip("thumb")) * 0.5
        # ---- bird keyed from the hand
        body.location = bl; body.rotation_quaternion = bq
        body.keyframe_insert("location", frame=f); body.keyframe_insert("rotation_quaternion", frame=f)
        # wire tail: collar -> fingertips while twisting (rolls about its own axis), then tucked down the neck
        root = neck - up * 0.002
        if t < 2.0:
            tgt = tipm
        else:
            tgt = root + (fwd * 0.012 + up * 0.004 + lft * 0.003)
        d = tgt - root
        wtail.location = root
        wq_t = d.to_track_quat("Y", "Z")
        wtail.rotation_quaternion = wq_t @ Quaternion((0, 1, 0), tw_a)
        wtail.scale = (0.12, max(0.004, d.length), 0.12)
        wtail.keyframe_insert("location", frame=f); wtail.keyframe_insert("rotation_quaternion", frame=f); wtail.keyframe_insert("scale", frame=f)
        # wings: right one rides the bird and flaps with the left after the snap; left one is in the fingers while held
        wrl, wrq = wing_world("L", bq, bl)
        if t >= 3.85:   # the hand lifts the wing: wing angle comes FROM the hand, resting on its highest point
            ax = fwd.normalized()
            d0 = wing_on_q.to_matrix() @ TIP_L; d0 -= ax * d0.dot(ax)
            ang0 = math.radians(SS * flap)                       # planned (finger follows it)
            best = SS * ang0
            P_, M0_ = hand_pts(HR)
            pts_ = [q for v_ in P_.values() for q in v_] + [(M0_ @ q, 0.012) for q in PALM_PTS]
            for p_, rr in pts_:
                rel = p_ - wing_on; along = rel.dot(ax)
                if not (-0.06 < along < 0.02): continue           # within the wing's chord
                d1 = rel - ax * along
                if not (0.008 < d1.length < 0.085) or d0.length < 1e-6: continue
                ac = SS * math.atan2(ax.dot(d0.cross(d1)), d0.dot(d1))   # point centre, "up" positive
                if ac > SS * ang0 + 0.02 or abs(ac) > math.radians(80): continue   # above the wing: not pushing it
                best = max(best, ac + (rr + 0.0025) / d1.length)  # most "up" wins: the wing sits ON the hand
            ang = SS * best
            flap = SS * math.degrees(ang)
            wq = Quaternion(ax, ang) @ wing_on_q
        wl.location = wrl; wl.rotation_quaternion = Quaternion(hinge, R(flap * 0.85)) @ wrq
        if held_wing:
            wr.rotation_quaternion = wq; wr.location = tipm - wq.to_matrix() @ GRIP_L
        elif t < 2.62:
            wr.location = lay; wr.rotation_quaternion = lay_q
        else:
            wr.location = wing_on; wr.rotation_quaternion = wq
        for o in (wl, wr):
            o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
    cam.location = cam.location + Z * (hold_base.z - hold0.z)      # keep the raised hold framed + in focus
    back = cam.matrix_world.to_3x3() @ Vector((0, 0, 1))          # pull back + longer lens: hands no longer fill the lens
    cam.location = cam.location + back * 0.14; cam.data.dof.focus_distance += 0.14; cam.data.lens = 70
    print("CONTACT max finger-in-can after solve %.4f m" % pen_log[0], flush=True)
    print("HANDCHECK min clearance above plank %.4f m at %s" % (hand_min[0], hand_min[1]), flush=True)
    assert hand_min[0] > 0.0, "hand below the table top"
    el.finish()
    for o in [body, wl, wr, wtail] + HL.all + HR.all: A.set_constant(o)
    light("ToyWarmSpill", "AREA", hold0 + Fw * 0.3 - Lw * 0.25 + Z * 0.5, 5, (1.0, 0.6, 0.3), 0.5, target=hold0, shadow=True)
    light("ToyRim", "SPOT", hold0 - Fw * 0.3 + Lw * 0.45 + Z * 0.35, 6, (0.6, 0.7, 1.0), 0.05, target=hold0)
    light("ToyFill", "AREA", cam.location + Z * 0.1, 0.8, (1.0, 0.85, 0.7), 0.4, target=hold0)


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
    cam.data.clip_start = 0.4          # rain drops crossing right at the lens read as a white bar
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
    light("BakerKey", "AREA", W(-1, 30.2, 0.6, 1.9), 140, (1.0, 0.66, 0.36), 0.8, target=eye)
    light("BakerFace", "AREA", W(-1, 32.2, 0.3, 1.6), 35, (1.0, 0.8, 0.6), 0.6, target=eye)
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
    cam.data.clip_start = 0.3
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
    res = tuple(map(int, a[a.index("--res") + 1].split("x"))) if "--res" in a else (1280, 720)
    t0 = time.time()
    sc = open_set()
    render_setup(sc, shot, samples, pct, res)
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
    if shot in ("030", "040") and "--nocheck" not in a:      # director rule: nothing may pass through anything
        import penetration_check
        bpy.context.view_layer.update()
        pf = penetration_check.run(shot, frs, 0.01)
        for rnd_ in range(3):
            if not pf or shot != "030": break
            # crowd: drop the later-placed walker of each failing pair (with its sack) and verify again
            drop = set()
            for (_f, an, bn, _n, _m) in pf:
                cand = [x for x in (an, bn) if x[:1] == "W" and x[1:3].isdigit()]
                if cand: drop.add(max(cand))
            if not drop: break
            for nm in drop:
                o = bpy.data.objects.get(nm)
                if o: o.hide_render = True; o.hide_viewport = True
                rig = bpy.data.objects.get(nm + "_rig")
                sk = bpy.data.objects.get("Sack_" + nm + "_rig")
                if sk: sk.hide_render = True; sk.hide_viewport = True
            print("PENCHECK dropped walkers:", sorted(drop), flush=True)
            pf = penetration_check.run(shot, frs, 0.01)
        if pf and "--allow-pen" not in a:
            raise SystemExit(f"PENETRATION CHECK FAILED for {shot}: {len(pf)} failing pairs; not rendering")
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
