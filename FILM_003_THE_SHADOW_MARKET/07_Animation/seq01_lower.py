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


def strip_props_near(p, r, zmax=0.34):
    """delete small baked props (tins, scrap) from the batched set meshes around a seat"""
    import bmesh
    for nm in ("Set_iron", "Set_rust", "Set_brass"):
        o = bpy.data.objects.get(nm)
        if not o: continue
        mw = o.matrix_world; bm = bmesh.new(); bm.from_mesh(o.data)
        dv = [v for v in bm.verts if ((mw @ v.co).xy - Vector(p).xy).length < r and (mw @ v.co).z < zmax]
        if dv:
            bmesh.ops.delete(bm, geom=dv, context="VERTS"); bm.to_mesh(o.data); o.data.update()
        bm.free()


def furniture_boxes(center, radius=2.6, names=("Set_wood", "Set_wood2", "Set_sack")):
    """world AABBs of the bench / table / crate / sack islands around `center` (from the batched set meshes)"""
    import bmesh
    boxes = []
    for nm in names:
        o = bpy.data.objects.get(nm)
        if not o: continue
        mw = o.matrix_world; bm = bmesh.new(); bm.from_mesh(o.data); seen = set()
        for v in bm.verts:
            if v.index in seen or ((mw @ v.co).xy - Vector(center).xy).length > radius: continue
            st = [v]; isl = []; seen.add(v.index)
            while st:
                x = st.pop(); isl.append(mw @ x.co)
                for e in x.link_edges:
                    y = e.other_vert(x)
                    if y.index not in seen: seen.add(y.index); st.append(y)
            mn = Vector([min(q[i] for q in isl) for i in range(3)]); mx = Vector([max(q[i] for q in isl) for i in range(3)])
            if (mx - mn).length > 0.15 and mn.z < 1.3: boxes.append((nm, mn, mx))
        bm.free()
    return boxes


def penetration_check(sc, chars, boxes, frs, tol=0.01, log=None):
    """per frame: evaluated character meshes vs furniture boxes.  BVHTree overlap finds touching triangles; the depth
    of every vertex inside a box (distance to the nearest box face) must stay under `tol`."""
    from mathutils.bvhtree import BVHTree
    bvs = []
    for nm, mn, mx in boxes:
        vs = [Vector((x, y, z)) for x in (mn.x, mx.x) for y in (mn.y, mx.y) for z in (mn.z, mx.z)]
        fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        bvs.append((nm, mn, mx, BVHTree.FromPolygons(vs, fs)))
    worst_all = 0.0; fails = []
    for f in frs:
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for ch_ in chars:
            ev = ch_.evaluated_get(dg); me = ev.to_mesh(); mw = ch_.matrix_world
            V = [mw @ v.co for v in me.vertices]
            cb = BVHTree.FromPolygons(V, [tuple(p.vertices) for p in me.polygons])
            for nm, mn, mx, bt in bvs:
                pairs = len(cb.overlap(bt))
                d = 0.0; dq = None
                for q in V:
                    if mn.x < q.x < mx.x and mn.y < q.y < mx.y and mn.z < q.z < mx.z:
                        dd = min(q.x - mn.x, mx.x - q.x, q.y - mn.y, mx.y - q.y, q.z - mn.z, mx.z - q.z)
                        if dd > d: d = dd; dq = q
                if d > 0: worst_all = max(worst_all, d)
                if d > tol:
                    fails.append((f, ch_.name, nm, round(d, 3), pairs, tuple(round(c, 2) for c in mn), tuple(round(c, 2) for c in dq)))
            ev.to_mesh_clear()
    msg = "PENCHECK frames=%d boxes=%d worst=%.3f m fails=%d" % (len(frs), len(boxes), worst_all, len(fails))
    print(msg, flush=True)
    for x in fails[:40]: print("PENFAIL", x, flush=True)
    if log:
        with open(log, "w") as fh:
            fh.write(msg + "\n"); fh.writelines("PENFAIL %s\n" % (x,) for x in fails)
    return fails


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


def kv(keys, t):
    """keyed track: [(time, value), ...] eased in/out between keys (smoothstep) - values float or Vector"""
    if t <= keys[0][0]: return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            u = A.smooth((t - t0) / max(1e-6, t1 - t0))
            if isinstance(a, Vector): return a.lerp(b, u)
            return a + (b - a) * u
    return keys[-1][1]


def run_pose(rig, d, lean=18.0, stride=None, arm=1.0):
    """run cycle parametrised by distance travelled d (feet stay planted in stance): short stance, flight phase,
    knee drive, heel kick, pumping bent arms, forward lean, counter-rotating chest."""
    H = rig.H
    stride = stride or 0.5 * H
    cyc = 2 * stride
    p = (d / cyc) % 1.0
    P = A.base_pose(rig, 0.0)
    zb = -0.035 * H - 0.03 * H * math.cos(4 * math.pi * (p - 0.15)) * -1    # low in stance, high in flight
    zb = -0.03 * H - 0.028 * H * math.cos(4 * math.pi * (p - 0.15))
    root = Vector((d, 0.01 * H * math.sin(2 * math.pi * p), zb))
    P["@root"] = root
    P["@yaw"] = 7.0 * math.sin(2 * math.pi * p)
    st = 0.34
    for s, off in (("L", 0.0), ("R", 0.5)):
        c = d / cyc + off; k = math.floor(c); f = c - k
        plant = lambda kk: cyc * (kk - off + st * 0.5) + 0.02 * H
        a0 = rig.ankle[s]
        if f < st:
            fx = plant(k); fz = a0.z; ta = lerp(-8, 30, A.smooth(f / st))
        else:
            u = (f - st) / (1 - st)
            fx = lerp(plant(k), plant(k + 1), A.smooth(u))
            fz = a0.z + 0.16 * H * math.sin(math.pi * u) ** 0.8          # heel kick / knee drive
            ta = lerp(30, -8, A.smooth(u))
        ankle = Vector((fx + a0.x, a0.y, fz))
        rot = Matrix.Rotation(R(P["@yaw"]), 3, "Z")
        hip = rot @ rig.hipj[s] + root
        P.update(rig.leg_dirs(s, hip, ankle, toe_angle=ta))
    sw = math.sin(2 * math.pi * p)
    for s in "LR":
        a = (-sw if s == "L" else sw) * 0.85 * arm
        P[f"upper_arm.{s}"] = (math.sin(a), 0.25 * A.sg(s), -math.cos(a))
        fb = a + 1.45
        P[f"forearm.{s}"] = (math.sin(fb), 0.05 * A.sg(s), -math.cos(fb))
        P[f"hand.{s}"] = P[f"forearm.{s}"]
    P["spine"] = [(0.0, 0, 1), ("lean", lean * 0.5)]
    P["chest"] = [(0.0, 0, 1), ("lean", lean * 0.5), ("turn", -10 * sw * arm)]
    P["neck"] = [(0.0, 0, 1), ("lean", -lean * 0.4)]
    P["head"] = [(0.0, 0, 1), ("nod", -lean * 0.35 + 3 * math.cos(4 * math.pi * p)), ("turn", 4 * sw)]
    return P


def shot_050(sc, test):
    """MCU, push + pan: Elias tinkers, hears her, head-snap, face lights up, pockets the toy, scrambles down and runs
    into her arms; she crouches, catches him (squash), lifts him and sways the hug.  Pose-to-pose keyed acting."""
    frs = frames("050")
    c, top = strip_set_toy()
    el = hero("elias", 2048)
    mara = hero("mara", 1024, (0.7, 0.85))
    crowd = Crowd()
    S = Vector((4.31, 8.66, 0.0))                  # his seat: front edge of the crate (lid z 0.57), legs dangling, facing the street
    place(el, S, 180)
    strip_props_near(S, 0.5, zmax=0.75)
    dirv = Vector((-0.8, -0.6, 0.0)).normalized()       # his mum comes from the open street (path misses table and crates)
    M = S + dirv * 2.5                             # where she stops, facing him
    hdM = math.degrees(math.atan2(S.y - M.y, S.x - M.x))
    hdE = hdM + 180.0
    m_walk = 2.55; m_speed = 1.05
    m_start = M + dirv * (m_walk * m_speed)
    place(mara, m_start, hdM)
    He, Hm = el.H, mara.H
    body, wl, wr = toy_objects()
    for o in (wl, wr): o.hide_render = True
    body.scale = (0.65, 0.65, 0.65)
    body.parent = el.ob; body.parent_type = "BONE"; body.parent_bone = "hand.L"
    body.location = (0.0, -0.02, 0.03); body.rotation_euler = (0, 0, R(90))
    head0 = S + Vector((-0.1, 0, 1.12))
    C0 = Vector((2.3, 9.5, 1.45))
    cam = camera("CAM050", 40, C0, head0 + Vector((0, 0, -0.1)), fstop=2.4)
    heroes = set(coll("Heroes").all_objects)
    for o in bpy.data.objects:            # the set carries posed copies of the heroes (X_elias_*, X_mara_*): remove all
        if o.name.startswith(("X_elias", "X_mara")):
            o.hide_render = True; o.hide_viewport = True
    for o in bpy.data.objects:            # clear foreground extras/props that block the lens
        if o.type in ("CAMERA", "LIGHT") or o.name.startswith("Set_") or o in heroes: continue
        if (o.matrix_world.translation.xy - C0.xy).length < 1.4 or (o.parent and (o.parent.matrix_world.translation.xy - C0.xy).length < 1.4):
            o.hide_render = True; o.hide_viewport = True
    try: sc.eevee.volumetric_samples = 12
    except Exception: pass

    # ---------------- timing (seconds)
    T_HEAR, T_SNAP, T_POCK, T_POCKED, T_PUSH, T_RUN = 0.72, 0.98, 1.95, 2.32, 2.62, 3.02
    VMAX, ACC = 2.7, 0.35
    # hug anchor: Elias's object origin relative to Mara's chest (her armature space)
    ch = mara.head["chest"].copy()
    def depth(R_, z):
        vs = [v.co for v in R_.mesh.data.vertices if abs(v.co.z - z) < 0.04 and abs(v.co.y) < 0.12]
        return max(v.x for v in vs), -min(v.x for v in vs)
    shc = lambda R_: (R_.head["upper_arm.L"] + R_.head["upper_arm.R"]) * 0.5
    m_front, _ = depth(mara, shc(mara).z - 0.12)
    e_front, e_back = depth(el, el.head["chest"].z + 0.06)
    e_sc = shc(el); e_ch = el.head["chest"].copy() + Vector((0, 0, 0.06))
    print("050 depths mara front %.3f  elias front %.3f back %.3f" % (m_front, e_front, e_back), flush=True)
    R180 = Matrix.Rotation(math.pi, 3, "Z")

    def hug_place(mats, D):
        """Elias's origin (Mara armature space) so his chest meets hers, shoulders level, shifted to her right so his
        head can rest on her right shoulder; plus the points her hands and his hands hold"""
        D3 = D.to_3x3()
        msc = (mats["upper_arm.L"].translation + mats["upper_arm.R"].translation) * 0.5
        tgt = msc + D3 @ Vector((m_front + e_front + 0.005, -0.11, 0.03))
        org = tgt - R180 @ e_sc
        chest_c = org + R180 @ e_ch
        back = chest_c + D3 @ Vector((e_back + 0.015, 0, -0.02))
        neck = mats["neck"].translation + D3 @ Vector((-0.07, 0, 0.04))
        return org, back, neck
    HUG_OFF = None
    # the catch distance (Mara crouched) -> run length
    def mara_D(P):
        _, mats = mara.solve(P)
        return mats["chest"] @ mara.rest["chest"].inverted(), mats

    def run_x(tau):
        if tau < ACC: return VMAX * tau * tau / (2 * ACC)
        return VMAX * (tau - ACC * 0.5)

    # ---------------- Mara poses
    def mara_pose(t):
        """returns pose dict, plus the 'catch' factor info"""
        x_end = m_walk * m_speed
        if t < m_walk:
            tired = 0.45 * (1 - A.smooth((t - 0.9) / 0.6))          # she straightens when she sees him
            P, x = A.walk_pose(mara, t, speed=m_speed, tired=tired, arm_amp=0.8 + 0.3 * A.smooth((t - 1.0) / 0.5),
                               look=8 * math.sin(t * 1.7) * (1 - A.smooth((t - 0.8) / 0.4)))
            return P
        P = A.base_pose(mara, 0.0)
        u = t - m_walk
        tc = T_CATCH
        crouch = kv([(0.0, 0.05), (0.25, 0.0), (0.55, 0.62), (0.75, 0.52), (tc - m_walk - 0.05, 0.55),
                     (tc - m_walk + 0.1, 0.78), (tc - m_walk + 0.32, 0.6), (tc - m_walk + 0.7, -0.03),
                     (tc - m_walk + 0.85, 0.04), (tc - m_walk + 1.0, 0.0)], u)
        sway_amt = A.smooth((t - tc - 0.75) / 0.4)
        sway = math.sin((t - tc - 0.75) * 2 * math.pi * 0.85) * sway_amt
        P["@root"] = Vector((x_end + 0.04 * A.smooth(u / 0.2) - 0.02 * A.smooth((u - 0.2) / 0.2),
                             0.035 * Hm * sway, -0.4 * Hm * max(0.0, crouch)))
        P["@yaw"] = 14 * sway
        kn = A.smooth(max(0.0, min(1.0, crouch / 0.6)))     # drops onto her right knee
        kz = (mara.L1["R"] + 0.045) - mara.hipj["R"].z        # root drop for knee-on-ground, thigh vertical
        P["@root"].z = lerp(P["@root"].z * 0.5, kz, kn) - 0.03 * Hm * kv([(tc - m_walk - 0.02, 0), (tc - m_walk + 0.08, 1), (tc - m_walk + 0.3, 0)], u)
        rz = Matrix.Rotation(R(P["@yaw"]), 3, "Z")
        for sd in "LR":
            hip = rz @ mara.hipj[sd] + P["@root"]
            if sd == "L":
                std = mara.leg_dirs(sd, hip, mara.ankle[sd] + Vector((x_end + 0.13, 0.05, 0)))
                kne = mara.leg_dirs(sd, hip, mara.ankle[sd] + Vector((x_end + 0.33 * Hm, 0.06, 0)))
                for k_ in std: P[k_] = Vector(std[k_]).lerp(Vector(kne[k_]), kn)
            else:
                std = mara.leg_dirs(sd, hip, mara.ankle[sd] + Vector((x_end - 0.11, -0.05, 0)))
                kne = {"thigh.R": Vector((0.12, -0.03, -1)), "shin.R": Vector((-1, 0, -0.1)),
                       "foot.R": Vector((-0.15, 0, -1)), "toe.R": Vector((1, 0, -0.05))}
                for k_ in kne: P[k_] = Vector(std[k_]).lerp(kne[k_], kn)
        lean = kv([(0.0, 6), (0.2, -4), (0.55, 16), (tc - m_walk - 0.02, 12), (tc - m_walk + 0.1, 2), (tc - m_walk + 0.4, 4),
                   (tc - m_walk + 0.8, -6), (tc - m_walk + 1.0, -3)], u)
        P["spine"] = [(0.02, 0, 1), ("lean", lean * 0.45), ("tilt", -5 * sway)]
        P["chest"] = [(0.02, 0, 1), ("lean", lean * 0.55), ("tilt", -4 * sway)]
        P["neck"] = [(0.08, 0, 1), ("nod", -lean * 0.35)]
        hn = kv([(0.0, 0), (0.5, -8), (tc - m_walk, -6), (tc - m_walk + 0.3, 10), (tc - m_walk + 0.8, 14)], u)
        P["head"] = [(0.02, 0, 1), ("nod", hn), ("turn", kv([(0, 0), (tc - m_walk - 0.1, 0), (tc - m_walk + 0.2, 18)], u) + 4 * sway),
                     ("tilt", kv([(tc - m_walk, 0), (tc - m_walk + 0.3, 9)], u))]
        # arms: open wide (overshoot), a little beckoning pump, then wrap around him
        op = kv([(0.15, 0.0), (0.55, 1.15), (0.75, 0.95), (1.0, 1.05), (1.2, 0.95), (tc - m_walk - 0.1, 1.0)], u)
        for sd in "LR":
            g = A.sg(sd)
            ua = Vector((0.05, 0.22 * g, -1)).lerp(Vector((0.55, 0.75 * g, -0.3)), op)
            fa = Vector((0.18, 0.1 * g, -1)).lerp(Vector((0.85, 0.45 * g, 0.05)), op)
            P[f"upper_arm.{sd}"] = ua; P[f"forearm.{sd}"] = fa; P[f"hand.{sd}"] = fa
        return P

    # pre-compute catch time: Mara is crouched waiting at M; Elias runs until his origin reaches the hug anchor
    global T_CATCH
    T_CATCH = 9.0
    Pc = mara_pose(m_walk + 0.9)
    Dc, mc = mara_D(Pc)
    anchor_c = mara.ob.matrix_world @ hug_place(mc, Dc)[0]
    dist = (anchor_c - S).xy.length
    LEAP = 0.38
    tau = 0.0
    while run_x(tau) + 0.42 < dist - LEAP: tau += 0.005
    T_LEAP = T_RUN + tau
    T_CATCH = T_LEAP + 0.2
    print("050 timing: run dist %.2f  leap %.2f  catch %.2f" % (dist, T_LEAP, T_CATCH), flush=True)

    # ---------------- key Mara first (Elias reads her chest in the hug)
    mara_frames = {}
    for f in frs:
        t = T(f)
        if m_walk - 0.0 <= t < m_walk + 0.3:          # blend walk -> stop
            Pw = A.walk_pose(mara, m_walk, speed=m_speed, tired=0.0, arm_amp=1.1)[0]
            Ps = mara_pose(t)
            bas = A.blend_pose(mara, Pw, Ps, A.smooth((t - m_walk) / 0.3))
            A.key_basis(mara, bas, f); P = Ps
        else:
            P = mara_pose(t)
        D, mats = mara_D(P)
        org, back, neck = hug_place(mats, D)
        if t >= T_CATCH - 0.14:                        # arms wrap around his back
            shL = mats["upper_arm.L"].translation; shR = mats["upper_arm.R"].translation
            w = A.smooth((t - (T_CATCH - 0.14)) / 0.24)
            D3 = D.to_3x3()
            for sd, sh in (("L", shL), ("R", shR)):
                g = A.sg(sd)
                bk = back + D3 @ Vector((0, 0.035 * g + (-0.11 if sd == "L" else 0.11) * 0.0, 0.03 if sd == "L" else -0.06))
                open_tip = mats[f"hand.{sd}"] @ Vector((0, mara.len[f"hand.{sd}"], 0))
                tgt = open_tip.lerp(bk, w)
                P.update(mara.arm_dirs(sd, sh, tgt, pole=Vector((0.1, g, -0.35)), hand_dir=D3 @ Vector((0.05, -g, -0.1))))
        face = blink_face(t, [1.6, 5.2], {
            "jaw_open": kv([(0.45, 0), (0.55, 0.55), (0.7, 0.2), (0.8, 0.5), (0.95, 0.0), (T_CATCH - 0.1, 0.0), (T_CATCH, 0.35),
                            (T_CATCH + 0.4, 0.12)], t),
            "mouth_O": kv([(0.45, 0), (0.55, 0.3), (0.95, 0)], t),
            "smile": kv([(0.0, 0.0), (1.0, 0.0), (1.8, 0.7), (T_CATCH, 0.85), (T_CATCH + 0.4, 1.0)], t),
            "brows_up": kv([(0.4, 0.0), (0.6, 0.6), (1.2, 0.35), (T_CATCH, 0.5), (T_CATCH + 0.6, 0.2)], t),
            "sad": 0.25 * (1 - A.smooth((t - 1.0) / 0.6))})
        if not (m_walk <= t < m_walk + 0.3):
            mara.key(P, f, face)
        else:
            mara.key_face(face, f)
        mara_frames[f] = (D, P, org, neck)
    mara.finish()

    # ---------------- Elias
    LOOK = ((hdE - 180.0 + 180.0) % 360.0) - 180.0      # head turn from his seated facing to her
    SEAT_DZ = float(os.environ.get("SEAT_DZ", "0.512"))   # butt on the crate lid z 0.57 (measured under-hip min z)
    XOFF = 0.42                                           # how far he slides forward off the crate before running
    def seated(t):
        P = A.base_pose(el, 0.3)
        bounce = (kv([(1.55, 0.0), (1.62, 0.025), (1.72, 0.0), (1.8, 0.018), (1.9, 0.0)], t)
                  + 0.004 * math.sin(t * 7.0) * (1 - A.smooth((t - 0.7) / 0.2)))
        dip = 0.0          # (anticipation comes from the forward lean + hand push; the seat can't sink into the lid)
        P["@root"] = Vector((0.0, 0, -0.22 + SEAT_DZ + bounce * He + dip * He))
        kick = 1.0 + 1.6 * A.smooth((t - 1.6) / 0.3) * (1 - A.smooth((t - 2.2) / 0.3))   # happy kicking when he lights up
        for sd in "LR":
            ph = 0.0 if sd == "L" else math.pi
            sw = max(-0.18, 0.22 * math.sin(t * 2 * math.pi * (0.7 + 0.8 * (kick > 1.2)) + ph) * kick)   # calves stay clear of the crate
            P[f"thigh.{sd}"] = (1, 0.15 * A.sg(sd), -0.1)
            P[f"shin.{sd}"] = (0.35 + sw, 0.03 * A.sg(sd), -1)
            P[f"foot.{sd}"] = (0.5 + sw, 0, -0.4)
        # head: tinkering bob -> anticipation dip -> SNAP up & round (overshoot) -> settle
        look = kv([(T_HEAR, 0.0), (T_SNAP, -0.12), (T_SNAP + 0.14, 1.12), (T_SNAP + 0.34, 0.96), (T_SNAP + 0.5, 1.0)], t)
        tink = 0.06 * math.sin(t * 2 * math.pi * 1.4) * (1 - A.smooth((t - T_HEAR) / 0.15))
        lean = kv([(0.0, 14), (T_HEAR, 16), (T_SNAP, 19), (T_SNAP + 0.2, 2), (1.5, 0), (1.62, -6), (1.9, -2),
                   (T_POCK + 0.15, 4), (T_POCKED, 4), (T_PUSH, 26)], t)
        twist = kv([(T_POCK, 0.0), (T_POCK + 0.2, 14), (T_POCKED, 10), (T_PUSH, 28)], t)
        P["spine"] = [(0.0, 0, 1), ("lean", lean * 0.5), ("turn", twist * 0.4)]
        P["chest"] = [(0.0, 0, 1), ("lean", lean * 0.5), ("turn", twist * 0.6)]
        P["neck"] = [(0.0, 0, 1), ("nod", 25 * (1 - look) + tink * 40)]
        P["head"] = [(0.0, 0, 1), ("nod", 22 * (1 - look) + tink * 30 - lean * 0.3 * look),
                     ("turn", LOOK * look - twist * 0.8), ("tilt", 6 * math.sin(t * 2.5) * (1 - look) + kv([(1.6, 0), (1.75, -8), (2.0, 0)], t))]
        # shoulders hunch with the held breath, then drop
        sh = kv([(1.2, 0.0), (1.45, 1.0), (1.65, 0.0)], t)
        for sd in "LR":
            P[f"shoulder.{sd}"] = (0.0, A.sg(sd), 0.25 * sh)
        shL = el.posed_point(P, "upper_arm.L"); shR = el.posed_point(P, "upper_arm.R")
        lap = Vector((0.26, 0.0, 0.36))
        fid = Vector((0.0, 0.0, 0.012 * math.sin(t * 9))) * (1 - A.smooth((t - T_HEAR) / 0.2))
        # left hand (holds the toy): lap -> lifts it to chest when he lights up -> arcs to the coat pocket
        hl = kv([(0.0, lap + Vector((0, 0.03, 0))), (1.4, lap + Vector((0, 0.03, 0.0))), (1.7, lap + Vector((-0.04, 0.03, 0.12))),
                 (T_POCK, lap + Vector((-0.04, 0.03, 0.12))), (T_POCK + 0.18, Vector((0.12, 0.2, 0.42))),
                 (T_POCKED, Vector((0.03, 0.17, 0.2))), (T_PUSH, Vector((0.1, 0.2, 0.05)))], t) + fid
        # right hand: fiddles the wing, clenches up with joy, then braces on the sack to push off
        hr = kv([(0.0, lap + Vector((0.02, -0.05, 0.02))), (1.4, lap + Vector((0.02, -0.05, 0.02))),
                 (1.62, Vector((0.22, -0.08, 0.5))), (1.9, Vector((0.2, -0.1, 0.42))), (T_POCK + 0.1, Vector((0.12, -0.2, 0.28))),
                 (T_PUSH, Vector((0.1, -0.22, 0.05)))], t)
        hr = hr + Vector((0.012 * math.sin(t * 11), 0.01 * math.cos(t * 9), 0.015 * math.sin(t * 13))) * (1 - A.smooth((t - T_HEAR) / 0.2))
        P.update(el.arm_dirs("L", shL, hl, pole=Vector((-0.3, 1, -1))))
        P.update(el.arm_dirs("R", shR, hr, pole=Vector((-0.3, -1, -1))))
        return P

    def scramble(t):
        """push off the sack, hop down, swing round toward her, landing in a low run-ready crouch"""
        u = (t - T_PUSH) / (T_RUN - T_PUSH)
        P = seated(T_PUSH)
        Pst = A.base_pose(el, 0.0)
        seat = -0.22 + SEAT_DZ
        # hands push, butt slides along the lid to the edge, drops, lands with a squash (knees bend), rises into the run
        up = kv([(0.0, seat), (0.3, seat + 0.012), (0.42, seat - 0.02), (0.68, -0.13 * He), (0.82, -0.09 * He),
                 (1.0, -0.06 * He)], u)
        P["@root"] = Vector((kv([(0, 0.0), (0.38, 0.3), (0.7, XOFF), (1, XOFF)], u), 0, up))
        for sd in "LR":
            g = A.sg(sd)
            P[f"thigh.{sd}"] = kv([(0.0, Vector((1, 0.15 * g, -0.1))), (0.36, Vector((1, 0.12 * g, -0.25))),
                                   (0.6, Vector((0.35, 0.08 * g, -1))), (0.72, Vector((0.7, 0.08 * g, -1))),
                                   (1.0, Vector((0.45 if sd == "L" else 0.05, 0.05 * g, -1)))], u)
            P[f"shin.{sd}"] = kv([(0.0, Vector((0.35, 0, -1))), (0.36, Vector((0.4, 0, -1))), (0.6, Vector((0.05, 0, -1))),
                                  (0.72, Vector((-0.45, 0, -1))), (1.0, Vector((-0.3, 0, -1)))], u)
            P[f"foot.{sd}"] = kv([(0.0, Vector((0.5, 0, -0.4))), (0.6, Vector((0.6, 0, -0.3))), (0.72, el.footvec[sd].copy())], u)
        lean = kv([(0.0, 26), (0.4, 6), (0.75, 22), (1.0, 18)], u)
        P["spine"] = [(0.0, 0, 1), ("lean", lean * 0.5)]
        P["chest"] = [(0.0, 0, 1), ("lean", lean * 0.5), ("turn", kv([(0, 28), (0.5, -8), (1, 0)], u))]
        P["neck"] = [(0.0, 0, 1), ("lean", -lean * 0.3)]
        P["head"] = [(0.0, 0, 1), ("nod", -lean * 0.4), ("turn", kv([(0, LOOK * 0.45), (0.5, LOOK * 0.3), (1, 0)], u))]
        for sd in "LR":
            g = A.sg(sd)
            a = kv([(0.0, -0.1), (0.4, 0.6 if sd == "L" else -0.5), (1.0, -0.6 if sd == "L" else 0.7)], u)
            P[f"upper_arm.{sd}"] = (math.sin(a), 0.35 * g, -math.cos(a))
            P[f"forearm.{sd}"] = (math.sin(a + 1.3), 0.1 * g, -math.cos(a + 1.3))
            P[f"hand.{sd}"] = P[f"forearm.{sd}"]
        return P

    def hug_pose(t):
        P = A.base_pose(el, 0.0)
        P["@root"] = Vector((0, 0, 0))
        k = t - T_CATCH
        swing = math.exp(-k * 2.2) * math.sin(k * 2 * math.pi * 1.4)          # dangling legs follow through
        for sd in "LR":
            g = A.sg(sd)
            P[f"thigh.{sd}"] = (0.3 + 0.12 * swing * g, 0.18 * g, -1)
            P[f"shin.{sd}"] = (-0.35 - 0.35 * swing * g + 0.1 * math.sin(t * 5 + g), 0, -1)
            P[f"foot.{sd}"] = (0.3, 0, -0.3)
            P[f"upper_arm.{sd}"] = (0.6, 0.55 * g, 0.55)
            P[f"forearm.{sd}"] = (0.3, -0.95 * g, 0.2)
            P[f"hand.{sd}"] = (-0.1, -0.9 * g, 0.0)
        P["spine"] = [(0.0, 0, 1), ("lean", 4)]
        P["chest"] = [(0.0, 0, 1), ("lean", 3)]
        nz = kv([(T_CATCH - 0.1, 0.0), (T_CATCH + 0.25, 1.0)], t)       # head settles onto her right shoulder
        P["neck"] = [(0.0, 0, 1), ("nod", 22 * nz), ("tilt", -16 * nz)]
        P["head"] = [(0.0, 0, 1), ("nod", (14 + 3 * math.sin(t * 2.6)) * nz), ("tilt", -14 * nz), ("turn", 28 * nz)]
        return P

    dE = Vector((math.cos(R(hdE)), math.sin(R(hdE)), 0))
    for f in frs:
        t = T(f)
        loc, rot = S.copy(), 180.0
        if t < T_PUSH:
            P = seated(t)
        elif t < T_RUN:
            P = scramble(t)
            u = A.smooth((t - T_PUSH - 0.45 * (T_RUN - T_PUSH)) / (0.55 * (T_RUN - T_PUSH)))   # turns once off the crate
            rot = lerp(180.0, hdE + 360 if hdE < 0 else hdE, u)
        else:
            rot = hdE + 360 if hdE < 0 else hdE
            tau = t - T_RUN
            x = run_x(tau)
            Prun = run_pose(el, min(x + XOFF, dist - LEAP + 0.25), lean=kv([(0, 26), (0.35, 18)], tau), arm=kv([(0, 0.6), (0.3, 1.1)], tau))
            Prun["@root"] = Vector((0, Prun["@root"].y, Prun["@root"].z))
            x = x + XOFF
            run_loc = S + dE * min(x, dist)
            if tau < 0.12:              # blend out of the scramble pose
                Psc = scramble(T_RUN - 1e-3)
                Psc["@root"] = Vector((0, 0, Psc["@root"].z))
                P = ("blend", A.blend_pose(el, Psc, Prun, A.smooth(tau / 0.12)))
                loc = S + dE * x
                Psc["@root"] = Vector((0, 0, Psc["@root"].z))
            elif t < T_LEAP:
                P = Prun; loc = run_loc
            else:
                D, _, org, neck = mara_frames[f]
                anchor = mara.ob.matrix_world @ org
                Ph = hug_pose(t)
                # his arms wrap round her neck: IK in his armature space (object placed as it will be keyed)
                sway0 = math.sin((t - T_CATCH - 0.75) * 2 * math.pi * 0.85) * A.smooth((t - T_CATCH - 0.75) / 0.4)
                rot_h = rot + (14 * sway0 if t >= T_CATCH else 0.0)
                Mw = Matrix.Translation(anchor) @ Matrix.Rotation(R(rot_h), 4, "Z")
                nk = Mw.inverted() @ (mara.ob.matrix_world @ neck)
                wa = A.smooth((t - (T_CATCH - 0.12)) / 0.25)
                for sd in "LR":
                    g = A.sg(sd)
                    shp = el.posed_point(Ph, f"upper_arm.{sd}")
                    reach = shp + Vector((0.25, 0.05 * g, 0.12))
                    tgt = reach.lerp(nk + Vector((0, -0.05 * g, 0)), wa)
                    Ph.update(el.arm_dirs(sd, shp, tgt, pole=Vector((0, g, -1)), hand_dir=Vector((0.2, -g, 0))))
                w = A.smooth((t - T_LEAP) / (T_CATCH - T_LEAP + 0.05))
                hop = 0.12 * He * math.sin(math.pi * min(1.0, (t - T_LEAP) / (T_CATCH - T_LEAP + 0.05)))
                leap_loc = S + dE * min(dist, x)
                loc = leap_loc.lerp(anchor, w) + Vector((0, 0, hop * (1 - w)))
                Prun["@root"] = Vector((0, 0, Prun["@root"].z * (1 - w)))
                P = ("blend", A.blend_pose(el, Prun, Ph, w))
                if t >= T_CATCH:
                    sway = math.sin((t - T_CATCH - 0.75) * 2 * math.pi * 0.85) * A.smooth((t - T_CATCH - 0.75) / 0.4)
                    rot += 14 * sway
        face = blink_face(t, [0.35, 2.05, 4.9], {
            "brows_up": kv([(T_SNAP, 0.0), (T_SNAP + 0.15, 1.0), (1.6, 0.9), (2.0, 0.5), (T_RUN, 0.6), (T_CATCH + 0.3, 0.3)], t),
            "brows_down": kv([(0.0, 0.35), (T_HEAR, 0.35), (T_SNAP + 0.1, 0.0)], t),
            "mouth_O": kv([(T_SNAP + 0.1, 0.0), (T_SNAP + 0.25, 0.1), (1.5, 0.08), (1.65, 0.0)], t),
            "jaw_open": kv([(T_SNAP + 0.1, 0.0), (T_SNAP + 0.25, 0.05), (1.5, 0.04), (1.7, 0.08), (2.0, 0.04), (T_RUN, 0.08),
                            (T_CATCH, 0.1), (T_CATCH + 0.3, 0.03)], t),
            "smile": kv([(1.5, 0.0), (1.75, 1.0), (T_CATCH + 0.2, 1.0), (T_CATCH + 0.5, 0.85)], t),
            "mouth_wide": kv([(1.5, 0.0), (1.75, 0.25), (T_CATCH, 0.2)], t)})
        el.ob.location = loc; el.ob.rotation_euler = (0, 0, R(rot))
        el.ob.keyframe_insert("location", frame=f); el.ob.keyframe_insert("rotation_euler", frame=f)
        if isinstance(P, tuple):
            A.key_basis(el, P[1], f); el.key_face(face, f)
        else:
            el.key(P, f, face)
        A.key_obj(body, f, scale=Vector((0.65, 0.65, 0.65)) * (1 - 0.999 * A.smooth((t - (T_POCKED - 0.1)) / 0.1)))
    el.finish(); A.set_constant(el.ob); A.set_constant(body)

    replace_static_walkers(crowd, [cam], frs, maxd=40, maxn=10)
    for k in range(5):
        crowd.walker(rnd.choice(list(crowd.src)), (rnd.choice((-2.4, -1.5)), rnd.uniform(4, 18), 0), R(rnd.choice((90, -90))), frs,
                     speed=rnd.uniform(1.0, 1.3), tired=0.4)
    # camera: slow push on him; follows the run with a pan and settles on the reunion
    hug = Vector((anchor_c.x, anchor_c.y, 1.0))
    side = Vector((-dirv.y, dirv.x, 0))             # profile on the hug
    if side.x > 0: side = -side                     # stay on the street side
    endc = hug + side * 3.3 + Vector((0, 0, 0.45))
    keys = [(0.0, C0, head0 + Vector((0, 0, -0.1))), (T_RUN - 0.1, C0 + Vector((0.15, -0.08, -0.08)), head0 + Vector((0, 0, -0.06))),
            (T_CATCH + 0.2, endc + side * 0.3, hug + Vector((0, 0, -0.05))),
            (SHOT_SEC["050"], endc, hug + Vector((0, 0, 0.12)))]
    for (tk, loc, look) in keys:
        f = 1 + int(round(tk * FPS))
        key_cam(cam, f, loc, look, focus=(look - loc).length)
    for fc in A.iter_fcurves(cam.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = "BEZIER"
    for fc in A.iter_fcurves(cam.data.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = "BEZIER"
    light("ElRim", "SPOT", W(1, 11.5, 1.2, 2.2), 60, (1.0, 0.7, 0.4), 0.1, target=head0)
    light("ElFill", "AREA", Vector((2.6, 9.8, 1.4)), 18, (0.6, 0.7, 1.0), 0.8, target=head0)
    light("HugRim", "SPOT", hug + Vector((1.2, -1.5, 1.6)), 80, (1.0, 0.65, 0.35), 0.1, target=hug)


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
    if "--check" in a and shot == "050":
        cen = Vector((3.9, 10.0, 0))
        bx = furniture_boxes(cen)
        for b in bx: print("BOX", b[0], tuple(round(x, 2) for x in b[1]), tuple(round(x, 2) for x in b[2]))
        heroes = [o for o in coll("Heroes").objects if o.type == "MESH" and o.name.split(".")[0] in ("elias", "mara")]
        cs = int(os.environ.get("CHECK_STEP", "1"))
        fails = penetration_check(sc, heroes, bx, frs[::cs], log=os.path.join(FILM, "review", "film", "shots", "050_pencheck.txt"))
        sc.frame_set(1); dg = bpy.context.evaluated_depsgraph_get()
        el_ = heroes[0] if heroes[0].name.startswith("elias") else heroes[1]; me = el_.evaluated_get(dg).to_mesh()
        zs = [(el_.matrix_world @ v.co) for v in me.vertices]
        rg = bpy.data.objects[el_.parent.name]; hj = rg.matrix_world @ rg.pose.bones["thigh.L"].head
        seat = [q.z for q in zs if (q.xy - hj.xy).length < 0.12 and q.z < hj.z + 0.05]
        print("SEATZ hip joint %s  min z under hip: %.3f" % (tuple(round(c, 2) for c in hj), min(seat)), flush=True)
        if "--norender" in a or fails: sys.exit(1 if fails else 0)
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
