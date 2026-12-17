# exec'd by 03_anim.py after the pose schedule: props, lines, animals, baked per frame.
PROPC = bpy.data.collections["Props"]
torch = bpy.data.objects["Torch"]; torch.scale = (torch.scale.x * 0.5, torch.scale.y, torch.scale.z * 0.5)
TORCH_TAIL = Vector((0, 0.092, 0))
steel = mat_simple("Wire", (0.85, 0.86, 0.9, 1), rough=0.18, metal=1.0)
lmat = mat_simple("FishLine", (0.95, 0.92, 0.85, 1), rough=0.5)
spring = make_poly_curve("SpringHook", 90, 0.0016, steel, PROPC)
line = make_poly_curve("FishingLine", 60, 0.0011, lmat, PROPC)
SPOOL = Vector((0.30, 0.30, D + 0.03))   # coil of line on the deck by his left knee
TORCH_REST = Matrix.Translation((0.05, -0.42, D + 0.024)) @ Matrix.Rotation(R(90), 4, 'X') @ Matrix.Rotation(R(20), 4, 'Z')

def torch_M():
    c = fist_center(rig, "L"); M = hand_axes(rig, "L").to_3x3()
    ax = (M @ Vector((1, 0, 0))).normalized()
    if ax.dot(pinch_point(rig, "R") - c) < 0: ax = -ax
    up = (M @ Vector((0, 1, 0))).normalized()
    z = ax.cross(up).normalized(); x = ax.cross(z)
    T = Matrix((x, ax, z)).transposed().to_4x4(); T.translation = c
    return T @ Matrix.Diagonal((torch.scale.x, torch.scale.y, torch.scale.z, 1))

def helix(a, b, n, turns, rad):
    ax = (b - a); L_ = ax.length; ax.normalize()
    u = ax.orthogonal().normalized(); v = ax.cross(u)
    return [a + ax * (L_ * i / (n - 1)) + (u * math.cos(2 * math.pi * turns * i / (n - 1)) + v * math.sin(2 * math.pi * turns * i / (n - 1))) * rad for i in range(n)]

def jhook(p0, d, n, bend, side=None):
    d = d.normalized()
    if side is None:
        side = d.cross(Vector((0, 0, 1))); side = side if side.length > 1e-3 else Vector((1, 0, 0))
    side.normalize()
    pts = []; p = p0.copy(); seg = 0.06 / (n - 1); dirc = d.copy()
    for i in range(n):
        pts.append(p.copy()); t = i / (n - 1)
        if t > 0.6:
            dirc = (Matrix.Rotation(math.radians(bend) / (0.4 * (n - 1)), 3, side) @ dirc).normalized()
        p = p + dirc * seg
    return pts

def smooth(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def lerpk(keys, f):
    """piecewise smoothstep through [(frame, Vector)]"""
    if f <= keys[0][0]: return keys[0][1].copy()
    for (f0, a), (f1, b) in zip(keys, keys[1:]):
        if f <= f1: return a.lerp(b, smooth((f - f0) / (f1 - f0)))
    return keys[-1][1].copy()

# ---------- animals / food ----------
fish_s = bpy.data.objects["SmallFish"]; tuna = bpy.data.objects["Tuna"]; gull = bpy.data.objects["Gull"]
FS_SCALE = fish_s.scale.copy(); TU_SCALE = tuna.scale.copy(); GU_SCALE = gull.scale.copy()
WP = Vector((2.35, -0.20, 0.0))            # where the hook lands
EDGE = Vector((0.92, -0.12, 0.02))
TUNA_START = Vector((3.4, 1.0, -1.3))

meat = mat_simple("FishStrip", (0.62, 0.12, 0.07, 1), rough=0.3, spec=0.6)
def make_strip(name):
    bm = bmesh.new(); nx, ny = 2, 10; W_, L_ = 0.042, 0.30
    vs = [[bm.verts.new((-W_ / 2 + W_ * i / nx, -L_ / 2 + L_ * j / ny, 0)) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny): bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); PROPC.objects.link(o); me.materials.append(meat)
    o.shape_key_add(name="flat")
    for v in o.data.vertices: v.co.z = 0.012 * math.sin(v.co.y * 18) + 0.01 * (v.co.x / 0.021) ** 2
    o.data.shape_keys.key_blocks['flat'].data.foreach_set('co', [c for v in o.data.vertices for c in v.co])
    k = o.shape_key_add(name="drape", from_mix=False)
    for v in k.data:   # fold over the line at y=0: both halves hang down
        y = v.co.y; v.co.z = -abs(y) * 0.98 + 0.004; v.co.y = math.copysign(min(abs(y), 0.018), y) * 1.0
    sol = o.modifiers.new("t", 'SOLIDIFY'); sol.thickness = 0.008
    sub = o.modifiers.new("s", 'SUBSURF'); sub.levels = sub.render_levels = 1
    return o
strips = [make_strip(f"Strip{i}") for i in range(4)]

def place_at(o, f, loc, rot=(0, 0, 0), scale=None):
    o.location = loc; o.rotation_euler = rot
    if scale is not None: o.scale = scale
    o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f); o.keyframe_insert("scale", frame=f)

# ---------- drying line on two poles at the front edge (the spine prop) ----------
DRY_X, DRY_Y, DRY_Z, DRY_SAG = 0.80, 0.72, D + 1.40, 0.06
def dry_z(y): t = (y + DRY_Y) / (2 * DRY_Y); return DRY_Z - DRY_SAG * 4 * t * (1 - t)
raft_mat = None
for o in bpy.data.objects["Raft"].children_recursive:
    if o.type == 'MESH' and o.data.materials: raft_mat = o.data.materials[0]; break
for k, y in enumerate((-DRY_Y, DRY_Y)):
    cu = bpy.data.curves.new(f"Pole{k}", 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(2)
    for i, z in enumerate((D - 0.06, D + 0.7, D + 1.46)): sp.points[i].co = (DRY_X + 0.01 * (i == 1), y, z, 1)
    cu.bevel_depth = 0.028; cu.bevel_resolution = 3; cu.use_fill_caps = True
    po = bpy.data.objects.new(f"Pole{k}", cu); PROPC.objects.link(po); cu.materials.append(raft_mat)
rope_m = mat_simple("Rope", (0.78, 0.62, 0.40, 1), rough=0.8)
dry = make_poly_curve("DryingLine", 30, 0.005, rope_m, PROPC)
for i, p in enumerate(dry.data.splines[0].points):
    y = -DRY_Y + 2 * DRY_Y * i / 29; p.co = (DRY_X, y, dry_z(y), 1)
spool = make_poly_curve("LineCoil", 160, 0.0035, rope_m, PROPC)
for i, p in enumerate(spool.data.splines[0].points):
    a = i / 159 * 2 * math.pi * 6; r = 0.055 - 0.0001 * i
    p.co = (SPOOL.x + r * math.cos(a), SPOOL.y + r * math.sin(a), D + 0.006 + 0.007 * (i // 27), 1)

# ---------- the per-frame bake ----------
HOOK = {}
def line_through(pts_anchor, sags):
    out = []; per = 60 // (len(pts_anchor) - 1)
    for k, (a, b) in enumerate(zip(pts_anchor, pts_anchor[1:])):
        n = per if k < len(pts_anchor) - 2 else 60 - per * (len(pts_anchor) - 2)
        seg = sag_points(a, b, n + (0 if k == len(pts_anchor) - 2 else 1), sags[k])
        out += seg if k == len(pts_anchor) - 2 else seg[:-1]
    return out[:60] + [out[-1]] * (60 - len(out[:60]))

def hook_pos(f):
    """position of the hook eye in the world after it leaves the hand."""
    if f < 428: return None
    if f <= 445:   # flight arc
        t = (f - 428) / 17; a = HOOK["rel"]; p = a.lerp(WP, t); p.z += 0.55 * 4 * t * (1 - t); return p
    if f <= 462: return WP + Vector((0, 0, -0.35 * smooth((f - 445) / 17)))
    if f <= 530: return (WP + Vector((0, 0, -0.35))).lerp(EDGE + Vector((0, 0, -0.15)), smooth((f - 462) / 68))
    if f <= 548:
        return (EDGE + Vector((0, 0, -0.15))).lerp(pinch_point(rig, "R") + Vector((0, 0, -0.30)), smooth((f - 530) / 18))
    if f <= 600: return pinch_point(rig, "R") + Vector((0, 0, -0.30))
    deep = Vector((1.25, -0.05, -0.9))
    if f <= 660: return (pinch_point(rig, "R") + Vector((0, 0, -0.30))).lerp(deep, smooth((f - 600) / 60))
    if f <= 708: return deep + Vector((0.0, 0.03 * math.sin(f * 0.2), 0))
    if f <= 800: return deep.lerp(EDGE + Vector((0, 0, -0.1)), smooth((f - 708) / 92))
    return None

def bake_all(f):
    # torch: in the left fist until it is put down at 345, then on the deck
    if f <= 336: key_matrix(torch, f, torch_M())
    elif f <= 350: key_matrix(torch, f, torch_M().lerp(TORCH_REST, 0) if False else TORCH_REST)
    elif f == 351: key_matrix(torch, f, TORCH_REST)
    pin = pinch_point(rig, "R")
    # ----- spring / hook -----
    if f <= 200:
        tail = torch_M() @ TORCH_TAIL
        if f < 30: pts = [tail.lerp(pin, i / 89) for i in range(90)]
        else:
            rad = 0.0055 * (1 - max(0, min(1, (f - 150) / 50)))
            pts = helix(tail, pin, 90, 11, rad)
        HOOK["d"] = hand_axes(rig, "R").to_3x3().inverted() @ (tail - pin).normalized()
        key_curve_points(spring, f, pts)
    elif f < 428:
        d = hand_axes(rig, "R").to_3x3() @ HOOK["d"]
        key_curve_points(spring, f, jhook(pin, d, 90, 200 * smooth((f - 200) / 100)))
        HOOK["rel"] = pin.copy()
    else:
        hp = hook_pos(f)
        if hp is not None:
            key_curve_points(spring, f, jhook(hp, Vector((0, 0.05, -1)), 90, 200, Vector((1, 0, 0))))
        elif f == 801:
            key_curve_points(spring, f, jhook(TUNA_C + Vector((0, 0.45, 0.02)), Vector((0, 1, 0)), 90, 200, Vector((0, 0, 1))))
    # ----- fishing line: spool -> hands -> hook -----
    if 300 <= f <= 805:
        hp = hook_pos(f) if f >= 428 else pin
        if hp is None: hp = TUNA_C + Vector((0, 0.45, 0.02))
        pl = fist_center(rig, "L"); pr = fist_center(rig, "R") if f >= 428 else pin
        pulling = (462 <= f <= 530) or (715 <= f <= 800)
        if pulling:
            near, far = (pl, pr) if (pl - SPOOL).length < (pr - SPOOL).length else (pr, pl)
            pts = line_through([SPOOL, near, far, hp], [0.10, 0.01, 0.02])
        else:
            pts = line_through([SPOOL, pr, hp], [0.12, 0.05 if f > 445 else 0.01])
        key_curve_points(line, f, pts)
    elif f in (299, 806):
        key_curve_points(line, f, [SPOOL + Vector((0.002 * i, 0, 0)) for i in range(60)])
    # ----- small fish: bites at 445, pulled in, dangles, lowered as bait, eaten at 708 -----
    if 440 <= f <= 708:
        hp = hook_pos(f); wig = math.sin(f * 1.3) * (0.5 if f < 548 else 0.25)
        if f < 445: place_animal("SmallFish", f, WP + Vector((-0.5, 0.3, -0.6)), (1, -0.5, 0.3))
        else: place_animal("SmallFish", f, hp + Vector((0, 0, -0.075)), (0, 0, 1), (math.cos(wig), math.sin(wig), 0))
    if f == 709: place_animal("SmallFish", f, Vector((0, 0, -30)), (1, 0, 0))
    # ----- tuna: rises 600-708, strikes, hauled 708-800, lands on deck 830 -----
    if 600 <= f <= 870:
        if f <= 708:
            tgt = Vector((1.25, -0.05, -0.92)); p = TUNA_START.lerp(tgt + Vector((0.42, 0, 0)), smooth((f - 600) / 108))
            place_animal("Tuna", f, p, (tgt - p).normalized() if (tgt - p).length > 0.05 else Vector((-1, 0, 0)))
        elif f <= 800:
            hp = hook_pos(f); place_animal("Tuna", f, hp + Vector((0.42, 0, -0.04)), (-1, 0.25 * math.sin(f * 0.7), 0.15), (0, 0.5 * math.sin(f * 0.9), 1))
        elif f <= 830:
            t = smooth((f - 800) / 30); a2 = EDGE + Vector((0.42, 0, -0.04))
            p = a2.lerp(TUNA_C, t); p.z += 0.45 * 4 * t * (1 - t)
            hd = Vector((-1, 0, 0)).lerp(Vector((0, -1, 0)), t); up = Vector((0, 0, 1)).lerp(Vector((-1, 0, 0)), t)
            place_animal("Tuna", f, p, hd, up)
        else:
            w = 0.25 * math.sin(f * 1.1) * max(0, (870 - f) / 40)
            place_animal("Tuna", f, TUNA_C, (0, -1, 0), (-1, 0, w))
    if f == 1: hide_key(gull, f, True)
    if f == 1: hide_key(tuna, 1, True)
    if f == 600: hide_key(tuna, f, False)
    if f == 1075: hide_key(tuna, f, True)
    if f == 1199: hide_key(gull, f, False)
    # ----- strips: cut from the tuna 870-970, draped one by one -----
    for i, st in enumerate(strips):
        ys = STRIP_Y[i]; f0 = DRAPE0 + i * 45; fc = 875 + i * 25
        on_fish = TUNA_C + Vector((0.02, ys * 0.5, 0.09))
        on_line = Vector((DRY_X, ys, dry_z(ys) + 0.006))
        if f < fc: place_at(st, f, Vector((0, 0, -30)))
        elif f <= f0 + 8: place_at(st, f, on_fish, (0, 0, R(90)))
        elif f <= f0 + 36:
            pp = pinch_point(rig, "L"); place_at(st, f, pp + Vector((0, 0, -0.14)), (R(90), 0, R(90)))
        elif f <= f0 + 37: place_at(st, f, on_line, (0, 0, R(90)))
        if f in (fc, f0 + 30, f0 + 37):
            kb = st.data.shape_keys.key_blocks["drape"]
            kb.value = 1.0 if f >= f0 + 37 else 0.0; kb.keyframe_insert("value", frame=f)
            if f == f0 + 30: kb.value = 0.0; kb.keyframe_insert("value", frame=f)


# ================= B5-B9 props =================
shark = bpy.data.objects["Shark"]; shark.scale = shark.scale * (1.3 / 1.8)
tin = bpy.data.objects["WaterTin"]; TIN_S = tin.scale.copy(); ship = bpy.data.objects["CargoShip"]; boat = bpy.data.objects["RescueBoat"]
def animal_F(root, head_local, ref=None):
    """frame of the animal (X=head, Z=up, origin=mesh centre) in world space with root loc/rot reset."""
    root.location = (0, 0, 0); root.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for o in root.children_recursive:
        if o.type == 'MESH' and not o.name.startswith("Ico"):
            e = o.evaluated_get(dg); vs_ = e.data.vertices; pts += [e.matrix_world @ vs_[j].co for j in range(0, len(vs_), 7)]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)]); c = (mn + mx) * 0.5
    X = Vector(head_local).normalized(); Z = Vector((0, 0, 1)); Y = Z.cross(X)
    F = Matrix((X, Y, Z)).transposed().to_4x4(); F.translation = c
    S = Matrix.Diagonal((*root.scale, 1.0))
    AF[root.name + "_h"] = mx.z - mn.z
    return F, S
AF = {}
for nm, hl in (("Tuna", (0, -1, 0)), ("Shark", (0, -1, 0)), ("Gull", (-1, 0, 0)), ("SmallFish", (0, -1, 0))):
    AF[nm] = animal_F(bpy.data.objects[nm], hl)
def place_animal(nm, f, centre, head, up=(0, 0, 1)):
    o = bpy.data.objects[nm]; F, S = AF[nm]
    X = Vector(head).normalized(); Z = Vector(up); Z = (Z - X * Z.dot(X)).normalized(); Y = Z.cross(X)
    T = Matrix((X, Y, Z)).transposed().to_4x4(); T.translation = Vector(centre)
    RT = T @ F.inverted()
    o.matrix_world = RT @ S
    o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f); o.keyframe_insert("scale", frame=f)

def loop_actions(root, speed=1.0, f_end=None):
    for o in root.children_recursive:
        if o.type == 'ARMATURE' and o.animation_data and o.animation_data.action:
            act = o.animation_data.action
            for cb in act.layers[0].strips[0].channelbags:
                for fc in cb.fcurves:
                    if not any(m.type == 'CYCLES' for m in fc.modifiers): fc.modifiers.new('CYCLES')
            o.animation_data.action_slot = o.animation_data.action_slot
loop_actions(gull); loop_actions(shark); loop_actions(tuna)

GULL_P = Vector((DRY_X, GULL_Y, dry_z(GULL_Y) + 0.13))
gst = bpy.data.objects["GullStand"]
AF["GullStand"] = animal_F(gst, (0, -1, 0))
GS_P = Vector((DRY_X, GULL_Y, dry_z(GULL_Y)))      # feet on the line
def gs_bake(f):
    if f == 1: hide_key(gst, 1, True)
    if f == 1309: hide_key(gst, f, False)
    if f == 1500: hide_key(gst, f, True)
    if f < 1309 or f > 1500: return
    hh = AF["GullStand_h"]
    if f <= 1360:
        peck = 0.25 * max(0, math.sin((f - 1320) * 0.35)) if f > 1320 else 0
        place_animal("GullStand", f, GS_P + Vector((0, 0, hh / 2)), (0.0, 1.0, -peck), (0, 0, 1))
    else:
        c = (fist_center(rig, "L") + fist_center(rig, "R")) * 0.5
        place_animal("GullStand", f, c + Vector((0, 0, 0.02)), (0.0, 1.0, 0.1), (0.15 * math.sin(f * 0.9), 0, 1))
def gull_bake(f):
    if f < 1200: return
    if f <= 1309:   # glide in from the upper right sky
        t = (f - 1200) / 109; a = Vector((-3.5, 2.8, 4.2)); p = a.lerp(GULL_P, smooth(t) * 0.6 + t * 0.4)
        hd = (GULL_P - a); hd.z = 0; place_animal("Gull", f, p, hd.normalized())
    elif f <= 1360:
        peck = 0.03 * max(0, math.sin((f - 1320) * 0.5)) if f > 1320 else 0
        place_animal("Gull", f, GULL_P + Vector((0, 0, -peck)), (0, 1, 0))
    else:
        c = (fist_center(rig, "L") + fist_center(rig, "R")) * 0.5 + Vector((0, 0, 0.05))
        place_animal("Gull", f, c, (0, 1, 0))
    if f == 1309: hide_key(gull, f, True)
    gs_bake(f)

SH_DECK = Vector((0.80, -0.05, D + 0.27))
def shark_bake(f):
    if f == 1: hide_key(shark, 1, True)
    if f == 1480: hide_key(shark, f, False)
    if f < 1480 or f > 2392: return
    if f <= 1740:   # fin circling
        a = (max(f, 1500) - 1500) / 240 * 2.2 * math.pi + 1.0
        p = Vector((1.0 + 3.4 * math.cos(a), 3.4 * math.sin(a), -0.26))
        place_animal("Shark", f, p, (-math.sin(a), math.cos(a), 0))
    elif f <= 1770:  # turns in and strikes the bait
        a = 240 / 240 * 2.2 * math.pi + 1.0; p0 = Vector((1.0 + 3.4 * math.cos(a), 3.4 * math.sin(a), -0.26))
        hp = HOOK2(1770); p = p0.lerp(hp + Vector((0.75, 0, -0.1)), smooth((f - 1740) / 30))
        place_animal("Shark", f, p, (hp - p0).normalized())
    elif f <= 1870:
        hp = HOOK2(f); place_animal("Shark", f, hp + Vector((0.75, 0, -0.12)), (-1, 0.15 * math.sin(f * 0.6), 0))
    elif f <= 1895:
        t = smooth((f - 1870) / 25); a = HOOK2(1870) + Vector((0.75, 0, -0.12))
        p = a.lerp(SH_DECK, t); p.z += 0.25 * 4 * t * (1 - t)
        place_animal("Shark", f, p, (-1, 0, 0.25 * (1 - t)), (0, 0.3 * math.sin(f * 0.8), 1))
    elif f <= 2257:
        lunge = 0.07 * smooth((f - 1950) / 10) * (1 - smooth((f - 1964) / 14)) if 1950 <= f <= 1980 else 0
        roll = 0.35 * math.sin(f * 0.55) * (1.0 if f < 2140 else max(0, (2257 - f) / 117))
        hit = sum(0.04 * max(0, 1 - abs(f - fh) / 6) for fh in (2150, 2190, 2233))
        place_animal("Shark", f, SH_DECK + Vector((-lunge, 0, 0.03 * abs(math.sin(f * 0.9)) - hit)), (-1, 0.12 * math.sin(f * 0.7), 0.08 + lunge), (0, roll, 1))
    elif f == 2258:
        place_animal("Shark", f, SH_DECK, (-1, 0, 0.05), (0, 0.35, 1))
    if f == 2392: hide_key(shark, f, True)

WP2 = Vector((2.55, 0.25, 0.0))
def HOOK2(f):
    if f < 1712: return pinch_point(rig, "R")
    if f <= 1730:
        t = (f - 1712) / 18; a = HOOK["rel2"]; p = a.lerp(WP2, t); p.z += 0.5 * 4 * t * (1 - t); return p
    if f <= 1775: return WP2 + Vector((0, 0, -0.25 * smooth((f - 1730) / 30)))
    return (WP2 + Vector((0, 0, -0.25))).lerp(EDGE + Vector((0.05, 0, 0.0)), smooth((f - 1775) / 95))

def tin_M():
    c = fist_center(rig, "R"); M = hand_axes(rig, "R").to_3x3()
    z = -(M @ Vector((0, 1, 0))).normalized(); x = (M @ Vector((1, 0, 0))).normalized(); y = z.cross(x); x = y.cross(z)
    x.normalize(); y.normalize()
    T = Matrix((x, y, z)).transposed().to_4x4(); T.translation = c - z * 0.34
    return T @ Matrix.Diagonal((*TIN_S, 1))
TIN_REST = Matrix.Translation(TIN_P) @ Matrix.Rotation(R(90), 4, 'Z') @ Matrix.Diagonal((*TIN_S, 1))
TIN_DOWN = Matrix.Translation(Vector((-0.22, -0.58, D))) @ Matrix.Rotation(R(70), 4, 'Z') @ Matrix.Diagonal((*TIN_S, 1))

knife = bpy.data.objects["Knife"]
KN_S = knife.scale.copy()
KNIFE_REST = knife.matrix_world.copy()
KNIFE_FLIP = globals().get("KNIFE_FLIP", 1.0)
def knife_M():
    c = fist_center(rig, "R"); M = hand_axes(rig, "R").to_3x3()
    ax = (M @ Vector((1, 0, 0))).normalized()
    if ax.dot(bone_w(rig, "finger1-2.R", True) - c) < 0: ax = -ax          # blade out past the thumb
    up = (M @ Vector((0, 1, 0))).normalized(); z = ax.cross(up).normalized(); y = z.cross(ax).normalized()
    T = Matrix((ax * KNIFE_FLIP, y * KNIFE_FLIP, z)).transposed().to_4x4(); T.translation = c + ax * 0.075
    return T @ Matrix.Diagonal((*KN_S, 1))
def b5_9_bake(f):
    gull_bake(f); shark_bake(f)
    if f == 1: key_matrix(knife, f, KNIFE_REST)
    if 852 <= f <= 982: key_matrix(knife, f, knife_M() if 856 <= f <= 977 else KNIFE_REST)
    pin = pinch_point(rig, "R")
    # second cast (shark bait): hook + line 1640-1895
    if 1640 <= f <= 1895:
        if f < 1712: HOOK["rel2"] = pin.copy()
        hp = HOOK2(f)
        key_curve_points(spring, f, jhook(hp, Vector((0, 0.05, -1)), 90, 200, Vector((1, 0, 0))))
        pr = fist_center(rig, "R") if f >= 1712 else pin; pl = fist_center(rig, "L")
        if 1775 <= f <= 1870:
            near, far = (pl, pr) if (pl - SPOOL).length < (pr - SPOOL).length else (pr, pl)
            pts = line_through([SPOOL, near, far, hp], [0.10, 0.01, 0.01])
        else: pts = line_through([SPOOL, pr, hp], [0.12, 0.04])
        key_curve_points(line, f, pts)
    elif f in (1639, 1896):
        key_curve_points(line, f, [SPOOL + Vector((0.002 * i, 0, 0)) for i in range(60)])
        key_curve_points(spring, f, jhook(SPOOL + Vector((0.03, 0, 0.01)), Vector((0, 1, 0)), 90, 200, Vector((0, 0, 1))))
    # water tin: on the deck, grabbed at 2077, three blows, put down at 2282
    if f == 1: key_matrix(tin, f, TIN_REST)
    if 2076 <= f <= 2282: key_matrix(tin, f, tin_M() if f >= 2077 else TIN_REST)
    if f == 2282: HOOK['tin_xy'] = tin_M().translation.copy()
    if f == 2283:
        p_ = HOOK['tin_xy']; key_matrix(tin, f, Matrix.Translation((p_.x, p_.y, D)) @ Matrix.Rotation(R(70), 4, 'Z') @ Matrix.Diagonal((*TIN_S, 1)))
    # strip 0 eaten: taken off the line at 2313, at the mouth from 2338, bites shrink it
    st = strips[0]
    if 2313 <= f <= 2392:
        pp = pinch_point(rig, "L"); bite = 1.0 - 0.12 * min(4, max(0, (f - 2346) // 9))
        place_at(st, f, pp + Vector((0, 0, -0.10 * bite)), (R(90), 0, R(90)), (1, bite, 1))
        if f == 2313:
            kb = st.data.shape_keys.key_blocks["drape"]; kb.value = 0.0; kb.keyframe_insert("value", frame=f)
    # flashback swap at 2392: present-day food gone; strips return in the time-lapse
    if f == 2392:
        for o in [tuna] + strips: hide_key(o, f, True)
        hide_key(ship, f, False); key_matrix(tin, f, TIN_REST)
    if f == 1:
        hide_key(ship, f, True); hide_key(boat, f, True)
    if f == 2749: hide_key(ship, f, True)
    if f == 3230: hide_key(boat, f, False)
    # time-lapse: strips appear on the line on alternate jumps
    if TL0 <= f < TL1 and (f - TL0) % 21 == 0:
        k = (f - TL0) // 21
        for i, st2 in enumerate(strips):
            vis = (k % 3 != 0) and (i <= (k % 4))
            place_at(st2, f, Vector((DRY_X, STRIP_Y[i], dry_z(STRIP_Y[i]) + 0.006)), (0, 0, R(90)), (1, 1, 1))
            hide_key(st2, f, not vis)
            kb = st2.data.shape_keys.key_blocks["drape"]; kb.value = 1.0; kb.keyframe_insert("value", frame=f)
    if f == TL1:
        for st2 in strips: hide_key(st2, f, True)

def run_bake(f0, f1):
    body_fast(False)
    bake(range(f0, f1 + 1), lambda f: (bake_all(f), b5_9_bake(f)))
    body_fast(True)
