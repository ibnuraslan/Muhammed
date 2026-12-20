"""VEYR — shadow-lantern insert set for shots 010 (hook ECU, restaurant lantern) and 330 (POV through the LUMIERE
lantern glass at Mara's shadow).  Small dedicated set = fast renders + full control of the director's lantern look:
hot amber storm in thick brass-caged glass, ghost of a real posed cast member pressing both palms on the glass,
cold dark-teal soft-focus rainy street with bokeh behind (no busy walls).

    blender -b -P 03_Sets/upper_insert.py -- [010|330|both] [--pct 100]
Out: review/sets_final/upper_street_010.png / upper_street_330.png
"""
import os, sys, math, random, time
HERE = os.path.dirname(os.path.abspath(__file__))
FILM = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(FILM), "FILM_001_THE_EXECUTIONERS_SON", "lib"))
import bpy
from mathutils import Vector, Matrix, Euler
from style import setup_look
from look import toon, flat
from env_tools import srgb
import upper_lantern as UL

R = math.radians
OUT = os.path.join(FILM, "review", "sets_final")
rr = random.Random(11)
UI_RIG = {}   # hanging-rig joints of the last build (used by 07_Animation/seq01_lantern.py)


def coll(name):
    c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); return c


def emit_mat(name, col, s):
    return flat(name, col, s)


def bokeh_field(C, center, fwd, n, near, far, spread, rng, warm_frac=0.35, size=(0.05, 0.16), y_lo=-1.5, y_hi=6.0):
    """emissive points scattered behind the subject: street lamps, windows, wet reflections -> big soft bokeh discs"""
    cols = [((0.45, 0.95, 0.9), 2.5), ((0.6, 1.0, 0.95), 1.6), ((0.3, 0.75, 0.8), 1.2), ((1.0, 0.62, 0.28), 3.0), ((1.0, 0.45, 0.15), 2.0)]
    mats = [emit_mat(f"Bokeh{i}", c, s) for i, (c, s) in enumerate(cols)]
    side = Vector((fwd.y, -fwd.x, 0)).normalized()
    groups = {i: [] for i in range(len(cols))}
    for k in range(n):
        d = rng.uniform(near, far); x = rng.uniform(-spread, spread) * (d / far + 0.3); z = rng.uniform(y_lo, y_hi) * (0.5 + d / far)
        p = center + fwd * d + side * x + Vector((0, 0, z))
        i = rng.randrange(3, 5) if rng.random() < warm_frac else rng.randrange(0, 3)
        groups[i].append((p, rng.uniform(*size) * (0.6 + d / far)))
    for i, pts in groups.items():
        vs, fs = [], []
        for p, r in pts:
            o = len(vs); seg = 8
            vs.append(tuple(p + Vector((0, 0, r))))
            vs.append(tuple(p - Vector((0, 0, r))))
            for a in range(seg):
                t = 2 * math.pi * a / seg; vs.append(tuple(p + side * (r * math.cos(t)) + Vector((0, 0, r * math.sin(t) * 0.0)) + fwd * (r * math.sin(t))))
            for a in range(seg):
                fs.append((o, o + 2 + a, o + 2 + (a + 1) % seg)); fs.append((o + 1, o + 2 + (a + 1) % seg, o + 2 + a))
        me = bpy.data.meshes.new(f"Bokeh{i}"); me.from_pydata(vs, [], fs); me.materials.append(mats[i])
        ob = bpy.data.objects.new(f"Bokeh{i}", me); C.objects.link(ob)


def backdrop(C, center, fwd, dist, w, h, top=(0.008, 0.03, 0.035), mid=(0.025, 0.095, 0.1), low=(0.004, 0.014, 0.016)):
    """smooth dark-teal rainy-street backdrop (vertical gradient + soft glow band), never noisy"""
    m = bpy.data.materials.new("TealBackdrop"); t = UL.NT(m)
    out = t.n("ShaderNodeOutputMaterial"); tc = t.n("ShaderNodeTexCoord"); sx = t.n("ShaderNodeSeparateXYZ")
    t.l(tc.outputs["Generated"], sx.inputs[0])
    nz = t.n("ShaderNodeTexNoise", i_Scale=1.2, i_Detail=1.0); t.l(tc.outputs["Generated"], nz.inputs["Vector"])
    f = t.math("ADD", sx.outputs["Y"], t.math("MULTIPLY", t.math("SUBTRACT", nz.outputs["Fac"], 0.5), 0.15))
    col = t.ramp(f, [(0.0, low), (0.38, mid), (0.62, (mid[0] * 0.7, mid[1] * 0.7, mid[2] * 0.75)), (1.0, top)])
    em = t.n("ShaderNodeEmission"); t.l(col, em.inputs[0]); em.inputs[1].default_value = 1.0
    t.l(em.outputs[0], out.inputs[0])
    side = Vector((fwd.y, -fwd.x, 0)).normalized()
    c = center + fwd * dist
    vs = [tuple(c - side * w / 2 + Vector((0, 0, -h * 0.35))), tuple(c + side * w / 2 + Vector((0, 0, -h * 0.35))),
          tuple(c + side * w / 2 + Vector((0, 0, h * 0.65))), tuple(c - side * w / 2 + Vector((0, 0, h * 0.65)))]
    me = bpy.data.meshes.new("Backdrop"); me.from_pydata(vs, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(); me.materials.append(m)
    ob = bpy.data.objects.new("Backdrop", me); C.objects.link(ob); return ob


def silhouettes_far(C, center, fwd, dist, rng, n=7):
    """soft dark facade masses with a few warm window rectangles, deep out of focus (gives the street shape)"""
    side = Vector((fwd.y, -fwd.x, 0)).normalized()
    dark = toon("FarFacade", srgb("#0c2a2e"), srgb("#04100f"), rim=(0.4, 0.9, 0.85), rim_amt=0.3)
    win = emit_mat("FarWindow", (1.0, 0.55, 0.22), 1.6)
    winc = emit_mat("FarWindowCold", (0.5, 0.9, 0.85), 0.9)
    vs = []; fs = []; wv = []; wf = []; cv = []; cf = []
    def quad(V, F, p, a, b):
        o = len(V); V += [tuple(p), tuple(p + a), tuple(p + a + b), tuple(p + b)]; F.append((o, o + 1, o + 2, o + 3))
    for sgn in (-1, 1):
        for k in range(n):
            d = dist * (0.35 + 0.65 * k / n)
            p = center + fwd * d + side * (sgn * (4.0 + d * 0.06)) + Vector((0, 0, -2))
            quad(vs, fs, p, fwd * (dist / n), Vector((0, 0, 14 + rng.uniform(-3, 4))))
            for f in range(4):
                for b in range(2):
                    if rng.random() < 0.55:
                        q = p + fwd * (dist / n * (0.25 + 0.4 * b)) + Vector((0, 0, 3.5 + f * 3.0)) - side * sgn * 0.05
                        quad(wv if rng.random() < 0.7 else cv, wf if True else cf, q, fwd * 1.0, Vector((0, 0, 1.6)))
    for V, F, mm, nm in ((vs, fs, dark, "FarMass"), (wv, wf, win, "FarWin"), (cv, wf[:0] or [(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3) for i in range(len(cv) // 4)], winc, "FarWinC")):
        if not V: continue
        if nm == "FarWin": F = [(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3) for i in range(len(V) // 4)]
        me = bpy.data.meshes.new(nm); me.from_pydata(V, [], F); me.materials.append(mm)
        C.objects.link(bpy.data.objects.new(nm, me))


def rain(C, center, fwd, near, far, n, rng, w=6, h=6):
    side = Vector((fwd.y, -fwd.x, 0)).normalized()
    m = bpy.data.materials.new("RainStreak"); t = UL.NT(m)
    out = t.n("ShaderNodeOutputMaterial"); em = t.n("ShaderNodeEmission"); em.inputs[0].default_value = (0.6, 0.95, 1.0, 1)
    em.inputs[1].default_value = 1.2; tr = t.n("ShaderNodeBsdfTransparent"); mx = t.n("ShaderNodeMixShader")
    mx.inputs[0].default_value = 0.18; t.l(tr.outputs[0], mx.inputs[1]); t.l(em.outputs[0], mx.inputs[2]); t.l(mx.outputs[0], out.inputs[0])
    UL.blended(m)
    vs, fs = [], []
    for k in range(n):
        d = rng.uniform(near, far); p = center + fwd * d + side * rng.uniform(-w, w) * (d / far + 0.2) + Vector((0, 0, rng.uniform(-h * 0.4, h)))
        L = rng.uniform(0.12, 0.28); th = 0.0012 * (0.6 + d / far)
        a = Vector((0.02, 0, -L)); o = len(vs)
        vs += [tuple(p - side * th), tuple(p + side * th), tuple(p + side * th + a), tuple(p - side * th + a)]; fs.append((o, o + 1, o + 2, o + 3))
    me = bpy.data.meshes.new("Rain"); me.from_pydata(vs, [], fs); me.materials.append(m)
    C.objects.link(bpy.data.objects.new("Rain", me))


def beads(C, lan_mtx, H, rng, n=70, facing=-90.0):
    """rain beads clinging to the outside of the glass on the camera side"""
    m = UL.mat_glass("BeadGlass", tint=(0.9, 1.0, 1.0), glow=(1.0, 0.6, 0.2), edge=5.0, streak=4.0)
    vs, fs = [], []
    for k in range(n):
        z = rng.uniform(0.08, 0.95); a = R(facing + rng.uniform(-70, 70))
        r = UL.glass_r(z) + 0.002; s = rng.uniform(0.006, 0.016)
        c = Vector((r * math.cos(a), r * math.sin(a), z)); nrm = Vector((math.cos(a), math.sin(a), 0))
        tan = Vector((-math.sin(a), math.cos(a), 0)); up = Vector((0, 0, 1))
        o = len(vs); seg = 8
        vs.append(tuple(c + nrm * s * 0.6))
        for i in range(seg):
            t = 2 * math.pi * i / seg; vs.append(tuple(c + tan * s * math.cos(t) + up * s * 1.25 * math.sin(t)))
        for i in range(seg): fs.append((o, o + 1 + i, o + 1 + (i + 1) % seg))
    me = bpy.data.meshes.new("Beads"); me.from_pydata(vs, [], fs)
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m); ob = bpy.data.objects.new("Beads", me); C.objects.link(ob)
    ob.matrix_world = lan_mtx @ Matrix.Diagonal((H, H, H, 1))


def bracket(C, M, top, toward, length=1.1, H=1.0):
    """Physically linked hanging rig (v2): wrought-iron wall arm -> forged hook (twisted eye wrapped round the arm,
    J-bend below) -> 3 interlocking oval chain links (alternating planes) -> the lantern's own hanging ring (plane XZ,
    centre `top`, radius 0.05H).  Every contact is solved from wire radii so nothing floats or interpenetrates.
    Returns the joint points (world) bottom-up: ring contact, link joints, hook contact; and the object names."""
    toward = Vector((toward.x, toward.y, 0)).normalized()
    side = Vector((-toward.y, toward.x, 0))
    X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
    rr_, rw = 0.05 * H, 0.012 * H                       # lantern hanging ring radius / wire (upper_lantern)
    lw, lh, lr = 0.022, 0.09, 0.0065                    # link half-width, height, wire radius
    hr, hb = 0.009, 0.028                               # hook wire radius, bend radius
    ring_top = top.z + rr_
    def link(name, bottom, plane_u):
        pts = []
        for i in range(13):                             # bottom semicircle
            a = math.pi + math.pi * i / 12
            pts.append(Vector((0, 0, bottom + lw)) + plane_u * (lw * math.cos(a)) + Z * (lw * math.sin(a)))
        for i in range(13):                             # top semicircle
            a = math.pi * i / 12
            pts.append(Vector((0, 0, bottom + lh - lw)) + plane_u * (lw * math.cos(a)) + Z * (lw * math.sin(a)))
        pts = [tuple(Vector((top.x, top.y, 0)) + p) for p in pts]
        o = UL.curve_obj(name, [pts], lr, C, M["iron"], cyclic=True); o.data.bevel_resolution = 2
        return o
    b0 = ring_top - (rw + lr); b1 = b0 + lh - 2 * lr; b2 = b1 + lh - 2 * lr
    L0 = link("Chain0", b0, Y); L1 = link("Chain1", b1, X); L2 = link("Chain2", b2, Y)
    l2top = b2 + lh
    bendc = l2top - lr - hr + hb                        # hook bend centre (bend bottom wire sits under link 2's top wire)
    arm_z = bendc + 0.13 + 0.026
    c = Vector((top.x, top.y, 0))
    hook = []
    for i in range(19):                                 # J bend in plane XZ: tip side (-X) round the bottom to the shank (+X)
        a = math.pi + math.pi * i / 18
        hook.append(c + Vector((hb * math.cos(a), 0, bendc + hb * math.sin(a))))
    hook = list(reversed(hook))                         # start at the shank
    tip = [c + Vector((-hb, 0, bendc)), c + Vector((-hb - 0.004, 0, bendc + 0.03)), c + Vector((-hb + 0.006, 0, bendc + 0.045))]
    shank = [c + Vector((hb, 0, arm_z - 0.026))]
    polyl = [tuple(p) for p in shank + hook + tip[1:]]
    eye_c = c + Vector((hb, 0, arm_z)); er = 0.026
    eye = [tuple(eye_c + side * (er * math.sin(2 * math.pi * i / 16)) - Z * (er * math.cos(2 * math.pi * i / 16))) for i in range(16)]
    ho = UL.curve_obj("HookJ", [polyl], hr, C, M["iron"]); ho.data.bevel_resolution = 2
    UL.curve_obj("HookEye", [eye], 0.008, C, M["iron"], cyclic=True)
    # arm through the eye centre, from the wall to a curled end just past the hook
    wall = eye_c + toward * length
    endp = eye_c - toward * 0.09
    curl = [tuple(endp - toward * (0.035 * math.sin(a)) + Z * (0.035 - 0.035 * math.cos(a)) * -1) for a in [math.pi * 1.4 * i / 12 for i in range(13)]]
    arm = [tuple(wall), tuple(eye_c), tuple(endp)]
    sp = UL.spiral(0, 0, 0.3, 1.6, sign=-1, start=R(90), shrink=0.55, n=30)
    scroll = [tuple(wall - toward * (p[0] * 0.9 + 0.4) + Z * (p[1] - 0.33)) for p in sp]
    brace = [tuple(wall + Z * -0.42), tuple(wall.lerp(eye_c, 0.45) + Z * -0.02), tuple(wall.lerp(eye_c, 0.62))]
    o = UL.curve_obj("BracketArm", [arm, curl, scroll, brace], 0.018, C, M["iron"]); o.data.bevel_resolution = 3
    UL.lathe("WallRose", [(0.0, 0.0), (0.12, 0.0), (0.12, 0.03), (0.06, 0.06), (0.0, 0.07)], 24, C, M["brass"],
             mtx=Matrix.Translation(wall) @ toward.to_track_quat("-Z", "Y").to_matrix().to_4x4())
    joints = [Vector((top.x, top.y, ring_top)), Vector((top.x, top.y, b0 + lh)), Vector((top.x, top.y, b1 + lh)),
              Vector((top.x, top.y, l2top))]
    return dict(joints=joints, links=["Chain0", "Chain1", "Chain2"], static=["HookJ", "HookEye", "BracketArm", "WallRose"],
                arm_z=arm_z, hook=eye_c)


def setup(sc):
    setup_look(sc, ink=False)
    sc.render.resolution_x, sc.render.resolution_y = 960, 540
    e = sc.eevee
    for k, v in (("taa_render_samples", int(os.environ.get("SAMPLES", "32"))), ("use_gtao", True), ("use_shadows", True),
                 ("volumetric_tile_size", "4"), ("volumetric_samples", 48), ("volumetric_start", 0.5), ("volumetric_end", 12.0),
                 ("use_volumetric_shadows", False), ("use_raytracing", True), ("ray_tracing_method", "SCREEN"),
                 ("bokeh_max_size", 200.0)):
        try: setattr(e, k, v)
        except Exception as ex: print("eevee", k, ex)
    try: sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception: pass
    sc.view_settings.exposure = float(os.environ.get("EXPO", "0.0"))
    w = bpy.data.worlds.new("TealNight"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.02, 0.06, 0.065, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6


def light(C, name, kind, loc, en, col, size=0.1, rot=None, shadow=True, spec=1.0, size_y=None):
    d = bpy.data.lights.new(name, kind); d.energy = en; d.color = col; d.use_shadow = shadow
    if kind == "AREA":
        d.size = size
        if size_y: d.shape = "RECTANGLE"; d.size_y = size_y
    elif kind != "SUN": d.shadow_soft_size = size
    try: d.specular_factor = spec
    except Exception: pass
    o = bpy.data.objects.new(name, d); C.objects.link(o); o.location = loc
    if rot is not None: o.rotation_euler = rot
    return o


def aim(o, tgt):
    o.rotation_euler = (Vector(tgt) - o.location).to_track_quat("-Z", "Y").to_euler()


def build(shot):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; setup(sc)
    Cs = coll("Lantern"); Cb = coll("Background"); Cl = coll("Lights")
    M = {"brass": UL.mat_brass(), "gilt": UL.mat_brass("LanternGilt", (0.95, 0.66, 0.28), 0.2), "glass": UL.mat_glass(),
         "iron": toon("WroughtIron", srgb("#1c2426"), srgb("#050808"), rim=(0.4, 1.0, 0.9), rim_amt=0.9, paint=0.1)}
    H = 1.0
    if shot == "010":
        cast, var, seed = "pedestrian", "pound", 3.0
    else:
        cast, var, seed = "mara", "press", 7.0
    lan_loc = Vector((0, 0, 2.2))
    mtx = Matrix.Translation(lan_loc)                           # ghost faces -Y = toward camera
    lan = UL.lantern(Cs, mtx, H, cast, var, M, detail=1.0, smoke=True, tag="Hero", storm_seed=seed, ghost_h=H * (0.86 if shot == "330" else 0.8))
    beads(Cs, mtx, H, rr, n=90)
    UI_RIG.clear(); UI_RIG.update(bracket(Cs, M, lan["top"], Vector((0, 1, 0)) if shot == "330" else Vector((1, 0.35, 0)).normalized(), 1.2))
    # inner amber light (lights the brass from inside + spills) and the cold teal world around it
    light(Cl, "LanternCore", "POINT", lan["light"], 60, (1.0, 0.5, 0.15), 0.12, shadow=False)
    light(Cl, "LanternCoreLow", "POINT", lan_loc + Vector((0, 0, 0.12)), 25, (1.0, 0.4, 0.08), 0.1, shadow=False)
    k = light(Cl, "TealRimL", "AREA", lan_loc + Vector((-2.2, 2.0, 1.4)), 120, (0.35, 0.95, 0.9), 1.2, shadow=False)
    aim(k, lan_loc + Vector((0, 0, 0.6)))
    k = light(Cl, "TealRimR", "AREA", lan_loc + Vector((2.4, 1.5, 0.4)), 80, (0.3, 0.85, 0.9), 1.0, shadow=False)
    aim(k, lan_loc + Vector((0, 0, 0.6)))
    # tall strip lights reflected in the glass (curved vertical highlights)
    for sx, en in ((-1, 14), (1, 8)):
        k = light(Cl, f"Strip{sx}", "AREA", lan_loc + Vector((sx * 1.4, -2.2, 0.6)), en, (0.75, 1.0, 0.95), 0.15, shadow=False, size_y=2.2)
        aim(k, lan_loc + Vector((0, 0, 0.5)))
    k = light(Cl, "WarmBounce", "AREA", lan_loc + Vector((0.0, -1.8, -1.6)), 25, (1.0, 0.55, 0.25), 1.5, shadow=False)
    aim(k, lan_loc + Vector((0, 0, 0.3)))
    # background: rainy teal street behind the lantern, soft focus
    fwd = Vector((0, 1, 0)); c0 = Vector((0, 0, 1.6))
    backdrop(Cb, c0, fwd, 45, 90, 60)
    silhouettes_far(Cb, c0, fwd, 38, rr)
    bokeh_field(Cb, c0, fwd, 130, 5, 36, 9, rr, warm_frac=0.33, y_lo=-1.6, y_hi=4.5)
    rain(Cb, Vector((0, 0.6, 2.2)), fwd, 0.0, 7.0, 260, rr, w=3.0, h=2.5)
    if shot == "330":                                          # LUMIERE sign above/behind, gilt letters on emerald, soft
        sign = bpy.data.materials.new("SignGilt"); t = UL.NT(sign); out = t.n("ShaderNodeOutputMaterial")
        em = t.n("ShaderNodeEmission"); em.inputs[0].default_value = (1.0, 0.7, 0.32, 1); em.inputs[1].default_value = 1.6
        t.l(em.outputs[0], out.inputs[0])
        bpy.ops.object.text_add(location=(0.1, 2.75, 4.35), rotation=(R(90), 0, 0))
        tx = bpy.context.object; tx.data.body = "LUMIERE"; tx.data.size = 0.55; tx.data.align_x = "CENTER"; tx.data.extrude = 0.02
        tx.data.materials.append(sign)
        bpy.ops.object.text_add(location=(0.1, 2.75, 3.92), rotation=(R(90), 0, 0))
        t2 = bpy.context.object; t2.data.body = "J E W E L L E R S"; t2.data.size = 0.2; t2.data.align_x = "CENTER"; t2.data.materials.append(sign)
        for o in (tx, t2):
            for c in o.users_collection: c.objects.unlink(o)
            Cb.objects.link(o)
        band = toon("EmeraldLacquer", srgb("#123c34"), srgb("#030c0a"), rim=(0.4, 1.0, 0.85), rim_amt=0.8, paint=0.15)
        me = bpy.data.meshes.new("SignBand");
        import bmesh
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free(); me.materials.append(band)
        sb = bpy.data.objects.new("SignBand", me); Cb.objects.link(sb); sb.location = (0.1, 2.92, 4.15); sb.scale = (5.5, 0.3, 1.2)
        # shop window below the sign: warm display glints, cool glass
        bokeh_field(Cb, Vector((0, 1.6, 1.4)), fwd, 40, 0.2, 1.5, 2.6, rr, warm_frac=0.8, size=(0.02, 0.05), y_lo=-0.6, y_hi=0.6)
    # cameras
    def cam(name, loc, tgt, lens, fstop, focus_obj=None, focus=None):
        cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_start = 0.02; cd.clip_end = 500
        o = bpy.data.objects.new(name, cd); sc.collection.objects.link(o); o.location = loc; aim(o, tgt)
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop; cd.dof.focus_distance = focus or (Vector(tgt) - Vector(loc)).length
        cd.dof.aperture_blades = 0
        return o
    g_head = lan_loc + Vector((0, 0.02, 0.62 * H))
    if shot == "010":   # ECU, eye level, slight angle: palms + face on the glass, crown in frame top
        sc.camera = cam("CAM_010", lan_loc + Vector((0.55, -3.9, 0.66)), lan_loc + Vector((0.02, 0, 0.62)), 100, 0.9, focus=3.75)
    else:               # POV low, looking up through the glass edge toward the sign
        sc.camera = cam("CAM_330", lan_loc + Vector((-0.4, -4.2, -0.55)), lan_loc + Vector((0.02, 0, 0.6)), 85, 0.8, focus=4.15)
    return sc


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    shots = ["010", "330"] if (not a or a[0] == "both") else [a[0]]
    pct = int(a[a.index("--pct") + 1]) if "--pct" in a else 100
    for s in shots:
        t0 = time.time(); sc = build(s); print("BUILD", s, round(time.time() - t0, 1))
        sc.render.resolution_percentage = pct
        sc.render.filepath = os.path.join(OUT, f"upper_street_{s}.png")
        if "--save" in a: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, f"upper_insert_{s}.blend"))
        t0 = time.time(); bpy.ops.render.render(write_still=True); print("RENDER", s, round(time.time() - t0, 1), "s", flush=True)
